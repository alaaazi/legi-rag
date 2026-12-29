"""bge-m3 exécuté sur place avec ONNX Runtime : aucune donnée envoyée, aucun coût, pas de PyTorch.

Les fichiers viennent de Hugging Face au premier usage, à une version figée, ou d'un dossier
(EMBED_MODEL_DIR) pour un poste sans accès au réseau.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

from legi_rag.domain.ports import Vector

REPOSITORY = "Xenova/bge-m3"  # conversion ONNX de BAAI/bge-m3, licence MIT
REVISION = "4de13258303883538bd53b696b452bf8099f0858"
CPU_FILE = "model_quantized.onnx"  # int8, 570 Mo
GPU_FILE = "model_fp16.onnx"  # 1,1 Go
_GPU_PROVIDERS = ("CUDAExecutionProvider", "DmlExecutionProvider")
_MAX_TOKENS = 1536  # un extrait de 4 000 caractères tient en entier
_TOKENS_PER_BATCH = {"cpu": 4096, "gpu": 3072}  # mesuré : au-delà, une carte de 4 Go ralentit


def _locate(name: str, directory: Path | None) -> str:
    if directory is not None:
        path = directory / name
        if not path.is_file():
            raise FileNotFoundError(f"fichier de modèle absent : {path}")
        return str(path)
    from huggingface_hub import hf_hub_download

    remote = name if name.endswith(".json") else f"onnx/{name}"
    return str(hf_hub_download(REPOSITORY, remote, revision=REVISION))


def group_by_length(lengths: Sequence[int], budget: int) -> Iterator[list[int]]:
    """Regroupe les textes de tailles voisines, sans dépasser `budget` jetons par lot, remplissage compris."""
    batch: list[int] = []
    for index in sorted(range(len(lengths)), key=lambda i: lengths[i]):
        if batch and lengths[index] * (len(batch) + 1) > budget:
            yield batch
            batch = []
        batch.append(index)
    if batch:
        yield batch


class BgeM3Embedder:
    name = "bge-m3"

    def __init__(self, *, gpu: bool = False, gpu_index: int = 0, model_dir: Path | None = None) -> None:
        import onnxruntime as ort
        from tokenizers import Tokenizer

        providers: list[Any] = ["CPUExecutionProvider"]
        options = ort.SessionOptions()
        if gpu:
            available = [p for p in _GPU_PROVIDERS if p in ort.get_available_providers()]
            if not available:
                raise RuntimeError("EMBED_DEVICE=gpu : installez onnxruntime-gpu ou onnxruntime-directml")
            providers = [(available[0], {"device_id": gpu_index}), *providers]
            options.enable_mem_pattern = False  # exigé par DirectML
        self._budget = _TOKENS_PER_BATCH["gpu" if gpu else "cpu"]
        self._tokenizer = Tokenizer.from_file(_locate("tokenizer.json", model_dir))
        self._tokenizer.enable_truncation(_MAX_TOKENS)
        self._tokenizer.no_padding()
        self._session: Any = ort.InferenceSession(
            _locate(GPU_FILE if gpu else CPU_FILE, model_dir), options, providers=providers
        )

    def embed_documents(self, texts: Sequence[str]) -> list[Vector]:
        import numpy as np

        encodings = self._tokenizer.encode_batch(list(texts))
        vectors: list[Vector] = [[] for _ in texts]
        for batch in group_by_length([len(e.ids) for e in encodings], self._budget):
            width = max(len(encodings[i].ids) for i in batch)
            ids = np.ones((len(batch), width), dtype=np.int64)  # 1 : jeton de remplissage du modèle
            mask = np.zeros((len(batch), width), dtype=np.int64)
            for row, index in enumerate(batch):
                tokens = encodings[index].ids
                ids[row, : len(tokens)] = tokens
                mask[row, : len(tokens)] = 1
            hidden = self._session.run(None, {"input_ids": ids, "attention_mask": mask})[0]
            first = hidden[:, 0].astype(np.float32)  # bge-m3 : le vecteur est celui du premier jeton
            first /= np.linalg.norm(first, axis=1, keepdims=True)
            for row, index in enumerate(batch):
                vectors[index] = first[row].tolist()
        return vectors

    def embed_query(self, text: str) -> Vector:
        return self.embed_documents([text])[0]

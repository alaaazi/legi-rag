"""Configuration, lue une fois depuis l'environnement ou le fichier .env."""

from __future__ import annotations

from functools import lru_cache
from ipaddress import ip_address
from pathlib import Path
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import AliasChoices, Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Provider = Literal["claude", "gemini", "local"]
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "postgres", "db"}


def _is_internal(url: str | None) -> bool:
    """Vrai si l'adresse est sûrement celle du poste ou du réseau interne. Dans le doute, faux."""
    parts = urlsplit(url or "")
    if "host" in parts.query:  # Postgres accepte « ?host=… », qui remplace l'hôte de l'adresse
        return False
    host = parts.hostname or ""
    try:
        return ip_address(host).is_private
    except ValueError:
        return host in _LOCAL_HOSTS


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    environment: Literal["development", "production"] = "development"
    log_level: str = "INFO"
    data_dir: Path = Field(Path("data"), validation_alias=AliasChoices("DATA_DIR", "LEGI_DATA_DIR"))

    # Base de données
    database_url: SecretStr = Field(validation_alias=AliasChoices("DATABASE_URL", "SUPABASE_DB_URL"))
    database_ca_cert: Path | None = None
    database_pool_size: int = Field(5, ge=1, le=50)
    database_prepared_statements: bool = True  # False derrière un pooler en mode transaction

    # Embeddings
    embedder: Literal["bge-m3", "mistral", "openai", "gemini"] = "bge-m3"
    embed_device: Literal["cpu", "gpu"] = "cpu"
    embed_gpu_index: int = Field(0, ge=0)  # utile quand le poste a aussi une puce graphique intégrée
    embed_model_dir: Path | None = None  # fichiers du modèle local, pour un poste sans réseau

    # Génération
    llm: Provider = "claude"
    llm_compare: Provider | None = None  # second modèle, proposé à côté du premier pour les comparer
    query_rewriter: Provider | None = None  # reformule la question avant la recherche ; éteint par défaut
    claude_model: str = "claude-sonnet-5-6"
    gemini_model: str = "gemini-3.5-flash-lite"
    local_llm_url: str = "http://localhost:11434/v1"  # Ollama, vLLM, llama.cpp…
    local_llm_model: str = "mistral-small"
    local_llm_timeout: float = 90.0  # secondes ; à augmenter sur un poste sans serveur dédié
    anthropic_api_key: SecretStr | None = None
    gemini_api_key: SecretStr | None = None
    mistral_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None

    # API HTTP
    api_key: SecretStr | None = None

    # Observabilité : inactive sans clés, et sans le contenu des échanges par défaut
    langfuse_public_key: SecretStr | None = None
    langfuse_secret_key: SecretStr | None = None
    langfuse_base_url: str | None = Field(
        None, validation_alias=AliasChoices("LANGFUSE_BASE_URL", "LANGFUSE_HOST")
    )
    langfuse_capture_content: bool = False

    @model_validator(mode="after")
    def _production_requires_api_key(self) -> Self:
        if self.environment == "production" and self.api_key is None:
            raise ValueError("API_KEY est obligatoire quand ENVIRONMENT=production")
        return self

    @property
    def database_connect_args(self) -> dict[str, str]:
        """TLS imposé hors de la machine locale, avec vérification complète si un certificat est fourni."""
        url = self.database_url.get_secret_value()
        if self.database_ca_cert:
            return {"sslmode": "verify-full", "sslrootcert": str(self.database_ca_cert)}
        if "sslmode=" in url or urlsplit(url).hostname in _LOCAL_HOSTS:
            return {}
        return {"sslmode": "require"}

    def question_leaves(self, provider: Provider) -> bool:
        """La question sort-elle de l'infrastructure, à une étape ou une autre : recherche, rédaction, suivi ?"""
        database = self.database_url.get_secret_value()  # la recherche plein texte y envoie la question
        searching = self.embedder != "bge-m3" or not _is_internal(database)
        models = {provider, self.query_rewriter} - {None}
        drafting = models != {"local"} or not _is_internal(self.local_llm_url)
        tracing = (
            self.langfuse_capture_content
            and self.langfuse_public_key is not None
            and not _is_internal(self.langfuse_base_url)
        )
        return searching or drafting or tracing

    def require(self, name: str) -> str:
        """Valeur d'un secret, ou une erreur claire si la variable manque."""
        secret: SecretStr | None = getattr(self, name)
        if secret is None:
            raise ValueError(f"variable d'environnement manquante : {name.upper()}")
        return secret.get_secret_value()


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # rempli depuis l'environnement

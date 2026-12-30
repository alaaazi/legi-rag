# Architecture

LégiRAG est un RAG : il cherche des textes dans une base, puis fait rédiger une réponse à partir d'eux.

## Vue d'ensemble

```mermaid
flowchart LR
  DILA[(Archives DILA<br/>LEGI, CASS, CAPP)] --> ING[ingestion<br/>lecture, découpage]
  ING --> EMB[embeddings]
  EMB --> PG[(Postgres<br/>pgvector + plein texte)]
  Q([Question]) --> API[API / ligne de commande]
  API --> G[assistant<br/>graphe LangGraph]
  G --> R[retrieval]
  R --> PG
  G --> LLM[modèle de langage<br/>local, Claude ou Gemini]
  D([Projet de décision]) --> API
  API --> V[drafting<br/>contrôle des références, sans IA]
  V --> PG
```

| Paquet | Rôle | Dépend de |
|---|---|---|
| `domain` | Objets métier, lecture des références juridiques, contrats (`ports.py`) | rien |
| `ingestion` | Archives DILA → documents → extraits | `domain` |
| `retrieval` | Question → extraits | `domain` |
| `assistant` | Tri, rédaction, contrôle | `domain`, `retrieval` |
| `drafting` | Contrôle des références d'un projet, lecture Word | `domain` |
| `adapters` | Postgres, embeddings, LLM, Langfuse | les contrats de `domain` |
| `interfaces` | API HTTP, page web, ligne de commande | `container` |

`container.py` est le seul endroit qui choisit les implémentations. Remplacer Gemini par un modèle local, ou
Postgres par un faux dépôt dans un test, ne touche pas au métier.

## Le parcours d'une question

```mermaid
stateDiagram-v2
  [*] --> rechercher
  rechercher --> trier : des extraits
  rechercher --> abstenir : rien
  trier --> rediger : sources pertinentes
  trier --> abstenir : aucune
  rediger --> controler
  controler --> [*] : tout est vérifié
  controler --> rediger : défauts, une seule correction
  controler --> abstenir : toujours en défaut
  abstenir --> [*]
```

1. **Rechercher.** Les références écrites dans la question (« article 700 du CPC ») sont lues par du code et
   cherchées par leur numéro, dans le bon code. La recherche hybride complète ensuite, et les articles que citent
   les arrêts les plus proches remontent ([ADR 0006](adr/0006-articles-cites-par-les-arrets.md)). Sur option, un modèle
   de langage reformule d'abord la question ([ADR 0007](adr/0007-reformuler-la-question.md)).
2. **Trier.** Le modèle écarte les sources qui emploient les mêmes mots pour une autre situation.
3. **Rédiger.** À partir des sources gardées, avec un ton différent pour un justiciable et pour un professionnel.
4. **Contrôler.** Du code, sans modèle : chaque `[n]` existe ; chaque article (numéro et code), pourvoi, date,
   durée et montant figure dans les sources ou la question ; chaque citation de 25 caractères ou plus est recopiée mot pour mot. Une réponse en
   défaut est corrigée une fois, puis écartée au profit de la liste des textes.

Ces contrôles garantissent que les références existent et viennent des sources. Ils ne garantissent pas que le
raisonnement est juste : la relecture humaine reste nécessaire.

## Fiabilité de l'index

- **Dates, pas seulement états.** Un article à l'abrogation programmée (`ABROGE_DIFF`) reste applicable jusqu'à sa
  date de fin. C'est le cas des articles actuels du code de procédure pénale, remplacés au 1er janvier 2029.
- **Idempotence.** Chaque archive est inscrite dans `legi_sync` ; relancer ne refait rien.
- **Reprise.** L'empreinte de chaque extrait évite de recalculer un embedding déjà en base.
- **Coupures réseau.** Un téléchargement interrompu reprend à l'octet où il s'est arrêté.
- **Pannes visibles.** Une page de la DILA en erreur ou vide lève une erreur, au lieu de passer pour « rien de neuf ».
- **Un index, un modèle.** Le nom du modèle d'embedding est enregistré ; en utiliser un autre est refusé.
- **Mode dégradé.** Si le fournisseur d'embeddings tombe, la recherche plein texte répond seule. Si la reformulation
  échoue, la question est cherchée telle quelle.

## Sécurité et confidentialité

- `drafting` n'appelle aucun service externe : un projet de décision ne quitte pas l'infrastructure.
- Avec une base interne, `EMBEDDER=bge-m3`, `LLM=local` et sans `QUERY_REWRITER` extérieur, les questions non plus.
- La page web ([frontend/](../frontend), compilée puis servie par l'API) ne charge rien de l'extérieur, ni police, ni script,
  et l'impose par une politique de sécurité (CSP).
- Clé API obligatoire en production, TLS imposé vers une base distante, tailles d'entrée bornées.
- Ni question ni réponse dans les journaux ; Langfuse ne reçoit que des mesures, sauf réglage explicite.

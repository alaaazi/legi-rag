# LégiRAG, un RAG sur le droit français pour les magistrats et les greffiers

LégiRAG répond à des questions de droit et vérifie les références d'un projet de décision, à partir des données officielles
de Légifrance.

Il repose sur un **RAG** (*retrieval-augmented generation*, ou génération augmentée par la recherche) : au lieu de laisser un
modèle de langage répondre de mémoire, on cherche d'abord les bons articles et arrêts dans une base, puis on lui demande de
rédiger **à partir d'eux seulement**, en citant ses sources. Un programme contrôle ensuite ce qu'il a écrit.

Le RAG est construit ici étape par étape, sans solution toute faite : import des données, découpage, index, recherche,
rédaction, contrôle, évaluation, API et interface web.

![Démonstration : une question posée, la réponse et ses sources, puis la vérification d'un projet de décision](docs/images/demonstration.gif)

*La vraie interface, pilotée par un script. La réponse est celle que Gemini 3.8 Flash a donnée pendant l'évaluation, rejouée ;
ses 19 secondes d'attente sont accélérées. Le projet de décision est fictif.*

## Ce que fait l'outil

- **Poser une question.** L'outil cherche les textes et les arrêts utiles, puis un modèle rédige une réponse sourcée. Si un
  article, un pourvoi, une date, une durée, un montant ou une longue citation ne vient ni des sources ni de la question, la
  réponse est refusée.
- **Vérifier un projet de décision.** On dépose un document Word. Chaque article et chaque pourvoi cité est recherché dans
  les textes en vigueur. L'outil signale ce qui est introuvable, imprécis ou bientôt abrogé. Cette partie n'utilise aucun
  modèle de langage, et le document n'est ni enregistré ni transmis à un service extérieur.
- **Montrer ses erreurs.** Une page affiche dix questions difficiles, les réponses de deux modèles et l'avis porté sur
  chacune.

## Comment le RAG est construit

```mermaid
flowchart TB
  subgraph P["Préparation, chaque jour"]
    direction LR
    A["Archives XML<br/>de Légifrance"] --> B["Lecture et<br/>découpage"] --> C["Embeddings<br/>bge-m3"] --> D[("Postgres<br/>pgvector + plein texte")]
  end
  subgraph R["À chaque question"]
    direction LR
    Q(["Question"]) --> S["Recherche<br/>hybride"] --> T["Tri par<br/>le modèle"] --> G["Rédaction<br/>avec sources"] --> V{"Contrôle<br/>par du code"}
    V -- "tout est vérifié" --> O(["Réponse sourcée"])
    V -- "un défaut" --> G
    V -- "encore un défaut" --> X(["Textes seuls,<br/>sans réponse"])
  end
  D --> S
```

| Étape | Ce qui est fait | Pourquoi |
|---|---|---|
| **1. Données** | Douze codes et lois, environ 12 000 arrêts, importés des archives ouvertes de la DILA et mis à jour chaque jour | Seul le texte en vigueur doit répondre |
| **2. Découpage** | Un extrait par article ; un texte long est coupé entre deux paragraphes, à 4 000 caractères. Chaque extrait commence par son code, son chapitre et son numéro | Un article isolé de son code ne veut plus rien dire |
| **3. Embeddings** | Chaque extrait devient un vecteur de 1 024 nombres qui représente son sens, avec bge-m3, calculé sur place | Trouver un texte sans employer ses mots, sans envoyer de données |
| **4. Recherche hybride** | Recherche par le sens et par les mots, fusionnées selon le rang (RRF). Un article nommé dans la question est cherché par son numéro. Les articles que citent les arrêts proches remontent | Le justiciable et la loi n'emploient pas les mêmes mots |
| **5. Reformulation** (option) | Un modèle traduit la question en termes juridiques avant la recherche | Bon article dans les 8 premiers : de 88 % à 100 % |
| **6. Rédaction** | Le modèle écarte les sources hors sujet, puis rédige avec les autres. Le modèle est interchangeable : local, Gemini ou Claude | Garder le choix entre qualité et confidentialité |
| **7. Contrôle** | Du code compare la réponse aux sources. Un défaut : une seule correction. Encore un défaut : la réponse n'est pas affichée | Un modèle peut inventer un article de loi |
| **8. Évaluation** | Questions dont la réponse est connue, séparées entre réglage et mesure | Savoir si un changement améliore vraiment l'outil |

L'enchaînement des étapes est écrit avec LangGraph. Le détail est dans [l'architecture](docs/architecture.md) et le
[guide complet](docs/guide-complet.md).

## Vérifier un projet de décision

![Un projet de décision fictif : 15 références trouvées, 3 à vérifier, le texte à gauche et la liste des points à droite](docs/images/verifier-un-projet.png)

## Où regarder dans le code

| Sujet | Fichiers |
|---|---|
| Interface en TypeScript, React et Tailwind, avec ses tests | [frontend/src](frontend/src) |
| Lien entre le texte du projet et les références contrôlées | [references.ts](frontend/src/references.ts), [Report.tsx](frontend/src/views/Report.tsx) |
| API, clé d'accès, limites de taille, en-têtes de sécurité | [api.py](src/legi_rag/interfaces/api.py) |
| Lecture d'un fichier Word (ZIP et XML), avec protection contre les fichiers piégés | [docx.py](src/legi_rag/drafting/docx.py) |
| Repérage des références dans un texte juridique | [references.py](src/legi_rag/domain/references.py), [reference_check.py](src/legi_rag/drafting/reference_check.py) |
| Import quotidien des archives XML de la DILA | [ingestion](src/legi_rag/ingestion) |
| Base Postgres, recherche par le sens et par les mots | [postgres.py](src/legi_rag/adapters/postgres.py), [service.py](src/legi_rag/retrieval/service.py) |
| Enchaînement avec un modèle de langage, et contrôle de sa réponse par du code | [graph.py](src/legi_rag/assistant/graph.py), [verification.py](src/legi_rag/assistant/verification.py) |
| Tests, types et intégration continue | [tests](tests), [ci.yml](.github/workflows/ci.yml) |
| Choix techniques expliqués pour la personne qui reprendra le projet | [docs/adr](docs/adr), [guide complet](docs/guide-complet.md) |

## Résultats mesurés

| Mesure | Résultat |
|---|---|
| Contrôle des références, sur 300 vrais arrêts | 305 références vérifiables sur 308 retrouvées ; les 3 autres sont de vraies anomalies |
| Recherche du bon article, sur 43 questions jamais utilisées pour régler l'outil | dans les 8 premiers résultats : 88 %, et 100 % avec la reformulation de la question |
| Réponses à 10 questions difficiles et nouvelles, avec Gemini 3.8 Flash | 6 justes, 3 incomplètes, 0 fausse, 1 sans réponse |

Ce test a servi à améliorer l'outil : les dates sont maintenant contrôlées, et la question restée sans réponse en reçoit une.

**Choix du modèle.** Un petit modèle qui tient sur un ordinateur portable a aussi été essayé, pour garder les questions sur
place. Avec les mêmes textes et les mêmes contrôles, il donne 3 réponses justes et 6 fausses : il n'a pas été retenu.
L'application garde une page pour comparer deux modèles.

![Page de comparaison : la grille des dix questions, puis les réponses des deux modèles à l'une d'elles](docs/images/resultats-evaluation.png)

Méthode, comparaison et limites : [évaluation](docs/evaluation.md).

## Limites connues

- Le contrôle vérifie ce qui est cité, pas le raisonnement : la relecture humaine reste nécessaire.
- L'outil donne le délai et son point de départ, mais ne calcule ni la date limite ni un montant.
- Avec Gemini, la question sort de l'infrastructure. Pour de vraies affaires, il faudrait un modèle plus grand hébergé sur
  place. Le contrôle des références, lui, fonctionne sans modèle.
- Les réponses ont été notées sans relecture par un juriste.
- La base couvre douze textes et une partie de la jurisprudence : [périmètre](docs/donnees.md).

## Démarrer

Il faut Python 3.11 ou plus, [uv](https://docs.astral.sh/uv/), Node 22 ou plus et un Postgres avec `pgvector` 0.8 ou plus.

```bash
docker compose up -d postgres
uv sync --extra local-embeddings
cp .env.example .env
(cd frontend && npm ci && npm run build)                      # page web, ensuite servie par l'API
uv run legi-rag migrate
uv run legi-rag ingest init --fonds legi                       # textes du périmètre judiciaire
uv run legi-rag ingest init --fonds cass --depuis 2018-01-01   # arrêts publiés de la Cour de cassation
uv run legi-rag ingest init --fonds capp --depuis 2022-01-01 --juridiction "Cour d'appel de Paris"
```

Les embeddings sont calculés sur place (`EMBEDDER=bge-m3`). Un processeur suffit pour les questions ; pour le premier
chargement, une carte graphique est conseillée (`EMBED_DEVICE=gpu`). Sans Docker, un
Postgres embarqué suffit pour développer : voir [dev/pglite](dev/pglite/server.mjs).

## Utiliser

```bash
uv run legi-rag ask "Quel est le délai d'appel en matière contentieuse ?" --profil professionnel
uv run legi-rag verifier projet-arret.docx      # code de sortie 2 si une référence est à vérifier
uv run legi-rag ingest update                   # chaque jour
uv run legi-rag stats

uv run uvicorn --factory legi_rag.interfaces.api:create_app
```

La page web est sur <http://127.0.0.1:8000>, la documentation de l'API sur `/docs`.

| Route | Rôle |
|---|---|
| `POST /ask` | Réponse rédigée, sourcée et contrôlée |
| `GET /modeles` | Modèle de rédaction, et second modèle s'il existe |
| `POST /search` | Extraits pertinents, sans rédaction |
| `POST /references/verifier` | Contrôle des articles et pourvois visés dans un projet |
| `POST /documents/texte` | Texte d'un document Word, sans rien conserver |
| `GET /health`, `GET /ready` | État du processus et de la base |

Avec `LLM_COMPARE=gemini`, la page propose de comparer deux modèles côte à côte, sur la même question.

Avec `QUERY_REWRITER=gemini`, un modèle traduit d'abord la question en termes juridiques. La recherche trouve alors le bon
article plus souvent, mais la question est envoyée à ce modèle : [mesures](docs/mesures/reformulation.md).

En production (`ENVIRONMENT=production`), l'en-tête `X-API-Key` est obligatoire.

## Développer

```bash
uv sync --all-extras
uv run pytest tests/unit
TEST_DATABASE_URL=postgresql://postgres:postgres@localhost:5432/test uv run pytest    # base jetable, elle est effacée
uv run ruff check . && uv run mypy
(cd frontend && npm test)
(cd frontend && npm run dev)                                 # page rechargée à chaque modification, API sur le port 8000
uv run python -m evaluation.run retrieval --jeu test
uv run python -m evaluation.run answers
uv run python -m evaluation.run references
```

## Documentation

- [Guide complet](docs/guide-complet.md) : tout le projet expliqué pas à pas, avec des diagrammes
- [Architecture](docs/architecture.md) : couches, parcours d'une question, sécurité
- [Données](docs/donnees.md) : fonds, périmètre, limites
- [Décisions d'architecture](docs/adr) : LangGraph, Postgres, jurisprudence, données personnelles, exécution locale

## Rôle de l'IA dans le développement

Le code et la documentation ont été écrits avec un assistant de programmation, Claude Code. Les tests, le typage strict, les
mesures sur de vraies données et les décisions d'architecture écrites servent à contrôler ce travail et à le rendre
vérifiable.

Données : Légifrance / DILA, Licence Ouverte 2.0. Outil indépendant, sans caractère officiel. Il ne remplace ni la lecture
des textes, ni l'avis d'un professionnel.

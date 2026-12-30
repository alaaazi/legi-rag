# Guide complet du projet

Ce guide explique le projet de bout en bout : ce qu'il fait, comment il est construit, comment les données circulent,
et ce qui a changé depuis la première version. Il ne demande aucune connaissance préalable du code.

Pour une version courte destinée aux développeurs, voir [architecture.md](architecture.md).

**Sommaire**

1. [Le projet en une minute](#1-le-projet-en-une-minute)
2. [Les mots à connaître](#2-les-mots-à-connaître)
3. [Vue d&#39;ensemble](#3-vue-densemble)
4. [Comment le code est organisé](#4-comment-le-code-est-organisé)
5. [Parcours 1 : charger les données de Légifrance](#5-parcours-1--charger-les-données-de-légifrance)
6. [La base de données](#6-la-base-de-données)
7. [Parcours 2 : répondre à une question](#7-parcours-2--répondre-à-une-question)
8. [Parcours 3 : vérifier un projet de décision](#8-parcours-3--vérifier-un-projet-de-décision)
9. [Que se passe-t-il quand quelque chose échoue ?](#9-que-se-passe-t-il-quand-quelque-chose-échoue-)
10. [Sécurité et confidentialité](#10-sécurité-et-confidentialité)
11. [Comment on sait que ça marche](#11-comment-on-sait-que-ça-marche)
12. [Ce qui a changé depuis la première version](#12-ce-qui-a-changé-depuis-la-première-version)
13. [Questions fréquentes sur les choix](#13-questions-fréquentes-sur-les-choix)
14. [Limites et suite](#14-limites-et-suite)

---

## 1. Le projet en une minute

LégiRAG aide à travailler avec le droit français. Il a deux usages :

| Usage                                                                                  | Pour qui                            | Avec une IA ?           |
| -------------------------------------------------------------------------------------- | ----------------------------------- | ----------------------- |
| **Poser une question de droit** et recevoir une réponse qui cite ses sources    | Justiciables, magistrats, greffiers | Oui                     |
| **Vérifier un projet de décision** : chaque article cité existe-t-il encore ? | Magistrats, greffiers               | Non, uniquement du code |

Les données viennent des archives officielles de Légifrance, publiées par la DILA.

L'idée directrice : **une IA peut inventer un article de loi, donc on ne lui fait jamais confiance sans vérifier.**
Elle rédige à partir de textes qu'on lui fournit, puis du code contrôle ce qu'elle a écrit. Si le contrôle échoue,
la réponse n'est pas affichée.

## 2. Les mots à connaître

| Mot | Explication simple |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| **LLM** | Modèle d'IA qui écrit du texte (Claude, Gemini, Ministral…). |
| **RAG** | On cherche d'abord les bons documents, puis on demande au LLM de répondre **à partir d'eux**. |
| **Extrait** (*chunk*) | Morceau de texte rangé dans la base : un article, ou une partie s'il est long. |
| **Embedding** | Liste de 1 024 nombres qui représente le sens d'un texte. Deux textes de sens proche ont des nombres proches. |
| **Recherche vectorielle** | Trouver les textes de sens proche, même sans mot commun. |
| **Recherche plein texte** | Trouver les textes qui contiennent les mots. |
| **Recherche hybride** | Les deux ensemble. |
| **LangGraph** | Bibliothèque qui décrit un traitement sous forme d'étapes et d'aiguillages. |
| **Langfuse** | Outil qui mesure chaque appel à l'IA (durée, jetons). Facultatif ici. |
| **DILA** | L'administration qui publie Légifrance et ses données ouvertes. |
| **LEGI, CASS, CAPP** | Les archives de la DILA : codes et lois, Cour de cassation, cours d'appel. |

## 3. Vue d'ensemble

```mermaid
flowchart TB
  subgraph personnes["Qui l'utilise"]
    P1["Magistrat, greffier"]
    P2["Justiciable"]
  end
  subgraph entrees["Portes d'entrée"]
    WEB["Page web"]
    API["API HTTP (FastAPI)"]
    CLI["Ligne de commande : legi-rag"]
  end
  subgraph metier["Le métier"]
    ASS["Assistant<br/>graphe LangGraph"]
    RET["Recherche"]
    VER["Vérification d'un projet<br/>sans IA"]
    ING["Chargement des données"]
  end
  subgraph exterieur["Services techniques"]
    PG[("Postgres<br/>+ pgvector")]
    EMB["Modèle d'embedding<br/>bge-m3, sur place"]
    LLM["Modèle de langage<br/>local, Claude ou Gemini"]
    DILA["Archives de la DILA"]
  end
  P1 --> WEB
  P2 --> WEB
  WEB --> API
  API --> ASS
  API --> VER
  API --> RET
  CLI --> ING
  CLI --> ASS
  CLI --> VER
  ASS --> RET
  ASS --> LLM
  RET --> EMB
  RET --> PG
  VER --> PG
  ING --> DILA
  ING --> EMB
  ING --> PG
```

Il y a donc trois parcours à comprendre, un par section : **charger** les données (5), **répondre** à une question (7),
**vérifier** un projet (8).

## 4. Comment le code est organisé

Le code est rangé en couches. La règle : **le métier ne connaît pas la technique.** Le cœur du projet ne sait pas s'il
parle à Postgres ou à un faux dépôt de test, ni quel modèle d'IA répond.

```text
src/legi_rag/
├── domain/          Le cœur : article, décision, lecture d'une référence juridique, contrats (ports.py)
├── ingestion/       Archives de la DILA → documents → extraits
├── retrieval/       Question → extraits pertinents
├── assistant/       Trier, rédiger, contrôler (LangGraph)
├── drafting/        Vérifier un projet de décision, lire un fichier Word
├── adapters/        La technique : Postgres, embeddings, LLM, Langfuse
├── interfaces/      API et ligne de commande ; la page web vient de frontend/ (TypeScript, React)
├── container.py     Assemble le tout : le seul endroit qui choisit les composants
└── config.py        Réglages, lus dans .env

evaluation/          Mesure de la qualité, sur des questions dont on connaît la bonne réponse
supabase/migrations/ Schéma de la base, en SQL
tests/               Tests unitaires et d'intégration
docs/adr/            Une page par décision importante, avec ses raisons
```

Les flèches se lisent « dépend de » :

```mermaid
flowchart TB
  I["interfaces"] --> C["container"]
  C --> AS["assistant"]
  C --> DR["drafting"]
  C --> IN["ingestion"]
  C --> AD["adapters"]
  AS --> RE["retrieval"]
  AS --> D["domain<br/>ne dépend de rien"]
  RE --> D
  DR --> D
  IN --> D
  AD -->|"respecte les contrats de"| D
```

Exemple concret : `domain/ports.py` déclare un contrat `LanguageModel` avec une méthode `complete()`. Claude, Gemini et le
modèle local le respectent tous les trois. Passer de l'un à l'autre se fait par une ligne dans `.env`, sans toucher au
métier. Un test vérifie que ces règles de dépendance sont respectées : si quelqu'un importe Postgres dans le métier,
il échoue.

## 5. Parcours 1 : charger les données de Légifrance

Commande : `legi-rag ingest init` la première fois, puis `legi-rag ingest update` chaque jour.

### Diagramme d'activité

```mermaid
flowchart TB
  A(["Début"]) --> B["Lire la liste des archives sur le site de la DILA"]
  B --> C{"Des archives<br/>pas encore appliquées ?"}
  C -->|non| Z(["Fin"])
  C -->|oui| D["Télécharger la plus ancienne"]
  D --> E{"Connexion coupée ?"}
  E -->|"oui : reprendre à l'octet où on s'est arrêté"| D
  E -->|non| F["Lire les fichiers XML un par un"]
  F --> G{"Texte en vigueur<br/>et dans le périmètre ?"}
  G -->|non| H["À retirer de la base s'il y était"]
  G -->|oui| I["Découper en extraits<br/>de 4000 caractères au plus"]
  I --> J{"Extrait déjà en base<br/>et inchangé ?"}
  J -->|oui| L["Garder son embedding"]
  J -->|non| K["Calculer l'embedding"]
  H --> M["Enregistrer dans Postgres"]
  L --> M
  K --> M
  M --> N{"Archive terminée ?"}
  N -->|non| F
  N -->|oui| O["Noter l'archive comme appliquée"]
  O --> C
```

### Diagramme de séquence

```mermaid
sequenceDiagram
  autonumber
  actor Op as Tâche quotidienne
  participant S as SyncService
  participant D as Site de la DILA
  participant P as IngestionPipeline
  participant E as Modèle d'embedding
  participant B as Postgres
  Op->>S: legi-rag ingest update
  S->>B: quelles archives sont déjà appliquées ?
  S->>D: liste des archives publiées
  loop pour chaque nouvelle archive
    S->>D: télécharger (avec reprise si coupure)
    S->>P: appliquer l'archive
    P->>B: le modèle d'embedding est-il celui de la base ?
    loop pour chaque lot de documents
      P->>P: lire le XML, filtrer, découper
      P->>B: empreintes des extraits déjà connus
      P->>E: embeddings des extraits nouveaux ou modifiés
      E-->>P: vecteurs
      P->>B: enregistrer et supprimer
    end
    P->>B: archive appliquée
  end
  S-->>Op: rapport
```

### Les points importants

- **Le périmètre.** Douze textes utiles dans une juridiction judiciaire : code civil, codes de procédure civile et
  pénale, code du travail, code pénal, loi sur les baux… S'y ajoutent les arrêts publiés de la Cour de cassation et
  ceux de cours d'appel. Détail dans [donnees.md](donnees.md).
- **Un arrêt est indexé par son sommaire.** Quand un vrai sommaire existe, il énonce la règle en peu de mots. Sinon, le
  texte est indexé, sans l'en-tête ni les signatures.
- **Rien n'est recalculé pour rien.** Chaque extrait a une empreinte. Si le texte n'a pas changé, son embedding est gardé.
  Relancer une commande interrompue reprend là où elle en était.
- **Pas de données sur les magistrats.** Les champs qui contiennent leurs noms ne sont jamais lus.

## 6. La base de données

Une seule base Postgres contient tout : les textes, les vecteurs et l'index plein texte.

```mermaid
erDiagram
  legi_chunks {
    text id PK "LEGIARTI…#0"
    text article_id "identifiant Légifrance"
    text text_id "le code ou la loi"
    text num "L1234-1"
    text num_norm "l1234-1, pour comparer"
    text content "texte et contexte"
    text content_hash "empreinte"
    date date_debut "en vigueur depuis"
    date date_fin "en vigueur jusqu'à"
    halfvec embedding "1024 nombres"
    tsvector fts "index plein texte"
  }
  juri_chunks {
    text id PK "JURITEXT…#0"
    text decision_id "identifiant Légifrance"
    text fund "cass, capp ou inca"
    text jurisdiction "Cour d'appel de Paris"
    date decision_date "date de la décision"
    text_array case_numbers "24-50.029"
    text content "sommaire ou texte"
    halfvec embedding "1024 nombres"
    tsvector fts "index plein texte"
  }
  legi_sync {
    text archive PK "archive déjà appliquée"
    text fund "legi, cass ou capp"
    timestamptz applied_at "quand"
  }
  index_meta {
    text key PK "réglage"
    text value "modèle d'embedding utilisé"
  }
```

Les tables ne sont pas liées entre elles : articles et décisions sont deux collections cherchées séparément.

La recherche ne garde que les textes **en vigueur aujourd'hui**, en comparant les dates. Elle est écrite en SQL dans
[002_jurisprudence_et_fusion.sql](../supabase/migrations/002_jurisprudence_et_fusion.sql).

## 7. Parcours 2 : répondre à une question

Exemple : « Quel est le délai d'appel en matière contentieuse ? »

### Diagramme d'activité

```mermaid
flowchart TB
  A(["Question"]) --> B["1. Rechercher les textes"]
  B --> C{"Des extraits trouvés ?"}
  C -->|non| X["S'abstenir :<br/>la base ne permet pas de répondre"]
  C -->|oui| D["2. Trier : l'IA écarte les textes hors sujet"]
  D --> E{"Il en reste ?"}
  E -->|non| X
  E -->|oui| F["3. Rédiger : l'IA écrit à partir de ces textes"]
  F --> G["4. Contrôler : du code vérifie la réponse"]
  G --> H{"Un défaut ?"}
  H -->|non| Y(["Réponse affichée avec ses sources"])
  H -->|"oui, première fois"| I["Renvoyer la liste des défauts à l'IA"]
  I --> F
  H -->|"oui, encore"| W["Écarter la réponse<br/>et montrer seulement les textes"]
  X --> Z(["Fin"])
  Y --> Z
  W --> Z
```

Ce schéma est exactement le graphe LangGraph de [graph.py](../src/legi_rag/assistant/graph.py).

### Diagramme de séquence

```mermaid
sequenceDiagram
  autonumber
  actor U as Utilisateur
  participant A as API
  participant G as Assistant (LangGraph)
  participant R as Recherche
  participant E as Modèle d'embedding
  participant B as Postgres
  participant L as Modèle de langage
  U->>A: POST /ask avec la question
  A->>A: vérifier la clé et la taille du texte
  A->>G: ask(question, profil)
  G->>R: rechercher
  R->>B: articles et pourvois nommés dans la question
  R->>E: vecteur de la question
  E-->>R: 1 024 nombres
  R->>B: recherche hybride dans les décisions
  R->>B: recherche hybride dans les articles
  R->>B: articles cités par les décisions les plus proches
  R-->>G: extraits, et références introuvables
  G->>L: trier : lesquels répondent vraiment ?
  L-->>G: numéros des sources à garder
  G->>L: rédiger à partir de ces sources
  L-->>G: réponse avec des renvois [1], [2]
  G->>G: contrôler la réponse, par du code
  opt un défaut est trouvé
    G->>L: corriger, avec la liste des défauts
    L-->>G: nouvelle réponse
    G->>G: contrôler encore
  end
  G-->>A: réponse, statut et sources
  A-->>U: réponse affichée
```

### Étape 1 en détail : la recherche

```mermaid
flowchart LR
  Q["Question"] --> N["Références écrites<br/>« article 700 du CPC »"]
  Q --> V["Recherche par le sens<br/>vecteurs"]
  Q --> T["Recherche par les mots<br/>plein texte"]
  Q --> J["Arrêts les plus proches"]
  N --> P["Placées en tête"]
  J --> C["Articles que ces arrêts citent"]
  V --> F["Fusion des trois classements"]
  T --> F
  C --> F
  P --> S["Extraits retenus"]
  F --> S
```

**Pourquoi passer par les arrêts ?** Une question parle de « clause pénale » ; l'article qui s'applique n'emploie pas toujours
ces mots. Mais un juge a déjà fait le lien dans un arrêt. L'outil lit donc les articles que citent les 15 arrêts les plus
proches et les fait remonter ([ADR 0006](adr/0006-articles-cites-par-les-arrets.md)).

**Sur option, la question est d'abord reformulée** (`QUERY_REWRITER`). Un modèle de langage la redit avec les mots de la loi et
propose des articles probables. Cela sert seulement à chercher : un article absent de la base est ignoré
([ADR 0007](adr/0007-reformuler-la-question.md)).

La **fusion** (méthode RRF) ne compare pas des scores de nature différente : elle compare des rangs. Chaque liste donne
`poids / (20 + rang)` point, avec un poids de 1 pour le sens, 0,7 pour les arrêts et 0,5 pour les mots. Un texte 1ᵉʳ par le
sens et 3ᵉ par les arrêts obtient 1/21 + 0,7/23 = 0,078. Un texte seulement 1ᵉʳ par le sens obtient 1/21 = 0,048. Être bien
classé dans plusieurs listes l'emporte donc.

### Étape 4 en détail : le contrôle

Le contrôle est dans [verification.py](../src/legi_rag/assistant/verification.py). Il refuse la réponse si :

- aucune source n'est citée, ou si une source `[n]` n'existe pas ;
- un article (son numéro **et** son code) ou un pourvoi cité ne figure dans aucune source ;
- une durée, un montant ou un taux ne figure ni dans les sources ni dans la question, qu'il soit écrit en chiffres ou en
  lettres ;
- une date ne figure ni dans les sources ni dans la question. Un modèle compte mal les délais : l'outil donne le délai et
  son point de départ, et laisse le calcul au lecteur ;
- une citation longue entre guillemets n'est pas recopiée mot pour mot.

**Ce que ce contrôle ne garantit pas** : que le raisonnement est juste. Une réponse peut citer le bon article et mal
l'interpréter. C'est pourquoi les sources sont toujours affichées à côté, avec un lien vers Légifrance.

## 8. Parcours 3 : vérifier un projet de décision

Une décision peut citer un article abrogé, renuméroté ou mal recopié. L'outil lit le projet, trouve chaque référence et la
cherche dans les textes en vigueur. **Aucune IA n'intervient** : le même texte donne toujours le même résultat, et le
projet ne quitte pas le serveur.

### Diagramme d'activité

```mermaid
flowchart TB
  A(["Texte ou document Word"]) --> B["Repérer chaque article et chaque pourvoi cité"]
  B --> C{"Article<br/>ou pourvoi ?"}
  C -->|pourvoi| P{"Dans la base ?"}
  P -->|oui| P1["Décision trouvée"]
  P -->|non| P2["Absente de la base,<br/>non vérifiée"]
  C -->|article| D{"Le code ou la loi<br/>est précisé ?"}
  D -->|non| D1["Texte à préciser"]
  D -->|oui| E{"Ce texte est<br/>dans la base ?"}
  E -->|non| E1["Non vérifié"]
  E -->|oui| F{"L'article existe ?"}
  F -->|non| F1["Introuvable :<br/>abrogé, déplacé ou erroné"]
  F -->|oui| G{"En vigueur<br/>aujourd'hui ?"}
  G -->|"pas encore"| G1["Entrée en vigueur différée"]
  G -->|"oui, mais une fin est prévue"| G2["Fin programmée"]
  G -->|oui| G3["En vigueur"]
  classDef alerte fill:#f8e3de,stroke:#9c2f1f,color:#1b2733
  class D1,F1,G1,G2 alerte
```

Les cases rouges sont celles que l'utilisateur doit vérifier.

### Diagramme de séquence

```mermaid
sequenceDiagram
  autonumber
  actor M as Greffier ou magistrat
  participant W as Page web
  participant A as API
  participant V as ReferenceChecker
  participant B as Postgres
  M->>W: ouvre un document Word
  W->>A: POST /documents/texte
  A-->>W: texte du document (rien n'est conservé)
  W->>A: POST /references/verifier
  A->>V: check(texte)
  V->>V: repérer les références
  V->>B: quels textes sont dans la base ?
  loop pour chaque référence
    V->>B: chercher l'article ou le pourvoi
    B-->>V: texte actuel et dates
  end
  V-->>A: statut de chaque référence
  A-->>W: résultats
  W-->>M: projet annoté et liste des points à vérifier
```

### Deux précautions

- **Le début du texte actuel est affiché.** L'article 1382 du code civil existe toujours, mais il ne parle plus de
  responsabilité depuis 2016 : la règle est à l'article 1240. Le numéro est « en vigueur », et seul l'extrait révèle l'erreur.
- **L'outil n'affirme que ce qu'il sait.** « L'article 12 du même code » demande de deviner de quel code il s'agit. Si
  l'article n'existe pas dans le code déduit, l'outil dit « à préciser », et non « introuvable ».

## 9. Que se passe-t-il quand quelque chose échoue ?

| Problème                                 | Réaction                                                                               |
| ----------------------------------------- | --------------------------------------------------------------------------------------- |
| L'IA invente un article                   | Réponse refusée, une correction demandée, puis abandon et affichage des textes seuls |
| Aucun texte ne répond                    | L'outil le dit et n'appelle pas la rédaction                                           |
| Le modèle d'embedding ne répond plus    | La recherche par les mots continue seule                                                |
| Le modèle de langage ne répond plus     | Erreur claire (503) ; la vérification de projets fonctionne toujours                   |
| La réponse de l'IA est coupée au milieu | Erreur, jamais une réponse tronquée                                                   |
| La connexion à la DILA coupe             | Reprise du téléchargement au même endroit                                            |
| La page de la DILA est vide ou change     | Erreur visible, au lieu de croire qu'il n'y a rien de neuf                              |
| Quelqu'un change de modèle d'embedding   | Refus : les anciens et nouveaux vecteurs ne sont pas comparables                        |
| Un document Word est piégé              | Lecture bornée en taille, puis refus                                                   |

## 10. Sécurité et confidentialité

- **Tout peut tourner sur place** : base, embeddings et modèle de langage. Avec une base interne, `EMBEDDER=bge-m3` et
  `LLM=local`, aucune question ne sort de l'infrastructure. Avec Claude ou Gemini, la question et les extraits leur sont
  envoyés. Avec `QUERY_REWRITER=gemini`, la question part aussi, même si la rédaction est locale. Avec une base hébergée (Supabase), la question y est envoyée pour la recherche.
- **La clé d'accès est obligatoire** en production, et la connexion à une base distante est chiffrée.
- **Ni les questions ni les réponses** n'apparaissent dans les journaux. Langfuse ne reçoit que des mesures, sauf réglage
  explicite.
- **La page web ne charge rien de l'extérieur** et affiche les contenus reçus comme du texte, jamais comme du code.
- **Pas de profilage des magistrats** : la loi l'interdit, et leurs noms ne sont pas lus
  ([ADR 0004](adr/0004-pas-de-donnees-sur-les-magistrats.md)).

## 11. Comment on sait que ça marche

| Niveau                       | Ce qu'il vérifie                                                  | Commande                                |
| ---------------------------- | ------------------------------------------------------------------ | --------------------------------------- |
| Style et types               | Code homogène, types cohérents partout                           | `ruff check .` et `mypy`            |
| 201 tests unitaires          | Chaque règle prise seule, sans base ni réseau                    | `pytest tests/unit`                   |
| 51 tests d'intégration      | Le vrai SQL sur un vrai Postgres, et l'API complète               | `pytest tests/integration`            |
| Évaluation de la recherche  | 85 questions dont on connaît le bon article                       | `python -m evaluation.run retrieval`  |
| Évaluation des réponses    | 29 questions, dont 5 sur des règles de 2026 et 8 auxquelles il **ne faut pas** répondre | `python -m evaluation.run answers`    |
| Évaluation des références | Le contrôle appliqué à de vrais arrêts                         | `python -m evaluation.run references` |

Les questions de recherche sont séparées en deux moitiés : l'une sert à régler, l'autre à mesurer. Régler et mesurer sur
les mêmes questions donnerait un résultat trop flatteur.

**Résultats du 29 décembre 2026**, détaillés dans [evaluation.md](evaluation.md) :

- **Contrôle des références** : 305 des 308 références vérifiables de 300 vrais arrêts sont retrouvées. Les 3 autres sont de
  vraies anomalies, comme un « L. » oublié.
- **Recherche** : sur des questions jamais utilisées pour régler, le bon article est dans les 8 premiers 88 % du temps.
- **Réponses** : à textes et contrôles identiques, 27 bonnes sur 29 avec Gemini 3.8 Flash, contre 17 avec un petit modèle qui
  tient sur un ordinateur portable. C'est ce qui a fait choisir Gemini. Ses deux échecs viennent de la recherche, pas de la
  rédaction. La page web permet de comparer deux modèles côte à côte (`LLM_COMPARE`).
- **Avec la reformulation de la question**, sur option : le bon article est dans les 8 premiers pour les 43 questions jamais
  vues, et Gemini donne 29 bonnes réponses sur 29 ([mesures et limites](mesures/reformulation.md)).

## 12. Ce qui a changé depuis la première version

La base d'origine contenait deux codes ; l'outil cherchait et répondait. Il fonctionnait, mais l'examen a révélé des erreurs
que rien ne signalait.

### Les défauts trouvés et corrigés

| Défaut | Conséquence | Correction |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| Les articles à **abrogation programmée** étaient ignorés | 2 993 articles pourtant en vigueur manquaient, dont l'essentiel du code de procédure pénale | Les dates font foi, pas seulement l'état |
| La recherche par les mots **dégradait** le résultat | Bon article en 1ʳᵉ position pour 19 questions sur 34, contre 33 avec les vecteurs seuls | Les mots pèsent moitié moins que le sens, et les arrêts proches aident au classement |
| Un **même numéro** dans deux codes prêtait à confusion | L'article d'un autre code pouvait passer devant | Le code cité est lu et respecté |
| **Hors périmètre**, l'outil répondait à côté | Une question sur le dépôt de garantie d'un logement recevait les règles du contrat de dépôt | Loi sur les baux ajoutée, tri des sources, abstention |
| **Rien ne vérifiait** ce que l'IA écrivait | Un article inventé pouvait être affiché | Contrôle par du code, une correction, puis abstention |
| Une **échéance mal calculée** passait le contrôle | Deux dates fausses affichées lors de l'évaluation | Une date absente des sources et de la question est refusée |
| L'API n'avait **pas d'authentification** | N'importe qui pouvait l'utiliser | Clé obligatoire en production |

### Ce qui a été construit, dans l'ordre

```mermaid
flowchart TB
  A["1. Examiner et mesurer<br/>la version d'origine"] --> B["2. Réorganiser en couches<br/>et corriger la recherche"]
  B --> C["3. Ajouter les arrêts :<br/>Cour de cassation, cours d'appel"]
  C --> D["4. Graphe LangGraph<br/>et contrôle des réponses"]
  D --> E["5. Vérification des projets<br/>pour les magistrats et greffiers"]
  E --> F["6. Tests, évaluation,<br/>intégration continue, documentation"]
  F --> G["7. Embeddings sur place,<br/>sans service extérieur"]
  G --> H["8. Essai sur de vrais arrêts,<br/>corrections"]
  H --> I["9. Page web"]
  I --> J["10. Chargement complet<br/>et mesures finales"]
```

Le projet a été développé avec l'appui d'un assistant de programmation IA. Les tests, les mesures et les décisions écrites
servent à ce que chaque choix puisse être vérifié et discuté.

## 13. Questions fréquentes sur les choix

**Pourquoi LangGraph ?** La réponse n'est pas une ligne droite : il y a des arrêts possibles et un retour en arrière. Un
graphe rend ces chemins visibles et testables. ([ADR 0001](adr/0001-langgraph-sans-langchain.md))

**Pourquoi pas LangChain ?** Le projet a besoin de trois appels simples (Claude, Gemini, modèle local). Une couche de plus
aurait ajouté des dépendances sans rien simplifier.

**Pourquoi Postgres et pas une base vectorielle spécialisée ?** Quelques dizaines de milliers d'extraits tiennent très bien
dans Postgres, qui apporte en plus les dates, les filtres et le plein texte au même endroit.
([ADR 0002](adr/0002-postgres-seul.md))

**Pourquoi indexer le sommaire des arrêts ?** Le texte complet, dix à vingt fois plus long, contient surtout les faits et la
procédure. Le sommaire énonce la règle. ([ADR 0003](adr/0003-jurisprudence-par-le-sommaire.md))

**Pourquoi un modèle d'embedding local ?** Dans une juridiction, une question peut révéler une affaire en cours. Elle ne doit
pas sortir. ([ADR 0005](adr/0005-confidentialite-et-execution-locale.md))

**Pourquoi la vérification des projets n'utilise-t-elle pas d'IA ?** La question « cet article existe-t-il ? » a une réponse
exacte. Du code la donne sans erreur de hasard, vite, et de façon explicable.

## 14. Limites et suite

- Seul le droit **en vigueur aujourd'hui** est interrogeable, pas celui d'une date passée.
- Les archives ouvertes de cours d'appel sont incomplètes. La source complète est l'API Judilibre de la Cour de cassation,
  qui demande une inscription.
- La mise à jour quotidienne automatique est prête, mais désactivée tant qu'elle n'est pas activée dans le dépôt GitHub.
- L'outil ne calcule ni les délais ni les montants : il donne la règle et les textes qui servent au calcul.
- L'outil aide à la recherche. Il ne remplace ni la lecture des textes, ni l'appréciation du juge.

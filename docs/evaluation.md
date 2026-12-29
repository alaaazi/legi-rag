# Évaluation

Mesures du 29 décembre 2026, sur la base complète : 12 textes (environ 30 400 extraits, à jour au 28 décembre 2026),
11 332 arrêts de la Cour de cassation et 678 de la cour d'appel de Paris. Tout a tourné sur un ordinateur portable, sans
service extérieur, sauf les réponses rédigées par Gemini.

Les questions, les documents récupérés, les réponses complètes et les paramètres sont dans
[evaluation-details.md](evaluation-details.md).

**Essai suivant, le même jour** : reformuler la question avant la recherche. Le bon article est alors dans les 8 premiers pour les
43 questions jamais vues, et Gemini passe de 27 à 29 bonnes réponses sur 29. Cette option est éteinte par défaut : les mesures de
cette page sont faites sans elle. Résultats et limites : [evaluation-reformulation.md](evaluation-reformulation.md).

**Dernier test, sur 10 questions nouvelles et plus difficiles** : 6 réponses justes et aucune fausse avec Gemini, 3 justes et 6 fausses
avec le petit modèle local. Il montre aussi des défauts à corriger, surtout sur les dates : [evaluation-10-questions.md](evaluation-10-questions.md).

## En bref

| Ce qui est mesuré | Résultat |
|---|---|
| Contrôle des références, sur 300 arrêts de cassation | 305 des 308 références vérifiables retrouvées ; les 3 autres sont de vraies anomalies |
| Recherche, sur 43 questions jamais utilisées pour régler | 88 % du temps, le bon article est dans les 8 premiers ; 51 % en première position |
| Réponses, avec Gemini 3.8 Flash | **27 bonnes sur 29**, aucune fausse affichée |
| Réponses, avec un petit modèle local (3 milliards de paramètres) | 17 bonnes sur 29 |

Le contrôle des références donne déjà des résultats fiables. La recherche est bonne, avec des oublis. **La qualité de la
rédaction dépend surtout du modèle** : à textes et contrôles identiques, on passe de 59 % à 93 %. Le petit modèle local ne
suffit pas pour un usage réel. Gemini convient à une démonstration, mais il reçoit la question : pour de vraies affaires,
il faut un modèle plus grand hébergé sur place, à mesurer avec les mêmes questions.

## 1. Contrôle des références

`python -m evaluation.run references` applique l'outil à 300 arrêts de cassation publiés depuis 2023, toujours les mêmes,
pris sans choisir. Ces arrêts sont relus avec soin : une alerte y est, en principe, une erreur de l'outil. Les trois
références signalées ont été relues dans le texte des arrêts :

- « article 1226-14 du code du travail » : le « L. » manque dans l'arrêt ;
- articles 526 et 905-2 du code de procédure civile : ils ne sont plus en vigueur, l'arrêt appliquait l'ancien texte.

Sur les 576 références lues, 187 visent un texte qui n'est pas dans la base et 81 ne précisent pas leur code : l'outil le dit
et ne conclut pas.

## 2. Recherche

85 questions, dont on connaît l'article attendu, réparties en deux moitiés. Les réglages ont été choisis sur la première.
La seconde n'a servi qu'à mesurer : trois passages, après des corrections du code sans rapport avec ces questions, ont donné
91 %, 91 % puis 88 % dans les 8 premiers. Le tableau montre le dernier, celui du code livré.

| Moitié | Système | Rang 1 | Rang ≤ 3 | Rang ≤ 8 | MRR |
|---|---|---|---|---|---|
| Réglage (42) | mots seuls | 21 % | 40 % | 57 % | 0,33 |
| Réglage (42) | sens seul (vecteurs) | 40 % | 55 % | 74 % | 0,50 |
| Réglage (42) | **recherche complète** | **69 %** | **79 %** | **93 %** | **0,76** |
| Jamais vues (43) | mots seuls | 30 % | 47 % | 56 % | 0,39 |
| Jamais vues (43) | sens seul (vecteurs) | 47 % | 67 % | 84 % | 0,58 |
| Jamais vues (43) | **recherche complète** | **51 %** | **74 %** | **88 %** | **0,64** |

« MRR » : moyenne de 1/rang ; 1 veut dire que le bon article est toujours premier.

Ce que ces chiffres montrent :

- **L'objectif de 90 % dans les 8 premiers n'est pas atteint** sur les questions jamais vues.
- **Le gain annoncé par la moitié de réglage est trop optimiste.** Il est net sur ces questions, et bien plus modeste sur
  les autres. C'est la raison d'être de cette séparation.
- **Les questions en langage courant restent les plus difficiles** (72 % dans les 8 premiers, contre 100 % pour celles d'un
  professionnel) : « Combien dure le congé paternité ? » ne trouve pas l'article L. 1225-35.
- Avec 43 questions, un écart de deux ou trois points correspond à une seule question. Il ne prouve rien.

## 3. Réponses

29 questions : 16 courantes, 8 auxquelles la base ne permet pas de répondre, 5 sur des règles entrées en vigueur en 2026. Des
règles fixes jugent la réponse (article cité, information attendue, abstention), et non un autre modèle.

Les deux modèles ont reçu les mêmes textes, les mêmes consignes et les mêmes contrôles.

| Questions | Petit modèle local | Gemini 3.8 Flash |
|---|---|---|
| 16 courantes | 9 | 14 |
| 8 sans réponse dans la base | 6 | 8 |
| 5 sur des règles de 2026 | 2 | 5 |
| **Bonnes réponses, sur 29** | **17 (59 %)** | **27 (93 %)** |
| Refus à tort | 5 | 1 |
| Réponses fausses ou incomplètes | 7 | 1, qui signale elle-même ce qui manque |
| Temps médian, sans la recherche | 11 s | 12 s |
| Coût des 29 questions | 0 | 0,26 $ (prix de décembre 2026) |

Modèle local : Ministral 3 3B, compressé pour tenir dans 4 Go de mémoire graphique. Une seule série pour Gemini, dont toutes
les réponses ont été relues.

- **Avec Gemini, les deux échecs restants viennent de la recherche** : l'article attendu n'était pas parmi les textes fournis
  (dépôt de garantie, vol simple). Améliorer encore les réponses demande donc d'améliorer la recherche.
- **L'article attendu était parmi les sources pour 19 des 21 questions.** Les erreurs du petit modèle viennent donc surtout de
  la rédaction. Exemple : pour le délai d'appel, le modèle retient un cas particulier (15 jours, compétence) au lieu de l'article 538.
- **Les contrôles arrêtent une partie des erreurs.** Le petit modèle écrivait « quatorze jours » pour se rétracter d'une rupture
  conventionnelle (la loi dit quinze) : la durée ne figure dans aucune source, la réponse est refusée et les textes sont
  affichés seuls.
- **Ils ne les arrêtent pas toutes.** Une réponse peut citer un vrai article et une vraie durée, et mal les relier. Avec le
  petit modèle, sept réponses sur 29 sont fausses ou incomplètes sans avoir été arrêtées. La relecture humaine reste indispensable.
- Ces 29 questions ont servi à corriger les consignes et les contrôles : le score sur des questions nouvelles peut être plus
  bas. Une bonne réponse au sens de ces règles peut aussi contenir une phrase secondaire maladroite.

### Comparaison avec un assistant grand public

15 questions du même type, dont les 5 sur des règles de 2026, ont été posées une fois à Claude, sur claude.ai, sans
recherche web. C'est une observation, pas un banc d'essai.

| Questions | Claude seul, sans les textes | LégiRAG, petit modèle | LégiRAG, Gemini 3.8 Flash |
|---|---|---|---|
| Règles de 2026 (5) | 3 règles justes, aucun article exact | 2 complètes, avec l'article | 5 complètes, avec l'article |

Sur 10 règles connues de longue date, Claude seul a donné 10 bonnes réponses.

Un grand modèle connaît déjà le droit courant. L'apport d'un outil comme celui-ci est ailleurs : textes à jour, sources
vérifiables, exécution sur place, et contrôle d'un projet sans IA.

## 4. Pas encore mesuré

- La rédaction avec Claude, ou avec un modèle local de 20 milliards de paramètres et plus.
- L'usage par de vrais magistrats et greffiers : les questions ont été écrites pour l'évaluation, sans eux.
- La tenue en charge avec plusieurs utilisateurs.

## Refaire les mesures

```bash
uv run python -m evaluation.run references
uv run python -m evaluation.run retrieval --jeu test
uv run python -m evaluation.run answers
```

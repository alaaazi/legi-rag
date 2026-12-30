# Évaluation

Mesures des 29 et 30 décembre 2026, sur la base complète : 12 textes de loi (environ 30 400 extraits), 11 332 arrêts de la
Cour de cassation et 678 de la cour d'appel de Paris. Les questions, les textes trouvés et les réponses complètes sont dans
[mesures](mesures/README.md).

## En bref

| Ce qui est mesuré | Résultat |
|---|---|
| Contrôle des références, sur 300 vrais arrêts | 305 références vérifiables sur 308 retrouvées ; les 3 autres sont de vraies anomalies |
| Recherche du bon article, sur 43 questions jamais utilisées pour régler l'outil | dans les 8 premiers : 88 %, et 100 % avec la reformulation de la question |
| Réponses à 10 questions difficiles et nouvelles, avec Gemini 3.8 Flash | 6 justes, 3 incomplètes, 0 fausse, 1 sans réponse |
| Réponses à 29 questions plus simples, qui ont servi aux réglages | 27 justes, et 29 avec la reformulation |

- Le contrôle des références est fiable, et ne dépend d'aucun modèle de langage.
- La qualité des réponses dépend surtout du modèle de rédaction : Gemini a été [retenu après comparaison](#4-choix-du-modèle).
- **Aucun juriste n'a relu les réponses.** Ces mesures donnent une tendance, pas un taux de réussite en usage réel.

## 1. Contrôle des références

L'outil est appliqué à 300 arrêts de cassation publiés depuis 2023, pris sans choisir. Ces arrêts sont relus avec soin : une
alerte y est, en principe, une erreur de l'outil. Les trois références signalées ont été relues :

- « article 1226-14 du code du travail » : le « L. » manque dans l'arrêt ;
- articles 526 et 905-2 du code de procédure civile : ils ne sont plus en vigueur, l'arrêt appliquait l'ancien texte.

Sur les 576 références lues, 187 visent un texte absent de la base et 81 ne précisent pas leur code : l'outil le dit et ne
conclut pas.

## 2. Recherche

85 questions dont l'article attendu est connu, en deux moitiés : 42 pour choisir les réglages, 43 pour mesurer seulement.
Voici les résultats sur ces 43 questions.

| Système | 1ᵉʳ | 3 premiers | 8 premiers | MRR |
|---|---|---|---|---|
| Mots seuls | 30 % | 47 % | 56 % | 0,39 |
| Sens seul (vecteurs) | 47 % | 67 % | 84 % | 0,58 |
| Recherche hybride | 51 % | 74 % | 88 % | 0,64 |
| **Recherche hybride et reformulation de la question** | **79 %** | **98 %** | **100 %** | **0,88** |

« MRR » : moyenne de 1/rang ; 1 veut dire que le bon article est toujours premier.

- **Chaque étape apporte un gain**, le plus fort en langage courant : de 72 % à 100 % dans les 8 premiers.
- **La séparation en deux moitiés est utile.** Sur les questions de réglage, la recherche hybride atteint 93 % : ce chiffre
  aurait été trop optimiste.
- **Le gain de la reformulation est sans doute plus faible sur un point rare.** Ces articles sont connus, et Gemini les a
  appris. La question lui est aussi envoyée : l'option est éteinte par défaut.
- Avec 43 questions, une seule question compte pour plus de deux points.

Détail : [reformulation](mesures/reformulation.md).

## 3. Réponses

**29 questions simples**, jugées par des règles fixes (article cité, information attendue, abstention) : 16 courantes, 8 sans
réponse dans la base, 5 sur des règles entrées en vigueur en 2026. Gemini réussit 27 questions, puis 29 avec la reformulation.
Ses deux échecs venaient de la recherche. Il s'abstient bien sur les 8 questions sans réponse. Ces questions avaient servi à
régler les consignes, d'où le second test. Détail : [29 questions](mesures/29-questions.md).

**10 questions difficiles, jamais vues**, avec des pièges : article renuméroté, règle entrée en vigueur entre-temps, délai à
compter, exception. Les réponses attendues ont été écrites à partir des textes de la base, avant de lire celles des modèles ; une
seule a dû être rectifiée ensuite.

| Réponses de Gemini 3.8 Flash | Premier passage | Après correction |
|---|---|---|
| Justes | 6 | 6 |
| Incomplètes | 3 | 4 |
| Fausses | 0 | 0 |
| Sans réponse | 1 | 0 |

Ce test a révélé deux défauts, corrigés depuis :

- **Le contrôle ne vérifiait pas les dates.** Un modèle compte mal les délais, et deux échéances fausses sont passées. Une date
  absente des sources et de la question est maintenant refusée. Le nouveau contrôle, repassé sur 94 réponses enregistrées,
  arrête ces deux dates et n'en refuse aucune autre.
  Au second passage, le petit modèle local a encore calculé trois dates : toutes ont été refusées.
- **Une question provoquait une erreur** : la réflexion du modèle épuisait la limite de longueur. La limite a été relevée, et le
  modèle a pour consigne de donner le délai et son point de départ, sans calculer.

Seul le premier passage est une mesure sur des questions neuves ; le second vérifie les corrections. Les scores de Gemini sur
les 29 questions datent d'avant ce changement de consigne. Repassées avec le petit modèle local, ces questions ne montrent aucun
recul : 23 réponses justes, contre 20 avant, avec la reformulation et à textes identiques. Détail : [10 questions](mesures/10-questions.md).

## 4. Choix du modèle

L'outil accepte un modèle local, Gemini ou Claude. Un modèle local garde la question sur place : Ministral 3 3B, qui tient sur
un ordinateur portable, a donc été essayé avec les mêmes textes, les mêmes consignes et les mêmes contrôles.

| | Ministral 3 3B, local | Gemini 3.8 Flash |
|---|---|---|
| 29 questions simples | 17 justes | 27 justes |
| 10 questions difficiles, premier passage | 3 justes, 6 fausses | 6 justes, 0 fausse |
| Temps médian, sans la recherche | 11 s | 12 s |
| Coût d'une réponse | 0 | environ 0,01 $ |

**Ce petit modèle n'a pas été retenu** : il a sous les yeux le bon article, mais retient souvent un cas particulier à la place de
la règle. Gemini convient à une démonstration. Pour de vraies affaires, il faudrait un modèle plus grand hébergé sur place, à
mesurer avec les mêmes questions.

## 5. Ce que les contrôles garantissent

Les contrôles arrêtent un article, un pourvoi, une date, une durée ou un montant inventé, et une citation modifiée. Ils
n'arrêtent pas une réponse qui cite un vrai article et une vraie durée, mais les relie mal. La relecture humaine reste
indispensable.

## 6. Pas encore mesuré

- L'usage par de vrais magistrats et greffiers : les questions ont été écrites sans eux.
- La rédaction avec Claude, ou avec un modèle local de 20 milliards de paramètres et plus.
- La tenue en charge avec plusieurs utilisateurs.

## Refaire les mesures

```bash
uv run python -m evaluation.run references
uv run python -m evaluation.run retrieval --jeu test
uv run python -m evaluation.run answers
```

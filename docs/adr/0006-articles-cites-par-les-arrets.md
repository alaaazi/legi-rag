# 0006 — Faire remonter les articles que citent les arrêts proches

**Statut** : accepté

**Contexte.** Une question parle de « clause pénale » ou de « locataire qui ne paie plus » ; l'article qui
s'applique emploie souvent d'autres mots. La recherche par le sens et par les mots le trouvait, mais trop bas
dans la liste.

**Décision.** La base contient déjà des milliers d'arrêts où un juge a relié une situation à un article. Pour
chaque question, l'application cherche les 15 arrêts les plus proches, lit par code les articles qu'ils citent,
et ajoute à leur score un troisième terme, à côté du sens et des mots. Aucun modèle supplémentaire.

**Autres voies.** Un modèle de reclassement (bge-reranker-v2-m3) a été écarté sans mesurer sa qualité : sur un
processeur portable, il ajouterait une vingtaine de secondes par question. La traduction de la question en
termes juridiques par un modèle de langage ajouterait un appel, et une sortie difficile à contrôler.

**Conséquences.** Le gain dépend de la jurisprudence chargée : une règle récente, sans arrêt, n'en profite pas.
Un article très souvent cité (procédure, frais) peut remonter à tort ; le tri des sources par le modèle vient
ensuite. Les réglages et les mesures sont dans [evaluation.md](../evaluation.md).

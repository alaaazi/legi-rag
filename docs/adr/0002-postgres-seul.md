# 0002 — Postgres pour les vecteurs, le plein texte et le suivi

**Statut** : accepté

**Contexte.** La recherche combine sens, mots exacts, numéro d'article, dates de vigueur et filtres.

**Décision.** Une seule base : Postgres avec `pgvector` (`halfvec`, index HNSW) et la recherche plein texte
française. La fusion est une fonction SQL. Pas de base vectorielle séparée.

**Conséquences.** Une transaction couvre un lot entier, une seule sauvegarde suffit, et l'app peut appeler la
recherche en RPC. À plusieurs millions d'extraits, la taille de l'index HNSW en mémoire serait à surveiller.

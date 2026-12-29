# 0005 — Tout peut s'exécuter sur place

**Statut** : accepté

**Contexte.** Une question ou un projet de décision peut révéler une affaire en cours.

**Décision.** Embeddings (`bge-m3`) et rédaction (`LLM=local`, tout serveur compatible OpenAI) peuvent tourner dans
l'infrastructure. C'est la configuration de `.env.example`. Le contrôle des références n'utilise aucun modèle.
Claude et Gemini restent disponibles pour des usages sur données publiques.

**Conséquences.** Un modèle local plus petit peut rédiger moins bien. Le choix se fait en lançant
`evaluation.run answers` sur chaque candidat, et les contrôles restent les mêmes.

# 0007 — Reformuler la question en termes juridiques, sur option

**Statut** : accepté, éteint par défaut

**Contexte.** Sur 43 questions jamais utilisées pour régler, la recherche manquait le bon article cinq fois, toujours pour
une question en langage courant. Les deux erreurs restantes de Gemini à la rédaction venaient de là.
L'[ADR 0006](0006-articles-cites-par-les-arrets.md) avait écarté cette voie : un appel de plus, une sortie difficile à contrôler.

**Décision.** Avec `QUERY_REWRITER`, un modèle de langage redit la question avec les mots de la loi et propose jusqu'à cinq
articles. La question d'origine reste cherchée. Les deux recherches s'additionnent, puis les articles proposés gagnent des
points **s'ils existent dans la base et sont en vigueur**.

**Réponse à l'objection de l'ADR 0006.** Rien de ce que propose le modèle n'atteint la réponse : il change l'ordre des
textes, pas leur contenu. Un article inventé est ignoré. La sortie est bornée, et une sortie illisible ou une panne ramène à
la recherche ordinaire.

**Conséquences.** Le bon article est dans les 8 premiers pour les 43 questions, contre 38 avant. La recherche prend environ
3 secondes de plus et coûte environ 0,0006 $ par question avec Gemini 3.8 Flash. **La question sort de l'infrastructure** si le modèle
est extérieur : c'est pourquoi l'option est éteinte par défaut, et la page web le signale. Les articles proposés viennent de la
mémoire du modèle : le gain est plus faible pour une règle récente. Mesures et limites :
[evaluation-reformulation.md](../evaluation-reformulation.md).

# 0001 — LangGraph pour l'enchaînement, sans les composants LangChain

**Statut** : accepté

**Contexte.** Une réponse n'est pas une ligne droite : elle peut s'arrêter faute de source, ou être corrigée après
contrôle. Il faut des branches, une boucle bornée et un état lisible.

**Décision.** Le parcours est un graphe LangGraph. Les appels aux modèles, la recherche et les consignes sont du code
du projet, derrière de petits contrats. Les composants LangChain (loaders, retrievers, chains) ne sont pas utilisés ;
`langchain-core` n'est présent que comme dépendance de LangGraph.

**Conséquences.** Le parcours se lit et se teste étape par étape. Trois adaptateurs de modèle à maintenir, une
centaine de lignes. Si le graphe redevenait linéaire, une simple fonction suffirait et LangGraph serait à retirer.

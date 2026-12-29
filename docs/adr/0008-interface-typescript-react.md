# 0008 — Interface en TypeScript, React et Tailwind

**Contexte.** La première page web tenait en trois fichiers sans outil de compilation. Le rapport de vérification est devenu
interactif : le texte et la liste des points se répondent, les points traités sont suivis, deux modèles sont comparés.
Tenir cet état à la main dans la page devenait fragile, et rien ne contrôlait la forme des données de l'API.

**Décision.** L'interface est écrite en TypeScript strict avec React et Tailwind, dans `frontend/`. Vite la compile en
fichiers statiques que FastAPI sert à la même adresse que l'API. Il n'y a ni second serveur, ni routeur, ni bibliothèque
d'état. Les polices sont incluses.

**Conséquences.**

- Il faut Node pour compiler, pas pour faire tourner l'application. La page compilée n'est pas dans git : l'image Docker et
  l'intégration continue la produisent.
- La page ne contacte que son propre serveur : elle fonctionne sur un réseau fermé.
- Les types de `frontend/src/api.ts` sont écrits à la main. Changer un modèle de l'API demande de les changer aussi.

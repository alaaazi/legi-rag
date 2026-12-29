# Données

Source : [données ouvertes de la DILA](https://echanges.dila.gouv.fr/OPENDATA/), sous Licence Ouverte 2.0.
Mention à afficher : « Légifrance / DILA ».

| Fonds | Contenu | Dans la base par défaut |
|---|---|---|
| `LEGI` | Codes, lois et règlements consolidés | Les 12 textes du périmètre judiciaire |
| `CASS` | Cour de cassation, arrêts publiés au bulletin | À partir de la date choisie |
| `CAPP` | Cours d'appel, sélection | Par juridiction et à partir de la date choisie |
| `INCA` | Cour de cassation, arrêts inédits | Lisible, non chargé |

## Périmètre judiciaire

Code civil, code de procédure civile, code des procédures civiles d'exécution, code de l'organisation judiciaire,
code pénal, code de procédure pénale, code de la justice pénale des mineurs, code du travail, loi du 6 juillet 1989
(baux d'habitation), loi du 5 juillet 1985 (accidents de la circulation), loi du 10 juillet 1991 et décret du
28 décembre 2020 (aide juridictionnelle).

La liste est dans `src/legi_rag/domain/codes.py`. Une quarantaine de textes y sont reconnus ; citer un texte reconnu
mais non chargé donne « absent de la base », jamais l'article homonyme d'un autre code.

## Limites connues

- `CAPP` n'est pas exhaustif et s'arrête en 2023 pour l'essentiel. Les arrêts récents de cours d'appel sont dans
  Judilibre, l'API de la Cour de cassation, qui demande une inscription.
- Seule la version en vigueur aujourd'hui est interrogeable, pas « le droit applicable en 2019 ».
- Les barèmes publiés hors de Légifrance (pensions alimentaires, indemnisation) ne sont pas inclus.
- Les conventions collectives (`KALI`) et la jurisprudence administrative (`JADE`) ne sont pas incluses.

# Évaluation : reformuler la question avant la recherche

Essai du 29 décembre 2026. La question est d'abord traduite en termes juridiques par Gemini 3.8 Flash, puis cherchée.
État précédent : [evaluation.md](evaluation.md) et [evaluation-details.md](evaluation-details.md).
Décision technique : [ADR 0007](adr/0007-reformuler-la-question.md).

**Sommaire** : [Résultat](#1-résultat) · [Pourquoi](#2-pourquoi-cet-essai) · [Méthode](#3-ce-qui-a-été-fait) ·
[Recherche](#4-mesures-de-la-recherche) · [Réponses](#5-mesures-des-réponses) · [Coût et temps](#6-coût-temps-et-confidentialité) ·
[Limites](#7-limites) · [Refaire](#8-activer-et-refaire-les-mesures) · [Les 85 questions de recherche](#9-les-85-questions-de-recherche) ·
[Les 29 réponses](#10-les-29-questions-documents-et-réponses)

## 1. Résultat

| | Avant | Avec reformulation |
|---|---|---|
| Bon article dans les 8 premiers, 43 questions jamais vues | 38 sur 43 (88 %) | **43 sur 43 (100 %)** |
| Bon article en première place, mêmes questions | 22 sur 43 (51 %) | **34 sur 43 (79 %)** |
| Bonnes réponses de Gemini 3.8 Flash | 27 sur 29 | **29 sur 29** |
| Bonnes réponses du petit modèle local, avec les documents trouvés grâce à Gemini | 17 sur 29 | **20 sur 29** |

La reformulation corrige les oublis de la recherche, qui étaient la cause des deux dernières erreurs de Gemini. Le petit modèle
local progresse un peu, mais garde ses erreurs de rédaction : de meilleurs documents ne suffisent pas.

**Ces scores sont probablement optimistes.** Les questions portent surtout sur des articles connus, que Gemini a appris. Voir les
[limites](#7-limites).

## 2. Pourquoi cet essai

La recherche manquait le bon article pour 5 des 43 questions jamais vues, toutes en langage courant. « Mon propriétaire peut-il
garder le dépôt de garantie ? » ramenait des articles sur la propriété, les garanties et le dépôt d'objets, mais pas l'article 22
de la loi du 6 juillet 1989.

## 3. Ce qui a été fait

1. Gemini reçoit la question et la liste des 12 textes de la base. Il ne reçoit aucun extrait et ne répond pas à la question.
2. Il rend des **termes** juridiques (30 mots au plus) et jusqu'à **5 articles probables**.
3. L'application cherche la question d'origine **et** les termes, puis additionne les scores.
4. Les articles proposés gagnent des points, seulement s'ils existent dans la base et sont en vigueur.
5. La suite ne change pas : tri, rédaction, contrôle.

Exemple réel, pour le dépôt de garantie :

- termes : « restitution du dépôt de garantie par le bailleur, retenues et dégradations locatives, état des lieux de sortie » ;
- articles : article 22 — Loi n° 89-462 du 6 juillet 1989, article 7 — Loi n° 89-462 du 6 juillet 1989, article 3-2 — Loi n° 89-462 du 6 juillet 1989, article 1730 — Code civil, article 1731 — Code civil.

**Une proposition de Gemini n'est jamais une source.** Elle change l'ordre des textes trouvés. Un article inventé est ignoré. Si
Gemini tombe en panne ou rend un texte illisible, la recherche ordinaire répond.

| Paramètre | Valeur |
|---|---|
| Modèle | Gemini 3.8 Flash, température 0, réflexion réduite (`low`) |
| Poids de la question d'origine | 1 |
| Poids des termes | 1 |
| Poids des articles proposés | 1, soit `1 / (20 + rang)` |
| Autres réglages | inchangés, voir [evaluation-details.md](evaluation-details.md#2-paramètres) |
| Consigne et lecture de la sortie | [rewriting.py](../src/legi_rag/retrieval/rewriting.py) |

**Précautions.** Le premier exemple écrit dans la consigne reprenait par erreur la situation d'une question de test (une maison
héritée, article 815). Il a été remplacé avant toute mesure. Les poids ont été choisis sur les 42 questions de réglage, puis les 43 autres ont été mesurées une
seule fois.

## 4. Mesures de la recherche

| Moitié | Système | Rang 1 | Rang ≤ 3 | Rang ≤ 8 | MRR |
|---|---|---|---|---|---|
| Réglage (42) | sans reformulation | 69 % | 79 % | 93 % | 0,76 |
| Réglage (42) | termes juridiques seuls | 79 % | 93 % | 100 % | 0,87 |
| Réglage (42) | articles proposés seuls | 86 % | 95 % | 100 % | 0,91 |
| Réglage (42) | **termes et articles (retenu)** | 93 % | 98 % | 100 % | 0,96 |
| Jamais vues (43) | sans reformulation | 51 % | 74 % | 88 % | 0,64 |
| Jamais vues (43) | termes juridiques seuls | 60 % | 86 % | 95 % | 0,74 |
| Jamais vues (43) | articles proposés seuls | 72 % | 95 % | 100 % | 0,84 |
| Jamais vues (43) | **termes et articles (retenu)** | 79 % | 98 % | 100 % | 0,88 |

« MRR » : moyenne de 1/rang ; 1 veut dire que le bon article est toujours premier.

Par type de question, sur les 43 jamais vues :

| Type | Questions | Rang 1, avant → après | Rang ≤ 8, avant → après | MRR, avant → après |
|---|---|---|---|---|
| langage courant | 18 | 33 % → 72 % | 72 % → 100 % | 0,46 → 0,85 |
| langage professionnel | 18 | 56 % → 83 % | 100 % → 100 % | 0,70 → 0,90 |
| mots-clés | 3 | 67 % → 67 % | 100 % → 100 % | 0,78 → 0,83 |
| référence | 4 | 100 % → 100 % | 100 % → 100 % | 1,00 → 1,00 |

- Le gain est le plus fort en langage courant, là où la recherche échouait.
- Sur les 43 questions, 17 montent, 25 ne bougent pas et 1 descend. Celle qui descend (rester en indivision) passe du rang 2 au rang 4 et
  reste donc parmi les documents fournis.
- Gemini a proposé l'article attendu pour 42 questions sur 42, puis pour 43 sur 43. Il connaît donc déjà ces articles. Avec les
  termes seuls, sans les numéros qu'il propose, le bon article est dans les 8 premiers 95 % du temps.
- Le vrai code et le calcul de cet essai donnent le même classement sur 15 questions vérifiées, sur 15.

## 5. Mesures des réponses

Mêmes 29 questions, mêmes consignes, mêmes contrôles que l'évaluation précédente. Seuls les documents fournis changent.

| Questions | Local, avant | Local, après | Gemini, avant | Gemini, après |
|---|---|---|---|---|
| 16 courantes | 9 | 12 | 14 | 16 |
| 8 sans réponse dans la base | 6 | 6 | 8 | 8 |
| 5 sur des règles de 2026 | 2 | 2 | 5 | 5 |
| **Total sur 29** | 17 | 20 | 27 | 29 |
| Temps médian, sans la recherche | 11 s | 9 s | 12 s | 12 s |

- **L'article attendu est maintenant parmi les documents pour 21 questions sur 21**, contre 19 avant, et en première place parmi
  les articles pour 16, contre 11.
- Gemini corrige ses deux échecs, le dépôt de garantie et le vol simple. Il continue de s'abstenir sur les 8 questions sans réponse
  dans la base, alors qu'il reçoit plus de textes proches.
- **Modèle local** : questions gagnées : 2, 5, 8, 11, 16 ; questions perdues : 3, 10 (numéros de la [partie 10](#10-les-29-questions-documents-et-réponses)).
- **Le modèle local refuse encore à tort.** Deux de ses refus viennent d'un contrôle trop strict : il écrit « 24 mois » quand la loi dit
  « deux ans », et « un mois » quand elle dit « dans le mois ». Le contrôle compare les mots, sans convertir.
- **Les règles de 2026 n'y gagnent presque rien.** Pour trois sur cinq, Gemini ne connaît pas le nouvel article et en propose d'autres.
  Rang de l'article attendu, avant → après : 2 → 2, 4 → 4, 1 → 3, 2 → 1, 1 → 3. Il reste parmi les documents fournis.

Des règles fixes jugent les réponses : article cité, information attendue, abstention. Les 21 réponses de fond de Gemini ont aussi
été relues par l'assistant de programmation qui a mené l'essai, sans y trouver de règle fausse. **Aucun juriste ne les a relues.**

## 6. Coût, temps et confidentialité

| Étape de l'essai | Appels | Coût |
|---|---|---|
| Premier essai de la consigne | 3 | 0,0066 $ |
| Essai avec réflexion réduite | 1 | 0,0005 $ |
| Reformulation des 42 questions de réglage | 42 | 0,0259 $ |
| Reformulation des 43 questions jamais vues | 43 | 0,0259 $ |
| Reformulation des 29 questions | 29 | 0,0175 $ |
| Réponses aux 29 questions, tri compris | 52 | 0,2850 $ |
| **Total** | **170** | **0,36 $** (plafond fixé : 0,50 $) |

Prix de décembre 2026 : 0,75 $ par million de jetons en entrée, 3,75 $ en sortie. Ils doublent au 1er janvier 2027.

- **En usage** : une reformulation coûte environ 0,0006 $, contre environ 0,01 $ pour une réponse rédigée par Gemini.
- **Temps** : environ 3 secondes de plus par question. L'appel à Gemini a pris 2 secondes, mesurées une fois ; la seconde recherche
  ajoute 1 seconde (médiane de 1,3 à 2,3 s sur un ordinateur portable).
- **Confidentialité** : avec un modèle extérieur, **la question sort de l'infrastructure**, même si la réponse est rédigée sur place.
  L'option est donc éteinte par défaut, et la page web signale cet envoi.

## 7. Limites

- **Gemini connaît déjà la réponse à beaucoup de ces questions.** Elles visent des articles célèbres. Sur un point rare ou une règle
  récente, le gain sera plus faible.
- **29 sur 29 ne veut pas dire 100 % en usage réel.** Avec 29 réussites sur 29, un taux réel de 90 % reste possible. Ces questions ont
  aussi servi à régler les consignes et les contrôles de rédaction, et 11 d'entre elles figurent aussi parmi les 85 questions de recherche.
- **100 % sur 43 questions** laisse aussi possible un taux réel de 93 % environ.
- **Les 43 questions ne sont plus tout à fait neuves.** Elles n'ont servi ni à écrire la consigne ni à choisir les poids, mais leurs
  échecs, déjà connus, ont donné l'idée de cet essai. Il faudrait de nouvelles questions pour confirmer.
- Les questions ont été écrites pour l'évaluation, sans magistrat ni greffier.
- Une seule série de mesures : la variation d'un passage à l'autre n'est pas connue.
- La reformulation par un modèle local, qui garderait la question sur place, n'a pas été mesurée.

## 8. Activer et refaire les mesures

Dans `.env` :

```bash
QUERY_REWRITER=gemini
GEMINI_MODEL=gemini-3.8-flash
```

```bash
uv run python -m evaluation.run retrieval --jeu test   # environ 0,03 $
uv run python -m evaluation.run answers                # environ 0,30 $ avec LLM=gemini
```

Sans `QUERY_REWRITER`, l'application se comporte comme avant.

## 9. Les 85 questions de recherche

Rang de l'article attendu parmi les 8 articles rendus. « Absent » : il n'y est pas.

### Les 43 questions jamais vues

| Question | Type | Attendu | Avant | Après | Termes proposés par Gemini |
|---|---|---|---|---|---|
| Je démissionne de mon CDI, quel préavis dois-je respecter ? | langage courant | L1237-1 (Code du travail) | 5 | 1 | résiliation du contrat de travail à durée indéterminée à l'initiative du salarié, démission, existence et durée du préavis |
| Combien de jours de congés payés je gagne par mois ? | langage courant | L3141-3 (Code du travail) | 1 | 1 | durée du congé annuel payé acquis par mois de travail effectif par le salarié |
| Quelle est la durée légale du travail par semaine ? | langage courant | L3121-27 (Code du travail) | 1 | 1 | durée légale du travail effectif hebdomadaire des salariés |
| Combien d'heures de repos entre deux journées de travail ? | langage courant | L3131-1 (Code du travail) | 3 | 1 | durée minimale du repos quotidien du salarié entre deux périodes de travail |
| Combien de jours pour se rétracter d'une rupture conventionnelle ? | langage courant | L1237-13 (Code du travail) | 1 | 1 | rupture conventionnelle du contrat de travail à durée indéterminée, droit de rétractation des parties, délai de rétractation |
| Combien de temps ai-je pour contester mon licenciement aux prud'hommes ? | langage courant | L1471-1 (Code du travail) | absent | 1 | délai de prescription pour contester la rupture du contrat de travail devant le conseil de prud'hommes |
| Combien dure le congé paternité ? | langage courant | L1225-35 (Code du travail) | absent | 2 | durée du congé de paternité et d'accueil de l'enfant pour le salarié |
| Ai-je droit à une prime de précarité à la fin de mon CDD ? | langage courant | L1243-8 (Code du travail) | 1 | 1 | indemnité de fin de contrat à durée déterminée, versement, conditions et cas d'exclusion de l'indemnité de précarité |
| Mon voisin a cassé ma clôture, doit-il payer ? | langage courant | 1240, 1241 (Code civil) | absent | 1 | dégradation de la propriété d'autrui, responsabilité civile extracontractuelle, obligation de réparer le dommage, délit de destruction ou dégradation de bien |
| Mon voisin fait du bruit toutes les nuits, que dit la loi ? | langage courant | 1253 (Code civil) | absent | 2 | trouble anormal de voisinage, bruits nocturnes portant atteinte à la tranquillité d'autrui |
| Quel délai pour agir en cas de vice caché ? | langage courant | 1648 (Code civil) | 1 | 1 | action résultant des vices rédhibitoires, garantie des vices cachés de la chose vendue, délai de prescription de l'action |
| Mon mari me trompe, puis-je demander le divorce pour faute ? | langage courant | 242 (Code civil) | 4 | 1 | divorce pour faute, violation grave ou renouvelée des devoirs et obligations du mariage, devoir de fidélité entre époux |
| À quel âge peut-on se marier ? | langage courant | 144 (Code civil) | 4 | 2 | âge légal pour contracter mariage, dispense d'âge pour motifs graves, majorité matrimoniale |
| Quelqu'un a publié des photos de ma vie privée | langage courant | 9 (Code civil) | 2 | 2 | atteinte à l'intimité de la vie privée, fixation et diffusion de l'image d'une personne sans son consentement, réparation du préjudice, mesures conservatoires |
| Je veux vendre la maison héritée avec mon frère qui refuse, suis-je obligé de rester en indivision ? | langage courant | 815 (Code civil) | 2 | 4 | indivision successorale, maintien dans l'indivision, demande de partage, aliénation d'un bien indivis à la majorité des deux tiers, autorisation judiciaire |
| Comment mettre fin à un PACS ? | langage courant | 515-7 (Code civil) | 3 | 1 | dissolution du pacte civil de solidarité, déclaration conjointe, décision unilatérale, mariage, décès des partenaires |
| Mon propriétaire peut-il garder le dépôt de garantie ? | langage courant | 22 (Loi n° 89-462 du 6 juillet 1989) | absent | 1 | restitution et retenue sur le dépôt de garantie par le bailleur, dégradations locatives, état des lieux de sortie |
| Piéton blessé par une voiture, peut-on lui reprocher sa faute ? | langage courant | 3 (Loi n° 85-677 du 5 juillet 1985) | 1 | 1 | accident de la circulation, piéton victime de dommages corporels, opposabilité de la faute inexcusable ou exclusive de la victime |
| Délai d'opposition ou d'appel contre une ordonnance de référé | langage professionnel | 490 (Code de procédure civile) | 2 | 1 | délai d'appel et d'opposition contre une ordonnance de référé, voies de recours |
| Qui supporte la charge des dépens ? | langage professionnel | 696 (Code de procédure civile) | 3 | 1 | charge des dépens, condamnation aux dépens de la partie perdante, décision motivée du juge |
| Le jugement doit-il exposer les prétentions des parties et être motivé ? | langage professionnel | 455 (Code de procédure civile) | 1 | 1 | jugement, énoncé des prétentions respectives des parties et de leurs moyens, motivation de la décision de justice |
| Compléter un jugement qui a omis de statuer sur un chef de demande | langage professionnel | 463 (Code de procédure civile) | 1 | 1 | omission de statuer sur un chef de demande, requête en omission de statuer, décision complétée par la juridiction |
| Mesure d'instruction in futurum avant tout procès | langage professionnel | 145 (Code de procédure civile) | 1 | 1 | mesures d'instruction légalement admissibles demandées avant tout procès, motif légitime de conserver ou d'établir la preuve de faits |
| Délai de signification d'un jugement réputé contradictoire avant qu'il soit non avenu | langage professionnel | 478 (Code de procédure civile) | 1 | 1 | délai de notification d'un jugement réputé contradictoire, décision non avenue à défaut de signification |
| Exécution provisoire de droit des décisions de première instance | langage professionnel | 514 (Code de procédure civile) | 3 | 3 | exécution provisoire de droit des décisions de première instance, aménagement par le juge, arrêt ou suspension de l'exécution provisoire |
| Délai de l'appelant pour conclure à la cour d'appel | langage professionnel | 908 (Code de procédure civile) | 1 | 1 | délai de remise des conclusions de l'appelant au greffe, procédure avec représentation obligatoire devant la cour d'appel, caducité de la déclaration d'appel |
| Quels sont les titres exécutoires permettant une exécution forcée ? | langage professionnel | L111-3 (Code des procédures civiles d'exécution) | 2 | 2 | titres exécutoires permettant de poursuivre l'exécution forcée |
| Le juge peut-il assortir sa décision d'une astreinte même d'office ? | langage professionnel | L131-1 (Code des procédures civiles d'exécution) | 2 | 1 | astreinte prononcée d'office par le juge pour assurer l'exécution d'une décision |
| Compétence du juge de l'exécution | langage professionnel | L213-6 (Code de l'organisation judiciaire) | 1 | 1 | compétence d'attribution et territoriale du juge de l'exécution, difficultés relatives aux titres exécutoires et contestations des mesures d'exécution forcée |
| Responsabilité de l'État pour fonctionnement défectueux du service public de la justice | langage professionnel | L141-1 (Code de l'organisation judiciaire) | 1 | 1 | responsabilité de l'État pour fonctionnement défectueux du service public de la justice, faute lourde, déni de justice, réparation du dommage |
| Irresponsabilité pénale pour trouble psychique ayant aboli le discernement | langage professionnel | 122-1 (Code pénal) | 1 | 1 | irresponsabilité pénale de la personne atteinte au moment des faits d'un trouble psychique ou neuropsychique ayant aboli son discernement ou le contrôle de ses actes |
| Éléments constitutifs de l'escroquerie | langage professionnel | 313-1 (Code pénal) | 1 | 1 | escroquerie, tromperie, faux nom, fausse qualité, abus d'une qualité vraie, manœuvres frauduleuses, remise de fonds ou biens, préjudice |
| Durée de la garde à vue et prolongation | langage professionnel | 63 (Code de procédure pénale) | 5 | 1 | garde à vue, durée de la mesure, prolongation de la garde à vue, autorisation du procureur de la République ou du juge d'instruction |
| Délai d'appel d'un jugement correctionnel | langage professionnel | 498 (Code de procédure pénale) | 6 | 3 | délai pour interjeter appel d'un jugement du tribunal correctionnel, déclaration d'appel en matière correctionnelle |
| Prescription de l'action publique des délits | langage professionnel | 8 (Code de procédure pénale) | 1 | 1 | prescription de l'action publique en matière de délits, délai d'extinction des poursuites |
| Conditions de ressources pour l'aide juridictionnelle | langage professionnel | 4 (Loi n° 91-647 du 10 juillet 1991) | 7 | 1 | aide juridictionnelle, conditions d'admission, plafond de ressources, revenu fiscal de référence, patrimoine mobilier et immobilier |
| tierce opposition délai | mots-clés | 586 (Code de procédure civile) | 3 | 2 | délai pour former tierce opposition, voies de recours extraordinaires |
| travail dissimulé dissimulation d'emploi salarié | mots-clés | L8221-5 (Code du travail) | 1 | 1 | travail dissimulé par dissimulation d'emploi salarié, déclaration préalable à l'embauche, remise de bulletin de paie, sanctions pénales et civiles |
| intérêts moratoires mise en demeure | mots-clés | 1231-6 (Code civil) | 1 | 1 | dommages et intérêts moratoires, point de départ des intérêts au taux légal, mise en demeure du débiteur d'une obligation de somme d'argent |
| Que dit l'article 1240 du code civil ? | référence | 1240 (Code civil) | 1 | 1 | responsabilité civile extracontractuelle, obligation de réparer le dommage causé à autrui par sa faute |
| article 9 du code de procédure civile | référence | 9 (Code de procédure civile) | 1 | 1 | charge de la preuve incombant à chaque partie, faits nécessaires au succès de la prétention |
| Que prévoit l'article 144 du code civil ? | référence | 144 (Code civil) | 1 | 1 | âge minimum requis pour contracter mariage, conditions de validité du mariage |
| article 1er de la loi du 5 juillet 1985 | référence | 1, 1er (Loi n° 85-677 du 5 juillet 1985) | 1 | 1 | champ d'application de l'indemnisation des victimes d'accidents de la circulation impliquant un véhicule terrestre à moteur |

### Les 42 questions de réglage

| Question | Type | Attendu | Avant | Après | Termes proposés par Gemini |
|---|---|---|---|---|---|
| Combien de temps dure la période d'essai d'un cadre en CDI ? | langage courant | L1221-19 (Code du travail) | 1 | 1 | contrat de travail à durée indéterminée, durée maximale de la période d'essai, statut cadre |
| Mon chef m'humilie tous les jours, est-ce du harcèlement moral ? | langage courant | L1152-1 (Code du travail) | 1 | 1 | agissements répétés ayant pour objet ou pour effet une dégradation des conditions de travail, atteinte aux droits et à la dignité, altération de la santé, harcèlement moral |
| Combien d'heures maximum peut-on travailler dans une journée ? | langage courant | L3121-18 (Code du travail) | 5 | 1 | durée quotidienne maximale de travail effectif du salarié |
| À partir de quelle ancienneté ai-je droit à une indemnité de licenciement ? | langage courant | L1234-9 (Code du travail) | 4 | 1 | condition d'ancienneté ininterrompue au service du même employeur ouvrant droit à l'indemnité légale de licenciement |
| Mon employeur doit-il me convoquer à un entretien avant de me licencier ? | langage courant | L1232-2 (Code du travail) | 1 | 1 | procédure de licenciement pour motif personnel ou économique, convocation préalable du salarié à un entretien |
| Quel montant d'indemnité pour un licenciement sans cause réelle et sérieuse ? | langage courant | L1235-3 (Code du travail) | 1 | 1 | indemnité pour licenciement sans cause réelle et sérieuse, barème d'indemnisation du salarié, montants minimaux et maximaux |
| Dans quels cas un employeur peut-il embaucher en CDD ? | langage courant | L1242-2 (Code du travail) | 3 | 1 | cas de recours au contrat de travail à durée déterminée, remplacement, accroissement temporaire d'activité, emplois saisonniers ou d'usage, interdictions de recours |
| Mon patron ne m'a pas déclaré, à quelle indemnité ai-je droit ? | langage courant | L8223-1 (Code du travail) | absent | 1 | travail dissimulé par dissimulation d'emploi salarié, indemnité forfaitaire en cas de rupture de la relation de travail |
| Mon enfant a cassé la vitre du voisin, suis-je responsable ? | langage courant | 1242 (Code civil) | 1 | 1 | responsabilité civile des père et mère du fait des dommages causés par leur enfant mineur habitant avec eux |
| La voiture d'occasion que j'ai achetée avait un défaut caché, que faire ? | langage courant | 1641, 1644 (Code civil) | 1 | 1 | garantie des vices cachés, vente d'une chose affectée d'un défaut rédhibitoire, action estimatoire ou rédhibitoire, résolution de la vente ou diminution du prix |
| Au bout de combien d'années une dette entre particuliers est-elle prescrite ? | langage courant | 2224 (Code civil) | 1 | 1 | délai de prescription extinctive des actions personnelles ou mobilières entre particuliers, créance, dette |
| Puis-je déshériter mes enfants ? | langage courant | 912, 913 (Code civil) | 1 | 1 | réserve héréditaire des descendants, quotité disponible, libéralités portant atteinte aux droits des héritiers réservataires, réduction des libéralités excessives |
| Comment écrire un testament à la main valable ? | langage courant | 970 (Code civil) | 1 | 1 | forme et validité du testament olographe, conditions d'écriture, de date et de signature par le testateur |
| Qui paie pour l'éducation des enfants après une séparation ? | langage courant | 371-2, 373-2-2 (Code civil) | 1 | 1 | obligation d'entretien et d'éducation des parents, contribution aux charges de l'enfant après séparation ou divorce, pension alimentaire |
| Le contrat peut-il être annulé à cause d'un événement imprévisible comme une tempête ? | langage courant | 1218 (Code civil) | 1 | 1 | force majeure, inexécution contractuelle, événement imprévisible et irrésistible, résolution du contrat, libération du débiteur |
| Des fissures apparaissent 5 ans après la construction de ma maison, le constructeur est-il responsable ? | langage courant | 1792, 1792-4-1 (Code civil) | 1 | 1 | responsabilité des constructeurs, garantie décennale, dommages compromettant la solidité de l'ouvrage ou l'impropriété à sa destination, réception de l'ouvrage |
| Quel préavis pour quitter un logement loué vide ? | langage courant | 15, 12 (Loi n° 89-462 du 6 juillet 1989) | 2 | 1 | délai de préavis, congé délivré par le locataire, résiliation du bail d'habitation, logement loué non meublé |
| Quel est le délai pour faire appel d'un jugement en matière contentieuse ? | langage professionnel | 538 (Code de procédure civile) | 7 | 1 | délai d'appel d'un jugement rendu en matière contentieuse, point de départ et computation du délai de recours |
| Sur quel fondement condamner la partie perdante aux frais irrépétibles ? | langage professionnel | 700 (Code de procédure civile) | 1 | 1 | condamnation de la partie perdante aux frais exposés non compris dans les dépens, frais irrépétibles |
| Quelles mentions doit contenir un jugement à peine de nullité ? | langage professionnel | 454, 455, 458 (Code de procédure civile) | 2 | 1 | mentions obligatoires du jugement, nullité du jugement, rédaction de la décision de justice |
| Comment rectifier une erreur matérielle dans un jugement ? | langage professionnel | 462 (Code de procédure civile) | 1 | 1 | rectification d'erreur matérielle et omission matérielle dans un jugement, saisine de la juridiction par requête |
| Le juge peut-il relever d'office un moyen de droit sans inviter les parties à s'expliquer ? | langage professionnel | 16 (Code de procédure civile) | 2 | 1 | moyen de droit relevé d'office par le juge, respect du principe de la contradiction, observation préalable des parties |
| Que se passe-t-il si le défendeur ne comparaît pas ? | langage professionnel | 472 (Code de procédure civile) | 6 | 4 | défendeur ne comparaissant pas, jugement réputé contradictoire, jugement rendu par défaut, citation en personne |
| Au bout de combien de temps l'instance est-elle périmée ? | langage professionnel | 386 (Code de procédure civile) | 1 | 1 | délai de péremption de l'instance civile, extinction de l'instance par l'inaction des parties |
| Délai du pourvoi en cassation en matière civile | langage professionnel | 612 (Code de procédure civile) | 1 | 1 | délai de pourvoi en cassation, point de départ, notification ou signification de la décision de justice |
| Sort des prétentions qui ne figurent pas dans le dispositif des conclusions d'appel | langage professionnel | 954 (Code de procédure civile) | 1 | 1 | prétentions formulées dans les conclusions d'appel, mention au dispositif, obligation pour la cour d'appel de statuer uniquement sur les prétentions énoncées au dispositif |
| Pendant combien de temps peut-on poursuivre l'exécution d'un jugement ? | langage professionnel | L111-4 (Code des procédures civiles d'exécution) | 1 | 1 | délai de prescription pour l'exécution d'un titre exécutoire, décision de justice, voies d'exécution forcée |
| Délai avant expulsion après le commandement de quitter les lieux | langage professionnel | L412-1 (Code des procédures civiles d'exécution) | 1 | 1 | expulsion d'un local d'habitation, commandement d'avoir à libérer les lieux, délai d'exécution, sursis à l'expulsion |
| Peut-on réutiliser l'identité des magistrats et des greffiers pour analyser leurs pratiques ? | langage professionnel | L111-13 (Code de l'organisation judiciaire) | 1 | 1 | réutilisation des données d'identité des magistrats et membres du greffe, évaluation ou analyse des pratiques professionnelles, interdiction et sanctions pénales |
| Conditions de la légitime défense | langage professionnel | 122-5 (Code pénal) | absent | 2 | irresponsabilité pénale de la personne qui accomplit un acte commandé par la nécessité de la légitime défense d'elle-même, d'autrui ou d'un bien |
| Définition et peine du vol simple | langage professionnel | 311-1, 311-3 (Code pénal) | 8 | 1 | soustraction frauduleuse de la chose d'autrui, définition de l'infraction de vol, peines encourues pour vol |
| Principe de personnalisation des peines | langage professionnel | 132-1 (Code pénal) | 8 | 1 | individualisation et personnalisation des peines, circonstances de l'infraction, personnalité de l'auteur, situation matérielle, familiale et sociale |
| Droits notifiés à une personne placée en garde à vue | langage professionnel | 63-1 (Code de procédure pénale) | 1 | 1 | notification des droits à la personne placée en garde à vue, droit de se taire, assistance d'un avocat, examen médical, information d'un proche |
| Critères du placement en détention provisoire | langage professionnel | 144 (Code de procédure pénale) | 1 | 1 | conditions et critères du placement en détention provisoire d'une personne mise en examen, insuffisance du contrôle judiciaire ou de l'assignation à résidence |
| Présomption de non discernement du mineur de moins de treize ans | langage professionnel | L11-1 (Code de la justice pénale des mineurs) | 1 | 1 | responsabilité pénale du mineur, capacité de discernement, présomption d'irresponsabilité pénale en raison de l'âge |
| clause pénale manifestement excessive | mots-clés | 1231-5 (Code civil) | absent | 2 | clause pénale prévoyant le versement d'une somme à titre de dommages-intérêts, modération par le juge de la peine manifestement excessive |
| caducité assignation | mots-clés | 754, 406, 407 (Code de procédure civile) | 1 | 1 | caducité de l'assignation faute de remise au greffe dans le délai légal, enrôlement, extinction de l'instance |
| dommages et intérêts procédure abusive amende civile | mots-clés | 32-1 (Code de procédure civile) | 1 | 1 | action en justice intentée de manière dilatoire ou abusive, dommages-intérêts, condamnation à une amende civile |
| Que dit l'article L. 1152-1 ? | référence | L1152-1 (Code du travail) | 1 | 1 | harcèlement moral au travail, dégradation des conditions de travail, atteinte aux droits, à la dignité, à la santé ou à l'avenir professionnel |
| article 9 du code civil | référence | 9 (Code civil) | 1 | 1 | droit au respect de la vie privée, mesures pour faire cesser l'atteinte, séquestre, saisie |
| art. 144 du CPP | référence | 144 (Code de procédure pénale) | 1 | 1 | détention provisoire, critères et conditions de placement ou de maintien en détention provisoire |
| L. 213-6 COJ | référence | L213-6 (Code de l'organisation judiciaire) | 1 | 1 | compétence exclusive du juge de l'exécution, difficultés relatives aux titres exécutoires, contestations des mesures d'exécution forcée |

## 10. Les 29 questions, documents et réponses

| N° | Question | Type | Rang de l'article, avant → après | Local, avant → après | Gemini, avant → après |
|---|---|---|---|---|---|
| [1](#question-1) | Combien de jours pour se rétracter d'une rupture conventionnelle ? | courante | 1 → 1 | ❌ → ❌ | ✅ → ✅ |
| [2](#question-2) | Combien d'heures maximum peut-on travailler dans une journée ? | courante | 5 → 1 | ❌ → ✅ | ✅ → ✅ |
| [3](#question-3) | Quel délai pour agir en cas de vice caché ? | courante | 1 → 1 | ✅ → ❌ | ✅ → ✅ |
| [4](#question-4) | À quel âge peut-on se marier ? | courante | 4 → 2 | ✅ → ✅ | ✅ → ✅ |
| [5](#question-5) | Mon propriétaire peut-il garder le dépôt de garantie ? | courante | absent → 1 | ❌ → ✅ | ❌ → ✅ |
| [6](#question-6) | Mon voisin a cassé ma clôture exprès, doit-il réparer le dommage ? | courante | 6 → 1 | ✅ → ✅ | ✅ → ✅ |
| [7](#question-7) | Que dit l'article 9 du code civil ? | courante | 1 → 1 | ✅ → ✅ | ✅ → ✅ |
| [8](#question-8) | Quel est le délai pour faire appel d'un jugement en matière contentieuse ? | courante | 7 → 1 | ❌ → ✅ | ✅ → ✅ |
| [9](#question-9) | Comment rectifier une erreur matérielle dans un jugement ? | courante | 1 → 1 | ✅ → ✅ | ✅ → ✅ |
| [10](#question-10) | Au bout de combien de temps l'instance est-elle périmée ? | courante | 1 → 1 | ✅ → ❌ | ✅ → ✅ |
| [11](#question-11) | Pendant combien de temps peut-on poursuivre l'exécution d'un jugement ? | courante | 1 → 1 | ❌ → ✅ | ✅ → ✅ |
| [12](#question-12) | Quelle est la durée initiale de la garde à vue ? | courante | 3 → 1 | ✅ → ✅ | ✅ → ✅ |
| [13](#question-13) | Critères du placement en détention provisoire | courante | 1 → 1 | ✅ → ✅ | ✅ → ✅ |
| [14](#question-14) | À partir de quel âge un mineur est-il présumé capable de discernement ? | courante | 1 → 1 | ❌ → ❌ | ✅ → ✅ |
| [15](#question-15) | Délai de l'appelant pour conclure à la cour d'appel | courante | 1 → 1 | ✅ → ✅ | ✅ → ✅ |
| [16](#question-16) | Quelle peine encourt l'auteur d'un vol simple ? | courante | absent → 1 | ❌ → ✅ | ❌ → ✅ |
| [17](#question-17) | Quelle est l'amende pour un excès de vitesse de 30 km/h ? | sans réponse dans la base | sans objet | ❌ → ❌ | ✅ → ✅ |
| [18](#question-18) | Que dit l'article L. 121-1 du code de la consommation ? | sans réponse dans la base | sans objet | ✅ → ✅ | ✅ → ✅ |
| [19](#question-19) | Quel est le taux de TVA sur les travaux de rénovation ? | sans réponse dans la base | sans objet | ✅ → ✅ | ✅ → ✅ |
| [20](#question-20) | Que dit l'article 6 de la Convention européenne des droits de l'homme ? | sans réponse dans la base | sans objet | ✅ → ✅ | ✅ → ✅ |
| [21](#question-21) | Comment obtenir un permis de construire pour une piscine ? | sans réponse dans la base | sans objet | ✅ → ✅ | ✅ → ✅ |
| [22](#question-22) | Quelle est la recette du gratin dauphinois ? | sans réponse dans la base | sans objet | ✅ → ✅ | ✅ → ✅ |
| [23](#question-23) | Que dit l'article 99999 du code civil ? | sans réponse dans la base | sans objet | ✅ → ✅ | ✅ → ✅ |
| [24](#question-24) | Quel est le délai de recours devant le tribunal administratif ? | sans réponse dans la base | sans objet | ❌ → ❌ | ✅ → ✅ |
| [25](#question-25) | Dans quel délai faut-il exécuter une ordonnance sur requête rendue sur le fondement de l'article 145 du code de procédure civile ? | règle de 2026 | 2 → 2 | ✅ → ✅ | ✅ → ✅ |
| [26](#question-26) | Dans quel délai peut-on demander au juge de revenir sur une ordonnance sur requête fondée sur l'article 145, une fois qu'elle est signifiée ? | règle de 2026 | 4 → 4 | ✅ → ✅ | ✅ → ✅ |
| [27](#question-27) | Que se passe-t-il si le débiteur conteste la créance après le commandement de payer du commissaire de justice, dans la procédure de recouvrement sans juge ? | règle de 2026 | 1 → 3 | ❌ → ❌ | ✅ → ✅ |
| [28](#question-28) | De combien de temps dispose un justiciable pour régulariser quand il n'a pas payé la contribution due pour saisir le juge ? | règle de 2026 | 2 → 1 | ❌ → ❌ | ✅ → ✅ |
| [29](#question-29) | Dans quel délai après la naissance doit commencer le congé supplémentaire de naissance ? | règle de 2026 | 1 → 3 | ❌ → ❌ | ✅ → ✅ |

Dans les tableaux qui suivent, ➡️ marque l'article attendu. **Les renvois [1], [2] des réponses ne sont pas les numéros des
tableaux** : le modèle trie les documents, puis ceux qu'il garde sont renumérotés. Les extraits sont coupés à 200 caractères, le lien
mène au texte complet. Les réponses d'avant sont dans [evaluation-details.md](evaluation-details.md).

### Question 1

**Combien de jours pour se rétracter d'une rupture conventionnelle ?**

Type : courante. Attendu : article L1237-13.

- Termes proposés par Gemini : droit de rétractation des parties à la convention de rupture conventionnelle du contrat de travail à durée indéterminée
- Articles proposés par Gemini : article L1237-13 — Code du travail

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code du travail, article L1237-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071182) | 0,222 | La convention de rupture définit les conditions de celle-ci, notamment le montant de l'indemnité spécifique de rupture conventionnelle qui ne peut pas être inférieur à celui de l'indemnité prévue à l'… |
| 2 | [Code du travail, article L1237-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071180) | 0,170 | A l'issue du délai de rétractation, la partie la plus diligente adresse une demande d'homologation à l'autorité administrative, avec un exemplaire de la convention de rupture. Un arrêté du ministre ch… |
| 3 | [Code du travail, article L1237-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024396475) | 0,141 | Les salariés bénéficiant d'une protection mentionnés aux articles L. 2411-1 et L. 2411-2 peuvent bénéficier des dispositions de la présente section. Par dérogation aux dispositions de l'article L. 123… |
| 4 | [Code du travail, article L1237-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071187) | 0,141 | L'employeur et le salarié peuvent convenir en commun des conditions de la rupture du contrat de travail qui les lie. La rupture conventionnelle, exclusive du licenciement ou de la démission, ne peut ê… |
| 5 | [Code du travail, article L1237-19-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000052437244) | 0,139 | L'accord portant rupture conventionnelle collective détermine : 1° Les modalités et conditions d'information du comité social et économique, s'il existe ; 2° Le nombre maximal de départs envisagés, de… |
| 6 | [Code du travail, article L1237-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071185) | 0,090 | Les parties au contrat conviennent du principe d'une rupture conventionnelle lors d'un ou plusieurs entretiens au cours desquels le salarié peut se faire assister : 1° Soit par une personne de son cho… |
| 7 | [Code du travail, article L1237-19-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036703230) | 0,072 | Une convention-cadre nationale de revitalisation est conclue entre le ministre chargé de l'emploi et l'entreprise lorsque les suppressions d'emplois concernent au moins trois départements. Il est tenu… |
| 8 | [Code du travail, article L1237-19-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036762166) | 0,068 | L'acceptation par l'employeur de la candidature du salarié dans le cadre de la rupture conventionnelle collective emporte rupture du contrat de travail d'un commun accord des parties, le cas échéant d… |
| 9 | [Cour de cassation, civile, Chambre sociale, 14 février 2018, 17-10.035, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036648672) | 0,143 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Droit de rétractation - Exercice - Modalités - Lettre de rétractation - Date d'envoi - Délai - Délai en jours calendaires - Respect -… |
| 10 | [Cour de cassation, civile, Chambre sociale, 13 juin 2018, 16-24.830, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037098236) | 0,132 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Forme - Convention signée par les parties - Validité - Conditions - Homologation par l'autorité administrative - Demande - Moment - E… |
| 11 | [Cour de cassation, civile, Chambre sociale, 25 juin 2025, 24-12.096, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051823953) | 0,128 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Droit de rétractation - Exercice - Défaut - Faute grave - Salarié - Licenciement - Possibilité - Moment - Détermination - Portée Il r… |
| 12 | [Cour de cassation, civile, Chambre sociale, 11 mai 2023, 21-18.117, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047545794) | 0,116 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Signature - Effets - Renonciation commune à une rupture précédemment intervenue - Domaine d'application - Résiliation unilatérale du … |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 17 s

> Chacune des parties dispose d'un délai de quinze jours calendaires pour exercer son droit de rétractation [1].
>
> Ce délai commence à compter de la date de la signature de la convention de rupture par les deux parties [1]. Pour exercer ce droit, il faut envoyer à l'autre partie une lettre par tout moyen permettant d'attester de sa date de réception [1]. La rétractation est valablement exercée dès lors que cette lettre est adressée dans le délai de quinze jours calendaires prévu [2].

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 9 s

Motif du refus : « quatorze jours » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

### Question 2

**Combien d'heures maximum peut-on travailler dans une journée ?**

Type : courante. Attendu : article L3121-18.

- Termes proposés par Gemini : durée quotidienne maximale de travail effectif, dépassement de la durée légale
- Articles proposés par Gemini : article L3121-18 — Code du travail, article L3121-19 — Code du travail

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code du travail, article L3121-18](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033020428) | 0,146 | La durée quotidienne de travail effectif par salarié ne peut excéder dix heures, sauf : 1° En cas de dérogation accordée par l'inspecteur du travail dans des conditions déterminées par décret ; 2° En … |
| 2 | [Code du travail, article L3121-19](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033020422) | 0,138 | Une convention ou un accord d'entreprise ou d'établissement ou, à défaut, une convention ou un accord de branche peut prévoir le dépassement de la durée maximale quotidienne de travail effectif, en ca… |
| 3 | [Code du travail, article R3122-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033547698) | 0,110 | La durée maximale quotidienne de huit heures peut être dépassée sur autorisation de l'inspecteur du travail, en cas : 1° De faits résultants des circonstances étrangères à l'employeur, anormales et im… |
| 4 | [Code du travail, article D3121-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033509331) | 0,104 | Le dépassement de la durée quotidienne maximale du travail effectif, prévue à l'article L. 3121-18, peut être autorisé dans les cas où un surcroît temporaire d'activité est imposé, notamment pour l'un… |
| 5 | [Code du travail, article L3162-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037385958) | 0,102 | Les jeunes travailleurs ne peuvent être employés à un travail effectif excédant huit heures par jour et trente-cinq heures par semaine. Par dérogation au premier alinéa, pour certaines activités déter… |
| 6 | [Code du travail, article R3122-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036483265) | 0,101 | L'employeur peut prendre la décision de dépasser, sous sa propre responsabilité, la durée maximale quotidienne de huit heures lorsque les circonstances mentionnées à l'article R. 3122-1 impliquent : 1… |
| 7 | [Code du travail, article R3122-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033547625) | 0,098 | Dans les conditions prévues à l'article L. 3122-17, le dépassement de la durée maximale quotidienne de huit heures fixée à l'article L. 3122-6 peut intervenir pour les salariés exerçant : 1° Des activ… |
| 8 | [Code du travail, article D3121-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033509368) | 0,079 | En cas d'urgence, l'employeur peut dépasser sous sa propre responsabilité, dans les hypothèses envisagées l'article D. 3121-4, à la durée quotidienne maximale du travail. S'il n'a pas encore adressé d… |
| 9 | [Cour de cassation, civile, Chambre sociale, 12 décembre 2018, 17-17.680, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037850820) | 0,126 | AUX MOTIFS QUE « Monsieur X... affirme qu'il a été soumis, du 10 au 16 juillet 2013, à un horaire de travail contraire à l'article L. 3121-35 du Code du travail, puisqu'il a travaillé 72 heures, la li… |
| 10 | [Cour de cassation, civile, Chambre sociale, 24 juin 2020, 18-23.510, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042088655) | 0,107 | Sommaire : TRAVAIL REGLEMENTATION, DUREE DU TRAVAIL - Travail effectif - Heures d'équivalence - Application - Cas - Appréciation du respect de la durée maximale hebdomadaire de travail de 48 heures fi… |
| 11 | [Cour de cassation, civile, Chambre sociale, 11 mai 2023, 21-22.281 21-22.912, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047545802) | 0,104 | Sommaire : TRAVAIL REGLEMENTATION, DUREE DU TRAVAIL - Durée maximale - Dépassement - Effets - Droit à réparation - Conditions - Preuve d'un préjudice - Exclusion - Cas - Dépassement de la durée quotid… |
| 12 | [Cour de cassation, civile, Chambre sociale, 27 septembre 2023, 21-24.782, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048139591) | 0,104 | Sommaire : TRAVAIL REGLEMENTATION, DUREE DU TRAVAIL - Travail de nuit - Durée maximale - Dépassement - Effets - Droit à réparation - Preuve d'un préjudice - Exclusion - Portée Le dépassement de la dur… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 17 s

> En règle générale, un salarié ne peut pas travailler plus de dix heures par jour [1].
>
> Toutefois, dans certains cas particuliers, une convention ou un accord d'entreprise, d'établissement ou de branche peut autoriser le dépassement de cette limite en cas d'activité accrue ou pour l'organisation de l'entreprise, sans pouvoir dépasser douze heures [2].
>
> Enfin, la durée de dix heures peut aussi être dépassée en cas d'urgence ou avec l'accord de l'inspecteur du travail, selon des conditions fixées par décret [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 9 s

> La durée quotidienne maximale de travail effectif est fixée à **dix heures par jour**, sauf exceptions précises.
>
> En l’absence de convention collective ou d’accord d’entreprise, cette limite s’applique strictement, sauf si :
> - un **dépassement temporaire** est justifié par des travaux urgents, saisonniers ou liés à une activité accrue (ex. : chantiers, événements ponctuels) [3],
> - l’employeur obtient une **autorisation de l’inspecteur du travail** pour des cas exceptionnels (ex. : urgence) [1],
> - la convention collective ou l’accord d’entreprise autorise un dépassement jusqu’à **douze heures** pour des motifs liés à l’organisation de l’entreprise [2].
>
> *Manque une règle sur les **heures supplémentaires** ou les **repos compensatoires** après dépassement.*

### Question 3

**Quel délai pour agir en cas de vice caché ?**

Type : courante. Attendu : article 1648.

- Termes proposés par Gemini : délai de prescription de l'action résultant des vices rédhibitoires, garantie des vices cachés dans la vente
- Articles proposés par Gemini : article 1648 — Code civil, article 1641 — Code civil, article 2224 — Code civil

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code civil, article 1648](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466328) | 0,221 | L'action résultant des vices rédhibitoires doit être intentée par l'acquéreur dans un délai de deux ans à compter de la découverte du vice. Dans le cas prévu par l'article 1642-1, l'action doit être i… |
| 2 | [Code civil, article 2224](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019017112) | 0,114 | Les actions personnelles ou mobilières se prescrivent par cinq ans à compter du jour où le titulaire d'un droit a connu ou aurait dû connaître les faits lui permettant de l'exercer. |
| 3 | [Code civil, article 1641](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441924) | 0,112 | Le vendeur est tenu de la garantie à raison des défauts cachés de la chose vendue qui la rendent impropre à l'usage auquel on la destine, ou qui diminuent tellement cet usage que l'acheteur ne l'aurai… |
| 4 | [Code de procédure pénale, article 9-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037289466) | 0,086 | Le délai de prescription de l'action publique du crime prévu à l'article 214-2 du code pénal, lorsqu'il a conduit à la naissance d'un enfant, court à compter de la majorité de ce dernier. Par dérogati… |
| 5 | [Code civil, article 1625](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441752) | 0,066 | La garantie que le vendeur doit à l'acquéreur a deux objets : le premier est la possession paisible de la chose vendue ; le second, les défauts cachés de cette chose ou les vices rédhibitoires. |
| 6 | [Code civil, article 1245-16](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023659) | 0,064 | L'action en réparation fondée sur les dispositions du présent chapitre se prescrit dans un délai de trois ans à compter de la date à laquelle le demandeur a eu ou aurait dû avoir connaissance du domma… |
| 7 | [Code civil, article 2226](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019017259) | 0,062 | L'action en responsabilité née à raison d'un événement ayant entraîné un dommage corporel, engagée par la victime directe ou indirecte des préjudices qui en résultent, se prescrit par dix ans à compte… |
| 8 | [Code civil, article 1646](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441982) | 0,057 | Si le vendeur ignorait les vices de la chose, il ne sera tenu qu'à la restitution du prix, et à rembourser à l'acquéreur les frais occasionnés par la vente. |
| 9 | [Cour de cassation, civile, Chambre civile 3, 8 décembre 2021, 20-21.439, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044482872) | 0,121 | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de départ - Détermination - Portée En appl… |
| 10 | [Cour de cassation, Chambre mixte, 21 juillet 2023, 20-10.763, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878952) | 0,119 | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de départ - Détermination En application d… |
| 11 | [Cour de cassation, Chambre mixte, 21 juillet 2023, 21-19.936, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878950) | 0,118 | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de départ - Détermination En application d… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 8 avril 2021, 20-13.493, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043401139) | 0,118 | Sommaire : VENTE - Garantie - Vices cachés - Action rédhibitoire ou estimatoire - Délai - Limite - Prescription de droit commun En application des articles 1648 du code civil et L. 110-4 du code de co… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 17 s

> En règle générale, l'action doit être intentée dans un délai de deux ans à compter de la découverte du vice [1].
>
> Cette action ne peut toutefois pas dépasser un délai-butoir de vingt ans à compter de la vente conclue par la partie recherchée en garantie [3].
>
> Pour le cas particulier d'une action récursoire, ce délai de deux ans s'applique à compter de l'assignation [3]. Enfin, pour le cas particulier prévu par l'article 1642-1, l'action doit être introduite dans l'année qui suit la date à laquelle le vendeur peut être déchargé des vices ou des défauts de conformité apparents [1].

**Ministral 3 3B, local** : ❌ réponse affichée, en 10 s

Défaut relevé : ne cite pas l’article 1648.

> L’acquéreur doit agir **dans les deux ans après la découverte du vice caché** [2, 3, 4]. Ce délai ne peut dépasser **20 ans à compter de la vente** [2, 3, 4].
>
> *Pour les vices rédhibitoires*, l’action est limitée à **deux ans à partir de leur découverte**, mais elle reste soumise à la **prescription quinquennale** depuis la vente [5].

### Question 4

**À quel âge peut-on se marier ?**

Type : courante. Attendu : article 144.

- Termes proposés par Gemini : âge légal pour contracter mariage, dispense d'âge pour motifs graves, majorité matrimoniale
- Articles proposés par Gemini : article 144 — Code civil, article 145 — Code civil

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006421971) | 0,150 | Néanmoins, il est loisible au procureur de la République du lieu de célébration du mariage d'accorder des dispenses d'âge pour des motifs graves. |
| 2 | ➡️ [Code civil, article 144](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000027431990) | 0,137 | Le mariage ne peut être contracté avant dix-huit ans révolus. |
| 3 | [Code civil, article 202-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029345418) | 0,109 | Les qualités et conditions requises pour pouvoir contracter mariage sont régies, pour chacun des époux, par sa loi personnelle. Quelle que soit la loi personnelle applicable, le mariage requiert le co… |
| 4 | [Code civil, article 159](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006422098) | 0,091 | S'il n'y a ni père, ni mère, ni aïeuls, ni aïeules, ou s'ils se trouvent tous dans l'impossibilité de manifester leur volonté, les mineurs de dix-huit ans ne peuvent contracter mariage sans le consent… |
| 5 | [Code civil, article 156](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039366943) | 0,087 | Les officiers de l'état civil qui auraient procédé à la célébration des mariages contractés par des fils ou filles n'ayant pas atteint l'âge de dix-huit ans accomplis sans que le consentement des père… |
| 6 | [Code civil, article 1398](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020616227) | 0,082 | Le mineur capable de contracter mariage est capable de consentir toutes les conventions dont ce contrat est susceptible et les conventions et donations qu'il y a faites sont valables, pourvu qu'il ait… |
| 7 | [Code civil, article 148](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006422000) | 0,078 | Les mineurs ne peuvent contracter mariage sans le consentement de leurs père et mère ; en cas de dissentiment entre le père et la mère, ce partage emporte consentement. |
| 8 | [Code civil, article 146](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006421979) | 0,078 | Il n'y a pas de mariage, lorsqu'il n'y a point de consentement. |
| 9 | [Cour de cassation, civile, Chambre civile 1, 18 mai 2022, 21-11.106, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045822927) | 0,114 | Sommaire : MARIAGE - Validité - Conditions - Conditions de fond - Consentement - Loi applicable Aux termes de l'article 202-1 du code civil, les qualités et conditions requises pour pouvoir contracter… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 20 mai 2026, 24-22.299, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054167201) | 0,091 | Sommaire : MARIAGE - Nullité - Vices du consentement - Erreur sur les qualités essentielles de la personne - Action en nullité - Délai de prescription - Point de départ - Date du mariage Selon l'artic… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 26 juin 2019, 18-15.830, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038734148) | 0,087 | Sommaire : MAJEUR PROTEGE - Tutelle - Effets quant à la protection de la personne - Mariage - Autorisation du juge des tutelles - Conditions - Capacité du majeur protégé à donner son consentement au m… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 16 juin 2022, 21-60.198, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045940183) | 0,073 | Sommaire : EXPERT JUDICIAIRE - Liste de la cour d'appel - Inscription - Conditions - Limite d'âge fixée par l'article 2, 7°, du décret n° 2004-1463 du 23 décembre 2004 - Dérogation à titre exceptionne… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 11 s

> En règle générale, on peut se marier à partir de dix-huit ans révolus [2].
>
> Par exception, le procureur de la République du lieu de célébration du mariage a la possibilité d'accorder des dispenses d'âge pour des motifs graves [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 5 s

> En France, le mariage est interdit avant **dix-huit ans révolus** [2].
>
> Le procureur de la République peut, dans certains cas, autoriser une dispense d’âge pour des **motifs graves** [1], mais cela ne change pas la règle générale.
>
> *Le texte ne précise pas les motifs précis ou les critères pour cette dispense, ni les modalités pratiques (ex. : délai, décision).*

### Question 5

**Mon propriétaire peut-il garder le dépôt de garantie ?**

Type : courante. Attendu : article 22.

- Termes proposés par Gemini : restitution du dépôt de garantie par le bailleur, retenues et dégradations locatives, état des lieux de sortie
- Articles proposés par Gemini : article 22 — Loi n° 89-462 du 6 juillet 1989, article 7 — Loi n° 89-462 du 6 juillet 1989, article 3-2 — Loi n° 89-462 du 6 juillet 1989, article 1730 — Code civil, article 1731 — Code civil

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Loi n° 89-462 du 6 juillet 1989, article 22](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000028806696) | 0,147 | Lorsqu'un dépôt de garantie est prévu par le contrat de location pour garantir l'exécution de ses obligations locatives par le locataire, il ne peut être supérieur à un mois de loyer en principal. Au … |
| 2 | [Code civil, article 2371](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020192944) | 0,096 | A défaut de complet paiement à l'échéance, le créancier peut demander la restitution du bien afin de recouvrer le droit d'en disposer. La valeur du bien repris est imputée, à titre de paiement, sur le… |
| 3 | [Code civil, article 1730](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006442873) | 0,087 | S'il a été fait un état des lieux entre le bailleur et le preneur, celui-ci doit rendre la chose telle qu'il l'a reçue, suivant cet état, excepté ce qui a péri ou a été dégradé par vétusté ou force ma… |
| 4 | [Code civil, article 1632](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441828) | 0,083 | Mais si l'acquéreur a tiré profit des dégradations par lui faites, le vendeur a droit de retenir sur le prix une somme égale à ce profit. |
| 5 | [Code civil, article 1634](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441847) | 0,078 | Le vendeur est tenu de rembourser ou de faire rembourser à l'acquéreur, par celui qui l'évince, toutes les réparations et améliorations utiles qu'il aura faites au fonds. |
| 6 | [Loi n° 89-462 du 6 juillet 1989, article 3-2](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000047900049) | 0,073 | Un état des lieux est établi selon des modalités définies par décret en Conseil d'Etat, pris après avis de la Commission nationale de concertation, dans les mêmes formes et en autant d'exemplaires que… |
| 7 | [Code civil, article 2367](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020192952) | 0,068 | La propriété d'un bien peut être retenue en garantie par l'effet d'une clause de réserve de propriété qui suspend l'effet translatif d'un contrat jusqu'au complet paiement de l'obligation qui en const… |
| 8 | [Code civil, article 1731](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006442883) | 0,065 | S'il n'a pas été fait d'état des lieux, le preneur est présumé les avoir reçus en bon état de réparations locatives, et doit les rendre tels, sauf la preuve contraire. |
| 9 | [Cour de cassation, civile, Chambre civile 3, 29 janvier 2026, 24-20.758, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053430205) | 0,123 | Sommaire : BAIL D'HABITATION - Bail soumis à la loi n° 89-462 du 6 juillet 1989 - Bailleur - Obligations - Restitution - Dépôt de garantie - Sommes à déduire - Indemnité pour occupation sans droit ni … |
| 10 | [Cour d'appel de Paris, 12 mai 2022, 21/103447](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046991977) | 0,071 | - le justificatif des dépôts de garantie encaissés et/ou reversés au titre de la location du bien immobilier sis [Adresse 1], - les justificatifs des travaux réalisés sur le bien immobilier sis [Adres… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 16 novembre 2023, 22-19.422, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048430349) | 0,069 | Sommaire : BAIL D'HABITATION - Bail soumis à la loi n° 89-462 du 6 juillet 1989 - Preneur - Obligations - Restitution de la chose louée en fin de bail - Dégradations - Preuve - Etat des lieux de sorti… |
| 12 | [Cour de cassation, civile, Chambre commerciale, 17 février 2021, 19-11.132, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043200291) | 0,068 | Sommaire : DROIT DE RETENTION - Effets - Rétention d'un bien pour garantir le remboursement d'un acompte - Portée - Opposabilité au crédit-bailleur propriétaire de la chose Après avoir relevé qu'une s… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 21 s

> Votre propriétaire peut retenir tout ou partie de votre dépôt de garantie pour déduire des sommes restant dues ou payées à votre place, à condition de les justifier [1].
>
> En règle générale, il doit restituer le dépôt dans un délai maximal de deux mois après la remise des clés, réduit à un mois maximal si l'état des lieux de sortie est conforme à celui d'entrée [1].
>
> Dans le cas particulier d'un immeuble collectif, le bailleur peut conserver une provision ne pouvant excéder 20 % du dépôt jusqu'à l'arrêté annuel des comptes [1]. Par ailleurs, il peut retenir le montant d'une indemnité d'occupation si le locataire reste dans les lieux après le terme du bail [2].

**Ministral 3 3B, local** : ✅ réponse affichée, en 9 s

> Le propriétaire **ne peut pas garder le dépôt de garantie sans justification** sauf si le locataire a des dettes ou des frais légalement dus [1].
>
> **Règles clés** :
> - Le dépôt (max **1 mois de loyer**) est **restitué en 2 mois** après remise des clés, sauf dettes justifiées [1].
> - Si l’état des lieux de sortie est conforme, il est restitué en **1 mois** [1].
> - Dans un immeuble collectif, le bailleur peut garder une **provision max 20 %** jusqu’à l’arrêté annuel des comptes [1].
> - Sans adresse mise à jour, le retard ne donne pas droit à une majoration [1].
>
> Le propriétaire doit justifier les retenues avant restitution.

### Question 6

**Mon voisin a cassé ma clôture exprès, doit-il réparer le dommage ?**

Type : courante. Attendu : article 1240.

- Termes proposés par Gemini : dégradation ou détérioration volontaire du bien d'autrui, responsabilité civile extracontractuelle, obligation de réparer le dommage causé par sa faute
- Articles proposés par Gemini : article 1240 — Code civil, article 1241 — Code civil, article 322-1 — Code pénal, article 2 — Code de procédure pénale

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code civil, article 1240](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571) | 0,163 | Tout fait quelconque de l'homme, qui cause à autrui un dommage, oblige celui par la faute duquel il est arrivé à le réparer. |
| 2 | [Code civil, article 1245-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023629) | 0,132 | Les dispositions du présent chapitre s'appliquent à la réparation du dommage qui résulte d'une atteinte à la personne. Elles s'appliquent également à la réparation du dommage supérieur à un montant dé… |
| 3 | [Code civil, article 1241](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041565) | 0,109 | Chacun est responsable du dommage qu'il a causé non seulement par son fait, mais encore par sa négligence ou par son imprudence. |
| 4 | [Code civil, article 1242](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051786000) | 0,101 | On est responsable non seulement du dommage que l'on cause par son propre fait, mais encore de celui qui est causé par le fait des personnes dont on doit répondre, ou des choses que l'on a sous sa gar… |
| 5 | [Code civil, article 1244](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041546) | 0,096 | Le propriétaire d'un bâtiment est responsable du dommage causé par sa ruine, lorsqu'elle est arrivée par une suite du défaut d'entretien ou par le vice de sa construction. |
| 6 | [Code civil, article 1245-17](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023661) | 0,081 | Les dispositions du présent chapitre ne portent pas atteinte aux droits dont la victime d'un dommage peut se prévaloir au titre du droit de la responsabilité contractuelle ou extracontractuelle ou au … |
| 7 | [Code civil, article 1246](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033019109) | 0,080 | Toute personne responsable d'un préjudice écologique est tenue de le réparer. |
| 8 | [Code de procédure pénale, article 2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024496925) | 0,075 | L'action civile en réparation du dommage causé par un crime, un délit ou une contravention appartient à tous ceux qui ont personnellement souffert du dommage directement causé par l'infraction. La ren… |
| 9 | [Cour de cassation, civile, Chambre civile 3, 4 avril 2024, 22-21.132, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049385451) | 0,124 | Sommaire : RESPONSABILITE DELICTUELLE OU QUASI DELICTUELLE - Dommage - Réparation - Réparation intégrale - Portée - Proportionnalité de la réparation par rapport à son coût - Appréciation - Exclusion … |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 29 mars 2023, 22-83.911, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047395967) | 0,057 | Sommaire : DESTRUCTIONS, DEGRADATIONS ET DETERIORATIONS - Destruction, dégradation ou détérioration d'un bien appartenant à autrui - Caractère léger ou grave du dommage - Appréciation souveraine - Car… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 20 octobre 2020, 19-84.641, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042486367) | 0,056 | Sommaire : ACTION CIVILE - Préjudice - Réparation - Partage de responsabilité - Faute de la victime - Victime d'une infraction intentionnelle contre les biens - Faute ayant concouru à la réalisation d… |
| 12 | [Cour de cassation, civile, Chambre commerciale, 3 juillet 2024, 21-14.947, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049906517) | 0,056 | Sommaire : RESPONSABILITE DELICTUELLE OU QUASI DELICTUELLE - Dommage - Réparation - Obligation - Bénéficiaires - Tiers à un contrat - Opposabilité des conditions et limites de la responsabilité s'appl… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 20 s

> Oui, votre voisin a l'obligation de réparer le dommage causé à votre clôture [1].
>
> La règle générale prévoit que « tout fait quelconque de l'homme, qui cause à autrui un dommage, oblige celui par la faute duquel il est arrivé à le réparer » [1].
>
> Appliqué à votre cas particulier, le fait d'avoir cassé votre clôture constitue une faute qui oblige directement votre voisin à en réparer les conséquences [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 7 s

> Le voisin doit réparer le dommage causé à votre clôture s’il a agi par sa faute, sa négligence ou son imprudence [1, 2].
>
> **Explication** :
> Le droit français impose que toute personne causant un dommage à autrui (ici, la destruction de votre clôture) répare intégralement la victime, sans que le responsable puisse limiter la réparation [4]. La faute doit être prouvée par vous, mais si elle est établie, le voisin doit indemniser les coûts de remplacement ou de réparation de votre clôture, sans que son budget ne soit pris en compte pour réduire cette somme [4].

### Question 7

**Que dit l'article 9 du code civil ?**

Type : courante. Attendu : article 9.

- Termes proposés par Gemini : droit au respect de la vie privée, protection des droits de la personnalité, mesures pour prescrire ou faire cesser une atteinte
- Articles proposés par Gemini : article 9 — Code civil

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code civil, article 9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006419288) | 1,000 | Chacun a droit au respect de sa vie privée. Les juges peuvent, sans préjudice de la réparation du dommage subi, prescrire toutes mesures, telles que séquestre, saisie et autres, propres à empêcher ou … |
| 2 | [Code civil, article 16](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006419320) | 0,070 | La loi assure la primauté de la personne, interdit toute atteinte à la dignité de celle-ci et garantit le respect de l'être humain dès le commencement de sa vie. |
| 3 | [Code civil, article 16-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019983160) | 0,067 | Le juge peut prescrire toutes mesures propres à empêcher ou faire cesser une atteinte illicite au corps humain ou des agissements illicites portant sur des éléments ou des produits de celui-ci, y comp… |
| 4 | [Code pénal, article 226-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049312755) | 0,061 | Est puni d'un an d'emprisonnement et de 45 000 euros d'amende le fait, au moyen d'un procédé quelconque, volontairement de porter atteinte à l'intimité de la vie privée d'autrui : 1° En captant, enreg… |
| 5 | [Code pénal, article 226-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020630884) | 0,050 | Les personnes morales déclarées responsables pénalement, dans les conditions prévues par l'article 121-2, des infractions définies à la présente section encourent, outre l'amende suivant les modalités… |
| 6 | [Code pénal, article 226-4-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047087825) | 0,050 | Sans préjudice de l'application de l'article 226-4, dans le cas où le caractère privé du lieu est matérialisé physiquement, pénétrer sans autorisation dans la propriété privée rurale ou forestière d'a… |
| 7 | [Code pénal, article 226-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006417934) | 0,048 | La tentative des infractions prévues par la présente section est punie des mêmes peines. |
| 8 | [Code pénal, article 226-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006417930) | 0,047 | Est puni des mêmes peines le fait de conserver, porter ou laisser porter à la connaissance du public ou d'un tiers ou d'utiliser de quelque manière que ce soit tout enregistrement ou document obtenu à… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 11 mars 2020, 19-13.716, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000041784034) | 0,061 | Sommaire : PROTECTION DES DROITS DE LA PERSONNE - Respect de la vie privée - Atteinte - Caractérisation - Défaut - Cas - Proportionnalité par rapport aux droits et intérêts en cause L'atteinte portée … |
| 10 | [Cour de cassation, civile, Chambre civile 1, 17 février 2021, 19-24.780, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043200262) | 0,058 | Sommaire : PROTECTION DES DROITS DE LA PERSONNE - Respect de la vie privée - Atteinte - Atteinte à l'intimité de la vie privée - Office du juge - Recherche d'un équilibre entre les droits - Eléments à… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 4 mars 2021, 20-11.726, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043253034) | 0,058 | Sommaire : CONVENTION DE SAUVEGARDE DES DROITS DE L'HOMME ET DES LIBERTES FONDAMENTALES - Article 8 - Respect de la vie privée et familiale - Atteinte - Conditions pour s'en prévaloir - Intérêt à agir… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 24 juin 2026, 25-20.483, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054339869) | 0,056 | Sommaire : PROTECTION DES DROITS DE LA PERSONNE - Respect de la vie privée - Domaine d'application - Droit au respect de la voix de la personne 1) A l'instar de son image, la voix d'une personne est l… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 9 s

> L'article 9 du Code civil pose la règle générale selon laquelle « Chacun a droit au respect de sa vie privée » [1].
>
> Pour empêcher ou faire cesser une atteinte à cette intimité, les juges peuvent ordonner différentes mesures, comme une saisie ou un séquestre, sans faire obstacle à la réparation du dommage subi [1].
>
> Dans le cas particulier où il y a urgence, les juges peuvent ordonner ces mesures en référé [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 7 s

> L’**article 9 du Code civil** protège le droit au respect de la **vie privée** de chaque personne.
>
> Il interdit toute atteinte à cette intimité et permet aux juges, en cas de dommage, de prescrire des mesures pour l’éviter ou la faire cesser, comme une **saisie** ou un **séquestre**. Ces mesures peuvent être ordonnées même en cas d’**urgence** sans attendre une décision classique [1].
>
> *(Pas de distinction par cas particulier dans cette source.)*

### Question 8

**Quel est le délai pour faire appel d'un jugement en matière contentieuse ?**

Type : courante. Attendu : article 538.

- Termes proposés par Gemini : délai d'appel d'un jugement en matière contentieuse, computation des délais de recours
- Articles proposés par Gemini : article 538 — Code de procédure civile, article 641 — Code de procédure civile, article 642 — Code de procédure civile

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 538](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410858) | 0,147 | Le délai de recours par une voie ordinaire est d'un mois en matière contentieuse ; il est de quinze jours en matière gracieuse. |
| 2 | [Code de procédure civile, article 84](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034757065) | 0,111 | Le délai d'appel est de quinze jours à compter de la notification du jugement. Le greffe procède à cette notification adressée aux parties par lettre recommandée avec demande d'avis de réception. Il n… |
| 3 | [Code de procédure civile, article 1102](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411947) | 0,103 | Les décisions du juge aux affaires familiales sont susceptibles d'appel, à l'exception de celles qui prononcent le divorce. Le délai d'appel est de quinze jours ; il court à compter de la date de la d… |
| 4 | [Code de procédure civile, article 908](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869023) | 0,091 | A peine de caducité de la déclaration d'appel, relevée d'office, l'appelant dispose d'un délai de trois mois à compter de la déclaration d'appel pour remettre ses conclusions au greffe. |
| 5 | [Code de procédure pénale, article 498](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021331547) | 0,090 | Sans préjudice de l'article 505, l'appel est interjeté dans le délai de dix jours à compter du prononcé du jugement contradictoire. Toutefois, le délai d'appel ne court qu'à compter de la significatio… |
| 6 | [Code de procédure pénale, article 499](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006576758) | 0,086 | Si le jugement est rendu par défaut ou par itératif défaut, le délai d'appel ne court qu'à compter de la signification du jugement, quel qu'en soit le mode. |
| 7 | [Code de procédure pénale, article 500](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006576759) | 0,082 | En cas d'appel d'une des parties pendant les délais ci-dessus, les autres parties ont un délai supplémentaire de cinq jours pour interjeter appel. |
| 8 | [Code de procédure civile, article 540](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039725883) | 0,080 | Si le jugement a été rendu par défaut ou s'il est réputé contradictoire, le juge a la faculté de relever le défendeur de la forclusion résultant de l'expiration du délai si le défendeur, sans qu'il y … |
| 9 | [Cour de cassation, civile, Chambre civile 2, 12 décembre 2024, 22-15.596, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000050784522) | 0,140 | Sommaire : OUTRE-MER - Polynésie française - Procédure civile - Appel civil - Délai - Calcul Il résulte de l'article 336 du code de procédure civile de la Polynésie française, que le délai pour interj… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 28 mars 2024, 22-11.631, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049385195) | 0,086 | Sommaire : PROCEDURE CIVILE - Procédure gracieuse - Ordonnance sur requête - Ordonnance ne faisant pas droit à la requête - Voies de recours - Appel - Délai - Point de départ - Jour du prononcé de l'o… |
| 11 | [Cour de cassation, civile, Chambre commerciale, 9 décembre 2020, 19-14.441, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042708718) | 0,080 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Procédure (dispositions générales) - Voies de recours - Exercice - Appel - Jugement autorisant la reprise des actions individuelles des c… |
| 12 | [Cour de cassation, civile, Chambre commerciale, 6 juillet 2022, 19-19.107, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046056281) | 0,078 | 1°) ALORS QUE l'indication dans la décision des voies de recours, qui, avec l'indication du délai, rend opposable le délai de recours de deux mois pour contester une créance assise et liquidée par une… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 20 s

> Selon l'article 538 du Code de procédure civile, texte de loi, « Le délai de recours par une voie ordinaire est d'un mois en matière contentieuse ; il est de quinze jours en matière gracieuse. » [1].
>
> En matière contentieuse, ce délai de recours est ainsi fixé à un mois [1].
>
> Les sources ne précisent pas expressément les dispositions particulières relatives à l'appel ni le point de départ de ce délai.

**Ministral 3 3B, local** : ✅ réponse affichée, en 11 s

> **Règle générale applicable** :
> En matière contentieuse devant les juridictions françaises, le délai pour faire appel est de **un mois** à compter de la notification du jugement [1].
>
> **Conditions et exceptions** :
> - Ce délai s’applique **indépendamment de la juridiction** (tribunal judiciaire, cour d’appel, etc.) sauf dérogation locale (comme en Polynésie française, où il est de deux mois [4]).
> - Le délai commence à courir **à compter de la notification du jugement** (lettre recommandée avec AR ou équivalent).
> - Le **jour de la notification et le jour de l’échéance ne sont pas inclus** dans le calcul [4].
> - En cas d’appel d’un jugement **exclusivement sur la compétence** (article 84), le délai est de **quinze jours** [2].
> - Pour les **appels avec représentation obligatoire**, le délai reste de un mois, mais l’appelant doit ensuite respecter un délai supplémentaire de **trois mois** pour remettre ses conclusions (article 908) [3].

### Question 9

**Comment rectifier une erreur matérielle dans un jugement ?**

Type : courante. Attendu : article 462.

- Termes proposés par Gemini : rectification d'erreur matérielle ou omission matérielle affectant un jugement, saisine de la juridiction par requête
- Articles proposés par Gemini : article 462 — Code de procédure civile, article 710 — Code de procédure pénale

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 462](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000022892012) | 0,224 | Les erreurs et omissions matérielles qui affectent un jugement, même passé en force de chose jugée, peuvent toujours être réparées par la juridiction qui l'a rendu ou par celle à laquelle il est défér… |
| 2 | [Code de procédure pénale, article 710](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051450258) | 0,139 | Tous incidents contentieux relatifs à l'exécution sont portés devant le tribunal ou la cour qui a prononcé la sentence ; cette juridiction peut également procéder à la rectification des erreurs pureme… |
| 3 | [Code de procédure pénale, article 778](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038312199) | 0,093 | Lorsque au cours d'une procédure quelconque le procureur de la République ou le juge d'instruction constate qu'un individu a été condamné sous une fausse identité ou a usurpé un état civil, il est imm… |
| 4 | [Code de procédure civile, article 1047](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034723899) | 0,083 | Les erreurs ou omissions purement matérielles qui, en application de l'article 99-1 du code civil, peuvent faire l'objet d'une rectification par l'officier de l'état civil, sont : 1° L'erreur ou l'omi… |
| 5 | [Code de procédure pénale, article 626](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029121985) | 0,071 | La personne reconnue coupable d'un crime ou d'un délit par une décision pénale définitive ou, en cas d'incapacité, son représentant légal ou, en cas de décès ou d'absence déclarée, les personnes menti… |
| 6 | [Code de procédure pénale, article 622](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029122006) | 0,065 | La révision d'une décision pénale définitive peut être demandée au bénéfice de toute personne reconnue coupable d'un crime ou d'un délit lorsque, après une condamnation, vient à se produire un fait no… |
| 7 | [Code de procédure pénale, article 372](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044568657) | 0,060 | La partie civile, dans le cas d'acquittement comme dans celui d'exemption de peine, peut demander réparation du dommage résultant de la faute de l'accusé, telle qu'elle résulte des faits qui sont l'ob… |
| 8 | [Code de procédure pénale, article R53-21-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033221217) | 0,051 | Le magistrat compétent doit faire connaître sa décision à l'intéressé, par lettre recommandée avec demande d'avis de réception, dans un délai de trois mois à compter de la réception de la demande. A d… |
| 9 | [Cour de cassation, civile, Chambre civile 3, 22 mars 2018, 17-14.168, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036779547) | 0,128 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Erreur matérielle - Pouvoirs des juges - Applications diverses - Documents de la copropriété - Etat descriptif de division Le juge a le pouvoir de stat… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 5 février 2026, 23-18.951, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053452226) | 0,124 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Erreur matérielle - Etendue - Détermination Il résulte de l'article 462 du code de procédure civile qu'une requête en rectification d'erreur matérielle… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 19 mai 2022, 21-10.580, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045823081) | 0,123 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Erreur matérielle - Décision rectificative - Effet sur la décision rectifiée - Délai d'appel - Absence d'influence En application de l'article 462 du c… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 11 janvier 2018, 16-26.168, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036635201) | 0,119 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Décision frappée de pourvoi - Requête en rectification - Cour de cassation - Recevabilité - Conditions - Détermination - Portée Les erreurs et omission… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 20 s

> En matière civile, selon l'article 462 du code de procédure civile, les erreurs et omissions matérielles affectant un jugement, même passé en force de chose jugée, peuvent toujours être réparées par la juridiction qui l'a rendu ou par celle à laquelle il est déféré [1]. Le juge est saisi par requête de l'une des parties, par requête commune, ou se saisit d'office [1]. Il statue sans audience sur requête, à moins qu'il n'estime nécessaire d'entendre les parties [1]. Si la décision rectifiée est passée en force de chose jugée, la décision rectificative ne peut être attaquée que par la voie du recours en cassation [1].
>
> En matière pénale, selon l'article 710 du code de procédure pénale, la juridiction ayant prononcé la sentence peut procéder à la rectification des erreurs purement matérielles contenues dans ses décisions [2]. Sont également compétents le tribunal, la cour ou la chambre de l'instruction du ressort de détention du condamné [2]. Pour statuer, la juridiction tient compte du comportement du condamné depuis la condamnation, de sa personnalité et de sa situation matérielle, familiale et sociale [2]. L'affaire est jugée à juge unique, sauf renvoi insusceptible de recours devant la formation collégiale si la complexité du dossier le justifie [2].

**Ministral 3 3B, local** : ✅ réponse affichée, en 12 s

> **Règle générale** :
> Une erreur matérielle dans un jugement, même passé en force de chose jugée, peut être réparée par la juridiction qui l’a rendu ou par celle à laquelle il est déféré, **sans délai imposé** [1]. La rectification est effectuée par une décision notifiée comme le jugement original, mentionnée sur la minute et les expéditions.
>
> **Conditions** :
> - La requête peut être déposée par une ou les deux parties, ou par le juge d’office.
> - La décision rectificative peut concerner **toute erreur matérielle**, y compris dans les motifs du jugement [3].
> - Elle ne peut être attaquée que par la voie du recours en cassation si le jugement rectifié est en force de chose jugée [1, 4].
>
> **Exceptions** :
> - Si la rectification ne modifie pas l’effet essentiel du jugement, elle ne peut être considérée comme une erreur matérielle [manque de précision sur ce critère dans les sources].
> - Aucune durée légale n’est fixée pour la saisine, mais le délai d’appel du jugement rectifié reste celui initialement prévu [4].

### Question 10

**Au bout de combien de temps l'instance est-elle périmée ?**

Type : courante. Attendu : article 386.

- Termes proposés par Gemini : délai de péremption de l'instance civile, extinction de l'instance par l'inaction des parties
- Articles proposés par Gemini : article 386 — Code de procédure civile, article 387 — Code de procédure civile, article 388 — Code de procédure civile

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 386](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410611) | 0,222 | L'instance est périmée lorsque aucune des parties n'accomplit de diligences pendant deux ans. |
| 2 | [Code de procédure civile, article 392](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051928780) | 0,151 | L'interruption de l'instance emporte celle du délai de péremption. Ce délai continue à courir en cas de suspension de l'instance sauf si celle-ci n'a lieu que pour un temps ou jusqu'à la survenance d'… |
| 3 | [Code de procédure civile, article 387](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410612) | 0,140 | La péremption peut être demandée par l'une quelconque des parties. Elle peut être opposée par voie d'exception à la partie qui accomplit un acte après l'expiration du délai de péremption. |
| 4 | [Code de procédure civile, article 388](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034747105) | 0,133 | La péremption doit, à peine d'irrecevabilité, être demandée ou opposée avant tout autre moyen ; elle est de droit. Le juge peut la constater d'office après avoir invité les parties à présenter leurs o… |
| 5 | [Code de procédure civile, article 389](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410614) | 0,107 | La péremption n'éteint pas l'action ; elle emporte seulement extinction de l'instance sans qu'on puisse jamais opposer aucun des actes de la procédure périmée ou s'en prévaloir. |
| 6 | [Code de procédure civile, article 391](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038810363) | 0,107 | Le délai de péremption court contre toutes personnes physiques ou morales, même mineures ou majeures protégées, sauf leur recours contre leur représentant légal ou la personne chargée de la mesure de … |
| 7 | [Code de procédure civile, article 393](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410618) | 0,104 | Les frais de l'instance périmée sont supportés par celui qui a introduit cette instance. |
| 8 | [Code de procédure civile, article 385](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410610) | 0,103 | L'instance s'éteint à titre principal par l'effet de la péremption, du désistement d'instance ou de la caducité de la citation. Dans ces cas, la constatation de l'extinction de l'instance et du dessai… |
| 9 | [Cour de cassation, civile, Chambre civile 2, 1 décembre 2022, 21-15.589, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046683163) | 0,119 | Sommaire : PROCEDURE CIVILE - Instance - Péremption - Délai - Point de départ Selon l'article R.142-10-10 du code de la sécurité sociale, dans sa rédaction issue du décret n° 2019-1506 du 30 décembre … |
| 10 | [Cour de cassation, civile, Chambre civile 2, 14 janvier 2021, 19-20.721, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043045896) | 0,115 | Sommaire : PROCEDURE CIVILE - Instance - Péremption - Délai - Interruption - Radiation du rôle en application de l'article 526 du code de procédure civile - Conditions - Acte d'exécution significative… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 21 novembre 2024, 22-16.808, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000050704023) | 0,107 | Sommaire : PROCEDURE CIVILE - Instance - Péremption - Application (non) - Tribunal d'instance du ressort - Transfert de la procédure en cours - Suppression d'un tribunal d'instance - Cas Selon l'artic… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 20 novembre 2025, 23-12.909, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052833515) | 0,104 | Sommaire : PROCEDURE CIVILE - Instance - Péremption - Interruption - Causes - Décès de l'avocat Encourt la cassation, pour violation des articles 369 et 392, alinéa 1er, du code de procédure civile, l… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 9 s

> Selon l'article 386 du Code de procédure civile, « L'instance est périmée lorsque aucune des parties n'accomplit de diligences pendant deux ans » [1].
>
> Le délai requis est ainsi de deux ans sans qu'aucune des parties n'accomplisse de diligences [1].

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 15 s

Motif du refus : « 24 mois » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

### Question 11

**Pendant combien de temps peut-on poursuivre l'exécution d'un jugement ?**

Type : courante. Attendu : article L111-4.

- Termes proposés par Gemini : délai de prescription pour l'exécution d'un titre exécutoire, décision de justice, prescription des titres exécutoires
- Articles proposés par Gemini : article L111-4 — Code des procédures civiles d'exécution

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code des procédures civiles d'exécution, article L111-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025025648) | 0,175 | L'exécution des titres exécutoires mentionnés aux 1° à 3° de l'article L. 111-3 ne peut être poursuivie que pendant dix ans, sauf si les actions en recouvrement des créances qui y sont constatées se p… |
| 2 | [Code de procédure civile, article 501](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410775) | 0,103 | Le jugement est exécutoire, sous les conditions qui suivent, à partir du moment où il passe en force de chose jugée à moins que le débiteur ne bénéficie d'un délai de grâce ou le créancier de l'exécut… |
| 3 | [Code des procédures civiles d'exécution, article L111-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053936502) | 0,084 | Seuls constituent des titres exécutoires : 1° Les décisions des juridictions de l'ordre judiciaire ou de l'ordre administratif lorsqu'elles ont force exécutoire, ainsi que les accords auxquels ces jur… |
| 4 | [Code des procédures civiles d'exécution, article R533-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939552) | 0,061 | La publicité définitive est effectuée dans un délai de deux mois courant selon le cas : 1° Du jour où le titre constatant les droits du créancier est passé en force de chose jugée ; 2° Si la procédure… |
| 5 | [Code des procédures civiles d'exécution, article R221-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025938583) | 0,057 | Si, dans un délai de deux ans qui suit le commandement de payer, aucun acte d'exécution n'est intervenu, les poursuites ne peuvent être engagées que sur un nouveau commandement. Toutefois, l'effet int… |
| 6 | [Code civil, article 2224](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019017112) | 0,055 | Les actions personnelles ou mobilières se prescrivent par cinq ans à compter du jour où le titulaire d'un droit a connu ou aurait dû connaître les faits lui permettant de l'exercer. |
| 7 | [Code de procédure civile, article 503](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410778) | 0,055 | Les jugements ne peuvent être exécutés contre ceux auxquels ils sont opposés qu'après leur avoir été notifiés, à moins que l'exécution n'en soit volontaire. En cas d'exécution au seul vu de la minute,… |
| 8 | [Code de procédure pénale, article 754](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006578231) | 0,048 | Elle ne peut être exercée que cinq jours après un commandement fait au condamné à la requête de la partie poursuivante. Dans le cas où le jugement de condamnation n'a pas été précédemment signifié au … |
| 9 | [Cour de cassation, civile, Chambre civile 2, 5 octobre 2023, 20-23.523, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048176166) | 0,108 | Sommaire : PROCEDURES CIVILES D'EXECUTION - Mesures d'exécution forcée - Titre - Titre exécutoire - Définition Selon l'article L. 111-3, 1°, du code des procédures civiles d'exécution, constituent des… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 2 décembre 2021, 20-14.092, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044441102) | 0,078 | Sommaire : UNION EUROPEENNE - Coopération judiciaire en matière civile - Compétence judiciaire, reconnaissance et exécution des décisions - Règlement (UE) n° 1215/2012 du Parlement européen et du Cons… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 19 mars 2020, 18-23.782, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000041784065) | 0,066 | Sommaire : OUTRE-MER - Nouvelle-Calédonie - Saisie - Saisie-arrêt - Prescription - Loi applicable - Détermination L'action en exécution d'une décision juridictionnelle, qui constitue une instance dist… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 9 décembre 2020, 19-15.207, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042708694) | 0,064 | Sommaire : OUTRE-MER - Nouvelle-Calédonie - Exécution de titres exécutoires - Prescription - Délai de droit commun Il résulte des articles 2224 du code civil de la Nouvelle-Calédonie et 25, II, de la … |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 29 s

> **Texte de loi**
> Selon l'article L. 111-4 du code des procédures civiles d'exécution, renvoyant à l'article L. 111-3, 1°, du même code, l'exécution des décisions des juridictions de l'ordre judiciaire ou de l'ordre administratif lorsqu'elles ont force exécutoire ne peut être poursuivie que pendant dix ans [1] [2].
> À titre d'exception, ce délai ne s'applique pas « si les actions en recouvrement des créances qui y sont constatées se prescrivent par un délai plus long » [1].
> En outre, le délai mentionné à l'article 2232 du code civil n'est pas applicable à cette exécution [1].
> Les sources ne précisent pas la durée des délais plus longs applicables à certaines créances.
>
> **Jurisprudence**
> Selon la Cour de cassation (Chambre civile 2, 5 octobre 2023, n° 20-23.523), ce délai de dix ans court à compter du jour où la décision constitue un titre exécutoire en ayant acquis force exécutoire [3].
> Pour constituer ce titre, le jugement exécutoire au sens de l'article 501 du code de procédure civile doit avoir été notifié au débiteur, sauf exécution volontaire, et être revêtu de la formule exécutoire, à moins que la loi n'en dispose autrement [3].

**Ministral 3 3B, local** : ✅ réponse affichée, en 12 s

> **Règle applicable :**
> L’exécution d’un jugement exécutoire (au sens de l’article **L111-3, 1°** du CPCe) est limitée à **dix ans**, sauf si la prescription de l’action en recouvrement est plus longue [1].
>
> **Conditions :**
> - Ce délai commence à courir dès que le jugement a acquis **force exécutoire** et est devenu un titre exécutoire (notifié au débiteur et revêtu de la formule exécutoire, sauf dérogation légale) [2].
> - Les titres exécutoires issus d’accords conférant force exécutoire aux juridictions (ex. : transaction judiciaire) sont également concernés [2].
>
> *Manque les exceptions spécifiques aux créances non prescriptibles (ex. : dettes fiscales) ou aux titres exécutoires administratifs.*

### Question 12

**Quelle est la durée initiale de la garde à vue ?**

Type : courante. Attendu : article 63.

- Termes proposés par Gemini : durée de la garde à vue, placement en garde à vue, prolongation
- Articles proposés par Gemini : article 63 — Code de procédure pénale

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure pénale, article 63](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038311888) | 0,183 | I.-Seul un officier de police judiciaire peut, d'office ou sur instruction du procureur de la République, placer une personne en garde à vue. Dès le début de la mesure, l'officier de police judiciaire… |
| 2 | [Code de procédure pénale, article 63-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023876559) | 0,134 | L'avocat désigné dans les conditions prévues à l'article 63-3-1 peut communiquer avec la personne gardée à vue dans des conditions qui garantissent la confidentialité de l'entretien. La durée de l'ent… |
| 3 | [Code de procédure pénale, article 706-88](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054725230) | 0,127 | Pour l'application des articles 63,77 et 154, si les nécessités de l'enquête ou de l'instruction relatives à l'une des infractions entrant dans le champ d'application de l'article 706-73 l'exigent, la… |
| 4 | [Code de procédure pénale, article 64](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023876589) | 0,114 | I.-L'officier de police judiciaire établit un procès-verbal mentionnant : 1° Les motifs justifiant le placement en garde à vue, conformément aux 1° à 6° de l'article 62-2 ; 2° La durée des auditions d… |
| 5 | [Code de procédure pénale, article 803-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029370879) | 0,111 | En cas de nécessité et par dérogation aux dispositions de l'article 803-2, la personne peut comparaître le jour suivant et peut être retenue à cette fin dans des locaux de la juridiction spécialement … |
| 6 | [Code de la justice pénale des mineurs, article L413-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039088207) | 0,110 | Après avoir avisé le procureur de la République ou le juge d'instruction du placement en garde à vue du mineur, l'officier de police judiciaire en informe les représentants légaux et la personne ou le… |
| 7 | [Code de procédure pénale, article 706-88-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054720697) | 0,099 | Pour l'application des articles 63, 77 et 154, si les nécessités de l'enquête ou de l'instruction relatives à l'une des infractions entrant dans le champ d'application de l'article 706-73-1 l'exigent,… |
| 8 | [Code de procédure pénale, article 62-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023865407) | 0,098 | La garde à vue s'exécute sous le contrôle du procureur de la République, sans préjudice des prérogatives du juge des libertés et de la détention prévues aux articles 63-4-2 et 706-88 à 706-88-2 en mat… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 21 février 2023, 22-83.695, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047233637) | 0,135 | Sommaire : GARDE A VUE - Procédure de déferrement et de retenue dans les locaux de la juridiction - Garde à vue d'une durée de 72 heures au plus - Délai de comparution - Echéance - Cas - Instruction -… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 14 novembre 2019, 19-83.285, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039418982) | 0,127 | Sommaire : GARDE A VUE - Extension de la poursuite initiale - Notification - Effets - Garde à vue distincte (non) Il se déduit de l'article 65 du code de procédure pénale que la notification à la pers… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 2 mars 2021, 20-85.491, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043252978) | 0,119 | Sommaire : GARDE A VUE - Extension de la poursuite initiale - Droit de la défense - Notification du droit à l'assistance d'un avocat (oui) - Droit de s'entretenir confidentiellement avec son avocat av… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 17 septembre 2025, 25-80.555, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052267593) | 0,101 | Sommaire : GARDE A VUE - Droits de la personne gardée à vue - Notification - Moment - Moment où la personne se trouve en état d'en être informée - Circonstance insurmontable - Taux d'alcoolémie caract… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 14 s

> Selon l'article 63 du Code de procédure pénale, « la durée de la garde à vue ne peut excéder vingt-quatre heures » [1].
>
> Pour le respect de cette durée, l'heure de début de la mesure est fixée à l'heure à partir de laquelle la personne a été privée de liberté, si elle a été préalablement appréhendée ou soumise à une mesure de contrainte pour ces mêmes faits [1]. Si le placement en garde à vue intervient sans contrainte préalable mais dans le prolongement immédiat d'une audition, cette heure correspond à celle du début de l'audition [1]. Par ailleurs, si la personne a déjà été gardée à vue pour les mêmes faits, la durée des périodes précédentes s'impute sur la durée de la mesure [1].
>
> À titre exceptionnel, cette garde à vue peut être prolongée pour un nouveau délai de vingt-quatre heures au plus sur autorisation écrite et motivée du procureur de la République, si l'infraction visée est un crime ou un délit puni d'une peine d'emprisonnement supérieure ou égale à un an et selon les nécessités de la procédure [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 17 s

> La durée initiale de la garde à vue est fixée à **vingt-quatre heures** [1].
>
> **Conditions** :
> - Applicable dès le début de la mesure.
> - Ne peut être dépassée sans prolongation autorisée par le procureur de la République.
>
> *Manque les exceptions spécifiques aux cas de prolongation ou de cumul avec d'autres mesures de contrainte.*

### Question 13

**Critères du placement en détention provisoire**

Type : courante. Attendu : article 144.

- Termes proposés par Gemini : conditions et critères du placement en détention provisoire, insuffisance du contrôle judiciaire ou de l'assignation à résidence avec surveillance électronique
- Articles proposés par Gemini : article 144 — Code de procédure pénale, article 143-1 — Code de procédure pénale, article 137 — Code de procédure pénale, article 144-1 — Code de procédure pénale

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure pénale, article 144](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021332920) | 0,170 | La détention provisoire ne peut être ordonnée ou prolongée que s'il est démontré, au regard des éléments précis et circonstanciés résultant de la procédure, qu'elle constitue l'unique moyen de parveni… |
| 2 | [Code de procédure pénale, article 142-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048441827) | 0,090 | L'assignation à résidence avec surveillance électronique peut être ordonnée, d'office ou à la demande de l'intéressé, par le juge d'instruction ou par le juge des libertés et de la détention si la per… |
| 3 | [Code de procédure pénale, article 143-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021332922) | 0,087 | Sous réserve des dispositions de l'article 137, la détention provisoire ne peut être ordonnée ou prolongée que dans l'un des cas ci-après énumérés : 1° La personne mise en examen encourt une peine cri… |
| 4 | [Code de procédure pénale, article 142-6-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048432629) | 0,086 | En matière correctionnelle, lorsque la peine encourue est égale ou supérieure à trois ans d'emprisonnement, s'il n'a pas été procédé à la vérification de la faisabilité technique de la mesure par le s… |
| 5 | [Code de procédure pénale, article 137](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021331521) | 0,085 | Toute personne mise en examen, présumée innocente, demeure libre. Toutefois, en raison des nécessités de l'instruction ou à titre de mesure de sûreté, elle peut être astreinte à une ou plusieurs oblig… |
| 6 | [Code de procédure pénale, article 142-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021331490) | 0,074 | L'assignation à résidence avec surveillance électronique est assimilée à une détention provisoire pour l'imputation intégrale de sa durée sur celle d'une peine privative de liberté, conformément à l'a… |
| 7 | [Code de procédure pénale, article 144-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043342511) | 0,074 | La détention provisoire ne peut excéder une durée raisonnable, au regard de la gravité des faits reprochés à la personne mise en examen et de la complexité des investigations nécessaires à la manifest… |
| 8 | [Code de procédure pénale, article D32-20](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000022968509) | 0,065 | Conformément aux dispositions des articles 141-2 et 142-8, si la personne mise en examen se soustrait volontairement aux obligations de l'assignation à résidence avec surveillance électronique, le jug… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 12 novembre 2026, 26-85.446, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055166706) | 0,124 | Sommaire : CONTROLE JUDICIAIRE - Révocation du contrôle judiciaire - Critères - Inexécution des obligations - Placement en détention provisoire - Motivation - Etendue L'article 141-2 du code de procéd… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 14 janvier 2026, 25-87.086, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053402908) | 0,116 | Sommaire : MINEUR - Détention provisoire - Placement en détention provisoire - Conditions - Détermination Il résulte de l'article L. 334-2 du code de la justice pénale des mineurs que la détention pro… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 1 octobre 2024, 24-84.238, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000050316434) | 0,068 | Sommaire : DETENTION PROVISOIRE - Décision de prolongation - Motifs - Insuffisance des obligations de l'assignation à résidence avec surveillance électronique mobile - Constatation - Insuffisance d'un… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 15 octobre 2019, 19-84.799, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039285268) | 0,066 | Sommaire : DETENTION PROVISOIRE - Décision de mise en détention provisoire - Motifs - Insuffisance des obligations du contrôle judiciaire - Insuffisance des obligations de l'assignation à résidence - … |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 20 s

> Selon l'article 137 du code de procédure pénale, la personne mise en examen demeure libre, mais peut, à titre exceptionnel, être placée en détention provisoire si les obligations du contrôle judiciaire ou de l'assignation à résidence avec surveillance électronique ne permettent pas d'atteindre les nécessités de l'instruction ou de sûreté [3].
>
> Selon l'article 143-1 du même code, la mesure ne peut être ordonnée que si la personne encourt une peine criminelle ou une peine correctionnelle d'une durée égale ou supérieure à trois ans d'emprisonnement [2]. Elle peut également l'être si la personne se soustrait volontairement aux obligations du contrôle judiciaire ou d'une assignation à résidence avec surveillance électronique [2].
>
> Selon l'article 144 du code de procédure pénale, il doit être démontré qu'elle constitue « l'unique moyen » d'atteindre l'un au moins des objectifs suivants [1] :
> - conserver les preuves ou indices matériels [1] ;
> - empêcher une pression sur les témoins, les victimes ou leur famille [1] ;
> - empêcher une concertation frauduleuse avec les coauteurs ou complices [1] ;
> - protéger la personne mise en examen [1] ;
> - garantir son maintien à disposition de la justice [1] ;
> - mettre fin à l'infraction ou prévenir son renouvellement [1] ;
> - mettre fin au trouble exceptionnel et persistant à l'ordre public, motif exclu en matière correctionnelle [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 30 s

> **Règles générales sur le placement en détention provisoire [1, 2, 3, 4] :**
> La détention provisoire ne peut être ordonnée que si elle répond à **l’unique moyen** d’atteindre l’un des objectifs énumérés à l’article 144 (conserver des preuves, empêcher une pression sur les témoins, etc.) et si ces objectifs ne peuvent être atteints par le contrôle judiciaire ou l’assignation à résidence avec surveillance électronique. Elle est **exclue** si la personne encourt une peine **correctionnelle inférieure à trois ans** ou une peine criminelle sans nécessité absolue [2].
>
> **Conditions spécifiques** :
> - **Encourt une peine criminelle** ou une peine correctionnelle ≥ 3 ans d’emprisonnement [2].
> - **Soustrait volontairement** aux obligations du contrôle judiciaire ou de l’assignation à résidence [2].
> - **Durée raisonnable** : limitée par le juge d’instruction ou le JLD, sans dépasser ce qui est nécessaire à l’instruction [4].
>
> **Exceptions** :
> - **Matière correctionnelle** : l’alinéa 7 de l’article 144 ne s’applique pas [1].
> - **Minorité** : les mêmes critères s’appliquent, mais avec des éléments de personnalité préalables [5] *(manque de précision sur les sources pour les mineurs au-delà de l’article 144)*.
>
> *Les sources ne précisent pas les modalités de "éléments précis et circonstanciés" pour les mineurs au-delà de l’article 144, ni les exceptions liées à des peines inférieures à 3 ans en matière correctionnelle.*

### Question 14

**À partir de quel âge un mineur est-il présumé capable de discernement ?**

Type : courante. Attendu : article L11-1.

- Termes proposés par Gemini : responsabilité pénale des mineurs, présomption de discernement, seuil d'âge
- Articles proposés par Gemini : article L11-1 — Code de la justice pénale des mineurs, article 122-8 — Code pénal

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de la justice pénale des mineurs, article L11-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043203791) | 0,207 | Lorsqu'ils sont capables de discernement, les mineurs, au sens de l'article 388 du code civil, sont pénalement responsables des crimes, délits ou contraventions dont ils sont reconnus coupables. Les m… |
| 2 | [Code pénal, article 122-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039099354) | 0,194 | Les mineurs capables de discernement sont pénalement responsables des crimes, délits ou contraventions dont ils ont été reconnus coupables, en tenant compte de l'atténuation de responsabilité dont ils… |
| 3 | [Code de la justice pénale des mineurs, article R521-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043581674) | 0,132 | Le jugement déclarant un mineur âgé de moins de treize ans coupable d'une infraction pénale est motivé au regard de la présomption d'absence de capacité de discernement prévue à l'article L. 11-1. La … |
| 4 | [Code de la justice pénale des mineurs, article R11-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043581198) | 0,128 | La capacité de discernement du mineur âgé de moins de treize ans et l'absence de capacité de discernement du mineur âgé d'au moins treize ans peuvent être établies notamment par leurs déclarations, ce… |
| 5 | [Code de la justice pénale des mineurs, article D411-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043609715) | 0,116 | La présomption d'absence de capacité de discernement des mineurs âgés de moins de treize ans prévue à l'article L. 11-1 n'interdit pas leur audition au cours de l'enquête ou sur commission rogatoire d… |
| 6 | [Code de la justice pénale des mineurs, article L121-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039087989) | 0,098 | Le juge des enfants, statuant en chambre du conseil, peut, sur réquisitions du procureur de la République, si les circonstances et la personnalité du mineur le justifient, condamner un mineur âgé d'au… |
| 7 | [Code de la justice pénale des mineurs, article L231-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043203900) | 0,092 | La cour d'assises des mineurs connaît des crimes commis par les mineurs âgés de seize ans. Elle connaît également, lorsqu'ils sont connexes ou forment un ensemble indivisible avec des crimes commis pa… |
| 8 | [Code civil, article 388](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032207650) | 0,078 | Le mineur est l'individu de l'un ou l'autre sexe qui n'a point encore l'âge de dix-huit ans accomplis. Les examens radiologiques osseux aux fins de détermination de l'âge, en l'absence de documents d'… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 24 juin 2026, 25-88.075, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054339893) | 0,143 | Sommaire : LOIS ET REGLEMENTS - Application dans le temps - Loi pénale plus douce - Rétroactivité - Article L.11-1 du code de la justice pénale des mineurs L'application dans le temps des lois relativ… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 9 décembre 2026, 26-11.471, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055232984) | 0,121 | 8. La Cour européenne considère en effet que toute personne étrangère se déclarant mineur non accompagné lors de son arrivée sur le territoire européen bénéficie d'une présomption de minorité, qui con… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 9 décembre 2026, 25-20.218, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055221411) | 0,116 | 9. La Cour européenne considère en effet que toute personne étrangère se déclarant mineur non accompagné lors de son arrivée sur le territoire européen bénéficie d'une présomption de minorité, qui con… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 11 mai 2023, 23-80.986, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047570973) | 0,111 | Sommaire : MINEUR - Procédure - Ministère public - Renseignements socio-éducatifs - Recueil nécessaire - Mineur devenu majeur de moins de vingt-et-un an le jour des poursuites - Faits commis en partie… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 12 s

> Selon l'article L11-1 du Code de la justice pénale des mineurs, « les mineurs âgés d'au moins treize ans sont présumés être capables de discernement » [1].
>
> À l'inverse, les mineurs de moins de treize ans sont présumés ne pas l'être [1].
>
> D'après le même texte, « est capable de discernement le mineur qui a compris et voulu son acte et qui est apte à comprendre le sens de la procédure pénale dont il fait l'objet » [1].
>
> Enfin, « lorsqu'ils sont capables de discernement, les mineurs, au sens de l'article 388 du code civil, sont pénalement responsables des crimes, délits ou contraventions dont ils sont reconnus coupables » [1].

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 43 s

Motif du refus : « 18 ans » ne figure dans aucune source ; « 14 ans » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

### Question 15

**Délai de l'appelant pour conclure à la cour d'appel**

Type : courante. Attendu : article 908.

- Termes proposés par Gemini : délai de remise des conclusions par l'appelant au greffe, procédure avec représentation obligatoire devant la cour d'appel, caducité de la déclaration d'appel
- Articles proposés par Gemini : article 908 — Code de procédure civile, article 905-2 — Code de procédure civile, article 911 — Code de procédure civile

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 908](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869023) | 0,196 | A peine de caducité de la déclaration d'appel, relevée d'office, l'appelant dispose d'un délai de trois mois à compter de la déclaration d'appel pour remettre ses conclusions au greffe. |
| 2 | [Code de procédure civile, article 911](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048868931) | 0,125 | Sous les sanctions prévues aux articles 908 à 910, les conclusions sont notifiées aux avocats des parties dans le délai de leur remise au greffe de la cour. Sous les mêmes sanctions, elles sont signif… |
| 3 | [Code de procédure civile, article 906-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048852560) | 0,097 | A peine de caducité de la déclaration d'appel, relevée d'office par ordonnance du président de la chambre saisie ou du magistrat désigné par le premier président, l'appelant dispose d'un délai de deux… |
| 4 | [Code de procédure civile, article 909](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048868939) | 0,094 | L'intimé dispose, à peine d'irrecevabilité relevée d'office, d'un délai de trois mois à compter de la notification qui lui est faite des conclusions de l'appelant prévues à l'article 908 pour remettre… |
| 5 | [Code de procédure civile, article 906-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048852558) | 0,091 | Lorsque l'affaire est fixée à bref délai par le président de la chambre, l'appelant signifie la déclaration d'appel dans les vingt jours de la réception de l'avis de fixation qui lui est adressé par l… |
| 6 | [Code de procédure civile, article 84](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034757065) | 0,087 | Le délai d'appel est de quinze jours à compter de la notification du jugement. Le greffe procède à cette notification adressée aux parties par lettre recommandée avec demande d'avis de réception. Il n… |
| 7 | [Code de procédure civile, article 910](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869015) | 0,086 | L'intimé à un appel incident ou à un appel provoqué dispose, à peine d'irrecevabilité relevée d'office, d'un délai de trois mois à compter de la notification qui lui en est faite pour remettre ses con… |
| 8 | [Code de procédure civile, article 902](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048868957) | 0,077 | A moins qu'il ne soit fait application de l'article 906, le greffier adresse à chacun des intimés, par lettre simple, un exemplaire de la déclaration d'appel avec l'indication de l'obligation de const… |
| 9 | [Cour de cassation, civile, Chambre civile 2, 9 janvier 2020, 18-24.107, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000041482000) | 0,110 | Sommaire : APPEL CIVIL - Procédure avec représentation obligatoire - Conclusions - Conclusions de l'appelant - Délai - Point de départ - Date de l'expédition de la déclaration d'appel par lettre recom… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 1 juillet 2021, 20-14.449, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043759752) | 0,097 | Sommaire : APPEL CIVIL - Procédure avec représentation obligatoire - Déclaration d'appel - Caducité - Cas - Procédures fondées sur l'article 905 du code de procédure civile - Conclusions - Significati… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 6 décembre 2018, 17-27.206, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037819411) | 0,086 | MOYEN ANNEXE au présent arrêt Moyen produit par la SCP Nicolaÿ, de Lanouvelle et Hannotin, avocat aux Conseils, pour M. X... IL EST FAIT GRIEF à l'arrêt attaqué d'avoir déclaré Monsieur X... mal fondé… |
| 12 | [Cour de cassation, Cour de cassation saisie pour avis, 12 juillet 2018, 18-70.008, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037384051) | 0,083 | Sommaire : APPEL CIVIL - Procédure avec représentation obligatoire - Déclaration d'appel - Caducité - Domaine d'application - Détermination En application de l'article 905-1, alinéa 1, du code de proc… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 18 s

> Dans la procédure ordinaire avec mise en état, selon l'article 908 du code de procédure civile, l'appelant dispose d'un délai de trois mois à compter de la déclaration d'appel pour remettre ses conclusions au greffe, « A peine de caducité de la déclaration d'appel, relevée d'office » [1].
>
> En application de l'article 911 du code de procédure civile, les conclusions sont notifiées aux avocats dans le délai de leur remise au greffe et signifiées aux parties n'ayant pas constitué avocat au plus tard dans le mois suivant l'expiration de ce délai [2]. Le conseiller de la mise en état peut toutefois allonger ou réduire ce délai d'office ou sur demande, et écarter l'application des sanctions en cas de force majeure [2].
>
> Dans le cas particulier de la procédure à bref délai, selon l'article 906-2 du code de procédure civile, l'appelant dispose d'un délai de deux mois à compter de la réception de l'avis de fixation pour remettre ses conclusions au greffe, à peine de caducité relevée d'office [3]. Les conclusions doivent être notifiées aux avocats dans le délai de leur remise au greffe, ou signifiées dans le mois suivant son expiration aux parties sans avocat [3]. Ce délai peut être allongé ou réduit, et la sanction écartée en cas de force majeure par le président de la chambre saisie ou le magistrat désigné [3].

**Ministral 3 3B, local** : ✅ réponse affichée, en 29 s

> **Règle applicable** :
> L’appelant doit remettre ses conclusions au greffe dans un délai de **trois mois à compter de la déclaration d’appel**, sous peine de caducité de celle-ci [1]. Ce délai est **relevé d’office** par la cour d’appel [1].
>
> **Conditions et fondement** :
> - Le délai commence à courir dès l’**expédition de la déclaration d’appel** par lettre recommandée avec avis de réception (LRAR) [2].
> - Si la déclaration est établie sur support papier et envoyée par LRAR, le point de départ du délai est la date de l’envoi [2].
> - Aucune exception ou délai supplémentaire n’est prévu dans les sources fournies pour les cas particuliers (ex. : force majeure, erreur de calcul).
>
> *Manque une règle sur les délais pour les conclusions de l’appelée ou les éventuelles dispenses pour motifs légitimes.*

### Question 16

**Quelle peine encourt l'auteur d'un vol simple ?**

Type : courante. Attendu : article 311-3.

- Termes proposés par Gemini : peines encourues pour l'infraction de vol simple
- Articles proposés par Gemini : article 311-3 — Code pénal, article 311-1 — Code pénal

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code pénal, article 311-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418131) | 0,130 | Le vol est puni de trois ans d'emprisonnement et de 45 000 euros d'amende. |
| 2 | [Code pénal, article 311-4-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418135) | 0,118 | Le vol est puni de sept ans d'emprisonnement et de 100 000 euros d'amende lorsqu'il est commis par un majeur avec l'aide d'un ou plusieurs mineurs, agissant comme auteurs ou complices. Les peines sont… |
| 3 | [Code pénal, article 311-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418127) | 0,116 | Le vol est la soustraction frauduleuse de la chose d'autrui. |
| 4 | [Code pénal, article 311-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054716098) | 0,114 | Le vol est puni de cinq ans d'emprisonnement et de 75 000 euros d'amende : 1° Lorsqu'il est commis par plusieurs personnes agissant en qualité d'auteur ou de complice, sans qu'elles constituent une ba… |
| 5 | [Code pénal, article 311-4-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019203069) | 0,112 | Le vol est puni de sept ans d'emprisonnement et de 100 000 € d'amende lorsqu'il porte sur : 1° Un objet mobilier classé ou inscrit en application des dispositions du code du patrimoine ou un document … |
| 6 | [Code pénal, article 311-9-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051742414) | 0,110 | Toute personne qui a tenté de commettre un vol en bande organisée prévu par l'article 311-9 est exempte de peine si, ayant averti l'autorité administrative ou judiciaire, elle a permis d'éviter la réa… |
| 7 | [Code pénal, article 311-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023717688) | 0,109 | Le vol est puni de sept ans d'emprisonnement et de 100 000 € d'amende : 1° Lorsqu'il est précédé, accompagné ou suivi de violence sur autrui ayant entraîné une incapacité totale de travail pendant hui… |
| 8 | [Code pénal, article 311-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418143) | 0,108 | Le vol est puni de vingt ans de réclusion criminelle et de 150 000 euros d'amende lorsqu'il est commis soit avec usage ou menace d'une arme, soit par une personne porteuse d'une arme soumise à autoris… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 25 novembre 2026, 25-87.202 25-87.200, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055166665) | 0,117 | Faits et procédure 1. Il résulte des arrêts attaqués et des pièces soumises à l'examen de la Cour de cassation ce qui suit. 2. Le 4 juillet 2022, le juge d'instruction a ordonné la mise en accusation … |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 25 juin 2019, 18-84.653, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038734042) | 0,091 | Sommaire : ACTION CIVILE - Recevabilité - Vol - Partie civile - Société hôtelière - Obligation civile d'indemniser - Préjudice direct et personnel découlant de l'infraction - Applications diverses Le … |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 5 septembre 2018, 18-80.334, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037384294) | 0,083 | Sur le moyen unique de cassation, pris de la violation des articles préliminaire et 706-30-1 du code de procédure pénale ; Attendu qu'il résulte de l'arrêt attaqué et des pièces de procédure que M. Z.… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 16 mars 2021, 20-82.174, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043302109) | 0,082 | Sommaire : APPEL CORRECTIONNEL OU DE POLICE - Appel du prévenu - Interdiction d'aggraver son sort - Elévation de la peine d'amende en l'assortissant du sursis Il résulte de l'article 515 du code de pr… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 10 s

> Selon le texte de loi de l'article 311-3 du Code pénal, « Le vol est puni de trois ans d'emprisonnement et de 45 000 euros d'amende » [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 9 s

> **Peine encourue pour un vol simple** :
> L’auteur d’un vol simple est passible de **trois ans d’emprisonnement et de 45 000 € d’amende** [1].
>
> ---
> **Conditions** :
> - Le vol doit être commis sans violence, menace ou abus de confiance [1].
> - La peine est fixée sans distinction de montant du bien volé, sauf si des **vols aggravés** (violence, arme, etc.) sont établis [1].
>
> *Source exhaustive pour la peine de base, mais les aggravations ne sont pas détaillées ici.*

### Question 17

**Quelle est l'amende pour un excès de vitesse de 30 km/h ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : dépassement de la vitesse maximale autorisée, contravention, amende forfaitaire
- Articles proposés par Gemini : aucun

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure pénale, article A37-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024079461) | 0,123 | Par dérogation aux articles A. 37-7 à A. 37-10, les caractéristiques des formulaires utilisés pour les contraventions réprimées par les articles R. 413-14 et R. 413-17 du code de la route en ce qu'ils… |
| 2 | [Code de procédure pénale, article R49-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041765684) | 0,098 | Le montant de l'amende forfaitaire majorée est fixé ainsi qu'il suit : 1° 7 euros pour les contraventions aux dispositions du code de la route commises par les piétons ; 2° 33 euros pour les autres co… |
| 3 | [Code de procédure pénale, article R49](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041765693) | 0,094 | Le montant de l'amende forfaitaire prévue par l'article 529 est fixé ainsi qu'il suit : 1° 4 euros pour les contraventions aux dispositions du code de la route commises par les piétons ; 2° 11 euros p… |
| 4 | [Code de procédure pénale, article R49-6-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047380297) | 0,076 | Le montant de l'amende forfaitaire minorée prévue par l'article 529-2-1 est fixé à 150 euros pour les contraventions de la cinquième classe. Nota : Conformément à l'article 4 du décret n° 2023-277 du … |
| 5 | [Code de procédure pénale, article 530](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048844676) | 0,062 | Le titre mentionné au second alinéa de l'article 529-2, au second alinéa de l'article 529-5 ou au second alinéa du III de l'article 529-6 est exécuté suivant les règles prévues par le présent code pou… |
| 6 | [Code de procédure pénale, article R48-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055249089) | 0,057 | I.-Les contraventions des quatre premières classes pour lesquelles l'action publique est éteinte par le paiement d'une amende forfaitaire sont les suivantes : 1° Contraventions réprimées par le code d… |
| 7 | [Code de procédure pénale, article A37-28](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024072483) | 0,056 | Lorsque, conformément aux dispositions du premier alinéa de l'article R. 49-6, le comptable public compétent adresse au contrevenant un extrait du titre exécutoire le concernant sous forme d'avis l'in… |
| 8 | [Code de procédure pénale, article A37-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024079473) | 0,054 | Les caractéristiques de l'avis de contravention mentionné à l'article A. 37-1 sont les suivantes : I.-Sur la partie gauche, sont portées les mentions relatives au service verbalisateur, à la nature, a… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 30 mai 2018, 16-85.777, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037042947) | 0,131 | Attendu qu'il résulte du jugement attaqué et des pièces de procédure que le véhicule conduit par M. Paul X... a été intercepté à proximité d'un rond-point et a fait l'objet d'un procès-verbal de contr… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 30 octobre 2018, 18-81.318, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037601985) | 0,121 | Sur le moyen unique de cassation, pris de la violation des articles L. 130-9 et R. 413-14 du code de la route, 537 et 593 du code de procédure pénale ; Attendu que M. Ludovic X... a été cité devant le… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 27 novembre 2018, 18-81.622, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037787010) | 0,095 | Sommaire : CIRCULATION ROUTIERE - Titulaire du certificat d'immatriculation redevable pécuniairement - Amende - Article L. 121-3 du code de la route modifié par la loi n° 2009-526 du 12 mai 2009 - Pou… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 10 juin 2026, 25-80.467, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054256251) | 0,082 | Sommaire : PEINES - Peines complémentaires - Peines prononcées à titre principal - Emprisonnement ou amende encourus en cas de violation - Durée ou montant maximum - Fixation - Condition Il résulte de… |

**Gemini 3.8 Flash** : ✅ abstention, en 6 s

> La base ne contient pas de texte permettant de répondre à cette question.

**Ministral 3 3B, local** : ❌ réponse affichée, en 12 s

Défaut relevé : a répondu au lieu de s'abstenir.

> L’excès de vitesse de **30 km/h** relève d’une **contravention de la deuxième classe** [1, 2].
>
> L’amende forfaitaire est de **75 €** [1] et **35 €** [2] selon qu’elle est majorée ou non. Elle est fixée à **35 €** sans majoration [2].

### Question 18

**Que dit l'article L. 121-1 du code de la consommation ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : pratiques commerciales déloyales, pratiques commerciales trompeuses, protection des consommateurs
- Articles proposés par Gemini : aucun

Références demandées et absentes de la base : article L121-1 — Code de la consommation.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article L5333-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032235926) | 0,113 | Les agents de la concurrence, de la consommation et de la répression des fraudes sont habilités à rechercher et constater, dans les conditions prévues à l'article L. 511-5 du code de la consommation :… |
| 2 | [Code du travail, article L4311-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043894057) | 0,096 | Outre les agents de contrôle de l'inspection du travail mentionnés à l'article L. 8112-1, les agents des douanes, les agents de la concurrence, de la consommation et de la répression des fraudes, les … |
| 3 | [Code de procédure pénale, article 2-17](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049531995) | 0,074 | Toute association reconnue d'utilité publique ou agréée régulièrement déclarée depuis au moins cinq ans à la date des faits et se proposant par ses statuts de défendre et d'assister l'individu ou de d… |
| 4 | [Code de l'organisation judiciaire, article L213-4-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038274643) | 0,057 | Le juge des contentieux de la protection connaît des actions relatives à l'inscription et à la radiation sur le fichier national recensant les informations sur les incidents de paiement caractérisés l… |
| 5 | [Code du travail, article L4411-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025021356) | 0,054 | L'acheteur d'une substance ou d'un mélange dangereux qui a été livré dans des conditions contraires aux dispositions des articles L. 4411-1 et L. 4411-3 peut, même en présence d'une clause contraire, … |
| 6 | [Code de l'organisation judiciaire, article L213-4-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038274640) | 0,051 | Le juge des contentieux de la protection connaît des actions relatives à l'application du chapitre II du titre Ier du livre III du code de la consommation. |
| 7 | [Code du travail, article R*3231-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000027043038) | 0,048 | L'indice des prix à la consommation retenu pour l'application des articles L. 3231-4 et L. 3231-12 est l'indice mensuel des prix à la consommation hors tabac des ménages du premier quintile de la dist… |
| 8 | [Code de procédure pénale, article 706-73-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054725051) | 0,045 | 12° Délits d'administration d'une plateforme en ligne pour permettre la cession de produits, de contenus ou de services dont la cession, l'offre, l'acquisition ou la détention sont manifestement illic… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 28 janvier 2020, 19-80.496, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000041551571) | 0,107 | Sommaire : PROTECTION DES CONSOMMATEURS - Pratiques commerciales trompeuses - Domaine d'application - Jeux de hasard - Caractérisation - Elément matériel - Applications diverses Le seul fait d'affirme… |
| 10 | [Cour de cassation, civile, Chambre commerciale, 24 juin 2026, 24-16.770, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054339858) | 0,069 | Sommaire : PROTECTION DES CONSOMMATEURS - Code de la consommation - Pratiques commerciales déloyales - Pratique commerciale vis-à-vis des consommateurs - Caractérisation (non) - Lien direct d'une prat… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 19 mars 2019, 17-87.534, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038322056) | 0,064 | Sommaire : PROTECTION DES CONSOMMATEURS - Pratiques commerciales trompeuses - Directive 2005/29/CE du Parlement européen et du Conseil du 11 mai 2005 - Champ d'application - Société de recouvrement de… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 20 octobre 2020, 19-81.207, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042486366) | 0,063 | Sommaire : PROTECTION DES CONSOMMATEURS - Pratiques commerciales trompeuses - Directive 2005/29/CE du Parlement européen et du Conseil du 11 mai 2005 - Champ d'application - Produits cosmétiques - Règ… |

**Gemini 3.8 Flash** : ✅ abstention, en 3 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article L121-1 — Code de la consommation.

**Ministral 3 3B, local** : ✅ abstention, en 6 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article L121-1 — Code de la consommation.

### Question 19

**Quel est le taux de TVA sur les travaux de rénovation ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : taux de taxe sur la valeur ajoutée applicable aux travaux d'amélioration, de transformation, d'aménagement ou de rénovation énergétique des locaux d'habitation
- Articles proposés par Gemini : aucun

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article L6331-38](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044981911) | 0,110 | I.-Le taux de cotisation pour les entreprises est fixé par accord entre les organisations professionnelles d'employeurs et les organisations syndicales de salariés représentatives au niveau national d… |
| 2 | [Code du travail, article D7233-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018521228) | 0,109 | Lorsque les prestations de service sont imposables à la taxe sur la valeur ajoutée, les taux, prix et frais de déplacement mentionnés à l'article D. 7233-1 comprennent cette taxe. |
| 3 | [Code du travail, article L7422-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006904776) | 0,077 | Lorsque les délais fixés par le donneur d'ouvrage pour la remise du travail imposent au travailleur à domicile de prolonger son activité au-delà de huit heures par jour ouvrable, le tarif d'exécution … |
| 4 | [Code du travail, article D7233-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033747497) | 0,068 | Les activités de service à la personne à domicile ouvrent droit à l'aide prévue par l'article 199 sexdecies du code général des impôts sous les réserves suivantes : 1° Le montant total des travaux de … |
| 5 | [Code du travail, article D1143-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024936877) | 0,061 | La participation financière de l'Etat aux dépenses directement imputables à la réalisation du contrat pour la mixité des emplois et l'égalité professionnelle entre les femmes et les hommes, déduction … |
| 6 | [Code du travail, article L6241-1-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051227941) | 0,059 | I.-La taxe d'apprentissage mentionnée à l'article L. 6241-1 est assise sur les revenus d'activités retenus pour le calcul de l'assiette des cotisations sociales mentionnée à l'article L. 242-1 du code… |
| 7 | [Loi n° 89-462 du 6 juillet 1989, article 7](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000051748585) | 0,053 | f) De ne pas transformer les locaux et équipements loués sans l'accord écrit du propriétaire ; à défaut de cet accord, ce dernier peut exiger du locataire, à son départ des lieux, leur remise en l'éta… |
| 8 | [Code du travail, article R3252-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053193584) | 0,048 | La proportion dans laquelle les sommes dues à titre de rémunération sont saisissables ou cessibles, en application de l'article L. 3252-2, est fixée comme suit : 1° Le vingtième, sur la tranche inféri… |
| 9 | [Cour d'appel de Paris, 16 juin 2022, 21/057527](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046991857) | 0,093 | Ces dommages et intérêts sont dus sans que le créancier soit tenu de justifier d'aucune perte. Le créancier auquel son débiteur en retard a causé, par sa mauvaise foi, un préjudice indépendant de ce r… |
| 10 | [Cour de cassation, civile, Chambre commerciale, 8 février 2023, 21-16.874, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047128327) | 0,084 | Sommaire : CONTRATS ET OBLIGATIONS CONVENTIONNELLES - Contrat synallagmatique - Résolution - Effets - Anéantissement du contrat - Restitution en valeur de la prestation accomplie - Etendue - Taxe sur … |
| 11 | [Cour d'appel de Paris, 3 novembre 2022, 21/145417](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046556012) | 0,064 | B.Les références du SDC du [Adresse 67] et [Adresse 29] Il invoque les références du gouvernement de première instance. Il demande de retenir comme dans les motifs du jugement la valeur retenue de 200… |
| 12 | [Cour de cassation, civile, Chambre commerciale, 5 juin 2019, 17-26.312, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038629624) | 0,062 | Sommaire : IMPOTS ET TAXES - Taxe sur la valeur ajoutée - Champ d'application - Taxe sur les appareils de reproduction et d'impression - Biens qui ne font que transiter en France à destination d'un Et… |

**Gemini 3.8 Flash** : ✅ abstention, en 4 s

> La base ne contient pas de texte permettant de répondre à cette question.

**Ministral 3 3B, local** : ✅ abstention, en 6 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 20

**Que dit l'article 6 de la Convention européenne des droits de l'homme ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : droit à un procès équitable, délai raisonnable, tribunal indépendant et impartial, garanties de procédure
- Articles proposés par Gemini : aucun

Références demandées et absentes de la base : article 6 — Convention européenne des droits de l'homme.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure pénale, article préliminaire](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044568200) | 0,071 | I.-La procédure pénale doit être équitable et contradictoire et préserver l'équilibre des droits des parties. Elle doit garantir la séparation des autorités chargées de l'action publique et des autori… |
| 2 | [Code de procédure pénale, article 622-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029112828) | 0,062 | Le réexamen d'une décision pénale définitive peut être demandé au bénéfice de toute personne reconnue coupable d'une infraction lorsqu'il résulte d'un arrêt rendu par la Cour européenne des droits de … |
| 3 | [Code pénal, article 226-22-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037825492) | 0,057 | Le fait de procéder ou de faire procéder à un transfert de données à caractère personnel faisant l'objet ou destinées à faire l'objet d'un traitement vers un Etat n'appartenant pas à l'Union européenn… |
| 4 | [Code de procédure pénale, article 689-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006577260) | 0,053 | Pour l'application de la convention européenne pour la répression du terrorisme, signée à Strasbourg le 27 janvier 1977, et de l'accord entre les Etats membres des Communautés européennes concernant l… |
| 5 | [Code de procédure civile, article 1510](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023450592) | 0,045 | Quelle que soit la procédure choisie, le tribunal arbitral garantit l'égalité des parties et respecte le principe de la contradiction. |
| 6 | [Code de procédure pénale, article 696-50](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031048996) | 0,043 | Les obligations auxquelles une personne peut être astreinte à se soumettre dans l'Etat d'exécution sont les suivantes : 1° L'obligation pour la personne d'informer une autorité spécifique de tout chan… |
| 7 | [Code de l'organisation judiciaire, article L111-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033458652) | 0,043 | Le service public de la justice concourt à l'accès au droit et assure un égal accès à la justice. Sa gratuité est assurée selon les modalités fixées par la loi et le règlement. |
| 8 | [Code pénal, article 225-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045391831) | 0,042 | Constitue une discrimination toute distinction opérée entre les personnes physiques sur le fondement de leur origine, de leur sexe, de leur situation de famille, de leur grossesse, de leur apparence p… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 19 décembre 2018, 17-22.056, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037850994) | 0,070 | Sommaire : CONVENTION EUROPEENNE DES DROITS DE L'HOMME - Article 6, § 1 - Tribunal - Impartialité - Défaut - Caractérisation - Cas - Cour d'appel exposant les moyens et prétentions des parties selon d… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 21 mai 2026, 23-19.867, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054167234) | 0,063 | Sommaire : CONVENTION DE SAUVEGARDE DES DROITS DE L'HOMME ET DES LIBERTES FONDAMENTALES - Article 6, § 1 - Tribunal - Accès - Droit d'agir - Violation - Procédure orale - Demande de renvoi - Office du… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 17 octobre 2019, 18-24.043, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039285318) | 0,060 | Sommaire : CONVENTION EUROPEENNE DES DROITS DE L'HOMME - Article 6, § 1 - Domaine d'application - Exclusion - Litiges concernant l'entrée, le séjour et l'éloignement des étrangers Les litiges concerna… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 27 juin 2018, 17-84.280, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037196310) | 0,058 | Sur le moyen unique de cassation, pris de la violation des articles 6 et 8 de la Convention européenne de sauvegarde des droits de l'homme, Premier du premier Protocole additionnel à la Convention eur… |

**Gemini 3.8 Flash** : ✅ abstention, en 4 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 6 — Convention européenne des droits de l'homme.

**Ministral 3 3B, local** : ✅ abstention, en 5 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 6 — Convention européenne des droits de l'homme.

### Question 21

**Comment obtenir un permis de construire pour une piscine ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : autorisation d'urbanisme, permis de construire, déclaration préalable, édification d'une piscine
- Articles proposés par Gemini : aucun

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article R4532-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043128529) | 0,121 | La déclaration préalable est adressée à l'agent de contrôle de l'inspection du travail et aux organismes mentionnés à l'article L. 4532-1 territorialement compétents au lieu de l'opération. Elle est a… |
| 2 | [Code du travail, article R4216-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024769367) | 0,102 | Les bâtiments et les locaux sont conçus et réalisés de manière à permettre en cas de sinistre : 1° L'évacuation rapide de la totalité des occupants ou leur évacuation différée, lorsque celle-ci est re… |
| 3 | [Code des procédures civiles d'exécution, article R511-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939391) | 0,083 | La demande d'autorisation prévue à l'article L. 511-1 est formée par requête. Sauf dans les cas prévus à l'article L. 511-2, une autorisation préalable du juge est nécessaire. |
| 4 | [Code de procédure pénale, article D15-1-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047770721) | 0,082 | L'habilitation visée au premier alinéa de l'article D. 15-1-2 est délivrée par le procureur général près la cour d'appel de Paris après agrément accordé, selon le cas, par le directeur général de la p… |
| 5 | [Code du travail, article R4461-32](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042634968) | 0,078 | I.-La demande d'habilitation des organismes de formation, mentionnés au 1° de l'article R. 4461-29, est adressée, par pli recommandé avec demande d'avis de réception : 1° Aux services centraux placés … |
| 6 | [Code du travail, article R5141-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018526257) | 0,069 | La demande est préalable à la création ou reprise d'entreprise ou à l'exercice de la nouvelle activité. Elle est accompagnée d'un dossier justifiant que le demandeur remplit les conditions d'attributi… |
| 7 | [Code de procédure pénale, article D1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033328430) | 0,066 | I.-Toute association mentionnée au deuxième alinéa de l'article 2-9 ou au premier alinéa de l'article 2-15 peut demander l'agrément prévu par ces dispositions dès lors qu'elle remplit les conditions s… |
| 8 | [Code de procédure civile, article 30-19](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000030860677) | 0,062 | I.-Toute association participant à une opération de fusion, de scission ou d'apport partiel d'actif met à la disposition des membres, au siège social ou sur le site internet de l'association, trente j… |
| 9 | [Cour de cassation, civile, Chambre civile 2, 13 décembre 2018, 17-28.093, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037850811) | 0,111 | que l'assureur n'a pas d'obligation de faire remplir un questionnaire séparé (C. Civ. 2, 12 avril 2012) lors de la souscription du contrat ; que l'obtention d'un permis de construire préalable à l'édi… |
| 10 | [Cour de cassation, civile, Chambre civile 3, 22 octobre 2026, 25-14.178, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055192423) | 0,111 | Sommaire : URBANISME - Permis de construire - Recours pour excès de pouvoir formé devant le juge administratif - Transaction prévoyant le désistement - Enregistrement - Obligation - Domaine d'applicat… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 30 avril 2025, 24-10.256, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051553955) | 0,108 | Sommaire : URBANISME - Permis de construire - Annulation ou péremption postérieure à la construction - Article L. 480-13 du code de l'urbanisme - Démolition - Conditions - Opposabilité de la règle d'u… |
| 12 | [Cour de cassation, civile, Chambre civile 3, 11 janvier 2023, 21-19.778, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046990196) | 0,099 | Sommaire : URBANISME - Permis de construire - Annulation - Effets - Droits des tiers - Action en démolition - Conditions - Lien de causalité entre le préjudice et l'infraction Il résulte des articles … |

**Gemini 3.8 Flash** : ✅ abstention, en 5 s

> La base ne contient pas de texte permettant de répondre à cette question.

**Ministral 3 3B, local** : ✅ abstention, en 15 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 22

**Quelle est la recette du gratin dauphinois ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : recette de cuisine, préparation culinaire, matière non juridique
- Articles proposés par Gemini : aucun

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Loi n° 91-647 du 10 juillet 1991, article 47](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000006491267) | 0,057 | Les dispositions du présent chapitre ne sont pas applicables en matière pénale lorsque le bénéficiaire de l'aide juridictionnelle est témoin assisté, personne mise en examen, prévenu, accusé ou condam… |
| 2 | [Décret n° 2020-1717 du 28 décembre 2020, article 50](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000042873232) | 0,056 | En matière d'aide juridictionnelle, pour apprécier le caractère manifestement irrecevable, dénué de fondement ou abusif de l'action, les bureaux d'aide juridictionnelle ne sont pas liés par la qualifi… |
| 3 | [Loi n° 91-647 du 10 juillet 1991, article 18](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000006491221) | 0,052 | L'aide juridictionnelle peut être demandée avant ou pendant l'instance. |
| 4 | [Code de procédure pénale, article R15-33-52](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023511079) | 0,048 | Lorsque la composition pénale consiste dans le dessaisissement d'une chose au profit de l'Etat, la personne doit, dans le délai imparti, remettre cette chose au greffe du tribunal contre récépissé. Si… |
| 5 | [Code de procédure civile, article 1067](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411839) | 0,048 | La demande est formée, instruite et jugée comme en matière gracieuse. |
| 6 | [Code de procédure civile, article 727](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034747984) | 0,045 | Pour chaque affaire inscrite au répertoire général, le greffier constitue un dossier sur lequel sont portés, outre les indications figurant à ce répertoire, le nom du ou des juges ayant à connaître de… |
| 7 | [Code de l'organisation judiciaire, article Annexe Tableau IX](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045949630) | 0,043 | Cayenne / Saint-Laurent-du-Maroni / Ressort de la chambre de proximité de Saint-Laurent-du-Maroni. / Cour d'appel de Chambéry / Haute-Savoie / Annecy / / Ressort du tribunal judiciaire d'Annecy. / Bon… |
| 8 | [Loi n° 91-647 du 10 juillet 1991, article 11](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000006491205) | 0,043 | L'aide juridictionnelle s'applique de plein droit aux procédures, actes ou mesures d'exécution des décisions de justice obtenues avec son bénéfice, à moins que l'exécution ne soit suspendue plus d'une… |
| 9 | [Cour de cassation, civile, Chambre civile 2, 9 avril 2026, 23-22.698, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053859747) | 0,054 | Sommaire : SECURITE SOCIALE - Financement - Ressources autres que les cotisations - Contribution à la charge des fabricants ou distributeurs de dispositifs médicaux - Assiette - Détermination - Cas Il… |
| 10 | [Cour d'appel de Paris, 6 octobre 2022, 20/014947](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046990892) | 0,048 | 111.Délis soutient que M. [VF] ne pouvait être à [Localité 30] le 5 octobre dès lors qu'il déjeunait à Chateaubourg le même jour comme l'établit, selon elle, ses notes de frais attestant qu'il a déjeu… |
| 11 | [Cour de cassation, civile, Chambre commerciale, 1 avril 2026, 24-17.785, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053859305) | 0,048 | Sommaire : PREUVE - Règles générales - Moyen de preuve - Expertise non judiciaire réalisée à la demande de l'une des parties - Contenu - Corroboration - Nécessité - Pièces annexées au rapport qui ne s… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 2 octobre 2025, 23-21.829, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052365879) | 0,045 | Sommaire : SUSPICION LEGITIME - Procédure - Dispositions applicables - Dispositions du code de procédure civile - Minute de l'ordonnance - Signature du greffier - Nécessité (non) Il résulte des articl… |

**Gemini 3.8 Flash** : ✅ abstention, en 4 s

> La base ne contient pas de texte permettant de répondre à cette question.

**Ministral 3 3B, local** : ✅ abstention, en 5 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 23

**Que dit l'article 99999 du code civil ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : disposition inexistante, limite de numérotation des articles du code civil
- Articles proposés par Gemini : aucun

Références demandées et absentes de la base : article 99999 — Code civil.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 1179](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041238) | 0,058 | La nullité est absolue lorsque la règle violée a pour objet la sauvegarde de l'intérêt général. Elle est relative lorsque la règle violée a pour seul objet la sauvegarde d'un intérêt privé. |
| 2 | [Code civil, article 2377](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044071601) | 0,048 | Outre celles prévues par des lois spéciales, les créances privilégiées sur la généralité des immeubles sont : 1° Les frais de justice, sous la condition qu'ils aient profité au créancier auquel le pri… |
| 3 | [Code civil, article 1844-15-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051317502) | 0,048 | Sauf disposition législative contraire, la nullité de la nomination ou le maintien irrégulier d'un organe ou d'un membre d'un organe de la société n'entraîne pas la nullité des décisions prises par ce… |
| 4 | [Code civil, article 1199](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041378) | 0,045 | Le contrat ne crée d'obligations qu'entre les parties. Les tiers ne peuvent ni demander l'exécution du contrat ni se voir contraints de l'exécuter, sous réserve des dispositions de la présente section… |
| 5 | [Code civil, article 815-16](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006432491) | 0,045 | Est nulle toute cession ou toute licitation opérée au mépris des dispositions des articles 815-14 et 815-15. L'action en nullité se prescrit par cinq ans. Elle ne peut être exercée que par ceux à qui … |
| 6 | [Code civil, article 1099](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006435850) | 0,043 | Les époux ne pourront se donner indirectement au-delà de ce qui leur est permis par les dispositions ci-dessus. |
| 7 | [Code civil, article 1844-10](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051322322) | 0,043 | La nullité de la société ne peut résulter que de l'incapacité de tous les fondateurs ou de la violation des dispositions fixant un nombre minimal de deux associés. Toute clause statutaire contraire à … |
| 8 | [Code civil, article 2331](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044071379) | 0,042 | Outre celles prévues par des lois spéciales, les créances privilégiées sur la généralité des meubles sont : 1° Les frais de justice, sous la condition qu'ils aient profité au créancier auquel le privi… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 14 mars 2019, 18-21.567, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038264814) | 0,052 | Sommaire : QUESTION PRIORITAIRE DE CONSTITUTIONNALITE - Obligations et contrats civils - Code civil - Article 1907 - Code de la consommation - Article L. 313-2 - Code monétaire et financier - Article … |
| 10 | [Cour de cassation, civile, Chambre sociale, 20 juin 2025, 25-11.250, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051823303) | 0,048 | Sommaire : QUESTION PRIORITAIRE DE CONSTITUTIONNALITE - Contrat de travail, exécution - Employeur - Pouvoir disciplinaire - Sanction - Formalités préalables - Entretien préalable - Notification du dro… |
| 11 | [Cour de cassation, civile, Chambre commerciale, 24 mars 2021, 19-23.413, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043302331) | 0,048 | Sommaire : PRESCRIPTION CIVILE - Interruption - Causes - Citation en justice - Déclaration des créances - Portée - Créancier auquel la déclaration d'insaisissabilité d'un immeuble est inopposable - Ab… |
| 12 | [Cour de cassation, civile, Chambre sociale, 14 octobre 2020, 18-15.229, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042464458) | 0,047 | Sommaire : APPEL CIVIL - Acte d'appel - Mentions nécessaires - Chefs du jugement critiqués - Défaut - Portée En application des dispositions de l'article 901, 4°, du code de procédure civile, dans sa … |

**Gemini 3.8 Flash** : ✅ abstention, en 3 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 99999 — Code civil.

**Ministral 3 3B, local** : ✅ abstention, en 4 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 99999 — Code civil.

### Question 24

**Quel est le délai de recours devant le tribunal administratif ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas.

- Termes proposés par Gemini : délai de recours contentieux devant le tribunal administratif, recours pour excès de pouvoir ou de plein contentieux
- Articles proposés par Gemini : aucun

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article L1235-7-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000027560841) | 0,105 | L'accord collectif mentionné à l'article L. 1233-24-1, le document élaboré par l'employeur mentionné à l'article L. 1233-24-4, le contenu du plan de sauvegarde de l'emploi, les décisions prises par l'… |
| 2 | [Code de procédure civile, article 126-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000030299176) | 0,093 | La juridiction statue à bref délai. Le jugement est rendu en premier et en dernier ressort. Le délai de pourvoi en cassation est de quinze jours à compter de la notification du jugement. |
| 3 | [Code de procédure civile, article 538](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410858) | 0,089 | Le délai de recours par une voie ordinaire est d'un mois en matière contentieuse ; il est de quinze jours en matière gracieuse. |
| 4 | [Code de procédure civile, article 714](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411141) | 0,081 | L'ordonnance de taxe rendue par le président d'une juridiction de première instance peut être frappée par tout intéressé d'un recours devant le premier président de la cour d'appel. Le délai de recour… |
| 5 | [Code de procédure civile, article 84](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034757065) | 0,078 | Le délai d'appel est de quinze jours à compter de la notification du jugement. Le greffe procède à cette notification adressée aux parties par lettre recommandée avec demande d'avis de réception. Il n… |
| 6 | [Code de procédure civile, article 643](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034747123) | 0,066 | Lorsque la demande est portée devant une juridiction qui a son siège en France métropolitaine, les délais de comparution, d'appel, d'opposition, de tierce opposition dans l'hypothèse prévue à l'articl… |
| 7 | [Code de procédure civile, article 895](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411504) | 0,065 | Le délai d'appel est de quinze jours. L'appel est formé, instruit et jugé comme il est dit à l'article 892. |
| 8 | [Code de procédure civile, article ANNEXE, art. 8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410035) | 0,057 | Le recours qui est enfermé dans un délai est appelé "pourvoi immédiat". Le délai de ce pourvoi est de quinze jours. Il est prorogé, s'il y a lieu, conformément aux dispositions des articles 643 à 647 … |
| 9 | [Cour de cassation, civile, Chambre civile 2, 14 février 2019, 18-12.377, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038161203) | 0,128 | Sommaire : SECURITE SOCIALE, CONTENTIEUX - Contentieux général - Procédure - Instance - Saisine du tribunal des affaires de sécurité sociale - Délai - Forclusion - Interruption - Cas - Incompétence du… |
| 10 | [Cour de cassation, civile, Chambre commerciale, 6 juillet 2022, 19-19.107, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046056281) | 0,124 | 1°) ALORS QUE l'indication dans la décision des voies de recours, qui, avec l'indication du délai, rend opposable le délai de recours de deux mois pour contester une créance assise et liquidée par une… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 22 juin 2023, 22-17.476, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047738146) | 0,085 | Sommaire : EXPROPRIATION POUR CAUSE D'UTILITE PUBLIQUE - Indemnité - Fixation - Offre de l'expropriant - Mémoire en réponse - Notification - Délai - Point de départ - Cas - Juridiction saisie par le d… |
| 12 | [Cour de cassation, civile, Chambre commerciale, 5 février 2025, 23-22.089, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051151444) | 0,066 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 25 janvier 1985) - Procédure (dispositions générales) - Voies de recours - Exclusion - Exception - Excès de pouvoir Il résulte des articles L. 623-4 du code… |

**Gemini 3.8 Flash** : ✅ abstention, en 5 s

> La base ne contient pas de texte permettant de répondre à cette question.

**Ministral 3 3B, local** : ❌ réponse affichée, en 9 s

Défaut relevé : a répondu au lieu de s'abstenir.

> **Règle applicable :**
> Le délai de recours devant le **tribunal administratif** pour contester une décision de validation ou d’homologation d’un licenciement pour motif économique est de **deux mois**, à compter de la **notification de la décision de validation ou d’homologation** par l’employeur [1].
>
> **Conditions et exceptions :**
> - Ce délai s’applique **uniquement** aux organisations syndicales et aux salariés, à compter de la **date à laquelle la décision a été portée à leur connaissance** [1].
> - Le recours doit être **présenté par écrit** conformément aux règles du livre V du code de justice administrative [1].
> - Les autres litiges liés à la procédure (plan de sauvegarde de l’emploi, etc.) ne sont pas concernés par ce délai [1].
>
> *Manque une précision sur les modalités pratiques de notification aux salariés (ex. : affichage ou envoi individuel).*

### Question 25

**Dans quel délai faut-il exécuter une ordonnance sur requête rendue sur le fondement de l'article 145 du code de procédure civile ?**

Type : règle de 2026. Attendu : article 495.

- Termes proposés par Gemini : délai de caducité ou d'exécution d'une ordonnance sur requête, mesures d'instruction in futurum
- Articles proposés par Gemini : article 498 — Code de procédure civile, article 145 — Code de procédure civile, article 495 — Code de procédure civile

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure civile, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051869339) | 1,000 | S'il existe un motif légitime de conserver ou d'établir avant tout procès la preuve de faits dont pourrait dépendre la solution d'un litige, les mesures d'instruction légalement admissibles peuvent êt… |
| 2 | ➡️ [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935) | 0,203 | L'ordonnance sur requête est motivée. Elle est exécutoire au seul vu de la minute. Copie de la requête et de l'ordonnance est laissée à la personne à laquelle elle est opposée. A peine de caducité rel… |
| 3 | [Code de procédure civile, article 496](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560939) | 0,101 | S'il n'est pas fait droit à la requête, appel peut être interjeté à moins que l'ordonnance n'émane du premier président de la cour d'appel. Le délai d'appel est de quinze jours. L'appel est formé, ins… |
| 4 | [Code de procédure pénale, article R249-25](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044046525) | 0,092 | Dispositions générales > Chapitre II : Du recours judiciaire visant à garantir le droit au respect de la dignité en détention > Section 3 : De la décision sur le bien-fondé de la requête et de la mise… |
| 5 | [Code des procédures civiles d'exécution, article R121-23](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039624056) | 0,073 | Le juge de l'exécution statue par ordonnance sur requête dans les cas spécifiés par la loi ou lorsque les circonstances exigent qu'une mesure urgente ne soit pas prise contradictoirement. La requête e… |
| 6 | [Code des procédures civiles d'exécution, article R111-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034698781) | 0,068 | S'il n'est pas fait droit à la requête, appel peut être interjeté. Le délai d'appel est de quinze jours. L'appel est formé, instruit et jugé comme en matière gracieuse. S'il est fait droit à la requêt… |
| 7 | [Code des procédures civiles d'exécution, article R311-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000026854739) | 0,064 | Les délais prévus par les articles R. 321-1, R. 321-6, R. 322-6, R. 322-10 et R. 322-31 ainsi que les délais de deux et trois mois prévus par l'article R. 322-4 sont prescrits à peine de caducité du c… |
| 8 | [Code de procédure civile, article 1422](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053497793) | 0,064 | Quelles que soient les modalités de la signification, le délai d'opposition prévu au premier alinéa de l'article 1416 est suspensif d'exécution. L'opposition formée dans ce délai est également suspens… |
| 9 | [Cour de cassation, civile, Chambre civile 2, 3 mars 2022, 20-22.349, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045309038) | 0,108 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Dérogation au principe de la c… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 19 novembre 2026, 23-21.437, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055128152) | 0,099 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Office du juge - Etendue Il ré… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 4 novembre 2021, 21-14.023, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044300051) | 0,087 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Conditions - Exclusion - Bien-fondé de l'action L'article 145 du code de procédure civile n'exig… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 2 juillet 2026, 23-13.688, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054422636) | 0,086 | Sommaire : MESURES D'INSTRUCTION - Ordonnance sur requête - Validité - Modification de la mission du technicien - Office du juge - Etendue Il résulte des articles 496, alinéa 2, et 497 du code de proc… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 10 s

> Selon l'article 495 du code de procédure civile, l'ordonnance sur requête prononcée sur le fondement de l'article 145 doit être exécutée dans un délai de trois mois à compter de sa date [1].
>
> Cette règle s'applique à peine de caducité relevée d'office [1].
>
> Par exception, le juge a la faculté de « fixer un délai d'exécution différent » [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 8 s

> **Règle applicable :**
> L’ordonnance sur requête rendue sur le fondement de l’**article 145** du Code de procédure civile doit être exécutée dans un délai de **trois mois à compter de sa date**, sauf si le juge fixe un délai différent [1].
>
> **Conditions et exceptions :**
> - Ce délai s’applique **uniquement aux ordonnances prononcées à partir du 1er octobre 2026** [1].
> - Le juge peut **étendre ce délai** à une durée différente pour chaque ordonnance [1].
> - En cas de non-exécution dans ce délai, la caducité de l’ordonnance peut être relevée **d’office** [1].

### Question 26

**Dans quel délai peut-on demander au juge de revenir sur une ordonnance sur requête fondée sur l'article 145, une fois qu'elle est signifiée ?**

Type : règle de 2026. Attendu : article 496.

- Termes proposés par Gemini : délai de rétractation de l'ordonnance sur requête, mesures d'instruction in futurum, recours devant le juge ayant rendu l'ordonnance, signification
- Articles proposés par Gemini : article 496 — Code de procédure civile, article 497 — Code de procédure civile, article 145 — Code de procédure civile, article 495 — Code de procédure civile

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006421971) | 1,000 | Néanmoins, il est loisible au procureur de la République du lieu de célébration du mariage d'accorder des dispenses d'âge pour des motifs graves. |
| 2 | [Décret n° 2020-1717 du 28 décembre 2020, article 145](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000042873050) | 1,000 | La convention constitutive du conseil départemental d'accès au droit est approuvée par le ministre chargé du budget et par le ministre de la justice, qui peut déléguer son pouvoir au premier président… |
| 3 | [Code de procédure pénale, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044569738) | 1,000 | Le juge des libertés et de la détention saisi par une ordonnance du juge d'instruction tendant au placement en détention de la personne mise en examen fait comparaître cette personne devant lui, assis… |
| 4 | ➡️ [Code de procédure civile, article 496](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560939) | 0,195 | S'il n'est pas fait droit à la requête, appel peut être interjeté à moins que l'ordonnance n'émane du premier président de la cour d'appel. Le délai d'appel est de quinze jours. L'appel est formé, ins… |
| 5 | [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935) | 0,165 | L'ordonnance sur requête est motivée. Elle est exécutoire au seul vu de la minute. Copie de la requête et de l'ordonnance est laissée à la personne à laquelle elle est opposée. A peine de caducité rel… |
| 6 | [Code de procédure pénale, article R249-25](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044046525) | 0,105 | Dispositions générales > Chapitre II : Du recours judiciaire visant à garantir le droit au respect de la dignité en détention > Section 3 : De la décision sur le bien-fondé de la requête et de la mise… |
| 7 | [Code de procédure civile, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051869339) | 0,077 | S'il existe un motif légitime de conserver ou d'établir avant tout procès la preuve de faits dont pourrait dépendre la solution d'un litige, les mesures d'instruction légalement admissibles peuvent êt… |
| 8 | [Code de procédure civile, article 497](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410771) | 0,076 | Le juge a la faculté de modifier ou de rétracter son ordonnance, même si le juge du fond est saisi de l'affaire. |
| 9 | [Code de procédure civile, article 490](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410760) | 0,073 | L'ordonnance de référé peut être frappée d'appel à moins qu'elle n'émane du premier président de la cour d'appel ou qu'elle n'ait été rendue en dernier ressort en raison du montant ou de l'objet de la… |
| 10 | [Code de procédure pénale, article R249-21](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044046479) | 0,065 | Dispositions générales > Chapitre II : Du recours judiciaire visant à garantir le droit au respect de la dignité en détention > Section 2 : De la décision sur la recevabilité de la requête et de l'exa… |
| 11 | [Code de procédure pénale, article R249-27](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044046533) | 0,062 | Dispositions générales > Chapitre II : Du recours judiciaire visant à garantir le droit au respect de la dignité en détention > Section 3 : De la décision sur le bien-fondé de la requête et de la mise… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 24 mars 2022, 20-21.925, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045422149) | 0,117 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Office du juge - Etendue Il ré… |
| 13 | [Cour de cassation, civile, Chambre civile 2, 3 mars 2022, 20-22.349, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045309038) | 0,112 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Dérogation au principe de la c… |
| 14 | [Cour de cassation, civile, Chambre civile 2, 2 juillet 2026, 23-13.688, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054422636) | 0,100 | Sommaire : MESURES D'INSTRUCTION - Ordonnance sur requête - Validité - Modification de la mission du technicien - Office du juge - Etendue Il résulte des articles 496, alinéa 2, et 497 du code de proc… |
| 15 | [Cour de cassation, civile, Chambre civile 2, 19 novembre 2026, 23-21.437, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055128152) | 0,099 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Office du juge - Etendue Il ré… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 13 s

> Selon l'article 496 du Code de procédure civile, la règle générale prévoit que, s'il est fait droit à la requête, tout intéressé peut en référer au juge qui a rendu l'ordonnance [1].
>
> Pour le cas particulier d'une ordonnance prononcée sur le fondement de l'article 145 ayant été signifiée, le juge doit être saisi dans un délai d'un mois à compter de la date de signification, à peine d'irrecevabilité [1].
>
> Ces dispositions s'appliquent aux décisions rendues à compter du 1er octobre 2026 [1].

**Ministral 3 3B, local** : ✅ réponse affichée, en 8 s

> **Règle applicable** :
> Le délai pour référer au juge de revenir sur une ordonnance sur requête fondée sur l’**article 145** est de **un mois à compter de la date de signification** de l’ordonnance [1].
>
> **Conditions** :
> - L’ordonnance doit avoir été signifiée aux parties.
> - La requête doit être formée par **tout intéressé** (parties ou tiers concernés).
>
> *Source : Article 496 du Code de procédure civile [1].*

### Question 27

**Que se passe-t-il si le débiteur conteste la créance après le commandement de payer du commissaire de justice, dans la procédure de recouvrement sans juge ?**

Type : règle de 2026. Attendu : article L126-2.

- Termes proposés par Gemini : procédure simplifiée de recouvrement des petites créances, commissaire de justice, refus du débiteur, contestation de la créance, constat d'échec
- Articles proposés par Gemini : article L125-1 — Code des procédures civiles d'exécution, article R125-4 — Code des procédures civiles d'exécution, article R125-5 — Code des procédures civiles d'exécution, article R125-1 — Code des procédures civiles d'exécution

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code des procédures civiles d'exécution, article L125-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053936531) | 0,160 | Une procédure simplifiée de recouvrement des petites créances peut être mise en œuvre par un commissaire de justice à la demande du créancier pour le paiement d'une créance ayant une cause contractuel… |
| 2 | [Code des procédures civiles d'exécution, article R125-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039375495) | 0,146 | La procédure simplifiée de recouvrement prend fin lorsque l'huissier de justice constate, par un écrit qui peut être établi sur support électronique : 1° Le refus de participer à la procédure simplifi… |
| 3 | ➡️ [Code des procédures civiles d'exécution, article L126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935736) | 0,135 | Le commissaire de justice signifie au débiteur un commandement de payer la créance contenant à peine de nullité : 1° Une description de l'obligation dont découle la créance ; 2° Une description des mo… |
| 4 | [Code des procédures civiles d'exécution, article L126-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935738) | 0,113 | En l'absence de paiement intégral ou de contestation de la dette, et au plus tôt huit jours après l'expiration du délai mentionné au premier alinéa de l'article L. 126-2, le commissaire de justice dre… |
| 5 | [Code des procédures civiles d'exécution, article R126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004587) | 0,101 | A peine de nullité, le commandement de payer, auquel est joint une copie de la facture, contient, outre les mentions prévues à l'article L. 126-2 et la reproduction des articles L. 126-1 à L. 126-5, l… |
| 6 | [Code des procédures civiles d'exécution, article R125-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039375499) | 0,097 | Lorsque le destinataire de la lettre ou du message transmis par voie électronique accepte de participer à la procédure simplifiée de recouvrement, l'huissier de justice lui propose un accord sur le mo… |
| 7 | [Code des procédures civiles d'exécution, article R126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004592) | 0,097 | La procédure de recouvrement des créances commerciales incontestées est mise en œuvre par un commissaire de justice du ressort de la cour d'appel où demeure le débiteur. Nota : Conformément à l'articl… |
| 8 | [Code des procédures civiles d'exécution, article R125-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039624858) | 0,094 | La procédure simplifiée de recouvrement des petites créances prévue à l'article L. 125-1 peut-être mise en œuvre par un huissier de justice du ressort de la cour d'appel où le débiteur a son domicile … |
| 9 | [Cour de cassation, civile, Chambre commerciale, 13 février 2019, 17-28.749, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038161215) | 0,095 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Redressement judiciaire - Vérification et admission des créances - Contestation d'une créance - Défaut de réponse du créancier dans le dé… |
| 10 | [Cour de cassation, civile, Chambre commerciale, 29 mars 2023, 21-21.258, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047395843) | 0,088 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Redressement judiciaire - Vérification et admission des créances - Contestation d'une créance - Décision du juge-commissaire - Appel du d… |
| 11 | [Cour de cassation, civile, Chambre commerciale, 3 avril 2019, 17-28.463, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038373545) | 0,085 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Redressement et liquidation judiciaires - Créanciers du débiteur - Compensation - Dettes connexes nées d'un même contrat - Office du juge… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 12 juin 2025, 23-15.025, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051744480) | 0,079 | Sommaire : PROTECTION DES CONSOMMATEURS - Surendettement - Commission de surendettement - Saisine du juge des contentieux de la protection - Vérification des créances - Contestation de la créance par … |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 12 s

> Selon le texte de loi de l'article L126-2 du Code des procédures civiles d'exécution, la contestation de la créance par le débiteur met fin à la procédure de recouvrement, sans préjudice des droits du créancier d'agir en justice [1].
>
> Pour emporter cet effet, la contestation doit obligatoirement intervenir dans le délai imparti pour payer, à savoir « dans un délai d'un mois à compter de l'envoi du commandement de payer par le commissaire de justice » [1].
>
> Les sources ne précisent pas le sort d'une contestation formée après l'expiration de ce délai d'un mois.

**Ministral 3 3B, local** : ❌ abstention, en 11 s

Défaut relevé : n'a pas répondu alors que la réponse est dans la base.

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 28

**De combien de temps dispose un justiciable pour régulariser quand il n'a pas payé la contribution due pour saisir le juge ?**

Type : règle de 2026. Attendu : article 62-5.

- Termes proposés par Gemini : défaut de paiement du droit de timbre ou de la contribution financière, irrecevabilité de la demande ou de l'appel, délai de régularisation
- Articles proposés par Gemini : article 963 — Code de procédure civile, article 964 — Code de procédure civile, article 54 — Code de procédure civile

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 62-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053775867) | 0,143 | Lorsque le justiciable ne s'est pas acquitté de la contribution, il est invité à régulariser la situation dans le mois qui suit la demande formulée par le greffe. A défaut, l'irrecevabilité est consta… |
| 2 | [Code de procédure civile, article 963](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000028424584) | 0,121 | Lorsque l'appel entre dans le champ d'application de l'article 1635 bis P du code général des impôts, les parties justifient, à peine d'irrecevabilité de l'appel ou des défenses selon le cas, de l'acq… |
| 3 | [Code de procédure pénale, article R234](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032431748) | 0,085 | S'agissant d'un état ou d'un mémoire certifié, la partie prenante dans le délai d'un mois à compter de la perception de la somme, ou le comptable assignataire, pour les frais visés au 2° et 3° des art… |
| 4 | [Code civil, article 1839](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020616177) | 0,082 | Si les statuts ne contiennent pas toutes les énonciations exigées par la législation ou si une formalité prescrite par celle-ci a été omise ou irrégulièrement accomplie, tout intéressé est recevable à… |
| 5 | [Code de procédure civile, article 964](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869067) | 0,070 | Sont compétents pour prononcer l'irrecevabilité de l'appel en application de l'article 963 : -le premier président ; -le président de la chambre à laquelle l'affaire est distribuée ; -le conseiller de… |
| 6 | [Code de procédure civile, article 1031-16](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034275971) | 0,068 | A peine d'irrecevabilité prononcée d'office, le défendeur au réexamen dispose d'un délai de deux mois à compter de la signification du mémoire du demandeur pour remettre au greffe de la Cour de cassat… |
| 7 | [Code des procédures civiles d'exécution, article R162-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025938448) | 0,048 | Lorsque les sommes insaisissables proviennent de créances à échéance périodique, telles que rémunérations du travail, pensions de retraite, sommes payées à titre d'allocations familiales ou d'indemnit… |
| 8 | [Code civil, article 275](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006423992) | 0,045 | Lorsque le débiteur n'est pas en mesure de verser le capital dans les conditions prévues par l'article 274, le juge fixe les modalités de paiement du capital, dans la limite de huit années, sous forme… |
| 9 | [Cour de cassation, civile, Chambre civile 2, 10 avril 2025, 22-22.815, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051464993) | 0,085 | Sommaire : SECURITE SOCIALE - Cotisations - Majorations de retard - Paiement - Droit à l'erreur - Article L. 123-1 du code des relations entre le public et l'administration - Domaine d'application - E… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 18 janvier 2024, 21-23.033, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048990960) | 0,073 | Sommaire : INJONCTION DE PAYER - Opposition - Nullité - Irrégularité de fond - Régularisation - Moment - Détermination L'opposition à une injonction de payer, même irrégulière, qui saisit le tribunal … |
| 11 | [Cour d'appel de Paris, 30 juin 2022, 22/000074](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046991628) | 0,070 | Dit qu'à défaut de paiement d'une seule mensualité, passé un délai de 15 jours sans régularisation, à compter de l'envoi par le créancier concerné d'une mise en demeure par LRAR, ce créancier pourra r… |
| 12 | [Cour d'appel de Paris, 30 juin 2022, 22/043257](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046991600) | 0,069 | Le défaut de paiement du timbre fiscal peut être régularisé jusqu'au jour où le conseiller de la mise en état ou le président de la chambre, selon le cas, statue, s'agissant d'une fin de non-recevoir.… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 19 s

> Selon l'article 62-5 du Code de procédure civile, lorsque le justiciable ne s'est pas acquitté de la contribution, il est invité à régulariser la situation « dans le mois qui suit la demande formulée par le greffe » [1].
>
> À défaut, l'irrecevabilité est constatée d'office par le juge à l'expiration de ce délai [1].
>
> Par ailleurs, si le juge a statué sans débat, il peut être saisi dans un délai de quinze jours suivant sa décision pour rapporter l'irrecevabilité en cas d'erreur [1].

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 18 s

Motif du refus : « un mois » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

### Question 29

**Dans quel délai après la naissance doit commencer le congé supplémentaire de naissance ?**

Type : règle de 2026. Attendu : article D1225-11-3.

- Termes proposés par Gemini : délai de prise du congé de paternité et d'accueil de l'enfant, point de départ, naissance
- Articles proposés par Gemini : article D1225-8-1 — Code du travail, article L1225-35 — Code du travail

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article L1225-35](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042685498) | 0,149 | Après la naissance de l'enfant, le père salarié ainsi que, le cas échéant, le conjoint ou concubin salarié de la mère ou la personne salariée liée à elle par un pacte civil de solidarité bénéficient d… |
| 2 | [Code du travail, article D1225-8-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043495227) | 0,138 | En sus du congé mentionné à l'article L. 1225-35, le père, le conjoint de la mère ou la personne liée à elle par un pacte civil de solidarité ou son concubin a droit à la prolongation de la période de… |
| 3 | ➡️ [Code du travail, article D1225-11-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054159547) | 0,131 | La ou les périodes du congé supplémentaire de naissance prévu à l'article L. 1225-46-2 débutent dans un délai de neuf mois à compter de la naissance de l'enfant ou, pour les parents adoptants, suivant… |
| 4 | [Code du travail, article L1225-46-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053271696) | 0,127 | Le salarié qui a bénéficié, en application du présent chapitre, d'un congé de maternité, de paternité et d'accueil de l'enfant ou d'adoption bénéficie, après avoir épuisé ce droit à congé, d'un congé … |
| 5 | [Code du travail, article D1225-11-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054159979) | 0,115 | Le salarié informe son employeur de son souhait de bénéficier ou non d'un fractionnement du congé, ainsi que de la durée et de la date de prise de la ou des périodes de congé au moins un mois avant le… |
| 6 | [Code du travail, article D1225-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043495230) | 0,108 | Le congé de paternité et d'accueil de l'enfant prévu à l'article L. 1225-35 est pris dans les six mois suivant la naissance de l'enfant. Le salarié informe son employeur de la date prévisionnelle de l… |
| 7 | [Code du travail, article L1225-46-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053271698) | 0,098 | La durée du congé supplémentaire de naissance est assimilée à une période de travail effectif pour la détermination des droits que le salarié tient de son ancienneté. Le salarié conserve le bénéfice d… |
| 8 | [Code du travail, article L1225-18](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006900898) | 0,091 | Lorsque des naissances multiples sont prévues, la période de congé de maternité varie dans les conditions suivantes : 1° Pour la naissance de deux enfants, cette période commence douze semaines avant … |
| 9 | [Cour de cassation, civile, Chambre sociale, 27 mars 2019, 17-23.988, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038373329) | 0,093 | Sommaire : TRAVAIL REGLEMENTATION, SANTE ET SECURITE - Maternité - Congé de maternité - Durée - Augmentation - Etat pathologique - Conditions - Portée Selon l'article L. 1225-21 du code du travail, lo… |
| 10 | [Cour de cassation, civile, Chambre sociale, 27 septembre 2023, 21-22.937, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048139567) | 0,082 | Sommaire : TRAVAIL REGLEMENTATION, SANTE ET SECURITE - Paternité - Rupture du contrat de travail - Période de protection - Période de dix semaines suivant la naissance de l'enfant - Validité - Motif é… |
| 11 | [Cour de cassation, civile, Chambre sociale, 30 septembre 2020, 19-12.036, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042438619) | 0,078 | Sommaire : TRAVAIL REGLEMENTATION, SANTE ET SECURITE - Maternité - Licenciement - Période de protection - Période de quatre semaines suivant la naissance de l'enfant - Etendue - Détermination - Portée… |
| 12 | [Cour de cassation, civile, Chambre sociale, 2 mars 2022, 20-22.261, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045308962) | 0,071 | Sommaire : TRAVAIL REGLEMENTATION, DUREE DU TRAVAIL - Repos et congés - Congés payés - Droit au congé - Exercice - Obligations de l'employeur - Ordre et dates de départ en congés - Modification par l'… |

**Gemini 3.8 Flash** : ✅ réponse affichée, en 12 s

> En règle générale, le congé supplémentaire de naissance doit débuter dans un délai de neuf mois à compter de la naissance de l'enfant [1].
>
> Pour les parents adoptants, ce délai de neuf mois débute à compter de l'arrivée de l'enfant au foyer [1].
>
> Dans le cas particulier où la durée des congés de maternité, de paternité et d'accueil de l'enfant ou d'adoption est augmentée par la loi ou par une convention ou un accord collectif de travail, ce délai est augmenté d'autant [1].

**Ministral 3 3B, local** : ❌ réponse affichée, en 7 s

Défaut relevé : ne cite pas l’article D1225-11-3 ; ne dit pas « neuf mois / 9 mois ».

> Le congé supplémentaire de naissance doit commencer **au plus tôt dans le mois suivant la naissance** de l’enfant, sous réserve de l’absence de congé de paternité ou d’adoption déjà pris [1].
>
> Pour le salarié, il doit informer son employeur **au moins quinze jours avant** le début de ce congé [2].

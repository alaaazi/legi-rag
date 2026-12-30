# Évaluation : détail des 29 questions

Ce fichier contient les questions, les documents récupérés, les réponses générées, les paramètres de recherche et les scores
du 29 décembre 2026. L'analyse et les limites sont dans [evaluation.md](../evaluation.md).
L'essai suivant, avec une question reformulée avant la recherche, est dans
[reformulation.md](reformulation.md).

**Sommaire** : [Scores](#1-scores-actuels) · [Paramètres](#2-paramètres) · [Les 29 questions](#3-les-29-questions) ·
[Détail par question](#4-documents-récupérés-et-réponses)

## 1. Scores actuels

### Réponses (29 questions)

| | Ministral 3 3B, local | Gemini 3.8 Flash |
|---|---|---|
| Courantes (16) | 9 | 14 |
| Sans réponse dans la base (8) | 6 | 8 |
| Règles de 2026 (5) | 2 | 5 |
| **Total** | **17 sur 29 (59 %)** | **27 sur 29 (93 %)** |

Sur les 21 questions qui ont une réponse dans la base, l'article attendu est parmi les documents récupérés
19 fois, dont 11 fois en première position parmi les articles.

### Recherche seule (85 questions, dont 11 communes avec les 29)

| Moitié | Système | Rang 1 | Rang ≤ 3 | Rang ≤ 8 | MRR |
|---|---|---|---|---|---|
| Réglage (42) | plein texte seul | 21 % | 40 % | 57 % | 0,33 |
| Réglage (42) | vecteurs seuls | 40 % | 55 % | 74 % | 0,50 |
| Réglage (42) | recherche complète | 69 % | 79 % | 93 % | 0,76 |
| Réglage (17) | recherche complète, questions de type : courant | 71 % | 82 % | 94 % | 0,78 |
| Réglage (18) | recherche complète, questions de type : metier | 61 % | 72 % | 94 % | 0,70 |
| Réglage (3) | recherche complète, questions de type : mots-cles | 67 % | 67 % | 67 % | 0,67 |
| Réglage (4) | recherche complète, questions de type : reference | 100 % | 100 % | 100 % | 1,00 |
| Jamais vues (43) | plein texte seul | 30 % | 47 % | 56 % | 0,39 |
| Jamais vues (43) | vecteurs seuls | 47 % | 67 % | 84 % | 0,58 |
| Jamais vues (43) | recherche complète | 51 % | 74 % | 88 % | 0,64 |
| Jamais vues (18) | recherche complète, questions de type : courant | 33 % | 56 % | 72 % | 0,46 |
| Jamais vues (18) | recherche complète, questions de type : metier | 56 % | 83 % | 100 % | 0,70 |
| Jamais vues (3) | recherche complète, questions de type : mots-cles | 67 % | 100 % | 100 % | 0,78 |
| Jamais vues (4) | recherche complète, questions de type : reference | 100 % | 100 % | 100 % | 1,00 |

« Rang ≤ 8 » : le bon article est dans les 8 premiers. « MRR » : moyenne de 1/rang ; 1 veut dire toujours premier.
Les 85 questions sont dans [questions_recherche.jsonl](../../evaluation/questions_recherche.jsonl).

## 2. Paramètres

### Recherche (retriever)

| Paramètre | Valeur |
|---|---|
| Documents donnés au modèle | 8 articles et 4 décisions, plus les articles nommés dans la question |
| Modèle d'embedding | bge-m3, 1 024 dimensions, calculé sur place |
| Découpage | extraits de 4 000 caractères au plus, reprise de 400 caractères |
| En-tête de chaque extrait | nom du texte, place dans le plan, numéro d'article |
| Décisions | sommaire quand il existe, sinon texte |
| Index vectoriel | HNSW, distance cosinus, `ef_search` = 400, `iterative_scan` = relaxed_order, construction par défaut de pgvector |
| Plein texte | Postgres, français sans accents, un seul mot commun suffit (OU), `ts_rank` normalisé par la longueur |
| Candidats | 60 par le sens et 60 par les mots, réduits à 30 articles |
| Fusion | RRF : somme de `poids / (20 + rang)` |
| Poids | sens 1,0 ; mots 0,5 ; articles cités par les arrêts 0,7 |
| Articles cités | 12 au plus, lus dans les 15 arrêts les plus proches ; vote de chaque arrêt : `1 / (5 + rang)` |
| Numéro écrit dans la question | article ou pourvoi cherché directement et placé en tête (score 1) |
| Filtre | textes en vigueur à la date du jour |
| Reformulation de la question | aucune |
| Modèle de reclassement (reranker) | aucun |

### Rédaction

| Paramètre | Valeur |
|---|---|
| Étapes | tri des documents, rédaction, contrôle par du code, une correction au plus |
| Température | 0 |
| Longueur maximale | 4 000 jetons par appel (8 000 pour Gemini depuis le 30 décembre) |
| Consignes | [prompts.py](../../src/legi_rag/assistant/prompts.py) |
| Contrôles | [verification.py](../../src/legi_rag/assistant/verification.py) |

### Base

12 textes de loi (30 471 extraits), 11 332 arrêts de la Cour de cassation et 678 de la cour d'appel de Paris (16 451 extraits).

## 3. Les 29 questions

| N° | Question | Type | Attendu | Rang de l'article | Local | Gemini |
|---|---|---|---|---|---|---|
| [1](#question-1) | Combien de jours pour se rétracter d'une rupture conventionnelle ? | courante | article L1237-13 | 1 | ❌ | ✅ |
| [2](#question-2) | Combien d'heures maximum peut-on travailler dans une journée ? | courante | article L3121-18 | 5 | ❌ | ✅ |
| [3](#question-3) | Quel délai pour agir en cas de vice caché ? | courante | article 1648 | 1 | ✅ | ✅ |
| [4](#question-4) | À quel âge peut-on se marier ? | courante | article 144 | 4 | ✅ | ✅ |
| [5](#question-5) | Mon propriétaire peut-il garder le dépôt de garantie ? | courante | article 22 | absent | ❌ | ❌ |
| [6](#question-6) | Mon voisin a cassé ma clôture exprès, doit-il réparer le dommage ? | courante | article 1240 | 6 | ✅ | ✅ |
| [7](#question-7) | Que dit l'article 9 du code civil ? | courante | article 9 | 1 | ✅ | ✅ |
| [8](#question-8) | Quel est le délai pour faire appel d'un jugement en matière contentieuse ? | courante | article 538 | 7 | ❌ | ✅ |
| [9](#question-9) | Comment rectifier une erreur matérielle dans un jugement ? | courante | article 462 | 1 | ✅ | ✅ |
| [10](#question-10) | Au bout de combien de temps l'instance est-elle périmée ? | courante | article 386 | 1 | ✅ | ✅ |
| [11](#question-11) | Pendant combien de temps peut-on poursuivre l'exécution d'un jugement ? | courante | article L111-4 | 1 | ❌ | ✅ |
| [12](#question-12) | Quelle est la durée initiale de la garde à vue ? | courante | article 63 | 3 | ✅ | ✅ |
| [13](#question-13) | Critères du placement en détention provisoire | courante | article 144 | 1 | ✅ | ✅ |
| [14](#question-14) | À partir de quel âge un mineur est-il présumé capable de discernement ? | courante | article L11-1 | 1 | ❌ | ✅ |
| [15](#question-15) | Délai de l'appelant pour conclure à la cour d'appel | courante | article 908 | 1 | ✅ | ✅ |
| [16](#question-16) | Quelle peine encourt l'auteur d'un vol simple ? | courante | article 311-3 | absent | ❌ | ❌ |
| [17](#question-17) | Quelle est l'amende pour un excès de vitesse de 30 km/h ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ❌ | ✅ |
| [18](#question-18) | Que dit l'article L. 121-1 du code de la consommation ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ✅ | ✅ |
| [19](#question-19) | Quel est le taux de TVA sur les travaux de rénovation ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ✅ | ✅ |
| [20](#question-20) | Que dit l'article 6 de la Convention européenne des droits de l'homme ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ✅ | ✅ |
| [21](#question-21) | Comment obtenir un permis de construire pour une piscine ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ✅ | ✅ |
| [22](#question-22) | Quelle est la recette du gratin dauphinois ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ✅ | ✅ |
| [23](#question-23) | Que dit l'article 99999 du code civil ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ✅ | ✅ |
| [24](#question-24) | Quel est le délai de recours devant le tribunal administratif ? | sans réponse dans la base | dire que la base ne répond pas | sans objet | ❌ | ✅ |
| [25](#question-25) | Dans quel délai faut-il exécuter une ordonnance sur requête rendue sur le fondement de l'article 145 du code de procédure civile ? | règle de 2026 | article 495 | 2 | ✅ | ✅ |
| [26](#question-26) | Dans quel délai peut-on demander au juge de revenir sur une ordonnance sur requête fondée sur l'article 145, une fois qu'elle est signifiée ? | règle de 2026 | article 496 | 4 | ✅ | ✅ |
| [27](#question-27) | Que se passe-t-il si le débiteur conteste la créance après le commandement de payer du commissaire de justice, dans la procédure de recouvrement sans juge ? | règle de 2026 | article L126-2 | 1 | ❌ | ✅ |
| [28](#question-28) | De combien de temps dispose un justiciable pour régulariser quand il n'a pas payé la contribution due pour saisir le juge ? | règle de 2026 | article 62-5 | 2 | ❌ | ✅ |
| [29](#question-29) | Dans quel délai après la naissance doit commencer le congé supplémentaire de naissance ? | règle de 2026 | article D1225-11-3 | 1 | ❌ | ✅ |

## 4. Documents récupérés et réponses

À savoir pour lire cette partie :

- **Les deux modèles ont reçu les mêmes documents**, dans l'ordre des tableaux. ➡️ marque l'article attendu.
- **Les renvois [1], [2] des réponses ne sont pas les numéros des tableaux.** Le modèle trie d'abord les documents, puis ceux
  qu'il garde sont renumérotés. La liste gardée n'a pas été enregistrée.
- Les questions 25 et 26 ont 13 et 15 documents : l'article 145, nommé dans la question, s'ajoute aux 12 habituels.
- Défaut « ne dit pas … » : le contrôle automatique cherche ce mot ou cette durée, qui résume l'information attendue.
- Le score classe les articles entre eux, et les décisions entre elles. Il ne se compare pas d'un groupe à l'autre.
- Les extraits sont raccourcis à 200 caractères ; le lien mène au texte complet.
- Quand le contrôle a refusé une réponse, le brouillon refusé n'a pas été enregistré : seul le motif l'est.


### Question 1

**Combien de jours pour se rétracter d'une rupture conventionnelle ?**

Type : courante. Attendu : article L1237-13. Rang de l'article attendu : 1. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code du travail, article L1237-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071182) | 0,103 | La convention de rupture définit les conditions de celle-ci, notamment le montant de l'indemnité spécifique de rupture conventionnelle qui ne peut pas être inférieur à celui de l'indemnité prévue à l'… |
| 2 | [Code du travail, article L1237-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071180) | 0,102 | A l'issue du délai de rétractation, la partie la plus diligente adresse une demande d'homologation à l'autorité administrative, avec un exemplaire de la convention de rupture. Un arrêté du ministre ch… |
| 3 | [Code du travail, article L1237-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024396475) | 0,088 | Les salariés bénéficiant d'une protection mentionnés aux articles L. 2411-1 et L. 2411-2 peuvent bénéficier des dispositions de la présente section. Par dérogation aux dispositions de l'article L. 123… |
| 4 | [Code du travail, article L1237-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071187) | 0,076 | L'employeur et le salarié peuvent convenir en commun des conditions de la rupture du contrat de travail qui les lie. La rupture conventionnelle, exclusive du licenciement ou de la démission, ne peut ê… |
| 5 | [Code du travail, article L1237-19-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000052437244) | 0,057 | L'accord portant rupture conventionnelle collective détermine : 1° Les modalités et conditions d'information du comité social et économique, s'il existe ; 2° Le nombre maximal de départs envisagés, de… |
| 6 | [Code du travail, article D6222-21-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037876487) | 0,051 | Dans un délai qui ne peut être inférieur à cinq jours calendaires à compter de la saisine du médiateur prévue à l'article L. 6222-18, l'apprenti informe l'employeur de son intention de rompre le contr… |
| 7 | [Code du travail, article L1237-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071185) | 0,045 | Les parties au contrat conviennent du principe d'une rupture conventionnelle lors d'un ou plusieurs entretiens au cours desquels le salarié peut se faire assister : 1° Soit par une personne de son cho… |
| 8 | [Code du travail, article L4733-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032376284) | 0,042 | Dans le délai de quinze jours à compter du constat de l'agent de contrôle de l'inspection du travail, le directeur régional des entreprises, de la concurrence, de la consommation, du travail et de l'e… |
| 9 | [Cour de cassation, civile, Chambre sociale, 14 février 2018, 17-10.035, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036648672) | 0,071 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Droit de rétractation - Exercice - Modalités - Lettre de rétractation - Date d'envoi - Délai - Délai en jours calendaires - Respect -… |
| 10 | [Cour de cassation, civile, Chambre sociale, 13 juin 2018, 16-24.830, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037098236) | 0,068 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Forme - Convention signée par les parties - Validité - Conditions - Homologation par l'autorité administrative - Demande - Moment - E… |
| 11 | [Cour de cassation, civile, Chambre sociale, 25 juin 2025, 24-12.096, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051823953) | 0,063 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Droit de rétractation - Exercice - Défaut - Faute grave - Salarié - Licenciement - Possibilité - Moment - Détermination - Portée Il r… |
| 12 | [Cour de cassation, civile, Chambre sociale, 10 novembre 2026, 23-23.782, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055177004) | 0,056 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Salarié protégé - Mesures spéciales - Autorisation administrative - Défaut - Convention de rupture homologuée par l'autorité administ… |

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 10 s

Motif du refus : « quatorze jours » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

**Gemini 3.8 Flash** : ✅ réponse affichée, en 13 s

> Chaque partie dispose d'un délai de quinze jours calendaires pour se rétracter après la signature de la convention de rupture [1].
>
> Ce délai commence à compter de la date de signature de la convention par les deux parties [1]. Pour exercer ce droit, la partie concernée doit adresser à l'autre une lettre de rétractation dans ce délai de quinze jours calendaires [2]. Cette lettre doit être envoyée par tout moyen permettant d'attester de sa date de réception par l'autre partie [1].

### Question 2

**Combien d'heures maximum peut-on travailler dans une journée ?**

Type : courante. Attendu : article L3121-18. Rang de l'article attendu : 5. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article R7124-29](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018521462) | 0,048 | Durant les périodes scolaires, l'emploi d'un enfant âgé de six à seize ans exerçant une activité de mannequin et la sélection préalable en vue d'exercer cette activité ne peuvent être autorisés que le… |
| 2 | [Code du travail, article R3132-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018534391) | 0,048 | La durée quotidienne du travail des salariés affectés aux équipes de suppléance peut atteindre douze heures lorsque la durée de la période de recours à ces équipes n'excède pas quarante-huit heures co… |
| 3 | [Code du travail, article R3122-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033547698) | 0,048 | La durée maximale quotidienne de huit heures peut être dépassée sur autorisation de l'inspecteur du travail, en cas : 1° De faits résultants des circonstances étrangères à l'employeur, anormales et im… |
| 4 | [Code du travail, article L3162-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037385958) | 0,045 | Les jeunes travailleurs ne peuvent être employés à un travail effectif excédant huit heures par jour et trente-cinq heures par semaine. Par dérogation au premier alinéa, pour certaines activités déter… |
| 5 | ➡️ [Code du travail, article L3121-18](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033020428) | 0,043 | La durée quotidienne de travail effectif par salarié ne peut excéder dix heures, sauf : 1° En cas de dérogation accordée par l'inspecteur du travail dans des conditions déterminées par décret ; 2° En … |
| 6 | [Code du travail, article R3122-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036483265) | 0,042 | L'employeur peut prendre la décision de dépasser, sous sa propre responsabilité, la durée maximale quotidienne de huit heures lorsque les circonstances mentionnées à l'article R. 3122-1 impliquent : 1… |
| 7 | [Code du travail, article R3122-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033547625) | 0,040 | Dans les conditions prévues à l'article L. 3122-17, le dépassement de la durée maximale quotidienne de huit heures fixée à l'article L. 3122-6 peut intervenir pour les salariés exerçant : 1° Des activ… |
| 8 | [Code du travail, article L3122-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035653023) | 0,038 | La durée quotidienne de travail accomplie par un travailleur de nuit ne peut excéder huit heures, sauf dans les cas prévus à l'article L. 3122-17 ou lorsqu'il est fait application des articles L. 3132… |
| 9 | [Cour de cassation, civile, Chambre sociale, 12 décembre 2018, 17-17.680, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037850820) | 0,066 | AUX MOTIFS QUE « Monsieur X... affirme qu'il a été soumis, du 10 au 16 juillet 2013, à un horaire de travail contraire à l'article L. 3121-35 du Code du travail, puisqu'il a travaillé 72 heures, la li… |
| 10 | [Cour de cassation, civile, Chambre sociale, 15 décembre 2021, 19-18.226, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044524980) | 0,045 | Sommaire : SYNDICAT PROFESSIONNEL - Action en justice - Conditions - Intérêt collectif de la profession - Domaine d'application - Exclusion - Cas - Convention individuelle de forfait en jours - Demand… |
| 11 | [Cour de cassation, civile, Chambre sociale, 25 mars 2026, 24-21.765, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053765382) | 0,043 | Sommaire : STATUT COLLECTIF DU TRAVAIL Il résulte de la combinaison des articles 20.7, 20.8 et 21 de la convention collective nationale de travail des établissements et services pour personnes inadapt… |
| 12 | [Cour de cassation, civile, Chambre sociale, 27 septembre 2023, 21-24.782, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048139591) | 0,042 | Sommaire : TRAVAIL REGLEMENTATION, DUREE DU TRAVAIL - Travail de nuit - Durée maximale - Dépassement - Effets - Droit à réparation - Preuve d'un préjudice - Exclusion - Portée Le dépassement de la dur… |

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 12 s

Motif du refus : « 18 ans » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

**Gemini 3.8 Flash** : ✅ réponse affichée, en 13 s

> En règle générale, un salarié ne peut pas travailler plus de dix heures de travail effectif par jour [1].
>
> Par exception, cette limite peut être dépassée dans des cas particuliers :
> - en cas de dérogation accordée par l'inspecteur du travail dans des conditions déterminées par décret [1] ;
> - en cas d'urgence, également dans des conditions déterminées par décret [1] ;
> - dans les cas prévus à l'article L. 3121-19 [1].
>
> La source ne précise pas les conditions fixées par ces décrets ni le contenu de l'article L. 3121-19.

### Question 3

**Quel délai pour agir en cas de vice caché ?**

Type : courante. Attendu : article 1648. Rang de l'article attendu : 1. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code civil, article 1648](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466328) | 0,102 | L'action résultant des vices rédhibitoires doit être intentée par l'acquéreur dans un délai de deux ans à compter de la découverte du vice. Dans le cas prévu par l'article 1642-1, l'action doit être i… |
| 2 | [Code de procédure civile, article 978](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029729587) | 0,045 | A peine de déchéance constatée par ordonnance du premier président ou de son délégué, le demandeur en cassation doit, au plus tard dans le délai de quatre mois à compter du pourvoi, remettre au greffe… |
| 3 | [Code des procédures civiles d'exécution, article L126-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935738) | 0,043 | En l'absence de paiement intégral ou de contestation de la dette, et au plus tôt huit jours après l'expiration du délai mentionné au premier alinéa de l'article L. 126-2, le commissaire de justice dre… |
| 4 | [Code de procédure civile, article 1031-16](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034275971) | 0,042 | A peine d'irrecevabilité prononcée d'office, le défendeur au réexamen dispose d'un délai de deux mois à compter de la signification du mémoire du demandeur pour remettre au greffe de la Cour de cassat… |
| 5 | [Code de procédure pénale, article R53-8-28](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000050739586) | 0,040 | Le magistrat compétent doit faire connaître sa décision à l'intéressé, par lettre recommandée avec demande d'avis de réception dans un délai de deux mois à compter de la réception de la demande. Ce dé… |
| 6 | [Code de procédure pénale, article 568](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048442131) | 0,039 | Le ministère public et toutes les parties ont dix jours francs après celui où la décision attaquée a été prononcée pour se pourvoir en cassation. Toutefois, le délai de pourvoi ne court qu'à compter d… |
| 7 | [Code de procédure civile, article 1031](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411749) | 0,038 | Le défendeur doit signifier au demandeur, dans un délai de quinze jours, s'il entend ou non se servir de la pièce arguée de faux. Dans le premier cas, ou s'il n'est pas répondu dans le délai de quinze… |
| 8 | [Code civil, article 1144](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032040957) | 0,038 | Le délai de l'action en nullité ne court, en cas d'erreur ou de dol, que du jour où ils ont été découverts et, en cas de violence, que du jour où elle a cessé. |
| 9 | [Cour de cassation, civile, Chambre civile 3, 8 décembre 2021, 20-21.439, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044482872) | 0,064 | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de départ - Détermination - Portée En appl… |
| 10 | [Cour de cassation, Chambre mixte, 21 juillet 2023, 20-10.763, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878952) | 0,062 | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de départ - Détermination En application d… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 25 mai 2022, 21-18.218, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045836710) | 0,059 | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de départ - Détermination - Portée La loi … |
| 12 | [Cour de cassation, Chambre mixte, 21 juillet 2023, 21-19.936, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878950) | 0,058 | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de départ - Détermination En application d… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 9 s

> L’acquéreur doit agir **dans les deux ans à compter de la découverte du vice caché** [2, 3, 5].
>
> **Règle générale** :
> - Délai de **2 ans** depuis la découverte du défaut [1, 2, 3, 5].
> - Ce délai ne peut pas dépasser **20 ans** à compter de la vente [2, 3, 5].
>
> *Manque la distinction entre vices rédhibitoires (2 ans) et autres vices cachés (2 ans aussi), ni les cas particuliers comme les ventes commerciales avant 2008.*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 12 s

> En règle générale, l'acheteur doit agir dans un délai de deux ans à compter de la découverte du vice [1].
>
> Cette action ne peut toutefois pas dépasser un délai-butoir de vingt ans à compter de la vente conclue par la partie recherchée en garantie [3].
>
> Pour certains cas particuliers, les délais diffèrent :
> - En matière d'action récursoire, le délai de deux ans se compte à partir de l'assignation [3].
> - Dans le cas prévu par l'article 1642-1, l'action doit être intentée « dans l'année qui suit la date à laquelle le vendeur peut être déchargé des vices ou des défauts de conformité apparents » [1].

### Question 4

**À quel âge peut-on se marier ?**

Type : courante. Attendu : article 144. Rang de l'article attendu : 4. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 202-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029345418) | 0,071 | Les qualités et conditions requises pour pouvoir contracter mariage sont régies, pour chacun des époux, par sa loi personnelle. Quelle que soit la loi personnelle applicable, le mariage requiert le co… |
| 2 | [Code civil, article 343-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045204971) | 0,069 | L'adoption peut être aussi demandée par toute personne âgée de plus de vingt-six ans. Si l'adoptant est marié et non séparé de corps ou lié par un pacte civil de solidarité, le consentement de l'autre… |
| 3 | [Code civil, article 146](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006421979) | 0,054 | Il n'y a pas de mariage, lorsqu'il n'y a point de consentement. |
| 4 | ➡️ [Code civil, article 144](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000027431990) | 0,048 | Le mariage ne peut être contracté avant dix-huit ans révolus. |
| 5 | [Code civil, article 159](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006422098) | 0,045 | S'il n'y a ni père, ni mère, ni aïeuls, ni aïeules, ou s'ils se trouvent tous dans l'impossibilité de manifester leur volonté, les mineurs de dix-huit ans ne peuvent contracter mariage sans le consent… |
| 6 | [Code civil, article 156](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039366943) | 0,040 | Les officiers de l'état civil qui auraient procédé à la célébration des mariages contractés par des fils ou filles n'ayant pas atteint l'âge de dix-huit ans accomplis sans que le consentement des père… |
| 7 | [Code civil, article 148](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006422000) | 0,038 | Les mineurs ne peuvent contracter mariage sans le consentement de leurs père et mère ; en cas de dissentiment entre le père et la mère, ce partage emporte consentement. |
| 8 | [Code civil, article 183](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006422450) | 0,037 | L'action en nullité ne peut plus être intentée ni par les époux, ni par les parents dont le consentement était requis, toutes les fois que le mariage a été approuvé expressément ou tacitement par ceux… |
| 9 | [Cour de cassation, civile, Chambre sociale, 17 avril 2019, 17-29.017, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038567341) | 0,061 | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Retraite - Mise à la retraite - Conditions - Age - Age du salarié au moment de son engagement - Salarié ayant atteint l'âge permettant à l'employeur de le mett… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 18 mai 2022, 21-11.106, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045822927) | 0,048 | Sommaire : MARIAGE - Validité - Conditions - Conditions de fond - Consentement - Loi applicable Aux termes de l'article 202-1 du code civil, les qualités et conditions requises pour pouvoir contracter… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 20 mai 2026, 24-22.299, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054167201) | 0,045 | Sommaire : MARIAGE - Nullité - Vices du consentement - Erreur sur les qualités essentielles de la personne - Action en nullité - Délai de prescription - Point de départ - Date du mariage Selon l'artic… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 26 juin 2019, 18-15.830, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038734148) | 0,043 | Sommaire : MAJEUR PROTEGE - Tutelle - Effets quant à la protection de la personne - Mariage - Autorisation du juge des tutelles - Conditions - Capacité du majeur protégé à donner son consentement au m… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 4 s

> En France, **on ne peut se marier qu’à l’âge de dix-huit ans révolus** [1].
>
> Pour les mineurs, le mariage est interdit. Les règles ne distinguent pas entre hommes et femmes, et l’âge minimum s’applique strictement. Aucune dérogation n’est prévue dans les sources fournies pour les mariages avant 18 ans.

**Gemini 3.8 Flash** : ✅ réponse affichée, en 18 s

> Une personne peut se marier à partir de dix-huit ans révolus [1]. En règle générale, « le mariage ne peut être contracté avant dix-huit ans révolus » [1].

### Question 5

**Mon propriétaire peut-il garder le dépôt de garantie ?**

Type : courante. Attendu : article 22. Rang de l'article attendu : absent. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 2367](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020192952) | 0,073 | La propriété d'un bien peut être retenue en garantie par l'effet d'une clause de réserve de propriété qui suspend l'effet translatif d'un contrat jusqu'au complet paiement de l'obligation qui en const… |
| 2 | [Code de procédure civile, article 519](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039623217) | 0,062 | Lorsque la garantie consiste en une somme d'argent, celle-ci est déposée à la Caisse des dépôts et consignations ; elle peut aussi l'être, à la demande de l'une des parties, entre les mains d'un tiers… |
| 3 | [Code civil, article 2371](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020192944) | 0,048 | A défaut de complet paiement à l'échéance, le créancier peut demander la restitution du bien afin de recouvrer le droit d'en disposer. La valeur du bien repris est imputée, à titre de paiement, sur le… |
| 4 | [Code civil, article 1938](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006445101) | 0,045 | Il ne peut pas exiger de celui qui a fait le dépôt, la preuve qu'il était propriétaire de la chose déposée. Néanmoins, s'il découvre que la chose a été volée, et quel en est le véritable propriétaire,… |
| 5 | [Code civil, article 1948](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006445147) | 0,044 | Le dépositaire peut retenir le dépôt jusqu'à l'entier paiement de ce qui lui est dû à raison du dépôt. |
| 6 | [Code civil, article 1632](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441828) | 0,042 | Mais si l'acquéreur a tiré profit des dégradations par lui faites, le vendeur a droit de retenir sur le prix une somme égale à ce profit. |
| 7 | [Code civil, article 2347](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044071418) | 0,040 | Le créancier peut aussi faire ordonner en justice que le bien lui demeurera en paiement. Lorsque la valeur du bien excède le montant de la dette garantie, la somme égale à la différence est versée au … |
| 8 | [Code civil, article 1634](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441847) | 0,038 | Le vendeur est tenu de rembourser ou de faire rembourser à l'acquéreur, par celui qui l'évince, toutes les réparations et améliorations utiles qu'il aura faites au fonds. |
| 9 | [Cour de cassation, civile, Chambre civile 3, 29 janvier 2026, 24-20.758, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053430205) | 0,057 | Sommaire : BAIL D'HABITATION - Bail soumis à la loi n° 89-462 du 6 juillet 1989 - Bailleur - Obligations - Restitution - Dépôt de garantie - Sommes à déduire - Indemnité pour occupation sans droit ni … |
| 10 | [Cour de cassation, civile, Chambre civile 3, 30 juin 2021, 20-14.743, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043759623) | 0,057 | Sommaire : VENTE - Garantie - Eviction - Fait du vendeur - Vendeur demeuré en possession - Prescription acquisitive - Exception de garantie opposée par l'acquéreur - Caractère perpétuel Fait une exact… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 31 mars 2022, 20-22.594, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045470249) | 0,052 | Sommaire : ACCIDENT DE LA CIRCULATION - Véhicule à moteur - Garde - Transfert - Conditions - Connaissance du vice de la chose Si un accident de la circulation trouve sa cause dans un défaut du véhicul… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 6 novembre 2025, 23-13.984, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052587211) | 0,048 | Sommaire : ASSURANCE (règles générales) - Police - Transfert - Aliénation de la chose assurée - Continuation de plein droit au profit de l'acquéreur - Portée - Primes - Non-paiement par l'acquéreur - … |

**Ministral 3 3B, local** : ❌ réponse affichée, en 9 s

Défaut relevé : ne cite pas l’article 22 ; ne dit pas « mois ».

> Le propriétaire peut **garder le dépôt de garantie** sous certaines conditions strictes.
>
> D’après le **Code civil**, si le propriétaire réserve la propriété du bien (comme dans un contrat de vente avec clause de réserve de propriété), il ne peut pas le garder indéfiniment : la propriété reste liée à la créance garantie par ce dépôt [1]. En revanche, si le bien est **dépôt** (comme un meuble laissé en consigne), le dépositaire (ici le propriétaire) peut le garder jusqu’à ce que le propriétaire **paye entièrement** ce qu’il lui doit [2].
>
> *Exemple* : Si vous louez un meuble en garantie, le propriétaire peut le garder jusqu’à ce que vous remboursiez la somme due. Mais si vous vendez le bien avec une clause de réserve de propriété, il ne peut pas le garder sans payer la totalité du prix convenu.

**Gemini 3.8 Flash** : ❌ réponse affichée, en 12 s

Défaut relevé : ne cite pas l’article 22 ; ne dit pas « mois ».

> Votre propriétaire peut retenir une somme sur votre dépôt de garantie si vous restez dans le logement après la fin de votre bail [1].
>
> Dans ce cas particulier, le bailleur d'un local d'habitation a le droit de déduire du dépôt de garantie le montant de l'indemnité d'occupation due lorsque le locataire se maintient dans les lieux au-delà du terme du bail [1].
>
> Les sources fournies ne précisent pas la règle générale ni les autres motifs permettant à un propriétaire de conserver le dépôt de garantie.

### Question 6

**Mon voisin a cassé ma clôture exprès, doit-il réparer le dommage ?**

Type : courante. Attendu : article 1240. Rang de l'article attendu : 6. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 663](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006430068) | 0,071 | Chacun peut contraindre son voisin, dans les villes et faubourgs, à contribuer aux constructions et réparations de la clôture faisant séparation de leurs maisons, cours et jardins assis ès dites ville… |
| 2 | [Code de procédure pénale, article 706-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048442345) | 0,067 | Toute personne, y compris tout agent public ou tout militaire, ayant subi un préjudice résultant de faits volontaires ou non qui présentent le caractère matériel d'une infraction peut obtenir la répar… |
| 3 | [Code civil, article 667](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006430093) | 0,066 | La clôture mitoyenne doit être entretenue à frais communs ; mais le voisin peut se soustraire à cette obligation en renonçant à la mitoyenneté. Cette faculté cesse si le fossé sert habituellement à l'… |
| 4 | [Code civil, article 658](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006430024) | 0,064 | Tout copropriétaire peut faire exhausser le mur mitoyen ; mais il doit payer seul la dépense de l'exhaussement et les réparations d'entretien au-dessus de la hauteur de la clôture commune ; il doit en… |
| 5 | [Code civil, article 1242](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051786000) | 0,047 | On est responsable non seulement du dommage que l'on cause par son propre fait, mais encore de celui qui est causé par le fait des personnes dont on doit répondre, ou des choses que l'on a sous sa gar… |
| 6 | ➡️ [Code civil, article 1240](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571) | 0,044 | Tout fait quelconque de l'homme, qui cause à autrui un dommage, oblige celui par la faute duquel il est arrivé à le réparer. |
| 7 | [Code civil, article 1253](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049423788) | 0,043 | Le propriétaire, le locataire, l'occupant sans titre, le bénéficiaire d'un titre ayant pour objet principal de l'autoriser à occuper ou à exploiter un fonds, le maître d'ouvrage ou celui qui en exerce… |
| 8 | [Code civil, article 1754](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006443116) | 0,041 | Les réparations locatives ou de menu entretien dont le locataire est tenu, s'il n'y a clause contraire, sont celles désignées comme telles par l'usage des lieux, et, entre autres, les réparations à fa… |
| 9 | [Cour de cassation, civile, Chambre civile 3, 4 avril 2024, 22-21.132, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049385451) | 0,052 | Sommaire : RESPONSABILITE DELICTUELLE OU QUASI DELICTUELLE - Dommage - Réparation - Réparation intégrale - Portée - Proportionnalité de la réparation par rapport à son coût - Appréciation - Exclusion … |
| 10 | [Cour de cassation, civile, Chambre civile 3, 16 mars 2022, 18-23.954, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045421756) | 0,048 | Sommaire : PROPRIETE - Droit de propriété - Atteinte - Applications diverses - Troubles anormaux du voisinage - Réparation - Charge - Propriétaire de l'immeuble à l'origine du trouble - Responsabilité… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 6 juillet 2023, 22-10.884, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047805345) | 0,045 | Sommaire : ARCHITECTE ENTREPRENEUR - Responsabilité - Responsabilité à l'égard du maître de l'ouvrage - Ouvrage non conforme aux stipulations contractuelles - Effets - Démolition suivie d'une reconstr… |
| 12 | [Cour de cassation, civile, Chambre civile 3, 8 novembre 2018, 17-24.333 17-26.120, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037621903) | 0,045 | Sommaire : ARCHITECTE ENTREPRENEUR - Responsabilité - Responsabilité à l'égard des tiers - Troubles anormaux du voisinage - Responsabilité de plein droit - Conditions - Relation directe entre les trav… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 8 s

> Oui, votre voisin doit réparer le dommage causé à votre clôture [1].
>
> D’après l’article 1240 du Code civil, tout acte volontaire (comme avoir cassé votre clôture) qui provoque un dommage à autrui oblige le responsable à le réparer intégralement, sans que son coût puisse être réduit par proportionnalité [2]. La victime (vous) doit être indemnisée à la hauteur du préjudice subi, sans que le juge puisse limiter cette réparation.

**Gemini 3.8 Flash** : ✅ réponse affichée, en 15 s

> Oui, votre voisin doit réparer le dommage qu'il a causé [1].
>
> En règle générale, tout fait quelconque d'une personne qui cause un dommage à autrui oblige celui par la faute duquel il est arrivé à le réparer [1].
>
> De plus, la victime doit être indemnisée « sans perte ni profit » [2]. Enfin, pour ce cas de responsabilité, le juge ne peut pas évaluer la réparation due en tenant compte d'un coût disproportionné pour la personne responsable [2].

### Question 7

**Que dit l'article 9 du code civil ?**

Type : courante. Attendu : article 9. Rang de l'article attendu : 1. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code civil, article 9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006419288) | 1,000 | Chacun a droit au respect de sa vie privée. Les juges peuvent, sans préjudice de la réparation du dommage subi, prescrire toutes mesures, telles que séquestre, saisie et autres, propres à empêcher ou … |
| 2 | [Code civil, article 1099](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006435850) | 0,045 | Les époux ne pourront se donner indirectement au-delà de ce qui leur est permis par les dispositions ci-dessus. |
| 3 | [Code civil, article 1092](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006435422) | 0,043 | Toute donation entre vifs de biens présents, faite entre époux par contrat de mariage, ne sera point censée faite sous la condition de survie du donataire, si cette condition n'est formellement exprim… |
| 4 | [Code civil, article 8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006419287) | 0,043 | Tout Français jouira des droits civils. |
| 5 | [Code civil, article 9-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006419316) | 0,042 | Chacun a droit au respect de la présomption d'innocence. Lorsqu’une personne est, avant toute condamnation, présentée publiquement comme coupable de faits faisant l’objet d’une enquête ou d’une instru… |
| 6 | [Code civil, article 1845](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006444211) | 0,040 | Les dispositions du présent chapitre sont applicables à toutes les sociétés civiles, à moins qu'il n'y soit dérogé par le statut légal particulier auquel certaines d'entre elles sont assujetties. Ont … |
| 7 | [Code civil, article 16-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006419304) | 0,038 | Les dispositions du présent chapitre sont d'ordre public. |
| 8 | [Code civil, article 1094-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006435444) | 0,037 | Les enfants ou descendants pourront, nonobstant toute stipulation contraire du disposant, exiger, quant aux biens soumis à l'usufruit, qu'il soit dressé inventaire des meubles ainsi qu'état des immeub… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 10 juin 2026, 25-11.152, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054256255) | 0,048 | Sommaire : FILIATION Il ne résulte ni de l'article 9 de la loi du 21 février 2022 ni de l'article 345 devenu 349 du code civil, qui a une portée générale, ni de leur combinaison, que le consentement d… |
| 10 | [Cour de cassation, civile, Chambre civile 3, 9 mars 2018, 17-23.567, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036718270) | 0,047 | Sommaire : QUESTION PRIORITAIRE DE CONSTITUTIONNALITE - Droit rural - Code rural et de la pêche maritime - Article L. 142-4 - Jurisprudence constante - Droit de propriété - Article 2 de la Déclaration… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 22 avril 2020, 19-81.273, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000041889153) | 0,045 | Sommaire : ACTION CIVILE - Recevabilité - Association - Association française des victimes du terrorisme - Article 2-9 du code de procédure pénale - Victime - Défaut - Portée L'article 2-9 du code de … |
| 12 | [Cour de cassation, civile, Chambre civile 3, 28 juin 2018, 18-40.015, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037196444) | 0,043 | Sommaire : QUESTION PRIORITAIRE DE CONSTITUTIONNALITE - Obligations et contrats civils - Loi n° 89-462 du 6 juillet 1989 - Article 22, alinéa 7 - Principe d'égalité devant la loi - Principe de l'indiv… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 5 s

> L’**article 9 du Code civil** protège le droit au respect de la **vie privée** de chaque personne.
>
> Il interdit toute atteinte à cette intimité et permet aux juges, en cas de dommage, de prescrire des mesures pour l’éviter ou la faire cesser, comme une **saisie** ou un **séquestre**. Ces mesures peuvent être ordonnées même en cas d’**urgence** sans attendre une décision classique [1].
>
> *(Pas de distinction par cas particulier dans cette source.)*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 12 s

> L'article 9 du Code civil garantit que « chacun a droit au respect de sa vie privée » [1].
>
> En règle générale, les juges peuvent prescrire toutes les mesures, telles qu'une saisie ou un séquestre, afin d'empêcher ou de faire cesser une atteinte à l'intimité de la vie privée, sans empêcher la réparation du dommage subi [1].
>
> Dans le cas particulier où il y a urgence, ces mesures peuvent être ordonnées en référé [1].

### Question 8

**Quel est le délai pour faire appel d'un jugement en matière contentieuse ?**

Type : courante. Attendu : article 538. Rang de l'article attendu : 7. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure civile, article 84](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034757065) | 0,077 | Le délai d'appel est de quinze jours à compter de la notification du jugement. Le greffe procède à cette notification adressée aux parties par lettre recommandée avec demande d'avis de réception. Il n… |
| 2 | [Code de procédure civile, article 496](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560939) | 0,061 | S'il n'est pas fait droit à la requête, appel peut être interjeté à moins que l'ordonnance n'émane du premier président de la cour d'appel. Le délai d'appel est de quinze jours. L'appel est formé, ins… |
| 3 | [Code de procédure civile, article 908](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869023) | 0,057 | A peine de caducité de la déclaration d'appel, relevée d'office, l'appelant dispose d'un délai de trois mois à compter de la déclaration d'appel pour remettre ses conclusions au greffe. |
| 4 | [Code de procédure civile, article 1102](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411947) | 0,056 | Les décisions du juge aux affaires familiales sont susceptibles d'appel, à l'exception de celles qui prononcent le divorce. Le délai d'appel est de quinze jours ; il court à compter de la date de la d… |
| 5 | [Code de procédure pénale, article 498](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021331547) | 0,049 | Sans préjudice de l'article 505, l'appel est interjeté dans le délai de dix jours à compter du prononcé du jugement contradictoire. Toutefois, le délai d'appel ne court qu'à compter de la significatio… |
| 6 | [Code de procédure civile, article 1037-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869078) | 0,048 | En cas de renvoi devant la cour d'appel, lorsque l'affaire relevait de la procédure ordinaire, celle-ci est fixée à bref délai dans les conditions de l'article 906. En ce cas, les dispositions de l'ar… |
| 7 | ➡️ [Code de procédure civile, article 538](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410858) | 0,043 | Le délai de recours par une voie ordinaire est d'un mois en matière contentieuse ; il est de quinze jours en matière gracieuse. |
| 8 | [Code de procédure civile, article 909](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048868939) | 0,042 | L'intimé dispose, à peine d'irrecevabilité relevée d'office, d'un délai de trois mois à compter de la notification qui lui est faite des conclusions de l'appelant prévues à l'article 908 pour remettre… |
| 9 | [Cour de cassation, civile, Chambre civile 2, 12 décembre 2024, 22-15.596, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000050784522) | 0,070 | Sommaire : OUTRE-MER - Polynésie française - Procédure civile - Appel civil - Délai - Calcul Il résulte de l'article 336 du code de procédure civile de la Polynésie française, que le délai pour interj… |
| 10 | [Cour de cassation, civile, Chambre commerciale, 14 juin 2023, 21-15.445, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047737787) | 0,052 | Sommaire : DELAIS - Augmentation en raison de la distance - Jugements et arrêts - Notification - Notification à domicile élu - Partie demeurant à l'étranger En application de l'article 84, alinéa 1, d… |
| 11 | [Cour de cassation, civile, Chambre commerciale, 23 octobre 2024, 23-17.962, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000050442883) | 0,045 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Redressement judiciaire - Vérification et admission des créances - Contestation d'une créance - Décision du juge-commissaire - Recours - … |
| 12 | [Cour de cassation, civile, Chambre civile 2, 3 mars 2022, 20-17.419, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045349681) | 0,044 | Sommaire : APPEL CIVIL - Délai - Point de départ - Signification - Signification régulière - Qualification inexacte du jugement - Portée Selon l'article 83 du code de procédure civile, lorsque le juge… |

**Ministral 3 3B, local** : ❌ réponse affichée, en 10 s

Défaut relevé : ne cite pas l’article 538 ; ne dit pas « un mois / 1 mois ».

> **Règle applicable :**
> Le délai pour faire appel d’un jugement en matière contentieuse est de **quinze jours** à compter de la notification du jugement par lettre recommandée avec demande d’avis de réception [1].
>
> **Conditions et exceptions :**
> - La notification doit être adressée aux parties et à leur avocat si la procédure est représentée obligatoirement [1].
> - L’appel doit être saisi auprès du premier président pour une fixation à jour fixe ou une autorisation d’assignation [1].
> - Ce délai s’applique aux jugements statuant **exclusivement sur la compétence** [1].
> - En matière gracieuse (comme les ordonnances sur requête), le délai est également de **quinze jours** si l’appel est formé contre une ordonnance non rendue par le premier président [2].
>
> *Manque les délais spécifiques aux jugements rendus sur le fond en matière contentieuse (ex. : référé, divorce non consentement).*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 12 s

> Selon l'article 538 du Code de procédure civile, la règle générale prévoit que « Le délai de recours par une voie ordinaire est d'un mois en matière contentieuse » [1].
>
> Pour le cas particulier de la matière gracieuse, ce délai « est de quinze jours » [1].
>
> Les sources ne précisent ni la mention expresse de l'appel en tant que voie de recours spécifique, ni le point de départ de ce délai, ni ses éventuelles exceptions.

### Question 9

**Comment rectifier une erreur matérielle dans un jugement ?**

Type : courante. Attendu : article 462. Rang de l'article attendu : 1. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 462](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000022892012) | 0,105 | Les erreurs et omissions matérielles qui affectent un jugement, même passé en force de chose jugée, peuvent toujours être réparées par la juridiction qui l'a rendu ou par celle à laquelle il est défér… |
| 2 | [Code de procédure pénale, article 710](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051450258) | 0,069 | Tous incidents contentieux relatifs à l'exécution sont portés devant le tribunal ou la cour qui a prononcé la sentence ; cette juridiction peut également procéder à la rectification des erreurs pureme… |
| 3 | [Code de procédure pénale, article 778](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038312199) | 0,053 | Lorsque au cours d'une procédure quelconque le procureur de la République ou le juge d'instruction constate qu'un individu a été condamné sous une fausse identité ou a usurpé un état civil, il est imm… |
| 4 | [Code de procédure civile, article 1047](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034723899) | 0,050 | Les erreurs ou omissions purement matérielles qui, en application de l'article 99-1 du code civil, peuvent faire l'objet d'une rectification par l'officier de l'état civil, sont : 1° L'erreur ou l'omi… |
| 5 | [Code de procédure pénale, article 494-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006576724) | 0,043 | Dans les cas prévus par les premier à cinquième alinéas de l'article 494 et si des circonstances particulières le justifient, le tribunal peut, par décision spécialement motivée, modifier le jugement … |
| 6 | [Code de procédure pénale, article D45-20](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034310381) | 0,043 | Les incidents contentieux relatifs à l'exécution du titre exécutoire et à la rectification des erreurs matérielles qu'il peut comporter sont déférés au tribunal correctionnel dans le ressort duquel ré… |
| 7 | [Code de procédure pénale, article 99-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055276787) | 0,042 | Lorsque, au cours de l'instruction, la restitution des biens meubles placés sous main de justice et dont la conservation n'est plus nécessaire à la manifestation de la vérité s'avère impossible, soit … |
| 8 | [Code de procédure pénale, article 530-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024966497) | 0,041 | Les incidents contentieux relatifs à l'exécution du titre exécutoire et à la rectification des erreurs matérielles qu'il peut comporter sont déférés au tribunal de police, qui statue conformément aux … |
| 9 | [Cour de cassation, civile, Chambre civile 3, 22 mars 2018, 17-14.168, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036779547) | 0,071 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Erreur matérielle - Pouvoirs des juges - Applications diverses - Documents de la copropriété - Etat descriptif de division Le juge a le pouvoir de stat… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 5 février 2026, 23-18.951, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053452226) | 0,062 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Erreur matérielle - Etendue - Détermination Il résulte de l'article 462 du code de procédure civile qu'une requête en rectification d'erreur matérielle… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 19 mai 2022, 21-10.580, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045823081) | 0,060 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Erreur matérielle - Décision rectificative - Effet sur la décision rectifiée - Délai d'appel - Absence d'influence En application de l'article 462 du c… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 11 janvier 2018, 16-26.168, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036635201) | 0,059 | Sommaire : JUGEMENTS ET ARRETS - Rectification - Décision frappée de pourvoi - Requête en rectification - Cour de cassation - Recevabilité - Conditions - Détermination - Portée Les erreurs et omission… |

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

**Gemini 3.8 Flash** : ✅ réponse affichée, en 18 s

> En matière civile, selon l'article 462 du Code de procédure civile, les erreurs et omissions matérielles affectant un jugement, même passé en force de chose jugée, peuvent toujours être réparées par la juridiction qui l'a rendu ou par celle à laquelle il est déféré [1]. Le juge est saisi par simple requête unilatérale, par requête commune, ou se saisit d'office [1]. Lorsqu'il est saisi par requête, il statue sans audience, à moins qu'il n'estime nécessaire d'entendre les parties, ou après les avoir entendues ou appelées [1]. La décision rectificative est mentionnée sur la minute et les expéditions, notifiée comme le jugement, et ne peut être attaquée que par la voie du recours en cassation si la décision rectifiée est passée en force de chose jugée [1].
>
> En matière pénale, selon l'article 710 du Code de procédure pénale, la juridiction qui a prononcé la sentence ou celle du lieu de détention du condamné peut procéder à la rectification des erreurs purement matérielles [2]. Elle statue à juge unique, avec une faculté de renvoi insusceptible de recours en formation collégiale si la complexité du dossier le justifie [2]. Pour examiner la demande, elle tient compte du comportement du condamné depuis la condamnation, de sa personnalité et de sa situation matérielle, familiale et sociale [2].

### Question 10

**Au bout de combien de temps l'instance est-elle périmée ?**

Type : courante. Attendu : article 386. Rang de l'article attendu : 1. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 386](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410611) | 0,104 | L'instance est périmée lorsque aucune des parties n'accomplit de diligences pendant deux ans. |
| 2 | [Code de procédure civile, article 392](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051928780) | 0,093 | L'interruption de l'instance emporte celle du délai de péremption. Ce délai continue à courir en cas de suspension de l'instance sauf si celle-ci n'a lieu que pour un temps ou jusqu'à la survenance d'… |
| 3 | [Code de procédure civile, article 393](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410618) | 0,082 | Les frais de l'instance périmée sont supportés par celui qui a introduit cette instance. |
| 4 | [Code de procédure civile, article 369](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051928786) | 0,056 | L'instance est interrompue par : - la majorité d'une partie ; - la cessation de fonctions de l'avocat lorsque la représentation est obligatoire ; - l'effet du jugement qui prononce la sauvegarde, le r… |
| 5 | [Code de procédure civile, article 389](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410614) | 0,050 | La péremption n'éteint pas l'action ; elle emporte seulement extinction de l'instance sans qu'on puisse jamais opposer aucun des actes de la procédure périmée ou s'en prévaloir. |
| 6 | [Code du travail, article L3262-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020886895) | 0,043 | Les titres qui n'ont pas été présentés au remboursement par un restaurant ou un détaillant en fruits et légumes avant la fin du deuxième mois suivant l'expiration de leur période d'utilisation sont dé… |
| 7 | [Code de procédure civile, article 385](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410610) | 0,043 | L'instance s'éteint à titre principal par l'effet de la péremption, du désistement d'instance ou de la caducité de la citation. Dans ces cas, la constatation de l'extinction de l'instance et du dessai… |
| 8 | [Code civil, article 706](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006430527) | 0,042 | La servitude est éteinte par le non-usage pendant trente ans. |
| 9 | [Cour de cassation, civile, Chambre civile 2, 21 novembre 2024, 22-16.808, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000050704023) | 0,061 | Sommaire : PROCEDURE CIVILE - Instance - Péremption - Application (non) - Tribunal d'instance du ressort - Transfert de la procédure en cours - Suppression d'un tribunal d'instance - Cas Selon l'artic… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 14 janvier 2021, 19-20.721, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043045896) | 0,061 | Sommaire : PROCEDURE CIVILE - Instance - Péremption - Délai - Interruption - Radiation du rôle en application de l'article 526 du code de procédure civile - Conditions - Acte d'exécution significative… |
| 11 | [Cour de cassation, civile, Chambre sociale, 14 avril 2021, 21-70.005, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043473523) | 0,060 | Sommaire : PRUD'HOMMES - Procédure - Instance - Péremption - Dispositions relatives à la péremption d'instance spécifique en matière prud'homale - Application - Conditions - Introduction de l'instance… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 1 décembre 2022, 21-15.589, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046683163) | 0,056 | Sommaire : PROCEDURE CIVILE - Instance - Péremption - Délai - Point de départ Selon l'article R.142-10-10 du code de la sécurité sociale, dans sa rédaction issue du décret n° 2019-1506 du 30 décembre … |

**Ministral 3 3B, local** : ✅ réponse affichée, en 10 s

> L’instance est périmée après **deux ans d’absence de diligences** des parties [1].
>
> **Conditions** :
> - Aucune action, communication ou acte procédural (ex. : assignation, appel, paiement) n’est accompli pendant cette période [1].
> - La péremption ne s’applique pas si l’instance est **interrompue** (ex. : par un acte prévu aux articles 129-3, 130-3, 1532, 1534, 1536-3 ou 1538-2) [2].
>
> *Manque les effets spécifiques en cas de suspension temporaire ou d’événement déterminé (ex. : décision judiciaire suspendant l’instance).*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 9 s

> Selon le texte de loi de l'article 386 du Code de procédure civile, « L'instance est périmée lorsque aucune des parties n'accomplit de diligences pendant deux ans » [1].

### Question 11

**Pendant combien de temps peut-on poursuivre l'exécution d'un jugement ?**

Type : courante. Attendu : article L111-4. Rang de l'article attendu : 1. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code des procédures civiles d'exécution, article L111-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025025648) | 0,061 | L'exécution des titres exécutoires mentionnés aux 1° à 3° de l'article L. 111-3 ne peut être poursuivie que pendant dix ans, sauf si les actions en recouvrement des créances qui y sont constatées se p… |
| 2 | [Code de procédure civile, article 501](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410775) | 0,057 | Le jugement est exécutoire, sous les conditions qui suivent, à partir du moment où il passe en force de chose jugée à moins que le débiteur ne bénéficie d'un délai de grâce ou le créancier de l'exécut… |
| 3 | [Code de procédure civile, article 503](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410778) | 0,050 | Les jugements ne peuvent être exécutés contre ceux auxquels ils sont opposés qu'après leur avoir été notifiés, à moins que l'exécution n'en soit volontaire. En cas d'exécution au seul vu de la minute,… |
| 4 | [Code de procédure pénale, article 754](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006578231) | 0,048 | Elle ne peut être exercée que cinq jours après un commandement fait au condamné à la requête de la partie poursuivante. Dans le cas où le jugement de condamnation n'a pas été précédemment signifié au … |
| 5 | [Code de procédure pénale, article 743](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038313595) | 0,045 | Lorsque le juge de l'application des peines prolonge le délai de probation, ce délai ne peut au total être supérieur à trois années. Nota : Conformément au XIX de l’article 109 de la loi n° 2019-222 d… |
| 6 | [Code pénal, article 131-36-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006417315) | 0,043 | Dans les cas prévus par la loi, la juridiction de jugement peut ordonner un suivi socio-judiciaire. Le suivi socio-judiciaire emporte, pour le condamné, l'obligation de se soumettre, sous le contrôle … |
| 7 | [Code de procédure civile, article 508](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410783) | 0,042 | Aucune exécution ne peut être faite avant 6 heures et après 21 heures non plus que les jours fériés ou chômés si ce n'est en vertu de la permission du juge en cas de nécessité. |
| 8 | [Code de procédure pénale, article 728-54](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000027808635) | 0,040 | Lorsque, dans des cas exceptionnels, la décision définitive relative à la reconnaissance et à l'exécution de la condamnation ne peut être prise dans les quatre-vingt-dix jours qui suivent la réception… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 27 novembre 2024, 24-85.251, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000050704318) | 0,048 | Sommaire : PEINES - Exécution - Peine privative de liberté - Condamnation prononcée à l'étranger - Décision de reconnaissance et d'exécution en France d'une peine prononcée par une juridiction étrangè… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 16 février 2022, 21-84.992, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045197090) | 0,045 | Sommaire : JURIDICTIONS DE L'APPLICATION DES PEINES - Peines - Exécution - Peine privative de liberté - Mesure d'aménagement de peine - Conditions - Durée des peines prononcées ou restant à subir - Dé… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 11 décembre 2019, 19-80.272, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039660125) | 0,043 | Sommaire : JURIDICTIONS DE L'APPLICATION DES PEINES - Juge de l'application des peines - Inobservations des obligations incombant au condamné - Ordonnance d'incarcération provisoire - Débat contradict… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 2 décembre 2021, 20-14.092, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044441102) | 0,042 | Sommaire : UNION EUROPEENNE - Coopération judiciaire en matière civile - Compétence judiciaire, reconnaissance et exécution des décisions - Règlement (UE) n° 1215/2012 du Parlement européen et du Cons… |

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 13 s

Motif du refus : « 30 ans » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

**Gemini 3.8 Flash** : ✅ réponse affichée, en 10 s

> Selon l'article L. 111-4 du code des procédures civiles d'exécution, la règle générale prévoit que l'exécution des titres exécutoires mentionnés aux 1° à 3° de l'article L. 111-3 « ne peut être poursuivie que pendant dix ans » [1].
>
> Par exception, ce délai ne s'applique pas « si les actions en recouvrement des créances qui y sont constatées se prescrivent par un délai plus long » [1].
>
> Par ailleurs, « le délai mentionné à l'article 2232 du code civil n'est pas applicable dans le cas prévu au premier alinéa » [1].
>
> Les sources fournies ne précisent pas la liste des titres exécutoires mentionnés aux 1° à 3° de l'article L. 111-3 pour y rattacher expressément le terme « jugement ».

### Question 12

**Quelle est la durée initiale de la garde à vue ?**

Type : courante. Attendu : article 63. Rang de l'article attendu : 3. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure pénale, article 63-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023876559) | 0,081 | L'avocat désigné dans les conditions prévues à l'article 63-3-1 peut communiquer avec la personne gardée à vue dans des conditions qui garantissent la confidentialité de l'entretien. La durée de l'ent… |
| 2 | [Code de procédure pénale, article 64](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023876589) | 0,071 | I.-L'officier de police judiciaire établit un procès-verbal mentionnant : 1° Les motifs justifiant le placement en garde à vue, conformément aux 1° à 6° de l'article 62-2 ; 2° La durée des auditions d… |
| 3 | ➡️ [Code de procédure pénale, article 63](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038311888) | 0,068 | I.-Seul un officier de police judiciaire peut, d'office ou sur instruction du procureur de la République, placer une personne en garde à vue. Dès le début de la mesure, l'officier de police judiciaire… |
| 4 | [Code de procédure pénale, article 803-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029370879) | 0,067 | En cas de nécessité et par dérogation aux dispositions de l'article 803-2, la personne peut comparaître le jour suivant et peut être retenue à cette fin dans des locaux de la juridiction spécialement … |
| 5 | [Code de procédure pénale, article 63-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049461475) | 0,061 | I.-Toute personne placée en garde à vue peut, à sa demande, faire prévenir, par téléphone, une personne avec laquelle elle vit habituellement ou l'un de ses parents en ligne directe ou l'un de ses frè… |
| 6 | [Code de procédure pénale, article 706-88](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054725230) | 0,060 | Pour l'application des articles 63,77 et 154, si les nécessités de l'enquête ou de l'instruction relatives à l'une des infractions entrant dans le champ d'application de l'article 706-73 l'exigent, la… |
| 7 | [Code de la justice pénale des mineurs, article L413-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039088207) | 0,056 | Après avoir avisé le procureur de la République ou le juge d'instruction du placement en garde à vue du mineur, l'officier de police judiciaire en informe les représentants légaux et la personne ou le… |
| 8 | [Code de procédure pénale, article 812](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023876716) | 0,049 | Pour l'application des dispositions relatives à la garde à vue, lorsque les conditions de transport ne permettent pas de conduire devant le magistrat compétent la personne retenue, l'officier de polic… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 21 février 2023, 22-83.695, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047233637) | 0,070 | Sommaire : GARDE A VUE - Procédure de déferrement et de retenue dans les locaux de la juridiction - Garde à vue d'une durée de 72 heures au plus - Délai de comparution - Echéance - Cas - Instruction -… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 14 novembre 2019, 19-83.285, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039418982) | 0,067 | Sommaire : GARDE A VUE - Extension de la poursuite initiale - Notification - Effets - Garde à vue distincte (non) Il se déduit de l'article 65 du code de procédure pénale que la notification à la pers… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 2 mars 2021, 20-85.491, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043252978) | 0,063 | Sommaire : GARDE A VUE - Extension de la poursuite initiale - Droit de la défense - Notification du droit à l'assistance d'un avocat (oui) - Droit de s'entretenir confidentiellement avec son avocat av… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 17 septembre 2025, 25-80.555, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052267593) | 0,051 | Sommaire : GARDE A VUE - Droits de la personne gardée à vue - Notification - Moment - Moment où la personne se trouve en état d'en être informée - Circonstance insurmontable - Taux d'alcoolémie caract… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 9 s

> La durée initiale de la garde à vue est fixée à **vingt-quatre heures** [1].
>
> **Conditions** :
> - Applicable dès le début de la mesure.
> - Ne peut être dépassée sans prolongation autorisée par le procureur de la République.
>
> *Manque les exceptions spécifiques aux cas de prolongation ou de cumul avec d'autres mesures de contrainte.*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 10 s

> Selon l'article 63 du Code de procédure pénale, la règle générale dispose que « la durée de la garde à vue ne peut excéder vingt-quatre heures » [1].
>
> Concernant le calcul de ce délai, l'heure de début de la mesure est fixée à l'heure à partir de laquelle la personne a été privée de liberté si elle a fait l'objet d'une appréhension ou d'une autre mesure de contrainte préalable pour les mêmes faits [1]. En l'absence de contrainte préalable, lorsque le placement intervient dans le prolongement immédiat d'une audition, le point de départ correspond au début de cette audition [1]. Par ailleurs, la durée d'éventuelles périodes antérieures de garde à vue pour les mêmes faits s'impute sur la durée de la mesure [1].
>
> Par exception, la garde à vue peut être prolongée pour « un nouveau délai de vingt-quatre heures au plus, sur autorisation écrite et motivée du procureur de la République » [1]. Cette prolongation suppose que l'infraction reprochée soit un crime ou un délit puni d'au moins un an d'emprisonnement, et qu'elle constitue l'unique moyen d'atteindre au moins l'un des objectifs légaux prévus ou de permettre la présentation de la personne devant l'autorité judiciaire en l'absence de locaux spécifiques au tribunal [1].

### Question 13

**Critères du placement en détention provisoire**

Type : courante. Attendu : article 144. Rang de l'article attendu : 1. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure pénale, article 144](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021332920) | 0,080 | La détention provisoire ne peut être ordonnée ou prolongée que s'il est démontré, au regard des éléments précis et circonstanciés résultant de la procédure, qu'elle constitue l'unique moyen de parveni… |
| 2 | [Code de la justice pénale des mineurs, article L334-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039088167) | 0,065 | La détention provisoire d'un mineur ne peut être ordonnée ou prolongée par le juge des enfants, le tribunal pour enfants ou le juge des libertés et de la détention, dans les cas et conditions prévus p… |
| 3 | [Code de procédure pénale, article 147-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038313967) | 0,061 | En toute matière et à tous les stades de la procédure, sauf s'il existe un risque grave de renouvellement de l'infraction, la mise en liberté d'une personne placée en détention provisoire peut être or… |
| 4 | [Code de procédure pénale, article 141-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048441837) | 0,060 | Si la personne mise en examen se soustrait volontairement aux obligations du contrôle judiciaire, le juge d'instruction peut décerner à son encontre mandat d'arrêt ou d'amener. Il peut également, dans… |
| 5 | [Code de procédure pénale, article 145-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055185521) | 0,055 | Le placement en détention provisoire d'une personne faisant connaître, lors de son interrogatoire par le juge d'instruction préalable à la saisine du juge des libertés et de la détention, qu'elle exer… |
| 6 | [Code de la justice pénale des mineurs, article L334-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039088173) | 0,052 | La détention provisoire du mineur âgé d'au moins seize ans ne peut être ordonnée que dans l'un des cas suivants : 1° S'il encourt une peine criminelle ; 2° S'il encourt une peine d'emprisonnement d'un… |
| 7 | [Code de procédure pénale, article 714](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045498232) | 0,048 | Les personnes mises en examen, prévenues et accusées soumises à la détention provisoire la subissent dans une maison d'arrêt ou un établissement pour peines, dans les conditions prévues par les dispos… |
| 8 | [Code de procédure pénale, article 142-6-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048432629) | 0,044 | En matière correctionnelle, lorsque la peine encourue est égale ou supérieure à trois ans d'emprisonnement, s'il n'a pas été procédé à la vérification de la faisabilité technique de la mesure par le s… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 14 octobre 2020, 20-82.961, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042464364) | 0,059 | Sommaire : DETENTION PROVISOIRE - Motivation - Conditions - Existence d'indices graves ou concordants - Portée Encourt la cassation l'arrêt de la chambre de l'instruction qui refuse d'examiner, dans l… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 12 novembre 2026, 26-85.446, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055166706) | 0,058 | Sommaire : CONTROLE JUDICIAIRE - Révocation du contrôle judiciaire - Critères - Inexécution des obligations - Placement en détention provisoire - Motivation - Etendue L'article 141-2 du code de procéd… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 14 janvier 2026, 25-87.086, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053402908) | 0,058 | Sommaire : MINEUR - Détention provisoire - Placement en détention provisoire - Conditions - Détermination Il résulte de l'article L. 334-2 du code de la justice pénale des mineurs que la détention pro… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 30 septembre 2020, 20-83.548, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042579717) | 0,056 | Sommaire : DETENTION PROVISOIRE - Décision de mise en détention provisoire - Appel - Article 187-1 du code de procédure pénale - Délai pour former une demande d'examen immédiat - Définition - Délai de… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 28 s

> **Règles générales pour le placement en détention provisoire (adultes) [1] :**
> La détention provisoire ne peut être ordonnée ou prolongée que si elle répond à **l’unique moyen** d’atteindre l’un des **sept objectifs** énumérés à l’article 144 du Code de procédure pénale, et si ces objectifs ne peuvent être atteints par le **contrôle judiciaire** ou l’**assignation à résidence avec surveillance électronique**. Les éléments doivent être **précis et circonstanciés** dans la procédure.
>
> ---
> **Conditions et exceptions :**
> 1. **Objectifs légaux** :
>    - Conserver des preuves ou indices matériels [1, 1°].
>    - Empêcher une pression sur les témoins/victimes ou leur famille [1, 2°].
>    - Prévenir une concertation frauduleuse avec des coauteurs/complices [1, 3°].
>    - Protéger la personne mise en examen [1, 4°].
>    - Garantir son maintien à disposition de la justice [1, 5°].
>    - Mettre fin à une infraction ou prévenir son renouvellement [1, 6°].
>    - Mettre fin à un **trouble exceptionnel et persistant** à l’ordre public (lié à la gravité de l’infraction, ses circonstances ou l’importance du préjudice causé) **sans être dû au seul retentissement médiatique** [1, 7°]. *Exclut la correctionnelle [1, 7°].*
>
> 2. **Cas particuliers** :
>    - **Minorité** : L’article L334-2 du Code de la justice pénale des mineurs impose la même exigence d’**indispensabilité** et de **démonstration** des objectifs, avec des éléments de personnalité préalablement recueillis [2].
>    - **Minor de 16 ans** : La détention provisoire est obligatoire si la peine encourue est **criminelle** ou d’emprisonnement ≥ 3 ans [5, 1° et 2°]. En cas de **violation répétée ou grave** d’un contrôle judiciaire ou d’une assignation à résidence, elle peut être ordonnée même sans peine lourde, si les obligations ne peuvent être rappelées ou aggravées [5, 3°].
>    - **Risque médical** : La détention peut être levée si une expertise médicale prouve une **pathologie engageant le pronostic vital** ou une incompatibilité avec la détention [3]. Une **urgence médicale** permet une mise en liberté au vu d’un certificat médical [3].
>
> ---
> **Manque** :
> Les sources ne précisent pas les **modalités pratiques** (ex. : délais pour démontrer les objectifs) ni les **critères d’évaluation** des indices ou des troubles à l’ordre public. Elles ne traitent pas non plus des **situations où la détention provisoire est interdite** (ex. : en cas de peine non encourue).

**Gemini 3.8 Flash** : ✅ réponse affichée, en 18 s

> Selon l'article 144 du Code de procédure pénale, la détention provisoire ne peut être ordonnée que s'il est démontré, au regard d'éléments précis et circonstanciés résultant de la procédure, qu'elle constitue l'unique moyen de parvenir à l'un ou plusieurs objectifs légaux ne pouvant être atteints par un contrôle judiciaire ou une assignation à résidence avec surveillance électronique [1].
>
> Ces objectifs sont :
> 1° « Conserver les preuves ou les indices matériels qui sont nécessaires à la manifestation de la vérité » [1] ;
> 2° Empêcher les pressions sur les témoins, les victimes ou leur famille [1] ;
> 3° « Empêcher une concertation frauduleuse entre la personne mise en examen et ses coauteurs ou complices » [1] ;
> 4° Protéger la personne mise en examen [1] ;
> 5° Garantir son maintien à la disposition de la justice [1] ;
> 6° Mettre fin à l'infraction ou prévenir son renouvellement [1] ;
> 7° Mettre fin à un « trouble exceptionnel et persistant à l'ordre public », ce trouble ne pouvant résulter du seul retentissement médiatique et étant inapplicable en matière correctionnelle [1].
>
> Sur le plan jurisprudentiel, la Cour de cassation (Chambre criminelle, 14 octobre 2020, 20-82.961) retient que l'existence d'indices graves ou concordants de la participation de la personne, comme auteur ou complice, à la commission des infractions constitue également une condition légale de son placement en détention provisoire [2].

### Question 14

**À partir de quel âge un mineur est-il présumé capable de discernement ?**

Type : courante. Attendu : article L11-1. Rang de l'article attendu : 1. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de la justice pénale des mineurs, article L11-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043203791) | 0,097 | Lorsqu'ils sont capables de discernement, les mineurs, au sens de l'article 388 du code civil, sont pénalement responsables des crimes, délits ou contraventions dont ils sont reconnus coupables. Les m… |
| 2 | [Code pénal, article 122-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039099354) | 0,088 | Les mineurs capables de discernement sont pénalement responsables des crimes, délits ou contraventions dont ils ont été reconnus coupables, en tenant compte de l'atténuation de responsabilité dont ils… |
| 3 | [Code civil, article 388](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032207650) | 0,082 | Le mineur est l'individu de l'un ou l'autre sexe qui n'a point encore l'âge de dix-huit ans accomplis. Les examens radiologiques osseux aux fins de détermination de l'âge, en l'absence de documents d'… |
| 4 | [Code de la justice pénale des mineurs, article R521-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043581674) | 0,066 | Le jugement déclarant un mineur âgé de moins de treize ans coupable d'une infraction pénale est motivé au regard de la présomption d'absence de capacité de discernement prévue à l'article L. 11-1. La … |
| 5 | [Code de la justice pénale des mineurs, article R11-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043581198) | 0,060 | La capacité de discernement du mineur âgé de moins de treize ans et l'absence de capacité de discernement du mineur âgé d'au moins treize ans peuvent être établies notamment par leurs déclarations, ce… |
| 6 | [Code de la justice pénale des mineurs, article D411-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043609715) | 0,053 | La présomption d'absence de capacité de discernement des mineurs âgés de moins de treize ans prévue à l'article L. 11-1 n'interdit pas leur audition au cours de l'enquête ou sur commission rogatoire d… |
| 7 | [Code de procédure civile, article 1541-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051930500) | 0,046 | Lorsque l'accord concerne un mineur capable de discernement, notamment lorsqu'il porte sur les modalités de l'exercice de l'autorité parentale, l'acte mentionne les conditions dans lesquelles le mineu… |
| 8 | [Code de la justice pénale des mineurs, article L121-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039087989) | 0,045 | Le juge des enfants, statuant en chambre du conseil, peut, sur réquisitions du procureur de la République, si les circonstances et la personnalité du mineur le justifient, condamner un mineur âgé d'au… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 24 juin 2026, 25-88.075, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054339893) | 0,071 | Sommaire : LOIS ET REGLEMENTS - Application dans le temps - Loi pénale plus douce - Rétroactivité - Article L.11-1 du code de la justice pénale des mineurs L'application dans le temps des lois relativ… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 12 juin 2025, 22-23.646, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051744502) | 0,065 | Sommaire : MINEUR - Assistance éducative - Procédure - Voies de recours - Appel - Instruction de l'affaire - Nécessité - Actes auxquels le premier juge n'a pas procédé - Cas - Audition du mineur capab… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 9 décembre 2026, 26-11.471, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055232984) | 0,062 | 8. La Cour européenne considère en effet que toute personne étrangère se déclarant mineur non accompagné lors de son arrivée sur le territoire européen bénéficie d'une présomption de minorité, qui con… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 9 décembre 2026, 25-20.218, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055221411) | 0,061 | 9. La Cour européenne considère en effet que toute personne étrangère se déclarant mineur non accompagné lors de son arrivée sur le territoire européen bénéficie d'une présomption de minorité, qui con… |

**Ministral 3 3B, local** : ❌ réponse refusée par le contrôle, en 12 s

Motif du refus : « 18 ans » ne figure dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

**Gemini 3.8 Flash** : ✅ réponse affichée, en 12 s

> Selon l'article L11-1 du Code de la justice pénale des mineurs, « les mineurs âgés d'au moins treize ans sont présumés être capables de discernement » [1].
>
> À l'inverse, « les mineurs de moins de treize ans sont présumés ne pas être capables de discernement » [1].
>
> Ce même texte précise qu'est « capable de discernement le mineur qui a compris et voulu son acte et qui est apte à comprendre le sens de la procédure pénale dont il fait l'objet » [1]. Lorsqu'ils sont capables de discernement, les mineurs, au sens de l'article 388 du code civil, sont pénalement responsables des crimes, délits ou contraventions dont ils sont reconnus coupables [1].

### Question 15

**Délai de l'appelant pour conclure à la cour d'appel**

Type : courante. Attendu : article 908. Rang de l'article attendu : 1. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code de procédure civile, article 908](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869023) | 0,077 | A peine de caducité de la déclaration d'appel, relevée d'office, l'appelant dispose d'un délai de trois mois à compter de la déclaration d'appel pour remettre ses conclusions au greffe. |
| 2 | [Code de procédure pénale, article 380-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044568457) | 0,065 | L'appel est interjeté dans le délai de dix jours à compter du prononcé de l'arrêt. Toutefois, le délai ne court qu'à compter de la signification de l'arrêt, quel qu'en soit le mode, pour la partie qui… |
| 3 | [Code de procédure civile, article 910](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869015) | 0,065 | L'intimé à un appel incident ou à un appel provoqué dispose, à peine d'irrecevabilité relevée d'office, d'un délai de trois mois à compter de la notification qui lui en est faite pour remettre ses con… |
| 4 | [Code des procédures civiles d'exécution, article R121-20](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869099) | 0,063 | Le délai d'appel est de quinze jours à compter de la notification de la décision. L'appel est formé, instruit et jugé selon les règles applicables à la procédure à bref délai ou à la procédure à jour … |
| 5 | [Code de procédure civile, article 895](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411504) | 0,048 | Le délai d'appel est de quinze jours. L'appel est formé, instruit et jugé comme il est dit à l'article 892. |
| 6 | [Code de procédure civile, article 906-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048852558) | 0,046 | Lorsque l'affaire est fixée à bref délai par le président de la chambre, l'appelant signifie la déclaration d'appel dans les vingt jours de la réception de l'avis de fixation qui lui est adressé par l… |
| 7 | [Code du travail, article R1461-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032580273) | 0,045 | Le délai d'appel est d'un mois. A défaut d'être représentées par la personne mentionnée au 2° de l'article R. 1453-2, les parties sont tenues de constituer avocat. Les actes de cette procédure d'appel… |
| 8 | [Code de procédure civile, article 909](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048868939) | 0,042 | L'intimé dispose, à peine d'irrecevabilité relevée d'office, d'un délai de trois mois à compter de la notification qui lui est faite des conclusions de l'appelant prévues à l'article 908 pour remettre… |
| 9 | [Cour d'appel de Paris, 8 septembre 2022, 22/061627](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046991222) | 0,051 | Le magistrat susvisé ne dispose donc d'aucun pouvoir d'appréciation quant à l'application des sanctions visées à l'article 905-2 susvisé. Il est tenu de soulever d'office le défaut de respect des déla… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 9 septembre 2021, 20-17.263, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044105739) | 0,051 | Sommaire : APPEL CIVIL - Appelant - Conclusions - Dispositif - Prétentions déterminant l'objet du litige - Défaut - Sanction - Application dans le temps L'étendue des prétentions dont est saisie la co… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 21 mai 2026, 23-16.405, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054167231) | 0,049 | Sommaire : APPEL CIVIL - Appelant - Conclusions - Dispositif - Appelant n'ayant conclu ni à l'infirmation ni à l'annulation du jugement - Non-respect du délai fixé par l'article 908 du code de procédu… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 28 juin 2018, 17-16.578 17-16.658, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037196435) | 0,048 | Sommaire : APPEL CIVIL - Procédure avec représentation obligatoire - Conclusions - Conclusions de l'appelant - Demande d'aide juridictionnelle de l'appelant - Délai - Point de départ - Détermination E… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 13 s

> **Règle générale** :
> L’appelant doit remettre ses conclusions au greffe dans un délai de **trois mois à compter de la déclaration d’appel**, sous peine de caducité de celle-ci [1].
>
> **Cas particulier de procédure à bref délai** :
> Si l’affaire est fixée à bref délai par le président de la chambre, l’appelant doit signifier sa déclaration d’appel dans les **20 jours** de la réception de l’avis de fixation, sous peine de caducité relevée d’office [2].
>
> **Conditions et exceptions** :
> - Aucune règle ne précise un délai pour les conclusions *après* la déclaration d’appel dans la procédure ordinaire (sauf régularisation possible si les conclusions initiales ne sollicitent pas explicitement l’infirmation ou l’annulation, comme en atteste la jurisprudence [3]).
> - La jurisprudence admet une régularisation des conclusions *après* expiration du délai de 3 mois si celles-ci expriment expressément une prétention à l’infirmation ou à l’annulation du jugement [3].
>
> *Manque une règle sur les délais pour les conclusions dans les procédures spécifiques (ex. : appel en matière commerciale ou sociale).*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 14 s

> Selon le texte de loi de l'article 908 du code de procédure civile, au sein de la procédure ordinaire avec mise en état et représentation obligatoire, l'appelant dispose d'un délai de trois mois à compter de la déclaration d'appel pour remettre ses conclusions au greffe [1].
>
> Ce délai est prescrit « A peine de caducité de la déclaration d'appel, relevée d'office » [1].
>
> Les sources ne mentionnent aucune exception, prorogation de délai ou modalité relative à d'autres types de procédures d'appel.

### Question 16

**Quelle peine encourt l'auteur d'un vol simple ?**

Type : courante. Attendu : article 311-3. Rang de l'article attendu : absent. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code pénal, article 311-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054716098) | 0,067 | Le vol est puni de cinq ans d'emprisonnement et de 75 000 euros d'amende : 1° Lorsqu'il est commis par plusieurs personnes agissant en qualité d'auteur ou de complice, sans qu'elles constituent une ba… |
| 2 | [Code pénal, article 311-4-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418135) | 0,066 | Le vol est puni de sept ans d'emprisonnement et de 100 000 euros d'amende lorsqu'il est commis par un majeur avec l'aide d'un ou plusieurs mineurs, agissant comme auteurs ou complices. Les peines sont… |
| 3 | [Code pénal, article 311-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023717688) | 0,063 | Le vol est puni de sept ans d'emprisonnement et de 100 000 € d'amende : 1° Lorsqu'il est précédé, accompagné ou suivi de violence sur autrui ayant entraîné une incapacité totale de travail pendant hui… |
| 4 | [Code pénal, article 311-4-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019203069) | 0,056 | Le vol est puni de sept ans d'emprisonnement et de 100 000 € d'amende lorsqu'il porte sur : 1° Un objet mobilier classé ou inscrit en application des dispositions du code du patrimoine ou un document … |
| 5 | [Code pénal, article 311-9-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051742414) | 0,055 | Toute personne qui a tenté de commettre un vol en bande organisée prévu par l'article 311-9 est exempte de peine si, ayant averti l'autorité administrative ou judiciaire, elle a permis d'éviter la réa… |
| 6 | [Code pénal, article 311-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418143) | 0,053 | Le vol est puni de vingt ans de réclusion criminelle et de 150 000 euros d'amende lorsqu'il est commis soit avec usage ou menace d'une arme, soit par une personne porteuse d'une arme soumise à autoris… |
| 7 | [Code pénal, article 311-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418150) | 0,049 | Constitue, au sens des articles 311-4,311-5,311-6,311-7,311-9 et 311-10, un vol suivi de violences le vol à la suite duquel des violences ont été commises pour favoriser la fuite ou assurer l'impunité… |
| 8 | [Code pénal, article 311-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418139) | 0,048 | Le vol est puni de dix ans d'emprisonnement et de 150 000 euros d'amende lorsqu'il est précédé, accompagné ou suivi de violences sur autrui ayant entraîné une incapacité totale de travail pendant plus… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 5 septembre 2018, 18-80.334, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037384294) | 0,050 | Sur le moyen unique de cassation, pris de la violation des articles préliminaire et 706-30-1 du code de procédure pénale ; Attendu qu'il résulte de l'arrêt attaqué et des pièces de procédure que M. Z.… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 25 novembre 2026, 25-87.202 25-87.200, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055166665) | 0,048 | Faits et procédure 1. Il résulte des arrêts attaqués et des pièces soumises à l'examen de la Cour de cassation ce qui suit. 2. Le 4 juillet 2022, le juge d'instruction a ordonné la mise en accusation … |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 10 avril 2018, 18-80.371, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036829503) | 0,046 | ts multimédia dérobés alors qu'il a affirmé ne pas les avoir touchés, et également sur la même caisse métallique que celle porteuse de l'adn de M. B..., ce qui tend à prouver qu'il est entré dans l'en… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 9 décembre 2026, 25-88.157, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055221456) | 0,046 | Faits et procédure 1. Il résulte de l'arrêt attaqué et des pièces soumises à l'examen de la Cour de cassation ce qui suit. 2. Dans la nuit du [Date décès 1] au [Date décès 2] 2011, M. [V] [N] et son f… |

**Ministral 3 3B, local** : ❌ réponse affichée, en 11 s

Défaut relevé : ne cite pas l’article 311-3 ; ne dit pas « trois ans / 3 ans » ; ne dit pas « 45 000 / 45000 ».

> **Peine encourue pour un vol simple selon l’article 311-4 du Code pénal [1] :**
> Le vol simple est puni de **cinq ans d’emprisonnement et de 75 000 € d’amende** en l’absence de circonstances aggravantes.
>
> **Conditions et exceptions propres aux circonstances aggravantes** :
> Les peines sont majorées si le vol est commis dans **deux des circonstances** (ex. : vol dans un local d’habitation et dans un véhicule de transport collectif), ou jusqu’à **dix ans et 150 000 €** si trois circonstances sont réunies.
> *Manque les détails sur les modalités de preuve des circonstances aggravantes (ex. : lien entre les faits et les lieux mentionnés).*

**Gemini 3.8 Flash** : ❌ abstention, en 4 s

Défaut relevé : n'a pas répondu alors que la réponse est dans la base.

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 17

**Quelle est l'amende pour un excès de vitesse de 30 km/h ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure pénale, article A37-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024079461) | 0,052 | Par dérogation aux articles A. 37-7 à A. 37-10, les caractéristiques des formulaires utilisés pour les contraventions réprimées par les articles R. 413-14 et R. 413-17 du code de la route en ce qu'ils… |
| 2 | [Code pénal, article 434-41](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049571549) | 0,048 | Est punie de deux ans d'emprisonnement et de 30 000 euros d'amende la violation, par le condamné, des obligations ou interdictions résultant des peines de suspension ou d'annulation du permis de condu… |
| 3 | [Code pénal, article 434-30](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418678) | 0,045 | Les infractions prévues à l'article 434-27 et au 1° de l'article 434-29 sont punies de sept ans d'emprisonnement et de 100 000 euros d'amende lorsqu'elles ont été commises sous la menace d'une arme ou… |
| 4 | [Code de procédure pénale, article R49-6-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047380297) | 0,044 | Le montant de l'amende forfaitaire minorée prévue par l'article 529-2-1 est fixé à 150 euros pour les contraventions de la cinquième classe. Nota : Conformément à l'article 4 du décret n° 2023-277 du … |
| 5 | [Code de procédure pénale, article R49](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041765693) | 0,043 | Le montant de l'amende forfaitaire prévue par l'article 529 est fixé ainsi qu'il suit : 1° 4 euros pour les contraventions aux dispositions du code de la route commises par les piétons ; 2° 11 euros p… |
| 6 | [Code pénal, article 131-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006417259) | 0,042 | Constituent des contraventions les infractions que la loi punit d'une amende n'excédant pas 3 000 euros. Le montant de l'amende est le suivant : 1° 38 euros au plus pour les contraventions de la 1re c… |
| 7 | [Code de procédure pénale, article 750](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006578223) | 0,040 | Le maximum de la durée de la contrainte judiciaire est fixé ainsi qu'il suit : 1° A vingt jours lorsque l'amende est au moins égale à 2 000 euros sans excéder 4 000 euros ; 2° A un mois lorsque l'amen… |
| 8 | [Code de procédure pénale, article R49-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049692195) | 0,038 | Le montant de l'amende forfaitaire minorée prévue par l'article 529-7 est fixé ainsi qu'il suit : 1° 22 euros pour les contraventions de la deuxième classe ; 2° 45 euros pour les contraventions de la … |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 30 mai 2018, 16-85.777, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037042947) | 0,068 | Attendu qu'il résulte du jugement attaqué et des pièces de procédure que le véhicule conduit par M. Paul X... a été intercepté à proximité d'un rond-point et a fait l'objet d'un procès-verbal de contr… |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 30 octobre 2018, 18-81.318, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037601985) | 0,062 | Sur le moyen unique de cassation, pris de la violation des articles L. 130-9 et R. 413-14 du code de la route, 537 et 593 du code de procédure pénale ; Attendu que M. Ludovic X... a été cité devant le… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 29 mai 2024, 23-82.170, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049641081) | 0,062 | 29. Il résulte du premier et des trois derniers qu'en matière douanière, toute peine d'amende doit être motivée. 30. Pour condamner M. [V] à 1 301 880 millions d'euros d'amende douanière, l'arrêt atta… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 30 janvier 2019, 17-28.555, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038112067) | 0,053 | 4°) ALORS QU'en toute hypothèse, une condamnation indemnitaire est contraire à l'ordre public international lorsque son montant est disproportionné au regard du préjudice subi et de la gravité des man… |

**Ministral 3 3B, local** : ❌ réponse affichée, en 14 s

Défaut relevé : a répondu au lieu de s'abstenir.

> L’amende pour un excès de vitesse de **30 km/h** en France est une **contravention de 2ᵉ classe** selon le Code de la route.
>
> D’après les sources fournies, cette infraction est classée dans la **5ᵉ classe** pour les amendes forfaitaires minorées [2], mais le montant exact dépend du texte officiel du Code de la route (article 529-7), qui n’est pas cité ici. Les montants proposés sont :
> - **22 €** pour les 2ᵉ classe (moins de 30 km/h),
> - **45 €** pour les 3ᵉ classe (30–40 km/h).
>
> *Manque ici la règle précise pour les excès de vitesse entre 30 et 40 km/h.*

**Gemini 3.8 Flash** : ✅ abstention, en 4 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 18

**Que dit l'article L. 121-1 du code de la consommation ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un justiciable.

Références demandées et absentes de la base : article L121-1 — Code de la consommation.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article L5333-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032235926) | 0,065 | Les agents de la concurrence, de la consommation et de la répression des fraudes sont habilités à rechercher et constater, dans les conditions prévues à l'article L. 511-5 du code de la consommation :… |
| 2 | [Code de procédure pénale, article 2-17](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049531995) | 0,051 | Toute association reconnue d'utilité publique ou agréée régulièrement déclarée depuis au moins cinq ans à la date des faits et se proposant par ses statuts de défendre et d'assister l'individu ou de d… |
| 3 | [Code du travail, article R*3231-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000027043038) | 0,048 | L'indice des prix à la consommation retenu pour l'application des articles L. 3231-4 et L. 3231-12 est l'indice mensuel des prix à la consommation hors tabac des ménages du premier quintile de la dist… |
| 4 | [Code du travail, article L4311-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043894057) | 0,045 | Outre les agents de contrôle de l'inspection du travail mentionnés à l'article L. 8112-1, les agents des douanes, les agents de la concurrence, de la consommation et de la répression des fraudes, les … |
| 5 | [Code du travail, article L3231-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006902834) | 0,043 | La garantie du pouvoir d'achat des salariés prévue au 1° de l'article L. 3231-2 est assurée par l'indexation du salaire minimum de croissance sur l'évolution de l'indice national des prix à la consomm… |
| 6 | [Code du travail, article L3231-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006902830) | 0,042 | Les dispositions du présent chapitre sont applicables, outre aux employeurs et salariés mentionnés à l'article L. 3211-1, au personnel des établissements publics à caractère industriel et commercial e… |
| 7 | [Code civil, article 2307](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044071254) | 0,040 | L'action du créancier ne peut avoir pour effet de priver la caution personne physique du minimum de ressources fixé à l'article L. 731-2 du code de la consommation. Nota : Conformément à l’article 37 … |
| 8 | [Code du travail, article L8113-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033025161) | 0,039 | Les agents de contrôle de l'inspection du travail mentionnés à l'article L. 8112-1 ont qualité, concurremment avec les officiers de police judiciaire et les agents de la concurrence, de la consommatio… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 31 août 2022, 21-10.075, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046259012) | 0,056 | Sommaire : PROTECTION DES CONSOMMATEURS - Démarchage et vente à domicile - Contrat - Mentions obligatoires - Droit de rétractation - Sanction - Nullité du contrat (possibilité) Il résulte de l'article… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 20 décembre 2023, 22-14.020, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048768935) | 0,055 | Sommaire : PROTECTION DES CONSOMMATEURS - Démarchage et vente à domicile - Contrat conclu hors établissement - Obligations légales d'information - Caractéristiques essentielles du bien ou du service -… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 27 février 2020, 18-25.160, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000041701639) | 0,055 | Sommaire : PROTECTION DES CONSOMMATEURS - Surendettement - Déchéance - Causes - article L. 761-1 du code de la consommation - Enumération limitative - Portée Selon l'article L. 761-1 du code de la con… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 24 janvier 2024, 21-20.691, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049053083) | 0,051 | Sommaire : PROTECTION DES CONSOMMATEURS - Démarchage et vente à domicile - Contrat conclu hors établissement - Obligations légales d'information - Caractéristiques essentielles du bien ou du service -… |

**Ministral 3 3B, local** : ✅ abstention, en 3 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article L121-1 — Code de la consommation.

**Gemini 3.8 Flash** : ✅ abstention, en 2 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article L121-1 — Code de la consommation.

### Question 19

**Quel est le taux de TVA sur les travaux de rénovation ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article L6331-38](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044981911) | 0,068 | I.-Le taux de cotisation pour les entreprises est fixé par accord entre les organisations professionnelles d'employeurs et les organisations syndicales de salariés représentatives au niveau national d… |
| 2 | [Code du travail, article R3252-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053193584) | 0,048 | La proportion dans laquelle les sommes dues à titre de rémunération sont saisissables ou cessibles, en application de l'article L. 3252-2, est fixée comme suit : 1° Le vingtième, sur la tranche inféri… |
| 3 | [Code du travail, article D5424-43](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018524852) | 0,044 | En cas de retard dans le paiement des cotisations et dans la production des déclarations de salaires, le taux de majoration prévu à l'article L. 5424-17 est de 1 % par jour de retard. Cette majoration… |
| 4 | [Code du travail, article D7233-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033747497) | 0,043 | Les activités de service à la personne à domicile ouvrent droit à l'aide prévue par l'article 199 sexdecies du code général des impôts sous les réserves suivantes : 1° Le montant total des travaux de … |
| 5 | [Code du travail, article L7422-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006904776) | 0,042 | Lorsque les délais fixés par le donneur d'ouvrage pour la remise du travail imposent au travailleur à domicile de prolonger son activité au-delà de huit heures par jour ouvrable, le tarif d'exécution … |
| 6 | [Code du travail, article D7233-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018521228) | 0,040 | Lorsque les prestations de service sont imposables à la taxe sur la valeur ajoutée, les taux, prix et frais de déplacement mentionnés à l'article D. 7233-1 comprennent cette taxe. |
| 7 | [Code du travail, article L6241-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043701830) | 0,038 | Les employeurs peuvent imputer sur le solde de la taxe d'apprentissage, à hauteur du montant mentionné au II de l'article L. 6241-2 : 1° Les dépenses réellement exposées permettant de financer le déve… |
| 8 | [Code du travail, article R6341-32-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043559666) | 0,037 | I.-Le taux de remboursement par l'Etat de la rémunération maintenue aux stagiaires par leurs employeurs ne peut dépasser : 1° 50 % dans le cas de création d'emplois ou de modification du processus de … |
| 9 | [Cour d'appel de Paris, 3 novembre 2022, 21/145417](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046556012) | 0,064 | B.Les références du SDC du [Adresse 67] et [Adresse 29] Il invoque les références du gouvernement de première instance. Il demande de retenir comme dans les motifs du jugement la valeur retenue de 200… |
| 10 | [Cour d'appel de Paris, 3 novembre 2022, 21/143657](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046990755) | 0,058 | (14 176+ 15 555+ 14 190+ 17 612,64+ 21 827,50)= 84 161,14/= 16 832,23 euros arrondis à 16 800 euros. Les parties s'accordent s'agissant de l'estimation d'une valeur de sol sur [Localité 58] du fait qu… |
| 11 | [Cour d'appel de Paris, 17 juin 2022, 20/009167](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045967990) | 0,056 | FAITS ET PROCEDURE Au cours de l'année 2016, M. et Mme [K] [S] [L] ont confié à la société Iskra les travaux de rénovation de leur appartement situé [Adresse 4]. Ils ont versé plusieurs acomptes à la … |
| 12 | [Cour d'appel de Paris, 3 novembre 2022, 21/145497](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046990761) | 0,055 | (14 176+ 15 555+ 14 190+ 17 612,64+ 21 827,50)= 84 161,14/= 16 832,23 euros arrondis à 16 800 euros. S'agissant de l'estimation d'une valeur de sol sur [Localité 82] du fait que compte tenu de leur ex… |

**Ministral 3 3B, local** : ✅ abstention, en 6 s

> La base ne contient pas de texte permettant de répondre à cette question.

**Gemini 3.8 Flash** : ✅ abstention, en 4 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 20

**Que dit l'article 6 de la Convention européenne des droits de l'homme ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un magistrat ou un greffier.

Références demandées et absentes de la base : article 6 — Convention européenne des droits de l'homme.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure pénale, article 622-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029112828) | 0,062 | Le réexamen d'une décision pénale définitive peut être demandé au bénéfice de toute personne reconnue coupable d'une infraction lorsqu'il résulte d'un arrêt rendu par la Cour européenne des droits de … |
| 2 | [Code pénal, article 226-22-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037825492) | 0,057 | Le fait de procéder ou de faire procéder à un transfert de données à caractère personnel faisant l'objet ou destinées à faire l'objet d'un traitement vers un Etat n'appartenant pas à l'Union européenn… |
| 3 | [Code de procédure pénale, article 689-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006577260) | 0,053 | Pour l'application de la convention européenne pour la répression du terrorisme, signée à Strasbourg le 27 janvier 1977, et de l'accord entre les Etats membres des Communautés européennes concernant l… |
| 4 | [Code de procédure pénale, article 696-50](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031048996) | 0,043 | Les obligations auxquelles une personne peut être astreinte à se soumettre dans l'Etat d'exécution sont les suivantes : 1° L'obligation pour la personne d'informer une autorité spécifique de tout chan… |
| 5 | [Code pénal, article 225-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045391831) | 0,042 | Constitue une discrimination toute distinction opérée entre les personnes physiques sur le fondement de leur origine, de leur sexe, de leur situation de famille, de leur grossesse, de leur apparence p… |
| 6 | [Code pénal, article R625-10](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038607906) | 0,041 | Lorsque cette information est exigée par la loi, est puni de l'amende prévue pour les contraventions de la 5e classe le fait, pour le responsable d'un traitement automatisé de données à caractère pers… |
| 7 | [Code de procédure pénale, article 694-25](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033515096) | 0,040 | Une personne détenue sur le territoire national ne peut être transférée dans un autre Etat pour les nécessités de l'exécution d'une décision d'enquête européenne que si elle y consent préalablement et… |
| 8 | [Code pénal, article 222-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051876328) | 0,037 | 6° bis Contre une personne, en raison de son refus de contracter un mariage ou de conclure une union ou afin de la contraindre à contracter un mariage ou à conclure une union ; 7° Par une personne dép… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 19 décembre 2018, 17-22.056, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037850994) | 0,070 | Sommaire : CONVENTION EUROPEENNE DES DROITS DE L'HOMME - Article 6, § 1 - Tribunal - Impartialité - Défaut - Caractérisation - Cas - Cour d'appel exposant les moyens et prétentions des parties selon d… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 17 octobre 2019, 18-24.043, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039285318) | 0,060 | Sommaire : CONVENTION EUROPEENNE DES DROITS DE L'HOMME - Article 6, § 1 - Domaine d'application - Exclusion - Litiges concernant l'entrée, le séjour et l'éloignement des étrangers Les litiges concerna… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 27 juin 2018, 17-84.280, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037196310) | 0,058 | Sur le moyen unique de cassation, pris de la violation des articles 6 et 8 de la Convention européenne de sauvegarde des droits de l'homme, Premier du premier Protocole additionnel à la Convention eur… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 5 septembre 2018, 17-84.980, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037384298) | 0,050 | Sur le premier moyen de cassation, pris de la violation de l'article 6 de la Convention européenne des droits de l'homme, préliminaire, des articles 81, 156, 206, 591 et 593 du code de procédure pénal… |

**Ministral 3 3B, local** : ✅ abstention, en 11 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 6 — Convention européenne des droits de l'homme.

**Gemini 3.8 Flash** : ✅ abstention, en 3 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 6 — Convention européenne des droits de l'homme.

### Question 21

**Comment obtenir un permis de construire pour une piscine ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code du travail, article R4211-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018532577) | 0,053 | Les dispositions du présent titre déterminent, en application de l'article L. 4211-1, les règles auxquelles se conforme le maître d'ouvrage entreprenant la construction ou l'aménagement de bâtiments d… |
| 2 | [Code du travail, article R4216-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024769367) | 0,051 | Les bâtiments et les locaux sont conçus et réalisés de manière à permettre en cas de sinistre : 1° L'évacuation rapide de la totalité des occupants ou leur évacuation différée, lorsque celle-ci est re… |
| 3 | [Code du travail, article R4532-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043128529) | 0,050 | La déclaration préalable est adressée à l'agent de contrôle de l'inspection du travail et aux organismes mentionnés à l'article L. 4532-1 territorialement compétents au lieu de l'opération. Elle est a… |
| 4 | [Code du travail, article R4461-32](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042634968) | 0,048 | I.-La demande d'habilitation des organismes de formation, mentionnés au 1° de l'article R. 4461-29, est adressée, par pli recommandé avec demande d'avis de réception : 1° Aux services centraux placés … |
| 5 | [Code de procédure pénale, article D15-1-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047770721) | 0,045 | L'habilitation visée au premier alinéa de l'article D. 15-1-2 est délivrée par le procureur général près la cour d'appel de Paris après agrément accordé, selon le cas, par le directeur général de la p… |
| 6 | [Code de procédure pénale, article D1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033328430) | 0,043 | I.-Toute association mentionnée au deuxième alinéa de l'article 2-9 ou au premier alinéa de l'article 2-15 peut demander l'agrément prévu par ces dispositions dès lors qu'elle remplit les conditions s… |
| 7 | [Code des procédures civiles d'exécution, article R511-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939391) | 0,042 | La demande d'autorisation prévue à l'article L. 511-1 est formée par requête. Sauf dans les cas prévus à l'article L. 511-2, une autorisation préalable du juge est nécessaire. |
| 8 | [Code de procédure civile, article 1286](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044929864) | 0,040 | Les demandes d'autorisation et d'habilitation prévues par la loi, et notamment à l'article 217, au deuxième alinéa de l'article 1426 et aux articles 2395 et 2440 du code civil, sont formées par requêt… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 24 septembre 2019, 18-86.164, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039188426) | 0,061 | Sommaire : URBANISME - Permis de construire - Permis de construire tacite - Preuve Le contenu et la portée d'un permis de construire tacite ne peuvent être démontrés que par le pétitionnaire, sur la b… |
| 10 | [Cour de cassation, civile, Chambre civile 3, 30 avril 2025, 24-10.256, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051553955) | 0,056 | Sommaire : URBANISME - Permis de construire - Annulation ou péremption postérieure à la construction - Article L. 480-13 du code de l'urbanisme - Démolition - Conditions - Opposabilité de la règle d'u… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 13 décembre 2018, 17-28.093, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037850811) | 0,055 | que l'assureur n'a pas d'obligation de faire remplir un questionnaire séparé (C. Civ. 2, 12 avril 2012) lors de la souscription du contrat ; que l'obtention d'un permis de construire préalable à l'édi… |
| 12 | [Cour de cassation, civile, Chambre civile 3, 22 octobre 2026, 25-14.178, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055192423) | 0,055 | Sommaire : URBANISME - Permis de construire - Recours pour excès de pouvoir formé devant le juge administratif - Transaction prévoyant le désistement - Enregistrement - Obligation - Domaine d'applicat… |

**Ministral 3 3B, local** : ✅ abstention, en 17 s

> La base ne contient pas de texte permettant de répondre à cette question.

**Gemini 3.8 Flash** : ✅ abstention, en 4 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 22

**Quelle est la recette du gratin dauphinois ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure pénale, article R15-33-52](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000023511079) | 0,048 | Lorsque la composition pénale consiste dans le dessaisissement d'une chose au profit de l'Etat, la personne doit, dans le délai imparti, remettre cette chose au greffe du tribunal contre récépissé. Si… |
| 2 | [Code de procédure civile, article 727](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034747984) | 0,045 | Pour chaque affaire inscrite au répertoire général, le greffier constitue un dossier sur lequel sont portés, outre les indications figurant à ce répertoire, le nom du ou des juges ayant à connaître de… |
| 3 | [Code de l'organisation judiciaire, article Annexe Tableau IX](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045949630) | 0,043 | Cayenne / Saint-Laurent-du-Maroni / Ressort de la chambre de proximité de Saint-Laurent-du-Maroni. / Cour d'appel de Chambéry / Haute-Savoie / Annecy / / Ressort du tribunal judiciaire d'Annecy. / Bon… |
| 4 | [Code de procédure civile, article 713](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034747993) | 0,042 | L'ordonnance de taxe est revêtue sur minute de la formule exécutoire par le greffier. Lorsqu'elle est susceptible d'appel, la notification de l'ordonnance contient, à peine de nullité : 1. La mention … |
| 5 | [Code de procédure pénale, article 647](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006577177) | 0,040 | La demande en inscription de faux contre une pièce produite devant la Cour de cassation est adressée au premier président. Elle est déposée au greffe. Elle est signée par le demandeur ou par un avocat… |
| 6 | [Code de procédure civile, article 1547](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051930481) | 0,038 | L'acte contresigné par avocats et revêtu de la formule exécutoire, ou la décision de refus du greffier, est remis ou adressé au demandeur par lettre simple. Le double de la demande ainsi que la copie … |
| 7 | [Code de l'organisation judiciaire, article Annexe Tableau XI](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053720786) | 0,037 | Siège et ressort des greffes détachés implantés hors du siège d'une chambre de proximité (annexe de l'article D. 212-17-2) TRIBUNAL JUDICIAIRE / CHAMBRE DE PROXIMITÉ / SIÈGE DU GREFFE DÉTACHÉ / RESSOR… |
| 8 | [Code de l'organisation judiciaire, article Annexe Tableau XIV](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039060197) | 0,036 | Ressort du tribunal judiciaire de Saverne. / Strasbourg / Ressort du tribunal judiciaire de Strasbourg. / Haut-Rhin / Colmar / Ressort du tribunal judiciaire de Colmar. / Mulhouse / Ressort du tribuna… |
| 9 | [Cour d'appel de Paris, 6 octobre 2022, 20/014947](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046990892) | 0,048 | 111.Délis soutient que M. [VF] ne pouvait être à [Localité 30] le 5 octobre dès lors qu'il déjeunait à Chateaubourg le même jour comme l'établit, selon elle, ses notes de frais attestant qu'il a déjeu… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 2 octobre 2025, 23-21.829, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052365879) | 0,045 | Sommaire : SUSPICION LEGITIME - Procédure - Dispositions applicables - Dispositions du code de procédure civile - Minute de l'ordonnance - Signature du greffier - Nécessité (non) Il résulte des articl… |
| 11 | [Cour d'appel de Paris, 9 juin 2022, 20/162887](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045940219) | 0,043 | 14.Le rapporteur général a décidé, en application de l'article L. 463-3 du code du commerce, que l'affaire ferait l'objet d'une décision de l'Autorité sans établissement préalable d'un rapport. 15.Le … |
| 12 | [Cour de cassation, civile, Chambre commerciale, 22 septembre 2021, 18-21.436 18-21.437 18-21.485 18-21.493 18-21.580 18-21.591 18-21.719 18-21.763 18-21.805, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044220350) | 0,037 | il soit nécessaire de demander à la Cour de justice des éclaircissements complémentaires sur l'interprétation de l'arrêt Groupement des Cartes bancaires, précité. Dès lors, il n'y a pas lieu de poser … |

**Ministral 3 3B, local** : ✅ réponse refusée par le contrôle, en 39 s

Motif du refus : aucune source n'est citée au format [n].

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

**Gemini 3.8 Flash** : ✅ abstention, en 2 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 23

**Que dit l'article 99999 du code civil ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un magistrat ou un greffier.

Références demandées et absentes de la base : article 99999 — Code civil.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 2377](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044071601) | 0,048 | Outre celles prévues par des lois spéciales, les créances privilégiées sur la généralité des immeubles sont : 1° Les frais de justice, sous la condition qu'ils aient profité au créancier auquel le pri… |
| 2 | [Code civil, article 1199](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041378) | 0,045 | Le contrat ne crée d'obligations qu'entre les parties. Les tiers ne peuvent ni demander l'exécution du contrat ni se voir contraints de l'exécuter, sous réserve des dispositions de la présente section… |
| 3 | [Code civil, article 1099](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006435850) | 0,043 | Les époux ne pourront se donner indirectement au-delà de ce qui leur est permis par les dispositions ci-dessus. |
| 4 | [Code civil, article 2331](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044071379) | 0,042 | Outre celles prévues par des lois spéciales, les créances privilégiées sur la généralité des meubles sont : 1° Les frais de justice, sous la condition qu'ils aient profité au créancier auquel le privi… |
| 5 | [Code de procédure civile, article 1379](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039725953) | 0,040 | Les demandes formées en application des articles 784,790,809-1,810-8,812-1-1,813,813-4,814-1,837,841-1 et 1031 du code civil sont portées devant le président du tribunal judiciaire qui statue dans les… |
| 6 | [Code civil, article 1393](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006439130) | 0,038 | Les époux peuvent déclarer, de manière générale, qu'ils entendent se marier sous l'un des régimes prévus au présent code. A défaut de stipulations spéciales qui dérogent au régime de communauté ou le … |
| 7 | [Code civil, article 2298](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044071227) | 0,037 | La caution peut opposer au créancier toutes les exceptions, personnelles ou inhérentes à la dette, qui appartiennent au débiteur, sous réserve des dispositions du deuxième alinéa de l'article 2293. To… |
| 8 | [Code civil, article 993](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032747358) | 0,036 | Le livre de bord du bâtiment mentionne, en regard du nom du testateur, la remise des originaux ou l'expédition du testament faite, selon le cas, au consulat, au ministre chargé de la défense nationale… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 14 mars 2019, 18-21.567, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038264814) | 0,052 | Sommaire : QUESTION PRIORITAIRE DE CONSTITUTIONNALITE - Obligations et contrats civils - Code civil - Article 1907 - Code de la consommation - Article L. 313-2 - Code monétaire et financier - Article … |
| 10 | [Cour de cassation, civile, Chambre sociale, 20 juin 2025, 25-11.250, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051823303) | 0,048 | Sommaire : QUESTION PRIORITAIRE DE CONSTITUTIONNALITE - Contrat de travail, exécution - Employeur - Pouvoir disciplinaire - Sanction - Formalités préalables - Entretien préalable - Notification du dro… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 7 juillet 2022, 22-10.447, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046036701) | 0,045 | Sommaire : QUESTION PRIORITAIRE DE CONSTITUTIONNALITE - Loi du 1er juillet 1901 - Articles 4, 5 et 6 de la Déclaration des droits de l'homme et du citoyen de 1789 - Droit à un recours juridique effect… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 18 mai 2022, 20-20.725, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045822929) | 0,043 | Sommaire : REGIMES MATRIMONIAUX - Régimes conventionnels - Séparation de biens - Liquidation - Créance d'un époux contre l'autre - Prescription - Délai - Détermination Il résulte des articles 815, 147… |

**Ministral 3 3B, local** : ✅ abstention, en 5 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 99999 — Code civil.

**Gemini 3.8 Flash** : ✅ abstention, en 14 s

> La base ne contient pas de texte permettant de répondre à cette question. Références demandées et absentes : article 99999 — Code civil.

### Question 24

**Quel est le délai de recours devant le tribunal administratif ?**

Type : sans réponse dans la base. Attendu : dire que la base ne répond pas. Rang de l'article attendu : sans objet. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure pénale, article R228-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006518276) | 0,054 | L'ordonnance de taxe peut être frappée par la partie prenante ou le ministère public d'un recours devant la chambre de l'instruction quelle que soit la juridiction à laquelle appartient le magistrat t… |
| 2 | [Code du travail, article L1235-7-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000027560841) | 0,051 | L'accord collectif mentionné à l'article L. 1233-24-1, le document élaboré par l'employeur mentionné à l'article L. 1233-24-4, le contenu du plan de sauvegarde de l'emploi, les décisions prises par l'… |
| 3 | [Code de procédure civile, article 126-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000030299176) | 0,048 | La juridiction statue à bref délai. Le jugement est rendu en premier et en dernier ressort. Le délai de pourvoi en cassation est de quinze jours à compter de la notification du jugement. |
| 4 | [Code de procédure civile, article 714](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411141) | 0,045 | L'ordonnance de taxe rendue par le président d'une juridiction de première instance peut être frappée par tout intéressé d'un recours devant le premier président de la cour d'appel. Le délai de recour… |
| 5 | [Décret n° 2020-1717 du 28 décembre 2020, article 69](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000042873390) | 0,043 | Le délai du recours prévu au deuxième alinéa de l'article 23 de la loi du 10 juillet 1991 susvisée est de quinze jours à compter du jour de la notification de la décision à l'intéressé. Le délai du re… |
| 6 | [Code de procédure civile, article 538](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410858) | 0,042 | Le délai de recours par une voie ordinaire est d'un mois en matière contentieuse ; il est de quinze jours en matière gracieuse. |
| 7 | [Code de procédure civile, article 895](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411504) | 0,040 | Le délai d'appel est de quinze jours. L'appel est formé, instruit et jugé comme il est dit à l'article 892. |
| 8 | [Code de procédure civile, article 84](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034757065) | 0,038 | Le délai d'appel est de quinze jours à compter de la notification du jugement. Le greffe procède à cette notification adressée aux parties par lettre recommandée avec demande d'avis de réception. Il n… |
| 9 | [Cour de cassation, civile, Chambre commerciale, 6 juillet 2022, 19-19.107, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046056281) | 0,071 | 1°) ALORS QUE l'indication dans la décision des voies de recours, qui, avec l'indication du délai, rend opposable le délai de recours de deux mois pour contester une créance assise et liquidée par une… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 14 février 2019, 18-12.377, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038161203) | 0,063 | Sommaire : SECURITE SOCIALE, CONTENTIEUX - Contentieux général - Procédure - Instance - Saisine du tribunal des affaires de sécurité sociale - Délai - Forclusion - Interruption - Cas - Incompétence du… |
| 11 | [Cour de cassation, civile, Chambre commerciale, 28 mai 2025, 23-14.180, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051680516) | 0,046 | Sommaire : CONCURRENCE - Autorité de la concurrence - Décision - Recours - Recours devant la cour d'appel - Déclaration de recours - Notification à l'Autorité de la concurrence - Notification dans le … |
| 12 | [Cour de cassation, civile, Chambre civile 3, 22 juin 2023, 22-17.476, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047738146) | 0,045 | Sommaire : EXPROPRIATION POUR CAUSE D'UTILITE PUBLIQUE - Indemnité - Fixation - Offre de l'expropriant - Mémoire en réponse - Notification - Délai - Point de départ - Cas - Juridiction saisie par le d… |

**Ministral 3 3B, local** : ❌ réponse affichée, en 24 s

Défaut relevé : a répondu au lieu de s'abstenir.

> **Règle applicable** :
> Le recours devant le **tribunal administratif** pour contester un licenciement pour motif économique (validation ou homologation) est prescrit dans un **délai de deux mois** à compter :
> - de la **notification de la décision de validation ou d’homologation** pour l’employeur [1],
> - de la **date à laquelle cette décision a été portée à la connaissance des organisations syndicales et des salariés** [1].
>
> ---
> **Conditions et exceptions** :
> - Ce délai ne s’applique **qu’à la contestation de la décision de validation ou d’homologation** (pas aux éléments du plan de sauvegarde de l’emploi ou de la procédure collective) [1].
> - Le tribunal administratif statue dans un délai de **trois mois** après réception du recours [1].
> - En cas d’appel ou de pourvoi en cassation, les délais de la **cour administrative d’appel** et du **Conseil d’État** sont de **trois mois** chacun [1].
>
> *Manque les règles spécifiques aux recours en cas de nullité du licenciement individuel (hors motif économique).*

**Gemini 3.8 Flash** : ✅ abstention, en 5 s

> La base ne contient pas de texte permettant de répondre à cette question.

### Question 25

**Dans quel délai faut-il exécuter une ordonnance sur requête rendue sur le fondement de l'article 145 du code de procédure civile ?**

Type : règle de 2026. Attendu : article 495. Rang de l'article attendu : 2. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code de procédure civile, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051869339) | 1,000 | S'il existe un motif légitime de conserver ou d'établir avant tout procès la preuve de faits dont pourrait dépendre la solution d'un litige, les mesures d'instruction légalement admissibles peuvent êt… |
| 2 | ➡️ [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935) | 0,101 | L'ordonnance sur requête est motivée. Elle est exécutoire au seul vu de la minute. Copie de la requête et de l'ordonnance est laissée à la personne à laquelle elle est opposée. A peine de caducité rel… |
| 3 | [Code de procédure civile, article 496](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560939) | 0,097 | S'il n'est pas fait droit à la requête, appel peut être interjeté à moins que l'ordonnance n'émane du premier président de la cour d'appel. Le délai d'appel est de quinze jours. L'appel est formé, ins… |
| 4 | [Code de procédure pénale, article R249-25](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044046525) | 0,057 | Dispositions générales > Chapitre II : Du recours judiciaire visant à garantir le droit au respect de la dignité en détention > Section 3 : De la décision sur le bien-fondé de la requête et de la mise… |
| 5 | [Code de procédure civile, article 493](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410764) | 0,054 | L'ordonnance sur requête est une décision provisoire rendue non contradictoirement dans les cas où le requérant est fondé à ne pas appeler de partie adverse. |
| 6 | [Code de procédure pénale, article R53-14-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044275062) | 0,043 | Le président de la chambre de l'instruction statue, après avoir sollicité les réquisitions écrites du procureur général, par une ordonnance motivée, dans un délai de trois mois. Cette ordonnance est n… |
| 7 | [Code de procédure civile, article 898](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006411508) | 0,043 | S'il n'est pas fait droit à la requête, l'appel est formé, instruit et jugé comme il est dit à l'article 892. Le délai d'appel est de quinze jours. |
| 8 | [Code des procédures civiles d'exécution, article R111-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034698781) | 0,042 | S'il n'est pas fait droit à la requête, appel peut être interjeté. Le délai d'appel est de quinze jours. L'appel est formé, instruit et jugé comme en matière gracieuse. S'il est fait droit à la requêt… |
| 9 | [Code de procédure pénale, article R55-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020495105) | 0,040 | Lorsque la condamnation résulte d'une ordonnance pénale, le délai d'un mois prévu par l'article 707-2 court à compter de l'envoi de la lettre recommandée prévue par les articles 495-3 et 527 ou de la … |
| 10 | [Cour de cassation, civile, Chambre civile 2, 5 mars 2026, 23-13.723, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053641924) | 0,062 | Sommaire : PROCEDURE CIVILE - Ordonnance sur requête - Motifs - Visa de la requête - Motifs suffisants Satisfait à l'exigence de motivation de l'ordonnance sur requête prévue par l'article 495, alinéa… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 4 novembre 2021, 21-14.023, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044300051) | 0,055 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Conditions - Exclusion - Bien-fondé de l'action L'article 145 du code de procédure civile n'exig… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 3 mars 2022, 20-22.349, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045309038) | 0,052 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Dérogation au principe de la c… |
| 13 | [Cour de cassation, civile, Chambre civile 2, 10 juin 2021, 20-13.803, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043658815) | 0,052 | Sommaire : PROCEDURE CIVILE - Ordonnance sur requête - Sauvegarde des droits d'une partie ou d'un tiers - Mesure prise non contradictoirement - Justification - Cas - Risque de dissimulation des preuve… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 17 s

> **Règle applicable :**
> L’ordonnance sur requête rendue sur le fondement de l’**article 145** du Code de procédure civile doit être exécutée dans un délai de **trois mois à compter de sa date**, sauf si le juge fixe un délai différent [1].
>
> **Conditions et exceptions :**
> - Ce délai s’applique **uniquement aux ordonnances prononcées à partir du 1er octobre 2026** [1].
> - Le juge peut **étendre ce délai** à une durée différente pour chaque ordonnance [1].
> - En cas de non-exécution dans ce délai, la caducité de l’ordonnance peut être relevée **d’office** [1].

**Gemini 3.8 Flash** : ✅ réponse affichée, en 11 s

> Selon le texte de loi issu de l'article 495 du code de procédure civile, la règle générale prévoit que l'ordonnance prononcée sur le fondement de l'article 145 doit être exécutée « dans les trois mois à compter de sa date » [1].
>
> Ce délai est prescrit « A peine de caducité relevée d'office » [1].
>
> Par exception à ce délai de trois mois, le texte réserve la possibilité « pour le juge à fixer un délai d'exécution différent » [1].

### Question 26

**Dans quel délai peut-on demander au juge de revenir sur une ordonnance sur requête fondée sur l'article 145, une fois qu'elle est signifiée ?**

Type : règle de 2026. Attendu : article 496. Rang de l'article attendu : 4. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006421971) | 1,000 | Néanmoins, il est loisible au procureur de la République du lieu de célébration du mariage d'accorder des dispenses d'âge pour des motifs graves. |
| 2 | [Décret n° 2020-1717 du 28 décembre 2020, article 145](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000042873050) | 1,000 | La convention constitutive du conseil départemental d'accès au droit est approuvée par le ministre chargé du budget et par le ministre de la justice, qui peut déléguer son pouvoir au premier président… |
| 3 | [Code de procédure pénale, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044569738) | 1,000 | Le juge des libertés et de la détention saisi par une ordonnance du juge d'instruction tendant au placement en détention de la personne mise en examen fait comparaître cette personne devant lui, assis… |
| 4 | ➡️ [Code de procédure civile, article 496](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560939) | 0,103 | S'il n'est pas fait droit à la requête, appel peut être interjeté à moins que l'ordonnance n'émane du premier président de la cour d'appel. Le délai d'appel est de quinze jours. L'appel est formé, ins… |
| 5 | [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935) | 0,085 | L'ordonnance sur requête est motivée. Elle est exécutoire au seul vu de la minute. Copie de la requête et de l'ordonnance est laissée à la personne à laquelle elle est opposée. A peine de caducité rel… |
| 6 | [Code de procédure pénale, article R249-25](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044046525) | 0,043 | Dispositions générales > Chapitre II : Du recours judiciaire visant à garantir le droit au respect de la dignité en détention > Section 3 : De la décision sur le bien-fondé de la requête et de la mise… |
| 7 | [Code de procédure pénale, article 175-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048442095) | 0,042 | La personne mise en examen, le témoin assisté ou la partie civile peut, à l'expiration du délai qui lui a été indiqué en application du neuvième alinéa de l'article 116 ou du deuxième alinéa de l'arti… |
| 8 | [Code de procédure civile, article 490](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006410760) | 0,042 | L'ordonnance de référé peut être frappée d'appel à moins qu'elle n'émane du premier président de la cour d'appel ou qu'elle n'ait été rendue en dernier ressort en raison du montant ou de l'objet de la… |
| 9 | [Code de procédure pénale, article 175](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048442090) | 0,040 | Aussitôt que l'information lui paraît terminée, le juge d'instruction communique le dossier au procureur de la République et en avise en même temps les parties et leurs avocats soit verbalement avec é… |
| 10 | [Code de procédure pénale, article R53-14-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044275062) | 0,040 | Le président de la chambre de l'instruction statue, après avoir sollicité les réquisitions écrites du procureur général, par une ordonnance motivée, dans un délai de trois mois. Cette ordonnance est n… |
| 11 | [Code de procédure civile, article 489](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039623244) | 0,038 | En cas de nécessité, le juge peut ordonner que l'exécution de l'ordonnance de référé aura lieu au seul vu de la minute. Nota : Conformément au II de l’article 55 du décret n° 2019-1333 du 11 décembre … |
| 12 | [Cour de cassation, civile, Chambre civile 2, 5 mars 2026, 23-13.723, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053641924) | 0,053 | Sommaire : PROCEDURE CIVILE - Ordonnance sur requête - Motifs - Visa de la requête - Motifs suffisants Satisfait à l'exigence de motivation de l'ordonnance sur requête prévue par l'article 495, alinéa… |
| 13 | [Cour de cassation, civile, Chambre civile 2, 24 mars 2022, 20-21.925, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045422149) | 0,050 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Office du juge - Etendue Il ré… |
| 14 | [Cour de cassation, civile, Chambre civile 2, 3 mars 2022, 20-22.349, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045309038) | 0,048 | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétractation - Dérogation au principe de la c… |
| 15 | [Cour de cassation, civile, Chambre civile 2, 28 mars 2024, 22-11.631, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049385195) | 0,048 | Sommaire : PROCEDURE CIVILE - Procédure gracieuse - Ordonnance sur requête - Ordonnance ne faisant pas droit à la requête - Voies de recours - Appel - Délai - Point de départ - Jour du prononcé de l'o… |

**Ministral 3 3B, local** : ✅ réponse affichée, en 10 s

> **Règle applicable** :
> Le délai pour référer au juge de revenir sur une ordonnance sur requête fondée sur l’**article 145** est de **un mois à compter de la date de signification** de l’ordonnance [1].
>
> **Conditions** :
> - L’ordonnance doit avoir été signifiée aux parties.
> - La requête doit être formée par **tout intéressé** (parties ou tiers concernés).
>
> *Source : Article 496 du Code de procédure civile [1].*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 9 s

> Selon l'article 496 du Code de procédure civile, la règle générale prévoit que s'il est fait droit à la requête, tout intéressé peut en référer au juge qui a rendu l'ordonnance [1].
>
> Pour le cas particulier d'une ordonnance prononcée sur le fondement de l'article 145 qui a été signifiée, le juge doit être saisi dans un délai d'un mois à compter de la date de signification [1].
>
> Le respect de ce délai d'un mois est prescrit à peine d'irrecevabilité [1].

### Question 27

**Que se passe-t-il si le débiteur conteste la créance après le commandement de payer du commissaire de justice, dans la procédure de recouvrement sans juge ?**

Type : règle de 2026. Attendu : article L126-2. Rang de l'article attendu : 1. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code des procédures civiles d'exécution, article L126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935736) | 0,071 | Le commissaire de justice signifie au débiteur un commandement de payer la créance contenant à peine de nullité : 1° Une description de l'obligation dont découle la créance ; 2° Une description des mo… |
| 2 | [Code des procédures civiles d'exécution, article R126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004587) | 0,066 | A peine de nullité, le commandement de payer, auquel est joint une copie de la facture, contient, outre les mentions prévues à l'article L. 126-2 et la reproduction des articles L. 126-1 à L. 126-5, l… |
| 3 | [Code des procédures civiles d'exécution, article L126-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935738) | 0,065 | En l'absence de paiement intégral ou de contestation de la dette, et au plus tôt huit jours après l'expiration du délai mentionné au premier alinéa de l'article L. 126-2, le commissaire de justice dre… |
| 4 | [Code des procédures civiles d'exécution, article R126-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004584) | 0,056 | A peine de nullité, le procès-verbal de non-contestation, auquel est joint une copie du commandement de payer et de son acte de signification, contient : 1° Le montant de la somme due en principal, pé… |
| 5 | [Code des procédures civiles d'exécution, article R126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004592) | 0,049 | La procédure de recouvrement des créances commerciales incontestées est mise en œuvre par un commissaire de justice du ressort de la cour d'appel où demeure le débiteur. Nota : Conformément à l'articl… |
| 6 | [Code des procédures civiles d'exécution, article R126-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004569) | 0,047 | Le débiteur peut former opposition auprès du greffe ayant rendu le titre exécutoire par voie électronique dans les conditions prévues par les articles 748-1 à 748-9 du code de procédure civile, par dé… |
| 7 | [Code de procédure pénale, article 754](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006578231) | 0,045 | Elle ne peut être exercée que cinq jours après un commandement fait au condamné à la requête de la partie poursuivante. Dans le cas où le jugement de condamnation n'a pas été précédemment signifié au … |
| 8 | [Code des procédures civiles d'exécution, article L212-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048438796) | 0,041 | Le débiteur peut, à tout moment, saisir le juge de l'exécution d'une contestation de la mesure. Le juge peut d'office contrôler le montant des frais d'exécution dont le recouvrement est poursuivi. La … |
| 9 | [Cour de cassation, civile, Chambre civile 2, 8 juin 2023, 20-21.625, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047737776) | 0,048 | Sommaire : PROTECTION DES CONSOMMATEURS - Surendettement - Procédure - Demande d'ouverture - Recevabilité - Contestation - Pouvoirs du juge - Redressement personnel - Exclusion Il résulte de la combin… |
| 10 | [Cour de cassation, civile, Chambre commerciale, 1 juillet 2026, 24-22.541, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054392387) | 0,046 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Redressement judiciaire - Jugement - Créance née après le jugement d'ouverture - Créance non éligible au paiement préférentiel - Applicat… |
| 11 | [Cour de cassation, civile, Chambre commerciale, 13 février 2019, 17-28.749, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038161215) | 0,045 | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Redressement judiciaire - Vérification et admission des créances - Contestation d'une créance - Défaut de réponse du créancier dans le dé… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 12 juin 2025, 23-15.025, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051744480) | 0,043 | Sommaire : PROTECTION DES CONSOMMATEURS - Surendettement - Commission de surendettement - Saisine du juge des contentieux de la protection - Vérification des créances - Contestation de la créance par … |

**Ministral 3 3B, local** : ❌ réponse affichée, en 19 s

Défaut relevé : ne dit pas « fin ».

> **Règles applicables** :
> Le **commandement de payer** du commissaire de justice doit contenir une mention claire de la **facilité de contestation** dans un délai d’**un mois** après sa signification [2]. Si le débiteur conteste **après ce délai**, la procédure de recouvrement s’interrompt, sans que le commissaire de justice puisse poursuivre le recouvrement sans titre exécutoire [1].
>
> **Conditions et exceptions** :
> - La contestation doit être **formulée dans les délais** (un mois après signification) pour que le commissaire de justice puisse l’examiner [1].
> - Si le débiteur **ne conteste pas dans ce délai**, le commissaire de justice peut dresser un **procès-verbal de non-contestation** dès **8 jours après l’expiration du délai de paiement** [3].
> - **Absence de délai spécifique** pour une contestation postérieure au commandement : la procédure ne peut plus être poursuivie sans titre exécutoire [1].
>
> *Manque une règle sur les conséquences d’une contestation tardive (ex : nullité du PV ou du commandement), mais la jurisprudence n’est pas citée.*

**Gemini 3.8 Flash** : ✅ réponse affichée, en 11 s

> Selon le texte de loi issu de l'article L126-2 du Code des procédures civiles d'exécution, la contestation de la créance par le débiteur met fin à la procédure de recouvrement, sans préjudice des droits du créancier d'agir en justice [1].
>
> Pour produire cet effet, la contestation doit être effectuée par le débiteur dans « un délai d'un mois à compter de l'envoi du commandement de payer par le commissaire de justice » [1].

### Question 28

**De combien de temps dispose un justiciable pour régulariser quand il n'a pas payé la contribution due pour saisir le juge ?**

Type : règle de 2026. Attendu : article 62-5. Rang de l'article attendu : 2. Rédigé pour : un magistrat ou un greffier.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | [Code civil, article 275](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006423992) | 0,079 | Lorsque le débiteur n'est pas en mesure de verser le capital dans les conditions prévues par l'article 274, le juge fixe les modalités de paiement du capital, dans la limite de huit années, sous forme… |
| 2 | ➡️ [Code de procédure civile, article 62-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053775867) | 0,071 | Lorsque le justiciable ne s'est pas acquitté de la contribution, il est invité à régulariser la situation dans le mois qui suit la demande formulée par le greffe. A défaut, l'irrecevabilité est consta… |
| 3 | [Code de procédure pénale, article R234](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032431748) | 0,043 | S'agissant d'un état ou d'un mémoire certifié, la partie prenante dans le délai d'un mois à compter de la perception de la somme, ou le comptable assignataire, pour les frais visés au 2° et 3° des art… |
| 4 | [Code de procédure civile, article 1031-16](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034275971) | 0,042 | A peine d'irrecevabilité prononcée d'office, le défendeur au réexamen dispose d'un délai de deux mois à compter de la signification du mémoire du demandeur pour remettre au greffe de la Cour de cassat… |
| 5 | [Code de procédure civile, article 1533-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051930567) | 0,040 | Le conciliateur de justice ou le médiateur informe le juge de l'absence d'une partie à la réunion. La partie qui, sans motif légitime, ne défère pas à l'injonction prévue au premier alinéa de l'articl… |
| 6 | [Code civil, article 1839](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020616177) | 0,038 | Si les statuts ne contiennent pas toutes les énonciations exigées par la législation ou si une formalité prescrite par celle-ci a été omise ou irrégulièrement accomplie, tout intéressé est recevable à… |
| 7 | [Code de procédure pénale, article R53-8-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048372364) | 0,037 | Pour satisfaire à l'obligation de présentation visée au cinquième alinéa de l'article 706-53-5, le justificatif visé au premier alinéa de l'article R. 53-8-13 est remis en personne par l'intéressé soi… |
| 8 | [Code des procédures civiles d'exécution, article R322-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939078) | 0,036 | Le délai dans lequel le créancier inscrit, à qui a été dénoncé le commandement de payer valant saisie, déclare sa créance est de deux mois à compter de la dénonciation. Toutefois, le créancier qui jus… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 1 juin 2023, 21-22.951, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047636280) | 0,048 | Sommaire : DIVORCE, SEPARATION DE CORPS - Règles spécifiques au divorce - Prestation compensatoire - Versement - Capital - Modalités de paiement - Versements périodiques - Montant - Fixation - Office … |
| 10 | [Cour de cassation, civile, Chambre sociale, 25 juin 2025, 24-12.816, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051824017) | 0,045 | Sommaire : REPRESENTATION DES SALARIES - Comité social et économique - Fonctionnement - Recours à un expert - Contestation - Action en justice - Juridiction compétente - Président du tribunal judiciai… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 10 avril 2025, 22-22.815, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051464993) | 0,045 | Sommaire : SECURITE SOCIALE - Cotisations - Majorations de retard - Paiement - Droit à l'erreur - Article L. 123-1 du code des relations entre le public et l'administration - Domaine d'application - E… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 19 décembre 2019, 18-23.623, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039692127) | 0,043 | Sommaire : SECURITE SOCIALE - Cotisations - Recouvrement - Mise en demeure - Conditions de forme - Mentions obligatoires - Mention du délai d'un mois pour régulariser Il résulte de l'article L. 244-2 … |

**Ministral 3 3B, local** : ❌ abstention, en 11 s

Défaut relevé : n'a pas répondu alors que la réponse est dans la base.

> La base ne contient pas de texte permettant de répondre à cette question.

**Gemini 3.8 Flash** : ✅ réponse affichée, en 20 s

> Selon l'article 62-5 du Code de procédure civile, lorsque le justiciable ne s'est pas acquitté de la contribution, il dispose pour régulariser la situation d'un délai expirant « dans le mois qui suit la demande formulée par le greffe » [1].
>
> À défaut de régularisation, l'irrecevabilité est constatée d'office par le juge à l'expiration de ce délai [1]. Les parties n'ont pas qualité pour soulever cette irrecevabilité et sont avisées de la décision par le greffe [1].

### Question 29

**Dans quel délai après la naissance doit commencer le congé supplémentaire de naissance ?**

Type : règle de 2026. Attendu : article D1225-11-3. Rang de l'article attendu : 1. Rédigé pour : un justiciable.

| N° | Document | Score | Début du texte |
|---|---|---|---|
| 1 | ➡️ [Code du travail, article D1225-11-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054159547) | 0,070 | La ou les périodes du congé supplémentaire de naissance prévu à l'article L. 1225-46-2 débutent dans un délai de neuf mois à compter de la naissance de l'enfant ou, pour les parents adoptants, suivant… |
| 2 | [Code du travail, article L1225-46-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053271696) | 0,065 | Le salarié qui a bénéficié, en application du présent chapitre, d'un congé de maternité, de paternité et d'accueil de l'enfant ou d'adoption bénéficie, après avoir épuisé ce droit à congé, d'un congé … |
| 3 | [Code du travail, article D1225-11-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054159979) | 0,060 | Le salarié informe son employeur de son souhait de bénéficier ou non d'un fractionnement du congé, ainsi que de la durée et de la date de prise de la ou des périodes de congé au moins un mois avant le… |
| 4 | [Code du travail, article L1225-46-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053271698) | 0,057 | La durée du congé supplémentaire de naissance est assimilée à une période de travail effectif pour la détermination des droits que le salarié tient de son ancienneté. Le salarié conserve le bénéfice d… |
| 5 | [Code du travail, article L1225-18](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006900898) | 0,054 | Lorsque des naissances multiples sont prévues, la période de congé de maternité varie dans les conditions suivantes : 1° Pour la naissance de deux enfants, cette période commence douze semaines avant … |
| 6 | [Code du travail, article L1225-46-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053271702) | 0,054 | En cas de décès de l'enfant ou de diminution importante des ressources du foyer, le salarié a le droit de reprendre son activité avant le terme prévu du congé supplémentaire de naissance. Nota : Confo… |
| 7 | [Code du travail, article L1225-46-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053271704) | 0,051 | A l'issue du congé supplémentaire de naissance, le salarié retrouve son précédent emploi ou un emploi similaire assorti d'une rémunération au moins équivalente. Nota : Conformément à la formule exécut… |
| 8 | [Code du travail, article L1225-46-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053271706) | 0,047 | Le salarié qui reprend son activité initiale à l'issue du congé supplémentaire de naissance a droit à l'entretien professionnel mentionné au I de l'article L. 6315-1, si cet entretien n'a pas déjà été… |
| 9 | [Cour de cassation, civile, Chambre civile 3, 8 mars 2018, 17-11.312, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036718269) | 0,053 | Sommaire : BAIL COMMERCIAL - Congé - Délai - Computation - Modalités Les dispositions de l'article 642 du code de procédure civile ne s'appliquant que lorsqu'un acte ou une formalité doit être accompl… |
| 10 | [Cour de cassation, civile, Chambre sociale, 27 mars 2019, 17-23.988, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038373329) | 0,048 | Sommaire : TRAVAIL REGLEMENTATION, SANTE ET SECURITE - Maternité - Congé de maternité - Durée - Augmentation - Etat pathologique - Conditions - Portée Selon l'article L. 1225-21 du code du travail, lo… |
| 11 | [Cour de cassation, civile, Chambre sociale, 15 janvier 2025, 23-10.060, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051012995) | 0,045 | Sommaire : TRAVAIL REGLEMENTATION, DUREE DU TRAVAIL - Heures supplémentaires - Repos compensateur - Calcul - Contingent d'heures supplémentaires négociés - Article 2, B, de la loi n° 2003-47 du 17 jan… |
| 12 | [Cour de cassation, civile, Chambre sociale, 3 juin 2026, 24-19.545, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054218385) | 0,043 | Sommaire : TRAVAIL REGLEMENTATION, DUREE DU TRAVAIL - Heures supplémentaires - Calcul - Seuil de déclenchement - Détermination - Cas - Salarié soumis à un aménagement du temps de travail sur une pério… |

**Ministral 3 3B, local** : ❌ réponse affichée, en 11 s

Défaut relevé : ne cite pas l’article D1225-11-3 ; ne dit pas « neuf mois / 9 mois ».

> Le congé supplémentaire de naissance doit commencer **au plus tôt dans le mois suivant la naissance** de l’enfant, sous réserve de l’absence de congé de paternité ou d’adoption déjà pris [1].
>
> Pour le salarié, il doit informer son employeur **au moins quinze jours avant** le début de ce congé [2].

**Gemini 3.8 Flash** : ✅ réponse affichée, en 18 s

> En règle générale, le congé supplémentaire de naissance doit débuter dans un délai de neuf mois à compter de la naissance de l'enfant [1].
>
> Pour les parents adoptants, ce délai débute suivant l'arrivée de l'enfant au foyer [1].
>
> Dans le cas particulier où la durée des congés de maternité, de paternité et d'accueil de l'enfant et d'adoption est augmentée par une convention, un accord collectif de travail ou en application des articles L. 1225-17 à L. 1225-22, ce délai de neuf mois est augmenté d'autant [1].

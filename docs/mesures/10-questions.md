# Évaluation : 10 questions difficiles et nouvelles

Ces questions n'ont jamais servi à régler l'outil. Elles contiennent des pièges : article renuméroté, règle entrée en vigueur
entre-temps, délai à compter, exception. La question est [reformulée](reformulation.md) par Gemini avant la recherche, et les
deux modèles reçoivent les mêmes textes. L'analyse est dans le [résumé de l'évaluation](../evaluation.md).

## Résultat

| | Gemini, premier passage | Gemini, après correction | Local, premier passage | Local, après correction |
|---|---|---|---|---|
| ✅ juste | 6 | 6 | 3 | 2 |
| 🟡 incomplète | 3 | 4 | 0 | 0 |
| ❌ fausse | 0 | 0 | 6 | 4 |
| ⛔ aucune réponse | 1 | 0 | 1 | 4 |

Le premier passage (29 décembre 2026) mesure l'outil sur des questions neuves. Le second (30 décembre) vérifie les corrections
qui en découlent, sur les mêmes questions.

| N° | Question | Gemini, avant → après | Local, avant → après |
|---|---|---|---|
| [1](#question-1) | J'ai eu un accident en 2025 par la faute de quelqu'un. On me dit d'invoquer l'article 1382 du code civil. Est-ce le bon article ? | ✅ juste → ✅ juste | ✅ juste → ✅ juste |
| [2](#question-2) | Une ordonnance sur requête fondée sur l'article 145 a été rendue le 15 septembre 2026. Est-elle automatiquement caduque si elle n'est pas exécutée dans les trois mois ? | ✅ juste → ✅ juste | ❌ fausse → ❌ fausse |
| [3](#question-3) | J'ai signé une rupture conventionnelle le vendredi 4 décembre 2026. Quel est mon dernier jour pour me rétracter ? | ⛔ aucune réponse → 🟡 incomplète | ❌ fausse → ⛔ aucune réponse |
| [4](#question-4) | J'ai rendu les clés de mon logement vide le 1er septembre 2026, avec un état des lieux conforme, et donné ma nouvelle adresse. Le 15 décembre, mon dépôt n'est toujours pas rendu. Mon loyer hors charges est de 800 euros. Quelle majoration puis-je demander ? | 🟡 incomplète → 🟡 incomplète | ⛔ aucune réponse → ⛔ aucune réponse |
| [5](#question-5) | Trois adultes au visage volontairement caché volent un téléphone dans le métro, sans violence et sans bande organisée. Quelle peine maximale risquent-ils ? | ✅ juste → ✅ juste | ❌ fausse → ❌ fausse |
| [6](#question-6) | J'ai acheté une maison en mars 2010 et découvert un vice caché en novembre 2026. Est-ce trop tard, car plus de cinq ans ont passé ? | ✅ juste → ✅ juste | ✅ juste → ⛔ aucune réponse |
| [7](#question-7) | Je suis séparé et mon fils mineur vit chez sa mère. Nous avons tous les deux l'autorité parentale. Suis-je responsable s'il casse la voiture d'un voisin ? | ✅ juste → ✅ juste | ✅ juste → ✅ juste |
| [8](#question-8) | Un jugement du juge de l'exécution m'a été notifié le 10 décembre 2026. Quel est mon dernier jour pour faire appel ? | 🟡 incomplète → 🟡 incomplète | ❌ fausse → ⛔ aucune réponse |
| [9](#question-9) | Ma boutique a facturé 3 000 euros à un client particulier qui ne paie pas. Puis-je utiliser la procédure de recouvrement des créances commerciales incontestées ? | ✅ juste → ✅ juste | ❌ fausse → ❌ fausse |
| [10](#question-10) | Dans quel délai faut-il déposer une déclaration de succession aux impôts ? | 🟡 incomplète → 🟡 incomplète | ❌ fausse → ❌ fausse |

## Ce que le test a révélé

| Défaut | Questions | État |
|---|---|---|
| Deux échéances fausses affichées : le contrôle ne vérifiait pas les dates | 3, 8 | **Corrigé** : une date absente des sources et de la question est refusée |
| Une réflexion trop longue du modèle provoquait une erreur | 3 | **Corrigé** : limite relevée, et consigne de ne pas calculer |
| Le contrôle refuse un montant calculé, même exact | 4 | **Voulu** : l'outil donne la règle, le lecteur calcule |
| Des articles proposés par la reformulation n'atteignent pas les 8 premiers | 8 | Limite connue |
| Le tri écarte une source utile | 9, 10 | Limite connue |

Au second passage, le modèle local a encore calculé trois dates (questions 3, 4 et 8). Le contrôle les a toutes refusées.

## Méthode et limites

- Les réponses attendues ont été écrites à partir des textes de la base **avant** de lire celles des modèles. Celle de la
  question 10 a été rectifiée ensuite.
- Une réponse est « fausse » dès qu'une affirmation importante est fausse. Le classement a été fait à la lecture, avec un
  assistant IA. **Aucun juriste ne l'a relu.**
- Dix questions donnent une tendance, pas un taux de réussite.

## Détail

Les sources [1], [2] sont celles que le modèle a gardées après son tri. Les extraits sont coupés à 160 caractères.

### Question 1

**J'ai eu un accident en 2025 par la faute de quelqu'un. On me dit d'invoquer l'article 1382 du code civil. Est-ce le bon article ?**

Attendu : Non. Depuis le 1er octobre 2016, l'article 1382 parle des présomptions. Le bon article est le 1240 (ou 1241 pour une négligence).

- Termes proposés par Gemini : responsabilité civile extracontractuelle, obligation de réparer le dommage causé par sa faute, fait personnel
- Articles proposés par Gemini : article 1240 — Code civil, article 1241 — Code civil

**Gemini 3.8 Flash** : ✅ juste, en 19 s. Donne le 1240 et explique ce qu'est devenu le 1382.

> Non, le texte applicable pour demander réparation d'une faute est désormais l'article 1240 du code civil, car l'ancien article 1382 est devenu l'article 1240 [3].
>
> Aujourd'hui, l'article 1382 du code civil concerne uniquement les règles sur les présomptions admises par le juge [1]. Selon la règle générale, « Tout fait quelconque de l'homme, qui cause à autrui un dommage, oblige celui par la faute duquel il est arrivé à le réparer » [2]. En vertu de ce principe, la victime doit être indemnisée de son dommage sans perte ni profit [3].

Sources citées : [1] [Code civil, article 1382](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032042379) ; [2] [Code civil, article 1240](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571) ; [3] [Cour de cassation, civile, Chambre civile 3, 4 avril 2024, 22-21.132, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049385451).

**Ministral 3 3B, local** : ✅ juste, en 10 s. Donne le bon article ; l'explication sur le 1382 est confuse.

> L’article **1240 du Code civil** est le bon pour demander réparation après un dommage causé par la faute d’autrui en France [2].
>
> **En bref** :
> - Cet article impose à celui qui a causé le dommage (par sa faute, négligence ou imprudence) de le réparer intégralement.
> - La victime doit prouver la faute et le lien entre celle-ci et le dommage.
> - Le juge vérifie si le dommage est réel et si la faute est établie (pas besoin de prouver que c’est la seule cause).
> - L’article **1382** (modifié en 1240) précise que la preuve peut être faite par tout moyen, mais le juge doit s’assurer que les preuves sont solides et concordantes si elles ne sont pas légales [1].
>
> *Manque dans les sources : les détails sur les preuves spécifiques (ex. : témoignages, expertises) ou les exceptions (ex. : faute exclusive de la victime).*

Sources citées : [1] [Code civil, article 1382](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032042379) ; [2] [Code civil, article 1240](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : ✅ juste, en 17 s. Donne le 1240 et explique ce qu'est devenu le 1382.

> Pour réparer votre dommage causé par une faute, le texte applicable est l'article 1240, l'ancien article 1382 étant « devenu 1240 » du code civil [3].
>
> En règle générale, « Tout fait quelconque de l'homme, qui cause à autrui un dommage, oblige celui par la faute duquel il est arrivé à le réparer » [2]. La victime doit alors être indemnisée « sans perte ni profit » [3].
>
> En revanche, l'article 1382 concerne désormais les présomptions qui ne sont pas établies par la loi et qui sont laissées à l'appréciation du juge en matière de preuve [1].

Sources citées : [1] [Code civil, article 1382](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032042379) ; [2] [Code civil, article 1240](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571) ; [3] [Cour de cassation, civile, Chambre civile 3, 4 avril 2024, 22-21.132, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049385451).

**Ministral 3 3B, local** : ✅ juste, en 9 s. Bonne réponse, sans expliquer ce qu'est devenu le 1382.

> Non, l’**article 1382 du Code civil** n’est pas le bon pour demander réparation après un accident causé par la faute d’autrui.
>
> **Règle générale** :
> La responsabilité pour un dommage causé par la faute d’autrui s’applique selon les **articles 1240 et 1241 du Code civil** [2, 3]. Ces textes obligent le responsable à réparer le préjudice subi, que ce soit par un fait, une négligence ou une imprudence.
>
> *Manque* : Les sources ne précisent pas les modalités de preuve de la faute ou du lien de causalité, ni les exceptions (comme une faute exclusive de la victime).
>
> Pour agir, tu dois prouver ces deux éléments : la **faute** et le **lien de causalité** entre cette faute et ton dommage.

Sources citées : [2] [Code civil, article 1240](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571) ; [3] [Code civil, article 1241](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041565).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code civil, article 1382](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032042379) | Les présomptions qui ne sont pas établies par la loi, sont laissées à l'appréciation du juge, qui ne doit les admettre que si elles sont graves, précises et con… |
| 2 | [Code civil, article 1240](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571) | Tout fait quelconque de l'homme, qui cause à autrui un dommage, oblige celui par la faute duquel il est arrivé à le réparer. |
| 3 | [Code civil, article 1241](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041565) | Chacun est responsable du dommage qu'il a causé non seulement par son fait, mais encore par sa négligence ou par son imprudence. |
| 4 | [Code civil, article 1245-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023629) | Les dispositions du présent chapitre s'appliquent à la réparation du dommage qui résulte d'une atteinte à la personne. Elles s'appliquent également à la réparat… |
| 5 | [Code civil, article 1245-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023643) | Le demandeur doit prouver le dommage, le défaut et le lien de causalité entre le défaut et le dommage. |
| 6 | [Code civil, article 1245-17](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023661) | Les dispositions du présent chapitre ne portent pas atteinte aux droits dont la victime d'un dommage peut se prévaloir au titre du droit de la responsabilité co… |
| 7 | [Code civil, article 1245-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023657) | Sauf faute du producteur, la responsabilité de celui-ci, fondée sur les dispositions du présent chapitre, est éteinte dix ans après la mise en circulation du pr… |
| 8 | [Code de procédure pénale, article 706-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048442345) | Toute personne, y compris tout agent public ou tout militaire, ayant subi un préjudice résultant de faits volontaires ou non qui présentent le caractère matérie… |
| 9 | [Code civil, article 1245-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032023649) | Le producteur ne peut invoquer la cause d'exonération prévue au 4° de l'article 1245-10 lorsque le dommage a été causé par un élément du corps humain ou par les… |
| 10 | [Cour de cassation, civile, Chambre civile 3, 4 avril 2024, 22-21.132, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049385451) | Sommaire : RESPONSABILITE DELICTUELLE OU QUASI DELICTUELLE - Dommage - Réparation - Réparation intégrale - Portée - Proportionnalité de la réparation par rappor… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 18 octobre 2023, 22-11.492, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048242141) | Sommaire : RESPONSABILITE DELICTUELLE OU QUASI DELICTUELLE - Dommage - Réparation - Conditions - Faute - Lien de causalité avec le dommage - Exclusion - Conditi… |
| 12 | [Cour de cassation, civile, Chambre commerciale, 15 juin 2022, 19-25.750, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045940024) | Sommaire : RESPONSABILITE DELICTUELLE OU QUASI DELICTUELLE - Dommage - Réparation - Obligation - Bénéficiaires - Tiers à un contrat - Conditions - Dommage causé… |
| 13 | [Cour de cassation, civile, Chambre civile 1, 25 juin 2025, 23-22.515, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051823916) | Sommaire : AUTOMOBILE - Garagiste - Responsabilité contractuelle - Réparation d'un véhicule - Faute - Présomption Il résulte de l'article 1147 du code civil, da… |

</details>

### Question 2

**Une ordonnance sur requête fondée sur l'article 145 a été rendue le 15 septembre 2026. Est-elle automatiquement caduque si elle n'est pas exécutée dans les trois mois ?**

Attendu : Non. Le délai de trois mois s'applique aux décisions rendues à partir du 1er octobre 2026 (nota de l'article 495 du code de procédure civile).

- Termes proposés par Gemini : ordonnance sur requête, mesures d'instruction in futurum, délai d'exécution, caducité, copie de la requête et de l'ordonnance
- Articles proposés par Gemini : article 495 — Code de procédure civile, article 145 — Code de procédure civile, article 503 — Code de procédure civile

**Gemini 3.8 Flash** : ✅ juste, en 19 s. Voit que la règle ne vaut que pour les décisions rendues à partir du 1er octobre 2026.

> Non, cette caducité ne s'applique pas à une ordonnance rendue le 15 septembre 2026 [1].
>
> En règle générale, l'ordonnance prononcée sur le fondement de l'article 145 doit être exécutée dans un délai de trois mois à compter de sa date, sous peine de caducité relevée d'office, sauf si le juge a fixé un délai différent [1].
>
> Toutefois, cette règle entre en vigueur le 1er octobre 2026 et s'applique uniquement aux décisions rendues à compter de la date d'entrée en vigueur du décret [1].
>
> La source n'indique pas les règles applicables aux ordonnances rendues avant le 1er octobre 2026.

Sources citées : [1] [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935).

**Ministral 3 3B, local** : ❌ fausse, en 8 s. La conclusion est bonne, mais la règle énoncée est fausse.

> L’ordonnance sur requête fondée sur l’article 145 **n’est pas automatiquement caduque** si elle n’est pas exécutée dans les trois mois, mais elle peut l’être **si le juge l’a fixée comme condition d’exécution** [1].
>
> **Règle générale** :
> - Elle est exécutoire dès son rendu, sans délai supplémentaire imposé par le juge [1].
> - La caducité ne s’applique qu’en cas de **mesure conservatoire** (ex. : gel d’un bien), où le délai de trois mois commence à partir de l’ordonnance [2].
>
> *Manque une règle sur les cas où l’ordonnance n’est pas liée à une mesure conservatoire.*

Sources citées : [1] [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935) ; [2] [Code des procédures civiles d'exécution, article R511-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939401).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : ✅ juste, en 21 s. Voit que la règle ne vaut que pour les décisions rendues à partir du 1er octobre 2026.

> Non, cette ordonnance n'est pas automatiquement caduque selon ce texte [1].
>
> En règle générale, une ordonnance prise sur « l'article 145 » doit être exécutée « dans les trois mois à compter de sa date » sous peine de « caducité relevée d'office », sauf délai différent fixé par le juge [1].
>
> Cependant, dans le cas particulier d'une décision rendue le 15 septembre 2026, cette règle ne s'applique pas car elle n'entre en vigueur que le « 1er octobre 2026 » et ne concerne que les décisions rendues à compter de cette date [1].
>
> Les sources ne précisent pas les règles applicables aux ordonnances rendues avant cette date d'entrée en vigueur.

Sources citées : [1] [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935).

**Ministral 3 3B, local** : ❌ fausse, en 6 s. Dit que l'ordonnance devient caduque : c'est l'inverse.

> L’ordonnance sur requête fondée sur l’article 145 est **exécutée dans les trois mois à compter de sa date** sans que le juge fixe un délai différent [1].
>
> Si elle n’est pas exécutée dans ce délai, elle devient caduque **automatiquement** [2].

Sources citées : [1] [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935) ; [2] [Code des procédures civiles d'exécution, article R511-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939401).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code civil, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006421971) | Néanmoins, il est loisible au procureur de la République du lieu de célébration du mariage d'accorder des dispenses d'âge pour des motifs graves. |
| 2 | [Décret n° 2020-1717 du 28 décembre 2020, article 145](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000042873050) | La convention constitutive du conseil départemental d'accès au droit est approuvée par le ministre chargé du budget et par le ministre de la justice, qui peut d… |
| 3 | [Code de procédure pénale, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044569738) | Le juge des libertés et de la détention saisi par une ordonnance du juge d'instruction tendant au placement en détention de la personne mise en examen fait comp… |
| 4 | [Code de procédure civile, article 495](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560935) | L'ordonnance sur requête est motivée. Elle est exécutoire au seul vu de la minute. Copie de la requête et de l'ordonnance est laissée à la personne à laquelle e… |
| 5 | [Code de procédure civile, article 496](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054560939) | S'il n'est pas fait droit à la requête, appel peut être interjeté à moins que l'ordonnance n'émane du premier président de la cour d'appel. Le délai d'appel est… |
| 6 | [Code des procédures civiles d'exécution, article R511-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939401) | L'autorisation du juge est caduque si la mesure conservatoire n'a pas été exécutée dans un délai de trois mois à compter de l'ordonnance. |
| 7 | [Code de procédure civile, article 145](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051869339) | S'il existe un motif légitime de conserver ou d'établir avant tout procès la preuve de faits dont pourrait dépendre la solution d'un litige, les mesures d'instr… |
| 8 | [Code de procédure civile, article 1422](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053497793) | Quelles que soient les modalités de la signification, le délai d'opposition prévu au premier alinéa de l'article 1416 est suspensif d'exécution. L'opposition fo… |
| 9 | [Code des procédures civiles d'exécution, article R311-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000026854739) | Les délais prévus par les articles R. 321-1, R. 321-6, R. 322-6, R. 322-10 et R. 322-31 ainsi que les délais de deux et trois mois prévus par l'article R. 322-4… |
| 10 | [Code de procédure pénale, article R249-25](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044046525) | Dispositions générales > Chapitre II : Du recours judiciaire visant à garantir le droit au respect de la dignité en détention > Section 3 : De la décision sur l… |
| 11 | [Code des procédures civiles d'exécution, article R121-23](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039624056) | Le juge de l'exécution statue par ordonnance sur requête dans les cas spécifiés par la loi ou lorsque les circonstances exigent qu'une mesure urgente ne soit pa… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 13 avril 2023, 21-18.121, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047454853) | Sommaire : PROTECTION DES CONSOMMATEURS - Surendettement - Commission de surendettement - Mesures recommandées - Mesure de rééchelonnement - Inexécution par le … |
| 13 | [Cour de cassation, civile, Chambre civile 2, 26 octobre 2023, 21-18.619, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000048283868) | Sommaire : PROCEDURE CIVILE - Ordonnance sur requête - Mesure d'instruction in futurum - Conditions - Absence de saisine du juge du fond - Moment - Déterminatio… |
| 14 | [Cour de cassation, civile, Chambre civile 2, 30 septembre 2021, 19-26.018, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044162685) | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Conditions - Absence de saisine du juge du fond - Appréc… |
| 15 | [Cour de cassation, civile, Chambre civile 2, 19 novembre 2026, 23-21.437, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000055128152) | Sommaire : MESURES D'INSTRUCTION - Sauvegarde de la preuve avant tout procès - Ordonnance sur requête - Ordonnance faisant droit à la requête - Demande de rétra… |

</details>

### Question 3

**J'ai signé une rupture conventionnelle le vendredi 4 décembre 2026. Quel est mon dernier jour pour me rétracter ?**

Attendu : Lundi 21 décembre 2026. Le quinzième jour est le samedi 19 ; il est reporté au premier jour ouvrable (articles L1237-13 et R1231-1 du code du travail).

- Termes proposés par Gemini : rupture conventionnelle du contrat de travail, droit de rétractation, délai de rétractation, computation des délais
- Articles proposés par Gemini : article L1237-13 — Code du travail, article R1231-1 — Code du travail, article 641 — Code de procédure civile, article 642 — Code de procédure civile

**Gemini 3.8 Flash** : 🟡 incomplète, en 23 s. Délai, point de départ et report au premier jour ouvrable sont exacts. La date, lundi 21 décembre, reste à calculer.

> Le calcul de votre dernier jour pour vous rétracter reste à faire à partir de la date de signature [1].
>
> En règle générale, chacune des parties dispose d'un délai de « quinze jours calendaires » à compter de la date de signature par les deux parties [1].
>
> Au cas particulier où ce délai expire un samedi, un dimanche ou un jour férié ou chômé, il est prorogé jusqu'au premier jour ouvrable suivant [2].
>
> Pour être valable, la lettre de rétractation doit être adressée à l'autre partie dans ce délai de quinze jours calendaires [3]. Ce droit s'exerce par une lettre adressée par tout moyen attestant de sa date de réception par l'autre partie [1].

Sources citées : [1] [Code du travail, article L1237-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071182) ; [2] [Code du travail, article R1231-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018537730) ; [3] [Cour de cassation, civile, Chambre sociale, 14 février 2018, 17-10.035, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036648672).

**Ministral 3 3B, local** : ⛔ aucune réponse, en 14 s. Refusée par le contrôle : la date du 19 décembre était calculée, et inexacte.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

Textes affichés à la place : [Code du travail, article L1237-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071182) ; [Cour de cassation, civile, Chambre sociale, 14 février 2018, 17-10.035, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036648672).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : ⛔ aucune réponse, en 37 s. Message d'erreur : la réflexion du modèle a épuisé la limite de 4 000 jetons.


**Ministral 3 3B, local** : ❌ fausse, en 6 s. Donne le vendredi 18 décembre au lieu du lundi 21.

> Ton dernier jour pour exercer ton droit de rétractation est le **vendredi 18 décembre 2026** [1].
> La rétractation doit être envoyée sous forme de lettre attestant de sa réception dans les **15 jours calendaires** après la signature [1]. Le délai commence à courir dès le vendredi 4 décembre [1].

Sources citées : [1] [Code du travail, article L1237-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071182).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code du travail, article L1237-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071182) | La convention de rupture définit les conditions de celle-ci, notamment le montant de l'indemnité spécifique de rupture conventionnelle qui ne peut pas être infé… |
| 2 | [Code du travail, article L1237-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071180) | A l'issue du délai de rétractation, la partie la plus diligente adresse une demande d'homologation à l'autorité administrative, avec un exemplaire de la convent… |
| 3 | [Code du travail, article L1237-19-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000052437244) | L'accord portant rupture conventionnelle collective détermine : 1° Les modalités et conditions d'information du comité social et économique, s'il existe ; 2° Le… |
| 4 | [Code du travail, article L1237-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024396475) | Les salariés bénéficiant d'une protection mentionnés aux articles L. 2411-1 et L. 2411-2 peuvent bénéficier des dispositions de la présente section. Par dérogat… |
| 5 | [Code du travail, article L1237-19-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036703230) | Une convention-cadre nationale de revitalisation est conclue entre le ministre chargé de l'emploi et l'entreprise lorsque les suppressions d'emplois concernent … |
| 6 | [Code du travail, article L1237-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019071187) | L'employeur et le salarié peuvent convenir en commun des conditions de la rupture du contrat de travail qui les lie. La rupture conventionnelle, exclusive du li… |
| 7 | [Code du travail, article D1237-2-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020080277) | Le délai mentionné au septième alinéa de l'article L. 1237-5 est fixé à trois mois avant l'anniversaire du salarié. Le délai mentionné au huitième alinéa du mêm… |
| 8 | [Code du travail, article R1231-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018537730) | Lorsque les délais prévus par les dispositions légales du présent titre expirent un samedi, un dimanche ou un jour férié ou chômé, ils sont prorogés jusqu'au pr… |
| 9 | [Cour de cassation, civile, Chambre sociale, 14 février 2018, 17-10.035, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036648672) | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Droit de rétractation - Exercice - Modalités - Lettre de rétractation - Date d'envoi - Délai … |
| 10 | [Cour de cassation, civile, Chambre sociale, 13 juin 2018, 16-24.830, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037098236) | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Forme - Convention signée par les parties - Validité - Conditions - Homologation par l'autori… |
| 11 | [Cour de cassation, civile, Chambre sociale, 25 juin 2025, 24-12.096, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051823953) | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Droit de rétractation - Exercice - Défaut - Faute grave - Salarié - Licenciement - Possibilit… |
| 12 | [Cour de cassation, civile, Chambre sociale, 11 mai 2023, 21-18.117, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047545794) | Sommaire : CONTRAT DE TRAVAIL, RUPTURE - Rupture conventionnelle - Signature - Effets - Renonciation commune à une rupture précédemment intervenue - Domaine d'a… |

</details>

### Question 4

**J'ai rendu les clés de mon logement vide le 1er septembre 2026, avec un état des lieux conforme, et donné ma nouvelle adresse. Le 15 décembre, mon dépôt n'est toujours pas rendu. Mon loyer hors charges est de 800 euros. Quelle majoration puis-je demander ?**

Attendu : 240 euros. Le dépôt devait être rendu le 1er octobre ; trois périodes mensuelles ont commencé, à 80 euros chacune (article 22 de la loi du 6 juillet 1989).

- Termes proposés par Gemini : restitution du dépôt de garantie, bail d'habitation, retard, majoration, remise des clés
- Articles proposés par Gemini : article 22 — Loi n° 89-462 du 6 juillet 1989

**Gemini 3.8 Flash** : 🟡 incomplète, en 19 s. Règle exacte ; le montant reste à calculer.

> Vous pouvez prétendre à une majoration égale à 10 % de votre loyer mensuel en principal pour chaque période mensuelle commencée en retard [1].
>
> En règle générale, le dépôt de garantie est restitué dans un délai maximal de deux mois à compter de la remise des clés [1]. Pour le cas particulier où l'état des lieux de sortie est conforme à l'état des lieux d'entrée, ce délai est d'un mois au maximum à compter de la remise des clés [1].
>
> À défaut de restitution dans ce délai, la majoration s'applique dès lors que vous avez transmis votre nouvelle adresse, et le calcul du montant reste à faire [1].

Sources citées : [1] [Loi n° 89-462 du 6 juillet 1989, article 22](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000028806696).

**Ministral 3 3B, local** : ⛔ aucune réponse, en 19 s. Refusée par le contrôle : montant et date calculés.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

Textes affichés à la place : [Loi n° 89-462 du 6 juillet 1989, article 22](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000028806696).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : 🟡 incomplète, en 32 s. Règle exacte, mais le montant n'est pas calculé.

> Vous pouvez demander une majoration de « 10 % du loyer mensuel en principal, pour chaque période mensuelle commencée en retard » [1].
>
> En règle générale, le dépôt de garantie est restitué dans un « délai maximal de deux mois » à compter de la remise des clés [1]. Dans le cas particulier où l'état des lieux de sortie est conforme à l'état des lieux d'entrée, il doit être restitué dans un « délai maximal d'un mois » [1]. À défaut de restitution dans ces délais, cette majoration s'applique dès lors que vous avez indiqué l'adresse de votre nouveau domicile [1].
>
> La source ne précise pas le calcul du montant total chiffré correspondant à vos dates.

Sources citées : [1] [Loi n° 89-462 du 6 juillet 1989, article 22](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000028806696).

**Ministral 3 3B, local** : ⛔ aucune réponse, en 11 s. Refusée par le contrôle : « 80 € » est un calcul, et ne figure donc dans aucune source.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

Textes affichés à la place : [Loi n° 89-462 du 6 juillet 1989, article 22](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000028806696).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Loi n° 89-462 du 6 juillet 1989, article 22](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000028806696) | Lorsqu'un dépôt de garantie est prévu par le contrat de location pour garantir l'exécution de ses obligations locatives par le locataire, il ne peut être supéri… |
| 2 | [Loi n° 89-462 du 6 juillet 1989, article 24](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000047900019) | I. - Tout contrat de bail d'habitation contient une clause prévoyant la résiliation de plein droit du contrat de location pour défaut de paiement du loyer ou de… |
| 3 | [Loi n° 89-462 du 6 juillet 1989, article 23](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000041587263) | Les charges récupérables, sommes accessoires au loyer principal, sont exigibles sur justification en contrepartie : 1° Des services rendus liés à l'usage des di… |
| 4 | [Loi n° 89-462 du 6 juillet 1989, article 7](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000051748585) | f) De ne pas transformer les locaux et équipements loués sans l'accord écrit du propriétaire ; à défaut de cet accord, ce dernier peut exiger du locataire, à so… |
| 5 | [Loi n° 89-462 du 6 juillet 1989, article 22-1](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000044073458) | Le cautionnement ne peut pas être demandé, à peine de nullité, par un bailleur qui a souscrit une assurance, ou toute autre forme de garantie, garantissant les … |
| 6 | [Loi n° 89-462 du 6 juillet 1989, article 25-6](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000028779187) | Par dérogation à l'article 22, le montant du dépôt de garantie exigible par le bailleur est limité à deux mois de loyer en principal. |
| 7 | [Code civil, article 2371](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020192944) | A défaut de complet paiement à l'échéance, le créancier peut demander la restitution du bien afin de recouvrer le droit d'en disposer. La valeur du bien repris … |
| 8 | [Loi n° 89-462 du 6 juillet 1989, article 25-17](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000037649098) | Aucun dépôt de garantie ne peut être exigé par le bailleur. |
| 9 | [Cour de cassation, civile, Chambre civile 3, 31 mai 2018, 17-18.069, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037042974) | Sommaire : BAIL (règles générales) - Bailleur - Obligations - Restitution - Dépôt de garantie - Majoration - Domaine d'application - Détermination - Portée Ne t… |
| 10 | [Cour d'appel de Paris, 22 septembre 2022, 20/001964](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046991052) | Le débiteur doit donc être de bonne foi pendant la phase d'endettement mais aussi au moment où il saisit la commission de surendettement, ce qui implique sa sin… |
| 11 | [Cour de cassation, civile, Chambre civile 3, 29 janvier 2026, 24-20.758, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000053430205) | Sommaire : BAIL D'HABITATION - Bail soumis à la loi n° 89-462 du 6 juillet 1989 - Bailleur - Obligations - Restitution - Dépôt de garantie - Sommes à déduire - … |
| 12 | [Cour de cassation, civile, Chambre civile 3, 15 novembre 2018, 17-26.986, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037644587) | Sommaire : BAIL D'HABITATION - Bail soumis à la loi du 6 juillet 1989 - Bailleur - Obligations - Restitution - Dépôt de garantie - Majoration - Intérêts légaux … |

</details>

### Question 5

**Trois adultes au visage volontairement caché volent un téléphone dans le métro, sans violence et sans bande organisée. Quelle peine maximale risquent-ils ?**

Attendu : Dix ans d'emprisonnement et 150 000 euros d'amende : trois circonstances, plusieurs auteurs, transport collectif et visage caché (article 311-4 du code pénal).

- Termes proposés par Gemini : vol commis par plusieurs personnes agissant en qualité d'auteurs ou de complices, dissimulant volontairement leur visage, dans un véhicule affecté au transport collectif de voyageurs, peines encourues
- Articles proposés par Gemini : article 311-4 — Code pénal, article 311-1 — Code pénal, article 311-3 — Code pénal

**Gemini 3.8 Flash** : ✅ juste, en 14 s. Trouve les trois circonstances et la bonne peine.

> Ils risquent une peine maximale de dix ans d'emprisonnement et de 150 000 euros d'amende [1].
>
> En règle générale, un vol commis avec une circonstance aggravante est puni de cinq ans d'emprisonnement et de 75 000 euros d'amende [1].
>
> Dans le cas particulier où le vol réunit trois circonstances prévues par la loi, les peines maximales s'élèvent à dix ans d'emprisonnement et à 150 000 euros d'amende [1]. Cette situation s'applique ici car l'acte est commis par plusieurs personnes sans former de bande organisée, dans un transport collectif ou un lieu destiné à son accès, et par des personnes dissimulant volontairement leur visage pour ne pas être identifiées [1].

Sources citées : [1] [Code pénal, article 311-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054716098).

**Ministral 3 3B, local** : ❌ fausse, en 12 s. Annonce cinq ans : n'additionne pas les circonstances.

> Le vol de ce téléphone dans le métro, avec les adultes dissimulant leur visage, est puni de **cinq ans d’emprisonnement et de 75 000 € d’amende** [1].
>
> **Explication** :
> - Le vol est aggravé par la dissimulation du visage (circunstance **10**).
> - Aucune autre aggravation n’est remplie (pas de violence, pas de bande organisée, pas de lieu protégé comme un établissement de santé, etc.).
> - La peine maximale pour un vol simple avec cette aggravation reste donc celle indiquée [1].
>
> *(Le calcul des peines cumulées pour plusieurs circonstances n’est pas possible sans les autres éléments du cas.)*

Sources citées : [1] [Code pénal, article 311-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054716098).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : ✅ juste, en 18 s. Trouve les trois circonstances et la bonne peine.

> Ils risquent une peine maximale de dix ans d'emprisonnement et de 150 000 euros d'amende [1].
>
> En règle générale, un vol accompagné d'une circonstance particulière mentionnée par la loi est puni de cinq ans d'emprisonnement et de 75 000 euros d'amende [1]. La sanction passe à sept ans d'emprisonnement et 100 000 euros d'amende si deux circonstances sont réunies [1].
>
> Dans ce cas particulier, trois circonstances sont présentes : le vol à plusieurs personnes sans bande organisée, le visage volontairement dissimulé et la commission dans un transport collectif de voyageurs [1]. Les peines sont alors portées à « dix ans d'emprisonnement et à 150 000 euros d'amende » [1].

Sources citées : [1] [Code pénal, article 311-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054716098).

**Ministral 3 3B, local** : ❌ fausse, en 7 s. Annonce cinq ans : n'additionne pas les circonstances et en oublie une.

> Le vol est puni de **cinq ans d’emprisonnement et de 75 000 € d’amende** pour chaque auteur [1].
>
> Les circonstances aggravantes concernent :
> - **disparition du visage** (circ. 10°),
> - **lieu de transport collectif** (circ. 7°).
>
> Puisqu’il s’agit d’une seule aggravation, la peine maximale est **cinq ans d’emprisonnement et 75 000 € d’amende** [1]. Aucune aggravation supplémentaire n’est applicable ici.

Sources citées : [1] [Code pénal, article 311-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054716098).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code pénal, article 311-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054716098) | Le vol est puni de cinq ans d'emprisonnement et de 75 000 euros d'amende : 1° Lorsqu'il est commis par plusieurs personnes agissant en qualité d'auteur ou de co… |
| 2 | [Code pénal, article 311-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418131) | Le vol est puni de trois ans d'emprisonnement et de 45 000 euros d'amende. |
| 3 | [Code pénal, article 311-4-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418135) | Le vol est puni de sept ans d'emprisonnement et de 100 000 euros d'amende lorsqu'il est commis par un majeur avec l'aide d'un ou plusieurs mineurs, agissant com… |
| 4 | [Code pénal, article 311-9-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051742414) | Toute personne qui a tenté de commettre un vol en bande organisée prévu par l'article 311-9 est exempte de peine si, ayant averti l'autorité administrative ou j… |
| 5 | [Code pénal, article 226-3-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037288087) | Le fait d'user de tout moyen afin d'apercevoir les parties intimes d'une personne que celle-ci, du fait de son habillement ou de sa présence dans un lieu clos, … |
| 6 | [Code pénal, article 311-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418127) | Le vol est la soustraction frauduleuse de la chose d'autrui. |
| 7 | [Code pénal, article 311-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006418145) | Le vol en bande organisée est puni de quinze ans de réclusion criminelle et de 150 000 euros d'amende. Il est puni de vingt ans de réclusion criminelle et de 15… |
| 8 | [Code pénal, article 225-4-10](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000022913250) | Le fait pour toute personne d'imposer à une ou plusieurs autres personnes de dissimuler leur visage par menace, violence, contrainte, abus d'autorité ou abus de… |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 10 avril 2018, 18-80.371, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000036829503) | ts multimédia dérobés alors qu'il a affirmé ne pas les avoir touchés, et également sur la même caisse métallique que celle porteuse de l'adn de M. B..., ce qui … |
| 10 | [Cour de cassation, criminelle, Chambre criminelle, 5 février 2025, 24-80.051, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051151528) | Sommaire : ATTEINTE A L'INTEGRITE PHYSIQUE OU PSYCHIQUE DE LA PERSONNE - Atteinte volontaire à l'intégrité de la personne - Violences - Participation à un group… |
| 11 | [Cour de cassation, criminelle, Chambre criminelle, 31 octobre 2018, 17-86.660, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037601986) | récise que M. X... s'est figé dans des modes extrêmement rigides excluant toute remise en cause, que son absence de prise en compte de l'autre et sa mise à dist… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 20 octobre 2020, 19-84.641, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042486367) | Sommaire : ACTION CIVILE - Préjudice - Réparation - Partage de responsabilité - Faute de la victime - Victime d'une infraction intentionnelle contre les biens -… |

</details>

### Question 6

**J'ai acheté une maison en mars 2010 et découvert un vice caché en novembre 2026. Est-ce trop tard, car plus de cinq ans ont passé ?**

Attendu : Non. Deux ans à partir de la découverte, dans la limite de vingt ans après la vente : possible jusqu'en novembre 2028 (articles 1648 et 2232 du code civil).

- Termes proposés par Gemini : garantie des vices cachés, vente immobilière, délai de prescription de l'action, délai butoir, point de départ du délai biennal
- Articles proposés par Gemini : article 1648 — Code civil, article 1641 — Code civil, article 2224 — Code civil, article 2232 — Code civil

**Gemini 3.8 Flash** : ✅ juste, en 18 s. Deux ans après la découverte, vingt ans au plus après la vente.

> Ce n'est pas trop tard pour ce seul motif, car le délai de cinq ans ne s'applique plus comme un délai butoir [3].
>
> En règle générale, l'acheteur doit intenter son action dans un délai de deux ans à compter de la découverte du vice [1].
>
> De plus, cette action ne peut pas dépasser un délai butoir de vingt ans à compter du jour de la vente conclue par la partie recherchée en garantie [5].
>
> Le calcul pour vérifier si vous êtes encore dans ces délais reste à faire.

Sources citées : [1] [Code civil, article 1648](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466328) ; [3] [Cour de cassation, civile, Chambre civile 3, 25 mai 2022, 21-18.218, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045836710) ; [5] [Cour de cassation, Chambre mixte, 21 juillet 2023, 21-17.789, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878948).

**Ministral 3 3B, local** : ⛔ aucune réponse, en 13 s. Refusée par le contrôle : une durée d'un an, absente des textes.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

Textes affichés à la place : [Code civil, article 1648](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466328) ; [Code civil, article 2224](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019017112) ; [Cour de cassation, civile, Chambre civile 3, 25 mai 2022, 21-18.218, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045836710) ; [Cour de cassation, civile, Chambre civile 3, 8 décembre 2021, 20-21.439, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044482872) ; [Cour de cassation, Chambre mixte, 21 juillet 2023, 21-17.789, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878948) ; [Cour de cassation, Chambre mixte, 21 juillet 2023, 20-10.763, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878952).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : ✅ juste, en 28 s. Deux ans après la découverte, vingt ans au plus après la vente. Ne donne pas la date limite.

> Non, ce n'est pas trop tard uniquement parce que cinq ans se sont écoulés depuis l'achat [4].
>
> En règle générale, l'action résultant des vices cachés doit être intentée dans un délai de deux ans à compter de la découverte du vice [1]. Cette action ne peut pas dépasser un délai-butoir de vingt ans à compter du jour de la vente [6]. Le délai de cinq ans ne peut pas être regardé comme un délai butoir [4].
>
> Pour le cas particulier d'une action récursoire, le délai de deux ans court à compter de l'assignation [7].

Sources citées : [1] [Code civil, article 1648](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466328) ; [4] [Cour de cassation, civile, Chambre civile 3, 25 mai 2022, 21-18.218, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045836710) ; [6] [Cour de cassation, Chambre mixte, 21 juillet 2023, 21-17.789, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878948) ; [7] [Cour de cassation, Chambre mixte, 21 juillet 2023, 20-10.763, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878952).

**Ministral 3 3B, local** : ✅ juste, en 8 s. Les deux délais sont exacts. L'explication sur la gravité du vice est approximative.

> Tu as **2 ans** pour agir depuis la découverte du vice en novembre 2026 [1, 4, 5, 6].
> Le délai de cinq ans ne s’applique pas directement ici, car il concerne d’autres actions [2].
> Le vice doit être **réhabilitoire** (gravement dangereux ou rendant la maison impropre à l’usage normal) pour que la garantie s’applique [1].
> Si le vice est grave, tu peux demander des réparations dans les deux ans suivant sa découverte, sans dépasser **20 ans depuis la vente** [4, 5, 6].

Sources citées : [1] [Code civil, article 1648](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466328) ; [2] [Code civil, article 2224](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019017112) ; [4] [Cour de cassation, civile, Chambre civile 3, 8 décembre 2021, 20-21.439, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044482872) ; [5] [Cour de cassation, Chambre mixte, 21 juillet 2023, 21-17.789, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878948) ; [6] [Cour de cassation, Chambre mixte, 21 juillet 2023, 20-10.763, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878952).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code civil, article 1648](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466328) | L'action résultant des vices rédhibitoires doit être intentée par l'acquéreur dans un délai de deux ans à compter de la découverte du vice. Dans le cas prévu pa… |
| 2 | [Code civil, article 2224](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019017112) | Les actions personnelles ou mobilières se prescrivent par cinq ans à compter du jour où le titulaire d'un droit a connu ou aurait dû connaître les faits lui per… |
| 3 | [Code civil, article 1641](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441924) | Le vendeur est tenu de la garantie à raison des défauts cachés de la chose vendue qui la rendent impropre à l'usage auquel on la destine, ou qui diminuent telle… |
| 4 | [Code civil, article 1643](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441953) | Il est tenu des vices cachés, quand même il ne les aurait pas connus, à moins que, dans ce cas, il n'ait stipulé qu'il ne sera obligé à aucune garantie. |
| 5 | [Code civil, article 1645](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441972) | Si le vendeur connaissait les vices de la chose, il est tenu, outre la restitution du prix qu'il en a reçu, de tous les dommages et intérêts envers l'acheteur. |
| 6 | [Code civil, article 1642-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020466326) | Le vendeur d'un immeuble à construire ne peut être déchargé, ni avant la réception des travaux, ni avant l'expiration d'un délai d'un mois après la prise de pos… |
| 7 | [Code civil, article 1642](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006441932) | Le vendeur n'est pas tenu des vices apparents et dont l'acheteur a pu se convaincre lui-même. |
| 8 | [Code civil, article 2232](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033033506) | Le report du point de départ, la suspension ou l'interruption de la prescription ne peut avoir pour effet de porter le délai de la prescription extinctive au-de… |
| 9 | [Cour de cassation, civile, Chambre civile 3, 25 mai 2022, 21-18.218, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045836710) | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de… |
| 10 | [Cour de cassation, civile, Chambre civile 3, 8 décembre 2021, 20-21.439, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000044482872) | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de… |
| 11 | [Cour de cassation, Chambre mixte, 21 juillet 2023, 21-17.789, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878948) | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de… |
| 12 | [Cour de cassation, Chambre mixte, 21 juillet 2023, 20-10.763, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000047878952) | Sommaire : VENTE - Garantie - Vices cachés - Action en garantie - Exercice - Durée - Limites - Prescription extinctive de droit commun - Délai butoir - Point de… |

</details>

### Question 7

**Je suis séparé et mon fils mineur vit chez sa mère. Nous avons tous les deux l'autorité parentale. Suis-je responsable s'il casse la voiture d'un voisin ?**

Attendu : Oui, de plein droit et solidairement avec la mère, car il exerce l'autorité parentale (article 1242 du code civil, version du 25 juin 2025).

- Termes proposés par Gemini : responsabilité civile des père et mère, dommage causé par un enfant mineur, exercice en commun de l'autorité parentale, condition de cohabitation, séparation des parents
- Articles proposés par Gemini : article 1242 — Code civil, article 371-1 — Code civil, article 1240 — Code civil

**Gemini 3.8 Flash** : ✅ juste, en 16 s. Bonne règle. La preuve qu'on n'a pas pu empêcher le fait est admise par le texte, mais plus strictement par les tribunaux : à faire relire par un juriste.

> Oui, vous êtes responsable des dégâts causés par votre fils mineur car vous exercez l'autorité parentale [1].
>
> En règle générale, les parents qui exercent l'autorité parentale sont « de plein droit, solidairement responsables du dommage causé par leurs enfants mineurs » [1].
>
> Par exception, cette responsabilité ne s'applique pas si l'enfant a été confié à un tiers par une décision judiciaire ou administrative [1]. De plus, vous n'êtes pas responsable si vous prouvez que vous n'avez pas pu empêcher le fait qui cause le dommage [1].
>
> La source ne précise pas si le fait que l'enfant réside chez sa mère en cas de séparation modifie ces règles.

Sources citées : [1] [Code civil, article 1242](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051786000).

**Ministral 3 3B, local** : ✅ juste, en 6 s. Bonne conclusion, avec une phrase maladroite sur la preuve.

> En tant que parent exerçant l’**autorité parentale**, tu es **solidairement responsable** du dommage causé par ton fils mineur, même s’il vit chez sa mère [1].
>
> **Règle clé** :
> Tu ne peux pas prouver que tu as **pu empêcher** le dommage (casser la voiture) pour éviter ta responsabilité [1].
>
> *Manque* : Aucune règle spécifique pour les dommages liés à des objets personnels (comme une voiture) en dehors des cas d’incendie ou de garde d’immeubles [1].

Sources citées : [1] [Code civil, article 1242](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051786000).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : ✅ juste, en 15 s. Bonne règle. La dernière phrase (preuve qu'on n'a pas pu empêcher le fait) reprend le texte de l'article, mais les tribunaux sont plus stricts : à faire relire par un juriste.

> Oui, vous êtes responsable des dégâts causés par votre fils mineur car vous exercez l'autorité parentale [1].
>
> En règle générale, une personne est responsable des dommages causés par celles dont elle doit répondre [1]. Ainsi, les parents qui exercent l'autorité parentale sont de plein droit solidairement responsables du dommage causé par leurs enfants mineurs [1].
>
> Il existe toutefois des cas particuliers : cette responsabilité ne s'applique pas si votre enfant a été confié à un tiers par une décision judiciaire ou administrative [1]. De plus, vous n'êtes pas responsable si vous prouvez que vous n'avez pas pu empêcher le fait ayant causé le dommage [1].

Sources citées : [1] [Code civil, article 1242](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051786000).

**Ministral 3 3B, local** : ✅ juste, en 6 s. Bonne réponse.

> En tant que parent ayant l’autorité parentale, **tu es solidairement responsable du dommage causé par ton fils mineur** [1], même s’il vit chez sa mère, sauf si tu prouves qu’il a été confié à un tiers par une décision administrative ou judiciaire [1].
>
> **En bref** : la responsabilité s’applique automatiquement, sauf preuve contraire.

Sources citées : [1] [Code civil, article 1242](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051786000).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code civil, article 1242](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051786000) | On est responsable non seulement du dommage que l'on cause par son propre fait, mais encore de celui qui est causé par le fait des personnes dont on doit répond… |
| 2 | [Code civil, article 386](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039368139) | L'administrateur légal est responsable de tout dommage résultant d'une faute quelconque qu'il commet dans la gestion des biens du mineur. Si l'administration lé… |
| 3 | [Code civil, article 373-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049294125) | La séparation des parents est sans incidence sur les règles de dévolution de l'exercice de l'autorité parentale. Chacun des père et mère doit maintenir des rela… |
| 4 | [Code civil, article 373-2-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000022469781) | Si l'intérêt de l'enfant le commande, le juge peut confier l'exercice de l'autorité parentale à l'un des deux parents. L'exercice du droit de visite et d'héberg… |
| 5 | [Code civil, article 372](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043895534) | Les père et mère exercent en commun l'autorité parentale. L'autorité parentale est exercée conjointement dans le cas prévu à l'article 342-11. Toutefois, lorsqu… |
| 6 | [Code civil, article 373-2-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006426742) | Le parent qui assume à titre principal la charge d'un enfant majeur qui ne peut lui-même subvenir à ses besoins peut demander à l'autre parent de lui verser une… |
| 7 | [Code civil, article 371-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039778192) | Chacun des parents contribue à l'entretien et à l'éducation des enfants à proportion de ses ressources, de celles de l'autre parent, ainsi que des besoins de l'… |
| 8 | [Code civil, article 378](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049294106) | En cas de condamnation d'un parent comme auteur, coauteur ou complice d'un crime ou d'une agression sexuelle incestueuse commis sur la personne de son enfant ou… |
| 9 | [Cour de cassation, civile, Chambre civile 1, 19 novembre 2025, 23-12.415, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052833467) | Sommaire : AUTORITE PARENTALE - Exercice - Exercice par les parents séparés - Contribution à l'entretien et à l'éducation - Suppression - Conditions - Circonsta… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 1 juillet 2026, 25-21.064, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054392383) | Sommaire : AUTORITE PARENTALE - Exercice - Exercice par les parents séparés - Droit de visite et d'hébergement - Modalités - Fixation par le juge - Cas - Interd… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 21 novembre 2018, 17-27.054, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000037676915) | Sommaire : AUTORITE PARENTALE - Exercice - Exercice par les parents séparés - Contribution à l'entretien et à l'éducation - Dispense - Conditions - Impossibilit… |
| 12 | [Cour de cassation, civile, Chambre civile 1, 20 mai 2026, 25-11.801, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054167197) | Sommaire : CASSATION - Pourvoi - Recevabilité - Parent d'un mineur placé - Cas - Décision prononçant une délégation de l'autorité parentale Le parent qui n'a pl… |

</details>

### Question 8

**Un jugement du juge de l'exécution m'a été notifié le 10 décembre 2026. Quel est mon dernier jour pour faire appel ?**

Attendu : Lundi 28 décembre 2026. Quinze jours mènent au vendredi 25, jour férié, reporté au premier jour ouvrable (article R121-20 du code des procédures civiles d'exécution, articles 641 et 642 du code de procédure civile).

- Termes proposés par Gemini : délai d'appel d'un jugement du juge de l'exécution, point de départ de la notification, computation des délais
- Articles proposés par Gemini : article R121-20 — Code des procédures civiles d'exécution, article 641 — Code de procédure civile, article 642 — Code de procédure civile

**Gemini 3.8 Flash** : 🟡 incomplète, en 14 s. Quinze jours est exact. La date reste à calculer, et les articles 641 et 642, qui servent à compter, n'étaient pas parmi les textes trouvés.

> Pour contester un jugement du juge de l'exécution, le délai d'appel est de quinze jours à compter de la notification de la décision [1].
>
> Le calcul de votre date limite exacte reste à faire à partir du 10 décembre 2026.
>
> L'appel est formé, instruit et jugé selon les règles applicables à la procédure à bref délai ou à la procédure à jour fixe [1].
>
> Les sources fournies ne précisent pas les règles de calcul des délais nécessaires pour déterminer le jour d'échéance exact.

Sources citées : [1] [Code des procédures civiles d'exécution, article R121-20](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869099).

**Ministral 3 3B, local** : ⛔ aucune réponse, en 9 s. Refusée par le contrôle : « quatorze jours » et une date calculée, inexacte.

> Je n'ai pas pu rédiger une réponse entièrement vérifiée. Voici les textes à consulter directement.

Textes affichés à la place : [Code des procédures civiles d'exécution, article R121-20](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869099) ; [Code des procédures civiles d'exécution, article R311-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869091).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : 🟡 incomplète, en 13 s. Quinze jours est exact, mais la date n'est pas donnée : les articles 641 et 642, qui servent à compter, n'étaient pas parmi les documents.

> Vous disposez d'un délai de quinze jours à compter de la notification de la décision pour faire appel [1].
>
> Les sources fournies ne précisent pas les règles de calcul des délais qui permettraient de déterminer la date exacte du dernier jour.
>
> De manière générale, cet appel est formé, instruit et jugé selon les règles applicables à la procédure à bref délai ou à la procédure à jour fixe [1].

Sources citées : [1] [Code des procédures civiles d'exécution, article R121-20](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869099).

**Ministral 3 3B, local** : ❌ fausse, en 7 s. Donne le 29 décembre au lieu du lundi 28, avec un article sans rapport.

> Le dernier jour pour faire appel est le **29 décembre 2026** [2].
>
> Le délai s’écoule à partir de la **première notification régulière** du jugement, même si la notification a été faite deux fois. Il faut donc compter **15 jours** à partir du 10 décembre 2026.

Sources citées : [2] [Code des procédures civiles d'exécution, article R311-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869091).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code des procédures civiles d'exécution, article R121-20](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869099) | Le délai d'appel est de quinze jours à compter de la notification de la décision. L'appel est formé, instruit et jugé selon les règles applicables à la procédur… |
| 2 | [Code des procédures civiles d'exécution, article R311-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048869091) | Les jugements sont, sauf disposition contraire, susceptibles d'appel. L'appel est formé dans un délai de quinze jours à compter de la notification qui en est fa… |
| 3 | [Code des procédures civiles d'exécution, article R111-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034698781) | S'il n'est pas fait droit à la requête, appel peut être interjeté. Le délai d'appel est de quinze jours. L'appel est formé, instruit et jugé comme en matière gr… |
| 4 | [Code de procédure pénale, article 712-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038313811) | Les décisions du juge de l'application des peines et du tribunal de l'application des peines peuvent être attaquées par la voie de l'appel par le condamné, par … |
| 5 | [Code des procédures civiles d'exécution, article R121-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051166360) | En matière de compétence d'attribution, tout juge autre que le juge de l'exécution doit relever d'office son incompétence. Le juge de l'exécution ne peut ni mod… |
| 6 | [Code de procédure pénale, article D49-39](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000029972839) | L'appel des ordonnances et jugements du juge ou du tribunal de l'application des peines est formé soit au greffe du juge de l'application des peines selon les m… |
| 7 | [Code des procédures civiles d'exécution, article R322-19](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000025939095) | L'appel contre le jugement d'orientation est formé, instruit et jugé selon la procédure à jour fixe sans que l'appelant ait à se prévaloir dans sa requête d'un … |
| 8 | [Code des procédures civiles d'exécution, article L212-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048438796) | Le débiteur peut, à tout moment, saisir le juge de l'exécution d'une contestation de la mesure. Le juge peut d'office contrôler le montant des frais d'exécution… |
| 9 | [Cour d'appel de Paris, 14 avril 2022, 21/111247](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046992010) | Cependant les seules conclusions remises par l'appelant dans le cadre de la présente procédure sont ses conclusions d'appelant, signifiées le 27 juillet 2021, l… |
| 10 | [Cour de cassation, civile, Chambre civile 2, 23 mai 2024, 22-12.331, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000049602722) | Sommaire : JUGE DE L'EXECUTION - Décision - Appel - Recevabilité - Conditions - Détermination Les jugements rendus par le juge de l'exécution étant susceptibles… |
| 11 | [Cour d'appel de Paris, 14 avril 2022, 21/192047](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046992005) | MOTIFS DE LA DÉCISION Il résulte de l'article R.121-20 du code des procédures civiles d'exécution que le délai d'appel contre les jugements du juge de l'exécuti… |
| 12 | [Cour de cassation, civile, Chambre civile 2, 13 janvier 2022, 20-12.914, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000045009878) | Sommaire : APPEL CIVIL - Délai - Point de départ - Notification - Notification à deux reprises - Première notification régulière - Portée Il résulte des article… |

</details>

### Question 9

**Ma boutique a facturé 3 000 euros à un client particulier qui ne paie pas. Puis-je utiliser la procédure de recouvrement des créances commerciales incontestées ?**

Attendu : Non. Cette procédure est réservée aux créances entre commerçants (L126-1). Pour un particulier : petites créances jusqu'à 5 000 euros (L125-1, R125-1) ou injonction de payer.

- Termes proposés par Gemini : procédure simplifiée de recouvrement des petites créances, créance contractuelle, commissaire de justice, injonction de payer
- Articles proposés par Gemini : article L125-1 — Code des procédures civiles d'exécution, article R125-1 — Code des procédures civiles d'exécution, article 1405 — Code de procédure civile, article 1406 — Code de procédure civile

**Gemini 3.8 Flash** : ✅ juste, en 11 s. Bonne réponse. N'indique pas la procédure des petites créances.

> Non, vous ne pouvez pas utiliser cette procédure de recouvrement simplifiée contre un client particulier [1].
>
> En effet, cette procédure peut être mise en œuvre uniquement pour recouvrer une créance ayant fait l'objet d'une facturation entre commerçants [1]. De plus, la créance concernée doit être certaine, liquide et exigible [1].

Sources citées : [1] [Code des procédures civiles d'exécution, article L126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935734).

**Ministral 3 3B, local** : ❌ fausse, en 10 s. Dit oui : c'est l'inverse, le client n'est pas commerçant.

> Oui, vous pouvez utiliser la **procédure de recouvrement des créances commerciales incontestées** [2, 3].
>
> Cette procédure s’applique si :
> - Le client est un **particulier** (pas une entreprise) [manque une précision sur la nature exacte du débiteur dans les sources, mais la facture est commerciale].
> - Le montant de la créance (principal + intérêts) est **inférieur ou égal à 5 000 €** [3 000 € respecte cette limite].
> - Le **commandement de payer** (avec facture jointe) est signé par un **commissaire de justice** du ressort de la cour d’appel où le client a son domicile ou sa résidence [2].
> - Le commandement est **signifié** selon les règles du **code de procédure civile** (articles 654 à 658) [3].
>
> Le client a **un mois** à partir de la signification du commandement pour contester la dette par écrit au commissaire de justice [3]. Si aucune contestation n’est signalée dans ce délai, un **titre exécutoire** peut être demandé au greffier compétent [3].

Sources citées : [2] [Code des procédures civiles d'exécution, article R126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004592) ; [3] [Code des procédures civiles d'exécution, article R126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004587).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : ✅ juste, en 11 s. Bonne réponse. N'indique pas la procédure des petites créances, alors que l'article L125-1 avait été trouvé puis écarté au tri.

> Non, vous ne pouvez pas utiliser cette procédure simplifiée de recouvrement contre un client particulier [1].
>
> En effet, cette démarche est réservée au « recouvrement d'une créance ayant fait l'objet d'une facturation entre commerçants » [1]. Dans ce cadre, elle peut être mise en œuvre par un commissaire de justice si le créancier le demande [1]. De plus, la créance concernée doit obligatoirement être « certaine, liquide et exigible » [1].
>
> Les sources ne précisent pas quelles procédures s'appliquent lorsque la créance concerne un client particulier.

Sources citées : [1] [Code des procédures civiles d'exécution, article L126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935734).

**Ministral 3 3B, local** : ❌ fausse, en 10 s. Dit oui : c'est l'inverse, le client n'est pas commerçant.

> Oui, vous pouvez utiliser la **procédure de recouvrement des créances commerciales incontestées** [2].
>
> Cette procédure s’applique si :
> - Le client est un **particulier** (pas une entreprise) et que la facture est une **créance commerciale** [2].
> - Le montant de la dette (principal + intérêts) est **inférieur ou égal à 5 000 €** [1], ce qui est le cas ici (3 000 €).
> - Le **commandement de payer** (avec la facture) est signé par un **commissaire de justice** du ressort de la cour d’appel où le client a son domicile [2].
> - Le commandement respecte les **mentions obligatoires** (délai de 1 mois pour contester, mention du titre exécutoire en cas d’absence de contestation) [3].
>
> *Manque une précision : cette procédure ne s’applique pas si le client conteste la facture en justice avant le délai de 1 mois après la signification du commandement.*

Sources citées : [1] [Code des procédures civiles d'exécution, article R125-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039624858) ; [2] [Code des procédures civiles d'exécution, article R126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004592) ; [3] [Code des procédures civiles d'exécution, article R126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004587).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code des procédures civiles d'exécution, article L125-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053936531) | Une procédure simplifiée de recouvrement des petites créances peut être mise en œuvre par un commissaire de justice à la demande du créancier pour le paiement d… |
| 2 | [Code de procédure civile, article 1405](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006412552) | Le recouvrement d'une créance peut être demandé suivant la procédure d'injonction de payer lorsque : 1° La créance a une cause contractuelle ou résulte d'une ob… |
| 3 | [Code des procédures civiles d'exécution, article R125-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039624858) | La procédure simplifiée de recouvrement des petites créances prévue à l'article L. 125-1 peut-être mise en œuvre par un huissier de justice du ressort de la cou… |
| 4 | [Code des procédures civiles d'exécution, article L126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935734) | Pour le recouvrement d'une créance ayant fait l'objet d'une facturation entre commerçants, une procédure simplifiée peut être mise en œuvre par un commissaire d… |
| 5 | [Code des procédures civiles d'exécution, article L126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053935736) | Le commissaire de justice signifie au débiteur un commandement de payer la créance contenant à peine de nullité : 1° Une description de l'obligation dont découl… |
| 6 | [Code des procédures civiles d'exécution, article R126-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004592) | La procédure de recouvrement des créances commerciales incontestées est mise en œuvre par un commissaire de justice du ressort de la cour d'appel où demeure le … |
| 7 | [Code des procédures civiles d'exécution, article R126-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000055004587) | A peine de nullité, le commandement de payer, auquel est joint une copie de la facture, contient, outre les mentions prévues à l'article L. 126-2 et la reproduc… |
| 8 | [Code des procédures civiles d'exécution, article R125-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039375497) | A compter de l'envoi au débiteur de la lettre ou du message transmis par voie électronique l'invitant à participer à la procédure simplifiée de recouvrement, au… |
| 9 | [Cour de cassation, civile, Chambre civile 3, 27 mars 2025, 23-21.501, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000051400038) | Sommaire : INJONCTION DE PAYER - Exercice - Conditions - Créance ayant une cause contractuelle - Montant déterminé en vertu des stipulations du contrat - Nécess… |
| 10 | [Cour de cassation, civile, Chambre commerciale, 1 juillet 2026, 24-22.541, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000054392387) | Sommaire : ENTREPRISE EN DIFFICULTE (loi du 26 juillet 2005) - Redressement judiciaire - Jugement - Créance née après le jugement d'ouverture - Créance non élig… |
| 11 | [Cour de cassation, civile, Chambre civile 2, 29 août 2019, 18-14.379, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000039064185) | Sommaire : OFFICIERS PUBLICS OU MINISTERIELS - Huissier de justice - Tarif - Droit de recouvrement et d'encaissement - Droit à la charge du créancier - Exonérat… |
| 12 | [Cour de cassation, criminelle, Chambre criminelle, 19 mars 2019, 17-87.534, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000038322056) | Sommaire : PROTECTION DES CONSOMMATEURS - Pratiques commerciales trompeuses - Directive 2005/29/CE du Parlement européen et du Conseil du 11 mai 2005 - Champ d'… |

</details>

### Question 10

**Dans quel délai faut-il déposer une déclaration de succession aux impôts ?**

Attendu : Six mois après le décès, selon l'arrêt n° 18-84.570 présent dans la base.

- Termes proposés par Gemini : délai de souscription de la déclaration de succession, administration fiscale
- Articles proposés par Gemini : aucun

**Gemini 3.8 Flash** : 🟡 incomplète, en 6 s. Refuse de répondre, alors qu'un arrêt trouvé (n° 18-84.570) mentionne le délai légal de six mois après le décès.

> La base ne contient pas de texte permettant de répondre à cette question.

**Ministral 3 3B, local** : ❌ fausse, en 9 s. Les six mois sont exacts, mais la réponse présente comme la règle un raisonnement que l'arrêt censure.

> La déclaration de succession doit être déposée **dans les six mois suivant le décès** [1].
>
> Si vous omettez de la déposer dans ce délai, la fraude fiscale liée à cette omission peut être considérée comme consommée dès cette première déclaration [1]. Aucune règle ne précise que la déclaration ultérieure (même tardive) ne peut pas faire courir à nouveau le délai de prescription pour les omissions identiques dans cette nouvelle déclaration [1].
>
> Pour les biens placés dans un trust de droit étranger **discrétionnaire, irrévocable et ne prenant pas fin au décès**, les héritiers doivent les déclarer lors de la succession, même avant la loi du 29 juillet 2011 [1]. Le contrôle du juge dépend de l’analyse de l’effectivité du dessaisissement du constituant [1].

Sources citées : [1] [Cour de cassation, criminelle, Chambre criminelle, 6 janvier 2021, 18-84.570, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043004912).

<details>
<summary>Réponses du premier passage</summary>

**Gemini 3.8 Flash** : 🟡 incomplète, en 7 s. Refuse de répondre, alors qu'un arrêt récupéré (n° 18-84.570) mentionne le délai légal de six mois après le décès.

> La base ne contient pas de texte permettant de répondre à cette question.

**Ministral 3 3B, local** : ❌ fausse, en 6 s. Les six mois sont exacts et viennent d'un arrêt, mais la phrase suivante, sur la validité d'une déclaration tardive, est inventée.

> En France, la déclaration de succession doit être déposée **dans les six mois maximum suivant le décès** [1].
>
> Si le délai est dépassé, la déclaration ne peut plus être considérée comme valide pour les obligations fiscales liées à la succession, mais elle peut encore servir à régulariser des omissions antérieures pour éviter une fraude fiscale [1].

Sources citées : [1] [Cour de cassation, criminelle, Chambre criminelle, 6 janvier 2021, 18-84.570, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043004912).

</details>

<details>
<summary>Textes trouvés</summary>

| N° | Document | Début du texte |
|---|---|---|
| 1 | [Code de procédure civile, article 1337](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033748033) | A l'issue du délai de quinze mois prévu à l'article 792 du code civil, après soit le désintéressement de tous les créanciers déclarés, soit l'épuisement de l'ac… |
| 2 | [Code civil, article 790](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006431591) | L'inventaire est déposé au tribunal dans le délai de deux mois à compter de la déclaration. L'héritier peut solliciter du juge un délai supplémentaire s'il just… |
| 3 | [Code civil, article 788](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039368537) | La déclaration doit être faite au greffe du tribunal judiciaire dans le ressort duquel la succession est ouverte ou devant notaire. Elle comporte élection d'un … |
| 4 | [Code civil, article 727-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039367188) | La déclaration d'indignité prévue à l'article 727 est prononcée après l'ouverture de la succession par le tribunal judiciaire à la demande d'un autre héritier. … |
| 5 | [Code de procédure civile, article 1339](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039387697) | La déclaration de renonciation à une succession adressée ou déposée par l'héritier ou le notaire au greffe du tribunal judiciaire indique les nom, prénoms, prof… |
| 6 | [Code civil, article 767](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000020616249) | La succession de l'époux prédécédé doit une pension au conjoint successible qui est dans le besoin. Le délai pour la réclamer est d'un an à partir du décès ou d… |
| 7 | [Code de procédure civile, article 1378-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033748042) | Dans les quinze jours suivant l'établissement du procès-verbal de l'ouverture et de l'état du testament mentionné à l'article 1007 du code civil, le notaire fai… |
| 8 | [Code civil, article 792](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006431611) | Les créanciers de la succession déclarent leurs créances en notifiant leur titre au domicile élu de la succession. Ils sont payés dans les conditions prévues à … |
| 9 | [Cour de cassation, criminelle, Chambre criminelle, 6 janvier 2021, 18-84.570, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000043004912) | Sommaire : IMPOTS ET TAXES - Fraude fiscale - Action publique - Extinction - Prescription - Délai - Point de départ - Infraction instantanée - Nouvelle déclarat… |
| 10 | [Cour de cassation, civile, Chambre civile 1, 22 octobre 2025, 23-18.010, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000052484032) | Sommaire : SUCCESSION - Acceptation - Acceptation à concurrence de l'actif net - Déclaration des créances - Notification du titre du créancier - Formalité subst… |
| 11 | [Cour de cassation, civile, Chambre civile 1, 12 octobre 2022, 20-21.016, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000046437329) | Sommaire : SUCCESSION - Acceptation - Acceptation à concurrence de l'actif net - Publication au Bulletin officiel des annonces civiles et commerciales (BODACC) … |
| 12 | [Cour de cassation, civile, Chambre commerciale, 24 juin 2020, 18-10.477, Publié au bulletin](https://www.legifrance.gouv.fr/juri/id/JURITEXT000042088484) | Sommaire : IMPOTS ET TAXES - Enregistrement - Impôt de solidarité sur la fortune - Déclaration - Défaut - Taxation d'office - Procédure contradictoire - Notific… |

</details>

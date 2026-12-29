"""Catalogue des textes reconnus : identifiant Légifrance, nom, abréviations usuelles.

Les identifiants et les noms viennent de l'archive LEGI de la DILA. Un texte peut être reconnu sans
être indexé : l'outil peut alors dire « ce code n'est pas dans la base » au lieu de se tromper de code.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LegalText:
    id: str
    name: str
    aliases: tuple[str, ...] = ()


CIVIL = LegalText("LEGITEXT000006070721", "Code civil", ("c. civ.", "c.civ."))
CPC = LegalText("LEGITEXT000006070716", "Code de procédure civile", ("cpc", "c. pr. civ.", "c. proc. civ."))
CPCE = LegalText("LEGITEXT000025024948", "Code des procédures civiles d'exécution", ("cpce",))
COJ = LegalText("LEGITEXT000006071164", "Code de l'organisation judiciaire", ("coj",))
PENAL = LegalText("LEGITEXT000006070719", "Code pénal", ("c. pén.", "c. pen."))
CPP = LegalText("LEGITEXT000006071154", "Code de procédure pénale", ("cpp", "c. pr. pén.", "c. proc. pén."))
CJPM = LegalText("LEGITEXT000039086952", "Code de la justice pénale des mineurs", ("cjpm",))
TRAVAIL = LegalText("LEGITEXT000006072050", "Code du travail", ("c. trav.",))
LOI_BAUX = LegalText(
    "JORFTEXT000000509310", "Loi n° 89-462 du 6 juillet 1989", ("loi du 6 juillet 1989", "loi 89-462")
)
LOI_BADINTER = LegalText(
    "JORFTEXT000000693454",
    "Loi n° 85-677 du 5 juillet 1985",
    ("loi du 5 juillet 1985", "loi 85-677", "loi badinter"),
)
LOI_AJ = LegalText(
    "JORFTEXT000000537611", "Loi n° 91-647 du 10 juillet 1991", ("loi du 10 juillet 1991", "loi 91-647")
)
DECRET_AJ = LegalText(
    "JORFTEXT000042748211",
    "Décret n° 2020-1717 du 28 décembre 2020",
    ("décret du 28 décembre 2020", "décret 2020-1717"),
)

# Textes d'usage quotidien dans une juridiction judiciaire, pour les magistrats et les greffes.
JUDICIAL_SCOPE: tuple[LegalText, ...] = (
    CIVIL,
    CPC,
    CPCE,
    COJ,
    PENAL,
    CPP,
    CJPM,
    TRAVAIL,
    LOI_BAUX,
    LOI_BADINTER,
    LOI_AJ,
    DECRET_AJ,
)

_OTHER_CODES: tuple[LegalText, ...] = (
    LegalText("LEGITEXT000005634379", "Code de commerce", ("c. com.",)),
    LegalText("LEGITEXT000006069565", "Code de la consommation", ("c. consom.", "c. conso.")),
    LegalText("LEGITEXT000006074096", "Code de la construction et de l'habitation", ("cch",)),
    LegalText("LEGITEXT000006074228", "Code de la route", ("c. route",)),
    LegalText("LEGITEXT000006073189", "Code de la sécurité sociale", ("css",)),
    LegalText("LEGITEXT000006072665", "Code de la santé publique", ("csp",)),
    LegalText(
        "LEGITEXT000006070158",
        "Code de l'entrée et du séjour des étrangers et du droit d'asile",
        ("ceseda",),
    ),
    LegalText("LEGITEXT000006073984", "Code des assurances", ("c. assur.",)),
    LegalText("LEGITEXT000006069577", "Code général des impôts", ("cgi",)),
    LegalText("LEGITEXT000006069583", "Livre des procédures fiscales", ("lpf",)),
    LegalText("LEGITEXT000006069414", "Code de la propriété intellectuelle", ("cpi",)),
    LegalText("LEGITEXT000006070933", "Code de justice administrative", ("cja",)),
    LegalText("LEGITEXT000006074069", "Code de l'action sociale et des familles", ("casf",)),
    LegalText("LEGITEXT000006072026", "Code monétaire et financier", ("cmf",)),
    LegalText("LEGITEXT000006071367", "Code rural et de la pêche maritime", ("c. rur.",)),
    LegalText("LEGITEXT000006074075", "Code de l'urbanisme", ("c. urb.",)),
    LegalText("LEGITEXT000006074220", "Code de l'environnement", ("c. env.",)),
    LegalText("LEGITEXT000006071191", "Code de l'éducation"),
    LegalText("LEGITEXT000023086525", "Code des transports"),
    LegalText("LEGITEXT000045476241", "Code pénitentiaire"),
    LegalText("LEGITEXT000025503132", "Code de la sécurité intérieure", ("csi",)),
    LegalText("LEGITEXT000037701019", "Code de la commande publique"),
    LegalText("LEGITEXT000006070633", "Code général des collectivités territoriales", ("cgct",)),
    LegalText("LEGITEXT000044416551", "Code général de la fonction publique", ("cgfp",)),
    LegalText("LEGITEXT000031366350", "Code des relations entre le public et l'administration", ("crpa",)),
    LegalText("LEGITEXT000006074224", "Code de l'expropriation pour cause d'utilité publique", ("c. expr.",)),
    LegalText("LEGITEXT000006070239", "Code électoral"),
    LegalText("LEGITEXT000006071570", "Code des douanes"),
)

CATALOG: tuple[LegalText, ...] = JUDICIAL_SCOPE + _OTHER_CODES
BY_ID: dict[str, LegalText] = {t.id: t for t in CATALOG}

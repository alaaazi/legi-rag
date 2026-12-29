"""Traduction d'une question courante en termes juridiques, pour la recherche seulement.

« L'arbre d'à côté dépasse chez moi » n'a presque aucun mot en commun avec l'article 673 du code civil. Un modèle
de langage propose les mots de la loi et les articles probables. Ce qu'il propose sert à chercher et n'est jamais
une source : un article absent de la base est ignoré, et la réponse reste rédigée et contrôlée à partir des textes
trouvés.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass

from legi_rag.domain.codes import JUDICIAL_SCOPE
from legi_rag.domain.ports import LanguageModel, ProviderError
from legi_rag.domain.references import ArticleReference, extract_article_references

log = logging.getLogger(__name__)
MAX_TERMS = 400  # caractères
MAX_ARTICLES = 5

REWRITE_SYSTEM = f"""Tu prépares une recherche dans des textes de droit français. Tu ne réponds pas à la question.

Textes de la base : {" ; ".join(t.name for t in JUDICIAL_SCOPE)}.

Rends :
- "termes" : la question redite avec les mots qu'emploie la loi, en 30 mots au plus. Nomme la situation \
juridique, pas l'histoire. N'écris ni durée, ni montant, ni réponse.
- "articles" : les articles de ces textes qui posent la règle demandée, 5 au plus, le plus probable d'abord, \
avec leur numéro et le nom du texte. Liste vide si tu n'en connais pas, ou si la question relève d'un autre texte.

Exemple. Question : « L'arbre d'à côté dépasse chez moi, que faire ? »
{{"termes": "branches avançant sur la propriété voisine, contraindre à les couper, distance des plantations", \
"articles": ["article 673 du code civil", "article 671 du code civil"]}}

Réponds par un objet JSON, sans autre texte."""


@dataclass(frozen=True, slots=True)
class Rewriting:
    terms: str = ""
    articles: tuple[ArticleReference, ...] = ()


def parse_rewriting(text: str) -> Rewriting:
    """Une sortie illisible donne une reformulation vide : la recherche se fait alors sur la question seule."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        data = json.loads(match.group(0)) if match else None
    except ValueError:
        data = None
    if not isinstance(data, dict):
        log.warning("reformulation illisible, la question est cherchée telle quelle")
        return Rewriting()
    terms, articles = data.get("termes"), data.get("articles")
    named = [a for a in articles if isinstance(a, str)] if isinstance(articles, list) else []
    known = {t.id for t in JUDICIAL_SCOPE}
    found = (r for name in named[:MAX_ARTICLES] for r in extract_article_references(name[:200]))
    references = {(r.key, r.text.id): r for r in found if r.text and r.text.id in known}
    return Rewriting(
        " ".join(terms.split())[:MAX_TERMS] if isinstance(terms, str) else "",
        tuple(references.values())[:MAX_ARTICLES],
    )


class QuestionRewriter:
    def __init__(self, model: LanguageModel) -> None:
        self._model = model

    def rewrite(self, question: str) -> Rewriting:
        """En cas de panne du modèle, reformulation vide : la recherche continue sans elle."""
        try:
            completion = self._model.complete(REWRITE_SYSTEM, f"Question : {question}", json_output=True)
        except ProviderError as error:
            log.warning("question non reformulée : %s", error)
            return Rewriting()
        return parse_rewriting(completion.text)

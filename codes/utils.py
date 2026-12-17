"""Text preparation shared by documents and queries."""
import re
from functools import lru_cache

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, strip_accents_unicode


def clean_text(text):
    folded = strip_accents_unicode(text.casefold())
    return re.sub(r"[^a-z0-9]+", " ", folded).strip()


@lru_cache(maxsize=1)
def _wordnet():
    try:
        from nltk.stem import WordNetLemmatizer
        lemma = WordNetLemmatizer()
        lemma.lemmatize("articles")
    except (ImportError, LookupError) as exc:
        raise ValueError(
            "For --lemmatize install nltk and run 'python -m nltk.downloader wordnet'."
        ) from exc
    return lemma


def lemmatize_text(text):
    lemma = _wordnet()
    return " ".join(lemma.lemmatize(word) for word in clean_text(text).split()
                    if word not in ENGLISH_STOP_WORDS)

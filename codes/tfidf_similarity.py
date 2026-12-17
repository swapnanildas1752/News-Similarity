"""Build the news index once and rank only the current query."""
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

if __package__:
    from .utils import clean_text, lemmatize_text
else:
    from utils import clean_text, lemmatize_text

DATASET = Path(__file__).resolve().parents[1] / "dataset" / "newsdatasets.csv"


class NewsIndex:
    def __init__(self, path=DATASET, *, lemmatize=False):
        self.articles = pd.read_csv(
            path, usecols=["headline", "short_description"], dtype=str,
            keep_default_na=False,
        )
        text = self.articles["headline"] + " " + self.articles["short_description"]
        self.vectorizer = TfidfVectorizer(
            max_features=5000, stop_words="english", dtype=np.float32,
            token_pattern=r"(?u)\b(?:[a-z0-9]{2,}|[0-9])\b",
            preprocessor=lemmatize_text if lemmatize else clean_text,
        )
        self.matrix = self.vectorizer.fit_transform(text)

    def search(self, query, top_n=10):
        if top_n <= 0 or not query.strip():
            return []
        vector = self.vectorizer.transform([query])
        if vector.nnz == 0:
            return []
        # Both operands are L2-normalized. Only matching articles get a score.
        scores = (vector @ self.matrix.T).tocsr()
        order = np.lexsort((scores.indices, -scores.data))[:top_n]
        results = []
        for k in order:
            row = self.articles.iloc[scores.indices[k]]
            results.append({
                "similarity": round(float(scores.data[k]), 3),
                "headline": row["headline"],
                "description": row["short_description"],
            })
        return results


@lru_cache(maxsize=1)
def _default_index():
    return NewsIndex()


def find_similar_articles(input_text, top_n=10):
    """Keep the original Python interface without reading the CSV at import."""
    return _default_index().search(input_text, top_n)

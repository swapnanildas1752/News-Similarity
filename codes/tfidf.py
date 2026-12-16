"""Search a local news CSV by headline or description."""
import argparse
from pathlib import Path

if __package__:
    from .tfidf_similarity import DATASET, NewsIndex
else:
    from tfidf_similarity import DATASET, NewsIndex


def display_similar_articles(articles):
    if not articles:
        print("No matching articles. Try a more specific query.")
        return
    for rank, article in enumerate(articles, 1):
        print(f"{rank}. {article['headline']}  ({article['similarity']:.3f})")
        print(article["description"], end="\n\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", help="Omit to use the prompt.")
    parser.add_argument("--csv", type=Path, default=DATASET)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--lemmatize", action="store_true", help="Use local NLTK WordNet data.")
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be at least 1")
    try:
        query = args.query if args.query is not None else input("Headline or description: ")
        if not query.strip():
            parser.error("Enter a nonempty query.")
        index = NewsIndex(args.csv, lemmatize=args.lemmatize)
        display_similar_articles(index.search(query, args.top))
    except (OSError, ValueError, EOFError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

# News similarity search

Enter a headline or a short description to find related stories in a collection of 50,000 news articles. For example, a search for `space station` brings up a story about making a sandwich in orbit.

## Sample output

![Top three headline matches and cosine scores for the query space station](demo/space-station.png)

```bash
python codes/tfidf.py "space station" --top 3
```

| Rank | Headline | Cosine similarity |
| ---: | --- | ---: |
| 1 | Astronaut Demonstrates How He Makes A PB&J Sandwich In Space | 0.789 |
| 2 | Astronaut Peggy Whitson Just Smashed Another Space Record | 0.722 |
| 3 | Skittles And Manchego Blast Off To Satisfy Space Station Crew Cravings | 0.713 |

## Try it

From the repository root, use Python 3.11.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python codes/tfidf.py "space station" --top 3
```

On Windows PowerShell, create the environment with `py -3.11 -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1`. Omit the query for an interactive prompt. The [article CSV](dataset/newsdatasets.csv) is included, so the default search runs offline after installation.

## How the ranking works

Each article combines its headline and short description. Search ignores accents on names and keeps numbers such as years and route numbers. A TF-IDF vectorizer keeps up to 5,000 terms and normalizes each row. The dot product of the query and each article gives its cosine similarity. Only positive matches appear, with ties settled by the original row order. A query with no known terms returns an empty list.

A full article-by-article comparison would require 2.5 billion scores. [The search code](codes/tfidf_similarity.py) computes a single row for the query instead. To reuse the index across several queries, run this from the repository root.

```python
from codes.tfidf_similarity import NewsIndex

index = NewsIndex()
for story in index.search("fitness tracker", top_n=3):
    print(story["similarity"], story["headline"])
```

## Optional inputs

- **WordNet** groups variants such as “cats” and “cat”. Install it once with `python -m pip install nltk` and `python -m nltk.downloader wordnet`, then run `python codes/tfidf.py "cats" --lemmatize`. The [original terminal screenshot](output.png) shows an earlier version of this search.
- **Another dataset** can be a CSV with `headline` and `short_description` columns. Pass the path with `--csv`. To convert a News Category Dataset JSON Lines file, use `python codes/tables.py input.jsonl dataset/custom.csv --limit 50000`. The converter skips blank lines and reports the source line for an invalid article. Existing CSV files are preserved.

Run the small fixture tests with `python -m unittest discover -s tests -v`.

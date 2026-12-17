"""Convert a JSON Lines export to the CSV used by the search script."""
import argparse
import csv
import json
from pathlib import Path

COLUMNS = ("category", "headline", "short_description")


def convert(source, target, limit):
    if limit < 1:
        raise ValueError("limit must be positive")
    with source.open(encoding="utf-8-sig") as rows:
        data = []
        for number, line in enumerate(rows, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {number}: {exc.msg}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"Expected an article object on line {number}")
            headline = record.get("headline")
            if not isinstance(headline, str) or not headline.strip():
                raise ValueError(f"Expected a nonempty headline on line {number}")
            article = {"headline": headline}
            for key in ("category", "short_description"):
                value = record.get(key)
                if value is not None and not isinstance(value, str):
                    raise ValueError(f"Expected text in {key} on line {number}")
                article[key] = "" if value is None else value
            data.append(article)
            if len(data) == limit:
                break
    if not data:
        raise ValueError("Empty JSON Lines file")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(data)
    return len(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, help="New CSV path (existing files are preserved)")
    parser.add_argument("--limit", type=int, default=50000)
    args = parser.parse_args()
    try:
        print(f"Wrote {convert(args.source, args.output, args.limit)} articles to {args.output}")
    except (ValueError, OSError) as error:
        parser.error(str(error))

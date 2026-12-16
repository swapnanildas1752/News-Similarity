"""Convert a JSON Lines export to the CSV used by the search script."""
import argparse
import csv
import json
from itertools import islice
from pathlib import Path

COLUMNS = ("category", "headline", "short_description")


def convert(source, target, limit):
    if limit < 1:
        raise ValueError("limit must be positive")
    with source.open(encoding="utf-8") as rows:
        data = []
        for number, line in enumerate(islice(rows, limit), 1):
            record = json.loads(line)
            if not isinstance(record, dict) or "headline" not in record:
                raise ValueError(f"Missing headline on line {number}")
            data.append({key: record.get(key, "") for key in COLUMNS})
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

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from codes.tables import convert
from codes.tfidf_similarity import NewsIndex


class TestSearch(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "news.csv"
        self.path.write_text(
            "headline,short_description\n"
            "Space flight,Rocket launch\n"
            "Space station,Orbit mission\n"
            "Local football,\n"
            ",Football\n",
            encoding="utf-8",
        )
        self.index = NewsIndex(self.path)

    def test_ranking(self):
        result = self.index.search("Rocket launch", 1)
        self.assertEqual([item["headline"] for item in result], ["Space flight"])
        self.assertGreater(result[0]["similarity"], 0)
        self.assertEqual(len(self.index.search("space")), 2)

    def test_empty_and_unknown(self):
        for query in ("", "the and", "zzzzzzzzz"):
            self.assertEqual(self.index.search(query), [])
        self.assertEqual(self.index.search("rocket", 0), [])

    def test_missing_text_and_ties(self):
        self.assertEqual(self.index.search("football")[0]["headline"], "")
        self.assertEqual(self.index.search("local")[0]["description"], "")
        self.assertEqual(self.index.search("space")[0]["headline"], "Space flight")

    def test_export(self):
        source = self.path.with_suffix(".jsonl")
        source.write_text('{"headline":"One, two"}\n{"headline":"Three"}\n', encoding="utf-8")
        out = self.path.with_name("out.csv")
        self.assertEqual(convert(source, out, 1), 1)
        with out.open(encoding="utf-8") as handle:
            self.assertEqual(list(csv.DictReader(handle))[0]["headline"], "One, two")
        with self.assertRaises(FileExistsError):
            convert(source, out, 2)


if __name__ == "__main__":
    unittest.main()

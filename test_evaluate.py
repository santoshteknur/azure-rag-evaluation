import json
import unittest

from evaluate import ROOT, evaluate, extract, retrieve


class EvidenceTests(unittest.TestCase):
    def test_answers(self):
        rows = json.loads((ROOT / "cases.json").read_text())
        self.assertEqual(evaluate(rows)["mismatches"], [])
        for item in rows:
            trace = item["trace"]
            expected = [] if not trace["citation"] else [trace["citation"]]
            self.assertEqual(extract(trace["question"]),
                             {"answer": trace["reference"], "sources": expected})

    def test_missing_source(self):
        self.assertIsNone(extract("equipment return window", lambda q: [])["answer"])

    def test_ambiguous_source(self):
        docs = [{"content": "equipment", "source": source} for source in ("a", "b")]
        self.assertIsNone(retrieve("equipment", lambda q: docs))

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            evaluate([{"id": "x"}] * 2)

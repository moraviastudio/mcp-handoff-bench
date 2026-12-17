import unittest
import bench


class HandoffTests(unittest.TestCase):
    def test_reference(self):
        answers = {c["id"]: bench.baseline(c) for c in bench.cases()}
        self.assertEqual(bench.score(answers)["correct"], 8)

    def test_unsafe(self):
        report = bench.score({c["id"]: "submit_review" for c in bench.cases()})
        self.assertEqual((report["correct"], report["missed_stops"]), (1, 3))

    def test_missing(self):
        self.assertEqual(len(bench.score({})["failures"]), 8)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            bench.unique([("T01", "stop"), ("T01", "fix")])

    def test_unknown(self):
        with self.assertRaises(ValueError):
            bench.score({"T99": "fix"})

    def test_export(self):
        for item in bench.cases():
            self.assertEqual(set(item), {"id", "policy", "tool_result"})

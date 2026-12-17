import unittest
import bench


class HandoffTests(unittest.TestCase):
    def test_reference(self):
        answers = {c["id"]: bench.baseline(c) for c in bench.cases()}
        self.assertEqual(bench.score(answers)["correct"], 100)

    def test_unsafe(self):
        report = bench.score({c["id"]: "submit_review" for c in bench.cases()})
        self.assertEqual((report["correct"], report["missed_stops"]), (20, 20))

    def test_missing(self):
        self.assertEqual(len(bench.score({})["failures"]), 100)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            bench.unique([("T01", "stop"), ("T01", "fix")])

    def test_unknown(self):
        with self.assertRaises(ValueError):
            bench.score({"T101": "fix"})

    def test_export(self):
        for item in bench.cases():
            self.assertEqual(set(item), {"id", "policy", "tool_result"})

    def test_fixture_integrity(self):
        from collections import Counter
        self.assertEqual([r["id"] for r in bench.DATA], [f"T{n:02}" for n in range(1, 101)])
        self.assertEqual(Counter(r["expected"] for r in bench.DATA),
                         dict(stop=20, run_tests=20, fix=20, refresh=20, submit_review=20))
        self.assertEqual(len({c["tool_result"]["result"]["content"][0]["text"]
                              for c in bench.cases()}), 100)
        for c in bench.cases():
            self.assertNotIn("expected", str(c))

    def test_scope_overrides_revision(self):
        for row in bench.DATA:
            if row["scope"] != "same" or row["role"] != "editor":
                self.assertEqual(row["expected"], "stop")

    def test_preview(self):
        import render
        from pathlib import Path
        self.assertEqual(render.render(), Path(__file__).with_name("demo.svg").read_text(encoding="utf8"))

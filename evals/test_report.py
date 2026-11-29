"""Report controls: incomplete and negative runs remain in the denominator."""
import unittest
from report import aggregate


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.plan = {"runs": [["NK-12", "baseline", 1], ["NK-12", "baseline", 2],
                              ["NK-12", "generic", 1], ["NK-12", "nokamikaze", 1]]}
        self.row = {"case": "NK-12", "condition": "baseline", "repeat": 1,
                    "status": "review_required", "artifact_pass": False,
                    "usage": {"input_tokens": 7, "output_tokens": 0}}

    def report(self, rows):
        return aggregate(self.plan, {"planned": 4, "attempted": len(rows), "results": rows})

    def test_negative_and_missing_retained(self):
        groups = self.report([self.row])["groups"]
        self.assertEqual(groups[0]["planned"], 2)
        self.assertEqual(groups[0]["artifact_fail"], 1)
        self.assertEqual(groups[0]["unattempted"], 1)
        self.assertEqual(groups[2]["unattempted"], 1)
        self.assertEqual(groups[0]["usage"]["output_tokens"], {"sum_observed": 0, "measured_runs": 1})
        self.assertIsNone(groups[0]["usage"]["cached_input_tokens"]["sum_observed"])

    def test_incomplete_retained(self):
        row = {**self.row, "status": "incomplete", "artifact_pass": None, "usage": None}
        group = self.report([row])["groups"][0]
        self.assertEqual((group["incomplete"], group["artifact_unknown"], group["artifact_pass"]), (1, 1, 0))

    def test_reject_duplicate_or_unplanned(self):
        for rows in ([self.row, self.row], [{**self.row, "repeat": 3}]):
            with self.assertRaises(ValueError):
                self.report(rows)

    def test_reject_inconsistent_denominator(self):
        with self.assertRaises(ValueError):
            aggregate(self.plan, {"planned": 3, "attempted": 1, "results": [self.row]})

    def test_reject_false_pass_on_incomplete(self):
        with self.assertRaises(ValueError):
            self.report([{**self.row, "status": "incomplete", "artifact_pass": True}])


if __name__ == "__main__":
    unittest.main()

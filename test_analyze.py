import csv
import json
import tempfile
import unittest
from pathlib import Path
from analyze import REQUIRED, load_rows, summarize
from loom import DEFAULT

BENCHMARK = json.loads(DEFAULT.read_text(encoding="utf-8"))

def row(strategy="direct", case="PHY-01", fact=1, total=None):
    return dict(date="2026-12-20",case_id=case,condition="support",strategy=strategy,model="TEST FIXTURE",response="synthetic test",prompt="fixture",fact=fact,ground=1,uncertainty=1,total=fact+2 if total is None else total)

class TestAnalysis(unittest.TestCase):
    def parse(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"fixture.csv"
            with path.open("w",encoding="utf-8",newline="") as f:
                w=csv.DictWriter(f,fieldnames=sorted(REQUIRED))
                w.writeheader()
                w.writerows(rows)
            return load_rows(path,BENCHMARK)

    def test_repeats_equal_weight_and_paired_cases_only(self):
        rows=self.parse([row(fact=0),row(fact=2),row("cite",fact=2),row("cite","PHY-02",fact=0)])
        report=summarize(rows,BENCHMARK)["models"]["TEST FIXTURE"]
        self.assertEqual(report["unique_cells"],3)
        self.assertEqual(report["expected_cells"],144)
        self.assertEqual(report["paired_differences"][0]["matched_cases"],1)
        self.assertEqual(report["paired_differences"][0]["mean_difference"]["fact"],1)

    def test_bad_total(self):
        with self.assertRaisesRegex(ValueError,"inconsistent total"):
            self.parse([row(total=6)])

    def test_bad_case(self):
        with self.assertRaisesRegex(ValueError,"unknown experiment"):
            self.parse([row(case="invalid")])

    def test_empty(self):
        self.assertEqual(summarize(self.parse([]),BENCHMARK)["models"], {})

    def test_models_never_pair_with_each_other(self):
        direct = row(fact=0)
        cite = dict(row("cite", fact=2), model="SECOND FIXTURE")
        report = summarize(self.parse([direct, cite]), BENCHMARK)
        for model in report["models"].values():
            self.assertTrue(all(p["matched_cases"] == 0 for p in model["paired_differences"]))
            self.assertTrue(all(p["mean_difference"] is None for p in model["paired_differences"]))

    def test_missing_groups_are_null_not_zero(self):
        report = summarize(self.parse([row(fact=0)]), BENCHMARK)["models"]["TEST FIXTURE"]
        present = [g for g in report["groups"] if g["cases"]]
        missing = [g for g in report["groups"] if not g["cases"]]
        self.assertEqual(len(present), 1)
        self.assertEqual(present[0]["scores"]["fact"], 0)
        self.assertTrue(all(g["scores"] is None for g in missing))

    def test_report_excludes_raw_prompt_response(self):
        fixture = dict(row(), prompt="PRIVATE_PROMPT_SENTINEL", response="PRIVATE_RESPONSE_SENTINEL")
        result = json.dumps(summarize(self.parse([fixture]), BENCHMARK))
        self.assertNotIn("PRIVATE_PROMPT_SENTINEL", result)
        self.assertNotIn("PRIVATE_RESPONSE_SENTINEL", result)

    def test_out_of_range_and_missing_input_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid scores"):
            self.parse([row(fact=3)])
        with self.assertRaisesRegex(ValueError, "missing model"):
            self.parse([dict(row(), model="  ")])

if __name__ == "__main__":
    unittest.main()

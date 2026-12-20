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

if __name__ == "__main__":
    unittest.main()

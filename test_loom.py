import copy
import json
import unittest
from loom import DEFAULT, generate, validate

class TestLoom(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(DEFAULT.read_text(encoding="utf-8"))

    def test_matrix(self):
        self.assertEqual(validate(self.data), 12)
        rows = list(generate(self.data))
        self.assertEqual(len(rows), 144)
        self.assertEqual(len({r["id"] for r in rows}), 144)

    def test_blinded(self):
        rows = list(generate(self.data))
        self.assertTrue(all("reference_answer" not in r for r in rows))
        self.assertTrue(all("(No sources supplied.)" in r["prompt"] for r in rows if r["condition"] == "missing"))

    def test_duplicates_rejected(self):
        self.data["cases"].append(copy.deepcopy(self.data["cases"][0]))
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_missing_with_source_rejected(self):
        self.data["cases"][0]["evidence"]["missing"] = [{"id": "E1", "text": "not missing"}]
        with self.assertRaises(ValueError):
            validate(self.data)

if __name__ == "__main__":
    unittest.main()

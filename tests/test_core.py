import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from jsonl_studio.core import dedupe, deterministic_sample, project, row_fingerprint, write_rows, stats

class JsonlTests(unittest.TestCase):
    def test_dedupe(self):
        rows, count = dedupe([{"a":1},{"a":1},{"a":2}])
        self.assertEqual((len(rows), count), (2, 1))

    def test_sample_deterministic(self):
        rows = list(range(20))
        self.assertEqual(deterministic_sample(rows, 5, 42), deterministic_sample(rows, 5, 42))

    def test_project_and_stats(self):
        self.assertEqual(project({"a":1,"b":2}, ["a"]), {"a":1})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "x.jsonl")
            write_rows([{"a":1}], str(path))
            self.assertEqual(stats(str(path))["rows"], 1)

if __name__ == "__main__":
    unittest.main()

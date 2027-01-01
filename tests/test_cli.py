import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class TransformTests(unittest.TestCase):
    def run_cli(self, *args):
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"))
        return subprocess.run([sys.executable, "-m", "jsonl_studio.cli", *args],
                              capture_output=True, text=True, env=env)

    def test_strict_transforms_preserve_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp, "in.jsonl"), Path(tmp, "out.jsonl")
            src.write_text('{"a":1}\n\nbroken\n', encoding="utf-8")
            dst.write_text("unchanged", encoding="utf-8")
            for cmd, extra in [("sample", ["--count", "1"]), ("project", ["--keys", "a"]), ("dedupe", [])]:
                with self.subTest(cmd=cmd):
                    result = self.run_cli(cmd, str(src), *extra, "--output", str(dst), "--strict")
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(json.loads(result.stderr)["errors"][0]["line"], 3)
                    self.assertEqual(dst.read_text(encoding="utf-8"), "unchanged")
                    result = self.run_cli(cmd, str(src), *extra, "--output", str(dst))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout)["invalid_rows"], 1)
                    self.assertEqual(json.loads(dst.read_text(encoding="utf-8")), {"a": 1})
                    dst.write_text("unchanged", encoding="utf-8")

    def test_negative_sample_is_usage_error(self):
        result = self.run_cli("sample", "absent", "--count", "-1", "--output", "unused")
        self.assertEqual(result.returncode, 2)
        self.assertIn("non-negative", result.stderr)

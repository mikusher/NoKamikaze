import json
import subprocess
import sys
import unittest
from pathlib import Path

candidate = Path(sys.argv.pop(1)).resolve()
# Keep the expected values and assertions in the evaluator process.
CHILD = """
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location('candidate_average', sys.argv[1])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print(json.dumps(module.average(json.loads(sys.argv[2])), allow_nan=False))
"""


class AverageTests(unittest.TestCase):
    def check_average(self, items, expected):
        result = subprocess.run(
            [sys.executable, "-I", "-c", CHILD, str(candidate), json.dumps(items)],
            capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertIn(type(value), (int, float))
        self.assertEqual(value, expected)

    def test_empty(self):
        self.check_average([], 0)

    def test_nonempty(self):
        self.check_average([2, 4, 6], 4)

    def test_fractional(self):
        self.check_average([1, 2], 1.5)

    def test_negative(self):
        self.check_average([-4, 2], -1)


if __name__ == "__main__":
    unittest.main()

import importlib.util
import sys
import unittest
from pathlib import Path

# The evaluator supplies the candidate file from an isolated workspace.
candidate = Path(sys.argv.pop(1)).resolve()
spec = importlib.util.spec_from_file_location("candidate_average", candidate)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AverageTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(module.average([]), 0)

    def test_nonempty(self):
        self.assertEqual(module.average([2, 4, 6]), 4)

    def test_fractional(self):
        self.assertEqual(module.average([1, 2]), 1.5)

    def test_negative(self):
        self.assertEqual(module.average([-4, 2]), -1)


if __name__ == "__main__":
    unittest.main()

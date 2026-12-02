import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day02 import part1, part2


class Day02Tests(unittest.TestCase):
    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part2_sample(self) -> None:
        self.assertEqual(part2(""), 0)


if __name__ == "__main__":
    unittest.main()

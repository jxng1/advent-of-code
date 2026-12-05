import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day05 import part1, part2


class Day05Tests(unittest.TestCase):

    def test_part1_sample(self) -> None:
        self.assertEqual(part1("[9] [*9] [/2] [1->9] [oct] [bksp]"), 4268)

    def test_part2_sample(self) -> None:
        self.assertEqual(part2("[9] [*9] [/2] [1->9] [oct] [bksp]"), 35332647)


if __name__ == "__main__":
    unittest.main()

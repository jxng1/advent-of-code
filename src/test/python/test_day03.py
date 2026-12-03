import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day03 import part1, part2


class Day03Tests(unittest.TestCase):
    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    def test_part1_counts_axis_aligned_square_once(self) -> None:
        self.assertEqual(part1("##\n##"), 1)

    def test_part1_does_not_count_rotated_square(self) -> None:
        self.assertEqual(part1("..#..\n.....\n#...#\n.....\n..#.."), 0)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part2_sample(self) -> None:
        self.assertEqual(part2(""), 0)

    def test_part2_counts_axis_aligned_square(self) -> None:
        self.assertEqual(part2("##\n##"), 1)

    def test_part2_counts_arbitrarily_rotated_square(self) -> None:
        self.assertEqual(part2("...#.\n.#...\n....#\n..#.."), 1)


if __name__ == "__main__":
    unittest.main()

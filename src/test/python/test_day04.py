import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day04 import part1, part2, smallest_pattern_size


class Day04Tests(unittest.TestCase):
    def test_part1_counts_a_row_with_a_nontrivial_pattern_once(self) -> None:
        self.assertEqual(part1("y?r???"), 1)

    def test_part1_does_not_count_a_row_without_a_shorter_pattern(self) -> None:
        self.assertEqual(part1("abcd"), 0)

    def test_smallest_pattern_size_with_wildcards(self) -> None:
        self.assertEqual(smallest_pattern_size("y?r???"), 3)

    def test_all_wildcards_fit_a_single_character_pattern(self) -> None:
        self.assertEqual(smallest_pattern_size("????"), 1)

    def test_pattern_size_can_be_the_full_text_length(self) -> None:
        self.assertEqual(smallest_pattern_size("abcd"), 4)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part2_sample(self) -> None:
        self.assertEqual(part2(""), 0)


if __name__ == "__main__":
    unittest.main()

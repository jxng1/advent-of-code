import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day08 import part1, part2


class Day08Tests(unittest.TestCase):
    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    def test_part2_matches_materialized_sequence(self) -> None:
        seed = "abcdef"
        pattern = seed
        idx = 0
        splice = 1
        while len(pattern) < 80:
            pattern += pattern[idx : idx + splice][::-1]
            idx += 1
            splice += 1

        for start in (1, 6, 7, 9, 20, 64):
            with self.subTest(start=start):
                input_data = (
                    f"Seed: {seed}\nPassword start: {start}\nPassword length: 8"
                )
                self.assertEqual(part2(input_data), pattern[start - 1 : start + 7])

    def test_part2_handles_large_start(self) -> None:
        input_data = (
            "Seed: vfdshmpk\n" "Password start: 100000000001666\n" "Password length: 16"
        )
        self.assertEqual(part2(input_data), "vkpmshfdvkppdshf")


if __name__ == "__main__":
    unittest.main()

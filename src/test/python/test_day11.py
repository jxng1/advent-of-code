import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day11 import parse, part1, part2, solve


class Day11Tests(unittest.TestCase):
    def test_parse_instructions(self) -> None:
        eqs = parse(
            "acc = acc + 420855350\n"
            "acc = acc + -70952717425639 if acc > 37687187552451\n"
            "acc = 1040415661077 - acc"
        )
        self.assertEqual(
            eqs,
            [
                (1, 420855350, None),
                (1, -70952717425639, (">", 37687187552451)),
                (-1, 1040415661077, None),
            ],
        )

    def test_solve_respects_strict_conditions(self) -> None:
        eqs = [
            (1, 10, (">", 5)),
            (1, 100, (">", 15)),
            (1, 20, ("<", 30)),
            (1, 200, ("<", 25)),
        ]
        self.assertEqual(solve(5, eqs), 25)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part2_sample(self) -> None:
        self.assertEqual(part2(""), 0)


if __name__ == "__main__":
    unittest.main()

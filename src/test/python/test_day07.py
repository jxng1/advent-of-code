import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day07 import parse, part1, part2


class Day07Tests(unittest.TestCase):
    def test_parse_returns_keyed_dict(self) -> None:
        self.assertEqual(parse("SHOVEL at 1,2"), {"SHOVEL": (1, 2)})

    def test_part1_resolves_target_coordinates(self) -> None:
        input_data = "\n".join(
            (
                "A is at 2,4",
                "B is +3,-1 from A",
                "SHOVEL is between A and B",
            )
        )

        self.assertEqual(part1(input_data), "7/2,7/2")

    def test_part1_solves_cyclic_and_duplicate_constraints(self) -> None:
        input_data = "\n".join(
            (
                "A is at 2,4",
                "B is at 8,10",
                "SHOVEL is between A and M",
                "M is between SHOVEL and B",
                "M is +4,+4 from A",
            )
        )

        self.assertEqual(part1(input_data), "4,6")

    def test_part2_solves_cyclic_and_duplicate_constraints(self) -> None:
        input_data = "\n".join(
            (
                "A is at 2,4",
                "B is at 8,10",
                "X is between A and M",
                "M is between X and B",
                "M is +4,+4 from A",
            )
        )

        self.assertEqual(part2(input_data), "4,6")

    def test_part2_accepts_inline_coordinate_operand(self) -> None:
        input_data = "\n".join(("A is at 2,4", "X is between A and 8,10"))

        self.assertEqual(part2(input_data), "5,7")

    def test_part2_reports_underdetermined_target(self) -> None:
        with self.assertRaisesRegex(ValueError, "underdetermined"):
            part2("X is +1,+2 from H")

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part2_sample(self) -> None:
        self.assertEqual(part2(""), 0)


if __name__ == "__main__":
    unittest.main()

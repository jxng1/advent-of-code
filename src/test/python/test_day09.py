import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day09 import fix, part1, part2


class Day09Tests(unittest.TestCase):
    def test_fix_infers_missing_straight_pipe(self) -> None:
        grid = [list(row) for row in ("F.7", "|#|", "L-J")]

        self.assertEqual(fix(grid), [list(row) for row in ("F-7", "|#|", "L-J")])

    def test_part1_sums_known_and_inferred_trace_times(self) -> None:
        self.assertEqual(part1("F.7\n|#|\nL-J"), 50104)

    def test_part1_does_not_replace_obstruction_corners(self) -> None:
        self.assertEqual(part1("###\n###\n###"), 0)

    def test_part2_repairs_damaged_tiles_into_one_circuit(self) -> None:
        grid = "F..7\n|##|\nL--J"

        self.assertEqual(part2(grid), 84116)

    def test_part2_branches_when_local_rules_leave_multiple_shapes(self) -> None:
        grid = "....\n....\n....\n...."

        self.assertEqual(part2(grid), 136253)

    def test_part2_rejects_multiple_disconnected_circuits(self) -> None:
        grid = "F-7#F-7\n|#|#|#|\nL-J#L-J"

        with self.assertRaisesRegex(ValueError, "connected circuit"):
            part2(grid)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part2_sample(self) -> None:
        self.assertEqual(part2(""), 0)


if __name__ == "__main__":
    unittest.main()

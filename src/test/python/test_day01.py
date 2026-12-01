import sys
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))

from aoc26.day01 import part1, part2
from aoc26.input_reader import read_input_lines
from aoc26.logger import get_logger

class Day01Tests(unittest.TestCase):
    def test_read_input_lines_splits_lines(self) -> None:
        with patch("aoc26.input_reader.read_input", return_value="first\nsecond\n"):
            self.assertEqual(read_input_lines(2026, 1), ["first", "second"])

    def test_logger_emits_info_messages(self) -> None:
        logger = get_logger("aoc26.test")
        with self.assertLogs(logger, level="INFO") as captured:
            logger.info("ready")
        self.assertIn("ready", captured.output[0])

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part1_sample(self) -> None:
        self.assertEqual(part1(""), 0)

    @unittest.skip("Add the puzzle's sample input and expected answer.")
    def test_part2_sample(self) -> None:
        self.assertEqual(part2(""), 0)

if __name__ == "__main__":
    unittest.main()

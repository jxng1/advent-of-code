import ast
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from new_day import create_day, resolve_target

class NewDayTests(unittest.TestCase):
    def test_creates_solution_test_and_input_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)

            created_files = create_day(2, 2026, root)

            source_path = root / "src" / "main" / "python" / "aoc26" / "day02.py"
            test_path = root / "src" / "test" / "python" / "test_day02.py"
            input_path = root / "src" / "main" / "resources" / "2026" / "day2.txt"
            package_init_path = source_path.parent / "__init__.py"
            self.assertEqual(
                set(created_files),
                {source_path, test_path, input_path, package_init_path}
            )
            self.assertIn(
                "read_input(2026, 2)",
                source_path.read_text(encoding="utf-8")
            )
            source = source_path.read_text(encoding="utf-8")
            ast.parse(source)
            self.assertIn("from time import perf_counter", source)
            self.assertIn(
                'logger.info("Part 1: %s (%.3f ms)", result, elapsed_ms)',
                source
            )
            self.assertIn(
                'logger.info("Part 2: %s (%.3f ms)", result, elapsed_ms)',
                source
            )
            ast.parse(test_path.read_text(encoding="utf-8"))
            self.assertIn(
                "from aoc26.day02 import part1, part2",
                test_path.read_text(encoding="utf-8")
            )
            self.assertEqual(input_path.read_text(encoding="utf-8"), "")

    def test_does_not_overwrite_existing_solution(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source_path = root / "src" / "main" / "python" / "aoc26" / "day03.py"
            source_path.parent.mkdir(parents=True)
            source_path.write_text("keep this file", encoding="utf-8")

            with self.assertRaises(FileExistsError):
                create_day(3, 2026, root)

            self.assertEqual(source_path.read_text(encoding="utf-8"), "keep this file")
            self.assertFalse(
                (root / "src" / "test" / "python" / "test_day03.py").exists()
            )

    def test_uses_year_in_package_name(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)

            create_day(5, 2027, root)

            source_path = root / "src" / "main" / "python" / "aoc27" / "day05.py"
            test_path = root / "src" / "test" / "python" / "test_day05.py"
            package_init_path = source_path.parent / "__init__.py"
            self.assertTrue(package_init_path.is_file())
            self.assertIn(
                "from aoc.input_reader import read_input",
                source_path.read_text(encoding="utf-8")
            )
            self.assertIn(
                "from aoc27.day05 import part1, part2",
                test_path.read_text(encoding="utf-8")
            )

    def test_rejects_days_outside_the_calendar(self) -> None:
        with self.assertRaises(ValueError):
            create_day(26, 2026, Path(tempfile.gettempdir()))

    def test_selects_current_year_and_day_in_december(self) -> None:
        self.assertEqual(
            resolve_target(date(2026, 12, 2), False, None, None),
            (2026, 2)
        )

    def test_rejects_automatic_selection_outside_december(self) -> None:
        with self.assertRaisesRegex(ValueError, "only available in December"):
            resolve_target(date(2026, 11, 30), False, None, None)

    def test_force_uses_the_supplied_day_and_year(self) -> None:
        self.assertEqual(resolve_target(date(2026, 11, 30), True, 4, 2025), (2025, 4))

    def test_force_requires_day_and_year(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires both --day and --year"):
            resolve_target(date(2026, 11, 30), True, 4, None)

if __name__ == "__main__":
    unittest.main()

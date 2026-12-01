import argparse
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def validate_target(day: int, year: int) -> None:
    if not 1 <= day <= 25:
        raise ValueError("Day must be between 1 and 25.")
    if year < 1:
        raise ValueError("Year must be a positive number.")

def resolve_target(
    current_date: date,
    force: bool,
    day: int | None,
    year: int | None
) -> tuple [ int , int ]:
    if force:
        if day is None or year is None:
            raise ValueError("--force requires both --day and --year.")
        validate_target(day, year)
        return year, day

    if day is not None or year is not None:
        raise ValueError("--day and --year can only be used with --force.")
    if current_date.month != 12:
        raise ValueError(
            "Automatic day selection is only available in December. "
            "Use --force --day DAY --year YEAR to choose manually."
        )

    validate_target(current_date.day, current_date.year)
    return current_date.year, current_date.day

def create_day(day: int, year: int, root: Path = ROOT) -> list [ Path ]:
    validate_target(day, year)

    day_name = f"day{day:02d}"
    package_name = f"aoc{year % 100:02d}"
    source_path = (root / "src" / "main" / "python" / package_name / f"{day_name}.py")
    test_path = root / "src" / "test" / "python" / f"test_{day_name}.py"
    input_path = root / "src" / "main" / "resources" / str(year) / f"day{day}.txt"
    package_init_path = source_path.parent / "__init__.py"
    existing_files = [path for path in (source_path, test_path) if path.exists()]
    if existing_files:
        paths = ", ".join(str(path) for path in existing_files)
        raise FileExistsError(f"Refusing to overwrite existing files: {paths}")

    source_path.parent.mkdir(parents=True, exist_ok=True)
    test_path.parent.mkdir(parents=True, exist_ok=True)
    input_path.parent.mkdir(parents=True, exist_ok=True)

    source_lines = [
        "from aoc.input_reader import read_input",
        "from aoc.logger import get_logger",
        "from time import perf_counter",
        "",
        "",
        "def part1(input_data: str) -> int | str:",
        '    raise NotImplementedError("Implement the solution for part 1.")',
        "",
        "",
        "def part2(input_data: str) -> int | str:",
        '    raise NotImplementedError("Implement the solution for part 2.")',
        "",
        "",
        "def main() -> None:",
        "    logger = get_logger(__name__)",
        f"    input_data = read_input({year}, {day})",
        "",
        "    start = perf_counter()",
        "    result = part1(input_data)",
        "    elapsed_ms = (perf_counter() - start) * 1000",
        '    logger.info("Part 1: %s (%.3f ms)", result, elapsed_ms)',
        "",
        "    start = perf_counter()",
        "    result = part2(input_data)",
        "    elapsed_ms = (perf_counter() - start) * 1000",
        '    logger.info("Part 2: %s (%.3f ms)", result, elapsed_ms)',
        "",
        "",
        'if __name__ == "__main__":',
        "    main()"
    ]
    source_path.write_text("\n".join(source_lines) + "\n", encoding="utf-8")

    test_lines = [
        "import sys",
        "import unittest",
        "from pathlib import Path",
        "",
        'sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main" / "python"))',
        "",
        f"from {package_name}.{day_name} import part1, part2",
        "",
        "",
        f"class Day{day:02d}Tests(unittest.TestCase):",
        "    @unittest.skip(\"Add the puzzle's sample input and expected answer.\")",
        "    def test_part1_sample(self) -> None:",
        '        self.assertEqual(part1(""), 0)',
        "",
        "    @unittest.skip(\"Add the puzzle's sample input and expected answer.\")",
        "    def test_part2_sample(self) -> None:",
        '        self.assertEqual(part2(""), 0)',
        "",
        "",
        'if __name__ == "__main__":',
        "    unittest.main()"
    ]
    test_path.write_text("\n".join(test_lines) + "\n", encoding="utf-8")

    created_files = [source_path, test_path]
    if not package_init_path.exists():
        package_init_path.write_text(
            f'"""Advent of Code {year} solutions."""\n',
            encoding="utf-8"
        )
        created_files.append(package_init_path)
    if not input_path.exists():
        input_path.write_text("", encoding="utf-8")
        created_files.append(input_path)
    return created_files

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create Advent of Code day files for the current date."
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="allow manual day and year selection outside December"
    )
    parser.add_argument("-d", "--day", type=int, help="day number to create (1-25)")
    parser.add_argument("-y", "--year", type=int, help="year to create")
    args = parser.parse_args()

    try:
        year, day = resolve_target(date.today(), args.force, args.day, args.year)
        created_files = create_day(day, year)
    except (FileExistsError, ValueError) as error:
        parser.error(str(error))

    for path in created_files:
        print(f"Created {path.relative_to(ROOT)}")

if __name__ == "__main__":
    main()

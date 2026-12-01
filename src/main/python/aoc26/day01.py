from aoc26.input_reader import read_input
from aoc26.logger import get_logger

def part1(input_data: str) -> int | str:
    raise NotImplementedError("Implement the solution for part 1.")

def part2(input_data: str) -> int | str:
    raise NotImplementedError("Implement the solution for part 2.")

def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 1)

    logger.info("Part 1: %s", part1(input_data))
    logger.info("Part 2: %s", part2(input_data))

if __name__ == "__main__":
    main()

from aoc.input_reader import read_input
from aoc.logger import get_logger
from collections import Counter
from math import prod
from time import perf_counter

def part1(input_data: str) -> int | str:
    return prod(
        map(
            int,
            (value for value, _ in Counter(input_data.strip().splitlines()).most_common(3))
        )
    )

def part2(input_data: str) -> int | str:
    return prod(
        map(
            int,
            (value for value, _ in Counter(input_data.strip().splitlines()).most_common()[-3:])
        )
    )

def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 1)

    start = perf_counter()
    result = part1(input_data)
    elapsed_ms = (perf_counter() - start) * 1000
    logger.info("Part 1: %s (%.3f ms)", result, elapsed_ms)

    start = perf_counter()
    result = part2(input_data)
    elapsed_ms = (perf_counter() - start) * 1000
    logger.info("Part 2: %s (%.3f ms)", result, elapsed_ms)

if __name__ == "__main__":
    main()

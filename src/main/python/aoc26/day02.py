from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter
from functools import reduce

def part1(input_data: str) -> int:
    pattern = "roygbv"
    
    def dist(f: int, t: str) -> int:
        dist =  (pattern.index(t) - f + 1) % len(pattern)
        return len(pattern) if (dist == 0) else dist
    
    # A more functional approach!
    return reduce(
        lambda acc, it: acc + dist(acc, it),
        input_data,
        1,
    ) - 1

def part2(input_data: str) -> int | str:    
    # This was the immediate first-pass I could think of, so
    # keeping it in here for funny (~0.03ms) memory!
    # return (input_data.count("r") * 6) + 5 + ((input_data.count("v") - 1) * 6) + 5 + (
    #     (input_data.count("b") - 1) * 6
    # ) + 5 + ((input_data.count("g") - 1) * 6) + 5 + (
    #     (input_data.count("y") - 1) * 6
    # ) + 5 + ((input_data.count("o") - 1) * 6)

    # This is the simplified equation of the commented above
    return 6 * sum(input_data.count(c) for c in "roygbv") - 5

def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 2)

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

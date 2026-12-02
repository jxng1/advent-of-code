from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter

def part1(input_data: str) -> int:
    indices = {color: i for i, color in enumerate("roygbv")}
    n = len(indices)

    # "one"-liner of below, assumes start at red
    return (
        (indices[input_data[0]] - indices["r"]) % n
    ) + sum((indices[color] - indices[prev_color] - 1) % n + 1 for prev_color, color in zip(input_data.strip(), input_data.strip()[1:]))

def part2(input_data: str) -> int | str:
    # Actually no need to do anything extra! The 'count - 1 *' saves us because if the colour doesn't exist
    # like 'y' in the input, we actually correctly clean up after ourselves, it does mean requiring the
    # + 5 at each add as opposed to removing it at the end though unless we get the keys that actually
    # exist and did a n * len(pattern)
    
    # Really funny (~0.03ms) runtime though!
    return (input_data.count("r") * 6) + 5 + ((input_data.count("v") - 1) * 6) + 5 + (
        (input_data.count("b") - 1) * 6
    ) + 5 + ((input_data.count("g") - 1) * 6) + 5 + (
        (input_data.count("y") - 1) * 6
    ) + 5 + ((input_data.count("o") - 1) * 6)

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

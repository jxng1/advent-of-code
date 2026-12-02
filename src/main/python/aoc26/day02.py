from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter

indices = {color: i for i, color in enumerate("roygbv")}
n = len(indices)

def part1(input_data: str) -> int:
    # "one"-liner of below, again assumes start at red
    return (
        (indices[input_data[0]] - indices["r"]) % n
    ) + sum((indices[color] - indices[prev_color] - 1) % n + 1 for prev_color, color in zip(input_data.strip(), input_data.strip()[1:]))

    # total = 0
    # previous = indices[input_data[0]] - indices["r"]

    # for color in input_data.strip():
    #     current = indices[color]
    #     total += (current - previous - 1) % n + 1
    #     previous = current

    # return total

def part2(input_data: str) -> int | str:
    # Assumes all colours are present, and we're starting from red
    # To fix it for both cases we can check for count and also
    # shift the start point e.g. if it was blue we would use bgyorv instead, etc
    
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

from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter
from itertools import product
from collections.abc import Callable


def make(token: str) -> Callable[[int], int]:
    instruction = token[1:-1]

    if instruction.startswith(("*", "/")):
        operand = int(instruction[1:])
        return (lambda x: x * operand) if instruction[0] else (lambda x: x // operand)
    elif "->" in instruction:
        l, r = instruction.split("->")
        return lambda x: int(str(x).replace(l, r))
    elif instruction == "oct":
        return lambda x: int(oct(x)[2:])
    elif instruction == "bksp":
        return lambda x: x // 10
    else:
        return lambda x: x * 10 + int(instruction)


def part1(input_data: str) -> int | str:
    instructions = [make(token) for token in input_data.split()]

    reached = set()
    for s in product(instructions, repeat=3):
        v = 0
        for op in s:
            v = op(v)
        reached.add(v)

    # print(f"Reachable: {reached}")

    return sum(reached)


def part2(input_data: str) -> int | str:
    instructions = [make(token) for token in input_data.split()]

    reached = set()
    queue = {0}

    while queue:
        c = queue.pop()
        reached.add(c)

        for op in instructions:
            n = op(c)

            if n > 9999:
                continue  # ignore
            if n not in reached and n not in queue:
                queue.add(n)

    # print(f"Reachable: {reached}")

    return sum(reached)


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 5)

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

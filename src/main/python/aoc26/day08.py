from aoc.input_reader import read_input
from aoc.logger import get_logger
from math import isqrt
from time import perf_counter


def _char_at(seed: str, pos: int) -> str:
    # we work backwards from the position to find the location of that character
    # within the seed

    # so taking position 25 with the input seed
    # it would be v, since it's reversed it came from pos 8
    # which itself comes from position 0, therefore we've found
    # the character's index in the seed
    # 25 -> 8 -> 0 -> v

    # the maths behind it
    # finds which append contains dist through triangular number: n * (n + 1) / 2 == T(n)
    # so we need the largest n for which n * (n + 1) / 2 <= dist
    # solving the inequality gives n <= (sqrt(8 * dist + 1) - 1) / 2, proof below
    # n^2 + n <= 2 * dist
    # n^2 - n - 2*dist <= 0(quadratic)
    # (-b +- sqrt(b^2 - 4ac)) / 2a ergo
    # n = (-1 +- sqrt(1^2 + 4*(2*dist))) / 2(1) =>
    # neg root is below zero and so can be discarded
    # n = floor((sqrt(1 + 8*dist) -(+) 1) / 2) =>
    # n = isqrt(1 + 8*dist) - 1) // 2

    # chunk finds the position where n starts appending by using triangular sequence
    # pos gets rewound through the generated chunk to the earlier character copied there
    # e.g. n = 5, chunk = 23, pos = 25 -> target is 2 characters into the chunk, so it maps
    # back to 23 + 2 * 5 - 25 = 8, that is still >= len(seed) so it does it again, which maps
    # back to 0

    while pos >= len(seed):
        dist = pos - len(seed)
        n = (isqrt(8 * dist + 1) - 1) // 2
        chunk = len(seed) + n * (n + 1) // 2
        pos = chunk + 2 * n - pos

    return seed[pos]


def part1(input_data: str) -> int | str:
    seed, start, length = input_data.splitlines()

    seed = seed.split(" ")[-1]
    start = 1666
    length = int(length.split(" ")[-1])

    total = start + length

    pattern = seed

    splice = 1
    idx = 0

    # this is an "intuitive" naive approach that builds the string, as the password start gets bigger
    # we won't be able to do something like this
    # print(f"Total length required: {total}")
    while len(pattern) < total:
        pattern += pattern[idx : idx + splice][::-1]
        idx += 1
        splice += 1

    # print(f"Pattern: {pattern}")
    # for i in enumerate(pattern):
    #     print(i)
    # indexing from 0 so need to shift
    return pattern[start - 1 : total - 1]


def part2(input_data: str) -> int | str:
    seed, start, length = input_data.splitlines()

    seed = seed.split()[-1]
    start = int(start.split()[-1])
    length = int(length.split()[-1])

    return "".join(
        _char_at(seed, position) for position in range(start - 1, start + length - 1)
    )


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 8)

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

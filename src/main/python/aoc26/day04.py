from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter

def repeats(s: str) -> bool:
    r = s[0]

    for c in s:
        if (c == r or c == "?"):
            pass
        elif r == "?":
            r = c
        else:
            return False
    return True

def smallest(s: str) -> int:
    for i in range(largest := len(s)):
        found = True
        for j in range(i + 1):            
            if not repeats(s[j::i + 1]):
                found = False
                break

        if found:
            return i + 1

    return largest

def part1(input_data: str) -> int | str:
    total = 0

    for row in input_data.splitlines():
        total += smallest(row)

    return total

def part2(input_data: str) -> int | str:    
    return smallest("".join(input_data.splitlines()))

def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 4)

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

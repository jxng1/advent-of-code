from aoc.input_reader import read_input
from aoc.logger import get_logger
from itertools import combinations
from time import perf_counter

def part1(input_data: str) -> int | str:
    matrix = [list(line) for line in input_data.splitlines()]
    points = [
        (i, j)
        for i, row in enumerate(matrix)
        for j, char in enumerate(row)
        if char == "#"
    ]
    point_set = set(points)
    squares: set [ frozenset [ tuple [ int , int ] ] ] = set()

    for p1, p2 in combinations(points, 2):
        if abs(p2[0] - p1[0]) != abs(p2[1] - p1[1]):
            continue

        p3 = (p1[0], p2[1])
        p4 = (p2[0], p1[1])
        if p3 in point_set and p4 in point_set:
            squares.add(frozenset((p1, p2, p3, p4)))

    return len(squares)

def part2(input_data: str) -> int | str:
    matrix = [list(line) for line in input_data.splitlines()]
    points = [
        (i, j)
        for i, row in enumerate(matrix)
        for j, char in enumerate(row)
        if char == "#"
    ]
    point_set = set(points)
    squares: set [ frozenset [ tuple [ int , int ] ] ] = set()

    for p1, p2 in combinations(points, 2):
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]

        for dir in (1, -1):
            # Squares need adjacent sides that are perpendicular
            # so using (dr, dc) and rotating it 90 deg we can get
            # (-dc, dr) or (dc, -dr) then form new points 
            p_row = -dy * dir
            p_col = dx * dir
            p3 = (p1[0] + p_row, p1[1] + p_col)
            p4 = (p2[0] + p_row, p2[1] + p_col)

            if p3 in point_set and p4 in point_set:
                squares.add(frozenset((p1, p2, p3, p4)))

    return len(squares)

def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 3)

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

from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter

Conditional = tuple[str, int]
Equation = tuple[int, int, Conditional | None]
Interval = tuple[int, int]  # inclusive (low, high)

INF = float("inf")


def parse(input: str) -> list[Equation]:
    return [
        (
            1 if vals[2] == "acc" else -1,
            int(vals[4]) if vals[2] == "acc" else int(vals[2]),
            (vals[-2], int(vals[-1])) if len(vals) > 5 else None,
        )
        for line in input.splitlines()
        if (vals := line.split())
    ]


# solves each equation sequentially
def solve(start: int, eqs: list[Equation]) -> int:
    for dir, val, conditional in eqs:
        if conditional is not None:
            if (conditional[0] == ">" and start <= conditional[1]) or (
                conditional[0] == "<" and start >= conditional[1]
            ):
                continue

        start = val - start if dir == -1 else start + val

    return start


# sorts the intervals and fuses any that overlap or touch
# e.g. [(1, 3), (4, 6), (9, 11)] -> [(1, 6), (9, 11)]
def merge(intervals: list[Interval]) -> list[Interval]:
    merged: list[Interval] = []

    for low, high in sorted(intervals):
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))

    return merged


# keeps only the part of each interval that lies inside [low, high]
def clip(intervals: list[Interval], low: float, high: float) -> list[Interval]:
    return [
        (max(a, low).__floor__(), min(b, high).__floor__())
        for a, b in intervals
        if max(a, low) <= min(b, high)
    ]


# works backwards through the equations, starting from the set {target}:
# we undo each instruction(last to first) to get the set of values that lead to it
# the set is stored as intervals so it stays small when it holds millions of values
def count_locations(target: int, eqs: list[Equation]) -> int:
    ids = [(target, target)]

    for dir, val, conditional in reversed(eqs):
        # every x where this instruction's operation (ignoring any condition) lands inside ids
        if dir == 1:
            # x + val in ids -> x in ids - val
            reached = [(low - val, high - val) for low, high in ids]
        else:
            # val - x in ids -> x in val - ids(the interval is mirrored)
            reached = [(val - high, val - low) for low, high in ids]

        if conditional is None:
            ids = merge(reached)
            continue

        sym, c = conditional

        # the instruction only runs where the condition holds, everywhere else acc is unchanged
        if sym == ">":
            runs, skips = (c + 1, INF), (-INF, c)
        else:
            runs, skips = (-INF, c - 1), (c, INF)

        # x runs the operation and lands in ids, OR x skips it and is already in ids
        ids = merge(clip(reached, *runs) + clip(ids, *skips))

    return sum(high - low + 1 for low, high in ids)


def part1(input_data: str) -> int | str:
    return solve(2026, parse(input_data))


def part2(input_data: str) -> int | str:
    return count_locations(2026, parse(input_data))


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 11)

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

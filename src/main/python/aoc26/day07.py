import re
from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter
from math import trunc

# a coord or another point
PointOperand = str | tuple[int, int]
# (value, dict of coefficients, point operand)
LinearEquation = tuple[str, dict[str, int], PointOperand]


def _parse_point_operand(token: str) -> PointOperand:
    match = re.fullmatch(r"([+-]?\d+),([+-]?\d+)", token)
    if match:
        return int(match.group(1)), int(match.group(2))
    return token


# parses a linear eq using the rule
def _parse_linear_equation(line: str) -> LinearEquation:
    line = line.strip()

    match = re.fullmatch(r"(\S+)\s+is\s+at\s+([+-]?\d+),([+-]?\d+)", line)
    if match:
        name, x, y = match.groups()
        # a coord e.g. A is at 5,2 -> (A, {A, 1}, (5, 2))
        return name, {name: 1}, (int(x), int(y))

    match = re.fullmatch(
        r"(\S+)\s+is\s+([+-]?\d+),([+-]?\d+)\s+from\s+(\S+)",
        line,
    )
    if match:
        name, dx, dy, reference = match.groups()
        coefficients = {name: 1}
        coefficients[reference] = coefficients.get(reference, 0) - 1

        # from e.g. B is +100,+20 from A -> (B, {B:1, A: -1}, (100, 20)) because 1*B + -1*A = (100,20)
        return (
            name,
            {key: value for key, value in coefficients.items() if value},
            (
                int(dx),
                int(dy),
            ),
        )

    match = re.fullmatch(r"(\S+)\s+is\s+between\s+(\S+)\s+and\s+(\S+)", line)
    if match:
        name, left, right = match.groups()
        coefficients = {name: 2}
        rhs = [0, 0]
        for token in (left, right):
            operand = _parse_point_operand(token)

            if isinstance(operand, str):
                # between another eq
                coefficients[operand] = coefficients.get(operand, 0) - 1
            else:
                # or a point
                rhs[0] += operand[0]
                rhs[1] += operand[1]
                
        # between e.g. C is between A and B -> (C, {C:2, A:-1, B:-1}, (0,0)) because 2*C + -1*A + -1*B = (0,0)
        return (
            name,
            {key: value for key, value in coefficients.items() if value},
            (
                rhs[0],
                rhs[1],
            ),
        )

    raise ValueError(f"unrecognised point constraint: {line}")


def _solve_target(input_data: str, target: str) -> str:
    eqs = [
        _parse_linear_equation(line) for line in input_data.splitlines() if line.strip()
    ]

    # print("Equations:")
    # for eq in equations:
    # print(f"{eq}")

    pn = sorted(
        {name for name, _, _ in eqs} | {name for _, coefs, _ in eqs for name in coefs}
    )
    pi = {name: index for index, name in enumerate(pn)}
    rows = []

    for _, coefs, rhs in eqs:
        row = {pi[name]: value for name, value in coefs.items() if value}
        rows.append((row, (rhs[0], rhs[1])))

    pr: dict[int, int] = {}
    n = 0
    for column in range(len(pn)):
        # squashes the equations for each point name by gaussian elim
        # for each row that has a non-zero coef, by moving it into the the row n
        # which increments for each solved
        # and attempting to "solve" as much of it as possible
        # e.g. 2X - A - C = (0, 0) might be {A: -1, C: -1, X: 2}
        # once A = (2,4) and C = (10, 12), the row of 2X - A - C = (0, 0)
        # it simplifies to 2X = (12, 16), and therefore X = (6,8)
        pivot = next(
            (ri for ri in range(n, len(rows)) if rows[ri][0].get(column, 0)),
            None,
        )
        print(f"Pivot: {pivot}")
        if pivot is None:
            continue

        rows[n], rows[pivot] = rows[pivot], rows[n]
        coefs, rhs = rows[n]
        pv = coefs[column]
        coefs = {index: value / pv for index, value in coefs.items()}
        rhs = (rhs[0] / pv, rhs[1] / pv)
        rows[n] = coefs, rhs

        for ri, (oc, o_rhs) in enumerate(rows):
            if ri == n:
                continue
            factor = oc.get(column, 0)

            if not factor:
                continue

            # update the coeffs by the factor(calculated from the pivot coef that turns it into the base)
            updated = dict(oc)
            for index, value in coefs.items():
                updated_value = updated.get(index, 0) - factor * value
                if updated_value:
                    updated[index] = updated_value
                else:
                    updated.pop(index, None)
            rows[ri] = (
                updated,
                (o_rhs[0] - factor * rhs[0], o_rhs[1] - factor * rhs[1]),
            )

        pr[column] = n
        n += 1

    if any(not coefs and any(rhs) for coefs, rhs in rows):
        raise ValueError(f"Point constraints are inconsistent")

    target_column = pi.get(target)
    if target_column is None or target_column not in pr:
        raise ValueError(f"Point {target} is underdetermined by the constraints")

    target_coefficients, target_rhs = rows[pr[target_column]]
    if any(index not in pr and value for index, value in target_coefficients.items()):
        raise ValueError(f"Point {target} is underdetermined by the constraints")

    return f"{trunc(target_rhs[0])},{trunc(target_rhs[1])}"


def part1(input_data: str) -> int | str:
    return _solve_target(input_data, "SHOVEL")


def part2(input_data: str) -> int | str:
    return _solve_target(input_data, "X")


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 7)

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

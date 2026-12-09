from collections import deque
from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter


def parse(input: str) -> list[list[str]]:
    return [list(line) for line in input.splitlines()]


UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

PIPE_CONNECTIONS = {
    "|": frozenset((UP, DOWN)),
    "-": frozenset((LEFT, RIGHT)),
    "F": frozenset((DOWN, RIGHT)),
    "7": frozenset((DOWN, LEFT)),
    "L": frozenset((UP, RIGHT)),
    "J": frozenset((UP, LEFT)),
}

PRINT_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


Position = tuple[int, int]
Domains = dict[Position, frozenset[str]]


def _connects(tile: str, direction: tuple[int, int]) -> bool:
    return direction in PIPE_CONNECTIONS.get(tile, frozenset())


# gives each tile possible shapes, damage(".") has the full set, obstructions("#") are skipped
# and the rest get their own shape e.g. "F" gets back "F"
# also checks its immediate neighbours and remove any that point it off the board or into an
# obstruction
def _initial_domains(grid: list[list[str]]) -> Domains:
    domains: Domains = {}

    # gives each tile possible shapes
    for row, line in enumerate(grid):
        for col, tile in enumerate(line):
            if tile == ".":
                domains[row, col] = frozenset(PIPE_CONNECTIONS)
            elif tile == "#":
                continue
            elif tile in PIPE_CONNECTIONS:
                domains[row, col] = frozenset((tile,))
            else:
                raise ValueError(f"Unknown tile {tile!r} at ({row}, {col})")

    # checks its immediate neighbours and remove any that points it off the board or into an obstruction
    for (row, col), candidates in domains.items():
        remaining = frozenset(
            candidate
            for candidate in candidates
            if all(
                (row + dr, col + dc) in domains or not _connects(candidate, (dr, dc))
                for dr, dc in DIRECTIONS
            )
        )

        if not remaining:
            raise ValueError(f"No valid tile at ({row}, {col})")
        domains[row, col] = remaining

    return domains


# this looks at all possible immediate neighbours(north, south, east, west) for each cell
def _all_neighbours_checks(
    domains: Domains,
) -> deque[tuple[Position, Position, tuple[int, int]]]:
    ns = deque()

    for row, col in domains:
        pos = (row, col)

        for direction in DIRECTIONS:
            n = (row + direction[0], col + direction[1])

            if n in domains:
                ns.append((pos, n, direction))

    return ns


# propogates the movement, based on the current recorded state of changes(from trail, allowing
# backtracking if failure)
def _propagate(
    domains: Domains,
    trail,
    neighbours=None,
) -> bool:
    if neighbours is None:
        neighbours = _all_neighbours_checks(domains)

    # we keep popping left and seeing if we can expand further, any expansion that causes
    # changes will mean we need to also check if those changes have any impacts
    while neighbours:
        position, neighbour, dir = neighbours.popleft()
        opposite = (-dir[0], -dir[1])
        current = domains[position]
        neighbor_domain = domains[neighbour]
        remaining = frozenset(
            candidate
            for candidate in current
            if any(
                _connects(candidate, dir) == _connects(other, opposite)
                for other in neighbor_domain
            )
        )

        # the domain hasn't changed, so continue onto the next iteration
        if remaining == current:
            continue

        # if we are able to expand then we add it to the history
        trail.append((position, current))
        domains[position] = remaining

        if not remaining:
            return False

        # now for any changes made, we need to add that to our deque of checks
        # this does it for all 4 directions, provided it isn't the neighbour
        # we were looking at
        row, col = position
        for dr, dc in DIRECTIONS:
            other = (row + dr, col + dc)
            if other in domains and other != neighbour:
                neighbours.append((other, position, (-dr, -dc)))

    return True


# rolls back via the trail(propagations made since the last stored checkpoint)
def _rollback(
    domains: Domains,
    trail,
    mark: int,
) -> None:
    while len(trail) > mark:
        position, previous = trail.pop()
        domains[position] = previous


def _can_still_form_one_circuit(domains: Domains) -> bool:
    if not domains:
        return False

    visited = set()
    pending = [next(iter(domains))]
    while pending:
        row, col = pending.pop()
        position = (row, col)

        if position in visited:
            continue

        visited.add(position)
        candidates = domains[position]

        for direction in DIRECTIONS:
            neighbor = (row + direction[0], col + direction[1])

            if neighbor not in domains or neighbor in visited:
                continue

            opposite = (-direction[0], -direction[1])

            if any(_connects(tile, direction) for tile in candidates) and any(
                _connects(tile, opposite) for tile in domains[neighbor]
            ):
                pending.append(neighbor)

    return len(visited) == len(domains)


def _forms_full_circuit(domains: Domains) -> bool:
    if any(len(candidates) != 1 for candidates in domains.values()):
        return False

    tiles = {
        position: next(iter(candidates)) for position, candidates in domains.items()
    }
    start = next(iter(tiles), None)
    if start is None:
        return False

    visited = set()
    pending = [start]

    while pending:
        row, col = pending.pop()
        position = (row, col)

        if position in visited:
            continue

        visited.add(position)
        tile = tiles[position]

        for direction in DIRECTIONS:
            neighbor = (row + direction[0], col + direction[1])
            connects_here = _connects(tile, direction)

            if neighbor not in tiles:
                if connects_here:
                    return False

                continue

            opposite = (-direction[0], -direction[1])

            if connects_here != _connects(tiles[neighbor], opposite):
                return False

            if connects_here:
                pending.append(neighbor)

    return len(visited) == len(tiles)


# looks for a position that is still not solved, and goes from there, ideally this always starts
# at the top left most, however we cannot guarantee that 0, 0 is the "correct" start point
def _select_branch(domains: Domains) -> Position | None:
    unresolved = [
        position for position, candidates in domains.items() if len(candidates) > 1
    ]

    if not unresolved:
        return None

    def branch_key(position: Position) -> tuple[int, int, int, int]:
        row, col = position
        uncertain_neighbors = sum(
            len(domains[neighbor]) > 1
            for dr, dc in DIRECTIONS
            if (neighbor := (row + dr, col + dc)) in domains
        )
        return len(domains[position]), -uncertain_neighbors, row, col

    return min(unresolved, key=branch_key)


# simply sets the 4 known coordinates, given they're a damaged track
def fill_corners(grid: list[list[str]]) -> list[list[str]]:
    corners = (
        (0, 0, "F"),
        (0, len(grid[0]) - 1, "7"),
        (len(grid) - 1, 0, "L"),
        (len(grid) - 1, len(grid[-1]) - 1, "J"),
    )

    for row, col, tile in corners:
        if grid[row][col] == ".":
            grid[row][col] = tile

    return grid


def fix(grid: list[list[str]]) -> list[list[str]]:
    domains = _initial_domains(grid)
    trail = []

    if not _propagate(domains, trail):
        position = next(pos for pos, candidates in domains.items() if not candidates)
        raise ValueError(f"No valid tile at {position}")

    for (row, col), candidates in domains.items():
        if grid[row][col] == "." and len(candidates) == 1:
            grid[row][col] = next(iter(candidates))

    return grid


def solve_circuit(grid: list[list[str]]) -> list[list[str]]:
    domains = _initial_domains(grid)
    trail = []

    if not _propagate(domains, trail):
        position = next(pos for pos, candidates in domains.items() if not candidates)

        raise ValueError(f"No valid pipe arrangement at {position}")

    trail.clear()

    if not _can_still_form_one_circuit(domains):
        raise ValueError("The known traces cannot form one connected circuit")

    frames = []
    while True:
        # we first select a start point, and start propagating to try and form a full circuit
        position = _select_branch(domains)

        if position is None:
            if not _forms_full_circuit(domains):
                raise ValueError("The completed traces do not form one circuit")

            for (row, col), candidates in domains.items():
                grid[row][col] = next(iter(candidates))

            return grid

        # we push a decision frame(saved decision point) and try an option
        # e.g. if (1, 1) can be "-" or "7", our frames will be [((1, 1), ("-", "7"), 0, mark)]
        frames.append((position, tuple(sorted(domains[position])), 0, len(trail)))
        advanced = False

        # whilst there are possible choices in the frame, we keep propagating their possible
        # choices
        while frames:
            position, choices, next_choice, mark = frames[-1]

            # we rollback to the marked mark and try the next choice
            _rollback(domains, trail, mark)

            if next_choice == len(choices):
                frames.pop()
                continue

            candidate = choices[next_choice]

            # now that we're trying the next choice, we update the frame index(inc 1)
            frames[-1] = (position, choices, next_choice + 1, mark)
            trail.append((position, domains[position]))
            domains[position] = frozenset((candidate,))

            row, col = position
            # initial state of the neighbours, this is modified in _all_neighbours_check(via _propagate)
            neighbours = deque(
                (neighbor, position, (-dr, -dc))
                for dr, dc in DIRECTIONS
                for neighbor in ((row + dr, col + dc),)
                if neighbor in domains
            )

            # pass by val(of the refs, so they're updated in the function call)
            if not _propagate(domains, trail, neighbours):
                continue

            # we've still not formed a full circuit, so need to continue
            if not _can_still_form_one_circuit(domains):
                continue

            advanced = True
            break

        # if all frames have been popped but we've not advanced, then we must have no possible
        # trace for the whole circuit
        if not advanced:
            raise ValueError("No repair makes all traces form one connected circuit")


# this calculates the print time based on the provided formula
def calculate_print_time(grid: list[list[str]]) -> int:
    return sum(
        PRINT_TIMES[tile] * (1 + row + 1000 * col)
        for row, line in enumerate(grid)
        for col, tile in enumerate(line)
        if tile in PRINT_TIMES
    )


def part1(input_data: str) -> int | str:
    grid = fix(fill_corners(parse(input_data)))
    grid = fill_corners(grid)
    grid = fix(grid)

    return calculate_print_time(grid)


def part2(input_data: str) -> int | str:
    grid = fill_corners(parse(input_data))

    return calculate_print_time(solve_circuit(grid))


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 9)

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

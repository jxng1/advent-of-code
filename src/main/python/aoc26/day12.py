from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter
import re
import heapq
from collections import deque

Coordinate = tuple[int, int]  # (x, y) = (column, row)
Door = tuple[int, int, str]  # (x, y, side)
Links = dict[str, dict[str, int]]  # links[from_side][to_side] = distance

DIR = ((1, 0), (-1, 0), (0, 1), (0, -1))  # 4 directions
OPPOSITE = {"n": "s", "s": "n", "e": "w", "w": "e"}
STEP = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}

Room = tuple[list[list[str]], list[list[str]]]


def parse(input: str) -> dict[str, Room]:
    rooms: dict[str, Room] = {}
    lines = input.splitlines()
    i = 0

    while i < len(lines):
        header = re.match(r'Room "(.)":', lines[i].strip())
        i += 1

        if not header:
            continue

        grids = []

        # each room has two diagrams: the recursive one first, then the mundane one
        for _ in range(2):
            # skip the blank lines before the diagram
            while i < len(lines) and not lines[i].strip():
                i += 1

            # a diagram is the run of non-blank lines
            grid = []
            while i < len(lines) and (line := lines[i]).strip():
                grid.append(list(line))
                i += 1

            grids.append(grid)

        rooms[header.group(1)] = (grids[0], grids[1])

    return rooms


# finds the coordinates of the doors for the mundane layout
def find_mundane_doors(layout: list[list[str]]) -> dict[str, Coordinate]:
    last = len(layout) - 1

    return {
        "n": (layout[0].index("."), 0),
        "e": (last, [row[last] for row in layout].index(".")),
        "s": (layout[last].index("."), last),
        "w": (0, [row[0] for row in layout].index(".")),
    }


# finds the door to door distances for a mundane template
def find_mundane_links(layout: list[list[str]]) -> dict[str, dict[str, int]]:
    doors = find_mundane_doors(layout)

    distances = {}
    for name, start in doors.items():
        dist = {start: 0}
        q = deque([start])

        # bfs to find the distances from each door to the other 3
        while q:
            x, y = q.popleft()

            for dx, dy in DIR:
                nx, ny = x + dx, y + dy

                if (
                    0 <= ny < len(layout)
                    and 0 <= nx < len(layout[ny])
                    and layout[ny][nx] == "."
                    and (nx, ny) not in dist
                ):
                    dist[(nx, ny)] = dist[(x, y)] + 1
                    q.append((nx, ny))

        # only keep the other doors this door can actually reach
        distances[name] = {
            other: dist[pos]
            for other, pos in doors.items()
            if other != name and pos in dist
        }

    return distances


# without the implicit of the macro always using the middle we cannot expand
# past the 5th, I still can't really wrap my head around this
def find_macro_doors(template: list[list[str]]):
    last = len(template) - 1
    middle = last // 2

    return {
        "n": (middle, 0, "n"),
        "e": (last, middle, "e"),
        "s": (middle, last, "s"),
        "w": (0, middle, "w"),
    }


# dijkstra
def find_shortest_paths(
    template: list[list[str]], links: dict[str, Links], starts: list[Door]
) -> dict[Door, int]:
    size = len(template)
    # (cost, x, y, side, arrived by stepping in from a neighbouring room)
    queue = [(0, x, y, side, False) for x, y, side in starts]
    heapq.heapify(queue)
    best: dict[Door, int] = {}

    while queue:
        cost, x, y, side, stepped_in = heapq.heappop(queue)

        if (x, y, side) in best:
            continue

        best[(x, y, side)] = cost

        # walk through this room to each door connected to this one
        for to_side, distance in links[template[y][x]].get(side, {}).items():
            heapq.heappush(queue, (cost + distance, x, y, to_side, False))

        # a door we just stepped in through never needs to step straight back out
        if stepped_in:
            continue

        # step out of this door into the neighbouring room
        nx, ny = x + STEP[side][0], y + STEP[side][1]

        if 0 <= nx < size and 0 <= ny < size:
            # the cost of stepping in too(+1)
            heapq.heappush(queue, (cost + 1, nx, ny, OPPOSITE[side], True))

    return best


# finds the distance between subrooms(using the recursion patterns)
def find_macro_links(template: list[list[str]], links: dict[str, Links]) -> Links:
    doors = find_macro_doors(template)
    result: Links = {}

    for from_side, start in doors.items():
        best = find_shortest_paths(template, links, [start])

        result[from_side] = {
            to_side: best[end]
            for to_side, end in doors.items()
            if to_side != from_side and end in best
        }

    return result


def solve(input: str):
    rooms = parse(input)
    templates = {name: recursive for name, (recursive, _) in rooms.items()}
    layouts = {name: mundane for name, (_, mundane) in rooms.items()}
    # this first calculates the "mundane" cost for the room
    links = {name: find_mundane_links(layout) for name, layout in layouts.items()}
    # then we explode to sublevels e.g. 1, 2 -> 8
    # so for the example given(for level 1):
    #
    # 92tt9
    # 2929t
    # TTt2T
    # ttt29
    # 99t9t
    #
    # in pattern T, cost of walking w -> e is 6
    # 1 to step through
    # then T again(w -> e, 6) + 1
    # etc, etc to get 40
    # then from level 2 onwards we are building using the macro distances instead

    for _ in range(8):
        links = {
            name: find_macro_links(template, links)
            for name, template in templates.items()
        }
    workshop = templates["T"]
    size = len(workshop)

    # start from the west door of every room in the left column at the 8th expansion
    best = find_shortest_paths(workshop, links, [(0, y, "w") for y in range(size)])

    # print(best)

    # finish at the east door of any room in the right column
    return min(
        cost for (x, _, side), cost in best.items() if x == size - 1 and side == "e"
    )


def part1(input_data: str) -> int | str:
    return solve(input_data)


def part2(input_data: str) -> int | str:
    raise NotImplementedError("Implement the solution for part 2.")


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 12)

    start = perf_counter()
    result = part1(input_data)
    elapsed_ms = (perf_counter() - start) * 1000
    logger.info("Final: %s (%.3f ms)", result, elapsed_ms)

    # There was no part 2!
    # start = perf_counter()
    # result = part2(input_data)
    # elapsed_ms = (perf_counter() - start) * 1000
    # logger.info("Part 2: %s (%.3f ms)", result, elapsed_ms)


if __name__ == "__main__":
    main()

from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter
from collections import deque
from functools import lru_cache
from math import prod
import heapq

DIR = ((1, 0), (-1, 0), (0, 1), (0, -1))  # 4 directions


def parse(input: str) -> dict[int, list[list[str]]]:
    regions = [lines for lines in input.strip().split("\n\n") if lines.strip()]

    return {
        i: [list(l) for l in region.strip().splitlines()]
        for i, region in enumerate(regions)
    }


# finds shortest path length from start to any tile on the grid
def bfs(grid, start):
    dist = {start: 0}
    q = deque([start])

    # bfs, we've been here multiple times now!
    while q:
        row, col = q.popleft()

        for dr, dc in DIR:
            nr, nc = row + dr, col + dc

            if (
                0 <= nr < len(grid)
                and 0 <= nc < len(grid[nr])
                and grid[nr][nc] != "#"
                and (nr, nc) not in dist
            ):
                dist[(nr, nc)] = dist[(row, col)] + 1
                q.append((nr, nc))

    return dist


def solve_region(grid) -> int:
    robots = [
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"
    ]
    shelters = [
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"
    ]
    INF = float("inf")

    # cost[i][j] = real path length from robot i to shelter j
    cost = []
    for rb in robots:
        # runs bfs to get shortest path length from robot's start to any tile
        d = bfs(grid, rb)
        # save the shelters
        cost.append([d.get(s, INF) for s in shelters])

    n, m = len(robots), len(shelters)

    # memoization to avoid recalculating e.g. if robot 1 takes shelter A and and robot 2 takes shelter B
    # and vice-versa, it leads to the same call step(2, {A,B}), with memoization we get at most n * 2^m
    # distinct states
    @lru_cache(None)
    def step(i, used):
        if i == n:
            return 0

        best = INF

        for j in range(m):
            if not used & (1 << j) and cost[i][j] < INF:
                best = min(best, cost[i][j] + step(i + 1, used | (1 << j)))

        return best

    return int(step(0, 0))


# applies a broadcast instruction to every robot, robots furthest along the direction of travel
# go first, so another robot can follow into the tile the one ahead of it just vacated
def move_all(grid, robots, dr, dc):
    occupied = set(robots)

    # sorts the robots by how far along the direction of travel they are
    # this allows us to "vacate" the currently blocked position for the next
    # robot
    for row, col in sorted(robots, key=lambda p: -(p[0] * dr + p[1] * dc)):
        nr, nc = row + dr, col + dc

        if (
            0 <= nr < len(grid)
            and 0 <= nc < len(grid[nr])
            and grid[nr][nc] != "#"
            and (nr, nc) not in occupied
        ):
            occupied.remove((row, col))
            occupied.add((nr, nc))

    return tuple(sorted(occupied))


# a check to see if every robot 0..n-1 can be given its own distinct shelter from its allowed list adj[i]
# aka. Kuhn's algorithm - https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html
def has_perfect_matching(adj, n):
    match = {}  # shelter -> robot currently holding it

    # goes through the robot(i)'s allowed shelters
    def try_robot(i, seen):
        for s in adj[i]:
            # stops it checking the same shelter twice per attempt
            if s in seen:
                continue

            seen.add(s)

            # shelter is free, or its current robot can be re-routed elsewhere
            if s not in match or try_robot(match[s], seen):
                match[s] = i

                return True

        return False

    # all() requires every robot has a distinct shelter
    return all(try_robot(i, set()) for i in range(n))


# I had initially tried to blind bfs but yeah it exploded as the depth increased, so an A* approach
# was needed to get a start for part 2!
# broadcast mode is an A* search across the whole group's state(set of all robot's current position)
# the answer is the cost of the first state popped where every robot is in a shelter
def solve_region_broadcast(grid) -> int:
    robots = tuple(
        sorted(
            (r, c)
            for r, row in enumerate(grid)
            for c, ch in enumerate(row)
            if ch == "@"
        )
    )
    shelters = [
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"
    ]
    shelter_set = set(shelters)
    INF = float("inf")
    n = len(robots)

    # dist_to[j][tile] = wall-aware distance from tile to shelter j
    # the grid is undirected so a BFS from the shelter gives the distance to it
    dist_to = [bfs(grid, s) for s in shelters]

    cache = {}

    # our heuristic - the smallest x such that every robot can be given its own shelter
    # within x steps. An instruction moves a robot at most one tile, so we always need >= x more
    def heuristic(state):
        if state in cache:
            return cache[state]

        # d is a table of steps from robot i to shelter j
        d = [[dist_to[j].get(p, INF) for j in range(len(shelters))] for p in state]

        # the lower bound, the slowest robot's nearest shelter
        # this is valid because every instruction moves a robot at most one tile
        # therefore, the slowest robot needs at least that many more instructions
        lower_bound = max(min(row) for row in d)
        if lower_bound == INF:
            # some robot can never reach any shelter
            cache[state] = INF

            # our dead state, prune
            return INF

        res = INF

        # try increasing thresholds until a distinct shelter assignment fits within it
        # tries from the lower bound upwards and stops at the first t where every robot
        # can get a distinct shelter
        for t in sorted({x for row in d for x in row if lower_bound <= x < INF}):
            adj = [[j for j, x in enumerate(row) if x <= t] for row in d]

            if has_perfect_matching(adj, n):
                res = t
                break

        cache[state] = res

        return res

    # the cheapest cost so far for each state
    best_g = {robots: 0}
    # minheap ordered by f(our heuristic and state function), which always returns the most promising
    # when popped
    pq = [(heuristic(robots), 0, robots)]  # (f = g + h, g, state)

    while pq:
        _, g, state = heapq.heappop(pq)

        # stale queue entry, a cheaper route to this state was found after it was pushed
        # this skips it as we can't update entries in place
        if g > best_g.get(state, INF):
            continue

        # the goal is to check if every robot is on a shelter at this moment
        # the first goal reached is the minimum, as one instruction changes
        # each robot's distance by at most 1, so h can only drop by at most 1
        # per step
        if all(p in shelter_set for p in state):
            return g

        for dr, dc in DIR:
            # move_all computes the state
            next = move_all(grid, state, dr, dc)
            ng = g + 1

            # if the route is cheaper than any known route to the state(or is a new state)
            # compute its heuristic
            # an instruction that changes nothing produces the same state with a higher cost
            # so this case fails it immediately instead of computing its heuristic
            if ng < best_g.get(next, INF):
                hn = heuristic(next)

                # dead state, prune it
                if hn == INF:
                    continue

                # record the new best cost and push it onto the heap with priority f = ng + hn
                best_g[next] = ng
                heapq.heappush(pq, (ng + hn, ng, next))

    raise ValueError("No solution")


def part1(input_data: str) -> int | str:
    return prod(solve_region(region) for region in parse(input_data).values())


def part2(input_data: str) -> int | str:
    return prod(solve_region_broadcast(region) for region in parse(input_data).values())


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 10)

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

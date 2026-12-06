from collections import defaultdict, deque
from aoc.input_reader import read_input
from aoc.logger import get_logger
from time import perf_counter


def graph(input: list[str]) -> defaultdict[int, set[int]]:
    g = defaultdict(set)

    for route in input:
        v, ns = route.split("-", 1)

        v = int(v)
        ns = [int(n) for n in ns.split(",")]

        g[v].update(ns)
        for n in ns:
            g[n].add(v)

    return g


def part1(input_data: str) -> int:
    g = graph(input_data.splitlines())

    corners = list(filter(lambda t: len(g[t]) == 2, g))
    unvisited = set(g) - set(corners)
    queue = deque(corners)

    # bfs until we have searched entire graph, by removing corners
    # in each loop, last element will be the center node
    while len(unvisited) > 1:
        c = queue.popleft()

        for n in g[c]:
            if n in unvisited:
                unvisited.remove(n)
                queue.append(n)

    return int(unvisited.pop())


def part2(input_data: str) -> int | str:
    anchors = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }
    target = 2026

    g = graph(input_data.splitlines())

    def dist(g, start):
        dists = {start: 0}
        queue = deque([start])

        while queue:
            node = queue.popleft()
            for nxt in g[node]:
                if nxt not in dists:
                    dists[nxt] = dists[node] + 1
                    queue.append(nxt)
        return dists

    def diamond(center, radius):
        cx, cy = center
        
        # set means duplicate points are removed
        return {
            (cx + sx * dx, cy + sy * (radius - dx))
            for dx in range(radius + 1)
            for sx in (-1, 1)
            for sy in (-1, 1)
        }

    refs = [(pos, dist(g, node)) for node, pos in anchors.items()]
    known = set(anchors)

    def locate(node):
        candidates = None
        for pos, dists in refs:
            ring = diamond(pos, dists[node])
            # intersection strips the possible candidates each time
            candidates = ring if candidates is None else candidates & ring
        return candidates

    while True:
        # the candidates get smaller each time, as more reference points get
        # added, if we only have 1 candidates that means we have found
        # the node we're looking for
        candidates = locate(target)
        if candidates is not None and len(candidates) == 1:
            x, y = candidates.pop()
            return f"{x},{y}"

        for node in g:
            if node in known:
                continue
            found = locate(node)
            
            # references grow if they only have a single found coordinate
            # this builds our references and helps us remove candidates
            if found is not None and len(found) == 1:
                refs.append((found.pop(), dist(g, node)))
                known.add(node)
                break
        else:
            raise ValueError("No further node can be pinned down; cannot locate target")


def main() -> None:
    logger = get_logger(__name__)
    input_data = read_input(2026, 6)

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

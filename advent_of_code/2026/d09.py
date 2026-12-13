#!/bin/python
"""Advent of Code, 2026 Day 9: Peaceful Parlor."""

import itertools

from lib import aoc

Map = dict[tuple[int, int], str]
POINTS = {
    "|": {(0,  1), ( 0, -1)},
    "-": {(1,  0), (-1,  0)},
    "F": {(0,  1), ( 1,  0)},
    "7": {(0,  1), (-1,  0)},
    "L": {(0, -1), ( 1,  0)},
    "J": {(0, -1), (-1,  0)},
}
INCOMING = {shape: {(-dx, -dy) for dx, dy in directions} for shape, directions in POINTS.items()}

# If we have exactly two connected neighbors, that dictates a specific wire for this cell.
NEIGHBORS_DICTATE = {frozenset(outs): shape for shape, outs in POINTS.items()}
DIRECTIONS = set(aoc.FOUR_DIRECTIONS_T)
# Which shaped connect based on inbound direction.
INBOUND = {(0, 1): set("L|J"), (1, 0): set("7-J"), (-1, 0): set("F-L"), (0, -1): set("F|7")}
PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DRAW_CHAR = dict(zip("-|FLJ7", "─│┌└┘┐"))


def draw(data: Map, h: int, w: int) -> None:
    """Draw the map with pretty chars."""
    for y in range(h):
        print("".join(DRAW_CHAR.get(data[x,y], data[x,y]) for x in range(w)))
    print()


def make_dsu(data: Map) -> aoc.DisjointSet:
    """Create and populate a DSU of connected traces."""
    dsu = aoc.DisjointSet[tuple[int, int]]()
    for pos, char in data.items():
        if char not in "#":
            aoc.dsu_make_set(dsu, pos)
    for (x, y), char in data.items():
        for dx, dy in POINTS.get(char, []):
            n = x + dx, y + dy
            if data[n] != ".":
                aoc.dsu_union(dsu, n, (x, y))
    return dsu


def solve(data: aoc.Map, part: int) -> int:
    data = data.chars
    explore = {pos for pos, char in data.items() if char == "."}
    dsu = make_dsu(data)

    while explore:
        changed = set()
        for x, y in explore:
            known = {True: 0, False: 0, None: 0}
            connects = {True: set(), False: set(), None: set()}
            neighbors = []
            conns = set()
            for dx, dy in DIRECTIONS:
                n = x + dx, y + dy
                char = data.get(n, "#")
                if char == "#":
                    known[False] += 1
                    connects[False].add((dx, dy))
                elif char == ".":
                    known[None] += 1
                    connects[None].add((dx, dy))
                else:
                    c = char in INBOUND[dx, dy]
                    known[c] += 1
                    connects[c].add((dx, dy))
                    if c:
                        neighbors.append(n)

            if len(connects[False]) == 2:
                conns = frozenset(DIRECTIONS - connects[False])
            elif len(connects[True]) == 2:
                conns = frozenset(connects[True])
            elif part == 2 and len(connects[True]) == 1:
                dx, dy = connects[True].copy().pop()
                side_a = x + dx, y + dy  # known
                loop = aoc.dsu_find(dsu, side_a)
                # We have one known incoming trace `k` and some unknown neighbors.
                # For each neighbor, `n`, check their neighbors, `m`.
                # If `n` has one `m` and it is connected to `k`, then connecting `k`-here-`n` creates a loop.
                # If this is not the last cell, loops are invalid and we can discard `n`.
                # If we discard all-but-one `n`, we have one incoming and only one valid outgoing, which gives us this cell.
        
                def viable(x, y):
                    """A position is only viable if it does not create a loop ... and isn't part of some other trace."""
                    connects = 0
                    for dx, dy in DIRECTIONS:
                        n = x + dx, y + dy
                        if (dx, dy) in INCOMING.get(data.get((x + dx, y + dy), None), []):
                            if aoc.dsu_find(dsu, n) == loop:
                                return False
                            connects += 1
                    return connects < 2

                viable_options = {
                    (dx, dy)
                    for dx, dy in connects[None]
                    if viable(x + dx, y + dy)
                }
                if len(viable_options) == 1:
                    conns = frozenset(connects[True] | viable_options)
                else:
                    continue
            else:
                continue

            if conns in NEIGHBORS_DICTATE:
                data[x, y] = NEIGHBORS_DICTATE[conns]
                for n in neighbors:
                    aoc.dsu_union(dsu, n, (x, y))

                changed.update({n for n in aoc.neighbors_t(x, y)})
        explore = {i for i in changed if data.get(i) == "."}
        if not explore and part == 2:
            explore = {pos for pos, char in data.items() if char == "."}

    return sum(
        PRINT_TIME.get(c, 0) * (1 + y + 1000 * x)
        for (x, y), c in data.items()
    )


SAMPLE = ["""\
...#..
......
F...F.
L..7..
......
...#..""", """\
F-7
|#|
L-J""", """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""",
]
TESTS = [
    (1, SAMPLE[0], 290521),
    (1, SAMPLE[1], 50104),
    (1, SAMPLE[2], 1853455),
    (2, SAMPLE[0], 662985),
    (2, SAMPLE[2], 2663193),
]
# vim:expandtab:sw=4:ts=4

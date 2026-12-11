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
DRAW = dict(zip("-|FLJ7", "─│┌└┘┐"))
INCOMING = {
    shape: {(-dx, -dy) for dx, dy in directions}
    for shape, directions in POINTS.items()
}
# In direction to out direction.
TRANSFORMS = {
    shape: {
        (-in_x, -in_y): (out_x, out_y)
        for (in_x, in_y), (out_x, out_y) in itertools.permutations(outs)
    }
    for shape, outs in POINTS.items()
}


# If we have exactly two connected neighbors, that dictates a specific wire for this cell.
NEIGHBORS_DICTATE = {
    frozenset(outs): shape
    for shape, outs in POINTS.items()
}
# All shapes
SHAPES = set(POINTS)

# Four directions.
DIRECTIONS = {j for i in POINTS.values() for j in i}
# Which shaped connect based on inbound direction.
INBOUND = {
    direction: {shape for shape in TRANSFORMS if direction in TRANSFORMS[shape]}
    for direction in DIRECTIONS
}
# Which shapes connect based on an outbound direction.
OUTBOUND = {
    direction: {shape for shape in TRANSFORMS if direction in TRANSFORMS[shape].values()}
    for direction in DIRECTIONS
}

PRINT_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

def draw(data):
    for y in range(h):
        print("".join(DRAW.get(data[x,y], data[x,y]) for x in range(w)))
    print()


def fill_deduced(data: Map, explore: set[tuple[int, int]], dsu: aoc.DisjointSet[tuple[int, int]], part) -> Map:
    """Fill in what can be deduced with certainty in the grid."""
    data = data.copy()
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

            if known[False] == 2:
                conns = frozenset(DIRECTIONS - connects[False])
            elif known[True] == 2:
                conns = frozenset(connects[True])
            elif part == 2 and known[True] == 1:
                dx, dy = connects[True].copy().pop()
                side_a = x + dx, y + dy  # known
                loop = aoc.dsu_find(dsu, side_a)
                assert known[None] > 0, known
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

                # Loop detection. Loops are invalid if there are unsolved traces.
                if len(neighbors) == 2 and aoc.dsu_find(dsu, neighbors[0]) == aoc.dsu_find(dsu, neighbors[1]) and "." in data.values():
                    assert False
                    return None

                for n in neighbors:
                    aoc.dsu_union(dsu, n, (x, y))

                changed.update({n for n in aoc.neighbors_t(x, y)})
        explore = {i for i in changed if data.get(i) == "."}
        if not explore and part == 2:
            explore = {pos for pos, char in data.items() if char == "."}

    return data


def solve_missing(data: Map, dsu) -> Map:
    """Recursively fill in unknowns on the circuit."""
    if "." not in data.values():
        return data

    for (x, y), char in data.items():
        if char != ".":
            continue

        options = SHAPES.copy()
        for (dx, dy), give in OUTBOUND.items():
            char = data.get((x + dx, y + dy), "#")
            if char != ".":
                got = char != "#" and char in INBOUND[dx, dy]
                if got:
                    options &= give
                else:
                    options -= give

        if not options:
            return None

        # Arbitrary pruning
        if len(options) > 2:
            continue
        for char in options:
            data[x, y] = char
            fdsu = dsu.copy()


            ns = [
                (x + dx, y + dy)
                for dx, dy in POINTS[char]
                if data[x + dx, y + dy] != "."
            ]
            # Loop detection
            if len(ns) == 2 and aoc.dsu_find(fdsu, ns[0]) == aoc.dsu_find(fdsu, ns[1]) and "." in data.values():
                return None, None
            for n in ns:
                aoc.dsu_union(fdsu, n, (x, y))


            to_explore = {
                n for n in aoc.neighbors_t(x, y)
                if n in data and data[n] == "."
            }
            filled_data = fill_deduced(data, to_explore, fdsu, 2)
            if filled_data is None:
                continue

            solution = solve_missing(filled_data, fdsu)
            if solution is not None:
                return solution
        return None


def make_dsu(data):
    dsu = {}
    for pos, char in data.items():
        if char not in "#":
            aoc.dsu_make_set(dsu, pos)
    for (x, y), char in data.items():
        if char in "#.":
            continue
        for dx, dy in POINTS[char]:
            n = x + dx, y + dy
            if data[n] != ".":
                aoc.dsu_union(dsu, n, (x, y))
    return dsu


def solve(data: aoc.Map, part: int) -> int:
    data = data.chars

    explore = {pos for pos, char in data.items() if char == "."}
    dsu = make_dsu(data)
    data = fill_deduced(data, explore, dsu, 1)
    if part == 2:
        explore = {pos for pos, char in data.items() if char == "."}
        data = fill_deduced(data, explore, dsu, 2)
    if part == 3:
        data = solve_missing(data, dsu)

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

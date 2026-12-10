#!/bin/python
"""Advent of Code, 2026 Day 9: Peaceful Parlor."""

import collections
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
    direction: {shape for shape in TRANSFORMS if direction in TRANSFORMS[shape].keys()}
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


def walk_loop(data: Map, x: int, y: int) -> tuple[bool, set[tuple[int, int]]]:
    """Walk a trace. Check if it loops. Report positions seen."""
    start = (x, y)
    dx, dy = list(TRANSFORMS[data[x, y]].values())[0]

    seen = 0
    while not seen or (x, y) != start:
        seen += 1
        x, y = x + dx, y + dy
        char = data[x, y]
        if char == ".":
            return False, seen
        dx, dy = TRANSFORMS[char][dx, dy]
    return True, seen


def fill_deduced(data: Map, explore: set[tuple[int, int]], circuit_length: int, dsu) -> Map:
    """Fill in what can be deduced with certainty in the grid."""
    data = data.copy()
    filled = set()
    while explore:
        changed = set()
        for x, y in explore:
            known = {True: 0, False: 0}
            connects = {True: set(), False: set()}
            neighbors = []
            conns = set()
            for dx, dy in DIRECTIONS:
                n = x + dx, y + dy
                char = data.get(n, "#")
                if char == "#":
                    known[False] += 1
                    connects[False].add((dx, dy))
                elif char != ".":
                    c = char in INBOUND[dx, dy]
                    known[c] += 1
                    connects[c].add((dx, dy))
                    if c:
                        neighbors.append(n)
            if known[False] == 2:
                conns = frozenset(DIRECTIONS - connects[False])
            elif known[True] == 2:
                conns = frozenset(connects[True])
            else:
                continue
            if conns in NEIGHBORS_DICTATE:
                char = NEIGHBORS_DICTATE[conns]
                data[x, y] = char

                if len(neighbors) == 2 and aoc.dsu_find(dsu, neighbors[0]) == aoc.dsu_find(dsu, neighbors[1]):
                    if "." in data.values():
                        return None
                for n in neighbors:
                    aoc.dsu_union(dsu, n, (x, y))

                filled.add((x, y))
                changed.update({
                    n for n in aoc.neighbors_t(x, y)
                    if n in data and data[n] == "."
                })
        explore = {i for i in changed if data[i] == "."}

    return data


def solve_missing(data: Map, circuit_length: int, dsu) -> Map:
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
            if len(ns) == 2 and aoc.dsu_find(fdsu, ns[0]) == aoc.dsu_find(fdsu, ns[1]):
                if "." in data.values():
                    return None, None
            for n in ns:
                aoc.dsu_union(fdsu, n, (x, y))


            to_explore = {
                n for n in aoc.neighbors_t(x, y)
                if n in data and data[n] == "."
            }
            filled_data = fill_deduced(data, to_explore, circuit_length, fdsu)
            if filled_data is None:
                continue

            solution = solve_missing(filled_data, circuit_length, fdsu)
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
    circuit_length = len(data.chars) - len(data.coords["#"])
    data = data.chars

    explore = {pos for pos, char in data.items() if char == "."}
    dsu = make_dsu(data)
    data = fill_deduced(data, explore, circuit_length, dsu)
    if part == 2:
        data = solve_missing(data, circuit_length, dsu)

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

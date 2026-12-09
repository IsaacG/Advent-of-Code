#!/bin/python
"""Advent of Code, 2026 Day N: ${title}."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import re

from lib import aoc

log = logging.info

DEBUG = True
# Default is True. On live solve, submit one tests pass.
# SUBMIT = {1: False, 2: False}
# PARSER = aoc.parse_ints
# PARSER = str
# PARSER = str.splitlines
# PARSER = aoc.parse_multi_str_per_line
# PARSER = int
# PARSER = aoc.parse_one_int_per_line
# PARSER = aoc.parse_ints_one_line
# PARSER = aoc.parse_ints_per_line
# PARSER = aoc.parse_re_group_str(r"(a) .* (b) .* (c)")
# PARSER = aoc.parse_re_findall_str(r"(a|b|c)")
# PARSER = aoc.parse_multi_mixed_per_line
# PARSER = aoc.parse_re_group_mixed(r"(foo) .* (\d+)")
# PARSER = aoc.parse_re_findall_mixed(r"\d+|foo|bar")
# PARSER = aoc.ParseBlocks([aoc.parse_one_str_per_line, aoc.parse_re_findall_int(r"\d+")])
# PARSER = aoc.ParseOneWord(aoc.Board.from_int_block)
# PARSER = aoc.CoordinatesParser(chars=None, origin_top_left=True)
# max_x, max_y = width - 1, height - 1

BECOMES = {
    frozenset({( 1,  0), (-1,  0)}): "-",
    frozenset({( 0,  1), ( 0, -1)}): "|",
    frozenset({( 0,  1), (-1,  0)}): "7",
    frozenset({( 0, -1), (-1,  0)}): "J",
    frozenset({( 0,  1), ( 1,  0)}): "F",
    frozenset({( 0, -1), ( 1,  0)}): "L",
}
DIRECTIONS = {(-1, 0), (0, -1), (1, 0), (0, 1)}


def tostr(data, height, width) -> str:
    lines = []
    for y in range(height):
        lines.append("".join(data[x, y] for x in range(width)))
    return "\n".join(lines)


def connects(data, x, y, dx, dy):
    if (x, y) not in data:
        return False
    c = data[x, y]
    if c == "#":
        return False
    if c == ".":
        return None
    if (dx, dy) == (-1, 0):
        return c in "FL-"
    if (dx, dy) == (+1, 0):
        return c in "7J-"
    if (dx, dy) == (0, +1):
        return c in "LJ|"
    if (dx, dy) == (0, -1):
        return c in "F7|"
    assert False



def fill_deduced(data, width, height, length):
    data = data.copy()
    filled = set()
    changed = True
    while changed:
        changed = False
        for x in range(width):
            for y in range(height):
                if data[x, y] != ".":
                    continue
                conns = {
                    (dx, dy, connects(data, x + dx, y + dy, dx, dy))
                    for dx, dy in DIRECTIONS
                }
                known = collections.Counter(i for dx, dy, i in conns)
                if known[False] == 2:
                    conns = DIRECTIONS - {(dx, dy) for dx, dy, i in conns if i is False}
                elif known[True] == 2:
                    conns = {(dx, dy) for dx, dy, i in conns if i is True}
                else:
                    continue
                conns = frozenset(conns)
                if conns in BECOMES:
                    changed = True
                    data[x, y] = BECOMES[conns]
                    filled.add((x, y))


    checked = set()

    def short_loop(x, y):
        if (x, y) in checked:
            return False
        start = (x, y)
        if data[x, y] in "-FL":
            direction = (1, 0)
        elif data[x, y] in "J7":
            direction = (-1, 0)
        else:
            direction = (0, 1)

        steps = 0
        while True:
            if steps and (x, y) == start:
                return steps < length
            x, y = x + direction[0], y + direction[1]
            steps += 1
            if data[x, y] == ".":
                return False
            checked.add((x, y))
            match direction:
                case (1, 0):
                    assert data[x, y] in "-J7"
                    if data[x, y] == "J":
                        direction = (0, -1)
                    elif data[x, y] == "7":
                        direction = (0, +1)
                case (-1, 0):
                    assert data[x, y] in "-FL"
                    if data[x, y] == "L":
                        direction = (0, -1)
                    elif data[x, y] == "F":
                        direction = (0, +1)
                case (0, 1):
                    assert data[x, y] in "|JL"
                    if data[x, y] == "L":
                        direction = (1, 0)
                    elif data[x, y] == "J":
                        direction = (-1, 0)
                case (0, -1):
                    assert data[x, y] in "|F7"
                    if data[x, y] == "F":
                        direction = (1, 0)
                    elif data[x, y] == "7":
                        direction = (-1, 0)

    if any(short_loop(x, y) for x, y in filled):
        return None

    return data

OPPOSITES = {
    (-1, 0): set("-7J"),
    (+1, 0): set("FL-"),
    (0, +1): set("F7|"),
    (0, -1): set("LJ|"),
}


def solve_missing(data, width, height, length, size):
    data = fill_deduced(data, width, height, length)
    if data is None:
        return None

    if "." not in data.values():
        return data

    def short_loop(x, y):
        start = (x, y)
        if data[x, y] in "-FL":
            direction = (1, 0)
        elif data[x, y] in "J7":
            direction = (-1, 0)
        else:
            direction = (0, 1)

        steps = 0
        while True:
            if steps and (x, y) == start:
                return steps < length
            x, y = x + direction[0], y + direction[1]
            steps += 1
            if data[x, y] == ".":
                return False
            match direction:
                case (1, 0):
                    assert data[x, y] in "-J7"
                    if data[x, y] == "J":
                        direction = (0, -1)
                    elif data[x, y] == "7":
                        direction = (0, +1)
                case (-1, 0):
                    assert data[x, y] in "-FL"
                    if data[x, y] == "L":
                        direction = (0, -1)
                    elif data[x, y] == "F":
                        direction = (0, +1)
                case (0, 1):
                    assert data[x, y] in "|JL"
                    if data[x, y] == "L":
                        direction = (1, 0)
                    elif data[x, y] == "J":
                        direction = (-1, 0)
                case (0, -1):
                    assert data[x, y] in "|F7"
                    if data[x, y] == "F":
                        direction = (1, 0)
                    elif data[x, y] == "7":
                        direction = (-1, 0)


    for guesses in range(size, 7):
        for x in range(width):
            for y in range(height):
                if data[x, y] != ".":
                    continue
                if (x, y) == (2, 1):
                    log("Computing 2,1:\n" + tostr(data, height, width))

                options = set("-|7FJL")
                for (dx, dy), give in OPPOSITES.items():
                    got = connects(data, x + dx, y + dy, dx, dy)
                    if got is True:
                        options &= give
                    if got is False:
                        options -= give
                if not options:
                    return None
                if len(options) > guesses:
                    continue
                for opt in options:
                    data[x, y] = opt
                    if short_loop(x, y):
                        continue
                    solution = solve_missing(data, width, height, length, guesses)
                    if solution is not None:
                        return solution
                return None
    raise RuntimeError("Not found")



def solve(data: str, part: int) -> int:
    length = len(data.chars) - len(data.coords["#"])
    height, width = data.height, data.width
    data = data.chars

    log("\n" + tostr(data, height, width))
    data = fill_deduced(data, width, height, length)
    if part == 2:
        data = solve_missing(data, width, height, length, 2)
    log("")
    log("\n"+tostr(data, height, width))
    log("===")


    times = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
    total = 0
    for (x, y), c in data.items():
        if c in times:
            total += times[c] * (1 + y + 1000 * x)
    return total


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
..........""", """\
""", """\
""", """\
""",
]
TESTS = [
    (1, SAMPLE[0], 290521),
    (1, SAMPLE[1], 50104),
    (1, SAMPLE[2], 1853455),
    (2, SAMPLE[0], 662985),
    (2, SAMPLE[2], 2663193),
]
# vim:expandtab:sw=4:ts=4

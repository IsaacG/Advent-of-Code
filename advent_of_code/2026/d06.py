#!/bin/python
"""Advent of Code, 2026 Day 6: ${title}."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import random

from lib import aoc

log = logging.info

DEBUG = True
PARSER = aoc.parse_re_findall_int(r"\d+")

def solve(data: str, part: int, testing) -> int:
    log("Build edge graph")
    connections = collections.defaultdict(set)
    for a, *bs in data:
        for b in bs:
            connections[a].add(b)
            connections[b].add(a)

    log("Lay out a grid")
    grid = {}  # position to ID
    pos = {}   # ID to position
    corners = {i for i, j in connections.items() if len(j) == 2}
    edges = {i for i, j in connections.items() if len(j) == 3}
    x, y = 0, 0
    # Start at any corner
    cur = corners.copy().pop()
    # Map out the top edge.
    while cur:
        grid[x, y] = cur
        pos[cur] = (x, y)
        x += 1
        cur = next((i for i in connections[cur] if i not in pos and i in edges), None)
    # Close out with the top right corner.
    cur = grid[x - 1, y]
    cur = next((i for i in connections[cur] if i not in pos and i in corners), None)
    grid[x, y] = cur
    pos[cur] = (x, y)

    width = x + 1
    height = len(connections) // width
    for y in range(1, height):
        for x in range(width):
            above = grid[x, y - 1]
            cur = next(i for i in connections[above] if i not in pos)
            grid[x, y] = cur
            pos[cur] = (x, y)

    log("Solve")
    if part == 1:
        center = grid[width // 2, height // 2]
        return center

    if testing:
        given = {1: (11,20), 2: (10,22), 3: (12,20)}
        target = 7
    else:
        given = {1: (47,30), 2: (29,59), 3: (56,35)}
        target = 2026
    

    match = False
    for _ in range(2):
        for _ in range(2):
            for _ in range(4):
                if all(
                    (pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]) == (given[a][0] - given[b][0], given[a][1] - given[b][1])
                    for a, b in itertools.combinations(given, r=2)
                ):
                    match = True
                    break
                log("Rotate")
                pos = {i: aoc.rotate_clockwise(*j) for i, j in pos.items()}
                grid = {aoc.rotate_clockwise(*i): j for i, j in grid.items()}
            if match:
                break
            pos = {i: (x, -y) for i, (x, y) in pos.items()}
            grid = {(x, -y): i for (x, y), i in grid.items()}
            log("y-flip")
        if match:
            break
        pos = {i: (-x, y) for i, (x, y) in pos.items()}
        grid = {(-x, y): i for (x, y), i in grid.items()}
        log("x-flip")

    shift_x, shift_y = given[1][0] - pos[1][0], given[1][1] - pos[1][1]
    t_x, t_y = pos[target]
    t_x += shift_x
    t_y += shift_y
    return f"{t_x},{t_y}"


SAMPLE = ["""\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""", """\
""", """\
""", """\
""", """\
""", """\
""",
]
TESTS = [
    (1, SAMPLE[0], 6),
    (2, SAMPLE[0], "12,22"),
]

if __name__ == "__main__":
    helpers.run_solution(globals())

# vim:expandtab:sw=4:ts=4

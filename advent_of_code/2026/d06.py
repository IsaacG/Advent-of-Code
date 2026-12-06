#!/bin/python
"""Advent of Code, 2026 Day 6: Obscured Airfield."""

import collections
import itertools
from lib import aoc

PARSER = aoc.parse_re_findall_int(r"\d+")


def solve(data: str, part: int, testing) -> int:
    # Build edge graph.
    connections = collections.defaultdict(set)
    for a, *bs in data:
        for b in bs:
            connections[a].add(b)
            connections[b].add(a)

    # Lay out a grid.
    grid = {}  # position to ID
    seen = set()
    corners = {i for i, j in connections.items() if len(j) == 2}
    edges = {i for i, j in connections.items() if len(j) == 3}
    x, y = 0, 0
    # Start at any corner
    cur = corners.copy().pop()
    corners_mapped = 0
    # Map out the top edge.
    while cur:
        grid[x, y] = cur
        seen.add(cur)
        if cur in corners:
            corners_mapped += 1
            if corners_mapped == 2:
                break
        x += 1
        cur = next((i for i in connections[cur] if i not in seen and i in edges | corners), None)

    # Fill out the rest of the map by referencing the "above" cell.
    width = x + 1
    height = len(connections) // width
    for y in range(1, height):
        for x in range(width):
            above = grid[x, y - 1]
            cur = next(i for i in connections[above] if i not in seen)
            grid[x, y] = cur
            seen.add(cur)

    # Solve.
    if part == 1:
        center = grid[width // 2, height // 2]
        return center

    if testing:
        given = {1: (11,20), 2: (10,22), 3: (12,20)}
        target = 7
    else:
        given = {1: (47,30), 2: (29,59), 3: (56,35)}
        target = 2026
    
    pos = {id_: pos for pos, id_ in grid.items()}  # Flip the map, ID to position.

    for _ in range(2):
        for _ in range(4):
            if all(
                (pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]) == (given[a][0] - given[b][0], given[a][1] - given[b][1])
                for a, b in itertools.combinations(given, r=2)
            ):
                break
            # Rotate.
            pos = {i: aoc.rotate_clockwise(*j) for i, j in pos.items()}
        else:
            # Flip.
            pos = {i: (-x, y) for i, (x, y) in pos.items()}
            continue
        break

    shift_x, shift_y = given[1][0] - pos[1][0], given[1][1] - pos[1][1]
    t_x, t_y = pos[target]
    return f"{t_x + shift_x},{t_y + shift_y}"


SAMPLE = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3"
TESTS = [(1, SAMPLE, 6), (2, SAMPLE, "12,22")]

# vim:expandtab:sw=4:ts=4

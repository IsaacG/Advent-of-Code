#!/bin/python
"""Advent of Code, 2026 Day 1: Fulminating Farmland."""
from __future__ import annotations

import collections
from lib import aoc

COLORS = "roygbv" * 2


def solve(data: str, part: int) -> int:
    """Compute how far the robot travels."""
    # Compute the direct distance from one color to another.
    distance = {i: {} for i in set(COLORS)}
    for i in distance:
        s = COLORS.index(i)
        for j in distance:
            e = COLORS.index(j, s + 1)
            distance[i][j] = e - s

    position = "r"
    total = 0

    if part == 1:
        # Move from position to position.
        for next_position in data:
            total += distance[position][next_position]
            position = next_position
        return total

    # Track the unused positions with a Counter.
    options = collections.Counter(data)
    while any(options.values()):
        # Pick the position farthest away.
        pick = max(
            (next_position for next_position in distance if options[next_position]),
            key=lambda x: distance[position][x],
        )
        options[pick] -= 1
        total += distance[position][pick]
        position = pick
    return total


TESTS = [
    (1, "obbvb", 16),
    (1, "roygbv", 11),
    (1, "vbgyor", 30),
    (1, "vvvvvv", 35),
    (2, "rybryb", 32),
    (2, "vrvbvg", 33),
    (2, "groovyyoyo", 55),
    (2, "roygbvroygbvroygbv", 103),
]
# vim:expandtab:sw=4:ts=4

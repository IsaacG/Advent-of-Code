#!/bin/python
"""Advent of Code, 2026 Day 3: Foggy Forest."""

import itertools
from lib import aoc
from lib import helpers


def solve(data: helpers.Map, part: int) -> int:
    trees = data.coords["#"]
    total = 0
    # Find tree-pairs and see if they make a square.
    for a, b in itertools.combinations(sorted(trees), r=2):
        ax, ay = a
        bx, by = b
        # Filter to avoid double counting.
        if not (ax < bx and ay <= by):
            continue
        if part == 1:
            # For part 1, consider points a, b that are diagonal corners.
            # Use coordinates to compute the other two corners.
            if bx - ax != by - ay:
                continue
            c, d = (bx, ay), (ax, by)
        else:
            # Part two: consider a, b to be top left, top right.
            # Rotate a->b 90 deg clockwise for c (bottom left).
            # Apply a->b offset from c (bottom left) to find d (bottom right).
            dx = bx - ax
            dy = by - ay
            c = (ax - dy, ay + dx)
            d = (c[0] + dx, c[1] + dy)
        if a in trees and b in trees and c in trees and d in trees:
            total += 1

    return total


SAMPLE = ["""\
#.#.#
.....
#.#.#
.....
#.#.#""", """\
#####
#####
#####
#####
#####""", """\
#.###
.##.#
##.##
.#.#.
.##.#""", """\
#######
#######
#######
#######
#######
#######
#######"""
]
TESTS = [
    (1, SAMPLE[0], 5),
    (1, SAMPLE[1], 30),
    (2, SAMPLE[2], 5),
    (2, SAMPLE[3], 196),
]
# vim:expandtab:sw=4:ts=4

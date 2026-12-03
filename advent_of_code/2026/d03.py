#!/bin/python
"""Advent of Code, ${title}."""

import itertools
from lib import aoc
from lib import helpers


def solve(data: helpers.Map, part: int) -> int:
    trees = data.coords["#"]
    total = 0
    for a, b in itertools.combinations(sorted(trees), r=2):
        ax, ay = a
        bx, by = b
        if not (ax < bx and ay <= by):
            continue
        if part == 1:
            if bx - ax != by - ay:
                continue
            c, d = (bx, ay), (ax, by)
        else:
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

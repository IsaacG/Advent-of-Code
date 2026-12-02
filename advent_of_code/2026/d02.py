#!/bin/python
"""Advent of Code, 2026 Day 1: Fulminating Farmland."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import re

from lib import aoc


def solve(data: str, part: int) -> int:
    # print("\n".join(["==="] + [f"{k}={v!r}" for k, v in locals().items()] + ["==="]))
    # return (part1 if part == 1 else part2)(data)
    COLORS = "roygbvroygbvroygbvroyg"
    dist = {i: {} for i in set(COLORS)}
    for i in set(COLORS):
        s = COLORS.index(i)
        for j in set(COLORS):
            e = COLORS.index(j, s + 1)
            dist[i][j] = e - s

    def p1(data):
        cur = "r"
        total = 0
        for i in data:
            total += dist[cur][i]
            cur = i
        return total

    if part == 1:
        return p1(data)

    # brute force?
    # return max(p1(i) for i in itertools.permutations(data))
    cur = "r"
    total = 0
    options = collections.Counter(data)
    while any(options.values()):
        pick = max((i for i in dist if options[i]), key=lambda x: dist[cur][x])
        options[pick] -= 1
        total += dist[cur][pick]
        cur = pick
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

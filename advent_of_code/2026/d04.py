#!/bin/python
"""Advent of Code, 2026 Day 4: Perilous Pier."""

import itertools
from lib import aoc


def best(line: str) -> int:
    n = len(line)
    for i in itertools.count(1):
        if all(
            len(set(group) - {"?"}) <= 1
            for group in itertools.zip_longest(*itertools.batched(line, n=i), fillvalue="?")
        ):
            return i


def solve(data: str, part: int) -> int:
    if part == 1:
        return sum(best(line) for line in data)
    return best("".join(data))


SAMPLE = ["""\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""", """\
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r""",
]
TESTS = [(1, SAMPLE[0], 16), (2, SAMPLE[1], 16)]
# vim:expandtab:sw=4:ts=4

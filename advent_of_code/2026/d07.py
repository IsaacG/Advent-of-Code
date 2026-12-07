#!/bin/python
"""Advent of Code, 2026 Day N: ${title}."""
from __future__ import annotations

import z3

from lib import aoc


def solve(data: str, part: int) -> int:
    target = "SHOVEL" if part == 1 else "X"

    z3vars = {}
    s = z3.Solver()

    def z3x(v):
        if v not in z3vars:
            z3vars[v] = z3.Real(f"{v}_x"), z3.Real(f"{v}_y")
        return z3vars[v][0]

    def z3y(v):
        return z3vars[v][1]

    def to_pos(s):
        return tuple(int(i) for i in s.split(",", 1))

    for line in data:
        if "at" in line:
            var, (x, y) = line[0], to_pos(line[3])
            s.add(z3x(var) == x)
            s.add(z3y(var) == y)
        elif "from" in line:
            var, (x, y), src = line[0], to_pos(line[2]), line[4]
            s.add(z3x(var) == z3x(src) + x)
            s.add(z3y(var) == z3y(src) + y)
        elif "between" in line:
            var, a, b = line[0], line[3], line[5]
            s.add(z3x(var) == (z3x(a) + z3x(b)) / 2)
            s.add(z3y(var) == (z3y(a) + z3y(b)) / 2)

    assert s.check()
    m = s.model()
    x = m[z3x(target)]
    y = m[z3y(target)]
    return f"{x},{y}"


SAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
TESTS = [(1, SAMPLE, "10185,13797")]
# vim:expandtab:sw=4:ts=4

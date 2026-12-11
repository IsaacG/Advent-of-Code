#!/bin/python
"""Advent of Code, 2026 Day N: ${title}."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import operator
import re

from lib import aoc

log = logging.info

DEBUG = True

def solve(data: str, part: int) -> int:
    if part == 1:
        acc = 2026
        for line in data:
            if "+" in line:
                op, operand = operator.add, line[4]
            else:
                op, operand = operator.sub, line[2]
            cond_var = line[-1] if "if" in line else None
            cond = operator.gt if ">" in line else operator.lt if "<" in line else None
            if cond is None:
                acc = op(operand, acc)
            elif cond(acc, cond_var):
                acc = op(operand, acc)
        return acc

    ranges = [[2026, 2026]]
    print(ranges)
    for idx, line in enumerate(data[::-1]):
        match line:
            case "acc", "=", "acc", "+", val:  # a = b + val  ->  b = a - val
                ranges = [(lo - val, hi - val) for lo, hi in ranges]
            case "acc", "=", val, "-", "acc":  # a = val - b  ->  b = val - a
                ranges = [(val - hi, val - lo) for lo, hi in ranges]
                ranges.reverse()
            case "acc", "=", "acc", "+", val, "if", "acc", ">", cond:
                over_ranges = [(lo - val, hi - val) for lo, hi in ranges]
                over_ranges = [
                    (max(lo, cond + 1), hi) for lo, hi in over_ranges
                    if hi > cond
                ]
                under_ranges = [
                    (lo, min(hi, cond)) for lo, hi in ranges
                    if lo <= cond
                ]
                ranges = sorted(over_ranges + under_ranges)
            case "acc", "=", val, "-", "acc", "if", "acc", ">", cond:
                over_ranges = [(val - hi, val - lo) for lo, hi in ranges]
                over_ranges = [
                    (max(lo, cond + 1), hi) for lo, hi in over_ranges
                    if hi > cond
                ]
                under_ranges = [
                    (lo, min(hi, cond)) for lo, hi in ranges
                    if lo <= cond
                ]
                ranges = sorted(over_ranges + under_ranges)
            case "acc", "=", "acc", "+", val, "if", "acc", "<", cond:
                under_ranges = [(lo - val, hi - val) for lo, hi in ranges]
                under_ranges = [
                    (lo, min(hi, cond - 1)) for lo, hi in under_ranges
                    if lo < cond
                ]
                over_ranges = [
                    (max(lo, cond), hi) for lo, hi in ranges
                    if hi >= cond
                ]
                ranges = sorted(over_ranges + under_ranges)
            case "acc", "=", val, "-", "acc", "if", "acc", "<", cond:
                under_ranges = [(val - hi, val - lo) for lo, hi in ranges]
                if idx == 1:
                    print("pot under", under_ranges)
                under_ranges = [
                    (lo, min(hi, cond - 1)) for lo, hi in under_ranges
                    if lo < cond
                ]
                over_ranges = [
                    (max(lo, cond), hi) for lo, hi in ranges
                    if hi >= cond
                ]
                if idx == 1:
                    print("over", over_ranges)
                    print("under", under_ranges)
                ranges = sorted(over_ranges + under_ranges)
        print(idx, line)
        print("raw", ranges)
        combined = []
        (rlo, rhi), *rest = ranges
        for lo, hi in rest:
            if lo <= rhi + 1:
                rhi = max(hi, rhi)
            else:
                combined.append((rlo, rhi))
                rlo, rhi = lo, hi
        combined.append((rlo, rhi))
        print("combined", combined)
        ranges = combined
    return sum(b -a + 1 for a, b in ranges)





SAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""

TESTS = [
    (1, SAMPLE, 3545),
    (2, SAMPLE, 40),
]
# vim:expandtab:sw=4:ts=4

#!/bin/python
"""Advent of Code, 2026 Day 8: Word Pass."""

import math
from lib import aoc


def solve(data: str, part: int) -> int:
    seed, start, length = (line[-1] for line in data)
    seed_len = len(seed)

    def char_at(n: int) -> str:
        if n < seed_len:
            return seed[n]
        # Derived from:
        # 1. The quadratic equation, applied to
        # 2. length = initial + (step * (step + 1) / 2)
        c = -2 * (n + 1 - seed_len)
        step = math.ceil((math.sqrt(1 - (4 * c)) - 1) / 2)
        # Distance from the end of the step to the position `n`.
        offset = seed_len + step * (step + 1) // 2 - n - 2
        return char_at(step + offset)

    if part == 2:
        start += 100000000000000
    return "".join(char_at(n) for n in range(start - 1, start + length - 1))


SAMPLE = """\
Seed: abcde
Password start: 60
Password length: 8"""
TESTS = [(1, SAMPLE, "dceacbed"), (2, SAMPLE, "edebcaac")]

# vim:expandtab:sw=4:ts=4

#!/bin/python
"""Advent of Code, 2026 day 1: Dusty Shed."""
from __future__ import annotations

import collections
import math

from lib import aoc


def solve(data: list[int], part: int) -> int:
    counts = collections.Counter(data).most_common()
    parts = counts[:3] if part == 1 else counts[-3:]
    return math.prod(i for i, _ in parts)


# vim:expandtab:sw=4:ts=4

#!/bin/python
"""Advent of Code, ${title}."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import re

from lib import aoc

InputType = list[list[str]]
log = logging.info

DEBUG = True
# Default is True. On live solve, submit one tests pass.
# SUBMIT = {1: False, 2: False}
# PARSER = aoc.parse_ints
# PARSER = str
# PARSER = str.splitlines
# PARSER = aoc.parse_multi_str_per_line
# PARSER = int
# PARSER = aoc.parse_one_int_per_line
# PARSER = aoc.parse_ints_one_line
# PARSER = aoc.parse_ints_per_line
# PARSER = aoc.parse_re_group_str(r"(a) .* (b) .* (c)")
# PARSER = aoc.parse_re_findall_str(r"(a|b|c)")
# PARSER = aoc.parse_multi_mixed_per_line
# PARSER = aoc.parse_re_group_mixed(r"(foo) .* (\d+)")
# PARSER = aoc.parse_re_findall_mixed(r"\d+|foo|bar")
# PARSER = aoc.ParseBlocks([aoc.parse_one_str_per_line, aoc.parse_re_findall_int(r"\d+")])
# PARSER = aoc.ParseOneWord(aoc.Board.from_int_block)
# PARSER = aoc.CoordinatesParser(chars=None, origin_top_left=True)
# max_x, max_y = width - 1, height - 1


def solve(data: InputType, part: int) -> int:
    if part == 1:
        return math.prod(i for i, _ in collections.Counter(data).most_common(3))
    return math.prod(i for i, _ in collections.Counter(data).most_common()[-3:])
    return None


SAMPLE = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""
TESTS = [
    (1, SAMPLE, 186276),
    (2, SAMPLE, 193050),
]
# vim:expandtab:sw=4:ts=4

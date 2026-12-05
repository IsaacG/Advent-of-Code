#!/bin/python
"""Advent of Code, 2026 Day 5: ${title}."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import re

from lib import aoc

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


def apply(val, button):
    if button == "bksp":
        return val[:-1] or "0"
    if button == "oct":
        return oct(int(val)).removeprefix("0o")
    if "->" in button:
        a, b = button.split("->", 1)
        return val.replace(a, b)
    if button[0] == "/":
        return str(int(val) // int(button[1:]))
    if button[0] == "*":
        return str(int(val) * int(button[1:]))
    if val == "0":
        return button
    return val + button

def solve(data: str, part: int) -> int:
    # print("\n".join(["==="] + [f"{k}={v!r}" for k, v in locals().items()] + ["==="]))
    buttons = set(data.replace("[", "").replace("]", "").split())
    # print(buttons)
    vals = {"0"}
    seen = vals.copy()
    n = 0
    while vals:
        n += 1
        if part == 1 and n == 4:
            break
        new = set()
        for v in vals:
            for b in buttons:
                got = apply(v, b)
                if len(got) <= 4:
                    new.add(apply(v, b))
        vals = new - seen
        seen |= new
        
    return sum(int(i) for i in seen)


# def part1(data: InputType) -> int:
# def part2(data: InputType) -> int:


def xinput_parser(self, data: str) -> InputType:
    """Parse the input data."""
    return data.splitlines()
    return data
    return [int(i) for i in data.splitlines()]
    mutate = lambda x: (x[0], int(x[1])) 
    return [mutate(line.split()) for line in data.splitlines()]
    # Words: mixed str and int
    return [
        tuple(
            int(i) if i.isdigit() else i
            for i in line.split()
        )
        for line in data.splitlines()
    ]
    # Regex splitting
    patt = re.compile(r"(.*) can fly (\d+) km/s for (\d+) seconds, but then must rest for (\d+) seconds.")
    return [
        tuple(
            int(i) if i.isdigit() else i
            for i in patt.match(line).groups()
        )
        for line in data.splitlines()
    ]

SAMPLE = ["""\
[9] [*9] [/2] [1->9] [oct] [bksp]""", """\
""", """\
""", """\
""", """\
""", """\
""",
]
TESTS = [
    (1, SAMPLE[0], 4268),
    (2, SAMPLE[0], 35332647),
]
# vim:expandtab:sw=4:ts=4

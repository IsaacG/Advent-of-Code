#!/bin/python
"""Advent of Code, 2026 Day 8: Word Pass."""

import collections
import functools
import itertools
import logging
import math
import re

from lib import aoc

log = logging.info

DEBUG = True

def solve(data: str, part: int) -> int:
    seed, start, length = (line[-1] for line in data)
    if part == 2:
        start += 100000000000000
    needed = start + length
    if part == 1:
        for step in itertools.count(1):
            if len(seed) > 1_000_000:
                return
            extra = seed[step - 1: step - 1 + step][::-1]
            seed += extra
            if len(seed) >= needed:
                return seed[start - 1: start - 1 + length]

    # return (part1 if part == 1 else part2)(data)
    size = len(seed)
    for step in itertools.count(1):
        prior = size
        size += step
        if size >= needed:
            break

    last_step = step
    needed = last_step * 2
    start -= prior
    extra = ""
    assert needed >= start + length
    for step in itertools.count(1):
        extra = seed[step - 1: step - 1 + step][::-1]
        seed += extra
        if len(seed) >= needed:
            break
    extra = seed[last_step - 1: last_step - 1 + last_step][::-1]
    return extra[start - 1: start - 1 + length]


SAMPLE = """\
Seed: abcde
Password start: 60
Password length: 8"""
TESTS = [(1, SAMPLE, "dceacbed"), (2, SAMPLE, "edebcaac")]

# vim:expandtab:sw=4:ts=4

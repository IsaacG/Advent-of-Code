#!/bin/python
"""Advent of Code, 2026 Day N: ${title}."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import re
import heapq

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


def min_moves(data: helpers.Map, part: int) -> int:
    space = data.coords["@"] | data.coords["S"] | data.coords["."]

    def solve_for(start):
        todo = collections.deque()
        todo.append((0, start))
        seen = {start}
        while todo:
            steps, pos = todo.popleft()
            if pos in data.coords["S"]:
                return steps
            steps += 1
            for n in aoc.neighbors_t(*pos):
                if n in space and n not in seen:
                    seen.add(n)
                    todo.append((steps, n))

    return sum(solve_for(s) for s in data.coords["@"])


def min_moves2(data: helpers.Map, part: int) -> int:
    space = data.coords["@"] | data.coords["S"] | data.coords["."]

    positions = tuple(sorted(data.coords["@"]))
    shelters = sorted(data.coords["S"])
    count = len(positions)

    step_map = []
    for start in shelters:
        distances = {start: 0}
        todo = collections.deque()
        todo.append(start)
        while todo:
            pos = todo.popleft()
            steps = distances[pos] + 1
            for n in aoc.neighbors_t(*pos):
                if n in space and n not in distances:
                    distances[n] = steps
                    todo.append(n)
        step_map.append(distances)

    todo = collections.deque()
    todo = []
    heapq.heappush(todo, (0, 0, positions))
    seen = {positions}

    while todo:
        _, steps, positions = heapq.heappop(todo)
        if all(a == b for a, b in zip(positions, shelters)):
            return steps
        steps += 1
        for dx, dy in aoc.FOUR_DIRECTIONS_T:
            np = tuple((n if (n := (x + dx, y + dy)) in space else (x, y)) for x, y in positions)
            if np in seen:
                continue
            seen.add(np)
            cost = max(distances[p] for p, distances in zip(np, step_map))
            heapq.heappush(todo, (cost + steps, steps, np))


def solve(data: str, part: int) -> int:
    if part == 1:
        return math.prod(min_moves(d, part) for d in data)
    return math.prod(min_moves2(d, part) for d in data)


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
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""", """\
""", """\
""", """\
""", """\
""", """\
""",
]
TESTS = [
    (1, SAMPLE[0], 48384),
    (2, SAMPLE[0], 21*16*34),
]
# vim:expandtab:sw=4:ts=4

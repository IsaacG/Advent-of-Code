#!/bin/python
"""Advent of Code, 2026 Day N: ${title}."""
from __future__ import annotations

import collections
import functools
import heapq
import itertools
import logging
import math
import re

from lib import aoc

log = logging.info

DEBUG = True

REVERSE = {(x, y): (-x, -y) for x, y in aoc.FOUR_DIRECTIONS_T}
MAX = 1_000_000_000_000_000_000




def solve(data: str, part: int, testing) -> int:
    templates = {name.split('"')[1]: (template, plan) for name, template, plan in data}

    def render_r1(room):
        d = templates[room][0]
        for y in range(d.height):
            rooms = [d.chars[x, y] for x in range(d.width)]
            render_mundanes(rooms)


    def render_mundanes(rooms):
        line = []
        for room in rooms:
            line.append(aoc.COLOR_SOLID + (aoc.COLOR_EMPTY if (0,1) in distance(room, 0) else aoc.COLOR_SOLID) + aoc.COLOR_SOLID)
        print("".join(line))

        line = []
        for room in rooms:
            line.append((aoc.COLOR_EMPTY if (1,0) in distance(room, 0) else aoc.COLOR_SOLID) + " " + (aoc.COLOR_EMPTY if (-1,0) in distance(room, 0) else aoc.COLOR_SOLID))
        print("".join(line))

        line = []
        for room in rooms:
            line.append(aoc.COLOR_SOLID + (aoc.COLOR_EMPTY if (0,-1) in distance(room, 0) else aoc.COLOR_SOLID) + aoc.COLOR_SOLID)
        print("".join(line))

    @functools.cache
    def mundane(room):
        d = templates[room][1]
        doors = {
            (1, 0): next(pos for pos, char in d.chars.items() if char == "." and pos[0] == 0),
            (-1, 0): next(pos for pos, char in d.chars.items() if char == "." and pos[0] == d.max_x),
            (0, 1): next(pos for pos, char in d.chars.items() if char == "." and pos[1] == 0),
            (0, -1): next(pos for pos, char in d.chars.items() if char == "." and pos[1] == d.max_y),
        }
        spaces = d.coords["."]
        distances = {i: {} for i in doors}
        for start in doors:
            todo = collections.deque()
            todo.append((0, doors[start]))
            seen = set()
            while todo:
                steps, pos = todo.popleft()
                if pos in doors.values() and pos != doors[start]:
                    n = next(i for i, j in doors.items() if pos == j)
                    distances[start][n] = steps
                steps += 1
                for n in aoc.neighbors_t(*pos):
                    if n in spaces and n not in seen:
                        seen.add(n)
                        todo.append((steps, n))
        out = {}
        for i, j in distances.items():
            if not j:
                continue
            out[i] = {REVERSE[direction]: steps for direction, steps in j.items()}
        return out

    @functools.cache
    def one_expansion(room, expansions):
        d = templates[room][0]
        # inbound
        doors = {
            (1, 0): [(0, y) for y in range(d.height) if (1, 0) in distance(d.chars[0, y], expansions)],
            (-1, 0): [(d.max_x, y) for y in range(d.height) if (-1, 0) in distance(d.chars[d.max_x, y], expansions)],
            (0, 1): [(x, 0) for x in range(d.width) if (0, 1) in distance(d.chars[x, 0], expansions)],
            (0, -1): [(x, d.max_y) for x in range(d.width) if (0, -1) in distance(d.chars[x, d.max_y], expansions)],
        }
        if testing:
            doors = {
                (1, 0): [(0, 2)],
                (-1, 0): [(4, 2)],
                (0, 1): [(2, 0)],
                (0, -1): [(2, 4)],
            }
        else:
            for i in doors.values():
                assert len(i) <= 1
                if i:
                    x, y = i[0]
                    assert (x in {0, d.max_x} and y == d.max_y // 2) or (x == d.max_x // 2 and y in {0, d.max_y})
        door_direction_in = {j: d for d, i in doors.items() for j in i}
        door_direction_out = {i: REVERSE[d] for i, d in door_direction_in.items()}
        out = collections.defaultdict(dict)

        for start_pos, start_direction in door_direction_in.items():
            distances = collections.defaultdict(dict)
            todo = []
            heapq.heappush(todo, (0, start_pos, start_direction))
            while todo:
                steps, pos, direction = heapq.heappop(todo)
                if steps >= distances.get((pos, direction), MAX):
                    continue
                # print(f"{room=}: {start_pos=}, {start_direction=} to {pos=}, {direction=}: {steps=}")
                for next_dir, additional_steps in distance(d.chars[pos], expansions).get(direction, {}).items():
                    nsteps = steps + additional_steps + 1
                    npos = pos[0] + next_dir[0], pos[1] + next_dir[1]
                    if npos in d.chars:
                        heapq.heappush(todo, (nsteps, npos, next_dir))
                    elif nsteps < out[start_direction].get(next_dir, MAX):
                        if testing and pos not in {(0, 2), (4, 2), (2, 0), (2, 4)}:
                            continue
                        out[start_direction][next_dir] = nsteps - 1
                        # print(f"{room=}, Starting from {start_pos}, {nsteps=} to door {npos} facing {next_dir}")
            for end_pos, end_direction in door_direction_out.items():
                if (end_pos, end_direction) in distances:
                        out[start_direction][end_direction] = distances[end_pos, end_direction]

        return out


    @functools.cache
    def distance(room, expansions):
        if expansions == 0:
            return mundane(room)

        return one_expansion(room, expansions - 1)

    for i in range(10):
        print(i, distance("T", i)[1,0][1,0])
    got = distance("T", 9)[1,0][1,0]
    # assert got not in {28272851143562, 857610888794362, 26014233347891950, 29220522606713, 886356974759024}
    return got


SAMPLE = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""
TESTS = [
    (1, SAMPLE, 19472200),
]
# vim:expandtab:sw=4:ts=4

#!/bin/python
"""Advent of Code, 2026 Day N: ${title}."""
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


def solve(data: str, part: int) -> int:
    solved = {}
    between = collections.defaultdict(list)
    relative_to = collections.defaultdict(list)
    doubles = collections.defaultdict(list)
    for line in data:
        if "at" in line:
            solved[line[0]] = tuple(int(i) for i in line[3].split(",", 1))
        elif "from" in line:
            relative_to[line[0]].append((tuple(int(i) for i in line[2].split(",", 1)), line[4]))
            # relative_to[line[4]].append((tuple(-int(i) for i in line[2].split(",", 1)), line[0]))
        elif "between" in line:
           between[line[0]].append((line[3], line[5]))
           # doubles[line[3]].append((line[5], line[0]))
           # doubles[line[5]].append((line[3], line[0]))
        else:
            raise ValueError(line)


    # print(f"{solved=}")
    # print(f"{relative_to=}")
    # print(f"{between=}")
    # print(f"{doubles=}")

    needs = set()
    target = "SHOVEL" if part == 1 else "X"
    explore = {target}
    while explore:
        nn = set()
        for i in explore:
            if i in relative_to:
                nn.update(j[1] for j in relative_to[i])
            if i in between:
                nn.update(k for j in between[i] for k in j)
            if i in doubles:
                nn.update(k for j in doubles[i] for k in j)
        # print(explore, "=>", nn)
        explore = nn - needs
        if nn:
            needs.update(nn)
    # print(needs)

    import z3
    s = z3.Solver()
    ints = {}
    for item in set(solved) | set(between) | set(relative_to):
        ints[item] = z3.Real(f"{item}_x"), z3.Real(f"{item}_y")
    for item, (x, y) in solved.items():
        s.add(ints[item][0] == x)
        s.add(ints[item][1] == y)
    for item, r in relative_to.items():
        for delta, src in r:
            if src not in ints:
                ints[src] = z3.Real(f"{src}_x"), z3.Real(f"{src}_y")
            s.add(ints[item][0] == ints[src][0] + delta[0])
            s.add(ints[item][1] == ints[src][1] + delta[1])
    for item, pairs in between.items():
        for a, b in pairs:
            for src in (a, b):
                if src not in ints:
                    ints[src] = z3.Real(f"{src}_x"), z3.Real(f"{src}_y")
            s.add(2 * ints[item][0] == (ints[a][0] + ints[b][0]))
            s.add(2 * ints[item][1] == (ints[a][1] + ints[b][1]))
    assert s.check()
    m = s.model()
    x = m[ints[target][0]]
    y = m[ints[target][1]]
    return f"{x},{y}"




    
    if False:
        needs = set(relative_to) | set(between) | set(doubles)
    needs -= set(solved)
    print(needs)

    while target in needs:
        found = False
        for i in list(needs):
            assert i not in solved
            if i in relative_to:
                for (dx, dy), src in relative_to[i]:
                    if src in solved:
                        needs.remove(i)
                        found = True
                        solved[i] = solved[src][0] + dx, solved[src][1] + dy
                        break
            if i in between:
                for a, b in between[i]:
                    if a in solved and b in solved:
                        needs.remove(i)
                        found = True
                        ax, ay = solved[a]
                        bx, by = solved[b]
                        solved[i] = (ax + bx) // 2, (ay + by) // 2
                        break
            if i in doubles:
                for a, b in doubles[i]:
                    if a in solved and b in solved:
                        needs.remove(i)
                        found = True
                        pa, pb = solved[a], solved[b]
                        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
                        solved[i] = pb[0] + dx, pb[1] + dy
                        break
        if not found:
            known = set(solved)
            print("Nothing found")
            print("Needs", needs)
            for i in needs:
                print(f"== {i} ==")
                if i in relative_to:
                    for (dx, dy), src in relative_to[i]:
                        if src in known:
                            assert False
                if i in between:
                    for a, b in between[i]:
                        if a in known and b in known:
                            assert False
                if i in doubles:
                    for a, b in doubles[i]:
                        if a in known and b in known:
                            assert False


            return
    s = solved["SHOVEL"]
    for a, b in solved.items():
        print(f"{a}: {b}")
    return f"{s[0]},{s[1]}"



SAMPLE = ["""\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""", """\
""", """\
""", """\
""", """\
""", """\
""",
]
TESTS = [
    (1, SAMPLE[0], "10185,13797"),
    (2, SAMPLE[0], None),
]
# vim:expandtab:sw=4:ts=4

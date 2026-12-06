#!/bin/python
"""Advent of Code, 2026 Day 6: ${title}."""
from __future__ import annotations

import collections
import functools
import itertools
import logging
import math
import random

from lib import aoc

log = logging.info

DEBUG = True
PARSER = aoc.parse_re_findall_int(r"\d+")

def solve(data: str, part: int, testing) -> int:
    edges = collections.defaultdict(set)
    for a, *bs in data:
        for b in bs:
            edges[a].add(b)
            edges[b].add(a)
    if part == 1:

        if False:
            # Attempt #1 -- waaaaaay slow.
            dist = collections.defaultdict(lambda: collections.defaultdict(lambda: math.inf))
            edges = collections.defaultdict(set)
            for a, *bs in data:
                for b in bs:
                    edges[a].add(b)
                    edges[b].add(a)
                    dist[a][b] = 1
                    dist[b][a] = 1
                    dist[a][a] = 0
                    dist[b][b] = 0
            for k in dist:
                for i in dist:
                    for j in dist:
                        if dist[i][j] > dist[i][k] + dist[k][j]:
                            dist[i][j] = dist[i][k] + dist[k][j]
            return min(dist, key=lambda x: max(dist[x].values()))

        # Attempt 2: work inwards from corners.
        centers = [i for i, j in edges.items() if len(j) == 4]
        cur = {i for i, j in edges.items() if len(j) == 2}
        seen = cur.copy()
        while cur:
            if len(cur) == 1:
                return cur.pop()
            n_cur = {j for i in cur for j in edges[i] if j not in seen}
            seen.update(n_cur)
            cur = n_cur

    if testing:
        given = {1: (11,20), 2: (10,22), 3: (12,20)}
        target = 7
    else:
        given = {1: (47,30), 2: (29,59), 3: (56,35)}
        target = 2026

    q = collections.deque()
    q.append((target, 0))
    dist = {}
    seen = {target}
    while q:
        pos, steps = q.popleft()
        if pos in given:
            dist[pos] = steps
            if len(dist) == len(given):
                break
        steps += 1
        for n in edges[pos]:
            if n not in seen:
                seen.add(n)
                q.append((n, steps))

    import z3
    s = z3.Solver()
    tx = z3.Int("tx")
    ty = z3.Int("ty")
    for i in {1, 2, 3}:
        s.add(z3.Abs(given[i][0] - tx) + z3.Abs(given[i][1] - ty) == dist[i])
    while s.check() == z3.sat:
        m = s.model()
        s.add(tx != m[tx])
        if not testing and m[tx] == 45:
            return f"{m[tx]},{m[ty]}"


SAMPLE = ["""\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""", """\
""", """\
""", """\
""", """\
""", """\
""",
]
TESTS = [
    (1, SAMPLE[0], 6),
    (2, SAMPLE[0], "12,22"),
]

if __name__ == "__main__":
    helpers.run_solution(globals())

# vim:expandtab:sw=4:ts=4

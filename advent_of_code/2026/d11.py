#!/bin/python
"""Advent of Code, 2026 Day 11: Sprawling Warehouse."""
import operator
from lib import aoc

OPS = {"+": operator.add, "-": operator.sub, "<": operator.lt, ">": operator.gt}


def solve(data: list[str | int], part: int) -> int:
    acc = 2026

    if part == 1:
        for line in data:
            match line:
                case "acc", "=", a, op, b:
                    val = ({a, b} - {"acc"}).pop()
                    acc = OPS[op](val, acc)
                case "acc", "=", a, op, b, "if", "acc", comp, cond:
                    val = ({a, b} - {"acc"}).pop()
                    if OPS[comp](acc, cond):
                        acc = OPS[op](val, acc)

        return acc

    def mutate(ranges: list[tuple[int, int]], op: str, val: int) -> list[tuple[int, int]]:
        if op == "+":  # a = b + val  ->  b = a - val
            return [(lo - val, hi - val) for lo, hi in ranges]
        # a = val - b  ->  b = val - a
        ranges = [(val - hi, val - lo) for lo, hi in ranges]
        ranges.reverse()
        return ranges

    ranges = [[acc, acc]]
    for line in data[::-1]:
        match line:
            case "acc", "=", a, op, b:
                ranges = mutate(ranges, op, ({a, b} - {"acc"}).pop())
            case "acc", "=", a, op, b, "if", "acc", ">", cond:
                # Either we mutate the values (contraining the result to be `> cond`)
                # or we reuse the existing values (constaining the result to be `<= cond`).
                mutated_range = mutate(ranges, op, ({a, b} - {"acc"}).pop())
                mutated_range = [
                    (max(lo, cond + 1), hi) for lo, hi in mutated_range
                    if hi > cond
                ]
                clamped_range = [
                    (lo, min(hi, cond)) for lo, hi in ranges
                    if lo <= cond
                ]
                ranges = sorted(mutated_range + clamped_range)
            case "acc", "=", a, op, b, "if", "acc", "<", cond:
                mutated_range = mutate(ranges, op, ({a, b} - {"acc"}).pop())
                mutated_range = [
                    (lo, min(hi, cond - 1)) for lo, hi in mutated_range
                    if lo < cond
                ]
                clamped_range = [
                    (max(lo, cond), hi) for lo, hi in ranges
                    if hi >= cond
                ]
                ranges = sorted(clamped_range + mutated_range)
            case _:
                raise ValueError(f"Unhandled {line}")

        # Combine adjacent or overlapping ranges.
        combined = []
        (rlo, rhi), *rest = ranges
        for lo, hi in rest:
            if lo <= rhi + 1:
                rhi = max(hi, rhi)
            else:
                combined.append((rlo, rhi))
                rlo, rhi = lo, hi
        combined.append((rlo, rhi))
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

#!/bin/python
"""Advent of Code, 2026 Day 5: ${title}."""
from __future__ import annotations

from lib import aoc


def push(screen: str, button: str) -> str:
    number = int(screen)
    if button == "bksp":
        return screen[:-1] or "0"
    if button == "oct":
        return f"{number:o}"
    if "->" in button:
        return screen.replace(*button.split("->", 1))
    if button[0] == "/":
        return str(number // int(button[1:]))
    if button[0] == "*":
        return str(number * int(button[1:]))
    if screen == "0":
        return button
    return screen + button


def solve(data: str, part: int) -> int:
    buttons = set(data.replace("[", "").replace("]", "").split())
    latest = {"0"}
    seen = latest.copy()
    pushes = 0
    while latest:
        pushes += 1
        new = set()
        for screen in latest:
            for button in buttons:
                got = push(screen, button)
                if len(got) <= 4:
                    new.add(got)
        latest = new - seen
        seen |= new
        if part == 1 and pushes == 3:
            break
        
    return sum(int(i) for i in seen)


SAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"
TESTS = [(1, SAMPLE, 4268), (2, SAMPLE, 35332647)]
# vim:expandtab:sw=4:ts=4

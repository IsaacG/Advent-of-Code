#!/bin/python
"""Advent of Code, 2026 Day 10: Icy Expanse."""

import collections
import heapq
import math

from lib import aoc


def distances(block: aoc.Map, spaces: set[tuple[int, int]], shelters: set[tuple[int, int]]) -> list[dict[tuple[int, int], int]]:
    """BFS, distance from any position to the shelter."""
    steps = []
    for start in shelters:
        distances = {start: 0}
        todo = collections.deque()
        todo.append(start)
        while todo:
            pos = todo.popleft()
            distance = distances[pos] + 1
            for n in aoc.neighbors_t(*pos):
                if n in spaces and n not in distances:
                    distances[n] = distance
                    todo.append(n)
        steps.append(distances)
    return steps


def solve(data: list[aoc.Map], part: int) -> int:
    out = 1
    for block in data:
        spaces = block.coords["@"] | block.coords["S"] | block.coords["."]
        robots = tuple(sorted(block.coords["@"]))
        shelters = sorted(block.coords["S"])
        step_map = distances(block, spaces, shelters)
        if part == 1:
            out *= sum(distance[robot] for distance, robot in zip(step_map, robots))
        else:
            def cost(positions):
                return max(distances[position] for position, distances in zip(positions, step_map))

            todo = collections.defaultdict(list)
            min_cost = cost(robots)
            todo[min_cost].append((0, robots))
            best_to_state = {}
            seen = set()

            while True:
                while not todo[min_cost]:
                    min_cost += 1
                steps, robots = todo[min_cost].pop()
                seen.add(robots)
                if all(a == b for a, b in zip(robots, shelters)):
                    out *= steps
                    break
                steps += 1
                for dx, dy in aoc.FOUR_DIRECTIONS_T:
                    new_positions = tuple(n if (n := (x + dx, y + dy)) in spaces else (x, y) for x, y in robots)
                    if new_positions in seen:
                        continue
                    if steps > best_to_state.get(new_positions, math.inf):
                        continue
                    best_to_state[new_positions] = steps
                    todo[cost(new_positions) + steps].append((steps, new_positions))

    return out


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
#########################"""
]
TESTS = [
    (1, SAMPLE[0], 48384),
    (2, SAMPLE[0], 21*16*34),
]
# vim:expandtab:sw=4:ts=4

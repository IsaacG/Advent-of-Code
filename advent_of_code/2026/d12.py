#!/bin/python
"""Advent of Code, 2026 Day 12: Unfathomable Workshop."""

import collections
import functools
import heapq
import math

from lib import aoc

MAX = math.inf
Direction = tuple[int, int]
Distances = dict[Direction, dict[Direction, int]]


def mundane(room: aoc.Map) -> Distances:
    """Return the distances as a nested map, direction in -> direction out -> steps."""
    # Hard code: assume one door per wall, always centered.
    doors = {
        (+1, +0): (0, room.max_y // 2),
        (-1, +0): (room.max_x, room.max_y // 2),
        (+0, +1): (room.max_x // 2, 0),
        (+0, -1): (room.max_x // 2, room.max_y),
    }
    door_direction_out = {door: (-x, -y) for (x, y), door in doors.items()}
    # BFS
    spaces = room.coords["."]
    distances = collections.defaultdict(dict)
    for start_direction, start_door in doors.items():
        todo = collections.deque([(0, start_door)])
        seen = {start_door}
        while todo:
            steps, pos = todo.popleft()
            if pos in doors.values() and pos != start_door:
                distances[start_direction][door_direction_out[pos]] = steps
            steps += 1
            for neighbor in aoc.neighbors_t(*pos):
                if neighbor in spaces and neighbor not in seen:
                    seen.add(neighbor)
                    todo.append((steps, neighbor))
    return distances


def solve(data: list[tuple[str, aoc.Map, aoc.Map]], part: int, testing: bool) -> int:
    if part == 2:
        return 0
    templates = {name.split('"')[1]: (template, plan) for name, template, plan in data}

    def one_expansion(room_name: str, expansions: int) -> Distances:
        """Return the distances as a nested map, direction in -> direction out -> steps."""
        expansions -= 1
        room = templates[room_name][0]
        # Hard code: assume one door per wall, always centered.
        door_direction_in = {
            (0, room.max_y // 2): (+1, +0),
            (room.max_x, room.max_y // 2): (-1, +0),
            (room.max_x // 2, 0): (+0, +1),
            (room.max_x // 2, room.max_y): (+0, -1),
        }
        distances = collections.defaultdict(dict)

        # BFS with no loop prevention; single paths only.
        for start_door, start_direction in door_direction_in.items():
            todo: list[tuple[int, tuple[int, int], Direction]] = []
            heapq.heappush(todo, (0, start_door, start_direction))
            while todo:
                steps, pos, direction = heapq.heappop(todo)
                for next_dir, additional_steps in distance(room.chars[pos], expansions).get(direction, {}).items():
                    # Steps from the start to the block exit ... and one more to step into the next block.
                    next_steps = steps + additional_steps + 1
                    next_pos = pos[0] + next_dir[0], pos[1] + next_dir[1]
                    if next_pos in room.chars:
                        heapq.heappush(todo, (next_steps, next_pos, next_dir))
                    else:
                        # Remove the final step into the next block. We just want steps to the exit.
                        distances[start_direction][next_dir] = next_steps - 1
        return distances

    @functools.cache
    def distance(room: str, expansions: int) -> Distances:
        if expansions == 0:
            return mundane(templates[room][1])

        return one_expansion(room, expansions)

    return distance("T", 9)[1,0][1,0]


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

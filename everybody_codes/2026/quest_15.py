"""Everyone Codes Event 2026 Day N."""

import math
import heapq
import collections
import functools
import itertools
import platform

from lib import helpers


def solve(part: int, data: str, testing: bool) -> int:
    """Solve the parts."""
    if testing and part == 0:
        return 0

    mines = data.coords["@"]
    poi = mines | data.coords["S"] | data.coords["E"]
    space = data.coords["."] | poi
    start = data.coords["S"].copy().pop()
    end = data.coords["E"].copy().pop()

    @functools.cache
    def p1_distance(src, dst, incoming):
        q = collections.deque([(0, src, incoming)])
        seen = {}
        while q:
            steps, pos, incoming = q.popleft()
            steps += 1
            for n in helpers.neighbors_t(*pos):
                if n == dst:
                    return steps, pos
                if n in space and n != incoming and n not in seen:
                    q.append((steps, n, pos))


    @functools.cache
    def p1_solve_for(src, remaining, incoming):
        if not remaining:
            return p1_distance(src, end, incoming)[0]

        best = 1e100
        for i in remaining:
            d, via = p1_distance(src, i, incoming)
            cost = p1_solve_for(i, frozenset(remaining - {i}), via)
            best = min(best, d + cost)
        return best

    if part == 1:
        return p1_solve_for(start, frozenset(mines), None)

    needed_sulphur = 2026 if part == 2 else 202620262026

    start_x = start[0]
    center_y = start[1]
    end_x = end[0]

    forks = {x for x in range(start[0], end[0]) if (x, center_y + 1) in space}
    Loop = collections.namedtuple("Loop", "steps sulfur x1 x2 dy width height")
    half_loops = collections.defaultdict(list)
    exits = set()
    for x in sorted(forks):
        for dy in [-1, 1]:
            if (x, dy) in exits:
                continue
            min_y, max_y = 1e10, 0
            steps, sulfur = 0, 0
            direction = (0, dy)
            pos = (x, center_y)
            while not steps or pos[1] != center_y:
                for d in [direction, helpers.rotate_clockwise(*direction), helpers.rotate_counterclockwise(*direction)]:
                    n_pos = pos[0] + d[0], pos[1] + d[1]
                    direction = d
                    if n_pos in space:
                        break
                steps += 1
                pos = n_pos
                if pos in mines:
                    sulfur += 1
                min_y, max_y = min(min_y, pos[1]), max(max_y, pos[1])
            if sulfur:
                half_loops[x].append(Loop(steps=steps, sulfur=sulfur, x1=x, x2=pos[0], dy=dy, width=pos[0] - x, height= max(max_y - center_y, center_y - min_y)))
            exits.add((pos[0], dy))
    grouped_half_loops = []
    todo = set(half_loops)
    while todo:
        first = min(todo)
        last = half_loops[first][0].x2
        group = {loop for x in todo for loop in half_loops[x] if x < last}
        grouped_half_loops.append(group)
        todo -= {loop.x1 for loop in group}

    grouped_full_loops = []
    for group in grouped_half_loops:
        loop_group = []
        for l in group:
            loop_group.append(Loop(steps=l.steps + l.width, sulfur=l.sulfur, x1=l.x1, x2=l.x1, dy=l.dy, width=l.width, height=l.height))
        for a, b in itertools.permutations(group, r=2):
            steps = a.steps + b.steps + abs(a.x2 - b.x2)
            loop_group.append(Loop(steps=steps, sulfur=a.sulfur + b.sulfur, x1=a.x1, x2=b.x1, dy=0, width=max(a.width, b.width), height=a.height + b.height))
        grouped_full_loops.append(loop_group)

    best_loops = {}
    for group in grouped_full_loops:
        for l in group:
            steps = l.steps + abs(l.x1 - l.x2)
            if l.sulfur not in best_loops:
                best_loops[l.sulfur] = steps
            elif steps < best_loops[l.sulfur]:
                best_loops[l.sulfur] = steps

    best_loop = max((l for g in grouped_full_loops for l in g), key=lambda x: x.sulfur / (x.steps + abs(x.x1 - x.x2)))

    loops_taken = (needed_sulphur - 50) // best_loop.sulfur
    steps_taken = loops_taken * (best_loop.steps + abs(best_loop.x1 - best_loop.x2))
    sulfur_taken = loops_taken * best_loop.sulfur

    todo = [(steps_taken, sulfur_taken, 0, start[0])]
    seen = {}
    while todo:
        steps, sulfur, group, x = heapq.heappop(todo)
        if x == end_x:
            return steps
        # Option 1: move straight to the next section.
        if group == 2:
            if sulfur >= needed_sulphur and part == 2 or sulfur == needed_sulphur:
                n_steps = steps + end_x - x
                heapq.heappush(todo, (steps + end_x - x, sulfur, group + 1, end_x))
        else:
            heapq.heappush(todo, (steps, sulfur, group + 1, x))
        # Option 2: take a half-loop and move to the next section.
        for l in grouped_half_loops[group]:
            n_steps = steps + abs(x - l.x1) + l.steps
            n_x = l.x2
            n_sulfur = sulfur + l.sulfur
            if group == 2:
                if n_sulfur < needed_sulphur:
                    continue
                if part == 3 and n_sulfur != needed_sulphur:
                    continue
                n_steps += end_x - n_x
                n_x = end_x
            if seen.setdefault((n_sulfur, group + 1, n_x), n_steps + 1) > n_steps:
                seen[n_sulfur, group + 1, n_x] = n_steps
                heapq.heappush(todo, (n_steps, n_sulfur, group + 1, n_x))
        # Option 3: take a loop.
        if sulfur < needed_sulphur:
            for l in grouped_full_loops[group]:
                n_steps = steps + abs(x - l.x1) + l.steps
                n_x = l.x2
                n_sulfur = sulfur + l.sulfur
                if part != 3 or n_sulfur <= needed_sulphur:
                    if seen.setdefault((n_sulfur, group, n_x), n_steps + 1) > n_steps:
                        seen[n_sulfur, group, n_x] = n_steps
                        heapq.heappush(todo, (n_steps, n_sulfur, group, n_x))
    return
                


TEST_DATA = [
    "S@@E."
]
TESTS = [
    (1, TEST_DATA[0], 0),
]

if __name__ == "__main__":
    helpers.run_solution(globals())

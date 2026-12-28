"""Helper code."""

import collections
import collections.abc
import dataclasses
import datetime
import inspect
import logging
import math
import operator
import os
import re
import resource
import time
import typing

COLOR_SOLID = '█'
COLOR_EMPTY = ' '
T = typing.TypeVar("T")

# 4 cardinal directions
UP, DOWN, RIGHT, LEFT = complex(0, -1), complex(0, 1), complex(1), complex(-1)
FOUR_DIRECTIONS = [UP, DOWN, RIGHT, LEFT]
# UP, DOWN, RIGHT, LEFT = aoc.FOUR_DIRECTIONS
ARROW_DIRECTIONS = {"^": UP, "v": DOWN, ">": RIGHT, "<": LEFT}
ARROW_DIRECTIONS_T = {"^": (0, -1), "v": (0, 1), ">": (1, 0), "<": (-1, 0)}
LETTER_DIRECTIONS = {"U": UP, "D": DOWN, "R": RIGHT, "L": LEFT}
COMPASS_DIRECTIONS = {"S": -1j, "N": 1j, "E": 1, "W": -1}
STRAIGHT_NEIGHBORS = FOUR_DIRECTIONS
FOUR_DIRECTIONS_T = [(0, 1), (1, 0), (0, -1), (-1, 0)]
EIGHT_DIRECTIONS_T = FOUR_DIRECTIONS_T + [(1, 1), (1, -1), (-1, -1), (-1, 1)]
STRAIGHT_NEIGHBORS_T = FOUR_DIRECTIONS_T
DIAGONALS = [((1 + 1j) * -1j ** i) for i in range(4)]
EIGHT_DIRECTIONS = FOUR_DIRECTIONS + DIAGONALS
ALL_NEIGHBORS = EIGHT_DIRECTIONS
ALL_NEIGHBORS_T = EIGHT_DIRECTIONS_T

HEX_AXIAL_DIRS_POINTY_TOP = {
  'e':  +1 +0j,
  'w':  -1 +0j,
  'ne': +1 +1j,
  'nw': +0 +1j,
  'se': +0 -1j,
  'sw': -1 -1j,
}

HEX_AXIAL_DIRS_FLAT_TOP = {
  'n':  +0 +1j,
  's':  +0 -1j,
  'ne': +1 +0j,
  'nw': -1 +1j,
  'se': +1 -1j,
  'sw': -1 +0j,
}

RE_INT = re.compile(r"[+-]?\d{1,1000}")
RE_BOUNDED_INT = re.compile(r"[+-]?\b\d+\b")
LIST_OPS: dict[str, collections.abc.Callable[[collections.abc.Sequence[int]], int]] = {
    "+": sum,
    "*": math.prod,
}
OPERATORS = {
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
    "==": operator.eq,
    "!=": operator.ne,
    "=": operator.eq,
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.floordiv,
}
Interval = tuple[int, int]
DisjointSet = dict[T, tuple[T, int]]


def rotate_clockwise(x: int, y: int) -> tuple[int, int]:
    return y, -x


def rotate_counterclockwise(x: int, y: int) -> tuple[int, int]:
    return -y, x


def bounding_coords(points: collections.abc.Iterable[complex]) -> tuple[int, int, int, int]:
    """Return bounding min (x, y), max (x, y) for coordinates."""
    min_x = int(min(p.real for p in points))
    max_x = int(max(p.real for p in points))
    min_y = int(min(p.imag for p in points))
    max_y = int(max(p.imag for p in points))
    return min_x, min_y, max_x, max_y


def point_set_to_lists(points: set[complex]) -> list[list[bool]]:
    """Convert a set of complex points to a 2D list of bools."""
    min_x, min_y, max_x, max_y = bounding_coords(points)
    rows = []
    for y in range(min_y, max_y + 1):
        row = [x + y * 1j in points for x in range(min_x, max_x + 1)]
        rows.append(row)
    return rows


class LogFormatter(logging.Formatter):
    """Custom log formatter to insert time deltas and part numbers."""
    def __init__(self, day: int = 0, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.last_call = time.perf_counter_ns()
        self.day = day
        self.part = 0

    def set_part(self, part: int) -> None:
        """Set the part number."""
        self.part = part

    def format(self, record) -> str:
        """Format a log record, replacing DAYPART with the day.part."""
        msg = super().format(record)
        if "DAYPART" in msg and self.day and self.part:
            msg = msg.replace("DAYPART", f"{self.day}.{self.part}")
        return msg

    def formatTime(self, record, datefmt=None) -> str:
        """Format the time, including milliseconds since the last log call."""
        if datefmt:
            return super().formatTime(record, datefmt)
        call_time = time.perf_counter_ns()
        delta = call_time - self.last_call
        self.last_call = call_time
        return datetime.datetime.now().strftime(f"%H:%M:%S ({format_ns(delta)})")


def setup_logging(day: int, verbose: int) -> logging.Formatter:
    """Configure logging."""
    log_level = [logging.WARN, logging.INFO, logging.DEBUG][min(2, verbose)]
    handler = logging.StreamHandler()
    formatter = LogFormatter(day, fmt="%(asctime)s [DAYPART|%(funcName)s():L%(lineno)s] %(message)s")
    handler.setFormatter(formatter)
    logging.getLogger().addHandler(handler)
    logging.getLogger().setLevel(log_level)
    return formatter

def setup_resources() -> None:
    """Configure resources to make runner play nicely."""
    os.nice(19)
    try:
        resource.setrlimit(resource.RLIMIT_RSS, (int(10e9), int(100e9)))
    except ValueError:
        pass


def format_ns(ns: float) -> str:
    """Convert nanosecond duration into human time."""
    units = [("ns", 1000), ("µs", 1000), ("ms", 1000), ("s", 60), ("mn", 60)]
    for unit, shift in units:
        if ns < shift:
            break
        ns /= shift
    else:
        unit = "hr"
    return f"{ns:>7.3f} {unit:>2}"


def timed(func: collections.abc.Callable[..., T], *args, **kwargs) -> tuple[str, T]:
    """Run a function. Return how long it took along with the result."""
    params = inspect.signature(func).parameters
    kwargs = {k: v for k, v in kwargs.items() if k in params}
    start = time.perf_counter_ns()
    got = func(*args, **kwargs)
    end = time.perf_counter_ns()
    return format_ns(end - start), got


def neighbors(point: complex, directions: collections.abc.Sequence[complex] = STRAIGHT_NEIGHBORS) -> collections.abc.Iterable[complex]:
    """Return the 4/8 neighbors of a point."""
    return (point + offset for offset in directions)


def neighbors_t(x: int, y: int, directions: collections.abc.Iterable[tuple[int, int]] = STRAIGHT_NEIGHBORS_T) -> collections.abc.Iterable[tuple[int, int]]:
    """Return the 4 neighbors of a point."""
    for dx, dy in directions:
        yield x + dx, y + dy

def t_neighbors4(point: collections.abc.Sequence[int]) -> collections.abc.Iterable[tuple[int, int]]:
    """Return the 4 neighbors of a point."""
    x, y = point
    yield x + 1, y
    yield x - 1, y
    yield x, y + 1
    yield x, y - 1


def t_neighbors8(point: collections.abc.Sequence[int]) -> collections.abc.Iterable[tuple[int, int]]:
    """Return the 8 neighbors of a point."""
    x, y = point
    yield x + 1, y
    yield x - 1, y
    yield x, y + 1
    yield x, y - 1
    yield x + 1, y + 1
    yield x + 1, y - 1
    yield x - 1, y + 1
    yield x - 1, y - 1


@dataclasses.dataclass
class MapC:
    max_x: int
    max_y: int
    chars: dict[complex, str | int]
    coords: dict[str | int, set[complex]]
    all_coords: set[complex]
    blank_char: str
    non_blank_chars: set[str]

    def __post_init__(self) -> None:
        self.width = self.max_x + 1
        self.height = self.max_y + 1
        self.t_coords = {
            char: {(int(p.real), int(p.imag)) for p in points}
            for char, points in self.coords.items()
        }

    def __sub__(self, key: str) -> set[complex]:
        return self.all_coords - self.coords[key]

    def __contains__(self, item) -> bool:
        if not isinstance(item, complex):
            raise TypeError(f"contains not defined for {type(item)}")
        return item in self.all_coords

    def __getitem__(self, key: str | complex) -> str | int | set[complex] | list[set[complex]]:
        if isinstance(key, complex):
            return self.chars[key]
        if isinstance(key, int):
            return self.coords[key]
        if isinstance(key, str) and len(key) == 1:
            return self.coords[key]
        if isinstance(key, collections.abc.Sequence):
            return [self.coords[k] for k in key]
        raise ValueError(f"Could not index on {key}")

    @property
    def size(self) -> int:
        if self.max_x != self.max_y:
            raise ValueError(f"The input is {self.width, self.height} and not square!")
        return self.width

    def update(self, coord: complex, val: int | str) -> None:
        prior = self.chars[coord]
        self.chars[coord] = val
        self.coords[prior].remove(coord)
        self.coords.setdefault(val, set()).add(coord)

    def get_coords(self, chars: collections.abc.Iterable[str]) -> list[set[complex]]:
        return [self.coords[char] for char in chars]

    @property
    def corners(self) -> tuple[complex, complex, complex, complex]:
        return (
            0,
            complex(0, self.max_y),
            complex(self.max_x, 0),
            complex(self.max_x, self.max_y)
        )

    def neighbors(self, point: complex, directions: collections.abc.Sequence[complex] = STRAIGHT_NEIGHBORS) -> dict[complex, int | str]:
        """Return neighboring points and values which are in the map."""
        return {n: self.chars[n] for n in neighbors(point, directions) if n in self.all_coords}


@dataclasses.dataclass
class Map:
    chars: dict[tuple[int, int], str | int]
    coords: dict[str | int, set[tuple[int, int]]]
    all_coords: set[tuple[int, int]]
    blank_char: str
    non_blank_chars: set[str]

    def __post_init__(self) -> None:
        self.min_x = min(c[0] for c in self.chars)
        self.min_y = min(c[1] for c in self.chars)
        self.max_x = max(c[0] for c in self.chars)
        self.max_y = max(c[1] for c in self.chars)
        self.width = self.max_x + 1
        self.height = self.max_y + 1

    def __sub__(self, key: str) -> set[tuple[int, int]]:
        return self.all_coords - self.coords[key]

    def __str__(self) -> str:
        lines = []
        for y in range(self.height):
            lines.append("".join(self.chars[x, y] for x in range(self.width)))
        return "\n".join(lines)

    @property
    def size(self) -> int:
        if self.max_x != self.max_y:
            raise ValueError(f"The input is {self.width, self.height} and not square!")
        return self.width

    def update(self, coord: tuple[int, int], val: int | str) -> None:
        prior = self.chars[coord]
        self.chars[coord] = val
        self.coords[prior].remove(coord)
        self.coords.setdefault(val, set()).add(coord)

    def get_coords(self, chars: collections.abc.Iterable[str]) -> list[set[tuple[int, int]]]:
        return [self.coords[char] for char in chars]

    @property
    def corners(self) -> tuple[tuple[int, int], tuple[int, int], tuple[int, int], tuple[int, int]]:
        return (
            (self.min_x, self.min_y),
            (self.min_x, self.max_y),
            (self.max_x, self.min_y),
            (self.max_x, self.max_y)
        )

    @property
    def edges(self) -> tuple[int, int, int, int]:
        return (self.min_x, self.min_y, self.max_x, self.max_y)

    def neighbors(self, point: tuple[int, int], directions: collections.abc.Sequence[tuple[int, int]] = STRAIGHT_NEIGHBORS_T) -> dict[tuple[int, int], str | int]:
        """Return neighboring points and values which are in the map."""
        return {n: self.chars[n] for n in neighbors_t(*point, directions) if n in self.all_coords}


def render_char_map(chars: dict[complex, str], height: int, width: int) -> str:
    """Render the map as a string."""
    lines = []
    for y in range(height):
        line = []
        for x in range(width):
            line.append(chars.get(complex(x, y), " "))
        lines.append("".join(line))
    return "\n".join(lines)


def binary_search(low: int, high: int, predicate: collections.abc.Callable[[int], bool]) -> int:
    """Perform a binary search and return when the function matches.

    The predicate should return -1 for "lower", 0 for "match" and +1 for higher.
    """
    while low < high:
        cur = (high + low) // 2
        if predicate(cur):
            high = cur
        else:
            low = cur + 1
    return high


def dsu_make_set(d: DisjointSet, item: T) -> None:
    """Disjoint Set MakeSet.

    https://en.wikipedia.org/wiki/Disjoint-set_data_structure
    """
    if item in d:
        return
    # Parent and size. Self-reference means it is the root.
    d[item] = (item, 1)


def dsu_find(d: DisjointSet, item: T) -> T:
    """Disjoint Set Find.

    https://en.wikipedia.org/wiki/Disjoint-set_data_structure
    """
    if d[item][0] == item:
        return item
    parent = dsu_find(d, d[item][0])
    d[item] == (parent, -1)
    return parent


def dsu_union(d: DisjointSet, x: T, y: T) -> T:
    """Disjoint Set Union. Return the root.

    https://en.wikipedia.org/wiki/Disjoint-set_data_structure
    """
    x = dsu_find(d, x)
    y = dsu_find(d, y)
    if x == y:
        return x
    if d[x][1] < d[y][1]:
        x, y = y, x
    d[x] = (x, d[x][1] + d[y][1])
    d[y] = (x, -1)
    return x


def dsu_add_pair(d: DisjointSet, x: T, y: T) -> T:
    """Disjoint Set MakeSet + MakeSet + Union helper."""
    dsu_make_set(d, x)
    dsu_make_set(d, y)
    return dsu_union(d, x, y)


def add_to_disjoint_sets(sets: list[set[T]], new: set[T]) -> set[T]:
    """Add in-place a new set to a list of disjoint sets. Return the newly added combined set."""
    for a in list(sets):
        if a & new:
            sets.remove(a)
            a |= new
            return add_to_disjoint_sets(sets, a)
    sets.append(new)
    return new


def build_dsu(sets: collections.abc.Iterable[set[T]]) -> list[set[T]]:
    """Build distinct union sets from multiple sets."""
    dsu = []
    for i in sets:
        add_to_disjoint_sets(dsu, i)
    return dsu


def merge_disjoint_sets(sets: list[set[T]]) -> list[set[T]]:
    """Merge disjoint sets."""
    finalized = list[set[T]]()
    for i in sets:
        add_to_disjoint_sets(finalized, i)
    return finalized


def a_star[T](
    start: T,
    goal: collections.abc.Callable[[T], bool],
    h: collections.abc.Callable[[T], int],
    transform: collections.abc.Callable[[T], collections.abc.Iterable[T]],
):
    """A* search."""
    g = 0
    cur_f = h(start) + g
    todo = collections.defaultdict(list)
    todo[cur_f].append(start)
    best_found = {start: g}

    while todo:
        while not todo[cur_f]:
            del todo[cur_f]
            cur_f += 1
        state = todo[cur_f].pop()
        steps = best_found[state]
        if goal(state):
            return steps

        steps += 1
        for next_state in transform(state):
            if steps < best_found.get(next_state, math.inf):
                best_found[next_state] = steps
                rank = h(next_state) + steps
                todo[rank].append(next_state)

def show_pointers(sequence: str, start: int, end: int, msg: str | None = None) -> None:
    """Visually display pointers on a string sequence."""
    print(sequence)
    out = " " * start + "^" + " " * (end - start - 1) + "^"
    if msg:
        out += " " * (len(sequence) - end + 1) + msg
    print(out, "\n")


def run_solution(data, parts = None) -> None:
    parts = parts or [1, 2, 3]
    day = int(data["__file__"].split("/", maxsplit=-1)[-1].split(".")[0].split("_")[-1].strip("d"))
    solver = data["solve"]
    test_data = data.get("TESTS", [])
    parser = data["PARSER"].parse if "PARSER" in data else str
    params = inspect.signature(solver).parameters

    kwargs = {}
    if "testing" in params:
        kwargs = {"testing": True}
    for _part, _data, expected in test_data:
        got = solver(_part, parser(_data), **kwargs)
        assert solver(_part, parser(_data), **kwargs) == expected, f"p{_part}, {got=}, {expected=}"
    print("Tests pass.")
    if "testing" in params:
        kwargs = {"testing": False}
    for _part in parts:
        # with open(f"../inputs/2026.{day:02}.txt", encoding="utf-8") as f:
        with open(f"2026/inputs/{day:02}.{_part}.txt", encoding="utf-8") as f:
            _input = parser(f.read())  # type: str
            start = time.perf_counter_ns()
            got = solver(_part, _input, **kwargs)
            end = time.perf_counter_ns()
            print(f"{day:02}.{_part} {got:15} {format_ns(end - start):8}")

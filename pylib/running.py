#!/bin/python

import collections.abc
import dataclasses
import datetime
import importlib
import logging
import os
import pathlib
import requests
import resource
import shutil
import sys
import time
import types
import typing

import inotify_simple  # type: ignore
from lib import helpers
from lib import parsers


T = typing.TypeVar("T")


@dataclasses.dataclass
class Runner:
    year: int
    day: int
    data: str | None
    parts: collections.abc.Iterable[int]
    verbose: bool

    def __post_init__(self):
        """Initialize."""
        cwd = pathlib.Path(os.getcwd())
        module_path = cwd / self.module_path()
        if cwd.name != self.module_path() and module_path.exists() and str(module_path) not in sys.path:
            sys.path.append(str(module_path))

    def solutions_path(self) -> pathlib.Path:
        """Return the solution file."""
        raise NotImplementedError

    def input_path(self, part: int) -> pathlib.Path:
        """Return the input file."""
        raise NotImplementedError

    def module_name(self, year: int, day: int) -> str:
        """Return the module name."""
        raise NotImplementedError

    def download_input(self, year: int, day: int, part: int) -> str:
        """Download the input."""
        raise NotImplementedError

    def write_solutions(self, year: int, day: int) -> str:
        """Write the solutions to file."""
        raise NotImplementedError

    def submit_solution(self, year: int, day: int, part: int, solutions: int | str) -> tuple[typing.Any, float | None]:
        """Submit the solution."""
        raise NotImplementedError

    def get_solutions(self, day: int) -> list[int] | None:
        solutions_path = self.solutions_path()
        want_raw = [line for line in solutions_path.read_text().splitlines() if line.startswith(f"{day:02}.")]
        if not want_raw:
            want_raw = self.write_solutions(self.year, day)
        if not want_raw:
            return None
        return [line.split(maxsplit=1)[1] for line in want_raw]

    def input_data(self, part: int) -> str | None:
        """Return the input data."""
        if self.data:
            data_path = pathlib.Path(self.data)
        else:
            data_path = self.input_path(part)
            if not data_path.exists():
                data = self.download_input(self.year, self.day, part)
                if data is None:
                    return None
                data_path.write_text(data)
        if not data_path.exists():
            return None
        return data_path.read_text().rstrip("\n")

    def compare(self, want, data: typing.Any, msg_success: str, msg_fail: str, func: typing.Callable, **kwargs) -> bool:
        time_s, got = helpers.timed(func, data=data, **kwargs)
        if str(got) == str(want):
            print(msg_success % time_s)
            return True
        msg = msg_fail % (time_s, got)
        if str(want).isdigit() and str(got).isdigit():
            delta = int(want) - int(got)
            if delta > 0:
                msg += f" Too low by {delta}."
            else:
                msg += f" Too high by {-delta}."
        print(msg)

    def get_tests(self, part: int, module: types.Module) -> list[tuple]:
        return [(p, data, want) for p, data, want in getattr(module, "TESTS", []) if part == p]

    def test_part(self, module, parser: parsers.BaseParser, formatter, part: int) -> bool:
        success = True
        tests = self.get_tests(part, module)
        formatter.set_part(part)
        for test_number, (test_part, test_data, test_want) in enumerate(tests, 1):
            success = success and self.compare(
                test_want, parser(test_data.rstrip("\n")),
                f"TEST  {self.year}.{self.day:02}.{part} %s PASS (test {test_number})",
                f"TEST  {self.year}.{self.day:02}.{part} %s FAIL (test {test_number}). Got %r but wants {test_want!r}.",
                module.solve,
                part=part, testing=True, test_number=test_number,
            )
        return success

    def test(self, module, parser: parsers.BaseParser, formatter) -> bool:
        return all(self.test_part(module, parser, formatter, part) for part in self.parts)

    def solve_part(self, module, parser: parsers.BaseParser, formatter, part: int) -> str | int:
        formatter.set_part(part)
        data = self.input_data(part)
        if data is None:
            print(f"SOLVE No input data found for day {self.day} part {part}")
            return
        time_s, got = helpers.timed(module.solve, part=part, data=parser(data), testing=False, test_number=None)
        print(f"SOLVE {self.day:02}.{part} {time_s} ---> {got}")
        return got

    def solve(self, module, parser: parsers.BaseParser, formatter) -> list[str | int]:
        return [self.solve_part(module, parser, formatter, part) for part in self.parts]

    def submit(self, module, parser: parsers.BaseParser, formatter) -> None:
        part = max(part for part in self.parts if self.get_tests(part, module))
        if not self.test_part(module, parser, formatter, part):
            print(f"Tests for {part=} failed; not submitting.")
            return
        solution = self.solve_part(module, parser, formatter, part)
        result, sleep = self.submit_solution(self.year, self.day, part, solution)
        print(result)
        if sleep:
            print(f"Wait for {sleep}s")
            time.sleep(sleep)

    def check(self, module, parser: parsers.BaseParser, formatter) -> bool:
        want = self.get_solutions(self.day)
        if want is None:
            print(f"No solutions found for {self.day}")
            return
        success = True
        for part in self.parts:
            if part > len(want):
                continue
            formatter.set_part(part)
            data = self.input_data(part)
            if data is None:
                print(f"CHECK No input data found for day {self.day} part {part}")
                continue
            success = success and self.compare(
                want[part - 1], parser(data),
                f"CHECK {self.year}.{self.day:02}.{part} %s PASS",
                f"CHECK {self.year}.{self.day:02}.{part} %s FAIL. Wanted {want[part -1]} but got %s.",
                module.solve,
                part=part, testing=False, test_number=None,
            )
        return success

    def run_day(self, check: bool, solve: bool, test: bool, submit: bool, formatter) -> bool:
        solution_file = pathlib.Path(f"{self.year}/{self.module_name()}.py")
        if not solution_file.exists():
            shutil.copyfile("tmpl.py", solution_file)
        module = importlib.import_module(self.module_name())
        module = importlib.reload(module)
        parser_override = getattr(module, "PARSER", None) or getattr(module, "input_parser", None)
        parser = parsers.get_parser(self.input_data(1), parser_override)
        success = True
        for want, func in [(test, self.test), (solve, self.solve), (check, self.check), (submit, self.submit)]:
            if want:
                got = func(module, parser, formatter)
                if isinstance(got, bool):
                    success = success and got
        return success

    def run(self, check: bool = False, solve: bool = False, test: bool = False, submit: bool = False, live: bool = False) -> bool:
        formatter = helpers.setup_logging(self.day, self.verbose)
        helpers.setup_resources()
        got = self.run_day(check, solve, test, submit, formatter)
        if not live:
            return got
        inotify = inotify_simple.INotify()
        solution_file = os.getcwd() + f"/{self.year}"
        print(solution_file)
        inotify.add_watch(solution_file, inotify_simple.flags.CLOSE_WRITE)
        count = 0
        for events in inotify.read():
            count += 1
            print(datetime.datetime.now().strftime(f"== {count:02} == %H:%M:%S =="))
            self.run_day(check, solve, test, submit, formatter)


class CachedSession:

    def __init__(self, filename: str, cookiename: str):
        cookie = (pathlib.Path(os.getenv("XDG_DATA_HOME")) / "cookies" / filename).read_text().strip()
        self.session = requests.Session()
        self.session.cookies.set(cookiename, cookie)
        self.filename = filename

    def cachefile(self, url: str) -> pathlib.Path():
        return pathlib.Path(os.getenv("XDG_CACHE_HOME")) / "http" / self.filename / url.replace("/", "_")

    def get(self, url: str, *, force: bool = False) -> str:
        cache = self.cachefile(url)
        if not force and cache.exists():
            return cache.read_text()
        resp = self.session.get(url)
        resp.raise_for_status()
        cache.write_text(resp.text)
        return resp.text

    def getjson(self, url: str, *args, **kwargs) -> dict:
        return json.loads(self.get(url, *args, **kwargs))

    def post(self, *args, **kwargs):
        return self.session.post(*args, **kwargs)



# vim:ts=4:sw=4:expandtab

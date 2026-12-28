#!/bin/python

import json
import os
import pathlib
import sys

import click
from lxml import etree
from lib import running


class Runner(running.Runner):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session = running.CachedSession("aoc", "session")

    def solutions_path(self) -> pathlib.Path:
        """Return the solution file."""
        return pathlib.Path(f"solutions/{self.year}.txt")

    def input_path(self, part: int) -> pathlib.Path:
        """Return the input file."""
        return pathlib.Path(f"inputs/{self.year}.{self.day:02}.txt")

    def module_path(self) -> str:
        return str(self.year)

    def module_name(self) -> str:
        """Return the module name."""
        return f"d{self.day:02}"

    def download_input(self, year: int, day: int, part: int) -> str | None:
        """Download the input."""
        url = f"https://adventofcode.com/{year}/day/{day}/input"
        return self.session.get(url)

    def get_tests(self, part: int, module: types.Module) -> list[tuple]:
        got = super().get_tests(part, module)
        if got:
            return got
        year, day = self.year, self.day

        # Try loading tests from tests.json
        test_file = pathlib.Path(f"{self.year}/tests.json")
        tests = {}
        if test_file.exists():
            tests = json.loads(test_file.read_text())
            part_tests = tests.get(str(self.day), {}).get(str(part), None)
            if part_tests:
                return part_tests

        url = f"https://adventofcode.com/{year}/day/{day}"
        plaintext = self.session.get(url)
        examples = [i.strip() for i in etree.HTML(plaintext).xpath('//pre/code/text()')]
        solutions = []
        for p in etree.HTML(plaintext).xpath("//article/p"):
            blocks = p.xpath("code/em | em/code")
            if blocks:
                solutions.append(blocks[-1].text)

        examples_and_solutions = [
            [i, examples[0], solution]
            for i, solution in enumerate(solutions, 1)
            if i == part
        ]

        # Update tests.json
        tests.setdefault(str(self.day), {})[str(part)] = examples_and_solutions
        test_file.write_text(json.dumps(tests, indent=2) + "\n")
        return examples_and_solutions

    def submit_solution(self, year: int, day: int, part: int, solutions: list[int | str]) -> str:
        session = self.session
        resp = session.get(f'https://adventofcode.com/{self.year}/day/{self.day}', force=True)
        et = etree.HTML(resp)

        levels = et.xpath('//form/input[@name="level"]/@value')
        if not levels:
            print('No submission box found; is this already completed?')
            return None

        level = levels[0]
        resp = session.post(f'https://adventofcode.com/{self.year}/day/{self.day}/answer', data={'answer': str(solutions), 'level': str(level)})
        resp.raise_for_status()
        et = etree.HTML(resp.content)
        output = ''.join(et.xpath('//main/article//text()'))
        return f"Submitted solution {solutions} for level {level}.\n\nResponse:\n" + output, 0


@click.command()
@click.option("--day", "-d", type=int, required=True)
@click.option("--year", "-y", type=int, default=2025)
@click.option("--check", "-c", is_flag=True)
@click.option("--solve", "-s", is_flag=True)
@click.option("--test", "-t", is_flag=True)
@click.option("--submit", "-S", is_flag=True)
@click.option("--part", "-p", "parts", type=int, multiple=True, default=(1, 2))
@click.option("--live", "-l", is_flag=True)
@click.option("--verbose", "-v", count=True)
def main(day: int, year: int, check: bool, solve: bool, test: bool, submit: bool, live: bool, parts: tuple[int], verbose: int) -> None:
    if day > 100:
        year, day = divmod(day, 100)
    if year < 2000:
        year += 2000
    got = Runner(
        year=year, day=day, data=None, parts=parts, verbose=verbose,
    ).run(check, solve, test, submit, live)
    if not got:
        sys.exit(1)


if __name__ == "__main__":
    main()
    # import profile
    # profile.run("main()", sort="time")

# vim:ts=4:sw=4:expandtab

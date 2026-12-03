package main

import (
	"isaacgood.com/aoc/helpers"
	_ "isaacgood.com/aoc/y2017"
	_ "isaacgood.com/aoc/y2019"
	_ "isaacgood.com/aoc/y2020"
	_ "isaacgood.com/aoc/y2024"
	_ "isaacgood.com/aoc/y2025"
	_ "isaacgood.com/aoc/y2026"
	"testing"
)

func BenchmarkAdd(b *testing.B) {
	p := helpers.GetPuzzleFor(2026, 1)
	p.Parse()
	for b.Loop() {
		p.Solve(2)
	}
}

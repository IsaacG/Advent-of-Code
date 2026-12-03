package y2026

import (
	"maps"
	"slices"
	"strconv"

	"isaacgood.com/aoc/helpers"
)

// Day01 solves 2026/01.
type Day01 struct {
	helpers.AutoParse
}

// Solve returns the solution for one part.
func (p *Day01) Solve(part int) string {
	frequency := make(map[int]int)
	for _, id := range p.Numbers {
		frequency[id]++
	}
	occurances := slices.Sorted(maps.Values(frequency))
	if part == 1 {
		slices.Reverse(occurances)
	}
	occurances = occurances[:3]
	product := 1
	for id, freq := range frequency {
		if slices.Contains(occurances, freq) {
			product *= id
		}
	}

	return strconv.Itoa(product)
}

func init() {
	helpers.AocRegister(year, 1, &Day01{})
}

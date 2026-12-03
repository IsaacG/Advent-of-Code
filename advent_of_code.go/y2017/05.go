package y2017

import (
	"isaacgood.com/aoc/helpers"
	"slices"
)

// Day05 solves 2017/05.
type Day05 struct {
	helpers.AutoParse
}

// Solve returns the solution for one part.
func (p *Day05) Solve(part int) string {
	size := len(p.Numbers)
	mem := slices.Clone(p.Numbers)
	step := 0
	for ptr := 0; 0 <= ptr && ptr < size; step++ {
		offset := mem[ptr]
		if part == 2 && offset >= 3 {
			mem[ptr]--
		} else {
			mem[ptr]++
		}
		ptr += offset
	}
	return helpers.Itoa(step)
}

func init() {
	helpers.AocRegister(2017, 5, &Day05{})
}

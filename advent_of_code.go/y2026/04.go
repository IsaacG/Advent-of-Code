package y2026

import (
	"isaacgood.com/aoc/helpers"
	"strconv"
	"strings"
)

// Day04 solves 2026/04.
type Day04 struct {
	helpers.AutoParse
}

func (p *Day04) best(line string) int {
	n := len(line)
Outer:
	for step := 1; ; step++ {
		for start := 0; start < step; start++ {
			var seen byte = '?'
			for i := start; i < n; i += step {
				char := line[i]
				if char != '?' {
					if seen == '?' {
						seen = char
					} else if char != seen {
						continue Outer
					}
				}
			}
		}
		return step
	}
}

// Solve returns the solution for one part.
func (p *Day04) Solve(part int) string {
	var total int
	if part == 1 {
		for _, line := range p.Words {
			i := p.best(line)
			total += i
		}
	} else {
		total = p.best(strings.Join(p.Words, ""))
	}
	return strconv.Itoa(total)
}

func init() {
	helpers.AocRegister(year, 4, &Day04{})
}

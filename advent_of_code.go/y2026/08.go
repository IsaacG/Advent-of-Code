package y2026

import (
	"isaacgood.com/aoc/helpers"
	"math"
	"strings"
)

// Day08 solves 2026/08.
type Day08 struct {
	helpers.AutoParse
	seed    string
	seedLen int
	start   int
	length  int
}

func (p *Day08) Parse(data string) {
	p.AutoParse.Parse(data)
	p.seed = p.MWords[0][1]
	p.seedLen = len(p.seed)
	p.start = helpers.Atoi(p.MWords[1][2]) - 1
	p.length = helpers.Atoi(p.MWords[2][2])
}

func (p *Day08) get(offset int) byte {
	if offset < p.seedLen {
		return p.seed[offset]
	}
	c := float64(-2 * (offset + 1 - p.seedLen))
	steps := int(math.Ceil((math.Sqrt(1-4*c) - 1) / 2))
	shift := p.seedLen + steps*(steps+1)/2 - offset - 2
	return p.get(steps + shift)
}

// Solve returns the solution for one part.
func (p *Day08) Solve(part int) string {
	var sb strings.Builder
	start := p.start
	if part == 2 {
		start += 100000000000000
	}
	for i := start; i < start+p.length; i++ {
		sb.WriteByte(p.get(i))
	}
	return sb.String()
}

func init() {
	helpers.AocRegister(year, 8, &Day08{})
}

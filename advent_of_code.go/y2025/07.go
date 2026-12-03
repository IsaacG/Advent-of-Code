package y2025

import (
	"isaacgood.com/aoc/helpers"
	"strconv"
)

// Day07 solves 2025/07.
type Day07 struct {
	helpers.AutoParse
	dpCache       map[[2]int]uint64
	splittersUsed map[[2]int]bool
	splitters     map[[2]int]bool
}

func (p *Day07) timelines(pos [2]int) uint64 {
	if t, ok := p.dpCache[pos]; ok {
		return t
	}
	if pos[1] == p.Height {
		return 1
	}
	var t uint64
	pos[1]++
	if _, ok := p.splitters[pos]; ok {
		t = p.timelines([2]int{pos[0] - 1, pos[1]}) + p.timelines([2]int{pos[0] + 1, pos[1]})
		p.splittersUsed[pos] = true
	} else {
		t = p.timelines(pos)
	}

	p.dpCache[pos] = t
	return t
}

// Solve returns the solution for one part.
func (p *Day07) Solve(part int) string {
	coords := p.Coords
	var start [2]int
	for i := range coords['S'] {
		start = i
		break
	}

	p.dpCache = make(map[[2]int]uint64)
	p.splitters = coords['^']
	p.splittersUsed = make(map[[2]int]bool)

	p2 := strconv.FormatUint(p.timelines(start), 10)
	return []string{
		helpers.Itoa(len(p.splittersUsed)),
		p2,
	}[part-1]
}

func init() {
	helpers.AocRegister(year, 7, &Day07{})
}

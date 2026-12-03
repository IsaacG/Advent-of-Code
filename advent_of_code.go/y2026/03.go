package y2026

import (
	"isaacgood.com/aoc/helpers"
	"cmp"
	"maps"
	"slices"
)

// Day03 solves 2026/03.
type Day03 struct {
	helpers.AutoParse
}

// Solve returns the solution for one part.
func (p *Day03) Solve(part int) string {
	trees := p.Coords['#']
	var total int

	s := slices.SortedFunc(maps.Keys(trees), func(a, b [2]int) int {
		return cmp.Or(cmp.Compare(a[0], b[0]), cmp.Compare(a[1], b[1]))
	})
	// Only consider pairs a, b where b is down and right of a,
	// ie where vector a->b is into the bottom right quadrant,
	// ie where a-b is the "top" of the square.
	//
	// This could easily be an `if ... { continue } inside the loop below,
	// but I wanted to explore iterators.
	predicate := func(i [][2]int) bool {
		a, b := i[0], i[1]
		return a[0] < b[0] && a[1] <= b[1]
	}

	for i := range helpers.Filter(helpers.Combinations(s, 2), predicate) {
		ax, ay := i[0][0], i[0][1]
		bx, by := i[1][0], i[1][1]
		var c, d [2]int
		if part == 1 {
			if bx - ax != by - ay {
				continue
			}
			c = [2]int{bx, ay}
			d = [2]int{ax, by}
		} else {
			deltaX := bx - ax
			deltaY := by - ay
			cx := ax - deltaY
			cy := ay + deltaX
			c = [2]int{cx, cy}
			d = [2]int{cx + deltaX, cy + deltaY}
		}
		if trees[c] && trees[d] {
			total++
		}
	}
	return helpers.Itoa(total)
}

func init() {
	helpers.AocRegister(year, 3, &Day03{})
}

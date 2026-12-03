package y2026

import "isaacgood.com/aoc/helpers"

// Day03 solves 2026/03.
type Day03 struct {
	helpers.AutoParse
}

// Solve returns the solution for one part.
func (p *Day03) Solve(part int) string {
	trees := p.Coords['#']
	var total int
	for a := range trees {
		ax, ay := a[0], a[1]
		var c, d [2]int
		for b := range trees {
			bx, by := b[0], b[1]
			if ax >= bx || ay > by {
				continue
			}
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
	}
	return helpers.Itoa(total)
}

func init() {
	helpers.AocRegister(year, 3, &Day03{})
}

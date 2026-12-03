package y2026

import (
	"cmp"
	"maps"
	"slices"
	"strconv"
	"strings"

	"isaacgood.com/aoc/helpers"
)

// Day02 solves 2026/02.
type Day02 struct {
	helpers.AutoParse
}

// Solve returns the solution for one part.
func (p *Day02) Solve(part int) string {
	const colors = "roygbv"
	const colorsTwice = colors + colors

	// Compute distance between colors.
	distance := make(map[rune]map[rune]int)
	for i, from := range colors {
		distance[from] = make(map[rune]int)
		for _, to := range colors {
			distance[from][to] = strings.IndexRune(colorsTwice[i+1:], to) + 1
		}
	}

	var total int
	position := 'r'

	if part == 1 {
		for _, nextPosition := range p.Raw {
			total += distance[position][nextPosition]
			position = nextPosition
		}
	} else {
		// Sort the next color, farthest to closest, for each color.
		farthest := make(map[rune][]rune)
		for _, i := range colors {
			farthest[i] = slices.SortedFunc(
				maps.Keys(distance),
				func(a, b rune) int { return cmp.Compare(distance[i][b], distance[i][a]) },
			)
		}

		// Count occurances of every color that we can select from.
		counts := make(map[rune]int)
		for _, r := range p.Raw {
			counts[r]++
		}

		var nextPosition rune
		for range len(p.Raw) {
			// Always pick the farthest option.
			for _, nextPosition = range farthest[position] {
				if counts[nextPosition] > 0 {
					break
				}
			}
			counts[nextPosition]--
			total += distance[position][nextPosition]
			position = nextPosition
		}
	}

	return strconv.Itoa(total)
}

func init() {
	helpers.AocRegister(year, 2, &Day02{})
}

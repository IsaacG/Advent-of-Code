package y2026

import (
	"fmt"
	"isaacgood.com/aoc/helpers"
	"maps"
	"slices"
	"strconv"
	"strings"
)

// Day06 solves 2026/06.
type Day06 struct {
	helpers.AutoParse
	grid          map[int]map[int]int
	width, height int
}

func (p *Day06) Parse(data string) {
	data = strings.ReplaceAll(strings.ReplaceAll(data, "-", " "), ",", " ")
	p.AutoParse.Parse(data)
}

func (p *Day06) expandAdjacencies() map[int]map[int]bool {
	// Build the full adjacency matrix.
	adjacencies := make(map[int]map[int]bool)
	for _, group := range p.MNumbers {
		a := group[0]
		if _, ok := adjacencies[a]; !ok {
			adjacencies[a] = make(map[int]bool)
		}
		for _, b := range group[1:] {
			if _, ok := adjacencies[b]; !ok {
				adjacencies[b] = make(map[int]bool)
			}
			adjacencies[a][b] = true
			adjacencies[b][a] = true
		}
	}
	return adjacencies
}

func (p *Day06) buildGrid() {
	if p.grid != nil {
		return
	}

	adjacencies := p.expandAdjacencies()

	// Find the corners and edges.
	corners := make(map[int]bool)
	edges := make(map[int]bool)
	for a, b := range adjacencies {
		l := len(b)
		if l == 2 {
			corners[a] = true
		}
		if l < 4 {
			edges[a] = true
		}
	}

	// Construct the top row of a grid -- y=0, walk from one corner to another.
	cur := slices.Collect(maps.Keys(corners))[0]
	seen := make(map[int]bool)
	x, y := 0, 0
	grid := make(map[int]map[int]int)
	grid[x] = make(map[int]int)
	grid[x][y] = cur
	seen[cur] = true
	var next int
	for {
		for next = range adjacencies[cur] {
			if edges[next] && !seen[next] {
				break
			}
		}
		cur = next
		x++
		grid[x] = make(map[int]int)
		grid[x][y] = cur
		seen[cur] = true
		if corners[cur] {
			break
		}
	}

	// Fill in the rest of the grid.
	width := len(grid)
	height := len(adjacencies) / width

	for y = 1; y < height; y++ {
		for x = 0; x < width; x++ {
			for next = range adjacencies[grid[x][y-1]] {
				if !seen[next] {
					break
				}
			}
			grid[x][y] = next
			seen[next] = true
		}
	}
	p.grid = grid
	p.width = width
	p.height = height
}

func (p *Day06) oriented(positions, given map[int][2]int) bool {
	a := 1
	for _, b := range []int{2, 3} {
		wantDX := given[b][0] - given[a][0]
		wantDY := given[b][1] - given[a][1]
		gotDX := positions[b][0] - positions[a][0]
		gotDY := positions[b][1] - positions[a][1]
		if wantDX != gotDX || wantDY != gotDY {
			return false
		}
	}
	return true
}

func (p *Day06) flip(positions map[int][2]int) {
	for i, pos := range positions {
		x, y := pos[0], pos[1]
		positions[i] = [2]int{-x, y}
	}
}

func (p *Day06) rotate(positions map[int][2]int) {
	for i, pos := range positions {
		x, y := pos[0], pos[1]
		positions[i] = [2]int{-y, x}
	}
}

// Solve returns the solution for one part.
func (p *Day06) Solve(part int) string {
	p.buildGrid()
	grid := p.grid

	if false {
		for y := 0; y < p.height; y++ {
			for x := 0; x < p.width; x++ {
				fmt.Printf("%5d", grid[x][y])
			}
			fmt.Printf("\n")
		}
	}

	if part == 1 {
		return strconv.Itoa(p.grid[p.width/2][p.height/2])
	}

	positions := make(map[int][2]int)
	for y := 0; y < p.height; y++ {
		for x := 0; x < p.width; x++ {
			positions[grid[x][y]] = [2]int{x, y}
		}
	}

	given := map[int][2]int{1: {47, 30}, 2: {29, 59}, 3: {56, 35}}
	for !p.oriented(positions, given) {
		for i := 0; !p.oriented(positions, given) && i < 4; i++ {
			p.rotate(positions)
		}
		if !p.oriented(positions, given) {
			p.flip(positions)
		}
	}

	target := 2026
	shiftX, shiftY := given[1][0]-positions[1][0], given[1][1]-positions[1][1]
	return fmt.Sprintf("%d,%d", positions[target][0]+shiftX, positions[target][1]+shiftY)
}

func init() {
	helpers.AocRegister(year, 6, &Day06{})
}

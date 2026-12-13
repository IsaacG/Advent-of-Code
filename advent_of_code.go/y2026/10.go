package y2026

import (
	"cmp"
	"isaacgood.com/aoc/helpers"
	"maps"
	"math"
	"slices"
	"strconv"
	"strings"
)

// Four cardinal directions.
var directions = [][2]int{{0, 1}, {0, -1}, {1, 0}, {-1, 0}}

// Day10 solves 2026/10.
type Day10 struct {
	maps []helpers.ParseCoords
}

// Split the input into blocks and parse each block as a map.
func (p *Day10) Parse(data string) {
	if p.maps != nil {
		return
	}
	for block := range strings.SplitSeq(data, "\n\n") {
		pc := helpers.ParseCoords{}
		pc.Parse(block)
		p.maps = append(p.maps, pc)
	}
}

// BFS, compare the distance from the shelter to every location.
// Used for the f() function of A*.
func (p *Day10) bfs(c helpers.ParseCoords) map[[2]int]int {
	distances := make(map[[2]int]int, c.Height*c.Width)
	for y := range c.Height {
		for x := range c.Width {
			distances[[2]int{x, y}] = math.MaxInt
		}
	}
	type Item struct {
		steps int
		coord [2]int
	}
	var todo []Item
	for coord := range c.Coords['S'] {
		todo = append(todo, Item{steps: 0, coord: coord})
		distances[coord] = 0
	}
	for len(todo) > 0 {
		item := todo[0]
		todo = todo[1:]
		for _, d := range directions {
			n := [2]int{item.coord[0] + d[0], item.coord[1] + d[1]}
			steps := item.steps + 1
			if c.CharAt[n] == '#' || steps >= distances[n] {
				continue
			}
			distances[n] = steps
			todo = append(todo, Item{steps: steps, coord: n})
		}
	}

	return distances
}

// Solve returns the solution for one part.
func (p *Day10) Solve(part int) string {
	product := 1
	for _, block := range p.maps {
		bfs := p.bfs(block)

		var sum int
		if part == 1 {
			for coord := range block.Coords['@'] {
				sum += bfs[coord]
			}
			product *= sum
			continue
		}

		sortFunc := func(a, b [2]int) int { return cmp.Compare(a[0], b[0]) }
		start := slices.SortedFunc(maps.Keys(block.Coords['@']), sortFunc)
		shelters := slices.SortedFunc(maps.Keys(block.Coords['S']), sortFunc)

		goal := func(robots [][2]int) bool { return slices.Equal(robots, shelters) }
		h := func(robots [][2]int) int {
			var score int
			for _, robot := range robots {
				score = max(score, bfs[robot])
			}
			return score
		}
		hash := func(robots [][2]int) uint64 {
			var hash uint64
			for _, robot := range robots {
				hash = hash*10000 + uint64(robot[0])*100 + uint64(robot[1])
			}
			return hash
		}

		// f_score map combined with open set.
		todo := make(map[int][][][2]int)
		minScore := 0 + h(start)
		todo[minScore] = append(todo[minScore], start)

		// Best found steps to reach this state.
		g_score := map[uint64]int{hash(start): 0}

		for {
			for len(todo[minScore]) == 0 { minScore++ }
			// Pop state
			robots := todo[minScore][0]
			todo[minScore] = todo[minScore][1:]
			steps := g_score[hash(robots)]
			if goal(robots) {
				product *= steps
				break
			}

			steps++
			for _, d := range directions {
				// Neighboring states
				var nextRobots [][2]int
				for _, r := range robots {
					n := [2]int{r[0] + d[0], r[1] + d[1]}
					if block.CharAt[n] == '#' {
						n = r
					}
					nextRobots = append(nextRobots, n)
				}
				fp := hash(nextRobots)
				if prior, ok := g_score[fp]; !ok || steps < prior {
					g_score[fp] = steps
					f := steps + h(nextRobots)
					todo[f] = append(todo[f], nextRobots)
				}
			}
		}
	}
	return strconv.Itoa(product)
}

func init() {
	helpers.AocRegister(year, 10, &Day10{})
}

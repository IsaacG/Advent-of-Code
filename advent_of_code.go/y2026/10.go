package y2026

import (
	"cmp"
	"container/heap"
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
	seen map[int]bool
}

// v---------------- Priority Queue ----------------v

type d10QItem struct {
	steps    int
	robots   [][2]int
	priority int // The priority of the item in the queue.
	// The index is needed by update and is maintained by the heap.Interface methods.
	index int // The index of the item in the heap.
}

// heapq
type d10Queue []*d10QItem

func (q d10Queue) Len() int { return len(q) }
func (q d10Queue) Less(i, j int) bool {
	return cmp.Or(cmp.Compare(q[i].priority, q[j].priority), cmp.Compare(q[i].steps, q[j].steps)) < 0
}

func (q d10Queue) Swap(i, j int) {
	q[i], q[j] = q[j], q[i]
	q[i].index = i
	q[j].index = j
}

func (q *d10Queue) Push(x any) {
	n := len(*q)
	item := x.(*d10QItem)
	item.index = n
	*q = append(*q, item)
}

func (q *d10Queue) Pop() any {
	old := *q
	n := len(old)
	item := old[n-1]
	*q = old[0 : n-1]
	return item
}

// ^---------------- Priority Queue ----------------^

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

// Hash robots and track if we've seen it.
func (p *Day10) isNew(robots [][2]int) bool {
	var hash int
	for _, robot := range robots {
		hash = hash*10000 + robot[0]*100 + robot[1]
	}
	seen := p.seen[hash]
	p.seen[hash] = true
	return !seen
}

// Push to the queue; implements f() via BFS distances.
func (p *Day10) queue(q *d10Queue, bfs map[[2]int]int, robots [][2]int, steps int) {
	var rank int
	for _, robot := range robots {
		rank = max(rank, bfs[robot])
	}

	heap.Push(q, &d10QItem{
		steps:    steps,
		robots:   robots,
		priority: steps + rank,
	})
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

		p.seen = make(map[int]bool)
		robots := slices.Collect(maps.Keys(block.Coords['@']))
		shelters := slices.Collect(maps.Keys(block.Coords['S']))
		slices.SortFunc(robots, func(a, b [2]int) int { return cmp.Compare(a[0], b[0]) })
		slices.SortFunc(shelters, func(a, b [2]int) int { return cmp.Compare(a[0], b[0]) })

		q := &d10Queue{}
		heap.Init(q)
		p.isNew(robots)
		p.queue(q, bfs, robots, 0)
		for q.Len() != 0 {
			i := heap.Pop(q).(*d10QItem)
			if slices.Equal(i.robots, shelters) {
				product *= i.steps
				break
			}
			steps := i.steps + 1
			for _, d := range directions {
				var robots [][2]int
				for _, r := range i.robots {
					n := [2]int{r[0] + d[0], r[1] + d[1]}
					if block.CharAt[n] == '#' {
						n = r
					}
					robots = append(robots, n)
				}
				if p.isNew(robots) {
					p.queue(q, bfs, robots, steps)
				}
			}
		}
	}
	return strconv.Itoa(product)
}

func init() {
	helpers.AocRegister(year, 10, &Day10{})
}

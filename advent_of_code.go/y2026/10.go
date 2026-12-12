package y2026

import (
	"cmp"
	"container/heap"
	"fmt"
	"isaacgood.com/aoc/helpers"
	"maps"
	"math"
	"slices"
	"strconv"
	"strings"
)

var directions = [][2]int{{0, 1}, {0, -1}, {1, 0}, {-1, 0}}

// Day10 solves 2026/10.
type Day10 struct {
	maps []helpers.ParseCoords
}

type d10QItem struct {
	steps    int
	robots   [][2]int
	priority int // The priority of the item in the queue.
	// The index is needed by update and is maintained by the heap.Interface methods.
	index int // The index of the item in the heap.
}

func (d d10QItem) String() string {
	return fmt.Sprintf("%2d s:%2d => %v", d.priority, d.steps, d.robots)
}

type d10Queue []*d10QItem

func (q d10Queue) Len() int { return len(q) }
func (q d10Queue) Less(i, j int) bool {
	if q[i].priority == q[j].priority {
		return q[i].steps < q[j].steps
	}
	return q[i].priority < q[j].priority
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
	old[n-1] = nil  // don't stop the GC from reclaiming the item eventually
	item.index = -1 // for safety
	*q = old[0 : n-1]
	return item
}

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

	out := 1
	for _, block := range p.maps {
		var sum int
		bfs := p.bfs(block)
		if part == 1 {
			for coord := range block.Coords['@'] {
				sum += bfs[coord]
			}
			out *= sum
			continue
		}

		robots := slices.Collect(maps.Keys(block.Coords['@']))
		shelters := slices.Collect(maps.Keys(block.Coords['S']))
		slices.SortFunc(robots, func(a, b [2]int) int { return cmp.Compare(a[0], b[0]) })
		slices.SortFunc(shelters, func(a, b [2]int) int { return cmp.Compare(a[0], b[0]) })

		fp := func(i [][2]int) int {
			var o int
			for _, j := range i {
				o = o*10000 + j[0]*100 + j[1]
			}
			return o
		}
		f := func(i [][2]int) int {
			var o int
			for _, j := range i {
				o = max(o, bfs[j])
			}
			return o
		}
		seen := map[int]bool{fp(robots): true}

		q := &d10Queue{}
		heap.Init(q)
		heap.Push(q, &d10QItem{
			steps:    0,
			robots:   robots,
			priority: 0,
		})
		for q.Len() != 0 {
			i := heap.Pop(q).(*d10QItem)
			if slices.Equal(i.robots, shelters) {
				out *= i.steps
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
				fp_ := fp(robots)
				if seen[fp_] {
					continue
				}
				seen[fp_] = true
				heap.Push(q, &d10QItem{
					steps:    steps,
					robots:   robots,
					priority: steps + f(robots),
				})
			}
		}
	}
	return strconv.Itoa(out)
}

func init() {
	helpers.AocRegister(year, 10, &Day10{})
}

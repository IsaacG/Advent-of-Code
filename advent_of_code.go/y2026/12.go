package y2026

import (
	"container/heap"
	"strconv"
	"strings"
	"isaacgood.com/aoc/helpers"
)

var (
	Down       = [2]int{0, 1}
	Up         = [2]int{0, -1}
	Right      = [2]int{1, 0}
	Left       = [2]int{-1, 0}
	Directions = [][2]int{Down, Up, Right, Left}
)

type Direction [2]int
type Position [2]int
type Distances map[Direction]map[Direction]int

// v **Priority Queue ** v //

type Item struct {
	steps     int
	position  Position
	direction Direction

	index     int
}

type PriorityQueue []*Item

func (pq PriorityQueue) Len() int { return len(pq) }

func (pq PriorityQueue) Less(i, j int) bool {
	return pq[i].steps < pq[j].steps
}

func (pq PriorityQueue) Swap(i, j int) {
	pq[i], pq[j] = pq[j], pq[i]
	pq[i].index = i
	pq[j].index = j
}

func (pq *PriorityQueue) Push(x interface{}) {
	n := len(*pq)
	item := x.(*Item)
	item.index = n
	*pq = append(*pq, item)
}

func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	item.index = -1
	*pq = old[0 : n-1]
	return item
}

// ^ **Priority Queue ** ^ //

// Day12 solves 2026/12.
type Day12 struct {
	templates map[rune]map[[2]int]rune
	mundanes  map[rune]map[[2]int]rune
	size      int
	cache     [10]map[rune]Distances
	doors     map[Direction]Position
}

func (p *Day12) parseMap(data string) (map[[2]int]rune, int) {
	charAt := make(map[[2]int]rune)
	var size int
	for y, line := range strings.Split(data, "\n") {
		for x, char := range line {
			charAt[[2]int{x, y}] = char
		}
		size++
	}
	return charAt, size
}

func (p *Day12) Parse(data string) {
	p.templates = make(map[rune]map[[2]int]rune)
	p.mundanes = make(map[rune]map[[2]int]rune)
	for section := range strings.SplitSeq(data, "\n\n\n") {
		block := strings.Split(section, "\n\n")
		room := rune(strings.Split(block[0], "\"")[1][0])
		p.templates[room], p.size = p.parseMap(block[1])
		p.mundanes[room], _ = p.parseMap(block[2])
	}

	far := p.size - 1
	center := far / 2
	p.doors = map[Direction]Position{
		Right: [2]int{0, center},
		Left:  [2]int{far, center},
		Down:  [2]int{center, 0},
		Up:    [2]int{center, far},
	}

	for i := range 10 {
		p.cache[i] = make(map[rune]Distances)
	}
}

func (p *Day12) mundane(room rune) map[Direction]map[Direction]int {
	out := make(map[Direction]map[Direction]int)
	for startDir, pos := range p.doors {
		solved := map[Position]int{pos: 0}
		todo := [][3]int{{0, pos[0], pos[1]}}
		for len(todo) != 0 {
			steps, x, y := todo[0][0], todo[0][1], todo[0][2]
			todo = todo[1:]
			steps++
			for _, dir := range Directions {
				nextPos := [2]int{x + dir[0], y + dir[1]}
				if _, ok := solved[nextPos]; ok {
					continue
				}
				if p.mundanes[room][nextPos] != '.' {
					continue
				}
				solved[nextPos] = steps
				todo = append(todo, [3]int{steps, nextPos[0], nextPos[1]})
			}
		}
		o := make(map[Direction]int)
		for outDir, outDoor := range p.doors {
			if steps, ok := solved[outDoor]; ok && steps > 0 {
				o[[2]int{-outDir[0], -outDir[1]}] = steps
			}
		}
		if len(o) > 0 {
			out[startDir] = o
		}
	}
	return out
}

func (p *Day12) expanded(room rune, expansions int) map[Direction]map[Direction]int {
	expansions--
	out := make(map[Direction]map[Direction]int)
	for startDir, pos := range p.doors {
		todo := &PriorityQueue{}
		heap.Init(todo)
		heap.Push(todo, &Item{0, pos, startDir, 0})
		for todo.Len() > 0 {
			item := heap.Pop(todo).(*Item)
			pos := item.position

			for nextDir, addedSteps := range p.distances(p.templates[room][pos], expansions)[item.direction] {
				nextPos := [2]int{pos[0] + nextDir[0], pos[1] + nextDir[1]}
				nextSteps := item.steps + addedSteps + 1
				if _, ok := p.templates[room][nextPos]; ok {
					heap.Push(todo, &Item{
						steps: nextSteps,
						position: nextPos,
						direction: nextDir,
					})
				} else {
					if out[startDir] == nil {
						out[startDir] = make(map[Direction]int)
					}
					out[startDir][nextDir] = nextSteps - 1
				}
			}
		}
	}
	return out
}

func (p *Day12) distances(room rune, expansions int) map[Direction]map[Direction]int {
	if d, ok := p.cache[expansions][room]; ok {
		return d
	}
	var d map[Direction]map[Direction]int
	if expansions == 0 {
		d = p.mundane(room)
	} else {
		d = p.expanded(room, expansions)
	}
	p.cache[expansions][room] = d
	return d
}

// Solve returns the solution for one part.
func (p *Day12) Solve(part int) string {
	if part == 2 {
		return ""
	}
	return strconv.Itoa(p.distances('T', 9)[Right][Right])
}

func init() {
	helpers.AocRegister(year, 12, &Day12{})
}

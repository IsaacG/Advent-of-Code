package y2026

import (
	"cmp"
	"maps"
	"slices"
	"strconv"

	"isaacgood.com/aoc/helpers"
)

const (
	Connects = iota
	Noconn
	Unknown
)

var (
	outgoing = map[rune]map[[2]int]bool{
		'|': {{0, 1}: true, {0, -1}: true},
		'-': {{1, 0}: true, {-1, 0}: true},
		'F': {{0, 1}: true, {1, 0}: true},
		'7': {{0, 1}: true, {-1, 0}: true},
		'L': {{0, -1}: true, {1, 0}: true},
		'J': {{0, -1}: true, {-1, 0}: true},
	}
	incoming = map[rune]map[[2]int]bool{
		'|': {{0, -1}: true, {0, 1}: true},
		'-': {{-1, 0}: true, {1, 0}: true},
		'F': {{0, -1}: true, {-1, 0}: true},
		'7': {{0, -1}: true, {1, 0}: true},
		'L': {{0, 1}: true, {-1, 0}: true},
		'J': {{0, 1}: true, {1, 0}: true},
	}
	printTime = map[rune]int{'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
	draw      = map[rune]rune{'-': '─', '|': '│', 'F': '┌', 'L': '└', 'J': '┘', '7': '┐', '.': '.', '#': '#'}
)

type DSU[T comparable] map[T]T

func (d DSU[T]) makeSet(t T) {
	if _, ok := d[t]; !ok {
		d[t] = t
	}
}

func (d DSU[T]) find(t T) T {
	parent := d[t]
	if parent == t {
		return t
	}
	parent = d.find(parent)
	d[t] = parent
	return parent
}

func (d DSU[T]) merge(a, b T) {
	i := d.find(a)
	j := d.find(b)
	d[j] = i
}

// Day09 solves 2026/09.
type Day09 struct {
	helpers.AutoParse
	board map[[2]int]rune
	dsu   DSU[[2]int]
}

func (p *Day09) initDSU() {
	p.dsu = make(DSU[[2]int])
	for coord, r := range p.board {
		if r != '#' {
			p.dsu.makeSet(coord)
		}
	}
	for coord, r := range p.board {
		for _, n := range Neighbors(coord, maps.Keys(outgoing[r])) {
			if _, ok := incoming[p.board[n]]; ok {
				p.dsu.merge(coord, n)
			}
		}
	}
}

func (p *Day09) render() {
	for y := range p.Height {
		l := make([]rune, p.Width)
		for x := range p.Width {
			l[x] = draw[p.board[[2]int{x, y}]]
		}
	}
	println()
}

// sides returns a map with the four directions bucketing by connection type (connects, no connection, unknown).
func (p *Day09) sides(coord [2]int) map[int]map[[2]int]bool {
	out := map[int]map[[2]int]bool{Connects: make(map[[2]int]bool), Noconn: make(map[[2]int]bool), Unknown: make(map[[2]int]bool)}
	for _, dir := range directions {
		n := [2]int{coord[0] + dir[0], coord[1] + dir[1]}
		r := p.board[n]
		var connType int
		if r == '.' {
			connType = Unknown
		} else if _, ok := incoming[r][dir]; ok {
			connType = Connects
		} else {
			connType = Noconn
		}
		out[connType][dir] = true
	}
	return out
}

// viableOption checks if a coord can be added without introducing a loop.
func (p *Day09) viableOption(coord, loop [2]int) bool {
	s := p.sides(coord)
	switch len(s[Connects]) {
	case 0:
		return true
	case 1:
		var m [2]int
		for _, m = range Neighbors(coord, maps.Keys(s[Connects])) {
		}
		return p.dsu.find(m) != loop
	default:
		return false
	}
}

// determineTrace returns the missing value of a trace if it can be determined.
func (p *Day09) determineTrace(coord [2]int, part int) (rune, bool) {
	s := p.sides(coord)
	if len(s[Noconn]) == 2 && len(s[Connects]) != 2 {
		for _, dir := range directions {
			if _, ok := s[Noconn][dir]; !ok {
				s[Connects][dir] = true
			}
		}
	} else if part == 2 && len(s[Connects]) == 1 {
		var loop [2]int
		for _, n := range Neighbors(coord, maps.Keys(s[Connects])) {
			loop = p.dsu.find(n)
		}
		var viable [][2]int
		for dir, n := range Neighbors(coord, maps.Keys(s[Unknown])) {
			if p.viableOption(n, loop) {
				viable = append(viable, dir)
			}
		}
		if len(viable) == 1 {
			s[Connects][viable[0]] = true
		}
	}
	if len(s[Connects]) == 2 {
		for r, dirs := range outgoing {
			if maps.Equal(s[Connects], dirs) {
				return r, true
			}
		}
	}
	return 'x', false
}

// time returns the print time of the board.
func (p *Day09) time() int {
	var s int
	for coord, r := range p.board {
		s += printTime[r] * (1 + 1000*coord[0] + coord[1])
	}
	return s
}

// Solve returns the solution for one part.
func (p *Day09) Solve(part int) string {
	p.board = maps.Clone(p.CharAt)
	unsolved := maps.Clone(p.Coords['.'])
	todo := maps.Clone(unsolved)
	if part == 2 {
		p.initDSU()
	}
	sortFunc := func(a, b [2]int) int { return cmp.Or(cmp.Compare(a[0], b[0]), cmp.Compare(a[1], b[1])) }
	for len(todo) > 0 {
		requeue := make(map[[2]int]bool)
		for _, coord := range slices.SortedFunc(maps.Keys(todo), sortFunc) {
			if r, found := p.determineTrace(coord, part); found {
				p.board[coord] = r
				delete(unsolved, coord)
				for _, dir := range directions {
					n := [2]int{coord[0] + dir[0], coord[1] + dir[1]}
					s := p.board[n]
					if s == '.' {
						requeue[n] = true
					}
				}
				if part == 2 {
					for _, n := range Neighbors(coord, maps.Keys(outgoing[r])) {
						if _, ok := outgoing[p.board[n]]; ok {
							p.dsu.merge(coord, n)
						}
					}
				}
			}
		}
		todo = requeue
		if part == 2 && len(todo) == 0 {
			todo = unsolved
		}
	}
	// p.render()
	return strconv.Itoa(p.time())
}

func init() {
	helpers.AocRegister(year, 9, &Day09{})
}

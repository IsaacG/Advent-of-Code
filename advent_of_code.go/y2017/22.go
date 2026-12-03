package y2017

import (
	"isaacgood.com/aoc/helpers"
	"maps"
	"slices"
	"strings"
)

type virusState int

// Day22 solves 2017/22.
type Day22 struct {
	nodes     map[helpers.Location]virusState
	center    int
	steps     []int
	nextState []map[virusState]virusState
}

const (
	clean    virusState = iota
	weakened virusState = iota
	infected virusState = iota
	flagged  virusState = iota
)

type simulation struct {
	*helpers.Robot
	nodes    map[helpers.Location]virusState
	infected int
}

func (s *simulation) run(steps int, states map[virusState]virusState) {
	rotations := map[virusState]helpers.Rotation{clean: helpers.RotateLeft, weakened: helpers.RotateStraight, infected: helpers.RotateRight, flagged: helpers.RotateReverse}
	for range steps {
		state, ok := s.nodes[s.Location]
		if !ok {
			state = clean
		}
		s.Rotate(rotations[state])
		s.nodes[s.Location] = states[state]
		if s.nodes[s.Location] == infected {
			s.infected++
		}
		s.Advance()
	}
}

// New22 returns a new solver for 2017/22.
func New22() *Day22 {
	return &Day22{
		steps: []int{10000, 10000000},
		nextState: []map[virusState]virusState{
			{clean: infected, infected: clean},
			{clean: weakened, weakened: infected, infected: flagged, flagged: clean},
		},
	}
}

// SetInput handles input for this solver.
func (p *Day22) Parse(data string) {
	lines := strings.Split(data, "\n")
	slices.Reverse(lines)
	p.nodes = make(map[helpers.Location]virusState)
	for y, line := range lines {
		for x, char := range line {
			if char == '#' {
				p.nodes[helpers.Location{X: x, Y: y}] = infected
			}
		}
	}
	p.center = (len(lines) - 1) / 2
}

// Solve returns the solution for one part.
func (p *Day22) Solve(part int) string {
	nodes := make(map[helpers.Location]virusState)
	maps.Copy(nodes, p.nodes)
	s := simulation{
		Robot:    &helpers.Robot{Location: helpers.Location{X: p.center, Y: p.center}, Direction: helpers.Direction{Dx: 0, Dy: 1}},
		nodes:    nodes,
		infected: 0,
	}
	s.run(p.steps[part-1], p.nextState[part-1])
	return helpers.Itoa(s.infected)
}

func init() {
	helpers.AocRegister(2017, 22, New22())
}

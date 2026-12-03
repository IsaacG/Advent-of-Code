package y2024

import (
	"isaacgood.com/aoc/helpers"
	"slices"
)

// Day01 solves 2024/01.
type Day01 struct {
	helpers.AutoParse
	lists [][]int
}

// Function partOne computes the abs diff of the sorted elements.
func (p *Day01) partOne() int {
	slices.Sort(p.lists[0])
	slices.Sort(p.lists[1])
	total := 0
	for idx := range p.lists[0] {
		total += abs(p.lists[0][idx] - p.lists[1][idx])
	}
	return total
}

// Function partTwo returns the sum of the product of elements in the first list and the count in the second list.
func (p *Day01) partTwo() int {
	counter := make(map[int]int)
	for _, num := range p.lists[1] {
		counter[num]++
	}
	total := 0
	for _, num := range p.lists[0] {
		total += num * counter[num]
	}
	return total
}

func (p *Day01) Parse(data string) {
	p.AutoParse.Parse(data)
	p.lists = helpers.Transpose(p.MNumbers)
}

// Solve returns the solution for one part.
func (p *Day01) Solve(part int) string {
	m := []func() int{p.partOne, p.partTwo}[part-1]
	return itoa(m())
}

func init() {
	helpers.AocRegister(year, 1, &Day01{})
}

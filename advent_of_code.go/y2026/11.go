package y2026

import (
	"cmp"
	"isaacgood.com/aoc/helpers"
	"slices"
	"strconv"
)

var (
	conds = map[string]func(int, int) bool{
		">": func(a, b int) bool { return a > b },
		"<": func(a, b int) bool { return a < b },
	}
	ops = map[string]func(int, int) int{
		"+": func(a, b int) int { return a + b },
		"-": func(a, b int) int { return a - b },
	}
	sortFunc = func(a, b [2]int) int {
		return cmp.Or(cmp.Compare(a[0], b[0]), cmp.Compare(a[1], b[1]))
	}
)

type Instruction struct {
	operator string
	operand  int
	condOp   string
	condVal  int
}

// Day11 solves 2026/11.
type Day11 struct {
	helpers.AutoParse
	instructions []Instruction
}

func compressIntervals(intervals [][2]int) [][2]int {
	slices.SortFunc(intervals, sortFunc)

	var flattened [][2]int
	rlo, rhi := intervals[0][0], intervals[0][1]
	for _, r := range intervals[1:] {
		if r[0] <= rhi+1 {
			rhi = max(rhi, r[1])
		} else {
			flattened = append(flattened, [2]int{rlo, rhi})
			rlo, rhi = r[0], r[1]
		}
	}
	return append(flattened, [2]int{rlo, rhi})
}

func (p *Day11) Parse(data string) {
	p.AutoParse.Parse(data)
	var instructions []Instruction
	for _, line := range p.MWords {
		var inst Instruction
		inst.operator = line[3]
		if inst.operator == "+" {
			inst.operand = helpers.Atoi(line[4])
		} else {
			inst.operand = helpers.Atoi(line[2])
		}
		if len(line) == 9 {
			inst.condOp = line[7]
			inst.condVal = helpers.Atoi(line[8])
		}
		instructions = append(instructions, inst)
	}
	p.instructions = instructions
}

func (p *Day11) mutateIntervals(inst Instruction, intervals [][2]int) [][2]int {
	n := len(intervals)
	out := make([][2]int, n)
	val := inst.operand
	if inst.operator == "+" {
		for i, r := range intervals {
			out[i] = [2]int{r[0] - val, r[1] - val}
		}
	} else {
		for i, r := range intervals {
			out[n-1-i] = [2]int{val - r[1], val - r[0]}
		}
	}
	return out
}

func (p *Day11) Part2() int {
	intervals := [][2]int{{2026, 2026}}

	instructions := slices.Clone(p.instructions)
	slices.Reverse(instructions)

	for _, i := range instructions {
		mutated := p.mutateIntervals(i, intervals)
		var combined [][2]int
		if i.condOp == "" {
			intervals = mutated
			continue
		}
		if i.condOp == ">" {
			for _, r := range mutated {
				if r[1] > i.condVal {
					combined = append(combined, [2]int{max(r[0], i.condVal+1), r[1]})
				}
			}
			for _, r := range intervals {
				if r[0] <= i.condVal {
					combined = append(combined, [2]int{r[0], min(r[1], i.condVal)})
				}
			}
		} else if i.condOp == "<" {
			for _, r := range mutated {
				if r[0] < i.condVal {
					combined = append(combined, [2]int{r[0], min(r[1], i.condVal-1)})
				}
			}
			for _, r := range intervals {
				if r[1] >= i.condVal {
					combined = append(combined, [2]int{max(r[0], i.condVal), r[1]})
				}
			}
		}
		intervals = compressIntervals(combined)

	}

	// Total interval range
	var out int
	for _, r := range intervals {
		out += r[1] - r[0] + 1
	}
	return out
}

// Solve returns the solution for one part.
func (p *Day11) Solve(part int) string {
	acc := 2026

	if part == 1 {
		for _, i := range p.instructions {
			if c, ok := conds[i.condOp]; ok && !c(acc, i.condVal) {
				continue
			}
			acc = ops[i.operator](i.operand, acc)
		}

	} else {
		acc = p.Part2()
	}
	return strconv.Itoa(acc)
}

func init() {
	helpers.AocRegister(year, 11, &Day11{})
}

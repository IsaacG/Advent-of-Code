package y2026

import (
	"isaacgood.com/aoc/helpers"
	"maps"
	"strconv"
	"strings"
)

// Day05 solves 2026/05.
type Day05 struct {
	buttons []string
}

func (d *Day05) Parse(data string) {
	data = strings.ReplaceAll(data, "[", "")
	data = strings.ReplaceAll(data, "]", "")
	d.buttons = strings.Fields(data)
}

func (p *Day05) press(number int, button string) int {
	switch {
	case button == "bksp":
		if number < 10 {
			return 0
		}
		return number / 10
	case button == "oct":
		return helpers.Atoi(strconv.FormatInt(int64(number), 8))
	case button[0] == '/':
		return number / helpers.Atoi(button[1:])
	case button[0] == '*':
		return number * helpers.Atoi(button[1:])
	case strings.Contains(button, "->"):
		screen := strconv.Itoa(number)
		a, b, _ := strings.Cut(button, "->")
		return helpers.Atoi(strings.ReplaceAll(screen, a, b))
	default:
		b := helpers.Atoi(button)
		if number == 0 {
			return b
		}
		return number*10 + b
	}
}

// Solve returns the solution for one part.
func (p *Day05) Solve(part int) string {
	seen := map[int]bool{0: true}
	todo := map[int]bool{0: true}
	for i := 0; len(todo) != 0 && (i < 3 || part == 2); i++ {
		nextTodo := make(map[int]bool)
		for number := range todo {
			for _, button := range p.buttons {
				if got := p.press(number, button); got < 10000 && !seen[got] {
					nextTodo[got] = true
				}
			}
		}
		todo = nextTodo
		maps.Insert(seen, maps.All(todo))
	}
	return strconv.Itoa(helpers.Sum(maps.Keys(seen)))
}

func init() {
	helpers.AocRegister(year, 5, &Day05{})
}

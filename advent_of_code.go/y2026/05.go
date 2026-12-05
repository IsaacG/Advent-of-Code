package y2026

import (
	"isaacgood.com/aoc/helpers"
	"maps"
	"slices"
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

func (p *Day05) press(number int, button string) string {
	screen := strconv.Itoa(number)
	switch {
	case button == "bksp":
		if len(screen) == 1 {
			return "0"
		}
		return screen[:len(screen)-1]
	case button == "oct":
		return strconv.FormatInt(int64(number), 8)
	case strings.Contains(button, "->"):
		a, b, _ := strings.Cut(button, "->")
		return strings.ReplaceAll(screen, a, b)
	case button[0] == '/':
		return helpers.Itoa(number / helpers.Atoi(button[1:]))
	case button[0] == '*':
		return helpers.Itoa(number * helpers.Atoi(button[1:]))
	case screen == "0":
		return button
	default:
		return screen + button
	}
}

// Solve returns the solution for one part.
func (p *Day05) Solve(part int) string {
	var lastCount int
	seen := map[int]bool{0: true}
	for i := 0; len(seen) > lastCount && (i < 3 || part == 2); i++ {
		lastCount = len(seen)
		for _, number := range slices.Collect(maps.Keys(seen)) {
			for _, button := range p.buttons {
				if got := helpers.Atoi(p.press(number, button)); got < 10000 {
					seen[got] = true
				}
			}
		}
	}
	return strconv.Itoa(helpers.Sum(slices.Collect(maps.Keys(seen))))
}

func init() {
	helpers.AocRegister(year, 5, &Day05{})
}

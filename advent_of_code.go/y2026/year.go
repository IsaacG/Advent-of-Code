package y2026

import "iter"

const year int = 2026

// Four cardinal directions.
var directions = [][2]int{{0, 1}, {0, -1}, {1, 0}, {-1, 0}}

// Neighbors takes a coord [2]int and directions iter.Seq[[2]int] and returns an iter.Seq2[[2]int, [2]int]
// yielding (direction, neighbor).
func Neighbors(coord [2]int, directions iter.Seq[[2]int]) iter.Seq2[[2]int, [2]int] {
	return func(yield func([2]int, [2]int) bool) {
		for dir := range directions {
			if !yield(dir, [2]int{coord[0] + dir[0], coord[1] + dir[1]}) {
				return
			}
		}
	}
}

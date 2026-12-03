package helpers

import "iter"

// Combinations returns combinations from a sequence, n items long.
func Combinations[S ~[]T, T any](items S, n int) iter.Seq[[]T] {
	size := len(items)
	out := make([]T, n)

	run := func(yield func([]T) bool) bool {
		var update func(start, m int) bool
		update = func(start, m int) bool {
			if m == n {
				return yield(out)
			}
			for i := start; i <= size-(n-m); i++ {
				out[m] = items[i]
				if !update(i+1, m+1) {
					return false
				}
			}
			return true
		}

		return update(0, 0)
	}

	return func(yield func([]T) bool) { run(yield) }
}

// Permutations returns permutations from a sequence, n items long.
func Permutations[S ~[]T, T any](items S, n int) iter.Seq[[]T] {
	size := len(items)
	out := make([]T, n)

	run := func(yield func([]T) bool) bool {
		var update func(m int) bool
		update = func(m int) bool {
			if m == n {
				return yield(out)
			}
			for i := 0; i <= size-(n-m); i++ {
				out[m] = items[i]
				if !update(m + 1) {
					return false
				}
			}
			return true
		}

		return update(0)
	}

	return func(yield func([]T) bool) { run(yield) }
}

// Filter a sequence using predicate.
func Filter[P ~func(T) bool, T any](seq iter.Seq[T], predicate P) iter.Seq[T] {
	return func(yield func(T) bool) {
		for v := range seq {
			if predicate(v) && !yield(v) {
				return
			}
		}
		return
	}
}

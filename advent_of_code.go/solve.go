package main

import (
	"flag"
	"fmt"
	"isaacgood.com/aoc/helpers"
	_ "isaacgood.com/aoc/y2017"
	_ "isaacgood.com/aoc/y2019"
	_ "isaacgood.com/aoc/y2020"
	_ "isaacgood.com/aoc/y2024"
	_ "isaacgood.com/aoc/y2025"
	_ "isaacgood.com/aoc/y2026"
	"time"
)

var (
	day = flag.Int("d", time.Now().UTC().Day(), "day")
	year = flag.Int("y", time.Now().UTC().Year(), "year")
)

func main() {
	flag.Parse()
	fmt.Println(time.Now())
	helpers.CheckAocPuzzles(*year, *day)
}

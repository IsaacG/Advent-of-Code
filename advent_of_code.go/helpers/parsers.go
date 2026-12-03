package helpers

import (
	sets "github.com/deckarep/golang-set/v2"
	"regexp"
	"strings"
)

func ParseOneNumber(data string) int {
	return Atoi(data)
}

func ParseOneNumberPerLine(data string) []int {
	lines := strings.Split(data, "\n")
	numbers := make([]int, len(lines))
	for i, line := range lines {
		numbers[i] = Atoi(line)
	}
	return numbers
}

func ParseMultiNumbersPerLine(data string) [][]int {
	lines := strings.Split(data, "\n")
	numbers := make([][]int, len(lines))
	for l, line := range lines {
		words := strings.Fields(line)
		nums := make([]int, len(words))
		for i, word := range words {
			nums[i] = Atoi(word)
		}
		numbers[l] = nums
	}
	return numbers
}

func ParseOneLineMultiNumbers(data string) []int {
	words := strings.Fields(data)
	numbers := make([]int, len(words))
	for i, word := range words {
		numbers[i] = Atoi(word)
	}
	return numbers
}

func ParseMultiWordsPerLine(data string) [][]string {
	lines := strings.Split(data, "\n")
	words := make([][]string, len(lines))
	for l, line := range lines {
		words[l] = strings.Fields(line)
	}
	return words
}

func ParseCharCoords(data string) map[rune]sets.Set[[2]int] {
	c := make(map[rune]sets.Set[[2]int])
	for y, line := range strings.Split(data, "\n") {
		for x, char := range line {
			if _, ok := c[char]; !ok {
				c[char] = sets.NewSet[[2]int]()
			}
			c[char].Add([2]int{x, y})
		}
	}
	return c
}

func dataMultiLinesWords(data string) (bool, bool) {
	multiPerLine := false
	lines := strings.Split(data, "\n")
	for _, line := range lines[:min(5, len(lines))] {
		if regexp.MustCompile(`\s`).MatchString(line) {
			multiPerLine = true
		}
	}
	return len(lines) > 1, multiPerLine
}

type RawData struct {
	Raw   string
	Lines []string
}

func (p *RawData) Parse(data string) {
	p.Raw = data
	p.Lines = strings.Split(data, "\n")
}

func (p *RawData) Solve(part int) string {
	return p.Raw
}

type MultiWordsPerLine struct {
	RawData
	Parsed [][]string
}

func (p *MultiWordsPerLine) Parse(data string) {
	p.RawData.Parse(data)
	p.Parsed = ParseMultiWordsPerLine(data)
}

type MultiNumberPerLine struct {
	RawData
	Parsed [][]int
}

func (p *MultiNumberPerLine) Parse(data string) {
	p.RawData.Parse(data)
	p.Parsed = ParseMultiNumbersPerLine(data)
}

type OneNumber struct {
	RawData
	Parsed int
}

func (p *OneNumber) Parse(data string) {
	p.RawData.Parse(data)
	p.Parsed = ParseOneNumber(data)
}

type OneNumberPerLine struct {
	RawData
	Parsed []int
}

func (p *OneNumberPerLine) Parse(data string) {
	p.RawData.Parse(data)
	p.Parsed = ParseOneNumberPerLine(data)
}

type ParseWords struct {
	Word   string
	Words  []string
	MWords [][]string
}

func (p *ParseWords) Parse(data string) {
	multiLine, multiWordsPerLine := dataMultiLinesWords(data)
	if !multiLine && !multiWordsPerLine {
		p.Word = data
	} else if !multiWordsPerLine {
		p.Words = strings.Split(data, "\n")
	} else if !multiLine {
		p.Words = strings.Fields(data)
	} else {
		for _, line := range strings.Split(data, "\n") {
			p.MWords = append(p.MWords, strings.Fields(line))
		}
	}
}

type ParseNumbers struct {
	Number   int
	Numbers  []int
	MNumbers [][]int
}

func (p *ParseNumbers) Parse(data string) {
	lines := strings.Split(data, "\n")
	// Do not try to handle long strings of digits.
	if regexp.MustCompile(`\d{10,}`).MatchString(data) {
		return
	}
	if regexp.MustCompile(`^(-?\d+)(\s+-?\d+)*$`).MatchString(data) {
		onePerLine := true
		for _, line := range lines[:min(3, len(lines))] {
			if !regexp.MustCompile(`(?m)^\d+$`).MatchString(line) {
				onePerLine = false
			}
		}
		if onePerLine && len(lines) == 1 {
			p.Number = Atoi(lines[0])
		} else if onePerLine {
			for _, line := range lines {
				p.Numbers = append(p.Numbers, Atoi(line))
			}
		} else if len(lines) == 1 {
			for _, word := range strings.Fields(lines[0]) {
				p.Numbers = append(p.Numbers, Atoi(word))
			}
		} else {
			for _, line := range lines {
				nums := []int{}
				for _, word := range strings.Fields(line) {
					nums = append(nums, Atoi(word))
				}
				p.MNumbers = append(p.MNumbers, nums)
			}
		}
	}
}

type ParseCoords struct {
	Coords map[rune]sets.Set[[2]int]
	CharAt map[[2]int]rune
	Width  int
	Height int
}

func (p *ParseCoords) Parse(data string) {
	lines := strings.Split(data, "\n")
	if len(lines) < 5 || len(lines[0]) < 5 {
		return
	}
	width := len(lines[0])
	for _, line := range lines {
		if len(line) != width {
			return
		}
	}
	p.Width = width
	p.Height = len(lines)
	p.Coords = ParseCharCoords(data)
	p.CharAt = make(map[[2]int]rune)
	for y, line := range lines {
		for x, char := range line {
			p.CharAt[[2]int{x, y}] = char
		}
	}
}

type AutoParse struct {
	RawData
	ParseNumbers
	ParseWords
	ParseCoords
}

func (p *AutoParse) Parse(data string) {
	if p.Raw != "" {
		return
	}
	p.RawData.Parse(data)
	p.ParseNumbers.Parse(data)
	p.ParseWords.Parse(data)
	p.ParseCoords.Parse(data)
}

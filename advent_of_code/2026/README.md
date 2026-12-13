## Day 6: Obscured Airfield

### Take one

#### Part 1

This one really stumped me at first.
For part one, I initially thought I could identify the center by finding the node with the shortest distance to its farthest node.
I used Floyd Washall to compute all distances then took the node with the smallest max-distance.
This gave the correct answer but was very very slow.

I then flipped directions.
Given we're using a nice grid, corners can be identified as having only two neighbors.
I did BFS from the four neighbors until they converge on a single node -- the center.

#### Part 2

First, I used BFS to compute the distance between the target and the three known nodes.
Then I sketched out the nodes on paper.
I figured I could use the distances to compute the position.
For the three known nodes `n_i` and the target node `t`, and the distances from the target to the node, `dist_i`:

```math
abs(n_i.x - t.x) + abs(n_i.y - t.y) = dist_i
```

This yields three equations with two unknowns.
Rather than solving by hand and remembering algebra, I turned to z3 to solve it.
z3 gave a result ... but it was incorrect.
It took me a while to realize z3 could yield multiple results that need to be iterated over.
This is because I'm ignoring all the other nodes in the grid that inform the layout.

Solving this issue likely means scrapping everything and restarting with a proper map construction.

### Take two

With outside inspiration, I can actually lay out the grid on as coordinates.
Edges and corners can be identified by the number of adjacencies.
Pick any arbitrary corner as `(0, 0)`.
Walk edges to construct the top edge and the left edge.
Fill in the rest, line by line.

The width and height gives the center.

If I recall correctly from the Loch Ness puzzle, there are 8 or 16 ways to orient the map (rotate * 4, flip X, flip Y).
Apply all transformations to find the transformation that allows the three given points to be placed at the designated locations the look up the target.

## Day 7: Lava Flows

### Part 1

Part 1 was some juggling and merging the different instructions.
It was fun and nothing too complicated.

### Part 2

Part 2 was a big wrench in the works.
I stared at the input and quickly realized I needed the instructions to work bidirectionally.
Then I noticed that means some items have multiple rules so the per-item rulesets needed to be a list.
My code quickly let me know it couldn't find a solution.
After double checking my logic, I realized the "between" rules can be chained.
I resorted to `z3` to handle those.
Initially I assumed integer values, which resulted in `z3` producing different solutions.
Once I switched to real values, I managed to solve it.

TODO: return here and replace `z3` with an actual direct solve.

## Day 8: Word Pass

Part 1 was fun.

After counting part 2 zeroes, I quickly realized I couldn't produce the full string.
I used a loop to count what the output size would be (without computing it) to see how many steps I'd need.
The count was roughly 14 million.
That means a start of 14M and a length of 14M for 28M chars.
I decided that was sufficient for now and simply ran part 1 to get 28M characters.
Then I was able to extract the password from that string.

Returned later.
The length of the string is `sum(1..n) + seed`  or `n * (n + 1) // 2 + seed`.
Given a specific character we need, eg at position 1e16+10 or so, we can solve for `n` or how many steps are needed.

```math
(n * n + n) // 2 = -seed
n^2 + n = -2 * seed
1 * n^2 + 1 * n + 2 * seed = 0
```

This gives us a quadratic formula that can solve for `n`.
However, each chunk is reverse. The `i`th character from step `j`, if reversed, is at `offset = j - i` and is copied from location `j + offset`.
So, if we want char at `position`, compute the `step` and `offset` in that step, then look up the char at position `step + offset`, which is log smaller.
Repeat until the position is mapped to a position in the seed.
Repeat for each character of the password.

## Day 9: Peaceful Parlor

My initial solve was fairly slow at about 2 minutes.
I spent a lot of time trying to speed things up.
I got it to about roughly 5 seconds.

After discussions, the fact that the trace only has one solution means it's prety constrained.
It can be solved without much blind exploration.
Specifically, there is always a cell that can definitively be filled in.
The trick to this is to detect and avoid closed loops that do not include the entire board.
This requires looking "two steps ahead" and tracking if two ends of a trace are the same.
Consider the following board segment.

```
┌┐..
....
....
```

Looking at `(0, 1)`, it has to connect upwards to the `┌` at `(0, 0)` so it much be one of `│└┘`.
`┘` can be elimiated as that would connect to the wall, leaving `│└`.
If we "look farther", `│` connects to `(0, 2)` which only connects to `.` so it's plausible.
`└` connects to `(1, 1)` -- which, in turn, connects upwards to `(1, 0)`.
However, we started with a segment connecting to `(0, 0)`.
If we connect to both `(0, 0)` and `(1, 0)`, we form a loop, which is not valid.
As such, `└` can be ruled out for `(0, 1)`, leaving only `│` as a valid option.

To summarize, if a `.` connects directly to two traces, we can fill it in with the connection.
If the `.` is adjacent to two cells it cannot connect to (eg `│.│` cannot connect sideways), we can fill in the connection to the remaining open cells.
Part two: if the `.` connects to one trace and multiple unknowns `.`, use loop detection to rule out some of them; if only one remains as viable, connect it.

## Day 10: Icy Expanse

Initial attempt used BFS but that quickly went no where.
I switched to A\* with `h() = average(manhatten_distance)` which ran in about 5 minutes.
Changing `average()` to `max()` dropped the runtime to 1.5 minutes.
Pre-computing the simple BFS distance from each point and using the `max()` of that resulted in 3s runtimes!

My A\* implementation was completely wrong.
I needed to rewrite it from scratch ... and I made it generic enough to add to the Python helpers.

## Day 11: Sprawling Warehouse

For part 1, I initially used `eval` in place of `exec` and was confused.
I rewrote it to use eval.

For part 2, I initially started a `z3` solution, but that's not tenable.
I recall a prior puzzle where inequalities resulted in splitting intervals.
Working forward looked painful as I would need to use a placeholder variable (like https://adventofcode.com/2022/day/21) which was rough.
I opted to tackle it from the bottom up by inverting the equations.
It took a lot of staring at the layout but I finally got something working.

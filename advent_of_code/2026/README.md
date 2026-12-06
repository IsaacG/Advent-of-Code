## Day 6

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

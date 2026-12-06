# Unit 8 Discussion: Breadth-First Search (BFS)

## Overview

This assignment explores graph traversal using Breadth-First Search (BFS).

## Learning Objectives

- Represent graphs using adjacency lists
- Implement BFS
- Use queues in graph traversal
- Analyze graph traversal behavior

## Requirements

1. Create a graph.
2. Perform BFS traversal.
3. Add nodes or edges.
4. Demonstrate edge cases.
5. Analyze BFS behavior.
6. Create a real-world graph example.

## Real-World Graph: "What Goes Down When I Open This Breaker?"

Safety tags are a way of communicating to anyone in a power plant that a certain power supply is de-energized because work is being performed on a piece of equipment and power is removed for safety.  Before operators hang tags and open a breaker for maintenance, they have to know every load downstream of it.  Open the wrong feeder and you can lose a valve or the control room lights in the middle of a shift.  A plant's electrical distribution is already a graph: buses, load centers, and motor control centers (MCCs) are nodes, and each breaker feeding the next piece of equipment is a directed edge.  BFS from a bus walks the one-line diagram one breaker-level at a time.  All equipment names are invented.

## How I Implemented It

- **Graph:** a dictionary adjacency list with 10 nodes and 9 directed edges.  Edges point from the source to what it feeds, because power only flows down.  Every end load is its own key with an empty list.
- **Two trains:** Train A (`4KV-1A`) and Train B (`4KV-1B`) share the dictionary, but no edge connects them.  Redundant safety trains are kept electrically separate on purpose.
- **Multiple paths:** `ATS-PNL-1` is an automatic transfer switch panel with a normal feed from `MCC-1A1` and an alternate feed from `MCC-1A2`, so BFS can reach it two ways.
- **bfs():** uses a `deque` as the queue.  A node is marked visited when it is **added** to the queue, not when it is removed.  Otherwise a node with two feeds gets queued twice.  It returns `[]` if the start node doesn't exist.
- **Levels:** `bfs()` takes an optional `levels` dictionary and records each node's distance in edges from the start, which is how the output groups nodes by level.
- **Adding a node:** a temporary power panel (`TEMP-PWR-PNL`) is hooked to `MCC-1A2` for an outage modification, and the traversal is run again with no change to `bfs()`.

## BFS Traversal

Starting from the 4kV bus, BFS finishes each level before it drops to the next:

```
Level 0: 4KV-1A
Level 1: LC-1A1, LC-1A2
Level 2: MCC-1A1, MCC-1A2
Level 3: MOV-101, ATS-PNL-1
Level 4: CR-LIGHTING
```

`ATS-PNL-1` is reachable from both MCCs but appears once.  After adding `TEMP-PWR-PNL`, the count went from 8 nodes to 9, and the new panel landed on level 3 next to the other MCC loads.

## Edge Cases Tested

1. **Disconnected graph:** starting at `4KV-1A`, the Train B nodes (`4KV-1B`, `MOV-201`) are never visited.  BFS only finds what can be reached from the start.  In this case that's good news, because it means train separation is working.
2. **Start at an end load (`MOV-101`):** it has no outgoing edges, so the queue empties after one visit and the result is `['MOV-101']`.
3. **Missing start node (`LC-1A3`):** a typo in the breaker name.  `bfs()` checks for the key first and returns `[]` instead of raising a `KeyError`.

## Analyzing BFS Behavior

- **Order:** the queue is first-in, first-out, so nodes come out in the order they were discovered.  Everything one edge away is visited before anything two edges away.
- **Shortest distance:** because of that order, the level BFS gives each node is the fewest number of breakers between it and the start.
- **Cost:** each reachable node goes into the queue once, and each of its edges is checked once, so BFS is O(V + E).  From `4KV-1A`, the traversal touched 8 nodes and 8 edges and never looked at Train B.

## Discussion Board Reflection

This assignment taught me that a queue is what makes BFS work.  The loop itself is simple.  The first-in, first-out order is what forces the traversal to finish one level before starting the next, and that is also why BFS finds the fewest-edges distance for free.

My challenge was the panel with two feeds.  My first version marked nodes visited when they came off the queue, and `ATS-PNL-1` showed up in the queue twice.  Tracing the queue by hand showed both MCCs adding it before either copy was removed.  Marking nodes visited when they are added fixed it.

BFS spreads out level by level with a queue, so it is the right tool when distance matters: fewest hops in a network, shortest route on an unweighted map, or "friends of friends" in a social graph.  DFS uses a stack or recursion and follows one path all the way down before backing up, which suits cycle detection, maze solving, and ordering tasks that depend on each other.  Both are O(V + E).  The difference is the order they visit nodes.

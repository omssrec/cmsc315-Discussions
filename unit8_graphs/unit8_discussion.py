"""
===========================================================
UNIT 8 DISCUSSION: BREADTH-FIRST SEARCH (BFS)
===========================================================

STUDENT INSTRUCTIONS:

This assignment is designed to help you understand how graphs
are traversed using Breadth-First Search (BFS) and how this
applies to real-world systems (e.g., networks, routes,
social connections).

-----------------------------------------------------------
SCENARIO: "WHAT ELSE GOES DOWN WHEN I OPEN THIS BREAKER?"
Safety tags are a way of communicating to anyone in a power 
plant that a certain power supply is de-energized because work 
is being performed on a piece of equipment and power is removed 
for safety.  Before operators hang tags to open a breaker for maintenance,
they have to know every load downstream of it.  A plant's
electrical distribution is a graph: buses, load centers, and
motor control centers (MCCs) are nodes, and each breaker
feeding the next piece of equipment is a directed edge.  BFS
from a bus walks the one-line diagram one breaker-level at a
time and lists everything downstream.  All equipment names
are invented.
-----------------------------------------------------------
===========================================================
"""

from collections import deque


def bfs(graph, start, levels=None):
    """
    TODO (Student):
    Implement Breadth-First Search (BFS).

    Requirements:
    - Use a queue to manage traversal order.
    - Track visited nodes to prevent revisiting nodes.
    - Visit nodes level by level.
    - Return the order in which nodes were visited.

    levels (optional): a dict that BFS fills in with each node's
    distance (in edges) from the start node.
    """
    # Missing start node: return an empty traversal instead of crashing.
    if start not in graph:
        return []

    # WHY A QUEUE: a queue is first-in, first-out.  Nodes are pulled out
    # in the same order they were discovered, so every node one edge away
    # is visited before any node two edges away.  That FIFO order is what
    # makes the traversal go level by level.
    queue = deque([start])

    # Mark nodes visited when they are ADDED to the queue, not when they
    # are removed.  A node with two feeds (two incoming edges) would
    # otherwise be queued twice.
    visited = {start}
    order = []
    if levels is not None:
        levels[start] = 0

    while queue:
        node = queue.popleft()          # oldest discovered node goes next
        order.append(node)

        # WHY NEIGHBORS ARE QUEUED: each neighbor is one edge further from
        # the start than the current node.  Putting them at the BACK of
        # the queue makes them wait until the rest of the current level
        # has been visited.
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
                if levels is not None:
                    levels[neighbor] = levels[node] + 1

    # HOW THIS DIFFERS FROM DFS: depth-first search uses a stack (or
    # recursion), so it follows one feeder all the way down to a load
    # before backing up to try the next one.  BFS fans out across the
    # whole level first, so it also finds the fewest-edges distance to
    # every node it reaches.
    return order


def show_graph(graph):
    """Print the adjacency list, one source per line."""
    for node, feeds in graph.items():
        print(f"  {node:<12} -> {', '.join(feeds) if feeds else '(end load)'}")


def show_by_level(graph, start):
    """Run BFS and print the visit order grouped by level."""
    levels = {}
    order = bfs(graph, start, levels)
    print(f"  Start: {start}")
    print(f"  Visit order: {order}")
    for lvl in range(max(levels.values()) + 1):
        group = [n for n in order if levels[n] == lvl]
        print(f"    Level {lvl}: {', '.join(group)}")
    return order


def main():
    print("=== UNIT 8: BREADTH-FIRST SEARCH ===")

    # ===============================
    # TODO (Student): CREATE A GRAPH
    # ===============================
    #
    # Nodes  = electrical equipment (buses, load centers, MCCs, loads).
    # Edges  = a breaker in the source feeding the next piece of
    #          equipment.  Edges are DIRECTED because power flows from
    #          the source down to the load, never back up.
    # Multiple connections: ATS-PNL-1 (an automatic transfer switch
    #          panel) has two feeds, a normal one from MCC-1A1 and an
    #          alternate from MCC-1A2, so there are two paths to it.
    # Two trains: Train A (4KV-1A) and Train B (4KV-1B) are kept
    #          electrically separate on purpose, so a fault on one
    #          can't take out the other.  No edge connects them.
    grid = {
        # ---- Train A ----
        "4KV-1A":      ["LC-1A1", "LC-1A2"],
        "LC-1A1":      ["MCC-1A1"],
        "LC-1A2":      ["MCC-1A2"],
        "MCC-1A1":     ["MOV-101", "ATS-PNL-1"],
        "MCC-1A2":     ["ATS-PNL-1"],
        "ATS-PNL-1":   ["CR-LIGHTING"],
        "MOV-101":     [],
        "CR-LIGHTING": [],
        # ---- Train B ----
        "4KV-1B":      ["MOV-201"],
        "MOV-201":     [],
    }

    print("\n=== GRAPH STRUCTURE ===")
    print("  Source -> what it feeds")
    show_graph(grid)

    # ===============================
    # TODO (Student): BFS TRAVERSAL
    # ===============================
    #
    # Start at the 4kV bus.  Level 0 is the bus, level 1 is everything
    # it feeds directly, level 2 is everything those feed, and so on.
    # BFS finishes a whole level before moving down to the next one.
    print("\n=== BFS TRAVERSAL ===")
    order = show_by_level(grid, "4KV-1A")
    print("  -> ATS-PNL-1 is reachable from both MCCs but shows up once,")
    print("     because the visited set stops the second path from re-queuing it.")

    # Add a node and an edge: a temporary power panel is hooked up to
    # MCC-1A2 for an outage modification.  The traversal picks it up
    # without any change to bfs().
    print("\n  -- Adding TEMP-PWR-PNL (temporary power) fed from MCC-1A2 --")
    grid["TEMP-PWR-PNL"] = []
    grid["MCC-1A2"].append("TEMP-PWR-PNL")
    updated = show_by_level(grid, "4KV-1A")
    print(f"  -> Nodes reached went from {len(order)} to {len(updated)}; "
          "the new panel lands on level 3 with the other MCC loads.")

    # ===============================
    # TODO (Student): EDGE CASES
    # ===============================
    print("\n=== EDGE CASE TESTS ===")

    # 1. Disconnected graph: Train B is part of the same dictionary, but
    #    no edge leads to it from Train A.
    reached = set(bfs(grid, "4KV-1A"))
    train_b = [n for n in grid if n not in reached]
    print("  1. Disconnected graph (start at 4KV-1A):")
    print(f"     Never visited: {train_b}")
    print("     -> BFS only finds what can be reached from the start.  Here that")
    print("        is good news: train separation is working.")

    # 2. Start at an end load: it feeds nothing, so BFS visits only itself.
    print("  2. Start at an end load (MOV-101):")
    print(f"     Visit order: {bfs(grid, 'MOV-101')}")
    print("     -> No outgoing edges, so the queue empties after one visit.")

    # 3. Missing start node: a typo in the breaker name.
    print("  3. Missing start node ('LC-1A3' does not exist):")
    print(f"     Visit order: {bfs(grid, 'LC-1A3')}")
    print("     -> bfs() checks for the node first and returns [] instead of a KeyError.")


if __name__ == "__main__":
    main()

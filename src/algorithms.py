"""Search on a four-way grid, with a replayable expansion order."""
from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from time import perf_counter_ns

from .maze import Cell, Maze

ALGORITHMS = ("BFS", "DFS", "Dijkstra", "A*")


@dataclass(frozen=True)
class Search:
    path: tuple[Cell, ...]
    visited: tuple[Cell, ...]
    cost: int
    milliseconds: float

    @property
    def steps(self):
        return max(0, len(self.path) - 1)


def _unweighted(maze, start, depth_first):
    parents = {start: None}
    visited = []
    queue = deque([start])
    while queue:
        pos = queue.pop() if depth_first else queue.popleft()
        visited.append(pos)
        if pos == maze.goal:
            break
        for dest in maze.neighbors(pos):
            if dest not in parents:
                parents[dest] = pos
                queue.append(dest)
    return parents, visited


def _weighted(maze, start, astar):
    parents = {start: None}
    costs = {start: 0}
    visited = []
    queue = [(0, 0, start)]
    while queue:
        _, cost, pos = heappop(queue)
        if cost != costs[pos]:
            continue
        visited.append(pos)
        if pos == maze.goal:
            break
        for dest in maze.neighbors(pos):
            new = cost + maze.cost(dest)
            if new >= costs.get(dest, float("inf")):
                continue
            parents[dest] = pos
            costs[dest] = new
            # Manhattan distance is consistent because every step costs >= 1.
            h = 0
            if astar:
                h = abs(maze.goal[0] - dest[0]) + abs(maze.goal[1] - dest[1])
            heappush(queue, (new + h, new, dest))
    return parents, visited


def solve(maze: Maze, algorithm: str, start: Cell | None = None) -> Search:
    if algorithm not in ALGORITHMS:
        raise ValueError(algorithm)
    start = maze.start if start is None else start
    before = perf_counter_ns()
    if algorithm in ("BFS", "DFS"):
        parents, visited = _unweighted(maze, start, algorithm == "DFS")
    else:
        parents, visited = _weighted(maze, start, algorithm == "A*")

    path = []
    if maze.goal in parents:
        pos = maze.goal
        while pos is not None:
            path.append(pos)
            pos = parents[pos]
        path.reverse()
    cost = sum(maze.cost(p) for p in path[1:])
    elapsed = (perf_counter_ns() - before) / 1_000_000
    return Search(tuple(path), tuple(visited), cost, elapsed)

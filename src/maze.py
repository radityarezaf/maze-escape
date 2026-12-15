"""Seeded grid generation. Zero is a wall, positive values are entry costs."""
from dataclasses import dataclass
from random import Random

Cell = tuple[int, int]
DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))
GENERATORS = ("Backtracker", "Prim", "Kruskal")


@dataclass(frozen=True)
class Maze:
    grid: tuple[tuple[int, ...], ...]
    start: Cell
    goal: Cell

    def cost(self, pos: Cell) -> int:
        r, c = pos
        if 0 <= r < len(self.grid) and 0 <= c < len(self.grid[r]):
            return self.grid[r][c]
        return 0

    def neighbors(self, pos: Cell):
        for dr, dc in DIRECTIONS:
            dest = pos[0] + dr, pos[1] + dc
            if self.cost(dest):
                yield dest


def _adjacent(room, size):
    for dr, dc in DIRECTIONS:
        r, c = room[0] + 2 * dr, room[1] + 2 * dc
        if 0 < r < size - 1 and 0 < c < size - 1:
            yield r, c


def _spanning_tree(size, rooms, method, rng):
    if method == "Kruskal":
        parent = {room: room for room in rooms}

        def root(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        edges = [(a, b) for a in rooms for b in _adjacent(a, size) if a < b]
        rng.shuffle(edges)
        for a, b in edges:
            ra, rb = root(a), root(b)
            if ra != rb:
                parent[ra] = rb
                yield a, b
        return

    start = rng.choice(rooms)
    visited = {start}
    if method == "Prim":
        frontier = [(start, b) for b in _adjacent(start, size)]
        while frontier:
            i = rng.randrange(len(frontier))
            frontier[i], frontier[-1] = frontier[-1], frontier[i]
            a, b = frontier.pop()
            if b not in visited:
                visited.add(b)
                yield a, b
                frontier.extend((b, c) for c in _adjacent(b, size) if c not in visited)
    else:
        stack = [start]
        while stack:
            a = stack[-1]
            choices = [b for b in _adjacent(a, size) if b not in visited]
            if not choices:
                stack.pop()
                continue
            b = rng.choice(choices)
            visited.add(b)
            stack.append(b)
            yield a, b


def generate(size: int, method: str, seed: int, weighted: bool = True) -> Maze:
    if size < 5 or size % 2 == 0 or method not in GENERATORS:
        raise ValueError("Expected an odd size >= 5 and a known generator")
    rng = Random(seed)
    grid = [[0] * size for _ in range(size)]
    rooms = [(r, c) for r in range(1, size, 2) for c in range(1, size, 2)]
    for r, c in rooms:
        grid[r][c] = 1
    for (r, c), (nr, nc) in _spanning_tree(size, rooms, method, rng):
        grid[(r + nr) // 2][(c + nc) // 2] = 1

    # Open extra passages so different routes can trade distance for cost.
    walls = [(r, c) for r in range(1, size - 1) for c in range(1, size - 1)
             if (r + c) % 2 and not grid[r][c]]
    for r, c in rng.sample(walls, max(1, len(walls) // 6)):
        grid[r][c] = 1
    if weighted:
        for r in range(1, size - 1):
            for c in range(1, size - 1):
                if grid[r][c] and (r, c) not in (rooms[0], rooms[-1]):
                    grid[r][c] = rng.choices((1, 2, 4), (80, 13, 7))[0]
    return Maze(tuple(map(tuple, grid)), rooms[0], rooms[-1])

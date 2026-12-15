from itertools import product
from unittest import TestCase

from src.algorithms import ALGORITHMS, solve
from src.game import LEVELS
from src.maze import GENERATORS, Maze, generate


class MazeTests(TestCase):
    def test_all_presets_and_solvers(self):
        for method, level, weighted, seed in product(GENERATORS, LEVELS.values(), (True, False), (0, 42, 202700)):
            n = level.size
            with self.subTest(method=method, n=n, weighted=weighted, seed=seed):
                maze = generate(n, method, seed, weighted)
                self.assertEqual(maze, generate(n, method, seed, weighted))
                self.assertEqual(maze.start, (1, 1))
                self.assertEqual(maze.goal, (n - 2, n - 2))
                self.assertEqual(len(maze.grid), n)
                self.assertFalse(any(maze.grid[0]) or any(maze.grid[-1]))
                for row in maze.grid:
                    self.assertEqual(len(row), n)
                    self.assertFalse(row[0] or row[-1])

                reached = {maze.start}
                todo = [maze.start]
                while todo:
                    for cell in maze.neighbors(todo.pop()):
                        if cell not in reached:
                            reached.add(cell)
                            todo.append(cell)
                self.assertEqual(len(reached), sum(bool(x) for row in maze.grid for x in row))
                results = {a: solve(maze, a) for a in ALGORITHMS}
                for result in results.values():
                    self.assertEqual(result.path[0], maze.start)
                    self.assertEqual(result.path[-1], maze.goal)
                    self.assertEqual(result.visited[-1], maze.goal)
                    self.assertEqual(len(result.visited), len(set(result.visited)))
                    self.assertEqual(result.cost, sum(maze.cost(p) for p in result.path[1:]))
                    self.assertGreaterEqual(result.steps, results["BFS"].steps)
                    self.assertGreaterEqual(result.cost, results["Dijkstra"].cost)
                    for a, b in zip(result.path, result.path[1:]):
                        self.assertIn(b, maze.neighbors(a))
                self.assertEqual(results["Dijkstra"].cost, results["A*"].cost)
                if not weighted:
                    self.assertEqual(results["BFS"].steps, results["Dijkstra"].cost)

    def test_detour_costs_less(self):
        maze = Maze(((1, 4, 1), (1, 1, 1)), (0, 0), (0, 2))
        self.assertEqual(solve(maze, "BFS").cost, 5)
        for name in ("A*", "Dijkstra"):
            self.assertEqual(solve(maze, name).cost, 4)
            self.assertEqual(solve(maze, name).steps, 4)

    def test_no_path_and_trivial_path(self):
        maze = Maze(((1, 0, 1),), (0, 0), (0, 2))
        for name in ALGORITHMS:
            self.assertFalse(solve(maze, name).path)
            self.assertEqual(solve(maze, name, maze.goal).path, (maze.goal,))

    def test_reject_invalid_input(self):
        for size, method in ((2, "Prim"), (20, "Kruskal"), (21, "invalid")):
            with self.assertRaises(ValueError):
                generate(size, method, 12)
        with self.assertRaises(ValueError):
            solve(generate(7, "Kruskal", 99), "invalid")

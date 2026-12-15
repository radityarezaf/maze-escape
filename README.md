# Maze Escape · v2.2.0

A desktop maze game and pathfinding lab built with Python and Pygame. Race a search algorithm, escape against the clock, or replay four searches on the same grid. Play offline with a keyboard and mouse.

![Classic setup with a generated maze and weighted terrain](docs/menu.png)

## Run

Use Python 3.10–3.12. From the repository root, run the following commands.

```sh
python -m pip install -r requirements.txt
python mazeescape.py
```

Press **Enter** to play Classic. Reach the orange flag from the green starting point. The first legal move starts the clock. The window can be resized and the game pauses when it loses focus.

To reproduce the screenshots, run `python mazeescape.py --seed 202700` and keep **Normal / Backtracker / Weighted**. Seeds range from 0 to 999999. Changing modes keeps the same board so you can study a route and then try it.

## Modes

- **Classic** — Find the exit before time runs out. Press **H** to reveal up to five steps on a minimum-cost path for 2.5 seconds.
- **Algorithm Lab** — Select a row to replay its search. Blue dots mark expanded cells and the green line shows the final route. Pause to walk through a search one cell at a time.
- **Race** — Beat the purple diamond to the exit. Pick BFS, DFS, Dijkstra or A* in the setup menu. Terrain slows both racers. The player wins an exact tie.

![Race in progress with a hint visible](docs/race.png)

## Controls

| Action | Keys |
| --- | --- |
| Navigate settings / change value | Up, Down or Tab / Left, Right |
| Start / next maze after a result | Enter |
| Move one tile or hold to continue | WASD or arrows |
| Hint in Classic or Race | H |
| Pause / resume / replay a completed search | P |
| Restart the same maze / generate another | R / N |
| Select BFS, DFS, Dijkstra or A* in the lab | 1–4 |
| Change replay speed / advance one cell | Left, Right / Space |
| Return to menu / quit from menu | Esc |

## How the maze works

Choose **Backtracker** (iterative depth-first carving), randomized **Prim**, or randomized **Kruskal**. The generator connects all rooms, then opens extra passages to provide alternative routes. Uniform terrain costs one per step. Weighted terrain charges **1 for floor, 2 for sand, 4 for mud** when entering a cell. The starting cell is free. Player movement takes 105 ms per cost unit.

| Difficulty | Grid | Base time | Hints | Rival time per cost unit |
| --- | --- | ---: | ---: | ---: |
| Easy | 15 × 15 | 120 s | 5 | 400 ms |
| Normal | 21 × 21 | 90 s | 3 | 310 ms |
| Hard | 31 × 31 | 75 s | 1 | 240 ms |
| Expert | 41 × 41 | 60 s | 0 | 190 ms |

Long routes automatically get at least three times the theoretical minimum travel time, rounded up to whole seconds.

A win earns up to 700 points for cost efficiency (optimal cost divided by actual cost) and 300 for the fraction of time left. Each hint deducts 50 points. Finish for one star, stay within 150% of optimal cost for two, or within 110% without hints for three. Personal bests are stored in `~/.maze-escape/scores.json` per mode, difficulty, generator, terrain and, in Race, rival algorithm. Scores are local to this computer.

## Try a search experiment

![Algorithm Lab comparing the four routes on seed 202700](docs/lab.png)

Run the example seed above, select **Algorithm Lab** and compare keys **1** and **4**. On this board BFS takes **56 steps costing 75**, while A* and Dijkstra take **60 steps costing 69**. Switch to Uniform to remove the terrain penalty.

| Search | Rule | Guarantee |
| --- | --- | --- |
| BFS | FIFO queue | Fewest steps |
| DFS | Stack | Finds a connected route, possibly a long one |
| Dijkstra | Lowest accumulated cost first | Minimum cost |
| A* | Accumulated cost plus Manhattan distance | Minimum cost on this four-way grid |

**Seen** counts cells expanded through the goal. **Steps** counts moves, **Cost** sums entry costs, and **ms** measures one local search including path reconstruction. Times vary by machine and run. The lab precomputes each search and replays its expansion order at 5–500 cells per second. Animation speed does not affect the measurements.

## Development

```sh
python -m unittest discover -s tests -v
```

The suite covers generation, reachability, route optimality, timing, scoring, storage, the launcher and Pygame controls. UI tests use SDL's dummy drivers. GitHub Actions runs the suite on Python 3.10 and 3.12.

| Module | Responsibility |
| --- | --- |
| [src/maze.py](src/maze.py) | Seeded generators, grid and terrain |
| [src/algorithms.py](src/algorithms.py) | Searches, expansion traces and metrics |
| [src/game.py](src/game.py) | Movement, replay, race timing and scoring |
| [src/main.py](src/main.py) | Input, menu actions and 60 FPS frame cap |
| [src/board.py](src/board.py) and [src/ui.py](src/ui.py) | Board rendering, controls and results |
| [src/storage.py](src/storage.py) | Local personal bests |

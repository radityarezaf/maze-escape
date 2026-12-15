"""Game rules and time-based movement, independent of display and input."""
from dataclasses import dataclass
from math import ceil

from .algorithms import ALGORITHMS, solve
from .maze import Cell, generate

MODES = ("Classic", "Algorithm Lab", "Race")
SPEEDS = (5, 15, 40, 100, 250, 500)
STEP_TIME = 0.105


@dataclass(frozen=True)
class Level:
    size: int
    seconds: int
    hints: int
    bot_seconds: float


LEVELS = {
    "Easy": Level(15, 120, 5, 0.40),
    "Normal": Level(21, 90, 3, 0.31),
    "Hard": Level(31, 75, 1, 0.24),
    "Expert": Level(41, 60, 0, 0.19),
}


@dataclass(frozen=True)
class Config:
    mode: str = "Classic"
    difficulty: str = "Normal"
    generator: str = "Backtracker"
    terrain: str = "Weighted"
    algorithm: str = "A*"

    @property
    def key(self):
        fields = (self.mode, self.difficulty, self.generator, self.terrain)
        return "/".join(fields + ((self.algorithm,) if self.mode == "Race" else ()))


@dataclass
class Player:
    pos: Cell
    target: Cell | None = None
    duration: float = 0
    progress: float = 0
    steps: int = 0
    cost: int = 0

    @property
    def location(self):
        if self.target is None:
            return self.pos
        fraction = min(1, self.progress / self.duration)
        return tuple(a + (b - a) * fraction for a, b in zip(self.pos, self.target))


class Game:
    def __init__(self, config: Config, seed: int):
        self.config = config
        self.seed = seed
        self.level = LEVELS[config.difficulty]
        self.maze = generate(self.level.size, config.generator, seed, config.terrain == "Weighted")
        self.results = {name: solve(self.maze, name) for name in ALGORITHMS}
        self.optimal = self.results["Dijkstra"].cost
        self.limit = max(self.level.seconds, ceil(self.optimal * STEP_TIME * 3))
        self.algorithm = config.algorithm
        self.speed_index = 2
        self.reset()

    def reset(self):
        self.player = Player(self.maze.start)
        self.bot = Player(self.maze.start)
        self.elapsed = 0.0
        self.started = False
        self.outcome = None
        self.paused = False
        self.hints = self.level.hints
        self.hint_path = ()
        self.hint_time = 0.0
        self.replay = 0.0

    @property
    def lab(self):
        return self.config.mode == "Algorithm Lab"

    @property
    def race(self):
        return self.config.mode == "Race"

    @property
    def search(self):
        return self.results[self.algorithm]

    @property
    def speed(self):
        return SPEEDS[self.speed_index]

    @property
    def finished(self):
        return self.replay >= len(self.search.visited)

    @property
    def remaining(self):
        return max(0.0, self.limit - self.elapsed)

    @property
    def stars(self):
        if self.outcome != "You escaped!":
            return 0
        return 1 + int(self.player.cost <= self.optimal * 1.5) + int(
            self.player.cost <= self.optimal * 1.1 and self.hints == self.level.hints
        )

    @property
    def score(self):
        if not self.stars:
            return 0
        efficiency = self.optimal / self.player.cost
        return max(0, round(700 * efficiency + 300 * self.remaining / self.limit)
                   - 50 * (self.level.hints - self.hints))

    def hint(self):
        if self.lab or self.outcome or self.paused or not self.hints or self.hint_time > 0:
            return
        self.hints -= 1
        self.hint_time = 2.5
        start = self.player.target or self.player.pos
        self.hint_path = solve(self.maze, "A*", start).path[:6]

    def _begin(self, actor, dest, pace):
        cost = self.maze.cost(dest)
        if cost:
            actor.target = dest
            actor.duration = pace * cost
            actor.progress = 0.0

    def _advance(self, actor, dt):
        if actor.target is None:
            return
        actor.progress += dt
        if actor.progress + 1e-10 >= actor.duration:
            actor.pos = actor.target
            actor.target = None
            actor.steps += 1
            actor.cost += self.maze.cost(actor.pos)

    def update(self, dt: float, direction: Cell | None = None):
        if self.paused or self.outcome:
            return
        if self.lab:
            self.replay = min(len(self.search.visited), self.replay + dt * self.speed)
            return
        self.hint_time = max(0.0, self.hint_time - dt)
        if self.player.target is None and direction:
            r, c = self.player.pos
            self._begin(self.player, (r + direction[0], c + direction[1]), STEP_TIME)
            if self.player.target:
                self.started = True
        if not self.started:
            return

        # Stop at each arrival so both racers share the same clock even on slow frames.
        while dt > 0 and not self.outcome:
            if self.race and self.bot.target is None:
                self._begin(self.bot, self.search.path[self.bot.steps + 1], self.level.bot_seconds)
            delta = min(dt, self.remaining)
            for actor in (self.player, self.bot):
                if actor.target:
                    delta = min(delta, actor.duration - actor.progress)
            self.elapsed += delta
            dt -= delta
            self._advance(self.player, delta)
            self._advance(self.bot, delta)
            if self.player.pos == self.maze.goal:
                self.outcome = "You escaped!"
            elif self.bot.pos == self.maze.goal:
                self.outcome = "Rival wins"
            elif self.remaining <= 1e-10:
                self.outcome = "Time is up"

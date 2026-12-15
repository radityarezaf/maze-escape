from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from src.game import ALGORITHMS, Config, Game, STEP_TIME
from src.storage import record


def direction(a, b):
    return b[0] - a[0], b[1] - a[1]


def walk(game):
    for dest in game.results["A*"].path[1:]:
        game.update(STEP_TIME * game.maze.cost(dest), direction(game.player.pos, dest))


class GameTests(TestCase):
    def test_no_start_until_legal_move(self):
        game = Game(Config(), 202700)
        game.update(100, (-1, 0))
        self.assertFalse(game.started)
        self.assertEqual(game.elapsed, 0)
        self.assertEqual(game.player.pos, game.maze.start)

    def test_pause_hint_and_restart(self):
        game = Game(Config(), 1)
        game.hint()
        game.hint()
        self.assertEqual(game.hints, game.level.hints - 1)
        self.assertEqual(len(game.hint_path), 6)
        game.update(0.05, direction(*game.search.path[:2]))
        self.assertNotEqual(game.player.location, game.player.pos)
        game.paused = True
        game.update(200)
        self.assertEqual(game.elapsed, 0.05)
        self.assertTrue(game.hint_time)
        game.paused = False
        game.update(200)
        self.assertEqual(game.outcome, "Time is up")
        self.assertEqual(game.score, 0)
        game.reset()
        self.assertEqual(game.hints, game.level.hints)
        self.assertEqual(game.player.steps, 0)
        self.assertIsNone(game.outcome)

    def test_hints_and_score(self):
        game = Game(Config(), 14)
        walk(game)
        self.assertEqual(game.outcome, "You escaped!")
        self.assertEqual(game.stars, 3)
        score = game.score
        game.reset()
        game.hint()
        walk(game)
        self.assertEqual(game.score, score - 50)
        self.assertEqual(game.stars, 2)
        expert = Game(Config(difficulty="Expert"), 14)
        expert.hint()
        self.assertFalse(expert.hint_path)

    def test_race_for_all_algorithms(self):
        for name in ALGORITHMS:
            game = Game(Config(mode="Race", algorithm=name, difficulty="Easy"), 123)
            walk(game)
            self.assertEqual(game.outcome, "You escaped!")
            self.assertEqual(game.player.cost, game.optimal)
            game.reset()
            game.update(200, direction(*game.search.path[:2]))
            self.assertEqual(game.outcome, "Rival wins")
            self.assertEqual(game.bot.pos, game.maze.goal)
            self.assertAlmostEqual(game.elapsed, game.search.cost * game.level.bot_seconds)

    def test_lab_playback(self):
        game = Game(Config(mode="Algorithm Lab"), 9)
        game.update(0.5)
        self.assertEqual(game.replay, game.speed / 2)
        game.paused = True
        game.update(10)
        self.assertFalse(game.finished)
        game.paused = False
        game.update(100)
        self.assertTrue(game.finished)
        self.assertEqual(game.elapsed, 0)

    def test_local_record(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "scores.json"
            path.write_text("broken", encoding="utf-8")
            self.assertEqual(record("classic", 80, path), 80)
            self.assertEqual(record("race", 90, path), 90)
            self.assertEqual(record("classic", 60, path), 80)
            self.assertIsNone(record("broken", 70, path / "invalid"))

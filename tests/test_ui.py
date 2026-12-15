import os
import runpy
from unittest import TestCase
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame as pg

from src.main import App, MOVES, logical
from src.ui import SIZE, font


class InterfaceTests(TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        pg.display.set_mode(SIZE)

    @classmethod
    def tearDownClass(cls):
        font.cache_clear()
        pg.quit()

    def setUp(self):
        self.app = App(202700)

    def click(self, action):
        app = self.app
        canvas = app.ui.draw(app, (-1, -1))
        self.assertEqual(canvas.get_size(), SIZE)
        rect = next(r for r, a in app.ui.buttons if a == action)
        app.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), rect.center)

    def test_menu_lab_and_return(self):
        app = self.app
        app.key(pg.K_RIGHT)
        self.click(("change", 1, 1))
        self.assertEqual(app.game.config.difficulty, "Hard")
        self.click("start")
        self.assertTrue(app.game.lab)
        for i in range(4):
            self.click(("algorithm", i))
            app.key(pg.K_SPACE)
            app.update(1)
            self.assertEqual(app.game.replay, 1)
            self.click(("speed", 1))
            self.click("pause")
            app.update(60)
            self.assertTrue(app.game.finished)
        self.click("menu")
        self.assertTrue(app.menu)

    def test_race_and_pause(self):
        app = self.app
        self.click(("mode", 2))
        self.click("start")
        self.click("hint")
        app.event(pg.event.Event(pg.WINDOWFOCUSLOST))
        self.assertTrue(app.game.paused)
        self.click("pause")
        app.key(pg.K_r)
        self.assertEqual(app.game.hints, 3)
        self.click("menu")

    @patch("src.main.record", return_value=999)
    def test_play_to_result_and_restart(self, save):
        app = self.app
        app.key(pg.K_RETURN)
        game = app.game
        for a, b in zip(game.search.path, game.search.path[1:]):
            key = next(k for k, d in MOVES.items() if d == (b[0] - a[0], b[1] - a[1]))
            app.event(pg.event.Event(pg.KEYDOWN, key=key))
            app.event(pg.event.Event(pg.KEYUP, key=key))
            app.update(0.5)
        self.assertEqual(game.outcome, "You escaped!")
        app.update(1)
        save.assert_called_once_with(game.config.key, game.score)
        self.click("reset")
        self.assertIsNone(game.outcome)
        self.assertEqual(game.seed, 202700)

    def test_mouse_coordinates_with_letterboxing(self):
        self.assertEqual(logical((300, 220), pg.Rect(20, 40, 560, 360)), (560, 360))


class LauncherTests(TestCase):
    @patch("sys.argv", ["mazeescape.py", "--seed", "202700"])
    def test_launch_play_pause_and_quit(self):
        frames = [[pg.event.Event(pg.KEYDOWN, key=key)]
                  for key in (pg.K_RETURN, pg.K_DOWN, pg.K_p, pg.K_r, pg.K_ESCAPE)]
        frames.append([pg.event.Event(pg.QUIT)])
        with patch("pygame.event.get", side_effect=frames):
            runpy.run_path("mazeescape.py", run_name="__main__")
        self.assertFalse(pg.get_init())

"""Pygame event loop, menu actions and keyboard controls."""
from argparse import ArgumentParser
from dataclasses import replace
from random import randrange

import pygame as pg

from .algorithms import ALGORITHMS
from .board import Board, INK
from .game import Config, Game, LEVELS, MODES, SPEEDS
from .maze import GENERATORS
from .storage import record
from .ui import SIZE, UI

FIELDS = (
    ("mode", MODES),
    ("difficulty", tuple(LEVELS)),
    ("generator", GENERATORS),
    ("terrain", ("Weighted", "Uniform")),
    ("algorithm", ALGORITHMS),
)
MOVES = {
    pg.K_UP: (-1, 0), pg.K_DOWN: (1, 0), pg.K_LEFT: (0, -1), pg.K_RIGHT: (0, 1),
    pg.K_w: (-1, 0), pg.K_s: (1, 0), pg.K_a: (0, -1), pg.K_d: (0, 1),
}


class App:
    def __init__(self, seed=None):
        self.ui = UI()
        self.running = True
        self.menu = True
        self.focus = 0
        self.held = []
        self.pending = None
        self.load(Config(), seed)

    def load(self, config, seed=None):
        self.game = Game(config, randrange(1_000_000) if seed is None else seed)
        self.board = Board(self.game.maze)
        self.best = None
        self.clear_keys()

    def clear_keys(self):
        self.held.clear()
        self.pending = None

    def act(self, action):
        game = self.game
        if action != "hint":
            self.clear_keys()
        self.ui.buttons.clear()
        if action == "menu":
            self.menu = True
            self.focus = 0
            self.load(replace(game.config, algorithm=game.algorithm), game.seed)
        elif action == "start":
            self.menu = False
            game.reset()
        elif action == "new":
            self.load(replace(game.config, algorithm=game.algorithm))
        elif action == "reset":
            game.reset()
        elif action == "hint":
            game.hint()
        elif action == "pause":
            if game.lab and game.finished:
                game.reset()
            else:
                game.paused = not game.paused
        elif action[0] == "mode":
            self.focus = 0
            self.load(replace(game.config, mode=MODES[action[1]]), game.seed)
        elif action[0] == "change":
            _, index, delta = action
            name, choices = FIELDS[index]
            value = choices[(choices.index(getattr(game.config, name)) + delta) % len(choices)]
            self.focus = index
            self.load(replace(game.config, **{name: value}), game.seed)
        elif action[0] == "algorithm":
            game.algorithm = ALGORITHMS[action[1]]
            game.reset()
        elif action[0] == "speed":
            game.speed_index = max(0, min(len(SPEEDS) - 1, game.speed_index + action[1]))

    def key(self, key):
        game = self.game
        if key == pg.K_ESCAPE:
            if self.menu:
                self.running = False
            else:
                self.act("menu")
        elif key == pg.K_n:
            self.act("new")
        elif self.menu:
            if key == pg.K_RETURN:
                self.act("start")
            elif key in (pg.K_DOWN, pg.K_UP, pg.K_TAB):
                count = 4 if game.config.mode == "Classic" else 5
                self.focus = (self.focus + (-1 if key == pg.K_UP else 1)) % count
            elif key in (pg.K_LEFT, pg.K_RIGHT):
                self.act(("change", self.focus, 1 if key == pg.K_RIGHT else -1))
        elif key == pg.K_r:
            self.act("reset")
        elif game.outcome:
            if key == pg.K_RETURN:
                self.act("new")
        elif key == pg.K_p:
            self.act("pause")
        elif game.lab:
            if pg.K_1 <= key <= pg.K_4:
                self.act(("algorithm", key - pg.K_1))
            elif key in (pg.K_LEFT, pg.K_RIGHT):
                self.act(("speed", 1 if key == pg.K_RIGHT else -1))
            elif key == pg.K_SPACE and not game.finished:
                game.paused = True
                game.replay = int(game.replay) + 1
        elif not game.paused:
            if key in MOVES and key not in self.held:
                self.held.append(key)
                self.pending = MOVES[key]
            elif key == pg.K_h:
                game.hint()

    def event(self, event, mouse=None):
        if event.type == pg.QUIT:
            self.running = False
        elif event.type == pg.WINDOWFOCUSLOST:
            self.clear_keys()
            if not self.menu and not self.game.outcome:
                self.game.paused = True
        elif event.type == pg.KEYDOWN:
            self.key(event.key)
        elif event.type == pg.KEYUP and event.key in self.held:
            self.held.remove(event.key)
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in self.ui.buttons:
                if rect.collidepoint(mouse):
                    self.act(action)
                    break

    def update(self, dt):
        if self.menu or self.game.outcome:
            return
        direction = None
        if self.game.player.target is None:
            direction = self.pending or (MOVES[self.held[-1]] if self.held else None)
            self.pending = None
        self.game.update(dt, direction)
        if self.game.stars:
            self.best = record(self.game.config.key, self.game.score)


def logical(pos, area):
    return ((pos[0] - area.x) * SIZE[0] // area.width,
            (pos[1] - area.y) * SIZE[1] // area.height)


def main():
    parser = ArgumentParser(description="Maze Escape")
    parser.add_argument("--seed", type=int, help="initial maze number (0-999999)")
    seed = parser.parse_args().seed
    if seed is not None and not 0 <= seed <= 999999:
        parser.error("Choose a seed from 0 to 999999.")
    pg.init()
    try:
        window = pg.display.set_mode(SIZE, pg.RESIZABLE)
        pg.display.set_caption("Maze Escape")
        clock = pg.time.Clock()
        app = App(seed)
        while app.running:
            dt = clock.tick(60) / 1000
            area = pg.Rect((0, 0), SIZE).fit(window.get_rect())
            area.width = max(1, area.width)
            area.height = max(1, area.height)
            for event in pg.event.get():
                pos = logical(event.pos, area) if event.type == pg.MOUSEBUTTONDOWN else None
                app.event(event, pos)
            app.update(dt)
            canvas = app.ui.draw(app, logical(pg.mouse.get_pos(), area))
            window.fill(INK)
            if area.size != SIZE:
                canvas = pg.transform.smoothscale(canvas, area.size)
            window.blit(canvas, area)
            pg.display.flip()
    finally:
        pg.quit()

"""All coordinates are in the logical 1120 x 720 canvas."""
from functools import lru_cache
from math import ceil
from pathlib import Path

import pygame as pg

from . import __version__
from .algorithms import ALGORITHMS
from .board import BLUE, FLOOR, FRAME, INK, LIME, MUD, ORANGE, SAND, VIOLET
from .game import LEVELS, MODES

SIZE = (1120, 720)
TEXT = "#F3F7F2"
MUTED = "#B6CCD5"
PANEL = "#192E3A"
ACTIVE = "#2D4856"
X = 660
WIDTH = 428


@lru_cache(None)
def font(size, bold=False, mono=False):
    faces = "consolas,dejavusansmono,monospace" if mono else "segoeui,dejavusans,arial"
    if not mono and not bold:
        # Pygame sometimes selects Segoe UI Light instead of the regular face.
        face = pg.font.match_font("segoeui")
        if face and Path(face).with_name("segoeui.ttf").exists():
            return pg.font.Font(str(Path(face).with_name("segoeui.ttf")), size)
    return pg.font.SysFont(faces, size, bold=bold)


class UI:
    def __init__(self):
        self.surface = pg.Surface(SIZE)
        self.buttons = []
        self.mouse = (-1, -1)

    def label(self, value, x, y, size=18, color=TEXT, bold=False, align="left", mono=False):
        text = font(size, bold, mono).render(str(value), True, color)
        rect = text.get_rect(centery=y)
        setattr(rect, align, x)
        self.surface.blit(text, rect)

    def box(self, rect, color=PANEL, radius=10):
        pg.draw.rect(self.surface, color, rect, border_radius=radius)

    def button(self, action, rect, title, primary=False, selected=False, size=17):
        rect = pg.Rect(rect)
        self.buttons.append((rect, action))
        hover = rect.collidepoint(self.mouse)
        fill = ("#D1FF8B" if hover else LIME) if primary else (ACTIVE if hover or selected else FRAME)
        self.box(rect, fill, 9)
        if selected and not primary:
            pg.draw.rect(self.surface, LIME, rect, 1, border_radius=9)
        color = INK if primary else (LIME if selected else TEXT)
        if title in ("<", ">"):
            x, y = rect.center
            dx = 4 if title == "<" else -4
            pg.draw.lines(self.surface, color, False, [(x + dx, y - 7), (x - dx, y), (x + dx, y + 7)], 3)
        else:
            self.label(title, rect.centerx, rect.centery, size, color, True, "centerx")

    def bar(self, x, y, width, portion, color):
        self.box((x, y, width, 8), FRAME, 4)
        if portion > 0:
            self.box((x, y, round(width * min(1, portion)), 8), color, 4)

    def header(self, game, menu):
        self.box((32, 22, 36, 36), LIME, 8)
        pg.draw.lines(self.surface, INK, False,
                      [(39, 51), (39, 30), (60, 30), (60, 50), (49, 50), (49, 40)], 4)
        self.label("MAZE ESCAPE", 81, 39, 25, TEXT, True)
        self.label("v" + __version__, 276, 41, 16, MUTED, mono=True)
        self.label(f"SEED  {game.seed:06}", 736 if menu else 578, 40, 16, MUTED, mono=True)
        self.button("new", (908 if menu else 750, 20, 180, 40), "New maze   [N]")
        if not menu:
            self.button("menu", (942, 20, 146, 40), "Menu   [Esc]")

    def legend(self, game, menu):
        items = [(LIME, "Start" if game.lab or menu else "You"), (ORANGE, "Exit"), (FLOOR, "Floor  1")]
        if game.config.terrain == "Weighted":
            items += [(SAND, "Sand  2"), (MUD, "Mud  4")]
        if game.lab:
            items.append((BLUE, "Visited"))
        if game.race:
            items.append((VIOLET, "Rival"))
        for i, (color, name) in enumerate(items):
            x = 36 + i * (590 // len(items))
            self.box((x, 691, 12, 12), color, 3)
            self.label(name, x + 18, 697, 14, MUTED)

    def selector(self, field, value, y, focus, index):
        if focus == index:
            self.box((X, y - 28, WIDTH, 56), PANEL)
        self.label(field, X + 14, y, 17, LIME if focus == index else MUTED, True)
        self.button(("change", index, -1), (X + 155, y - 19, 38, 38), "<")
        self.label(value, X + 285, y, 17, TEXT, True, "centerx")
        self.button(("change", index, 1), (X + 376, y - 19, 38, 38), ">")

    def setup(self, game, focus):
        config = game.config
        self.label("Choose a mode", X, 103, 32, TEXT, True)
        for i, (offset, width) in enumerate(((0, 122), (130, 187), (325, 103))):
            self.button(("mode", i), (X + offset, 145, width, 48), MODES[i],
                        selected=config.mode == MODES[i])
        description = {
            "Classic": "Find the exit before time runs out.",
            "Algorithm Lab": "Watch four searches on the same maze.",
            "Race": "Reach the flag before your rival does.",
        }
        self.label(description[config.mode], X, 220, 17, MUTED)
        for i, (field, value) in enumerate([
            ("Difficulty", config.difficulty), ("Generator", config.generator),
            ("Terrain", config.terrain), ("Rival" if game.race else "Search", config.algorithm),
        ], 1):
            if i < 4 or config.mode != "Classic":
                self.selector(field, value, 216 + 62 * i, focus, i)
        if focus == 0:
            self.box((X, 131, 34, 4), LIME, 2)
        size = game.level.size
        info = f"{size} x {size}    /    "
        info += "4 algorithms" if game.lab else f"{game.limit}s    /    {game.hints} hints"
        self.label(info, X, 522, 18, LIME, True, mono=True)
        self.label("Tile costs affect travel time." if config.terrain == "Weighted"
                   else "Every tile costs one step.", X, 554, 17, MUTED)
        self.button("start", (X, 604, WIDTH, 68), "Open lab    [Enter]" if game.lab
                    else "Start game    [Enter]", True, size=21)
        self.label("Arrow keys to configure   /   Click to select", X, 697, 15, MUTED)

    def game_panel(self, game):
        self.label(game.config.mode, X, 106, 32, TEXT, True)
        self.label(f"{game.config.difficulty}   /   {game.config.generator}   /   {game.config.terrain}",
                   X, 148, 17, MUTED)
        self.box((X, 184, WIDTH, 160))
        self.label("TIME LEFT", X + 22, 210, 15, MUTED, True, mono=True)
        mins, sec = divmod(ceil(game.remaining), 60)
        color = ORANGE if game.remaining <= 10 else LIME
        self.label(f"{mins:02}:{sec:02}", X + 18, 266, 62, color, True, mono=True)
        for i, (name, value) in enumerate([("Steps", game.player.steps), ("Cost", game.player.cost)]):
            self.label(name, X + 252, 232 + i * 42, 17, MUTED)
            self.label(value, X + 406, 232 + i * 42, 22, TEXT, True, "right", True)
        self.bar(X + 22, 315, WIDTH - 44, game.remaining / game.limit, color)
        if game.race:
            self.label(game.algorithm + " rival", X, 383, 19, VIOLET, True)
            fraction = game.bot.steps / game.search.steps
            self.label(f"{int(fraction * 100)}%", X + WIDTH, 383, 17, MUTED, align="right")
            self.bar(X, 412, WIDTH, fraction, VIOLET)
        else:
            self.label("Move with WASD or arrow keys", X, 385, 19, TEXT, True)
            self.label("Sand takes twice as long, mud four times." if game.config.terrain == "Weighted"
                       else "Hold a direction to keep moving.", X, 420, 17, MUTED)
        if not game.started:
            message = "Move to start the race." if game.race else "Your first move starts the timer."
        else:
            message = "WASD / Arrows to move" if game.race else "Each hint costs 50 points."
        self.label(message, X, 479, 17, LIME)
        if game.hints:
            self.button("hint", (X, 524, WIDTH, 56), f"Show hint   [H]     /     {game.hints} left")
        else:
            self.label("No hints available", X, 552, 17, MUTED)
        self.controls(game)

    def controls(self, game):
        title = "Resume" if game.paused else "Pause"
        if game.lab and game.finished:
            title = "Replay"
        self.button("pause", (X, 608, 208, 64), title + "   [P]", True)
        self.button("reset", (X + 220, 608, 208, 64), "Restart   [R]")

    def lab_panel(self, game):
        self.label("Algorithm Lab", X, 103, 32, TEXT, True)
        self.label("Select a search to replay it   /   Keys 1 - 4", X, 147, 16, MUTED)
        for dx, name in zip((15, 163, 244, 314, 412), ("Search", "Seen", "Steps", "Cost", "ms")):
            self.label(name, X + dx, 194, 15, MUTED, True, "left" if dx == 15 else "right")
        for i, (name, result) in enumerate(game.results.items()):
            y = 234 + 49 * i
            self.button(("algorithm", i), (X, y - 21, WIDTH, 42), "", selected=name == game.algorithm)
            self.label(name, X + 15, y, 17, LIME if name == game.algorithm else TEXT, True)
            values = (len(result.visited), result.steps, result.cost, f"{result.milliseconds:.3f}")
            for dx, value in zip((163, 244, 314, 412), values):
                self.label(value, X + dx, y, 17, TEXT, align="right", mono=True)
        total = len(game.search.visited)
        status = "Path found" if game.finished else "Visiting"
        self.label(f"{status}   {int(game.replay)} / {total}", X, 443, 18, BLUE, True)
        self.bar(X, 469, WIDTH, game.replay / total, BLUE)
        self.button(("speed", -1), (X, 501, 46, 42), "<")
        self.label(f"{game.speed} nodes / sec", X + 214, 522, 18, TEXT, True, "centerx")
        self.button(("speed", 1), (X + 382, 501, 46, 42), ">")
        self.label("Left / Right   Speed       Space   Step forward", X, 572, 16, MUTED)
        self.controls(game)

    def overlay(self, game, best):
        shade = pg.Surface(SIZE, pg.SRCALPHA)
        shade.fill((4, 13, 20, 196))
        self.surface.blit(shade, (0, 0))
        self.buttons.clear()
        self.box((310, 146, 500, 428), PANEL, 20)
        self.label(game.outcome or "Paused", 560, 210, 38, LIME, True, "centerx")
        if game.outcome:
            info = f"{game.player.steps} steps    /    {game.player.cost} cost    /    {game.elapsed:.1f}s"
            self.label(info, 560, 268, 18, TEXT, align="centerx")
            if game.stars:
                record = f"Best {best}" if best is not None else "Unsaved"
                info = f"{game.stars} / 3 stars    +{game.score} pts    {record}"
            else:
                info = f"Best route cost   {game.optimal}"
            self.label(info, 560, 312, 19, MUTED, True, "centerx")
        else:
            self.label("The clock and your rival are frozen." if game.race else "The clock is frozen.",
                       560, 281, 18, MUTED, align="centerx")
        self.button("new" if game.outcome else "pause", (350, 367, 420, 64),
                    "Next maze   [Enter]" if game.outcome else "Resume   [P]", True)
        self.button("reset", (350, 456, 204, 56), "Restart   [R]")
        self.button("menu", (566, 456, 204, 56), "Menu   [Esc]")

    def draw(self, app, mouse):
        self.mouse = mouse
        self.buttons.clear()
        self.surface.fill(INK)
        game = app.game
        self.header(game, app.menu)
        app.board.draw(self.surface, game, app.menu)
        self.legend(game, app.menu)
        if app.menu:
            self.setup(game, app.focus)
        elif game.lab:
            self.lab_panel(game)
        else:
            self.game_panel(game)
        if not app.menu and (game.outcome or (game.paused and not game.lab)):
            self.overlay(game, app.best)
        return self.surface

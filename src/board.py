"""Cached maze artwork and lightweight overlays for play and search replay."""
import pygame as pg

INK = "#10202B"
FRAME = "#263B48"
WALL = "#193340"
FLOOR = "#DFEAE6"
SAND = "#FFD38B"
MUD = "#E58E68"
LIME = "#B8F45A"
VIOLET = "#AA8CFF"
BLUE = "#79C4FF"
ORANGE = "#FF714A"
ROUTE = "#00816C"
BOARD = pg.Rect(32, 80, 592, 592)


def draw_actor(surface, center, unit, bot=False):
    x, y = center
    radius = max(5, round(unit * 0.44))
    border = max(2, unit // 10)
    if bot:
        points = [(x, y - radius), (x + radius, y), (x, y + radius), (x - radius, y)]
        pg.draw.polygon(surface, VIOLET, points)
        pg.draw.polygon(surface, INK, points, border)
    else:
        pg.draw.circle(surface, INK, center, radius + 1)
        pg.draw.circle(surface, LIME, center, radius + 1 - border)
        for offset in (-1, 1):
            ex = x + offset * max(2, radius // 3)
            pg.draw.line(surface, INK, (ex, y - radius // 4), (ex, y + 1), max(1, radius // 5))


def draw_flag(surface, center, unit):
    x, y = center
    radius = max(5, round(unit * 0.44))
    pg.draw.circle(surface, INK, center, radius + 1)
    pg.draw.circle(surface, ORANGE, center, radius - 1)
    x -= radius // 3
    h = radius // 2
    pg.draw.line(surface, INK, (x, y - h), (x, y + h), max(1, radius // 6))
    pg.draw.polygon(surface, INK, [(x, y - h), (x + h + 1, y - h // 2), (x, y + 1)])


class Board:
    def __init__(self, maze):
        n = len(maze.grid)
        self.unit = u = (BOARD.width - 16) // n
        self.x = BOARD.centerx - (u * n) // 2
        self.y = BOARD.centery - (u * n) // 2
        self.base = pg.Surface(BOARD.size)
        self.base.fill(INK)
        pg.draw.rect(self.base, WALL, self.base.get_rect(), border_radius=16)
        pg.draw.rect(self.base, FRAME, self.base.get_rect(), 2, border_radius=16)
        for r, row in enumerate(maze.grid):
            for c, cost in enumerate(row):
                rect = pg.Rect(self.x - BOARD.x + c * u, self.y - BOARD.y + r * u, u, u)
                if not cost:
                    pg.draw.circle(self.base, "#2A4855", rect.center, max(1, u // 20))
                    continue
                pg.draw.rect(self.base, {1: FLOOR, 2: SAND, 4: MUD}[cost], rect)
                if not maze.cost((r - 1, c)):
                    pg.draw.line(self.base, "#869E9B", rect.topleft, (rect.right - 1, rect.y), 2)
                if cost > 1:
                    for i in range(cost):
                        dx = (-1 if i % 2 else 1) * u // 7
                        dy = (i // 2 * 2 - 1) * u // 7 if cost == 4 else 0
                        pg.draw.circle(self.base, "#93512E", (rect.centerx + dx, rect.centery + dy),
                                       max(1, u // 15))

    def center(self, pos):
        r, c = pos
        return (round(self.x + c * self.unit) + self.unit // 2,
                round(self.y + r * self.unit) + self.unit // 2)

    def draw(self, surface, game, preview=False):
        surface.blit(self.base, BOARD)
        u = self.unit
        path = ()
        if not preview and game.lab:
            visited = game.search.visited[:int(game.replay)]
            for cell in visited:
                pg.draw.circle(surface, "#5198C6", self.center(cell), max(2, u // 5))
            if game.finished:
                path = game.search.path
            elif visited:
                pg.draw.circle(surface, INK, self.center(visited[-1]), max(4, u // 3))
                pg.draw.circle(surface, BLUE, self.center(visited[-1]), max(2, u // 4))
        elif game.hint_time:
            path = game.hint_path
        if len(path) > 1:
            points = [self.center(pos) for pos in path]
            pg.draw.lines(surface, ROUTE, False, points, max(3, u // 4))
            for point in points:
                pg.draw.circle(surface, ROUTE, point, max(2, u // 8))
        draw_flag(surface, self.center(game.maze.goal), u)
        player = self.center(game.player.location)
        if game.race and game.started:
            bot = self.center(game.bot.location)
            if abs(bot[0] - player[0]) + abs(bot[1] - player[1]) < u:
                bot = bot[0] + u // 3, bot[1] - u // 3
            draw_actor(surface, bot, u, True)
        draw_actor(surface, player, u)

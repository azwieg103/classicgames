"""Rodent's Revenge — an original re-creation of the cat-trapping puzzle.

The mouse pushes blocks. A cat with no open side turns into cheese. Yarn
tangles a cat. Traps cost a life. Levels, score, and lives are tracked.
Sprites are drawn in code.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from ..theme import (
    BG,
    BG_CODE,
    BORDER,
    CHROME_H,
    GOLD,
    HEIGHT,
    MARK_GREEN,
    MUTED,
    PRIMARY,
    TEXT,
    WIDTH,
    draw_chrome,
    draw_panel,
    font,
)

DIRS = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}

LEVELS = [
    {
        "name": "First pocket",
        "cat_every": 99,
        "rows": [
            "#######",
            "#M..B.#",
            "##.B.C#",
            "####.##",
            "#######",
        ],
    },
    {
        "name": "Yarn in the hall",
        "cat_every": 2,
        "rows": [
            "##########",
            "#M..Y....#",
            "#..BB..C.#",
            "#....##..#",
            "#........#",
            "##########",
        ],
    },
    {
        "name": "Spring the trap",
        "cat_every": 2,
        "rows": [
            "###########",
            "#M..T.....#",
            "#.BB..C...#",
            "#....##.Y.#",
            "#.........#",
            "###########",
        ],
    },
    {
        "name": "Two hunters",
        "cat_every": 2,
        "rows": [
            "############",
            "#M..B....C.#",
            "#....BB....#",
            "#..Y....C..#",
            "#..........#",
            "#....##....#",
            "############",
        ],
    },
    {
        "name": "Corner the pair",
        "cat_every": 3,
        "rows": [
            "############",
            "#M.........#",
            "#.BBB......#",
            "#....#..C..#",
            "#....#.....#",
            "#..Y....C..#",
            "#..........#",
            "############",
        ],
    },
    {
        "name": "Full pantry",
        "cat_every": 2,
        "rows": [
            "#############",
            "#M..B...T...#",
            "#....BB.....#",
            "#..C....Y.C.#",
            "#....##.....#",
            "#.B......B..#",
            "#...........#",
            "#############",
        ],
    },
]


@dataclass
class Cat:
    r: int
    c: int
    tangle: int = 0


class Rodent:
    name = "rodent"

    def __init__(self):
        from ..settings import load

        prefs = load("rodent", {"level": 0, "speed": "normal"})
        self.level_index = int(prefs.get("level", 0) or 0)
        self.speed = prefs.get("speed", "normal")
        if self.speed not in ("slow", "normal", "fast"):
            self.speed = "normal"
        self.score = 0
        self.lives = 3
        self.phase = "play"
        self.load_level(self.level_index)
        from ..classicui import MenuBar
        self.menu = MenuBar([
            ("Game", [
                ("new", "New game"),
                ("restart", "Restart level"),
                (None, None),
                ("speed-slow", "Speed: slow"),
                ("speed-normal", "Speed: normal"),
                ("speed-fast", "Speed: fast"),
                (None, None),
                ("exit", "Exit"),
            ]),
            ("Help", [("how", "How to play"), ("about", "About")]),
        ])

    def load_level(self, index: int) -> None:
        self.level_index = index % len(LEVELS)
        spec = LEVELS[self.level_index]
        scale = {"slow": 2, "normal": 1, "fast": 1}[getattr(self, "speed", "normal")]
        self.cat_every = spec["cat_every"] * scale if self.speed != "fast" else max(1, spec["cat_every"] // 2)
        self.name_level = spec["name"]
        self.grid = [list(row) for row in spec["rows"]]
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.cats: list[Cat] = []
        self.mouse = (1, 1)
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == "M":
                    self.mouse = (r, c)
                    self.grid[r][c] = "."
                elif self.grid[r][c] == "C":
                    self.cats.append(Cat(r, c))
                    self.grid[r][c] = "."
        self.turns = 0
        self.phase = "play"
        self.note = "Push blocks. Trap every cat, then eat the cheese."
        self._persist()

    def _persist(self) -> None:
        from ..settings import save

        save("rodent", {"level": self.level_index, "speed": self.speed})

    def inside(self, r, c) -> bool:
        return 0 <= r < self.rows and 0 <= c < self.cols

    def cat_at(self, r, c):
        for cat in self.cats:
            if cat.r == r and cat.c == c:
                return cat
        return None

    def blocked(self, r, c, ignore=None) -> bool:
        if not self.inside(r, c):
            return True
        if self.grid[r][c] in ("#", "B"):
            return True
        other = self.cat_at(r, c)
        if other is not None and other is not ignore:
            return True
        return False

    def is_trapped(self, cat: Cat) -> bool:
        for dr, dc in DIRS.values():
            rr, cc = cat.r + dr, cat.c + dc
            if not self.blocked(rr, cc, ignore=cat):
                return False
        return True

    def trap_cats(self) -> None:
        for cat in list(self.cats):
            if self.is_trapped(cat):
                self.cats.remove(cat)
                if self.grid[cat.r][cat.c] == ".":
                    self.grid[cat.r][cat.c] = "+"
                self.score += 100
                self.note = "A cat is walled in and turns to cheese."

    def next_step(self, start, goal):
        from collections import deque

        queue = deque([start])
        prev = {start: None}
        while queue:
            r, c = queue.popleft()
            if (r, c) == goal:
                break
            for dr, dc in DIRS.values():
                rr, cc = r + dr, c + dc
                if (rr, cc) in prev:
                    continue
                if (rr, cc) != goal and self.blocked(rr, cc):
                    continue
                if not self.inside(rr, cc) or self.grid[rr][cc] == "#":
                    continue
                prev[(rr, cc)] = (r, c)
                queue.append((rr, cc))
        if goal not in prev:
            return None
        step = goal
        while prev[step] is not None and prev[step] != start:
            step = prev[step]
        return step if prev[step] == start else None

    def move_cats(self) -> None:
        if self.cat_every <= 0 or self.turns % self.cat_every != 0:
            return
        for cat in self.cats:
            if cat.tangle:
                cat.tangle -= 1
                continue
            step = self.next_step((cat.r, cat.c), self.mouse)
            if step is None:
                continue
            r, c = step
            if self.grid[r][c] == "Y":
                self.grid[r][c] = "."
                cat.tangle = 3
                self.note = "The yarn tangles a cat."
            cat.r, cat.c = r, c

    def lose_life(self) -> None:
        self.lives -= 1
        if self.lives <= 0:
            self.phase = "over"
            self.note = "The cats caught the mouse."
        else:
            score = self.score
            lives = self.lives
            index = self.level_index
            self.load_level(index)
            self.score = score
            self.lives = lives
            self.note = "A life lost. This pantry resets."

    def check_win(self) -> None:
        if self.cats:
            return
        if any("+" in row for row in self.grid):
            return
        self.score += 200
        if self.level_index + 1 >= len(LEVELS):
            self.phase = "cleared"
            self.note = "Every pantry is quiet."
        else:
            self.phase = "clear"
            self.note = "Pantry clear. Press Space for the next one."

    def move(self, direction: str) -> None:
        if self.phase != "play":
            return
        dr, dc = DIRS[direction]
        r, c = self.mouse
        nr, nc = r + dr, c + dc
        if not self.inside(nr, nc) or self.grid[nr][nc] == "#":
            return
        if self.cat_at(nr, nc):
            return
        cell = self.grid[nr][nc]
        if cell in ("B", "Y"):
            br, bc = nr + dr, nc + dc
            if not self.inside(br, bc) or self.cat_at(br, bc):
                return
            dest = self.grid[br][bc]
            if dest == "T" and cell == "B":
                self.grid[br][bc] = "."
                dest = "."
                self.note = "The block springs the trap."
            if dest not in (".",):
                return
            self.grid[nr][nc] = "."
            self.grid[br][bc] = cell
        elif cell == "T":
            self.mouse = (nr, nc)
            self.turns += 1
            self.note = "The trap snaps."
            self.lose_life()
            return
        self.mouse = (nr, nc)
        if self.grid[nr][nc] == "+":
            self.grid[nr][nc] = "."
            self.score += 50
            self.note = "Cheese tucked away."
        elif cell not in ("B", "Y"):
            self.grid[nr][nc] = "."
        self.turns += 1
        self.move_cats()
        self.trap_cats()
        if self.phase != "play":
            return
        if self.cat_at(*self.mouse):
            self.lose_life()
            return
        self.check_win()

    def _menu(self, action):
        if action == "exit":
            return "back"
        if action == "new":
            self.score = 0
            self.lives = 3
            self.load_level(0)
        elif action == "restart":
            score, lives = self.score, self.lives
            self.load_level(self.level_index)
            self.score, self.lives = score, lives
        elif action.startswith("speed-"):
            self.speed = action.split("-", 1)[1]
            self.load_level(self.level_index)
        elif action == "how":
            self.menu.open_modal("How to play", [
                ("noop", "Arrows push one block"),
                ("noop", "Trap a cat, then eat the cheese"),
                ("close", "Close"),
            ])
        elif action == "about":
            self.menu.open_modal("About", [("close", "Zwiegnet cat-and-block puzzle. Close")])
        return None

    def handle(self, event):
        action = self.menu.handle(event)
        if action == "menu":
            return None
        if action and action != "noop":
            result = self._menu(action)
            if result:
                return result
            return None
        if event.type != pygame.KEYDOWN:
            return None
        if event.key == pygame.K_ESCAPE and self.menu.modal is None:
            return "back"
        if event.key == pygame.K_v:
            order = ("slow", "normal", "fast")
            self.speed = order[(order.index(self.speed) + 1) % 3]
            self.load_level(self.level_index)
            self.note = f"Speed is {self.speed}."
            return None
        if event.key == pygame.K_r:
            score, lives = self.score, self.lives
            self.load_level(self.level_index)
            self.score, self.lives = score, lives
            return None
        if event.key == pygame.K_SPACE and self.phase == "clear":
            self.load_level(self.level_index + 1)
            return None
        if event.key == pygame.K_SPACE and self.phase in ("over", "cleared"):
            self.score = 0
            self.lives = 3
            self.load_level(0)
            return None
        arrows = {
            pygame.K_UP: "up",
            pygame.K_DOWN: "down",
            pygame.K_LEFT: "left",
            pygame.K_RIGHT: "right",
            pygame.K_w: "up",
            pygame.K_s: "down",
            pygame.K_a: "left",
            pygame.K_d: "right",
        }
        if event.key in arrows and self.phase == "play":
            self.move(arrows[event.key])
        return None

    def update(self, dt):
        return None

    def prepare_demo(self) -> None:
        self.score = 0
        self.lives = 3
        self.load_level(1)
        self.move("right")
        self.move("right")
        self.move("down")

    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, (48, 36, 24), rect, border_radius=8)
        self._mouse(surf, pygame.Rect(rect.x + 24, rect.centery - 16, 36, 28))
        self._cat(surf, pygame.Rect(rect.right - 70, rect.y + 24, 40, 32))
        pygame.draw.rect(surf, (150, 110, 60), (rect.centerx - 10, rect.bottom - 36, 28, 20), border_radius=3)

    def _mouse(self, surf, rect) -> None:
        body = (196, 176, 150)
        pygame.draw.ellipse(surf, (40, 28, 20), rect.inflate(2, 2))
        pygame.draw.ellipse(surf, body, rect)
        pygame.draw.circle(surf, body, (rect.right - 4, rect.centery), max(5, rect.h // 3))
        pygame.draw.circle(surf, (255, 170, 170), (rect.right - 2, rect.centery), 3)
        pygame.draw.circle(surf, (40, 28, 20), (rect.x + 6, rect.y + 2), 5)
        pygame.draw.circle(surf, (40, 28, 20), (rect.x + 6, rect.bottom - 2), 5)
        pygame.draw.circle(surf, (20, 12, 12), (rect.right - 8, rect.centery - 2), 2)
        pygame.draw.line(surf, (90, 60, 40), (rect.x + 4, rect.centery), (rect.x - 8, rect.centery - 6), 2)

    def _cat(self, surf, rect) -> None:
        fur = (230, 130, 30)
        pygame.draw.ellipse(surf, (90, 40, 10), rect.inflate(2, 2))
        pygame.draw.ellipse(surf, fur, rect)
        ear = max(6, rect.w // 4)
        pygame.draw.polygon(surf, fur, [(rect.x + 8, rect.y + 8), (rect.x + 2, rect.y - ear), (rect.x + 18, rect.y + 2)])
        pygame.draw.polygon(surf, fur, [(rect.right - 18, rect.y + 2), (rect.right - 2, rect.y - ear), (rect.right - 8, rect.y + 8)])
        pygame.draw.circle(surf, (40, 20, 10), (rect.centerx - 6, rect.centery - 1), 2)
        pygame.draw.circle(surf, (40, 20, 10), (rect.centerx + 6, rect.centery - 1), 2)
        pygame.draw.polygon(surf, (180, 40, 40), [(rect.centerx, rect.centery + 2), (rect.centerx - 3, rect.centery + 6), (rect.centerx + 3, rect.centery + 6)])

    def _tile_rect(self, r, c, origin, size):
        return pygame.Rect(origin[0] + c * size, origin[1] + r * size, size - 1, size - 1)

    def draw(self, surf) -> None:
        from ..classicui import GRAY

        surf.fill((32, 64, 128))
        size = min(48, (WIDTH - 360) // self.cols, (HEIGHT - CHROME_H - 120) // self.rows)
        board_w = size * self.cols
        board_h = size * self.rows
        origin = (48, CHROME_H + 24 + max(0, (HEIGHT - CHROME_H - 80 - board_h) // 2))
        for r in range(self.rows):
            for c in range(self.cols):
                rect = self._tile_rect(r, c, origin, size)
                cell = self.grid[r][c]
                floor = (214, 176, 112) if (r + c) % 2 == 0 else (196, 154, 92)
                pygame.draw.rect(surf, (48, 72, 140) if cell == "#" else floor, rect)
                if cell == "#":
                    brick = rect.inflate(-4, -4)
                    pygame.draw.rect(surf, (70, 104, 180), brick)
                    pygame.draw.line(surf, (30, 48, 100), brick.midleft, brick.midright, 1)
                elif cell == "B":
                    crate = rect.inflate(-6, -6)
                    pygame.draw.rect(surf, (150, 96, 42), crate)
                    pygame.draw.rect(surf, (90, 54, 20), crate, 2)
                    pygame.draw.line(surf, (210, 160, 90), crate.topleft, crate.topright, 2)
                    pygame.draw.line(surf, (90, 54, 20), crate.topleft, crate.bottomright, 1)
                    pygame.draw.line(surf, (90, 54, 20), crate.topright, crate.bottomleft, 1)
                elif cell == "Y":
                    pygame.draw.circle(surf, (220, 60, 90), rect.center, size // 4)
                    pygame.draw.circle(surf, (255, 180, 200), (rect.centerx - 3, rect.centery - 3), max(2, size // 10))
                    pygame.draw.circle(surf, (120, 20, 40), rect.center, size // 4, 2)
                elif cell == "T":
                    pygame.draw.rect(surf, (70, 70, 78), (rect.x + 6, rect.centery, rect.w - 12, 4))
                    pygame.draw.polygon(
                        surf,
                        (170, 40, 40),
                        [(rect.centerx - 7, rect.centery), (rect.centerx + 7, rect.centery), (rect.centerx, rect.centery - 12)],
                    )
                    pygame.draw.circle(surf, (230, 200, 40), (rect.centerx, rect.centery - 2), 3)
                elif cell == "+":
                    pygame.draw.polygon(
                        surf,
                        GOLD,
                        [
                            (rect.centerx - 10, rect.bottom - 8),
                            (rect.centerx + 12, rect.bottom - 8),
                            (rect.centerx + 4, rect.top + 10),
                        ],
                    )
        mr, mc = self.mouse
        self._mouse(surf, self._tile_rect(mr, mc, origin, size).inflate(-8, -10))
        for cat in self.cats:
            rect = self._tile_rect(cat.r, cat.c, origin, size).inflate(-6, -8)
            self._cat(surf, rect)
            if cat.tangle:
                pygame.draw.circle(surf, PRIMARY, rect.center, 6, 2)
        panel = pygame.Rect(origin[0] + board_w + 28, CHROME_H + 24, WIDTH - board_w - origin[0] - 48, 420)
        draw_panel(surf, panel)
        lines = [
            (f"Level {self.level_index + 1}  {self.name_level}", PRIMARY, True),
            (f"Score {self.score}", TEXT, True),
            (f"Lives {self.lives}", TEXT, False),
            (f"Cats {len(self.cats)}", TEXT, False),
            (self.note, MUTED, False),
        ]
        y = panel.y + 18
        wrap = font(18)
        for text, color, bold in lines:
            img = font(18, bold=bold).render(text, True, color)
            # wrap the note
            if img.get_width() > panel.w - 28:
                words = text.split()
                line = ""
                for word in words:
                    trial = (line + " " + word).strip()
                    if wrap.size(trial)[0] > panel.w - 28:
                        surf.blit(wrap.render(line, True, color), (panel.x + 16, y))
                        y += 22
                        line = word
                    else:
                        line = trial
                if line:
                    surf.blit(wrap.render(line, True, color), (panel.x + 16, y))
                    y += 28
            else:
                surf.blit(img, (panel.x + 16, y))
                y += 32
        if self.phase == "clear":
            msg = font(22, bold=True).render("Space: next pantry", True, GOLD)
            surf.blit(msg, (panel.x + 16, panel.bottom - 40))
        elif self.phase == "cleared":
            msg = font(22, bold=True).render("You cleared the house", True, GOLD)
            surf.blit(msg, (panel.x + 16, panel.bottom - 40))
        elif self.phase == "over":
            msg = font(22, bold=True).render("Space: try again", True, GOLD)
            surf.blit(msg, (panel.x + 16, panel.bottom - 40))
        self.menu.draw(surf, checked={f"speed-{self.speed}"})


INK_EYE = (20, 12, 12)

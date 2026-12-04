"""Rodent's Revenge — an original re-creation of the cat-trapping puzzle.

The mouse pushes blocks. A cat with no open side turns into cheese. Yarn
tangles a cat. Traps cost a life. Levels, score, and lives are tracked.
Sprites are drawn in code.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import pygame

from ..theme import (
    GOLD,
    HEIGHT,
    MUTED,
    PRIMARY,
    TEXT,
    WIDTH,
    draw_panel,
    font,
)
from .rodent_art import sprite
from .rodent_levels import LEVELS

DIRS = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}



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
        self.clock_max = float(spec.get("seconds", 80))
        self.clock = self.clock_max
        self.facing = "right"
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
            if not self.inside(rr, cc):
                continue
            cell = self.grid[rr][cc]
            if cell in ("#", "B", "T", "S"):
                continue
            other = self.cat_at(rr, cc)
            if other is not None and other is not cat:
                continue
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
        for cat in list(self.cats):
            if cat.tangle:
                cat.tangle -= 1
                continue
            step = self.next_step((cat.r, cat.c), self.mouse)
            if step is None:
                continue
            r, c = step
            cell = self.grid[r][c]
            if cell == "Y":
                self.grid[r][c] = "."
                cat.tangle = 3
                self.note = "The yarn tangles a cat."
            elif cell in ("T", "S"):
                self.cats.remove(cat)
                self.score += 25
                self.note = "A cat springs the trap." if cell == "T" else "A cat drops into the sinkhole."
                continue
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
        self.score += 200 + int(self.clock)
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
            elif dest == "S" and cell == "B":
                self.grid[nr][nc] = "."
                self.grid[br][bc] = "."
                self.mouse = (nr, nc)
                self.facing = direction
                self.turns += 1
                self.note = "The crate fills the sinkhole."
                self.move_cats()
                self.trap_cats()
                if self.phase == "play" and self.cat_at(*self.mouse):
                    self.lose_life()
                    return
                self.check_win()
                return
            if dest not in (".",):
                return
            self.grid[nr][nc] = "."
            self.grid[br][bc] = cell
        elif cell in ("T", "S"):
            self.mouse = (nr, nc)
            self.facing = direction
            self.turns += 1
            self.note = "The trap snaps." if cell == "T" else "The sinkhole swallows the mouse."
            self.lose_life()
            return
        self.mouse = (nr, nc)
        self.facing = direction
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
        if self.phase != "play":
            return None
        rate = {"slow": 0.55, "normal": 1.0, "fast": 1.55}[self.speed]
        self.clock -= dt * rate
        if self.clock > 0:
            return None
        self.clock = self.clock_max
        self._wake_cat()
        return None

    def _wake_cat(self) -> None:
        open_cells = []
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] != ".":
                    continue
                if (r, c) == self.mouse or self.cat_at(r, c):
                    continue
                open_cells.append((r, c))
        if not open_cells:
            self.note = "The clock rings, but no floor is free."
            return
        # Prefer a square away from the mouse.
        open_cells.sort(key=lambda rc: abs(rc[0] - self.mouse[0]) + abs(rc[1] - self.mouse[1]), reverse=True)
        r, c = open_cells[0]
        self.cats.append(Cat(r, c))
        self.note = "The clock rings. Another cat wakes."

    def prepare_demo(self) -> None:
        self.score = 0
        self.lives = 3
        self.load_level(1)
        self.move("right")
        self.move("right")
        self.move("down")

    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, (48, 72, 140), rect, border_radius=8)
        surf.blit(sprite("mouse", 40), (rect.x + 16, rect.centery - 20))
        surf.blit(sprite("cat", 40), (rect.right - 64, rect.y + 16))
        surf.blit(sprite("block", 28), (rect.centerx - 14, rect.bottom - 40))

    def _view(self):
        used = []
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] != "#" or self.cat_at(r, c) or (r, c) == self.mouse:
                    used.append((r, c))
        if not used:
            return 0, 0, self.rows - 1, self.cols - 1
        minr = max(0, min(r for r, _ in used) - 1)
        maxr = min(self.rows - 1, max(r for r, _ in used) + 1)
        minc = max(0, min(c for _, c in used) - 1)
        maxc = min(self.cols - 1, max(c for _, c in used) + 1)
        return minr, minc, maxr, maxc

    def _tile_rect(self, r, c, origin, size, minr, minc):
        return pygame.Rect(origin[0] + (c - minc) * size, origin[1] + (r - minr) * size, size, size)

    def _clock(self, surf, rect) -> None:
        pygame.draw.circle(surf, (40, 28, 20), rect.center, rect.w // 2)
        pygame.draw.circle(surf, (252, 244, 220), rect.center, rect.w // 2 - 3)
        pygame.draw.circle(surf, (40, 28, 20), rect.center, 2)
        frac = 0 if self.clock_max <= 0 else max(0, self.clock) / self.clock_max
        ang = -math.pi / 2 + (1 - frac) * math.tau
        tip = (rect.centerx + math.cos(ang) * (rect.w // 2 - 8), rect.centery + math.sin(ang) * (rect.h // 2 - 8))
        pygame.draw.line(surf, (160, 40, 36), rect.center, tip, 2)

    def draw(self, surf) -> None:
        surf.fill((36, 58, 112))
        minr, minc, maxr, maxc = self._view()
        rows = maxr - minr + 1
        cols = maxc - minc + 1
        hud_h = 64
        top = 36
        note_h = 26
        size = max(8, min((WIDTH - 24) // cols, (HEIGHT - top - hud_h - note_h - 8) // rows))
        board_w = size * cols
        board_h = size * rows
        origin = ((WIDTH - board_w) // 2, top + hud_h)
        hud = pygame.Rect(origin[0], top, board_w, hud_h - 8)
        draw_panel(surf, hud, fill=(48, 36, 24), border=(176, 132, 72), radius=8)
        title = font(18, bold=True).render(f"Level {self.level_index + 1}  {self.name_level}", True, GOLD)
        surf.blit(title, (hud.x + 12, hud.y + 8))
        meta = font(16, bold=True).render(f"Score {self.score}    Cats {len(self.cats)}", True, TEXT)
        surf.blit(meta, (hud.x + 12, hud.y + 32))
        clock = pygame.Rect(hud.right - 56, hud.y + 6, 44, 44)
        self._clock(surf, clock)
        for i in range(max(0, self.lives)):
            surf.blit(sprite("mouse", 22), (hud.right - 86 - i * 24, hud.y + 18))
        names = {
            "#": "wall",
            "B": "block",
            "Y": "yarn",
            "T": "trap",
            "S": "hole",
            "+": "cheese",
        }
        for r in range(minr, maxr + 1):
            for c in range(minc, maxc + 1):
                rect = self._tile_rect(r, c, origin, size, minr, minc)
                cell = self.grid[r][c]
                facing = "right" if (r + c) % 2 == 0 else "left"
                surf.blit(sprite("wall" if cell == "#" else "floor", size, facing), rect.topleft)
                kind = names.get(cell)
                if kind:
                    surf.blit(sprite(kind, size), rect.topleft)
        mr, mc = self.mouse
        if minr <= mr <= maxr and minc <= mc <= maxc:
            rect = self._tile_rect(mr, mc, origin, size, minr, minc)
            surf.blit(sprite("mouse", size, self.facing), rect.topleft)
        for cat in self.cats:
            if not (minr <= cat.r <= maxr and minc <= cat.c <= maxc):
                continue
            rect = self._tile_rect(cat.r, cat.c, origin, size, minr, minc)
            surf.blit(sprite("cat", size, "left" if cat.c < mc else "right"), rect.topleft)
            if cat.tangle:
                pygame.draw.circle(surf, (220, 60, 80), rect.center, max(4, size // 5), 2)
        note = font(16).render(self.note, True, (230, 224, 200))
        note_y = min(origin[1] + board_h + 4, HEIGHT - note.get_height() - 4)
        surf.blit(note, (origin[0], note_y))
        if self.phase == "clear":
            banner = "Space: next pantry"
        elif self.phase == "cleared":
            banner = "You cleared the house"
        elif self.phase == "over":
            banner = "Space: try again"
        else:
            banner = ""
        if banner:
            msg = font(22, bold=True).render(banner, True, GOLD)
            surf.blit(msg, msg.get_rect(center=(origin[0] + board_w // 2, origin[1] + board_h // 2)))
        self.menu.draw(surf, checked={f"speed-{self.speed}"})


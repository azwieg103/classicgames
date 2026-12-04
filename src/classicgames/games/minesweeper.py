"""Minesweeper with beginner, intermediate, and expert fields.

Original tile art. Left click reveals, right click flags, middle click
chords. The first reveal is never a mine. Timer and remaining-mine
counter follow the usual rules.
"""

from __future__ import annotations

import random
import time

import pygame

from ..theme import (
    BG,
    BG_CODE,
    BORDER,
    CHROME_H,
    DANGER,
    GOLD,
    HEIGHT,
    INK,
    MARK_GREEN,
    MUTED,
    PRIMARY,
    TEXT,
    WIDTH,
    Button,
    draw_chrome,
    draw_panel,
    font,
)

DIFFICULTIES = (
    ("beginner", "Beginner", 9, 9, 10),
    ("intermediate", "Intermediate", 16, 16, 40),
    ("expert", "Expert", 30, 16, 99),
)

NUM_COLORS = {
    1: (80, 150, 255),
    2: (0, 196, 78),
    3: (230, 70, 70),
    4: (170, 120, 255),
    5: (200, 90, 40),
    6: (40, 190, 190),
    7: (230, 230, 230),
    8: (150, 150, 150),
}


class Minesweeper:
    name = "minesweeper"

    def __init__(self):
        self.diff_index = 0
        self.buttons: list[Button] = []
        self._layout_buttons()
        self.new_game(seed=None)

    def _layout_buttons(self) -> None:
        self.buttons = []
        x = 24
        for i, (_key, label, _c, _r, _m) in enumerate(DIFFICULTIES):
            self.buttons.append(Button((x, HEIGHT - 52, 170, 36), label, key=(pygame.K_1 + i)))
            x += 182
        self.buttons.append(Button((WIDTH - 150, HEIGHT - 52, 126, 36), "New (F2)", key=pygame.K_F2))

    def new_game(self, seed=None, diff_index=None) -> None:
        if diff_index is not None:
            self.diff_index = diff_index
        _key, _label, cols, rows, mines = DIFFICULTIES[self.diff_index]
        self.cols = cols
        self.rows = rows
        self.mine_count = mines
        self.rng = random.Random(seed)
        self.seed = seed
        self.mines: set[tuple[int, int]] = set()
        self.numbers = [[0 for _ in range(cols)] for _ in range(rows)]
        self.revealed = [[False for _ in range(cols)] for _ in range(rows)]
        self.flags = [[False for _ in range(cols)] for _ in range(rows)]
        self.questions = [[False for _ in range(cols)] for _ in range(rows)]
        self.placed = False
        self.state = "play"  # play, won, lost
        self.started_at = None
        self.ended_at = None
        self.cursor = (0, 0)
        self.exploded = None
        self.chord_buffer = set()

    @property
    def flag_count(self) -> int:
        return sum(sum(1 for f in row if f) for row in self.flags)

    @property
    def remaining(self) -> int:
        return self.mine_count - self.flag_count

    def elapsed(self) -> int:
        if self.started_at is None:
            return 0
        end = self.ended_at if self.ended_at is not None else time.monotonic()
        return min(999, int(end - self.started_at))

    def _neighbors(self, r, c):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                rr, cc = r + dr, c + dc
                if 0 <= rr < self.rows and 0 <= cc < self.cols:
                    yield rr, cc

    def _place(self, safe_r, safe_c) -> None:
        banned = {(safe_r, safe_c)}
        cells = [(r, c) for r in range(self.rows) for c in range(self.cols) if (r, c) not in banned]
        self.rng.shuffle(cells)
        self.mines = set(cells[: self.mine_count])
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) in self.mines:
                    self.numbers[r][c] = 0
                else:
                    self.numbers[r][c] = sum((rr, cc) in self.mines for rr, cc in self._neighbors(r, c))
        self.placed = True
        self.started_at = time.monotonic()

    def reveal(self, r, c) -> None:
        if self.state != "play":
            return
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            return
        if self.flags[r][c]:
            return
        if not self.placed:
            self._place(r, c)
        if self.revealed[r][c]:
            return
        if (r, c) in self.mines:
            self.revealed[r][c] = True
            self.state = "lost"
            self.ended_at = time.monotonic()
            self.exploded = (r, c)
            for mr, mc in self.mines:
                self.revealed[mr][mc] = True
            return
        stack = [(r, c)]
        while stack:
            rr, cc = stack.pop()
            if not (0 <= rr < self.rows and 0 <= cc < self.cols):
                continue
            if self.revealed[rr][cc] or self.flags[rr][cc] or (rr, cc) in self.mines:
                continue
            self.revealed[rr][cc] = True
            if self.numbers[rr][cc] == 0:
                stack.extend(self._neighbors(rr, cc))
        self._check_win()

    def flag(self, r, c) -> None:
        if self.state != "play":
            return
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            return
        if self.revealed[r][c]:
            return
        if self.flags[r][c]:
            self.flags[r][c] = False
            self.questions[r][c] = True
        elif self.questions[r][c]:
            self.questions[r][c] = False
        else:
            self.flags[r][c] = True

    def chord(self, r, c) -> None:
        if self.state != "play" or not self.revealed[r][c]:
            return
        needed = self.numbers[r][c]
        if needed <= 0:
            return
        flags = sum(1 for rr, cc in self._neighbors(r, c) if self.flags[rr][cc])
        if flags != needed:
            return
        for rr, cc in self._neighbors(r, c):
            if not self.flags[rr][cc] and not self.revealed[rr][cc]:
                self.reveal(rr, cc)
                if self.state != "play":
                    return

    def _check_win(self) -> None:
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) not in self.mines and not self.revealed[r][c]:
                    return
        self.state = "won"
        self.ended_at = time.monotonic()
        for r, c in self.mines:
            self.flags[r][c] = True

    def tile_geom(self):
        max_w = WIDTH - 48
        max_h = HEIGHT - CHROME_H - 120
        size = max(18, min(52, max_w // self.cols, max_h // self.rows))
        board_w = size * self.cols
        board_h = size * self.rows
        ox = (WIDTH - board_w) // 2
        oy = CHROME_H + 74
        return size, ox, oy

    def cell_at(self, pos):
        size, ox, oy = self.tile_geom()
        x, y = pos
        c = (x - ox) // size
        r = (y - oy) // size
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return int(r), int(c)
        return None

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "back"
        for i, button in enumerate(self.buttons):
            if button.handle(event):
                if i < 3:
                    self.new_game(diff_index=i)
                else:
                    self.new_game()
                return None
        if event.type == pygame.KEYDOWN:
            r, c = self.cursor
            if event.key == pygame.K_LEFT:
                self.cursor = (r, max(0, c - 1))
            elif event.key == pygame.K_RIGHT:
                self.cursor = (r, min(self.cols - 1, c + 1))
            elif event.key == pygame.K_UP:
                self.cursor = (max(0, r - 1), c)
            elif event.key == pygame.K_DOWN:
                self.cursor = (min(self.rows - 1, r + 1), c)
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self.reveal(*self.cursor)
            elif event.key == pygame.K_f:
                self.flag(*self.cursor)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            hit = self.cell_at(event.pos)
            if hit:
                self.cursor = hit
                if event.button == 1:
                    self.reveal(*hit)
                elif event.button == 3:
                    self.flag(*hit)
                elif event.button == 2:
                    self.chord(*hit)
        return None

    def update(self, dt):
        return None

    def prepare_demo(self) -> None:
        self.new_game(seed=7, diff_index=1)
        self.reveal(0, 0)
        if self.started_at is not None:
            self.started_at -= 37
        # Flag up to three real mines so the counter and flags show.
        flagged = 0
        for r, c in sorted(self.mines):
            if not self.revealed[r][c]:
                self.flag(r, c)
                flagged += 1
            if flagged >= 3:
                break
        # Open a few more safe cells around the cursor for a mid-game look.
        for r in range(self.rows):
            for c in range(self.cols):
                if self.revealed[r][c] and self.numbers[r][c] == 0:
                    self.cursor = (min(self.rows - 1, r + 1), min(self.cols - 1, c + 1))
                    return

    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, BG_CODE, rect, border_radius=8)
        gap = 4
        size = (min(rect.w, rect.h) - 28) // 3
        ox = rect.x + (rect.w - (size * 3 + gap * 2)) // 2
        oy = rect.y + 18
        colors = [MARK_GREEN, BG, DANGER, GOLD, PRIMARY, BG_CODE, MARK_GREEN, TEXT, DANGER]
        for i in range(9):
            r, c = divmod(i, 3)
            cell = pygame.Rect(ox + c * (size + gap), oy + r * (size + gap), size, size)
            pygame.draw.rect(surf, (38, 48, 58) if i % 2 == 0 else (28, 36, 46), cell, border_radius=3)
            if i in (0, 4, 8):
                pygame.draw.circle(surf, colors[i], cell.center, max(2, size // 5))

    def _draw_mine(self, surf, rect, hot=False) -> None:
        color = DANGER if hot else (80, 90, 100)
        pygame.draw.circle(surf, color, rect.center, max(3, rect.w // 2 - 6))
        pygame.draw.circle(surf, GOLD, (rect.centerx - 2, rect.centery - 2), max(1, rect.w // 10))

    def _draw_flag(self, surf, rect) -> None:
        x, y = rect.centerx, rect.centery
        pygame.draw.line(surf, TEXT, (x - 2, y + rect.h // 3 - 4), (x - 2, y - rect.h // 3), 2)
        pygame.draw.polygon(
            surf,
            PRIMARY,
            [(x - 2, y - rect.h // 3), (x + rect.w // 4, y - rect.h // 5), (x - 2, y - 2)],
        )

    def draw(self, surf) -> None:
        surf.fill(BG)
        draw_chrome(surf, "Minesweeper", "Left reveal   Right flag   1 2 3 size   Esc menu")
        size, ox, oy = self.tile_geom()
        counter = font(28, bold=True, mono=True)
        rem = f"{max(-99, self.remaining):03d}" if self.remaining >= 0 else f"-{abs(self.remaining):02d}"
        rem_s = counter.render(rem, True, DANGER if self.remaining < 0 else PRIMARY)
        tim_s = counter.render(f"{self.elapsed():03d}", True, PRIMARY)
        pygame.draw.rect(surf, INK, (ox, CHROME_H + 12, 92, 48), border_radius=6)
        pygame.draw.rect(surf, INK, (ox + size * self.cols - 92, CHROME_H + 12, 92, 48), border_radius=6)
        surf.blit(rem_s, rem_s.get_rect(center=(ox + 46, CHROME_H + 36)))
        surf.blit(tim_s, tim_s.get_rect(center=(ox + size * self.cols - 46, CHROME_H + 36)))
        status = {"play": "Find every safe square", "won": "Field clear", "lost": "A mine went off"}[self.state]
        label = font(18, bold=True).render(status, True, PRIMARY if self.state == "won" else TEXT)
        surf.blit(label, label.get_rect(center=(WIDTH // 2, CHROME_H + 36)))

        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(ox + c * size, oy + r * size, size - 1, size - 1)
                if self.revealed[r][c]:
                    pygame.draw.rect(surf, (32, 38, 48), rect, border_radius=2)
                    if (r, c) in self.mines:
                        self._draw_mine(surf, rect, hot=self.exploded == (r, c))
                    elif self.numbers[r][c] > 0:
                        glyph = font(max(12, size - 16), bold=True).render(
                            str(self.numbers[r][c]), True, NUM_COLORS[self.numbers[r][c]]
                        )
                        surf.blit(glyph, glyph.get_rect(center=rect.center))
                else:
                    pygame.draw.rect(surf, (54, 66, 78), rect, border_radius=3)
                    pygame.draw.line(surf, (90, 110, 120), rect.topleft, (rect.right - 2, rect.top), 2)
                    if self.flags[r][c]:
                        self._draw_flag(surf, rect)
                    elif self.questions[r][c]:
                        q = font(max(12, size - 14), bold=True).render("?", True, GOLD)
                        surf.blit(q, q.get_rect(center=rect.center))
                if self.cursor == (r, c):
                    pygame.draw.rect(surf, PRIMARY, rect, 2, border_radius=3)
        for button in self.buttons:
            button.draw(surf, accent=(self.buttons.index(button) == self.diff_index))
        draw_panel(surf, (24, HEIGHT - 92, WIDTH - 48, 0))

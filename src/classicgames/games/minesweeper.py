"""Minesweeper with beginner, intermediate, and expert fields.

Original tile art. Left click reveals, right click flags, middle click
chords. The first reveal is never a mine. Timer and remaining-mine
counter follow the usual rules.
"""

from __future__ import annotations

import random
import time

import pygame

from ..classicui import tone
from .minesweeper_art import face, flag, mine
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
    1: (0, 0, 255),
    2: (0, 128, 0),
    3: (255, 0, 0),
    4: (0, 0, 128),
    5: (128, 0, 0),
    6: (0, 128, 128),
    7: (0, 0, 0),
    8: (128, 128, 128),
}


class Minesweeper:
    name = "minesweeper"

    def __init__(self):
        from ..settings import load

        prefs = load("minesweeper", {
            "difficulty": 0,
            "custom": None,
            "marks": True,
            "best": {},
        })
        self.diff_index = int(prefs.get("difficulty", 0) or 0)
        if self.diff_index not in (0, 1, 2):
            self.diff_index = 0
        self.custom = prefs.get("custom")
        self.marks = bool(prefs.get("marks", True))
        self.color = bool(prefs.get("color", True))
        self.sound = bool(prefs.get("sound", True))
        self.best = prefs.get("best") or {}
        self.face_rect = pygame.Rect(0, 0, 36, 36)
        self.face_down = False
        self.pressed_cell = None
        self._custom_edit = {"cols": 16, "rows": 16, "mines": 40}
        from ..classicui import MenuBar
        self.menu = MenuBar([
            ("Game", [
                ("new", "New    F2"),
                (None, None),
                ("beginner", "Beginner"),
                ("intermediate", "Intermediate"),
                ("expert", "Expert"),
                ("custom", "Custom..."),
                (None, None),
                ("marks", "Marks (?)"),
                ("color", "Color"),
                ("sound", "Sound"),
                ("best", "Best Times..."),
                (None, None),
                ("exit", "Exit"),
            ]),
            ("Help", [("about", "About Minesweeper")]),
        ])
        self.buttons: list[Button] = []
        self._layout_buttons()
        self.new_game(seed=None)

    def _persist(self) -> None:
        from ..settings import save

        save("minesweeper", {
            "difficulty": self.diff_index,
            "custom": self.custom,
            "marks": self.marks,
            "color": self.color,
            "sound": self.sound,
            "best": self.best,
        })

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
        if diff_index is None and isinstance(self.custom, dict) and self.custom.get("use"):
            cols = int(self.custom.get("cols", cols))
            rows = int(self.custom.get("rows", rows))
            mines = int(self.custom.get("mines", mines))
            mines = max(1, min(mines, cols * rows - 1))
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
        self._persist()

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
            if self.sound:
                tone(110, 140, 0.2)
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
            if self.marks:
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
            self.questions[r][c] = False
        if self.sound:
            tone(660, 90, 0.15)
        key = DIFFICULTIES[self.diff_index][0]
        seconds = self.elapsed()
        previous = self.best.get(key)
        if previous is None or seconds < previous:
            self.best[key] = seconds
            self._persist()

    def tile_geom(self):
        max_w = WIDTH - 64
        max_h = HEIGHT - 168
        size = max(16, min(32, max_w // self.cols, max_h // self.rows))
        board_w = size * self.cols
        board_h = size * self.rows
        ox = (WIDTH - board_w) // 2
        oy = 108
        return size, ox, oy

    def cell_at(self, pos):
        size, ox, oy = self.tile_geom()
        x, y = pos
        c = (x - ox) // size
        r = (y - oy) // size
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return int(r), int(c)
        return None

    def _menu(self, action):
        if action == "exit":
            return "back"
        if action == "new":
            self.new_game()
        elif action == "beginner":
            self.custom = None
            self.new_game(diff_index=0)
        elif action == "intermediate":
            self.custom = None
            self.new_game(diff_index=1)
        elif action == "expert":
            self.custom = None
            self.new_game(diff_index=2)
        elif action == "custom":
            if isinstance(self.custom, dict):
                self._custom_edit = {
                    "cols": int(self.custom.get("cols", 16)),
                    "rows": int(self.custom.get("rows", 16)),
                    "mines": int(self.custom.get("mines", 40)),
                }
            self._custom_modal()
        elif action == "marks":
            self.marks = not self.marks
            self._persist()
        elif action == "color":
            self.color = not self.color
            self._persist()
        elif action == "sound":
            self.sound = not self.sound
            self._persist()
        elif action == "best":
            lines = [("close", "Close")]
            for key, label, _c, _r, _m in DIFFICULTIES:
                best = self.best.get(key)
                shown = f"{best} s" if best is not None else "none"
                lines.insert(-1, ("noop", f"{label}: {shown}"))
            self.menu.open_modal("Best times", lines)
        elif action == "about":
            self.menu.open_modal("About Minesweeper", [("close", "Zwiegnet Minesweeper. Close")])
        elif action == "noop":
            return None
        elif action in ("cols-", "cols+", "rows-", "rows+", "mines-", "mines+"):
            field, sign = action.split("-") if action.endswith("-") else (action[:-1], "+")
            # ids are cols- cols+ 
            field = action[:-1]
            delta = -1 if action.endswith("-") else 1
            limits = {"cols": (9, 40), "rows": (9, 24), "mines": (1, 200)}
            lo, hi = limits[field]
            self._custom_edit[field] = max(lo, min(hi, self._custom_edit[field] + delta))
            cap = self._custom_edit["cols"] * self._custom_edit["rows"] - 1
            self._custom_edit["mines"] = min(self._custom_edit["mines"], cap)
            self._custom_modal()
        elif action == "custom-ok":
            self.custom = dict(self._custom_edit)
            self.custom["use"] = True
            self.menu.close_modal()
            self.new_game()
        return None

    def _custom_modal(self) -> None:
        edit = self._custom_edit
        self.menu.open_modal("Custom field", [
            ("cols-", f"Columns {edit['cols']}   -"),
            ("cols+", f"Columns {edit['cols']}   +"),
            ("rows-", f"Rows {edit['rows']}   -"),
            ("rows+", f"Rows {edit['rows']}   +"),
            ("mines-", f"Mines {edit['mines']}   -"),
            ("mines+", f"Mines {edit['mines']}   +"),
            ("custom-ok", "Start this field"),
            ("close", "Cancel"),
        ])

    def handle(self, event):
        action = self.menu.handle(event)
        if action == "menu":
            return None
        if action:
            return self._menu(action)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and self.menu.modal is None:
            return "back"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F2:
            self.new_game()
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.face_rect.collidepoint(event.pos):
            self.face_down = True
            return None
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.face_down:
            inside = self.face_rect.collidepoint(event.pos)
            self.face_down = False
            self.pressed_cell = None
            if inside:
                self.new_game()
            return None
        if event.type == pygame.MOUSEMOTION and self.pressed_cell is not None:
            self.pressed_cell = self.cell_at(event.pos)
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
                    if self.revealed[hit[0]][hit[1]]:
                        self.chord(*hit)
                    else:
                        self.pressed_cell = hit
                elif event.button == 3:
                    self.flag(*hit)
                elif event.button == 2:
                    self.chord(*hit)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.pressed_cell is not None:
            hit = self.cell_at(event.pos)
            self.pressed_cell = None
            if hit and self.state == "play":
                self.reveal(*hit)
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
        if hot:
            pygame.draw.rect(surf, (255, 0, 0), rect)
        sprite = mine(max(12, rect.w - 6))
        surf.blit(sprite, sprite.get_rect(center=rect.center))

    def _draw_flag(self, surf, rect, wrong=False) -> None:
        sprite = flag(max(12, rect.w - 4))
        surf.blit(sprite, sprite.get_rect(center=rect.center))
        if wrong:
            pygame.draw.line(surf, (220, 0, 0), rect.topleft, rect.bottomright, 2)
            pygame.draw.line(surf, (220, 0, 0), rect.topright, rect.bottomleft, 2)

    def _draw_face(self, surf, box, mood) -> None:
        sprite = face(mood, box.w - 8)
        surf.blit(sprite, sprite.get_rect(center=box.center))

    def draw(self, surf) -> None:
        from ..classicui import GRAY, bevel, led_number

        surf.fill(GRAY)
        size, ox, oy = self.tile_geom()
        board_w = size * self.cols
        panel = pygame.Rect(ox - 8, 36, board_w + 16, 64)
        bevel(surf, panel, raised=False)
        rem = f"{self.remaining:03d}" if self.remaining >= 0 else f"-{abs(self.remaining):02d}"
        led_number(surf, rem, panel.x + 10, panel.y + 12)
        led_number(surf, f"{self.elapsed():03d}", panel.right - 82, panel.y + 12)
        if self.pressed_cell is not None and self.state == "play":
            mood = "wow"
        else:
            mood = {"play": "ok", "won": "won", "lost": "lost"}[self.state]
        face_box = pygame.Rect(0, 0, 36, 36)
        face_box.center = panel.center
        self.face_rect = face_box
        bevel(surf, face_box, raised=not self.face_down)
        self._draw_face(surf, face_box, mood)
        field = pygame.Rect(ox - 6, oy - 6, board_w + 12, size * self.rows + 12)
        bevel(surf, field, raised=False, fill=(192, 192, 192))
        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(ox + c * size, oy + r * size, size - 1, size - 1)
                pressed = self.pressed_cell == (r, c) and not self.flags[r][c]
                if self.flags[r][c] and not pressed:
                    bevel(surf, rect, raised=True)
                    wrong = self.state == "lost" and (r, c) not in self.mines
                    self._draw_flag(surf, rect, wrong=wrong)
                elif self.revealed[r][c] or pressed:
                    pygame.draw.rect(surf, (192, 192, 192), rect)
                    pygame.draw.rect(surf, (128, 128, 128), rect, 1)
                    if pressed:
                        continue
                    if (r, c) in self.mines:
                        self._draw_mine(surf, rect, hot=self.exploded == (r, c))
                    elif self.numbers[r][c] > 0:
                        number_color = NUM_COLORS[self.numbers[r][c]] if self.color else (0, 0, 0)
                        glyph = font(max(14, size - 6), bold=True).render(
                            str(self.numbers[r][c]), True, number_color
                        )
                        surf.blit(glyph, glyph.get_rect(center=rect.center))
                else:
                    bevel(surf, rect, raised=True)
                    if self.questions[r][c]:
                        q = font(max(14, size - 6), bold=True).render("?", True, (0, 0, 0))
                        surf.blit(q, q.get_rect(center=rect.center))
        checks = []
        names = ("beginner", "intermediate", "expert")
        if not (isinstance(self.custom, dict) and self.custom.get("use")):
            checks.append(names[self.diff_index])
        if self.marks:
            checks.append("marks")
        if self.color:
            checks.append("color")
        if self.sound:
            checks.append("sound")
        self.menu.draw(surf, checked=checks)

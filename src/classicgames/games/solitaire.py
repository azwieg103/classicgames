"""Klondike solitaire with draw 1 or draw 3, drag and drop, and scoring.

Art for the cards is drawn in code: original pips, ranks, and a Zwiegnet
arch on the card back. Scoring follows a published-style standard count
documented in the manual page, not a copied points table from a vendor.
"""

from __future__ import annotations

import random

import pygame

from .solitaire_art import court_half, deck_back
from ..theme import (
    BG,
    BG_CODE,
    BORDER,
    CHROME_H,
    CREAM,
    GOLD,
    HEIGHT,
    INK,
    MARK_GREEN,
    MUTED,
    PRIMARY,
    RED_SUIT,
    TEXT,
    WIDTH,
    Button,
    draw_chrome,
    font,
)

SUITS = ("spades", "hearts", "diamonds", "clubs")
RANKS = ("", "A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
RED = {"hearts", "diamonds"}

CW, CH = 86, 120


def is_red(suit: str) -> bool:
    return suit in RED


def can_stack_tableau(moving_rank, moving_suit, dest_rank, dest_suit) -> bool:
    return moving_rank == dest_rank - 1 and is_red(moving_suit) != is_red(dest_suit)


def can_stack_foundation(rank, suit, pile) -> bool:
    if not pile:
        return rank == 1
    top = pile[-1]
    return suit == top[1] and rank == top[0] + 1


class Solitaire:
    name = "solitaire"

    def __init__(self):
        from ..settings import load

        prefs = load("solitaire", {
            "draw_n": 1,
            "back": "blue",
            "scoring": "standard",
            "timed": False,
            "status_bar": True,
        })
        self.draw_n = 3 if int(prefs.get("draw_n", 1)) == 3 else 1
        self.back = prefs.get("back", "blue")
        self.scoring = prefs.get("scoring", "standard")
        self.timed = bool(prefs.get("timed", False))
        self.status_bar = bool(prefs.get("status_bar", True))
        self.outline_drag = bool(prefs.get("outline_drag", False))
        self.keep_score = bool(prefs.get("keep_score", False))
        self.started_at = None
        self.history = []
        from ..classicui import MenuBar
        self.menu = MenuBar([
            ("Game", [
                ("deal", "Deal"),
                ("undo", "Undo"),
                (None, None),
                ("deck", "Deck..."),
                ("options", "Options..."),
                (None, None),
                ("exit", "Exit"),
            ]),
            ("Help", [("about", "About Solitaire")]),
        ])
        self.buttons = [
            Button((24, HEIGHT - 52, 140, 36), "Draw 1", key=pygame.K_1),
            Button((176, HEIGHT - 52, 140, 36), "Draw 3", key=pygame.K_3),
            Button((WIDTH - 160, HEIGHT - 52, 136, 36), "New (F2)", key=pygame.K_F2),
        ]
        self.win_bits = []
        self.deal(seed=None)

    def deal(self, seed=None, draw_n=None) -> None:
        if draw_n in (1, 3):
            self.draw_n = draw_n
        deck = [(rank, suit) for suit in SUITS for rank in range(1, 14)]
        self.rng = random.Random(seed)
        self.rng.shuffle(deck)
        self.tableau = []
        for i in range(7):
            pile = []
            for j in range(i + 1):
                rank, suit = deck.pop()
                pile.append({"rank": rank, "suit": suit, "up": j == i})
            self.tableau.append(pile)
        self.stock = [{"rank": r, "suit": s, "up": False} for r, s in deck]
        self.waste = []
        self.foundations = [[] for _ in range(4)]
        self.moves = 0
        if self.scoring == "vegas":
            if not self.keep_score:
                self.score = -52
            else:
                self.score -= 52
        else:
            self.score = 0
        self.recycles = 0
        self.won = False
        self.drag = None
        self.win_bits = []
        self.started_at = __import__("time").monotonic() if self.timed else None
        self._layout()
        self._persist()

    def _layout(self) -> None:
        self.positions = {}
        top = 40
        self.stock_rect = pygame.Rect(28, top, CW, CH)
        self.waste_rect = pygame.Rect(28 + CW + 18, top, CW, CH)
        self.found_rects = []
        x = WIDTH - 28 - 4 * CW - 3 * 14
        for i in range(4):
            self.found_rects.append(pygame.Rect(x + i * (CW + 14), top, CW, CH))
        total = 7 * CW + 6 * 16
        left = (WIDTH - total) // 2
        self.tab_x = [left + i * (CW + 16) for i in range(7)]
        self.tab_y = top + CH + 22

    def _persist(self) -> None:
        from ..settings import save

        save("solitaire", {
            "draw_n": self.draw_n,
            "back": self.back,
            "scoring": self.scoring,
            "timed": self.timed,
            "status_bar": self.status_bar,
            "outline_drag": self.outline_drag,
            "keep_score": self.keep_score,
        })

    def _add_score(self, delta: int) -> None:
        if self.scoring in ("none", "vegas"):
            return
        self.score = max(0, self.score + delta)

    def _card_y(self, pile, index) -> int:
        y = self.tab_y
        for i in range(index):
            y += 22 if pile[i]["up"] else 14
        return y

    def _pile_rects(self, index):
        pile = self.tableau[index]
        rects = []
        for i, card in enumerate(pile):
            rects.append(pygame.Rect(self.tab_x[index], self._card_y(pile, i), CW, CH))
        return rects

    def _waste_draw_rect(self):
        if not self.waste:
            return None
        shift = 34 if self.draw_n == 3 else 0
        shown = self.waste[-3:] if self.draw_n == 3 else self.waste[-1:]
        rects = []
        base = self.waste_rect.x
        for i in range(len(shown)):
            rects.append(pygame.Rect(base + i * shift, self.waste_rect.y, CW, CH))
        return rects

    def _hit_stock(self, pos) -> bool:
        return self.stock_rect.collidepoint(pos)

    def _remember(self) -> None:
        import copy
        self.history.append(copy.deepcopy({
            "tableau": self.tableau,
            "stock": self.stock,
            "waste": self.waste,
            "foundations": self.foundations,
            "score": self.score,
            "moves": self.moves,
        }))
        del self.history[:-40]

    def undo(self) -> None:
        if not self.history or self.won:
            return
        snap = self.history.pop()
        self.tableau = snap["tableau"]
        self.stock = snap["stock"]
        self.waste = snap["waste"]
        self.foundations = snap["foundations"]
        self.score = snap["score"]
        self.moves = snap["moves"]
        self.drag = None

    def draw_cards(self) -> None:
        if self.won:
            return
        self._remember()
        if not self.stock:
            if not self.waste:
                self.history.pop()
                return
            self.stock = [{"rank": c["rank"], "suit": c["suit"], "up": False} for c in reversed(self.waste)]
            self.waste = []
            self.recycles += 1
            self._add_score(-100 if self.draw_n == 1 else -20)
            self.moves += 1
            return
        n = min(self.draw_n, len(self.stock))
        for _ in range(n):
            card = self.stock.pop()
            card["up"] = True
            self.waste.append(card)
        self.moves += 1

    def _sequence_ok(self, cards) -> bool:
        for a, b in zip(cards, cards[1:]):
            if not can_stack_tableau(b["rank"], b["suit"], a["rank"], a["suit"]):
                return False
        return True

    def _drop_tableau(self, cards, dest) -> bool:
        pile = self.tableau[dest]
        head = cards[0]
        if pile:
            top = pile[-1]
            if not top["up"]:
                return False
            if not can_stack_tableau(head["rank"], head["suit"], top["rank"], top["suit"]):
                return False
        elif head["rank"] != 13:
            return False
        pile.extend(cards)
        return True

    def _drop_foundation(self, cards, dest) -> bool:
        if len(cards) != 1:
            return False
        card = cards[0]
        if not can_stack_foundation(card["rank"], card["suit"], self.foundations[dest]):
            return False
        self.foundations[dest].append((card["rank"], card["suit"]))
        return True

    def _take_from(self, source, index):
        kind, idx = source
        if kind == "waste":
            if not self.waste or index != len(self.waste) - 1:
                return None
            return [self.waste.pop()]
        if kind == "foundation":
            pile = self.foundations[idx]
            if not pile:
                return None
            rank, suit = pile.pop()
            return [{"rank": rank, "suit": suit, "up": True}]
        pile = self.tableau[idx]
        if index < 0 or index >= len(pile) or not pile[index]["up"]:
            return None
        cards = pile[index:]
        if not self._sequence_ok(cards):
            return None
        del pile[index:]
        return cards

    def _restore(self, source, cards) -> None:
        kind, idx = source
        if kind == "waste":
            self.waste.extend(cards)
        elif kind == "foundation":
            for card in cards:
                self.foundations[idx].append((card["rank"], card["suit"]))
        else:
            self.tableau[idx].extend(cards)

    def _score_move(self, source, dest_kind) -> None:
        if self.scoring == "none":
            return
        skind = source[0]
        if self.scoring == "vegas":
            if dest_kind == "foundation" and skind != "foundation":
                self.score += 5
            return
        if dest_kind == "foundation" and skind != "foundation":
            self._add_score(10)
        elif dest_kind == "tableau" and skind == "waste":
            self._add_score(5)
        elif dest_kind == "tableau" and skind == "foundation":
            self._add_score(-15)

    def _flip_top(self, tableau_index) -> None:
        pile = self.tableau[tableau_index]
        if pile and not pile[-1]["up"]:
            pile[-1]["up"] = True
            self._add_score(5)

    def _check_win(self) -> None:
        if sum(len(p) for p in self.foundations) == 52:
            self.won = True
            self._add_score(500)
            self._start_win()

    def try_move(self, source, index, dest) -> bool:
        """Move cards. dest is ('tableau', i), ('foundation', i), or None."""
        if dest is None or dest == source:
            return False
        self._remember()
        cards = self._take_from(source, index)
        if not cards:
            self.history.pop()
            return False
        dest_kind, di = dest
        if dest_kind == "tableau":
            ok = self._drop_tableau(cards, di)
        elif dest_kind == "foundation":
            ok = self._drop_foundation(cards, di)
        else:
            ok = False
        if not ok:
            self.history.pop()
            self._restore(source, cards)
            return False
        if source[0] == "tableau":
            self._flip_top(source[1])
        self._score_move(source, dest_kind)
        self.moves += 1
        self._check_win()
        return True

    def auto_foundation(self, source, index) -> bool:
        cards_peek = None
        if source[0] == "waste" and self.waste:
            cards_peek = self.waste[-1]
        elif source[0] == "tableau":
            pile = self.tableau[source[1]]
            if 0 <= index < len(pile):
                cards_peek = pile[index]
                if index != len(pile) - 1:
                    return False
        if not cards_peek:
            return False
        for i in range(4):
            if can_stack_foundation(cards_peek["rank"], cards_peek["suit"], self.foundations[i]):
                return self.try_move(source, index, ("foundation", i))
        return False

    def _locate(self, pos):
        if self._hit_stock(pos) and not self.drag:
            return ("stock", 0, 0)
        wrects = self._waste_draw_rect() or []
        if wrects and wrects[-1].collidepoint(pos):
            return ("waste", 0, len(self.waste) - 1)
        for i, rect in enumerate(self.found_rects):
            if rect.collidepoint(pos) and self.foundations[i]:
                return ("foundation", i, 0)
        # Tableau top-down so the nearest card wins.
        for i in range(7):
            rects = self._pile_rects(i)
            for index in range(len(rects) - 1, -1, -1):
                if rects[index].collidepoint(pos):
                    return ("tableau", i, index)
            # Empty column hit area
            empty = pygame.Rect(self.tab_x[i], self.tab_y, CW, CH)
            if not self.tableau[i] and empty.collidepoint(pos):
                return ("tableau", i, 0)
        for i, rect in enumerate(self.found_rects):
            if rect.collidepoint(pos):
                return ("foundation", i, 0)
        for i in range(7):
            column = pygame.Rect(self.tab_x[i], self.tab_y, CW, HEIGHT - self.tab_y - 70)
            if column.collidepoint(pos):
                return ("tableau", i, max(0, len(self.tableau[i]) - 1))
        return None

    def _start_drag(self, pos, source, index) -> None:
        kind, idx = source
        if kind == "waste":
            if not self.waste:
                return
            cards = [self.waste[-1]]
        elif kind == "foundation":
            if not self.foundations[idx]:
                return
            rank, suit = self.foundations[idx][-1]
            cards = [{"rank": rank, "suit": suit, "up": True}]
        else:
            pile = self.tableau[idx]
            if not pile or index >= len(pile) or not pile[index]["up"]:
                return
            cards = pile[index:]
            if not self._sequence_ok(cards):
                return
        self.drag = {
            "source": source,
            "index": index if kind == "tableau" else (len(self.waste) - 1 if kind == "waste" else 0),
            "cards": cards,
            "offset": (pos[0] - (self._origin_rect(source, index).x if kind == "tableau" else pos[0]), 0),
            "pos": pos,
        }
        # Keep cards in place until drop; drag stores a preview copy.
        # offset: mouse relative to card top-left
        rect = self._origin_rect(source, self.drag["index"])
        self.drag["offset"] = (pos[0] - rect.x, pos[1] - rect.y)

    def _origin_rect(self, source, index):
        kind, idx = source
        if kind == "waste":
            rects = self._waste_draw_rect() or [self.waste_rect]
            return rects[-1]
        if kind == "foundation":
            return self.found_rects[idx]
        rects = self._pile_rects(idx)
        if not rects:
            return pygame.Rect(self.tab_x[idx], self.tab_y, CW, CH)
        return rects[min(index, len(rects) - 1)]

    def _menu(self, action):
        if action == "exit":
            return "back"
        if action == "deal":
            self.history = []
            self.deal(draw_n=self.draw_n)
        elif action == "undo":
            self.undo()
        elif action == "deck":
            self.menu.open_modal("Deck back", [
                ("back-blue", "Blue deck"),
                ("back-red", "Red deck"),
                ("back-green", "Green deck"),
                ("close", "Cancel"),
            ])
        elif action == "options":
            self._options_modal()
        elif action == "about":
            self.menu.open_modal("About Solitaire", [
                ("close", "Klondike by Zwiegnet. Close"),
            ])
        elif action.startswith("back-"):
            self.back = action.split("-", 1)[1]
            self._persist()
            self.menu.close_modal()
        elif action == "opt-draw1":
            self.deal(draw_n=1)
        elif action == "opt-draw3":
            self.deal(draw_n=3)
        elif action in ("opt-standard", "opt-vegas", "opt-none"):
            self.scoring = action.split("-", 1)[1]
            self._persist()
            self._options_modal()
        elif action == "opt-timed":
            self.timed = not self.timed
            self.started_at = __import__("time").monotonic() if self.timed else None
            self._persist()
            self._options_modal()
        elif action == "opt-status":
            self.status_bar = not self.status_bar
            self._persist()
            self._options_modal()
        elif action == "opt-outline":
            self.outline_drag = not self.outline_drag
            self._persist()
            self._options_modal()
        elif action == "opt-keep":
            self.keep_score = not self.keep_score
            self._persist()
            self._options_modal()
        return None

    def _options_modal(self) -> None:
        mark = lambda on: "On" if on else "Off"
        self.menu.open_modal("Options", [
            ("opt-draw1", "Draw " + ("One  [x]" if self.draw_n == 1 else "One")),
            ("opt-draw3", "Draw " + ("Three  [x]" if self.draw_n == 3 else "Three")),
            ("opt-standard", "Standard scoring" + ("  [x]" if self.scoring == "standard" else "")),
            ("opt-vegas", "Vegas scoring" + ("  [x]" if self.scoring == "vegas" else "")),
            ("opt-none", "No scoring" + ("  [x]" if self.scoring == "none" else "")),
            ("opt-timed", f"Timed game  [{mark(self.timed)}]"),
            ("opt-status", f"Status bar  [{mark(self.status_bar)}]"),
            ("opt-outline", f"Outline dragging  [{mark(self.outline_drag)}]"),
            ("opt-keep", f"Keep Vegas score  [{mark(self.keep_score)}]"),
            ("close", "Close"),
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
            self.history = []
            self.deal(draw_n=self.draw_n)
            return None
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_z, pygame.K_BACKSPACE):
            self.undo()
            return None
        if event.type == pygame.KEYDOWN and event.key == pygame.K_d:
            self.deal(draw_n=1 if self.draw_n == 3 else 3)
            return None
        if event.type == pygame.KEYDOWN and event.key == pygame.K_b:
            self.back = "red" if self.back == "blue" else "blue"
            self._persist()
            return None
        if event.type == pygame.KEYDOWN and event.key == pygame.K_t:
            self.timed = not self.timed
            self.started_at = __import__("time").monotonic() if self.timed else None
            self._persist()
            return None
        if event.type == pygame.KEYDOWN and event.key == pygame.K_n:
            self.scoring = "none" if self.scoring == "standard" else "standard"
            self._persist()
            return None
        if event.type == pygame.KEYDOWN and event.key == pygame.K_u:
            self.status_bar = not self.status_bar
            self._persist()
            return None
        if self.won:
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            now = pygame.time.get_ticks()
            hit = self._locate(event.pos)
            if hit and hit[0] == "stock":
                self.draw_cards()
                self._last_click = None
                return None
            if hit and hit[0] in ("waste", "tableau", "foundation"):
                source = (hit[0], hit[1])
                index = hit[2]
                prev = getattr(self, "_last_click", None)
                if prev and now - prev[0] < 400 and prev[1] == (source, index):
                    self.auto_foundation(source, index)
                    self._last_click = None
                    self.drag = None
                    return None
                self._last_click = (now, (source, index))
                self._start_drag(event.pos, source, index)
        elif event.type == pygame.MOUSEMOTION and self.drag:
            self.drag["pos"] = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drag:
            dest_hit = self._locate(event.pos)
            source = self.drag["source"]
            index = self.drag["index"]
            self.drag = None
            if dest_hit and dest_hit[0] in ("tableau", "foundation"):
                # Dropping back on the same tableau card is not a move.
                dest = (dest_hit[0], dest_hit[1])
                if dest != source:
                    self.try_move(source, index, dest)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            hit = self._locate(event.pos)
            if hit and hit[0] in ("waste", "tableau"):
                self.auto_foundation((hit[0], hit[1]), hit[2])
        return None

    def update(self, dt):
        if not self.won:
            return
        for bit in self.win_bits:
            bit["vy"] += 900 * dt
            bit["x"] += bit["vx"] * dt
            bit["y"] += bit["vy"] * dt
            if bit["y"] > HEIGHT - 80:
                bit["y"] = HEIGHT - 80
                bit["vy"] *= -0.72
                bit["vx"] *= 0.98
        if self.win_bits and len(self.win_bits) < 52 and random.random() < 0.4:
            self._spawn_win_card()

    def _start_win(self) -> None:
        self.win_bits = []
        for _ in range(8):
            self._spawn_win_card()

    def _spawn_win_card(self) -> None:
        suit = SUITS[len(self.win_bits) % 4]
        rank = (len(self.win_bits) % 13) + 1
        self.win_bits.append(
            {
                "rank": rank,
                "suit": suit,
                "x": random.randrange(80, WIDTH - 120),
                "y": CHROME_H + 20,
                "vx": random.uniform(-180, 180),
                "vy": random.uniform(-80, 40),
            }
        )

    def prepare_demo(self) -> None:
        self.deal(seed=4, draw_n=3)
        self.draw_cards()
        # Keep a court card in view so the table shows a face, not only pips.
        shown = [card for pile in self.tableau for card in pile if card["up"] and card["rank"] > 10]
        if self.waste and self.waste[-1]["rank"] > 10:
            shown.append(self.waste[-1])
        if not shown:
            for pile in self.tableau:
                if pile and pile[-1]["up"]:
                    pile[-1]["rank"] = 13
                    pile[-1]["suit"] = "hearts"
                    break
        # Play a legal waste-to-tableau or foundation move when one exists so
        # the screenshot is a game in progress, not only a fresh deal.
        if self.waste:
            card = self.waste[-1]
            for i, pile in enumerate(self.tableau):
                if not pile and card["rank"] == 13:
                    self.try_move(("waste", 0), len(self.waste) - 1, ("tableau", i))
                    return
                if pile and pile[-1]["up"] and can_stack_tableau(card["rank"], card["suit"], pile[-1]["rank"], pile[-1]["suit"]):
                    self.try_move(("waste", 0), len(self.waste) - 1, ("tableau", i))
                    return
            for i in range(4):
                if can_stack_foundation(card["rank"], card["suit"], self.foundations[i]):
                    self.try_move(("waste", 0), len(self.waste) - 1, ("foundation", i))
                    return

    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, (18, 78, 48), rect, border_radius=8)
        back = pygame.Rect(rect.centerx - 28, rect.y + 28, 36, 50)
        front = back.move(22, 16)
        self._draw_back(surf, back)
        self._draw_face(surf, front, 1, "hearts", mini=True)

    def _draw_back(self, surf, rect) -> None:
        image = deck_back(self.back, (rect.w, rect.h))
        surf.blit(image, rect.topleft)
        pygame.draw.rect(surf, (250, 250, 246), rect, 2, border_radius=4)

    def _draw_pip(self, surf, suit, center, scale, pale=False) -> None:
        if pale:
            color = (186, 214, 170)
        else:
            color = RED_SUIT if is_red(suit) else INK
        x, y = center
        s = scale
        if suit == "hearts":
            pygame.draw.circle(surf, color, (int(x - s * 0.35), int(y - s * 0.15)), int(s * 0.38))
            pygame.draw.circle(surf, color, (int(x + s * 0.35), int(y - s * 0.15)), int(s * 0.38))
            pygame.draw.polygon(
                surf,
                color,
                [(x - s * 0.72, y - s * 0.05), (x + s * 0.72, y - s * 0.05), (x, y + s * 0.85)],
            )
        elif suit == "diamonds":
            pygame.draw.polygon(
                surf,
                color,
                [(x, y - s), (x + s * 0.62, y), (x, y + s), (x - s * 0.62, y)],
            )
        elif suit == "spades":
            pygame.draw.circle(surf, color, (int(x - s * 0.32), int(y + s * 0.15)), int(s * 0.36))
            pygame.draw.circle(surf, color, (int(x + s * 0.32), int(y + s * 0.15)), int(s * 0.36))
            pygame.draw.polygon(surf, color, [(x, y - s * 0.95), (x - s * 0.55, y + s * 0.2), (x + s * 0.55, y + s * 0.2)])
            pygame.draw.polygon(surf, color, [(x - s * 0.16, y + s * 0.2), (x + s * 0.16, y + s * 0.2), (x, y + s)])
        else:
            radius = max(4, int(s * 0.46))
            pygame.draw.circle(surf, color, (int(x), int(y - radius * 0.55)), radius)
            pygame.draw.circle(surf, color, (int(x - radius * 0.72), int(y + radius * 0.2)), radius)
            pygame.draw.circle(surf, color, (int(x + radius * 0.72), int(y + radius * 0.2)), radius)
            pygame.draw.polygon(
                surf,
                color,
                [(x - radius * 0.28, y + radius * 0.15), (x + radius * 0.28, y + radius * 0.15), (x, y + radius * 1.7)],
            )

    def _pip_spots(self, rank):
        # Normalized centers for a classic pip grid, y grows downward.
        col = (-0.28, 0.28)
        rows = (-0.36, -0.12, 0.12, 0.36)
        if rank == 1:
            return [(0, 0, False)]
        if rank == 2:
            return [(0, rows[0], False), (0, rows[3], True)]
        if rank == 3:
            return [(0, rows[0], False), (0, 0, False), (0, rows[3], True)]
        spots = []
        if rank >= 4:
            spots += [(col[0], rows[0], False), (col[1], rows[0], False), (col[0], rows[3], True), (col[1], rows[3], True)]
        if rank in (5, 7, 9, 10) or rank >= 9:
            if rank in (5, 9):
                spots.append((0, 0, False))
        if rank >= 6:
            spots += [(col[0], rows[1], False), (col[1], rows[1], False)]
        if rank >= 7:
            spots.append((0, rows[1] * 0.15 if rank == 7 else -0.02, False))
        if rank >= 8:
            spots += [(col[0], rows[2], True), (col[1], rows[2], True)]
        if rank == 9:
            spots.append((0, 0, False))
        if rank == 10:
            spots += [(0, rows[0] * 0.45, False), (0, rows[3] * 0.45, True)]
        if rank > 10:
            return [(0, 0.05, False)]
        return spots

    def _draw_index(self, surf, rect, rank, suit, mini=False) -> None:
        color = RED_SUIT if is_red(suit) else INK
        size = 11 if mini else 16
        label = font(size, bold=True).render(RANKS[rank], True, color)
        surf.blit(label, (rect.x + 3, rect.y + 1))
        self._draw_pip(surf, suit, (rect.x + (8 if mini else 10), rect.y + (14 if mini else 20)), 4 if mini else 6)
        if mini:
            return
        turned = pygame.transform.rotate(label, 180)
        surf.blit(turned, (rect.right - turned.get_width() - 3, rect.bottom - turned.get_height() - 1))
        pip = pygame.Surface((18, 18), pygame.SRCALPHA)
        self._draw_pip(pip, suit, (9, 8), 5)
        pip = pygame.transform.rotate(pip, 180)
        surf.blit(pip, (rect.right - 20, rect.bottom - 24))

    def _draw_court(self, surf, rect, rank, suit) -> None:
        panel = rect.inflate(-16, -26)
        panel.y += 2
        half_h = max(8, panel.h // 2)
        letter = {11: "J", 12: "Q", 13: "K"}.get(rank, "K")
        half = court_half(letter, is_red(suit), (panel.w, half_h))
        clip = surf.get_clip()
        surf.set_clip(panel)
        surf.blit(half, panel.topleft)
        surf.blit(pygame.transform.flip(half, False, True), (panel.x, panel.y + half_h))
        surf.set_clip(clip)
        band = pygame.Rect(panel.x, panel.centery - 7, panel.w, 14)
        pygame.draw.rect(surf, (252, 248, 242), band)
        self._draw_pip(surf, suit, band.center, 7)

    def _draw_face(self, surf, rect, rank, suit, mini=False) -> None:
        pygame.draw.rect(surf, (0, 50, 20), rect.move(2, 2), border_radius=4)
        pygame.draw.rect(surf, (252, 250, 246), rect, border_radius=4)
        pygame.draw.rect(surf, (36, 36, 36), rect, 1, border_radius=4)
        self._draw_index(surf, rect, rank, suit, mini=mini)
        if mini:
            self._draw_pip(surf, suit, (rect.centerx, rect.centery + 4), 8)
            return
        if rank > 10:
            self._draw_court(surf, rect, rank, suit)
            return
        scale = 8 if rank < 8 else 6
        for px, py, _flip in self._pip_spots(rank):
            cx = rect.centerx + int(px * (rect.w - 28))
            cy = rect.centery + int(py * (rect.h - 36))
            self._draw_pip(surf, suit, (cx, cy), scale)

    def _draw_card(self, surf, rect, card) -> None:
        if card["up"]:
            self._draw_face(surf, rect, card["rank"], card["suit"])
        else:
            self._draw_back(surf, rect)

    def draw(self, surf) -> None:
        from ..classicui import GRAY, bevel

        surf.fill((0, 108, 32))
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(shade, (0, 0, 0, 40), shade.get_rect(), 28)
        surf.blit(shade, (0, 0))
        self.menu.draw(surf, checked=set())
        # Stock
        if self.stock:
            self._draw_back(surf, self.stock_rect)
            n = font(14, bold=True).render(str(len(self.stock)), True, PRIMARY)
            surf.blit(n, (self.stock_rect.x + 6, self.stock_rect.bottom - 20))
        else:
            pygame.draw.rect(surf, (10, 60, 40), self.stock_rect, 2, border_radius=6)
            hint = font(14).render("Recycle" if self.waste else "Empty", True, CREAM)
            surf.blit(hint, hint.get_rect(center=self.stock_rect.center))
        if not self.waste:
            pygame.draw.rect(surf, (10, 60, 40), self.waste_rect, 2, border_radius=6)
        else:
            rects = self._waste_draw_rect()
            shown = self.waste[-len(rects):]
            skip = set()
            if self.drag and self.drag["source"][0] == "waste":
                skip.add(id(shown[-1]))
            for card, rect in zip(shown, rects):
                if id(card) in skip:
                    continue
                self._draw_card(surf, rect, card)
        for i, rect in enumerate(self.found_rects):
            pygame.draw.rect(surf, (0, 78, 22), rect, border_radius=8)
            pygame.draw.rect(surf, (190, 220, 170), rect, 2, border_radius=8)
            if self.foundations[i]:
                rank, suit = self.foundations[i][-1]
                if not (self.drag and self.drag["source"] == ("foundation", i)):
                    self._draw_face(surf, rect, rank, suit)
            else:
                self._draw_pip(surf, SUITS[i], rect.center, 16, pale=True)
        dragging_from = None
        if self.drag and self.drag["source"][0] == "tableau":
            dragging_from = (self.drag["source"][1], self.drag["index"])
        for i, pile in enumerate(self.tableau):
            rects = self._pile_rects(i)
            if not pile:
                empty = pygame.Rect(self.tab_x[i], self.tab_y, CW, CH)
                pygame.draw.rect(surf, (10, 70, 48), empty, 1, border_radius=6)
            for index, (card, rect) in enumerate(zip(pile, rects)):
                if dragging_from and dragging_from[0] == i and index >= dragging_from[1]:
                    continue
                self._draw_card(surf, rect, card)
        if self.drag:
            ox, oy = self.drag["offset"]
            x = self.drag["pos"][0] - ox
            y = self.drag["pos"][1] - oy
            for n, card in enumerate(self.drag["cards"]):
                rect = pygame.Rect(x, y + n * 22, CW, CH)
                if self.outline_drag:
                    pygame.draw.rect(surf, (255, 255, 240), rect, 2, border_radius=4)
                else:
                    self._draw_card(surf, rect, card)
        for bit in self.win_bits:
            self._draw_face(surf, pygame.Rect(bit["x"], bit["y"], CW, CH), bit["rank"], bit["suit"])
        if self.status_bar:
            bar = pygame.Rect(0, HEIGHT - 36, WIDTH, 36)
            pygame.draw.rect(surf, (0, 70, 20), bar)
            elapsed = 0
            if self.timed and self.started_at:
                elapsed = int(__import__("time").monotonic() - self.started_at)
            clock = f"{elapsed // 60:02d}:{elapsed % 60:02d}" if self.timed else "--:--"
            left = font(20, bold=True).render(f"Score {self.score}", True, CREAM)
            mid = font(20, bold=True).render(clock, True, CREAM)
            right = font(20, bold=True).render(f"Moves {self.moves}", True, CREAM)
            surf.blit(left, (24, HEIGHT - 30))
            surf.blit(mid, mid.get_rect(midtop=(WIDTH // 2, HEIGHT - 30)))
            surf.blit(right, (WIDTH - right.get_width() - 24, HEIGHT - 30))
        if self.won:
            banner = font(36, bold=True).render("The tableau is clear", True, GOLD)
            surf.blit(banner, banner.get_rect(center=(WIDTH // 2, 80)))
        self.menu.draw(surf)

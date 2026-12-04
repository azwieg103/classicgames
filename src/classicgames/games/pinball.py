"""Cadet Pinball — an original space-cadet style table.

Flippers, bumpers, drop targets, a launch lane, and a plunger. The table
layout, mission names, and art are original. Nothing here is taken from
the commercial Space Cadet table.
"""

from __future__ import annotations

import math

import pygame

from ..theme import (
    BG,
    BG_CODE,
    BORDER,
    CHROME_H,
    GOLD,
    HEIGHT,
    INK,
    MARK_GREEN,
    MUTED,
    PRIMARY,
    TEXT,
    WIDTH,
    draw_chrome,
    font,
)

GRAVITY = 980.0
BALL_R = 8


def _clamp(value, lo, hi):
    return lo if value < lo else hi if value > hi else value


def collide_circle_segment(ball, a, b, rest=0.55, push=None):
    """Push a ball out of a segment and reflect its velocity.

    `push` is an optional (vx, vy) of the surface itself (a moving flipper).
    Returns True when the ball was overlapping the segment.
    """
    ax, ay = a
    bx, by = b
    abx, aby = bx - ax, by - ay
    ab2 = abx * abx + aby * aby
    if ab2 <= 1e-6:
        return False
    t = ((ball["x"] - ax) * abx + (ball["y"] - ay) * aby) / ab2
    t = _clamp(t, 0.0, 1.0)
    cx, cy = ax + abx * t, ay + aby * t
    dx, dy = ball["x"] - cx, ball["y"] - cy
    dist2 = dx * dx + dy * dy
    radius = ball["r"]
    if dist2 >= radius * radius or dist2 <= 1e-8:
        return False
    dist = math.sqrt(dist2)
    nx, ny = dx / dist, dy / dist
    ball["x"] += nx * (radius - dist)
    ball["y"] += ny * (radius - dist)
    svx, svy = push if push else (0.0, 0.0)
    rel = (ball["vx"] - svx) * nx + (ball["vy"] - svy) * ny
    if rel < 0:
        ball["vx"] -= (1 + rest) * rel * nx
        ball["vy"] -= (1 + rest) * rel * ny
    return True


class Pinball:
    name = "pinball"

    def __init__(self):
        self._build_table()
        self.reset()

    def _build_table(self) -> None:
        # Playfield in its own coordinate space, drawn translated.
        self.origin = (300, CHROME_H + 8)
        self.tw, self.th = 430, 640
        self.walls = [
            ((18, 80), (18, 560)),
            ((18, 80), (80, 28)),
            ((80, 28), (250, 18)),
            ((250, 18), (360, 28)),
            ((360, 28), (348, 150)),
            ((412, 70), (412, 620)),
            ((348, 180), (348, 600)),
            ((348, 170), (300, 80)),
            ((18, 560), (70, 610)),
            ((360, 560), (300, 610)),
            ((70, 610), (70, 640)),
            ((300, 610), (300, 640)),
            ((110, 640), (200, 660)),
            ((230, 660), (320, 640)),
        ]
        self.bumpers = [
            {"x": 150, "y": 210, "r": 28, "points": 100},
            {"x": 250, "y": 180, "r": 28, "points": 100},
            {"x": 210, "y": 280, "r": 24, "points": 250},
        ]
        letters = list("CADET")
        self.targets = []
        for i, letter in enumerate(letters):
            x = 90 + i * 48
            self.targets.append({"x": x, "y": 130, "w": 36, "h": 12, "letter": letter, "down": False, "points": 500})
        self.left_pivot = (130, 575)
        self.right_pivot = (292, 575)
        self.flip_len = 78

    def reset(self) -> None:
        self.score = 0
        self.balls = 3
        self.ball = {"x": 380, "y": 560, "vx": 0.0, "vy": 0.0, "r": BALL_R}
        self.locked = True
        self.power = 0.0
        self.charging = False
        self.left = False
        self.right = False
        self.left_angle = 0.50
        self.right_angle = math.pi - 0.50
        self.left_omega = 0.0
        self.right_omega = 0.0
        self.mission = 1
        self.multi = 1
        self.multi_time = 0.0
        self.flash = []
        self.message = "Hold Space, then launch"
        for target in self.targets:
            target["down"] = False
        self.state = "play"

    def _flipper_tip(self, pivot, angle):
        return (pivot[0] + math.cos(angle) * self.flip_len, pivot[1] + math.sin(angle) * self.flip_len)

    def _update_flipper(self, angle, omega_box, active, rest, raised, dt):
        target = raised if active else rest
        prev = angle
        speed = 14.0
        if target > angle:
            angle = min(target, angle + speed * dt)
        else:
            angle = max(target, angle - speed * dt)
        omega = (angle - prev) / dt if dt else 0.0
        return angle, omega

    def _surface_velocity(self, pivot, omega, point):
        rx, ry = point[0] - pivot[0], point[1] - pivot[1]
        return (-omega * ry, omega * rx)

    def step(self, dt, left=False, right=False, charging=False, release=False) -> None:
        if self.state != "play" or self.balls <= 0:
            return
        dt = min(dt, 0.03)
        self.left = left
        self.right = right
        sub = 3
        h = dt / sub
        if self.locked:
            self.charging = charging
            if charging:
                self.power = min(1.0, self.power + dt * 0.8)
            if release and self.power > 0.02:
                self.locked = False
                self.ball["vy"] = -980 - 620 * self.power
                self.ball["vx"] = -40
                self.power = 0.0
                self.charging = False
                self.message = "Launch lane clear"
            else:
                self.ball["x"], self.ball["y"] = 380, 560 - self.power * 24
                self.ball["vx"] = self.ball["vy"] = 0.0
        for _ in range(sub):
            if not self.locked:
                self.ball["vy"] += GRAVITY * h
                self.ball["x"] += self.ball["vx"] * h
                self.ball["y"] += self.ball["vy"] * h
            self.left_angle, self.left_omega = self._update_flipper(
                self.left_angle, None, left, 0.55, -0.55, h
            )
            self.right_angle, self.right_omega = self._update_flipper(
                self.right_angle, None, right, math.pi - 0.55, math.pi + 0.55, h
            )
            for a, b in self.walls:
                collide_circle_segment(self.ball, a, b, rest=0.45)
            for name, pivot, angle, omega in (
                ("L", self.left_pivot, self.left_angle, self.left_omega),
                ("R", self.right_pivot, self.right_angle, self.right_omega),
            ):
                tip = self._flipper_tip(pivot, angle)
                mid = ((pivot[0] + tip[0]) / 2, (pivot[1] + tip[1]) / 2)
                push = self._surface_velocity(pivot, omega, mid)
                collide_circle_segment(self.ball, pivot, tip, rest=0.35, push=push)
            if not self.locked:
                self._bumpers()
                self._targets()
            speed = math.hypot(self.ball["vx"], self.ball["vy"])
            if speed > 1100:
                scale = 1100 / speed
                self.ball["vx"] *= scale
                self.ball["vy"] *= scale
        self._drain_and_relock()
        if self.multi_time > 0:
            self.multi_time -= dt
            if self.multi_time <= 0:
                self.multi = 1
        self.flash = [(x, y, t - dt, text) for x, y, t, text in self.flash if t - dt > 0]

    def _add(self, points, x, y) -> None:
        gained = points * self.multi
        self.score += gained
        self.flash.append((x, y, 0.8, str(gained)))

    def _bumpers(self) -> None:
        ball = self.ball
        for bumper in self.bumpers:
            dx, dy = ball["x"] - bumper["x"], ball["y"] - bumper["y"]
            dist = math.hypot(dx, dy)
            limit = ball["r"] + bumper["r"]
            if dist < limit and dist > 1e-4:
                nx, ny = dx / dist, dy / dist
                ball["x"] = bumper["x"] + nx * limit
                ball["y"] = bumper["y"] + ny * limit
                rel = ball["vx"] * nx + ball["vy"] * ny
                if rel < 0:
                    ball["vx"] -= 1.8 * rel * nx
                    ball["vy"] -= 1.8 * rel * ny
                # Kick so a slow rest never sticks inside a bumper.
                ball["vx"] += nx * 80
                ball["vy"] += ny * 80
                self._add(bumper["points"], bumper["x"], bumper["y"] - 30)

    def _targets(self) -> None:
        ball = self.ball
        for target in self.targets:
            if target["down"]:
                continue
            rect_hit = (
                target["x"] - 4 <= ball["x"] <= target["x"] + target["w"] + 4
                and target["y"] - 4 <= ball["y"] <= target["y"] + target["h"] + ball["r"]
            )
            if rect_hit:
                target["down"] = True
                ball["vy"] = abs(ball["vy"]) + 40
                self._add(target["points"], target["x"], target["y"] - 16)
                if all(item["down"] for item in self.targets):
                    self.mission += 1
                    self.multi = 2
                    self.multi_time = 20
                    self.message = f"Mission {self.mission - 1} logged"
                    for item in self.targets:
                        item["down"] = False

    def _drain_and_relock(self) -> None:
        ball = self.ball
        in_lane = 352 < ball["x"] < 408 and ball["y"] > 500
        if in_lane and ball["vy"] > 0 and ball["y"] > 555 and not self.locked:
            self.locked = True
            ball["vx"] = ball["vy"] = 0
            ball["x"], ball["y"] = 380, 560
            self.message = "Ball returned. Launch again."
            return
        drained = ball["y"] > self.th - 8 and 90 < ball["x"] < 340
        escaped = ball["y"] > self.th + 30 or ball["x"] < -20 or ball["x"] > self.tw + 20
        if drained or escaped:
            self.balls -= 1
            if self.balls <= 0:
                self.state = "over"
                self.message = "Cadet watch ended"
                self.locked = False
            else:
                self.ball = {"x": 380, "y": 560, "vx": 0.0, "vy": 0.0, "r": BALL_R}
                self.locked = True
                self.power = 0.0
                self.message = f"Ball lost. {self.balls} remaining."

    def rank_title(self) -> str:
        if self.score >= 60000:
            return "Captain"
        if self.score >= 30000:
            return "Commander"
        if self.score >= 15000:
            return "Lieutenant"
        if self.score >= 5000:
            return "Ensign"
        return "Cadet"

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "back"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.reset()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and self.state == "over":
            self.reset()
        return None

    def update(self, dt):
        keys = pygame.key.get_pressed()
        left = keys[pygame.K_LEFT] or keys[pygame.K_a] or keys[pygame.K_LSHIFT]
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d] or keys[pygame.K_RSHIFT]
        charging = keys[pygame.K_SPACE] and self.locked and self.state == "play"
        release = self.charging and not keys[pygame.K_SPACE]
        self.step(dt, left=left, right=right, charging=charging or self.charging and keys[pygame.K_SPACE], release=release)
        if keys[pygame.K_SPACE] and self.locked:
            self.charging = True

    def prepare_demo(self) -> None:
        self.reset()
        self.step(0.05, charging=True)
        self.power = 0.85
        self.step(0.05, release=True)
        # Play the ball into the table, nudging a flipper as it arrives.
        for i in range(80):
            self.step(1 / 60, left=i in range(40, 55), right=i in range(48, 70))
        self.ball = {"x": 188, "y": 360, "vx": 90.0, "vy": -30.0, "r": BALL_R}
        self.locked = False
        self.score = max(self.score, 850)
        self.message = "Ball in play"

    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, (10, 24, 48), rect, border_radius=8)
        inset = rect.inflate(-36, -28)
        pygame.draw.rect(surf, (16, 40, 70), inset, border_radius=8)
        pygame.draw.circle(surf, PRIMARY, (inset.centerx - 16, inset.y + 36), 8)
        pygame.draw.circle(surf, GOLD, (inset.centerx + 18, inset.y + 28), 7)
        pygame.draw.line(surf, PRIMARY, (inset.x + 20, inset.bottom - 24), (inset.centerx, inset.bottom - 36), 4)
        pygame.draw.line(surf, PRIMARY, (inset.right - 20, inset.bottom - 24), (inset.centerx, inset.bottom - 36), 4)
        pygame.draw.circle(surf, TEXT, (inset.centerx, inset.centery), 5)

    def _to_screen(self, x, y):
        return (self.origin[0] + x, self.origin[1] + y)

    def draw(self, surf) -> None:
        surf.fill(BG)
        draw_chrome(surf, "Cadet Pinball", "Arrows flip   Space launches   R resets   Esc menu")
        ox, oy = self.origin
        table = pygame.Rect(ox, oy, self.tw, self.th)
        pygame.draw.rect(surf, (8, 18, 38), table, border_radius=18)
        pygame.draw.rect(surf, MARK_GREEN, table, 3, border_radius=18)
        # Stars and a small original planet, not a copied backglass.
        rng = pygame.math.Vector2
        for i, (sx, sy) in enumerate(((40, 50), (120, 40), (200, 60), (280, 36), (90, 100), (240, 90))):
            px, py = self._to_screen(sx, sy)
            pygame.draw.circle(surf, (180, 220, 255) if i % 2 == 0 else GOLD, (px, py), 2)
        planet = self._to_screen(70, 70)
        pygame.draw.circle(surf, (40, 80, 120), planet, 16)
        pygame.draw.circle(surf, PRIMARY, planet, 16, 2)
        for a, b in self.walls:
            pygame.draw.line(surf, (120, 200, 170), self._to_screen(*a), self._to_screen(*b), 3)
        for bumper in self.bumpers:
            center = self._to_screen(bumper["x"], bumper["y"])
            pygame.draw.circle(surf, (20, 60, 50), center, bumper["r"])
            pygame.draw.circle(surf, PRIMARY, center, bumper["r"], 3)
            pygame.draw.circle(surf, GOLD, center, 6)
        for target in self.targets:
            rect = pygame.Rect(0, 0, target["w"], target["h"])
            rect.topleft = self._to_screen(target["x"], target["y"])
            color = (40, 50, 60) if target["down"] else PRIMARY
            pygame.draw.rect(surf, color, rect, border_radius=3)
            if not target["down"]:
                glyph = font(12, bold=True).render(target["letter"], True, INK)
                surf.blit(glyph, glyph.get_rect(center=rect.center))
        for pivot, angle in ((self.left_pivot, self.left_angle), (self.right_pivot, self.right_angle)):
            tip = self._flipper_tip(pivot, angle)
            pygame.draw.line(surf, GOLD, self._to_screen(*pivot), self._to_screen(*tip), 8)
            pygame.draw.circle(surf, GOLD, self._to_screen(*pivot), 6)
        if self.state == "play":
            center = self._to_screen(self.ball["x"], self.ball["y"])
            pygame.draw.circle(surf, (230, 240, 245), center, BALL_R)
            pygame.draw.circle(surf, PRIMARY, center, BALL_R, 2)
        # Plunger
        plunger = pygame.Rect(0, 0, 18, 28 + int(self.power * 24))
        plunger.midtop = self._to_screen(380, 575)
        pygame.draw.rect(surf, (180, 190, 200), plunger, border_radius=4)
        for x, y, _t, text in self.flash:
            label = font(16, bold=True).render(text, True, GOLD)
            surf.blit(label, self._to_screen(x, y))
        panel = pygame.Rect(36, CHROME_H + 16, 240, 520)
        pygame.draw.rect(surf, BG_CODE, panel, border_radius=12)
        pygame.draw.rect(surf, BORDER, panel, 1, border_radius=12)
        lines = [
            ("CADET TABLE", PRIMARY, 22, True),
            (f"Score  {self.score}", TEXT, 20, True),
            (f"Balls  {max(0, self.balls)}", TEXT, 20, False),
            (f"Rank  {self.rank_title()}", GOLD, 20, True),
            (f"Mission  {self.mission}", PRIMARY, 18, False),
            ("Multiplier  x" + str(self.multi), TEXT, 18, False),
            (self.message, MUTED, 16, False),
        ]
        y = panel.y + 18
        for text, color, size, bold in lines:
            img = font(size, bold=bold).render(text, True, color)
            surf.blit(img, (panel.x + 16, y))
            y += size + 14
        help_lines = (
            "Left arrow raises the port flipper.",
            "Right arrow raises the starboard flipper.",
            "Hold Space to charge the plunger.",
            "Drop every CADET target to log a mission.",
        )
        y += 8
        for line in help_lines:
            img = font(15).render(line, True, MUTED)
            surf.blit(img, (panel.x + 16, y))
            y += 22
        if self.state == "over":
            over = font(28, bold=True).render("Watch complete", True, GOLD)
            surf.blit(over, over.get_rect(center=table.center))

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
        from ..settings import load

        prefs = load("pinball", {
            "sound": True,
            "players": 1,
            "controls": {"left": "K_LEFT", "right": "K_RIGHT", "plunge": "K_SPACE"},
            "high_scores": [],
        })
        self.sound = bool(prefs.get("sound", True))
        self.players = max(1, min(4, int(prefs.get("players", 1) or 1)))
        self.controls = prefs.get("controls") or {"left": "K_LEFT", "right": "K_RIGHT", "plunge": "K_SPACE"}
        self.high_scores = list(prefs.get("high_scores") or [])
        from ..classicui import MenuBar
        self.menu = MenuBar([
            ("Game", [
                ("new", "New game"),
                ("sound", "Sound"),
                (None, None),
                ("players-1", "1 Player"),
                ("players-2", "2 Players"),
                ("players-3", "3 Players"),
                ("players-4", "4 Players"),
                ("scores", "High scores..."),
                (None, None),
                ("exit", "Exit"),
            ]),
            ("Help", [("about", "About Cadet Pinball"), ("controls", "Controls")]),
        ])
        self._build_table()
        self.reset()

    def _persist(self) -> None:
        from ..settings import save

        save("pinball", {
            "sound": self.sound,
            "players": self.players,
            "controls": self.controls,
            "high_scores": self.high_scores[:10],
        })

    def _build_table(self) -> None:
        # Playfield in its own coordinate space, drawn translated.
        self.origin = (300, CHROME_H + 8)
        self.tw, self.th = 430, 640
        self.walls = [
            ((18, 16), (18, 600)),
            ((18, 16), (412, 16)),
            ((412, 16), (412, 630)),
            ((18, 560), (78, 610)),
            ((352, 560), (292, 610)),
            ((78, 610), (78, 650)),
            ((292, 610), (292, 650)),
            ((348, 120), (348, 620)),
            ((412, 90), (360, 36)),
            ((360, 36), (250, 100)),
            ((110, 648), (200, 670)),
            ((230, 670), (320, 648)),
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
        self.on_ramp = None
        self.ramp_t = 0.0
        self.bumper_hits = 0
        self.ramps_done = set()
        self.mission_name = "Launch Drill"
        for target in self.targets:
            target["down"] = False
        self.state = "play"

    def _flipper_tip(self, pivot, angle):
        return (pivot[0] + math.cos(angle) * self.flip_len, pivot[1] + math.sin(angle) * self.flip_len)

    def _update_flipper(self, angle, omega_box, active, rest, raised, dt):
        target = raised if active else rest
        prev = angle
        speed = 22.0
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
        if self.locked:
            self.charging = charging
            if charging:
                self.power = min(1.0, self.power + dt * 0.8)
            if release and self.power > 0.02:
                self.locked = False
                # Straight up the lane. The lane roof turns the ball onto the table.
                self.ball["vy"] = -(640 + 360 * self.power)
                self.ball["vx"] = 0.0
                self.ball["x"] = 380
                self.power = 0.0
                self.charging = False
                self.message = "Launch lane clear"
            else:
                self.ball["x"], self.ball["y"] = 380, 560 - self.power * 24
                self.ball["vx"] = self.ball["vy"] = 0.0
        speed = math.hypot(self.ball["vx"], self.ball["vy"]) + 240
        steps = 8 if self.locked else max(8, min(48, int(speed * dt / 3.0) + 1))
        h = dt / steps
        for _ in range(steps):
            if self.on_ramp and not self.locked:
                self._ride_ramp(h)
                self._contain()
                continue
            if not self.locked:
                self.ball["vy"] += GRAVITY * h
                self.ball["x"] += self.ball["vx"] * h
                self.ball["y"] += self.ball["vy"] * h
                self._check_ramp_entry()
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
                self._contain()
            speed_now = math.hypot(self.ball["vx"], self.ball["vy"])
            if speed_now > 980:
                scale = 980 / speed_now
                self.ball["vx"] *= scale
                self.ball["vy"] *= scale
        self._drain_and_relock()
        if self.multi_time > 0:
            self.multi_time -= dt
            if self.multi_time <= 0:
                self.multi = 1
        self.flash = [(x, y, t - dt, text) for x, y, t, text in self.flash if t - dt > 0]

    def _contain(self) -> None:
        """Keep the ball inside the cabinet. Only the flipper gap can drain it."""
        ball = self.ball
        radius = ball["r"]
        left, right, top = 18 + radius, 412 - radius, 16 + radius
        if ball["x"] < left:
            ball["x"] = left
            ball["vx"] = abs(ball["vx"]) * 0.45
        if ball["x"] > right:
            ball["x"] = right
            ball["vx"] = -abs(ball["vx"]) * 0.45
        if ball["y"] < top:
            ball["y"] = top
            ball["vy"] = abs(ball["vy"]) * 0.45
        floor = self.th - radius
        in_drain = 105 < ball["x"] < 315
        in_lane = ball["x"] > 356
        if ball["y"] > floor and not in_drain and not in_lane:
            ball["y"] = floor - 1
            ball["vy"] = -abs(ball["vy"]) * 0.4
        # A ball still in the lane when it reaches the roof is kicked left.
        if in_lane and ball["y"] < 80 and ball["vy"] < 0:
            ball["vx"] = min(ball["vx"], -180)
            ball["x"] = min(ball["x"], 340)

    def _check_ramp_entry(self) -> None:
        ball = self.ball
        if ball["vy"] > -60:
            return
        mouths = (
            ("port", 55, 470, 36),
            ("starboard", 300, 455, 34),
        )
        for name, mx, my, rad in mouths:
            if math.hypot(ball["x"] - mx, ball["y"] - my) < rad:
                self.on_ramp = name
                self.ramp_t = 0.0
                self.ramps_done.add(name)
                self._add(500, mx, my - 20)
                if len(self.ramps_done) == 2:
                    self.message = "Both ramps surveyed"
                    self.multi = max(self.multi, 2)
                    self.multi_time = max(self.multi_time, 15)
                return

    def _ride_ramp(self, dt) -> None:
        paths = {
            "port": ((55, 470), (48, 320), (90, 180), (150, 96), (190, 150)),
            "starboard": ((300, 455), (340, 300), (320, 160), (240, 90), (210, 160)),
        }
        path = paths[self.on_ramp]
        self.ramp_t += dt * 1.6
        if self.ramp_t >= len(path) - 1:
            end = path[-1]
            prev = path[-2]
            self.ball["x"], self.ball["y"] = end
            self.ball["vx"] = (end[0] - prev[0]) * 6
            self.ball["vy"] = (end[1] - prev[1]) * 6
            self.on_ramp = None
            return
        i = int(self.ramp_t)
        frac = self.ramp_t - i
        a, b = path[i], path[i + 1]
        self.ball["x"] = a[0] + (b[0] - a[0]) * frac
        self.ball["y"] = a[1] + (b[1] - a[1]) * frac
        self.ball["vx"] = self.ball["vy"] = 0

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
                self.bumper_hits += 1
                if self.bumper_hits in (5, 12):
                    self._add(1000, bumper["x"], bumper["y"] - 46)
                    self.message = "Bumper watch logged"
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
                self.high_scores.append({"score": self.score, "rank": self.rank_title()})
                self.high_scores = sorted(self.high_scores, key=lambda item: item["score"], reverse=True)[:10]
                self._persist()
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

    def _menu(self, action):
        if action == "exit":
            return "back"
        if action == "new":
            self.reset()
        elif action == "sound":
            self.sound = not self.sound
            self._persist()
        elif action.startswith("players-"):
            self.players = int(action.split("-")[1])
            self._persist()
        elif action == "scores":
            lines = []
            if not self.high_scores:
                lines.append(("noop", "No scores yet"))
            for entry in self.high_scores[:8]:
                lines.append(("noop", f"{entry['score']}   {entry['rank']}"))
            lines.append(("close", "Close"))
            self.menu.open_modal("High scores", lines)
        elif action == "about":
            self.menu.open_modal("About Cadet Pinball", [("close", "Zwiegnet space-cadet table. Close")])
        elif action == "controls":
            self.menu.open_modal("Controls", [
                ("noop", "Left and right arrows flip"),
                ("noop", "Space charges the plunger"),
                ("close", "Close"),
            ])
        return None

    def handle(self, event):
        action = self.menu.handle(event)
        if action == "menu":
            return None
        if action and action != "noop":
            return self._menu(action)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and self.menu.modal is None:
            return "back"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.reset()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and self.state == "over":
            self.reset()
        return None

    def update(self, dt):
        keys = pygame.key.get_pressed()

        def held(name, fallback):
            code = getattr(pygame, str(self.controls.get(name, fallback)), fallback if isinstance(fallback, int) else pygame.K_SPACE)
            return keys[code]

        left = held("left", pygame.K_LEFT) or keys[pygame.K_a] or keys[pygame.K_LSHIFT]
        right = held("right", pygame.K_RIGHT) or keys[pygame.K_d] or keys[pygame.K_RSHIFT]
        plunge = held("plunge", pygame.K_SPACE)
        charging = plunge and self.locked and self.state == "play"
        release = self.charging and not plunge
        self.step(dt, left=left, right=right, charging=charging or self.charging and keys[pygame.K_SPACE], release=release)
        if plunge and self.locked:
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
        from ..classicui import metal_ball

        surf.fill((18, 18, 28))
        ox, oy = self.origin
        table = pygame.Rect(ox - 18, oy - 10, self.tw + 36, self.th + 24)
        pygame.draw.rect(surf, (92, 58, 28), table, border_radius=16)
        pygame.draw.rect(surf, (48, 28, 12), table, 8, border_radius=16)
        play = pygame.Rect(ox, oy, self.tw, self.th)
        pygame.draw.rect(surf, (10, 24, 72), play, border_radius=12)
        for i in range(28):
            sx = 20 + (i * 47) % (self.tw - 30)
            sy = 30 + (i * 89) % (self.th - 80)
            pygame.draw.circle(surf, (180, 200, 255), self._to_screen(sx, sy), 1)
        for path, color in (
            (((55, 470), (48, 320), (90, 180), (150, 96)), (210, 180, 80)),
            (((300, 455), (340, 300), (320, 160), (240, 90)), (180, 190, 210)),
        ):
            pts = [self._to_screen(*point) for point in path]
            pygame.draw.lines(surf, (40, 40, 50), False, pts, 10)
            pygame.draw.lines(surf, color, False, pts, 3)
        for a, b in self.walls:
            pygame.draw.line(surf, (230, 200, 140), self._to_screen(*a), self._to_screen(*b), 5)
            pygame.draw.line(surf, (90, 60, 30), self._to_screen(*a), self._to_screen(*b), 1)
        colors = ((220, 40, 40), (240, 190, 40), (40, 90, 210))
        for bumper, color in zip(self.bumpers, colors):
            center = self._to_screen(bumper["x"], bumper["y"])
            pygame.draw.circle(surf, (30, 30, 40), center, bumper["r"] + 4)
            pygame.draw.circle(surf, color, center, bumper["r"])
            pygame.draw.circle(surf, (255, 255, 255), (center[0] - 6, center[1] - 6), 5)
            pygame.draw.circle(surf, (20, 20, 20), center, bumper["r"], 2)
        for target in self.targets:
            rect = pygame.Rect(0, 0, target["w"], 16 if not target["down"] else 6)
            rect.topleft = self._to_screen(target["x"], target["y"] + (8 if target["down"] else 0))
            pygame.draw.rect(surf, (20, 20, 20), rect.inflate(2, 2))
            pygame.draw.rect(surf, (250, 250, 250) if not target["down"] else (80, 80, 90), rect)
            if not target["down"]:
                glyph = font(13, bold=True).render(target["letter"], True, (20, 40, 120))
                surf.blit(glyph, glyph.get_rect(center=rect.center))
        pygame.draw.polygon(surf, (180, 30, 30), [self._to_screen(80, 520), self._to_screen(130, 500), self._to_screen(100, 575)])
        pygame.draw.polygon(surf, (180, 30, 30), [self._to_screen(340, 520), self._to_screen(290, 500), self._to_screen(320, 575)])
        for pivot, angle in ((self.left_pivot, self.left_angle), (self.right_pivot, self.right_angle)):
            tip = self._flipper_tip(pivot, angle)
            pygame.draw.line(surf, (20, 20, 20), self._to_screen(*pivot), self._to_screen(*tip), 12)
            pygame.draw.line(surf, (245, 210, 40), self._to_screen(*pivot), self._to_screen(*tip), 8)
            pygame.draw.circle(surf, (245, 210, 40), self._to_screen(*pivot), 7)
        if self.state == "play":
            metal_ball(surf, self._to_screen(self.ball["x"], self.ball["y"]), BALL_R + 1)
        plunger = pygame.Rect(0, 0, 16, 36 + int(self.power * 28))
        plunger.midtop = self._to_screen(380, 568)
        pygame.draw.rect(surf, (200, 200, 210), plunger, border_radius=3)
        pygame.draw.rect(surf, (80, 80, 90), plunger, 1, border_radius=3)
        for x, y, _t, text in self.flash:
            label = font(16, bold=True).render(text, True, (255, 230, 80))
            surf.blit(label, self._to_screen(x, y))
        panel = pygame.Rect(24, 24, 250, 680)
        pygame.draw.rect(surf, (36, 24, 16), panel, border_radius=8)
        pygame.draw.rect(surf, (120, 86, 40), panel, 4, border_radius=8)
        inner = panel.inflate(-18, -18)
        pygame.draw.rect(surf, (8, 16, 28), inner)
        y = inner.y + 12
        surf.blit(font(22, bold=True).render("CADET PINBALL", True, (255, 214, 80)), (inner.x + 12, y))
        y += 36
        surf.blit(font(28, bold=True, mono=True).render(f"{self.score:08d}", True, (255, 48, 48)), (inner.x + 12, y))
        y += 44
        for line, color in (
            (f"BALL {max(0, self.balls)}", (220, 220, 230)),
            (self.rank_title().upper(), (255, 214, 80)),
            (f"MISSION {self.mission}", (120, 210, 255)),
            (self.mission_name, (180, 220, 255)),
            (f"x{self.multi}  bumpers {self.bumper_hits}", (200, 200, 210)),
        ):
            surf.blit(font(16, bold=True).render(line, True, color), (inner.x + 12, y))
            y += 24
        y += 8
        lights = (
            ("Launch lane", True),
            ("Port ramp", "port" in self.ramps_done),
            ("Starboard ramp", "starboard" in self.ramps_done),
            ("CADET bank", all(item["down"] for item in self.targets)),
        )
        for name, done in lights:
            mark = "*" if done else "-"
            color = (140, 220, 140) if done else (140, 150, 170)
            surf.blit(font(15).render(f"{mark}  {name}", True, color), (inner.x + 12, y))
            y += 22
        surf.blit(font(15).render(self.message, True, (200, 210, 220)), (inner.x + 12, inner.bottom - 70))
        surf.blit(font(14).render("Arrows flip   Space launch", True, (150, 160, 170)), (inner.x + 12, inner.bottom - 40))
        if self.state == "over":
            over = font(28, bold=True).render("Game over", True, (255, 214, 80))
            surf.blit(over, over.get_rect(center=play.center))
        checks = ["sound"] if self.sound else []
        checks.append(f"players-{self.players}")
        self.menu.draw(surf, checked=checks)

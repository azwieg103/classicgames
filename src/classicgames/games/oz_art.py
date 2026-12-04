"""Illustrated sprites and places for Reading Adventures: Oz.

Pixel drawings, original, based on the 1900 book: silver shoes, a one-eyed
witch with a golden cap, a bald wizard, Glinda with red hair. Scaled with
nearest-neighbor so the pictures stay crisp.
"""

from __future__ import annotations

import math

import pygame

_CACHE: dict[tuple, pygame.Surface] = {}


class Ink:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.s = pygame.Surface((w, h), pygame.SRCALPHA)

    def px(self, x, y, color) -> None:
        if color is None:
            return
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.s.set_at((ix, iy), color)

    def rect(self, x, y, w, h, color) -> None:
        if w <= 0 or h <= 0 or color is None:
            return
        pygame.draw.rect(self.s, color, (int(x), int(y), int(w), int(h)))

    def ellipse(self, x, y, w, h, color) -> None:
        if w <= 1 or h <= 1 or color is None:
            return
        pygame.draw.ellipse(self.s, color, (int(x), int(y), int(w), int(h)))

    def circle(self, x, y, r, color, width=0) -> None:
        if r <= 0 or color is None:
            return
        pygame.draw.circle(self.s, color, (int(x), int(y)), int(r), width)

    def line(self, a, b, color, width=1) -> None:
        if color is None:
            return
        pygame.draw.line(self.s, color, a, b, width)

    def poly(self, pts, color) -> None:
        if color is None or len(pts) < 3:
            return
        pygame.draw.polygon(self.s, color, pts)

    def checker(self, x, y, w, h, a, b, step=4) -> None:
        for iy in range(int(y), int(y + h), step):
            for ix in range(int(x), int(x + w), step):
                color = a if ((ix // step) + (iy // step)) % 2 == 0 else b
                self.rect(ix, iy, step, step, color)


def _scaled(source: pygame.Surface, size) -> pygame.Surface:
    w = max(1, int(size[0]))
    h = max(1, int(size[1]))
    if source.get_size() == (w, h):
        return source
    return pygame.transform.scale(source, (w, h))


def _cached(key, builder, size):
    full = (key, int(size[0]), int(size[1]))
    hit = _CACHE.get(full)
    if hit is not None:
        return hit
    base_key = ("base", key)
    base = _CACHE.get(base_key)
    if base is None:
        base = builder()
        _CACHE[base_key] = base
    image = _scaled(base, size)
    _CACHE[full] = image
    return image


SKIN = (244, 206, 168)
SKIN_D = (214, 158, 118)
HAIR = (92, 54, 28)
HAIR_L = (128, 78, 40)
BLUE = (36, 78, 176)
BLUE_D = (20, 48, 120)
WHITE = (248, 246, 240)
INK = (28, 20, 16)
BLUSH = (226, 146, 138)
MOUTH = (176, 72, 78)
SILVER = (198, 208, 216)
SILVER_D = (132, 144, 156)
STRAW = (214, 176, 78)
STRAW_D = (168, 122, 48)
BURLAP = (196, 154, 92)
TIN = (176, 186, 196)
TIN_D = (112, 122, 134)
GOLD = (228, 184, 64)
MANE = (150, 86, 28)
MANE_D = (110, 58, 18)
TAWNY = (196, 132, 52)
TAWNY_D = (150, 90, 32)
RED = (176, 48, 44)
RED_L = (210, 86, 62)
WITCH = (92, 70, 112)
WITCH_D = (58, 42, 74)
GOWN = (244, 240, 232)
GREEN = (36, 120, 64)
GREEN_D = (18, 78, 42)


def _eyes(ink: Ink, x, y, gap=10, look=0) -> None:
    for dx in (-gap, gap):
        ink.ellipse(x + dx - 4, y - 3, 8, 6, WHITE)
        ink.circle(x + dx + look, y, 2, INK)
        ink.px(x + dx + look - 1, y - 1, WHITE)


def _smile(ink: Ink, x, y, open_mouth=False) -> None:
    if open_mouth:
        ink.ellipse(x - 4, y - 1, 8, 6, MOUTH)
        ink.rect(x - 3, y, 6, 2, (255, 220, 210))
    else:
        ink.line((x - 4, y), (x, y + 2), MOUTH, 1)
        ink.line((x, y + 2), (x + 4, y), MOUTH, 1)


def _dorothy(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(72, 96)
    bob = 1 if pose == "walk" and frame else 0
    arm = -8 if pose == "cheer" else 0
    talk = pose == "talk"
    # braids
    ink.ellipse(6, 28 + bob, 10, 28, HAIR)
    ink.ellipse(56, 28 + bob, 10, 28, HAIR)
    ink.circle(11, 54 + bob, 5, HAIR_L)
    ink.circle(61, 54 + bob, 5, HAIR_L)
    ink.rect(9, 50 + bob, 4, 3, RED)
    ink.rect(59, 50 + bob, 4, 3, RED)
    # hair cap
    ink.ellipse(18, 6, 36, 22, HAIR)
    ink.ellipse(20, 4, 32, 18, HAIR)
    # face
    ink.ellipse(22, 14, 28, 30, SKIN_D)
    ink.ellipse(24, 15, 24, 26, SKIN)
    _eyes(ink, 36, 26, 7, 1)
    ink.px(35, 30, SKIN_D)
    ink.px(36, 31, SKIN_D)
    _smile(ink, 36, 34, talk)
    ink.circle(27, 32, 2, BLUSH)
    ink.circle(45, 32, 2, BLUSH)
    # neck and arms
    ink.rect(33, 42, 6, 6, SKIN)
    ink.ellipse(8, 48 + arm, 12, 22, SKIN)
    ink.ellipse(52, 48 + arm, 12, 22, SKIN)
    ink.circle(12, 68 + arm // 2, 4, SKIN_D)
    ink.circle(60, 68 + arm // 2, 4, SKIN_D)
    # gingham dress
    ink.poly([(22, 46), (50, 46), (62, 86), (10, 86)], BLUE_D)
    ink.poly([(26, 48), (46, 48), (56, 84), (16, 84)], BLUE)
    ink.checker(18, 50, 36, 32, BLUE, (70, 120, 210), 4)
    # apron
    ink.poly([(30, 50), (42, 50), (46, 80), (26, 80)], WHITE)
    ink.rect(32, 64, 8, 8, (230, 228, 220))
    ink.line((36, 50), (36, 62), (200, 198, 190), 1)
    # legs and silver shoes
    shift = 3 if pose == "walk" and frame else 0
    ink.rect(28 - shift, 82, 6, 8, SKIN_D)
    ink.rect(40 + shift, 82, 6, 8, SKIN_D)
    ink.ellipse(24 - shift, 88, 12, 6, SILVER_D)
    ink.ellipse(40 + shift, 88, 12, 6, SILVER_D)
    ink.ellipse(26 - shift, 88, 8, 4, SILVER)
    ink.ellipse(42 + shift, 88, 8, 4, SILVER)
    ink.rect(28 - shift, 89, 3, 2, GOLD)
    ink.rect(44 + shift, 89, 3, 2, GOLD)
    return ink.s


def _scarecrow(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(72, 96)
    arm = -10 if pose == "cheer" else 0
    talk = pose == "talk"
    step = 4 if pose == "walk" and frame else 0
    # hat
    ink.rect(22, 8, 28, 6, STRAW_D)
    ink.poly([(28, 8), (44, 8), (40, -2), (32, -2)], STRAW)
    ink.rect(24, 6, 24, 4, GOLD)
    # straw hair
    for dx in (-8, 0, 8, 16):
        ink.line((30 + dx, 16), (26 + dx, 8), STRAW, 2)
    # head
    ink.ellipse(22, 14, 28, 26, BURLAP)
    ink.ellipse(24, 16, 24, 22, (214, 174, 112))
    ink.circle(30, 26, 3, INK)
    ink.circle(42, 26, 3, INK)
    ink.circle(30, 25, 1, WHITE)
    ink.circle(42, 25, 1, WHITE)
    ink.poly([(34, 28), (38, 28), (36, 34)], (120, 72, 40))
    if talk:
        ink.ellipse(32, 34, 8, 6, (90, 40, 36))
    else:
        ink.line((30, 36), (36, 38), INK, 1)
        ink.line((36, 38), (42, 36), INK, 1)
        ink.px(32, 37, INK)
        ink.px(40, 37, INK)
    # straw neck
    ink.rect(32, 38, 8, 6, STRAW)
    # coat
    ink.poly([(18, 46), (54, 46), (60, 80), (12, 80)], (48, 78, 150))
    ink.poly([(24, 46), (48, 46), (50, 78), (22, 78)], (36, 96, 170))
    ink.rect(34, 48, 4, 28, GOLD)
    for y in (54, 64):
        ink.circle(36, y, 2, GOLD)
    # patches
    ink.rect(26, 58, 8, 6, (150, 48, 40))
    ink.rect(44, 66, 7, 5, (40, 120, 70))
    # stick arms and straw cuffs
    ink.line((20, 48), (8, 64 + arm), STRAW_D, 3)
    ink.line((52, 48), (64, 64 + arm), STRAW_D, 3)
    ink.line((10, 60 + arm), (4, 56 + arm), STRAW, 1)
    ink.line((62, 60 + arm), (68, 56 + arm), STRAW, 1)
    # legs
    ink.line((30, 78), (26 - step, 92), (70, 50, 30), 3)
    ink.line((42, 78), (48 + step, 92), (70, 50, 30), 3)
    ink.ellipse(20 - step, 90, 12, 5, STRAW_D)
    ink.ellipse(42 + step, 90, 12, 5, STRAW_D)
    return ink.s


def _woodman(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(72, 96)
    arm = -12 if pose == "cheer" else 0
    talk = pose == "talk"
    step = 3 if pose == "walk" and frame else 0
    # funnel hat
    ink.poly([(30, 18), (42, 18), (46, 4), (26, 4)], TIN_D)
    ink.poly([(32, 16), (40, 16), (42, 6), (30, 6)], TIN)
    ink.rect(24, 16, 24, 4, TIN_D)
    # head
    ink.ellipse(22, 18, 28, 24, TIN_D)
    ink.ellipse(24, 20, 24, 20, TIN)
    ink.rect(26, 28, 20, 2, TIN_D)
    _eyes(ink, 36, 28, 6, 0)
    if talk:
        ink.rect(32, 34, 8, 4, (80, 40, 40))
    else:
        ink.line((30, 36), (42, 36), TIN_D, 2)
    # rivets
    for pt in ((26, 24), (46, 24), (26, 38), (46, 38)):
        ink.circle(pt[0], pt[1], 1, TIN_D)
    # torso
    ink.rect(24, 44, 24, 28, TIN_D)
    ink.rect(26, 46, 20, 24, TIN)
    ink.circle(36, 56, 5, (120, 30, 40))
    ink.circle(36, 56, 3, (180, 40, 50))
    ink.line((26, 58), (46, 58), TIN_D, 2)
    # arms with joints
    ink.rect(12, 46 + arm, 12, 8, TIN)
    ink.circle(14, 50 + arm, 4, TIN_D)
    ink.rect(48, 46 + arm, 12, 8, TIN)
    ink.circle(58, 50 + arm, 4, TIN_D)
    # axe
    ink.line((62, 44 + arm), (68, 78), (90, 60, 30), 2)
    ink.poly([(64, 74), (71, 70), (71, 80)], SILVER)
    # legs
    ink.rect(26 - step, 72, 8, 16, TIN_D)
    ink.rect(40 + step, 72, 8, 16, TIN)
    ink.ellipse(24 - step, 86, 12, 6, TIN_D)
    ink.ellipse(38 + step, 86, 12, 6, TIN_D)
    return ink.s


def _lion(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(88, 72)
    talk = pose == "talk"
    step = 3 if pose == "walk" and frame else 0
    cheer = pose == "cheer"
    # tail
    ink.line((16, 40), (6, 28), TAWNY_D, 3)
    ink.circle(6, 26, 4, MANE)
    # body
    ink.ellipse(14, 28, 46, 26, TAWNY_D)
    ink.ellipse(18, 30, 40, 20, TAWNY)
    ink.ellipse(24, 38, 24, 10, (214, 170, 110))
    # mane
    for ang in range(0, 360, 24):
        rad = math.radians(ang)
        mx = 62 + math.cos(rad) * 16
        my = 28 + math.sin(rad) * 14
        ink.circle(mx, my, 6, MANE_D if ang % 48 == 0 else MANE)
    ink.ellipse(50, 16, 26, 26, (176, 112, 48))
    # face
    ink.ellipse(56, 24, 20, 16, (214, 160, 90))
    ink.circle(62, 28, 2, INK)
    ink.circle(72, 28, 2, INK)
    ink.px(61, 27, WHITE)
    ink.px(71, 27, WHITE)
    ink.ellipse(66, 32, 8, 6, (150, 90, 70))
    ink.circle(70, 34, 2, (90, 40, 40))
    if talk or cheer:
        ink.ellipse(66, 36, 7, 5, (120, 40, 40))
    # whiskers
    ink.line((78, 34), (86, 32), INK, 1)
    ink.line((78, 36), (86, 38), INK, 1)
    # legs
    ink.rect(24 - step, 48, 8, 16, TAWNY_D)
    ink.rect(36 + step, 48, 8, 16, TAWNY)
    ink.rect(48, 50, 8, 14, TAWNY_D)
    ink.ellipse(22 - step, 60, 12, 6, MANE_D)
    ink.ellipse(34 + step, 60, 12, 6, MANE_D)
    ink.ellipse(46, 60, 12, 6, MANE_D)
    # ears in the mane
    ink.poly([(56, 16), (60, 6), (66, 16)], MANE)
    ink.poly([(72, 14), (78, 4), (82, 16)], MANE)
    return ink.s


def _toto(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(48, 36)
    step = 2 if pose == "walk" and frame else 0
    ink.line((6, 20), (1, 14), INK, 2)
    ink.ellipse(8, 14, 26, 14, (40, 36, 32))
    ink.ellipse(10, 16, 22, 10, (70, 64, 58))
    ink.circle(32, 14, 7, (40, 36, 32))
    ink.circle(28, 10, 3, (50, 44, 40))
    ink.circle(36, 9, 3, (50, 44, 40))
    ink.circle(34, 13, 1, WHITE)
    ink.circle(34, 16, 2, (40, 20, 20))
    ink.ellipse(30, 18, 5, 3, (180, 80, 80))
    ink.rect(14 - step, 26, 4, 6, INK)
    ink.rect(28 + step, 26, 4, 6, INK)
    return ink.s


def _witch(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(72, 96)
    talk = pose == "talk"
    # golden cap
    ink.poly([(28, 22), (48, 22), (40, 4), (34, 4)], GOLD)
    ink.rect(24, 20, 28, 5, (190, 140, 40))
    # face, one eye
    ink.ellipse(24, 24, 26, 28, (186, 170, 150))
    ink.ellipse(26, 26, 22, 24, (206, 190, 168))
    ink.circle(32, 36, 2, INK)
    ink.line((42, 34), (48, 38), INK, 2)
    ink.line((48, 34), (42, 38), INK, 1)
    ink.poly([(36, 40), (40, 40), (38, 46)], (160, 130, 110))
    if talk:
        ink.ellipse(34, 48, 8, 5, (120, 50, 50))
    else:
        ink.line((32, 50), (44, 50), (120, 60, 60), 1)
    # chin and hair wisps
    ink.line((26, 28), (20, 36), (120, 110, 90), 1)
    ink.line((48, 28), (54, 40), (120, 110, 90), 1)
    # dress
    ink.poly([(20, 54), (54, 54), (64, 92), (10, 92)], WITCH_D)
    ink.poly([(26, 56), (48, 56), (56, 90), (18, 90)], WITCH)
    # umbrella
    ink.line((58, 40), (66, 88), (70, 48, 30), 2)
    ink.poly([(50, 36), (70, 36), (60, 48)], (40, 40, 70))
    ink.line((50, 36), (70, 36), GOLD, 2)
    return ink.s


def _wizard(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(72, 96)
    talk = pose == "talk"
    # bald head, gray fringe
    ink.ellipse(22, 10, 28, 30, SKIN_D)
    ink.ellipse(24, 12, 24, 26, SKIN)
    ink.ellipse(20, 22, 32, 12, (160, 160, 164))
    _eyes(ink, 36, 24, 6, 0)
    # wrinkles
    ink.line((28, 20), (32, 22), SKIN_D, 1)
    ink.line((44, 20), (40, 22), SKIN_D, 1)
    _smile(ink, 36, 32, talk)
    # spectacles in hand
    ink.circle(16, 62, 5, GREEN, 1)
    ink.circle(26, 62, 5, GREEN, 1)
    ink.line((21, 62), (23, 62), GREEN, 1)
    # coat
    ink.rect(24, 42, 24, 36, (48, 72, 48))
    ink.rect(32, 44, 8, 32, (230, 220, 190))
    for y in (52, 62):
        ink.circle(36, y, 2, GOLD)
    ink.rect(26, 78, 8, 12, (40, 40, 50))
    ink.rect(40, 78, 8, 12, (40, 40, 50))
    ink.ellipse(24, 88, 12, 5, INK)
    ink.ellipse(38, 88, 12, 5, INK)
    return ink.s


def _glinda(pose: str, frame: int) -> pygame.Surface:
    ink = Ink(72, 96)
    talk = pose == "talk"
    arm = -6 if pose == "cheer" else 0
    # red hair
    ink.ellipse(16, 18, 40, 40, RED)
    ink.ellipse(20, 8, 32, 22, RED_L)
    ink.ellipse(24, 14, 24, 26, SKIN)
    _eyes(ink, 36, 24, 6, 0)
    _smile(ink, 36, 32, talk)
    ink.circle(28, 30, 2, BLUSH)
    ink.circle(44, 30, 2, BLUSH)
    # circlet
    ink.rect(24, 12, 24, 3, GOLD)
    ink.circle(36, 10, 3, GOLD)
    # gown
    ink.poly([(22, 44), (50, 44), (64, 92), (8, 92)], (220, 214, 200))
    ink.poly([(28, 46), (44, 46), (52, 90), (20, 90)], GOWN)
    ink.line((22, 48), (18, 70 + arm), SKIN, 3)
    ink.line((50, 48), (56, 70 + arm), SKIN, 3)
    ink.line((20, 70), (48, 70), GOLD, 2)
    return ink.s


_BUILDERS = {
    "dorothy": _dorothy,
    "scarecrow": _scarecrow,
    "woodman": _woodman,
    "lion": _lion,
    "toto": _toto,
    "witch": _witch,
    "wizard": _wizard,
    "glinda": _glinda,
}


def character(who: str, pose: str, frame: int, size) -> pygame.Surface:
    builder = _BUILDERS.get(who, _dorothy)
    pose = pose if pose in ("idle", "walk", "talk", "cheer") else "idle"
    frame = 1 if frame else 0

    def build():
        return builder(pose, frame)

    return _cached(("char", who, pose, frame), build, size)


def _prop_book() -> pygame.Surface:
    ink = Ink(32, 32)
    ink.rect(6, 6, 20, 20, (120, 48, 40))
    ink.rect(8, 8, 16, 16, (244, 236, 214))
    ink.line((16, 8), (16, 24), RED, 2)
    ink.line((10, 12), (14, 12), (160, 140, 110), 1)
    ink.line((18, 12), (22, 12), (160, 140, 110), 1)
    ink.line((10, 16), (14, 16), (160, 140, 110), 1)
    return ink.s


def _prop_generic(kind: str) -> pygame.Surface:
    ink = Ink(32, 32)
    paint = {
        "hen": lambda: (ink.ellipse(6, 12, 18, 12, (210, 170, 70)), ink.circle(22, 14, 5, (210, 170, 70)), ink.poly([(26, 14), (31, 12), (31, 16)], GOLD), ink.circle(24, 13, 1, INK)),
        "bird": lambda: (ink.ellipse(4, 14, 16, 8, (70, 80, 110)), ink.poly([(18, 16), (30, 12), (28, 20)], (70, 80, 110)), ink.circle(10, 16, 1, INK)),
        "crow": lambda: (ink.ellipse(6, 12, 16, 10, (40, 40, 46)), ink.poly([(20, 16), (30, 14), (28, 20)], (40, 40, 46)), ink.circle(12, 15, 1, WHITE)),
        "dog": lambda: (ink.ellipse(4, 14, 20, 10, (120, 80, 40)), ink.circle(24, 14, 5, (90, 60, 30)), ink.circle(26, 13, 1, INK), ink.line((6, 16), (1, 12), (90, 60, 30), 2)),
        "sun": lambda: (ink.circle(16, 16, 7, GOLD), [ink.line((16, 4), (16, 8), GOLD, 2), ink.line((16, 24), (16, 28), GOLD, 2), ink.line((4, 16), (8, 16), GOLD, 2), ink.line((24, 16), (28, 16), GOLD, 2)]),
        "wheat": lambda: (ink.line((16, 28), (16, 12), (120, 90, 40), 2), ink.ellipse(12, 6, 8, 10, STRAW)),
        "pail": lambda: (ink.poly([(8, 10), (24, 10), (22, 26), (10, 26)], (70, 120, 160)), ink.line((10, 10), (22, 10), SILVER, 2), ink.line((8, 8), (24, 8), (70, 120, 160), 2)),
        "gate": lambda: (ink.rect(6, 8, 4, 20, (120, 80, 40)), ink.rect(22, 8, 4, 20, (120, 80, 40)), ink.rect(6, 10, 20, 3, (120, 80, 40)), ink.line((10, 14), (22, 22), (150, 110, 60), 2)),
        "door": lambda: (ink.rect(8, 4, 16, 24, (110, 70, 40)), ink.circle(20, 16, 1, GOLD), ink.rect(10, 6, 12, 8, (180, 210, 220))),
        "rope": lambda: (ink.line((6, 20), (12, 10), (150, 110, 60), 3), ink.line((12, 10), (20, 22), (150, 110, 60), 3), ink.line((20, 22), (26, 12), (150, 110, 60), 3)),
        "apple": lambda: (ink.circle(16, 18, 8, (180, 40, 40)), ink.line((16, 10), (18, 6), (70, 110, 40), 2)),
        "cloud": lambda: (ink.ellipse(4, 14, 14, 10, WHITE), ink.ellipse(12, 10, 14, 12, WHITE), ink.ellipse(16, 14, 12, 10, WHITE)),
        "shoes": lambda: (ink.ellipse(2, 16, 12, 8, SILVER), ink.ellipse(16, 16, 12, 8, SILVER), ink.rect(6, 18, 3, 2, GOLD), ink.rect(20, 18, 3, 2, GOLD)),
        "road": lambda: (ink.rect(4, 14, 24, 8, GOLD), ink.rect(8, 16, 4, 4, (190, 140, 40)), ink.rect(16, 16, 4, 4, (190, 140, 40))),
        "flower": lambda: (ink.line((16, 28), (16, 16), GREEN, 2), ink.circle(16, 12, 5, (220, 80, 140)), ink.circle(16, 12, 2, GOLD)),
        "hat": lambda: (ink.ellipse(6, 18, 20, 6, (50, 50, 70)), ink.rect(10, 8, 12, 12, (50, 50, 70))),
        "brick": lambda: (ink.rect(6, 12, 20, 10, (180, 70, 50)), ink.line((6, 17), (26, 17), (140, 50, 30), 1), ink.line((16, 12), (16, 17), (140, 50, 30), 1)),
        "tree": lambda: (ink.rect(14, 16, 4, 12, (110, 70, 40)), ink.circle(16, 12, 8, (30, 120, 50))),
        "basket": lambda: (ink.poly([(8, 12), (24, 12), (22, 24), (10, 24)], (150, 100, 50)), ink.line((10, 12), (8, 6), (150, 100, 50), 2), ink.line((22, 12), (24, 6), (150, 100, 50), 2)),
        "sign": lambda: (ink.rect(14, 12, 4, 16, (120, 80, 40)), ink.rect(6, 6, 20, 10, (230, 210, 160)), ink.line((8, 10), (24, 10), (120, 80, 40), 1)),
        "straw": lambda: (ink.line((8, 24), (14, 8), STRAW, 2), ink.line((14, 24), (16, 6), STRAW_D, 2), ink.line((20, 24), (22, 10), STRAW, 2)),
        "corn": lambda: (ink.ellipse(12, 8, 8, 16, GOLD), ink.line((16, 22), (16, 28), GREEN, 2), ink.ellipse(6, 14, 8, 6, GREEN)),
        "pole": lambda: (ink.rect(14, 4, 4, 24, (120, 80, 40)),),
        "patch": lambda: (ink.rect(8, 10, 16, 12, (40, 90, 150)), ink.line((8, 16), (24, 16), (20, 50, 100), 1)),
        "axe": lambda: (ink.line((8, 26), (22, 8), (120, 80, 40), 3), ink.poly([(18, 6), (28, 8), (22, 14)], SILVER)),
        "oilcan": lambda: (ink.rect(10, 12, 12, 12, (40, 90, 80)), ink.rect(12, 8, 8, 4, (40, 90, 80)), ink.line((22, 14), (28, 12), (40, 90, 80), 2)),
        "stump": lambda: (ink.ellipse(6, 10, 20, 8, (140, 90, 50)), ink.rect(8, 14, 16, 10, (110, 70, 40)), ink.ellipse(10, 12, 6, 3, (90, 60, 30))),
        "tin": lambda: (ink.rect(8, 8, 16, 16, TIN), ink.rect(10, 10, 12, 12, TIN_D), ink.circle(16, 16, 2, GOLD)),
        "wolf": lambda: (ink.ellipse(4, 14, 22, 10, (90, 90, 96)), ink.poly([(22, 14), (30, 10), (28, 18)], (90, 90, 96)), ink.circle(26, 14, 1, GOLD)),
        "lion": lambda: (ink.circle(16, 14, 8, MANE), ink.circle(16, 16, 4, TAWNY), ink.ellipse(6, 18, 16, 8, TAWNY)),
        "rabbit": lambda: (ink.ellipse(10, 16, 14, 10, (230, 230, 230)), ink.line((12, 16), (10, 6), (230, 230, 230), 2), ink.line((18, 16), (20, 6), (230, 230, 230), 2), ink.circle(20, 18, 1, INK)),
        "fern": lambda: (ink.line((16, 28), (16, 10), GREEN, 2), ink.line((16, 16), (8, 10), GREEN, 2), ink.line((16, 18), (24, 12), GREEN, 2)),
        "stream": lambda: (ink.ellipse(2, 14, 28, 8, (80, 150, 200)), ink.line((6, 18), (14, 16), WHITE, 1), ink.line((16, 18), (24, 16), WHITE, 1)),
        "bone": lambda: (ink.line((8, 20), (24, 12), (236, 228, 210), 3), ink.circle(8, 20, 3, (236, 228, 210)), ink.circle(24, 12, 3, (236, 228, 210))),
        "raft": lambda: (ink.rect(4, 16, 24, 6, (140, 90, 50)), ink.line((8, 16), (8, 22), (100, 60, 30), 1), ink.line((16, 16), (16, 22), (100, 60, 30), 1)),
        "fish": lambda: (ink.ellipse(6, 14, 16, 8, (70, 130, 170)), ink.poly([(20, 16), (28, 12), (28, 22)], (70, 130, 170)), ink.circle(12, 17, 1, INK)),
        "bank": lambda: (ink.ellipse(2, 16, 28, 10, (90, 140, 70)), ink.ellipse(2, 12, 28, 8, (70, 120, 180))),
        "log": lambda: (ink.ellipse(2, 12, 28, 10, (120, 80, 40)), ink.ellipse(22, 13, 8, 8, (90, 60, 30))),
        "poppy": lambda: (ink.line((16, 28), (16, 14), GREEN, 2), ink.circle(16, 12, 6, (190, 30, 40)), ink.circle(16, 12, 2, INK)),
        "wagon": lambda: (ink.rect(6, 12, 18, 8, (140, 90, 50)), ink.circle(10, 22, 3, INK), ink.circle(20, 22, 3, INK)),
        "mouse": lambda: (ink.ellipse(8, 14, 16, 8, (180, 170, 160)), ink.circle(22, 14, 4, (180, 170, 160)), ink.circle(24, 14, 1, (200, 80, 90)), ink.line((8, 16), (3, 12), (140, 120, 110), 1)),
        "bee": lambda: (ink.ellipse(10, 14, 12, 8, GOLD), ink.ellipse(8, 10, 6, 4, (200, 220, 240)), ink.line((12, 16), (14, 16), INK, 1)),
        "petal": lambda: (ink.ellipse(8, 10, 16, 12, (210, 60, 80)),),
        "spectacles": lambda: (ink.circle(10, 16, 5, GREEN, 2), ink.circle(22, 16, 5, GREEN, 2), ink.line((15, 16), (17, 16), GREEN, 2)),
        "bell": lambda: (ink.poly([(16, 6), (24, 18), (8, 18)], GOLD), ink.circle(16, 20, 2, GOLD), ink.line((16, 6), (16, 2), GOLD, 1)),
        "wall": lambda: (ink.rect(4, 8, 24, 16, (70, 140, 80)), ink.line((4, 16), (28, 16), (40, 100, 50), 1), ink.line((16, 8), (16, 16), (40, 100, 50), 1)),
        "key": lambda: (ink.circle(12, 12, 5, GOLD, 2), ink.line((16, 14), (26, 22), GOLD, 2), ink.line((22, 20), (26, 18), GOLD, 2)),
        "guard": lambda: (ink.circle(16, 10, 5, SKIN), ink.rect(10, 16, 12, 12, GREEN), ink.rect(12, 4, 8, 4, GOLD)),
        "screen": lambda: (ink.rect(6, 6, 20, 20, (20, 90, 50)), ink.line((6, 12), (26, 12), GOLD, 1), ink.line((6, 18), (26, 18), GOLD, 1)),
        "throne": lambda: (ink.rect(8, 12, 16, 14, (40, 120, 70)), ink.rect(6, 8, 20, 6, GOLD), ink.circle(16, 18, 2, RED)),
        "lamp": lambda: (ink.rect(14, 16, 4, 10, GOLD), ink.ellipse(10, 8, 12, 10, (255, 220, 120))),
        "curtain": lambda: (ink.rect(6, 4, 20, 24, (150, 40, 60)), ink.line((16, 4), (16, 28), (110, 20, 40), 1)),
        "gift": lambda: (ink.rect(8, 12, 16, 12, (40, 90, 160)), ink.line((16, 12), (16, 24), GOLD, 2), ink.line((8, 18), (24, 18), GOLD, 2)),
        "rose": lambda: (ink.line((16, 28), (16, 16), GREEN, 2), ink.circle(16, 12, 5, RED), ink.circle(16, 12, 2, (120, 20, 30))),
        "soldier": lambda: (ink.circle(16, 8, 4, SKIN), ink.rect(10, 12, 12, 14, (180, 40, 40)), ink.line((16, 4), (22, 2), GOLD, 2)),
        "pearl": lambda: (ink.circle(16, 16, 6, (230, 230, 236)), ink.circle(14, 14, 2, WHITE)),
    }
    draw = paint.get(kind)
    if draw:
        draw()
    else:
        ink.circle(16, 16, 8, (90, 140, 180))
        ink.circle(16, 16, 8, INK, 1)
    return ink.s


def prop(kind: str, size) -> pygame.Surface:
    def build():
        if kind == "book":
            return _prop_book()
        return _prop_generic(kind)

    return _cached(("prop", kind), build, size)


def _sky(ink: Ink, top, bottom) -> None:
    h = ink.h
    for y in range(h):
        t = y / max(1, h - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        ink.rect(0, y, ink.w, 1, color)


def _ground(ink: Ink, y, color, dark) -> None:
    ink.rect(0, y, ink.w, ink.h - y, color)
    for x in range(0, ink.w, 7):
        ink.line((x, y + 4), (x + 2, ink.h), dark, 1)


def _clouds(ink: Ink, y, shift, color=(255, 255, 255)) -> None:
    for i, x in enumerate((20, 90, 170, 250)):
        cx = (x + shift) % (ink.w + 40) - 20
        ink.ellipse(cx, y + (i % 2) * 6, 36, 14, color)
        ink.ellipse(cx + 16, y - 4 + (i % 2) * 6, 28, 14, color)


def _road(ink: Ink, y) -> None:
    ink.poly([(ink.w // 2 - 16, y), (ink.w // 2 + 16, y), (ink.w - 10, ink.h), (10, ink.h)], (214, 170, 48))
    for i in range(8):
        yy = y + 8 + i * 14
        ink.rect(ink.w // 2 - 4, yy, 8, 6, (170, 120, 30))


def _tree(ink: Ink, x, y, scale=1.0) -> None:
    ink.rect(x, y, int(8 * scale), int(28 * scale), (110, 72, 40))
    ink.circle(x + 4 * scale, y, int(16 * scale), (24, 110, 48))
    ink.circle(x - 6 * scale, y + 6 * scale, int(12 * scale), (18, 90, 40))
    ink.circle(x + 14 * scale, y + 8 * scale, int(12 * scale), (40, 130, 60))


def _house(ink: Ink, x, y) -> None:
    ink.rect(x, y, 36, 24, (150, 150, 156))
    ink.poly([(x - 4, y), (x + 18, y - 16), (x + 40, y)], (90, 90, 98))
    ink.rect(x + 6, y + 8, 8, 10, (210, 200, 140))
    ink.rect(x + 20, y + 10, 8, 14, (90, 60, 40))


def scene(scene_id: str, t: float, size) -> pygame.Surface:
    key = ("scene", scene_id, int(t * 8) % 64, int(size[0]), int(size[1]))
    # Rebuild often enough for animation, cache the frame.
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    ink = Ink(320, 180)
    shift = int(math.sin(t) * 8)
    if scene_id == "kansas":
        _sky(ink, (168, 176, 186), (120, 128, 140))
        _clouds(ink, 16, int(t * 18), (150, 156, 168))
        # cyclone funnel, a tapering gray cone rather than a stack of discs
        cx = 230 + int(math.sin(t * 2) * 6)
        ink.poly([(cx, 8), (cx + 46, 118), (cx - 46, 118)], (96, 100, 112))
        ink.poly([(cx, 16), (cx + 28, 110), (cx - 28, 110)], (70, 74, 88))
        for i in range(6):
            y = 24 + i * 14
            span = 8 + i * 6
            ink.line((cx - span, y), (cx + span - 4, y + 4), (210, 210, 216), 2)
        _ground(ink, 120, (150, 148, 132), (120, 118, 100))
        _house(ink, 40, 100)
        ink.rect(70, 150, 10, 6, (80, 70, 60))
    elif scene_id == "cyclone":
        _sky(ink, (70, 74, 96), (40, 42, 60))
        cx = 160 + int(math.sin(t) * 10)
        for i in range(12):
            w = 20 + i * 10
            ink.ellipse(cx - w // 2, 4 + i * 12, w, 16, (50 + i * 4, 52, 74))
        _house(ink, 130, 70)
    elif scene_id in ("munchkin", "road"):
        _sky(ink, (120, 186, 230), (186, 220, 245))
        _clouds(ink, 18, int(t * 10))
        ink.ellipse(-20, 90, 160, 40, (70, 150, 80))
        ink.ellipse(180, 86, 180, 46, (50, 130, 70))
        _ground(ink, 130, (70, 150, 60), (40, 110, 40))
        _road(ink, 128)
        for i in range(5):
            ink.circle(30 + i * 28, 118, 4, (220, 80, 140) if i % 2 == 0 else (240, 200, 60))
        if scene_id == "munchkin":
            ink.rect(200, 78, 28, 22, (70, 90, 190))
            ink.poly([(196, 78), (214, 60), (232, 78)], (190, 50, 60))
    elif scene_id == "corn":
        _sky(ink, (150, 196, 230), (210, 220, 200))
        _ground(ink, 130, (70, 130, 48), (50, 100, 30))
        for i in range(12):
            x = 10 + i * 26
            sway = int(math.sin(t * 2 + i) * 3)
            ink.line((x, 170), (x + sway, 90), (40, 120, 36), 3)
            ink.ellipse(x + sway - 4, 86, 10, 16, GOLD)
        ink.rect(150, 70, 4, 70, (110, 80, 40))
    elif scene_id in ("forest", "lionwood"):
        top = (150, 180, 200) if scene_id == "forest" else (90, 110, 130)
        _sky(ink, top, (40, 70, 50))
        _ground(ink, 140, (50, 90, 46), (30, 60, 28))
        for i, x in enumerate((16, 70, 200, 260)):
            _tree(ink, x, 100 + (i % 2) * 8, 1.1)
        if scene_id == "lionwood":
            ink.ellipse(120, 150, 50, 10, (40, 80, 110))
    elif scene_id == "kalidah":
        _sky(ink, (170, 190, 210), (120, 140, 160))
        _ground(ink, 100, (90, 120, 70), (60, 90, 40))
        ink.rect(0, 130, 110, 50, (70, 90, 50))
        ink.rect(210, 130, 110, 50, (70, 90, 50))
        ink.rect(0, 150, 320, 30, (50, 90, 140))
        # fallen tree bridge
        ink.rect(90, 124, 140, 8, (120, 80, 40))
        # kalidahs: bear body, striped head. Original, not a copied plate.
        ink.ellipse(18, 108, 36, 18, (120, 80, 40))
        ink.circle(50, 108, 8, (190, 140, 50))
        ink.line((46, 104), (48, 112), INK, 2)
        ink.ellipse(240, 104, 40, 20, (110, 70, 36))
        ink.circle(236, 104, 8, (180, 120, 40))
    elif scene_id == "river":
        _sky(ink, (140, 190, 220), (180, 210, 230))
        _ground(ink, 80, (80, 140, 70), (50, 100, 40))
        ink.rect(0, 120, 320, 60, (50, 120, 180))
        for i in range(8):
            x = (i * 48 + int(t * 20)) % 340 - 10
            ink.line((x, 140), (x + 20, 140), (200, 230, 240), 2)
        ink.rect(40, 128, 70, 10, (130, 90, 50))
    elif scene_id == "poppy":
        _sky(ink, (170, 210, 230), (200, 220, 190))
        _ground(ink, 120, (60, 130, 55), (40, 100, 36))
        for i in range(28):
            x = 8 + (i * 23) % 300
            y = 100 + (i * 17) % 70
            sway = int(math.sin(t * 3 + i) * 2)
            ink.line((x, y + 16), (x + sway, y), GREEN, 2)
            ink.circle(x + sway, y, 4, (190, 30, 46))
            ink.circle(x + sway, y, 1, INK)
    elif scene_id == "gate":
        _sky(ink, (150, 210, 170), (190, 230, 200))
        glow = 160 + int(math.sin(t * 3) * 40)
        ink.rect(40, 30, 240, 110, (20, glow // 2, 50))
        ink.rect(70, 50, 180, 90, (16, 110, 48))
        ink.rect(130, 80, 60, 60, (10, 70, 30))
        ink.poly([(120, 80), (160, 48), (200, 80)], (12, 90, 40))
        for wx, wy in ((90, 70), (220, 70), (100, 100), (210, 100)):
            shade = 180 + int(math.sin(t * 4 + wx) * 50)
            ink.rect(wx, wy, 10, 14, (shade, 255, shade))
        _ground(ink, 140, (40, 120, 60), (20, 80, 40))
        _road(ink, 138)
    elif scene_id == "throne":
        _sky(ink, (20, 80, 50), (10, 50, 30))
        ink.rect(0, 0, 320, 180, (12, 60, 36))
        ink.rect(180, 30, 90, 120, (8, 40, 24))
        ink.rect(70, 70, 70, 80, (20, 100, 50))
        ink.rect(80, 50, 50, 24, GOLD)
        ink.circle(250, 50, 16, (200, 200, 80))
    elif scene_id == "witch":
        _sky(ink, (120, 120, 140), (70, 70, 90))
        _ground(ink, 130, (90, 90, 80), (60, 60, 50))
        ink.rect(180, 40, 90, 100, (70, 70, 80))
        ink.poly([(170, 40), (225, 10), (280, 40)], (50, 50, 60))
        ink.rect(210, 70, 16, 24, (40, 40, 50))
        ink.rect(40, 110, 18, 12, (80, 110, 150))
        ink.line((48, 110), (48, 96), (70, 50, 30), 2)
    elif scene_id == "south":
        _sky(ink, (230, 190, 210), (250, 220, 220))
        _clouds(ink, 16, int(t * 8), (255, 240, 245))
        ink.rect(90, 50, 140, 80, (250, 246, 240))
        ink.poly([(80, 50), (160, 16), (240, 50)], (210, 60, 80))
        ink.rect(140, 80, 30, 50, GOLD)
        for i in range(8):
            ink.circle(20 + i * 40, 140, 5, RED if i % 2 == 0 else (220, 100, 140))
        _ground(ink, 146, (70, 140, 70), (40, 100, 40))
    else:
        _sky(ink, (140, 180, 210), (200, 210, 190))
        _ground(ink, 120, (70, 140, 60), (40, 100, 40))
        _road(ink, 118)
    image = _scaled(ink.s, size)
    _CACHE[key] = image
    return image


def storybook(surf: pygame.Surface, rect: pygame.Rect) -> None:
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, (92, 58, 32), rect, border_radius=10)
    inner = rect.inflate(-10, -10)
    pygame.draw.rect(surf, (214, 176, 110), inner, border_radius=8)
    page = inner.inflate(-8, -8)
    pygame.draw.rect(surf, (250, 244, 226), page, border_radius=6)
    for corner, dx, dy in (
        (inner.topleft, 8, 8),
        (inner.topright, -8, 8),
        (inner.bottomleft, 8, -8),
        (inner.bottomright, -8, -8),
    ):
        pygame.draw.circle(surf, (176, 48, 44), (corner[0] + dx, corner[1] + dy), 4)
    # gutter
    pygame.draw.line(surf, (190, 160, 120), (rect.centerx, rect.top + 18), (rect.centerx, rect.bottom - 18), 2)


def parchment(surf, rect) -> None:
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, (248, 236, 204), rect, border_radius=6)
    pygame.draw.rect(surf, (176, 132, 72), rect, 2, border_radius=6)


def bag_sprite(size) -> pygame.Surface:
    def build():
        ink = Ink(80, 70)
        ink.ellipse(8, 20, 64, 44, (110, 68, 32))
        ink.ellipse(14, 24, 52, 34, (150, 96, 48))
        ink.ellipse(24, 10, 32, 18, (120, 76, 36))
        ink.line((30, 16), (18, 6), (90, 56, 28), 3)
        ink.line((50, 16), (62, 6), (90, 56, 28), 3)
        ink.rect(36, 28, 8, 6, GOLD)
        return ink.s

    return _cached(("bag",), build, size)

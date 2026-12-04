"""Pixel faces, mines, and flags for Minesweeper.

Drawn at sprite size and scaled with nearest-neighbor so the board
keeps the hard edges of the classic desktop game.
"""

from __future__ import annotations

import pygame

_CACHE: dict[tuple, pygame.Surface] = {}

Y = (255, 220, 32)
K = (16, 16, 16)
W = (255, 255, 255)
S = (210, 170, 20)
R = (220, 0, 0)
G = (64, 64, 64)


def _paint(rows, palette) -> pygame.Surface:
    h = len(rows)
    w = max(len(row) for row in rows)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            color = palette.get(ch)
            if color:
                surf.set_at((x, y), color)
    return surf


_FACE = {
    "ok": (
        "......kkkkkkkkkkkk......",
        "....kkyyyyyyyyyyyykk....",
        "...kyyyyyyyyyyyyyyyyk...",
        "..kyyyyyyyyyyyyyyyyyyk..",
        ".kyyyyyyyyyyyyyyyyyyyyk.",
        ".kyyykkkyyyyyykkkyyyyyk.",
        "kyyyykkkyyyyyykkkyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyykyyyyyyyyyyykyyyyyk",
        ".kyyykyyyyyyyyyyykyyyyk.",
        ".kyyyykkkkkkkkkkkkkyyyk.",
        "..kyyyyyyyyyyyyyyyyyyk..",
        "...kyyyyyyyyyyyyyyyyk...",
        "....kkyyyyyyyyyyyykk....",
        "......kkkkkkkkkkkk......",
    ),
    "wow": (
        "......kkkkkkkkkkkk......",
        "....kkyyyyyyyyyyyykk....",
        "...kyyyyyyyyyyyyyyyyk...",
        "..kyyyyyyyyyyyyyyyyyyk..",
        ".kyyykkkyyyyyykkkyyyyyk.",
        "kyyyykkkyyyyyykkkyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyykkkkkkkyyyyyyyyk",
        "kyyyyyykwwwwwwkyyyyyyyyk",
        "kyyyyyykwwwwwwkyyyyyyyyk",
        "kyyyyyyykkkkkkkyyyyyyyyk",
        ".kyyyyyyyyyyyyyyyyyyyyk.",
        "..kyyyyyyyyyyyyyyyyyyk..",
        "...kyyyyyyyyyyyyyyyyk...",
        "....kkyyyyyyyyyyyykk....",
        "......kkkkkkkkkkkk......",
        "........................",
    ),
    "lost": (
        "......kkkkkkkkkkkk......",
        "....kkyyyyyyyyyyyykk....",
        "...kyyyyyyyyyyyyyyyyk...",
        "..kyyykyyyyyyyyykyyyyk..",
        ".kyyykyykyyyyykyykyyyyk.",
        ".kyyyyykyyyyyyykyyyyyyk.",
        "kyyyyyykyyyyyyykyyyyyyyk",
        "kyyyyyyykyyyyykyyyyyyyyk",
        "kyyyyyyyyykkkyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyykkkkkkkkkkkkkyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        ".kyyyyyyyyyyyyyyyyyyyyk.",
        "..kyyyyyyyyyyyyyyyyyyk..",
        "...kyyyyyyyyyyyyyyyyk...",
        "....kkyyyyyyyyyyyykk....",
        "......kkkkkkkkkkkk......",
        "........................",
    ),
    "won": (
        "......kkkkkkkkkkkk......",
        "....kkyyyyyyyyyyyykk....",
        "...kyyyyyyyyyyyyyyyyk...",
        "..kyyyyyyyyyyyyyyyyyyk..",
        ".kkkkkkkkkkkkkkkkkkkkkk.",
        "kwwwwwwwwwwwwwwwwwwwwwk.",
        "kwwwkkwwwwwwwwkkwwwwwk.",
        "kwwwkkwwwwwwwwkkwwwwwk.",
        "kwwwwwwwwwwwwwwwwwwwwwk.",
        ".kkkkkkkkkkkkkkkkkkkkkk.",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyyyyyyyyyyyyyyyyyyyyk",
        "kyyyykyyyyyyyyyyykyyyyyk",
        ".kyyykyyyyyyyyyyykyyyyk.",
        ".kyyyykkkkkkkkkkkkkyyyk.",
        "..kyyyyyyyyyyyyyyyyyyk..",
        "...kyyyyyyyyyyyyyyyyk...",
        "....kkyyyyyyyyyyyykk....",
        "......kkkkkkkkkkkk......",
        "........................",
    ),
}

_MINE = (
    ".......k.......",
    ".......k.......",
    "..k...kkk...k..",
    "...k..kkk..k...",
    "....k.kkk.k....",
    ".....kkkkk.....",
    ".kkkkkwwkkk....",
    "kkkkkkkkkkkkkk.",
    ".kkkkkwwkkk....",
    ".....kkkkk.....",
    "....k.kkk.k....",
    "...k..kkk..k...",
    "..k...kkk...k..",
    ".......k.......",
    ".......k.......",
)

_FLAG = (
    "......k........",
    "......k........",
    "....rrrk.......",
    "...rrrrrk......",
    "..rrrrrrrk.....",
    "...rrrrrk......",
    "....rrrk.......",
    "......k........",
    "......k........",
    "......k........",
    "......k........",
    "....kkkkk......",
    "...kkkkkkk.....",
    "..kkkkkkkkk....",
    "...............",
)


def _scaled(name, source, size) -> pygame.Surface:
    key = (name, size)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    image = pygame.transform.scale(source, (size, size))
    _CACHE[key] = image
    return image


def face(mood: str, size: int) -> pygame.Surface:
    mood = mood if mood in _FACE else "ok"
    base_key = ("face", mood)
    base = _CACHE.get(base_key)
    if base is None:
        base = _paint(_FACE[mood], {"y": Y, "k": K, "w": W, "s": S})
        _CACHE[base_key] = base
    return _scaled(("face", mood), base, size)


def mine(size: int) -> pygame.Surface:
    base = _CACHE.get("mine")
    if base is None:
        base = _paint(_MINE, {"k": K, "w": W})
        _CACHE["mine"] = base
    return _scaled("mine", base, size)


def flag(size: int) -> pygame.Surface:
    base = _CACHE.get("flag")
    if base is None:
        base = _paint(_FLAG, {"k": K, "r": R})
        _CACHE["flag"] = base
    return _scaled("flag", base, size)

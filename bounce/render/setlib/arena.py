"""arena: a battle arena (saved set; metadata in arena.json). A square stone fighting platform at the origin, tiered
stands on three sides, floodlight towers, banners. Best with look dusk (default) or neon."""
import math
import random

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    rng = random.Random(5)
    plane("arena_ground", -900, -900, 900, 900, -0.5, _noise_mat("arena_dirt", "#8a6a4a", "#a07c58", scale=30.0, rough=0.95, bump=0.2))
    stone, trim = mat("ar_stone", "#a1a1aa", 0.7), mat("ar_trim", "#52525b", 0.7)
    red, blue, gold = mat("ar_red", "#dc2626", 0.5), mat("ar_blue", "#2563eb", 0.5), mat("ar_gold", "#fbbf24", 0.3)
    P = Batch("arena_floor")
    P.box((0, 0, -0.15), (30, 30, 0.7), stone)
    P.box((0, 0, 0.12), (26, 26, 0.1), trim)
    P.box((0, 0, 0.14), (3, 3, 0.08), gold)                                       # centre mark
    P.build()
    B = Batch("arena_stands")
    for tier in range(9):                                                         # three sides of stepped stands
        z, d = 1.0 + tier * 1.6, 22 + tier * 2.4
        col = (red, blue)[tier % 2]
        B.box((0, -d, z), (70 + tier * 3, 2.4, 2.0), stone if tier % 3 == 2 else col)
        B.box((-d - 6, -4, z), (2.4, 50 + tier * 2, 2.0), col if tier % 2 else stone)
        B.box((d + 6, -4, z), (2.4, 50 + tier * 2, 2.0), col if tier % 2 else stone)
    B.build()
    G = Batch("arena_crowd")                                                      # blocky spectators in the stands
    skin = [mat("sp_%d" % i, c, 0.7) for i, c in enumerate(("#f5cd9d", "#c68642", "#8d5524", "#ffdbac"))]
    shirt = [mat("sh_%d" % i, c, 0.7) for i, c in enumerate(("#ef4444", "#3b82f6", "#22c55e", "#facc15", "#a855f7", "#f97316"))]
    for tier in range(1, 9):
        z, d = 2.4 + tier * 1.6, 22 + tier * 2.4
        for k in range(26):
            x = -34 + k * 2.7 + rng.uniform(-0.3, 0.3)
            G.box((x, -d + 0.2, z + 0.9), (1.2, 0.8, 1.8), rng.choice(shirt))
            G.box((x, -d + 0.2, z + 2.2), (0.9, 0.9, 0.9), rng.choice(skin))
    G.build()
    for side in (-1, 1):                                                          # floodlight towers
        T = Batch("tower")
        T.box((side * 30, -14, 10), (1.0, 1.0, 20), trim)
        T.build()
        S.box("flood", (side * 30, -13, 20.5), (5.0, 1.0, 2.6), emit_mat("flood", "#fef9c3", 5.0), bevel=0.1)
    for (x, c) in ((-14, red), (14, blue)):                                       # hanging banners
        S.box("banner", (x, -21.2, 8.0), (5.0, 0.3, 9.0), c, bevel=0.05)
        S.box("banner_star", (x, -21.0, 8.5), (2.0, 0.1, 2.0), gold, yaw=0.0, bevel=0.02)

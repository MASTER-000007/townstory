"""blind_city: a wide city street at dusk (saved set; metadata in blind_city.json).

Actors stand on the road around the origin (y -6..12). The street runs away from the camera (toward -y) between
tall lit buildings; a skyline closes the far end; lamps and parked cars line the curbs. Made for "Blindfold"."""
import math
import random

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    rr = random.Random(21)
    plane("bc_ground", -900, -900, 900, 900, 0.0, _noise_mat("bc_ground", "#3d4150", "#4a4e60", scale=24.0, rough=0.9, bump=0.1))
    asph = _noise_mat("bc_asph", "#2d303b", "#383c49", scale=16.0, rough=0.85, bump=0.12, speck="#1a1c24")
    side = _noise_mat("bc_side", "#8e8c93", "#a29fa8", scale=30.0, rough=0.8, bump=0.1)
    line_y, line_w = mat("bc_line_y", "#e8b92c", 0.6), mat("bc_line_w", "#e9e9ee", 0.6)
    G = Batch("bc_ground_b")
    G.box((0, -150, 0.03), (26.0, 500.0, 0.06), asph)                       # road x -13..13
    for s in (-1, 1):
        G.box((s * 16.0, -150, 0.2), (6.0, 500.0, 0.4), side)               # sidewalks
        G.box((s * 13.1, -150, 0.22), (0.35, 500.0, 0.44), side)            # curb
    for y in range(30, -330, -9):                                           # centre dashes
        G.box((0, y, 0.07), (0.45, 4.5, 0.03), line_y)
    for y in (-16.0, 44.0):                                                 # crosswalks
        for x in range(-11, 12, 2):
            G.box((x, y, 0.07), (1.0, 5.0, 0.03), line_w)
    G.build()
    # buildings both sides ---------------------------------------------------------------------------------------
    walls = [mat("bc_w%d" % i, c, 0.8) for i, c in enumerate(("#6a5f7a", "#7d6a6a", "#5b6680", "#76707f", "#8a7a70", "#4f5a72"))]
    glass = emit_mat("bc_glass", "#2c3550", 0.35)
    lit = emit_mat("bc_lit", "#ffd27a", 2.2)
    litb = emit_mat("bc_litb", "#ffb061", 2.0)
    roof = mat("bc_roof", "#2b2d38", 0.9)
    trim = mat("bc_trim", "#3a3d4c", 0.7)
    B = Batch("bc_buildings")
    for sd in (-1, 1):
        y = 34.0
        while y > -330:
            depth = rr.uniform(13, 24)
            w = rr.uniform(20, 34)
            h = rr.choice((18, 22, 26, 30, 36, 44, 52)) + rr.uniform(-2, 3)
            x0 = sd * 19.0
            cx = x0 + sd * w / 2
            cy = y - depth / 2
            B.box((cx, cy, h / 2), (w, depth, h), rr.choice(walls))
            B.box((cx, cy, h + 0.4), (w + 0.6, depth + 0.6, 0.8), roof)
            B.box((x0 + sd * 0.1, cy, 3.0), (0.4, depth, 0.5), trim)
            for fz in range(1, int(h / 4.4)):
                z = 1.4 + fz * 4.4 + 0.2
                n = max(1, int(depth / 4.0))
                for c in range(n):
                    yy = y - 2.4 - c * (depth - 3.0) / max(1, n - 1 if n > 1 else 1) if n > 1 else cy
                    r = rr.random()
                    m = lit if r < 0.42 else (litb if r < 0.5 else glass)
                    B.box((x0 - sd * 0.02, yy, z), (0.25, 2.4, 2.6), m)
            y -= depth + rr.uniform(0.6, 2.5)
    # skyline at the end of the street ----------------------------------------------------------------------------
    far = mat("bc_far", "#3a3563", 0.9)
    for i in range(34):
        x = -150 + i * 9.2 + rr.uniform(-2, 2)
        h = rr.uniform(30, 90)
        B.box((x, -345, h / 2), (rr.uniform(10, 18), 14, h), far)
        for k in range(int(h / 6)):
            if rr.random() < 0.5:
                B.box((x + rr.uniform(-4, 4), -337.8, 5 + k * 6), (1.4, 0.2, 1.8), lit)
    B.build()
    # lamps -------------------------------------------------------------------------------------------------------
    L = Batch("bc_lamps")
    pole, lamp = mat("bc_pole", "#23252e", 0.6), emit_mat("bc_lamp", "#ffe2a8", 3.0)
    for sd in (-1, 1):
        for y in range(20, -300, -24):
            L.box((sd * 13.9, y, 4.6), (0.4, 0.4, 9.2), pole)
            L.box((sd * 12.6, y, 9.3), (3.0, 0.3, 0.3), pole)
            L.box((sd * 11.3, y, 9.0), (1.2, 0.8, 0.35), lamp)
    L.build()
    # parked cars ---------------------------------------------------------------------------------------------------
    C = Batch("bc_cars")
    cols = [mat("bc_c%d" % i, c, 0.45) for i, c in enumerate(("#c0392b", "#2e6fbf", "#d4a72c", "#e8e8ec", "#2f8f5a", "#6b4fbf"))]
    dark, glassc = mat("bc_tire", "#14151a", 0.9), mat("bc_cg", "#1d2a3f", 0.2)
    for i, (x, y, yaw) in enumerate(((-9.6, -22, 0), (9.6, -30, 0), (-9.8, -52, 0), (9.7, -66, 0), (-9.7, -88, 0), (9.6, -104, 0),
                                       (-9.8, -126, 0), (9.8, -142, 0))):
        c = cols[i % len(cols)]
        C.box((x, y, 1.5), (4.0, 8.6, 1.9), c)
        C.box((x, y - 0.4, 3.1), (3.5, 4.6, 1.4), glassc)
        for wx in (-1.9, 1.9):
            for wy in (-2.8, 2.8):
                C.box((x + wx, y + wy, 0.9), (0.5, 1.6, 1.6), dark)
    C.build()

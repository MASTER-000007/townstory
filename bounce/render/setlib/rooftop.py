"""rooftop: a city rooftop (saved set; metadata in rooftop.json). Actors on the roof around the origin, parapet and
water tank behind them (-y), a lit skyline beyond. Best with look dusk (default) or neon."""
import math
import random

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    rng = random.Random(21)
    roof = _noise_mat("roof_tar", "#3a3d46", "#4a4e59", scale=40.0, rough=0.9, bump=0.2)
    plane("far_ground", -900, -900, 900, 900, -60.0, mat("abyss", "#14121f", 0.9))
    concrete = mat("roof_edge", "#9ca3af", 0.8)
    dark = mat("roof_dark", "#3f3f46", 0.8)
    metal = mat("roof_metal", "#6b7280", 0.5)
    G = Batch("roof")
    G.box((0, -1.0, -0.4), (46.0, 30.0, 0.8), roof)                               # the roof slab (top at z = 0)
    G.box((0, -16.2, 0.9), (46.0, 1.2, 1.8), concrete)                            # back parapet
    G.box((-23.3, -1.0, 0.9), (1.2, 30.0, 1.8), concrete)
    G.box((23.3, -1.0, 0.9), (1.2, 30.0, 1.8), concrete)
    G.box((0, 14.2, 0.9), (46.0, 1.2, 1.8), concrete)
    for x in (-16, -6, 8, 18):                                                    # AC units + vents
        G.box((x, -12.0, 1.1), (4.0, 3.0, 2.2), metal)
        G.box((x, -12.0, 2.3), (3.4, 2.4, 0.2), dark)
    G.box((-18, -3.0, 0.15), (7.0, 0.3, 0.3), dark)
    G.build()
    # water tank on legs
    T = Batch("tank")
    for (x, y) in ((-1.8, -1.8), (1.8, -1.8), (-1.8, 1.8), (1.8, 1.8)):
        T.box((18 + x, -9 + y, 2.2), (0.4, 0.4, 4.4), dark)
    T.build()
    tank = mat("tank_wood", "#7a4a2c", 0.7)
    Tb = Batch("tank_body")
    Tb.cone((18, -9, 4.4), 2.6, 2.6, 4.2, tank, sides=14)
    Tb.cone((18, -9, 8.6), 2.7, 0.2, 1.4, dark, sides=14)
    Tb.build()
    # antenna with a red blinking-looking light
    A = Batch("antenna")
    A.box((-14, -12, 6.0), (0.3, 0.3, 12.0), metal)
    A.box((-14, -12, 8.0), (3.0, 0.2, 0.2), metal)
    A.box((-14, -12, 10.0), (2.0, 0.2, 0.2), metal)
    A.build()
    S.box("antenna_light", (-14, -12, 12.2), (0.5, 0.5, 0.5), emit_mat("antenna_light", "#ef4444", 6.0), bevel=0.1)
    # skyline: lit windows
    win_y, win_p = emit_mat("win_y", "#ffd27a", 2.4), emit_mat("win_p", "#f472b6", 2.2)
    win_c = emit_mat("win_c", "#67e8f9", 2.0)
    wins = (win_y, win_y, win_y, win_p, win_c)
    cols = [mat("bld_%d" % i, c, 0.7) for i, c in enumerate(("#2a2540", "#352f52", "#241f38", "#40375f"))]
    for row, (y0, hmin, hmax) in enumerate(((-46, 18, 50), (-80, 30, 90), (-130, 45, 140))):
        x = -260.0
        while x < 260:
            w = rng.uniform(9, 20)
            h = rng.uniform(hmin, hmax)
            d = rng.uniform(10, 16)
            b = Batch("bld%d_%d" % (row, int(x)))
            b.box((x, y0, h / 2 - 60 if row else h / 2 - 6), (w, d, h), rng.choice(cols))
            bw = Batch("win%d_%d" % (row, int(x)))
            wm = rng.choice(wins)
            cols_n, rows_n = max(1, int(w / 3.2)), max(1, int(h / 4.0))
            for cx in range(cols_n):
                for cz in range(rows_n):
                    if rng.random() < 0.55:
                        continue
                    bw.box((x - w / 2 + 1.6 + cx * 3.2, y0 + d / 2 + 0.05, (h / 2 - 60 if row else h / 2 - 6) - h / 2 + 2.5 + cz * 4.0),
                           (1.6, 0.1, 2.0), wm)
            b.build()
            bw.build()
            x += w + rng.uniform(1.5, 6)



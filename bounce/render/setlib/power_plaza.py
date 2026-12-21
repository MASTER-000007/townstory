"""power_plaza: the town square with the Power Distribution Machine on a round dais (saved set; metadata in power_plaza.json).

Actors stand on the plaza (y -6..12); the machine prop goes on the dais at (0, -17, 0.9) behind them. Colourful anime-town shops
on both sides and a row behind, trees, lamps, flags. Made for "In This Town, Everyone Gets an Anime Power"."""
import math
import random

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    rr = random.Random(5)
    plane("pp_grass", -900, -900, 900, 900, -0.03, _noise_mat("pp_grass", "#6fbf5a", "#7ccd62", scale=26.0, rough=0.9, bump=0.05))
    stone = _noise_mat("pp_stone", "#d8d2c4", "#e6e0d2", scale=22.0, rough=0.8, bump=0.06)
    tile = mat("pp_tile", "#4fb3c9", 0.6)
    tile2 = mat("pp_tile2", "#f2b84b", 0.6)
    dais = mat("pp_dais", "#c9c4d6", 0.5)
    spoke = mat("pp_spoke", "#bdb6a6", 0.8)
    G = Batch("pp_ground")
    G.cone((0, -4, 0.0), 44.0, 44.0, 0.08, stone, sides=64)
    G.cone((0, -4, 0.08), 30.0, 30.0, 0.04, tile, sides=64)
    G.cone((0, -4, 0.12), 28.0, 28.0, 0.04, stone, sides=64)
    G.cone((0, -4, 0.16), 14.5, 14.5, 0.03, tile2, sides=64)
    G.cone((0, -4, 0.19), 14.0, 14.0, 0.03, stone, sides=64)
    G.cone((0, -17, 0.0), 11.0, 10.4, 0.5, dais, sides=48)
    G.cone((0, -17, 0.5), 9.6, 9.2, 0.4, dais, sides=48)
    for k in range(8):                                   # paving spokes
        a = k * math.pi / 4
        G.box((math.cos(a) * 36, -4 + math.sin(a) * 36, 0.1), (28.0, 1.0, 0.04), spoke, yaw=math.degrees(a))
    G.build()
    # shops ---------------------------------------------------------------------------------------------------------
    walls = [mat("pp_w%d" % i, c, 0.8) for i, c in enumerate(("#f6d7ae", "#cfe3f5", "#f6c3d4", "#d7f0c8", "#ffe9a3", "#e1d2f5"))]
    roofs = [mat("pp_r%d" % i, c, 0.7) for i, c in enumerate(("#e0524a", "#3b6bd6", "#36a37a", "#8a5ac8", "#f08a24"))]
    awn = [mat("pp_a%d" % i, c, 0.7) for i, c in enumerate(("#ff6b6b", "#4dabf7", "#51cf66", "#ffd43b", "#cc5de8"))]
    glass = emit_mat("pp_glass", "#7fa6c9", 0.5)
    lit = emit_mat("pp_lit", "#ffd27a", 2.2)
    door = mat("pp_door", "#7a4a2a", 0.8)
    B = Batch("pp_shops")

    def shop(cx, cy, w, d, h, yaw_front):
        c = rr.choice(walls)
        B.box((cx, cy, h / 2), (w, d, h), c)
        B.box((cx, cy, h + 0.5), (w + 1.2, d + 1.2, 1.0), rr.choice(roofs))
        B.box((cx, cy, h + 1.6), (w * 0.55, d * 0.55, 1.4), rr.choice(roofs))
        fx, fy = (0, 1) if yaw_front == 0 else ((1, 0) if yaw_front == 90 else (-1, 0))
        ox, oy = fx * (d / 2 if fx == 0 else w / 2), fy * (d / 2 if fy else 0)
        if yaw_front == 0:
            y = cy + d / 2
            B.box((cx, y + 1.2, 3.3), (w * 0.9, 2.4, 0.5), rr.choice(awn))
            B.box((cx - w * 0.2, y + 0.05, 2.0), (3.0, 0.15, 3.6), door)
            for i in range(int(h / 4)):
                for j in (-1, 1):
                    B.box((cx + j * w * 0.28, y + 0.05, 6.4 + i * 4.2), (3.0, 0.15, 2.4), lit if rr.random() < 0.55 else glass)
        else:
            sx = 1 if yaw_front == 90 else -1
            x = cx + sx * w / 2
            B.box((x + sx * 1.2, cy, 3.3), (2.4, d * 0.9, 0.5), rr.choice(awn))
            B.box((x + sx * 0.05, cy - d * 0.2, 2.0), (0.15, 3.0, 3.6), door)
            for i in range(int(h / 4)):
                for j in (-1, 1):
                    B.box((x + sx * 0.05, cy + j * d * 0.28, 6.4 + i * 4.2), (0.15, 3.0, 2.4), lit if rr.random() < 0.55 else glass)

    y = 16.0
    while y > -52:                                        # left row (screen-right is -x ... both sides built)
        d = rr.uniform(12, 17)
        shop(-36.0 - rr.uniform(0, 3), y - d / 2, rr.uniform(14, 20), d, rr.choice((9, 12, 15, 18)), 90)
        shop(36.0 + rr.uniform(0, 3), y - d / 2, rr.uniform(14, 20), d, rr.choice((9, 12, 15, 18)), -90)
        y -= d + rr.uniform(1, 3)
    x = -34.0
    while x < 36:                                         # row behind the machine
        w = rr.uniform(13, 19)
        shop(x + w / 2, -52.0, w, 12, rr.choice((12, 16, 20, 26)), 0)
        x += w + rr.uniform(1, 2.5)
    far = mat("pp_far", "#8fa5c9", 0.9)
    for i in range(14):                                   # far hills
        hx = -170 + i * 26 + rr.uniform(-6, 6)
        B.cone((hx, -150, 0), rr.uniform(34, 52), 2, rr.uniform(22, 44), far, sides=9)
    B.build()
    # trees, lamps, flags ---------------------------------------------------------------------------------------------
    T = Batch("pp_trees")
    trunk, leaf, leaf2 = mat("pp_trunk", "#7a5230", 0.9), mat("pp_leaf", "#3fa34d", 0.8), mat("pp_leaf2", "#57b85a", 0.8)
    for (tx, ty) in ((-22, -2), (22, -2), (-25, 8), (25, 9), (-20, -30), (20, -30), (-29, -14), (29, -14)):
        T.cone((tx, ty, 0), 0.7, 0.55, 4.2, trunk, sides=7)
        T.cone((tx, ty, 3.2), 3.6, 0.0, 5.6, leaf, sides=9)
        T.cone((tx, ty, 6.0), 2.7, 0.0, 4.4, leaf2, sides=9)
    pole, bulb = mat("pp_pole", "#2b2f3d", 0.5), emit_mat("pp_bulb", "#ffe2a8", 3.2)
    flag = [mat("pp_f%d" % i, c, 0.7) for i, c in enumerate(("#ff6b6b", "#ffd43b", "#4dabf7", "#51cf66"))]
    for lx in (-17, -9, 9, 17):
        T.box((lx, -9.0, 4.5), (0.35, 0.35, 9.0), pole)
        T.box((lx, -9.0, 9.2), (1.3, 1.3, 0.5), bulb)
    for k in range(10):                                   # bunting between the two outer shop rows
        fx = -26 + k * 5.8
        T.box((fx, -30.0, 7.5 - 0.9 * abs(math.sin(k * 0.8))), (1.4, 0.08, 1.8), flag[k % 4])
    T.build()

"""crystal_cave: a dark cave lit by glowing crystals (saved set; metadata in crystal_cave.json). Rock walls and a
ceiling with stalactites close around the actors; crystal clusters on the floor and walls glow purple and cyan; a
shallow glowing pool behind. Uses the night look (the ceiling hides the sky)."""
import math
import random

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    rng = random.Random(33)
    rock = _noise_mat("cave_rock", "#4a3d66", "#5d4e82", scale=12.0, rough=0.9, bump=0.5, detail=5)
    plane("cave_floor", -900, -900, 900, 900, 0.0, rock)
    wall = mat("cave_wall", "#53447a", 0.9)
    W = Batch("cave_walls")
    W.box((0, -26, 15), (90, 4, 30), wall)                                       # back wall
    W.box((-34, -4, 15), (4, 60, 30), wall)
    W.box((34, -4, 15), (4, 60, 30), wall)
    W.box((0, -4, 31), (90, 60, 4), wall)                                         # ceiling
    W.box((0, 30, 15), (90, 4, 30), wall)                                         # behind the camera
    W.build()
    stone = mat("cave_stone", "#5f4f8c", 0.9)
    St = Batch("stalac")
    for i in range(46):                                                           # stalactites down, stalagmites up
        x, y = rng.uniform(-32, 32), rng.uniform(-24, 18)
        if abs(x) < 7 and -6 < y < 8:
            continue
        h = rng.uniform(3, 9)
        St.cone((x, y, 29.0 - h), 0.15, rng.uniform(0.8, 1.7), h, stone, sides=6)
        if i % 2 and not (abs(x) < 9 and -8 < y < 9):
            St.cone((rng.uniform(-30, 30), rng.uniform(-23, -8), 0.0), rng.uniform(1.0, 1.8), 0.1, rng.uniform(2.5, 6.5), stone, sides=6)
    St.build()
    glows = [emit_mat("cr_p", "#a855f7", 3.0), emit_mat("cr_c", "#22d3ee", 3.0), emit_mat("cr_m", "#e879f9", 3.0)]
    C = Batch("cave_crystals")
    spots = []
    for i in range(34):
        x, y = rng.uniform(-30, 30), rng.uniform(-23, 10)
        if abs(x) < 6 and -5 < y < 7:
            continue
        spots.append((x, y))
        m = glows[i % 3]
        for j in range(rng.randint(2, 4)):
            h = rng.uniform(1.8, 5.5)
            C.cone((x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), 0.0), rng.uniform(0.35, 0.8), 0.05, h, m, sides=5)
    C.build()
    for (x, y) in spots[:6]:
        S.point((x, y, 2.5), "#a855f7" if int(x) % 2 else "#22d3ee", energy=260.0, radius=0.6)
    plane("cave_pool", -9, -20, 9, -10, 0.06, emit_mat("pool", "#38bdf8", 1.3))
    S.point((0, -2, 9.0), "#c4b5fd", energy=420.0, radius=1.0)

"""alien_planet: another world (saved set; metadata in alien_planet.json). Violet ground, teal rock spires, glowing
mushrooms, craters, and a huge ringed planet hanging in the sky. Uses the alien look."""
import math
import random

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    rng = random.Random(8)
    plane("alien_ground", -1200, -1200, 1200, 1200, 0.0,
          _noise_mat("alien_dust", "#7c5fb8", "#9a7bd6", scale=25.0, rough=0.95, bump=0.35, detail=5))
    rock_a, rock_b = mat("al_rock_a", "#2dd4bf", 0.6), mat("al_rock_b", "#0f766e", 0.7)
    crater = mat("al_crater", "#5b3f96", 0.95)
    R = Batch("alien_rocks")
    for i in range(48):
        x, y = rng.uniform(-110, 110), rng.uniform(-150, -14)
        if abs(x) < 16 and y > -22:
            continue
        h = rng.uniform(6, 34)
        R.cone((x, y, 0.0), rng.uniform(2.5, 6.0), rng.uniform(0.3, 1.4), h, rock_a if i % 3 else rock_b, sides=6)
    for i in range(10):
        x, y = rng.uniform(-40, 40), rng.uniform(-30, 14)
        if abs(x) < 9 and -8 < y < 9:
            continue
        R.cone((x, y, 0.0), rng.uniform(2.0, 4.5), rng.uniform(1.0, 2.5), rng.uniform(1.0, 3.0), rock_b, sides=7)
    R.build()
    C = Batch("alien_craters")
    for i in range(7):
        x, y = rng.uniform(-60, 60), rng.uniform(-60, 4)
        if abs(x) < 14 and -10 < y < 10:
            continue
        C.cone((x, y, 0.0), rng.uniform(5, 9), rng.uniform(3, 5), 0.35, crater, sides=16)
    C.build()
    glow_m = [emit_mat("mu_a", "#f0abfc", 2.8), emit_mat("mu_b", "#86efac", 2.8), emit_mat("mu_c", "#67e8f9", 2.8)]
    stem = mat("mu_stem", "#e9d5ff", 0.6)
    M = Batch("alien_mush")
    Mg = [Batch("alien_cap%d" % i) for i in range(3)]
    for i in range(34):
        x, y = rng.uniform(-45, 45), rng.uniform(-45, 12)
        if abs(x) < 10 and -9 < y < 10:
            continue
        h = rng.uniform(1.2, 3.8)
        M.cone((x, y, 0.0), 0.35, 0.25, h, stem, sides=6)
        Mg[i % 3].cone((x, y, h), rng.uniform(1.1, 2.0), 0.2, rng.uniform(0.7, 1.3), glow_m[i % 3], sides=8)
    M.build()
    for g in Mg:
        g.build()
    # the giant ringed planet
    planet = S.sphere_obj if hasattr(S, "sphere_obj") else None
    bpy_mod = S.bpy
    bpy_mod.ops.mesh.primitive_uv_sphere_add(radius=46, location=(-60, -330, 120), segments=48, ring_count=24)
    pl = bpy_mod.context.object
    pl.data.materials.append(mat("planet_body", "#fb923c", 0.8, emit=0.6))
    bpy_mod.ops.mesh.primitive_torus_add(major_radius=78, minor_radius=3.2, location=(-60, -330, 120),
                                         rotation=(math.radians(72), math.radians(8), 0))
    ring = bpy_mod.context.object
    ring.scale = (1.0, 1.0, 0.12)
    ring.data.materials.append(mat("planet_ring", "#fde68a", 0.7, emit=0.5))
    bpy_mod.ops.mesh.primitive_uv_sphere_add(radius=12, location=(110, -300, 150), segments=32, ring_count=16)
    moon = bpy_mod.context.object
    moon.data.materials.append(mat("planet_moon", "#c4b5fd", 0.8, emit=0.5))

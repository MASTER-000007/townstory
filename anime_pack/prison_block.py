"""prison_block: a high-security Roblox prison corridor with the villain's cell at the back (saved set).

Cell at the back (x -6..6, y -17..-6): bunk, toilet, barred window, sparse bars at the front (a face fits between the bars at x 0).
Corridor in front (y -5..10): guard stands here. Cold concrete, ceiling lamps, other cells left and right, number plate.
Made for "Everyone Gets an Anime Power" scene 9. Use look hall_night (cold, moody)."""
import math
import random

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    plane("pb_ground", -900, -900, 900, 900, -0.05, mat("pb_void", "#0b0c10", 0.9))
    conc = _noise_mat("pb_conc", "#5b6068", "#6c727b", scale=18.0, rough=0.9, bump=0.12, speck="#3a3e46")
    wall = _noise_mat("pb_wall", "#4b505a", "#575d68", scale=14.0, rough=0.9, bump=0.1)
    bar = mat("pb_bar", "#2a2e38", 0.5)
    steel = mat("pb_steel", "#7b8494", 0.4)
    dark = mat("pb_dark", "#16181f", 0.9)
    stripe = mat("pb_stripe", "#e0b020", 0.7)
    cold = emit_mat("pb_cold", "#cfe6ff", 4.0)
    win = emit_mat("pb_win", "#6e8fcf", 1.4)
    G = Batch("pb_main")
    G.box((0, -4, -0.1), (60, 40, 0.2), conc)                         # floor
    G.box((0, -17.5, 7.0), (60, 1.0, 14.0), wall)                      # back wall
    for sx in (-30.5, 30.5):
        G.box((sx, -4, 7.0), (1.0, 40, 14.0), wall)                    # side walls (stop short of the camera: y up to 16)
    G.box((-6.5, -11.5, 4.5), (1.0, 12, 9.0), wall)                    # cell side walls
    G.box((6.5, -11.5, 4.5), (1.0, 12, 9.0), wall)
    G.box((0, -11.5, 9.3), (14, 12, 0.6), wall)                        # cell ceiling slab
    G.box((0, -6.0, 9.0), (14, 0.5, 0.5), bar)                         # bar rails
    G.box((0, -6.0, 2.0), (14, 0.4, 0.35), bar)
    G.box((0, -6.0, 0.3), (14, 0.5, 0.5), bar)
    for i in range(-3, 4):
        x = i * 2.4 if i else 0.0
        if abs(i) == 0:
            continue
        x = (1.2 + (abs(i) - 1) * 2.4) * (1 if i > 0 else -1)
        G.box((x, -6.0, 4.5), (0.22, 0.22, 9.0), bar)
    # other cells left and right with dark interiors and bars
    for side in (-1, 1):
        for k in range(2):
            cx = side * (13.5 + k * 9.0)
            G.box((cx, -17.0, 4.5), (8.0, 0.5, 9.0), dark)
            for j in range(-3, 4):
                G.box((cx + j * 1.1, -6.0, 4.5), (0.2, 0.2, 9.0), bar)
            G.box((cx, -6.0, 9.0), (8.0, 0.4, 0.4), bar)
    # cell furniture
    G.box((-3.6, -13.2, 1.2), (3.0, 6.0, 0.5), steel)                   # bunk bottom
    G.box((-3.6, -13.2, 1.6), (2.8, 5.6, 0.4), mat("pb_mat", "#7e8aa6", 0.9))
    G.box((-3.6, -13.2, 4.2), (3.0, 6.0, 0.5), steel)
    for (bx, by) in ((-5.0, -15.9), (-2.2, -15.9), (-5.0, -10.5), (-2.2, -10.5)):
        G.box((bx, by, 2.6), (0.25, 0.25, 5.2), steel)
    G.box((4.6, -16.0, 1.0), (1.6, 1.6, 2.0), steel)                    # toilet
    G.box((0, -17.0, 6.2), (3.2, 0.3, 1.6), win)                        # barred window high on the back wall
    for j in range(-3, 4):
        G.box((j * 0.5, -16.8, 6.2), (0.12, 0.12, 1.7), dark)
    G.box((0, -6.05, 9.6), (3.0, 0.2, 1.2), stripe)                     # cell number plate
    for x in (-9, -3, 3, 9):
        G.box((x, -4, 9.4), (6.0, 1.8, 0.3), cold)                      # corridor ceiling lamps (emissive)
    for x in range(-28, 29, 8):                                         # floor stripe
        G.box((x, -4.5, 0.02), (4.0, 0.3, 0.02), stripe)
    G.build()
    try:                                                        # cold fill lights so faces read in the dark look
        import bpy
        for (x, y, z, e, col) in ((0.0, 5.0, 7.0, 1500.0, (0.75, 0.85, 1.0)), (0.0, -3.0, 8.0, 900.0, (0.7, 0.8, 1.0)),
                                  (0.0, -9.0, 8.0, 500.0, (0.7, 0.8, 1.0))):
            L = bpy.data.lights.new("pb_fill", "POINT")
            L.energy, L.color, L.shadow_soft_size, L.use_shadow = e, col, 5.0, False
            ob = bpy.data.objects.new("pb_fill", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (x, y, z)
    except Exception:
        pass

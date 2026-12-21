"""town_kit: the walled town of "Nobody Says Goodbye" (Town Pack, 2026-12-18). Blender side.

Builds four places from shared pieces (the thin files in setlib/ call into this module):
    town_gate / town_gate_open    the big stone town wall and its gatehouse seen from the town square. Closed: wooden
                                  doors, a double chain and a padlock, a "NO GOODBYES" banner. Open: doors swung back,
                                  and through the arch a road, a beach, the sea and a sunset.
    mayor_office / mayor_office_cards   the mayor's study (window, big desk, shelves, rug). The "_cards" version has the
                                  desk drawer pulled out and postcards spilled over the desk and the floor.
    seaside                       a golden-hour beach: sand, sea with foam, rocks, a pier, palms, an umbrella, a lighthouse,
                                  a sailboat, gulls.
Conventions as sets.py: studs, actors near the origin, camera on the +y side looking toward -y.
"""
import math
import random

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, _noise_mat, _brick_mat, grass_mat, cutaway, point

# ------------------------------------------------------------------ small helpers


def solid(name, pts, axis, a0, a1, material, shadows=True):
    """A convex polygon extruded into a prism. axis 'y': pts are (x, z) extruded from y=a0 to a1;
    axis 'x': pts are (y, z) extruded from x=a0 to a1."""
    n = len(pts)
    vs = []
    for a in (a0, a1):
        for (u, z) in pts:
            vs.append((u, a, z) if axis == "y" else (a, u, z))
    fs = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((k, k2, n + k2, n + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(material)
    me.update()
    ob = S._link(bpy.data.objects.new(name, me))
    if not shadows:
        ob.visible_shadow = False
    return ob


def gable(name, x, y, w, d, z0, h, material, over=0.8, along="x"):
    """Gable roof prism over a w (x) by d (y) house whose walls end at z0; ridge height h."""
    if along == "x":                      # ridge runs along x: triangle in (y, z)
        return solid(name, [(y - d / 2 - over, z0), (y + d / 2 + over, z0), (y, z0 + h)], "x", x - w / 2 - over,
                     x + w / 2 + over, material)
    return solid(name, [(x - w / 2 - over, z0), (x + w / 2 + over, z0), (x, z0 + h)], "y", y - d / 2 - over,
                 y + d / 2 + over, material)


def lamp_post(B, x, y, glow, pole, h=9.0):
    B.box((x, y, 0.4), (1.3, 1.3, 0.8), pole)
    B.box((x, y, h / 2), (0.4, 0.4, h), pole)
    B.box((x, y, h + 0.6), (1.5, 1.5, 1.3), glow)
    B.box((x, y, h + 1.5), (1.9, 1.9, 0.4), pole)


def round_tree(B, x, y, s, leaf, trunk):
    B.cone((x, y, 0.0), 0.55 * s, 0.4 * s, 3.4 * s, trunk, sides=6)
    for (dx, dy, dz, r) in ((0, 0, 4.4, 2.3), (1.2, 0.4, 3.9, 1.6), (-1.1, -0.3, 4.1, 1.7), (0.2, 0.9, 5.7, 1.5)):
        B.cone((x + dx * s, y + dy * s, (dz - r * 0.5) * s), r * s, r * 0.35 * s, r * 1.1 * s, leaf, sides=8)


def shuffle_colors(rng, cols):
    cols = list(cols)
    rng.shuffle(cols)
    return cols


# ------------------------------------------------------------------ the wall and the gatehouse

GATE_FRONT = -24.0          # y of the gate's front face (actors stand in front of it, y > -10)
ARCH_R, ARCH_Z0 = 7.5, 8.0  # half width of the opening and height where the arch starts to curve
WALL_H, GATE_H, TOWER_H = 15.0, 22.0, 31.0
FACE_Y = GATE_FRONT + 0.0


def stone_mats():
    # big sandy-grey blocks (about 3 x 1 studs), slightly different per part so the wall reads as built, not tiled
    return dict(
        stone=_brick_mat("tk_stone", "#c8c0b1", "#bdb4a3", "#8d8578", scale=0.38),
        dark=_brick_mat("tk_stone_dark", "#a7a094", "#9b9487", "#756f64", scale=0.38),
        trim=mat("tk_trim", "#e9e2d3", 0.8),
        roof=mat("tk_tower_roof", "#b5472f", 0.65),
        iron=mat("tk_iron", "#2a2e36", 0.45, spec=0.6),
        gold=mat("tk_gold", "#f2b632", 0.3, spec=0.8),
        wood=_noise_mat("tk_wood", "#80502e", "#6e4426", scale=3.0, rough=0.75, bump=0.25, detail=2),
        plank=mat("tk_plank", "#4e2f19", 0.8),
        win=emit_mat("tk_slit", "#1d2433", 1.0),
    )


def town_ground(open_view):
    """Cobbled square in front of the gate, grass everywhere else; open view: dirt road, beach and the sea beyond."""
    grass = grass_mat("tk_grass")
    plane("tk_grass", -900, -900, 900, 900, -0.02, grass)
    cobble = _noise_mat("tk_cobble", "#aaa090", "#c6bca9", scale=11.0, rough=0.92, speck="#6f685c", speck_scale=70.0,
                        bump=0.6, detail=6.0)
    G = Batch("tk_square")
    G.box((0, -6.0, 0.05), (130.0, 50.0, 0.1), cobble)
    pave = mat("tk_pave", "#d8cdb6", 0.9)
    G.cone((0, 0.0, 0.1), 11.5, 11.5, 0.06, pave, sides=36)             # lighter ring in the middle of the square
    G.cone((0, 0.0, 0.16), 10.0, 10.0, 0.05, mat("tk_pave2", "#b9ae98", 0.92), sides=36)
    G.cone((0, 0.0, 0.21), 4.5, 4.5, 0.05, pave, sides=36)
    road = _noise_mat("tk_road", "#b79868", "#c9ab7b", scale=18.0, rough=0.95, speck="#8f7550", bump=0.3)
    G.box((0, -60.0, 0.03), (16.5, 70.0, 0.06), road)                    # the road that runs out through the gate
    G.build(shadows=False)
    if open_view:
        sand = _noise_mat("tk_sand_out", "#e9d3a0", "#f2e2b8", scale=16.0, rough=0.95, speck="#c4aa6e", bump=0.15)
        plane("tk_sand_out", -400, -150, 400, -112, 0.0, sand)
        wet = mat("tk_wet", "#c4ab78", 0.5)
        plane("tk_wet", -400, -128, 400, -118, 0.01, wet)
        sea = _noise_mat("tk_sea", "#1478b8", "#2aa7d8", scale=60.0, rough=0.08, bump=0.0)
        plane("tk_sea", -3000, -3000, 3000, -126, -0.5, sea)
        # foam line + a glittering sun path
        F = Batch("tk_foam")
        foam = emit_mat("tk_foam", "#ffffff", 0.9)
        for i in range(-30, 31):
            F.box((i * 11.0, -128.0 + 1.2 * math.sin(i * 1.7), 0.05), (rng_len(i), 1.1, 0.08), foam)
        F.build(shadows=False)
        sun_disc("tk_sun", -10.0, -1500.0, 140.0, 90.0, "#ffd9a0", 9.0)
        glit = emit_mat("tk_glit", "#ffc27a", 2.2, alpha=0.55)
        plane("tk_glit", -55, -1500, 55, -130, -0.4, glit)
        # lighthouse on a rock far to the left, sailboat, gulls
        L = Batch("tk_light")
        rock = mat("tk_rock", "#6b6a72", 0.9)
        L.cone((-190.0, -420.0, -0.5), 46.0, 26.0, 14.0, rock, sides=7)
        red, white = mat("tk_lh_red", "#d6342c", 0.6), mat("tk_lh_white", "#f4f1ea", 0.6)
        for k in range(6):
            L.cone((-190.0, -420.0, 13.5 + k * 11.0), 15.0 - k * 1.5, 14.0 - k * 1.5, 11.0, red if k % 2 else white,
                   sides=10)
        L.cone((-190.0, -420.0, 79.5), 9.0, 9.0, 8.0, mat("tk_lh_dark", "#2a2e36", 0.5), sides=10)
        L.cone((-190.0, -420.0, 87.5), 10.5, 0.0, 9.0, red, sides=10)
        L.build(shadows=False)
        glow = S.box("tk_lh_glow", (-190.0, -420.0, 83.5), (7.0, 7.0, 6.0), emit_mat("tk_lh_lamp", "#fff0a8", 6.0),
                     bevel=0)
        B = Batch("tk_boat")
        hull, sail = mat("tk_hull", "#7a3b20", 0.6), mat("tk_sail", "#fafafa", 0.7)
        B.box((120.0, -330.0, 3.0), (26.0, 10.0, 6.0), hull)
        B.box((124.0, -330.0, 22.0), (1.2, 1.2, 36.0), mat("tk_mast", "#d9d9d9", 0.5))
        B.build(shadows=False)
        solid("tk_sail", [(-10.0, 0.0), (10.0, 0.0), (-10.0, 26.0)], "y", -331.0, -330.4, sail).location = (118.0, 0.0, 8.0)


def sun_disc(name, x, y, z, r, color, strength=9.0):
    pts = [(x + r * math.cos(2 * math.pi * k / 28), z + r * math.sin(2 * math.pi * k / 28)) for k in range(28)]
    return solid(name, pts, "y", y, y + 2.0, emit_mat(name, color, strength), shadows=False)


def rng_len(i):
    return 6.0 + (i * 7 % 5) * 1.3


def build_gate(rng, lk, open_view=False):
    m = stone_mats()
    town_ground(open_view)
    W = 26.0                                     # half width of the gatehouse
    D = 9.0                                      # depth of the gatehouse (the tunnel)
    y0, y1 = FACE_Y - D, FACE_Y                  # back face .. front face
    yc = (y0 + y1) / 2
    B = Batch("tk_gatehouse")
    # --- the block with a stepped (Roblox-style) arch cut out of it
    steps = 12
    top = ARCH_Z0 + ARCH_R
    B.box((-(W + ARCH_R) / 2, yc, ARCH_Z0 / 2), (W - ARCH_R, D, ARCH_Z0), m["stone"])
    B.box(((W + ARCH_R) / 2, yc, ARCH_Z0 / 2), (W - ARCH_R, D, ARCH_Z0), m["stone"])
    dz = ARCH_R / steps
    for i in range(steps):
        zc = ARCH_Z0 + (i + 0.5) * dz
        w = math.sqrt(max(ARCH_R ** 2 - ((zc - ARCH_Z0)) ** 2, 0.0)) + 0.02
        B.box((-(W + w) / 2, yc, zc), (W - w, D, dz + 0.01), m["stone"])
        B.box(((W + w) / 2, yc, zc), (W - w, D, dz + 0.01), m["stone"])
    B.box((0, yc, (top + GATE_H) / 2), (2 * W, D, GATE_H - top), m["stone"])
    # towers either side
    for s in (-1, 1):
        B.box((s * (W - 6.0), yc, (GATE_H + TOWER_H) / 2), (12.0, D, TOWER_H - GATE_H), m["dark"])
        # light trim line under the tower tops and above the arch
        B.box((s * (W - 6.0), y1 + 0.12, GATE_H + 0.3), (12.8, 0.3, 0.6), m["trim"])
        for k in range(5):                                       # battlements on the tower
            B.box((s * (W - 6.0) + (k - 2) * 2.6, y1 - 0.2, TOWER_H + 0.9), (1.5, 1.5, 1.8), m["dark"])
        # arrow slits
        B.box((s * (W - 6.0), y1 + 0.1, 15.0), (0.9, 0.2, 3.6), m["win"])
        B.box((s * (W - 6.0), y1 + 0.1, 26.0), (0.9, 0.2, 3.0), m["win"])
    B.box((0, y1 + 0.12, top + 0.4), (2 * ARCH_R + 3.0, 0.3, 0.8), m["trim"])   # sill line above the arch
    for k in range(-5, 6):                                       # battlements on the middle
        if abs(k) >= 4:
            continue
        B.box((k * 3.0, y1 - 0.2, GATE_H + 0.9), (1.7, 1.5, 1.8), m["stone"])
    B.build()
    # --- tower roofs: red cones with flags
    R = Batch("tk_tower_roofs")
    for s in (-1, 1):
        R.cone((s * (W - 6.0), yc, TOWER_H + 1.8), 8.6, 0.0, 12.0, m["roof"], sides=8)
        R.box((s * (W - 6.0), yc, TOWER_H + 15.0), (0.3, 0.3, 6.0), m["iron"])
    R.build()
    flag = [mat("tk_flag_a", "#ef476f", 0.7), mat("tk_flag_b", "#ffd166", 0.7)]
    for i, s in enumerate((-1, 1)):
        solid("tk_pennant", [(0.0, 0.0), (6.0, 1.3), (0.0, 2.6)], "y", yc - 0.15, yc + 0.15, flag[i]).location = (
            s * (W - 6.0) + 0.15, 0.0, TOWER_H + 17.0)
    # --- the wall around the town, running away to both sides
    Wl = Batch("tk_wall")
    wy0, wy1 = FACE_Y - 6.0, FACE_Y
    for s in (-1, 1):
        x0, x1 = s * W, s * 190.0
        Wl.box(((x0 + x1) / 2, (wy0 + wy1) / 2, WALL_H / 2), (abs(x1 - x0), wy1 - wy0, WALL_H), m["stone"])
        Wl.box(((x0 + x1) / 2, wy1 + 0.05, WALL_H + 0.25), (abs(x1 - x0), 0.5, 0.5), m["trim"])
        k = 0
        x = x0 + s * 2.0
        while abs(x) < 188.0:
            Wl.box((x, wy1 - 0.4, WALL_H + 1.2), (2.2, 1.8, 2.4), m["stone"])
            x += s * 4.6
            k += 1
        for t in (60.0, 120.0, 188.0):                           # round corner towers along the wall
            Wl.cone((s * t, wy1 - 2.0, 0.0), 6.0, 5.2, WALL_H + 5.0, m["dark"], sides=10)
            Wl.cone((s * t, wy1 - 2.0, WALL_H + 5.0), 6.8, 6.4, 1.4, m["trim"], sides=10)
            Wl.cone((s * t, wy1 - 2.0, WALL_H + 6.4), 6.2, 0.0, 6.5, m["roof"], sides=10)
    Wl.build()
    # --- the banner over the arch
    bw = S.box("tk_banner_board", (0, y1 + 0.35, top + 3.6), (21.0, 0.6, 4.6), mat("tk_banner", "#a8222b", 0.6), bevel=0.25)
    S.box("tk_banner_rim", (0, y1 + 0.2, top + 3.6), (22.2, 0.4, 5.8), m["trim"], bevel=0.3)
    K.text("NO GOODBYES", (0.0, y1 + 0.75, top + 3.6), 2.7, "#fff6e0", emit=0.0, extrude=0.12)
    # --- the doors
    if not open_view:
        Dr = Batch("tk_doors")
        for i in range(steps + 1):
            if i == 0:
                z_lo, z_hi, w = 0.0, ARCH_Z0, ARCH_R
            else:
                z_lo, z_hi = ARCH_Z0 + (i - 1) * dz, ARCH_Z0 + i * dz
                zc = (z_lo + z_hi) / 2
                w = math.sqrt(max(ARCH_R ** 2 - (zc - ARCH_Z0) ** 2, 0.0))
            if w < 0.3:
                continue
            for s in (-1, 1):
                Dr.box((s * (w / 2 + 0.05), y1 - 2.2, (z_lo + z_hi) / 2), (w - 0.1, 0.9, z_hi - z_lo + 0.01), m["wood"])
        for s in (-1, 1):
            for k in range(1, 6):                                # plank lines
                x = s * k * 1.25
                Dr.box((x, y1 - 1.7, 6.0), (0.12, 0.1, 11.8), m["plank"])
            for z in (3.0, 8.2, 13.2):                           # iron bands + rivets
                Dr.box((s * 3.8, y1 - 1.68, z), (7.3, 0.2, 0.65), m["iron"])
                for r in range(5):
                    Dr.box((s * (0.9 + r * 1.35), y1 - 1.55, z), (0.3, 0.14, 0.3), m["gold"])
            Dr.box((s * 0.95, y1 - 1.62, 5.0), (0.6, 0.3, 1.2), m["iron"])    # handles
        for row, z in enumerate((6.4, 8.4)):                     # two chains across the doors
            n = 15
            for k in range(n):
                x = -7.0 + k * (14.0 / (n - 1))
                if k % 2:
                    Dr.box((x, y1 - 1.45, z), (0.95, 0.55, 0.38), m["iron"])
                else:
                    Dr.box((x, y1 - 1.45, z), (0.38, 0.55, 0.95), m["iron"])
        Dr.box((0, y1 - 1.35, 7.4), (2.3, 0.9, 2.9), m["gold"])    # the padlock
        Dr.box((0, y1 - 1.3, 9.3), (1.3, 0.6, 0.45), m["iron"])
        Dr.box((-0.55, y1 - 1.3, 8.7), (0.3, 0.6, 1.2), m["iron"])
        Dr.box((0.55, y1 - 1.3, 8.7), (0.3, 0.6, 1.2), m["iron"])
        Dr.box((0, y1 - 0.88, 7.1), (0.5, 0.2, 0.9), m["iron"])
        Dr.build()
    else:
        Dr = Batch("tk_doors_open")                              # leaves swung back flat against the tunnel walls
        for s in (-1, 1):
            Dr.box((s * (ARCH_R - 0.45), y1 - 4.5, 4.4), (0.5, 7.2, 8.8), m["wood"])
            for z in (2.0, 5.0, 7.8):
                Dr.box((s * (ARCH_R - 0.7), y1 - 4.5, z), (0.2, 7.3, 0.5), m["iron"])
        Dr.build()
    # --- the town side: houses along the wall and the sides of the square, trees, lamps, flowers
    houses(rng, m)
    P = Batch("tk_props")
    glow = emit_mat("tk_lamp", "#ffe8a8", 3.0)
    pole = mat("tk_pole", "#2f3640", 0.5)
    for (x, y) in ((-13.0, -9.0), (13.0, -9.0), (-30.0, 3.0), (30.0, 3.0)):
        lamp_post(P, x, y, glow, pole)
    leaf = [mat("tk_leaf1", "#3fa548", 0.8), mat("tk_leaf2", "#5cc24a", 0.8)]
    trunk = mat("tk_trunk", "#7a4a2c", 0.9)
    for (x, y, sc) in ((-24.0, -13.0, 1.2), (24.0, -13.0, 1.25), (-48.0, 6.0, 1.4), (50.0, 8.0, 1.3), (-66.0, -10.0, 1.5),
                       (68.0, -12.0, 1.4), (-36.0, 22.0, 1.4), (38.0, 24.0, 1.5), (-12.0, 30.0, 1.5), (12.0, 32.0, 1.4)):
        round_tree(P, x, y, sc, rng.choice(leaf), trunk)
    soil = mat("tk_soil", "#6a3e2a", 0.95)
    beds = [mat("tk_bed%d" % i, c, 0.8) for i, c in enumerate(("#ff5d8f", "#ffd23f", "#b388ff", "#ff8c42"))]
    for (x, y) in ((-17.0, -16.0), (17.0, -16.0)):               # flower beds flanking the gate road
        P.box((x, y, 0.3), (9.0, 2.4, 0.6), soil)
        for k in range(14):
            P.cone((x + rng.uniform(-4.0, 4.0), y + rng.uniform(-0.9, 0.9), 0.55), 0.38, 0.0, 0.7, rng.choice(beds), 6)
    P.build()
    # backdrop forest behind the camera side and far hills so no empty horizon
    T = Batch("tk_far")
    pine = mat("tk_pine", "#2f6b48", 0.85)
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(90, 300)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y < -60 and open_view:
            continue
        if y < -30 and abs(x) < 60:
            continue
        K.lowpoly_pine(T, x, y, rng.uniform(1.6, 2.6), pine, trunk, rot=rng.uniform(0, 1))
    T.build(shadows=False)


def houses(rng, m):
    walls = [mat("tk_hw%d" % i, c, 0.8) for i, c in enumerate(("#f6e3c3", "#f9c9b6", "#cfe8d5", "#d6e4f7", "#f7e08e",
                                                              "#e8d1f0"))]
    roofs = [mat("tk_hr%d" % i, c, 0.65) for i, c in enumerate(("#b5472f", "#4a6fa5", "#7a4a2c", "#3f7f5f"))]
    trim = mat("tk_htrim", "#ffffff", 0.6)
    door = mat("tk_hdoor", "#7a4a2c", 0.6)
    glass = emit_mat("tk_hwin", "#bfe6ff", 1.2)
    frame = mat("tk_hframe", "#ffffff", 0.5)
    spots = []
    for k, x in enumerate((-60.0, -47.0, -35.0)):                 # in front of the wall, left of the gate
        spots.append((x, -16.0, 0))
    for k, x in enumerate((35.0, 47.0, 60.0)):                    # ... and right of it
        spots.append((x, -16.0, 0))
    spots += [(-52.0, -2.0, 0), (-66.0, 2.0, 0), (54.0, -2.0, 0), (68.0, 3.0, 0)]
    for i, (x, y, _) in enumerate(spots):
        w, d, h = rng.choice((9.0, 10.0, 11.0)), rng.choice((7.0, 8.0)), rng.choice((7.0, 8.0, 9.0))
        B = Batch("tk_house")
        B.box((x, y, h / 2), (w, d, h), walls[i % len(walls)])
        B.box((x, y + d / 2 + 0.08, 0.5), (w + 0.4, 0.3, 1.0), trim)
        B.box((x - w * 0.25, y + d / 2 + 0.1, 2.6), (1.9, 0.3, 4.4), door)
        for wx in (w * 0.2, w * 0.38):
            B.box((x + wx - w * 0.05, y + d / 2 + 0.12, 4.6), (2.0, 0.3, 2.2), frame)
            B.box((x + wx - w * 0.05, y + d / 2 + 0.2, 4.6), (1.5, 0.2, 1.7), glass)
        B.build()
        gable("tk_roof", x, y, w, d, h, 3.6, roofs[i % len(roofs)], along="x")


# ------------------------------------------------------------------ the mayor's office


def build_office(rng, lk, cards=False):
    X, Y, H = 12.0, 8.0, 34.0
    floor = _noise_mat("mo_floor", "#8a5a36", "#7a4d2d", scale=5.0, rough=0.45, bump=0.12, detail=2)
    plane("mo_floor", -X - 40, -Y - 40, X + 40, Y + 40, 0.0, floor)
    wallm = mat("mo_wall", "#2f5d62", 0.85)
    panel = mat("mo_panel", "#7a4a2c", 0.6)
    trim = mat("mo_trim", "#f3ead7", 0.5)
    gold = mat("mo_gold", "#e9b43c", 0.3, spec=0.8)
    wood = mat("mo_wood", "#8b5a33", 0.45)
    dark = mat("mo_dark", "#4a2c17", 0.5)
    paper = mat("mo_paper", "#fbf6e7", 0.9)
    cols = [mat("mo_card%d" % i, c, 0.7) for i, c in enumerate(("#38bdf8", "#fb923c", "#34d399", "#f472b6", "#facc15", "#a78bfa"))]
    stamps = [mat("mo_stamp%d" % i, c, 0.6) for i, c in enumerate(("#dc2626", "#1d4ed8", "#15803d"))]

    def wall(name, c, size, p, n, extra=None):
        Bt = Batch(name)
        Bt.box((c[0], c[1], H / 2), (size[0], size[1], H), wallm)
        Bt.box((c[0], c[1], 2.2), (size[0] + 0.02, size[1] + 0.02, 4.4), panel)         # wood wainscot
        Bt.box((c[0], c[1], 4.5), (size[0] + 0.06, size[1] + 0.06, 0.35), trim)
        Bt.box((c[0], c[1], 0.3), (size[0] + 0.08, size[1] + 0.08, 0.6), trim)
        objs = Bt.build()
        if extra:
            objs += extra()
        cutaway(objs, p, n)

    def back():                                   # y = -Y: big arched window with the sunset, curtains, a clock
        out = []
        wb = Batch("mo_window")
        sky = emit_mat("mo_sky", "#ffbf80", 2.2)
        wb.box((0.0, -Y + 0.32, 7.0), (7.0, 0.12, 7.0), sky)
        for i in range(8):                        # stepped arch top of the window
            w = math.sqrt(max(3.5 ** 2 - ((i + 0.5) * 0.44) ** 2, 0.0))
            wb.box((0.0, -Y + 0.32, 10.5 + i * 0.44 + 0.22), (2 * w, 0.12, 0.45), sky)
        for z in (7.0,):
            wb.box((0.0, -Y + 0.4, z), (7.4, 0.2, 0.3), trim)
        wb.box((0.0, -Y + 0.4, 7.0), (0.3, 0.2, 7.4), trim)
        for sx in (-1, 1):
            wb.box((sx * 4.2, -Y + 0.5, 7.0), (0.5, 0.2, 7.6), trim)
            wb.box((sx * 5.3, -Y + 0.7, 6.8), (1.9, 0.6, 9.0), mat("mo_curtain", "#a8222b", 0.85))
        wb.box((0.0, -Y + 0.35, 11.7), (11.5, 0.3, 0.4), gold)
        # portrait of the mayor: a gold frame with a smug colour block
        wb.box((-9.5, -Y + 0.3, 8.0), (3.4, 0.3, 4.4), gold)
        wb.box((-9.5, -Y + 0.45, 8.0), (2.8, 0.2, 3.8), mat("mo_portrait", "#d9c7a0", 0.8))
        wb.box((-9.5, -Y + 0.6, 8.0), (1.4, 0.2, 1.6), mat("mo_face", "#e8b98a", 0.7))
        wb.box((-9.5, -Y + 0.62, 6.8), (2.0, 0.2, 1.0), mat("mo_suit", "#32404f", 0.7))
        out += wb.build()
        # a round clock on the other side
        cb = Batch("mo_clock")
        cb.cone((9.5, -Y + 0.45, 7.8), 1.8, 1.8, 0.3, gold, sides=20, rot=0.0)
        out += cb.build()
        return out

    wall("mo_back", (0, -Y - 0.25), (2 * X, 0.5), (0, -Y, 0), (0, 1, 0), back)
    wall("mo_front", (0, Y + 0.25), (2 * X, 0.5), (0, Y, 0), (0, -1, 0))

    def left():                                   # x = -X: bookshelf
        bb = Batch("mo_shelf")
        bb.box((-X + 0.9, -1.0, 6.0), (1.6, 12.0, 12.0 - 0.2), dark)
        bkc = [mat("mo_book%d" % i, c, 0.7) for i, c in enumerate(("#b91c1c", "#1d4ed8", "#15803d", "#d97706", "#7c3aed", "#0f766e"))]
        for row in range(5):
            z = 1.0 + row * 2.3
            bb.box((-X + 1.05, -1.0, z - 0.95), (1.5, 11.6, 0.2), wood)
            y = -6.4
            while y < 4.2:
                bw = rng.uniform(0.35, 0.75)
                bh = rng.uniform(1.2, 1.85)
                bb.box((-X + 1.3, y + bw / 2, z - 0.85 + bh / 2), (1.0, bw, bh), rng.choice(bkc))
                y += bw + 0.05
        return bb.build()

    def right():                                  # x = +X: a world globe on a stand + a flag + frames
        rb = Batch("mo_right")
        rb.box((X - 0.1, -3.0, 7.0), (0.12, 3.0, 2.2), gold)
        rb.box((X - 0.18, -3.0, 7.0), (0.1, 2.6, 1.8), mat("mo_ph", "#bde0fe", 0.8))
        rb.box((X - 0.1, 3.0, 7.0), (0.12, 3.0, 2.2), gold)
        rb.box((X - 0.18, 3.0, 7.0), (0.1, 2.6, 1.8), mat("mo_ph2", "#ffd6a5", 0.8))
        return rb.build()

    wall("mo_left", (-X - 0.25, 0), (0.5, 2 * Y), (-X, 0, 0), (1, 0, 0), left)
    wall("mo_right", (X + 0.25, 0), (0.5, 2 * Y), (X, 0, 0), (-1, 0, 0), right)
    # --- rug, desk, chair, lamp
    rug = Batch("mo_rug")
    rug.box((0.0, 1.0, 0.04), (16.0, 12.0, 0.08), mat("mo_rug", "#8e2c3a", 0.95))
    rug.box((0.0, 1.0, 0.09), (14.6, 10.6, 0.06), mat("mo_rug2", "#d9a441", 0.95))
    rug.box((0.0, 1.0, 0.14), (13.4, 9.4, 0.05), mat("mo_rug3", "#8e2c3a", 0.95))
    rug.build(shadows=False)
    D = Batch("mo_desk")
    top_z = 3.25
    cy = -4.2                                      # desk centre y (it faces the camera, mayor sits behind)
    D.box((0, cy, top_z), (11.0, 3.8, 0.4), wood)
    D.box((0, cy + 1.95, top_z - 0.3), (11.2, 0.25, 0.5), dark)                        # front lip
    for sx in (-1, 1):
        D.box((sx * 4.9, cy, 1.5), (1.6, 3.4, 3.0), dark)                               # side pedestals
        D.box((sx * 4.9, cy + 1.75, 1.5), (1.5, 0.1, 2.8), wood)
        for z in (0.7, 1.55, 2.4):
            D.box((sx * 4.9, cy + 1.82, z), (1.2, 0.08, 0.7), mat("mo_drawer", "#9a6738", 0.5))
            D.box((sx * 4.9, cy + 1.9, z), (0.45, 0.1, 0.14), gold)
    D.box((0, cy - 1.5, 1.6), (8.0, 0.4, 3.0), dark)                                    # modesty panel
    # middle drawer in the centre of the desk, facing the camera
    if not cards:
        D.box((0, cy + 1.82, top_z - 0.75), (3.4, 0.1, 0.8), mat("mo_drawer", "#9a6738", 0.5))
        D.box((0, cy + 1.9, top_z - 0.75), (1.0, 0.1, 0.16), gold)
    D.box((-1.6, cy - 0.2, top_z + 0.45), (0.5, 0.5, 0.5), mat("mo_inkpot", "#0f172a", 0.4))
    D.box((3.2, cy + 0.2, top_z + 0.25), (2.6, 1.7, 0.12), mat("mo_blotter", "#2f4f3f", 0.8))
    D.box((-3.4, cy + 0.2, top_z + 0.45), (1.0, 1.0, 0.7), gold)                       # little bell
    D.build()
    if cards:                                      # the open drawer, full of postcards, and cards spilled everywhere
        Dc = Batch("mo_drawer_open")
        dw, dz0 = 3.4, top_z - 0.75
        Dc.box((0, cy + 3.3, dz0 - 0.25), (dw, 3.2, 0.12), mat("mo_drawer", "#9a6738", 0.5))   # drawer bottom
        Dc.box((0, cy + 4.9, dz0 + 0.2), (dw, 0.12, 0.9), mat("mo_drawer", "#9a6738", 0.5))   # drawer front
        Dc.box((0, cy + 4.98, dz0 + 0.2), (1.0, 0.1, 0.16), gold)
        for sx in (-1, 1):
            Dc.box((sx * (dw / 2), cy + 3.3, dz0 + 0.05), (0.12, 3.2, 0.7), mat("mo_drawer", "#9a6738", 0.5))
        Dc.box((0, cy + 1.7, dz0 + 0.05), (dw, 0.12, 0.7), mat("mo_drawer", "#9a6738", 0.5))
        Dc.build()
        Pc = Batch("mo_cards")
        for i in range(120):                       # a heap in the drawer
            x = rng.uniform(-1.4, 1.4)
            y = cy + rng.uniform(2.0, 4.6)
            z = dz0 - 0.1 + (i % 12) * 0.045
            _card(Pc, rng, x, y, z, rng.uniform(-35, 35), paper, cols, stamps, 0.9)
        for i in range(70):                        # spilled over the desk top
            x = rng.uniform(-4.6, 4.8)
            y = cy + rng.uniform(-1.4, 1.5)
            _card(Pc, rng, x, y, top_z + 0.22 + (i % 5) * 0.03, rng.uniform(0, 180), paper, cols, stamps, 1.0)
        for i in range(60):                        # fluttering down onto the rug
            x = rng.uniform(-7.0, 7.0)
            y = rng.uniform(-4.0, 5.0)
            _card(Pc, rng, x, y, 0.16 + (i % 4) * 0.02, rng.uniform(0, 180), paper, cols, stamps, 1.1)
        Pc.build(shadows=False)
    # --- lights (no ceiling: tall walls, the top of the frame is wall and window)
    K.area_light((0.0, 0.0, 12.0), (7.0, 7.0), 1100.0, "#ffe9c8", shadow=True, square=True)
    K.area_light((0.0, -Y + 1.2, 7.0), (6.0, 6.0), 700.0, "#ffbf80", shadow=False, rot=(math.radians(90), 0, 0))
    point((0.0, -2.0, 7.0), "#fff1d6", 400.0, 0.6)


def _card(B, rng, x, y, z, yaw, paper, cols, stamps, s):
    B.box((x, y, z), (1.5 * s, 1.0 * s, 0.04), paper, yaw)
    c = math.cos(math.radians(yaw))
    sn = math.sin(math.radians(yaw))
    B.box((x - 0.18 * s * c, y - 0.18 * s * sn, z + 0.03), (0.95 * s, 0.6 * s, 0.03), rng.choice(cols), yaw)
    B.box((x + 0.55 * s * c, y + 0.55 * s * sn - 0.0, z + 0.03), (0.2 * s, 0.26 * s, 0.03), rng.choice(stamps), yaw)


# ------------------------------------------------------------------ the seaside


def palm(B, x, y, s, trunk, leaf, lean=0.0):
    for k in range(8):
        B.cone((x + lean * k * 0.22 * s, y, k * 1.6 * s), 0.55 * s, 0.5 * s, 1.7 * s, trunk, sides=6)
    top = (x + lean * 8 * 0.22 * s, y, 8 * 1.6 * s)
    for k in range(7):
        a = 2 * math.pi * k / 7
        L = S.box("palm_leaf", (top[0] + math.cos(a) * 2.2 * s, top[1] + math.sin(a) * 2.2 * s, top[2] - 0.3 * s),
                  (5.4 * s, 1.1 * s, 0.18 * s), leaf, yaw=math.degrees(a), bevel=0)
        # droop the blade: pitch about its own y axis through the stem
        L.rotation_euler = (0.0, math.radians(18) * math.cos(0), math.radians(math.degrees(a)))
        L.rotation_mode = "XYZ"
        L.rotation_euler = (math.radians(-28) * math.sin(a), math.radians(28) * math.cos(a), a)
    B.cone((top[0], top[1], top[2] - 0.9 * s), 0.7 * s, 0.7 * s, 0.9 * s, mat("coconut", "#5a3a1e", 0.8), sides=6)


def build_seaside(rng, lk):
    sand = _noise_mat("ss_sand", "#e8d19a", "#f3e3b6", scale=16.0, rough=0.95, speck="#c4aa6e", speck_scale=90.0, bump=0.2)
    plane("ss_sand", -600, -8, 600, 400, 0.0, sand)
    wet = _noise_mat("ss_wet", "#bba26e", "#c9b17c", scale=20.0, rough=0.35, bump=0.0)
    plane("ss_wet", -600, -14, 600, -8, 0.01, wet)
    sea = _noise_mat("ss_sea", "#127ab9", "#2fb3e3", scale=60.0, rough=0.07)
    plane("ss_sea", -3000, -3000, 3000, -14, -0.4, sea)
    glit = emit_mat("ss_glit", "#ffc27a", 2.4, alpha=0.5)
    plane("ss_glit", -50, -1700, 50, -15, -0.3, glit)
    sun_disc("ss_sun", -6.0, -1650.0, 150.0, 105.0, "#ffd9a0", 9.0)
    F = Batch("ss_foam")
    foam = emit_mat("ss_foam", "#ffffff", 1.0)
    for i in range(-30, 31):
        F.box((i * 9.0 + rng.uniform(-2, 2), -13.0 + 1.6 * math.sin(i * 0.9), 0.06), (rng_len(i), 1.0 + 0.3 * (i % 3), 0.1), foam)
        F.box((i * 9.0 + 4.0, -18.0 + 1.0 * math.sin(i * 1.3), 0.0), (rng_len(i + 2) * 0.8, 0.5, 0.1), foam)
    F.build(shadows=False)
    # rocks
    R = Batch("ss_rocks")
    rock, rock2 = mat("ss_rock", "#7b7a84", 0.9), mat("ss_rock2", "#908f99", 0.9)
    for (x, y, sc) in ((-30.0, -4.0, 1.6), (-24.0, -7.0, 1.1), (40.0, -6.0, 1.4), (50.0, -3.0, 1.8), (-52.0, -8.0, 2.0)):
        R.cone((x, y, 0.0), 3.4 * sc, 2.0 * sc, 2.4 * sc, rock, sides=7, rot=rng.uniform(0, 1))
        R.cone((x + 1.5 * sc, y + 0.8, 0.0), 2.2 * sc, 1.1 * sc, 3.0 * sc, rock2, sides=6, rot=rng.uniform(0, 1))
    R.build()
    # pier
    Pr = Batch("ss_pier")
    plank, post = mat("ss_plank", "#a9794a", 0.8), mat("ss_post", "#5e3d22", 0.9)
    Pr.box((24.0, -30.0, 2.2), (7.0, 50.0, 0.5), plank)
    for k in range(0, 15):
        Pr.box((24.0, -6.0 - k * 3.0, 2.0), (7.4, 0.15, 0.3), post)
        for sx in (-1, 1):
            Pr.box((24.0 + sx * 3.3, -6.0 - k * 3.0, 1.0), (0.55, 0.55, 3.6), post)
    Pr.build()
    # palms and beach props
    T = Batch("ss_palms")
    trunk, leaf = mat("ss_trunk", "#8a6238", 0.85), mat("ss_leaf", "#2f9e4b", 0.7)
    for (x, y, s, ln) in ((-30.0, -3.0, 0.9, -1.0), (-42.0, -6.0, 1.0, 1.2), (36.0, -3.0, 1.0, -1.2), (48.0, -6.0, 0.9, 1.0)):
        palm(T, x, y, s, trunk, leaf, ln)
    T.build()
    U = Batch("ss_umbrella")
    U.box((-17.0, -4.0, 3.2), (0.3, 0.3, 6.4), mat("ss_pole", "#e5e7eb", 0.5))
    for k in range(8):
        U.cone((-17.0, -4.0, 5.7), 5.2, 0.4, 1.4, mat("ss_umb%d" % (k % 2), "#ef4444" if k % 2 == 0 else "#ffffff", 0.6),
               sides=8, rot=0.0) if False else None
    U.cone((-17.0, -4.0, 5.8), 5.2, 0.5, 1.3, mat("ss_umb0", "#ef4444", 0.6), sides=8)
    U.cone((-17.0, -4.0, 5.82), 3.0, 0.5, 1.0, mat("ss_umb1", "#ffffff", 0.6), sides=8)
    U.box((-13.0, -2.0, 0.06), (4.6, 2.4, 0.1), mat("ss_towel", "#38bdf8", 0.9))
    U.box((-13.0, -2.0, 0.12), (4.6, 0.5, 0.1), mat("ss_towel2", "#ffffff", 0.9))
    U.box((19.0, -1.0, 0.5), (3.0, 1.2, 1.0), mat("ss_crate", "#a9794a", 0.8))
    U.build()
    # sea things: lighthouse, boat, gulls
    L = Batch("ss_light")
    lrock, red, white = mat("ss_lrock", "#6b6a72", 0.9), mat("ss_lh_red", "#d6342c", 0.6), mat("ss_lh_white", "#f4f1ea", 0.6)
    L.cone((-150.0, -330.0, -0.4), 40.0, 22.0, 12.0, lrock, sides=7)
    for k in range(6):
        L.cone((-150.0, -330.0, 11.5 + k * 11.0), 14.0 - k * 1.4, 13.0 - k * 1.4, 11.0, red if k % 2 else white, sides=10)
    L.cone((-150.0, -330.0, 77.5), 8.4, 8.4, 8.0, mat("ss_lh_dark", "#2a2e36", 0.5), sides=10)
    L.cone((-150.0, -330.0, 85.5), 9.8, 0.0, 8.5, red, sides=10)
    L.build(shadows=False)
    S.box("ss_lh_glow", (-150.0, -330.0, 81.5), (6.5, 6.5, 5.5), emit_mat("ss_lh_lamp", "#fff0a8", 6.0), bevel=0)
    B = Batch("ss_boat")
    B.box((90.0, -240.0, 3.0), (24.0, 9.0, 6.0), mat("ss_hull", "#7a3b20", 0.6))
    B.box((93.0, -240.0, 21.0), (1.1, 1.1, 34.0), mat("ss_mast", "#d9d9d9", 0.5))
    B.build(shadows=False)
    solid("ss_sail", [(-9.0, 0.0), (9.0, 0.0), (-9.0, 24.0)], "y", -240.6, -240.0, mat("ss_sail", "#fafafa", 0.7)).location = (
        88.0, 0.0, 7.0)
    G = Batch("ss_gulls")
    gm = mat("ss_gull", "#ffffff", 0.7)
    for (x, y, z) in ((-20.0, -70.0, 26.0), (-12.0, -90.0, 32.0), (26.0, -80.0, 30.0), (12.0, -110.0, 38.0), (-36.0, -120.0, 40.0)):
        G.box((x - 1.3, y, z), (2.6, 0.5, 0.18), gm, yaw=18)
        G.box((x + 1.3, y, z), (2.6, 0.5, 0.18), gm, yaw=-18)
    G.build(shadows=False)
    # dunes + grass tufts behind the camera side
    Dn = Batch("ss_dunes")
    dune = mat("ss_dune", "#dcc58c", 0.95)
    gr = mat("ss_tuft", "#6b9a3c", 0.9)
    for i in range(14):
        x = -120 + i * 18.0 + rng.uniform(-5, 5)
        Dn.cone((x, 60.0 + rng.uniform(-8, 20), -1.0), rng.uniform(16, 30), rng.uniform(6, 12), rng.uniform(6, 12), dune, sides=10)
    Dn.build(shadows=False)


# ------------------------------------------------------------------ the monster street (The Untouchable)


def build_street(rng, lk):
    """kaiju_street: a straight city street running away from the camera (-y), shops + flats on both sides, lit windows,
    lamps, crosswalk, parked cars, a skyline far away. Actors stand on the road (x -14..14, y -4..10)."""
    conc = _noise_mat("st_conc", "#b8b4ac", "#cdc8bd", scale=14.0, rough=0.9, speck="#8c877c", bump=0.25)
    plane("st_ground", -700, -1400, 700, 80, -0.03, conc)
    asph = _noise_mat("st_asph", "#3d3f47", "#4c4e57", scale=18.0, rough=0.95, speck="#23242a", bump=0.35, detail=5.0)
    R = Batch("st_road")
    R.box((0, -600.0, 0.04), (30.0, 760.0, 0.08), asph)
    curb = mat("st_curb", "#d9d4c8", 0.85)
    for s in (-1, 1):
        R.box((s * 15.4, -600.0, 0.16), (0.9, 760.0, 0.32), curb)
        R.box((s * 19.6, -600.0, 0.12), (7.4, 760.0, 0.24), mat("st_walk", "#cbc6ba", 0.9))
    yel = mat("st_yel", "#f2c230", 0.8)
    wht = mat("st_wht", "#f1f1ee", 0.8)
    for i in range(0, 60):                                           # dashed centre line
        R.box((0.0, 20.0 - i * 9.0, 0.09), (0.5, 4.5, 0.03), yel)
    for i in range(-6, 7):                                           # zebra crossing
        R.box((i * 2.1, -14.0, 0.09), (1.1, 6.0, 0.03), wht)
    R.build(shadows=False)
    # buildings both sides, receding
    pal = [("#b86a4e", "#9d553b"), ("#d8c7a4", "#bfae8b"), ("#8fa4b8", "#788ca1"), ("#e3b9a1", "#c89d86"),
           ("#7e8fa3", "#667789"), ("#c9d3c0", "#aeb9a5"), ("#d9a95b", "#bf9246")]
    glass = emit_mat("st_win", "#ffe7a3", 2.2)
    dark_g = mat("st_win_off", "#2b3a50", 0.35, spec=0.7)
    trimm = mat("st_trim", "#efe9dc", 0.8)
    roofm = mat("st_roofcap", "#4d4a47", 0.9)
    for side in (-1, 1):
        y = 14.0
        i = 0
        while y > -560.0:
            w = rng.choice((16.0, 18.0, 22.0, 26.0))
            d = rng.choice((18.0, 22.0, 26.0))
            h = rng.choice((16.0, 20.0, 26.0, 34.0, 44.0)) if y < -40 else rng.choice((16.0, 20.0, 24.0))
            c1, c2 = pal[(i + (3 if side > 0 else 0)) % len(pal)]
            cx = side * (23.0 + w / 2)
            B = Batch("st_bld")
            B.box((cx, y - d / 2, h / 2), (w, d, h), mat("st_b%d" % (i % 7), c1, 0.85))
            B.box((cx, y - d / 2, h + 0.5), (w + 0.8, d + 0.8, 1.0), roofm)
            B.box((cx - side * (w / 2 - 0.1), y - d / 2, 1.1), (0.5, d, 2.2), trimm)             # ground-floor band
            face = cx - side * (w / 2 + 0.05)
            floors = int((h - 5.0) // 4.0)
            cols = max(2, int((d - 3.0) // 4.0))
            for f in range(floors):
                for c in range(cols):
                    wy = y - 2.5 - c * (d - 5.0) / max(1, cols - 1) if cols > 1 else y - d / 2
                    lit = rng.random() < 0.55
                    B.box((face, wy, 6.2 + f * 4.0), (0.25, 2.0, 2.4), glass if lit else dark_g)
            # shop front: awning + big window on the ground floor
            B.box((face - side * 0.1, y - d / 2, 2.2), (0.3, d - 3.0, 3.0), emit_mat("st_shop", "#ffd98a", 1.3))
            B.box((face - side * 0.9, y - d / 2, 4.2), (1.9, d - 2.0, 0.5),
                  mat("st_awn%d" % (i % 3), ("#d6342c", "#2a6fb8", "#2f9e5a")[i % 3], 0.7))
            B.build()
            y -= d + rng.choice((0.0, 0.0, 4.0))
            i += 1
    # lamps, parked cars, hydrants
    B = Batch("st_lamps")
    glow = emit_mat("st_lamp", "#ffe2a0", 5.0)
    pole = mat("st_pole", "#2a2e36", 0.5)
    for k in range(14):
        for s in (-1, 1):
            lamp_post(B, s * 16.6, 8.0 - k * 22.0, glow, pole, h=9.0)
    B.build()
    cars = Batch("st_cars")
    for (x, y, c) in ((-12.0, -40.0, "#d6342c"), (12.5, -68.0, "#2a6fb8"), (-12.5, -96.0, "#f2c230"),
                      (12.5, -22.0, "#2f9e5a"), (-12.5, -150.0, "#e8e8e8")):
        cars.box((x, y, 1.0), (4.6, 9.0, 1.7), mat("st_car", c, 0.5, spec=0.6))
        cars.box((x, y - 0.4, 2.4), (4.0, 4.8, 1.3), mat("st_carg", "#1d2430", 0.3, spec=0.8))
        for wx in (-2.3, 2.3):
            for wy in (-2.8, 2.8):
                cars.box((x + wx, y + wy, 0.7), (0.5, 1.5, 1.5), mat("st_tyre", "#15161a", 0.9))
    cars.build()
    # far skyline (blue haze towers) so the end of the street is not empty
    F = Batch("st_sky")
    for i in range(34):
        x = (i - 17) * 26.0 + rng.uniform(-6, 6)
        h = rng.choice((60.0, 90.0, 120.0, 160.0, 210.0))
        F.box((x, -700.0 - rng.uniform(0, 60), h / 2), (rng.choice((20.0, 28.0, 36.0)), 26.0, h), mat("st_far", "#5f6f93", 0.9))
    F.build(shadows=False)

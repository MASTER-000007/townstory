"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import sys
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


# ------------------------------------------------------------------ season 2 props (treasure, powers, space, ice, fire)

def treasure_chest(k):
    """Open wooden chest, iron bands, a heap of glowing gold coins and a gem inside. 3.2 x 2.0 x 2.2."""
    wood, band, gold = "#7a4a22", "#3f3f46", "#fbbf24"
    k.box((3.2, 2.0, 1.2), (0, 0, 0.6), wood, rough=0.7, bevel=0.1)
    for x in (-1.25, 1.25):
        k.box((0.28, 2.06, 1.24), (x, 0, 0.62), band, rough=0.4, bevel=0.04)
    k.box((2.9, 1.7, 0.14), (0, 0, 1.2), "#5b3414", rough=0.8, bevel=0.0)                    # inside rim
    k.sphere(1.05, (0, 0, 1.25), gold, scale=(1.35, 0.85, 0.42), rough=0.25, emit=1.6)          # gold heap
    for (x, y) in ((-0.8, 0.2), (0.5, -0.2), (0.1, 0.45), (-0.2, -0.4)):
        k.cyl(0.26, 0.07, (x, y, 1.6), "#fde68a", rot=(15, 20, 0), rough=0.2, emit=1.4, bevel=0.0)
    k.sphere(0.2, (0.9, 0.4, 1.55), "#22d3ee", rough=0.15, emit=2.5)                            # gem
    k.box((3.2, 0.2, 1.4), (0, -1.0, 1.55), wood, rot=(-62, 0, 0), rough=0.7, bevel=0.08)        # lid, thrown back
    for x in (-1.25, 1.25):
        k.box((0.28, 0.24, 1.44), (x, -1.02, 1.56), band, rot=(-62, 0, 0), rough=0.4, bevel=0.03)
    k.box((0.5, 0.18, 0.5), (0, 1.0, 1.0), gold, rough=0.25, emit=0.8, bevel=0.04)             # lock plate


def crystal(k):
    """A cluster of glowing purple / cyan crystals. 2.4 x 2.4 x 5.0."""
    spec = ((0.0, 0.0, 4.4, 0.62, "#a855f7"), (-0.8, 0.3, 3.0, 0.45, "#22d3ee"), (0.85, -0.3, 2.6, 0.42, "#c084fc"),
            (0.2, 0.8, 2.0, 0.36, "#67e8f9"), (-0.4, -0.7, 1.7, 0.34, "#a78bfa"))
    for (x, y, h, r, c) in spec:
        k.cyl(r, h * 0.8, (x, y, h * 0.4), c, r2=r * 0.85, sides=6, rough=0.15, emit=2.2, bevel=0.02)
        k.cyl(r * 0.85, h * 0.25, (x, y, h * 0.8 + h * 0.125), c, r2=0.02, sides=6, rough=0.1, emit=3.0, bevel=0.0)
    k.cyl(1.2, 0.4, (0, 0, 0.2), "#3f3f46", r2=1.0, sides=7, rough=0.9)


def portal(k):
    """A standing magic portal: glowing ring on two stone feet, swirling disc inside. 7.4 x 1.2 x 8.0."""
    k.box((1.6, 1.2, 0.5), (-2.4, 0, 0.25), "#52525b", rough=0.9, bevel=0.1)
    k.box((1.6, 1.2, 0.5), (2.4, 0, 0.25), "#52525b", rough=0.9, bevel=0.1)
    k.torus(3.4, 0.32, (0, 0, 4.1), "#c084fc", rot=(90, 0, 0), rough=0.3, emit=4.0)
    k.cyl(3.15, 0.08, (0, 0, 4.1), "#7c3aed", rot=(90, 0, 0), sides=40, rough=0.4, emit=2.2, bevel=0.0)
    k.cyl(2.2, 0.1, (0, 0.03, 4.1), "#a78bfa", rot=(90, 0, 0), sides=40, rough=0.4, emit=2.8, bevel=0.0)
    k.cyl(1.1, 0.12, (0, 0.06, 4.1), "#f5d0fe", rot=(90, 0, 0), sides=32, rough=0.4, emit=3.4, bevel=0.0)
    for a in range(0, 360, 60):                                                              # swirl arms
        ang = math.radians(a)
        for j, rr in enumerate((0.8, 1.45, 2.1, 2.75)):
            tw = ang + j * 0.45
            k.box((0.75, 0.05, 0.16), (rr * math.cos(tw), 0.22, 4.1 + rr * math.sin(tw)), "#ffffff",
                  rot=(0, -math.degrees(tw) - 60, 0), rough=0.4, emit=3.8, bevel=0.0)


def crown(k):
    """Gold crown with red and blue gems (held or on a table). 1.2 x 1.2 x 0.8."""
    k.cyl(0.55, 0.32, (0, 0, 0.16), "#fbbf24", r2=0.5, sides=16, rough=0.25, emit=0.5, bevel=0.01)
    for a in range(5):
        ang = a * 2 * math.pi / 5
        k.cyl(0.13, 0.5, (0.5 * math.cos(ang), 0.5 * math.sin(ang), 0.55), "#fbbf24", r2=0.01, sides=6,
              rough=0.25, emit=0.5, bevel=0.0)
        k.sphere(0.07, (0.54 * math.cos(ang), 0.54 * math.sin(ang), 0.22), "#ef4444" if a % 2 else "#3b82f6",
                 rough=0.1, emit=1.2)


def trophy(k):
    """Golden trophy cup. 0.9 x 0.9 x 1.6."""
    g = "#fbbf24"
    k.box((0.7, 0.7, 0.18), (0, 0, 0.09), "#3f3f46", rough=0.6, bevel=0.03)
    k.cyl(0.1, 0.5, (0, 0, 0.43), g, rough=0.2, emit=0.5)
    k.cyl(0.46, 0.7, (0, 0, 1.08), g, r2=0.3, rough=0.2, emit=0.6, sides=20)
    for s in (-1, 1):
        k.torus(0.2, 0.05, (s * 0.46, 0, 1.15), g, rot=(90, 0, 0), rough=0.2, emit=0.5)


def sword(k):
    """Glowing blue-white sword, blade along +y like the knife. 0.5 x 3.4 x 0.2."""
    k.box((0.14, 0.7, 0.14), (0, -1.45, 0.1), "#5b3414", rough=0.7, bevel=0.04)
    k.box((0.7, 0.14, 0.16), (0, -1.05, 0.1), "#fbbf24", rough=0.3, emit=0.6, bevel=0.03)
    k.box((0.26, 2.3, 0.05), (0, 0.2, 0.1), "#e0f2fe", rough=0.15, emit=2.6, bevel=0.01)
    k.box((0.2, 0.3, 0.05), (0, 1.5, 0.1), "#e0f2fe", rot=(0, 0, 0), rough=0.15, emit=2.6, bevel=0.01)


def wand(k):
    """Black wand with a glowing gold star on the tip, along +y. 0.5 x 1.9 x 0.5."""
    k.cyl(0.05, 1.5, (0, -0.1, 0.1), "#111827", rot=(90, 0, 0), sides=8, bevel=0.0)
    k.box((0.34, 0.1, 0.34), (0, 0.72, 0.1), "#fde047", rot=(0, 0, 45), rough=0.2, emit=3.5, bevel=0.01)
    k.box((0.34, 0.1, 0.34), (0, 0.72, 0.1), "#fde047", rot=(0, 0, 0), rough=0.2, emit=3.5, bevel=0.01)


def magic_book(k):
    """Big spell book with a glowing rune on the cover, cover facing +y. 1.2 x 0.35 x 1.6."""
    k.box((1.2, 0.35, 1.6), (0, 0, 0.8), "#4c1d95", rough=0.6, bevel=0.05)
    k.box((1.05, 0.1, 1.45), (0.04, -0.14, 0.8), "#f5f5f4", rough=0.9, bevel=0.0)               # pages edge
    k.cyl(0.3, 0.05, (0, 0.19, 0.85), "#a78bfa", rot=(90, 0, 0), sides=6, rough=0.2, emit=3.2, bevel=0.0)
    k.box((0.7, 0.04, 0.08), (0, 0.2, 0.3), "#fbbf24", rough=0.3, emit=1.2, bevel=0.0)


def rocket(k):
    """Cartoon rocket, nose up, flame under the base (hidden underground until it lifts off). 3.0 x 3.0 x 11."""
    k.cyl(1.35, 6.5, (0, 0, 4.4), "#f8fafc", r2=1.2, sides=20, rough=0.35)
    k.cyl(1.2, 3.0, (0, 0, 8.7), "#ef4444", r2=0.04, sides=20, rough=0.35)
    k.cyl(1.36, 0.35, (0, 0, 2.2), "#ef4444", sides=20, rough=0.35, bevel=0.0)
    k.cyl(0.55, 0.12, (0, 1.2, 6.0), "#38bdf8", rot=(90, 0, 0), sides=20, rough=0.1, emit=1.2, bevel=0.0)  # window
    k.cyl(0.66, 0.1, (0, 1.14, 6.0), "#475569", rot=(90, 0, 0), sides=20, rough=0.4, bevel=0.0)
    for a in (0, 120, 240):
        ang = math.radians(a + 90)
        k.box((0.18, 1.4, 2.2), (1.7 * math.cos(ang), 1.7 * math.sin(ang), 1.5), "#ef4444",
              rot=(0, 0, a + 0), rough=0.4, bevel=0.05)
    k.cyl(0.8, 0.5, (0, 0, 1.0), "#475569", r2=1.0, sides=16, rough=0.5)
    k.cyl(0.8, 2.2, (0, 0, -0.7), "#fb923c", r2=0.05, rot=(180, 0, 0), sides=14, rough=0.5, emit=3.5, bevel=0.0)
    k.cyl(0.5, 1.5, (0, 0, -0.45), "#fde047", r2=0.05, rot=(180, 0, 0), sides=14, rough=0.5, emit=4.0, bevel=0.0)


def ufo(k):
    """Flying saucer with a glass dome and a ring of lights. 6 x 6 x 2.8 (base at z = 0; lift it with a path)."""
    k.sphere(3.0, (0, 0, 0.9), "#9ca3af", scale=(1.0, 1.0, 0.28), rough=0.25)
    k.cyl(1.7, 0.7, (0, 0, 1.45), "#6b7280", r2=1.2, sides=24, rough=0.3)
    k.sphere(1.3, (0, 0, 1.9), "#67e8f9", scale=(1, 1, 0.8), rough=0.05, emit=1.2)             # dome
    for a in range(10):
        ang = a * 2 * math.pi / 10
        k.sphere(0.2, (2.55 * math.cos(ang), 2.55 * math.sin(ang), 0.9), "#fde047" if a % 2 else "#f472b6",
                 rough=0.2, emit=3.5)
    k.cyl(0.9, 0.3, (0, 0, 0.35), "#4b5563", r2=0.6, sides=16, rough=0.4)


def ice_shards(k):
    """Icicle spikes standing BEHIND and BESIDE a person (their front, +y, stays open so the camera sees them frozen),
    plus a few low spikes at the feet and a frosted floor. Put it at the person's spot. 4.6 x 3.6 x 6."""
    for i in range(11):
        ang = math.radians(200 + i * 14.5)                      # back half only: 200..345 deg
        r = 1.9 + 0.25 * (i % 2)
        h = 3.4 + 1.1 * ((i * 7) % 3)
        k.cyl(0.62, h, (r * math.cos(ang), r * math.sin(ang) * 0.8 - 0.4, h / 2), "#bae6fd", r2=0.04, sides=5,
              rough=0.08, emit=0.7, bevel=0.0)
    for (x, y) in ((-1.4, 1.5), (-0.4, 1.7), (0.7, 1.6), (1.6, 1.4)):   # low spikes at the feet, in front
        k.cyl(0.3, 1.0, (x, y, 0.5), "#e0f2fe", r2=0.03, sides=5, rough=0.08, emit=0.9, bevel=0.0)
    k.cyl(2.4, 0.12, (0, 0, 0.06), "#e0f2fe", rough=0.1, emit=0.4, bevel=0.0)                   # frosted floor


def campfire(k):
    """Logs in a stone ring with three flame cones. 2.6 x 2.6 x 3.0."""
    for a in range(8):
        ang = a * math.pi / 4
        k.sphere(0.28, (1.15 * math.cos(ang), 1.15 * math.sin(ang), 0.22), "#6b7280", scale=(1, 1, 0.7), rough=0.9)
    for a in (0, 60, 120):
        k.cyl(0.16, 1.9, (0, 0, 0.35), "#5b3414", rot=(90, 0, a), sides=8, rough=0.9)
    k.cyl(0.62, 2.0, (0, 0, 1.2), "#f97316", r2=0.03, sides=10, rough=0.5, emit=3.5, bevel=0.0)
    k.cyl(0.4, 1.4, (0.35, 0.1, 0.95), "#fb923c", r2=0.03, sides=8, rough=0.5, emit=3.8, bevel=0.0)
    k.cyl(0.35, 1.2, (-0.3, -0.1, 0.85), "#facc15", r2=0.03, sides=8, rough=0.5, emit=4.0, bevel=0.0)


def gift_box(k):
    """Wrapped present with a ribbon and bow (also a nice 'mystery box'). 1.1 x 1.1 x 1.1."""
    k.box((1.1, 1.1, 0.95), (0, 0, 0.475), "#ef4444", rough=0.5, bevel=0.06)
    k.box((1.14, 0.2, 0.99), (0, 0, 0.475), "#fde047", rough=0.4, bevel=0.01)
    k.box((0.2, 1.14, 0.99), (0, 0, 0.475), "#fde047", rough=0.4, bevel=0.01)
    k.sphere(0.2, (-0.2, 0, 1.0), "#fde047", scale=(1, 0.6, 0.8), rough=0.4)
    k.sphere(0.2, (0.2, 0, 1.0), "#fde047", scale=(1, 0.6, 0.8), rough=0.4)


def bolt(k):
    """A lightning bolt from the sky to the ground, white-yellow, glowing hard. 2.2 x 0.5 x 14 (flash it for 3-5 frames)."""
    pts = [(0.4, 14.0), (-0.5, 11.0), (0.5, 8.5), (-0.4, 6.0), (0.4, 3.5), (0.0, 0.0)]
    for (a, b) in zip(pts, pts[1:]):
        (x0, z0), (x1, z1) = a, b
        ang = math.degrees(math.atan2(x1 - x0, z1 - z0))
        L = math.hypot(x1 - x0, z1 - z0)
        k.box((0.38, 0.3, L + 0.25), ((x0 + x1) / 2, 0, (z0 + z1) / 2), "#fef9c3", rot=(0, ang, 0), rough=0.2,
              emit=7.0, bevel=0.0)
    k.cyl(0.9, 0.12, (0, 0, 0.06), "#fde047", sides=16, rough=0.3, emit=4.0, bevel=0.0)


def meteor(k):
    """A burning space rock with glowing cracks; the fire trail points UP (it falls). 4.4 x 4.4 x 8."""
    k.sphere(2.0, (0, 0, 2.2), "#3f3f46", scale=(1.0, 1.0, 0.9), rough=0.9)
    for (x, y, z) in ((0.9, 1.5, 2.9), (-1.2, 1.2, 1.8), (0.2, 1.9, 1.2), (-0.6, 1.7, 3.1)):
        k.box((0.9, 0.2, 0.18), (x, y, z), "#fb923c", rot=(0, 20, x * 40), rough=0.5, emit=4.0, bevel=0.0)
    for i, (h, lean) in enumerate(((5.2, 0), (4.2, 12), (4.6, -12), (3.6, 20), (3.9, -20), (3.2, 8))):  # flame tongues
        ang = i * 1.1
        k.cyl(0.62, h, (0.9 * math.cos(ang) * (i > 0), 0.9 * math.sin(ang) * (i > 0), 3.6 + h / 2 - 0.4),
              "#f97316" if i % 2 else "#fb923c", r2=0.03, rot=(lean, -lean, 0), sides=7, rough=0.5, emit=3.6,
              bevel=0.0)
    k.cyl(0.45, 3.4, (0, 0.3, 5.0), "#fde047", r2=0.03, sides=7, rough=0.5, emit=4.2, bevel=0.0)

BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "treasure_chest crystal portal crown trophy sword wand magic_book rocket ufo ice_shards campfire "
    "gift_box bolt meteor").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root

# --- town pack hook
try:
    import proplib_town
    proplib_town.register(sys.modules[__name__])
except ImportError:
    pass

# BLINDFOLD PACK (2026-12-19)


# =====================================================================================================================
# BLINDFOLD PACK (2026-12-19): the Behemoth (a real monster) + ice props. Appended to proplib.py by install_blindfold_pack.py
# =====================================================================================================================
def _bf_rot(p0, p1):
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1e-6
    return L, (0.0, math.degrees(math.acos(max(-1.0, min(1.0, dz / L)))), math.degrees(math.atan2(dy, dx)))


def _bf_limb(k, p0, p1, r0, r1, color, sides=10, rough=0.75, emit=0.0):
    L, rot = _bf_rot(p0, p1)
    mid = tuple((a + b) / 2 for a, b in zip(p0, p1))
    return k.cyl(r0, L, mid, color, rot=rot, r2=r1, sides=sides, rough=rough, emit=emit, bevel=0.0)


def _bf_spike(k, base, tip, r, color, sides=5, emit=0.0, rough=0.6):
    return _bf_limb(k, base, tip, r, 0.0, color, sides=sides, rough=rough, emit=emit)


def _bf_ice(color="#a5ebff", emit=0.7, alpha=0.5):
    return S.emit_mat("bf_ice_" + color.strip("#") + str(int(alpha * 100)), color, emit, alpha)


def _bf_swap(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def _behemoth(k, jaw=10, armR="down", armL="down", head_up=0.0, lift=False, frozen=False, tail=0.0):
    if frozen:
        SKIN, SKIN2, BELLY, ARMOR, GLOW, TOOTH, HORN, EYE = ("#b9e6f7", "#9fd6ee", "#d6f2fb", "#8fcde6", "#e8fbff",
                                                            "#ffffff", "#ffffff", "#e8fbff")
        em = 0.35
    else:
        SKIN, SKIN2, BELLY, ARMOR, GLOW, TOOTH, HORN, EYE = ("#37453f", "#27322f", "#76795f", "#171d21", "#ff5a1a",
                                                            "#f1e8cf", "#cbbd96", "#ffe14d")
        em = 3.2
    # legs ------------------------------------------------------------------------------------------------------
    for s in (-1, 1):
        up = lift and s == 1
        hip = (s * 3.0, -0.5, 10.2)
        knee = (s * 3.8, 3.6 if up else 1.6, 8.8 if up else 5.6)
        ank = (s * 3.5, 5.2 if up else 0.6, 5.6 if up else 1.2)
        _bf_limb(k, hip, knee, 2.7, 2.0, SKIN)
        k.sphere(2.0, knee, SKIN)
        _bf_limb(k, knee, ank, 1.9, 1.25, SKIN2)
        fz = ank[2] - 0.5
        k.box((3.4, 4.6, 1.3), (ank[0], ank[1] + 1.2, fz), SKIN2, rot=(-14 if up else 0, 0, 0), bevel=0.3)
        for j in (-1, 0, 1):
            tx = ank[0] + j * 1.1
            _bf_spike(k, (tx, ank[1] + 3.0, fz + 0.1), (tx + j * 0.15, ank[1] + 5.4, fz - (0.2 if up else -0.1)), 0.62, TOOTH)
        _bf_spike(k, (ank[0] + s * 0.4, ank[1] - 1.0, fz + 0.2), (ank[0] + s * 0.4, ank[1] - 2.6, fz + 0.1), 0.5, TOOTH)
    # body ------------------------------------------------------------------------------------------------------
    k.sphere(4.1, (0, -0.5, 10.3), SKIN, scale=(1.1, 1.0, 0.85))
    k.sphere(4.7, (0, 0.5, 12.9), SKIN, scale=(1.0, 0.95, 1.2))
    k.sphere(4.0, (0, 2.7, 12.5), BELLY, scale=(0.78, 0.5, 1.28))
    for z in (9.6, 10.9, 12.2, 13.5, 14.8):                              # belly plates
        k.box((4.0, 0.5, 0.18), (0, 3.55 - abs(z - 12.2) * 0.05, z), SKIN2, bevel=0.0)
    k.sphere(5.1, (0, 1.0, 16.4), SKIN, scale=(1.14, 0.95, 0.95))        # chest
    for s in (-1, 1):                                                    # shoulder armour + spikes
        k.sphere(2.5, (s * 5.2, 1.0, 17.6), ARMOR, scale=(1.0, 1.0, 0.85))
        _bf_spike(k, (s * 5.2, 1.0, 18.6), (s * 6.1, 0.4, 22.0), 0.95, HORN, sides=5)
        _bf_spike(k, (s * 6.4, 1.6, 17.8), (s * 9.0, 1.2, 18.6), 0.7, HORN, sides=5)
    # glowing core + lava cracks on the chest
    k.sphere(1.25, (0, 5.15, 16.4), GLOW, scale=(1.0, 0.45, 1.3), emit=em)
    import random as _r
    rr = _r.Random(7)
    for i in range(11):
        a = i * 2 * math.pi / 11 + rr.uniform(-0.2, 0.2)
        rad = rr.uniform(1.8, 3.9)
        cx, cz = rad * math.cos(a), 16.4 + rad * math.sin(a) * 0.9
        ys = 1.0 + 4.85 * math.sqrt(max(0.05, 1 - (cx / 5.8) ** 2 - ((cz - 16.4) / 4.85) ** 2))
        k.box((0.2, 0.3, rr.uniform(1.4, 2.6)), (cx, ys, cz), GLOW, rot=(0, math.degrees(a) + 90 - 90, 0), emit=em, bevel=0.0)
    # dorsal plates (two dark rows + glowing centre row) ------------------------------------------------------------
    spine = [(-1.2, 20.0, 4.2, 1.4), (-3.6, 18.6, 6.2, 1.9), (-5.2, 16.0, 7.6, 2.3), (-5.6, 13.0, 7.0, 2.2),
             (-4.6, 10.8, 5.0, 1.7), (-4.4, 9.0, 3.4, 1.3)]
    for (y, z, h, r) in spine:
        _bf_spike(k, (0, y, z), (0, y - h * 0.55, z + h), r, GLOW if not frozen else "#e8fbff", sides=4, emit=em * 0.7)
        for s in (-1, 1):
            _bf_spike(k, (s * (r + 0.7), y + 0.2, z - 0.4), (s * (r + 0.9), y - h * 0.4, z - 0.4 + h * 0.7), r * 0.7, ARMOR, sides=4)
    # tail ------------------------------------------------------------------------------------------------------
    pts = [(0, -3.2, 10.0), (0.3 + tail * 0.1, -8.0, 8.6), (2.0 + tail * 0.4, -13.4, 6.4), (4.4 + tail * 0.8, -18.4, 4.4),
           (7.4 + tail * 1.2, -22.4, 2.8), (10.6 + tail * 1.5, -25.4, 1.8)]
    rad = [3.1, 2.5, 1.8, 1.15, 0.6, 0.12]
    for i in range(len(pts) - 1):
        _bf_limb(k, pts[i], pts[i + 1], rad[i], rad[i + 1], SKIN, sides=9)
        k.sphere(rad[i], pts[i], SKIN)
        if i < 4:
            p = pts[i]
            _bf_spike(k, (p[0], p[1] - 0.6, p[2] + rad[i] * 0.8), (p[0], p[1] - 2.0, p[2] + rad[i] * 0.8 + 2.1 - i * 0.3), 0.9 - i * 0.12, GLOW if not frozen else "#e8fbff", sides=4, emit=em * 0.6)
    # arms ------------------------------------------------------------------------------------------------------
    ARM = dict(down=((6.6, 3.2, 13.8), (6.2, 6.6, 12.3)), out=((8.7, 2.4, 17.2), (11.8, 4.0, 18.6)),
               raise_=((7.2, 2.6, 20.4), (6.8, 4.8, 24.4)), slam=((6.4, 4.6, 13.0), (5.2, 10.0, 4.6)),
               guard=((6.8, 4.4, 17.0), (3.8, 7.0, 18.4)))
    for s, kind in ((1, armR), (-1, armL)):
        elbow, hand = ARM[kind.replace("raise", "raise_")]
        sh = (s * 5.0, 1.2, 17.2)
        e = (s * elbow[0], elbow[1], elbow[2])
        h = (s * hand[0], hand[1], hand[2])
        _bf_limb(k, sh, e, 2.1, 1.65, SKIN)
        k.sphere(1.65, e, SKIN)
        _bf_limb(k, e, h, 1.65, 1.4, SKIN2)
        k.sphere(1.85, h, SKIN2)
        _bf_spike(k, e, (e[0] + s * 1.4, e[1] - 1.1, e[2] + 1.9), 0.65, HORN, sides=4)
        dx, dy, dz = h[0] - e[0], h[1] - e[1], h[2] - e[2]
        L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1
        for j in (-1, 0, 1):
            b = (h[0] + j * 0.8, h[1], h[2])
            _bf_spike(k, b, (b[0] + dx / L * 2.6, b[1] + dy / L * 2.6, b[2] + dz / L * 2.6 - 0.3), 0.5, TOOTH)
    # neck + head -----------------------------------------------------------------------------------------------------
    _bf_limb(k, (0, 2.0, 18.6), (0, 4.0, 21.0 + head_up * 0.5), 2.9, 2.3, SKIN)
    H = (0.0, 5.7, 21.9 + head_up)
    k.sphere(3.1, H, SKIN, scale=(1.05, 1.15, 0.95))
    k.box((3.5, 4.9, 2.2), (0, H[1] + 3.5, H[2] - 0.2), SKIN, bevel=0.5)            # snout
    for s in (-1, 1):
        k.box((0.5, 0.5, 0.35), (s * 0.8, H[1] + 6.0, H[2] + 0.45), ARMOR, bevel=0.0)  # nostrils
        k.sphere(0.46, (s * 1.4, H[1] + 2.4, H[2] + 0.85), EYE, scale=(1.0, 0.6, 0.8), emit=em + 3.0)
        k.box((1.7, 1.0, 0.45), (s * 1.3, H[1] + 1.9, H[2] + 1.35), ARMOR, rot=(0, -s * 24, 0), bevel=0.0)   # angry brow
        _bf_spike(k, (s * 1.2, H[1] - 0.3, H[2] + 2.3), (s * 2.2, H[1] - 2.4, H[2] + 6.4), 0.9, HORN, sides=5)  # horns
        _bf_spike(k, (s * 2.4, H[1] + 0.2, H[2] + 0.1), (s * 3.9, H[1] - 0.8, H[2] + 1.3), 0.5, HORN, sides=4)
        _bf_spike(k, (s * 2.5, H[1] + 0.9, H[2] - 0.7), (s * 3.5, H[1] + 0.8, H[2] - 1.8), 0.45, HORN, sides=4)
    ja = math.radians(jaw)
    hinge = (0.0, H[1] + 1.4, H[2] - 1.2)
    jl = 4.9
    jc = (0.0, hinge[1] + math.cos(ja) * jl / 2, hinge[2] - math.sin(ja) * jl / 2 - 0.15)
    k.box((3.0, jl, 1.05), jc, SKIN2, rot=(-jaw, 0, 0), bevel=0.25)
    if jaw > 8:                                                       # glowing throat / mouth
        k.box((2.0, 3.0, 0.4), (0, hinge[1] + 1.8, H[2] - 0.95 - math.sin(ja) * 0.9), GLOW if not frozen else "#e8fbff",
              rot=(-jaw * 0.5, 0, 0), emit=em * 0.8, bevel=0.0)
    for i, d in enumerate((1.0, 1.9, 2.8, 3.7, 4.5)):                       # teeth: upper (down) + lower (up)
        for s in (-1, 1):
            ub = (s * 1.45, H[1] + 1.2 + d, H[2] - 1.28)
            _bf_spike(k, ub, (ub[0], ub[1], ub[2] - 1.0 - 0.15 * (i % 2)), 0.2, TOOTH, sides=4)
            lb = (s * 1.2, hinge[1] + math.cos(ja) * d, hinge[2] - math.sin(ja) * d - 0.2)
            up = (0.0, math.sin(ja), math.cos(ja))
            _bf_spike(k, lb, (lb[0], lb[1] + up[1] * 0.95, lb[2] + up[2] * 0.95), 0.2, TOOTH, sides=4)
    for x in (-0.55, 0.0, 0.55):                                      # front fangs
        _bf_spike(k, (x, H[1] + 5.9, H[2] - 1.2), (x, H[1] + 5.95, H[2] - 2.4), 0.2, TOOTH, sides=4)


def behemoth(k):
    _behemoth(k, jaw=12)


def behemoth_roar(k):
    _behemoth(k, jaw=42, armR="out", armL="out", head_up=1.4)


def behemoth_raise(k):
    _behemoth(k, jaw=26, armR="raise", armL="guard", head_up=0.6)


def behemoth_slam(k):
    _behemoth(k, jaw=30, armR="slam", armL="guard", head_up=-1.2)


def behemoth_stomp(k):
    _behemoth(k, jaw=20, armR="guard", armL="down", lift=True, tail=1.0)


def behemoth_ice(k):
    _behemoth(k, jaw=36, armR="raise", armL="guard", head_up=0.6, frozen=True)
    for i in range(10):                                                # ice crystals climbing the body
        a = i * 2 * math.pi / 10
        b = (7.0 * math.cos(a), 6.0 * math.sin(a), 0.0)
        for ob in (_bf_spike(k, b, (b[0] * 1.15, b[1] * 1.15, 6.5 + (i % 3) * 3.0), 1.1, "#c9f3ff", sides=5, emit=0.6),):
            _bf_swap(ob, _bf_ice())


def ice_block(k):
    """A person-sized slab of ice (translucent) with spikes: a frozen townsperson."""
    m = _bf_ice("#9fe6ff", 0.55, 0.5)
    _bf_swap(k.box((4.6, 3.8, 6.8), (0, 0, 3.4), "#9fe6ff", bevel=0.4), m)
    for (x, y, h) in ((-2.4, 1.2, 8.8), (2.2, -1.0, 8.0), (0.0, 2.0, 7.6), (-1.6, -1.8, 8.4), (1.2, 1.6, 9.0)):
        _bf_swap(_bf_spike(k, (x, y, 5.6), (x * 1.1, y * 1.1, h), 0.9, "#c9f3ff", sides=5), m)
    for (x, y) in ((-3.0, 2.2), (3.0, 2.0), (3.4, -1.6), (-3.2, -2.0)):
        _bf_swap(_bf_spike(k, (x, y, 0.0), (x * 1.25, y * 1.25, 3.6), 0.9, "#bff0ff", sides=5), m)


def ice_cluster(k):
    """A ring of big ice spikes rising from the ground (ice bursting out around Ren / around the monster's feet)."""
    m = _bf_ice("#aeeeff", 0.7, 0.55)
    rr = random.Random(5)
    for i in range(16):
        a = i * 2 * math.pi / 16 + rr.uniform(-0.15, 0.15)
        r = rr.uniform(3.5, 6.5)
        h = rr.uniform(4.0, 9.5)
        b = (r * math.cos(a), r * math.sin(a), 0.0)
        _bf_swap(_bf_spike(k, b, (b[0] * 0.8, b[1] * 0.8, h), rr.uniform(0.7, 1.3), "#bff0ff", sides=5), m)
    _bf_swap(k.cyl(5.5, 0.15, (0, 0, 0.08), "#cdf6ff", sides=24, bevel=0.0), _bf_ice("#d9f8ff", 0.5, 0.45))


def blind_flash(k):
    """A bright starburst (animate its scale with a path: 0.001 -> 1 -> 1.5 -> 0.001)."""
    for a in range(0, 180, 30):
        k.box((9.0, 0.25, 0.6), (0, 0, 3.4), "#ffffff", rot=(0, a, 0), emit=6.0, bevel=0.0)
        k.box((0.6, 0.25, 9.0), (0, 0, 3.4), "#bff4ff", rot=(0, a + 15, 0), emit=6.0, bevel=0.0)
    k.sphere(1.6, (0, 0, 3.4), "#ffffff", emit=8.0)


def blind_ring(k):
    """A flat shock ring on the ground (scale it up with a path)."""
    k.torus(3.0, 0.22, (0, 0, 0.25), "#bff4ff", seg=36, ring=6, emit=5.0)


def blind_dome(k):
    """Ren's domain: a big translucent ice-blue dome of light (scale it up with a path)."""
    m = _bf_ice("#8fe1ff", 1.2, 0.28)
    ob = k.sphere(1.0, (0, 0, 0), "#8fe1ff")
    _bf_swap(ob, m)
    ob.scale = (1.0, 1.0, 1.0)


def blind_crack(k):
    """Cracks in the road (flat)."""
    rr = random.Random(11)
    for i in range(7):
        a = i * math.pi / 3.5 + rr.uniform(-0.2, 0.2)
        L = rr.uniform(5.0, 9.0)
        k.box((0.45, L, 0.06), (math.sin(a) * L / 2 * -1, math.cos(a) * L / 2, 0.05), "#14161c", rot=(0, 0, math.degrees(a)), bevel=0.0)


BUILDERS.update({n: globals()[n] for n in (
    "behemoth", "behemoth_roar", "behemoth_raise", "behemoth_slam", "behemoth_stomp", "behemoth_ice", "ice_block",
    "ice_cluster", "blind_flash", "blind_ring", "blind_dome", "blind_crack")})


def cane(k):
    """Mo's white cane (held upright in the fist): white shaft, red bands, curved handle, rubber tip."""
    k.box((0.2, 0.2, 4.4), (0, 0, 2.2), "#f4f4f6", bevel=0.03)
    for z in (0.9, 1.7, 2.5):
        k.box((0.23, 0.23, 0.32), (0, 0, z), "#dc2626", bevel=0.0)
    k.box((0.5, 0.2, 0.22), (0.15, 0, 4.5), "#f4f4f6", bevel=0.03)
    k.box((0.24, 0.24, 0.35), (0, 0, 0.17), "#1c1c22", bevel=0.0)


def blindfold_cloth(k):
    """A long white cloth band with a cyan stripe (hand item: Mo ties it back on Ren)."""
    k.box((0.5, 1.5, 0.18), (0, 0, 0.1), "#f1f6ff", bevel=0.04)
    k.box((0.52, 1.52, 0.05), (0, 0, 0.2), "#38d6ff", emit=1.5, bevel=0.0)


def ice_shards_bf(k):
    ice_cluster(k)


BUILDERS.update({"cane": cane, "blindfold_cloth": blindfold_cloth})
if "ice_shards" not in BUILDERS:
    BUILDERS["ice_shards"] = ice_shards_bf

# ANIME POWERS PACK (2026-12-20)


# =====================================================================================================================
# ANIME POWERS PACK (2026-12-20): power machine, barrier, orbs, rubber arm, space rift, car, burger, prison bits, fx.
# Appended to proplib.py by install_anime_pack.py (uses Kit k, S, math, random, BUILDERS of proplib).
# =====================================================================================================================
def _an_limb(k, p0, p1, r0, r1, color, sides=10, rough=0.7, emit=0.0):
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1e-6
    rot = (0.0, math.degrees(math.acos(max(-1.0, min(1.0, dz / L)))), math.degrees(math.atan2(dy, dx)))
    mid = tuple((a + b) / 2 for a, b in zip(p0, p1))
    return k.cyl(r0, L, mid, color, rot=rot, r2=r1, sides=sides, rough=rough, emit=emit, bevel=0.0)


def _an_swap(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def _an_glass(color="#8fe1ff", emit=1.2, alpha=0.3):
    return S.emit_mat("an_gl_%s_%d" % (color.strip("#"), int(alpha * 100)), color, emit, alpha)


def _an_machine(k, glow, glow2, dark=False, red=False):
    metal, metal2, trim = ("#2f3346", "#1d2030", "#4a5068") if red else ("#3b4560", "#252b3f", "#5d6a8c")
    em = 0.0 if dark else 3.2
    if dark:
        glow = glow2 = "#1c2130"
    k.cyl(7.2, 0.8, (0, 0, 0.4), metal2, sides=40)
    k.cyl(6.0, 0.7, (0, 0, 1.15), metal, sides=40)
    k.torus(6.05, 0.13, (0, 0, 1.52), glow, seg=56, ring=6, emit=em)
    k.cyl(2.5, 4.2, (0, 0, 3.6), metal, r2=2.1, sides=22)
    k.cyl(2.0, 0.45, (0, 0, 5.9), trim, sides=22)
    for z in (3.0, 4.2):
        k.torus(2.35 - (z - 3.0) * 0.15, 0.09, (0, 0, z), glow, seg=30, ring=5, emit=em)
    _an_swap(k.cyl(1.7, 8.4, (0, 0, 10.2), "#8fe1ff", sides=22, bevel=0.0), _an_glass(glow, 0.9 if not dark else 0.0, 0.22))
    k.sphere(1.45, (0, 0, 10.2), glow, emit=6.5 if not dark else 0.0)
    for z in (7.4, 10.2, 13.0):
        k.torus(2.3, 0.17, (0, 0, z), trim, seg=30, ring=8)
        k.torus(2.3, 0.07, (0, 0, z), glow, seg=30, ring=5, emit=em * 1.2)
    k.cyl(2.3, 0.8, (0, 0, 14.6), metal, r2=1.5, sides=22)
    _an_limb(k, (0, 0, 15.0), (0, 0, 19.0), 0.45, 0.04, trim, sides=6)
    k.sphere(0.5, (0, 0, 15.2), glow, emit=em * 1.5)
    for s in (-1, 1):                                              # pylons
        k.box((1.7, 1.7, 9.4), (s * 5.0, -0.8, 6.2), metal2, bevel=0.15)
        k.box((0.35, 0.1, 7.2), (s * 5.0, 0.1, 6.2), glow, emit=em, bevel=0.0)
        _an_limb(k, (s * 5.0, -0.8, 10.9), (s * 5.0, -0.8, 14.0), 0.7, 0.05, trim, sides=5)
        _an_limb(k, (s * 4.2, -0.8, 5.0), (s * 1.6, -0.8, 8.8), 0.22, 0.22, trim, sides=6)   # braces
    # control panel (front, +y): a slanted screen and a round hand plate
    k.box((4.2, 1.7, 1.7), (0, 3.7, 2.4), metal2, bevel=0.12)
    k.box((3.6, 0.2, 1.3), (0, 2.95, 3.6), glow2, rot=(-38, 0, 0), emit=em * 0.8, bevel=0.0)
    k.cyl(0.62, 0.14, (0, 3.2, 3.38), glow, rot=(-38, 0, 0), sides=20, emit=em * 1.4, bevel=0.0)
    for x in (-4.5, 4.5):
        k.box((1.0, 7.0, 0.22), (x, 5.0, 1.65), "#161a26", rot=(0, 0, -x * 4), bevel=0.0)   # cables on the floor
    if red:
        for i in range(9):
            a = i * 2 * math.pi / 9
            _an_limb(k, (2.0 * math.cos(a), 2.0 * math.sin(a), 10.2), (4.6 * math.cos(a), 4.6 * math.sin(a), 10.2 + 1.6 + (i % 3)),
                     0.55, 0.0, glow, sides=4, emit=em)
        k.torus(3.6, 0.12, (0, 0, 10.2), glow, rot=(24, 0, 0), seg=40, ring=5, emit=em)
        k.torus(3.9, 0.12, (0, 0, 10.2), glow, rot=(-24, 0, 30), seg=40, ring=5, emit=em)


def power_machine(k):
    _an_machine(k, "#38d6ff", "#7dd3fc")


def power_machine_red(k):
    _an_machine(k, "#ff2b3d", "#ff6b78", red=True)


def power_machine_dark(k):
    _an_machine(k, "#1c2130", "#1c2130", dark=True)


def inf_dome(k):
    """Infinity barrier: a big translucent ice-blue dome with glowing rings (radius 5 at scale 1; scale it with a path)."""
    _an_swap(k.sphere(5.0, (0, 0, 0), "#8fe1ff"), _an_glass("#7de3ff", 1.1, 0.2))
    for z, R in ((0.05, 5.0), (2.2, 4.49), (3.8, 3.25)):
        k.torus(R, 0.09, (0, 0, z), "#bff4ff", seg=48, ring=5, emit=4.0)
    for yaw in (0, 60, 120):
        k.torus(5.0, 0.06, (0, 0, 0), "#bff4ff", rot=(90, 0, yaw), seg=48, ring=5, emit=3.0)


def inf_bubble(k):
    """A person-sized Infinity bubble (radius 3.2, centred 2.7 up): put it on the hero."""
    _an_swap(k.sphere(3.2, (0, 0, 2.7), "#8fe1ff", scale=(1.0, 1.0, 1.12)), _an_glass("#7de3ff", 0.7, 0.1))
    for z, R in ((2.7, 3.2), (4.7, 2.4), (0.9, 2.4)):
        k.torus(R, 0.06, (0, 0, z), "#bff4ff", seg=40, ring=5, emit=4.0)
    k.torus(3.2, 0.05, (0, 0, 2.7), "#bff4ff", rot=(90, 0, 30), seg=40, ring=5, emit=3.0)


def blue_orb(k):
    """The 'Blue' pull orb: bright cyan core, two tilted rings, three satellites (hand height; base at z 0)."""
    k.sphere(0.9, (0, 0, 0.9), "#38d6ff", emit=7.0)
    _an_swap(k.sphere(1.5, (0, 0, 0.9), "#38d6ff"), _an_glass("#38d6ff", 1.6, 0.25))
    k.torus(1.7, 0.07, (0, 0, 0.9), "#d9f8ff", rot=(70, 0, 0), seg=32, ring=5, emit=5.0)
    k.torus(1.9, 0.07, (0, 0, 0.9), "#d9f8ff", rot=(-35, 0, 60), seg=32, ring=5, emit=5.0)
    for a in (0, 120, 240):
        r = math.radians(a)
        k.sphere(0.2, (2.0 * math.cos(r), 2.0 * math.sin(r), 0.9 + 0.5 * math.sin(r * 2)), "#ffffff", emit=6.0)


def rubber_arm(k):
    """A long stretched arm along +x from the shoulder (origin) to a fist at x 25; pop its scale to stretch it."""
    _an_limb(k, (0, 0, 0), (24.2, 0, 0), 0.5, 0.42, "#f1c7a0", sides=10, rough=0.8)
    k.sphere(0.95, (25.0, 0, 0), "#f1c7a0", rough=0.8)
    for j in (-0.5, 0.0, 0.5):
        k.sphere(0.32, (25.9, j * 0.9, 0.3), "#f1c7a0")
    k.torus(0.55, 0.12, (24.0, 0, 0), "#ff6f61", rot=(0, 90, 0), seg=14, ring=5)         # wristband


def smoke_puff(k):
    """A cartoon puff of smoke (flat size so it never blocks a shot): scale-pop it where a clone appears."""
    rr = random.Random(3)
    cols = ("#f4f4f8", "#e1e3ea", "#cfd2dc")
    for i in range(9):
        a = i * 2 * math.pi / 9
        k.sphere(rr.uniform(1.0, 1.5), (1.5 * math.cos(a), 1.5 * math.sin(a), 1.2 + rr.uniform(-0.3, 0.9)), cols[i % 3])
    k.sphere(1.8, (0, 0, 1.6), cols[0])


def town_car(k):
    """A red car, length along x (yaw 0 = side on to the camera). Lift it with a path (z, pitch)."""
    k.box((9.0, 4.0, 1.5), (0, 0, 1.55), "#d6342f", bevel=0.3)
    k.box((4.8, 3.6, 1.3), (-0.6, 0, 2.95), "#d6342f", bevel=0.35)
    k.box((4.4, 3.64, 1.0), (-0.6, 0, 3.0), "#26364f", bevel=0.2)
    for sx in (-3.0, 3.0):
        for sy in (-2.0, 2.0):
            k.cyl(0.95, 0.7, (sx, sy, 0.95), "#15161b", rot=(90, 0, 0), sides=14)
            k.cyl(0.5, 0.74, (sx, sy, 0.95), "#c9ccd6", rot=(90, 0, 0), sides=10)
    for sy in (-1.3, 1.3):
        k.box((0.12, 0.8, 0.5), (4.52, sy, 1.9), "#fff3b0", emit=3.0, bevel=0.0)
        k.box((0.12, 0.8, 0.5), (-4.52, sy, 1.9), "#ff4d4d", emit=1.5, bevel=0.0)


def burger_stand(k):
    """A little wooden stall: a plate with a big burger on top (table top at z 2.6)."""
    k.box((5.0, 3.0, 0.3), (0, 0, 2.45), "#a8743c", bevel=0.1)
    for sx in (-2.2, 2.2):
        for sy in (-1.2, 1.2):
            k.box((0.4, 0.4, 2.4), (sx, sy, 1.2), "#7a5028", bevel=0.05)
    k.cyl(1.35, 0.15, (0, 0, 2.68), "#f4f4f6", sides=24)
    burger(k, 0, 0, 2.76, 1.0)


def burger(k, ox=0.0, oy=0.0, oz=0.0, sc=0.62):
    """A burger (hand item): bun, cheese, patty, tomato, lettuce."""
    z = oz
    k.sphere(1.0 * sc, (ox, oy, z + 0.2 * sc), "#d99a4a", scale=(1.0, 1.0, 0.45))
    z += 0.35 * sc
    k.cyl(1.0 * sc, 0.25 * sc, (ox, oy, z + 0.12 * sc), "#7bc043", sides=14, bevel=0.0)
    k.cyl(0.9 * sc, 0.2 * sc, (ox, oy, z + 0.32 * sc), "#e0452f", sides=14, bevel=0.0)
    k.box((1.7 * sc, 1.7 * sc, 0.1 * sc), (ox, oy, z + 0.46 * sc), "#ffcf3d", rot=(0, 0, 45), bevel=0.0)
    k.cyl(0.95 * sc, 0.32 * sc, (ox, oy, z + 0.66 * sc), "#6a3a22", sides=14)
    k.sphere(1.0 * sc, (ox, oy, z + 1.0 * sc), "#e2a24f", scale=(1.0, 1.0, 0.62))
    for a in range(0, 360, 60):
        r = math.radians(a)
        k.sphere(0.07 * sc, (ox + 0.5 * sc * math.cos(r), oy + 0.5 * sc * math.sin(r), z + 1.5 * sc), "#fff4cf")


def burger_hand(k):
    burger(k, 0, 0, 0, 0.62)


def space_rift(k):
    """A tear in space (stranger's power): a dark vertical slit with a violet glow and floating shards."""
    _an_swap(k.sphere(1.0, (0, 0, 3.6), "#a855f7", scale=(0.34, 1.0, 3.8)), _an_glass("#b46bff", 2.2, 0.55))
    k.sphere(1.0, (0, 0, 3.6), "#05030a", scale=(0.12, 0.62, 3.3))
    rr = random.Random(9)
    for i in range(7):
        k.box((0.35, 0.35, 0.35), (rr.uniform(-1.2, 1.2), rr.uniform(-0.8, 0.8), rr.uniform(0.8, 6.8)), "#c9a0ff",
              rot=(rr.uniform(0, 90), rr.uniform(0, 90), rr.uniform(0, 90)), emit=4.0, bevel=0.0)


def void_slash(k):
    """A crescent blade of violet energy in the x-z plane (the stranger's attack): fly it with a path."""
    n = 14
    for i in range(n):
        a = math.radians(-70 + 140 * i / (n - 1))
        x, z = 4.0 * math.sin(a), 3.4 + 4.0 * math.cos(a) - 3.4 * 0.0
        k.box((0.9, 0.35, 0.55 + 0.9 * (1 - abs(2 * i / (n - 1) - 1))), (x, 0, z - 0.6 * (1 - math.cos(a))), "#c9a0ff",
              rot=(0, -math.degrees(a), 0), emit=6.0, bevel=0.0)
    k.box((0.3, 0.3, 0.3), (0, 0, 3.4), "#ffffff", emit=6.0, bevel=0.0)


def _an_flash(c1, c2):
    def f(k):
        for a in range(0, 180, 30):
            k.box((9.0, 0.25, 0.6), (0, 0, 3.4), c1, rot=(0, a, 0), emit=6.0, bevel=0.0)
            k.box((0.6, 0.25, 9.0), (0, 0, 3.4), c2, rot=(0, a + 15, 0), emit=6.0, bevel=0.0)
        k.sphere(1.6, (0, 0, 3.4), "#ffffff", emit=8.0)
    return f


def _an_ring(col):
    def f(k):
        k.torus(3.0, 0.24, (0, 0, 0.25), col, seg=40, ring=6, emit=5.0)
    return f


def _an_orb(col):
    def f(k):
        k.sphere(0.55, (0, 0, 0.6), col, emit=7.0)
        _an_swap(k.sphere(1.05, (0, 0, 0.6), col), _an_glass(col, 1.8, 0.3))
    return f


def _an_beam(col):
    def f(k):
        _an_swap(k.cyl(2.0, 60.0, (0, 0, 30.0), col, sides=20, bevel=0.0), _an_glass(col, 2.0, 0.28))
        k.cyl(0.6, 60.0, (0, 0, 30.0), "#ffffff", sides=12, emit=6.0, bevel=0.0)
    return f


def alarm_light(k):
    """Red alarm beacon on a bracket with two light fans (prison): hang it at z ~7."""
    k.box((1.2, 0.6, 1.0), (0, -0.2, 0.0), "#2b2f3a")
    k.sphere(0.8, (0, 0.2, 0.3), "#ff2020", scale=(1.0, 1.0, 0.9), emit=6.0)
    for yaw in (-28, 28):
        _an_swap(k.cyl(0.1, 9.0, (math.sin(math.radians(yaw)) * 4.5, math.cos(math.radians(yaw)) * 4.5, 0.3), "#ff3030",
                       rot=(90, 0, yaw), r2=3.0, sides=14, bevel=0.0), _an_glass("#ff3030", 1.6, 0.16))


def lamp_panel(k):
    """A ceiling light panel (cold white), flat: show/hide it to flicker."""
    k.box((6.0, 1.8, 0.35), (0, 0, 0.2), "#3a3f4c", bevel=0.05)
    k.box((5.4, 1.4, 0.1), (0, 0, 0.0), "#eaf4ff", emit=7.0, bevel=0.0)


_AN_PROPS = dict(
    power_machine=power_machine, power_machine_red=power_machine_red, power_machine_dark=power_machine_dark,
    inf_dome=inf_dome, inf_bubble=inf_bubble, blue_orb=blue_orb, rubber_arm=rubber_arm, smoke_puff=smoke_puff,
    town_car=town_car, burger_stand=burger_stand, burger=burger_hand, space_rift=space_rift, void_slash=void_slash,
    alarm_light=alarm_light, lamp_panel=lamp_panel,
    fx_flash_white=_an_flash("#ffffff", "#e8f6ff"), fx_flash_cyan=_an_flash("#7dd3fc", "#38d6ff"),
    fx_flash_red=_an_flash("#ff4b4b", "#ff2b3d"), fx_flash_violet=_an_flash("#d8b4fe", "#a855f7"),
    fx_ring_cyan=_an_ring("#bff4ff"), fx_ring_red=_an_ring("#ff4b4b"), fx_ring_violet=_an_ring("#c9a0ff"),
    fx_ring_gold=_an_ring("#ffe14d"),
    orb_orange=_an_orb("#ff9a2e"), orb_pink=_an_orb("#ff6fae"), orb_yellow=_an_orb("#ffe14d"), orb_green=_an_orb("#5dff9a"),
    orb_cyan=_an_orb("#38d6ff"), orb_violet=_an_orb("#b46bff"),
    beam_cyan=_an_beam("#38d6ff"), beam_red=_an_beam("#ff2b3d"), beam_violet=_an_beam("#b46bff"))
BUILDERS.update(_AN_PROPS)

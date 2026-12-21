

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

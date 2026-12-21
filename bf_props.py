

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

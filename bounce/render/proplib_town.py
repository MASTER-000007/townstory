"""Town Pack props (2026-12-18): postcard (held, shows the sea), postcard_stack (floor/desk), gate_key (held, big gold key).
Registered into proplib.BUILDERS by the hook install_town_pack.py appends to proplib.py."""


def postcard(k):
    """A postcard held up in the fist: cream card, a blue sea + orange sun picture, a red stamp (face toward +y)."""
    k.box((1.6, 0.05, 1.1), (0, 0, 0.58), "#fbf3df", rough=0.85, bevel=0.0)
    k.box((1.0, 0.04, 0.8), (-0.18, 0.03, 0.58), "#3aa7e8", rough=0.5, bevel=0.0)
    k.box((1.0, 0.045, 0.3), (-0.18, 0.035, 0.36), "#1d6fb8", rough=0.5, bevel=0.0)
    k.box((0.28, 0.05, 0.28), (-0.3, 0.04, 0.68), "#ffb347", rough=0.4, emit=0.6, bevel=0.0)
    k.box((0.3, 0.04, 0.36), (0.58, 0.03, 0.82), "#dc2626", rough=0.6, bevel=0.0)
    for i in range(3):
        k.box((0.3, 0.03, 0.035), (0.58, 0.03, 0.45 - i * 0.12), "#6b7280", rough=0.8, bevel=0.0)


def postcard_stack(k):
    for i in range(9):
        k.box((1.6, 1.1, 0.04), (0.04 * (i % 3), 0.03 * (i % 2), 0.02 + i * 0.045), "#fbf3df" if i % 2 else "#f2e8cc",
              rot=(0, 0, (i * 23) % 40 - 20), rough=0.85, bevel=0.0)
    k.box((1.0, 0.7, 0.03), (0, 0, 0.44), "#3aa7e8", rough=0.5, bevel=0.0)


def gate_key(k):
    """The big gold gate key: ring on top, long shaft, two teeth at the bottom (held upright in the fist)."""
    k.torus(0.42, 0.11, (0, 0, 1.95), "#f2b632", rot=(90, 0, 0), rough=0.3)
    k.box((0.2, 0.2, 1.5), (0, 0, 1.0), "#f2b632", rough=0.3, bevel=0.03)
    for i, w in enumerate((0.55, 0.4)):
        k.box((w, 0.18, 0.22), (w / 2, 0, 0.18 + i * 0.35), "#f2b632", rough=0.3, bevel=0.02)




# ====================================================================== POWER props (2026-12-18, "The Untouchable")
import math

import bpy
import bmesh
from mathutils import Vector

import sets as S


def _part(k, bm, material, loc=(0, 0, 0), shadow=False):
    me = bpy.data.meshes.new(k.name)
    bm.to_mesh(me)
    bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    me.materials.append(material)
    ob = bpy.data.objects.new(k.name + "_part", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = loc
    try:
        ob.visible_shadow = shadow
    except Exception:
        pass
    return ob


def _glass(name, color, alpha, rim, strength):
    """See-through glow: mostly clear in the middle, bright at the rim (fresnel)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = S.hexcol(color)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = rim
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.inputs[1].default_value = alpha
    clamp = nt.nodes.new("ShaderNodeMath")
    clamp.operation = "MINIMUM"
    clamp.inputs[1].default_value = 0.92
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mul.inputs[0])
    nt.links.new(mul.outputs[0], add.inputs[0])
    nt.links.new(add.outputs[0], clamp.inputs[0])
    nt.links.new(clamp.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def force_field(k):
    """Kai's power: a glowing blue bubble, 3.7 studs radius, centred 2.6 up (so it wraps one standing person).
    Use "scale": 1.9 to wrap two people. A pale hex-ish wire cage lies on its skin."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=3.7)
    _part(k, bm, _glass("pw_field", "#4cc9ff", 0.10, 1.0, 3.2), (0, 0, 2.6))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=3.74)
    ob = _part(k, bm, S.emit_mat("pw_field_wire", "#aef0ff", 4.0), (0, 0, 2.6))
    md = ob.modifiers.new("wf", "WIREFRAME")
    md.thickness = 0.07
    md.use_replace = True


def impact_flash(k):
    """A bright starburst (faces the camera), centred on the prop position. Pop it with path scale keys."""
    white = S.emit_mat("pw_flash", "#e8fbff", 7.0)
    cy = S.emit_mat("pw_flash2", "#59d3ff", 5.0)
    for i, a in enumerate((0, 45, 90, 135)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(6.4 if i % 2 == 0 else 4.4, 0.12, 0.5), verts=bm.verts)
        o = _part(k, bm, white if i % 2 == 0 else cy, (0, 0, 0))
        o.rotation_euler = (0, math.radians(a), 0)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
    _part(k, bm, white, (0, 0, 0))


def shock_ring(k):
    """Flat glowing ring on the ground (radius 3): scale it up with path keys for a shockwave."""
    bm = bmesh.new()
    seg, ring, R, r = 40, 8, 3.0, 0.16
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        row = []
        for j in range(ring):
            b = 2 * math.pi * j / ring
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a),
                                     0.18 + r * math.sin(b))))
        rows.append(row)
    for i in range(seg):
        for j in range(ring):
            bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]))
    _part(k, bm, S.emit_mat("pw_ring", "#8fe6ff", 5.0))


def crack_decal(k):
    """Cracked ground: dark jagged slits radiating from the middle (flat, 9 x 9)."""
    dark = "#241f2b"
    for i in range(9):
        a = i * 40 + (i * 17) % 23
        L = 3.2 + (i * 5 % 4) * 0.7
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.box((L, 0.28, 0.05), (ca * L / 2, sa * L / 2, 0.06), dark, rot=(0, 0, a), rough=1.0, bevel=0.0)
        k.box((L * 0.5, 0.2, 0.05), (ca * L * 0.85 + sa * 0.5, sa * L * 0.85 - ca * 0.5, 0.07), dark, rot=(0, 0, a + 35),
              rough=1.0, bevel=0.0)
    k.box((1.6, 1.6, 0.05), (0, 0, 0.06), "#3a3340", rot=(0, 0, 20), rough=1.0, bevel=0.0)


def rubble(k):
    cols = ["#8d8678", "#6f685c", "#a79f8f", "#5a554c"]
    for i in range(11):
        s_ = 0.5 + (i * 7 % 5) * 0.28
        k.box((s_, s_ * 0.9, s_ * 0.7), (((i * 37) % 9 - 4.5) * 0.6, ((i * 53) % 7 - 3.5) * 0.55, s_ * 0.32),
              cols[i % 4], rot=(0, 0, (i * 41) % 90), rough=0.95)


def _limb(k, a, b, t, color, **kw):
    """A box of thickness t running from point a to point b."""
    va, vb = Vector(a), Vector(b)
    d = vb - va
    L = d.length
    q = d.to_track_quat("Z", "Y")
    e = q.to_euler()
    k.box((t, t, L), tuple((va + vb) / 2), color, rot=tuple(math.degrees(v) for v in e), **kw)


def kaiju(k, pose="idle"):
    """Giant blocky monster (about 13 wide, 8 deep, 19 tall with the horns), feet at z 0, FACE toward +y (the camera).
    poses: idle (arms down), raise (right fist over the head), slam (right fist forward + down), stomp (left foot up)."""
    body, dark, belly = "#2e9c86", "#1c5f66", "#a8e8d4"
    lava, eye, bone = "#ff6a1a", "#ffe14d", "#f3e6c8"
    lift = pose == "stomp"
    # legs + feet (left = -x)
    for sx in (-1, 1):
        up = lift and sx == -1
        hip = (sx * 2.2, 0.0, 5.4)
        foot = (sx * 2.4, 2.4 if up else 0.4, 3.6 if up else 0.9)
        _limb(k, hip, (foot[0], foot[1], foot[2] + 1.0), 2.8, body, rough=0.8)
        k.box((3.4, 4.8, 1.3), (foot[0], foot[1] + 0.9, foot[2] - 0.2 if up else 0.65), dark, rough=0.8)
        for t in (-1, 0, 1):                                               # toe claws
            k.cyl(0.45, 1.3, (foot[0] + t * 1.0, foot[1] + 3.3, (foot[2] - 0.1) if up else 0.7), bone, rot=(90, 0, 0),
                  r2=0.0, sides=6)
    k.box((7.6, 4.8, 2.4), (0, 0, 6.0), dark, rough=0.8)                  # pelvis
    k.box((8.6, 5.6, 6.4), (0, 0, 9.8), body, rough=0.75)                 # torso
    k.box((6.0, 0.3, 5.0), (0, 2.85, 9.4), belly, rough=0.7, bevel=0.1)    # belly plate
    for i, x in enumerate((-2.2, -0.7, 0.8, 2.3)):                          # glowing lava cracks on the belly
        k.box((0.22, 0.12, 1.6 + (i % 2) * 0.9), (x, 3.05, 9.4 + (0.6 if i % 2 else -0.4)), lava, emit=4.0, bevel=0.0)
    k.box((5.0, 0.12, 0.22), (0, 3.05, 9.0), lava, emit=4.0, bevel=0.0)
    for sx in (-1, 1):                                                       # shoulders
        k.box((3.0, 3.2, 3.0), (sx * 5.5, 0.0, 12.0), dark, rough=0.8)
        k.cyl(0.7, 1.9, (sx * 5.5, 0.0, 14.0), bone, r2=0.0, sides=6)       # shoulder spike
    # neck + head
    k.box((3.2, 3.0, 1.4), (0, 0.4, 12.6), dark)
    k.box((6.0, 5.2, 4.4), (0, 0.9, 15.0), body, rough=0.75)               # head
    k.box((5.4, 0.3, 1.3), (0, 3.55, 13.9), "#1a1020", bevel=0.0)           # mouth
    for i in range(6):
        k.cyl(0.32, 0.9, (-2.0 + i * 0.8, 3.75, 14.1 if i % 2 else 13.8), "#ffffff", rot=(0, 180 if i % 2 else 0, 0),
              r2=0.0, sides=5)
    for sx in (-1, 1):
        k.box((1.5, 0.3, 1.0), (sx * 1.7, 3.55, 15.5), eye, emit=5.0, rot=(0, 0, sx * -16), bevel=0.0)   # angry eyes
        k.box((2.1, 0.35, 0.4), (sx * 1.7, 3.6, 16.2), "#1a1020", rot=(0, 0, sx * -18), bevel=0.0)       # brows
        k.cyl(0.85, 3.4, (sx * 2.5, 1.0, 18.1), bone, rot=(0, sx * 18, 0), r2=0.0, sides=6)              # horns
    # back spikes (seen over the shoulders) + tail
    for i, x in enumerate((-2.6, 0.0, 2.6)):
        k.cyl(0.9, 3.0 + (i == 1), (x, -2.5, 14.0 + (i == 1) * 0.6), lava, r2=0.0, sides=6, emit=1.2)
    for i in range(4):
        k.box((2.8 - i * 0.5, 2.8, 2.4 - i * 0.4), (0.0, -3.6 - i * 2.2, 4.0 + i * 0.4), body if i % 2 else dark, rough=0.8)
    # arms
    for sx in (-1, 1):
        S_ = (sx * 5.5, 0.0, 11.6)
        if sx == 1 and pose == "raise":
            F = (6.2, 0.6, 18.4)
        elif sx == 1 and pose == "slam":
            F = (4.8, 6.6, 8.2)
        else:
            F = (sx * 6.4, 0.8, 6.4)
        _limb(k, S_, F, 2.5, body, rough=0.8)
        k.box((3.6, 3.6, 3.6), F, dark, rough=0.8)                          # fist
        for t in (-1, 0, 1):
            k.cyl(0.4, 1.0, (F[0] + t * 1.0, F[1] + 1.9, F[2] + 0.2), bone, rot=(90, 0, 0), r2=0.0, sides=5)


def kaiju_raise(k):
    kaiju(k, "raise")


def kaiju_slam(k):
    kaiju(k, "slam")


def kaiju_stomp(k):
    kaiju(k, "stomp")


def register(P):
    P.BUILDERS.update(postcard=postcard, postcard_stack=postcard_stack, gate_key=gate_key,
                      force_field=force_field, impact_flash=impact_flash, shock_ring=shock_ring,
                      crack_decal=crack_decal, rubble=rubble, kaiju=kaiju, kaiju_raise=kaiju_raise,
                      kaiju_slam=kaiju_slam, kaiju_stomp=kaiju_stomp)

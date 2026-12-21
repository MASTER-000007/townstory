"""Blindfold pack characters: ren (blindfolded), ren_open (blindfold off, glowing eyes), mo (the quiet kid), plus the
face `glow`. Pure python (PIL, numpy). Run from the project folder:  python make_ren.py   (install_blindfold_pack.py does it)."""
import colorsys, json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.environ.get("TSE_ROOT") or os.getcwd()
A = os.path.join(ROOT, "assets", "avatars_classic")
FACES = os.path.join(ROOT, "assets", "generated", "faces")


# ---------------------------------------------------------------- mesh helpers (head-local: top 0.6, front = -z)
def _box(cx, cy, cz, sx, sy, sz):
    v = [(cx + x * sx / 2, cy + y * sy / 2, cz + z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, f


def _spike(cx, cy, cz, r, ax, ay, az, sides=4, rot=45):
    """pyramid: base circle (radius r, horizontal) centred (cx,cy,cz), apex at base + (ax, ay, az). ay may be < 0."""
    v = [(cx + r * math.cos(math.radians(rot + 360 * k / sides)), cy, cz + r * math.sin(math.radians(rot + 360 * k / sides)))
         for k in range(sides)]
    v.append((cx + ax, cy + ay, cz + az))
    f = [(k, (k + 1) % sides, sides) for k in range(sides)] + [tuple(reversed(range(sides)))]
    if ay < 0:
        f = [tuple(reversed(fc)) for fc in f]
    return v, f


def _merge(parts):
    V, F = [], []
    for v, f in parts:
        o = len(V)
        V += v
        F += [tuple(i + o for i in fc) for fc in f]
    return V, F


def ren_hair():
    p = [_box(0, 0.64, 0.02, 1.34, 0.26, 1.32)]
    p.append(_spike(0, 0.74, 0, 0.34, 0.05, 0.62, 0.0))
    for k in range(9):                                     # swept-up crown spikes, longer toward the back
        a = 2 * math.pi * k / 9 + 0.3
        cx, cz = 0.5 * math.cos(a), 0.5 * math.sin(a)
        back = max(0.0, math.sin(a))
        p.append(_spike(cx, 0.72, cz, 0.24, 0.35 * math.cos(a), 0.5 + 0.35 * back, 0.35 * math.sin(a) + 0.25))
    for x in (-0.46, -0.23, 0.0, 0.23, 0.46):              # fringe falling over the blindfold
        p.append(_spike(x, 0.62, -0.58, 0.14, x * 0.15, -0.2, -0.1))
    for s in (-1, 1):                                      # sideburn spikes
        p.append(_spike(s * 0.63, 0.55, -0.1, 0.16, s * 0.1, -0.5, 0.05))
        p.append(_spike(s * 0.63, 0.5, 0.25, 0.18, s * 0.15, -0.35, 0.3))
    for x in (-0.35, 0.0, 0.35):                           # nape spikes
        p.append(_spike(x, 0.4, 0.6, 0.2, x * 0.2, -0.45, 0.35))
    return _merge(p)


def ren_hair_dark():                                       # darker inner layer under the spikes (depth)
    p = [_box(0, 0.5, 0.03, 1.31, 0.3, 1.3)]
    for k in range(6):
        a = 2 * math.pi * k / 6
        p.append(_spike(0.3 * math.cos(a), 0.7, 0.3 * math.sin(a), 0.2, 0.1 * math.cos(a), 0.65, 0.1 * math.sin(a) + 0.1))
    return _merge(p)


def blindfold():
    p = [_box(0, 0.19, 0, 1.31, 0.38, 1.31)]
    p.append(_box(0.16, 0.14, 0.98, 0.2, 0.14, 0.7))      # tails trailing behind
    p.append(_box(-0.22, 0.06, 0.92, 0.2, 0.12, 0.62))
    return _merge(p)


def blindfold_trim():
    return _merge([_box(0, 0.05, 0, 1.325, 0.035, 1.325), _box(0, 0.33, 0, 1.325, 0.035, 1.325),
                   _box(0, 0.19, -0.664, 0.5, 0.05, 0.02)])


def collar():                                              # torso-local: top of torso y = 1.0
    p = [_box(0, 1.28, 0.42, 1.25, 0.72, 0.16), _box(-0.58, 1.26, 0.0, 0.16, 0.66, 0.95), _box(0.58, 1.26, 0.0, 0.16, 0.66, 0.95)]
    p.append(_box(-0.34, 1.2, -0.46, 0.5, 0.55, 0.14))
    p.append(_box(0.34, 1.2, -0.46, 0.5, 0.55, 0.14))
    return _merge(p)


def collar_trim():
    return _merge([_box(0, 1.62, 0.42, 1.27, 0.05, 0.17), _box(-0.58, 1.58, 0.0, 0.17, 0.05, 0.96), _box(0.58, 1.58, 0.0, 0.17, 0.05, 0.96)])


def coat_back():
    return _merge([_box(0, -1.45, 0.58, 2.0, 1.2, 0.1), _box(-1.03, -1.0, 0.0, 0.08, 0.5, 1.0), _box(1.03, -1.0, 0.0, 0.08, 0.5, 1.0)])


def coat_trim():
    return _merge([_box(0, -2.04, 0.58, 2.02, 0.07, 0.11), _box(-1.03, -0.74, 0.0, 0.09, 0.05, 1.02), _box(1.03, -0.74, 0.0, 0.09, 0.05, 1.02)])


# ---------------------------------------------------------------- recolour
def recolor(img, grey=False, mul=None, val=1.0, add=(0, 0, 0)):
    a = np.asarray(img.convert("RGBA")).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3:]
    if grey:
        g = (rgb * np.array([0.3, 0.59, 0.11])).sum(-1, keepdims=True)
        rgb = np.repeat(g, 3, -1)
    rgb = np.clip(rgb * val, 0, 1)
    if mul is not None:
        rgb = rgb * np.array(mul)[None, None, :]
    rgb = np.clip(rgb + np.array(add)[None, None, :], 0, 1)
    return Image.fromarray((np.concatenate([rgb, al], -1) * 255).astype(np.uint8), "RGBA")


def hexrgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def acc(name, part, kind, tint):
    V, F = kind()
    return dict(id=9100000 + (abs(hash(name)) % 99999), name="BF_" + name, part=part, texture=None, tint=hexrgb(tint),
                verts=[list(map(float, v)) for v in V], normals=[], uvs=[[0.0, 0.0]] * len(V), faces=[list(f) for f in F])


# ---------------------------------------------------------------- faces
def make_glow_face(path):
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd, d = ImageDraw.Draw(glow), ImageDraw.Draw(im)
    for cx in (344, 680):
        gd.ellipse((cx - 175, 480 - 175, cx + 175, 480 + 175), fill=(56, 214, 255, 200))
    glow = glow.filter(ImageFilter.GaussianBlur(34))
    im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    for cx in (344, 680):
        d.ellipse((cx - 118, 480 - 100, cx + 118, 480 + 100), fill=(18, 30, 60, 255))
        d.ellipse((cx - 108, 480 - 90, cx + 108, 480 + 90), fill=(56, 214, 255, 255))
        d.ellipse((cx - 74, 480 - 62, cx + 74, 480 + 62), fill=(190, 248, 255, 255))
        d.ellipse((cx - 30, 480 - 30, cx + 30, 480 + 30), fill=(255, 255, 255, 255))
    d.arc((380, 600, 640, 800), 20, 160, fill=(26, 26, 32, 255), width=22)           # calm confident smile
    d.line((330, 330, 420, 355), fill=(26, 26, 32, 255), width=18)                    # relaxed brows
    d.line((604, 355, 694, 330), fill=(26, 26, 32, 255), width=18)
    im.save(path)


# ---------------------------------------------------------------- characters
def build(name, base, role, head, body, accs, height=1.0, face=None):
    src, dst = os.path.join(A, base), os.path.join(A, name)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    d = json.load(open(os.path.join(dst, "avatar.json")))
    d["name"], d["height"] = name, height
    if body:
        img = Image.open(os.path.join(dst, "body.png"))
        recolor(img, **body).save(os.path.join(dst, "body.png"))
    if head:
        d["parts"]["Head"]["color"] = hexrgb(head)
    keep = d["accessories"] if accs is None else []
    if accs is not None:
        for a in d["accessories"]:
            tp = os.path.join(dst, a["texture"]) if a.get("texture") else None
            if tp and os.path.exists(tp):
                os.remove(tp)
        d["accessories"] = [acc(*x) for x in accs]
    if face:
        Image.open(face).convert("RGBA").resize((256, 256)).save(os.path.join(dst, "face.png"))
    json.dump(d, open(os.path.join(dst, "avatar.json"), "w"))
    spec = os.path.join(ROOT, "avatars_classic", base + ".json")
    sj = json.load(open(spec)) if os.path.exists(spec) else {}
    sj.update(name=name, role=role, height=height)
    out = os.path.join(ROOT, "avatars_classic", name + ".json")
    if os.path.isdir(os.path.dirname(out)):
        json.dump(sj, open(out, "w"), indent=2)
    print("made", name, "from", base)


def main():
    os.makedirs(FACES, exist_ok=True)
    make_glow_face(os.path.join(FACES, "glow.png"))
    uniform = dict(grey=True, mul=(0.52, 0.64, 1.0), val=0.5, add=(0.0, 0.01, 0.03))
    common = [("hair", "Head", ren_hair, "#4fd8ff"), ("hairdark", "Head", ren_hair_dark, "#1f6fc4"),
              ("collar", "Torso", collar, "#0d1426"), ("collartrim", "Torso", collar_trim, "#38d6ff"),
              ("coat", "Torso", coat_back, "#0d1426"), ("coattrim", "Torso", coat_trim, "#38d6ff")]
    band = [("blind", "Head", blindfold, "#f1f6ff"), ("blindtrim", "Head", blindfold_trim, "#38d6ff")]
    smug = os.path.join(FACES, "smug.png")
    build("ren", "dex", "Ren: the strongest kid, blindfolded", "#f6dcc8", uniform, common + band, height=1.14, face=smug)
    build("ren_open", "dex", "Ren with the blindfold off, glowing eyes", "#f6dcc8", uniform, common, height=1.14,
          face=os.path.join(FACES, "glow.png"))
    build("mo", "milo", "Mo: the quiet kid (eyes always closed)", None, None, None, height=0.96,
          face=os.path.join(FACES, "sleep.png"))


if __name__ == "__main__":
    main()

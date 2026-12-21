"""Anime Powers pack characters: hero (indigo hair, cyan scarf), stranger (black hoodie, hood up), stranger_max (all powers),
plus faces glow (cyan eyes), void (violet eyes), redglow (red eyes), goldglow (gold eyes). Pure python (PIL, numpy).
Run from the project folder:  python make_anime_cast.py   (install_anime_pack.py does it). Original designs, no existing character."""
import json, math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.environ.get("TSE_ROOT") or os.getcwd()
A = os.path.join(ROOT, "assets", "avatars_classic")
FACES = os.path.join(ROOT, "assets", "generated", "faces")


def _box(cx, cy, cz, sx, sy, sz):
    v = [(cx + x * sx / 2, cy + y * sy / 2, cz + z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, f


def _spike(cx, cy, cz, r, ax, ay, az, sides=4, rot=45):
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


# ---------------------------------------------------------------- hero
def hero_hair():
    p = [_box(0, 0.64, 0.02, 1.34, 0.26, 1.32), _box(0, 0.12, 0.63, 1.3, 1.25, 0.14)]
    for i, x in enumerate((-0.52, -0.26, 0.0, 0.26, 0.52)):           # side-swept fringe falling to the left
        p.append(_spike(x, 0.64, -0.6, 0.16, -0.3 - 0.05 * i, -0.34 - 0.03 * i, -0.08))
    for k in range(7):                                                  # tousled crown
        a = 2 * math.pi * k / 7 + 0.4
        p.append(_spike(0.45 * math.cos(a), 0.72, 0.45 * math.sin(a), 0.24, 0.25 * math.cos(a), 0.55, 0.25 * math.sin(a) + 0.15))
    for s in (-1, 1):                                                   # sideburns
        p.append(_spike(s * 0.64, 0.5, -0.05, 0.16, s * 0.08, -0.5, 0.05))
    return _merge(p)


def hero_streak():                                                      # cyan highlight strands
    return _merge([_spike(0.1, 0.7, -0.6, 0.13, 0.35, -0.3, -0.1), _spike(0.34, 0.7, -0.55, 0.12, 0.4, -0.25, -0.1),
                   _spike(-0.1, 0.8, 0.0, 0.16, 0.0, 0.7, -0.35), _spike(0.25, 0.78, 0.1, 0.14, 0.2, 0.65, -0.2)])


def scarf():
    p = [_box(0, 1.1, 0.0, 2.15, 0.36, 1.17), _box(-0.5, 0.9, -0.6, 0.55, 0.55, 0.22), _box(0.52, 0.2, 0.68, 0.55, 2.6, 0.14),
         _box(0.2, -0.2, 0.68, 0.5, 1.2, 0.12)]
    return _merge(p)


def scarf_trim():
    return _merge([_box(0, 1.1, 0.0, 2.17, 0.07, 1.19), _box(0.52, -0.9, 0.7, 0.56, 0.16, 0.15), _box(0.52, -0.4, 0.7, 0.56, 0.1, 0.15)])


# ---------------------------------------------------------------- stranger
def hood():
    p = [_box(0, 0.74, 0.03, 1.62, 0.32, 1.64), _box(0, 0.05, 0.76, 1.62, 1.55, 0.24), _box(-0.77, 0.08, 0.06, 0.24, 1.5, 1.5),
         _box(0.77, 0.08, 0.06, 0.24, 1.5, 1.5), _box(0, 0.55, -0.76, 1.62, 0.32, 0.22)]
    p.append(_spike(0, 0.85, 0.7, 0.34, 0.0, -0.1, 0.65))            # the hood's droopy tip
    p.append(_box(0, 0.6, -0.8, 1.0, 0.16, 0.1))
    return _merge(p)


def hood_trim():
    return _merge([_box(0, 0.4, -0.78, 1.64, 0.05, 0.13), _box(-0.79, 0.0, -0.66, 0.1, 1.3, 0.1), _box(0.79, 0.0, -0.66, 0.1, 1.3, 0.1)])


def hood_collar():
    return _merge([_box(0, 1.12, 0.05, 2.12, 0.44, 1.25), _box(-0.3, 0.55, -0.56, 0.1, 1.0, 0.1), _box(0.3, 0.55, -0.56, 0.1, 1.0, 0.1),
                   _box(0, -0.9, -0.58, 1.3, 0.7, 0.12)])


# ---------------------------------------------------------------- stranger_max
def max_hair():
    p = [_box(0, 0.64, 0.02, 1.34, 0.26, 1.32), _box(0, 0.1, 0.63, 1.3, 1.2, 0.14)]
    for k in range(11):
        a = 2 * math.pi * k / 11
        p.append(_spike(0.5 * math.cos(a), 0.7, 0.5 * math.sin(a), 0.26, 0.5 * math.cos(a), 1.1 + 0.3 * (k % 3), 0.5 * math.sin(a)))
    for x in (-0.45, -0.15, 0.15, 0.45):
        p.append(_spike(x, 0.62, -0.6, 0.15, x * 0.2, -0.3, -0.1))
    return _merge(p)


def crown():
    p = [_box(0, 0.62, 0.0, 1.5, 0.16, 1.5)]
    for k in range(8):
        a = 2 * math.pi * k / 8
        p.append(_spike(0.64 * math.cos(a), 0.7, 0.64 * math.sin(a), 0.14, 0.0, 0.5 + 0.3 * (k % 2), 0.0))
    return _merge(p)


def mantle():
    p = [_box(0, 1.1, 0.0, 2.2, 0.3, 1.2)]
    for s in (-1, 1):
        p.append(_spike(s * 0.95, 1.1, 0.0, 0.3, s * 0.5, 0.95, 0.0))
        p.append(_spike(s * 0.7, 1.15, 0.2, 0.2, s * 0.2, 0.7, 0.4))
    p.append(_box(0, 0.4, -0.55, 0.45, 0.45, 0.14))
    return _merge(p)


def mantle_gem():
    return _merge([_box(0, 0.4, -0.6, 0.3, 0.3, 0.1)])


# ---------------------------------------------------------------- recolour + build (same recipe as make_ren.py)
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
    return dict(id=9200000 + (sum(map(ord, name)) * 97 % 99999), name="AN_" + name, part=part, texture=None, tint=hexrgb(tint),
                verts=[list(map(float, v)) for v in V], normals=[], uvs=[[0.0, 0.0]] * len(V), faces=[list(f) for f in F])


def make_face(path, eye, mouth="smile", brow="calm"):
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for cx in (344, 680):
        gd.ellipse((cx - 175, 480 - 175, cx + 175, 480 + 175), fill=eye + (200,))
    glow = glow.filter(ImageFilter.GaussianBlur(34))
    im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    lite = tuple(min(255, int(c + (255 - c) * 0.7)) for c in eye)
    for cx in (344, 680):
        d.ellipse((cx - 118, 480 - 100, cx + 118, 480 + 100), fill=(18, 14, 28, 255))
        d.ellipse((cx - 108, 480 - 90, cx + 108, 480 + 90), fill=eye + (255,))
        d.ellipse((cx - 74, 480 - 62, cx + 74, 480 + 62), fill=lite + (255,))
        d.ellipse((cx - 30, 480 - 30, cx + 30, 480 + 30), fill=(255, 255, 255, 255))
    ink = (26, 26, 32, 255)
    if mouth == "smile":
        d.arc((380, 600, 640, 800), 20, 160, fill=ink, width=22)
    elif mouth == "grin":
        d.pieslice((360, 590, 660, 840), 0, 180, fill=ink)
        d.rectangle((410, 700, 610, 722), fill=(240, 240, 240, 255))
    else:
        d.line((400, 730, 624, 730), fill=ink, width=22)
    if brow == "angry":
        d.line((300, 330, 410, 395), fill=ink, width=22)
        d.line((614, 395, 724, 330), fill=ink, width=22)
    else:
        d.line((330, 330, 420, 355), fill=ink, width=18)
        d.line((604, 355, 694, 330), fill=ink, width=18)
    im.save(path)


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
    make_face(os.path.join(FACES, "glow.png"), (56, 214, 255), "smile", "calm")
    make_face(os.path.join(FACES, "void.png"), (168, 85, 247), "smile", "angry")
    make_face(os.path.join(FACES, "redglow.png"), (255, 43, 61), "grin", "angry")
    make_face(os.path.join(FACES, "goldglow.png"), (255, 214, 64), "grin", "angry")
    smug = os.path.join(FACES, "smug.png")
    build("hero", "red", "Hero: indigo hair, cyan scarf, navy jacket", "#f6dcc8",
          dict(grey=True, mul=(0.36, 0.42, 0.72), val=0.62, add=(0.0, 0.01, 0.03)),
          [("hair", "Head", hero_hair, "#34388f"), ("streak", "Head", hero_streak, "#38d6ff"),
           ("scarf", "Torso", scarf, "#38d6ff"), ("scarftrim", "Torso", scarf_trim, "#0f4c75")], height=1.04,
          face=os.path.join(FACES, "happy.png"))
    build("stranger", "dad", "Stranger: black hoodie, hood up", "#e9cbb4", dict(grey=True, val=0.16, mul=(0.9, 0.85, 1.1)),
          [("hood", "Head", hood, "#0c0c12"), ("hoodtrim", "Head", hood_trim, "#6d28d9"),
           ("hoodcollar", "Torso", hood_collar, "#0c0c12")], height=1.08, face=smug)
    build("stranger_max", "dad", "Stranger with every power: gold crown, violet armour", "#e9cbb4",
          dict(grey=True, val=0.5, mul=(0.55, 0.25, 0.95)),
          [("maxhair", "Head", max_hair, "#5b21b6"), ("crown", "Head", crown, "#ffd740"),
           ("mantle", "Torso", mantle, "#ffd740"), ("gem", "Torso", mantle_gem, "#ff2b3d")], height=1.16,
          face=os.path.join(FACES, "goldglow.png"))


if __name__ == "__main__":
    main()

"""Make the 'shade' character solid black everywhere (body, face, hair).

Put this file in the project folder (next to make_video.py) and run:   python blacken_shade.py
It changes only assets/avatars_classic/shade. Run it again any time: it is safe.
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "assets", "avatars_classic", "shade")
if not os.path.isdir(D):
    raise SystemExit("cannot find " + D)

# 1) hair and other items: multiply their colour by black
jp = os.path.join(D, "avatar.json")
av = json.load(open(jp, encoding="utf8"))
n = 0
for acc in av.get("accessories", []):
    acc["tint"] = [0.0, 0.0, 0.0]
    n += 1
json.dump(av, open(jp, "w", encoding="utf8"))
print("tinted %d item(s) black in avatar.json" % n)

# 2) every picture file of the character: keep its shape (transparency), make all colour black
try:
    from PIL import Image
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
    from PIL import Image

for p in sorted(glob.glob(os.path.join(D, "*.png"))):
    im = Image.open(p).convert("RGBA")
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            a = px[x, y][3]
            px[x, y] = (0, 0, 0, a)
    im.save(p)
    print("made black:", os.path.basename(p))
print("done. Now redraw the scenes that show the shadow.")

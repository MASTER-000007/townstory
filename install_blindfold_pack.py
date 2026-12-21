"""Blindfold pack installer. Run from the project folder (where make_video.py is):  python install_blindfold_pack.py
Additive and safe to run twice: appends the Behemoth + ice props to bounce/render/proplib.py, their sizes to
bounce/core/propinfo.py, adds the set `blind_city`, the characters `ren` and `mo`, and a few picture words.
Voice, music, mix and settings are NOT touched."""
import json, os, shutil, subprocess, sys
ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = "# BLINDFOLD PACK (2026-12-19)"
SIZES = {"behemoth": (14, 12, 25), "behemoth_roar": (24, 12, 27), "behemoth_raise": (14, 12, 28),
         "behemoth_slam": (14, 14, 25), "behemoth_stomp": (14, 14, 25), "behemoth_ice": (14, 12, 28),
         "ice_block": (6, 5, 0.1), "ice_cluster": (13, 13, 0.1), "blind_flash": (9, 0.3, 0.1), "blind_ring": (6, 6, 0.1),
         "blind_dome": (2, 2, 2), "blind_crack": (9, 9, 0.1)}

def need(p):
    if not os.path.exists(p):
        sys.exit("I cannot find %s. Run this from the project folder (the one with make_video.py)." % p)

def main():
    pl = os.path.join(ROOT, "bounce", "render", "proplib.py")
    pi = os.path.join(ROOT, "bounce", "core", "propinfo.py")
    need(pl); need(pi)
    src = open(os.path.join(HERE, "bf_props.py"), encoding="utf8").read()
    t = open(pl, encoding="utf8").read()
    if MARK not in t:
        # the pack code needs build() to see the new BUILDERS: it only reads BUILDERS at call time, so appending is fine
        open(pl, "a", encoding="utf8").write("\n" + MARK + "\n" + src)
        print("proplib.py: monster + ice props added")
    else:
        print("proplib.py: already installed")
    t = open(pi, encoding="utf8").read()
    if MARK not in t:
        open(pi, "a", encoding="utf8").write("\n\n" + MARK + "\nPROPS.update({%s})\nfor _k, _v in {'ice_shards': dict(size=(13, 13, 0.1))}.items():\n    PROPS.setdefault(_k, _v)\nPROPS['cane'] = dict(size=(0.5, 0.3, 4.8), hand=True)\nPROPS['blindfold_cloth'] = dict(size=(0.5, 1.5, 0.3), hand=True)\nHAND.update({'cane', 'blindfold_cloth'})\n" % ", ".join(
            "%r: dict(size=%r)" % (k, v) for k, v in SIZES.items()))
        print("propinfo.py: sizes added")
    # set
    sl = os.path.join(ROOT, "bounce", "render", "setlib")
    os.makedirs(sl, exist_ok=True)
    for f in ("blind_city.py", "blind_city.json"):
        shutil.copy(os.path.join(HERE, f), os.path.join(sl, f))
    print("set blind_city installed")
    # picture words: lines that say ice / freeze / monster must see these props (adds to existing entries, or makes new ones)
    pw = os.path.join(ROOT, "bounce", "core", "picture_words.json")
    d = json.load(open(pw, encoding="utf8"))
    groups = [
        (["ice", "icy", "freeze", "freezes", "freezing", "frozen"],
         ["prop:ice block", "prop:ice shards", "prop:monster ice", "prop:ice_block", "prop:ice_cluster", "prop:behemoth_ice",
          "verb:freeze"]),
        (["monster", "monsters", "kaiju"],
         ["prop:monster", "prop:monster ice", "prop:behemoth", "prop:behemoth_stomp", "prop:behemoth_roar",
          "prop:behemoth_raise", "prop:behemoth_slam", "prop:behemoth_ice"]),
    ]
    n = 0
    for words, needs in groups:
        hit = [e for e in d["entries"] if set(words) & set(e["words"])]
        if not hit:
            d["entries"].append({"words": words, "need": needs}); n += 1
        for e in hit:
            for nd in needs:
                if nd not in e["need"]:
                    e["need"].append(nd); n += 1
    json.dump(d, open(pw, "w", encoding="utf8"), indent=1)
    print("picture words: %d changes" % n)
    # characters
    if os.path.abspath(HERE) != os.path.abspath(ROOT):
        shutil.copy(os.path.join(HERE, "make_ren.py"), os.path.join(ROOT, "make_ren.py"))
    subprocess.check_call([sys.executable, "make_ren.py"], cwd=ROOT)
    print("DONE: Blindfold pack installed.")

if __name__ == "__main__":
    main()

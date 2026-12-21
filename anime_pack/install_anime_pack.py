"""Anime Powers pack installer. Run from the project folder (where make_video.py is):  python install_anime_pack.py
Additive and safe to run twice: appends the props to bounce/render/proplib.py, their sizes to bounce/core/propinfo.py, copies the sets
power_plaza / prison_block / void_stage to bounce/render/setlib, adds picture words, and makes the characters hero, stranger,
stranger_max and the faces glow, void, redglow, goldglow. Voice, music, mix and settings are NOT touched."""
import json, os, shutil, subprocess, sys
ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = "# ANIME POWERS PACK (2026-12-20)"
SIZES = {"power_machine": (14, 14, 19), "power_machine_red": (14, 14, 19), "power_machine_dark": (14, 14, 19),
         "inf_dome": (10, 10, 0.1), "inf_bubble": (6.4, 6.4, 0.1), "blue_orb": (2, 2, 2), "rubber_arm": (26, 2, 2),
         "smoke_puff": (4, 4, 0.1), "town_car": (9, 4, 3.8), "burger_stand": (5, 3, 3.8), "space_rift": (3, 2, 7.4),
         "void_slash": (8, 1, 0.1), "alarm_light": (1, 1, 1), "lamp_panel": (6, 2, 0.4),
         "fx_flash_white": (9, 0.3, 0.1), "fx_flash_cyan": (9, 0.3, 0.1), "fx_flash_red": (9, 0.3, 0.1), "fx_flash_violet": (9, 0.3, 0.1),
         "fx_ring_cyan": (6, 6, 0.1), "fx_ring_red": (6, 6, 0.1), "fx_ring_violet": (6, 6, 0.1), "fx_ring_gold": (6, 6, 0.1),
         "orb_orange": (2, 2, 0.1), "orb_pink": (2, 2, 0.1), "orb_yellow": (2, 2, 0.1), "orb_green": (2, 2, 0.1),
         "orb_cyan": (2, 2, 0.1), "orb_violet": (2, 2, 0.1),
         "beam_cyan": (4, 4, 0.1), "beam_red": (4, 4, 0.1), "beam_violet": (4, 4, 0.1)}
WORDS = [  # (words, extra evidence that also satisfies them)
    (["gave", "give"], ["prop:blue_orb"]),   # an orb handed over stands in for "giving a power"
    (["machine", "machines"], ["prop:power_machine", "prop:power_machine_red", "prop:power_machine_dark", "prop:machine"]),
    (["barrier", "barriers", "shield"], ["prop:inf_dome", "prop:inf_bubble", "prop:barrier"]),
    (["clone", "clones"], ["prop:smoke_puff", "prop:clones"]),
    (["rubber", "stretches"], ["prop:rubber_arm"]),
    (["car", "cars"], ["prop:town_car"]),
    (["burger", "burgers"], ["prop:burger_stand", "held:burger", "prop:burger"]),
    (["blue"], ["prop:blue_orb", "prop:orb_cyan", "prop:fx_flash_cyan"]),
    (["prison", "jail"], ["set:prison_block"]),
]

def need(p):
    if not os.path.exists(p):
        sys.exit("I cannot find %s. Run this from the project folder (the one with make_video.py)." % p)

def main():
    pl = os.path.join(ROOT, "bounce", "render", "proplib.py")
    pi = os.path.join(ROOT, "bounce", "core", "propinfo.py")
    need(pl); need(pi)
    t = open(pl, encoding="utf8").read()
    if MARK not in t:
        open(pl, "a", encoding="utf8").write("\n" + MARK + "\n" + open(os.path.join(HERE, "anime_props.py"), encoding="utf8").read())
        print("proplib.py: anime props added")
    else:
        print("proplib.py: already installed")
    t = open(pi, encoding="utf8").read()
    if MARK not in t:
        open(pi, "a", encoding="utf8").write("\n\n" + MARK + "\nPROPS.update({%s})\nPROPS['burger'] = dict(size=(1.0, 1.0, 0.9), hand=True)\nHAND.add('burger')\n" % ", ".join(
            "%r: dict(size=%r)" % (k, v) for k, v in SIZES.items()))
        print("propinfo.py: sizes added")
    sl = os.path.join(ROOT, "bounce", "render", "setlib")
    os.makedirs(sl, exist_ok=True)
    for f in ("power_plaza.py", "power_plaza.json", "prison_block.py", "prison_block.json", "void_stage.py", "void_stage.json"):
        shutil.copy(os.path.join(HERE, f), os.path.join(sl, f))
    print("sets power_plaza, prison_block, void_stage installed")
    pw = os.path.join(ROOT, "bounce", "core", "picture_words.json")
    d = json.load(open(pw, encoding="utf8"))
    n = 0
    for words, needs in WORDS:
        hit = [e for e in d["entries"] if set(words) & set(e["words"])]
        if not hit:
            d["entries"].append({"words": words, "need": needs}); n += 1
        for e in hit:
            for nd in needs:
                if nd not in e["need"]:
                    e["need"].append(nd); n += 1
    json.dump(d, open(pw, "w", encoding="utf8"), indent=1)
    print("picture words: %d changes" % n)
    if os.path.abspath(HERE) != os.path.abspath(ROOT):
        shutil.copy(os.path.join(HERE, "make_anime_cast.py"), os.path.join(ROOT, "make_anime_cast.py"))
    subprocess.check_call([sys.executable, "make_anime_cast.py"], cwd=ROOT)
    print("DONE: Anime Powers pack installed.")

if __name__ == "__main__":
    main()

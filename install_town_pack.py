"""Town Pack installer ("Nobody Says Goodbye", 2026-12-18). Run ONCE from the project folder:  python install_town_pack.py
Safe to run again. It adds (never replaces): the town gate / wall / mayor office / seaside sets, 2 new props
(postcard, gate_key), picture words for them, and a sea sound. Season 2 and Town Hall files are kept."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MARK = "# --- town pack hook"


def append_once(path, text):
    s = open(path, encoding="utf8").read()
    if MARK in s:
        print("already hooked:", os.path.relpath(path, ROOT))
        return
    with open(path, "a", encoding="utf8") as f:
        f.write("\n" + MARK + "\n" + text)
    print("hooked:", os.path.relpath(path, ROOT))


append_once(os.path.join(ROOT, "bounce", "render", "proplib.py"),
            "try:\n    import proplib_town\n    proplib_town.register(sys.modules[__name__])\nexcept ImportError:\n    pass\n")
pi = os.path.join(ROOT, "bounce", "core", "propinfo.py")
append_once(pi, "try:\n    import propinfo_town as _pt\n    PROPS.update(_pt.PROPS_TOWN)\n"
                "    HAND.update(k for k, v in _pt.PROPS_TOWN.items() if v.get('hand'))\n"
                "    SEATS.update(_pt.SEATS_TOWN)\n    SURFACES.update(_pt.SURFACES_TOWN)\nexcept ImportError:\n    pass\n")
# proplib.py needs `sys`
pl = os.path.join(ROOT, "bounce", "render", "proplib.py")
s = open(pl, encoding="utf8").read()
if "\nimport sys\n" not in s:
    s = s.replace("import math\n", "import math\nimport sys\n", 1)
    open(pl, "w", encoding="utf8").write(s)

# picture words: the line may name these only if the beat shows them
pw = os.path.join(ROOT, "bounce", "core", "picture_words.json")
d = json.load(open(pw, encoding="utf8"))
E_ = d["entries"]
GATE = ["set:town_gate", "set:town_gate_open"]


def extend(word, need):
    for e in E_:
        if word in e["words"]:
            for n in need:
                if n not in e["need"]:
                    e["need"].append(n)
            return True
    return False


def add(words, need):
    if not any(set(words) & set(e["words"]) for e in E_):
        E_.append({"words": words, "need": need})
    else:
        for w in words:
            extend(w, need)


extend("gate", GATE)
extend("gates", GATE)
extend("wall", GATE)
extend("walls", GATE)
extend("desk", ["set:mayor_office", "set:mayor_office_cards"])
extend("sand", ["set:seaside", "set:town_gate_open"])
add(["sea", "ocean", "beach", "shore", "sunset"], ["set:seaside", "set:town_gate_open", "held:postcard"])
add(["postcard", "postcards"], ["held:postcard", "prop:postcards", "prop:postcard_stack", "set:mayor_office_cards"])
add(["office", "study"], ["set:mayor_office", "set:mayor_office_cards"])
add(["drawer"], ["set:mayor_office_cards", "set:mayor_office"])
add(["lighthouse"], ["set:seaside", "set:town_gate_open"])
add(["chain", "chains", "padlock", "locked"], ["set:town_gate"])
json.dump(d, open(pw, "w", encoding="utf8"), indent=1)
print("picture words updated")
print("Town Pack installed.")

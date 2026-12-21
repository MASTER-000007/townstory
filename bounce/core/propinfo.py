"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # season 2 (2026-12-16): treasure, powers, space, ice, fire
    "treasure_chest": dict(size=(3.2, 2.0, 2.2)),
    "crystal":      dict(size=(2.4, 2.4, 5.0)),
    "portal":       dict(size=(7.4, 1.2, 8.0)),
    "crown":        dict(size=(1.2, 1.2, 0.8), hand=True),
    "trophy":       dict(size=(0.9, 0.9, 1.6), hand=True),
    "sword":        dict(size=(0.5, 3.4, 0.2), hand=True),
    "wand":         dict(size=(0.5, 1.9, 0.5), hand=True),
    "magic_book":   dict(size=(1.2, 0.35, 1.6), hand=True),
    "rocket":       dict(size=(3.0, 3.0, 11.0)),
    "ufo":          dict(size=(6.0, 6.0, 2.8)),
    "ice_shards":   dict(size=(4.6, 3.4, 6.0)),
    "campfire":     dict(size=(2.6, 2.6, 3.0)),
    "gift_box":     dict(size=(1.1, 1.1, 1.1), hand=True),
    "bolt":         dict(size=(2.2, 0.5, 14.0)),
    "meteor":       dict(size=(4.4, 4.4, 8.0)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z

# --- town pack hook
try:
    import propinfo_town as _pt
    PROPS.update(_pt.PROPS_TOWN)
    HAND.update(k for k, v in _pt.PROPS_TOWN.items() if v.get('hand'))
    SEATS.update(_pt.SEATS_TOWN)
    SURFACES.update(_pt.SURFACES_TOWN)
except ImportError:
    pass


# BLINDFOLD PACK (2026-12-19)
PROPS.update({'behemoth': dict(size=(14, 12, 25)), 'behemoth_roar': dict(size=(24, 12, 27)), 'behemoth_raise': dict(size=(14, 12, 28)), 'behemoth_slam': dict(size=(14, 14, 25)), 'behemoth_stomp': dict(size=(14, 14, 25)), 'behemoth_ice': dict(size=(14, 12, 28)), 'ice_block': dict(size=(6, 5, 0.1)), 'ice_cluster': dict(size=(13, 13, 0.1)), 'blind_flash': dict(size=(9, 0.3, 0.1)), 'blind_ring': dict(size=(6, 6, 0.1)), 'blind_dome': dict(size=(2, 2, 2)), 'blind_crack': dict(size=(9, 9, 0.1))})
for _k, _v in {'ice_shards': dict(size=(13, 13, 0.1))}.items():
    PROPS.setdefault(_k, _v)
PROPS['cane'] = dict(size=(0.5, 0.3, 4.8), hand=True)
PROPS['blindfold_cloth'] = dict(size=(0.5, 1.5, 0.3), hand=True)
HAND.update({'cane', 'blindfold_cloth'})


# ANIME POWERS PACK (2026-12-20)
PROPS.update({'power_machine': dict(size=(14, 14, 19)), 'power_machine_red': dict(size=(14, 14, 19)), 'power_machine_dark': dict(size=(14, 14, 19)), 'inf_dome': dict(size=(10, 10, 0.1)), 'inf_bubble': dict(size=(6.4, 6.4, 0.1)), 'blue_orb': dict(size=(2, 2, 2)), 'rubber_arm': dict(size=(26, 2, 2)), 'smoke_puff': dict(size=(4, 4, 0.1)), 'town_car': dict(size=(9, 4, 3.8)), 'burger_stand': dict(size=(5, 3, 3.8)), 'space_rift': dict(size=(3, 2, 7.4)), 'void_slash': dict(size=(8, 1, 0.1)), 'alarm_light': dict(size=(1, 1, 1)), 'lamp_panel': dict(size=(6, 2, 0.4)), 'fx_flash_white': dict(size=(9, 0.3, 0.1)), 'fx_flash_cyan': dict(size=(9, 0.3, 0.1)), 'fx_flash_red': dict(size=(9, 0.3, 0.1)), 'fx_flash_violet': dict(size=(9, 0.3, 0.1)), 'fx_ring_cyan': dict(size=(6, 6, 0.1)), 'fx_ring_red': dict(size=(6, 6, 0.1)), 'fx_ring_violet': dict(size=(6, 6, 0.1)), 'fx_ring_gold': dict(size=(6, 6, 0.1)), 'orb_orange': dict(size=(2, 2, 0.1)), 'orb_pink': dict(size=(2, 2, 0.1)), 'orb_yellow': dict(size=(2, 2, 0.1)), 'orb_green': dict(size=(2, 2, 0.1)), 'orb_cyan': dict(size=(2, 2, 0.1)), 'orb_violet': dict(size=(2, 2, 0.1)), 'beam_cyan': dict(size=(4, 4, 0.1)), 'beam_red': dict(size=(4, 4, 0.1)), 'beam_violet': dict(size=(4, 4, 0.1))})
PROPS['burger'] = dict(size=(1.0, 1.0, 0.9), hand=True)
HAND.add('burger')

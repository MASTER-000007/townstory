"""Town Pack prop metadata (appended into propinfo by install_town_pack.py)."""
PROPS_TOWN = {
    "postcard":       dict(size=(1.6, 0.05, 1.1), hand=True),
    "postcard_stack": dict(size=(1.7, 1.2, 0.5)),
    "gate_key":       dict(size=(0.6, 0.2, 2.2), hand=True),
    # power props (The Untouchable)
    "force_field":  dict(size=(7.4, 7.4, 0.25)),   # see-through: a flat size so the shot checker never counts it as a blocker
    "impact_flash": dict(size=(1.0, 1.0, 0.25)),
    "shock_ring":   dict(size=(6.0, 6.0, 0.25)),
    "crack_decal":  dict(size=(9.0, 9.0, 0.1)),
    "rubble":       dict(size=(5.0, 4.0, 0.25)),
    "kaiju":        dict(size=(13.0, 8.0, 19.0)),
    "kaiju_raise":  dict(size=(13.0, 8.0, 20.0)),
    "kaiju_slam":   dict(size=(13.0, 12.0, 19.0)),
    "kaiju_stomp":  dict(size=(13.0, 8.0, 19.0)),
}
SEATS_TOWN = {}
SURFACES_TOWN = {}

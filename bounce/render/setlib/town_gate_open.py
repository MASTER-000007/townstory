"""town_gate_open: walled town gate (Town Pack). Built by town_kit."""
import town_kit


def build(rng, lk):
    town_kit.build_gate(rng, lk, open_view=True)

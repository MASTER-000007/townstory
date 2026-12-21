"""town_gate: walled town gate (Town Pack). Built by town_kit."""
import town_kit


def build(rng, lk):
    town_kit.build_gate(rng, lk, open_view=False)

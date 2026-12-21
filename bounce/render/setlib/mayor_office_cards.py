"""mayor_office_cards: the mayor's study with the drawer open and postcards spilled everywhere (Town Pack)."""
import town_kit


def build(rng, lk):
    town_kit.build_office(rng, lk, cards=True)

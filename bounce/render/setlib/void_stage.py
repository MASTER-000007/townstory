"""void_stage: pure black space for end cards (saved set). Floor and walls are flat black; use floating `signs` and glowing props."""
import sets as S
from sets import Batch, mat


def build(rng, lk):
    black = mat("vs_black", "#000000", 1.0, 0.0, 0.0)
    B = Batch("vs_box")
    B.box((0, 0, 0), (900, 900, 900), black)
    B.build(shadows=False)

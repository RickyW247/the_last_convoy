"""Prints the _REFERENCE_HEIGHTS table of ui/vehicle_rendering.py, measured from the vehicle PNGs.

Run from the project folder when a vehicle PNG changes or a vehicle is added, then paste the output over the
_REFERENCE_HEIGHTS table in ui/vehicle_rendering.py:

    python tools/dump_reference_heights.py

Each height is the PNG's height divided by ART_BLOCK["vehicle"], in art pixels at size factor 1.0. A vehicle whose PNG
cannot be loaded is left out of the table (the game then measures it at launch instead)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pygame                                                              # noqa: E402

pygame.display.init()
pygame.display.set_mode((1, 1))   # convert_alpha (used when loading the PNGs) needs a display

from data.vehicle_data import VEHICLE_LOOKS                                     # noqa: E402
from ui.pixel_art import ART_BLOCK                                         # noqa: E402
from ui.vehicle_rendering import get_vehicle_source                        # noqa: E402

print("_REFERENCE_HEIGHTS = {")
for name in VEHICLE_LOOKS:
    source = get_vehicle_source(name)
    if source is not None:
        print(f"    {name!r}: {max(1, round(source.get_height() / ART_BLOCK['vehicle']))},")
print("}")

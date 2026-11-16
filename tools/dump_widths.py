"""Prints the _REFERENCE_WIDTHS table of ui/vehicle_rendering.py, measured from the vehicle PNGs.

Run from the project folder when a vehicle PNG changes, a vehicle or trailer is added, or ART_BLOCK["vehicle"],
VEHICLE_SCENE_SIZE, TRAILER_SCENE_SIZE or SPRITE_BLOCK changes, then paste the output over the _REFERENCE_WIDTHS table in
ui/vehicle_rendering.py:

    python tools/dump_widths.py

    python tools/dump_widths.py --check     (compares the table in the game with the PNGs and lists every difference)

Each width is the width in art pixels of the sprite get_vehicle_sprite returns, which is what the convoy screen lays
the convoy out with (the vehicle's size factor, SPRITE_BLOCK and the trailers are therefore included). A sprite whose PNG
cannot be loaded is left out of the table (the game then measures it at launch instead)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pygame                                                              # noqa: E402

pygame.display.init()
pygame.display.set_mode((1, 1))   # convert_alpha (used when loading the PNGs) needs a display

from ui import vehicle_rendering                                           # noqa: E402
from ui.vehicle_rendering import _SPRITE_FILES, get_vehicle_sprite, get_vehicle_source   # noqa: E402

measured = {}
for name in _SPRITE_FILES:   # every vehicle type, the Semi-Truck's trailer picture and the towed trailers
    if get_vehicle_source(name) is not None:
        measured[name] = get_vehicle_sprite(name).get_width()

if "--check" in sys.argv[1:]:
    table = vehicle_rendering._REFERENCE_WIDTHS
    problems = [f"{name!r}: table {table.get(name)}, PNG {width}" for name, width in measured.items()
                if table.get(name) != width]
    problems += [f"{name!r}: in the table but not a sprite that loads" for name in table if name not in measured]
    print("\n".join(problems) if problems else f"_REFERENCE_WIDTHS is up to date ({len(measured)} sprites).")
    sys.exit(1 if problems else 0)

print("_REFERENCE_WIDTHS = {")
for name, width in measured.items():
    print(f"    {name!r}: {width},")
print("}")

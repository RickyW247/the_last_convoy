"""Check that ui/vehicle_rendering.art_rig_size gives the same sizes as the pixelated sprites it replaces in the convoy scene.

Run from the project folder:   python tools/check_art_sizes.py

For every vehicle type (alone, with each trailer, and with every upgrade overlay that has a layout for it) it compares
art_rig_size(...) with the size of get_rig_sprite(...). The width must match exactly. The height may be up to one art pixel
larger, because the sprite trims a transparent bottom row that only appears after shrinking; a bigger difference, or any
width difference, is listed and the exit code is 1. It builds every sprite once, so it takes a while: this is the slow
work the convoy scene no longer does.
"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")   # no window is needed
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402

pygame.init()
pygame.display.set_mode((1, 1))   # convert_alpha() needs a display

from ui.vehicle_rendering import art_rig_size, get_rig_sprite  # noqa: E402
from data.upgrade_data import TRAILER_SCENE_SIZE  # noqa: E402
from data.upgrade_overlays import OVERLAY_LAYOUTS  # noqa: E402
from data.vehicle_data import VEHICLE_LOOKS  # noqa: E402


def main():
    trailers = [None] + list(TRAILER_SCENE_SIZE)
    problems, checked, height_diffs = [], 0, 0
    for look in VEHICLE_LOOKS:
        overlay_sets = [()] + [(name,) for name, layouts in OVERLAY_LAYOUTS.items() if look in layouts]
        for overlays in overlay_sets:
            for trailer in trailers:
                if trailer == look:
                    continue
                new = art_rig_size(look, trailer, overlays)
                sprite = get_rig_sprite(look, trailer, False, overlays)
                old = sprite.get_size()
                checked += 1
                if new is None:
                    problems.append(f"{look} + {trailer} {overlays}: art_rig_size is None (PNG missing?)")
                    continue
                dw, dh = new[0] - old[0], new[1] - old[1]
                if dh:
                    height_diffs += 1
                if dw != 0 or not 0 <= dh <= 1:
                    problems.append(f"{look} + {trailer} {overlays}: sprite {old}, art_rig_size {new}")
    print(f"{checked} combinations checked; {height_diffs} are one row taller than the trimmed sprite (expected).")
    for line in problems:
        print("PROBLEM:", line)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

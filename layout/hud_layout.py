"""The HUD's layout (no pygame): the identity block on the left and a tidy grid of stat cells beside it.

The grid is HUD_COLS columns by 2 rows. Every cell is a label line with a bar under it; the cargo cell is two columns
wide because it holds three supplies in one shared bar and their numbers. Row 1 is the state of the convoy, row 2 is
what it carries:

    FUEL           CONVOY HP        HORDE (+ its danger state)
    CARGO (two columns, food / water / scrap in one bar)       SURVIVORS (seats)

The player's background icon (a square button that opens the background screen) sits beside the MENU button. Where
depends on the room: if the icon can be (nearly) as tall as the HUD, placed LEFT of MENU, without the stat labels having
to shrink (the cells then all get narrower by the same amount, so the bars stay one consistent length), it goes there
("side"; the icon is trimmed by a few pixels when that is what keeps the labels at their size). Otherwise it is a smaller square UNDER the MENU button ("under"; the grid is not touched), and when even that
does not fit there is no icon button at all ("background" is None; the B key still works).
"""
import textscale
from layout_sizes import element_size, layout_size   # pygame-free, so this module stays pygame-free
from textscale import tpx

HUD_COLS = 3

ICON_GAP = layout_size("hud.icon_gap")                    # between the icon and the stat grid / the MENU button
ICON_PAD = layout_size("hud.icon_pad")                    # the "left" icon keeps this much (text-scaled) from the top and bottom of the HUD
ICON_SIDE_MIN = layout_size("hud.icon_side_min")              # smallest "left" icon (text-scaled px)
ICON_SIDE_MIN_SHARE = layout_size("hud.icon_side_min_share")      # ... and it must still be this share of the full HUD height, else the icon goes under MENU
ICON_UNDER_MIN = layout_size("hud.icon_under_min")             # smallest "under" icon (text-scaled px)
WIDEST_LABEL = "HORDE 999 km APPROACHING"   # the widest label the HUD can show in one cell (ui/hud_ui.py _worst_values)
LABEL_BASE = 17                 # the label size with the system font only (no pixel font). With the pixel font the labels use the
                                # element "hud.label" in layout_sizes.py, and the icon check below reads the same element.
CELL_GAP = 10                   # between neighbouring cells

# name -> (column, row, columns spanned); the order is also the order the cells are drawn in.
HUD_CELLS = {
    "fuel": (0, 0, 1),
    "convoy": (1, 0, 1),
    "horde": (2, 0, 1),
    "cargo": (0, 1, 2),
    "survivors": (2, 1, 1),
}


def stats_min_h(k):
    """The least HUD height (px, already multiplied by k) that holds the two rows of stat cells: the space above the first row,
    the row pitch, the second row's label-to-bar gap and bar, and the space kept under it. calculate_layout() never makes the
    HUD shorter than this, whatever hud.min_h / hud.max_h say."""
    return (tpx(layout_size("hud.stats_top_pad"), k) + tpx(layout_size("hud.row_pitch"), k)
            + tpx(layout_size("hud.bar_gap"), k) + tpx(layout_size("hud.bar_h"), k)
            + tpx(layout_size("hud.stats_bottom_pad"), k))


def _label_glyph_w(width, height):
    """About how wide one character of the HUD's label font is: the pixel font's size for the element "hud.label" with the
    current text-size setting (the font ui/hud_ui.py draws the labels in), or the scaled LABEL_BASE with the system font."""
    if textscale.USE_PIXEL_FONT:
        return element_size("hud.label")   # the pixel font is 1 em wide per character
    px = int(round(LABEL_BASE * textscale.text_k(width, height)))   # the system font's label size at this text-size setting
    return int(px * 0.62) + 1                # a monospace font is about 0.55 - 0.6 em wide


def _background_icon(layout, hud, start_x, k):
    """(rect, mode) of the background icon button: ("left") between the identity block and the stat grid, as tall as the
    HUD, when the labels would still keep their size; else ("under") under MENU; else (None, None). `start_x` is where
    the grid would start without the icon. See the module docstring."""
    hx, hy, hw, hh = hud
    mx, my, mw, mh = (int(round(v)) for v in layout["menu"])
    gap = tpx(ICON_GAP, k)   # scaled once, used by both branches
    pad = tpx(ICON_PAD, k)

    # "left": the largest square (up to the HUD's height) that leaves every stat cell wide enough for the widest label.
    # The grid then starts after the icon and ends where it did (just before MENU).
    full = hh - 2 * pad
    needed_col = len(WIDEST_LABEL) * _label_glyph_w(layout["width"], layout["height"]) + CELL_GAP + 0.5
    side = min(full, int((mx - 8) - gap - start_x - HUD_COLS * needed_col))
    if side >= max(tpx(ICON_SIDE_MIN, k), int(full * ICON_SIDE_MIN_SHARE)):
        return (start_x, hy + (hh - side) // 2, side, side), "left"

    top = my + mh + gap
    side = min(mw, hy + hh - pad - top)
    if side >= tpx(ICON_UNDER_MIN, k):
        return (mx + (mw - side) // 2, top, side, side), "under"
    return None, None


def hud_layout(layout):
    """Rectangles inside the HUD of a calculate_layout() result, all (x, y, width, height) tuples:

      "identity"  the title / location / day block on the left,
      "background" the background icon button (a square) or None, and "background_mode": "left", "under" or None,
      "cells"     {name: {"rect": the whole cell, "label": the label line, "bar": the bar}} for every HUD_CELLS name,
      "leaves"    [(name, rect)] that must lie inside the window and not overlap (for the layout tests),
      "inside"    [(name, child, parent)] that must lie inside the HUD panel.
    """
    hx, hy, hw, hh = layout["hud"]
    mx = layout["menu"][0]
    margin, k = layout["margin"], layout["k"]

    x = hx + margin
    start_x = max(x + tpx(190, k), hx + int(hw * 0.25))   # the end of the identity block
    icon, icon_mode = _background_icon(layout, tuple(int(round(v)) for v in layout["hud"]), start_x, k)
    # "left": the icon fills the end of the identity block's column and the grid starts after it. The MENU button sits to
    # the right of the grid either way.
    grid_x = icon[0] + icon[2] + tpx(ICON_GAP, k) if icon_mode == "left" else start_x
    right = mx - 8
    col_w = max(1, right - grid_x) / HUD_COLS
    gap = CELL_GAP

    label_h, bar_gap, bar_h = tpx(layout_size("hud.label_h"), k), tpx(layout_size("hud.bar_gap"), k), tpx(layout_size("hud.bar_h"), k)
    row_pitch = tpx(layout_size("hud.row_pitch"), k)
    top = hy + tpx(layout_size("hud.stats_top_pad"), k)

    cells = {}
    for name, (col, row, span) in HUD_CELLS.items():
        cx = int(grid_x + col * col_w)
        cy = top + row * row_pitch
        cw = max(20, int((col + span) * col_w - col * col_w - gap))
        cells[name] = {
            "rect": (cx, cy, cw, bar_gap + bar_h),
            "label": (cx, cy, cw, label_h),
            "bar": (cx, cy + bar_gap, cw, bar_h),
        }

    identity = (x, hy + tpx(6, k), max(40, start_x - x - 10), max(1, int(hh) - tpx(12, k)))

    leaves = [("hud_identity", identity)] + [(f"hud_{name}", c["rect"]) for name, c in cells.items()]
    if icon is not None:
        leaves.append(("hud_background", icon))
    inside = [(name, rect, tuple(layout["hud"])) for name, rect in leaves]
    return {"identity": identity, "cells": cells, "background": icon, "background_mode": icon_mode,
            "leaves": leaves, "inside": inside}

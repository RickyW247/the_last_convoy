"""Layout of the background screen (shown after the lore screen). It reuses the lore screen's panel, heading, hint and
BACK / CONTINUE buttons (CONTINUE opens the difficulty screen, whose START GAME begins the run), and divides the lore text area into a grid of background cards plus a details box.
The details box holds the text on the left and the background's icon (a square) on the right, and the placeholder note
in a row of its own along the bottom.

background_info_layout is the read-only version shown during a run (the HUD's background icon button, or the B key): the
shared frame (HUD above, one panel with a header, the details box as the body and a button row with BACK), with the same
details box, with the icon the same size as on the selection screen (the same ICON_SHARE / ICON_MAX limits)."""
from background_data import PLACEHOLDER_NOTE
from layout_sizes import layout_size
from .title_layout import lore_layout
from .frame_layout import screen_frame
from .geometry_layout import LINE_H, buttons_in_row, clamp, layout_cache
from textscale import text_k, tpx

COLUMNS = 3

# Icon in the details box (sizes are text-scaled pixels, see textscale.tpx). The icon is as large as the box allows, but never
# wider than ICON_SHARE of the box's inner width, never larger than ICON_MAX, and it never squeezes the text column below
# TEXT_MIN. When what is left is smaller than ICON_MIN the icon is dropped and the text gets the full width.
ICON_SHARE = layout_size("background.icon_share")   # layout_sizes.SIZES
ICON_MAX = layout_size("background.icon_max")
ICON_MIN = 56
TEXT_MIN = 240
ICON_GAP = 12
DETAIL_PAD = layout_size("background.detail_pad")
INFO_BACK_W = 150   # the read-only screen's BACK button (text-scaled px)


def _detail_split(box, k, share=ICON_SHARE, icon_max=ICON_MAX):
    """Inside the details box: the text column (left) and the icon (right, top-aligned with the text), as a dict with
    "note" (the placeholder note's row or None), "icon" (a square or None), "pad" and "detail_text"."""
    x, y, w, h = box
    pad = tpx(DETAIL_PAD, k)
    ix, iy = x + pad, y + pad
    iw, ih = max(1, w - 2 * pad), max(1, h - 2 * pad)
    # The placeholder note (if there is one) gets its own full-width row at the bottom, so neither the text nor the icon covers it.
    note_h = tpx(LINE_H, k) if PLACEHOLDER_NOTE else 0
    note = (ix, iy + ih - note_h, iw, note_h) if note_h else None
    ih = max(1, ih - note_h - (tpx(4, k) if note_h else 0))
    side = min(ih, int(iw * share), tpx(icon_max, k), iw - tpx(ICON_GAP, k) - tpx(TEXT_MIN, k))
    if side >= tpx(ICON_MIN, k):
        icon = (ix + iw - side, iy, side, side)
        text_w = iw - side - tpx(ICON_GAP, k)
    else:
        icon = None
        text_w = iw
    return {"note": note, "icon": icon, "pad": pad, "detail_text": (ix, iy, text_w, ih)}


@layout_cache(16)
def background_layout(width, height, count=6):
    g = dict(lore_layout(width, height))
    k = text_k(width, height)
    x, y, w, h = g["text"]
    gap = tpx(8, k)
    rows = -(-count // COLUMNS)
    card_h = max(tpx(34, k), min(tpx(layout_size("background.card_max_h"), k), int(h * 0.12)))   # a 16 px name fits; the cards grow with a tall window
    card_w = (w - gap * (COLUMNS - 1)) // COLUMNS
    cards = []
    for i in range(count):
        r, c = divmod(i, COLUMNS)
        cards.append((x + c * (card_w + gap), y + r * (card_h + gap), card_w, card_h))
    top = y + rows * (card_h + gap)
    g["cards"] = cards
    g["detail"] = (x, top, w, max(1, y + h - top))
    g["k"] = k

    g.update(_detail_split(g["detail"], k))
    return g


@layout_cache(16)
def background_info_layout(width, height):
    """The read-only background screen of a run: "panel", "header" (the heading), "detail" (the details box, the whole
    body) with "icon", "detail_text", "pad" and "note" in it (see _detail_split), "back" (the BACK button, bottom right)
    and "k". Plus the lists the layout tests read ("leaves", "inside")."""
    f = screen_frame(width, height)
    k = f["k"]
    g = {"size": f["size"], "k": k, "hud": f["hud"], "panel": f["panel"], "header": f["header"], "pad": f["pad"]}
    row = f["button_row"]
    _left, right = buttons_in_row(row, [], [clamp(tpx(INFO_BACK_W, k), 1, row[2])], f["pad"])
    g["back"] = right[0]
    g["detail"] = f["body"]
    g.update(_detail_split(f["body"], k))   # the same icon size limits as the selection screen
    g["leaves"] = [("header", g["header"]), ("detail", g["detail"]), ("back", g["back"])]
    g["inside"] = [("detail_text", g["detail_text"], g["detail"])] + (
        [("icon", g["icon"], g["detail"])] if g["icon"] else [])
    return g

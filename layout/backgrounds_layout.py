"""Layout of the background screen (shown after the lore screen). It reuses the lore screen's panel, heading, hint and
BACK / CONTINUE buttons (CONTINUE opens the difficulty screen, whose START GAME begins the run), and divides the lore text area into a grid of background cards plus a details box.
The details box holds the text on the left and the background's icon (a square) on the right, and the placeholder note
in a row of its own along the bottom.

background_info_layout is the read-only version shown during a run (the HUD's background icon button, or the B key): the
shared frame (HUD above, one panel with a header, the details box as the body and a button row with BACK), with the same
details box, with the icon the same size as on the selection screen (the same ICON_SHARE / ICON_MAX limits).

WIDE, SHORT WINDOWS: normally the six cards sit in a grid above the details box. When the text area is at least COLUMN_MIN_RATIO
times wider than it is tall (the shape matters, not the height alone), the cards become one column on the left (each card shows its
background's icon at its left, see Button.icon) that fills the height of the text area and the details box takes the rest of the width, full height ("cards_column" is True then). The column is
only used when its cards stay at least COLUMN_CARD_MIN_H high and the box stays at least COLUMN_DETAIL_MIN_W wide; otherwise the
grid stays. The cards keep their list
order, so the keyboard focus (Tab / arrows walk the list) needs no change."""
from data.background_data import PLACEHOLDER_NOTE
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
COLUMN_MIN_RATIO = layout_size("background.column_min_ratio")   # text area width / height at which the cards switch to a column
COLUMN_W = layout_size("background.column_w")               # the card column's width (at most COLUMN_MAX_SHARE of the text area)
COLUMN_MAX_SHARE = 0.3
COLUMN_CARD_MIN_H = 28      # the column is not used when its cards would be shorter than this
COLUMN_DETAIL_MIN_W = 400   # ... or when the details box beside it would be narrower than this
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
    g["cards_column"] = False
    g["k"] = k

    # A wide, short window (by the shape of the text area, whatever the text size): the cards go into a column on the left and
    # the details box gets the full height beside it.
    if w >= h * COLUMN_MIN_RATIO:
        column_card_h = min((h - gap * (count - 1)) // count, tpx(layout_size("background.card_max_h"), k))
        column_w = min(tpx(COLUMN_W, k) + column_card_h, int(w * COLUMN_MAX_SHARE))   # + the icon at each card's left (about one card height)
        detail_w = w - column_w - gap
        if column_card_h >= tpx(COLUMN_CARD_MIN_H, k) and detail_w >= tpx(COLUMN_DETAIL_MIN_W, k):
            g["cards"] = [(x, y + i * (column_card_h + gap), column_w, column_card_h) for i in range(count)]
            g["detail"] = (x + column_w + gap, y, detail_w, h)
            g["cards_column"] = True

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

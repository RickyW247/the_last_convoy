"""Layout of the vehicle upgrade screen: the table of upgrades, the vehicle card and the buttons (no pygame).

Imported from its own module (layout/__init__.py is not edited for it), like layout/popups.py.

A vehicle can have more upgrades than fit the table (small windows, larger text): the table then shows one page of
`per_page` rows with a "PREV  Page 1 / 2  NEXT" row under it, the same way the vehicles screen pages its table.

In a narrow, tall window ("card_stacked" is True) the vehicle card is not squeezed in beside the table: it is a full-width
block between the heading and the table (the picture on the left, the vehicle's name and the upgrade's text on the right) and
the table is as wide as the panel, the same as the vehicles screen. The table then pages with the room that is left under it.
"""
from layout_sizes import layout_size

from .frame_layout import screen_frame
from .geometry_layout import (LINE_H, buttons_in_row, clamp, fraction_columns, layout_cache, rect_bottom,
                       tpx, label_width)

MIN_ROW_H, MAX_ROW_H = layout_size("upgrade.row_min_h"), layout_size("upgrade.row_max_h")   # a row holds two lines of the larger font (2 x LINE_H + padding): the name and effect may wrap
MIN_PAGE_ROWS = 4         # a paged table shows at least this many upgrades per page
PAGER_H = layout_size("upgrade.pager_h")              # height of the "PREV  Page 1 / 2  NEXT" row under a paged table (scaled by k)
PAGER_BTN_W = layout_size("upgrade.pager_btn_w")          # width of its PREV / NEXT buttons (scaled by k)
# Column widths of the upgrade table as fractions of the table width: UPGRADE, EFFECT, COST (also the INSTALLED mark).
_COLUMNS = (0.31, 0.44, 0.25)
CELL_PAD = 4
STATUS_LINE_H = layout_size("upgrade.status_line_h")       # height of each of the two status lines under the table (scaled by k); they use the larger font
CARD_LINE_H = layout_size("upgrade.card_line_h")         # height of one line of the card's text (scaled by k): description, stat changes, PREVIEW
PICTURE_MIN_H = layout_size("upgrade.picture_min_h")       # the vehicle picture box of the card is never shorter than this (the text below is cut first)

PICTURE_ASPECT = layout_size("card.picture_aspect")   # the picture box is at most this many times the card's inner width tall (shared with the vehicles screen)

# Narrow, tall windows: the card is a full-width block above the table (the same rule as the vehicles screen).
STACKED_CARD_MAX_W = layout_size("card.stacked_max_w")             # the inner panel is narrower than this ...
STACKED_CARD_MIN_ASPECT = layout_size("card.stacked_min_aspect")   # ... and the window is at least this many times as tall as it is wide
STACKED_PICTURE_SHARE = layout_size("upgrade.stacked_picture_share")   # the share of the card's inner width taken by the picture column
STACKED_CARD_H = layout_size("upgrade.stacked_card_h")           # the height the stacked card would like (scaled by k) ...
STACKED_CARD_MIN_H = layout_size("upgrade.stacked_card_min_h")   # ... and the least it may have (scaled by k); below that the card stays beside the table


def upgrade_card_layout(card, k=1.0, stacked=False):
    """Inside the card: the vehicle's name, its picture and the text under it (description, then the stat changes).
    With `stacked` (the full-width card of a narrow window, upgrade_layout()["card_stacked"]) the picture is a column on the
    left and the name and the text are a column on the right. Same keys either way."""
    x, y, w, h = card
    p, lh = tpx(8, k), tpx(CARD_LINE_H, k)
    if stacked:
        iw = max(0, w - 2 * p)
        left_w = int(iw * STACKED_PICTURE_SHARE)
        right_w = max(0, iw - left_w - p)
        rx = x + p + left_w + p
        name = (rx, y + p, right_w, tpx(22, k))
        picture = (x + p, y + p, left_w, max(0, h - 2 * p))
        text_top = rect_bottom(name) + 4
        text = (rx, text_top, right_w, max(0, y + h - p - text_top))
        return {"name": name, "picture": picture, "text": text, "line_h": lh}
    ix, iw = x + p, max(0, w - 2 * p)
    name = (ix, y + p, iw, tpx(22, k))
    top = rect_bottom(name) + 4
    bottom = y + h - p
    room = max(0, bottom - top)
    # Half the room, but never taller than the sprite needs (the picture is width-limited, so a taller box is only empty sky):
    # the same cap as the vehicles screen's card (PICTURE_ASPECT times the card's inner width).
    tallest = min(int(iw * PICTURE_ASPECT), tpx(layout_size("upgrade.picture_max_h"), k))
    picture_h = clamp(int(room * 0.5), min(PICTURE_MIN_H, room), max(PICTURE_MIN_H, tallest))
    picture = (ix, top, iw, picture_h)
    text_top = rect_bottom(picture) + 4
    text = (ix, text_top, iw, max(0, bottom - text_top))
    return {"name": name, "picture": picture, "text": text, "line_h": lh}


@layout_cache(16)
def upgrade_layout(width, height, rows=1, max_rows=0):
    """Rectangles of the upgrade screen for a vehicle with `rows` upgrades: table (with its columns and rows), vehicle card,
    status lines and the INSTALL UPGRADE / BACK buttons.

    `max_rows` is the most upgrades any vehicle has. The vehicle card beside the table is as tall as the table block (table
    plus its pager) of THAT many rows, not as tall as the free space down to the status lines, so the card fits its content and
    keeps the same height for every vehicle (only the table follows the selected vehicle's own rows). 0 = the card is as tall as
    this vehicle's own table block."""
    rows = max(1, int(rows))
    max_rows = max(rows, int(max_rows))
    f = screen_frame(width, height)
    gap, inner, header, panel, k = f["gap"], f["inner"], f["header"], f["panel"], f["k"]
    lh, head_h = tpx(LINE_H, k), tpx(layout_size("table.head_h"), k)   # layout_sizes.py: "table.head_h", shared by every table
    ix, iw = inner[0], inner[2]
    status_h = 2 * tpx(STATUS_LINE_H, k) + 2
    status = (ix, f["button_row"][1] - gap - status_h, iw, status_h)
    y = rect_bottom(header) + gap
    space = max(0, status[1] - gap - y)

    min_h, pager_h = tpx(MIN_ROW_H, k), tpx(PAGER_H, k)

    # A narrow, tall window puts the card above the table, as wide as the panel. It is only done while the table can still
    # keep MIN_PAGE_ROWS rows (and its pager) under a card of at least STACKED_CARD_MIN_H; otherwise the card stays beside it.
    stacked = iw < STACKED_CARD_MAX_W and height >= width * STACKED_CARD_MIN_ASPECT
    card_h = 0
    if stacked:
        table_min = head_h + min(MIN_PAGE_ROWS, rows) * min_h + (pager_h + gap if rows > MIN_PAGE_ROWS else 0)
        card_h = min(tpx(STACKED_CARD_H, k), space - gap - table_min)
        stacked = card_h >= tpx(STACKED_CARD_MIN_H, k)
    if stacked:
        card = (ix, y, iw, card_h)
        y += card_h + gap
        space = max(0, status[1] - gap - y)   # what is left for the table

    # Paging: when the rows cannot all be at least MIN_ROW_H high, the table shows one page of as many rows as fit (at least
    # MIN_PAGE_ROWS) and a pager row under it. Otherwise everything is on one page and there is no pager.
    def fit(n):
        """(rows per page, paged, row height, table height) for a table of `n` rows in the room there is."""
        per = n
        if (space - head_h) // n < min_h:
            per = clamp((space - head_h - pager_h - gap) // min_h, min(MIN_PAGE_ROWS, n), n)
        is_paged = per < n
        room = space - head_h - (pager_h + gap if is_paged else 0)
        height_row = clamp(room // per, min_h, tpx(MAX_ROW_H, k))
        return per, is_paged, height_row, min(space, head_h + per * height_row)   # a short last page leaves the table the same height

    per_page, paged, row_h, table_h = fit(rows)
    pages = -(-rows // per_page)
    if stacked:
        table_w = iw
        table = (ix, y, table_w, table_h)
    else:
        card_w = tpx(150, k) if iw < 700 else clamp(int(iw * 0.32), tpx(layout_size("upgrade.card_min_w"), k), tpx(layout_size("upgrade.card_max_w"), k))
        table_w = iw - gap - card_w
        table = (ix, y, table_w, table_h)
        # The card is as tall as the table block of the vehicle with the most upgrades (table + pager), never taller than the room.
        _per, tallest_paged, _rh, tallest_table_h = fit(max_rows)
        card_h = min(space, tallest_table_h + (pager_h + gap if tallest_paged else 0))
        card = (ix + table_w + gap, y, card_w, card_h)

    pager = prev_page = next_page = page_label = None
    if paged:   # under the table
        pager = (table[0], table[1] + table_h + gap, table_w, pager_h)
        btn_w = min(max(tpx(PAGER_BTN_W, k), label_width(8)), max(1, (table_w - 2 * gap) // 3))   # at least wide enough for PREVIOUS (buttons.py shows PREV or < when even that is too much)
        prev_page = (pager[0], pager[1], btn_w, pager_h)
        next_page = (pager[0] + table_w - btn_w, pager[1], btn_w, pager_h)
        page_label = (prev_page[0] + btn_w + gap, pager[1], max(1, table_w - 2 * btn_w - 2 * gap), pager_h)

    aw = max(label_width(17), clamp(int(iw * 0.30), tpx(120, k), tpx(300, k)))   # UNINSTALL UPGRADE in 16 px, at every text size
    bw = clamp(int(iw * 0.14), tpx(80, k), tpx(120, k))
    _, right = buttons_in_row(f["button_row"], [], [aw, bw], gap)

    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "table": table,
        "table_header": (table[0], table[1], table[2], head_h), "rows_top": table[1] + head_h, "row_h": row_h,
        "rows": rows, "per_page": per_page, "pages": pages, "paged": paged, "pager": pager, "prev_page": prev_page,
        "next_page": next_page, "page_label": page_label, "columns": fraction_columns(table[0], table[2], _COLUMNS), "card": card, "card_stacked": stacked, "status": status,
        "install": right[0], "back": right[1],
        "leaves": [("header", header), ("table", table), ("card", card), ("status", status),
                   ("install", right[0]), ("back", right[1])]
                  + ([("prev_page", prev_page), ("next_page", next_page)] if paged else []),
        "inside": [],
    }


def upgrade_row_at(width, height, pos, rows, page=0):
    """The index (in the whole list of `rows` upgrades) of the table row under a window pixel on page `page`, or None
    (shared by the drawing and main.py's clicks)."""
    g = upgrade_layout(int(width), int(height), rows)
    tx, _ty, tw, _th = g["table"]
    mx, my = pos
    first = max(0, min(page, g["pages"] - 1)) * g["per_page"]
    on_page = min(g["per_page"], g["rows"] - first)
    if not (tx <= mx < tx + tw and g["rows_top"] <= my < g["rows_top"] + g["row_h"] * on_page):
        return None
    return first + (my - g["rows_top"]) // g["row_h"]

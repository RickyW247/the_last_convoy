"""Layout of the vehicles screen: the vehicle table, the preview card and the buttons (no pygame).
"""
from functools import lru_cache

import textscale
from layout_sizes import element_size, layout_size, line_gap

from .frame_layout import screen_frame
from .geometry_layout import (LINE_H, buttons_in_row, clamp, inset, label_width, layout_cache, rect_bottom,
                              tpx)


VEHICLE_ROWS = 8             # vehicle types in the table (len(vehicles.VEHICLE_SPECS))
MIN_ROW_H, MAX_ROW_H = layout_size("vehicles.row_min_h"), layout_size("vehicles.row_max_h")
COMFORT_ROW_H = layout_size("vehicles.row_comfort_h")           # rows this tall are comfortable: the layout only squeezes below it before dropping anything
MIN_PAGE_ROWS = 4            # a paged table shows at least this many vehicles per page
PAGER_H = layout_size("vehicles.pager_h")                 # height of the "< PREV   Page 1/2   NEXT >" row under a paged table (scaled by k)
PAGER_BTN_W = layout_size("vehicles.pager_btn_w")            # width of the PREV / NEXT buttons (scaled by k)
COMPACT_TABLE_W = 560        # a narrower table uses shorter status text and narrower columns
BUTTON_W_MIN, BUTTON_W_MAX = layout_size("vehicles.button_min_w"), layout_size("vehicles.button_max_w")   # ABANDON / RECOVER button width limits (scaled by k)
BIG_TEXT_LEVELS = ("Large", "Extra large")   # only at these text sizes may the screen use shorter wording (see below)

# The convoy totals have three shapes: "grid" (4 x 2 cells above the table: the normal one), "row" (8 cells in one line
# above the table: half the height, but the cells are narrow, so the screen uses the short wording; only offered at the
# BIG_TEXT_LEVELS) and "side" (one column of 8 lines at the far left, before the table: costs no height, only width).
SUMMARY_SIDE_W = layout_size("vehicles.summary_side_w")         # the narrowest "side" column (for the default text; scaled by k)
SUMMARY_MIN_CHARS = layout_size("vehicles.summary_min_chars")    # the shortest wordings of a totals line fit this many characters: the narrowest "side" column
SUMMARY_FULL_CHARS = layout_size("vehicles.summary_full_chars")  # the longest full wording of a totals line, in characters: the "side" column grows to hold it when the table can spare the room
SUMMARY_CELL_H = layout_size("vehicles.summary_cell_h")         # height of one line of the "grid" / "row" summary (for the default text; scaled by k)
CARD_SHORT_W = layout_size("vehicles.card_short_w")   # the narrowest the preview card gets (its stat labels then use their short wording) before the table is cut
SIDE_MIN_TABLE_W = 410       # the table is never made narrower than this (scaled by k) to make room for the side column
ULTRA_MIN_ASPECT = layout_size("vehicles.ultra_min_aspect")   # width / height from which the card starts level with the convoy totals (an ultra-wide window)
ONE_LINE_SUB_W = 860        # at the BIG_TEXT_LEVELS the two help lines become one (short wording) when the panel is this wide (scaled by k)

# Column widths of the vehicle table as fractions of the table width: VEHICLE, STATUS, SPD, HP, PASS, CARGO,
# DEF, FCAP, FUSE. They are normalised, so the columns always fill the table exactly.
_COLUMNS_WIDE = (0.27, 0.16, 0.07, 0.12, 0.08, 0.09, 0.07, 0.07, 0.07)
# Compact columns are the narrowest widths (px, TINY font) that still hold their heading and worst-case value.
_COLUMNS_COMPACT = tuple(w / 390 for w in (84, 40, 28, 60, 36, 42, 28, 36, 36))
TABLE_CELL_PAD = (3, 2)      # horizontal padding inside a table cell: (normal, compact)
CARD_PICTURE_MIN_H = layout_size("vehicles.card_picture_min_h")     # the vehicle card keeps its role text only if the picture box can stay this tall ...
CARD_PICTURE_ASPECT = layout_size("card.picture_aspect")    # ... but the picture box is never taller than this many times the card's inner width (shared with the upgrade screen)
ABILITY_PICTURE_MIN_H = layout_size("vehicles.ability_picture_min_h")   # the picture box keeps at least this many pixels while the ability block has all three lines
ABILITY_PICTURE_MIN_H_2 = 60   # ... and this many while it has two
CARD_PICTURE_FLOOR_H = 50    # (the sprite is width-limited, so a taller box is only empty space)

# Narrow, tall windows: instead of a card beside the table, the preview card is a full-width block between the convoy totals
# and the table. Its picture (and the special ability under it) is on the left, name / status / health / stats on the right.
STACKED_CARD_MAX_W = layout_size("card.stacked_max_w")     # the inner panel is narrower than this ...
STACKED_CARD_MIN_ASPECT = layout_size("card.stacked_min_aspect")   # ... and the window is at least this many times as tall as it is wide
STACKED_PICTURE_SHARE = layout_size("vehicles.stacked_picture_share")    # the share of the card's inner width taken by the picture column


def _block(lines, lh, gap):
    """Height of `lines` text lines of height `lh` with `gap` pixels between them (layout_sizes.GAPS["vehicles.card"]; the
    drawing code in ui/vehicles_screen.py steps its lines by lh + gap)."""
    return lines * lh + max(0, lines - 1) * gap


def table_pad(compact):
    return TABLE_CELL_PAD[1] if compact else TABLE_CELL_PAD[0]


# The longest text (in characters) each wide-table column holds at the table's text size: STATUS ("NOT OWNED"), HP ("130/130") and so
# on. The VEHICLE column is left out: a name has a short form (vehicle_data.VEHICLE_SHORT_NAMES), the others have none.
_COLUMN_CHARS = (0, 9, 3, 7, 4, 5, 3, 4, 4)


def table_comfort_width():
    """The table width (px) at which none of its cells is cut at the current text size: the widest of what each column's longest text
    needs (characters x text size + its padding, divided by the column's share of the table) plus the table's 2 x 2 px edge.
    The "side" totals column only grows to the full wording while the table keeps at least this much."""
    px = element_size("vehicles.row")
    total = sum(_COLUMNS_WIDE)
    need = max((chars * px + 2 * TABLE_CELL_PAD[0]) * total / fraction
               for chars, fraction in zip(_COLUMN_CHARS, _COLUMNS_WIDE) if chars)
    return int(need) + 4


def table_columns(table_x, table_w, compact):
    """(x, width) of each of the nine vehicle table columns, as fractions of the table width."""
    fractions = _COLUMNS_COMPACT if compact else _COLUMNS_WIDE
    total = sum(fractions)
    edge = 2
    usable = table_w - 2 * edge
    columns, acc = [], 0.0
    for fraction in fractions:
        left = table_x + edge + int(usable * acc / total)
        acc += fraction
        right = table_x + edge + int(usable * acc / total)
        columns.append((left, right - left))
    return tuple(columns)


def _card_metrics(w, k):
    p, lh, lg = tpx(8, k), tpx(LINE_H, k), tpx(line_gap("vehicles.card"), k)
    iw = max(0, w - 2 * p)
    stats_h = _block(3, lh, lg)   # 3 lines: the 16 px stats are a 2 x 3 grid
    # p, lh, iw, name_h, stats_h, detail_h, owned_h, ability_h (a heading line and two lines of text)
    return p, lh, iw, tpx(22, k), stats_h, _block(2, lh, lg), tpx(18, k), _block(3, lh, lg)


def _picture_cap(iw):
    """The tallest the picture box needs to be: the sprite is limited by the card's width, not its height."""
    return max(CARD_PICTURE_FLOOR_H, int(iw * CARD_PICTURE_ASPECT))


def vehicle_card_height(w, k, max_h):
    """The height the preview card needs for width `w`: its rows plus a picture box capped by the width (at most
    `max_h`, the height of the table beside it)."""
    p, lh, iw, name_h, stats_h, detail_h, owned_h, ability_h = _card_metrics(w, k)
    lg = tpx(line_gap("vehicles.card"), k)
    chrome = p + name_h + 4 + 4 + owned_h + 2 + detail_h + 4 + stats_h + p   # the card is sized for a vehicle without an ability;
    # one with an ability uses its block's rows from the picture / role text instead (see vehicle_card_layout)
    cap = _picture_cap(iw)
    with_role = chrome + (_block(2, lh, lg) + 4) + cap
    return with_role if with_role <= max_h else min(max_h, chrome + cap)


def _stacked_metrics(w, k):
    """Sizes inside the full-width (stacked) preview card: p, lh, lg, inner width, picture column width, right column
    width, and the heights of the right column's rows: name, status, detail (2 lines), stats (3 lines)."""
    p, lh, lg = tpx(8, k), tpx(LINE_H, k), tpx(line_gap("vehicles.card"), k)
    iw = max(0, w - 2 * p)
    left_w = int(iw * STACKED_PICTURE_SHARE)
    right_w = max(0, iw - left_w - p)
    return p, lh, lg, iw, left_w, right_w, tpx(22, k), tpx(18, k), _block(2, lh, lg), _block(3, lh, lg)


def stacked_card_height(w, k):
    """The height of the full-width preview card for width `w`: the right column's rows (name, status, health or
    recovery cost, stats) plus the padding. The same for every vehicle, so the table does not jump when the selection changes."""
    p, _lh, _lg, _iw, _lw, _rw, name_h, owned_h, detail_h, stats_h = _stacked_metrics(w, k)
    return p + name_h + 2 + owned_h + 2 + detail_h + 4 + stats_h + p


@lru_cache(maxsize=128)
def _stacked_card_layout(card, k, ability_lines):
    """Inside the full-width preview card: the picture column on the left (picture, with the special ability under it when
    the vehicle has one) and the name, status, detail and stats rows on the right. No role text. Same keys as _card_layout."""
    x, y, w, h = card
    p, lh, lg, iw, left_w, right_w, name_h, owned_h, detail_h, stats_h = _stacked_metrics(w, k)
    ix, rx = x + p, x + p + left_w + p
    top, bottom = y + p, y + h - p
    name = (rx, top, right_w, name_h)
    owned = (rx, rect_bottom(name) + 2, right_w, owned_h)
    detail = (rx, rect_bottom(owned) + 2, right_w, detail_h)
    stats = (rx, bottom - stats_h, right_w, stats_h)
    cap = _picture_cap(left_w)
    ability = None
    room_bottom = bottom
    if ability_lines:   # as in _card_layout: the full effect text matters more than a tall picture, down to a floor
        lines = 1
        for candidate, need in ((1 + min(2, ability_lines), ABILITY_PICTURE_MIN_H), (2, ABILITY_PICTURE_MIN_H_2)):
            if bottom - _block(candidate, lh, lg) - 4 - top >= min(need, cap):
                lines = candidate
                break
        ability = (ix, bottom - _block(lines, lh, lg), left_w, _block(lines, lh, lg))
        room_bottom = ability[1] - 4
    picture = (ix, top, left_w, max(0, room_bottom - top))
    return {"name": name, "role": None, "picture": picture, "ability": ability, "owned": owned, "detail": detail,
            "stats": stats}


@lru_cache(maxsize=128)   # not layout_cache: that decorator only passes (card, k) on
def _card_layout(card, k, ability_lines, role_lines=2, stat_lines=3):
    """Inside the vehicle preview card: name, optional role text, picture, special ability (only when `ability_lines` > 0), status, detail and stats rows.
    `ability_lines` is how many lines of effect text the ability needs at this width (1 to 3); the block is never bigger than that.
    `stat_lines` is how many lines the stats need at this width (3 or more); they always get them, the picture shrinks instead."""
    x, y, w, h = card
    p, lh, iw, name_h, stats_h, detail_h, owned_h, ability_h = _card_metrics(w, k)
    lg = tpx(line_gap("vehicles.card"), k)
    ix = x + p
    name = (ix, y + p, iw, name_h)
    top = rect_bottom(name) + 4
    bottom = y + h - p
    cap = _picture_cap(iw)
    stat_lines = max(3, int(stat_lines))
    # The stats always get the lines they need (none is ever left out): the picture gives up height instead, and the role text goes first.
    stats_h = _block(stat_lines, lh, lg)
    stats = (ix, bottom - stats_h, iw, stats_h)
    detail = (ix, stats[1] - 4 - detail_h, iw, detail_h)
    owned = (ix, detail[1] - 2 - owned_h, iw, owned_h)
    ability = None
    room_bottom = owned[1] - 4
    if ability_lines:   # the special ability sits under the picture; vehicles without one get no empty block
        # The full ability text matters more than a tall picture: the block has a heading and two text lines as long as the
        # picture box keeps ABILITY_PICTURE_MIN_H pixels (or its cap, if smaller; the role text is dropped before that),
        # else a heading and one line (the picture needs the lower ABILITY_PICTURE_MIN_H_2 for that), else a single line
        # ("Name: short effect"). The drawing code reads how many lines it got from the block's height.
        lines = 1
        tries = [(1 + min(3, ability_lines), ABILITY_PICTURE_MIN_H)]
        if ability_lines >= 3:
            tries.append((3, ABILITY_PICTURE_MIN_H))
        tries.append((2, ABILITY_PICTURE_MIN_H_2))
        for candidate, need in tries:
            if owned[1] - 2 - _block(candidate, lh, lg) - 4 - top >= min(need, cap):
                lines = candidate
                break
        ability = (ix, owned[1] - 2 - _block(lines, lh, lg), iw, _block(lines, lh, lg))
        room_bottom = ability[1] - 4
    role = None
    role_h = _block(2, lh, lg)
    # `role_lines` (2 or 3) is how many lines the role text needs in the larger font; 3 is used only when the picture
    # box still keeps its minimum height, else 2 (the drawing code reads the line count from the rect's height).
    if role_lines > 2 and room_bottom - top - (_block(role_lines, lh, lg) + 4) >= min(CARD_PICTURE_MIN_H, cap):
        role_h = _block(role_lines, lh, lg)
    # The picture comes first: the role text is only shown when the picture box still keeps CARD_PICTURE_MIN_H pixels
    # (or its cap, if that is smaller; a fixed size, not scaled by k: the sprite is pixel art and does not grow with the
    # text size, but the text rows around it do).
    if room_bottom - top - (role_h + 4) >= min(CARD_PICTURE_MIN_H, cap):
        role = (ix, top, iw, role_h)
        top = rect_bottom(role) + 4
    # The card can be taller than its content needs (it reaches down to the bottom of the status text). The picture box is
    # capped by the card's width (the sprite is width-limited, so a taller box is only empty blue sky above the vehicle); the
    # special ability follows the picture, and the spare room stays between it and the status rows.
    full = max(0, room_bottom - top)
    box_h = min(full, cap)
    picture = (ix, top, iw, box_h)
    if ability and box_h < full:
        ability = (ix, top + box_h + 4, iw, ability[3])
    stats_extra = 0
    if box_h < full:
        # Spare room: the status, health / recovery and stats rows are spread evenly, and so are the stat lines themselves.
        # The gaps share it equally: above the status, status-health, health-stats, and one between each two stat lines
        # (`stats_extra` each, read by the drawing code). A gap is at most two text lines; the stats stay at the card's bottom,
        # so anything beyond that ends up in the top gap.
        content_bottom = rect_bottom(ability) if ability else rect_bottom(picture)
        free = bottom - (content_bottom + 4) - (owned_h + 2 + detail_h + 4 + stats_h)
        inner = stat_lines - 1   # the gaps between the stat lines
        share = min(free // (3 + inner), 2 * lh)
        if share > 0:
            stats_extra = share
            stats = (ix, bottom - stats_h - inner * share, iw, stats_h + inner * share)
            detail = (ix, stats[1] - 4 - share - detail_h, iw, detail_h)
            owned = (ix, detail[1] - 2 - share - owned_h, iw, owned_h)
    return {"name": name, "role": role, "picture": picture, "ability": ability, "owned": owned, "detail": detail,
            "stats": stats, "stats_extra": stats_extra, "stats_lines": stat_lines}


def vehicle_card_layout(card, k=1.0, ability_lines=0, role_lines=2, stacked=False, reserve_ability=2, stat_lines=3):
    """Inside the vehicle preview card (see _card_layout): `ability_lines` (0 = no ability, else the lines of effect text it needs) says whether the special-ability block under the picture is used (its room is reserved either way, see below).
    With `stacked` (the full-width card of a narrow window, vehicles_layout()["card_stacked"]) the picture and ability are on the
    left and the text rows on the right (see _stacked_card_layout); `role_lines` is not used then."""
    if stacked:
        return _stacked_card_layout(tuple(card), k, int(ability_lines))
    # Every vehicle gets the same layout, so the rows do not move when the selection changes: the role text and the special
    # ability are always laid out at their largest (3 role lines, a heading and 2 ability lines, each only if the card has the
    # room: that depends on the card, never on the vehicle) and a vehicle without an ability just leaves that block empty.
    # `reserve_ability` (lines of effect text, the most any vehicle's ability needs at this width) and `stat_lines` (the lines the
    # stats need at this width) are worked out by the drawing code from every vehicle, so they are the same for all of them.
    parts = dict(_card_layout(tuple(card), k, max(1, min(3, int(reserve_ability))), 3, int(stat_lines)))
    if not ability_lines:
        parts["ability"] = None
    return parts


@layout_cache(16)
def vehicles_layout(width, height, rows=VEHICLE_ROWS):
    """Rectangles of the vehicles screen: table (with its columns and rows), preview card, convoy summary,
    help text, status lines and the three buttons.

    Nothing is dropped as long as it can be made to fit. When the window is short for its text size the layout gives
    way in this order (the first step that fits wins; see `tiers` below): comfortable rows, rows squeezed to their
    minimum, smaller gaps, the summary in one line (Large / Extra large text only: the screen then uses its short
    wording), the summary in a column beside the card (when the window is wide); then the two help lines become one
    (Large / Extra large text and a wide window only); and only then the help text, and finally the summary, are left
    out. "subtitle_lines" (2, 1 or 0) and "summary_shape" ("grid", "row", "side" or None) say what was chosen.

    In a narrow, tall window ("card_stacked" is True) the preview card is not beside the table: it is a full-width block
    between the convoy totals and the table, and the table is as wide as the panel. The paging and the tiers above then
    work with the room that is left under it.
    """
    f = screen_frame(width, height)
    gap, inner, header, panel, k = f["gap"], f["inner"], f["header"], f["panel"], f["k"]
    lh, head_h = tpx(LINE_H, k), tpx(layout_size("table.head_h"), k)   # layout_sizes.py: "table.head_h", shared by every table
    lgap = tpx(line_gap("vehicles.card"), k)   # layout_sizes.GAPS["vehicles.card"]: between the help / status lines
    ix, iw = inner[0], inner[2]
    status_h = _block(2, lh, lgap)
    status = (ix, f["button_row"][1] - gap - status_h, iw, status_h)
    y0 = rect_bottom(header)
    cell_h = tpx(SUMMARY_CELL_H, k)   # one line of the convoy totals (layout_sizes "vehicles.summary_cell_h")
    stacked_h = {"grid": 2 * cell_h, "row": cell_h}   # height of the summary above the table, by shape
    min_h, max_h, comfy_h = tpx(MIN_ROW_H, k), tpx(MAX_ROW_H, k), tpx(COMFORT_ROW_H, k)
    tight = max(2, gap // 2)

    card_w = tpx(150, k) if iw < 700 else clamp(int(iw * 0.30), tpx(layout_size("vehicles.card_min_w"), k), tpx(layout_size("vehicles.card_max_w"), k))
    # The side column (the convoy totals at the far left): the table gets its room first. The pixel font is one em wide per
    # character, so the shortest wordings need SUMMARY_MIN_CHARS x text size and the longest full wording SUMMARY_FULL_CHARS x text
    # size, each plus the cell's 6 px margin and the 10 px the summary's frame sticks out (see the inset below). The column is as wide
    # as what is left once the table has the width for its own text (table_comfort_width), between those two: the totals only
    # use their full wording when the table has room to spare, and their shortest ones before any table cell is cut.
    text_px = element_size("vehicles.summary")
    side_min_w, side_full_w = SUMMARY_MIN_CHARS * text_px + 16, SUMMARY_FULL_CHARS * text_px + 16
    table_want = max(tpx(SIDE_MIN_TABLE_W, k), table_comfort_width())
    # Order in which a narrow window takes room away: 1. the convoy totals (full -> short wordings, side_min_w), 2. the preview card
    # (card_w -> card_short_w, the stat labels then use their short wording), 3. only then the table's own columns.
    card_pref = card_w
    card_short = min(card_pref, max(tpx(CARD_SHORT_W, k), tpx(layout_size("vehicles.card_min_w"), k)))
    side_w = clamp(iw - 2 * gap - card_pref - table_want, side_min_w, side_full_w)
    card_side = clamp(iw - 2 * gap - side_w - table_want, card_short, card_pref)
    side_ok = iw - 2 * gap - card_side - side_w >= tpx(SIDE_MIN_TABLE_W, k)
    big = textscale.text_level() in BIG_TEXT_LEVELS

    pager_h = tpx(PAGER_H, k)

    # A narrow, tall window puts the preview card between the totals and the table, as wide as the panel. It is only done
    # while the table can still keep MIN_PAGE_ROWS rows (at the least height, the smaller gap and no help text); otherwise
    # the card stays beside the table as before.
    card_h_stacked = stacked_card_height(iw, k)
    stacked = iw < STACKED_CARD_MAX_W and height >= width * STACKED_CARD_MIN_ASPECT
    if stacked:
        lean_room = status[1] - gap - (y0 + tight) - (card_h_stacked + tight) - head_h - (pager_h + tight)
        stacked = lean_room >= min(MIN_PAGE_ROWS, rows) * min_h
    if stacked:
        side_ok = False   # the table is full width: no summary column beside the card

    def room(sub, shape, g):
        """The height left for the table's rows (without its heading) with `sub` subtitle lines, this summary shape and gap `g`."""
        remaining = (status[1] - gap - (y0 + g) - (_block(sub, lh, lgap) + g if sub else 0)
                     - (stacked_h[shape] + g if shape in stacked_h else 0)
                     - (card_h_stacked + g if stacked else 0))
        return remaining - head_h

    # Paging: when all the rows cannot be comfortable (comfy_h) at the roomiest arrangement, the table shows one page of
    # as many comfortable rows as fit (at least MIN_PAGE_ROWS), and a pager row under it. Otherwise everything is on one page.
    per_page = rows
    if room(1, "grid", gap) // max(1, rows) < comfy_h:
        per_page = clamp((room(1, "grid", gap) - pager_h - gap) // comfy_h, min(MIN_PAGE_ROWS, rows), rows)
    paged = per_page < rows
    pages = -(-rows // per_page) if rows else 1
    shown = per_page   # rows drawn on a page (a short last page leaves the table the same height)

    def rows_fit(sub, shape, g):
        """The row height that is left for the table with `sub` subtitle lines, this summary shape and gap `g`."""
        return (room(sub, shape, g) - (pager_h + g if paged else 0)) // max(1, shown)

    # (subtitle lines, summary shape, gap between the blocks, smallest row height accepted), best first.
    shapes = ("grid", "row") if big else ("grid",)
    sub_options = [1, 0]   # the help text is one line now (the column legend became tooltips on the table headers)
    tiers = []
    for sub in sub_options:
        for need, g in ((comfy_h, gap), (min_h, gap), (min_h, tight)):
            tiers += [(sub, shape, g, need) for shape in shapes]
        if side_ok:
            tiers += [(sub, "side", gap, min_h), (sub, "side", tight, min_h)]
    tiers.append((0, None, gap, 0))   # nothing else fits: no subtitle, no summary (the rows stay at their minimum)
    want_sub, shape, g, _need = next((t for t in tiers if rows_fit(*t[:3]) >= t[3]), tiers[-1])
    row_h = clamp(rows_fit(want_sub, shape, g), min_h, max_h)
    # The card's own width: the side column takes what it needs first, then the card gives up width (down to card_short) before the table
    card_w = card_side if shape == "side" else clamp(iw - gap - table_want, card_short, card_pref)

    y = y0 + g
    top_y = y   # just below the title row: where the help line starts, and (side shape) where the preview card starts
    subtitle = summary = None
    if want_sub:
        # In the side shape the card rises beside the help line, so the help line only spans what is left of it (its shorter wording
        # is used when needed, drawing code).
        subtitle = (ix, y, iw - gap - card_w if shape == "side" and not stacked else iw, _block(want_sub, lh, lgap))
        y += _block(want_sub, lh, lgap) + g
    # Ultra-wide window: the preview card rises to the top of the convoy totals box, so the totals only span the table.
    ultra = (not stacked and shape in stacked_h and width >= height * ULTRA_MIN_ASPECT)
    summary_top = y
    if shape in stacked_h:
        # (the drawing code's frame sticks out 5 px each side of the summary, so an ultra summary is 5 px narrower than the table)
        summary = (ix, y, iw - gap - card_w - 5 if ultra else iw, stacked_h[shape])
        y += stacked_h[shape] + g
    table_h = head_h + shown * row_h
    if stacked:
        # The preview card is a full-width block under the summary / help text, and the table (full width) follows it.
        card = (ix, y, iw, card_h_stacked)
        y += card_h_stacked + g
        table_w = iw
        table = (ix, y, table_w, table_h)
        status = (ix, status[1], table_w, status_h)
    else:
        side = shape == "side"
        left_w = side_w + gap if side else 0   # the "side" totals are a column at the far left, then the table, then the card
        table_w = iw - gap - card_w - left_w
        table = (ix + left_w, y, table_w, table_h)
        card_x = ix + left_w + table_w + gap
        # The status text sits under the table (and under the side column: it starts at the panel's left edge), and the preview
        # card reaches down to the bottom of that text, so the card's bottom lines up with the last status line.
        status = (ix, status[1], left_w + table_w, status_h)
        card_y = top_y if side else (summary_top if ultra else y)   # side: right under the title row, beside the help line
        card_h = max(table_h, rect_bottom(status) - card_y)
        card = (card_x, card_y, card_w, card_h)
        if side:
            # inset by the 5 / 2 px that the drawing code's frame around the summary sticks out by, so the frame is the column
            summary = inset((ix, y, side_w, table_h), 5, 2)
    compact = table_w < tpx(COMPACT_TABLE_W, k)
    summary_grid = {"grid": (4, 2), "row": (8, 1), "side": (1, 8)}.get(shape, (4, 2))

    pager = prev_page = next_page = page_label = None
    if paged:   # centred under the table
        pager = (table[0], table[1] + table_h + g, table_w, pager_h)
        btn_w = min(max(tpx(PAGER_BTN_W, k), label_width(8)), max(1, (table_w - 2 * gap) // 3))   # at least wide enough for PREVIOUS (buttons.py shows PREV or < when even that is too much)
        prev_page = (pager[0], pager[1], btn_w, pager_h)
        next_page = (pager[0] + table_w - btn_w, pager[1], btn_w, pager_h)
        page_label = (prev_page[0] + btn_w + gap, pager[1], max(1, table_w - 2 * btn_w - 2 * gap), pager_h)

    aw = max(label_width(15), clamp(int(iw * 0.26), tpx(BUTTON_W_MIN, k), tpx(BUTTON_W_MAX, k)))   # wide enough for "ABANDON VEHICLE" in 16 px text
    bw = clamp(int(iw * 0.14), tpx(80, k), tpx(120, k))
    _, right = buttons_in_row(f["button_row"], [], [aw, aw, bw], gap)

    leaves = [("header", header)]
    if subtitle:
        leaves.append(("subtitle", subtitle))
    if summary:
        leaves.append(("summary", summary))
    if paged:
        leaves += [("prev_page", prev_page), ("next_page", next_page)]
    leaves += [("table", table), ("card", card), ("status", status),
               ("abandon", right[0]), ("recover", right[1]), ("back", right[2])]
    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "subtitle": subtitle,
        "subtitle_lines": want_sub, "summary": summary, "summary_grid": summary_grid, "summary_shape": shape,
        "table": table, "table_header": (table[0], table[1], table[2], head_h),
        "rows_top": table[1] + head_h, "row_h": row_h, "rows": rows,
        "per_page": per_page, "pages": pages, "paged": paged, "pager": pager,
        "prev_page": prev_page, "next_page": next_page, "page_label": page_label,
        "columns": table_columns(table[0], table[2], compact), "compact": compact, "card": card,
        "card_stacked": stacked, "card_ultra": ultra,
        "status": status, "abandon": right[0], "recover": right[1], "back": right[2],
        "leaves": leaves, "inside": [],
    }


def vehicles_buttons(width, height, recover_all=False):
    """The vehicles screen's button row as {name: rect}. ABANDON, RECOVER and BACK stay right-aligned exactly as in
    vehicles_layout; with `recover_all` (SANDBOX MODE only) RECOVER ALL is added at the far left of the row. If the
    window is too narrow for it to fit beside the other three, they are all shrunk together."""
    f = screen_frame(width, height)
    k, gap = f["k"], f["gap"]
    iw = f["inner"][2]
    aw = max(label_width(15), clamp(int(iw * 0.26), tpx(BUTTON_W_MIN, k), tpx(BUTTON_W_MAX, k)))   # wide enough for "ABANDON VEHICLE" in 16 px text
    bw = clamp(int(iw * 0.14), tpx(80, k), tpx(120, k))
    x, y, w, h = f["button_row"]

    def right_aligned(names, widths):
        room = w - gap * (len(widths) - 1)
        total = sum(widths)
        if total > room:   # a narrow window: every button gets its share of what there is
            widths = [max(1, value * room // total) for value in widths]
        left = x + w - (sum(widths) + gap * (len(widths) - 1))
        rects = {}
        for name, value in zip(names, widths):
            rects[name] = (left, y, value, h)
            left += value + gap
        return rects

    rects = right_aligned(["abandon", "recover", "back"], [aw, aw, bw])
    if recover_all:
        room = rects["abandon"][0] - gap - x   # the space left of ABANDON
        if room >= tpx(80, k):
            rects = {"recover_all": (x, y, min(aw, room), h), **rects}
        else:   # too narrow for a left-hand button: share the row
            rects = right_aligned(["recover_all", "abandon", "recover", "back"], [aw, aw, aw, bw])
    return rects


def vehicle_row_at(width, height, pos, rows=VEHICLE_ROWS, page=0):
    """The index (into all `rows` vehicles, not just the page) of the vehicle table row under a window pixel, or None.
    `page` is the page the table is showing. Shared by the drawing code's geometry (vehicles_layout) and the click
    handling in main.py so the two cannot drift apart."""
    g = vehicles_layout(int(width), int(height), rows)
    per_page = g["per_page"]
    page = max(0, min(page, g["pages"] - 1))
    first = page * per_page
    on_page = min(per_page, rows - first)
    tx, ty, tw, _th = g["table"]
    mx, my = pos
    if not (tx <= mx < tx + tw and g["rows_top"] <= my < g["rows_top"] + g["row_h"] * on_page):
        return None
    return first + (my - g["rows_top"]) // g["row_h"]

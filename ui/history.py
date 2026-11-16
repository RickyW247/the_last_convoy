"""The event history screen (drawing only): every message of the run under "Day 8 - <place>" group headers, newest
first, wrapped to the panel and scrolled by rows. The rows are planned here (they depend on the font and the width), so
this module also tells buttons.py / main.py how far the list can scroll (history_max_scroll, clamp_history)."""
import textscale
from config import HISTORY_LINE_GAP
from game.history_log import clamp_scroll, history_rows
from layout import history_layout
from theme import MUTED, PANEL, WHITE, YELLOW
from widgets import (draw_colored_text, draw_heading, draw_panel, draw_spans, draw_text, fit_marked, fit_text,
                     fit_variants, pick_font, scaled_font, text_in_rect, wrap_colored)

INDENT = 24        # px (default text) a message is indented under its header (was 14)
# The space between two rows is config.HISTORY_LINE_GAP (scaled with the text size).
FONT_SIZE = 17     # px (default window) of the history rows: 17 draws as 16 px with the pixel font (13 and 15 are both 8 px)
SMALL_FONT_SIZE = 13  # px (default window) of the 8 px fallback for the subtitle, footer and hint
MEDIUM_FONT_SIZE = 17  # ... and of the 16 px font they use when their text fits
_plan_cache = {"key": None, "value": None}

def _plan(game, size):
    """(font, row_h, per_page, rows): the wrapped display rows ("header", text) / ("line", text) for
    this window size and history, and how many of them fit the list. Cached until the history or the size changes."""
    g = history_layout(*size)
    history = game.history
    key = (size, textscale.text_level(), len(history), history[-1]["text"] if history else "", g["rows"], id(history))
    if _plan_cache["key"] == key:
        return _plan_cache["value"]
    font = scaled_font(size, FONT_SIZE)
    row_h = font.get_linesize() + textscale.tpx(HISTORY_LINE_GAP, g["k"])   # config.HISTORY_LINE_GAP
    per_page = max(1, g["rows"][3] // row_h)
    indent = max(8, int(INDENT * g["k"]))
    width = max(40, g["rows"][2] - 2 * 4)
    rows = []
    for source, text in history_rows(history):
        kind = "header" if source == "header" else ("result" if source == "result" else "line")
        if kind == "header":
            if rows:
                rows.append(("gap", "", None))   # a blank row separates one day's group from the one above it
            rows.append(("header", text, None))
            continue
        # Every wrapped line of a message keeps the message's own kind ("line"), so a long message is one colour all the
        # way down instead of turning grey after its first line. A new message starts a new "line" row.
        # The good / bad colours (the message's marks) are applied to the whole message and then cut into lines (wrap_colored), so a
        # resource name at the end of one line and its number on the next are both coloured.
        for part, spans in wrap_colored(text, font, width - 2 * indent) or [("", [])]:
            rows.append((kind, part, spans))
    value = (font, row_h, per_page, rows)
    _plan_cache["key"], _plan_cache["value"] = key, value
    return value


def history_max_scroll(game, size):
    """The largest first-visible-row the history screen can scroll to."""
    _font, _row_h, per_page, rows = _plan(game, size)
    return max(0, len(rows) - per_page)


def history_page_rows(game, size):
    """How many rows one PageUp / PageDown (the NEWER / OLDER buttons) moves: a screenful less one row."""
    return max(1, _plan(game, size)[2] - 1)


def clamp_history(game, size):
    """Keep game.history_scroll valid (main.py calls this once per frame, like paging.clamp_pages)."""
    _font, _row_h, per_page, rows = _plan(game, size)
    game.history_scroll = clamp_scroll(game.history_scroll, len(rows), per_page)


def draw_history_screen(surface, game, buttons):
    """The history panel, its heading, the visible rows, the footer and the screen's buttons."""
    size = surface.get_size()
    g = history_layout(*size)
    font, row_h, per_page, rows = _plan(game, size)
    scroll = clamp_scroll(game.history_scroll, len(rows), per_page)

    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "EVENT HISTORY", g["header"])
    small, medium = scaled_font(size, SMALL_FONT_SIZE), scaled_font(size, MEDIUM_FONT_SIZE)

    def label(rect, color, variants):
        """The text of `variants` (longest first) that fits `rect`, in the 16 px font when even the shortest fits it
        (and its line fits the rect's height), else in the 8 px font."""
        font = pick_font((medium, small), [variants[-1]], rect[2], rect[3])
        draw_text(surface, fit_text(fit_variants(font, rect[2], variants), font, rect[2]), rect[0], rect[1], color, font)

    label(g["subtitle"], MUTED, ("Everything that happened this run, newest first.", "Everything that happened this run.",
                                 "Event history"))

    draw_panel(surface, g["list"], (25, 31, 34), -1)
    rx, ry, rw, _rh = g["rows"]
    indent = max(8, int(INDENT * g["k"]))
    if not rows:
        draw_text(surface, "Nothing has happened yet.", rx + 4, ry + 2, MUTED, font)
    for i, (kind, text, spans) in enumerate(rows[scroll:scroll + per_page]):
        y = ry + i * row_h
        if kind == "gap":
            continue
        if kind == "header":
            draw_text(surface, fit_text(text, font, rw - 8), rx + 4, y, YELLOW, font)
        else:
            base = WHITE if kind == "line" else MUTED   # "result" rows are grey
            if font.size(text)[0] <= rw - 8 - indent:
                draw_spans(surface, spans, rx + 4 + indent, y, base, font)
            else:   # a single word too wide for the row: cut with "..." (colours worked out again on what is left)
                draw_colored_text(surface, fit_marked(text, font, rw - 8 - indent), rx + 4 + indent, y, base, font)

    if rows:
        real = [kind for kind, _text, _spans in rows if kind != "gap"]   # the blank separator rows are not counted
        before = sum(1 for kind, _text, _spans in rows[:scroll] if kind != "gap")
        seen = sum(1 for kind, _text, _spans in rows[scroll:scroll + per_page] if kind != "gap")
        label(g["showing"], MUTED, (f"Rows {before + 1}-{before + seen} of {len(real)}",
                                    f"{before + 1}-{before + seen}/{len(real)}"))
    # The key hint is always the small 8 px font, like the hints of the other screens (title, lore, difficulty, ending).
    _hx, hy, hw, hh = g["hint"]
    hint_text = fit_variants(small, hw, ("Wheel / PgUp / PgDn / Home / End: scroll   H or Esc: back",
                                         "Wheel / PgUp / PgDn: scroll   H / Esc: back",
                                         "PgUp / PgDn: scroll   Esc: back", "Esc: back"))
    # Centre the hint on the whole footer (the middle of the panel), not just on the right-hand part of it. If the
    # window is so narrow that the centred text would run into the "Rows ..." text on the left, fall back to
    # centring it in its own part of the footer.
    fx, _fy, fw, _fh = g["footer"]
    sx, _sy, sw, _sh = g["showing"]
    text_w = small.size(hint_text)[0]
    centred_left = fx + (fw - text_w) // 2
    hint_rect = (fx, hy, fw, hh) if centred_left >= sx + sw else g["hint"]
    text_in_rect(surface, hint_text, hint_rect, MUTED, small, "center")

    for button in buttons:
        if button.label != "MENU":
            button.draw(surface)

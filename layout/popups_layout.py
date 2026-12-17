"""Layouts of the popups: the event / result / ending popup, the SCAVENGE site picker and the "are you sure?"
confirmation popup (no pygame).
"""
from layout_sizes import element_size, layout_size, line_gap

from .convoy_layout import calculate_layout
from .geometry_layout import (button_min_h, head_box_min, LINE_H, LIST_HEAD_GAP, clamp, inset, label_width, layout_cache,
                              rect_bottom, tpx)


# label_width, button_min_h and head_box_min come from geometry_layout and follow the text-size setting.


def event_btn_min():
    """The least height of an event choice button: two wrapped lines of body text and some padding."""
    return 2 * element_size("event.choice") + 8


END_STAT_ROWS = 8                          # rows of the ending popup's journey summary (ui.end_stats)


@layout_cache(32)
def popup_layout(width, height, kind, count=1, extra=0):
    """The popup panel, centred in the window and sized from it, with its parts.

    kind "event":  title, body (description), hint, and `count` full-width choice buttons stacked at the bottom;
    kind "result": title, body (what you chose, the outcome, the result list) and one OK button;
    kind "end":    title, reason, (`extra` lines of "ACHIEVEMENT COMPLETED: ..." when the run earned any), "YOUR JOURNEY"
                   heading (with the small HISTORY and ACHIEVEMENTS buttons at its right), `count` stat rows, PLAY AGAIN / TITLE SCREEN and a hint line. `extra` only moves the parts above the buttons.
    """
    base = calculate_layout(width, height)
    w, h, margin, gap, k = base["width"], base["height"], base["margin"], base["gap"], base["k"]
    lh = tpx(LINE_H, k)
    pw = min(w - 2 * margin, clamp(int(w * 0.62), layout_size("popup.event_w_min"), layout_size("popup.event_w_max")))
    if kind == "end":
        pw = min(w - 2 * margin, clamp(int(w * 0.80), layout_size("popup.end_w_min"), layout_size("popup.end_w_max")))   # wide enough for TITLE SCREEN / ACHIEVEMENTS and the heading
        ph = min(h - 2 * margin, clamp(int(h * 0.92), layout_size("popup.end_h_min"), layout_size("popup.end_h_max")))
    else:
        ph = min(h - 2 * margin, clamp(int(h * 0.80), layout_size("popup.event_h_min"), layout_size("popup.event_h_max")))
    panel = ((w - pw) // 2, (h - ph) // 2, pw, ph)
    pad = clamp(pw // 36, 12, 24)
    inner = inset(panel, pad)
    ix, iy, iw, ih = inner
    title_h = clamp(int(ih * 0.11), max(tpx(30, k), head_box_min()), max(tpx(52, k), head_box_min()))
    title = (ix, iy, iw, title_h)
    body_top = iy + title_h + gap
    btn_gap = min(gap, layout_size("gap.item_max"))
    btn_h = clamp(int(ih * 0.10), max(tpx(30, k), button_min_h()), max(tpx(56, k), button_min_h()))
    out = {"size": (w, h), "k": k, "panel": panel, "inner": inner, "title": title, "hint": None, "reason": None,
           "journey": None, "stats": None, "achievements": None, "row_h": 0, "rows": 0, "max_notes": 0}
    leaves = [("title", title)]

    if kind == "event":
        count = max(1, int(count))
        btn_h = clamp(int(ih * 0.13), max(tpx(layout_size("popup.event_btn_min_h"), k), event_btn_min()),
                      max(tpx(layout_size("popup.event_btn_max_h"), k), event_btn_min()))   # taller options: long ones wrap onto two lines
        while btn_h > max(tpx(26, k), event_btn_min()) and (iy + ih - (count * btn_h + (count - 1) * btn_gap) - gap - lh - gap
                                      - body_top) < 4 * (lh + tpx(line_gap("event.text"), k)):
            btn_h -= 2
        by = iy + ih - (count * btn_h + (count - 1) * btn_gap)
        buttons = tuple((ix, by + i * (btn_h + btn_gap), iw, btn_h) for i in range(count))
        hint = (ix, by - gap - lh, iw, lh)
        body = (ix, body_top, iw, max(0, hint[1] - gap - body_top))
        leaves += [("body", body), ("hint", hint)]
        out["hint"] = hint
    elif kind == "result":
        bw = clamp(int(iw * 0.30), tpx(140, k), tpx(220, k))
        buttons = ((ix + (iw - bw) // 2, iy + ih - btn_h, bw, btn_h),)
        body = (ix, body_top, iw, max(0, buttons[0][1] - gap - body_top))
        leaves.append(("body", body))
    else:
        rows = max(1, int(count))
        hint = (ix, iy + ih - lh, iw, lh)
        bw = max(label_width(12), clamp(int(iw * 0.28), tpx(130, k), tpx(200, k)))   # TITLE SCREEN
        bw = min(bw, (iw - gap) // 2)
        bx = ix + (iw - (2 * bw + gap)) // 2
        by = hint[1] - 6 - btn_h
        play, title_btn = (bx, by, bw, btn_h), (bx + bw + gap, by, bw, btn_h)   # PLAY AGAIN, TITLE SCREEN (HISTORY and ACHIEVEMENTS sit on the "YOUR JOURNEY" row)
        small_w = max(label_width(12), clamp(int(iw * 0.25), tpx(120, k), tpx(240, k)))   # wide enough for "ACHIEVEMENTS" in the same font as HISTORY (a narrower button picks the tiny font)
        small_h, small_gap = max(tpx(26, k), button_min_h()), min(gap, layout_size("gap.row_max"))
        body = (ix, body_top, iw, max(0, by - gap - body_top))
        journey_h = max(lh + 2, small_h)   # the heading row also holds the two small buttons
        notes = max(0, int(extra))
        row_h, stats_h, reason_h = tpx(20, k), rows * tpx(20, k), 0
        for row_h in [tpx(v, k) for v in range(layout_size("end.stat_row_max_h"), layout_size("end.stat_row_min_h") - 1, -4)]:
            stats_h = rows * row_h
            reason_h = body[3] - journey_h - LIST_HEAD_GAP - stats_h - gap
            if reason_h >= 3 * (lh + tpx(line_gap("end.reason"), k)) + 2:
                break
        # Anchored at the bottom of the body, so the stats, the HISTORY / ACHIEVEMENTS buttons and the rows above them stay
        # where they are whether or not the run earned achievements (make_end_buttons builds the layout without `extra`).
        stats_top = body[1] + body[3] - stats_h
        journey_y = stats_top - LIST_HEAD_GAP - journey_h
        stats = (ix, stats_top, iw, stats_h)
        achievements_btn = (ix + iw - small_w, journey_y, small_w, journey_h)   # right-aligned, level with the heading
        history_btn = (achievements_btn[0] - small_gap - small_w, journey_y, small_w, journey_h)
        journey = (ix, journey_y, max(1, history_btn[0] - small_gap - ix), journey_h)   # the heading's own part of the row
        buttons = (play, history_btn, achievements_btn, title_btn)   # PLAY AGAIN, HISTORY, ACHIEVEMENTS, TITLE SCREEN
        reason_bottom = journey_y - gap
        min_reason = 2 * (lh + tpx(line_gap("end.reason"), k))   # the reason box always keeps two lines
        max_notes = max(0, (reason_bottom - body[1] - min_reason - gap) // (lh + 2))
        notes = min(notes, max_notes)
        news = None
        if notes:   # the achievement lines sit between the reason and the journey row; the reason gives up that room
            news = (ix, reason_bottom - notes * (lh + 2), iw, notes * (lh + 2))
            reason_bottom = news[1] - gap
        reason = (ix, body[1], iw, max(0, reason_bottom - body[1]))
        leaves += [("reason", reason), ("journey", journey), ("stats", stats), ("hint", hint)]
        if news:
            leaves.append(("achievements", news))
        out.update(hint=hint, reason=reason, journey=journey, stats=stats, achievements=news, row_h=row_h, rows=rows,
                   max_notes=max_notes)
    leaves += [(f"button{i}", b) for i, b in enumerate(buttons)]
    out.update(body=body, buttons=buttons, leaves=leaves,
               inside=[("panel", panel, (0, 0, w, h)), ("inner", inner, panel)], groups=[])
    return out


SITE_ROW_MIN_H, SITE_ROW_MAX_H = layout_size("scavenge.row_min_h"), layout_size("scavenge.row_max_h")


@layout_cache(32)
def site_popup_layout(width, height, count):
    """The SCAVENGE popup: a title, the stop's minimap ("map": a rectangle, or None when the window has no room for it),
    one row per site of the stop (a button on the left, what the site offers on the right), a SCAVENGE (confirm) and a
    CANCEL button side by side, and a hint line, in a panel centred in the window. "buttons" are the site buttons, then
    SCAVENGE, then CANCEL, in order; "details" are the text rectangles beside the site buttons."""
    base = calculate_layout(width, height)
    w, h, margin, gap, k = base["width"], base["height"], base["margin"], base["gap"], base["k"]
    count = max(1, int(count))
    pw = min(w - 2 * margin, clamp(int(w * 0.55), 440, 820))
    pad = clamp(pw // 32, 12, 20)
    title_h, cancel_h, hint_h, row_gap = max(tpx(28, k), head_box_min()), tpx(32, k), tpx(LINE_H, k), 6
    sgap = tpx(line_gap("scavenge.detail"), k)   # a site's description lines are spaced by layout_sizes.GAPS["scavenge.detail"]: its row is taller by that
    fixed = 2 * pad + title_h + 3 * gap + cancel_h + hint_h
    room = h - 2 * margin - fixed
    row_max = SITE_ROW_MAX_H + (24 if count == 1 else 0)   # a lone site (no other rows to share the height) may have a fourth line of description
    row_h = clamp((room - (count - 1) * row_gap) // count, tpx(SITE_ROW_MIN_H, k) + sgap, tpx(row_max, k) + sgap)
    rows_h = count * row_h + (count - 1) * row_gap
    # The minimap of the stop sits between the title and the site rows. The rows get their height first; the map takes what
    # is left (up to its maximum) and is left out when that is less than its minimum (a small window keeps the plain list).
    map_spare = room - rows_h - gap
    map_max = min(layout_size("site.map_max_h"), int((pw - 2 * pad) * layout_size("site.map_aspect")))   # (plain px)
    map_h = min(map_max, map_spare) if map_spare >= layout_size("site.map_min_h") else 0
    ph = min(h - 2 * margin, fixed + (map_h + gap if map_h else 0) + rows_h)
    panel = ((w - pw) // 2, (h - ph) // 2, pw, ph)
    inner = inset(panel, pad)
    ix, iy, iw, ih = inner
    title = (ix, iy, iw, title_h)
    top = iy + title_h + gap
    map_rect = None
    if map_h:
        map_rect = (ix, top, iw, map_h)
        top += map_h + gap
    btn_w = min(clamp(int(iw * 0.45), tpx(150, k), tpx(300, k)), iw // 2)   # wide enough for "1. Military Inst." at the Normal text size
    sites = tuple((ix, top + i * (row_h + row_gap), btn_w, row_h) for i in range(count))
    details = tuple((ix + btn_w + gap, r[1], iw - btn_w - gap, row_h) for r in sites)
    rows_end = top + count * row_h + (count - 1) * row_gap
    cancel_w = max(label_width(8), clamp(int(iw * 0.30), tpx(110, k), tpx(180, k)))   # SCAVENGE
    pair_x = ix + (iw - (2 * cancel_w + gap)) // 2
    scavenge = (pair_x, rows_end + gap, cancel_w, cancel_h)
    cancel = (pair_x + cancel_w + gap, rows_end + gap, cancel_w, cancel_h)
    hint = (ix, iy + ih - hint_h, iw, hint_h)
    leaves = [("title", title)]
    if map_rect:
        leaves.append(("map", map_rect))
    leaves += [(f"site{i}", r) for i, r in enumerate(sites)] + [(f"detail{i}", r) for i, r in enumerate(details)]
    leaves += [("scavenge", scavenge), ("cancel", cancel), ("hint", hint)]
    return {"size": (w, h), "k": k, "panel": panel, "inner": inner, "title": title, "map": map_rect, "sites": sites,
            "details": details, "scavenge": scavenge, "cancel": cancel, "hint": hint, "buttons": sites + (scavenge, cancel),
            "leaves": leaves,
            "inside": [("panel", panel, (0, 0, w, h)), ("inner", inner, panel)], "groups": []}


CONFIRM_BODY_LINES = 3                      # lines of message in the "are you sure?" popup
CONFIRM_BODY_LINES_LONG = {"daycost": 6, "uninstall": 5, "reset_achievements": 5}    # popups with a longer, changing message (a repair / recovery that costs a survivor)


def confirm_body_lines(action):
    """How many message lines the "are you sure?" popup for `action` has room for (the drawing and buttons.py both ask)."""
    return CONFIRM_BODY_LINES_LONG.get(action, CONFIRM_BODY_LINES)


@layout_cache(32)
def confirm_popup_layout(width, height, body_lines=CONFIRM_BODY_LINES):
    """The "are you sure?" popup (RESTART GAME / TITLE SCREEN / QUIT GAME): a title, a message, YES and NO side by
    side and a hint line, in a small panel centred in the window. "buttons" are YES, then NO, in order."""
    base = calculate_layout(width, height)
    w, h, margin, gap, k = base["width"], base["height"], base["margin"], base["gap"], base["k"]
    lh = tpx(LINE_H, k)
    pw = min(w - 2 * margin, clamp(int(w * 0.52), layout_size("popup.confirm_w_min"), layout_size("popup.confirm_w_max")))   # 19 characters at 24 px (RESET ACHIEVEMENTS?) need about 460
    pad = clamp(pw // 28, 12, 20)
    title_h, btn_h = max(tpx(32, k), head_box_min()), tpx(40, k)
    fixed = 2 * pad + title_h + btn_h + lh + 4 * gap
    line = lh + tpx(line_gap("confirm.text"), k)   # a message line plus layout_sizes.GAPS["confirm.text"]
    body_h = max(lh, min(max(1, int(body_lines)) * line, h - 2 * margin - fixed))
    ph = min(h - 2 * margin, fixed + body_h)
    panel = ((w - pw) // 2, (h - ph) // 2, pw, ph)
    inner = inset(panel, pad)
    ix, iy, iw, ih = inner
    title = (ix, iy, iw, title_h)
    body = (ix, rect_bottom(title) + gap, iw, body_h)
    btn_w = min(clamp(int(iw * 0.38), tpx(110, k), tpx(200, k)), (iw - gap) // 2)
    pair_x = ix + (iw - (2 * btn_w + gap)) // 2
    by = rect_bottom(body) + gap
    yes = (pair_x, by, btn_w, btn_h)
    no = (pair_x + btn_w + gap, by, btn_w, btn_h)
    hint = (ix, iy + ih - lh, iw, lh)
    leaves = [("title", title), ("body", body), ("yes", yes), ("no", no), ("hint", hint)]
    return {"size": (w, h), "k": k, "panel": panel, "inner": inner, "title": title, "body": body, "yes": yes, "no": no,
            "hint": hint, "buttons": (yes, no), "leaves": leaves,
            "inside": [("panel", panel, (0, 0, w, h)), ("inner", inner, panel)], "groups": []}


ABANDON_ROW_MIN_H, ABANDON_ROW_MAX_H = layout_size("abandon.row_min_h"), layout_size("abandon.row_max_h")   # the convoy can hold eight vehicles: the rows may be low in a small window


@layout_cache(32)
def abandon_popup_layout(width, height, count):
    """The "which vehicle to abandon?" popup (a convoy with more vehicles than adult drivers): a title, a two-line
    message, one row per vehicle (a button on the left, the vehicle's figures on the right), an ABANDON (confirm)
    button and a hint line, in a panel centred in the window. "buttons" are the `count` vehicle buttons, then
    ABANDON; "details" are the text rectangles beside the vehicle buttons. There is no CANCEL: the choice is forced."""
    base = calculate_layout(width, height)
    w, h, margin, gap, k = base["width"], base["height"], base["margin"], base["gap"], base["k"]
    count = max(1, int(count))
    lh = tpx(LINE_H, k)
    pw = min(w - 2 * margin, clamp(int(w * 0.80), 520, 1000))   # wide: the figures beside each vehicle get the larger font on two lines
    pad = clamp(pw // 32, 12, 20)
    title_h, confirm_h, hint_h, message_h, row_gap = max(tpx(28, k), head_box_min()), tpx(32, k), lh, 2 * lh + tpx(line_gap("abandon.message"), k), 4
    fixed = 2 * pad + title_h + message_h + confirm_h + hint_h + 4 * gap
    room = h - 2 * margin - fixed
    row_h = clamp((room - (count - 1) * row_gap) // count, tpx(ABANDON_ROW_MIN_H, k), tpx(ABANDON_ROW_MAX_H, k))
    ph = min(h - 2 * margin, fixed + count * row_h + (count - 1) * row_gap)
    panel = ((w - pw) // 2, (h - ph) // 2, pw, ph)
    inner = inset(panel, pad)
    ix, iy, iw, ih = inner
    title = (ix, iy, iw, title_h)
    message = (ix, iy + title_h + gap, iw, message_h)
    top = message[1] + message_h + gap
    btn_w = min(clamp(int(iw * 0.40), tpx(150, k), tpx(240, k)), iw // 2)
    rows = tuple((ix, top + i * (row_h + row_gap), btn_w, row_h) for i in range(count))
    details = tuple((ix + btn_w + gap, r[1], iw - btn_w - gap, row_h) for r in rows)
    rows_end = top + count * row_h + (count - 1) * row_gap
    confirm_w = clamp(int(iw * 0.36), tpx(140, k), tpx(240, k))
    confirm = (ix + (iw - confirm_w) // 2, rows_end + gap, confirm_w, confirm_h)
    hint = (ix, iy + ih - hint_h, iw, hint_h)
    leaves = [("title", title), ("message", message)]
    leaves += [(f"vehicle{i}", r) for i, r in enumerate(rows)] + [(f"detail{i}", r) for i, r in enumerate(details)]
    leaves += [("confirm", confirm), ("hint", hint)]
    return {"size": (w, h), "k": k, "panel": panel, "inner": inner, "title": title, "message": message,
            "rows": rows, "details": details, "confirm": confirm, "hint": hint, "buttons": rows + (confirm,),
            "leaves": leaves,
            "inside": [("panel", panel, (0, 0, w, h)), ("inner", inner, panel)], "groups": []}

"""Layouts of the pause menu and its pages: menu, difficulty, settings, credits and instructions (no pygame).
"""
from layout_sizes import layout_size, line_gap

from .frame_layout import screen_frame
from .geometry_layout import (button_min_h, head_box_min, LINE_H, buttons_in_row, clamp, label_width, layout_cache, rect_bottom,
                              rect_right, tpx)


TEXT_ROW_H = 20             # a one-line text row (subtitle, note, heading): 16 px pixel text needs more than LINE_H (16)
HEAD_GAP = layout_size("gap.head_below")                 # settings screen: the gap under a section heading (DISPLAY & SOUNDS, GAMEPLAY & CONTROLS, ACCESSIBILITY)
NOTES_GAP = layout_size("menu.notes_gap")   # extra space between the difficulty cards and the notes under them (layout_sizes.SIZES)
NOTES_H = 4 * LINE_H         # the two difficulty notes under the menu cards
MENU_CARD_MIN_H, MENU_CARD_MAX_H, MENU_CARD_MAX_W = (layout_size("menu.card_min_h"), layout_size("menu.card_max_h"),
                                                      layout_size("menu.card_max_w"))   # layout_sizes.SIZES
MENU_ITEMS = ("settings", "instructions", "saves", "mute")                # the pause menu's buttons, top to bottom ...
MENU_RUN_ITEMS = ("restart", "title")                            # ... plus these two while a run is in progress
MENU_TITLE_ITEMS = ("achievements", "credits")                   # ... or ACHIEVEMENTS and CREDITS instead, in the menu opened from the title screen
MENU_LAST_ITEMS = ("quit",)                                      # ... and always QUIT GAME at the bottom
MENU_ITEM_MAX_H = layout_size("menu.item_max_h")   # layout_sizes.SIZES


# ---- Menu --------------------------------------------------------------------------------------------------------
@layout_cache(64)
def menu_card_layout(card, k=1.0, stacked=False):
    """Inside one difficulty card: the name, the body for the stats text and the select button.

    `stacked` is the narrow (portrait) layout of the difficulty screen, where each card is wide and short: the name and the
    select button share one row at the top of the card, and the body (stats + blurb) gets the full width below it."""
    x, y, w, h = card
    cp = tpx(10, k)
    if stacked:
        name_h = max(tpx(26, k), head_box_min())
        btn_h = max(tpx(layout_size("menu.stack_button_h"), k), button_min_h())
        head_h = max(name_h, btn_h)
        bw = max(1, min(max(tpx(160, k), label_width(10)), w // 2))   # wide enough for "Extra Hard" (10 letters), but never over half the card
        name = (x + cp, y + cp, max(1, w - 3 * cp - bw), head_h)
        button = (x + w - cp - bw, y + cp + (head_h - btn_h) // 2, bw, btn_h)
        body_y = rect_bottom(name) + 4
        body = (x + cp, body_y, w - 2 * cp, max(0, y + h - cp - body_y))
        return {"name": name, "body": body, "button": button}
    name_h = max(tpx(34 if h >= tpx(230, k) else 26, k), head_box_min())
    name = (x + cp, y + cp, w - 2 * cp, name_h)
    btn_h = clamp(int(h * 0.15), max(tpx(26, k), button_min_h()), max(tpx(layout_size("menu.card_button_max_h"), k), button_min_h()))   # grows with the card
    bw = min(w - 2 * cp, tpx(220, k))
    button = (x + (w - bw) // 2, y + h - cp - btn_h, bw, btn_h)
    body_y = rect_bottom(name) + 4
    body = (x + cp, body_y, w - 2 * cp, max(0, button[1] - 6 - body_y))
    return {"name": name, "body": body, "button": button}


SETUP_SANDBOX_W = 200       # the SANDBOX button of the new-game step (text-scaled px)


@layout_cache(16)
def difficulty_layout(width, height, setup=False):
    """Rectangles of the difficulty screen: header, subtitle, three difficulty cards, notes and BACK.

    `setup` is the new-game step (Game.setup_difficulty: background -> difficulty -> START GAME). It keeps the cards,
    notes and BACK where they are, and adds "sandbox" (the SANDBOX button, in a row of its own above the cards, right-aligned
    with the last card; the subtitle gets the rest of that row) and "start" (START GAME, centred at the bottom and
    taller and wider than BACK; the cards and notes stop above it). Both are None when `setup` is False."""
    f = screen_frame(width, height)
    gap, inner, header, panel, k = f["gap"], f["inner"], f["header"], f["panel"], f["k"]
    lh, notes_h = tpx(TEXT_ROW_H, k), tpx(NOTES_H, k) + 4 * tpx(line_gap("difficulty.text"), k)   # the notes are up to four lines, spaced by layout_sizes.GAPS["difficulty.text"]
    # A narrow window (taller than it is wide) stacks the cards: EASY, then NORMAL, then HARD, each as wide as the panel.
    stacked = height > width
    if stacked:
        card_w = max(1, min(inner[2], tpx(MENU_CARD_MAX_W, k)))
        x0 = inner[0] + (inner[2] - card_w) // 2
        cards_right = x0 + card_w
    else:
        card_w = max(1, min((inner[2] - 2 * gap) // 3, tpx(MENU_CARD_MAX_W, k)))
        x0 = inner[0] + (inner[2] - (3 * card_w + 2 * gap)) // 2
        cards_right = x0 + 3 * card_w + 2 * gap

    sandbox = start = hint = setup_back = None
    row_y = rect_bottom(header) + layout_size("gap.subtitle_offset")
    if setup:
        from . import lore_layout   # (imported here: the layout package imports this module first)
        row_h = max(lh, f["btn_h"])
        sandbox_w = min(max(tpx(SETUP_SANDBOX_W, k), label_width(12)), max(1, (cards_right - inner[0]) // 3))   # up to SANDBOX MODE
        sandbox = (cards_right - sandbox_w, row_y, sandbox_w, row_h)
        subtitle = (inner[0], row_y, max(1, sandbox[0] - gap - inner[0]), row_h)
        # BACK, the start button and the key hint sit exactly where the lore screen has them (the same for the
        # background screen), so the three new-game screens are consistent.
        lore = lore_layout(width, height)
        start, setup_back, hint = tuple(lore["start"]), tuple(lore["back"]), tuple(lore["hint"])
        bottom = min(start[1], hint[1]) - gap
        # The panel ends where the lore (and background) screen's panel ends, above the key hint, not at the window's bottom margin.
        panel = (panel[0], panel[1], panel[2], max(0, rect_bottom(lore["panel"]) - panel[1]))
    else:
        row_h = lh
        subtitle = (inner[0], row_y, inner[2], lh)
        bottom = f["button_row"][1] - gap
    top = rect_bottom(subtitle) + gap
    avail = bottom - top

    notes_gap = gap + tpx(NOTES_GAP, k)   # more room between the cards and the two notes than between other items
    if stacked:
        stack_h = lambda with_n: (avail - 2 * gap - (notes_h + notes_gap if with_n else 0)) // 3   # one card's height
        with_notes = stack_h(True) >= tpx(layout_size("menu.stack_card_min_h"), k)
        card_h = max(0, min(stack_h(with_notes), tpx(layout_size("menu.stack_card_max_h"), k)))
        cards = tuple((x0, top + i * (card_h + gap), card_w, card_h) for i in range(3))
        notes_y = top + 3 * card_h + 2 * gap + notes_gap
        notes = (inner[0], notes_y, inner[2], notes_h) if with_notes else None
    else:
        with_notes = avail - notes_h - notes_gap >= tpx(MENU_CARD_MIN_H, k)
        card_h = min(avail - (notes_h + notes_gap if with_notes else 0), tpx(MENU_CARD_MAX_H, k))
        card_h = max(0, card_h)
        cards = tuple((x0 + i * (card_w + gap), top, card_w, card_h) for i in range(3))
        notes = (inner[0], top + card_h + notes_gap, inner[2], notes_h) if with_notes else None

    _, right = buttons_in_row(f["button_row"], [], [tpx(layout_size("button.back_w"), k)], gap)
    leaves = [("header", header), ("subtitle", subtitle)]
    leaves += [(f"card{i}", c) for i, c in enumerate(cards)]
    if notes:
        leaves.append(("notes", notes))
    back = setup_back if setup else right[0]
    leaves.append(("back", back))
    if setup:
        leaves += [("sandbox", sandbox), ("start", start), ("hint", hint)]
    difficulty_buttons = tuple(menu_card_layout(c, k, stacked)["button"] for c in cards)
    inside = [(f"card{i}_button", b, cards[i]) for i, b in enumerate(difficulty_buttons)]
    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "subtitle": subtitle,
        "cards": cards, "stacked": stacked, "difficulty_buttons": difficulty_buttons, "notes": notes,
        "back": back, "sandbox": sandbox, "start": start, "hint": hint,
        "leaves": leaves, "inside": inside,
    }


@layout_cache(16)
def menu_layout(width, height, in_run=False):
    """Rectangles of the pause menu: header and a centred column of buttons in "items" order (SETTINGS,
    INSTRUCTIONS, SAVE / LOAD, MUTE MUSIC and, when `in_run` (a run has started), RESTART GAME and TITLE SCREEN, or
    ACHIEVEMENTS and CREDITS when not, then QUIT GAME), plus BACK in the button row."""
    f = screen_frame(width, height)
    gap, inner, header, body, panel, k = f["gap"], f["inner"], f["header"], f["body"], f["panel"], f["k"]
    names = MENU_ITEMS + (MENU_RUN_ITEMS if in_run else MENU_TITLE_ITEMS) + MENU_LAST_ITEMS
    count = len(names)
    item_gap = min(gap, layout_size("gap.item_max"))
    item_h = clamp((body[3] - (count - 1) * item_gap) // count, tpx(20, k), tpx(MENU_ITEM_MAX_H, k))
    item_w = min(body[2], clamp(int(body[2] * 0.45), tpx(200, k), tpx(340, k)))
    column_h = count * item_h + (count - 1) * item_gap
    x = body[0] + (body[2] - item_w) // 2
    y0 = body[1] + max(0, (body[3] - column_h) // 2)
    items = tuple((x, y0 + i * (item_h + item_gap), item_w, item_h) for i in range(count))
    _, right = buttons_in_row(f["button_row"], [], [tpx(layout_size("button.back_w"), k)], gap)
    leaves = [("header", header)] + list(zip(names, items)) + [("back", right[0])]
    inside = [(name, rect, body) for name, rect in zip(names, items)]
    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "body": body,
        "items": items, **dict(zip(names, items)), "back": right[0],
        "leaves": leaves, "inside": inside,
    }


SAVE_SLOTS = 3   # savegame.SLOT_COUNT (repeated here: the layout package imports nothing but geometry)


@layout_cache(16)
def saves_layout(width, height):
    """Rectangles of the SAVE / LOAD page of the pause menu: header, one card per save slot (a text area on the left,
    then SAVE, LOAD and DELETE buttons on the right), a one-line note under the cards and BACK in the button row."""
    f = screen_frame(width, height)
    gap, header, body, panel, k = f["gap"], f["header"], f["body"], f["panel"], f["k"]
    lh = tpx(LINE_H, k)
    note = (body[0], rect_bottom(body) - lh, body[2], lh)
    card_gap = min(gap, layout_size("gap.item_max"))
    top = body[1]
    avail = max(0, note[1] - gap - top)
    card_h = clamp((avail - (SAVE_SLOTS - 1) * card_gap) // SAVE_SLOTS, tpx(28, k), tpx(layout_size("saves.card_max_h"), k))
    pad = tpx(8, k)
    btn_h = max(1, min(tpx(layout_size("saves.button_h"), k), card_h - 2 * pad))
    btn_w = max(label_width(7), clamp(int(body[2] * 0.14), tpx(layout_size("saves.button_min_w"), k), tpx(layout_size("saves.button_max_w"), k)))   # CONFIRM (7 letters, the longest label these buttons show)
    slots, leaves, inside = [], [("header", header)], []
    for i in range(SAVE_SLOTS):
        card = (body[0], top + i * (card_h + card_gap), body[2], card_h)
        y = card[1] + (card_h - btn_h) // 2
        delete = (rect_right(card) - pad - btn_w, y, btn_w, btn_h)
        load = (delete[0] - gap - btn_w, y, btn_w, btn_h)
        save = (load[0] - gap - btn_w, y, btn_w, btn_h)
        info = (card[0] + pad, card[1], max(1, save[0] - gap - card[0] - pad), card_h)
        slots.append({"card": card, "info": info, "save": save, "load": load, "delete": delete})
        inside.append((f"card{i}", card, body))
        leaves += [(f"info{i}", info), (f"save{i}", save), (f"load{i}", load), (f"delete{i}", delete)]
    _, right = buttons_in_row(f["button_row"], [], [tpx(layout_size("button.back_w"), k)], gap)
    leaves += [("note", note), ("back", right[0])]
    inside.append(("note", note, body))
    return {"size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "body": body,
            "slots": tuple(slots), "note": note, "back": right[0], "leaves": leaves, "inside": inside}


SETTINGS_COMPACT_ROW_H = layout_size("settings.compact_row_h")  # settings: below this single-column row height (text-scaled px) the compact two-column layout is used


def _compact_settings_layout(f, lh):
    """The settings page for a short window. Same keys as the single-column layout, but rows share a line:
    music volume | sound effects; (the volumes note); text size | fullscreen; difficulty | keyboard focus;
    high contrast | colour-blind palette | reduce motion. "compact" is True so the drawing uses the short labels."""
    gap, header, body, panel, k = f["gap"], f["header"], f["body"], f["panel"], f["k"]
    # Four rows (volumes, text size / fullscreen, difficulty / keyboard focus, accessibility), the note, three headings
    # (a text row + 4 px padding + HEAD_GAP each) and four section gaps. Gaps shrink in steps, like the single column.
    row_h = tpx(14, k)
    section_gap = min(gap, 3)
    for section_gap, min_row in ((gap, tpx(24, k)), (min(gap, 4), tpx(22, k)), (min(gap, 4), tpx(18, k)),
                                 (min(gap, 3), tpx(14, k))):
        fixed = 4 * section_gap + 4 * lh + 3 * (HEAD_GAP + layout_size("pad.head_text"))
        row_h = clamp((body[3] - fixed) // 4, min_row, tpx(layout_size("settings.row_max_h"), k))
        if (body[3] - fixed) // 4 >= min_row:
            break

    half_w = (body[2] - gap) // 2
    third_w = (body[2] - 2 * gap) // 3

    def halves(y):
        return (body[0], y, half_w, row_h), (body[0] + half_w + gap, y, body[2] - half_w - gap, row_h)

    def thirds(y):
        return tuple((body[0] + i * (third_w + gap), y, third_w if i < 2 else body[2] - 2 * (third_w + gap), row_h)
                     for i in range(3))

    def label_and_button(row, button_w):
        return ((row[0], row[1], row[2] - button_w - gap, row_h),
                (rect_right(row) - button_w, row[1], button_w, row_h))

    def volume_row(row):   # label | minus | bar | plus
        label_w = clamp(int(row[2] * 0.32), tpx(70, k), tpx(150, k))
        button_w = min(tpx(35, k), max(tpx(26, k), int(row[2] * 0.08)))
        label = (row[0], row[1], label_w, row_h)
        minus = (rect_right(label) + gap, row[1], button_w, row_h)
        plus = (rect_right(row) - button_w, row[1], button_w, row_h)
        bar_h = max(2, min(14, row_h - 8))
        bar_x = rect_right(minus) + gap
        bar = (bar_x, row[1] + (row_h - bar_h) // 2, max(1, plus[0] - gap - bar_x), bar_h)
        return label, minus, bar, plus

    display_head = (body[0], body[1], body[2], lh + layout_size("pad.head_text"))
    row, sfx_row = halves(rect_bottom(display_head) + HEAD_GAP)
    label, minus, bar, plus = volume_row(row)
    sfx_label, sfx_minus, sfx_bar, sfx_plus = volume_row(sfx_row)
    note = (body[0], rect_bottom(row) + section_gap, body[2], lh)

    size_w = max(label_width(11), clamp(int(half_w * 0.34), tpx(100, k), tpx(150, k)))   # EXTRA LARGE
    toggle_w = clamp(int(half_w * 0.30), tpx(60, k), tpx(100, k))
    textsize_row, fullscreen_row = halves(rect_bottom(note) + section_gap)
    textsize_label, textsize = label_and_button(textsize_row, size_w)
    fullscreen_label, fullscreen = label_and_button(fullscreen_row, toggle_w)

    gameplay_head = (body[0], rect_bottom(textsize_row) + section_gap, body[2], lh + layout_size("pad.head_text"))
    difficulty_row, keyfocus_row = halves(rect_bottom(gameplay_head) + HEAD_GAP)
    difficulty_label, difficulty = label_and_button(difficulty_row, size_w)
    keyfocus_label, keyfocus = label_and_button(keyfocus_row, toggle_w)

    access = (body[0], rect_bottom(difficulty_row) + section_gap, body[2], lh + layout_size("pad.head_text"))
    contrast_row, colorblind_row, motion_row = thirds(rect_bottom(access) + HEAD_GAP)
    access_w = clamp(int(third_w * 0.26), tpx(54, k), tpx(90, k))
    contrast_label, contrast = label_and_button(contrast_row, access_w)
    colorblind_label, colorblind = label_and_button(colorblind_row, access_w)
    motion_label, motion = label_and_button(motion_row, access_w)

    _, right = buttons_in_row(f["button_row"], [], [tpx(layout_size("button.back_w"), k)], gap)
    back = right[0]

    parts = {
        "display_head": display_head, "label": label, "minus": minus, "bar": bar, "plus": plus,
        "sfx_label": sfx_label, "sfx_minus": sfx_minus, "sfx_bar": sfx_bar, "sfx_plus": sfx_plus, "note": note,
        "textsize_label": textsize_label, "textsize": textsize,
        "fullscreen_label": fullscreen_label, "fullscreen": fullscreen,
        "gameplay_head": gameplay_head, "difficulty_label": difficulty_label, "difficulty": difficulty,
        "keyfocus_label": keyfocus_label, "keyfocus": keyfocus, "access": access,
        "contrast_label": contrast_label, "contrast": contrast,
        "colorblind_label": colorblind_label, "colorblind": colorblind,
        "motion_label": motion_label, "motion": motion,
    }
    leaves = [("header", header)] + list(parts.items()) + [("back", back)]
    inside = [(name, rect, body) for name, rect in (
        ("display_head", display_head), ("row", row), ("sfx_row", sfx_row), ("note", note),
        ("textsize_row", textsize_row), ("fullscreen_row", fullscreen_row), ("gameplay_head", gameplay_head),
        ("difficulty_row", difficulty_row), ("keyfocus_row", keyfocus_row), ("access", access),
        ("contrast_row", contrast_row), ("colorblind_row", colorblind_row), ("motion_row", motion_row))]
    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "body": body, "compact": True,
        "row": row, "sfx_row": sfx_row, "textsize_row": textsize_row, "fullscreen_row": fullscreen_row,
        "difficulty_row": difficulty_row, "keyfocus_row": keyfocus_row, "contrast_row": contrast_row,
        "colorblind_row": colorblind_row, "motion_row": motion_row, **parts, "back": back,
        "leaves": leaves, "inside": inside,
    }


@layout_cache(16)
def settings_layout(width, height):
    """Settings layout, in three sections: DISPLAY & SOUNDS (music volume and sound-effect volume, each minus / bar / plus, then the
    text size and fullscreen rows), GAMEPLAY & CONTROLS (difficulty) and ACCESSIBILITY (high contrast, colour-blind palette, reduce
    motion). Every row is a label on the left and its button on the right; the row height shrinks (to a minimum)
    when the window is short, so that all rows fit."""

    f = screen_frame(width, height)
    gap, inner, header, body, panel, k = (
        f["gap"], f["inner"], f["header"], f["body"], f["panel"], f["k"]
    )

    lh = tpx(TEXT_ROW_H, k)   # the note and the three section heading rows

    # A short window: when the single-column rows would get smaller than SETTINGS_COMPACT_ROW_H they are put side by
    # side instead (see _compact_settings_layout), which leaves room for taller, readable rows.
    single_column_row = (body[3] - (4 * gap + 5 * min(gap, layout_size("gap.row_max")) + 4 * lh + 3 * (HEAD_GAP + layout_size("pad.head_text")))) // 9
    if single_column_row < tpx(SETTINGS_COMPACT_ROW_H, k):
        return _compact_settings_layout(f, lh)

    # Eight rows (music volume, sound-effect volume, text size, fullscreen, difficulty, three accessibility toggles)
    # share what is left of the body once the one-line note, the three section headings and the gaps are taken off:
    # four section gaps (above the note, below it, above GAMEPLAY & CONTROLS, above ACCESSIBILITY), four row gaps
    # (music / effects, text size / fullscreen, two among the accessibility rows) and three headings, each a text row
    # plus 4 px below it (HEAD_GAP) and 4 px of padding inside.
    # A short window gives way in steps, the first that fits wins: comfortable gaps and rows of at least 20, tighter
    # gaps, smaller rows (16), and finally the smallest rows (14). Only the last step can leave the page overflowing.
    row_h = None
    for section_gap, row_gap, min_row in ((gap, min(gap, layout_size("gap.row_max")), tpx(20, k)),
                                          (min(gap, 4), min(gap, 3), tpx(20, k)),
                                          (min(gap, 4), min(gap, 3), tpx(16, k)),
                                          (min(gap, 3), min(gap, 2), tpx(14, k))):
        fixed = 4 * section_gap + 5 * row_gap + 4 * lh + 3 * (HEAD_GAP + layout_size("pad.head_text"))
        row_h = clamp((body[3] - fixed) // 9, min_row, tpx(layout_size("settings.row_max_h"), k))
        if (body[3] - fixed) // 9 >= min_row:
            break

    # DISPLAY & SOUNDS HEADING
    display_head = (body[0], body[1], body[2], lh + layout_size("pad.head_text"))

    # MUSIC VOLUME ROW
    row = (body[0], rect_bottom(display_head) + HEAD_GAP, body[2], row_h)

    label_w = max(label_width(14), clamp(int(row[2] * 0.22), tpx(90, k), tpx(200, k)))   # SOUND EFFECTS / EFFECTS VOLUME
    label = (row[0], row[1], label_w, row_h)

    button_w = min(tpx(35, k), max(tpx(26, k), int(row[2] * 0.08)))

    minus = (rect_right(label) + gap, row[1], button_w, row_h)
    plus = (rect_right(row) - button_w, row[1], button_w, row_h)

    bar_h = min(14, row_h - 8)
    bar_x = rect_right(minus) + gap
    bar = (bar_x, row[1] + (row_h - bar_h) // 2, max(1, plus[0] - gap - bar_x), bar_h)

    # SOUND EFFECT VOLUME ROW: the same shape as the music row (label, minus, bar, plus)
    sfx_row = (body[0], rect_bottom(row) + row_gap, body[2], row_h)
    sfx_label = (sfx_row[0], sfx_row[1], label_w, row_h)
    sfx_minus = (rect_right(sfx_label) + gap, sfx_row[1], button_w, row_h)
    sfx_plus = (rect_right(sfx_row) - button_w, sfx_row[1], button_w, row_h)
    sfx_bar_x = rect_right(sfx_minus) + gap
    sfx_bar = (sfx_bar_x, sfx_row[1] + (row_h - bar_h) // 2, max(1, sfx_plus[0] - gap - sfx_bar_x), bar_h)

    note = (body[0], rect_bottom(sfx_row) + section_gap, body[2], lh)   # one line: both volumes as percentages

    # TEXT SIZE ROW: label on the left, a button showing the current level on the right
    size_w = max(label_width(11), clamp(int(row[2] * 0.20), tpx(110, k), tpx(170, k)))   # EXTRA LARGE
    textsize_row = (body[0], rect_bottom(note) + section_gap, body[2], row_h)
    textsize_label = (textsize_row[0], textsize_row[1], textsize_row[2] - size_w - gap, row_h)
    textsize = (rect_right(textsize_row) - size_w, textsize_row[1], size_w, row_h)

    toggle_w = clamp(int(row[2] * 0.14), tpx(layout_size("settings.toggle_min_w"), k), tpx(layout_size("settings.toggle_max_w"), k))

    # FULLSCREEN ROW: label on the left, an ON / OFF button on the right
    fullscreen_row = (body[0], rect_bottom(textsize_row) + row_gap, body[2], row_h)
    fullscreen_label = (fullscreen_row[0], fullscreen_row[1], fullscreen_row[2] - toggle_w - gap, row_h)
    fullscreen = (rect_right(fullscreen_row) - toggle_w, fullscreen_row[1], toggle_w, row_h)

    # GAMEPLAY & CONTROLS: heading, then the difficulty row
    gameplay_head = (body[0], rect_bottom(fullscreen_row) + section_gap, body[2], lh + layout_size("pad.head_text"))
    difficulty_row = (body[0], rect_bottom(gameplay_head) + HEAD_GAP, body[2], row_h)
    difficulty_label = (difficulty_row[0], difficulty_row[1], difficulty_row[2] - size_w - gap, row_h)
    difficulty = (rect_right(difficulty_row) - size_w, difficulty_row[1], size_w, row_h)

    # KEYBOARD FOCUS ROW: label on the left, an ON / OFF button on the right
    keyfocus_row = (body[0], rect_bottom(difficulty_row) + row_gap, body[2], row_h)
    keyfocus_label = (keyfocus_row[0], keyfocus_row[1], keyfocus_row[2] - toggle_w - gap, row_h)
    keyfocus = (rect_right(keyfocus_row) - toggle_w, keyfocus_row[1], toggle_w, row_h)

    # ACCESSIBILITY
    access = (body[0], rect_bottom(keyfocus_row) + section_gap, body[2], lh + layout_size("pad.head_text"))

    rows = []
    y = rect_bottom(access) + HEAD_GAP

    for _ in range(3):
        rows.append((body[0], y, body[2], row_h))
        y += row_h + row_gap

    contrast_row, colorblind_row, motion_row = rows

    contrast_label = (contrast_row[0], contrast_row[1], contrast_row[2] - toggle_w - gap, row_h)
    contrast = (rect_right(contrast_row) - toggle_w, contrast_row[1], toggle_w, row_h)

    colorblind_label = (colorblind_row[0], colorblind_row[1], colorblind_row[2] - toggle_w - gap, row_h)
    colorblind = (rect_right(colorblind_row) - toggle_w, colorblind_row[1], toggle_w, row_h)

    motion_label = (motion_row[0], motion_row[1], motion_row[2] - toggle_w - gap, row_h)
    motion = (rect_right(motion_row) - toggle_w, motion_row[1], toggle_w, row_h)

    # BACK BUTTON
    _, right = buttons_in_row(f["button_row"], [], [tpx(layout_size("button.back_w"), k)], gap)

    leaves = [
        ("header", header),
        ("display_head", display_head),
        ("label", label),
        ("minus", minus),
        ("bar", bar),
        ("plus", plus),
        ("sfx_label", sfx_label),
        ("sfx_minus", sfx_minus),
        ("sfx_bar", sfx_bar),
        ("sfx_plus", sfx_plus),
        ("note", note),
        ("textsize_label", textsize_label),
        ("textsize", textsize),
        ("fullscreen_label", fullscreen_label),
        ("fullscreen", fullscreen),
        ("gameplay_head", gameplay_head),
        ("difficulty_label", difficulty_label),
        ("difficulty", difficulty),
        ("keyfocus_label", keyfocus_label),
        ("keyfocus", keyfocus),
        ("access", access),
        ("contrast_label", contrast_label),
        ("contrast", contrast),
        ("colorblind_label", colorblind_label),
        ("colorblind", colorblind),
        ("motion_label", motion_label),
        ("motion", motion),
        ("back", right[0]),
    ]

    inside = [
        ("display_head", display_head, body),
        ("row", row, body),
        ("sfx_row", sfx_row, body),
        ("note", note, body),
        ("textsize_row", textsize_row, body),
        ("fullscreen_row", fullscreen_row, body),
        ("gameplay_head", gameplay_head, body),
        ("difficulty_row", difficulty_row, body),
        ("keyfocus_row", keyfocus_row, body),
        ("access", access, body),
        ("contrast_row", contrast_row, body),
        ("colorblind_row", colorblind_row, body),
        ("motion_row", motion_row, body),
    ]

    return {
        "size": f["size"],
        "k": k,
        "hud": f["hud"],
        "panel": panel,
        "header": header,
        "body": body,
        "compact": False,
        "display_head": display_head,
        "gameplay_head": gameplay_head,
        "row": row,
        "label": label,
        "minus": minus,
        "bar": bar,
        "plus": plus,
        "sfx_row": sfx_row,
        "sfx_label": sfx_label,
        "sfx_minus": sfx_minus,
        "sfx_bar": sfx_bar,
        "sfx_plus": sfx_plus,
        "note": note,
        "textsize_row": textsize_row,
        "textsize_label": textsize_label,
        "textsize": textsize,
        "fullscreen_row": fullscreen_row,
        "fullscreen_label": fullscreen_label,
        "fullscreen": fullscreen,
        "difficulty_row": difficulty_row,
        "difficulty_label": difficulty_label,
        "difficulty": difficulty,
        "keyfocus_row": keyfocus_row,
        "keyfocus_label": keyfocus_label,
        "keyfocus": keyfocus,
        "access": access,
        "contrast_row": contrast_row,
        "contrast_label": contrast_label,
        "contrast": contrast,
        "colorblind_row": colorblind_row,
        "colorblind_label": colorblind_label,
        "colorblind": colorblind,
        "motion_row": motion_row,
        "motion_label": motion_label,
        "motion": motion,
        "back": right[0],
        "leaves": leaves,
        "inside": inside,
    }


@layout_cache(16)
def credits_layout(width, height):
    """Rectangles of the credits screen: header, the text area (centred, at most 850 px wide) and the button row:
    PREVIOUS / NEXT (they turn the credits pages, buttons.py shows them only when there is more than one page) and BACK."""
    f = screen_frame(width, height)
    inner, header, body, panel, k = f["inner"], f["header"], f["body"], f["panel"], f["k"]
    text_w = min(body[2], tpx(layout_size("credits.text_max_w"), k))
    text = (body[0] + (body[2] - text_w) // 2, body[1], text_w, body[3])
    bw = clamp(int(inner[2] * 0.22), tpx(110, k), tpx(170, k))
    _, right = buttons_in_row(f["button_row"], [], [bw, bw, tpx(layout_size("button.back_w"), k)], f["gap"])
    leaves = [("header", header), ("text", text), ("prev", right[0]), ("next", right[1]), ("back", right[2])]
    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "body": body, "text": text,
        "prev": right[0], "next": right[1], "back": right[2], "leaves": leaves, "inside": [],
    }


@layout_cache(16)
def instructions_layout(width, height):
    """Rectangles of the instructions screen: title, page indicator, text body, three buttons.

    "columns" are the (x, width) text columns of page 1 (mission | controls); page 2 uses one full-width column.
    """
    f = screen_frame(width, height)
    gap, inner, header, body, k = f["gap"], f["inner"], f["header"], f["body"], f["k"]
    page_w = tpx(layout_size("instructions.page_w"), k)   # "Page 1 / 5" is 160 px wide in the 16 px font
    title = (header[0], header[1], header[2] - page_w - gap, header[3])
    page = (rect_right(title) + gap, header[1], page_w, header[3])
    bw = max(label_width(13), clamp(int(inner[2] * 0.22), tpx(layout_size("instructions.button_min_w"), k), tpx(layout_size("instructions.button_max_w"), k)))   # PREVIOUS PAGE in 16 px text, at every text size
    backw = clamp(int(inner[2] * layout_size("button.std_share")), tpx(layout_size("button.std_min_w"), k), tpx(layout_size("button.std_max_w"), k))
    _, right = buttons_in_row(f["button_row"], [], [bw, bw, backw], gap)

    left_w = int(body[2] * layout_size("instructions.left_share"))
    col_gap = layout_size("instructions.col_gap")
    columns = ((body[0], left_w), (body[0] + left_w + col_gap, body[2] - left_w - col_gap))
    leaves = [("title", title), ("page", page), ("body", body),
              ("prev", right[0]), ("next", right[1]), ("back", right[2])]
    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": f["panel"], "title": title, "page": page, "body": body,
        "prev": right[0], "next": right[1], "back": right[2], "columns": columns,
        "leaves": leaves, "inside": [],
    }

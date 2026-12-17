"""The remaining screens of THE LAST CONVOY: pause menu, difficulty, settings, map, title, lore and the victory /
game over popup. Drawing only. (The credits screen is ui/credits_screen.py, the "are you sure?" popup ui/confirm_popup.py.)"""
import pygame

from widgets import PIX, draw_frame, draw_panel

import savegame
import settings_store
import data.story_data as story
from layout.menus_layout import saves_layout
from .common import CARD_BG, draw_paragraph, SCREEN_BG
from .convoy_ui import draw_scene_art
from .credits_screen import draw_credits_screen   # noqa: F401  (it used to live here; kept for old imports)
from config import DIFFICULTIES, DIFFICULTY_ORDER, LORE_CURSOR_BLINK_MS, SECRET_DIFFICULTY, difficulty_names
from layout_sizes import line_gap
from layout import (
    END_STAT_ROWS, LINE_H, difficulty_layout, lore_layout, map_layout, menu_card_layout, menu_layout,
    popup_layout, settings_layout, title_layout,
)
from .map_system import draw_map, draw_map_info
from theme import ACCESS, BLUE, DARK, GREEN, MUTED, PANEL, PANEL_LIGHT, RED, WHITE, YELLOW
from theme import ANTIALIAS
from textscale import text_k, tpx
from widgets import (
    element_font, ellipsize, draw_bar, draw_heading, draw_lines, draw_text, fit_paragraph, fit_text, fit_variants,
    pick_font, text_in_rect, wrap_pixels,
)


def draw_menu_screen(surface, game, buttons):
    """The pause menu: SETTINGS, INSTRUCTIONS, DIFFICULTY and MUTE MUSIC (plus RESTART GAME and TITLE SCREEN during a
    run) and QUIT GAME in a column, plus BACK. The heading says PAUSED during a run, MENU before one. The buttons (with their rectangles from menu_layout) are given;
    MUTE MUSIC is shown pressed while muted. RESTART / TITLE SCREEN / QUIT GAME ask first in the "are you sure?"
    popup (ui/confirm_popup.py)."""
    if game.menu_page == "saves":
        draw_saves_page(surface, game, buttons)
        return
    g = menu_layout(*surface.get_size(), game.started)
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "PAUSED" if game.started else "MENU", g["header"], element="menu.heading")
    for button in buttons:
        button.draw(surface, selected=button.label == "UNMUTE MUSIC" and game.music_muted)   # shown pressed while muted


def _slot_lines(number, summary, pending):
    """(title, colour, detail, detail colour) of one save slot's card. `pending` is the (kind, slot) waiting for a
    second press, if any; it replaces the detail with a yellow question."""
    if summary is None:
        title, colour, detail, detail_colour = f"SLOT {number}: EMPTY", MUTED, "Nothing saved here.", MUTED
    elif summary["damaged"]:
        title, colour = f"SLOT {number}: CANNOT BE LOADED", RED
        detail, detail_colour = summary.get("reason") or "The file is damaged.", MUTED
    else:
        title, colour = f"SLOT {number}: DAY {summary['day']} - {summary['location']}", WHITE
        extra = ", sandbox" if summary["sandbox"] else ""
        background = f"{summary['background']}: " if summary.get("background") else ""
        # Two paragraphs (the "\n"): what is saved, then when. draw_saves_page wraps each one on its own, so the date and
        # time stay together on a line of their own.
        detail = (f"{background}{summary['survivors']} survivors, {summary['vehicles']} vehicles, "
                  f"{summary['difficulty']}{extra}.\nSaved {summary['saved_at']}")
        detail_colour = MUTED
    if pending and pending[1] == number - 1:
        detail, detail_colour = {
            "save": "Overwrite this save? Press CONFIRM.",
            "load": "Replace the run in progress? Press CONFIRM.",
            "delete": "Delete this save for good? Press CONFIRM.",
        }[pending[0]], YELLOW
    return title, colour, detail, detail_colour


def _slot_detail_lines(detail, font, width, room):
    """The lines of a slot card's detail text, at most `room` of them. The detail wraps onto more lines instead of being cut
    with "...". Its paragraphs (split at "\\n": what is saved, then "Saved <date and time>") are wrapped one by one, so a
    paragraph is never merged into the one before it (the date stays together on a line of its own). When all the lines do
    not fit, an earlier paragraph gives way first (it is cut, with "..." on its last line) so that each later paragraph keeps
    a line; only then is the last one cut."""
    paragraphs = detail.split("\n")
    lines = []
    for i, paragraph in enumerate(paragraphs):
        left = room - len(lines)
        if left <= 0:
            break
        allowed = max(1, left - (len(paragraphs) - 1 - i))   # leave a line for every paragraph still to come
        wrapped = wrap_pixels(paragraph, font, width) or [""]
        if len(wrapped) > allowed:
            wrapped = wrapped[:allowed]
            wrapped[-1] = ellipsize(wrapped[-1], font, width)
        lines += wrapped
    return lines


def draw_saves_page(surface, game, buttons):
    """The SAVE / LOAD page of the pause menu: a card per slot (what is saved there), a note line and the buttons."""
    g = saves_layout(*surface.get_size())
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "SAVE / LOAD", g["header"], element="saves.heading")
    summaries = savegame.slot_summaries()
    for i, slot in enumerate(g["slots"]):
        draw_panel(surface, slot["card"], CARD_BG, -1)
        title, colour, detail, detail_colour = _slot_lines(i + 1, summaries[i], game.save_pending)
        x, y, w, h = slot["info"]
        font = element_font("saves.slot")
        line_h = font.get_linesize()
        # The space between lines is layout_sizes.GAPS["saves.line"], but in a card too short for all the lines at that spacing
        # it shrinks (down to nothing) before any line is dropped: the "Saved ..." line is the last thing to go.
        gap_px = tpx(line_gap("saves.line"), g["k"])
        count = 1 + len(_slot_detail_lines(detail, font, w, 99))   # the title and every detail line, wrapped to the width
        while gap_px > 0 and count * line_h + (count - 1) * gap_px > h - 4:
            gap_px -= 1
        step = line_h + gap_px
        room = max(1, (h - 4 + gap_px) // step - 1)   # detail lines that fit under the title in this card
        lines = _slot_detail_lines(detail, font, w, room)
        count = 1 + len(lines)
        top = y + (h - (count * line_h + (count - 1) * gap_px)) // 2   # title + detail lines, centred in the card
        text_in_rect(surface, title, (x, top, w, line_h), colour, font)
        for n, line in enumerate(lines):
            text_in_rect(surface, line, (x, top + (n + 1) * step, w, line_h), detail_colour, font)
    note, note_colour = game.save_message, YELLOW
    if not note:
        note, note_colour = savegame.save_problem(game) or "Pick a slot to save to or load from.", MUTED
    font = element_font("saves.note")
    text_in_rect(surface, note, g["note"], note_colour, font)
    for button in buttons:
        button.draw(surface)


def _paragraph_font(texts, fonts, width, height, gap):
    """The first of `fonts` (largest first) in which every text of `texts`, wrapped to `width`, fits `height` pixels
    (a few pixels between the texts). Now always the first of `fonts`: the size does not change to fit (text is cut with "...")."""
    return fonts[0]


def _setting_row(surface, row, label, texts, fonts):
    """The card behind one settings row and its label (the first of `texts`, longest first, that fits), in the
    largest of `fonts` (largest first) that fits the label's width and height."""
    draw_panel(surface, row, CARD_BG, -1)
    font = pick_font(fonts, [texts[-1]], label[2] - 16, label[3])
    text_in_rect(surface, fit_variants(font, label[2] - 16, texts),
                 (label[0] + 8, label[1], label[2] - 16, label[3]), WHITE, font)


TEXT_SIZE_HINT = "Small / Normal / Large / Extra large"   # the hover popups of the settings screen
DIFFICULTY_HINT = " / ".join(DIFFICULTY_ORDER)
SHOW_SETTINGS_HOVER_HINTS = False   # False: no hover popups on the settings screen (text size, difficulty and the compact accessibility names)


def _draw_hover_hint(surface, rect, texts, fonts):
    """A small popup above `rect` (below it when there is no room above) while the mouse is over it. `texts` are
    the wordings, longest first; the first that fits the window in the largest of `fonts` is used. It is kept inside the
    window and drawn last, so nothing covers it."""
    if not SHOW_SETTINGS_HOVER_HINTS:
        return
    mx, my = pygame.mouse.get_pos()
    if not pygame.Rect(rect).collidepoint(mx, my):
        return
    sw, sh = surface.get_size()
    pad, gap = 6, 4
    for font in fonts:
        for text in texts:
            w, h = font.size(text)
            if w + 2 * pad <= sw - 8:
                break
        else:
            continue
        break
    else:
        font, text = fonts[-1], texts[-1]
        w, h = font.size(text)
    box_w, box_h = min(w + 2 * pad, sw - 8), h + 2 * pad
    x = max(4, min(rect[0], sw - box_w - 4))    # left edges line up: the popup belongs to the setting name on the left
    y = rect[1] - box_h - gap
    if y < 4:
        y = rect[1] + rect[3] + gap
    box = (x, y, box_w, box_h)
    draw_panel(surface, box, DARK, 1)
    text_in_rect(surface, text, box, WHITE, font)


def _section_heading(surface, rect, text, fonts):
    """A yellow section heading (DISPLAY & SOUNDS, GAMEPLAY & CONTROLS, ACCESSIBILITY) in the largest of `fonts` that fits."""
    font = pick_font(fonts, [text], rect[2], rect[3])
    text_in_rect(surface, text, rect, YELLOW, font)


def draw_settings_screen(surface, game, buttons):
    """
    Settings screen, in three sections:
    - DISPLAY & SOUNDS: music volume and sound-effect volume (each an adjustable bar), text size and fullscreen, each a
      labelled row with its button (the button shows the current setting).
    - GAMEPLAY & CONTROLS: difficulty (the button shows the current level).
    - ACCESSIBILITY: the toggles.
    Hovering the TEXT SIZE or DIFFICULTY label would show a small "Click to change" popup above it, but the hover popups are
    switched off while SHOW_SETTINGS_HOVER_HINTS is False.
    """

    g = settings_layout(*surface.get_size())
    row_fonts = (element_font("settings.label"),)

    surface.fill(SCREEN_BG)

    # Main panel
    draw_panel(surface, g["panel"], PANEL, 1)

    draw_heading(surface, "SETTINGS", g["header"])

    # -------------------------
    # DISPLAY & SOUNDS
    # -------------------------

    _section_heading(surface, g["display_head"], "DISPLAY & SOUNDS", (element_font("settings.section"),))

    # -------------------------
    # MUSIC VOLUME
    # -------------------------

    _setting_row(surface, g["row"], g["label"], ("Music volume", "Music"), row_fonts)

    # Read master volume from MusicManager
    music = game.music_manager
    volume = music.volume

    bx, by, bw, bh = g["bar"]

    # Draw volume bar
    draw_bar(
        surface,
        bx,
        by,
        bw,
        bh,
        round(volume * 20),
        20,
        BLUE
    )

    # -------------------------
    # SOUND EFFECT VOLUME (button clicks)
    # -------------------------

    _setting_row(surface, g["sfx_row"], g["sfx_label"], ("Sound effects", "Effects"), row_fonts)
    sfx_volume = game.sound_manager.volume
    sx, sy, sw, sh = g["sfx_bar"]
    draw_bar(surface, sx, sy, sw, sh, round(sfx_volume * 20), 20, BLUE)

    # Display both volumes as percentages
    volume = game.music_manager.volume

    nx, ny, nw, nh = g["note"]

    note_variants = (
        f"Music volume: {round(volume * 100)}%   |   Sound effects volume: {round(sfx_volume * 100)}%",
        f"Music: {round(volume * 100)}% | Sound effects: {round(sfx_volume * 100)}%",
        f"Music {round(volume * 100)}% | Effects {round(sfx_volume * 100)}%")
    note_font = element_font("settings.note")
    text_in_rect(
        surface,
        fit_variants(note_font, nw - 16, note_variants),
        (nx + 8, ny, nw - 16, nh),
        WHITE,
        note_font
    )

    # -------------------------
    # TEXT SIZE AND FULLSCREEN
    # -------------------------

    _setting_row(surface, g["textsize_row"], g["textsize_label"], ("Text size",), row_fonts)
    _setting_row(surface, g["fullscreen_row"], g["fullscreen_label"], (
        "Fullscreen (also F11)",
        "Fullscreen",
    ), row_fonts)

    # -------------------------
    # GAMEPLAY & CONTROLS
    # -------------------------

    _section_heading(surface, g["gameplay_head"], "GAMEPLAY & CONTROLS", (element_font("settings.section"),))
    _setting_row(surface, g["difficulty_row"], g["difficulty_label"], ("Difficulty",), row_fonts)
    _setting_row(surface, g["keyfocus_row"], g["keyfocus_label"], (
        "Keyboard moves button focus (Tab / arrows)",
        "Keyboard focus movement",
        "Keyboard focus",
    ), row_fonts)

    # -------------------------
    # ACCESSIBILITY SETTINGS
    # -------------------------

    _section_heading(surface, g["access"], "ACCESSIBILITY", (element_font("settings.section"),))

    # The compact (short window) layout puts the three toggles side by side: just the names, no descriptions.
    compact = g.get("compact", False)
    _setting_row(surface, g["contrast_row"], g["contrast_label"], (
        ("High contrast", "Contrast") if compact else
        ("High contrast: black panels, brighter text and outlines", "High contrast", "Contrast")
    ), row_fonts)
    _setting_row(surface, g["colorblind_row"], g["colorblind_label"], (
        ("Colour-blind palette", "Colour-blind") if compact else
        ("Colour-blind palette: blue / yellow / orange / purple, plus words", "Colour-blind palette", "Colour-blind")
    ), row_fonts)
    _setting_row(surface, g["motion_row"], g["motion_label"], (
        ("Reduce motion", "Motion") if compact else
        ("Reduce motion: the road, weather and wheels stand still, no lightning",
         "Reduce motion: the scene stands still", "Reduce motion", "Motion")
    ), row_fonts)

    # -------------------------
    # BUTTONS (the ON / OFF toggles are drawn pressed while on)
    # -------------------------

    switched_on = {
        tuple(g["fullscreen"][:2]): lambda: game.fullscreen,
        tuple(g["keyfocus"][:2]): settings_store.keyboard_focus_enabled,
        tuple(g["contrast"][:2]): lambda: ACCESS["high_contrast"],
        tuple(g["colorblind"][:2]): lambda: ACCESS["colorblind"],
        tuple(g["motion"][:2]): lambda: ACCESS["reduce_motion"],
    }

    for button in buttons:

        is_on = switched_on.get(tuple(button.rect.topleft))

        button.draw(
            surface,
            selected=bool(is_on and is_on())
        )

    # -------------------------
    # HOVER POPUPS (last, so no row or button covers them)
    # -------------------------

    # The popups belong to the setting names (the labels), not to the buttons.
    _draw_hover_hint(surface, g["textsize_label"], (TEXT_SIZE_HINT, "Click to change"), row_fonts)
    _draw_hover_hint(surface, g["difficulty_label"], (DIFFICULTY_HINT, "Click to change"), row_fonts)
    if compact:   # the compact layout shows only the names, so the descriptions they lost appear on hover
        _draw_hover_hint(surface, g["contrast_label"], ("black panels, brighter text and outlines",), row_fonts)
        _draw_hover_hint(surface, g["colorblind_label"], ("blue / yellow / orange / purple, plus words",), row_fonts)
        _draw_hover_hint(surface, g["motion_label"], (
            "the road, weather and wheels stand still, no lightning", "the scene stands still"), row_fonts)


def draw_difficulty_screen(surface, game, buttons):
    """The difficulty screen, with the given buttons. It is a page of the pause menu (BACK returns to the settings) and, with
    Game.setup_difficulty, the last step before a new run (BACK returns to the background screen, START GAME begins it). Resource use, horde speed, scavenge
    yield, the chance of bad / severe weather and the chance and harm of road ambushes change.

    The cards, notes and buttons are placed by difficulty_layout; the notes are left out when the window is too small.
    """
    g = difficulty_layout(*surface.get_size(), game.setup_difficulty)
    names = difficulty_names(game)   # three cards: the third is Hard, or Extra Hard once it is unlocked
    gap = tpx(line_gap("difficulty.text"), g["k"])   # layout_sizes.GAPS["difficulty.text"]: the minimum line gap (the maximum is "difficulty.text_max")
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "DIFFICULTY", g["header"])
    sx, sy, sw, sh = g["subtitle"]
    subtitle_variants = (
        "Difficulty changes supply use, horde speed, scavenging, how likely bad weather and ambushes are, and how hard ambushes hit.",
        "Difficulty: supplies, horde, scavenging, weather and ambushes.")
    sub_font = element_font("difficulty.subtitle")
    text_in_rect(surface, fit_variants(sub_font, sw, subtitle_variants), g["subtitle"], MUTED, sub_font)

    def stat_lines(level):
        return [f"Food & water use  x{level['consumption']:g}",
                f"Horde speed       x{level['horde']:g}",
                f"Scavenge yield    x{level['scavenge']:g}",
                f"Bad weather       x{level['bad_weather']:g}",
                f"Severe weather    x{level['severe_weather']:g}",
                f"Ambush chance     x{level['ambush']:g}",
                f"Ambush harm       x{level['ambush_harm']:g}"]
    # One font for the stat lines of every card (the widest line of any difficulty must fit), so no card is set smaller than the others.
    all_stats = [line for name in DIFFICULTIES for line in stat_lines(DIFFICULTIES[name])]   # every level, so the font never changes when the card swaps
    stat_font = element_font("difficulty.stats")

    def lines_visible(count, font, y, limit, line_gap):
        """How many of `count` lines of `font`, starting at y with line_gap between them, end above `limit`."""
        step = font.get_linesize() + line_gap
        return sum(1 for n in range(count) if y + n * step + font.get_linesize() <= limit)

    def place_card(i, name, line_gap, draw, text_font=None, section=4):
        """Lay out (and with `draw` paint) card i with `line_gap` between its lines. Returns (what is visible, text font):
        the visible stat lines, blurb lines and whether CURRENT shows. The blurb's font is chosen once, at the minimum gap
        (`text_font` passes it on), so a larger gap never makes the text smaller; it only spreads the lines out."""
        level = DIFFICULTIES[name]
        parts = menu_card_layout(g["cards"][i], g["k"], g["stacked"])
        is_current = name == game.difficulty
        bx, by, bw, bh = parts["body"]
        font = stat_font
        if text_font is None:
            # The blurb and CURRENT use the 16 px font when they fit what is left of the card (CURRENT's line reserved).
            # CURRENT's line is reserved on every card (not only the current one), so picking another difficulty
            # never changes the font or the line spacing.
            text_font = element_font("difficulty.blurb")
        y, shown = by + section - 4, 0   # `section` (4 = the old tight spacing) is the space between name, stats and description
        for number, line in enumerate(stat_lines(level)):
            if y + font.get_linesize() > by + bh:
                break
            if number >= 3 and by + bh - (y + font.get_linesize() + line_gap) < 2 * font.get_linesize() + section:
                break   # the road lines yield to the blurb when the card is short: it keeps room for two lines
            if draw:
                draw_text(surface, fit_text(line, font, bw), bx, y,
                          (245, 180, 170) if name == SECRET_DIFFICULTY else WHITE, font)   # a warm, reddish white on Extra Hard
            y += font.get_linesize() + line_gap
            shown += 1
        tx, tw, ty = bx, bw, y + section
        blurb_lines = len(wrap_pixels(level["blurb"], text_font, tw))
        blurb_visible = lines_visible(blurb_lines, text_font, ty, by + bh, line_gap)
        if draw:
            y = draw_paragraph(surface, level["blurb"], tx, ty, tw, MUTED, text_font, limit=by + bh, line_gap=line_gap)
        else:
            y = ty + blurb_lines * (text_font.get_linesize() + line_gap)
        current_visible = y + text_font.get_linesize() <= by + bh   # room for the CURRENT line, on every card
        if draw and is_current and current_visible:
            draw_text(surface, "CURRENT", tx, y + 2, YELLOW, text_font)
        return (shown, blurb_visible, current_visible), text_font

    # The line gap is a minimum (GAPS["difficulty.text"]) that grows up to GAPS["difficulty.text_max"] when the window
    # has room: the largest gap, the same on every card, that shows everything the minimum gap shows.
    lo_gap, hi_gap = gap, max(gap, tpx(line_gap("difficulty.text_max"), g["k"]))
    sec_floor = 4   # the old tight spacing: the section space never goes below it, but gives way to it before any line is lost
    sec_hi = max(sec_floor, tpx(line_gap("difficulty.section"), g["k"]))   # the most the section space may grow to
    at_minimum = [place_card(i, name, lo_gap, False, None, sec_floor) for i, name in enumerate(names)]

    def same_as_minimum(line_gap_, section):
        return all(place_card(i, name, line_gap_, False, at_minimum[i][1], section)[0] == at_minimum[i][0]
                   for i, name in enumerate(names))
    # The section space grows first (name / stats / description), as far as everything the tight layout shows still shows.
    card_section = sec_floor
    for candidate in range(sec_hi, sec_floor, -1):
        if same_as_minimum(lo_gap, candidate):
            card_section = candidate
            break
    # Then the line gap may grow a little too, the same way.
    card_gap = lo_gap
    for candidate in range(hi_gap, lo_gap, -1):
        if same_as_minimum(candidate, card_section):
            card_gap = candidate
            break
    for i, name in enumerate(names):
        card = g["cards"][i]
        is_current = name == game.difficulty
        if name == SECRET_DIFFICULTY:   # the secret level looks dangerous: blood-red panel, thick red frame, red name
            draw_panel(surface, card, (88, 30, 30) if is_current else (62, 24, 24), 0)
            draw_frame(surface, card, RED, (3 if is_current else 2) * PIX)
            draw_heading(surface, name.upper(), menu_card_layout(card, g["k"], g["stacked"])["name"], RED, element="difficulty.card_name")
        else:
            draw_panel(surface, card, (46, 68, 74) if is_current else CARD_BG, 0)
            draw_frame(surface, card, BLUE if is_current else (70, 82, 86), (2 if is_current else 1) * PIX)
            draw_heading(surface, name.upper(), menu_card_layout(card, g["k"], g["stacked"])["name"], GREEN if is_current else WHITE,
                         element="difficulty.card_name")
        place_card(i, name, card_gap, True, at_minimum[i][1], card_section)

    if g["notes"]:
        nx, ny, nw, nh = g["notes"]
        note_one = "Not affected by difficulty: vehicle stats and costs, distances, fuel costs, weather speed and damage."
        if game.setup_difficulty:
            note_two = "You can change the difficulty later in the settings, which restarts the run."
        else:
            note_two = "Changing the difficulty during a run restarts the game (you are asked first). It is not saved when you close the game."
        notes_font = element_font("difficulty.notes")

        def notes_visible(line_gap):
            first = len(wrap_pixels(note_one, notes_font, nw))
            second = len(wrap_pixels(note_two, notes_font, nw))
            y2 = ny + first * (notes_font.get_linesize() + line_gap) + 2
            return (lines_visible(first, notes_font, ny, ny + nh, line_gap),
                    lines_visible(second, notes_font, y2, ny + nh, line_gap))
        notes_gap = lo_gap
        for candidate in range(hi_gap, lo_gap, -1):
            if notes_visible(candidate) == notes_visible(lo_gap):
                notes_gap = candidate
                break
        y = draw_paragraph(surface, note_one, nx, ny, nw, MUTED, notes_font, limit=ny + nh, line_gap=notes_gap)
        draw_paragraph(surface, note_two, nx, y + 2, nw, MUTED, notes_font, limit=ny + nh, line_gap=notes_gap)
    if g["hint"]:   # the new-game step: a key hint at the bottom, like the lore screen
        hint_font = element_font("difficulty.hint")
        text_in_rect(surface, fit_variants(hint_font, g["hint"][2], ("Arrows or Tab: choose   |   ENTER: select   |   ESC: back",
                                                                     "Tab: choose | ENTER: select | ESC: back",
                                                                     "ENTER: select")),
                     g["hint"], MUTED, hint_font, "center")
    for button in buttons:
        button.draw(surface, selected=(button.label == game.difficulty
                                       or (button.label.startswith("SANDBOX") and game.sandbox)))   # sandbox shows pressed while on


def draw_map_screen(surface, game, buttons):
    """The map screen: heading, the map with its stops, the info panel and TRAVEL / BACK, all from map_layout."""
    g = map_layout(*surface.get_size())
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "HIGHWAY MAP", g["header"], element="map.heading")
    if g["subtitle"]:
        variants = (
            "Travel west across the country. Click a stop to inspect it. Costs are measured from where you are now.",
            "Travel west. Click a stop to inspect it. Costs are measured from where you are.",
            "Click a stop to inspect it. Costs are from where you are.",
            "Click a stop to inspect it.")
        # The 16 px font (logical 17; 13 and 15 are both 8 px), with the longest wording that fits it; the 8 px font
        # keeps the full text only when even the shortest wording does not fit in 16 px.
        sub_font = element_font("map.subtitle")
        text_in_rect(surface, fit_variants(sub_font, g["subtitle"][2], variants), g["subtitle"], MUTED, sub_font)
    draw_map(surface, game, g)
    draw_map_info(surface, game, g)
    for button in buttons:
        button.draw(surface)


def draw_logo(surface, cx, cy, r):
    """The game's emblem: a badge with a west-pointing arrow and a small convoy of three headlights."""
    pygame.draw.circle(surface, DARK, (cx, cy), r)
    pygame.draw.circle(surface, YELLOW, (cx, cy), r, 3)
    pygame.draw.circle(surface, (90, 100, 102), (cx, cy), r - 7, 1)
    arrow = [(-0.62, 0), (-0.12, -0.38), (-0.12, -0.14), (0.62, -0.14), (0.62, 0.14), (-0.12, 0.14), (-0.12, 0.38)]
    pygame.draw.polygon(surface, YELLOW, [(cx + int(px * r), cy - int(r * 0.12) + int(py * r)) for px, py in arrow])
    for i in range(3):
        pygame.draw.circle(surface, WHITE, (cx - int(r * 0.32) + int(i * r * 0.32), cy + int(r * 0.52)), max(2, r // 14))


def draw_brand(surface, head, element="title.game_title"):
    """The logo and the game's name side by side, centred in the rectangle `head` (the title screen's head, and the
    empty HUD strip of the pause-menu screens while no run has started)."""
    head = pygame.Rect(head)
    radius = max(14, head.h // 2 - 2)
    room = head.w - 2 * radius - 16
    font = element_font(element)   # the size is set in layout_sizes.py (a caller may pass its own element, e.g. "brand.text")
    title = font.render(fit_text(story.GAME_TITLE, font, room), ANTIALIAS, WHITE)
    x0 = head.x + (head.w - (2 * radius + 16 + title.get_width())) // 2
    draw_logo(surface, x0 + radius, head.centery, radius)
    surface.blit(title, (x0 + 2 * radius + 16, head.centery - title.get_height() // 2))


def draw_title_screen(surface, game, buttons):
    """Title screen: logo and name above the convoy scene, with PLAY and MENU, all placed by title_layout."""
    g = title_layout(*surface.get_size())
    surface.fill(SCREEN_BG)
    hint_font = element_font("title.hint")
    draw_brand(surface, g["head"])

    draw_scene_art(surface, game, pygame.Rect(g["scene"]), zombie_limit=8, labels=False)

    tag = g["tagline"]
    tag_font = element_font("title.tagline")
    text_in_rect(surface, story.TAGLINE, tag, YELLOW, tag_font, "center")
    for button in buttons:
        if button.font is None and button.label in ("PLAY", "LOAD GAME"):
            button.font = element_font("title.button")   # the big buttons; MENU keeps the "button" size
        button.draw(surface)
    if getattr(game, "quit_armed", False):   # the first ESC on the title screen: ask before quitting
        text_in_rect(surface, fit_variants(hint_font, g["hint"][2], ("Press ESC again to quit   |   any other key: cancel",
                                                                 "ESC again: quit | other key: cancel")),
                     g["hint"], YELLOW, hint_font, "center")
    else:
        text_in_rect(surface, fit_variants(hint_font, g["hint"][2], ("Arrows or Tab: choose   |   ENTER: select   |   ESC: quit",
                                                                 "ENTER: select | ESC: quit", "ENTER: select")),
                     g["hint"], MUTED, hint_font, "center")


def scroll_lore(game, lines=0, pages=0, home=False, end=False):
    """Scroll the lore text (the mouse wheel, Up / Down, PgUp / PgDn, Home / End: main.py calls this). Positive `lines` / `pages`
    scroll down. Returns False, and does nothing, when the whole story fits (nothing to scroll), so those keys keep their
    usual job then. draw_lore_screen records the scroll range and the line height each frame (game.lore_scroll_max, lore_step,
    lore_page)."""
    top = getattr(game, "lore_scroll_max", 0)
    if top <= 0:
        return False
    now = getattr(game, "lore_scroll", 0)
    if home:
        now = 0
    elif end:
        now = top
    else:
        now += lines * getattr(game, "lore_step", 24) + pages * getattr(game, "lore_page", 120)
    game.lore_scroll = max(0, min(top, now))
    game.lore_glide = False   # the player took over: no more gliding to the bottom
    game.lore_manual = game.lore_scroll < top   # scrolled away from the end: stop following the typing until it is back there
    return True


def draw_lore_screen(surface, game, buttons):
    """The story: why the convoy must reach the Pacific Coast, placed by lore_layout. The text keeps its size: a story that
    does not fit the box scrolls (wheel, Up / Down, PgUp / PgDn, Home / End) and shows a thin scroll bar on the right."""
    g = lore_layout(*surface.get_size())
    k = text_k(*surface.get_size())
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, story.LORE_TITLE, g["heading"], YELLOW, None, "center", element="lore.heading")
    rect = pygame.Rect(g["text"])
    font = element_font("lore.text")   # one size, set in layout_sizes.py: the story never shrinks to fit
    # Column width: as wide as the box allows (less a gutter for the scroll bar on each side, so the text stays centred),
    # but at most ~60 characters so lines stay readable in a big window. The cap follows the font, not the text-size scale k.
    bar_w = max(3, tpx(4, k))
    gutter = bar_w + 4
    width = min(rect.w - 2 * gutter, font.size("M")[0] * 60)
    x = rect.x + (rect.w - width) // 2
    paragraphs = [" ".join(p.split()) for p in story.LORE]   # whitespace-normalised, as Game.lore_revealed counts them
    gap = tpx(18, k)   # between paragraphs
    spacing = tpx(line_gap("lore.text"), k)   # extra pixels between the lines (layout_sizes.GAPS)

    # The text is wrapped as a whole (so a word never jumps to the next line while it is typed) and only the first
    # `typed` characters of each paragraph are drawn. The cursor sits after the last typed character.
    # (With reduce motion on, `typed` jumps to the whole paragraph, see below.)
    step = font.get_linesize() + spacing
    typing = not game.lore_typing_done()
    counts = game.lore_revealed()
    if not any(counts):   # the typing is starting (again): back to the top, and follow the typing
        game.lore_scroll, game.lore_manual, game.lore_glide, game.lore_was_typing = 0, False, False, False
    if ACCESS["reduce_motion"]:
        # Reduce motion: no letter-by-letter typing. A paragraph appears whole the moment its first character
        # would have been typed, so the paragraphs show one at a time. The typing sound and the pauses are
        # unchanged (they come from Game.update_lore), and SPACE still skips ahead.
        counts = [len(p) if typed > 0 else 0 for p, typed in zip(paragraphs, counts)]

    # Pass 1: lay the text out in "content" coordinates (0 = top of the story) and find the cursor.
    drawn = []   # (text, content y)
    y = 0
    cursor = (x, 0)
    for paragraph, typed in zip(paragraphs, counts):
        lines = wrap_pixels(paragraph, font, width)
        if typed > 0 or y == 0:
            cursor = (x, y)   # an empty first paragraph: the cursor waits at the start of the text
        used = 0   # characters of the paragraph before this line (a line break stands for one space)
        for line in lines:
            shown = max(0, min(len(line), typed - used))
            if shown > 0:
                drawn.append((line[:shown], y))
                cursor = (x + font.size(line[:shown])[0], y)
            used += len(line) + 1
            y += step
        y += gap
    # The scroll range comes from the WHOLE story (not only what is typed yet), so the scroll bar does not jump while typing.
    total = 0
    for paragraph in paragraphs:
        total += len(wrap_pixels(paragraph, font, width)) * step + gap
    total -= gap
    top = max(0, total - rect.h)
    game.lore_scroll_max, game.lore_step, game.lore_page = top, step, max(step, rect.h - step)
    scroll = max(0, min(top, getattr(game, "lore_scroll", 0)))
    if getattr(game, "lore_was_typing", False) and not typing:   # the typing just ended (it ran out, or SPACE / ENTER skipped it)
        game.lore_manual, game.lore_glide = False, True   # show the end of the story
    game.lore_was_typing = typing
    if typing and not getattr(game, "lore_manual", False):
        scroll = max(scroll, min(top, cursor[1] + step - rect.h))   # follow the line being typed
    elif getattr(game, "lore_glide", False):
        scroll = top if ACCESS["reduce_motion"] else min(top, scroll + max(2, (top - scroll) // 4))   # slide down to the bottom
        if scroll >= top:
            game.lore_glide = False
    game.lore_scroll = scroll

    # Pass 2: draw, clipped to the text box.
    old_clip = surface.get_clip()
    surface.set_clip(rect)
    for text, ty in drawn:
        if ty + step > scroll and ty - scroll < rect.h:
            draw_text(surface, text, x, rect.y + ty - scroll, WHITE, font)
    if (typing and not ACCESS["reduce_motion"]) or (pygame.time.get_ticks() // LORE_CURSOR_BLINK_MS) % 2 == 0:   # solid while typing (blinks throughout with reduce motion)
        cw = max(2, font.size("M")[0] // 2)
        pygame.draw.rect(surface, YELLOW, (cursor[0] + 2, rect.y + cursor[1] - scroll + 2, cw, max(2, font.get_linesize() - 4)))
    surface.set_clip(old_clip)

    if top > 0:   # a scroll bar: the track on the right edge of the box, the thumb as long as the visible part of the story
        track = pygame.Rect(rect.right - bar_w, rect.y, bar_w, rect.h)
        pygame.draw.rect(surface, PANEL_LIGHT, track)
        thumb_h = max(8, track.h * rect.h // total)
        thumb_y = track.y + (track.h - thumb_h) * scroll // top
        pygame.draw.rect(surface, MUTED, (track.x, thumb_y, bar_w, thumb_h))

    for button in buttons:
        button.draw(surface)
    hint = "Press SPACE to skip" if typing else "Press ENTER to continue"
    if top > 0:
        hint += "  |  UP / DOWN to scroll"
    text_in_rect(surface, hint, g["hint"], MUTED, element_font("lore.hint"), "center")


def end_stats(game):
    """The (label, value, colour) rows summarising the finished run."""
    lost = game.vehicles_lost()
    survivors_lost = getattr(game, "survivors_lost", 0)   # every drop of game.survivors, whatever the cause (state._survivor_count)
    escaped = game.survivors if game.status == "won" else 0   # a lost run with survivors left (no vehicles, broken down) escaped with nobody
    escaped += getattr(game, "survivors_launched", 0)   # lifted off by rocket (Elon Musk): escaped whatever happens to the convoy
    return [
        ("Days survived", game.day, WHITE),
        ("Survivors escaped", escaped, WHITE if escaped else RED),
        ("Survivors lost", survivors_lost, RED if survivors_lost else WHITE),
        ("Stops visited", f"{game.stops_visited()} of {game.stops_total()}", WHITE),
        ("Vehicles lost", lost, RED if lost else WHITE),
        ("Distance travelled", f"{game.km_traveled} km", WHITE),
        ("Zombies killed", getattr(game, "zombies_killed", 0), WHITE),   # by the defense in horde attacks (horde.py)
        ("Difficulty", f"{game.difficulty} + sandbox" if game.sandbox else game.difficulty, MUTED),
    ]


def _achievement_lines(game, font, width, max_lines=2):
    """The "ACHIEVEMENT COMPLETED: A, B" lines of the ending popup (none when the run earned nothing). Too many names for
    `max_lines` become "..., +N more"."""
    names = game.run_achievement_names()
    if not names:
        return []
    lines = []
    for keep in range(len(names), -1, -1):
        shown = ", ".join(names[:keep]) + (f", +{len(names) - keep} more" if keep < len(names) else "")
        text = f"ACHIEVEMENT COMPLETED: {shown}" if keep else f"ACHIEVEMENTS COMPLETED: {len(names)}"
        lines = wrap_pixels(text, font, width)
        if len(lines) <= max_lines:
            break
    return lines[:max_lines]


def draw_end_overlay(surface, game, buttons):
    """Victory / game over popup, drawn straight onto the (already dimmed) window from popup_layout(..., "end"):
    how the run ended, a summary of it, and the buttons to go on."""
    if game.status == "playing":
        return
    won = game.status == "won"
    color = GREEN if won else RED
    size = surface.get_size()
    base = popup_layout(*size, "end", END_STAT_ROWS)   # same width and buttons whatever the achievement lines
    note_row = tpx(LINE_H, base["k"]) + 2
    note_font = element_font("end.achievement_note")
    max_lines = min(2, base["max_notes"])   # what the layout can spare without squeezing the reason box
    note_lines = _achievement_lines(game, note_font, base["inner"][2], max_lines) if max_lines else []
    g = popup_layout(*size, "end", END_STAT_ROWS, len(note_lines))
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_frame(surface, g["panel"], color, 2 * PIX)

    draw_heading(surface, "YOU ESCAPED!" if won else "CONVOY LOST", g["title"], color, None, "center", element="end.title")

    reason = game.end_reason or game.log[0]
    rx, ry, rw, rh = g["reason"]
    gap = tpx(line_gap("end.reason"), g["k"])   # layout_sizes.GAPS
    font, lines = fit_paragraph(reason, (element_font("end.reason"),), rw, rh, line_gap=gap)
    block = len(lines) * (font.get_linesize() + gap)
    draw_lines(surface, lines, (rx, ry + max(0, (rh - block) // 2), rw, rh), font, WHITE, "center", gap)

    if note_lines and g["achievements"]:   # what this run completed: ACHIEVEMENT COMPLETED: The Long Road, Scrap Baron
        ax, ay, aw, _ah = g["achievements"]
        for i, line in enumerate(note_lines):
            text_in_rect(surface, line, (ax, ay + i * note_row, aw, note_row), YELLOW, note_font, "center")

    head_font = element_font("end.journey_heading")
    text_in_rect(surface, "YOUR JOURNEY", g["journey"], MUTED, head_font)
    sx, sy, sw, _sh = g["stats"]
    row_h = g["row_h"]
    stats = end_stats(game)[:END_STAT_ROWS]
    font = element_font("end.stats")
    for i, (name, value, value_color) in enumerate(stats):
        y = sy + i * row_h
        pygame.draw.line(surface, (70, 82, 86), (sx, y), (sx + sw, y), 1)
        value_text = str(value)
        value_w = min(font.size(value_text)[0], sw // 2)
        text_in_rect(surface, name, (sx + 4, y, sw - value_w - 16, row_h), MUTED, font)
        text_in_rect(surface, value_text, (sx + sw - value_w - 4, y, value_w, row_h), value_color, font, "right")
    end_y = sy + len(stats) * row_h
    pygame.draw.line(surface, (70, 82, 86), (sx, end_y), (sx + sw, end_y), 1)

    for button in buttons:
        button.draw(surface)
    end_hint_font = element_font("end.hint")
    text_in_rect(surface, fit_variants(end_hint_font, g["hint"][2], ("Arrows or Tab: move   |   ENTER: select   |   H: history   |   A: achievements   |   ESC: title screen",
                                                               "Tab: move | ENTER: select | H: history | A: achievements | ESC: title",
                                                               "Tab: move | ENTER: select | H / A: more",
                                                               "ENTER: select")),
                  g["hint"], MUTED, end_hint_font, "center")

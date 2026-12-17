"""The background screen of THE LAST CONVOY (after the lore screen): choose who you were before the outbreak.
Drawing only. The choice gives the starting vehicles; the rest is placeholder (see background_data.py). The selected background's
icon (ui/background_icons.py) is drawn on the right of the details box, the text on the left.

draw_background_info_screen is the read-only version a run shows (the HUD's background icon button, or the B key): the same
details box for the background the player chose, under the HUD, with only a BACK button.

The details text scrolls when it is taller than its box (scroll_details; main.py sends the wheel and PgUp / PgDn / Home / End here)."""
import pygame

from .background_icons import get_icon
from data.background_data import BACKGROUNDS, BACKGROUND_ORDER, PLACEHOLDER_NOTE
from data.upgrade_data import get_upgrade
from data.vehicle_data import ABILITY_INFO, VEHICLE_ABILITIES, ability_info, defense_bonus
from layout.backgrounds_layout import background_info_layout, background_layout
from layout_sizes import line_gap
from textscale import tpx
from theme import CARD_BG, GREEN, MUTED, PANEL, SCREEN_BG, WHITE, YELLOW
from widgets import (PIX, draw_frame, draw_heading, draw_panel, draw_text, element_font, fit_text, text_in_rect,
                     wrap_pixels)


def _airy_paragraph(surface, text, x, y, width, color, font, limit, spacing):
    """Like draw_paragraph, with `spacing` extra pixels between the lines (desktop build). Returns the y below the text."""
    step = font.get_linesize() + spacing
    for line in wrap_pixels(text, font, width):
        if y + font.get_linesize() > limit:
            break
        draw_text(surface, fit_text(line, font, width), x, y, color, font)
        y += step
    return y


# ---- scrolling ---------------------------------------------------------------------------------------------------
# The details text scrolls when it does not fit its box. The state is shared by both screens (only one is open at a time).
# "drawn" is cleared by main() each frame before drawing and set by _draw_details, so input only scrolls while a details box is
# actually on screen; "max" / "page" / "step" come from the last draw.
_SCROLL = {"offset": 0, "max": 0, "page": 1, "step": 1, "drawn": False, "key": None}


def reset_details_scroll():
    """Start the details text at the top (a different background was chosen, or the screen was opened)."""
    _SCROLL["offset"] = 0


def details_scrollable():
    """True while a details box is on screen whose text is taller than the box."""
    return _SCROLL["drawn"] and _SCROLL["max"] > 0


def clear_details_drawn():
    """main() calls this once per frame before drawing; _draw_details sets it again when a details box is drawn."""
    _SCROLL["drawn"] = False


def scroll_details(lines=0, pages=0, to=None):
    """Move the text by `lines` lines (positive = down) and / or `pages`, or jump with to="top" / "bottom". Returns True if the
    text is scrollable (so the caller knows the input was used)."""
    if not details_scrollable():
        return False
    if to == "top":
        _SCROLL["offset"] = 0
    elif to == "bottom":
        _SCROLL["offset"] = _SCROLL["max"]
    else:
        _SCROLL["offset"] += lines * _SCROLL["step"] + pages * _SCROLL["page"]
    _SCROLL["offset"] = max(0, min(_SCROLL["max"], _SCROLL["offset"]))
    return True


def _draw_details(surface, game, g, hint_font):
    """The details box of the background the player chose (`g` is a background_layout / background_info_layout result):
    the name, the blurb, the starting vehicles, the ability, the trait (Criminal) and the playstyle on the left, the icon
    on the right. Text taller than the box scrolls (wheel, PgUp / PgDn / Home / End) with a scroll bar on its right edge."""
    # The fonts come from layout_sizes.py and never change to fit: the name, the paragraphs, and the labels over each block.
    body, small, tiny = element_font("background.card_name"), element_font("background.details"), element_font("background.label")
    k = g["k"]
    line_extra, label_gap = tpx(line_gap("background.details"), k), tpx(8, k)
    # block_gap is the space between the sections: 16 at least; with spare height it grows up to GAPS["background.section"].
    block_gap_floor = tpx(16, k)
    block_gap_max = max(block_gap_floor, tpx(line_gap("background.section"), k))
    bar_w = tpx(6, k)

    chosen = BACKGROUNDS[game.background]
    box = pygame.Rect(g["detail"])
    draw_panel(surface, box, CARD_BG, -1)
    draw_frame(surface, box, (70, 82, 86), 1 * PIX)
    # The layout reserves the text column (left) and the icon square (right); no icon file means the text takes the full width.
    x, y, w, text_h = g["detail_text"]
    icon = get_icon(game.background, g["icon"][2]) if g["icon"] else None
    if icon is not None:
        surface.blit(icon, g["icon"][:2])
    else:
        w = box.w - 2 * g["pad"]
    column_w = w

    # A vehicle that starts with an upgrade installed says so: "Semi-Truck with Cargo Trailer".
    extras = chosen.get("starting_upgrades", {})
    names = [vehicle + "".join(" with " + get_upgrade(i)["name"] for i in extras.get(vehicle, ()))
             for vehicle in chosen["vehicles"]]
    sections = [("STARTING VEHICLES", ", ".join(names)),
                (f"BACKGROUND ABILITY: {chosen['ability'].upper()}", chosen["ability_text"])]
    # The starting vehicles' own abilities: a label with a line that sums up what each ability does.
    vehicle_abilities = [(vehicle, ability_info(vehicle)) for vehicle in chosen["vehicles"]]
    vehicle_abilities = [(vehicle, info) for vehicle, info in vehicle_abilities if info]
    if vehicle_abilities:
        vehicle_label = "VEHICLE ABILITY: " + ", ".join(info["name"].upper() for _vehicle, info in vehicle_abilities)
        # One summary of all of them: the convoy defense bonuses added together, then what each other ability does.
        total_defense = sum(defense_bonus(vehicle) for vehicle, _info in vehicle_abilities)
        effects = [f"+{total_defense} convoy defense"] if total_defense else []
        for vehicle, _info in vehicle_abilities:
            key = VEHICLE_ABILITIES[vehicle]
            if key != "reinforced_protection":   # its text is only the defense bonus, counted above
                effects.append(ABILITY_INFO[key]["short"].rstrip("."))
        sections.append((vehicle_label, "; ".join(effects) + "."))
    if chosen["trait"]:
        sections.append((f"TRAIT: {chosen['trait'][0].upper()}", chosen["trait"][1]))
    sections.append(("PLAYSTYLE", chosen["playstyle"]))

    def build(width, gap):
        """([(string, colour, font, y)], height): the whole text laid out from y = 0 for a column `width` wide."""
        items, yy = [], 0
        items.append((fit_text(game.background.upper(), body, width), GREEN, body, yy))
        yy += body.get_linesize() + tpx(10, k)
        step_small = small.get_linesize() + line_extra
        for line in wrap_pixels(chosen["blurb"], small, width):
            items.append((fit_text(line, small, width), WHITE, small, yy))
            yy += step_small
        yy += gap
        for label, text in sections:
            items.append((fit_text(label, tiny, width), MUTED, tiny, yy))
            yy += tiny.get_linesize() + (label_gap if text else 0)
            for line in wrap_pixels(text, small, width):
                items.append((fit_text(line, small, width), WHITE, small, yy))
                yy += step_small
            yy += gap
        return items, yy - gap

    items, total = build(column_w, block_gap_floor)
    for candidate in range(block_gap_max, block_gap_floor - 1, -1):   # the largest section gap that still shows everything
        trial, height = build(column_w, candidate)
        if height <= text_h:
            items, total = trial, height
            break
    scrolls = total > text_h
    if scrolls:   # make room for the scroll bar (the text wraps a little narrower), then lay out again
        column_w = w - bar_w - tpx(6, k)
        items, total = build(column_w, block_gap_floor)

    maximum = max(0, total - text_h)
    if _SCROLL["key"] != game.background:   # another background: start at the top
        _SCROLL["key"], _SCROLL["offset"] = game.background, 0
    _SCROLL.update(max=maximum, page=max(1, text_h - small.get_linesize() - line_extra),
                   step=small.get_linesize() + line_extra, drawn=True)
    _SCROLL["offset"] = offset = max(0, min(maximum, _SCROLL["offset"]))

    old_clip = surface.get_clip()
    surface.set_clip(pygame.Rect(x, y, w, text_h).clip(old_clip))
    for string, colour, font, item_y in items:
        top = y + item_y - offset
        if top + font.get_linesize() < y or top > y + text_h:
            continue   # outside the box
        draw_text(surface, string, x, top, colour, font)
    surface.set_clip(old_clip)

    if scrolls:   # the scroll bar: a track along the right edge of the text column, a thumb as long as the visible share
        track = pygame.Rect(x + w - bar_w, y, bar_w, text_h)
        pygame.draw.rect(surface, PANEL, track)
        pygame.draw.rect(surface, (70, 82, 86), track, 1)
        thumb_h = max(tpx(16, k), int(text_h * text_h / total))
        thumb_y = y + int((text_h - thumb_h) * offset / maximum) if maximum else y
        draw_panel(surface, (track.x, thumb_y, bar_w, thumb_h), MUTED, 1)
    if g["note"]:   # its own row along the bottom of the box (layout), under the text and the icon
        text_in_rect(surface, PLACEHOLDER_NOTE, g["note"], YELLOW, hint_font)


def draw_background_screen(surface, game, buttons):
    """Heading, the six background cards (they are the buttons) and the details of the selected background."""
    size = surface.get_size()
    g = background_layout(*size, len(BACKGROUND_ORDER))
    hint_font = element_font("background.hint")

    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "CHOOSE YOUR BACKGROUND", g["heading"], YELLOW, None, "center", element="background.heading")

    _draw_details(surface, game, g, hint_font)

    for button in buttons:
        button.draw(surface, selected=button.label == game.background.upper())
    text_in_rect(surface, "Arrows or Tab: choose   |   ENTER: select   |   ESC: back", g["hint"], MUTED, hint_font, "center")


def draw_background_info_screen(surface, game, buttons):
    """The player's own background during a run (read only): the heading, the details box and BACK. The HUD (with its
    background icon button, which closes this screen again) is drawn on top by the caller."""
    size = surface.get_size()
    g = background_info_layout(*size)
    hint_font = element_font("background.hint")

    draw_panel(surface, g["panel"], SCREEN_BG, 1)
    draw_heading(surface, "YOUR BACKGROUND", g["header"], WHITE, None, "left", element="background.heading")
    _draw_details(surface, game, g, hint_font)
    for button in buttons:
        if button.label == "BACK":   # the MENU and background icon buttons belong to the HUD, which draws them
            button.draw(surface)

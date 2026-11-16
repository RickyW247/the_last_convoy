"""The background screen of THE LAST CONVOY (after the lore screen): choose who you were before the outbreak.
Drawing only. The choice gives the starting vehicles; the rest is placeholder (see background_data.py). The selected background's
icon (background_icons.py) is drawn on the right of the details box, the text on the left.

draw_background_info_screen is the read-only version a run shows (the HUD's background icon button, or the B key): the same
details box for the background the player chose, under the HUD, with only a BACK button."""
import pygame

from background_icons import get_icon
from background_data import BACKGROUNDS, BACKGROUND_ORDER, PLACEHOLDER_NOTE
from upgrade_data import get_upgrade
from vehicle_data import ABILITY_INFO, VEHICLE_ABILITIES, ability_info, defense_bonus
from config import BACKGROUND_LINE_GAP
from layout.backgrounds import background_info_layout, background_layout
from textscale import tpx
from theme import GREEN, MUTED, PANEL, WHITE, YELLOW
from widgets import (PIX, draw_frame, draw_heading, draw_panel, draw_text, fit_text, scaled_font, screen_fonts,
                     text_in_rect, wrap_pixels)
from .common import CARD_BG, SCREEN_BG, draw_paragraph


def _airy_paragraph(surface, text, x, y, width, color, font, limit, spacing):
    """Like draw_paragraph, with `spacing` extra pixels between the lines (desktop build). Returns the y below the text."""
    step = font.get_linesize() + spacing
    for line in wrap_pixels(text, font, width):
        if y + font.get_linesize() > limit:
            break
        draw_text(surface, fit_text(line, font, width), x, y, color, font)
        y += step
    return y


def _draw_details(surface, game, g, hint_font):
    """The details box of the background the player chose (`g` is a background_layout / background_info_layout result):
    the name, the blurb, the starting vehicles, the ability, the trait (Criminal) and the playstyle on the left, the icon
    on the right."""
    size = surface.get_size()
    # Name 19 px; description text and labels share one size, 15 px (at the default size).
    body, small = scaled_font(size, 19), scaled_font(size, 15)
    tiny = small
    k = g["k"]
    # More room between the lines, the labels and the sections.
    line_extra, label_gap, block_gap = tpx(BACKGROUND_LINE_GAP, k), tpx(8, k), tpx(16, k)   # line_extra: config.BACKGROUND_LINE_GAP

    def paragraph(text, x, y, width, color, font, limit):
        return _airy_paragraph(surface, text, x, y, width, color, font, limit, line_extra)

    chosen = BACKGROUNDS[game.background]
    box = pygame.Rect(g["detail"])
    draw_panel(surface, box, CARD_BG, -1)
    draw_frame(surface, box, (70, 82, 86), 1 * PIX)
    # The layout reserves the text column (left) and the icon square (right); no icon file means the text takes the full width.
    x, y, w, text_h = g["detail_text"]
    bottom = y + text_h
    icon = get_icon(game.background, g["icon"][2]) if g["icon"] else None
    if icon is not None:
        surface.blit(icon, g["icon"][:2])
    else:
        w = box.w - 2 * g["pad"]

    def block(label, text, color=WHITE):
        """A muted label followed by wrapped text, in the largest font that still fits the box. With no text only the label
        is drawn (the short form of the vehicle abilities)."""
        nonlocal y
        if y + tiny.get_linesize() > bottom:
            return
        draw_text(surface, fit_text(label, tiny, w), x, y, MUTED, tiny)
        y += tiny.get_linesize() + (label_gap if text else 0)
        if not text:
            y += block_gap
            return
        font = small if y + small.get_linesize() * 2 <= bottom else tiny
        y = paragraph(text, x, y, w, color, font, bottom) + block_gap

    def block_height(label, text):
        """The height block() would use (for choosing the long or short vehicle ability form)."""
        if not text:
            return tiny.get_linesize() + block_gap
        lines = len(wrap_pixels(text, small, w))
        return tiny.get_linesize() + label_gap + lines * (small.get_linesize() + line_extra) + block_gap

    draw_text(surface, fit_text(game.background.upper(), body, w), x, y, GREEN, body)
    y += body.get_linesize() + tpx(10, k)
    blurb_font = small if y + small.get_linesize() * 2 <= bottom else tiny
    y = paragraph(chosen["blurb"], x, y, w, WHITE, blurb_font, bottom) + block_gap
    # A vehicle that starts with an upgrade installed says so: "Semi-Truck with Cargo Trailer".
    extras = chosen.get("starting_upgrades", {})
    names = [vehicle + "".join(" with " + get_upgrade(i)["name"] for i in extras.get(vehicle, ()))
             for vehicle in chosen["vehicles"]]
    sections = [("STARTING VEHICLES", ", ".join(names)),
                (f"BACKGROUND ABILITY: {chosen['ability'].upper()}", chosen["ability_text"])]
    # The starting vehicles' own abilities. Short form (not enough room): just the names on the label. Long form (room
    # for everything): the same label with a line below that sums up what each ability does.
    vehicle_abilities = [(vehicle, ability_info(vehicle)) for vehicle in chosen["vehicles"]]
    vehicle_abilities = [(vehicle, info) for vehicle, info in vehicle_abilities if info]
    vehicle_section = None
    if vehicle_abilities:
        vehicle_label = "VEHICLE ABILITY: " + ", ".join(info["name"].upper() for _vehicle, info in vehicle_abilities)
        # One summary of all of them: the convoy defense bonuses added together, then what each other ability does.
        total_defense = sum(defense_bonus(vehicle) for vehicle, _info in vehicle_abilities)
        effects = [f"+{total_defense} convoy defense"] if total_defense else []
        for vehicle, _info in vehicle_abilities:
            key = VEHICLE_ABILITIES[vehicle]
            if key != "reinforced_protection":   # its text is only the defense bonus, counted above
                effects.append(ABILITY_INFO[key]["short"].rstrip("."))
        vehicle_long = "; ".join(effects) + "."
        sections.append((vehicle_label, vehicle_long))
        vehicle_section = len(sections) - 1
    if chosen["trait"]:
        sections.append((f"TRAIT: {chosen['trait'][0].upper()}", chosen["trait"][1]))
    sections.append(("PLAYSTYLE", chosen["playstyle"]))
    if vehicle_section is not None and y + sum(block_height(*sec) for sec in sections) > bottom:
        sections[vehicle_section] = (sections[vehicle_section][0], "")   # not enough space: names only
    for label, text in sections:
        block(label, text)
    if g["note"]:   # its own row along the bottom of the box (layout), under the text and the icon
        text_in_rect(surface, PLACEHOLDER_NOTE, g["note"], YELLOW, hint_font)


def draw_background_screen(surface, game, buttons):
    """Heading, the six background cards (they are the buttons) and the details of the selected background."""
    size = surface.get_size()
    g = background_layout(*size, len(BACKGROUND_ORDER))
    _medium, _body, _small, hint_font = screen_fonts(size)

    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "CHOOSE YOUR BACKGROUND", g["heading"], YELLOW, None, "center")

    _draw_details(surface, game, g, hint_font)

    for button in buttons:
        button.draw(surface, selected=button.label == game.background.upper())
    text_in_rect(surface, "Arrows or Tab: choose   |   ENTER: select   |   ESC: back", g["hint"], MUTED, hint_font, "center")


def draw_background_info_screen(surface, game, buttons):
    """The player's own background during a run (read only): the heading, the details box and BACK. The HUD (with its
    background icon button, which closes this screen again) is drawn on top by the caller."""
    size = surface.get_size()
    g = background_info_layout(*size)
    _medium, _body, _small, hint_font = screen_fonts(size)

    draw_panel(surface, g["panel"], SCREEN_BG, 1)
    draw_heading(surface, "YOUR BACKGROUND", g["header"], WHITE, None, "left")
    _draw_details(surface, game, g, hint_font)
    for button in buttons:
        if button.label == "BACK":   # the MENU and background icon buttons belong to the HUD, which draws them
            button.draw(surface)

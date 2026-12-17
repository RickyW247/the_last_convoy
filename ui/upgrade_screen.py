"""The vehicle upgrade screen of THE LAST CONVOY: the upgrades that fit the selected vehicle, what each costs and does,
and a card with the vehicle's picture and the change an upgrade makes. Drawing only (layout/upgrade_layout.py places it).
"""
from functools import lru_cache

import pygame

from config import scraps
from layout.upgrade_layout import CELL_PAD, STATUS_LINE_H, upgrade_card_layout, upgrade_layout, upgrade_row_at
from paging import upgrade_page
from textscale import text_k, tpx
from theme import BLUE, GREEN, MUTED, PANEL, PANEL_LIGHT, RED, ROAD, WHITE, YELLOW
from data.upgrade_data import ALL_TYPES, describe_effects, get_upgrade, overlays_of, stat_changes, upgrades_for
from data.upgrade_overlays import has_overlay
from widgets import (PIX, draw_frame, draw_heading, draw_panel, element_font, ellipsize, fit_variants, text_in_rect,
                     wrap_pixels)

from .common import CARD_BG, SCREEN_BG, scaled_image
from .pixel_art import choose_pixel_scale
from .vehicle_rendering import get_rig_source, get_rig_sprite, get_vehicle_source, get_vehicle_sprite

ROW_HOVER_BG = (40, 60, 66)    # the same colours as the vehicles screen's table rows
ROW_SELECTED_BG = (46, 68, 74)
_HEADS = ("UPGRADE", "EFFECT", "COST")


@lru_cache(maxsize=16)
def _smooth_picture(name, trailer, size, overlays=()):
    """The sprite's full-resolution PNG (with its trailer and upgrade overlays, if any) shrunk smoothly to `size` (cached per
    sprite and size)."""
    source = get_rig_source(name, trailer, overlays) if trailer else get_vehicle_source(name, overlays)
    return pygame.transform.smoothscale(source, size)


_MAX_ROWS = []   # cached: the most upgrades any vehicle type has (the catalogue does not change while the game runs)


def max_upgrade_rows(game=None):
    """The most upgrades any vehicle type can take (upgrade_data.upgrades_for). It sizes the card so that the card is the same
    height for every vehicle. Counted once: the catalogue does not change while the game runs."""
    if not _MAX_ROWS:
        _MAX_ROWS.append(max((len(upgrades_for(t)) for t in ALL_TYPES), default=1))
    return _MAX_ROWS[0]


def _hovered_row(surface, game, rows, page=0):
    """Index (in the whole list) of the table row under the mouse, or None (also None while a popup is open on top of the
    screen)."""
    if game.confirm_popup or game.event_result or game.event_manager.active or game.abandon_pick_needed():
        return None
    width, height = surface.get_size()
    return upgrade_row_at(width, height, pygame.mouse.get_pos(), rows, page)


def _draw_picture(surface, box, look, trailer=None, overlays=()):
    """The vehicle in a box on a stretch of road: the original PNG shrunk smoothly to fit (never enlarged), or the
    placeholder sprite at a whole-number scale when the PNG cannot be loaded (the same as the vehicles screen's card)."""
    pic = pygame.Rect(box)
    if pic.h < 28 or pic.w < 40:
        return
    draw_panel(surface, pic, (70, 99, 102), 0)
    road_h = min(30, pic.h // 3)
    pygame.draw.rect(surface, ROAD, (pic.x, pic.bottom - road_h, pic.w, road_h))
    room = (pic.w - 12, pic.h - 10)
    source = get_rig_source(look, trailer, overlays) if trailer else get_vehicle_source(look, overlays)
    if source is not None:
        fit = min(room[0] / source.get_width(), room[1] / source.get_height(), 1.0)
        size = (max(1, int(source.get_width() * fit)), max(1, int(source.get_height() * fit)))
        picture = _smooth_picture(look, trailer, size, overlays) if size != source.get_size() else source
    else:
        fine = get_rig_sprite(look, trailer, overlays=overlays)
        coarse = get_rig_sprite(look, trailer, coarse=True, overlays=overlays)
        index, scale = choose_pixel_scale([fine.get_size(), coarse.get_size()], room, (4, 4))
        sprite = (fine, coarse)[index]
        size = (max(1, int(sprite.get_width() * scale)), max(1, int(sprite.get_height() * scale)))
        picture = scaled_image(("vehicle", look, trailer, overlays, index), sprite, size)
    # Anchor the VISIBLE part of the sprite, not the image: the PNGs (and the armour / trailer versions) have different amounts of
    # transparent padding under the wheels, which made the vehicle float above the road. The wheels end half way down the road.
    padding = size[1] - picture.get_bounding_rect().bottom
    clip = surface.get_clip()
    surface.set_clip(pic.clip(clip) if clip else pic)   # nothing may paint over the card's frame
    surface.blit(picture, (pic.centerx - size[0] // 2, pic.bottom - road_h // 2 + padding - size[1]))
    surface.set_clip(clip)


def _draw_card(surface, game, g, vehicle, upgrade, installed):
    """The card: the vehicle's name, its picture (as it will look with the highlighted upgrade, marked PREVIEW) and
    what the upgrade does. In a narrow, tall window the card is a full-width block above the table (g["card_stacked"]): picture on the
    left, name and text on the right. Sizes: "upgrade.card_name", "upgrade.preview", "upgrade.card_text" (layout_sizes.py); text that does
    not fit the card's text box is cut with "..." on its last visible line."""
    card = tuple(g["card"])
    k = g["k"]
    parts = upgrade_card_layout(card, k, g.get("card_stacked", False))
    lh = parts["line_h"]
    draw_panel(surface, card, CARD_BG, -1)
    draw_frame(surface, card, BLUE, 1 * PIX)
    draw_heading(surface, game.selected_vehicle_type, parts["name"], WHITE, element="upgrade.card_name")

    look = vehicle.sprite_type
    trailer = vehicle.trailer
    overlays = overlays_of(vehicle)
    # An upgrade that changes the picture (a look, a trailer, or an overlay this vehicle has a layout for) is previewed.
    shows_overlay = bool(upgrade and upgrade.get("overlay") and has_overlay(look, upgrade["overlay"]))
    preview = bool(upgrade and (upgrade.get("look") or upgrade.get("trailer") or shows_overlay) and not installed)
    if preview:
        look = upgrade.get("look") or look
        trailer = upgrade.get("trailer") or (None if upgrade.get("look") else trailer)
        overlays = overlays_of(vehicle, also=upgrade["id"])
    _draw_picture(surface, parts["picture"], look, trailer, overlays)
    if preview:
        px, py = parts["picture"][0] + 6, parts["picture"][1] + 4
        tag_font = element_font("upgrade.preview")
        tag_w = min(max(tpx(110, k), tag_font.size("PREVIEW")[0] + 4), parts["picture"][2] - 12)   # as wide as the word needs
        text_in_rect(surface, "PREVIEW", (px, py, tag_w, lh), YELLOW, tag_font)

    if upgrade is None:
        return
    tx, ty, tw, th = parts["text"]
    bottom = ty + th
    text_font = element_font("upgrade.card_text")
    blurb = f"{upgrade['category'].upper()}: {upgrade['blurb']}"
    changes = ["Installed."] if installed else [f"{label} {old} -> {new}"
                                                for label, old, new in stat_changes(vehicle.stats, upgrade["effects"])]
    blurb_lines = wrap_pixels(blurb, text_font, tw)
    lines = [(line, MUTED) for line in blurb_lines] + [(change, GREEN if installed else WHITE) for change in changes]
    placed = []   # (y, text, colour) of the lines that fit the box; the stat changes sit 2 px lower than the description
    for index, (line, color) in enumerate(lines):
        y = ty + index * lh + (2 if index >= len(blurb_lines) else 0)
        if y + lh > bottom:
            break
        placed.append((y, line, color))
    if placed and len(placed) < len(lines):   # something does not fit: the last visible line shows the cut
        y, line, color = placed[-1]
        placed[-1] = (y, ellipsize(line, text_font, tw), color)
    for y, line, color in placed:
        text_in_rect(surface, line, (tx, y, tw, lh), color, text_font)


def draw_upgrade_screen(surface, game, buttons):
    """Show the upgrades of the selected vehicle with their effects and costs, the card and the buttons. Reached with
    the vehicles screen's UPGRADE VEHICLE button; INSTALL UPGRADE buys the highlighted row, BACK returns.

    Text sizes (layout_sizes.py): "upgrade.heading", "upgrade.table_head", "upgrade.row", "upgrade.page", "upgrade.status" and
    the card's own. A size never changes to fit: a cell that is too wide or too tall is cut with "...", a status line takes
    the longest of its wordings that fits."""
    size = surface.get_size()
    upgrades = game.available_upgrades()
    g = upgrade_layout(*size, len(upgrades), max_upgrade_rows(game))
    k = text_k(*size)
    vehicle = game.owned_vehicle(game.selected_vehicle_type)

    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, f"UPGRADE VEHICLE: {game.selected_vehicle_type.upper()}", g["header"], element="upgrade.heading")

    # The table: a heading row, then one row per upgrade that fits this vehicle.
    table = pygame.Rect(g["table"])
    header = pygame.Rect(g["table_header"])
    draw_panel(surface, header, PANEL_LIGHT, 1)
    columns = g["columns"]
    head_font = element_font("upgrade.table_head")
    for (x, w), label in zip(columns, _HEADS):
        text_in_rect(surface, label, (x + CELL_PAD, header.y, w - 2 * CELL_PAD, header.h), WHITE, head_font)

    row_h = g["row_h"]
    selected_id = game.selected_upgrade_id()

    def cells_of(upgrade):
        if vehicle is not None and vehicle.has_upgrade(upgrade["id"]):
            cost_text, cost_color, name_color = "INSTALLED", GREEN, MUTED
        else:
            price = game.upgrade_price(upgrade)   # the catalogue cost, less for a Military background's military vehicle
            cost_text, cost_color, name_color = scraps(price), (RED if game.scrap < price else WHITE), WHITE
        return ((upgrade["name"], name_color), (describe_effects(upgrade["effects"]), name_color), (cost_text, cost_color))

    all_cells = [cells_of(upgrade) for upgrade in upgrades]
    # One font for the whole table (element "upgrade.row"); a name or effect may wrap onto a second line (as many as the row holds).
    font = element_font("upgrade.row")
    room = max(1, min(2, (row_h - 4) // font.get_linesize()))
    page = upgrade_page(game, size)
    first = page * g["per_page"]
    hovered = _hovered_row(surface, game, len(upgrades), page)
    for number, upgrade in enumerate(upgrades[first:first + g["per_page"]]):   # one page of the table
        index = first + number
        row = pygame.Rect(table.x, g["rows_top"] + number * row_h, table.w, row_h - 2)
        if upgrade["id"] == selected_id:
            draw_panel(surface, row, ROW_SELECTED_BG, 0)
            draw_frame(surface, row, BLUE, 1 * PIX)
        elif index == hovered:
            draw_panel(surface, row, ROW_HOVER_BG, 0)
            draw_frame(surface, row, MUTED, 1 * PIX)
        elif number % 2 == 0:
            draw_panel(surface, row, CARD_BG, -1)
        for column, ((x, w), (text, color)) in enumerate(zip(columns, all_cells[index])):
            width = w - 2 * CELL_PAD
            lines = wrap_pixels(text, font, width) if column < 2 else [text]   # the cost stays on one line
            if len(lines) > room:   # does not fit even so: the last line shows the cut
                lines = lines[:room]
                lines[-1] = ellipsize(lines[-1], font, width)
            step = font.get_linesize()
            top = row.y + (row.h - len(lines) * step) // 2
            for n, line in enumerate(lines):
                text_in_rect(surface, line, (x + CELL_PAD, top + n * step, width, step), color, font)

    if g["paged"]:   # the PREVIOUS / NEXT buttons are in `buttons`; the page number sits between them
        lx, ly, lw, lh_ = g["page_label"]
        page_font = element_font("upgrade.page")
        text_in_rect(surface, fit_variants(page_font, lw, (f"Page {page + 1} / {g['pages']}", f"{page + 1}/{g['pages']}")),
                     (lx, ly, lw, lh_), MUTED, page_font, "center")

    upgrade = get_upgrade(selected_id) if selected_id else None
    price = game.upgrade_price(upgrade) if upgrade is not None else 0
    if vehicle is not None:
        installed_selected = upgrade is not None and vehicle.has_upgrade(upgrade["id"])
        _draw_card(surface, game, g, vehicle, upgrade, installed_selected)

    # Status lines: what is selected and what it costs, then why it cannot be installed (or that it can).
    stx, sty, stw, _sth = g["status"]
    sl = tpx(STATUS_LINE_H, k)   # one status line (the layout reserves two of these)
    status_font = element_font("upgrade.status")
    if upgrade is not None:
        status_text = fit_variants(status_font, stw, (
            f"Selected: {upgrade['name']} ({upgrade['category']}), {scraps(price)} | Scrap: {game.scrap}",
            f"{upgrade['name']}: {scraps(price)} | Scrap: {game.scrap}", f"Scrap: {game.scrap}"))
        text_in_rect(surface, status_text, (stx, sty, stw, sl), YELLOW, status_font)
        problem = game.upgrade_problem(upgrade["id"])
        if problem == "Already installed.":   # it can come off again
            color, variants = MUTED, ("Installed. UNINSTALL UPGRADE removes it: free, no time.", "Installed. You can uninstall it.",
                                      "Installed.")
        elif problem:
            color, variants = RED, (problem, problem.split(" for ")[0] + ".")
            if problem.startswith("Uninstall the "):   # another trailer is on the vehicle
                variants = (problem, "Uninstall the other trailer first.", "One trailer only.")
            elif problem == game.UPGRADE_ROAD_MESSAGE:
                variants = (problem, "Not on the road: wait until the convoy stops.", "Not on the road.")
        else:
            color = GREEN
            if game.upgrade_takes_day():
                variants = ("Ready: press INSTALL UPGRADE. It takes a day here.", "Press INSTALL UPGRADE (1 day).", "Ready.")
            else:
                variants = ("Ready: press INSTALL UPGRADE. Scrap only, no time here.", "Press INSTALL UPGRADE (no time).", "Ready.")
        why_text = fit_variants(status_font, stw, variants)
        text_in_rect(surface, why_text, (stx, sty + sl + 2, stw, sl), color, status_font)
    for button in buttons:
        button.draw(surface)

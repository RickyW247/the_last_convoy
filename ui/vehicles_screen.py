"""The vehicles screen of THE LAST CONVOY: the vehicle table, the preview card and the screen itself.
Drawing only."""
from functools import lru_cache

import pygame

from widgets import PIX, draw_frame, draw_panel

from .common import CARD_BG, scaled_image, SCREEN_BG
from config import PACE_CAR_SPEED_FACTOR, scraps
from layout_sizes import line_gap
from layout import LINE_H, table_pad, vehicle_card_layout, vehicle_row_at, vehicles_layout
from .pixel_art import choose_pixel_scale
from theme import BLUE, GREEN, MUTED, PANEL, PANEL_LIGHT, RED, ROAD, WHITE, YELLOW
from data.upgrade_data import overlays_of
from .vehicle_rendering import get_vehicle_source, get_vehicle_sprite
from data.vehicle_data import VEHICLE_ROLES, VEHICLE_SPECS, ability_info, short_vehicle_name
from textscale import text_k, tpx
from widgets import (draw_bar, draw_heading, draw_text, element_font, ellipsize, fit_variants, text_in_rect, text_surface,
                     wrap_pixels)


@lru_cache(maxsize=32)
def _smooth_picture(name, size, overlays=()):
    """The vehicle's full-resolution PNG (with its upgrade overlays) shrunk smoothly to `size` (cached per vehicle and size)."""
    return pygame.transform.smoothscale(get_vehicle_source(name, overlays), size)


# Stats in the order of the table columns SPD .. FUSE (the table's cells 2 to 8), and the ones where a lower number is better.
_TABLE_STAT_KEYS = ("speed", "health", "passengers", "cargo", "defense", "fuel_capacity", "fuel_consumption")
_LOWER_IS_BETTER = ("fuel_consumption",)
# The card's stat lines: (stat, label), in the order they are shown.
_CARD_STATS = (("passengers", "Seats"), ("cargo", "Cargo"), ("defense", "Defense"), ("speed", "Speed"),
               ("fuel_capacity", "Fuel"), ("fuel_consumption", "Fuel use"))
# Their short labels, used when the card is too narrow for the full ones (same order).
_CARD_STATS_SHORT = {"passengers": "Seat", "cargo": "Cargo", "defense": "Def", "speed": "Spd", "fuel_capacity": "Fuel",
                     "fuel_consumption": "Use"}


def _stat_color(stat, now, base, default):
    """GREEN when upgrades made this stat better than the vehicle type's own value, RED when they made it worse (the
    trailer's slower, thirstier rig), `default` when it is unchanged."""
    if now == base:
        return default
    better = now < base if stat in _LOWER_IS_BETTER else now > base
    return GREEN if better else RED


def _name_variants(name):
    """The vehicle's full name, then its short form (vehicle_data.VEHICLE_SHORT_NAMES) when it has one."""
    short = short_vehicle_name(name)
    return (name, short) if short != name else (name,)


def _fit_best(width, font, variant_sets):
    """The text of each set of `variant_sets` (each longest first) that fits `width` in `font`: the first variant that fits, else
    the last one (the caller's text_in_rect cuts it with "..."). The font is the element's own and never changes to fit."""
    return [fit_variants(font, width, variants) for variants in variant_sets]


def _flow_items(items, font, width, gap):
    """Lay (text, colour) items out left to right in lines no wider than `width`: [[(x, text, colour), ...], ...]."""
    lines, line, x = [], [], 0
    for text, color in items:
        w = font.size(text)[0]
        if line and x + w > width:
            lines.append(line)
            line, x = [], 0
        line.append((x, text, color))
        x += w + gap
    if line:
        lines.append(line)
    return lines


def _card_stat_lines(font, width, max_lines, stats, base, owned):
    """The card's stats as coloured lines in `font` (element "vehicles.card_stats"), in `max_lines` lines at most. A changed stat
    is first written out in full ("Speed 70 -> 76"); if that needs more lines than the card has, the short form with just the
    new number is used (still coloured). A font wider than 8 px gets a neat two-column grid when it fits (3 lines where a free
    flow of larger text needs 4). No stat is ever left out: if even the shortest wording needs more lines, those are returned."""
    lines = []
    # Wordings, roomiest first: full labels with "70 -> 76", full labels with the new number, short labels with the new number,
    # short labels packed with a single space between them. The last one is always returned whole: no stat is ever left out.
    for long_form, short_labels, tight in ((True, False, False), (False, False, False), (False, True, False), (False, True, True)):
        gap = font.size(" " if tight else "   ")[0]
        items = []
        for key, label in _CARD_STATS:
            now = stats[key]
            changed = owned and now != base[key]
            if short_labels:
                label = _CARD_STATS_SHORT[key]
            text = f"{label} {base[key]} -> {now}" if long_form and changed else f"{label} {now}"
            items.append((text, _stat_color(key, now, base[key], MUTED) if owned else MUTED))
        if font.size("W")[0] > 8:
            col_w = width // 2
            if (-(-len(items) // 2) <= max_lines
                    and all(font.size(text)[0] <= col_w - font.size(" ")[0] for text, _c in items)):
                return [[(column * col_w, text, color) for column, (text, color) in enumerate(items[i:i + 2])]
                        for i in range(0, len(items), 2)]
        lines = _flow_items(items, font, width, gap)
        if len(lines) <= max_lines:
            return lines
    return lines   # more lines than asked for: the caller's layout reserved them (_reserved_stat_lines), nothing is dropped


_RESERVE_CACHE = {}


def _reserved_ability_lines(font, width, background):
    """The lines of effect text (1 to 3) that the most demanding vehicle ability needs at this width: its full text if that is at
    most 3 lines, else its short wording. One value for every vehicle, so the layout of the card is the same whichever is selected."""
    key = ("ability", font.size("W")[0], font.get_linesize(), width, str(background))
    if key not in _RESERVE_CACHE:
        need = 1
        for name in VEHICLE_SPECS:
            info = ability_info(name, background)
            if not info:
                continue
            lines = len(wrap_pixels(info["text"], font, width)) or 1
            if lines > 3:
                lines = len(wrap_pixels(info["short"], font, width)) or 1
            need = max(need, min(3, lines))
        _RESERVE_CACHE[key] = need
    return _RESERVE_CACHE[key]


def _reserved_stat_lines(font, width):
    """The lines the stats need at this width, worked out with the largest value of every stat over all vehicles (at least 3), in the
    full wording or, when that needs more lines, the short one (_card_stat_lines).
    The same for every vehicle."""
    key = ("stats", font.size("W")[0], font.get_linesize(), width)
    if key not in _RESERVE_CACHE:
        worst = {stat: max(spec[stat] for spec in VEHICLE_SPECS.values()) for stat, _label in _CARD_STATS}
        for n in range(3, 9):   # the fewest lines (3 to 8) in which every stat fits, in the full or else the short wording
            _RESERVE_CACHE[key] = n
            if len(_card_stat_lines(font, width, n, worst, worst, False)) <= n:
                break
    return _RESERVE_CACHE[key]


def _draw_ability(surface, rect, vehicle_type, owned, font, lh, gap=0, background=None):
    """The vehicle's special ability in the card's ability rectangle (only called for a vehicle that has one), in `font` (element
    "vehicles.card_ability"). Its height says how many lines the layout could spare (layout.vehicles_layout): up to 4 lines = the
    name and three lines of effect, 3 = the name and two lines, 2 = the name and one line, 1 = "Name: short effect" on a single line. GREEN while the vehicle is in
    the convoy (the ability is working), MUTED while it is not owned (what recovering it would add). `background` is the player's
    background (the text of a few abilities depends on it, see vehicle_data.ability_info)."""
    ax, ay, aw, ah = rect
    info = ability_info(vehicle_type, background)
    head_color = GREEN if owned else MUTED
    step = lh + gap   # one line plus layout_sizes.GAPS["vehicles.card"]
    room = max(1, (ah + gap) // step)
    if room == 1:
        one_line = fit_variants(font, aw, (f"{info['name']}: {info['short']}", info["name"], info["name"].split()[0]))
        text_in_rect(surface, one_line, (ax, ay, aw, lh), head_color, font)
        return
    heading = fit_variants(font, aw, (f"ABILITY: {info['name']}", info["name"], info["name"].split()[0]))
    text_in_rect(surface, heading, (ax, ay, aw, lh), head_color, font)
    lines = wrap_pixels(info["text"], font, aw)
    if len(lines) > room - 1:   # too long for the lines there are at this card width: the short wording
        lines = wrap_pixels(info["short"], font, aw)
    if len(lines) > room - 1:   # still too long: the last line shows the cut
        lines = lines[:room - 1]
        lines[-1] = ellipsize(lines[-1], font, aw)
    for i, line in enumerate(lines):
        text_in_rect(surface, line, (ax, ay + (i + 1) * step, aw, lh), WHITE if owned else MUTED, font)


def draw_vehicle_card(surface, game, card, stacked=False):
    """Preview card for the selected vehicle in the rectangle `card`: picture, status, health or recovery cost and
    key stats. Rows that do not fit (the role text) are dropped by vehicle_card_layout. `stacked` is the full-width card of
    a narrow window (layout.vehicles_layout()["card_stacked"]): picture and ability on the left, the text rows on the right. Sizes (layout_sizes.py):
    "vehicles.card_name", "vehicles.card_role", "vehicles.card_ability", "vehicles.card_status", "vehicles.card_detail",
    "vehicles.card_stats"; none changes to fit, text that is too long is cut with "..." (or a shorter wording is used)."""
    card = tuple(card)
    size = surface.get_size()
    k = text_k(*size)   # the layout rows were scaled by this, so the row steps are too
    lh = tpx(LINE_H, k)
    gap = tpx(line_gap("vehicles.card"), k)   # layout_sizes.GAPS
    step = lh + gap
    name = game.selected_vehicle_type
    ability = ability_info(name, game.background)   # some abilities read differently for some backgrounds
    ability_font = element_font("vehicles.card_ability")
    role_font = element_font("vehicles.card_role")
    ability_lines = 0
    if ability:   # reserve only as many text lines as the effect text needs at this card width
        aw = max(0, card[2] - 2 * tpx(8, k))
        if stacked:   # the ability sits under the picture, in the left column (the picture box is as wide as that column)
            aw = vehicle_card_layout(card, k, 1, stacked=True)["picture"][2]
        ability_lines = len(wrap_pixels(ability["text"], ability_font, aw)) or 1
        if ability_lines > 2:   # the layout gives at most two text lines; _draw_ability then uses the short wording
            ability_lines = min(ability_lines, len(wrap_pixels(ability["short"], ability_font, aw)) or 1)
    # The role text may take a third line when the layout can spare it (it keeps the picture its room).
    role_lines = len(wrap_pixels(VEHICLE_ROLES.get(name, ""), role_font, max(0, card[2] - 2 * tpx(8, k)))) or 2
    inner_w = max(0, card[2] - 2 * tpx(8, k))
    parts = vehicle_card_layout(card, k, ability_lines, role_lines, stacked=stacked,
                                reserve_ability=_reserved_ability_lines(ability_font, inner_w, game.background),
                                stat_lines=_reserved_stat_lines(element_font("vehicles.card_stats"), inner_w))
    owned_vehicle = next((v for v in game.vehicles if v.vehicle_type == name), None)
    base_stats = VEHICLE_SPECS[name]
    stats = owned_vehicle.stats if owned_vehicle else base_stats   # an owned vehicle shows its upgraded numbers
    look = owned_vehicle.sprite_type if owned_vehicle else name              # ... and its upgraded picture
    overlays = overlays_of(owned_vehicle) if owned_vehicle else ()           # ... with the plates and so on it has installed
    draw_panel(surface, card, CARD_BG, -1)
    draw_frame(surface, card, BLUE, 1 * PIX)
    # The full name if it fits, else its short form (vehicle_data.VEHICLE_SHORT_NAMES), else the full name cut with "...".
    nx, ny, nw, nh = parts["name"]
    (name_text,) = _fit_best(nw, element_font("vehicles.card_name"), [_name_variants(name)])
    text_in_rect(surface, name_text, parts["name"], WHITE, element_font("vehicles.card_name"))

    if parts["role"]:
        rx, ry, rw, rh = parts["role"]
        role = VEHICLE_ROLES.get(name, "")
        role_room = max(2, (rh + gap) // step)   # the lines the layout gave the role text (2, or 3)
        role_wrapped = wrap_pixels(role, role_font, rw)
        if len(role_wrapped) > role_room:   # too long: the last line shows the cut
            role_wrapped = role_wrapped[:role_room]
            role_wrapped[-1] = ellipsize(role_wrapped[-1], role_font, rw)
        for i, line in enumerate(role_wrapped):
            draw_text(surface, line, rx, ry + i * step, MUTED, role_font)

    # Picture: the side-view sprite (facing west / left), scaled from the source image to fill the picture box.
    pic = pygame.Rect(parts["picture"])
    if pic.h >= 28 and pic.w >= 40:
        draw_panel(surface, pic, (70, 99, 102), 0)
        road_h = min(30, pic.h // 3)
        pygame.draw.rect(surface, ROAD, (pic.x, pic.bottom - road_h, pic.w, road_h))
        box = (pic.w - 12, pic.h - 10)
        source = get_vehicle_source(look, overlays)
        if source is not None:
            # The original PNG, shrunk smoothly to fit (never enlarged). The pixelated sprite enlarged 3x / 4x looked blurry
            # in a big card; the convoy scene still uses the pixelated one.
            fit = min(box[0] / source.get_width(), box[1] / source.get_height(), 1.0)
            pic_size = (max(1, int(source.get_width() * fit)), max(1, int(source.get_height() * fit)))
            picture = _smooth_picture(look, pic_size, overlays) if pic_size != source.get_size() else source
        else:   # the PNG could not be loaded: the placeholder sprite at a whole-number scale
            fine, coarse = get_vehicle_sprite(look, overlays=overlays), get_vehicle_sprite(look, coarse=True, overlays=overlays)
            index, scale = choose_pixel_scale([fine.get_size(), coarse.get_size()], box, (4, 4))
            sprite = (fine, coarse)[index]
            pic_size = (max(1, int(sprite.get_width() * scale)), max(1, int(sprite.get_height() * scale)))
            picture = scaled_image(("vehicle", look, overlays, index), sprite, pic_size)
        surface.blit(picture, (pic.centerx - pic_size[0] // 2, pic.bottom - 6 - pic_size[1]))

    if parts["ability"]:
        _draw_ability(surface, parts["ability"], name, owned_vehicle is not None, ability_font, lh, gap, game.background)

    ox, oy, ow, oh = parts["owned"]
    owned_text = "NOT OWNED"
    if owned_vehicle:
        owned_text = f"OWNED +{len(owned_vehicle.upgrades)}" if owned_vehicle.upgrades else "OWNED"   # +n: upgrades installed
    text_in_rect(surface, owned_text, parts["owned"], GREEN if owned_vehicle else MUTED, element_font("vehicles.card_status"))

    detail_font = element_font("vehicles.card_detail")
    dx, dy, dw, _dh = parts["detail"]
    if owned_vehicle:
        full = stats["health"]
        hp_color = GREEN if owned_vehicle.health >= 0.6 * full else (YELLOW if owned_vehicle.health >= 0.3 * full else RED)
        gained = full - base_stats["health"]   # upgrades raise (or lower) the maximum health
        (health_text,) = _fit_best(dw, detail_font, [((f"Health {owned_vehicle.health}/{full} ({gained:+d})",) if gained else ())
                                                     + (f"Health {owned_vehicle.health}/{full}",)])
        text_in_rect(surface, health_text, (dx, dy, dw, lh), _stat_color("health", full, base_stats["health"], WHITE), detail_font)
        draw_bar(surface, dx, dy + lh + 3, dw, tpx(10, k), owned_vehicle.health, full, hp_color)
    else:
        recover_text, starts_text = _fit_best(dw, detail_font, [
            (f"Recovery: {scraps(game.recovery_price(name))} + 1 day", f"Recovery: {scraps(game.recovery_price(name))}"),
            ("Starts at 70% health once recovered.", "Starts at 70% health.", "Starts at 70% HP.")])
        text_in_rect(surface, recover_text, (dx, dy, dw, lh), WHITE, detail_font)
        text_in_rect(surface, starts_text, (dx, dy + step, dw, lh), MUTED, detail_font)

    sx, sy, sw, sh = parts["stats"]
    stats_font = element_font("vehicles.card_stats")
    extra = parts.get("stats_extra", 0)   # spare room the layout spread between the stat lines (0 when the card has none)
    max_lines = parts.get("stats_lines") or (sh + gap) // step   # the lines the layout reserved (the stacked card has no such key)
    stat_lines = _card_stat_lines(stats_font, sw, max_lines, stats, base_stats, owned_vehicle is not None)
    for i, line in enumerate(stat_lines):
        for x, text, color in line:
            text_in_rect(surface, text, (sx + x, sy + i * (step + extra), sw - x, lh), color, stats_font)


ROW_HOVER_BG = (40, 60, 66)   # a table row under the mouse: between the zebra colour and the selected row's (46, 68, 74)

_TABLE_HEADERS = ("VEHICLE", "STATUS", "SPD", "HP", "PASS", "CARGO", "DEF", "FCAP", "FUSE")


# What each stat column header stands for, shown in a small popup above the header while the mouse is on it. Keyed by the
# column's index in _TABLE_HEADERS (0 VEHICLE and 1 STATUS have no popup).
_HEADER_TOOLTIPS = {2: "Speed", 3: "Health", 4: "Seats", 5: "Cargo storage", 6: "Defense", 7: "Fuel capacity", 8: "Fuel use"}

_TABLE_HEADERS_COMPACT = ("VEHICLE", "OWN", "SPD", "HP", "PASS", "CARGO", "DEF", "FCAP", "FUSE")


def vehicle_table_order(game):
    """The vehicle names in table order: owned vehicles first, then the ones not owned, each group in catalogue
    (VEHICLE_SPECS) order. Recovering a vehicle moves its row up into the owned group; abandoning it puts the row
    back in its usual catalogue spot among the not-owned ones. main.py's click handling must map a row index from
    layout.vehicle_row_at to a vehicle through this same list: vehicle_table_order(game)[index]."""
    owned_types = {vehicle.vehicle_type for vehicle in game.vehicles}
    # Bonus vehicles are listed only once unlocked (achievements; all of them in sandbox mode) or while owned.
    listed = game.listed_vehicle_types()
    return ([name for name in listed if name in owned_types]
            + [name for name in listed if name not in owned_types])


def _vehicle_table_rows(game, compact):
    """(vehicle name, [nine cell strings], [nine colours]) for each row of the vehicle table, owned vehicles first."""
    owned_by_type = {vehicle.vehicle_type: vehicle for vehicle in game.vehicles}
    rows = []
    for name in vehicle_table_order(game):
        base = VEHICLE_SPECS[name]
        vehicle = owned_by_type.get(name)
        owned = vehicle is not None
        stats = vehicle.stats if owned else base   # an owned vehicle shows its upgraded numbers
        status = "OWNED" if owned else ("-" if compact else "NOT OWNED")
        health = f"{vehicle.health}/{stats['health']}" if owned else str(stats["health"])
        cells = [name, status, stats["speed"], health, stats["passengers"], stats["cargo"], stats["defense"],
                 stats["fuel_capacity"], stats["fuel_consumption"]]
        colors = [WHITE, GREEN if owned else MUTED] + [WHITE if owned else MUTED] * 7
        if owned:   # an upgraded stat is green (red when the upgrade made it worse); the type's own value stays white
            for column, stat in enumerate(_TABLE_STAT_KEYS, start=2):
                colors[column] = _stat_color(stat, stats[stat], base[stat], colors[column])
        if owned and vehicle.health < stats["health"]:
            colors[3] = YELLOW   # a damaged vehicle's health stays yellow
        rows.append((name, [str(c) for c in cells], colors))
    return rows


def vehicle_page(game):
    """The page of the vehicle table that is showing (Game.vehicle_page; 0 until paging.clamp_pages has run)."""
    return getattr(game, "vehicle_page", 0)


def _popup_open(game):
    """True while a popup is open on top of the screen (the table then ignores the mouse: no row hover, no tooltips)."""
    return bool(game.confirm_popup or game.event_result or game.event_manager.active or game.abandon_pick_needed())


def _hovered_row(surface, game):
    """Index (into all vehicles) of the table row under the mouse, or None (also None while a popup is open on top of the screen).
    Same geometry as main.py's click handling (layout.vehicle_row_at)."""
    if _popup_open(game):
        return None
    width, height = surface.get_size()
    return vehicle_row_at(width, height, pygame.mouse.get_pos(), len(vehicle_table_order(game)), vehicle_page(game))


def _draw_vehicle_table(surface, game, g):
    """The vehicle catalogue: heading row and one row per vehicle type, drawn in the rectangles of `g`. Sizes: "vehicles.row"
    (the cells), "vehicles.table_head" (the heading row), "vehicles.page". They never change to fit: a vehicle name uses its
    short form when the full one is too wide, and any cell still too wide is cut with "..."."""
    table = pygame.Rect(g["table"])
    columns = g["columns"]
    row_h = g["row_h"]
    pad = table_pad(g["compact"])
    header = pygame.Rect(g["table_header"])
    draw_panel(surface, header, PANEL_LIGHT, 1)
    heads = _TABLE_HEADERS_COMPACT if g["compact"] else _TABLE_HEADERS
    font = element_font("vehicles.row")
    head_font = element_font("vehicles.table_head")
    for (x, w), label in zip(columns, heads):
        # A heading too wide for its column shows as much of its start as fits, down to its first letter (never "..." or nothing).
        variants = [label] + [label[:n] for n in range(len(label) - 1, 0, -1)]
        text_in_rect(surface, fit_variants(head_font, w - 2 * pad, variants), (x + pad, header.y, w - 2 * pad, header.h),
                     WHITE, head_font)

    all_rows = _vehicle_table_rows(game, g["compact"])
    per_page = g["per_page"]
    first = max(0, min(vehicle_page(game), g["pages"] - 1)) * per_page
    rows = all_rows[first:first + per_page]   # one page of the catalogue
    hovered = _hovered_row(surface, game)   # the row under the mouse gets a lighter background (and a hand cursor, main.py)
    for slot, (name, cells, colors) in enumerate(rows):
        index = first + slot   # the position in the whole catalogue (hover and the zebra stripes follow it)
        row = pygame.Rect(table.x, g["rows_top"] + slot * row_h, table.w, row_h - 2)
        if name == game.selected_vehicle_type:
            draw_panel(surface, row, (46, 68, 74), 0)
            draw_frame(surface, row, BLUE, 1 * PIX)
        elif index == hovered:
            draw_panel(surface, row, ROW_HOVER_BG, 0)
            draw_frame(surface, row, MUTED, 1 * PIX)
        elif index % 2 == 0:
            draw_panel(surface, row, CARD_BG, -1)
        for column, ((x, w), cell, color) in enumerate(zip(columns, cells, colors)):
            if column == 0:   # the vehicle name: its short form when the full name is too wide (cut with "..." if still too wide)
                cell = fit_variants(font, w - 2 * pad, _name_variants(name))
            elif column == 3 and "/" in cell:   # health "123/140": just the current health ("123") when the column is too narrow
                cell = fit_variants(font, w - 2 * pad, (cell, cell.split("/")[0]))
            elif column == 1 and cell == "NOT OWNED":   # a narrow status column: UNOWNED, then a dash (the compact table's wording)
                cell = fit_variants(font, w - 2 * pad, ("NOT OWNED", "UNOWNED", "-"))
            text_in_rect(surface, cell, (x + pad, row.y, w - 2 * pad, row.h), color, font)

    if g["paged"]:   # the PREV / NEXT buttons are in `buttons` (drawn by draw_vehicles_screen); the label sits between them
        page = max(0, min(vehicle_page(game), g["pages"] - 1))
        lx, ly, lw, lh_ = g["page_label"]
        page_font = element_font("vehicles.page")
        page_text = fit_variants(page_font, lw, (f"Page {page + 1} / {g['pages']}", f"{page + 1}/{g['pages']}"))
        text_in_rect(surface, page_text, (lx, ly, lw, lh_), MUTED, page_font, "center")


def _draw_header_tooltip(surface, game, g):
    """A small popup above the table column header under the mouse, naming the stat ("SPD" -> "Speed"). Drawn after
    everything else so it sits on top of the totals box and the preview card. Its size is "vehicles.tooltip"."""
    if _popup_open(game):
        return
    font = element_font("vehicles.tooltip")
    header = pygame.Rect(g["table_header"])
    mouse = pygame.mouse.get_pos()
    if not header.collidepoint(mouse):
        return
    for column, (x, w) in enumerate(g["columns"]):
        text = _HEADER_TOOLTIPS.get(column)
        if text is None or not x <= mouse[0] < x + w:
            continue
        pad = 2 * PIX
        image = text_surface(text, font, WHITE)
        box = pygame.Rect(0, 0, image.get_width() + 2 * pad + 2 * PIX, image.get_height() + 2 * pad + 2 * PIX)
        box.centerx = x + w // 2
        box.bottom = header.top - PIX   # just above the header
        box.clamp_ip(surface.get_rect())   # stays on screen at the edges
        draw_panel(surface, box, PANEL, 1)
        draw_frame(surface, box, BLUE, 1 * PIX)
        surface.blit(image, (box.x + (box.w - image.get_width()) // 2, box.y + (box.h - image.get_height()) // 2))
        return


def _summary_items(game, totals):
    """(full text, short text, ...) of each cell of the convoy totals, longest first (the fuel cell has two more, narrower ones).
    A shorter one is used, at any text size, in a cell too narrow for the longer (the short text always in the one-row shape)."""
    owned, kinds = len(game.vehicles), len(game.listed_vehicle_types())
    passengers = f"{game.survivors}/{totals['passengers']}"
    fuel = f"{game.fuel}/{totals['fuel_capacity']}"
    # The slowest vehicle sets the speed; the Formula 1 Car's Pace Car ability then boosts it (Game.convoy_stats).
    speed_note = (f"+{round((PACE_CAR_SPEED_FACTOR - 1) * 100)}% Pace Car" if game.has_ability("pace_car")
                  else "slowest vehicle")
    speed, defense, reduction = totals["speed"], game.total_defense(), game.defense_reduction()
    cargo = f"{game.cargo_used()}/{totals['cargo']}"
    # Each cell has several wordings, longest first, with small steps between them, so a line is only shortened as far as its
    # cell needs (the last one is short enough for the narrowest side column: vehicles.summary_min_chars).
    return [
        ("CONVOY TOTALS", "TOTALS"),
        (f"OWNED {owned} / {kinds}", f"OWNED {owned}/{kinds}", f"{owned}/{kinds}"),
        (f"SPEED {speed} ({speed_note})", f"SPEED {speed} ({speed_note.split()[0]})", f"SPEED {speed}", f"SPD {speed}"),
        (f"HEALTH {totals['health']}/{totals['max_health']}", f"HP {totals['health']}/{totals['max_health']}"),
        (f"PASSENGERS {passengers}", f"PASS {passengers}"),
        (f"CARGO {cargo}", f"CRG {cargo}"),
        (f"DEFENSE {defense} (-{reduction}% ambush)", f"DEFENSE {defense} (-{reduction}%)", f"DEF {defense} (-{reduction}%)",
         f"DEF {defense}"),
        # The fuel on hand is in the HUD already, so the narrower wordings drop it and keep the fuel use.
        (f"FUEL {fuel}  USE {totals['fuel_consumption']}/unit", f"FUEL USE {totals['fuel_consumption']}/unit",
         f"USE {totals['fuel_consumption']}/unit", f"USE {totals['fuel_consumption']}"),
    ]


def _draw_summary(surface, game, g, totals):
    """The totals of the WHOLE convoy (the table lists single vehicles), in their own framed box and the first cell says
    so. layout.vehicles_layout chooses the shape: a 4 x 2 grid, one row of 8 cells, or one column of 8 lines (g["summary_grid"]).
    At every text size a cell shows the full wording when it fits and the short wording when the cell is too narrow for
    the full one. The size is "vehicles.summary" and never changes to fit (a cell too wide is cut with "...")."""
    items = _summary_items(game, totals)
    mx, my, mw, mh = g["summary"]
    box = pygame.Rect(mx, my, mw, mh).inflate(10, 4)
    draw_panel(surface, box, PANEL_LIGHT, 1)
    draw_frame(surface, box, YELLOW, 1 * PIX)
    cols, grid_rows = g["summary_grid"]
    cell_h = mh // grid_rows
    if cols == 8:
        # one row: the cells are as wide as their short text is long (the second-shortest wording; a cell then takes the longest
        # wording that fits it, like in the other shapes)
        weights = [len(item[-2] if len(item) > 2 else item[-1]) + 2 for item in items]
        edges = [0]
        for weight in weights:
            edges.append(edges[-1] + weight)
        cells = [(mx + mw * edges[i] // edges[-1], my, mw * edges[i + 1] // edges[-1] - mw * edges[i] // edges[-1] - 6, cell_h)
                 for i in range(8)]
    else:
        col_w = mw // cols
        cells = [(mx + (i % cols) * col_w, my + (i // cols) * cell_h, col_w - 6, cell_h) for i in range(8)]
    font = element_font("vehicles.summary")
    for i, (variants, cell) in enumerate(zip(items, cells)):   # variants: full wording first, then ever shorter ones
        text = fit_variants(font, cell[2], variants)
        text_in_rect(surface, text, cell, YELLOW if i == 0 else WHITE, font)


def draw_vehicles_screen(surface, game, buttons):
    """Show the vehicle catalogue, ownership, specifications, and convoy totals, with the given buttons.

    Everything is placed by vehicles_layout for the window size; the summary and help text are left out when the
    window is too small for them. Sizes (layout_sizes.py): "vehicles.heading", "vehicles.subtitle", "vehicles.status" and the
    table's, summary's and card's own; none changes to fit, a line takes the longest of its wordings that fits and is cut with
    "..." otherwise.
    """
    g = vehicles_layout(*surface.get_size(), len(vehicle_table_order(game)))
    lh = tpx(LINE_H, g["k"])
    gap = tpx(line_gap("vehicles.card"), g["k"])   # layout_sizes.GAPS
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "VEHICLE MANAGEMENT", g["header"], element="vehicles.heading")

    if g["subtitle"]:
        sx, sy, sw, _sh = g["subtitle"]
        # The column abbreviations are explained by the tooltips on the table headers (_draw_header_tooltip).
        intro = ("Select a vehicle to upgrade or abandon it, or to recover it at a Truck Stop, Repair Depot or Military Installation. Each needs one driver.",
                 "Select a vehicle to recover, upgrade or abandon it. Each needs one driver.",
                 "Select a vehicle to recover, upgrade or abandon it.")   # (the side layout's help line is narrower: the card is beside it)
        sub_font = element_font("vehicles.subtitle")
        text_in_rect(surface, fit_variants(sub_font, sw, intro), (sx, sy, sw, lh), MUTED, sub_font)

    totals = game.convoy_stats()
    if g["summary"]:
        _draw_summary(surface, game, g, totals)

    _draw_vehicle_table(surface, game, g)
    draw_vehicle_card(surface, game, g["card"], g.get("card_stacked", False))

    # The convoy travels as one, so the location is not shown here.
    selected = game.selected_vehicle_type
    owned_types = {vehicle.vehicle_type for vehicle in game.vehicles}
    stx, sty, stw, _sth = g["status"]
    selected_variants = (f"Selected: {selected} | Scrap: {game.scrap}", f"{selected} | Scrap: {game.scrap}")
    if selected in owned_types:
        if game.abandon_confirm == selected:
            color = RED
            variants = (f"Click CONFIRM ABANDON to give up the {selected}. No refund.", "Click CONFIRM ABANDON. No refund.")
        elif len(game.vehicles) <= 1:
            color = MUTED
            variants = ("Your last vehicle can't be abandoned.", "Can't abandon your last vehicle.")
        else:
            color = MUTED
            variants = ("Abandoned vehicles can be recovered later (no refund).", "Abandoned vehicles can be recovered later.")
    elif game.adult_count() <= len(game.vehicles):
        color = RED
        variants = ("No spare adult survivor to drive another vehicle.", "No spare adult driver.", "No spare driver.")
    elif game.can_recover_here():
        cost = game.recovery_price(selected)
        color = MUTED
        variants = (f"Recovery: {scraps(cost)} + 1 day; vehicle starts at 70% health.", f"Recovery: {scraps(cost)} + 1 day.")
    else:
        color = MUTED
        variants = ("Recover vehicles in a stop with a Truck Stop, Depot or Military Installation.",
                    "Needs a stop with a Truck Stop, Depot or Military Inst.")
    status_font = element_font("vehicles.status")
    selected_text, status_text = _fit_best(stw, status_font, [selected_variants, variants])
    text_in_rect(surface, selected_text, (stx, sty, stw, lh), YELLOW, status_font)
    text_in_rect(surface, status_text, (stx, sty + lh + gap, stw, lh), color, status_font)
    for button in buttons:
        button.draw(surface, selected=(button.label == "CONFIRM ABANDON"))
    _draw_header_tooltip(surface, game, g)   # last, so it is on top of everything

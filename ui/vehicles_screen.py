"""The vehicles screen of THE LAST CONVOY: the vehicle table, the preview card and the screen itself.
Drawing only."""
from functools import lru_cache

import pygame

from widgets import PIX, draw_frame, draw_panel

from .common import CARD_BG, scaled_image, SCREEN_BG
from config import PACE_CAR_SPEED_FACTOR, VEHICLES_LINE_GAP, scraps
from layout import LINE_H, table_pad, vehicle_card_layout, vehicle_row_at, vehicles_layout
from .pixel_art import choose_pixel_scale
from theme import BLUE, FONT, GREEN, MUTED, PANEL, PANEL_LIGHT, RED, ROAD, SMALL, TINY, WHITE, YELLOW
from .vehicle_rendering import get_vehicle_source, get_vehicle_sprite
from upgrade_data import fully_upgraded_stats
from vehicle_data import BONUS_VEHICLES, STANDARD_VEHICLES, VEHICLE_ROLES, VEHICLE_SPECS, ability_info, short_vehicle_name
from textscale import text_k, text_level, tpx
from widgets import (draw_bar, draw_heading, draw_text, fit_variants, pick_font, screen_fonts, text_in_rect,
                     text_surface, wrap_pixels)


@lru_cache(maxsize=32)
def _smooth_picture(name, size):
    """The vehicle's full-resolution PNG shrunk smoothly to `size` (cached per vehicle and size)."""
    return pygame.transform.smoothscale(get_vehicle_source(name), size)


# Stats in the order of the table columns SPD .. FUSE (the table's cells 2 to 8), and the ones where a lower number is better.
_TABLE_STAT_KEYS = ("speed", "health", "passengers", "cargo", "defense", "fuel_capacity", "fuel_consumption")
_LOWER_IS_BETTER = ("fuel_consumption",)
# The card's stat lines: (stat, label), in the order they are shown.
_CARD_STATS = (("passengers", "Seats"), ("cargo", "Cargo"), ("defense", "Defense"), ("speed", "Speed"),
               ("fuel_capacity", "Fuel"), ("fuel_consumption", "Fuel use"))


def _stat_color(stat, now, base, default):
    """GREEN when upgrades made this stat better than the vehicle type's own value, RED when they made it worse (the
    trailer's slower, thirstier rig), `default` when it is unchanged."""
    if now == base:
        return default
    better = now < base if stat in _LOWER_IS_BETTER else now > base
    return GREEN if better else RED


def _text_fonts(small, tiny, row_h):
    """The fonts a line of text may use in a row `row_h` tall, largest first: `small` (16 px with the pixel font) when its
    line fits the row, then `tiny` (8 px). The screens used `tiny` for all their detail text, which is far too small in a
    big window; every line now takes the larger font whenever its text fits."""
    return (small, tiny) if small is not tiny and small.get_linesize() <= row_h else (tiny,)


def _name_variants(name):
    """The vehicle's full name, then its short form (vehicle_data.VEHICLE_SHORT_NAMES) when it has one."""
    short = short_vehicle_name(name)
    return (name, short) if short != name else (name,)


def _fit_best(width, height, variant_sets, fonts):
    """(font, [text, ...]) for lines of text that share one font, each in a box `width` x `height`: the first of `fonts`
    (largest first) whose line fits the height and in which one variant of EVERY set of `variant_sets` (each longest first)
    fits the width, with the first such variant of each set. When no font manages it: the last font and the last variant of
    each set (the caller's text_in_rect cuts it with "...")."""
    for font in fonts:
        if font.get_linesize() > height:
            continue
        chosen = [next((v for v in variants if font.size(v)[0] <= width), None) for variants in variant_sets]
        if None not in chosen:
            return font, chosen
    return fonts[-1], [variants[-1] for variants in variant_sets]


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


def _card_stat_lines(fonts, width, max_lines, stats, base, owned):
    """(font, lines): the card's stats as coloured lines, in the first of `fonts` (largest first) that holds them in
    `max_lines` lines. A changed stat is first written out in full ("Speed 70 -> 76"); if that needs more lines than the
    card has, the short form with just the new number is used (still coloured) before the next smaller font is tried."""
    lines = []
    for font in fonts:
        gap = font.size("   ")[0]
        for long_form in (True, False):
            items = []
            for key, label in _CARD_STATS:
                now = stats[key]
                changed = owned and now != base[key]
                text = f"{label} {base[key]} -> {now}" if long_form and changed else f"{label} {now}"
                items.append((text, _stat_color(key, now, base[key], MUTED) if owned else MUTED))
            if font is not fonts[-1]:
                # A neat two-column grid for the larger font: it takes 3 lines where a free flow of 16 px text needs 4.
                col_w = width // 2
                if (-(-len(items) // 2) <= max_lines
                        and all(font.size(text)[0] <= col_w - font.size(" ")[0] for text, _c in items)):
                    return font, [[(column * col_w, text, color) for column, (text, color) in enumerate(items[i:i + 2])]
                                  for i in range(0, len(items), 2)]
            lines = _flow_items(items, font, width, gap)
            if len(lines) <= max_lines:
                return font, lines
    return fonts[-1], lines[:max_lines]


def _draw_ability(surface, rect, vehicle_type, owned, tiny, lh, gap=0, small=None, background=None):
    """The vehicle's special ability in the card's ability rectangle (only called for a vehicle that has one). Its height
    says how many lines the layout could spare (layout.vehicles): 3 lines = the name and two lines of effect, 2 = the name
    and one line, 1 = "Name: short effect" on a single line. GREEN while the vehicle is in the convoy (the ability is
    working), MUTED while it is not owned (what recovering it would add). `background` is the player's background (the
    text of a few abilities depends on it, see vehicle_data.ability_info)."""
    ax, ay, aw, ah = rect
    info = ability_info(vehicle_type, background)
    head_color = GREEN if owned else MUTED
    step = lh + gap   # one line plus config.VEHICLES_LINE_GAP
    room = max(1, (ah + gap) // step)
    # The larger font (16 px) when the ability still fits its lines in it, else the 8 px one.
    if small is not None and small is not tiny and small.get_linesize() <= lh:
        if room == 1:
            if small.size(f"{info['name']}: {info['short']}")[0] <= aw:
                tiny = small
        elif (small.size(info["name"])[0] <= aw   # the heading may drop its "ABILITY: " prefix (fit_variants below)
              and min(len(wrap_pixels(info["text"], small, aw)), len(wrap_pixels(info["short"], small, aw))) <= room - 1):
            tiny = small
    if room == 1:
        one_line = fit_variants(tiny, aw, (f"{info['name']}: {info['short']}", info["name"], info["name"].split()[0]))
        text_in_rect(surface, one_line, (ax, ay, aw, lh), head_color, tiny)
        return
    heading = fit_variants(tiny, aw, (f"ABILITY: {info['name']}", info["name"], info["name"].split()[0]))
    text_in_rect(surface, heading, (ax, ay, aw, lh), head_color, tiny)
    lines = wrap_pixels(info["text"], tiny, aw)
    if len(lines) > room - 1:   # too long for the lines there are at this card width: the short wording
        lines = wrap_pixels(info["short"], tiny, aw)
    for i, line in enumerate(lines[:room - 1]):
        text_in_rect(surface, line, (ax, ay + (i + 1) * step, aw, lh), WHITE if owned else MUTED, tiny)


def draw_vehicle_card(surface, game, card):
    """Preview card for the selected vehicle in the rectangle `card`: picture, status, health or recovery cost and
    key stats. Rows that do not fit (the role text) are dropped by vehicle_card_layout."""
    card = tuple(card)
    size = surface.get_size()
    k = text_k(*size)   # the layout rows were scaled by this, so the fonts and row steps are too
    _medium, font, small, tiny = screen_fonts(size)
    lh = tpx(LINE_H, k)
    gap = tpx(VEHICLES_LINE_GAP, k)   # config.VEHICLES_LINE_GAP
    step = lh + gap
    name = game.selected_vehicle_type
    ability = ability_info(name, game.background)   # some abilities read differently for some backgrounds
    ability_lines = 0
    if ability:   # reserve only as many text lines as the effect text needs at this card width
        # Measured in the font _draw_ability will prefer (the larger one when its line fits the row), not in `tiny`:
        # 8 px text often fits on one line, so the block was made too short for the 16 px text and it fell back to 8 px.
        aw = max(0, card[2] - 2 * tpx(8, k))
        ability_font = small if (small is not tiny and small.get_linesize() <= lh
                                 and small.size(ability["name"])[0] <= aw) else tiny
        ability_lines = len(wrap_pixels(ability["text"], ability_font, aw)) or 1
        if ability_lines > 2:   # the layout gives at most two text lines; _draw_ability then uses the short wording
            ability_lines = min(ability_lines, len(wrap_pixels(ability["short"], ability_font, aw)) or 1)
    detail_fonts = _text_fonts(small, tiny, lh)   # the card's detail lines: the larger font where its text fits
    # The role text may take a third line when that lets it use the larger font (the layout allows it if the picture keeps its room).
    role_lines = 2
    if detail_fonts[0] is not tiny:
        role_lines = len(wrap_pixels(VEHICLE_ROLES.get(name, ""), detail_fonts[0], max(0, card[2] - 2 * tpx(8, k)))) or 2
    parts = vehicle_card_layout(card, k, ability_lines, role_lines)
    owned_vehicle = next((v for v in game.vehicles if v.vehicle_type == name), None)
    base_stats = VEHICLE_SPECS[name]
    stats = owned_vehicle.stats if owned_vehicle else base_stats   # an owned vehicle shows its upgraded numbers
    look = owned_vehicle.sprite_type if owned_vehicle else name              # ... and its upgraded picture
    draw_panel(surface, card, CARD_BG, -1)
    draw_frame(surface, card, BLUE, 1 * PIX)
    # The full name in the larger font if it fits, else the short form in the larger font, only then the full name in 8 px.
    nx, ny, nw, nh = parts["name"]
    name_font, (name_text,) = _fit_best(nw, nh, [_name_variants(name)], (font, small, tiny))
    text_in_rect(surface, name_text, parts["name"], WHITE, name_font)

    if parts["role"]:
        rx, ry, rw, rh = parts["role"]
        role = VEHICLE_ROLES.get(name, "")
        role_room = max(2, (rh + gap) // step)   # the lines the layout gave the role text (2, or 3 for the larger font)
        role_font = next((f for f in detail_fonts if len(wrap_pixels(role, f, rw)) <= role_room), tiny)
        for i, line in enumerate(wrap_pixels(role, role_font, rw)[:role_room]):
            draw_text(surface, line, rx, ry + i * step, MUTED, role_font)

    # Picture: the side-view sprite (facing west / left), scaled from the source image to fill the picture box.
    pic = pygame.Rect(parts["picture"])
    if pic.h >= 28 and pic.w >= 40:
        draw_panel(surface, pic, (70, 99, 102), 0)
        road_h = min(30, pic.h // 3)
        pygame.draw.rect(surface, ROAD, (pic.x, pic.bottom - road_h, pic.w, road_h))
        box = (pic.w - 12, pic.h - 10)
        source = get_vehicle_source(look)
        if source is not None:
            # The original PNG, shrunk smoothly to fit (never enlarged). The pixelated sprite enlarged 3x / 4x looked blurry
            # in a big card; the convoy scene still uses the pixelated one.
            fit = min(box[0] / source.get_width(), box[1] / source.get_height(), 1.0)
            pic_size = (max(1, int(source.get_width() * fit)), max(1, int(source.get_height() * fit)))
            picture = _smooth_picture(look, pic_size) if pic_size != source.get_size() else source
        else:   # the PNG could not be loaded: the placeholder sprite at a whole-number scale
            fine, coarse = get_vehicle_sprite(look), get_vehicle_sprite(look, coarse=True)
            index, scale = choose_pixel_scale([fine.get_size(), coarse.get_size()], box, (4, 4))
            sprite = (fine, coarse)[index]
            pic_size = (max(1, int(sprite.get_width() * scale)), max(1, int(sprite.get_height() * scale)))
            picture = scaled_image(("vehicle", look, index), sprite, pic_size)
        surface.blit(picture, (pic.centerx - pic_size[0] // 2, pic.bottom - 6 - pic_size[1]))

    if parts["ability"]:
        _draw_ability(surface, parts["ability"], name, owned_vehicle is not None, tiny, lh, gap, small, game.background)

    ox, oy, ow, oh = parts["owned"]
    status_font = pick_font((small, tiny), ["NOT OWNED"], ow, oh)
    owned_text = "NOT OWNED"
    if owned_vehicle:
        owned_text = f"OWNED +{len(owned_vehicle.upgrades)}" if owned_vehicle.upgrades else "OWNED"   # +n: upgrades installed
    text_in_rect(surface, owned_text, parts["owned"],
                  GREEN if owned_vehicle else MUTED, status_font)

    dx, dy, dw, _dh = parts["detail"]
    if owned_vehicle:
        full = stats["health"]
        hp_color = GREEN if owned_vehicle.health >= 0.6 * full else (YELLOW if owned_vehicle.health >= 0.3 * full else RED)
        gained = full - base_stats["health"]   # upgrades raise (or lower) the maximum health
        health_font, (health_text,) = _fit_best(dw, lh, [((f"Health {owned_vehicle.health}/{full} ({gained:+d})",) if gained else ())
                                                         + (f"Health {owned_vehicle.health}/{full}",)], detail_fonts)
        text_in_rect(surface, health_text, (dx, dy, dw, lh), _stat_color("health", full, base_stats["health"], WHITE), health_font)
        draw_bar(surface, dx, dy + lh + 3, dw, tpx(10, k), owned_vehicle.health, full, hp_color)
    else:
        recover_font, (recover_text, starts_text) = _fit_best(dw, lh, [
            (f"Recovery: {scraps(game.recovery_price(name))} + 1 day", f"Recovery: {scraps(game.recovery_price(name))}"),
            ("Starts at 70% health once recovered.", "Starts at 70% health.", "Starts at 70% HP.")], detail_fonts)
        text_in_rect(surface, recover_text, (dx, dy, dw, lh), WHITE, recover_font)
        text_in_rect(surface, starts_text, (dx, dy + step, dw, lh), MUTED, recover_font)

    sx, sy, sw, sh = parts["stats"]
    stat_font, stat_lines = _card_stat_lines(detail_fonts, sw, (sh + gap) // step, stats, base_stats, owned_vehicle is not None)
    for i, line in enumerate(stat_lines):
        for x, text, color in line:
            text_in_rect(surface, text, (sx + x, sy + i * step, sw - x, lh), color, stat_font)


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


def _worst_case_cells(compact, names):
    """The widest text each vehicle row can hold in each column, whatever the vehicle's current health or ownership
    is: an owned vehicle at full health ("1000/1000") with the widest status text."""
    status = "OWNED" if compact else "NOT OWNED"
    for name in names:
        base = VEHICLE_SPECS[name]
        stats = fully_upgraded_stats(name, base)   # the widest numbers the vehicle can reach with every upgrade installed
        yield [name, status, stats["speed"], f"{stats['health']}/{stats['health']}", stats["passengers"],
               stats["cargo"], stats["defense"], stats["fuel_capacity"], stats["fuel_consumption"]]


@lru_cache(maxsize=64)
def _table_font(columns, pad, row_h, compact, names, body, small, tiny):
    """The largest of body / small / tiny that fits: the row must be tall enough and every column after the name must
    hold its worst-case text in it. Falls back to tiny. (The vehicle name column is left out: one long name used to push
    the whole table down to the tiny font. A name too wide for its column is drawn in tiny, see _draw_vehicle_table.)

    Depends only on the table geometry (columns, cell padding, row height) and the fonts, so the font does not flip between
    sizes as a vehicle's health text changes width."""
    worst = list(_worst_case_cells(compact, names))
    for font in (body, small):
        if font.get_linesize() > row_h - 4:
            continue
        if all(font.size(str(cell))[0] <= w - 2 * pad
               for cells in worst for cell, (_x, w) in list(zip(cells, columns))[1:]):
            return font
    return tiny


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
    """The vehicle catalogue: heading row and one row per vehicle type, drawn in the rectangles of `g`."""
    _medium, body, small, tiny = screen_fonts(surface.get_size())
    table = pygame.Rect(g["table"])
    columns = g["columns"]
    row_h = g["row_h"]
    pad = table_pad(g["compact"])
    header = pygame.Rect(g["table_header"])
    draw_panel(surface, header, PANEL_LIGHT, 1)
    heads = _TABLE_HEADERS_COMPACT if g["compact"] else _TABLE_HEADERS
    font = _table_font(tuple(columns), pad, row_h, g["compact"], tuple(STANDARD_VEHICLES) + tuple(n for n in vehicle_table_order(game) if n in BONUS_VEHICLES), body, small, tiny)   # from the table geometry only, never the values
    # The heading row uses the table's font when every label fits its column and the row, else the tiny font.
    head_font = font if (font.get_linesize() <= header.h
                         and all(font.size(label)[0] <= w - 2 * pad for (_x, w), label in zip(columns, heads))) else tiny
    for (x, w), label in zip(columns, heads):
        text_in_rect(surface, label, (x + pad, header.y, w - 2 * pad, header.h), WHITE, head_font)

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
            if column == 0:   # the vehicle name: its short form when the full name is too wide for the table's font
                cell = next((v for v in _name_variants(name) if font.size(v)[0] <= w - 2 * pad), cell)
            # A cell too wide for the table's font (a long vehicle name) is drawn in the tiny one, never cut with "...".
            cell_font = font if font is tiny or font.size(str(cell))[0] <= w - 2 * pad else tiny
            text_in_rect(surface, cell, (x + pad, row.y, w - 2 * pad, row.h), color, cell_font)

    if g["paged"]:   # the PREV / NEXT buttons are in `buttons` (drawn by draw_vehicles_screen); the label sits between them
        page = max(0, min(vehicle_page(game), g["pages"] - 1))
        lx, ly, lw, lh_ = g["page_label"]
        page_font, (page_text,) = _fit_best(lw, lh_, [(f"Page {page + 1} / {g['pages']}", f"{page + 1}/{g['pages']}")],
                                            _text_fonts(small, tiny, lh_))
        text_in_rect(surface, page_text, (lx, ly, lw, lh_), MUTED, page_font, "center")
    return head_font


def _draw_header_tooltip(surface, game, g, font):
    """A small popup above the table column header under the mouse, naming the stat ("SPD" -> "Speed"). Drawn after
    everything else so it sits on top of the totals box and the preview card. `font` is the font the headers use."""
    if _popup_open(game):
        return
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
    """(full text, short text) of each cell of the convoy totals. The short text is only ever used at the Large and
    Extra large text sizes, in a cell too narrow for the full text."""
    owned, kinds = len(game.vehicles), len(game.listed_vehicle_types())
    passengers = f"{game.survivors}/{totals['passengers']}"
    fuel = f"{game.fuel}/{totals['fuel_capacity']}"
    # The slowest vehicle sets the speed; the Formula 1 Car's Pace Car ability then boosts it (Game.convoy_stats).
    speed_note = (f"+{round((PACE_CAR_SPEED_FACTOR - 1) * 100)}% Pace Car" if game.has_ability("pace_car")
                  else "slowest vehicle")
    return [
        ("CONVOY TOTALS", "TOTALS"),
        (f"OWNED {owned} / {kinds}", f"OWNED {owned}/{kinds}"),
        (f"SPEED {totals['speed']} ({speed_note})", f"SPD {totals['speed']}"),
        (f"HEALTH {totals['health']}/{totals['max_health']}", f"HP {totals['health']}/{totals['max_health']}"),
        (f"PASSENGERS {passengers}", f"PASS {passengers}"),
        (f"CARGO {game.cargo_used()}/{totals['cargo']}", f"CARGO {game.cargo_used()}/{totals['cargo']}"),
        (f"DEFENSE {game.total_defense()} (-{game.defense_reduction()}% ambush)",
         f"DEF {game.total_defense()} (-{game.defense_reduction()}%)"),
        (f"FUEL {fuel}  USE {totals['fuel_consumption']}/unit", f"FUEL {fuel} USE {totals['fuel_consumption']}"),
    ]


def _draw_summary(surface, game, g, totals, small, tiny):
    """The totals of the WHOLE convoy (the table lists single vehicles), in their own framed box and the first cell says
    so. layout.vehicles chooses the shape: a 4 x 2 grid, one row of 8 cells, or one column of 8 lines (g["summary_grid"]).
    Normal and Small text always show the full wording; Large and Extra large show the short wording in cells that are
    too narrow for the full one."""
    items = _summary_items(game, totals)
    short_ok = text_level() in ("Large", "Extra large")
    mx, my, mw, mh = g["summary"]
    box = pygame.Rect(mx, my, mw, mh).inflate(10, 4)
    draw_panel(surface, box, PANEL_LIGHT, 1)
    draw_frame(surface, box, YELLOW, 1 * PIX)
    cols, grid_rows = g["summary_grid"]
    cell_h = mh // grid_rows
    if cols == 8:
        # one row: the cells are as wide as their short text is long (the short wording is always used here)
        weights = [len(short) + 2 for _full, short in items]
        edges = [0]
        for weight in weights:
            edges.append(edges[-1] + weight)
        cells = [(mx + mw * edges[i] // edges[-1], my, mw * edges[i + 1] // edges[-1] - mw * edges[i] // edges[-1] - 6, cell_h)
                 for i in range(8)]
    else:
        col_w = mw // cols
        cells = [(mx + (i % cols) * col_w, my + (i // cols) * cell_h, col_w - 6, cell_h) for i in range(8)]
    shown_for_font = [short if short_ok else full for full, short in items]
    font = tiny
    for candidate in (small, tiny):
        if candidate.get_linesize() <= cell_h and all(candidate.size(text)[0] <= cell[2]
                                                     for text, cell in zip(shown_for_font, cells)):
            font = candidate
            break
    for i, ((full, short), cell) in enumerate(zip(items, cells)):
        if cols == 8:
            text = short
        else:
            text = fit_variants(font, cell[2], (full, short)) if short_ok else full
        text_in_rect(surface, text, cell, YELLOW if i == 0 else WHITE, font)


def draw_vehicles_screen(surface, game, buttons):
    """Show the vehicle catalogue, ownership, specifications, and convoy totals, with the given buttons.

    Everything is placed by vehicles_layout for the window size; the summary and help text are left out when the
    window is too small for them.
    """
    g = vehicles_layout(*surface.get_size(), len(vehicle_table_order(game)))
    _medium, _body, small, tiny = screen_fonts(surface.get_size())
    lh = tpx(LINE_H, g["k"])
    gap = tpx(VEHICLES_LINE_GAP, g["k"])   # config.VEHICLES_LINE_GAP
    text_fonts = _text_fonts(small, tiny, lh)   # the larger font for the help and status lines where its text fits
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "VEHICLE MANAGEMENT", g["header"])

    if g["subtitle"]:
        sx, sy, sw, _sh = g["subtitle"]
        # The column abbreviations are explained by the tooltips on the table headers (_draw_header_tooltip).
        intro = ("Select a vehicle to recover it or upgrade it (both need a Truck Stop, Repair Depot or Military Installation), or abandon it. Each needs one driver.",
                 "Select a vehicle to recover, upgrade or abandon it. Each needs one driver.")
        sub_font, (sub_text,) = _fit_best(sw, lh, [intro], text_fonts)
        text_in_rect(surface, sub_text, (sx, sy, sw, lh), MUTED, sub_font)

    totals = game.convoy_stats()
    if g["summary"]:
        _draw_summary(surface, game, g, totals, small, tiny)

    head_font = _draw_vehicle_table(surface, game, g)
    draw_vehicle_card(surface, game, g["card"])

    # The convoy travels as one, so the location is not shown here.
    selected = game.selected_vehicle_type
    owned_types = {vehicle.vehicle_type for vehicle in game.vehicles}
    stx, sty, stw, _sth = g["status"]
    selected_variants = (f"Selected: {selected} | Scrap: {game.scrap}", f"{selected} | Scrap: {game.scrap}")
    if selected in owned_types:
        if game.abandon_confirm == selected:
            color = RED
            variants = (f"Click CONFIRM ABANDON to give up the {selected}. No refund.", "Click CONFIRM ABANDON. No refund.")
        elif not game.can_upgrade_here():
            color = MUTED
            variants = ("Upgrades need a stop with a Truck Stop, Repair Depot or Military Installation.",
                        "Upgrade at a Truck Stop, Depot or Military Inst.", "Upgrade at a repair stop.")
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
    status_font, (selected_text, status_text) = _fit_best(stw, lh, [selected_variants, variants], text_fonts)
    text_in_rect(surface, selected_text, (stx, sty, stw, lh), YELLOW, status_font)
    text_in_rect(surface, status_text, (stx, sty + lh + gap, stw, lh), color, status_font)
    for button in buttons:
        button.draw(surface, selected=(button.label == "CONFIRM ABANDON"))
    _draw_header_tooltip(surface, game, g, head_font)   # last, so it is on top of everything

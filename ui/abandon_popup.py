"""The "which vehicles to abandon?" popup of THE LAST CONVOY (a convoy with more vehicles than adults to drive them).
All the vehicles that must go are ticked in this one popup. Drawing only; the rules are Game.abandon_pick_needed /
abandon_need / select_abandon / abandon_ready / abandon_picked_vehicle (game/convoy.py)."""
from layout.popups_layout import abandon_popup_layout
from layout_sizes import line_gap
from textscale import text_k, tpx
from theme import MUTED, PANEL, WHITE, YELLOW
from widgets import (PIX, draw_frame, draw_heading, draw_lines, draw_panel, element_font, fit_paragraph, fit_variants,
                     text_in_rect)


MAX_DETAIL_LINES = 2   # a vehicle's figures may wrap onto a second line


def _details(vehicle, suggested):
    """The figures shown beside a vehicle's button, longest variant first: [(separator, (item, ...)), ...]. The popup
    flows the items onto one or two lines and takes the first variant that fits in the largest font."""
    s = vehicle.stats
    health = f"HP {vehicle.health}/{s['health']}"
    # The suggested mark is part of the FIRST item of every variant, so it survives whichever variant fits.
    long_mark, short_mark = ("SUGGESTED: ", "* ") if suggested else ("", "")
    return (
        ("  ", (f"{long_mark}Seats {s['passengers']}", f"Cargo {s['cargo']}", f"Defense {s['defense']}",
                f"Fuel {s['fuel_capacity']}", health)),
        (" ", (f"{short_mark}Seats {s['passengers']}", f"Cargo {s['cargo']}", f"Def {s['defense']}",
               f"Fuel {s['fuel_capacity']}", health)),
        (" ", (f"{short_mark}S{s['passengers']}", f"C{s['cargo']}", f"D{s['defense']}",
               f"F{s['fuel_capacity']}", health)),
    )


def _flow(items, sep, font, width):
    """`items` joined by `sep` into lines no wider than `width` in `font`. A line breaks only BETWEEN items, so
    "Seats 2" is never split."""
    lines, current = [], ""
    for item in items:
        trial = current + sep + item if current else item
        if current and font.size(trial)[0] > width:
            lines.append(current)
            current = item
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def _fit_details(fonts, width, height, gap, variant_sets):
    """(font, [lines of each vehicle]) with ONE font for every row: the largest of `fonts` (largest first) in which every
    vehicle's figures fit `width` x `height` in at most MAX_DETAIL_LINES lines, using for each the first variant that does.
    When no font manages it: the smallest font, each vehicle's shortest variant, cut to the lines there is room for."""
    for font in fonts:
        room = min(MAX_DETAIL_LINES, (height + gap) // (font.get_linesize() + gap))
        if room < 1:
            continue
        chosen = []
        for variants in variant_sets:
            lines = next((l for l in (_flow(items, sep, font, width) for sep, items in variants) if len(l) <= room), None)
            if lines is None:
                break
            chosen.append(lines)
        else:
            return font, chosen
    font = fonts[-1]
    room = max(1, min(MAX_DETAIL_LINES, (height + gap) // (font.get_linesize() + gap)))
    return font, [_flow(v[-1][1], v[-1][0], font, width)[:room] for v in variant_sets]


def _draw_detail_lines(surface, rect, lines, font, color, gap):
    """The lines one under the other, as a block centred vertically in `rect`."""
    x, y, w, h = rect
    line_h = font.get_linesize()
    step = line_h + gap
    top = y + (h - (len(lines) * step - gap)) // 2
    for i, line in enumerate(lines):
        text_in_rect(surface, line, (x, top + i * step, w, line_h), color, font, "left")


def draw_abandon_popup(surface, game, buttons):
    """The popup drawn straight onto the (already dimmed) window from abandon_popup_layout; `buttons` are one per
    vehicle, then ABANDON. The highlighted vehicle's button is drawn pressed in. Nothing is drawn while no vehicle has
    to be given up."""
    if not buttons or not game.abandon_pick_needed():
        return
    vehicles = game.vehicles
    size = surface.get_size()
    g = abandon_popup_layout(*size, len(vehicles))
    message_font, row_font, tiny = element_font("abandon.message"), element_font("abandon.row"), element_font("abandon.hint")
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_frame(surface, g["panel"], YELLOW, 2 * PIX)

    draw_heading(surface, "ABANDON A VEHICLE" if game.abandon_need() == 1 else "ABANDON VEHICLES", g["title"], YELLOW,
                 None, "center", element="abandon.heading")

    # Kept short so it fits the message area at every window size (the long wording was cut off after "Choose 1 to leav").
    need = game.abandon_need()
    picked = set(game.abandon_marked_indices())
    suggested = set(game.suggested_abandon_indices())
    message = ("Not enough adult drivers. Pick 1 vehicle to leave behind." if need == 1 else
               f"Not enough adult drivers. Pick {need} vehicles to leave behind ({len(picked)}/{need}).")
    mx, my, mw, mh = g["message"]
    gap = tpx(line_gap("abandon.message"), text_k(*size))   # layout_sizes.GAPS["abandon.message"]
    font, lines = fit_paragraph(message, (message_font,), mw, mh, line_gap=gap)   # one size, whatever the window (cut with "..." if too long)
    draw_lines(surface, lines, (mx, my, mw, mh), font, WHITE, "center", gap)

    # The figures beside each vehicle: the larger font, wrapped onto a second line where one line is too short. Every row
    # uses the same font (the largest in which all of them fit), so the list looks even.
    detail_rect = g["details"][0]
    detail_font, detail_lines = _fit_details((row_font,), detail_rect[2], detail_rect[3], gap,   # one size: the shorter variants give way, not the font
                                             [_details(v, i in suggested) for i, v in enumerate(vehicles)])
    for i in range(len(vehicles)):
        buttons[i].draw(surface, selected=(i in picked))
        _draw_detail_lines(surface, g["details"][i], detail_lines[i], detail_font, YELLOW if i in picked else WHITE, gap)
    buttons[len(vehicles)].draw(surface)

    text_in_rect(surface, fit_variants(tiny, g["hint"][2], (
        "1-9 / Up / Down + SPACE: tick vehicles   |   ENTER on ABANDON: confirm   |   * = suggested",
        "1-9 / Up / Down, SPACE: tick | ENTER: abandon | * suggested",
        "SPACE: tick | ENTER")), g["hint"], MUTED, tiny, "center")

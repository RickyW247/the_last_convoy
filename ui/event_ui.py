"""Pygame overlay and click handling for player-choice events.

The event and result popups are drawn straight onto the (already dimmed) window from layout.popup_layout, in real
window pixels: the panel is centred and sized from the window, text is wrapped by pixel width and fitted to its
rectangle, and the buttons come from the same layout. Mouse positions are raw window coordinates.
"""
import pygame

from widgets import PIX, draw_frame, draw_panel

from game.effect_handler import (affordable_flags, ambush_scaled, command_adjusted, defended_loss, is_payment, resource_costs, shortfalls,
                            unmet_requirement_notes, vehicle_to_lose)
from config import EVENT_LINE_GAP, RESULT_LINE_GAP, RESULT_SECTION_GAP, scraps
from layout import LINE_H, popup_layout
from textscale import tpx
from theme import DISABLED_TEXT, GREEN, MEDIUM, MUTED, PANEL, RED, SMALL, TINY, WHITE, YELLOW
from widgets import (Button, draw_heading, draw_lines, ellipsize, fit_paragraph, fit_text, fit_variants, pick_font,
                     scaled_font, text_in_rect, text_ladder, wrap_pixels)


def _amount(count, field):
    """"3 food", "1 scrap", "4 scraps": an amount of a resource for a cost note."""
    return scraps(count) if field == "scrap" else f"{count} {field}"


def _effect_notes(game, choice):
    """Notes for what a choice does beyond spending supplies, with the numbers the effects will really apply (defense
    already taken off): "-13% HP" (damage to every vehicle), "-2 survivors", "lose Pickup Truck" (the vehicle that
    would be given up), "new vehicle". Without a `game` the defense is not counted and no vehicle is named."""
    notes = []
    for effect in choice.get("effects", []) or []:
        kind = effect.get("type")
        amount = int(effect.get("amount", 0))
        if kind == "vehicle_damage_pct" and amount > 0:
            notes.append(f"-{max(1, defended_loss(game, amount, effect))}% HP")
        elif kind == "vehicle_damage" and amount > 0:
            notes.append(f"-{amount} HP each")
        elif kind == "survivors" and amount < 0:
            lost = defended_loss(game, -amount, effect)
            if lost:
                notes.append(f"-{lost} survivor" + ("" if lost == 1 else "s"))
        elif kind == "vehicle_loss":
            vehicle = vehicle_to_lose(game)
            notes.append(f"lose {vehicle.vehicle_type}" if vehicle else "lose a vehicle")
        elif kind == "vehicle_gain":
            notes.append("new vehicle")
        elif kind == "berths" and amount > 0:
            notes.append(f"+{amount} ship berths")
    return notes


def _choice_text(index, choice, game, flags, event=None):
    """(label, note) of a choice's button. A choice that spends supplies shows its cost, "[-3 scrap]", a penalty
    "[lose up to 5 fuel]"; what else it does is added (see _effect_notes). A choice the convoy cannot take (greyed out)
    shows what is missing instead: "[need 3 scrap, have 1]" or what it requires ("[needs 2+ vehicles]"). Without a
    `game` only the cost and the effects are shown. With the `event` of a road ambush the losses shown are the ones the
    difficulty will really apply (effect_handler.ambush_scaled), and survivor losses show what Tactical Command leaves of them
    (effect_handler.command_adjusted); what a payment costs is never scaled."""
    label = f"{index + 1}.  {choice.get('label', 'Continue')}"
    if event is not None and game is not None and not is_payment(choice):
        choice = dict(choice, effects=ambush_scaled(game, event, choice.get("effects")))
    if game is not None:   # Tactical Command (Mobile Command Vehicle): the survivors it spares, as resolve_choice applies them
        choice = dict(choice, effects=command_adjusted(game, choice.get("effects"))[0])
    costs = resource_costs(choice)
    parts = []
    if game is not None and not flags[index]:
        parts += unmet_requirement_notes(game, choice)
        if is_payment(choice):
            parts += [f"need {_amount(need, field)}, have {have}" for field, need, have in shortfalls(game, choice)]
    else:
        if costs and is_payment(choice):
            parts.append(", ".join(f"-{_amount(need, field)}" for field, need in costs.items()))
        elif costs:   # a penalty: always pickable, takes what the convoy has
            parts.append("lose up to " + ", ".join(_amount(need, field) for field, need in costs.items()))
        parts += _effect_notes(game, choice)
    return label, ("  [" + "; ".join(parts) + "]") if parts else ""


def _flags(event, game):
    """Which choices can be picked (all of them when no `game` is given)."""
    choices = event.get("choices", [])
    return affordable_flags(game, choices) if game is not None else [True] * len(choices)


def _option_font(event, g, size, game=None):
    """The one font of the event popup's options: the largest of the window's text ladder in which every option (with its
    cost note) fits its button. The description never uses a bigger one, so the popup's text is one consistent size."""
    choices, flags = event.get("choices", []), _flags(event, game)
    labels = ["".join(_choice_text(i, c, game, flags, event)) for i, c in enumerate(choices)] or ["1.  Continue"]
    _x, _y, w, h = g["buttons"][0]
    ladder = list(text_ladder(size))
    for font in ladder:   # the largest font in which every option fits its button, wrapped onto as many lines as needed
        if all(len(wrap_pixels(text, font, w - 16)) * font.get_linesize() <= h - 8 for text in labels):
            return font
    return ladder[-1]


class WrappedButton(Button):
    """An event option whose text wraps onto several lines instead of shrinking. The base class draws the button (panel,
    focus ring) with an empty label; the wrapped lines are drawn on top, centred."""

    def draw(self, surface, selected=False):
        label = self.label
        self.label = ""
        try:
            super().draw(surface, selected)
        finally:
            self.label = label
        rect, font = self.rect, self.font
        room = rect.w - 16
        lines = wrap_pixels(label, font, room)
        step = font.get_linesize()
        y = rect.y + (rect.h - step * len(lines)) // 2
        color = WHITE if self.enabled else DISABLED_TEXT
        for line in lines:
            text_in_rect(surface, line, (rect.x + 8, y, room, step), color, font, "center")
            y += step


def make_event_buttons(event, size, game=None):
    """Build one shared Button per choice, stacked at the bottom of the popup of a window of this size; each
    button's action returns its choice index. With a `game`, a choice the convoy cannot pay for is disabled (greyed out:
    no click, no focus) and says what is missing; where a label is too long the cost note is kept and the label cut."""
    choices = event.get("choices", [])
    g = popup_layout(int(size[0]), int(size[1]), "event", max(1, len(choices)))
    flags = _flags(event, game)
    font = _option_font(event, g, size, game)
    buttons = []
    for i, choice in enumerate(choices):
        label, note = _choice_text(i, choice, game, flags, event)
        buttons.append(WrappedButton(g["buttons"][i], label + note, lambda index=i: index, flags[i], font=font))
    return buttons


def _draw_panel(surface, g):
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_frame(surface, g["panel"], YELLOW, 2 * PIX)


# EVENT_LINE_GAP and RESULT_LINE_GAP (config.py): px between the lines of the description / of the result, at the
# default text size (scaled with the window, like the rows).# RESULT_SECTION_GAP (config.py): px above and below the RESULT heading and after the "You chose" line.


def plan_description(event, size, buttons=None, game=None):
    """(font, lines, gap, cut, shrunk) for the event popup's description: what the overlay draws, and whether it
    had to be cut with "..." (cut) or set in a smaller font than the options use (shrunk)."""
    g = popup_layout(int(size[0]), int(size[1]), "event", max(1, len(event.get("choices", []))))
    if buttons is None:
        buttons = make_event_buttons(event, size, game)
    option_font = buttons[0].font if buttons and buttons[0].font else _option_font(event, g, size, game)
    ladder = tuple(f for f in text_ladder(size) if f.get_linesize() <= option_font.get_linesize())
    text = event.get("description", "Choose how the convoy should respond.")
    _bx, _by, bw, bh = g["body"]
    gap = tpx(EVENT_LINE_GAP, g["k"])
    font, lines = fit_paragraph(text, ladder, bw, bh, line_gap=gap)
    cut = len(lines) < len(wrap_pixels(text, font, bw))
    shrunk = font.get_linesize() < ladder[0].get_linesize()
    return font, lines, gap, cut, shrunk


def draw_event_overlay(surface, event, buttons=None, game=None):
    """The event popup: title, the description (wrapped by pixel width, in the largest font that fits), a hint and
    the choice buttons. main.py dims the window behind it first. `buttons` are the frame's buttons (they carry the
    keyboard focus outline); they are built here (for `game`) when not given."""
    size = surface.get_size()
    if buttons is None:
        buttons = make_event_buttons(event, size, game)
    g = popup_layout(*size, "event", max(1, len(event.get("choices", []))))
    _draw_panel(surface, g)
    draw_heading(surface, event.get("title", "Unexpected Event"), g["title"], YELLOW, None, "center")

    font, lines, gap, _cut, _shrunk = plan_description(event, size, buttons, game)
    draw_lines(surface, lines, g["body"], font, WHITE, "center", gap)

    count = max(1, len(event.get("choices", [])))
    keys = f"1-{count}" if count > 1 else "1"
    tiny = scaled_font(size, 13)
    text_in_rect(surface, fit_variants(tiny, g["hint"][2], (
        f"{keys}: choose   |   Tab or arrows: move   |   ENTER: select",
        f"{keys}: choose | Tab: move | ENTER: select", f"{keys}: choose")),
        g["hint"], MUTED, tiny, "center")
    for button in buttons:
        button.draw(surface)


def make_result_buttons(result, size):
    """The single OK button on the result popup of a window of this size; its action returns True."""
    return [Button(popup_layout(int(size[0]), int(size[1]), "result")["buttons"][0], "OK [Enter]", lambda: True)]


def _plan_result(result, width, height, fonts=(MEDIUM, SMALL, TINY), line_h=LINE_H, gap=2, section=6):
    """What fits the result popup's body: (font, [(text, colour, kind)]) with kind "chosen", "outcome", "heading",
    "change" or "more". The largest font in which everything fits is used; in the smallest one the result list is
    shortened to "+N more" and then the outcome text is cut with "...", so the cut is always visible."""
    chosen = result.get("choice")
    outcome = result.get("outcome") or "The convoy moves on."
    changes = list(result.get("changes", []))
    for index, font in enumerate(fonts):
        step = font.get_linesize() + gap
        last = index == len(fonts) - 1
        out_lines = wrap_pixels(outcome, font, width)
        shown = [(text, GREEN if good else RED, "change") for text, good in changes] or \
                [("No lasting effect.", MUTED, "change")]
        head = [(f"You chose: {chosen}", MUTED, "chosen")] if chosen else []

        def total(out_n, change_items):
            # the RESULT heading, the space around it, and the space after the "You chose" line
            extra = line_h + 2 * section + (section if head else 0)
            return (len(head) + out_n + len(change_items)) * step + extra

        if total(len(out_lines), shown) <= height:
            break
        if last:
            items = shown
            keep = len(items)
            while keep > 0 and total(len(out_lines), shown) > height:
                keep -= 1   # show one result less, and say how many are left out
                shown = items[:keep] + [(f"+{len(items) - keep} more", MUTED, "more")]
            while len(out_lines) > 1 and total(len(out_lines), shown) > height:
                out_lines = out_lines[:-1]
                out_lines[-1] = ellipsize(out_lines[-1], font, width)
    plan = head + [(line, WHITE, "outcome") for line in out_lines]
    plan.append(("RESULT", MUTED, "heading"))
    plan += shown
    return font, plan


def draw_event_result_overlay(surface, result, buttons=None):
    """Show what the chosen option did: the outcome text and every resource that changed. `buttons` are the
    frame's buttons (the OK button carries the focus outline); they are built here when not given."""
    size = surface.get_size()
    g = popup_layout(*size, "result")
    _draw_panel(surface, g)
    draw_heading(surface, result.get("title", "Event"), g["title"], YELLOW, None, "center")
    bx, by, bw, bh = g["body"]
    line_h = tpx(LINE_H, g["k"])
    gap = tpx(RESULT_LINE_GAP, g["k"])   # config.RESULT_LINE_GAP
    section = tpx(RESULT_SECTION_GAP, g["k"])   # space between "You chose", the outcome, RESULT and the list
    font, plan = _plan_result(result, bw, bh, text_ladder(size), line_h, gap, section)
    step = font.get_linesize() + gap
    y = by
    for text, color, kind in plan:
        if kind == "heading":
            y += section
            # the heading is drawn in the body font (it used to be the 8 px tiny font, too small to read)
            text_in_rect(surface, text, (bx, y, bw, line_h), color, font, "center")
            y += line_h + section
        else:   # "chosen", "outcome", "change" and "more" lines are all drawn the same way
            text_in_rect(surface, text, (bx, y, bw, step), color, font, "center")
            y += step
            if kind == "chosen":
                y += section
    for button in (buttons if buttons is not None else make_result_buttons(result, size)):
        button.draw(surface)


def handle_result_click(pos, result, size):
    """True if the OK button on the result popup was clicked (`pos` is a window pixel)."""
    return any(button.clicked(pos) for button in make_result_buttons(result, size))


def handle_event_click(pos, event, size, game=None):
    """Return the index of the clicked choice, or None if no button was clicked (`pos` is a window pixel). A choice the
    convoy cannot pay for (disabled button) cannot be clicked."""
    for button in make_event_buttons(event, size, game):
        if button.clicked(pos):
            return button.action()
    return None

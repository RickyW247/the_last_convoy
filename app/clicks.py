"""Mouse and touch input of THE LAST CONVOY: what a click, a wheel notch, a swipe or a drag does.

hit_test(game, layout, pos) says what is under the pointer that is clickable but is not a Button (a map stop, a vehicle-table
row, an upgrade row, the minimap, a vehicle's name label, the selected vehicle's arrows / info icon). It is the ONE place that
knows this: handle_click acts on it and cursor.clickable_under_mouse shows the hand cursor for it, so the two cannot disagree.
When something new becomes clickable, add it to hit_test and to handle_click, and nowhere else.

main.py's event loop calls:
  handle_click(...)         a left click (after the popups that take input of their own have had their turn),
  handle_scroll(...)        the mouse wheel (the lore text, the instructions pages, the paged tables ...) and the sideways touch pan (TOUCHPAN) that slides a long convoy,
  handle_convoy_drag(...)   mouse motion / button-up while a convoy name label is pressed (select, or drag to re-order),
  drop_lost_drag(game)      once a frame: forgets a drag whose button-up never arrived,
and gives touch.filter() touch_grab / touch_pan (as lambdas over game and layout).
"""
import pygame

from app.buttons import make_buttons, make_end_buttons, make_site_buttons
from app.keys import ROW_CLICK_LABEL, play_click, press_button, press_convoy_control
from app import popup_draw, touch
from credits_items import turn_credits_page
from layout import node_at, site_popup_layout, vehicle_row_at
from layout.upgrade_layout import upgrade_row_at
from paging import turn_upgrade_page, upgrade_page
from ui import SCROLL_STEP, scroll_instructions
from ui.convoy_ui import pan_convoy, scene_rect, selected_box_at, vehicle_control_at, vehicle_label_at
from ui.background_screen import scroll_details
from ui.site_map import site_at
from ui.screens import scroll_lore
from ui.vehicles_screen import vehicle_table_order


def convoy_free(game):
    """The convoy screen is stopped and no popup (abandon, confirm, result, event, ending, sites) is open."""
    return (game.screen == "convoy" and game.status == "playing" and not game.on_road()
            and popup_draw.popup_kind(game) is None)


def hit_test(game, layout, pos):
    """What is under `pos` that is clickable but not a Button, as (kind, value), or None. Nothing once the run has ended.

    kind / value: "stop" / the map stop; "vehicle_row" / the vehicle type of that table row; "upgrade_row" / the upgrade id;
    "control" / (kind, vehicle type) of the selected vehicle's arrow or info icon; "minimap" / None (a giant TRAVEL button);
    "label" / the vehicle type whose name label it is. On the convoy screen the controls win over the minimap and the
    minimap over the labels; Buttons (the scroll arrows among them) are checked by handle_click, between the controls and
    the minimap. The caller says whether a popup is open (none of these can be clicked then)."""
    if game.status != "playing":
        return None
    width, height = layout["width"], layout["height"]
    if game.screen == "map":
        stop = node_at(width, height, pos)   # the same positions the map is drawn with (layout.map_layout)
        return None if stop is None else ("stop", stop)
    if game.screen == "convoy" and not game.on_road():
        control = vehicle_control_at(pos)   # the selected vehicle's arrows / info icon (drawn over the scene)
        if control is not None:
            return "control", control
        if pygame.Rect(layout["minimap"]).collidepoint(pos):
            return "minimap", None
        label = vehicle_label_at(pos)
        return None if label is None else ("label", label)
    if game.screen == "vehicles":
        names = vehicle_table_order(game)   # owned vehicles first, as the table is drawn
        index = vehicle_row_at(width, height, pos, len(names), getattr(game, "vehicle_page", 0))   # an index into all vehicles, whatever the page
        return ("vehicle_row", names[index]) if index is not None and 0 <= index < len(names) else None
    if game.screen == "upgrade":
        ids = [upgrade["id"] for upgrade in game.available_upgrades()]
        index = upgrade_row_at(width, height, pos, len(ids), upgrade_page(game, (width, height)))   # an index into all upgrades, whatever the page
        return ("upgrade_row", ids[index]) if index is not None and 0 <= index < len(ids) else None
    return None


def site_under_pointer(game, size, pos):
    """The index of the site whose block of the SCAVENGE popup's minimap is under `pos`, or None (also when the popup has
    no minimap because the window is too small)."""
    sites = game.current_sites()
    g = site_popup_layout(int(size[0]), int(size[1]), len(sites))
    if g["map"] is None:
        return None
    return site_at(g["map"], game.current_stop().get("name", ""), sites, pos)


def handle_click(game, layout, size, pos, nav, hidden):
    """A left click at `pos` (raw window pixels) that no modal popup took: the SCAVENGE popup, the screen's rows, stops and
    buttons, the convoy's name labels and minimap, or the ending screen's buttons. `hidden` is Game.popups_suspended()."""
    if game.site_picker and not hidden and game.status == "playing":
        site_buttons = make_site_buttons(game, size)   # the SCAVENGE popup is modal
        for i, button in enumerate(site_buttons):
            if button.clicked(pos):
                press_button(game, button)
                nav.after_site_pick(site_buttons, i)   # a picked site: the focus moves to SCAVENGE
                break
        else:   # no button: a click on a site's block of the minimap picks it, like its button
            i = site_under_pointer(game, size, pos)
            if i is not None:
                press_button(game, site_buttons[i])
                nav.after_site_pick(site_buttons, i)
        return
    if not (game.status == "playing" or game.screen in ("history", "achievements")):   # history and achievements are also clickable after the run ended
        for button in make_end_buttons(game, size):   # victory / game over screen
            if button.clicked(pos):
                button.action()
                play_click(game)
                break
        return

    hit = hit_test(game, layout, pos)
    kind, value = hit if hit is not None else (None, None)
    if kind == "vehicle_row":
        if value != game.selected_vehicle_type:
            game.abandon_confirm = None   # picking another row cancels a pending abandon
        game.selected_vehicle_type = value
        play_click(game, ROW_CLICK_LABEL)   # the rows are not buttons, so they need their own click
    elif kind == "upgrade_row":
        game.select_upgrade(value)
        play_click(game, ROW_CLICK_LABEL)
    elif kind == "stop":
        game.select_destination(value)   # any stop to look at; travel() only goes to connected ones
        play_click(game, "MAP STOP")   # the stops are not buttons, so they need their own click

    # The selected vehicle's arrows / info icon (drawn over the scene) win over everything under them.
    control = value if kind == "control" else None
    # Built with the same layout the screen is drawn with, so clicks match the buttons on screen.
    buttons = make_buttons(game, layout) if control is None else []
    if game.on_road():
        buttons = [b for b in buttons if b.label == "MENU"]   # travelling: only MENU is clickable
    for button in buttons:
        if button.clicked(pos):
            press_button(game, button)
            break
    else:
        # No button was hit (so the scroll arrows over the scene win): a click on a vehicle's name label selects that
        # vehicle (its arrows and info icon appear; a second click deselects it), and the selected vehicle's own
        # controls move it or open its entry in the vehicles screen.
        if control is not None:
            press_convoy_control(game, *control)
        elif kind == "minimap":
            game.screen = "map"   # the minimap acts as a giant TRAVEL button
            play_click(game, "TRAVEL")
        elif kind == "label":
            game.begin_convoy_press(value, pos)   # a click selects on release; a drag moves the vehicle
        elif game.convoy_selected is not None and convoy_free(game) and not selected_box_at(pos):
            game.clear_convoy_focus()   # a click anywhere else (not the selected vehicle's box, a label or its controls) deselects


def handle_scroll(game, event, size, layout, *, abandon_up, confirm_up, result_up, event_up):
    """A MOUSEWHEEL event (a swipe becomes wheel notches, see touch.py) or a TOUCHPAN event (a finger dragged sideways over
    the convoy scene). The *_up flags say which popups are open; a screen under a popup that takes input does not scroll."""
    if event.type == touch.TOUCHPAN:
        if convoy_free(game):
            pan_convoy(game, event.dx, scene_rect(layout["scene"]))   # the convoy follows the finger
        return
    screen = game.screen
    if screen == "lore":
        if not (confirm_up or result_up or event_up or abandon_up):
            scroll_lore(game, lines=-event.y * 2)   # a long story that does not fit its box: two lines a notch (does nothing when it fits)
    elif screen in ("background", "background_info"):
        if not (confirm_up or result_up or event_up or abandon_up):
            scroll_details(lines=-event.y * 2)   # details text taller than its box: two lines a notch (does nothing when it fits)
    elif screen == "instructions":
        if not (result_up or event_up) and event.y:
            # Like the credits: wheel up = the page before, wheel down = the next page. A page that overflows (one row taller than
            # the body) scrolls first; once the scroll cannot move any further the same notch turns the page.
            before = scroll_instructions(game, size, 0)
            if scroll_instructions(game, size, -event.y * SCROLL_STEP) == before:   # nothing to scroll, or already at its end
                game.turn_instructions_page(-1 if event.y > 0 else 1)   # clamped to the pages that exist
    elif screen in ("vehicles", "upgrade"):
        if not (confirm_up or result_up or event_up or abandon_up) and event.y:   # wheel up: the page before; the page is kept in range
            step = -1 if event.y > 0 else 1
            if screen == "vehicles":
                game.vehicle_page = getattr(game, "vehicle_page", 0) + step   # clamp_screens keeps it in range
            else:
                turn_upgrade_page(game, size, upgrade_page(game, size) + step)   # a paged upgrade table
    elif screen in ("history", "achievements", "credits"):
        if not (confirm_up or result_up or event_up):
            if screen == "history":
                game.scroll_history(-event.y * 3)   # three rows a notch; clamp_screens keeps it in range
            elif event.y:
                if screen == "achievements":
                    game.achievement_page += -1 if event.y > 0 else 1   # clamp_screens keeps it in range
                else:
                    turn_credits_page(size, -1 if event.y > 0 else 1)   # wheel up: the page before


def handle_convoy_drag(game, event):
    """MOUSEMOTION / MOUSEBUTTONUP while a convoy name label is pressed: past a few pixels the press becomes a drag, and the
    release either selects the vehicle (a click) or drops it where it was dragged."""
    if game.convoy_drag is None:
        return
    if event.type == pygame.MOUSEMOTION:
        game.convoy_drag_motion(event.pos)
    elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
        if game.end_convoy_press() is not None:   # "click": selected / deselected, "drop": the dragged vehicle was let go
            play_click(game, ROW_CLICK_LABEL)


def drop_lost_drag(game):
    """Once a frame: a drag whose button-up never arrived (focus change, pointer left the window) is forgotten; the order
    stays where it is."""
    if game.convoy_drag is not None and touch.CHECK_BUTTON_STATE and not pygame.mouse.get_pressed()[0]:
        game.convoy_drag = None


def touch_grab(game, pos):
    """A finger going down on a convoy name label drags it: touch.py must not hold that press back."""
    return (game.screen == "convoy" and game.status == "playing" and not game.on_road() and not game.site_picker
            and not game.event_manager.active and not game.popups_suspended()
            and vehicle_label_at(pos) is not None and vehicle_control_at(pos) is None)


def touch_pan(game, layout, pos):
    """A finger going down on the convoy scene: swiping sideways slides a long convoy along (see handle_scroll)."""
    return convoy_free(game) and scene_rect(layout["scene"]).collidepoint(pos)

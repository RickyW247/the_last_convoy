"""The mouse cursor of THE LAST CONVOY: a hand over everything clickable, the arrow elsewhere.

update_mouse_cursor(buttons, over_clickable) sets the shape once per frame (only when it changes). clickable_under_mouse(...)
says whether the mouse is over a clickable thing that is not a Button; it mirrors the click handling in main.py, so when a
click is added there (a map stop, a table row, a vehicle name label, the minimap), add it here too.
reset_cursor() forgets the shape last set: main.py calls it after the window mode changes (fullscreen on / off), because
the new window starts with the default cursor.
"""
import pygame

from layout import node_at, vehicle_row_at
from layout.upgrade_layout import upgrade_row_at
from paging import upgrade_page
from ui.convoy_ui import vehicle_control_at, vehicle_label_at
from ui.vehicles_screen import vehicle_table_order

_shape = None   # the mouse cursor last set, so set_cursor is only called when it changes


def reset_cursor():
    """Forget the cursor shape last set, so the next update_mouse_cursor sets it again (after a window mode change)."""
    global _shape
    _shape = None


def update_mouse_cursor(buttons, over_clickable=False, dragging=False):
    """Hand cursor over everything clickable: an enabled button (Button.clicked is False for a disabled one), or something
    that is not a button (`over_clickable`: a map stop, a vehicle-table row). The cursor is only set when the shape
    changes, not on every frame."""
    global _shape
    mouse_pos = pygame.mouse.get_pos()
    hovering = over_clickable or any(button.clicked(mouse_pos) for button in buttons)

    wanted = pygame.SYSTEM_CURSOR_HAND if hovering else pygame.SYSTEM_CURSOR_ARROW
    if dragging:   # a vehicle label is being dragged along the convoy
        wanted = getattr(pygame, "SYSTEM_CURSOR_SIZEALL", pygame.SYSTEM_CURSOR_HAND)
    if wanted != _shape:
        try:
            pygame.mouse.set_cursor(wanted)
        except Exception:   # some platforms (the browser) cannot change the cursor
            pass
        _shape = wanted


def clickable_under_mouse(game, layout, popup_open):
    """True when the mouse is over a clickable thing that is not a Button: a stop on the map screen or a row of the
    vehicle table (none while a popup is open on top, and none once the run has ended)."""
    if popup_open or game.status != "playing":
        return False
    pos = pygame.mouse.get_pos()
    if game.screen == "map":
        return node_at(layout["width"], layout["height"], pos) is not None
    if game.screen == "convoy" and not game.on_road():
        # The minimap is one big TRAVEL button; a vehicle's name label selects it; the selected vehicle's arrows / info icon.
        return (pygame.Rect(layout["minimap"]).collidepoint(pos) or vehicle_label_at(pos) is not None
                or vehicle_control_at(pos) is not None)
    if game.screen == "vehicles":
        return vehicle_row_at(layout["width"], layout["height"], pos, len(vehicle_table_order(game)),
                              getattr(game, "vehicle_page", 0)) is not None
    if game.screen == "upgrade":
        return upgrade_row_at(layout["width"], layout["height"], pos, len(game.available_upgrades()),
                              upgrade_page(game, (layout["width"], layout["height"]))) is not None
    return False

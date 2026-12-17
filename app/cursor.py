"""The mouse cursor of THE LAST CONVOY: a hand over everything clickable, the arrow elsewhere.

update_mouse_cursor(buttons, over_clickable) sets the shape once per frame (only when it changes). clickable_under_mouse(...)
says whether the mouse is over a clickable thing that is not a Button; it asks clicks.hit_test, which the click handling uses
too, so a newly clickable thing only has to be added there.
reset_cursor() forgets the shape last set: main.py calls it after the window mode changes (fullscreen on / off), because
the new window starts with the default cursor.
"""
import pygame

from app.clicks import hit_test, site_under_pointer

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
    """True when the mouse is over a clickable thing that is not a Button: a stop on the map screen, a row of the vehicle table
    or the upgrade table, the minimap, a convoy name label or the selected vehicle's controls (none while a popup is open on
    top, and none once the run has ended). What counts is decided by clicks.hit_test, the same test a click uses. The one
    exception is the SCAVENGE popup: a site's block of its minimap is clickable (clicks.site_under_pointer, also what a click uses)."""
    if popup_open:
        if game.site_picker and game.status == "playing" and not game.popups_suspended():
            return site_under_pointer(game, (layout["width"], layout["height"]), pygame.mouse.get_pos()) is not None
        return False
    return hit_test(game, layout, pygame.mouse.get_pos()) is not None

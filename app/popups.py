"""Popup management: determines which popup is active, builds its buttons and
coordinates the drawing of popups, confirmations, events and ending screens."""

from .buttons import (
    make_abandon_buttons,
    make_confirm_buttons,
    make_end_buttons,
    make_site_buttons,
)

from widgets import draw_dim

from ui import (
    draw_abandon_popup,
    draw_confirm_popup,
    draw_end_overlay,
    draw_event_overlay,
    draw_event_result_overlay,
    draw_site_popup,
    make_event_buttons,
    make_result_buttons,
)


END_SIDE_SCREENS = ("history", "achievements")   # screens opened from the ending popup: no popup is drawn over them
MENU_OVER_KINDS = ("abandon", "confirm", "result", "event", "sites")   # popups the pause menu can be opened over


def popup_kind(game):
    """Which popup is open: "abandon" (which vehicle to give up), "confirm" (are you sure?), "result", "event", "end"
    (victory / game over), "sites" (SCAVENGE) or None. While the pause menu (or one of its pages) is showing, the popups of
    the run underneath are hidden (Game.popups_suspended) and come back when the menu is closed; a confirmation opened by
    the menu itself is still shown."""
    hidden = game.popups_suspended()
    if not hidden and game.abandon_pick_needed():
        return "abandon"
    if game.confirm_popup:
        return "confirm"
    if not hidden and game.event_result:
        return "result"
    if not hidden and game.event_manager.active:
        return "event"
    if game.status != "playing" and game.screen not in END_SIDE_SCREENS:   # the history / achievements screens (opened from the ending) have no popup over them
        return "end"
    return "sites" if game.site_picker and not hidden else None


def menu_over_popup(game):
    """True while a popup of a run in progress is open that the MENU button / O key can still open the pause menu over."""
    return (game.status == "playing" and not game.popups_suspended()
            and popup_kind(game) in MENU_OVER_KINDS)


def popup_buttons(game, size):
    """The buttons of the popup that is open (abandon, confirm, result, event, ending or SCAVENGE), or None when none is."""
    kind = popup_kind(game)
    if kind == "abandon":
        return make_abandon_buttons(game, size)
    if kind == "confirm":
        return make_confirm_buttons(game, size)
    if kind == "result":
        return make_result_buttons(game.event_result, size)
    if kind == "event":
        return make_event_buttons(game.event_manager.current_event, size, game)
    if kind == "end":
        return make_end_buttons(game, size)
    if kind == "sites":
        return make_site_buttons(game, size)
    return None


def draw_popups(surface, game, popup, menu_button=None):
    """Event, result and ending popups: dim the whole window, then draw the popup straight onto it.

    popup is the frame's popup button list (popup_buttons), reused for the ending popup's buttons. menu_button is the
    HUD's MENU button: while a popup of a run is open it is drawn again on top of the dimmed window, so it stays usable.
    """
    kind = popup_kind(game)
    hidden = game.popups_suspended()
    if kind == "abandon":
        draw_dim(surface)
        draw_abandon_popup(surface, game, popup)
    elif kind == "confirm":
        draw_dim(surface)
        draw_confirm_popup(surface, game, popup)
    elif kind == "sites":
        draw_dim(surface)
        draw_site_popup(surface, game, popup)
    else:
        event_result = game.event_result and not hidden
        event_active = game.event_manager.active and not hidden
        show_end = game.status != "playing" and not game.event_result and game.screen not in END_SIDE_SCREENS   # a win or loss caused by an event shows after its result screen
        if not (event_result or event_active or show_end):
            return
        draw_dim(surface)
        if event_result:
            draw_event_result_overlay(surface, game.event_result, popup)
        elif event_active:
            draw_event_overlay(surface, game.event_manager.current_event, popup)
        if show_end:
            # popup holds the ending's buttons unless an event popup is also open (then it holds that popup's).
            end_buttons = popup if not event_active else make_end_buttons(game, surface.get_size())
            draw_end_overlay(surface, game, end_buttons)
    if menu_button is not None and menu_over_popup(game):
        menu_button.enabled = True   # the frame's buttons are rebuilt every frame, so this lasts one frame
        menu_button.focused = False
        menu_button.draw(surface)    # undimmed, on top of the popup

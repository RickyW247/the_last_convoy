"""Keyboard play for THE LAST CONVOY: every screen can be used without a mouse.

How it works
  * Tab / Shift+Tab move a keyboard focus (a yellow outline) through the enabled buttons of the screen; the arrow
    keys do too wherever they have no other job; ENTER or SPACE presses the focused button.
  * Arrows with another job (on the settings screen Up / Down go to the button above / below): Up / Down turn the instructions pages, pick a vehicle on the vehicles screen (Left / Right move the button focus; PgUp / PgDn flip its table pages) or an upgrade on the upgrade screen; Left / Right
    cycle the map destination through every stop in left-to-right order (wrapping) or flip survivors / missions pages (on the instructions they move the focus).
    On the convoy screen Up / Down move through layers (HUD buttons MENU / BACKGROUND,
    the VEHICLE SELECT layer, the HISTORY bar, the action buttons; by position inside the actions, wrapping at the
    ends); Left / Right walk the
    actions in reading order, then HISTORY, then the HUD buttons in reading order (BACKGROUND then MENU when the icon is left of MENU,
    MENU then BACKGROUND when it is under MENU), and wrap back to the first action. The convoy scroll arrows "<" ">" are
    mouse-only: the keyboard focus (Tab, arrows) skips them.
  * PageUp / PageDown scroll the instructions (Home / End: top / bottom), turn the credits pages (Home / End: first /
    last page) and the vehicle table's pages (Home / End: first / last). The mouse wheel does the same.
  * History screen: Up / Down scroll, Left / Right move the focus over NEWER, OLDER, BACK and MENU (ENTER presses),
    PgUp / PgDn / Home / End scroll. After a run has ended the ending popup's HISTORY button (or H) opens it; BACK / H / ESC
    return to the popup.
  * Survivors / missions: Up / Down move the focus by screen position (Up from the top row reaches MENU), Left / Right turn pages.
  * Convoy order (convoy screen, stopped): the VEHICLE SELECT layer sits between the HUD buttons (MENU / BACKGROUND) and the
    HISTORY bar: Down from MENU / BACKGROUND (or Up from HISTORY) enters it. In it Left / Right move a highlight along the
    vehicles; ENTER / SPACE select the highlighted vehicle (its arrows and info icon appear; again: deselect); while it is
    selected Left / Right move that vehicle one place left / right instead; I opens its entry in the vehicles screen, U its upgrade screen. Up / Down
    leave the layer (de-selecting the vehicle) and put the button focus on the layer above / below. ESC steps back (selected,
    highlighted, nothing, then the pause menu); Tab clears the highlight and moves the button focus as usual.
  * Letter keys on the convoy screen: S scavenge (opens the site popup), R repair, M map, V vehicles, P survivors,
    J missions. B opens / closes your background (the icon button in the HUD, beside MENU; read only; BACK / B / ESC return). H opens / closes the full event history (the RECENT EVENTS bar is its button) on every screen of a run;
    there PgUp / PgDn / Home / End and Up / Down scroll, Left / Right = NEWER / OLDER, ESC goes back.
    O opens / closes the pause menu anywhere; ESC goes back one level (the convoy screen opens the pause menu,
    the title screen quits).
  * The SCAVENGE popup: the focus starts on its SCAVENGE button; Up / Down pick a site, ENTER searches it, 1-9 pick a
    site, Tab / Left / Right switch between SCAVENGE and CANCEL, ESC cancels. S opens it at a single-site stop too. A search ends in the
    result popup (ENTER / SPACE / ESC dismiss it), like an event.
  * The "which vehicles to abandon?" popup (more vehicles than adult drivers; every vehicle to go is chosen in this one
    popup): 1-9 tick / untick a vehicle (it starts with the suggested ones ticked), Tab / arrows move the focus over the
    vehicles and ABANDON, ENTER / SPACE on a vehicle tick it, on ABANDON (the focus starts there) give up all the ticked
    ones. ABANDON works only when exactly as many are ticked as must go. It cannot be cancelled: ESC does nothing.
  * The ending popup: Tab / arrows and ENTER / SPACE pick PLAY AGAIN / HISTORY / ACHIEVEMENTS / TITLE SCREEN (no number keys); H opens the history, A the achievements (COMPLETED tab); ESC goes to the title screen.
  * Event popup: 1-4 pick that choice; Tab / arrows move the focus outline (it starts on no choice, so a stray ENTER
    does nothing) and ENTER / SPACE select. The result popup's OK button is focused: ENTER / SPACE / ESC dismiss it.
  * ESC on the title screen asks "press ESC again to quit" (game.quit_armed); any other key cancels it.
  * The "are you sure?" popup (RESTART GAME / TITLE SCREEN / QUIT GAME): Y does it, N or ESC cancels, Tab / arrows and
    ENTER / SPACE work too; the focus starts on NO so a stray ENTER changes nothing.
  * Credits: Tab / arrows move through the links of the open page and BACK (it starts on BACK), ENTER opens the focused
    link; PageUp / PageDown turn the pages (the focus goes back to BACK, so a stray ENTER opens nothing), or press the
    PREVIOUS / NEXT buttons (Tab / arrows reach them). Left / Right on PREVIOUS, NEXT or BACK walk that row.

Shortcut keys (S, R, M, V, P, J, O, ESC, the popup's ESC and Up / Down, Left / Right on the map, Up / Down on the vehicles
screen, the credits page keys)
play the click of the button they stand for, like a mouse click does; moving the focus is silent.

This module owns no game rules: it only turns keys into the same calls the buttons make.
"""
import pygame

import settings_store
from .buttons import request_scavenge
from paging import turn_upgrade_page, upgrade_page
from config import DIFFICULTY_ORDER, difficulty_names
from credits_items import turn_credits_page
from layout import LINE_H, instructions_layout, vehicles_layout
from layout.upgrade_layout import upgrade_layout
from data.map_data import NODES
from ui import SCROLL_STEP, history_page_rows, scroll_instructions
from ui.background_screen import scroll_details
from ui.screens import scroll_lore
from ui.vehicles_screen import vehicle_table_order

ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
ARROW_KEYS = (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT)
PAGE_KEYS = (pygame.K_PAGEUP, pygame.K_PAGEDOWN, pygame.K_HOME, pygame.K_END)   # scroll the instructions / page the credits
ROW_CLICK_LABEL = "MAP STOP"   # the click of a vehicle-table row: for now the same as a map stop's; give it its own entry in
                               # sound_manager.BUTTON_CLICK_SOUNDS (e.g. "VEHICLE ROW") and change the name here
PAUSE_MENU_SCREENS = ("menu", "difficulty", "settings", "credits", "instructions")   # the pause menu and its pages


def play_click(game, label=None):
    """The button click sound effect (nothing when the sound manager is missing or has no sounds loaded). `label` names
    the button for clicks that do not come from a Button; for buttons the sound manager already knows which one was
    pressed (buttons.py). Which sound belongs to which label: sound_manager.BUTTON_CLICK_SOUNDS."""
    sounds = getattr(game, "sound_manager", None)
    if sounds is not None:
        sounds.play_button_click(label)


def press_button(game, button):
    """Do what a click on `button` does, then play the click sound (after the action, so a volume button is heard
    at its new volume). TRAVEL on the map screen drives and returns to the convoy screen. (The convoy screen's own
    TRAVEL button must stay on the map it just opened.)"""
    if not button.enabled:
        return   # a disabled button does nothing, whoever calls this (keys, clicks, number shortcuts)
    on_map = game.screen == "map"
    button.action()
    if on_map and game.screen == "map" and button.label == "TRAVEL":
        game.screen = "convoy"
    play_click(game)


def open_vehicle_info(game, vehicle_type):
    """The info icon / I key: the vehicles screen with this vehicle selected (the convoy screen's selection ends with the screen)."""
    game.selected_vehicle_type = vehicle_type
    game.abandon_confirm = None
    game.screen = "vehicles"
    play_click(game, "VEHICLES")


def open_vehicle_upgrade(game, vehicle_type):
    """The + button: the upgrade screen for this vehicle. BACK / ESC return to the convoy screen."""
    game.abandon_confirm = None
    game.open_upgrade_screen(vehicle_type, return_to="convoy")
    if game.screen == "upgrade":
        play_click(game, "UPGRADE VEHICLE")


def press_convoy_control(game, kind, vehicle_type):
    """A click on the selected vehicle's control on the convoy scene: "left" / "right" move it one place in the line (free, not on
    the road), "info" opens its entry in the vehicles screen, "upgrade" (the + button) opens its upgrade screen."""
    if kind == "info":
        open_vehicle_info(game, vehicle_type)
    elif kind == "upgrade":
        open_vehicle_upgrade(game, vehicle_type)
    elif game.move_vehicle(vehicle_type, -1 if kind == "left" else 1):
        play_click(game, ROW_CLICK_LABEL)


def _shortcut_click(game, buttons, label):
    """The click of a shortcut key (S, R): the sound of the button it stands for, and only when that button is there and
    enabled, as with the mouse (a disabled button is silent)."""
    for button in buttons:
        if button.label == label:
            if button.enabled:
                play_click(game, label)
            return


def _is_disabled(buttons, label):
    """True when the screen has a button with this label and it is disabled (a shortcut key must not do what a greyed-out
    button cannot). A label with no button (a very short sidebar can hide one) is not disabled."""
    return any(b.label == label and not b.enabled for b in buttons)


def _preferred_label(game, kind):
    """The button the focus starts on when a screen opens (None: the first enabled one)."""
    if kind is not None:
        return None
    if game.screen == "lore":
        return "CONTINUE"
    if game.screen == "background":
        return "CONTINUE"
    if game.screen == "map":
        return "TRAVEL"
    if game.screen == "difficulty":
        return "START GAME" if game.setup_difficulty else game.difficulty
    if game.screen == "vehicles":
        return "BACK"   # ABANDON / RECOVER are one stray ENTER away from a lost vehicle or spent scrap
    if game.screen == "upgrade":
        return "BACK"   # INSTALL UPGRADE spends scrap: never by a stray ENTER
    if game.screen == "missions":
        return "BACK"   # not the other filter tab (it looked like the page we were on), nor ACCEPT / ABANDON
    if game.screen == "history":
        return "BACK"
    if game.screen == "background_info":
        return "BACK"
    if game.screen == "achievements":
        return "BACK"
    if game.screen == "credits":
        return "BACK"   # the links come first; ENTER must not open a web page by accident
    if game.screen == "menu" and game.menu_page == "saves":
        return "BACK"   # SAVE / LOAD / DELETE change or replace things: never by a stray ENTER


UNFOCUSABLE_LABELS = ("<", ">")   # the convoy scroll arrows: Left / Right already walk the vehicles, so the keyboard focus skips them
PAGED_SCREENS = ("missions", "survivors", "vehicles", "achievements")   # the button list changes length from page to page
PAGE_PARTNER = {"NEXT": "PREVIOUS", "PREVIOUS": "NEXT"}   # where the focus goes when the page turn it was on runs out


class KeyNav:
    """The keyboard focus: an index into the frame's button list, reset to a sensible button whenever the screen
    (or the popup on top of it) changes or the focused button is no longer enabled."""

    def __init__(self):
        self.context = None
        self.index = 0
        self.label = None   # label of the focused button: on the paged screens the focus follows it, not the index
        self.memory = {}   # context -> label of the button last focused there, so coming back finds it again
        self.resume = None   # label of the button the focus was on when a journey greyed it out: focus returns there on arrival
        self.vehicle_focus = False   # True while the convoy screen's VEHICLE SELECT layer has the focus (no button outline then)
        self.last_vehicle = None     # vehicle type the highlight was on when the layer was left: Up / Down back in return to it

    def _default(self, game, buttons, kind):
        if kind == "event":
            return -1   # no choice is focused until Tab / an arrow key: ENTER must not pick one by accident
        if kind == "confirm":
            return min(1, len(buttons) - 1)   # NO (the buttons are YES, NO): ENTER must not throw a run away
        if kind == "sites":
            return max(0, len(buttons) - 2)   # the SCAVENGE button (the buttons end SCAVENGE, CANCEL): ENTER searches the selected site
        if kind == "abandon":
            return max(0, len(buttons) - 1)   # the ABANDON button (the buttons end with it): ENTER gives up the highlighted vehicle
        wanted = _preferred_label(game, kind)
        if wanted is None and kind is None and game.screen in ("convoy", "menu"):
            wanted = self.memory.get((game.screen, kind))   # the convoy screen and the pause menu remember
        enabled = [i for i, b in enumerate(buttons) if b.enabled and b.label not in UNFOCUSABLE_LABELS]
        for i in enabled:
            if buttons[i].label == wanted:
                return i
        return enabled[0] if enabled else 0

    def _follow_label(self, buttons, context):
        """On the missions / survivors pages the number of buttons changes with the page (a card has an ACCEPT or
        ABANDON button only in some states), so the focus index would land on a different button after a page
        turn. Keep the focus on the button it was on, found again by its label (only when that label is unique, so a
        row of ACCEPT buttons is never guessed at). When that button is disabled (NEXT on the last page) the focus
        moves to its partner (PREVIOUS) instead of jumping to the screen's default button."""
        if context != self.context or context[1] is not None or context[0] not in PAGED_SCREENS or not self.label:
            return
        for wanted in (self.label, PAGE_PARTNER.get(self.label)):
            matches = [i for i, b in enumerate(buttons) if b.label == wanted]
            if len(matches) == 1 and buttons[matches[0]].enabled:
                self.index = matches[0]
                return
            if wanted == self.label and 0 <= self.index < len(buttons) and buttons[self.index].label == wanted \
                    and buttons[self.index].enabled:
                return   # a repeated label (ACCEPT / ABANDON) still where it was: leave it

    def sync(self, game, buttons, kind):
        """Keep the focus valid for this frame's `buttons`. `kind` is the popup on top: None, "end", "event"..."""
        context = (game.screen, kind)
        # The vehicle-select layer has the focus while a vehicle is highlighted on the convoy screen (Game.sync_convoy_focus drops
        # the highlight when the screen changes or the convoy sets off).
        self.vehicle_focus = game.screen == "convoy" and kind is None and game.convoy_cursor is not None
        if self.resume is not None and kind is None and not game.on_road():
            # The journey is over and the buttons are enabled again: put the focus back where it was before it was
            # pushed onto MENU (only on the convoy screen, whose buttons the label belongs to).
            if game.screen == "convoy":
                for i, b in enumerate(buttons):
                    if b.label == self.resume and b.enabled:
                        self.index = i
                        self.label = b.label
                        self.context = context   # the focus is set: no default pick this frame
                        break
            self.resume = None
        self._follow_label(buttons, context)
        valid = 0 <= self.index < len(buttons) and buttons[self.index].enabled
        if (not valid and context == self.context and self.resume is None and self.label
                and self.label != "MENU" and game.on_road()):
            self.resume = self.label   # a journey greyed the focused button out: remember it for the arrival
        if kind == "event" and context == self.context and self.index == -1:
            valid = True   # "nothing focused yet" is a legal state on the event popup
        if context != self.context or not valid:
            if context != self.context and game.on_road() and kind is None:
                # Arriving on a screen while the convoy is on the road (TRAVEL from the map): everything but MENU is
                # greyed out, so the focus lands on MENU; remember the button it would have had for the arrival.
                remembered = self.memory.get(context)
                self.resume = remembered if remembered != "MENU" else None
            self.context = context
            self.index = self._default(game, buttons, kind)

    def apply(self, buttons):
        """Mark the focused button so that it draws its outline, and remember it for when the screen is left."""
        for i, button in enumerate(buttons):
            button.focused = (
                i == self.index
                and not self._focus_locked()   # keyboard focus off: no outline
                and not self.vehicle_focus     # the vehicle-select layer has the focus: the highlighted vehicle shows it instead
                and not (self.context and self.context[1] == "sites" and i < len(buttons) - 2)
                and not (self.context and self.context[1] in ("abandon", "sites") and not button.enabled)   # no outline on a greyed ABANDON / SCAVENGE
            )

        if self.context and 0 <= self.index < len(buttons):
            self.memory[self.context] = buttons[self.index].label
            self.label = buttons[self.index].label
        else:
            self.label = None

    def move(self, buttons, step):
        """Focus the next (+1) or previous (-1) enabled button, wrapping round (not when the setting is off)."""
        if self._focus_locked():
            return
        enabled = [i for i, b in enumerate(buttons) if b.enabled and b.label not in UNFOCUSABLE_LABELS]
        if not enabled:
            return
        beside = self._history_beside(buttons)
        if beside in enabled:   # the ultrawide convoy screen: the events box is the LEFT end of the lower row, so Tab starts there
            enabled.remove(beside)
            enabled.insert(0, beside)
        if self.index in enabled:
            position = (enabled.index(self.index) + step) % len(enabled)
        else:
            position = 0 if step > 0 else len(enabled) - 1
        self.index = enabled[position]

    def press(self, game, buttons):
        if self._focus_locked():
            return   # keyboard focus is off: ENTER / SPACE press nothing
        if 0 <= self.index < len(buttons) and buttons[self.index].enabled:
            press_button(game, buttons[self.index])

    # ---- keys ----
    def _focus_locked(self):
        """True when the "keyboard moves button focus" setting is off: Tab / arrows do not move the focus, no outline is
        drawn and ENTER / SPACE press nothing (except YES on the "are you sure?" popup). Applies on every screen, the
        settings screen included (the option can then only be switched back on with the mouse)."""
        return not settings_store.keyboard_focus_enabled()

    def handle_key(self, game, event, buttons, kind, size):
        """Handle one KEYDOWN (no event or result popup is open); see _handle_key. With the "keyboard moves button
        focus" setting off, whatever the key did to the focus (Tab, arrows) is undone and ENTER presses nothing; its
        other jobs (turning pages, picking a map stop or vehicle, shortcut letters) still work."""
        self.sync(game, buttons, kind)
        context, index = self.context, self.index
        result = self._handle_key(game, event, buttons, kind, size)
        if self._focus_locked() and self.context == context:
            self.index = index
        if self.context == context and 0 <= self.index < len(buttons):
            # Keep the remembered label in step with the focus the key just set. On the paged screens (vehicles,
            # missions, survivors, achievements) sync() -> _follow_label() puts the focus back on the button with
            # self.label; with a stale label (only refreshed by apply() at the end of the frame) it undid every
            # Tab / Left / Right move to a button with a unique label, so MENU could never be reached.
            self.label = buttons[self.index].label
        return result

    def _handle_key(self, game, event, buttons, kind, size):
        """Handle one KEYDOWN (no event or result popup is open). `buttons` is what the keys act on: the screen's
        buttons, or the ending popup's. Returns False when the game should quit."""
        self.sync(game, buttons, kind)
        key = event.key
        if kind == "sites":
            return self._site_popup_key(game, event, buttons)
        if key in ENTER_KEYS and game.screen == "lore" and kind is None and not game.lore_typing_done():
            game.skip_lore_typing()   # SPACE / ENTER while the story is typing: show all of it (CONTINUE needs a second press)
            return True
        if key == pygame.K_ESCAPE:
            return self._escape(game)
        game.quit_armed = False   # any other key cancels the title screen's "press ESC again to quit"
        if self._convoy_key(game, event, kind, buttons):
            return True
        if key == pygame.K_TAB:
            self.move(buttons, -1 if event.mod & pygame.KMOD_SHIFT else 1)
        elif key in ENTER_KEYS:
            self.press(game, buttons)
        elif game.screen == "lore" and kind is None and self._lore_scroll_key(game, key):
            pass   # a long story scrolled; when it fits (or for the other keys) the chain goes on and the keys do their usual job
        elif game.screen in ("background", "background_info") and kind is None and self._details_scroll_key(game, key):
            pass   # the details text scrolled; when it fits (or for the other keys) the chain goes on and the keys do their usual job
        elif key in ARROW_KEYS:
            self._arrow(game, key, buttons, size)
        elif key in PAGE_KEYS and kind is None and (game.status == "playing" or game.screen == "history"):
            self._page_key(game, key, size)
        elif key == pygame.K_o and game.status == "playing":
            before = game.screen
            game.toggle_menu()   # on every screen, including the title, lore and pause-menu screens
            if game.screen != before:
                play_click(game, "MENU")
        elif key == pygame.K_a and game.status != "playing" and (kind == "end" or game.screen == "achievements"):
            if game.screen == "achievements":
                game.close_achievements()   # back to the ending popup
                play_click(game, "BACK")
            else:
                game.open_end_achievements()   # the ending popup's ACHIEVEMENTS button
                if game.screen == "achievements":
                    play_click(game, "ACHIEVEMENTS")
        elif key == pygame.K_h and game.status != "playing":
            if game.screen == "history":
                game.close_history()
                play_click(game, "BACK")
            elif kind == "end":
                game.open_end_history()   # the ending popup's HISTORY button
                if game.screen == "history":
                    play_click(game, "HISTORY")
        elif game.started and game.status == "playing":
            self._letter(game, key, buttons)
        return True

    def _convoy_key(self, game, event, kind, buttons):
        """The convoy scene's vehicle keys (convoy screen, stopped, no popup). While the VEHICLE SELECT layer has the focus (a
        vehicle is highlighted): Left / Right move the highlight along the convoy (or, with a vehicle selected, move that vehicle
        one place); Up / Down leave the layer for the one above / below (_leave_vehicle_layer). ENTER / SPACE on the highlighted
        vehicle select it (again: deselect); I opens the vehicle's info, U its upgrade screen. Tab clears the highlight (and the selection) and then
        works as usual. Outside the layer the arrows are the normal button focus keys (_convoy_vertical enters the layer).
        Returns True when the key was used."""
        if kind is not None or game.screen != "convoy" or not game.started or game.status != "playing" or game.journey:
            return False
        key = event.key
        if key == pygame.K_TAB:
            if game.convoy_cursor is not None or game.convoy_selected is not None:
                game.clear_convoy_focus()
            return False
        if key in ARROW_KEYS:
            if game.convoy_cursor is None:
                return False
            if key in (pygame.K_UP, pygame.K_DOWN):
                self._leave_vehicle_layer(game, buttons, key)
                return True
            step = -1 if key == pygame.K_LEFT else 1
            if game.convoy_selected is not None:
                if game.move_vehicle(game.convoy_selected, step):
                    play_click(game, ROW_CLICK_LABEL)
            else:
                game.move_convoy_cursor(step)   # moving the highlight is silent, like moving the focus
            return True
        if key in ENTER_KEYS and game.convoy_cursor is not None:
            game.select_convoy_vehicle(game.convoy_cursor, keyboard=True)
            play_click(game, ROW_CLICK_LABEL)
            return True
        if key == pygame.K_i:
            target = game.convoy_selected or game.convoy_cursor
            if target is not None:
                open_vehicle_info(game, target)
                return True
        if key == pygame.K_u:   # the + button's key: the upgrade screen (only when an upgrade fits, like the greyed-out + button)
            target = game.convoy_selected or game.convoy_cursor
            if target is not None:
                if game.available_upgrades(target):
                    open_vehicle_upgrade(game, target)
                return True
        return False

    def _enter_vehicle_layer(self, game):
        """Put the focus on the VEHICLE SELECT layer: highlight the vehicle it was last on (else the first one)."""
        types = [vehicle.vehicle_type for vehicle in game.vehicles]
        if not types or self._focus_locked():
            return   # with "keyboard moves button focus" off the keyboard must not highlight / select vehicles either
        game.convoy_cursor = self.last_vehicle if self.last_vehicle in types else types[0]
        game.convoy_reveal = game.convoy_cursor
        self.vehicle_focus = True

    def _leave_vehicle_layer(self, game, buttons, key):
        """Up / Down in the VEHICLE SELECT layer: the vehicle is de-selected and de-highlighted and the button focus goes to the
        layer above (Up: MENU / BACKGROUND) or below (Down: HISTORY, else the actions), wrapping at the ends."""
        self.last_vehicle = game.convoy_cursor
        game.clear_convoy_focus()
        self.vehicle_focus = False
        layers, actions = self._convoy_layers(game, buttons)
        here = next((n for n, layer in enumerate(layers) if layer is self.VEHICLE_LAYER), None)
        if here is None or len(layers) == 1:
            return
        step = -1 if key == pygame.K_UP else 1
        cx = buttons[self.index].rect.centerx if 0 <= self.index < len(buttons) else 0
        self._land_on_layer(buttons, layers[(here + step) % len(layers)], actions, step, cx)

    @staticmethod
    def _lore_scroll_key(game, key):
        """Up / Down / PgUp / PgDn / Home / End scroll the lore text. False when the key is not one of them or the whole
        story fits its box (nothing to scroll), so Up / Down keep moving the focus then."""
        if key == pygame.K_UP:
            return scroll_lore(game, lines=-1)
        if key == pygame.K_DOWN:
            return scroll_lore(game, lines=1)
        if key == pygame.K_PAGEUP:
            return scroll_lore(game, pages=-1)
        if key == pygame.K_PAGEDOWN:
            return scroll_lore(game, pages=1)
        if key == pygame.K_HOME:
            return scroll_lore(game, home=True)
        if key == pygame.K_END:
            return scroll_lore(game, end=True)
        return False

    @staticmethod
    def _details_scroll_key(game, key):
        """PgUp / PgDn / Home / End scroll the background details text; on the read-only YOUR BACKGROUND screen Up / Down do too.
        (On the choosing screen the arrows pick a card, so they are not used there.) False when the key is not one of them or
        the text fits its box, so the key then does its usual job."""
        if key == pygame.K_PAGEUP:
            return scroll_details(pages=-1)
        if key == pygame.K_PAGEDOWN:
            return scroll_details(pages=1)
        if key == pygame.K_HOME:
            return scroll_details(to="top")
        if key == pygame.K_END:
            return scroll_details(to="bottom")
        if game.screen == "background_info":
            if key == pygame.K_UP:
                return scroll_details(lines=-1)
            if key == pygame.K_DOWN:
                return scroll_details(lines=1)
        return False

    def _page_key(self, game, key, size):
        """PageUp / PageDown / Home / End: scroll the instructions, or turn the credits pages (other screens ignore them)."""
        if game.screen == "instructions":
            body_h = instructions_layout(*size)["body"][3]
            screenful = max(SCROLL_STEP, body_h - 2 * LINE_H)   # keeps two lines of the old view on screen
            if key == pygame.K_PAGEUP:
                scroll_instructions(game, size, -screenful)
            elif key == pygame.K_PAGEDOWN:
                scroll_instructions(game, size, screenful)
            else:   # the scroll is clamped to what overflows, so a huge step reaches the top / bottom
                scroll_instructions(game, size, -10 ** 9 if key == pygame.K_HOME else 10 ** 9)
        elif game.screen == "history":
            page = history_page_rows(game, size)
            if key == pygame.K_PAGEUP:
                game.scroll_history(-page)
            elif key == pygame.K_PAGEDOWN:
                game.scroll_history(page)
            else:   # main.py clamps the scroll to the rows, so a huge step reaches the newest / oldest
                game.scroll_history(-10 ** 6 if key == pygame.K_HOME else 10 ** 6)
        elif game.screen == "vehicles":   # a paged vehicle table: PgUp / PgDn turn the page, Home / End go to the first / last
            pages = vehicles_layout(int(size[0]), int(size[1]), len(vehicle_table_order(game)))["pages"]
            before = max(0, min(getattr(game, "vehicle_page", 0), pages - 1))
            target = {pygame.K_PAGEUP: before - 1, pygame.K_PAGEDOWN: before + 1, pygame.K_HOME: 0, pygame.K_END: pages - 1}[key]
            game.vehicle_page = max(0, min(target, pages - 1))
            if game.vehicle_page != before:
                play_click(game, "NEXT" if game.vehicle_page > before else "PREVIOUS")
        elif game.screen == "upgrade":   # a paged upgrade table: PgUp / PgDn turn the page, Home / End go to the first / last
            pages = upgrade_layout(int(size[0]), int(size[1]), len(game.available_upgrades()))["pages"]
            before = upgrade_page(game, size)
            target = {pygame.K_PAGEUP: before - 1, pygame.K_PAGEDOWN: before + 1, pygame.K_HOME: 0, pygame.K_END: pages - 1}[key]
            turn_upgrade_page(game, size, target)
            if upgrade_page(game, size) != before:
                play_click(game, "NEXT" if upgrade_page(game, size) > before else "PREVIOUS")
        elif game.screen == "credits":
            step = {pygame.K_PAGEUP: -1, pygame.K_PAGEDOWN: 1, pygame.K_HOME: -10 ** 6, pygame.K_END: 10 ** 6}[key]
            if turn_credits_page(size, step):
                self.context = None   # the page's links are different buttons: focus starts again on BACK
                play_click(game, "NEXT" if step > 0 else "PREVIOUS")

    def after_site_pick(self, buttons, index):
        """A site button (index) of the SCAVENGE popup was pressed (key or click): it is selected now, so the focus
        moves to the SCAVENGE button that confirms it. (The popup's buttons end with SCAVENGE, CANCEL.)"""
        if 0 <= index < len(buttons) - 2:
            self.index = len(buttons) - 2

    def _site_popup_key(self, game, event, buttons):
        """Keyboard navigation for the SCAVENGE popup."""
        key = event.key
        site_count = len(buttons) - 2
        scavenge = site_count
        cancel = site_count + 1

        if key == pygame.K_ESCAPE:
            game.close_site_picker()
            play_click(game, "CANCEL")

        elif key == pygame.K_TAB:
            # Focus only SCAVENGE and CANCEL
            if self.index not in (scavenge, cancel):
                self.index = scavenge
            else:
                self.index = cancel if self.index == scavenge else scavenge

        elif key in ENTER_KEYS:
            self.press(game, buttons)

        elif key == pygame.K_UP and site_count:
            game.selected_site = (game.selected_site - 1) % site_count if game.selected_site >= 0 else site_count - 1   # none yet: the last
            play_click(game)   # picking a site, like clicking its button

        elif key == pygame.K_DOWN and site_count:
            game.selected_site = (game.selected_site + 1) % site_count   # none yet (-1): the first
            play_click(game)

        elif key in (pygame.K_LEFT, pygame.K_RIGHT):
            if self.index == scavenge:
                self.index = cancel
            else:
                self.index = scavenge

        elif pygame.K_1 <= key <= pygame.K_9:
            number = key - pygame.K_1
            if number < site_count:
                press_button(game, buttons[number])
                self.index = scavenge

        return True

    def abandon_key(self, game, event, buttons):
        """Keys on the "which vehicles to abandon?" popup (the buttons are one per vehicle, then ABANDON): Tab / arrows move
        the focus over the vehicles and ABANDON (it starts on ABANDON), 1-9 tick / untick a vehicle, ENTER / SPACE press
        the focused button (a vehicle: tick it; ABANDON: give up every ticked vehicle, only when exactly enough are
        ticked). The choice is forced, so ESC does nothing."""
        self.sync(game, buttons, "abandon")
        count = len(buttons) - 1
        if count < 1:
            return
        key = event.key
        if key in ENTER_KEYS:
            self.press(game, buttons)
        elif key == pygame.K_TAB:
            self.move(buttons, -1 if event.mod & pygame.KMOD_SHIFT else 1)
        elif key in ARROW_KEYS:
            self.move(buttons, -1 if key in (pygame.K_UP, pygame.K_LEFT) else 1)
        elif pygame.K_1 <= key <= pygame.K_9 and key - pygame.K_1 < count:
            number = key - pygame.K_1
            game.select_abandon(number)
            play_click(game)   # ticking a vehicle, like clicking its button
            self.index = count if game.abandon_ready() else number   # all chosen: the focus goes on to ABANDON

    def confirm_key(self, game, event, buttons):
        """Keys on the "are you sure?" popup: Y = YES, N or ESC = NO, Tab / arrows move the focus, ENTER / SPACE press
        the focused button (it starts on NO)."""
        self.sync(game, buttons, "confirm")
        key = event.key
        if key in (pygame.K_ESCAPE, pygame.K_n):
            game.confirm_no()
            play_click(game, "NO")
        elif key == pygame.K_y:
            game.confirm_yes()
            play_click(game, "YES")
        elif key == pygame.K_TAB:
            self.move(buttons, -1 if event.mod & pygame.KMOD_SHIFT else 1)
        elif key in ARROW_KEYS:
            self.move(buttons, -1 if key in (pygame.K_UP, pygame.K_LEFT) else 1)
        elif key in ENTER_KEYS:
            if self._focus_locked():
                game.confirm_yes()   # keyboard focus is off, so there is no focused button: ENTER / SPACE confirm
                play_click(game, "YES")
            else:
                self.press(game, buttons)

    def event_key(self, game, event, buttons):
        """Navigation keys on the event popup (its 1-4 keys are handled by main.py). Returns the index of the
        choice that ENTER / SPACE selected, or None."""
        self.sync(game, buttons, "event")
        key = event.key
        if key == pygame.K_TAB:
            self.move(buttons, -1 if event.mod & pygame.KMOD_SHIFT else 1)
        elif key in ARROW_KEYS:
            self.move(buttons, -1 if key in (pygame.K_UP, pygame.K_LEFT) else 1)
        elif key in ENTER_KEYS and not self._focus_locked() and 0 <= self.index < len(buttons) \
                and buttons[self.index].enabled:
            play_click(game, "EVENT CHOICE")
            return buttons[self.index].action()
        return None

    @staticmethod
    def _escape(game):
        if game.screen == "history":
            game.close_history()            # history: BACK to where it was opened (the ending popup after a finished run)
            play_click(game, "BACK")
            return True
        if game.screen == "achievements" and game.status != "playing":
            game.close_achievements()       # achievements opened from the ending popup: BACK to the popup
            play_click(game, "BACK")
            return True
        if game.status != "playing":
            game.return_to_title()          # from the ending popup
            play_click(game, "TITLE SCREEN")
            return True
        screen = game.screen
        if screen == "difficulty":
            if game.setup_difficulty:
                game.show_background()          # the new-game step: one level back to the background screen
            else:
                game.show_menu_screen("settings")   # one level back: to the settings
        elif screen in ("instructions", "settings", "achievements"):
            game.show_menu_screen("menu")   # one level back: to the pause menu
        elif screen == "credits":
            game.close_credits()
        elif screen == "menu":
            if game.menu_page == "saves":
                game.close_saves()   # one level back: the menu's buttons (the title screen after LOAD GAME)
            else:
                game.close_menu()
        elif screen == "lore":
            game.screen = "title"
        elif screen == "background":
            game.show_lore()                # one level back: to the lore screen
        elif screen == "background_info":
            game.close_background_info()    # back to the screen it was opened from
        elif screen == "upgrade":
            game.close_upgrade_screen()     # one level back: to the vehicles screen
        elif screen in ("map", "vehicles", "missions", "survivors"):
            game.screen = "convoy"
        elif screen == "convoy":
            if game.step_back_convoy_focus():   # a selected vehicle is deselected, then the highlight goes, before the menu opens
                play_click(game, "BACK")
                return True
            game.open_menu()
            play_click(game, "MENU")
            return True
        else:
            if getattr(game, "quit_armed", False):
                return False                # the title screen, second ESC: quit
            game.quit_armed = True          # the title screen, first ESC: ask (the hint line says so)
            return True
        play_click(game, "BACK")            # every other level back is the BACK button's job
        return True

    def _arrow(self, game, key, buttons, size):
        step = -1 if key in (pygame.K_UP, pygame.K_LEFT) else 1
        vertical = key in (pygame.K_UP, pygame.K_DOWN)
        screen = game.screen

        if game.status != "playing" and screen not in ("history", "achievements", "credits"):
            self.move(buttons, step)

        elif screen == "map":
            if vertical:
                # UP / DOWN select MENU, TRAVEL and BACK
                self.move(buttons, step)
            else:
                # LEFT / RIGHT cycle through every stop in the order they sit on the map, left to right (wrapping)
                game.select_destination(self._next_stop(game, step))
                play_click(game, "MAP STOP")   # the same click as clicking a stop on the map

        elif screen == "instructions":
            if vertical:
                game.turn_instructions_page(step)
            else:
                self.move(buttons, step)

        elif screen == "vehicles" and vertical:
            self._select_vehicle(game, step, size)   # Up / Down pick the table row (and turn to its page)

        elif screen == "vehicles":
            self.move(buttons, step)   # Left / Right move the button focus (PREVIOUS / NEXT are buttons too; PgUp / PgDn turn pages)

        elif screen == "upgrade" and vertical:
            self._select_upgrade(game, step)

        elif screen == "upgrade":
            self.move(buttons, step)   # Left / Right move the button focus (PREVIOUS / NEXT are buttons too; PgUp / PgDn turn pages)

        elif screen == "convoy":
            if vertical:
                self._convoy_vertical(game, buttons, key)
            else:
                self._convoy_horizontal(buttons, step)

        elif screen == "history":
            if vertical:
                game.scroll_history(step)    # one row; main.py clamps
            else:
                self.move(buttons, step)     # Left / Right walk NEWER, OLDER, BACK, MENU (ENTER pages)

        elif screen in ("survivors", "missions", "achievements"):
            if vertical:
                self._move_spatial(buttons, key)   # Up from the top row reaches MENU (it sits in the HUD above)
            else:
                wanted = "PREVIOUS" if step < 0 else "NEXT"
                for button in buttons:
                    if button.label == wanted and button.enabled:
                        press_button(game, button)

        elif screen == "difficulty" and game.setup_difficulty and vertical:
            self._setup_difficulty_vertical(game, key, buttons)

        elif screen == "difficulty" and game.setup_difficulty:
            # Left / Right walk one ring: SANDBOX, BACK, START GAME, Easy, Normal, Hard, and back to SANDBOX.
            ring = [i for i in (self._find(buttons, label) for label in self._setup_ring(game, buttons))
                    if i is not None and buttons[i].enabled]
            if self.index in ring:
                self.index = ring[(ring.index(self.index) + step) % len(ring)]
            elif ring:
                self.index = ring[0 if step > 0 else -1]

        elif screen == "difficulty" and key == pygame.K_UP and self._focus_on_level(buttons) \
                and self._focus_first(buttons, ("MENU",)):
            pass   # the settings' difficulty page: Up from a difficulty card reaches MENU (when the HUD has one)

        elif screen == "settings" and vertical:
            self._move_spatial(buttons, key)   # the button above / below (a row of - / + buttons is not a list)

        elif screen == "menu" and game.menu_page == "saves":
            if vertical:
                self._move_spatial(buttons, key)   # the same button in the slot above / below
            else:
                self.move(buttons, step)

        elif screen == "credits" and not vertical:
            self._credits_horizontal(buttons, step)

        else:
            self.move(buttons, step)

    @staticmethod
    def _find(buttons, label):
        """The index of the button with this label, or None."""
        for i, button in enumerate(buttons):
            if button.label == label:
                return i
        return None

    def _focus_first(self, buttons, labels):
        """Focus the first enabled button among `labels` (in that order). Returns False when none is enabled."""
        for label in labels:
            i = self._find(buttons, label)
            if i is not None and buttons[i].enabled:
                self.index = i
                return True
        return False

    def _credits_horizontal(self, buttons, step):
        """Left / Right on the credits screen. PREVIOUS, NEXT and BACK sit side by side in one row, but in the button list
        the links come between NEXT and BACK, so plain list order sent Right from NEXT to a link and Left from BACK to
        a link. From one of those three buttons Left / Right now walk the row itself (PREVIOUS, NEXT, BACK, wrapping;
        disabled ones skipped). From a link, or when the row is just BACK (one page), the list order is used as before."""
        row = [i for i in (self._find(buttons, label) for label in ("PREVIOUS", "NEXT", "BACK"))
               if i is not None and buttons[i].enabled]
        if len(row) > 1 and self.index in row:
            self.index = row[(row.index(self.index) + step) % len(row)]
        else:
            self.move(buttons, step)

    CONVOY_SPECIAL = ("HISTORY", "MENU", "BACKGROUND", "<", ">")

    def _convoy_hud_order(self, buttons):
        """Indices of the enabled MENU / BACKGROUND buttons in reading order: BACKGROUND first when it sits left of MENU,
        otherwise (under MENU) MENU first."""
        menu, background = self._find(buttons, "MENU"), self._find(buttons, "BACKGROUND")
        found = [i for i in (menu, background) if i is not None and buttons[i].enabled]
        if len(found) == 2 and buttons[background].rect.centerx < buttons[menu].rect.left:
            return [background, menu]
        return found

    def _history_beside(self, buttons):
        """The index of the HISTORY button when it sits LEFT of the action buttons on their own row (the ultrawide convoy
        layout: events box | actions | minimap), else None (the events bar is above the actions in the other layouts)."""
        history, travel = self._find(buttons, "HISTORY"), self._find(buttons, "TRAVEL")
        if history is None or travel is None or not buttons[history].enabled:
            return None
        h, t = buttons[history].rect, buttons[travel].rect
        return history if h.right <= t.left and h.top < t.bottom and h.bottom > t.top else None

    def _convoy_horizontal(self, buttons, step):
        """Left / Right on the convoy screen walk one ring: the action buttons in reading order, the HISTORY bar, the HUD
        buttons in reading order (BACKGROUND then MENU when the icon is left of MENU; MENU then BACKGROUND when it is under
        MENU; either is missing when the window has no room), and back to the first action. The scroll arrows "<" ">"
        are not in the ring. Disabled buttons are skipped."""
        ring = [i for i, b in enumerate(buttons) if b.enabled and b.label not in self.CONVOY_SPECIAL]
        # Reading order by position, not list order: the wide layout lays the groups out as rows and the compact layout as
        # columns, so the list order is only reading order in the wide one.
        ring.sort(key=lambda i: (buttons[i].rect.top, buttons[i].rect.left))
        history = self._find(buttons, "HISTORY")
        if history is not None and buttons[history].enabled:
            if self._history_beside(buttons) is not None:
                ring.insert(0, history)   # ultrawide: the events box is the left end of the lower row, before the actions
            else:
                ring.append(history)
        ring += self._convoy_hud_order(buttons)   # the scroll arrows "<" ">" are not in the ring: the vehicle select scrolls the scene
        if not ring:
            return
        if self.index in ring:
            self.index = ring[(ring.index(self.index) + step) % len(ring)]
        else:
            self.index = ring[0 if step > 0 else -1]

    @staticmethod
    def _setup_ring(game, buttons):
        """The labels of the new-game difficulty screen in Left / Right order (SANDBOX's label changes: ON / OFF)."""
        sandbox = next((b.label for b in buttons if b.label.startswith("SANDBOX")), "SANDBOX")
        return (sandbox, "BACK", "START GAME") + tuple(difficulty_names(game))

    def _focus_on_level(self, buttons):
        """True when the focus is on one of the difficulty cards (Easy / Normal / Hard or Extra Hard)."""
        return 0 <= self.index < len(buttons) and (buttons[self.index].label in DIFFICULTY_ORDER
                                                    or buttons[self.index].label == "Extra Hard")

    def _setup_difficulty_vertical(self, game, key, buttons):
        """Up / Down on the new-game difficulty screen, where SANDBOX sits above the cards and START GAME / BACK below
        them: Up from a difficulty goes to SANDBOX, Down goes to START GAME; Up from START GAME or BACK returns to the
        current difficulty, Down from SANDBOX returns to it too, and the ends wrap round (Up from SANDBOX: START GAME;
        Down from START GAME / BACK: SANDBOX)."""
        current = buttons[self.index].label if 0 <= self.index < len(buttons) else None
        sandbox = next((b.label for b in buttons if b.label.startswith("SANDBOX")), None)
        shown = difficulty_names(game)
        levels = (game.difficulty, "Normal", "Easy", shown[-1])   # the card to come back to
        if current in shown:
            targets = (sandbox,) if key == pygame.K_UP else ("START GAME",)
        elif current == sandbox:
            targets = ("START GAME",) if key == pygame.K_UP else levels
        elif current in ("START GAME", "BACK"):
            targets = levels if key == pygame.K_UP else (sandbox,)
        else:
            targets = ()
        if not self._focus_first(buttons, [t for t in targets if t]):
            self.move(buttons, -1 if key == pygame.K_UP else 1)

    VEHICLE_LAYER = ["vehicles"]   # marks the VEHICLE SELECT layer in the list of layers (compared with `is`; it holds no buttons)

    def _convoy_layers(self, game, buttons):
        """The convoy screen's focus layers, top to bottom, and the list of action buttons: the HUD buttons (MENU and BACKGROUND;
        one layer when side by side, two when BACKGROUND is under MENU), VEHICLE_LAYER (the vehicle select, only while the
        convoy is stopped and has vehicles), the HISTORY bar, the action buttons. The scroll arrows "<" ">" are left out: they are
        reached with Left / Right, and highlighting a vehicle scrolls the scene to it anyway."""
        enabled = lambda label: [i for i, b in enumerate(buttons) if b.label == label and b.enabled]
        actions = [i for i, b in enumerate(buttons) if b.enabled and b.label not in self.CONVOY_SPECIAL]
        hud_layers = []
        for i in sorted(self._convoy_hud_order(buttons), key=lambda j: buttons[j].rect.top):
            if hud_layers and buttons[i].rect.top < buttons[hud_layers[-1][0]].rect.bottom:
                hud_layers[-1].append(i)   # level with the previous HUD button: the same layer
            else:
                hud_layers.append([i])
        vehicles = [self.VEHICLE_LAYER] if (game.status == "playing" and not game.journey and game.vehicles
                                            and not self._focus_locked()) else []   # keyboard focus off: no vehicle select layer
        beside = self._history_beside(buttons)
        if beside is not None:   # ultrawide: the events box and the actions are side by side, so they are one layer (Left / Right go between them)
            lower = [[beside] + actions]
        else:
            lower = [enabled("HISTORY"), actions]
        layers = [l for l in hud_layers + vehicles + lower if l]   # the scroll arrows are not a layer: the vehicle select scrolls the scene itself
        return layers, actions

    def _land_on_layer(self, buttons, target, actions, step, cx):
        """Move the button focus onto `target` (a layer from _convoy_layers; not the vehicle layer): the button closest in x to `cx`;
        into the actions it lands on the top row when moving down and on the bottom row when wrapping up. A HUD layer is always
        entered on MENU (not on whichever of MENU / BACKGROUND happens to be nearer in x), so Down from the bottom action row
        (VEHICLES / SURVIVORS / MISSIONS) and Up from the VEHICLE SELECT layer both land on MENU."""
        menu = self._find(buttons, "MENU")
        if (menu is not None and buttons[menu].enabled and target is not actions
                and menu in target):   # a layer holding only BACKGROUND (stacked under MENU) is entered on BACKGROUND itself
            self.index = menu
            return
        beside = self._history_beside(buttons)
        with_history = beside is not None and beside in target   # ultrawide: the layer is the events box + the actions
        if target is actions or with_history:
            rows = [buttons[i].rect.centery for i in actions]
            if rows:
                row = min(rows) if step > 0 else max(rows)
                target = [i for i in actions if abs(buttons[i].rect.centery - row) <= 4]
            else:
                target = []
            if with_history:
                target = target + [beside]   # the events box is as tall as the whole row: a candidate whichever row is entered
        self.index = min(target, key=lambda i: abs(buttons[i].rect.centerx - cx))

    def _convoy_vertical(self, game, buttons, key):
        """Up / Down on the convoy screen move through layers, top to bottom: the HUD buttons, the
        VEHICLE SELECT layer (see _convoy_layers; arriving there highlights a vehicle and Left / Right switch vehicles, Up / Down
        leave it again: _convoy_key), the HISTORY bar, the action buttons. Inside the actions the nearest button above / below by
        position is chosen; at the edge of the actions (or from any other layer) the focus goes to the next layer, onto the button
        closest in x. The ends wrap round. Disabled buttons are skipped."""
        step = -1 if key == pygame.K_UP else 1
        if not 0 <= self.index < len(buttons):
            self.move(buttons, step)
            return
        layers, actions = self._convoy_layers(game, buttons)
        here = next((n for n, layer in enumerate(layers) if layer is not self.VEHICLE_LAYER and self.index in layer), None)
        if here is None:
            self.move(buttons, step)
            return
        if self.index in actions:   # position-based movement inside the action buttons
            cx, cy = buttons[self.index].rect.center
            best, best_score = None, None
            for i in actions:
                along = (buttons[i].rect.centery - cy) * step
                if i != self.index and along > 0:
                    score = along + 2 * abs(buttons[i].rect.centerx - cx)
                    if best_score is None or score < best_score:
                        best, best_score = i, score
            if best is not None:
                self.index = best
                return
        target = layers[(here + step) % len(layers)]
        if len(layers) == 1:
            self.move(buttons, step)
            return
        if target is self.VEHICLE_LAYER:
            self._enter_vehicle_layer(game)   # the button focus stays where it was; the outline is hidden meanwhile
            return
        self._land_on_layer(buttons, target, actions, step, buttons[self.index].rect.centerx)

    def _move_spatial(self, buttons, key):
        """Focus the nearest enabled button above (Up) or below (Down) the focused one, judged by where the buttons
        are on screen (so the MENU button is "above" the top row). When nothing lies in that direction the focus
        wraps round in list order."""
        step = -1 if key == pygame.K_UP else 1
        if not 0 <= self.index < len(buttons):
            self.move(buttons, step)
            return
        rects = [b.rect for b in buttons]
        cx, cy = rects[self.index].center
        best, best_score = None, None
        for i, button in enumerate(buttons):
            if i == self.index or not button.enabled:
                continue
            dx = rects[i].centerx - cx
            dy = rects[i].centery - cy
            along = dy * step               # positive when the button lies in the pressed direction
            if along <= 0:
                continue
            score = along + 2 * abs(dx)     # prefer the same column over a nearer button far off to the side
            if best_score is None or score < best_score:
                best, best_score = i, score
        if best is None:
            self.move(buttons, step)
        else:
            self.index = best

    @staticmethod
    def _next_stop(game, step):
        """The stop after (step 1) or before (step -1) the selected one in screen order: by x position on the map, then
        y, so Right always moves to the next stop to the right, side stops and the pass included, and wraps round."""
        order = sorted(range(len(NODES)), key=lambda i: NODES[i]["pos"])
        here = order.index(game.selected) if game.selected in order else 0
        return order[(here + step) % len(order)]

    @staticmethod
    def _select_vehicle(game, step, size):
        """Up / Down on the vehicles screen: select the previous / next row of the vehicle table (wrapping), and turn
        to the page that row is on."""
        names = vehicle_table_order(game)   # the order the table is drawn in: owned vehicles first
        current = names.index(game.selected_vehicle_type) if game.selected_vehicle_type in names else 0
        chosen = names[(current + step) % len(names)]
        if chosen != game.selected_vehicle_type:
            game.abandon_confirm = None      # picking another row cancels a pending abandon
            game.selected_vehicle_type = chosen
            per_page = vehicles_layout(int(size[0]), int(size[1]), len(names))["per_page"]
            game.vehicle_page = (current + step) % len(names) // per_page
            play_click(game, ROW_CLICK_LABEL)   # like clicking the row

    @staticmethod
    def _select_upgrade(game, step):
        """Up / Down on the upgrade screen: highlight the previous / next upgrade of the vehicle."""
        ids = [upgrade["id"] for upgrade in game.available_upgrades()]
        if not ids:
            return
        current = ids.index(game.selected_upgrade_id())
        chosen = ids[(current + step) % len(ids)]
        if chosen != game.selected_upgrade_id():
            game.select_upgrade(chosen)
            play_click(game, ROW_CLICK_LABEL)   # like clicking the row

    @staticmethod
    def _letter(game, key, buttons):
        screen = game.screen
        if key == pygame.K_h:
            game.toggle_history()   # every screen of a run in progress, never over a popup (Game.open_history)
            if game.screen != screen:
                play_click(game, "BACK" if screen == "history" else "HISTORY")
        elif key == pygame.K_b:
            game.toggle_background_info()   # only on the screens of a run in progress (Game.can_open_background_info)
            if game.screen != screen:
                play_click(game, "BACK" if screen == "background_info" else "BACKGROUND")
        elif key == pygame.K_m:
            game.toggle_map()   # only on the screens of a run in progress (Game.toggle_map)
            if game.screen != screen:
                play_click(game, "TRAVEL" if game.screen == "map" else "BACK")   # the buttons that open / close the map
        elif screen == "convoy":
            if key == pygame.K_s:
                if _is_disabled(buttons, "SCAVENGE"):
                    return
                request_scavenge(game)
                _shortcut_click(game, buttons, "SCAVENGE")
            elif key == pygame.K_r:
                if _is_disabled(buttons, "REPAIR"):
                    return   # the button is greyed out (no scrap, or nothing to repair): the key does nothing either
                game.repair()
                _shortcut_click(game, buttons, "REPAIR")
            elif key == pygame.K_v:
                game.screen = "vehicles"
                play_click(game, "VEHICLES")
            elif key == pygame.K_p:
                game.screen = "survivors"
                play_click(game, "SURVIVORS")
            elif key == pygame.K_j:
                game.screen = "missions"
                play_click(game, "MISSIONS")

"""Screens, menus and popups of THE LAST CONVOY: which screen is showing, the pause menu, credits, instructions,
the "are you sure?" popup and fullscreen. Rules only: main.py draws and reads the keys.
"""
from data.background_data import BACKGROUNDS
from config import LORE_PARAGRAPH_PAUSE, LORE_TYPING_CPS
from data.instructions_data import PAGE_COUNT
from data.story_data import LORE

# The lore text as it is typed: whitespace normalised, exactly what widgets.wrap_pixels reassembles from its lines.
LORE_PARAGRAPHS = [" ".join(paragraph.split()) for paragraph in LORE]
LORE_DURATION = sum(len(p) / LORE_TYPING_CPS + LORE_PARAGRAPH_PAUSE for p in LORE_PARAGRAPHS)


class NavigationMixin:
    """The screen property (changing it cleans up after the screen that was left) and every action of the menus."""
    _screen = "title"
    _screen_silent = False   # True while reset() sets its internal "convoy": not reported to the achievements

    achievement_page = 0    # the achievements screen's page (paging.clamp_pages keeps it valid)

    achievement_return = None   # the screen the achievements screen was opened over from the ending popup (BACK returns there); None: it came from the pause menu

    confirm_popup = None    # "restart", "title", "quit", "daycost", "difficulty", "uninstall" or "reset_achievements" while the popup is open, else None

    pending_difficulty = None   # for the "difficulty" popup: the level to switch to (and restart with) on YES

    setup_difficulty = False   # True while the difficulty screen is the new-game step (background -> difficulty -> START GAME), not the pause-menu page

    day_cost_pending = None   # for the "daycost" popup: {"mark", "retry", "on_cancel", "text"} (see SurvivalMixin.confirm_day_cost)

    CONFIRM_ACTIONS = ("restart", "title", "quit", "daycost", "difficulty", "uninstall", "reset_achievements")

    RUN_SCREENS = ("convoy", "map", "vehicles", "upgrade", "missions", "survivors", "history", "background_info")   # the screens of a run in progress

    background_return = "convoy"   # the screen the read-only background screen was opened from (BACK returns there)

    MENU_PAGES = ("difficulty", "settings", "instructions", "credits", "achievements")   # screens reached from the pause menu ("difficulty" is also the new-game step, see setup_difficulty)

    @property
    def screen(self):
        return self._screen

    @screen.setter
    def screen(self, value):
        """Every change of screen goes through here, so leaving a screen always cleans up after it: a pending
        ABANDON (vehicles screen), RESTART / TITLE confirmation or QUIT GAME (pause menu) and the title screen's
        "press ESC again to quit" end when their screen is left, and opening the missions screen refreshes which
        missions are available. (Nothing has to remember to do this at the places that change the screen.)"""
        if not self._screen_silent:
            self._achieve("on_screen", value)   # "Field Study"; before the early return so a screen set to itself still counts
        if value == self._screen:
            return
        self._screen = value
        if value != "menu" and value not in self.MENU_PAGES:
            self.menu_stash = None   # the menu was left for good: a confirmation parked under it is dropped
        self.confirm_popup = None   # a pending "are you sure?" never outlives its screen
        if value != "difficulty":
            self.setup_difficulty = False   # the new-game difficulty step ends when its screen is left
        self.day_cost_pending = None
        self.pending_difficulty = None
        self.uninstall_pending = None
        if value != "vehicles":
            self.abandon_confirm = None
        if value != "menu":
            self.menu_confirm = None
            self.quit_confirm = False
        if value != "title":
            self.quit_armed = False
        if value == "missions":
            manager = getattr(self, "mission_manager", None)
            if manager is not None:
                manager._refresh_availability()   # locked missions may have become available

    upgrade_return = "vehicles"   # the screen the upgrade screen was opened from (BACK returns there)

    def open_upgrade_screen(self, vehicle_type=None, return_to="vehicles"):
        """UPGRADE VEHICLE (vehicles screen, or the + button next to the selected vehicle's name on the convoy screen, which
        passes that vehicle's type and return_to="convoy"): the upgrades of the selected, owned vehicle. BACK returns to
        the screen it was opened from."""
        if vehicle_type is not None and vehicle_type in self.owned_vehicle_types():
            self.selected_vehicle_type = vehicle_type
        if self.status == "playing" and self.selected_vehicle_type in self.owned_vehicle_types():
            self.selected_upgrade = None   # the first upgrade is highlighted
            self.upgrade_turned = None   # the table follows the selection again (see paging.upgrade_page)
            self.upgrade_return = return_to
            self.screen = "upgrade"

    def close_upgrade_screen(self):
        """BACK / ESC on the upgrade screen."""
        if self.screen == "upgrade":
            self.screen = self.upgrade_return
            self.upgrade_return = "vehicles"

    def toggle_map(self):
        """M key: the map from any screen of a run in progress, and back to the convoy from the map. Nothing from the
        title, lore, pause-menu or ending screens, and nothing while a popup (event, site picker) is open."""
        if self.screen == "map":
            self.screen = "convoy"
        elif (self.screen in self.RUN_SCREENS and self.status == "playing" and not self.site_picker
              and not self.event_manager.active
              and not getattr(self.event_manager, "result", None)):
            self.screen = "map"

    def open_history(self):
        """The full event history (H key, the RECENT EVENTS bar): from any screen of a run in progress, never over a
        popup. BACK returns to the screen it was opened from."""
        if (self.screen in self.RUN_SCREENS and self.screen != "history" and self.status == "playing"
                and not self.site_picker and not self.event_manager.active
                and not getattr(self.event_manager, "result", None)):
            self.history_return = self.screen
            self.history_scroll = 0
            self.screen = "history"

    def can_open_background_info(self):
        """True when the player's own background screen can be opened now: from any screen of a run in progress except
        itself, never over a popup (the same rule as the history, see open_history)."""
        return bool(getattr(self, "started", True) and self.status == "playing"
                    and self.screen in self.RUN_SCREENS and self.screen != "background_info"
                    and not self.site_picker and not self.event_manager.active
                    and not getattr(self.event_manager, "result", None))

    def open_background_info(self):
        """The HUD's background icon button / B key: the background the player chose, read only (draw_background_info_screen).
        BACK returns to the screen it was opened from. No time passes while it is open."""
        if self.can_open_background_info():
            self.background_return = self.screen
            self.screen = "background_info"

    def close_background_info(self):
        """Leave the background screen for the screen it was opened from."""
        if self.screen == "background_info":
            self.screen = self.background_return

    def toggle_background_info(self):
        """B key and the HUD's background icon button: opens the background screen, and closes it again."""
        if self.screen == "background_info":
            self.close_background_info()
        else:
            self.open_background_info()

    def open_end_history(self):
        """HISTORY on the ending popup (or H there): the event history after the run has ended. BACK returns to the popup."""
        if (self.status != "playing" and self.screen != "history"
                and not self.event_manager.active and not self.event_result):
            self.history_return = self.screen
            self.history_scroll = 0
            self.screen = "history"

    def open_end_achievements(self):
        """ACHIEVEMENTS on the ending popup (or A there): the achievements screen on its COMPLETED tab, so the player can read
        what the run earned. BACK returns to the popup."""
        if (self.status != "playing" and self.screen not in ("history", "achievements")
                and not self.event_manager.active and not self.event_result):
            self.achievement_return = self.screen
            self.achievement_filter = "Completed"
            self.achievement_page = 0
            self.screen = "achievements"

    def close_history(self):
        """Leave the history screen for the screen it was opened from."""
        if self.screen == "history":
            self.screen = self.history_return

    def toggle_history(self):
        """H key: opens the history, and closes it again."""
        if self.screen == "history":
            self.close_history()
        else:
            self.open_history()

    def scroll_history(self, rows):
        """Move the history screen by `rows` rows (negative: towards the newest); main.py clamps it to the rows."""
        self.history_scroll = max(0, self.history_scroll + rows)

    lore_time = 0.0         # seconds the lore screen's typing effect has been running

    def lore_revealed(self):
        """How many characters of each lore paragraph are typed so far (a list, one count per paragraph). Each paragraph
        types at LORE_TYPING_CPS and is followed by a short pause."""
        left = self.lore_time
        counts = []
        for paragraph in LORE_PARAGRAPHS:
            typed = max(0, min(len(paragraph), int(left * LORE_TYPING_CPS)))
            counts.append(typed)
            left -= len(paragraph) / LORE_TYPING_CPS + LORE_PARAGRAPH_PAUSE
        return counts

    def lore_typing_done(self):
        """True once every character of the lore text is showing."""
        return self.lore_time >= LORE_DURATION

    def skip_lore_typing(self):
        """SPACE / ENTER while the lore text is still typing: show all of it at once."""
        self.lore_time = LORE_DURATION

    def update_lore(self, dt):
        """Advance the typing effect by `dt` seconds (main.py calls this every frame). Returns how many characters
        appeared during this step, so the typing sound can play for them."""
        if self.screen != "lore" or self.lore_typing_done():
            return 0
        before = sum(self.lore_revealed())
        self.lore_time += dt
        return sum(self.lore_revealed()) - before

    def show_lore(self):
        """Display the lore screen. The text types out again, except when coming back from the background screen
        (the story has been read already, so it is all there)."""
        self.lore_time = LORE_DURATION if self.screen == "background" else 0.0
        self.screen = "lore"
        self.update_music()

    def show_background(self):
        """CONTINUE on the lore screen: the player background screen (CONTINUE there opens the difficulty screen, whose START GAME begins the run)."""
        self.screen = "background"
        self.update_music()

    def show_difficulty_setup(self):
        """CONTINUE on the background screen: the difficulty screen as the last step before the run (BACK returns to the
        background screen, START GAME begins the run). Nothing is lost by choosing here (no run has started), so
        request_difficulty just sets the level."""
        self.screen = "difficulty"
        self.setup_difficulty = True   # after the screen change: the screen setter clears it when another screen is shown
        self.update_music()

    def select_background(self, name):
        """A background card was chosen. It is only stored here: begin_game (START GAME) builds the run from it."""
        if name in BACKGROUNDS:
            self.background = name

    def begin_game(self):
        """START GAME on the difficulty screen (new-game step): start the convoy journey. The run is rebuilt first, so it starts with
        the chosen background's vehicles (reset reads Game.background). reset() would switch to the game music for a
        moment, so it is told (first_launch) to leave the music alone; update_music below picks the right track."""
        was_first_launch = self.first_launch
        self.first_launch = True
        try:
            self.reset()
        finally:
            self.first_launch = was_first_launch
        self.started = True
        self._achieve("check")   # the starting convoy's vehicle types count for Convoy Collector
        self.screen = "convoy"
        self.update_music()

    menu_stash = None   # a confirmation popup (daycost / uninstall) parked while the pause menu is over it
    saves_direct = False   # True when the SAVE / LOAD page was opened straight from the title screen's LOAD GAME (its BACK returns to the title)

    def close_saves(self):
        """Leave the SAVE / LOAD page (its BACK, ESC, or the MENU button / O key). Opened from the pause menu it goes back
        to the menu's own buttons; opened straight from the title screen's LOAD GAME it goes back to the title screen."""
        self.menu_page, self.save_pending, self.save_message = "main", None, ""
        if self.saves_direct:
            self.saves_direct = False
            self.close_menu()

    def popups_suspended(self):
        """True while the pause menu or one of its pages is showing: the popups of the run underneath (event, result,
        abandon, SCAVENGE) are hidden and untouchable, and come back when the menu is closed."""
        return self.screen == "menu" or self.screen in self.MENU_PAGES

    def open_menu(self):
        """Open the pause menu from any screen, also over a popup; its BACK returns to the screen it was opened from
        (and to the popup). (Opened from one of its own pages, the place it returns to is kept.)"""
        if self.screen != "menu" and self.screen not in self.MENU_PAGES:
            self.menu_return = self.screen
            # The screen setter ends a pending confirmation, so park it here and put it back in close_menu.
            self.menu_stash = ({"confirm": self.confirm_popup, "day": self.day_cost_pending,
                                "difficulty": self.pending_difficulty, "uninstall": self.uninstall_pending}
                               if self.confirm_popup else None)
        self.screen = "menu"
        self.update_music()

    def toggle_menu(self):
        """The MENU button / O key, on every screen: opens the pause menu; on the pause menu itself it closes it
        again; on one of its pages (difficulty, settings, instructions) it goes back to the pause menu."""
        if self.screen == "menu" and self.menu_page == "saves":
            self.close_saves()   # the SAVE / LOAD page: back to the pause menu (or the title screen), not out of the menu
        elif self.screen == "menu":
            self.close_menu()
        elif self.screen in self.MENU_PAGES:
            self.show_menu_screen("menu")
        else:
            self.open_menu()

    def auto_pause(self):
        """The window lost focus or was minimized: during a run, go to the pause menu (its BACK returns to the screen
        that was open). Nothing changes on the title, lore, menu or ending screens."""
        if self.started and self.status == "playing" and self.screen in self.RUN_SCREENS:
            self.open_menu()

    def close_menu(self):
        """Leave the pause menu for the screen it was opened from (and for the popup that was open when it was opened)."""
        stash, self.menu_stash = self.menu_stash, None
        self.screen = self.menu_return
        if stash and self.status == "playing":
            self.confirm_popup = stash["confirm"]
            self.day_cost_pending = stash["day"]
            self.pending_difficulty = stash["difficulty"]
            self.uninstall_pending = stash["uninstall"]
        self.update_music()

    def show_menu_screen(self, screen):
        """Open a screen of the pause menu ("menu" itself, "difficulty" or "settings"). The place the pause menu
        returns to (menu_return) is kept."""
        self.screen = screen
        self.update_music()

    def open_credits(self):
        """Open the credits screen (the CREDITS button of the pause menu opened from the title screen)."""
        self.screen = "credits"
        self.update_music()

    def open_achievements(self):
        """ACHIEVEMENTS in the pause menu (also reachable from the title screen's menu): the achievements screen. BACK
        returns to the pause menu."""
        self.achievement_page = 0
        self.achievement_return = None
        self.screen = "achievements"
        self.update_music()

    def reset_achievements(self):
        """YES on the RESET ACHIEVEMENTS popup: forget every completed achievement and lifetime counter (achievements.json is
        rewritten empty). Bonus vehicles they unlocked lock again. The current run, saves and settings are untouched."""
        if self.achievements is not None:
            self.achievements.reset()
        self.achievement_page = 0
        self.run_achievements = []   # the ending popup must not list achievements that were just erased

    def close_achievements(self):
        """Back from the achievements screen: to the ending popup when it was opened from there, else to the pause menu."""
        back, self.achievement_return = self.achievement_return, None
        if back is not None and self.status != "playing":
            self.screen = back
        else:
            self.show_menu_screen("menu")

    def close_credits(self):
        """Back from the credits screen to the pause menu (which BACK then returns to the title screen)."""
        self.screen = "menu"
        self.update_music()

    def request_menu_action(self, action):
        """RESTART GAME / TITLE SCREEN in the pause menu: the first press asks for confirmation, a second press on
        the same action does it (a run is lost either way). `action` is "restart" or "title"."""
        if self.menu_confirm != action:
            self.menu_confirm = action
            return
        self.menu_confirm = None
        if action == "restart":
            self.restart_to_lore()
        else:
            self.return_to_title()

    def restart_to_lore(self):
        """RESTART GAME: a fresh run, but back on the lore screen (CONTINUE, CONTINUE on the background screen, then START GAME on the difficulty screen, begins it), not straight on the convoy
        screen. The difficulty and the music settings stay. reset() would switch to the game music for the convoy
        screen for a moment, so it is told (first_launch) to leave the music alone; show_lore() then picks the music
        of the lore screen."""
        was_first_launch = self.first_launch
        self.first_launch = True
        try:
            self.reset()
        finally:
            self.first_launch = was_first_launch
        self.started = False   # like a new game from the title screen: START GAME sets it again
        self.show_lore()

    def ask_confirm(self, action):
        """RESTART GAME / TITLE SCREEN / QUIT GAME: open the "are you sure?" popup for `action` ("restart", "title" or
        "quit", or "daycost" for a repair / recovery that would cost a survivor). Nothing happens until confirm_yes."""
        if action in self.CONFIRM_ACTIONS:
            self.confirm_popup = action

    def request_difficulty(self, name):
        """A difficulty card was chosen. A run in progress has to restart for the new level, so that asks first (the
        "difficulty" popup); before a run has started (including the new-game difficulty step) nothing is lost and the level
        is simply set."""
        if name == self.difficulty:
            return
        if self.started:
            self.pending_difficulty = name
            self.ask_confirm("difficulty")
        else:
            self.set_difficulty(name)

    def confirm_yes(self):
        """YES on the popup: do the action. A restart starts a fresh run and shows the lore screen (the difficulty and
        the music setting stay), TITLE SCREEN goes back to the title screen, QUIT GAME asks main.py to leave."""
        action, self.confirm_popup = self.confirm_popup, None
        self.menu_confirm = None
        if action == "daycost":
            pending, self.day_cost_pending = self.day_cost_pending, None
            if pending is not None:
                self.day_warning = pending["mark"]   # the state is unchanged, so confirm_day_cost lets it through
                pending["retry"]()
        elif action == "restart":
            self.restart_to_lore()
        elif action == "difficulty":
            name, self.pending_difficulty = self.pending_difficulty, None
            self.restart_to_lore()          # a fresh run on the lore screen ...
            if name:
                self.set_difficulty(name)   # ... with the new level (day 1, so the horde's starting gap follows it)
        elif action == "reset_achievements":
            self.reset_achievements()       # erases achievements.json progress; stays on the achievements screen
        elif action == "uninstall":
            self.uninstall_upgrade()        # reads Game.uninstall_pending; free, takes no day
        elif action == "title":
            self.return_to_title()
        elif action == "quit":
            self.quit_requested = True

    def confirm_no(self):
        """NO / ESC on the popup: close it and change nothing (a day-cost question can name what to do instead, e.g. the
        SCAVENGE popup comes back: day_cost_pending["on_cancel"])."""
        pending = self.day_cost_pending if self.confirm_popup == "daycost" else None
        self.confirm_popup = None
        self.day_cost_pending = None
        self.pending_difficulty = None
        self.uninstall_pending = None
        if pending and pending.get("on_cancel"):
            pending["on_cancel"]()

    def toggle_fullscreen(self):
        """Fullscreen on or off (settings screen, F11). Only the wanted mode is stored here: main.py has the window."""
        self.fullscreen = not self.fullscreen

    def open_instructions(self):
        """Open the instructions screen."""
        self.instructions_page = 0
        self.screen = "instructions"
        self.update_music()

    def turn_instructions_page(self, step):
        """Move to the next (+1) or previous (-1) instructions page, staying within the pages."""
        total = getattr(self, "instructions_total", PAGE_COUNT)   # set once a frame by paging.clamp_pages: sections can continue over several pages
        self.instructions_page = max(0, min(total - 1, self.instructions_page + step))

"""Game state of THE LAST CONVOY: construction, a fresh run (reset), run statistics, the event log and the end of a run.

This module imports no pygame code: the real music / sound managers (and settings.json) are only loaded when
Game() is built without injected ones. Tests pass Game(music=NullAudio(), sound=NullAudio()) (game/null_audio.py).
"""
from data.achievement_data import BY_ID
from achievements import AchievementTracker, default_path
from data.background_data import DEFAULT_BACKGROUND, starting_supplies, starting_upgrades, starting_vehicles
from config import MAP_LAYOUT
from .event_manager import EventManager
from history_log import add_entry
from data.map_data import NODES, START, choose_layout
from .mission_manager import MissionManager
from .null_audio import NullAudio
from .survivor_manager import SurvivorManager

from .vehicle import Vehicle


# What SANDBOX MODE gives (it is only ever topped up to these, never lowered): fuel, and food / water / scrap each.
# The three cargo amounts add up to 900, which still fits the HUD's widest CARGO label.
SANDBOX_FUEL = 999
SANDBOX_CARGO_EACH = 300


def _real_music():
    """The real music manager at its saved volume, and the saved mute choice (loads pygame code and settings.json)."""
    import settings_store
    from music_manager import MusicManager
    saved_volume = settings_store.saved_music_volume()   # None: nothing saved, use the default volume
    manager = MusicManager() if saved_volume is None else MusicManager(volume=saved_volume)
    return manager, settings_store.saved_music_muted()


def _real_sound():
    """The real sound-effect manager at its saved volume (the click sounds have their own saved volume)."""
    import settings_store
    from sound_manager import SoundManager
    saved_sfx = settings_store.saved_sfx_volume()
    return SoundManager() if saved_sfx is None else SoundManager(volume=saved_sfx)


def _supply(name):
    """A resource (fuel, food, water or scrap) stored in game._<name>. In sandbox mode a change that would LOWER it is
    ignored, so nothing the rules do (travel, daily use, repairs, ambushes, events) can use it up, while increases
    still work. Outside sandbox mode it is an ordinary attribute."""
    attr = "_" + name

    def get(self):
        return getattr(self, attr, 0)

    def set_(self, value):
        if getattr(self, "sandbox", False) and value < getattr(self, attr, 0):
            return
        setattr(self, attr, value)

    return property(get, set_)


def _survivor_count():
    """The convoy's survivor count, stored in game._survivors. Every drop of it (deaths, survivors who leave, no seats,
    events, the evacuation, ...) is added to game.survivors_lost, whichever rule causes it, so "Flawless Command" can
    check that none were lost. Increases (recruits, events) are never subtracted again."""
    def get(self):
        return getattr(self, "_survivors", 0)

    def set_(self, value):
        old = getattr(self, "_survivors", 0)
        if value < old:
            self.survivors_lost = getattr(self, "survivors_lost", 0) + old - max(0, value)
        self._survivors = value

    return property(get, set_)


class StateMixin:
    """__init__, reset and the small bookkeeping every other part of Game uses (say, end_run, stop / vehicle counts)."""
    _say_kind = "line"      # the history kind of what say() logs: "result" while an event choice is being resolved (travel.py)
    _outcome_lines = None   # while a scavenge runs: the log lines it says, collected for the result popup
    achievements = None     # the AchievementTracker (set in __init__; kept across restarts)
    sandbox_used = False    # sandbox was on at some point in this run (set in reset / toggle_sandbox / save load)

    fuel = _supply("fuel")
    food = _supply("food")
    water = _supply("water")
    scrap = _supply("scrap")
    survivors = _survivor_count()   # also counts survivors_lost (reset() zeroes that once the starting convoy is set up)

    def __init__(self, music=None, sound=None, achievements=None):
        """music / sound: audio managers to use. None (the default, what main.py does) builds the real ones from the
        saved settings; tests pass a NullAudio (game/null_audio.py) so no display, sound device or settings file is
        needed. achievements: an AchievementTracker; None builds the real one (achievements.json) when the real audio
        is used, and an in-memory one (no file) when audio was injected."""
        real_audio = music is None
        self.sandbox = False        # SANDBOX MODE (difficulty screen): infinite fuel, food, water and scrap; not part of reset()
        self.difficulty = "Normal"  # not part of reset(): it stays the same across restarts
        self.background = DEFAULT_BACKGROUND   # player background (background_data.py): sets the starting vehicles (reset); kept across restarts
        self.started = False        # False until START GAME on the difficulty screen (the last new-game step); restarts (reset) keep it True
        self.menu_return = "convoy"  # where the menu's BACK goes: "title" or "convoy"
        self.menu_confirm = None     # "restart" or "title": pause-menu action waiting for a second press to confirm
        self.menu_page = "main"      # "main" or "saves": the pause menu shows its buttons or the SAVE / LOAD slots (savegame.py)
        self.save_pending = None     # ("save" / "load" / "delete", slot) waiting for a second press on CONFIRM
        self.save_message = ""       # what the last save / load / delete said (shown under the slots)

        self.fullscreen = False      # the wanted window mode (main.py switches the window to match); not part of reset()
        self.quit_requested = False  # set by a confirmed QUIT GAME; main.py's loop then ends

        if music is None:
            music, self.music_muted = _real_music()   # the mute choice is remembered too
        else:
            self.music_muted = False                  # injected audio: nothing is read from settings.json
        self.music_manager = music
        if sound is None:   # injected music without sound: stay silent (no real SoundManager, no settings_store)
            sound = _real_sound() if real_audio else NullAudio()
        self.sound_manager = sound
        if not self.music_muted:   # while muted nothing starts; UNMUTE MUSIC (audio.py) starts the right track
            self.music_manager.play_music("menu")

        # Achievements belong to the player, not the run: made once here, never touched by reset() (achievements.py).
        self.achievements = achievements if achievements is not None else AchievementTracker(default_path() if real_audio else None)

        self.achievement_filter = "Open"   # the achievements screen's tab: "Open" or "Completed" (the player's, not the run's)

        self.first_launch = True     # prevents reset() from switching to game music on the title screen

        self.reset()
        self.screen = "title"        # title -> lore -> background -> difficulty -> convoy

        self.first_launch = False
        self.update_music()

    def _achieve(self, hook, *args):
        """Call one of the AchievementTracker's hooks (on_arrival, on_victory, on_defeat, on_event, on_screen, check) with this game."""
        if self.achievements is not None:
            getattr(self.achievements, hook)(self, *args)

    def toggle_sandbox(self):
        """SANDBOX MODE button (difficulty screen). Turning it on tops the supplies up to the sandbox amounts at once;
        turning it off trims fuel and cargo back down to what the convoy can actually carry."""
        self.sandbox = not self.sandbox
        if self.sandbox:
            self.sandbox_used = True   # this run can no longer earn achievements, even after sandbox is turned off
            self.fill_sandbox_supplies()
        else:
            self.trim_supplies()   # sandbox is already False here, so the supply setters allow lowering again

    def fill_sandbox_supplies(self):
        """Raise fuel, food, water and scrap to the sandbox amounts (never lowers one that is already higher)."""
        self._fuel = max(self._fuel, SANDBOX_FUEL)
        self._food = max(self._food, SANDBOX_CARGO_EACH)
        self._water = max(self._water, SANDBOX_CARGO_EACH)
        self._scrap = max(self._scrap, SANDBOX_CARGO_EACH)

    def reset(self):
        sandbox, self.sandbox = self.sandbox, False   # a fresh run starts from the normal amounts (set again at the end)
        self.map_layout_name = choose_layout(MAP_LAYOUT)   # a fresh run uses a random predefined map
        start = starting_supplies(self.background)   # the chosen background's starting amounts (background_data.py)
        self.fuel = start["fuel"]
        self.food = start["food"]
        self.water = start["water"]
        self.scrap = start["scrap"]
        self.survivors = start["survivors"]
        # The starting convoy comes from the chosen background (background_data.py; Civilian = pickup, van and bus).
        # Some come with upgrades already installed, free (Corporate: the Semi-Truck with its Cargo Trailer).
        start_upgrades = starting_upgrades(self.background)
        self.vehicles = [Vehicle(vehicle_type, start_upgrades.get(vehicle_type, ()))
                         for vehicle_type in starting_vehicles(self.background)]
        # A small starting convoy may not hold everything: start with only as many survivors and as much fuel as fit.
        capacity = self.convoy_stats()
        self.survivors = min(self.survivors, capacity["passengers"])
        self.fuel = min(self.fuel, capacity["fuel_capacity"])
        self.position = START            # node id of the stop the convoy is at
        self.current_location = NODES[START]["name"]
        self.selected_site = 0           # index into the current stop's sites: the one SCAVENGE searches
        self.apply_horde_start()
        self.horde_attack_streak = 0     # days in a row the horde has attacked (it hits harder each day)
        self.day = 1
        self.journey = None              # the trip in progress (see travel.py), None while at a stop
        self.weather = "Clear"           # the weather now (weather.py): a fresh run starts clear
        self.selected = self.default_destination()   # the stop highlighted on the map (the way on from the start)
        self.log = [
            "The convoy is heading west. The horde is behind you.",
            "Reach the Pacific Coast and escape by ship.",
            f"Route: {self.map_layout_name}.",
        ]
        self.history = []                # every message of the run with its day and place (history_log.py)
        self.history_scroll = 0          # first visible row of the history screen
        self.history_return = "convoy"   # the screen the history screen's BACK returns to
        for line in reversed(self.log):
            add_entry(self.history, self.day, self.current_location, line)
        self.status = "playing"
        self.travel_count = 0
        self.scene_scroll = 0
        # title, lore, convoy, map, vehicles, missions, survivors, menu (pause menu), difficulty, settings, credits,
        # instructions or upgrade. Set quietly: reset() is not the player being shown the convoy screen (START GAME
        # sets it again, and that one is reported by the screen setter in navigation.py).
        self._screen_silent = True
        try:
            self.screen = "convoy"
        finally:
            self._screen_silent = False
        self.instructions_page = 0
        # The vehicles screen opens on the first vehicle the convoy owns, so UPGRADE VEHICLE is available straight away
        # (most backgrounds do not start with the Semi-Truck).
        self.selected_vehicle_type = self.vehicles[0].vehicle_type if self.vehicles else "Semi-Truck"
        self.repairs_done = 0        # paid REPAIRs this run (the Civilian background refunds every other one)
        # vehicle type -> installed upgrade ids (kept when a vehicle is lost; see convoy.py). The starting upgrades count too.
        self.vehicle_upgrades = {t: list(vehicle.upgrades) for t, vehicle in
                                 ((v.vehicle_type, v) for v in self.vehicles) if vehicle.upgrades}
        self.selected_upgrade = None  # the highlighted row of the upgrade screen
        self.convoy_drag = None      # a name label being pressed / dragged on the convoy scene (see ConvoyMixin.begin_convoy_press)
        self.convoy_cursor = None    # vehicle type highlighted on the convoy scene by the keyboard ([ ] , .); not saved
        self.convoy_selected = None  # vehicle type selected on the convoy scene: its arrows / info icon show, its order can change
        self.convoy_reveal = None    # vehicle type the scene must scroll into view on its next draw (ui/convoy_ui.py)
        self.abandon_confirm = None  # vehicle type waiting for a second click to confirm abandoning
        self.abandon_pick = None     # vehicle highlighted in the "which vehicle to abandon?" popup (None: suggested)
        self.abandon_marks = None   # clear any leftover ticks from the previous run
        self.site_picker = False     # True while the SCAVENGE popup (choose which site to search) is open
        self.event_manager = EventManager()
        self.mission_manager = MissionManager()
        self.mission_page = 0
        self.mission_filter = "Active"
        self.survivor_manager = SurvivorManager(starting_count=self.survivors)
        self.survivor_page = 0
        self.reset_conditions()          # hunger / thirst / injury counts (conditions.py)
        self.survivor_vehicles = {}
        # Automatically assign survivors to convoy vehicles.
        self.assign_survivors_to_vehicles()

        # Update music when resetting during gameplay, but not during the first launch.
        if not self.first_launch:
            self.update_music()
    
        # Run statistics for the ending screen.
        self.visited = {START}                 # node ids of the stops the convoy has reached
        self.km_traveled = 0
        self.zombies_killed = 0          # zombies the convoy's defense killed in horde attacks, for the results screen (horde.py)
        self.vehicles_start = len(self.vehicles)
        self.vehicles_recovered = 0            # vehicles recovered at a stop (RECOVER VEHICLE)
        self.vehicles_gained = 0               # vehicles that joined through an event (effect_handler.gain_vehicle)
        self.vehicles_wrecked = 0              # vehicles destroyed (not abandoned) this run; "Scorched Earth" needs a win with 5
        self.survivors_lost = 0                # survivors lost this run, however (see _survivor_count); "Flawless Command" needs 0
        self.survivors_launched = 0            # special survivors who escaped by rocket (effect_handler.launch_special): escaped, not lost
        self.end_reason = ""                   # why the run ended (shown on the ending screen)
        self.evacuation = None                 # the Pacific evacuation in progress (evacuation.py), None otherwise
        self.survivors_left_behind = 0         # survivors who did not fit on the ship

        self.sandbox = sandbox                 # sandbox mode stays on across restarts, like the difficulty
        self.sandbox_used = sandbox            # True once sandbox was on at any point in this run (blocks achievements)
        self.run_achievements = []             # ids of the achievements completed in this run (AchievementTracker.unlock), for the ending screen
        if sandbox:
            self.fill_sandbox_supplies()

    def return_to_title(self):
        """From the ending screen: a fresh run, back to the title screen."""
        was_first_launch = self.first_launch
        self.first_launch = True   # reset() would flash the game music for the convoy screen; update_music below picks the title music
        try:
            self.reset()
        finally:
            self.first_launch = was_first_launch
        self.started = False
        self.screen = "title"
        self.update_music()

    def run_achievement_names(self):
        """The names of the achievements completed in this run, in the order they were earned (the ending screen shows them)."""
        return [BY_ID[i]["name"] for i in (getattr(self, "run_achievements", None) or []) if i in BY_ID]

    def stops_visited(self):
        """How many different stops the convoy has reached (not counting where it started)."""
        return len(self.visited - {START})

    def stops_total(self):
        return len(NODES) - 1

    @property
    def stops_visited_count(self):
        """stops_visited() as an attribute, so a "run_stat" achievement can read it (achievement_data.py "Grand Tour")."""
        return self.stops_visited()

    @property
    def vehicles_added(self):
        """Vehicles added to the convoy this run, however: recovered, found or gifted (vehicles_recovered) and given by an
        event (vehicles_gained). A "run_stat" / "win_without_stat" achievement reads it ("Nothing Left Behind", "Old School")."""
        return self.vehicles_recovered + self.vehicles_gained

    def vehicles_lost(self):
        """Vehicles no longer in the convoy, however they were lost (abandoned, left without a driver, events)."""
        total = self.vehicles_start + self.vehicles_recovered + self.vehicles_gained
        if self.status == "lost":
            return total   # the convoy is lost: the vehicle still standing (kept at 1 health, or broken down) is lost too
        return max(0, total - len(self.vehicles))

    def end_run(self, status, message):
        self.status = status
        self.journey = None
        self.end_reason = message
        self.say(message)
        self.update_music()
        if status == "lost" and self.survivors <= 0:
            self._achieve("on_defeat")   # "Last Rites": losing because every survivor is gone unlocks the Hearse

    def say(self, message):
        if self._outcome_lines is not None:
            self._outcome_lines.append(message)
        self.log.insert(0, message)
        self.log = self.log[:4]
        add_entry(self.history, self.day, self.current_location, message, self._say_kind)

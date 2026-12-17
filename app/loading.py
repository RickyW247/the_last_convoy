"""The loading screen of THE LAST CONVOY (no gameplay, state and timing only; the picture is ui/loading_screen.py).

When a run begins (START GAME on the difficulty screen, or a loaded save) the run's sounds are read behind a loading screen,
so nothing is decoded while the music plays. It always shows, for at least LOADING_MIN_MS.

main.py keeps one `loading = Loading()` and calls, in this order:
  loading.run_began(game)      once per frame, after the events: starts the loading screen when a run has just begun,
  loading.step(surface, game)  once per frame while `loading.active`: reads some sounds, draws the bar, ends the screen.
While `loading.active` the loop takes no input except closing the window and resizing (see main.py).
"""
import time

import pygame

from config import LOADING_BUDGET_MS, LOADING_MIN_MS
from ui.loading_screen import draw_loading, stutter


class Loading:
    """Whether the loading screen is showing, and what it needs to know to draw its progress bar."""

    def __init__(self):
        self.active = False           # the loading screen is showing: the sounds of the run are being read
        self.began = 0.0              # when it began (time.time()), for the minimum time
        self.total = 1                # how many sounds were waiting when it began (the bar's full length; 0 = none, the bar follows the clock)
        self.last_started = False     # game.started last frame, to notice a run beginning (START GAME / a loaded save)
        self.last_mission_manager = None   # a loaded save builds a new MissionManager: that also marks a run beginning

    def run_began(self, game):
        """Once per frame: a run has just begun, so read its sounds behind the loading screen before the convoy appears.
        It always shows, even when every sound is already loaded (the same for every new game or loaded save)."""
        began = game.started and (not self.last_started or game.mission_manager is not self.last_mission_manager)
        self.last_started, self.last_mission_manager = game.started, game.mission_manager
        if began and not self.active:
            self.total = game.sound_manager.request_run_sounds(game)   # 0 when every sound is already loaded
            self.active = True
            self.began = time.time()
            game.music_manager.pause_music()   # the music would crackle while the files are decoded; it resumes when this ends

    def step(self, surface, game):
        """One frame of the loading screen: load sounds for a few ms, draw the bar and flip. Ends the screen once every
        sound is loaded and the minimum time has passed (the music carries on, or stays silent while muted)."""
        remaining = game.sound_manager.update_preload(LOADING_BUDGET_MS)
        waited = (time.time() - self.began) * 1000.0
        clock_share = stutter(waited / LOADING_MIN_MS)   # climbs, stalls, jumps: a straight line looks fake
        # The bar is the slower of the sounds and the clock, so it always fills visibly (never 100% at once, even with nothing to load).
        progress = min(1.0 - remaining / self.total, clock_share) if self.total else clock_share
        draw_loading(surface, progress)
        pygame.display.flip()
        if remaining == 0 and waited >= LOADING_MIN_MS:
            self.active = False
            game.update_music()   # the music carries on (or stays silent while muted)

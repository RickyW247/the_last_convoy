"""Situation-based music management for THE LAST CONVOY."""

import math
import time
from pathlib import Path

import pygame

from platform_web import IS_WEB


# The music folder next to this file, so the audio works wherever the game is launched from.
_DEFAULT_MUSIC_DIR = Path(__file__).resolve().parent / "assets" / "music"


class MusicManager:
    def __init__(self, music_dir=None, volume=0.35):
        self.music_dir = _DEFAULT_MUSIC_DIR if music_dir is None else Path(music_dir)

        # Master volume (controlled by settings screen)
        self.volume = max(0.0, min(1.0, float(volume)))

        # Individual track volume multipliers
        self.defeat_volume = 0.95
        self.victory_volume = 0.25
        self.game_volume = 0.50

        # Temporary "ducking" (engine loop, event sounds). Separate from the settings volume.
        self.duck_factor = 0.4          # music level while the journey is running (lower = quieter)
        self.event_duck_factor = 0.0    # music level while an event popup's sound plays (0.0 = silent)
        self.duck_fade_down_seconds = 0.6         # going down for the engine
        self.event_duck_fade_down_seconds = 1.5   # going down for an event's sound (longer: the music melts away, no cut)
        self.duck_fade_up_seconds = 3.0           # coming back up (slow, so it never feels sudden)
        self.duck_level = 1.0           # current multiplier, eased towards the goal
        self._fade_from = 1.0           # where the current fade started
        self._fade_goal = 1.0           # where it is heading
        self._fade_elapsed = 0.0        # seconds into it
        self._fade_seconds = 1.0        # how long it takes
        self._duck_time = time.monotonic()

        self.enabled = True
        self.current_track = None
        self.paused = False             # True while the current track is paused, so it can resume where it left off
        self.initialized = False

        self.tracks = {
            "menu": "After The Disaster Pt. 2.mp3",
            "game": "After The Disaster Pt. 6 Loopable.mp3",
            "victory": "A New Page.mp3",
            "defeat": "After The Disaster Pt. 8-Menu Theme.mp3",
        }

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            print("Audio mixer initialized:", pygame.mixer.get_init())

            self.initialized = True
            self.apply_volume()

        except pygame.error as exc:
            print(f"Audio initialization failed: {exc}")

    def apply_volume(self):
        """Apply master volume and individual track multiplier."""

        if not self.initialized:
            return

        if self.current_track == "defeat":
            track_volume = self.defeat_volume

        elif self.current_track == "victory":
            track_volume = self.victory_volume

        elif self.current_track == "game":
            track_volume = self.game_volume

        else:
            track_volume = 1.0

        final_volume = self.volume * track_volume * self.duck_level

        pygame.mixer.music.set_volume(
            max(0.0, min(1.0, final_volume))
        )

    def set_ducking(self, active, deep=False):
        """Smoothly lower the music while `active` and restore it afterwards. Cheap enough to call every frame.
        `deep` (an event popup's sound is playing) lowers it to event_duck_factor instead of duck_factor.
        Every change of target starts a fresh fade from the current level, shaped like a smoothstep (it begins gently, speeds
        up in the middle and settles gently), so the music never drops or jumps at the start of a fade."""
        now = time.monotonic()
        dt = min(now - self._duck_time, 0.1)    # ignore long frame hitches
        self._duck_time = now

        if active:
            goal = self.event_duck_factor if deep else self.duck_factor
        else:
            goal = 1.0

        if goal != self._fade_goal:
            self._fade_goal = goal
            self._fade_from = self.duck_level
            self._fade_elapsed = 0.0
            if goal < self.duck_level:
                self._fade_seconds = self.event_duck_fade_down_seconds if deep else self.duck_fade_down_seconds
            else:
                self._fade_seconds = self.duck_fade_up_seconds

        if self.duck_level == goal:
            return

        self._fade_elapsed += dt
        t = min(1.0, self._fade_elapsed / self._fade_seconds)
        t = t * t * (3.0 - 2.0 * t)
        self.duck_level = goal if t >= 1.0 else self._fade_from + (goal - self._fade_from) * t

        self.apply_volume()

    def play_music(self, situation, loop=None, fade_ms=1500):
        """Play music according to the game situation."""

        if not self.initialized or not self.enabled:
            return False

        filename = self.tracks.get(situation)

        if filename is None:
            return False

        # Avoid restarting the current track. If it is only paused (muted, window lost focus), carry on where it
        # stopped. (pygame's get_busy() is False while paused, which used to make this restart the track.)
        if self.current_track == situation:
            if self.paused:
                self.apply_volume()
                pygame.mixer.music.unpause()
                self.paused = False
                return True
            if pygame.mixer.music.get_busy():
                return True

        path = self.music_dir / filename
        if IS_WEB and path.suffix.lower() == ".mp3":
            path = path.with_suffix(".ogg")   # browsers play .ogg reliably; tools/convert_audio.py makes these

        if not path.is_file():
            print(f"Music file not found: {path}")
            return False

        # All tracks loop automatically by default.
        if loop is None:
            loop = situation in ("menu", "game", "defeat", "victory")

        try:
            # Stop previous music.
            pygame.mixer.music.stop()
            self.paused = False

            # Load new track.
            pygame.mixer.music.load(str(path))

            # Set current situation before applying volume.
            self.current_track = situation
            self.apply_volume()

            # Victory and defeat play immediately.
            if situation in ("victory", "defeat"):
                pygame.mixer.music.play(-1 if loop else 0)

            # Menu and gameplay fade in.
            else:
                pygame.mixer.music.play(
                    -1 if loop else 0,
                    fade_ms=fade_ms
                )

            return True

        except pygame.error as exc:
            print(f"Could not play {filename}: {exc}")
            self.current_track = None
            self.paused = False
            return False

    def stop_music(self):
        """Stop the current music."""

        if self.initialized:
            pygame.mixer.music.stop()

        self.current_track = None
        self.paused = False

    def pause_music(self):
        """Pause the current music (it resumes from the same spot)."""

        if self.initialized and self.current_track is not None:
            pygame.mixer.music.pause()
            self.paused = True

    def resume_music(self):
        """Resume music if audio is enabled."""

        if self.initialized and self.enabled:
            pygame.mixer.music.unpause()
            self.paused = False

    def set_volume(self, volume):
        """Set master volume while preserving individual track multipliers."""

        self.volume = max(0.0, min(1.0, float(volume)))
        self.apply_volume()

    def toggle_music(self):
        """Toggle music on or off."""

        self.enabled = not self.enabled

        if not self.enabled:
            self.pause_music()

        elif self.initialized:
            if self.current_track is None:
                self.play_music("menu")
            else:
                self.apply_volume()
                pygame.mixer.music.unpause()
                self.paused = False

        return self.enabled

    def shutdown(self):
        """Stop playback and release the audio mixer."""

        if self.initialized:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
            self.initialized = False

    def decrease_volume(self):
        """Decrease master music volume by 5%."""
        self.set_volume(self.volume - 0.05)


    def increase_volume(self):
        """Increase master music volume by 5%."""
        self.set_volume(self.volume + 0.05)

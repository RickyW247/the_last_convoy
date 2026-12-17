"""Window focus and key-repeat state of THE LAST CONVOY (no gameplay, input bookkeeping only).

Focus keeps what main.py used to keep in three loose variables:
  held       the keys currently down, to tell a held key's repeats from a fresh press,
  away       the window lost focus or is minimized: the run is paused and the music is off,
  minimized  the window is minimized: the loop idles and draws nothing.

main.py calls, once per event of the loop (after the loading screen's own handling):
  if focus.handle(event, game):
      continue                  # a repeat of a key that must not repeat, or F11 (already handled)
and reads focus.away / focus.minimized where it used to read the variables of the same names.

handle() never swallows the focus or window events themselves: it returns False for them, so the rest of the loop
(and touch.filter, which has already reset its own touch state) still sees them.
"""
import pygame

REPEAT_KEYS = (pygame.K_TAB, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_PAGEUP,
               pygame.K_PAGEDOWN)   # the keys that may repeat (Left / Right also move a vehicle along the convoy)

# Not every pygame / SDL build has all of these; getattr keeps a missing one from matching anything (None never equals an event type).
_FOCUS_LOST = (getattr(pygame, "WINDOWFOCUSLOST", None), getattr(pygame, "WINDOWMINIMIZED", None))
_FOCUS_GAINED = (getattr(pygame, "WINDOWFOCUSGAINED", None), getattr(pygame, "WINDOWRESTORED", None))
_MINIMIZED = getattr(pygame, "WINDOWMINIMIZED", None)
_RESTORED = getattr(pygame, "WINDOWRESTORED", None)


class Focus:
    """Held keys and the away / minimized state of the window."""

    def __init__(self):
        self.held = set()        # keys currently down
        self.away = False        # the window lost focus or is minimized: paused, music off
        self.minimized = False   # minimized: nothing is drawn either

    def handle(self, event, game):
        """Update the state for one event. Returns True when main's loop must skip the event (a repeat of a key that
        must not repeat, or F11, which is handled here), False for everything else, the focus events included."""
        kind = event.type
        if kind == pygame.KEYDOWN:
            repeated = event.key in self.held
            self.held.add(event.key)
            if repeated and event.key not in REPEAT_KEYS:
                return True   # holding ENTER / SPACE / ESC / a letter must not press again and again
            if event.key == pygame.K_F11:
                game.toggle_fullscreen()   # fullscreen on every screen and over every popup
                return True
        elif kind == pygame.KEYUP:
            self.held.discard(event.key)
        elif kind in _FOCUS_LOST:
            self.held.clear()
            if kind == _MINIMIZED:
                self.minimized = True
            if not self.away:
                self.away = True
                game.auto_pause()                  # to the pause menu (during a run)
                game.music_manager.pause_music()   # after auto_pause, which switches to the menu track
        elif kind in _FOCUS_GAINED:
            if kind == _RESTORED:
                self.minimized = False
            if self.away:
                self.away = False
                game.update_music()   # like UNMUTE: the current screen's track, or silence while muted
        return False

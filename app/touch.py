"""Touch input for the browser / phone version of THE LAST CONVOY (no gameplay, input translation only).

A tap on a phone arrives as a left-button MOUSEBUTTONDOWN, and the game acts on button-down. A swipe that starts on a
button would therefore press it. This module sits between pygame.event.get() and the game's event loop and fixes that
for touch events only (a real mouse is never touched):

  * a touch-down is HELD BACK until the finger lifts; if the finger stayed put (a tap) the down event is released then,
    followed by the up event, so the game sees an ordinary click;
  * if the finger moved more than SLOP pixels it is a swipe: the click is dropped and the movement becomes MOUSEWHEEL
    events (finger down = wheel up), so the screens that scroll or page with the wheel (instructions, history, credits,
    vehicles, upgrades, achievements) work by swiping with no change to them;
  * a touch that goes down where `pan(pos)` says (the convoy scene) pans instead: its sideways movement is sent as TOUCHPAN events
    (event.dx = pixels the finger moved, right is positive), so the game can slide the view along with the finger;
  * while the convoy is travelling, keeping a finger down for HOLD_MS is the same as holding SPACE (fast-forward), and
    that long press is not a click.

A touch that goes down on something the game lets be dragged (the `grab` predicate of filter(), used for the convoy name labels) is
NOT held back: its down, motion and up events pass straight through as an ordinary mouse press, drag and release.

A touch in progress is forgotten when the window loses focus, is minimized or hidden, or the pointer leaves it (its
release may never arrive), and holding() never reports a press the system no longer reports. A real mouse on a
touchscreen laptop behaves like a mouse again FINGER_GRACE_MS after the last finger event.

Usage in main.py:  for event in touch.filter(pygame.event.get(), size):   ...   and  touch.holding() for fast-forward.
touch.reset() forgets every touch in progress (call it when the screen or the window mode changes, if wanted).
"""
import pygame

TOUCHPAN = pygame.event.custom_type()   # a finger dragged sideways over a pannable area: event.dx pixels (see filter's `pan`)

SLOP = 14        # pixels a finger may wander and still be a tap
HOLD_MS = 350    # a finger down this long while travelling = fast-forward
FINGER_GRACE_MS = 500   # a mouse event this soon after a finger event is still that finger's emulated mouse event
CHECK_BUTTON_STATE = True   # holding() also requires the left button to still be pressed (False if a platform never reports it)

_state = {"down": None, "start": None, "last_y": 0, "last_x": 0, "pan": False, "acc": 0.0, "dragging": False,
          "since": 0, "long": False, "fingers": set(), "finger_time": -10 ** 9}

# Events after which a finger that is "down" can no longer be trusted: its FINGERUP / MOUSEBUTTONUP may never arrive.
_LOST = tuple(getattr(pygame, name) for name in
              ("WINDOWFOCUSLOST", "WINDOWLEAVE", "WINDOWMINIMIZED", "WINDOWHIDDEN") if hasattr(pygame, name))


def _is_touch(event):
    """True for a mouse event that comes from a finger: flagged as touch, or a finger is down / was a moment ago."""
    if getattr(event, "touch", False):
        return True
    return bool(_state["fingers"]) or pygame.time.get_ticks() - _state["finger_time"] <= FINGER_GRACE_MS


def _step(size):
    """Finger travel (pixels) that equals one wheel notch: a bit under 1/14 of the window height."""
    return max(32, size[1] // 14)


def _reset():
    _state.update(down=None, start=None, acc=0.0, dragging=False, long=False, pan=False)


def reset():
    """Forget every touch in progress (focus lost, window hidden...). The held-back tap is dropped, not released."""
    _reset()
    _state["fingers"].clear()


def filter(events, size, grab=None, pan=None):
    """Translate touch events (see the module docstring); every other event passes through unchanged. `grab(pos)` says whether a
    finger going down at pos starts a drag the game handles itself: that press is passed on at once, not held back.
    `pan(pos)` says whether a finger going down at pos pans (a sideways drag becomes TOUCHPAN events, not wheel notches)."""
    out = []
    step = _step(size)
    for event in events:
        kind = event.type
        if kind in _LOST or (kind == getattr(pygame, "ACTIVEEVENT", None) and not getattr(event, "gain", 1)):
            reset()
            out.append(event)   # the game may want these too
            continue
        if kind in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
            _state["finger_time"] = pygame.time.get_ticks()
            fid = getattr(event, "finger_id", 0)
            if kind == pygame.FINGERDOWN:
                _state["fingers"].add(fid)
            elif kind == pygame.FINGERUP:
                _state["fingers"].discard(fid)
            continue
        if kind == pygame.MOUSEBUTTONDOWN and event.button == 1 and _is_touch(event):
            if grab is not None and grab(event.pos):
                _reset()
                out.append(event)   # with nothing held back, its motion and button-up pass through below as mouse events
                continue
            _state.update(down=event, start=event.pos, last_y=event.pos[1], last_x=event.pos[0], acc=0.0, dragging=False,
                          long=False, since=pygame.time.get_ticks(), pan=bool(pan is not None and pan(event.pos)))
            continue
        # Motion and button-up belong to the touch that is being held back (only a touch sets "down"), so they need no
        # _is_touch check: a real mouse never has "down" set, and a touch whose finger flags expired mid-press still ends cleanly.
        if kind == pygame.MOUSEMOTION and _state["down"] is not None:
            x, y = event.pos
            if not _state["dragging"]:
                sx, sy = _state["start"]
                if (x - sx) ** 2 + (y - sy) ** 2 > SLOP * SLOP:
                    _state["dragging"] = True
                    _state["last_y"] = y   # the slop itself does not scroll
                    _state["last_x"] = x
                continue
            if _state["pan"]:
                dx = x - _state["last_x"]
                _state["last_x"] = x
                if dx:
                    out.append(pygame.event.Event(TOUCHPAN, dx=dx))
                continue
            _state["acc"] += y - _state["last_y"]
            _state["last_y"] = y
            while abs(_state["acc"]) >= step:
                notch = 1 if _state["acc"] > 0 else -1   # finger down = wheel up = previous page / scroll up
                _state["acc"] -= notch * step
                out.append(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=notch, flipped=False, which=0,
                                               precise_x=0.0, precise_y=float(notch)))
            continue
        if kind == pygame.MOUSEBUTTONUP and event.button == 1 and _state["down"] is not None:
            if not _state["dragging"] and not _state["long"]:
                out.append(_state["down"])   # the tap: down, then up, at the place where the finger went down
                out.append(event)
            _reset()
            continue
        out.append(event)
    return out


def holding(on_road=False):
    """True while a finger has been held down on the road long enough to fast-forward. Call once per frame."""
    if _state["down"] is None:
        return False
    # The release can be lost (focus change, finger slid off the canvas): never fast-forward on a press the system no longer reports.
    if not pygame.key.get_focused() or (CHECK_BUTTON_STATE and not pygame.mouse.get_pressed()[0]):
        reset()
        return False
    if not on_road or _state["dragging"]:
        return False
    if _state["long"] or pygame.time.get_ticks() - _state["since"] >= HOLD_MS:
        _state["long"] = True   # from now on the release is not a click
        return True
    return False

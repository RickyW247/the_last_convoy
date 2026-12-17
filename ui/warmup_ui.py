"""Warm-up of the convoy scene's pictures for THE LAST CONVOY. Drawing only (no rules, nothing is drawn here).

Every vehicle picture is built the first time it is drawn: the smooth shrink of its PNG, its upgrade pieces, the turned tyres
of every wheel position, the track shading. That used to happen while the player scrolled the convoy, in the middle of a frame.
This module builds them ahead of time instead, in the idle time of the frames: main() calls warm_convoy() once per frame after
the picture is on screen, with the time that is left of the frame. The work is split into small pieces (one picture each);
the queue stops between two pieces when the time is up and carries on in the next frame. The drawing code is unchanged and
still builds whatever is missing when it is drawn (after a window resize, or when a picture was dropped from its cache), so
the warm-up is only ever an optimisation: if it does nothing, or fails, the game looks and works the same.

The queue starts again whenever what it works for changes: a vehicle recovered, lost or upgraded, another window size or text
size, another scenery. Pictures that are already built are cache hits, so a restart costs very little.

WarmupQueue is plain Python with no pygame import (test_warmup.py runs it without a display); everything that needs the
convoy screen is imported inside the functions that use it.
"""
import sys
import time
from collections import deque


class WarmupQueue:
    """A list of jobs (generators: every `yield` is a point where it may be paused) run one after the other within a time budget."""

    MAX_WARNINGS = 3   # a failing job is dropped and reported this many times, then silently

    def __init__(self):
        self.signature = None   # what the jobs were made for; they are made again when it changes
        self.jobs = deque()
        self.warnings = 0

    def update(self, signature, make_jobs):
        """Start over with `make_jobs()` (an iterable of generators) when `signature` differs from the last call's; otherwise
        keep the queue as it is. Returns True when it started over."""
        if signature == self.signature:
            return False
        self.signature = signature
        self.jobs = deque(make_jobs())
        return True

    def pending(self):
        """How many jobs are not finished yet."""
        return len(self.jobs)

    def run(self, budget_ms, clock=time.perf_counter):
        """Advance the jobs until `budget_ms` milliseconds have passed, but always at least one step when there is work (so the
        queue cannot starve, however short the time). A job that raises is dropped, and the others go on. Returns the number of
        steps taken."""
        if not self.jobs:
            return 0
        deadline = clock() + budget_ms / 1000.0
        steps = 0
        while self.jobs:
            try:
                next(self.jobs[0])
            except StopIteration:
                self.jobs.popleft()
            except Exception as exc:   # a warm-up must never take the game down: the drawing code builds what is missing itself
                self.jobs.popleft()
                if self.warnings < self.MAX_WARNINGS:
                    self.warnings += 1
                    print(f"Warning: convoy warm-up job failed ({type(exc).__name__}: {exc}); skipped.", file=sys.stderr)
            steps += 1
            if clock() >= deadline:
                break
        return steps


_QUEUE = WarmupQueue()


def pending():
    """How many vehicle jobs are still waiting (0 = everything the convoy needs is built); for debugging."""
    return _QUEUE.pending()


def _warm_vehicle(vehicle, scale, index):
    """One job: the pictures of one vehicle (with its trailer and upgrades) at the convoy's `scale`, then its wheels, as
    draw_convoy_vehicles will ask for them. Goes through the drawing code's own functions, so the cache keys are the same."""
    from .convoy_ui import _convoy_layers, _pads
    from .wheels_ui import warm_wheels
    picture, _pieces = _convoy_layers(vehicle, scale, index)   # the smooth shrink of the PNG (and of the upgrade pieces)
    yield
    pad_left, pad_top, pad_right = _pads(vehicle, scale)   # the vehicle itself is smaller than its picture when pieces stick out
    body = (picture.get_width() - pad_left - pad_right, picture.get_height() - pad_top)
    yield from warm_wheels(vehicle.sprite_type, vehicle.trailer, body)


def _make_jobs(game, scene, scenery):
    """One job for each DIFFERENT look in the convoy (two Pickup Trucks share their pictures), in convoy order."""
    from .convoy_ui import _convoy_layout
    from data.upgrade_data import overlays_of
    vehicles = list(game.vehicles)
    _widths, index, scale, _gap, _unit = _convoy_layout(vehicles, scene, scenery)
    seen, jobs = set(), []
    for vehicle in vehicles:
        look = (vehicle.sprite_type, vehicle.trailer, overlays_of(vehicle))
        if look not in seen:
            seen.add(look)
            jobs.append(_warm_vehicle(vehicle, scale, index))
    return jobs


def warm_convoy(game, size, layout, budget_ms):
    """Call once per frame, after the frame is on screen, with `budget_ms` of the frame's idle time: builds the convoy's pictures
    for the window `size` (`layout` = layout.calculate_layout(*size)) a little at a time. Does nothing before a run has started,
    on the title screen, or with no vehicles. Returns the number of steps taken."""
    if not game.started or game.screen == "title" or not game.vehicles:
        return 0
    from textscale import text_scale
    from data.upgrade_data import overlays_of
    from .convoy_scene import game_scenery
    from .convoy_ui import scene_rect
    scene = scene_rect(layout["scene"])   # the rectangle draw_scene draws the convoy in
    scenery = game_scenery(game)
    signature = (size, scenery, text_scale(),
                 tuple((v.sprite_type, v.trailer, overlays_of(v)) for v in game.vehicles))
    _QUEUE.update(signature, lambda: _make_jobs(game, scene, scenery))
    return _QUEUE.run(budget_ms)

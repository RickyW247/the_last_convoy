"""Tests of the convoy warm-up queue (ui/warmup.py WarmupQueue). Run: python -m tests.test_warmup   (from the game folder)

No pygame, display or settings needed: warmup.py is loaded straight from its file (ui/__init__.py would import pygame), and the
queue only runs plain generators. The pictures the real jobs build are checked by playing the game (and tools/check_art_sizes.py).
"""
import importlib.util
import os

_GAME_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # this file lives in tests/
_PATH = os.path.join(_GAME_DIR, "ui", "warmup.py")
_SPEC = importlib.util.spec_from_file_location("warmup_under_test", _PATH)
warmup = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(warmup)
WarmupQueue = warmup.WarmupQueue


class FakeClock:
    """Every reading of the clock is `tick` milliseconds later than the one before."""

    def __init__(self, tick=1.0):
        self.now, self.tick = 0.0, tick / 1000.0

    def __call__(self):
        self.now += self.tick
        return self.now


def counting_job(log, name, steps):
    for i in range(steps):
        log.append((name, i))
        yield


def test_empty_queue_does_nothing():
    queue = WarmupQueue()
    assert queue.run(5) == 0 and queue.pending() == 0


def test_always_takes_at_least_one_step():
    log, queue = [], WarmupQueue()
    queue.update("a", lambda: [counting_job(log, "x", 5)])
    assert queue.run(0, clock=FakeClock(10)) == 1   # a budget of 0 and a slow clock: still one step
    assert log == [("x", 0)]


def test_stops_when_the_budget_is_used():
    log, queue = [], WarmupQueue()
    queue.update("a", lambda: [counting_job(log, "x", 100)])
    steps = queue.run(3, clock=FakeClock(1))   # the clock moves 1 ms a reading: deadline at 1, then 2, 3, 4 ms
    assert steps == 3, steps
    assert len(log) == 3 and queue.pending() == 1


def test_jobs_run_in_order_and_finish_over_several_calls():
    log, queue = [], WarmupQueue()
    queue.update("a", lambda: [counting_job(log, "x", 3), counting_job(log, "y", 2)])
    while queue.pending():
        assert queue.run(2, clock=FakeClock(1)) >= 1
    # a finished generator needs one extra step to report that it is done, so the step counts are not the log's length
    assert log == [("x", 0), ("x", 1), ("x", 2), ("y", 0), ("y", 1)], log


def test_same_signature_keeps_the_queue_and_a_new_one_restarts_it():
    made, log, queue = [], [], WarmupQueue()

    def make():
        made.append(1)
        return [counting_job(log, "x", 4)]

    assert queue.update("a", make) is True
    queue.run(0)
    assert queue.update("a", make) is False and len(made) == 1   # nothing changed: not made again
    assert queue.update("b", make) is True and len(made) == 2    # something changed: the work starts over
    assert queue.pending() == 1


def test_a_failing_job_is_dropped_and_the_others_still_run():
    log, queue = [], WarmupQueue()

    def broken():
        yield
        raise ValueError("boom")

    queue.update("a", lambda: [broken(), counting_job(log, "ok", 2)])
    for _ in range(20):
        if not queue.pending():
            break
        queue.run(5, clock=FakeClock(1))
    assert queue.pending() == 0
    assert log == [("ok", 0), ("ok", 1)], log
    assert queue.warnings == 1


def test_warnings_are_limited():
    queue = WarmupQueue()

    def broken():
        raise RuntimeError("x")
        yield   # pragma: no cover  (makes it a generator)

    queue.update("a", lambda: [broken() for _ in range(10)])
    queue.run(1000, clock=FakeClock(0.001))
    assert queue.pending() == 0 and queue.warnings == WarmupQueue.MAX_WARNINGS


if __name__ == "__main__":
    for name, function in sorted(globals().items()):
        if name.startswith("test_") and callable(function):
            function()
            print("ok", name)
    print("ALL OK")

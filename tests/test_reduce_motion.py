"""Tests of the REDUCE MOTION accessibility option (theme.ACCESS["reduce_motion"], settings_store, the scene's animations).

Run: python -m tests.test_reduce_motion (from the game folder)  (the scene check needs the full UI package and is skipped when it cannot be imported)
"""
import json
import os
import shutil
import tempfile
import unittest

import settings_store
import theme


def _clean_state():
    theme.set_accessibility(high_contrast=False, colorblind=False, reduce_motion=False)


def _with_temp_settings(test):
    """Run `test(folder)` with settings.json pointing into a private temporary folder (the real one is never touched)."""
    folder = tempfile.mkdtemp(prefix="convoy-test-")   # mode 0o700: settings_store trusts it
    old_path, old_legacy = settings_store.SETTINGS_PATH, settings_store.LEGACY_PATH
    settings_store.SETTINGS_PATH, settings_store.LEGACY_PATH = os.path.join(folder, "settings.json"), None
    _clean_state()
    try:
        test(folder)
    finally:
        settings_store.SETTINGS_PATH, settings_store.LEGACY_PATH = old_path, old_legacy
        _clean_state()
        shutil.rmtree(folder, ignore_errors=True)


def test_option_is_off_by_default_and_independent():
    _clean_state()
    assert theme.ACCESS["reduce_motion"] is False
    theme.set_accessibility(reduce_motion=True)
    assert theme.ACCESS == {"high_contrast": False, "colorblind": False, "reduce_motion": True}
    theme.set_accessibility(high_contrast=True)           # None leaves the others as they are
    assert theme.ACCESS["reduce_motion"] is True and theme.ACCESS["high_contrast"] is True
    theme.set_accessibility(high_contrast=False, reduce_motion=False)
    assert theme.ACCESS["reduce_motion"] is False
    _clean_state()


def test_saved_and_restored():
    def check(folder):
        assert settings_store.load()["reduce_motion"] is False   # nothing saved yet
        theme.set_accessibility(reduce_motion=True)
        settings_store.save()
        with open(settings_store.SETTINGS_PATH, encoding="utf-8") as handle:
            assert json.load(handle)["reduce_motion"] is True
        theme.set_accessibility(reduce_motion=False)             # a new start-up: apply_saved brings it back
        settings_store.apply_saved()
        assert theme.ACCESS["reduce_motion"] is True
        settings_store.toggle("reduce_motion")                   # what the settings button calls
        assert theme.ACCESS["reduce_motion"] is False and settings_store.load()["reduce_motion"] is False
        settings_store.toggle("reduce_motion")
        assert theme.ACCESS["reduce_motion"] is True and settings_store.load()["reduce_motion"] is True
    _with_temp_settings(check)


def test_old_and_damaged_files_mean_off():
    def check(folder):
        with open(settings_store.SETTINGS_PATH, "w", encoding="utf-8") as handle:   # a file from before the option existed
            json.dump({"high_contrast": True, "colorblind": False}, handle)
        assert settings_store.load() == {"high_contrast": True, "colorblind": False, "reduce_motion": False}
        for bad in ("yes", 1, [True], None):                     # only a real true counts
            with open(settings_store.SETTINGS_PATH, "w", encoding="utf-8") as handle:
                json.dump({"reduce_motion": bad}, handle)
            assert settings_store.load()["reduce_motion"] is False, bad
    _with_temp_settings(check)


def test_the_scene_stands_still():
    try:
        from ui import convoy_ui as convoy
    except ImportError:
        raise unittest.SkipTest("the UI package cannot be imported here")
    _clean_state()
    try:
        assert any(convoy.vehicle_bounce(ms, n) for ms in range(0, 2000, 10) for n in range(6)), "bounces by default"
        theme.set_accessibility(reduce_motion=True)
        assert all(convoy.vehicle_bounce(ms, n) == 0 for ms in range(0, 2000, 10) for n in range(6))
        assert convoy.animation_time() == 0   # the scroll, zombies, wheels and weather all draw from this clock
        convoy.set_animation_speed(4)         # SPACE held while travelling: still frozen
        try:
            assert convoy.animation_time() == 0
        finally:
            convoy.set_animation_speed(1)
    finally:
        _clean_state()


if __name__ == "__main__":
    tests = [value for key, value in sorted(globals().items()) if key.startswith("test_")]
    skipped = 0
    for test in tests:
        print(test.__name__)
        try:
            test()
        except unittest.SkipTest as skip:
            print(f"  (skipped: {skip})")
            skipped += 1
    print(f"{len(tests) - skipped} reduce-motion tests passed, {skipped} skipped")

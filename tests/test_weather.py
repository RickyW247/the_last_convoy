"""Tests of the weather (game/weather.py rules, config.WEATHER, ui/weather.py drawing).

Run: python -m tests.test_weather (from the game folder)  (the drawing test needs pygame and is skipped without it; the rules need nothing)
"""
import random
import unittest

import config
from game import weather as weather_rules
from game.weather import (DEFAULT_WEATHER, WeatherMixin, next_weather, slowdown_percent, weather_speed,
                          weather_weights)

SCENERIES = ("city", "highway", "desert", "coast")


class FakeGame(WeatherMixin):
    """Just what the weather rules touch, so they run without a map, audio or survivors."""
    def __init__(self, weather="Clear", days=6, scenery="highway"):
        self.weather = weather
        self.journey = {"days": days, "day": 1}
        self._scenery = scenery
        self.said, self.damage = [], []

    def scenery(self):
        return self._scenery

    def say(self, message):
        self.said.append(str(message))

    def damage_vehicles(self, percent, keep_one=False, quiet=False):
        self.damage.append(percent)

    def check_defeat(self):
        pass


def _steady(monkeypatch=None):
    """The weather never changes by itself (so a test sets the weather it wants)."""
    weather_rules.WEATHER_CHANGE_CHANCE = 0.0


def _restore():
    weather_rules.WEATHER_CHANGE_CHANCE = config.WEATHER_CHANGE_CHANCE
    weather_rules.WEATHER_ENABLED = config.WEATHER_ENABLED


def test_table_is_valid():
    assert DEFAULT_WEATHER in config.WEATHER
    for name, spec in config.WEATHER.items():
        assert 0 < spec["speed"] <= 1.0, name
        assert all(w >= 0 for w in spec["weights"].values()), name
        if "damage_chance" in spec:
            low, high = spec["damage_pct"]
            assert 0 < spec["damage_chance"] <= 1 and 1 <= low <= high <= 10, name   # a hit is never huge
            assert spec["speed"] < 1.0, name   # only bad weather hurts
    for scenery in SCENERIES:
        assert weather_weights(scenery), scenery   # every scenery has some weather
        assert DEFAULT_WEATHER in weather_weights(scenery), scenery


def test_weather_fits_the_scenery():
    assert "Sandstorm" not in weather_weights("highway") and "Sandstorm" in weather_weights("desert")
    assert "Snow" not in weather_weights("desert") and "Blizzard" not in weather_weights("coast")
    rng = random.Random(1)
    for scenery in SCENERIES:
        allowed = weather_weights(scenery)
        current = DEFAULT_WEATHER
        for _ in range(500):
            current = next_weather(scenery, current, rng)
            assert current in allowed, (scenery, current)


def test_change_chance_and_force():
    weather_rules.WEATHER_CHANGE_CHANCE = 0.0
    try:
        rng = random.Random(2)
        assert all(next_weather("highway", "Rain", rng) == "Rain" for _ in range(50))   # never changes by itself
        assert "Snow" not in weather_weights("desert")
        assert next_weather("desert", "Snow", rng) in weather_weights("desert")        # but a weather that cannot be here goes
        picks = {next_weather("highway", "Rain", rng, force=True) for _ in range(300)}
        assert len(picks) > 3                                                          # force always re-rolls
        weather_rules.WEATHER_CHANGE_CHANCE = 1.0
        picks = {next_weather("highway", "Rain", rng) for _ in range(300)}
        assert len(picks) > 3
    finally:
        _restore()


def test_speed_and_slowdown():
    assert weather_speed("Clear") == 1.0 and slowdown_percent("Clear") == 0
    assert weather_speed("Heavy Rain") == 0.70 and slowdown_percent("Heavy Rain") == 30
    assert weather_speed("nonsense") == 1.0
    game = FakeGame("Storm")
    assert game.weather_label() == "Storm: speed -40%"
    assert FakeGame("Cloudy").weather_label() == "Cloudy"


def test_bad_weather_adds_days():
    _steady()
    try:
        game = FakeGame("Storm", days=6)   # 0.6 speed: 0.4 of a day lost per day
        for _ in range(5):                 # 5 x 0.4 = 2.0 days lost
            game._weather_day()
        assert game.journey["days"] == 8, game.journey
        assert sum("delays the convoy" in line for line in game.said) == 2
        clear = FakeGame("Clear", days=6)
        for _ in range(20):
            clear._weather_day()
        assert clear.journey["days"] == 6 and clear.damage == [] and clear.said == []
        # a fraction is kept between days (and in saves: it is part of the journey dict)
        rain = FakeGame("Rain", days=6)    # 0.15 a day: the 7th day makes a whole one
        for _ in range(6):
            rain._weather_day()
        assert rain.journey["days"] == 6
        rain._weather_day()
        assert rain.journey["days"] == 7
        old_save = FakeGame("Storm", days=4)   # a journey saved before weather existed has no "delay"
        assert "delay" not in old_save.journey
        old_save._weather_day()
        assert 0.39 < old_save.journey["delay"] < 0.41
    finally:
        _restore()


def test_very_bad_weather_damages_vehicles():
    _steady()
    try:
        random.seed(3)
        for name in ("Storm", "Blizzard", "Sandstorm", "Heatwave"):
            scenery = "desert" if name in ("Sandstorm", "Heatwave") else "highway"
            game = FakeGame(name, days=500, scenery=scenery)
            for _ in range(400):
                game._weather_day()
            spec = config.WEATHER[name]
            low, high = spec["damage_pct"]
            assert game.damage, name
            assert all(low <= d <= high for d in game.damage), name
            share = len(game.damage) / 400
            assert abs(share - spec["damage_chance"]) < 0.1, (name, share)   # about damage_chance of the days
            assert any("took" in line and "damage" in line for line in game.said), name
        for name in ("Clear", "Cloudy", "Rain", "Heavy Rain", "Fog", "Snow"):
            game = FakeGame(name, days=500)
            for _ in range(200):
                game._weather_day()
            assert game.damage == [], name   # ordinary weather never hurts
    finally:
        _restore()


def test_weather_changes_are_announced():
    random.seed(4)
    game = FakeGame("Clear")
    weather_rules.WEATHER_CHANGE_CHANCE = 1.0
    try:
        changed = 0
        for _ in range(100):
            before = game.weather
            if game.update_weather():
                changed += 1
                assert game.weather != before and game.said[-1].startswith("Weather: " + game.weather)
        assert changed > 20
    finally:
        _restore()


def test_weather_switched_off():
    weather_rules.WEATHER_ENABLED = False
    try:
        game = FakeGame("Storm", days=6)
        game._weather_day()
        assert game.weather == "Clear" and game.journey["days"] == 6 and game.damage == []
        assert weather_speed("Storm") == 1.0
    finally:
        _restore()


def test_lightning_is_rare_and_slow():
    try:
        from ui.weather import LIGHTNING_PERIOD_MS, _lightning_alpha
    except ImportError:
        raise unittest.SkipTest("pygame is not installed")
    on = [ms for ms in range(0, 120_000, 10) if _lightning_alpha(ms)]
    assert on and len(on) * 10 < 0.03 * 120_000   # lit for a few percent of the time at most
    starts = [ms for i, ms in enumerate(on) if i == 0 or ms - on[i - 1] > 300]   # the start of each flash (two pulses = one flash)
    assert all(b - a >= 1000 for a, b in zip(starts, starts[1:])), "flashes must be at least a second apart"
    assert LIGHTNING_PERIOD_MS > 1000


def test_every_weather_draws():
    try:
        import pygame
        from ui.weather import EFFECTS, draw_weather_back, draw_weather_front
    except ImportError:
        raise unittest.SkipTest("pygame is not installed")
    assert set(EFFECTS) == set(config.WEATHER), "ui/weather.EFFECTS and config.WEATHER must list the same weather"
    scene = pygame.Rect(10, 10, 600, 180)
    for name in config.WEATHER:
        for now in (0, 777, 4321, 98765):
            surface = pygame.Surface((640, 220))
            surface.fill((40, 120, 60))
            before = pygame.image.tostring(surface, "RGB")
            draw_weather_back(surface, name, scene, now)
            draw_weather_front(surface, name, scene, now)
            after = pygame.image.tostring(surface, "RGB")
            if name == "Clear":
                assert after == before, "clear weather draws nothing"
            else:   # every other weather at least tints the scene
                assert after != before, (name, now)
            corner = surface.get_at((0, 0))[:3]
            assert corner == (40, 120, 60), (name, "drew outside the scene")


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
    print(f"{len(tests) - skipped} weather tests passed, {skipped} skipped")

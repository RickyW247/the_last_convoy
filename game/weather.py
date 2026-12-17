"""Weather of THE LAST CONVOY: random weather on the road that slows the convoy and, when it is very bad, damages the vehicles.

No pygame code (like the rest of game/): ui/weather_ui.py draws it. The numbers are config.WEATHER.

Rules:
- Game.weather is the name of the weather now (a key of config.WEATHER); a fresh run starts "Clear".
- Each travel day the weather may change (config.WEATHER_CHANGE_CHANCE), picked by weight for the scenery the convoy is in
  (a desert has sandstorms and heatwaves, never snow). It does not change on days spent at a stop.
- DIFFICULTY changes only how likely bad weather is (config.DIFFICULTIES "bad_weather" / "severe_weather" scale the weights: Easy
  rarer, Hard commoner and more often severe). Speed, damage_chance and damage_pct are the same on every difficulty.
- SPEED: a weather with speed below 1.0 makes every travel day lose (1 - speed) of a day. When those losses add up to a whole
  day the journey gets one more day (journey["days"] grows, journey["delay"] keeps the fraction), so a trip in a storm takes
  longer: more days of food, water and horde advance. Fuel is paid when setting off and does not change.
- DAMAGE: Storm, Blizzard, Sandstorm and Heatwave may also damage the convoy on a travel day (damage_chance / damage_pct; the damage pool, see Game.damage_vehicles).
- SIDE EFFECTS (v2.40, only on the road; config.WEATHER "ambush_factor" / "survivors_per_water" / "injury_recovery"): Fog and Storm make
  a road ambush more likely, a Heatwave makes one water feed 3 survivors instead of 4, a Blizzard halves injury recovery. The effect
  is read from the weather of the day the convoy is in; at a stop the weather does nothing (as before).
  Two vehicle abilities answer the Heatwave: Cool Treats (Ice Cream Van) makes the convoy immune to its slowdown and damage,
  and the Water Tank (Fire Engine) cancels its extra water use. The Gritter (Road Maintenance Truck) halves the slowdown of Snow,
  Blizzard and Heavy Rain, and Storm Repairs (Utility Service Truck) restores part of the health that weather damage took. An Ambulance's Medical Care
  also cancels the Blizzard's slower injury recovery. The Weather Report (TV Broadcasting Van) lets the map screen show the likely
  weather of a trip before it is started (weather_forecast); it only reads the odds, it never changes the weather. The daily weather change
  happens after that day's upkeep (travel._travel_day), so a new weather's side effects start the next day, except the ambush roll.
"""
import random

from config import (DIFFICULTIES, GRITTER_SLOWDOWN_CUT, GRITTER_WEATHERS, STORM_REPAIRS_RESTORE_FRACTION, SURVIVORS_PER_WATER,
                    WEATHER, WEATHER_CHANGE_CHANCE, WEATHER_ENABLED, WEATHER_REPORT_SHOWN)
from data.map_data import PACIFIC, START, scenery_for
from history_log import compose   # a message that knows its good / bad parts (history_log.Marked)

DEFAULT_WEATHER = "Clear"
HEATWAVE = "Heatwave"

# What is said when the weather hurts the convoy (the number is added). A weather without a line here uses the generic one.
DAMAGE_TEXT = {
    "Storm": "Flooding and flying debris batter the convoy!",
    "Blizzard": "Ice and snowdrifts wreck the road and the vehicles!",
    "Sandstorm": "Sand grinds at engines, glass and paint!",
    "Heatwave": "Engines overheat in the blistering heat!",
}


def difficulty_weight_factor(spec, difficulty):
    """The difficulty's multiplier (config.DIFFICULTIES) for the weight of a weather: "severe_weather" for one that can damage
    the vehicles, "bad_weather" for one that only slows the convoy, 1.0 for good weather or no difficulty."""
    settings = DIFFICULTIES.get(difficulty)
    if not settings:
        return 1.0
    if spec.get("damage_chance"):
        return settings.get("severe_weather", 1.0)
    if spec.get("speed", 1.0) < 1.0:
        return settings.get("bad_weather", 1.0)
    return 1.0


def weather_weights(scenery, difficulty=None):
    """{weather name: weight} of the weather that can happen in this scenery (weights above 0 only). With a `difficulty`
    the weights of bad weather follow it (Easy: rarer, Hard: commoner, severe weather most of all); only the chance changes."""
    out = {}
    for name, spec in WEATHER.items():
        weight = spec.get("weights", {}).get(scenery, 0) * difficulty_weight_factor(spec, difficulty)
        if weight > 0:
            out[name] = weight
    return out


def weather_odds(sceneries, difficulty=None):
    """{weather name: chance} for a day on a road through `sceneries` (a list; each counts equally, so a trip that is half
    desert and half highway mixes both). The chances of one scenery are its weights (weather_weights) shared out to add up
    to 1; they are the long-run odds, because every change picks by weight. Empty when no scenery has any weather."""
    odds = {}
    for scenery in sceneries:
        weights = weather_weights(scenery, difficulty)
        total = sum(weights.values())
        for name, weight in weights.items():
            odds[name] = odds.get(name, 0.0) + weight / total / len(sceneries)
    return odds


def next_weather(scenery, current, rng=random, force=False, difficulty=None):
    """The weather for the next day: `current` stays unless it rolls a change (WEATHER_CHANGE_CHANCE), `force` is set, or
    it cannot happen in this scenery (a snowfall when the road enters the desert). A change picks by weight and may pick the
    same weather again. `difficulty` (a key of config.DIFFICULTIES) shifts the weights towards good or bad weather. `rng` is a
    random module / Random (a test can pass a seeded one)."""
    weights = weather_weights(scenery, difficulty)
    if not weights:
        return DEFAULT_WEATHER
    if not force and current in weights and rng.random() >= WEATHER_CHANGE_CHANCE:
        return current
    names = list(weights)
    return rng.choices(names, [weights[name] for name in names])[0]


def weather_speed(name):
    """The speed multiplier of a weather (1.0 for an unknown one or when weather is switched off)."""
    if not WEATHER_ENABLED:
        return 1.0
    return WEATHER.get(name, {}).get("speed", 1.0)


def slowdown_percent(name):
    """How many percent slower the convoy is in this weather (0 for none)."""
    return round((1.0 - weather_speed(name)) * 100)


class WeatherMixin:
    """Game.weather and the daily weather rules; TravelMixin builds on it (travel.py calls update_weather / _weather_day)."""
    weather = DEFAULT_WEATHER   # class default, so a Game made before weather existed (old tests, a loaded save) is Clear

    def heat_immune(self):
        """True in a Heatwave while an Ice Cream Van (Cool Treats) is in the convoy: no slowdown, no damage."""
        return self.weather == HEATWAVE and self.has_ability("cool_treats")

    def gritter_active(self):
        """True in Snow, Blizzard or Heavy Rain while a Road Maintenance Truck (Gritter) is in the convoy."""
        return self.weather in GRITTER_WEATHERS and self.has_ability("gritter")

    def weather_speed(self):
        """The convoy's speed multiplier from the current weather: Cool Treats removes a Heatwave's slowdown, the Gritter cuts
        the slowdown of snow and heavy rain."""
        if self.heat_immune():
            return 1.0
        speed = weather_speed(self.weather)
        if self.gritter_active():
            speed = 1.0 - (1.0 - speed) * (1.0 - GRITTER_SLOWDOWN_CUT)
        return speed

    def weather_speed_in(self, name):
        """The convoy's speed multiplier in the weather `name` (not necessarily the current one), counting Cool Treats and
        the Gritter like weather_speed() does. Used to forecast a trip."""
        if not WEATHER_ENABLED:
            return 1.0
        if name == HEATWAVE and self.has_ability("cool_treats"):
            return 1.0
        speed = weather_speed(name)
        if name in GRITTER_WEATHERS and self.has_ability("gritter"):
            speed = 1.0 - (1.0 - speed) * (1.0 - GRITTER_SLOWDOWN_CUT)
        return speed

    def expected_trip_days(self, dest, days):
        """The days a trip of `days` clear-weather days to `dest` is expected to take once weather delays are counted.
        Each travel day loses on average L of a day (the long-run weather odds of the trip's sceneries and the
        difficulty, with Cool Treats / the Gritter), and every whole lost day adds a day, so the trip takes about
        days / (1 - L) days. Never less than `days`; this is an estimate, the real weather is still rolled day by day.
        The journey itself still uses the clear-weather `days` (the delay is added as it happens, _weather_day).
        Only a convoy with the Weather Report (TV Broadcasting Van) gets this estimate; without it the plain clear-weather
        `days` are returned, so every forecast, warning and label that uses it stays optimistic."""
        if not WEATHER_ENABLED or days <= 0 or not self.has_ability("weather_report"):
            return days
        odds = weather_odds(self.trip_sceneries(dest), self.difficulty)
        if not odds:
            return days
        loss = sum(share * (1.0 - self.weather_speed_in(name)) for name, share in odds.items())
        if loss <= 0:
            return days
        loss = min(loss, 0.9)
        return max(days, int(days / (1.0 - loss) + 0.5))

    def slowdown_pct(self):
        """How many percent slower the convoy is now (0 for none), counting Cool Treats and the Gritter."""
        return round((1.0 - self.weather_speed()) * 100)

    def _road_weather_spec(self):
        """config.WEATHER's entry for the weather now, but only while on the road and with weather switched on (else {})."""
        if not WEATHER_ENABLED or not getattr(self, "journey", None):
            return {}
        return WEATHER.get(self.weather, {})

    def weather_ambush_factor(self):
        """Multiplier on the chance of a road ambush today (Fog, Storm: poor visibility); 1.0 otherwise."""
        return self._road_weather_spec().get("ambush_factor", 1.0)

    def survivors_per_water(self):
        """How many survivors one water feeds per day: SURVIVORS_PER_WATER, fewer in a Heatwave (so more water is used),
        unless a Fire Engine's Water Tank is in the convoy."""
        if self.has_ability("water_tank"):
            return SURVIVORS_PER_WATER
        return self._road_weather_spec().get("survivors_per_water", SURVIVORS_PER_WATER)

    def weather_injury_recovery_factor(self):
        """Multiplier on the daily chance injured survivors recover (Blizzard: slower); 1.0 otherwise, and always 1.0 with an
        Ambulance (Medical Care) in the convoy."""
        if self.has_ability("medical_care"):
            return 1.0
        return self._road_weather_spec().get("injury_recovery", 1.0)

    def trip_sceneries(self, dest):
        """The sceneries a trip from the convoy's stop to `dest` drives through, as scenery() would show them: the coast for a
        trip to the Pacific Coast, the city when leaving the Starting Highway, else the first half of the trip has the
        scenery of the stop the convoy is at and the second half that of the destination."""
        if dest == PACIFIC:
            return ["coast"]
        if self.position == START:
            return ["city"]
        return [scenery_for(self.position), scenery_for(dest)]

    def weather_forecast(self, dest=None):
        """Weather Report (TV Broadcasting Van): the likely weather of a trip to `dest` (default: the selected stop), or None
        without the van (or with weather switched off). Returns {"likely": [(weather, percent), ...] the
        WEATHER_REPORT_SHOWN most likely, most likely first, "severe": percent of days with weather that can damage the
        vehicles}. These are odds for the trip's scenery and difficulty, not a promise: the actual weather is still rolled
        day by day."""
        if not WEATHER_ENABLED or not self.has_ability("weather_report"):
            return None
        dest = self.selected if dest is None else dest
        odds = weather_odds(self.trip_sceneries(dest), self.difficulty)
        if not odds:
            return None
        ranked = sorted(odds.items(), key=lambda item: -item[1])[:WEATHER_REPORT_SHOWN]
        severe = sum(share for name, share in odds.items() if WEATHER.get(name, {}).get("damage_chance"))
        return {"likely": [(name, round(share * 100)) for name, share in ranked], "severe": round(severe * 100)}

    def weather_label(self):
        """The weather in words for the screen: "Heavy Rain: speed -30%", or "Cloudy" when it has no effect."""
        pct = self.slowdown_pct()
        return f"{self.weather}: speed -{pct}%" if pct else self.weather

    def update_weather(self, force=False):
        """Let the weather change (or not) for the scenery the convoy is in, and say so when it did. Returns True when it
        changed. With WEATHER_ENABLED off the weather stays Clear."""
        old = self.weather
        if not WEATHER_ENABLED:
            self.weather = DEFAULT_WEATHER
            return False
        self.weather = next_weather(self.scenery(), old, force=force, difficulty=self.difficulty)
        if self.weather == old:
            return False
        pct = self.slowdown_pct()
        tone = "bad" if pct else ("good" if self.weather == DEFAULT_WEATHER else None)
        parts = ["Weather: ", (self.weather, tone) if tone else self.weather, "."]
        if pct:
            parts += [" ", (f"The convoy is {pct}% slower.", "bad")]
            if self.gritter_active():
                parts += [" ", ("The Gritter keeps the road clearer.", "good")]
        if self.weather == HEATWAVE:
            if self.heat_immune():
                parts += [" ", ("Cool Treats keeps the convoy moving and the vehicles cool.", "good")]
            if self.has_ability("water_tank"):
                parts += [" ", ("The Water Tank keeps everyone from getting thirstier.", "good")]
            else:
                parts += [" ", (WEATHER[HEATWAVE]["note"], "bad")]
        else:
            spec = WEATHER.get(self.weather, {})
            note = spec.get("note")
            if "injury_recovery" in spec and self.has_ability("medical_care"):
                parts += [" ", ("Medical Care keeps the injured recovering despite the cold.", "good")]
            elif note:
                parts += [" ", (note, "bad")]
        self.say(compose(*parts))
        return True

    def _weather_day(self):
        """One travel day of weather (travel._travel_day calls it first): the weather may change, the day may be lost to it,
        and very bad weather may damage the convoy (random vehicles)."""
        journey = self.journey
        self.update_weather()
        if not WEATHER_ENABLED or not journey:
            return
        lost = 1.0 - self.weather_speed()
        if lost > 0:
            journey["delay"] = journey.get("delay", 0.0) + lost
            while journey["delay"] >= 1.0 - 1e-9:   # (the epsilon keeps 0.85 x 20 days from dropping a day to rounding)
                journey["delay"] -= 1.0
                journey["days"] += 1
                self.say(compose((f"{self.weather} delays the convoy by a day.", "bad")))
        spec = WEATHER.get(self.weather, {})
        if spec.get("damage_chance") and not self.heat_immune() and random.random() < spec["damage_chance"]:
            pct = random.randint(*spec["damage_pct"])
            text = DAMAGE_TEXT.get(self.weather, f"The {self.weather.lower()} hits the convoy!")
            self.say(compose(f"{text} ", (f"The convoy took {pct}% damage.", "bad")))
            before = {id(vehicle): vehicle.health for vehicle in self.vehicles}
            self.damage_vehicles(pct)   # wrecks are logged and removed there
            self._storm_repairs(before)
            self.check_defeat()

    def _storm_repairs(self, before):
        """Storm Repairs (Utility Service Truck): give back part of the health the weather just took. `before` maps id(vehicle)
        to its health before the damage; a vehicle that was wrecked is no longer in the convoy and is not restored."""
        if not self.has_ability("storm_repairs"):
            return
        restored = 0
        for vehicle in self.vehicles:
            lost = before.get(id(vehicle), vehicle.health) - vehicle.health
            if lost <= 0:
                continue
            back = min(lost, max(1, int(lost * STORM_REPAIRS_RESTORE_FRACTION + 0.5)))
            vehicle.health += back
            restored += back
        if restored:
            self.say(compose("Storm Repairs patched the convoy up: ", (f"{restored} health restored", "good"), "."))

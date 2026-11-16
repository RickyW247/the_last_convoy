"""Weighted random event selection and event lifecycle management."""
import math
import random
from .history_log import with_notes
from config import SPECIAL_EVENTS_GROUP, scraps
from .event_data import BERTH_PRICES, EVENTS
from .effect_handler import (affordable_flags, ambush_scaled, apply_effects, command_adjusted, discounted_scrap, event_available,
                             fitted_effects, obstacle_adjusted, roll_choice, vehicle_fallback)


def snapshot(game):
    """The numbers an event choice can change, taken before and after it is applied."""
    return {"fuel": game.fuel, "food": game.food, "water": game.water, "scrap": game.scrap,
            "survivors": game.survivors, "injured": game.injured_count(), "vehicles": len(game.vehicles),
            "health": game.convoy_health_pct(), "horde": game.horde, "day": game.day, "berths": getattr(game, "berths", lambda: 0)()}


def changes(before, game):
    """What changed since `before`, as [(text, is_good)] lines for the result screen."""
    now = snapshot(game)
    lines = []
    for key, label, unit in (("fuel", "Fuel", ""), ("food", "Food", ""), ("water", "Water", ""),
                             ("scrap", "Scrap", ""), ("survivors", "Survivors", ""), ("injured", "Injured", ""),
                             ("vehicles", "Vehicles", ""), ("health", "Convoy health", "%"),
                             ("horde", "Horde gap", " km"), ("berths", "Ship berths", "")):
        delta = now[key] - before[key]
        if delta:
            good = delta < 0 if key == "injured" else delta > 0   # more injured survivors is bad news
            lines.append((f"{label} {delta:+d}{unit}", good))
    if now["day"] != before["day"]:
        lines.append((f"{now['day'] - before['day']} day(s) pass", False))
    return lines



# ---------------------------------------------------------------------------
# The harbour master's quota (evac_quota -> evac_berths): the choices of the second stage are built from the live game,
# so the number of berths on offer follows the survivors in the convoy and what the convoy can pay (BERTH_PRICES).
# ---------------------------------------------------------------------------
def berth_numbers(game):
    """(berths the ship has for the convoy, survivors who would still be left on the quay)."""
    berths = getattr(game, "berths", None)
    have = berths() if callable(berths) else 0
    return have, max(0, game.survivors - have)


def berth_status(game):
    """One plain sentence about the berths, shown under the event text so the player knows whether to buy any."""
    have, short = berth_numbers(game)
    if short == 0:
        return f"The ship has {have} berths and your convoy has {game.survivors} survivors: everyone already has a place."
    return (f"The ship has {have} berths for your {game.survivors} survivors: {short} would be left on the quay "
            f"unless you buy {short} more.")


def berth_cost(method, units):
    """What `units` purchases cost with a method: the resources, damage %, injuries, vehicles and horde gap km (all
    rounded up whole numbers). A unit is one berth, or one vehicle for the "vehicle" method."""
    price = BERTH_PRICES[method]
    if method == "resource":
        return {"food": math.ceil(price["food"] * units), "water": math.ceil(price["water"] * units),
                "scrap": math.ceil(price["scrap"] * units), "gap": math.ceil(price["horde"] * units)}
    if method == "health":
        return {"damage": price["damage_pct"] * units, "injuries": price["injuries"] * units,
                "gap": price["horde"] * units}
    return {"vehicles": units, "gap": price["horde"] * units}


def berth_requires(method, units):
    """The "requires" that locks a purchase the convoy cannot pay (the popup then says what is missing)."""
    cost = berth_cost(method, units)
    if method == "resource":
        return {"food_at_least": cost["food"], "water_at_least": cost["water"], "scrap_at_least": cost["scrap"]}
    if method == "health":
        return {"health_at_least": cost["damage"] + BERTH_PRICES["health"]["keep_health"]}
    return {"vehicles_at_least": units + 1}   # the last vehicle is never given up


def _price_text(method):
    price = BERTH_PRICES[method]
    if method == "resource":
        return f"{price['food']:g} food, {price['water']:g} water, {scraps(price['scrap'])}"
    if method == "health":
        return f"{price['damage_pct']}% damage, {price['injuries']} injured"
    return f"{price['berths_each']} berths each"


def _steps(total, shown=5):
    """Which purchase sizes to offer for `total` units: all of them when few, otherwise evenly spread and always ending
    at `total` (enough for everybody)."""
    if total <= shown:
        return list(range(1, total + 1))
    return sorted({max(1, round(total * i / shown)) for i in range(1, shown + 1)})


def berth_offers(game, method):
    """The choices of evac_berths: keep what you have, or buy more with `method`. The biggest offer is always enough for
    every survivor; the ones the convoy cannot pay stay in the list, locked, so the player sees what everyone would cost."""
    have, short = berth_numbers(game)
    keep = {"label": "Keep the places you have", "outcome": "You ask for nothing more and take the places you have.",
            "effects": []}
    if short == 0 or method not in BERTH_PRICES:
        return [keep]
    per_unit = BERTH_PRICES["vehicle"]["berths_each"] if method == "vehicle" else 1
    offers = [keep]
    for units in _steps(math.ceil(short / per_unit)):
        berths, cost = units * per_unit, berth_cost(method, units)
        everyone = berths >= short
        noun = "berth" if berths == 1 else "berths"
        if method == "resource":
            label = f"Buy {berths} {noun}: {cost['food']} food, {cost['water']} water, {scraps(cost['scrap'])}"
            outcome = f"The harbour master takes the supplies and crosses {berths} more names onto his list."
            effects = [{"type": "resource", "resource": "food", "amount": -cost["food"]},
                       {"type": "resource", "resource": "water", "amount": -cost["water"]},
                       {"type": "resource", "resource": "scrap", "amount": -cost["scrap"]}]
        elif method == "health":
            label = f"Buy {berths} {noun}: {cost['damage']}% vehicle damage, {cost['injuries']} injured"
            outcome = (f"Your crews clear the lower deck and the ramp of the infected, taking knocks as they go. "
                       f"The harbour master grudgingly finds room for {berths} more.")
            effects = [{"type": "vehicle_damage_pct", "amount": cost["damage"], "defense": True},
                       {"type": "injury", "amount": cost["injuries"], "defense": True}]
        else:
            label = f"Buy {berths} {noun}: hand over {units} vehicle{'s' if units != 1 else ''}"
            outcome = (f"The harbour master takes the keys of your most battered vehicle{'s' if units != 1 else ''}"
                       f" and finds room for {berths} more people. Anyone who lost a seat with them may be lost too.")
            effects = [{"type": "vehicle_loss"} for _ in range(units)]
        offer = {"label": ("All aboard! " if everyone else "") + label, "outcome": outcome,
                 "effects": effects + [{"type": "berths", "amount": berths}, {"type": "horde_gap", "amount": -cost["gap"]}],
                 "requires": berth_requires(method, units)}
        if method == "resource":
            offer["payment"] = True
        offers.append(offer)
    return offers


def prepared_event(game, event, method=None):
    """The event as the player sees it. Stage events of the quota get live berth numbers (and, in stage 1, the price of
    each method; a method the convoy cannot pay even one berth with is locked); every other event is returned as is.
    The data in EVENTS is never changed: this is a copy."""
    stage = event.get("stage")
    if stage == "berth_method":
        _, short = berth_numbers(game)
        shown = dict(event, description=f"{event['description']} {berth_status(game)}")
        if short == 0:
            shown["choices"] = [dict(c, label="Board with the places you have") for c in event["choices"]
                                if "next_event" not in c]
            return shown
        choices = []
        for choice in event["choices"]:
            if "next_event" in choice:
                method_key = choice["method"]
                unit = 1
                choice = dict(choice, label=f"{choice['label']} ({_price_text(method_key)})",
                              requires=berth_requires(method_key, unit))
            choices.append(choice)
        shown["choices"] = choices
        return shown
    if stage == "berth_count":
        have, short = berth_numbers(game)
        text = f"{event['description']} {berth_status(game)} {event.get('hint', '')}".strip()
        return dict(event, description=text, choices=berth_offers(game, method))
    return event


class EventManager:
    def __init__(self):
        self.current_event = None
        self.last_event_ids = []
        # What the last choice did, kept until the player dismisses the result screen:
        # {"title", "choice", "outcome", "changes"} or None.
        self.result = None
        self.last_failed = False   # True when the last risky choice failed its roll (see effect_handler.roll_choice)
        self.berth_method = None   # how the player chose to pay in the first stage of the harbour master's quota

    @property
    def active(self):
        return self.current_event is not None

    def start_for_arrival(self, game, trigger=None):
        """Select a weighted event; avoid immediate repeats. `trigger` picks the pool: None is the ordinary travel
        events, "ambush" the events of a road ambush (events carry "trigger": "ambush"). Returns the event or None."""
        if self.active or not EVENTS or game.status != "playing":
            return None
        # Only events that fit the situation (their "requires") and that the convoy can act on (at least one choice it
        # can pay for / is allowed to pick).
        candidates = [event for event in EVENTS
                      if event.get("weight", 1) > 0 and event.get("trigger") == trigger
                      and event_available(game, event) and not game.settlement_refuses(event)]
        if not candidates:
            return None
        fresh = [event for event in candidates if event.get("id") not in self.last_event_ids]
        pool = fresh or candidates
        special_factor = game.special_event_factor()   # Sightseers (the Tourist Bus): special survivors turn up more often
        weights = [event.get("weight", 1) * (special_factor if event.get("group") == SPECIAL_EVENTS_GROUP else 1)
                   for event in pool]
        selected = random.choices(pool, weights=weights, k=1)[0]
        self.current_event = selected
        self.last_event_ids.append(selected.get("id"))
        self.last_event_ids = self.last_event_ids[-2:]
        game.say(f"Road ambush: {selected['title']}." if trigger == "ambush"
                 else f"Unexpected situation: {selected['title']}.")
        return selected

    def start_event(self, game, event_id, announce="Evacuation"):
        """Open one particular event by its id (the scripted events of the Pacific evacuation, evacuation.py). Returns
        the event, or None when one is open already, the run is over or the id is unknown."""
        if self.active or game.status != "playing":
            return None
        event = next((e for e in EVENTS if e.get("id") == event_id), None)
        if event is None:
            return None
        self.berth_method = None
        self.current_event = prepared_event(game, event)   # the quota shows the live berth numbers
        game.say(f"{announce}: {event['title']}.")
        return self.current_event

    def advance_stage(self, game, choice):
        """A choice with "next_event" does not end the event: it opens that event as its next stage (the harbour master's
        quota, first how to pay, then how many berths). Nothing is applied and no result screen opens in between, so
        current_event is never empty and the popup simply shows the next stage. Returns a short line, or None when the
        next event does not exist (the choice is then resolved like any other)."""
        following = next((e for e in EVENTS if e.get("id") == choice.get("next_event")), None)
        if following is None:
            return None
        self.berth_method = choice.get("method")
        self.current_event = prepared_event(game, following, self.berth_method)
        return f"{self.current_event['title']}: choose how many."

    def can_choose(self, game, choice_index):
        """True if the open event has this choice and the convoy can pay for it (effect_handler.affordable_flags).
        The popup greys out the others; resolve_choice refuses them too, so no key or click can get one through."""
        if not self.active:
            return False
        choices = self.current_event.get("choices", [])
        if not isinstance(choice_index, int) or not 0 <= choice_index < len(choices):
            return False
        return affordable_flags(game, choices)[choice_index]

    def resolve_choice(self, game, choice_index):
        if not self.can_choose(game, choice_index):
            return None
        choices = self.current_event.get("choices", [])
        if "next_event" in choices[choice_index]:
            staged = self.advance_stage(game, choices[choice_index])
            if staged is not None:
                return staged
        choice, self.last_failed = roll_choice(game, choices[choice_index])   # risky choices can go wrong
        before = snapshot(game)
        no_car = vehicle_fallback(game, choice)   # the people come without their vehicle: the convoy owns it already
        effects, fit_note = fitted_effects(game, choice)   # a rescue that does not fit costs only what actually came
        effects = ambush_scaled(game, self.current_event, effects)   # road-ambush losses follow the difficulty
        effects, obstacle_note = obstacle_adjusted(game, choice, effects, self.last_failed)   # construction vehicles' abilities
        if obstacle_note:
            fit_note = (fit_note + " " + obstacle_note).strip()
        effects, scrap_note = discounted_scrap(game, choice, effects)   # High Roller (Limousine)
        if scrap_note:
            fit_note = (fit_note + " " + scrap_note).strip()
        effects, command_note = command_adjusted(game, effects)   # Tactical Command (Mobile Command Vehicle)
        if command_note:
            fit_note = (fit_note + " " + command_note).strip()
        effects, background_note = game.adjust_event_effects(self.current_event, effects)   # Emergency Response (Police)
        if background_note:
            fit_note = (fit_note + " " + background_note).strip()
        notes = apply_effects(game, effects)
        outcome = (choice.get("outcome_no_vehicle") if no_car else None) or choice.get("outcome", "The convoy moves on.")
        if fit_note:
            outcome += " " + fit_note
        self.show_result(self.current_event.get("title", "Event"), choice.get("label", ""),
                         outcome,                     # the result screen lists the changes separately
                         changes(before, game))
        if notes:
            outcome = with_notes(outcome, notes)   # the event log keeps the short notes, with which of them are good / bad
        self.current_event = None
        self.berth_method = None
        return outcome

    def show_result(self, title, choice, outcome, change_lines):
        """Open the result popup. Used by event choices and by scavenging, so both end in the same screen.
        `choice` may be "" (no "You chose" line); `change_lines` is [(text, is_good)] (see changes())."""
        self.result = {"title": title, "choice": choice, "outcome": outcome, "changes": change_lines}

    def clear_result(self):
        self.result = None

"""Weighted random event selection and event lifecycle management."""
import math
import random
from history_log import with_notes
from config import SPECIAL_EVENTS_GROUP, scraps
from .event_data import BERTH_PRICES, EVENTS
from .effect_handler import (affordable_flags, ambush_scaled, apply_effects, command_adjusted, defended_loss, discounted_scrap,
                             event_available, fitted_effects, obstacle_adjusted, requirements_met, rocket_crew_aboard, roll_choice,
                             vehicle_fallback)
from .survivor_priority import PRIORITY_MODES


def snapshot(game):
    """The numbers an event choice can change, taken before and after it is applied."""
    return {"fuel": game.fuel, "food": game.food, "water": game.water, "scrap": game.scrap,
            "survivors": game.survivors, "injured": game.injured_count(), "vehicles": len(game.vehicles),
            "health": game.convoy_health_pct(), "horde": game.horde, "day": game.day, "berths": getattr(game, "berths", lambda: 0)(),
            "journey_days": (getattr(game, "journey", None) or {}).get("days", 0),
            "priority": getattr(game.survivor_manager, "priority", None),
            "launched": getattr(game, "survivors_launched", 0)}


def changes(before, game):
    """What changed since `before`, as [(text, is_good)] lines for the result screen."""
    now = snapshot(game)
    lines = []
    for key, label, unit in (("fuel", "Fuel", ""), ("food", "Food", ""), ("water", "Water", ""),
                             ("scrap", "Scrap", ""), ("survivors", "Survivors", ""), ("injured", "Injured", ""),
                             ("vehicles", "Vehicles", ""), ("health", "Convoy health", "%"),
                             ("horde", "Horde gap", " km"), ("berths", "Ship berths", "")):
        delta = now[key] - before[key]
        if key == "survivors":
            delta += now["launched"] - before["launched"]   # someone who lifted off by rocket escaped: not a "-1" loss
        if delta:
            good = delta < 0 if key == "injured" else delta > 0   # more injured survivors is bad news
            lines.append((f"{label} {delta:+d}{unit}", good))
    if now["launched"] > before["launched"]:   # people who lifted off by rocket (the survivors line above hides them)
        lines.append((f"Escaped by rocket {now['launched'] - before['launched']:+d}", True))
    if now["day"] != before["day"]:
        lines.append((f"{now['day'] - before['day']} day(s) pass", False))
    if now["journey_days"] > before["journey_days"] and before["journey_days"]:   # a detour / delay lengthened the trip
        lines.append((f"Journey +{now['journey_days'] - before['journey_days']} day(s)", False))
    if now["journey_days"] < before["journey_days"] and now["journey_days"]:   # a short cut shortened the trip
        lines.append((f"Journey -{before['journey_days'] - now['journey_days']} day(s)", True))
    if now["priority"] != before["priority"] and now["priority"] in PRIORITY_MODES:   # the survivor priority mode was set
        lines.append((f"Survivor priority: {PRIORITY_MODES[now['priority']]}", True))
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


def berth_damage(game, damage):
    """The vehicle damage % a health purchase of `damage` % really costs: the same number the vehicle_damage_pct effect
    applies (the convoy's defense cuts it, never below 1%). Without a game the raw number is returned."""
    if game is None or damage <= 0:
        return damage
    return max(1, defended_loss(game, damage, {"defense": True}))


def berth_requires(method, units, game=None):
    """The "requires" that locks a purchase the convoy cannot pay (the popup then says what is missing). Scrap is
    checked after the High Roller discount, the same discount the purchase is charged with."""
    cost = berth_cost(method, units)
    if method == "resource":
        cut = game.high_roller_discount() if game is not None and hasattr(game, "high_roller_discount") else 0
        return {"food_at_least": cost["food"], "water_at_least": cost["water"],
                "scrap_at_least": max(0, cost["scrap"] - cut)}
    if method == "health":
        # The damage is paid after the convoy's defense, so that (not the raw price) must leave `keep_health` % standing.
        return {"health_at_least": berth_damage(game, cost["damage"]) + BERTH_PRICES["health"]["keep_health"]}
    return {"vehicles_at_least": units + 1}   # the last vehicle is never given up


def max_berths(game, method):
    """The most berths the convoy can buy with `method` right now: the biggest purchase (never more than it takes to seat
    everybody) whose lock, berth_requires, is open. 0 when even the smallest one is locked. A vehicle purchase counts
    the berths of the vehicles handed over, so it can be more than the survivors still left on the quay."""
    _, short = berth_numbers(game)
    per_unit = BERTH_PRICES["vehicle"]["berths_each"] if method == "vehicle" else 1
    best = 0
    for units in range(1, math.ceil(short / per_unit) + 1):
        if not requirements_met(game, berth_requires(method, units, game)):
            break   # every bigger purchase costs more, so it is locked too
        best = units
    return best * per_unit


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
            label = f"Buy {berths} {noun}: {berth_damage(game, cost['damage'])}% vehicle damage, {cost['injuries']} injured"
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
                 "requires": berth_requires(method, units, game)}
        if method == "resource":
            offer["payment"] = True
        offers.append(offer)
    return offers


# ---------------------------------------------------------------------------
# Rocket Man (mission_data.py "rocket_man"): the two events of the Launch Pad stage (at the pad, a spur west of City 4) that depend on WHO FLIES.
#
# rocket_loading     the player chooses the load: Elon alone (1 person), Elon and his engineers (4), or Elon, his engineers and
#                    more survivors (8). The engineers are special survivors (survivor_data "rocket_crew") and only fill their
#                    seats when they are in the convoy; otherwise ordinary survivors take them, so a load is always the same
#                    number of people (effect_handler.rocket_manifest). Each choice carries a "mission_flag" (ROCKET_LOADS),
#                    which the mission manager remembers.
# rocket_launch_pad  reads that flag. The heavier the load, the lower the chance that the launch works (ROCKET_ODDS), and a
#                    failed launch costs everybody aboard. When it flies, everybody aboard escapes (effect "rocket_load", see
#                    effect_handler.launch_group): they leave the convoy for good and count as escaped, not lost.
#
# Both events are templates in mission_event_data.py (they carry "dynamic": ROCKET_LOADING / ROCKET_LAUNCH); prepared_event
# passes them to ROCKET_EVENTS below, which returns a COPY with the live labels, odds and effects. The data in EVENTS is never
# changed. Without a remembered load (an old save, a mission restarted halfway) the launch is Elon alone.
# ---------------------------------------------------------------------------
ROCKET_LOADING = "rocket_loading"
ROCKET_LAUNCH = "rocket_launch"
ROCKET_MISSION_ID = "rocket_man"
ROCKET_ELON = "elon_musk"

# "mission_flag" of a loading choice -> how many people fly, Elon included.
ROCKET_LOADS = {"rocket_load_1": 1, "rocket_load_4": 4, "rocket_load_8": 8}

# People aboard -> the chance each way of launching works.
#   "careful": "Do the checks properly" (None: it always works, as it did before the passengers existed)
#   "risky":   base chance of "Skip the tests and trust Elon" (the event's chance_bonus still adds to it)
ROCKET_ODDS = {
    1: {"careful": None, "risky": 0.55},
    4: {"careful": 0.90, "risky": 0.45},
    8: {"careful": 0.75, "risky": 0.30},
}


def rocket_people(game):
    """How many people the player put on the rocket (the biggest load whose flag is set), 1 when none was chosen."""
    manager = getattr(game, "mission_manager", None)
    if manager is None:
        return 1
    return max([people for flag, people in ROCKET_LOADS.items() if manager.has_flag(ROCKET_MISSION_ID, flag)] or [1])


def _join_phrases(items):
    """["a", "b", "c"] -> "a, b and c"."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _count_noun(number, noun):
    return f"{number} {noun}{'' if number == 1 else 's'}"


def _rocket_parts(engineers, ordinary):
    """The passengers besides Elon, as phrases: ["his 3 engineers", "4 survivors"]."""
    parts = []
    if engineers:
        parts.append(f"his {_count_noun(engineers, 'engineer')}")
    if ordinary:
        parts.append(_count_noun(ordinary, "survivor"))
    return parts


def _rocket_others(engineers, ordinary):
    """The passengers besides Elon: "his 3 engineers and 4 survivors" (empty when Elon flies alone)."""
    parts = _rocket_parts(engineers, ordinary)
    return _join_phrases(parts) if parts else ""


def rocket_party_text(engineers, ordinary):
    """Everybody aboard, Elon first: "Elon, his 3 engineers and 4 survivors"."""
    return _join_phrases(["Elon"] + _rocket_parts(engineers, ordinary))


def _rocket_nominal(game, people):
    """(engineers, ordinary survivors) a load of `people` is made of right now, whether or not the convoy has the
    survivors for it (the loading event locks a load it cannot fill, but still shows what it would take)."""
    others = max(0, people - 1)
    engineers = min(len(rocket_crew_aboard(game)), others)
    return engineers, others - engineers


# ---------------------------------------------------------------------------------------------------------------------
# rocket_loading: who flies?
# ---------------------------------------------------------------------------------------------------------------------
def rocket_crew_status(game):
    """One sentence under the event text: are Elon's engineers in the convoy?"""
    aboard = len(rocket_crew_aboard(game))
    if aboard >= 3:
        return "Elon's three engineers are in your convoy and want a seat."
    if aboard:
        return f"Only {_count_noun(aboard, 'engineer')} of Elon's crew {'is' if aboard == 1 else 'are'} still with you: ordinary survivors would take the other seats."
    return "Elon's engineers are not with you: ordinary survivors would take their seats."


def rocket_loading_event(game, event):
    """rocket_loading with the live label of each load, and the survivors each one needs (at least one person stays behind)."""
    choices = []
    for choice in event["choices"]:
        people = ROCKET_LOADS.get(choice.get("mission_flag"))
        if people is None:
            choices.append(choice)   # "Not yet"
            continue
        engineers, ordinary = _rocket_nominal(game, people)
        party = rocket_party_text(engineers, ordinary)
        if people == 1:
            label = "Elon alone (1 person)"
            outcome = ("Elon straps in alone and says something about 'just me and the rocket'. Everybody else stays in "
                       "the convoy. It is the lightest load, and the safest.")
        else:
            label = f"{party} ({people} people)"
            outcome = (f"{party} will fly. They leave the convoy for good when the engines light: they escape, they are not "
                       "lost, but every extra passenger makes the launch harder.")
        choices.append(dict(choice, label=label, outcome=outcome, requires={"survivors_at_least": people + 1}))
    return dict(event, description=f"{event['description']} {rocket_crew_status(game)}", choices=choices)


# ---------------------------------------------------------------------------------------------------------------------
# rocket_launch_pad: the launch itself
# ---------------------------------------------------------------------------------------------------------------------
def _rocket_blast_effects(people):
    """What a failed launch does besides the people it kills: the convoy is knocked flat."""
    if people == 1:
        lost = [{"type": "survivors", "amount": -1, "defense": True}]   # nobody is aboard: someone is hit on the ground
    else:
        lost = [{"type": "rocket_load", "key": ROCKET_ELON, "people": people, "fate": "lost"}]   # everybody aboard but Elon
    return lost + [
        {"type": "injury", "amount": 3, "defense": True},
        {"type": "vehicle_damage_pct", "amount": 10, "defense": True},
        {"type": "horde_gap", "amount": -14},
    ]


def _rocket_careful(choice, people, engineers, ordinary, odds):
    others = _rocket_others(engineers, ordinary)
    cost = [{"type": "resource", "resource": "scrap", "amount": -12},
            {"type": "resource", "resource": "fuel", "amount": -8}]
    lift = {"type": "rocket_load", "key": ROCKET_ELON, "people": people}   # last: Elon leaves the convoy as an escapee
    effects = cost + [{"type": "horde_gap", "amount": -10}, lift]
    if people == 1:
        return dict(choice, effects=effects)   # certain, with the text of the data
    outcome = ("The checklist is run twice, then a third time because so many people are sitting on top of it. It eats "
               f"scrap and fuel, but the Starship looks ready. {others[0].upper() + others[1:]} strap in, Elon climbs the "
               "scaffolding last, waves once and the engines light. The Starship is a bright dot in the sky before the "
               "horde even hears it. Everybody it carried has escaped.")
    failure = ("A weld nobody found lets go while the tanks fill, and the whole pad lights up. "
               f"{others[0].upper() + others[1:]} were already strapped in. The Starship is gone in a ball of fire and the "
               "convoy is knocked flat. Elon, still at the fuelling rig, watches the cloud and says something that "
               "cannot be repeated.")
    return dict(choice, success_chance=odds["careful"], outcome=outcome, effects=effects,
                failure_outcome=failure, failure_effects=cost + _rocket_blast_effects(people))


def _rocket_risky(choice, people, engineers, ordinary, odds):
    others = _rocket_others(engineers, ordinary)
    lift = {"type": "rocket_load", "key": ROCKET_ELON, "people": people}
    effects = [{"type": "resource", "resource": "scrap", "amount": 6}, {"type": "horde_gap", "amount": -14}, lift]
    new = dict(choice, success_chance=odds["risky"], effects=effects, failure_effects=_rocket_blast_effects(people))
    if people > 1:
        new["outcome"] = ("He presses the button on the fuelling rig and everything holds. The Starship hums, vents white "
                          f"smoke and does not explode. Elon calls it 'a rapid unscheduled success', climbs aboard after "
                          f"{others} and lifts off into the grey sky. Everybody it carried has escaped.")
        new["failure_outcome"] = ("The fuelling rig coughs, then the whole pad lights up. "
                                  f"{others[0].upper() + others[1:]} had strapped in only minutes ago. The Starship is gone "
                                  "in a ball of fire and the convoy is knocked flat. Elon watches the cloud and says "
                                  "something that cannot be repeated.")
    return new


def rocket_launch_event(game, event):
    """rocket_launch_pad for the load the player chose: the chances (ROCKET_ODDS), the passengers who fly or die, and the texts."""
    people = rocket_people(game)
    odds = ROCKET_ODDS[people]
    engineers, ordinary = _rocket_nominal(game, people)
    choices = []
    for choice in event["choices"]:
        route = choice.get("rocket_route")
        if route == "careful":
            choice = _rocket_careful(choice, people, engineers, ordinary, odds)
        elif route == "risky":
            choice = _rocket_risky(choice, people, engineers, ordinary, odds)
        choices.append(choice)
    text = event["description"]
    if people > 1:
        text += (f" Aboard: {rocket_party_text(engineers, ordinary)}. With {people} people strapped in, even the careful way is no "
                 "longer certain.")
    return dict(event, description=text, choices=choices)


# "dynamic" value of an event template -> builder(game, event) -> the event as the player sees it.
ROCKET_EVENTS = {ROCKET_LOADING: rocket_loading_event, ROCKET_LAUNCH: rocket_launch_event}


def prepared_event(game, event, method=None):
    """The event as the player sees it. Stage events of the quota get live berth numbers (and, in stage 1, the price of
    each method; a method the convoy cannot pay even one berth with is locked); every other event is returned as is.
    The data in EVENTS is never changed: this is a copy. The Rocket Man events that depend on who flies (event "dynamic",
    see the Rocket Man section above) are built here too."""
    build = ROCKET_EVENTS.get(event.get("dynamic"))
    if build is not None:
        return build(game, event)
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
                most = max_berths(game, method_key)
                limit = f"; max. {most} berth{'' if most == 1 else 's'}" if most else ""
                choice = dict(choice, label=f"{choice['label']} ({_price_text(method_key)}{limit})",
                              requires=berth_requires(method_key, unit, game))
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
        self.stage_root = None     # id of the first event of a staged event (evac_quota while evac_berths is open), else None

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
        self.stage_root = None
        self.last_event_ids.append(selected.get("id"))
        self.last_event_ids = self.last_event_ids[-2:]
        game.say(f"Road ambush: {selected['title']}." if trigger == "ambush"
                 else f"Unexpected situation: {selected['title']}.")
        return selected

    def start_event(self, game, event_id, announce="Evacuation"):
        """Open one particular event by its id: the scripted events of the Pacific evacuation (evacuation.py), the events
        of the missions (MissionManager.open_stage_event) and the first-journey priority event (start_priority_event).
        `announce` is the word that starts the log line. Returns the event, or None when one is open already, the run is
        over or the id is unknown."""
        if self.active or game.status != "playing":
            return None
        event = next((e for e in EVENTS if e.get("id") == event_id), None)
        if event is None:
            return None
        self.berth_method = None
        self.stage_root = None
        self.current_event = prepared_event(game, event)   # the quota shows the live berth numbers
        game.say(f"{announce}: {event['title']}.")
        return self.current_event

    def start_priority_event(self, game):
        """The first event of every run: the player picks the survivor priority mode (event_data/priority_event_data.py).
        Returns the event, or None when one is open already or the run is over."""
        return self.start_event(game, "survivor_priority", announce="Decision")

    def advance_stage(self, game, choice):
        """A choice with "next_event" does not end the event: it opens that event as its next stage (the harbour master's
        quota, first how to pay, then how many berths). Nothing is applied and no result screen opens in between, so
        current_event is never empty and the popup simply shows the next stage. stage_root keeps the id of the first
        stage until the event is really resolved (resolve_choice), so the hooks in travel.py report it once, under that
        id. Returns a short line, or None when the next event does not exist (the choice is then resolved like any other)."""
        following = next((e for e in EVENTS if e.get("id") == choice.get("next_event")), None)
        if following is None:
            return None
        self.berth_method = choice.get("method")
        if self.stage_root is None:
            self.stage_root = (self.current_event or {}).get("id")   # achievements / missions see the event under its first id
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
        self.stage_root = None
        return outcome

    def show_result(self, title, choice, outcome, change_lines):
        """Open the result popup. Used by event choices and by scavenging, so both end in the same screen.
        `choice` may be "" (no "You chose" line); `change_lines` is [(text, is_good)] (see changes())."""
        self.result = {"title": title, "choice": choice, "outcome": outcome, "changes": change_lines}

    def clear_result(self):
        self.result = None

"""Headless balance simulation for THE LAST CONVOY.

Plays whole runs with a simple, sensible bot (no pygame, no display, no settings files) and reports how often it wins,
how long runs last and how they are lost, per difficulty and per background.

Run it from the project folder (or from tools/):

    python tools/simulate_balance.py                       # 100 runs per difficulty x background
    python tools/simulate_balance.py --runs 300 --jobs 4
    python tools/simulate_balance.py --difficulty Normal --background Civilian --runs 500
    python tools/simulate_balance.py --csv results.csv     # one row per run, for a spreadsheet

The bot is NOT a human. A win rate near 0% or 100% for it is a real warning sign; anything in between only says the
numbers are plausible. Use --risk to make it bolder (lower) or more careful (higher), and compare.

READING THE REPORT
The table has one row per difficulty x background. Every column is an average over that row's runs unless it says otherwise.

  runs      How many runs were played for the row (--runs).
  win%      Share of those runs that ended in a win: the convoy reached the Pacific Coast AND at least one survivor got
            aboard the ship. A loss is any other ending (no survivors, no vehicles, convoy broken down, missed the ship).
  days(w)   Average game day on which the WINNING runs ended (Game.day; a run starts on day 1). Lower = a faster run.
            Only winners are counted, so it is blank (nan) when a row has no wins.
  surv(w)   Average number of survivors who escaped aboard the ship in the WINNING runs (Game.survivors after boarding).
            It is capped by the ship's berths (config.EVAC_BASE_BERTHS plus berths bought or won in events).
  gain(w)   Average number of vehicles that JOINED the convoy during the WINNING runs: recovered for scrap, found by scavenging or
            given by events. Counted when they joined, so one later wrecked, abandoned or given up for berths still counts; the
            starting vehicles do not.
  left      Average number of survivors LEFT ON THE DOCK in the winning runs (no berth for them). 0 means the ship had
            room for everyone who reached the port.
  lost      Average number of survivors lost per run, over ALL runs, wins and losses: every drop in the survivor count,
            whatever caused it (hunger, thirst, injuries, horde attacks, ambushes, event choices, no free seats). The
            people left on the dock at the end of a win count here too, so "left" is already part of "lost". It is the
            game's own counter (the one "Flawless Command" needs to be 0). In a lost run it is everyone who was ever in
            the convoy, so a high figure in a row with a low win% is not surprising.
  stops     Average number of different stops the convoy reached, over ALL runs of the row, wins and losses. The Starting
            Highway counts, so a run that goes straight along the main road and reaches the coast shows 6.0; a lower
            number means runs ended on the way.
  wrecked   Average number of vehicles destroyed per run (by the horde, weather, ambushes, ...), over ALL runs. A vehicle
            you abandon or give away is not "wrecked".

Below the table:

  By difficulty       One line per difficulty, all backgrounds and map layouts together: runs, win%, then days(w),
                      surv(w), gain(w), left, lost, stops and wrecked as above, and "stuck" (see below).
  By background       The same figures per starting background (Military, Police, Government, Corporate, Criminal,
                      Civilian), all map layouts together: runs, win%, then the win% of each difficulty in these runs,
                      then days(w), surv(w), gain(w), left, lost, stops and wrecked as above, and "stuck" (see below). Use it to see
                      whether one background is clearly stronger or weaker than the others.
  By map layout       The same table per map (Classic, Northern Bypass, Southern Detour, Twin Roads, Frontier), all
                      backgrounds together. By default the runs of each difficulty and background take the layouts in
                      turn, so every layout gets the same number of runs and the layouts can be compared;
                      --random-layout draws them at random like the real game, --layout N plays only layout N.
  "stuck" (in these)  How many runs the bot had to wait because it could neither travel nor do anything useful. A group
                      with many of these may have a dead end the bot cannot use, which is worth a look.
                      A "By ..." table is left out when the runs hold only one difficulty / background / layout.

  How runs were lost   Every run that was not a win, sorted into one cause (the share is of all losses):
      all survivors gone (mostly X)   The run ended because nobody was left. X is what removed the most survivors:
                                      hunger or thirst (they left the convoy: food or water ran short), injury
                                      (died of their injuries) or "horde / events" (horde attacks, ambushes and event
                                      choices that cost survivors, or no free seats; anything that is not one of the
                                      three conditions).
      convoy broke down               Total vehicle health reached zero.
      no vehicles left                Every vehicle was lost.
      horde reached the coast first   The horde got to the Pacific Coast while the convoy was still on the road, so the
                                      ship sailed without it.
      missed the ship                 The convoy reached the port but nobody was aboard when the ship sailed.
      timeout (stuck)                 The bot made MAX_STEPS decisions without ending the run. This is a problem of the
                                      bot (or a dead end in the game), not a normal loss: look at these runs first.
  How all winners answered the harbour master's quota   A table of the winning runs in two columns: winners who left people on
                the dock (at least one survivor left behind) and winners who took everyone. Rows: already had enough berths (nobody was short when he asked), paid
                with supplies, paid with vehicle damage, paid with vehicles, or took the quota (the bot bought nothing: it could not
                afford a berth, or --berth-method quota). It is the method the bot chose at the quota; the next screen, where the
                bot picks how many places to buy, can still end with fewer than it needed.

--csv writes one row per run with these columns:
  difficulty, background, layout, seed   which setup (layout is the map's name), and the random seed.
  status        "won", "lost" or "timeout".
  day           the game day the run ended on.
  survivors     survivors at the end (for a win: those who escaped aboard; for a loss: 0, or what was left).
  vehicles      vehicles still in the convoy at the end.
  vehicles_added       every vehicle that joined the convoy during the run (the game's own total); "gain(w)" in the tables is its average.
  vehicles_recovered   of those, recovered for scrap at a stop.
  vehicles_scavenged   of those, found by a search and taken (the game counts these with the recovered ones; the bot only takes them
                       when --plain is not used).
  vehicles_events      of those, given by events.
  stops         different stops reached (the Starting Highway counts).
  scavenges     scavenge searches the bot chose to make (searches made only because it was stuck are not counted).
  survivors_lost   every drop in the survivor count during the run, whatever caused it. For a win this includes the
                   people left on the dock, because the count falls when the ship takes only those aboard.
  vehicles_wrecked  vehicles destroyed.
  lost_hunger, lost_thirst, lost_injury   survivors who left because of hunger or thirst, or died of injuries.
                   (Deaths from horde attacks and events are not split out: survivors_lost minus these three.)
  left_behind   survivors left on the dock (wins only).
  berth_method  how the bot answered the quota (any run that reached the port, winners or not): enough, resource, health, vehicle or quota (empty if the run never reached the port).
  stuck         1 if at some point the bot could neither travel nor do anything useful and had to wait a day.
  reason        the ending message the game showed.

What the bot does
  * Route: the shortest road to the Pacific Coast, avoiding the Mountain Pass (use --via-pass to allow it).
  * At a stop it scavenges the site that best fills what the convoy is short of (fuel for the rest of the route, food and
    water for the days left, a little scrap), but only while the horde's gap leaves room to spare (--risk km).
  * It repairs when the convoy is badly damaged (total health under --repair-below, or one vehicle under --repair-weakest:
    damage is dealt as random hits, so one vehicle can be nearly wrecked while the total looks fine) and the day is free of
    hunger / thirst losses.
  * It recovers a vehicle now and then when scrap is plentiful (--no-recover switches that off).
  * At the harbour master's quota it pays for berths with whichever method (supplies, vehicle health or vehicles) can seat
    every survivor left on the quay at the lowest cost, else with the one that buys the most places (--berth-method forces one).
  * It always picks "Protect adults" in the first event of a run (survivor priority).
  * It answers events by scoring each choice's effects (supplies, horde gap, survivors, injuries, vehicles; damage counts as % of the convoy's total health), takes free
    vehicles it finds, and says no to "this day will cost a survivor" warnings.
Weather is part of the rules and is ON, as in the real game (slowdowns, damage, heatwave water use, ambush odds, blizzard
injury recovery). The bot does not plan for it: its trip-length and supply estimates assume Clear weather. --no-weather
switches it off so you can see how much of the result is weather.

It plays with the same switches as the real game (main.setup()): vehicle finds while scavenging are on and the bot takes
them, and when drivers run out it gives up the vehicles the popup suggests. --plain turns both off.
Not simulated: vehicle upgrades, special/bonus unlocks (every run is a fresh player), and the player's use of the map
screen beyond choosing the next stop.
"""
import argparse
import csv
import heapq
import math
import os
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data.background_data import BACKGROUND_ORDER                               # noqa: E402
from config import (DIFFICULTIES, FUEL_BASE_COST, KM_PER_SPEED_DAY,  # noqa: E402
                    MIN_TRIP_DAYS, TRAVEL_DAY_SCALE)
from game import Game                                                      # noqa: E402
from game.effect_handler import success_chance                              # noqa: E402
from game.event_manager import BERTH_PRICES, berth_cost, berth_damage, berth_numbers, max_berths   # noqa: E402  (the evacuation's berth prices)
from game.null_audio import NullAudio                                       # noqa: E402
from data.map_data import ADJACENT, LAYOUTS, NODES, PACIFIC, SITES               # noqa: E402
import game.state as game_state                                              # noqa: E402  (its MAP_LAYOUT picks the map)
import game.weather as game_weather                                          # noqa: E402  (its WEATHER_ENABLED switches weather)

DIFFICULTY_ORDER = list(DIFFICULTIES)   # every level, the secret Extra Hard too (config.DIFFICULTY_ORDER is only the three cards the screen shows)

MAX_STEPS = 600          # bot decisions per run; a run that needs more is reported as "timeout"
MAX_RECOVERIES = 2       # vehicles the bot recovers per run

RESOURCE_WEIGHT = {"fuel": 1.2, "food": 1.0, "water": 1.0, "scrap": 1.2}
DAMAGE_WEIGHT = 0.7      # score cost per % of the convoy's total health an event choice would damage
INJURY_WEIGHT = 3        # score cost per survivor injured
VEHICLE_LOSS_WEIGHT = 12   # score cost per vehicle lost
GAP_WEIGHT = 0.7         # score per km of horde gap
BERTH_METHODS = ("auto", "resource", "health", "vehicle", "quota")   # --berth-method
BERTH_LABELS = (("enough", "already had enough berths"), ("resource", "paid with supplies"),
                ("health", "paid with vehicle damage"), ("vehicle", "paid with vehicles"),
                ("quota", "took the quota (bought nothing)"))   # report lines for the berth_method column


# ---------------------------------------------------------------------------------------------------------------------
# Routing and needs
# ---------------------------------------------------------------------------------------------------------------------
def route_to_coast(start, allow_pass):
    """Shortest road (list of stop ids, first is `start`) to the Pacific Coast, optionally avoiding the Mountain Pass."""
    banned = set() if allow_pass else {i for i, node in enumerate(NODES) if node["kind"] == "pass"}
    best = {start: 0}
    queue = [(0, start, [start])]
    while queue:
        cost, here, path = heapq.heappop(queue)
        if here == PACIFIC:
            return path
        if cost > best.get(here, 1e9):
            continue
        for nxt, km in ADJACENT[here]:
            if nxt in banned and nxt != PACIFIC:
                continue
            new = cost + km
            if new < best.get(nxt, 1e9):
                best[nxt] = new
                heapq.heappush(queue, (new, nxt, path + [nxt]))
    return None


def hop_km(a, b):
    return next(km for nxt, km in ADJACENT[a] if nxt == b)


def hop_days(game, km):
    km_per_day = max(1, int(game.convoy_stats()["speed"] * KM_PER_SPEED_DAY))
    return max(MIN_TRIP_DAYS, -(-km // km_per_day) * TRAVEL_DAY_SCALE)


def route_needs(game, allow_pass):
    """(path, fuel for the rest of the route, travel days left)."""
    path = route_to_coast(game.position, allow_pass) or [game.position]
    fuel = days = 0
    for a, b in zip(path, path[1:]):
        km = hop_km(a, b)
        fuel += game.trip_fuel(km)
        days += hop_days(game, km)
    return path, fuel, days


def weakest_vehicle_pct(game):
    """Health % of the most damaged vehicle. Damage is dealt as random hits (front vehicles likelier), so one vehicle can be
    nearly wrecked while the convoy average still looks fine."""
    return min((100 * v.health / max(1, v.stats["health"]) for v in game.vehicles), default=100)


def slack_km(game, days_left):
    """Km the horde's leading edge could still be from the Pacific Coast when the convoy gets there, if it advances at its
    fastest rate and nothing else happens. Below 0 the ship sails without the convoy (a loss, see horde.check_shore)."""
    high = game.horde_daily_range()[1]
    return game.shore_distance() - high * days_left   # the horde's leading edge, not horde_km: it keeps marching while overrun


# ---------------------------------------------------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------------------------------------------------
def effect_score(game, effects):
    score = 0.0
    for e in effects or []:
        kind, amount = e.get("type"), e.get("amount", 0)
        if not isinstance(amount, (int, float)):
            amount = 0
        if kind == "resource":
            score += amount * RESOURCE_WEIGHT.get(e.get("resource"), 1.0)
        elif kind == "horde_gap":
            score += amount * GAP_WEIGHT
        elif kind == "survivors":
            score += amount * 8
        elif kind == "injury":
            score -= amount * INJURY_WEIGHT
        elif kind in ("vehicle_damage_pct", "vehicle_damage"):
            score -= amount * DAMAGE_WEIGHT   # a pool of % of the convoy's TOTAL health (damage_vehicles): it does not grow with the vehicle count
        elif kind == "vehicle_repair":
            score += amount * 0.3
        elif kind == "vehicle_gain":
            score += 10
        elif kind == "vehicle_loss":
            score -= VEHICLE_LOSS_WEIGHT
        elif kind == "special_survivor":
            score += 6
        elif kind == "berths":
            surplus = game.survivors - game.berths()
            score += amount * (6 if surplus > 0 else 0)
    return score


def choice_score(game, choice):
    chance = success_chance(game, choice)
    good = effect_score(game, choice.get("effects"))
    if chance is None:
        return good
    return chance * good + (1 - chance) * effect_score(game, choice.get("failure_effects"))


def berth_method_cost(game, method, berths):
    """Score cost (higher = dearer) of buying `berths` places with `method`, priced like the bot prices event effects."""
    per_unit = BERTH_PRICES["vehicle"]["berths_each"] if method == "vehicle" else 1
    cost = berth_cost(method, math.ceil(berths / per_unit))
    if method == "resource":
        spent = sum(cost[r] * RESOURCE_WEIGHT[r] for r in ("food", "water", "scrap"))
    elif method == "health":
        spent = berth_damage(game, cost["damage"]) * DAMAGE_WEIGHT + cost["injuries"] * INJURY_WEIGHT
    else:
        spent = cost["vehicles"] * VEHICLE_LOSS_WEIGHT
    return spent + cost["gap"] * GAP_WEIGHT


def pick_berth_method(game, wanted="auto"):
    """How the bot pays for berths at the harbour master's quota: "resource", "health" or "vehicle", or None to accept the quota
    (nothing to buy, nothing affordable, or --berth-method quota). Among the methods that can seat EVERY survivor left on the quay
    it takes the cheapest; when none can, the one that buys the most places (the cheaper on a tie)."""
    _, short = berth_numbers(game)
    if short <= 0 or wanted == "quota":
        return None
    methods = list(BERTH_PRICES) if wanted == "auto" else [wanted]
    capacity = {m: max_berths(game, m) for m in methods}   # places the convoy can really pay for with each method right now
    capacity = {m: n for m, n in capacity.items() if n > 0}
    if not capacity:
        return None
    everyone = [m for m, n in capacity.items() if n >= short]
    if everyone:
        return min(everyone, key=lambda m: berth_method_cost(game, m, short))
    return max(capacity, key=lambda m: (capacity[m], -berth_method_cost(game, m, capacity[m])))


def answer_event(game, opts):
    manager = game.event_manager
    event = manager.current_event
    choices = event.get("choices", [])
    options = [i for i in range(len(choices)) if manager.can_choose(game, i)]
    if not options:
        options = [len(choices) - 1]
    event_id = event.get("id")
    if event_id == "evac_quota":
        # how to pay for berths: the method that seats everybody most cheaply (pick_berth_method), else take the quota
        by_method = {choices[i].get("method"): i for i in options}
        method = pick_berth_method(game, opts.berth_method)
        _, short = berth_numbers(game)
        game.sim_berth_method = "enough" if short <= 0 else (method or "quota")   # for the report (berth_method column)
        pick = by_method[method] if method in by_method else by_method.get(None, options[-1])
    elif event_id == "evac_berths":
        # the numbers are built live: take the best-scoring offer
        pick = max(options, key=lambda i: choice_score(game, choices[i]))
    elif event_id == "survivor_priority":
        # the first event of a run: always protect the adults (they drive the vehicles)
        adults = [i for i in options if any(e.get("type") == "set_priority" and e.get("mode") == "adults"
                                            for e in choices[i].get("effects", []))]
        pick = adults[0] if adults else options[0]
    else:
        pick = max(options, key=lambda i: choice_score(game, choices[i]))
    game.resolve_event_choice(pick)


# ---------------------------------------------------------------------------------------------------------------------
# One run
# ---------------------------------------------------------------------------------------------------------------------
def site_value(site_key, deficits):
    finds = SITES.get(site_key, {}).get("finds", {})
    value = 0.0
    for resource, (low, high) in finds.items():
        value += min(deficits.get(resource, 0), (low + high) / 2) * RESOURCE_WEIGHT.get(resource, 1.0)
    return value


def decide_and_act(game, opts):
    """One decision at a stop. Returns False when nothing useful can be done (the caller then tries to travel)."""
    path, fuel_needed, days_left = route_needs(game, opts.via_pass)
    food_day, water_day = game.daily_use()
    deficits = {
        "fuel": max(0, math.ceil(fuel_needed * 1.15) - game.fuel),
        "food": max(0, math.ceil(food_day * (days_left + 4)) - game.food),
        "water": max(0, math.ceil(water_day * (days_left + 4)) - game.water),
        "scrap": max(0, 8 - game.scrap),
    }
    high = game.horde_daily_range()[1]
    # One more day here costs `high` km of gap in the worst case. Keep `risk` km of gap in hand right now (the horde
    # attacks at 0), and make sure the horde cannot reach the coast ahead of the convoy.
    can_spend_day = (game.horde - high >= opts.risk) and (slack_km(game, days_left) - high >= 0)

    # Repair when the convoy is badly damaged and the day costs nobody.
    badly_damaged = game.convoy_health_pct() < opts.repair_below or weakest_vehicle_pct(game) < opts.repair_weakest
    if (can_spend_day and badly_damaged and game.scrap >= game.repair_cost()
            and game.needs_repair() and game.supply_forecast(1, rest=True) is None):
        before = game.day
        game.repair()
        return game.day != before

    # Recover a vehicle when scrap is plentiful (not at stops where it is impossible).
    if (opts.recover and can_spend_day and game.recoveries < MAX_RECOVERIES and game.can_recover_here()
            and game.adult_count() > len(game.vehicles) and game.supply_forecast(1, rest=True) is None):
        from data.vehicle_data import VEHICLE_SPECS
        owned = game.owned_vehicle_types()
        options = [t for t in VEHICLE_SPECS if t not in owned and game.can_recover_type_here(t)
                   and game.recovery_price(t) + 8 <= game.scrap]
        if options:
            pick = min(options, key=game.recovery_price)
            before = game.day
            game.recover_vehicle(pick)
            if game.day != before:
                game.recoveries += 1
                return True

    # Scavenge the most useful site while there is room and something is short.
    sites = game.current_sites()
    if can_spend_day and sites and any(deficits.values()):
        values = [site_value(s, deficits) for s in sites]
        best = max(range(len(sites)), key=lambda i: values[i])
        if values[best] > 0:
            game.selected_site = best
            before = game.day
            game.scavenge()
            return game.day != before
    return False


def travel_on(game, opts):
    path = route_to_coast(game.position, opts.via_pass)
    if not path or len(path) < 2:
        return False
    game.select_destination(path[1])
    before = (game.position, game.day, game.fuel)
    game.travel()
    return (game.position, game.day, game.fuel) != before


def handle_pending(game, opts):
    """Answer whatever popup is open. Returns True when something was handled."""
    # Same priority as app/popup_draw.popup_kind: abandon, confirm, result, event.
    if game.abandon_pick_needed():
        game.abandon_marks = None            # the popup starts with the suggested (least valuable) vehicles ticked
        game.abandon_picked_vehicle()
        return True
    if game.confirm_popup:
        pending = game.day_cost_pending or {}
        found_vehicle = game.confirm_popup == "daycost" and (pending.get("mark") or ("",))[0] == "vehicle"
        if found_vehicle:
            game.confirm_yes()               # a free abandoned vehicle: take it
        else:
            game.confirm_no()                # "this day will cost a survivor, go ahead?": no
        return True
    if game.event_manager.result:
        game.dismiss_result_and_offer()      # a scavenged vehicle's VEHICLE FOUND question follows the result (taken above)
        return True
    if game.event_manager.active:
        answer_event(game, opts)
        return True
    return False


def play_run(difficulty, background, seed, opts, layout=None):
    """One run. `layout`: 1-5 forces that map (map_data.LAYOUTS, 1-based); None draws one at random, as the real game does."""
    random.seed(seed)
    game_weather.WEATHER_ENABLED = not opts.no_weather   # config.WEATHER_ENABLED is the game's own switch; this overrides it for the run
    game_state.MAP_LAYOUT = layout   # state.reset() reads it: None = random layout, 1-5 = that layout
    game = Game(music=NullAudio(), sound=NullAudio())   # a fresh Game per run: a new in-memory achievements tracker too
    # What main.setup() switches on in the real game (journeys stay instant: the rules are the same, only the pacing differs).
    game.interactive_abandon = not opts.plain   # a popup asks which vehicle to give up (else the least valuable goes)
    game.vehicle_scavenging = not opts.plain    # a search can find a vehicle and ask whether to take it
    game.select_background(background)
    game.reset()
    game.set_difficulty(difficulty)
    game.recoveries = 0
    scavenges = 0
    steps = 0
    stuck = False
    while game.status == "playing" and steps < MAX_STEPS:
        steps += 1
        if handle_pending(game, opts):
            continue
        if game.journey:           # a journey that stopped for a popup that is already handled
            game.continue_journey()
            continue
        day_before = game.day
        if decide_and_act(game, opts):
            if game.day != day_before and game.event_manager.result:
                scavenges += 1
            continue
        if travel_on(game, opts):
            continue
        # Cannot travel (no fuel?) and nothing useful to do here: scavenge anything, else wait a day.
        sites = game.current_sites()
        if sites and steps < MAX_STEPS - 5:
            game.selected_site = random.randrange(len(sites))
            before = game.day
            game.scavenge()
            if game.day != before:
                continue
        stuck = True
        game.advance_time(1)
    status = game.status
    if status == "playing":
        status = "timeout"
    losses = game.condition_losses
    return {
        "difficulty": difficulty, "background": background, "layout": game.map_layout_name, "seed": seed,
        "status": status, "day": game.day, "survivors": game.survivors,
        "vehicles": len(game.vehicles),
        "vehicles_added": game.vehicles_added,   # every vehicle that joined during the run: recovered, scavenged and from events
        "vehicles_recovered": game.recoveries,   # recovered for scrap at a stop (the bot's own count of its RECOVER VEHICLE days)
        "vehicles_scavenged": max(0, game.vehicles_recovered - game.recoveries),   # found by a search and taken (the game counts them with the recovered ones)
        "vehicles_events": game.vehicles_gained,   # given by events (effect_handler.gain_vehicle)
        "stops": len(game.visited), "scavenges": scavenges,
        "survivors_lost": game.survivors_lost, "vehicles_wrecked": game.vehicles_wrecked,
        "lost_hunger": losses["hunger"], "lost_thirst": losses["thirst"], "lost_injury": losses["injury"],
        "left_behind": game.survivors_left_behind, "stuck": int(stuck),
        "berth_method": getattr(game, "sim_berth_method", ""),   # how the bot answered the harbour master's quota ("" = the run never got there)
        "reason": str(game.end_reason),
    }


def _job(args):
    return play_run(*args)


# ---------------------------------------------------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------------------------------------------------
def loss_cause(row):
    if row["status"] == "timeout":
        return "timeout (stuck)"
    reason = row["reason"].lower()
    if "horde reached the pacific coast" in reason:
        return "horde reached the coast first"
    if "ship sailed" in reason:
        return "missed the ship"
    if "no vehicles" in reason:
        return "no vehicles left"
    if "broken down" in reason:
        return "convoy broke down"
    if "every survivor" in reason or row["survivors"] <= 0:
        other = max(0, row["survivors_lost"] - row["lost_hunger"] - row["lost_thirst"] - row["lost_injury"])
        main = max(("hunger", row["lost_hunger"]), ("thirst", row["lost_thirst"]), ("injury", row["lost_injury"]),
                   ("horde / events", other), key=lambda item: item[1])
        return "all survivors gone (mostly " + main[0] + ")"
    return "other"


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else float("nan")


def group_table(rows, title, key, names, width):
    """One line per value of row[key] (a difficulty, a background or a map layout), listed in the order of `names`: runs, win%, the win%
    of each difficulty in these runs, then days(w), surv(w), gain(w), left, stops, wrecked and stuck. Skipped when the runs hold
    only one value (then the main table already says it all)."""
    if len({r[key] for r in rows}) < 2:
        return
    diffs = [d for d in DIFFICULTY_ORDER if any(r["difficulty"] == d for r in rows)]
    if key == "difficulty":
        diffs = []   # the rows already are the difficulties: no per-difficulty win% columns
    print(f"\n{title}:")
    header = f"{key:<{width}} {'runs':>5} {'win%':>6}" + "".join(f" {d + '%':>{max(7, len(d) + 1)}}" for d in diffs)
    print(header + f" {'days(w)':>8} {'surv(w)':>8} {'gain(w)':>8} {'left':>5} {'lost':>6} {'stops':>6} {'wrecked':>8} {'stuck':>6}")
    for name in names:
        rs = [r for r in rows if r[key] == name]
        if not rs:
            continue
        wins = [r for r in rs if r["status"] == "won"]
        line = f"{name:<{width}} {len(rs):>5} {100 * len(wins) / len(rs):>5.0f}%"
        for d in diffs:
            rd = [r for r in rs if r["difficulty"] == d]
            cell = max(7, len(d) + 1)
            line += f" {100 * sum(r['status'] == 'won' for r in rd) / len(rd):>{cell - 1}.0f}%" if rd else f" {'-':>{cell}}"
        line += (f" {mean(r['day'] for r in wins):>8.1f} {mean(r['survivors'] for r in wins):>8.1f} "
                 f"{mean(r['vehicles_added'] for r in wins):>8.1f} "
                 f"{mean(r['left_behind'] for r in wins):>5.1f} {mean(r['survivors_lost'] for r in rs):>6.1f} "
                 f"{mean(r['stops'] for r in rs):>6.1f} {mean(r['vehicles_wrecked'] for r in rs):>8.1f} "
                 f"{sum(r['stuck'] for r in rs):>6}")
        print(line)


def report(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["difficulty"], row["background"])].append(row)
    dw = max([10] + [len(d) for d in DIFFICULTY_ORDER])   # width of the difficulty column ("Extra Hard" is 10)
    print(f"\n{'difficulty':<{dw}} {'background':<11} {'runs':>5} {'win%':>6} {'days(w)':>8} {'surv(w)':>8} {'gain(w)':>8} "
          f"{'left':>5} {'lost':>6} {'stops':>6} {'wrecked':>8}")
    for diff in DIFFICULTY_ORDER:
        for bg in BACKGROUND_ORDER:
            rs = groups.get((diff, bg))
            if not rs:
                continue
            wins = [r for r in rs if r["status"] == "won"]
            print(f"{diff:<{dw}} {bg:<11} {len(rs):>5} {100 * len(wins) / len(rs):>5.0f}% "
                  f"{mean(r['day'] for r in wins):>8.1f} {mean(r['survivors'] for r in wins):>8.1f} "
                  f"{mean(r['vehicles_added'] for r in wins):>8.1f} "
                  f"{mean(r['left_behind'] for r in wins):>5.1f} {mean(r['survivors_lost'] for r in rs):>6.1f} "
                  f"{mean(r['stops'] for r in rs):>6.1f} {mean(r['vehicles_wrecked'] for r in rs):>8.1f}")
    group_table(rows, "By difficulty (all backgrounds and map layouts in the runs)", "difficulty", DIFFICULTY_ORDER, dw)
    group_table(rows, "By background (all difficulties and map layouts in the runs)", "background", BACKGROUND_ORDER, 11)
    group_table(rows, "By map layout (all backgrounds and difficulties in the runs)", "layout",
                [layout["name"] for layout in LAYOUTS], 17)
    causes = Counter(loss_cause(r) for r in rows if r["status"] != "won")
    total_lost = sum(causes.values())
    print(f"\nHow runs were lost ({total_lost} {'run' if total_lost == 1 else 'runs'} lost):")
    for cause, count in causes.most_common():
        print(f"  {cause:<42} {count:>6}  ({100 * count / max(1, total_lost):.0f}% of losses)")
    if not causes:
        print("  (no losses)")
    wins = [r for r in rows if r["status"] == "won"]
    dock = [r for r in wins if r["left_behind"] > 0]
    print(f"\nHow all winners answered the harbour master's quota ({len(wins)} {'winner' if len(wins) == 1 else 'winners'}):")
    everyone = [r for r in wins if r["left_behind"] <= 0]
    left, took = Counter(r["berth_method"] for r in dock), Counter(r["berth_method"] for r in everyone)
    print(f"  {'':<34} {'left people':>12} {'took everyone':>14}")
    for key, label in BERTH_LABELS:
        print(f"  {label:<34} {left.get(key, 0):>12} {took.get(key, 0):>14}")
    print(f"  {'all winners':<34} {len(dock):>12} {len(everyone):>14}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, default=100, help="runs per difficulty x background (default 100)")
    parser.add_argument("--difficulty", choices=DIFFICULTY_ORDER, action="append",
                        help="only this difficulty (repeat for several); default all")
    parser.add_argument("--background", choices=BACKGROUND_ORDER, action="append",
                        help="only this background (repeat for several); default all")
    parser.add_argument("--seed", type=int, default=1, help="first random seed (default 1); runs are reproducible")
    parser.add_argument("--risk", type=float, default=35.0,
                        help="km of horde gap the bot keeps in hand before it stops scavenging (default 35)")
    parser.add_argument("--repair-below", type=float, default=60.0, help="repair when convoy health is under this %%")
    parser.add_argument("--repair-weakest", type=float, default=30.0,
                        help="also repair when the most damaged vehicle is under this %% of its health (0 = only the convoy total counts)")
    parser.add_argument("--berth-method", choices=BERTH_METHODS, default="auto",
                        help="how the bot buys ship berths at the harbour master's quota: auto (the cheapest method that seats "
                             "everybody, else the one that buys most), resource, health, vehicle, or quota (buy nothing)")
    parser.add_argument("--via-pass", action="store_true", help="allow the Mountain Pass on the route")
    parser.add_argument("--no-recover", dest="recover", action="store_false", help="never recover vehicles")
    parser.add_argument("--layout", type=int, choices=range(1, len(LAYOUTS) + 1), action="append", metavar="N",
                        help="only map layout N (1-" + str(len(LAYOUTS)) + ": "
                             + ", ".join(f"{i + 1} {layout['name']}" for i, layout in enumerate(LAYOUTS))
                             + "); repeat for several. Default: all of them, taken in turn")
    parser.add_argument("--random-layout", action="store_true",
                        help="draw each run's map at random like the real game (counts per layout then differ)")
    parser.add_argument("--no-weather", action="store_true",
                        help="switch weather off (always Clear), to see how much it changes the results")
    parser.add_argument("--plain", action="store_true",
                        help="headless defaults instead of the real game's: no vehicle finds while scavenging, and the "
                             "least valuable vehicle is dropped automatically when drivers run out")
    parser.add_argument("--jobs", type=int, default=1, help="worker processes (default 1)")
    parser.add_argument("--csv", help="write one row per run to this file")
    opts = parser.parse_args()

    difficulties = opts.difficulty or list(DIFFICULTY_ORDER)
    backgrounds = opts.background or list(BACKGROUND_ORDER)
    if opts.random_layout:
        layouts = [None]                       # every run draws its map at random, as in the real game
        layout_text = "random map layouts"
    else:
        layouts = opts.layout or list(range(1, len(LAYOUTS) + 1))   # runs take the layouts in turn: equal numbers of each
        layout_text = "map layouts " + ", ".join(LAYOUTS[n - 1]["name"] for n in layouts)
    tasks = []
    for d_index, diff in enumerate(difficulties):
        for b_index, bg in enumerate(backgrounds):
            for n in range(opts.runs):
                tasks.append((diff, bg, opts.seed + n + 100000 * (d_index * 10 + b_index), opts, layouts[n % len(layouts)]))
    print(f"Simulating {len(tasks)} runs ({opts.runs} each for {len(difficulties)} difficulties x "
          f"{len(backgrounds)} backgrounds; {layout_text})...")
    if opts.jobs > 1:
        with ProcessPoolExecutor(max_workers=opts.jobs) as pool:
            rows = list(pool.map(_job, tasks, chunksize=8))
    else:
        rows = [_job(task) for task in tasks]
    report(rows)
    if opts.csv:
        with open(opts.csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nPer-run results written to {opts.csv}")


if __name__ == "__main__":
    main()

"""The convoy of THE LAST CONVOY: vehicle totals, cargo capacity, gaining and trimming supplies, the driver and seat
rules, recovering / abandoning / repairing / upgrading vehicles and who rides in which vehicle.
"""
import math
import random
from types import MappingProxyType

from config import (FRONT_DEFENSE_BONUS_FACTOR, DAMAGE_FRONT_BIAS, DAMAGE_HIT_SIZE, ARMORED_ESCORT_DAMAGE_CUT_PCT, RECOVERED_VEHICLE_HEALTH, DEFENSE_REDUCTION_CAP, DEFENSE_REDUCTION_PER_POINT,
                    EXPERIMENTAL_ARMOR_NEGATE_CHANCE, RECOVERY_SITE_KEYS, RECOVERY_SUPPORT_RECOVERY_DISCOUNT,
                    RECOVERY_SUPPORT_REPAIR_DISCOUNT, REPAIR_FRACTION, REPAIR_SCRAP_COST, SUPPLY_RUN_SCRAP_BONUS,
                    COLD_STORAGE_FOOD_BONUS, WATER_PURIFICATION_BONUS, FRESH_RATIONS_SURVIVORS_PER_FOOD_BONUS, FUEL_RESERVE_BONUS,
                    LOCAL_KNOWLEDGE_FIND_FACTOR, SCOUT_AMBUSH_AVOID_CHANCE, SURVIVORS_PER_FOOD,
                    FUNERAL_PROCESSION_HORDE_SLOWDOWN_KM, CROWD_CRUSHER_KILLS_CUT, DEFENSE_KILLS_CUT_FACTOR, DEFENSE_ZOMBIES_PER_SURVIVOR, TROOP_TRANSPORT_INJURIES_SPARED,
                    TACTICAL_COMMAND_SURVIVORS_SPARED, PACE_CAR_SPEED_FACTOR, SIGHTSEERS_SPECIAL_EVENT_FACTOR,
                    PRESIDENTIAL_WILLING_BONUS, PRESIDENTIAL_SETTLEMENT_REFUSAL_FACTOR, PRESIDENTIAL_JOIN_COST_CUT,
                    PRESIDENTIAL_EVAC_BERTHS, HIGH_ROLLER_SCRAP_DISCOUNT, CHILD_JOIN_CHANCE, CURFEW_PATROL_CHILD_FACTOR, REST_STOP_USE_FACTOR, SALVAGE_BAY_SCRAP, CLOWN_CAR_GIFTS,
                    SOLAR_CHARGE_FUEL, scraps)
from history_log import compose   # a message that knows its good / bad parts (history_log.Marked)
from data.map_data import NODES, SITES, is_military_base
from data.upgrade_data import get_upgrade, upgrades_for
from data.vehicle_data import (BONUS_VEHICLES, MILITARY_VEHICLES, STANDARD_VEHICLES, VEHICLE_SPECS, defense_bonus,
                          vehicle_ability_keys, random_find_types)

from .vehicle import Vehicle, recovery_cost


_unknown_sites = [key for key in RECOVERY_SITE_KEYS if key not in SITES]
if _unknown_sites:
    raise ValueError(f"config.RECOVERY_SITE_KEYS names sites that are not in map_data.SITES: {_unknown_sites}")

# Military vehicles can only be recovered at the Military Base (map_data.MILITARY_BASE, a dead end in every layout).
# The list is vehicle_data.MILITARY_VEHICLES (exact vehicle type names).


def is_military_vehicle(vehicle_type):
    """True for the vehicles that can only be recovered at the Military Base (APC, Humvee, ...)."""
    return vehicle_type in MILITARY_VEHICLES


# How much each kind of capacity counts when the convoy has to give up a vehicle nobody can drive (see
# ConvoyMixin._vehicle_value): seats count double, because losing seats means losing survivors.
VEHICLE_VALUE_WEIGHTS = {"passengers": 2, "cargo": 1, "defense": 1, "fuel_capacity": 1}


class ConvoyMixin:
    """Cargo caps food + water + scrap together; fuel and passengers have their own capacities."""
    def convoy_stats(self):
        """Return calculated convoy totals from currently owned vehicles."""
        if not self.vehicles:
            return {
                "speed": 0, "health": 0, "max_health": 0, "passengers": 0, "cargo": 0,
                "defense": 0, "fuel_capacity": 0, "fuel_consumption": 0,
            }
        return {
            # The slowest vehicle determines the convoy's travel speed; Pace Car (the Formula 1 Car) and Military Logistics
            # (Military background) then speed it up.
            "speed": self.convoy_speed(min(vehicle.stats["speed"] for vehicle in self.vehicles)),
            "health": sum(vehicle.health for vehicle in self.vehicles),
            "max_health": sum(vehicle.stats["health"] for vehicle in self.vehicles),
            "passengers": sum(vehicle.stats["passengers"] for vehicle in self.vehicles),
            "cargo": sum(vehicle.stats["cargo"] for vehicle in self.vehicles),
            "defense": sum(vehicle.stats["defense"] for vehicle in self.vehicles),
            "fuel_capacity": sum(vehicle.stats["fuel_capacity"] for vehicle in self.vehicles),
            "fuel_consumption": sum(vehicle.stats["fuel_consumption"] for vehicle in self.vehicles),
        }

    def pace_car_factor(self):
        """Multiplier on the convoy's speed from Pace Car (the Formula 1 Car): PACE_CAR_SPEED_FACTOR; 1.0 without it."""
        return PACE_CAR_SPEED_FACTOR if self.has_ability("pace_car") else 1.0

    def convoy_speed(self, speed):
        """The convoy's speed from its slowest vehicle's `speed`, after Pace Car and Military Logistics (the Military
        background: military_speed_factor). The bonuses stack and the result is rounded once; unchanged without them."""
        factor = self.pace_car_factor() * self.military_speed_factor()
        return speed if factor == 1.0 else int(speed * factor + 0.5)

    def pace_car_speed(self, speed):
        """Kept for older callers: the speed after the speed bonuses (see convoy_speed)."""
        return self.convoy_speed(speed)

    def special_event_factor(self):
        """Multiplier on the selection weight of the special survivor events: Sightseers (the Tourist Bus); 1 without it."""
        return SIGHTSEERS_SPECIAL_EVENT_FACTOR if self.has_ability("sightseers") else 1

    def owned_vehicle_types(self):
        return {vehicle.vehicle_type for vehicle in self.vehicles}

    def unlocked_bonus_vehicles(self):
        """Bonus vehicles the vehicles screen lists: all of them in SANDBOX MODE, otherwise the ones unlocked by
        completed achievements (achievement_data "unlocks_vehicle") plus any the convoy currently owns."""
        if getattr(self, "sandbox", False):
            return set(BONUS_VEHICLES)
        tracker = getattr(self, "achievements", None)
        unlocked = tracker.unlocked_vehicles() if tracker is not None else set()
        return (unlocked | self.owned_vehicle_types()) & BONUS_VEHICLES

    def listed_vehicle_types(self):
        """Every vehicle type the vehicles screen lists: the standard roster plus the unlocked bonus vehicles, in
        VEHICLE_SPECS order."""
        unlocked = self.unlocked_bonus_vehicles()
        return [name for name in VEHICLE_SPECS if name in STANDARD_VEHICLES or name in unlocked]

    def adult_count(self):
        """How many survivors can drive (their "can_drive" flag). Only they can drive, so this, not the number of
        survivors, is how many vehicles the convoy can run (enforce_limits, recover_vehicle, the vehicles screen and its
        buttons). Reads the manager's own list without copying it: the journey clock calls this every frame."""
        return sum(1 for survivor in self.survivor_manager.survivors if survivor["can_drive"])

    def _vehicle_value(self, vehicle):
        """How much the convoy would miss `vehicle`: its share of the convoy's seats, cargo space, defense and fuel
        capacity (weighted by VEHICLE_VALUE_WEIGHTS), counted for less the more damaged it is (a wreck at 0% health
        counts half)."""
        totals = self.convoy_stats()
        value = sum(
            weight * vehicle.stats[stat] / totals[stat]
            for stat, weight in VEHICLE_VALUE_WEIGHTS.items() if totals[stat] > 0
        )
        health = vehicle.health / max(1, vehicle.stats["health"])
        return value * (0.5 + 0.5 * min(1.0, health))

    interactive_abandon = False   # main.py sets it True: the player then picks the vehicle to give up (popup); False
                                  # (headless, tests): the least valuable vehicle is dropped at once
    abandon_marks = None          # indices of the vehicles ticked in the popup (None: the suggested ones)

    def abandon_pick_needed(self):
        """True while the player has to choose a vehicle to abandon: a UI is attached, the run is on, and there are
        more vehicles than adults to drive them (with one vehicle left there is nothing to choose). Derived from the
        state, so it can never get stale: the popup (main.py), the journey pause (travel.py) and the drop all read it."""
        return (self.interactive_abandon and self.status == "playing" and self.survivors > 0
                and len(self.vehicles) > 1 and self.adult_count() < len(self.vehicles))

    def abandon_need(self):
        """How many vehicles the convoy must give up at once: one for every vehicle without an adult driver (at least
        one, and never all of them: one vehicle always stays for the player to choose around)."""
        return max(1, min(len(self.vehicles) - 1, len(self.vehicles) - self.adult_count()))

    def suggested_abandon_indices(self):
        """Indices in self.vehicles of the abandon_need() vehicles the automatic rule would drop (the least valuable;
        on a tie the ones furthest back). The popup starts with these ticked."""
        order = sorted(range(len(self.vehicles) - 1, -1, -1), key=lambda i: self._vehicle_value(self.vehicles[i]))
        return sorted(order[:self.abandon_need()])

    def suggested_abandon_index(self):
        """Index in self.vehicles of the single vehicle the automatic rule would drop first."""
        lost = min(reversed(self.vehicles), key=self._vehicle_value)
        return self.vehicles.index(lost)

    def abandon_marked_indices(self):
        """The ticked rows of the popup: the player's ticks, or the suggested vehicles until they tick one. (A stale or
        too long selection falls back to the suggested ones.) May hold fewer than abandon_need() while the player is
        still choosing."""
        marks = self.abandon_marks
        if marks is None or len(marks) > self.abandon_need() or any(not 0 <= i < len(self.vehicles) for i in marks):
            return self.suggested_abandon_indices() if self.vehicles else []
        return list(marks)

    def abandon_pick_index(self):
        """The first ticked row (kept for older callers)."""
        marked = self.abandon_marked_indices()
        return marked[0] if marked else 0

    def abandon_ready(self):
        """True when exactly as many vehicles are ticked as must go: only then does ABANDON work."""
        return self.abandon_pick_needed() and len(self.abandon_marked_indices()) == self.abandon_need()

    def select_abandon(self, index):
        """Tick / untick a vehicle in the popup (nothing is abandoned until abandon_picked_vehicle). Ticking one more
        than must go drops the oldest tick, so with a single vehicle to give up a click simply moves the tick."""
        if not 0 <= index < len(self.vehicles):
            return
        marks = self.abandon_marked_indices()
        if index in marks:
            marks.remove(index)
        else:
            marks.append(index)
            while len(marks) > self.abandon_need():
                marks.pop(0)
        self.abandon_marks = marks

    def abandon_picked_vehicle(self):
        """The popup's ABANDON button: give up every ticked vehicle at once, re-check the convoy and carry on with a
        journey that was paused for the choice. Does nothing until the right number of vehicles is ticked."""
        if not self.abandon_ready():
            return
        lost = [self.vehicles[i] for i in self.abandon_marked_indices()]
        self.abandon_marks = None
        for vehicle in lost:
            self.vehicles.remove(vehicle)
            self.say(compose((f"The {vehicle.vehicle_type} was abandoned: no one left to drive it.", "bad")))
        self._salvage_remains(len(lost))
        self.enforce_limits()
        if self.journey and self.status == "playing" and not self.abandon_pick_needed():
            self.continue_journey()
        elif self.evacuation and self.status == "playing":
            self.continue_evacuation()

    def _drop_undriven_vehicle(self):
        """Give up a vehicle because there is no adult left to drive it. Returns True when one was dropped: the least
        valuable (see _vehicle_value; on a tie the one furthest back in the list). Returns False, dropping nothing,
        when the player has to choose (abandon_pick_needed): the callers stop and the popup takes over."""
        if self.abandon_pick_needed():
            return False
        lost = min(reversed(self.vehicles), key=self._vehicle_value)
        self.vehicles.remove(lost)
        self.say(compose((f"The {lost.vehicle_type} was abandoned: no one left to drive it.", "bad")))
        self._salvage_remains(1)
        return True

    def convoy_health_pct(self):
        """Convoy health is simply the combined health of the vehicles, as a percentage of their maximum."""
        stats = self.convoy_stats()
        if stats["max_health"] <= 0:
            return 0
        pct = int(100 * stats["health"] / stats["max_health"] + 0.5)
        return max(1, pct) if stats["health"] > 0 else 0

    def needs_repair(self):
        return any(vehicle.health < vehicle.stats["health"] for vehicle in self.vehicles)

    # ---- Special abilities (vehicle_data.VEHICLE_ABILITIES; the numbers are in config.py) ----
    def has_ability(self, ability):
        """True while a vehicle with this special ability key (\"medical_care\", \"reinforced_protection\",
        \"recovery_support\", \"troop_transport\", the other military ones...) is in the convoy."""
        return any(ability in vehicle_ability_keys(vehicle.vehicle_type) for vehicle in self.vehicles)

    def front_defense_bonus(self):
        """Defense points the vehicle at the front of the convoy (the first one) adds on top of its own defense stat:
        config.FRONT_DEFENSE_BONUS_FACTOR of it, rounded. 0 for an empty convoy. It rewards putting a tough vehicle in
        the lead, where most of the damage lands (damage_vehicles)."""
        if not self.vehicles:
            return 0
        return self.front_bonus_of(self.vehicles[0])

    @staticmethod
    def front_bonus_of(vehicle):
        """The front-line bonus `vehicle` adds (or would add) to the convoy's defense while it is the first vehicle."""
        return int(vehicle.stats["defense"] * FRONT_DEFENSE_BONUS_FACTOR + 0.5)

    def total_defense(self):
        """The convoy's defense: its vehicles' defense stats plus the defense bonus of every military vehicle
        that has one (vehicle_data.defense_bonus: each vehicle's own number; they add up) plus the front-line bonus
        (front_defense_bonus). This, not convoy_stats()["defense"] (the plain sum the vehicle table's numbers add up
        to), is what absorbs damage."""
        bonus = sum(defense_bonus(vehicle.vehicle_type) for vehicle in self.vehicles)
        return self.convoy_stats()["defense"] + bonus + self.front_defense_bonus()

    # Military abilities. These only answer "how much?"; travel.py (ambushes), the horde code and scavenge.py call them.
    def troop_transport_injuries_spared(self):
        """Survivors an ambush / horde attack wounds fewer thanks to Troop Transport (the APC); 0 without it."""
        return TROOP_TRANSPORT_INJURIES_SPARED if self.has_ability("troop_transport") else 0

    def tactical_command_survivors_spared(self):
        """Survivors an event choice costs fewer thanks to Tactical Command (the Mobile Command Vehicle); 0 without it."""
        return TACTICAL_COMMAND_SURVIVORS_SPARED if self.has_ability("tactical_command") else 0

    def horde_kills_after_crusher(self, kills):
        """Survivors a horde attack kills after Crowd Crusher (the Monster Truck) cut it by CROWD_CRUSHER_KILLS_CUT; unchanged
        without it. Never below 1 while there is anyone to kill."""
        if kills <= 0 or not self.has_ability("crowd_crusher"):
            return kills
        return max(1, int(kills * (1 - CROWD_CRUSHER_KILLS_CUT) + 0.5))

    def horde_kills_after_defense(self, kills, reduction):
        """Survivors a horde attack kills after the convoy's defense: `reduction` (percent) x DEFENSE_KILLS_CUT_FACTOR cuts it (at most
        15% at the 60% cap), applied after Crowd Crusher. Never below 1 while there is anyone to kill."""
        if kills <= 0 or reduction <= 0:
            return kills
        cut = reduction * DEFENSE_KILLS_CUT_FACTOR / 100
        return max(1, int(kills * (1 - cut) + 0.5))

    def defense_zombies_killed(self, kills, reduction):
        """Zombies the defense is credited with in a horde attack that would have killed `kills` survivors: the survivors it saved
        (unrounded) x DEFENSE_ZOMBIES_PER_SURVIVOR, rounded up. 0 without defense. Display only."""
        if kills <= 0 or reduction <= 0:
            return 0
        saved = kills * reduction * DEFENSE_KILLS_CUT_FACTOR / 100
        return math.ceil(round(saved * DEFENSE_ZOMBIES_PER_SURVIVOR, 6))

    # ---- Convoy order (the arrows next to a selected vehicle's name on the convoy scene) ----
    convoy_cursor = None     # vehicle type highlighted by the keyboard (reset() sets these three for every run)
    convoy_selected = None   # vehicle type selected: its controls show and it can be moved
    convoy_reveal = None     # vehicle type the scene scrolls into view on its next draw
    convoy_drag = None       # a pressed name label: {type, start, x, active, dead, order, ...}; drawn and edge-scrolled by convoy_ui
    DRAG_SLOP = 8            # pixels the pointer must travel from a label press before it is a drag and not a click

    def clear_convoy_focus(self):
        """No vehicle highlighted or selected on the convoy scene."""
        self.convoy_cursor = self.convoy_selected = self.convoy_reveal = self.convoy_drag = None

    def sync_convoy_focus(self):
        """Called once a frame: the highlight / selection only exist on the convoy screen of a run in progress while the convoy
        is stopped, and only for a vehicle that is still in the convoy."""
        if self.screen != "convoy" or self.status != "playing" or self.journey:
            self.clear_convoy_focus()
            return
        owned = self.owned_vehicle_types()
        if self.convoy_drag is not None and self.convoy_drag["type"] not in owned:
            self.convoy_drag = None
        if self.convoy_selected not in owned:
            self.convoy_selected = None
        if self.convoy_cursor not in owned:
            self.convoy_cursor = self.convoy_selected

    def select_convoy_vehicle(self, vehicle_type, keyboard=False):
        """Select a vehicle (a click on its label, or ENTER on the highlighted one); doing it to the selected vehicle again
        deselects it. Only one vehicle is selected at a time. After a deselect the keyboard highlight stays on it, a mouse
        deselect leaves nothing highlighted."""
        if self.status != "playing" or self.journey or vehicle_type not in self.owned_vehicle_types():
            return
        if self.convoy_selected == vehicle_type:
            self.convoy_selected = None
            self.convoy_cursor = vehicle_type if keyboard else None
        else:
            self.convoy_selected = self.convoy_cursor = vehicle_type
            self.convoy_reveal = vehicle_type

    # ---- Dragging a name label (mouse or finger): the vehicle follows the pointer and the line re-orders live ----
    def begin_convoy_press(self, vehicle_type, pos):
        """The pointer went down on a vehicle's name label. Nothing happens yet: a release without travel is a click (select /
        deselect), travel past DRAG_SLOP makes it a drag."""
        if self.status != "playing" or self.journey or vehicle_type not in self.owned_vehicle_types():
            return
        self.convoy_drag = {"type": vehicle_type, "start": tuple(pos), "x": pos[0], "active": False, "dead": False,
                            "order": None, "left0": None, "edge": 0, "since": 0, "paged": False}

    def convoy_drag_motion(self, pos):
        """The pointer moved with a label pressed. Past the slop the press becomes a drag and that vehicle is selected."""
        drag = self.convoy_drag
        if drag is None or drag["dead"]:
            return
        drag["x"] = pos[0]
        if not drag["active"]:
            dx, dy = pos[0] - drag["start"][0], pos[1] - drag["start"][1]
            if dx * dx + dy * dy <= self.DRAG_SLOP * self.DRAG_SLOP or self.status != "playing" or self.journey:
                return
            drag["active"] = True
            drag["order"] = [vehicle.vehicle_type for vehicle in self.vehicles]   # kept so ESC can put everything back
            self.convoy_selected = self.convoy_cursor = drag["type"]

    def end_convoy_press(self):
        """The pointer was released. Returns "click" (the vehicle was selected / deselected), "drop" (a drag ended; the order
        is already where it was dropped) or None (nothing was pressed, or the press was cancelled)."""
        drag, self.convoy_drag = self.convoy_drag, None
        if drag is None or drag["dead"]:
            return None
        if drag["active"]:
            self.convoy_reveal = drag["type"]
            return "drop"
        self.select_convoy_vehicle(drag["type"])
        return "click"

    def cancel_convoy_drag(self):
        """ESC during a drag: the line goes back to the order it had before the drag. Returns True when a drag was cancelled
        (the release that follows is then ignored)."""
        drag = self.convoy_drag
        if drag is None or not drag["active"]:
            return False
        by_type = {vehicle.vehicle_type: vehicle for vehicle in self.vehicles}
        back = [by_type[t] for t in drag["order"] if t in by_type]
        self.vehicles[:] = back + [v for v in self.vehicles if v not in back]
        self.assign_survivors_to_vehicles()
        drag["active"], drag["dead"] = False, True
        return True

    def move_convoy_cursor(self, step):
        """Keyboard highlight: the next (+1) / previous (-1) vehicle of the convoy. It stops at the first / last vehicle."""
        types = [vehicle.vehicle_type for vehicle in self.vehicles]
        if not types or self.status != "playing" or self.journey:
            return
        if self.convoy_cursor in types:
            index = types.index(self.convoy_cursor) + step
            if not 0 <= index < len(types):
                return   # no wrapping: Left on the first vehicle / Right on the last one does nothing
        else:
            index = 0 if step > 0 else len(types) - 1
        self.convoy_cursor = types[index]
        self.convoy_reveal = self.convoy_cursor

    def step_back_convoy_focus(self):
        """ESC on the convoy scene: a drag is cancelled, else selected -> highlighted -> nothing. Returns True when it changed something."""
        if self.cancel_convoy_drag():
            return True
        if self.convoy_selected is not None:
            self.convoy_selected = None
            return True
        if self.convoy_cursor is not None:
            self.convoy_cursor = None
            return True
        return False

    def move_vehicle(self, vehicle_type, step, reveal=True):
        """Swap an owned vehicle with its neighbour in the line (step -1: towards the front / left, +1: towards the back).
        Free and instant, not on the road. Re-assigns drivers and seats and keeps the vehicle in view. Returns True when moved."""
        if self.status != "playing" or self.journey:
            return False
        types = [vehicle.vehicle_type for vehicle in self.vehicles]
        if vehicle_type not in types:
            return False
        here = types.index(vehicle_type)
        there = here + step
        if not 0 <= there < len(self.vehicles):
            return False
        self.vehicles[here], self.vehicles[there] = self.vehicles[there], self.vehicles[here]
        self.assign_survivors_to_vehicles()
        if reveal:   # (a drag moves the vehicle under the pointer and scrolls the scene itself)
            self.convoy_reveal = vehicle_type
        return True

    def escort_damage_percent(self, percent):
        """An ambush / horde-attack damage percentage after Armored Escort (the Tank) cut it; unchanged without it."""
        if not self.has_ability("armored_escort"):
            return percent
        return percent * (100 - ARMORED_ESCORT_DAMAGE_CUT_PCT) / 100

    def supply_run_scrap(self):
        """Extra scrap a successful search gives right now: Supply Run (the Military Cargo Truck) at the Military Base."""
        return SUPPLY_RUN_SCRAP_BONUS if self.has_ability("supply_run") and self.at_military_base() else 0

    def cold_storage_food(self):
        """Extra food a search that found food gives: Cold Storage (the Refrigerated Truck); 0 without it."""
        return COLD_STORAGE_FOOD_BONUS if self.has_ability("cold_storage") else 0

    def survivors_per_food(self):
        """How many survivors one food feeds per day: SURVIVORS_PER_FOOD, one more with Fresh Rations (the Food Truck)."""
        return SURVIVORS_PER_FOOD + (FRESH_RATIONS_SURVIVORS_PER_FOOD_BONUS if self.has_ability("fresh_rations") else 0)

    def rest_use_factor(self):
        """Multiplier on the day's food and water use on a rest day (repair, scavenge, upgrade, recover): Rest Stop (the
        Motorhome); 1.0 without it. Travel days are never reduced."""
        return REST_STOP_USE_FACTOR if self.has_ability("rest_stop") else 1.0

    def salvage_bay_scrap(self, vehicles_lost):
        """Scrap Salvage Bay (the Car Carrier Truck) gives back for this many vehicles that were just wrecked or
        abandoned; 0 without it (so also 0 when the carrier itself was one of them: call this after the removal)."""
        return SALVAGE_BAY_SCRAP * vehicles_lost if self.has_ability("salvage_bay") else 0

    def _salvage_remains(self, vehicles_lost):
        """Pay out Salvage Bay for vehicles just taken out of the convoy and say so. Call after they are removed."""
        scrap = self.salvage_bay_scrap(vehicles_lost)
        if scrap <= 0:
            return
        saved = scrap - self.gain("scrap", scrap)   # what fits in the cargo space
        if saved > 0:
            self.say(compose(("Salvage Bay: ", "good"), (f"+{scraps(saved)}", "good"), " from the remains."))

    def _clown_car_pool(self):
        """Vehicle types the Clown Car could pull out: standard, non-military, not owned (bonus vehicles stay behind their
        achievements, military ones behind the Military Base)."""
        owned = self.owned_vehicle_types()
        return random_find_types(owned)

    def _clown_car_options(self):
        """The gifts (CLOWN_CAR_GIFTS keys) that would actually help the convoy today."""
        options = []
        if self.cargo_free() > 0:
            options += ["food", "water", "scrap"]
        elif self.scrap_is_uncapped():
            options.append("scrap")   # Hidden Stash: scrap always fits
        if self.convoy_stats()["fuel_capacity"] - self.fuel > 0:
            options.append("fuel")
        if self.needs_repair():
            options.append("repair")
        if self.convoy_stats()["passengers"] - self.survivors > 0:
            options.append("survivor")
        if self.adult_count() > len(self.vehicles) and self._clown_car_pool():
            options.append("vehicle")
        return [key for key in CLOWN_CAR_GIFTS if key in options]

    def clown_car_day(self):
        """Big Top Surprise (the Clown Car): one random gift for the day, chosen by CLOWN_CAR_GIFTS weights among the gifts
        that could help (_clown_car_options). Called once a day from survival.advance_time; does nothing without the ability."""
        if not self.has_ability("clown_car") or self.status != "playing" or self.survivors <= 0:
            return
        options = self._clown_car_options()
        if not options:
            return
        kind = random.choices(options, weights=[CLOWN_CAR_GIFTS[key][0] for key in options])[0]
        low, high = CLOWN_CAR_GIFTS[kind][1]
        if kind in ("food", "water", "scrap", "fuel"):
            amount = self.scaled_yield(random.randint(low, high))
            got = amount - self.gain(kind, amount)
            if got > 0:
                self.say(compose(("Clown Car: ", "good"), (f"+{scraps(got) if kind == 'scrap' else f'{got} {kind}'}", "good"), " tumbled out."))
        elif kind == "repair":
            target = min((v for v in self.vehicles if v.health < v.stats["health"]),
                         key=lambda v: v.health / max(1, v.stats["health"]))
            pct = random.randint(low, high)
            restored = min(target.stats["health"] - target.health, max(1, int(target.stats["health"] * pct / 100 + 0.5)))
            target.health += restored
            self.say(compose(("Clown Car: ", "good"), (f"+{restored} health", "good"), f" for the {target.vehicle_type}."))
        elif kind == "survivor":
            if self.recruit_survivors(1):
                self.say(compose(("Clown Car: ", "good"), ("a stray survivor climbed aboard!", "good")))
        else:
            vehicle_type = random.choice(self._clown_car_pool())
            self.say(compose(("Clown Car: ", "good"), (f"a {vehicle_type} turned up!", "good")))
            self.take_found_vehicle(vehicle_type)   # free, damaged, needs a driver (scavenge.py)

    def water_purification_water(self):
        """Extra water a search that found water gives: Water Purification (the Mobile Laboratory); 0 without it."""
        return WATER_PURIFICATION_BONUS if self.has_ability("water_purification") else 0

    def fuel_reserve_fuel(self):
        """Extra fuel a search that found fuel gives: Fuel Reserve (the Fuel Tanker); 0 without it."""
        return FUEL_RESERVE_BONUS if self.has_ability("fuel_reserve") else 0

    def solar_charge_day(self):
        """Solar Charge (the Moon Rover): on a travel day whose weather is in config.SOLAR_CHARGE_FUEL (Clear +1, Heatwave +2)
        the convoy gets that much fuel, as much as the tanks have room for. Called once per travel day from
        travel._travel_day, after that day's weather was rolled; does nothing without the ability or in other weather."""
        amount = SOLAR_CHARGE_FUEL.get(self.weather, 0)
        if amount <= 0 or self.status != "playing" or self.survivors <= 0 or not self.has_ability("solar_charge"):
            return
        got = amount - self.gain("fuel", amount)   # what fits in the tanks
        if got > 0:
            self.say(compose((f"Solar Charge: +{got} fuel", "good"), " from the sun."))

    def scout_count(self):
        """How many Scout vehicles (Motorcycle, Dirt Bike, Scooter) are in the convoy."""
        return sum("scout" in vehicle_ability_keys(vehicle.vehicle_type) for vehicle in self.vehicles)

    def scout_avoid_chance(self):
        """Chance the convoy's scouts spot a road ambush. Each scout gets its own SCOUT_AMBUSH_AVOID_CHANCE try, so
        the total has diminishing returns: 1 - (1 - chance) ** scouts (25% / 44% / 58% with one / two / three)."""
        return 1 - (1 - SCOUT_AMBUSH_AVOID_CHANCE) ** self.scout_count()

    def scout_avoids_ambush(self, roll=None):
        """True when Scout (Motorcycle, Dirt Bike or Scooter) spots this road ambush and the convoy avoids it. More
        scouts stack with diminishing returns (see scout_avoid_chance). `roll` is a random number in [0, 1) (a test
        can pass one)."""
        if not self.has_ability("scout"):
            return False
        return (random.random() if roll is None else roll) < self.scout_avoid_chance()

    def local_knowledge_factor(self):
        """Multiplier on the chance of finding survivors or a vehicle while scavenging: Local Knowledge (the Postal Van)."""
        return LOCAL_KNOWLEDGE_FIND_FACTOR if self.has_ability("local_knowledge") else 1.0

    def ambush_negated(self, roll=None):
        """True when Experimental Armor (the Prototype) shrugs this ambush off. `roll` is a random number in [0, 1) (a test
        can pass one); a new one is drawn when it is None."""
        if not self.has_ability("experimental_armor"):
            return False
        return (random.random() if roll is None else roll) < EXPERIMENTAL_ARMOR_NEGATE_CHANCE

    def horde_slowdown_km(self):
        """Km the horde's daily advance is cut by Funeral Procession (the Hearse); 0 without it."""
        return FUNERAL_PROCESSION_HORDE_SLOWDOWN_KM if self.has_ability("funeral_procession") else 0

    def presidential_willing_bonus(self):
        """Chance added to each person's willingness to join: Presidential Authority (the Presidential Limo); 0 without it."""
        return PRESIDENTIAL_WILLING_BONUS if self.has_ability("presidential_authority") else 0.0

    def presidential_refusal_factor(self):
        """Multiplier on how often a settlement refuses the convoy: Presidential Authority; 1.0 without it."""
        return PRESIDENTIAL_SETTLEMENT_REFUSAL_FACTOR if self.has_ability("presidential_authority") else 1.0

    def presidential_join_cost_cut(self):
        """Share of each resource cost cut from a choice that takes survivors aboard: Presidential Authority; 0 without
        it, and 0 for the Criminal background (its Untrusted Reputation gets the willingness / settlement help instead)."""
        if not self.has_ability("presidential_authority") or self.has_background_trait("untrusted_reputation"):
            return 0.0
        return PRESIDENTIAL_JOIN_COST_CUT

    def child_join_chance(self, site_factor=1.0):
        """Chance each extra member of a joining group is a child: CHILD_JOIN_CHANCE times the site's factor (map_data.
        SURVIVOR_FINDS: higher at a school; 1.0 for events and other joins that are not a site find), lower with
        Curfew Patrol (the Vintage Police Car). Never above 1.0."""
        chance = CHILD_JOIN_CHANCE * site_factor
        if self.has_ability("curfew_patrol"):
            chance *= CURFEW_PATROL_CHILD_FACTOR
        return min(1.0, chance)

    def high_roller_discount(self):
        """Scrap cut from each scrap cost of a payment event choice and from an upgrade: High Roller (the Limousine); 0 without it."""
        return HIGH_ROLLER_SCRAP_DISCOUNT if self.has_ability("high_roller") else 0

    def presidential_berths(self):
        """Extra berths on the last ship: Presidential Authority; 0 without it."""
        return PRESIDENTIAL_EVAC_BERTHS if self.has_ability("presidential_authority") else 0

    def repair_cost(self):
        """Scrap one REPAIR costs: REPAIR_SCRAP_COST, less with Recovery Support (the Tow/Recovery Truck) and with the
        Corporate / Civilian background (background_rules.py), never below 1."""
        discount = RECOVERY_SUPPORT_REPAIR_DISCOUNT if self.has_ability("recovery_support") else 0
        discount += self.background_repair_discount()
        return max(1, REPAIR_SCRAP_COST - discount)

    def recovery_price(self, vehicle_type):
        """Scrap recovering this vehicle type costs right now: recovery_cost(type), less with Recovery Support and with the
        Corporate background (or the Military one for a military vehicle), never below 1."""
        discount = RECOVERY_SUPPORT_RECOVERY_DISCOUNT if self.has_ability("recovery_support") else 0
        discount += self.background_recovery_discount(vehicle_type)
        return max(1, recovery_cost(vehicle_type) - discount)

    def defense_reduction(self):
        """Percent of ambush damage absorbed by the convoy's total defense (total_defense: includes the military defense bonuses)."""
        return min(DEFENSE_REDUCTION_CAP, self.total_defense() * DEFENSE_REDUCTION_PER_POINT)

    def current_stop(self):
        """The stop the convoy is at right now."""
        return NODES[self.position]

    def can_recover_here(self):
        """Vehicles can be recovered at stops with a Truck Stop, Repair Depot or Military Installation (compared by site
        key, config.RECOVERY_SITE_KEYS, so renaming a site's display name changes nothing here). In SANDBOX MODE
        vehicles can be recovered and upgraded at any stop."""
        if getattr(self, "sandbox", False):
            return True
        return any(site in RECOVERY_SITE_KEYS for site in self.current_sites())

    def at_military_base(self):
        """True while the convoy is at the Military Base."""
        return is_military_base(self.position)

    def can_recover_type_here(self, vehicle_type):
        """True when this vehicle type can be recovered at the current stop: any stop where recovery is possible for an
        ordinary vehicle, but military vehicles only at the Military Base. SANDBOX MODE recovers anything anywhere."""
        if getattr(self, "sandbox", False):
            return True
        if not self.can_recover_here():
            return False
        return not is_military_vehicle(vehicle_type) or self.at_military_base()

    def scrap_is_uncapped(self):
        """True while Hidden Stash (the Armored Cash Truck) is in the convoy: scrap is kept in the truck's hidden
        compartments, does not count towards the cargo limit and has no upper limit."""
        return self.has_ability("hidden_stash")

    def cargo_used(self):
        """Cargo space in use: food + water + scrap, but without the scrap while Hidden Stash is active."""
        return self.food + self.water + (0 if self.scrap_is_uncapped() else self.scrap)

    def cargo_free(self):
        return max(0, self.convoy_stats()["cargo"] - self.cargo_used())

    def gain(self, resource, amount):
        """Add one resource up to the convoy's capacity. Returns how much did not fit."""
        if amount <= 0:
            return 0

        if resource == "fuel":
            room = max(0, self.convoy_stats()["fuel_capacity"] - self.fuel)
        elif resource == "scrap" and self.scrap_is_uncapped():
            room = amount   # Hidden Stash: scrap never runs out of room
        else:
            room = self.cargo_free()

        added = min(amount, room)
        setattr(self, resource, getattr(self, resource) + added)

        # Update mission progress using the amount actually collected.
        manager = getattr(self, "mission_manager", None)

        if manager and added > 0:
            manager.on_resource_collected(self, resource, added)
            manager.on_resources_changed(self)   # a "hold X" (stockpile) mission may now be met

        return amount - added

    def gain_cargo(self, found):
        """Add several cargo items, sharing limited space fairly.
        Returns the number of units that did not fit.
        """
        found = {
            resource: amount
            for resource, amount in found.items()
            if amount > 0
        }

        if self.scrap_is_uncapped() and "scrap" in found:
            # Hidden Stash: the scrap always fits; only food and water share the cargo space.
            scrap = found.pop("scrap")
            left = self.gain_cargo(found) if found else 0
            self.scrap += scrap
            manager = getattr(self, "mission_manager", None)
            if manager:
                manager.on_resource_collected(self, "scrap", scrap)
                manager.on_resources_changed(self)
            return left

        total = sum(found.values())

        if total == 0:
            return 0

        free = self.cargo_free()

        if total <= free:
            alloc = dict(found)

        else:
            alloc = {resource: 0 for resource in found}
            remaining = free

            if remaining >= len(found):
                for resource in found:
                    alloc[resource] = 1
                remaining -= len(found)

            want = {
                resource: found[resource] - alloc[resource]
                for resource in found
            }

            want_total = sum(want.values())

            if want_total > 0:
                takes = {
                    resource: remaining * want[resource] // want_total
                    for resource in found
                }

                for resource in found:
                    alloc[resource] += takes[resource]

                leftover = remaining - sum(takes.values())

                for resource in sorted(
                    found,
                    key=lambda r: found[r] - alloc[r],
                    reverse=True
                ):
                    if leftover <= 0:
                        break

                    if alloc[resource] < found[resource]:
                        alloc[resource] += 1
                        leftover -= 1

        # Award resources and update mission progress.
        manager = getattr(self, "mission_manager", None)

        for resource, amount in alloc.items():
            setattr(
                self,
                resource,
                getattr(self, resource) + amount
            )

            if manager and amount > 0:
                manager.on_resource_collected(
                    self, resource, amount
                )

        if manager and any(amount > 0 for amount in alloc.values()):
            manager.on_resources_changed(self)   # once, after every resource is in: a "hold X" mission may be met

        return total - sum(alloc.values())

    def trim_supplies(self):
        """Leave behind supplies and fuel that no longer fit after the convoy's capacity shrank. Sandbox mode keeps
        everything (its supplies are deliberately far above capacity and never lowered), so nothing is trimmed or said."""
        if getattr(self, "sandbox", False):
            return
        caps = self.convoy_stats()
        lost_cargo = 0
        excess = self.cargo_used() - caps["cargo"]
        while excess > 0:
            # Drop one unit at a time from the largest stock so no single resource is wiped out.
            kinds = ("food", "water") if self.scrap_is_uncapped() else ("food", "water", "scrap")
            resource = max(kinds, key=lambda r: getattr(self, r))
            setattr(self, resource, getattr(self, resource) - 1)
            excess -= 1
            lost_cargo += 1
        lost_fuel = max(0, self.fuel - caps["fuel_capacity"])
        self.fuel -= lost_fuel
        parts = []
        if lost_cargo:
            parts.append(f"{lost_cargo} supplies")
        if lost_fuel:
            parts.append(f"{lost_fuel} fuel")
        if parts:
            self.say(compose(("Not enough room: " + " and ".join(parts) + " left behind.", "bad")))

    def enforce_limits(self):
        """Keep the convoy consistent: a driver per vehicle, supplies within capacity, a seat per survivor."""

        for _ in range(50):
            if self.status != "playing" or self.survivors <= 0:
                break

            self.survivor_manager.sync_count(self.survivors)

            # Abandon vehicles when there aren't enough adult survivors to drive them (adults are never more than
            # the survivors, so this also covers having fewer survivors than vehicles).
            if self.vehicles and self.adult_count() < len(self.vehicles):
                if self._drop_undriven_vehicle():
                    continue
                return   # the player is choosing which vehicle to give up; abandon_picked_vehicle calls this again

            self.trim_supplies()

            # Check available passenger seats.
            seats = self.convoy_stats()["passengers"]

            if self.survivors > seats:
                extra = self.survivors - seats
                self.survivors -= extra
                self.condition_losses["seats"] = self.condition_losses.get("seats", 0) + extra   # the results screen

                self.say(compose((f"{extra} survivor(s) left: not enough seats for everyone.", "bad")))
                continue

            break

        # Synchronize survivor records with the game population.
        self.survivor_manager.sync_count(self.survivors)

        if self.survivors <= 0 or not self.vehicles:
            self.check_defeat()   # nobody left to assign
            return

        # Update vehicle assignments.
        self.assign_survivors_to_vehicles()

        self.check_defeat()

    def recover_vehicle(self, vehicle_type):
        """Recover one unowned vehicle at a Truck Stop, Repair Depot or Military Installation. It takes a day: when
        that day would cost a survivor (not enough food or water) the player is asked first (confirm_day_cost)."""
        if self.status != "playing":
            return
        if self.journey:
            self.say("Can't recover a vehicle on the road: wait until the convoy has stopped.")
            return
        if not self.can_recover_here():
            self.say("Vehicle recovery is only possible where there is a Truck Stop, Repair Depot or Military Installation.")
            return
        if vehicle_type not in VEHICLE_SPECS:
            self.say("Unknown vehicle type.")
            return
        if not self.can_recover_type_here(vehicle_type):
            self.say(f"The {vehicle_type} is a military vehicle: it can only be recovered at the Military Base.")
            return
        if vehicle_type in self.owned_vehicle_types():
            self.say(f"Your convoy already has a {vehicle_type}.")
            return
        if self.adult_count() <= len(self.vehicles):
            self.say(compose(("No spare adult survivor to drive another vehicle.", "bad")))
            return

        cost = self.recovery_price(vehicle_type)
        if self.scrap < cost:
            self.say(compose((f"Need {scraps(cost)} to recover the {vehicle_type}.", "bad")))
            return

        # Every check above must pass first: YES in the popup runs this method again from the top.
        if not self.confirm_day_cost("recover", "RECOVER VEHICLE", extra_vehicles=1,
                                     retry=lambda: self.recover_vehicle(vehicle_type)):
            return

        self.scrap -= cost
        # A vehicle that was given up earlier comes back with the upgrades it had (vehicle_upgrades).
        vehicle = Vehicle(vehicle_type, self.vehicle_upgrades.get(vehicle_type, ()))
        # Recovered vehicles are damaged and need maintenance, giving recovery a trade-off.
        vehicle.health = max(1, int(vehicle.stats["health"] * RECOVERED_VEHICLE_HEALTH))
        self.vehicles.append(vehicle)
        self.vehicles_recovered += 1
        self.selected_vehicle_type = vehicle_type
        self.assign_survivors_to_vehicles()   # a driver (and seats) for the new vehicle
        self.say(compose((f"Recovered a {vehicle_type}", "good"), f" at {self.current_location} for ",
                         (scraps(cost), "bad"), "."))
        self._achieve("on_vehicle_recovered")   # lifetime count for "Salvage Legend" (also re-checks the other counts)
        self.advance_time(1, rest=True)

    def sandbox_recoverable_types(self):
        """Vehicle types RECOVER ALL would bring in right now (sandbox mode only; empty otherwise): every listed type the
        convoy does not own. Missing adult drivers are spawned by recover_all_vehicles, so they do not limit this."""
        if not getattr(self, "sandbox", False) or self.status != "playing" or self.journey:
            return []
        owned = self.owned_vehicle_types()
        return [name for name in self.listed_vehicle_types() if name not in owned]

    def recover_all_vehicles(self):
        """SANDBOX MODE: recover every vehicle the vehicles screen lists that the convoy does not own, free and without
        spending a day, each at 70% health like a normal recovery (with the upgrades it had). Each vehicle needs an adult
        driver, so when there are not enough, new survivors are spawned until there are (children that turn up on the
        way stay as passengers). Returns how many vehicles were recovered."""
        if not getattr(self, "sandbox", False):
            return 0
        types = self.sandbox_recoverable_types()
        if not types:
            self.say("No vehicle to recover.")
            return 0
        for vehicle_type in types:
            vehicle = Vehicle(vehicle_type, self.vehicle_upgrades.get(vehicle_type, ()))
            vehicle.health = max(1, int(vehicle.stats["health"] * RECOVERED_VEHICLE_HEALTH))
            self.vehicles.append(vehicle)
        self.vehicles_recovered += len(types)
        spawned = 0
        limit = 20 + 10 * len(self.vehicles)   # a safety stop: every spawn should be an adult sooner or later
        while self.adult_count() < len(self.vehicles) and spawned < limit:
            self.survivor_manager.add_survivors(1)
            self.survivors += 1
            spawned += 1
        self.assign_survivors_to_vehicles()
        self.say(f"Sandbox: recovered {len(types)} vehicle(s)."
                 + (f" {spawned} survivor(s) joined to drive them." if spawned else ""))
        return len(types)

    # ---- Upgrades (upgrade_data.py) ----
    UPGRADE_ROAD_MESSAGE = "Can't change upgrades on the road: wait until the convoy has stopped."

    # vehicle type -> installed upgrade ids; kept when the vehicle is lost. reset() gives every run its own dict. The class default
    # is read-only, so a Game that skipped reset() fails loudly instead of sharing one dict between all games.
    vehicle_upgrades = MappingProxyType({})
    selected_upgrade = None       # id of the highlighted row on the upgrade screen (None: the first upgrade)
    upgrade_turned = None         # ((vehicle type, upgrade id), page) of the last page turn on the upgrade screen (paging.py)

    def owned_vehicle(self, vehicle_type):
        """The owned vehicle of this type (the convoy holds at most one of each), or None."""
        return next((v for v in self.vehicles if v.vehicle_type == vehicle_type), None)

    def can_upgrade_here(self):
        """True at the stops with proper facilities (the same stops vehicles are recovered at). Upgrades can be installed
        at any stop, but only here is it quick: elsewhere the work takes a day (upgrade_takes_day). Uninstalling is free
        and instant at any stop."""
        return self.can_recover_here()

    def upgrade_takes_day(self):
        """True when installing an upgrade here costs a day: at any stop without a Truck Stop, Repair Depot or Military
        Installation. At those stops it costs scrap only."""
        return not self.can_upgrade_here()

    def available_upgrades(self, vehicle_type=None):
        """The upgrades that fit the vehicle type (default: the one selected on the vehicles screen), installed or not."""
        return upgrades_for(vehicle_type or self.selected_vehicle_type)

    def selected_upgrade_id(self):
        """The highlighted upgrade of the upgrade screen: the chosen one when it fits the selected vehicle, else the first."""
        upgrades = self.available_upgrades()
        if not upgrades:
            return None
        ids = [upgrade["id"] for upgrade in upgrades]
        return self.selected_upgrade if self.selected_upgrade in ids else ids[0]

    def select_upgrade(self, upgrade_id):
        """Highlight an upgrade on the upgrade screen (nothing is installed)."""
        if upgrade_id in [upgrade["id"] for upgrade in self.available_upgrades()]:
            self.selected_upgrade = upgrade_id

    def upgrade_problem(self, upgrade_id=None):
        """Why the upgrade (default: the highlighted one) cannot be installed right now, as a message, or "" when it can."""
        if self.status != "playing":
            return "The run is over."
        if self.journey:
            return self.UPGRADE_ROAD_MESSAGE
        vehicle = self.owned_vehicle(self.selected_vehicle_type)
        if vehicle is None:
            return f"You don't own a {self.selected_vehicle_type}."
        upgrade = get_upgrade(upgrade_id or self.selected_upgrade_id())
        if upgrade is None or not vehicle.can_install(upgrade["id"]):
            if upgrade and vehicle.has_upgrade(upgrade["id"]):
                return "Already installed."
            blocker = vehicle.blocking_upgrade(upgrade["id"]) if upgrade else None
            if blocker:   # one trailer per vehicle
                return f"Uninstall the {get_upgrade(blocker)['name']} first: one trailer per vehicle."
            return "That upgrade does not fit."
        price = max(1, self.upgrade_price(upgrade) - self.high_roller_discount())   # High Roller
        if self.scrap < price:
            return f"Need {scraps(price)} for the {upgrade['name']}."
        return ""

    def install_upgrade(self, upgrade_id=None):
        """Install an upgrade (default: the highlighted one) on the selected vehicle for its scrap cost. At a stop with a
        Truck Stop, Repair Depot or Military Installation that is all it costs; at any other stop it also takes a day, and
        when that day would cost a survivor (not enough food or water) the player is asked first (confirm_day_cost).
        The vehicle's stats, the convoy totals and (for a trailer) its picture change at once. The upgrade is remembered
        for the vehicle type, so a vehicle that is abandoned and recovered later keeps it. Returns True when installed."""
        upgrade_id = upgrade_id or self.selected_upgrade_id()
        problem = self.upgrade_problem(upgrade_id)
        if problem:
            self.say(problem)
            return False
        upgrade = get_upgrade(upgrade_id)
        vehicle = self.owned_vehicle(self.selected_vehicle_type)
        takes_day = self.upgrade_takes_day()   # only away from the repair stops
        # Every check above must pass first: YES in the popup runs this method again from the top.
        if takes_day and not self.confirm_day_cost("install", "INSTALL UPGRADE",
                                                   retry=lambda: self.install_upgrade(upgrade_id)):
            return False
        price = max(1, self.upgrade_price(upgrade, vehicle.vehicle_type)   # Military Logistics: cheaper on military vehicles
                    - self.high_roller_discount())   # High Roller: 1 scrap less
        self.scrap -= price
        vehicle.install_upgrade(upgrade_id)
        self.vehicle_upgrades.setdefault(vehicle.vehicle_type, []).append(upgrade_id)
        self.assign_survivors_to_vehicles()   # more seats change who rides where
        self.say(compose((f"Installed {upgrade['name']} on the {vehicle.vehicle_type}", "good"), " for ",
                         (scraps(price), "bad"), "."))
        if takes_day:
            self.advance_time(1, rest=True)
        return True

    uninstall_pending = None      # (vehicle type, upgrade id) while the "uninstall?" popup is open

    def uninstall_problem(self, upgrade_id=None):
        """Why the upgrade (default: the highlighted one) cannot be uninstalled right now, or "" when it can."""
        if self.status != "playing":
            return "The run is over."
        if self.journey:
            return self.UPGRADE_ROAD_MESSAGE
        vehicle = self.owned_vehicle(self.selected_vehicle_type)
        if vehicle is None:
            return f"You don't own a {self.selected_vehicle_type}."
        upgrade_id = upgrade_id or self.selected_upgrade_id()
        if upgrade_id is None or not vehicle.has_upgrade(upgrade_id):
            return "Not installed."
        return ""

    def uninstall_losses(self, vehicle_type, upgrade_id):
        """What the convoy would have to leave behind if the upgrade came off: {"survivors": n, "supplies": n, "fuel": n}
        (zeros when nothing). The same rules enforce_limits applies, worked out in advance so the popup can warn."""
        out = {"survivors": 0, "supplies": 0, "fuel": 0}
        vehicle = self.owned_vehicle(vehicle_type)
        new = vehicle.stats_without(upgrade_id) if vehicle else None
        if new is None:
            return out
        caps = self.convoy_stats()
        old = vehicle.stats
        out["survivors"] = max(0, self.survivors - (caps["passengers"] - old["passengers"] + new["passengers"]))
        if not getattr(self, "sandbox", False):   # sandbox mode never trims supplies (trim_supplies)
            out["supplies"] = max(0, self.cargo_used() - (caps["cargo"] - old["cargo"] + new["cargo"]))
            out["fuel"] = max(0, self.fuel - (caps["fuel_capacity"] - old["fuel_capacity"] + new["fuel_capacity"]))
        return out

    def uninstall_text(self):
        """The message of the "uninstall?" popup: what comes off, that it is free, and anything that would be lost."""
        if not self.uninstall_pending:
            return "Uninstall this upgrade?"
        vehicle_type, upgrade_id = self.uninstall_pending
        upgrade = get_upgrade(upgrade_id)
        text = f"Remove the {upgrade['name']} from the {vehicle_type}? It costs nothing and takes no time. "
        lost = self.uninstall_losses(vehicle_type, upgrade_id)
        parts = []
        if lost["survivors"]:
            parts.append(f"{lost['survivors']} survivor(s) would leave (no seats)")
        if lost["supplies"]:
            parts.append(f"{lost['supplies']} supplies would be left behind")
        if lost["fuel"]:
            parts.append(f"{lost['fuel']} fuel would be left behind")
        if parts:
            text += "Warning: " + ", ".join(parts) + ". "
        return text + "You can install it again later."

    def request_uninstall(self, upgrade_id=None):
        """UNINSTALL UPGRADE: open the "are you sure?" popup (YES runs uninstall_upgrade, see confirm_yes)."""
        upgrade_id = upgrade_id or self.selected_upgrade_id()
        problem = self.uninstall_problem(upgrade_id)
        if problem:
            self.say(problem)
            return False
        self.uninstall_pending = (self.selected_vehicle_type, upgrade_id)
        self.ask_confirm("uninstall")
        return True

    def uninstall_upgrade(self, upgrade_id=None, vehicle_type=None):
        """Take an upgrade off a vehicle. No scrap is charged or refunded and no day passes. The upgrade is forgotten for
        the vehicle type too (vehicle_upgrades), and enforce_limits then leaves behind what no longer fits (seats, cargo,
        fuel). Reinstalling works as usual (install_upgrade). Returns True when removed."""
        if self.uninstall_pending and not upgrade_id:
            vehicle_type, upgrade_id = self.uninstall_pending
        self.uninstall_pending = None
        vehicle_type = vehicle_type or self.selected_vehicle_type
        vehicle = self.owned_vehicle(vehicle_type)
        if vehicle is None or not vehicle.has_upgrade(upgrade_id):
            return False
        upgrade = get_upgrade(upgrade_id)
        vehicle.uninstall_upgrade(upgrade_id)
        remembered = self.vehicle_upgrades.get(vehicle_type)
        if remembered and upgrade_id in remembered:
            remembered.remove(upgrade_id)
        self.say(f"Uninstalled {upgrade['name']} from the {vehicle_type}.")
        self.enforce_limits()
        return True

    def request_abandon(self, vehicle_type):
        """First call asks for confirmation; a second call on the same vehicle abandons it."""
        if self.abandon_confirm == vehicle_type:
            self.abandon_confirm = None
            self.abandon_vehicle(vehicle_type)
        else:
            self.abandon_confirm = vehicle_type

    def abandon_vehicle(self, vehicle_type):
        """Give up an owned vehicle (anywhere, no time cost, no refund). It can be recovered again later."""
        if self.status != "playing":
            return
        vehicle = next((v for v in self.vehicles if v.vehicle_type == vehicle_type), None)
        if vehicle is None:
            self.say(f"You don't own a {vehicle_type}.")
            return
        if len(self.vehicles) <= 1:
            self.say("You can't abandon your last vehicle.")
            return
        self.vehicles.remove(vehicle)
        self.say(compose((f"Abandoned the {vehicle_type}.", "bad")))
        self._salvage_remains(1)
        self.enforce_limits()

    def repair(self):
        """Repair the convoy: only while stopped at a destination, and it takes a day (the horde keeps coming). When
        that day would cost a survivor (not enough food or water) the player is asked first (confirm_day_cost)."""
        if self.status != "playing":
            return
        if self.journey:
            self.say("Can't repair on the road: wait until the convoy has stopped.")
            return
        cost = self.repair_cost()
        if self.scrap < cost:
            self.say(compose((f"Need {scraps(cost)} to repair the convoy.", "bad")))
            return
        if not self.needs_repair():
            self.say("The convoy is already in good condition.")
            return
        # Every check above must pass first: YES in the popup runs this method again from the top.
        if not self.confirm_day_cost("repair", "REPAIR", retry=self.repair):
            return
        self.scrap -= cost
        self.sound_manager.play_repair_sound()   # a short wrench sound (sound_data.REPAIR_SOUND*); only once every check above has passed
        for vehicle in self.vehicles:
            maximum = vehicle.stats["health"]
            restored = int(maximum * REPAIR_FRACTION * self.repair_multiplier(vehicle) + 0.5)   # Military: more for its own
            vehicle.health = min(maximum, vehicle.health + restored)
        self.say(compose("Used ", (scraps(cost), "bad"), " to repair ",
                         (f"{int(REPAIR_FRACTION * 100)}% of every vehicle's health", "good"), "."))
        self.improvisation_refund()   # Civilian background: some repairs give a scrap back (background_rules.py)
        self.advance_time(1, rest=True)

    def damage_vehicles(self, percent, keep_one=False, quiet=False, uniform=False, report=True, after_ambush=False):
        """Damage the convoy, then remove the vehicles that are wrecked (remove_wrecks). Returns the vehicles removed.
        `keep_one` and `quiet` are passed on, and so is `after_ambush` (the plain road ambush: a wreck's sound waits for the ambush sound).

        `percent` is a severity. By default it becomes a damage POOL: that % of the convoy's total maximum health (at
        least 1 point), dealt in hits of config.DAMAGE_HIT_SIZE (the last hit may be smaller), each hit on a random
        vehicle that is still standing. The front of the line (vehicles[0]) is likelier to be hit: the odds fall evenly
        from DAMAGE_FRONT_BIAS times at the front to 1 times at the back (the position in the whole convoy counts, wrecked
        vehicles included). A hit never takes more than the vehicle has left (the overkill is lost), so
        vehicles with more health survive longer and the convoy does not wreck together. With `uniform` (road wear)
        EVERY vehicle instead loses that % of its own maximum health (at least 1).

        game.last_damage lists [(vehicle type, points lost)] for the vehicles that were hurt. A pooled hit also logs
        them as one line unless `quiet` or `report` is off (the event result lists them itself)."""
        self.last_damage = []
        if percent <= 0 or not self.vehicles:
            return []
        if uniform:
            for vehicle in self.vehicles:
                hit = min(vehicle.health, max(1, int(vehicle.stats["health"] * percent / 100 + 0.5)))
                vehicle.health -= hit
                self.last_damage.append((vehicle.vehicle_type, hit))
            return self.remove_wrecks(keep_one=keep_one, quiet=quiet, after_ambush=after_ambush)
        total = sum(vehicle.stats["health"] for vehicle in self.vehicles)
        pool = max(1, int(total * percent / 100 + 0.5))
        count = len(self.vehicles)
        weights = {vehicle: 1 + (DAMAGE_FRONT_BIAS - 1) * (count - 1 - index) / max(1, count - 1)
                   for index, vehicle in enumerate(self.vehicles)}   # front = DAMAGE_FRONT_BIAS, back = 1
        standing = [vehicle for vehicle in self.vehicles if vehicle.health > 0]
        lost = {}   # vehicle -> points lost, in the order the vehicles were first hit
        while pool > 0 and standing:
            vehicle = random.choices(standing, weights=[weights[v] for v in standing])[0]
            hit = min(DAMAGE_HIT_SIZE, pool)
            pool -= hit
            hit = min(hit, vehicle.health)   # overkill is lost
            vehicle.health -= hit
            lost[vehicle] = lost.get(vehicle, 0) + hit
            if vehicle.health <= 0:
                standing.remove(vehicle)
        self.last_damage = [(vehicle.vehicle_type, points) for vehicle, points in lost.items() if points > 0]
        if report and not quiet and self.last_damage:
            parts = []
            for index, (kind, points) in enumerate(self.last_damage):
                parts.extend([", "] if index else [])
                parts.append((f"{kind} -{points}", "bad"))
            self.say(compose("Damage: ", *parts))
        return self.remove_wrecks(keep_one=keep_one, quiet=quiet, after_ambush=after_ambush)

    def remove_wrecks(self, keep_one=False, quiet=False, after_ambush=False):
        """Take the vehicles at 0 health out of the convoy (a wreck would still give seats, cargo, speed and a driver
        slot). Returns the removed vehicles.

        When EVERY vehicle is wrecked nothing is removed and check_defeat ends the run ("The convoy has broken down"),
        unless `keep_one` is set (the horde's attacks): then the most valuable wreck is kept running at 1 health, so
        the run ends only when no survivor is left. Unless `quiet`, each wreck is logged and the convoy is re-checked
        (enforce_limits: drivers, supplies, seats); a caller that does that itself passes quiet=True."""
        wrecked = [vehicle for vehicle in self.vehicles if vehicle.health <= 0]
        if not wrecked:
            return []
        if len(wrecked) == len(self.vehicles):
            if not keep_one:
                return []
            spared = max(wrecked, key=self._vehicle_value)
            spared.health = 1   # battered but still running
            wrecked.remove(spared)
        for vehicle in wrecked:
            self.vehicles.remove(vehicle)
            self.vehicles_wrecked = getattr(self, "vehicles_wrecked", 0) + 1   # destroyed, not abandoned: "Scorched Earth"
            if not quiet:
                self.say(compose((f"The {vehicle.vehicle_type} was wrecked and left behind.", "bad")))
        if self._say_kind != "result":   # "result" = an event choice is being resolved (travel.py): its sounds are its own (sound_data.EVENT_SOUNDS)
            self.sound_manager.play_wreck_sound(after_ambush=after_ambush)   # once, however many vehicles went (sound_data.WRECK_SOUND*)
        self._salvage_remains(len(wrecked))   # Salvage Bay (the Car Carrier Truck), unless the carrier itself was wrecked
        if wrecked and not quiet:
            self.enforce_limits()
        return wrecked

    def recruit_survivors(self, count, child_factor=1.0, children_only=False):
        """Take up to `count` people aboard (scavenging finds and event rescues both come here; `child_factor` is the
        site's multiplier on the child chance, 1.0 for everything else). Only as many join as
        there are free seats; a group of two or more is added as a family. Re-assigns drivers and seats and credits
        rescue missions with the number who actually joined. Returns how many joined (0 when there is no room); the
        caller says what happened. `children_only` makes every one of them a child (no adult, no chance roll)."""
        free_seats = max(0, self.convoy_stats()["passengers"] - self.survivors)
        joined = min(count, free_seats)
        if joined <= 0:
            return 0
        if children_only:
            self.survivor_manager.add_children(joined)
        elif joined >= 2:
            self.survivor_manager.add_family(joined, self.child_join_chance(child_factor))   # Curfew Patrol
        else:
            self.survivor_manager.add_survivors(joined)
        self.survivors += joined
        self.assign_survivors_to_vehicles()
        manager = getattr(self, "mission_manager", None)
        if manager:
            manager.on_survivors_recruited(self, joined)
        return joined

    def assign_survivors_to_vehicles(self):
        """Assign adult survivors as drivers and distribute remaining survivors as passengers."""

        survivors = self.survivor_manager.get_survivors()

        # Only survivors who can drive get a vehicle (the same rule as adult_count).
        adult_survivors = [
            survivor for survivor in survivors
            if survivor["can_drive"]
        ]

        if not survivors:
            # Nobody is left: the run is over (check_defeat says so); the vehicles are not dropped one by one.
            self.survivor_vehicles = {}
            self.check_defeat()
            return

        if self.vehicles and len(adult_survivors) < len(self.vehicles):
            # Not enough adults for every vehicle (children came along, or adults were lost): the vehicles nobody can
            # drive are abandoned, never an error. enforce_limits then also trims supplies and seats to what is left
            # and calls this again, which finds nothing more to drop.
            while self.vehicles and len(adult_survivors) < len(self.vehicles):
                if not self._drop_undriven_vehicle():
                    return   # the player picks the vehicle (popup); enforce_limits runs after the pick
            self.enforce_limits()
            return

        if not self.vehicles:
            self.survivor_vehicles = {}
            self.check_defeat()
            return

        self.survivor_vehicles = {}
        survivor_index = 0

        # Assign one adult driver to every vehicle.
        for vehicle in self.vehicles:
            survivor = adult_survivors[survivor_index]

            self.survivor_vehicles[survivor["id"]] = vehicle.vehicle_type
            survivor_index += 1

        # Collect everyone who hasn't been assigned yet.
        assigned_ids = set(self.survivor_vehicles)

        remaining_survivors = [
            survivor for survivor in survivors
            if survivor["id"] not in assigned_ids
        ]

        # Distribute remaining survivors into passenger seats.
        for vehicle in self.vehicles:
            capacity = max(0, vehicle.stats["passengers"] - 1)

            for _ in range(capacity):
                if not remaining_survivors:
                    break

                survivor = remaining_survivors.pop(0)

                self.survivor_vehicles[survivor["id"]] = vehicle.vehicle_type

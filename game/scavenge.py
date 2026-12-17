"""Scavenging of THE LAST CONVOY: the sites of a stop, the SCAVENGE popup, what each kind of site yields and the
survivors that can be found.
"""
import random

from history_log import compose   # a message that knows its good / bad parts (history_log.Marked)
from config import (SCAVENGE_CREW_BASELINE, SCAVENGE_CREW_MAX, SCAVENGE_CREW_MIN, SCAVENGE_CREW_STEP,
                    SPECIAL_SCAVENGE_CHANCE, SPECIAL_SCAVENGE_ENABLED,
                    VEHICLE_FIND_CHANCE_SCALE, VEHICLE_FIND_HEALTH, VEHICLE_SCAVENGE_ENABLED, people, scraps)
from .effect_handler import event_available
from .event_data import EVENTS
from .event_data.special_event_data import SPECIAL_SITE_EVENTS
from .event_manager import changes, snapshot
from data.map_data import RARE_FUEL, SITE_VEHICLES, SITES, SURVIVOR_FINDS
from data.vehicle_data import BONUS_VEHICLES, VEHICLE_SPECS
from .vehicle import Vehicle

# Every site key of the special-event table must be a real site (a renamed or mistyped key fails loudly, like
# config.RECOVERY_SITE_KEYS in convoy.py).
_unknown_special_sites = [key for key in SPECIAL_SITE_EVENTS if key not in SITES]
if _unknown_special_sites:
    raise ValueError(f"SPECIAL_SITE_EVENTS names sites that are not in map_data.SITES: {_unknown_special_sites}")


class ScavengeMixin:
    """A stop can hold several sites; the convoy searches one chosen site at a time (one day per search)."""
    # Vehicle finds (map_data.SITE_VEHICLES) only happen when this is True: main.setup() switches it on, because the
    # player is asked whether to take the vehicle (a popup); headless play and tests leave it off.
    vehicle_scavenging = False
    found_vehicle = None   # (vehicle type, site key) found by the search that is running, offered once it is over
    # Special survivor events (SPECIAL_SITE_EVENTS) only turn up when this is True: main.setup() switches it on, because
    # the event is a popup the player answers; headless play and tests leave it off (the balance bot never meets one).
    special_scavenging = False
    found_special_event = None   # id of the special event the search that is running turned up, opened once it is over

    def _find_special_event(self, kind):
        """Maybe turn up one of the special survivor events of this site (SPECIAL_SITE_EVENTS). The events are the same ones
        the road draws, so the story, the choices, the seat checks and the vehicle bundles are all reused. Only events that
        can fire right now are rolled (event_available: unlocked by "The Long Road Again" or sandbox, free seats, nobody of
        them aboard, a choice the convoy can pick), and nothing is rolled at a site without one. The chance is
        SPECIAL_SCAVENGE_CHANCE x Local Knowledge x Sightseers; crew size and difficulty do not change it. Returns True when
        one was found: the search then finds no vehicle (one popup after the result, never two). The event opens after the
        player dismisses the result (dismiss_result_and_offer)."""
        self.found_special_event = None
        if not (self.special_scavenging and SPECIAL_SCAVENGE_ENABLED):
            return False
        ids = SPECIAL_SITE_EVENTS.get(kind)
        if not ids:
            return False
        candidates = [event for event in EVENTS if event.get("id") in ids and event_available(self, event)]
        if not candidates:
            return False
        chance = SPECIAL_SCAVENGE_CHANCE * self.local_knowledge_factor() * self.special_event_factor()
        if random.random() >= min(1.0, chance):
            return False
        self.found_special_event = random.choice(candidates)["id"]
        self.say("Someone steps out as your crew searches.")
        return True

    def _offer_found_special_event(self):
        """Hand the event the search turned up over to the result popup (like _offer_found_vehicle): the id rides on the
        result dict ("special_event"), so it disappears with that popup if the run is restarted or loaded."""
        found, self.found_special_event = self.found_special_event, None
        result = self.event_manager.result
        if found and self.status == "playing" and result is not None:
            result["special_event"] = found

    def _find_vehicle(self, kind):
        """Maybe turn up an abandoned vehicle at this site (map_data.SITE_VEHICLES). Only types the convoy does not
        own, and only when there is a spare adult to drive it. It is offered to the player after the search
        (_offer_found_vehicle), never added by itself."""
        self.found_vehicle = None
        if not (self.vehicle_scavenging and VEHICLE_SCAVENGE_ENABLED) or kind not in SITE_VEHICLES:
            return
        chance, types = SITE_VEHICLES[kind]
        if random.random() >= chance * VEHICLE_FIND_CHANCE_SCALE * self.diff()["scavenge"] * self.local_knowledge_factor():   # Local Knowledge (the Postal Van)
            return
        owned = self.owned_vehicle_types()
        # A bonus vehicle (vehicle_data.BONUS_VEHICLES) can only turn up once an achievement has unlocked it
        # (sandbox mode lists every bonus vehicle anyway, as the vehicles screen does).
        unlocked = self.achievements.unlocked_vehicles()
        sandbox = getattr(self, "sandbox", False)
        options = [t for t in types if t not in owned and (t not in BONUS_VEHICLES or sandbox or t in unlocked)]
        if not options:
            return
        vehicle_type = random.choice(options)
        site = SITES[kind]["name"].lower()
        if self.adult_count() <= len(self.vehicles):
            self.say(compose(f"Found a {vehicle_type} at the {site}, but ", ("there is no spare adult to drive it", "bad"), "."))
            return
        self.found_vehicle = (vehicle_type, kind)
        self.say(compose((f"Found an abandoned {vehicle_type}", "good"), f" at the {site}!"))

    def _offer_found_vehicle(self):
        """Hand the vehicle the search found over to the result popup: the offer (YES / NO popup, the same one the day-cost
        question uses) opens only once the player has read the result and pressed OK (dismiss_result_and_offer), so
        nobody decides before seeing what the search brought. The type rides on the result dict ("vehicle_offer"), so it
        disappears with that popup if the run is restarted or loaded; nothing is left over in the game."""
        found, self.found_vehicle = self.found_vehicle, None
        result = self.event_manager.result
        if found and self.status == "playing" and result is not None:
            result["vehicle_offer"] = found[0]

    def dismiss_result_and_offer(self):
        """OK on a result popup (main.py): close it, and if it was a scavenge that found a vehicle, ask now whether to
        take it. Nothing is asked when the run ended, or another popup (an event) is already waiting."""
        result = self.event_result
        self.sound_manager.stop_scavenge_sound()   # the search sound fades out now instead of playing on past the popup
        self.dismiss_event_result()
        if self.status != "playing" or self.event_result or self.event_manager.active:
            return
        vehicle_type = (result or {}).get("vehicle_offer")
        if vehicle_type:
            self._ask_take_vehicle(vehicle_type)
            return
        event_id = (result or {}).get("special_event")
        if event_id:
            # The day's upkeep has passed since the roll: open it only if the convoy can still act on it.
            event = next((e for e in EVENTS if e.get("id") == event_id), None)
            if event is not None and event_available(self, event):
                self.event_manager.start_event(self, event_id, announce="Encounter")

    def _ask_take_vehicle(self, vehicle_type):
        """Open the VEHICLE FOUND popup for `vehicle_type`. The offer lives only in the popup's day_cost_pending (its "mark"
        is ("vehicle", day, type), see pending_vehicle_offer), so a save made while it waits can write it down and
        restore_vehicle_offer can open the same popup again after loading."""
        self.day_warning = None
        self.day_cost_pending = {
            "mark": ("vehicle", self.day, vehicle_type), "retry": lambda: self.take_found_vehicle(vehicle_type),
            "title": "VEHICLE FOUND",
            "text": f"You found an abandoned {vehicle_type}. It is free and takes no time, "
                    f"but it needs a driver and its upkeep uses more fuel. Take it?"}
        self.ask_confirm("daycost")

    def pending_vehicle_offer(self):
        """The vehicle type of a VEHICLE FOUND offer that is waiting for YES / NO, or None. The popup may be open, or parked
        in menu_stash while the pause menu is over it (the SAVE / LOAD page is reached through the menu, so that is where
        savegame looks). Other day-cost popups have a 5-part mark and are never mistaken for an offer."""
        if self.confirm_popup == "daycost":
            pending = self.day_cost_pending
        elif self.menu_stash and self.menu_stash.get("confirm") == "daycost":
            pending = self.menu_stash.get("day")
        else:
            return None
        mark = (pending or {}).get("mark")
        if isinstance(mark, tuple) and len(mark) == 3 and mark[0] == "vehicle":
            return mark[2]
        return None

    def restore_vehicle_offer(self, vehicle_type):
        """After loading a save that was made while an offer was waiting: open the same VEHICLE FOUND popup again.
        Returns False (and offers nothing) when it no longer makes sense: no such vehicle, already owned, no spare adult
        to drive it, or a bonus vehicle that is no longer unlocked (achievements can be reset between save and load)."""
        if (not isinstance(vehicle_type, str) or vehicle_type not in VEHICLE_SPECS or self.status != "playing"
                or vehicle_type in self.owned_vehicle_types() or self.adult_count() <= len(self.vehicles)):
            return False
        if (vehicle_type in BONUS_VEHICLES and not getattr(self, "sandbox", False)
                and vehicle_type not in self.achievements.unlocked_vehicles()):
            return False
        self._ask_take_vehicle(vehicle_type)
        return True

    def take_found_vehicle(self, vehicle_type):
        """YES: the scavenged vehicle joins the convoy for free (damaged, with the upgrades it once had). Counts as a
        recovered vehicle for this run (vehicles_recovered: "Nothing Left Behind" counts it, "Old School" is broken by it),
        but NOT towards the lifetime "Salvage Legend" count, which only counts RECOVER VEHICLE (convoy.recover_vehicle).
        NO does nothing: the vehicle is left behind."""
        if self.status != "playing" or vehicle_type in self.owned_vehicle_types():
            return False
        if self.adult_count() <= len(self.vehicles):
            self.say(compose((f"No spare adult survivor to drive the {vehicle_type}: it was left behind.", "bad")))
            return False
        vehicle = Vehicle(vehicle_type, self.vehicle_upgrades.get(vehicle_type, ()))
        low, high = VEHICLE_FIND_HEALTH
        vehicle.health = max(1, int(vehicle.stats["health"] * random.uniform(low, high)))
        self.vehicles.append(vehicle)
        self.vehicles_recovered += 1
        self.selected_vehicle_type = vehicle_type
        self.assign_survivors_to_vehicles()
        self.say(compose((f"The {vehicle_type} joined the convoy.", "good")))
        self._achieve("check")   # re-check the run counts ("Nothing Left Behind"); not the lifetime counter (Salvage Legend)
        return True

    def current_sites(self):
        """Site keys (see map_data.SITES) available at the convoy's current stop."""
        return list(self.current_stop().get("sites", []))

    def current_site(self):
        """The site key SCAVENGE will search, or None if the stop has no sites."""
        sites = self.current_sites()
        return sites[self.selected_site % len(sites)] if sites else None

    def cycle_site(self):
        """Choose the next site at this stop (no time passes)."""
        sites = self.current_sites()
        if len(sites) > 1:
            self.selected_site = (self.selected_site + 1) % len(sites)

    def find_survivors(self, chance, smallest, largest, child_factor=1.0):
        """Maybe find a group of survivors (child_factor: the site's multiplier on the child chance, see
        map_data.SURVIVOR_FINDS). Returns True if a group was found."""
        if random.random() >= chance * self.recruit_chance_factor() * self.local_knowledge_factor():   # Untrusted Reputation (background_rules.py); Local Knowledge (the Postal Van)
            return False
        group = random.randint(smallest, largest)
        joined = self.recruit_survivors(group, child_factor)   # seats, survivor records, vehicle assignment, mission credit
        left = group - joined

        if joined and left:
            self.say(compose((f"{people(joined)} joined", "good"), "; ",
                             (f"{left} more had to be left behind: no free seats.", "bad")))
        elif joined:
            self.say(compose((f"{people(joined)} joined the convoy!", "good")))
        else:
            self.say(compose(f"A group of {people(group)} wanted to join, but ", ("the convoy has no free seats", "bad"), "."))

        return True

    def start_scavenge(self):
        """SCAVENGE button / S key: open the site popup at every stop, also one with a single site (so the minimap is shown
        there too). No site is chosen yet: pick one, then confirm with the popup's SCAVENGE button (selected_site is -1 until
        then). The popup warns about the day-cost itself, and the confirmation popup follows the SCAVENGE button."""
        if self.status != "playing" or self.current_site() is None:
            return
        self.selected_site = -1   # nothing is chosen when the popup opens (SCAVENGE is greyed out until a site is picked)
        self.site_picker = True   # the popup itself warns when the convoy is overrun (ui/sites_popup.py)

    def guaranteed_find(self, kind):
        """The least food and water a search of this site kind brings in: the low end of its range, scaled by difficulty
        and crew like _search_site does, and cut to the free cargo space (food and water share it). Used so the day-cost
        warning does not fire when the search itself feeds the convoy. Flat vehicle bonuses are ignored (cautious)."""
        finds = SITES.get(kind, {}).get("finds", {})

        def least(resource):
            span = finds.get(resource)
            return self.crew_scaled(self.scaled_yield(span[0])) if span else 0

        food, water = least("food"), least("water")
        free, total = self.cargo_free(), food + water
        if total > free:   # not everything fits: split the free space in proportion (rounded down, so still a lower bound)
            food, water = (food * free // total, water * free // total) if total else (0, 0)
        return food, water

    def _scavenge_checked(self, from_picker=False):
        """Scavenge the selected site after the day-cost check (confirm_day_cost): a day that would cost survivors (the
        horde is on the convoy, or supplies run out) first opens the "are you sure?" popup; YES runs this again and it
        goes ahead. The forecast counts what the search is sure to find, so searching a food site does not warn that
        food will run out. `from_picker=True` (the SCAVENGE popup) makes NO on the confirmation reopen the picker."""
        food, water = self.guaranteed_find(self.current_site())
        if self.confirm_day_cost("scavenge", "SCAVENGE", retry=lambda: self._scavenge_checked(from_picker),
                                 extra_food=food, extra_water=water,
                                 on_cancel=self.open_site_picker if from_picker else None):
            self.scavenge()

    def select_site(self, index):
        """Pick a site in the popup (no time passes); the popup's SCAVENGE button searches it."""
        if 0 <= index < len(self.current_sites()):
            self.selected_site = index

    def scavenge_site(self, index):
        """Close the popup and search the site with this index (see current_sites), after the day-cost check."""
        self.site_picker = False
        if 0 <= index < len(self.current_sites()):
            self.selected_site = index
            self._scavenge_checked(from_picker=True)

    def close_site_picker(self):
        self.site_picker = False

    def open_site_picker(self):
        """Show the site popup again (NO on the day-cost confirmation of a search started from it)."""
        if self.status == "playing" and self.current_sites():
            self.site_picker = True

    def _capture(self, func, *args):
        """Run func(*args) and return the log lines it said (they still go to the log as well)."""
        self._outcome_lines = []
        try:
            func(*args)
        finally:
            lines, self._outcome_lines = self._outcome_lines, None
        return lines

    def scavenge(self):
        """Search the selected site: one day passes, then the finds. Ends in the same result popup as an event
        choice (what was found first, then the day's upkeep, then every change); the log gets the same lines."""
        if self.status != "playing":
            return
        # Scavenging searches the chosen site of the stop the convoy is actually at, not the one selected on the map.
        kind = self.current_site()
        if kind is None:
            self.say(f"There is nothing to scavenge at {self.current_location}.")
            return
        self.sound_manager.play_scavenge_sound()   # sound_data.SCAVENGE_SOUND*; scavenge() only runs once SCAVENGE was pressed and the day-cost question (if any) was answered YES
        before = snapshot(self)
        found = self._capture(self._search_site, kind)
        upkeep = self._capture(self.advance_time, 1, True)   # a rest day (Rest Stop)
        if self.status != "playing":
            return   # the horde caught the convoy (or everyone left): the ending popup says why
        name = SITES.get(kind, {}).get("name", "the site")
        self.event_manager.show_result(f"Scavenged: {name}", "", " ".join(found + upkeep) or "Nothing was found.",
                                       changes(before, self))
        self._offer_found_vehicle()   # a vehicle turned up: the YES / NO question follows the result popup (dismiss_result_and_offer)
        self._offer_found_special_event()   # a special survivor turned up: their event follows the result popup the same way

    def crew_factor(self):
        """Multiplier on what a search finds, from the number of survivors in the convoy (config.SCAVENGE_*): more people
        searching means more is carried back. 1.0 at the starting 8 survivors."""
        factor = 1 + (self.survivors - SCAVENGE_CREW_BASELINE) * SCAVENGE_CREW_STEP
        return max(SCAVENGE_CREW_MIN, min(SCAVENGE_CREW_MAX, factor))

    def crew_scaled(self, amount):
        """A found amount times crew_factor(), rounded (never rounds a real find down to nothing)."""
        if amount <= 0:
            return 0
        return max(1, int(amount * self.crew_factor() + 0.5))

    def _rare_fuel(self, kind):
        """The small chance of fuel at a site that mostly gives something else (map_data.RARE_FUEL); says so when it
        happens. Returns the units that did not fit in the tank."""
        if kind not in RARE_FUEL:
            return 0
        chance, smallest, largest = RARE_FUEL[kind]
        if random.random() >= chance:
            return 0
        amount = self.crew_scaled(self.scaled_yield(random.randint(smallest, largest)))
        if amount <= 0:
            return 0
        self.say(compose(("Found a little spare fuel", "good"), "."))
        return self.gain("fuel", amount)

    def _search_site(self, kind):
        """The finds of one search of a site of this kind (what each site yields is in map_data.SITES); says what happened."""
        site = SITES.get(kind)
        if site is None:
            # A site key with no data is a typo (or a new site nobody wrote data for): fail loudly.
            raise ValueError(f"No scavenging data for site key {kind!r}")
        rand = random.randint
        scaled = self.scaled_yield
        finds = site["finds"]
        left_behind = 0
        fuel = scaled(rand(*finds["fuel"])) if "fuel" in finds else 0
        cargo = {resource: scaled(rand(*span)) for resource, span in finds.items() if resource != "fuel"}
        fuel = self.crew_scaled(fuel)   # crew size: more survivors, bigger finds (the flat vehicle bonuses below are not scaled)
        cargo = {resource: self.crew_scaled(amount) for resource, amount in cargo.items()}
        fuel, cargo = self.background_scavenge_bonus(fuel, cargo, kind)   # Resource Coordination / Underworld Connections
        fuel_extra = self.fuel_reserve_fuel() if fuel > 0 else 0   # Fuel Reserve (the Fuel Tanker)
        fuel += fuel_extra
        cold_food = self.cold_storage_food() if cargo.get("food", 0) > 0 else 0   # Cold Storage (the Refrigerated Truck)
        if cold_food:
            cargo["food"] += cold_food
        pure_water = self.water_purification_water() if cargo.get("water", 0) > 0 else 0   # Water Purification (the Mobile Laboratory)
        if pure_water:
            cargo["water"] += pure_water
        if fuel > 0:
            left_behind += self.gain("fuel", fuel)
        if cargo:
            left_behind += self.gain_cargo(cargo)
        extra_scrap = self.supply_run_scrap() if (fuel > 0 or cargo) else 0   # Supply Run (the Military Cargo Truck), Military Base only
        if extra_scrap:
            left_behind += self.gain_cargo({"scrap": extra_scrap})
        if site.get("message"):
            self.say(site["message"])
        if extra_scrap:
            self.say(compose(("Supply Run: ", "good"), (f"+{scraps(extra_scrap)}", "good"), "."))
        if fuel_extra:
            self.say(compose(("Fuel Reserve: ", "good"), (f"+{fuel_extra} fuel", "good"), "."))
        if cold_food:
            self.say(compose(("Cold Storage: ", "good"), (f"+{cold_food} food", "good"), "."))
        if pure_water:
            self.say(compose(("Water Purification: ", "good"), (f"+{pure_water} water", "good"), "."))
        left_behind += self._rare_fuel(kind)
        if left_behind > 0:
            self.say(compose((f"Convoy is full: {left_behind} units left behind.", "bad")))
        found_group = kind in SURVIVOR_FINDS and self.find_survivors(*SURVIVOR_FINDS[kind])
        found_special = self._find_special_event(kind)
        if not found_group and not found_special and site.get("no_survivors"):
            self.say(site["no_survivors"])
        if not found_special:   # a special survivor's event and a found vehicle never share a search
            self._find_vehicle(kind)
        # Check the stock counts ("Well Fed", "Scrap Baron") now, before the day's upkeep eats into it; the unlock
        # message is then part of this search's result popup.
        self._achieve("check")

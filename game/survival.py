"""Survival rules of THE LAST CONVOY: difficulty, daily food and water use, the passing of days and defeat.
(Hunger, thirst and injury stages live in conditions.py; upkeep() calls them each day.)
"""
import random

from history_log import compose   # a message that knows its good / bad parts (history_log.Marked)
from config import DIFFICULTIES


class SurvivalMixin:
    """Days pass here: the horde moves, supplies are used and a run can be lost."""
    def diff(self):
        return DIFFICULTIES[self.difficulty]

    def set_difficulty(self, name):
        if name in DIFFICULTIES:
            self.difficulty = name
            if self.day == 1 and not self.journey:   # run not begun yet: the starting gap follows the difficulty
                self.apply_horde_start()
            self.say(f"Difficulty set to {name}.")

    def scaled_yield(self, amount):
        """Scale a scavenged amount by the difficulty (never rounds a real find down to nothing)."""
        if amount <= 0:
            return 0
        return max(1, int(amount * self.diff()["scavenge"] + 0.5))

    def daily_use(self, survivors=None, rest=False):
        """Whole-number food and water the convoy uses per day.

        Base use follows the survivor count (1 food per 5 survivors, 6 with Fresh Rations, 1 water per 4, 3 in a Heatwave on the road, rounded up); the
        difficulty multiplier is then applied and the result rounded, with a minimum of 1. `survivors` (default: the
        convoy's own) lets a forecast ask what the use would be with another count. `rest=True` is a rest day (repair,
        scavenge, upgrade, recover): Rest Stop (the Motorhome) then cuts the use (rest_use_factor); travel days never are.
        """
        people = self.survivors if survivors is None else survivors
        mult = self.diff()["consumption"]
        if rest:
            mult *= self.rest_use_factor()   # Rest Stop (the Motorhome)
        base_food = -(-people // self.survivors_per_food())   # Fresh Rations (the Food Truck)
        base_water = -(-people // self.survivors_per_water())   # Heatwave (weather.py)
        return max(1, int(base_food * mult + 0.5)), max(1, int(base_water * mult + 0.5))

    def supply_forecast(self, days, extra_vehicles=0, rest=False, extra_food=0, extra_water=0):
        """Replay upkeep() for `days` days on today's stock: would survivors leave because food or water runs out?
        `rest=True` replays rest days (daily_use(rest=True)), as confirm_day_cost does for repair / upgrade / recover.

        Each day the daily use (daily_use) comes off. A day is short when the stock cannot feed everyone; then, in the
        worst case, every survivor moves one stage on (fed -> hungry -> starving) and every starving / dehydrated
        survivor leaves. A day with enough supplies lets people recover only gradually, so the worst case assumes
        nobody recovers and the counts stay as they are. Fewer adults than vehicles then
        loses vehicles: this assumes the worst, that every survivor who leaves is an adult. `extra_vehicles` counts a
        vehicle about to be added. Supplies found on the way, events and horde attacks are not foreseen, except
        `extra_food` / `extra_water`: supplies that arrive before the first day's upkeep (what a scavenge is sure to find),
        so a search that feeds the convoy does not warn that food or water will run out.

        Returns None when nobody would leave, else a dict: short ("food", "water" or "food and water"), leave
        (survivors who would leave) and vehicles (vehicles that could be lost).
        """
        self.sync_conditions()
        food, water, people = self.food + extra_food, self.water + extra_water, self.survivors
        # [mild, severe] counts now, per need (worst-case simulation, so they are only ever pushed one way)
        stage = {"food": [self.conditions["hungry"], self.conditions["starving"]],
                 "water": [self.conditions["thirsty"], self.conditions["dehydrated"]]}
        empty, left = set(), 0
        for _ in range(days):
            if people <= 0:
                break
            use_food, use_water = self.daily_use(people, rest)
            short = {"food": food < use_food, "water": water < use_water}
            food, water = max(0, food - use_food), max(0, water - use_water)
            leaving = 0
            for name, counts in stage.items():
                if not short[name]:
                    continue   # enough supplies: no one gets worse (worst case: no one recovers either, see above)
                empty.add(name)
                mild, severe = counts
                leaving += severe
                counts[:] = [max(0, people - mild - severe), mild]   # everyone else moves one stage on
            leaving = min(leaving, people)
            people -= leaving
            left += leaving
            for counts in stage.values():
                counts[:] = [min(counts[0], people), min(counts[1], people)]
        if left == 0:
            return None
        vehicles = max(0, len(self.vehicles) + extra_vehicles - max(0, self.adult_count() - left))
        return {"short": " and ".join(name for name in ("food", "water") if name in empty), "leave": left,
                "vehicles": vehicles}

    def confirm_day_cost(self, action, label, extra_vehicles=0, retry=None, extra_food=0, extra_water=0, on_cancel=None):
        """For an action that takes a day (repair, upgrade, recovering a vehicle): True to go ahead.

        When that day would cost a survivor (not enough food or water, see supply_forecast) or the horde would attack
        during it (horde_attack_risk: the convoy is overrun already, or the horde moves up and reaches it that day)
        the action does not go ahead yet and False
        is returned. With `retry` (a no-argument function that does the same action again) an
        "are you sure?" popup opens (ask_confirm("daycost"), the text is in day_cost_pending["text"]); YES runs `retry`,
        which now goes ahead, NO does nothing. Without `retry` the old behaviour stays: the first press only warns in
        the log and pressing the same button again with nothing changed in between goes ahead. Any change (a day
        passing, supplies, survivors) asks again, so an old warning never counts.
        """
        forecast = self.supply_forecast(1, extra_vehicles, rest=True, extra_food=extra_food, extra_water=extra_water)   # these actions are rest days
        risk = self.horde_attack_risk()   # "certain" / "possible" / None: the horde moves first, so this looks at the day ahead (horde.py)
        overrun = risk is not None
        if forecast is None and not overrun:
            self.day_warning = None
            return True
        mark = (action, self.day, self.food, self.water, self.survivors)
        if getattr(self, "day_warning", None) == mark:
            self.day_warning = None
            return True
        parts = []   # what the popup says: the horde first, then the supplies
        if overrun:
            if self.horde <= 0:
                parts.append("The horde is on the convoy. This takes a day, so it will attack again and survivors will die.")
            elif risk == "certain":
                parts.append("The horde will reach the convoy. This takes a day, so it will attack and survivors will die.")
            else:
                parts.append("The horde may reach the convoy. This takes a day, so it may attack and survivors could die.")
        if forecast is not None:
            lost = " and a vehicle could be lost with them" if forecast["vehicles"] else ""
            who = "a survivor would leave" if forecast["leave"] == 1 else f"{forecast['leave']} survivors would leave"
            parts.append(f"{'Also, the' if overrun else 'This takes a day and the'} {forecast['short']} will run out: {who}{lost}.")
        text = " ".join(parts)
        if retry is not None:
            self.day_warning = None
            self.day_cost_pending = {
                "mark": mark, "retry": retry, "on_cancel": on_cancel, "text": f"{text} Go ahead anyway?",
                "title": ("THE HORDE MAY ATTACK" if risk == "possible" else "THE HORDE WILL ATTACK") if overrun
                         else "A SURVIVOR WILL LEAVE" if forecast["leave"] == 1 else "SURVIVORS WILL LEAVE"}   # ui/confirm_popup.py
            self.ask_confirm("daycost")
            return False
        self.day_warning = mark
        self.say(compose("Warning: ", (text, "bad"), f" Press {label} again to go ahead anyway."))
        return False

    def upkeep(self, rest=False):
        food_used, water_used = self.daily_use(rest=rest)
        food_short = self.food < food_used      # not enough to feed everyone today
        water_short = self.water < water_used
        eaten = min(self.food, food_used)       # what was really used (the stock cannot go below 0)
        drunk = min(self.water, water_used)
        self.food -= eaten
        self.water -= drunk
        # Log what was used, mentioning only what was really used (never "0 food"); a shortage is bad news, so it is red.
        used = [text for amount, text in ((eaten, f"{eaten} food"), (drunk, f"{drunk} water")) if amount > 0]
        parts = []
        if used:
            parts.append(f"{' and '.join(used)} {'is' if len(used) == 1 else 'are'} consumed.")
        if food_short or water_short:
            lacking = " and ".join(name for name, short in (("food", food_short), ("water", water_short)) if short)
            if parts:
                parts.append(" ")   # same line: only the warning is coloured red
            parts.append((f"Not enough {lacking} for everyone.", "bad"))
        if parts:
            self.say(compose(*parts))
        # Hunger / thirst stages, injuries and the survivors who leave or die of them (conditions.py).
        self.update_conditions(food_short, water_short)

    def advance_time(self, amount=1, rest=False):
        """Let days pass, one at a time (`rest=True`: rest days, which Rest Stop makes cheaper in food and water): each day the horde moves toward the convoy (it can never get past it),
        supplies are used and a horde at gap 0 attacks. Stops early if the run ends."""
        for _ in range(amount):
            if self.status != "playing":
                break
            self.day += 1
            low, high = self.horde_daily_range()
            march = random.randint(low, high)
            self.horde_km = min(self.horde_km + march, self.convoy_km)
            self.advance_horde_front(march)   # it marches on even when it is held at the convoy (horde.py)
            self.check_shore()   # the horde reached the coast: the ship sails, the run is lost
            if self.status != "playing":
                break
            self.upkeep(rest)
            if self.status == "playing":
                self.clown_car_day()   # Big Top Surprise (the Clown Car): a random gift each day, after the day's supplies are used
            self.check_horde_state()
            if self.horde <= 0 and self.status == "playing":
                self.horde_attack()   # no instant loss: the run ends when every survivor is dead (check_defeat)
                if self.status == "playing" and self.survivors > 0:
                    self._achieve("check")   # survived another day overrun: "Hold the Line" counts horde_attack_streak
            else:
                self.horde_attack_streak = 0   # the convoy got clear of the horde: the attacks start from the beginning

    def check_defeat(self):
        if self.status != "playing":
            return
        if self.survivors <= 0:
            self.end_run("lost", compose(("Every survivor has left. The convoy is empty.", "bad")))
        elif not self.vehicles:
            self.end_run("lost", compose(("The convoy has no vehicles left.", "bad")))
        elif self.convoy_stats()["health"] <= 0:
            self.end_run("lost", compose(("The convoy has broken down.", "bad")))

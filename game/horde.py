"""The horde of THE LAST CONVOY: its position, the gap to the convoy, the danger states and the zombies shown.
"""
import math
import random

from config import (HORDE_START_KM, people, APPROACHING_MIN_KM, DISTANT_MIN_KM, HORDE_ATTACK_ESCALATION, HORDE_ATTACK_MIN_FRACTION,
                    HORDE_ATTACK_SURVIVOR_KILLS, HORDE_ATTACK_VEHICLE_DAMAGE_PCT, HORDE_DAILY_ADVANCE_KM, HORDE_STATES, SHORE_WARNING_KM)
from history_log import compose   # a message that knows its good / bad parts (history_log.Marked)
from data.map_data import NODES, PACIFIC

class HordeMixin:
    """The horde and the convoy are on the same straight line: gap = convoy position - horde position."""
    @property
    def convoy_km(self):
        """The convoy's place on the line; between two stops it moves a little each travel day."""
        here = NODES[self.position]["axis"]
        journey = getattr(self, "journey", None)
        if not journey:
            return here
        return int(round(here + (journey["axis_to"] - here) * self.journey_progress()))   # whole km (progress never goes back, see travel.py)

    def horde_attack(self, scale=1.0):
        """The horde is on the convoy: it kills survivors and batters the vehicles (random hits from the damage pool; the run ends only when no
        survivor is left). Called once per day while the gap is 0. `scale` makes it smaller or bigger (kills and vehicle
        damage; the evacuation uses it for gap an event could not pay, see evacuation.py)."""
        mult = self.diff()["horde"]
        streak = getattr(self, "horde_attack_streak", 0)   # days in a row the convoy has been under attack
        kills = int((random.randint(*HORDE_ATTACK_SURVIVOR_KILLS) + streak * HORDE_ATTACK_ESCALATION) * mult * scale + 0.5)
        kills = max(1, kills, math.ceil(self.survivors * HORDE_ATTACK_MIN_FRACTION * mult * scale))
        self.horde_attack_streak = streak + 1
        pct = min(100, max(1, int(random.randint(*HORDE_ATTACK_VEHICLE_DAMAGE_PCT) * mult * scale + 0.5)))
        reduction = self.defense_reduction()
        pct = max(1, int(self.escort_damage_percent(pct * (100 - reduction) / 100) + 0.5))   # Armored Escort (the Tank)
        kills = self.horde_kills_after_crusher(kills)   # Crowd Crusher (the Monster Truck)
        # By design: zombies killed is a flavour stat, not tied to survivors actually saved (can be generous, minimum 1).
        zombies = self.defense_zombies_killed(kills, reduction)   # shown as the defense working (convoy.py)
        self.zombies_killed = getattr(self, "zombies_killed", 0) + zombies
        kills = self.horde_kills_after_defense(kills, reduction)   # defense, a little (the message shows the number after it)
        kills = min(kills, self.survivors)
        self.condition_losses["horde"] = self.condition_losses.get("horde", 0) + kills   # the results screen
        # Wrecks are removed (the last vehicle is kept running at 1 health); this method reports them and re-checks the
        # convoy itself, once the survivors are gone too.
        wrecked = len(self.damage_vehicles(pct, keep_one=True, quiet=True))
        self.survivors -= kills
        hurt = self.injure_after_attack(reduction)   # survivors the attack wounded but did not kill (conditions.py)
        self.say(compose("The horde is attacking! ", (f"{people(kills)} killed", "bad"), ", ",
                         (f"the convoy took {pct}% damage", "bad"), ".",
                         *((" ", (f"{hurt} injured.", "bad")) if hurt else ()),
                         *((" ", (f"Defense killed {zombies} zombies.", "good")) if zombies else ()),
                         *((" ", (f"{wrecked} vehicle(s) destroyed.", "bad")) if wrecked else ())))
        self.enforce_limits()

    @property
    def horde(self):
        """The gap in km between the convoy and the horde (never below 0)."""
        return max(0, int(round(self.convoy_km - self.horde_km)))

    @horde.setter
    def horde(self, gap):
        old, front = self.horde_km, self.horde_front()
        self.horde_km = self.convoy_km - gap
        self.horde_front_km = max(self.horde_km, front + (self.horde_km - old))   # an event moves the leading edge too

    # ---- the shore: the ships sail when the horde gets to the Pacific Coast ------------------------------------------
    def horde_front(self):
        """Km position of the horde's leading edge. It equals horde_km while the horde is behind the convoy; once the
        horde has caught the convoy (horde_km is held at the convoy's place) it marches on west each day, so time spent
        overrun is not recovered. Saves from before this field existed start it at horde_km."""
        return max(getattr(self, "horde_front_km", self.horde_km), self.horde_km)

    def advance_horde_front(self, km):
        """One day's march (the same roll that moves the horde, see survival.advance_time)."""
        self.horde_front_km = max(self.horde_front() + km, self.horde_km)

    def shore_km(self):
        """Axis position of the Pacific Coast."""
        return NODES[PACIFIC]["axis"]

    def shore_distance(self):
        """Km between the horde's leading edge and the coast (0 once it has arrived)."""
        return max(0, self.shore_km() - int(round(self.horde_front())))

    def check_shore(self):
        """Lose the run when the horde has reached the coast while the convoy is still on the road (the ships sail).
        Otherwise warn once when it gets close. Does nothing once the convoy is at the coast: from the evacuation on a
        horde at the gate attacks instead (evacuation.py). Called after the horde moves (survival.advance_time) and
        after an event moves it (effect_handler horde_gap)."""
        if self.status != "playing" or self.evacuation or self.convoy_km >= self.shore_km():
            return
        if self.shore_distance() <= 0:
            self.evacuation = None
            self.end_run("lost", compose(("The horde reached the Pacific Coast. ", "bad"),
                                         ("The last ship has sailed without you.", "bad")))
            return
        close = self.shore_distance() <= SHORE_WARNING_KM
        if close and not getattr(self, "shore_warned", False):
            self.say(compose("Shore warning: ", (f"the horde is {self.shore_distance()} km from the Pacific Coast!", "bad"),
                             " The ship sails when it arrives."))
        self.shore_warned = close

    def horde_state(self, gap=None):
        gap = self.horde if gap is None else gap
        if gap <= 0:
            return "Overrun"
        if gap < APPROACHING_MIN_KM:
            return "Close"
        if gap < DISTANT_MIN_KM:
            return "Approaching"
        return "Distant"

    def check_horde_state(self):
        """Announce in the log when the horde's danger state changes."""
        new, old = self.horde_state(), self.last_horde_state
        if new == old:
            return
        if HORDE_STATES.index(new) > HORDE_STATES.index(old):
            self.say(compose("Horde warning: ", (f"the horde is now {new}!", "bad")))
        else:
            self.say(compose("You are pulling ahead: ", (f"the horde is now {new}.", "good")))
        self.last_horde_state = new

    def zombie_count(self):
        """How many zombies to show in the convoy screen's background; follows the real gap."""
        gap = self.horde
        if gap >= DISTANT_MIN_KM:
            return 0
        if gap <= 0:
            return 18
        if gap < APPROACHING_MIN_KM:
            return 6 + int((APPROACHING_MIN_KM - gap) / APPROACHING_MIN_KM * 7)
        return 2 + int((DISTANT_MIN_KM - gap) / (DISTANT_MIN_KM - APPROACHING_MIN_KM) * 4)

    def horde_daily_range(self):
        mult = self.diff()["horde"]
        low, high = HORDE_DAILY_ADVANCE_KM
        low, high = max(1, int(low * mult + 0.5)), max(1, int(high * mult + 0.5))
        slow = self.horde_slowdown_km()   # Funeral Procession (the Hearse)
        return max(0, low - slow), max(0, high - slow)

    def horde_attack_risk(self):
        """Would a day that passes now (a rest day, a scavenge) bring a horde attack? The horde moves first and attacks
        when the gap is then 0 (survival.advance_time), so the gap that matters is the one AFTER today's advance.
        Returns "certain" (even the smallest advance closes the gap, which includes being overrun already),
        "possible" (only a bigger advance does) or None."""
        gap = self.horde
        low, high = self.horde_daily_range()
        if gap <= low:
            return "certain"
        if gap <= high:
            return "possible"
        return None

    def horde_start_km(self):
        """The starting gap in km for the current difficulty."""
        return self.diff().get("horde_start_km", HORDE_START_KM)

    def apply_horde_start(self):
        """Put the horde at the starting gap behind the convoy and sync the announced danger state to it."""
        start = self.horde_start_km()
        self.horde_km = NODES[self.position]["axis"] - start
        self.horde_front_km = self.horde_km
        self.shore_warned = False
        self.last_horde_state = self.horde_state(start)

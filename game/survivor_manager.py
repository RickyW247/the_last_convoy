# The Last Convoy
# Survivor population manager

import random

from .survivor_priority import PRIORITY_MODES
from .survivor_data import SPECIAL_SURVIVORS, SPECIAL_SERIES
from .survivor_generator import (
    generate_survivor,
    generate_survivors,
    generate_children,
    generate_family,
    generate_special_survivor,
    generate_special_family,
)


class SurvivorManager:

    def __init__(self, starting_count=0):
        """Initialize the survivor population."""

        if starting_count < 0:
            raise ValueError(
                "Starting count cannot be negative."
            )

        self.survivors = generate_survivors(starting_count)
        self.priority = None   # the survivor priority mode (survivor_priority.PRIORITY_MODES); None: losses are fully random

    @property
    def count(self):
        """Return the current number of survivors."""

        return len(self.survivors)

    def add_survivors(self, amount):
        """Add newly recruited individual survivors."""

        if amount < 0:
            raise ValueError(
                "Amount cannot be negative."
            )

        new_survivors = generate_survivors(amount)
        self.survivors.extend(new_survivors)

        return new_survivors

    def add_children(self, amount):
        """Add a group of children only (every one is a child, no adult comes with them)."""

        if amount < 0:
            raise ValueError(
                "Amount cannot be negative."
            )

        children = generate_children(amount)
        self.survivors.extend(children)

        return children

    def add_family(self, size, child_chance=None):
        """Add a family group sharing one surname (child_chance: the chance each extra member is a child; None: the default)."""

        family = generate_family(size) if child_chance is None else generate_family(size, child_chance)
        self.survivors.extend(family)

        return family

    def _present_special_keys(self):
        """Return keys of special survivors currently in the convoy.

        Matched by the record's special_key, never by name, so a normal
        survivor who happens to share a special's name does not count.
        """

        return {
            s["special_key"]
            for s in self.survivors
            if s.get("is_special") and s.get("special_key")
        }

    def get_available_special_keys(self):
        """Return keys of special survivors not currently in the convoy."""

        present = self._present_special_keys()

        return [key for key in SPECIAL_SURVIVORS if key not in present]

    def add_special_survivor(self, key=None):
        """Add a special survivor (random available one if no key given).

        Each special survivor can only be in the convoy once at a time.
        Returns the new survivor, or None if none are available.
        """

        available = self.get_available_special_keys()

        if key is None:
            if not available:
                return None
            key = random.choice(available)
        elif key not in available:
            return None

        survivor = generate_special_survivor(key)
        self.survivors.append(survivor)

        return survivor

    def convert_to_special(self, survivor_id, key):
        """Turn the survivor record with this id into the special survivor `key`.

        The fixed identity (name, gender, age, child / driver flags, series) comes from generate_special_survivor; the
        record keeps its own id and any extra fields other modules added to it (conditions). Used by the special
        survivor events, so the game's survivor count stays in step with the records. Returns the record, or None when
        the id is unknown or that special survivor is already in the convoy.
        """

        if key not in self.get_available_special_keys():
            return None

        record = self.get_survivor(survivor_id)

        if record is None:
            return None

        identity = generate_special_survivor(key)
        identity.pop("id")
        record.update(identity)

        return record

    def _remaining_in_series(self, series_key):
        """Return how many members of a series are not in the convoy."""

        present = self._present_special_keys()

        return sum(
            1
            for key in SPECIAL_SERIES[series_key]["members"]
            if key not in present
        )

    def get_available_special_series(self, size=1):
        """Return series keys with at least `size` members not aboard."""

        return [
            series_key
            for series_key in SPECIAL_SERIES
            if self._remaining_in_series(series_key) >= size
        ]

    def add_special_family(self, series_key=None, size=None):
        """Add members of one series as a group.

        series_key: which series (random eligible one if None).
        size: how many members to add (random picks from those not
              already aboard). If None, every remaining member is added.

        Members already in the convoy are never duplicated. The family
        is only added if the remaining members of the series are at
        least `size`. Returns the list of newly added survivors, or an
        empty list if the series is unknown or too few members remain.
        """

        if size is not None and size < 1:
            raise ValueError(
                "Family size must be at least 1."
            )

        needed = 1 if size is None else size
        available = self.get_available_special_series(needed)

        if series_key is None:
            if not available:
                return []
            series_key = random.choice(available)
        elif series_key not in available:
            return []

        family = generate_special_family(
            series_key,
            exclude_keys=self._present_special_keys(),
            size=size,
        )
        self.survivors.extend(family)

        return family

    def set_priority(self, mode):
        """Choose who is lost last (a key of PRIORITY_MODES, or None for fully random). Returns True when it was set."""
        if mode is not None and mode not in PRIORITY_MODES:
            return False
        self.priority = mode
        return True

    def _is_protected(self, survivor):
        """True when the priority mode keeps this survivor for last. Only the chosen group is protected: in the "children"
        and "adults" modes a special survivor is no different from a regular one."""
        if self.priority == "special":
            return bool(survivor.get("is_special"))
        if self.priority == "children":
            return bool(survivor.get("is_child"))
        if self.priority == "adults":
            return not survivor.get("is_child")
        return False

    def remove_survivors(self, amount):
        """Remove survivors: the ones the priority mode does not protect go first, at random; the protected ones are lost
        only when no one else is left (no mode: a fully random selection)."""

        if amount < 0:
            raise ValueError(
                "Amount cannot be negative."
            )

        if amount > self.count:
            raise ValueError(
                "Cannot remove more survivors than exist."
            )

        shuffled = random.sample(self.survivors, self.count)
        shuffled.sort(key=self._is_protected)   # stable: unprotected first, random inside each group
        removed = shuffled[:amount]

        removed_ids = {
            survivor["id"] for survivor in removed
        }

        self.survivors = [
            survivor
            for survivor in self.survivors
            if survivor["id"] not in removed_ids
        ]

        return removed

    def sync_count(self, target_count):
        """Synchronize survivor records with the game's survivor count."""

        if target_count < 0:
            raise ValueError("Survivor count cannot be negative.")

        difference = target_count - self.count

        if difference > 0:
            self.add_survivors(difference)
        elif difference < 0:
            self.remove_survivors(-difference)

    def get_survivors(self):
        """Return a copy of the active survivor list."""

        return self.survivors.copy()

    def get_survivor(self, survivor_id):
        """Find a survivor by unique ID."""

        for survivor in self.survivors:
            if survivor["id"] == survivor_id:
                return survivor

        return None

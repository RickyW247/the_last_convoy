"""Validated reward application for completed missions."""

from .effect_handler import RESOURCE_FIELDS, apply_effects, free_seats
from history_log import note as toned   # a note that knows whether it is good or bad news (history_log.Marked)


def apply_rewards(game, rewards):
    """Validate and apply mission rewards; return readable reward notes.

    Survivors only join if there are free seats. The ones who do not fit are never dropped silently: they are owed to
    the convoy (MissionManager.owe_survivors) and join as soon as a seat opens, and a note says so.
    """
    notes = []
    owed = 0

    for reward in rewards or []:
        if not isinstance(reward, dict):
            continue

        kind = reward.get("type")
        amount = reward.get("amount", 0)

        if not isinstance(amount, int) or isinstance(amount, bool):
            continue

        if amount < 0:
            continue

        if kind == "resource":
            if reward.get("resource") not in RESOURCE_FIELDS:
                continue

        elif kind == "survivors":
            fits = min(amount, free_seats(game))
            owed += amount - fits
            if fits <= 0:
                continue
            reward = dict(reward, amount=fits)   # only the people who fit join now

        else:
            continue

        notes.extend(apply_effects(game, [reward]))

    if owed:
        who = "1 survivor" if owed == 1 else f"{owed} survivors"
        manager = getattr(game, "mission_manager", None)
        if manager is not None:
            manager.owe_survivors(owed)
            notes.append(toned(f"No free seat: {who} will join when a seat opens", "bad"))
        else:
            notes.append(toned(f"No free seat: {who} could not join", "bad"))

    return notes

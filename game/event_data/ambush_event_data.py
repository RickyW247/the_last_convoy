"""The events of a road ambush (merged into EVENTS by the event_data package). Data only.

These carry "trigger": "ambush": they are never drawn as ordinary travel events, only when a road ambush happens on
the way (travel._travel_day), and they take the place of the old automatic ambush damage. Every one has a fight /
flee / sacrifice style choice set and always one choice that needs nothing (a penalty), so it can always be shown.
Currently: highway_ambush (the big one), ambush_raiders, ambush_swarm.
"""

AMBUSH_EVENTS = [
    {
        "id": "highway_ambush",
        "trigger": "ambush",
        "weight": 2,
        "title": "Highway Ambush",
        "description": "Hostile scavengers attack from behind wrecked cars as zombies close in.",
        "choices": [
            {
                "label": "Ram through the barricade",
                "outcome": "You escape under fire, smashing vehicles and wasting fuel. Some survivors may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 25, "defense": True},
                    {"type": "resource", "resource": "fuel", "amount": -12},
                    {"type": "injury", "amount": 2, "defense": True},
                ]
            },
            {
                "label": "Retreat and take a detour",
                "outcome": "The convoy escapes the ambush but loses valuable distance.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -18},
                    {"type": "resource", "resource": "food", "amount": -5},
                    {"type": "horde_gap", "amount": -20}
                ]
            },
            {
                "label": "Sacrifice a vehicle as a decoy",
                "requires": {"vehicles_at_least": 2},
                "outcome": "The attackers fall on the abandoned wreck while the rest of the convoy slips through.",
                "effects": [
                    {"type": "vehicle_loss"},
                ],
            },
        ]
    },
    {
        "id": "ambush_raiders",
        "trigger": "ambush",
        "weight": 5,
        "title": "Raiders on the Road",
        "description": "Armed raiders block the road ahead and open fire from behind a pair of wrecks. The convoy has seconds to decide.",
        "choices": [
            {
                "label": "Fight them off",
                "outcome": "The convoy fights its way through. Defense soaks up part of the damage, people are hurt, and the raiders' stash is yours.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 15, "defense": True},
                    {"type": "survivors", "amount": -2, "defense": True},
                    {"type": "resource", "resource": "scrap", "amount": 4},
                    {"type": "injury", "amount": 3, "defense": True},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Floor it",
                "outcome": "The convoy bolts through a hail of bullets, burning fuel and shedding supplies. Some survivors may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 4, "defense": True},
                    {"type": "resource", "resource": "fuel", "amount": -5},
                    {"type": "resource", "resource": "food", "amount": -3},
                    {"type": "resource", "resource": "water", "amount": -3},
                    {"type": "injury", "amount": 1, "defense": True},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Sacrifice a vehicle as a decoy",
                "requires": {"vehicles_at_least": 2},
                "outcome": "The raiders swarm the abandoned vehicle while the rest of the convoy slips away.",
                "effects": [
                    {"type": "vehicle_loss"},
                ],
            },
        ],
    },
    {
        "id": "ambush_swarm",
        "trigger": "ambush",
        "weight": 4,
        "title": "A Swarm on the Highway",
        "description": "A mass of zombies spills onto the road from a burning pile-up. The noise of the engines draws more every second.",
        "choices": [
            {
                "label": "Cut through them",
                "outcome": "The convoy ploughs through the swarm. Defense keeps the worst off the vehicles, but someone is dragged out of a window. Some survivors may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 12, "defense": True},
                    {"type": "survivors", "amount": -1, "defense": True},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Reverse and find another way",
                "outcome": "The drivers back out and take a long loop around. It costs fuel and time, but nobody is hurt.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -6},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Abandon a vehicle as bait",
                "requires": {"vehicles_at_least": 2},
                "outcome": "The swarm follows the noise of the abandoned vehicle while the rest of the convoy drives away.",
                "effects": [
                    {"type": "vehicle_loss"},
                    {"type": "horde_gap", "amount": 6},
                ],
            },
        ],
    },
]

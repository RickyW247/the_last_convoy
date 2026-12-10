"""The scripted events of the final Pacific evacuation (merged into EVENTS by the event_data package (__init__.py)). Data only.

These events carry "trigger": "evacuation" and weight 0: EventManager.start_for_arrival never draws them, and
game/evacuation.py opens them by id with EventManager.start_event, in this order: evac_gate, evac_quota, evac_boarding.
The "requires" of an evacuation event is NOT checked when it is opened.

evac_quota is a two-stage event: its choices only pick HOW to pay for berths ("method" + "next_event"), no effects are
applied yet; EventManager then swaps in evac_berths ("trigger": "evacuation_stage", so the evacuation's own sequence
never opens it) whose choices are built from the live numbers (berths, survivors, what the convoy can pay). The price
of a berth per method is BERTH_PRICES at the bottom of this file (event_data re-exports it); event_manager.prepared_event builds the stage.
"""

EVACUATION_EVENTS = [
    {
        "id": "evac_gate",
        "trigger": "evacuation",
        "weight": 0,
        "title": "The Port Gate",
        "description": "The Pacific at last. Floodlights burn over a port walled in with shipping containers, and one ship rides at the quay with its engines turning. A militia garrison holds the gate and is turning most convoys away: the ship has room for only so many, and the guards decide who even reaches the dock.",
        "choices": [
            {
                "label": "Pay the garrison's entry toll",
                "payment": True,
                "outcome": "The captain counts the supplies twice, then waves the convoy through onto the quay.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -6},
                    {"type": "resource", "resource": "food", "amount": -4},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Show them the ambulance",
                "requires": {"vehicle": "Ambulance"},
                "outcome": "The garrison's medic recognises the red cross and the wounded are rushed to the front. The harbour master releases three more berths for the convoy.",
                "effects": [
                    {"type": "injury", "amount": -2},
                    {"type": "berths", "amount": 3},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Ram through the container wall",
                "outcome": "The convoy smashes through. The guards scatter, but not before the vehicles are battered and some survivors are hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 15, "defense": True},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Talk your way in",
                "outcome": "Hours of arguing at the gate finally earn a pass, and the horde gets hours closer.",
                "effects": [
                    {"type": "horde_gap", "amount": -8},
                ],
            },
        ],
    },
    {
        "id": "evac_quota",
        "trigger": "evacuation",
        "stage": "berth_method",   # EventManager adds the berth numbers to the description and the prices to the labels
        "weight": 0,
        "title": "The Harbour Master's Quota",
        "description": "The ship is an old container carrier refitted for passengers, and the harbour master is rationing places with a clipboard. The convoy may have more people than the ship has room for. The quota is not up for debate, unless you can make it worth his while. First decide what you are willing to pay with; how many places you buy comes next.",
        "choices": [
            {
                "label": "Pay with supplies",
                "method": "resource",
                "next_event": "evac_berths",
                "effects": [],
            },
            {
                "label": "Fight the horde for berths (pay with vehicle health)",
                "method": "health",
                "next_event": "evac_berths",
                "effects": [],
            },
            {
                "label": "Pay with vehicles",
                "method": "vehicle",
                "next_event": "evac_berths",
                "effects": [],
            },
            {
                "label": "Accept the quota",
                "outcome": "You take the places you have been given and ask no more.",
                "effects": [],
            },
        ],
    },
    {
        "id": "evac_berths",
        "trigger": "evacuation_stage",   # opened only by evac_quota, never by the evacuation sequence or the random draw
        "stage": "berth_count",          # the real choices are built by EventManager (see berth_offers)
        "weight": 0,
        "title": "How Many Places?",
        "description": "The harbour master licks his pencil and waits.",
        "hint": "A deckhand mutters that the loading will not be quiet: whatever the horde does next, fuel and scrap are what buy time on the quay, so do not spend everything here.",
        "choices": [   # fallback only; replaced when the stage opens
            {
                "label": "Keep the places you have",
                "outcome": "You ask for nothing more.",
                "effects": [],
            },
        ],
    },
    {
        "id": "evac_boarding",
        "trigger": "evacuation",
        "weight": 0,
        "title": "Loading Under Fire",
        "description": "Boarding has barely begun when the sirens start: the horde has found the port. Dust and noise roll in from the east gate while the crew shout for the gangway to be cleared. Whoever is still on the quay when the ropes come off stays on the mainland.",
        "choices": [
            {
                "label": "Hold the gate with the convoy",
                "outcome": "The vehicles form a wall across the gate and take the brunt of it. People are hurt, but the front of the horde is held.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 20, "defense": True},
                    {"type": "injury", "amount": 4, "defense": True},
                    {"type": "horde_gap", "amount": 12},
                ],
            },
            {
                "label": "Burn fuel to lure them away",
                "payment": True,
                "outcome": "A burning fuel dump on the far side of the port draws the horde away from the gangway.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -10},
                    {"type": "horde_gap", "amount": 15},
                ],
            },
            {
                "label": "Barricade the quay with scrap",
                "payment": True,
                "outcome": "Piles of scrap and dragged-out containers slow the leading zombies.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -4},
                    {"type": "horde_gap", "amount": 10},
                ],
            },
            {
                "label": "Run for the gangway",
                "outcome": "Everyone sprints for the ship. Some trip, and the horde gains ground.",
                "effects": [
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
        ],
    },
]


# What one extra ship berth costs in the harbour master's quota (evac_quota -> evac_berths). Nothing is hard-coded per
# event any more: the number of berths a player may buy is only limited by what the convoy can pay.
#   resource: per berth, food / water / scrap (fractions are rounded up for the whole purchase) and horde gap in km.
#   health:   per berth, % damage to every vehicle (the convoy's defense can soften it), survivors injured and gap in km.
#             The convoy must keep at least `keep_health` % of its health after the damage.
#   vehicle:  each vehicle handed over frees `berths_each` places and costs `horde` km of gap (the last vehicle is never given up).
BERTH_PRICES = {
    "resource": {"food": 1.5, "water": 1.5, "scrap": 1.0, "horde": 2},
    "health": {"damage_pct": 4, "injuries": 1, "horde": 4, "keep_health": 5},
    "vehicle": {"berths_each": 3, "horde": 4},
}

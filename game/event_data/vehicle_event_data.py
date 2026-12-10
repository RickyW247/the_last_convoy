"""Events that need a vehicle or give you one (merged into EVENTS by the event_data package (__init__.py)). Data only.

Two kinds, all drawn like ordinary travel events ("trigger" None):
- Vehicle-owner events: the event fires only while the convoy owns a certain vehicle type ("requires": {"vehicle": ...}):
  ambulance_callout and ambulance_checkpoint (Ambulance), tow_truck_wreck (Tow/Recovery Truck).
- Vehicle-gain / vehicle-loss events: people or a vehicle join or leave the convoy through a "vehicle_gain" or
  "vehicle_loss" effect (effect_handler.py):
  - family_minivan, retired_couple_motorhome, church_group_bus: a group arrives WITH its vehicle ("vehicle_gain" with
    "crew"); if the convoy owns that vehicle type already, the people still come (in free seats) without it and the
    choice shows its "outcome_no_vehicle" text;
  - rare_intact_vehicle, rare_stranded_driver: a vehicle is given or found (needs a spare driver and an unowned type);
  - rare_beyond_repair, rare_warlord_toll: a vehicle is abandoned or handed over ("vehicle_loss", needs 2+ vehicles).
  The "rare_" events have the very low weight 0.3.
"""

VEHICLE_EVENTS = [
    {
        "id": "family_minivan",
        "weight": 0.8,
        "title": "A Family and Their Minivan",
        "description": "A minivan with a cracked windscreen idles on the shoulder, stickers still on the rear window. A father waves the convoy down; his wife and two kids watch from the back seats. They have a full tank of fumes and a map with no safe road marked on it, and they would rather travel with company.",
        "choices": [
            {
                "label": "Welcome the family aboard",
                "payment": True,
                "outcome_no_vehicle": "The family squeezes into the convoy and the father hands over his keys. Their minivan is the same as one you already have, so it stays behind. Four more mouths to feed.",
                "outcome": "The family pulls in behind the column. The minivan adds seats and room for luggage, and four more mouths to feed.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "vehicle_gain", "vehicle": "Minivan", "health": 0.8, "crew": 4},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Trade spare fuel for their supplies",
                "payment": True,
                "outcome": "You hand over some jerry cans to their minivan. The father thanks you and turns the family south.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 1},
                    {"type": "resource", "resource": "water", "amount": 1},
                    {"type": "resource", "resource": "fuel", "amount": -5},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Drive on",
                "outcome": "The minivan's headlights shrink in the mirror.",
                "effects": [],
            },
        ],
    },
    {
        "id": "retired_couple_motorhome",
        "weight": 0.5,
        "title": "The Retirees' Motorhome",
        "description": "A motorhome with a faded 'Grand Tour 2019' decal sits across two lanes. A retired couple sit on folding chairs beside it, a kettle on a camping stove. They have the stove, a freezer full of old stock and no plans except 'west'.",
        "choices": [
            {
                "label": "Let them join the convoy",
                "payment": True,
                "outcome_no_vehicle": "The couple leave their motorhome with its twin in the convoy and climb aboard with their kettle and a freezer bag of food. There is no room for the freezer itself.",
                "outcome": "They lock up the motorhome and pull in at the back. It is slow and a bit roomy, but it has beds and a working freezer.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "resource", "resource": "fuel", "amount": 2},
                    {"type": "vehicle_gain", "vehicle": "Motorhome", "health": 0.7, "crew": 2},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Raid their freezer and move on",
                "outcome": "They hand over what they can spare, grumbling about the rudeness of the young.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Wave and keep driving",
                "outcome": "The kettle was still whistling when the road bent out of sight.",
                "effects": [],
            },
        ],
    },
    {
        "id": "church_group_bus",
        "weight": 0.4,
        "title": "A Bus Full of Hymns",
        "description": "A city bus is parked in a church lot, painted over in prayer slogans. A deacon steps out and says his congregation has driven for nine days on faith and one tank of diesel. They would like to travel with the convoy, if the convoy will have them.",
        "choices": [
            {
                "label": "Take the whole congregation aboard",
                "payment": True,
                "outcome_no_vehicle": "The congregation leaves its bus by the church and files into your column, singing. It is a lot of people, but also a lot of hands.",
                "outcome": "They file back onto the bus singing. It is a lot of people, but it is also a lot of hands, and the deacon knows how to fix an engine.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "vehicle_repair", "amount": 6},
                    {"type": "vehicle_gain", "vehicle": "City Bus", "health": 0.7, "crew": 10},
                    {"type": "horde_gap", "amount": -15},
                ],
            },
            {
                "label": "Share some provisions and send them on",
                "payment": True,
                "outcome": "The deacon blesses the convoy, and the bus rolls off in another direction.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -3},
                    {"type": "resource", "resource": "water", "amount": -3},
                    {"type": "vehicle_repair", "amount": 3},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Decline politely",
                "outcome": "You tell the deacon there is not enough to go round. He says he understands.",
                "effects": [],
            },
        ],
    },
    {
        "id": "ambulance_callout",
        "weight": 5,
        "requires": {"vehicle": "Ambulance"},
        "title": "Medics Wanted",
        "description": "The ambulance's old radio crackles with a call for medics. Wounded survivors are sheltering in a collapsed overpass nearby. Without a vehicle that can carry stretchers, nobody else would stop.",
        "choices": [
            {
                "label": "Send the ambulance to treat and collect them",
                "requires": {"free_seats_at_least": 1},   # nobody to take aboard with every seat full
                "payment": True,
                "outcome": "The ambulance crew patches up the worst of them and brings two survivors back to the convoy.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": -3},
                    {"type": "resource", "resource": "food", "amount": -2},
                    {"type": "survivors", "amount": 2},
                    {"type": "injury", "amount": 2, "defense": False},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Treat the worst case and leave",
                "requires": {"free_seats_at_least": 1},   # nobody to take aboard with every seat full
                "payment": True,
                "outcome": "One badly hurt traveller is stabilised and climbs aboard. The others wave you on.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": -2},
                    {"type": "survivors", "amount": 1},
                    {"type": "injury", "amount": 1, "defense": False},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Keep driving",
                "outcome": "The radio goes quiet behind you. Nobody talks for a while.",
                "effects": [],
            },
        ],
    },
    {
        "id": "ambulance_checkpoint",
        "weight": 3,
        "requires": {"vehicle": "Ambulance"},
        "title": "The Red Cross Checkpoint",
        "description": "A makeshift militia checkpoint blocks the road, but the guards stare at the ambulance at the head of your column. One of them has a cough that sounds bad.",
        "choices": [
            {
                "label": "Treat the guards",
                "payment": True,
                "outcome": "The guards are grateful. They send the convoy off with supplies and salvage from their stockpile.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": -2},
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "scrap", "amount": 3},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Show the red cross and drive through",
                "outcome": "The barrier is lifted and the convoy passes without a word. The guards even wave it onto a cleared road that saves a day.",
                "effects": [
                    {"type": "horde_gap", "amount": -2},
                    {"type": "shorten", "amount": 1},
                ],
            },
            {
                "label": "Turn around and take another road",
                "outcome": "You avoid the checkpoint, but the detour costs a day.",
                "effects": [
                    {"type": "delay", "amount": 1},
                ],
            },
        ],
    },
    {
        "id": "tow_truck_wreck",
        "weight": 4,
        "requires": {"vehicle": "Tow/Recovery Truck"},
        "title": "A Wreck Worth Hauling",
        "description": "A heavy wreck lies across both lanes, its hull full of salvage. Nobody else could shift it, but the tow truck could.",
        "choices": [
            {
                "label": "Haul it aside and strip it",
                "outcome": "The tow truck drags the wreck clear and the crew strips it of scrap and fuel.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 6},
                    {"type": "resource", "resource": "fuel", "amount": 3},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Tow it just enough to pass",
                "outcome": "A quick pull clears a gap and the convoy squeezes through.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
        ],
    },
    {
        "id": "rare_intact_vehicle",
        "weight": 0.3,
        "requires": {"random_vehicle_slot": True},
        "title": "A Vehicle Left Behind",
        "description": "Beside a collapsed roadblock sits a vehicle that looks almost untouched, keys still in the ignition. Somebody left in a hurry, and a few scrap parts might be all it needs to run.",
        "choices": [
            {
                "label": "Patch it up and add it to the convoy",
                "payment": True,
                "outcome": "The crew spends hours coaxing the engine to life. The convoy has a new vehicle.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -6},
                    {"type": "vehicle_gain", "health": 0.7},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Strip it for scrap",
                "outcome": "You take everything useful and leave the shell behind.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 5},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Leave it",
                "outcome": "It could be a trap, and there is no driver to spare. The convoy rolls on.",
                "effects": [],
            },
        ],
    },
    {
        "id": "rare_stranded_driver",
        "weight": 0.3,
        "requires": {"random_vehicle_slot": True},
        "title": "A Driver's Last Gift",
        "description": "A weak, dehydrated driver flags down the convoy beside a vehicle that still runs fine. They cannot go on, and they offer you the keys if somebody will share food and water with them.",
        "choices": [
            {
                "label": "Share supplies and take the keys",
                "payment": True,
                "outcome": "The driver rests, presses the keys into your hand and wishes the convoy luck. You have a new vehicle.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -2},
                    {"type": "resource", "resource": "water", "amount": -2},
                    {"type": "vehicle_gain"},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Wish them luck",
                "outcome": "You cannot spare the supplies. The driver watches the convoy leave.",
                "effects": [],
            },
        ],
    },
    {
        "id": "rare_beyond_repair",
        "weight": 0.3,
        "requires": {"vehicles_at_least": 2, "health_below": 55},
        "title": "Beyond Repair",
        "description": "One vehicle is coughing smoke and shedding parts. The mechanics say it can be saved, but only with a lot of scrap, and only just. Otherwise it is slowing the whole column.",
        "choices": [
            {
                "label": "Spend scrap to keep it running",
                "payment": True,
                "outcome": "The crew rebuilds what they can. It will hold, for now.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -10},
                    {"type": "vehicle_repair", "amount": 25},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Strip it and abandon it",
                "outcome": "The most damaged vehicle is stripped for parts and left on the roadside.",
                "effects": [
                    {"type": "vehicle_loss"},
                    {"type": "resource", "resource": "scrap", "amount": 3},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
        ],
    },
    {
        "id": "rare_warlord_toll",
        "weight": 0.3,
        "requires": {"vehicles_at_least": 3},
        "title": "The Warlord's Toll",
        "description": "Armed riders block the road. Their leader says the road costs a vehicle, and points at the most battered one in your column. He is offering a share of his stockpile for it, or he will take what he wants.",
        "choices": [
            {
                "label": "Hand over a vehicle",
                "outcome": "The riders drive the vehicle away and leave crates of supplies behind.",
                "effects": [
                    {"type": "vehicle_loss"},
                    {"type": "resource", "resource": "food", "amount": 8},
                    {"type": "resource", "resource": "water", "amount": 8},
                    {"type": "resource", "resource": "scrap", "amount": 6},
                    {"type": "resource", "resource": "fuel", "amount": 6},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Pay in supplies",
                "payment": True,
                "outcome": "He takes food, water and scrap, and lets the column pass.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -6},
                    {"type": "resource", "resource": "water", "amount": -6},
                    {"type": "resource", "resource": "scrap", "amount": -6},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Run the gauntlet",
                "outcome": "Gunfire rakes the column as it speeds past. Every vehicle takes damage, but none are lost. Some survivors may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 12, "defense": True},
                    {"type": "injury", "amount": 4, "defense": True},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
        ],
    },
]

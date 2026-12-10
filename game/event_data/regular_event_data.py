"""The ordinary travel events (merged into EVENTS by the event_data package). Data only.

These have no "trigger": EventManager.start_for_arrival draws them by weight at a stop. Many "require" a situation
(low fuel / water, a small horde gap, plenty of scrap, ...) and fire only then; see the quick reference in
event_data/__init__.py for the fields and effect types, and the other *_event_data.py files for the vehicle,
background, ambush, mission, evacuation and special survivor events.
"""

REGULAR_EVENTS = [
    {
        "id": "roadside_cache",
        "weight": 5,
        "title": "A Roadside Cache",
        "description": "A half-hidden supply crate sits beside an abandoned car. It might be useful, but checking it will take time and care.",
        "choices": [
            {
                "label": "Search the crate",
                "outcome": "The crate held a few useful supplies.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Take only the scrap",
                "outcome": "You strip the crate quickly and get back on the road.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Leave it alone",
                "outcome": "The convoy moves on without risking a detour.",
                "effects": [],
            },
        ],
    },
    {
        "id": "stranded_traveller",
        "weight": 2,
        "title": "A Stranded Traveller",
        "description": "A weary traveller flags down the convoy. They offer to help, but ask for supplies in return.",
        "choices": [
            {
                "label": "Share food and water",
                "requires": {"free_seats_at_least": 1},   # nobody to take aboard with every seat full
                "payment": True,
                "outcome": "The traveller joins the convoy, grateful for the help.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -1},
                    {"type": "resource", "resource": "water", "amount": -1},
                    {"type": "survivors", "amount": 1},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Ask them to repair a vehicle",
                "outcome": "They trade a little scrap for a quick repair job.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -1},
                    {"type": "vehicle_repair", "amount": 8},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Wish them luck and leave",
                "outcome": "You keep your supplies and continue west.",
                "effects": [],
            },
        ],
    },
    {
        "id": "blocked_highway",
        "weight": 3,
        "title": "A Blocked Highway",
        "description": "Wrecked cars and a collapsed barrier block the highway. Clearing a path could save fuel, but the noise may draw nearby zombies.",
        "choices": [
            {
                "label": "Clear a narrow path",
                "obstacle": "wreckage",
                "outcome": "The convoy squeezes through, but the work costs precious time.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 1},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Force through the wreckage",
                "obstacle": "wreckage",
                "outcome": "The convoy pushes through the debris and several vehicles take damage. Someone may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 5, "defense": True},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Take a longer detour",
                "outcome": "You avoid the wreckage, but the detour delays the convoy by a day.",
                "effects": [{"type": "delay", "amount": 1}],
            },
        ],
    },
    {
        "id": "abandoned_gas_station",
        "weight": 4,
        "title": "An Abandoned Gas Station",
        "description": "A roadside gas station stands silent, with a few pumps still intact. The forecourt looks exposed, but fuel is running low.",
        "choices": [
            {
                "label": "Drain the remaining fuel",
                "outcome": "You recover a small amount of fuel before getting back on the highway.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 4},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Search the shop",
                "outcome": "The shelves yield a little food and water, but the search takes time.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Keep moving",
                "outcome": "You leave the station untouched and preserve your lead.",
                "effects": [],
            },
        ],
    },
    {
        "id": "overturned_delivery_truck",
        "weight": 3,
        "title": "An Overturned Delivery Truck",
        "description": "A delivery truck lies on its side beside the road. Its cargo may still be useful, but the wreck is unstable and exposed.",
        "choices": [
            {
                "label": "Salvage the cargo",
                "outcome": "You recover packaged food and water, though the search delays the convoy.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "water", "amount": 1},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Strip useful parts",
                "outcome": "The crew removes a few reusable parts without searching the cargo.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 3},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Leave the wreck",
                "outcome": "You avoid the risk and continue west.",
                "effects": [],
            },
        ],
    },
    {
        "id": "small_town_survivors",
        "settlement": True,   # Criminal: Untrusted Reputation, the town sometimes will not deal with the convoy
        "weight": 2,
        "title": "Survivors in a Small Town",
        "description": "A few residents wave from a boarded-up shop. They have supplies, but are afraid the horde will reach the town soon.",
        "choices": [
            {
                "label": "Bring two people aboard",
                "requires": {"free_seats_at_least": 1},   # nobody to take aboard with every seat full
                "payment": True,
                "outcome": "Two residents joins the convoy after a quick exchange of supplies.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -2},
                    {"type": "resource", "resource": "water", "amount": -2},
                    {"type": "survivors", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Trade for supplies",
                "payment": True,
                "outcome": "You trade scrap for the residents' spare food and water.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -1},
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Do not stop",
                "outcome": "You signal that you cannot risk a stop and keep the convoy moving.",
                "effects": [],
            },
        ],
    },
    {
        "id": "makeshift_repair_stop",
        "weight": 3,
        "title": "A Makeshift Repair Stop",
        "description": "A mechanic has set up a temporary workshop in a roadside garage. They can help, but need parts and time to work.",
        "choices": [
            {
                "label": "Pay for a repair",
                "payment": True,
                "outcome": "The mechanic uses spare parts to restore some convoy health.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -2},
                    {"type": "vehicle_repair", "amount": 12},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Ask for spare parts only",
                "outcome": "You trade time for a small bundle of reusable scrap.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Skip the workshop",
                "outcome": "You leave before the stop can slow the convoy down.",
                "effects": [],
            },
        ],
    },
    {
        "id": "zombies_on_the_road",
        "weight": 3,
        "title": "Zombies Across the Road",
        "description": "A cluster of zombies has gathered around abandoned vehicles ahead. The convoy must choose between speed, caution, and taking damage.",
        "choices": [
            {
                "label": "Push through quickly",
                "outcome": "The convoy breaks through the cluster, but vehicles are battered in the process. Someone may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 8, "defense": True},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Move quietly around them",
                "outcome": "The convoy avoids the worst of the danger, losing a day on a cautious route.",
                "effects": [{"type": "delay", "amount": 1}],
            },
            {
                "label": "Use supplies to distract them",
                "payment": True,
                "outcome": "You sacrifice food to draw the zombies away from the road.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
        ],
    },
    {
        "id": "rural_farmstead",
        "weight": 2,
        "title": "A Quiet Farmstead",
        "description": "A rural farmstead appears undisturbed. The fields may provide food, but the crew cannot be sure the buildings are safe.",
        "choices": [
            {
                "label": "Search the pantry",
                "outcome": "You find preserved food and bottled water inside the farmhouse.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 1},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Collect scrap from the outbuildings",
                "outcome": "You recover a few useful metal parts from abandoned equipment.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Avoid the property",
                "outcome": "You decide the risk is not worth taking and continue west.",
                "effects": [],
            },
        ],
    },
    {
        "id": "damaged_bridge",
        "weight": 3,
        "title": "A Damaged Bridge",
        "description": "A narrow bridge crosses a swollen river. Part of the railing is gone, and the convoy must decide whether to risk the crossing or find another route.",
        "choices": [
            {
                "label": "Cross carefully",
                "obstacle": "structure",
                "outcome": "The drivers guide the vehicles over one at a time. The crossing is slow, giving the horde time to close in.",
                "effects": [
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Reinforce the bridge first",
                "obstacle": "structure",
                "payment": True,
                "outcome": "The crew uses scrap to brace the weakest section before crossing, costing time but reducing the risk.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Take the river road detour",
                "outcome": "The convoy avoids the bridge, but the rough detour damages the vehicles and costs a day.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 4, "defense": True},
                    {"type": "delay", "amount": 1},
                ],
            },
        ],
    },
    {
        "id": "engine_fire",
        "weight": 2,
        "title": "Engine Fire",
        "description": "Smoke pours from an engine. Flames spread as the horde approaches.",
        "choices": [
            {
                "label": "Stop and fight the fire",
                "payment": True,
                "outcome": "You extinguish the flames, but repairs cost precious supplies and time.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -12},
                    {"type": "resource", "resource": "water", "amount": -6},
                    {"type": "horde_gap", "amount": -10}
                ]
            },
            {
                "label": "Keep driving",
                "outcome": "The fire spreads through the engine compartment. Some survivors may be burned.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 30, "defense": True},
                    {"type": "resource", "resource": "fuel", "amount": -10},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -12}
                ]
            }
        ]
    },
    {
        "id": "contaminated_supplies",
        "weight": 3,
        "title": "Contaminated Supplies",
        "description": "Your stored water smells foul. Some food may also be spoiled.",
        "choices": [
            {
                "label": "Discard everything suspicious",
                "outcome": "You eliminate the risk but lose vital supplies.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": -15},
                    {"type": "resource", "resource": "food", "amount": -8}
                ]
            },
            {
                "label": "Keep the supplies",
                "outcome": "The survivors consume the questionable provisions. One survivor becomes seriously ill and is unable to continue travelling, but the remaining supplies are preserved.",                
                "effects": [
                    {"type": "survivors", "amount": -2},
                    {"type": "resource", "resource": "water", "amount": -3},
                    {"type": "resource", "resource": "food", "amount": -5},
                    {"type": "horde_gap", "amount": -8}
                ]
            }
        ]
    },
    {
        "id": "broken_axle",
        "weight": 3,
        "title": "Broken Axle",
        "description": "A loaded vehicle suffers a catastrophic axle failure on the highway.",
        "choices": [
            {
                "label": "Repair it with scrap",
                "payment": True,
                "outcome": "The improvised repair gets you moving, but supplies are depleted.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -6},
                    {"type": "horde_gap", "amount": -12},
                    {"type": "vehicle_repair", "amount": 10}
                ]
            },
            {
                "label": "Keep moving regardless",
                "outcome": "Metal grinds against the road as the damaged vehicles deteriorate. Someone may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 25, "defense": True},
                    {"type": "resource", "resource": "fuel", "amount": -10},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -10}
                ]
            },
            {
                "label": "Abandon it",
                "outcome": "You leave the damaged vehicle behind, and the remaining convoy continues moving.",
                "effects": [
                    {"type": "vehicle_loss"},
                ]
            }
        ]
    },
    {
        "id": "desperate_rescue",
        "weight": 2,
        "title": "Desperate Rescue",
        "description": "Four survivors are trapped on a car roof surrounded by zombies.",
        "choices": [
            {
                "label": "Rescue them",
                "requires": {"free_seats_at_least": 1},   # nobody to take aboard with every seat full
                "payment": True,
                "outcome": "You save four people, but the rescue drains supplies and damages the convoy. Some of the rescued are wounded.",
                "effects": [
                    {"type": "survivors", "amount": 4},
                    {"type": "resource", "resource": "food", "amount": -8},
                    {"type": "resource", "resource": "water", "amount": -8},
                    {"type": "resource", "resource": "fuel", "amount": -5},
                    {"type": "vehicle_damage_pct", "amount": 20, "defense": True},
                    {"type": "injury", "amount": 2},
                    {"type": "horde_gap", "amount": -15}
                ]
            },
            {
                "label": "Leave them behind",
                "outcome": "You escape safely, haunted by the screams fading behind you.",
                "effects": [
                    {"type": "horde_gap", "amount": 5}
                ]
            }
        ]
    },
    {
        "id": "abandoned_medical_clinic",
        "weight": 4,
        "title": "An Abandoned Medical Clinic",
        "description": "The convoy spots an abandoned medical clinic beside the road. Its doors are partly open, and the shelves may still contain useful supplies. Searching the building could take valuable time.",
        "choices": [
            {
                "label": "Search the storage rooms",
                "outcome": "The crew searches the clinic and discovers some preserved food and bottled water. Anyone injured is treated with the clinic's supplies.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "water", "amount": 3},
                    {"type": "injury", "amount": -2},
                    {"type": "horde_gap", "amount": -8}
                ],
            },
            {
                "label": "Salvage equipment",
                "outcome": "You recover useful metal equipment and spare parts from the abandoned clinic.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 3},
                    {"type": "horde_gap", "amount": -4}
                ],
            },
            {
                "label": "Leave the clinic",
                "outcome": "The convoy decides not to risk spending time inside the building.",
                "effects": [],
            },
        ],
    },
    {
        "id": "stranded_fuel_tanker",
        "weight": 3,
        "title": "A Stranded Fuel Tanker",
        "description": "A damaged fuel tanker sits abandoned on the roadside. Some fuel may remain inside, but the tanker looks unstable and the surrounding area is exposed.",
        "choices": [
            {
                "label": "Recover the remaining fuel",
                "outcome": "The crew carefully transfers some remaining fuel into the convoy's storage tanks.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 10},
                    {"type": "horde_gap", "amount": -12}
                ],
            },
            {
                "label": "Salvage the tanker",
                "outcome": "You strip away useful metal components and leave the remaining fuel behind.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 4},
                    {"type": "horde_gap", "amount": -4}
                ],
            },
            {
                "label": "Avoid the tanker",
                "outcome": "The convoy keeps its distance from the unstable tanker and continues down the highway.",
                "effects": [],
            },
        ],
    },
    {
        "id": "rainwater_collection",
        "weight": 5,
        "title": "Rainwater Collection",
        "description": "After a night of heavy rain, the convoy discovers several large rainwater collection barrels beside an abandoned property. The water looks usable, but nobody knows how clean it really is.",
        "choices": [
            {
                "label": "Collect and filter the water",
                "outcome": "The crew spends time filtering the collected rainwater before filling the convoy's containers.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": 8},
                    {"type": "horde_gap", "amount": -8}
                ],
            },
            {
                "label": "Collect the water quickly",
                "outcome": "You gather the available water quickly, but the delay allows the horde to get closer.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": 5},
                    {"type": "horde_gap", "amount": -4}
                ],
            },
            {
                "label": "Leave the water behind",
                "outcome": "The crew decides the water is not worth the risk and continues travelling.",
                "effects": [],
            },
        ],
    },
    {
        "id": "family_in_need",
        "weight": 3,
        "title": "A Family in Need",
        "description": "A family stands beside a broken-down car on the roadside. They have been travelling for days and are running out of supplies. They ask whether the convoy can help them.",
        "choices": [
            {
                "label": "Bring the family aboard",
                "requires": {"free_seats_at_least": 1},   # nobody to take aboard with every seat full
                "payment": True,
                "outcome": "The family joins the convoy, grateful for the chance to survive. Your supplies will now need to stretch further.",
                "effects": [
                    {"type": "survivors", "amount": 3},
                    {"type": "resource", "resource": "food", "amount": -1},
                    {"type": "resource", "resource": "water", "amount": -1},
                    {"type": "horde_gap", "amount": -8}
                ],
            },
            {
                "label": "Give them some supplies",
                "payment": True,
                "outcome": "You share some provisions with the family and help them continue their journey.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -3},
                    {"type": "resource", "resource": "water", "amount": -3},
                    {"type": "horde_gap", "amount": -4}
                ],
            },
            {
                "label": "Continue without stopping",
                "outcome": "The convoy continues west, leaving the family behind.",
                "effects": [],
            },
        ],
    },
    {
        "id": "emergency_radio_transmission",
        "weight": 4,
        "title": "Emergency Radio Transmission",
        "description": "Static crackles through the convoy's radio. A faint voice breaks through, repeating a desperate message asking for help. The signal appears to be coming from somewhere nearby, but its exact location is unclear.",
        "choices": [
            {
                "label": "Follow the signal",
                "requires": {"free_seats_at_least": 1},   # nobody to take aboard with every seat full
                "outcome": "The convoy follows the transmission and discovers a small group of survivors hiding nearby. They agree to join you, although the detour delays the journey.",
                "effects": [
                    {"type": "survivors", "amount": 4},
                    {"type": "delay", "amount": 1}   # the detour: one more day on the road (food, water and the horde's advance follow from the day)
                ],
            },
            {
                "label": "Respond over the radio",
                "outcome": "You respond without leaving the highway. The survivors provide useful information about a nearby supply location before the signal disappears.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "scrap", "amount": 2},
                    {"type": "horde_gap", "amount": -8}
                ],
            },
            {
                "label": "Ignore the transmission",
                "outcome": "The convoy switches off the radio and continues west. Whatever was broadcasting is left behind.",
                "effects": [],
            },
        ],
    },
    {
        "id": "the_bottleneck",
        "weight": 4,
        "title": "The Bottleneck",
        "description": "The convoy approaches a narrow mountain pass littered with abandoned vehicles. The road ahead offers an opportunity to slow the pursuing horde, but the crew will need to make a decision quickly.",
        "choices": [
            {
                "label": "Block the road behind you",
                "payment": True,
                "outcome": "The crew builds a makeshift barricade from abandoned vehicles and debris. The horde slows as it struggles through the obstruction.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -3},
                    {"type": "horde_gap", "amount": 12}
                ],
            },
            {
                "label": "Push the convoy to maximum speed",
                "outcome": "Engines roar as every driver pushes their vehicle to its limits. The convoy gains considerable distance and saves a day on the road, but burns through precious fuel.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -8},
                    {"type": "shorten", "amount": 1}
                ],
            },
            {
                "label": "Take a slow, quiet route",
                "outcome": "The convoy takes a longer, quieter route through the pass. Progress is slow, but the horde gradually falls further behind.",
                "effects": [
                    {"type": "horde_gap", "amount": 2}
                ],
            },
        ],
    },
    {
        "id": "endless_traffic_jam",
        "weight": 3,
        "title": "The Endless Traffic Jam",
        "description": "The convoy rounds a bend and encounters miles of abandoned vehicles packed tightly across the highway. With wreckage blocking every lane, the drivers struggle to find a way through. The noise of engines and crashing metal echoes across the landscape. Somewhere behind you, the horde is getting closer.",
        "choices": [
            {
                "label": "Force your way through",
                "obstacle": "wreckage",
                "outcome": "The convoy smashes through the gridlocked vehicles. Several vehicles suffer heavy damage, but the convoy makes reasonable progress. Someone may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 25, "defense": True},
                    {"type": "injury", "amount": 1, "defense": True},
                    {"type": "horde_gap", "amount": -5}
                ],
            },
            {
                "label": "Search for a way around",
                "outcome": "The drivers take a rough alternative route around the traffic jam. The detour takes longer than expected and costs the convoy a day.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 10, "defense": True},
                    {"type": "delay", "amount": 1}
                ],
            },
            {
                "label": "Wait for a gap and move carefully",
                "outcome": "The convoy waits too long for a clear passage. By the time everyone gets moving, two days have been lost.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 2, "defense": True},
                    {"type": "delay", "amount": 2}
                ],
            },
        ],
    },
    {
        "id": "running_on_fumes",
        "weight": 6,
        "requires": {"fuel_below": 15},
        "title": "Running on Fumes",
        "description": "Every gauge in the convoy is hovering near empty. Smoke rises from a camp just off the road, and a line of rusting wrecks sits in a lay-by ahead.",
        "choices": [
            {
                "label": "Trade scrap for fuel",
                "payment": True,
                "outcome": "The camp's mechanic weighs your scrap and fills a few cans in return.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -4},
                    {"type": "resource", "resource": "fuel", "amount": 6},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Siphon the wrecks",
                "outcome": "It is slow, dirty work, but the tanks are not all dry.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 3},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Press on and hope",
                "outcome": "The convoy keeps its lead and its fingers crossed.",
                "effects": [],
            },
        ],
    },
    {
        "id": "dry_wells",
        "weight": 6,
        "requires": {"water_below": 6},
        "title": "Dry Wells",
        "description": "The water cans are nearly empty. A ruined farm ahead has an old hand pump in the yard, seized with rust, and a muddy pond behind the barn.",
        "choices": [
            {
                "label": "Fix the pump",
                "payment": True,
                "outcome": "A few scrap parts later, clean water runs again.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -2},
                    {"type": "resource", "resource": "water", "amount": 8},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Boil pond water",
                "outcome": "It tastes awful, but it is wet and it will not kill anyone.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": 3},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Move on",
                "outcome": "Nobody wants to spend the time. The convoy rolls on thirsty.",
                "effects": [],
            },
        ],
    },
    {
        "id": "horde_close_call",
        "weight": 5,
        "requires": {"horde_below": 15},
        "title": "Too Close for Comfort",
        "description": "Dust rises on the horizon behind the convoy. The horde is much closer than anyone would like, and the drivers want orders now.",
        "choices": [
            {
                "label": "Drop scrap as a barricade",
                "payment": True,
                "outcome": "Piles of scrap and a dragged-out wreck slow the leading zombies.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -3},
                    {"type": "horde_gap", "amount": 8},
                ],
            },
            {
                "label": "Burn fuel in a flat-out sprint",
                "payment": True,
                "outcome": "Engines scream and the gap widens, along with the fuel bill.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -5},
                    {"type": "horde_gap", "amount": 6},
                ],
            },
            {
                "label": "Fight a rearguard action",
                "outcome": "The rear vehicles hold the road, but they take a beating. Some survivors may be hurt.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 6, "defense": True},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": 4},
                ],
            },
        ],
    },
    {
        "id": "scrap_trader",
        "weight": 4,
        "requires": {"scrap_at_least": 8},
        "title": "A Roadside Trader",
        "description": "A lone trader with a laden handcart spots the convoy's stacked scrap and waves you down. He wants metal, and he has food, water and fuel to give for it.",
        "choices": [
            {
                "label": "Scrap for food and water",
                "payment": True,
                "outcome": "He counts the scrap twice, then hands over sealed rations and jugs of water.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -6},
                    {"type": "resource", "resource": "food", "amount": 5},
                    {"type": "resource", "resource": "water", "amount": 5},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Scrap for fuel",
                "payment": True,
                "outcome": "Two jerry cans change hands and the trader grins at his bargain.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -4},
                    {"type": "resource", "resource": "fuel", "amount": 5},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Decline politely",
                "outcome": "You keep your scrap and your schedule.",
                "effects": [],
            },
        ],
    },
]

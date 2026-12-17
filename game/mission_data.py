
"""
Data-driven mission definitions for THE LAST CONVOY.

Each mission contains:
- id: Unique mission identifier.
- title: Mission name.
- description: Mission briefing.
- prerequisites: Mission IDs that must be completed first.
- objectives: List of objectives to complete.
- rewards: Rewards granted upon completion.
- failure_conditions: Conditions that cause mission failure (a failed mission stays failed for the run):
    {"type": "vehicle_lost", "vehicle": name, "from_stage": n, optional "reason": text}: the convoy no longer owns that
      vehicle (destroyed, abandoned or given up) while the mission is at stage n (0-based) or later. Use the stage AFTER
      the one whose event hands the vehicle out. (MissionManager.check_failures)
    {"type": "event_failed", "event_id": id, optional "reason": text}: that mission event was resolved with a risky choice
      whose roll went wrong. (MissionManager.on_event_resolved)

Multi-stage missions: instead of "objectives", give a mission a "stages" list. Each stage is a dict with "title",
"description", "objectives" and optional "rewards" (paid when that stage is done). Stages are played in order; the
mission's own "rewards" are paid after the last one. The missions screen shows the current stage's objectives (see
MissionManager._stage_view). Mission events (mission_event_data.py) are tied in with an "event" objective.

A stage may add "reveals": "launch_pad": that secret map stop (map_data.show_launch_pad) is added to the map when the stage starts
(MissionManager._set_stage, so also when a save is loaded at or after that stage; savegame.load_into shows it before it checks stops).
An event objective may add "at_node_flag": it only opens while the convoy is at a stop whose map_data node has that flag.

Supported objective types:
- collection: Collect a specified amount of fuel, food, water, or scrap.
- destination: Reach a specific map stop ("stop_id"), any of several
  ("stop_ids"), or any stop at least "min_axis" km along the Start-to-Pacific
  line. Use "min_axis" for stops some map layouts let the player bypass: it
  also counts every later stop, so a bypassed or already-passed stop can
  never make the mission impossible.
  A destination objective may also use "node_flag": "military_base" (any stop whose map_data node has that flag).
- rescue: Recruit a specified number of survivors.
- vehicle: HOLD a vehicle type ("vehicle": a name from vehicle_data.VEHICLE_SPECS) in the convoy right now. A level
  like stockpile: it is lost again if the vehicle is.
- travel: complete "target" journeys (arrivals at a stop) while the stage is active. With "vehicle", only journeys on
  which the convoy owns that vehicle type count.
- event: a dedicated mission event ("event_id", an event of mission_event_data.py). It opens at the next stop once every
  other objective of the stage is met, and is done when the player resolves it with a choice that is not
  "declines_mission". Declining ("not now") brings it back at the next stop.
  An event objective may add "escorts": a special survivor key the event brings aboard. Once that objective is met, the
  mission fails at once if the survivor leaves, even before the stage with the escort objective starts.
  Any objective may add "guards": a special survivor key kept aboard while that objective is still open (the mission
  fails if he leaves). Once it is met he is free to go: Rocket Man's launch pad event lifts him off ("rocket_load" effect).
- stockpile: HOLD at least "target" of a resource ("resource": fuel, food, water or scrap) in the convoy at the same
  time as every other objective of the mission. Not cumulative: progress is the amount currently held (capped at the
  target), so it falls again when the resource is spent, and spending what was collected does not count.
- deliver: decided when the run ends (like escort): the objective is met when the run is WON and everything it lists holds
  at that moment, otherwise the mission FAILS (MissionManager.on_run_ended). It never blocks the stage's "event" objective.
    "vehicle": a vehicle type that must still be in the convoy
    "children": at least this many children must have boarded the ship
    "special_any": [special survivor keys]: at least one of them must have boarded, optionally only when "if_flag" is set
      ("if_flag": the "mission_flag" of an event choice, see mission_event_data.py); "group": how the failure text names them
- escort: keep the special survivor "special" (a key of survivor_data.SPECIAL_SURVIVORS) in the convoy until the run ends.
  The mission FAILS the moment that survivor is no longer aboard (left, died or was lost), and the objective is met only
  when the run ends with the survivor still aboard (MissionManager.on_run_ended: the Pacific evacuation succeeded). It never
  blocks the stage's "event" objective from opening (MissionManager.pending_event_ids ignores it).
"""

# The Travelling Circus: survivor_data.SPECIAL_SERIES["the_travelling_circus"]["members"] (the clown car's twelve).
CIRCUS_CREW = ("circus_bubbles", "circus_felix", "circus_ruby", "circus_bruno", "circus_luna", "circus_dizzy",
               "circus_bella", "circus_sparky", "circus_rosie", "circus_twinkle", "circus_buttons", "circus_charlie")

MISSIONS = [
    {
        "id": "fuel_run",
        "title": "Fuel Run",
        "description": (
            "Fuel is running dangerously low. Scavenge enough fuel "
            "to keep the convoy moving before the horde catches up."
        ),
        "prerequisites": [],
        "objectives": [
            {
                "type": "collection",
                "resource": "fuel",
                "target": 20,
            }
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "food",
                "amount": 10,
            }
        ],
        "failure_conditions": [],
    },
    {
        "id": "stockpile_supplies",
        "title": "Stockpile Supplies",
        "description": (
            "The survivors need food and clean water. Gather enough "
            "supplies to prepare the convoy for the journey ahead."
        ),
        "prerequisites": [],
        "objectives": [
            {
                "type": "collection",
                "resource": "food",
                "target": 15,
            },
            {
                "type": "collection",
                "resource": "water",
                "target": 10,
            },
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "fuel",
                "amount": 10,
            },
            {
                "type": "resource",
                "resource": "scrap",
                "amount": 5,
            },
        ],
        "failure_conditions": [],
    },
    {
        "id": "reach_safe_haven",
        "title": "Reach Safe Haven",
        "description": (
            "A radio transmission mentions a possible safe haven "
            "nearby. Push on to City 3, or the road around it, and investigate."
        ),
        "prerequisites": ["fuel_run"],
        "objectives": [
            {
                "type": "destination",
                "min_axis": 310,
                "target": 1,
                "description": "Reach City 3 (or the road around it)",
            }
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "food",
                "amount": 10,
            },
            {
                "type": "resource",
                "resource": "water",
                "amount": 10,
            },
        ],
        "failure_conditions": [],
    },
    {
        "id": "rescue_the_lost",
        "title": "Rescue the Lost",
        "description": (
            "A desperate distress call comes from survivors stranded "
            "near the highway. Find and recruit three people."
        ),
        "prerequisites": [],
        "objectives": [
            {
                "type": "rescue",
                "target": 3,
            }
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "food",
                "amount": 15,
            },
            {
                "type": "resource",
                "resource": "water",
                "amount": 10,
            },
        ],
        "failure_conditions": [],
    },
    {
        "id": "long_haul",
        "title": "The Long Haul",
        "description": (
            "The horde is growing larger behind you. Keep the convoy "
            "moving and reach City 4."
        ),
        "prerequisites": ["reach_safe_haven", "rescue_the_lost"],
        "objectives": [
            {
                "type": "collection",
                "resource": "fuel",
                "target": 15,
            },
            {
                "type": "destination",
                "min_axis": 430,
                "target": 1,
                "description": "Reach City 4",
            },
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "fuel",
                "amount": 20,
            },
            {
                "type": "resource",
                "resource": "scrap",
                "amount": 15,
            },
        ],
        "failure_conditions": [],
    },
    {
        "id": "full_tank",
        "title": "Full Tank",
        "description": (
            "Nobody makes it to the coast on fumes. Have at least 40 fuel "
            "in the convoy's tanks at once; fuel you burn does not count."
        ),
        "prerequisites": [],
        "objectives": [
            {
                "type": "stockpile",
                "resource": "fuel",
                "target": 40,
                "description": "Hold 40 fuel",
            }
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "scrap",
                "amount": 8,
            },
        ],
        "failure_conditions": [],
    },
    {
        "id": "well_stocked",
        "title": "Well Stocked",
        "description": (
            "Hunger and thirst thin a convoy faster than the horde. Carry "
            "at least 35 food and 30 water at the same time."
        ),
        "prerequisites": ["stockpile_supplies"],
        "objectives": [
            {
                "type": "stockpile",
                "resource": "food",
                "target": 35,
                "description": "Hold 35 food",
            },
            {
                "type": "stockpile",
                "resource": "water",
                "target": 30,
                "description": "Hold 30 water",
            },
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "fuel",
                "amount": 15,
            },
        ],
        "failure_conditions": [],
    },
    {
        "id": "scrap_reserve",
        "title": "Scrap Reserve",
        "description": (
            "Upgrades and repairs eat scrap. Build a reserve of 20 scraps "
            "and keep it in the cargo hold."
        ),
        "prerequisites": ["reach_safe_haven"],
        "objectives": [
            {
                "type": "stockpile",
                "resource": "scrap",
                "target": 20,
                "description": "Hold 20 scraps",
            }
        ],
        "rewards": [
            {
                "type": "resource",
                "resource": "food",
                "amount": 10,
            },
            {
                "type": "resource",
                "resource": "water",
                "amount": 10,
            },
        ],
        "failure_conditions": [],
    },

    # ------------------------------------------------------------------------------------------------------------------
    # Multi-stage missions. Each one carries the dedicated events of mission_event_data.py and finishes an achievement
    # (achievement_data.py) that needed content.
    # ------------------------------------------------------------------------------------------------------------------
    {
        "id": "clear_the_road",
        "title": "Clear the Road",
        "description": "Roads further west are blocked by collapsed overpasses. Find a way through before the horde catches up.",
        "prerequisites": ["reach_safe_haven"],
        "stages": [
            {
                "title": "The Machinery Yard",
                "description": "Machines that can shift wreckage are worth a lot of scrap, and the road west is only getting worse. Push on until you find a contractor's yard.",
                "objectives": [
                    {"type": "travel", "target": 1, "description": "Complete a journey"},
                    {"type": "event", "event_id": "machinery_yard", "target": 1, "description": "Visit the machinery yard"},
                ],
            },
            {
                "title": "A Wall of Wrecks",
                "description": "Scrap and fuel are the price of cutting through a collapsed overpass, with machinery or without. Stock up, then push on until the road is blocked.",
                "objectives": [
                    {"type": "collection", "resource": "scrap", "target": 10, "description": "Collect 10 scraps"},
                    {"type": "event", "event_id": "heavy_machinery", "target": 1,
                     "description": "Clear the blocked road"},
                ],
            },
        ],
        "rewards": [
            {"type": "resource", "resource": "scrap", "amount": 12},
            {"type": "resource", "resource": "fuel", "amount": 10},
        ],
        # Both ways through the wreckage are risky: a roll that goes wrong still opens the road, but the mission is lost.
        "failure_conditions": [
            {"type": "event_failed", "event_id": "heavy_machinery",
             "reason": "The attempt to clear the road went wrong."},
        ],
    },
    {
        "id": "last_broadcast",
        "title": "The Last Broadcast",
        "description": "Somewhere out there people are still listening to the radio. Give them something to hear.",
        "prerequisites": ["rescue_the_lost"],
        "stages": [
            {
                "title": "A Signal in the Static",
                "description": "Push on until the radio picks up something strange.",
                "objectives": [
                    {"type": "destination", "min_axis": 200, "target": 1, "description": "Reach the next city"},
                    {"type": "event", "event_id": "news_van_signal", "target": 1, "description": "Find the news van"},
                ],
                "rewards": [{"type": "resource", "resource": "scrap", "amount": 5}],
            },
            {
                "title": "Broadcast from the End",
                "description": "The van's transmitter eats fuel. Fill the tanks and keep the van alive until City 4, the "
                               "last city before the coast, then transmit.",
                "objectives": [
                    {"type": "vehicle", "vehicle": "TV Broadcasting Van", "target": 1, "description": "Keep the news van"},
                    {"type": "stockpile", "resource": "fuel", "target": 20, "description": "Hold 20 fuel"},
                    {"type": "destination", "stop_id": 4, "target": 1,
                     "description": "Reach City 4, the last city before the coast"},   # id 4 is City 4 in every layout
                    {"type": "event", "event_id": "tv_broadcast", "target": 1, "description": "Make the broadcast"},
                ],
            },
        ],
        "rewards": [
            {"type": "resource", "resource": "food", "amount": 10},
            {"type": "resource", "resource": "water", "amount": 10},
            {"type": "survivors", "amount": 1},
        ],
        # The van is handed out in stage 0; from stage 1 on, losing it fails the mission.
        "failure_conditions": [{"type": "vehicle_lost", "vehicle": "TV Broadcasting Van", "from_stage": 1}],
    },
    {
        "id": "sweet_tooth",
        "title": "A Little Sweetness",
        "description": "The children of the convoy have not smiled in weeks. Rumour has it there is one thing left to fix that.",
        "prerequisites": ["stockpile_supplies"],
        "stages": [
            {
                "title": "A Tinny Little Tune",
                "description": "Get some distance down the road and listen.",
                "objectives": [
                    {"type": "destination", "min_axis": 200, "target": 1, "description": "Reach the next city"},
                    {"type": "event", "event_id": "ice_cream_jingle", "target": 1, "description": "Follow the jingle"},
                ],
            },
            {
                "title": "Sweet Survival",
                "description": "The van is yours. Find someone who needs it.",
                "objectives": [
                    {"type": "vehicle", "vehicle": "Ice Cream Van", "target": 1, "description": "Keep the ice cream van"},
                    {"type": "stockpile", "resource": "water", "target": 15, "description": "Hold 15 water"},
                    {"type": "event", "event_id": "ice_cream_van", "target": 1, "description": "Meet the children"},
                ],
            },
            {
                "title": "A Place on the Ship",
                "description": "The children have had their ice cream. Now keep them safe, and the van running, all the way "
                               "to the last ship: at least 6 children must be aboard when it sails.",
                "objectives": [
                    {"type": "deliver", "children": 6, "target": 1, "description": "Get 6 children onto the ship"},
                ],
            },
        ],
        "rewards": [
            {"type": "resource", "resource": "food", "amount": 10},
            {"type": "resource", "resource": "water", "amount": 6},
        ],
        # The van is handed out in stage 0; from stage 1 on, losing it fails the mission.
        "failure_conditions": [{"type": "vehicle_lost", "vehicle": "Ice Cream Van", "from_stage": 1}],
    },
    {
        "id": "strange_music",
        "title": "Strange Music",
        "description": "A few survivors swear they heard a calliope on the wind. Nobody believes them.",
        "prerequisites": ["reach_safe_haven"],
        "stages": [
            {
                "title": "Music on the Wind",
                "description": "Keep driving. If the music is real, it will come back.",
                "objectives": [
                    {"type": "destination", "min_axis": 310, "target": 1, "description": "Reach City 3 (or the road around it)"},
                    {"type": "event", "event_id": "distant_calliope", "target": 1, "description": "Hear the music"},
                ],
            },
            {
                "title": "Follow the Tune",
                "description": "Somewhere ahead the tune becomes a place.",
                "objectives": [
                    {"type": "travel", "target": 1, "description": "Complete another journey"},
                    {"type": "event", "event_id": "travelling_circus", "target": 1, "description": "Find the circus"},
                ],
            },
            {
                "title": "The Last Show",
                "description": "The troupe has nowhere left to play but the end of the road. Bring the clown car to the "
                               "ship. If the performers came aboard too, at least one of them must sail with you.",
                "objectives": [
                    {"type": "deliver", "vehicle": "Clown Car", "target": 1,
                     "special_any": CIRCUS_CREW, "if_flag": "circus_crew", "group": "the troupe",
                     "description": "Bring the clown car (and a performer) to the ship"},
                ],
            },
        ],
        "rewards": [
            {"type": "resource", "resource": "food", "amount": 8},
            {"type": "resource", "resource": "scrap", "amount": 8},
        ],
        # The car is handed out in stage 1; from stage 2 (the last show) on, losing it fails the mission.
        "failure_conditions": [{"type": "vehicle_lost", "vehicle": "Clown Car", "from_stage": 2}],
    },
    {
        "id": "the_package",
        "title": "The Package",
        "description": "A man in a dark suit at a roadblock says there is someone who must reach the coast alive.",
        "prerequisites": ["long_haul"],
        "stages": [
            {
                "title": "A Man in a Dark Suit",
                "description": "Hear the stranger out.",
                "objectives": [
                    {"type": "event", "event_id": "presidential_envoy", "target": 1, "description": "Meet the envoy"},
                ],
            },
            {
                "title": "The Garage",
                "description": "The envoy's coordinates lead to a locked garage. Arm the convoy for what comes next.",
                "objectives": [
                    {"type": "stockpile", "resource": "fuel", "target": 25, "description": "Hold 25 fuel"},
                    {"type": "event", "event_id": "presidential_limo", "target": 1, "description": "Open the garage"},
                ],
                "rewards": [{"type": "resource", "resource": "scrap", "amount": 8}],
            },
            {
                "title": "Presidential Protection",
                "description": "Get the VIP to the next stop, then the next.",
                "objectives": [
                    {"type": "vehicle", "vehicle": "Presidential Limo", "target": 1, "description": "Keep the limousine"},
                    {"type": "travel", "vehicle": "Presidential Limo", "target": 2,
                     "description": "Complete 2 journeys with the limousine"},
                    {"type": "event", "event_id": "presidential_escort", "target": 1, "description": "Escort the VIP",
                     "escorts": "donald_trump"},   # once met, losing him fails the mission at once (before Safe Passage)
                ],
            },
            {
                "title": "Safe Passage",
                "description": "President Donald Trump is aboard. Keep him alive all the way to the Pacific and onto the "
                               "ship. If he leaves the convoy or misses the boat, the mission is lost.",
                "objectives": [
                    {"type": "escort", "special": "donald_trump", "target": 1,
                     "description": "Get President Trump onto the ship alive"},
                ],
            },
        ],
        "rewards": [
            {"type": "resource", "resource": "fuel", "amount": 15},
            {"type": "resource", "resource": "scrap", "amount": 15},
            {"type": "survivors", "amount": 2},
        ],
        # The limousine is handed out in stage 1 (the garage); from stage 2 on, losing it fails the mission. The escort
        # objective (the President) is a failure condition of its own.
        "failure_conditions": [{"type": "vehicle_lost", "vehicle": "Presidential Limo", "from_stage": 2}],
    },
    {
        "id": "rocket_man",
        "title": "Rocket Man",
        "description": "A garbled radio message claims the world's richest man has a rocket, a launch pad on the coast "
                       "and no way to reach it. He is sure space is the one place the horde cannot follow.",
        "prerequisites": ["long_haul"],
        "stages": [
            {
                "title": "A Message from Orbit",
                "description": "Somebody keeps repeating the same message on every frequency. Find out who.",
                "objectives": [
                    {"type": "event", "event_id": "rocket_distress", "target": 1, "description": "Answer the call"},
                ],
            },
            {
                "title": "The Bunker",
                "description": "The signal's coordinates lead to a sealed bunker. Fuel is the price of a rocket, so fill "
                               "the tanks before you knock.",
                "objectives": [
                    {"type": "stockpile", "resource": "fuel", "target": 30, "description": "Hold 30 fuel"},
                    {"type": "event", "event_id": "rocket_bunker", "target": 1, "description": "Open the bunker"},
                ],
                "rewards": [{"type": "resource", "resource": "scrap", "amount": 8}],
            },
            {
                "title": "Elon Aboard",
                "description": "Elon Musk wants a seat. Make room, then carry him towards the launch pad.",
                "objectives": [
                    {"type": "event", "event_id": "rocket_boarding", "target": 1, "description": "Take Elon aboard",
                     "escorts": "elon_musk"},   # once met, losing him fails the mission at once
                ],
            },
            {
                "title": "The Launch Pad",
                "description": "With Elon aboard, a new road has appeared on the map: a spur just west of City 4 leads to "
                               "his launch pad. Get him there, choose who flies with him "
                               "and ready the Starship before the horde arrives. When it lifts off with him aboard, "
                               "the mission is won: he does not need the ship. Everybody aboard escapes with him, but the "
                               "more people you send, the riskier the launch.",
                # The Launch Pad is a secret stop (map_data.LAUNCH_PAD): "reveals" puts it on the map when this stage starts, i.e.
                # once Elon is aboard, and not before.
                "reveals": "launch_pad",
                "objectives": [
                    {"type": "destination", "node_flag": "launch_pad", "target": 1, "description": "Reach the Launch Pad"},
                    # The loading event comes first (an event objective opens in order, once the others are met): its
                    # choice is remembered as a mission flag that the launch pad reads (event_manager.py, Rocket Man section).
                    # "at_node_flag": the events only open while the convoy is AT the pad (also after a \"Not yet\", which
                    # brings them back at the next stop that is the pad, not at City 4).
                    {"type": "event", "event_id": "rocket_loading", "target": 1, "description": "Choose who flies",
                     "at_node_flag": "launch_pad"},
                    {"type": "event", "event_id": "rocket_launch_pad", "target": 1, "description": "Launch the rocket",
                     "at_node_flag": "launch_pad",
                     "guards": "elon_musk"},   # losing him before liftoff fails the mission; his liftoff does not
                ],
            },
        ],
        "rewards": [
            {"type": "resource", "resource": "fuel", "amount": 15},
            {"type": "resource", "resource": "scrap", "amount": 20},
            {"type": "survivors", "amount": 2},
        ],
        # No vehicle is handed out. The mission is won when the rocket lifts off with Elon aboard (the "rocket_load" effect of
        # rocket_launch_pad removes him from the convoy as an escapee). A rocket that blows up on the pad (a failed roll
        # on either launch choice) and Elon leaving or dying before liftoff are the two ways to lose it.
        "failure_conditions": [
            {"type": "event_failed", "event_id": "rocket_launch_pad",
             "reason": "The Starship exploded on the launch pad."},
        ],
    },
    {
        "id": "armour_up",
        "title": "Armoured Convoy",
        "description": "The military base still has a few working machines. One of them could carry the convoy to the coast.",
        "prerequisites": ["reach_safe_haven"],
        "stages": [
            {
                "title": "The Armoured Depot",
                "description": "Reach the Military Base and ask about the tank.",
                "objectives": [
                    {"type": "destination", "node_flag": "military_base", "target": 1,
                     "description": "Reach the Military Base"},
                    {"type": "event", "event_id": "tank_depot", "target": 1, "description": "Visit the armoured depot"},
                ],
                "rewards": [{"type": "resource", "resource": "scrap", "amount": 6}],
            },
            {
                "title": "Armoured Column",
                "description": "Drive the tank out. Raiders do not like what they see.",
                "objectives": [
                    {"type": "vehicle", "vehicle": "Tank", "target": 1, "description": "Keep the tank"},
                    {"type": "travel", "vehicle": "Tank", "target": 2, "description": "Complete 2 journeys with the tank"},
                    {"type": "event", "event_id": "armoured_checkpoint", "target": 1,
                     "description": "Break the barricade"},
                ],
            },
        ],
        "rewards": [
            {"type": "resource", "resource": "fuel", "amount": 15},
            {"type": "resource", "resource": "scrap", "amount": 12},
        ],
        # The tank is handed out in stage 0; from stage 1 on, losing it fails the mission.
        "failure_conditions": [{"type": "vehicle_lost", "vehicle": "Tank", "from_stage": 1}],
    },
]

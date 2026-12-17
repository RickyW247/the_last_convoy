"""Dedicated events of the multi-stage missions (mission_data.py) of THE LAST CONVOY. Data only.

These events carry "trigger": "mission": EventManager.start_for_arrival never draws them (it only draws trigger None and
"ambush"), and MissionManager.open_stage_event opens them by id when the stage that names them is ready
(objective {"type": "event", "event_id": ...}).

Two things are specific to mission events:
- "declines_mission": True on a choice means "not now". The event does NOT count as done (the stage stays where it is,
  the event comes back at the next stop the convoy reaches) and no achievement is awarded for it. Every mission event
  has one, so a convoy that cannot afford or fit anything is never stuck.
- The event "requires" is NOT checked when a mission opens an event (like the evacuation events), so a choice that
  needs a vehicle carries its own "requires" and is greyed out without it.

Achievements (achievement_data.py, the bonus vehicles) are earned by COMPLETING the missions that carry these events
(condition "mission_complete"), not by resolving the events. Two more things a mission event's choice can do:
- "mission_flag": a name the mission manager remembers for the mission that was waiting for the event
  (MissionManager.set_flag); a "deliver" objective can ask for something only when it was set (mission_data.py).
- a risky choice (success_chance) that goes wrong can fail the mission ("event_failed" in mission_data.py failure_conditions).
"""

# The Travelling Circus: survivor_data.SPECIAL_SERIES["the_travelling_circus"]["members"], the twelve people of the clown car.
CIRCUS_CREW = ["circus_bubbles", "circus_felix", "circus_ruby", "circus_bruno", "circus_luna", "circus_dizzy",
               "circus_bella", "circus_sparky", "circus_rosie", "circus_twinkle", "circus_buttons", "circus_charlie"]

MISSION_EVENTS = [
    # ---- Clear the Road -------------------------------------------------------------------------------
    {
        "id": "machinery_yard",
        "trigger": "mission",
        "weight": 0,
        "title": "The Machinery Yard",
        "description": "A contractor's yard stands just off the road, its gate chained and its machines lined up in the dust. "
                       "A watchman with a shotgun says two of them still run, and that for enough scrap he will sign one "
                       "over. Further west the road is said to be blocked by wreckage nothing else you own could shift.",
        "choices": [
            {
                "label": "Buy the excavator (20 scraps)",
                "payment": True,
                "requires": {"vehicle_slot": True, "vehicle_absent": "Excavator"},
                "outcome": "The watchman takes the scrap and hands over the keys. The excavator coughs, belches smoke and "
                           "trundles out behind the convoy. It should make short work of the road ahead.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -20},
                    {"type": "vehicle_gain", "vehicle": "Excavator", "health": 0.7},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Buy the bulldozer (18 scraps)",
                "payment": True,
                "requires": {"vehicle_slot": True, "vehicle_absent": "Bulldozer"},
                "outcome": "A deal is struck over the hood of the bulldozer. Its blade is dented but sound, and it falls in "
                           "behind the convoy at a crawl. It should push most wreckage out of the way.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -18},
                    {"type": "vehicle_gain", "vehicle": "Bulldozer", "health": 0.7},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Move on without a machine",
                "outcome": "You leave the yard to the watchman. Whatever blocks the road ahead, the convoy will have to "
                           "deal with it the hard way.",
                "effects": [{"type": "horde_gap", "amount": -2}],
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You tell the watchman you may be back. The machines are not going anywhere.",
                "effects": [{"type": "horde_gap", "amount": -2}],
            },
        ],
    },
    {
        "id": "heavy_machinery",
        "trigger": "mission",
        "weight": 0,
        "title": "A Wall of Wrecks",
        "description": "A collapsed overpass has buried the road under crushed trucks and concrete, and the horde is "
                       "behind you. The convoy has to cut a lane through it before the wreckage shifts again. "
                       "Heavy machinery would make it far safer, but any convoy can try.",
        "choices": [
            {
                "label": "Clear it by hand and winch (risky)",
                "obstacle": "wreckage",
                "success_chance": 0.35,
                "chance_bonus": [
                    {"requires": {"vehicle": "Excavator"}, "amount": 0.35},
                    {"requires": {"vehicle": "Bulldozer"}, "amount": 0.30},
                    {"requires": {"vehicle": "Tow/Recovery Truck"}, "amount": 0.10},
                    {"requires": {"survivors_at_least": 12}, "amount": 0.10},
                ],
                "outcome": "Chains, winches and a lot of sweat shift the wreckage a car at a time. A lane opens, and "
                           "the rubble gives up some scrap.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 10},
                    {"type": "vehicle_damage_pct", "amount": 3, "defense": True},
                    {"type": "horde_gap", "amount": -8},
                ],
                "failure_outcome": "A stack of crushed trucks gives way and buries the work crew. It takes far longer "
                                   "and costs dearly, but the lane is open at last. People are hurt, vehicles are "
                                   "scraped and the horde is closer.",
                "failure_effects": [
                    {"type": "survivors", "amount": -2, "defense": True},
                    {"type": "injury", "amount": 3, "defense": True},
                    {"type": "vehicle_damage_pct", "amount": 12, "defense": True},
                    {"type": "horde_gap", "amount": -14},
                ],
            },
            {
                "label": "Burn a lane with cutting torches",
                "obstacle": "wreckage",
                "payment": True,
                "success_chance": 0.60,
                "chance_bonus": [
                    {"requires": {"vehicle": ["Excavator", "Bulldozer"]}, "amount": 0.20},
                ],
                "outcome": "The torches cut the twisted steel into pieces small enough to drag aside. The road is "
                           "open, and the offcuts are worth keeping.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -5},
                    {"type": "resource", "resource": "fuel", "amount": -3},
                    {"type": "vehicle_damage_pct", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -6},
                ],
                "failure_outcome": "A fuel line in one of the wrecks catches. The fire costs the convoy hours, and "
                                   "the torches and fuel are gone by the time it is out, but the blackened steel has "
                                   "been cut through and the road is open.",
                "failure_effects": [
                    {"type": "resource", "resource": "scrap", "amount": -5},
                    {"type": "resource", "resource": "fuel", "amount": -3},
                    {"type": "survivors", "amount": -1, "defense": True},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "vehicle_damage_pct", "amount": 8, "defense": True},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You back away to look for another way. The wreckage waits.",
                "effects": [{"type": "horde_gap", "amount": -4}],
            },
        ],
    },

    # ---- The Last Broadcast (TV Broadcasting Van) -----------------------------------------------------------------
    {
        "id": "news_van_signal",
        "trigger": "mission",
        "weight": 0,
        "title": "A Signal in the Static",
        "description": "A news van sits dead on the shoulder, its mast still raised and a red light blinking. The "
                       "generator inside works. Whoever drove it is long gone.",
        "choices": [
            {
                "label": "Take the van",
                "requires": {"vehicle_slot": True, "vehicle_absent": "TV Broadcasting Van"},
                "outcome": "The van's batteries are flat but the engine turns over. Its mast folds down for the road.",
                "effects": [
                    {"type": "vehicle_gain", "vehicle": "TV Broadcasting Van", "health": 0.7},
                    {"type": "horde_gap", "amount": -5},
                ],
            },
            {
                "label": "Tune your own van to the signal",
                "requires": {"vehicle": "TV Broadcasting Van"},   # already owned: finishes the stage without a second van
                "outcome": "Your own broadcast van picks up the dead van's beacon and locks onto the frequency. There is "
                           "nothing left here to take, but the way ahead is clear.",
                "effects": [{"type": "horde_gap", "amount": -5}],
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You leave the van for later and drive on.",
                "effects": [],
            },
        ],
    },
    {
        "id": "tv_broadcast",
        "trigger": "mission",
        "weight": 0,
        "title": "Broadcast from the End",
        "description": "The van's transmitter finds a live frequency. Somewhere out there people are listening. A signal "
                       "this strong will also tell everything with ears where you are.",
        "choices": [
            {
                "label": "Broadcast a call to the survivors",
                "payment": True,
                "requires": {"vehicle": "TV Broadcasting Van", "free_seats_at_least": 1},
                "outcome": "Your voice goes out over the dead cities. Within hours people begin to arrive, and so does the horde.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -3},
                    {"type": "survivors", "amount": 6},
                    {"type": "horde_gap", "amount": -15},
                ],
            },
            {
                "label": "Send a short coded message",
                "payment": True,
                "requires": {"vehicle": "TV Broadcasting Van"},
                "outcome": "A short burst, then silence. A courier meets you at dawn with a crate of supplies.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -3},
                    {"type": "resource", "resource": "food", "amount": 5},
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Stay silent",
                "declines_mission": True,
                "outcome": "You switch the transmitter off. Another day, perhaps.",
                "effects": [],
            },
        ],
    },

    # ---- Sweet Survival (Ice Cream Van) ---------------------------------------------------------------------------
    {
        "id": "ice_cream_jingle",
        "trigger": "mission",
        "weight": 0,
        "title": "A Tinny Little Tune",
        "description": "A cheerful jingle drifts across the empty road. Around the bend, a pastel ice cream van is parked "
                       "with its music box still playing. Its freezer is warm but its engine is sound.",
        "choices": [
            {
                "label": "Take the ice cream van",
                "requires": {"vehicle_slot": True, "vehicle_absent": "Ice Cream Van"},
                "outcome": "You silence the music box. The van joins the convoy, and it is surprisingly comfortable inside.",
                "effects": [
                    {"type": "vehicle_gain", "vehicle": "Ice Cream Van", "health": 0.8},
                    {"type": "horde_gap", "amount": -5},
                ],
            },
            {
                "label": "Answer with your own ice cream van's music box",
                "requires": {"vehicle": "Ice Cream Van"},   # already owned: finishes the stage without a second van
                "outcome": "Your own music box plays back across the empty road. The abandoned van stays where it is, but "
                           "you are sure now that the road ahead is safe to follow.",
                "effects": [{"type": "horde_gap", "amount": -5}],
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You drive past, the jingle fading behind you.",
                "effects": [],
            },
        ],
    },
    {
        "id": "ice_cream_van",
        "trigger": "mission",
        "weight": 0,
        "title": "Sweet Survival",
        "description": "A group of children huddles by the roadside, thin and exhausted. The ice cream van's old stock "
                       "has kept in its deep freezer. It is not nutrition, but it is something the world forgot.",
        "choices": [
            {
                "label": "Hand out the ice cream and take them aboard",
                "requires": {"free_seats_at_least": 1},
                "outcome": "For ten minutes it is an ordinary afternoon. The children climb aboard, laughing.",
                "effects": [
                    {"type": "survivors", "amount": 6, "children": True},   # all children, no adult (not a family roll)
                    {"type": "injury", "amount": -3},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Hand it out and share some supplies",
                "payment": True,
                "outcome": "They eat in silence, then smile. One of the older kids repays you with scavenged scrap.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -2},
                    {"type": "resource", "resource": "water", "amount": -1},
                    {"type": "resource", "resource": "scrap", "amount": 6},
                    {"type": "injury", "amount": -2},
                    {"type": "horde_gap", "amount": -5},
                ],
            },
            {
                "label": "Save it for later",
                "declines_mission": True,
                "outcome": "You drive on. The children watch you go.",
                "effects": [],
            },
        ],
    },

    # ---- Strange Music (Clown Car; the circus achievement is secret) -----------------------------------------------
    {
        "id": "distant_calliope",
        "trigger": "mission",
        "weight": 0,
        "title": "Music on the Wind",
        "description": "A faint calliope melody drifts over the hills. It is impossible, and it is getting closer.",
        "choices": [
            {
                "label": "Follow the music",
                "outcome": "The tune leads along an old service road. Hand-painted arrows point the way.",
                "effects": [{"type": "horde_gap", "amount": -6}],
            },
            {
                "label": "Ignore it",
                "declines_mission": True,
                "outcome": "You turn up the engine noise until the tune is gone.",
                "effects": [],
            },
        ],
    },
    {
        "id": "travelling_circus",
        "trigger": "mission",
        "weight": 0,
        "title": "The Travelling Circus",
        "description": "Painted wagons ring a field of torn tents. A ringmaster in a threadbare coat bows to the convoy. "
                       "The troupe has survived by never stopping. They have one clown car left and no more room.",
        "choices": [
            {
                "label": "Trade supplies for the clown car",
                "payment": True,
                "requires": {"vehicle_slot": True, "vehicle_absent": "Clown Car"},
                "outcome": "The ringmaster presses the keys into your hand. A dozen people clap as the tiny car rattles out.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -6},
                    {"type": "vehicle_gain", "vehicle": "Clown Car", "health": 0.9},
                    {"type": "injury", "amount": -1},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Take the show on the road with you",
                "requires": {"vehicle_slot": True, "vehicle_absent": "Clown Car"},
                "mission_flag": "circus_crew",   # the troupe came along: Strange Music needs one of them on the ship
                "outcome": "The performers pile into the convoy and the clown car follows. For an hour it feels almost normal.",
                "effects": [
                    # The twelve are the special survivors of the Travelling Circus (survivor_data.py), not an ordinary family.
                    {"type": "vehicle_gain", "vehicle": "Clown Car", "health": 0.7, "special": CIRCUS_CREW},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Share an evening with the troupe",
                "requires": {"vehicle": "Clown Car"},   # already owned: finishes the stage without a second car
                "outcome": "Your own clown car honks along with theirs. The troupe asks for nothing and the convoy leaves "
                           "feeling lighter.",
                "effects": [
                    {"type": "injury", "amount": -1},
                    {"type": "horde_gap", "amount": -5},
                ],
            },
            {
                "label": "Leave quietly",
                "declines_mission": True,
                "outcome": "You back away. The music does not stop until you are miles down the road.",
                "effects": [],
            },
        ],
    },

    # ---- The Package (Presidential Limo) ----------------------------------------------------------------------------
    {
        "id": "presidential_envoy",
        "trigger": "mission",
        "weight": 0,
        "title": "A Man in a Dark Suit",
        "description": "A man in a dark suit steps out of a roadblock with his hands raised. He says there is a vehicle "
                       "in a garage nearby, and a passenger who needs to reach the coast alive. He does not say who.",
        "choices": [
            {
                "label": "Hear him out",
                "outcome": "He gives you coordinates and a handshake that lasts too long. You are being trusted with something.",
                "effects": [{"type": "horde_gap", "amount": -4}],
            },
            {
                "label": "Refuse",
                "declines_mission": True,
                "outcome": "You decline. He nods and lets you through.",
                "effects": [],
            },
        ],
    },
    {
        "id": "presidential_limo",
        "trigger": "mission",
        "weight": 0,
        "title": "The Garage",
        "description": "Behind a steel door, an armoured limousine with flags on its bonnet. Its driver lays motionless "
                       "at the wheel since weeks ago. The back seat is empty, but the glove box holds sealed orders.",
        "choices": [
            {
                "label": "Take the limousine",
                "requires": {"vehicle_slot": True, "vehicle_absent": "Presidential Limo"},
                "outcome": "The armoured limo starts at the first turn. The orders say to protect it at all costs.",
                "effects": [
                    {"type": "vehicle_gain", "vehicle": "Presidential Limo", "health": 1.0},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Collect the sealed orders",
                "requires": {"vehicle": "Presidential Limo"},   # already owned: finishes the stage without a second limo
                "outcome": "You pull the sealed orders from the glove box of the limousine you already have. The garage "
                           "holds nothing else you need.",
                "effects": [{"type": "horde_gap", "amount": -5}],
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You leave the garage door shut for now.",
                "effects": [],
            },
        ],
    },
    {
        "id": "presidential_escort",
        "trigger": "mission",
        "weight": 0,
        "title": "Presidential Protection",
        "description": "A figure in a long coat steps into the limousine at the roadside, flanked by two exhausted guards. "
                       "It is President Donald Trump. They say the convoy's route is the only one still open. Everything "
                       "depends on getting him to the coast and onto the last ship alive: if he leaves the convoy or "
                       "misses the boat, the mission is lost.",
        "choices": [
            {
                "label": "Escort the President under heavy guard",
                "payment": True,
                "requires": {"vehicle": "Presidential Limo", "free_seats_at_least": 3},   # the President and two guards
                "ignores_distrust": True,   # the President always boards, even for Criminal (Untrusted Reputation)
                "outcome": "President Donald Trump takes his seat and Agents Calloway and Whitaker take the rear. The convoy "
                           "tightens up around the limousine. Get him to the ship alive.",
                "effects": [
                    {"type": "special_survivor", "key": "donald_trump"},   # first: he boards before anyone else
                    {"type": "special_survivor", "key": "agent_calloway"},   # his two bodyguards are special survivors too
                    {"type": "special_survivor", "key": "agent_whitaker"},
                    {"type": "resource", "resource": "fuel", "amount": -5},
                    {"type": "resource", "resource": "scrap", "amount": 10},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Run a decoy and take the limousine through",
                "requires": {"vehicle": "Presidential Limo", "free_seats_at_least": 1},   # the President
                "ignores_distrust": True,
                "outcome": "A decoy draws the horde off. The limo slips through with President Donald Trump aboard. It costs "
                           "the convoy dearly, and he must still reach the ship alive.",
                "effects": [
                    {"type": "special_survivor", "key": "donald_trump"},
                    {"type": "vehicle_damage_pct", "amount": 8, "defense": True},
                    {"type": "resource", "resource": "food", "amount": 8},
                    {"type": "resource", "resource": "water", "amount": 8},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Not yet",
                "declines_mission": True,
                "outcome": "You ask them to wait while the convoy prepares.",
                "effects": [],
            },
        ],
    },

    # ---- Armoured Convoy (Tank) -------------------------------------------------------------------------------------
    {
        "id": "tank_depot",
        "trigger": "mission",
        "weight": 0,
        "title": "The Armoured Depot",
        "description": "Behind the base's motor pool a battle tank sits under a tarpaulin, its tracks cracked but whole. "
                       "A quartermaster says it can run again for the right price and the right driver.",
        "choices": [
            {
                "label": "Pay 15 scraps to recover the tank",
                "payment": True,
                "requires": {"vehicle_slot": True, "vehicle_absent": "Tank"},
                "outcome": "Mechanics work through the night. By dawn the tank shudders to life and falls in behind the convoy.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -15},
                    {"type": "vehicle_gain", "vehicle": "Tank", "health": 0.7},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Show the quartermaster your tank",
                "requires": {"vehicle": "Tank"},   # already owned: finishes the stage, costs nothing
                "outcome": "The quartermaster walks around the tank you already have, nods, and signs the depot's release "
                           "papers anyway. There is nothing more to take here.",
                "effects": [{"type": "horde_gap", "amount": -5}],
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You decline for now. The tank is not going anywhere.",
                "effects": [],
            },
        ],
    },
    {
        "id": "armoured_checkpoint",
        "trigger": "mission",
        "weight": 0,
        "title": "Armoured Column",
        "description": "A burning barricade seals the road. Raiders watch from the wrecks on either side. The tank's "
                       "engine idles behind you, a promise of what the convoy can do.",
        "choices": [
            {
                "label": "Lead with the tank",
                "requires": {"vehicle": "Tank"},
                "outcome": "The tank flattens the barricade and the raiders scatter. The convoy rolls through in its wake.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 6},
                    {"type": "resource", "resource": "scrap", "amount": 8},
                    {"type": "vehicle_damage_pct", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Hold back",
                "declines_mission": True,
                "outcome": "You wait it out. The barricade burns on.",
                "effects": [],
            },
        ],
    },

    # ---- Rocket Man (Elon Musk) -------------------------------------------------------------------------------------
    {
        "id": "rocket_distress",
        "trigger": "mission",
        "weight": 0,
        "title": "A Message from Orbit",
        "description": "The radio crackles with a voice that sounds far too pleased with itself. \"This is Elon Musk. I have "
                       "a rocket, a launch pad and a plan to leave this planet. I do not have a ride. Compensation is "
                       "negotiable. Also, I may be a little stuck.\" He reads out some coordinates and starts again.",
        "choices": [
            {
                "label": "Answer the call",
                "outcome": "You tell him the convoy is listening. He sounds delighted, and a little relieved. The "
                           "coordinates lead to a bunker not far off the road.",
                "effects": [{"type": "horde_gap", "amount": -4}],
            },
            {
                "label": "Switch it off",
                "declines_mission": True,
                "outcome": "You turn the dial. The message keeps playing on every other frequency.",
                "effects": [],
            },
        ],
    },
    {
        "id": "rocket_bunker",
        "trigger": "mission",
        "weight": 0,
        "title": "The Bunker",
        "description": "A concrete bunker half-buried in a hillside, its steel door welded shut from the inside. A speaker "
                       "by the hatch says: \"Is it a zombie? Say something a zombie wouldn't.\" Past the door there is "
                       "a lot of noise, and the smell of coffee and burnt wiring.",
        "choices": [
            {
                "label": "Pass his 'not a zombie' test",
                "payment": True,
                "outcome": "He lets you in. The bunker is full of servers, empty energy drinks and launch plans. He hands "
                           "over a data card with the pad's access codes and some scrap he calls 'seed funding'.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -3},
                    {"type": "resource", "resource": "scrap", "amount": 8},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Cut the door open",
                "payment": True,
                "outcome": "The torch takes the hatch off its hinges. Elon is furious, then thrilled, then asks if you have "
                           "any spare fuel. The access codes are yours either way.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -2},
                    {"type": "resource", "resource": "fuel", "amount": -2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You leave the door shut. The speaker keeps asking if anyone is still out there.",
                "effects": [],
            },
        ],
    },
    {
        "id": "rocket_boarding",
        "trigger": "mission",
        "weight": 0,
        "title": "Elon Aboard",
        "description": "Elon Musk steps out of the bunker with a laptop under one arm, a suitcase full of launch parts under "
                       "the other, and three exhausted engineers. He promises the Starship is real, the pad is ready and the "
                       "trip is, in his words, 'a very short flight'. Everything depends on getting him to the launch "
                       "pad alive: if he leaves the convoy before the Starship lifts off, the mission is lost.",
        "choices": [
            {
                "label": "Take Elon and his engineers aboard",
                "payment": True,
                "requires": {"free_seats_at_least": 4, "special_absent": "elon_musk"},   # Elon and three engineers
                "ignores_distrust": True,   # he always boards, even for Criminal (Untrusted Reputation)
                "outcome": "Elon takes the best seat, Engineers Hargrove, Sullivan and Delaney squeeze in beside the "
                           "launch parts, and the convoy tightens up. 'Next stop: Mars,' he says. Get him to the pad.",
                "effects": [
                    {"type": "special_survivor", "key": "elon_musk"},   # first: he boards before anyone else
                    {"type": "special_survivor", "key": "engineer_hargrove"},   # his three engineers are special survivors too
                    {"type": "special_survivor", "key": "engineer_sullivan"},
                    {"type": "special_survivor", "key": "engineer_delaney"},
                    {"type": "resource", "resource": "fuel", "amount": -5},
                    {"type": "resource", "resource": "food", "amount": -3},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Take only Elon",
                "requires": {"free_seats_at_least": 1, "special_absent": "elon_musk"},
                "ignores_distrust": True,
                "outcome": "The three engineers wave goodbye, and Elon barely notices. He is already drawing a launch "
                           "trajectory on the back of a map. He must still reach the pad alive.",
                "effects": [
                    {"type": "special_survivor", "key": "elon_musk"},
                    {"type": "resource", "resource": "fuel", "amount": -2},
                    {"type": "horde_gap", "amount": -5},
                ],
            },
            {
                "label": "Not yet",
                "declines_mission": True,
                "outcome": "You ask him to wait while the convoy makes room. He sits on his suitcase and keeps typing.",
                "effects": [],
            },
        ],
    },
    # Who flies. A TEMPLATE: event_manager.py (rocket_loading_event) writes the live labels and texts, the survivors each load
    # needs ("requires") and a line about Elon's engineers when the event opens. The three loads are the three choices with a "mission_flag"
    # (event_manager.ROCKET_LOADS: 1, 4 and 8 people, Elon included); the launch pad reads the one the player picked.
    {
        "id": "rocket_loading",
        "trigger": "mission",
        "weight": 0,
        "dynamic": "rocket_loading",
        "title": "Who Rides the Rocket?",
        "description": "The launch pad at last. The Starship stands on its pad, white against the grey sky, and Elon is already "
                       "circling it with a clipboard. 'The capsule seats eight,' he says. 'I fly. Everyone else is weight, "
                       "and weight is a risk. Your call.' Whoever you choose leaves the convoy for good when the engines "
                       "light: they escape, they are not lost. But the more people aboard, the more can go wrong.",
        "choices": [
            {
                "label": "Elon alone (1 person)",
                "mission_flag": "rocket_load_1",
                "outcome": "Elon straps in alone.",
                "effects": [],
            },
            {
                "label": "Elon and his engineers (4 people)",
                "mission_flag": "rocket_load_4",
                "outcome": "Elon and three more strap in.",
                "effects": [],
            },
            {
                "label": "Elon, his engineers and 4 more survivors (8 people)",
                "mission_flag": "rocket_load_8",
                "outcome": "Elon and seven more strap in.",
                "effects": [],
            },
            {
                "label": "Not yet",
                "declines_mission": True,
                "outcome": "You tell Elon you need more time to decide. He starts a new list.",
                "effects": [],
            },
        ],
    },
    # A TEMPLATE too: event_manager.py (rocket_launch_event) builds the effects, the failure effects, the chances and, for more
    # than one person, the texts for the load chosen in rocket_loading. What is written here is what it keeps: the labels and
    # the solo texts (Elon alone, also used when no load was chosen) and the chance bonuses. "rocket_route" tells it which
    # choice is which.
    {
        "id": "rocket_launch_pad",
        "trigger": "mission",
        "weight": 0,
        "dynamic": "rocket_launch",
        "title": "The Launch Pad",
        "description": "The passengers are strapped in beside the scaffolding. Elon walks around the Starship twice and "
                       "announces it needs fuel, a few welds and 'a bit of optimism'. "
                       "The horde is somewhere behind you, so the careful way will not be quick.",
        "choices": [
            {
                "label": "Do the checks properly",
                "rocket_route": "careful",
                "payment": True,
                "outcome": "The engineers go through the checklist twice. It eats scrap and fuel, but the Starship "
                           "looks ready, and Elon has stopped saying 'probably'. He climbs the scaffolding, waves once "
                           "and the engines light. The Starship is a bright dot in the sky before the horde even hears "
                           "it. The engineers watch it go, then climb back into the convoy.",
                "effects": [],   # the costs and the liftoff are built by rocket_launch_event
            },
            {
                "label": "Skip the tests and trust Elon (risky)",
                "rocket_route": "risky",
                "success_chance": 0.55,   # rocket_launch_event replaces it (ROCKET_ODDS); kept so chance_bonus below is valid
                "chance_bonus": [
                    {"requires": {"survivors_at_least": 15}, "amount": 0.10},
                    {"requires": {"scrap_at_least": 15}, "amount": 0.10},
                ],
                "outcome": "He presses the button on the fuelling rig and everything holds. The Starship hums, vents white "
                           "smoke and does not explode. Elon calls it 'a rapid unscheduled success', climbs aboard and "
                           "lifts off into the grey sky.",
                "effects": [],   # built by rocket_launch_event
                "failure_outcome": "The fuelling rig coughs, then the whole pad lights up. The Starship is gone in a "
                                   "ball of fire and the convoy is knocked flat. Elon watches the cloud and says "
                                   "something that cannot be repeated.",
            },
            {
                "label": "Not now",
                "declines_mission": True,
                "outcome": "You tell Elon the Starship can wait a little longer. He does not enjoy this at all.",
                "effects": [],
            },
        ],
    },
]

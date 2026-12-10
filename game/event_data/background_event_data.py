"""Events that only appear for one player background (merged into EVENTS by the event_data package (__init__.py)). Data only.

Every event "requires" a "background" (background_data.py); with any other background it is never drawn. They are
ordinary travel events otherwise ("trigger" None, normal weight).

Three events per background (weights are small: each one is only drawn for its own background):
  Criminal:   underworld_fence, smugglers_stash, toll_gang
  Military:   military_forgotten_depot, military_old_unit_checkpoint, military_wrecked_supply_convoy
  Police:     police_stalled_evac_bus, police_sheriff_substation, police_looters_cornering_family
  Government: gov_relief_supply_point, gov_relief_camp_registry, gov_quarantine_checkpoint
  Corporate:  corp_company_depot, corp_stranded_freight_driver, corp_liquidation_sale
  Civilian:   civ_familiar_face, civ_duct_tape_and_hope, civ_community_garden

Flags: the camp / checkpoint
events are "settlement": True (a town or camp: the Criminal background's Untrusted Reputation would sometimes skip them,
but they only exist for their own background anyway). Choices that take people aboard need free seats.
"""

BACKGROUND_EVENTS = [
    {
        "id": "underworld_fence",
        "weight": 2,
        "requires": {"background": "Criminal"},
        "title": "A Friend of a Friend",
        "description": "A man you used to do business with waves the convoy down outside a chop shop that survived the outbreak. He still remembers your name, and he is happy to deal.",
        "choices": [
            {
                "label": "Buy fuel off the books",
                "payment": True,
                "outcome": "No questions asked. His drums of fuel are not clean, but they burn just the same.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -3},
                    {"type": "resource", "resource": "fuel", "amount": 10},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Call in an old favour",
                "outcome": "He grumbles, then loads a few crates into the nearest vehicle. You are even now.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "water", "amount": 3},
                    {"type": "resource", "resource": "scrap", "amount": 2},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Not now",
                "outcome": "You nod to him and keep driving.",
                "effects": [],
            },
        ],
    },
    {
        "id": "smugglers_stash",
        "weight": 1,
        "requires": {"background": "Criminal"},
        "title": "The Smugglers' Cache",
        "description": "You know the signs: a painted tyre, a loose slab behind a gas station. A smuggling crew hid a cache here before the roads closed, and nobody seems to be guarding it.",
        "choices": [
            {
                "label": "Crack it open quietly",
                "outcome": "The lock gives way and the convoy leaves with a decent haul before anyone notices.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "water", "amount": 3},
                    {"type": "resource", "resource": "scrap", "amount": 3},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Take everything, whatever it costs",
                "outcome": "A watchman opens fire as you strip the place. The haul is big, and some survivors are hurt.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 8},
                    {"type": "resource", "resource": "scrap", "amount": 8},
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Leave it",
                "outcome": "Somebody will be back for it. You would rather not be here when they are.",
                "effects": [],
            },
        ],
    },
    {
        "id": "toll_gang",
        "weight": 2,
        "requires": {"background": "Criminal"},
        "title": "Another Crew's Road",
        "description": "A rival crew has parked a flatbed across the road and put up a hand-painted toll sign. They have not noticed who is driving the lead vehicle yet.",
        "choices": [
            {
                "label": "Remind them who you are",
                "outcome": "Word gets around. The flatbed rolls aside, though a warning shot clips the convoy as you pass.",
                "effects": [
                    {"type": "vehicle_damage_pct", "amount": 4, "defense": True},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Pay the toll",
                "payment": True,
                "outcome": "They count the scrap twice and wave you through.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -4},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Take the long way round",
                "outcome": "You would rather not start a war today. The detour costs a day.",
                "effects": [
                    {"type": "delay", "amount": 1},
                ],
            },
        ],
    },

    # ------------------------------------------------------------------ Military
    {
        "id": "military_forgotten_depot",
        "weight": 2,
        "requires": {"background": "Military"},
        "title": "A Forgotten Supply Depot",
        "description": "You know those stencilled crate codes by heart. A quartermaster's depot sits half-buried behind a fence, never reported lost, never emptied. Your old paperwork would call this a routine requisition.",
        "choices": [
            {
                "label": "Requisition supplies by the book",
                "outcome": "You inventory every crate, sign nothing, and load exactly what the convoy needs. Old habits keep it quick.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "resource", "resource": "fuel", "amount": 5},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Strip the motor pool",
                "outcome": "Spare parts, jerry cans, a tool chest nobody counted. Your crew works through the afternoon and the vehicles are the better for it.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 6},
                    {"type": "vehicle_repair", "amount": 12},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Log it and move on",
                "outcome": "Somebody else may need it more. You note the grid reference and keep driving.",
                "effects": [],
            },
        ],
    },
    {
        "id": "military_old_unit_checkpoint",
        "weight": 2,
        "settlement": True,
        "requires": {"background": "Military"},
        "title": "Your Old Unit's Roadblock",
        "description": "A sandbagged roadblock, tired soldiers, and a patch on a sleeve you recognise. They are holding a stretch of road with less than they need, and they know exactly who you used to be.",
        "choices": [
            {
                "label": "Salute and ask for a resupply",
                "outcome": "The sergeant pretends not to see the stock number on the crates. 'One convoy, passing through,' he says.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "resource", "resource": "fuel", "amount": 1},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Take these stragglers aboard",
                "payment": True,
                "requires": {"free_seats_at_least": 1},
                "outcome": "The soldiers who lost their unit climb in. They do not talk much, but they know how to keep watch.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "resource", "resource": "fuel", "amount": 3},
                    {"type": "survivors", "amount": 4},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Wave and keep rolling",
                "outcome": "You return the salute and drive through. They are not your unit any more.",
                "effects": [],
            },
        ],
    },
    {
        "id": "military_wrecked_supply_convoy",
        "weight": 1,
        "requires": {"background": "Military"},
        "title": "The Wrecked Supply Convoy",
        "description": "Army trucks lie scattered across both lanes, doors open, nobody home. You can read the whole story in the skid marks, and you can tell which crates would still be worth carrying.",
        "choices": [
            {
                "label": "Recover parts from the wreckage",
                "outcome": "Military-grade spares fit your vehicles better than civilian junk. The repairs hold.",
                "effects": [
                    {"type": "vehicle_repair", "amount": 15},
                    {"type": "resource", "resource": "scrap", "amount": 3},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Sweep it in cover formation",
                "success_chance": 0.7,
                "outcome": "Two vehicles overwatch while the rest strip the trucks. Nothing moves, and you leave with a real haul.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 6},
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "scrap", "amount": 4},
                    {"type": "horde_gap", "amount": -10},
                ],
                "failure_outcome": "The wreck was not empty. Something shambles out of a cargo bay and your people take a few knocks before you drive clear.",
                "failure_effects": [
                    {"type": "injury", "amount": 1, "defense": True},
                    {"type": "vehicle_damage_pct", "amount": 3, "defense": True},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Mark it and drive on",
                "outcome": "You radio the position to nobody in particular and keep going.",
                "effects": [],
            },
        ],
    },

    # ------------------------------------------------------------------ Police
    {
        "id": "police_stalled_evac_bus",
        "weight": 2,
        "requires": {"background": "Police"},
        "title": "Stalled Evacuation Bus",
        "description": "A yellow evacuation bus sits dead in the left lane, a handful of civilians waving from the windows. You have run this exact drill before, only with radios that worked.",
        "choices": [
            {
                "label": "Run the evacuation procedure",
                "requires": {"free_seats_at_least": 3},
                "outcome": "You get them out in single file, count heads twice, and fit three of them into the convoy. They are scared, but they follow orders.",
                "effects": [
                    {"type": "survivors", "amount": 3},
                    {"type": "injury", "amount": 1},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Escort them to the nearest rally point",
                "outcome": "It takes the afternoon, but the rally point takes them in. The coordinator presses a few supplies into your hands.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "horde_gap", "amount": -15},
                ],
            },
            {
                "label": "Call it in and drive on",
                "outcome": "You radio the location and tell them help is coming. You are not sure it is.",
                "effects": [],
            },
        ],
    },
    {
        "id": "police_sheriff_substation",
        "weight": 2,
        "requires": {"background": "Police"},
        "title": "Abandoned Sheriff's Substation",
        "description": "The door is open and the lights are dead. A station like this has a locked cage, an evidence room and a break room that somebody always stocks. You know where everything is kept.",
        "choices": [
            {
                "label": "Open the supply cage",
                "outcome": "The key is on the third hook, where it always is. Spare parts, rations and a case of bottled water.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 5},
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "water", "amount": 3},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Search the evidence room",
                "success_chance": 0.65,
                "outcome": "Most of it is junk, but a locked fuel cabinet and a toolbox make it worth the time.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 6},
                    {"type": "resource", "resource": "scrap", "amount": 5},
                    {"type": "horde_gap", "amount": -10},
                ],
                "failure_outcome": "The evidence room was a trap of a different kind: a rotten, sealed door gives way and the smell drives your people out.",
                "failure_effects": [
                    {"type": "resource", "resource": "food", "amount": -2},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Leave it for the next patrol",
                "outcome": "Someone else will need it. You lock the door behind you, out of habit.",
                "effects": [],
            },
        ],
    },
    {
        "id": "police_looters_cornering_family",
        "weight": 1,
        "requires": {"background": "Police"},
        "title": "Looters and a Frightened Family",
        "description": "Three men with crowbars have a family backed against a minivan outside a pharmacy. The father is holding a car jack like a club. You have not worn the badge in months, but nobody told your hands.",
        "choices": [
            {
                "label": "Step in with the badge",
                "requires": {"free_seats_at_least": 1},
                "outcome": "The looters know the posture. They scatter with the supplies, but one throws a bottle on the way. The grateful family climbs aboard.",
                "effects": [
                    {"type": "survivors", "amount": 3},
                    {"type": "injury", "amount": 1, "defense": True},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Light them up with the siren",
                "requires": {"free_seats_at_least": 1},
                "outcome": "A wall of noise and flashing lights is enough. The looters flee, leaving the supplies. The grateful family climbs aboard.",
                "effects": [
                    {"type": "survivors", "amount": 3},
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Not our fight",
                "outcome": "You look at the road ahead. It does not feel right, but the convoy comes first.",
                "effects": [],
            },
        ],
    },

    # ------------------------------------------------------------------ Government
    {
        "id": "gov_relief_supply_point",
        "weight": 2,
        "requires": {"background": "Government"},
        "title": "An Unmanned Relief Point",
        "description": "A blue relief tent with a faded agency logo, crates stacked in neat rows. You wrote the distribution plan for sites like this one. It was supposed to have staff and a generator.",
        "choices": [
            {
                "label": "Requisition supplies per protocol",
                "outcome": "You tag, count and sign for every crate, then load them. The paperwork is pointless now, but it still feels right.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 5},
                    {"type": "resource", "resource": "water", "amount": 5},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Open the sealed storage trailers",
                "outcome": "The trailers hold generators and fuel for them. It takes hours to cut the seals, but nothing was left behind.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": 5},
                    {"type": "resource", "resource": "fuel", "amount": 4},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Leave it for the next team",
                "outcome": "Someone out here still needs it. You file a note and move on.",
                "effects": [],
            },
        ],
    },
    {
        "id": "gov_relief_camp_registry",
        "weight": 2,
        "settlement": True,
        "requires": {"background": "Government"},
        "title": "The Relief Camp Registry",
        "description": "A camp of tents and car roofs, run by one exhausted clerk with a clipboard. They are short of everything, and he recognises your agency's badge from across the field.",
        "choices": [
            {
                "label": "Take registered survivors aboard",
                "requires": {"free_seats_at_least": 2},
                "outcome": "The clerk crosses some names off his list and hands them over like an official transfer. They climb in without a word.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "survivors", "amount": 3},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Share your logistics plan",
                "outcome": "You spend the afternoon redrawing their supply routes. In return the camp parts with a share of its reserves.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 4},
                    {"type": "resource", "resource": "scrap", "amount": 3},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Move on",
                "outcome": "You wave to the clerk and leave. He goes back to his clipboard.",
                "effects": [],
            },
        ],
    },
    {
        "id": "gov_quarantine_checkpoint",
        "weight": 1,
        "settlement": True,
        "requires": {"background": "Government"},
        "title": "A Quarantine Checkpoint",
        "description": "A tired officer in a hazard suit waves the convoy to a halt beside a chain-link gate. The rules are rules, but you know which forms matter and which ones nobody reads.",
        "choices": [
            {
                "label": "Show your credentials",
                "outcome": "He reads your pass, nods, and waves you through. A box of bottled water and a few rations land in the lead vehicle.",
                "effects": [
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Argue for priority fuel",
                "success_chance": 0.6,
                "outcome": "You cite the right regulation. He sighs, signs the slip and lets you fill your tanks.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 8},
                    {"type": "horde_gap", "amount": -6},
                ],
                "failure_outcome": "The officer does not budge. You lose hours at the gate while he double-checks every vehicle.",
                "failure_effects": [
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Skip it by the service road",
                "outcome": "A dirt road runs around the gate. It adds a long detour, a day's driving, but nobody asks for papers.",
                "effects": [
                    {"type": "delay", "amount": 1},
                ],
            },
        ],
    },

    # ------------------------------------------------------------------ Corporate
    {
        "id": "corp_company_depot",
        "weight": 2,
        "requires": {"background": "Corporate"},
        "title": "Company Depot, Branch 14",
        "description": "You recognise the logo on the gate, and the key card in your pocket still has the right stripe. The depot was supposed to be shut down, but nobody ever wiped its access list.",
        "choices": [
            {
                "label": "Badge in and load the pallets",
                "outcome": "The turnstile clicks. Whole pallets of stock are still shrink-wrapped, and the loaders do the rest.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "resource", "resource": "scrap", "amount": 4},
                    {"type": "horde_gap", "amount": -8},
                ],
            },
            {
                "label": "Fill the tanks at the depot pumps",
                "outcome": "The company's own fuel tanks were never drained. You top up every vehicle and fill a few spare cans.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": 10},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Lock the gate and move on",
                "outcome": "You swipe out and leave it as you found it, for whoever comes next.",
                "effects": [],
            },
        ],
    },
    {
        "id": "corp_stranded_freight_driver",
        "weight": 2,
        "requires": {"background": "Corporate"},
        "title": "A Stranded Freight Driver",
        "description": "A freight company driver sits on the bumper of his dead rig, a tarp pulled over the trailer. He knows what you are from your plates, and he knows what is under the tarp.",
        "choices": [
            {
                "label": "Buy his cargo at wholesale",
                "payment": True,
                "outcome": "He names a price, you counter, and you agree on an invoice that means nothing now. The crates are real.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -4},
                    {"type": "resource", "resource": "food", "amount": 5},
                    {"type": "resource", "resource": "water", "amount": 5},
                    {"type": "resource", "resource": "fuel", "amount": 4},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Hire him on",
                "requires": {"free_seats_at_least": 1},
                "outcome": "He reads the offer, shrugs, and takes a seat. He turns out to know trucks, and he starts fixing yours that night.",
                "effects": [
                    {"type": "survivors", "amount": 1},
                    {"type": "resource", "resource": "food", "amount": 1},
                    {"type": "resource", "resource": "water", "amount": 1},
                    {"type": "vehicle_repair", "amount": 10},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Wish him luck",
                "outcome": "You pass him and drive on. He waves, unsurprised.",
                "effects": [],
            },
        ],
    },
    {
        "id": "corp_liquidation_sale",
        "weight": 1,
        "settlement": True,
        "requires": {"background": "Corporate"},
        "title": "Liquidation Sale",
        "description": "A man in a pressed shirt stands behind a folding table at the edge of a warehouse lot, a hand-lettered 'EVERYTHING MUST GO' sign over his shoulder. He used to run regional accounts. He is delighted to see a fellow professional.",
        "choices": [
            {
                "label": "Negotiate a bulk discount",
                "payment": True,
                "outcome": "You haggle with the ease of long practice. He lowers the price twice, and you leave with a well-packed trunk.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -5},
                    {"type": "resource", "resource": "fuel", "amount": 6},
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Sell your surplus fuel",
                "payment": True,
                "outcome": "He pays in scrap and spare parts, and does not ask what the fuel is for.",
                "effects": [
                    {"type": "resource", "resource": "fuel", "amount": -4},
                    {"type": "resource", "resource": "scrap", "amount": 8},
                    {"type": "horde_gap", "amount": -4},
                ],
            },
            {
                "label": "Decline politely",
                "outcome": "You exchange business cards that mean nothing and drive on.",
                "effects": [],
            },
        ],
    },

    # ------------------------------------------------------------------ Civilian
    {
        "id": "civ_familiar_face",
        "weight": 2,
        "requires": {"background": "Civilian"},
        "title": "A Familiar Face",
        "description": "A woman walking the shoulder with a backpack stops and stares at the lead vehicle. She lives, or lived, three streets from you. She has a neighbour with her, and they are both very thin.",
        "choices": [
            {
                "label": "Take them in",
                "payment": True,
                "requires": {"free_seats_at_least": 2},
                "outcome": "You do not ask questions. You find them seats, a blanket and something to eat.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": -2},
                    {"type": "resource", "resource": "water", "amount": -2},
                    {"type": "survivors", "amount": 2},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Trade news for supplies",
                "outcome": "You swap stories about what happened to the street. She hands over a few things she was carrying for the road.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 2},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Wave and drive on",
                "outcome": "You wave back. In the mirror she gets smaller and smaller, and you try not to look.",
                "effects": [],
            },
        ],
    },
    {
        "id": "civ_duct_tape_and_hope",
        "weight": 2,
        "requires": {"background": "Civilian"},
        "title": "Duct Tape and Hope",
        "description": "Something is rattling under the second vehicle, and nobody in the convoy is a mechanic. A repair video you once watched may or may not help. There is a roadside wreck with plenty of parts on it.",
        "choices": [
            {
                "label": "Patch it with scrap",
                "payment": True,
                "outcome": "Wire, tape and a jack handle. It looks awful, but it holds.",
                "effects": [
                    {"type": "resource", "resource": "scrap", "amount": -2},
                    {"type": "vehicle_repair", "amount": 20},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Pull parts off the wreck",
                "outcome": "It takes hours and a lot of skinned knuckles. The parts do not quite fit, but they fit enough.",
                "effects": [
                    {"type": "vehicle_repair", "amount": 12},
                    {"type": "resource", "resource": "scrap", "amount": 2},
                    {"type": "horde_gap", "amount": -10},
                ],
            },
            {
                "label": "Turn the radio up and ignore it",
                "outcome": "The rattle fades into the road noise. You hope it stays that way.",
                "effects": [],
            },
        ],
    },
    {
        "id": "civ_community_garden",
        "weight": 1,
        "requires": {"background": "Civilian"},
        "title": "The Community Garden",
        "description": "Behind a church and a rusting playground, a community garden has grown wild: tomatoes, squash, beans, and a rain barrel half full. It looks like the kind of place a neighbourhood would have looked after together.",
        "choices": [
            {
                "label": "Pick what is ripe",
                "outcome": "You take only what is ready and leave the rest to grow. It is a small, quiet haul.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 4},
                    {"type": "resource", "resource": "water", "amount": 2},
                    {"type": "horde_gap", "amount": -6},
                ],
            },
            {
                "label": "Strip the whole garden",
                "success_chance": 0.75,
                "outcome": "Every row, every barrel, every last jar from the church cellar. The convoy eats well for days.",
                "effects": [
                    {"type": "resource", "resource": "food", "amount": 8},
                    {"type": "resource", "resource": "water", "amount": 4},
                    {"type": "horde_gap", "amount": -12},
                ],
                "failure_outcome": "A dog that belonged to somebody once guards the cellar. Your people drag out what they can, bitten and bruised.",
                "failure_effects": [
                    {"type": "resource", "resource": "food", "amount": 3},
                    {"type": "injury", "amount": 2, "defense": True},
                    {"type": "horde_gap", "amount": -12},
                ],
            },
            {
                "label": "Leave it for the neighbours",
                "outcome": "Somebody still tends this place. You leave a note, and a few beans on the church steps.",
                "effects": [],
            },
        ],
    },
]

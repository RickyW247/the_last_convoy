"""Vehicle configuration for THE LAST CONVOY.

This module contains data only (plus a few small lookups: vehicle_ability_keys, defense_bonus, ability_info /
ability_infos, short_vehicle_name and random_find_types) and deliberately does not import main.py or pygame.
"""
from config import (CONSTRUCTION_ABILITY_EFFECTS, MEDICAL_RECOVER_RATE, INJURY_RECOVER_RATE,
                    RECOVERY_SUPPORT_RECOVERY_DISCOUNT, RECOVERY_SUPPORT_REPAIR_DISCOUNT, MILITARY_DEFENSE_BONUS,
                    ARMORED_ESCORT_DAMAGE_CUT_PCT, EXPERIMENTAL_ARMOR_NEGATE_CHANCE,
                    SUPPLY_RUN_SCRAP_BONUS, COLD_STORAGE_FOOD_BONUS, WATER_PURIFICATION_BONUS, FRESH_RATIONS_SURVIVORS_PER_FOOD_BONUS,
                    FUEL_RESERVE_BONUS, CROWD_CRUSHER_KILLS_CUT, SCOUT_AMBUSH_AVOID_CHANCE, LOCAL_KNOWLEDGE_FIND_FACTOR, SURVIVORS_PER_FOOD,
                    FUNERAL_PROCESSION_HORDE_SLOWDOWN_KM, TROOP_TRANSPORT_INJURIES_SPARED, TACTICAL_COMMAND_SURVIVORS_SPARED,
                    NEED_RECOVER_RATES,
                    WATER_TANK_THIRST_RECOVER_RATE, GRITTER_SLOWDOWN_CUT, GRITTER_WEATHERS, STORM_REPAIRS_RESTORE_FRACTION,
                    WEATHER_REPORT_SHOWN, PACE_CAR_SPEED_FACTOR, SIGHTSEERS_SPECIAL_EVENT_FACTOR,
                    PRESIDENTIAL_WILLING_BONUS, PRESIDENTIAL_SETTLEMENT_REFUSAL_FACTOR, PRESIDENTIAL_JOIN_COST_CUT,
                    PRESIDENTIAL_EVAC_BERTHS, HIGH_ROLLER_SCRAP_DISCOUNT, CURFEW_PATROL_CHILD_FACTOR, REST_STOP_USE_FACTOR, SALVAGE_BAY_SCRAP,
                    SOLAR_CHARGE_FUEL, scraps)

# Scrap needed to recover each vehicle (specialist and heavy vehicles cost more).
RECOVERY_COSTS = {
    "Semi-Truck": 5,
    "Fuel Tanker": 6,
    "Ambulance": 4,
    "Military Humvee": 5,
    "Tow/Recovery Truck": 4,
    "Box Truck": 4,
    "City Bus": 4,
    "Motorhome": 4,
    "Fire Engine": 6,
    # New roster (design doc sections 5 and 20): heavy, military and "expensive to maintain" vehicles cost more.
    "Coach Bus": 4,
    "Moving Truck": 5,
    "Utility Service Truck": 4,
    "Flatbed Truck": 5,
    "Refrigerated Truck": 5,
    "Dump Truck": 6,
    "Car Carrier Truck": 6,
    "Prison Transport Bus": 5,
    "Road Maintenance Truck": 4,
    "Garbage Truck": 5,
    "Military Cargo Truck": 5,
    "Armored Personnel Carrier": 6,
    "Mobile Command Vehicle": 6,
    "Moon Rover": 5,
    "Limousine": 5,
    "TV Broadcasting Van": 4,
    "Tank": 8,
    "Excavator": 6,
    "Bulldozer": 7,
    "Crane Truck": 6,
    "Wrecking Ball Truck": 8,
    "Monster Truck": 5,
    "Armored Cash Truck": 5,
    "Tourist Bus": 5,
    "Mobile Laboratory": 5,
    "Prototype Military Vehicle": 7,
    "Presidential Limo": 6,
    "Formula 1 Car": 7,
}

# Prototype baseline values for the eight vehicle types from the design document.
# These are initial balancing values and can be tuned during playtesting.
VEHICLE_SPECS = {
    "Pickup Truck": {"speed": 70, "health": 80, "passengers": 2, "cargo": 40, "defense": 5, "fuel_capacity": 10, "fuel_consumption": 8},
    "Passenger Van": {"speed": 65, "health": 90, "passengers": 8, "cargo": 35, "defense": 3, "fuel_capacity": 12, "fuel_consumption": 10},
    "School Bus": {"speed": 45, "health": 130, "passengers": 30, "cargo": 50, "defense": 4, "fuel_capacity": 22, "fuel_consumption": 18},
    "Semi-Truck": {"speed": 45, "health": 150, "passengers": 3, "cargo": 50, "defense": 6, "fuel_capacity": 28, "fuel_consumption": 22},
    "Fuel Tanker": {"speed": 40, "health": 140, "passengers": 2, "cargo": 30, "defense": 5, "fuel_capacity": 60, "fuel_consumption": 24},
    "Ambulance": {"speed": 60, "health": 85, "passengers": 4, "cargo": 30, "defense": 3, "fuel_capacity": 14, "fuel_consumption": 11},
    "Military Humvee": {"speed": 75, "health": 100, "passengers": 5, "cargo": 20, "defense": 15, "fuel_capacity": 15, "fuel_consumption": 12},
    "Tow/Recovery Truck": {"speed": 50, "health": 120, "passengers": 3, "cargo": 50, "defense": 7, "fuel_capacity": 20, "fuel_consumption": 16},
    # Expanded roster (design doc section 5). Same untested baseline values, to be tuned during playtesting.
    "Sedan": {"speed": 75, "health": 70, "passengers": 4, "cargo": 15, "defense": 2, "fuel_capacity": 9, "fuel_consumption": 6},
    "Civilian SUV": {"speed": 68, "health": 80, "passengers": 6, "cargo": 25, "defense": 2, "fuel_capacity": 11, "fuel_consumption": 8},
    "Utility SUV": {"speed": 68, "health": 95, "passengers": 5, "cargo": 30, "defense": 5, "fuel_capacity": 13, "fuel_consumption": 10},
    "Postal Van": {"speed": 62, "health": 85, "passengers": 2, "cargo": 50, "defense": 3, "fuel_capacity": 12, "fuel_consumption": 9},
    "Box Truck": {"speed": 48, "health": 110, "passengers": 2, "cargo": 70, "defense": 4, "fuel_capacity": 20, "fuel_consumption": 15},
    "City Bus": {"speed": 50, "health": 120, "passengers": 22, "cargo": 30, "defense": 3, "fuel_capacity": 20, "fuel_consumption": 15},
    "Motorhome": {"speed": 50, "health": 105, "passengers": 10, "cargo": 25, "defense": 3, "fuel_capacity": 22, "fuel_consumption": 17},
    "Fire Engine": {"speed": 50, "health": 160, "passengers": 4, "cargo": 35, "defense": 8, "fuel_capacity": 26, "fuel_consumption": 22},
    # Added from design doc sections 5 and 20. Untested baseline values, to be tuned during playtesting.
    # Civilian and passenger vehicles (design doc 5.2)
    "Hatchback": {"speed": 72, "health": 65, "passengers": 3, "cargo": 12, "defense": 2, "fuel_capacity": 8, "fuel_consumption": 5},
    "Taxi": {"speed": 76, "health": 72, "passengers": 4, "cargo": 10, "defense": 2, "fuel_capacity": 9, "fuel_consumption": 7},
    "Station Wagon": {"speed": 72, "health": 75, "passengers": 5, "cargo": 28, "defense": 2, "fuel_capacity": 10, "fuel_consumption": 7},
    "Minivan": {"speed": 66, "health": 80, "passengers": 7, "cargo": 22, "defense": 2, "fuel_capacity": 11, "fuel_consumption": 8},
    "Coach Bus": {"speed": 55, "health": 125, "passengers": 28, "cargo": 50, "defense": 3, "fuel_capacity": 28, "fuel_consumption": 22},
    "Sports Car": {"speed": 95, "health": 55, "passengers": 2, "cargo": 6, "defense": 1, "fuel_capacity": 9, "fuel_consumption": 9},
    # Motorcycles and lightweight vehicles (5.3)
    "Motorcycle": {"speed": 90, "health": 35, "passengers": 1, "cargo": 4, "defense": 1, "fuel_capacity": 4, "fuel_consumption": 2},
    "Dirt Bike": {"speed": 80, "health": 30, "passengers": 1, "cargo": 3, "defense": 1, "fuel_capacity": 3, "fuel_consumption": 2},
    "Scooter": {"speed": 45, "health": 25, "passengers": 1, "cargo": 3, "defense": 0, "fuel_capacity": 2, "fuel_consumption": 1},
    # Cargo and commercial vehicles (5.4)
    "Delivery Van": {"speed": 64, "health": 90, "passengers": 2, "cargo": 65, "defense": 3, "fuel_capacity": 14, "fuel_consumption": 10},
    "Moving Truck": {"speed": 46, "health": 115, "passengers": 3, "cargo": 75, "defense": 4, "fuel_capacity": 22, "fuel_consumption": 17},
    "Utility Service Truck": {"speed": 55, "health": 110, "passengers": 3, "cargo": 30, "defense": 5, "fuel_capacity": 18, "fuel_consumption": 13},
    "Flatbed Truck": {"speed": 52, "health": 110, "passengers": 2, "cargo": 65, "defense": 4, "fuel_capacity": 20, "fuel_consumption": 15},
    "Refrigerated Truck": {"speed": 45, "health": 115, "passengers": 2, "cargo": 60, "defense": 4, "fuel_capacity": 22, "fuel_consumption": 18},
    "Dump Truck": {"speed": 40, "health": 140, "passengers": 2, "cargo": 65, "defense": 6, "fuel_capacity": 24, "fuel_consumption": 20},
    "Landscaping Truck": {"speed": 58, "health": 95, "passengers": 3, "cargo": 35, "defense": 3, "fuel_capacity": 14, "fuel_consumption": 11},
    "Garbage Truck": {"speed": 42, "health": 135, "passengers": 3, "cargo": 50, "defense": 5, "fuel_capacity": 22, "fuel_consumption": 18},
    "Car Carrier Truck": {"speed": 42, "health": 130, "passengers": 2, "cargo": 45, "defense": 5, "fuel_capacity": 25, "fuel_consumption": 20},
    # Emergency-service vehicles (5.5)
    "Police SUV": {"speed": 76, "health": 95, "passengers": 3, "cargo": 20, "defense": 8, "fuel_capacity": 13, "fuel_consumption": 10},
    "Police Sedan": {"speed": 78, "health": 75, "passengers": 3, "cargo": 12, "defense": 5, "fuel_capacity": 10, "fuel_consumption": 8},
    "Prison Transport Bus": {"speed": 48, "health": 125, "passengers": 20, "cargo": 40, "defense": 7, "fuel_capacity": 20, "fuel_consumption": 15},
    "Road Maintenance Truck": {"speed": 52, "health": 115, "passengers": 2, "cargo": 28, "defense": 5, "fuel_capacity": 18, "fuel_consumption": 14},
    # Military vehicles (5.6)
    "Military Cargo Truck": {"speed": 45, "health": 140, "passengers": 6, "cargo": 80, "defense": 10, "fuel_capacity": 24, "fuel_consumption": 20},
    "Armored Personnel Carrier": {"speed": 50, "health": 180, "passengers": 10, "cargo": 12, "defense": 20, "fuel_capacity": 28, "fuel_consumption": 24},
    "Mobile Command Vehicle": {"speed": 48, "health": 130, "passengers": 6, "cargo": 18, "defense": 8, "fuel_capacity": 24, "fuel_consumption": 22},
    # Bonus vehicles (design doc 20.2.1); see BONUS_VEHICLES
    "Hearse": {"speed": 62, "health": 75, "passengers": 3, "cargo": 15, "defense": 2, "fuel_capacity": 12, "fuel_consumption": 10},
    "Limousine": {"speed": 60, "health": 75, "passengers": 9, "cargo": 15, "defense": 2, "fuel_capacity": 14, "fuel_consumption": 13},
    "Presidential Limo": {"speed": 55, "health": 170, "passengers": 6, "cargo": 12, "defense": 16, "fuel_capacity": 20, "fuel_consumption": 19},
    "Ice Cream Van": {"speed": 52, "health": 65, "passengers": 2, "cargo": 22, "defense": 1, "fuel_capacity": 12, "fuel_consumption": 9},
    "TV Broadcasting Van": {"speed": 55, "health": 90, "passengers": 4, "cargo": 20, "defense": 3, "fuel_capacity": 16, "fuel_consumption": 14},
    "Clown Car": {"speed": 30, "health": 30, "passengers": 14, "cargo": 4, "defense": 0, "fuel_capacity": 8, "fuel_consumption": 6},
    "Tank": {"speed": 28, "health": 250, "passengers": 3, "cargo": 8, "defense": 30, "fuel_capacity": 30, "fuel_consumption": 32},
    "Excavator": {"speed": 20, "health": 160, "passengers": 1, "cargo": 5, "defense": 6, "fuel_capacity": 22, "fuel_consumption": 22},
    "Bulldozer": {"speed": 22, "health": 180, "passengers": 1, "cargo": 5, "defense": 8, "fuel_capacity": 24, "fuel_consumption": 24},
    "Crane Truck": {"speed": 35, "health": 140, "passengers": 2, "cargo": 20, "defense": 5, "fuel_capacity": 24, "fuel_consumption": 20},
    "Wrecking Ball Truck": {"speed": 18, "health": 150, "passengers": 2, "cargo": 5, "defense": 4, "fuel_capacity": 22, "fuel_consumption": 24},
    # Additional potential bonus vehicles (20.2.2)
    "Monster Truck": {"speed": 55, "health": 130, "passengers": 2, "cargo": 10, "defense": 5, "fuel_capacity": 18, "fuel_consumption": 18},
    "Armored Cash Truck": {"speed": 55, "health": 140, "passengers": 3, "cargo": 20, "defense": 14, "fuel_capacity": 14, "fuel_consumption": 12},
    "Vintage Police Car": {"speed": 70, "health": 65, "passengers": 3, "cargo": 8, "defense": 3, "fuel_capacity": 10, "fuel_consumption": 9},
    "Tourist Bus": {"speed": 52, "health": 115, "passengers": 32, "cargo": 30, "defense": 3, "fuel_capacity": 28, "fuel_consumption": 24},
    "Mobile Laboratory": {"speed": 50, "health": 110, "passengers": 4, "cargo": 20, "defense": 4, "fuel_capacity": 18, "fuel_consumption": 15},
    "Food Truck": {"speed": 50, "health": 100, "passengers": 3, "cargo": 30, "defense": 3, "fuel_capacity": 16, "fuel_consumption": 13},
    "Prototype Military Vehicle": {"speed": 80, "health": 120, "passengers": 4, "cargo": 12, "defense": 18, "fuel_capacity": 22, "fuel_consumption": 26},
    # Rugged solar-assisted explorer: tough and very frugal with fuel, but slow with modest cargo. Untested baseline values.
    "Moon Rover": {"speed": 48, "health": 130, "passengers": 4, "cargo": 40, "defense": 6, "fuel_capacity": 18, "fuel_consumption": 8},
    # Speed-run reward (achievement "Chequered Flag"): the fastest vehicle in the game, and the most fragile.
    "Formula 1 Car": {"speed": 120, "health": 40, "passengers": 1, "cargo": 2, "defense": 0, "fuel_capacity": 6, "fuel_consumption": 14},
}

# Passive special abilities (design doc section 6): vehicle type -> its ONE ability key. The game reads the key
# ("medical_care": conditions.py; "recovery_support" and the military ones: see config.py for the numbers). Every military
# vehicle except the Mobile Command Vehicle also gives convoy defense as part of its ability (MILITARY_DEFENSE_BONUS).
# Not every vehicle has one; ABILITY_INFO below says how each is shown on the vehicles screen.
VEHICLE_ABILITIES = {
    "Ambulance": "medical_care",
    "Military Humvee": "reinforced_protection",
    "Military Cargo Truck": "supply_run",
    "Armored Personnel Carrier": "troop_transport",
    "Tank": "armored_escort",
    "Mobile Command Vehicle": "tactical_command",
    "Prototype Military Vehicle": "experimental_armor",
    "Tow/Recovery Truck": "recovery_support",
    "Refrigerated Truck": "cold_storage",
    "Food Truck": "fresh_rations",
    "Fuel Tanker": "fuel_reserve",
    "Mobile Laboratory": "water_purification",
    "Motorcycle": "scout",
    "Dirt Bike": "scout",
    "Scooter": "scout",
    "Postal Van": "local_knowledge",
    "Bulldozer": "plough_through",
    "Hearse": "funeral_procession",
    "Wrecking Ball Truck": "demolition",
    "Excavator": "dig_and_shore",
    "Crane Truck": "heavy_lift",
    "Ice Cream Van": "cool_treats",
    "Fire Engine": "water_tank",
    "Road Maintenance Truck": "gritter",
    "Utility Service Truck": "storm_repairs",
    "TV Broadcasting Van": "weather_report",
    "Formula 1 Car": "pace_car",
    "Tourist Bus": "sightseers",
    "Presidential Limo": "presidential_authority",
    "Limousine": "high_roller",
    "Vintage Police Car": "curfew_patrol",
    "Motorhome": "rest_stop",
    "Car Carrier Truck": "salvage_bay",
    "Clown Car": "clown_car",
    "Armored Cash Truck": "hidden_stash",
    "Monster Truck": "crowd_crusher",
    "Moon Rover": "solar_charge",
}


def vehicle_ability_keys(vehicle_type):
    """The ability keys of the vehicle type: a tuple with its one ability, or an empty tuple when it has none."""
    key = VEHICLE_ABILITIES.get(vehicle_type)
    return (key,) if key else ()


_CE = CONSTRUCTION_ABILITY_EFFECTS   # the numbers are in config.py; the texts below are built from them

# Display text of each ability key: its name, a "text" (one or two short sentences) and a "short" form for narrow cards.
ABILITY_INFO = {
    "medical_care": {
        "name": "Medical Care",
        "text": f"Injured survivors heal faster ({round(MEDICAL_RECOVER_RATE * 100)}%/day, not {round(INJURY_RECOVER_RATE * 100)}%), "
                f"and a Blizzard's cold does not slow them.",
        "short": "Injured heal faster, even in a Blizzard.",
    },
    "reinforced_protection": {
        "name": "Reinforced Protection",
        # The number is the vehicle's own (MILITARY_DEFENSE_BONUS); ability_info() fills it in.
        "text": "+{bonus} defense for the whole convoy.",
        "short": "+{bonus} convoy defense.",
    },
    "recovery_support": {
        "name": "Recovery Support",
        "text": (f"Repairs and recoveries cost {scraps(RECOVERY_SUPPORT_REPAIR_DISCOUNT)} less."
                 if RECOVERY_SUPPORT_REPAIR_DISCOUNT == RECOVERY_SUPPORT_RECOVERY_DISCOUNT else
                 f"Repairs cost {scraps(RECOVERY_SUPPORT_REPAIR_DISCOUNT)} less, recoveries {scraps(RECOVERY_SUPPORT_RECOVERY_DISCOUNT)} less."),
        "short": f"-{scraps(RECOVERY_SUPPORT_REPAIR_DISCOUNT)} on repairs and recoveries.",
    },
    "cold_storage": {
        "name": "Cold Storage",
        "text": f"Every search that finds food finds +{COLD_STORAGE_FOOD_BONUS} more.",
        "short": f"+{COLD_STORAGE_FOOD_BONUS} food when scavenging finds food.",
    },
    "fresh_rations": {
        "name": "Fresh Rations",
        "text": f"One food feeds {SURVIVORS_PER_FOOD + FRESH_RATIONS_SURVIVORS_PER_FOOD_BONUS} survivors a day, not {SURVIVORS_PER_FOOD}.",
        "short": f"Food feeds {SURVIVORS_PER_FOOD + FRESH_RATIONS_SURVIVORS_PER_FOOD_BONUS} survivors, not {SURVIVORS_PER_FOOD}.",
    },
    "rest_stop": {
        "name": "Rest Stop",
        "text": f"Rest days (repair, scavenge, upgrade, recover) use {round((1 - REST_STOP_USE_FACTOR) * 100)}% less food and water.",
        "short": f"Rest days use {round((1 - REST_STOP_USE_FACTOR) * 100)}% less food and water.",
    },
    "clown_car": {
        "name": "Big Top Surprise",
        "text": "Every day the Clown Car pops out a random surprise: food, water, scrap, fuel, a repair, a stray survivor or, very rarely, a whole vehicle.",
        "short": "A random gift every day.",
    },
    "crowd_crusher": {
        "name": "Crowd Crusher",
        "text": f"When the horde overruns the convoy, its attacks kill {round(CROWD_CRUSHER_KILLS_CUT * 100)}% fewer survivors.",
        "short": f"-{round(CROWD_CRUSHER_KILLS_CUT * 100)}% survivors lost to horde attacks.",
    },
    "hidden_stash": {
        "name": "Hidden Stash",
        "text": "Scrap is locked away in the vault: it does not count towards the cargo limit, so the convoy can carry unlimited scrap.",
        "short": "Scrap does not use cargo space.",
    },
    "salvage_bay": {
        "name": "Salvage Bay",
        "text": f"Every vehicle that is wrecked or abandoned gives back {scraps(SALVAGE_BAY_SCRAP)}: the carrier hauls the remains.",
        "short": f"+{scraps(SALVAGE_BAY_SCRAP)} per wrecked / abandoned vehicle.",
    },
    "water_purification": {
        "name": "Water Purification",
        "text": f"Every search that finds water finds +{WATER_PURIFICATION_BONUS} more.",
        "short": f"+{WATER_PURIFICATION_BONUS} water when scavenging finds water.",
    },
    "fuel_reserve": {
        "name": "Fuel Reserve",
        "text": f"Every search that finds fuel finds +{FUEL_RESERVE_BONUS} more.",
        "short": f"+{FUEL_RESERVE_BONUS} fuel when scavenging finds fuel.",
    },
    "solar_charge": {
        "name": "Solar Charge",
        "text": "Fuel from the sun on every travel day: " + ", ".join(f"+{fuel} in {weather}" for weather, fuel in SOLAR_CHARGE_FUEL.items()) + ".",
        "short": "Sunny travel days: " + ", ".join(f"+{fuel} {weather}" for weather, fuel in SOLAR_CHARGE_FUEL.items()) + " fuel.",
    },
    "scout": {
        "name": "Scout",
        "text": f"{round(SCOUT_AMBUSH_AVOID_CHANCE * 100)}% chance to spot a road ambush and avoid it. Each extra scout vehicle adds another try (about 44% with two, 58% with three).",
        "short": f"{round(SCOUT_AMBUSH_AVOID_CHANCE * 100)}% chance to avoid an ambush; stacks per scout.",
    },
    "local_knowledge": {
        "name": "Local Knowledge",
        "text": f"+{round((LOCAL_KNOWLEDGE_FIND_FACTOR - 1) * 100)}% chance to find survivors or abandoned vehicles while scavenging.",
        "short": f"+{round((LOCAL_KNOWLEDGE_FIND_FACTOR - 1) * 100)}% survivor / vehicle finds.",
    },
    # The other military abilities; ability_info() adds each vehicle's convoy defense bonus to their texts.
    "troop_transport": {
        "name": "Troop Transport",
        "text": f"Ambushes and horde attacks wound {TROOP_TRANSPORT_INJURIES_SPARED} fewer survivor.",
        "short": f"-{TROOP_TRANSPORT_INJURIES_SPARED} survivor wounded per attack.",
    },
    "armored_escort": {
        "name": "Armored Escort",
        "text": f"Ambush and horde-attack damage to vehicles cut by {ARMORED_ESCORT_DAMAGE_CUT_PCT}%.",
        "short": f"-{ARMORED_ESCORT_DAMAGE_CUT_PCT}% attack damage.",
    },
    "supply_run": {
        "name": "Supply Run",
        "text": f"Every successful search at the Military Base finds +{scraps(SUPPLY_RUN_SCRAP_BONUS)}.",
        "short": f"+{scraps(SUPPLY_RUN_SCRAP_BONUS)} per Military Base search.",
    },
    "experimental_armor": {
        "name": "Experimental Armor",
        "text": f"{round(EXPERIMENTAL_ARMOR_NEGATE_CHANCE * 100)}% chance that an ambush does no damage and wounds nobody.",
        "short": f"{round(EXPERIMENTAL_ARMOR_NEGATE_CHANCE * 100)}% chance to shrug off an ambush.",
    },
    "tactical_command": {
        "name": "Tactical Command",
        "text": f"Events that would cost survivors cost {TACTICAL_COMMAND_SURVIVORS_SPARED} fewer.",
        "short": f"-{TACTICAL_COMMAND_SURVIVORS_SPARED} survivor lost per event.",
        "result": "spared survivors",
    },
    "curfew_patrol": {
        "name": "Curfew Patrol",
        "text": f"Children are {round((1 - CURFEW_PATROL_CHILD_FACTOR) * 100)}% less likely to be among the people who join the convoy.",
        "short": f"-{round((1 - CURFEW_PATROL_CHILD_FACTOR) * 100)}% chance of children joining.",
    },
    "high_roller": {
        "name": "High Roller",
        "text": f"Paid event choices and upgrades cost {scraps(HIGH_ROLLER_SCRAP_DISCOUNT)} less.",
        "short": f"-{scraps(HIGH_ROLLER_SCRAP_DISCOUNT)} on paid choices and upgrades.",
    },
    "presidential_authority": {
        "name": "Presidential Authority",
        "text": f"Rescues cost {round(PRESIDENTIAL_JOIN_COST_CUT * 100)}% fewer supplies, and the Pacific ship has "
                f"+{PRESIDENTIAL_EVAC_BERTHS} berths.",
        "short": f"Cheaper rescues, +{PRESIDENTIAL_EVAC_BERTHS} ship berths.",
        # "variants": text shown instead for a player background (ability_info(..., background=)); Criminal gets the two
        # Untrusted Reputation helps in place of the cheaper rescues (convoy.presidential_join_cost_cut).
        "variants": {
            "Criminal": {
                "text": f"People are more willing to join, settlements refuse the convoy less often, and the Pacific ship "
                        f"has +{PRESIDENTIAL_EVAC_BERTHS} berths.",
                "short": f"Easier recruiting, +{PRESIDENTIAL_EVAC_BERTHS} ship berths.",
            },
        },
    },
    "funeral_procession": {
        "name": "Funeral Procession",
        "text": f"The horde advances {FUNERAL_PROCESSION_HORDE_SLOWDOWN_KM} km less each day.",
        "short": f"Horde -{FUNERAL_PROCESSION_HORDE_SLOWDOWN_KM} km/day.",
    },
    # The four construction abilities also carry "result": the verb phrase of the note an event result shows when the
    # ability changed something ("The Bulldozer's Plough Through cut the damage.").
    "plough_through": {
        "name": "Plough Through",
        "text": f"Clearing wreckage: vehicle damage cut by {_CE['plough_through']['wreckage']['damage_cut_pct']}%.",
        "short": f"-{_CE['plough_through']['wreckage']['damage_cut_pct']}% damage clearing wreckage.",
        "result": "cut the damage",
    },
    "demolition": {
        "name": "Demolition",
        "text": f"Clearing wreckage: {_CE['demolition']['wreckage']['gap_saved_km']} km less of the horde gap is lost.",
        "short": f"-{_CE['demolition']['wreckage']['gap_saved_km']} km horde loss clearing wreckage.",
        "result": "smashed a quicker way through",
    },
    "dig_and_shore": {
        "name": "Dig and Shore",
        "text": (f"Clearing wreckage: {_CE['dig_and_shore']['wreckage']['injuries_spared']} fewer survivor injured. "
                 f"Damaged bridges and structures: damage cut by {_CE['dig_and_shore']['structure']['damage_cut_pct']}%, "
                 f"{_CE['dig_and_shore']['structure']['gap_saved_km']} km less of the horde gap lost."),
        "short": "Safer wreckage and bridge work.",
        "result": "kept the crew safer",
    },
    "heavy_lift": {
        "name": "Heavy Lift",
        "text": f"Clearing wreckage or damaged structures salvages +{scraps(_CE['heavy_lift']['wreckage']['scrap_bonus'])}.",
        "short": f"+{scraps(_CE['heavy_lift']['wreckage']['scrap_bonus'])} clearing obstacles.",
        "result": "salvaged extra scrap",
    },
    "cool_treats": {
        "name": "Cool Treats",
        "text": "A Heatwave no longer slows the convoy or damages the vehicles.",
        "short": "Immune to Heatwave slowdown and damage.",
    },
    "water_tank": {
        "name": "Water Tank",
        "text": (f"A Heatwave no longer makes the convoy use more water. Thirsty survivors recover faster "
                 f"({round(WATER_TANK_THIRST_RECOVER_RATE * 100)}%/day, not {round(NEED_RECOVER_RATES['thirst'] * 100)}%)."),
        "short": "No Heatwave thirst; thirsty recover faster.",
    },
    "gritter": {
        "name": "Gritter",
        "text": f"{', '.join(GRITTER_WEATHERS[:-1])} and {GRITTER_WEATHERS[-1]} slow the convoy {round(GRITTER_SLOWDOWN_CUT * 100)}% less.",
        "short": f"-{round(GRITTER_SLOWDOWN_CUT * 100)}% slowdown in snow and heavy rain.",
    },
    "storm_repairs": {
        "name": "Storm Repairs",
        "text": (f"After weather damage, every vehicle that was hit gets back "
                 f"{round(STORM_REPAIRS_RESTORE_FRACTION * 100)}% of the health it lost."),
        "short": f"Restores {round(STORM_REPAIRS_RESTORE_FRACTION * 100)}% of weather damage.",
    },
    "pace_car": {
        "name": "Pace Car",
        "text": f"The whole convoy travels {round((PACE_CAR_SPEED_FACTOR - 1) * 100)}% faster.",
        "short": f"Convoy +{round((PACE_CAR_SPEED_FACTOR - 1) * 100)}% speed.",
    },
    "sightseers": {
        "name": "Sightseers",
        "text": f"Special survivor events are {SIGHTSEERS_SPECIAL_EVENT_FACTOR}x as likely to happen on the road.",
        "short": f"Special survivor events {SIGHTSEERS_SPECIAL_EVENT_FACTOR}x as likely.",
    },
    "weather_report": {
        "name": "Weather Report",
        "text": (f"The map shows the {WEATHER_REPORT_SHOWN} most likely kinds of weather for the selected trip, "
                 f"and how often damaging weather is expected."),
        "short": "Map shows the likely trip weather.",
    },
}


def defense_bonus(vehicle_type):
    """Convoy defense points the vehicle type's military ability gives (0 when it has none)."""
    return MILITARY_DEFENSE_BONUS.get(vehicle_type, 0)


def ability_info(vehicle_type, background=None):
    """The display info (name / text / short) of the vehicle type's one ability, or None when it has none. A military
    vehicle's text also states its convoy defense bonus (defense_bonus). `background` (the player's background name,
    Game.background) picks the ability's own "variants" text where it has one; None or any other background shows the
    normal text."""
    key = VEHICLE_ABILITIES.get(vehicle_type)
    if key is None:
        return None
    info = ABILITY_INFO[key]
    variant = info.get("variants", {}).get(background)
    if variant:
        info = {**info, **variant}
    bonus = defense_bonus(vehicle_type)
    if key == "reinforced_protection":   # its text is the defense bonus itself
        return {**info, "text": info["text"].format(bonus=bonus), "short": info["short"].format(bonus=bonus)}
    if bonus:
        return {**info, "text": f"{info['text']} +{bonus} defense for the whole convoy.",
                "short": f"{info['short']} +{bonus} defense."}
    return info


def ability_infos(vehicle_type, background=None):
    """ability_info() as a list (kept for callers that expect one); [] when the vehicle has no ability."""
    info = ability_info(vehicle_type, background)
    return [info] if info else []


# Short forms of the long vehicle names, for the table and the preview card when the full name does not fit in the
# larger font (the screen then shows the short name at 16 px rather than the full name at 8 px). Names not listed here
# are never shortened. Keep each short name to about 17 characters or fewer.
VEHICLE_SHORT_NAMES = {
    "Armored Personnel Carrier": "APC",
    "Prototype Military Vehicle": "Prototype Vehicle",
    "Road Maintenance Truck": "Road Maint. Truck",
    "Mobile Command Vehicle": "Command Vehicle",
    "Utility Service Truck": "Service Truck",
    "Military Cargo Truck": "Mil. Cargo Truck",
    "Prison Transport Bus": "Prison Bus",
}


def short_vehicle_name(vehicle_type):
    """The short form of a vehicle's name, or the name itself when it has none."""
    return VEHICLE_SHORT_NAMES.get(vehicle_type, vehicle_type)


# One-line descriptions shown on the vehicle preview card (they only describe the stats that exist).
VEHICLE_ROLES = {
    "Pickup Truck": "Versatile early-game hauler with decent cargo.",
    "Passenger Van": "Extra seats for rescued survivors.",
    "School Bus": "Huge passenger capacity; slow and thirsty for fuel.",
    "Semi-Truck": "Very high cargo capacity; slow with heavy fuel use.",
    "Fuel Tanker": "Huge fuel storage; slow, with little cargo.",
    "Ambulance": "Medical vehicle with modest cargo and seats.",
    "Military Humvee": "Strong defense and fast, but small.",
    "Tow/Recovery Truck": "Sturdy utility truck with decent cargo.",
    "Sedan": "Fast and fuel-efficient, but small and fragile.",
    "Civilian SUV": "All-round utility with moderate seats and cargo.",
    "Utility SUV": "Rugged off-roader with solid durability and cargo.",
    "Postal Van": "Practical light cargo hauler with good road speed.",
    "Box Truck": "High cargo capacity; slower, with few seats.",
    "City Bus": "Many seats; a little faster than a school bus.",
    "Motorhome": "Roomy with plenty of seats, but little heavy cargo.",
    "Fire Engine": "Very durable and well protected; slow and thirsty.",
    # Added from design doc sections 5 and 20.
    "Hatchback": "Compact and fuel-efficient, but very little room.",
    "Taxi": "Fast passenger car with little cargo space.",
    "Station Wagon": "Balanced speed and storage for a small car.",
    "Minivan": "Good seating for its size; light on protection and cargo.",
    "Coach Bus": "High passenger capacity and highway speed; costly to run.",
    "Sports Car": "Excellent speed, but almost no seats, cargo or protection.",
    "Motorcycle": "Very fast and thrifty with fuel; carries one rider.",
    "Dirt Bike": "Light rough-terrain bike; tiny capacity.",
    "Scooter": "Sips fuel and is easy to keep running; slow and fragile.",
    "Delivery Van": "Versatile light cargo hauler with reasonable speed.",
    "Moving Truck": "High cargo capacity; slow and thirsty.",
    "Utility Service Truck": "Maintenance truck with less storage than a cargo truck.",
    "Flatbed Truck": "Hauls bulky loads; few seats and an exposed bed.",
    "Refrigerated Truck": "Large cargo box with high running costs.",
    "Dump Truck": "Heavy-duty bulk hauler with poor fuel economy.",
    "Landscaping Truck": "Practical work truck with room for tools and a few seats.",
    "Garbage Truck": "Sturdy, slow hauler with plenty of cargo room; thirsty.",
    "Car Carrier Truck": "Big, heavy transporter; slow with high fuel use.",
    "Police SUV": "Fast and protective, with little cargo or seating.",
    "Police Sedan": "Quick response car with light protection; fragile.",
    "Prison Transport Bus": "Armoured bus with many seats; slow, with little cargo.",
    "Road Maintenance Truck": "Tool-laden utility truck with few seats.",
    "Military Cargo Truck": "Protected hauler with high cargo; slow and thirsty.",
    "Armored Personnel Carrier": "Very high protection and durability; guzzles fuel.",
    "Mobile Command Vehicle": "Costly to run command post with limited general use.",
    "Hearse": "Grim-looking transport with a few seats and cargo.",
    "Limousine": "Long and roomy; but fragile and costly to maintain.",
    "Presidential Limo": "Heavily armored limousine, but only with few seats.",
    "Ice Cream Van": "Cheerful novelty van; fragile with modest cargo.",
    "TV Broadcasting Van": "Antenna-topped van; thirsty and upkeep-heavy.",
    "Clown Car": "Absurdly many seats for its size; slow and flimsy.",
    "Tank": "Extremely tough and well protected; slow, with huge fuel use.",
    "Excavator": "Heavy machinery that crawls along, burning lots of fuel.",
    "Bulldozer": "Slow and very sturdy; high fuel use and costly repairs.",
    "Crane Truck": "Heavy recovery machine; slow and costly to operate.",
    "Wrecking Ball Truck": "Extremely slow demolition rig, hard to maintain.",
    "Monster Truck": "Big wheels and good durability; thirsty with little room.",
    "Armored Cash Truck": "Tough, well protected truck with limited cargo.",
    "Vintage Police Car": "Fragile novelty classic with light protection.",
    "Tourist Bus": "Huge passenger capacity; heavy fuel use.",
    "Mobile Laboratory": "Specialist research vehicle with modest cargo.",
    "Food Truck": "Mobile kitchen with decent cargo space.",
    "Prototype Military Vehicle": "Fast and well protected, but extremely thirsty.",
    "Moon Rover": "Solar-assisted explorer; tough but slow.",
    "Formula 1 Car": "Fastest vehicle there is; one seat, no protection, thirsty.",
}

# Short name shown under each vehicle on the convoy screen. The sprites themselves are PNG files
# (see vehicle_rendering.py); each image carries its own size.
VEHICLE_LOOKS = {
    "Pickup Truck": {"label": "PICKUP"},
    "Passenger Van": {"label": "VAN"},
    "School Bus": {"label": "SCHOOL BUS"},
    "Semi-Truck": {"label": "SEMI-TRUCK"},
    "Fuel Tanker": {"label": "FUEL TANKER"},
    "Ambulance": {"label": "AMBULANCE"},
    "Military Humvee": {"label": "HUMVEE"},
    "Tow/Recovery Truck": {"label": "TOW TRUCK"},
    "Sedan": {"label": "SEDAN"},
    "Civilian SUV": {"label": "CIV SUV"},
    "Utility SUV": {"label": "UTIL SUV"},
    "Postal Van": {"label": "POSTAL VAN"},
    "Box Truck": {"label": "BOX TRUCK"},
    "City Bus": {"label": "BUS"},
    "Motorhome": {"label": "MOTORHOME"},
    "Fire Engine": {"label": "FIRE ENGINE"},
    # Added from design doc sections 5 and 20.
    "Hatchback": {"label": "HATCHBACK"},
    "Taxi": {"label": "TAXI"},
    "Station Wagon": {"label": "WAGON"},
    "Minivan": {"label": "MINIVAN"},
    "Coach Bus": {"label": "COACH BUS"},
    "Sports Car": {"label": "SPORTS CAR"},
    "Motorcycle": {"label": "MOTO"},
    "Dirt Bike": {"label": "DIRTBIKE"},
    "Scooter": {"label": "SCOOTER"},
    "Delivery Van": {"label": "DELIVERY VAN"},
    "Moving Truck": {"label": "MOVING TRUCK"},
    "Utility Service Truck": {"label": "SERVICE TRUCK"},
    "Flatbed Truck": {"label": "FLATBED"},
    "Refrigerated Truck": {"label": "FRIDGE TRUCK"},
    "Dump Truck": {"label": "DUMP TRUCK"},
    "Landscaping Truck": {"label": "WORK TRUCK"},
    "Garbage Truck": {"label": "GARBAGE"},
    "Car Carrier Truck": {"label": "CAR CARRIER"},
    "Police SUV": {"label": "POLICE SUV"},
    "Police Sedan": {"label": "POLICE SEDAN"},
    "Prison Transport Bus": {"label": "PRISON BUS"},
    "Road Maintenance Truck": {"label": "ROAD CREW"},
    "Military Cargo Truck": {"label": "MIL TRUCK"},
    "Armored Personnel Carrier": {"label": "APC"},
    "Mobile Command Vehicle": {"label": "COMMAND VAN"},
    "Hearse": {"label": "HEARSE"},
    "Limousine": {"label": "LIMO"},
    "Presidential Limo": {"label": "PRES LIMO"},
    "Ice Cream Van": {"label": "ICE CREAM"},
    "TV Broadcasting Van": {"label": "TV VAN"},
    "Clown Car": {"label": "CLOWN CAR"},
    "Tank": {"label": "TANK"},
    "Excavator": {"label": "EXCAVATOR"},
    "Bulldozer": {"label": "BULLDOZER"},
    "Crane Truck": {"label": "CRANE TRUCK"},
    "Wrecking Ball Truck": {"label": "WRECKING BALL"},
    "Monster Truck": {"label": "MONSTER TRUCK"},
    "Armored Cash Truck": {"label": "CASH TRUCK"},
    "Vintage Police Car": {"label": "VINTAGE COP"},
    "Tourist Bus": {"label": "TOURIST BUS"},
    "Mobile Laboratory": {"label": "MOBILE LAB"},
    "Food Truck": {"label": "FOOD TRUCK"},
    "Prototype Military Vehicle": {"label": "PROTOTYPE"},
    "Moon Rover": {"label": "MOON ROVER"},
    "Formula 1 Car": {"label": "FORMULA 1"},
}

# How big each vehicle is drawn in the convoy scene, relative to its PNG's own size (1.0 = unchanged). The PNGs were all
# drawn to about the same width, so at 1.0 an 11 m school bus came out about as long as a 5.5 m pickup. The long and
# heavy vehicles are enlarged towards their real proportions; the others stay as they were. Tune these during playtesting.
# (The vehicles screen's preview card ignores this: it fills its own picture box.)
VEHICLE_SCENE_SIZE = {
    "School Bus": 1.3,
    "Fuel Tanker": 1.4,
    "Semi-Truck": 1.25,
    "City Bus": 1.4,
    "Fire Engine": 1.2,
    "Box Truck": 1.2,
    "Motorhome": 1.15,
    "Civilian SUV": 1.1,
    "Utility SUV": 1.15,
    "Postal Van": 1.1,
    "Military Humvee": 1.4,
    "Tow/Recovery Truck": 1.2,
    # Added from design doc sections 5 and 20. These were first drawn with a placeholder PNG; the factors below keep the
    # on-screen length that stand-in had (the Wrecking Ball Truck and the Prototype now have their own PNGs, and still use
    # their old 1.3: re-tune them if they look too big or small next to the Crane Truck and the APC).
    "Hatchback": 0.9,
    "Station Wagon": 1.0,
    "Coach Bus": 1.37,
    "Motorcycle": 0.85,
    "Dirt Bike": 0.82,
    "Scooter": 0.88,
    "Delivery Van": 1.1,
    "Flatbed Truck": 1.12,
    "Dump Truck": 1.21,
    "Prison Transport Bus": 1.3,
    "Military Cargo Truck": 1.29,
    "Wrecking Ball Truck": 0.9,
    "Mobile Laboratory": 1.1,
    "Prototype Military Vehicle": 0.9,
    # Own PNGs (second batch); sizes keep the old stand-in lengths (assuming ~700 px wide).
    "Minivan": 1.0,
    "Police Sedan": 1.0,
    "Police SUV": 1.05,
    "Sports Car": 0.92,
    "Taxi": 0.95,
    "Ambulance": 1.2,
    # Own PNGs (third batch). Each factor keeps the on-screen length the old stand-in sprite had (stand-in factor x
    # ~700 px, divided by the new PNG's own width), so the vehicles are the same size in the convoy as before.
    # The Presidential Limo is new: about nine tenths of the Limousine's length.
    "Armored Personnel Carrier": 1.4,
    "Bulldozer": 1.3,
    "Clown Car": 1.17,
    "Excavator": 1.4,
    "Food Truck": 1.2,
    "Garbage Truck": 1.4,
    "Hearse": 1.14,
    "Ice Cream Van": 1.26,
    "Limousine": 1.25,
    "Tank": 1.5,
    "Mobile Command Vehicle": 1.25,
    "TV Broadcasting Van": 1.25,
    "Presidential Limo": 1.2,
    # Own PNGs (fourth batch). Each factor keeps the on-screen length the old stand-in sprite had (stand-in factor x
    # ~700 px, divided by the new PNG's own width). The Car Carrier PNG is about twice as wide as the others (1473 px).
    "Moving Truck": 1.35,
    "Utility Service Truck": 1.3,
    "Refrigerated Truck": 1.3,
    "Landscaping Truck": 1.18,
    "Car Carrier Truck": 1.4,
    "Road Maintenance Truck": 0.98,
    # Own PNGs (fifth batch), same rule: stand-in factor x ~700 px / the PNG's width. The Crane Truck PNG is very long
    # (1399 px); the Monster Truck PNG is tall because of its huge tyres.
    "Armored Cash Truck": 1.2,
    "Crane Truck": 1.4,
    "Monster Truck": 1.24,
    "Tourist Bus": 1.3,
    # Own PNGs (sixth batch). Each factor keeps the on-screen length the old stand-in sprite had (stand-in factor x
    # ~700 px, divided by the new PNG's own width, assumed ~680 px for the lab and ~740 px for the police car).
    "Mobile Laboratory": 1.13,
    "Vintage Police Car": 0.95,
    "Moon Rover": 1.5,
    # Formula 1 Car: its PNG is very wide (about 1150 px, 1.6x a usual one), so 0.6 gives it about a pickup's length.
    "Formula 1 Car": 0.7,
}

# Bonus vehicles (design doc section 20.2): optional rewards, not part of the standard roster. They are never found
# through normal discovery; they are unlocked by achievements, special events or finishing the campaign. Code that builds
# discovery / reward pools from VEHICLE_SPECS should use STANDARD_VEHICLES instead.
BONUS_VEHICLES = frozenset({
    "Hearse",
    "Limousine",
    "Presidential Limo",
    "Ice Cream Van",
    "TV Broadcasting Van",
    "Clown Car",
    "Tank",
    "Excavator",
    "Bulldozer",
    "Crane Truck",
    "Car Carrier Truck",
    "Coach Bus",
    "Motorcycle",
    "Dirt Bike",
    "Scooter",
    "Wrecking Ball Truck",
    "Monster Truck",
    "Armored Cash Truck",
    "Vintage Police Car",
    "Tourist Bus",
    "Mobile Laboratory",
    "Food Truck",
    "Prototype Military Vehicle",
    "Formula 1 Car",
    "Fire Engine",
    "Mobile Command Vehicle",
    "Utility Service Truck",
    "Road Maintenance Truck",
    "Moon Rover",
})
STANDARD_VEHICLES = tuple(name for name in VEHICLE_SPECS if name not in BONUS_VEHICLES)

# Military vehicles (exact VEHICLE_SPECS names): they can only be recovered at the Military Base (convoy.is_military_vehicle,
# Game.can_recover_type_here), except in SANDBOX MODE..
MILITARY_VEHICLES = frozenset({
    "Military Humvee",
    "Military Cargo Truck",
    "Armored Personnel Carrier",
    "Mobile Command Vehicle",
    "Tank",
    "Prototype Military Vehicle",
})
def random_find_types(owned):
    """Vehicle types an event or the Clown Car may hand out at random: standard roster (bonus vehicles stay behind their
    achievements), nothing military (those only at the Military Base), and not in `owned` (a collection of type names)."""
    return [name for name in STANDARD_VEHICLES if name not in owned and name not in MILITARY_VEHICLES]


_unknown_military = sorted(MILITARY_VEHICLES - set(VEHICLE_SPECS))
if _unknown_military:   # fail loudly at import on a renamed or mistyped vehicle
    raise ValueError(f"MILITARY_VEHICLES names vehicles that are not in VEHICLE_SPECS: {_unknown_military}")

# Vehicles that have no PNG yet: vehicle type -> an existing vehicle type whose sprite is drawn instead (and whose wheel
# dust points are used, see ui/wheels_ui.py). Every vehicle has its own PNG now, so this is empty. When a new vehicle is added
# without a PNG, put it here; when it gets its own PNG, add it to _SPRITE_FILES in vehicle_rendering.py (that entry wins)
# and add its own measured VEHICLE_DUST_POINTS entry in ui/wheels_ui.py, then delete its line here.
SPRITE_PLACEHOLDERS = {}

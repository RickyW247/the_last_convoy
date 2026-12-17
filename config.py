"""Pygame-free balance constants and tiny text helpers for THE LAST CONVOY.

Nothing in this module may import pygame (directly or indirectly), so the game rules in the game package can be
imported and tested without a display or fonts. Colours and fonts live in theme.py, screen layout in the layout package and the Button class in widgets.py.
"""

# ---- Lore screen typing effect (navigation.update_lore, ui/screens.draw_lore_screen) ----
LORE_TYPING_CPS = 40               # characters typed per second
LORE_PARAGRAPH_PAUSE = 0.35        # seconds of pause at the end of each paragraph
LORE_CURSOR_BLINK_MS = 500         # the cursor is shown / hidden for this long once typing has finished (solid while typing)
TYPING_SOUND_INTERVAL_MS = 55      # at most one typing sound per this many ms

# ---- Map ----
MAP_LAYOUT = None   # None: every run uses a random layout from map_data.LAYOUTS; 1-5 forces that layout (testing)

# ---- Convoy screen ----
# Size of the vehicles against the scrolling background (ui/convoy_scene.vehicle_target_height). The TALLEST vehicle type is drawn
# this share of the background picture's height, so every vehicle keeps its size next to the vehicles and buildings painted
# in the background at any window size, text size and scenery. The other vehicle types keep their size relative to it
# (vehicle_data.VEHICLE_SCENE_SIZE still sizes each type individually). 0.40 matched the old fixed size; smaller = smaller vehicles.
VEHICLE_BACKGROUND_RATIO = 0.35
# Large / Extra Large text makes the HUD and panels taller, so the scene gets shorter and the vehicles (sized from the
# background) shrink with it. With such a text size the tallest vehicle is never smaller than this share of the scene
# height (but never bigger than its normal size), so the vehicles stay readable while the background and zombies follow
# the scene. Normal text is not affected. Set to 0 to turn the rule off.
VEHICLE_MIN_SHARE = 0.38


# Spinning wheels (ui/wheels_ui.py): the wheels of a vehicle with an entry in wheels_ui.VEHICLE_WHEELS (the Pickup Truck so far) turn on the
# convoy screen and the title screen. They follow the road animation clock, so they stop in the pause menu and spin faster
# while SPACE is held. Revolutions per second of every wheel (1.5 looks like a steady drive; 0 = wheels stand still).
WHEELS_ANIMATED = True
WHEEL_SPIN_REVS_PER_SECOND = 1.0
# The wheels do not turn smoothly: they jump between this many positions per revolution, like frames of pixel-art animation.
# Fewer = choppier (6 is very jerky), more = smoother (36 or more looks nearly smooth). 12 = a jump of 30 degrees.
WHEEL_STEPS_PER_REV = 12

# Moving tracks (ui/wheels_ui.py): a tracked machine (the Bulldozer, the Excavator, the Tank) has no tyres to turn, so light and dark
# bands run along its tracks instead, one band per link. The same switch (WHEELS_ANIMATED) and animation clock as the wheels.
# How many links run past per second (0 = the tracks stand still). The bands jump between TREAD_STEPS positions per link, like
# the wheels: fewer = choppier, more = smoother (the shading is built once for each position, so very high numbers cost memory).
TREAD_LINKS_PER_SECOND = 6.0
TREAD_STEPS = 10
TREAD_PHASE = 0.37   # links: each vehicle's tracks start this much further along than the previous one's (so they do not all move in step)
TREAD_SHADE = 0.5    # how much the bands change the track's colours (0 = nothing, 1 = black in the dark bands, double brightness in the light)
TREAD_GLINT = 26     # extra brightness (0-255) in the light bands, so that dark tracks show them too

MAP_BG_PIXEL_ART = False   # map screen / minimap background: True = chunky low-resolution pixel art, False = the PNG as drawn, smooth

# Convoy picture warm-up (ui/warmup_ui.py): the vehicles' pictures, tyres and track shading are built ahead of time in the idle
# time of the frames, so scrolling a long convoy for the first time does not stall. Each frame it may use whatever is left of
# the frame's time (1000 / FPS ms minus what the frame already took), kept between MIN and MAX milliseconds. MIN is also the
# time it always gets, even in a frame that was already too long, so it keeps making progress. False: pictures are built only
# when they are first drawn (the old behaviour).
WARMUP_ENABLED = True
WARMUP_MIN_MS = 1.5
WARMUP_MAX_MS = 8.0

# The loading screen (shown when a run begins, while its sounds are read): how long one frame may spend decoding sounds. More makes
# the bar fill faster but the window less responsive.
LOADING_BUDGET_MS = 30.0
LOADING_MIN_MS = 1200   # the loading screen shows at least this long, even when nothing is left to load (consistent for every run)

# ---- Horde ----
HORDE_START_KM = 150   # fallback only; the real starting gap comes from DIFFICULTIES["horde_start_km"]
HORDE_DAILY_ADVANCE_KM = (8, 12)   # trips now last several days, so the horde moves less per day (was 25-35)
# When the gap reaches 0 the horde attacks the convoy every day instead of ending the run (before difficulty scaling).
# Kills per day = random KILLS + ESCALATION x (days already under attack), and at least MIN_FRACTION of the survivors
# left, so staying in an overrun stop wipes a convoy out within about 2-3 days. Vehicles lose a % of max health daily.
HORDE_ATTACK_SURVIVOR_KILLS = (2, 4)
HORDE_ATTACK_ESCALATION = 1
HORDE_ATTACK_MIN_FRACTION = 0.3
HORDE_ATTACK_VEHICLE_DAMAGE_PCT = (25, 40)   # severity: % of the convoy's TOTAL max health, dealt as random hits (see DAMAGE_HIT_SIZE)
HORDE_BAR_MAX_KM = 250
DISTANT_MIN_KM = 150
APPROACHING_MIN_KM = 80
HORDE_STATES = ["Distant", "Approaching", "Close", "Overrun"]

# ---- Travel ----
KM_PER_SPEED_DAY = 3
FUEL_BASE_COST = 1
# Fuel used by a trip = FUEL_BASE_COST + km x (the convoy's combined fuel_consumption) / FUEL_USE_DIVISOR, rounded.
# Fuel is used only when travelling (not on days spent scavenging or repairing). The starting convoy (pickup, van,
# bus: consumption 8 + 10 + 18 = 36) uses 0.03 fuel per km; every vehicle added raises it. Lower = more fuel used.
FUEL_USE_DIVISOR = 1200
AMBUSH_CHANCE = 0.15        # per trip; each travel day rolls AMBUSH_CHANCE x TRAVEL_DAILY_FACTOR
SCRAP_FIND_CHANCE = 0.13    # per trip; each travel day rolls SCRAP_FIND_CHANCE x TRAVEL_DAILY_FACTOR
TRAVEL_DAILY_FACTOR = 0.4   # scales both per-trip chances down to a per-travel-day chance
# Damage pool (Game.damage_vehicles): ambushes, event damage, weather and horde attacks are a SEVERITY in % of the
# convoy's TOTAL maximum health (after defense). That many health points are dealt in hits of DAMAGE_HIT_SIZE (the last
# hit may be smaller), each hit on a random vehicle (front ones likelier, see DAMAGE_FRONT_BIAS), so tough vehicles outlast frail ones and
# the convoy no longer wrecks together. A hit never takes more than the vehicle has left (the overkill is lost).
# Road wear is the exception: it stays uniform (a % of EVERY vehicle's own maximum health).
DAMAGE_HIT_SIZE = 10
# Position in the line: the front of the convoy (the first vehicle, the left end of the scene) is hit more often. A
# vehicle's odds of taking each hit fall evenly from the front vehicle (this many times) to the last one (1 times).
# 1 = no bias (every vehicle equally likely), 3 = the front vehicle is hit three times as often as the last. Road wear
# ignores it (it hurts every vehicle).
DAMAGE_FRONT_BIAS = 3
# The automatic road-ambush damage (used when no ambush event can be shown): a random severity in % of the convoy's
# total maximum health, before the convoy's defense absorbs part of it (Game.defense_reduction), and never less than
# AMBUSH_MIN_DAMAGE_PCT after that.
AMBUSH_DAMAGE_PCT = (5, 13)
AMBUSH_MIN_DAMAGE_PCT = 1
# Road wear: a rough road costs EVERY vehicle this % of its maximum health on arrival, whatever the player chose on the
# way (defense does not reduce it). By stop kind; a trip uses the highest value of any stop on it, so both legs of the
# Mountain Pass hurt. A node can override it with wear=N in map_data (0 = smooth road). Not charged on reaching the coast.
ROUTE_WEAR = {"pass": 10}
# Journeys: a trip takes ceil(km / km_per_day) x TRAVEL_DAY_SCALE days (at least MIN_TRIP_DAYS) and the convoy lives
# through it one day at a time. Each travel day has TRAVEL_EVENT_CHANCE of a random event. Raise the scale for longer trips.
TRAVEL_DAY_SCALE = 3
MIN_TRIP_DAYS = 2
TRAVEL_EVENT_CHANCE = 0.6
# Journey pacing (seconds, real time; only used when Game.animate_travel is on, which main.setup() does). The convoy
# screen shows "TRAVELLING..." and one day passes per TRAVEL_DAY_DELAY. After an event's result is dismissed (or a
# vehicle was picked to abandon) the journey waits TRAVEL_EVENT_DELAY before the next day, so events never stack.
TRAVEL_START_DELAY = 3.2
TRAVEL_DAY_DELAY = 4.0
TRAVEL_EVENT_DELAY = 6.4
TRAVEL_FAST_FORWARD = 4     # holding SPACE while travelling makes the delays pass this many times faster
TRAVEL_ANIMATION_FAST_FORWARD = 4   # holding SPACE while travelling makes the road animation (scroll, bounce, dust, zombies) this many times faster; 1 = no speed-up

# ---- Weather (game/weather.py rules, ui/weather_ui.py drawing) ----
# Each travel day the weather may change (WEATHER_CHANGE_CHANCE), picked by weight for the scenery the convoy is driving
# through (map_data.scenery_for: "city", "highway", "desert", "coast"); a weight of 0 / missing = never there. It only
# acts on the road, one day at a time:
#   speed          1.0 = no effect. Below 1.0 every travel day loses (1 - speed) of a day; each time those losses add up to a
#                  whole day the trip gets one day longer ("the weather delays the convoy by a day"). So 0.70 = 30% slower.
#   damage_chance  chance per travel day that the weather hurts the convoy (missing = never).
#   damage_pct     (min, max) severity (% of the convoy's total maximum health, dealt as random hits) it costs then. Defense does not reduce it (defense is for
#                  attackers, like road wear); only the very bad weather has it.
# Side effects (v2.40), all only while the convoy is on the road (Game.journey), like everything else here:
#   ambush_factor        multiplies the chance of a road ambush each travel day (poor visibility: Fog, Storm). Missing = 1.0.
#   survivors_per_water  how many survivors one water feeds per day instead of SURVIVORS_PER_WATER (Heatwave: 3 = more water used).
#   injury_recovery      multiplies the daily chance that injured / critical survivors recover (Blizzard: slower). Missing = 1.0.
#   note                 one short line the log says when this weather arrives, so the player knows what it does.
# False: always clear weather (nothing rolls, nothing is drawn).
WEATHER_ENABLED = True
WEATHER_CHANGE_CHANCE = 0.35
WEATHER_LIGHTNING = True   # the Storm's lightning flashes (never more than one flash a second; also off in high-contrast mode)
WEATHER = {
    "Clear":      {"speed": 1.00, "weights": {"city": 6, "highway": 6, "coast": 5, "desert": 6}},
    "Cloudy":     {"speed": 1.00, "weights": {"city": 4, "highway": 4, "coast": 4, "desert": 2}},
    "Rain":       {"speed": 0.85, "weights": {"city": 3, "highway": 3, "coast": 3, "desert": 0.5}},
    "Heavy Rain": {"speed": 0.70, "weights": {"city": 1.5, "highway": 1.5, "coast": 2, "desert": 0.2}},
    "Fog":        {"speed": 0.75, "ambush_factor": 1.5, "weights": {"city": 1.5, "highway": 1.5, "coast": 3},
                   "note": "Poor visibility: ambushes are more likely."},
    "Snow":       {"speed": 0.70, "weights": {"city": 1.5, "highway": 1.5}},
    "Storm":      {"speed": 0.60, "damage_chance": 0.35, "damage_pct": (3, 6), "ambush_factor": 1.4,
                   "weights": {"city": 1, "highway": 1, "coast": 1.5},
                   "note": "Poor visibility: ambushes are more likely."},
    "Blizzard":   {"speed": 0.55, "damage_chance": 0.35, "damage_pct": (3, 6), "injury_recovery": 0.5,
                   "weights": {"city": 0.7, "highway": 0.7},
                   "note": "The cold slows the recovery of the injured."},
    "Sandstorm":  {"speed": 0.60, "damage_chance": 0.35, "damage_pct": (3, 6), "weights": {"desert": 2}},
    "Heatwave":   {"speed": 0.85, "damage_chance": 0.25, "damage_pct": (2, 4), "survivors_per_water": 5,
                   "weights": {"desert": 2}, "note": "The heat makes everyone thirstier: more water is used."},
}

# ---- Pacific evacuation (game/evacuation.py, design doc 2.3 / 19.2) ----
# Reaching the coast starts three scripted events (the port gate, the harbour master's quota, boarding under fire); then
# min(survivors, berths) survivors escape. Choices can add berths. False: reaching the coast wins at once (old behaviour, for tests).
EVACUATION_ENABLED = True
EVAC_BASE_BERTHS = 16   # places on the last ship before any choice changes them
# The ships sail once the horde reaches the shore (story_data.LORE): if the horde's leading edge gets to the Pacific Coast
# before the convoy has boarded, the run is lost (horde.check_shore). The log warns once when it is this close (km).
SHORE_WARNING_KM = 60
# Once the evacuation has started the horde can no longer lose the run by reaching the coast. An event choice that takes
# more horde gap than is left is paid as far as the gap goes; the rest becomes a horde attack (evacuation.py): every
# EVAC_OVERFLOW_ATTACK_KM km that the gap could not pay count as one ordinary attack (horde_attack), at most
# EVAC_OVERFLOW_ATTACK_MAX_SCALE attacks' worth.
EVAC_OVERFLOW_ATTACK_KM = 8
EVAC_OVERFLOW_ATTACK_MAX_SCALE = 3.0

# ---- Repair and defense ----
REPAIR_SCRAP_COST = 2
REPAIR_FRACTION = 0.25
DEFENSE_REDUCTION_PER_POINT = 1
DEFENSE_REDUCTION_CAP = 60
# Front-line bonus: the vehicle at the front of the convoy (the first one, the left end of the scene) adds this share of
# its own defense stat to the convoy's total defense again (rounded; 0.5 = +50% of it, so a Humvee up front adds 8 and a
# Scooter 0). It is part of Game.total_defense, so it only counts through the DEFENSE_REDUCTION_CAP above. 0 = no bonus.
FRONT_DEFENSE_BONUS_FACTOR = 0.5
# The front-bonus hints on the convoy screen (shown above the vehicles while one is selected): a vehicle only gets one while
# at least this share of its body is inside the scene (0.5 = at least half, 1.0 = completely in view, 0 = any part).
# The selected vehicle always gets its hint.
FRONT_HINT_MIN_VISIBLE = 0.5
# True: every other vehicle in view also shows what it WOULD add in the lead ("IF FIRST: +8 DEF", dimmed). False: only the
# first vehicle's hint ("FIRST: +3 DEF") is shown while a vehicle is selected.
FRONT_HINT_SHOW_IF_FIRST = False

# ---- Consumption ----
SURVIVORS_PER_FOOD = 10
SURVIVORS_PER_WATER = 10

# ---- Survivor conditions (game/conditions.py) ----
# A day without enough food or water, per survivor: (fed -> hungry, hungry -> starving, starving -> leaves the convoy),
# and the same for thirst. Not scaled by difficulty (the difficulty already changes how fast supplies run out through
# "consumption").
SHORTAGE_RATES = {"hunger": (0.50, 0.40, 0.20), "thirst": (0.70, 0.50, 0.30)}
# Recovery on a day with enough food / water, chance per survivor: starving -> hungry and hungry -> fed (one stage a day
# at most), and the same for thirst. Recovery takes days, so early help is worth more (design doc 12.3). Thirst is the
# faster to deteriorate (see above) and also the faster to cure. Higher = quicker recovery.
NEED_RECOVER_RATES = {"hunger": 0.30, "thirst": 0.45}
# Injuries (chance per survivor per day): injured -> critical, critical -> dies, and the recovery steps critical ->
# injured -> healthy, which is faster with a Medical Care vehicle (the ambulance).
INJURY_WORSEN_RATE = 0.10
INJURY_DEATH_RATE = 0.15
INJURY_RECOVER_RATE = 0.10
MEDICAL_RECOVER_RATE = 0.35
#   Water Tank (Fire Engine): thirsty / dehydrated survivors recover at this chance per day (NEED_RECOVER_RATES["thirst"] without it).
#   It also cancels the Heatwave's extra water use. Cool Treats (Ice Cream Van) has no numbers: it is a plain Heatwave immunity.
WATER_TANK_THIRST_RECOVER_RATE = 0.65
#   Gritter (Road Maintenance Truck): the slowdown of these weathers is cut by this fraction (0.5 = half: Snow 30% -> 15%).
GRITTER_SLOWDOWN_CUT = 0.5
GRITTER_WEATHERS = ("Snow", "Blizzard", "Heavy Rain")
#   Storm Repairs (Utility Service Truck): after weather damage every vehicle that was hit gets back this fraction of the
#   health it just lost (at least 1; a vehicle the weather wrecked is already gone).
STORM_REPAIRS_RESTORE_FRACTION = 0.5
#   Weather Report (TV Broadcasting Van): how many of the most likely weathers the map shows for the selected trip.
WEATHER_REPORT_SHOWN = 3
# Share of the survivors left alive after a horde attack that it wounds (before the convoy's defense and the difficulty's
# "horde" multiplier), at least one.
HORDE_ATTACK_INJURY_FRACTION = 0.25
# The same for an automatic road ambush (travel.ambush, used when no ambush event can be shown): the share of the
# survivors it wounds before the convoy's defense cuts it, rounded, so a strong defense can spare everyone.
AMBUSH_INJURY_FRACTION = 0.08

# ---- Vehicle special abilities (vehicle_data.VEHICLE_ABILITIES, design doc section 6) ----
# Passive: they work automatically while the vehicle is in the convoy. Medical Care (Ambulance) uses MEDICAL_RECOVER_RATE above.
# Military defense bonus: every military vehicle (except the Mobile Command Vehicle) adds this many extra defense points
# to the convoy's combined defense, as part of its single ability (vehicle_data.VEHICLE_ABILITIES). Plain numbers, no
# multipliers. The bonuses of several such vehicles add up (vehicle_data.defense_bonus; Game.defense_reduction still caps
# the result at DEFENSE_REDUCTION_CAP).
MILITARY_DEFENSE_BONUS = {
    "Military Humvee": 5,                 # Reinforced Protection
    "Military Cargo Truck": 4,            # Supply Run
    "Armored Personnel Carrier": 8,       # Troop Transport
    "Tank": 10,                           # Armored Escort
    "Prototype Military Vehicle": 20,     # Experimental Armor
}
# Military abilities (vehicle_data.VEHICLE_ABILITIES): each military vehicle has exactly ONE ability, and its defense bonus
# above is part of it. Passive; owning several vehicles with the same ability does not stack the ability itself.
#   Troop Transport (Armored Personnel Carrier): this many fewer survivors are wounded by each ambush / horde attack
TROOP_TRANSPORT_INJURIES_SPARED = 2
#   Armored Escort (Tank): vehicle damage from ambushes and horde attacks is cut by this percent (after the defense)
ARMORED_ESCORT_DAMAGE_CUT_PCT = 25
#   Supply Run (Military Cargo Truck): extra scrap from every successful search at the Military Base
SUPPLY_RUN_SCRAP_BONUS = 2
#   Cold Storage (Refrigerated Truck): extra food from every search that finds food (any site)
COLD_STORAGE_FOOD_BONUS = 3
#   Water Purification (Mobile Laboratory): extra water from every search that finds water (any site)
WATER_PURIFICATION_BONUS = 3
#   Fresh Rations (Food Truck): one food feeds this many MORE survivors per day (on top of SURVIVORS_PER_FOOD, so 5 -> 6)
FRESH_RATIONS_SURVIVORS_PER_FOOD_BONUS = 2
#   Rest Stop (Motorhome): on a rest day (repair, scavenge, install upgrade, recover a vehicle; NOT a travel day) the convoy uses
#   this fraction of the food and water it would normally use (0.5 = half). Applied before the difficulty rounding; the minimum
#   of 1 food and 1 water a day still holds.
REST_STOP_USE_FACTOR = 0.5
#   Salvage Bay (Car Carrier Truck): scrap given back for EVERY vehicle that is wrecked or abandoned (by the player, for lack of a
#   driver, or by an event) while the carrier is still in the convoy. Keep it below the cheapest recovery cost so that abandoning
#   and re-recovering a vehicle is never a way to make scrap. Not paid for the carrier itself.
SALVAGE_BAY_SCRAP = 2
#   Big Top Surprise (Clown Car): once a day (travel and rest days) the convoy gets ONE random gift. gift -> (weight, (min, max)).
#   The weights are relative chances (they add up to 100 here, so each is a percent); a gift that could not help today (cargo or
#   fuel tank full, nothing damaged, no free seat, no spare driver or no vehicle left to give) is left out and the rest share
#   its chance. The amount is units for food / water / scrap / fuel (scaled by the difficulty like a scavenged find), percent of
#   one vehicle's maximum health for "repair" (the most damaged vehicle), and unused for "survivor" (one person) and "vehicle"
#   (a random standard, non-military vehicle the convoy does not own; it arrives damaged, like a scavenged one).
CLOWN_CAR_GIFTS = {
    "food":     (24, (1, 3)),
    "water":    (24, (1, 3)),
    "scrap":    (22, (1, 3)),
    "fuel":     (16, (1, 2)),
    "repair":   (9,  (5, 10)),
    "survivor": (4,  (1, 2)),
    "vehicle":  (1,  (1, 1)),
}
#   Crowd Crusher (Monster Truck): the horde's daily attack on an overrun convoy kills this share fewer survivors (0.35 = 35% fewer,
#   rounded, never below 1 kill while survivors remain). Only horde attacks; hunger, ambushes and events are not changed.
CROWD_CRUSHER_KILLS_CUT = 0.35
#   Defense also trims the horde attack's kills: the convoy's defense reduction (percent, capped at DEFENSE_REDUCTION_CAP) x this factor
#   is the share cut (0.25 -> at most 15% at the 60% cap, the Tank alone about 10%), always well below Crowd Crusher's 35%. Applied after
#   Crowd Crusher, rounded, never below 1 kill while survivors remain.
DEFENSE_KILLS_CUT_FACTOR = 0.25
#   The attack message reports the defense working as zombies killed: the (unrounded) survivors it saved x this, rounded up
#   (0.45 saved -> 5 zombies). Display only; nothing else uses it.
DEFENSE_ZOMBIES_PER_SURVIVOR = 10
#   Fuel Reserve (Fuel Tanker): extra fuel from every search that finds fuel
FUEL_RESERVE_BONUS = 3
#   Solar Charge (Moon Rover): weather -> fuel the convoy gets on every travel day with that weather (up to its tank
#   capacity). Weathers not listed give nothing. Travel days only: rest days at a stop have no weather. Several rovers do
#   not stack. A Heatwave gives double: the most sun, though it still slows and damages the convoy.
SOLAR_CHARGE_FUEL = {"Clear": 1, "Heatwave": 2}
#   Scout (Motorcycle, Dirt Bike, Scooter): chance per road ambush that the scout spots it and the convoy avoids it
#   (the three bikes do not stack)
SCOUT_AMBUSH_AVOID_CHANCE = 0.25
#   Local Knowledge (Postal Van): multiplies the chance of finding survivors or an abandoned vehicle while scavenging
LOCAL_KNOWLEDGE_FIND_FACTOR = 1.25
#   Experimental Armor (Prototype Military Vehicle): chance per ambush that it does no damage and wounds nobody
EXPERIMENTAL_ARMOR_NEGATE_CHANCE = 0.25
#   Tactical Command (Mobile Command Vehicle): every event choice that costs survivors costs this many fewer (after the
#   convoy's defense has cut it, never below 0). Horde attacks and hunger / thirst are not events and are not changed.
TACTICAL_COMMAND_SURVIVORS_SPARED = 1
#   Funeral Procession (Hearse): the horde advances this many km less each day (never below 0)
FUNERAL_PROCESSION_HORDE_SLOWDOWN_KM = 1
#   Pace Car (Formula 1 Car): the convoy's travel speed is multiplied by this (1.25 = 25% faster, so trips take fewer days)
PACE_CAR_SPEED_FACTOR = 1.25
#   Sightseers (Tourist Bus): special survivor events (event group SPECIAL_EVENTS_GROUP) are this many times as likely to be drawn
SIGHTSEERS_SPECIAL_EVENT_FACTOR = 3
#   Special survivors while scavenging (scavenge._find_special_event, game/event_data/special_event_data.SPECIAL_SITE_EVENTS):
#   a search of a site that has a special event of its own (a Hospital, a Shopping Mall, a Diner...) has this chance of opening
#   that event once the result popup is dismissed (the same moment a found vehicle is offered, and never both on one search).
#   It is a rare encounter, not a yield: crew size and difficulty do not change it. Local Knowledge (LOCAL_KNOWLEDGE_FIND_FACTOR)
#   and Sightseers (SIGHTSEERS_SPECIAL_EVENT_FACTOR) multiply it (both together: 3% -> 11.25%). Only events the convoy could
#   act on are rolled (seats, special_absent, unlocked by "The Long Road Again"; sandbox unlocks them), so a site with none
#   available never rolls. False: scavenging never opens a special event (the road still does).
SPECIAL_SCAVENGE_ENABLED = True
SPECIAL_SCAVENGE_CHANCE = 0.03
#   Presidential Authority (Presidential Limo): a person who might refuse to join (Untrusted Reputation) is this much
#   more willing (added to their chance, capped at 1.0); a settlement refuses this much as often (0.5 = half as often);
#   a choice that takes survivors aboard costs this share less of each resource (never below 1; every background but
#   Criminal, which gets the two Untrusted Reputation helps instead); the Pacific ship has this many extra berths
#   (every background) while the limo is still in the convoy.
PRESIDENTIAL_WILLING_BONUS = 0.2
PRESIDENTIAL_SETTLEMENT_REFUSAL_FACTOR = 0.5
PRESIDENTIAL_JOIN_COST_CUT = 0.25
PRESIDENTIAL_EVAC_BERTHS = 9
#   Child chance: each extra member of a group of two or more who join is a child with this chance (survivor_generator.generate_family).
CHILD_JOIN_CHANCE = 0.4
#   Curfew Patrol (Vintage Police Car): the child chance is multiplied by this, so children are less likely to join
CURFEW_PATROL_CHILD_FACTOR = 0.25
HIGH_ROLLER_SCRAP_DISCOUNT = 1   # High Roller (Limousine): scrap less for a payment event choice that costs scrap (min 0), and for an upgrade (min 1)
# Recovery Support (Tow/Recovery Truck): scrap taken off each repair and off recovering an abandoned vehicle (never below 1).
RECOVERY_SUPPORT_REPAIR_DISCOUNT = 1
RECOVERY_SUPPORT_RECOVERY_DISCOUNT = 1
# Construction vehicles (Bulldozer: Plough Through, Wrecking Ball Truck: Demolition, Excavator: Dig and Shore, Crane Truck:
# Heavy Lift): what each ability changes in an event choice that tackles an obstacle. A choice opts in with
# "obstacle": "wreckage" (a blocked road) or "structure" (a damaged bridge or building) in event_data.py /
# mission_event_data.py; effect_handler.obstacle_adjusted applies these numbers to that choice's effects. The convoy needs
# just one of the vehicles (owning several stacks them); a choice that is not about the obstacle (a detour) never changes.
#   damage_cut_pct   the choice's vehicle damage is cut by this percent
#   gap_saved_km     the choice loses this many km less of the horde gap
#   injuries_spared  the choice injures this many fewer survivors
#   scrap_bonus      the choice also salvages this much scrap (only when it succeeds)
CONSTRUCTION_ABILITY_EFFECTS = {
    "plough_through": {"wreckage": {"damage_cut_pct": 50}},
    "demolition": {"wreckage": {"gap_saved_km": 4}},
    "dig_and_shore": {"wreckage": {"injuries_spared": 1},
                      "structure": {"damage_cut_pct": 50, "gap_saved_km": 3}},
    "heavy_lift": {"wreckage": {"scrap_bonus": 3}, "structure": {"scrap_bonus": 3}},
}

# ---- Difficulty ----
# Besides supplies and the horde, the difficulty changes how dangerous the road is (multipliers, 1.0 = unchanged):
#   bad_weather     weight of the weather that only slows the convoy (Rain, Heavy Rain, Fog, Snow), so the chance of it. Clear and
#                   Cloudy keep their weight, so they become rarer / commoner by comparison.
#   severe_weather  weight of the weather that can also damage the vehicles (Storm, Blizzard, Sandstorm, Heatwave). Only the CHANCE of
#                   it changes: speed, damage_chance and damage_pct (WEATHER above) are the same on every difficulty.
#   ambush          chance of a road ambush on each travel day (AMBUSH_CHANCE, or a stop's own "ambush", times this).
#   ambush_harm     how much an ambush costs: the automatic ambush's damage and injuries, and every LOSS of an ambush event choice
#                   (supplies, survivors, injuries, vehicle damage, horde gap; gains and "vehicle_loss" are left alone).
DIFFICULTIES = {
    "Easy":   {"consumption": 0.5, "horde": 0.5,  "scavenge": 1.5,  "horde_start_km": 200,
               "bad_weather": 0.5, "severe_weather": 0.5, "ambush": 0.5, "ambush_harm": 0.5,
               "blurb": "Supplies last; the horde is slow; calm roads."},
    "Normal": {"consumption": 1.0, "horde": 1.0,  "scavenge": 1.0,  "horde_start_km": 150,
               "bad_weather": 1.0, "severe_weather": 1.0, "ambush": 1.0, "ambush_harm": 1.0,
               "blurb": "The standard experience."},
    "Hard":   {"consumption": 1.5, "horde": 1.2,  "scavenge": 0.75, "horde_start_km": 100,
               "bad_weather": 1.5, "severe_weather": 1.5, "ambush": 1.25, "ambush_harm": 1.5,
               "blurb": "Scarce supplies, faster horde, deadly roads."},
    "Extra Hard":   {"consumption": 1.5, "horde": 1.4,  "scavenge": 0.5, "horde_start_km": 70,
               "bad_weather": 2.0, "severe_weather": 2.0, "ambush": 1.5, "ambush_harm": 1.8,
               "blurb": "The true zombie apocalypse experience."}
}
DIFFICULTY_ORDER = ["Easy", "Normal", "Hard"]   # the three cards the difficulty screen normally shows
# Secret level: clicking the HARD card HARD_UNLOCK_CLICKS times in a row turns it into the EXTRA HARD card (Game.extra_hard_unlocked).
SECRET_DIFFICULTY = "Extra Hard"
SECRET_REPLACES = "Hard"
HARD_UNLOCK_CLICKS = 5


def difficulty_names(game):
    """The three difficulty names to show: Easy, Normal and Hard, or Easy, Normal and Extra Hard once it is unlocked."""
    # Also shown while Extra Hard is the active level (for example after loading a save made on it), so the current card is never hidden.
    unlocked = getattr(game, "extra_hard_unlocked", False) or getattr(game, "difficulty", None) == SECRET_DIFFICULTY
    return [SECRET_DIFFICULTY if (unlocked and name == SECRET_REPLACES) else name for name in DIFFICULTY_ORDER]

# ---- Vehicle recovery ----
# Site KEYS (the keys of map_data.SITES, not their display names) where vehicles are recovered, and where an upgrade is
# installed without losing a day (elsewhere an install costs a day: Game.upgrade_takes_day). convoy.py
# checks at import that every key exists in map_data.SITES, so a renamed or mistyped key fails loudly.
RECOVERY_SITE_KEYS = ("mixed", "repair", "military")   # Truck Stop, Repair Depot, Military Installation
DEFAULT_RECOVERY_COST = 3  # scrap, for vehicle types missing from vehicle_data.RECOVERY_COSTS
#   A recovered vehicle comes back at this share of its maximum health (0.7 = 70%): the trade-off for recovery being cheap.
#   It is used by RECOVER VEHICLE and by the sandbox's recover-all (convoy.py).
RECOVERED_VEHICLE_HEALTH = 0.7

# ---- Vehicle scavenging (scavenge.py, map_data.SITE_VEHICLES) ----
# A search of a site can turn up an abandoned vehicle that fits the place (a Police Station: police cars, a Farm: pickups...).
# The chance per search and the vehicle types are per site in map_data.SITE_VEHICLES (the open highway and the Mountain
# Pass have none). The player is always asked whether to take it. A taken vehicle is free, needs no Truck Stop / Repair
# Depot and no extra day, but still needs a spare adult driver, and counts as a recovered vehicle.
VEHICLE_SCAVENGE_ENABLED = True
VEHICLE_FIND_CHANCE_SCALE = 1.0       # multiplies every site's chance (and the difficulty's "scavenge" factor applies too)
VEHICLE_FIND_HEALTH = (0.40, 0.70)    # a scavenged vehicle starts with this share of its maximum health (min, max)

# ---- Scavenging crew size (scavenge.crew_factor) ----
# More people searching find more. Every search's fuel / food / water / scrap (and a rare fuel find) is multiplied by
# 1 + (survivors - SCAVENGE_CREW_BASELINE) x SCAVENGE_CREW_STEP, kept between MIN and MAX. The baseline is the starting
# convoy (8 survivors), so a fresh run scavenges exactly as before. With the defaults: 1 survivor x0.65, 4 x0.80,
# 8 x1.00, 12 x1.20, 20 x1.60, 28 or more x2.00 (the cap). Flat ability bonuses (Cold Storage, Fuel Reserve, Supply Run,
# Water Purification) are NOT multiplied. A real find is never rounded down to nothing. STEP = 0 turns the rule off.
SCAVENGE_CREW_BASELINE = 8
SCAVENGE_CREW_STEP = 0.10
SCAVENGE_CREW_MIN = 0.6
SCAVENGE_CREW_MAX = 3.0

# ---- Achievements (achievement_data.py, achievements.py; design doc section 20.5) ----
# Completed achievements are saved in achievements.json (beside settings.json), so they survive restarts and new runs.
ACHIEVEMENTS_IN_SANDBOX = False   # False: nothing can be earned while SANDBOX MODE is on (infinite supplies)
COLLECTOR_VEHICLE_TYPES = 20       # Convoy Collector: different vehicle types that have been in a convoy (all runs together)
RECOVERED_VEHICLES_TARGET = 3     # Nothing Left Behind: vehicles recovered in one run
WINS_FOR_LONG_ROAD = 2            # The Long Road Again: runs won (the second win completes it)
SPECIAL_EVENTS_GROUP = "special_survivor_events"   # event group (special_event_data.py) that "The Long Road Again" unlocks
# Field Study (secret, unlocks the Mobile Laboratory): every one of these Game.screen values must have been shown at least
# once (all runs together; kept in achievements.json). The first 13 are the ones listed in game/state.py; the rest are
# "background" (the selection screen), "achievements", "history" and "background_info" (YOUR BACKGROUND, opened in a run).
# Add any screen the game gets later here, and to ALL_SCREENS in tests/test_screens.py.
SCREENS_TO_VISIT = ("title", "lore", "background", "convoy", "map", "vehicles", "missions", "survivors", "menu",
                    "difficulty", "settings", "credits", "instructions", "upgrade", "achievements", "history",
                    "background_info")
SPEED_RUN_DAYS = 20               # Chequered Flag: the run must be won within this many days


def people(count):
    return f"{count} survivor" + ("" if count == 1 else "s")


def scraps(count):
    """"1 scrap" / "4 scraps": the plural of scrap is "scraps" in every message that names an amount of it."""
    shown = int(count) if count == int(count) else count   # a price of 1.0 reads "1 scrap", 0.5 reads "0.5 scraps"
    return f"{shown} scrap" + ("" if count == 1 else "s")

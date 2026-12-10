"""
Data-driven definitions for travel events in THE LAST CONVOY.

How to add an event:
- Append a new dictionary to the list of the file it belongs in (regular, ambush, vehicle, background, evacuation,
  mission, special or priority: the *_event_data.py files in this folder); this __init__ merges them all into EVENTS.
- Give it a unique "id", a selection "weight", a "title",
  a "description", and a list of "choices".
- Each choice needs a "label", an "outcome", and an "effects" list.
- A choice that is a service the player pays for (a repair, a rescue, a trade) has "payment": True: it is greyed
  out while the convoy cannot afford its cost. Any other choice is a penalty (a robber, a horde, an ambush): it
  can always be picked and takes whatever the convoy has, down to zero, never below.
- An optional "requires" dict on an EVENT makes it fire only in that situation, and on a CHOICE makes the option
  selectable only then (greyed out otherwise). Every entry must hold:
    "fuel_below": 15, "food_below", "water_below", "scrap_below", "survivors_below", "horde_below", "health_below",
    "vehicles_below"          -> the stat is lower than the number
    "scrap_at_least": 8 (same stats)  -> the stat is at least the number
    "vehicle": "Ambulance" or ["Ambulance", "School Bus"]  -> the convoy owns one of these vehicle types (the
                                      names in vehicle_data.VEHICLE_SPECS, any capitalisation)
    "vehicle_slot": True   -> a spare adult could drive another vehicle and there is a type not owned yet
    "free_seats_at_least": 1  -> that many passenger seats are free. Put it on every choice that takes survivors
                                 aboard. If fewer people fit than the choice offers, only those join and its resource
                                 costs are scaled down to match (effect_handler.fitted_effects).
    "background": "Criminal" or ["Military", "Police"]   -> the player's background is one of these (background_data.py)
    "special_absent": "rick_grimes" or ["joel_miller", "ellie_williams"]  -> none of these special survivors (keys of
                                      survivor_data.SPECIAL_SURVIVORS) is in the convoy right now
  "horde" is the gap in km, "health" the convoy health in %. An unknown key means the event never fires.
- Optional event flags that player backgrounds read (game/background_rules.py): "settlement":
  True (a town or camp: the Criminal background's Untrusted Reputation makes it sometimes not appear).
- An optional "obstacle" on a CHOICE marks it as tackling a blocked road ("wreckage") or a damaged bridge / building
  ("structure"), not detouring round it. The convoy's construction vehicles (Bulldozer, Wrecking Ball Truck, Excavator,
  Crane Truck) then improve that choice: config.CONSTRUCTION_ABILITY_EFFECTS has the numbers, and
  effect_handler.obstacle_adjusted applies them (and the result text says what they did).
- An event is also skipped when the convoy can pick none of its choices (all are payments it cannot afford).
- An optional "trigger": "ambush" keeps an event out of the ordinary travel events: it is drawn only when a road
  ambush happens (travel._travel_day), and takes the place of the old automatic ambush damage. Give an ambush event
  a fight / flee / sacrifice style choice set, and always one choice that needs nothing (a penalty), so it can be shown.
- Effects are optional. Use an empty list [] if a choice has no effects.
- Events and effects are defined here; effect_handler.py applies the effects.
  Adding a new effect type requires updating effect_handler.py.

Supported effect types:
- resource: Change fuel, food, water, or scrap.
  Requires "resource" and "amount". Positive amounts gain resources;
  negative amounts consume resources.
- survivors: Add or remove survivors using "amount".
- vehicle_damage_pct: Damage every vehicle by "amount" percent of its own maximum health (what an ambush does).
  Every event that hurts vehicles uses this, so damage scales with each vehicle and defense can absorb it, but never below 1% (a damage event is never free).
- Add "defense": True to a vehicle_damage_pct effect, or to a survivors LOSS (negative amount), to let the convoy's
  defense absorb part of it (Game.defense_reduction(), up to 60%).
- vehicle_repair: Repair vehicle health using "amount".
- injury: Positive amounts injure that many healthy survivors (injured -> critical -> dies if untreated, see
  game/conditions.py); add "defense": True to let the convoy's defense cut the number (it can spare everyone). Negative
  amounts treat that many injured survivors (the critical ones first). Put it after a "survivors" gain to wound the
  people just taken aboard. Put a sentence about it in the choice's "outcome": the result screen lists "Injured +n".
- vehicle_damage: Old name of vehicle_damage_pct with "defense" always on (kept so old data still works); write
  vehicle_damage_pct in new events.
- special_survivor: A special survivor (key of survivor_data.SPECIAL_SURVIVORS: fixed name, gender and age) joins the
  convoy. Needs "key" and one free seat per person. Give the event "requires": {"free_seats_at_least": N,
  "special_absent": [...]} and use it only in rare events (see special_event_data.py). effect_handler.recruit_special
  recruits an ordinary survivor and turns the new record into the special one (SurvivorManager.convert_to_special).
- vehicle_gain: Add a vehicle to the convoy. Optional "vehicle": a type name from vehicle_data.VEHICLE_SPECS (without it
  a random type the convoy lacks) and "health": share of max health (default 1.0; recovered vehicles are 0.7). Needs a
  spare adult driver and an unowned type, so give the event "requires": {"vehicle_slot": True}. Only for very rare
  events (weight well under 1).
  A vehicle that arrives WITH its people (a family and their minivan): add "vehicle" (required), "crew": N (ordinary
  people; two or more come as a family) and / or "special": [keys] (special survivors; at least one adult must
  come, the vehicle needs a driver). The crew brings its own driver and the vehicle its own seats, so such an event
  needs neither a spare driver nor free seats. If the convoy already owns that vehicle type, the people still come
  (in free seats, like any rescue) and only the vehicle stays behind: the event is never hidden for that, and a choice
  can give "outcome_no_vehicle" for its text then. N plus the special survivors may not exceed the vehicle's passenger seats (check_events tests it).
  The result screen lists "Vehicles +1" and "Survivors +N". Under Untrusted Reputation (Criminal) the whole group
  agrees or drives off together (one roll), see effect_handler.fitted_effects.
- vehicle_loss: Abandon the most damaged vehicle through Game.abandon_vehicle (never the last one; seats and
  drivers are re-checked, so survivors may leave). Pair it with a "requires" of
  {"vehicles_at_least": 2} or more.
- set_priority: Set the survivor priority mode with "mode" (a key of survivor_priority.PRIORITY_MODES: "special", "children"
  or "adults"). The survivors of that group are lost last (SurvivorManager.remove_survivors); only the first event of a
  run (priority_event_data.py) uses it.
- rocket_load: The whole party of Elon's rocket ("key": his special survivor key, "people": how many are aboard, Elon
  included, optional "fate": "lift" (default) or "lost"). Seats go to his engineers first (the ones in the convoy), then
  to ordinary survivors (effect_handler.rocket_manifest). "lift": everybody aboard leaves as ESCAPED, Elon last (put it LAST
  in the effect list); "lost": the rocket exploded and everybody aboard except Elon is lost (effect_handler.launch_group).
  Only the Rocket Man events use it (EventManager.prepared_event builds them).
- horde_gap: Change the distance to the horde in kilometres using "amount".
  Positive amounts increase the gap; negative amounts decrease it.
- delay: Add "amount" days to the journey in progress (a detour; the same mechanism as a weather delay, weather._weather_day).
  The extra days cost food, water and horde advance through the normal daily upkeep, so a detour needs no resource or
  horde_gap effect of its own. Only meaningful in events drawn on the road (nothing happens at a stop).
- berths: Change the places left on the Pacific evacuation ship by "amount" (only meaningful in the evacuation events;
  elsewhere it does nothing). The choice button shows "+N ship berths".
- An optional "trigger": "mission" marks the dedicated events of the multi-stage missions (mission_event_data.py, appended
  to EVENTS below). They are never drawn as ordinary or ambush events: MissionManager opens them by
  id. A choice with "declines_mission": True is "not now" (the event comes back at the next stop, no achievement).
- An optional "trigger": "evacuation" marks the scripted events of the final Pacific evacuation (evacuation_event_data.py,
  merged into EVENTS below; game/evacuation.py).
  They are never drawn as ordinary or ambush events: the evacuation opens them by id, in order.
  evac_quota is a two-stage event: its choices only pick HOW to pay for berths ("method" + "next_event"), no effects
  are applied yet; EventManager then swaps in evac_berths ("trigger": "evacuation_stage", so the evacuation's own
  sequence never opens it) whose choices are built from the live numbers (berths, survivors, what the convoy can pay).
  The price of a berth per method is BERTH_PRICES (evacuation_event_data.py, re-exported here).

The "weight" controls how likely an event is to be selected relative
to other events. Higher weights make an event more likely to appear. Weights may be fractions: the vehicle
gain / loss events use 0.3 (about 0.3% each while the other weights add up to about 110).

Horde gap scale: endless_traffic_jam (-5 / -15 / -20) is the reference. A quick, cheap stop costs about -4, a
search or detour -8 to -12, a big time sink -15 or more. Gains (positive amounts) are separate.

Keep event content and choices self-contained. The event generator
does not need to be changed when adding events that use existing
fields and supported effect types.

EVENT QUICK REFERENCE (the ordinary events below are in regular_event_data.py)
- roadside_cache: Search a roadside crate for food, water, or scrap.
- stranded_traveller: Help a stranded person in exchange for supplies or repairs.
- blocked_highway: Clear wreckage, force through, or take a detour.
- abandoned_gas_station: Risk a stop to collect fuel or shop supplies.
- overturned_delivery_truck: Salvage cargo or parts from a crashed truck.
- small_town_survivors: Recruit a resident, trade for supplies, or move on.
- makeshift_repair_stop: Spend scrap for repairs or collect spare parts.
- zombies_on_the_road: Push through, sneak around, or distract a zombie cluster.
- rural_farmstead: Search a farmhouse or outbuildings for useful supplies.
- damaged_bridge: Reinforce a damaged bridge, cross carefully, or detour.
- engine_fire: Extinguish a fire or risk further vehicle damage.
- contaminated_supplies: Discard spoiled supplies or risk further losses.
- broken_axle: Repair a broken axle or risk further damage.
- desperate_rescue: Rescue trapped survivors or leave them behind.
- abandoned_medical_clinic: Search a clinic for supplies or scrap.
- stranded_fuel_tanker: Recover fuel or salvage tanker parts.
- rainwater_collection: Collect and filter rainwater for supplies.
- family_in_need: Recruit a family, share supplies, or move on.
- emergency_radio_transmission: Follow a distress signal, respond, or ignore it.
- the_bottleneck: Block a pass, speed ahead, or take a quiet route.
- endless_traffic_jam: Force through traffic, detour, or wait.
SITUATIONAL EVENTS (regular_event_data.py; need a "requires"; the vehicle ones are in vehicle_event_data.py)
- running_on_fumes: [fuel low] Trade for fuel, siphon wrecks, or press on.
- dry_wells: [water low] Fix a farm pump, boil pond water, or move on.
- horde_close_call: [horde gap small] Barricade, sprint, or fight a rearguard.
- scrap_trader: [plenty of scrap] Trade scrap for supplies or fuel.
- family_minivan: [vehicle_event_data.py] A family with a minivan asks to join: take them in, trade for fuel, or drive on.
- retired_couple_motorhome: [vehicle_event_data.py] A retired couple offers their motorhome and company, or a trade.
- church_group_bus: [vehicle_event_data.py] A church group with a city bus wants safety in numbers.
- ambulance_callout: [vehicle_event_data.py] [own an ambulance] Answer a medic call for new survivors.
- ambulance_checkpoint: [vehicle_event_data.py] [own an ambulance] A checkpoint waves the red cross through.
- tow_truck_wreck: [vehicle_event_data.py] [own a Tow/Recovery Truck] Haul a wreck aside and strip it.
BACKGROUND EVENTS (background_event_data.py; need a "requires" with "background"; three per background)
- underworld_fence: [Criminal] Buy fuel off the books or call in a favour.
- smugglers_stash: [Criminal] Crack a smugglers' cache quietly or strip it by force.
- toll_gang: [Criminal] Face down a rival crew's toll, pay it, or detour.
- military_forgotten_depot: [Military] Requisition from a forgotten depot, strip its motor pool, or log it and go.
- military_old_unit_checkpoint: [Military, settlement] Your old unit's roadblock: ask for a resupply, take stragglers aboard, or pass.
- military_wrecked_supply_convoy: [Military] Recover parts from a wrecked army convoy, sweep it for a bigger (risky) haul, or leave it.
- police_stalled_evac_bus: [Police] Evacuate a stalled bus, escort its civilians to a rally point, or radio it in.
- police_sheriff_substation: [Police] Open the supply cage, search the evidence room (risky), or leave it.
- police_looters_cornering_family: [Police] Step in against looters, scatter them with the siren, or stay out of it.
- gov_relief_supply_point: [Government] Requisition from an unmanned relief point, open its storage trailers, or leave it.
- gov_relief_camp_registry: [Government, settlement] Take registered survivors aboard, share your logistics plan, or move on.
- gov_quarantine_checkpoint: [Government, settlement] Show credentials, argue for priority fuel (risky), or skip it by the service road.
- corp_company_depot: [Corporate] Badge into a company depot for supplies, fill up at its pumps, or leave it.
- corp_stranded_freight_driver: [Corporate] Buy a stranded driver's cargo, hire him on, or wish him luck.
- corp_liquidation_sale: [Corporate, settlement] Haggle at a liquidation sale, sell surplus fuel for scrap, or decline.
- civ_familiar_face: [Civilian] A neighbour on the road: take them in, trade news for supplies, or drive on.
- civ_duct_tape_and_hope: [Civilian] Patch a rattling vehicle with scrap, pull parts off a wreck, or ignore it.
- civ_community_garden: [Civilian] Pick a wild community garden's ripe food, strip it (risky), or leave it for the neighbours.
AMBUSH EVENTS (ambush_event_data.py; "trigger": "ambush"; shown when a road ambush happens, never as ordinary events)
- ambush_raiders: Fight the raiders, floor it, or sacrifice a vehicle as a decoy.
- ambush_swarm: Cut through a zombie swarm, reverse out, or abandon a vehicle as bait.
- highway_ambush: Ram through a barricade, retreat, or sacrifice a vehicle (the big one).
MISSION EVENTS (defined in mission_event_data.py; "trigger": "mission")
- machinery_yard / heavy_machinery (Clear the Road), news_van_signal / tv_broadcast (The Last Broadcast),
  ice_cream_jingle / ice_cream_van (A Little Sweetness), distant_calliope / travelling_circus (Strange Music),
  presidential_envoy / presidential_limo / presidential_escort (The Package), tank_depot / armoured_checkpoint (Armoured Convoy),
  rocket_distress / rocket_bunker / rocket_boarding / rocket_loading / rocket_launch_pad (Rocket Man).
  rocket_loading (who flies: 1, 4 or 8 people) and rocket_launch_pad are TEMPLATES ("dynamic" key): event_manager.py rewrites
  their labels, chances and effects for the load chosen (prepared_event), so edit the numbers there (ROCKET_ODDS, ROCKET_LOADS).
  The vehicle missions can FAIL (mission_data.py failure_conditions, MissionManager.check_failures): losing the vehicle the mission
  handed out fails it, a failed roll in heavy_machinery fails Clear the Road, a failed roll in rocket_launch_pad fails Rocket Man,
  and the missions that end at the ship ("deliver" objectives: A Little Sweetness needs 6 children aboard, Strange Music the clown
  car and, if the troupe came, a performer) are won or lost when the run ends (MissionManager.on_run_ended). So is the escort
  mission The Package: the special survivor the escort event brings aboard must stay in the convoy until the ship sails. Rocket Man ends
  at the launch pad instead: Elon must stay aboard until the rocket lifts off ("rocket_load" effect), then the mission is complete.
  Their achievements are earned by completing the mission.
PRIORITY EVENT (priority_event_data.py; "trigger": "priority"; opened by TravelMixin.travel on the first journey of a run, never drawn)
- survivor_priority: The first event of every run (on its first journey): protect special survivors, children or adults when survivors are lost.
EVACUATION EVENTS (evacuation_event_data.py; "trigger": "evacuation"; the final scripted sequence at the Pacific port, played in this order)
- evac_gate: The port gate: pay the garrison, show the ambulance (extra berths), ram the wall, or talk your way in.
- evac_quota: The harbour master's quota, stage 1: choose how to pay for extra berths (supplies, vehicle health, vehicles) or accept the quota.
- evac_berths: The harbour master's quota, stage 2 (opened by evac_quota, built from the game state): how many berths to buy.
- evac_boarding: Loading under fire: hold the gate, lure the horde with fuel, barricade with scrap, or run for the gangway.
SPECIAL SURVIVOR EVENTS (special_event_data.py, weight 0.2 each; every fictional special survivor in
survivor_data.SPECIAL_SURVIVORS is brought by at least one event, built on the plot of their series; the best-known
characters have their own event, the lesser-known ones arrive together with a better-known one or with each other)
- The Walking Dead: special_walking_dead (Rick), special_twd_daryl (Daryl, with his chopper), special_twd_michonne,
  special_twd_carol, special_twd_glenn, special_twd_negan, special_twd_greene_farm (Hershel, Maggie and Carl).
- The Walking Dead (Telltale): special_telltale_lee (Lee and Clementine), special_telltale_kenny (the Fisher
  family, with a Station Wagon), special_telltale_motor_inn (Larry, Lilly and Ben).
- The Last of Us: special_last_of_us (Joel and Ellie), special_last_of_us_sarah.
- Resident Evil: special_resident_evil (Claire, with her motorcycle), special_re_leon_ashley, special_re_jill_carlos,
  special_re_chris_rebecca, special_re_ada, special_re_grace (Grace and Sherry).
- Zombieland: special_zombieland (Tallahassee and Columbus, with an SUV), special_zombieland_sisters (Wichita and Little Rock).
- Dead Rising: special_dead_rising (Frank), special_dead_rising_chuck (Chuck, Katey and Nick),
  special_dead_rising_3 (Nick, Rhonda, Dick, Annie and Katey).
- World War Z: special_world_war_z (Gerry, or the whole Lane family), special_world_war_z_sean.
- Dying Light: special_dying_light (Kyle), special_dying_light_aldemirs (Jade, Rahim, Allen and Amir),
  special_dying_light_brecken_zere (Harris and Imran).
- Warm Bodies: special_warm_bodies (Julie and Romeo), special_warm_bodies_perry_nora (Perry, Nora and the Colonel),
  special_warm_bodies_marcus.
- Others: special_shaun_of_the_dead (Shaun), special_i_am_legend (Robert Neville, and Anna and Ethan).
- Not scripted yet: the two real-life entries (donald_trump, elon_musk). special_event_data.uncovered_special_survivors()
  lists whoever has no event, so a test can assert it returns only those two.
VERY RARE VEHICLE EVENTS (vehicle_event_data.py, weight 0.3)
- rare_intact_vehicle: [spare driver, unowned type] Patch up an intact vehicle and take it, strip it, or leave it.
- rare_stranded_driver: [spare driver, unowned type] A dying driver gives you their vehicle for company and supplies.
- rare_beyond_repair: [2+ vehicles, poor convoy health] Pay to keep the worst vehicle going or abandon it.
- rare_warlord_toll: [3+ vehicles] Hand over a vehicle for supplies, pay in supplies, or run the gauntlet.
"""

from .regular_event_data import REGULAR_EVENTS   # ordinary travel events (some need a situation)
from .ambush_event_data import AMBUSH_EVENTS   # the events of a road ambush
from .vehicle_event_data import VEHICLE_EVENTS   # events that need a vehicle or give you one
from .background_event_data import BACKGROUND_EVENTS   # events of one player background (three for each background)
from .evacuation_event_data import EVACUATION_EVENTS, BERTH_PRICES   # the scripted events of the final Pacific evacuation
from .mission_event_data import MISSION_EVENTS   # the dedicated events of the multi-stage missions
from .special_event_data import SPECIAL_EVENTS   # rare events where a special survivor from a fictional series joins
from .priority_event_data import PRIORITY_EVENTS   # the first event of every run: the survivor priority mode

EVENTS = [*REGULAR_EVENTS, *AMBUSH_EVENTS, *VEHICLE_EVENTS, *BACKGROUND_EVENTS, *EVACUATION_EVENTS,
          *MISSION_EVENTS, *SPECIAL_EVENTS, *PRIORITY_EVENTS]

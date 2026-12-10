# THE LAST CONVOY: event choice effects reference

A companion to the README in `event_data/__init__.py`, with the actual effect numbers of every choice.

## Notation

| Written here | Effect in data |
|---|---|
| `Food -2`, `Water +3`, `Fuel`, `Scrap` | `resource` (positive gains, negative spends) |
| `Survivors +1` / `Survivors -2 (def)` | `survivors` (`def` = convoy defense absorbs part of a loss) |
| `Vehicle damage 25% (def)` | `vehicle_damage_pct`, % of each vehicle's max health (`def` = defense can soften it) |
| `Repair +12` | `vehicle_repair` |
| `Injury +2 (def)` | `injury`, positive injures healthy survivors (`def` = defense can cut it; `no defense` = it cannot) |
| `Treat 2` | `injury` with a negative amount: treats that many injured survivors |
| `Gap -8 km` | `horde_gap` (negative = horde closes in, positive = gap grows) |
| `Delay +1 day` | `delay`: a detour that adds days to the journey (the extra days cost food, water and horde advance through daily upkeep) |
| `Shorten 1 day` | `shorten`: a shortcut that removes days from the journey (never below one more day on the road) |
| `Vehicle loss` | `vehicle_loss`: abandons the most damaged vehicle (never the last) |
| `Vehicle gain: X (health 0.7)` | `vehicle_gain`, optionally with `crew` / `special` people |
| `Special survivor: key` | `special_survivor` |
| `Berths +3` | `berths` (evacuation ship places) |

Choice tags: **[payment]** is greyed out if unaffordable. **[requires: ...]** is greyed out unless the condition holds. **[obstacle: ...]** is improved by construction vehicles. **[declines_mission]** means "not now" (the event returns at the next stop). **[success N%]** means a roll, with separate failure outcome and effects. `(none)` means no effects.

---

# 1. Ordinary events (`regular_event_data.py`)

### roadside_cache: A Roadside Cache (weight 5)
- **Search the crate**: Food +3, Water +2, Gap -4 km
- **Take only the scrap**: Scrap +2, Gap -4 km
- **Leave it alone**: (none)

### stranded_traveller: A Stranded Traveller (weight 2)
- **Share food and water** [payment] [requires: free_seats_at_least 1]: Food -1, Water -1, Survivors +1, Gap -4 km
- **Ask them to repair a vehicle**: Scrap -1, Repair +8, Gap -4 km
- **Wish them luck and leave**: (none)

### blocked_highway: A Blocked Highway (weight 3)
- **Clear a narrow path** [obstacle: wreckage]: Scrap +1, Gap -8 km
- **Force through the wreckage** [obstacle: wreckage]: Vehicle damage 5% (def), Injury +2 (def), Gap -4 km
- **Take a longer detour**: Delay +1 day

### abandoned_gas_station: An Abandoned Gas Station (weight 4)
- **Drain the remaining fuel**: Fuel +4, Gap -4 km
- **Search the shop**: Food +2, Water +2, Gap -8 km
- **Keep moving**: (none)

### overturned_delivery_truck: An Overturned Delivery Truck (weight 3)
- **Salvage the cargo**: Food +3, Water +1, Gap -8 km
- **Strip useful parts**: Scrap +3, Gap -4 km
- **Leave the wreck**: (none)

### small_town_survivors: Survivors in a Small Town (weight 2, settlement)
- **Bring two people aboard** [payment] [requires: free_seats_at_least 1]: Food -2, Water -2, Survivors +2, Gap -4 km
- **Trade for supplies** [payment]: Scrap -1, Food +2, Water +2, Gap -4 km
- **Do not stop**: (none)

### makeshift_repair_stop: A Makeshift Repair Stop (weight 3)
- **Pay for a repair** [payment]: Scrap -2, Repair +12, Gap -8 km
- **Ask for spare parts only**: Scrap +2, Gap -4 km
- **Skip the workshop**: (none)

### zombies_on_the_road: Zombies Across the Road (weight 3)
- **Push through quickly**: Vehicle damage 8% (def), Injury +2 (def), Gap -4 km
- **Move quietly around them**: Delay +1 day
- **Use supplies to distract them** [payment]: Food -2, Gap -4 km

### rural_farmstead: A Quiet Farmstead (weight 2)
- **Search the pantry**: Food +4, Water +1, Gap -8 km
- **Collect scrap from the outbuildings**: Scrap +2, Gap -4 km
- **Avoid the property**: (none)

### damaged_bridge: A Damaged Bridge (weight 3)
- **Cross carefully** [obstacle: structure]: Gap -8 km
- **Reinforce the bridge first** [obstacle: structure] [payment]: Scrap -2, Gap -4 km
- **Take the river road detour**: Vehicle damage 4% (def), Delay +1 day

### engine_fire: Engine Fire (weight 2)
- **Stop and fight the fire** [payment]: Scrap -12, Water -6, Gap -10 km
- **Keep driving**: Vehicle damage 30% (def), Fuel -10, Injury +2 (def), Gap -12 km

### contaminated_supplies: Contaminated Supplies (weight 3)
- **Discard everything suspicious**: Water -15, Food -8
- **Keep the supplies**: Survivors -2, Water -3, Food -5, Gap -8 km

### broken_axle: Broken Axle (weight 3)
- **Repair it with scrap** [payment]: Scrap -6, Gap -12 km, Repair +10
- **Keep moving regardless**: Vehicle damage 25% (def), Fuel -10, Injury +2 (def), Gap -10 km
- **Abandon it**: Vehicle loss

### desperate_rescue: Desperate Rescue (weight 2)
- **Rescue them** [payment] [requires: free_seats_at_least 1]: Survivors +4, Food -8, Water -8, Fuel -5, Vehicle damage 20% (def), Injury +2 (no defense), Gap -15 km
- **Leave them behind**: Gap +5 km

### abandoned_medical_clinic: An Abandoned Medical Clinic (weight 4)
- **Search the storage rooms**: Food +3, Water +3, Treat 2, Gap -8 km
- **Salvage equipment**: Scrap +3, Gap -4 km
- **Leave the clinic**: (none)

### stranded_fuel_tanker: A Stranded Fuel Tanker (weight 3)
- **Recover the remaining fuel**: Fuel +10, Gap -12 km
- **Salvage the tanker**: Scrap +4, Gap -4 km
- **Avoid the tanker**: (none)

### rainwater_collection: Rainwater Collection (weight 5)
- **Collect and filter the water**: Water +8, Gap -8 km
- **Collect the water quickly**: Water +5, Gap -4 km
- **Leave the water behind**: (none)

### family_in_need: A Family in Need (weight 3)
- **Bring the family aboard** [payment] [requires: free_seats_at_least 1]: Survivors +3, Food -1, Water -1, Gap -8 km
- **Give them some supplies** [payment]: Food -3, Water -3, Gap -4 km
- **Continue without stopping**: (none)

### emergency_radio_transmission: Emergency Radio Transmission (weight 4)
- **Follow the signal** [requires: free_seats_at_least 1]: Survivors +4, Delay +1 day
- **Respond over the radio**: Food +3, Scrap +2, Gap -8 km
- **Ignore the transmission**: (none)

### the_bottleneck: The Bottleneck (weight 4)
- **Block the road behind you** [payment]: Scrap -3, Gap +12 km
- **Push the convoy to maximum speed**: Fuel -8, Shorten 1 day
- **Take a slow, quiet route**: Gap +2 km

### endless_traffic_jam: The Endless Traffic Jam (weight 3)
- **Force your way through** [obstacle: wreckage]: Vehicle damage 25% (def), Injury +1 (def), Gap -5 km
- **Search for a way around**: Vehicle damage 10% (def), Delay +1 day
- **Wait for a gap and move carefully**: Vehicle damage 2% (def), Delay +2 days

---

# 2. Situational events (`regular_event_data.py` and `vehicle_event_data.py`)

Drawn like ordinary events, but most need a situation or a vehicle. The first four are in `regular_event_data.py`, the other six in `vehicle_event_data.py` (the family, couple and congregation events have no requirement: they bring their own vehicle).

### running_on_fumes: Running on Fumes (weight 6, requires: fuel_below 15)
- **Trade scrap for fuel** [payment]: Scrap -4, Fuel +6, Gap -4 km
- **Siphon the wrecks**: Fuel +3, Gap -12 km
- **Press on and hope**: (none)

### dry_wells: Dry Wells (weight 6, requires: water_below 6)
- **Fix the pump** [payment]: Scrap -2, Water +8, Gap -8 km
- **Boil pond water**: Water +3, Gap -4 km
- **Move on**: (none)

### horde_close_call: Too Close for Comfort (weight 5, requires: horde_below 15)
- **Drop scrap as a barricade** [payment]: Scrap -3, Gap +8 km
- **Burn fuel in a flat-out sprint** [payment]: Fuel -5, Gap +6 km
- **Fight a rearguard action**: Vehicle damage 6% (def), Injury +2 (def), Gap +4 km

### scrap_trader: A Roadside Trader (weight 4, requires: scrap_at_least 8)
- **Scrap for food and water** [payment]: Scrap -6, Food +5, Water +5, Gap -4 km
- **Scrap for fuel** [payment]: Scrap -4, Fuel +5, Gap -4 km
- **Decline politely**: (none)

### family_minivan: A Family and Their Minivan (weight 0.8)
- **Welcome the family aboard** [payment]: Food +2, Water +2, Vehicle gain: Minivan (health 0.8, crew 4), Gap -8 km. If a Minivan is already owned, only the people join.
- **Trade spare fuel for their supplies** [payment]: Food +1, Water +1, Fuel -5, Gap -4 km
- **Drive on**: (none)

### retired_couple_motorhome: The Retirees' Motorhome (weight 0.5)
- **Let them join the convoy** [payment]: Food +4, Water +2, Fuel +2, Vehicle gain: Motorhome (health 0.7, crew 2), Gap -10 km. If a Motorhome is already owned, only the people join.
- **Raid their freezer and move on**: Food +3, Gap -4 km
- **Wave and keep driving**: (none)

### church_group_bus: A Bus Full of Hymns (weight 0.4)
- **Take the whole congregation aboard** [payment]: Food +2, Water +2, Repair +6, Vehicle gain: City Bus (health 0.7, crew 10), Gap -15 km. If a City Bus is already owned, only the people join.
- **Share some provisions and send them on** [payment]: Food -3, Water -3, Repair +3, Gap -4 km
- **Decline politely**: (none)

### ambulance_callout: Medics Wanted (weight 5, requires: vehicle Ambulance)
- **Send the ambulance to treat and collect them** [payment] [requires: free_seats_at_least 1]: Water -3, Food -2, Survivors +2, Injury +2 (no defense), Gap -12 km
- **Treat the worst case and leave** [payment] [requires: free_seats_at_least 1]: Water -2, Survivors +1, Injury +1 (no defense), Gap -8 km
- **Keep driving**: (none)

### ambulance_checkpoint: The Red Cross Checkpoint (weight 3, requires: vehicle Ambulance)
- **Treat the guards** [payment]: Water -2, Food +4, Scrap +3, Gap -4 km
- **Show the red cross and drive through**: Gap -2 km, Shorten 1 day
- **Turn around and take another road**: Delay +1 day

### tow_truck_wreck: A Wreck Worth Hauling (weight 4, requires: vehicle Tow/Recovery Truck)
- **Haul it aside and strip it**: Scrap +6, Fuel +3, Gap -8 km
- **Tow it just enough to pass**: Scrap +2, Gap -4 km

---

# 3. Background events (`background_event_data.py`)

Each requires the named background. Weights are per event.

## Criminal

### underworld_fence: A Friend of a Friend (weight 2)
- **Buy fuel off the books** [payment]: Scrap -3, Fuel +10, Gap -4 km
- **Call in an old favour**: Food +3, Water +3, Scrap +2, Gap -8 km
- **Not now**: (none)

### smugglers_stash: The Smugglers' Cache (weight 1)
- **Crack it open quietly**: Food +3, Water +3, Scrap +3, Gap -8 km
- **Take everything, whatever it costs**: Fuel +8, Scrap +8, Food +4, Injury +2 (def), Gap -12 km
- **Leave it**: (none)

### toll_gang: Another Crew's Road (weight 2)
- **Remind them who you are**: Vehicle damage 4% (def), Gap -4 km
- **Pay the toll** [payment]: Scrap -4, Gap -4 km
- **Take the long way round**: Delay +1 day

## Military

### military_forgotten_depot: A Forgotten Supply Depot (weight 2)
- **Requisition supplies by the book**: Food +4, Water +4, Fuel +5, Gap -6 km
- **Strip the motor pool**: Scrap +6, Repair +12, Gap -10 km
- **Log it and move on**: (none)

### military_old_unit_checkpoint: Your Old Unit's Roadblock (weight 2, settlement)
- **Salute and ask for a resupply**: Food +2, Water +2, Fuel +1, Gap -6 km
- **Take these stragglers aboard** [payment] [requires: free_seats_at_least 1]: Food +4, Water +4, Fuel +3, Survivors +4, Gap -6 km
- **Wave and keep rolling**: (none)

### military_wrecked_supply_convoy: The Wrecked Supply Convoy (weight 1)
- **Recover parts from the wreckage**: Repair +15, Scrap +3, Gap -8 km
- **Sweep it in cover formation** [success 70%]:
  - Success: Fuel +6, Food +4, Scrap +4, Gap -10 km
  - Failure: Injury +1 (def), Vehicle damage 3% (def), Gap -10 km
- **Mark it and drive on**: (none)

## Police

### police_stalled_evac_bus: Stalled Evacuation Bus (weight 2)
- **Run the evacuation procedure** [requires: free_seats_at_least 3]: Survivors +3, Injury +1 (no defense), Gap -10 km
- **Escort them to the nearest rally point**: Food +4, Water +4, Gap -15 km
- **Call it in and drive on**: (none)

### police_sheriff_substation: Abandoned Sheriff's Substation (weight 2)
- **Open the supply cage**: Scrap +5, Food +3, Water +3, Gap -6 km
- **Search the evidence room** [success 65%]:
  - Success: Fuel +6, Scrap +5, Gap -10 km
  - Failure: Food -2, Gap -10 km
- **Leave it for the next patrol**: (none)

### police_looters_cornering_family: Looters and a Frightened Family (weight 1)
- **Step in with the badge** [requires: free_seats_at_least 1]: Survivors +3, Injury +1 (def), Gap -8 km
- **Light them up with the siren** [requires: free_seats_at_least 1]: Survivors +3, Food +3, Water +2, Gap -6 km
- **Not our fight**: (none)

## Government

### gov_relief_supply_point: An Unmanned Relief Point (weight 2)
- **Requisition supplies per protocol**: Food +5, Water +5, Gap -8 km
- **Open the sealed storage trailers**: Scrap +5, Fuel +4, Gap -12 km
- **Leave it for the next team**: (none)

### gov_relief_camp_registry: The Relief Camp Registry (weight 2, settlement)
- **Take registered survivors aboard** [requires: free_seats_at_least 2]: Food +2, Water +2, Survivors +3, Gap -6 km
- **Share your logistics plan**: Fuel +4, Scrap +3, Gap -10 km
- **Move on**: (none)

### gov_quarantine_checkpoint: A Quarantine Checkpoint (weight 1, settlement)
- **Show your credentials**: Water +4, Food +2, Gap -4 km
- **Argue for priority fuel** [success 60%]:
  - Success: Fuel +8, Gap -6 km
  - Failure: Gap -12 km
- **Skip it by the service road**: Delay +1 day

## Corporate

### corp_company_depot: Company Depot, Branch 14 (weight 2)
- **Badge in and load the pallets**: Food +4, Water +4, Scrap +4, Gap -8 km
- **Fill the tanks at the depot pumps**: Fuel +10, Gap -6 km
- **Lock the gate and move on**: (none)

### corp_stranded_freight_driver: A Stranded Freight Driver (weight 2)
- **Buy his cargo at wholesale** [payment]: Scrap -4, Food +5, Water +5, Fuel +4, Gap -6 km
- **Hire him on** [requires: free_seats_at_least 1]: Survivors +1, Food +1, Water +1, Repair +10, Gap -4 km
- **Wish him luck**: (none)

### corp_liquidation_sale: Liquidation Sale (weight 1, settlement)
- **Negotiate a bulk discount** [payment]: Scrap -5, Fuel +6, Food +4, Water +4, Gap -6 km
- **Sell your surplus fuel** [payment]: Fuel -4, Scrap +8, Gap -4 km
- **Decline politely**: (none)

## Civilian

### civ_familiar_face: A Familiar Face (weight 2)
- **Take them in** [payment] [requires: free_seats_at_least 2]: Food -2, Water -2, Survivors +2, Gap -6 km
- **Trade news for supplies**: Food +2, Water +2, Gap -6 km
- **Wave and drive on**: (none)

### civ_duct_tape_and_hope: Duct Tape and Hope (weight 2)
- **Patch it with scrap** [payment]: Scrap -2, Repair +20, Gap -6 km
- **Pull parts off the wreck**: Repair +12, Scrap +2, Gap -10 km
- **Turn the radio up and ignore it**: (none)

### civ_community_garden: The Community Garden (weight 1)
- **Pick what is ripe**: Food +4, Water +2, Gap -6 km
- **Strip the whole garden** [success 75%]:
  - Success: Food +8, Water +4, Gap -12 km
  - Failure: Food +3, Injury +2 (def), Gap -12 km
- **Leave it for the neighbours**: (none)

---

# 4. Ambush events (`ambush_event_data.py`, trigger: ambush)

### ambush_raiders: Raiders on the Road (weight 5)
- **Fight them off**: Vehicle damage 15% (def), Survivors -3 (def), Scrap +4, Injury +5 (def), Gap -8 km
- **Floor it**: Vehicle damage 4% (def), Fuel -5, Food -3, Water -3, Injury +2 (def), Gap -4 km
- **Sacrifice a vehicle as a decoy** [requires: vehicles_at_least 2]: Vehicle loss

### ambush_swarm: A Swarm on the Highway (weight 4)
- **Cut through them**: Vehicle damage 12% (def), Survivors -2 (def), Injury +4 (def), Gap -6 km
- **Reverse and find another way**: Fuel -6, Delay +1 day
- **Abandon a vehicle as bait** [requires: vehicles_at_least 2]: Vehicle loss, Gap +6 km

### highway_ambush: Highway Ambush (weight 2)
- **Ram through the barricade**: Vehicle damage 25% (def), Fuel -12, Injury +2 (def)
- **Retreat and take a detour**: Fuel -18, Delay +2 days
- **Sacrifice a vehicle as a decoy** [requires: vehicles_at_least 2]: Vehicle loss

---

# 5. Mission events (`mission_event_data.py`, trigger: mission, weight 0)

Opened by MissionManager by id; `requires` on the event is not checked. Every event has a "not now" choice that declines the mission stage.

## Clear the Road

### machinery_yard: The Machinery Yard
- **Buy the excavator (20 scraps)** [payment] [requires: vehicle_slot, vehicle_absent Excavator]: Scrap -20, Vehicle gain: Excavator (health 0.7), Gap -4 km
- **Buy the bulldozer (18 scraps)** [payment] [requires: vehicle_slot, vehicle_absent Bulldozer]: Scrap -18, Vehicle gain: Bulldozer (health 0.7), Gap -4 km
- **Move on without a machine**: Gap -2 km
- **Not now** [declines_mission]: Gap -2 km

### heavy_machinery: A Wall of Wrecks
- **Clear it by hand and winch (risky)** [obstacle: wreckage] [success 35%; bonuses: Excavator +35%, Bulldozer +30%, Tow/Recovery Truck +10%, survivors_at_least 12 +10%]:
  - Success: Scrap +10, Vehicle damage 3% (def), Gap -8 km
  - Failure: Survivors -2 (def), Injury +3 (def), Vehicle damage 12% (def), Gap -14 km
- **Burn a lane with cutting torches** [obstacle: wreckage] [payment] [success 60%; bonus: Excavator or Bulldozer +20%]:
  - Success: Scrap -5, Fuel -3, Vehicle damage 2% (def), Gap -6 km
  - Failure: Scrap -5, Fuel -3, Survivors -1 (def), Injury +2 (def), Vehicle damage 8% (def), Gap -10 km
- **Not now** [declines_mission]: Gap -4 km

## The Last Broadcast

### news_van_signal: A Signal in the Static
- **Take the van** [requires: vehicle_slot, vehicle_absent TV Broadcasting Van]: Vehicle gain: TV Broadcasting Van (health 0.7), Gap -5 km
- **Tune your own van to the signal** [requires: vehicle TV Broadcasting Van]: Gap -5 km
- **Not now** [declines_mission]: (none)

### tv_broadcast: Broadcast from the End
- **Broadcast a call to the survivors** [payment] [requires: vehicle TV Broadcasting Van, free_seats_at_least 1]: Fuel -3, Survivors +6, Gap -15 km
- **Send a short coded message** [payment] [requires: vehicle TV Broadcasting Van]: Fuel -3, Food +5, Water +4, Gap -6 km
- **Stay silent** [declines_mission]: (none)

## A Little Sweetness

### ice_cream_jingle: A Tinny Little Tune
- **Take the ice cream van** [requires: vehicle_slot, vehicle_absent Ice Cream Van]: Vehicle gain: Ice Cream Van (health 0.8), Gap -5 km
- **Answer with your own ice cream van's music box** [requires: vehicle Ice Cream Van]: Gap -5 km
- **Not now** [declines_mission]: (none)

### ice_cream_van: Sweet Survival
- **Hand out the ice cream and take them aboard** [requires: free_seats_at_least 1]: Survivors +6 (all children, no adult), Treat 3, Gap -6 km
- **Hand it out and share some supplies** [payment]: Food -2, Water -1, Scrap +6, Treat 2, Gap -5 km
- **Save it for later** [declines_mission]: (none)

## Strange Music

### distant_calliope: Music on the Wind
- **Follow the music**: Gap -6 km
- **Ignore it** [declines_mission]: (none)

### travelling_circus: The Travelling Circus
- **Trade supplies for the clown car** [payment] [requires: vehicle_slot, vehicle_absent Clown Car]: Food -6, Vehicle gain: Clown Car (health 0.9), Treat 1, Gap -8 km
- **Take the show on the road with you** [requires: vehicle_slot, vehicle_absent Clown Car] [mission_flag: circus_crew]: Vehicle gain: Clown Car (health 0.7) with the twelve circus special survivors (circus_bubbles, circus_felix, circus_ruby, circus_bruno, circus_luna, circus_dizzy, circus_bella, circus_sparky, circus_rosie, circus_twinkle, circus_buttons, circus_charlie), Gap -10 km
- **Share an evening with the troupe** [requires: vehicle Clown Car]: Treat 1, Gap -5 km
- **Leave quietly** [declines_mission]: (none)

## The Package

### presidential_envoy: A Man in a Dark Suit
- **Hear him out**: Gap -4 km
- **Refuse** [declines_mission]: (none)

### presidential_limo: The Garage
- **Take the limousine** [requires: vehicle_slot, vehicle_absent Presidential Limo]: Vehicle gain: Presidential Limo (health 1.0), Gap -8 km
- **Collect the sealed orders** [requires: vehicle Presidential Limo]: Gap -5 km
- **Not now** [declines_mission]: (none)

### presidential_escort: Presidential Protection
- **Escort the President under heavy guard** [payment] [ignores_distrust] [requires: vehicle Presidential Limo, free_seats_at_least 3]: Special survivors: donald_trump (boards first), agent_calloway, agent_whitaker (his two bodyguards), Fuel -5, Scrap +10, Gap -10 km
- **Run a decoy and take the limousine through** [ignores_distrust] [requires: vehicle Presidential Limo, free_seats_at_least 1]: Special survivor: donald_trump, Vehicle damage 8% (def), Food +8, Water +8, Gap -12 km
- **Not yet** [declines_mission]: (none)

## Armoured Convoy

### tank_depot: The Armoured Depot
- **Pay 15 scraps to recover the tank** [payment] [requires: vehicle_slot, vehicle_absent Tank]: Scrap -15, Vehicle gain: Tank (health 0.7), Gap -10 km
- **Show the quartermaster your tank** [requires: vehicle Tank]: Gap -5 km
- **Not now** [declines_mission]: (none)

### armoured_checkpoint: Armoured Column
- **Lead with the tank** [requires: vehicle Tank]: Fuel +6, Scrap +8, Vehicle damage 2% (def), Gap -6 km
- **Hold back** [declines_mission]: (none)

## Rocket Man

The Rocket Man mission fails if Elon leaves the convoy before liftoff, or if the risky launch roll fails. Its achievement is earned by completing the mission.

### rocket_distress: A Message from Orbit
- **Answer the call**: Gap -4 km
- **Switch it off** [declines_mission]: (none)

### rocket_bunker: The Bunker
- **Pass his 'not a zombie' test** [payment]: Food -3, Scrap +8, Gap -6 km
- **Cut the door open** [payment]: Scrap -2, Fuel -2, Gap -4 km
- **Not now** [declines_mission]: (none)

### rocket_boarding: Elon Aboard
- **Take Elon and his engineers aboard** [payment] [ignores_distrust] [requires: free_seats_at_least 4, special_absent elon_musk]: Special survivors: elon_musk (boards first), engineer_hargrove, engineer_sullivan, engineer_delaney, Fuel -5, Food -3, Gap -8 km
- **Take only Elon** [ignores_distrust] [requires: free_seats_at_least 1, special_absent elon_musk]: Special survivor: elon_musk, Fuel -2, Gap -5 km
- **Not yet** [declines_mission]: (none)

### rocket_loading: Who Rides the Rocket? (template, `dynamic: rocket_loading`)
Labels, texts and the survivors each load needs are rewritten by `event_manager.py` when the event opens (`ROCKET_LOADS`). Each load choice only sets a mission flag; no effects are applied here.
- **Elon alone (1 person)** [mission_flag: rocket_load_1]: (none)
- **Elon and his engineers (4 people)** [mission_flag: rocket_load_4]: (none)
- **Elon, his engineers and 4 more survivors (8 people)** [mission_flag: rocket_load_8]: (none)
- **Not yet** [declines_mission]: (none)

### rocket_launch_pad: The Launch Pad (template, `dynamic: rocket_launch`)
Costs, `rocket_load` effects (who lifts off, "lift" or "lost"), failure effects and chances are built by `event_manager.py` (`rocket_launch_event`, `ROCKET_ODDS`) for the load chosen in rocket_loading. The data only keeps the labels, the solo texts and the chance bonuses.
- **Do the checks properly** [payment] [rocket_route: careful]: costs scrap and fuel (built in code), then liftoff
- **Skip the tests and trust Elon (risky)** [rocket_route: risky] [success: base 55% in the data, replaced by `ROCKET_ODDS`; bonuses: survivors_at_least 15 +10%, scrap_at_least 15 +10%]:
  - Success: liftoff
  - Failure: the rocket explodes (the mission fails; with a bigger load everybody aboard except Elon is lost)
- **Not now** [declines_mission]: (none)

---

# 6. Priority event (`priority_event_data.py`, trigger: priority, weight 0)

Opened on the first journey of every run; never drawn.

### survivor_priority: Who Comes First?
- **Protect special survivors**: set_priority `special`
- **Protect children**: set_priority `children`
- **Protect adults**: set_priority `adults`

---

# 7. Evacuation events (`evacuation_event_data.py`, trigger: evacuation, weight 0)

Played in order: evac_gate, evac_quota (then evac_berths), evac_boarding. `requires` is not checked when opened.

### evac_gate: The Port Gate
- **Pay the garrison's entry toll** [payment]: Scrap -6, Food -4, Gap -4 km
- **Show them the ambulance** [requires: vehicle Ambulance]: Treat 2, Berths +3, Gap -4 km
- **Ram through the container wall**: Vehicle damage 15% (def), Injury +2 (def), Gap -4 km
- **Talk your way in**: Gap -8 km

### evac_quota: The Harbour Master's Quota (stage 1: no effects applied yet)
- **Pay with supplies**: method `resource`, next event evac_berths
- **Fight the horde for berths (pay with vehicle health)**: method `health`, next event evac_berths
- **Pay with vehicles**: method `vehicle`, next event evac_berths
- **Accept the quota**: (none)

### evac_berths: How Many Places? (stage 2, trigger: evacuation_stage)
Real choices are built by EventManager from `BERTH_PRICES` and the live numbers. The fallback choice is **Keep the places you have** (none). The event carries a hint: fuel and scrap buy time on the quay in the boarding event, so do not spend everything here. The price of each extra berth:

| Method | Cost per berth |
|---|---|
| `resource` | Food 1.5, Water 1.5, Scrap 1.0 (fractions rounded up over the whole purchase), Gap -2 km |
| `health` | Vehicle damage 4% to every vehicle (defense can soften it), Injury +1, Gap -4 km. The convoy must keep at least 5% health afterwards |
| `vehicle` | Each vehicle handed over frees 3 berths and costs Gap -4 km (the last vehicle is never given up) |

### evac_boarding: Loading Under Fire
- **Hold the gate with the convoy**: Vehicle damage 20% (def), Injury +4 (def), Gap +12 km
- **Burn fuel to lure them away** [payment]: Fuel -10, Gap +15 km
- **Barricade the quay with scrap** [payment]: Scrap -4, Gap +10 km
- **Run for the gangway**: Injury +2 (def), Gap -10 km

---

# 8. Special survivor events (`special_event_data.py`)

All have weight 0.2 and belong to the group SPECIAL_EVENTS_GROUP (locked until the achievement "The Long Road Again"). Each "requires" `special_absent` for the people it brings, plus free seats where noted. The helper-built events (`_standard`) are expanded here: choices 1 and 2 are marked [payment] automatically when they spend resources.

## The Walking Dead

### special_walking_dead: The Deputy Who Slept Through It (requires: free_seats_at_least 1; absent rick_grimes)
- **Take him aboard** [payment]: Food -1, Water -1, Special survivor: rick_grimes
- **Search the hospital behind the chained door**: Scrap +4, Food +3, Injury +4 (def), Gap -8 km
- **Drive on**: (none)

### special_twd_daryl: The Man With the Crossbow (requires: absent daryl_dixon; no seat requirement)
- **Offer him a place in the convoy**: Food +2, Vehicle gain: Motorcycle (health 0.9) with special survivor daryl_dixon. If a Motorcycle is already owned, only Daryl joins (in a free seat).
- **Trade scrap for his snares and a haunch of venison** [payment]: Scrap -2, Food +4
- **Leave him to his deer**: (none)

### special_twd_michonne: The Katana (requires: free_seats_at_least 1; absent michonne_hawthorne)
- **Offer her a seat** [payment]: Food -1, Special survivor: michonne_hawthorne
- **Let her clear the road ahead**: Gap +8 km, Injury +1 (def)
- **Wave and drive on**: (none)

### special_twd_carol: The Quiet Kitchen (requires: free_seats_at_least 1; absent carol_peletier)
- **Take her aboard** [payment]: Food -1, Special survivor: carol_peletier
- **Share a meal and rest** [payment]: Water -1, Treat 2, Gap -6 km
- **Thank her and drive on**: (none)

### special_twd_glenn: The Delivery (requires: free_seats_at_least 1; absent glenn_rhee)
- **Take him aboard** [payment]: Food -1, Special survivor: glenn_rhee
- **Send him ahead to scavenge**: Scrap +4, Food +2, Gap -6 km, Injury +1 (def)
- **Drive on**: (none)

### special_twd_negan: The Toll (requires: free_seats_at_least 1; absent negan_smith)
- **Offer him a place in the convoy**: Special survivor: negan_smith
- **Pay his toll** [payment]: Scrap -3, Gap +6 km
- **Back away and find another road**: (none)

### special_twd_greene_farm: The Vet's Barn (requires: free_seats_at_least 3; absent hershel_greene, maggie_greene, carl_grimes)
- **Take all three aboard** [payment]: Food -3, Water -1, Treat 2, Special survivors: hershel_greene, maggie_greene, carl_grimes
- **Trade scrap for his medicine** [payment]: Scrap -2, Treat 3
- **Wish them well**: (none)

## The Walking Dead (Telltale)

### special_telltale_lee: The Girl in the Treehouse (requires: free_seats_at_least 2; absent lee_everett, clementine)
- **Take them both aboard** [payment]: Food -1, Water -1, Special survivors: lee_everett, clementine
- **Search the wrecked cruiser**: Scrap +3, Injury +1 (def), Gap -6 km
- **Drive on**: (none)

### special_telltale_kenny: Down by the Docks (requires: absent kenny_fisher, katjaa_fisher, duck_fisher; no seat requirement)
- **Take the whole Fisher family aboard** [payment]: Food -2, Water -1, Treat 1, Vehicle gain: Station Wagon (health 0.7) with special survivors kenny_fisher, katjaa_fisher, duck_fisher. If a Station Wagon is already owned, only the people join.
- **Pay Katjaa to patch up your wounded** [payment]: Food -1, Treat 2
- **Drive on**: (none)

### special_telltale_motor_inn: The Camper (requires: free_seats_at_least 3; absent larry_caul, lilly_caul, ben_paul)
- **Take all three aboard** [payment]: Food -3, Special survivors: larry_caul, lilly_caul, ben_paul
- **Trade scrap for what is in their cooler** [payment]: Scrap -2, Food +4
- **Drive on**: (none)

## The Last of Us

### special_last_of_us: The Cargo (requires: free_seats_at_least 2; absent joel_miller, ellie_williams)
- **Offer them a ride west** [payment]: Food -2, Water -2, Special survivors: joel_miller, ellie_williams
- **Trade supplies for his route knowledge** [payment]: Food -2, Shorten 1 day
- **Tell them to keep walking**: (none)

### special_last_of_us_sarah: Midnight (requires: free_seats_at_least 1; absent sarah_miller)
- **Take her aboard** [payment]: Food -1, Special survivor: sarah_miller
- **Search the neighbourhood with her**: Scrap +2, Food +2, Gap -6 km, Injury +1 (def)
- **Leave her at the streetlight**: (none)

## Resident Evil

### special_resident_evil: Looking for Chris (requires: absent claire_redfield; no seat requirement)
- **Talk her out of it and take her with you** [payment]: Food -1, Vehicle gain: Motorcycle (health 0.9) with special survivor claire_redfield. If a Motorcycle is already owned, only Claire joins (in a free seat).
- **Trade scrap for her hand-drawn map of the roadblocks** [payment]: Scrap -2, Shorten 1 day
- **Wish her luck**: (none)

### special_re_leon_ashley: The Detail (requires: free_seats_at_least 2; absent leon_kennedy, ashley_graham)
- **Take them both aboard** [payment]: Food -2, Water -1, Special survivors: leon_kennedy, ashley_graham
- **Trade scrap for his intel on the road** [payment]: Scrap -2, Gap +10 km
- **Wish them luck**: (none)

### special_re_jill_carlos: The Last Escape (requires: free_seats_at_least 2; absent jill_valentine, carlos_oliveira)
- **Pull them in** [payment]: Food -2, Special survivors: jill_valentine, carlos_oliveira
- **Cover them while they clear the street**: Scrap +4, Food +2, Gap -8 km, Injury +2 (def)
- **Drive on**: (none)

### special_re_chris_rebecca: Down From the Mountain (requires: free_seats_at_least 2; absent chris_redfield, rebecca_chambers)
- **Take them both aboard** [payment]: Food -1, Water -1, Treat 2, Special survivors: chris_redfield, rebecca_chambers
- **Pay the medic for supplies** [payment]: Food -1, Treat 3
- **Drive on**: (none)

### special_re_ada: The Woman in Red (requires: free_seats_at_least 1; absent ada_wong)
- **Offer her a seat** [payment]: Food -1, Special survivor: ada_wong
- **Pay her for a map of the next checkpoint** [payment]: Scrap -2, Shorten 1 day
- **Decline politely**: (none)

### special_re_grace: The Case Files (requires: free_seats_at_least 2; absent grace_ashcroft, sherry_birkin)
- **Take them both aboard** [payment]: Food -2, Special survivors: grace_ashcroft, sherry_birkin
- **Trade scrap for her case notes** [payment]: Scrap -2, Gap +6 km
- **Drive on**: (none)

## Zombieland

### special_zombieland: The Last Snack Cake (requires: absent tallahassee, columbus; no seat requirement)
- **Share food and offer them a ride** [payment]: Food -3, Vehicle gain: Utility SUV (health 0.8) with special survivors tallahassee, columbus. If a Utility SUV is already owned, only the people join.
- **Help them ransack the supermarket**: Food +4, Injury +1 (def), Gap -8 km
- **Move on**: (none)

### special_zombieland_sisters: The Con (requires: free_seats_at_least 2; absent wichita, little_rock)
- **Take them both aboard** [payment]: Food -2, Special survivors: wichita, little_rock
- **Call their bluff and take what they stole**: Food +3, Scrap +2, Injury +1 (def)
- **Drive on**: (none)

## Dead Rising

### special_dead_rising: Seventy-Two Hours (requires: free_seats_at_least 1; absent frank_west)
- **Pick him up** [payment]: Food -1, Special survivor: frank_west
- **Raid the mall with him**: Scrap +5, Food +4, Injury +2 (def), Gap -10 km
- **Leave him to his story**: (none)

### special_dead_rising_chuck: The Medicine Run (requires: free_seats_at_least 2; absent chuck_greene, katey_greene, annie_greene)
- **Take them both aboard** [payment]: Food -2, Water -1, Special survivors: chuck_greene, katey_greene
- **Trade food for his scavenged parts** [payment]: Food -1, Scrap +2
- **Drive on**: (none)

### special_dead_rising_3: The Road Out (requires: free_seats_at_least 4; absent nick_ramos, rhonda_kreske, dick_baker, annie_greene, katey_greene)
- **Take all four aboard** [payment]: Food -4, Water -2, Special survivors: nick_ramos, rhonda_kreske, dick_baker, annie_greene
- **Trade food for their mechanical supplies** [payment]: Food -2, Scrap +4
- **Drive on**: (none)

## World War Z

### special_world_war_z: Gridlock (requires: absent gerry_lane, karin_lane, rachel_lane, constance_lane; no seat requirement)
- **Bring the whole Lane family aboard** [payment]: Food -2, Water -2, Gap +10 km, Vehicle gain: Station Wagon (health 0.8) with special survivors gerry_lane, karin_lane, rachel_lane, constance_lane. If a Station Wagon is already owned, only the people join.
- **Take only Gerry; his family is evacuated by air** [requires: free_seats_at_least 1]: Gap +10 km, Special survivor: gerry_lane
- **Drive on**: (none)

### special_world_war_z_sean: The Satellite Phone (requires: free_seats_at_least 1; absent sean_collins)
- **Take him aboard** [payment]: Food -1, Special survivor: sean_collins
- **Trade scrap for his phone numbers** [payment]: Scrap -2, Gap +8 km
- **Drive on**: (none)

## Dying Light

### special_dying_light: The Night Is Coming (requires: free_seats_at_least 1; absent kyle_crane)
- **Take him aboard** [payment]: Food -1, Treat 2, Special survivor: kyle_crane
- **Trade scrap for a few vials** [payment]: Scrap -2, Treat 3
- **Drive on**: (none)

### special_dying_light_aldemirs: Rooftops (requires: free_seats_at_least 4; absent jade_aldemir, rahim_aldemir, allen_camden, amir_ghoreyshi)
- **Take them all aboard** [payment]: Food -4, Special survivors: jade_aldemir, rahim_aldemir, allen_camden, amir_ghoreyshi
- **Trade scrap for their rooftop route** [payment]: Scrap -2, Shorten 1 day
- **Drive on**: (none)

### special_dying_light_brecken_zere: The Tower Radio (requires: free_seats_at_least 2; absent harris_brecken, imran_zere)
- **Take them both aboard** [payment]: Food -2, Special survivors: harris_brecken, imran_zere
- **Trade scrap for their radio frequencies** [payment]: Scrap -2, Gap +8 km
- **Drive on**: (none)

## Warm Bodies

### special_warm_bodies: He Remembers (requires: free_seats_at_least 2; absent julie_grigio, romeo_grigio)
- **Take them both aboard** [payment]: Food -1, Special survivors: julie_grigio, romeo_grigio
- **Take only the girl**: Special survivor: julie_grigio
- **Drive on**: (none)

### special_warm_bodies_perry_nora: Beyond the Wall (requires: free_seats_at_least 3; absent perry_kelvin, nora_greene, colonel_grigio)
- **Take all three aboard** [payment]: Food -3, Special survivors: perry_kelvin, nora_greene, colonel_grigio
- **Trade for what is in their bag** [payment]: Food -1, Scrap +3
- **Drive on**: (none)

### special_warm_bodies_marcus: The Loosened Tie (requires: free_seats_at_least 1; absent marcus_corddry)
- **Take him aboard** [payment]: Food -1, Special survivor: marcus_corddry
- **Follow his shuffle to a quiet street**: Scrap +2, Food +2, Gap -5 km
- **Drive on**: (none)

## Others

### special_shaun_of_the_dead: A Nice Cold Pint (requires: free_seats_at_least 1; absent shaun_riley)
- **Offer him a lift**: Special survivor: shaun_riley
- **Stay for a pint** [payment]: Water -1, Treat 3, Gap -10 km
- **Drive on**: (none)

### special_i_am_legend: Noon Broadcast (requires: absent robert_neville, anna_legend, ethan_legend; no seat requirement)
- **Ask him to join the convoy** [payment] [requires: free_seats_at_least 1]: Food -1, Treat 2, Special survivor: robert_neville
- **Take him and the family sheltering in his cellar** [payment]: Food -2, Water -2, Treat 2, Vehicle gain: Civilian SUV (health 0.9) with special survivors robert_neville, anna_legend, ethan_legend. If a Civilian SUV is already owned, only the people join.
- **Let him treat your wounded and move on**: Treat 2, Gap -6 km

Not scripted yet: the two real-life special survivors (`donald_trump`, `elon_musk`). Both come only through mission events: `donald_trump` through `presidential_escort` (which also brings `agent_calloway` and `agent_whitaker` in its first choice), and `elon_musk` through `rocket_boarding` (which also brings his three engineers in its first choice).

---

# 9. Very rare vehicle events (`vehicle_event_data.py`, weight 0.3)

### rare_intact_vehicle: A Vehicle Left Behind (weight 0.3, requires: random_vehicle_slot)
- **Patch it up and add it to the convoy** [payment]: Scrap -6, Vehicle gain: random unowned type (health 0.7), Gap -12 km
- **Strip it for scrap**: Scrap +5, Gap -4 km
- **Leave it**: (none)

### rare_stranded_driver: A Driver's Last Gift (weight 0.3, requires: random_vehicle_slot)
- **Share supplies and take the keys** [payment]: Food -2, Water -2, Vehicle gain: random unowned type (default health 1.0), Gap -8 km
- **Wish them luck**: (none)

### rare_beyond_repair: Beyond Repair (weight 0.3, requires: vehicles_at_least 2, health_below 55)
- **Spend scrap to keep it running** [payment]: Scrap -10, Repair +25, Gap -8 km
- **Strip it and abandon it**: Vehicle loss, Scrap +3, Gap -4 km

### rare_warlord_toll: The Warlord's Toll (weight 0.3, requires: vehicles_at_least 3)
- **Hand over a vehicle**: Vehicle loss, Food +8, Water +8, Scrap +6, Fuel +6, Gap -8 km
- **Pay in supplies** [payment]: Food -6, Water -6, Scrap -6, Gap -8 km
- **Run the gauntlet**: Vehicle damage 12% (def), Injury +4 (def), Gap -12 km

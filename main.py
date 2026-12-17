"""THE LAST CONVOY — Prototype README
Version: 3.42

Development / versioning convention:
- For every update, increment the version number (e.g. 2.43 -> 2.44; the numbering went from 1.99 straight to 2.0).
- Keep this README-style summary at the top of main.py updated to reflect current capabilities.
- Add a brief version-history entry for the update; avoid changing gameplay unless requested.
- Keep this README concise: when it grows long, summarize capabilities and older version history
  a bit, while retaining the most important information. Do this on every update without being asked.
- Keep the version history at around 150 lines: recent entries stay detailed, and when it grows past that, condense the oldest
  entries into grouped ones (keep constants, behaviours and gotchas, drop file-by-file detail).
- Keep every line of this README at 150 characters or fewer. When wrapping an entry, break it at a sentence boundary where possible and avoid
  leaving a last line of only one or two words.

Current capabilities:
- Pygame survival prototype: drive a convoy along a branching highway map to the Pacific Coast. Flow: title screen
  (big PLAY and LOAD GAME, a small MENU button in the top right corner), lore screen (CONTINUE), background screen (CONTINUE),
  difficulty screen (START GAME). Reaching the coast starts the Pacific evacuation (below); escaping aboard the ship wins.
  The ending screen (win or loss) shows the reason, days survived, survivors left, stops visited, vehicles lost, distance and difficulty.
- Resizable window (min 640 x 480): every screen and popup is laid out in real window pixels (layout/ package); fonts
  and rows scale with the window and the text-size setting (textscale.py). Mouse positions are raw window coordinates.
- Map screen: info panel under the map, or in a column beside it whenever that shows a bigger map (a wide, low
  window), whatever the text size (layout/map_layout.py). Map: one of five predefined layouts per run (data/map_data.LAYOUTS). All share Start,
  City 1-4 and the Pacific Coast on the main route; side cities 5-8, Riverside, Lakeside, the Mountain Pass and the bypass roads differ
  (Classic: Pass bypasses City 3).
  The Military Base (stop 11) is a dead end in every layout, holds the only military sites (Military Installation, Barracks, Motor Pool)
  and is the only place military vehicles can be recovered (Game.can_recover_type_here, convoy.is_military_vehicle). Every stop
  has 3-4 sites (33 site types, data/map_data.py). data/map_data._validate_geometry rejects layouts with crossing / touching roads. Stops lie on
  a 0-560 km line; travel time depends on road distance and the slowest vehicle; fuel use depends on road distance and the combined
  fuel_consumption of every vehicle (Game.trip_fuel, FUEL_USE_DIVISOR in config.py), and only travel uses fuel.
- Scenery: the convoy scene shows the city background (convoy_background_city.png) at the Starting Highway and on the trip to the next
  stop, then the highway one until the convoy is past the Mountain Pass, then the desert one (convoy_background_desert.png). The trip
  that ends at the Pacific Coast, and the coast itself, show convoy_background_coast.png. Every other stop whose axis km lies beyond
  the pass is desert (data/map_data.scenery_for, so it works on all five layouts); Game.scenery() follows the stop, and on other journeys
  switches to the destination's at half way.
  ui/convoy_scene.py BACKGROUNDS lists each scenery's file, art block, loop mode and road height.
- Pacific evacuation (design doc 2.3 / 19.2; game/evacuation.py, config.EVACUATION_ENABLED / EVAC_BASE_BERTHS): arriving at the coast no longer wins
  at once. Three scripted events ("trigger": "evacuation" in game/event_data/evacuation_event_data.py, opened by id in order) follow: The Port Gate,
  The Harbour Master's Quota (two stages: how to pay, then how many berths, see 2.39), Loading Under Fire. The ship has EVAC_BASE_BERTHS (16) places;
  choices can add berths (new "berths" effect, shown as "+N ship berths" and "Ship berths +N" in the result), cost supplies / vehicles / health, and
  move the horde gap as usual (no extra timer). Then the convoy boards: a horde at gap 0 attacks once, min(survivors, berths) survivors escape
  (Game.survivors becomes that number; Game.survivors_left_behind is the rest) and the ending says how many were left on the dock. Nobody aboard = the
  run is lost. EVACUATION_ENABLED = False restores the old instant win (handy for tests).
- Horde: gap = convoy position - horde position (westward widens, eastward narrows, the horde advances daily). Defense trims attack kills slightly
  (max 15%). Danger levels Distant / Approaching / Close / Overrun show on the HUD (in words next to HORDE), event log and background; at gap 0 the
  horde attacks daily (kills survivors, wrecks vehicles); routes that would let it catch up show red / orange, on the map and minimap.
- Weather (game/weather.py, ui/weather_ui.py; numbers in config.WEATHER): Clear, Cloudy, Rain, Heavy Rain, Fog, Snow, Storm, Blizzard,
  Sandstorm, Heatwave. It may change each travel day (by weight for the scenery) and only acts on the road: slower weather lengthens
  the trip by whole days (more food, water and horde advance; fuel is paid at departure and does not change), and the four worst kinds
  may also damage every vehicle. Effects are drawn on the convoy scene.
  Difficulty changes how LIKELY bad / severe weather is (config.DIFFICULTIES), never its speed penalty or damage.
  Side effects on the road (config.WEATHER "ambush_factor" / "survivors_per_water" / "injury_recovery"; Game.weather_ambush_factor /
  survivors_per_water / weather_injury_recovery_factor): Fog and Storm raise the daily ambush chance (x1.5 / x1.4), a Heatwave makes
  one water feed 3 survivors instead of 5, a Blizzard halves injury recovery. The log names the effect when the weather arrives.
- Road ambushes: chance per travel day and harm follow the difficulty (config.DIFFICULTIES "ambush" / "ambush_harm"): Easy fewer and milder,
  Hard more often and harsher (automatic ambush damage and injuries, and every loss of an ambush event choice; gains are unchanged).
- HUD: title / location / day on the left, then a 3 x 2 grid of cells, each a label over a bar: FUEL, CONVOY HP, HORDE
  (gap in km + danger state) and, below, CARGO (two cells wide: ONE bar shared by FOOD, WATER and SCRAP against the cargo
  capacity, with their numbers) and SURVIVORS (seats). The label size is chosen for the widest text, so it does not
  change while the numbers change. The title follows the text-size setting like every heading; the location and day
  keep their size (the location wraps to a second line before it shrinks, the title gives way first).
- Vehicles: 61 types (data/vehicle_data.VEHICLE_SPECS; start: pickup truck, passenger van, school bus); recover them at stops with a Truck Stop,
  Repair Depot or Military Installation, or abandon them. For an owned vehicle the vehicles screen's RECOVER VEHICLE button is UPGRADE VEHICLE: it
  opens the upgrade screen (rows: Up / Down or click; INSTALL UPGRADE; BACK / ESC), where scrap buys the upgrades that fit the vehicle
  (data/upgrade_data.py: armour, defense, engine, fuel, cargo, passenger, trailer; every vehicle can take the general ones, the bikes only bumper,
  engine, injectors, the extra tank and cargo racks), the table pages (PREVIOUS / NEXT, Left / Right, PgUp / PgDn, mouse wheel) when its rows do not
  fit. Upgrades can be installed at any stop (not on the road): at a stop with a Truck Stop, Repair Depot or Military Installation an install costs
  scrap only, elsewhere it also costs a day (Game.upgrade_takes_day); uninstalling is free. An upgrade changes the vehicle's stats at once (the
  vehicle table, the card and the convoy totals show them), stays installed, and is kept if the vehicle is abandoned and recovered later.
  Trailers (Utility, Flatbed, Travel; the Semi-Truck's own Cargo Trailer): a vehicle tows ONE, so the installed one must be uninstalled first;
  every vehicle but the three bikes can tow the three; they are drawn behind the vehicle with their own dust (ui/vehicle_rendering.get_rig_sprite;
  size factors: data/upgrade_data.TRAILER_SCENE_SIZE), the Semi's replaces its sprite (semi_truck_trailer.png).
  Convoy health is the sum of vehicle health; ambushes hit every vehicle; REPAIR restores 25% of max health; special abilities (design doc section 6;
  data/vehicle_data.VEHICLE_ABILITIES / ABILITY_INFO, numbers in config.py): Ambulance Medical Care, one military ability each (Humvee Reinforced
  Protection, Cargo Truck Supply Run, APC Troop Transport, Tank Armored Escort, Prototype Experimental Armor, Hearse Funeral Procession, Mobile
  Command Vehicle Tactical Command: fewer survivors lost in events), where every military vehicle but the Command Vehicle also adds a flat convoy
  defense bonus (Humvee +5, Cargo Truck +4, APC +8, Tank +10, Prototype +20; config.MILITARY_DEFENSE_BONUS), Tow Truck Recovery Support, and the
  construction vehicles (Bulldozer Plough Through, Wrecking Ball Truck Demolition, Excavator Dig and Shore, Crane Truck Heavy Lift: they soften or
  sweeten event choices marked "obstacle", i.e. blocked roads and damaged bridges;
  config.CONSTRUCTION_ABILITY_EFFECTS, effect_handler.obstacle_adjusted), shown on the vehicle card; each defense point cuts ambush damage by 1% (cap
  60%); defense can shrink event damage but never below 1%, so a damage event is never free. Vehicle sprites are drawn at whole-number scales
  (ui/common.whole_scale) so the pixel art keeps even pixels.
- CONVOY ORDER: while stopped, click a vehicle's name on the convoy screen to select it (click again to deselect); its [<] [>] arrows move it
  along the line and the i icon opens its details. Drag a name along the line to re-order it live; held at the scene's edge it turns the convoy a
  page (ESC cancels the drag; touch works too). Keyboard: Up / Down reach the vehicle select (between MENU / BACKGROUND and HISTORY), Left / Right
  highlight, ENTER selects, Left / Right move, I info, U upgrades, ESC steps back
- SCAVENGE: pick a site in the popup, confirm with SCAVENGE (also at single-site stops, which show the minimap too); a search takes a day
  and ends in a result popup; survivors can be found, and sometimes an abandoned vehicle that fits the site (the player chooses whether
  to take it). Cargo capacity limits food, water and scrap combined; fuel and passengers have their own capacities.
- Backgrounds (design doc section 21; numbers in data/background_data.py, rules in game/background_rules.py): Military: military vehicles cost 1 scrap
  less to recover and to upgrade (Game.upgrade_price, shown on the upgrade screen) and heal 40% more per REPAIR, and the whole convoy travels 10%
  faster (any vehicles); Police: every event choice costs half the horde-gap time (all events, no flag needed);
  Government: a scavenge search may yield extra supplies; Corporate: REPAIR and recovery cost 1 scrap less; Civilian: every other REPAIR gives 1 scrap
  back; Criminal: stashes at Truck Stops / Depots / Garages / Warehouses / Hardware Stores, but fewer people join (scavenging and event rescues) and
  "settlement" events are sometimes skipped. Event data: "settlement" flag and a "background" requirement. Every background has three background-only
  travel events of its own (game/event_data/background_event_data.py, 18 in all).
- Survival: daily use is 1 food per 5 survivors and 1 water per 5 (rounded up). Each vehicle needs an adult driver; with more vehicles than adults a
  forced "ABANDON A VEHICLE" popup pauses the day / journey and the player ticks every vehicle to give up in that one popup (the least valuable ones
  start ticked and are marked "*" / SUGGESTED; ABANDON works once exactly Game.abandon_need() are ticked; Game.interactive_abandon, set by
  main.setup(); headless play drops them at once). Survivor conditions (conditions.py): a day without enough food / water moves survivors fed ->
  hungry -> starving (hydrated -> thirsty -> dehydrated) and starving / dehydrated ones leave, several per day; on a day with enough supplies each
  hungry / thirsty survivor recovers one stage at most, by chance (config.NEED_RECOVER_RATES; thirst recovers faster with a Fire Engine's Water Tank),
  so recovery takes days.
  Horde attacks and events ("injury" effect) injure survivors: injured -> critical -> dies, slow recovery, faster with an ambulance.
- Travel events: each day on the road may bring a weighted random event (game/event_data/) offers 2-3 choices with declarative
  effects on resources, survivors, vehicle health or the horde gap; a result screen lists every change. A resource never
  goes below 0 and a loss takes only that resource. A choice marked "payment": True (a repair, rescue or trade the player
  pays for) is greyed out when the convoy cannot pay ("[need 3 scrap, have 1]"; if none is affordable all stay open); any
  other choice is a penalty ("[lose up to 12 water]"): always pickable, it takes what is available
  (effect_handler.is_payment / resource_costs / shortfalls / affordable_flags).
- Missions (game/mission_data.py, game/event_data/mission_event_data.py): multi-stage missions play one stage at a time, tied to dedicated mission
  events. Clear the Road: stage 1 The Machinery Yard (buy an Excavator for 20 scrap or a Bulldozer for 18, or go without), stage 2 A Wall of Wrecks
  (the Heavy Machinery event; owning those machines improves the roll).
- Journeys are paced (config.TRAVEL_*_DELAY): after TRAVEL the convoy screen shows a TRAVELLING... banner (destination, day
  x of y); one day passes per config.TRAVEL_DAY_DELAY (4 seconds), an event's result is followed by a longer pause, and only the MENU button (O / ESC)
  works until the convoy arrives; holding SPACE speeds it up. A looping engine sound plays while on the road
  (sound_manager.LOOP_SOUNDS, assets/sound_effects/engine.wav). Game.animate_travel is on only in the real game (setup()).
- Special survivor events (game/event_data/special_event_data.py): 33 very rare events (weight 0.2) across the eleven special series (The Walking
  Dead, its Telltale game, The Last of Us, Resident Evil, Shaun of the Dead, Zombieland, Dead Rising, World War Z, Dying Light, Warm Bodies, I Am
  Legend), built on their plots; a choice can bring special survivors aboard (fixed name, gender and age; never two copies at once).
  They also turn up while scavenging (3.42): a few sites have a small chance of opening a fitting event after the search (SPECIAL_SITE_EVENTS).
- Event history: the whole RECENT EVENTS bar is a button with a "HISTORY [H]" tag (also H on any run screen) opening
  the EVENT HISTORY screen: every message of the run, newest first, under "Day 8 - <place>" headers (history_log.py;
  Game.history), scrolled with the wheel, PgUp / PgDn / Home / End, Up / Down or NEWER / OLDER; BACK / H / ESC return.
- Your background: a square icon button in the HUD (the background's own icon) opens YOUR BACKGROUND, the read-only version of the background screen
  (name, blurb, starting vehicles, ability, trait, playstyle) from any screen of a run; BACK / B / ESC / the icon again return to where it was opened
  from, no time passes (Game.open_background_info; layout.backgrounds_layout.background_info_layout,
  ui.background_screen.draw_background_info_screen). The icon sits between the title block and the stat cells, as tall as the HUD (trimmed by a few
  pixels if that keeps the labels their size, never below 75% of the HUD height), when the stat labels keep their size (the cells all shorten
  equally); otherwise it is a smaller square UNDER MENU, and with no room at all there is no button (B still works) (layout.hud_layout.hud_layout).
  Hovering it shows "BACKGROUND" under it.
- Screens: convoy, vehicle table (paged), map, survivors and missions (paged), pause menu (SETTINGS, INSTRUCTIONS, SAVE / LOAD, MUTE MUSIC, then
  CREDITS (only in the menu opened from the title screen) or RESTART GAME and TITLE SCREEN (during a run), QUIT GAME), difficulty (Easy / Normal /
  Hard; opened from the settings, and as the last step before a new run: background -> difficulty -> START GAME), settings (three sections: DISPLAY &
  SOUNDS - music volume and sound-effect volume - / +, TEXT SIZE (Small / Normal / Large / Extra large / Auto), FULLSCREEN;
  GAMEPLAY & CONTROLS - DIFFICULTY; ACCESSIBILITY - HIGH CONTRAST,
  COLOUR-BLIND PALETTE, REDUCE MOTION; the hover popups on TEXT SIZE and DIFFICULTY ("Click to change") exist but are switched off by
  screens.SHOW_SETTINGS_HOVER_HINTS = False; the accessibility options, fullscreen, text size, both volumes and music mute are saved in settings.json
  and restored at start-up), credits (licence / source lines are links; paged, nothing is dropped), instructions. RESTART GAME, TITLE SCREEN and QUIT
  GAME ask "Are you sure? Progress will not be saved." in a popup first; a confirmed RESTART GAME starts a fresh run on the lore screen
  (Game.restart_to_lore); CONTINUE (lore), CONTINUE (background) then START GAME (difficulty screen) begin it.
  SANDBOX: ON / OFF (difficulty screen) gives infinite fuel, food, water and scrap, everything else stays normal.
  MUTE MUSIC / UNMUTE MUSIC mutes the music; the choice is saved and restored at start-up.
- Save / load (savegame.py, includes the weather): 3 slots (slot1..3.json beside settings.json: temporary folder for now,
  settings_store.USE_TEMP_FOLDER; written atomically, checked before loading); SAVE / LOAD page in the pause menu and LOAD GAME on the title screen;
  overwriting, loading over a run and DELETE ask CONFIRM. Not saveable while an event, a result or a choice waits, except a scavenged vehicle's
  VEHICLE FOUND offer: it is saved and asked again after loading.
- Achievements (design doc 20.5; data/achievement_data.py, achievements.py): 25 achievements (4 of them secret: One Last Laugh, Presidential
  Protection, Field Study) are completed through hooks in the rules (arrival, victory, defeat, resolved events, missions, recovering vehicles,
  visited screens, START GAME) and saved in achievements.json beside settings.json, so they survive RESTART GAME, TITLE SCREEN, loading and
  quitting (like settings.json, the folder is temporary while settings_store.USE_TEMP_FOLDER is True). Nothing is earned in SANDBOX MODE
  (config.ACHIEVEMENTS_IN_SANDBOX). Unlocks are logged ("Achievement unlocked: ..."). REWARDS ARE REAL: 23 achievements unlock one or more
  bonus vehicles (data/achievement_data "unlocks_vehicle", data/vehicle_data.BONUS_VEHICLES; AchievementTracker.unlocked_vehicles, listed on the
  vehicles screen only once unlocked) and The Long Road Again unlocks the special survivor events ("unlocks_events",
  AchievementTracker.unlocked_event_groups, effect_handler.event_available); sandbox mode lists every bonus vehicle and allows every event group
  anyway. No achievement is a placeholder any more (the "placeholder" flag still exists for future COMING SOON entries).
  ACHIEVEMENTS in the pause menu (also from the title screen's menu) opens the paged achievements screen: a card per achievement with status /
  progress, description (wrapped; the card grows taller for a long one), reward text and the date earned;
  secret ones show "???" until completed (layout/achievements_layout.py, ui/achievements_screen.py; BACK / ESC return to the menu).
  RESET (bottom left) opens a YES / NO popup; YES erases all achievements and counters (Game.reset_achievements).
- Accessibility: high contrast and an Okabe-Ito colour-blind palette (theme.set_accessibility), with extra words / a selection ring where
  colour alone carried meaning. REDUCE MOTION (theme.ACCESS["reduce_motion"], saved in settings.json with the other two): the convoy scene
  stands still: no scrolling background or zombies, no vehicle bounce, dust or turning wheels (ui/convoy_scene.animation_time is frozen at 0),
  the weather is one still picture with no lightning, the TRAVELLING dots do not cycle and the convoy slide jumps instead of easing.
  Its ON / OFF button is the last row of the settings screen.
- Browser build (pygbag / pygame-ce, GitHub Pages): main() is async and yields once per frame; platform_web.py holds IS_WEB and browser
  localStorage (settings and saves persist there); no QUIT GAME on the web; .mp3 music / sounds are played as .ogg (tools/convert_audio.py).
  Touch (app/touch.py): a tap is a click (held back until the finger lifts); a swipe becomes mouse-wheel scrolling / page turning, so it never
  presses a button; a long press while travelling fast-forwards (like SPACE). HOSTING.md explains the .github/workflows/pages.yml deployment.
  Closing the tab: the browser's "Leave site?" dialog freezes the page and made the music crackle, so the audio is suspended while it is
  open and resumed if the player stays (platform_web.install_leave_guard, called by setup()).
- Loading screen: after START GAME or loading a save, LOADING GAME (progress bar) shows while the run's sounds load (ui/loading_screen.py).
- Pixel-art PNG assets in assets/; hand cursor over every enabled button, map stop and vehicle-table row;
  headless tests (test_convoy.py, test_layouts.py).
- Pixel-art UI: panels, buttons, bars and focus rings are square with stepped corners, a dark outline and a bevel
  (widgets.draw_panel / draw_frame, PIX = 2 px); text is drawn without smoothing (theme.PIXEL_TEXT) and uses
  assets/fonts/pixel.ttf when that file exists. The background zombies stand on the looping background and scroll with it.
- Spinning wheels (ui/wheels_ui.py, config.WHEELS_ANIMATED / WHEEL_SPIN_REVS_PER_SECOND / WHEEL_STEPS_PER_REV): the Pickup Truck's two tyres
  (assets/vehicles/wheels/) turn in the convoy scene and on the title screen, jumping between WHEEL_STEPS_PER_REV positions per revolution
  (a frame-by-frame look), on the road animation clock (they stop when paused and speed up with SPACE). Other vehicles: add an entry to
  wheels.VEHICLE_WHEELS. Other screens use the plain PNG.
- The game/ package (rules) and config.py (balance constants) import no pygame code. Game(music=None, sound=None) builds the real
  audio managers (and reads settings.json) only when none are passed in; tests use Game(music=NullAudio(), sound=NullAudio()).

Controls (fully playable by keyboard; the mouse works everywhere):
- Tab / Shift+Tab (and the arrows where they have no other job) move the yellow focus outline; ENTER / SPACE press
  the focused button; ESC goes back one level; O or the MENU button opens the pause menu (it also opens by itself when the window loses
  focus or is minimized, headed PAUSED during a run); F11 toggles fullscreen (desktop-size, no video-mode change);
  ABANDON needs a second press; RESTART GAME, TITLE SCREEN and QUIT GAME open the confirmation popup (Y = yes, N / ESC = no;
  the focus starts on NO). Credits: Tab / ENTER open the links, PgUp / PgDn or the PREVIOUS / NEXT buttons turn the pages.
- Convoy: S scavenge, R repair, M map, V vehicles, P survivors, J missions, H event history; Up / Down move the focus above / below,
  Left / Right to the previous / next button. Map: Left / Right pick a destination.
  Vehicles and the upgrade screen: Up / Down pick a row (rows click when picked by mouse or keys); Left / Right, PgUp / PgDn
  (Home / End: first / last) or the mouse wheel flip the table's pages. Lists: Left / Right flip pages. Instructions: Up / Down turn pages
  (Left / Right move the focus), PgUp / PgDn / Home / End scroll. Credits: PgUp / PgDn / Home / End turn pages. The mouse wheel turns the
  pages of the instructions (scrolling a too-tall page first) and the credits.
- Events: 1-4, or Tab / arrows + ENTER; the result is dismissed with ENTER / SPACE / ESC. SCAVENGE popup: 1-9 / ENTER
  pick a site, ENTER again searches. ABANDON A VEHICLE popup: 1-9 tick / untick, Tab / arrows + SPACE too, ENTER on ABANDON confirms (no cancel).
  Ending: Tab / Left / Right + ENTER; ESC goes to the title screen.

Project files:
- main.py: window (setup()), mouse handling and main loop (run this file;
  importing it opens nothing).   app/keys.py: keyboard play.   config.py: balance constants, difficulties.
- game/: the gameplay rules (`from game import Game, Vehicle, recovery_cost`); Game is assembled from mixins: state.py (reset, log, history),
  navigation.py (screens, menus, popups), audio.py, horde.py, survival.py (difficulty, days, defeat), conditions.py (hunger, thirst, injury),
  convoy.py (totals, cargo, drivers, vehicle actions), travel.py, evacuation.py (the final evacuation), scavenge.py (sites, yields); vehicle.py
  (Vehicle), null_audio.py (silent audio for tests).
- music_manager.py / sound_manager.py: background music and button-click sound effects (assets/music, assets/sound_effects). Which click plays for
  which button is the editable list sound_manager.BUTTON_CLICK_SOUNDS (file -> button labels). Zombie sounds (assets/sound_effects/zombie_sounds):
  random clips in layers (set_zombies) and the horde recording's three sections murmur / build / roar (HORDE_SECTIONS, set_horde).
  sound_manager.EVENT_SOUNDS (event id -> cue, or a list of cues that play together) picks which events play a sound while their popup is open
  (set_event_sound, called every frame by main()); the sound plays for EVENT_SOUND_SECONDS only, then the looping sounds fade out over
  EVENT_SOUND_FADE_MS (one-shots play to their end) and the popup stays silent. A cue is ("horde", section), ("zombies", layers) or ("sfx", name): a
  one-shot effect of EVENT_SFX (assets/sound_effects, set_event_sfx), e.g. the car engine start of the breakdown events. check_sounds.py: a small
  window to listen to them: cycle through the events and hear each popup sound (open it, put the pause menu over it, make a choice), or play the raw
  zombie clips / horde sections (runs from the project folder or from tools/).
- theme.py: colours and fonts.   textscale.py: text-size setting and scale factor k.   settings_store.py: settings.json.
  layout_sizes.py: every size constant of the layouts: text size per element (ROLES / ELEMENTS), line and section gaps (GAPS), and the
  smallest / largest sizes of rows, cards, buttons, popups and icons (SIZES). 
  data/achievement_data.py / achievements.py: achievements (achievements.json; screen: layout/achievements_layout.py, ui/achievements_screen.py).
  widgets.py: Button, text fitting / wrapping helpers.
- layout/: window-pixel geometry of every screen and popup (import from `layout`; layout/hud_layout.py is the HUD grid).
  ui/: drawing only (import from `ui`; ui/hud_ui.py draws the HUD, ui/credits_screen.py, ui/confirm_popup.py, ui/abandon_popup.py and
  ui/travel_banner.py the credits screen, the confirmation popup and the "which vehicle to abandon?" popup).
  app/buttons.py: builds each screen's buttons.   app/cursor.py: the hand / arrow mouse cursor (update_mouse_cursor, clickable_under_mouse).
  paging.py: survivors / missions lists, clamp_pages, upgrade_page (the upgrade table's page). credits_items.py: where the credits lines (and links)
  go, page by page (the open page is kept there).
- data/map_data.py: stops, roads, pathfinding.   data/vehicle_data.py: specs and recovery costs.   data/upgrade_data.py: the
  upgrade catalogue (costs, effects, looks).
  data/upgrade_overlays.py: where upgrade pictures (armour plates) go on each vehicle's PNG.
  pixel_art.py: pixelate / whole_scale / cover_scale.   vehicle_rendering.py: loads the vehicle sprites (it stays outside ui/:
  it loads assets, it does not draw).   Map and minimap drawing is ui/map_system.py.
- game/event_manager.py / game/effect_handler.py: event selection and effects.   game/background_rules.py: player background rules.
  game/history_log.py: the event history (grouping, scroll clamp; layout/history_layout.py and ui/history_screen.py are its screen).
  data/instructions_data.py,  data/story_data.py, data/credits_data.py: text content (edit there).
- game/event_data/ (the events, data only; __init__.py merges every list into EVENTS and holds the event format, the effect types and the quick
  reference of every event; `from game.event_data import EVENTS, BERTH_PRICES`):
  regular_event_data.py: ordinary travel events, incl. the situational ones (low fuel / water, close horde, plenty of scrap).
  ambush_event_data.py: road-ambush events ("trigger": "ambush"; highway_ambush, ambush_raiders, ambush_swarm).
  vehicle_event_data.py: events that need a vehicle or give you one (ambulance, tow truck, families with a vehicle, the rare_ vehicle events).
  background_event_data.py: three events for each player background (18 in all; "requires" a "background").
  mission_event_data.py: the dedicated events of the multi-stage missions ("trigger": "mission"; opened by MissionManager).
  evacuation_event_data.py: the scripted Pacific evacuation events ("trigger": "evacuation") and BERTH_PRICES.
  priority_event_data.py: the first event of every run ("trigger": "priority"; the player picks the survivor priority mode).
  special_event_data.py: the rare special survivor events (weight 0.2, locked until The Long Road Again) and uncovered_special_survivors().
- ui/convoy_scene.py: the convoy scene's backdrop: the animation clock (animation_time), the sceneries and scrolling background,
  vehicle bounce and wheel dust, and the zombies.   ui/convoy_ui.py draws the rest of the convoy screen (vehicles, scroll, labels,
  events box, info panel, lower panel); the clock, background and zombies are imported from convoy_scene.py.
- ui/wheels_ui.py: the spinning wheels of the convoy scene (tyre PNGs in assets/vehicles/wheels, VEHICLE_WHEELS table).
- game/weather.py: the weather rules (WeatherMixin, next_weather).   ui/weather_ui.py: the weather effects on the convoy
  scene.   test_weather.py: weather tests.
- ui/warmup_ui.py: the convoy picture warm-up (WarmupQueue, warm_convoy);
  wheels.warm_wheels builds the wheel pictures ahead of time.   test_warmup.py: its tests.
- app/audio_sync.py: AudioSync (per-frame sound and music upkeep: engine loop, preloading, ducking, event sounds; not game/audio.py).
- ui/loading_screen.py: the loading screen (draw_loading).   app/loading.py: Loading (its state and timing; main.py calls run_began / step).
- ui/site_map.py: the minimap of the SCAVENGE popup (draw_site_map; data/map_data.SITE_STYLE places each site's block by type): the city,
  roads, river, lakes and the dispatch to the sprites.   ui/site_sprites/: one drawing function per look, each registered with
  @register_look (registry_sprites.py; civic_sprites.py, retail_sprites.py, roadside_sprites.py, industrial_sprites.py, military_sprites.py, 
  rural_sprites.py, highway_sprites.py; common_sprites.py holds the helpers they share, palette.py the colours they share exactly).
  data/map_data.SPRITE_LOOKS must list the same looks: ui/site_map._check_looks checks it at start-up.
- platform_web.py: IS_WEB, localStorage storage, viewport_size, fullscreen, open_url and the leave-site audio guard for the browser build.
- app/window.py: window creation helpers, DPI awareness, fullscreen and windowed-mode management.
- app/_draw.py: popup selection, popup button construction and popup drawing coordination.
- app/popup_input.py: input of the modal popups (abandon, confirm, result, event); main.py calls popup_input.handle(...).
- app/clicks.py: mouse and touch input (click, wheel, convoy pan and drag); hit_test says what non-button thing is under the pointer,
  shared with app/cursor.py.
- app/rendering.py: screen drawing coordination; actual drawing remains in ui/.
- app/focus.py: Focus (held keys, away, minimized): key-repeat filtering, F11, pause and music off when the window loses focus or is
  minimized (main.py calls focus.handle(event, game) per event and reads focus.away / focus.minimized).
- game/ (more): game/core.py (Game class assembly), game/mission_data.py: destination missions (their events: game/event_data/mission_event_data.py).
  game/mission_handler.py / game/mission_manager.py: mission rules, selection and progress.   game/survivor_data.py /
  game/survivor_generator.py / game/survivor_manager.py / game/survivor_priority.py: survivor data, generation,
  roster handling and the loss priority mode.
- layout/ (more): layout/frame_layout.py, layout/geometry_layout.py, layout/lists_layout.py, layout/menus_layout.py, layout/title_layout.py: shared
  frame and geometry helpers, list pages, menus and the title screen.
- ui/ (more): ui/common.py, ui/instructions_screen.py, ui/list_screens.py, ui/screens.py, ui/sites_popup.py, ui/upgrade_screen.py,
  ui/vehicles_screen.py: shared drawing helpers, the instructions screen, list pages, screen dispatch, scavenge sites, and the upgrade
  and vehicle screens.
- savegame.py: save slots (JSON files, validation, load).   test_savegame.py: save / load tests.   test_achievements.py: achievement tests.
  test_special_scavenge.py: special events found while scavenging.
- test_convoy.py: game tests.   test_backgrounds.py: background ability tests.   test_effects.py / test_history.py: event-effect and
  history logic tests.   test_event_data.py: EVENTS are valid (effect_handler.check_events).   test_missions.py: every destination
  mission is reachable on every map layout.
  test_headless_game.py: game/ runs without pygame, a display or settings.json.   test_layouts.py: headless layout
  tests (no overlaps at 640x480 ... 2560x1440).
  ui/background_icons.py: loads the background icons (assets/icons).   assets/: vehicles, backgrounds, zombies, icons PNGs.
- tools/ (developer scripts, not part of the game; run from the project folder):
  tools/simulate_balance.py: headless balance simulation: a simple bot plays whole runs per difficulty x background x map layout and reports win rate,
  run length and causes of loss (options --runs, --jobs, --difficulty, --background, --layout, --risk, --csv; its docstring explains every column).
  tools/check_vehicle_text.py [card_text_width_px]: lists vehicle role / ability texts too long for the 16 px preview card (vehicles screen).
  tools/convert_audio.py: converts every .mp3 under assets/ to .ogg for the browser build (needs ffmpeg on the PATH).
  tools/split_horde.py [source.ogg output_folder]: cuts crowd-of-zombies-groaning.ogg into horde_murmur / horde_build / horde_roar.ogg (the clips of
  sound_manager.HORDE_SECTIONS) with ffmpeg: SECTIONS = where each is cut, LEVELS = dB lift, the two steady ones are cross-faded so they loop cleanly.
  tools/measure.py <png>...: estimates the pixel block size of a background image (used to choose pixel_art.BACKGROUND_BLOCK).
  tools/dump_reference_heights.py: prints the _REFERENCE_HEIGHTS table for ui/vehicle_rendering.py, measured from the
  vehicle PNGs (paste it over the old table).
  tools/overlay_viewer.py [vehicle] [all|armor_plating|cargo_rack]: shows one vehicle with every upgrade picture at once (ALL UPGRADES, the default,
  read-only) or with one overlay's pieces (O cycles the views), redraws when data/upgrade_overlays.py is saved, and lets you drag / nudge / scale pieces
  and copy the layout (no game restart needed).
  tools/check_art_sizes.py: checks that vehicle_rendering.art_rig_size matches the pixelated sprite sizes (width exact, height at most one row
  more); needs pygame, builds every sprite once.
  tools/dump_widths.py [--check]: prints the _REFERENCE_WIDTHS table for ui/vehicle_rendering.py (sprite widths in art pixels, as get_vehicle_sprite
  returns them; paste it over the old table); --check lists every difference between the table and the PNGs instead (exit code 1 when there is one).

Setup: python -m pip install pygame | Run: python main.py | Test: python test_convoy.py

Version history (newest first; keep it around 150 lines: when it grows past that, condense the oldest entries into groups):
- 3.42: SPECIAL SURVIVORS WHILE SCAVENGING. A search of a site listed in game/event_data/special_event_data.SPECIAL_SITE_EVENTS (site key ->
        event ids: 17 sites, e.g. Hospital, Farm, Town, Police Station, Garage, Motel) has
        config.SPECIAL_SCAVENGE_CHANCE (3%) of opening one of that site's special events after the result popup is dismissed (scavenge.
        _find_special_event, dismiss_result_and_offer: the same moment a found vehicle is offered, and never both on one search). The existing
        events are reused, so the story, choices, seat checks and vehicle bundles are unchanged. Only events that can fire now are rolled
        (effect_handler.event_available: "The Long Road Again" or sandbox, free seats, special_absent, a pickable choice), and the event is
        checked again when it opens. Local Knowledge and Sightseers multiply the chance (up to 11.25% together); crew size and difficulty do
        not. Game.special_scavenging (set by main.setup(); off in headless play) and SPECIAL_SCAVENGE_ENABLED switch it on. The table's site
        keys are checked against map_data.SITES at import (scavenge.py) and its event ids in special_event_data.py. Gameplay otherwise unchanged.
- 3.41: ROCKET MAN LAUNCH PAD STOP. The launch pad is now a stop of its own: a secret 15th node (id 14, tag X, "Launch Pad", site "launch_pad"
        with a little fuel and scrap), a dead-end spur off City 4 only (map_data.PAD_ROAD, 40 km), drawn west of City 4 (each layout's "pad"
        position, checked by _validate_pad with the whole map). It is NOT in NODES until Elon is aboard: the Rocket Man stage "The Launch Pad" has
        "reveals": "launch_pad", and MissionManager._set_stage calls map_data.show_launch_pad() (changes NODES / ROAD_EDGES / ADJACENT in place and
        raises LAYOUT_VERSION); load_layout takes it away again. Saves: savegame.load_into shows it before _check_nodes when the saved stage reveals it.
        The stage now asks to "Reach the Launch Pad" (node_flag) instead of 2 journeys + City 4, and its two events carry "at_node_flag":
        MissionManager.pending_event_ids only opens them while game.position is the pad, also after a "Not yet". Other missions unchanged.
- 3.40: SHARED VEHICLES AND CAR COLOURS (small visual changes). Car colours: palette.py gained CAR_GREEN and CAR_GOLD; the garage, gas station, auto
        shop, scrapyard, warehouse containers and truck stop use CAR_RED, CAR_BLUE, CAR_GREEN and CAR_GOLD instead of their own near-miss reds, blues,
        greens and golds. common.py: _car (a car seen from above, nose up, with a windscreen and optionally a rear window) draws the cars of the auto
        shop, gas station and motel. military.py: _vehicle draws every parked truck, jeep and tank (motor pool and installation; nose down, or
        sideways in a short block): the installation's tanks get the round turret and hub, its trucks the centre line of the canvas, and the sideways
        tank is 2 px taller; the motor pool is unchanged. Police cars, garage cars and the scrapyard and repair car dots stay as they were. Gameplay
        unchanged.
- 3.39: MORE SHARED SPRITE CODE (drawing code only; every picture is unchanged). Parts that several sprites drew the same way became helpers.
        common.py: _pixel_text with one shared glyph table _GLYPHS (the FIRE, AUTO, diner and 24/7 lettering; FIRE keeps its own shorter-barred E as
        _FIRE_GLYPHS in civic.py), _roofed (walls plus an inset roof, 29 places), _body (a vehicle with a darker rim, 5) and _tarmac (13); civic.py:
        _helipad (the pads of the hospital, police station and fire station, replacing _helipad_mark); retail.py: _tree; industrial.py: _wheel. 25
        sprites unpack their rect with `x0, y0, w, h = rect`. Gameplay unchanged.
- 3.38: SITE SPRITE CLEAN-UP (drawing code only; nothing the game draws changes). _draw_military lost an rng variable that was never used.
        _draw_barracks raised a ValueError in blocks narrower than 39 px (its huts got too narrow for a camouflage blotch); it now skips a hut
        narrower than 7 px, so those blocks draw the lawn, path, fence, gate and jeep. The game never reached this: blocks under 50 x 35 px get the
        plain fallback instead of a sprite. Gameplay unchanged.
- 3.37: PALETTE YELLOW RENAMED (drawing code only; every picture is unchanged). ui/site_sprites/palette.py's YELLOW is now YELLOW_SAFETY, so it cannot
        be mistaken for theme.YELLOW (a different colour that follows the accessibility settings). Gameplay unchanged.
- 3.36: SITE SPRITE PALETTE NAMES (drawing code only; every picture is unchanged). palette.py went from 24 to 45 names: the 21 colours that the 3.35
        merges left repeated 4 or more times in ui/site_sprites/ (GRAVEL, STONE, TAN, CONCRETE, SILVER, STEEL_PALE, ROOF_GREY, CHARCOAL, TYRE, AMBER,
        TAUPE and so on, 113 uses) are now named, so a colour is edited in one place. Colours used 3 times or fewer stay literals (259 uses). Same
        rule as before: a value is named when it is used 4 or more times (the olive lawn, 3, is the one exception). Gameplay unchanged.
- 3.35: SITE SPRITE COLOUR MERGES (the one step of the site map refactor that changes a picture, slightly). 133 near-identical colours in
        ui/site_sprites/ (within dE 4, a difference you would hardly see) were merged into the colour they were nearest to: 352 distinct colours
        became 219 and 154 colour uses changed; a shade computed from a merged colour, such as _shade(c, 1.3), moves a little too (by up to dE 5). Two
        similar colours that one sprite function uses together were never merged (108 such pairs: deliberate contrast), the look accent colours were
        not touched, and the pool deck tile (206, 200, 186) was kept as it was. VEHICLE_RED left palette.py (RED_SIGN covers it). Shapes, positions
        and drawing order are unchanged. Gameplay unchanged.
- 3.32-3.34: SITE MAP REFACTOR (drawing code only; every picture unchanged). 3.32: each look with a sprite registers its drawing function with
        @register_look(look, accent) (context=True: it also takes rng and water_side; outline=False: it draws its own outline); _site_block dispatches
        through the registry and _ACCENT is built from it plus _PLAIN_ACCENT; data/map_data.SPRITE_LOOKS lists the sprite looks and _check_looks()
        raises at start-up if the two disagree or a look used by SITE_STYLE / SITE_FALLBACK has no accent colour. 3.33: the 29 sprites moved from
        ui/site_map.py into ui/site_sprites/ (civic, retail, roadside, industrial, military; common.py holds what they share, registry.py the
        registry, __init__.py imports every module); site_map.py keeps the generator, _site_look / _site_block, _ACCENT, _check_looks, draw_site_map
        and site_at. 3.34: common.py gained _scale, _outline, _ribs, _ribs_across and _ribbed_roof, civic.py _helipad_mark and military.py
        _olive_lawn; palette.py names the 25 RGB values that sprites use identically. To add a sprite: write the function in the module that fits (a
        new module must be imported in __init__.py), add @register_look, add the look to SPRITE_LOOKS and use it in SITE_STYLE. Gameplay unchanged.
- 3.31: SCAVENGE POPUP MINIMAP (layout + drawing; ui/site_map.py is new). The popup shows a top-down map of the stop's city above the site rows
        (roads, blocks, made from the stop's name and sites so it always looks the same). Each site gets a numbered block placed by type
        (data/map_data.SITE_STYLE, SITE_SPAN: airfield, town, military, farm = 2 blocks; the Open Highway and the Pass = a "row"). The selected
        site is outlined and the rest dimmed; clicking a block selects that site (app/clicks.site_under_pointer, ui/site_map.site_at). No site is
        chosen when the popup opens (game.selected_site is -1, SCAVENGE greyed out until a pick); single-site stops open it too. layout/
        popups_layout.site_popup_layout returns "map" (None below site.map_min_h: the old list). Scenery: STOP_SCENERY gives Lakeside a lake,
        Riverside a river with bridges, the Military Base a fenced base and the Mountain Pass a mountainside with no streets. Every site has a
        fallback look (SITE_FALLBACK: residential green, commercial blue, industrial orange, field) used when its sprite cannot be drawn or the
        block is under 50x35. New sites: Shopping Mall, Fire Station, Swimming Pool, Parking Garage (they have their own "look" sprites like
        every other site by now; see ui/site_sprites/ and the 3.32-3.34 entry for how to add one). Gameplay unchanged.
- 3.30: POPUP INPUT SPLIT (app/popup_input.py is new; popups.py stays selection, buttons and drawing).
        The mouse and key handling of the ABANDON A VEHICLE, confirmation, event result and event popups moved out of main.py's loop into
        popup_input.handle(); main.py has one `elif abandon_up or confirm_up or result_up or event_up:` branch. Such a popup still takes
        (and drops) every event, as before. Behaviour unchanged. Gameplay unchanged.
        AUDIO SYNC SPLIT (app/audio_sync.py is new; named so it is not mistaken for game/audio.py, the Game
        mixin). The engine loop, sound preloading, music ducking and the event / result popup sounds moved out of main.py's loop into
        app/audio_sync.AudioSync; main.py keeps `audio = AudioSync()`, `audio.update(game, focus.away)` once a frame and
        `audio.choose(choice)` where an event option is picked. The typing sound and the road animation speed stay in main.py. Behaviour
        unchanged. Gameplay unchanged.
        LOADING SPLIT (app/loading.py is new). The loading screen's state (active, began, total, the
        run-began detection) and its per-frame work (sound preload, progress bar, ending) moved out of main.py's loop into app/loading.Loading;
        main.py keeps `loading = Loading()`, `loading.run_began(game)`, and `loading.step(SCREEN, game)` while `loading.active`.
        Behaviour unchanged. Gameplay unchanged.
        FOCUS SPLIT (app/focus.py is new). The held-key set, the away / minimized flags, the key-repeat
        filter (REPEAT_KEYS), F11 and the focus-lost / minimized / restored handling moved out of main.py's loop into app/focus.Focus;
        main.py keeps one `focus = Focus()` and `if focus.handle(event, game): continue`, and reads focus.away / focus.minimized.
        Behaviour unchanged (the loading screen still ignores these events). Gameplay unchanged.
        CONVOY_UI SPLIT (code move only; ui/convoy_scene.py is new). The clock (animation_time, set_animation_paused / speed), the
        sceneries and background, the road animation (vehicle_bounce, draw_dust) and the zombies moved out of ui/convoy_ui.py (about 1300
        lines, now about 860) into ui/convoy_scene.py, which imports nothing from convoy_ui. convoy_ui.py does not re-export them: main.py,
        ui/__init__.py and ui/warmup_ui.py import the moved names from ui.convoy_scene. A test that patches a moved constant
        (BACKGROUND_SCROLL_SPEED, _ANIM) must patch ui.convoy_scene. Gameplay unchanged.
- 3.27-3.29: VEHICLES SCREEN LAYOUTS, RECENT EVENTS AND INSTRUCTIONS PAGING. VEHICLES SCREEN (3.29; layout/vehicles_layout.py, ui/vehicles_screen.py):
        from width / height 2.3 (SIZES "vehicles.ultra_min_aspect") the preview card starts level with the top of the CONVOY TOTALS box and the totals
        end at the table's right edge (layout key "card_ultra"); in a wide, short window (SIDE) the totals are a column at the far left and the card
        keeps the far right, rising to just under the title row. The table gets its room first (table_comfort_width(), about 1003 px at Normal text);
        narrow windows take room in this order: 1. the totals shorten (graded wordings, longest that fits, fuel keeps its USE and drops the amount),
        2. the card narrows to SIZES "vehicles.card_short_w" (250) with short stat labels (_CARD_STATS_SHORT), 3. only then the table's columns are
        cut (a heading shows the longest start of itself that fits; NOT OWNED becomes UNOWNED, then "-"; HP "123/140" becomes "123"); no card stat is
        ever dropped. RECENT EVENTS (3.28; ui/convoy_ui.py): draw_events always tries _wrapped_events (max_lines, gap), so a long newest message wraps
        onto the second line of the compact strip, centred, before falling back to the one-line cut with "...". INSTRUCTIONS (3.27;
        app/clicks.handle_scroll, ui/instructions_screen.py): the mouse wheel turns pages like the credits (Game.turn_instructions_page; a row taller
        than the body still scrolls first), and a section starts below the previous one on the same page (layout_sizes.GAPS["instructions.section"],
        24) only when all of it fits; pages are lists of segments (_page_spans, _layout_page). Gameplay unchanged.
- 3.21-3.26: AUTO TEXT SIZE, INSTRUCTIONS AND LIST FIXES. AUTO TEXT SIZE (3.21): the TEXT SIZE button cycles SMALL, NORMAL, LARGE, EXTRA LARGE, AUTO
        (the default); AUTO follows the window size (textscale.update_auto, called every frame and on VIDEORESIZE;
        AUTO_BOUNDS with 0.05 of hysteresis); text_level() is the level in use, text_setting() what the player chose and settings.json saves
        ("text_level": "Auto"). ACHIEVEMENT DESCRIPTIONS WRAP (3.22): a card grows one line per extra line and pages are packed by height
        (ui.achievements_screen.achievement_pages is the one place that counts pages; paging.clamp_pages uses it).
        INSTRUCTIONS (3.23-3.25): label columns measure their longest label; "Scroll down for more" shows on the button row;
        hotkeys checked against app/keys.py; the controls page is one column when narrow; a section too long is split by rows into "(continued)" pages
        (_page_spans / instruction_page_count; Game.instructions_total). CREDITS (3.26): one column in a portrait window or when two columns would be
        under credits_items.MIN_COLUMN_CHARS (24). Gameplay unchanged.
- 3.18-3.20: LAYOUT SIZES, PASSES 1-3 (layout only; every value unchanged). Numbers repeated in layout files moved into layout_sizes.SIZES (about 105
        entries; "(plain px)" entries are not multiplied by k, "(a fraction)" ones are shares); layouts keep their module constants, set from
        layout_size(). The title PLAY / LOAD GAME buttons read "newgame.button_max_h" / "newgame.start_max_w"; the credits text area is 850 px.
- 3.15-3.17: ROCKET MAN. Event ids musk_* became rocket_* (rocket_distress / bunker / boarding / loading / launch_pad); the Liftoff escort stage is
        gone: a successful launch pad takes Elon out of the survivor list as an escapee (survivors_launched, saved, added to "Survivors escaped"). The
        objective key "guards" (MissionManager._guarded_keys) keeps him aboard until then; MissionManager.note_launched exempts his liftoff from the
        missing-escort check. His engineers are special survivors (Hargrove, Sullivan, Delaney; series "rocket_crew"). WHO FLIES (3.17): the new
        rocket_loading event before the launch pad offers Elon alone (1 person), with his three engineers (4) or with 4 more survivors (8); seats go
        to the engineers first (effect_handler.rocket_manifest), a load needs one more survivor than it takes, and the choice is a mission flag
        (rocket_load_1 / _4 / _8; no load chosen, e.g. an old save, = Elon alone). Both Rocket Man events are templates ("dynamic" key) that
        event_manager turns into live events; the launch odds follow the load (ROCKET_ODDS: careful 100% / 90% / 75%, risky shortcut 55% / 45% / 30%).
        New effect "rocket_load" (effect_handler.launch_group): a successful launch takes everybody aboard out as escapees, not losses
        (survivors_launched; "Escaped by rocket +N"); an explosion loses everyone aboard except Elon and fails the mission. The old "liftoff" effect
        is gone.
- 3.10-3.14: CONVOY ORDER, TEXT SIZES AND LAYOUT SIZES. CONVOY ORDER (3.10-3.11, while stopped): clicking a vehicle's name selects it ([<] [>] [i]);
        the keyboard highlights, selects and moves it; the driver assignment is redone after each move and the order is saved; dragging a name moves
        the vehicle live (touch.py filter() takes a `grab` predicate; cursor.py shows a move cursor; ESC puts the order back). TEXT SIZES PER ELEMENT
        (3.12-3.13): every text element has a name (screen.part) and a size on the pixel-font ladder (8 / 16 / 24 / 32 / 40 at Normal), set through
        ROLES or written out; widgets.element_font(name) gives the font; text never shrinks to fit (too long is cut with "...");
        tools/check_text_elements.py lists names used but missing from ELEMENTS. LAYOUT SIZES (3.14): text_sizes.py is now layout_sizes.py (ROLES /
        ELEMENTS, GAPS and a SIZES table; layout_size(name), a typo raises KeyError; text_sizes.py stays as a stand-in, delete it once nothing imports
        it); bigger windows get bigger controls (pause menu buttons up to 64 px, difficulty cards 600 x 410, the BACK / CONTINUE / START GAME row up
        to 68 high, background cards up to 60, the background icon up to 304 px); new GAPS "difficulty.section" (28) and "background.section" (40).
        Gameplay unchanged.
- 2.98-3.09: FIXES, SOUNDS AND LOADING. "Armoured Convoy" can be earned (ALREADY_ARMOURED vehicles are exempt).
        The scavenged VEHICLE FOUND offer is saved ("vehicle_offer", SAVE_VERSION stays 1) and asked after the result popup is read
        (Game.dismiss_result_and_offer). EVENT SOUNDS: sound_manager.EVENT_SOUNDS (event id -> cue: ("horde", section), ("zombies", layers), ("sfx",
        name), ("sfx_seq", ...)), sound_data.EVENT_TRIGGER_SOUNDS, EVENT_SOUND_SECONDS 5 then a fade of EVENT_SOUND_FADE_MS 1.5 s;
        popup sounds pause with the pause menu, fade on a choice and follow the sound-effect volume; five harbour / river effects for the port events.
        check_sounds.py replaces test_zombies_sounds.py; ui/convoy.py became ui/convoy_ui.py. LOADING SCREEN: the "startup" sounds load behind LOADING
        GAME (ui/loading_screen.py; LOADING_BUDGET_MS 30 per frame, at least LOADING_MIN_MS 1200). Gameplay unchanged.
- 2.88-2.97: NEW LOSS (2.95): the horde reaching the Pacific Coast while the convoy is still on the road loses the run (horde.check_shore;
        Game.horde_front_km, saved; config.SHORE_WARNING_KM = one log warning); once the evacuation starts it is off: a choice that costs more gap
        than is left is paid as far as it goes and the shortfall is a horde attack (evacuation.gap_shortfall_attack;
        EVAC_OVERFLOW_ATTACK_KM / _MAX_SCALE). WARM-UP (2.92-2.93): ui/convoy_ui._convoy_sprite sizes a picture from the PNG's size;
        ui/warmup_ui.py builds the convoy's pictures in the idle time of frames (config.WARMUP_*; convoy._sharp_vehicle is an LRU, SHARP_CACHE_LIMIT
        320). 2.88-2.91: "Nothing Left Behind" and "Old School" count every vehicle added (Game.vehicles_added), "Salvage Legend" only RECOVER
        VEHICLE; berth purchases check scrap after the High Roller discount; a staged mission whose vehicle is lost after its pickup falls back one
        stage. 2.94-2.97: the docs, instructions text and Project files list match the code.
- 2.76-2.87: UPGRADE PICTURES. upgrade_data.UPGRADES entries may have an "overlay"; upgrade_overlays.OVERLAYS holds the pieces
        (assets/vehicles/upgrades/; per vehicle: piece, x, y, scale in PNG pixels, a trailing True mirrors it; drawn in catalogue order;
        checked at start with ValueError). Pictures exist for Armour Plating (scale 0.9-1.1), Cargo Racks, Reinforced Bumper, Engine Tune-up, Fuel
        Injectors, Extra Tank, Extra Seating and Mounted Gun, most without layouts yet. To add one: PNGs, an OVERLAYS entry, "overlay" in
        upgrade_data. The canvas grows by overhang(). NEW UPGRADE "Mounted Gun" (Defense, 10 scrap, +8 defense;
        GUN_TYPES excludes the bikes, Tank, Prototype and novelty / luxury / racing vehicles). tools/overlay_viewer.py adjusts layouts.
- 2.64-2.75: MENU OVER POPUPS: the MENU button stays usable over event, result, ABANDON, SCAVENGE and "are you sure?" popups;
        the pause menu sits over them (Game.popups_suspended; a daycost / uninstall confirmation is parked in Game.menu_stash).
        HORDE AND ENDING STATS: defense trims horde-attack kills (config.DEFENSE_KILLS_CUT_FACTOR 0.25, at most 15% at the 60% cap;
        after Crowd Crusher, never below 1; DEFENSE_ZOMBIES_PER_SURVIVOR 10, display only). The ending popup shows "Zombies killed" and a "Survivors
        lost" row per kind (condition_losses; END_STAT_ROWS = 8). A recovered vehicle comes back at RECOVERED_VEHICLE_HEALTH (70%).
        REPAIR, INSTALL UPGRADE and RECOVER VEHICLE ask "are you sure?" in an overrun node.
        TROOP TRANSPORT (APC) spares TROOP_TRANSPORT_INJURIES_SPARED (1) survivors.
- 2.49-2.63: ABILITIES, BACKGROUNDS AND SCAVENGING (numbers in config.py). Scavenging crew: finds scale by 1 + (survivors - 8) x 0.05, clamped 0.6-2.0
        (SCAVENGE_CREW_*, before background bonuses). Military, Police, Government, Corporate and Civilian get three background-only events each (camp
        / checkpoint ones are "settlement"). Military Logistics +10% speed (MILITARY_SPEED_BONUS, stacks with Pace Car).
        Emergency Response (Police) halves every event's horde-gap loss (min 1 km). Tactical Command (Mobile Command Vehicle): survivor costs 1 less,
        after defense. Presidential Authority (Presidential Limo): people join more willingly, 25% cheaper joining (not Criminal), +4 ship berths.
        Hidden Stash (Armored Cash Truck): scrap is off the cargo limit. Crowd Crusher (Monster Truck): daily horde kills -35% (min 1).
        High Roller (Limousine): every scrap cost -1 (upgrades never below 1). Water Purification (Mobile Laboratory): +3 water on any water find.
        Curfew Patrol (Vintage Police Car): extra group members are children at x0.25 chance. config.scraps(count) gives "1 scrap" / "4 scraps".
        Achievement rewards are real (23 unlock bonus vehicles).
- 2.42-2.48: SETTINGS, KEYS, BACKGROUND INFO AND THE PACKAGE. Settings split into DISPLAY & SOUNDS, GAMEPLAY & CONTROLS, ACCESSIBILITY (hover hints
        off: screens.SHOW_SETTINGS_HOVER_HINTS = False). KEYBOARD FOCUS setting ("keyboard_focus", ON by default): when OFF no focus is moved or drawn
        and ENTER / SPACE press nothing (except YES on "are you sure?"), while page turns, shortcut letters and Y / N still work.
        The convoy-screen focus includes the HUD's BACKGROUND icon. YOUR BACKGROUND: a HUD icon button and the B key open a read-only
        "background_info" screen. THE PACKAGE: President Donald Trump joins as a special survivor (first choice needs 3 free seats, the decoy 1);
        stage 4 "Safe Passage" has an "escort" objective: the mission FAILS as soon as he leaves the convoy and completes only when the run ends WON
        with him aboard (no rewards otherwise); "Presidential Protection" needs it. Window code moved to app/window.py.
- 2.34-2.41: WEATHER (config.WEATHER / WEATHER_CHANGE_CHANCE / WEATHER_ENABLED / WEATHER_LIGHTNING): ten kinds by scenery weight (a desert has
        sandstorms and heatwaves, never snow), may change each travel day. Bad weather slows the convoy: each travel day loses (1 - speed) of a
        day, each whole lost day adds a day to the trip (journey["days"]; journey["delay"] keeps the fraction).
        Storm, Blizzard, Sandstorm and Heatwave may damage every vehicle (defense does not reduce it).
        Side effects: Fog x1.5 and Storm x1.4 ambush chance, Heatwave one water feeds 3 survivors, Blizzard halves injury recovery.
        Saved (old saves load as Clear). DIFFICULTY shapes the road (config.DIFFICULTIES "bad_weather", "severe_weather", "ambush",
        "ambush_harm"); damage and speed penalty are unchanged. REDUCE MOTION option. The harbour master's quota is two stages: evac_quota (how
        to pay) then evac_berths (built from the live game, unaffordable choices locked; BERTH_PRICES).
- 2.24-2.33: more vehicle abilities (vehicle_data.VEHICLE_ABILITIES): one per military vehicle (flat defense bonuses in config.MILITARY_DEFENSE_BONUS;
        Armored Escort does not touch ambush EVENT choices), Cold Storage, Fresh Rations, Fuel Reserve, the bikes' Scout (avoids road ambushes), Local
        Knowledge; construction vehicles (Bulldozer, Wrecking Ball Truck, Excavator, Crane Truck) soften or sweeten events marked "obstacle":
        "wreckage" / "structure" (config.CONSTRUCTION_ABILITY_EFFECTS); the Clear the Road mission has its stage 1 back (The Machinery Yard).
        Event history colours (red loss / green gain). All four sceneries use pixel_art.BACKGROUND_BLOCK (5.3).
- 2.14-2.23: browser build (pygbag / pygame-ce): async main loop, platform_web.py (localStorage, viewport fit, browser fullscreen), touch.py (tap,
        swipe-to-scroll, long press = fast-forward), no QUIT GAME on the web, .ogg fallback, GitHub Pages workflow; convoy vehicles drawn 1.5x bigger.
        Windows DPI awareness; city and coast sceneries (map_data.scenery_for); the Pickup Truck's wheels spin (ui/wheels_ui.py, config.WHEEL_*).
- 2.7-2.13: Pacific evacuation finale (game/evacuation.py: three events, "berths" effect, EVACUATION_ENABLED / EVAC_BASE_BERTHS;
        tests expecting an instant win must play the events or set it False). Vehicles can be scavenged (map_data.SITE_VEHICLES;
        YES / NO popup, needs a spare adult, joins damaged: VEHICLE_FIND_HEALTH). Map overhaul: 14 stops per layout, 11 new sites, five layouts with
        no crossing roads (_validate_geometry); the Military Base is a dead end and the only place military vehicles are recoverable (sandbox exempt).
        RESET on the achievements screen; eleven rare special survivor events; three trailers as upgrades ("group": "trailer"); SANDBOX MODE;
        bonus vehicles hidden until unlocked.
- 1.63-2.6: backgrounds with their own starting vehicles, abilities and the Criminal trait (game/background_rules.py, data/background_data.py,
        "settlement" event flag; icons 512 x 512); lore typing effect (config.LORE_TYPING_CPS); achievements (achievements.json);
        eight new vehicles, paged vehicle table, special abilities; desert scenery beyond the Mountain Pass;
        vehicle upgrades, injected audio for tests (Game(music=None, sound=None)), survivor conditions (game/conditions.py), three save slots,
        "stockpile" missions; paced journeys (TRAVELLING... banner, hold SPACE, engine loop; headless play travels instantly), pause on lost focus,
        EVENT HISTORY screen, greyed-out unaffordable choices; app/ package, plain FULLSCREEN, ABANDON A VEHICLE multi-select popup.
- 1.1-1.62: core gameplay (vehicles, travel, hordes, scavenging, events); PNG and pixel art; title, lore, menu, settings, credits and instructions
        screens; resizable layouts; keyboard-only controls; accessibility options; text scaling; layout / ui / game packages; 3x2 HUD;
        confirmation popups; fullscreen (F11); multi-day journeys with daily ambush / scrap rolls;
        fuel use from distance and combined fuel_consumption; the horde attacks daily at gap 0; REPAIR only while stopped, takes a day;
        per-button click sounds; saved settings; pixel-art UI (widgets.draw_panel / draw_frame, optional assets/fonts/pixel.ttf).
"""

import asyncio   # the browser (pygbag) needs an async main loop that yields once per frame
import time

import pygame

from platform_web import IS_WEB
from config import (SECRET_DIFFICULTY, TRAVEL_ANIMATION_FAST_FORWARD, TRAVEL_FAST_FORWARD, WARMUP_ENABLED,
                    WARMUP_MAX_MS, WARMUP_MIN_MS)
from credits_items import reset_credits_page
from app.buttons import make_buttons
from paging import clamp_pages
import settings_store
import textscale
from game import Game
from app.keys import KeyNav, play_click
from app.cursor import clickable_under_mouse, reset_cursor, update_mouse_cursor
from layout import FPS, HEIGHT, WIDTH, calculate_layout, menu_layout, vehicles_layout
from theme import BG
from ui.travel_banner import draw_travel_banner
from ui.convoy_scene import set_animation_paused, set_animation_speed
from ui.screens import draw_brand
from ui.background_screen import clear_details_drawn, reset_details_scroll
from ui.warmup_ui import warm_convoy
from ui import clamp_history, reset_instructions_scroll
from ui.vehicles_screen import vehicle_table_order
from app import clicks, window, popup_draw, popup_input, rendering, touch
from app.focus import Focus
from app.loading import Loading
from app.audio_sync import AudioSync

BRAND_SCREENS = ("menu", "difficulty", "settings", "credits", "instructions", "achievements")   # pause-menu pages and the new-game difficulty step (no HUD before a run)


# Importing this module opens no window and creates no game: setup() (called by main()) does that, so tests can import
# main. Until setup() has run, SCREEN, CLOCK and game are None.
SCREEN = None
CLOCK = None
game = None



def clamp_screens(game, size):
    """Keep the paged / scrolled screens valid for this window size: the survivors / missions pages and the event
    history's scroll position (each changes with the rows that fit)."""
    clamp_pages(game, size)
    if game.screen == "history":
        clamp_history(game, size)


def setup():
    """Start pygame, open the window, load the saved settings and create the Game. Called once by main()."""
    global SCREEN, CLOCK, game
    SCREEN = window.create(WIDTH, HEIGHT)   # pygame, the window (DPI awareness on Windows, the page's size in the browser)
    CLOCK = pygame.time.Clock()
    pygame.key.set_repeat(400, 60)   # holding Tab / an arrow key keeps moving; main() ignores repeats of every other key

    textscale.set_auto_reference(WIDTH, HEIGHT)   # the default window is what the Auto text size counts as Normal
    settings_store.apply_saved()   # the saved accessibility palette (settings.json), before anything is drawn

    game = Game()
    game.animate_travel = True        # journeys run day by day on a timer (Game.update_travel), not all at once
    game.interactive_abandon = True   # a convoy without enough adult drivers asks which vehicle to give up (popup)
    game.vehicle_scavenging = True    # a search can find a vehicle; a YES / NO popup asks whether to take it
    game.special_scavenging = True    # a search can turn up a special survivor's event (SPECIAL_SITE_EVENTS); it opens as a popup
    game.fullscreen = settings_store.load_display()["fullscreen"]   # the wanted window mode
    if game.fullscreen:
        # Switch before the first frame, so the game never draws into the small start-up window first.
        SCREEN, _ = window.sync_fullscreen(game, SCREEN, save=False)   # stays windowed if the switch failed



async def main():
    global SCREEN
    setup()
    running = True
    last_vehicle_order = ()   # the vehicle table's row order last frame (owned vehicles first), to follow a moved row
    last_screen = game.screen   # to reset the instructions scroll when that screen is left or opened
    audio = AudioSync()         # the engine loop, sound preloading, music ducking and event sounds, once a frame (app/audio_sync.py)
    last_menu_page = game.menu_page   # to restart the keyboard focus when the menu shows the save slots (or leaves them)
    nav = KeyNav()              # the keyboard focus (keys.py)
    focus = Focus()             # held keys, away (lost focus / minimized: paused, music off) and minimized (app/focus.py)
    loading = Loading()         # the loading screen behind a run's start: its state and timing (app/loading.py)

    while running:
        dt = min(0.25, CLOCK.tick(5 if focus.minimized else FPS) / 1000.0)   # seconds since the last frame
        frame_start = time.perf_counter()   # the work of this frame starts now (what is left of it is used by warm_convoy)

        SCREEN, mode_changed = window.sync_fullscreen(game, SCREEN)   # the settings toggle or F11 asked for the other mode
        if mode_changed:
            reset_cursor()   # the new window starts with the default cursor

        settings_store.set_music_muted(game.music_muted)   # remembers MUTE / UNMUTE MUSIC (writes only when it changed)

        SCREEN = window.sync_web(game, SCREEN)   # browser: follow the page's size and its own fullscreen (no-op on the desktop)

        # Recalculate geometry every frame so everything follows window resizing. The surface is always the one pygame
        # reports for the window (it can be replaced when the OS changes the window), so the picture fills the window.
        SCREEN = pygame.display.get_surface() or SCREEN
        size = SCREEN.get_size()
        textscale.update_auto(*size)   # the Auto text-size setting follows the window (a no-op for the other settings)
        layout = calculate_layout(*size)

        # (Pending confirmations end when their screen is left: Game.screen does that cleanup itself.)
        clamp_screens(game, size)   # survivors / missions pages and the history scroll stay valid when the window changes

        for event in touch.filter(pygame.event.get(), size, grab=lambda pos: clicks.touch_grab(game, pos),
                                  pan=lambda pos: clicks.touch_pan(game, layout, pos)):
            if loading.active:   # the loading screen takes no input (closing the window and resizing still work)
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    SCREEN = window.handle_resize(event, SCREEN)
                continue
            hidden = game.popups_suspended()   # the pause menu is over the run's popups: they take no input then
            abandon_up = game.abandon_pick_needed() and not hidden
            confirm_up = bool(game.confirm_popup)   # one opened by the menu itself is never hidden
            result_up = bool(game.event_result) and not hidden
            event_up = game.event_manager.active and not hidden
            if focus.handle(event, game):   # app/focus.py: a repeat of a key that must not repeat, and F11, are done here
                continue

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                SCREEN = window.handle_resize(event, SCREEN)
                size = SCREEN.get_size()
                textscale.update_auto(*size)
                layout = calculate_layout(*size)
                clamp_screens(game, size)
                continue
            elif popup_draw.menu_over_popup(game) and (
                    (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                     and any(b.label == "MENU" and b.rect.collidepoint(event.pos) for b in make_buttons(game, layout)))
                    or (event.type == pygame.KEYDOWN and event.key == pygame.K_o)):
                game.toggle_menu()   # the MENU button / O over a popup: the pause menu opens on top of it
                play_click(game, "MENU")
            elif event.type in (pygame.MOUSEWHEEL, touch.TOUCHPAN):   # the wheel (a swipe too), or a finger dragged sideways over the convoy
                clicks.handle_scroll(game, event, size, layout, abandon_up=abandon_up, confirm_up=confirm_up,
                                     result_up=result_up, event_up=event_up)
            elif abandon_up or confirm_up or result_up or event_up:   # a modal popup takes every event (app/popup_input.py)
                popup_input.handle(game, event, size, nav, audio, abandon_up=abandon_up, confirm_up=confirm_up,
                                   result_up=result_up, event_up=event_up)
            elif event.type == pygame.KEYDOWN:
                if game.on_road() and event.key not in (pygame.K_o, pygame.K_ESCAPE):
                    continue   # travelling: only the pause menu (O / ESC) takes keys
                # Keyboard play (keys.py): the focus moves through the buttons the keys act on, the screen's or the
                # ending popup's.
                kind = popup_draw.popup_kind(game)
                keys_target = popup_draw.popup_buttons(game, size) if kind in ("end", "sites") else make_buttons(game, layout)
                if not nav.handle_key(game, event, keys_target, kind, size) and not IS_WEB:
                    running = False   # (a web page cannot close itself, so the second ESC on the title screen does nothing there)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicks.handle_click(game, layout, size, event.pos, nav, hidden)   # raw window pixels on every screen
            elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
                clicks.handle_convoy_drag(game, event)   # a pressed convoy name label: a drag, or a click on release

        clicks.drop_lost_drag(game)   # the release was lost (focus change, pointer left the window): the order stays

        if getattr(game, "quit_requested", False):   # the pause menu's QUIT GAME, after its confirmation
            if IS_WEB:
                game.quit_requested = False   # nothing to quit to in a browser tab
            else:
                running = False

        # A run has just begun (START GAME on the difficulty screen, or a loaded save): its sounds are read behind a loading screen.
        loading.run_began(game)

        if focus.minimized:
            await asyncio.sleep(0)   # keep the browser responsive
            continue   # nothing to draw while minimized

        if loading.active:
            SCREEN = pygame.display.get_surface() or SCREEN
            loading.step(SCREEN, game)
            await asyncio.sleep(0)
            continue

        # "Hold X" missions follow what the convoy holds right now, so spending supplies (travel, repairs, upkeep) must
        # show on the missions screen too: re-read it once a frame (a few comparisons).
        if game.status == "playing":
            game.mission_manager.on_resources_changed(game)
            game.mission_manager.open_stage_event(game)   # a ready mission stage opens its dedicated event at a stop
        else:
            game.mission_manager.on_run_ended(game)   # the run is over: an "escort" mission is won or lost now (no-op otherwise)

        # The journey clock: one day per delay, SPACE held = fast-forward. It pauses by itself while a popup or another
        # screen is open. The engine loop plays exactly while the clock runs.
        space_down = pygame.key.get_pressed()[pygame.K_SPACE] or touch.holding(game.on_road())   # a long finger press on the road = SPACE
        game.update_travel(dt * (TRAVEL_FAST_FORWARD if space_down else 1))
        if game.screen == "lore" and not focus.away and game.update_lore(dt):   # the lore screen's typing effect
            game.sound_manager.play_typing()
        # the road animation (scroll, bounce, dust) speeds up too, by its own constant
        set_animation_speed(TRAVEL_ANIMATION_FAST_FORWARD if space_down and game.travelling() else 1)
        audio.update(game, focus.away)

        # Drawn after the events above, so it matches the screen the game is now on.
        size = SCREEN.get_size()
        clamp_screens(game, size)
        game.sync_convoy_focus()   # the convoy order selection ends when that screen, the run or the vehicle is gone

        # The instructions text starts at the top every time that screen is opened or left.
        if game.screen != last_screen:
            if last_screen == "difficulty" and game.difficulty != SECRET_DIFFICULTY:
                game.extra_hard_unlocked, game.hard_clicks = False, 0   # left the difficulty screen without Extra Hard chosen: the card is Hard again
            if last_screen == "menu":   # the SAVE / LOAD page is left with the menu
                game.menu_page, game.save_pending, game.save_message = "main", None, ""
            if game.screen == "vehicles":   # opened (or came back from the upgrade screen): show the selected vehicle's page
                names = vehicle_table_order(game)
                row = names.index(game.selected_vehicle_type) if game.selected_vehicle_type in names else 0
                game.vehicle_page = row // vehicles_layout(size[0], size[1], len(names))["per_page"]
                last_vehicle_order = tuple(names)
            if "instructions" in (game.screen, last_screen):
                reset_instructions_scroll()
            if "credits" in (game.screen, last_screen):
                reset_credits_page()
            if game.screen in ("background", "background_info"):   # the details text starts at the top each time one of them opens
                reset_details_scroll()
            last_screen = game.screen

        # Recovering or abandoning a vehicle moves its row (owned vehicles come first): follow the selected vehicle's row
        # to its new page. Paging with PREV / NEXT is left alone while the order stays the same.
        if game.screen == "vehicles":
            names = vehicle_table_order(game)
            if tuple(names) != last_vehicle_order:
                last_vehicle_order = tuple(names)
                row = names.index(game.selected_vehicle_type) if game.selected_vehicle_type in names else 0
                game.vehicle_page = row // vehicles_layout(size[0], size[1], len(names))["per_page"]

        # The button list is built once per frame and shared by the cursor check and the drawing.
        layout = calculate_layout(*size)
        screen_buttons = make_buttons(game, layout)
        if game.on_road():
            for button in screen_buttons:
                if button.label != "MENU":
                    button.enabled = False   # greyed out while travelling (no click, no focus, no hand cursor)
        popup = popup_draw.popup_buttons(game, size)
        menu_button = next((b for b in screen_buttons if b.label == "MENU"), None)
        cursor_buttons = screen_buttons if popup is None else popup
        if popup is not None and menu_button is not None and popup_draw.menu_over_popup(game):
            cursor_buttons = list(popup) + [menu_button]   # the MENU button stays clickable over a popup
        update_mouse_cursor(cursor_buttons, clickable_under_mouse(game, layout, popup is not None),
                            dragging=bool(game.convoy_drag and game.convoy_drag["active"]))

        # The keyboard focus outline goes on the open popup's buttons (event, result, ending, SCAVENGE), or on the
        # screen's buttons when no popup is open.
        kind = popup_draw.popup_kind(game)
        focus_target = screen_buttons if kind is None else popup
        if game.menu_page != last_menu_page:   # the menu's buttons and the save slots are different lists: focus starts afresh
            nav.context = None
            last_menu_page = game.menu_page
        nav.sync(game, focus_target, kind)
        nav.apply(focus_target)

        # The road animation only runs while the scene can be seen: not in the pause menu or any other screen, and not
        # while the window is out of focus.
        set_animation_paused(focus.away or game.screen not in ("title", "lore", "convoy"))

        clear_details_drawn()   # a background details box sets this again when it is drawn: input only scrolls one that is on screen
        SCREEN.fill(BG)
        if game.screen in rendering.WINDOW_SCREENS:
            rendering.draw_window_screen(
                SCREEN, game, layout, screen_buttons
            )
            if game.screen in BRAND_SCREENS and not game.started:
                # No run yet, so there is no HUD: the strip where it would be shows the logo and the game's name.
                draw_brand(SCREEN, menu_layout(*size)["hud"])
        else:
            rendering.draw_convoy_screen(
                SCREEN, game, layout, screen_buttons
            )
            if game.on_road():
                draw_travel_banner(SCREEN, game, layout)
        popup_draw.draw_popups(SCREEN, game, popup, menu_button)

        pygame.display.flip()
        if WARMUP_ENABLED and not focus.away:
            # The picture is on screen: use the idle time that is left of the frame to build the convoy's vehicle pictures,
            # tyres and tracks ahead of time (ui/warmup_ui.py), so scrolling a long convoy does not stall on first sight.
            idle_ms = 1000.0 / FPS - (time.perf_counter() - frame_start) * 1000.0
            warm_convoy(game, size, layout, max(WARMUP_MIN_MS, min(WARMUP_MAX_MS, idle_ms - 1.0)))
        await asyncio.sleep(0)   # hand control back to the browser once per frame (pygbag requirement)

    if not IS_WEB:
        pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())

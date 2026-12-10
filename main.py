"""THE LAST CONVOY — Prototype README
Version: 3.17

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
  window), whatever the text size (layout/map_layout.py). Map: one of five predefined layouts per run (map_data.LAYOUTS). All share Start,
  City 1-4 and the Pacific Coast on the main route; side cities 5-8, Riverside, Lakeside, the Mountain Pass and the bypass roads differ
  (Classic: Pass bypasses City 3).
  The Military Base (stop 11) is a dead end in every layout, holds the only military sites (Military Installation, Barracks, Motor Pool)
  and is the only place military vehicles can be recovered (Game.can_recover_type_here, convoy.is_military_vehicle). Every stop
  has three sites (29 site types, map_data.py). map_data._validate_geometry rejects layouts with crossing / touching roads. Stops lie on
  a 0-560 km line; travel time depends on road distance and the slowest vehicle; fuel use depends on road distance and the combined
  fuel_consumption of every vehicle (Game.trip_fuel, FUEL_USE_DIVISOR in config.py), and only travel uses fuel.
- Scenery: the convoy scene shows the city background (convoy_background_city.png) at the Starting Highway and on the trip to the next
  stop, then the highway one until the convoy is past the Mountain Pass, then the desert one (convoy_background_desert.png). The trip
  that ends at the Pacific Coast, and the coast itself, show convoy_background_coast.png. Every other stop whose axis km lies beyond
  the pass is desert (map_data.scenery_for, so it works on all five layouts); Game.scenery() follows the stop, and on other journeys
  switches to the destination's at half way.
  ui/convoy_ui.py BACKGROUNDS lists each scenery's file, art block, loop mode and road height.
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
- Vehicles: 61 types (vehicle_data.VEHICLE_SPECS; start: pickup truck, passenger van, school bus); recover them at stops with a Truck Stop, Repair
  Depot or Military Installation, or abandon them. For an owned vehicle the vehicles screen's RECOVER VEHICLE button is UPGRADE VEHICLE: it opens the
  upgrade screen (rows: Up / Down or click; INSTALL UPGRADE; BACK / ESC), where scrap buys the upgrades that fit the vehicle (upgrade_data.py: armour,
  defense, engine, fuel, cargo, passenger, trailer; every vehicle can take the general ones, the bikes only bumper, engine, injectors, the extra tank
  and cargo racks), the table pages (PREVIOUS / NEXT, Left / Right, PgUp / PgDn, mouse wheel) when its rows do not fit. Upgrades can be installed at
  any stop (not on the road): at a stop with a Truck Stop, Repair Depot or Military Installation an install costs scrap only, elsewhere it also costs
  a day (Game.upgrade_takes_day); uninstalling is free. An upgrade changes the vehicle's stats at once (the vehicle table, the card and the convoy
  totals show them), stays installed, and is kept if the vehicle is abandoned and recovered later. Trailers (Utility, Flatbed, Travel; the
  Semi-Truck's own Cargo Trailer): a vehicle tows ONE, so the installed one must be uninstalled first; every vehicle but the three bikes can tow the
  three; they are drawn behind the vehicle with their own dust (ui/vehicle_rendering.get_rig_sprite; size factors: upgrade_data.TRAILER_SCENE_SIZE),
  the Semi's replaces its sprite (semi_truck_trailer.png). Convoy health is the sum of vehicle health; ambushes hit every vehicle; REPAIR restores 25%
  of max health; special abilities (design doc section 6; vehicle_data.VEHICLE_ABILITIES / ABILITY_INFO, numbers in config.py): Ambulance Medical
  Care, one military ability each (Humvee Reinforced Protection, Cargo Truck Supply Run, APC Troop Transport, Tank Armored Escort, Prototype
  Experimental Armor, Hearse Funeral Procession, Mobile Command Vehicle Tactical Command: fewer survivors lost in events), where every military
  vehicle but the Command Vehicle also adds a flat convoy defense bonus (Humvee +5, Cargo Truck +4, APC +8, Tank +10, Prototype +20;
  config.MILITARY_DEFENSE_BONUS), Tow Truck Recovery Support, and the construction vehicles (Bulldozer Plough Through, Wrecking Ball Truck Demolition,
  Excavator Dig and Shore, Crane Truck Heavy Lift: they soften or sweeten event choices marked "obstacle", i.e. blocked roads and damaged bridges;
  config.CONSTRUCTION_ABILITY_EFFECTS, effect_handler.obstacle_adjusted), shown on the vehicle card; each defense point cuts ambush damage by 1% (cap
  60%); defense can shrink event damage but never below 1%, so a damage event is never free. Vehicle sprites are drawn at whole-number scales
  (ui/common.whole_scale) so the pixel art keeps even pixels.
- CONVOY ORDER: while stopped, click a vehicle's name on the convoy screen to select it (click again to deselect); its [<] [>] arrows move it
  along the line and the i icon opens its details. Drag a name along the line to re-order it live; held at the scene's edge it turns the convoy a
  page (ESC cancels the drag; touch works too). Keyboard: Up / Down reach the vehicle select (between MENU / BACKGROUND and HISTORY), Left / Right highlight, ENTER selects, Left / Right move, I info, ESC steps back
- SCAVENGE: pick a site in the popup, confirm with SCAVENGE (single-site stops search at once); a search takes a day
  and ends in a result popup; survivors can be found, and sometimes an abandoned vehicle that fits the site (the player chooses whether
  to take it). Cargo capacity limits food, water and scrap combined; fuel and passengers have their own capacities.
- Backgrounds (design doc section 21; numbers in background_data.py, rules in game/background_rules.py): Military: military vehicles cost 1 scrap less
  to recover and to upgrade (Game.upgrade_price, shown on the upgrade screen) and heal 40% more per REPAIR, and the whole convoy travels 10% faster
  (any vehicles); Police: every event choice costs half the horde-gap time (all events, no flag needed); Government: a scavenge search may yield extra
  supplies; Corporate: REPAIR and recovery cost 1 scrap less; Civilian: every other REPAIR gives 1 scrap back; Criminal: stashes at Truck Stops /
  Depots / Garages / Warehouses / Hardware Stores, but fewer people join (scavenging and event rescues) and "settlement" events are sometimes skipped.
  Event data: "settlement" flag and a "background" requirement.
  Every background has three background-only travel events of its own (game/event_data/background_event_data.py, 18 in all).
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
- Event history: the whole RECENT EVENTS bar is a button with a "HISTORY [H]" tag (also H on any run screen) opening
  the EVENT HISTORY screen: every message of the run, newest first, under "Day 8 - <place>" headers (history_log.py;
  Game.history), scrolled with the wheel, PgUp / PgDn / Home / End, Up / Down or NEWER / OLDER; BACK / H / ESC return.
- Your background: a square icon button in the HUD (the background's own icon) opens YOUR BACKGROUND, the read-only version of the background screen
  (name, blurb, starting vehicles, ability, trait, playstyle) from any screen of a run; BACK / B / ESC / the icon again return to where it was opened
  from, no time passes (Game.open_background_info; layout.backgrounds_layout.background_info_layout, ui.background_screen.draw_background_info_screen). The icon
  sits between the title block and the stat cells, as tall as the HUD (trimmed by a few pixels if that keeps the labels their size, never below 75% of
  the HUD height), when the stat labels keep their size (the cells all shorten equally); otherwise it is a smaller square UNDER MENU, and with no room
  at all there is no button (B still works) (layout.hud_layout.hud_layout). Hovering it shows "BACKGROUND" under it.
- Screens: convoy, vehicle table (paged), map, survivors and missions (paged), pause menu (SETTINGS, INSTRUCTIONS, SAVE / LOAD, MUTE MUSIC, then
  CREDITS (only in the menu opened from the title screen) or RESTART GAME and TITLE SCREEN (during a run), QUIT GAME), difficulty (Easy / Normal /
  Hard; opened from the settings, and as the last step before a new run: background -> difficulty -> START GAME), settings (three sections: DISPLAY &
  SOUNDS - music volume and sound-effect volume - / +, TEXT SIZE, FULLSCREEN; GAMEPLAY & CONTROLS - DIFFICULTY; ACCESSIBILITY - HIGH CONTRAST,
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
- Achievements (design doc 20.5; achievement_data.py, achievements.py): 25 achievements (4 of them secret: One Last Laugh, Presidential
  Protection, Field Study) are completed through hooks in the rules (arrival, victory, defeat, resolved events, missions, recovering vehicles,
  visited screens, START GAME) and saved in achievements.json beside settings.json, so they survive RESTART GAME, TITLE SCREEN, loading and
  quitting (like settings.json, the folder is temporary while settings_store.USE_TEMP_FOLDER is True). Nothing is earned in SANDBOX MODE
  (config.ACHIEVEMENTS_IN_SANDBOX). Unlocks are logged ("Achievement unlocked: ..."). REWARDS ARE REAL: 23 achievements unlock one or more
  bonus vehicles (achievement_data "unlocks_vehicle", vehicle_data.BONUS_VEHICLES; AchievementTracker.unlocked_vehicles, listed on the vehicles
  screen only once unlocked) and The Long Road Again unlocks the special survivor events ("unlocks_events", AchievementTracker.unlocked_event_groups,
  effect_handler.event_available); sandbox mode lists every bonus vehicle and allows every event group anyway. No achievement is a placeholder any
  more (the "placeholder" flag still exists for future COMING SOON entries). ACHIEVEMENTS in the pause menu (also from the
  title screen's menu) opens the paged achievements screen: a card per achievement with status / progress, description, reward text and
  the date earned; secret ones show "???" until completed (layout/achievements_layout.py, ui/achievements_screen.py; BACK / ESC return to the menu).
  RESET (bottom left) opens a YES / NO popup; YES erases all achievements and counters (Game.reset_achievements).
- Accessibility: high contrast and an Okabe-Ito colour-blind palette (theme.set_accessibility), with extra words / a selection ring where
  colour alone carried meaning. REDUCE MOTION (theme.ACCESS["reduce_motion"], saved in settings.json with the other two): the convoy scene
  stands still: no scrolling background or zombies, no vehicle bounce, dust or turning wheels (ui/convoy_ui.animation_time is frozen at 0),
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
  (Left / Right move the focus), PgUp / PgDn / Home / End scroll. Credits: PgUp / PgDn / Home / End turn pages. The mouse wheel does both.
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
  largest button / card / icon sizes (SIZES). text_sizes.py is a stand-in that re-exports it (delete it once nothing imports it).
  achievement_data.py / achievements.py: achievements (achievements.json; screen: layout/achievements_layout.py, ui/achievements_screen.py).
  widgets.py: Button, text fitting / wrapping helpers.
- layout/: window-pixel geometry of every screen and popup (import from `layout`; layout/hud_layout.py is the HUD grid).
  ui/: drawing only (import from `ui`; ui/hud_ui.py draws the HUD, ui/credits_screen.py, ui/confirm_popup.py, ui/abandon_popup.py and ui/travel_banner.py the
  credits screen, the confirmation popup and the "which vehicle to abandon?" popup).
  app/buttons.py: builds each screen's buttons.   app/cursor.py: the hand / arrow mouse cursor (update_mouse_cursor, clickable_under_mouse).
  paging.py: survivors / missions lists, clamp_pages, upgrade_page (the upgrade table's page).
  credits_items.py: where the credits lines (and links) go, page by page (the open page is kept there).
- map_data.py: stops, roads, pathfinding.   vehicle_data.py: specs and recovery costs.   upgrade_data.py: the
  upgrade catalogue (costs, effects, looks).
  upgrade_overlays.py: where upgrade pictures (armour plates) go on each vehicle's PNG.
  pixel_art.py: pixelate / whole_scale / cover_scale.   vehicle_rendering.py: loads the vehicle sprites (it stays outside ui/:
  it loads assets, it does not draw).   Map and minimap drawing is ui/map_system.py.
- game/event_manager.py / game/effect_handler.py: event selection and effects.   game/background_rules.py: player background rules.
  game/history_log.py: the event history (grouping, scroll clamp; layout/history_layout.py and ui/history_screen.py are its screen).
  instructions_data.py,  story_data.py, credits_data.py: text content (edit there).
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
- ui/wheels_ui.py: the spinning wheels of the convoy scene (tyre PNGs in assets/vehicles/wheels, VEHICLE_WHEELS table).
- game/weather.py: the weather rules (WeatherMixin, next_weather).   ui/weather_ui.py: the weather effects on the convoy
  scene.   test_weather.py: weather tests.
- ui/warmup_ui.py: the convoy picture warm-up (WarmupQueue, warm_convoy);
  wheels.warm_wheels builds the wheel pictures ahead of time.   test_warmup.py: its tests.
- ui/loading_screen.py: the loading screen (draw_loading).
- platform_web.py: IS_WEB, localStorage storage, viewport_size, fullscreen, open_url and the leave-site audio guard for the browser build.
- app/window.py: window creation helpers, DPI awareness, fullscreen and windowed-mode management.
- app/popups.py: popup selection, popup button construction and popup drawing coordination.
- app/rendering.py: screen drawing coordination; actual drawing remains in ui/.
- game/ (more): game/core.py (Game class assembly), game/mission_data.py: destination missions (their events: game/event_data/mission_event_data.py).
  game/mission_handler.py / game/mission_manager.py: mission rules, selection and progress.   game/survivor_data.py /
  game/survivor_generator.py / game/survivor_manager.py / game/survivor_priority.py: survivor data, generation,
  roster handling and the loss priority mode.
- layout/ (more): layout/frame_layout.py, layout/geometry_layout.py, layout/lists_layout.py, layout/menus_layout.py, layout/title_layout.py: shared frame and geometry
  helpers, list pages, menus and the title screen.
- ui/ (more): ui/common.py, ui/instructions_screen.py, ui/list_screens.py, ui/screens.py, ui/sites_popup.py, ui/upgrade_screen.py, ui/vehicles_screen.py:
  shared drawing helpers, the instructions screen, list pages, screen dispatch, scavenge sites, and the upgrade and vehicle screens.
- savegame.py: save slots (JSON files, validation, load).   test_savegame.py: save / load tests.   test_achievements.py: achievement tests.
- test_convoy.py: game tests.   test_backgrounds.py: background ability tests.   test_effects.py / test_history.py: event-effect and
  history logic tests.   test_event_data.py: EVENTS are valid (effect_handler.check_events).   test_missions.py: every destination
  mission is reachable on every map layout.
  test_headless_game.py: game/ runs without pygame, a display or settings.json.   test_layouts.py: headless layout
  tests (no overlaps at 640x480 ... 2560x1440).
  background_icons.py: loads the background icons (assets/icons).   assets/: vehicles, backgrounds, zombies, icons PNGs.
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
  read-only) or with one overlay's pieces (O cycles the views), redraws when upgrade_overlays.py is saved, and lets you drag / nudge / scale pieces
  and copy the layout (no game restart needed).
  tools/check_art_sizes.py: checks that vehicle_rendering.art_rig_size matches the pixelated sprite sizes (width exact, height at most one row
  more); needs pygame, builds every sprite once.
  tools/dump_widths.py [--check]: prints the _REFERENCE_WIDTHS table for ui/vehicle_rendering.py (sprite widths in art pixels, as get_vehicle_sprite
  returns them; paste it over the old table); --check lists every difference between the table and the PNGs instead (exit code 1 when there is one).

Setup: python -m pip install pygame | Run: python main.py | Test: python test_convoy.py

Version history (newest first; keep it around 150 lines: when it grows past that, condense the oldest entries into groups):
- 3.17: ROCKET MAN: WHO FLIES. A new mission event, rocket_loading, opens before the launch pad (a new event objective in the last stage of
        "rocket_man", mission_data.py, so it comes first once City 4 is reached). The player chooses the load: Elon alone (1 person), Elon and
        his three engineers (4) or Elon, the engineers and 4 more survivors (8). The seats go to the engineers first, then to ordinary
        survivors, so a load is always the same number of people (effect_handler.rocket_manifest); the labels show which it is, and a load
        needs one more survivor than it takes (at least one person stays behind). The choice is remembered as a mission flag
        (rocket_load_1 / _4 / _8). Both Rocket Man events are templates ("dynamic" key in mission_event_data.py) that
        event_manager.py (its Rocket Man section) turns into the live event (prepared_event): the launch pad reads the flag and sets the odds
        (event_manager.ROCKET_ODDS: careful checks 100% / 90% / 75%, the risky shortcut 55% / 45% / 30% before its usual bonuses). When it flies,
        everybody aboard leaves the convoy for good as escapees, not losses (new effect "rocket_load", effect_handler.launch_group,
        validated; survivors_launched goes up for each of them and the result screen lists "Escaped by rocket +N", event_manager.changes).
        When it explodes, everybody aboard except Elon is lost; the mission still fails (event_failed). With no load chosen (an old save)
        the launch is Elon alone, as before. The engineers no longer climb back into the convoy when they fly.
        The old "liftoff" effect (one special survivor) is gone: nothing used it any more, "rocket_load" with "people": 1 does the same.
- 3.16: ROCKET MAN ENGINEERS. Elon Musk's engineers are now named special survivors, like the President's bodyguards: Engineer Hargrove,
        Engineer Sullivan and Engineer Delaney (survivor_data.SPECIAL_SURVIVORS, new series "rocket_crew"). The full rocket_boarding choice brings
        Elon and all three (it needs 4 free seats; was 2 anonymous engineers and 3 seats); "Take only Elon" is unchanged. They stay in the
        convoy after the liftoff and are not escorted: only Elon is guarded.
- 3.15: ROCKET MAN ENDS AT THE LAUNCH PAD. The four Elon Musk events no longer carry his name in their ids (musk_* -> rocket_distress /
        rocket_bunker / rocket_boarding / rocket_launch_pad: mission_event_data.py, mission_data.py, sound_data.py; the launch pad sound is now
        ("horde", "murmur")). The mission no longer needs Elon at the Pacific ship: its Liftoff escort stage is gone. When the launch pad event
        succeeds, the new "liftoff" effect (effect_handler.launch_special, validated against SPECIAL_SURVIVORS) takes him out of the survivor list
        and the mission is complete. He escaped, he was not lost: survivors_lost is restored, game.survivors_launched goes up by one (state.py,
        savegame.py "survivors_launched", older saves: 0) and the ending screen adds it to the normal "Survivors escaped" number (no new row;
        screens.end_stats). The event result screen no longer shows "Survivors -1" for him (event_manager.changes). A new objective key "guards"
        (MissionManager._guarded_keys, validated) keeps him aboard until the launch pad event is done; MissionManager.note_launched exempts his
        liftoff from the missing-escort check. A failed risky roll (explosion) still fails the mission. To the Moon text updated. The Rocket Man
        events are listed in the event_data/__init__.py quick reference.
- 3.14: LAYOUT SIZES AND ADAPTIVE NEW-GAME SCREENS. text_sizes.py is now layout_sizes.py: ROLES / ELEMENTS (text sizes), GAPS (line and section
        gaps) and a new SIZES table (the largest button, card and icon sizes; layout_sizes.layout_size(name), a typo raises KeyError).
        text_sizes.py stays as a stand-in (it IS the same module, via sys.modules) so old imports work; delete it once nothing imports it. The
        layouts keep their module constants (MENU_ITEM_MAX_H, MENU_CARD_MAX_H / _W, ICON_MAX ...), now set from SIZES. Bigger windows get bigger
        controls (small windows are unchanged): pause menu buttons up to 64 px high; difficulty cards up to 600 x 410 (their buttons up to 52,
        NOTES_GAP 16 above the notes); the BACK / CONTINUE / START GAME row of the lore, background and difficulty screens up to 68 high (START
        GAME 300 wide, BACK 200: lore_layout, so all three match the title screen's PLAY); background cards up to 60 high; the background icon up
        to 304 px (0.27 of the box) with DETAIL_PAD 18. NEW GAPS "difficulty.section" (28) and "background.section" (40): the space BETWEEN the
        sections of a difficulty card (name / stats / description) and of the background details (blurb / vehicles / ability ...). They are
        maxima: they grow with spare height and give way (to 4 and 16) before any text is lost; the line gaps are separate. Gameplay unchanged.
- 3.12-3.13: TEXT SIZES PER ELEMENT (now layout_sizes.py): every text element has a name (screen.part) and a size on the pixel-font ladder (8 / 16
        / 24 / 32 / 40 at Normal), set through ROLES (small, body, heading, title) or written out; the text-size setting moves them all by whole
        steps (Small -1, Large +1, Extra large +2). widgets.element_font(name) gives the font, widgets.element_ladder(name) =
        (element_font(name),) for screens that still pass a font ladder. Wired: every screen and popup, the HUD, the convoy scene and the map
        drawing (the stop circles grow to hold their tag, the travelling banner strip grows with its text); a few reserved names were still
        guesses at 3.13. Text never shrinks to fit: too long is cut with "..." (the map info panel drops its lower rows).
        tools/check_text_elements.py lists names used but missing from ELEMENTS (error) and ELEMENTS nobody asks for (note). Gameplay unchanged.
- 3.11: DRAG TO RE-ORDER: pressing a vehicle's name label and moving the pointer more than a few pixels drags that vehicle: it lifts off the
        road, follows the pointer, and the line re-orders live as it passes the others (its free slot is outlined). Holding it near the
        scene's left / right edge turns the convoy a page, like dragging an app to the next home screen. ESC puts the order back. A click
        without movement still selects / deselects (now on release). touch.py: filter() takes a `grab` predicate, a finger on a name label
        is passed on as a plain mouse press / drag instead of being held back, so touch drags too. cursor.py: a move cursor while dragging.
- 3.10: CONVOY ORDER: vehicles can be reordered on the convoy screen while stopped. Clicking a name selects one vehicle (thick outline plus
        [<] [>] [i] controls; a second click deselects). Keyboard: [ ] / , . highlight, ENTER selects, then [ ] move it; I opens its info; ESC
        steps back. The driver assignment is redone after each move and the order is saved with the game. Clicking a name no longer opens the
        vehicles screen: the i icon does that.
- 2.98-3.09: FIXES, SOUNDS AND LOADING. "Armoured Convoy" can be earned (ALREADY_ARMOURED vehicles are exempt: win_with_convoy "exempt" list,
        achievements.on_victory). The VEHICLE FOUND offer of a scavenge is saved ("vehicle_offer", SAVE_VERSION stays 1;
        ScavengeMixin.pending_vehicle_offer / restore_vehicle_offer; dropped if the type is owned, has no spare driver or is a locked bonus
        vehicle) and is asked only AFTER the result popup is read (Game.dismiss_result_and_offer; gone if the run is restarted or loaded while the
        result is open). EVENT SOUNDS: sound_manager.EVENT_SOUNDS (event id -> cue; kinds ("horde", section), ("zombies", layers), ("sfx", name),
        ("sfx_seq", (a, b)) plays effects in turn), sound_data.EVENT_TRIGGER_SOUNDS (event "trigger" -> cue), EVENT_SOUND_SECONDS 5 then a fade of
        EVENT_SOUND_FADE_MS 1.5 s, EVENT_SOUND_DURATIONS (evac_gate 16 s); popup sounds pause with the pause menu, fade on a choice and follow the
        sound-effect volume. Five harbour / river effects (harbor_workers, harbor_engine, harbor_horn, ship_horn, river) for the port events
        ("evacuation" preload group). check_sounds.py replaces test_zombies_sounds.py; ui/convoy.py is now ui/convoy_ui.py; credits_data.py groups
        sound effects by licence (CC0, CC BY 4.0). LOADING SCREEN: the "startup" sounds load when a run begins (SoundManager.request_run_sounds),
        behind LOADING GAME (ui/loading_screen.py; LOADING_BUDGET_MS 30 per frame, at least LOADING_MIN_MS 1200, music paused, input ignored).
        Gameplay unchanged.
- 2.95: NEW LOSS: the horde reaches the Pacific Coast while the convoy is still on the road = the ship sails and the run is lost (horde.check_shore;
        Game.horde_front_km, the horde's leading edge, marches on each day even while held at the convoy; config.SHORE_WARNING_KM = one log warning;
        saved as horde_front_km). Once the evacuation has started that loss is off: an evacuation choice that takes more horde gap than is left is
        paid as far as the gap goes and the shortfall is a horde attack (evacuation.gap_shortfall_attack, horde_attack(scale),
        config.EVAC_OVERFLOW_ATTACK_KM / _MAX_SCALE); the final attack on the dock at boarding stays.
- 2.94, 2.96, 2.97: DOCS: this version history is condensed to about 150 lines (older entries grouped; constants, behaviours and gotchas kept).
        instructions_data.py says five pages (as PAGE_COUNT); controls gain H (history), B (your background), A (achievements, ending screen); the
        survival guide gains Background, History, Save / Load and Achievements entries and a pause menu entry that matches the real menu (DIFFICULTY
        is inside SETTINGS); game/__init__.py, game/event_data/__init__.py, the Project files list and the upgrade_data / achievements / map_data /
        vehicle_data docstrings match the code; the README's special survivor count is 33 events. Gameplay unchanged.
- 2.92-2.93: CONVOY SPRITES LOAD FASTER and WARM-UP QUEUE (drawing only): ui/convoy_ui._convoy_sprite sizes a picture from the full PNG's size
        (vehicle_rendering._art_size / art_rig_size) instead of building the pixelated sprite (a height can be one art pixel more than before;
        tools/check_art_sizes.py compares the sizes). ui/warmup.py builds the convoy's pictures ahead of time in the idle time of the frames (main()
        calls warm_convoy after display.flip(); config.WARMUP_ENABLED / WARMUP_MIN_MS / WARMUP_MAX_MS): one job per distinct vehicle look, restarted
        when the convoy, upgrades, window size, text size or scenery change; convoy._sharp_vehicle is a real LRU (SHARP_CACHE_LIMIT 320).
- 2.88-2.91: "Nothing Left Behind" and "Old School" count every vehicle added to the convoy (recovered, found, gifted or given by an event:
        Game.vehicles_added); the lifetime "Salvage Legend" counter counts only RECOVER VEHICLE. The achievements screen shows n/target for
        lifetime_counter, screens_visited and win_with_stat achievements; the ending popup keeps two lines for the reason; the confirm popup ends a
        too-long message with an ellipsis; a staged mission whose vehicle is lost after its pickup falls back one stage instead of soft-locking; berth
        purchases check scrap after the High Roller discount.
- 2.76-2.87: UPGRADE PICTURES. upgrade_data.UPGRADES entries may have an "overlay"; upgrade_overlays.OVERLAYS is the registry (piece files in
        assets/vehicles/upgrades/, one layout per vehicle: piece, x, y, scale in PNG pixels, a trailing True mirrors it; drawn in catalogue order).
        Pictures exist for Armour Plating (scale 0.9-1.1 only; not the already armoured vehicles), Cargo Racks, Reinforced Bumper, Engine Tune-up,
        Fuel Injectors, Extra Tank, Extra Seating and Mounted Gun; most have no layouts yet, so nothing changes on screen until layouts are added
        (checked at start: ValueError). To add one: PNGs, an OVERLAYS entry, "overlay" in upgrade_data. The canvas grows by overhang() so a bumper,
        rack or gun is not cut off (pieces below the PNG's bottom edge still are). NEW UPGRADE "Mounted Gun" (Defense, 10 scrap, +8 defense;
        upgrade_data.GUN_TYPES: not the bikes, the Tank, the Prototype Military Vehicle or the novelty / luxury / racing ones).
        tools/overlay_viewer.py adjusts layouts.
- 2.64-2.75: MENU OVER POPUPS: while an event, result, ABANDON, SCAVENGE or "are you sure?" popup is open the HUD's MENU button stays usable; the
        pause menu (also the one the window opens when it loses focus) sits OVER the popup, which is hidden meanwhile (Game.popups_suspended) and
        returns on BACK / ESC (a daycost / uninstall confirmation is parked in Game.menu_stash). HORDE AND ENDING STATS: defense also trims
        horde-attack kills (config.DEFENSE_KILLS_CUT_FACTOR = 0.25, at most 15% at the 60% cap; applied after Crowd Crusher, never below 1 kill; the
        message reads "Defense killed N zombies.", DEFENSE_ZOMBIES_PER_SURVIVOR = 10, display only). The ending popup shows "Zombies killed" and one
        "Survivors lost" row per kind of loss (condition_losses horde / event / seats; saved, older saves read 0, SAVE_VERSION stays 1;
        layout.popups_layout.END_STAT_ROWS = 8). A recovered vehicle comes back at config.RECOVERED_VEHICLE_HEALTH (70%). REPAIR, INSTALL UPGRADE and RECOVER
        VEHICLE ask "are you sure?" in an overrun node (the "daycost" popup). FIX: TROOP TRANSPORT (APC) spares config.TROOP_TRANSPORT_INJURIES_SPARED
        (1) survivors from horde-attack and ambush injuries (never below 0).
- 2.49-2.63: ABILITIES, BACKGROUNDS AND SCAVENGING (numbers in config.py unless noted). Scavenging crew: finds scale by 1 + (survivors - 8) x 0.05,
        clamped 0.6-2.0 (SCAVENGE_CREW_*; applied before background bonuses, flat ability bonuses are not multiplied). Military, Police, Government,
        Corporate and Civilian get three background-only travel events each (camp / checkpoint ones are "settlement"). Military Logistics also gives
        +10% speed (MILITARY_SPEED_BONUS, stacks with Pace Car, rounded once). Emergency Response (Police) cuts every event's horde-gap loss by 50%
        (min 1 km). Tactical Command (Mobile Command Vehicle): event choices that cost survivors cost 1 fewer, after defense. Presidential Authority
        (Presidential Limo, PRESIDENTIAL_*): people join more willingly, settlements refuse less, 25% cheaper survivor-joining choices (not Criminal),
        +4 ship berths. Hidden Stash (Armored Cash Truck): scrap does not count towards the cargo limit. Crowd Crusher (Monster Truck): daily horde
        kills -35% (min 1). High Roller (Limousine): every scrap cost -1 (upgrades never below 1). Water Purification (Mobile Laboratory): +3 water on
        any search that finds water. Curfew Patrol (Vintage Police Car): extra group members are children at x0.25 chance. config.scraps(count) gives
        "1 scrap" / "4 scraps". Achievement rewards are real (23 unlock bonus vehicles; The Long Road Again unlocks the special survivor events).
- 2.42-2.48: SETTINGS, KEYS, BACKGROUND INFO AND THE PACKAGE. Settings split into DISPLAY & SOUNDS, GAMEPLAY & CONTROLS, ACCESSIBILITY (the hover hint
        for TEXT SIZE / DIFFICULTY is off: screens.SHOW_SETTINGS_HOVER_HINTS = False). KEYBOARD FOCUS setting ("keyboard_focus" in settings.json, ON
        by default): when OFF, Tab / arrows move no focus, no outline is drawn and ENTER / SPACE press nothing, except YES on "are you sure?"; page
        turns, map stop, vehicle row, shortcut letters and Y / N still work (it can then only be switched on with the mouse). Convoy-screen focus
        follows the HUD's BACKGROUND icon: Left / Right go through actions, HISTORY, the HUD buttons, then "<" ">"; Up / Down move by layer. New-game
        difficulty step: Left / Right ring SANDBOX, BACK, START GAME, Easy, Normal, Hard. YOUR BACKGROUND: a HUD icon button (a small square under
        MENU in a narrow window, or none) and the B key open a read-only "background_info" screen (BACK / B / ESC / the icon return). THE PACKAGE:
        President Donald Trump. presidential_escort brings him aboard as a special survivor (first choice needs 3 free seats, the decoy 1); stage 4
        "Safe Passage" has an "escort" objective: the mission FAILS as soon as he leaves the convoy and completes only when the run ends WON with him
        aboard; a mission completed by the run ending pays no rewards.
        "Presidential Protection" needs the mission. Window code moved to app/window.py.
- 2.34-2.41: WEATHER (config.WEATHER / WEATHER_CHANGE_CHANCE / WEATHER_ENABLED / WEATHER_LIGHTNING): ten kinds picked by weight for the scenery (a
        desert has sandstorms and heatwaves, never snow), may change each travel day. Bad weather slows the convoy: each travel day loses (1 - speed)
        of a day, each whole lost day adds a day to the trip (journey["days"], journey["delay"] keeps the fraction). Storm, Blizzard, Sandstorm and
        Heatwave may damage every vehicle (defense does not reduce it). Side effects: Fog x1.5 and Storm x1.4 ambush chance, Heatwave one water feeds
        3 survivors instead of 5, Blizzard halves injury recovery. Weather is saved (older saves load as Clear). DIFFICULTY also shapes the road
        (config.DIFFICULTIES "bad_weather", "severe_weather", "ambush", "ambush_harm": Easy rarer bad weather and milder, fewer ambushes, Hard the
        opposite; damage and speed penalty unchanged). REDUCE MOTION accessibility option (no animation, bounce, dust or lightning). The harbour
        master's quota is two stages: evac_quota asks how to pay for extra berths, then evac_berths offers choices built from the live game
        (unaffordable ones shown locked; prices in BERTH_PRICES).
- 2.24-2.33: more vehicle abilities (vehicle_data.VEHICLE_ABILITIES): one per military vehicle (flat defense bonuses in config.MILITARY_DEFENSE_BONUS;
        Supply Run, Troop Transport, Armored Escort, Experimental Armor, Funeral Procession; Armored Escort does not touch ambush EVENT choices), Cold
        Storage, Fresh Rations, Fuel Reserve, the bikes' Scout (avoids road ambushes), Local Knowledge; construction vehicles (Bulldozer, Wrecking
        Ball Truck, Excavator, Crane Truck) reduce damage / horde-gap loss / injury or add scrap in events marked "obstacle": "wreckage" / "structure"
        (config.CONSTRUCTION_ABILITY_EFFECTS); the Clear the Road mission has its stage 1 back (The Machinery Yard: buy an Excavator or a Bulldozer).
        Event history colours (red loss / green gain). All four sceneries use pixel_art.BACKGROUND_BLOCK (5.3).
- 2.14-2.23: browser build (pygbag / pygame-ce): async main loop, platform_web.py (localStorage for settings / saves / achievements, viewport fit,
        browser fullscreen), touch.py (tap, swipe-to-scroll, long press = fast-forward), no QUIT GAME on the web, .ogg fallback, GitHub Pages
        workflow; convoy vehicles drawn 1.5x bigger. Bigger text where there is room; Windows DPI awareness; city and coast sceneries
        (map_data.scenery_for, test_scenery.py); the Pickup Truck's wheels spin (ui/wheels_ui.py, config.WHEEL_*).
- 2.7-2.13: Pacific evacuation finale (game/evacuation.py: three events, "berths" effect, config.EVACUATION_ENABLED / EVAC_BASE_BERTHS; tests
        expecting an instant win must play the events or set it False). Vehicles can be scavenged (map_data.SITE_VEHICLES; a YES / NO popup, free,
        needs a spare adult, joins damaged: config.VEHICLE_FIND_HEALTH, VEHICLE_SCAVENGE_ENABLED). Map overhaul: 14 stops per layout, 11 new sites,
        all five layouts redrawn so no roads cross (map_data._validate_geometry, checked at import); the Military Base is always a dead end and the
        only place military vehicles are recoverable (sandbox exempt). RESET button on the achievements screen; eleven rare special survivor events
        ("special_survivor" effect, "special_absent" requirement). Three trailers as upgrades (Utility 7 scrap, Flatbed 9, Travel 8; "group":
        "trailer" = one per vehicle; drawn behind the vehicle); the upgrade table pages. SANDBOX MODE: vehicles recoverable / upgradable at any stop;
        bonus vehicles hidden until unlocked (achievement_data "unlocks_vehicle").
- 1.99-2.6: backgrounds give their own starting vehicles (START GAME / Game.begin_game rebuilds the run); background abilities and the Criminal trait
        are active (game/background_rules.py, constants in background_data.py; "settlement" event flag) and balanced by simulated runs; the background
        screen shows the selected icon on the right (assets/icons/<background>_icon.png, 512 x 512); lore screen typing effect
        (config.LORE_TYPING_CPS, SPACE / ENTER skips);
        achievements (design doc 20.5: achievement_data.py, achievements.json, ACHIEVEMENTS pause-menu button and screen).
- 1.91-1.98: player backgrounds (design doc section 21; six cards after the lore screen; kept across restarts); eight new vehicles and a paged vehicle
        table (Game.vehicle_page); vehicle special abilities (design doc section 6; Game.has_ability / total_defense); desert scenery beyond the
        Mountain Pass; SPACE also speeds up the road animation (config.TRAVEL_ANIMATION_FAST_FORWARD); config.MAP_BG_PIXEL_ART;
        OVERRUN / RISKY labels get a dark backing.
- 1.83-1.90: vehicle upgrades (upgrade screen, upgrade_data.py; UPGRADE VEHICLE replaces RECOVER VEHICLE for owned vehicles), Game(music=None,
        sound=None) injected audio for tests, survivor conditions (game/conditions.py: hunger / thirst / injury; ambushes and horde attacks injure),
        three save slots (savegame.py; SAVE / LOAD page, LOAD GAME on the title screen), "stockpile" missions (MissionManager.on_resources_changed).
- 1.72-1.82: paced journeys (TRAVELLING... banner, one day per second, a pause after every event, input locked except MENU, hold SPACE to
        fast-forward, engine sound loop; headless play and tests travel instantly); the game pauses when the window loses focus or is minimized; the
        road animation has its own clock; EVENT HISTORY screen (H / RECENT EVENTS bar); unaffordable payment choices greyed out; HUD title and sprites
        follow the text-size setting; side-by-side map layout; vehicles screen CONVOY TOTALS box and hover / click rows; hand cursor over everything
        clickable; the convoy scene keeps pixelated sprites while vehicle cards use the original PNG shrunk smoothly.
- 1.63-1.71: app/ package (window.py, popups.py, rendering.py; behaviour unchanged); fullscreen is plain FULLSCREEN at the desktop size; the window
        opens at WIDTH x HEIGHT (maximize / DPI awareness tried and removed: tiny window, crash); ABANDON A VEHICLE multi-select popup when adults <
        vehicles (automatic headless); unaffordable event choices refused by EventManager.resolve_choice.
- 1.41-1.62: journeys of several days with daily ambush / scrap rolls and events; fuel use from distance and combined fuel_consumption; the horde
        attacks daily at gap 0 (the run is lost only when no survivor is left); REPAIR only while stopped, takes a day; the map follows each run's
        layout; keyboard focus on the convoy screen and SCAVENGE popup; RESTART GAME returns to the lore screen; per-button click sounds; saved
        settings (settings_store.py); SANDBOX MODE; LOW FUEL / NO FUEL on the HUD;
        pixel-art UI (widgets.draw_panel / draw_frame, un-smoothed text, optional assets/fonts/pixel.ttf).
- 1.1-1.40: core gameplay (vehicles, travel, hordes, scavenging, events); PNG and pixel art; multiple scavenging sites; title, lore, menu, settings,
        credits and instructions screens; resizable layouts; keyboard-only controls; accessibility options; text scaling; layout / ui / game packages;
        3x2 HUD; confirmation popups; fullscreen (F11); clickable credits; MENU button on all run screens;
        scrolling convoy with bouncing vehicles and dust effects.
"""

import asyncio   # the browser (pygbag) needs an async main loop that yields once per frame
import time

import pygame

from platform_web import IS_WEB
from config import (LOADING_BUDGET_MS, LOADING_MIN_MS, SECRET_DIFFICULTY, TRAVEL_ANIMATION_FAST_FORWARD, TRAVEL_FAST_FORWARD, WARMUP_ENABLED,
                    WARMUP_MAX_MS, WARMUP_MIN_MS)
from credits_items import reset_credits_page, turn_credits_page
from app.buttons import (make_abandon_buttons, make_buttons, make_confirm_buttons, make_end_buttons,
                     make_site_buttons)
from paging import clamp_pages, turn_upgrade_page, upgrade_page
import settings_store
from game import Game
from sound_manager import EVENT_GROUP_PRELOAD, cue_for_event, cue_for_choice, loop_seconds_for_event, seconds_for_event
from app.keys import ROW_CLICK_LABEL, KeyNav, play_click, press_button, press_convoy_control
from app.cursor import clickable_under_mouse, reset_cursor, update_mouse_cursor
from layout import FPS, HEIGHT, WIDTH, calculate_layout, menu_layout, node_at, vehicle_row_at, vehicles_layout
from layout.upgrade_layout import upgrade_row_at
from theme import BG
from ui.travel_banner import draw_travel_banner
from ui.convoy_ui import set_animation_paused, set_animation_speed, vehicle_control_at, vehicle_label_at
from ui.loading_screen import draw_loading, stutter
from ui.screens import draw_brand
from ui.warmup_ui import warm_convoy
from ui import (SCROLL_STEP, clamp_history, scroll_instructions, reset_instructions_scroll,
                handle_event_click, handle_result_click, make_event_buttons)
from ui.vehicles_screen import vehicle_table_order
from app import window, popups, rendering, touch

BRAND_SCREENS = ("menu", "difficulty", "settings", "credits", "instructions", "achievements")   # pause-menu pages and the new-game difficulty step (no HUD before a run)
REPEAT_KEYS = (pygame.K_TAB, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_PAGEUP,
               pygame.K_PAGEDOWN)   # the keys that may repeat (Left / Right also move a vehicle along the convoy)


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

    settings_store.apply_saved()   # the saved accessibility palette (settings.json), before anything is drawn

    game = Game()
    game.animate_travel = True        # journeys run day by day on a timer (Game.update_travel), not all at once
    game.interactive_abandon = True   # a convoy without enough adult drivers asks which vehicle to give up (popup)
    game.vehicle_scavenging = True    # a search can find a vehicle; a YES / NO popup asks whether to take it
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
    result_sound_event = None    # the event whose sound the result popup of its chosen option plays again (None: none)
    result_sound_restarted = False
    result_sound_choice = None    # which option (0, 1, ...) the player picked on that event
    last_menu_page = game.menu_page   # to restart the keyboard focus when the menu shows the save slots (or leaves them)
    nav = KeyNav()              # the keyboard focus (keys.py)
    held = set()                # keys currently down, to tell a held key's repeats from a fresh press
    away = False                # the window lost focus or is minimized: paused, music off
    minimized = False           # minimized: nothing is drawn either
    last_started = False        # game.started last frame, to notice a run beginning (START GAME / a loaded save)
    last_mission_manager = None # a loaded save builds a new MissionManager: that also marks a run beginning
    loading = False             # the loading screen is showing: the sounds of the run are being read
    loading_began = 0.0         # when it began (time.time()), for the minimum time
    loading_total = 1           # how many sounds were waiting when it began (the progress bar's full length; 0 = none, the bar follows the clock)

    while running:
        dt = min(0.25, CLOCK.tick(5 if minimized else FPS) / 1000.0)   # seconds since the last frame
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
        layout = calculate_layout(*size)

        # (Pending confirmations end when their screen is left: Game.screen does that cleanup itself.)
        clamp_screens(game, size)   # survivors / missions pages and the history scroll stay valid when the window changes

        def touch_grab(pos):   # a finger going down on a convoy name label drags it: touch.py must not hold that press back
            return (game.screen == "convoy" and game.status == "playing" and not game.on_road() and not game.site_picker
                    and not game.event_manager.active and not game.popups_suspended()
                    and vehicle_label_at(pos) is not None and vehicle_control_at(pos) is None)

        for event in touch.filter(pygame.event.get(), size, grab=touch_grab):
            if loading:   # the loading screen takes no input (closing the window and resizing still work)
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
            if event.type == pygame.KEYDOWN:
                repeated = event.key in held
                held.add(event.key)
                if repeated and event.key not in REPEAT_KEYS:
                    continue   # holding ENTER / SPACE / ESC / a letter must not press again and again
                if event.key == pygame.K_F11:
                    game.toggle_fullscreen()   # fullscreen on every screen and over every popup
                    continue
            elif event.type == pygame.KEYUP:
                held.discard(event.key)
            elif event.type in (getattr(pygame, "WINDOWFOCUSLOST", None), getattr(pygame, "WINDOWMINIMIZED", None)):
                held.clear()
                if event.type == getattr(pygame, "WINDOWMINIMIZED", None):
                    minimized = True
                if not away:
                    away = True
                    game.auto_pause()                  # to the pause menu (during a run)
                    game.music_manager.pause_music()   # after auto_pause, which switches to the menu track
            elif event.type in (getattr(pygame, "WINDOWFOCUSGAINED", None), getattr(pygame, "WINDOWRESTORED", None)):
                if event.type == getattr(pygame, "WINDOWRESTORED", None):
                    minimized = False
                if away:
                    away = False
                    game.update_music()   # like UNMUTE: the current screen's track, or silence while muted

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                SCREEN = window.handle_resize(event, SCREEN)
                size = SCREEN.get_size()
                layout = calculate_layout(*size)
                clamp_screens(game, size)
                continue
            elif popups.menu_over_popup(game) and (
                    (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                     and any(b.label == "MENU" and b.rect.collidepoint(event.pos) for b in make_buttons(game, layout)))
                    or (event.type == pygame.KEYDOWN and event.key == pygame.K_o)):
                game.toggle_menu()   # the MENU button / O over a popup: the pause menu opens on top of it
                play_click(game, "MENU")
            elif event.type == pygame.MOUSEWHEEL and game.screen == "instructions" and not (
                    result_up or event_up):
                scroll_instructions(game, SCREEN.get_size(), -event.y * SCROLL_STEP)
            elif event.type == pygame.MOUSEWHEEL and game.screen == "vehicles" and not (
                    confirm_up or result_up or event_up or abandon_up):
                if event.y:   # wheel up: the page before; clamp_screens keeps it in range
                    game.vehicle_page = getattr(game, "vehicle_page", 0) + (-1 if event.y > 0 else 1)
            elif event.type == pygame.MOUSEWHEEL and game.screen == "upgrade" and not (
                    confirm_up or result_up or event_up or abandon_up):
                if event.y:   # a paged upgrade table: wheel up is the page before (turn_upgrade_page keeps it in range)
                    turn_upgrade_page(game, SCREEN.get_size(),
                                      upgrade_page(game, SCREEN.get_size()) + (-1 if event.y > 0 else 1))
            elif event.type == pygame.MOUSEWHEEL and game.screen == "history" and not (
                    confirm_up or result_up or event_up):
                game.scroll_history(-event.y * 3)   # three rows a notch; clamp_screens keeps it in range
            elif event.type == pygame.MOUSEWHEEL and game.screen == "achievements" and not (
                    confirm_up or result_up or event_up):
                if event.y:   # wheel up: the page before; clamp_screens keeps it in range
                    game.achievement_page += -1 if event.y > 0 else 1
            elif event.type == pygame.MOUSEWHEEL and game.screen == "credits" and not (
                    confirm_up or result_up or event_up):
                if event.y:
                    turn_credits_page(SCREEN.get_size(), -1 if event.y > 0 else 1)   # wheel up: the page before
            elif abandon_up:
                # "Which vehicle to abandon?" is modal and cannot be cancelled: only it takes input (F11 and closing the
                # window still work).
                abandon_buttons = make_abandon_buttons(game, size)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for button in abandon_buttons:
                        if button.clicked(event.pos):
                            press_button(game, button)
                            break
                elif event.type == pygame.KEYDOWN:
                    nav.abandon_key(game, event, abandon_buttons)
            elif confirm_up:
                # "Are you sure?" (RESTART GAME / TITLE SCREEN / QUIT GAME) is modal: only it takes input.
                confirm_buttons = make_confirm_buttons(game, size)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for button in confirm_buttons:
                        if button.clicked(event.pos):
                            button.action()
                            play_click(game)
                            break
                elif event.type == pygame.KEYDOWN:
                    nav.confirm_key(game, event, confirm_buttons)
            elif result_up:
                # The result of the chosen option: wait for OK (click, Enter, Space or ESC) before going on.
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if handle_result_click(event.pos, game.event_result, size):
                        game.dismiss_result_and_offer()   # a scavenged vehicle's YES / NO question follows the result
                        play_click(game, "OK")
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER,
                                                                    pygame.K_SPACE, pygame.K_ESCAPE):
                    game.dismiss_result_and_offer()
                    play_click(game, "OK")
            elif event_up:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    choice = handle_event_click(event.pos, game.event_manager.current_event, size, game)
                    if choice is not None:
                        play_click(game, "EVENT CHOICE")
                        game.resolve_event_choice(choice)
                        result_sound_choice = choice
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    choice = event.key - pygame.K_1
                    if game.event_manager.can_choose(game, choice):   # not one the convoy cannot pay for
                        play_click(game, "EVENT CHOICE")
                        game.resolve_event_choice(choice)
                        result_sound_choice = choice
                elif event.type == pygame.KEYDOWN:
                    # Tab / arrows move the focus outline; ENTER / SPACE select the focused choice (keys.py).
                    choice = nav.event_key(game, event, make_event_buttons(game.event_manager.current_event, size, game))
                    if choice is not None:
                        game.resolve_event_choice(choice)
                        result_sound_choice = choice
            elif event.type == pygame.KEYDOWN:
                if game.on_road() and event.key not in (pygame.K_o, pygame.K_ESCAPE):
                    continue   # travelling: only the pause menu (O / ESC) takes keys
                # Keyboard play (keys.py): the focus moves through the buttons the keys act on, the screen's or the
                # ending popup's.
                kind = popups.popup_kind(game)
                keys_target = popups.popup_buttons(game, size) if kind in ("end", "sites") else make_buttons(game, layout)
                if not nav.handle_key(game, event, keys_target, kind, size) and not IS_WEB:
                    running = False   # (a web page cannot close itself, so the second ESC on the title screen does nothing there)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos   # raw window pixels on every screen
                if game.site_picker and not hidden and game.status == "playing":
                    site_buttons = make_site_buttons(game, size)   # the SCAVENGE popup is modal
                    for i, button in enumerate(site_buttons):
                        if button.clicked(pos):
                            press_button(game, button)
                            nav.after_site_pick(site_buttons, i)   # a picked site: the focus moves to SCAVENGE
                            break
                elif game.status == "playing" or game.screen in ("history", "achievements"):   # history and achievements are also clickable after the run ended
                    if game.screen == "vehicles":
                        # The same geometry the table is drawn with (layout.vehicles_layout).
                        index = vehicle_row_at(layout["width"], layout["height"], pos, len(vehicle_table_order(game)),
                                               getattr(game, "vehicle_page", 0))   # an index into all vehicles, whatever the page
                        vehicle_names = vehicle_table_order(game)   # owned vehicles first, as the table is drawn
                        if index is not None and 0 <= index < len(vehicle_names):
                            if vehicle_names[index] != game.selected_vehicle_type:
                                game.abandon_confirm = None  # picking another row cancels a pending abandon
                            game.selected_vehicle_type = vehicle_names[index]
                            play_click(game, ROW_CLICK_LABEL)   # the rows are not buttons, so they need their own click
                    if game.screen == "upgrade":
                        # The same geometry the upgrade table is drawn with (layout.upgrade_layout.upgrade_layout).
                        upgrade_ids = [upgrade["id"] for upgrade in game.available_upgrades()]
                        index = upgrade_row_at(layout["width"], layout["height"], pos, len(upgrade_ids),
                                               upgrade_page(game, (layout["width"], layout["height"])))   # an index into all upgrades, whatever the page
                        if index is not None and 0 <= index < len(upgrade_ids):
                            game.select_upgrade(upgrade_ids[index])
                            play_click(game, ROW_CLICK_LABEL)   # the rows are not buttons, so they need their own click
                    if game.screen == "map":
                        # The same positions the map is drawn with (layout.map_layout).
                        stop = node_at(layout["width"], layout["height"], pos)
                        if stop is not None:
                            game.select_destination(stop)   # any stop to look at; travel() only goes to connected ones
                            play_click(game, "MAP STOP")   # the stops are not buttons, so they need their own click
                    # The selected vehicle's arrows / info icon (drawn over the scene) win over everything under them.
                    control = vehicle_control_at(pos) if game.screen == "convoy" and not game.on_road() else None
                    # Built with the same layout the screen is drawn with, so clicks match the buttons on screen.
                    buttons = make_buttons(game, layout) if control is None else []
                    if game.on_road():
                        buttons = [b for b in buttons if b.label == "MENU"]   # travelling: only MENU is clickable
                    for button in buttons:
                        if button.clicked(pos):
                            press_button(game, button)
                            break
                    else:
                        # No button was hit (so the scroll arrows over the scene win): a click on a vehicle's name label
                        # selects that vehicle (its arrows and info icon appear; a second click deselects it), and the
                        # selected vehicle's own controls move it or open its entry in the vehicles screen.
                        if control is not None:
                            press_convoy_control(game, *control)
                        elif game.screen == "convoy" and not game.on_road():
                            label_type = vehicle_label_at(pos)
                            if pygame.Rect(layout["minimap"]).collidepoint(pos):
                                game.screen = "map"   # the minimap acts as a giant TRAVEL button
                                play_click(game, "TRAVEL")
                            elif label_type is not None:
                                game.begin_convoy_press(label_type, pos)   # a click selects on release; a drag moves the vehicle
                else:
                    for button in make_end_buttons(game, size):   # victory / game over screen
                        if button.clicked(pos):
                            button.action()
                            play_click(game)
                            break
            elif event.type == pygame.MOUSEMOTION and game.convoy_drag is not None:
                game.convoy_drag_motion(event.pos)   # a pressed convoy name label: past a few pixels it becomes a drag
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and game.convoy_drag is not None:
                if game.end_convoy_press() is not None:   # "click": selected / deselected, "drop": the dragged vehicle was let go
                    play_click(game, ROW_CLICK_LABEL)

        if game.convoy_drag is not None and touch.CHECK_BUTTON_STATE and not pygame.mouse.get_pressed()[0]:
            game.convoy_drag = None   # the release was lost (focus change, pointer left the window): the order stays where it is

        if getattr(game, "quit_requested", False):   # the pause menu's QUIT GAME, after its confirmation
            if IS_WEB:
                game.quit_requested = False   # nothing to quit to in a browser tab
            else:
                running = False

        # A run has just begun (START GAME on the difficulty screen, or a loaded save): read its sounds behind a loading screen
        # before the convoy appears, so nothing is decoded while the music plays. It always shows, for at least LOADING_MIN_MS.
        run_began = game.started and (not last_started or game.mission_manager is not last_mission_manager)
        last_started, last_mission_manager = game.started, game.mission_manager
        if run_began and not loading:
            loading_total = game.sound_manager.request_run_sounds(game)   # 0 when every sound is already loaded
            loading = True   # always shown, even when every sound is already loaded (the same for every new game or loaded save)
            loading_began = time.time()
            game.music_manager.pause_music()   # the music would crackle while the files are decoded; it resumes below

        if minimized:
            await asyncio.sleep(0)   # keep the browser responsive
            continue   # nothing to draw while minimized

        if loading:
            remaining = game.sound_manager.update_preload(LOADING_BUDGET_MS)
            SCREEN = pygame.display.get_surface() or SCREEN
            waited = (time.time() - loading_began) * 1000.0
            clock_share = stutter(waited / LOADING_MIN_MS)   # climbs, stalls, jumps: a straight line looks fake
            # The bar is the slower of the sounds and the clock, so it always fills visibly (never 100% at once, even with nothing to load).
            progress = min(1.0 - remaining / loading_total, clock_share) if loading_total else clock_share
            draw_loading(SCREEN, progress)
            pygame.display.flip()
            if remaining == 0 and waited >= LOADING_MIN_MS:
                loading = False
                game.update_music()   # the music carries on (or stays silent while muted)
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
        if game.screen == "lore" and not away and game.update_lore(dt):   # the lore screen's typing effect
            game.sound_manager.play_typing()
        # the road animation (scroll, bounce, dust) speeds up too, by its own constant
        set_animation_speed(TRAVEL_ANIMATION_FAST_FORWARD if space_down and game.travelling() else 1)
        # hold: while a journey is only interrupted (event, result, abandon popup, pause menu) the engine pauses and carries on
        # from the same spot; it fades out only when the journey has really ended (arrival, run over).
        game.sound_manager.set_loop("engine", game.travelling(),
                                    hold=bool(game.journey) and game.status == "playing")
        # Sounds are loaded a few ms per frame, only the groups that are likely soon (sound_manager.PRELOAD_GROUPS): the everyday
        # ones (ambushes and sirens included) from the start, the port when the evacuation opens, a mission's own sounds when it is accepted.
        game.sound_manager.preload_for_missions(game.mission_manager)   # A Little Sweetness / Strange Music: their sounds load once accepted
        # The chosen background's own events (Civilian: the community garden) and the unlocked special survivor events load too, so none
        # of them has to be read from disk when its popup opens. The background only counts once the game has started.
        if game.started:
            game.sound_manager.request_group("startup")   # the everyday sounds load once the run begins, not at launch (free once queued)
            game.sound_manager.preload_for_background(game.background)
        if game.achievements is not None:
            game.sound_manager.preload_for_event_groups(
                EVENT_GROUP_PRELOAD if game.sandbox else game.achievements.unlocked_event_groups())   # (sandbox allows every group)
        game.sound_manager.preload_for_event(game.event_manager.current_event)
        game.sound_manager.update_preload()
        # The music stays dipped for the whole journey (engine, event popups, results), so it doesn't pump up and down at
        # every stop. It goes much quieter while an event popup's sound plays, and only returns to full once the journey ends.
        journey_on = bool(game.journey) and game.status == "playing"
        event_sfx = game.sound_manager.event_sound_playing()
        game.music_manager.set_ducking(
            game.sound_manager.enabled and (journey_on or event_sfx), deep=event_sfx)
        # Zombie sounds of the open event popup (sound_manager.EVENT_SOUNDS): they play while the popup is open, pause while the
        # pause menu is over it (or the window is out of focus) and fade out once the choice is made.
        # After a choice the result popup plays the sound of the chosen option (sound_data.EVENT_CHOICE_SOUNDS), or the event's own
        # sound again when that option has none. The event is remembered while it is open, and its result uses it until dismissed.
        open_event = game.event_manager.current_event
        if open_event:
            result_sound_event, result_sound_restarted, result_sound_choice = open_event, False, None
        elif not game.event_result:
            result_sound_event = None
        sound_event = open_event or (result_sound_event if game.event_result else None)
        if sound_event is open_event:
            event_cue = cue_for_event(sound_event) if game.status == "playing" else None
        else:
            event_cue = cue_for_choice(sound_event, result_sound_choice) if game.status == "playing" else None
            if not result_sound_restarted:   # the result has just opened: its sound starts from the beginning
                result_sound_restarted = True
                game.sound_manager.restart_event_sound()
                if event_cue != cue_for_event(sound_event):   # a sound of its own: the description's sound fades out first
                    game.sound_manager.set_event_sound(None, active=False, hold=False)
        game.sound_manager.set_event_sound(event_cue, active=not (game.popups_suspended() or away),
                                           hold=event_cue is not None,
                                           seconds=seconds_for_event(sound_event),
                                           loop_seconds=loop_seconds_for_event(sound_event))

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
        popup = popups.popup_buttons(game, size)
        menu_button = next((b for b in screen_buttons if b.label == "MENU"), None)
        cursor_buttons = screen_buttons if popup is None else popup
        if popup is not None and menu_button is not None and popups.menu_over_popup(game):
            cursor_buttons = list(popup) + [menu_button]   # the MENU button stays clickable over a popup
        update_mouse_cursor(cursor_buttons, clickable_under_mouse(game, layout, popup is not None),
                            dragging=bool(game.convoy_drag and game.convoy_drag["active"]))

        # The keyboard focus outline goes on the open popup's buttons (event, result, ending, SCAVENGE), or on the
        # screen's buttons when no popup is open.
        kind = popups.popup_kind(game)
        focus_target = screen_buttons if kind is None else popup
        if game.menu_page != last_menu_page:   # the menu's buttons and the save slots are different lists: focus starts afresh
            nav.context = None
            last_menu_page = game.menu_page
        nav.sync(game, focus_target, kind)
        nav.apply(focus_target)

        # The road animation only runs while the scene can be seen: not in the pause menu or any other screen, and not
        # while the window is out of focus.
        set_animation_paused(away or game.screen not in ("title", "lore", "convoy"))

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
        popups.draw_popups(SCREEN, game, popup, menu_button)

        pygame.display.flip()
        if WARMUP_ENABLED and not away:
            # The picture is on screen: use the idle time that is left of the frame to build the convoy's vehicle pictures,
            # tyres and tracks ahead of time (ui/warmup_ui.py), so scrolling a long convoy does not stall on first sight.
            idle_ms = 1000.0 / FPS - (time.perf_counter() - frame_start) * 1000.0
            warm_convoy(game, size, layout, max(WARMUP_MIN_MS, min(WARMUP_MAX_MS, idle_ms - 1.0)))
        await asyncio.sleep(0)   # hand control back to the browser once per frame (pygbag requirement)

    if not IS_WEB:
        pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())

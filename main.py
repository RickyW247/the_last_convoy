"""THE LAST CONVOY — Prototype README
Version: 2.74

Development / versioning convention:
- For every update, increment the version number (e.g. 2.43 -> 2.44; the numbering went from 1.99 straight to 2.0).
- Keep this README-style summary at the top of main.py updated to reflect current capabilities.
- Add a brief version-history entry for the update; avoid changing gameplay unless requested.
- Keep this README concise: when it grows long, summarize capabilities and older version history
  a bit, while retaining the most important information. Do this on every update without being asked.

Current capabilities:
- Pygame survival prototype: drive a convoy along a branching highway map to the Pacific Coast. Flow: title screen
  (big PLAY and LOAD GAME, a small MENU button in the top right corner), lore screen (CONTINUE), background screen (CONTINUE), 
  difficulty screen (START GAME). Reaching the coast starts the Pacific evacuation (below); escaping aboard the ship wins. 
  The ending screen (win or loss) shows the reason, days survived, survivors left, stops visited, vehicles lost, distance and difficulty.
- Resizable window (min 640 x 480): every screen and popup is laid out in real window pixels (layout/ package); fonts
  and rows scale with the window and the text-size setting (textscale.py). Mouse positions are raw window coordinates.
- Map screen: info panel under the map, or in a column beside it whenever that shows a bigger map (a wide, low
  window), whatever the text size (layout/map.py). Map: one of five predefined layouts per run (map_data.LAYOUTS). All share Start, 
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
  ui/convoy.py BACKGROUNDS lists each scenery's file, art block, loop mode and road height.
- Pacific evacuation (design doc 2.3 / 19.2; game/evacuation.py, config.EVACUATION_ENABLED / EVAC_BASE_BERTHS): arriving at the coast no 
  longer wins at once. Three scripted events ("trigger": "evacuation" in event_data.py, opened by id in order) follow: The Port Gate, 
  The Harbour Master's Quota (two stages: how to pay, then how many berths, see 2.39), Loading Under Fire. The ship has EVAC_BASE_BERTHS 
  (16) places; choices can add berths (new "berths" effect, shown as "+N ship berths" and "Ship berths +N" in the result), cost supplies 
  / vehicles / health, and move the horde gap as usual (no extra timer). Then the convoy boards: a horde at gap 0 attacks once, 
  min(survivors, berths) survivors escape (Game.survivors becomes that number; Game.survivors_left_behind is the rest) and the ending 
  says how many were left on the dock. Nobody aboard = the run is lost. EVACUATION_ENABLED = False restores the old instant win (handy for tests).
- Horde: gap = convoy position - horde position (westward widens, eastward narrows, the horde advances daily). Defense trims attack kills slightly (max 15%).
  Danger levels Distant / Approaching / Close / Overrun show on the HUD (in words next to HORDE), event log and background; at gap 0 
  the horde attacks daily (kills survivors, wrecks vehicles); routes that would let it catch up show red / orange, on the map and minimap.
- Weather (game/weather.py, ui/weather.py; numbers in config.WEATHER): Clear, Cloudy, Rain, Heavy Rain, Fog, Snow, Storm, Blizzard, 
  Sandstorm, Heatwave. It may change each travel day (by weight for the scenery) and only acts on the road: slower weather lengthens 
  the trip by whole days (more food, water and horde advance; fuel is paid at departure and does not change), and the four worst kinds 
  may also damage every vehicle. Effects are drawn on the convoy scene.
  Difficulty changes how LIKELY bad / severe weather is (config.DIFFICULTIES), never its speed penalty or damage.
  Side effects on the road (config.WEATHER "ambush_factor" / "survivors_per_water" / "injury_recovery"; Game.weather_ambush_factor /
  survivors_per_water / weather_injury_recovery_factor): Fog and Storm raise the daily ambush chance (x1.5 / x1.4), a Heatwave makes
  one water feed 3 survivors instead of 4, a Blizzard halves injury recovery. The log names the effect when the weather arrives.
- Road ambushes: chance per travel day and harm follow the difficulty (config.DIFFICULTIES "ambush" / "ambush_harm"): Easy fewer and milder,
  Hard more often and harsher (automatic ambush damage and injuries, and every loss of an ambush event choice; gains are unchanged).
- HUD: title / location / day on the left, then a 3 x 2 grid of cells, each a label over a bar: FUEL, CONVOY HP, HORDE
  (gap in km + danger state) and, below, CARGO (two cells wide: ONE bar shared by FOOD, WATER and SCRAP against the cargo
  capacity, with their numbers) and SURVIVORS (seats). The label size is chosen for the widest text, so it does not
  change while the numbers change. The title follows the text-size setting like every heading; the location and day
  keep their size (the location wraps to a second line before it shrinks, the title gives way first).
- Vehicles: 59 types (vehicle_data.VEHICLE_SPECS; start: pickup truck, passenger van, school bus); recover them at stops with a Truck Stop,
  Repair Depot or Military Installation, or abandon them. For an owned vehicle the vehicles screen's RECOVER VEHICLE
  button is UPGRADE VEHICLE: it opens the upgrade screen (rows: Up / Down or click; INSTALL UPGRADE; BACK / ESC), where
  scrap buys the upgrades that fit the vehicle (upgrade_data.py: armour, defense, engine, fuel, cargo, passenger, trailer; every vehicle can
  take the general ones, the bikes only armour, bumper, engine, injectors and the extra tank), the table pages (PREVIOUS / NEXT, 
  Left / Right, PgUp / PgDn, mouse wheel) when its rows do not fit, again only at stops with a Truck Stop, Repair Depot or Military Installation. 
  An upgrade changes the vehicle's stats at once (the vehicle table, the card and the convoy totals show them), stays installed, and is 
  kept if the vehicle is abandoned and recovered later. Trailers (Utility, Flatbed, Travel; the Semi-Truck's own Cargo Trailer): 
  a vehicle tows ONE, so the installed one must be uninstalled first; every vehicle but the three bikes can tow the three; they are drawn 
  behind the vehicle with their own dust (ui/vehicle_rendering.get_rig_sprite; size factors: upgrade_data.TRAILER_SCENE_SIZE), the Semi's 
  replaces its sprite (semi_truck_trailer.png). Convoy health is the sum of vehicle health; ambushes hit every vehicle; REPAIR restores 
  25% of max health; special abilities (design doc section 6; vehicle_data.VEHICLE_ABILITIES / ABILITY_INFO, numbers in config.py): 
  Ambulance Medical Care, one military ability each (Humvee Reinforced Protection, Cargo Truck Supply Run, APC Troop Transport, 
  Tank Armored Escort, Prototype Experimental Armor, Hearse Funeral Procession, Mobile Command Vehicle Tactical Command: fewer survivors lost in events), where every military vehicle but the Command Vehicle 
  also adds a flat convoy defense bonus (Humvee +5, Cargo Truck +4, APC +8, Tank +10, Prototype +20; config.MILITARY_DEFENSE_BONUS), 
  Tow Truck Recovery Support, and the construction vehicles (Bulldozer Plough Through,
  Wrecking Ball Truck Demolition, Excavator Dig and Shore, Crane Truck Heavy Lift: they soften or sweeten event choices marked "obstacle", 
  i.e. blocked roads and damaged bridges; config.CONSTRUCTION_ABILITY_EFFECTS, effect_handler.obstacle_adjusted), shown on the vehicle card; 
  each defense point cuts ambush damage by 1% (cap 60%). Vehicle sprites are drawn at whole-number scales (ui/common.whole_scale) 
  so the pixel art keeps even pixels.
- SCAVENGE: pick a site in the popup, confirm with SCAVENGE (single-site stops search at once); a search takes a day
  and ends in a result popup; survivors can be found, and sometimes an abandoned vehicle that fits the site (the player chooses whether 
  to take it). Cargo capacity limits food, water and scrap combined; fuel and passengers have their own capacities.
- Backgrounds (design doc section 21; numbers in background_data.py, rules in game/background_rules.py): Military: military vehicles cost
  1 scrap less to recover and to upgrade (Game.upgrade_price, shown on the upgrade screen) and heal 40% more per REPAIR, and the whole convoy travels 10% faster (any vehicles); Police:
  every event choice costs half the horde-gap time (all events, no flag needed); Government: a scavenge search may yield extra supplies; Corporate: REPAIR and
  recovery cost 1 scrap less; Civilian: every other REPAIR gives 1 scrap back; Criminal: stashes at Truck Stops / Depots / Garages /
  Warehouses / Hardware Stores, but fewer people join (scavenging and event rescues) and "settlement"
  events are sometimes skipped. Event data: "settlement" flag and a "background" requirement. Every background has three
  background-only travel events of its own (background_event_data.py, 18 in all).
- Survival: daily use is 1 food per 5 survivors and 1 water per 4 (rounded up). Each vehicle needs an adult driver; with
  more vehicles than adults a forced "ABANDON A VEHICLE" popup pauses the day / journey and the player ticks every
  vehicle to give up in that one popup (the least valuable ones start ticked and are marked "*" / SUGGESTED; ABANDON works
  once exactly Game.abandon_need() are ticked; Game.interactive_abandon, set by main.setup(); headless play drops them at
  once). Survivor conditions (conditions.py): a day without enough food / water moves survivors fed -> hungry -> starving
  (hydrated -> thirsty -> dehydrated) and starving / dehydrated ones leave, several per day; enough supplies restore
  everyone at once. Horde attacks and events ("injury" effect) injure survivors: injured -> critical -> dies, slow recovery,
  faster with an ambulance.
- Travel events: each day on the road may bring a weighted random event (event_data.py) offers 2-3 choices with declarative
  effects on resources, survivors, vehicle health or the horde gap; a result screen lists every change. A resource never
  goes below 0 and a loss takes only that resource. A choice marked "payment": True (a repair, rescue or trade the player
  pays for) is greyed out when the convoy cannot pay ("[need 3 scrap, have 1]"; if none is affordable all stay open); any
  other choice is a penalty ("[lose up to 12 water]"): always pickable, it takes what is available
  (effect_handler.is_payment / resource_costs / shortfalls / affordable_flags).
- Missions (mission_data.py, mission_event_data.py): multi-stage missions play one stage at a time, tied to dedicated mission events. 
  Clear the Road: stage 1 The Machinery Yard (buy an Excavator for 20 scrap or a Bulldozer for 18, or go without), 
  stage 2 A Wall of Wrecks (the Heavy Machinery event; owning those machines improves the roll).
- Journeys are paced (config.TRAVEL_*_DELAY): after TRAVEL the convoy screen shows a TRAVELLING... banner (destination, day
  x of y); one day passes per second, an event's result is followed by a longer pause, and only the MENU button (O / ESC)
  works until the convoy arrives; holding SPACE speeds it up. A looping engine sound plays while on the road
  (sound_manager.LOOP_SOUNDS, assets/sound_effects/engine.wav). Game.animate_travel is on only in the real game (setup()).
- Special survivor events (special_event_data.py): eleven very rare events (weight 0.2), one per special series (The Walking Dead, 
  its Telltale game, The Last of Us, Resident Evil, Shaun of the Dead, Zombieland, Dead Rising, World War Z, Dying Light, Warm Bodies, 
  I Am Legend), built on its plot; a choice can bring special survivors aboard (fixed name, gender and age; never two copies at once).
- Event history: the whole RECENT EVENTS bar is a button with a "HISTORY [H]" tag (also H on any run screen) opening
  the EVENT HISTORY screen: every message of the run, newest first, under "Day 8 - <place>" headers (history_log.py;
  Game.history), scrolled with the wheel, PgUp / PgDn / Home / End, Up / Down or NEWER / OLDER; BACK / H / ESC return.
- Your background: a square icon button in the HUD (the background's own icon) opens YOUR BACKGROUND, the read-only version of the background
  screen (name, blurb, starting vehicles, ability, trait, playstyle) from any screen of a run; BACK / B / ESC / the icon again return to where 
  it was opened from, no time passes (Game.open_background_info; layout.backgrounds.background_info_layout, ui.backgrounds.draw_background_info_screen). 
  The icon sits between the title block and the stat cells, as tall as the HUD (trimmed by a few pixels if that keeps the labels their size, 
  never below 75% of the HUD height), when the stat labels keep their size (the cells all shorten equally); otherwise it is a smaller square 
  UNDER MENU, and with no room at all there is no button (B still works) (layout.hud.hud_layout). Hovering it shows "BACKGROUND" under it.
- Screens: convoy, vehicle table (paged), map, survivors and missions (paged), pause menu (SETTINGS, INSTRUCTIONS,
  SAVE / LOAD, MUTE MUSIC, then CREDITS (only in the menu opened from the title screen) or RESTART GAME and TITLE SCREEN
  (during a run), QUIT GAME), difficulty (Easy / Normal / Hard; opened from the settings, and as the last step before a new run: background 
  -> difficulty -> START GAME), settings (three sections: DISPLAY & SOUNDS - music volume and sound-effect volume - / +, TEXT SIZE, 
  FULLSCREEN; GAMEPLAY & CONTROLS - DIFFICULTY; ACCESSIBILITY - HIGH CONTRAST, COLOUR-BLIND PALETTE, REDUCE MOTION; hovering TEXT SIZE 
  or DIFFICULTY shows a "Click to change" popup above the button; the accessibility options, fullscreen, text size, both volumes and 
  music mute are saved in settings.json and restored at start-up), credits (licence / source lines are links; paged, nothing is dropped), instructions.
  RESTART GAME, TITLE SCREEN and QUIT GAME ask "Are you sure? Progress will not be saved." in a popup first; a confirmed RESTART GAME 
  starts a fresh run on the lore screen (Game.restart_to_lore); CONTINUE (lore), CONTINUE (background) then START GAME (difficulty screen) begin it.
  SANDBOX: ON / OFF (difficulty screen) gives infinite fuel, food, water and scrap, everything else stays normal.
  MUTE MUSIC / UNMUTE MUSIC mutes the music; the choice is saved and restored at start-up.
- Save / load (savegame.py, includes the weather): 3 slots (slot1..3.json beside settings.json: temporary folder for now, 
  settings_store.USE_TEMP_FOLDER; written atomically, checked before loading);
  SAVE / LOAD page in the pause menu and LOAD GAME on the title screen; overwriting, loading over a run and DELETE ask CONFIRM.
- Achievements (design doc 20.5; achievement_data.py, achievements.py): 24 achievements (3 of them secret: One Last Laugh, Presidential
  Protection, Field Study) are completed through hooks in the rules (arrival, victory, defeat, resolved events, missions, recovering vehicles,
  visited screens, START GAME) and saved in achievements.json beside settings.json, so they survive RESTART GAME, TITLE SCREEN, loading and
  quitting (like settings.json, the folder is temporary while settings_store.USE_TEMP_FOLDER is True). Nothing is earned in SANDBOX MODE
  (config.ACHIEVEMENTS_IN_SANDBOX). Unlocks are logged ("Achievement unlocked: ..."). REWARDS ARE REAL: 23 achievements unlock one or more
  bonus vehicles (achievement_data "unlocks_vehicle", vehicle_data.BONUS_VEHICLES; AchievementTracker.unlocked_vehicles, listed on the vehicles
  screen only once unlocked) and The Long Road Again unlocks the special survivor events ("unlocks_events", AchievementTracker.unlocked_event_groups,
  effect_handler.event_available); sandbox mode lists every bonus vehicle and allows every event group anyway. No achievement is a placeholder any
  more (the "placeholder" flag still exists for future COMING SOON entries). ACHIEVEMENTS in the pause menu (also from the
  title screen's menu) opens the paged achievements screen: a card per achievement with status / progress, description, reward text and
  the date earned; secret ones show "???" until completed (layout/achievements.py, ui/achievements_screen.py; BACK / ESC return to the menu).
  RESET (bottom left) opens a YES / NO popup; YES erases all achievements and counters (Game.reset_achievements).
- Accessibility: high contrast and an Okabe-Ito colour-blind palette (theme.set_accessibility), with extra words / a selection ring where 
  colour alone carried meaning. REDUCE MOTION (theme.ACCESS["reduce_motion"], saved in settings.json with the other two): the convoy scene
  stands still: no scrolling background or zombies, no vehicle bounce, dust or turning wheels (ui/convoy.animation_time is frozen at 0), 
  the weather is one still picture with no lightning, the TRAVELLING dots do not cycle and the convoy slide jumps instead of easing. 
  Its ON / OFF button is the last row of the settings screen.
- Browser build (pygbag / pygame-ce, GitHub Pages): main() is async and yields once per frame; platform_web.py holds IS_WEB and browser
  localStorage (settings and saves persist there); no QUIT GAME on the web; .mp3 music / sounds are played as .ogg (tools/convert_audio.py).
  Touch (app/touch.py): a tap is a click (held back until the finger lifts); a swipe becomes mouse-wheel scrolling / page turning, so it never
  presses a button; a long press while travelling fast-forwards (like SPACE). HOSTING.md explains the .github/workflows/pages.yml deployment.
  Closing the tab: the browser's "Leave site?" dialog freezes the page and made the music crackle, so the audio is suspended while it is
  open and resumed if the player stays (platform_web.install_leave_guard, called by setup()).
- Pixel-art PNG assets in assets/; hand cursor over every enabled button, map stop and vehicle-table row; headless tests (test_convoy.py, test_layouts.py).
- Pixel-art UI: panels, buttons, bars and focus rings are square with stepped corners, a dark outline and a bevel
  (widgets.draw_panel / draw_frame, PIX = 2 px); text is drawn without smoothing (theme.PIXEL_TEXT) and uses
  assets/fonts/pixel.ttf when that file exists. The background zombies stand on the looping background and scroll with it.
- Spinning wheels (ui/wheels.py, config.WHEELS_ANIMATED / WHEEL_SPIN_REVS_PER_SECOND / WHEEL_STEPS_PER_REV): the Pickup Truck's two tyres 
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
- main.py: window (setup()), mouse handling and main loop (run this file; importing it opens nothing).   app/keys.py: keyboard play.   config.py: balance
  constants, difficulties.
- game/: the gameplay rules (`from game import Game, Vehicle, recovery_cost`); Game is assembled from mixins: state.py
  (reset, log, history), navigation.py (screens, menus, popups), audio.py, horde.py, survival.py (difficulty, days, defeat),
  convoy.py (totals, cargo, drivers, vehicle actions), travel.py, evacuation.py (the final evacuation), scavenge.py (sites, yields); vehicle.py (Vehicle), 
  null_audio.py (silent audio for tests).
- music_manager.py / sound_manager.py: background music and button-click sound effects (assets/music, assets/sound_effects).
  Which click plays for which button is the editable list sound_manager.BUTTON_CLICK_SOUNDS (file -> button labels).
- theme.py: colours and fonts.   textscale.py: text-size setting and scale factor k.   settings_store.py: settings.json.   
  achievement_data.py / achievements.py: achievements (achievements.json; screen: layout/achievements.py, ui/achievements_screen.py).
  widgets.py: Button, text fitting / wrapping helpers.
- layout/: window-pixel geometry of every screen and popup (import from `layout`; layout/hud.py is the HUD grid).
  ui/: drawing only (import from `ui`; ui/hud.py draws the HUD, ui/credits.py, ui/confirm.py, ui/abandon.py and ui/travel_banner.py the
  credits screen, the confirmation popup and the "which vehicle to abandon?" popup).
  app/buttons.py: builds each screen's buttons.   app/cursor.py: the hand / arrow mouse cursor (update_mouse_cursor, clickable_under_mouse).   
  paging.py: survivors / missions lists, clamp_pages, upgrade_page (the upgrade table's page).
  credits_items.py: where the credits lines (and links) go, page by page (the open page is kept there).
- map_data.py: stops, roads, pathfinding.   vehicle_data.py: specs and recovery costs.   upgrade_data.py: the upgrade catalogue (costs, effects, looks).   
  pixel_art.py: pixelate / whole_scale / cover_scale.   vehicle_rendering.py: loads the vehicle sprites (it stays outside ui/: 
  it loads assets, it does not draw).   Map and minimap drawing is ui/map_system.py.
- event_data.py / event_manager.py / effect_handler.py: events, selection and effects.   game/background_rules.py: player background rules.   
  game/history_log.py: the event history (grouping, scroll clamp; layout/history.py and ui/history.py are its screen).   
  instructions_data.py,  story_data.py, credits_data.py: text content (edit there).
- ui/wheels.py: the spinning wheels of the convoy scene (tyre PNGs in assets/vehicles/wheels, VEHICLE_WHEELS table).
- game/weather.py: the weather rules (WeatherMixin, next_weather).   ui/weather.py: the weather effects on the convoy scene.   test_weather.py: weather tests.
- platform_web.py: IS_WEB, localStorage storage, viewport_size, fullscreen, open_url and the leave-site audio guard for the browser build.
- app/window.py: window creation helpers, DPI awareness, fullscreen and windowed-mode management.
- app/popups.py: popup selection, popup button construction and popup drawing coordination.
- app/rendering.py: screen drawing coordination; actual drawing remains in ui/.
- game/ (more): game/core.py (Game class assembly), game/mission_data.py / game/mission_event_data.py: destination missions and their events.
  game/mission_handler.py / game/mission_manager.py: mission rules, selection and progress.   game/survivor_data.py /
  game/survivor_generator.py / game/survivor_manager.py: survivor data, generation and roster handling.
- layout/ (more): layout/frame.py, layout/geometry.py, layout/lists.py, layout/menus.py, layout/title.py: shared frame and geometry helpers, 
  list pages, menus and the title screen.
- ui/ (more): ui/common.py, ui/instructions.py, ui/lists.py, ui/screens.py, ui/sites.py, ui/upgrade_screen.py, ui/vehicles_screen.py:
  shared drawing helpers, the instructions screen, list pages, screen dispatch, scavenge sites, and the upgrade and vehicle screens.
- savegame.py: save slots (JSON files, validation, load).   test_savegame.py: save / load tests.   test_achievements.py: achievement tests.
- test_convoy.py: game tests.   test_backgrounds.py: background ability tests.   test_effects.py / test_history.py: event-effect and history logic tests.   test_event_data.py:
  EVENTS are valid (effect_handler.check_events).   test_missions.py: every destination mission is reachable on every map layout.
  test_headless_game.py: game/ runs without pygame, a display or settings.json.   test_layouts.py: headless layout tests (no overlaps at 640x480 ... 2560x1440).
  background_icons.py: loads the background icons (assets/icons).   assets/: vehicles, backgrounds, zombies, icons PNGs.
- tools/ (developer scripts, not part of the game; run from the project folder):
  tools/simulate_balance.py: headless balance simulation: a simple bot plays whole runs per difficulty x background x map layout and reports win rate,
  run length and causes of loss (options --runs, --jobs, --difficulty, --background, --layout, --risk, --csv; its docstring explains every column).
  tools/check_vehicle_text.py [card_text_width_px]: lists vehicle role / ability texts too long for the 16 px preview card (vehicles screen).
  tools/convert_audio.py: converts every .mp3 under assets/ to .ogg for the browser build (needs ffmpeg on the PATH).
  tools/measure.py <png>...: estimates the pixel block size of a background image (used to choose pixel_art.BACKGROUND_BLOCK).
  tools/dump_reference_heights.py: prints the _REFERENCE_HEIGHTS table for ui/vehicle_rendering.py, measured from the vehicle PNGs (paste it over the old table).

Setup: python -m pip install pygame | Run: python main.py | Test: python test_convoy.py

Version history (newest first; older entries are grouped):
- 2.74: MENU OVER POPUPS: while an event, result, ABANDON, SCAVENGE or "are you sure?" popup is open the HUD's MENU button stays usable (it is drawn again on
        top of the dimmed window; its click and the O key open the pause menu). The pause menu - also the one the window opens when it loses focus - now
        sits OVER the popup: the popups underneath are hidden while the menu or one of its pages shows (Game.popups_suspended, popups.popup_kind) and
        BACK / ESC returns to them (a daycost / uninstall confirmation is parked in Game.menu_stash). Gameplay unchanged.
- 2.73: The ending popup has one "Survivors lost" row for every kind of loss (hunger, thirst, injuries, horde attacks, events, no seats), replacing the two
        loss rows; layout.popups.END_STAT_ROWS is back to 8. Gameplay unchanged.
- 2.72: The ending popup's loss row is now the shorter "Lost to other causes" (everything except hunger / thirst: injuries, horde attacks, events) and also counts
        survivors who left for lack of seats (condition_losses["seats"] in ConvoyMixin.enforce_limits). Saved with the other losses; older saves read 0.
- 2.71: The ending popup's "Lost to injuries" row is now "Lost to injuries / horde / events": it adds the survivors killed by horde attacks and lost to event
        choices (condition_losses["horde"] in HordeMixin.horde_attack, ["event"] in effect_handler; saved with the other losses, older saves read 0).
- 2.70: REPAIR, INSTALL UPGRADE and RECOVER VEHICLE also ask "are you sure?" in an overrun node (horde gap 0), since staying a day brings another horde attack
        (SurvivalMixin.confirm_day_cost: the same "daycost" popup, titled THE HORDE WILL ATTACK; one popup also names a food / water shortage when both apply).
- 2.69: The health a recovered vehicle comes back with (70%) is now config.RECOVERED_VEHICLE_HEALTH, used by RECOVER VEHICLE and the sandbox's recover-all
        in convoy.py (it was written into both places). Gameplay unchanged.
- 2.68: SAVES: the "Zombies killed" total is now saved and loaded (savegame.py "zombies_killed"; older saves read it as 0, so SAVE_VERSION stays 1).
- 2.67: The ending popup's journey summary has a new row, "Zombies killed": the total of the zombies the defense killed in horde attacks over the run
        (Game.zombies_killed, added in HordeMixin.horde_attack, reset in state.py; layout.popups.END_STAT_ROWS is now 9). Saved since 2.68.
- 2.66: The horde-attack message now shows the defense working as zombies killed: "Defense killed N zombies." (survivors saved, unrounded, x
        config.DEFENSE_ZOMBIES_PER_SURVIVOR = 10, rounded up; ConvoyMixin.defense_zombies_killed). Display only; shown only when there is defense.
- 2.65: FIX: TROOP TRANSPORT (Armored Personnel Carrier) now works: horde attacks and road ambushes wound config.TROOP_TRANSPORT_INJURIES_SPARED (1) fewer
        survivors (ConditionsMixin.injure_after_attack / injure_in_ambush via injure_share(spared=); never below 0, so a small attack can wound nobody).
        Event injuries unchanged.
- 2.64: DEFENSE now also trims horde-attack kills (config.DEFENSE_KILLS_CUT_FACTOR = 0.25: defense reduction x 0.25, at most 15% at the 60% cap, the Tank
        alone about 10%; below Crowd Crusher's 35%). Applied after Crowd Crusher, never below 1 kill (ConvoyMixin.horde_kills_after_defense, called from
        HordeMixin.horde_attack). The death message shows the final number; no extra defense message. Other rules unchanged.
- 2.63: dump_reference_heights() moved out of ui/vehicle_rendering.py into tools/dump_reference_heights.py (run: python tools/dump_reference_heights.py);
        the comment above _REFERENCE_HEIGHTS and the README's tools/ entry point to it. Gameplay unchanged.
- 2.62: DOCS: the four developer scripts in tools/ (simulate_balance.py, check_vehicle_text.py, convert_audio.py, measure.py) are listed under Project files.
        Gameplay unchanged.
- 2.61: SCAVENGING CREW: a search finds more with more survivors (config.SCAVENGE_CREW_BASELINE / STEP / MIN / MAX; ScavengeMixin.crew_factor / crew_scaled).
        Fuel, food, water and scrap (and the rare fuel find) are multiplied by 1 + (survivors - 8) x 0.05, clamped to 0.6-2.0, so the starting convoy of 8 is
        unchanged (x1.0), 20 survivors give x1.6. Applied before the background bonuses; flat vehicle-ability bonuses are not multiplied.
- 2.60: MILITARY LOGISTICS (Military) now also gives the whole convoy a speed boost, whatever vehicles it has: background_data.MILITARY_SPEED_BONUS = 1.10
        (+10%), BackgroundMixin.military_speed_factor(). ConvoyMixin.convoy_speed() multiplies it with Pace Car (stacking, rounded once) in
        convoy_stats()["speed"], so trip days, the map preview and the vehicles screen all agree. Ability text, README updated.
- 2.59: EMERGENCY RESPONSE (Police) now applies to ALL events: every horde-gap loss of any event choice is cut by POLICE_EMERGENCY_TIME_FACTOR (50%, min 1 km;
        BackgroundMixin.adjust_event_effects no longer checks an event flag). The "emergency" flag is removed from all event data (regular, vehicle,
        background, evacuation, special; special_event_data._standard lost its emergency parameter). Ability text and docs updated.
- 2.58: PLURAL OF SCRAP: amounts of scrap in messages read "1 scrap" / "4 scraps" through config.scraps(count) (like people()); used by the messages in
        game/convoy.py (recover, repair, upgrade, Salvage Bay, Clown Car), scavenge.py (Supply Run), travel.py (scrap found on the road),
        event_manager.py (berth prices) and effect_handler.py (cargo full, locked choices),
        ui/event_ui.py (choice cost notes), background_rules.py (Civilian refund),
        ui/upgrade_screen.py and ui/vehicles_screen.py (prices) and vehicle_data.py (ability texts),
        achievement_data.py, mission_data.py and mission_event_data.py (descriptions and choice labels). Gameplay unchanged.
- 2.57: CURFEW PATROL (Vintage Police Car ability, config.CURFEW_PATROL_CHILD_FACTOR = 0.5): in a group of two or more who join, each extra member is a
        child with CHILD_JOIN_CHANCE (40%) x 0.5 instead (Game.child_join_chance -> SurvivorManager.add_family -> survivor_generator.generate_family).
- 2.56: WATER PURIFICATION (Mobile Laboratory ability, config.WATER_PURIFICATION_BONUS = 3): every search that finds water finds +3 more, like Cold Storage
        and Fuel Reserve (Game.water_purification_water, applied in ScavengeMixin._search_site before the cargo limit, with its own log line).
- 2.55: HIGH ROLLER (Limousine ability, config.HIGH_ROLLER_SCRAP_DISCOUNT = 1): every scrap cost of a payment event choice is 1 less
        (effect_handler.discounted_scrap, called from EventManager.resolve_choice; shortfalls() uses it so the choice is affordable at the lower
        price) and an upgrade costs 1 less scrap (never below 1; Game.high_roller_discount, applied in convoy.upgrade_problem / install_upgrade).
- 2.54: CROWD CRUSHER (Monster Truck ability, config.CROWD_CRUSHER_KILLS_CUT = 35%): the daily horde attack on an overrun convoy kills that share fewer
        survivors (ConvoyMixin.horde_kills_after_crusher, called from HordeMixin.horde_attack; at least 1 kill remains). Other losses unchanged.
- 2.53: HIDDEN STASH (Armored Cash Truck ability, vehicle_data.VEHICLE_ABILITIES / ABILITY_INFO; Game.scrap_is_uncapped in convoy.py): while the truck is
        in the convoy scrap does not count towards the cargo limit (cargo_used = food + water), so the player can hold unlimited scrap. gain / gain_cargo
        add scrap without a limit, trim_supplies never drops scrap, and the Clown Car may still give scrap when the cargo is full. Losing the truck
        brings the limit back at once (enforce_limits trims food / water / scrap to fit).
- 2.52: PRESIDENTIAL AUTHORITY (Presidential Limo ability, vehicle_data.VEHICLE_ABILITIES / ABILITY_INFO, numbers in config.py PRESIDENTIAL_*):
        people who might refuse to join are more willing (background_rules.willing_recruits, helps Untrusted Reputation), settlements refuse less
        often (settlement_refuses), a choice that takes survivors aboard costs 25% fewer resources (effect_handler.fitted_effects) and the Pacific
        ship has +4 berths while the limo is in the convoy (evacuation.berths, every background). The 25% rescue discount is for every background
        except Criminal, which only gets the willingness / settlement help (convoy.presidential_join_cost_cut); the ability card text follows the
        background (ABILITY_INFO "variants", ability_info(vehicle_type, background)).
- 2.51: DOCS: the achievements text (this README, achievements.py and achievement_data.py docstrings) no longer calls rewards placeholders: 23 achievements
        unlock bonus vehicles and The Long Road Again unlocks the special survivor events; none is a placeholder now. Gameplay unchanged.
- 2.50: TACTICAL COMMAND (Mobile Command Vehicle ability, vehicle_data.VEHICLE_ABILITIES / ABILITY_INFO): every event choice that would cost survivors
        costs config.TACTICAL_COMMAND_SURVIVORS_SPARED (1) fewer, after the convoy's defense (effect_handler.command_adjusted, called from
        EventManager.resolve_choice; Game.tactical_command_survivors_spared). The result text says how many were saved. The Command Vehicle still has no
        defense bonus. Horde attacks and hunger / thirst are unchanged.
- 2.49: BACKGROUND EVENTS: Military, Police, Government, Corporate and Civilian now have three background-only travel events each, like Criminal
        (background_event_data.py, 15 new; no new effect types). camp / checkpoint ones are "settlement"; choices that
        take people aboard need free seats; a few choices are risky (success_chance with failure_effects). Event list in game/event_data/__init__.py updated.
- 2.48: KEYBOARD FOCUS setting (GAMEPLAY & CONTROLS on the settings screen, ON by default, saved as "keyboard_focus" in settings.json): when OFF, Tab / Shift+Tab
        and the arrow keys no longer move the focus, no outline is drawn and ENTER / SPACE press nothing (keys.KeyNav._focus_locked), except that on the
        "are you sure?" popup ENTER / SPACE confirm (YES). The keys' other jobs - page turns, map stop, vehicle row, shortcut letters, popup number keys,
        Y / N - still work. No screen is exempt: with it off, the option can only be switched back on with the mouse. settings_store.keyboard_focus_enabled / toggle_keyboard_focus; settings_layout gained keyfocus_row / _label / keyfocus.
- 2.47: settings screen split into sections (gameplay unchanged): DISPLAY & SOUNDS (music, sound effects, text size, fullscreen), GAMEPLAY & CONTROLS
        (difficulty), ACCESSIBILITY (layout.menus.settings_layout gained display_head / gameplay_head, HEAD_GAP; ui/screens._section_heading). The "click to
        change: ..." wording left the TEXT SIZE and DIFFICULTY row labels for a hover popup above the button (ui/screens._draw_hover_hint).
- 2.46: window code moved out of main.py into app/window.py (behaviour unchanged): window.create (pygame start-up and the window),
        sync_fullscreen (the per-frame mode switch, also used before the first frame), sync_web (browser page size and fullscreen),
        handle_resize (VIDEORESIZE). main.py only resets the mouse cursor when sync_fullscreen reports a mode change.
- 2.45: THE PACKAGE: President Donald Trump. The presidential_escort event (mission_event_data.py) brings Donald Trump aboard as a special survivor
        (both non-declining choices; the first now needs 3 free seats, the decoy 1). The Package gets a 4th stage, "Safe Passage", with a new "escort"
        objective type (mission_data.py, {"type": "escort", "special": key}): the mission FAILS as soon as that survivor is no longer in the convoy (left,
        died or lost; MissionManager._check_escorts, run from on_resources_changed), and completes only when the run ends with him still aboard
        (MissionManager.on_run_ended, called from main.py once Game.status is not "playing"); if he is missing then, it fails. Escort objectives never block
        their stage's event (pending_event_ids). A mission completed by the run ending pays no rewards. Only a WON run counts as reaching the ship
        (a ship with no berths ends the run "lost" with Game.survivors untouched). Who boards is read from the survivor records, which
        evacuation.complete_evacuation trims at random with sync_count. "Presidential Protection" now needs the mission (new achievement condition
        kind "mission_complete", AchievementTracker.on_mission, called through Game._achieve("on_mission", id)) instead of the event.
- 2.44: keyboard focus on the CONVOY screen follows the HUD's BACKGROUND icon button (gameplay unchanged). Left / Right: actions, HISTORY, then the HUD
        buttons in reading order (BACKGROUND before MENU when the icon is left of MENU, MENU before BACKGROUND when it is under it), then "<" ">".
        Up / Down move by layer (HUD, scroll arrows, HISTORY, actions) and only by position among the action buttons (keys.KeyNav._convoy_vertical).
        Also from this round: new-game DIFFICULTY step Left / Right ring SANDBOX, BACK, START GAME, Easy, Normal, Hard; settings difficulty: Up reaches MENU.
- 2.43: new-game DIFFICULTY step polished (gameplay unchanged): the CURRENT line is reserved on every card, so choosing another difficulty no longer
        changes the text size or line spacing; the step has a key-hint line at the bottom like the lore screen; its BACK, START GAME and hint use
        the lore screen's rectangles (layout.menus.difficulty_layout takes them from lore_layout); keyboard: Up from a difficulty goes to SANDBOX,
        Down to START GAME (keys.KeyNav._setup_difficulty_vertical).
- 2.42: YOUR BACKGROUND: the player's background can be looked at during a run. A HUD icon button (between the title block and the stat cells at the height
        of the HUD, or a small square under MENU in a narrow window, or none when there is no room) and the B key open a read-only background screen (new screen
        "background_info", in Game.RUN_SCREENS; BACK / B / ESC / the icon return). hud_layout gained "background" / "background_mode"; the details box
        drawing is shared with the selection screen (ui.backgrounds._draw_details); KeyNav's convoy ring includes the icon after MENU.
        The "BACKGROUND" click uses click5.wav (sound_manager.BUTTON_CLICK_SOUNDS, with HISTORY). test_background_info.py.
- 2.41: the weather is saved in the save slots (savegame.py: "weather" in the state, journey["delay"] with the journey; older saves load as Clear;
        an unknown weather name becomes Clear; SAVE_VERSION stays 1 because old files still read). Gameplay unchanged.
- 2.40: WEATHER SIDE EFFECTS: Fog (x1.5) and Storm (x1.4) raise the road-ambush chance (travel._travel_day, WeatherMixin.weather_ambush_factor);
        a Heatwave raises water use (survival.daily_use via Game.survivors_per_water, 4 -> 3 survivors per water, so the supply forecast
        counts it too); a Blizzard halves the chance injured survivors recover (conditions._step_injury). All data is in config.WEATHER
        ("ambush_factor", "survivors_per_water", "injury_recovery", "note"); effects work only on the road; the weather's arrival message
        names its effect.
- 2.39: the harbour master's quota of the Pacific evacuation is two stages. evac_quota only asks HOW to pay for extra ship berths (supplies, vehicle
        health, vehicles, or accept the quota); EventManager.advance_stage then opens evac_berths ("trigger": "evacuation_stage", so the evacuation
        sequence never opens it itself) with choices built from the live game (event_manager.berth_offers): how many berths to buy, up to enough for
        every survivor, the ones the convoy cannot pay shown locked. Prices per berth are event_data.BERTH_PRICES, not fixed amounts. Both stages show
        how many berths the ship has and how many survivors would be left behind, and stage 2 hints that the boarding event needs fuel and scrap.
- 2.37-2.38: DIFFICULTY also shapes the road (config.DIFFICULTIES "bad_weather", "severe_weather", "ambush", "ambush_harm"): Easy has rarer bad weather and
        fewer, milder ambushes, Hard the opposite (weather.weather_weights / next_weather(difficulty=), travel._travel_day, travel.ambush,
        effect_handler.ambush_scaled, conditions.injure_in_ambush). The event popup shows the scaled ambush numbers (event_ui._choice_text(event=));
        the difficulty screen lists weather odds, ambush chance and ambush harm.
- 2.35-2.36: REDUCE MOTION accessibility option (theme.ACCESS / set_accessibility(reduce_motion=), settings_store.KEYS, saved like HIGH CONTRAST):
        no animation, bounce, dust or lightning; button on the settings screen (a third accessibility row). test_reduce_motion.py.
- 2.34: WEATHER: random weather on the road (game/weather.py rules, ui/weather.py drawing, config.WEATHER / WEATHER_CHANGE_CHANCE / WEATHER_ENABLED /
        WEATHER_LIGHTNING). Ten kinds picked by weight for the scenery (a desert has sandstorms and heatwaves, never snow); each travel day it may change.
        Bad weather slows the convoy: every travel day loses (1 - speed) of a day and each whole lost day makes the trip one day longer (journey["days"] grows,
        journey["delay"] keeps the fraction). Storm, Blizzard, Sandstorm and Heatwave may also damage every vehicle (defense does not reduce it). Drawn on the
        convoy scene: tint / fog / heat behind the vehicles, rain, snow, sand and lightning in front; the weather and its speed are also written in the TRAVELLING
        banner and under the scene captions. TravelMixin now builds on WeatherMixin (no change to core.py); Game.weather is reset in state.py. (Saved
        since 2.41.) test_weather.py.
- 2.33: all four sceneries (highway, city, coast, desert) are shrunk with the same block size, pixel_art.BACKGROUND_BLOCK (5.3; they were 5.3 for the
        highway and an unmeasured 4 for the others), so every background is equally chunky. The PNGs have no regular pixel grid, so it is a chosen value,
        not a measured one (4.0 divides them exactly). Gameplay unchanged.
- 2.32: vehicles screen: the "SPD speed  HP health ..." legend line is gone; hovering a stat column header (SPD .. FUSE) shows a small popup above it
        naming the stat (ui/vehicles_screen.py _HEADER_TOOLTIPS / _draw_header_tooltip, drawn last and hidden while a popup is open);
        layout/vehicles.py reserves one help line instead of two, so the table gets the room (subtitle_lines is now 1 or 0).
- 2.26-2.31: more vehicle abilities, numbers in config.py: one ability per military vehicle (vehicle_data.VEHICLE_ABILITIES, flat defense bonuses in
        config.MILITARY_DEFENSE_BONUS; Supply Run, Troop Transport, Armored Escort, Experimental Armor, Funeral Procession wired into travel / horde / scavenge,
        Troop Transport not yet; ambush EVENT choices are not touched by Armored Escort), Refrigerated Truck Cold Storage, Food Truck Fresh Rations,
        Fuel Tanker Fuel Reserve, the bikes' Scout (avoids road ambushes), Postal Van Local Knowledge. Helpers are in game/convoy.py.
- 2.25: construction vehicles get special abilities (Bulldozer Plough Through, Wrecking Ball Truck Demolition, Excavator Dig and Shore, Crane Truck
        Heavy Lift): event choices marked "obstacle": "wreckage" / "structure" (blocked_highway, endless_traffic_jam, damaged_bridge, heavy_machinery) get
        less damage / horde-gap loss / injury or extra scrap (config.CONSTRUCTION_ABILITY_EFFECTS, effect_handler.obstacle_adjusted, EventManager.resolve_choice;
        shown on the vehicle card and in the result text). The Clear the Road mission has its stage 1 back: The Machinery Yard (mission event machinery_yard:
        buy an Excavator or a Bulldozer for scrap, move on, or not now), so those vehicles are obtainable before the Heavy Machinery achievement unlocks them.
- 2.24: EVENT HISTORY: a message that wraps onto several lines keeps one colour all the way (the lines after the first used to turn
        grey mid-sentence), and signed numbers in the history ("Survivors -1", "Food +4") are drawn red for a loss and green for a
        gain, and the same on the RECENT EVENTS bar (widgets.draw_colored_text; GREEN / RED follow the colour-blind palette). Event
        results are logged as kind "result" (history_log.add_entry, StateMixin._say_kind set in travel.resolve_event_choice) and drawn
        grey on the history screen, event titles white. Gameplay unchanged.
- 2.18-2.23: bigger text where there is room (convoy labels, RECENT EVENTS, CURRENT STOP column, vehicles screen); roomier EVENT HISTORY rows;
        Windows DPI awareness (sharp, correctly sized window); city and coast sceneries (map_data.scenery_for, test_scenery.py); the Pickup Truck's
        wheels spin (ui/wheels.py, config.WHEEL_* constants); README project-file list brought up to date. Gameplay unchanged.
- 2.14-2.17: browser build (pygbag / pygame-ce): async main loop, platform_web.py (localStorage for settings / saves / achievements, viewport fit,
        browser fullscreen, leave-site audio guard so closing the tab no longer crackles the music), touch.py (tap, swipe-to-scroll, long press =
        fast-forward), no QUIT GAME on the web, .ogg audio fallback, GitHub Pages workflow; convoy vehicles drawn 1.5x bigger. Desktop unchanged.
- 2.13: vehicles can be scavenged: a search may turn up an abandoned vehicle that fits the site (map_data.SITE_VEHICLES: police cars at the Police
        Station, ambulances at the Hospital, military vehicles only at the Military Base; none on the Open Highway or Mountain Pass); the player is
        asked (YES / NO popup) whether to take it; free, no day, needs a spare adult, joins damaged (config.VEHICLE_FIND_HEALTH), counts as recovered
        (scavenge._find_vehicle / take_found_vehicle; config.VEHICLE_SCAVENGE_ENABLED, VEHICLE_FIND_CHANCE_SCALE; Game.vehicle_scavenging set by setup()).
- 2.11-2.12: RESET button (with confirmation) on the achievements screen; eleven rare special survivor events (special_event_data.py,
        "special_survivor" effect, "special_absent" requirement, SurvivorManager.convert_to_special).
- 2.10: map overhaul: 14 stops per layout (new Military Base id 11, Riverside 12, Lakeside 13), 11 new sites (scrapyard replaces the military site
        in City 3 / 7), all five layouts redrawn so no roads cross or touch (map_data._validate_geometry, checked at import); the Military Base
        is always a dead end; military vehicles are recoverable only there (convoy.is_military_vehicle; sandbox mode exempt).
- 2.9: three trailers as upgrades (Utility 7 scrap, Flatbed 9, Travel 8; upgrade_data.py: "group": "trailer" = one per vehicle, Vehicle.blocking_upgrade,
        "Uninstall the X first" message in Game.upgrade_problem; "trailer" sprite drawn behind the vehicle: vehicle_rendering.get_rig_sprite /
        get_rig_source, trailer wheel dust TRAILER_DUST, size TRAILER_SCENE_SIZE; the upgrade card previews them). ALL_TYPES is now every
        vehicle (RACK_TYPES / SEAT_TYPES / TRAILER_TYPES; bikes take no racks, seats or trailers). The upgrade table pages when its rows do not
        fit (layout/upgrade.py per_page / pages / pager, paging.upgrade_page, PREVIOUS / NEXT, Left / Right, PgUp / PgDn, wheel; clicks and the
        hand cursor use the page). Assets: utility_trailer.png, flatbed_trailer.png, travel_trailer.png.
- 2.8: SANDBOX MODE: vehicles can be recovered / upgraded at any stop (Game.can_recover_here). Bonus vehicles are hidden on the vehicles
        screen until unlocked: achievement_data "unlocks_vehicle" (Convoy Collector -> Limousine, Nothing Left Behind -> Crane Truck; the
        other four are placeholders), AchievementTracker.unlocked_vehicles, Game.unlocked_bonus_vehicles / listed_vehicle_types; sandbox
        lists every bonus vehicle. Row hit-testing uses the real row count (vehicle_table_order).
- 2.7: Pacific evacuation finale: game/evacuation.py (EvacuationMixin: begin_evacuation / continue_evacuation / complete_evacuation, berths),
        three evacuation events in event_data.py, "berths" effect (effect_handler, ui/event_ui.py note), EventManager.start_event(id),
        Game.finish_victory(escaped, left), hooks in travel._arrive / dismiss_event_result and convoy.abandon_picked_vehicle,
        config.EVACUATION_ENABLED / EVAC_BASE_BERTHS. Tests that expected an instant win on reaching the coast must play the events
        or set EVACUATION_ENABLED = False.
- 2.4-2.6: background abilities and the Criminal trait are active (game/background_rules.py BackgroundMixin, constants in background_data.py;
        hooks in convoy / scavenge / event_manager / effect_handler; "settlement" event flag, Criminal events) and balanced by simulated
        runs (Civilian refunds scrap, Military upgrades cheaper: Game.upgrade_price). event_data.py lives in game/. Lore screen typing effect
        (config.LORE_TYPING_CPS; SPACE / ENTER skips; SoundManager.play_typing).
- 2.3:  background screen: the selected background's icon (assets/icons/<background>_icon.png, 512 x 512) is drawn on the right of the
        details box, the text on the left. background_icons.py loads / scales it; layout/backgrounds.py reserves the icon square and
        the text column (ICON_SHARE / ICON_MAX / ICON_MIN / TEXT_MIN): the icon shrinks, and is dropped before the text gets cramped.
        test_background_icons.py.        
- 2.0-2.2: achievements (design doc 20.5, rewards PLACEHOLDER): achievement_data.py, achievements.py (AchievementTracker, achievements.json),
        hooks Game._achieve (travel.py, convoy.py, navigation.py), ACHIEVEMENTS pause-menu button and screen (layout/ui achievements_screen.py,
        paging, keys); achievements whose event / vehicle does not exist yet are COMING SOON placeholders. test_achievements.py.
- 1.99: backgrounds give their own starting vehicles (background_data.starting_vehicles; stand-ins where a vehicle has no sprite yet);
        START GAME (Game.begin_game) rebuilds the run from the chosen background.
- 1.96-1.98: desert scenery beyond the Mountain Pass (map_data.scenery_for, Game.scenery, ui/convoy.py BACKGROUNDS; test_scenery.py);
        config.TRAVEL_ANIMATION_FAST_FORWARD (road animation speed while SPACE is held) and config.MAP_BG_PIXEL_ART; OVERRUN / RISKY
        labels get a dark backing; vehicles screen preview card reaches the bottom of the status text (layout/vehicles.py).
- 1.93-1.95: eight new vehicles (vehicle_data.py, upgrade_data.ALL_TYPES, vehicle_rendering._SPRITE_FILES) and a paged vehicle table
        (layout/vehicles.py per_page / pages, PREVIOUS / NEXT, Game.vehicle_page); SPACE also speeds up the road animation
        (ui/convoy.py set_animation_speed); vehicle special abilities (design doc section 6: vehicle_data.VEHICLE_ABILITIES, Game.has_ability /
        total_defense / repair_cost / recovery_price; test_abilities.py).
- 1.91: player backgrounds (design doc section 21): background screen after the lore screen (CONTINUE -> background -> START GAME), six
        cards; Game.background / select_background (kept across restarts); background_data.py, layout/backgrounds.py, ui/backgrounds.py.
- 1.83-1.90: vehicle upgrades (upgrade screen, upgrade_data.py; UPGRADE VEHICLE replaces RECOVER VEHICLE for owned vehicles), Game(music=None,
        sound=None) injected audio for tests, survivor conditions (game/conditions.py: hunger / thirst / injury counts; ambushes and
        horde attacks injure), three save slots (savegame.py; SAVE / LOAD page, LOAD GAME on the title screen, big PLAY / LOAD GAME with a
        small MENU button), "stockpile" missions (MissionManager.on_resources_changed).
- 1.82: paced journeys: TRAVELLING... banner, one day per second, a pause after every event, input locked except MENU (O / ESC), hold
        SPACE to fast-forward, engine sound loop. Game.animate_travel / update_travel / on_road; headless play and tests travel instantly.
- 1.79-1.81: the game pauses when the window loses focus or is minimized (Game.auto_pause); the road animation uses its own clock
        (ui/convoy.py animation_time / set_animation_paused); one click sound for every TEXT SIZE label; the ending screen's buttons are
        no longer numbered (1 / 2 keys gone).
- 1.72-1.78: EVENT HISTORY screen (H / RECENT EVENTS bar, history_log.py, layout/history.py, ui/history.py); unaffordable payment choices
        greyed out; HUD title and vehicle sprites follow the text-size setting; side-by-side map layout chosen by comparing map sizes
        (layout/map.py); vehicles screen: CONVOY TOTALS box, hover / click rows (keys.ROW_CLICK_LABEL), hand cursor over everything
        clickable (app/cursor.py clickable_under_mouse); vehicle cards and convoy zombies use the original PNG shrunk smoothly
        (vehicle_rendering.get_vehicle_source, ui/convoy.py zombie_scale a continuous factor); the convoy scene keeps pixelated sprites.
- 1.66-1.71: app/ package (window.py, popups.py, rendering.py; behaviour unchanged); fullscreen is plain FULLSCREEN at the desktop size
        (checked, then borderless desktop-size window, then normal; saved setting applied before the first frame; leaving restores a
        clamped windowed size); the window opens at WIDTH x HEIGHT (maximize / DPI awareness tried and removed: tiny window, crash);
        wider convoy scene; settings Up / Down move between buttons.
- 1.63-1.65: ABANDON A VEHICLE multi-select popup when adults < vehicles (Game.abandon_need / abandon_marks, ui/abandon.py,
        keys.abandon_key; Game.interactive_abandon is False headless = automatic drop). Unaffordable event choices are greyed out
        ("[need 3 scrap, have 1]") and refused by EventManager.resolve_choice / can_choose.
- 1.41-1.62: journeys of several days with daily ambush / scrap rolls and events; fuel use from distance and combined fuel_consumption;
        the horde attacks daily at gap 0 (the run is lost only when no survivor is left); REPAIR only while stopped, takes a day; the map follows each
        run's layout and any stop can be selected (TRAVEL only for connected ones); keyboard focus on the convoy screen and SCAVENGE popup; RESTART GAME
        returns to the lore screen; per-button click sounds; text size / volumes / mute saved (settings_store.py); SANDBOX MODE (supplies topped up and
        never lowered, state._supply); LOW FUEL / NO FUEL on the HUD; pixel-art UI (widgets.draw_panel / draw_frame, un-smoothed text, optional
        assets/fonts/pixel.ttf); zombies on the looping background; robustness fixes.
- 1.1–1.40: core gameplay (vehicles, travel, hordes, scavenging, events); PNG and pixel art; multiple scavenging sites; title, lore, menu, settings, 
        credits and instructions screens; resizable layouts; keyboard-only controls; accessibility options; text scaling; organised layout/, ui/ and 
        game/ packages; 3×2 HUD; confirmation popups; fullscreen (F11); clickable credits; MENU button on all run screens; scrolling convoy with 
        navigation, bouncing vehicles and dust effects.
"""

import asyncio   # the browser (pygbag) needs an async main loop that yields once per frame

import pygame

from platform_web import IS_WEB
from config import SECRET_DIFFICULTY, TRAVEL_ANIMATION_FAST_FORWARD, TRAVEL_FAST_FORWARD
from credits_items import reset_credits_page, turn_credits_page
from app.buttons import (make_abandon_buttons, make_buttons, make_confirm_buttons, make_end_buttons,
                     make_site_buttons)
from paging import clamp_pages, turn_upgrade_page, upgrade_page
import settings_store
import textscale
from game import Game
from app.keys import ROW_CLICK_LABEL, KeyNav, play_click, press_button
from app.cursor import clickable_under_mouse, reset_cursor, update_mouse_cursor
from layout import (FPS, HEIGHT, WIDTH, calculate_layout, menu_layout, node_at, vehicle_row_at, vehicles_layout,
                    settings_layout)
from layout.upgrade import upgrade_row_at
from theme import BG
from ui.travel_banner import draw_travel_banner
from ui.convoy import set_animation_paused, set_animation_speed, vehicle_label_at
from ui.screens import draw_brand
from ui import (SCROLL_STEP, clamp_history, scroll_instructions, reset_instructions_scroll,
                handle_event_click, handle_result_click, make_event_buttons)
from ui.vehicles_screen import vehicle_table_order
from app import window, popups, rendering, touch

BRAND_SCREENS = ("menu", "difficulty", "settings", "credits", "instructions", "achievements")   # pause-menu pages and the new-game difficulty step (no HUD before a run)
REPEAT_KEYS = (pygame.K_TAB, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_PAGEUP,
               pygame.K_PAGEDOWN)   # the keys that may repeat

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

    # The saved text size comes from a file, so it is only ever used as a plain name looked up in the known levels
    # (never in eval, a path or the like). An unknown name is ignored and the default size stays. (apply_saved already
    # does the same check; repeating it here keeps main.py safe even if that function changes. set_text_level is a
    # no-op when the level is already the current one.)
    saved_level = settings_store.saved_text_level()
    if isinstance(saved_level, str) and saved_level in dict(textscale.TEXT_LEVELS):
        textscale.set_text_level(saved_level)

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
    last_menu_page = game.menu_page   # to restart the keyboard focus when the menu shows the save slots (or leaves them)
    nav = KeyNav()              # the keyboard focus (keys.py)
    held = set()                # keys currently down, to tell a held key's repeats from a fresh press
    away = False                # the window lost focus or is minimized: paused, music off
    minimized = False           # minimized: nothing is drawn either

    while running:
        dt = min(0.25, CLOCK.tick(5 if minimized else FPS) / 1000.0)   # seconds since the last frame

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

        for event in touch.filter(pygame.event.get(), size):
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
                        game.dismiss_event_result()
                        play_click(game, "OK")
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER,
                                                                    pygame.K_SPACE, pygame.K_ESCAPE):
                    game.dismiss_event_result()
                    play_click(game, "OK")
            elif event_up:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    choice = handle_event_click(event.pos, game.event_manager.current_event, size, game)
                    if choice is not None:
                        play_click(game, "EVENT CHOICE")
                        game.resolve_event_choice(choice)
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    choice = event.key - pygame.K_1
                    if game.event_manager.can_choose(game, choice):   # not one the convoy cannot pay for
                        play_click(game, "EVENT CHOICE")
                        game.resolve_event_choice(choice)
                elif event.type == pygame.KEYDOWN:
                    # Tab / arrows move the focus outline; ENTER / SPACE select the focused choice (keys.py).
                    choice = nav.event_key(game, event, make_event_buttons(game.event_manager.current_event, size, game))
                    if choice is not None:
                        game.resolve_event_choice(choice)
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
                        # The same geometry the upgrade table is drawn with (layout.upgrade.upgrade_layout).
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
                    # Built with the same layout the screen is drawn with, so clicks match the buttons on screen.
                    buttons = make_buttons(game, layout)
                    if game.on_road():
                        buttons = [b for b in buttons if b.label == "MENU"]   # travelling: only MENU is clickable
                    for button in buttons:
                        if button.clicked(pos):
                            press_button(game, button)
                            break
                    else:
                        # No button was hit (so the scroll arrows over the scene win): a click on a vehicle's name label
                        # opens the vehicles screen with that vehicle selected (the page follows when the screen opens).
                        if game.screen == "convoy" and not game.on_road():
                            label_type = vehicle_label_at(pos)
                            if pygame.Rect(layout["minimap"]).collidepoint(pos):
                                game.screen = "map"   # the minimap acts as a giant TRAVEL button
                                play_click(game, "TRAVEL")
                            elif label_type is not None:
                                game.selected_vehicle_type = label_type
                                game.abandon_confirm = None
                                game.screen = "vehicles"
                                play_click(game, ROW_CLICK_LABEL)
                else:
                    for button in make_end_buttons(game, size):   # victory / game over screen
                        if button.clicked(pos):
                            button.action()
                            play_click(game)
                            break

        if getattr(game, "quit_requested", False):   # the pause menu's QUIT GAME, after its confirmation
            if IS_WEB:
                game.quit_requested = False   # nothing to quit to in a browser tab
            else:
                running = False

        if minimized:
            await asyncio.sleep(0)   # keep the browser responsive
            continue   # nothing to draw while minimized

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
        game.sound_manager.set_loop("engine", game.travelling())
        # The music dips while the engine runs (temporary; the settings volume is untouched), but not if sound effects are off.
        duck = getattr(game.music_manager, "set_ducking", None)   # the silent test audio has no ducking
        if duck is not None:
            duck(game.travelling() and game.sound_manager.enabled)

        # Drawn after the events above, so it matches the screen the game is now on.
        size = SCREEN.get_size()
        clamp_screens(game, size)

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
        update_mouse_cursor(cursor_buttons,
                            clickable_under_mouse(game, layout, popup is not None))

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
        await asyncio.sleep(0)   # hand control back to the browser once per frame (pygbag requirement)

    if not IS_WEB:
        pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())

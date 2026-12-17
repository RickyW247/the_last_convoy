"""The data of the sound system of THE LAST CONVOY: which file plays for what, how loud, and for how long. Data and small
pure helpers only, so it can be edited (and imported) without pygame.

sound_manager.py holds the SoundManager that plays all of this and re-exports every name below, so
`from sound_manager import cue_for_event` and `sound_manager.EVENT_SOUNDS` keep working.

Sections: button clicks, typing, looping sounds, zombie and horde recordings, event popup effects (EVENT_SFX, EVENT_SOUNDS and
their timing), what is loaded when (PRELOAD_GROUPS) and the helpers that read these tables.
"""

# ---------------------------------------------------------------------------------------------------------------
# WHICH CLICK SOUND PLAYS FOR WHICH BUTTON  (edit this list)
#
# One entry per sound file in assets/sound_effects: the file name, then the labels of the buttons that play it.
# Labels are the button texts, in capitals; a leading number ("1. PLAY AGAIN") is ignored, so write "PLAY AGAIN".
# A button that is in no list plays DEFAULT_CLICK. A label may only be listed once (the last entry wins).
# ---------------------------------------------------------------------------------------------------------------
BUTTON_CLICK_SOUNDS = {
    "click5.wav": [
        "SCAVENGE", "REPAIR", "TRAVEL", "MISSIONS", "SURVIVORS", "VEHICLES", "HISTORY", "BACKGROUND",
    ],
    "click9.wav": [
        "PLAY", "LOAD GAME", "CONTINUE", "START GAME", "PLAY AGAIN", "SETTINGS", 
        "INSTRUCTIONS", "ACHIEVEMENTS", "SAVE / LOAD", "DIFFICULTY", "MUTE MUSIC", 
        "UNMUTE MUSIC", "RESTART GAME", "TITLE SCREEN", "QUIT GAME", "MENU", "CREDITS",
    ],
    "click11.wav": [
        "PREVIOUS", "NEXT", "PREVIOUS PAGE", "NEXT PAGE", "OPEN", "COMPLETED", 
        "NEWER", "OLDER",
    ],
    "click14.wav": [
        "RECOVER VEHICLE", "ABANDON VEHICLE", "CONFIRM ABANDON", 
        "UPGRADE VEHICLE", "INSTALL UPGRADE", "UNINSTALL UPGRADE",
        "ABANDON", "ACCEPT", "EVENT CHOICE", "MAP STOP", "<", ">", "-", "+",
    ],
    "click15.wav": [
        "YES", "OK", "BACK", "NO", "CANCEL",
        "SAVE", "LOAD", "DELETE", "CONFIRM",
        "EASY", "NORMAL", "HARD", "EXTRA HARD", "SANDBOX: ON", "SANDBOX: OFF",  "ON", "OFF", "TEXT SIZE",
    ],
}


BUTTON_CLICK_SOUNDS["click35.wav"] = ["EXTRA HARD UNLOCK"]   # only the 5th click on HARD, the one that turns it into EXTRA HARD (buttons._pick_difficulty)

DEFAULT_CLICK = "click14.wav"   # for every button that is in no list above

# The click sound files live in this folder inside the sound-effect folder (assets/sound_effects/button_clicks).
BUTTON_CLICK_FOLDER = "button_clicks"

# The typing sounds of the lore screen: keystroke sounds, one picked at random each time letters appear. They are the
# files keypress-001.wav ... keypress-032.wav in the keyboard_clicks folder inside the sound-effect folder. (The folder
# next to assets/sound_effects named assets/sound_effect is tried too.) Missing files are skipped; none means silence.
TYPING_SOUND_FOLDER = "keyboard_clicks"
TYPING_SOUND_PATTERN = "keypress-{:03d}.wav"
TYPING_SOUND_COUNT = 32

# Looping sounds, played by set_loop() while something is going on (not clicks): name -> (file name, gain). The gain
# scales the sound-effect volume, so a background bed such as the engine stays quieter than a click at the same setting.
LOOP_SOUNDS = {
    "engine": ("traffic-parisian-ring-road-cockpit-sfxjar.mp3", 0.6),   # the convoy on the road (main loop: set_loop("engine", game.travelling()))
}
LOOP_SOUND_FOLDER = "event_sounds"   # the looping sound files are in this folder inside the sound-effect folder
LOOP_FADE_IN_MS = 200
LOOP_FADE_OUT_MS = 300

# Continuous zombie ambience: random clips from zombie_sounds/ played back to back while active (set_zombies).
ZOMBIE_SOUND_FOLDER = "zombie_sounds"
ZOMBIE_SOUND_PATTERN = "zombie-{}.wav"
ZOMBIE_SOUND_COUNT = 24
ZOMBIE_LAYERS = 3                # how many clips play at the same time; each layer plays random clips back to back
ZOMBIE_MAX_LAYERS = 5            # the most layers there can ever be (more sounds the same); ZOMBIE_LAYERS and set_zombie_layers() are kept within it
ZOMBIE_LAYER_STAGGER_MS = 1200   # layer n starts n x this many ms after layer 0, so the layers never begin in step
ZOMBIE_SOUND_GAIN = 0.35         # per layer; scales the sound-effect volume (lower it if more layers sound too loud)

# The zombie horde recording (crowd-of-zombies-groaning.ogg) cut into sections by tools/split_horde.py. Played by
# set_horde(name). name -> (file in the zombie_sounds folder, loops, gain); the gain scales the sound-effect volume.
# A section that loops carries on until another one is picked; one that does not loop plays once (the build-up).
HORDE_SECTIONS = {
    "murmur": ("horde_murmur.ogg", True, 0.8),    # far off: a low, steady groaning
    "build":  ("horde_build.ogg", False, 0.8),    # it swells towards full strength (plays once)
    "roar":   ("horde_roar.ogg", True, 0.8),      # the full horde, steady
}
HORDE_FADE_MS = 600   # a new section fades in this long while the one it replaces fades out (they cross-fade)

# An event popup's sound does not last as long as the popup is open: it plays for EVENT_SOUND_SECONDS (counted only while the
# popup is showing and not paused by the pause menu or a window out of focus), then fades out over EVENT_SOUND_FADE_MS and the
# popup stays silent until it is closed. Making a choice still fades the sound out at once, as before. Only sounds that loop
# (the zombie clips, the horde murmur and roar) are faded at that point: a one-shot (the horde build-up, an EVENT_SFX effect)
# always plays to its end first, so a build-up that swells slowly is never cut off while it is still quiet.
EVENT_SOUND_SECONDS = 5.0
EVENT_SOUND_FADE_MS = 1500

# The event sound files live in this folder inside the sound-effect folder (assets/sound_effects/event_sounds).
EVENT_SOUND_FOLDER = "event_sounds"

# One-shot sound effects for event popups (cue kind "sfx" in EVENT_SOUNDS): name -> (file in the sound-effect folder, gain).
# The gain scales the sound-effect volume. The sound plays once when the popup opens (it pauses with the pause menu
# and fades out when a choice is made, like the zombie sounds below). A missing file only means silence.
EVENT_SFX = {
    "wind":         ("wind1.wav", 1.0),                         # ordinary wind for quiet roadside stops (the default event sound)
    "engine_start": ("sfxmint-car-engine-start-02.wav", 0.8),   # a car engine turning over: vehicle breakdown events
    "warzone":      ("warzone.mp3", 1.0),                       # distant gunfire and explosions (15 s): the port under attack
    "gunshots":     ("gunshots.ogg", 1.0),                      # four gunshots: the raiders' ambush, Jill and Carlos
    "machine_gun":  ("machine_gun.ogg", 1.0),                   # two bursts of automatic fire (10 s, a pause between): the highway ambush, the warlord's riders
    "creepy_wind":  ("creepy_wind.ogg", 1.0),                   # eerie wind (freesound.org/people/InspectorJ/sounds/405561): unsettling, empty places
    "ice_cream_truck": ("ice_cream_truck.ogg", 1.0),            # the ice cream van's jingle (19.3 s): "A Tinny Little Tune"
    "ice_cream_truck_soft": ("ice_cream_truck.ogg", 0.4),       # the same jingle, quieter: "Sweet Survival" (the van is already yours, the children are by the road)
    "circus_music": ("circus.ogg", 0.8),                        # "Roll Up" by Yubatake (opengameart.org/users/yubatake), first 30 s: The Travelling Circus
    "circus_music_soft": ("circus.ogg", 0.3),                   # the same tune, faint and far off: "Music on the Wind" (under the creepy wind)
    "radio_static": ("sfxmint-radio-static-08.wav", 0.9),       # radio static and crackle (5.9 s): distress calls, broadcasts, walkie-talkies
    "traffic_jam":  ("traffic_jam_honking.ogg", 0.5),         # a jammed road, horns blaring (25 s, last part of traffic_jam.ogg, fades out): endless_traffic_jam
    "walkie_talkie": ("walkie_talkie_twice.ogg", 1.0),        # a walkie-talkie squelch, twice with a gap (3.7 s; sfxmint-walkie-talkie-03.wav): hand radios
    "city_siren":   ("city_siren.ogg", 1.0),                  # city traffic with a two-tone siren (first 10 s of the Parisian ring road clip): gridlock, ambulances, police
    "rain":         ("amb_rain2_event.ogg", 1.0),             # steady rain (30 s excerpt of amb_rain2.ogg, which is 12 min and stays untouched): rainwater_collection
    "river":        ("river.ogg", 0.8),                       # a flowing river (30 s excerpt, 2:00-2:30, of VistulaShort.mp3 which is 5 min and stays untouched): no event uses it yet
    "ship_horn":    ("sfxmint-ship-horn-06.wav", 1.0),        # one ship horn (6 s): evac_gate, after harbor_horn
    "harbor_workers": ("sfxmint-harbor-ambience-01.wav", 0.9),  # harbour ambience with dock workers talking (10.4 s): evac_quota
    "harbor_engine":  ("sfxmint-harbor-ambience-05.wav", 1.0),  # harbour ambience with a ship engine running (10 s): evac_berths
    "harbor_horn":    ("sfxmint-harbor-ambience-06.wav", 1.0),  # harbour ambience with a ship horn (8.7 s): evac_gate
    "church_bells":   ("church_bells.ogg", 1.0),                # church bells (15s)
    "children_playground": ("children_playground.ogg", 1.0),    # children playing (60 s, loops as a bed): civ_community_garden
    "hail_to_the_chief": ("hail_to_the_chief.ogg", 0.8),        # "Hail to the Chief", US Air Force Concert Band (fades out): presidential_escort
    "car_honk":       ("car_honk.ogg", 1.0),                   # a single car horn (0.9 s): scrap_trader
    "church_choir":   ("church_choir.ogg", 1.0),               # gospel choir music: excerpts from "Bertha Houston - We are Americans, Praise the Lord" (20s)
    "crickets":       ("crickets.ogg", 1.0),                   # night-time crickets (57 s, an ambient bed that fades out): no event uses it yet
    "dog_barking":    ("dog_barking.ogg", 1.0),                # a dog barking (8.5 s, one-shot): no event uses it yet
    "wrench":         ("wrench.ogg", 1.0),                     # rummaging through a drawer of metal wrenches, then the drawer shuts (9.1 s, one-shot; freesound.org/people/j_soundeffects/sounds/847738, CC BY 4.0): the REPAIR and SCAVENGE actions (convoy.py repair, scavenge.py scavenge -> sound_manager.play_repair_sound / play_scavenge_sound, 2 s then a fade, see REPAIR_SOUND_SECONDS / SCAVENGE_SOUND_SECONDS) and repair events (makeshift_repair_stop, broken_axle, civ_duct_tape_and_hope, ...)
    "zipper":         ("zipper-1.wav", 1.0),                   # a zip being pulled (0.8 s, one-shot): the end of the SCAVENGE sound (SCAVENGE_ZIPPER_SOUND)
}

# Ambient effects (wind, rain, ...) are beds, not one-off sounds: unlike the other effects they do not play to their end when the
# event's time is up, they fade out at that point like the looping zombie sounds. (Names that START with one of these.)
EVENT_SFX_FADE_PREFIXES = ("wind", "creepy_wind", "circus_music", "rain", "river", "church_choir", "traffic_jam", "children_playground", "hail_to_the_chief", "harbor_workers", "crickets")

# When a cue LIST holds two "sfx" cues, only one channel could play them, so the second one was silently dropped. Now the
# ambient one (a name from EVENT_SFX_FADE_PREFIXES) plays as a BED on a channel of its own, under the other
# effect, e.g. [("sfx", "creepy_wind"), ("sfx", "ice_cream_truck_soft")]: the jingle plays once, the wind runs under it.
EVENT_BED_GAIN = 0.5        # the bed's volume relative to its own gain, so it stays under the effect it accompanies
EVENT_BED_LOOPS = True      # the bed repeats for as long as the event's sound lasts, then fades out (False: plays once)
EVENT_BED_FADE_IN_MS = 800  # the bed fades in over this long

# The sound of the REPAIR button (Game.repair): an EVENT_SFX effect that plays for REPAIR_SOUND_SECONDS, then fades out over
# REPAIR_SOUND_FADE_MS (so it is audible for a little longer than the seconds, like an event popup's sound). The wrench file is 9.1 s
# long; the events that use it (EVENT_SOUNDS, EVENT_CHOICE_SOUNDS) still play all of it.
REPAIR_SOUND = "wrench"
REPAIR_SOUND_SECONDS = 2.0
REPAIR_SOUND_FADE_MS = 500

# The sound of the SCAVENGE button (Game.scavenge, once the search really goes ahead: after the site is picked, SCAVENGE pressed and
# the day-cost question, if any, answered YES): the same kind of timed effect, with its own numbers.
SCAVENGE_SOUND = "wrench"
SCAVENGE_SOUND_SECONDS = 2.0
SCAVENGE_SOUND_FADE_MS = 500
# The zipper that follows the wrench (the bag being closed up): it starts SCAVENGE_ZIPPER_GAP_MS after the wrench's fade has ended, so the two
# never overlap. (A result popup closed earlier cancels it, see SoundManager.stop_scavenge_sound.)
SCAVENGE_ZIPPER_SOUND = "zipper"
SCAVENGE_ZIPPER_GAP_MS = 0

# The sound of a vehicle being wrecked (convoy.remove_wrecks): played once when one or more vehicles are taken out of the convoy, but
# NOT while an event choice is being resolved (those have their own sounds, EVENT_SOUNDS / EVENT_CHOICE_SOUNDS). So it is heard for
# wrecks on the road (ambushes, road wear, weather, the horde's attacks). A placeholder for now: change WRECK_SOUND to another
# EVENT_SFX effect, or add one.
WRECK_SOUND = "engine_start"
WRECK_SOUND_SECONDS = 2.0
WRECK_SOUND_FADE_MS = 500

# The sound of the plain road ambush (travel.py ambush(): the one with no popup, only a log line). It is only the FALLBACK of a road
# ambush, used when no ambush event can be shown, so it is rarely heard. Gunshots for now. When it wrecks a
# vehicle, the wreck sound (above) follows once this one is over, i.e. AMBUSH_SOUND_SECONDS + AMBUSH_SOUND_FADE_MS later. (The ambush
# EVENTS have their own sounds in EVENT_SOUNDS.)
AMBUSH_SOUND = "gunshots"
AMBUSH_SOUND_SECONDS = 3.0
AMBUSH_SOUND_FADE_MS = 500

# Zombie sounds that play WHILE an event popup is open (main loop: set_event_sound(cue_for_event(...))). Event id ->
#   ("horde", section)    one section of the horde recording (HORDE_SECTIONS: "murmur", "build", "roar")
#   ("zombies", layers)   random zombie clips, that many layers at once (set_zombies / set_zombie_layers)
#   ("sfx", name)         one sound effect of EVENT_SFX, played once when the popup opens (set_event_sfx)
#   ("sfx", "wind")       the wind sound (the EVENT_SFX entry "wind", wind1.wav)
#   ("sfx_seq", (a, b))   EVENT_SFX effects played one after the other, the next when the previous has ended (evac_gate)
# An event may also have a LIST of cues, which play together: [("sfx", "engine_start"), ("horde", "murmur")].
# An event that is not listed plays DEFAULT_EVENT_SOUND (the wind sound). The sound fades out when the choice is made (the result popup is silent) and is
# paused while the pause menu is over the popup.
DEFAULT_EVENT_SOUND = ("sfx", "wind")   # the cue of every event popup that has no entry in EVENT_SOUNDS: the wind sound
# The entry of an event that has no sound of its own yet: it plays the wind like DEFAULT_EVENT_SOUND, but it is marked as
# a placeholder, so check_sounds.py can tell it from an event that really chose the wind. Give the event its own cue when
# it gets a sound. (A list on purpose: it is a separate object that can never be mistaken for the ("sfx", "wind") tuple.)
NO_OWN_SOUND = [DEFAULT_EVENT_SOUND]

EVENT_SOUNDS = {
    "roadside_cache":                    ("sfx", "wind"),
    "stranded_traveller":                ("sfx", "wind"),
    "blocked_highway":                   ("horde", "murmur"),   # clearing the wreckage makes noise that may draw zombies
    "abandoned_gas_station":             ("sfx", "wind"),
    "overturned_delivery_truck":         ("sfx", "wind"),
    "small_town_survivors":              [("sfx", "dog_barking"), ("sfx", "harbor_workers")], 
    "makeshift_repair_stop":             [("sfx", "wrench"), ("sfx", "wind")],   # a mechanic's garage workshop
    "zombies_on_the_road":               ("zombies", 2),        # a cluster of zombies around abandoned vehicles
    "rural_farmstead":                   ("sfx", "wind"),
    "damaged_bridge":                    ("sfx", "river"),
    "engine_fire":                       [("sfx", "engine_start"), ("horde", "murmur")],   # the engine dies, flames spread as the horde approaches
    "contaminated_supplies":             [("sfx", "wind"), ("sfx", "river")],
    "broken_axle":                       ("sfx", "engine_start"),   # a vehicle breaks down on the highway
    "desperate_rescue":                  ("zombies", 2),        # survivors on a car roof, surrounded by zombies
    "abandoned_medical_clinic":          ("sfx", "wind"),
    "stranded_fuel_tanker":              ("sfx", "wind"),
    "rainwater_collection":              ("sfx", "rain"),   # heavy rain, the barrels filling
    "family_in_need":                    ("sfx", "engine_start"),
    "emergency_radio_transmission":      ("sfx", "radio_static"),   # "static crackles": a distress signal
    "the_bottleneck":                    ("horde", "murmur"),   # a chance to slow the pursuing horde
    "endless_traffic_jam":               [("sfx", "traffic_jam"), ("horde", "murmur")],   # miles of wrecks and blaring horns, the horde murmuring behind
    "running_on_fumes":                  ("sfx", "engine_start"),
    "dry_wells":                         ("sfx", "wind"),
    "horde_close_call":                  ("horde", "build"),    # dust on the horizon, the horde much closer
    "scrap_trader":                      [("sfx", "car_honk"), ("sfx", "wind")],   # the trader honks as you pull up, wind under it
    "family_minivan":                    [("sfx", "car_honk"), ("sfx", "wind")],
    "retired_couple_motorhome":          [("sfx", "car_honk"), ("sfx", "wind")],
    "church_group_bus":                  [("sfx", "church_bells"), ("sfx", "church_choir")],   # bells ring out once, the choir sings under them
    "ambulance_callout":                 ("sfx", "radio_static"),   # an ambulance answering a call for medics (a radio call)
    "ambulance_checkpoint":              ("sfx", "city_siren"),   # the red-cross ambulance at the head of the column
    "tow_truck_wreck":                   ("sfx", "wind"),   # hauling a wreck aside with the tow truck
    "underworld_fence":                  [("sfx", "car_honk"), ("sfx", "wind")],
    "smugglers_stash":                   ("sfx", "wind"),
    "toll_gang":                         [("sfx", "car_honk"), ("sfx", "wind")],
    "military_forgotten_depot":          ("sfx", "wind"),
    "military_old_unit_checkpoint":      [("sfx", "car_honk"), ("sfx", "harbor_workers")],
    "military_wrecked_supply_convoy":    ("sfx", "wind"),
    "police_stalled_evac_bus":           ("sfx", "city_siren"),   # a stalled evacuation bus in the traffic lane
    "police_sheriff_substation":         ("sfx", "wind"),
    "police_looters_cornering_family":   ("sfx", "city_siren"),  # "Light them up with the siren" outside a pharmacy
    "gov_relief_supply_point":           ("sfx", "harbor_workers"),
    "gov_relief_camp_registry":          ("sfx", "harbor_workers"),
    "gov_quarantine_checkpoint":         ("sfx", "harbor_workers"),
    "corp_company_depot":                ("sfx", "wind"),
    "corp_stranded_freight_driver":      [("sfx", "car_honk"), ("sfx", "wind")],
    "corp_liquidation_sale":             ("sfx", "harbor_workers"),
    "civ_familiar_face":                 ("sfx", "wind"),
    "civ_duct_tape_and_hope":            ("sfx", "engine_start"),   # something rattling under a vehicle, a roadside patch-up
    "civ_community_garden":              [("sfx", "church_bells"), ("sfx", "children_playground")],   # bells ring out once, children playing under them
    "ambush_raiders":                    ("sfx", "gunshots"),   # armed raiders open fire from behind a pair of wrecks
    "ambush_swarm":                      ("horde", "roar"),     # a mass of zombies spills onto the road
    "highway_ambush":                    [("sfx", "machine_gun"), ("zombies", 2)],   # raiders are the main threat, zombies close in
    "machinery_yard":                    [("sfx", "car_honk"), ("sfx", "wind")],
    "heavy_machinery":                   [("sfx", "car_honk"), ("horde", "murmur")],
    "news_van_signal":                   ("sfx", "radio_static"),   # a news van's weak signal
    "tv_broadcast":                      ("sfx", "radio_static"),   # the last broadcast
    "ice_cream_jingle":                  [("sfx", "creepy_wind"), ("sfx", "ice_cream_truck_soft")],   # a jingle across an empty road, distant and softer, with ambience
    "ice_cream_van":                     [("sfx", "children_playground"), ("sfx", "ice_cream_truck")],   # "Sweet Survival": the same jingle, with children
    "distant_calliope":                  [("sfx", "creepy_wind"), ("sfx", "circus_music_soft")],   # "Music on the Wind": an impossible melody drifting over the hills
    "travelling_circus":                 ("sfx", "circus_music"),   # "The Travelling Circus": painted wagons and a ringmaster's welcome
    "presidential_envoy":                [("sfx", "walkie_talkie"), ("sfx", "wind")],
    "presidential_limo":                 [("sfx", "car_honk"), ("sfx", "wind")],
    "rocket_distress":                   ("sfx", "radio_static"),   # the radio call from the bunker
    "rocket_bunker":                     ("sfx", "walkie_talkie"),
    "rocket_boarding":                   ("sfx", "wind"),
    "rocket_launch_pad":                 ("horde", "murmur"),
    "tank_depot":                        ("sfx", "gunshots"),       # an armoured depot, guards with guns
    "armoured_checkpoint":               ("sfx", "machine_gun"),   # raiders watching from the wrecks behind a burning barricade
    "survivor_priority":                 NO_OWN_SOUND,   # no sound of its own yet
    "evac_gate":                         ("sfx_seq", ("harbor_horn", "ship_horn")),   # The Port Gate: harbour with a ship horn, then a single ship horn
    "evac_quota":                        ("sfx", "harbor_workers"),   # The Harbour Master's Quota, stage 1: dock workers talking
    "evac_berths":                       ("sfx", "harbor_engine"),    # The Harbour Master's Quota, stage 2: a ship's engine ticking over
    "evac_boarding":                     [("horde", "roar"), ("sfx", "warzone")],   # the horde has found the port, a war zone behind it
    "special_walking_dead":              ("sfx", "wind"), 
    "special_twd_daryl":                 ("sfx", "engine_start"),   # Daryl and his chopper
    "special_twd_michonne":              [("sfx", "car_honk"), ("sfx", "wind")],
    "special_twd_carol":                 [("sfx", "dog_barking"), ("sfx", "wind")],
    "special_twd_glenn":                 [("sfx", "car_honk"), ("sfx", "wind")],
    "special_twd_negan":                 ("sfx", "wind"),
    "special_twd_greene_farm":           [("sfx", "dog_barking"), ("sfx", "wind")],
    "special_telltale_lee":              [("sfx", "walkie_talkie"), ("sfx", "wind")],   # Clementine's walkie-talkie crackling in the garden, wind under it
    "special_telltale_kenny":            [("sfx", "dog_barking"), ("sfx", "wind")],
    "special_telltale_motor_inn":        [("sfx", "car_honk"), ("sfx", "wind")],
    "special_last_of_us":                ("sfx", "wind"),  
    "special_last_of_us_sarah":          ("sfx", "crickets"),   
    "special_resident_evil":             [("sfx", "engine_start"), ("sfx", "wind")],   # Claire beside her motorcycle at a toll booth    
    "special_re_leon_ashley":            ("sfx", "gunshots"),       # Leon and Ashley, shots in the dark
    "special_re_jill_carlos":            [("sfx", "gunshots"), ("zombies", 1)],   # trading shots with something that will not stay down
    "special_re_chris_rebecca":          ("sfx", "wind"),
    "special_re_ada":                    ("sfx", "wind"),
    "special_re_grace":                  ("sfx", "city_siren"),
    "special_zombieland":                ("sfx", "city_siren"),
    "special_zombieland_sisters":        [("sfx", "car_honk"), ("sfx", "wind")],
    "special_dead_rising":               ("sfx", "city_siren"),
    "special_dead_rising_chuck":         [("sfx", "car_honk"), ("sfx", "wind")],
    "special_dead_rising_3":             [("sfx", "car_honk"), ("sfx", "wind")],
    "special_world_war_z":               ("sfx", "city_siren"),   # "Gridlock": sirens wailing over a jammed highway
    "special_world_war_z_sean":          [("sfx", "walkie_talkie"), ("sfx", "wind")],
    "special_dying_light":               ("sfx", "crickets"),
    "special_dying_light_aldemirs":      ("sfx", "city_siren"),
    "special_dying_light_brecken_zere":  [("sfx", "walkie_talkie"), ("sfx", "wind")],   # "The Tower Radio": Harris's hand radio, wind under it
    "special_warm_bodies":               ("zombies", 1),        # Romeo, a shambling grey figure (friendly)
    "special_warm_bodies_perry_nora":    ("sfx", "wind"),
    "special_warm_bodies_marcus":        ("zombies", 1),        # a lone zombie shuffling down the road
    "special_shaun_of_the_dead":         ("sfx", "city_siren"),
    "special_i_am_legend":               ("sfx", "radio_static"),   # the AM broadcast
    "rare_intact_vehicle":               ("sfx", "engine_start"),   # coaxing the engine of a left-behind vehicle to life
    "rare_stranded_driver":              [("sfx", "car_honk"), ("sfx", "wind")],
    "rare_beyond_repair":                ("sfx", "engine_start"),   # a vehicle coughing smoke and shedding parts
    "rare_warlord_toll":                 ("sfx", "machine_gun"),   # armed riders block the road; running the gauntlet means gunfire
}


# THE SOUND OF AN EVENT OPTION'S RESULT  (edit this list)
#
# What plays on the result popup after the player picks an option. One entry per option that should sound different:
#     (event id, option number): cue
# The option number is the one on the button and the key (1 = the first option, 2 = the second, ...). The cue has the same
# shape as an EVENT_SOUNDS entry: ("sfx", "gunshots"), ("zombies", 2), ("horde", "murmur"), or a list of cues to layer
# them: [("sfx", "gunshots"), ("horde", "murmur")]. An effect name must exist in EVENT_SFX above.
# An option that is not listed here plays the event's own sound again (EVENT_SOUNDS), so entries can be added gradually.
# check_sounds.py (EVENT POPUPS tab, keys 1 / 2 / 3 / 4) plays these, so each one can be listened to before playing the game.
EVENT_CHOICE_SOUNDS = {
    # EXAMPLE: the second option of the roadside cache ends in gunfire. Copy this line for more options; delete it if wrong.
    ("stranded_traveller", 2):               ("sfx", "engine_start"),
    ("broken_axle", 1):                      [("sfx", "wrench"), ("sfx", "wind")],
    ("toll_gang", 1):                        ("sfx", "gunshots"),
    ("ambulance_callout", 1):                ("sfx", "city_siren"),
    ("ambulance_callout", 2):                ("sfx", "city_siren"),
    ("ambulance_callout", 3):                ("sfx", "city_siren"),
    ("tow_truck_wreck", 1):                  ("sfx", "engine_start"),
    ("police_stalled_evac_bus", 1):          ("sfx", "harbor_workers"),
    ("police_stalled_evac_bus", 2):          ("sfx", "harbor_workers"),
    ("police_stalled_evac_bus", 3):          ("sfx", "walkie_talkie"),
    ("military_forgotten_depot", 2):         [("sfx", "wrench"), ("sfx", "wind")],
    ("military_wrecked_supply_convoy", 1):   [("sfx", "wrench"), ("sfx", "wind")],
    ("civ_duct_tape_and_hope", 1):           [("sfx", "wrench"), ("sfx", "wind")],
    ("ambush_swarm", 1):                     [("horde", "roar"), ("sfx", "warzone")],
    ("highway_ambush", 1):                   [("sfx", "warzone"), ("zombie", 2)],
    ("highway_ambush", 2):                   [("sfx", "gunshots"), ("horde", "murmur")],
    ("highway_ambush", 3):                   [("sfx", "warzone"), ("zombie", 2)],
    ("presidential_envoy", 2):               ("sfx", "wind"),
    ("presidential_escort", 3):              [("sfx", "car_honk"), ("sfx", "wind")],
    ("armoured_checkpoint", 1):              ("sfx", "warzone"),
    ("rare_beyond_repair", 1):               [("sfx", "wrench"), ("sfx", "wind")],
    ("rare_intact_vehicle", 1):              [("sfx", "car_honk"), ("sfx", "wind")],
    ("rare_intact_vehicle", 2):              [("sfx", "wrench"), ("sfx", "wind")],
    ("rare_intact_vehicle", 3):              ("sfx", "wind"),
    # ("roadside_cache", 1):             ("sfx", "engine_start"),
    # ("zombies_on_the_road", 3):        [("sfx", "gunshots"), ("zombies", 2)],
}


# The sound of every event with a given "trigger" (event dict key) that has no entry of its own in EVENT_SOUNDS: trigger -> cue.
# Checked after EVENT_SOUNDS and before DEFAULT_EVENT_SOUND, so a new event of that kind gets the sound without being listed.
EVENT_TRIGGER_SOUNDS = {
    "evacuation": ("sfx", "harbor_horn"),   # any other evacuation event (all four now have entries of their own)
}


# Events whose popup sound plays longer than EVENT_SOUND_SECONDS: event id -> seconds (counted the same way: only while
# it plays). Passed to set_event_sound(seconds=seconds_for_event(event)).
EVENT_SOUND_DURATIONS = {
    "evac_boarding": 15.0,   # the whole warzone effect, with the horde roar under it
    "evac_gate": 16.0,       # harbor_horn (8.7 s), then ship_horn (6 s)
    "highway_ambush": 10.0,  # both bursts of the machine gun
    "endless_traffic_jam": 10.0,   # the honking and the horde murmur play together for 10 s, then both fade out
    # city_siren.ogg is a 10 s one-shot with its own fade-out baked in, so it plays right to the end:
    "special_world_war_z":             10.0,
    "ambulance_checkpoint":            10.0,
    "police_looters_cornering_family": 10.0,
    "police_stalled_evac_bus":         10.0,
    "ice_cream_jingle":                19.3,   # the whole ice cream jingle
    "ice_cream_van":                   19.3,   # the same jingle, softer
    "distant_calliope":                15.0,   # the wind with the faint circus tune in it, then both fade out
    "travelling_circus":               20.0,   # the circus music, then it fades out (the file is 30 s long)
    "presidential_escort":             18.0,   # the fanfare and the start of the march (the file is 57 s long), then it fades out
    "civ_community_garden":            18.5,   # the bells ring out, the children playing then fades
    "church_group_bus":                18.5,   # the bells (18.5 s) ring out; the choir bed (file 20.8 s) then fades by 20 s, before its file would loop
}


# Events whose LOOPING sounds (zombie clips, horde murmur / roar) fade out earlier than the event's whole sound: event id ->
# seconds. A one-shot effect (EVENT_SFX) keeps playing until the event's own time (above) is up.
EVENT_LOOP_SECONDS = {
    "evac_boarding": 10.0,   # the horde roar fades at 10 s, the warzone effect plays on to 15 s
    "highway_ambush": 8.0,   # the zombie clips fade at 8 s, the machine gun plays on to its end
}


# WHAT IS LOADED WHEN  (edit this list)
# Nothing is read at startup, and only the sounds of a group are queued (loaded a few ms per frame by update_preload()) once
# that group is requested (request_group). A sound in no requested group still works: it loads on the spot when an event needs it.
# Items: ("sfx", name) an EVENT_SFX effect, ("horde", section), ("zombies", None) = every zombie clip.
PRELOAD_GROUPS = {
    # Needed by the events that every run can meet, ambushes, armed riders, sirens and hand radios included: queued as soon as the
    # game starts, so no big file is decoded in the middle of a screen (that made the music stutter when the map first opened).
    "startup": [("sfx", "wind"), ("sfx", "engine_start"), ("sfx", "radio_static"), ("sfx", "rain"), ("sfx", "traffic_jam"),
                ("horde", "murmur"), ("zombies", None),
                ("sfx", "gunshots"), ("sfx", "machine_gun"), ("sfx", "city_siren"), ("sfx", "walkie_talkie"),
                ("horde", "roar"), ("horde", "build"),
                # sounds of ordinary events that any run can meet: the scrap trader and other vehicle offers (car_honk), small town
                # survivors (dog_barking, harbor_workers), the damaged bridge (river), the church group bus (church_bells, church_choir)
                ("sfx", "car_honk"), ("sfx", "dog_barking"), ("sfx", "harbor_workers"), ("sfx", "river"),
                ("sfx", "church_bells"), ("sfx", "church_choir"),
                # the wrench drawer plays on every REPAIR (convoy.py repair) and in the repair events, so it is ready before the first one
                ("sfx", "wrench"),
                # the zipper that follows the wrench of every SCAVENGE (SCAVENGE_ZIPPER_SOUND)
                ("sfx", "zipper")],
    # The Pacific port: queued when the first evacuation event opens, which is two events before "Loading Under Fire".
    "evacuation": [("sfx", "warzone"), ("horde", "roar"), ("sfx", "harbor_horn"), ("sfx", "ship_horn"), ("sfx", "harbor_workers"), ("sfx", "harbor_engine")],
    # Civilian background: its community garden event (children_playground) exists for no other background; queued once the
    # background is chosen (BACKGROUND_PRELOAD).
    "background_civilian": [("sfx", "children_playground")],
    # The Package (presidential mission): the escort event's anthem; queued once the mission is accepted (MISSION_PRELOAD).
    "mission_the_package": [("sfx", "hail_to_the_chief")],
    # The special survivor events (crickets: Sarah, Dying Light): they only exist once "The Long Road Again" unlocks them
    # (EVENT_GROUP_PRELOAD); queued when that group is unlocked (or sandbox mode allows every group).
    "special_survivor_events": [("sfx", "crickets")],
    # The two missions whose sounds exist in no other event (see MISSION_PRELOAD): queued as soon as the mission is accepted.
    "mission_sweet_tooth": [("sfx", "ice_cream_truck"), ("sfx", "ice_cream_truck_soft"), ("sfx", "creepy_wind")],
    "mission_strange_music": [("sfx", "creepy_wind"), ("sfx", "circus_music_soft"), ("sfx", "circus_music")],
}
# An event that is OPEN also requests these groups (event id -> group), on top of the "evacuation" trigger below.
EVENT_PRELOAD = {}
# A mission (mission_data.py id) that is ACTIVE requests this group: its first event only comes after a journey, so there is time.
# The other missions need nothing special: their events use the sounds of the other groups.
MISSION_PRELOAD = {"sweet_tooth": "mission_sweet_tooth", "strange_music": "mission_strange_music",
                   "the_package": "mission_the_package"}
# The chosen player background (background_data.py) requests this group: its background-only events (background_event_data.py) have sounds
# no other event uses. (The other backgrounds need nothing extra: their events use sounds that load at startup.)
BACKGROUND_PRELOAD = {"Civilian": "background_civilian"}
# An UNLOCKED event group (achievement_data "unlocks_events"; config.SPECIAL_EVENTS_GROUP) requests this group.
EVENT_GROUP_PRELOAD = {"special_survivor_events": "special_survivor_events"}
EVENT_TRIGGER_PRELOAD = {"evacuation": "evacuation", "evacuation_stage": "evacuation"}   # event "trigger" -> group


def loop_seconds_for_event(event):
    """When the looping sounds of an event dict fade out (None: together with the rest, at seconds_for_event)."""
    return EVENT_LOOP_SECONDS.get((event or {}).get("id"))


def seconds_for_event(event):
    """How long the popup sound of an event dict plays before it fades out (EVENT_SOUND_SECONDS unless the event has its
    own entry in EVENT_SOUND_DURATIONS)."""
    return EVENT_SOUND_DURATIONS.get((event or {}).get("id"), EVENT_SOUND_SECONDS)


def has_own_sound(event_id):
    """True when the event has a sound of its own in EVENT_SOUNDS: wind chosen on purpose counts, the NO_OWN_SOUND
    placeholder (and an event with no entry at all) does not."""
    return event_id in EVENT_SOUNDS and EVENT_SOUNDS[event_id] is not NO_OWN_SOUND


def cue_for_event(event):
    """The EVENT_SOUNDS cue of an event dict (None: no event). An event without an entry gets the cue of its
    "trigger" (EVENT_TRIGGER_SOUNDS), else DEFAULT_EVENT_SOUND, the wind sound. A single (kind, value) tuple, or a list of them."""
    if not event:
        return None
    cue = EVENT_SOUNDS.get(event.get("id"))
    if cue is None:
        cue = EVENT_TRIGGER_SOUNDS.get(event.get("trigger"), DEFAULT_EVENT_SOUND)
    return cue


def cue_for_choice(event, choice):
    """The cue of the result popup of option `choice` (0 = the first option, as game.resolve_event_choice counts) of an event
    dict: its EVENT_CHOICE_SOUNDS entry, else the event's own sound (cue_for_event)."""
    if not event:
        return None
    entry = EVENT_CHOICE_SOUNDS.get((event.get("id"), (choice or 0) + 1))
    return entry if entry is not None else cue_for_event(event)


def cue_list(cue):
    """A cue as a list of (kind, value) tuples: None -> [], one tuple -> [tuple], a list stays a list."""
    if not cue:
        return []
    if isinstance(cue, tuple) and cue and isinstance(cue[0], str):
        return [cue]
    return list(cue)


def _normal_label(label):
    """A button label as it is looked up in BUTTON_CLICK_SOUNDS: capitals, without a leading "1. " / "2. "."""
    text = str(label).strip()
    number, dot, rest = text.partition(". ")
    if dot and number.isdigit():
        text = rest
    return text.upper()


def _label_to_file():
    """The table above turned round: button label -> sound file name."""
    lookup = {}
    for filename, labels in BUTTON_CLICK_SOUNDS.items():
        for label in labels:
            lookup[_normal_label(label)] = filename
    return lookup

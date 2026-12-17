"""Game rules for THE LAST CONVOY (package): the Vehicle and Game classes.

This package must stay free of pygame, so the rules can be imported and tested without a display. Outside the package it
imports only config.py, history_log.py, vehicle_data.py, upgrade_data.py, background_data.py, achievement_data.py,
achievements.py, instructions_data.py, story_data.py and the map data / pathfinding from map_data.py. The one exception is
state._real_music(), which loads settings_store, music_manager and sound_manager (pygame code) only when Game() is built
without injected audio. main.py owns the window, input and drawing.

`Game` (core.py) is assembled from mixins, one per area of the rules, so `from game import Game, Vehicle,
recovery_cost` works as it did when this was a single game.py:

  vehicle.py     Vehicle, recovery_cost
  null_audio.py  NullAudio: silent music / sound managers for tests, Game(music=NullAudio(), sound=NullAudio())
  state.py       __init__, reset, run statistics, say (the event log), end_run
  navigation.py  the screen property, pause menu, credits, instructions, "are you sure?" popup, fullscreen
  audio.py       music per screen / game state, mute
  horde.py       the horde's position, the gap, danger states, zombie count
  survival.py    difficulty, daily food and water use, advance_time, defeat
  conditions.py  survivor hunger, thirst and injury stages (counts, daily update, who leaves or dies)
  convoy.py      vehicle totals, cargo and fuel capacity, gain / trim supplies, drivers and seats, recover /
                 abandon / repair vehicles, who rides where
  travel.py      destination, plan_trip, travel danger, ambushes, arriving, events, victory
  weather.py     the weather on the road: daily change, slowdown, damage, side effects (part of TravelMixin)
  evacuation.py  the Pacific Coast evacuation: three scripted events, ship berths, who escapes
  scavenge.py    the sites of a stop, the SCAVENGE popup, site yields, finding survivors
  background_rules.py  what the chosen player background does: repair / recovery / upgrade prices, scavenge and
                 recruit luck, event adjustments (numbers in background_data.py)

The event log (messages that know their good / bad parts: compose, note, add_entry) is history_log.py in the project
folder, outside this package, so the screens and achievements.py can use it without loading the game rules.

The rest of the package is support code the mixins use (it is not mixed into Game):

  event_manager.py      EventManager: choosing and running events (the event definitions are in event_data/)
  effect_handler.py     validated application of event effects, and the cost rules of event choices
  survivor_manager.py   SurvivorManager: the survivor records, who joins and who is lost (names and special survivors in
                        survivor_data.py, made by survivor_generator.py, loss order set by survivor_priority.py)
  mission_manager.py    MissionManager: mission activation, objective and stage tracking (definitions in
                        mission_data.py, rewards applied by mission_handler.py)

A new rule goes in the mixin of its area; a method may call methods of the other mixins through self.
"""
import random   # noqa: F401  (old code and tests reach the random module as game.random)

from data.map_data import NODES, SITES, START, SURVIVOR_FINDS, shortest_path   # noqa: F401  (names game.py used to have)
from data.vehicle_data import RECOVERY_COSTS, VEHICLE_SPECS   # noqa: F401

from .core import Game
from .vehicle import Vehicle, recovery_cost

__all__ = ["Game", "Vehicle", "recovery_cost"]

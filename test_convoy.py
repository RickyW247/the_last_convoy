"""Runs ALL automated tests for THE LAST CONVOY. Keep this file in the game folder, next to main.py.

How to run:
    python test_convoy.py                                         (everything)
    python -m unittest test_convoy -v                             (everything, same thing)
    python -m unittest tests.test_events -v                       (one file only)
    python -m unittest tests.test_events.EventManagerTests -v     (one group only)

The tests themselves live in the tests/ folder, one test_*.py file per area, and are found automatically:
a new tests/test_something.py is picked up without editing this file. Shared helpers are in tests/helpers.py.

The tests run headless (SDL's dummy video driver and silent audio), so no game window opens. Random events and
random rolls are replaced by controlled stand-ins wherever a result must be repeatable. Tests that name stops or
distances of the map run on a pinned map layout (PINNED_LAYOUT in tests/helpers.py), and the save tests write to
a temporary folder, never the player's own saves.

Coverage:
- tests/test_game_rules.py ..... the game rules: flow, statistics, difficulty, horde, convoy, survival, sites,
                                 travel, journeys, sandbox, conditions, evacuation, scavenging (GameFlowTests,
                                 RunStatisticsTests, HordeAttackAndConditionTests, DifficultyTests, HordeTests,
                                 ConvoyTests, SurvivalTests, SiteTests, TravelTests, JourneyTests, SandboxTests,
                                 ConditionTests, HordeAttackTests, EvacuationTests, ScavengeResultTests)
- tests/test_effects.py ........ effect_handler.py: every effect type, losses, payments, requirements, rescues that
                                 do not fit, data validators (ApplyEffectsTests, VehicleToLoseTests,
                                 ResourceLossTests, CostTests, PaymentTests, RequirementTests, FittedEffectsTests,
                                 DefendedLossTests, ValidatorTests)
- tests/test_events.py ......... event_data.py and the event manager: data, mission events, crewed vehicles,
                                 selection, results, locked choices, result-screen changes (EventDataTests,
                                 MissionEventDataTests, CrewedVehicleTests, EventManagerTests, ChangesTests)
- tests/test_event_ui.py ....... event_ui.py: choice buttons, clicks, result screen, hover cursor (EventUiTests)
- tests/test_map.py ............ map_data.py and map_system.py: map data, sites, roads, pathfinding, drawing
                                 (MapSystemTests, SiteDataTests)
- tests/test_missions.py ....... missions: every destination reachable on every layout, prerequisites, rewards,
                                 stockpile missions and multi-stage missions (DestinationMissionTests,
                                 MissionDataTests, StockpileDataTests, StockpileBehaviourTests,
                                 StockpileGameHookTests, StageDataTests, StageBehaviourTests, StageGameTests)
- tests/test_vehicles.py ....... vehicle_data.py, vehicle_rendering.py, the upgrade rules and the convoy rules
                                 (VehicleDataTests, VehicleSpriteTests, UpgradeCatalogueTests, VehicleUpgradeTests,
                                 GameUpgradeTests, UninstallTests, ConvoyRulesTests)
- tests/test_layouts.py ........ window-pixel layouts of every screen and popup at many window sizes
                                 (ScreenLayoutTests, ListScreenLayoutTests)
- tests/test_screens.py ........ buttons.py and ui screens: title, lore, background, menu, settings, difficulty,
                                 save slots, convoy, vehicles, popups, ending, vehicle placement
                                 (ScreenButtonTests, ScreenDrawingTests, ConvoyDrawingTests)
- tests/test_history.py ........ the history log and its screen navigation (HistoryLogTests,
                                 HistoryNavigationTests)
- tests/test_savegame.py ....... savegame.py: slots, round trip, damaged files (SaveGameTests, DamagedSaveTests)
- tests/test_helpers.py ........ config, theme, widgets (text fitting, bars, Button), layout zombie slots, pixel_art
                                 and the convoy scene maths, no assets needed (HelperTests, ConfigTests, ThemeTests,
                                 TextHelperTests, BarTests, ButtonTests, PixelArtTests, ConvoySceneMathTests,
                                 AnimationClockTests)
- tests/test_text_data.py ...... instructions_data.py and story_data.py (InstructionsTextTests, StoryTextTests)
- tests/test_headless_game.py .. the game rules work without pygame or settings (HeadlessGameTests)
- tests/test_abilities.py ...... vehicle special abilities (AbilityDataTests, ReinforcedProtectionTests,
                                 RecoverySupportTests)
- tests/test_achievements.py ... achievement tracker, saved progress, screen layout (function tests)
- tests/test_backgrounds.py .... player background abilities (BackgroundRulesTest, SmokeTest)
- tests/test_background_icons.py background icons: files and layout (function tests)
- tests/test_background_info.py  YOUR BACKGROUND: the HUD icon button, the read-only background screen and its
                                 open / close rules (HudIconLayoutTests, BackgroundInfoLayoutTests, OpenCloseTests)
- tests/test_reduce_motion.py .. the REDUCE MOTION accessibility option: setting, saving, still scene (function tests)
- tests/test_weather.py ........ weather rules, config.WEATHER and ui/weather.py drawing (function tests)
- tests/test_warmup.py ......... the convoy warm-up queue, ui/warmup.py WarmupQueue (function tests)
- tests/test_scenery.py ........ desert / highway scenery on every map layout (SceneryTests)
- tests/test_structure.py ...... no star imports, README version and file list (StructureTests, ReadmeTests)
Files marked "function tests" use plain module-level test_* functions: they run through this file (or pytest), but
`python -m unittest tests.test_weather` finds nothing in them. Run one with `python -m tests.test_weather`.
Tests that need the PNG files in assets/ are skipped automatically when that folder is missing.
"""
import importlib
import os
import types
import unittest

GAME_DIR = os.path.dirname(os.path.abspath(__file__))
TESTS_DIR = os.path.join(GAME_DIR, "tests")


def _function_tests():
    """Module-level test_* functions (pytest style), which unittest discovery ignores."""
    suite = unittest.TestSuite()
    for filename in sorted(os.listdir(TESTS_DIR)):
        if not (filename.startswith("test_") and filename.endswith(".py")):
            continue
        name = "tests." + filename[:-3]
        try:
            module = importlib.import_module(name)
        except Exception:
            continue   # discover() already reports this import failure
        for attr in sorted(dir(module)):
            func = getattr(module, attr)
            if (attr.startswith("test_") and isinstance(func, types.FunctionType)
                    and func.__module__ == module.__name__):
                suite.addTest(unittest.FunctionTestCase(func, description=f"{name}.{attr}"))
    return suite


def load_tests(loader, standard_tests, pattern):
    """Collect every tests/test_*.py file (this is what makes `python -m unittest test_convoy` run them all).

    Test classes are found by discovery; plain module-level test_* functions are added by _function_tests().
    """
    suite = loader.discover(TESTS_DIR, pattern="test_*.py", top_level_dir=GAME_DIR)
    suite.addTests(_function_tests())
    return suite


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Tests for vehicles: vehicle_data, sprites (vehicle_rendering) and the upgrade rules (upgrade_data, game.convoy)."""

import unittest

import pygame

import vehicle_data
from ui import vehicle_rendering
from game.convoy import ConvoyMixin
from game.vehicle import Vehicle, recovery_cost
from config import DEFENSE_REDUCTION_CAP, RECOVERY_SITE_KEYS, REINFORCED_PROTECTION_BONUS
from map_data import MILITARY_BASE, SITES
from upgrade_data import (ALL_TYPES, BIKE_TYPES, TRAILER_DUST, TRAILER_SCENE_SIZE, TRAILER_TYPES, UPGRADE_LOOKS,
                          UPGRADES, apply_effects, conflicting_upgrade, describe_effects, fully_upgraded_stats,
                          get_upgrade, look_for, stat_changes, trailer_for, upgrades_for)
from vehicle_data import VEHICLE_SPECS

from tests.helpers import make_game, needs_vehicle_assets

STAT_KEYS = {"speed", "health", "passengers", "cargo", "defense", "fuel_capacity", "fuel_consumption"}
ZERO_ALLOWED_STATS = {"defense"}   # the weakest vehicles have no protection at all


class VehicleDataTests(unittest.TestCase):
    def test_all_vehicle_tables_cover_the_same_types(self):
        types = set(VEHICLE_SPECS)
        self.assertGreaterEqual(len(types), 8)                       # the roster has grown a lot (50+ types)
        for start in ("Pickup Truck", "Passenger Van", "School Bus"):
            self.assertIn(start, types)
        self.assertEqual(set(vehicle_data.VEHICLE_ROLES), types)
        self.assertTrue(types <= set(vehicle_data.VEHICLE_LOOKS))
        self.assertTrue(types <= set(vehicle_rendering._SPRITE_FILES))

    def test_specs_have_whole_number_stats(self):
        """Every stat is a whole number and positive; only defense may be 0 (Scooter, Clown Car, Formula 1 Car)."""
        for name, stats in VEHICLE_SPECS.items():
            with self.subTest(vehicle=name):
                self.assertEqual(set(stats), STAT_KEYS)
                for key, value in stats.items():
                    self.assertIsInstance(value, int, key)
                    if key in ZERO_ALLOWED_STATS:
                        self.assertGreaterEqual(value, 0, key)
                    else:
                        self.assertGreater(value, 0, key)

    def test_bonus_and_military_sets_only_name_real_vehicles(self):
        self.assertTrue(vehicle_data.BONUS_VEHICLES <= set(VEHICLE_SPECS))
        self.assertTrue(vehicle_data.MILITARY_VEHICLES <= set(VEHICLE_SPECS))
        self.assertEqual(set(vehicle_data.STANDARD_VEHICLES), set(VEHICLE_SPECS) - vehicle_data.BONUS_VEHICLES)
        for start in ("Pickup Truck", "Passenger Van", "School Bus"):   # the starting convoy is never a bonus reward
            self.assertIn(start, vehicle_data.STANDARD_VEHICLES)

    def test_scene_size_and_dust_tables_name_real_vehicles(self):
        self.assertTrue(set(vehicle_data.VEHICLE_SCENE_SIZE) <= set(VEHICLE_SPECS))
        for name, factor in vehicle_data.VEHICLE_SCENE_SIZE.items():
            self.assertGreater(factor, 0, name)
        self.assertTrue(set(vehicle_data.VEHICLE_DUST_POINTS) <= set(VEHICLE_SPECS))
        for name, points in vehicle_data.VEHICLE_DUST_POINTS.items():
            self.assertTrue(points, name)
            for fraction in points:
                self.assertTrue(0 < fraction <= 1, f"{name}: dust point {fraction} is outside the sprite")
        for fraction in vehicle_data.DEFAULT_DUST_POINTS:
            self.assertTrue(0 < fraction <= 1)

    def test_every_vehicle_has_dust_points_and_a_reference_height(self):
        """Without an entry the game silently falls back (default dust points; loading the PNG at launch)."""
        self.assertEqual(set(VEHICLE_SPECS) - set(vehicle_data.VEHICLE_DUST_POINTS), set())
        self.assertTrue(set(vehicle_rendering._REFERENCE_HEIGHTS) <= set(VEHICLE_SPECS))
        for name, height in vehicle_rendering._REFERENCE_HEIGHTS.items():
            self.assertGreater(height, 0, name)

    def test_special_abilities(self):
        for vehicle_type, key in vehicle_data.VEHICLE_ABILITIES.items():
            self.assertIn(vehicle_type, VEHICLE_SPECS)
            info = vehicle_data.ability_info(vehicle_type)
            self.assertIs(info, vehicle_data.ABILITY_INFO[key])
            for field in ("name", "text", "short"):
                self.assertTrue(info[field], f"{key}.{field}")
        self.assertIsNone(vehicle_data.ability_info("Pickup Truck"))

    def test_recovery_costs(self):
        for name, cost in vehicle_data.RECOVERY_COSTS.items():
            self.assertIn(name, VEHICLE_SPECS)
            self.assertGreater(cost, 0)
        for name in VEHICLE_SPECS:
            self.assertGreater(recovery_cost(name), 0)
        self.assertEqual(recovery_cost("Unlisted Vehicle"), 3)

    def test_looks_and_sprite_files(self):
        for name, look in vehicle_data.VEHICLE_LOOKS.items():
            self.assertTrue(look["label"], name)
        files = list(vehicle_rendering._SPRITE_FILES.values())
        self.assertEqual(len(files), len(set(files)), "two vehicles share one sprite file")
        for filename in files:
            self.assertTrue(filename.endswith(".png"))

    def test_every_look_an_upgrade_can_give_has_a_sprite_file(self):
        for upgrade in UPGRADES:
            for vehicle_type in upgrade["types"]:
                look = look_for(vehicle_type, [upgrade["id"]])
                self.assertIn(look, vehicle_rendering._SPRITE_FILES, f"{upgrade['id']} on {vehicle_type}")

    def test_the_starting_convoy_is_playable(self):
        g = make_game()
        for vehicle in g.vehicles:
            self.assertIn(vehicle.vehicle_type, VEHICLE_SPECS)
        self.assertGreaterEqual(g.survivors, len(g.vehicles))                    # a driver for each vehicle
        self.assertLessEqual(g.survivors, g.convoy_stats()["passengers"])        # a seat for each survivor
        self.assertLessEqual(g.cargo_used(), g.convoy_stats()["cargo"])
        self.assertLessEqual(g.fuel, g.convoy_stats()["fuel_capacity"])

    def test_unknown_vehicle_sprite_is_an_error(self):
        with self.assertRaises(KeyError):
            vehicle_rendering.get_vehicle_sprite("Hovercraft")


@needs_vehicle_assets
class VehicleSpriteTests(unittest.TestCase):
    """Every sprite, including the upgraded looks."""

    def test_every_vehicle_sprite_loads_with_transparency_and_is_cached(self):
        for name in vehicle_rendering._SPRITE_FILES:
            with self.subTest(vehicle=name):
                sprite = vehicle_rendering.get_vehicle_sprite(name)
                self.assertGreater(sprite.get_width(), 0)
                self.assertGreater(sprite.get_height(), 0)
                self.assertTrue(sprite.get_flags() & pygame.SRCALPHA, "sprite has no transparency")
                self.assertIs(vehicle_rendering.get_vehicle_sprite(name), sprite)

    def test_sprites_have_no_empty_rows_under_the_wheels(self):
        """Vehicles are placed by the bottom edge of their image; empty rows there make them float.

        The PNG files have transparent padding, so get_vehicle_sprite trims it; this checks what it returns, in both
        the fine and the coarse version (shrinking to art pixels can bring an empty row back after the PNG was trimmed)."""
        for name in vehicle_rendering._SPRITE_FILES:
            for coarse in (False, True):
                with self.subTest(vehicle=name, coarse=coarse):
                    sprite = vehicle_rendering.get_vehicle_sprite(name, coarse)
                    empty_rows = sprite.get_height() - sprite.get_bounding_rect().bottom
                    self.assertEqual(empty_rows, 0,
                                     f"{empty_rows} transparent row(s) under the {name}; it will float above the road")

    def test_coarse_sprites_are_cached_and_smaller(self):
        for name in ("Pickup Truck", "School Bus", "Semi-Truck"):
            with self.subTest(vehicle=name):
                fine = vehicle_rendering.get_vehicle_sprite(name)
                coarse = vehicle_rendering.get_vehicle_sprite(name, coarse=True)
                self.assertIs(vehicle_rendering.get_vehicle_sprite(name, coarse=True), coarse)
                self.assertLess(coarse.get_width(), fine.get_width())

    def test_a_trailer_rig_is_wider_than_the_vehicle_and_keeps_its_wheels_on_the_road(self):
        rig = vehicle_rendering.get_rig_sprite("Pickup Truck", "Utility Trailer")
        pickup = vehicle_rendering.get_vehicle_sprite("Pickup Truck")
        self.assertGreater(rig.get_width(), pickup.get_width())
        self.assertEqual(rig.get_height() - rig.get_bounding_rect().bottom, 0)
        self.assertIs(vehicle_rendering.get_rig_sprite("Pickup Truck", None), pickup)   # no trailer: the plain sprite
        points = vehicle_rendering.rig_dust_points("Pickup Truck", "Utility Trailer",
                                                   vehicle_data.VEHICLE_DUST_POINTS["Pickup Truck"],
                                                   TRAILER_DUST["Utility Trailer"])
        self.assertEqual(len(points), 4)
        self.assertTrue(all(0 < p <= 1 for p in points))


# ---------------------------------------------------------------------------------------------------- upgrades
class FakeSurvivors:
    """The survivor manager as the convoy rules read it: a list of dicts (adult_count reads .survivors)."""

    def __init__(self, adults=8):
        self.survivors = [{"id": i, "age": 30, "can_drive": True} for i in range(adults)]

    def get_survivors(self):
        return self.survivors


# Sites are compared by SITE KEY (config.RECOVERY_SITE_KEYS), not by display name.
RECOVERY_SITE = "mixed"      # Truck Stop
OTHER_SITE = "farm"


class UpgradeGame(ConvoyMixin):
    """Just enough of Game for the convoy mixin's upgrade, recovery and supply rules.

    `site` is a site KEY from map_data.SITES ("mixed" = Truck Stop, "repair" = Repair Depot, "military" = Military
    Installation, "farm", "hospital"...). `position` is the stop id (Game.position); the Military Base is always 11.
    """

    def __init__(self, site=RECOVERY_SITE, scrap=20, position=3, adults=8):
        self.vehicles = [Vehicle("Pickup Truck"), Vehicle("Semi-Truck")]
        self.scrap, self.status, self.survivors = scrap, "playing", 8
        self.food = self.water = self.fuel = 10
        self.selected_vehicle_type, self.vehicle_upgrades, self.selected_upgrade = "Semi-Truck", {}, None
        self.site, self.position, self.log, self.survivor_manager = site, position, [], FakeSurvivors(adults)
        self.journey, self.evacuation, self.vehicles_recovered, self.current_location = None, None, 0, "Test"
        self.advanced, self.abandon_confirm, self.confirmations = 0, None, []

    def current_sites(self):
        return [self.site]

    def say(self, message):
        self.log.append(message)

    def assign_survivors_to_vehicles(self):
        pass

    def advance_time(self, days):
        self.advanced += days

    def confirm_day_cost(self, *args, **kwargs):
        return True

    def ask_confirm(self, kind):
        self.confirmations.append(kind)

    def check_defeat(self):
        pass

    def enforce_limits(self):
        pass

    # Provided by other parts of Game (backgrounds, achievements); neutral here.
    def upgrade_price(self, upgrade, vehicle_type=None):
        return upgrade["cost"]

    def background_repair_discount(self):
        return 0

    def background_recovery_discount(self, vehicle_type):
        return 0

    def _achieve(self, *args, **kwargs):
        pass


class UpgradeCatalogueTests(unittest.TestCase):
    def test_ids_are_unique_and_entries_complete(self):
        ids = [u["id"] for u in UPGRADES]
        self.assertEqual(len(ids), len(set(ids)))
        for upgrade in UPGRADES:
            with self.subTest(upgrade=upgrade["id"]):
                self.assertTrue(set(upgrade["types"]) <= set(ALL_TYPES))
                self.assertGreater(upgrade["cost"], 0)
                self.assertTrue(upgrade["effects"])

    def test_upgrade_types_are_real_vehicles(self):
        self.assertTrue(set(ALL_TYPES) <= set(VEHICLE_SPECS))

    def test_every_vehicle_type_has_an_upgrade_and_the_semi_has_only_the_semi_trailer_as_cargo(self):
        self.assertTrue(all(upgrades_for(t) for t in ALL_TYPES))
        semi_cargo = [u["id"] for u in UPGRADES if "Semi-Truck" in u["types"] and u["category"] == "Cargo"]
        self.assertEqual(semi_cargo, ["semi_trailer"])

    def test_effects_are_described(self):
        self.assertEqual(describe_effects({"health": 25, "defense": 1}), "+25 HP  +1 DEF")
        self.assertEqual(describe_effects({"fuel_consumption": 4, "speed": -5}), "-5 SPD  +4 FUSE")   # STAT_ORDER

    def test_recovery_site_keys_are_real_sites(self):
        self.assertTrue(set(RECOVERY_SITE_KEYS) <= set(SITES))
        self.assertTrue({"mixed", "repair", "military"} <= set(RECOVERY_SITE_KEYS))
        self.assertNotIn(OTHER_SITE, RECOVERY_SITE_KEYS)

    def test_trailers_share_one_group_and_the_towed_ones_have_sprites_and_dust(self):
        trailers = [u for u in UPGRADES if u.get("group") == "trailer"]
        self.assertEqual({u["id"] for u in trailers},
                         {"semi_trailer", "utility_trailer", "flatbed_trailer", "travel_trailer"})
        for upgrade in trailers:
            with self.subTest(upgrade=upgrade["id"]):
                name = upgrade.get("trailer")
                if name is None:   # the Semi's own trailer replaces the picture instead of being towed
                    self.assertTrue(upgrade.get("look"))
                    continue
                self.assertIn(name, vehicle_rendering._SPRITE_FILES)
                self.assertIn(name, TRAILER_SCENE_SIZE)
                self.assertIn(name, TRAILER_DUST)
                self.assertTrue(all(0 < f <= 1 for f in TRAILER_DUST[name]))
        self.assertEqual(set(TRAILER_DUST), set(TRAILER_SCENE_SIZE))

    def test_upgrade_looks_have_sprites(self):
        for name, look in UPGRADE_LOOKS.items():
            self.assertIn(name, vehicle_rendering._SPRITE_FILES)
            self.assertTrue(look["label"])
            self.assertTrue(all(0 < f <= 1 for f in look["dust"]))

    def test_bikes_and_heavy_machines_cannot_tow(self):
        for name in BIKE_TYPES + ("Tank", "Excavator", "Bulldozer", "Crane Truck", "Car Carrier Truck"):
            with self.subTest(vehicle=name):
                self.assertNotIn(name, TRAILER_TYPES)
                self.assertFalse(any(u.get("trailer") for u in upgrades_for(name)))
        for name in ("Pickup Truck", "School Bus", "Semi-Truck"):
            self.assertIn(name, TRAILER_TYPES)

    def test_helpers(self):
        stats = {"health": 80, "speed": 5, "cargo": 40, "fuel_consumption": 2}
        self.assertEqual(apply_effects(stats, {"speed": -10, "fuel_consumption": -5, "cargo": -100}),
                         {"health": 80, "speed": 1, "cargo": 0, "fuel_consumption": 1})   # floors: 1, 1 and 0
        self.assertEqual(stats["speed"], 5)                                                # the input is not changed
        self.assertEqual(stat_changes(stats, {"health": 25, "defense": 1}), [("HP", 80, 105)])
        self.assertEqual(get_upgrade("armor_plating")["name"], "Armour Plating")
        self.assertIsNone(get_upgrade("nonsense"))

    def test_trailer_conflicts_and_towed_sprite(self):
        utility, flatbed = get_upgrade("utility_trailer"), get_upgrade("flatbed_trailer")
        self.assertEqual(conflicting_upgrade(flatbed, ["utility_trailer"]), "utility_trailer")
        self.assertIsNone(conflicting_upgrade(flatbed, ["armor_plating"]))
        self.assertIsNone(conflicting_upgrade(utility, ["utility_trailer"]))       # itself is not a conflict
        self.assertIsNone(conflicting_upgrade(get_upgrade("armor_plating"), ["utility_trailer"]))
        self.assertEqual(trailer_for(["armor_plating", "flatbed_trailer"]), "Flatbed Trailer")
        self.assertIsNone(trailer_for(["armor_plating"]))
        self.assertIsNone(trailer_for(["semi_trailer"]))                            # replaces the picture, not towed

    def test_fully_upgraded_stats_only_count_the_gains(self):
        base = VEHICLE_SPECS["Pickup Truck"]
        full = fully_upgraded_stats("Pickup Truck", base)
        self.assertEqual(full["speed"], base["speed"] + 6)          # the tune-up; trailer slowdowns are not counted
        self.assertEqual(full["defense"], base["defense"] + 1 + 4)  # plating + bumper
        for stat in base:
            self.assertGreaterEqual(full[stat], base[stat], stat)


class VehicleUpgradeTests(unittest.TestCase):
    """Upgrades on a single Vehicle."""

    def test_stats_and_look_change_but_the_baseline_does_not(self):
        v = Vehicle("Semi-Truck")
        base = dict(VEHICLE_SPECS["Semi-Truck"])
        self.assertEqual((v.sprite_type, v.upgrades), ("Semi-Truck", []))
        self.assertTrue(v.install_upgrade("semi_trailer"))
        self.assertEqual(v.stats["cargo"], base["cargo"] + 100)
        self.assertEqual(v.stats["speed"], base["speed"] - 5)
        self.assertEqual(v.stats["fuel_consumption"], base["fuel_consumption"] + 4)
        self.assertEqual(v.sprite_type, "Semi-Truck Trailer")
        self.assertEqual(look_for("Semi-Truck", v.upgrades), "Semi-Truck Trailer")
        self.assertEqual(VEHICLE_SPECS["Semi-Truck"], base)       # the baseline is never changed
        self.assertEqual(Vehicle("Pickup Truck").sprite_type, "Pickup Truck")

    def test_bad_installs_are_refused(self):
        v = Vehicle("Semi-Truck")
        self.assertTrue(v.install_upgrade("semi_trailer"))
        self.assertFalse(v.install_upgrade("semi_trailer"))       # once only
        self.assertFalse(v.install_upgrade("cargo_racks"))        # does not fit a semi
        self.assertFalse(v.install_upgrade("nonsense"))

    def test_armour_adds_current_health(self):
        v = Vehicle("Pickup Truck")
        v.health = 40
        v.install_upgrade("armor_plating")
        self.assertEqual((v.stats["health"], v.health), (105, 65))

    def test_stats_keep_their_floors(self):
        v = Vehicle("Pickup Truck")
        v.install_upgrade("fuel_injectors")
        self.assertEqual(v.stats["fuel_consumption"], 6)
        self.assertGreaterEqual(v.stats["speed"], 1)


class GameUpgradeTests(unittest.TestCase):
    """Installing upgrades through the convoy rules (place, scrap, selection, time)."""

    def test_upgrades_are_only_installed_at_recovery_stops(self):
        g = UpgradeGame(site=OTHER_SITE)
        self.assertEqual(g.upgrade_problem("semi_trailer"), g.UPGRADE_PLACE_MESSAGE)
        self.assertFalse(g.install_upgrade("semi_trailer"))
        self.assertEqual(g.scrap, 20)

    def test_upgrades_cost_scrap(self):
        g = UpgradeGame(scrap=3)
        self.assertIn("Need 8 scrap", g.upgrade_problem("semi_trailer"))

    def test_the_first_row_is_selected_until_another_is_picked(self):
        g = UpgradeGame()
        self.assertEqual(g.selected_upgrade_id(), "armor_plating")
        g.select_upgrade("semi_trailer")
        self.assertEqual(g.selected_upgrade_id(), "semi_trailer")
        self.assertEqual(g.upgrade_problem(), "")
        g.select_upgrade("cargo_racks")                           # does not fit the semi: ignored
        self.assertEqual(g.selected_upgrade_id(), "semi_trailer")

    def test_every_recovery_stop_allows_upgrades(self):
        for site in ("mixed", "repair", "military"):   # Truck Stop, Repair Depot, Military Installation
            with self.subTest(site=site):
                self.assertEqual(UpgradeGame(site=site).upgrade_problem("semi_trailer"), "")

    def test_sandbox_mode_allows_upgrades_anywhere(self):
        g = UpgradeGame(site=OTHER_SITE)
        g.sandbox = True
        self.assertEqual(g.upgrade_problem("semi_trailer"), "")

    def test_no_upgrades_on_the_road_or_after_the_run_is_over(self):
        g = UpgradeGame()
        g.journey = object()
        self.assertEqual(g.upgrade_problem("semi_trailer"), g.UPGRADE_ROAD_MESSAGE)
        g.journey, g.status = None, "lost"
        self.assertEqual(g.upgrade_problem("semi_trailer"), "The run is over.")

    def test_a_vehicle_you_do_not_own_cannot_be_upgraded(self):
        g = UpgradeGame()
        g.selected_vehicle_type = "Tank"
        self.assertEqual(g.upgrade_problem("armor_plating"), "You don't own a Tank.")

    def test_other_stops_refuse_upgrades_and_cost_no_time(self):
        for site in ("farm", "hospital"):
            with self.subTest(site=site):
                g = UpgradeGame(site=site)
                self.assertFalse(g.install_upgrade("semi_trailer"))
                self.assertEqual((g.scrap, g.advanced), (20, 0))

    def test_declining_the_day_cost_installs_nothing(self):
        g = UpgradeGame()
        g.confirm_day_cost = lambda *args, **kwargs: False
        self.assertFalse(g.install_upgrade("semi_trailer"))
        self.assertEqual((g.scrap, g.advanced), (20, 0))
        self.assertEqual(g.owned_vehicle("Semi-Truck").upgrades, [])

    def test_exact_scrap_is_enough(self):
        g = UpgradeGame(scrap=8)
        self.assertTrue(g.install_upgrade("semi_trailer"))
        self.assertEqual(g.scrap, 0)

    def test_installing_changes_the_convoy_and_takes_a_day(self):
        g = UpgradeGame()
        g.select_upgrade("semi_trailer")
        before = g.convoy_stats()
        self.assertTrue(g.install_upgrade())
        after = g.convoy_stats()
        self.assertEqual(g.scrap, 12)
        self.assertEqual(after["cargo"], before["cargo"] + 100)
        self.assertLess(after["speed"], before["speed"])
        self.assertEqual(g.owned_vehicle("Semi-Truck").sprite_type, "Semi-Truck Trailer")
        self.assertEqual(g.upgrade_problem("semi_trailer"), "Already installed.")
        self.assertEqual(g.advanced, 1)   # installing takes a day

    def test_upgrades_survive_abandon_and_recover(self):
        g = UpgradeGame()
        g.select_upgrade("armor_plating")
        g.install_upgrade()
        g.vehicles = [v for v in g.vehicles if v.vehicle_type != "Semi-Truck"]   # lost some way or other
        g.selected_vehicle_type = "Pickup Truck"
        g.select_upgrade("armor_plating")
        g.install_upgrade()
        g.vehicles.remove(g.owned_vehicle("Pickup Truck"))
        g.vehicles.append(Vehicle("Semi-Truck"))
        g.scrap = 20
        g.survivor_manager = FakeSurvivors()
        g.recover_vehicle("Pickup Truck")
        back = g.owned_vehicle("Pickup Truck")
        self.assertEqual(back.upgrades, ["armor_plating"])
        self.assertEqual(back.stats["health"], 105)
        self.assertEqual(back.health, int(105 * 0.7))             # recovered at 70% of the upgraded maximum

    def test_only_one_trailer_per_vehicle(self):
        g = UpgradeGame()
        g.selected_vehicle_type = "Pickup Truck"
        self.assertTrue(g.install_upgrade("utility_trailer"))
        self.assertEqual(trailer_for(g.owned_vehicle("Pickup Truck").upgrades), "Utility Trailer")
        self.assertIn("Uninstall the Utility Trailer first", g.upgrade_problem("flatbed_trailer"))
        self.assertFalse(g.install_upgrade("flatbed_trailer"))
        self.assertEqual(g.scrap, 13)                              # only the first trailer was paid for

    def test_a_trailer_that_does_not_fit_is_refused(self):
        g = UpgradeGame()
        g.vehicles.append(Vehicle("Motorcycle"))
        g.selected_vehicle_type = "Motorcycle"
        self.assertEqual(g.upgrade_problem("utility_trailer"), "That upgrade does not fit.")


class UninstallTests(unittest.TestCase):
    """Taking an upgrade off: free, instant, forgotten for the vehicle type, and what no longer fits is reported."""

    def installed(self, **kwargs):
        g = UpgradeGame(**kwargs)
        self.assertTrue(g.install_upgrade("semi_trailer"))        # the Semi (selected) now has the +100 cargo trailer
        return g

    def test_uninstalling_is_free_and_takes_no_time(self):
        g = self.installed()
        scrap, days = g.scrap, g.advanced
        self.assertTrue(g.uninstall_upgrade("semi_trailer"))
        self.assertEqual((g.scrap, g.advanced), (scrap, days))
        semi = g.owned_vehicle("Semi-Truck")
        self.assertEqual((semi.upgrades, semi.sprite_type), ([], "Semi-Truck"))
        self.assertEqual(semi.stats["cargo"], VEHICLE_SPECS["Semi-Truck"]["cargo"])
        self.assertEqual(g.vehicle_upgrades["Semi-Truck"], [])    # forgotten: a recovered Semi comes back bare

    def test_the_upgrade_can_be_installed_again(self):
        g = self.installed()
        g.uninstall_upgrade("semi_trailer")
        self.assertTrue(g.install_upgrade("semi_trailer"))
        self.assertEqual(g.owned_vehicle("Semi-Truck").upgrades, ["semi_trailer"])

    def test_uninstall_problems(self):
        g = UpgradeGame()
        self.assertEqual(g.uninstall_problem("semi_trailer"), "Not installed.")
        g = self.installed()
        self.assertEqual(g.uninstall_problem("semi_trailer"), "")
        g.site = OTHER_SITE
        self.assertEqual(g.uninstall_problem("semi_trailer"), g.UPGRADE_PLACE_MESSAGE)
        self.assertFalse(g.request_uninstall("semi_trailer"))
        self.assertIsNone(g.uninstall_pending)
        g.site, g.journey = RECOVERY_SITE, object()
        self.assertEqual(g.uninstall_problem("semi_trailer"), g.UPGRADE_ROAD_MESSAGE)

    def test_the_popup_remembers_what_is_pending_and_yes_removes_it(self):
        g = self.installed()
        self.assertTrue(g.request_uninstall("semi_trailer"))
        self.assertEqual(g.uninstall_pending, ("Semi-Truck", "semi_trailer"))
        self.assertEqual(g.confirmations, ["uninstall"])
        self.assertIn("Cargo Trailer", g.uninstall_text())
        self.assertTrue(g.uninstall_upgrade())                    # YES: no id needed, the pending one is used
        self.assertIsNone(g.uninstall_pending)
        self.assertEqual(g.owned_vehicle("Semi-Truck").upgrades, [])

    def test_uninstalling_something_not_installed_does_nothing(self):
        g = UpgradeGame()
        self.assertFalse(g.uninstall_upgrade("semi_trailer"))

    def test_losses_are_worked_out_in_advance(self):
        g = self.installed()
        g.survivors, g.food, g.water, g.scrap, g.fuel = 5, 40, 40, 20, 10   # seats 5, cargo 190 -> 90, fuel fits
        self.assertEqual(g.uninstall_losses("Semi-Truck", "semi_trailer"), {"survivors": 0, "supplies": 10, "fuel": 0})
        self.assertIn("10 supplies would be left behind", (g.request_uninstall("semi_trailer"), g.uninstall_text())[1])

    def test_sandbox_never_loses_supplies(self):
        g = self.installed()
        g.sandbox = True
        g.food = g.water = g.scrap = 500
        self.assertEqual(g.uninstall_losses("Semi-Truck", "semi_trailer")["supplies"], 0)


class ConvoyRulesTests(unittest.TestCase):
    """Totals, recovery places, supplies and abandoning, through the real ConvoyMixin."""

    def test_convoy_totals(self):
        g = UpgradeGame()
        stats = g.convoy_stats()
        self.assertEqual(stats["speed"], 40)                      # the slowest vehicle (the Semi)
        self.assertEqual(stats["cargo"], 40 + 50)
        self.assertEqual(stats["passengers"], 2 + 3)
        self.assertEqual(stats["fuel_capacity"], 10 + 28)
        self.assertEqual(stats["defense"], 5 + 6)
        self.assertEqual(stats["max_health"], stats["health"])
        g.vehicles = []
        self.assertEqual(g.convoy_stats()["speed"], 0)

    def test_the_humvee_adds_reinforced_protection(self):
        g = UpgradeGame()
        plain = g.total_defense()
        self.assertEqual(plain, g.convoy_stats()["defense"])
        g.vehicles.append(Vehicle("Military Humvee"))
        self.assertTrue(g.has_ability("reinforced_protection"))
        self.assertEqual(g.total_defense(), g.convoy_stats()["defense"] + REINFORCED_PROTECTION_BONUS)
        self.assertLessEqual(g.defense_reduction(), DEFENSE_REDUCTION_CAP)

    def test_recovery_places(self):
        for site in ("mixed", "repair", "military"):
            self.assertTrue(UpgradeGame(site=site).can_recover_here(), site)
        self.assertFalse(UpgradeGame(site=OTHER_SITE).can_recover_here())
        g = UpgradeGame(site=OTHER_SITE)
        g.sandbox = True
        self.assertTrue(g.can_recover_here())

    def test_military_vehicles_are_only_recovered_at_the_military_base(self):
        town = UpgradeGame(site="mixed", position=3)
        base = UpgradeGame(site="military", position=MILITARY_BASE)
        for name in vehicle_data.MILITARY_VEHICLES:
            with self.subTest(vehicle=name):
                self.assertTrue(base.can_recover_type_here(name))
                self.assertFalse(town.can_recover_type_here(name))
        self.assertTrue(town.can_recover_type_here("Fuel Tanker"))
        town.sandbox = True
        self.assertTrue(town.can_recover_type_here("Tank"))       # sandbox recovers anything anywhere

    def test_recover_vehicle_refusals(self):
        cases = (
            ("Ambulance", dict(site=OTHER_SITE), "only possible where"),
            ("Hovercraft", {}, "Unknown vehicle type"),
            ("Tank", {}, "military vehicle"),
            ("Pickup Truck", {}, "already has a Pickup Truck"),
            ("Ambulance", dict(adults=2), "No spare adult"),
            ("Fuel Tanker", dict(scrap=3), "Need 6 scrap to recover the Fuel Tanker"),
        )
        for vehicle_type, kwargs, expected in cases:
            with self.subTest(vehicle=vehicle_type, expected=expected):
                g = UpgradeGame(**kwargs)
                g.recover_vehicle(vehicle_type)
                self.assertIn(expected, g.log[-1])
                self.assertEqual(len(g.vehicles), 2)
                self.assertEqual(g.advanced, 0)

    def test_recovering_costs_scrap_and_a_day_and_leaves_the_vehicle_damaged(self):
        g = UpgradeGame()
        g.recover_vehicle("Fuel Tanker")
        tanker = g.owned_vehicle("Fuel Tanker")
        self.assertIsNotNone(tanker)
        self.assertEqual((g.scrap, g.advanced, g.vehicles_recovered), (20 - 6, 1, 1))
        self.assertEqual(tanker.health, int(VEHICLE_SPECS["Fuel Tanker"]["health"] * 0.7))
        self.assertEqual(g.selected_vehicle_type, "Fuel Tanker")

    def test_recovering_on_the_road_is_refused(self):
        g = UpgradeGame()
        g.journey = object()
        g.recover_vehicle("Fuel Tanker")
        self.assertIn("on the road", g.log[-1])
        self.assertEqual(g.scrap, 20)

    def test_listed_vehicle_types(self):
        g = UpgradeGame()
        self.assertEqual(g.listed_vehicle_types(), list(vehicle_data.STANDARD_VEHICLES))   # no bonus unlocked yet
        g.vehicles.append(Vehicle("Tank"))                         # a bonus vehicle you own is always listed
        self.assertIn("Tank", g.listed_vehicle_types())
        g.sandbox = True
        self.assertEqual(g.listed_vehicle_types(), list(VEHICLE_SPECS))

    def test_gain_stops_at_capacity_and_returns_the_rest(self):
        g = UpgradeGame()                                          # fuel 10 of 38; cargo used 10 + 10 + 20 of 90
        self.assertEqual(g.gain("fuel", 100), 100 - 28)
        self.assertEqual(g.fuel, 38)
        self.assertEqual(g.gain("food", 60), 60 - 50)
        self.assertEqual(g.cargo_used(), 90)
        self.assertEqual(g.gain("water", 5), 5)                    # full: nothing fits
        self.assertEqual(g.gain("scrap", 0), 0)

    def test_gain_cargo_shares_limited_room(self):
        g = UpgradeGame()                                          # 50 free
        left = g.gain_cargo({"food": 40, "water": 40, "scrap": 0})
        self.assertEqual(left, 30)
        self.assertEqual(g.cargo_free(), 0)
        self.assertEqual(g.food - 10, g.water - 10)                # shared evenly

    def test_trim_supplies_after_losing_capacity(self):
        g = UpgradeGame()
        g.vehicles = [Vehicle("Pickup Truck")]                     # cargo 40, fuel 10
        g.food, g.water, g.scrap, g.fuel = 30, 30, 20, 10
        g.trim_supplies()
        self.assertEqual(g.cargo_used(), 40)
        self.assertGreater(g.scrap, 0)                             # taken from the largest stocks, none wiped out
        self.assertIn("40 supplies", g.log[-1])
        g.sandbox = True
        g.food = 999
        g.trim_supplies()
        self.assertEqual(g.food, 999)                              # sandbox keeps everything

    def test_abandoning_a_vehicle(self):
        g = UpgradeGame()
        g.abandon_vehicle("Semi-Truck")
        self.assertEqual([v.vehicle_type for v in g.vehicles], ["Pickup Truck"])
        g.abandon_vehicle("Pickup Truck")
        self.assertIn("last vehicle", g.log[-1])
        self.assertEqual(len(g.vehicles), 1)
        g.abandon_vehicle("Tank")
        self.assertIn("don't own", g.log[-1])

    def test_abandoning_needs_a_second_request(self):
        g = UpgradeGame()
        g.request_abandon("Semi-Truck")
        self.assertEqual(len(g.vehicles), 2)
        g.request_abandon("Semi-Truck")
        self.assertEqual(len(g.vehicles), 1)

    def test_repair_cost_and_condition(self):
        g = UpgradeGame()
        self.assertFalse(g.needs_repair())
        g.vehicles[0].health -= 10
        self.assertTrue(g.needs_repair())
        self.assertGreaterEqual(g.repair_cost(), 1)
        self.assertEqual(g.recovery_price("Fuel Tanker"), 6)
        g.vehicles.append(Vehicle("Tow/Recovery Truck"))           # Recovery Support makes both cheaper, never below 1
        self.assertLess(g.recovery_price("Fuel Tanker"), 6)
        self.assertGreaterEqual(g.recovery_price("Scooter"), 1)

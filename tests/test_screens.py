"""Tests for buttons.py and the ui package: title, lore, background, menu, settings, difficulty, save slots, convoy,
vehicles, popups and ending screens, plus the drawing of the screens and the vehicle placement on the road."""

import itertools
import unittest
from unittest import mock

import pygame

from tests.helpers import (
    LayoutTestCase, make_game, needs_all_assets, needs_map_background, needs_vehicle_assets, surface,
)

surface()   # a hidden video mode NOW, before the game's modules load any PNG (Surface.convert needs one)

import app.buttons as buttons_module  # aliased: tests often use `buttons` as a local name
import config
import instructions_data
import layout
import map_data
import savegame
import settings_store
import textscale
import theme
import ui
import ui.convoy as convoy_module
import vehicle_data
from background_data import BACKGROUND_ORDER
from layout import SCENE_BASELINE, SCENE_LABEL_Y
from platform_web import IS_WEB
from ui.screens import _slot_lines
from ui.vehicles_screen import vehicle_table_order

SIZE = (layout.WIDTH, layout.HEIGHT)
WINDOW = pygame.Rect(0, 0, *SIZE)

# The convoy screen's buttons (the wide layout also has two disabled header buttons, ACTIONS and MANAGEMENT).
CORE_CONVOY_BUTTONS = ("SCAVENGE", "REPAIR", "TRAVEL", "MISSIONS", "SURVIVORS", "VEHICLES", "HISTORY", "MENU")

# Every screen name the game shows. Update this (and config.SCREENS_TO_VISIT) when a screen is added.
ALL_SCREENS = {"title", "lore", "background", "convoy", "map", "vehicles", "missions", "survivors", "menu",
               "difficulty", "settings", "credits", "instructions", "upgrade", "achievements", "history",
               "background_info"}

SAVE_SUMMARY = {"damaged": False, "reason": "", "day": 7, "location": "City 2", "sandbox": False, "survivors": 5,
                "vehicles": 3, "difficulty": "Normal", "saved_at": "2026-11-10 14:00"}
DAMAGED_SUMMARY = {"damaged": True, "reason": "Unreadable file."}

# (screen, drawing function) for the screens whose drawing function takes (surface, game, buttons).
SIMPLE_SCREENS = (
    ("menu", ui.draw_menu_screen), ("instructions", ui.draw_instructions_screen),
    ("settings", ui.draw_settings_screen), ("difficulty", ui.draw_difficulty_screen),
    ("missions", ui.draw_missions_screen), ("survivors", ui.draw_survivors_screen),
)


def button_at(buttons, rect):
    """The button drawn in `rect` (labels such as NORMAL are not unique on the settings screen)."""
    rect = tuple(pygame.Rect(rect))
    return next(b for b in buttons if tuple(b.rect) == rect)


def restore_text_level(start):
    for _ in range(8):
        if textscale.text_level() == start:
            return
        textscale.cycle_text_level()


def patch_saves(case, summaries=(None, None, None), problem=""):
    """Stand-ins for the savegame module, so no test reads or writes the player's real save files."""
    mocks = {}
    for name, value in (("slot_summaries", list(summaries)), ("save_problem", problem),
                        ("save_slot", (True, "Saved.")), ("load_slot", (True, "Loaded.")),
                        ("delete_slot", "Deleted.")):
        patcher = mock.patch.object(savegame, name, return_value=value)
        mocks[name] = patcher.start()
        case.addCleanup(patcher.stop)
    return mocks


class ScreenButtonTests(LayoutTestCase):
    def setUp(self):
        super().setUp()
        self.g = make_game()
        self.g.selected_vehicle_type = "School Bus"                         # owned

    def build(self, screen):
        self.g.screen = screen
        return buttons_module.make_buttons(self.g)

    def buttons(self, screen):
        return {button.label: button for button in self.build(screen)}

    def labels(self, screen):
        return [button.label for button in self.build(screen)]

    def start_run(self):
        self.g.begin_game()

    # --- title, lore, background
    def test_title_screen_buttons(self):
        self.assertEqual(self.labels("title"), ["PLAY", "LOAD GAME", "MENU"])
        self.buttons("title")["PLAY"].action()
        self.assertEqual(self.g.screen, "lore")

    def test_load_game_opens_the_save_slots(self):
        self.buttons("title")["LOAD GAME"].action()
        self.assertEqual(self.g.screen, "menu")
        self.assertEqual(self.g.menu_page, "saves")

    def test_title_menu_button_opens_the_menu_and_back_returns_to_the_title(self):
        self.buttons("title")["MENU"].action()
        self.assertEqual(self.g.screen, "menu")
        self.buttons("menu")["BACK"].action()
        self.assertEqual(self.g.screen, "title")

    def test_lore_screen_buttons(self):
        self.assertEqual(self.labels("lore"), ["BACK", "CONTINUE"])
        self.buttons("lore")["BACK"].action()
        self.assertEqual(self.g.screen, "title")

    def test_continue_first_finishes_the_typing_then_opens_the_background_screen(self):
        self.g.show_lore()
        self.assertEqual(self.g.screen, "lore")
        self.assertFalse(self.g.lore_typing_done())
        self.buttons("lore")["CONTINUE"].action()
        self.assertEqual(self.g.screen, "lore")
        self.assertTrue(self.g.lore_typing_done())
        self.buttons("lore")["CONTINUE"].action()
        self.assertEqual(self.g.screen, "background")

    def test_background_screen_offers_every_background_then_back_and_start(self):
        self.assertEqual(self.labels("background"), [name.upper() for name in BACKGROUND_ORDER] + ["BACK", "START GAME"])
        self.buttons("background")[BACKGROUND_ORDER[0].upper()].action()
        self.assertEqual((self.g.screen, self.g.started), ("background", False))   # picking a card does not start
        self.buttons("background")["BACK"].action()
        self.assertEqual(self.g.screen, "lore")
        self.buttons("background")["START GAME"].action()
        self.assertEqual((self.g.screen, self.g.started), ("convoy", True))

    # --- pause menu
    def test_menu_before_a_run(self):
        labels = self.labels("menu")
        for label in ("SETTINGS", "INSTRUCTIONS", "SAVE / LOAD", "MUTE MUSIC", "ACHIEVEMENTS", "CREDITS", "BACK"):
            self.assertIn(label, labels)
        for label in ("RESTART GAME", "TITLE SCREEN", "MENU"):
            self.assertNotIn(label, labels)
        self.assertEqual("QUIT GAME" in labels, not IS_WEB)

    def test_menu_during_a_run(self):
        self.start_run()
        labels = self.labels("menu")
        for label in ("SETTINGS", "INSTRUCTIONS", "SAVE / LOAD", "MUTE MUSIC", "RESTART GAME", "TITLE SCREEN", "BACK",
                      "MENU"):
            self.assertIn(label, labels)
        for label in ("ACHIEVEMENTS", "CREDITS"):
            self.assertNotIn(label, labels)

    def test_mute_music_button_toggles_its_label(self):
        self.buttons("menu")["MUTE MUSIC"].action()
        self.assertTrue(self.g.music_muted)
        self.assertIn("UNMUTE MUSIC", self.buttons("menu"))
        self.buttons("menu")["UNMUTE MUSIC"].action()
        self.assertFalse(self.g.music_muted)

    def test_menu_opens_the_instructions_and_back_returns_to_the_menu(self):
        self.buttons("menu")["INSTRUCTIONS"].action()
        self.assertEqual(self.g.screen, "instructions")
        buttons = self.buttons("instructions")
        self.assertEqual(list(buttons), ["PREVIOUS PAGE", "NEXT PAGE", "BACK"])
        self.assertFalse(buttons["PREVIOUS PAGE"].enabled)                   # first page
        self.assertTrue(buttons["NEXT PAGE"].enabled)
        for _ in range(instructions_data.PAGE_COUNT - 1):
            self.buttons("instructions")["NEXT PAGE"].action()
        buttons = self.buttons("instructions")
        self.assertTrue(buttons["PREVIOUS PAGE"].enabled)
        self.assertFalse(buttons["NEXT PAGE"].enabled)                       # last page
        buttons["BACK"].action()
        self.assertEqual(self.g.screen, "menu")

    def test_hud_menu_button_opens_and_closes_the_menu_from_a_run_screen(self):
        self.start_run()
        menu = self.buttons("map")["MENU"]
        self.assertTrue(menu.enabled)
        menu.action()
        self.assertEqual(self.g.screen, "menu")
        self.buttons("menu")["MENU"].action()
        self.assertNotEqual(self.g.screen, "menu")

    def test_convoy_menu_button_opens_the_menu_and_back_returns_to_the_convoy(self):
        self.start_run()
        self.buttons("convoy")["MENU"].action()
        self.assertEqual(self.g.screen, "menu")
        self.buttons("menu")["BACK"].action()
        self.assertEqual(self.g.screen, "convoy")

    # --- settings and difficulty
    def test_settings_opens_from_the_menu_and_its_difficulty_button_opens_the_difficulty_screen(self):
        self.buttons("menu")["SETTINGS"].action()
        self.assertEqual(self.g.screen, "settings")
        self.g.request_difficulty("Hard")
        buttons = self.buttons("settings")
        self.assertIn("HARD", buttons)                                       # the button shows the current level
        buttons["HARD"].action()
        self.assertEqual(self.g.screen, "difficulty")

    def test_text_size_button_cycles_the_size_and_remembers_it(self):
        start = textscale.text_level()
        self.addCleanup(restore_text_level, start)
        with mock.patch.object(settings_store, "set_text_level") as remember:
            button_at(self.build("settings"), layout.settings_layout(*SIZE)["textsize"]).action()
        self.assertNotEqual(textscale.text_level(), start)
        remember.assert_called_once_with(textscale.text_level())

    def test_accessibility_buttons_toggle_their_setting(self):
        for key in ("contrast", "colorblind"):
            with self.subTest(button=key), mock.patch.object(settings_store, "toggle") as toggle:
                button_at(self.build("settings"), layout.settings_layout(*SIZE)[key]).action()
                toggle.assert_called_once_with("high_contrast" if key == "contrast" else "colorblind")

    def test_difficulty_buttons_change_the_difficulty_before_a_run(self):
        buttons = self.buttons("difficulty")
        for label in ("Easy", "Normal", "Hard", "SANDBOX: OFF", "BACK"):
            self.assertIn(label, buttons)
        buttons["Hard"].action()
        self.assertEqual(self.g.difficulty, "Hard")

    def test_changing_the_difficulty_during_a_run_asks_first(self):
        g = self.g
        self.start_run()
        g.day = 5
        self.buttons("difficulty")["Hard"].action()
        self.assertIsNotNone(g.confirm_popup)
        self.assertEqual(g.difficulty, "Normal")
        self.assertEqual([b.label for b in buttons_module.make_confirm_buttons(g, SIZE)], ["YES", "NO"])
        buttons_module.make_confirm_buttons(g, SIZE)[1].action()             # NO
        self.assertIsNone(g.confirm_popup)
        self.assertEqual((g.difficulty, g.day), ("Normal", 5))
        self.buttons("difficulty")["Hard"].action()
        buttons_module.make_confirm_buttons(g, SIZE)[0].action()             # YES: the run restarts
        self.assertEqual((g.difficulty, g.day), ("Hard", 1))

    def test_sandbox_button_toggles_sandbox_mode(self):
        self.assertIn("SANDBOX: OFF", self.buttons("difficulty"))
        self.buttons("difficulty")["SANDBOX: OFF"].action()
        self.assertTrue(self.g.sandbox)
        self.assertIn("SANDBOX: ON", self.buttons("difficulty"))

    # --- save slots (savegame is replaced: nothing touches the real save files)
    def test_save_page_has_save_load_and_delete_for_each_slot(self):
        patch_saves(self)
        buttons_module.open_saves(self.g)
        self.assertEqual(self.labels("menu"), ["SAVE", "LOAD", "DELETE"] * 3 + ["BACK"])

    def test_empty_slots_can_only_be_saved_to(self):
        patch_saves(self)
        buttons_module.open_saves(self.g)
        save, load, delete = self.build("menu")[:3]
        self.assertTrue(save.enabled)
        self.assertFalse(load.enabled)
        self.assertFalse(delete.enabled)

    def test_saving_to_an_empty_slot_happens_at_once(self):
        mocks = patch_saves(self)
        buttons_module.open_saves(self.g)
        self.build("menu")[0].action()
        mocks["save_slot"].assert_called_once_with(self.g, 0)
        self.assertEqual(self.g.save_message, "Saved.")
        self.assertIsNone(self.g.save_pending)

    def test_overwriting_a_save_needs_a_second_press(self):
        mocks = patch_saves(self, (SAVE_SUMMARY, None, None))
        buttons_module.open_saves(self.g)
        self.build("menu")[0].action()
        mocks["save_slot"].assert_not_called()
        self.assertEqual(self.g.save_pending, ("save", 0))
        self.assertEqual(self.build("menu")[0].label, "CONFIRM")
        self.build("menu")[0].action()
        mocks["save_slot"].assert_called_once_with(self.g, 0)

    def test_pressing_another_slot_button_cancels_the_pending_question(self):
        mocks = patch_saves(self, (SAVE_SUMMARY, None, None))
        buttons_module.open_saves(self.g)
        self.build("menu")[0].action()                                       # SAVE asks
        self.build("menu")[2].action()                                       # DELETE replaces the question
        self.assertEqual(self.g.save_pending, ("delete", 0))
        mocks["save_slot"].assert_not_called()
        mocks["delete_slot"].assert_not_called()
        self.build("menu")[2].action()
        mocks["delete_slot"].assert_called_once_with(0)

    def test_loading_replaces_a_run_in_progress_only_after_asking(self):
        mocks = patch_saves(self, (SAVE_SUMMARY, None, None))
        buttons_module.open_saves(self.g)
        self.build("menu")[1].action()                                       # no run yet: loads at once
        mocks["load_slot"].assert_called_once_with(self.g, 0)
        mocks["load_slot"].reset_mock()
        self.start_run()
        buttons_module.open_saves(self.g)
        self.build("menu")[1].action()
        mocks["load_slot"].assert_not_called()
        self.assertEqual(self.g.save_pending, ("load", 0))
        self.build("menu")[1].action()
        mocks["load_slot"].assert_called_once_with(self.g, 0)

    def test_a_damaged_slot_cannot_be_loaded_but_can_be_deleted(self):
        patch_saves(self, (DAMAGED_SUMMARY, None, None))
        buttons_module.open_saves(self.g)
        _save, load, delete = self.build("menu")[:3]
        self.assertFalse(load.enabled)
        self.assertTrue(delete.enabled)

    def test_save_page_back_returns_to_the_menu_buttons(self):
        patch_saves(self)
        buttons_module.open_saves(self.g)
        self.build("menu")[-1].action()
        self.assertEqual(self.g.menu_page, "main")

    def test_save_slot_texts(self):
        self.assertEqual(_slot_lines(1, None, None)[0], "SLOT 1: EMPTY")
        title, _colour, detail, _detail_colour = _slot_lines(2, SAVE_SUMMARY, None)
        self.assertTrue(title.startswith("SLOT 2: DAY 7 - City 2"))
        self.assertIn("5 survivors, 3 vehicles, Normal", detail)
        self.assertNotIn("sandbox", detail)
        self.assertIn(", sandbox", _slot_lines(2, dict(SAVE_SUMMARY, sandbox=True), None)[2])
        title, _colour, detail, _detail_colour = _slot_lines(3, DAMAGED_SUMMARY, None)
        self.assertIn("CANNOT BE LOADED", title)
        self.assertEqual(detail, "Unreadable file.")

    def test_a_pending_question_replaces_the_detail_of_its_slot_only(self):
        detail, colour = _slot_lines(2, SAVE_SUMMARY, ("delete", 1))[2:]
        self.assertEqual(detail, "Delete this save for good? Press CONFIRM.")
        self.assertEqual(colour, theme.YELLOW)
        self.assertNotIn("CONFIRM", _slot_lines(1, SAVE_SUMMARY, ("delete", 1))[2])

    # --- convoy screen
    def test_convoy_screen_has_its_core_buttons(self):
        labels = self.labels("convoy")
        for label in CORE_CONVOY_BUTTONS:
            self.assertIn(label, labels)

    def test_repair_button_follows_damage_and_scrap(self):
        self.assertFalse(self.buttons("convoy")["REPAIR"].enabled)          # nothing to repair
        self.g.vehicles[0].health = 1
        self.g.scrap = config.REPAIR_SCRAP_COST
        self.assertTrue(self.buttons("convoy")["REPAIR"].enabled)
        self.g.scrap = 0
        self.assertFalse(self.buttons("convoy")["REPAIR"].enabled)          # cannot pay

    def test_scavenging_at_a_one_site_stop_searches_at_once(self):
        self.buttons("convoy")["SCAVENGE"].action()                          # the start is the Open Highway: one site
        self.assertEqual(self.g.day, 2)
        self.assertFalse(self.g.site_picker)

    def test_scavenging_at_a_stop_with_several_sites_opens_the_site_popup(self):
        g = self.g
        g.position = 2                                                      # City 2: Supermarket, Hospital, Pharmacy
        sites = g.current_sites()
        self.assertGreater(len(sites), 1)
        self.assertTrue(self.buttons("convoy")["SCAVENGE"].enabled)
        self.buttons("convoy")["SCAVENGE"].action()
        self.assertTrue(g.site_picker)
        self.assertEqual(g.day, 1)                                           # nothing searched yet
        expected = [f"{i + 1}. {map_data.SITES[site]['name']}" for i, site in enumerate(sites)] + ["SCAVENGE", "CANCEL"]
        self.assertEqual([b.label for b in buttons_module.make_site_buttons(g, SIZE)], expected)

    def test_site_popup_selects_a_site_then_scavenges_it(self):
        g = self.g
        g.position = 2
        self.buttons("convoy")["SCAVENGE"].action()
        buttons_module.make_site_buttons(g, SIZE)[1].action()                # "2. ..." only selects
        self.assertEqual(g.selected_site, 1)
        self.assertTrue(g.site_picker)
        buttons_module.make_site_buttons(g, SIZE)[-2].action()               # SCAVENGE
        self.assertEqual(g.day, 2)
        self.assertFalse(g.site_picker)

    def test_site_popup_cancel_closes_it_without_a_search(self):
        g = self.g
        g.position = 2
        self.buttons("convoy")["SCAVENGE"].action()
        buttons_module.make_site_buttons(g, SIZE)[-1].action()               # CANCEL
        self.assertFalse(g.site_picker)
        self.assertEqual(g.day, 1)
        self.assertEqual(buttons_module.make_site_buttons(g, SIZE), [])

    def test_no_sites_means_nothing_to_scavenge(self):
        self.g.position = map_data.PACIFIC                                   # the Pacific coast
        self.assertFalse(self.buttons("convoy")["SCAVENGE"].enabled)

    def test_convoy_buttons_do_their_job(self):
        self.buttons("convoy")["SCAVENGE"].action()
        self.assertEqual(self.g.day, 2)
        self.buttons("convoy")["TRAVEL"].action()
        self.assertEqual(self.g.screen, "map")
        self.buttons("map")["BACK"].action()
        self.assertEqual(self.g.screen, "convoy")

    def test_convoy_navigation_buttons_open_their_screens(self):
        for label, screen in (("MISSIONS", "missions"), ("SURVIVORS", "survivors"), ("VEHICLES", "vehicles"),
                              ("HISTORY", "history")):
            with self.subTest(button=label):
                self.buttons("convoy")[label].action()
                self.assertEqual(self.g.screen, screen)

    def test_buttons_are_disabled_after_the_game_ends(self):
        self.g.status = "lost"
        for button in self.buttons("convoy").values():
            self.assertFalse(button.enabled, button.label)

    def test_convoy_screen_buttons_stay_inside_the_window_without_overlapping(self):
        for width, height in ((layout.WIDTH, layout.HEIGHT), (1280, 720), (1600, 900), (1920, 1080)):
            with self.subTest(window=(width, height)):
                buttons = buttons_module.make_buttons(self.g, layout.calculate_layout(width, height))
                window = pygame.Rect(0, 0, width, height)
                for first, second in itertools.combinations(buttons, 2):
                    self.assertFalse(first.rect.colliderect(second.rect), f"{first.label} overlaps {second.label}")
                for button in buttons:
                    self.assertTrue(window.contains(button.rect), button.label)

    def test_a_long_convoy_gets_scroll_arrows(self):
        g = self.g
        g.vehicles = list(g.vehicles) * 6
        buttons = self.buttons("convoy")
        self.assertIn("<", buttons)
        self.assertIn(">", buttons)
        self.assertFalse(buttons["<"].enabled)                               # at the start
        self.assertTrue(buttons[">"].enabled)
        buttons[">"].action()
        self.assertGreater(g.convoy_scroll, 0)
        self.assertTrue(self.buttons("convoy")["<"].enabled)

    # --- map, vehicles, missions, survivors, history
    def test_travel_button(self):
        self.assertTrue(self.buttons("map")["TRAVEL"].enabled)               # a stop is selected and fuel is available
        self.g.selected = self.g.position
        self.assertFalse(self.buttons("map")["TRAVEL"].enabled)              # already there
        self.g.selected = 1
        self.g.fuel = 0
        self.assertFalse(self.buttons("map")["TRAVEL"].enabled)              # no fuel

    def test_vehicle_screen_buttons(self):
        g = self.g
        g.selected_vehicle_type = "Semi-Truck"                               # not owned
        buttons = self.buttons("vehicles")
        self.assertFalse(buttons["ABANDON VEHICLE"].enabled)
        self.assertFalse(buttons["RECOVER VEHICLE"].enabled)                 # not at a recovery site
        g.position, g.current_location = 3, "City 3"
        g.scrap = 10
        self.assertTrue(self.buttons("vehicles")["RECOVER VEHICLE"].enabled)
        g.selected_vehicle_type = "School Bus"                               # owned
        self.assertTrue(self.buttons("vehicles")["ABANDON VEHICLE"].enabled)
        g.request_abandon("School Bus")
        self.assertIn("CONFIRM ABANDON", self.buttons("vehicles"))

    def test_owned_vehicles_offer_upgrades_and_the_others_offer_recovery(self):
        g = self.g
        g.selected_vehicle_type = "School Bus"                               # owned
        buttons = self.buttons("vehicles")
        self.assertIn("UPGRADE VEHICLE", buttons)
        self.assertNotIn("RECOVER VEHICLE", buttons)
        g.selected_vehicle_type = "Semi-Truck"                               # not owned
        buttons = self.buttons("vehicles")
        self.assertIn("RECOVER VEHICLE", buttons)
        self.assertNotIn("UPGRADE VEHICLE", buttons)

    def test_recover_all_exists_only_in_sandbox_mode(self):
        self.assertNotIn("RECOVER ALL", self.buttons("vehicles"))
        self.g.sandbox = True
        self.assertIn("RECOVER ALL", self.buttons("vehicles"))

    def test_upgrade_screen_back_returns_to_the_vehicles(self):
        labels = self.labels("upgrade")
        self.assertTrue("INSTALL UPGRADE" in labels or "UNINSTALL UPGRADE" in labels)
        self.buttons("upgrade")["BACK"].action()
        self.assertEqual(self.g.screen, "vehicles")

    def test_mission_tabs_switch_the_filter(self):
        buttons = self.buttons("missions")
        buttons["COMPLETED"].action()
        self.assertEqual((self.g.mission_filter, self.g.mission_page), ("Completed", 0))
        self.buttons("missions")["OPEN"].action()
        self.assertEqual(self.g.mission_filter, "Active")

    def test_history_screen_buttons(self):
        self.buttons("convoy")["HISTORY"].action()
        self.assertEqual(self.labels("history"), ["NEWER", "OLDER", "BACK"])
        self.assertFalse(self.buttons("history")["NEWER"].enabled)           # already at the newest
        self.buttons("history")["BACK"].action()
        self.assertEqual(self.g.screen, "convoy")

    def test_achievements_and_credits_come_back_to_the_menu(self):
        for label, screen in (("ACHIEVEMENTS", "achievements"), ("CREDITS", "credits")):
            with self.subTest(screen=screen):
                self.buttons("menu")[label].action()
                self.assertEqual(self.g.screen, screen)
                self.buttons(screen)["BACK"].action()
                self.assertEqual(self.g.screen, "menu")

    def test_back_buttons_lead_to_the_screen_before(self):
        for screen, target in (("instructions", "menu"), ("map", "convoy"), ("vehicles", "convoy"),
                               ("missions", "convoy"), ("survivors", "convoy"), ("settings", "menu"),
                               ("difficulty", "settings")):
            with self.subTest(screen=screen):
                self.buttons(screen)["BACK"].action()
                self.assertEqual(self.g.screen, target)

    # --- every screen
    def test_the_game_shows_exactly_the_screens_listed_for_field_study(self):
        self.assertEqual(set(config.SCREENS_TO_VISIT), ALL_SCREENS)

    def test_every_screen_has_a_way_back(self):
        self.start_run()
        for screen in sorted(ALL_SCREENS - {"title", "convoy"}):
            with self.subTest(screen=screen):
                self.assertIn("BACK", self.labels(screen))

    def test_buttons_of_every_screen_stay_inside_the_window(self):
        self.start_run()
        for screen in sorted(ALL_SCREENS):
            with self.subTest(screen=screen):
                for button in self.build(screen):
                    self.assertTrue(WINDOW.contains(button.rect), button.label)

    def test_buttons_of_every_screen_do_not_overlap(self):
        self.start_run()
        for screen in sorted(ALL_SCREENS - {"convoy", "credits"}):       # convoy: own test; credits: links sit on text
            with self.subTest(screen=screen):
                for first, second in itertools.combinations(self.build(screen), 2):
                    self.assertFalse(first.rect.colliderect(second.rect), f"{first.label} overlaps {second.label}")

    # --- popups
    def test_confirm_popup_has_yes_and_no_only_while_a_question_is_pending(self):
        g = self.g
        self.assertEqual(buttons_module.make_confirm_buttons(g, SIZE), [])
        self.start_run()
        g.ask_confirm("title")
        buttons = buttons_module.make_confirm_buttons(g, SIZE)
        self.assertEqual([b.label for b in buttons], ["YES", "NO"])
        for button in buttons:
            self.assertTrue(WINDOW.contains(button.rect), button.label)
        self.assertFalse(buttons[0].rect.colliderect(buttons[1].rect))
        buttons[1].action()                                                  # NO
        self.assertIsNone(g.confirm_popup)
        self.assertEqual(g.screen, "convoy")
        g.ask_confirm("title")
        buttons_module.make_confirm_buttons(g, SIZE)[0].action()             # YES
        self.assertEqual((g.screen, g.started), ("title", False))

    def test_confirmed_restart_starts_a_new_run(self):
        g = self.g
        self.start_run()
        g.day = 9
        g.ask_confirm("restart")
        buttons_module.make_confirm_buttons(g, SIZE)[0].action()
        # A confirmed RESTART GAME starts a fresh run on the lore screen (Game.restart_to_lore).
        self.assertEqual((g.screen, g.status, g.day), ("lore", "playing", 1))

    # --- end screen
    def test_end_buttons_exist_only_after_the_run_ends(self):
        g = self.g
        self.assertEqual(buttons_module.make_end_buttons(g, SIZE), [])
        g.status = "lost"
        buttons = {b.label: b for b in buttons_module.make_end_buttons(g, SIZE)}
        self.assertEqual(list(buttons), ["PLAY AGAIN", "HISTORY", "TITLE SCREEN"])
        for button in buttons.values():
            self.assertTrue(WINDOW.contains(button.rect), button.label)
            self.assertTrue(button.enabled, button.label)
        for first, second in itertools.combinations(buttons.values(), 2):
            self.assertFalse(first.rect.colliderect(second.rect), f"{first.label} overlaps {second.label}")

    def test_end_buttons_restart_or_return_to_the_title(self):
        g = self.g
        g.begin_game()
        g.day, g.status = 9, "lost"
        {b.label: b for b in buttons_module.make_end_buttons(g, SIZE)}["PLAY AGAIN"].action()
        self.assertEqual((g.screen, g.status, g.day), ("convoy", "playing", 1))
        g.status = "won"
        {b.label: b for b in buttons_module.make_end_buttons(g, SIZE)}["TITLE SCREEN"].action()
        self.assertEqual((g.screen, g.started, g.status), ("title", False, "playing"))

    def test_end_history_button_opens_the_history(self):
        g = self.g
        g.begin_game()
        g.status = "lost"
        {b.label: b for b in buttons_module.make_end_buttons(g, SIZE)}["HISTORY"].action()
        self.assertEqual(g.screen, "history")

    def test_end_stats_summarise_the_run(self):
        g = self.g
        g.day, g.survivors, g.km_traveled = 12, 5, 640
        g.visited.update({1, 2, 3})
        g.vehicles.pop()
        rows = {label: value for label, value, _colour in ui.end_stats(g)}
        self.assertEqual(rows["Days survived"], 12)
        self.assertEqual(rows["Survivors left"], 5)
        self.assertEqual(rows["Stops visited"], f"3 of {len(map_data.NODES) - 1}")
        self.assertEqual(rows["Vehicles lost"], 1)
        self.assertEqual(rows["Distance travelled"], "640 km")
        self.assertEqual(rows["Difficulty"], "Normal")

    def test_end_stats_count_losses_to_hunger_thirst_and_injuries(self):
        self.g.condition_losses = {"hunger": 2, "thirst": 1, "injury": 3}
        rows = {label: value for label, value, _colour in ui.end_stats(self.g)}
        self.assertEqual(rows["Lost to hunger / thirst"], 3)
        self.assertEqual(rows["Lost to injuries"], 3)

    def test_end_stats_mention_sandbox_mode(self):
        self.g.sandbox = True
        rows = {label: value for label, value, _colour in ui.end_stats(self.g)}
        self.assertEqual(rows["Difficulty"], "Normal + sandbox")


class ScreenDrawingTests(LayoutTestCase):
    def setUp(self):
        super().setUp()
        self.g = make_game()

    def draw_screen(self, screen, drawer):
        self.g.screen = screen
        drawer(surface(), self.g, buttons_module.make_buttons(self.g))

    def test_hud_menu_and_instructions_screens_draw(self):
        g = self.g
        ui.draw_hud(surface(), g)
        g.screen = "menu"
        ui.draw_menu_screen(surface(), g, buttons_module.make_buttons(g))
        g.screen = "instructions"
        for page in range(instructions_data.PAGE_COUNT):
            g.instructions_page = page
            ui.draw_instructions_screen(surface(), g, buttons_module.make_buttons(g))

    def test_settings_difficulty_missions_and_survivors_screens_draw(self):
        for screen, drawer in SIMPLE_SCREENS:
            with self.subTest(screen=screen):
                self.draw_screen(screen, drawer)

    def test_screens_draw_in_a_run_with_the_hud_menu_button(self):
        self.g.begin_game()
        for screen, drawer in SIMPLE_SCREENS:
            with self.subTest(screen=screen):
                self.draw_screen(screen, drawer)

    def test_screens_draw_with_the_accessibility_palettes_on(self):
        saved = dict(theme.ACCESS)
        self.addCleanup(theme.set_accessibility, high_contrast=saved["high_contrast"], colorblind=saved["colorblind"],
                        reduce_motion=saved["reduce_motion"])
        for high_contrast, colorblind in ((True, False), (False, True), (True, True)):
            theme.set_accessibility(high_contrast, colorblind)
            ui.draw_hud(surface(), self.g)
            for screen, drawer in SIMPLE_SCREENS:
                with self.subTest(screen=screen, high_contrast=high_contrast, colorblind=colorblind):
                    self.draw_screen(screen, drawer)

    def test_screens_draw_at_every_text_size(self):
        self.addCleanup(restore_text_level, textscale.text_level())
        for _ in range(4):
            textscale.cycle_text_level()
            level = textscale.text_level()
            with self.subTest(text_size=level):
                ui.draw_hud(surface(), self.g)
                for screen, drawer in SIMPLE_SCREENS:
                    self.draw_screen(screen, drawer)

    def test_save_page_draws_every_kind_of_slot_and_question(self):
        patch_saves(self, (SAVE_SUMMARY, DAMAGED_SUMMARY, None))
        buttons_module.open_saves(self.g)
        for pending in (None, ("save", 0), ("load", 0), ("delete", 1)):
            self.g.save_pending = pending
            self.g.save_message = "Saved." if pending is None else ""
            self.draw_screen("menu", ui.draw_menu_screen)

    @needs_map_background
    def test_map_screen_draws_with_every_stop_selected(self):
        for stop in range(len(map_data.NODES)):
            self.g.selected = stop
            with self.subTest(stop=stop):
                self.draw_screen("map", ui.draw_map_screen)

    # The next screens' drawing functions are assumed to take (surface, game, buttons), like their siblings above.
    def test_history_credits_and_background_screens_draw(self):
        for screen, drawer in (("history", ui.draw_history_screen), ("credits", ui.draw_credits_screen),
                               ("background", ui.draw_background_screen)):
            with self.subTest(screen=screen):
                self.draw_screen(screen, drawer)

    def test_popups_draw(self):
        g = self.g
        g.begin_game()
        g.ask_confirm("title")
        ui.draw_confirm_popup(surface(), g, buttons_module.make_confirm_buttons(g, SIZE))
        g.confirm_popup = None
        g.position = 2
        g.start_scavenge()
        ui.draw_site_popup(surface(), g, buttons_module.make_site_buttons(g, SIZE))

    def test_hud_draws_with_an_empty_convoy(self):
        self.g.vehicles = []
        ui.draw_hud(surface(), self.g)

    def test_logo_draws(self):
        for radius in (20, 38, 80):
            ui.draw_logo(surface(), 200, 200, radius)

    def test_end_screen_draws_for_a_win_and_every_kind_of_loss(self):
        g = self.g
        g.say("The run ends.")                                               # the popup falls back to the newest log line
        g.vehicles_recovered = 1
        g.visited.update({1, 2, 3})
        for status, reason in (("won", "You reached the Pacific Coast. The survivors escape by ship!"),
                               ("lost", "The horde caught the convoy."), ("lost", "")):
            g.status, g.end_reason = status, reason
            ui.draw_end_overlay(surface(), g, buttons_module.make_end_buttons(g, SIZE))
        g.status = "playing"
        ui.draw_end_overlay(surface(), g, [])                                # nothing drawn while playing

    def test_event_log_keeps_four_messages_newest_first(self):
        g = self.g
        for number in range(10):
            g.say(f"message {number}")
        self.assertEqual(g.log, ["message 9", "message 8", "message 7", "message 6"])
        ui.draw_events(surface(), g)

    @needs_all_assets
    def test_title_screen_draws(self):
        self.draw_screen("title", ui.draw_title_screen)

    @needs_all_assets
    def test_lore_screen_draws(self):
        self.g.show_lore()                                                   # starts the typing the screen reads
        ui.draw_lore_screen(surface(), self.g, buttons_module.make_buttons(self.g))

    @needs_vehicle_assets
    def test_vehicle_screen_draws_for_every_listed_vehicle(self):
        for name in vehicle_table_order(self.g):
            with self.subTest(vehicle=name):
                self.g.selected_vehicle_type = name
                self.draw_screen("vehicles", ui.draw_vehicles_screen)

    @needs_vehicle_assets
    def test_vehicle_screen_draws_every_vehicle_in_sandbox_mode(self):
        self.g.sandbox = True                                                # sandbox lists the bonus vehicles too
        for name in vehicle_table_order(self.g):
            with self.subTest(vehicle=name):
                self.g.selected_vehicle_type = name
                self.draw_screen("vehicles", ui.draw_vehicles_screen)

    @needs_all_assets
    def test_convoy_screen_draws_in_every_horde_state(self):
        for gap in (500, 120, 40, 0):
            self.g.horde = gap
            ui.draw_scene(surface(), self.g)
            ui.draw_lower(surface(), self.g, buttons_module.make_buttons(self.g))

    @needs_all_assets
    def test_convoy_screen_draws_at_other_window_sizes(self):
        for width, height in ((1280, 720), (1920, 1080)):
            with self.subTest(window=(width, height)):
                canvas = pygame.Surface((width, height))
                ui.draw_scene(canvas, self.g)
                ui.draw_lower(canvas, self.g, buttons_module.make_buttons(self.g, layout.calculate_layout(width, height)))

    @needs_all_assets
    def test_a_long_convoy_draws_scrolled_and_with_colour_blind_labels(self):
        g = self.g
        g.vehicles = list(g.vehicles) * 6
        saved = dict(theme.ACCESS)
        self.addCleanup(theme.set_accessibility, high_contrast=saved["high_contrast"], colorblind=saved["colorblind"],
                        reduce_motion=saved["reduce_motion"])
        for colorblind in (False, True):
            theme.set_accessibility(colorblind=colorblind)
            for scroll in (0, 10 ** 6):
                g.convoy_scroll = scroll
                ui.draw_scene(surface(), g)

    @needs_all_assets
    def test_every_scenery_draws(self):
        scene = pygame.Rect(18, 125, layout.WIDTH - 36, 270)
        for name, info in convoy_module.BACKGROUNDS.items():
            try:
                open(info["path"], "rb").close()
            except OSError:
                continue                                                     # that picture is not in assets/
            with self.subTest(scenery=name):
                for scroll in (True, False):
                    convoy_module.draw_scene_background(surface(), scene, scroll=scroll, scenery=name)
                convoy_module.draw_background_zombies(surface(), self.g, scene, limit=8, scenery=name)


class ConvoyDrawingTests(unittest.TestCase):
    RED = (255, 0, 0)

    @staticmethod
    def lowest_red_row(canvas, x):
        for y in range(canvas.get_height() - 1, -1, -1):
            if tuple(canvas.get_at((x, y)))[:3] == ConvoyDrawingTests.RED:
                return y
        return None

    def test_vehicles_rest_on_the_road_whatever_their_image_height(self):
        """Different image heights must share one bottom edge, above the name label."""
        heights = {"Pickup Truck": 50, "Passenger Van": 60, "School Bus": 80}
        sprites = {}
        for name, height in heights.items():
            sprite = pygame.Surface((100, height))
            sprite.fill(self.RED)
            sprites[name] = sprite
        requested = []

        def fake_rig_sprite(look, trailer=None, coarse=False):
            requested.append(look)
            return sprites[look]

        def fake_reference_height(look, coarse=False):
            return 50 if coarse else 100       # a fixed size: the convoy is drawn at 1x and fits the scene

        ui._SCALED_CACHE.clear()
        self.addCleanup(ui._SCALED_CACHE.clear)
        canvas = surface()
        canvas.fill((0, 0, 0))
        scene = pygame.Rect(18, 125, layout.WIDTH - 36, 270)
        # The convoy takes its pictures from get_rig_sprite (the vehicle plus its trailer); the bounce is switched off
        # because vehicles bounce out of step, and the sharp PNG shrink is switched off so the red test sprites are used.
        with mock.patch.multiple(convoy_module, get_rig_sprite=fake_rig_sprite,
                                 reference_sprite_height=fake_reference_height,
                                 _sharp_vehicle=mock.Mock(return_value=None),
                                 vehicle_bounce=mock.Mock(return_value=0)):
            ui.draw_convoy_vehicles(canvas, make_game(), scene)

        self.assertEqual(set(requested), set(heights), "a vehicle was not drawn")
        bottoms = {self.lowest_red_row(canvas, x) for x in range(canvas.get_width())} - {None}
        self.assertEqual(len(bottoms), 1, f"vehicles have different bottom edges: {sorted(bottoms)}")
        bottom = bottoms.pop()
        self.assertGreaterEqual(bottom, scene.y + int(SCENE_BASELINE * scene.h) - 12, "vehicles float too high above the road")
        self.assertLess(bottom, scene.y + int(SCENE_LABEL_Y * scene.h), "vehicles overlap the label row")

    def test_no_vehicles_draws_nothing(self):
        game = make_game()
        game.vehicles = []
        ui.draw_convoy_vehicles(surface(), game, pygame.Rect(18, 125, layout.WIDTH - 36, 270))

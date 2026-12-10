"""Tests for YOUR BACKGROUND (version 2.39): the HUD's background icon button, the read-only background screen and the
rules for opening / closing it. Headless: no window is opened. Run: python -m tests.test_background_info (from the game folder)"""
import unittest

from game.navigation import NavigationMixin
from layout import calculate_layout, hud_layout, rect_inside, rects_overlap
from layout.backgrounds import background_info_layout

SIZES = [(640, 480), (800, 600), (1000, 680), (1280, 720), (1600, 900), (1920, 1080), (2560, 1440)]


class _Events:
    active = False
    result = None


class _Run(NavigationMixin):
    """Just enough of Game for the navigation rules."""
    started = True
    status = "playing"
    site_picker = False
    abandon_confirm = menu_confirm = uninstall_pending = None
    quit_confirm = quit_armed = False
    mission_manager = None

    def __init__(self, screen="convoy"):
        self.event_manager = _Events()
        self._screen = screen


class HudIconLayoutTests(unittest.TestCase):
    def test_icon_never_overlaps_anything_and_stays_in_the_hud(self):
        for size in SIZES:
            layout = calculate_layout(*size)
            parts = hud_layout(layout)
            icon = parts["background"]
            self.assertEqual(parts["background"] is None, parts["background_mode"] is None, size)
            if icon is None:
                continue
            self.assertEqual(icon[2], icon[3], f"{size}: the icon is a square")
            self.assertFalse(rects_overlap(icon, tuple(layout["menu"])), f"{size}: icon overlaps MENU")
            self.assertTrue(rect_inside(icon, tuple(int(round(v)) for v in layout["hud"])), f"{size}: icon outside the HUD")
            for name, rect in parts["leaves"]:
                if name != "hud_background":
                    self.assertFalse(rects_overlap(icon, rect), f"{size}: icon overlaps {name}")

    def test_left_icon_sits_between_the_title_block_and_the_cells(self):
        for size in SIZES:
            layout = calculate_layout(*size)
            parts = hud_layout(layout)
            icon = parts["background"]
            if parts["background_mode"] == "left":
                identity = parts["identity"]
                first_cell = min(parts["cells"][n]["rect"][0] for n in parts["cells"])
                self.assertGreaterEqual(icon[0], identity[0] + identity[2], f"{size}: icon over the title block")
                self.assertLessEqual(icon[0] + icon[2], first_cell, f"{size}: icon over the stat cells")
                widths = {parts["cells"][n]["rect"][2] for n in ("fuel", "convoy", "horde")}
                self.assertLessEqual(max(widths) - min(widths), 1, f"{size}: the bars keep one length")
            elif parts["background_mode"] == "under":
                self.assertGreaterEqual(icon[1], layout["menu"][1] + layout["menu"][3], size)


class BackgroundInfoLayoutTests(unittest.TestCase):
    def test_pieces_fit_and_do_not_overlap(self):
        for size in SIZES:
            g = background_info_layout(*size)
            for name, rect in g["leaves"]:
                self.assertTrue(rect_inside(rect, (0, 0) + tuple(size)), f"{size}: {name} outside the window")
            for i, (a, ra) in enumerate(g["leaves"]):
                for b, rb in g["leaves"][i + 1:]:
                    self.assertFalse(rects_overlap(ra, rb), f"{size}: {a} overlaps {b}")
            for name, child, parent in g["inside"]:
                self.assertTrue(rect_inside(child, parent), f"{size}: {name} outside its parent")


class OpenCloseTests(unittest.TestCase):
    def test_opens_from_a_run_screen_and_returns_there(self):
        for start in ("convoy", "map", "vehicles", "missions", "survivors", "history"):
            game = _Run(start)
            game.open_background_info()
            self.assertEqual(game.screen, "background_info", start)
            game.close_background_info()
            self.assertEqual(game.screen, start)

    def test_toggle_closes_it_again(self):
        game = _Run("map")
        game.toggle_background_info()
        game.toggle_background_info()
        self.assertEqual(game.screen, "map")

    def test_not_over_a_popup_not_before_a_run_not_after_it_ended(self):
        for change in (lambda g: setattr(g.event_manager, "active", True), lambda g: setattr(g, "site_picker", True),
                       lambda g: setattr(g, "started", False), lambda g: setattr(g, "status", "game over")):
            game = _Run("convoy")
            change(game)
            game.open_background_info()
            self.assertEqual(game.screen, "convoy")
        for screen in ("title", "lore", "background", "menu", "settings"):   # the selection screen is another screen
            game = _Run(screen)
            game.open_background_info()
            self.assertEqual(game.screen, screen)

    def test_the_pause_menu_returns_to_it(self):
        game = _Run("convoy")
        game.update_music = lambda: None
        game.open_background_info()
        game.open_menu()
        game.close_menu()
        self.assertEqual(game.screen, "background_info")


if __name__ == "__main__":
    unittest.main()

"""Tests for the small helpers of THE LAST CONVOY: config, theme, widgets (text fitting, bars, Button), layout's zombie
slots, pixel_art and the convoy scene maths. They need no game state and no assets."""

import os
import re
import unittest
from unittest import mock

import pygame

from tests.helpers import GAME_DIR, surface

surface()   # a hidden video mode NOW, before the ui modules below load any PNG (Surface.convert needs one)

import config
import layout
import map_data
import theme
import widgets
import ui.convoy as convoy_module
from ui import pixel_art


class FakeFont:
    """A fixed-width font: every character is `char_w` wide and every line `line_h` tall."""

    def __init__(self, char_w=8, line_h=16):
        self.char_w, self.line_h = char_w, line_h

    def size(self, text):
        return len(text) * self.char_w, self.line_h

    def get_linesize(self):
        return self.line_h


# ------------------------------------------------------------------------------------------------------ layout
class HelperTests(unittest.TestCase):
    def test_zombie_slots(self):
        slots = layout.ZOMBIE_SLOTS   # (x, y) as fractions of the convoy scene rectangle (964 x 270 reference, drawn at 18, 125)
        self.assertEqual(len(slots), 18)
        x_lo, x_hi = (690 - 18) / 964, (960 - 18) / 964
        y_lo, y_hi = (300 - 125) / 270, (334 - 125) / 270
        self.assertTrue(all(x_lo - 1e-9 <= x <= x_hi + 1e-9 and y_lo - 1e-9 <= y <= y_hi + 1e-9 for x, y in slots))
        self.assertEqual([x for x, _ in slots], sorted((x for x, _ in slots), reverse=True))


# ------------------------------------------------------------------------------------------------------ config
class ConfigTests(unittest.TestCase):
    def test_people_uses_the_right_plural(self):
        self.assertEqual(config.people(1), "1 survivor")
        self.assertEqual(config.people(0), "0 survivors")
        self.assertEqual(config.people(5), "5 survivors")

    def test_difficulties_are_complete_and_get_harder_in_order(self):
        self.assertEqual(set(config.DIFFICULTY_ORDER), set(config.DIFFICULTIES))
        levels = [config.DIFFICULTIES[name] for name in config.DIFFICULTY_ORDER]
        for level in levels:
            for key in ("consumption", "horde", "scavenge", "horde_start_km", "blurb"):
                self.assertIn(key, level)
        for key, rising in (("consumption", True), ("horde", True), ("scavenge", False), ("horde_start_km", False)):
            values = [level[key] for level in levels]
            self.assertEqual(values, sorted(values, reverse=not rising), key)

    def test_ranges_are_ordered(self):
        for name in ("HORDE_DAILY_ADVANCE_KM", "AMBUSH_DAMAGE_PCT", "HORDE_ATTACK_VEHICLE_DAMAGE_PCT",
                     "HORDE_ATTACK_SURVIVOR_KILLS", "VEHICLE_FIND_HEALTH"):
            low, high = getattr(config, name)
            self.assertGreater(low, 0, name)
            self.assertLessEqual(low, high, name)

    def test_chances_and_rates_are_probabilities(self):
        singles = ("AMBUSH_CHANCE", "SCRAP_FIND_CHANCE", "TRAVEL_EVENT_CHANCE", "INJURY_WORSEN_RATE",
                   "INJURY_DEATH_RATE", "INJURY_RECOVER_RATE", "MEDICAL_RECOVER_RATE", "HORDE_ATTACK_INJURY_FRACTION",
                   "AMBUSH_INJURY_FRACTION", "REPAIR_FRACTION")
        for name in singles:
            self.assertTrue(0 < getattr(config, name) <= 1, name)
        for table in (config.SHORTAGE_RATES, config.NEED_RECOVER_RATES):
            for key, rates in table.items():
                for rate in (rates if isinstance(rates, tuple) else (rates,)):
                    self.assertTrue(0 < rate <= 1, key)
        self.assertGreater(config.MEDICAL_RECOVER_RATE, config.INJURY_RECOVER_RATE)

    def test_horde_thresholds_are_ordered(self):
        self.assertGreater(config.DISTANT_MIN_KM, config.APPROACHING_MIN_KM)
        self.assertGreater(config.APPROACHING_MIN_KM, 0)
        self.assertGreaterEqual(config.HORDE_BAR_MAX_KM, config.DISTANT_MIN_KM)
        self.assertEqual(len(config.HORDE_STATES), 4)

    def test_field_study_screens_are_listed_once(self):
        self.assertEqual(len(config.SCREENS_TO_VISIT), len(set(config.SCREENS_TO_VISIT)))

    def test_recovery_site_keys_exist_on_the_map(self):
        for key in config.RECOVERY_SITE_KEYS:
            self.assertIn(key, map_data.SITES)

    def test_config_does_not_import_pygame(self):
        with open(os.path.join(GAME_DIR, "config.py"), encoding="utf-8") as source:
            self.assertIsNone(re.search(r"^\s*(import|from)\s+pygame", source.read(), re.MULTILINE))


# ------------------------------------------------------------------------------------------------------- theme
class ThemeTests(unittest.TestCase):
    def setUp(self):
        saved = dict(theme.ACCESS)
        self.addCleanup(theme.set_accessibility, high_contrast=saved["high_contrast"], colorblind=saved["colorblind"],
                        reduce_motion=saved["reduce_motion"])
        theme.set_accessibility(high_contrast=False, colorblind=False, reduce_motion=False)

    def test_normal_palette(self):
        self.assertEqual(theme.GREEN, (116, 178, 105))
        self.assertEqual(theme.WHITE, (235, 235, 222))

    def test_colour_blind_palette_recolours_the_shared_objects_in_place(self):
        red = theme.RED
        theme.set_accessibility(colorblind=True)
        self.assertIs(theme.RED, red)
        self.assertEqual(theme.RED, (204, 121, 167))
        self.assertEqual(theme.GREEN, (86, 180, 233))
        theme.set_accessibility(colorblind=False)
        self.assertEqual(theme.RED, (205, 91, 82))

    def test_high_contrast_palette(self):
        theme.set_accessibility(high_contrast=True)
        self.assertEqual(theme.WHITE, (255, 255, 255))
        self.assertEqual(theme.BG, (0, 0, 0))
        self.assertEqual(theme.GREEN, (116, 178, 105))              # signal colours stay as they are

    def test_both_options_together(self):
        theme.set_accessibility(True, True)
        self.assertEqual(theme.WHITE, (255, 255, 255))
        self.assertEqual(theme.GREEN, (86, 180, 233))

    def test_none_leaves_an_option_as_it_is(self):
        theme.set_accessibility(high_contrast=True)
        theme.set_accessibility(colorblind=True)
        self.assertEqual((theme.ACCESS["high_contrast"], theme.ACCESS["colorblind"]), (True, True))

    def test_horde_colours_follow_the_palette(self):
        self.assertIs(theme.HORDE_STATE_COLORS["Overrun"], theme.RED)
        theme.set_accessibility(colorblind=True)
        self.assertEqual(theme.HORDE_STATE_COLORS["Overrun"], (204, 121, 167))

    def test_colour_compares_and_hashes_like_a_tuple(self):
        colour = theme.Colour((1, 2, 3))
        self.assertEqual(colour, (1, 2, 3))
        self.assertNotEqual(colour, (1, 2, 4))
        self.assertNotEqual(colour, None)
        self.assertEqual(hash(colour), hash((1, 2, 3)))
        self.assertEqual({(1, 2, 3): "x"}[colour], "x")


# ----------------------------------------------------------------------------------------------- text helpers
class TextHelperTests(unittest.TestCase):
    font = FakeFont()

    def test_fit_text(self):
        self.assertEqual(widgets.fit_text("hello", self.font, 100), "hello")
        self.assertEqual(widgets.fit_text("hello world", self.font, 64), "hello...")
        self.assertEqual(widgets.fit_text("abc", self.font, 8), "")

    def test_ellipsize_always_marks_the_cut(self):
        self.assertEqual(widgets.ellipsize("hello world", self.font, 64), "hello...")
        self.assertEqual(widgets.ellipsize("hi", self.font, 1000), "hi...")

    def test_wrap_pixels(self):
        self.assertEqual(widgets.wrap_pixels("aaa bbb ccc", self.font, 56), ["aaa bbb", "ccc"])
        self.assertEqual(widgets.wrap_pixels("", self.font, 56), [])
        self.assertEqual(widgets.wrap_pixels("abcdefghijkl mn", self.font, 40), ["abcdefghijkl", "mn"])   # long word kept whole

    def test_wrap_text_counts_characters(self):
        self.assertEqual(widgets.wrap_text("", 10), [])
        self.assertEqual(widgets.wrap_text("aaa bbb ccc", 7), ["aaa bbb", "ccc"])
        self.assertEqual(widgets.wrap_text("a b c", 3), ["a b", "c"])

    def test_wrap_text_keeps_every_word_and_respects_the_width(self):
        text = "the quick brown fox jumps over the lazy dog " * 5
        lines = widgets.wrap_text(text, 20)
        self.assertEqual(" ".join(lines).split(), text.split())            # no words lost or changed
        self.assertTrue(all(len(line) <= 20 for line in lines))

    def test_fit_variants(self):
        self.assertEqual(widgets.fit_variants(self.font, 40, ("long text here", "short")), "short")
        self.assertEqual(widgets.fit_variants(self.font, 8, ("long text here", "short")), "short")   # none fits: the last

    def test_pick_font_takes_the_largest_that_fits(self):
        big, small = FakeFont(10, 20), FakeFont(6, 12)
        self.assertIs(widgets.pick_font((big, small), ["hello"], 100), big)
        self.assertIs(widgets.pick_font((big, small), ["hello"], 40), small)         # too wide for big
        self.assertIs(widgets.pick_font((big, small), ["hello"], 100, 15), small)    # too tall for big
        self.assertIs(widgets.pick_font((big, small), ["hello world"], 10), small)   # nothing fits: the smallest

    def test_fit_paragraph(self):
        big, small = FakeFont(10, 20), FakeFont(6, 12)
        self.assertEqual(widgets.fit_paragraph("aa bb cc dd", (big, small), 50, 44), (big, ["aa bb", "cc dd"]))
        self.assertEqual(widgets.fit_paragraph("aa bb cc dd", (big, small), 50, 30), (small, ["aa bb cc", "dd"]))
        font, lines = widgets.fit_paragraph("aa bb cc dd", (big, small), 50, 14)          # too tall even for small
        self.assertEqual((font, lines), (small, ["aa bb..."]))

    def test_clamp(self):
        self.assertEqual((widgets.clamp(5, 0, 3), widgets.clamp(-1, 0, 3), widgets.clamp(2, 0, 3)), (3, 0, 2))


# ---------------------------------------------------------------------------------------------------- bars
class BarTests(unittest.TestCase):
    COLOUR = (200, 10, 10)

    def canvas(self):
        canvas = pygame.Surface((100, 20))
        canvas.fill((0, 0, 0))
        return canvas

    @staticmethod
    def pixel(canvas, x, y):
        return tuple(canvas.get_at((x, y)))[:3]

    def test_bar_fills_in_proportion(self):
        for value, filled, empty in ((0, None, 50), (5, 20, 80), (10, 95, None), (20, 95, None)):   # 20/10 is clamped
            with self.subTest(value=value):
                canvas = self.canvas()
                widgets.draw_bar(canvas, 0, 0, 100, 20, value, 10, self.COLOUR)
                if filled is not None:
                    self.assertEqual(self.pixel(canvas, filled, 10), self.COLOUR)
                if empty is not None:
                    self.assertEqual(self.pixel(canvas, empty, 10), tuple(theme.DARK))

    def test_a_zero_maximum_does_not_crash(self):
        widgets.draw_bar(self.canvas(), 0, 0, 100, 8, 0, 0, theme.GREEN)
        widgets.draw_bar(self.canvas(), 0, 0, 100, 8, 5, 0, theme.GREEN)

    def test_segmented_bar_shows_each_part_then_free_space(self):
        canvas = self.canvas()
        blue = (10, 10, 200)
        widgets.draw_segmented_bar(canvas, 0, 0, 100, 20, [(5, self.COLOUR), (5, blue), (0, (1, 2, 3))], 20)
        self.assertEqual(self.pixel(canvas, 10, 10), self.COLOUR)
        self.assertEqual(self.pixel(canvas, 40, 10), blue)
        self.assertEqual(self.pixel(canvas, 80, 10), tuple(theme.DARK))


# ------------------------------------------------------------------------------------------------- Button
class ButtonTests(unittest.TestCase):
    RECT = (10, 10, 100, 30)

    def test_clicked_needs_an_enabled_button_under_the_mouse(self):
        button = widgets.Button(self.RECT, "OK", lambda: None)
        self.assertTrue(button.clicked((20, 20)))
        self.assertFalse(button.clicked((200, 200)))
        button.enabled = False
        self.assertFalse(button.clicked((20, 20)))

    def test_every_state_draws_even_with_a_label_that_cannot_fit(self):
        for enabled in (True, False):
            for selected in (True, False):
                for label in ("OK", "A very long label that cannot possibly fit in this button"):
                    with self.subTest(enabled=enabled, selected=selected, label=label[:5]):
                        button = widgets.Button(self.RECT, label, lambda: None, enabled)
                        button.draw(pygame.Surface((300, 100)), selected)

    def test_the_focus_ring_is_drawn_only_on_an_enabled_button(self):
        for enabled, focused, ring in ((True, True, True), (True, False, False), (False, True, False)):
            with self.subTest(enabled=enabled, focused=focused):
                canvas = pygame.Surface((200, 100))
                canvas.fill((0, 0, 0))
                button = widgets.Button(self.RECT, "OK", lambda: None, enabled)
                button.focused = focused
                button.draw(canvas)
                seen = tuple(canvas.get_at((60, 10)))[:3] == tuple(theme.YELLOW)
                self.assertEqual(seen, ring)


# ------------------------------------------------------------------------------------------------ pixel_art
class PixelArtTests(unittest.TestCase):
    def test_whole_scale_rounds_down_and_only_shrinks_fractionally(self):
        self.assertEqual(pixel_art.whole_scale(2.7), 2)
        self.assertEqual(pixel_art.whole_scale(5, cap=3), 3)
        self.assertEqual(pixel_art.whole_scale(0.6), 0.6)
        self.assertEqual(pixel_art.whole_scale(0.4, cap=3), 0.4)

    def test_cover_scale_rounds_up_and_is_at_least_one(self):
        self.assertEqual(pixel_art.cover_scale((100, 50), (250, 100)), 3)
        self.assertEqual(pixel_art.cover_scale((100, 100), (100, 100)), 1)
        self.assertEqual(pixel_art.cover_scale((100, 100), (10, 10)), 1)

    def test_choose_vehicle_scale(self):
        self.assertEqual(pixel_art.choose_vehicle_scale([100, 50], 120), (0, 1))     # equally good: the fine sprite
        self.assertEqual(pixel_art.choose_vehicle_scale([100, 40], 160), (1, 4))     # coarse is much closer to the target
        index, scale = pixel_art.choose_vehicle_scale([500, 300], 100)               # a tiny scene: never below 1x
        self.assertEqual((index, scale), (1, 1))

    def test_choose_pixel_scale(self):
        variants = [(100, 50), (50, 25)]
        self.assertEqual(pixel_art.choose_pixel_scale(variants, (400, 200)), (0, 4))
        self.assertEqual(pixel_art.choose_pixel_scale(variants, (80, 40)), (1, 1))   # fine cannot reach 1x, coarse can
        self.assertEqual(pixel_art.choose_pixel_scale([(100, 50), (60, 30)], (190, 95)), (1, 3))   # fine fills too little

    def test_pixelate_shrinks_to_the_true_resolution_and_keeps_hard_edges(self):
        source = pygame.Surface((40, 40), pygame.SRCALPHA)
        source.fill((0, 0, 0, 0))
        source.fill((200, 100, 50, 255), pygame.Rect(0, 0, 20, 40))
        small = pixel_art.pixelate(source, 4)
        self.assertEqual(small.get_size(), (10, 10))
        for got, wanted in zip(tuple(small.get_at((2, 5)))[:3], (200, 100, 50)):
            self.assertAlmostEqual(got, wanted, delta=3)
        self.assertEqual(small.get_at((2, 5))[3], 255)
        self.assertEqual(small.get_at((7, 5))[3], 0)

    def test_pixelate_an_opaque_surface(self):
        self.assertEqual(pixel_art.pixelate(pygame.Surface((40, 20)), 4).get_size(), (10, 5))


# ------------------------------------------------------------------------------------------- convoy scene maths
class ConvoySceneMathTests(unittest.TestCase):
    def test_scroll_plan_centres_a_convoy_that_fits(self):
        scene = pygame.Rect(0, 0, 500, 200)
        self.assertEqual(convoy_module._scroll_plan([100, 100], 0, 4, scene), (False, 148, [0, 104], 0, 0))

    def test_scroll_plan_clamps_the_view_of_a_convoy_that_does_not_fit(self):
        scene = pygame.Rect(0, 0, 500, 200)
        scrolling, x0, offsets, view, last = convoy_module._scroll_plan([300] * 3, 9999, 10, scene)
        self.assertEqual((scrolling, x0, offsets, view, last), (True, 15, [0, 310, 620], 450, 450))
        self.assertEqual(convoy_module._scroll_plan([300] * 3, -5, 10, scene)[3], 0)

    def test_scene_rect_stays_inside_its_area_and_never_gets_too_wide(self):
        ratio = convoy_module.SCENE_ASPECT[0] / convoy_module.SCENE_ASPECT[1] * convoy_module.SCENE_MAX_WIDEN
        for area in ((0, 0, 1000, 300), (10, 20, 3000, 300), (0, 0, 400, 600), (5, 5, 1280, 500)):
            with self.subTest(area=area):
                rect = convoy_module.scene_rect(area)
                self.assertTrue(pygame.Rect(area).contains(rect))
                self.assertLessEqual(rect.w / rect.h, ratio + 0.05)

    def test_scroll_arrows_sit_inside_the_scene_on_opposite_sides(self):
        scene = pygame.Rect(18, 125, 964, 270)
        left, right = (pygame.Rect(r) for r in convoy_module.scroll_arrow_rects(scene))
        self.assertTrue(scene.contains(left))
        self.assertTrue(scene.contains(right))
        self.assertLessEqual(left.right, right.left)

    def test_zombie_helpers(self):
        self.assertEqual(convoy_module.zombie_scale(1.0), 1.0)
        self.assertEqual(convoy_module.zombie_scale(0.1), convoy_module.ZOMBIE_MIN_SCALE)
        self.assertEqual(convoy_module.zombie_scale(2), 2)
        spots = [convoy_module._zombie_spot(i) for i in range(30)]
        self.assertEqual(len(set(spots)), 30)
        for u, depth in spots:
            self.assertTrue(0 <= u < 1 and 0 <= depth < 1)
        self.assertEqual(spots[:5], [convoy_module._zombie_spot(i) for i in range(5)])   # adding zombies moves none

    def test_rand_is_repeatable_and_in_range(self):
        values = [convoy_module._rand(1, i) for i in range(20)]
        self.assertTrue(all(0 <= v < 1 for v in values))
        self.assertEqual(values, [convoy_module._rand(1, i) for i in range(20)])
        self.assertGreater(len(set(values)), 15)

    def test_bounce_repeats_and_stays_small(self):
        period = convoy_module.BOUNCE_MS * len(convoy_module.BOUNCE_STEPS)
        for number in range(4):
            for now in range(0, period, convoy_module.BOUNCE_MS):
                lift = convoy_module.vehicle_bounce(now, number)
                self.assertIn(lift, convoy_module.BOUNCE_STEPS)
                self.assertEqual(lift, convoy_module.vehicle_bounce(now + period, number))

    def test_events_plan_puts_the_newest_message_after_the_label(self):
        font = FakeFont()
        _font, lines = convoy_module._events_plan(["m1", "m2", "m3"], 10000, 80, [font], None)
        self.assertEqual(lines, [convoy_module.EVENTS_LABEL + "m1", "m2", "m3"])
        _font, lines = convoy_module._events_plan(["m1", "m2", "m3"], 10000, 80, [font], 2)
        self.assertEqual(len(lines), 2)
        _font, lines = convoy_module._events_plan([], 10000, 80, [font], None)
        self.assertEqual(lines, [convoy_module.EVENTS_LABEL.strip()])

    def test_wrapped_events(self):
        font = FakeFont()
        font_used, entries = convoy_module._wrapped_events(["short", "older"], 240, 80, [font])
        self.assertIs(font_used, font)
        self.assertEqual([number for _line, number in entries], [0, 1])
        self.assertTrue(entries[0][0].startswith("RECENT EVENTS:"))
        self.assertIsNone(convoy_module._wrapped_events(["x"], 240, 20, [font]))     # no room for even one line


class AnimationClockTests(unittest.TestCase):
    def setUp(self):
        self.ticks = 1000
        patcher = mock.patch.object(pygame.time, "get_ticks", side_effect=lambda: self.ticks)
        patcher.start()
        self.addCleanup(patcher.stop)
        saved = dict(convoy_module._ANIM)
        self.addCleanup(convoy_module._ANIM.update, saved)
        convoy_module._ANIM.update(stopped_at=None, lost=0, speed=1, since=0, gained=0)

    def test_the_clock_stands_still_while_paused_and_carries_on_afterwards(self):
        self.assertEqual(convoy_module.animation_time(), 1000)
        convoy_module.set_animation_paused(True)
        self.ticks = 1500
        self.assertEqual(convoy_module.animation_time(), 1000)
        self.ticks = 1700
        convoy_module.set_animation_paused(True)                              # repeating the call changes nothing
        self.assertEqual(convoy_module.animation_time(), 1000)
        self.ticks = 2000
        convoy_module.set_animation_paused(False)
        self.assertEqual(convoy_module.animation_time(), 1000)                # no jump ahead
        self.ticks = 2500
        self.assertEqual(convoy_module.animation_time(), 1500)

    def test_speeding_up_never_makes_time_jump(self):
        convoy_module.set_animation_speed(4)
        self.assertEqual(convoy_module.animation_time(), 1000)
        self.ticks = 2000
        self.assertEqual(convoy_module.animation_time(), 1000 + 4 * 1000)
        convoy_module.set_animation_speed(1)
        self.assertEqual(convoy_module.animation_time(), 5000)
        self.ticks = 3000
        self.assertEqual(convoy_module.animation_time(), 6000)


if __name__ == "__main__":
    unittest.main()

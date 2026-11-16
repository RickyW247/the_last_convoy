"""Tests for instructions_data.py and story_data.py."""

import re
import unittest

import instructions_data
import story_data

from tests.helpers import read_sources


CONTROLS = instructions_data.CONTROLS_LEFT + instructions_data.CONTROLS_RIGHT   # both key columns of the controls page


class InstructionsTextTests(unittest.TestCase):
    def test_instructions_text_is_complete(self):
        self.assertGreaterEqual(instructions_data.PAGE_COUNT, 2)
        self.assertTrue(instructions_data.MISSION and all(instructions_data.MISSION))
        for key, action in CONTROLS:
            self.assertTrue(key and action)
        for section in (instructions_data.HOW_TO_PLAY, instructions_data.SURVIVAL_GUIDE):
            self.assertTrue(section)
            for label, description in section:
                self.assertTrue(label and description)
        self.assertTrue(instructions_data.CONTROLS_NOTE)
        self.assertTrue(instructions_data.SURVIVAL_OUTRO and all(instructions_data.SURVIVAL_OUTRO))
        for title in ("MISSION_TITLE", "CONTROLS_TITLE", "HOW_TO_PLAY_TITLE", "SURVIVAL_TITLE", "SURVIVAL_CONTINUED_TITLE"):
            self.assertTrue(getattr(instructions_data, title), title)

    def test_instructions_do_not_mention_removed_controls(self):
        text = " ".join(key + action for key, action in CONTROLS)
        self.assertNotIn("0–5", text)
        self.assertNotIn("settings", text.lower())

    def test_instructions_do_not_mention_the_numbered_ending_buttons(self):
        """The ending screen's buttons are no longer numbered (the 1 / 2 keys went in v1.81)."""
        text = " ".join(instructions_data.SURVIVAL_OUTRO)
        self.assertNotIn("press 1", text.lower())
        self.assertNotIn("press 2", text.lower())

    def test_every_documented_key_is_handled_somewhere_in_the_game(self):
        code = read_sources()
        for name in ("K_RETURN", "K_m", "K_s", "K_r", "K_o", "K_ESCAPE", "K_TAB", "K_LEFT", "K_RIGHT", "K_1"):
            self.assertTrue(re.search(rf"\b{name}\b", code), f"no source file handles {name}")


class StoryTextTests(unittest.TestCase):
    def test_story_text(self):
        self.assertTrue(story_data.GAME_TITLE)
        self.assertTrue(story_data.TAGLINE)
        self.assertTrue(story_data.LORE_TITLE)
        self.assertGreaterEqual(len(story_data.LORE), 3)
        self.assertTrue(all(story_data.LORE))
        self.assertIn("west", " ".join(story_data.LORE).lower())
        self.assertIn("coast", " ".join(story_data.LORE).lower())

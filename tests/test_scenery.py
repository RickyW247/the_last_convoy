"""Headless test: which stops show which scenery on every map layout (no pygame needed)."""
import unittest

import map_data
from game.travel import TravelMixin


class _Stub:
    """Just enough of a Game for TravelMixin.scenery()."""
    scenery = TravelMixin.scenery

    def __init__(self, position, journey=None):
        self.position = position
        self.journey = journey


class SceneryTests(unittest.TestCase):
    def setUp(self):
        saved = map_data.CURRENT_LAYOUT
        self.addCleanup(map_data.load_layout, saved)

    def test_scenery_follows_the_route(self):
        for index, layout in enumerate(map_data.LAYOUTS):
            map_data.load_layout(index)
            with self.subTest(layout=layout["name"]):
                pass_id = next(i for i, node in enumerate(map_data.NODES) if node["kind"] == "pass")
                pass_axis = map_data.NODES[pass_id]["axis"]
                self.assertEqual(map_data.scenery_for(map_data.START), "city")
                self.assertEqual(map_data.scenery_for(pass_id), "highway")
                self.assertEqual(map_data.scenery_for(map_data.PACIFIC), "coast")
                for stop, node in enumerate(map_data.NODES):
                    if stop in (map_data.START, map_data.PACIFIC):
                        continue
                    expected = "desert" if node["axis"] > pass_axis else "highway"
                    self.assertEqual(map_data.scenery_for(stop), expected, node["name"])

    def test_city_lasts_until_the_next_stop_and_coast_starts_when_leaving_the_stop_before_it(self):
        for index, layout in enumerate(map_data.LAYOUTS):
            map_data.load_layout(index)
            with self.subTest(layout=layout["name"]):
                first = next(stop for stop, _km in map_data.ADJACENT[map_data.START])
                before_coast = [stop for stop, _km in map_data.ADJACENT[map_data.PACIFIC]]
                for day in (0, 1, 2, 3):   # the whole trip, however far along (days = 3)
                    out = {"dest": first, "days": 3, "day": day}
                    self.assertEqual(_Stub(map_data.START, out).scenery(), "city", day)
                    for stop in before_coast:
                        run = {"dest": map_data.PACIFIC, "days": 3, "day": day}
                        self.assertEqual(_Stub(stop, run).scenery(), "coast", day)
                self.assertEqual(_Stub(first).scenery(), map_data.scenery_for(first))   # arrived: that stop's own scenery


if __name__ == "__main__":
    unittest.main()

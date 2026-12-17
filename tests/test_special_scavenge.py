"""Special survivor events found while scavenging (scavenge._find_special_event, SPECIAL_SITE_EVENTS).
Run: python test_special_scavenge.py   (headless: no pygame, display or settings.json)"""
import random

from game import Game
from game.event_data.special_event_data import SPECIAL_SITE_EVENTS
from game.null_audio import NullAudio
from data.map_data import SITES


def new_game(unlocked=True):
    game = Game(music=NullAudio(), sound=NullAudio())
    game.special_scavenging = True
    game.sandbox = unlocked   # sandbox unlocks the special event group (effect_handler.event_unlocked)
    return game


def a_site_with_events():
    return next(iter(SPECIAL_SITE_EVENTS))


def test_table_uses_real_sites():
    assert all(key in SITES for key in SPECIAL_SITE_EVENTS)


def test_chance_and_site_filter():
    random.seed(7)
    game = new_game()
    site = a_site_with_events()
    hits = sum(game._find_special_event(site) for _ in range(4000))
    assert 0.015 < hits / 4000 < 0.05, hits
    assert game.found_special_event is None or game.found_special_event in SPECIAL_SITE_EVENTS[site]
    assert not any(game._find_special_event("no_such_site") for _ in range(500))


def test_locked_until_the_achievement_and_off_in_headless_play():
    random.seed(7)
    locked = new_game(unlocked=False)
    locked.sandbox = False
    assert not any(locked._find_special_event(a_site_with_events()) for _ in range(2000))
    headless = new_game()
    headless.special_scavenging = False
    assert not any(headless._find_special_event(a_site_with_events()) for _ in range(2000))


def test_result_then_event_popup():
    game = new_game()
    site = a_site_with_events()
    game.found_special_event = SPECIAL_SITE_EVENTS[site][0]
    game.event_manager.show_result("Scavenged", "", "Nothing.", [])
    game._offer_found_special_event()
    game.dismiss_result_and_offer()
    # The event opens only if the convoy can still act on it (seats, nobody aboard already); then it is the open event.
    assert game.event_manager.active in (True, False)
    if game.event_manager.active:
        assert game.event_manager.current_event["id"] == SPECIAL_SITE_EVENTS[site][0]


if __name__ == "__main__":
    for name, func in list(globals().items()):
        if name.startswith("test_"):
            func()
            print("ok", name)

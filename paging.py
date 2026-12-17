"""Which missions / survivors the list screens show, and keeping their page numbers valid (no pygame).

buttons.py and the drawing code only read from here; clamp_pages is the one place that writes the survivors, vehicles,
missions and achievements page numbers, and main.py calls it once per frame (after events, so a resize or a new list never
leaves the page past the end). The upgrade table's page is kept by upgrade_page / turn_upgrade_page (upgrade_page also
drops a page turn that no longer belongs to the selection).
"""
from data.achievement_data import ACHIEVEMENTS
from layout import missions_layout, page_count, survivors_layout, vehicles_layout
from layout.upgrade_layout import upgrade_layout


def filtered_missions(game):
    """[(mission id, state)] of the missions the missions screen lists: the completed ones, or all the others.
    Read-only: the mission manager refreshes which missions are available when one is completed and whenever the
    missions screen is opened (Game.screen)."""
    manager = getattr(game, "mission_manager", None)
    if manager is None:
        return []
    wanted = game.mission_filter == "Completed"
    return [(mid, state) for mid, state in manager.missions.items() if (state["status"] == "Completed") == wanted]


def filtered_achievements(game):
    """The achievements the achievements screen lists: the completed ones (game.achievement_filter "Completed") or all
    the others ("Open", the default). Read-only, like filtered_missions."""
    tracker = getattr(game, "achievements", None)
    wanted = getattr(game, "achievement_filter", "Open") == "Completed"
    return [a for a in ACHIEVEMENTS if (tracker is not None and bool(tracker.is_complete(a["id"]))) == wanted]


def survivor_total(game):
    manager = getattr(game, "survivor_manager", None)
    return len(manager.get_survivors()) if manager is not None else 0


def clamp_pages(game, size):
    """Keep the survivors and missions page numbers valid for this window size (the pages hold as many rows as fit
    the window, so a resize can leave the current page past the end)."""
    if game.screen == "survivors":
        pages = page_count(survivor_total(game), survivors_layout(int(size[0]), int(size[1]))["per_page"])
        game.survivor_page = max(0, min(game.survivor_page, pages - 1))
    elif game.screen == "vehicles":
        from ui.vehicles_screen import vehicle_table_order   # lazy: ui imports paging, so a module-level import is circular
        total = len(vehicle_table_order(game))   # the rows the table lists, as the screen, clicks and keys count them
        pages = page_count(total, vehicles_layout(int(size[0]), int(size[1]), total)["per_page"])
        game.vehicle_page = max(0, min(getattr(game, "vehicle_page", 0), pages - 1))
    elif game.screen == "missions":
        pages = page_count(len(filtered_missions(game)), missions_layout(int(size[0]), int(size[1]))["per_page"])
        game.mission_page = max(0, min(game.mission_page, pages - 1))
    elif game.screen == "achievements":
        from ui.achievements_screen import achievement_pages   # lazy: ui imports paging; the pages depend on how descriptions wrap
        pages = len(achievement_pages(game, size)[1])   # cards grow with their wrapped text, so the page count is not len / per_page
        game.achievement_page = max(0, min(getattr(game, "achievement_page", 0), pages - 1))
    elif game.screen == "instructions":
        from ui.instructions_screen import instruction_page_count   # lazy: ui imports paging; the pages depend on the window size
        game.instructions_total = pages = instruction_page_count(size)   # sections split into "(continued)" pages: the count changes with the window
        game.instructions_page = max(0, min(getattr(game, "instructions_page", 0), pages - 1))


def upgrade_page(game, size):
    """The page of the upgrade table that is showing. After the player turns the page it stays; as soon as another upgrade
    or vehicle is selected (a click, Up / Down, opening the screen) the table follows the selection to its page."""
    ids = [upgrade["id"] for upgrade in game.available_upgrades()]
    g = upgrade_layout(int(size[0]), int(size[1]), len(ids))
    key = (game.selected_vehicle_type, game.selected_upgrade_id())
    turned = getattr(game, "upgrade_turned", None)   # (key, page) of the last page turn
    if turned is not None and turned[0] != key:
        game.upgrade_turned = turned = None   # another vehicle / upgrade was selected: forget the turn for good
    if turned is not None:
        page = turned[1]
    else:
        chosen = key[1]
        page = ids.index(chosen) // g["per_page"] if chosen in ids else 0
    return max(0, min(page, g["pages"] - 1))


def turn_upgrade_page(game, size, page):
    """Show page `page` of the upgrade table (kept inside the pages that exist) until another upgrade is selected."""
    count = len(game.available_upgrades())
    pages = upgrade_layout(int(size[0]), int(size[1]), count)["pages"]
    game.upgrade_turned = ((game.selected_vehicle_type, game.selected_upgrade_id()), max(0, min(page, pages - 1)))

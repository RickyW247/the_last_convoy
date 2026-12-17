"""The paged list screens of THE LAST CONVOY: survivors (table) and missions (cards). Drawing only."""
import pygame

from widgets import PIX, draw_frame, draw_panel

from .common import CARD_BG, SCREEN_BG
from paging import filtered_missions
from layout import LINE_H, MISSION_LINE_H, missions_layout, page_count, survivors_layout
from data.map_data import NODES
from textscale import tpx
from theme import BLUE, GREEN, MUTED, ORANGE, PANEL, RED, WHITE, YELLOW
from widgets import draw_heading, element_font, fit_variants, text_in_rect


def _no_manager(surface, message, rect, buttons, k=1.0):
    """The 'manager is not connected' notice, with the screen's buttons."""
    text_in_rect(surface, message, (rect[0], rect[1], rect[2], tpx(LINE_H, k) + 6), YELLOW, element_font("list.notice"))
    for button in buttons:
        button.draw(surface)


def _draw_conditions(surface, game, cells, font):
    """The row of three cells under the subtitle: how many survivors are in each stage of hunger, thirst and injury
    (game.condition_report). The conditions overlap, so the numbers do not have to add up to the total. A cell is
    red when anyone is in its worst stage, orange when anyone is in the mild one, muted when nobody is affected."""
    report = game.condition_report()
    rows = (("HUNGER", "hungry", "starving"), ("THIRST", "thirsty", "dehydrated"), ("INJURY", "injured", "critical"))
    cards = []
    for cell, (title, mild, severe) in zip(cells, rows):
        a, b = report[mild], report[severe]
        color = RED if b else ORANGE if a else MUTED
        variants = (f"{title}  {a} {mild}, {b} {severe}", f"{a} {mild}, {b} {severe}", f"{mild.title()} {a} / {severe.title()} {b}",
                    f"{a} / {b}")
        cards.append((cell, color, variants))
    # One font for all three cells (survivors.conditions in layout_sizes.py); a cell too narrow for the longest wording
    # uses the next shorter one.
    for cell, color, variants in cards:
        text_in_rect(surface, fit_variants(font, cell[2], variants), cell, color, font)


def draw_survivors_screen(surface, game, buttons):
    """The convoy's survivors as a paged table. Rows per page, columns and footer come from survivors_layout, so
    the page numbers always match the rows on screen. The page is shown clamped (buttons.clamp_pages stores it)."""
    g = survivors_layout(*surface.get_size())
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "SURVIVORS", g["header"])
    sx, sy, sw, sh = g["subtitle"]
    subtitle_variants = ("People travelling with your convoy.", "Your convoy's people.")
    sub_font = element_font("survivors.subtitle")
    text_in_rect(surface, fit_variants(sub_font, sw, subtitle_variants), g["subtitle"], MUTED, sub_font)

    manager = getattr(game, "survivor_manager", None)
    if manager is None:
        _no_manager(surface, "Survivor manager is not connected.", g["list"], buttons, g["k"])
        return

    survivors = manager.get_survivors()
    total_variants = (f"TOTAL SURVIVORS: {len(survivors)}", f"TOTAL: {len(survivors)}")
    total_font = element_font("survivors.total")
    total_text = fit_variants(total_font, g["total"][2], total_variants)
    text_in_rect(surface, total_text, g["total"], GREEN, total_font, "right")

    _draw_conditions(surface, game, g["conditions"], element_font("survivors.conditions"))

    draw_panel(surface, g["list"], CARD_BG, -1)
    per_page = g["per_page"]
    pages = page_count(len(survivors), per_page)
    page = max(0, min(getattr(game, "survivor_page", 0), pages - 1))
    start = page * per_page
    page_survivors = survivors[start:start + per_page]

    hx, hy, hw, hh = g["heading"]
    columns = g["columns"]
    labels = ("NAME", "GENDER", "AGE", "VEHICLE")
    head_font = element_font("survivors.heading")
    for (x, w), label in zip(columns, labels):
        text_in_rect(surface, label, (x + 4, hy, w - 8, hh), GREEN, head_font)
    pygame.draw.line(surface, (70, 82, 86), (hx, hy + hh), (hx + hw, hy + hh), 1)

    survivor_vehicles = getattr(game, "survivor_vehicles", {})
    rows = []
    for survivor in page_survivors:
        name = (f"{survivor.get('first_name', 'Unknown')} {survivor.get('last_name', '')}").strip()
        vehicle = survivor_vehicles.get(survivor["id"], "Unassigned")
        rows.append((str(name), str(survivor.get("gender", "Unknown")), str(survivor.get("age", "?")), str(vehicle)))

    row_h = g["row_h"]
    font = element_font("survivors.row")   # a cell too wide for its column is cut with "..."
    for i, (row, survivor) in enumerate(zip(rows, page_survivors)):
        y = g["rows_top"] + i * row_h
        band = pygame.Rect(g["list"][0] + 3, y, g["list"][2] - 6, row_h - 2)
        if i % 2 == 0:
            draw_panel(surface, band, (38, 49, 51), 0)
        unassigned = row[3] == "Unassigned"
        colors = (WHITE, MUTED, MUTED, MUTED if unassigned else GREEN)
        for (x, w), cell, color in zip(columns, row, colors):
            text_in_rect(surface, cell, (x + 4, y, w - 8, row_h - 2), color, font)

    shown = f"Showing {start + 1 if survivors else 0}-{start + len(page_survivors)} of {len(survivors)}"
    shown_variants = (shown, f"{start + 1 if survivors else 0}-{start + len(page_survivors)}/{len(survivors)}")
    showing_font = element_font("survivors.footer")
    text_in_rect(surface, fit_variants(showing_font, g["showing"][2], shown_variants), g["showing"], MUTED,
                 showing_font)
    page_text = f"PAGE {page + 1}/{pages}"
    page_font = element_font("survivors.footer")
    text_in_rect(surface, page_text, g["page"], WHITE, page_font, "right")
    for button in buttons:
        button.draw(surface)


_STATUS_COLORS = {
    "Available": GREEN,
    "Active": YELLOW,
    "Completed": BLUE,
    "Locked": MUTED,
    "Failed": (220, 90, 90),
    "Abandoned": MUTED,
}


def _objective_lines(state, game=None, mission_id=None):
    """[(text, colour)] for each objective of a mission, plus how many are completed. With the game, a "deliver"
    objective of an active mission shows a live snapshot of the convoy (MissionManager.delivery_status)."""
    objectives = state["data"].get("objectives", [])
    progress = state.get("progress", [])
    lines, done = [], 0
    for j, objective in enumerate(objectives):
        current = progress[j] if j < len(progress) else 0
        target = objective.get("target", 1)
        if current >= target:
            done += 1
        objective_type = objective.get("type", "objective")
        if objective_type == "collection":
            description = f"Collect {objective.get('resource', 'resources').title()}"
        elif objective_type == "destination":
            stop_id = objective.get("stop_id")
            # An objective's own description wins: min_axis / stop_ids objectives have no single stop to name.
            description = objective.get("description") or (
                f"Reach {NODES[stop_id]['name']}"
                if isinstance(stop_id, int) and 0 <= stop_id < len(NODES) else "Reach destination")
        elif objective_type == "rescue":
            description = "Recruit survivors"
        elif objective_type == "stockpile":
            # A level, not a running total: "Hold 40 fuel: 12/40" (it can fall again while the mission is open).
            description = objective.get("description") or f"Hold {objective.get('resource', 'supplies')}"
        else:
            description = objective.get("description", objective.get("type", "Objective").replace("_", " ").title())
        if objective_type in ("deliver", "escort"):
            # Decided only when the run ends at the ship (MissionManager.on_run_ended): "0/1" would read as no progress.
            manager = getattr(game, "mission_manager", None)
            if current >= target:
                lines.append((f"{description}: done", GREEN))
            elif state.get("status") == "Failed":
                lines.append((f"{description}: failed", MUTED))
            elif objective_type == "deliver" and manager is not None and state.get("status") == "Active":
                text, met = manager.delivery_status(game, mission_id, objective)
                lines.append((f"{description}: {text}", GREEN if met else MUTED))
            else:
                lines.append((f"{description}: at the ship", MUTED))
            continue
        lines.append((f"{description}: {current}/{target}", GREEN if current >= target else MUTED))
    return lines, done


def _unfinished_prerequisites(manager, state):
    """Titles of the prerequisite missions a locked mission still waits for (empty for any other mission)."""
    if state["status"] != "Locked":
        return []
    pending = []
    for prerequisite in state["data"].get("prerequisites", []):
        other = manager.missions.get(prerequisite)
        if other is None:
            pending.append(str(prerequisite))
        elif other["status"] != "Completed":
            pending.append(str(other["data"].get("title", prerequisite)))
    return pending


def draw_mission_card(surface, mission_id, state, card, parts, tiny=None, small=None, k=1.0, locked_hint=None, game=None):
    """One mission card: title and status on the top row, the objectives (as many as fit; the rest become
    "+N more"), "Objectives: a/b" and the ACCEPT / ABANDON button (drawn by the screen) at the bottom.
    A locked mission has no button, so locked_hint (the titles of the prerequisites still to finish) takes its place.
    `tiny` and `small` are accepted for old callers and ignored: the card's fonts are missions.card_title / missions.card_text."""
    title_font = element_font("missions.card_title")
    text_font = element_font("missions.card_text")
    status = state["status"]
    color = _STATUS_COLORS.get(status, WHITE)
    draw_panel(surface, card, (38, 49, 51), 0)
    draw_frame(surface, card, color, 1 * PIX)

    title = str(state["data"].get("title", mission_id))
    tx, ty, tw, th = parts["title"]
    stage, stage_count = state["data"].get("stage"), state["data"].get("stage_count")
    if stage and stage_count:   # a multi-stage mission shows which stage is current
        variants = (f"{title} - Stage {stage}/{stage_count}", f"{title} ({stage}/{stage_count})", title)
        title_text = fit_variants(title_font, tw, variants)
    else:
        title_text = title
    text_in_rect(surface, title_text, parts["title"], WHITE, title_font)
    text_in_rect(surface, status.upper(), parts["status"], color, text_font, "right")

    lines, done = _objective_lines(state, game, mission_id)
    ox, oy, ow, oh = parts["objectives"]
    room = parts["lines"]
    line_h = tpx(MISSION_LINE_H, k)
    if not lines:
        shown = [("No objectives", MUTED)]
    elif len(lines) <= room:
        shown = lines
    elif room >= 2:
        shown = lines[:room - 1] + [(f"+{len(lines) - (room - 1)} more", MUTED)]
    else:
        shown = lines[:1]
    line_font = text_font   # the objective lines, the counter and the prerequisite hint share one font
    for i, (text_line, line_color) in enumerate(shown[:max(1, room)]):
        text_in_rect(surface, text_line, (ox, oy + i * line_h, ow, line_h), line_color, line_font)
    fx, fy, fw, fh = parts["footer"]
    counter = f"Objectives: {done}/{len(lines)}"
    counter_font = text_font
    if lines:
        text_in_rect(surface, counter, parts["footer"], WHITE, counter_font)
    if status == "Locked" and locked_hint:
        names = ", ".join(locked_hint)
        bx, by, bw, bh = parts["button"]
        # No button on a locked card, so the hint may use the footer row from the end of the counter to the card's
        # right edge (not just the button's width).
        start = fx + (counter_font.size(counter)[0] + tpx(12, k) if lines else 0)
        hint_rect = (start, by, max(1, bx + bw - start), bh)
        variants = (f"Requires: {names}", f"Needs: {names}", names)
        hint_font = text_font
        text_in_rect(surface, fit_variants(hint_font, hint_rect[2], variants), hint_rect, YELLOW, hint_font, "right")


def draw_missions_screen(surface, game, buttons):
    """Missions as paged cards. The cards per page and every part of a card come from missions_layout."""
    g = missions_layout(*surface.get_size())
    k = g["k"]
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "MISSIONS", g["title"])
    subtitle_variants = ("Review objectives, track progress, and accept missions.", "Review objectives and accept missions.")
    sub_font = element_font("missions.subtitle")
    text_in_rect(surface, fit_variants(sub_font, g["subtitle"][2], subtitle_variants), g["subtitle"], MUTED, sub_font)

    manager = getattr(game, "mission_manager", None)
    if manager is None:
        _no_manager(surface, "Mission manager is not connected.", g["list"], buttons, g["k"])
        return

    missions = filtered_missions(game)
    draw_panel(surface, g["list"], CARD_BG, -1)
    per_page = g["per_page"]
    pages = page_count(len(missions), per_page)
    page = max(0, min(game.mission_page, pages - 1))
    if not missions:
        x, y, w, _h = g["cards"][0]
        text_in_rect(surface, "No missions have been defined.", (x + 8, y, w - 16, tpx(28, k)), MUTED, element_font("missions.card_text"))
    else:
        page_missions = missions[page * per_page:(page + 1) * per_page]
        for (mission_id, state), card, parts in zip(page_missions, g["cards"], g["card_parts"]):
            draw_mission_card(surface, mission_id, state, card, parts, k=k,
                              locked_hint=_unfinished_prerequisites(manager, state), game=game)

    page_text = f"PAGE {page + 1}/{pages}"
    page_font = element_font("missions.page")
    text_in_rect(surface, page_text, g["footer"], WHITE, page_font, "center")
    current = {"Active": "OPEN", "Completed": "COMPLETED"}.get(game.mission_filter)
    for button in buttons:
        button.draw(surface, selected=button.label == current)   # the open tab is drawn highlighted

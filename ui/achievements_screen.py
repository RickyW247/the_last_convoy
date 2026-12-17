"""The achievements screen (drawing only): one card per achievement, paged like the missions screen. Opened from the
pause menu (ACHIEVEMENTS), so it can be read from the title screen too. The OPEN / COMPLETED tabs filter the list like the
missions screen's."""
from data.achievement_data import ACHIEVEMENTS
from layout.achievements_layout import achievement_card_layout, achievement_pages as layout_pages, achievements_layout
from paging import filtered_achievements
from theme import CARD_BG, GREEN, MUTED, PANEL, SCREEN_BG, WHITE, YELLOW
from widgets import (PIX, draw_frame, draw_heading, draw_lines, draw_panel, element_font, fit_paragraph, fit_text, fit_variants,
                     text_in_rect, wrap_pixels)

COUNTED = ("wins", "vehicle_types_seen", "run_stat", "lifetime_counter", "screens_visited", "win_with_stat")   # conditions that count something (shown as "2/3")


def card_lines(achievement, tracker, game):
    """(name, status, status colour, description, reward, earned) texts of one card. A secret achievement stays "???"
    until it is completed."""
    done = tracker.is_complete(achievement["id"])
    if achievement["secret"] and not done:
        return "???", "SECRET", MUTED, "A secret achievement: keep exploring to find it.", "Reward: ???", ""
    if achievement.get("placeholder") and not done:
        return (achievement["name"], "COMING SOON", MUTED, achievement["description"],
                f"Reward: {achievement['reward']}", "")
    if done:
        status, colour = "COMPLETED", GREEN
        info = tracker.completed[achievement["id"]]
        earned = " ".join(part for part in ("Earned", info.get("date", ""), f"(day {info['day']})" if info.get("day") else "") if part)
    else:
        if achievement["condition"]["kind"] in COUNTED:
            current, target = tracker.progress(achievement, game)
            status = f"{current}/{target}"
        else:
            status = "NOT YET"
        colour, earned = YELLOW, ""
    return (achievement["name"], status, colour, achievement["description"],
            f"Reward: {achievement['reward']}", earned)


def achievement_pages(game, size):
    """(shown, pages): the achievements the screen lists and the pages they fill. A description that does not fit on one line
    wraps and its card grows taller, so a page holds as many cards as fit (layout.achievements_layout.achievement_pages).
    paging.clamp_pages, the drawing and any code that counts pages must all use this, so the page numbers match the screen."""
    tracker = getattr(game, "achievements", None)
    if tracker is None:
        return [], [[]]
    g = achievements_layout(int(size[0]), int(size[1]))
    font = element_font("achievements.card_text")
    shown = filtered_achievements(game)
    counts = []
    for achievement in shown:
        secret = achievement["secret"] and not tracker.is_complete(achievement["id"])
        text = "A secret achievement: keep exploring to find it." if secret else achievement["description"]   # as card_lines
        counts.append(len(wrap_pixels(text, font, g["desc_w"])))
    return shown, layout_pages(g, counts, font.get_linesize())


def _reward_text(achievement, reward, font, width):
    """The reward line: the full text if it fits `width` in `font`, else the achievement's "reward_short", else the full text
    (the caller cuts what still does not fit with "..."). The font never changes size."""
    short = achievement.get("reward_short")
    variants = [reward]
    if short and reward == f"Reward: {achievement['reward']}":   # not the "Reward: ???" of a secret one
        variants.append(f"Reward: {short}")
    return next((t for t in variants if font.size(t)[0] <= width), variants[0])


def draw_achievements_screen(surface, game, buttons):
    size = surface.get_size()
    g = achievements_layout(*size)
    sub_font = element_font("achievements.subtitle")
    title_font = element_font("achievements.card_title")
    text_font = element_font("achievements.card_text")
    page_font = element_font("achievements.page")
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "ACHIEVEMENTS", g["title"], element="achievements.heading")

    tracker = getattr(game, "achievements", None)
    if tracker is None:
        text_in_rect(surface, "Achievements are not connected.", g["subtitle"], YELLOW, sub_font)
        for button in buttons:
            button.draw(surface)
        return

    done = tracker.completed_count()
    total = len(ACHIEVEMENTS)
    subtitle_rect = g["subtitle"]
    sw = subtitle_rect[2]
    subtitle_variants = (f"{done} of {total} completed. Kept between runs.", f"{done} of {total} completed")
    text_in_rect(surface, fit_text(fit_variants(sub_font, sw, subtitle_variants), sub_font, sw), subtitle_rect, MUTED, sub_font)

    draw_panel(surface, g["list"], CARD_BG, -1)
    shown, page_list = achievement_pages(game, size)
    completed_tab = getattr(game, "achievement_filter", "Open") == "Completed"
    pages = len(page_list)
    page = max(0, min(getattr(game, "achievement_page", 0), pages - 1))
    if not shown:
        text_in_rect(surface, "No completed achievements yet." if completed_tab else "Every achievement is completed.",
                     g["list"], MUTED, text_font, "center")
    for index, card in page_list[page]:
        achievement = shown[index]
        parts = achievement_card_layout(card, g["k"])
        name, status, colour, description, reward, earned = card_lines(achievement, tracker, game)
        complete = tracker.is_complete(achievement["id"])
        draw_panel(surface, card, (38, 49, 51), 0)
        draw_frame(surface, card, GREEN if complete else MUTED, 1 * PIX)

        # Title and status both use achievements.card_title. The status (COMPLETED, COMING SOON ...) may reach left past its
        # box; the title is cut with "..." to leave it room.
        tx, ty, tw, th = parts["title"]
        sx, sy, sw_, sh_ = parts["status"]
        status_font = title_font
        need = status_font.size(status)[0] + 4
        left = min(sx, sx + sw_ - need)
        status_rect = (left, sy, max(sw_, need), sh_)
        title_w = max(20, min(tw, left - 16 - tx))
        text_in_rect(surface, fit_text(name, title_font, title_w), (tx, ty, title_w, th),
                     MUTED if achievement["secret"] and not complete else WHITE, title_font)
        text_in_rect(surface, status, status_rect, colour, status_font, "right")

        dx, dy, dw, dh = parts["description"]
        text_colour = WHITE if complete else MUTED
        desc_font, desc_lines = fit_paragraph(description, (text_font,), dw, dh, line_gap=0)   # still too tall for the card (only a card taller than the whole list): cut with "..."
        draw_lines(surface, desc_lines, (dx, dy, dw, dh), desc_font, text_colour, "left", 0)

        # The reward and the earned date share one row. The row is not split 64 / 36: the date takes only the width it
        # needs (none when the achievement is not completed) and the reward gets the rest, so a long reward such as
        # Heavy Machinery's keeps the 16 px font whenever the whole row has room for it.
        rx, ry, rw, rh = parts["reward"]
        ex, ey, ew, eh = parts["earned"]
        row_w = ex + ew - rx
        earned_font = text_font
        earned_w = 0
        if earned:
            earned_w = min(ew, earned_font.size(earned)[0] + 4)
        reward_w = max(1, row_w - (earned_w + 16 if earned else 0))
        reward_rect = (rx, ry, reward_w, rh)
        reward = _reward_text(achievement, reward, text_font, reward_w)
        text_in_rect(surface, fit_text(reward, text_font, reward_w), reward_rect, MUTED, text_font)
        if earned:
            text_in_rect(surface, fit_text(earned, earned_font, earned_w), (ex + ew - earned_w, ey, earned_w, eh),
                         GREEN, earned_font, "right")

    page_text = f"PAGE {page + 1}/{pages}"
    text_in_rect(surface, page_text, g["footer"], WHITE, page_font, "center")
    for button in buttons:
        if button.label == "OPEN":
            button.draw(surface, selected=not completed_tab)   # the shown filter is drawn pressed in
        elif button.label == "COMPLETED":
            button.draw(surface, selected=completed_tab)
        elif button.label != "MENU":
            button.draw(surface)

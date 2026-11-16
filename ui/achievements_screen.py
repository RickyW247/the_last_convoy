"""The achievements screen (drawing only): one card per achievement, paged like the missions screen. Opened from the
pause menu (ACHIEVEMENTS), so it can be read from the title screen too. The OPEN / COMPLETED tabs filter the list like the
missions screen's."""
import pygame

from achievement_data import ACHIEVEMENTS
from layout.achievements import achievements_layout
from layout import page_count
from paging import filtered_achievements
from textscale import tpx
from theme import GREEN, MUTED, PANEL, WHITE, YELLOW
from widgets import (PIX, draw_frame, draw_heading, draw_panel, fit_text, fit_variants, pick_font, scaled_font,
                     screen_fonts, text_in_rect, wrap_pixels)

from .common import CARD_BG, SCREEN_BG, draw_paragraph

COUNTED = ("wins", "vehicle_types_seen", "run_stat")   # conditions that count something (shown as "2/3")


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


def _line_font(medium, tiny, text, rect, others=()):
    """`medium` (16 px with the pixel font; 13 and 15 logical are both 8 px) when the whole text fits the one-line rect
    (its width and height, and not under any rect of `others`), else `tiny`."""
    if medium.get_linesize() <= rect[3] and medium.size(text)[0] <= rect[2]:
        return medium
    return tiny


def _reward_text(achievement, reward, medium, tiny, rect):
    """(text, font) for the reward line: the full text in the 16 px font if it fits, else the achievement's "reward_short"
    in the 16 px font, else the full text in the small font, else the short one cut to fit."""
    short = achievement.get("reward_short")
    variants = [reward]
    if short and reward == f"Reward: {achievement['reward']}":   # not the "Reward: ???" of a secret one
        variants.append(f"Reward: {short}")
    for font in (medium, tiny):
        if font.get_linesize() > rect[3] and font is medium:
            continue
        for text in variants:
            if font.size(text)[0] <= rect[2]:
                return text, font
    return variants[-1], tiny


def draw_achievements_screen(surface, game, buttons):
    size = surface.get_size()
    g = achievements_layout(*size)
    tiny, small = scaled_font(size, 13), scaled_font(size, 15)
    medium = screen_fonts(size)[0]
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, "ACHIEVEMENTS", g["title"])

    tracker = getattr(game, "achievements", None)
    if tracker is None:
        text_in_rect(surface, "Achievements are not connected.", g["subtitle"], YELLOW, small)
        for button in buttons:
            button.draw(surface)
        return

    done = tracker.completed_count()
    total = len(ACHIEVEMENTS)
    subtitle_rect = g["subtitle"]
    sw = subtitle_rect[2]
    subtitle_variants = (f"{done} of {total} completed. Kept between runs.", f"{done} of {total} completed")
    sub_font = pick_font((medium, tiny), [subtitle_variants[-1]], sw, subtitle_rect[3])
    text_in_rect(surface, fit_variants(sub_font, sw, subtitle_variants), subtitle_rect, MUTED, sub_font)

    draw_panel(surface, g["list"], CARD_BG, -1)
    shown = filtered_achievements(game)
    completed_tab = getattr(game, "achievement_filter", "Open") == "Completed"
    per_page = g["per_page"]
    pages = page_count(len(shown), per_page)
    page = max(0, min(getattr(game, "achievement_page", 0), pages - 1))
    if not shown:
        text_in_rect(surface, "No completed achievements yet." if completed_tab else "Every achievement is completed.",
                     g["list"], MUTED, medium, "center")
    for achievement, card, parts in zip(shown[page * per_page:(page + 1) * per_page], g["cards"], g["card_parts"]):
        name, status, colour, description, reward, earned = card_lines(achievement, tracker, game)
        complete = tracker.is_complete(achievement["id"])
        draw_panel(surface, card, (38, 49, 51), 0)
        draw_frame(surface, card, GREEN if complete else MUTED, 1 * PIX)

        title_font = pick_font((medium, small, tiny), [name], parts["title"][2], parts["title"][3])
        text_in_rect(surface, name, parts["title"], MUTED if achievement["secret"] and not complete else WHITE, title_font)
        # The status (COMPLETED, COMING SOON ...) may reach left past its box, as far as the title text allows.
        tx, ty, tw, th = parts["title"]
        sx, sy, sw_, sh_ = parts["status"]
        title_end = tx + title_font.size(name)[0] + 16
        status_rect, status_font = parts["status"], tiny
        for font in (medium, small, tiny):
            if font.get_linesize() > sh_:
                continue
            need = font.size(status)[0] + 4
            left = min(sx, sx + sw_ - need)
            if need <= sw_ or left >= title_end:
                status_rect, status_font = (left, sy, max(sw_, need), sh_), font
                break
        text_in_rect(surface, status, status_rect, colour, status_font, "right")

        dx, dy, dw, dh = parts["description"]
        text_colour = WHITE if complete else MUTED
        desc_font = tiny
        if medium.get_linesize() <= dh and len(wrap_pixels(description, medium, dw)) * (medium.get_linesize() + 2) - 2 <= dh:
            desc_font = medium
        draw_paragraph(surface, description, dx, dy, dw, text_colour, desc_font, limit=dy + dh)

        # The reward and the earned date share one row. The row is not split 64 / 36: the date takes only the width it
        # needs (none when the achievement is not completed) and the reward gets the rest, so a long reward such as
        # Heavy Machinery's keeps the 16 px font whenever the whole row has room for it.
        rx, ry, rw, rh = parts["reward"]
        ex, ey, ew, eh = parts["earned"]
        row_w = ex + ew - rx
        earned_font = tiny
        earned_w = 0
        if earned:
            earned_font = medium if medium.get_linesize() <= eh and medium.size(earned)[0] <= ew else tiny
            earned_w = min(ew, earned_font.size(earned)[0] + 4)
        reward_w = max(1, row_w - (earned_w + 16 if earned else 0))
        reward_rect = (rx, ry, reward_w, rh)
        reward, reward_font = _reward_text(achievement, reward, medium, tiny, reward_rect)
        text_in_rect(surface, fit_text(reward, reward_font, reward_w), reward_rect, MUTED, reward_font)
        if earned:
            text_in_rect(surface, fit_text(earned, earned_font, earned_w), (ex + ew - earned_w, ey, earned_w, eh),
                         GREEN, earned_font, "right")

    page_text = f"PAGE {page + 1}/{pages}"
    page_font = pick_font((medium, tiny), [page_text], g["footer"][2], g["footer"][3])
    text_in_rect(surface, page_text, g["footer"], WHITE, page_font, "center")
    for button in buttons:
        if button.label == "OPEN":
            button.draw(surface, selected=not completed_tab)   # the shown filter is drawn pressed in
        elif button.label == "COMPLETED":
            button.draw(surface, selected=completed_tab)
        elif button.label != "MENU":
            button.draw(surface)

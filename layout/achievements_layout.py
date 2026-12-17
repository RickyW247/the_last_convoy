"""Layout of the achievements screen: header, a subtitle row, a list panel of achievement cards (as many per page as
fit) with a "PAGE x/y" footer, RESET (left) and PREVIOUS / NEXT / BACK (right), OPEN / COMPLETED filter buttons in the header (no pygame). Built like the missions screen (layout/lists.py)."""
from layout_sizes import element_size, layout_size

from .frame_layout import screen_frame
from .geometry_layout import LIST_HEAD_GAP, buttons_in_row, clamp, label_width, layout_cache, rect_bottom, tpx
from .lists_layout import _list_panel

ACH_TITLE_PAD, ACH_ROW_PAD = 6, 4          # pixels added to the text size (layout_sizes.py) for the title row / the other one-line rows
ACH_CARD_MIN_H, ACH_CARD_MAX_H = layout_size("achievements.card_min_h"), layout_size("achievements.card_max_h")   # the pitch (card height + gap) of the achievement cards, for the default text
ACH_CARD_GAP = layout_size("achievements.card_gap")
ACH_DESC_GAP = layout_size("achievements.desc_gap")       # title row -> description (at the Normal setting; scaled by k with tpx)
ACH_REWARD_GAP = layout_size("achievements.reward_gap")   # description -> reward row (the same)


@layout_cache(64)
def achievement_card_layout(card, k=1.0):
    """Inside one card: name and status on the top row, the description under them, then the reward (left) and the
    date it was earned (right) on the bottom row."""
    x, y, w, h = card
    p = tpx(8, k)
    row_h = element_size("achievements.card_title") + ACH_TITLE_PAD   # the rows follow the text elements' sizes
    lh = element_size("achievements.card_text") + ACH_ROW_PAD
    status_w = tpx(160 if w >= 330 else 120, k)   # COMPLETED in 16 px
    title = (x + p, y + p, max(1, w - 2 * p - status_w - 8), row_h)
    status = (x + w - p - status_w, y + p, status_w, row_h)
    inner_w = max(1, w - 2 * p)
    bottom = (x + p, y + h - p - lh, inner_w, lh)
    reward_w = int(inner_w * 0.64)
    reward = (bottom[0], bottom[1], reward_w, lh)
    earned = (bottom[0] + reward_w, bottom[1], inner_w - reward_w, lh)
    desc_top = title[1] + title[3] + tpx(ACH_DESC_GAP, k)
    description = (x + p, desc_top, inner_w, max(1, bottom[1] - tpx(ACH_REWARD_GAP, k) - desc_top))
    return {"title": title, "status": status, "description": description, "reward": reward, "earned": earned}


@layout_cache(32)
def achievements_layout(width, height):
    """Rectangles of the achievements screen. `per_page` is how many cards fit the list (the one number the drawing
    code, buttons.py and paging.py all use, so the page numbers always match what is on screen)."""
    f = screen_frame(width, height)
    gap, inner, header, panel, k = f["gap"], f["inner"], f["header"], f["panel"], f["k"]
    lh = element_size("achievements.subtitle") + ACH_ROW_PAD
    fw = max(label_width(9), clamp(int(inner[2] * 0.17), tpx(90, k), tpx(150, k)))   # COMPLETED
    _, filters = buttons_in_row(header, [], [fw, fw], gap)   # OPEN / COMPLETED at the right end of the header, like the missions screen
    title = (header[0], header[1], max(1, filters[0][0] - gap - header[0]), header[3])
    subtitle = (inner[0], rect_bottom(header) + layout_size("gap.subtitle_offset"), inner[2], lh)
    top = rect_bottom(subtitle) + gap
    list_rect, content, footer = _list_panel(inner, top, f["button_row"][1] - gap, k)

    cards_top = content[1]
    area_h = max(0, footer[1] - LIST_HEAD_GAP - cards_top)
    card_min, card_max = tpx(ACH_CARD_MIN_H, k), tpx(ACH_CARD_MAX_H, k)
    per_page = max(1, area_h // card_min)
    pitch = clamp(area_h // per_page, card_min, card_max)
    pitch = max(1, min(pitch, area_h)) if area_h else 1
    cards = tuple((content[0], cards_top + i * pitch, content[2], max(1, pitch - ACH_CARD_GAP)) for i in range(per_page))
    card_parts = tuple(achievement_card_layout(c, k) for c in cards)

    pw = max(label_width(8), clamp(int(inner[2] * 0.15), tpx(90, k), tpx(130, k)))   # PREVIOUS
    bw = clamp(int(inner[2] * layout_size("button.std_share")), tpx(layout_size("button.std_min_w"), k), tpx(layout_size("button.std_max_w"), k))
    rw = clamp(int(inner[2] * layout_size("button.std_share")), tpx(layout_size("button.std_min_w"), k), tpx(layout_size("button.std_max_w"), k))
    left, right = buttons_in_row(f["button_row"], [rw], [pw, pw, bw], gap)   # RESET sits at the left end

    # For the variable-height pages (achievement_pages): the strip the cards go in, the height of a card whose description is
    # one line, the width a description is wrapped to, and how much a card may grow beyond that when a page has spare room.
    cards_area = (content[0], cards_top, content[2], area_h)
    card_one_h = max(1, card_min - ACH_CARD_GAP)   # the old fixed minimum; achievement_pages never goes below what the rows need
    # What a card needs besides its description (achievement_card_layout): padding top and bottom, the title row, the reward row and
    # the gap under the title (ACH_DESC_GAP) and the one above the reward row (ACH_REWARD_GAP). The description gets everything else, so a card of chrome + n lines shows n lines.
    card_chrome_h = (2 * tpx(8, k) + element_size("achievements.card_title") + ACH_TITLE_PAD
                     + element_size("achievements.card_text") + ACH_ROW_PAD + tpx(ACH_DESC_GAP, k) + tpx(ACH_REWARD_GAP, k))
    desc_w = max(1, content[2] - 2 * tpx(8, k))   # the card's inner width (achievement_card_layout: p = tpx(8, k))
    max_extra = max(0, card_max - card_min)

    names = ("title", "status", "description", "reward", "earned")
    leaves =[("title", title), ("open", filters[0]), ("completed", filters[1]), ("subtitle", subtitle), ("list", list_rect),
              ("reset", left[0]), ("prev", right[0]), ("next", right[1]), ("back", right[2])]
    inside = [(f"card{i}", c, list_rect) for i, c in enumerate(cards)] + [("footer", footer, list_rect)]
    for i, (card, parts) in enumerate(zip(cards, card_parts)):
        inside += [(f"card{i}_{name}", parts[name], card) for name in names]
    groups = [("list parts", [(f"card{i}", c) for i, c in enumerate(cards)] + [("footer", footer)])]
    groups += [(f"card{i} parts", [(name, parts[name]) for name in names]) for i, parts in enumerate(card_parts)]
    return {
        "size": f["size"], "k": k, "hud": f["hud"], "panel": panel, "header": header, "title": title, "open": filters[0],
        "completed": filters[1], "subtitle": subtitle,
        "list": list_rect, "cards": cards, "card_parts": card_parts, "per_page": per_page, "footer": footer,
        "reset": left[0], "prev": right[0], "next": right[1], "back": right[2],
        "cards_area": cards_area, "card_one_h": card_one_h, "card_chrome_h": card_chrome_h, "desc_w": desc_w, "max_extra": max_extra,
        "leaves": leaves, "inside": inside, "groups": groups,
    }


def achievement_pages(g, line_counts, line_step):
    """Pages of variable-height cards. `line_counts[i]` is how many lines achievement i's description wraps to and `line_step`
    the height of one description line. A card is as high as its rows need (card_chrome_h) plus n line_steps for an n-line description, and never
    below card_one_h (the old minimum). Cards are packed onto a page in order until the next does not fit (at least one per page), so a long description
    makes its card taller and fewer cards fit. Spare room on a page is shared out between its cards, up to max_extra each.
    Returns a list of pages, each a list of (index into line_counts, card rect); an empty list gives one empty page."""
    x, top, w, area_h = g["cards_area"]
    gap = ACH_CARD_GAP
    heights = [min(max(g["card_one_h"], g["card_chrome_h"] + max(1, n) * line_step), max(1, area_h)) for n in line_counts]
    pages, current, used = [], [], 0
    for i, h in enumerate(heights):
        need = h + (gap if current else 0)
        if current and used + need > area_h:
            pages.append(current)
            current, used, need = [], 0, h
        current.append(i)
        used += need
    if current:
        pages.append(current)
    if not pages:
        return [[]]
    result = []
    for indexes in pages:
        natural = sum(heights[i] for i in indexes) + gap * (len(indexes) - 1)
        extra = min(max(0, area_h - natural) // len(indexes), g["max_extra"])
        y, rects = top, []
        for i in indexes:
            h = heights[i] + extra
            rects.append((i, (x, y, w, h)))
            y += h + gap
        result.append(rects)
    return result

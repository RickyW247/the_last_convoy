"""The instructions screen of THE LAST CONVOY. Drawing only; the scroll position is kept here, not in game.py.

The text has five sections (data.instructions_data.PAGE_COUNT). A section that does not fit the window is split by rows (a
paragraph, a control or a how-to-play entry is never cut in half) into further pages headed "... (continued)"; when a section ends
with room left on its page, the next section follows below it on the same page when all of it fits there. So the number of
pages depends on the window size and the text size: _page_spans(size) lists them and instruction_page_count(size) counts them
(paging.clamp_pages stores the count in Game.instructions_total once per frame). Scrolling stays as the last resort for a single
row that is taller than the body."""
import pygame

from widgets import draw_panel

import data.instructions_data as text
from .common import draw_paragraph as _draw_paragraph, SCREEN_BG
from layout_sizes import line_gap
import textscale
from layout import instructions_layout, LINE_H
from textscale import text_k, tpx
from theme import GREEN, MUTED, PANEL, WHITE, YELLOW
from widgets import draw_text, element_font, fit_text, fit_variants, text_in_rect

NO_LIMIT = 10 ** 9   # measuring a page: nothing is cut at the bottom, so the height is the real one


def _ctx(size, body):
    """(heading font, paragraph gap, k) for the page text in font `body` in a window of this size: the heading is the
    element "instructions.heading", the gap grows with the body font, and every fixed offset is multiplied by k (the text size)."""
    return element_font("instructions.heading"), max(5, body.get_linesize() // 2), text_k(*size)


def _controls_single(body, width, k):
    """True when page 2 (keyboard controls) is drawn in ONE column: a half-width column cannot hold the longest key name plus
    about 24 characters of description."""
    column_width = (width - tpx(35, k)) // 2
    widest_key = max((body.size(label)[0] for label, _d in text.CONTROLS_LEFT + text.CONTROLS_RIGHT), default=0)
    return column_width < widest_key + tpx(16, k) + body.size("0")[0] * 24


def _unit_count(page, single):
    """How many rows (units that are never split between pages) section `page` has. Controls: the rows of the two columns side
    by side (or of both lists one after the other when `single`), plus the closing note as the last unit."""
    if page == 0:
        return len(text.MISSION)
    if page == 1:
        rows = len(text.CONTROLS_LEFT) + len(text.CONTROLS_RIGHT) if single else max(len(text.CONTROLS_LEFT), len(text.CONTROLS_RIGHT))
        return rows + 1
    if page == 2:
        return len(text.HOW_TO_PLAY)
    if page == 3:
        return len(text.SURVIVAL_GUIDE)
    return len(text.SURVIVAL_OUTRO)


def _layout_instructions(surface, page, body, rect, columns,
                         secondary=True, top=None, limit=None, ctx=None, span=None):
    """Lay out rows `span` = (first, stop) of instructions section `page` (None: the whole section), or just measure it when
    `surface` is None; returns the y below the last row. A span that does not start at 0 is a continuation page (its heading says
    so, and the intro paragraph of the section is left out). `secondary` is not used any more. `ctx` is _ctx(window size, body)."""
    rect = pygame.Rect(rect)
    top = rect.y if top is None else top
    limit = rect.bottom if limit is None else limit
    start, stop = span if span is not None else (0, None)
    continued = start > 0

    FONT, gap, k = ctx if ctx is not None else (body, max(5, body.get_linesize() // 2), 1.0)   # FONT: the heading
    paragraph_gap = tpx(line_gap("instructions.text"), k)   # layout_sizes.GAPS: extra pixels between the lines of a paragraph

    def draw_paragraph(surface, string, x, y, width, color, font, limit=None):
        """Every paragraph of the page (drawn and measured alike) gets the configured line spacing."""
        return _draw_paragraph(surface, string, x, y, width, color, font, limit, paragraph_gap)
    line = body.get_linesize()
    x, width = rect.x, rect.w

    def heading(value):
        if surface is not None:
            if continued:
                value = fit_variants(FONT, width, (value + " (continued)", value + " (cont.)", value))
            draw_text(surface, fit_text(value, FONT, width), x, top, YELLOW, FONT)

    def paragraphs(items, start_y):
        y = start_y
        for paragraph in items:
            y = draw_paragraph(
                surface, paragraph, x, y, width, WHITE, body, limit
            ) + gap
        return y

    def rows_label_width(items):
        """The label column of a rows page: wide enough for its longest label in the body font (plus a gap), so "Achievements"
        and "Save / Load" are never cut with "...". Only a very narrow window limits it, to 40% of the width."""
        widest = max((body.size(label)[0] for label, _description in items), default=0)
        return min(widest + tpx(16, k), int(width * 0.4))

    def rows(items, start_y, label_width):
        y = start_y
        for label, description in items:
            if surface is not None and y + line <= limit:
                draw_text(
                    surface,
                    fit_text(label, body, label_width - 8),
                    x, y, GREEN, body
                )

            y = draw_paragraph(
                surface,
                description,
                x + label_width,
                y,
                width - label_width,
                WHITE,
                body,
                limit
            ) + gap

        return y

    # SECTION 1: MISSION
    if page == 0:
        heading(text.MISSION_TITLE)
        y = paragraphs(text.MISSION[start:stop], top + tpx(38, k))
        return y - gap

    # SECTION 2: KEYBOARD CONTROLS (two columns, or one column when the window is too narrow for two)
    if page == 1:
        heading(text.CONTROLS_TITLE)

        column_gap = tpx(35, k)
        column_width = (width - column_gap) // 2
        single = _controls_single(body, width, k)
        total = _unit_count(1, single)
        row_count = total - 1                                   # the last unit is the closing note
        end = total if stop is None else min(stop, total)
        rows_end = min(end, row_count)
        note_here = end >= total
        if single:
            column_width = width

        def key_width(items):
            """The key column of one control column: wide enough for its longest key name in the body font (plus a gap), so
            SHIFT+TAB, LEFT / RIGHT and ENTER / SPACE are never cut with "...". Only a very narrow column limits it, to
            two thirds of the column so the descriptions keep some room."""
            widest = max((body.size(label)[0] for label, _description in items), default=0)
            return min(widest + tpx(16, k), column_width * 2 // 3)

        def control_column(items, column_x, label_width):
            y = top + tpx(42, k)

            for label, description in items:
                if surface is not None and y + line <= limit:
                    draw_text(
                        surface,
                        fit_text(label, body, label_width - 5),
                        column_x, y, GREEN, body
                    )

                y = draw_paragraph(
                    surface,
                    description,
                    column_x + label_width,
                    y,
                    column_width - label_width,
                    WHITE,
                    body,
                    limit
                ) + gap

            return y

        if single:
            items = (text.CONTROLS_LEFT + text.CONTROLS_RIGHT)[start:rows_end]
            y = control_column(items, x, key_width(text.CONTROLS_LEFT + text.CONTROLS_RIGHT))
            has_rows = bool(items)
        else:
            left = text.CONTROLS_LEFT[start:rows_end]
            right = text.CONTROLS_RIGHT[start:rows_end]
            y = max(control_column(left, x, key_width(text.CONTROLS_LEFT)),
                    control_column(right, x + column_width + column_gap, key_width(text.CONTROLS_RIGHT)))
            has_rows = bool(left or right)

        if note_here:
            y = draw_paragraph(
                surface,
                text.CONTROLS_NOTE,
                x, (y + gap) if has_rows else top + tpx(42, k), width, MUTED, body, limit
            )
            return y

        return y - gap

    # SECTION 3: HOW TO PLAY
    if page == 2:
        heading(text.HOW_TO_PLAY_TITLE)
        y = top + tpx(38, k)
        if not continued:
            y = draw_paragraph(surface, text.HOW_TO_PLAY_INTRO, x, y, width, WHITE, body, limit) + gap

        y = rows(text.HOW_TO_PLAY[start:stop], y, rows_label_width(text.HOW_TO_PLAY))
        return y - gap

    # SECTION 4: SURVIVAL GUIDE
    if page == 3:
        heading(text.SURVIVAL_TITLE)
        y = top + tpx(38, k)
        if not continued:
            y = draw_paragraph(surface, text.SURVIVAL_INTRO, x, y, width, WHITE, body, limit) + gap

        y = rows(text.SURVIVAL_GUIDE[start:stop], y, rows_label_width(text.SURVIVAL_GUIDE))
        return y - gap

    # SECTION 5: FINAL ADVICE
    if page == 4:
        heading(text.SURVIVAL_CONTINUED_TITLE)
        y = paragraphs(text.SURVIVAL_OUTRO[start:stop], top + tpx(38, k))
        return y - gap


# Scroll position of the instructions page, kept here (not in game.py): the page it belongs to and the pixels.
_INSTRUCTIONS_SCROLL = {"page": 0, "y": 0}


_PLAN_CACHE = {}
_PAGES_CACHE = {}
textscale.on_change(_PLAN_CACHE.clear)   # the plans and the pages depend on the text-size level
textscale.on_change(_PAGES_CACHE.clear)


SCROLL_STEP = 3 * LINE_H


def _section_gap(ctx):
    """The space between the end of one section and the heading of the next on the same page: GAPS["instructions.section"] of
    layout_sizes.py (24 px at Normal, one empty line), times the text-size factor k."""
    return tpx(line_gap("instructions.section"), ctx[2]) if line_gap("instructions.section") else 0


def _layout_page(surface, segments, body, rect, columns, top, ctx, limit=None):
    """Lay out (or, with `surface` None, measure) one page: its `segments` [(section, first row, stop row, is a continuation)] one
    below the other, a section gap between them. `top` is where the first one starts. Returns the y below the last segment."""
    y = top
    end = top
    for index, (section, first, stop, _continued) in enumerate(segments):
        if index:
            y = end + _section_gap(ctx)
        end = _layout_instructions(surface, section, body, rect, columns, True, top=y,
                                   limit=NO_LIMIT if surface is None else limit, ctx=ctx, span=(first, stop))
    return end


def _page_spans(size):
    """[page, ...] for every page of the instructions in a window of this size; a page is a tuple of segments
    (section, first row, stop row, is a continuation). Rows are added to a page while it still fits the body; a section that
    ends with room to spare is followed on the same page by the next section only when ALL of that section fits there, else the
    next section starts a new page (every page holds at least one row). Cached per window size (and cleared when the text size changes)."""
    size = tuple(size)
    spans = _PAGES_CACHE.get(size)
    if spans is None:
        g = instructions_layout(*size)
        body_rect, columns = g["body"], g["columns"]
        top0 = body_rect[1]
        bottom = body_rect[1] + body_rect[3]
        font = element_font("instructions.text")   # follows the text-size setting
        ctx = _ctx(size, font)
        spans = []
        current, end = [], top0   # the segments of the page being filled, and the y below the last one
        for section in range(text.PAGE_COUNT):
            single = _controls_single(font, body_rect[2], ctx[2]) if section == 1 else False
            total = _unit_count(section, single)
            first = 0
            while first < total:
                start_y = end + _section_gap(ctx) if current else top0

                def measure(stop, start_y=start_y, first=first):
                    return _layout_instructions(None, section, font, body_rect, columns, True, top=start_y, limit=NO_LIMIT,
                                                ctx=ctx, span=(first, stop))

                if current and measure(total) > bottom:   # the whole section does not fit under the one above: a new page
                    spans.append(tuple(current))
                    current, end = [], top0
                    continue
                stop = first + 1
                seg_end = measure(stop)
                while stop < total:
                    longer = measure(stop + 1)
                    if longer > bottom:
                        break
                    stop, seg_end = stop + 1, longer
                current.append((section, first, stop, first > 0))
                end = seg_end
                first = stop
                if first < total:   # the section goes on: the rest needs the next page
                    spans.append(tuple(current))
                    current, end = [], top0
        if current:
            spans.append(tuple(current))
        if len(_PAGES_CACHE) > 32:
            _PAGES_CACHE.clear()
        _PAGES_CACHE[size] = spans
    return spans


def instruction_page_count(size):
    """How many pages the instructions have in a window of this size (paging.clamp_pages keeps Game.instructions_total at it)."""
    return len(_page_spans(size))


def _instructions_plan(size, page):
    """(body font, True, pixels of overflow) for instructions page number `page` in a window of this size.

    The page text is always the element "instructions.text" (it never shrinks to fit). Pages are split by rows (_page_spans), so
    the overflow is only more than 0 when a single row is taller than the body: then the page scrolls. Cached per window size
    and page."""
    key = (size, page)
    plan = _PLAN_CACHE.get(key)
    if plan is None:
        g = instructions_layout(*size)
        body, columns = g["body"], g["columns"]
        bottom = body[1] + body[3]
        font = element_font("instructions.text")
        spans = _page_spans(size)
        segments = spans[max(0, min(page, len(spans) - 1))]
        over = _layout_page(None, segments, font, body, columns, body[1], _ctx(size, font)) - bottom
        plan = (font, True, max(0, over))
        if len(_PLAN_CACHE) > 32:
            _PLAN_CACHE.clear()
        _PLAN_CACHE[key] = plan
    return plan


def scroll_instructions(game, size, delta):
    """Scroll the instructions page by `delta` pixels (positive = down), within what overflows. Returns the offset."""
    page = game.instructions_page
    _font, _secondary, over = _instructions_plan(tuple(size), page)
    scroll = _INSTRUCTIONS_SCROLL
    if scroll["page"] != page:
        scroll["page"], scroll["y"] = page, 0
    scroll["y"] = max(0, min(over, scroll["y"] + delta))
    return scroll["y"]


def reset_instructions_scroll():
    """Put the instructions page back at its top; called whenever that screen is opened or left."""
    _INSTRUCTIONS_SCROLL.update(page=0, y=0)


def draw_instructions_screen(surface, game, buttons):
    """The player instructions: five sections, each split over as many pages as the window needs (see _page_spans).

    Every page uses the "instructions.text" size. Pages are split by rows, so the text normally fits; only a single row taller
    than the window scrolls, with the mouse wheel or the PageUp / PageDown / Home / End keys (Up / Down turn the pages, Left /
    Right move the focus). Text is never drawn outside the body.
    """
    size = tuple(surface.get_size())
    g = instructions_layout(*size)
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    spans = _page_spans(size)
    page = max(0, min(game.instructions_page, len(spans) - 1))
    segments = spans[page]
    body_rect, columns = g["body"], g["columns"]
    font, secondary, over = _instructions_plan(size, page)
    offset = scroll_instructions(game, size, 0) if over else 0
    if not over:
        _INSTRUCTIONS_SCROLL.update(page=page, y=0)

    title = pygame.Rect(g["title"])
    heading_font = element_font("instructions.title")
    hint_font = element_font("instructions.hint")
    page_font = element_font("instructions.page")
    text_in_rect(surface, "INSTRUCTIONS", title, WHITE, heading_font)
    room = title.w - heading_font.size("INSTRUCTIONS")[0] - 16
    if over:
        hints = ("Up / Down: change page    PgUp / PgDn: scroll", "PgUp / PgDn: scroll")
        if hint_font.get_linesize() <= title.h and room > 0:   # a hint too wide for even the short wording is left out
            hint = fit_variants(hint_font, room, hints)
            if hint_font.size(hint)[0] <= room:
                text_in_rect(surface, hint, title, YELLOW, hint_font, "right")
    page_label = f"Page {page + 1} / {len(spans)}"
    text_in_rect(surface, page_label, g["page"], MUTED, page_font, "right")

    old_clip = surface.get_clip()
    surface.set_clip(pygame.Rect(body_rect))
    _layout_page(surface, segments, font, body_rect, columns, body_rect[1] - offset, _ctx(size, font),
                 limit=body_rect[1] + body_rect[3] if not over else body_rect[1] + body_rect[3] + offset + 400)
    surface.set_clip(old_clip)
    if over and offset < over:   # the page scrolls and there is more below: a note on the button row, left of PREVIOUS PAGE
        prev = pygame.Rect(g["prev"])
        left = body_rect[0]
        room = prev.x - 16 - left
        more_font = element_font("instructions.page")
        more = fit_variants(more_font, room, ("Scroll down for more ▼", "Scroll for more"))
        if room > 0 and more_font.size(more)[0] <= room:   # one that does not fit even in the short wording is left out
            text_in_rect(surface, more, (left, prev.y, room, prev.h), YELLOW, more_font)
    for button in buttons:
        button.draw(surface)

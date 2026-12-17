"""Where every line of the credits screen goes (shared by the drawing, ui/credits_screen.py, and by the buttons that make
the links clickable, buttons.py). Needs the fonts (theme) but never draws anything.

The text is laid out in two columns (one full-width column in a portrait window or one too narrow for two, MIN_COLUMN_CHARS),
and nothing is ever left out: the lines flow down the first column, then the second, then on to the next PAGE. A
section that fits in a column is kept whole (it moves to the next column / page instead of being split); a section that is taller than a column is split between ENTRIES (a title, its author and its
links stay together), only an entry taller than a column is split between lines, and a heading never ends a column
on its own. When there is more than one page the bottom strip of the text area is reserved for the page
indicator (credits_footer).

credits_items(width, height) returns the lines of the page that is open now (the page number is kept here, like the
instructions' scroll position is kept in ui/instructions_screen.py), so buttons.py makes buttons only for the links that are
on screen. Turn pages with turn_credits_page; reset_credits_page puts the credits back on page 1.
"""
from functools import lru_cache
from typing import NamedTuple

import data.credits_data
import textscale
from layout import credits_layout
from layout_sizes import line_gap
from textscale import tpx
from widgets import element_font, wrap_pixels

HEADING_SPACE, LINE_SPACE, ENTRY_SPACE, COLUMN_GAP = 22, 8, 22, 30   # pixels (default text size) above a heading / a line / a new entry, between the two columns
LINK_GAP = 3   # pixels above a link that follows a line or another link: it hugs the text it belongs to, while ENTRY_SPACE separates entries
               # (the gap between a link and its underline, GAPS["credits.link_underline"], is added to it: the underline hangs below the link)
FOOTER_PAD = 12                                      # pixels between the last credits line and the page indicator
MIN_COLUMN_CHARS = 24                                # below this many characters per column the credits use one column instead of two
WRAP_GAP = 4                                         # pixels above the next wrapped part of one line, and above a "by Author" line under its title


def _fonts():
    """The font of each kind of credits line, from layout_sizes.py: headings use credits.section, plain lines and links
    credits.text. The sizes never change to fit: a line is wrapped, or cut with "..." when drawn."""
    text = element_font("credits.text")
    return {"heading": element_font("credits.section"), "text": text, "link": text}


class CreditsLine(NamedTuple):
    """One drawn line: its text, kind ("heading", "text" or "link"), font, rectangle and, for a link, its address.
    `muted_from` is the index in `text` where the muted "by Author" part starts (None: the whole line has one colour;
    0: the whole line is muted, e.g. the second line of an author)."""
    text: str
    kind: str
    font: object
    rect: tuple
    url: object
    muted_from: object = None


def _line_parts(line, kind, font, col_w):
    """The drawn parts of one credits line as (text, muted_from, tight) tuples; `tight` parts sit close under the part
    before them (a wrapped continuation, or the author under the title). "Title by Author" stays on one line when it
    fits, with the author muted; otherwise the title and the author are wrapped separately, so a break never lands
    between "by" and the name and a name is never left alone on a line."""
    if kind == "text":
        title, sep, author = str(line).rpartition(" by ")
        if sep and title and author:
            if font.size(str(line))[0] <= col_w:
                return [(str(line), len(title) + 1, False)]
            parts = [(t, None, i > 0) for i, t in enumerate(wrap_pixels(title, font, col_w))]
            return parts + [(t, 0, True) for t in wrap_pixels("by " + author, font, col_w)]
    return [(t, None, i > 0) for i, t in enumerate(wrap_pixels(line, font, col_w))]


def _sections(col_w, fonts, k=1.0):
    """Every credits section as a list of (text, kind, spacing above, url, entry, muted_from), the heading first. The
    spacings are multiplied by k, the text-size factor, like the fonts. `entry` numbers the entries of a section: a text
    line after a link starts a new one (the heading, a section-wide licence link and the first entry are entry 0), and
    an entry is never split between two columns or pages."""
    sections = []
    for heading, lines in data.credits_data.CREDITS:
        section = [(heading, "heading", tpx(HEADING_SPACE, k), None, 0, None)]
        entry, seen_text = 0, False
        for line in lines:
            url = getattr(line, "url", None)   # a credits_data.Link carries its address
            kind = "link" if url else "text"
            after_link = section[-1][1] == "link"
            if kind == "text":
                if seen_text and after_link:
                    entry += 1
                seen_text = True
            for i, (part, muted_from, tight) in enumerate(_line_parts(line, kind, fonts[kind], col_w)):
                if i == 0 and not tight:
                    if kind == "link":
                        gap = LINK_GAP + line_gap("credits.link_underline") if section[-1][1] != "heading" else LINE_SPACE   # a link hugs the line above it, with room for the previous link's underline
                    elif after_link:
                        gap = ENTRY_SPACE   # a new entry after the previous one's links: clearly further than LINK_GAP
                    else:
                        gap = LINE_SPACE
                else:
                    gap = WRAP_GAP
                section.append((part, kind, tpx(gap, k), url, entry, muted_from))
        sections.append(section)
    return sections


def _paginate(tx, ty, tw, th, size, k):
    """All pages (a tuple of tuples of CreditsLine) for a text area of this size, in the fonts of credits.section and credits.text
    (layout_sizes.py; they follow the text-size setting, not the window size)."""
    fonts = _fonts()
    two_w = (tw - tpx(COLUMN_GAP, k)) // 2
    # A narrow window (portrait, or two columns would be under MIN_COLUMN_CHARS characters wide) gets ONE column at the full width.
    portrait = size[0] <= size[1]    # a window taller than it is wide is narrow whatever its pixel width
    cols = 2 if not portrait and two_w >= fonts["text"].size("0" * MIN_COLUMN_CHARS)[0] else 1
    col_w = two_w if cols == 2 else tw
    heights = {kind: font.get_linesize() for kind, font in fonts.items()}   # a heading and a plain line may differ in height

    pages = [[[] for _ in range(cols)]]   # pages -> columns (one or two) -> items
    pos = {"col": 0, "used": 0}      # where the next item goes: column of the last page, pixels used in it

    top = tpx(HEADING_SPACE, k)      # the space above the first item of every column, so the columns start level

    def need(item):
        return heights[item[1]] + item[2]

    def advance():
        if pos["col"] < cols - 1:
            pos["col"] += 1
        else:
            pages.append([[] for _ in range(cols)])
            pos["col"] = 0
        pos["used"] = 0

    def add(item):
        if pos["used"] == 0:
            item = item[:2] + (top,) + item[3:]
        pages[-1][pos["col"]].append(item)
        pos["used"] += need(item)

    for section in _sections(col_w, fonts, k):
        total = sum(need(item) for item in section)
        if pos["used"] > 0 and pos["used"] + total > th and total <= th:
            advance()   # it fits a whole column, just not this one: keep the section together
        entries = []
        for item in section:   # an entry (see _sections) is kept together too
            if entries and entries[-1][0][4] == item[4]:
                entries[-1].append(item)
            else:
                entries.append([item])
        for group in entries:
            group_total = sum(need(item) for item in group)
            if pos["used"] > 0 and pos["used"] + group_total > th and group_total <= th:
                advance()   # the entry fits a whole column, just not what is left of this one
            for index, item in enumerate(group):
                keep = need(item)
                if item[1] == "heading" and index + 1 < len(group):
                    keep += need(group[index + 1])   # a heading stays with its first line
                if pos["used"] > 0 and pos["used"] + keep > th:
                    advance()   # an entry taller than a column is split between lines (an empty column always takes the item)
                add(item)

    result = []
    for columns in pages:
        placed = []
        for index, items in enumerate(columns):
            x = tx + index * (col_w + tpx(COLUMN_GAP, k))
            y = ty
            for text, kind, spacing, url, _entry, muted_from in items:
                y += spacing
                font, line_h = fonts[kind], heights[kind]
                if kind == "link":
                    w = min(col_w, font.size(text)[0])
                    rect = (x + (col_w - w) // 2, y, w, line_h)
                else:
                    rect = (x, y, col_w, line_h)
                placed.append(CreditsLine(text, kind, font, rect, url, muted_from))
                y += line_h
        result.append(tuple(placed))
    return tuple(result)


@lru_cache(maxsize=8)
def credits_pages(width, height):
    """(pages, footer) for a window of this size: every page's CreditsLine tuple, and the rectangle for the page
    indicator (None when everything fits on one page)."""
    layout = credits_layout(width, height)
    tx, ty, tw, th = layout["text"]
    size, k = (width, height), layout["k"]
    pages = _paginate(tx, ty, tw, th, size, k)
    if len(pages) == 1:
        return pages, None
    # The page indicator uses the credits.page font, so its row is that font's line height.
    footer_h = element_font("credits.page").get_linesize() + FOOTER_PAD
    pages = _paginate(tx, ty, tw, max(0, th - footer_h), size, k)
    return pages, (tx, ty + th - footer_h + FOOTER_PAD, tw, footer_h - FOOTER_PAD)


# ---- the page that is open (kept here, not in game.py) ----
_CREDITS_PAGE = {"page": 0}


def credits_page_count(width, height):
    return len(credits_pages(width, height)[0])


def credits_page_index(width, height):
    """The open page (0-based), kept inside the pages this window size has."""
    last = credits_page_count(width, height) - 1
    _CREDITS_PAGE["page"] = max(0, min(last, _CREDITS_PAGE["page"]))
    return _CREDITS_PAGE["page"]


def credits_footer(width, height):
    """The rectangle of the page indicator, or None when the credits fit on one page."""
    return credits_pages(width, height)[1]


def credits_items(width, height):
    """The CreditsLine tuple of the open credits page in a window of this size. Plain lines and headings span their
    column (to be drawn centred); a link's rectangle is just as wide as its text, so only the text is clickable."""
    return credits_pages(width, height)[0][credits_page_index(width, height)]


def turn_credits_page(size, step):
    """Turn the credits by `step` pages (negative = back), stopping at the first and last page; a huge step jumps to
    an end. Returns True when the page changed."""
    before = credits_page_index(*size)
    _CREDITS_PAGE["page"] = before + step
    return credits_page_index(*size) != before


def reset_credits_page():
    """Put the credits back on page 1; called whenever that screen is opened or left."""
    _CREDITS_PAGE["page"] = 0


credits_items.cache_clear = credits_pages.cache_clear   # old callers / tests that clear credits_items' cache
textscale.on_change(credits_pages.cache_clear)          # the credits layout follows the text-size setting

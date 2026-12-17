"""The credits screen of THE LAST CONVOY. Drawing only; the lines are placed by credits_items.credits_items (one page
at a time: PgUp / PgDn or the mouse wheel turn the pages) and the links are clickable through the buttons buttons.py
builds from the same placement."""
import pygame

import data.credits_data
from credits_items import credits_footer, credits_items, credits_page_count, credits_page_index
from layout import credits_layout
from layout_sizes import line_gap
import textscale
from textscale import tpx
from theme import MUTED, PANEL, SCREEN_BG, WHITE, YELLOW
from widgets import PIX, draw_frame, draw_heading, draw_panel, element_font, text_in_rect, text_surface

LINK = (120, 190, 255)         # link text; always underlined, so the colour is never the only cue
LINK_HOVER = (190, 225, 255)   # a link under the mouse pointer
PAGE_HINTS = ("PgUp / PgDn: turn page", "PgUp / PgDn")   # the key hint after the page number, longest first


def _draw_title_and_author(surface, line, rect):
    """A "Title by Author" line (or an author's second line) centred as a whole, the title white and the muted part
    (credits_items.CreditsLine.muted_from) in MUTED, so each entry reads title -> author -> link."""
    font, text, start = line.font, line.text, line.muted_from
    total = font.size(text)[0]
    if total > rect.w:   # too wide (a single very long word): the plain, shortened line
        text_in_rect(surface, text, line.rect, WHITE, font, "center")
        return
    head, tail = text[:start], text[start:]
    x = rect.x + (rect.w - total) // 2
    if head.strip():
        image = text_surface(head, font, WHITE)
        surface.blit(image, (x, rect.y + (rect.h - image.get_height()) // 2))
    image = text_surface(tail, font, MUTED)
    surface.blit(image, (x + font.size(head)[0], rect.y + (rect.h - image.get_height()) // 2))


def _draw_page_footer(surface, size, footer):
    """The page indicator: "Page 1 / 3" (credits.page), then the key hint (credits.hint), the two centred together in the
    footer. The longest hint that fits the room left is shown; when none fits, only the page number. Neither font changes
    size to fit; a page number wider than the footer is cut with "..." by text_in_rect."""
    label = f"Page {credits_page_index(*size) + 1} / {credits_page_count(*size)}"
    tiny, font = element_font("credits.hint"), element_font("credits.page")
    label_w = min(font.size(label)[0], footer[2])
    gap = font.size("    ")[0]
    room = footer[2] - label_w - gap
    hint = next((h for h in PAGE_HINTS if tiny.size(h)[0] <= room), None)
    hint_w = tiny.size(hint)[0] if hint else 0
    x = footer[0] + (footer[2] - label_w - (gap + hint_w if hint else 0)) // 2
    text_in_rect(surface, label, (x, footer[1], label_w, footer[3]), MUTED, font)
    if hint:
        text_in_rect(surface, hint, (x + label_w + gap, footer[1], hint_w, footer[3]), MUTED, tiny)


def draw_credits_screen(surface, game, buttons):
    """Credits in two columns, over as many pages as the text needs: headings, plain lines and links (underlined,
    lighter under the pointer, outlined when the keyboard focus is on them), a page indicator, then BACK. Link buttons are not drawn as buttons: the text is the link."""
    size = surface.get_size()
    g = credits_layout(*size)
    surface.fill(SCREEN_BG)
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_heading(surface, data.credits_data.CREDITS_TITLE, g["header"], element="credits.heading")

    mouse = pygame.mouse.get_pos()
    thickness = 2 if textscale.text_level() == "Extra large" else 1   # a 1 px line is too thin next to 32 px text
    drop = tpx(line_gap("credits.link_underline"), g["k"]) if line_gap("credits.link_underline") else 0   # extra gap under the text (layout_sizes.py)
    focused = {tuple(b.rect) for b in buttons if b.focused and b.enabled}
    for line in credits_items(*size):
        rect = pygame.Rect(line.rect)
        if line.kind == "heading":
            color = YELLOW
        elif line.kind == "link":
            color = LINK_HOVER if rect.collidepoint(mouse) else LINK
        else:
            color = WHITE
        if line.kind == "text" and line.muted_from is not None:
            _draw_title_and_author(surface, line, rect)
        else:
            text_in_rect(surface, line.text, line.rect, color, line.font, "center")
        if line.kind == "link":
            y = rect.bottom - 2 + drop
            surface.fill(color, (rect.x, y, rect.w, thickness))   # the same pixels as a 1 px draw.line from x to right - 1
            if tuple(rect) in focused:
                frame = rect.inflate(10, 4)
                frame.h += drop   # reaches down past the lowered underline
                draw_frame(surface, frame, YELLOW, PIX)   # thin and only 2 px taller each side: it never covers the line above

    footer = credits_footer(*size)
    if footer:   # more than one page: which one this is, and how to turn it
        _draw_page_footer(surface, size, footer)

    for button in buttons:
        if getattr(button, "url", None) is None:
            button.draw(surface)

"""The SCAVENGE popup of THE LAST CONVOY: every site of the current stop. A click or 1-9 selects a site (its row gets
an outline); the SCAVENGE button confirms and searches it. Drawing only."""
import pygame

from widgets import PIX, draw_frame, draw_panel

from .site_map import draw_site_map

from layout_sizes import line_gap
from layout import site_popup_layout
from data.map_data import SITES
from textscale import text_k, tpx
from theme import MUTED, PANEL, WHITE, YELLOW

from widgets import draw_heading, draw_lines, element_font, fit_paragraph, fit_variants, text_in_rect


def draw_site_popup(surface, game, buttons):
    """Draw the popup straight onto the (already dimmed) window from site_popup_layout, with the given buttons
    (one per site, then SCAVENGE and CANCEL; see buttons.make_site_buttons). The selected site's row is outlined and
    its description is drawn brighter. Every description uses the scavenge.detail font; one that is too long for its
    row ends in "..." (the font never shrinks)."""
    sites = game.current_sites()
    g = site_popup_layout(*surface.get_size(), len(sites))
    draw_panel(surface, g["panel"], PANEL, 1)
    draw_frame(surface, g["panel"], YELLOW, 2 * PIX)
    draw_heading(surface, "SEARCH WHICH SITE?", g["title"], YELLOW, None, "center", element="scavenge.heading")

    chosen = game.selected_site if 0 <= game.selected_site < len(sites) else -1   # -1: nothing chosen yet (no outline, no dimming)
    if g["map"] is not None:   # the minimap above the rows (dropped by the layout when the window is too small)
        draw_site_map(surface, g["map"], game.current_stop().get("name", ""), sites, chosen)

    font = element_font("scavenge.detail")
    gap = tpx(line_gap("scavenge.detail"), text_k(*surface.get_size()))   # layout_sizes.GAPS
    step = font.get_linesize() + gap
    for i, (site, rect) in enumerate(zip(sites, g["details"])):
        x, y, w, h = rect
        _font, lines = fit_paragraph(SITES[site]["detail"], (font,), w, h, line_gap=gap)   # too long: the last line ends in "..."
        top = y + max(0, (h - len(lines) * step) // 2)
        draw_lines(surface, lines, (x, top, w, h), font, WHITE if i == chosen else MUTED, "left", gap)
        if i == chosen:
            row = pygame.Rect(g["sites"][i]).union(pygame.Rect(rect)).inflate(8, 4)
            draw_frame(surface, row, WHITE, 2 * PIX)
    for button in buttons:
        button.draw(surface)
    tiny = element_font("scavenge.hint")
    hint = fit_variants(tiny, g["hint"][2], (
        "1-9: pick a site   |   Tab or arrows: move   |   ENTER: select / scavenge   |   ESC: cancel",
        "1-9: pick | Tab: move | ENTER: select | ESC: cancel",
        "ESC: cancel"))
    text_in_rect(surface, hint, g["hint"], MUTED, tiny, "center")

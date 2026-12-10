"""The loading screen shown between the difficulty screen / LOAD GAME and the convoy, while the run's sounds are read. Drawing only."""
import pygame

from layout import menu_layout
from textscale import text_k, tpx
from theme import CARD_BG, GREEN, MUTED, SCREEN_BG, WHITE
from widgets import draw_bar, draw_panel, element_font, text_in_rect
from .screens import draw_brand


# (share of the waiting time, bar) corners: the bar climbs, stalls, jumps and stalls again, like real loading, then fills.
_STUTTER = ((0.0, 0.0), (0.14, 0.11), (0.30, 0.11), (0.38, 0.42), (0.58, 0.42), (0.66, 0.71), (0.82, 0.71), (0.88, 0.93), (0.95, 0.93), (1.0, 1.0))


def stutter(share):
    """The bar position for `share` (0.0 - 1.0) of the minimum loading time: not a straight line but short climbs and pauses."""
    share = max(0.0, min(1.0, share))
    for (x0, y0), (x1, y1) in zip(_STUTTER, _STUTTER[1:]):
        if share <= x1:
            return y0 + (y1 - y0) * (share - x0) / (x1 - x0)
    return 1.0


def draw_loading(surface, progress):
    """The game's logo and name, LOADING GAME and a progress bar in a panel (progress 0.0 - 1.0)."""
    size = surface.get_size()
    width, height = size
    k = text_k(width, height)
    surface.fill(SCREEN_BG)
    draw_brand(surface, menu_layout(width, height)["hud"], element="brand.text")
    share = max(0.0, min(1.0, progress))
    panel_w = min(int(width * 0.7), tpx(560, k))
    panel = pygame.Rect(0, 0, panel_w, tpx(110, k))
    panel.center = (width // 2, height // 2 + tpx(20, k))
    draw_panel(surface, panel, CARD_BG, -1)
    pad = tpx(18, k)
    inner = panel.inflate(-2 * pad, -2 * pad)
    title_font, percent_font = element_font("loading.title"), element_font("loading.percent")
    row = max(title_font.get_linesize(), percent_font.get_linesize()) + 4
    text_in_rect(surface, "LOADING GAME", (inner.x, inner.y, inner.w, row), WHITE, title_font)
    text_in_rect(surface, "%d%%" % round(share * 100), (inner.x, inner.y, inner.w, row), MUTED, percent_font, "right")
    bar_h = tpx(24, k)
    draw_bar(surface, inner.x, inner.bottom - bar_h, inner.w, bar_h, share, 1.0, GREEN)

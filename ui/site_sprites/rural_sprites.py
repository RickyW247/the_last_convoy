"""Countryside sprites of the SCAVENGE minimap: the orchard. Drawn for a 100x70 block (scaled for other sizes) and registered with @register_look."""
import random

import pygame

from theme import GREEN
from .common_sprites import _body, _lawn_rows, _ribbed_roof, _scale, _shade
from .palette_sprites import (
    GLASS, RED_BRIGHT, STEEL_DARK, ROOF_GREY, DIRT, POST_BROWN, BROWN_DARK, CAR_GOLD, SILVER, FENCE_BROWN)
from .registry_sprites import register_look


@register_look("orchard", GREEN)
def _draw_orchard(surface, rect, accent):
    """An orchard from above, on the striped green lawn: a wooden fence round it (open along the bottom), rows of fruit trees planted on
    every second lawn stripe and staggered by half a step, a dirt track along the bottom edge (flush with it, so it meets the road) with a
    pickup loaded with crates, and a packing shed with a ribbed roof, a dirt yard and a stack of crates at the bottom right."""
    x0, y0, w, h = rect
    k = _scale(rect)
    pygame.draw.rect(surface, _shade(accent, 0.5), rect)
    _lawn_rows(surface, rect, accent)
    # the dirt track along the bottom edge
    th = max(6, int(8 * k))
    track = pygame.Rect(x0, y0 + h - th, w, th)
    pygame.draw.rect(surface, _shade(DIRT, 0.8), track)
    # the fence: a thin rail with a post every 5px along the top and both sides, down to the track (the shelter's fence, in the same colours)
    fence = pygame.Rect(x0 + 3, y0 + 3, w - 6, track.y - (y0 + 3))
    rail = FENCE_BROWN
    pygame.draw.line(surface, rail, (fence.x, fence.y), (fence.right - 1, fence.y), 1)
    pygame.draw.line(surface, rail, (fence.x, fence.y), (fence.x, fence.bottom - 1), 1)
    pygame.draw.line(surface, rail, (fence.right - 1, fence.y), (fence.right - 1, fence.bottom - 1), 1)
    for fx in range(fence.x, fence.right, 5):
        pygame.draw.rect(surface, POST_BROWN, (fx, fence.y - 1, 2, 2))
    for fy in range(fence.y, fence.bottom - 1, 5):
        pygame.draw.rect(surface, POST_BROWN, (fence.x - 1, fy, 2, 2))
        pygame.draw.rect(surface, POST_BROWN, (fence.right - 1, fy, 2, 2))
    # the packing shed at the bottom right, its yard of dirt down to the track, and a stack of crates beside it
    sw, sh = max(18, int(26 * k)), max(11, int(15 * k))
    shed = pygame.Rect(fence.right - 3 - sw, track.y - 4 - sh, sw, sh)
    yard = pygame.Rect(shed.x - 11, shed.bottom - 9, shed.w + 11 - 2, track.y - (shed.bottom - 9))
    pygame.draw.rect(surface, _shade(DIRT, 0.9), yard)
    pygame.draw.rect(surface, _shade(ROOF_GREY, 0.5), shed)
    _ribbed_roof(surface, shed, 2, ROOF_GREY, SILVER, 3)
    pygame.draw.rect(surface, STEEL_DARK, (shed.centerx - 3, shed.bottom - 3, 6, 3))   # the open door in the front wall
    for cx, cy in ((yard.x + 1, yard.y + 5), (yard.x + 5, yard.y + 5), (yard.x + 3, yard.y + 2)):
        pygame.draw.rect(surface, BROWN_DARK, (cx, cy, 4, 3))
        pygame.draw.line(surface, DIRT, (cx, cy), (cx + 3, cy), 1)
    # a pickup on the track, nose right, with crates on its bed
    tx, ty, tw, thh = yard.x - 18, track.y + 1, 14, th - 2
    if tx > x0 + 3:
        _body(surface, pygame.Rect(tx, ty, tw, thh), CAR_GOLD)
        surface.fill(BROWN_DARK, (tx + 2, ty + 2, 6, max(1, thh - 4)))
        surface.fill(GLASS, (tx + tw - 4, ty + 2, 1, max(1, thh - 4)))
    # the trees (round crowns, lighter than the lawn): a row on every second lawn stripe, staggered, left clear of the shed and the yard
    r = 3 if k >= 0.75 else 2
    pitch = max(2 * r + 4, int(12 * k))
    keep = shed.inflate(6, 6).union(yard.inflate(2, 2))
    rg, crown = random.Random(7), _shade(accent, 1.1)
    row, y = 0, y0 + 9   # the lawn stripes are at y0 + 3 + 6n
    while y + r + 1 <= track.y - 2:
        x = fence.x + 5 + r + (pitch // 2 if row % 2 else 0)
        while x + r + 1 <= fence.right - 5:
            if not keep.colliderect((x - r, y - r, 2 * r + 1, 2 * r + 1)):
                pygame.draw.circle(surface, crown, (x, y), r)
                pygame.draw.circle(surface, _shade(accent, 1.5), (x - 1, y - 1), 1)
                if r == 3 and rg.random() < 0.7:   # a red fruit on most of the bigger trees
                    dx, dy = rg.choice(((1, 0), (0, 1), (1, 1), (-1, 1), (1, -1)))
                    surface.fill(RED_BRIGHT, (x + dx, y + dy, 1, 1))
            x += pitch
        y += 12
        row += 1

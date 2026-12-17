"""Shops and car parks of the SCAVENGE minimap: supermarket, mall, convenience store, hardware store, pharmacy and parking garage. Each is drawn for
a 100x70 block (scaled for other sizes) and registered with @register_look."""
import random

import pygame

from theme import BLUE, GREEN, ORANGE, ROAD, WHITE
from .common_sprites import _fill_bays, _lawn_rows, _outline, _pixel_text, _ribs, _roofed, _shade, _stripe_ground, _tarmac
from .palette_sprites import (
    GLASS, GLASS_BLUE, GLASS_SHINE, RED_SIGN, WHITE_WALL, WHITE_BODY, MARKING_WHITE, LINE_WHITE, STEEL_DARK, STEEL, STEEL_LIGHT, SLATE, SILVER,
    ROOF_GREY, CHARCOAL, TREE_GREEN, GRASS, GRASS_BLADE, GRAVEL, CONCRETE, STONE, TAN, CAR_RED, CAR_BLUE, CAR_GREEN, CAR_GOLD, VEHICLE_WHITE, TAUPE,
    SHRUB_GREEN, GREIGE, STONE_PALE, TIMBER, TIMBER_DEEP, ORANGE_SIGN, STEEL_PALE, GREEN_DEEP, GREEN_DARK, BUSH_GREEN, SAND, CONCRETE_COOL,
    ROOF_COOL, GLASS_PALE, BRICK, ICE_WHITE, SIGN_GREEN, MINT, TIMBER_PALE)
from .registry_sprites import register_look


def _tree(surface, x, y):
    """A small tree: a round crown with a lighter highlight up and to the left."""
    pygame.draw.circle(surface, TREE_GREEN, (x, y), 3)
    pygame.draw.circle(surface, (56, 116, 64), (x - 1, y - 1), 1)


@register_look("supermarket", BLUE)
def _draw_supermarket(surface, rect, accent):
    """A supermarket from above, on the striped blue ground: a big flat roof with rooftop units and a red sign band, an entrance canopy,
    a service yard with a delivery trailer beside the store (its tarmac joins the store and the car park), and a car park in front
    filled with empty painted bays and two cart corrals."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    wall, roof = STEEL_DARK, MARKING_WHITE
    bld = pygame.Rect(x0 + 5, y0 + 5, int(w * 0.72), max(16, int(h * 0.42)))
    yard = pygame.Rect(bld.right, y0 + 5, x0 + w - 5 - bld.right, bld.h + 5)   # the service yard: tarmac touching the building and the car park
    _tarmac(surface, yard)
    tr = pygame.Rect(yard.x + 2, yard.y + 2, max(6, yard.w - 4), max(10, bld.h - 9))   # a delivery trailer backed to the building
    pygame.draw.rect(surface, SILVER, tr)
    pygame.draw.rect(surface, STEEL, tr, 1)
    pygame.draw.rect(surface, (70, 80, 110), (tr.x + 1, tr.bottom, tr.w - 2, 3))   # its cab
    _roofed(surface, bld, wall, roof)
    for i, ux in enumerate(range(bld.x + 6, bld.right - 10, max(10, bld.w // 4))):   # rooftop air-conditioning units
        pygame.draw.rect(surface, STEEL_LIGHT, (ux, bld.y + 3, 6, 5))
        pygame.draw.rect(surface, STEEL, (ux + 1, bld.y + 4, 4, 3))
    pygame.draw.rect(surface, RED_SIGN, (bld.x + 1, bld.bottom - 5, bld.w - 2, 3))   # the red sign band along the front
    ent = pygame.Rect(bld.x + 4, bld.bottom, 12, 3)   # the entrance canopy
    pygame.draw.rect(surface, GLASS, ent)
    pygame.draw.rect(surface, wall, ent, 1)
    # the car park
    lot = pygame.Rect(x0 + 5, bld.bottom + 5, w - 10, y0 + h - 5 - (bld.bottom + 5))   # right under the building and the yard
    _tarmac(surface, lot)
    _tarmac(surface, (bld.x, bld.bottom, bld.w, lot.y - bld.bottom))   # the apron in front of the store joins it to the car park
    pygame.draw.rect(surface, GLASS, ent)
    aisles = _fill_bays(surface, lot)
    if aisles:   # cart corrals in the first aisle
        for cx in (lot.x + 8, lot.right - 14):
            pygame.draw.rect(surface, STEEL_LIGHT, (cx, aisles[0] + 1, 6, 3), 1)
    _outline(surface, rect, accent)


@register_look("parking", ORANGE)
def _draw_parking(surface, rect, accent):
    """A multi-storey car park from above: a concrete roof deck with a parapet and bright bays with a few parked cars, a ridged ramp at one end,
    a stair and lift tower with a light pole or two, and an apron in front with entry and exit barriers, a ticket booth and a blue "P" sign."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    wall = SLATE
    conc = CONCRETE_COOL
    ah = 11   # the apron in front
    bld = pygame.Rect(x0 + 6, y0 + 5, w - 12, h - 5 - ah - 4)
    # the apron and the way in and out
    pygame.draw.rect(surface, tar, (x0 + 1, bld.bottom, w - 2, ah + 3))
    pygame.draw.rect(surface, wall, bld)
    deck = bld.inflate(-4, -4)
    pygame.draw.rect(surface, conc, deck)
    # the ramp at the right end: hatched, with an arrow
    rw = max(14, deck.w // 5)
    ramp = pygame.Rect(deck.right - rw, deck.y, rw, deck.h)
    pygame.draw.rect(surface, _shade(conc, 0.82), ramp)
    for ry in range(ramp.y + 1, ramp.bottom - 1, 4):   # the ridges across the ramp
        pygame.draw.line(surface, _shade(conc, 0.62), (ramp.x + 2, ry), (ramp.right - 3, ry), 1)
    ax, ay = ramp.centerx, ramp.y + 5   # an arrow up the ramp, off the centre where the tag sits
    pygame.draw.line(surface, WHITE_WALL, (ax, ay), (ax, ay + 6), 1)
    pygame.draw.line(surface, WHITE_WALL, (ax - 2, ay + 2), (ax, ay), 1)
    pygame.draw.line(surface, WHITE_WALL, (ax + 2, ay + 2), (ax, ay), 1)
    pygame.draw.line(surface, wall, (ramp.x, ramp.y), (ramp.x, ramp.bottom - 1), 1)
    # the tower at the left end: stairs and lift, with a blue P sign
    tw = 12
    tower = pygame.Rect(deck.x, deck.y, tw, min(deck.h, 16))
    _roofed(surface, tower, wall, SILVER)
    pygame.draw.rect(surface, GLASS_BLUE, (tower.x + 2, tower.y + 2, 4, 4))   # lift shaft glass
    pygame.draw.rect(surface, ROOF_GREY, (tower.x + 7, tower.y + 2, 3, tower.h - 4))   # stairs
    # bays: two rows round a drive aisle
    bays = pygame.Rect(deck.x + tw + 2, deck.y + 1, ramp.x - 2 - (deck.x + tw + 2), deck.h - 2)
    rows_out = []
    _fill_bays(surface, bays, LINE_WHITE, rows_out)   # bright lines so the bays read clearly on the grey deck
    rng = random.Random(5)   # a few parked cars, in about one bay in ten
    cols = (CAR_RED, CAR_BLUE, VEHICLE_WHITE, CHARCOAL, CAR_GOLD, CAR_GREEN)
    for ry, depth, xs in rows_out:
        for x in xs[:-1]:
            if rng.random() < 0.1:
                col = rng.choice(cols)
                car = pygame.Rect(x + 1, ry + 1, 3, depth - 2)
                pygame.draw.rect(surface, col, car)
                pygame.draw.rect(surface, _shade(col, 0.55), (car.x, car.y + 2, 3, 2))   # the windscreen and roof
    # light poles
    for lx in (bays.x + bays.w // 4, bays.x + 3 * bays.w // 4):
        pygame.draw.circle(surface, (236, 226, 160), (lx, bld.y + 1), 1)
    # parapet highlight
    pygame.draw.rect(surface, _shade(wall, 1.3), bld, 1)
    # entry and exit barriers, a ticket booth
    gy = bld.bottom
    for gx, col in ((bld.x + bld.w // 3, RED_SIGN), (bld.x + 2 * bld.w // 3 - 4, WHITE_WALL)):
        pygame.draw.rect(surface, wall, (gx - 1, gy + 2, 3, 3))
        pygame.draw.line(surface, col, (gx + 1, gy + 3), (gx + 6, gy + 3), 1)
    pygame.draw.rect(surface, TAN, (bld.x + bld.w // 2 - 3, gy + 1, 5, 5))
    pygame.draw.rect(surface, TAUPE, (bld.x + bld.w // 2 - 3, gy + 1, 5, 5), 1)
    # a blue P sign on the ground at the right of the apron
    sx, sy = bld.right - 4, gy + 6
    pygame.draw.rect(surface, WHITE_WALL, (sx - 4, sy - 4, 9, 9))
    pygame.draw.rect(surface, CAR_BLUE, (sx - 3, sy - 3, 7, 7))
    for px, py in ((-1, -2), (-1, -1), (-1, 0), (-1, 1), (-1, 2), (0, -2), (1, -2), (2, -1), (1, 0), (0, 0)):
        pygame.draw.rect(surface, LINE_WHITE, (sx + px, sy + py, 1, 1))
    _outline(surface, rect, accent)


@register_look("convenience", BLUE)
def _draw_convenience(surface, rect, accent):
    """A corner convenience store from above, on the striped blue ground: a flat-roofed shop with a glass front, a striped awning and a big red
    24/7 sign on the roof, a small lot with a road out to the right edge, a fenced concrete pad with a dumpster, an ice box and a bench,
    and lawns with trees."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    wall = TAUPE
    bld = pygame.Rect(x0 + 6, y0 + 6, max(30, int(w * 0.56)), max(18, int(h * 0.42)))
    lot = pygame.Rect(x0 + 1, bld.bottom + 4, bld.right + 8 - (x0 + 1), min(17, y0 + h - 2 - (bld.bottom + 4)))   # a small lot, not the whole width
    # a fenced concrete pad beside the shop, with grass on the far side of the fence
    roadtop = bld.bottom + 8   # where the road from the lot starts: the pad runs down to it
    cw = min(18, x0 + w - 3 - (bld.right + 1) - 4)
    pad = pygame.Rect(bld.right + 1, bld.y + 4, cw, roadtop - (bld.y + 4)) if cw >= 12 else None
    if pad:
        gr = pygame.Rect(bld.right + 1, y0 + 2, x0 + w - 2 - (bld.right + 1), roadtop - 4 - (y0 + 2))   # stops 4px above the road, the same gap as the lawn below it
        pygame.draw.rect(surface, GRASS, gr)
        for gy in range(gr.y + 1, gr.bottom, 4):
            pygame.draw.line(surface, GRASS_BLADE, (gr.x, gy), (gr.right - 1, gy), 1)
        pygame.draw.rect(surface, CONCRETE, pad)
        for jx in range(pad.x + 6, pad.right, 6):   # concrete joints
            pygame.draw.line(surface, GRAVEL, (jx, pad.y), (jx, pad.bottom - 1), 1)
        for jy in range(pad.y + 6, pad.bottom, 6):
            pygame.draw.line(surface, GRAVEL, (pad.x, jy), (pad.right - 1, jy), 1)
    # the lot and the apron in front of the shop
    pygame.draw.rect(surface, tar, (x0 + 1, bld.bottom, lot.w, 4))
    pygame.draw.rect(surface, tar, lot)
    _fill_bays(surface, lot, LINE_WHITE)
    pygame.draw.rect(surface, tar, (lot.right - 1, lot.y + 4, x0 + w - 1 - (lot.right - 1), 8))   # a road from the lot out to the right edge
    # the lawn below the lot
    # the lawn below the lot: 3px under the lot and 4px under the road, the same 4px as the grass above the road
    pieces = [pygame.Rect(x0 + 3, lot.bottom + 3, w - 6, y0 + h - 3 - (lot.bottom + 3))]
    rt = lot.y + 4 + 8 + 4   # just under the road
    if rt < lot.bottom + 3:
        pieces.append(pygame.Rect(lot.right + 3, rt, x0 + w - 3 - (lot.right + 3), y0 + h - 3 - rt))
    for r in pieces:
        if r.h >= 6 and r.w >= 6:
            pygame.draw.rect(surface, GRASS, r)
            for gy in range(r.y + 1, r.bottom, 4):
                pygame.draw.line(surface, GRASS_BLADE, (r.x, gy), (r.right - 1, gy), 1)
    r = pieces[0]
    if r.h >= 6:
        ty = r.bottom - 5   # a row of trees along the bottom edge
        for tx in range(r.x + 7, r.right - 4, 17):
            _tree(surface, tx, ty)
    # a column of trees along the right edge, in the grass above and below the road
    tx = x0 + w - 6
    def tree(cx, cy):
        _tree(surface, cx, cy)
    if pad and tx - 3 > pad.right + 2:
        for ty_ in range(y0 + 7, roadtop - 4 - 4, 11):
            tree(tx, ty_)
    top_low = rt if rt < lot.bottom + 3 else lot.bottom + 3
    for ty_ in range(top_low + 5, pieces[0].bottom - 5 - 6, 11):
        tree(tx, ty_)
    # the shop: wall border, cream roof, rooftop units, a glass front and a striped awning over the door
    pygame.draw.rect(surface, wall, bld)
    roof = pygame.Rect(bld.x + 1, bld.y + 1, bld.w - 2, bld.h - 5)
    pygame.draw.rect(surface, STONE_PALE, roof)
    pygame.draw.line(surface, (190, 180, 160), (roof.x, roof.centery), (roof.right - 1, roof.centery), 1)
    glass = pygame.Rect(bld.x + 1, bld.bottom - 4, bld.w - 2, 3)
    pygame.draw.rect(surface, GLASS_BLUE, glass)
    _ribs(surface, glass, GLASS_SHINE, 4, 3)
    aw = pygame.Rect(bld.right - 20, bld.bottom - 1, 14, 4)   # the awning, off the centre
    for i in range(aw.w // 2):
        pygame.draw.rect(surface, RED_SIGN if i % 2 == 0 else WHITE_WALL, (aw.x + i * 2, aw.y, 2, aw.h))
    # a red 24/7 sign on the roof, top right: triple size when the roof is big enough, double or single on smaller ones
    sc = 3 if roof.w >= 52 and roof.h >= 23 else 2 if roof.w >= 40 and roof.h >= 16 else 1
    sign = pygame.Rect(roof.right - 2 - (15 * sc + 4), roof.y + 2, 15 * sc + 4, 5 * sc + 4)
    pygame.draw.rect(surface, RED_SIGN, sign)
    pygame.draw.rect(surface, WHITE_WALL, sign, 1)
    dx = sign.x + 2
    _pixel_text(surface, "24/7", dx, sign.y + 2, LINE_WHITE, sc)
    for ux in (roof.x + 4, roof.x + 13):   # rooftop units, only where the sign leaves room
        if ux + 6 < sign.x - 1:
            pygame.draw.rect(surface, STEEL, (ux, roof.y + 3, 6, 5))
            pygame.draw.circle(surface, SLATE, (ux + 3, roof.y + 5), 2)
    # on the pad: a dumpster, an ice box and a bench, and a chain-link fence along its top and right sides (open to the shop and to the lot)
    if pad:
        pygame.draw.rect(surface, GREEN_DARK, (pad.x + 2, pad.y + 3, 9, 6))
        pygame.draw.rect(surface, GREEN_DEEP, (pad.x + 2, pad.y + 3, 9, 6), 1)
        pygame.draw.line(surface, GREEN_DEEP, (pad.x + 6, pad.y + 3), (pad.x + 6, pad.y + 8), 1)
        if pad.w >= 16:
            pygame.draw.rect(surface, WHITE_BODY, (pad.x + 12, pad.y + 4, 4, 5))
            pygame.draw.rect(surface, GLASS_BLUE, (pad.x + 12, pad.y + 4, 4, 5), 1)
        pygame.draw.rect(surface, (140, 104, 70), (pad.x + 8, pad.bottom - 4, 8 if pad.w >= 16 else pad.w - 9, 2))
        link, dot, post = ROOF_GREY, MARKING_WHITE, STEEL_DARK
        fy, fx = pad.y - 1, pad.right
        pygame.draw.line(surface, link, (pad.x, fy), (fx, fy), 1)
        pygame.draw.line(surface, link, (fx, fy), (fx, pad.bottom - 1), 1)
        for px in range(pad.x + 1, fx, 2):
            surface.fill(dot, (px, fy, 1, 1))
        for py in range(fy + 1, pad.bottom - 1, 2):
            surface.fill(dot, (fx, py, 1, 1))
        for px in range(pad.x + 2, fx, 6):
            surface.fill(post, (px, fy - 1, 1, 3))
        for py in range(fy + 3, pad.bottom - 1, 6):
            surface.fill(post, (fx - 1, py, 3, 1))
        surface.fill(post, (fx - 1, fy - 1, 3, 3))
    _outline(surface, rect, accent)


def _wrench_pixels():
    """The wrench as a 17x17 pixel grid: {(x, y): "o" outline | "w" orange | "l" highlight}. Built from a handle, a ring end and an open-jaw head
    laid along the diagonal from the bottom left to the top right."""
    c, r2 = 8, 2 ** 0.5
    fill = {}
    for y in range(17):
        for x in range(17):
            t = ((x - c) - (y - c)) / r2   # along the wrench, towards the head
            u = ((x - c) + (y - c)) / r2   # across it
            hd = ((t - 5.0) ** 2 + u * u) ** 0.5
            rg = ((t + 5.6) ** 2 + u * u) ** 0.5
            body = (abs(u) <= 1.1 and -5.6 <= t <= 5.2) or hd <= 3.9 or rg <= 2.9
            if hd <= 3.9 and t > 4.2 and abs(u) <= 1.7:   # the jaw opening
                body = False
            if rg <= 1.2:   # the hole in the ring end
                body = False
            if body:
                fill[(x, y)] = "l" if u < -0.4 else "w"
    out = dict(fill)
    for (x, y) in fill:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in fill and 0 <= n[0] < 17 and 0 <= n[1] < 17:
                out[n] = "o"
    return out


@register_look("hardware", BLUE)
def _draw_hardware(surface, rect, accent):
    """A hardware store from above, on the striped blue ground: a big flat-roofed shop with skylights, an orange sign band, a glass front and a
    pixel-art wrench on the roof; a fenced outdoor yard beside it with rows of lumber and pallets of bricks, bags and pipes; a car park below
    (a row, an aisle and two rows back to back, with a lane under the last row); and a lawn with trees."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    wall = TAUPE
    bh = max(22, int(h * 0.54))
    bld = pygame.Rect(x0 + 5, y0 + 5, max(34, int(w * 0.56)), bh)
    lot = pygame.Rect(x0 + 1, bld.bottom + 4, w - 2, min(25, y0 + h - 2 - (bld.bottom + 4)))   # the bays: a row, an aisle, then two rows back to back
    path = 6 if lot.h >= 25 else 0   # a lane of tarmac under the bottom row, so those bays can be reached
    pygame.draw.rect(surface, tar, (x0 + 1, bld.bottom, w - 2, 4))
    pygame.draw.rect(surface, tar, (lot.x, lot.y, lot.w, lot.h + path))
    if lot.h >= 10:
        _fill_bays(surface, lot, LINE_WHITE)
    lot = pygame.Rect(lot.x, lot.y, lot.w, lot.h + path)
    # a lawn with trees under the lot, when there is room
    r = pygame.Rect(x0 + 3, lot.bottom + 3, w - 6, y0 + h - 3 - (lot.bottom + 3))
    if r.h >= 6:
        pygame.draw.rect(surface, GRASS, r)
        for gy in range(r.y + 1, r.bottom, 4):
            pygame.draw.line(surface, GRASS_BLADE, (r.x, gy), (r.right - 1, gy), 1)
        for tx in range(r.x + 7, r.right - 4, 17):
            _tree(surface, tx, r.bottom - 5)
    # the shop
    pygame.draw.rect(surface, wall, bld)
    roof = pygame.Rect(bld.x + 1, bld.y + 1, bld.w - 2, bld.h - 7)
    pygame.draw.rect(surface, STEEL_PALE, roof)
    _ribs(surface, roof, CONCRETE, 4, 3)
    for sx in range(roof.x + 5, roof.right - 12, 15):   # skylights
        pygame.draw.rect(surface, GLASS_BLUE, (sx, roof.y + 3, 9, 4))
        pygame.draw.rect(surface, GLASS_SHINE, (sx, roof.y + 3, 9, 1))
    for ux in (roof.right - 10, roof.x + 4):   # rooftop units
        if roof.h >= 12:
            pygame.draw.rect(surface, STEEL, (ux, roof.bottom - 8, 6, 6))
            pygame.draw.circle(surface, SLATE, (ux + 3, roof.bottom - 5), 2)
    if roof.h >= 19 and roof.w >= 40:   # a diagonal orange wrench in pixel art on the roof (head up and to the right)
        k = 2 if roof.h >= 40 and roof.w >= 70 else 1
        wx = roof.centerx - (17 * k) // 2
        wy = roof.y + (roof.h - 17 * k) // 2 + 1
        for (px, py), tone in _wrench_pixels().items():
            col = {"o": (110, 50, 14), "w": ORANGE_SIGN, "l": (244, 156, 66)}[tone]
            pygame.draw.rect(surface, col, (wx + px * k, wy + py * k, k, k))
    pygame.draw.rect(surface, ORANGE_SIGN, (bld.x + 1, bld.bottom - 6, bld.w - 2, 3))   # the orange sign band over the front
    glass = pygame.Rect(bld.x + 1, bld.bottom - 3, bld.w - 2, 2)
    pygame.draw.rect(surface, GLASS_BLUE, glass)
    # the outdoor yard beside the shop: gravel behind a chain-link fence, with a gap on the lot side
    yd = pygame.Rect(bld.right + 3, y0 + 5, x0 + w - 5 - (bld.right + 3), bh)
    if yd.w >= 16:
        pygame.draw.rect(surface, TAN, yd)
        for gy in range(yd.y + 2, yd.bottom, 4):
            pygame.draw.line(surface, GREIGE, (yd.x, gy), (yd.right - 1, gy), 1)
        # lumber stacks along the top (more rows in a taller yard), then pallets of bricks, bags and pipes in rows below, with an aisle between
        ly = yd.y + 2
        last = yd.y
        while ly + 4 <= yd.y + int(yd.h * 0.5):
            pygame.draw.rect(surface, TIMBER_PALE, (yd.x + 2, ly, yd.w - 4, 4))
            pygame.draw.rect(surface, TIMBER_DEEP, (yd.x + 2, ly, yd.w - 4, 4), 1)
            for px in range(yd.x + 6, yd.right - 3, 5):
                pygame.draw.line(surface, TIMBER, (px, ly + 1), (px, ly + 2), 1)
            last = ly + 4
            ly += 5
        goods = ((BRICK, 6), (STONE, 6), (STEEL, 8), (STONE, 6), (BRICK, 6))   # bricks, bags of cement, a pipe rack
        py = yd.bottom - 7
        row = 0
        while py >= last + 4:
            px = yd.x + 3 if row else yd.x + 14   # keep the way in from the gate clear in the front row
            i = row
            while True:
                col, wd = goods[i % len(goods)]
                if px + wd >= yd.right - 1:
                    break
                pygame.draw.rect(surface, col, (px, py, wd, 5))
                pygame.draw.rect(surface, _shade(col, 0.6), (px, py, wd, 5), 1)
                px += wd + 3
                i += 1
            py -= 8
            row += 1
        fence, post = STEEL_LIGHT, STEEL_DARK
        pygame.draw.line(surface, fence, (yd.x - 1, yd.y - 1), (yd.right, yd.y - 1), 1)
        pygame.draw.line(surface, fence, (yd.right, yd.y - 1), (yd.right, yd.bottom), 1)
        pygame.draw.line(surface, fence, (yd.x - 1, yd.y - 1), (yd.x - 1, yd.bottom), 1)
        pygame.draw.line(surface, fence, (yd.x - 1, yd.bottom), (yd.x + 6, yd.bottom), 1)
        pygame.draw.line(surface, fence, (yd.x + 12, yd.bottom), (yd.right, yd.bottom), 1)
        for px in range(yd.x - 1, yd.right + 1, 6):
            surface.fill(post, (px, yd.y - 2, 1, 3))
    _outline(surface, rect, accent)


@register_look("mall", BLUE)
def _draw_mall(surface, rect, accent):
    """A shopping mall from above: an anchor store at each end with a glass roof, joined by a concourse with a skylight and the word MALL,
    glass entrances along the front, and a big car park of empty bays."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    wall = STEEL_DARK
    bh = max(26, int(h * 0.6))
    aw = max(20, int(w * 0.28))
    top = y0 + 5
    left = pygame.Rect(x0 + 5, top, aw, bh)
    right = pygame.Rect(x0 + w - 5 - aw, top, aw, bh)
    ch = max(14, int(bh * 0.66))
    conc = pygame.Rect(left.right - 1, top + (bh - ch) // 2, right.x - left.right + 2, ch)
    front = top + bh   # the front of the anchors
    # the car park: everything below the mall, filled with bays, with a way along the front
    lot = pygame.Rect(x0 + 1, front + 5, w - 2, y0 + h - 1 - (front + 5))
    pygame.draw.rect(surface, tar, lot)
    pygame.draw.rect(surface, tar, (conc.x, conc.bottom, conc.w, lot.y - conc.bottom))   # tarmac between the concourse front and the bays
    pygame.draw.rect(surface, tar, (x0 + 1, front, w - 2, 5))   # and along the front of the anchors
    _fill_bays(surface, lot)
    # the buildings
    for r, col in ((left, SAND), (right, ROOF_COOL)):   # a warm and a cool anchor roof
        _roofed(surface, r, wall, col)
        for ux in range(r.x + 4, r.right - 6, 8):   # rooftop units
            pygame.draw.rect(surface, _shade(col, 0.78), (ux, r.y + 3, 5, 4))
        gh = max(10, int((r.h - 19) * 0.55))
        glass = pygame.Rect(r.x + 7, r.y + 11 + (r.h - 19 - gh) // 2, r.w - 14, gh)   # a smaller glass roof in the middle of the anchor
        pygame.draw.rect(surface, (96, 142, 184), glass)
        pygame.draw.rect(surface, _shade(col, 0.7), glass, 1)
        for gx in range(glass.x + 4, glass.right - 1, 5):
            pygame.draw.line(surface, GLASS_PALE, (gx, glass.y + 1), (gx, glass.bottom - 2), 1)
        for gy in range(glass.y + 4, glass.bottom - 1, 5):
            pygame.draw.line(surface, GLASS_PALE, (glass.x + 1, gy), (glass.right - 2, gy), 1)
        pygame.draw.line(surface, ICE_WHITE, (glass.x + 2, glass.bottom - 3), (glass.x + min(10, glass.w - 4), glass.bottom - 3 - min(10, glass.w - 4)), 1)   # a glint
    pygame.draw.rect(surface, RED_SIGN, (left.x + 2, front - 5, left.w - 4, 3))   # sign bands
    pygame.draw.rect(surface, CAR_BLUE, (right.x + 2, front - 5, right.w - 4, 3))
    _roofed(surface, conc, wall, SILVER)
    sky = pygame.Rect(conc.x + 4, conc.centery - 2, conc.w - 8, 5)   # the long skylight along the concourse
    pygame.draw.rect(surface, GLASS_BLUE, sky)
    _ribs(surface, sky, GLASS_SHINE, 5, 3)
    letters = {"M": ("10001", "11011", "10101", "10001", "10001"), "A": ("010", "101", "111", "101", "101"), "L": ("100", "100", "100", "100", "111")}
    sc = 2 if conc.h >= 28 and conc.w >= 52 else 1
    tw = sum(len(letters[c][0]) for c in "MALL") + 3
    lx = conc.centerx - tw * sc // 2
    ly = sky.bottom + 4   # the word MALL under the skylight
    for c in "MALL":
        for j, row in enumerate(letters[c]):
            for i, bit in enumerate(row):
                if bit == "1":
                    pygame.draw.rect(surface, RED_SIGN, (lx + i * sc, ly + j * sc, sc, sc))
        lx += (len(letters[c][0]) + 1) * sc
    for ex in (conc.x + conc.w // 4, conc.x + 3 * conc.w // 4):   # glass entrances along the front
        pygame.draw.rect(surface, GLASS, (ex - 3, conc.bottom - 2, 6, 3))
    _outline(surface, rect, accent)


@register_look("pharmacy", BLUE)
def _draw_pharmacy(surface, rect, accent):
    """A pharmacy from above, on the striped blue ground: a light flat-roofed store with a green sign band and a big green cross on the
    roof, a drive-through lane down the right side under a canopy (with a grass strip and trees beyond it), and a car park of empty bays in
    front of the store, joined to the lane by tarmac at the top and the bottom."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    bld = pygame.Rect(x0 + 6, y0 + 6, int(w * 0.64), max(18, int(h * 0.56)))
    lane = pygame.Rect(bld.right + 3, y0 + 1, 9, h - 2)   # the drive-through lane, from the top road to the bottom road
    pygame.draw.rect(surface, tar, lane)
    for y in range(lane.y + 3, lane.bottom - 3, 6):   # a dashed centre line
        pygame.draw.line(surface, _shade(WHITE, 0.6), (lane.centerx, y), (lane.centerx, y + 2), 1)
    # the car park in front of the store, to the left of the lane, filled with bays
    lot = pygame.Rect(x0 + 1, bld.bottom + 4, lane.x - 3 - (x0 + 1), y0 + h - 1 - (bld.bottom + 4))   # the same 3px gap to the lane as the store has
    pygame.draw.rect(surface, tar, lot)
    pygame.draw.rect(surface, tar, (lot.x, bld.bottom, lane.x - lot.x, 4))   # the apron along the front of the store, joined to the lane
    _fill_bays(surface, lot.inflate(-4, 0))
    for cy in (bld.bottom, y0 + h - 1 - 8):   # two thick connections across the gap, joining the car park to the lane: at the top and at the bottom
        pygame.draw.rect(surface, tar, (lot.right - 1, cy, lane.x - lot.right + 1, 8))
    gap = pygame.Rect(lot.right, bld.bottom + 8, lane.x - lot.right, y0 + h - 1 - 8 - (bld.bottom + 8))   # between the two connections: grass
    if gap.w > 0 and gap.h > 0:
        pygame.draw.rect(surface, _shade(GREEN, 0.5), gap)
        for gy in range(gap.y + 1, gap.bottom, 6):   # the same lawn stripes as the grass strip
            pygame.draw.line(surface, GREEN, (gap.x, gy), (gap.right - 1, gy), 1)
    # the store: a light flat roof, a green sign band along the front, a big green cross
    _roofed(surface, bld, STEEL_DARK, WHITE_BODY)
    pygame.draw.rect(surface, SIGN_GREEN, (bld.x + 1, bld.bottom - 5, bld.w - 2, 3))
    pygame.draw.rect(surface, STEEL_LIGHT, (bld.right - 12, bld.y + 3, 6, 4))   # a rooftop unit
    a = max(4, (max(15, int(h * 0.4)) - 8) // 2)   # the cross keeps its size: only the store grows
    t = 2 * (a // 3) + 1
    cx, cy = bld.x + max(10, int(bld.w * 0.28)), bld.y + (bld.h - 5) // 2 + 1
    green = SIGN_GREEN
    pygame.draw.rect(surface, MINT, (cx - a - 1, cy - t // 2 - 1, 2 * a + 3, t + 2))
    pygame.draw.rect(surface, MINT, (cx - t // 2 - 1, cy - a - 1, t + 2, 2 * a + 3))
    pygame.draw.rect(surface, green, (cx - a, cy - t // 2, 2 * a + 1, t))
    pygame.draw.rect(surface, green, (cx - t // 2, cy - a, t, 2 * a + 1))
    # the drive-through window and its canopy, over the lane beside the store
    canopy = pygame.Rect(bld.right - 3, bld.centery - 6, lane.x + lane.w - (bld.right - 3) - 1, 13)
    _roofed(surface, canopy, STEEL_DARK, SILVER)
    pygame.draw.line(surface, green, (canopy.x + 1, canopy.y + 1), (canopy.right - 2, canopy.y + 1), 1)
    pygame.draw.rect(surface, GLASS, (bld.right - 1, canopy.centery - 2, 2, 4))   # the pick-up window
    # the strip beyond the lane is grass, with a few trees
    grass = pygame.Rect(lane.right, y0 + 1, x0 + w - 1 - lane.right, h - 2)
    if grass.w > 2:
        pygame.draw.rect(surface, _shade(GREEN, 0.5), grass)
        _lawn_rows(surface, grass, GREEN)
        tx = grass.centerx
        for ty in range(grass.y + 9, grass.bottom - 4, 22):
            pygame.draw.circle(surface, BUSH_GREEN, (tx, ty), min(4, grass.w // 2 - 1))
            pygame.draw.circle(surface, SHRUB_GREEN, (tx - 1, ty - 1), 2)
    _outline(surface, rect, accent)

"""Roadside sprites of the SCAVENGE minimap: gas station, truck stop, diner and motel. Each is drawn for a 100x70 block (scaled for other sizes) and
registered with @register_look."""
import math
import random

import pygame

from theme import BLUE, ORANGE, ROAD, WHITE
from .common_sprites import BAY_LINE, _bay_row, _car, _fill_bays, _outline, _pixel_text, _ribbed_roof, _ribs_across, _roofed, _scale, _shade, _stripe_ground, _tarmac
from .palette_sprites import (
    GLASS, RED_SIGN, RED_BRIGHT, WHITE_WALL, WHITE_BODY, LINE_WHITE, STEEL_DARK, STEEL, STEEL_LIGHT, SLATE, SILVER, STEEL_PALE, CHARCOAL,
    DARK_METAL, WORKSHOP_WALL, TREE_GREEN, GRASS, GRASS_BLADE, GRAVEL_LIGHT, STONE, TAN, YELLOW_SAFETY, CAR_RED, CAR_BLUE, CAR_GREEN, CAR_GOLD,
    VEHICLE_WHITE, TAUPE, BROWN_GREY, DOOR_BROWN, SHRUB_GREEN, STONE_PALE, PAD_GREY, TIMBER, YELLOW_GOLD, PURE_WHITE, GREEN_DARK, FENCE_GREY,
    CONCRETE_COOL, WATER_BLUE, AQUA, RED_DARK, LAMP_YELLOW, RUST)
from .registry_sprites import register_look


@register_look("motel", BLUE)
def _draw_motel(surface, rect, accent):
    """A motel seen from above, a U of cream roofs (doors to each room) open to the right: the red-roofed office in the top-left corner,
    a car park with small bays in the middle, a small pool by the roadside sign in the bottom-right corner. On the striped blue ground.
    Drawn for a 100x70 block and scaled to fit."""
    x0, y0, w, h = rect
    k = _scale(rect)
    _stripe_ground(surface, rect, accent)
    wall, roof = BROWN_GREY, (206, 190, 164)
    bar = pygame.Rect(x0 + 5, y0 + 5, w - 10, max(11, int(h * 0.3)))
    wing = pygame.Rect(bar.x, bar.y, max(14, int(w * 0.2)), h - 10)
    low = pygame.Rect(bar.x, y0 + h - 5 - bar.h, int(w * 0.6), bar.h)   # the second wing, along the bottom
    # car park in front of the rooms, beside the wing: small bays, no cars
    lot = pygame.Rect(wing.right + 4, bar.bottom + 4, bar.right - wing.right - 4, low.y - 4 - (bar.bottom + 4))
    _tarmac(surface, lot)
    _bay_row(surface, lot, lot.y + 1, 7, BAY_LINE, pitch=6, end=3)   # a row down from the top of the lot ...
    _bay_row(surface, lot, lot.bottom - 2, 7, BAY_LINE, pitch=6, end=3, up=True)   # ... and a row up from the bottom
    # the rooms: a long roof along the top and a wing down the left, a door to each room
    for r in (bar, wing, low):
        _roofed(surface, r, wall, roof, 4)
    for x in range(wing.right + 3, bar.right - 4, 7):
        pygame.draw.line(surface, wall, (x - 1, bar.y + 3), (x - 1, bar.bottom - 4), 1)   # room dividers
        pygame.draw.rect(surface, DOOR_BROWN, (x + 1, bar.bottom - 3, 2, 1))   # the doors
    for x in range(wing.right + 3, low.right - 4, 7):
        pygame.draw.line(surface, wall, (x - 1, low.y + 3), (x - 1, low.bottom - 4), 1)
        pygame.draw.rect(surface, DOOR_BROWN, (x + 1, low.y + 2, 2, 1))   # doors on the car park side
    for y in range(bar.bottom + 3, low.y - 3, 7):
        pygame.draw.line(surface, wall, (wing.x + 3, y - 1), (wing.right - 4, y - 1), 1)
        pygame.draw.rect(surface, DOOR_BROWN, (wing.right - 3, y + 1, 1, 2))
    # the office in the corner, with a window to the car park
    office = pygame.Rect(bar.x, bar.y, wing.w, bar.h)
    _roofed(surface, office, wall, (176, 84, 72), 4)
    pygame.draw.rect(surface, GLASS, (office.right - 3, office.centery - 2, 1, 4))
    # a small pool on its deck, beside the sign (above it when that is too narrow)
    deck = pygame.Rect(low.right + 3, low.y, x0 + w - 24 - (low.right + 3), low.h)   # beside the sign
    if deck.w < 16:   # too narrow: lay the pool across the corner, above the sign, instead
        deck = pygame.Rect(low.right + 3, low.y, x0 + w - 5 - (low.right + 3), max(7, y0 + h - 15 - low.y))
    _roofed(surface, deck, STEEL_PALE, WATER_BLUE, 4)
    pygame.draw.rect(surface, (150, 205, 235), deck.inflate(-4, -4), 1)
    # the roadside sign, bottom right
    pygame.draw.rect(surface, CHARCOAL, (x0 + w - 16, y0 + h - 9, 3, 3))
    pygame.draw.rect(surface, (200, 60, 60), (x0 + w - 20, y0 + h - 12, 11, 4))
    pygame.draw.rect(surface, WHITE, (x0 + w - 18, y0 + h - 10, 7, 1))
    _outline(surface, rect, accent)


@register_look("diner", BLUE)
def _draw_diner(surface, rect, accent):
    """A roadside diner from above, on the striped blue ground: a long railcar-style building with rounded ends and a stainless-steel roof
    with red stripes and a rooftop "DINER" sign, patio tables, a wide path from the door to one row of parking bays near the bottom edge,
    a round roadside sign, and behind the diner a row of trees, a bin enclosure and a shed (when the block is tall enough)."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    bh = max(14, int(h * 0.36))
    total = bh + 7 + 9 + 6   # the building, a patio gap, one row of bays and a lane
    top = y0 + h - total - 3   # everything sits low: only a small gap between the car park and the bottom edge
    bx, bw = x0 + 6, int(w * 0.84)
    r = bh // 2
    def stadium(inset, col):
        yy, hh = top + inset, bh - 2 * inset
        rr = hh // 2
        pygame.draw.rect(surface, col, (bx + inset + rr, yy, bw - 2 * inset - 2 * rr, hh))
        pygame.draw.circle(surface, col, (bx + inset + rr, yy + rr), rr)
        pygame.draw.circle(surface, col, (bx + bw - inset - rr - 1, yy + rr), rr)
    # behind the diner: trees along the back edge, a bin enclosure with two dumpsters and a small storage shed
    back = top - (y0 + 4)   # the height of the space behind the building
    if back >= 10:
        grass = pygame.Rect(x0 + 3, y0 + 3, w - 6, 11)   # a strip of grass under the trees
        pygame.draw.rect(surface, GRASS, grass)
        for gy in range(grass.y + 1, grass.bottom, 4):
            pygame.draw.line(surface, GRASS_BLADE, (grass.x, gy), (grass.right - 1, gy), 1)
        rng = random.Random(9)
        for tx in range(x0 + 8, x0 + w - 8, 13):
            ty = y0 + 4 + rng.randint(3, 4)
            pygame.draw.circle(surface, TREE_GREEN, (tx + rng.randint(-2, 2), ty), 4)
            pygame.draw.circle(surface, SHRUB_GREEN, (tx - 1, ty - 1), 2)
        if back >= 12:
            ey = top - 9 if back < 22 else top - 11
            enc = pygame.Rect(bx + bw - 36, ey, 16, 7)   # the bin enclosure, near the right end
            _roofed(surface, enc, FENCE_GREY, GRAVEL_LIGHT)
            for dx in (2, 8):
                pygame.draw.rect(surface, GREEN_DARK, (enc.x + dx + 1, enc.y + 2, 5, 3))
                pygame.draw.line(surface, (64, 120, 84), (enc.x + dx + 1, enc.y + 3), (enc.x + dx + 5, enc.y + 3), 1)
            shed = pygame.Rect(bx + 6, ey, 9, 7)   # a storage shed, near the left end
            _roofed(surface, shed, TAUPE, TAN)
            pygame.draw.line(surface, STONE_PALE, (shed.centerx, shed.y + 1), (shed.centerx, shed.bottom - 2), 1)
    pad = pygame.Rect(bx - 3, top - 2, bw + 6, bh + 2 + 7 + 2)   # a grey striped pad under the diner and its patio, so there is less blue
    pygame.draw.rect(surface, PAD_GREY, pad)
    _ribs_across(surface, pad, STEEL_DARK, 4)
    stadium(0, SLATE)
    stadium(1, SILVER)
    for fy in (top + bh // 4, top + bh - bh // 4 - 1):   # the red stripes along the roof, following the rounded ends
        dy = abs(fy - (top + r))
        dx = int(math.sqrt(max(0, (r - 2) ** 2 - dy * dy)))
        pygame.draw.rect(surface, RED_SIGN, (bx + r - dx, fy, bw - 2 * r + 2 * dx, 2))
    pygame.draw.line(surface, WHITE_BODY, (bx + r, top + bh // 2), (bx + bw - r, top + bh // 2), 1)   # the highlight along the ridge
    sign = pygame.Rect(bx + r - 3, top + bh // 2 - 4, 25, 9)   # the rooftop sign
    _roofed(surface, sign, RED_DARK, RED_SIGN)
    lx = sign.x + 2
    _pixel_text(surface, "DINER", lx, sign.y + 2, LINE_WHITE)
    fy = top + bh
    pygame.draw.rect(surface, GLASS, (bx + r, fy - 1, bw - 2 * r, 1))   # the windows along the front
    for tx in (bx + r + 3, bx + bw - r - 4):   # patio tables
        pygame.draw.circle(surface, WHITE_WALL, (tx, fy + 3), 2)
        pygame.draw.circle(surface, STEEL, (tx, fy + 3), 2, 1)
    # one row of parking bays in front, and a lane along the far side of them
    lot = pygame.Rect(x0 + 5, fy + 7, w - 10, 9 + 6)
    _tarmac(surface, lot)
    _tarmac(surface, (bx + bw // 2 - 6, fy, 12, 7))   # a wide way from the front door to the bays
    _fill_bays(surface, lot)   # a lot this shallow gets exactly one row of 8 px bays
    # the round roadside sign
    sx, sy = x0 + w - 12, top - 1
    pygame.draw.circle(surface, _shade(accent, 0.4), (sx + 2, sy + 2), 4)
    pygame.draw.circle(surface, WHITE_WALL, (sx, sy), 4)
    pygame.draw.circle(surface, RED_SIGN, (sx, sy), 3)
    pygame.draw.circle(surface, LAMP_YELLOW, (sx, sy), 1)
    _outline(surface, rect, accent)


@register_look("gas_station", ORANGE)
def _draw_gas_station(surface, rect, accent):
    """A gas station from above: a kiosk shop at the top, a big canopy over rows of pumps with cars filling up, a price sign by the road
    and underground tank covers."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    pad = pygame.Rect(x0 + 5, y0 + 5, w - 10, h - 10)
    pygame.draw.rect(surface, tar, pad)
    wall = WORKSHOP_WALL
    # the kiosk shop along the top left
    shop = pygame.Rect(pad.x + 3, pad.y + 3, int(pad.w * 0.4), max(14, int(pad.h * 0.3)))
    pygame.draw.rect(surface, wall, shop)
    sr = _ribbed_roof(surface, shop, 4, STONE_PALE, STONE, 5, 3)
    pygame.draw.rect(surface, GLASS, (shop.x + 3, shop.bottom - 3, shop.w - 6, 2))   # the glass front
    pygame.draw.rect(surface, RED_BRIGHT, (sr.x + 2, sr.y + 2, 5, 3))   # a small red sign on the roof
    # the canopy over the pump islands, off to the right so the numbered tag does not hide it
    cw = int(pad.w * 0.5)
    can = pygame.Rect(pad.right - 3 - cw, shop.bottom + 6, cw, min(pad.bottom - 3 - (shop.bottom + 6), max(16, int(pad.h * 0.42))))
    if can.h < 10 or can.w < 20:
        can = pygame.Rect(pad.x + 3, shop.bottom + 3, pad.w - 6, max(8, pad.bottom - 3 - (shop.bottom + 3)))
    grow = max(0, min(24, can.y - (pad.y + (15 if pad.w >= 60 else 3))))   # a little more roof on top, keeping the bottom edge
    can.y -= grow
    can.h += grow
    # cars at the pumps first, so that the canopy shades the roofs
    cols = (CAR_RED, CAR_BLUE, VEHICLE_WHITE, CAR_GREEN)
    glass = GLASS
    nisl = max(1, min(3, can.w // 18))
    gap = can.w // nisl
    for i in range(nisl):
        ix = can.x + i * gap + gap // 2
        pygame.draw.rect(surface, STEEL_LIGHT, (ix - 2, can.y + 1, 4, can.h - 2))   # the island
        for py in (can.y + 3, can.bottom - 6):
            pygame.draw.rect(surface, RED_BRIGHT, (ix - 1, py, 2, 3))   # a pump
        if can.h >= 18:
            for k, (cx_, cy_) in enumerate(((ix + 4, can.y + 3), (ix - 11, can.y + can.h - 3 - min(12, can.h - 6)))):
                if (i + k) % 2 == 0 or can.h >= 30:
                    if cx_ < can.x + 2 or cx_ + 7 > can.right - 2:
                        continue
                    c = pygame.Rect(cx_, cy_, 7, min(12, can.h - 6))
                    col = cols[(i + k) % 4]
                    _car(surface, c, col, glass)
    # the canopy roof: solid white sheet with panel lines, a red band round the edge and a fuel drop sign; the car noses peek out below it
    for k in range(nisl):
        if can.h >= 18 and can.bottom + 3 <= pad.bottom:
            cx_ = can.x + k * gap + gap // 2 + 4
            col = cols[k % 4]
            c = pygame.Rect(cx_, can.bottom - 1, 7, 4)
            pygame.draw.rect(surface, _shade(col, 0.55), c)
            pygame.draw.rect(surface, col, (c.x + 1, c.y, 5, 3))
    pygame.draw.rect(surface, RED_BRIGHT, can)
    roof = can.inflate(-4, -4)
    pygame.draw.rect(surface, WHITE_WALL, roof)
    _ribs_across(surface, roof, STEEL_PALE, 5, 4)
    for rx in range(roof.x + gap // 2, roof.right - 2, gap):
        pygame.draw.line(surface, STEEL_PALE, (rx, roof.y), (rx, roof.bottom - 1), 1)
    pygame.draw.rect(surface, RED_BRIGHT, (roof.right - 9, roof.y + 2, 5, 5))   # the fuel sign on the roof
    pygame.draw.rect(surface, PURE_WHITE, (roof.right - 8, roof.y + 3, 3, 3))
    # EV charging bays along the bottom left: blue-lined bays, a green charger post at the head of each, a couple of cars plugged in
    evx = pad.x + 5
    evw = min(can.x - 5, pad.right - 5) - evx
    evh = 14
    evy0 = pad.bottom - 3 - evh
    rows = 1
    while rows < 3 and evy0 - rows * (evh + 4) > shop.bottom + 20:
        rows += 1
    if evw >= 16 and evy0 > shop.bottom + 20:
        nb = min(5, evw // 9)
        for rw in range(rows):
            evy = evy0 - rw * (evh + 4)
            pygame.draw.rect(surface, _shade(tar, 0.8), (evx - 1, evy - 1, nb * 9 + 3, evh + 2))
            for i in range(nb + 1):
                pygame.draw.line(surface, AQUA, (evx + i * 9, evy), (evx + i * 9, evy + evh - 1), 1)
            for i in range(nb):
                bx = evx + i * 9
                pygame.draw.rect(surface, (60, 200, 110), (bx + 3, evy, 3, 3))   # the charger post
                pygame.draw.line(surface, PURE_WHITE, (bx + 4, evy + 1), (bx + 4, evy + 2), 1)
                if (i + rw * 2) % 4 == 1:
                    col = (60, 150, 190) if rw % 2 == 0 else VEHICLE_WHITE
                    c = pygame.Rect(bx + 2, evy + 4, 6, 9)
                    _car(surface, c, col, glass)
    tx = pad.x + 5
    for i in range(3):
        if pad.bottom - 3 - (shop.bottom + 6) >= 14:
            pygame.draw.rect(surface, PAD_GREY, (tx + i * 9, shop.bottom + 6, 6, 6))
            pygame.draw.rect(surface, CHARCOAL, (tx + i * 9, shop.bottom + 6, 6, 6), 1)
    # the price sign on a pole at the top right
    if pad.w >= 60:
        px = pad.right - 12
        pygame.draw.rect(surface, DARK_METAL, (px, pad.y + 3, 8, 9))
        pygame.draw.rect(surface, YELLOW_SAFETY, (px + 1, pad.y + 4, 6, 3))
        pygame.draw.rect(surface, (80, 220, 100), (px + 1, pad.y + 8, 6, 3))
    _outline(surface, rect, accent)


@register_look("truck_stop", ORANGE)
def _draw_truck_stop(surface, rect, accent):
    """A truck stop from above: a travel centre and diner at the top left, a diesel canopy at the top right, and below them wide
    lines of long truck bays with semis (cab and trailer) parked nose up."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    pad = pygame.Rect(x0 + 5, y0 + 5, w - 10, h - 10)
    pygame.draw.rect(surface, tar, pad)
    wall = WORKSHOP_WALL
    glass = GLASS
    # the travel centre: a long low building with a brown roof, a glass front and a sign
    bld = pygame.Rect(pad.x + 3, pad.y + 3, int(pad.w * 0.46), max(14, int(pad.h * 0.26)))
    pygame.draw.rect(surface, wall, bld)
    rf = _ribbed_roof(surface, bld, 4, RUST, TIMBER, 5, 3)
    pygame.draw.rect(surface, glass, (bld.x + 3, bld.bottom - 3, bld.w - 6, 2))
    pygame.draw.rect(surface, YELLOW_SAFETY, (rf.x + 2, rf.y + 2, 6, 3))   # the sign
    # the diesel canopy at the top right: a roof with a yellow band
    cw = int(pad.w * 0.34)
    can = pygame.Rect(pad.right - 3 - cw, pad.y + 3, cw, max(12, int(pad.h * 0.3)))
    if cw >= 18:
        pygame.draw.rect(surface, YELLOW_SAFETY, can)
        roof = can.inflate(-4, -4)
        pygame.draw.rect(surface, WHITE_WALL, roof)
        _ribs_across(surface, roof, SILVER, 5, 4)
        pygame.draw.rect(surface, CHARCOAL, (roof.right - 8, roof.y + 2, 5, 4))
    # two semis fuelling under the canopy: the trailers stick out of the bottom edge
    hang = 0
    if cw >= 18 and pad.h >= 70:
        hang = 9
        for k in range(2):
            tx = can.x + 6 + k * 16
            if tx + 7 <= can.right - 3:
                pygame.draw.rect(surface, STEEL, (tx, can.bottom, 7, hang))
                pygame.draw.rect(surface, VEHICLE_WHITE, (tx + 1, can.bottom, 5, hang - 1))
    # a tall sign by the entrance: a dark post with a yellow board
    if pad.w >= 90 and pad.h >= 70:
        sx = bld.right + 6
        pygame.draw.rect(surface, DARK_METAL, (sx, pad.y + 4, 9, 9))
        pygame.draw.rect(surface, RED_BRIGHT, (sx + 1, pad.y + 5, 7, 3))
        pygame.draw.rect(surface, YELLOW_SAFETY, (sx + 1, pad.y + 9, 7, 3))
    cols = (CAR_RED, CAR_BLUE, CAR_GREEN, CAR_GOLD, SLATE)
    top = max(bld.bottom, (can.bottom + hang) if cw >= 18 else 0) + 4
    tl, aisle, pitch = 22, 7, 11
    cabh = 7
    if pad.bottom - 3 - top < 14:   # a short block: no room for upright bays, so the trucks lie sideways in one row of wide bays
        bh = pad.bottom - 3 - top
        bl = 24
        rg = random.Random(3)
        prev = False
        for i in range((pad.w - 6) // bl + 1):
            lx = pad.x + 3 + i * bl
            if bh >= 5:
                pygame.draw.line(surface, STEEL_PALE, (lx, top), (lx, top + bh - 1), 1)
        for i in range((pad.w - 6) // bl):
            here = i == 0 or ((not prev) and rg.random() < 0.6)
            prev = here
            if here and bh >= 5:
                tx = pad.x + 3 + i * bl + 3
                col = cols[(i * 3 + 1) % 5]
                pygame.draw.rect(surface, _shade(col, 0.55), (tx, top + 1, 6, bh - 2))   # the cab, at the left
                pygame.draw.rect(surface, col, (tx + 1, top + 2, 4, bh - 4))
                pygame.draw.rect(surface, STEEL, (tx + 7, top + 1, 14, bh - 2))   # the trailer
                pygame.draw.rect(surface, VEHICLE_WHITE, (tx + 8, top + 2, 12, bh - 4))
        tl = 0
    nb = (pad.w - 8) // pitch
    y = top
    rw = 0
    while tl >= 10 and y + tl + 2 <= pad.bottom - 2:
        by = y
        for i in range(nb + 1):
            lx = pad.x + 4 + i * pitch
            pygame.draw.line(surface, STEEL_PALE, (lx, by), (lx, by + tl - 1), 1)
        rg = random.Random(rw * 97 + 11)   # a fixed random pattern per row, so the map does not change between draws
        prev = False
        for i in range(nb):
            here = (not prev) and rg.random() < (0.6 if pad.w <= 130 else 0.3)   # never two neighbouring bays, so no pairs
            prev = here
            if here:
                tx = pad.x + 4 + i * pitch + 2
                col = cols[(i * 3 + rw * 2 + (i * 5 + rw) % 3) % 5]
                pygame.draw.rect(surface, _shade(col, 0.55), (tx, by + 1, 7, cabh))   # the cab
                pygame.draw.rect(surface, col, (tx + 1, by + 2, 5, cabh - 2))
                pygame.draw.rect(surface, glass, (tx + 2, by + 2, 3, 2))
                pygame.draw.rect(surface, STEEL, (tx, by + cabh + 2, 7, tl - cabh - 3))   # the trailer
                pygame.draw.rect(surface, VEHICLE_WHITE, (tx + 1, by + cabh + 3, 5, max(1, tl - cabh - 5)))
        # the driving lane under the row: a dashed yellow centre line, and a weigh scale at the left end of the first lane
        ly = by + tl + 1
        if ly + aisle <= pad.bottom - 1:
            for dx in range(pad.x + 4, pad.right - 8, 8):
                pygame.draw.line(surface, (200, 170, 50), (dx, ly + aisle // 2), (dx + 3, ly + aisle // 2), 1)
            if rw == 0 and pad.w >= 100:
                pygame.draw.rect(surface, YELLOW_GOLD, (pad.x + 4, ly, 24, aisle))
                pygame.draw.rect(surface, CONCRETE_COOL, (pad.x + 5, ly + 1, 22, aisle - 2))
        y += tl + aisle + 2
        rw += 1
    _outline(surface, rect, accent)

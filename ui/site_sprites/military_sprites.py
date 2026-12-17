"""Military sprites of the SCAVENGE minimap: military installation, barracks and motor pool. Each is drawn for a 100x70 block (scaled for
other sizes) and registered with @register_look."""
import random

import pygame

from theme import GREEN, ROAD, WHITE
from .common_sprites import _ribbed_roof, _roofed, _shade
from .palette_sprites import (
    GLASS, RED_SIGN, RED_BRIGHT, DIRT, LAWN_OLIVE, BROWN_DARK, GRAVEL, GRAVEL_LIGHT, HARDSTAND, CONCRETE, TAN, OLIVE_LIGHT, YELLOW_SAFETY,
    OLIVE_DRAB, GREIGE, CONCRETE_MID, POST_GREY, SILVER, OLIVE_DARK, OLIVE_SHADOW, SAGE, KHAKI, KHAKI_LIGHT, SANDBAG)
from .registry_sprites import register_look


_HULL, _OLIVE, _TRACK, _CANVAS = OLIVE_DARK, OLIVE_DRAB, OLIVE_SHADOW, (116, 128, 92)   # the olive-drab of the parked vehicles
_WALL_OLIVE = OLIVE_DARK   # the walls of the military buildings (huts, workshop, command building, hangars, guard posts)
_CAMO = ((82, 98, 62), (140, 150, 104), BROWN_DARK, (70, 84, 56))   # the blotch colours of the camouflage roofs
_VEHICLES = {   # nose down, as (shape, colour, geometry): rect (x, y, w, h), circle (cx, cy, radius), line (x1, y1, x2, y2)
    "truck": (("rect", _HULL, (0, 0, 7, 15)), ("rect", _CANVAS, (1, 1, 5, 9)), ("line", _shade(_CANVAS, 0.8), (3, 1, 3, 9)),
              ("rect", _OLIVE, (1, 10, 5, 4)), ("rect", GLASS, (2, 12, 3, 1))),
    "jeep": (("rect", _HULL, (0, 0, 7, 10)), ("rect", _OLIVE, (1, 1, 5, 8)), ("rect", GLASS, (2, 6, 3, 1)), ("rect", _shade(_OLIVE, 0.7), (2, 2, 3, 3))),
    "tank": (("rect", _TRACK, (0, 0, 9, 14)), ("rect", _OLIVE, (2, 1, 5, 12)), ("circle", _shade(_OLIVE, 1.2), (4, 6, 3)),
             ("circle", _shade(_OLIVE, 0.6), (4, 6, 1)), ("line", _TRACK, (4, 6, 4, 13))),
}


def _vehicle(surface, kind, x, y, sideways=False):
    """A parked military vehicle seen from above: `kind` is "truck" (7 x 15), "jeep" (7 x 10) or "tank" (9 x 14). Nose down, or nose right if `sideways`."""
    for shape, colour, g in _VEHICLES[kind]:
        if sideways:
            g = (g[1], g[0], g[2]) if shape == "circle" else (g[1], g[0], g[3], g[2])
        if shape == "rect":
            pygame.draw.rect(surface, colour, (x + g[0], y + g[1], g[2], g[3]))
        elif shape == "circle":
            pygame.draw.circle(surface, colour, (x + g[0], y + g[1]), g[2])
        else:
            pygame.draw.line(surface, colour, (x + g[0], y + g[1]), (x + g[2], y + g[3]), 1)


def _olive_lawn(surface, rect, base):
    """The olive lawn of the barracks, the motor pool and the installation: dark ground with a light and a mid-green stripe every 6 px."""
    x0, y0, w, h = rect
    pygame.draw.rect(surface, _shade(base, 0.7), rect)
    for y in range(y0 + 4, y0 + h - 2, 6):
        pygame.draw.line(surface, _shade(base, 0.85), (x0 + 1, y), (x0 + w - 2, y), 1)
    for y in range(y0 + 3, y0 + h - 2, 6):
        pygame.draw.line(surface, base, (x0 + 1, y), (x0 + w - 2, y), 1)



def _camo_blotches(surface, rng, area, count):
    """`count` irregular dark and light camouflage blotches (3-5 x 2-3 px) scattered over a roof, inside `area`."""
    for _ in range(count):
        bx, by = rng.randint(area.x + 2, area.right - 5), rng.randint(area.y + 1, area.bottom - 4)
        pygame.draw.rect(surface, rng.choice(_CAMO), (bx, by, rng.randint(3, 5), rng.randint(2, 3)))


@register_look("barracks", GREEN)
def _draw_barracks(surface, rect, accent):
    """Military barracks from above, on an olive striped lawn: rows of long camouflage-roofed huts either side of a dirt path, a
    chain-link fence just inside the block edge with a gate at the bottom of the path, sandbags beside the gate and a parked jeep."""
    x0, y0, w, h = rect
    rng = random.Random("barracks")   # own rng: the camouflage is the same every time
    base = LAWN_OLIVE
    _olive_lawn(surface, rect, base)
    dirt, wall, roof, post = DIRT, _WALL_OLIVE, OLIVE_LIGHT, POST_GREY
    mid = x0 + w // 2
    pygame.draw.rect(surface, dirt, (mid - 3, y0 + 1, 7, h - 2))   # the path down the middle
    hh = max(8, int(h * 0.15))
    for y in range(y0 + 6, y0 + h - 6 - hh + 1, hh + 5):   # as many rows of huts as fit
        for x in (x0 + 6, mid + 6):
            hut = pygame.Rect(x, y, mid - 3 - 4 - (x0 + 6) if x < mid else x0 + w - 6 - (mid + 6), hh)
            if hut.w < 7:   # too narrow for a camouflage blotch (blocks under about 40 px wide, which the game never draws)
                continue
            _roofed(surface, hut, wall, roof)
            _camo_blotches(surface, rng, hut, max(3, hut.w // 7))
            for xx in range(hut.x + 5, hut.right - 3, 6):   # a window to each bay, on the lower edge
                pygame.draw.rect(surface, GLASS, (xx, hut.bottom - 2, 2, 1))
    fence = rect.inflate(-5, -5)
    pygame.draw.rect(surface, GRAVEL, fence, 1)
    for x in range(fence.x + 3, fence.right - 2, 7):   # the fence posts
        pygame.draw.rect(surface, post, (x, fence.y, 1, 1))
        pygame.draw.rect(surface, post, (x, fence.bottom - 1, 1, 1))
    pygame.draw.rect(surface, dirt, (mid - 3, fence.bottom - 1, 7, 2))   # the gate, with a post each side
    pygame.draw.rect(surface, post, (mid - 5, fence.bottom - 3, 2, 4))
    pygame.draw.rect(surface, post, (mid + 4, fence.bottom - 3, 2, 4))
    for i in range(3):   # sandbags either side of the path by the gate
        for sx in (mid - 8, mid + 6):
            pygame.draw.rect(surface, SANDBAG, (sx, y0 + h - 14 + i * 3, 3, 2))
    pygame.draw.rect(surface, OLIVE_DRAB, (mid - 2, y0 + h - 20, 4, 7))   # the jeep, on the path
    pygame.draw.rect(surface, GLASS, (mid - 2, y0 + h - 19, 4, 1))
    pygame.draw.rect(surface, _shade(base, 0.45), rect, 1)


@register_look("motor_pool", GREEN)
def _draw_motor_pool(surface, rect, accent):
    """A military motor pool from above, in the style of the barracks (the same olive striped lawn and fence with a gate): a camouflage-roofed
    workshop with roll-up doors, fuel tanks, a guard post with sandbags, and rows of parked trucks, jeeps and tanks on a tarmac pad."""
    x0, y0, w, h = rect
    rng = random.Random("motor_pool")
    base = LAWN_OLIVE
    _olive_lawn(surface, rect, base)
    wall, roof, post, dirt = _WALL_OLIVE, OLIVE_LIGHT, POST_GREY, DIRT
    tar = HARDSTAND   # a lighter, greener-grey hardstanding than a road, so the olive vehicles stand out
    fence = rect.inflate(-5, -5)
    pad = fence.inflate(-2, -2)
    pygame.draw.rect(surface, tar, pad)
    # the workshop along the top: a camouflage roof, with roll-up doors on its front
    ws = pygame.Rect(pad.x + 2, pad.y + 2, max(34, int(pad.w * 0.6)), max(14, int(h * 0.24)))
    pygame.draw.rect(surface, wall, ws)
    wr = ws.inflate(-2, -2)
    pygame.draw.rect(surface, roof, wr)
    _camo_blotches(surface, rng, wr, max(4, ws.w // 6))
    nd = max(2, (ws.w - 4) // 12)
    for i in range(nd):
        d = pygame.Rect(ws.x + 4 + i * 12, ws.bottom - 3, 9, 3)
        pygame.draw.rect(surface, CONCRETE, d)
        for sy in range(d.y + 1, d.bottom, 2):
            pygame.draw.line(surface, CONCRETE_MID, (d.x, sy), (d.right - 1, sy), 1)
    # the fuel tanks, to the right of the workshop: two round tanks with hatches on a small bund
    fx = ws.right + 5
    if fx + 20 < pad.right - 2:
        bund = pygame.Rect(fx, pad.y + 2, min(22, pad.right - 2 - fx), 13)
        pygame.draw.rect(surface, GRAVEL_LIGHT, bund)
        for tx in (bund.x + 5, bund.x + 15):
            pygame.draw.circle(surface, (50, 62, 44), (tx, bund.centery), 4)
            pygame.draw.circle(surface, OLIVE_LIGHT, (tx, bund.centery), 3)
            pygame.draw.circle(surface, (60, 68, 52), (tx, bund.centery), 1)
    # rows of parked vehicles under the workshop, nose down: trucks, jeeps and tanks
    kinds = ("truck", "truck", "jeep", "tank", "truck", "tank", "jeep", "truck")
    ry = ws.bottom + 4
    row = 0
    gate_x = fence.x + int(fence.w * 0.7)
    while ry + 15 <= pad.bottom - 8:
        vx = pad.x + 3
        i = row * 3
        n = 0
        while vx + 9 <= pad.right - 3:
            _vehicle(surface, kinds[i % len(kinds)], vx, ry)
            vx += 13
            i += 1
            n += 1
            if n % 4 == 0:   # a lane between each group of four
                vx += 6
        row += 1
        ry += 23
    # the fence with posts, a gate with a guard post and sandbags, like the barracks
    pygame.draw.rect(surface, GRAVEL, fence, 1)
    for x in range(fence.x + 3, fence.right - 2, 7):
        pygame.draw.rect(surface, post, (x, fence.y, 1, 1))
        pygame.draw.rect(surface, post, (x, fence.bottom - 1, 1, 1))
    pygame.draw.rect(surface, dirt, (gate_x - 3, fence.bottom - 1, 7, 2))
    pygame.draw.rect(surface, post, (gate_x - 5, fence.bottom - 3, 2, 4))
    pygame.draw.rect(surface, post, (gate_x + 4, fence.bottom - 3, 2, 4))
    pygame.draw.rect(surface, wall, (gate_x + 7, fence.bottom - 9, 7, 6))   # the guard post
    pygame.draw.rect(surface, roof, (gate_x + 8, fence.bottom - 8, 5, 4))
    for i in range(3):
        pygame.draw.rect(surface, SANDBAG, (gate_x - 10 + i * 3, fence.bottom - 6, 3, 2))
    pygame.draw.rect(surface, _shade(base, 0.45), rect, 1)


@register_look("military", GREEN)
def _draw_military(surface, rect, accent):
    """A military installation from above: an olive fenced compound with corner watchtowers, a command building with a flagpole, a
    helipad with a helicopter, a hangar, a radar mast, earth-covered bunkers, parked tanks and a gate with a guard post."""
    x0, y0, w, h = rect
    base = LAWN_OLIVE
    _olive_lawn(surface, rect, base)
    wall, roof, dark = _WALL_OLIVE, OLIVE_LIGHT, OLIVE_SHADOW
    olive, glass = OLIVE_DRAB, GLASS
    tar = HARDSTAND
    fence = rect.inflate(-5, -5)
    pad = fence.inflate(-2, -2)
    pygame.draw.rect(surface, tar, pad)
    by = pad.bottom - 16
    # the command building at the top left, with a flagpole beside it
    hq = pygame.Rect(pad.x + 3, pad.y + 3, max(26, int(pad.w * 0.3)), max(14, int(pad.h * 0.26)))
    _roofed(surface, hq, wall, TAN)
    pygame.draw.rect(surface, GREIGE, (hq.x + 3, hq.y + 3, hq.w - 6, 2))
    pygame.draw.rect(surface, glass, (hq.x + 3, hq.bottom - 3, hq.w - 6, 2))
    px = hq.right + 4
    pygame.draw.line(surface, SILVER, (px, hq.y), (px, hq.y + 9), 1)   # the flagpole
    pygame.draw.rect(surface, RED_SIGN, (px + 1, hq.y, 4, 3))
    # the helipad at the top right: a square pad with a yellow H and a helicopter parked on it
    hs = min(22, pad.right - 3 - (px + 10), int(pad.h * 0.34))
    if hs >= 14:
        hp = pygame.Rect(pad.right - 3 - hs, pad.y + 3, hs, hs)
        pygame.draw.rect(surface, CONCRETE_MID, hp)
        pygame.draw.rect(surface, YELLOW_SAFETY, hp, 1)
        cx, cy = hp.centerx, hp.centery
        pygame.draw.rect(surface, olive, (cx - 1, cy - 4, 3, 8))   # the body
        pygame.draw.rect(surface, dark, (cx - 1, cy + 3, 3, 3))   # the tail
        pygame.draw.line(surface, dark, (cx - 6, cy - 3), (cx + 6, cy + 3), 1)   # the rotor, as a crossed pair of blades
        pygame.draw.line(surface, dark, (cx - 6, cy + 3), (cx + 6, cy - 3), 1)
    hg = None
    # the hangar in the middle right: a long roof with ribs, doors at the bottom
    if pad.w >= 100 and pad.h >= 70:
        hg = pygame.Rect(pad.x + int(pad.w * 0.42), pad.y + 3 + max(14, int(pad.h * 0.26)) + 6, int(pad.w * 0.26), max(12, int(pad.h * 0.22)))
        if hg.right < pad.right - 3:
            pygame.draw.rect(surface, wall, hg)
            hr = _ribbed_roof(surface, hg, 2, roof, _shade(roof, 0.82), 4)
            pygame.draw.rect(surface, CONCRETE, (hg.x + 3, hg.bottom - 3, hg.w - 6, 3))
    # on a short block the hangar is smaller and sits between the command building row and the vehicle row
    elif pad.w >= 90 and 40 <= pad.h < 70:
        hy = pad.y + 3 + max(14, int(pad.h * 0.26)) + 4
        hh = pad.bottom - 18 - hy
        if hh >= 8:
            hg = pygame.Rect(pad.x + int(pad.w * 0.42), hy, int(pad.w * 0.26), hh)
            if hg.right < pad.right - 3:
                pygame.draw.rect(surface, wall, hg)
                hr = _ribbed_roof(surface, hg, 2, roof, _shade(roof, 0.82), 4)
                pygame.draw.rect(surface, CONCRETE, (hg.x + 3, hg.bottom - 2, hg.w - 6, 2))
            else:
                hg = None
    # the radar mast at the left: a squat base, a tall mast and crossed aerials
    rb = pygame.Rect(pad.x + 4, pad.y + 3 + max(14, int(pad.h * 0.26)) + 8, 7, 7)
    if rb.bottom < pad.bottom - 20:
        _roofed(surface, rb, wall, (150, 154, 148))
        pygame.draw.line(surface, dark, (rb.x - 2, rb.y + 3), (rb.right + 1, rb.y + 3), 1)
        pygame.draw.line(surface, dark, (rb.x + 3, rb.y - 2), (rb.x + 3, rb.bottom + 1), 1)
    # barracks huts in a row between the flagpole and the helipad, and supply crates beside the hangar
    hut_top = pad.y + 3
    hx = px + 8
    limit = (pad.right - 3 - hs - 4) if hs >= 14 else pad.right - 4
    hn = 0
    while hx + 11 <= limit and hn < 4:
        pygame.draw.rect(surface, wall, (hx, hut_top, 11, 8))
        pygame.draw.rect(surface, SAGE, (hx + 1, hut_top + 1, 9, 6))
        pygame.draw.line(surface, _shade(SAGE, 0.8), (hx + 5, hut_top + 1), (hx + 5, hut_top + 6), 1)
        hx += 14
        hn += 1
    if hg is not None and hg.right < pad.right - 3:
        for k, (ox, oy) in enumerate(((5, 2), (11, 2), (5, 8), (11, 8))):
            cx_, cy_ = hg.right + ox, hg.y + oy
            if cx_ + 5 < pad.right - 3:
                pygame.draw.rect(surface, BROWN_DARK, (cx_, cy_, 5, 5))
                pygame.draw.rect(surface, (150, 126, 84), (cx_ + 1, cy_ + 1, 3, 3))
    # a square fuel bund with three tanks under the radar mast
    fy = rb.bottom + 7
    if pad.h >= 100 and fy + 12 < pad.bottom - 22:
        pygame.draw.rect(surface, GRAVEL_LIGHT, (pad.x + 4, fy, 26, 12))
        for k in range(3):
            pygame.draw.rect(surface, wall, (pad.x + 6 + k * 8, fy + 2, 7, 8))
            pygame.draw.rect(surface, OLIVE_LIGHT, (pad.x + 7 + k * 8, fy + 3, 5, 6))
    # an internal road across the compound, above the bunkers, with a dashed centre line
    ry = by - 9
    if pad.h >= 60 and ry > pad.y + 30:
        pygame.draw.rect(surface, _shade(tar, 0.8), (pad.x, ry, pad.w, 5))
        for dx in range(pad.x + 3, pad.right - 6, 8):
            pygame.draw.line(surface, KHAKI_LIGHT, (dx, ry + 2), (dx + 3, ry + 2), 1)
    # a dark apron in front of the hangar with two more helicopters, and two anti-aircraft emplacements on the right
    if hg is not None and pad.h >= 100 and ry > hg.bottom + 14:
        ap = pygame.Rect(hg.x - 4, hg.bottom + 3, hg.w + 8, min(24, ry - hg.bottom - 6))
        pygame.draw.rect(surface, _shade(tar, 0.8), ap)
        for k in range(2):
            cx2, cy2 = ap.x + 12 + k * 22, ap.centery
            if cx2 + 6 < ap.right:
                pygame.draw.rect(surface, olive, (cx2 - 1, cy2 - 4, 3, 8))
                pygame.draw.rect(surface, dark, (cx2 - 1, cy2 + 3, 3, 3))
                pygame.draw.line(surface, dark, (cx2 - 6, cy2 - 3), (cx2 + 6, cy2 + 3), 1)
                pygame.draw.line(surface, dark, (cx2 - 6, cy2 + 3), (cx2 + 6, cy2 - 3), 1)
        for k in range(2):
            ax = pad.right - 18
            ay = hg.bottom + 4 + k * 20
            if ay + 12 < ry - 2 and ax > hg.right + 20:
                pygame.draw.rect(surface, DIRT, (ax, ay, 12, 12))
                pygame.draw.rect(surface, CONCRETE_MID, (ax + 2, ay + 2, 8, 8))
                pygame.draw.rect(surface, dark, (ax + 4, ay + 4, 4, 4))
                pygame.draw.line(surface, dark, (ax + 6, ay + 4), (ax + 6, ay), 1)
    # two earth-covered bunkers near the bottom: dirt mounds with a dark door
    if pad.h >= 60:
        for bx in (pad.x + int(pad.w * 0.34), pad.x + int(pad.w * 0.34) + 20):
            if bx + 16 < pad.right - 3:
                pygame.draw.rect(surface, BROWN_DARK, (bx, by, 16, 12))
                pygame.draw.rect(surface, KHAKI, (bx + 1, by + 1, 14, 9))
                pygame.draw.rect(surface, dark, (bx + 5, by + 9, 6, 3))
    # parked tanks at the right
    tx = pad.right - 30
    if pad.w >= 100 and pad.h >= 60 and tx > pad.x + int(pad.w * 0.34) + 40:
        for k in range(2):
            x = tx + k * 12
            _vehicle(surface, "tank", x, by - 2)
    # a line of supply trucks along the bottom, left of the tanks
    trx = pad.x + int(pad.w * 0.34) + 42
    if pad.w >= 100 and pad.h >= 60:
        k = 0
        while trx + 7 < pad.right - 36 and k < 4:
            _vehicle(surface, "truck", trx, by - 2)
            trx += 10
            k += 1
    # a short block: a row of vehicles lying sideways along the bottom, beside the gate, with a dashed road above them
    if pad.h < 60 and pad.h >= 22:
        vy = pad.bottom - 10
        vx = pad.x + 22
        if pad.h >= 40 and pad.w >= 70:
            pygame.draw.rect(surface, _shade(tar, 0.8), (pad.x, vy - 6, pad.w, 4))
            for dx in range(pad.x + 3, pad.right - 6, 8):
                pygame.draw.line(surface, KHAKI_LIGHT, (dx, vy - 5), (dx + 3, vy - 5), 1)
        for kind in ("tank", "truck", "bunker", "tank", "truck", "tank"):
            wv = 14 if kind == "tank" else 15 if kind == "truck" else 12
            if vx + wv > pad.right - 6:
                break
            if kind != "bunker":
                _vehicle(surface, kind, vx, vy, sideways=True)
            else:
                pygame.draw.rect(surface, BROWN_DARK, (vx, vy - 1, 12, 9))
                pygame.draw.rect(surface, KHAKI, (vx + 1, vy, 10, 6))
                pygame.draw.rect(surface, dark, (vx + 4, vy + 5, 4, 3))
            vx += wv + 3
    # the gate at the bottom left: a guard post, sandbags and a barrier pole
    gx = pad.x + 4
    pygame.draw.rect(surface, wall, (gx + 8, pad.bottom - 10, 7, 7))
    pygame.draw.rect(surface, roof, (gx + 9, pad.bottom - 9, 5, 5))
    pygame.draw.rect(surface, DIRT, (gx, pad.bottom - 10, 6, 3))   # the sandbags
    pygame.draw.line(surface, RED_BRIGHT, (gx, pad.bottom - 4), (gx + 7, pad.bottom - 4), 1)
    # the fence line and the four corner watchtowers
    pygame.draw.rect(surface, GRAVEL, fence, 1)
    for tx_, ty_ in ((fence.x, fence.y), (fence.right - 5, fence.y), (fence.x, fence.bottom - 5), (fence.right - 5, fence.bottom - 5)):
        pygame.draw.rect(surface, wall, (tx_ - 1, ty_ - 1, 6, 6))
        pygame.draw.rect(surface, (120, 130, 100), (tx_, ty_, 4, 4))
    pygame.draw.rect(surface, _shade(base, 0.45), rect, 1)

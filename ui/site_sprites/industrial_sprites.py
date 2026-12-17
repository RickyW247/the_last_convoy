"""Industrial sprites of the SCAVENGE minimap: warehouse, lumber yard, scrapyard, repair depot and auto shop. Each is drawn for a 100x70 block (scaled
for other sizes) and registered with @register_look."""
import random

import pygame

from theme import GREEN, ORANGE, ROAD
from .common_sprites import _body, _car, _outline, _pixel_text, _ribbed_roof, _roofed, _shade, _stripe_ground
from .palette_sprites import (
    GLASS, GLASS_BLUE, GLASS_SHINE, RED_SIGN, WHITE_WALL, WHITE_BODY, STEEL_DARK, STEEL, STEEL_LIGHT, SLATE, SILVER, STEEL_PALE, ROOF_GREY,
    CHARCOAL, DARK_METAL, TYRE, WORKSHOP_WALL, TREE_GREEN, GRAVEL, GRAVEL_LIGHT, HARDSTAND, CONCRETE, STONE, YELLOW_SAFETY, CAR_RED, CAR_BLUE,
    CAR_GREEN, CAR_GOLD, VEHICLE_WHITE, AMBER, PAD_GREY, TIMBER, TIMBER_DARK, TIMBER_DEEP, BLUE_MID, ORANGE_SIGN, YELLOW_GOLD, PURE_WHITE, EARTH,
    SAND, STEEL_RIB, STEEL_COOL, GOLD_DARK, TIMBER_LIGHT, TIMBER_PALE, RUST)
from .registry_sprites import register_look


def _wheel(surface, centre, radius, hub):
    """A wheel seen from the side: a tyre with a 1 px hub."""
    pygame.draw.circle(surface, TYRE, centre, radius)
    pygame.draw.circle(surface, hub, centre, 1)


@register_look("warehouse", ORANGE)
def _draw_warehouse(surface, rect, accent):
    """A warehouse from above, on the striped orange ground: a big ribbed roof with skylights and rooftop units, loading docks along the
    front with trailers backed into them, a tarmac yard, and (when the yard is deep enough) shipping containers and pallets."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    wall = SLATE
    bld = pygame.Rect(x0 + 5, y0 + 5, w - 10, max(22, int(h * 0.58)))
    yard = pygame.Rect(x0 + 1, bld.bottom, w - 2, y0 + h - 1 - bld.bottom)
    pygame.draw.rect(surface, tar, yard)
    # the roof
    pygame.draw.rect(surface, wall, bld)
    roof = _ribbed_roof(surface, bld, 2, ROOF_GREY, STEEL_RIB, 4, 3)   # corrugated ribs
    pygame.draw.line(surface, SILVER, (roof.x, roof.centery), (roof.right - 1, roof.centery), 1)   # the ridge of the roof
    for sx in range(roof.x + 6, roof.right - 14, 18):   # skylight panels along the roof
        pygame.draw.rect(surface, GLASS_BLUE, (sx, roof.y + 3, 10, 4))
        pygame.draw.rect(surface, GLASS_SHINE, (sx, roof.y + 3, 10, 1))
    for ux, uy in ((roof.right - 10, roof.y + 3), (roof.x + 4, roof.bottom - 9)):   # rooftop units
        pygame.draw.rect(surface, STEEL, (ux, uy, 6, 6))
        pygame.draw.circle(surface, SLATE, (ux + 3, uy + 3), 2)
    pygame.draw.rect(surface, RED_SIGN, (roof.x + 2, roof.bottom - 3, 14, 2))   # a company stripe on the front edge
    # loading docks along the front, with two trailers backed in
    docks = list(range(bld.x + 8, bld.right - 14, 14))
    for dx in docks:
        pygame.draw.rect(surface, CHARCOAL, (dx, bld.bottom - 3, 8, 4))
        pygame.draw.rect(surface, STEEL, (dx, bld.bottom - 3, 8, 1))
    cols = (WHITE_WALL, STEEL_PALE)
    room = yard.bottom - 1 - (bld.bottom + 1)   # the space below the docks: the trailer and its cab must fit in it
    tlen = min(13, room - 3)
    # shipping containers at the bottom right: two rows of two when the yard is deep (one row when it is shallow, one column when narrow)
    nrows = 2 if yard.h >= 19 else 1 if yard.h >= 10 else 0
    ncols = 2 if w >= 80 else 1
    zone = x0 + w - 5 - ncols * 17 if nrows else x0 + w   # the left edge of the container corner: no trailer goes past it
    for i, dx in enumerate(docks):
        if i % 2 == 0 and tlen >= 4 and dx + 8 < zone:
            tl = pygame.Rect(dx + 1, bld.bottom + 1, 6, tlen)
            pygame.draw.rect(surface, STEEL_DARK, tl)
            pygame.draw.rect(surface, cols[(i // 2) % 2], tl.inflate(-2, -1))
            pygame.draw.line(surface, STEEL_LIGHT, (tl.centerx, tl.y + 1), (tl.centerx, tl.bottom - 3), 1)
            pygame.draw.rect(surface, (186, 90, 40), (tl.x, tl.bottom, 6, 3))   # the cab at the far end
    colours = (CAR_RED, CAR_BLUE, CAR_GREEN, CAR_GOLD)
    for cj in range(nrows):
        for ci in range(ncols):
            col = colours[cj * 2 + ci]
            c = pygame.Rect(zone + ci * 17, y0 + h - 5 - nrows * 7 + cj * 7, 16, 6)
            _body(surface, c, col)
            for rx in range(c.x + 3, c.right - 2, 3):
                pygame.draw.line(surface, _shade(col, 0.75), (rx, c.y + 1), (rx, c.bottom - 2), 1)
    # pallets at the bottom left, only when the yard is deep enough to hold them beside the trailers
    for px, py in (((x0 + 6, y0 + h - 12), (x0 + 12, y0 + h - 12), (x0 + 6, y0 + h - 7), (x0 + 12, y0 + h - 7)) if yard.h >= 30 else ()):
        pygame.draw.rect(surface, TIMBER_PALE, (px, py, 5, 4))
        pygame.draw.rect(surface, TIMBER_DEEP, (px, py, 5, 4), 1)
    _outline(surface, rect, accent)


@register_look("lumber", GREEN)
def _draw_lumber(surface, rect, accent):
    """A lumber yard from above, on the striped green ground with a packed-earth yard: a sawmill with a ribbed metal roof, a conveyor to a
    sawdust pile and a dust collector, rows of logs, stacks of strapped plank bundles, a log loader, a timber truck or two, and trees along the top."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    dirt, dirt2 = EARTH, (136, 112, 78)
    yard = pygame.Rect(x0 + 4, y0 + 4, w - 8, h - 8)
    pygame.draw.rect(surface, dirt, yard)
    for gy in range(yard.y + 2, yard.bottom, 4):
        pygame.draw.line(surface, dirt2, (yard.x, gy), (yard.right - 1, gy), 1)
    # the sawmill: a long shed with a ribbed metal roof and a ridge
    mill = pygame.Rect(yard.x + 3, yard.y + 3, max(30, int(w * 0.46)), max(16, int(h * 0.3)))
    pygame.draw.rect(surface, (64, 72, 70), mill)
    mr = _ribbed_roof(surface, mill, 2, (118, 134, 126), (98, 114, 106), 3)
    pygame.draw.line(surface, (170, 184, 176), (mr.x, mr.centery), (mr.right - 1, mr.centery), 1)
    pygame.draw.rect(surface, GLASS_BLUE, (mr.x + 4, mr.y + 2, 8, 3))   # a skylight
    # a dust collector (a round silo) on the roof, off the centre
    dc = (mr.x + 8, mr.bottom - 5)
    pygame.draw.circle(surface, (80, 88, 90), dc, 4)
    pygame.draw.circle(surface, STEEL_PALE, dc, 3)
    pygame.draw.circle(surface, (130, 138, 140), dc, 1)
    # the conveyor out of the mill's right end to a sawdust pile
    cy = mill.centery
    if mill.right + 8 < yard.right - 4:
        pygame.draw.rect(surface, WORKSHOP_WALL, (mill.right, cy - 1, 8, 3))
        pygame.draw.circle(surface, (214, 186, 132), (mill.right + 11, cy), 4)
        pygame.draw.circle(surface, (232, 208, 156), (mill.right + 10, cy - 1), 2)
    # log piles under the mill: rows of logs lying side by side, filling the left part of the yard
    lw = int(w * 0.38)
    py = mill.bottom + 4
    bottom_lane = yard.bottom - 13   # the bottom strip is kept for the truck and the loader
    rng = random.Random(4)
    r_ = 0
    while py + r_ * 4 + 4 <= bottom_lane:
        lx = yard.x + 3
        while lx + 6 <= yard.x + 3 + lw:
            ln = min(rng.choice((9, 11, 13)), yard.x + 3 + lw - lx)
            c = rng.choice((TIMBER_DARK, TIMBER_LIGHT, TIMBER_DEEP))
            pygame.draw.rect(surface, _shade(c, 0.6), (lx, py + r_ * 4, ln, 4))
            pygame.draw.rect(surface, c, (lx + 1, py + r_ * 4 + 1, ln - 2, 2))
            lx += ln
        r_ += 1
        if r_ % 5 == 4:   # a lane between two piles, so the loader can get in
            r_ += 1
    # bundles of cut planks, strapped, in grids to the right of the log piles and beside the mill
    def bundles(area):   # stacks of 3 by 3 bundles, with a lane between the stacks
        by, i = area.y, 0
        while by + 6 <= area.bottom:
            bx, j = area.x, 0
            while bx + 12 <= area.right:
                pk = pygame.Rect(bx, by, 12, 6)
                pygame.draw.rect(surface, (206, 170, 106), pk)
                pygame.draw.rect(surface, (150, 116, 66), pk, 1)
                for sx in (pk.x + 3, pk.x + 8):
                    pygame.draw.line(surface, (96, 78, 50), (sx, pk.y), (sx, pk.bottom - 1), 1)
                bx += 13 + (7 if j % 3 == 2 else 0)
                j += 1
            by += 7 + (7 if i % 3 == 2 else 0)
            i += 1
    bundles(pygame.Rect(yard.x + 3 + lw + 8, mill.bottom + 4, yard.right - 3 - (yard.x + 3 + lw + 8), bottom_lane - (mill.bottom + 4)))
    if mill.right + 22 < yard.right - 8:
        bundles(pygame.Rect(mill.right + 24, yard.y + 4, yard.right - 3 - (mill.right + 24), mill.bottom - yard.y - 2))
    # a log loader (yellow) and a timber truck or two along the bottom strip
    ly = bottom_lane + 2
    pygame.draw.rect(surface, AMBER, (yard.x + 4, ly, 7, 5))
    pygame.draw.rect(surface, GOLD_DARK, (yard.x + 4, ly, 7, 5), 1)
    pygame.draw.line(surface, GOLD_DARK, (yard.x + 11, ly + 2), (yard.x + 17, ly - 2), 1)
    ty = yard.bottom - 8
    for tx in ((yard.x + int(w * 0.34), yard.x + int(w * 0.62)) if w >= 180 else (yard.x + int(w * 0.34),)):
        if tx + 24 < yard.right - 2:
            pygame.draw.rect(surface, WORKSHOP_WALL, (tx, ty, 18, 5))
            for lx in range(tx + 1, tx + 17, 4):
                pygame.draw.rect(surface, TIMBER, (lx, ty, 3, 4))
            pygame.draw.rect(surface, CAR_RED, (tx + 19, ty, 5, 5))
            pygame.draw.rect(surface, GLASS, (tx + 22, ty + 1, 2, 3))
    # trees round the edge, in the green outside the yard
    for tx_ in range(x0 + 4, x0 + w - 3, 9):
        pygame.draw.circle(surface, TREE_GREEN, (tx_, y0 + 2), 2)
    _outline(surface, rect, accent)


@register_look("scrapyard", ORANGE)
def _draw_scrapyard(surface, rect, accent):
    """A scrapyard from above, on the striped orange ground with a grey gravel yard inside a rusty corrugated fence with a gate: a site office,
    a car crusher, a crane with a magnet, rows of flattened cars, one big blocky pile of scrap metal, a pile of tyres and oil drums."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    rng = random.Random(11)
    yard = pygame.Rect(x0 + 4, y0 + 4, w - 8, h - 8)
    gravel, gravel2 = GRAVEL_LIGHT, HARDSTAND
    pygame.draw.rect(surface, gravel, yard)
    for gy in range(yard.y + 2, yard.bottom, 4):
        pygame.draw.line(surface, gravel2, (yard.x, gy), (yard.right - 1, gy), 1)
    gate = yard.x + int(yard.w * 0.62)
    # the fence: rusty corrugated sheets (a dark outline with a lighter strip inside), a gap for the gate at the bottom
    rust, rust2 = RUST, (176, 126, 92)
    pygame.draw.rect(surface, rust, yard, 2)
    pygame.draw.line(surface, rust2, (yard.x + 1, yard.y + 1), (yard.right - 2, yard.y + 1), 1)
    pygame.draw.line(surface, rust2, (yard.x + 1, yard.y + 1), (yard.x + 1, yard.bottom - 2), 1)
    for fx in range(yard.x + 2, yard.right - 1, 3):   # the corrugation, as short ticks along the top and bottom
        pygame.draw.line(surface, _shade(rust, 0.7), (fx, yard.y), (fx, yard.y), 1)
    pygame.draw.rect(surface, gravel, (gate - 4, yard.bottom - 2, 9, 2))   # the gate
    pygame.draw.rect(surface, SAND, (gate - 2, yard.bottom - 12, 5, 12))   # the way in, lighter packed earth
    ins = yard.inflate(-4, -4)
    # the site office, top left: a white cabin with a window and a roof unit
    off = pygame.Rect(ins.x + 1, ins.y + 1, 17, 10)
    _roofed(surface, off, STEEL_DARK, WHITE_BODY)
    pygame.draw.rect(surface, GLASS_BLUE, (off.x + 3, off.bottom - 4, 5, 2))
    pygame.draw.rect(surface, STEEL_LIGHT, (off.right - 8, off.y + 2, 5, 4))
    # the car crusher: a long steel box with yellow warning stripes
    cr = pygame.Rect(ins.x + int(ins.w * 0.42), ins.y + 1, min(26, int(ins.w * 0.26)), 9)
    _roofed(surface, cr, CHARCOAL, PAD_GREY)
    for sx in range(cr.x + 3, cr.right - 4, 5):
        pygame.draw.line(surface, YELLOW_SAFETY, (sx, cr.y + 1), (sx + 2, cr.bottom - 2), 1)
    # the crane at the right: a yellow cab on a round base, a long arm and a magnet
    cx, cy = ins.right - 9, ins.y + 9
    pygame.draw.circle(surface, WORKSHOP_WALL, (cx, cy), 6)
    pygame.draw.circle(surface, AMBER, (cx, cy), 4)
    pygame.draw.circle(surface, (150, 112, 20), (cx, cy), 1)
    ax, ay = cx - 12, cy + 10
    pygame.draw.line(surface, AMBER, (cx, cy), (ax, ay), 2)
    pygame.draw.circle(surface, DARK_METAL, (ax, ay), 3)
    pygame.draw.circle(surface, SLATE, (ax - 1, ay - 1), 1)
    # rows of flattened cars at the left: stacked, each a coloured slab with a darker roof and windscreen
    cols = ((150, 60, 52), (70, 100, 140), GRAVEL, (84, 120, 84), (180, 140, 60), (96, 70, 110), (60, 64, 70))
    cars_w = int(ins.w * 0.42)
    cy0 = off.bottom + 4
    row = 0
    while cy0 + row * 6 + 5 <= ins.bottom - 12:
        cxp = ins.x + 1
        while cxp + 10 <= ins.x + 1 + cars_w:
            c = rng.choice(cols)
            _body(surface, pygame.Rect(cxp, cy0 + row * 6, 10, 5), c)
            pygame.draw.rect(surface, _shade(c, 0.78), (cxp + 3, cy0 + row * 6 + 1, 3, 3))   # the crushed roof
            cxp += 11
        row += 1
        if row % 3 == 0:   # a lane between stacks
            cy0 += 4
    # one big pile of scrap metal filling the right of the yard: many overlapping rectangles, so the outline is blocky and uneven, with
    # a dark base, a dense scatter of grey, rust and rust-red scraps and a lighter, shinier heap in the middle
    px0, px1 = ins.x + int(ins.w * 0.52), ins.right - 2
    top, bot = cy + 14, ins.bottom - 14   # clear of the crane and of the gate and drums
    if px1 - px0 >= 16 and bot - top >= 14:
        reg = pygame.Rect(px0, top, px1 - px0, bot - top)
        mx, my = reg.centerx, reg.centery
        parts = []
        for _ in range(max(8, reg.w * reg.h // 90)):
            pw = rng.randint(max(6, reg.w // 5), max(8, reg.w // 2))
            ph = rng.randint(max(5, reg.h // 5), max(7, reg.h // 2))
            cx_ = mx + int(rng.gauss(0, reg.w * 0.2))
            cy_ = my + int(rng.gauss(0, reg.h * 0.2))
            p = pygame.Rect(cx_ - pw // 2, cy_ - ph // 2, pw, ph)
            p.x = max(reg.x, min(p.x, reg.right - p.w))
            p.y = max(reg.y, min(p.y, reg.bottom - p.h))
            parts.append(p)
        for p in parts:
            pygame.draw.rect(surface, (84, 74, 66), p)
        palette = (STEEL, (150, 92, 60), (176, 176, 180), (110, 78, 60), (200, 130, 70), (90, 94, 100), (136, 70, 52))
        for p in parts:
            for _ in range(p.w * p.h // 5):
                sw, sh = rng.choice(((4, 3), (5, 2), (3, 3), (6, 2)))
                ox, oy = rng.randint(p.x, max(p.x, p.right - sw)), rng.randint(p.y, max(p.y, p.bottom - sh))
                c = rng.choice(palette)
                pygame.draw.rect(surface, c, (ox, oy, sw, sh))
                pygame.draw.line(surface, _shade(c, 0.7), (ox, oy + sh - 1), (ox + sw - 1, oy + sh - 1), 1)
        for _ in range(reg.w * reg.h // 40):   # a lighter, shinier heap at the middle
            ox, oy = mx + int(rng.gauss(0, reg.w * 0.12)), my + int(rng.gauss(0, reg.h * 0.12))
            if any(p.collidepoint((ox, oy)) for p in parts):
                pygame.draw.rect(surface, rng.choice((STEEL_PALE, (214, 150, 90), ROOF_GREY)), (ox, oy, 3, 2))
    # tyres and drums near the gate and the bottom-left corner
    for tx in (ins.x + 4, ins.x + 10, ins.x + 16):
        _wheel(surface, (tx, ins.bottom - 4), 3, (96, 96, 102))
    for dx_, col in ((gate + 6, CAR_RED), (gate + 10, CAR_BLUE), (gate - 8, CAR_GREEN)):
        if dx_ + 2 < ins.right:
            pygame.draw.circle(surface, col, (dx_, ins.bottom - 5), 2)
            pygame.draw.circle(surface, _shade(col, 1.4), (dx_ - 1, ins.bottom - 6), 1)
    _outline(surface, rect, accent)


@register_look("auto_shop", ORANGE)
def _draw_auto_shop(surface, rect, accent):
    """An auto shop from above, on the striped orange ground: a workshop with a ribbed grey roof and AUTO on it, roll-up bay doors along
    the front, a small glass-fronted office beside it, a tarmac forecourt with cars waiting at the bays and a tow truck, and stacks of tyres and
    oil drums at the side."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    tar = _shade(ROAD, 0.85)
    wall = WORKSHOP_WALL
    glass = GLASS
    bld = pygame.Rect(x0 + 5, y0 + 5, int(w * 0.66), max(20, int(h * 0.5)))
    apron = pygame.Rect(x0 + 5, bld.bottom, w - 10, max(10, y0 + h - 4 - bld.bottom))
    pygame.draw.rect(surface, tar, apron)
    pygame.draw.rect(surface, tar, (bld.right + 4 + min(26, x0 + w - 5 - (bld.right + 2)), y0 + 5, max(0, x0 + w - 5 - (bld.right + 4 + min(26, x0 + w - 5 - (bld.right + 2)))), bld.h))   # tarmac right of the office too
    # the workshop: wall border, ribbed grey roof with a ridge, AUTO on the roof
    pygame.draw.rect(surface, wall, bld)
    rf = _ribbed_roof(surface, bld, 4, STEEL_COOL, STEEL_RIB, 4)
    pygame.draw.line(surface, SILVER, (rf.x, rf.y + 1), (rf.right - 1, rf.y + 1), 1)
    sc = 3 if rf.w >= 84 and rf.h >= 28 else 2 if rf.w >= 50 and rf.h >= 18 else 1 if rf.w >= 30 and rf.h >= 12 else 0
    if sc:
        lx = rf.x + int(rf.w * 0.3) - (4 * 3 + 3) * sc // 2
        ly = rf.centery - 5 * sc // 2 - 1
        _pixel_text(surface, "AUTO", lx, ly, ORANGE_SIGN, sc)
    # the bay doors along the front: dark open bays
    n = max(2, min(4, (bld.w - 6) // 15))
    doors = [pygame.Rect(bld.x + 4 + i * 15, bld.bottom - 4, 11, 4) for i in range(n)]
    for i, d in enumerate(doors):
        pygame.draw.rect(surface, DARK_METAL, d)
        pygame.draw.line(surface, YELLOW_SAFETY, (d.x, d.y), (d.right - 1, d.y), 1)   # a yellow edge on the door
    # the little office beside the workshop, with a glass front
    off = pygame.Rect(bld.right + 2, bld.y + 4, min(26, x0 + w - 5 - (bld.right + 2)), max(8, bld.h - 4))
    if off.w >= 8:
        _roofed(surface, off, wall, STONE)
        pygame.draw.rect(surface, glass, (off.x + 1, off.bottom - 3, off.w - 2, 2))
        pygame.draw.rect(surface, STEEL_LIGHT, (off.x + 3, off.y + 2, max(3, off.w - 8), 4))
    # cars waiting at the first bays, nose in, and a tow truck at the right
    clen = min(13, apron.h - 3)
    cols = (CAR_RED, CAR_BLUE, VEHICLE_WHITE)
    if clen >= 8:
        for i, d in enumerate(doors[:max(1, n - 1)]):
            c = pygame.Rect(d.x + 2, bld.bottom + 2 + (i % 2) * 2, 7, min(clen, y0 + h - 5 - (bld.bottom + 2 + (i % 2) * 2)))
            col = cols[i % len(cols)]
            _car(surface, c, col, glass, rear_window=True)
    sx0 = bld.right + 4 + min(26, x0 + w - 5 - (bld.right + 2))   # the tarmac strip right of the office: two cars parked there
    for i in range(2):
        cx = sx0 + 3 + i * 10
        if cx + 7 <= x0 + w - 5 and bld.h >= 22:
            c = pygame.Rect(cx, y0 + 8, 7, 12)
            col = cols[(i + 1) % 3]
            _car(surface, c, col, glass, rear_window=True)
    tx = bld.x + 6
    if apron.h >= 16 and tx + 14 <= apron.right - 2:
        ty = apron.bottom - 9
        tx = max(tx, apron.x + 28)
        pygame.draw.rect(surface, AMBER, (tx, ty, 14, 6))   # a yellow tow truck, flat bed and cab
        pygame.draw.rect(surface, (140, 100, 20), (tx, ty, 14, 6), 1)
        pygame.draw.rect(surface, glass, (tx + 11, ty + 1, 2, 4))
        pygame.draw.line(surface, (80, 60, 20), (tx + 2, ty + 3), (tx + 8, ty + 3), 1)
    # tyre stacks and oil drums beside the workshop, at the left of the forecourt
    for i, sx in enumerate((apron.x + 3, apron.x + 8)):
        if apron.h >= 14:
            _wheel(surface, (sx, apron.bottom - 4), 2, SLATE)
    for dx_, col in ((apron.x + 14, CAR_BLUE), (apron.x + 18, CAR_RED)):
        if apron.h >= 14 and dx_ + 2 < bld.right:
            pygame.draw.circle(surface, col, (dx_, apron.bottom - 4), 2)
            pygame.draw.circle(surface, _shade(col, 1.4), (dx_ - 1, apron.bottom - 5), 1)
    _outline(surface, rect, accent)


@register_look("repair", ORANGE)
def _draw_repair(surface, rect, accent):
    """A repair depot: a concrete yard with a big service hall (sawtooth roof, wide doors), a gantry crane over a lifting bay, a row of
    utility trucks, a stack of pipes, a salt pile and road cones."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    conc = STEEL
    yard = pygame.Rect(x0 + 5, y0 + 5, w - 10, h - 10)
    pygame.draw.rect(surface, conc, yard)
    for gx in range(yard.x + 12, yard.right, 12):
        pygame.draw.line(surface, _shade(conc, 0.9), (gx, yard.y), (gx, yard.bottom - 1), 1)   # slab joints
    wall = WORKSHOP_WALL
    hall = pygame.Rect(yard.x + 3, yard.y + 3, int(yard.w * 0.58), max(18, int(yard.h * 0.42)))
    pygame.draw.rect(surface, wall, hall)
    rf = hall.inflate(-4, -4)
    pygame.draw.rect(surface, GRAVEL, rf)
    for sx in range(rf.x, rf.right, 8):   # sawtooth roof: a light slope and a dark glass edge
        pygame.draw.rect(surface, CONCRETE, (sx, rf.y, 5, rf.h))
        pygame.draw.rect(surface, (96, 130, 160), (sx + 5, rf.y, 2, rf.h))
    n = max(2, min(4, (hall.w - 4) // 15))
    doors = [pygame.Rect(hall.x + 4 + i * 15, hall.bottom - 3, 11, 3) for i in range(n)]
    for d in doors:
        pygame.draw.rect(surface, DARK_METAL, d)
        pygame.draw.line(surface, YELLOW_SAFETY, (d.x, d.y), (d.right - 1, d.y), 1)
    # a gantry crane over the lifting bay at the right: two rails and a beam with a hook block
    gx0 = hall.right + 6
    gw = yard.right - 3 - gx0
    if gw >= 14:
        pygame.draw.rect(surface, YELLOW_GOLD, (gx0, yard.y + 4, 3, hall.h))
        pygame.draw.rect(surface, YELLOW_GOLD, (yard.right - 6, yard.y + 4, 3, hall.h))
        pygame.draw.rect(surface, YELLOW_SAFETY, (gx0, yard.y + 4 + hall.h // 2, gw - 3, 3))
        pygame.draw.rect(surface, CHARCOAL, (gx0 + gw // 2 - 3, yard.y + 4 + hall.h // 2 + 3, 4, 4))
    # a row of utility trucks along the bottom of the yard, nose up: cab and box
    ty = hall.bottom + 6
    tl = min(15, yard.bottom - 3 - ty)
    cols = ((226, 140, 36), YELLOW_SAFETY, (200, 70, 52), BLUE_MID)
    if tl >= 9:
        for i in range(min(7, (yard.w - 40) // 11)):
            tx = yard.x + 4 + i * 11
            if tx + 8 > yard.right - 4:
                break
            c = cols[i % 4]
            _body(surface, pygame.Rect(tx, ty, 8, tl), c)
            pygame.draw.rect(surface, GLASS, (tx + 2, ty + 2, 4, 3))   # windscreen
    # pipes stacked at the bottom left, cable drums beside them, a salt pile and cones at the bottom right
    by = ty + tl + 4
    if yard.bottom - 3 - by >= 12:
        for r in range(3):
            c = (70, 110, 150) if r % 2 else (90, 130, 170)
            pygame.draw.rect(surface, _shade(c, 0.6), (yard.x + 5, by + r * 4, 26, 4))
            pygame.draw.rect(surface, c, (yard.x + 6, by + r * 4 + 1, 24, 2))
        for dx in (36, 46):
            if dx + 8 > yard.w - 3:
                continue
            pygame.draw.rect(surface, TIMBER_DARK, (yard.x + dx, by, 8, 11))
            pygame.draw.rect(surface, (170, 120, 70), (yard.x + dx + 1, by + 1, 6, 9))
            pygame.draw.line(surface, TIMBER_DARK, (yard.x + dx + 1, by + 5), (yard.x + dx + 6, by + 5), 1)
        sx = yard.right - 34
        if sx > yard.x + 60:
            pygame.draw.polygon(surface, VEHICLE_WHITE, [(sx - 4, yard.bottom - 4), (sx + 4, yard.bottom - 14), (sx + 16, yard.bottom - 14), (sx + 24, yard.bottom - 4)])
            for cx in (sx + 24, sx + 28):
                surface.fill((236, 110, 30), (cx, yard.bottom - 6, 3, 4))
                surface.fill(PURE_WHITE, (cx, yard.bottom - 5, 3, 1))
    _outline(surface, rect, accent)

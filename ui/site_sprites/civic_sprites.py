"""Civic and community sprites of the SCAVENGE minimap: police station, hospital, church, school, fire station, survivor shelter, water tower,
swimming pool and suburb. Each is drawn for a 100x70 block (scaled for other sizes) and registered with @register_look."""
import math
import random

import pygame

from theme import BLUE, GREEN, ROAD, WHITE
from .common_sprites import (
    _GLYPHS, BAY_LINE, _car_side, _lawn_rows, _outline, _pixel_text, _roofed, _scale, _shade, _side_bays, _stripe_ground, _tarmac)
from .palette_sprites import (
    GLASS, GLASS_SHINE, RED_SIGN, RED_BRIGHT, LIGHT_BAR_BLUE, LIGHT_BAR_RED, WHITE_WALL, WHITE_BODY, MARKING_WHITE, LINE_WHITE, STEEL_DARK, STEEL,
    STEEL_LIGHT, SLATE, SILVER, TYRE, GRASS, DIRT, POST_BROWN, GRAVEL, HARDSTAND, CONCRETE, STONE, TAN, OLIVE_LIGHT, YELLOW_SAFETY, CAR_RED,
    CAR_BLUE, TAUPE, BROWN_GREY, DOOR_BROWN, SHRUB_GREEN, GREIGE, POST_GREY, BLUE_MID, BUSH_GREEN, EARTH, TAN_LIGHT, FENCE_GREY, STEEL_BLUE,
    STEEL_BLUE_LIGHT, STEEL_COOL, ROOF_COOL, WATER_BLUE, AQUA, RED_DARK, ICE_WHITE, LAMP_YELLOW, FENCE_BROWN)
from .registry_sprites import register_look


_FIRE_GLYPHS = {**_GLYPHS, "E": ("111", "100", "110", "100", "111")}   # FIRE has an E with a shorter middle bar


def _helipad(surface, pad, border=True):
    """A helipad: a grey pad (with a white edge unless border is False) carrying a white ring and an H."""
    pygame.draw.rect(surface, _shade(ROAD, 1.1), pad)
    if border:
        pygame.draw.rect(surface, MARKING_WHITE, pad, 1)
    pygame.draw.circle(surface, WHITE, pad.center, pad.w // 2 - 2, 1)
    h = pad.w // 5
    pygame.draw.line(surface, WHITE, (pad.centerx - h, pad.centery - h), (pad.centerx - h, pad.centery + h), 1)
    pygame.draw.line(surface, WHITE, (pad.centerx + h, pad.centery - h), (pad.centerx + h, pad.centery + h), 1)
    pygame.draw.line(surface, WHITE, (pad.centerx - h, pad.centery), (pad.centerx + h, pad.centery), 1)


AMBULANCE_RED = (200, 50, 50)   # the cross on the ambulances and on the hospital's roof


def _ambulance(surface, x, y):
    """An ambulance seen from above, nose right, 13x7: a white body, a light-blue windscreen, a blue/red light bar across the roof and
    a red plus with 2 px arms."""
    pygame.draw.rect(surface, WHITE_BODY, (x, y, 13, 7))
    pygame.draw.rect(surface, GLASS, (x + 11, y + 1, 2, 5))
    pygame.draw.rect(surface, LIGHT_BAR_BLUE, (x + 8, y, 1, 3))
    pygame.draw.rect(surface, LIGHT_BAR_RED, (x + 8, y + 3, 1, 4))
    pygame.draw.rect(surface, AMBULANCE_RED, (x + 1, y + 2, 6, 2))
    pygame.draw.rect(surface, AMBULANCE_RED, (x + 3, y, 2, 6))


def _draw_car(surface, x, y, patrol):
    """A car seen from above, facing right, 11x5. A patrol car is white with black ends, a windscreen and a blue/red light bar; any other
    is a grey car, the shared _car_side."""
    if patrol:
        pygame.draw.rect(surface, WHITE_BODY, (x, y, 11, 5))
        pygame.draw.rect(surface, TYRE, (x, y, 2, 5))
        pygame.draw.rect(surface, TYRE, (x + 9, y, 2, 5))
        pygame.draw.rect(surface, GLASS, (x + 7, y + 1, 2, 3))
        pygame.draw.rect(surface, LIGHT_BAR_BLUE, (x + 4, y, 1, 2))
        pygame.draw.rect(surface, LIGHT_BAR_RED, (x + 4, y + 3, 1, 2))
    else:
        _car_side(surface, pygame.Rect(x, y, 11, 5), (175, 181, 194), GLASS)


@register_look("police", BLUE)
def _draw_police(surface, rect, accent):
    """A police station, an L of blue-grey roofs: the main building (gold badge, helipad, window row) and a wing down the right
    side (door lines at both ends, a lattice radio mast seen from above in the middle), with a car park of small bays and
    patrol cars inside the L. Drawn for a 100x70 block and scaled to fit; a short wing has no mast."""
    _stripe_ground(surface, rect, accent)
    k = _scale(rect)
    wall, roof, gold = (30, 44, 82), (48, 68, 120), YELLOW_SAFETY
    bld = pygame.Rect(rect.x + 6, rect.y + 6, int(rect.w * 0.66), int(rect.h * 0.5))
    _roofed(surface, bld, wall, roof, 4)
    for x in range(bld.x + 5, bld.right - 4, 8):   # windows
        pygame.draw.rect(surface, (170, 190, 220), (x, bld.bottom - 4, 4, 2))
    cx, cy, rad = bld.x + int(bld.w * 0.28), bld.centery - 1, max(4, int(6 * k))   # the badge
    pygame.draw.circle(surface, gold, (cx, cy), rad)
    pygame.draw.circle(surface, wall, (cx, cy), rad - 2)
    pygame.draw.circle(surface, gold, (cx, cy), max(1, rad - 4))
    wing = pygame.Rect(bld.right - 2, bld.y + 6, int(rect.w * 0.2), (rect.bottom - 6) - (bld.y + 6))
    _roofed(surface, wing, wall, roof, 4)
    for dy in (wing.y + 4, wing.y + 8, wing.bottom - 5, wing.bottom - 9):   # two door lines at each end
        pygame.draw.line(surface, wall, (wing.x + 3, dy), (wing.right - 4, dy), 1)
    if wing.h >= 30:   # the mast: a square with an X, a centre dot and guy wires
        mx, my, mast = wing.centerx, wing.centery, (110, 118, 135)
        for dx, dy in ((-6, -5), (6, -5), (-6, 5), (6, 5)):
            pygame.draw.line(surface, ROOF_COOL, (mx, my), (mx + dx, my + dy), 1)
        pygame.draw.rect(surface, SILVER, (mx - 2, my - 2, 5, 5))
        pygame.draw.rect(surface, mast, (mx - 2, my - 2, 5, 5), 1)
        pygame.draw.line(surface, mast, (mx - 2, my - 2), (mx + 2, my + 2), 1)
        pygame.draw.line(surface, mast, (mx + 2, my - 2), (mx - 2, my + 2), 1)
        pygame.draw.rect(surface, WHITE_BODY, (mx, my, 1, 1))
    side = max(12, int(18 * k))   # the helipad, on the main roof clear of the centre tag
    pad = pygame.Rect(bld.right - 5 - side, bld.y + 3, side, side)
    _helipad(surface, pad, border=False)
    lot_h = max(12, int(rect.h * 0.26))
    lot = pygame.Rect(rect.x + 6, rect.bottom - lot_h - 3, wing.x - 3 - (rect.x + 6), lot_h)   # the car park, inside the L
    _tarmac(surface, lot)
    bays = max(1, (lot.w - 4) // 14)
    for i in range(bays):
        x = lot.x + 3 + i * 14
        _draw_car(surface, x, lot.centery - 2, (True, True, False, True, False, True)[i % 6])
        if i < bays - 1:
            pygame.draw.line(surface, BAY_LINE, (x + 12, lot.y + 2), (x + 12, lot.bottom - 3), 1)


@register_look("hospital", BLUE)
def _draw_hospital(surface, rect, accent):
    """A hospital: a pale main building with a big, bold red cross on its roof and a window row, a side wing (its back level with
    the main building's, its front a little further back) with a road in front of it down to the ambulance bay, a helipad in the
    top-right corner, and the bay along the bottom with ambulances seen from above (white roof, light-blue windscreen, a light
    bar across the roof, a bold red cross). On the same lighter blue as the building sprite. Drawn for a 100x70 block and
    scaled to fit."""
    _stripe_ground(surface, rect, accent)
    wall, roof, glass = (214, 218, 226), (232, 235, 241), GLASS
    k = _scale(rect)
    bld = pygame.Rect(rect.x + 6, rect.y + 6, int(rect.w * 0.62), int(rect.h * 0.62))
    _roofed(surface, bld, wall, roof, 4)
    for x in range(bld.x + 5, bld.right - 4, 8):   # windows
        pygame.draw.rect(surface, glass, (x, bld.bottom - 4, 4, 2))
    arm = min(max(4, int(11 * k)), (bld.h - 8) // 2)
    cx, cy = bld.x + int(bld.w * 0.3), bld.centery - 1
    thick = 2 * (max(4, int(8 * k)) // 3) + 3   # as thick as before the cross was lengthened; odd, so both arms centre on one pixel
    pygame.draw.rect(surface, AMBULANCE_RED, (cx - arm, cy - thick // 2, 2 * arm + 1, thick))
    pygame.draw.rect(surface, AMBULANCE_RED, (cx - thick // 2, cy - arm, thick, 2 * arm + 1))
    bay_h = max(10, int(rect.h * 0.2))
    bay = pygame.Rect(rect.x + 6, rect.bottom - bay_h - 3, rect.w - 12, bay_h)
    wing = pygame.Rect(bld.right - 2, bld.y, int(rect.w * 0.19), bld.h - 8)   # back level with the main building, front set back
    _roofed(surface, wing, wall, roof, 4)
    if bay.y > wing.bottom:   # the road in front of the wing, down to the ambulance bay
        _tarmac(surface, (wing.x + 2, wing.bottom, wing.w - 4, bay.y - wing.bottom + 1))
    side = max(15, int(20 * k)) | 1   # an odd size, so the helipad and its H have a centre pixel
    pad = pygame.Rect(rect.right - 6 - side, rect.y + 6, side, side)
    _helipad(surface, pad)
    _tarmac(surface, bay)
    for bx in (bay.x + 6, bay.x + int(bay.w * 0.55)):   # ambulances
        if bx + 13 > bay.right:
            continue
        _ambulance(surface, bx, bay.centery - 3)


@register_look("church", (120, 160, 110))
def _draw_church(surface, rect, accent):
    """A church on a striped lawn: a stone cross of a nave and a transept with pitched roofs (a lighter and a darker half either side of
    the ridge), a bell tower with a pyramid roof at the crossing, and a short path to a plain parking
    lot flush with the block's right edge (so it meets the road). The lot has small bays down both sides when it is wide enough."""
    pygame.draw.rect(surface, _shade(accent, 0.5), rect)
    _lawn_rows(surface, rect, accent)
    lot = pygame.Rect(rect.right - max(14, min(34, int(rect.w * 0.34))), rect.y, max(14, min(34, int(rect.w * 0.34))), rect.h)
    _tarmac(surface, lot)
    stone = STONE
    k = max(0.45, min(1.5, rect.w / 100, rect.h / 70))   # the cross is drawn for a 100x70 block and scaled to fit
    nave_h = max(5, int(12 * k))
    nave_x = rect.x + max(6, int(8 * k))
    nave = pygame.Rect(nave_x, rect.centery - nave_h // 2, max(8, min(max(14, int(40 * k)), lot.x - 6 - nave_x)), nave_h)
    arm_w, arm_h = max(5, int(12 * k)), max(10, int(32 * k))
    transept = pygame.Rect(nave.x + max(2, int(7 * k)), rect.centery - arm_h // 2, arm_w, arm_h)   # the upright: a cross
    light, dark = _shade(stone, 1.06), _shade(stone, 0.86)   # the two halves of a pitched roof, the light falling from the top left
    half = nave.h // 2
    pygame.draw.rect(surface, light, (nave.x, nave.y, nave.w, half))
    pygame.draw.rect(surface, dark, (nave.x, nave.y + half, nave.w, nave.h - half))
    half = transept.w // 2
    pygame.draw.rect(surface, light, (transept.x, transept.y, half, transept.h))
    pygame.draw.rect(surface, dark, (transept.x + half, transept.y, transept.w - half, transept.h))
    _tarmac(surface, (nave.right, rect.centery - 2, max(0, lot.x - nave.right), 4))   # the path
    # the bell tower at the crossing: a square that fits inside the crossing, with a pyramid roof (four shaded faces) and a small cross on top
    side = max(5, int(10 * k)) | 1
    cx, cy = transept.centerx, nave.centery
    tower = pygame.Rect(cx - side // 2, cy - side // 2, side, side)
    roof = BROWN_GREY
    pygame.draw.rect(surface, _shade(roof, 0.5), tower)
    inner = tower.inflate(-2, -2)
    pygame.draw.rect(surface, roof, inner)
    tl, tr, bl, br = inner.topleft, (inner.right - 1, inner.y), (inner.x, inner.bottom - 1), (inner.right - 1, inner.bottom - 1)
    for face, shade in (((tl, tr), 1.3), ((tl, bl), 1.08), ((tr, br), 0.82), ((bl, br), 0.62)):   # north, west, east, south
        pygame.draw.polygon(surface, _shade(roof, shade), (face[0], face[1], (cx, cy)))
    if side >= 9:
        pygame.draw.line(surface, WHITE_WALL, (cx, cy - 1), (cx, cy + 1), 1)
        pygame.draw.line(surface, WHITE_WALL, (cx - 1, cy), (cx + 1, cy), 1)
    else:
        surface.fill(WHITE_WALL, (cx, cy, 1, 1))
    if lot.w >= 26:   # small bays (4px wide, 8px deep) down both sides of a central aisle
        _side_bays(surface, lot, BAY_LINE, ("left", "right"), 7)


def _draw_school_unflipped(surface, rect, accent):
    """A school drawn with its parking strip on the left and the building at the top left; _draw_school flips it."""
    pygame.draw.rect(surface, _shade(accent, 0.5), rect)
    _lawn_rows(surface, rect, accent)
    k = _scale(rect)
    x0, y0, w, h = rect
    lot_w = max(11, int(w * 0.13))   # the parking strip (drawn on the left here; the whole sprite is flipped to put it on the right)
    x0, w = x0 + lot_w + 2, w - lot_w - 2   # everything else sits beside it
    main_h = h - 10
    wall, roof = (128, 70, 62), (172, 96, 80)
    asphalt, line = _shade(ROAD, 1.0), _shade(WHITE, 0.7)
    # buildings: a bar across the top and a wing down the left, round a playground
    bar = pygame.Rect(x0 + 5, y0 + 5, int(w * 0.62), max(12, int(h * 0.3)))
    wing = pygame.Rect(x0 + 5, y0 + 5, max(12, int(w * 0.2)), main_h)
    play = pygame.Rect(wing.right + 2, bar.bottom + 2, bar.right - wing.right - 2, wing.bottom - bar.bottom - 2)
    pygame.draw.rect(surface, asphalt, play)
    for r in (bar, wing):
        _roofed(surface, r, wall, roof, 4)
    for x in range(bar.x + 14, bar.right - 4, 7):   # classroom windows along the front of the bar
        pygame.draw.rect(surface, GLASS, (x, bar.bottom - 3, 3, 1))
    for y in range(wing.y + 16, wing.bottom - 4, 7):
        pygame.draw.rect(surface, GLASS, (wing.right - 3, y, 1, 3))
    # playground markings: a small court and a hopscotch strip, kept off the centre tag
    court = pygame.Rect(play.x + 3, play.bottom - max(10, int(14 * k)) - 3, max(16, int(26 * k)), max(10, int(14 * k)))
    pygame.draw.rect(surface, line, court, 1)
    pygame.draw.line(surface, line, (court.centerx, court.y), (court.centerx, court.bottom - 1), 1)
    pygame.draw.circle(surface, line, court.center, max(2, court.h // 4), 1)
    # sports field with a running track, on the right
    field = pygame.Rect(x0 + int(w * 0.72), y0 + 5, w - int(w * 0.72) - 5, main_h)
    pygame.draw.rect(surface, (186, 140, 96), field)
    inner = field.inflate(-6, -6)
    pygame.draw.rect(surface, GRASS, inner)
    pygame.draw.rect(surface, line, inner.inflate(-4, -4), 1)
    pygame.draw.line(surface, line, (inner.x + 2, inner.centery), (inner.right - 3, inner.centery), 1)
    # the parking strip: flush with the block's edge so it meets the road, with small bays and no cars
    lot = pygame.Rect(rect.x, rect.y, lot_w, rect.h)
    _tarmac(surface, lot)
    _side_bays(surface, lot, BAY_LINE, ("right",), 6, inset=1, top=3)
    pygame.draw.rect(surface, _shade(accent, 0.3), rect, 1)


@register_look("school", (90, 130, 80))
def _draw_school(surface, rect, accent):
    """A school seen from above: an L of brick roofs (long edge along the bottom, wing up the right) round a blacktop with a small
    court, a running track and field on the left, and a parking strip down the right edge that meets the road. Drawn upside down
    and back to front, then turned round, so the code keeps one set of coordinates."""
    tmp = pygame.Surface((rect.w, rect.h))
    _draw_school_unflipped(tmp, pygame.Rect(0, 0, rect.w, rect.h), accent)
    surface.blit(pygame.transform.flip(tmp, True, True), (rect.x, rect.y))


@register_look("suburb", GREEN)
def _draw_suburb(surface, rect, accent):
    """US suburb houses from above, on the striped lawn: two streets through the block (none along its edge: the city roads already
    surround it) with a house on each lot (gabled roof, lighter flat-roofed garage, driveway to the street), houses on both sides
    of each street, a tree here and there, and a narrow alley down the middle. Drawn for a 100x70 block and larger."""
    x0, y0, w, h = rect
    rng = random.Random(11)
    pygame.draw.rect(surface, _shade(accent, 0.5), rect)
    _lawn_rows(surface, rect, accent)
    road, walk = _shade(ROAD, 0.85), CONCRETE
    roofs = [STEEL_DARK, (122, 98, 84), SLATE, (140, 120, 96), TAUPE, STEEL]
    period = 36
    def hits_alley(x):
        return x - 2 < alley.right and alley.x < x + 14 + 2

    def lot(x, y, up):
        """A house at (x, y) 12x9; up: its driveway runs up to the street above it, otherwise down."""
        c = rng.choice(roofs)
        left = rng.random() < 0.5   # the garage on the left or right
        gx, mx = (x, x + 4) if left else (x + 8, x)
        pygame.draw.rect(surface, _shade(c, 0.6), (x, y, 12, 9))
        pygame.draw.rect(surface, c, (mx + 1, y + 1, 7, 7))
        pygame.draw.rect(surface, _shade(c, 0.82), (mx + 5, y + 1, 3, 7))
        pygame.draw.line(surface, _shade(c, 1.2), (mx + 4, y + 1), (mx + 4, y + 7), 1)
        pygame.draw.rect(surface, _shade(c, 1.12), (gx + 1, y + 1, 3, 7))   # the garage, a flat lighter roof
        dx = gx + 1
        if up:
            pygame.draw.rect(surface, walk, (dx, y - 3, 3, 3))
        else:
            pygame.draw.rect(surface, walk, (dx, y + 9, 3, 3))
        if rng.random() < 0.3 and x + (15 if left else -3) - 4 > x0 and x + 18 < x0 + w:
            tx = x + (15 if left else -3)
            pygame.draw.circle(surface, BUSH_GREEN, (tx, y + 4), 3)
            pygame.draw.circle(surface, SHRUB_GREEN, (tx - 1, y + 3), 1)
    alley = pygame.Rect(x0 + w // 2 - 2, y0, 4, h)   # a narrow alleyway down the middle, joining the streets
    sy = y0 + 15   # no street along the block's own edge (the city roads already surround it)
    while sy - 12 < y0 + h - 12:
        st = pygame.Rect(x0, sy, w, 5)
        pygame.draw.rect(surface, road, st)
        for x in range(st.x + 3, st.right - 4, 8):
            pygame.draw.line(surface, _shade(WHITE, 0.6), (x, st.centery), (x + 3, st.centery), 1)
        for x in range(x0 + 4, x0 + w - 32, 22):
            if not hits_alley(x):
                lot(x, sy - 12, False)   # facing the street below
            if sy + 8 + 9 <= y0 + h - 2 and not hits_alley(x + 10):
                lot(x + 10, sy + 8, True)   # facing the street above
        sy += 35
    pygame.draw.rect(surface, _shade(road, 0.9), alley)
    pygame.draw.rect(surface, road, alley.inflate(-2, 0))
    pygame.draw.rect(surface, _shade(accent, 0.3), rect, 1)


@register_look("water_tower", GREEN)
def _draw_water_tower(surface, rect, accent):
    """A water tower from above: a round silver-blue tank roof (spokes, a hatch in the middle) with the footings of its legs round it, on a
    gravel pad with a few darker stripes inside a fence, a small ground tank, a pump house and a pipe, on a lawn."""
    x0, y0, w, h = rect
    k = _scale(rect)
    pygame.draw.rect(surface, _shade(GREEN, 0.5), rect)
    _lawn_rows(surface, rect, GREEN)
    pad = rect.inflate(-10, -10)
    gravel = GRAVEL
    pygame.draw.rect(surface, gravel, pad)
    for y in range(pad.y + 5, pad.bottom - 4, 9):   # a few thicker, slightly darker stripes, so the pad is not plain
        pygame.draw.rect(surface, _shade(gravel, 0.88), (pad.x + 1, y, pad.w - 2, 2))
    pygame.draw.rect(surface, _shade(gravel, 0.55), pad, 1)   # the fence
    for x in range(pad.x + 4, pad.right - 3, 6):   # fence posts
        pygame.draw.rect(surface, _shade(gravel, 0.45), (x, pad.y, 1, 1))
        pygame.draw.rect(surface, _shade(gravel, 0.45), (x, pad.bottom - 1, 1, 1))
    r = int(min(h * 0.3, w * 0.19))
    cx, cy = x0 + int(w * 0.3), y0 + h // 2
    # the pipe and the pump house, drawn under the tower
    pump = pygame.Rect(x0 + int(w * 0.68), y0 + int(h * 0.58), max(12, int(w * 0.17)), max(9, int(h * 0.24)))
    pipe_y = pump.centery
    pygame.draw.line(surface, BLUE_MID, (cx, cy), (cx, pipe_y), 2)
    pygame.draw.line(surface, BLUE_MID, (cx, pipe_y), (pump.x, pipe_y), 2)
    _roofed(surface, pump, TAUPE, GREIGE, 4)
    pygame.draw.line(surface, BROWN_GREY, (pump.centerx, pump.y + 2), (pump.centerx, pump.bottom - 3), 1)
    # a small ground tank
    gt = (x0 + int(w * 0.8), y0 + int(h * 0.27))
    gr = max(5, int(h * 0.14))
    pygame.draw.circle(surface, STEEL, gt, gr)
    pygame.draw.circle(surface, (186, 198, 212), gt, gr - 2)
    pygame.draw.circle(surface, STEEL, gt, 1)
    # the tower's legs splay out past the tank: concrete footings in a ring, with braces back to the tank
    for i in range(6):
        a = i * math.pi / 3 + math.pi / 6
        fx, fy = cx + int(math.cos(a) * (r + 4)), cy + int(math.sin(a) * (r + 4))
        pygame.draw.line(surface, STEEL_DARK, (cx + int(math.cos(a) * (r - 2)), cy + int(math.sin(a) * (r - 2))), (fx, fy), 1)
        pygame.draw.rect(surface, HARDSTAND, (fx - 1, fy - 1, 3, 3))
    # the tower: its shadow, the catwalk ring, the roof with rings and spokes, the hatch
    pygame.draw.circle(surface, _shade(gravel, 0.7), (cx + 3, cy + 3), r)
    pygame.draw.circle(surface, STEEL_BLUE, (cx, cy), r)
    pygame.draw.circle(surface, (176, 192, 212), (cx, cy), r - 2)
    for i in range(10):   # spokes of the roof panels
        a = i * math.pi / 5
        pygame.draw.line(surface, STEEL_BLUE_LIGHT, (cx + int(math.cos(a) * r * 0.3), cy + int(math.sin(a) * r * 0.3)),
                         (cx + int(math.cos(a) * (r - 2)), cy + int(math.sin(a) * (r - 2))), 1)
    pygame.draw.circle(surface, (206, 218, 232), (cx, cy), max(3, int(r * 0.55)))
    pygame.draw.circle(surface, STEEL_BLUE_LIGHT, (cx, cy), max(3, int(r * 0.55)), 1)
    pygame.draw.circle(surface, STEEL_BLUE, (cx, cy), max(2, int(r * 0.2)))
    pygame.draw.circle(surface, WHITE_BODY, (cx - 1, cy - 1), 1)
    pygame.draw.rect(surface, _shade(GREEN, 0.3), rect, 1)


@register_look("pool", GREEN)
def _draw_pool(surface, rect, accent):
    """A public swimming pool from above, on the striped green lawn: a tiled deck inside a fence with a gate, a big lane pool (lane ropes,
    a deeper end), a changing-room building, loungers and a parasol, and a round paddling pool with a stair tower and a wavy water slide
    running into it."""
    x0, y0, w, h = rect
    k = _scale(rect)
    pygame.draw.rect(surface, _shade(GREEN, 0.5), rect)
    _lawn_rows(surface, rect, GREEN)
    deck = rect.inflate(-12, -12)
    tile = (206, 200, 186)
    pygame.draw.rect(surface, tile, deck)
    for y in range(deck.y + 4, deck.bottom - 2, 6):   # tile rows
        pygame.draw.line(surface, _shade(tile, 0.92), (deck.x + 1, y), (deck.right - 2, y), 1)
    fence = FENCE_GREY
    pygame.draw.rect(surface, fence, deck, 1)
    pygame.draw.rect(surface, tile, (deck.centerx - 5, deck.bottom - 1, 10, 1))   # the gate
    # the lane pool, with a deeper end and lane lines
    pool = pygame.Rect(deck.x + 5, deck.y + 5, int(deck.w * 0.66), int(deck.h * 0.5))
    pygame.draw.rect(surface, GLASS_SHINE, pool)
    water = pool.inflate(-2, -2)
    pygame.draw.rect(surface, WATER_BLUE, water)
    deep = pygame.Rect(water.right - max(8, water.w // 5), water.y, max(8, water.w // 5), water.h)
    pygame.draw.rect(surface, (40, 112, 182), deep)
    for y in range(water.y + 4, water.bottom - 2, 5):   # lane ropes
        for x in range(water.x + 1, water.right - 1, 4):
            pygame.draw.line(surface, WHITE_BODY, (x, y), (x + 1, y), 1)
    # the paddling pool: round and shallow, on the right
    pr = max(5, int(deck.h * 0.15))
    pc = (deck.right - pr - 6, deck.bottom - pr - 8)
    # the changing rooms, top right
    cr = pygame.Rect(deck.right - max(14, int(deck.w * 0.2)) - 4, deck.y + 4, max(14, int(deck.w * 0.2)), max(12, int(deck.h * 0.3)))
    _roofed(surface, cr, BROWN_GREY, (178, 160, 138))
    pygame.draw.line(surface, (148, 130, 112), (cr.centerx, cr.y + 2), (cr.centerx, cr.bottom - 3), 1)
    # loungers in a row below the pool, and a parasol by the paddling pool
    for x in range(pool.x + 2, pool.right - 8, 6):
        pygame.draw.rect(surface, WHITE_WALL, (x, pool.bottom + 3, 4, 2))
        pygame.draw.rect(surface, STEEL_COOL, (x, pool.bottom + 3, 4, 2), 1)
    px, py = deck.x + 9, pool.bottom + 12
    pygame.draw.circle(surface, RED_SIGN, (px, py), 3)
    pygame.draw.circle(surface, (140, 40, 38), (px, py), 3, 1)
    pygame.draw.circle(surface, RED_DARK, (px, py), 1)
    # the water slide: a stair tower and a wavy tube (a smooth wave, one and a half waves long) running into the paddling pool
    end = (pc[0] - pr + 2, pc[1])
    reach = max(22, int(deck.w * 0.3))
    tower = pygame.Rect(end[0] - reach - 6, pc[1] - 4, 8, 8)
    _roofed(surface, tower, BROWN_GREY, TAN)
    for sx in range(tower.x + 2, tower.right - 1, 2):   # the stairs
        pygame.draw.line(surface, BROWN_GREY, (sx, tower.y + 2), (sx, tower.bottom - 3), 1)
    x_start = tower.right - 1
    amp = 4
    wave = [(x, pc[1] + round(amp * math.sin(3 * math.pi * (x - x_start) / (end[0] - x_start))))
            for x in range(x_start, end[0] + 1)]
    for radius, col in ((3, (214, 120, 40)), (2, (246, 206, 60))):   # a round brush along the wave: a smooth tube
        for p in wave:
            pygame.draw.circle(surface, col, p, radius)
    pygame.draw.circle(surface, GLASS_SHINE, pc, pr)   # the paddling pool, drawn over the end of the tube
    pygame.draw.circle(surface, AQUA, pc, pr - 1)
    pygame.draw.circle(surface, ICE_WHITE, (pc[0] - pr + 3, pc[1]), 2)   # the splash where the slide lands
    pygame.draw.rect(surface, _shade(GREEN, 0.3), rect, 1)


@register_look("shelter", GREEN)
def _draw_shelter(surface, rect, accent):
    """A survivors' shelter from above, on the striped green ground: a fence round the compound with a gate and a dirt path, a long hall
    with a two-tone pitched roof, canvas tents, a campfire with log seats, a vegetable garden, a watchtower, sandbags and water barrels."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    dirt = (178, 150, 104)
    post = FENCE_BROWN
    fence = pygame.Rect(x0 + 4, y0 + 4, w - 8, h - 8)
    gx = x0 + int(w * 0.64)   # the gate, in the bottom fence
    # the fence: a thin rail with a post every 5px, and a gap for the gate
    pygame.draw.line(surface, post, (fence.x, fence.y), (fence.right - 1, fence.y), 1)
    pygame.draw.line(surface, post, (fence.x, fence.y), (fence.x, fence.bottom - 1), 1)
    pygame.draw.line(surface, post, (fence.right - 1, fence.y), (fence.right - 1, fence.bottom - 1), 1)
    pygame.draw.line(surface, post, (fence.x, fence.bottom - 1), (gx - 5, fence.bottom - 1), 1)
    pygame.draw.line(surface, post, (gx + 5, fence.bottom - 1), (fence.right - 1, fence.bottom - 1), 1)
    for fx in range(fence.x, fence.right, 5):
        pygame.draw.rect(surface, POST_BROWN, (fx, fence.y - 1, 2, 2))
        if not (gx - 6 <= fx <= gx + 6):
            pygame.draw.rect(surface, POST_BROWN, (fx, fence.bottom - 2, 2, 2))
    for fy in range(fence.y, fence.bottom, 5):
        pygame.draw.rect(surface, POST_BROWN, (fence.x - 1, fy, 2, 2))
        pygame.draw.rect(surface, POST_BROWN, (fence.right - 1, fy, 2, 2))
    # the hall: a long low building with a pitched roof (two tones either side of the ridge), a door on its front
    hall = pygame.Rect(x0 + int(w * 0.5), y0 + 10, int(w * 0.34), max(14, int(h * 0.3)))
    pygame.draw.rect(surface, (84, 66, 56), hall)
    half = (hall.h - 2) // 2
    pygame.draw.rect(surface, (176, 112, 86), (hall.x + 1, hall.y + 1, hall.w - 2, half))
    pygame.draw.rect(surface, (146, 90, 68), (hall.x + 1, hall.y + 1 + half, hall.w - 2, hall.h - 2 - half))
    pygame.draw.line(surface, (206, 140, 108), (hall.x + 1, hall.y + half), (hall.right - 2, hall.y + half), 1)   # the ridge
    for rx in range(hall.x + 4, hall.right - 2, 4):   # roof panel lines
        pygame.draw.line(surface, (120, 74, 56), (rx, hall.y + 1), (rx, hall.bottom - 2), 1)
    pygame.draw.rect(surface, WHITE_WALL, (hall.x + 3, hall.y + 2, 5, 5))   # a red cross sign on the roof
    pygame.draw.line(surface, RED_SIGN, (hall.x + 5, hall.y + 3), (hall.x + 5, hall.y + 5), 1)
    pygame.draw.line(surface, RED_SIGN, (hall.x + 4, hall.y + 4), (hall.x + 6, hall.y + 4), 1)
    door = (hall.centerx + 4, hall.bottom)
    pygame.draw.rect(surface, DOOR_BROWN, (door[0] - 1, door[1], 4, 2))
    # the path from the gate to the door
    pygame.draw.rect(surface, dirt, (gx - 3, fence.bottom - 3, 7, 4))
    pygame.draw.rect(surface, dirt, (gx - 1, door[1] + 2, 4, fence.bottom - 3 - door[1] - 2))
    pygame.draw.rect(surface, dirt, (min(gx - 1, door[0] - 1), door[1] + 2, abs(gx - door[0]) + 5, 4))
    # sandbags at the gate, one on each side
    for sx in (gx - 9, gx + 6):
        for i in range(2):
            pygame.draw.rect(surface, DIRT, (sx + i * 3, fence.bottom - 5, 3, 2))
            pygame.draw.rect(surface, (140, 126, 92), (sx + i * 3, fence.bottom - 5, 3, 2), 1)
    # tents on the left, ridge along the long side
    for tx, ty, col in ((x0 + 9, y0 + 12, TAN_LIGHT), (x0 + 24, y0 + 12, OLIVE_LIGHT), (x0 + 9, y0 + 24, OLIVE_LIGHT), (x0 + 24, y0 + 24, TAN_LIGHT)):
        t = pygame.Rect(tx, ty, 11, 8)
        pygame.draw.rect(surface, _shade(col, 0.55), t)
        pygame.draw.rect(surface, col, (t.x + 1, t.y + 1, t.w - 2, 3))
        pygame.draw.rect(surface, _shade(col, 0.82), (t.x + 1, t.y + 4, t.w - 2, 3))
        pygame.draw.line(surface, _shade(col, 1.15), (t.x + 1, t.y + 4), (t.right - 2, t.y + 4), 1)
    # a campfire with log seats, below the tents
    fx, fy = x0 + 20, y0 + h - 17
    pygame.draw.circle(surface, dirt, (fx, fy), 8)   # packed earth round the fire
    pygame.draw.circle(surface, POST_GREY, (fx, fy), 3)
    pygame.draw.circle(surface, (236, 140, 40), (fx, fy), 2)
    pygame.draw.circle(surface, LAMP_YELLOW, (fx, fy), 1)
    for lx, ly in ((fx - 6, fy), (fx + 6, fy), (fx, fy - 6), (fx, fy + 6)):
        pygame.draw.rect(surface, (96, 70, 48), (lx - 1, ly - 1, 3, 3))
    # water barrels beside the hall
    for bx_ in (hall.right + 1, hall.right + 4):
        pygame.draw.circle(surface, CAR_BLUE, (min(bx_, fence.right - 4), hall.bottom + 4), 2)
        pygame.draw.circle(surface, (120, 170, 220), (min(bx_, fence.right - 4), hall.bottom + 3), 1)
    # a vegetable garden at the right, beside the path, and a woodpile near the tents
    gar = pygame.Rect(gx + 8, hall.bottom + 12, max(10, fence.right - 4 - (gx + 8)), max(8, fence.bottom - 6 - (hall.bottom + 12)))
    pygame.draw.rect(surface, (104, 78, 54), gar)
    for gr in range(gar.y + 1, gar.bottom - 1, 3):
        pygame.draw.line(surface, (74, 138, 64), (gar.x + 1, gr), (gar.right - 2, gr), 1)
    for wx in range(x0 + 9, x0 + 9 + 12, 3):
        pygame.draw.rect(surface, (120, 88, 58), (wx, y0 + 38, 2, 4))
        pygame.draw.rect(surface, (90, 64, 42), (wx, y0 + 38, 2, 4), 1)
    # a watchtower in the top-left corner
    tw = pygame.Rect(fence.x + 1, fence.y + 1, 7, 7)
    _roofed(surface, tw, POST_BROWN, EARTH)
    pygame.draw.line(surface, (190, 160, 118), (tw.x + 1, tw.y + 1), (tw.right - 2, tw.bottom - 2), 1)
    _outline(surface, rect, accent)


@register_look("fire_station", BLUE)
def _draw_fire_station(surface, rect, accent):
    """A fire station from above, in the style of the hospital and the police station: the same blue striped ground and inset wall-and-roof look.
    A red-roofed station with FIRE and a hose tower on the roof and roll-up bay doors along the front, a tarmac apron across the bottom with fire
    engines (light-blue windscreens and a light bar like the ambulances) and an ambulance, a helipad and a small training yard beside it."""
    x0, y0, w, h = rect
    _stripe_ground(surface, rect, accent)
    k = _scale(rect)
    wall, roof, glass = (96, 34, 32), CAR_RED, GLASS
    bld = pygame.Rect(x0 + 6, y0 + 6, int(w * 0.64), int(h * 0.56))
    apron = pygame.Rect(x0 + 6, bld.bottom, w - 12, max(10, y0 + h - 3 - bld.bottom))   # down to 3px from the bottom edge, like the hospital's bay
    _tarmac(surface, apron)
    pygame.draw.rect(surface, wall, bld)
    rf = bld.inflate(-4, -4)
    pygame.draw.rect(surface, roof, rf)
    for ty in range(rf.y + 2, rf.bottom, 3):   # roof tiles
        pygame.draw.line(surface, _shade(roof, 0.86), (rf.x, ty), (rf.right - 1, ty), 1)
    pygame.draw.line(surface, _shade(roof, 1.25), (rf.x, rf.y + 1), (rf.right - 1, rf.y + 1), 1)
    sc = 4 if rf.w >= 120 and rf.h >= 50 else 3 if rf.w >= 84 and rf.h >= 30 else 2 if rf.w >= 50 and rf.h >= 18 else 1 if rf.w >= 30 and rf.h >= 12 else 0   # FIRE, the emblem on the roof: as big as the roof allows
    if sc:
        lx = rf.x + int(rf.w * 0.28) - (4 * 3 + 3) * sc // 2
        ly = rf.centery - 5 * sc // 2 - 1
        _pixel_text(surface, "FIRE", lx, ly, LINE_WHITE, sc, _FIRE_GLYPHS)
    # the bay doors, in the wall along the front
    n = max(2, min(5, (bld.w - 8) // 15))
    doors = [pygame.Rect(bld.x + 4 + i * 15, bld.bottom - 4, 11, 4) for i in range(n)]
    for d in doors:
        pygame.draw.rect(surface, SILVER, d)
        for sy in range(d.y + 1, d.bottom, 2):
            pygame.draw.line(surface, STEEL_LIGHT, (d.x, sy), (d.right - 1, sy), 1)
    # the engines, parked in front of the first doors, nose out
    elen = min(15, apron.h - 3)
    if elen >= 8:
        for i, d in enumerate(doors[:max(1, n - 1)]):
            e = pygame.Rect(d.x + 2, bld.bottom + 1 + (i % 2) * 2, 7, min(elen, y0 + h - 4 - (bld.bottom + 1 + (i % 2) * 2)))
            pygame.draw.rect(surface, RED_BRIGHT, e)
            pygame.draw.rect(surface, (120, 28, 26), e, 1)
            pygame.draw.line(surface, WHITE_WALL, (e.centerx, e.y + 2), (e.centerx, e.bottom - 6), 1)   # the ladder
            for ry in range(e.y + 3, e.bottom - 6, 3):
                pygame.draw.line(surface, STONE, (e.x + 2, ry), (e.right - 3, ry), 1)
            pygame.draw.rect(surface, glass, (e.x + 2, e.bottom - 5, 3, 3))   # the windscreen, the same light blue as the ambulances
            pygame.draw.rect(surface, LIGHT_BAR_BLUE, (e.x + 1, e.bottom - 7, 1, 1))   # the light bar, blue and red like the ambulances'
            pygame.draw.rect(surface, LIGHT_BAR_RED, (e.right - 3, e.bottom - 7, 1, 1))
    # the hose tower, on the roof at the right (the same border-and-roof look as the main building)
    if rf.w >= 40 and rf.h >= 14:
        tw = pygame.Rect(rf.right - 11, rf.y + 3, 9, 9)
        _roofed(surface, tw, wall, roof, 4)
        pygame.draw.line(surface, wall, (tw.x + 2, tw.y + 2), (tw.right - 3, tw.bottom - 3), 1)
        pygame.draw.line(surface, wall, (tw.right - 3, tw.y + 2), (tw.x + 2, tw.bottom - 3), 1)
    # beside the station: a helipad in the top-right corner (like the hospital's) with a small training yard under it
    tx = bld.right + 3
    colw = x0 + w - 6 - tx
    if colw >= 14:
        side = min(max(15, int(20 * k)) | 1, colw | 1 if colw % 2 else colw - 1)
        hp = pygame.Rect(x0 + w - 6 - side, y0 + 6, side, side)
        _helipad(surface, hp)
        # an ambulance on the apron under the yard
        bx, by = tx + 2, apron.bottom - 10
        if apron.h >= 16 and bx + 13 <= apron.right and by > bld.bottom:
            _ambulance(surface, bx, by)
        pad = pygame.Rect(tx, hp.bottom + 3, colw, bld.bottom - (hp.bottom + 3))
        if pad.h >= 10:
            pygame.draw.rect(surface, CONCRETE, pad)
            for jx in range(pad.x + 6, pad.right, 6):
                pygame.draw.line(surface, GRAVEL, (jx, pad.y), (jx, pad.bottom - 1), 1)
            burn = pygame.Rect(pad.x + 2, pad.y + 2, min(11, pad.w - 4), min(8, pad.h - 4))
            _roofed(surface, burn, TAUPE, (50, 46, 46), 4)
            pygame.draw.rect(surface, (236, 120, 40), (pad.right - 4, pad.bottom - 4, 2, 2))   # a cone
    pygame.draw.rect(surface, (200, 44, 40), (apron.right - 5, apron.y + 2, 3, 3))   # a hydrant

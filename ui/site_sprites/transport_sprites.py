"""Transport sprites of the SCAVENGE minimap: the highway (the open Starting Highway and the Mountain Pass road), the airfield and the marina,
each registered with @register_look. The highway is four lanes (two each way either side of a yellow median) along a whole row of the city,
drawn for any width and for a height of 35 px or more."""
import pygame

from theme import ORANGE, ROAD, ROAD_LINE, WHITE, MUTED, BLUE
from .common_sprites import _car_side, _clamp, _shade, _lawn_rows
from .palette_sprites import (
    GLASS, MARKING_WHITE, YELLOW_SAFETY, STONE, WHITE_BODY, TIMBER_LIGHT)
from .registry_sprites import register_look

_CAR_LENGTH = 11


@register_look("highway", ORANGE, context=True)
def _draw_highway(surface, rect, accent, rng, water_side=None):
    """A four-lane highway seen from above: white edge lines, a double yellow median down the middle, a dashed lane line in each carriageway
    and a few cars (the upper carriageway drives left, the lower one right). `rng` places the cars; `water_side` is not used (the marina's
    argument, see registry.py)."""
    x0, y0, w, h = rect
    pygame.draw.rect(surface, _shade(ROAD, 0.6), rect)
    edge = _shade(WHITE, 0.7)
    top, bottom, mid = y0 + 3, y0 + h - 4, y0 + h // 2
    pygame.draw.line(surface, edge, (x0 + 2, top), (x0 + w - 3, top), 1)
    pygame.draw.line(surface, edge, (x0 + 2, bottom), (x0 + w - 3, bottom), 1)
    for y in (mid - 2, mid + 1):   # the median: two solid yellow lines with a gap between them
        pygame.draw.line(surface, YELLOW_SAFETY, (x0 + 2, y), (x0 + w - 3, y), 1)
    bands = ((top + 1, mid - 2 - (top + 1), True), (mid + 2, bottom - (mid + 2), False))   # (first row, height, drives left)
    lanes = []   # (centre row, height, drives left) of each of the four lanes
    for first, height, left in bands:
        lane_h = height // 2
        for k in range(2):
            lanes.append((first + k * lane_h + lane_h // 2, lane_h, left))
        divider = first + lane_h
        for x in range(x0 + 4, x0 + w - 8, 14):   # the dashed line between the two lanes of a carriageway
            pygame.draw.line(surface, ROAD_LINE, (x, divider), (x + 6, divider), 1)
    car_w = _clamp(min(lane[1] for lane in lanes) - 4, 4, 7)
    taken = {i: [] for i in range(len(lanes))}   # x of the cars already in each lane, so two cars never overlap
    for _ in range(max(2, w // 90)):
        i = rng.randrange(len(lanes))
        centre, _, left = lanes[i]
        for _try in range(6):
            x = rng.randint(x0 + 4, max(x0 + 4, x0 + w - 4 - _CAR_LENGTH))
            if all(abs(x - other) >= _CAR_LENGTH + 3 for other in taken[i]):
                taken[i].append(x)
                car = pygame.Rect(x, centre - car_w // 2, _CAR_LENGTH, car_w)
                _car_side(surface, car, _shade(accent, rng.uniform(0.9, 1.2)), GLASS, left)
                break


@register_look("airfield", (110, 150, 90))
def _draw_airfield(surface, rect, accent):
    """An airfield: an apron along one side (hangars, a terminal and parked planes) joined by taxiways to a runway, on a striped
    lawn. The runway runs along the block's longer side: horizontal on a wide block, vertical on a tall one (apron on the left).
    Drawn in (u, v) = (along, across) and mapped to the screen, so one drawing serves both; sized from the block."""
    vertical = rect.h > rect.w
    length, thick = (rect.h, rect.w) if vertical else (rect.w, rect.h)

    def pt(u, v):
        return (rect.x + v, rect.y + u) if vertical else (rect.x + u, rect.y + v)

    def rc(u, v, du, dv):
        return pygame.Rect(rect.x + v, rect.y + u, dv, du) if vertical else pygame.Rect(rect.x + u, rect.y + v, du, dv)

    def line(color, u0, v0, u1, v1):
        pygame.draw.line(surface, color, pt(u0, v0), pt(u1, v1), 1)

    pygame.draw.rect(surface, _shade(accent, 0.55), rect)
    _lawn_rows(surface, rect, accent)
    tarmac, plane, taxi_line = _shade(ROAD, 0.85), MARKING_WHITE, YELLOW_SAFETY
    ah = max(8, int(thick * 0.32))   # the apron's depth
    pygame.draw.rect(surface, tarmac, rc(3, 3, length - 6, ah))
    hangar_h = max(4, int(ah * 0.42))
    terminal = length >= 140
    limit = length - 3 - (50 if terminal else 6)
    for u in range(8, limit - 24, 30):   # hangars
        pygame.draw.rect(surface, _shade(MUTED, 0.9), rc(u, 5, 24, hangar_h))
        pygame.draw.rect(surface, _shade(MUTED, 1.3), rc(u, 5, 24, hangar_h), 1)
        line(_shade(MUTED, 0.6), u + 12, 6, u + 12, 3 + hangar_h)
    if terminal:
        pygame.draw.rect(surface, STONE, rc(length - 49, 5, 40, hangar_h))
        pygame.draw.rect(surface, (120, 150, 190), rc(length - 45, 7, 32, max(1, hangar_h // 3)))
    edge = 3 + ah
    if ah >= 14:   # planes parked on the apron
        for u in range(25, limit - 10, 38):
            line(plane, u - 5, edge - 5, u + 5, edge - 5)
            line(plane, u, edge - 8, u, edge - 2)
    line(taxi_line, 3, edge, length - 4, edge)
    width = max(7, int(thick * 0.23))   # the runway
    top = thick - width - max(4, int(thick * 0.1))
    pygame.draw.rect(surface, _shade(ROAD, 0.7), rc(4, top, length - 8, width))
    for u in range(10, length - 14, 12):
        line(WHITE, u, top + width // 2, u + 6, top + width // 2)
    pygame.draw.rect(surface, WHITE, rc(6, top + 2, 3, width - 4))
    pygame.draw.rect(surface, WHITE, rc(length - 9, top + 2, 3, width - 4))
    for f in ((0.22, 0.70) if length >= 140 else (0.25,)):   # taxiways, clear of the centre tag
        u = int(length * f)
        pygame.draw.rect(surface, tarmac, rc(u, edge, 9, top - edge + 1))
        line(taxi_line, u + 4, edge, u + 4, top)


def _marina_sprite(surface, rect, accent, rng):
    """A marina: water like the lake's (waves, lighter shore line), a quay along the bottom with a boathouse, and wooden piers
    reaching into the water with small boats moored beside them. A small block gets two piers and fewer boats, so the centre
    tag stays clear."""
    water, wave, shore = _shade(accent, 0.55), _shade(accent, 0.95), _shade(accent, 1.35)
    pygame.draw.rect(surface, water, rect)
    for y in range(rect.y + 4, rect.bottom - 2, 8):
        for x in range(rect.x + 3 + (y // 8 % 2) * 5, rect.right - 6, 12):
            if rng.random() < 0.8:
                pygame.draw.line(surface, wave, (x, y), (x + 4, y), 2)
    quay_h = max(8, int(rect.h * 0.2))
    quay = pygame.Rect(rect.x, rect.bottom - quay_h, rect.w, quay_h)
    pygame.draw.rect(surface, (118, 108, 92), quay)
    pygame.draw.line(surface, shore, (quay.x, quay.y), (quay.right - 1, quay.y), 2)
    house = pygame.Rect(quay.x + 5, quay.y + 2, min(20, rect.w // 4), quay_h - 4)   # the boathouse
    pygame.draw.rect(surface, (150, 70, 56), house)
    pygame.draw.rect(surface, (110, 50, 40), house, 1)
    wood, plank = TIMBER_LIGHT, (170, 128, 80)
    pier_len = int(rect.h * 0.62)
    small = rect.w < 90
    fractions = (0.30, 0.74) if small else (0.30, 0.62, 0.86)
    piers = [rect.x + int(rect.w * f) for f in fractions]
    for i, x in enumerate(piers):
        top = quay.y - pier_len + (i % 2) * 6
        pygame.draw.rect(surface, wood, (x, top, 4, quay.y - top + 2))
        for y in range(top + 2, quay.y, 4):
            pygame.draw.line(surface, plank, (x, y), (x + 3, y), 1)
    boats = [(piers[0] + 7, quay.y - 22, WHITE_BODY), (piers[1] - 9, quay.y - 14, (210, 90, 70))]
    if not small:
        boats += [(piers[1] + 7, quay.y - 30, WHITE_BODY), (piers[2] - 9, quay.y - 24, (235, 215, 120))]
    for bx, by, color in boats:
        if rect.x < bx and bx + 6 < rect.right and by > rect.y + 2:
            pygame.draw.ellipse(surface, color, (bx, by, 6, 11))
            pygame.draw.line(surface, _shade(color, 0.6), (bx + 3, by + 2), (bx + 3, by + 8), 1)


_OPPOSITE_SIDE = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}


def _marina_turn(sides):
    """The side the marina's open water is drawn on (its quay is on the opposite side): a water side whose opposite is land, so the quay
    faces the land. When the water runs through the block (a channel, the sides at both ends are water), the quay goes on a land side
    across the channel (the left one first), never along it. None for a marina with no water round it."""
    if not sides:
        return None   # a marina with no water round it stays upright (the quay along the bottom)
    for side in sides:
        if _OPPOSITE_SIDE[side] not in sides:
            return side
    land = [side for side in ("left", "right", "top", "bottom") if side not in sides]
    return _OPPOSITE_SIDE[land[0]] if land else sides[0]


@register_look("marina", BLUE, context=True, outline=False)
def _draw_marina(surface, rect, accent, rng, water_side=None):
    """The marina block. `water_side` is None, or the side(s) ("top", "bottom", "left", "right") where the river lies against the block (the road
    between them is flooded, see _build): the water then runs on into the river with no outline on those sides, and the quay and boathouse are on
    the far side. A single side as a string also works. The first side orients the sprite: it is drawn upright (water on top), then flipped or
    turned so the water is on that side. The outline is added last, on the finished sprite, and only on the sides that do not touch water."""
    sides = (water_side,) if isinstance(water_side, str) else tuple(water_side or ())
    main = _marina_turn(sides)
    sideways = main in ("left", "right")
    size = (rect.h, rect.w) if sideways else rect.size   # drawn upright, so a sideways marina is drawn turned and then rotated
    box = pygame.Rect(0, 0, *size)
    sprite = pygame.Surface(size)
    _marina_sprite(sprite, box, accent, rng)
    if main == "bottom":
        sprite = pygame.transform.flip(sprite, False, True)
    elif main == "left":   # the water side (top) turns to the left
        sprite = pygame.transform.rotate(sprite, 90)
    elif main == "right":
        sprite = pygame.transform.rotate(sprite, -90)
    edge = _shade(accent, 1.3)
    w, h = sprite.get_size()
    edges = {"top": ((0, 0), (w - 1, 0)), "bottom": ((0, h - 1), (w - 1, h - 1)),
             "left": ((0, 0), (0, h - 1)), "right": ((w - 1, 0), (w - 1, h - 1))}
    for side, (start, end) in edges.items():
        if side not in sides:   # no line where the block meets the river's water (or on the water side)
            pygame.draw.line(sprite, edge, start, end, 1)
    surface.blit(sprite, rect.topleft)
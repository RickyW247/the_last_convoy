"""Space sprites of the SCAVENGE minimap: the launch complex (the secret Launch Pad stop of the Rocket Man mission), registered with
@register_look. It is a big site (data/map_data.SITE_SPAN gives it a 4x4 block of the city, fewer where the grid is smaller), so it is
drawn from the size of its block, not for the 100x70 of a normal block."""
import math
import random

import pygame

from theme import ROAD_LINE
from .common_sprites import _car_side, _ribbed_roof, _roofed, _shade, _tarmac
from .palette_sprites import (
    BLUE_MID, CHARCOAL, CONCRETE, CONCRETE_COOL, DARK_METAL, FENCE_GREY, GLASS, ICE_WHITE, MARKING_WHITE, OLIVE_LIGHT, POST_GREY,
    PURE_WHITE, RED_BRIGHT, ROOF_GREY, SILVER, SHRUB_GREEN, STEEL, STEEL_DARK, STEEL_BLUE, STEEL_BLUE_LIGHT, STEEL_LIGHT, STEEL_PALE, STEEL_RIB,
    TYRE, VEHICLE_WHITE, WHITE_BODY, WHITE_WALL, WORKSHOP_WALL, YELLOW_GOLD, YELLOW_SAFETY, ORANGE_SIGN)
from .registry_sprites import register_look

_LIGHT = (0.8, 0.6)   # the way the shadows fall (the sun is up on the left)


def _hazard_border(surface, box, step, thick):
    """A dark band round `box` with yellow hazard dashes along it."""
    pygame.draw.rect(surface, DARK_METAL, box, thick)
    for x in range(box.x, box.right, step * 2):
        w = min(step, box.right - x)
        surface.fill(YELLOW_SAFETY, (x, box.y, w, thick))
        surface.fill(YELLOW_SAFETY, (x, box.bottom - thick, w, thick))
    for y in range(box.y, box.bottom, step * 2):
        h = min(step, box.bottom - y)
        surface.fill(YELLOW_SAFETY, (box.x, y, thick, h))
        surface.fill(YELLOW_SAFETY, (box.right - thick, y, thick, h))


def _shadow(surface, centre, half_width, length, colour):
    """The long shadow of something tall, falling away from the sun: a strip from `centre`, `half_width` each side, `length` long."""
    dx, dy = _LIGHT
    px, py = -dy, dx
    cx, cy = centre
    a = (cx + px * half_width, cy + py * half_width)
    b = (cx - px * half_width, cy - py * half_width)
    pygame.draw.polygon(surface, colour, (a, b, (b[0] + dx * length, b[1] + dy * length), (a[0] + dx * length, a[1] + dy * length)))


def _tank(surface, centre, radius, colour):
    """A round storage tank seen from above: a rim, a lit dome and a hatch."""
    pygame.draw.circle(surface, _shade(colour, 0.6), centre, radius)
    pygame.draw.circle(surface, colour, centre, max(1, radius - 1))
    pygame.draw.circle(surface, _shade(colour, 0.85), centre, max(1, int(radius * 0.6)), 1)
    pygame.draw.circle(surface, _shade(colour, 0.7), (centre[0] + radius // 4, centre[1] + radius // 4), max(1, radius // 4))
    pygame.draw.circle(surface, PURE_WHITE, (centre[0] - radius // 3, centre[1] - radius // 3), max(1, radius // 5))


@register_look("launch_pad", (160, 142, 104))
def _draw_launch_pad(surface, rect, accent):
    """A rocket launch complex (a Starship site) seen from above, on coastal scrub inside a fence: a big concrete pad with the launch
    mount (a scorched ring over a flame trench) carrying the Super Heavy and Starship stack, whose long shadow falls across the pad, and
    the launch tower beside it with two chopstick arms reaching in; lightning masts at the corners of the pad, the high bay with a
    Starship on its transporter, the propellant tank farm with its pipes to the pad, a water tank, the control bunker, and the access
    road along the bottom. Sized from the block (any size from 100x70 up, drawn clipped to it), so a 4x4 block and a smaller one both work."""
    rng = random.Random(f"launch-pad|{rect.w}x{rect.h}")
    x0, y0, w, h = rect
    s = max(0.45, min(1.6, h / 220))

    def n(v):
        return max(1, round(v * s))

    def fx(f):
        return x0 + int(w * f)

    old_clip = surface.get_clip()
    surface.set_clip(rect.clip(old_clip))

    # the ground: coastal scrub with pale salt patches
    ground = _shade(accent, 0.8)
    pygame.draw.rect(surface, ground, rect)
    for _ in range(max(6, w * h // 1400)):
        px, py = rng.randint(x0, x0 + w - 1), rng.randint(y0, y0 + h - 1)
        pygame.draw.ellipse(surface, _shade(accent, rng.uniform(0.88, 0.97)), (px, py, rng.randint(n(8), n(22)), rng.randint(n(3), n(7))))
    for _ in range(max(8, w * h // 1100)):
        px, py = rng.randint(x0, x0 + w - 1), rng.randint(y0, y0 + h - 1)
        surface.fill(rng.choice((SHRUB_GREEN, OLIVE_LIGHT)), (px, py, n(3), n(2)))

    # the access road along the bottom (it leaves the block on both sides, towards City 4) and the spur up to the pad
    road = pygame.Rect(x0, y0 + h - n(9) - n(6), w, n(9))
    _tarmac(surface, road)
    for x in range(x0 + 3, x0 + w - 6, 12):
        pygame.draw.line(surface, ROAD_LINE, (x, road.centery), (x + 5, road.centery), 1)

    # the pad
    top, bottom = y0 + n(9), road.y - n(11)
    side = int(min(bottom - top, w * 0.42))
    cx = x0 + max(int(w * 0.37), side // 2 + n(24))
    cy = (top + bottom) // 2
    pad = pygame.Rect(0, 0, side, side)
    pad.center = (cx, cy)
    spur = pygame.Rect(pad.centerx - n(5), pad.bottom - 1, n(10), road.y - pad.bottom + 2)
    _tarmac(surface, spur)

    # the fence round the whole compound, with a gate where the spur goes through
    fence = pygame.Rect(x0 + n(4), y0 + n(4), w - 2 * n(4), road.y - y0 - n(4) - n(3))
    pygame.draw.rect(surface, FENCE_GREY, fence, 1)
    for x in range(fence.x, fence.right, n(8)):
        surface.fill(POST_GREY, (x, fence.y - 1, 2, 3))
        surface.fill(POST_GREY, (x, fence.bottom - 2, 2, 3))
    for y in range(fence.y, fence.bottom, n(8)):
        surface.fill(POST_GREY, (fence.x - 1, y, 3, 2))
        surface.fill(POST_GREY, (fence.right - 2, y, 3, 2))
    for gx in (spur.x - 2, spur.right):
        surface.fill(YELLOW_GOLD, (gx, fence.bottom - 3, 3, 5))

    pygame.draw.rect(surface, CONCRETE, pad)
    joint = _shade(CONCRETE, 0.8)
    for k in range(pad.x + n(14), pad.right - 2, n(14)):
        pygame.draw.line(surface, joint, (k, pad.y + 1), (k, pad.bottom - 2), 1)
    for k in range(pad.y + n(14), pad.bottom - 2, n(14)):
        pygame.draw.line(surface, joint, (pad.x + 1, k), (pad.right - 2, k), 1)
    _hazard_border(surface, pad, n(5), max(1, n(2)))

    # the mount: scorched concrete, the flame trench running west, the launch table ring on four legs
    r = max(5, int(side * 0.17))   # radius of the booster
    mx, my = pad.centerx - n(6), pad.centery
    pygame.draw.circle(surface, _shade(CONCRETE, 0.62), (mx, my), int(r * 2.0))
    pygame.draw.circle(surface, _shade(CONCRETE, 0.5), (mx, my), int(r * 1.7))
    trench_h = max(n(5), int(r * 0.9))
    trench = pygame.Rect(pad.x + n(2), my - trench_h // 2, mx - pad.x - n(2), trench_h)
    pygame.draw.rect(surface, DARK_METAL, trench)
    for x in range(trench.x + n(3), trench.right, n(4)):
        pygame.draw.line(surface, CHARCOAL, (x, trench.y), (x, trench.bottom - 1), 1)
    pygame.draw.circle(surface, DARK_METAL, (mx, my), int(r * 1.5))
    pygame.draw.circle(surface, STEEL_DARK, (mx, my), int(r * 1.5), 1)
    leg = max(2, n(4))
    for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        lx, ly = mx + int(dx * r * 1.1), my + int(dy * r * 1.1)
        surface.fill(STEEL, (lx - leg // 2, ly - leg // 2, leg, leg))

    # lightning masts at the corners of the pad, each with its thin shadow
    for mxs, mys in ((pad.x + n(9), pad.y + n(9)), (pad.right - n(10), pad.y + n(9)),
                     (pad.x + n(9), pad.bottom - n(10)), (pad.right - n(10), pad.bottom - n(10))):
        pygame.draw.line(surface, _shade(CONCRETE, 0.5), (mxs, mys), (mxs + n(14), mys + n(10)), 1)
        surface.fill(STEEL_LIGHT, (mxs - 1, mys - 1, 3, 3))

    # the stack: its shadow first, then the booster with its grid fins, the ship on top of it
    surface.set_clip(pad.clip(old_clip))   # the shadows stay on the pad
    _shadow(surface, (mx, my), r * 0.7, r * 3.2, _shade(CONCRETE, 0.5))
    surface.set_clip(rect.clip(old_clip))
    fin_l, fin_t = n(6), max(2, n(3))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        fx_, fy_ = mx + dx * (r + fin_l // 2 - 1), my + dy * (r + fin_l // 2 - 1)
        size = (fin_l, fin_t) if dx else (fin_t, fin_l)
        surface.fill(STEEL_DARK, (fx_ - size[0] // 2, fy_ - size[1] // 2, size[0], size[1]))
    pygame.draw.circle(surface, _shade(STEEL_PALE, 0.62), (mx, my), r)
    pygame.draw.circle(surface, STEEL_PALE, (mx, my), max(1, r - 1))
    pygame.draw.circle(surface, _shade(STEEL_PALE, 0.78), (mx, my), max(1, int(r * 0.68)), 1)
    pygame.draw.circle(surface, _shade(STEEL_PALE, 0.9), (mx, my), max(1, int(r * 0.66)))
    pygame.draw.circle(surface, MARKING_WHITE, (mx - r // 3, my - r // 3), max(1, r // 4))
    pygame.draw.circle(surface, STEEL, (mx, my), max(1, r // 8))

    # the launch tower beside it: lattice top, a red beacon, and two chopstick arms that close round the booster
    t = max(n(9), int(r * 0.6))
    tcx, tcy = mx + int(r * 2.3), my
    surface.set_clip(pad.clip(old_clip))
    _shadow(surface, (tcx, tcy), t * 0.4, r * 2.2, _shade(CONCRETE, 0.55))
    surface.set_clip(rect.clip(old_clip))
    arm_x = mx + int(r * 0.8)
    for off in (-int(r * 0.55), int(r * 0.55)):
        arm = pygame.Rect(arm_x, my + off - n(1), tcx - arm_x, max(2, n(3)))
        pygame.draw.rect(surface, STEEL_LIGHT, arm)
        pygame.draw.rect(surface, STEEL_DARK, arm, 1)
    tower = pygame.Rect(0, 0, t, t)
    tower.center = (tcx, tcy)
    pygame.draw.rect(surface, STEEL_DARK, tower)
    inner = tower.inflate(-2, -2)
    pygame.draw.rect(surface, STEEL, inner)
    pygame.draw.line(surface, STEEL_DARK, inner.topleft, (inner.right - 1, inner.bottom - 1), 1)
    pygame.draw.line(surface, STEEL_DARK, (inner.right - 1, inner.y), (inner.x, inner.bottom - 1), 1)
    pygame.draw.rect(surface, STEEL_LIGHT, tower.inflate(-n(5) * 2, -n(5) * 2), 1)
    surface.fill(RED_BRIGHT, (tower.x + 1, tower.y + 1, 2, 2))

    # the high bay: a big ribbed roof with its door on the apron, and a Starship on its transporter there
    bay = pygame.Rect(fx(0.62), y0 + n(9), int(w * 0.34), max(n(24), int((bottom - top) * 0.24)))
    pygame.draw.rect(surface, WORKSHOP_WALL, bay)
    _ribbed_roof(surface, bay, 4, ROOF_GREY, STEEL_RIB, n(5))
    pygame.draw.rect(surface, STEEL_PALE, bay.inflate(-4, -4), 1)
    surface.fill(DARK_METAL, (bay.centerx - n(10), bay.bottom - n(3), n(20), n(3)))
    for k in (0.25, 0.75):   # skylights
        surface.fill(GLASS, (bay.x + int(bay.w * k) - n(4), bay.y + n(4), n(8), n(3)))
    thick = n(10)
    apron = pygame.Rect(bay.x - n(2), bay.bottom, bay.w + n(4), thick + n(10))
    _tarmac(surface, apron)
    length = int(bay.w * 0.68)
    bx, by = bay.x + n(6), apron.y + n(5)
    for k in (0.12, 0.4, 0.68):   # the transporter's wheels
        surface.fill(TYRE, (bx + int(length * k), by + thick - 1, n(3), n(3)))
        surface.fill(TYRE, (bx + int(length * k), by - n(2), n(3), n(3)))
    body = pygame.Rect(bx, by, length, thick)
    pygame.draw.rect(surface, STEEL_PALE, body)
    pygame.draw.rect(surface, CHARCOAL, (bx + n(3), by + thick - n(3), length - n(3), n(3)))   # the black heat-shield tiles
    pygame.draw.polygon(surface, STEEL_PALE, ((bx + length, by), (bx + length + n(9), by + thick // 2), (bx + length, by + thick - 1)))
    pygame.draw.rect(surface, DARK_METAL, (bx, by + 1, n(3), thick - 2))   # the engine skirt
    for fin_x in (bx + n(5), bx + length - n(10)):   # the flaps
        surface.fill(STEEL_DARK, (fin_x, by - n(2), n(6), n(2)))
        surface.fill(STEEL_DARK, (fin_x, by + thick, n(6), n(2)))
    surface.fill(MARKING_WHITE, (bx + n(8), by + 1, length - n(14), 1))

    # the tank farm: round tanks with two pipes (LOX blue, methane yellow) running to the pad
    pipe1 = pad.centery + int(side * 0.30)
    pipe2 = pad.centery + int(side * 0.38)
    tr = max(3, min(n(10), int(w * 0.045)))
    tank_y = pipe1 - tr - n(8)
    tanks = [fx(f) for f in (0.70, 0.81, 0.92)]
    pygame.draw.line(surface, BLUE_MID, (tanks[0], pipe1), (pad.right, pipe1), max(1, n(2)))
    pygame.draw.line(surface, YELLOW_SAFETY, (tanks[0] + n(3), pipe2), (pad.right, pipe2), max(1, n(2)))
    for tx in tanks:
        pygame.draw.line(surface, BLUE_MID, (tx, tank_y), (tx, pipe1), 1)
        pygame.draw.line(surface, YELLOW_SAFETY, (tx + n(3), tank_y), (tx + n(3), pipe2), 1)
    for tx, colour in zip(tanks, (ICE_WHITE, WHITE_WALL, ICE_WHITE)):
        _shadow(surface, (tx, tank_y), tr * 0.8, tr * 1.6, _shade(ground, 0.75))
        _tank(surface, (tx, tank_y), tr, colour)
    surface.fill(STEEL_DARK, (pad.right - n(6), pipe1 - n(2), n(6), pipe2 - pipe1 + n(5)))   # the valve skid where the pipes reach the pad

    # the water tank (flood system) in the north-west, piped to the pad, and the control bunker with its dish in the south-west
    wr = max(3, n(9))
    wx, wy = x0 + n(10) + wr, pad.y + n(16)
    pygame.draw.line(surface, BLUE_MID, (wx, wy), (pad.x, wy), max(1, n(2)))
    _shadow(surface, (wx, wy), wr * 0.8, wr * 1.6, _shade(ground, 0.75))
    _tank(surface, (wx, wy), wr, STEEL_BLUE_LIGHT)
    pygame.draw.circle(surface, STEEL_BLUE, (wx, wy), max(1, wr - 1), 1)
    bunker_w = max(n(14), pad.x - x0 - n(8) - n(6))
    bunker = pygame.Rect(x0 + n(8), pad.bottom - n(34), bunker_w, n(24))
    _roofed(surface, bunker, WORKSHOP_WALL, CONCRETE_COOL, 2)
    pygame.draw.circle(surface, SILVER, (bunker.centerx, bunker.centery), max(2, min(n(5), bunker_w // 4)))
    pygame.draw.circle(surface, STEEL, (bunker.centerx, bunker.centery), max(2, min(n(5), bunker_w // 4)), 1)
    surface.fill(DARK_METAL, (bunker.centerx - 1, bunker.centery - 1, 2, 2))
    surface.fill(RED_BRIGHT, (bunker.right - 4, bunker.y + 2, 2, 2))
    pygame.draw.line(surface, STEEL_LIGHT, (bunker.x + 3, bunker.y + 3), (bunker.x + 3, bunker.y + n(9)), 1)   # a mast

    # a few vehicles on the access road: a support truck and an ambulance
    car_l, car_w = n(11), max(3, n(5))
    _car_side(surface, pygame.Rect(fx(0.52), road.y + (road.h - car_w) // 2, car_l, car_w), VEHICLE_WHITE, GLASS)
    _car_side(surface, pygame.Rect(fx(0.80), road.y + (road.h - car_w) // 2, car_l, car_w), ORANGE_SIGN, GLASS, True)
    _car_side(surface, pygame.Rect(fx(0.14), road.y + (road.h - car_w) // 2, car_l, car_w), WHITE_BODY, GLASS)

    surface.set_clip(old_clip)

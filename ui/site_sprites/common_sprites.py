"""Helpers shared by the sprite modules of the SCAVENGE minimap and by ui/site_map.py. The names keep their leading underscore: the code was
moved here from site_map.py unchanged."""
import pygame

from theme import ROAD, WHITE


def _clamp(value, low, high):
    return max(low, min(high, value))


def _shade(color, factor):
    return tuple(_clamp(int(c * factor), 0, 255) for c in tuple(color)[:3])


def _scale(rect):
    """How much a sprite drawn for a 100x70 block grows or shrinks in a block of this size (0.5 to 1.5)."""
    return max(0.5, min(1.5, rect.w / 100, rect.h / 70))


def _outline(surface, rect, accent):
    """The dark outline round a whole block, in the shade of its accent colour."""
    pygame.draw.rect(surface, _shade(accent, 0.45), rect, 1)


def _ribs(surface, area, colour, step, start=2):
    """The ribs of a corrugated roof: a 1 px line from the top to the bottom of `area` every `step` px, the first `start` px in."""
    for rx in range(area.x + start, area.right - 1, step):
        pygame.draw.line(surface, colour, (rx, area.y), (rx, area.bottom - 1), 1)


def _ribs_across(surface, area, colour, step, start=2):
    """The same ribs running across: a 1 px line from the left to the right of `area` every `step` px, the first `start` px down."""
    for ry in range(area.y + start, area.bottom - 1, step):
        pygame.draw.line(surface, colour, (area.x, ry), (area.right - 1, ry), 1)


def _ribbed_roof(surface, building, inset, fill, rib, step, start=2):
    """A roof inset by `inset` px inside a building's walls, filled and ribbed (see _ribs); returns the roof rect."""
    roof = building.inflate(-inset, -inset)
    pygame.draw.rect(surface, fill, roof)
    _ribs(surface, roof, rib, step, start)
    return roof


def _roofed(surface, rect, wall, roof, inset=2):
    """A building seen from above: the walls, then the roof inset by `inset` px."""
    pygame.draw.rect(surface, wall, rect)
    pygame.draw.rect(surface, roof, rect.inflate(-inset, -inset))


def _body(surface, rect, colour):
    """A vehicle seen from above: the body colour inset 2 px inside a darker rim."""
    pygame.draw.rect(surface, _shade(colour, 0.55), rect)
    pygame.draw.rect(surface, colour, rect.inflate(-2, -2))


def _car(surface, rect, colour, glass, rear_window=False):
    """A car seen from above, nose up: the body (see _body), a windscreen just below the nose and, if asked, a rear window."""
    _body(surface, rect, colour)
    inset = 2 if rect.w >= 7 else 1
    pygame.draw.rect(surface, glass, (rect.x + inset, rect.y + 3, rect.w - 2 * inset, 2))
    if rear_window:
        pygame.draw.rect(surface, glass, (rect.x + inset, rect.bottom - 5, rect.w - 2 * inset, 2))


def _car_side(surface, rect, colour, glass, towards_left=False):
    """A car seen from above, side-on, nose left or right: the shared _car (nose up) drawn on a small surface and turned a quarter. `rect` is
    where it goes on `surface`, its length across (so `rect.w` is the car's length and `rect.h` its width)."""
    tmp = pygame.Surface((rect.h, rect.w))
    _car(tmp, tmp.get_rect(), colour, glass)
    surface.blit(pygame.transform.rotate(tmp, 90 if towards_left else -90), rect.topleft)


def _tarmac(surface, area):
    """Tarmac: the road colour, a little darker."""
    pygame.draw.rect(surface, _shade(ROAD, 0.85), area)


def _lawn_rows(surface, rect, accent):
    """The field's crop rows, in a darker green: the lawn under the airfield, the church and the school."""
    for y in range(rect.y + 3, rect.bottom - 1, 6):
        pygame.draw.line(surface, _shade(accent, 0.72), (rect.x + 2, y), (rect.right - 3, y), 2)


def _stripe_ground(surface, rect, accent):
    """The blue ground of the hospital and the police station: the base colour with thin darker stripes, so it is not plain."""
    pygame.draw.rect(surface, _shade(accent, 0.85), rect)
    line = _shade(accent, 0.74)
    for y in range(rect.y + 3, rect.bottom - 1, 5):
        pygame.draw.line(surface, line, (rect.x + 1, y), (rect.right - 2, y), 1)


BAY_LINE = _shade(WHITE, 0.55)   # the colour of painted parking lines on tarmac (a brighter variant, palette.LINE_WHITE, is used on grey decks)


def _bay_xs(lot, pitch=5, end=4):
    """The x of each painted line of a row of bays across `lot`: every `pitch` px, the first 3 px in and the last `end` px short of the right edge."""
    return range(lot.x + 3, lot.right - end, pitch)


def _bay_row(surface, lot, y, depth, colour, pitch=5, end=4, up=False, ymax=None):
    """One row of parking bays: a 1 px line `depth` px long at every x of _bay_xs, hanging down from `y` (or, with `up`, standing up from it).
    `ymax` stops the lines inside a short lot (down rows only)."""
    for x in _bay_xs(lot, pitch, end):
        if up:
            pygame.draw.line(surface, colour, (x, y), (x, y - depth + 1), 1)
        else:
            pygame.draw.line(surface, colour, (x, y), (x, y + depth - 1 if ymax is None else min(y + depth - 1, ymax)), 1)


def _fill_bays(surface, lot, bay=None, rows_out=None):
    """Fill a car park (already painted as tarmac) with empty painted bays: a row along the top, then groups of (aisle, two rows back to
    back) for as long as one fits, then one last row facing the last aisle if there is room. The bay depth (6 to 8) is the one that
    leaves the least tarmac over, and what is still left over is shared out between the aisles. Returns the y of each aisle."""
    bay = bay or BAY_LINE
    room = lot.h - 2

    def groups_for(d):
        groups, used = [], d
        while used + 5 + 2 * d <= room:
            groups.append(2)
            used += 5 + 2 * d
        if room - used >= 5 + d:
            groups.append(1)
            used += 5 + d
        return groups, room - used

    d, (groups, left) = min(((d, groups_for(d)) for d in (8, 7, 6)), key=lambda c: (c[1][1], -c[0]))
    rows, pairs, aisles, y = [(lot.y + 1, d)], [], [], lot.y + 1 + d
    for i, n in enumerate(groups):
        aisles.append(y)
        y += 5 + left // len(groups) + (1 if i < left % len(groups) else 0)
        if n == 2:
            pairs.append(y + d)
        for _ in range(n):
            rows.append((y, d))
            y += d
    ymax = lot.bottom - 2   # a short lot: the lines stop inside it, never poking out past its bottom edge
    for ry, depth in rows:
        if ry > ymax:
            continue
        _bay_row(surface, lot, ry, depth, bay, ymax=ymax)
    if rows_out is not None:   # the rows of bays, for a caller that wants to park something in them: (y, depth, [x of each bay line])
        rows_out.extend((ry, depth, list(_bay_xs(lot))) for ry, depth in rows)
    for py in pairs:   # the line between two rows that stand back to back
        if py - 1 > ymax:
            continue
        pygame.draw.line(surface, bay, (lot.x + 3, py - 1), (lot.right - 4, py - 1), 1)
    return aisles


def _side_bays(surface, lot, colour, sides, depth, inset=2, top=4):
    """Sideways bays (4 px pitch, `depth` px long) hanging off the left and/or right edge of a lot, each side with a line along the inner end
    of its bays: the church's lot has both, the school's strip only its right side. `inset` is how far the outer end sits in from the edge;
    `top` is the first bay's distance from the top (the bays stop `top - 1` px short of the bottom)."""
    for y in range(lot.y + top, lot.bottom - (top - 1), 4):
        if "left" in sides:
            pygame.draw.line(surface, colour, (lot.x + inset, y), (lot.x + inset + depth, y), 1)
        if "right" in sides:
            pygame.draw.line(surface, colour, (lot.right - 1 - inset - depth, y), (lot.right - 1 - inset, y), 1)
    if "left" in sides:
        pygame.draw.line(surface, colour, (lot.x + inset + depth, lot.y + top), (lot.x + inset + depth, lot.bottom - 4), 1)
    if "right" in sides:
        pygame.draw.line(surface, colour, (lot.right - 1 - inset - depth, lot.y + top), (lot.right - 1 - inset - depth, lot.bottom - 4), 1)


_GLYPHS = {   # 3 x 5 pixel letters (N is 4 wide): "1" is a lit pixel
    "A": ("111", "101", "111", "101", "101"),
    "D": ("110", "101", "101", "101", "110"),
    "E": ("111", "100", "111", "100", "111"),
    "F": ("111", "100", "110", "100", "100"),
    "I": ("111", "010", "010", "010", "111"),
    "N": ("1001", "1101", "1011", "1001", "1001"),
    "O": ("111", "101", "101", "101", "111"),
    "R": ("110", "101", "110", "101", "101"),
    "T": ("111", "010", "010", "010", "010"),
    "U": ("101", "101", "101", "101", "111"),
    "2": ("111", "001", "111", "100", "111"),
    "4": ("101", "101", "111", "001", "001"),
    "7": ("111", "001", "010", "010", "010"),
    "/": ("001", "001", "010", "100", "100"),
}


def _pixel_text(surface, text, x, y, colour, scale=1, glyphs=_GLYPHS):
    """Pixel lettering: `text` in the glyphs of `glyphs`, each lit pixel a scale x scale square, one pixel (times scale) between letters."""
    for ch in text:
        glyph = glyphs[ch]
        for j, row in enumerate(glyph):
            for i, bit in enumerate(row):
                if bit == "1":
                    surface.fill(colour, (x + i * scale, y + j * scale, scale, scale))
        x += (len(glyph[0]) + 1) * scale

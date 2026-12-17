"""The minimap of the SCAVENGE popup of THE LAST CONVOY: a top-down picture of the city around the current stop, with one
numbered block per searchable site. The selected site's block has a bright outline; the rest of the map is dimmed.
The city is generated from the stop's name and its sites, so a stop always looks the same. Drawing only (no animation).
The sprites of the site blocks are in the ui/site_sprites/ package (see its __init__.py)."""
import math
import random

import pygame

from widgets import PIX, draw_frame, element_font, text_surface

from data.map_data import SITE_FALLBACK, SITE_NEXT_TO, SITE_SPAN, SITE_STYLE, SPRITE_LOOKS, STOP_SCENERY
from layout_sizes import element_size
from theme import ACCESS, BLUE, BORDER, DARK, GREEN, MUTED, ORANGE, PANEL_LIGHT, ROAD, ROAD_LINE, WHITE
from ui.site_sprites import SPRITES, _clamp, _shade


_DEFAULT_STYLE = ("mid", "building")   # a site that SITE_STYLE (data/map_data.py) does not list
_FALLBACK = {"center": ("center", "mid", "outer"), "mid": ("mid", "center", "outer"), "outer": ("outer", "mid", "center")}
_BASE_CACHE = {}   # (size, stop, sites, tag size, accessibility flags) -> (surface, [block rects relative to the map])
_DIM_CACHE = {}    # (size, block rects) -> the shade surface with a hole over the chosen block


def _grid(w, h):
    """The road grid: (cols, rows, road width, block w, block h, left margin, top margin)."""
    cols, rows = _clamp(w // 90, 4, 9), _clamp(h // 70, 2, 4)
    road = max(4, _clamp(h // 18, 6, 12) // 2 * 2)
    bw = max(4, (w - (cols + 1) * road) // cols)
    bh = max(4, (h - (rows + 1) * road) // rows)
    ox = (w - (cols * bw + (cols + 1) * road)) // 2
    oy = (h - (rows * bh + (rows + 1) * road)) // 2
    return cols, rows, road, bw, bh, max(0, ox), max(0, oy)


def _zone(c, r, cols, rows):
    dx = abs(c - (cols - 1) / 2) / max(1, (cols - 1) / 2)
    dy = abs(r - (rows - 1) / 2) / max(1, (rows - 1) / 2)
    cent = max(dx, dy)
    return "center" if cent <= 0.4 else "outer" if cent >= 0.8 else "mid"


def _place_sites(sites, cells, rng, reserved=(), bottom_row=False, prefer=None):
    """Choose the grid cells of every site by its zone, keeping the sites apart where the grid allows. SITE_SPAN makes a site
    a (w, h) rectangle of blocks (the launch pad, 4x4) or 2 blocks long (two neighbouring cells, side by side or one above the other) or a whole row of the city ("row": the
    highway; with bottom_row it is always the bottom one); each falls back to a smaller shape when none is free. The biggest are
    placed first, while there is room.
    `prefer` is {index: set of cells}: that site goes on one of those cells when any is free (the marina, next to the river).
    -> {index: (cell, ...)}."""
    cols = max(c for c, _ in cells) + 1
    rows = max(r for _, r in cells) + 1

    def size(site):
        span = SITE_SPAN.get(site, 1)
        if isinstance(span, tuple):
            return span[0] * span[1]
        return 3 if span == "row" else span

    used = set(reserved)   # cells that are taken before any site is placed (the river)
    placed = {}
    def partner(n):   # the index of the site this one must sit beside (SITE_NEXT_TO), if both are here
        other = SITE_NEXT_TO.get(sites[n])
        return sites.index(other) if other in sites else None
    # the biggest first; a site that goes beside another is placed just after it
    for i in sorted(range(len(sites)), key=lambda n: (-size(sites[n]), partner(n) is not None)):
        want = SITE_STYLE.get(sites[i], _DEFAULT_STYLE)[0]
        span = SITE_SPAN.get(sites[i], 1)
        options = []   # every way to place this site: a tuple of cells, with the zone of its first cell
        for cell, zone in cells.items():
            if cell in used:
                continue
            options.append(((cell,), zone))
            if isinstance(span, tuple):   # a w x h rectangle of blocks with this cell at its top left, in every size down to 1 x 2 / 2 x 1
                for cw in range(span[0], 0, -1):
                    for ch in range(span[1], 0, -1):
                        block = tuple((cell[0] + dx, cell[1] + dy) for dy in range(ch) for dx in range(cw))
                        if len(block) > 1 and all(b in cells and b not in used for b in block):
                            options.append((block, zone))
            elif size(sites[i]) >= 2:
                for other in ((cell[0] + 1, cell[1]), (cell[0], cell[1] + 1)):
                    if other in cells and other not in used:
                        options.append(((cell, other), zone))
        if span == "row":
            for r in ([rows - 1] if bottom_row else range(rows)):
                row = tuple((c, r) for c in range(cols))
                if not used.intersection(row):
                    options.append((row, cells[(cols // 2, r)]))
        if not options:   # no free cell is left (a tiny map): share one rather than fail
            options = [((cell,), zone) for cell, zone in cells.items()]
        longest = max((len(o[0]) for o in options), default=1)   # the biggest shape that still fits
        options = [o for o in options if len(o[0]) == longest]
        pool = []
        for zone in _FALLBACK[want]:
            pool = [cs for cs, z in options if z == zone]
            if pool:
                break
        pool = pool or [cs for cs, _ in options]
        wanted_cells = (prefer or {}).get(i)
        if wanted_cells:
            near = [cs for cs, _ in options if wanted_cells.intersection(cs)]
            pool = near or pool
        beside = partner(i)
        nb = []
        if beside in placed:   # right next to its partner (side by side or one above the other) when a free cell there fits
            nb = [cs for cs, _ in options if any(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a in cs for b in placed[beside])]
        apart = [cs for cs in pool if all(max(abs(a[0] - b[0]), abs(a[1] - b[1])) >= 2 for a in cs for b in used)]
        if nb:
            apart = pool = nb
        placed[i] = rng.choice(sorted(apart or pool))
        used.update(placed[i])
    return placed


def _filler(surface, rect, outer, rng):
    """A block that is not a site: a park (mostly at the edges) or a lot with a few muted buildings."""
    if outer and rng.random() < 0.45:
        pygame.draw.rect(surface, _shade(GREEN, 0.55), rect)
        for _ in range(max(1, rect.w * rect.h // 500)):
            s = rng.choice((3, 4, 5))
            tx, ty = rng.randint(rect.x + 1, max(rect.x + 1, rect.right - s - 1)), rng.randint(rect.y + 1, max(rect.y + 1, rect.bottom - s - 1))
            pygame.draw.rect(surface, _shade(GREEN, 0.38), (tx, ty, s, s))
        return
    pygame.draw.rect(surface, _shade(PANEL_LIGHT, 0.9), rect)
    for _ in range(rng.randint(2, 4)):
        bw, bh = rng.randint(rect.w // 5 + 2, rect.w // 3 + 3), rng.randint(rect.h // 4 + 2, rect.h // 2 + 2)
        bx, by = rng.randint(rect.x + 2, max(rect.x + 2, rect.right - bw - 2)), rng.randint(rect.y + 2, max(rect.y + 2, rect.bottom - bh - 4))
        pygame.draw.rect(surface, _shade(MUTED, rng.uniform(0.40, 0.55)), (bx, by, bw, bh))
    pygame.draw.rect(surface, _shade(PANEL_LIGHT, 0.65), (rect.x, rect.bottom - 3, rect.w, 3))



_MIN_SPRITE = (50, 35)   # a custom sprite is drawn for a 100x70 block and scaled to at least half that size: smaller blocks get the fallback


def _site_look(surface, rect, site, rng, water_side=None):
    """Paint a site's block with its own look. When the block is too small for a custom sprite (rare: a very small popup), or the look
    cannot be drawn (an unknown look, or an error in its sprite), paint the plain fallback block of the site instead (SITE_FALLBACK:
    residential, commercial, industrial or field)."""
    look = SITE_STYLE.get(site, _DEFAULT_STYLE)[1]
    try:
        if look in SPRITES and (rect.w < _MIN_SPRITE[0] or rect.h < _MIN_SPRITE[1]):
            raise ValueError("block too small for the sprite")
        _site_block(surface, rect, look, _ACCENT[look], rng, water_side)
    except Exception:
        fallback = SITE_FALLBACK.get(site, "commercial")
        _site_block(surface, rect, fallback, _ACCENT[fallback], random.Random(f"fallback|{site}"))


def _site_block(surface, rect, look, accent, rng, water_side=None):
    """The block of a site, painted by its look, in the accent colour."""
    if look in SPRITES:
        draw, _, context, outline = SPRITES[look]
        if context:
            draw(surface, rect, accent, rng, water_side)
        else:
            draw(surface, rect, accent)
        if not outline:
            return   # it draws its own outline
    elif look == "wheat":   # a wheat field: the green field's crop rows, in yellow
        pygame.draw.rect(surface, _shade(accent, 0.6), rect)
        for y in range(rect.y + 3, rect.bottom - 1, 6):
            pygame.draw.line(surface, _shade(accent, 0.85), (rect.x + 2, y), (rect.right - 3, y), 2)
    elif look == "field":
        pygame.draw.rect(surface, _shade(accent, 0.6), rect)
        for y in range(rect.y + 3, rect.bottom - 1, 6):
            pygame.draw.line(surface, _shade(accent, 0.8), (rect.x + 2, y), (rect.right - 3, y), 2)
    elif look == "yard":
        pygame.draw.rect(surface, _shade(accent, 0.55), rect)
        for _ in range(max(3, rect.w * rect.h // 300)):
            s = rng.choice((4, 5, 6))
            pygame.draw.rect(surface, _shade(accent, rng.uniform(0.9, 1.2)),
                             (rng.randint(rect.x + 2, max(rect.x + 2, rect.right - s - 2)), rng.randint(rect.y + 2, max(rect.y + 2, rect.bottom - s - 2)), s, s))
    elif look == "lot":
        pygame.draw.rect(surface, _shade(ROAD, 1.15), rect)
        pygame.draw.rect(surface, _shade(accent, 0.9), (rect.x + 3, rect.y + 3, rect.w // 2, rect.h // 2))
        for x in range(rect.x + 4, rect.right - 3, 8):
            pygame.draw.line(surface, ROAD_LINE, (x, rect.bottom - 8), (x, rect.bottom - 3), 1)
            
    else:   # "building" and "commercial" (blue), "residential" (green) and "industrial" (orange): the same block in another colour
        pygame.draw.rect(surface, _shade(accent, 0.45), rect)
        inner = rect.inflate(-8, -8)
        pygame.draw.rect(surface, _shade(accent, 0.85), inner)
        for y in range(inner.y + 3, inner.bottom - 3, 7):
            for x in range(inner.x + 3, inner.right - 3, 8):
                pygame.draw.rect(surface, _shade(accent, 1.25), (x, y, 3, 3))
    pygame.draw.rect(surface, _shade(accent, 1.3), rect, 1)


_WHEAT = (240, 208, 72)
_PLAIN_ACCENT = {"residential": GREEN, "commercial": BLUE, "industrial": ORANGE, "wheat": _WHEAT, "field": GREEN, "yard": MUTED, "lot": ORANGE, "building": BLUE}   # the looks _site_block draws itself, without a sprite
_ACCENT = {look: spec[1] for look, spec in SPRITES.items()}   # look -> accent colour: every sprite's, then the plain looks'
_ACCENT.update(_PLAIN_ACCENT)


def _check_looks():
    """Start-up check: the sprites registered here are exactly map_data.SPRITE_LOOKS, and every look a site can have has an accent."""
    registered, listed = set(SPRITES), set(SPRITE_LOOKS)
    if registered != listed:
        raise RuntimeError(f"site_map: sprites without a SPRITE_LOOKS entry in data/map_data.py: {sorted(registered - listed)}; "
                           f"SPRITE_LOOKS entries without a sprite: {sorted(listed - registered)}")
    used = {look for _, look in SITE_STYLE.values()} | set(SITE_FALLBACK.values())
    if used - set(_ACCENT):
        raise RuntimeError(f"site_map: looks with no accent colour: {sorted(used - set(_ACCENT))}")


_check_looks()


def _river_cells(cols, rows, rng, room):
    """The cells of a river across the city from the left edge to the right edge: one cell wide, it keeps to its row for a
    column or two and then bends one row up or down. It leaves at least `room` cells dry (for the sites): a small map gets
    a straight river, or none. -> set of cells."""
    row = rng.randrange(rows)
    river = set()
    for c in range(cols):
        river.add((c, row))
        if rng.random() < 0.45:
            step = rng.choice([d for d in (-1, 1) if 0 <= row + d < rows])
            row += step
            river.add((c, row))
    if cols * rows - len(river) < room:
        river = {(c, row) for c in range(cols)}   # straight
    return river if cols * rows - len(river) >= room else set()


def _shore_lake(count, cells):
    """The cells of a lake of `count` blocks along the right edge of the city: whole columns from the right-hand side, the
    last (partly filled) column starting from its middle rows, so the sites keep the left side. -> set of cells."""
    rows = max(r for _, r in cells) + 1
    order = sorted(cells, key=lambda cell: (-cell[0], abs(cell[1] - (rows - 1) / 2), cell[1]))
    return set(order[:count])


_SIDE_STEPS = (("bottom", (0, 1)), ("top", (0, -1)), ("right", (1, 0)), ("left", (-1, 0)))


def _marina_water_sides(marinas, water):
    """The sides of each marina that lie on water: {marina index: tuple of sides}. `marinas` is {index: list of the marina's cells}.
    A marina counts when it touches `water` (the river) or another marina, so marinas side by side are one body of water whether or
    not a river reaches them: each of them has water on the sides that face a neighbouring marina, and ui.site_sprites.civic._draw_marina
    turns its quay towards the land (the left or right of a marina in a vertical channel, never along the channel). A single marina
    away from the water and from other marinas is not in the result (it is drawn upright)."""
    wet = set(water) | {cell for cells in marinas.values() for cell in cells}
    sides = {}
    for i, cells in marinas.items():
        c, r = cells[0]
        found = tuple(side for side, (dc, dr) in _SIDE_STEPS if (c + dc, r + dr) in wet - set(cells))
        if found:
            sides[i] = found
    return sides


def _draw_lake(surface, lake, cell_rect, road, rng):
    """Paint the lake cells as one body of water: the roads between neighbouring cells are flooded too, waves cover it and
    the edges that face land get a lighter shore line."""
    water, wave, shore = _shade(BLUE, 0.55), _shade(BLUE, 0.95), _shade(BLUE, 1.35)
    patches = []
    for c, r in lake:
        rect = cell_rect(c, r)
        patches.append(rect)
        if (c + 1, r) in lake:
            patches.append(pygame.Rect(rect.right, rect.y, road, rect.h))
        if (c, r + 1) in lake:
            patches.append(pygame.Rect(rect.x, rect.bottom, rect.w, road))
        if (c + 1, r) in lake and (c, r + 1) in lake and (c + 1, r + 1) in lake:
            patches.append(pygame.Rect(rect.right, rect.bottom, road, road))
    for patch in patches:
        pygame.draw.rect(surface, water, patch)
    for patch in patches:
        for y in range(patch.y + 4, patch.bottom - 2, 8):
            for x in range(patch.x + 3 + (y // 8 % 2) * 5, patch.right - 6, 12):
                if rng.random() < 0.8:
                    pygame.draw.line(surface, wave, (x, y), (x + 4, y), 2)
    for c, r in lake:
        rect = cell_rect(c, r)
        if (c, r - 1) not in lake:
            pygame.draw.line(surface, shore, (rect.x, rect.y), (rect.right - 1, rect.y), 2)
        if (c, r + 1) not in lake:
            pygame.draw.line(surface, shore, (rect.x, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), 2)
        if (c - 1, r) not in lake:
            pygame.draw.line(surface, shore, (rect.x, rect.y), (rect.x, rect.bottom - 1), 2)
        if (c + 1, r) not in lake:
            pygame.draw.line(surface, shore, (rect.right - 1, rect.y), (rect.right - 1, rect.bottom - 1), 2)


def _bridge_deck_rect(rect, road, direction):
    """The deck of a bridge over the road beside the water block `rect`: "v" is the road to the right of it, running from the road above
    to the road below; "h" is the road below it, running from the road on its left to the road on its right."""
    if direction == "v":
        return pygame.Rect(rect.right, rect.y - road, road, rect.h + 2 * road)
    return pygame.Rect(rect.x - road, rect.bottom, rect.w + 2 * road, road)


def _draw_bridge_deck(surface, rect, road, direction="v"):
    """One bridge, as the game draws it (see _bridge_deck_rect): the deck has rails on its long sides, planks across and a dashed centre line.
    Shared by the game's _draw_bridges and by the city builder, which places bridges by hand."""
    deck = _bridge_deck_rect(rect, road, direction)
    rail, plank = _shade(WHITE, 0.8), _shade(ROAD, 1.5)
    pygame.draw.rect(surface, ROAD, deck)
    if direction == "v":
        for y in range(deck.y + road, deck.bottom - road, 4):
            pygame.draw.line(surface, plank, (deck.x + 1, y), (deck.right - 2, y), 1)
        pygame.draw.line(surface, ROAD_LINE, (deck.centerx, deck.y + road), (deck.centerx, deck.bottom - road - 1), 1)
        pygame.draw.line(surface, rail, (deck.x, rect.y), (deck.x, rect.bottom - 1), 2)
        pygame.draw.line(surface, rail, (deck.right - 1, rect.y), (deck.right - 1, rect.bottom - 1), 2)
    else:
        for x in range(deck.x + road, deck.right - road, 4):
            pygame.draw.line(surface, plank, (x, deck.y + 1), (x, deck.bottom - 2), 1)
        pygame.draw.line(surface, ROAD_LINE, (deck.x + road, deck.centery), (deck.right - road - 1, deck.centery), 1)
        pygame.draw.line(surface, rail, (rect.x, deck.y), (rect.right - 1, deck.y), 2)
        pygame.draw.line(surface, rail, (rect.x, deck.bottom - 1), (rect.right - 1, deck.bottom - 1), 2)


def _draw_bridges(surface, river, cell_rect, road, rng):
    """Bridges over the river: a vertical road that crosses it where the river runs straight (the road between two river
    cells side by side, with dry road above and below). One bridge, two on a river with room for them (drawn by _draw_bridge_deck)."""
    spots = sorted((c, r) for c, r in river
                   if (c + 1, r) in river
                   and not {(c, r - 1), (c + 1, r - 1), (c, r + 1), (c + 1, r + 1)} & river)
    if not spots:
        return
    picked = [rng.choice(spots)]
    far = [s for s in spots if abs(s[0] - picked[0][0]) >= 3]
    if len(river) >= 6 and far:
        picked.append(rng.choice(far))
    for c, r in picked:
        _draw_bridge_deck(surface, cell_rect(c, r), road, "v")


_OLIVE, _OLIVE_DARK, _SAND = (66, 74, 44), (46, 54, 32), (112, 102, 70)   # the Military Base's ground, buildings and dirt


def _base_filler(surface, rect, kind, rng):
    """A block inside the Military Base compound (STOP_SCENERY "base"): `kind` picks a helipad, rows of barracks, fuel tanks,
    a tent camp, a parade ground or a hangar with an apron. Olive ground instead of the city's parks and lots."""
    pygame.draw.rect(surface, _OLIVE_DARK if kind in ("barracks", "hangar") else _OLIVE, rect)
    line = _shade(_SAND, 1.2)
    if kind == "helipad":
        pad = min(rect.w, rect.h) - 8
        circle = pygame.Rect(0, 0, pad, pad)
        circle.center = rect.center
        pygame.draw.ellipse(surface, _shade(ROAD, 1.1), circle)
        pygame.draw.ellipse(surface, line, circle, 2)
        h = max(3, pad // 4)
        pygame.draw.line(surface, line, (circle.centerx - h, circle.centery - h), (circle.centerx - h, circle.centery + h), 2)
        pygame.draw.line(surface, line, (circle.centerx + h, circle.centery - h), (circle.centerx + h, circle.centery + h), 2)
        pygame.draw.line(surface, line, (circle.centerx - h, circle.centery), (circle.centerx + h, circle.centery), 2)
    elif kind == "barracks":   # long huts in tidy rows
        for y in range(rect.y + 4, rect.bottom - 6, 9):
            pygame.draw.rect(surface, _shade(_SAND, 0.75), (rect.x + 4, y, max(4, rect.w - 8), 5))
            pygame.draw.line(surface, _shade(_SAND, 0.5), (rect.x + 4, y + 4), (rect.right - 5, y + 4), 1)
    elif kind == "tanks":   # round fuel tanks
        r = max(3, min(rect.w, rect.h) // 6)
        for cy in range(rect.y + r + 3, rect.bottom - r - 2, 2 * r + 4):
            for cx in range(rect.x + r + 3, rect.right - r - 2, 2 * r + 4):
                pygame.draw.circle(surface, _shade(MUTED, 0.7), (cx, cy), r)
                pygame.draw.circle(surface, _shade(MUTED, 1.1), (cx, cy), r, 1)
    elif kind == "tents":   # a camp of small tents
        for _ in range(max(4, rect.w * rect.h // 350)):
            tx, ty = rng.randint(rect.x + 3, max(rect.x + 3, rect.right - 9)), rng.randint(rect.y + 3, max(rect.y + 3, rect.bottom - 8))
            pygame.draw.polygon(surface, _shade(_SAND, rng.uniform(0.8, 1.0)), [(tx, ty + 5), (tx + 3, ty), (tx + 6, ty + 5)])
    elif kind == "parade":   # an open parade ground with a flagpole
        ground = rect.inflate(-8, -8)
        pygame.draw.rect(surface, _shade(_SAND, 0.65), ground)
        pygame.draw.rect(surface, line, ground, 1)
        pygame.draw.line(surface, WHITE, (ground.centerx, ground.centery + 4), (ground.centerx, ground.centery - 6), 1)
        pygame.draw.rect(surface, ORANGE, (ground.centerx + 1, ground.centery - 6, 4, 3))
    else:   # hangar: a big shed with an apron in front
        pygame.draw.rect(surface, _shade(ROAD, 1.1), (rect.x + 2, rect.centery, rect.w - 4, rect.h // 2 - 2))
        shed = pygame.Rect(rect.x + 4, rect.y + 4, max(4, rect.w - 8), max(4, rect.h // 2 - 4))
        pygame.draw.rect(surface, _shade(MUTED, 0.6), shed)
        for x in range(shed.x + 3, shed.right - 2, 5):
            pygame.draw.line(surface, _shade(MUTED, 0.85), (x, shed.y + 1), (x, shed.bottom - 2), 1)
    pygame.draw.rect(surface, _shade(_OLIVE_DARK, 0.7), rect, 1)


def _draw_fence(surface, size, road):
    """The base's perimeter: a dashed fence line along the map's edge, a guard tower in each corner and a gate in the middle
    of the left side."""
    w, h = size
    inset = max(1, road // 2 - 1)
    box = pygame.Rect(inset, inset, w - 2 * inset, h - 2 * inset)
    fence = _shade(_SAND, 1.3)
    for x in range(box.x, box.right, 6):
        pygame.draw.line(surface, fence, (x, box.y), (min(x + 3, box.right - 1), box.y), 1)
        pygame.draw.line(surface, fence, (x, box.bottom - 1), (min(x + 3, box.right - 1), box.bottom - 1), 1)
    for y in range(box.y, box.bottom, 6):
        pygame.draw.line(surface, fence, (box.x, y), (box.x, min(y + 3, box.bottom - 1)), 1)
        pygame.draw.line(surface, fence, (box.right - 1, y), (box.right - 1, min(y + 3, box.bottom - 1)), 1)
    gate = pygame.Rect(box.x - 1, box.centery - road, 4, 2 * road)   # the gate: a gap in the fence with a barrier
    pygame.draw.rect(surface, ROAD, gate)
    pygame.draw.line(surface, ORANGE, (gate.x, gate.y), (gate.x + 3, gate.y), 2)
    t = max(5, road)
    for cx, cy in ((box.x, box.y), (box.right - 1, box.y), (box.x, box.bottom - 1), (box.right - 1, box.bottom - 1)):
        tower = pygame.Rect(0, 0, t, t)
        tower.center = (cx, cy)
        tower = tower.clamp(pygame.Rect(0, 0, w, h))
        pygame.draw.rect(surface, _shade(_SAND, 0.6), tower)
        pygame.draw.rect(surface, _shade(_SAND, 1.3), tower, 1)


_FOREST, _PINE, _DEAD = (24, 48, 30), (34, 74, 44), (92, 84, 70)   # the Mountain Pass's forest floor, pine and dead-tree colours
_ROCK_LIT, _ROCK_SHADE, _ROCK_DARK = (118, 114, 106), (84, 80, 76), (70, 68, 64)   # its rock


def _forest(surface, size, rng):
    """The Mountain Pass terrain (STOP_SCENERY "mountain"): a barren mountainside of stacked rock terraces, each with a darker cliff
    face and gullies and scree at its foot, greyer and darker toward the top. A few dull pines (and dead trees) grow only on the
    lower slope. The pass road is painted over it (see _pass_before / _pass_after)."""
    w, h = size
    surface.fill((64, 64, 66))
    y = -6
    while y < h + 10:
        bh = rng.randint(18, 34)
        t = max(0.0, min(1.0, y / max(1, h)))
        top = _mix((70, 70, 74), (126, 112, 92), t)
        face = _shade(top, 0.62)
        ph = rng.uniform(0, 6.28)
        edge = [(x, y + rng.randint(-2, 2) + int(5 * math.sin(x / 43 + ph) + 2 * math.sin(x / 13 + ph * 2))) for x in range(-6, w + 8, 6)]
        pygame.draw.polygon(surface, top, edge + [(w + 8, h + 30), (-6, h + 30)])
        fh = max(4, min(9, bh // 2))
        pygame.draw.polygon(surface, face, edge + [(px, py + fh) for px, py in reversed(edge)])
        for _ in range(max(2, w // 16)):   # gullies running down the cliff face
            gx = rng.randint(0, w)
            gy = min(edge, key=lambda p: abs(p[0] - gx))[1]
            pygame.draw.line(surface, _shade(face, 0.7), (gx, gy), (gx + rng.randint(-1, 1), gy + fh), 1)
        for _ in range(w * bh // 40):   # speckle on the terrace
            sx, sy = rng.randint(0, w), rng.randint(y + fh + 1, y + bh)
            if 0 <= sy < h:
                pygame.draw.rect(surface, _shade(top, rng.uniform(0.8, 1.2)), (sx, sy, rng.randint(1, 2), 1))
        for _ in range(w // 5):   # scree at the foot of the cliff
            sx = rng.randint(0, w)
            sy = min(edge, key=lambda p: abs(p[0] - sx))[1] + fh + rng.randint(0, 3)
            pygame.draw.rect(surface, _shade(top, rng.uniform(1.05, 1.35)), (sx, sy, 2, 1))
        y += bh
    for ty in range(2, h + 4, 5):   # pines, only on the lower slope, in loose groups
        t = ty / max(1, h)
        for tx in range(0, w, 6):
            if rng.random() > 0.01 + 0.20 * t ** 3:
                continue
            tone = _shade(_PINE, rng.uniform(0.55, 0.9))
            tx += rng.randint(-2, 2)
            if rng.random() < 0.12:
                pygame.draw.line(surface, _DEAD, (tx, ty + 5), (tx, ty - 5), 1)
                pygame.draw.line(surface, _DEAD, (tx, ty - 1), (tx - 3, ty - 4), 1)
                continue
            pygame.draw.polygon(surface, _shade(tone, 0.6), [(tx - 3, ty + 4), (tx, ty - 5), (tx + 3, ty + 4)])
            pygame.draw.polygon(surface, tone, [(tx - 2, ty), (tx, ty - 6), (tx + 2, ty)])


def _mix(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def _pass_before(surface, size, road, rng):
    """Before the pass road is painted: boulders in the forest and the rock cut (a jagged grey rock face) along the road's lower edge."""
    w, h = size
    for _ in range(max(3, w // 90)):   # outcrops
        cx, cy, r = rng.randint(8, max(9, w - 8)), rng.randint(6, max(7, h - 6)), rng.randint(5, 9)
        if road.y - r - 8 < cy < road.bottom + r + 6:
            continue
        ring = [(cx + int(r * math.cos(a / 6 * 6.28) * rng.uniform(0.7, 1.15)), cy + int(r * 0.7 * math.sin(a / 6 * 6.28) * rng.uniform(0.7, 1.15)))
                for a in range(6)]
        pygame.draw.polygon(surface, _ROCK_LIT, ring)
        pygame.draw.polygon(surface, _ROCK_SHADE, [ring[0], ring[1], ring[2], (cx, cy)])
    x = rng.randint(-20, 10)
    while x < w - 20:   # rock cut: a rock wall along the road's lower edge, with strata and cracks, tapering at both ends
        end = min(w, x + rng.randint(80, 170))
        depth = min(h - road.bottom, 9)
        if depth >= 3:
            for xx in range(max(0, x), end, 2):
                edge = min(xx - x, end - xx)   # distance from the nearer end of this stretch
                d = min(depth, 2 + edge // 3)
                pygame.draw.rect(surface, _ROCK_LIT, (xx, road.bottom, 2, d))
                pygame.draw.rect(surface, _ROCK_SHADE, (xx, road.bottom + d - 2, 2, 2))
            for yy in range(road.bottom + 3, road.bottom + depth, 3):   # strata
                pygame.draw.line(surface, _ROCK_DARK, (max(0, x + 8), yy), (min(w, end - 8), yy), 1)
            for cx in range(max(0, x + 10), end - 10, rng.randint(9, 16)):   # cracks
                pygame.draw.line(surface, _ROCK_DARK, (cx, road.bottom), (cx + rng.randint(-1, 1), road.bottom + depth - 2), 1)
        x = end + rng.randint(20, 60)


def _pass_after(surface, size, road, rng):
    """After the pass road is painted: guardrail sections on its upper edge (none behind the number plate) and a rockslide
    across one lane."""
    w, h = size
    gap = (w // 2 - 28, w // 2 + 28)
    x = rng.randint(4, 30)
    while x < w - 20:   # guardrail: a rail on posts, standing on the road's upper edge
        end = min(w - 4, x + rng.randint(60, 130))
        if not (x < gap[1] and end > gap[0]):
            for px in range(x, end, 8):
                pygame.draw.line(surface, (120, 120, 116), (px, road.y + 1), (px, road.y + 6), 1)   # posts, sticking out 1px above the rail
            pygame.draw.line(surface, (190, 190, 184), (x, road.y + 2), (end, road.y + 2), 2)
        x = end + rng.randint(20, 50)
    sx = int(w * rng.choice((0.3, 0.62)))
    for _ in range(9):
        rx, ry = sx + rng.randint(-10, 10), road.y + rng.randint(2, max(2, road.h // 2))
        pygame.draw.rect(surface, rng.choice((_ROCK_LIT, _ROCK_SHADE, (140, 136, 126))), (rx, ry, rng.randint(2, 5), rng.randint(2, 4)))


def _build(size, stop_name, sites, tag_font):
    w, h = size
    rng = random.Random(f"site-map|{stop_name}|{','.join(sites)}")
    surface = pygame.Surface(size)
    mountain = bool(STOP_SCENERY.get(stop_name, {}).get("mountain"))
    surface.fill(ROAD)
    if mountain:
        _forest(surface, size, rng)
    cols, rows, road, bw, bh, ox, oy = _grid(w, h)
    cell_rect = lambda c, r: pygame.Rect(ox + road + c * (bw + road), oy + road + r * (bh + road), bw, bh)   # noqa: E731
    # dashed centre lines of the inner roads (a gap over each crossing)
    for c in range(1, 1 if mountain else cols):
        x = ox + c * (bw + road) + road // 2
        for y in range(oy, oy + rows * (bh + road) + road, 10):
            if not any(abs(y + 2 - (oy + r * (bh + road) + road // 2)) < road for r in range(rows + 1)):
                pygame.draw.line(surface, ROAD_LINE, (x, y), (x, y + 4), 1)
    for r in range(1, 1 if mountain else rows):
        y = oy + r * (bh + road) + road // 2
        for x in range(ox, ox + cols * (bw + road) + road, 10):
            if not any(abs(x + 2 - (ox + c * (bw + road) + road // 2)) < road for c in range(cols + 1)):
                pygame.draw.line(surface, ROAD_LINE, (x, y), (x + 4, y), 1)
    cells = {(c, r): _zone(c, r, cols, rows) for c in range(cols) for r in range(rows)}
    scenery = STOP_SCENERY.get(stop_name, {})
    river = _river_cells(cols, rows, rng, 2 * len(sites) + 1) if scenery.get("river") else set()   # laid first: the sites go on the dry blocks
    prefer = {}
    if river:   # a marina goes on a dry block right next to the river
        shore = {(c + dc, r + dr) for c, r in river for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0))} - river
        prefer = {i: shore for i, site in enumerate(sites) if SITE_STYLE.get(site, _DEFAULT_STYLE)[1] == "marina"}
    lake = set()
    wanted = scenery.get("lake", 0)   # a lake: the blocks on the right side of the city; laid first, the sites go on the left
    if wanted:
        lake = _shore_lake(min(wanted, max(2, len(cells) - (2 * len(sites) + 1))), cells)   # fewer blocks on a small map
    chosen = _place_sites(sites, cells, rng, river | lake, bottom_row=mountain, prefer=prefer)   # the pass road runs along the bottom
    water_side = _marina_water_sides({i: chosen[i] for i in prefer}, river)   # marina index -> the sides it lies on water (see there)
    site_cells = {cell for group in chosen.values() for cell in group}
    water = lake | river
    marina_cells = {cell for i in water_side for cell in chosen[i]}   # flooded with the river, so the road between them is water too
    base_kinds = ["helipad", "barracks", "tanks", "tents", "parade", "hangar"]
    for (c, r), zone in cells.items():
        if (c, r) not in site_cells and (c, r) not in water:
            if mountain:
                pass   # the forest covers it
            elif scenery.get("base"):
                _base_filler(surface, cell_rect(c, r), base_kinds[(c * 2 + r * 3 + rng.randrange(len(base_kinds))) % len(base_kinds)], rng)
            else:
                _filler(surface, cell_rect(c, r), zone == "outer", rng)
    if water:
        _draw_lake(surface, water | marina_cells, cell_rect, road, rng)   # the same water for a lake and a river (the marina's block is painted over it)
    if river:
        _draw_bridges(surface, river, cell_rect, road, random.Random(f"bridge|{stop_name}"))   # own rng: the layout stays as it was
    blocks = []
    if scenery.get("base"):
        _draw_fence(surface, size, road)   # under the site blocks and their tags
    for i, site in enumerate(sites):
        rect = cell_rect(*chosen[i][0]).unionall([cell_rect(*c) for c in chosen[i][1:]])   # a 2-block site is one merged block
        look = SITE_STYLE.get(site, _DEFAULT_STYLE)[1]
        if mountain and look == "highway":   # the pass road runs on past the edge cells to the edges of the map
            road_rect = pygame.Rect(0, rect.y, w, rect.h)
            fx = random.Random(f"pass-fx|{stop_name}")   # own rng: the layout stays as it was
            _pass_before(surface, size, road_rect, fx)
            _site_look(surface, road_rect, site, rng)
            _pass_after(surface, size, road_rect, fx)
        else:
            _site_look(surface, rect, site, rng, water_side.get(i))
        tag = text_surface(str(i + 1), tag_font, WHITE)
        if tag.get_width() + 6 <= rect.w and tag.get_height() + 6 <= rect.h:
            plate = pygame.Rect(0, 0, tag.get_width() + 6, tag.get_height() + 6)
            plate.center = rect.center
            pygame.draw.rect(surface, DARK, plate)
            surface.blit(tag, (plate.x + 3, plate.y + 3))
        blocks.append(rect)
    return surface, blocks


def _base(size, stop_name, sites):
    key = (size, stop_name, tuple(sites), element_size("scavenge.map_tag"), tuple(sorted(ACCESS.items())))
    hit = _BASE_CACHE.get(key)
    if hit is None:
        if len(_BASE_CACHE) >= 8:
            _BASE_CACHE.pop(next(iter(_BASE_CACHE)))
        hit = _BASE_CACHE[key] = _build(size, stop_name, tuple(sites), element_font("scavenge.map_tag"))
    return hit


def _shade_overlay(size, block):
    key = (size, tuple(block))
    hit = _DIM_CACHE.get(key)
    if hit is None:
        if len(_DIM_CACHE) >= 16:
            _DIM_CACHE.pop(next(iter(_DIM_CACHE)))
        hit = pygame.Surface(size, pygame.SRCALPHA)
        hit.fill((0, 0, 0, 130))
        hit.fill((0, 0, 0, 0), block)
        _DIM_CACHE[key] = hit
    return hit


def site_at(rect, stop_name, sites, pos):
    """The index (into `sites`) of the site whose block of the minimap drawn in `rect` is under `pos` (window pixels), or
    None. The hit area is the block with its outline, the same as draw_site_map draws."""
    rect = pygame.Rect(rect)
    if rect.w < 8 or rect.h < 8 or not sites or not rect.collidepoint(pos):
        return None
    local = (pos[0] - rect.x, pos[1] - rect.y)
    for i, block in enumerate(_base(rect.size, str(stop_name), sites)[1]):
        if block.inflate(4, 4).collidepoint(local):
            return i
    return None


def draw_site_map(surface, rect, stop_name, sites, selected):
    """Draw the minimap of `stop_name` in `rect` (the layout's "map"), with the block of sites[selected] outlined and
    everything else dimmed. `selected` is an index into `sites`, or -1 for none (nothing dimmed)."""
    rect = pygame.Rect(rect)
    if rect.w < 8 or rect.h < 8 or not sites:
        return
    base, blocks = _base(rect.size, str(stop_name), sites)
    surface.blit(base, rect.topleft)
    if 0 <= selected < len(blocks):
        old = surface.get_clip()
        surface.set_clip(rect)
        surface.blit(_shade_overlay(rect.size, blocks[selected]), rect.topleft)
        draw_frame(surface, blocks[selected].move(rect.topleft).inflate(4, 4), WHITE, 2 * PIX)
        surface.set_clip(old)
    draw_frame(surface, rect, BORDER, PIX)

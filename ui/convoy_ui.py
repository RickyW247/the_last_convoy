"""The convoy screen of THE LAST CONVOY: the convoy's vehicles (sprites, scroll, labels, controls), the scene itself,
the event log and the lower panel with the info panel (the HUD is in hud_ui.py). The clock, the background, the road
animation (dust, bounce) and the zombies are in convoy_scene.py. The scene art is also used by the title screen.
Drawing only."""
import math
from collections import OrderedDict
from functools import lru_cache

import pygame


from widgets import PIX, draw_frame, draw_panel

from .common import draw_paragraph, scaled_image
from .hud_ui import draw_hud   # noqa: F401  (the HUD moved to hud_ui.py; still importable from here)
from layout import (
    calculate_layout, fit_ratio, SCENE_BAR_Y, SCENE_BASELINE, SCENE_LABEL_Y, SCENE_REF_H,
)
from config import FRONT_HINT_MIN_VISIBLE, FRONT_HINT_SHOW_IF_FIRST
from layout_sizes import layout_size, line_gap
from data.map_data import SITES
from .map_system import draw_minimap
from .pixel_art import COARSE, choose_vehicle_scale
from theme import (ACCESS, DISABLED_BG, DISABLED_TEXT, FONT, GREEN, MUTED, PANEL, PANEL_LIGHT, RED, SMALL, TINY, WHITE,
                   YELLOW)
from .wheels_ui import draw_wheels   # the spinning wheels of the vehicles that have them (ui/wheels_ui.py)
from .vehicle_rendering import (art_rig_size, convoy_pads, get_rig_sprite, get_rig_source, get_vehicle_source, get_vehicle_sprite,
                                reference_rig_width, reference_sprite_height)
from .weather_ui import draw_weather_back, draw_weather_fog, draw_weather_front   # rain, fog, snow ... over the scene (ui/weather_ui.py)
from data.upgrade_data import UPGRADE_LOOKS, overlays_of
from data.vehicle_data import VEHICLE_LOOKS
from textscale import tpx
from history_log import Marked, prefixed
from widgets import (draw_bar, draw_colored_text, draw_spans, draw_text, element_font, fit_marked, skip_spans, wrap_colored,
                     fit_paragraph, fit_text, text_surface, wrap_pixels)

# The clock, the background, the road animation and the zombies live in convoy_scene.py (import their other names from there).
from .convoy_scene import (
    DEFAULT_SCENERY, SCENE_ASPECT, _dust_fractions, animation_time, draw_background_zombies, draw_dust,
    draw_scene_background, game_scenery, vehicle_bounce, vehicle_target_height
)

SHARP_SCALE = 2   # from this whole-number scale up (desktop and browser) vehicles are shrunk from the full PNG, not enlarged
_SHARP_CACHE = OrderedDict()   # (look, trailer, size, overlays, part) -> smooth-shrunk surface of the full-resolution picture; least recently used first
SHARP_CACHE_LIMIT = 320   # a convoy of every vehicle type needs up to 3 entries each (picture, base, pieces) at one window size


def _sharp_vehicle(look, trailer, size, overlays=(), part="all"):
    """The vehicle (plus trailer) shrunk smoothly from its full-resolution PNG to `size`, or None when that is not
    available. The PNGs are not perfectly regular pixel art, so enlarging the low-resolution sprite 3x or more looks
    blurry; a smooth shrink of the original stays sharp (as on the vehicles screen's cards)."""
    key = (look, trailer, size, overlays, part)
    if key in _SHARP_CACHE:
        _SHARP_CACHE.move_to_end(key)   # used just now: the last to be dropped
        return _SHARP_CACHE[key]
    try:
        source = get_rig_source(look, trailer, overlays, part) if trailer else get_vehicle_source(look, overlays, part)
    except KeyError:
        source = None
    picture = None if source is None else pygame.transform.smoothscale(source, size)
    _SHARP_CACHE[key] = picture
    while len(_SHARP_CACHE) > SHARP_CACHE_LIMIT:
        _SHARP_CACHE.popitem(last=False)   # the least recently used goes, one at a time (it used to clear everything at once)
    return picture


def _convoy_layout(vehicles, scene, scenery=DEFAULT_SCENERY):
    """(widths, sprite index, scale, gap, unit) for the convoy in `scene`: how wide each vehicle is on screen, without
    loading or building a single picture (the widths come from vehicle_rendering._REFERENCE_WIDTHS).

    One size for every vehicle, whatever the convoy holds: the picture is scaled with the scene (like the zombies and the
    background), never with the number of vehicles, so a vehicle keeps the same size next to the road and the zombies.
    The size is set by the TALLEST vehicle type, about VEHICLE_BACKGROUND_RATIO of the background picture's height
    (vehicle_target_height), so each type keeps its true size relative to the others. The sprites are low-resolution pixel art drawn at a whole-number scale; the coarse version
    (2 x 2 art pixels merged) is used when it comes closer to that height (pixel_art.choose_vehicle_scale)."""
    unit = scene.h / SCENE_REF_H   # 1.0 on the 270 px tall title scene: the sprites grow and shrink with the scene
    gap = max(2, int(4 * unit))
    # Measured at size factor 1.0: vehicles enlarged by vehicles.VEHICLE_SCENE_SIZE must not change the scale of the others.
    tallest = max(reference_sprite_height(t, coarse=False) for t in VEHICLE_LOOKS)
    target = vehicle_target_height(scene, scenery)
    # The size is no longer snapped to a whole number of art pixels: the target now follows the background continuously,
    # and a whole-number snap made the vehicles jump in size and, below SHARP_SCALE, fall back to the blurry enlarged
    # low-resolution sprite. Every vehicle is shrunk smoothly from its full-resolution PNG to the exact size instead.
    index, scale = 0, target / tallest
    # A vehicle whose upgrade pieces stick out of its PNG (a front bumper, a rear rack) is drawn on a bigger picture; the room
    # the pieces need is added to its width, so the pieces never lie over the next vehicle and the vehicle itself keeps its place.
    widths = [max(1, int(reference_rig_width(v.sprite_type, v.trailer, coarse=bool(index)) * scale))
              + sum(_pads(v, scale)[::2]) for v in vehicles]
    return widths, index, scale, gap, unit


def _pads(vehicle, scale):
    """(left, top, right) screen pixels of the room the upgrade pieces of `vehicle` need outside its PNG (vehicle_rendering.convoy_pads)."""
    return convoy_pads(vehicle.sprite_type, vehicle.trailer, overlays_of(vehicle), scale)


def _convoy_sprite(vehicle, scale, index):
    """The picture of one vehicle (plus the trailer it tows, if any) at the convoy's scale. Only built for a vehicle that is
    drawn: the picture is cached, but loading it for the first time takes a moment (the PNG is read and shrunk)."""
    look = vehicle.sprite_type   # an upgrade can change the picture (the Semi-Truck's trailer)
    overlays = overlays_of(vehicle)   # pieces of installed upgrades drawn on the vehicle (armour plates...)
    if not index:
        # The size is the low-resolution sprite's size in art pixels, worked out from the PNG's size (art_rig_size), so the
        # slow pixelated sprite is not built at all: the picture drawn is the smooth shrink of the full PNG.
        art = art_rig_size(look, vehicle.trailer, overlays)
        if art is not None:
            size = (max(1, int(art[0] * scale)), max(1, int(art[1] * scale)))
            sharp = _sharp_vehicle(look, vehicle.trailer, size, overlays)
            if sharp is not None:
                return sharp
    # Fallback (the coarse sprite, or a PNG that cannot be loaded and shows the placeholder): the pixelated sprite.
    s = get_rig_sprite(look, vehicle.trailer, coarse=bool(index), overlays=overlays)   # the vehicle plus the trailer it tows, if any
    size = (max(1, int(s.get_width() * scale)), max(1, int(s.get_height() * scale)))
    sharp = _sharp_vehicle(look, vehicle.trailer, size, overlays)
    return sharp or scaled_image(("vehicle", look, vehicle.trailer, index, overlays), s, size)


def _convoy_layers(vehicle, scale, index):
    """(picture, pieces) of one vehicle: `pieces` is the layer of its upgrade pieces (armour, bumper, rack, gun...) or None.
    The spinning wheels are drawn BETWEEN the two, so the wheels are always under the upgrade pieces. The two layers have
    the same size and position as the one picture _convoy_sprite returns; without pieces `picture` is that picture."""
    spr = _convoy_sprite(vehicle, scale, index)
    overlays = overlays_of(vehicle)
    if not overlays:
        return spr, None
    size = spr.get_size()
    base = _sharp_vehicle(vehicle.sprite_type, vehicle.trailer, size, overlays, "base")
    pieces = _sharp_vehicle(vehicle.sprite_type, vehicle.trailer, size, overlays, "pieces")
    if base is None or pieces is None:   # no full-resolution pictures: keep the single picture (wheels over the pieces)
        return spr, None
    return base, pieces


def _arrow_margin(scene):
    """Width of the strip at each side of the scene that holds a scroll arrow (only used when the convoy scrolls)."""
    return max(24, int(scene.w * 0.05))


def scroll_arrow_rects(scene, scenery=DEFAULT_SCENERY):
    """(left, right) rectangles of the convoy scroll arrows, at the sides of the scene, level with the vehicles."""
    scene = pygame.Rect(scene)
    unit = scene.h / SCENE_REF_H
    margin = _arrow_margin(scene)
    w, h = margin - 6, max(24, int(44 * unit))
    cy = scene.y + int(SCENE_BASELINE * scene.h) - int(vehicle_target_height(scene, scenery) / 2)
    top = max(scene.y, min(cy - h // 2, scene.bottom - h))
    return (scene.x + 3, top, w, h), (scene.right - 3 - w, top, w, h)


DRAG_PAGE_DWELL_MS = 450    # a dragged vehicle held at the scene's edge this long turns the convoy a page ...
DRAG_PAGE_REPEAT_MS = 800   # ... and another page this often while it is still held there
SCROLL_PAGE = 0.6   # of the scene's width: how far one arrow click slides the convoy (less than 1, so the views overlap)
SCROLL_EASE_MS = 90   # smoothing time of the convoy slide: the view closes about 63% of the remaining distance per this time
_VIEW = {"x": None, "t": 0}   # the animated scroll offset in pixels (None = not scrolling / not started)


def _scroll_plan(widths, view, gap, scene):
    """(scrolling, x0, offsets, view, max_view) for a convoy of sprites with these widths.

    offsets[i] is where vehicle i starts, relative to x0, in a line with no scrolling. When the whole convoy fits it is
    centred and nothing scrolls. Otherwise x0 is just inside the left edge and the line slides left by `view`, a distance
    in PIXELS clamped to 0..max_view (the arrow buttons are disabled at both ends and the vehicles run under them).

    The view is a pixel distance, not "which vehicle is at the left edge": every click then moves the same distance
    however long the vehicles are (a car carrier or crane truck used to make a click move almost nothing or skip several
    vehicles, because the view was snapped to vehicle boundaries and pushed on to keep the next vehicle peeking out)."""
    count = len(widths)
    offsets, pos = [], 0
    for w in widths:
        offsets.append(pos)
        pos += w + gap
    total = pos - gap
    if total <= scene.w * 0.94:
        return False, scene.x + (scene.w - total) // 2, offsets, 0, 0
    pad = int(scene.w * 0.03)
    x0 = scene.x + pad
    max_view = max(0, total - (scene.w - 2 * pad))
    return True, x0, offsets, max(0, min(int(view), max_view)), max_view


def convoy_scroll_state(game, scene):
    """(scrolling, can_scroll_left, can_scroll_right) for the convoy in `scene` (the rectangle draw_scene draws in).
    buttons.py uses it to add the arrow buttons only when some vehicles do not fit."""
    vehicles = game.vehicles
    scene = pygame.Rect(scene)
    if not vehicles:
        return False, False, False
    widths, _, _, gap, _ = _convoy_layout(vehicles, scene, game_scenery(game))
    scrolling, _, _, view, last = _scroll_plan(widths, getattr(game, "convoy_scroll", 0), gap, scene)
    return scrolling, view > 0, view < last


def scroll_convoy(game, step, scene):
    """Slide the convoy one page (SCROLL_PAGE of the scene's width) left (-1) or right (+1), kept inside the convoy; the
    shown view eases there (draw_convoy_vehicles)."""
    scene = pygame.Rect(scene)
    widths, _, _, gap, _ = _convoy_layout(game.vehicles, scene, game_scenery(game))
    _, _, _, view, last = _scroll_plan(widths, getattr(game, "convoy_scroll", 0), gap, scene)
    game.convoy_scroll = max(0, min(last, view + int(step * SCROLL_PAGE * scene.w)))


def pan_convoy(game, dx, scene):
    """Slide the convoy along with a finger that moved `dx` pixels sideways (touch swipe): the convoy follows the finger, so
    dragging left shows the vehicles further right. Kept inside the convoy; the shown view eases there (draw_convoy_vehicles)."""
    scene = pygame.Rect(scene)
    widths, _, _, gap, _ = _convoy_layout(game.vehicles, scene, game_scenery(game))
    scrolling, _, _, view, last = _scroll_plan(widths, getattr(game, "convoy_scroll", 0), gap, scene)
    if scrolling:
        game.convoy_scroll = max(0, min(last, view - int(dx)))


LABEL_PLATE = (12, 14, 20, 200)   # the dark backing of a name label: the road and its white lane markings are behind it


@lru_cache(maxsize=64)
def _label_plate(width, height):
    plate = pygame.Surface((width, height), pygame.SRCALPHA)
    plate.fill(LABEL_PLATE)
    return plate


@lru_cache(maxsize=256)
def _outlined_text(text, font=TINY, color=WHITE):
    """Text (white unless `color`) with a 1 px dark outline (cached per string, font and colour), so it stays readable on any part of the background."""
    face, edge = text_surface(text, font, color), text_surface(text, font, (0, 0, 0))
    out = pygame.Surface((face.get_width() + 2, face.get_height() + 2), pygame.SRCALPHA)
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2), (0, 0), (2, 0), (0, 2), (2, 2)):
        out.blit(edge, (dx, dy))
    out.blit(face, (1, 1))
    return out


LABEL_HITS = []   # (rect, vehicle_type) of the vehicle name labels drawn last frame: what a click on a label hits


def vehicle_label_at(pos):
    """The vehicle type whose name label is at `pos` (window pixels) on the convoy scene as last drawn, else None."""
    for rect, vehicle_type in LABEL_HITS:
        if rect.collidepoint(pos):
            return vehicle_type
    return None


SELECTED_BOX = []   # [rect] of the selected vehicle's frame (its box) drawn last frame, or empty: a click inside it keeps the selection


def selected_box_at(pos):
    """True when `pos` (window pixels) is inside the selected vehicle's frame as last drawn."""
    return any(rect.collidepoint(pos) for rect in SELECTED_BOX)


CONTROL_HITS = []   # (rect, kind, vehicle_type) of the selected vehicle's enabled controls drawn last frame; kind: "left" / "right" / "info"


def vehicle_control_at(pos):
    """(kind, vehicle_type) of the selected vehicle's control ("left" / "right" arrow, "info" icon) at `pos` (window pixels) on
    the convoy scene as last drawn, else None. Checked before the name labels, because the controls may lie over a neighbour's label."""
    for rect, kind, vehicle_type in CONTROL_HITS:
        if rect.collidepoint(pos):
            return kind, vehicle_type
    return None


def _draw_control(surface, rect, text, font, enabled=True):
    """One small square button of the selected vehicle (an arrow or the info icon). A greyed one is drawn but is not a hit."""
    draw_panel(surface, rect, PANEL_LIGHT if enabled else DISABLED_BG, 1 if enabled else 0)
    glyph = text_surface(text, font, WHITE if enabled else DISABLED_TEXT)
    surface.blit(glyph, glyph.get_rect(center=rect.center))


def draw_scene_label(surface, text, font=TINY, color=WHITE, **place):
    """Text on the convoy scene (a vehicle's name, the count of vehicles out of view, the captions at the top) on a dark,
    semi-transparent plate with outlined text, so the road markings, the clouds and the grass behind it never make it
    hard to read. `place` is a pygame Rect anchor, e.g. midtop=(x, y) or topleft=(x, y). Returns the text's rect."""
    label = _outlined_text(text, font, color)
    rect = label.get_rect(**place)
    plate = rect.inflate(6, 0)
    surface.blit(_label_plate(plate.w, plate.h), plate)
    surface.blit(label, rect)
    return rect


def _label_font(surface, vehicles, widths, gap, scene_h, room_h):
    """The font of the vehicle name labels (and of the "2+" counts): element "convoy.vehicle_label" in layout_sizes.py. It never
    changes to fit the scene or a vehicle: a name too wide for its vehicle is cut with "..." when it is drawn. The other
    arguments are accepted so that existing callers keep working, and are ignored."""
    return element_font("convoy.vehicle_label")


def _front_hint_plan(vehicles, centres, selected_type, front_bonus, scene, font):
    """Where the front-bonus hints go, worked out for EVERY vehicle of the convoy in the convoy's own coordinates (`centres[i]`
    is vehicle i's centre, not shifted by the scroll), so the plan never depends on which vehicles happen to be in view: a
    hint does not jump up or down while the convoy scrolls. Returns {vehicle: (text, font, colour, row)}.

    The text is "FIRST BONUS: +3 DEF" for the first vehicle (it is giving it now) and a dimmed "IF FIRST: +8 DEF" for the others
    (what they would give in the lead); a first vehicle whose bonus is 0 gets "FIRST: NO BONUS" (short: "NO BONUS"), and any
    other vehicle whose bonus is 0 gets nothing. The selected vehicle is placed first and
    keeps its full text on row 0. A hint that would overlap one already placed moves one row up, then drops to the short
    "+8 DEF", and is left out only when neither fits. With config.FRONT_HINT_SHOW_IF_FIRST off only the first vehicle has one."""
    plan, taken = {}, []
    for number in sorted(range(len(vehicles)), key=lambda i: vehicles[i].vehicle_type != selected_type):   # selected first
        vehicle = vehicles[number]
        bonus = front_bonus(vehicle)
        is_first = number == 0
        if bonus <= 0 and not is_first:   # a vehicle with no bonus gets no hint, unless it leads the convoy
            continue
        if not is_first and not FRONT_HINT_SHOW_IF_FIRST:   # config: only the first vehicle's hint
            continue
        if bonus <= 0:   # the first vehicle gives no defense bonus: say so
            full, short = "FIRST: NO BONUS", "NO BONUS"
        else:
            full = f"FIRST BONUS: +{bonus} DEF" if is_first else f"IF FIRST: +{bonus} DEF"
            short = f"+{bonus} DEF"
        color = WHITE if is_first else MUTED   # dimmed (the theme's grey, so high contrast brightens it): it is what the vehicle would give, not what the convoy has now
        done = False
        for text in (full, short):
            use = font   # the size is the element's own ("convoy.front_hint"); a text too wide for the scene tries the shorter one
            if use.size(text)[0] + 8 > scene.w:
                continue
            width, height = use.size(text)[0] + 2, use.size(text)[1] + 2   # the size of the outlined text
            for row in (0, 1):
                rect = pygame.Rect(centres[number] - width // 2, -row * (height + 1), width, height).inflate(8, 0)
                if not any(rect.colliderect(other) for other in taken):
                    taken.append(rect)
                    plan[vehicle] = (text, use, color, row)
                    done = True
                    break
            if done:
                break
    return plan


def _draw_front_hints(surface, plan, frames, scene):
    """Draw the planned front-bonus hints (_front_hint_plan) above the vehicles in `frames` ((vehicle, rect of its selection
    frame) for the vehicles enough in view, config.FRONT_HINT_MIN_VISIBLE)."""
    area = scene.inflate(-8, -2)
    for vehicle, frame in frames:
        entry = plan.get(vehicle)
        if entry is None:
            continue
        text, use, color, row = entry
        label = _outlined_text(text, use, color)
        rect = label.get_rect(midbottom=(frame.centerx, frame.top - 2 * PIX - row * (label.get_height() + 1)))
        rect.clamp_ip(area)   # never leaves the scene (a tall vehicle, or one at the edge)
        draw_scene_label(surface, text, use, color, topleft=rect.topleft)


def draw_convoy_vehicles(surface, game, scene, labels=True, between=None):
    """Draw the owned vehicles in a left-facing line, sized and placed relative to the scene rectangle. A convoy too long
    for the scene slides sideways (eased) when the arrow buttons change game.convoy_scroll; vehicles run under the arrows.

    Two passes: first every vehicle (dust, picture, wheels), then `between()` if given (the fog layer, so it covers the
    vehicles), then the name labels and health bars on top of that."""
    vehicles = game.vehicles
    del LABEL_HITS[:]   # rebuilt below, so a click never hits a label that is no longer on screen
    del CONTROL_HITS[:]
    del SELECTED_BOX[:]
    if not vehicles:
        return
    scene = pygame.Rect(scene)
    widths, index, scale, gap, unit = _convoy_layout(vehicles, scene, game_scenery(game))
    scrolling, x0, offsets, target, _ = _scroll_plan(widths, getattr(game, "convoy_scroll", 0), gap, scene)

    reveal = getattr(game, "convoy_reveal", None)   # a vehicle that was just selected / highlighted / moved must be on screen
    if reveal is not None:
        game.convoy_reveal = None
        names = [v.vehicle_type for v in vehicles]
        if scrolling and reveal in names:
            i = names.index(reveal)
            margin, pad = _arrow_margin(scene), int(scene.w * 0.03)
            lowest = offsets[i] + widths[i] + pad - scene.w + margin   # the view must be at least this ...
            highest = offsets[i] + pad - margin                        # ... and at most this, to keep it clear of the arrows
            wanted = highest if lowest > highest else max(lowest, min(target, highest))
            if wanted != target:
                game.convoy_scroll = max(0, wanted)
                scrolling, x0, offsets, target, _ = _scroll_plan(widths, game.convoy_scroll, gap, scene)

    now = animation_time()
    if scrolling:   # ease the view offset towards the target instead of jumping (REDUCE MOTION: jump, the clock is frozen)
        if _VIEW["x"] is None or ACCESS["reduce_motion"]:
            _VIEW["x"] = target
        else:
            dt = max(0, min(100, now - _VIEW["t"]))
            _VIEW["x"] += (target - _VIEW["x"]) * (1 - math.exp(-dt / SCROLL_EASE_MS))
            if abs(target - _VIEW["x"]) < 0.5:
                _VIEW["x"] = target
        view = round(_VIEW["x"])
    else:
        _VIEW["x"] = None
        view = 0
    _VIEW["t"] = now

    # A label being dragged: the vehicle follows the pointer, the line re-orders live under it, and holding it at the scene's edge
    # turns the convoy a page (like dragging an app icon to the next home screen).
    drag = getattr(game, "convoy_drag", None)
    if drag is not None and not (drag["active"] and not drag["dead"] and drag["type"] in [v.vehicle_type for v in vehicles]):
        drag = None
    if drag is not None:
        if scrolling:
            edge = max(_arrow_margin(scene), int(scene.w * 0.08))
            side = -1 if drag["x"] < scene.x + edge else (1 if drag["x"] > scene.right - edge else 0)
            ticks = pygame.time.get_ticks()   # (not animation_time: that is frozen by REDUCE MOTION)
            if side != drag["edge"]:
                drag["edge"], drag["since"], drag["paged"] = side, ticks, False
            elif side and ticks - drag["since"] >= (DRAG_PAGE_REPEAT_MS if drag["paged"] else DRAG_PAGE_DWELL_MS):
                scroll_convoy(game, side, scene)
                drag["since"], drag["paged"] = ticks, True
        names = [v.vehicle_type for v in vehicles]
        held = names.index(drag["type"])
        if drag["left0"] is None:
            drag["left0"] = x0 + offsets[held] - view   # where the picture was when the drag began
        centre = drag["left0"] + drag["x"] - drag["start"][0] + widths[held] / 2
        ahead = sum(1 for i in range(len(vehicles)) if i != held and x0 + offsets[i] - view + widths[i] / 2 < centre)
        if ahead != held and game.move_vehicle(drag["type"], 1 if ahead > held else -1, reveal=False):
            widths, index, scale, gap, unit = _convoy_layout(vehicles, scene, game_scenery(game))   # the order changed: one step a frame
            scrolling, x0, offsets, _, _ = _scroll_plan(widths, getattr(game, "convoy_scroll", 0), gap, scene)

    # Rows inside the scene: wheels on the road, then the name label, then the health bar. In a very short
    # scene the rows are pulled up so that the label and bar never leave the scene.
    bar_h = max(3, int(5 * unit))
    bar_y = min(scene.y + int(SCENE_BAR_Y * scene.h), scene.bottom - bar_h - 2)
    nominal_label_y = scene.y + int(SCENE_LABEL_Y * scene.h)
    label_font = _label_font(surface, vehicles, widths, gap, scene.h, bar_y - nominal_label_y) if labels else element_font("convoy.vehicle_label")
    hint_font = element_font("convoy.front_hint")
    control_font = element_font("convoy.control")
    label_y = min(nominal_label_y, bar_y - label_font.get_linesize() - 1)
    baseline = min(scene.y + int(SCENE_BASELINE * scene.h), label_y - 2)   # y where vehicle bodies rest

    pix = max(1, round(scale / (COARSE if index else 1)))   # one art pixel on screen: the unit of the bounce and the dust
    old_clip = surface.get_clip()
    surface.set_clip(scene.clip(old_clip))   # everything of the convoy is cut off at the scene's edges
    left_out = right_out = 0
    placed = []   # (x, picture, vehicle, look) of the vehicles in view, for the labels and bars drawn after `between`
    order = list(enumerate(vehicles))
    if drag is not None:   # the dragged vehicle is drawn last, over the others
        order.sort(key=lambda item: item[1].vehicle_type == drag["type"])
    for number, vehicle in order:
        x = x0 + offsets[number] - view
        dragged = drag is not None and vehicle.vehicle_type == drag["type"]
        if dragged:
            slot_x = x   # the free place it would drop into
            x = drag["left0"] + drag["x"] - drag["start"][0]
            x = max(scene.x - widths[number] // 2, min(x, scene.right - widths[number] // 2))   # never leaves the scene
        elif x + widths[number] <= scene.x:
            left_out += 1
            continue
        elif x >= scene.right:
            right_out += 1
            continue
        spr, pieces = _convoy_layers(vehicle, scale, index)   # only the vehicles in view are built
        look = UPGRADE_LOOKS.get(vehicle.sprite_type) or VEHICLE_LOOKS[vehicle.vehicle_type]
        # PNG sprites carry their own size, so rest the bottom edge of the image on the road baseline.
        y = baseline - spr.get_height()
        # The picture may be bigger than the vehicle (upgrade pieces sticking out at the left, top or right): the vehicle itself,
        # which the dust, the wheels and the labels go by, starts (pad_left, pad_top) in from its corner.
        pad_left, pad_top, pad_right = _pads(vehicle, scale)
        body_x, body_w, body_h = x + pad_left, spr.get_width() - pad_left - pad_right, spr.get_height() - pad_top
        draw_dust(surface, now, number, body_x, baseline, (body_w, body_h), pix, vehicle.sprite_type,
                  _dust_fractions(vehicle, bool(index)))
        lift = vehicle_bounce(now, number) * pix
        if dragged:   # held up off the road, with its slot marked
            lift += max(4, int(8 * unit))
            slot = pygame.Rect(slot_x + pad_left - 3, y + pad_top - 3, body_w + 6, baseline - y - pad_top + 6)
            draw_frame(surface, slot, WHITE, PIX)
        surface.blit(spr, (x, y - lift))   # only the picture bounces, not its label or bar
        draw_wheels(surface, vehicle.sprite_type, vehicle.trailer, (body_w, body_h), (body_x, y + pad_top - lift), now, number)   # the wheels turn on the body
        if pieces is not None:
            surface.blit(pieces, (x, y - lift))   # the upgrade pieces go on top of the wheels
        placed.append((body_x, body_w, vehicle, look, y + pad_top - lift, baseline))
    if between:
        between()   # e.g. the fog: over the vehicle pictures, under their labels and bars
    selected_type = getattr(game, "convoy_selected", None)
    cursor_type = getattr(game, "convoy_cursor", None)
    chosen = None   # (label rect, vehicle) of the selected vehicle: its controls are drawn after every label
    frames = []   # (vehicle, selection frame rect) of every vehicle enough in view (config.FRONT_HINT_MIN_VISIBLE; and the selected one), for the front-bonus hints
    for x, body_w, vehicle, look, top, floor in placed:
        if not labels:   # the title screen shows the bare convoy
            break
        frame = pygame.Rect(x - 4, top - 4, body_w + 8, floor - top + 8)
        shown_w = min(x + body_w, scene.right) - max(x, scene.x)   # how much of the vehicle's body is inside the scene
        if shown_w >= body_w * FRONT_HINT_MIN_VISIBLE or vehicle.vehicle_type == selected_type:   # hints only for vehicles this much in view
            frames.append((vehicle, frame))
        if vehicle.vehicle_type == selected_type:   # thick outline: selected (the arrows and icon below say so too, not colour alone)
            draw_frame(surface, frame, YELLOW, 2 * PIX)
            box = frame.inflate(2 * PIX, 2 * PIX).clip(scene)
            if box.w > 0 and box.h > 0:
                SELECTED_BOX.append(box)
        elif vehicle.vehicle_type == cursor_type:   # thin outline: the keyboard highlight
            draw_frame(surface, pygame.Rect(x - 3, top - 3, body_w + 6, floor - top + 6), WHITE, PIX)
        cx = x + body_w // 2
        health_pct = vehicle.health / max(1, vehicle.stats["health"])
        text = look["label"]
        font = label_font
        room = max(1, body_w + gap - 8)   # the width the name may use under its vehicle
        if ACCESS["colorblind"]:   # the bar colour is not the only signal: say the health in words too
            percent = f"{round(health_pct * 100)}%"
            text = next((t for t in (f"{text} {percent}", percent) if font.size(t)[0] <= room), percent)
        text = fit_text(text, font, room)   # a name too wide for its vehicle is cut with "...": the size never changes
        label_rect = draw_scene_label(surface, text, font, midtop=(cx, label_y))
        hit = label_rect.inflate(10, 8).clip(scene)   # a little larger than the plate: easier to click
        if hit.w > 0 and hit.h > 0:
            LABEL_HITS.append((hit, vehicle.vehicle_type))
        if vehicle.vehicle_type == selected_type and drag is None:   # (no controls while a label is being dragged)
            chosen = (label_rect, vehicle)
        bar_color = GREEN if health_pct >= 0.6 else (YELLOW if health_pct >= 0.3 else RED)
        bar_w = max(10, min(body_w - 10, 70))
        draw_bar(surface, cx - bar_w // 2, bar_y, bar_w, bar_h, vehicle.health, vehicle.stats["health"], bar_color)
    front_bonus = getattr(game, "front_bonus_of", None)
    if labels and selected_type is not None and front_bonus and frames:   # the front-line defense bonus, above every vehicle in view
        centres = []   # every vehicle's centre in the convoy's own coordinates (not shifted by the scroll), in line order
        for number, vehicle in enumerate(vehicles):
            pad_left, _pad_top, pad_right = _pads(vehicle, scale)
            centres.append(x0 + offsets[number] + pad_left + max(1, widths[number] - pad_left - pad_right) // 2)
        plan = _front_hint_plan(vehicles, centres, selected_type, front_bonus, scene, hint_font)
        _draw_front_hints(surface, plan, frames, scene)
    if chosen is not None:   # [i] [<] NAME [>] [+]: drawn last, over the neighbours' labels. Greyed arrows at the ends of the line.
        label_rect, vehicle = chosen
        side = max(14, control_font.get_linesize() + 4)
        row = label_rect.centery - side // 2
        left = pygame.Rect(label_rect.x - 6 - side, row, side, side)
        right = pygame.Rect(label_rect.right + 6, row, side, side)
        info = pygame.Rect(left.x - 4 - side, row, side, side)       # the info icon: left of the < button
        upgrade = pygame.Rect(right.right + 4, row, side, side)      # the + button: right of the > button (opens the upgrade screen)
        first, last = vehicles[0] is vehicle, vehicles[-1] is vehicle
        for rect, kind, glyph, enabled in ((info, "info", "i", True), (left, "left", "<", not first),
                                           (right, "right", ">", not last),
                                           (upgrade, "upgrade", "+", bool(game.available_upgrades(vehicle.vehicle_type)))):
            _draw_control(surface, rect, glyph, control_font, enabled)
            hit = rect.inflate(4, 4).clip(scene)
            if enabled and hit.w > 0 and hit.h > 0:
                CONTROL_HITS.append((hit, kind, vehicle.vehicle_type))
    surface.set_clip(old_clip)
    if scrolling and labels:   # say how many vehicles are completely out of view at each side (the arrows are the buttons)
        row = label_y + label_font.get_linesize() // 2
        if left_out:
            more = _outlined_text(f"{left_out}+", label_font)
            rect = more.get_rect(midleft=(scene.x + 6, row))
            surface.blit(_label_plate(rect.w + 6, rect.h), rect.inflate(6, 0).topleft)
            surface.blit(more, rect)
        if right_out:
            more = _outlined_text(f"+{right_out}", label_font)
            rect = more.get_rect(midright=(scene.right - 6, row))
            surface.blit(_label_plate(rect.w + 6, rect.h), rect.inflate(6, 0).topleft)
            surface.blit(more, rect)




def draw_scene_art(surface, game, scene, zombie_limit=None, labels=True):
    """The convoy picture inside `scene`: background, zombies and vehicles, all placed relative to it."""
    scene = pygame.Rect(scene)
    pygame.draw.rect(surface, (20, 27, 29), scene)
    scenery = game_scenery(game)   # "city", "highway", "desert" or "coast"
    draw_scene_background(surface, scene, scenery=scenery)
    draw_background_zombies(surface, game, scene, zombie_limit, scenery=scenery)
    weather = getattr(game, "weather", "Clear")   # a game without weather is clear
    now = animation_time()
    draw_weather_back(surface, weather, scene, now)    # tint and heat shimmer: behind the vehicles
    draw_convoy_vehicles(surface, game, scene, labels,   # the fog goes over the vehicle pictures but under their labels and bars
                         between=lambda: draw_weather_fog(surface, weather, scene, now))
    draw_weather_front(surface, weather, scene, now)   # rain, snow, sand, lightning: in front of everything


SCENE_MAX_WIDEN = 2.0   # on a wide window the scene may grow up to this many times wider than 10:3 (1.0 = never wider)


def scene_rect(area):
    """The rectangle the convoy scene is drawn in, inside the allocated `area`: the same height as the 10:3 fit (so the
    vehicles and zombies keep their size), but widened to the width of the area on wide windows, up to SCENE_MAX_WIDEN
    times the 10:3 width, so that more of a long convoy fits before the scroll arrows are needed. draw_scene and the
    arrow buttons (buttons.py) both use this, so they always agree."""
    area = pygame.Rect(area)
    base = pygame.Rect(fit_ratio(tuple(area), *SCENE_ASPECT))
    width = min(area.w, int(base.w * SCENE_MAX_WIDEN))
    return pygame.Rect(area.x + (area.w - width) // 2, base.y, width, base.h)


def draw_scene(surface, game, scene=None):
    if scene is None:
        scene = calculate_layout(*surface.get_size())["scene"]

    # The picture keeps the height of the 10:3 fit and is widened on wide windows (scene_rect).
    scene = scene_rect(scene)
    draw_scene_art(surface, game, scene)

    small = element_font("convoy.caption")
    # On plates like the vehicle labels: the sky behind them has bright clouds.
    draw_scene_label(surface, "WEST  <---", small, topleft=(scene.x + 12, scene.y + 10))
    draw_scene_label(surface, "CONVOY ON THE ROAD", small, topright=(scene.right - 12, scene.y + 10))
    # The weather in words (never colour alone) under the captions. While travelling the TRAVELLING banner covers this
    # strip and carries the weather itself (travel_banner.py).
    weather = getattr(game, "weather", "Clear")
    label = getattr(game, "weather_label", None)
    if weather != "Clear" and callable(label) and not getattr(game, "journey", None):
        draw_scene_label(surface, f"WEATHER: {label().upper()}", small,
                         topleft=(scene.x + 12, scene.y + 10 + small.get_linesize() + 8))


EVENTS_LABEL = "RECENT EVENTS: "
EVENTS_MIN_TOP = 4   # the least space above the first line: a box too short for its lines at EVENTS_TOP_PAD uses this instead
EVENTS_TOP_PAD = int(layout_size("convoy.events_top_pad"))   # space above the first line of the events box (layout_sizes.SIZES); the HISTORY tag lines up with it


def _events_plan(messages, width, height, fonts, max_lines, top=None):
    """(font, lines) for the event log: the newest message after the label on the first line, then the older ones
    (up to max_lines lines in all, or every message that fits). The largest font that shows all the wanted lines
    with each one fitting the width is used; failing that the smallest such font, with the lines cut with "...";
    failing that (a very short panel) the largest font that fits the height, with fewer lines."""
    want = max(1, min(len(messages), max_lines or len(messages)))
    full = partial = None
    for font in fonts:
        room = (height - (EVENTS_TOP_PAD if top is None else top) - 4) // (font.get_linesize() + 1)
        if room < 1:
            continue
        count = min(want, room)
        lines = [EVENTS_LABEL + messages[0] if messages else EVENTS_LABEL.strip()] + messages[1:count]
        if count < want:
            partial = partial or (font, lines)
            continue
        full = (font, lines)
        if all(font.size(line)[0] <= width for line in lines):
            return font, lines
    return full or partial or (fonts[-1] if fonts else TINY, [EVENTS_LABEL.strip()])


def _wrapped_events(messages, width, height, fonts, max_lines=None, gap=None, top=None, labelled=True):
    """(font, [(line, message number, spans)]) for the event log, or None when no font shows the newest message
    whole. Every message is wrapped to `width` (the newest one after the label); the largest of `fonts` (largest first) in
    which the newest message fits `height` is used, followed by as many whole older messages as there is room for. This lets
    a long message use the big font on several lines, where one line would have forced the tiny font. `max_lines` caps the
    lines (the compact layout's strip shows two) and `gap` is the extra space between lines (default: the wide layout's).
    `top` is the space above the first line (default EVENTS_TOP_PAD) and `labelled` False leaves "RECENT EVENTS:" off the
    newest message (the ultrawide box draws it in its own header)."""
    gap = line_gap("convoy.events") if gap is None else gap
    top = EVENTS_TOP_PAD if top is None else top
    for font in fonts:
        room = (height - top - 4) // (font.get_linesize() + 1 + gap)
        if max_lines:
            room = min(room, max_lines)
        if labelled:
            first = prefixed(EVENTS_LABEL, messages[0]) if messages else EVENTS_LABEL.strip()
        else:
            first = messages[0] if messages else ""
        newest = wrap_colored(first, font, width)
        if not newest or len(newest) > room or any(font.size(line)[0] > width for line, _spans in newest):
            continue
        lines = [(line, 0, spans) for line, spans in newest]
        for number, message in enumerate(messages[1:room + 1], 1):   # every message takes a line at least
            wrapped = wrap_colored(message, font, width)   # colours are worked out on the whole message, then wrapped
            if len(lines) + len(wrapped) > room:
                break
            lines.extend((line, number, spans) for line, spans in wrapped)
        return font, lines
    return None


HISTORY_TAG = "HISTORY"


def _draw_events_box(surface, game, rect, button, hovered):
    """The ULTRAWIDE layout's events box (a box, not a row): a header row with "RECENT EVENTS:" on the left and the HISTORY
    button on the right, a divider under it, and the messages below it using the whole width of the box. The button sits in
    the header, apart from the text, so it does not read as part of a sentence."""
    pad = 10
    font = element_font("convoy.events")
    tag_font = element_font("convoy.events_tag")
    tag_w = tag_font.size(HISTORY_TAG)[0] + 14
    tag_h = max(1, min(rect.h - EVENTS_TOP_PAD - 4, tag_font.get_linesize() + 6))
    head_h = max(tag_h, font.get_linesize())
    head_y = rect.y + EVENTS_TOP_PAD
    x = rect.x + pad

    label_w = max(20, rect.w - pad * 3 - tag_w)
    draw_text(surface, fit_text(EVENTS_LABEL.rstrip(), font, label_w), x, head_y + (head_h - font.get_linesize()) // 2, YELLOW, font)
    tag = pygame.Rect(rect.right - pad - tag_w, head_y + (head_h - tag_h) // 2, tag_w, tag_h)
    draw_panel(surface, tag, (62, 74, 76) if hovered else (45, 55, 57), 1)
    draw_text(surface, HISTORY_TAG, tag.x + 7, tag.y + (tag.h - tag_font.get_linesize()) // 2, YELLOW, tag_font)
    divider_y = head_y + head_h + 4
    pygame.draw.line(surface, (70, 82, 83), (rect.x + pad, divider_y), (rect.right - pad - 1, divider_y))

    top = divider_y + 5 - rect.y   # where the first message starts, from the top of the box
    width = max(20, rect.w - pad * 2)
    messages = [m if isinstance(m, Marked) else str(m) for m in game.log]
    gap = line_gap("convoy.events")
    wrapped = _wrapped_events(messages, width, rect.h, (font,), None, gap, top=top, labelled=False)
    if wrapped:
        font, entries = wrapped
        step = font.get_linesize() + 1 + gap
        y = rect.y + top
        for line, number, spans in entries:
            color = WHITE if number == 0 else MUTED
            if font.size(line)[0] <= width:
                draw_spans(surface, spans, x, y, color, font)
            else:   # one word wider than the box: cut with "..."
                draw_colored_text(surface, fit_text(line, font, width), x, y, color, font)
            y += step
    else:   # not even the newest message fits whole: one line per message, cut with "..."
        step = font.get_linesize() + 1
        y = rect.y + top
        for i, message in enumerate(messages[:max(0, (rect.h - top - 4) // step)]):
            draw_colored_text(surface, fit_marked(message, font, width), x, y, WHITE if i == 0 else MUTED, font)
            y += step

    if button is not None and button.focused and button.enabled:
        draw_frame(surface, rect, YELLOW)   # keyboard focus ring (the box is the button)


def draw_events(surface, game, rect=None, max_lines=None, button=None, boxed=False):
    """The recent-events panel: "RECENT EVENTS: <newest>" and below it the older messages, one line each (max_lines
    caps the lines; the compact layout's strip shows two). The font grows with the window. The whole bar is the
    HISTORY button (`button`, built by buttons.py): a "HISTORY [H]" tag sits at its right, the bar lights up under
    the mouse and gets the yellow focus ring from the keyboard."""
    if rect is None:
        rect = calculate_layout(*surface.get_size())["events"]
    rect = pygame.Rect(rect)
    hovered = button is not None and button.enabled and rect.collidepoint(pygame.mouse.get_pos())

    draw_panel(surface, rect, (34, 42, 45) if hovered else (25, 31, 34), 0)
    draw_frame(surface, rect, (120, 132, 133) if hovered else (70, 82, 83), 1 * PIX)

    if boxed and not max_lines:   # the ultrawide layout's box has its own look (the other layouts are drawn below, as always)
        _draw_events_box(surface, game, rect, button, hovered)
        return

    pad = 10
    fonts = (element_font("convoy.events"),)   # one size: a message too long for the bar wraps or is cut with "..."
    tag_w = 0
    if button is not None:
        # The tag is cut from the width of the text lines, so no line runs under it.
        tag_font = element_font("convoy.events_tag")
        tag_w = tag_font.size(HISTORY_TAG)[0] + 14
    width = max(20, rect.w - pad * 2 - (tag_w + pad if tag_w else 0))
    messages = [m if isinstance(m, Marked) else str(m) for m in game.log]   # Marked: knows its good / bad parts
    # The compact layout's strip is short: its lines sit tight (no extra gap) and are capped at max_lines, but a long newest
    # message still wraps onto the second line instead of being cut with "...". Only when it does not fit even then does the
    # one-line-per-message plan below (with "...") take over.
    gap = 0 if max_lines else line_gap("convoy.events")   # extra air between the lines of the log (layout_sizes.GAPS)
    # The space above the first line is EVENTS_TOP_PAD, but a short box keeps its wrapping rather than the space: if the lines do
    # not fit with it, the box falls back to EVENTS_MIN_TOP (what it always had). The compact strip centres its text and
    # keeps its old room.
    top_pad = EVENTS_MIN_TOP if max_lines else EVENTS_TOP_PAD
    wrapped = _wrapped_events(messages, width, rect.h, fonts, max_lines, gap, top=top_pad)
    if not wrapped and top_pad > EVENTS_MIN_TOP:
        top_pad = EVENTS_MIN_TOP
        wrapped = _wrapped_events(messages, width, rect.h, fonts, max_lines, gap, top=top_pad)
    x = rect.x + pad
    if wrapped:
        font, entries = wrapped
        step = font.get_linesize() + 1 + gap
        y = rect.y + (max(3, (rect.h - len(entries) * step) // 2) if max_lines else top_pad)   # centred in the compact strip
        label = EVENTS_LABEL.rstrip()
        for i, (line, number, spans) in enumerate(entries):
            color = WHITE if number == 0 else MUTED
            if i == 0 and line.startswith(label):   # the label in yellow, the start of the newest message after it
                draw_text(surface, label, x, y, YELLOW, font)
                draw_spans(surface, skip_spans(spans, len(label)), x + font.size(EVENTS_LABEL)[0], y, color, font)
            elif font.size(line)[0] <= width:
                draw_spans(surface, spans, x, y, color, font)
            else:   # one word wider than the bar: cut with "..."
                draw_colored_text(surface, fit_text(line, font, width), x, y, color, font)
            y += step
    else:
        font, lines = _events_plan(messages, width, rect.h, fonts, max_lines, top=top_pad)
        step = font.get_linesize() + 1
        y = rect.y + (max(3, (rect.h - len(lines) * step) // 2) if max_lines else top_pad)   # centred in the strip
        for i, line in enumerate(lines):
            if i == 0:
                label_w = font.size(EVENTS_LABEL)[0]
                draw_text(surface, EVENTS_LABEL.rstrip(), x, y, YELLOW, font)
                if messages:
                    draw_colored_text(surface, fit_marked(messages[0], font, width - label_w), x + label_w, y, WHITE, font)
            else:
                draw_colored_text(surface, fit_marked(line, font, width), x, y, MUTED, font)
            y += step

    if button is not None:
        tag = pygame.Rect(rect.right - pad - tag_w, rect.y + top_pad, tag_w,
                          min(rect.h - top_pad - 4, tag_font.get_linesize() + 6))
        draw_panel(surface, tag, (62, 74, 76) if hovered else (45, 55, 57), 1)
        draw_text(surface, HISTORY_TAG, tag.x + 7, tag.y + (tag.h - tag_font.get_linesize()) // 2, YELLOW, tag_font)
        if button.focused and button.enabled:
            draw_frame(surface, rect, YELLOW)   # keyboard focus ring (the bar is the button)


def _spaced_paragraph(surface, text, x, y, width, color, font, limit, gap):
    """Wrap `text` to `width` and draw it with `gap` extra pixels between lines (layout_sizes.GAPS["convoy.info_detail"]). Returns the y below
    the last line. With surface None it only measures; when drawing, lines that would pass `limit` are not drawn."""
    step = font.get_linesize() + gap
    for line in wrap_pixels(text, font, width):
        if surface is not None:
            if y + font.get_linesize() > limit:
                break
            draw_text(surface, fit_text(line, font, width), x, y, color, font)
        y += step
    return y


def _info_flow(surface, game, x, y, width, limit, k, site_font, detail_font):
    """The sites of the current stop, from `y` down. Draws them when `surface` is given; with None it only measures.
    Returns the y below the last site, so the caller can tell whether it all fits above `limit`."""
    sites = game.current_sites()
    gap = max(1, tpx(line_gap("convoy.info_detail"), k))
    if not sites:
        y = _spaced_paragraph(surface, "Nothing to search here.", x, y, width, MUTED, site_font, limit, gap)
    else:
        for site in sites:
            if surface is not None and y + tpx(18, k) > limit:
                break
            if surface is not None:
                draw_text(surface, fit_text(SITES[site]["name"], site_font, width), x, y, GREEN, site_font)
            y = _spaced_paragraph(surface, SITES[site]["detail"], x, y + max(tpx(22, k), site_font.get_linesize() + 4), width,
                                  WHITE, detail_font, limit, gap) + tpx(8, k)
    return y


def draw_info_panel(surface, game, rect):
    """Wide layout only: the sites of the current stop (SCAVENGE lets you pick one). The site descriptions use the
    bigger font whenever the whole column still fits; otherwise they drop to the small font."""
    k = calculate_layout(*surface.get_size())["k"]
    head_font = element_font("convoy.info_heading")
    site_font = element_font("convoy.info_site")
    detail_font = element_font("convoy.info_detail")
    name_font_one = element_font("convoy.info_name")
    draw_panel(surface, rect, PANEL, 1)
    pad = tpx(12, k)
    x = rect.x + pad
    width = max(20, rect.w - pad * 2)
    limit = rect.bottom - pad
    y = rect.y + pad
    draw_text(surface, fit_text("CURRENT STOP", head_font, width), x, y, YELLOW, head_font)
    y += max(tpx(20, k), head_font.get_linesize() + 4)
    # The stop's name: on up to two lines in its element's font; a name that needs more is cut with "..." on the second line.
    name_font, name_lines = fit_paragraph(game.current_location, (name_font_one,), width, 2 * (name_font_one.get_linesize() + 2), line_gap=2)
    name_step = name_font.get_linesize() + 2
    name_top = y
    for line in name_lines:
        draw_text(surface, fit_text(line, name_font, width), x, y, WHITE, name_font)
        y += name_step
    y = name_top + max(tpx(34, k), len(name_lines) * name_step + tpx(6, k))
    _info_flow(surface, game, x, y, width, limit, k, site_font, detail_font)   # lines past the column's bottom are not drawn


ACTION_HEADERS = ("ACTIONS", "MANAGEMENT")   # the labels of the two groups of the action grid (rows when wide, columns when compact)
HEADER_COLOR = YELLOW                        # headers are plain coloured labels with an accent bar, not button-like tiles


def _draw_action_headers(surface, layout):
    """The group headers of the action grid (the rows of the wide layout, the columns of the compact one): a yellow accent bar and label on the panel itself, with no
    button frame or fill, so they are not mistaken for (disabled) buttons."""
    font = element_font("convoy.action_header")   # the element's own size: never picked by the header's width or height
    for label, row in zip(ACTION_HEADERS, layout["action_grid"]):
        rect = pygame.Rect(row[0])
        bar_h = max(8, min(rect.h, font.get_linesize() + 10))
        pygame.draw.rect(surface, HEADER_COLOR, (rect.x, rect.centery - bar_h // 2, 4, bar_h))
        draw_text(surface, label, rect.x + 14, rect.centery - font.get_linesize() // 2, HEADER_COLOR, font)


def draw_lower(surface, game, buttons, layout=None):
    if layout is None:
        layout = calculate_layout(*surface.get_size())

    panel = pygame.Rect(layout["sidebar"])   # the same rectangle as layout["actions"]
    draw_panel(surface, panel, PANEL, 1)
    _draw_action_headers(surface, layout)

    # Draw buttons in their calculated locations.
    for button in buttons:
        if button.label not in ("MENU", "HISTORY"):   # MENU is the HUD's; the HISTORY bar draws itself (draw_events)
            button.draw(surface)

    # Pass layout rectangles to drawing functions as needed.
    history_bar = next((b for b in buttons if b.label == "HISTORY"), None)
    draw_events(surface, game, pygame.Rect(layout["events"]), max_lines=2 if layout["mode"] == "compact" else None,
                button=history_bar, boxed=bool(layout.get("ultra")))
    draw_minimap(surface, game, pygame.Rect(layout["minimap"]))
    if layout.get("info"):
        draw_info_panel(surface, game, pygame.Rect(layout["info"]))

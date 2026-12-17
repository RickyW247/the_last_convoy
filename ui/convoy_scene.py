"""The backdrop of the convoy scene of THE LAST CONVOY: the animation clock, the scrolling background (sceneries), the
road animation (vehicle bounce and wheel dust) and the zombies behind the convoy. Nothing in here knows about the
vehicles' drawing, the event log or the panels: convoy_ui.py (the convoy screen) builds on it. Import the clock,
the background and the zombies from here, not from convoy_ui. Drawing only."""
import math
import os
import zlib
from functools import lru_cache

import pygame

from .common import scaled_image
from .pixel_art import ART_BLOCK, pixelate
from .wheels_ui import TRAILER_DUST, dust_points   # the wheel dust points of the vehicles that have wheels (ui/wheels_ui.py)
from .vehicle_rendering import rig_dust_points
from layout import SCENE_REF_H, ZOMBIE_SLOTS, ZOMBIE_Y_MAX, ZOMBIE_Y_MIN
from config import VEHICLE_BACKGROUND_RATIO, VEHICLE_MIN_SHARE
from theme import ACCESS
from textscale import text_scale


BACKGROUND_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets", "backgrounds", "convoy_background.png"
)


_BACKGROUND_IMAGES = {}   # scenery name -> its low-resolution picture (see BACKGROUNDS)

# Where the road's top edge is in convoy_background.png, as a fraction of its height (measured on the picture). The vehicles
# and zombies are placed relative to the scene, so the background is cropped to keep the road at this height.
BACKGROUND_ROAD_Y = 0.76


# The sceneries the convoy can drive through (map_data.scenery_for picks one per stop, Game.scenery() tells the screen).
#   "path":   the PNG in assets/backgrounds.
#   "block":  the art-pixel size the picture is shrunk to (pixel_art.pixelate); re-measure if the art is redrawn.
#   "loop":   "wrap" or "mirror" (see BACKGROUND_LOOP below).
#   "road_y": where the road's top edge is, as a fraction of the picture's height.
# convoy_background_desert.png is 2172 x 724 and its left and right edges do not match, so it loops as a mirror.
# convoy_background_city.png (the start) and convoy_background_coast.png (the last trip and the Pacific Coast) are also
# 2172 x 724 with the road's top edge at 0.76 of the height; their edges do not match either, so they loop as mirrors.
# The block sizes live in pixel_art.ART_BLOCK (one shared BACKGROUND_BLOCK); these are only the fallbacks.
DESERT_ART_BLOCK = ART_BLOCK["background"]
CITY_ART_BLOCK = ART_BLOCK["background"]
COAST_ART_BLOCK = ART_BLOCK["background"]
BACKGROUNDS = {
    "highway": {"path": BACKGROUND_PATH, "block": ART_BLOCK["background"], "loop": "wrap",
                "road_y": BACKGROUND_ROAD_Y},
    "desert": {"path": os.path.join(os.path.dirname(BACKGROUND_PATH), "convoy_background_desert.png"),
               "block": ART_BLOCK.get("background_desert", DESERT_ART_BLOCK), "loop": "wrap", "road_y": 0.76},
    "city": {"path": os.path.join(os.path.dirname(BACKGROUND_PATH), "convoy_background_city.png"),
             "block": ART_BLOCK.get("background_city", CITY_ART_BLOCK), "loop": "wrap", "road_y": 0.76},
    "coast": {"path": os.path.join(os.path.dirname(BACKGROUND_PATH), "convoy_background_coast.png"),
              "block": ART_BLOCK.get("background_coast", COAST_ART_BLOCK), "loop": "wrap", "road_y": 0.76},
}
DEFAULT_SCENERY = "highway"


def _scenery_info(scenery):
    return BACKGROUNDS.get(scenery) or BACKGROUNDS[DEFAULT_SCENERY]


def game_scenery(game):
    """The scenery name for `game`; a game without scenery() shows the highway. The title screen always shows the
    highway (convoy_background.png): the city belongs to the start of the run itself."""
    if getattr(game, "screen", None) == "title":
        return DEFAULT_SCENERY
    pick = getattr(game, "scenery", None)
    return pick() if callable(pick) else DEFAULT_SCENERY


def get_background_image(scenery=DEFAULT_SCENERY):
    """Load a scenery's background once and shrink it to its true low resolution (pixel_art.pixelate); it is drawn at a
    whole-number scale (draw_scene_background)."""
    info = _scenery_info(scenery)
    image = _BACKGROUND_IMAGES.get(info["path"])
    if image is None:
        image = pixelate(pygame.image.load(info["path"]).convert(), info["block"])
        _BACKGROUND_IMAGES[info["path"]] = image
    return image


# The background scrolls to the right, so the convoy (which faces west) looks like it is driving.
BACKGROUND_SCROLL_SPEED = 5.0   # art pixels per second; 0 switches the scrolling off. It moves in whole art pixels.
# How the picture repeats: "mirror" follows it with its own mirror image, so there is never a visible seam but the
# scenery repeats reversed; "wrap" repeats it as it is, which only looks right if the left and right edges of
# convoy_background.png match.
BACKGROUND_LOOP = "wrap"
# 1.0 = the least zoom that still covers the scene; raise it (1.1, 1.25 ...) to zoom IN, never below 1.0.
BACKGROUND_ZOOM = 1.0

SCENE_ASPECT = (10, 3)   # width : height of the convoy scene before it is widened (scene_rect)

_LOOP_STRIPS = {}   # picture path -> its loop strip


def _get_loop_strip(scenery=DEFAULT_SCENERY):
    """A scenery's low-resolution background, followed by its mirror image when its "loop" is "mirror"."""
    info = _scenery_info(scenery)
    strip = _LOOP_STRIPS.get(info["path"])
    if strip is None:
        low = get_background_image(scenery)
        if info["loop"] == "mirror":
            strip = pygame.Surface((low.get_width() * 2, low.get_height()))
            strip.blit(low, (0, 0))
            strip.blit(pygame.transform.flip(low, True, False), (low.get_width(), 0))
        else:
            strip = low
        _LOOP_STRIPS[info["path"]] = strip
    return strip


# The animation clock. The road animation (background scroll, vehicle bounce, dust) runs on this instead of
# pygame.time.get_ticks(), so main.py can stop it (pause menu, window out of focus) and it carries on from the same
# picture instead of jumping ahead by the time that passed.
_ANIM = {"stopped_at": None, "lost": 0, "speed": 1, "since": 0, "gained": 0}
# "speed": how many times faster the clock runs (SPACE held while travelling). "since": the real time of the last speed
# change, and "gained": the extra milliseconds the faster running has added so far, so a change never makes time jump.


def animation_time():
    """Milliseconds of animation time: like pygame.time.get_ticks(), but it stands still while paused and runs
    `speed` times faster while the road animation is sped up (set_animation_speed). With the REDUCE MOTION option on
    (theme.ACCESS["reduce_motion"]) it stands at 0: the background, zombies, wheels and weather everything draws from this
    clock stay on one still picture."""
    if ACCESS["reduce_motion"]:
        return 0
    now = pygame.time.get_ticks() if _ANIM["stopped_at"] is None else _ANIM["stopped_at"]
    return now - _ANIM["lost"] + _ANIM["gained"] + (now - _ANIM["since"]) * (_ANIM["speed"] - 1)


def set_animation_paused(paused):
    """Stop (True) or continue (False) the animation clock; calling it every frame with the same value is fine."""
    now = pygame.time.get_ticks()
    if paused and _ANIM["stopped_at"] is None:
        _ANIM["stopped_at"] = now
    elif not paused and _ANIM["stopped_at"] is not None:
        gap = now - _ANIM["stopped_at"]
        _ANIM["lost"] += gap
        _ANIM["since"] += gap   # the pause is not part of the speed-up either
        _ANIM["stopped_at"] = None


def set_animation_speed(speed):
    """Run the animation clock `speed` times faster (1 = normal): the background scroll, the vehicle bounce, the dust
    and the zombies. Calling it every frame with the same value is fine; time never jumps when the speed changes."""
    if speed == _ANIM["speed"]:
        return
    now = pygame.time.get_ticks() if _ANIM["stopped_at"] is None else _ANIM["stopped_at"]
    _ANIM["gained"] += (now - _ANIM["since"]) * (_ANIM["speed"] - 1)
    _ANIM["since"] = now
    _ANIM["speed"] = speed


def _background_scale(scene, scenery=DEFAULT_SCENERY):
    """How many times the low-resolution background picture is enlarged in `scene` (the single place this is worked out:
    _background_view draws with it and the vehicles are sized from it, so both always stay in proportion)."""
    low = get_background_image(scenery)
    # The scale follows the scene HEIGHT only (like the vehicles and zombies): the width counted is at most the 10:3 width
    # of that height. A widened scene (scene_rect) shows more of the looping strip instead of zooming the picture in.
    cover_w = min(scene.w, scene.h * SCENE_ASPECT[0] / SCENE_ASPECT[1])
    return max(cover_w / low.get_width(), scene.h / low.get_height()) * BACKGROUND_ZOOM


def background_picture_height(scene, scenery=DEFAULT_SCENERY):
    """Height in pixels of the whole background picture as it is drawn in `scene` (taller than the scene: it is cropped)."""
    return get_background_image(scenery).get_height() * _background_scale(pygame.Rect(scene), scenery)


def vehicle_target_height(scene, scenery=DEFAULT_SCENERY):
    """Height in pixels the TALLEST vehicle type should have in `scene`: VEHICLE_BACKGROUND_RATIO of the background
    picture's drawn height, so the vehicles keep their size against the cars, buildings and road in the picture at every
    window size and in every scenery."""
    target = VEHICLE_BACKGROUND_RATIO * background_picture_height(scene, scenery)
    if text_scale() > 1.0:
        # Large / Extra Large text makes the HUD and panels taller, so the scene gets shorter and the vehicles would shrink
        # with it. Then the tallest vehicle is never smaller than VEHICLE_MIN_SHARE of the scene height, but never bigger
        # than its normal size (the size it has in an undisturbed reference scene).
        reference = pygame.Rect(0, 0, round(SCENE_REF_H * SCENE_ASPECT[0] / SCENE_ASPECT[1]), SCENE_REF_H)
        normal = VEHICLE_BACKGROUND_RATIO * background_picture_height(reference, scenery)
        target = max(target, min(normal, VEHICLE_MIN_SHARE * scene.h))
    return target


def _background_view(scene, scroll=True, scenery=DEFAULT_SCENERY):
    """(enlarged loop strip, left edge of the window on it, scale) for `scene`: where the window looks onto the
    looping background right now. The background and the zombies both use this, so a zombie fixed to a spot of the strip
    moves exactly as the scenery does. The window slides left along the strip as the picture moves right; positions on
    the strip repeat every big.get_width() pixels."""
    low = get_background_image(scenery)
    strip = _get_loop_strip(scenery)
    scale = _background_scale(scene, scenery)
    size = (math.ceil(strip.get_width() * scale), math.ceil(strip.get_height() * scale))
    big = scaled_image(("background-loop", _scenery_info(scenery)["path"]), strip, size)
    if scroll and BACKGROUND_SCROLL_SPEED:
        shift = round(int(animation_time() / 1000 * BACKGROUND_SCROLL_SPEED) * scale)   # whole art pixels
    else:
        shift = 0
    left = ((big.get_width() - scene.w) // 2 - shift) % big.get_width()
    return big, left, scale


def draw_scene_background(surface, scene, scroll=True, scenery=DEFAULT_SCENERY):
    """The background filling `scene`: the low-resolution picture enlarged by the SMALLEST factor that still covers the
    scene (BACKGROUND_ZOOM = 1.0), cropped to the scene (the crop keeps the road at the same height). The factor is no
    longer rounded up to a whole number (that rounding could zoom in by almost 2x, making the cars in the picture bigger
    than the player's vehicles); the picture is resized with nearest-neighbour, so its pixels stay sharp but may differ
    by one screen pixel in size. It slides sideways and wraps around (see BACKGROUND_LOOP); with scroll=False, or a speed
    of 0, it stands still, centred."""
    big, left, _scale = _background_view(scene, scroll, scenery)
    top = round(_scenery_info(scenery)["road_y"] * (big.get_height() - scene.h))
    done = 0
    while done < scene.w:   # one or two pieces: the window may run past the end of the strip and continue at its start
        piece = min(scene.w - done, big.get_width() - left)
        surface.blit(big, (scene.x + done, scene.y), pygame.Rect(left, top, piece, scene.h))
        done += piece
        left = 0


# Road animation. Everything is a function of the clock (no stored state) and moves in whole art pixels.
BOUNCE_STEPS = (0, 1, 1, 0, 0, 0)   # the body's lift in art pixels, one entry per BOUNCE_MS: a small bump of the suspension
BOUNCE_MS = 110
DUST_PUFFS = 14       # puff slots behind each wheel; at any moment about (1 - DUST_GAP) of them are in the air
DUST_LIFE_MS = 1000   # average life of one puff; each puff lives 0.5x to 1.5x of this, and each vehicle has its own rhythm
DUST_GAP = 0.2        # share of the puffs that are skipped in a given round, so the dust comes in uneven bursts
DUST_COLORS = ((196, 177, 142), (176, 158, 126), (150, 134, 108))   # light, medium and dark dust, picked per puff
DUST_ALPHA = 200      # opacity of a fresh puff (0-255, varies a little per puff); it fades out as the puff ages
DUST_MAX_SIDE = 3     # the biggest a puff gets, in art pixels (most stay 1 or 2: fine dust)
# Vehicle size is no longer a fixed pixel height: it is config.VEHICLE_BACKGROUND_RATIO of the background picture's drawn
# height (vehicle_target_height), so it follows the background at every window size. Only Large / Extra Large text
# changes that, through config.VEHICLE_MIN_SHARE (see vehicle_target_height).


def vehicle_bounce(now, number):
    """The lift of vehicle `number` in art pixels at time `now` (ms); each vehicle bounces out of step with the others.
    0 with REDUCE MOTION (every vehicle sits level on the road)."""
    if ACCESS["reduce_motion"]:
        return 0
    return BOUNCE_STEPS[(now // BOUNCE_MS + number * 2) % len(BOUNCE_STEPS)]


def _rand(*keys):
    """A repeatable pseudo-random number in [0, 1) from integer keys (no state: the dust is a function of the clock)."""
    h = 2166136261
    for key in keys:
        h = ((h ^ (key & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    h ^= h >> 15
    h = (h * 2246822519) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 3266489917) & 0xFFFFFFFF
    h ^= h >> 16
    return h / 4294967296.0


@lru_cache(maxsize=256)
def _puff_surface(side, color, alpha):
    puff = pygame.Surface((side, side), pygame.SRCALPHA)
    puff.fill((*color, alpha))
    return puff


_DUST_SLOTS = {}   # (seed, wheels) -> per wheel, per puff slot: [life, start, cycle, round values, slot key]. Pure cache.


def _dust_round(slot, cycle):
    """Everything about one round (one kick-up) of a puff slot that does not depend on its age, or None when this round is
    skipped (DUST_GAP). The values only change when the slot starts a new cycle, so they are cached between frames."""
    if _rand(*slot, cycle, 3) < DUST_GAP:
        return None
    return (_rand(*slot, cycle, 9),                                   # opacity variation
            1 + int(_rand(*slot, cycle, 4) * DUST_MAX_SIDE),          # max_side
            _rand(*slot, cycle, 5),                                   # drift
            _rand(*slot, cycle, 6),                                   # sideways jitter
            _rand(*slot, cycle, 7),                                   # lift
            _rand(*slot, cycle, 8),                                   # extra lift
            DUST_COLORS[int(_rand(*slot, cycle, 10) * len(DUST_COLORS))])


def _dust_slots(seed, wheels):
    """The per-puff constants (life, start offset) of a vehicle's dust, built once per (seed, wheel count)."""
    key = (seed, wheels)
    slots = _DUST_SLOTS.get(key)
    if slots is None:
        if len(_DUST_SLOTS) > 2048:   # a long game with many vehicle numbers: start over rather than grow forever
            _DUST_SLOTS.clear()
        rate = 0.8 + 0.5 * _rand(seed, 0)   # this vehicle's rhythm: its dust lives shorter or longer than average
        slots = []
        for wheel in range(wheels):
            row = []
            for i in range(DUST_PUFFS):
                slot = (seed, wheel, i)
                life = DUST_LIFE_MS * rate * (0.5 + _rand(*slot, 1))
                row.append([life, _rand(*slot, 2) * life, None, None, slot])
            slots.append(row)
        _DUST_SLOTS[key] = slots
    return slots


def draw_dust(surface, now, number, left, baseline, size, pix, vehicle_type, fractions=None):
    """Dust kicked up behind the wheels of a left-facing vehicle: fine square puffs start on the road right behind each
    wheel (wheels.VEHICLE_DUST_POINTS), then drift back (right), rise, grow a little and fade.

    Every puff has its own life, start, drift speed, height, size, shade and opacity, drawn afresh each time it is kicked
    up, and each vehicle has its own rhythm, so neither the puffs nor the vehicles look alike. `left` is the sprite's left
    edge, `baseline` the road y its wheels rest on, `size` the sprite's size. `fractions` overrides the wheel points (a
    vehicle with a trailer has the trailer's wheels too, see _dust_fractions). No dust at all with REDUCE MOTION.

    Speed: the hash numbers that do not change from frame to frame (each puff's life and start, and everything about its
    current round) are cached (_dust_slots, _dust_round) and only recomputed when a puff starts a new round."""
    if ACCESS["reduce_motion"]:
        return
    width, height = size
    fractions = fractions or dust_points(vehicle_type)   # `vehicle_type` is the sprite's name: an upgraded vehicle has its own wheels
    reach = max(6 * pix, int(height * 0.8))   # how far back the dust travels
    seed = zlib.crc32(vehicle_type.encode()) ^ (number * 7919)
    slots = _dust_slots(seed, len(fractions))
    blit = surface.blit
    for wheel, fraction in enumerate(fractions):
        origin = left + int(width * fraction)
        for entry in slots[wheel]:
            life = entry[0]
            t = now + entry[1]   # each puff starts at its own point of its cycle
            cycle = int(t // life)
            if cycle != entry[2]:   # new randomness for every round of this puff
                entry[2] = cycle
                entry[3] = _dust_round(entry[4], cycle)
            rnd = entry[3]
            if rnd is None:
                continue
            age = (t % life) / life            # 0 = just kicked up, 1 = gone
            r9, max_side, r5, r6, r7, r8, color = rnd
            alpha = int(DUST_ALPHA * (1 - age) * (0.55 + 0.45 * r9)) // 16 * 16
            if alpha <= 0:
                continue
            side = min(max_side, 1 + int(age * max_side * 1.5)) * pix
            drift = int(age * reach * (0.4 + 0.9 * r5)) // pix * pix
            lift = int(age ** 0.6 * (1 + 5 * r7)) + int(r8 * 2)   # whole art pixels
            px = origin + (int(r6 * 5) - 2) * pix - side // 2 + drift
            py = baseline - side - lift * pix
            blit(_puff_surface(side, color, alpha), (px, py))


def _dust_fractions(vehicle, coarse):
    """The wheel dust points of a vehicle that tows a trailer (its own wheels and the trailer's, as fractions of the rig's
    width), or None for a vehicle without one (draw_dust then looks the points up by the sprite name)."""
    if not vehicle.trailer:
        return None
    look = vehicle.sprite_type
    return rig_dust_points(look, vehicle.trailer, dust_points(look), TRAILER_DUST[vehicle.trailer], coarse)


# Zombie sprite asset
_ZOMBIE_SPRITE = None


_ZOMBIE_SPRITE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets", "zombies", "zombie.png"
)


def _get_zombie_sprite():
    """Load and cache the transparent zombie PNG, shrunk to its true low resolution (pixel_art.pixelate)."""
    global _ZOMBIE_SPRITE

    if _ZOMBIE_SPRITE is None:
        if not os.path.isfile(_ZOMBIE_SPRITE_PATH):
            raise FileNotFoundError(
                f"Zombie sprite not found: {_ZOMBIE_SPRITE_PATH}"
            )

        _ZOMBIE_SPRITE = pixelate(pygame.image.load(_ZOMBIE_SPRITE_PATH).convert_alpha(), ART_BLOCK["zombie"])

    return _ZOMBIE_SPRITE


def _get_zombie_source():
    """The full-resolution zombie PNG, cached (the sprite of _get_zombie_sprite is this shrunk to ART_BLOCK["zombie"])."""
    global _ZOMBIE_SOURCE
    if _ZOMBIE_SOURCE is None:
        _get_zombie_sprite()   # raises the same FileNotFoundError when the file is missing
        _ZOMBIE_SOURCE = pygame.image.load(_ZOMBIE_SPRITE_PATH).convert_alpha()
    return _ZOMBIE_SOURCE


_ZOMBIE_SOURCE = None
ZOMBIE_MIN_SCALE = 0.25   # the smallest size factor: a zombie never shrinks to a speck in a tiny window


def zombie_scale(unit):
    """The size factor of every zombie in a scene of size `unit` (scene height / SCENE_REF_H): 1.0 is the zombie's low-resolution
    size (about 43 x 42 px, as on the 270 px reference scene). It follows the scene height continuously, like the
    background does. It used to be a whole number (1x until the scene was 1.5 times the reference height, then 2x), so
    zombies did not change with the window for long stretches: too big in small windows, too small in big ones."""
    return max(ZOMBIE_MIN_SCALE, unit)


@lru_cache(maxsize=32)
def _zombie_picture(size):
    """The zombie PNG shrunk smoothly to `size` (cached: the size only changes when the window does)."""
    return pygame.transform.smoothscale(_get_zombie_source(), size)


def draw_zombie(surface, x, y, s, scale=None):
    """Draw a pixel-art zombie facing left toward the convoy. `scale` is the scene's size factor (zombie_scale, may be
    fractional); without it the factor is the zombie's own depth size `s`. The picture is the original PNG shrunk
    smoothly to that size, so any factor gives a clean picture (a whole-number scale of the 43 x 42 sprite could only
    give 1x, 2x, 3x...)."""
    sprite = _get_zombie_sprite()   # only for the reference size: the PNG shrunk to its true low resolution
    factor = max(ZOMBIE_MIN_SCALE, s if scale is None else scale)
    size = (max(1, round(sprite.get_width() * factor)), max(1, round(sprite.get_height() * factor)))
    scaled = _zombie_picture(size)

    # Anchor the zombie's feet to the ground.
    rect = scaled.get_rect(
        midbottom=(int(x - 5 * s), int(y))
    )
    surface.blit(scaled, rect)


def _zombie_spot(i):
    """Where zombie number `i` stands: (position along the looping background strip, depth), both 0..1. The R2 sequence
    spreads the zombies evenly in both directions without clumping, and adding a zombie never moves the others."""
    return (0.5 + i * 0.7548776662) % 1.0, (0.5 + i * 0.5698402910) % 1.0


def draw_background_zombies(surface, game, scene, limit=None, scroll=True, scenery=None):
    """Draw the zombies behind the convoy, scattered along the whole looping background and scrolling past with it.

    They stand at fixed spots of the background strip (see _background_view), so they move at exactly the speed of the
    scenery; the window shows about as many of them as the horde danger asks for (game.zombie_count(), at most
    len(ZOMBIE_SLOTS)), because the strip is wider than the window and holds proportionally more. They stand on the
    ground between ZOMBIE_Y_MIN and ZOMBIE_Y_MAX of the scene's height (the same band as before), and nearer ones are
    lower, larger and drawn later."""
    scene = pygame.Rect(scene)
    count = min(game.zombie_count() if limit is None else limit, len(ZOMBIE_SLOTS))
    if count <= 0:
        return
    big, left, _scale = _background_view(scene, scroll, scenery or game_scenery(game))
    strip_w = big.get_width()
    unit = scene.h / SCENE_REF_H
    depth_range = ZOMBIE_Y_MAX - ZOMBIE_Y_MIN
    placed = min(4 * len(ZOMBIE_SLOTS), max(count, round(count * strip_w / scene.w)))   # on the whole strip
    margin = int(70 * unit)   # a zombie whose feet are just outside the scene can still show its body
    spots = []
    for i in range(placed):
        u, depth = _zombie_spot(i)
        x = (u * strip_w - left) % strip_w   # where it is in the scene now (the strip repeats every strip_w)
        shown = x
        while shown > -margin:               # back to the leftmost repeat of the strip
            shown -= strip_w
        while shown <= scene.w + margin:     # every repeat the scene can show (a widened scene is wider than one strip)
            if shown >= -margin:
                spots.append((depth, scene.x + shown))
            shown += strip_w
    old_clip = surface.get_clip()
    surface.set_clip(scene.clip(old_clip))   # zombies walking in and out are cut off at the scene's edges
    zscale = zombie_scale(unit)   # the same for every zombie of this scene
    for depth, x in sorted(spots):   # far ones first, so nearer ones cover them
        y = scene.y + (ZOMBIE_Y_MIN + depth * depth_range) * scene.h
        draw_zombie(surface, x, y, (0.8 + 0.4 * depth) * unit, zscale)
    surface.set_clip(old_clip)

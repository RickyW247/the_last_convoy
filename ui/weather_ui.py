"""Weather effects on the convoy scene of THE LAST CONVOY. Drawing only (the rules are game/weather.py).

Like the dust, everything is a function of the animation clock `now` (no stored state), so it stops with the pause menu and
speeds up with SPACE, and everything is built from square pixel-style rectangles and short lines.

Three layers, so the vehicle labels stay readable:
  draw_weather_back(...)   after the background and zombies, before the vehicles: the darkening / colour tint and heat shimmer.
  draw_weather_fog(...)    after the vehicle pictures but before their name labels and health bars: the fog drifts over the
                           vehicles and the labels and bars stay clear on top of it (ui/convoy.draw_convoy_vehicles `between`).
  draw_weather_front(...)  after the vehicles and their labels: rain, snow, blowing sand, splashes and the Storm's lightning.
High-contrast mode halves the tints and has no lightning. With REDUCE MOTION (theme.ACCESS) the callers pass the frozen
animation clock (ui/convoy.animation_time is 0), so the rain, snow, sand, fog and heat stand still as one picture, and
there is no lightning. The weather's name and speed are also written on the screen
(ui/convoy.draw_scene, ui/travel_banner.py), so colour is never the only signal.
"""
import math
from functools import lru_cache

import pygame

from config import WEATHER_LIGHTNING
from layout import SCENE_REF_H   # the scene height one UI "pixel" is measured against (270 px on the title scene; the same value convoy.py uses)
from theme import ACCESS

# What each weather looks like. tint: (r, g, b, alpha) over the scenery. rain / snow / sand: how many streaks / flakes /
# grains per 1000 px of scene area. slant: how far rain or snow drifts sideways per unit of fall. wind: sand or snow speed
# across the scene in scene widths per second. fog: layers of drifting fog. heat: shimmer bands. lightning: Storm flashes.
EFFECTS = {
    "Clear": {},
    "Cloudy": {"tint": (70, 78, 90, 38)},
    "Rain": {"tint": (40, 52, 70, 62), "rain": 0.30, "slant": 0.15},
    "Heavy Rain": {"tint": (30, 40, 58, 95), "rain": 0.65, "slant": 0.25},
    "Fog": {"tint": (190, 196, 200, 55), "fog": 3},
    "Snow": {"tint": (200, 215, 235, 30), "snow": 0.22, "slant": 0.0, "wind": 0.02},
    "Storm": {"tint": (20, 26, 42, 120), "rain": 0.90, "slant": 0.45, "lightning": True},
    "Blizzard": {"tint": (215, 225, 240, 80), "snow": 0.70, "wind": 0.40, "fog": 1},
    "Sandstorm": {"tint": (176, 132, 70, 125), "sand": 0.50, "wind": 0.90},
    "Heatwave": {"tint": (232, 150, 60, 36), "heat": True},
}

RAIN_COLORS = ((150, 172, 200), (176, 196, 220), (126, 148, 178))
SAND_COLORS = ((214, 178, 118), (190, 150, 92), (232, 204, 150))
SPLASH_COLOR = (196, 212, 232)
SNOW_COLOR = (240, 245, 250)
FOG_COLOR = (214, 219, 222)
LIGHTNING_PERIOD_MS = 6000   # one possible flash per slot of this length ...
LIGHTNING_SPREAD_MS = 4500   # ... starting somewhere in its first part, so two flashes are always at least 1.5 s apart


def _rand(*keys):
    """A repeatable pseudo-random number in [0, 1) from integer keys (the same hash ui/convoy._rand uses; copied here
    because convoy.py imports this module)."""
    h = 2166136261
    for key in keys:
        h = ((h ^ (int(key) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    h ^= h >> 15
    h = (h * 2246822519) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 3266489917) & 0xFFFFFFFF
    h ^= h >> 16
    return h / 4294967296.0


@lru_cache(maxsize=32)
def _fill_surface(size, color):
    """A translucent single-colour layer (cached per size and colour)."""
    layer = pygame.Surface(size, pygame.SRCALPHA)
    layer.fill(color)
    return layer


@lru_cache(maxsize=32)
def _fog_blob(width, height, alpha):
    """A soft-edged (stepped) fog patch: three stacked bars, the middle one the widest."""
    blob = pygame.Surface((width, height), pygame.SRCALPHA)
    row = max(1, height // 3)
    for i, share in enumerate((0.6, 1.0, 0.7)):
        w = int(width * share)
        pygame.draw.rect(blob, (*FOG_COLOR, alpha), ((width - w) // 2, i * row, w, row))
    return blob


def _pix(scene):
    return max(1, round(scene.h / SCENE_REF_H))


def _count(scene, density):
    return int(scene.w * scene.h / 1000 * density)


def draw_weather_back(surface, weather, scene, now):
    """The weather layers that go behind the vehicles: tint and heat shimmer (the fog is draw_weather_fog). Does nothing for
    Clear / unknown."""
    spec = EFFECTS.get(weather)
    if not spec:
        return
    scene = pygame.Rect(scene)
    old_clip = surface.get_clip()
    surface.set_clip(scene.clip(old_clip))
    pix, t = _pix(scene), now / 1000.0

    tint = spec.get("tint")
    if tint:
        alpha = tint[3] // 2 if ACCESS["high_contrast"] else tint[3]   # high contrast: less dimming
        surface.blit(_fill_surface(scene.size, (*tint[:3], alpha)), scene.topleft)

    if spec.get("heat"):   # pale bands near the horizon that wobble up and down
        segments = 6
        seg_w = scene.w // segments + 1
        band = _fill_surface((seg_w, 2 * pix), (255, 236, 190, 26))
        for k in range(4):
            for s in range(segments):
                wobble = round(math.sin(t * 1.7 + s * 1.3 + k * 2.1) * 2 * pix)
                surface.blit(band, (scene.x + s * (scene.w // segments), scene.y + int(scene.h * (0.58 + 0.06 * k)) + wobble))
    surface.set_clip(old_clip)


def draw_weather_fog(surface, weather, scene, now):
    """The fog: patches drifting right over the vehicles (drawn after their pictures and before their name labels and health
    bars, so those stay readable on top of it). Does nothing for weather without fog."""
    spec = EFFECTS.get(weather)
    if not spec or not spec.get("fog"):
        return
    scene = pygame.Rect(scene)
    old_clip = surface.get_clip()
    surface.set_clip(scene.clip(old_clip))
    pix, t = _pix(scene), now / 1000.0
    for layer in range(spec.get("fog", 0)):   # patches of fog drifting right, each layer at its own height and speed
        bw, bh = int(scene.w * 0.5), max(6, int(scene.h * 0.26))
        blob = _fog_blob(bw, bh, 46 if ACCESS["high_contrast"] else 80)
        y = scene.y + int(scene.h * (0.42 + 0.14 * layer))
        speed = (7 + 5 * layer) * pix
        for b in range(2):
            span = scene.w + bw
            x = (t * speed + layer * scene.w * 0.37 + b * span * 0.5) % span - bw
            surface.blit(blob, (scene.x + int(x), y))
    surface.set_clip(old_clip)


# The hash numbers below depend only on the particle's index (and the splash's round), never on the clock, so they are built
# once per particle count and reused every frame (a fullscreen Storm used to do about 3000 hash calls per frame). The look is
# unchanged: the drawing code uses exactly the same numbers and formulas as before.
@lru_cache(maxsize=4)
def _rain_table(count):
    """Per drop: (speed factor, start y in [0, 1), x in [0, 1), colour)."""
    return tuple((0.75 + 0.5 * _rand(i, 3), _rand(i, 2), _rand(i, 1), RAIN_COLORS[i % 3]) for i in range(count))


@lru_cache(maxsize=4)
def _splash_phases(count):
    return tuple(_rand(j, 11) for j in range(count))


@lru_cache(maxsize=3)
def _splash_round(count, cycle):
    """The splashes of one round (a cycle of 320 ms) that show: {index: (x in [0, 1), y in [0, 1))}."""
    return {j: (_rand(j, cycle, 13), _rand(j, cycle, 14)) for j in range(count) if _rand(j, cycle, 12) >= 0.45}


def _draw_rain(surface, scene, t, spec, pix):
    count = _count(scene, spec["rain"])
    length = max(4, scene.h // 20)
    span = scene.h + length
    fall = scene.h * 1.7   # px per second
    slant = spec.get("slant", 0.0)
    width = max(1, pix)
    sx, sy, sw = scene.x, scene.y, scene.w
    line = pygame.draw.line
    for speed, y0, x0, colour in _rain_table(count):
        y = ((y0 * span) + fall * speed * t) % span - length
        x = (x0 * sw + slant * y) % sw
        line(surface, colour, (sx + x - slant * length, sy + y - length), (sx + x, sy + y), width)
    life = 320   # splashes where drops hit the road: a short-lived flat puff
    phases = _splash_phases(count // 5)
    now_ms = t * 1000
    rounds = {}
    height = max(1, pix)
    for j, phase in enumerate(phases):
        shifted = now_ms + phase * life
        cyc = int(shifted // life)
        table = rounds.get(cyc)
        if table is None:
            table = rounds[cyc] = _splash_round(count // 5, cyc)
        hit = table.get(j)
        if hit is None:
            continue
        grow = (shifted % life) / life
        w = max(2, int((2 + 3 * grow) * pix))
        x = sx + hit[0] * (sw - w)
        y = sy + scene.h * (0.80 + 0.17 * hit[1])
        pygame.draw.rect(surface, SPLASH_COLOR, (int(x), int(y), w, height))


@lru_cache(maxsize=4)
def _snow_table(count):
    """Per flake: (r, start y in [0, 1), x in [0, 1), sway phase)."""
    return tuple((_rand(i, 4), _rand(i, 2), _rand(i, 1), _rand(i, 5) * 6.2832) for i in range(count))


def _draw_snow(surface, scene, t, spec, pix):
    count = _count(scene, spec["snow"])
    wind = spec.get("wind", 0.0) * scene.w   # px per second sideways
    drive = 3.0 if wind > scene.w * 0.1 else 1.0   # a blizzard drives the flakes
    sx, sy, sw, sh = scene.x, scene.y, scene.w, scene.h
    rect = pygame.draw.rect
    for r, y0, x0, phase in _snow_table(count):
        size = (1 + int(r * 2.5)) * pix
        span = sh + size
        fall = sh * (0.12 + 0.20 * r) * drive
        y = (y0 * span + fall * t) % span - size
        sway = math.sin(t * (0.8 + r) + phase) * 6 * pix
        x = (x0 * sw + sway + wind * (0.5 + r) * t) % sw
        rect(surface, SNOW_COLOR, (sx + int(x), sy + int(y), size, size))


@lru_cache(maxsize=4)
def _sand_table(count):
    """Per grain: (r, x in [0, 1), y in [0, 1) already raised to 0.7, colour)."""
    return tuple((_rand(i, 4), _rand(i, 1), _rand(i, 2) ** 0.7, SAND_COLORS[i % 3]) for i in range(count))


def _draw_sand(surface, scene, t, spec, pix):
    count = _count(scene, spec["sand"])
    wind = spec.get("wind", 0.9) * scene.w
    width = max(1, pix)
    sx, sy, sw, sh = scene.x, scene.y, scene.w, scene.h
    line = pygame.draw.line
    for r, x0, yr, colour in _sand_table(count):
        length = int((3 + 12 * r) * pix)
        x = (x0 * sw + wind * (0.6 + 0.8 * r) * t) % sw
        y = sh * (0.12 + 0.86 * yr)
        line(surface, colour, (sx + x - length, sy + y), (sx + x, sy + y), width)


def _lightning_alpha(now):
    """Opacity (0-255) of the lightning flash at animation time `now` (ms): 0 most of the time. At most one flash of two
    quick pulses per slot, and slots are spaced so two flashes are never closer than 1.5 s."""
    slot, into = divmod(int(now), LIGHTNING_PERIOD_MS)
    if _rand(slot, 77) >= 0.75:
        return 0
    since = into - int(_rand(slot, 78) * LIGHTNING_SPREAD_MS)
    if 0 <= since < 70:
        return 110
    if 120 <= since < 190:
        return 75
    return 0


def draw_weather_front(surface, weather, scene, now):
    """The weather layers that go in front of the vehicles: rain, snow, blowing sand and the Storm's lightning."""
    spec = EFFECTS.get(weather)
    if not spec:
        return
    scene = pygame.Rect(scene)
    old_clip = surface.get_clip()
    surface.set_clip(scene.clip(old_clip))
    pix, t = _pix(scene), now / 1000.0
    if "rain" in spec:
        _draw_rain(surface, scene, t, spec, pix)
    if "snow" in spec:
        _draw_snow(surface, scene, t, spec, pix)
    if "sand" in spec:
        _draw_sand(surface, scene, t, spec, pix)
    if spec.get("lightning") and WEATHER_LIGHTNING and not ACCESS["high_contrast"] and not ACCESS["reduce_motion"]:
        alpha = _lightning_alpha(now)
        if alpha:
            surface.blit(_fill_surface(scene.size, (235, 240, 255, alpha)), scene.topleft)
    surface.set_clip(old_clip)

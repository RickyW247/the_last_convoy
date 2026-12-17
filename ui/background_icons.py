"""Loads and scales the player-background icons (assets/icons/<background>_icon.png, 512 x 512 PNG), e.g. military_icon.png.
Like vehicle_rendering.py it loads assets and does not draw. Nothing is loaded at import time, so headless tests are fine."""
from collections import OrderedDict
from pathlib import Path

import pygame
import os

ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"

_MAX_SCALED = 8   # a few sizes per background (details box + HUD button); old sizes from window resizing fall out

_sources = {}   # background name -> full-size Surface, or None when the file is missing / unreadable
_scaled = OrderedDict()   # (background name, side) -> scaled Surface, least recently used first; capped at _MAX_SCALED


def icon_path(background):
    return ICON_DIR / f"{background.lower()}_icon.png"


def _source(background):
    if background not in _sources:
        try:
            image = pygame.image.load(str(icon_path(background)))
            _sources[background] = image.convert_alpha() if pygame.display.get_surface() else image
        except (pygame.error, FileNotFoundError, OSError):
            _sources[background] = None
    return _sources[background]


def get_icon(background, side):
    """The background's icon scaled to side x side pixels (smooth, the art is far larger than it is drawn), or None.
    The returned surface is cached and shared: callers must not draw onto it or modify it in place."""
    src = _source(background)
    if src is None or side < 1:
        return None
    key = (background, side)
    icon = _scaled.get(key)
    if icon is None:
        icon = pygame.transform.smoothscale(src, (side, side))
        _scaled[key] = icon
        while len(_scaled) > _MAX_SCALED:
            _scaled.popitem(last=False)   # drop the least recently used size
    else:
        _scaled.move_to_end(key)
    return icon

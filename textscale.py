"""The text-size setting and the one rule that ties fonts and layout rows together (no pygame).

k = text_k() says how much bigger than the default text the current text-size setting makes text: 1.0 with the Normal
setting, less with Small, more with Large and Extra large. THE WINDOW SIZE DOES NOT CHANGE IT: a window of any size draws
text at the size the setting gives, and only the setting changes the font. (text_k still takes the window's width and height, so no caller has to change, but they are ignored.) Fonts are chosen
with widgets.element_font (sizes in layout_sizes.py) and every layout row that holds text is multiplied by the same k
(layout/*.py, via tpx), so larger text always has the room it needs and nothing spills out of its box.

The setting has four levels (TEXT_LEVELS). A window too small for the text does not shrink the font: the layouts give the
text its room first and cut or wrap the words (never the font) when a box is too narrow. Changing the level calls the
registered listeners; the layout caches register theirs (layout.geometry_layout.layout_cache) and clear themselves.

PIXEL FONT (assets/fonts/pixel.ttf, Press Start 2P). The layout always works with the same logical sizes (TEXT_PX), whatever
the font, so rows, k and the text-size setting behave exactly as they were designed. Only the font that DRAWS a logical size
changes. Press Start 2P is drawn from an 8 px grid and, without smoothing, is clean only at whole multiples of 8 (8, 16, 24,
32, 40 ...: checked glyph by glyph), so pixel_font_px() turns each logical size into one of those:
    logical 13 / 15      -> 8 px   (the small and tiny text)
    logical 17 .. 26     -> 16 px  (body text, buttons, list rows)
    logical 27 .. 33     -> 24 px  (headings)
    logical 34 .. 43     -> 32 px
    logical 44 and up    -> 40 px
The font is also 1 em wide per character (a system monospace font is about 0.55 em), so text at 16 px is about twice as
wide as the layouts were made for. Text never falls back to a smaller font to fit: a line that is too long is cut with "...". LADDER_BASE (17 with this
font) is the logical size of body text, which body_px / text_k use.
"""
import os

PIXEL_TEXT = True   # theme.ANTIALIAS = not PIXEL_TEXT. False: smooth text and the old sizes, whatever fonts exist
PIXEL_FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts", "pixel.ttf")
USE_PIXEL_FONT = PIXEL_TEXT and os.path.isfile(PIXEL_FONT_PATH)

# (smallest logical size, clean pixel-font size): the last row whose first number is <= the logical size is used.
PIXEL_SIZE_STEPS = ((0, 8), (17, 16), (27, 24), (34, 32), (44, 40))
TEXT_PX = (13, 15, 17, 19, 23, 26, 30, 36)    # the logical pixel sizes of the cached fonts (theme.TEXT_SIZES), smallest first
TEXT_LEVELS = (("Small", 0.87), ("Normal", 1.0), ("Large", 1.25), ("Extra large", 1.5))   # (name, scale)
BASE_PX = 15                                  # the body text size of the default window with the Normal setting
LADDER_BASE = 17 if USE_PIXEL_FONT else BASE_PX   # the logical size of body text (17: it draws at 16 px)

# THE SETTING MOVES EVERY TEXT ROLE BY WHOLE PIXEL-FONT STEPS (pixel font only). A role (a logical size, see TEXT_PX) has a
# clean size at the Normal setting (pixel_font_px). Small moves every role one step down the PIXEL_SIZES, Large one step up and
# Extra large two steps up (nothing goes below 8 or above 40): at Normal body text and buttons are 16 px, headings 24 px,
# the small text 8 px; at Small 8 / 16 / 8; at Large 24 / 32 / 16; at Extra large 32 / 40 / 24. font_px(logical) is that size.
PIXEL_SIZES = (8, 16, 24, 32, 40)
LEVEL_STEPS = {"Small": -1, "Normal": 0, "Large": 1, "Extra large": 2}

AUTO = "Auto"   # a text-size SETTING (not a level): the level follows the window size, see update_auto()
# AUTO: s = min(window width / reference width, window height / reference height), the reference being the default window
# (set_auto_reference). The level is the last one whose lower bound s reaches. HYSTERESIS keeps a window dragged along a
# boundary from flickering between two levels: the level only changes once s is that far past the boundary.
AUTO_BOUNDS = (("Small", 0.0), ("Normal", 0.9), ("Large", 1.60), ("Extra large", 1.85))
AUTO_HYSTERESIS = 0.05

_state = {"level": "Normal", "auto": True, "ref": (1280, 720), "size": None}   # Auto is the default setting (until a saved level or a choice turns it off)
_listeners = []


def pixel_font_px(size):
    """The clean pixel-font size (8, 16, 24 ...) that draws text of `size` logical px (see PIXEL_SIZE_STEPS)."""
    best = PIXEL_SIZE_STEPS[0][1]
    for smallest, px in PIXEL_SIZE_STEPS:
        if size >= smallest:
            best = px
    return best


def shift_px(px):
    """A clean pixel size (8, 16, 24, 32 or 40, as at the Normal setting) moved by the current setting's steps (Small -1,
    Large +1, Extra large +2), kept between 8 and 40. layout_sizes.py gives every text element its size through this."""
    index = PIXEL_SIZES.index(px) + LEVEL_STEPS[_state["level"]]
    return PIXEL_SIZES[max(0, min(len(PIXEL_SIZES) - 1, index))]


def font_px(logical):
    """The clean pixel-font size that draws a text role of `logical` size with the CURRENT setting: its Normal size moved
    by the setting's steps (Small -1, Normal 0, Large +1, Extra large +2), kept between 8 and 40. Pixel font only."""
    return shift_px(pixel_font_px(logical))


def body_px():
    """The size of body text and button labels with the current setting (16 at Normal)."""
    return font_px(LADDER_BASE) if USE_PIXEL_FONT else int(round(BASE_PX * text_k()))


def heading_px():
    """The size of headings with the current setting (24 at Normal)."""
    return font_px(27) if USE_PIXEL_FONT else int(round(27 * text_k()))


def on_change(callback):
    """Call `callback()` whenever the text-size level changes (used to clear caches that depend on it)."""
    _listeners.append(callback)


def text_level():
    """The name of the level in use now ("Small", "Normal", "Large" or "Extra large"). With the Auto setting this is the level
    the window size gives at the moment, so everything that draws text keeps working on a real level."""
    return _state["level"]


def is_auto():
    """True when the text size follows the window size (the Auto setting)."""
    return _state["auto"]


def text_setting():
    """The name of the SETTING the player chose: "Auto", or the same as text_level(). Use it for the button's label and
    for saving; use text_level() for the level actually drawn."""
    return AUTO if _state["auto"] else _state["level"]


def set_auto_reference(width, height):
    """The window size (the game's default window) that counts as the Normal level for Auto."""
    _state["ref"] = (max(1, int(width)), max(1, int(height)))


def auto_level_for(width, height, current=None):
    """The level the Auto setting gives a window of this size. `current` (a level name) makes the boundary sticky: the level
    only moves to a neighbour once the window is AUTO_HYSTERESIS past the boundary."""
    ref_w, ref_h = _state["ref"]
    s = min(width / ref_w, height / ref_h)
    names = [name for name, _low in AUTO_BOUNDS]
    index = 0
    for i, (_name, low) in enumerate(AUTO_BOUNDS):
        if s >= low:
            index = i
    if current in names:
        now = names.index(current)
        if index > now and s < AUTO_BOUNDS[now + 1][1] + AUTO_HYSTERESIS:
            index = now
        elif index < now and s >= AUTO_BOUNDS[now][1] - AUTO_HYSTERESIS:
            index = now
    return names[index]


def update_auto(width, height):
    """Call once per frame with the window size (main.py does). Remembers the size, and while the Auto setting is on moves the
    level to the one that size gives. Changing the level calls the listeners, like any other change. Returns True if the
    level changed."""
    _state["size"] = (width, height)
    if not _state["auto"]:
        return False
    return _set_level(auto_level_for(width, height, _state["level"]))


def text_scale():
    return dict(TEXT_LEVELS)[_state["level"]]


def _set_level(name):
    """Make `name` the level in use and tell the listeners. Returns True if it changed."""
    if name not in dict(TEXT_LEVELS) or name == _state["level"]:
        return False
    _state["level"] = name
    for callback in _listeners:
        callback()
    return True


def set_text_level(name):
    """Choose a setting by name: a level ("Small" ... "Extra large"), which switches Auto off, or AUTO, which switches it on
    (the level then follows the window size, starting right away if the window size is known). Returns True if anything
    changed (the setting or the level in use)."""
    if name == AUTO:
        was_auto = _state["auto"]
        _state["auto"] = True
        moved = update_auto(*_state["size"]) if _state["size"] else False
        return moved or not was_auto
    if name not in dict(TEXT_LEVELS):
        return False
    was_auto = _state["auto"]
    _state["auto"] = False
    return _set_level(name) or was_auto


def cycle_text_level(step=1):
    """The next (+1) or previous (-1) setting: Small, Normal, Large, Extra large, Auto, then round again. Returns the new
    setting's name (text_setting(): it can be "Auto")."""
    names = [name for name, _scale in TEXT_LEVELS] + [AUTO]
    set_text_level(names[(names.index(text_setting()) + step) % len(names)])
    return text_setting()


def _snap(target):
    """The largest TEXT_PX size that is at most `target` (the smallest size if none is)."""
    best = TEXT_PX[0]
    for px in TEXT_PX:
        if px <= target:
            best = px
    return best


def text_k(width=None, height=None):
    """How much the text rows grow with the text-size setting: the body text size the setting gives, divided by its
    Normal size (16 with the pixel font: 0.5 / 1 / 1.5 / 2 for Small / Normal / Large / Extra large). 1.0 with Normal. It
    depends on the setting only: `width` and `height` (the window) are accepted so that existing callers keep working, and
    are ignored."""
    if USE_PIXEL_FONT:
        return font_px(LADDER_BASE) / pixel_font_px(LADDER_BASE)
    return _snap(BASE_PX * text_scale()) / BASE_PX


def tpx(value, k):
    """`value` pixels (a row or button size made for the default text) scaled by k, at least 1."""
    return max(1, int(round(value * k)))

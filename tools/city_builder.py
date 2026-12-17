"""City builder: a development tool for designing the city blocks of the SCAVENGE minimap by hand.

Run it from the project folder:    python tools/city_builder.py        (put this file in tools/, next to map_viewer.py)

It changes nothing in the game. It draws with the real code (ui/site_map.py: the road grid look, fillers, lakes, the base and mountain
scenery,
and every sprite in ui/site_sprites/ through _site_look), so a block looks exactly as it does in the popup. Blocks start at 100x70 with
10 px roads, the size the sprites are drawn for, and can be made bigger or smaller (+ / -).

  Left click                 place the selected palette item on the block under the pointer (drag to paint water / erase)
  Right click                erase the block under the pointer (a 2-block site is erased whole)
  Palette (left column)      pick a category (click a tab, or keys 1-8), then click an item in it; the wheel scrolls a long list.  Sites with SITE_SPAN 2 take two blocks, "row" sites a whole row
  Bridge (palette or B)      click the road between two water blocks to put a bridge there, click it again (or right click) to remove it
  F  (or click Fallback row) show every site as its plain fallback block (residential / commercial / industrial / field) instead of its sprite
  T  (or click Theme row)    background: normal / military base / mountain pass (the Mountain Pass [row] site is the road across the map)
  R                          turn a 2-block site: side by side / one above the other
  Left / Right, Up / Down    fewer / more columns, fewer / more rows
  + and -  (or ] and [)      bigger / smaller blocks (50% to 300%, the 100:70 shape is kept; Shift = steps of 50%)
  0                          back to the normal block size (100%)
  Ctrl+S / Ctrl+O            save / load the layout (tools/city_layouts/city.json)
  E                          export: a PNG of the map and a text file with the sites in number order, next to the JSON
  N                          clear everything
  Q or Esc                   quit

Blocks without an item are filled like the game's filler blocks (parks at the edge, lots with buildings), the same every time.
Sites are numbered in the order they were placed (that is the order of the sites list of a stop).
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the project folder (this file lives in tools/)

import pygame

if sys.platform == "win32":
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
pygame.init()
_desktop = pygame.display.get_desktop_sizes()[0]
START_SIZE = (max(800, min(1700, int(_desktop[0] * 0.85))), max(520, min(1000, int(_desktop[1] * 0.85))))
SCREEN = pygame.display.set_mode(START_SIZE, pygame.RESIZABLE)
pygame.display.set_caption("City builder")

from data.map_data import SITES, SITE_FALLBACK, SITE_SPAN, SITE_STYLE   # noqa: E402  (after the window exists, as the game does)
from theme import BG, DARK, MUTED, PANEL, PANEL_LIGHT, ROAD, ROAD_LINE, WHITE, YELLOW, BLUE   # noqa: E402
from ui.site_map import (_base_filler, _bridge_deck_rect, _draw_bridge_deck, _draw_fence, _draw_lake, _filler, _forest, _pass_after, _pass_before,   # noqa: E402
                         _ACCENT, _marina_water_sides, _site_block, _site_look, _zone)
from widgets import element_font, text_surface           # noqa: E402

BASE_BW, BASE_BH, ROAD_W = 100, 70, 10   # the block size the sprites are drawn for, and the road between blocks
MIN_SIZE, MAX_SIZE, SIZE_STEP = 50, 300, 10   # the block size in percent of 100x70, and the step of + / -
SIDEBAR_W = 250
SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "city_layouts")
MAX_COLS, MAX_ROWS = 12, 8
THEMES = ("normal", "military", "mountain")
THEME_NAMES = {"normal": "Normal", "military": "Military base", "mountain": "Mountain pass"}
BASE_KINDS = ["helipad", "barracks", "tanks", "tents", "parade", "hangar"]   # the military base's filler blocks, as in the game


class State:
    def __init__(self):
        self.cols, self.rows = 6, 4
        self.size = 100        # the block size in percent of 100x70
        self.items = []        # {"site": key, "cells": [(c, r), ...]}, in the order placed
        self.water = set()     # cells of the lake / river
        self.bridges = set()   # ("v", c, r): the road between water blocks (c, r) and (c+1, r); ("h", c, r): between (c, r) and (c, r+1)
        self.theme = "normal"
        self.fallback = False   # draw the sites as their plain fallback blocks (a view option: not saved)
        self.tool = ("site", "fuel")
        self.vertical = False  # a 2-block site goes below its anchor instead of to its right
        self.message = ""
        self.version = 0       # goes up on every change, so the picture is rebuilt only then
        self.palette_scroll = 0
        self.category = 0      # the palette tab that is open

    @property
    def bw(self):
        return round(BASE_BW * self.size / 100)

    @property
    def bh(self):
        return round(BASE_BH * self.size / 100)

    def cell_rect(self, c, r):
        return pygame.Rect(ROAD_W + c * (self.bw + ROAD_W), ROAD_W + r * (self.bh + ROAD_W), self.bw, self.bh)

    def map_size(self):
        return self.cols * (self.bw + ROAD_W) + ROAD_W, self.rows * (self.bh + ROAD_W) + ROAD_W

    def cell_at(self, pos):
        """The (c, r) whose block (or half of the road round it) contains the map-space point, or None."""
        x, y = pos
        c, r = (x - ROAD_W // 2) // (self.bw + ROAD_W), (y - ROAD_W // 2) // (self.bh + ROAD_W)
        return (c, r) if 0 <= c < self.cols and 0 <= r < self.rows else None

    def set_size(self, percent):
        self.size = max(MIN_SIZE, min(MAX_SIZE, percent))
        self.message = f"Block size {self.size}% ({self.bw} x {self.bh} px)"
        self.touch()

    def touch(self):
        wet = self.wet()
        self.bridges = {b for b in self.bridges if self._bridge_ok(b, wet)}   # a bridge needs water on both sides
        self.version += 1

    def wet(self):
        """Every block that is water: the painted water, and the marinas that lie on water (on the river or next to another marina,
        see _marina_water_sides), which are flooded with it, so a bridge can cross from one to the next."""
        marinas = {i: item["cells"] for i, item in enumerate(self.items) if SITE_STYLE.get(item["site"], ("", ""))[1] == "marina"}
        sides = _marina_water_sides(marinas, self.water)
        return set(self.water) | {cell for i in sides for cell in self.items[i]["cells"]}

    def _bridge_ok(self, key, wet=None):
        d, c, r = key
        wet = self.wet() if wet is None else wet
        return (c, r) in wet and ((c + 1, r) if d == "v" else (c, r + 1)) in wet

    def bridge_deck(self, key):
        """The deck of a bridge: the road between two water blocks, with the road at both ends (as the game draws it)."""
        d, c, r = key
        return _bridge_deck_rect(self.cell_rect(c, r), ROAD_W, d)

    def bridge_at(self, pos, existing_only=False):
        """The bridge spot nearest to the map-space point: a bridge already there (existing_only), or any road between two water
        blocks. The spot is the road gap plus a margin (a small one for existing bridges, so that erasing water is still easy)."""
        keys = set(self.bridges)
        if not existing_only:
            wet = self.wet()
            for c, r in wet:
                if (c + 1, r) in wet:
                    keys.add(("v", c, r))
                if (c, r + 1) in wet:
                    keys.add(("h", c, r))
        best, best_d = None, None
        for key in keys:
            deck = self.bridge_deck(key)
            m = 2 if existing_only else (self.bw // 4 if key[0] == "v" else self.bh // 4)
            zone = deck.inflate(2 * m, 0) if key[0] == "v" else deck.inflate(0, 2 * m)
            if key[0] == "v":
                zone = pygame.Rect(zone.x, zone.y + ROAD_W, zone.w, zone.h - 2 * ROAD_W)
            else:
                zone = pygame.Rect(zone.x + ROAD_W, zone.y, zone.w - 2 * ROAD_W, zone.h)
            if zone.collidepoint(pos):
                d = (deck.centerx - pos[0]) ** 2 + (deck.centery - pos[1]) ** 2
                if best is None or d < best_d:
                    best, best_d = key, d
        return best

    def place_bridge(self, pos):
        key = self.bridge_at(pos)
        if key is None:
            self.message = "A bridge goes on the road between two water blocks or marinas on the water (paint the water first)"
        elif key in self.bridges:
            self.bridges.discard(key)
            self.message = ""
            self.touch()
        else:
            self.bridges.add(key)
            self.message = ""
            self.touch()

    def erase_point(self, pos, cell):
        """Right click / erase drag: a bridge under the pointer first, else whatever is on the block."""
        key = self.bridge_at(pos, True) if pos is not None else None
        if key is not None:
            self.bridges.discard(key)
            self.touch()
        elif cell is not None:
            self.erase_at(cell)

    def set_category(self, index):
        if 0 <= index < len(CATEGORIES) and index != self.category:
            self.category = index
            self.palette_scroll = 0

    def toggle_fallback(self):
        self.fallback = not self.fallback
        self.message = "Showing the plain fallback blocks" if self.fallback else "Showing the site sprites"
        self.touch()

    def cycle_theme(self):
        self.theme = THEMES[(THEMES.index(self.theme) + 1) % len(THEMES)]
        self.message = {"normal": "Theme: normal city",
                        "military": "Theme: military base (olive blocks and a fence round the map)",
                        "mountain": "Theme: mountain pass (no streets: place the Mountain Pass [row] site for the road)"}[self.theme]
        self.touch()

    def owner(self):
        return {tuple(cell): i for i, item in enumerate(self.items) for cell in item["cells"]}

    def erase_at(self, cell):
        owner = self.owner()
        if cell in owner:
            del self.items[owner[cell]]
            self.touch()
        elif cell in self.water:
            self.water.discard(cell)
            self.touch()

    def shape_for(self, site, cell):
        """The cells a site would take with `cell` as its anchor (None when it does not fit the grid)."""
        c, r = cell
        span = SITE_SPAN.get(site, 1)
        if span == "row":
            return [(cc, r) for cc in range(self.cols)]
        if span == 2:
            cells = [(c, r), (c, r + 1) if self.vertical else (c + 1, r)]
            return cells if all(0 <= a < self.cols and 0 <= b < self.rows for a, b in cells) else None
        return [(c, r)]

    def place(self, cell):
        kind = self.tool[0]
        if kind == "erase":
            self.erase_at(cell)
        elif kind == "bridge":
            return   # placed by the position of the pointer (place_bridge)
        elif kind == "water":
            if cell not in self.owner() and cell not in self.water:
                self.water.add(cell)
                self.touch()
        else:
            site = self.tool[1]
            cells = self.shape_for(site, cell)
            if cells is None:
                self.message = f"{SITES[site]['name']} needs two free blocks there (R turns it)"
                return
            owner = self.owner()
            if any(c in owner for c in cells):
                self.message = "Those blocks are taken (right click erases)"
                return
            self.water -= set(cells)
            self.items.append({"site": site, "cells": cells})
            self.message = ""
            self.touch()

    def stretch_rows(self):
        """A \"row\" site (the highway, the pass) always covers the whole row: give it the blocks of every column, old and new."""
        for item in self.items:
            if SITE_SPAN.get(item["site"]) == "row":
                r = item["cells"][0][1]
                item["cells"] = [(c, r) for c in range(self.cols)]

    def resize(self, dc, dr):
        self.cols = max(2, min(MAX_COLS, self.cols + dc))
        self.rows = max(1, min(MAX_ROWS, self.rows + dr))
        self.stretch_rows()
        for item in self.items[:]:   # drop whatever no longer fits
            if any(c >= self.cols or r >= self.rows for c, r in item["cells"]):
                self.items.remove(item)
        self.water = {(c, r) for c, r in self.water if c < self.cols and r < self.rows}
        self.touch()

    def path(self):
        return os.path.join(SAVE_DIR, "city.json")

    def save(self):
        os.makedirs(SAVE_DIR, exist_ok=True)
        data = {"cols": self.cols, "rows": self.rows, "size": self.size, "items": [{"site": i["site"], "cells": [list(c) for c in i["cells"]]} for i in self.items],
                "water": sorted(list(c) for c in self.water),
                "bridges": sorted([d, c, r] for d, c, r in self.bridges), "theme": self.theme}
        with open(self.path(), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        self.message = f"Saved {os.path.relpath(self.path())}"

    def load(self):
        try:
            with open(self.path(), encoding="utf-8") as f:
                data = json.load(f)
            items = [{"site": i["site"], "cells": [tuple(c) for c in i["cells"]]} for i in data["items"] if i["site"] in SITES]
            self.cols, self.rows = int(data["cols"]), int(data["rows"])
            self.size = max(MIN_SIZE, min(MAX_SIZE, int(data.get("size", 100))))
            self.items, self.water = items, {tuple(c) for c in data["water"]}
            self.stretch_rows()
            self.bridges = {(b[0], int(b[1]), int(b[2])) for b in data.get("bridges", []) if b[0] in ("v", "h")}
            self.theme = data.get("theme") if data.get("theme") in THEMES else "normal"
            self.message = f"Loaded {os.path.relpath(self.path())}"
            self.touch()
        except (OSError, ValueError, KeyError, TypeError):
            self.message = "Nothing to load (no saved layout yet)"


def draw_bridge(surface, state, key):
    """A bridge as the game draws it (the game's own _draw_bridge_deck)."""
    d, c, r = key
    _draw_bridge_deck(surface, state.cell_rect(c, r), ROAD_W, d)


def draw_site(surface, rect, site, rng, water_side, fallback):
    """The site's own sprite, or (fallback) the plain block the game paints when a sprite cannot be drawn: SITE_FALLBACK's look."""
    if not fallback:
        _site_look(surface, rect, site, rng, water_side)
        return
    look = SITE_FALLBACK.get(site, "commercial")
    _site_block(surface, rect, look, _ACCENT[look], random.Random(f"fallback|{site}"))


def build(state):
    """The map at native size: roads, filler blocks, water and every site through the game's own _site_look."""
    cols, rows = state.cols, state.rows
    size, BW, BH, cell_rect = state.map_size(), state.bw, state.bh, state.cell_rect
    surface = pygame.Surface(size)
    surface.fill(ROAD)
    mountain, base = state.theme == "mountain", state.theme == "military"
    if mountain:   # the barren mountainside covers the whole map; there are no city streets
        _forest(surface, size, random.Random("forest"))
    for c in range(1, 1 if mountain else cols):   # dashed centre lines of the inner roads
        x = ROAD_W + c * (BW + ROAD_W) - ROAD_W // 2
        for y in range(0, size[1], 10):
            if not any(abs(y + 2 - (ROAD_W // 2 + r * (BH + ROAD_W))) < ROAD_W for r in range(rows + 1)):
                pygame.draw.line(surface, ROAD_LINE, (x, y), (x, y + 4), 1)
    for r in range(1, 1 if mountain else rows):
        y = ROAD_W + r * (BH + ROAD_W) - ROAD_W // 2
        for x in range(0, size[0], 10):
            if not any(abs(x + 2 - (ROAD_W // 2 + c * (BW + ROAD_W))) < ROAD_W for c in range(cols + 1)):
                pygame.draw.line(surface, ROAD_LINE, (x, y), (x + 4, y), 1)
    owner = state.owner()
    water = {c for c in state.water if c not in owner}
    for c in range(cols):
        for r in range(rows):
            if (c, r) not in owner and (c, r) not in water:
                rng = random.Random(f"filler|{c}|{r}")
                if mountain:
                    continue   # the forest covers it
                if base:
                    _base_filler(surface, cell_rect(c, r), BASE_KINDS[(c * 2 + r * 3 + rng.randrange(len(BASE_KINDS))) % len(BASE_KINDS)], rng)
                else:
                    _filler(surface, cell_rect(c, r), _zone(c, r, cols, rows) == "outer", rng)
    marinas = {i: item["cells"] for i, item in enumerate(state.items) if SITE_STYLE.get(item["site"], ("", ""))[1] == "marina"}
    sides = _marina_water_sides(marinas, water)   # item index -> the sides a marina's water is on (neighbouring marinas count as water)
    flooded = water | {cell for i in sides for cell in state.items[i]["cells"]}
    if flooded:
        _draw_lake(surface, flooded, cell_rect, ROAD_W, random.Random("water"))
    for key in sorted(state.bridges):
        draw_bridge(surface, state, key)
    if base:
        _draw_fence(surface, size, ROAD_W)   # under the site blocks and their tags
    tag_font = element_font("scavenge.map_tag")
    numbered = 0
    for i, item in enumerate(state.items):
        rect = cell_rect(*item["cells"][0]).unionall([cell_rect(*c) for c in item["cells"][1:]])
        site_rng = random.Random(f"site|{item['site']}|{i}")
        if mountain and SITE_STYLE.get(item["site"], ("", ""))[1] == "highway":   # the pass road runs on to the edges of the map
            road_rect = pygame.Rect(0, rect.y, size[0], rect.h)
            fx = random.Random(f"pass-fx|{i}")
            _pass_before(surface, size, road_rect, fx)
            draw_site(surface, road_rect, item["site"], site_rng, None, state.fallback)
            _pass_after(surface, size, road_rect, fx)
        else:
            draw_site(surface, rect, item["site"], site_rng, sides.get(i), state.fallback)
        numbered += 1
        tag = text_surface(str(numbered), tag_font, WHITE)
        plate = pygame.Rect(0, 0, tag.get_width() + 6, tag.get_height() + 6)
        plate.center = rect.center
        pygame.draw.rect(surface, DARK, plate)
        surface.blit(tag, (plate.x + 3, plate.y + 3))
    return surface


# The palette, grouped like a city builder: (tab label, heading, the sites in it). The first group holds the tools.
CATEGORY_DEFS = [
    ("Tools", "Tools", ["tool:erase", "tool:water"]),
    ("Residential", "Residential", ["town", "shelter"]),
    ("Commercial", "Commercial", ["food", "convenience", "hardware", "pharmacy", "mall", "fuel", "mixed", "diner", "garage", "motel"]),
    ("Transport", "Transport", ["start", "pass", "tool:bridge", "marina", "airfield", "parking"]),
    ("Public", "Public services", ["police", "fire_station", "hospital", "school", "church", "water", "pool"]),
    ("Industrial", "Industrial", ["warehouse", "lumber", "scrapyard", "repair"]),
    ("Military", "Military", ["military", "barracks", "motor_pool"]),
    ("Farming", "Farming", ["farm", "orchard"]),
]


TOOL_ENTRIES = {"tool:erase": ("erase", None, "ERASE"), "tool:water": ("water", None, "WATER (lake / river)"),
                "tool:bridge": ("bridge", None, "BRIDGE (over water)")}   # tools in a category beside the sites; the "tool:" keeps them apart
                                                                          # from a site of the same name (the Water Tower's key is "water")


def site_entry(key):
    if key in TOOL_ENTRIES:
        return TOOL_ENTRIES[key]
    span = SITE_SPAN.get(key, 1)
    note = " [row]" if span == "row" else " [x2]" if span == 2 else ""
    return ("site", key, f"{SITES[key]['name']}{note}")


def palette_categories():
    """[(tab label, heading, entries)]: the sites (and tools such as the bridge) by category; a site no category lists goes in an extra 'Other'."""
    categories, listed = [], set()
    for label, heading, keys in CATEGORY_DEFS:
        keys = [k for k in keys if k in SITES or k in TOOL_ENTRIES]
        listed.update(keys)
        categories.append((label, heading, [site_entry(k) for k in keys]))
    rest = sorted((k for k in SITES if k not in listed), key=lambda k: SITES[k]["name"])
    if rest:
        categories.append(("Other", "Other sites", [site_entry(k) for k in rest]))
    return categories


CATEGORIES = palette_categories()
ENTRIES = [entry for _, _, entries in CATEGORIES for entry in entries]


def wrap(string, font, width):
    lines, line = [], ""
    for word in string.split():
        trial = f"{line} {word}".strip()
        if line and font.size(trial)[0] > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + ([line] if line else [])


HINTS = [("Left click", "place"), ("Right click", "erase"), ("R", "turn 2-block site"), ("B", "bridge tool"), ("T", "change theme"), ("F", "fallback sprites"), ("1-8", "palette tab"), ("Arrows", "grid size"),
         ("+  -", "block size"), ("0", "reset size"), ("Wheel", "scroll the list"), ("Ctrl+S", "save"), ("Ctrl+O", "load"),
         ("E", "export"), ("N", "clear all"), ("Q", "quit")]
HINT_GAP, CHIP_PAD = 28, 5   # the space between two hints, and the padding inside a key's box


def hint_rows(font, width):
    """The hotkey hints as rows that fit `width`: each is (key surface, description surface, x), the key drawn in a box of its own."""
    rows, row, x = [], [], 0
    for key, desc in HINTS:
        k, d = text_surface(key, font, YELLOW), text_surface(desc, font, WHITE)
        w = k.get_width() + 2 * CHIP_PAD + 8 + d.get_width()
        if row and x + w > width:
            rows.append(row)
            row, x = [], 0
        row.append((k, d, x))
        x += w + HINT_GAP
    return rows + ([row] if row else [])


def fit_text(string, font, width):
    """`string` cut with '..' so that it is at most `width` px wide."""
    if font.size(string)[0] <= width:
        return string
    while string and font.size(string + "..")[0] > width:
        string = string[:-1]
    return string + ".."


def export(state, picture):
    os.makedirs(SAVE_DIR, exist_ok=True)
    base = os.path.join(SAVE_DIR, "city")
    pygame.image.save(picture, base + ".png")
    sites = [i["site"] for i in state.items]
    lines = [f"City: {state.cols} x {state.rows} blocks of {state.bw} x {state.bh} px ({state.size}%), {len(sites)} sites, {len(state.water)} water blocks, {len(state.bridges)} bridges, theme: {THEME_NAMES[state.theme]}", ""]
    for n, item in enumerate(state.items, 1):
        cells = ", ".join(f"({c},{r})" for c, r in item["cells"])
        lines.append(f"{n}. {SITES[item['site']]['name']} ({item['site']}) at {cells}")
    lines += ["", "As a sites list (the order of the numbers on the map):", "    " + json.dumps(sites)]
    with open(base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    state.message = f"Exported {os.path.relpath(base)}.png and .txt"


def main():
    clock = pygame.time.Clock()
    state = State()
    cache = {"version": -1, "surface": None, "scaled": None, "scale_key": None}
    entry_rects = []
    painting = None   # "water" or "erase" while the left (or right) button is held
    running = True
    font = element_font("scavenge.detail")
    line_h = font.get_linesize()
    row_h = line_h + 8
    item_h = line_h + 22   # a row of the site list: roomy, with a gap between rows
    tab_h = line_h + 26   # a tab is taller than a list row
    tab_w = max(font.size(c[0])[0] for c in CATEGORIES) + 36   # the tabs are padded: roomy to click
    sidebar_full = max(SIDEBAR_W, max(font.size(e[2])[0] for e in ENTRIES) + 40, 2 * tab_w + 16)   # wide enough for the longest name (+ the scroll bar)
    hint_cache = {}
    while running:
        surface = pygame.display.get_surface()
        width, height = surface.get_size()
        if cache["version"] != state.version:
            cache["surface"], cache["version"], cache["scale_key"] = build(state), state.version, None
        picture = cache["surface"]
        sidebar_w = min(sidebar_full, max(SIDEBAR_W, width // 2))
        hint_w = width - sidebar_w - 24
        if hint_w not in hint_cache:
            hint_cache.clear()
            hint_cache[hint_w] = hint_rows(font, hint_w)
        footer = hint_cache[hint_w]
        hint_h = line_h + 10
        footer_h = 2 * (line_h + 3) + len(footer) * hint_h + 14   # a status row, a message row, then the hint rows
        view = pygame.Rect(sidebar_w + 8, 8, width - sidebar_w - 16, height - footer_h - 16)
        scale = max(0.25, min(view.w / picture.get_width(), view.h / picture.get_height()))
        if scale >= 1:
            scale = max(1, int(scale))   # whole numbers keep the pixel art even
        shown = (int(picture.get_width() * scale), int(picture.get_height() * scale))
        if cache["scale_key"] != (state.version, shown):
            cache["scaled"] = pygame.transform.scale(picture, shown)
            cache["scale_key"] = (state.version, shown)
        origin = (view.x + (view.w - shown[0]) // 2, view.y + (view.h - shown[1]) // 2)

        def to_map(pos):
            return (int((pos[0] - origin[0]) / scale), int((pos[1] - origin[1]) / scale))

        mouse = pygame.mouse.get_pos()
        hover = map_pos = None
        if pygame.Rect(origin, shown).collidepoint(mouse):
            map_pos = to_map(mouse)
            hover = state.cell_at(map_pos)

        surface.fill(BG)
        surface.blit(cache["scaled"], origin)
        pygame.draw.rect(surface, MUTED, pygame.Rect(origin, shown), 1)
        if state.tool[0] == "bridge":   # a preview of the bridge the click would add (yellow) or remove (red)
            key = state.bridge_at(map_pos) if map_pos is not None else None
            if key is not None:
                deck = state.bridge_deck(key)
                box = pygame.Rect(origin[0] + deck.x * scale, origin[1] + deck.y * scale, deck.w * scale, deck.h * scale)
                pygame.draw.rect(surface, (205, 91, 82) if key in state.bridges else YELLOW, box, 2)
        elif hover is not None:   # a preview of the blocks the item would take
            if state.tool[0] == "site":
                cells = state.shape_for(state.tool[1], hover)
                ok = cells is not None and not any(c in state.owner() for c in cells)
            else:
                cells, ok = [hover], True
            for c, r in cells or [hover]:
                rect = state.cell_rect(c, r)
                box = pygame.Rect(origin[0] + rect.x * scale, origin[1] + rect.y * scale, rect.w * scale, rect.h * scale)
                pygame.draw.rect(surface, YELLOW if ok else (205, 91, 82), box, 2)

        # the palette
        pygame.draw.rect(surface, PANEL, (0, 0, sidebar_w, height))
        head = f"{state.cols} x {state.rows} blocks   size {state.size}%"
        surface.blit(text_surface(head, font, YELLOW), (8, 6))
        theme_rect = pygame.Rect(4, 6 + row_h - 2, sidebar_w - 8, row_h - 2)
        pygame.draw.rect(surface, PANEL_LIGHT, theme_rect, 1)
        surface.blit(text_surface(fit_text(f"Theme: {THEME_NAMES[state.theme]}  (T)", font, theme_rect.w - 12), font, WHITE),
                     (theme_rect.x + 6, theme_rect.y + (theme_rect.h - line_h) // 2))
        fallback_rect = pygame.Rect(4, 6 + 2 * row_h - 2, sidebar_w - 8, row_h - 2)
        pygame.draw.rect(surface, YELLOW if state.fallback else PANEL_LIGHT, fallback_rect, 1)
        surface.blit(text_surface(fit_text(f"Fallback sprites: {'ON' if state.fallback else 'OFF'}  (F)", font, fallback_rect.w - 12), font,
                                  YELLOW if state.fallback else WHITE), (fallback_rect.x + 6, fallback_rect.y + (fallback_rect.h - line_h) // 2))
        tab_rects = []   # the category tabs: two columns
        half = (sidebar_w - 12) // 2
        tabs_top = 6 + 3 * row_h
        for n, (label, _, _) in enumerate(CATEGORIES):
            tab = pygame.Rect(4 + (n % 2) * (half + 4), tabs_top + (n // 2) * (tab_h + 4), half, tab_h)
            open_tab = n == state.category
            pygame.draw.rect(surface, PANEL_LIGHT if open_tab else PANEL, tab)
            pygame.draw.rect(surface, YELLOW if open_tab else MUTED, tab, 1)
            tab_label = text_surface(fit_text(label, font, tab.w - 12), font, YELLOW if open_tab else WHITE)
            surface.blit(tab_label, (tab.x + (tab.w - tab_label.get_width()) // 2, tab.y + (tab.h - tab_label.get_height()) // 2))
            tab_rects.append((tab, n))
        tabs_bottom = tabs_top + ((len(CATEGORIES) + 1) // 2) * (tab_h + 4)
        pygame.draw.line(surface, MUTED, (4, tabs_bottom + 1), (sidebar_w - 5, tabs_bottom + 1))
        heading = CATEGORIES[state.category][1]
        surface.blit(text_surface(fit_text(heading, font, sidebar_w - 16), font, MUTED), (8, tabs_bottom + 6))
        top = tabs_bottom + 6 + row_h
        entries = CATEGORIES[state.category][2]
        entry_rects = []
        more_h = line_h + 8   # the row at the bottom that says there is more to scroll to
        visible = max(1, (height - top - more_h) // item_h)
        if visible >= len(entries):
            visible = len(entries)
        state.palette_scroll = max(0, min(state.palette_scroll, len(entries) - visible))
        for n, entry in enumerate(entries[state.palette_scroll:state.palette_scroll + visible]):
            rect = pygame.Rect(4, top + n * item_h, sidebar_w - 16, item_h - 6)
            active = (entry[0], entry[1]) == state.tool
            pygame.draw.rect(surface, PANEL_LIGHT if active else PANEL, rect)
            if active:
                pygame.draw.rect(surface, YELLOW, rect, 1)
            label = text_surface(fit_text(entry[2], font, rect.w - 20), font, YELLOW if active else WHITE)
            surface.blit(label, (rect.x + 12, rect.y + (rect.h - label.get_height()) // 2))
            entry_rects.append((rect, entries[state.palette_scroll + n]))
        if visible < len(entries):   # a scroll bar, and a line saying how many entries are out of sight
            track = pygame.Rect(sidebar_w - 9, top, 6, visible * item_h)
            pygame.draw.rect(surface, PANEL_LIGHT, track)
            thumb_h = max(14, track.h * visible // len(entries))
            thumb_y = track.y + (track.h - thumb_h) * state.palette_scroll // max(1, len(entries) - visible)
            pygame.draw.rect(surface, YELLOW, (track.x, thumb_y, track.w, thumb_h))
            below = len(entries) - state.palette_scroll - visible
            above = state.palette_scroll
            note = f"Scroll: {below} more below" if below and not above else f"Scroll: {above} up, {below} down" if below else f"Scroll: {above} more above"
            tri_y = height - more_h + more_h // 2
            tri = [(10, tri_y - 4), (22, tri_y - 4), (16, tri_y + 4)] if below else [(10, tri_y + 4), (22, tri_y + 4), (16, tri_y - 4)]
            pygame.draw.polygon(surface, YELLOW, tri)
            surface.blit(text_surface(fit_text(note, font, sidebar_w - 40), font, YELLOW), (30, height - more_h + (more_h - line_h) // 2))
        tool_name = state.tool[0].upper() if state.tool[0] != "site" else SITES[state.tool[1]]["name"]
        status = f"Tool: {tool_name}" + (f"   ({'below' if state.vertical else 'beside'})" if state.tool[0] == "site" and SITE_SPAN.get(state.tool[1]) == 2 else "")
        surface.blit(text_surface(status, font, WHITE), (sidebar_w + 12, height - footer_h + 2))
        if state.message:
            surface.blit(text_surface(state.message, font, BLUE), (sidebar_w + 12, height - footer_h + 2 + line_h + 3))
        pygame.draw.line(surface, PANEL_LIGHT, (sidebar_w + 12, height - footer_h + 2 * (line_h + 3) + 3), (width - 12, height - footer_h + 2 * (line_h + 3) + 3))
        for n, row in enumerate(footer):
            y = height - footer_h + 2 * (line_h + 3) + 8 + n * hint_h
            for key_surf, desc_surf, x in row:
                chip = pygame.Rect(sidebar_w + 12 + x, y, key_surf.get_width() + 2 * CHIP_PAD, line_h + 4)
                pygame.draw.rect(surface, PANEL_LIGHT, chip)
                pygame.draw.rect(surface, MUTED, chip, 1)
                surface.blit(key_surf, (chip.x + CHIP_PAD, chip.y + 2))
                surface.blit(desc_surf, (chip.right + 8, chip.y + 2))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                key, ctrl = event.key, event.mod & pygame.KMOD_CTRL
                if ctrl and key == pygame.K_s:
                    state.save()
                elif ctrl and key == pygame.K_o:
                    state.load()
                elif key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif key == pygame.K_r:
                    state.vertical = not state.vertical
                elif key == pygame.K_LEFT:
                    state.resize(-1, 0)
                elif key == pygame.K_RIGHT:
                    state.resize(1, 0)
                elif key == pygame.K_UP:
                    state.resize(0, -1)
                elif key == pygame.K_DOWN:
                    state.resize(0, 1)
                elif key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_RIGHTBRACKET):
                    state.set_size(state.size + (5 if event.mod & pygame.KMOD_SHIFT else 1) * SIZE_STEP)
                elif key in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_LEFTBRACKET):
                    state.set_size(state.size - (5 if event.mod & pygame.KMOD_SHIFT else 1) * SIZE_STEP)
                elif pygame.K_1 <= key <= pygame.K_8:
                    state.set_category(key - pygame.K_1)
                elif key in (pygame.K_0, pygame.K_KP0):
                    state.set_size(100)
                elif key == pygame.K_e:
                    export(state, picture)
                elif key == pygame.K_b:
                    state.tool = ("bridge", None)
                elif key == pygame.K_t:
                    state.cycle_theme()
                elif key == pygame.K_f:
                    state.toggle_fallback()
                elif key == pygame.K_n:
                    state.items, state.water, state.bridges = [], set(), set()
                    state.touch()
            elif event.type == pygame.MOUSEWHEEL:
                if mouse[0] < sidebar_w:
                    state.palette_scroll -= event.y
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                if event.button == 1 and event.pos[0] < sidebar_w:
                    if theme_rect.collidepoint(event.pos):
                        state.cycle_theme()
                    if fallback_rect.collidepoint(event.pos):
                        state.toggle_fallback()
                    for tab, n in tab_rects:
                        if tab.collidepoint(event.pos):
                            state.set_category(n)
                    for rect, entry in entry_rects:
                        if rect.collidepoint(event.pos):
                            state.tool = (entry[0], entry[1])
                elif event.button == 3:
                    state.erase_point(map_pos, hover)
                    painting = "erase"
                elif state.tool[0] == "bridge":
                    if map_pos is not None:
                        state.place_bridge(map_pos)
                elif hover is not None:
                    state.place(hover)
                    painting = state.tool[0] if state.tool[0] in ("water", "erase") else None
            elif event.type == pygame.MOUSEBUTTONUP:
                painting = None
            elif event.type == pygame.MOUSEMOTION and painting and (hover is not None or map_pos is not None):
                if painting == "erase":
                    state.erase_point(map_pos, hover)
                elif hover is not None:
                    state.place(hover)
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()

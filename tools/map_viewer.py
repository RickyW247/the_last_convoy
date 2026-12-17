"""Map viewer: a development tool with two tabs.  Tab 1 (default) shows the SCAVENGE popup's minimaps without playing to each stop;
tab 2 shows the five travel map layouts (data.map_data.LAYOUTS) drawn by the real map screen code.
Both tabs include the secret Launch Pad (stop 14), which the game only adds to the map once Elon is aboard.

  Tab / F1 / F2 (or click the tab)   switch between "Site minimaps" and "Travel maps"

Run it from the project folder:    python tools/map_viewer.py        (put this file in tools/, next to main.py's folder level)

It draws the real thing: the maps come from ui/site_map.py and the popup's size and map rectangle from
layout.site_popup_layout, so what you see is what the popup shows at that window size. Resize the window to try other sizes.

  Left / Right (or A / D)   previous / next stop         Up / Down, 1-9   pick a site (the rest of the map is dimmed)
  0 or Backspace            nothing chosen               mouse            click a block of the map or a site's button to pick it
  F                         fill the window with the map (to look at the drawing; the popup's real map size is smaller)
  G                         gallery: every stop's map at once (click one to open it; the wheel scrolls)
  M                         minimize the window (if its title bar is out of reach)
  Q or Esc                  quit

Travel maps tab:
  Left / Right (or A / D), 1-5   previous / next layout       mouse   click a stop to select it
  C or Enter                     move the convoy to the selected stop (to see its ring and which stops are one road away)
  H                              cycle the horde's distance (Distant / Approaching / Close / Overrun)
  R                              reset (convoy back at the start)

It changes nothing in the game and saves nothing.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the project folder (this file lives in tools/)

import pygame

if sys.platform == "win32":   # real pixels, not Windows' scaled ones: without this a 150 % display makes this window "smaller" than it looks
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

os.environ.setdefault("SDL_VIDEO_CENTERED", "1")   # open in the middle of the screen, so the title bar (minimize / close) is on screen
pygame.init()
_desktop = pygame.display.get_desktop_sizes()[0]
START_SIZE = (max(640, min(1700, int(_desktop[0] * 0.85))), max(420, min(1000, int(_desktop[1] * 0.85))))   # a part of the screen, not all of it
SCREEN = pygame.display.set_mode(START_SIZE, pygame.RESIZABLE)
pygame.display.set_caption("Map viewer")

import types                                                # noqa: E402

from data.map_data import ADJACENT, LAYOUTS, NODES, ROAD_EDGES, SITES, START, load_layout, show_launch_pad   # noqa: E402  (after the window exists, as the game does)
from layout import site_popup_layout                        # noqa: E402
from theme import BG, MUTED, PANEL, PANEL_LIGHT, WHITE, YELLOW   # noqa: E402
from ui.map_system import draw_map                          # noqa: E402
from ui.site_map import draw_site_map, site_at              # noqa: E402
from ui.sites_popup import draw_site_popup                  # noqa: E402
from widgets import Button, draw_panel, element_font, text_surface   # noqa: E402


def _layout_function(name):
    """layout.<name> as a function (the layout package may export the function or only the module of the same name)."""
    import layout as package
    item = getattr(package, name, None)
    if isinstance(item, types.ModuleType) or item is None:
        import importlib
        item = getattr(importlib.import_module(f"layout.{name}"), name)
    return item


map_layout = _layout_function("map_layout")                 # the map screen's rectangles and stop positions
node_at = _layout_function("node_at")                       # the stop under a pixel

STOPS = [(node["name"], list(node["sites"])) for node in NODES if node["sites"]]   # every stop that has sites, in id order
# The secret Launch Pad is not in NODES until the Rocket Man launch stage starts (map_data.show_launch_pad), so it is added by hand:
# its sites are the same in every layout.
STOPS.append((LAYOUTS[0]["pad"]["name"], list(LAYOUTS[0]["pad"]["sites"])))


def text(surface, string, pos, color=WHITE, element="scavenge.detail"):
    surface.blit(text_surface(string, element_font(element), color), pos)


class FakeGame:
    """Just what ui.sites_popup.draw_site_popup asks the game for."""

    def __init__(self, name, sites, selected):
        self.name, self.sites, self.selected_site = name, sites, selected

    def current_sites(self):
        return list(self.sites)

    def current_stop(self):
        return {"name": self.name, "sites": list(self.sites)}


def site_buttons(g, sites, selected):
    """The popup's buttons as app.buttons.make_site_buttons makes them (no actions: this is only a picture)."""
    nothing = lambda: None   # noqa: E731
    buttons = [Button(g["sites"][i], f"{i + 1}. {SITES[site]['short']}", nothing) for i, site in enumerate(sites)]
    buttons.append(Button(g["scavenge"], "SCAVENGE", nothing, 0 <= selected < len(sites)))
    buttons.append(Button(g["cancel"], "CANCEL", nothing))
    return buttons


def draw_popup_view(surface, state, name, sites, fill):
    """The real SCAVENGE popup (ui.sites_popup.draw_site_popup, with its panel, rows, buttons and hint), or just the map over
    the window with `fill`. Returns the map rectangle (None when the popup has no room for one)."""
    width, height = surface.get_size()
    if fill:
        rect = pygame.Rect(12, 8, width - 24, height - 16)
        draw_site_map(surface, rect, name, sites, state["selected"])
        state["buttons"] = []
        return rect
    g = site_popup_layout(width, height, len(sites))
    state["buttons"] = site_buttons(g, sites, state["selected"])   # kept for the mouse: the site buttons pick a site, as in the game
    draw_site_popup(surface, FakeGame(name, sites, state["selected"]), state["buttons"])
    return pygame.Rect(g["map"]) if g["map"] is not None else None


HELP = "Tab: travel maps   Left / Right: stop   Up / Down, 1-9: site   0: none   F: fill   G: gallery   M: minimize   Q: quit"
TRAVEL_HELP = ("Tab: site minimaps   Left / Right, 1-5: layout   click: select a stop   C / Enter: move convoy there   "
               "H: horde distance   R: reset   M: minimize   Q: quit")
TABS = ["Site minimaps", "Travel maps"]

HORDE_STATES = ["Distant", "Approaching", "Close", "Overrun"]
HORDE_GAP_KM = {"Distant": 300, "Approaching": 170, "Close": 70, "Overrun": 0}   # how far behind the convoy the horde's front is drawn


class FakeTravelGame:
    """Just what ui.map_system.draw_map asks the game for (the convoy's stop, the selected stop, the horde)."""

    def __init__(self):
        self.position, self.selected, self.visited, self.horde_index = START, START, {START}, 0

    @property
    def horde_km(self):
        return max(0, NODES[self.position]["axis"] - HORDE_GAP_KM[HORDE_STATES[self.horde_index]])

    def horde_state(self):
        return HORDE_STATES[self.horde_index]

    def travel_danger(self, i=None):
        return None   # no overrun / risky markers in this picture

    def can_travel_to(self, i):
        return any(stop == i for stop, _km in ADJACENT[self.position])

    def move_to_selected(self):
        self.position = self.selected
        self.visited.add(self.position)


TAB_SCALE = 1   # label size multiplier (1 = the normal button font)
TAB_PAD_X, TAB_PAD_Y = 44, 16   # the tab button's padding around its label: raise these to make the buttons bigger


def tab_height():
    return element_font("button").get_linesize() * TAB_SCALE + 2 * TAB_PAD_Y + 4


def draw_tabs(surface, state, tab_h):
    """The tab strip along the top; remembers each tab's rectangle for the mouse."""
    font = element_font("button")
    x, rects = 8, []
    for i, label in enumerate(TABS):
        active = i == state["tab"]
        image = text_surface(label, font, YELLOW if active else MUTED)
        image = pygame.transform.scale(image, (image.get_width() * TAB_SCALE, image.get_height() * TAB_SCALE))
        rect = pygame.Rect(x, 4, image.get_width() + 2 * TAB_PAD_X, tab_h - 4)
        pygame.draw.rect(surface, PANEL_LIGHT if active else PANEL, rect)
        pygame.draw.rect(surface, YELLOW if active else MUTED, rect, 3 if active else 1)
        surface.blit(image, image.get_rect(center=rect.center))
        rects.append(rect)
        x = rect.right + 8
    state["tab_rects"] = rects


def reload_layout(index):
    """Make layout `index` the active one and drop the drawing caches that were keyed on a stale copy of
    map_data.LAYOUT_VERSION (layout/map_layout.py and ui/map_system.py import the number itself, so it never changes there)."""
    load_layout(index)
    show_launch_pad()   # a viewer shows every stop: the secret Launch Pad (id 14, west of City 4) is added to the active layout
    for module_name, cache_name in (("layout.map_layout", "_STOP_PARTS"), ("ui.map_system", "_LABEL_CACHE")):
        cache = getattr(sys.modules.get(module_name), cache_name, None)
        if cache is not None:
            cache.clear()


def set_tab(state, tab):
    state["tab"] = tab % len(TABS)
    if state["tab"] == 1:
        reload_layout(state["layout"])   # the travel tab shows the active layout in NODES / ROAD_EDGES


def set_layout(state, index):
    state["layout"] = index % len(LAYOUTS)
    reload_layout(state["layout"])
    state["travel"] = FakeTravelGame()


def draw_travel_info(surface, rect, game, layout_index):
    """A small info panel: the layout's name, the selected stop and its roads. Lines wrap to the panel's width; if everything
    does not fit the panel's height the smaller font is tried, and what still does not fit is cut off with "..."."""
    draw_panel(surface, rect, PANEL, 1)
    node = NODES[game.selected]
    roads = []
    for a, b, km, kind in ROAD_EDGES:
        if game.selected in (a, b):
            roads.append(f"{NODES[b if a == game.selected else a]['name']} {km} km ({kind})")
    lines = [(f"Layout {layout_index + 1}/{len(LAYOUTS)}: {LAYOUTS[layout_index]['name']}", WHITE),
             (f"{len(NODES)} stops, {len(ROAD_EDGES)} roads (incl. the secret Launch Pad)", MUTED),
             (f"SELECTED: {node['name']} (axis {node['axis']} km)", YELLOW),
             ("Roads: " + ("; ".join(roads) if roads else "none"), WHITE)]
    if node["sites"]:
        lines.append(("Sites: " + ", ".join(SITES[s]["short"] for s in node["sites"]), WHITE))
    lines.append((f"Convoy at {NODES[game.position]['name']}, horde {game.horde_state()}", MUTED))
    inner = rect.inflate(-16, -12)

    def layout_lines(font):
        rows = []
        for text_, colour in lines:
            for part in wrap(text_, font, inner.width) or [""]:
                rows.append((part, colour))
        return rows

    for name_ in ("scavenge.detail", "map.info_minor", "scavenge.hint"):
        font = element_font(name_)
        step = font.get_linesize() + 3
        rows = layout_lines(font)
        if len(rows) * step <= inner.height:
            break
    fits = max(1, inner.height // step)
    if len(rows) > fits:   # still too much: the last row that fits ends in "..."
        rows = rows[:fits]
        rows[-1] = (rows[-1][0].rstrip(". ") + "...", rows[-1][1])
    for n, (part, colour) in enumerate(rows):
        surface.blit(text_surface(part, font, colour), (inner.x, inner.y + n * step))


def wrap(string, font, width):
    """`string` broken into lines no wider than `width` (at the spaces)."""
    lines, line = [], ""
    for word in string.split():
        trial = f"{line} {word}".strip()
        if line and font.size(trial)[0] > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + ([line] if line else [])


def gallery_cells(width, height, scroll):
    """[(stop index, label position, map rect)] for the gallery at this scroll position, and the total height."""
    cols = max(1, width // 330)
    cell_w = width // cols
    map_w = cell_w - 16
    map_h = max(40, int(map_w * 0.34))
    cell_h = map_h + 40
    cells = []
    for i in range(len(STOPS)):
        x, y = (i % cols) * cell_w, 4 + (i // cols) * cell_h - scroll
        cells.append((i, (x + 8, y + 4), pygame.Rect(x + 8, y + 28, map_w, map_h)))
    rows = (len(STOPS) + cols - 1) // cols
    return cells, 4 + rows * cell_h


def main():
    clock = pygame.time.Clock()
    state = {"index": 0, "selected": -1, "buttons": [], "fill": False, "gallery": False, "scroll": 0,
             "tab": 0, "tab_rects": [], "layout": 0, "travel": FakeTravelGame()}
    running = True
    while running:
        surface = pygame.display.get_surface()
        width, height = surface.get_size()
        name, sites = STOPS[state["index"]]
        travel = state["tab"] == 1
        cells = []   # the gallery's cells (an event below may switch the view, so it always exists)
        to_canvas = None
        surface.fill(BG)
        tab_h = tab_height()
        draw_tabs(surface, state, tab_h)
        font = element_font("scavenge.detail")
        help_lines = wrap(TRAVEL_HELP if travel else HELP, font, width - 24)
        footer_h = len(help_lines) * (font.get_linesize() + 4) + 8
        # The title is one line and the hint (what the picture is laid out for) a second line under it, wrapped to the window's
        # width. The hint names the size of the drawing area, which depends on how tall the hint is, so the two are settled together.
        title_y = tab_h + 6
        title_h = element_font("button").get_linesize()
        hint_h = font.get_linesize() + 2
        head = title_y + title_h + 4   # the top of the area below the title (no hint yet)
        top = head
        for _ in range(3):
            view_h = max(40, height - top - footer_h)
            if travel:
                hint = f"map screen laid out for {width}x{view_h}: resize or maximize the window to try other sizes"
            elif state["gallery"]:
                hint = ""
            else:
                hint = f"popup laid out for {width}x{view_h}: resize or maximize the window to try other sizes"
            hint_lines = wrap(hint, font, width - 24)
            new_top = head + len(hint_lines) * hint_h + (4 if hint_lines else 0)
            if new_top == top:
                break
            top = new_top
        view_h = max(40, height - top - footer_h)
        view = surface.subsurface(pygame.Rect(0, top, width, view_h))   # the popup / gallery / map is drawn here, clear of the text above and below
        view_pos = (0, top)
        for n, line in enumerate(hint_lines):
            text(surface, line, (12, head + n * hint_h), MUTED, "scavenge.detail")
        map_rect = None
        g = None
        if travel:
            game = state["travel"]
            g = map_layout(width, view_h)
            draw_map(view, game, g)
            draw_travel_info(view, pygame.Rect(g["info"]), game, state["layout"])
            title = f"{LAYOUTS[state['layout']]['name']}   ({state['layout'] + 1}/{len(LAYOUTS)})"
            text(surface, title, (12, title_y), YELLOW, "button")
        elif state["gallery"]:
            cells, total = gallery_cells(width, view_h, state["scroll"])
            state["scroll"] = max(0, min(state["scroll"], total - view_h))
            for i, label, rect in cells:
                stop_name, stop_sites = STOPS[i]
                text(view, stop_name, label, YELLOW)
                draw_site_map(view, rect, stop_name, stop_sites, -1)
            text(surface, "All stops", (12, title_y), YELLOW, "button")
        else:
            # Drawn straight into the window at its real size, with no scaling (so it is sharp): the popup is laid out for the
            # size of this view, exactly as the game lays it out for its window. A small window may be too small for the map.
            map_rect = draw_popup_view(view, state, name, sites, state["fill"])
            if map_rect is not None:
                map_rect = map_rect.move(view_pos)   # window coordinates, for the mouse
            to_canvas = lambda pos: pos   # noqa: E731  (nothing to convert)
            title = f"{name}   ({state['index'] + 1}/{len(STOPS)})"
            text(surface, title, (12, title_y), YELLOW, "button")
        for n, line in enumerate(help_lines):
            text(surface, line, (12, height - footer_h + 4 + n * (font.get_linesize() + 4)), MUTED, "scavenge.detail")
        mouse = pygame.mouse.get_pos()
        local_mouse = (mouse[0] - view_pos[0], mouse[1] - view_pos[1])
        on_tab = any(r.collidepoint(mouse) for r in state["tab_rects"])
        if travel:
            hand = on_tab or (0 <= local_mouse[1] < view_h and pygame.Rect(g["map"]).collidepoint(local_mouse)
                              and node_at(width, view_h, local_mouse) is not None)
        elif state["gallery"]:
            hand = on_tab or any(rect.move(view_pos).collidepoint(mouse) for _i, _label, rect in cells)   # a map: click opens it
        else:
            on_map = map_rect is not None and to_canvas is not None and site_at(map_rect, name, sites, to_canvas(mouse)) is not None
            on_button = any(b.clicked(local_mouse) for b in state["buttons"][:len(sites)])
            hand = on_tab or on_map or on_button
        wanted = pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW   # the game's hand over a clickable block
        if wanted != state.get("cursor"):
            pygame.mouse.set_cursor(wanted)
            state["cursor"] = wanted
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                key = event.key
                if key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif key == pygame.K_TAB:
                    set_tab(state, state["tab"] + 1)
                elif key == pygame.K_F1:
                    set_tab(state, 0)
                elif key == pygame.K_F2:
                    set_tab(state, 1)
                elif key == pygame.K_m:
                    pygame.display.iconify()
                elif travel:
                    game = state["travel"]
                    if key in (pygame.K_RIGHT, pygame.K_d):
                        set_layout(state, state["layout"] + 1)
                    elif key in (pygame.K_LEFT, pygame.K_a):
                        set_layout(state, state["layout"] - 1)
                    elif pygame.K_1 <= key <= pygame.K_9 and key - pygame.K_1 < len(LAYOUTS):
                        set_layout(state, key - pygame.K_1)
                    elif key in (pygame.K_c, pygame.K_RETURN, pygame.K_KP_ENTER):
                        game.move_to_selected()
                    elif key == pygame.K_h:
                        game.horde_index = (game.horde_index + 1) % len(HORDE_STATES)
                    elif key == pygame.K_r:
                        set_layout(state, state["layout"])
                elif key in (pygame.K_RIGHT, pygame.K_d):
                    state["index"], state["selected"] = (state["index"] + 1) % len(STOPS), -1
                elif key in (pygame.K_LEFT, pygame.K_a):
                    state["index"], state["selected"] = (state["index"] - 1) % len(STOPS), -1
                elif key == pygame.K_DOWN:
                    state["selected"] = (state["selected"] + 1) % len(sites)
                elif key == pygame.K_UP:
                    state["selected"] = (state["selected"] - 1) % len(sites) if state["selected"] >= 0 else len(sites) - 1
                elif key in (pygame.K_0, pygame.K_BACKSPACE):
                    state["selected"] = -1
                elif pygame.K_1 <= key <= pygame.K_9 and key - pygame.K_1 < len(sites):
                    state["selected"] = key - pygame.K_1
                elif key == pygame.K_f:
                    state["fill"] = not state["fill"]
                elif key == pygame.K_g:
                    state["gallery"] = not state["gallery"]
            elif event.type == pygame.MOUSEWHEEL and state["gallery"] and not travel:
                state["scroll"] -= event.y * 40
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                tab_hit = next((i for i, r in enumerate(state["tab_rects"]) if r.collidepoint(event.pos)), None)
                local = (event.pos[0] - view_pos[0], event.pos[1] - view_pos[1])
                if tab_hit is not None:
                    set_tab(state, tab_hit)
                elif travel:
                    if 0 <= local[1] < view_h and pygame.Rect(g["map"]).collidepoint(local):
                        hit = node_at(width, view_h, local)
                        if hit is not None:
                            state["travel"].selected = hit
                elif state["gallery"]:
                    for i, _label, rect in cells:
                        if rect.move(view_pos).collidepoint(event.pos):
                            state.update(index=i, selected=-1, gallery=False)
                            break
                else:
                    hit = None
                    for i, button in enumerate(state["buttons"][:len(sites)]):   # a site's button picks it
                        if button.clicked(local):
                            hit = i
                    if hit is None and map_rect is not None and to_canvas is not None:
                        hit = site_at(map_rect, name, sites, to_canvas(event.pos))
                    if hit is not None:
                        state["selected"] = hit
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()

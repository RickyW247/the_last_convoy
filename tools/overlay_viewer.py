"""Developer tool: shows one vehicle with its upgrade pictures on it (every overlay of upgrade_overlays.OVERLAYS) and lets you adjust the pieces live, without starting the game.

Run it from the project folder:   python tools/overlay_viewer.py ["Vehicle Name"] [all|<overlay name>]      (for example "School Bus" cargo_rack)

Two ways to work, and they can be mixed:
  * EDIT THE FILE: change the numbers in upgrade_overlays.py (OVERLAY_LAYOUTS) in your editor and save. The viewer notices the save
    within a moment and redraws the vehicle, so there is no restart. A mistake in the file (a scale outside 0.9-1.1, a typo; for a bigger look such as "Semi-Truck Trailer" that range times its size factor, see
    upgrade_overlays.OVERLAY_LOOKS) is shown
    in red and the last good layout stays on screen.
  * EDIT IN THE WINDOW: click a plate to select it and drag it, or use the keys below. Press C to copy the vehicle's layout in the
    file's format and paste it over its entry in upgrade_overlays.py. Your edits of a vehicle are kept while you save the file
    for another one; R throws them away and takes the file's layout again.

A toggles ALL UPGRADES: every overlay at once, stacked the way the game draws a vehicle that has every upgrade installed (your unsaved
edits show in it live). It is a switch on top of the overlays, not one more step of the O cycle: O still goes through the overlays in
turn (ARMOUR PLATING, CARGO RACK, and any overlay added to upgrade_overlays.OVERLAYS later), and that overlay is the one you edit,
whether ALL UPGRADES is on or off. With it on you see the whole vehicle while you select, move, rescale and re-picture the plates of the
current overlay (the other overlays are drawn but can't be selected, so only the current one has outlines). The vehicle stays the same
when you switch. The viewer starts with ALL UPGRADES on, unless you name one overlay on the command line.

Keys:   A              ALL UPGRADES on / off (the plates of the current overlay stay editable)
        O              next overlay to edit that fits this vehicle (each keeps its own layouts and edits)
        ] / [  next / previous vehicle (PAGE DOWN / PAGE UP and TAB / SHIFT+TAB also work)
                Q / E        select previous / next plate (or click one)
        arrows           move the plate 1 px (SHIFT: 5)   - and =      plate scale -0.01 / +0.01 (kept within the allowed range)
        1-9              change the selected plate's picture (only the numbers the overlay has; the cargo rack has just 1)      N   new plate under the mouse
        F                mirror the plate left to right (the layout then has a 5th item, True)
        DELETE           remove the plate                 K / L        send the plate back / bring it forward (drawing order)
        H  hide the plates (compare with the plain vehicle)    B  outlines, numbers and the orange box    G  grid (every 50 PNG px)
        MOUSE WHEEL zoom, HOME fit to window     C  copy the layout   R  reload this vehicle from the file    ESC  quit
The coordinates at the top are in PNG pixels, the same numbers upgrade_overlays.py uses. For the cargo rack, paste the copied
line into OVERLAY_LAYOUTS["cargo_rack"]; python tools/overlay_viewer.py "Pickup Truck" cargo_rack starts on that overlay
(the second argument may be all or the name of any overlay in upgrade_overlays.OVERLAYS).
"""
import importlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pygame  # noqa: E402

import data.upgrade_overlays as overlays  # noqa: E402

try:   # the game's own file names (a few differ from the vehicle name); falls back to the usual rule
    from ui.vehicle_rendering import _SPRITE_FILES
except Exception:   # noqa: BLE001  (any import problem: the fallback below is good enough)
    _SPRITE_FILES = {}

# The overlays, in the order O goes through them (a new upgrade picture added to upgrade_overlays.OVERLAYS shows up here by itself;
# restart the viewer after adding one, the running viewer only reloads the layouts).
OVERLAY_NAMES = {name: spec["title"] for name, spec in overlays.OVERLAYS.items()}
REAL = tuple(OVERLAY_NAMES)   # the overlays themselves (keys of upgrade_overlays.OVERLAYS)
ALL_TITLE = "ALL UPGRADES"
VEHICLE_DIR = os.path.join(ROOT, "assets", "vehicles")
PIECE_DIR = os.path.join(VEHICLE_DIR, "upgrades")
BACKGROUND = (70, 99, 102)
# Room kept around the vehicle's PNG (in PNG pixels) when the picture is fitted to the window, so that a piece that sticks out (a
# bumper in front, a rack above) is still on screen. A fixed number: the framing never follows the pieces. Raise it for more room.
FRAME_PAD_X, FRAME_PAD_Y = 150, 40
# The header's line while ALL UPGRADES is on and there is nothing else to say (a module constant so that header_reserve can leave room for it).
ALL_INFO = "Every upgrade installed at once: the plates of the overlay named above can be edited, O picks another overlay"
HINT = "A all upgrades on/off | O next overlay that fits | [ ] vehicle | click/drag plate | arrows move | - + scale | 1-9 picture | F flip | N new | DEL remove | H hide | B outlines/box | G grid | C copy | R reload | wheel zoom"


def scale_range(vehicle):
    """(lowest, highest) plate scale allowed on this vehicle's PNG: 0.9-1.1, times the size factor of a bigger look (OVERLAY_LOOKS)."""
    size = overlays.OVERLAY_LOOKS.get(vehicle, (vehicle, 1.0))[1]
    return round(overlays.OVERLAY_SCALE_MIN * size, 2), round(overlays.OVERLAY_SCALE_MAX * size, 2)


def vehicle_path(name):
    return os.path.join(VEHICLE_DIR, _SPRITE_FILES.get(name) or name.lower().replace("/", "_").replace(" ", "_").replace("-", "_") + ".png")


class Viewer:
    def __init__(self, start, overlay=None):
        # The overlay being edited (O changes it) and whether ALL UPGRADES is on (A toggles it). Naming one overlay starts with it off.
        self.overlay = overlay if overlay in OVERLAY_NAMES else REAL[0]
        self.show_all = overlay not in OVERLAY_NAMES
        self.vehicle_lists = {}   # overlay -> the vehicles its upgrade fits (those with a PNG): what [ ] steps through when ALL is off
        for name in REAL:
            vehicles = [t for t in overlays.OVERLAY_TYPES[name] if os.path.exists(vehicle_path(t))]
            # the bigger looks of a vehicle (upgrade_overlays.OVERLAY_LOOKS, e.g. the Semi-Truck with its trailer) have layouts of
            # their own: list each one right after the vehicle it shows, so [ ] steps from the one to the other
            for look, (base, _size) in overlays.OVERLAY_LOOKS.items():
                if base in overlays.OVERLAY_TYPES[name] and os.path.exists(vehicle_path(look)):
                    vehicles.insert(vehicles.index(base) + 1 if base in vehicles else len(vehicles), look)
            if not vehicles:
                sys.exit(f"No vehicle PNGs found in {VEHICLE_DIR}")
            self.vehicle_lists[name] = vehicles
        # every vehicle with a PNG, in one fixed order (the order [ ] goes in, and what it steps through while ALL UPGRADES is on)
        self.every = list(dict.fromkeys(t for name in REAL for t in self.vehicle_lists[name]))
        named = [t for t in self.every if start and t.lower() == start.lower()]
        # the vehicle to start on: the one named, else the first that has a layout, else the first
        done = [t for t in self.vehicles if any(overlays.has_overlay(t, o) for o in (REAL if self.show_all else (self.overlay,)))]
        self.focus = (named or done or self.vehicles)[0]   # the vehicle you are working on: it stays the same until [ ] changes it
        self.layouts, self.dirty = {}, set()    # (overlay, vehicle) -> working layout [[piece, x, y, scale, flip], ...]; (overlay, vehicle) edited here
        self.selected = None
        self.drag = None                         # (grab offset x, grab offset y) while a plate is being dragged
        self.zoom = None                         # None = fit the window
        self.show_plates, self.outlines, self.grid = True, True, False
        self.error, self.message = "", ""
        self._reserve = {}   # window width -> header_reserve
        self.bases, self.pieces, self.composed, self.scaled = {}, {}, {}, {}
        self.mtime = self.file_mtime()
        self.load_layouts()
        self.font = pygame.font.Font(None, 22)

    # ---- the layouts file -------------------------------------------------------------------------------------------------
    @staticmethod
    def file_mtime():
        try:
            return os.path.getmtime(overlays.__file__)
        except OSError:
            return 0

    def load_layouts(self, only=None):
        """Take the layouts from the file: every overlay's vehicles, except those edited here; `only` = one (overlay, vehicle), edits or not."""
        keys = [(name, vehicle) for name in REAL for vehicle in self.vehicle_lists[name]] if only is None else [only]
        for key in keys:
            if key not in self.dirty or only is not None:
                name, vehicle = key
                self.layouts[key] = [(list(p) + [False])[:5] for p in overlays.OVERLAY_LAYOUTS[name].get(vehicle, [])]
        if only is not None:
            self.dirty.discard(only)

    def check_file(self):
        """Reload upgrade_overlays.py when it was saved; a broken file keeps the layouts that were showing."""
        mtime = self.file_mtime()
        if mtime == self.mtime:
            return
        self.mtime = mtime
        try:
            importlib.reload(overlays)
        except Exception as exc:   # noqa: BLE001  (SyntaxError, the file's own ValueError checks...)
            self.error = f"upgrade_overlays.py: {type(exc).__name__}: {exc}"
            return
        self.error, self.message = "", "Reloaded upgrade_overlays.py"
        self.pieces.clear(); self.composed.clear(); self.scaled.clear()
        self.load_layouts()
        self.selected = None

    # ---- pictures -----------------------------------------------------------------------------------------------------------
    def base(self, vehicle):
        if vehicle not in self.bases:
            self.bases[vehicle] = pygame.image.load(vehicle_path(vehicle)).convert_alpha()
        return self.bases[vehicle]

    def piece(self, overlay, number, scale, flip=False):
        """A plate at its scale, made the way ui/vehicle_rendering.py makes it (smoothscale, rounded size, mirrored if asked)."""
        key = (overlay, number, scale, flip)
        if key not in self.pieces:
            image = pygame.image.load(os.path.join(PIECE_DIR, overlays.OVERLAY_FILES[overlay][number])).convert_alpha()
            if scale != 1.0:
                image = pygame.transform.smoothscale(
                    image, (max(1, round(image.get_width() * scale)), max(1, round(image.get_height() * scale))))
            if flip:
                image = pygame.transform.flip(image, True, False)
            self.pieces[key] = image
        return self.pieces[key]

    def compose_key(self, vehicle):
        """What the composed picture depends on: the vehicle, whether plates show, and every plate's numbers."""
        return (self.show_all, self.overlay, vehicle, self.show_plates, tuple(tuple(tuple(p) for p in layout) for _, layout in self.stack(vehicle)))

    def stack(self, vehicle):
        """[(overlay, working layout)] in the order they are pasted: every overlay while ALL UPGRADES is on (the game's order, as
        upgrade_data.overlays_of gives it), or just the one being edited."""
        return [(o, self.layouts.get((o, vehicle), [])) for o in (REAL if self.show_all else (self.overlay,))]

    def piece_rects(self, vehicle):
        """[(overlay, number, rect)] of every piece shown on this vehicle, in PNG pixels (the rect may stick out of the vehicle's picture)."""
        rects = []
        if self.show_plates:
            for overlay, layout in self.stack(vehicle):
                for number, x, y, scale, flip in layout:
                    try:
                        width, height = self.piece(overlay, number, scale, flip).get_size()
                    except (pygame.error, OSError, KeyError):   # a missing picture file is reported by composite()
                        continue
                    rects.append((overlay, number, pygame.Rect(x, y, width, height)))
        return rects

    def bounds(self, vehicle):
        """(left, top, right, bottom) in PNG pixels of the vehicle's picture and every piece on it: a piece that sticks out (a bumper in
        front of the vehicle) makes the drawing bigger than the PNG, so it is not cut off here."""
        image = self.base(vehicle)
        left, top, right, bottom = 0, 0, image.get_width(), image.get_height()
        for _, _, rect in self.piece_rects(vehicle):
            left, top, right, bottom = min(left, rect.left), min(top, rect.top), max(right, rect.right), max(bottom, rect.bottom)
        return left, top, right, bottom

    def overhang(self, vehicle):
        """The pieces that stick out of the vehicle's own picture, as short names ("bumper 1")."""
        image = self.base(vehicle)
        inside = pygame.Rect(0, 0, image.get_width(), image.get_height())
        return [f"{overlays.OVERLAYS[o]['short']} {number}" for o, number, rect in self.piece_rects(vehicle) if not inside.contains(rect)]

    def clipped(self, vehicle):
        """The pieces the game cuts off: those that stick out below the vehicle's picture. At the left, top and right the game makes
        the picture bigger (vehicle_rendering._overhang_of), at the bottom it adds nothing: the vehicle rests on the road by its bottom edge."""
        image = self.base(vehicle)
        return [f"{overlays.OVERLAYS[o]['short']} {number}" for o, number, rect in self.piece_rects(vehicle) if rect.bottom > image.get_height()]

    def composite(self, vehicle):
        """The vehicle with its pieces, on a canvas that covers bounds(): its top-left corner is (left, top) of bounds()."""
        key = self.compose_key(vehicle)
        if key not in self.composed:
            left, top, right, bottom = self.bounds(vehicle)
            image = pygame.Surface((right - left, bottom - top), pygame.SRCALPHA)
            image.blit(self.base(vehicle), (-left, -top))
            if self.show_plates:
                for overlay, layout in self.stack(vehicle):
                    for number, x, y, scale, flip in layout:
                        try:
                            image.blit(self.piece(overlay, number, scale, flip), (x - left, y - top))
                        except (pygame.error, OSError, KeyError) as exc:
                            self.error = f"plate {number}: {exc}"
            if len(self.composed) > 40:
                self.composed.clear()
            self.composed[key] = image
        return self.composed[key]

    def scaled_picture(self, key, image, size):
        """`image` smooth-scaled to `size`, kept for the next frames."""
        if key not in self.scaled:
            if len(self.scaled) > 300:
                self.scaled.clear()
            self.scaled[key] = pygame.transform.smoothscale(image, size) if size != image.get_size() else image
        return self.scaled[key]

    def plate_rect(self, plate):
        number, x, y, scale, flip = plate
        width, height = self.piece(self.overlay, number, scale, flip).get_size()
        return pygame.Rect(x, y, width, height)

    # ---- the lines of text above and below the picture ----------------------------------------------------------------------
    def fit_words(self, text, width):
        """`text` broken between words into lines that fit `width` pixels."""
        lines, current = [], ""
        for word in text.split(" "):
            trial = word if not current else current + " " + word
            if current and self.font.size(trial)[0] > width:
                lines.append(current)
                current = word
            else:
                current = trial
        return lines + [current]

    def wrap(self, text, width, sep=" | "):
        """`text` in as many lines as it needs to fit `width` pixels: it breaks at the separators first (a hint or a status
        item stays whole), and between words only inside an item that is wider than the window by itself."""
        lines, current = [], ""
        room = width - self.font.size(sep.rstrip())[0] - 4   # a line that breaks at a separator keeps its "|", which needs room too
        for part in text.split(sep):
            trial = part if not current else current + sep + part
            if current and self.font.size(trial)[0] > room:
                lines.append(current + sep.rstrip())
                current = part
            else:
                current = trial
        result = []
        for line in lines + [current]:
            result += self.fit_words(line, width) if self.font.size(line)[0] > width else [line]
        return result

    def status_text(self):
        """The first header line: the view, the vehicle and the state of the overlay being edited."""
        vehicle = self.vehicle
        position = f"({self.vehicles.index(vehicle) + 1}/{len(self.vehicles)})" if vehicle in self.vehicles else "(cannot have this upgrade: view only)"
        title = OVERLAY_NAMES[self.overlay]
        status = f"{ALL_TITLE}, editing {title} | " if self.show_all else f"{title} | "
        status += f"{vehicle} {position} | "
        if not self.editable:   # this upgrade does not fit the vehicle
            if vehicle in self.vehicles:   # only possible with ALL UPGRADES on (it lists every vehicle): the position text does not say it
                return status + f"{title} does not fit this vehicle: view only"
            return status.rstrip(" |")
        edited = (self.overlay, vehicle) in self.dirty
        return status + (("EDITED here" if edited else "layout from file") if self.layout or edited else "NO LAYOUT YET: press N to add plates")

    def header_lines(self, width):
        """[(text, colour)] above the picture: the status, then the selected plate or the message."""
        lines = [(line, (255, 255, 255)) for line in self.wrap(self.status_text(), width)]
        plate = self.plate()
        if plate:
            info = (f"Plate {self.selected + 1} of {len(self.layout)}: picture {plate[0]}, x {plate[1]}, y {plate[2]}, scale {plate[3]:.2f}"
                    f"{', mirrored' if plate[4] else ''} | (allowed {scale_range(self.vehicle)[0]}-{scale_range(self.vehicle)[1]})")
            lines += [(line, (255, 230, 0)) for line in self.wrap(info, width)]
        elif self.message or self.show_all:
            info = self.message or ALL_INFO
            lines += [(line, (160, 255, 160)) for line in self.wrap(info, width)]
        out = self.clipped(self.vehicle)
        if out:
            lines += [(line, (255, 170, 60)) for line in self.wrap(self.overhang_text(out), width)]
        return lines

    @staticmethod
    def overhang_text(names):
        """The warning for pieces that stick out (at most three named, so that it never grows beyond a known length)."""
        shown = ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
        return f"Sticks out below the vehicle's picture (orange box): {shown} | the game cuts that part off (it adds no room at the bottom)"

    def footer_lines(self, width):
        """[(text, colour)] below the picture, from top to bottom: an error (at most four lines), then the hotkeys. The mouse /
        zoom line is always one line and is added by draw() (its text changes every frame; its height is counted in margins)."""
        error = [(line, (255, 110, 110)) for line in self.wrap(self.error, width)[:4]] if self.error else []
        return error, [(line, (200, 220, 220)) for line in self.wrap(HINT, width)]

    def header_reserve(self, width):
        """How many header lines to keep free above the picture: enough for the longest status, the longest plate line or message and
        the longest warning that can show together at this width, whatever is showing now. The header grows and shrinks as you work
        (a message, a selected plate, a warning) and the picture must not resize each time, so its room is fixed by this."""
        if width not in self._reserve:
            longest = max(self.every, key=len)
            longest_title = max(OVERLAY_NAMES.values(), key=len)
            statuses = (f"{ALL_TITLE}, editing {longest_title} | {longest} (99/99) | NO LAYOUT YET: press N to add plates",
                        f"{ALL_TITLE}, editing {longest_title} | {longest} (99/99) | {longest_title} does not fit this vehicle: view only",
                        f"{ALL_TITLE}, editing {longest_title} | {longest} (cannot have this upgrade: view only)")
            plate = "Plate 99 of 99: picture 9, x -9999, y -9999, scale 1.10, mirrored | (allowed 0.9-1.1)"
            messages = (f"View: {ALL_TITLE}, editing {longest_title} | {longest} cannot have this upgrade: view only",
                        f"{longest} cannot have this upgrade: nothing to place or copy here. [ ] picks a vehicle that can",
                        f"View: {ALL_TITLE}, editing {longest_title} | the only overlay that fits this vehicle",
                        "Edited here: press C to copy the layout for upgrade_overlays.py", ALL_INFO)
            status = max(len(self.wrap(text, width)) for text in statuses)
            info = max(len(self.wrap(text, width)) for text in (plate,) + messages)
            warning = len(self.wrap(self.overhang_text(["engine 9", "injectors 9", "cargo 9", "x"]), width))
            self._reserve[width] = status + info + warning
        return self._reserve[width]

    def margins(self, width):
        """(height of the text above the picture, height of the text below it), in window pixels. The top is the fixed
        header_reserve (more only if the header really needs it), so it does not change while the header does."""
        line = self.font.get_linesize()
        error, hint = self.footer_lines(width - 20)
        header = max(self.header_reserve(width - 20), len(self.header_lines(width - 20)))
        return 8 + header * line + 6, (len(error) + 1 + len(hint)) * line + 10

    # ---- geometry of the window ------------------------------------------------------------------------------------------
    def view(self, screen):
        """(zoom, origin x, origin y): where the PNG's top-left corner is on the window, and how large it is drawn.
        The framing depends only on the vehicle's PNG plus a fixed margin around it (FRAME_PAD_X / FRAME_PAD_Y PNG pixels), never on
        where the pieces are, so dragging a piece out of the picture does not zoom or move the view. Zoom with the mouse wheel,
        HOME fits the window again."""
        image = self.base(self.vehicle)
        span_w, span_h = image.get_width() + 2 * FRAME_PAD_X, image.get_height() + 2 * FRAME_PAD_Y
        width, height = screen.get_size()
        margin_top, margin_bottom = self.margins(width)
        room = max(50, height - margin_top - margin_bottom)   # the height left for the picture between the text above and below
        fit = max(0.1, min((width - 20) / span_w, room / span_h))
        zoom = self.zoom or fit
        # the PNG itself (not the pieces) is centred in the free area
        return zoom, (width - image.get_width() * zoom) / 2, margin_top + (room - image.get_height() * zoom) / 2

    def to_png(self, screen, pos):
        zoom, ox, oy = self.view(screen)
        return (pos[0] - ox) / zoom, (pos[1] - oy) / zoom

    # ---- editing ----------------------------------------------------------------------------------------------------------
    @property
    def vehicles(self):
        """What [ ] steps through: every vehicle while ALL UPGRADES is on, else the vehicles the current overlay fits."""
        return self.every if self.show_all else self.vehicle_lists[self.overlay]

    @property
    def vehicle(self):
        return self.focus

    @property
    def editable(self):
        """False when the current overlay's upgrade does not fit the vehicle (nothing can be placed on it)."""
        return self.focus in self.vehicle_lists[self.overlay]

    @property
    def layout(self):
        """The layout being edited (an overlay's, for this vehicle); [] where nothing can be edited (see `editable`)."""
        return self.layouts[(self.overlay, self.focus)] if self.editable else []

    @property
    def piece_numbers(self):
        """The picture numbers the current overlay has (1-6 for the armour plating, just 1 for the cargo rack, ...)."""
        return overlays.OVERLAY_FILES[self.overlay] if self.editable else {}

    def show_focus(self):
        """A note when the vehicle you are on cannot have the current overlay's upgrade (it stays selected and is shown without that
        overlay's plates; nothing can be placed on it), else ''. [ ] still steps through the vehicles that do fit (all of them, with ALL on)."""
        if self.editable:
            return ""
        return f"{self.focus} cannot have this upgrade: view only"

    def step(self, backwards):
        """[ / ]: the next / previous vehicle this view lists after the one you are on, in the fixed order of self.every."""
        every = self.every
        here = every.index(self.focus)
        for count in range(1, len(every) + 1):
            candidate = every[(here + (-count if backwards else count)) % len(every)]
            if candidate in self.vehicles:
                self.focus = candidate
                return

    def view_message(self):
        """What the header says after A or O: the view and, if the vehicle cannot have the current overlay, a note."""
        note = self.show_focus()
        title = OVERLAY_NAMES[self.overlay]
        return (f"View: {ALL_TITLE}, editing {title}" if self.show_all else f"View: {title}") + (f" | {note}" if note else "")

    def edited(self):
        self.dirty.add((self.overlay, self.vehicle))
        self.message = "Edited here: press C to copy the layout for upgrade_overlays.py"

    def plate(self):
        return self.layout[self.selected] if self.selected is not None and self.selected < len(self.layout) else None

    def select_at(self, point):
        for number in range(len(self.layout) - 1, -1, -1):
            if self.plate_rect(self.layout[number]).collidepoint(point):
                return number
        return None

    def nudge(self, dx, dy):
        plate = self.plate()
        if plate:
            plate[1] += dx
            plate[2] += dy
            self.edited()

    def rescale(self, delta):
        plate = self.plate()
        if plate:
            low, high = scale_range(self.vehicle)
            plate[3] = round(min(high, max(low, plate[3] + delta)), 2)
            self.edited()

    def layout_text(self):
        items = [f"({n}, {x}, {y}, {s:.2f}{', True' if f else ''})" for n, x, y, s, f in self.layout]   # the same text for every overlay
        lines, current = [], f'"{self.vehicle}": ['
        indent = " " * len(current)
        for number, item in enumerate(items):
            piece = item + ("," if number < len(items) - 1 else "],")
            if len(current) + len(piece) + 1 > 120 and current.strip():
                lines.append(current.rstrip())
                current = indent
            current += piece + " "
        if not items:
            current += "],"
        lines.append(current.rstrip())
        return "\n".join(lines)

    def copy_layout(self):
        text = self.layout_text()
        print("\n" + text + "\n")
        try:
            pygame.scrap.init()
            pygame.scrap.put(pygame.SCRAP_TEXT, text.encode("utf-8"))
            self.message = "Layout copied to the clipboard (and printed in the console)"
        except Exception:   # noqa: BLE001  (no clipboard on this system: the console copy is enough)
            self.message = "Layout printed in the console (no clipboard available)"

    def key(self, event):
        shift = (event.mod | pygame.key.get_mods()) & pygame.KMOD_SHIFT
        step = 5 if shift else 1
        if event.key == pygame.K_o:
            names = list(OVERLAY_NAMES)
            here = names.index(self.overlay)
            # the next overlay whose upgrade fits this vehicle (the others would only say "view only"); if just one fits, it stays
            fitting = [names[(here + count) % len(names)] for count in range(1, len(names) + 1)
                       if self.focus in self.vehicle_lists[names[(here + count) % len(names)]]]
            self.overlay = fitting[0] if fitting else names[(here + 1) % len(names)]
            self.selected, self.drag = None, None
            self.message = self.view_message()
            if len(fitting) == 1 and fitting[0] == names[here] and self.editable:
                self.message += " | the only overlay that fits this vehicle"
        elif event.key == pygame.K_a:
            self.show_all = not self.show_all
            self.drag = None   # the selected plate (of the current overlay) stays selected: it is still there to edit
            self.message = self.view_message()
        elif event.key in (pygame.K_TAB, pygame.K_PAGEDOWN, pygame.K_PAGEUP, pygame.K_LEFTBRACKET, pygame.K_RIGHTBRACKET):
            backwards = event.key in (pygame.K_PAGEUP, pygame.K_LEFTBRACKET) or (event.key == pygame.K_TAB and shift)
            self.step(backwards)
            self.selected, self.message = None, ""
        elif event.key in (pygame.K_q, pygame.K_e) and self.layout:
            direction = -1 if event.key == pygame.K_q else 1
            self.selected = (len(self.layout) - 1 if direction < 0 else 0) if self.selected is None else (self.selected + direction) % len(self.layout)
        elif event.key == pygame.K_LEFT:
            self.nudge(-step, 0)
        elif event.key == pygame.K_RIGHT:
            self.nudge(step, 0)
        elif event.key == pygame.K_UP:
            self.nudge(0, -step)
        elif event.key == pygame.K_DOWN:
            self.nudge(0, step)
        elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self.rescale(-0.01)
        elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
            self.rescale(0.01)
        elif pygame.K_1 <= event.key <= pygame.K_9 and self.plate() and (event.key - pygame.K_0) in self.piece_numbers:
            self.plate()[0] = event.key - pygame.K_0
            self.edited()
        elif event.key in (pygame.K_n, pygame.K_c, pygame.K_r) and not self.editable:   # the overlay's upgrade does not fit this vehicle
            self.message = f"{self.vehicle} cannot have this upgrade: nothing to place or copy here. [ ] picks a vehicle that can"
        elif event.key == pygame.K_n:
            x, y = self.to_png(pygame.display.get_surface(), pygame.mouse.get_pos())
            self.layout.append([1, int(x) - 45, int(y) - 30, 1.0, False])   # picture 1 exists in every overlay; the number keys change it
            self.selected = len(self.layout) - 1
            self.edited()
        elif event.key in (pygame.K_DELETE, pygame.K_BACKSPACE) and self.plate():
            del self.layout[self.selected]
            self.selected = None
            self.edited()
        elif event.key in (pygame.K_k, pygame.K_l) and self.plate():
            other = self.selected + (-1 if event.key == pygame.K_k else 1)
            if 0 <= other < len(self.layout):
                self.layout[self.selected], self.layout[other] = self.layout[other], self.layout[self.selected]
                self.selected = other
                self.edited()
        elif event.key == pygame.K_f and self.plate():
            self.plate()[4] = not self.plate()[4]
            self.edited()
        elif event.key == pygame.K_h:
            self.show_plates = not self.show_plates
        elif event.key == pygame.K_b:
            self.outlines = not self.outlines
        elif event.key == pygame.K_g:
            self.grid = not self.grid
        elif event.key == pygame.K_HOME:
            self.zoom = None
        elif event.key == pygame.K_c:
            self.copy_layout()
        elif event.key == pygame.K_r:
            self.load_layouts(only=(self.overlay, self.vehicle))
            self.selected, self.message = None, f"{OVERLAY_NAMES[self.overlay]} layout taken from the file again"

    def mouse_down(self, screen, pos):
        point = self.to_png(screen, pos)
        self.selected = self.select_at(point)
        plate = self.plate()
        self.drag = (point[0] - plate[1], point[1] - plate[2]) if plate else None

    def mouse_move(self, screen, pos):
        plate = self.plate()
        if self.drag and plate:
            point = self.to_png(screen, pos)
            x, y = round(point[0] - self.drag[0]), round(point[1] - self.drag[1])
            if (x, y) != (plate[1], plate[2]):
                plate[1], plate[2] = x, y
                self.edited()

    # ---- drawing ---------------------------------------------------------------------------------------------------------
    def text(self, screen, string, pos, color=(255, 255, 255)):
        screen.blit(self.font.render(string, True, (0, 0, 0)), (pos[0] + 1, pos[1] + 1))
        screen.blit(self.font.render(string, True, color), pos)

    def draw(self, screen):
        screen.fill(BACKGROUND)
        vehicle = self.vehicle
        zoom, ox, oy = self.view(screen)
        base = self.base(vehicle)
        # The vehicle and every piece are scaled on their own and placed at their own position. (Scaling one composed picture made the
        # vehicle shake while a piece was dragged out of the frame: the picture's size changes, and the rounding of its scaled size
        # moved and rescaled the vehicle by a fraction of a pixel on every step.)
        base_size = (max(1, round(base.get_width() * zoom)), max(1, round(base.get_height() * zoom)))
        screen.blit(self.scaled_picture(("base", vehicle, base_size), base, base_size), (round(ox), round(oy)))
        if self.show_plates:
            for overlay, layout in self.stack(vehicle):
                for number, x, y, scale, flip in layout:
                    try:
                        piece = self.piece(overlay, number, scale, flip)
                    except (pygame.error, OSError, KeyError) as exc:
                        self.error = f"plate {number}: {exc}"
                        continue
                    size = (max(1, round(piece.get_width() * zoom)), max(1, round(piece.get_height() * zoom)))
                    picture = self.scaled_picture((overlay, number, scale, flip, size), piece, size)
                    screen.blit(picture, (round(ox + x * zoom), round(oy + y * zoom)))
        if self.outlines and self.overhang(vehicle):   # the vehicle's own picture, so you can see what sticks out of it (B hides it)
            pygame.draw.rect(screen, (255, 170, 60), (ox, oy, base.get_width() * zoom, base.get_height() * zoom), 1)

        if self.grid:
            for x in range(0, base.get_width(), 50):
                color = (60, 60, 255) if x % 100 == 0 else (130, 130, 255)
                pygame.draw.line(screen, color, (ox + x * zoom, oy), (ox + x * zoom, oy + base.get_height() * zoom))
                if x % 100 == 0:
                    self.text(screen, str(x), (ox + x * zoom + 2, oy + 2))
            for y in range(0, base.get_height(), 50):
                color = (255, 60, 60) if y % 100 == 0 else (255, 150, 150)
                pygame.draw.line(screen, color, (ox, oy + y * zoom), (ox + base.get_width() * zoom, oy + y * zoom))
                if y % 100 == 0:
                    self.text(screen, str(y), (ox + 2, oy + y * zoom + 2))
        if self.show_plates:
            for number, plate in enumerate(self.layout):
                rect = self.plate_rect(plate)
                box = pygame.Rect(ox + rect.x * zoom, oy + rect.y * zoom, rect.w * zoom, rect.h * zoom)
                if number == self.selected:
                    pygame.draw.rect(screen, (255, 230, 0), box, 2)
                elif self.outlines:
                    pygame.draw.rect(screen, (255, 255, 255), box, 1)
                if self.outlines or number == self.selected:
                    self.text(screen, f"{number + 1}", (box.x + 3, box.y + 2), (255, 230, 0) if number == self.selected else (255, 255, 255))

        width, height = screen.get_size()
        line = self.font.get_linesize()
        for number, (string, color) in enumerate(self.header_lines(width - 20)):
            self.text(screen, string, (10, 8 + number * line), color)
        error, hint = self.footer_lines(width - 20)   # bottom block, from the top: error, mouse / zoom, hotkeys
        y = height - (len(error) + 1 + len(hint)) * line - 6
        for string, color in error:
            self.text(screen, string, (10, y), color)
            y += line
        mx, my = self.to_png(screen, pygame.mouse.get_pos())
        self.text(screen, f"mouse x {int(mx)}, y {int(my)}   zoom {zoom:.2f}", (10, y), (255, 255, 255))
        y += line
        for string, color in hint:
            self.text(screen, string, (10, y), color)
            y += line


def main():
    pygame.init()
    pygame.display.set_caption("Overlay viewer - THE LAST CONVOY")
    screen = pygame.display.set_mode((1100, 520), pygame.RESIZABLE)
    viewer = Viewer(sys.argv[1] if len(sys.argv) > 1 else None, sys.argv[2] if len(sys.argv) > 2 else None)
    pygame.key.set_repeat(300, 30)
    clock = pygame.time.Clock()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            screen = pygame.display.get_surface()
            if event.type == pygame.KEYDOWN:
                viewer.key(event)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                viewer.mouse_down(screen, event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                viewer.drag = None
            elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
                viewer.mouse_move(screen, event.pos)
            elif event.type == pygame.MOUSEWHEEL:
                zoom = viewer.view(screen)[0]
                viewer.zoom = min(4.0, max(0.2, zoom * 1.1 ** event.y))
        viewer.check_file()
        viewer.draw(pygame.display.get_surface())
        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()

"""Window management: creates and manages the game window, resizing, fullscreen,
desktop-size detection and DPI-awareness handling."""

import os
import sys

import pygame

import settings_store
from platform_web import (IS_WEB, fullscreen_state, install_leave_guard, set_browser_fullscreen,
                          stretch_canvas_to_page, viewport_size)


MIN_SIZE = (640, 480) # the smallest window
WEB_MIN_SIZE = MIN_SIZE      # browser build: the smallest drawing surface the page may zoom down to. Not below MIN_SIZE: the
                             # layouts never go below it (calculate_layout clamps), so a smaller surface cuts the screen off

WINDOWED_SIZE = None              # the window size to come back to when fullscreen ends
window_fullscreen = False         # the mode the window is in now (game.fullscreen is the mode that is wanted)
WEB_WHOLE_ZOOM_ONLY = True        # browser build: only whole-number zoom (sharp text). False: quarter steps (bigger, but blurry)
_web_frames = 0                   # web only: frames seen by fit_web_viewport (re-applies the canvas styles now and then)


DPI_AWARE = True   # desktop Windows: draw in real screen pixels (no blurry OS enlargement). False: Windows enlarges the window itself


def enable_dpi_awareness():
    """Windows desktop build: ask for real-pixel window coordinates, so Windows no longer enlarges (and blurs) the
    window on scaled screens (125 %, 150 % ...). Call before pygame.init() and before the window exists. Returns the
    screen's scale factor (1.0 = 100 %), which the caller multiplies the default window size by: this is what made the
    window tiny when the awareness was tried before. Does nothing (returns 1.0) in the browser, on other systems, when
    DPI_AWARE is False or when anything goes wrong."""
    if sys.platform != "win32" or IS_WEB or not DPI_AWARE:
        return 1.0

    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor (Windows 8.1+)
        except (AttributeError, OSError):
            ctypes.windll.user32.SetProcessDPIAware()       # older Windows
        scale = 1.0
        try:
            scale = ctypes.windll.user32.GetDpiForSystem() / 96.0       # Windows 10 1607+
        except (AttributeError, OSError):
            try:
                scale = ctypes.windll.shcore.GetScaleFactorForDevice(0) / 100.0
            except (AttributeError, OSError):
                pass
        return max(1.0, min(3.0, scale))
    except Exception:
        return 1.0


def initialize_windowed_size(width, height):
    """Set the windowed size to the game's default dimensions."""
    global WINDOWED_SIZE
    WINDOWED_SIZE = [width, height]


def desktop_size():
    """Return the desktop size, or None if pygame cannot determine it."""
    try:
        sizes = pygame.display.get_desktop_sizes() if hasattr(
            pygame.display, "get_desktop_sizes"
        ) else []

        if sizes:
            return tuple(sizes[0])

        info = pygame.display.Info()
        if info.current_w > 0 and info.current_h > 0:
            return info.current_w, info.current_h

    except pygame.error:
        pass

    return None


def window_fills(surface, size):
    """Check that the pygame surface and OS window have the same size."""
    if surface is None or tuple(surface.get_size()) != tuple(size):
        return False

    if hasattr(pygame.display, "get_window_size"):
        try:
            return tuple(pygame.display.get_window_size()) == tuple(size)
        except pygame.error:
            return True

    return True


def move_window_to_origin():
    """Move a borderless window to the top-left of the screen."""
    try:
        from pygame._sdl2.video import Window
        Window.from_display_module().position = (0, 0)
    except Exception:
        pass


def open_fullscreen():
    """Open fullscreen at the desktop's resolution, with a borderless fallback."""
    size = desktop_size()

    if size is None:
        raise pygame.error("desktop size unknown")

    try:
        surface = pygame.display.set_mode(size, pygame.FULLSCREEN)

        if window_fills(surface, size):
            return surface

    except pygame.error:
        pass

    previous = os.environ.get("SDL_VIDEO_WINDOW_POS")
    os.environ["SDL_VIDEO_WINDOW_POS"] = "0,0"

    try:
        surface = pygame.display.set_mode(size, pygame.NOFRAME)
    finally:
        if previous is None:
            os.environ.pop("SDL_VIDEO_WINDOW_POS", None)
        else:
            os.environ["SDL_VIDEO_WINDOW_POS"] = previous

    move_window_to_origin()

    if window_fills(surface, size):
        return surface

    raise pygame.error("fullscreen window does not fill the screen")


def open_windowed():
    """Restore the resizable window, respecting minimum and desktop dimensions."""
    width, height = WINDOWED_SIZE

    width = max(MIN_SIZE[0], int(width))
    height = max(MIN_SIZE[1], int(height))

    desktop = desktop_size()

    if desktop:
        width = min(width, max(MIN_SIZE[0], desktop[0]))
        height = min(height, max(MIN_SIZE[1], desktop[1]))

    return pygame.display.set_mode((width, height), pygame.RESIZABLE)


def fit_web_viewport(surface):
    """Browser only: make the drawing surface the same shape as the page's viewport (zoomed by a whole number, see WEB_MIN_SIZE).

    pygbag scales the canvas to fit the page while keeping the surface's aspect ratio, so a surface whose shape differs
    from the page leaves grey bars. Matching the surface to the viewport removes them; the layout code already adapts
    to any size. Returns the surface to draw on (a new one only when the size changed). No-op on the desktop."""
    if not IS_WEB:
        return surface

    wanted = viewport_size()
    if wanted is None:
        return surface

    global _web_frames
    _web_frames += 1

    # A big browser window (1920 x 1080 and more) would make the text and sprites look tiny and every frame slow to draw.
    # So the game draws on a smaller surface, `zoom` times smaller than the page, and the browser scales the canvas up to
    # fill the page (stretch_canvas_to_page, nearest-neighbour so the pixel art and text stay sharp). The zoom aims at a
    # surface that is a WHOLE number of times smaller than the page when the page is big enough for 2x or more (every pixel
    # the same size: sharp), the biggest whole zoom that keeps the surface at least WEB_MIN_SIZE. A page too short for 2x
    # (a windowed browser on a 1080p screen) gets the biggest zoom in quarter steps instead, at least 1; the pixels are then
    # slightly uneven, but everything is bigger. Browser fullscreen (F11) gives the sharp whole-number zoom.
    room = min(wanted[0] / WEB_MIN_SIZE[0], wanted[1] / WEB_MIN_SIZE[1])
    if WEB_WHOLE_ZOOM_ONLY:
        zoom = max(1, int(room))   # every art pixel the same size on screen: no resampling blur
    else:
        zoom = int(room) if room >= 2 else max(1.0, int(room * 4) / 4)
    wanted = (max(MIN_SIZE[0], round(wanted[0] / zoom)), max(WEB_MIN_SIZE[1], round(wanted[1] / zoom)))
    if surface is not None and tuple(surface.get_size()) == wanted:
        if _web_frames % 60 == 0:
            stretch_canvas_to_page()   # the page's own script may restyle the canvas: put it back about once a second
        return surface

    try:
        surface = pygame.display.set_mode(wanted, pygame.RESIZABLE)
    except pygame.error:
        surface = pygame.display.get_surface() or surface

    stretch_canvas_to_page()   # the canvas's box on the page follows the new surface size
    try:   # TEMPORARY check of which build is live: the tab title starts with the zoom and the surface size
        pygame.display.set_caption("[v2.87 %gx zoom, %dx%d] The Last Convoy" % (zoom, wanted[0], wanted[1]))
    except Exception:
        pass
    return surface


def set_window_mode(surface, fullscreen):
    """Switch window mode and return the resulting surface and actual mode."""
    global WINDOWED_SIZE, window_fullscreen

    if fullscreen == window_fullscreen:
        return surface, window_fullscreen

    if IS_WEB:
        # In the browser the canvas is already sized by the page; fullscreen is the browser's own Fullscreen API, asked for
        # through the page (pygame's toggle_fullscreen does nothing in pygbag, and the game window swallows the real F11).
        # It needs a recent click or key press, which the click on FULLSCREEN or the F11 press that got us here counts as;
        # main.py follows the browser's real state afterwards (platform_web.fullscreen_state), so a refusal or the player
        # leaving with ESC puts the setting right again.
        if set_browser_fullscreen(fullscreen):
            window_fullscreen = fullscreen
        return pygame.display.get_surface() or surface, window_fullscreen

    try:
        if fullscreen:
            if surface is not None and not window_fullscreen:
                WINDOWED_SIZE[:] = surface.get_size()

            surface = open_fullscreen()

        else:
            surface = open_windowed()

        window_fullscreen = fullscreen

    except pygame.error:
        if fullscreen:          # fullscreen failed part-way: make sure a normal window is open again
            try:
                surface = open_windowed()
            except pygame.error:
                surface = pygame.display.get_surface() or surface

            window_fullscreen = False

    return surface, window_fullscreen


def create(width, height):
    """Start pygame and open the game window; returns its surface. Called once, by main.setup().

    (width, height) is the default windowed size (layout.WIDTH x HEIGHT). On the Windows desktop build it is multiplied by
    the screen's scale factor (enable_dpi_awareness), so the window is as big on screen as before, just sharp. In the
    browser the surface starts at the page's size, not the default one."""
    dpi = enable_dpi_awareness()   # Windows: real pixels instead of an OS-enlarged (blurry) window; 1.0 elsewhere
    start = (round(width * dpi), round(height * dpi))
    initialize_windowed_size(*start)
    if IS_WEB:
        # In the browser the audio is mixed on the same thread as the game, so a slow frame can starve a small buffer
        # and crackle. A bigger buffer rides those out (a little more delay on sound effects, which is fine here).
        pygame.mixer.pre_init(44100, -16, 2, 4096)
    else:
        pygame.mixer.pre_init(48000, -16, 2)   # desktop: match the Windows output format (48000 Hz)
    pygame.init()
    if IS_WEB:
        install_leave_guard()   # the "Leave site?" dialog freezes the page: silence the audio while it is open
    surface = pygame.display.set_mode(start, pygame.RESIZABLE)
    pygame.display.set_caption("The Last Convoy \u2014 Prototype")
    return fit_web_viewport(surface)   # browser: start at the page's size, not the default width x height


def sync_fullscreen(game, surface, save=True):
    """Bring the window into the mode the game wants (game.fullscreen: the settings toggle or F11). Call once per frame.

    Returns (surface, changed). changed is True when the window mode was switched, so the caller can reset the mouse
    cursor (app.cursor.reset_cursor): the new window starts with the default one. game.fullscreen is set back to the
    real mode afterwards (it stays as it was if the switch failed), and the result is saved to the settings file unless
    save is False (the start-up call: the saved setting is what was just applied)."""
    if game.fullscreen == window_fullscreen:
        return surface, False
    surface, _ = set_window_mode(surface, game.fullscreen)
    game.fullscreen = window_fullscreen
    if save:
        settings_store.set_fullscreen(window_fullscreen)
    return surface, True


def sync_web(game, surface):
    """Browser only, once per frame: follow the page's size (no grey bars) and the browser's own fullscreen state (F11 /
    the FULLSCREEN setting / ESC), which wins over the game's setting. Returns the surface to draw on. No-op on the desktop."""
    if not IS_WEB:
        return surface
    surface = fit_web_viewport(surface)
    real = fullscreen_state()
    if real is not None and real != window_fullscreen:
        set_fullscreen_flag(real)
        game.fullscreen = real
    return surface


def set_fullscreen_flag(value):
    """Record the mode the window is really in, without switching it (the browser changed it by itself)."""
    global window_fullscreen
    window_fullscreen = value


def handle_resize(event, surface):
    """A VIDEORESIZE event: returns the surface to draw on, and the caller recalculates its layout from it.

    In fullscreen the desktop-sized window stays as it is (set_mode would end fullscreen); only the surface pygame now
    reports is picked up, so drawing and window size can never disagree. Otherwise the window is resized, never below
    MIN_SIZE."""
    if window_fullscreen:
        return pygame.display.get_surface() or surface
    return pygame.display.set_mode((max(MIN_SIZE[0], event.w), max(MIN_SIZE[1], event.h)), pygame.RESIZABLE)

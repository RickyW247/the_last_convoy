"""The convoy screen's layout: window size, scene-art fractions and calculate_layout (no pygame).

Every other screen builds on calculate_layout()'s margin, gap, HUD rectangle and text factor k (see textscale.py).
"""
import random

from textscale import text_k, tpx

from .geometry_layout import button_min_h, label_width


# WIDTH x HEIGHT is the size the window opens at. It is also the coordinate space of the NODES "pos" values.
WIDTH, HEIGHT, FPS = 1000, 680, 60

# The compact convoy screen keeps at least this much height for the actions + minimap row (three button rows), for the
# default text; calculate_layout multiplies it by k.
COMPACT_LOWER_MIN_H = 172

# The wide layout needs a window at least this wide AND at least this much wider than tall. A squarer window (for example
# about 1500 x 1040) gets the compact layout instead, because the wide one leaves the lower row too tall to fill well.
WIDE_MIN_WIDTH = 1350
WIDE_MIN_ASPECT = 1.55

# Wide layout: the CURRENT STOP info panel is the left column under the HUD, as wide as the HUD's identity block (its
# title, location and day), so it ends just before the HUD's stat bars. This is that width as a share of the space between
# the margins; raise it if the panel ends too early, lower it if it runs under the stat bars.
INFO_HUD_SHARE = 0.245
# Wide layout, action buttons: two rows of (header, three buttons), see "action_grid" in calculate_layout. The compact layout
# has the same groups as two columns of (header, three buttons) in the same "action_grid" shape.
ACTION_GRID_COLS = 4
# Wide layout: the action buttons grow to fill their panel up to this height (default text; multiplied by k). Raise it for
# taller buttons, lower it for shorter ones (the least is 30, the label's own minimum).
ACTION_ROW_MAX_H = 88

# Legacy minimap coordinates, no longer used by any screen (kept so that old imports keep working).
MINI_CARD = (556, 520, 412, 128)
MINI_SCALE = 0.36

# The convoy scene art (vehicles, labels, zombies) is placed as fractions of the scene rectangle, so it follows
# the scene wherever the layout puts it. The fractions were measured on the 964 x 270 title-screen scene at
# (18, 125), where the art was first drawn in absolute pixels.
SCENE_REF_W, SCENE_REF_H = 964, 270
SCENE_BASELINE = (343 - 125) / SCENE_REF_H    # where the vehicle wheels rest on the road
SCENE_LABEL_Y = (356 - 125) / SCENE_REF_H     # top of the vehicle name label
SCENE_BAR_Y = (375 - 125) / SCENE_REF_H       # vehicle health bar
ZOMBIE_Y_MIN = (300 - 125) / SCENE_REF_H      # zombie feet: farthest from the camera ...
ZOMBIE_Y_MAX = (334 - 125) / SCENE_REF_H      # ... and nearest to it

# Fixed background-zombie positions as (x, y) fractions of the scene rectangle, easternmost first.
_zombie_rng = random.Random(7)
_zombie_pixels = sorted(
    ((_zombie_rng.randint(690, 960), _zombie_rng.randint(300, 334))
     for _ in range(18)),
    key=lambda slot: -slot[0],
)
ZOMBIE_SLOTS = [((x - 18) / SCENE_REF_W, (y - 125) / SCENE_REF_H) for x, y in _zombie_pixels]


def _menu_rect(width, margin, top, k, right_inset, top_inset, base_w, base_h):
    """The HUD's MENU button: the sizes for the default text, but never narrower than its label ("MENU", 4 characters of
    body text: label_width(4)) or lower than a button needs (button_min_h). The right edge stays where it was, so a wider
    button grows to the left. Buttons cut a label that does not fit, so too narrow a button would show nothing."""
    w = max(tpx(base_w, k), label_width(4))
    h = max(tpx(base_h, k), button_min_h())
    right = width - margin - tpx(right_inset - base_w, k)   # the right edge of the original rectangle
    return (right - w, top + tpx(top_inset, k), w, h)


def calculate_layout(width, height):
    """Return responsive panel rectangles as (x, y, width, height) tuples, and "k": the text factor of this window
    (1.0 for the default text; every row that holds text is multiplied by it). A new dict on every call."""
    width = max(640, int(width))
    height = max(480, int(height))
    k = text_k(width, height)

    margin = max(12, min(22, width // 65))
    gap = max(8, min(16, width // 100))
    hud_h = min(104, max(88, height * 0.15)) * k
    top = margin
    content_top = top + hud_h + gap
    bottom = height - margin

    # Wide mode requires enough horizontal space and a useful centre panel.
    wide = width >= WIDE_MIN_WIDTH and width / height >= WIDE_MIN_ASPECT

    if wide:
        # Left column: the info panel. Right of it the scene, out to the right margin. Below both: on the left the
        # events bar with the actions under it (two rows of header + three buttons), on the right the 16:9 minimap.
        inner_w = width - 2 * margin
        pad = 10
        cell_gap = tpx(10, k)
        row_min, row_max = tpx(30, k), tpx(ACTION_ROW_MAX_H, k)
        events_min = max(40, tpx(60, k))
        lower_min = events_min + gap + 2 * row_min + cell_gap + 2 * pad

        info_w = int(min(max(inner_w * INFO_HUD_SHARE, 240), inner_w * 0.35))
        scene_x = margin + info_w + gap
        scene_w = max(200, width - margin - scene_x)
        scene_h = max(90, min(scene_w * 0.30, height * 0.50))
        scene_h = int(min(scene_h, bottom - content_top - gap - lower_min))
        scene_h = max(60, scene_h)

        scene = (scene_x, content_top, scene_w, scene_h)
        info = (margin, content_top, info_w, scene_h)

        lower_y = content_top + scene_h + gap
        lower_h = max(60, bottom - lower_y)

        # The minimap keeps 16:9 and is as tall as the whole lower row, unless that would make it too wide. The events bar
        # and the actions panel together are exactly as tall as the minimap, so the bottom of the actions panel always
        # lines up with the bottom of the minimap.
        mini_w = max(100, min(int(lower_h * 16 / 9), int(inner_w * 0.42)))
        mini_h = max(1, min(lower_h, int(mini_w * 9 / 16)))
        mini_x = width - margin - mini_w
        minimap = (mini_x, lower_y, mini_w, mini_h)

        left_w = max(200, mini_x - gap - margin)

        # The events bar is the smaller part (about 30% of the row, never under events_min); the actions panel gets the
        # rest, and its two rows of buttons grow to fill it (up to row_max).
        events_h = max(events_min, int(mini_h * 0.30))
        events_h = min(events_h, max(40, mini_h - gap - (2 * row_min + cell_gap + 2 * pad)))
        actions_h = max(1, mini_h - gap - events_h)
        row_h = max(row_min, min(row_max, (actions_h - 2 * pad - cell_gap) // 2))
        events = (margin, lower_y, left_w, events_h)
        actions_y = lower_y + events_h + gap
        sidebar = (margin, actions_y, left_w, actions_h)   # the panel behind the action rows; its bottom is the minimap's

        cell_w = max(1, (left_w - 2 * pad - (ACTION_GRID_COLS - 1) * cell_gap) // ACTION_GRID_COLS)
        grid_h = 2 * row_h + cell_gap
        grid_y = actions_y + max(0, (sidebar[3] - grid_h) // 2)
        action_grid = tuple(
            tuple((margin + pad + col * (cell_w + cell_gap), grid_y + row * (row_h + cell_gap), cell_w, row_h)
                  for col in range(ACTION_GRID_COLS))
            for row in range(2)
        )   # action_grid[row][0] is the row's header, [1:] its three buttons

        menu = _menu_rect(width, margin, top, k, 74, 8, 62, 30)
        hud = (margin, top, width - 2 * margin, hud_h)

        return {
            "mode": "wide",
            "k": k,
            "width": width,
            "height": height,
            "margin": margin,
            "gap": gap,
            "hud": hud,
            "menu": menu,
            "sidebar": sidebar,
            "scene": scene,
            "events": events,
            "minimap": minimap,
            "info": info,
            "actions": sidebar,
            "action_grid": action_grid,
        }

    # Compact layout: convoy, horizontal event strip, then actions + minimap.
    inner_w = width - 2 * margin
    scene_w = inner_w
    scene_h = scene_w * 3 / 10

    # Reserve enough space below the scene for events and the bottom panels.
    available_h = bottom - content_top
    events_h = min(tpx(64, k), max(tpx(40, k), int(available_h * 0.12)))
    # The scene takes whatever the event strip and the (three-row) actions + minimap panel do not need.
    scene_room = available_h - events_h - 2 * gap - tpx(COMPACT_LOWER_MIN_H, k)
    scene_h = min(scene_h, max(80, available_h * 0.39, scene_room))
    scene_h = int(scene_h)

    scene = (margin, content_top, scene_w, scene_h)
    events_y = scene[1] + scene[3] + gap

    # The bottom area shares the remaining height between actions and minimap.
    lower_y = events_y + events_h + gap
    lower_h = max(50, bottom - lower_y)
    actions_w = int((inner_w - gap) * 0.54)
    mini_w = inner_w - gap - actions_w
    mini_h = int(min(mini_w * 9 / 16, lower_h))

    events = (margin, events_y, inner_w, events_h)
    actions = (margin, lower_y, actions_w, lower_h)

    # Action buttons: the same groups as the wide layout (ACTIONS, MANAGEMENT), but as two COLUMNS instead of two rows.
    # action_grid[col][0] is the column's header, [1:] its three buttons from top to bottom.
    pad = 8
    cell_gap = 6
    head_h = tpx(20, k)
    row_h = max(1, (lower_h - 2 * pad - head_h - 3 * cell_gap) // 3)
    col_w = max(1, (actions_w - 2 * pad - cell_gap) // 2)
    action_grid = tuple(
        tuple(
            (margin + pad + col * (col_w + cell_gap),
             lower_y + pad + (0 if line == 0 else head_h + cell_gap + (line - 1) * (row_h + cell_gap)),
             col_w,
             head_h if line == 0 else row_h)
            for line in range(4)
        )
        for col in range(2)
    )
    minimap = (
        margin + actions_w + gap,
        lower_y,
        mini_w,
        mini_h,
    )

    hud = (margin, top, inner_w, hud_h)
    menu = _menu_rect(width, margin, top, k, 70, 7, 58, 28)

    return {
        "mode": "compact",
        "k": k,
        "width": width,
        "height": height,
        "margin": margin,
        "gap": gap,
        "hud": hud,
        "menu": menu,
        "scene": scene,
        "events": events,
        "actions": actions,
        "minimap": minimap,
        "sidebar": actions,
        "action_grid": action_grid,
        "info": None,
    }

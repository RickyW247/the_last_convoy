"""THE SIZE CONSTANTS OF THE LAYOUT: which text size each text element uses, the gaps between lines and sections, and the
maximum sizes of buttons, cards and icons. Edit this file to change them (restart the game afterwards).
(This file used to be text_sizes.py, which now only re-exports it, so old `import text_sizes` lines still work.)

THREE TABLES: ROLES / ELEMENTS (text sizes, below), GAPS (line and section spacing) and SIZES (box sizes, last).

TEXT SIZES. 
Sizes are pixel-font sizes AT THE NORMAL TEXT-SIZE SETTING: 8, 16, 24, 32 or 40. The text-size setting then moves every
element by the same number of steps (Small: one step down, Large: one up, Extra large: two up; never below 8 or above 40), so
the elements keep their sizes relative to each other whatever the setting.

1. ROLES gives a name to a size. Change a role here and every element that uses it changes with it.
2. ELEMENTS says which role each text element uses. A value can be
       "body"       a role from ROLES
       16           a size written out: 8, 16, 24, 32 or 40
   Elements are named  screen.part  (for example "settings.note"). A name that is missing here uses "body" and prints one
   warning, so a typo shows up in the console.

Text that is too long for its box is cut with "..." at its size: the size never changes to make text fit.

LINE SPACING is in the second table, GAPS (further down): the extra pixels between the lines of an element, at the Normal
setting, before the text-size factor k is applied (the code multiplies them with tpx(line_gap("name"), k), so they grow with the
setting). A name that is missing there uses 4 and prints one warning. Where a layout fixes the height of a box, a bigger gap
makes the text lose a line instead of overflowing (text never changes size), so raise them in small steps.
"""

ROLES = {
    "small": 8,       # hints, notes, details
    "body": 16,       # buttons, labels, most text
    "heading": 24,    # screen and popup titles
    "title": 32,      # the game's name
}

ELEMENTS = {
    # ---- every screen -------------------------------------------------------------------------------------------
    "button": "body",                  # the label of every button (a button given its own font keeps it)
    "heading": "heading",              # the title row of a screen or popup (PAUSED, SETTINGS, HIGHWAY MAP ...)

    # ---- title screen -------------------------------------------------------------------------------------------
    "title.game_title": "title",       # THE LAST CONVOY
    "title.tagline": "body",           # the yellow line under the scene
    "title.hint": "small",             # the key hint at the bottom
    "title.button": "body",            # PLAY and LOAD GAME

    # ---- lore screen --------------------------------------------------------------------------------------------
    "lore.heading": "heading",        # the story's title, centred and yellow
    "lore.text": "heading",               # the story (a long story is cut at the bottom of its box)
    "lore.hint": "small",              # Press SPACE to skip / ENTER to continue

    # ---- difficulty screen --------------------------------------------------------------------------------------
    "difficulty.subtitle": "body",
    "difficulty.card_name": "heading", # EASY / NORMAL / HARD at the top of a card
    "difficulty.stats": "body",        # Food & water use x1.0 ...
    "difficulty.blurb": "body",       # the sentence under the stats, and CURRENT
    "difficulty.notes": "body",       # the two notes under the cards
    "difficulty.hint": "small",        # the key hint (new-game step)

    # ---- settings screen ----------------------------------------------------------------------------------------
    "settings.section": "body",        # DISPLAY & SOUNDS, GAMEPLAY & CONTROLS, ACCESSIBILITY
    "settings.label": "body",          # Music volume, Text size ...
    "settings.note": "body",           # the line with both volumes as percentages

    # ---- save / load page ---------------------------------------------------------------------------------------
    "saves.heading": "heading",       # SAVE / LOAD
    "saves.slot": "body",             # a slot's title and what is saved in it
    "saves.note": "body",             # the line under the slots: the last save message, or "Pick a slot to save to or load from."

    # ---- highway map screen -------------------------------------------------------------------------------------
    "map.heading": "heading",         # HIGHWAY MAP
    "menu.heading": "heading",        # PAUSED / MENU (ui/screens.py draw_menu_screen)
    "map.subtitle": "body",           # the line under HIGHWAY MAP (a shorter wording is used in a narrow window)

    # ---- ending popup -------------------------------------------------------------------------------------------
    "end.title": "heading",             # YOU ESCAPED! / CONVOY LOST
    "end.reason": "body",
    "end.journey_heading": "body",     # YOUR JOURNEY
    "end.stats": "body",                # Days survived ...
    "end.achievement_note": "body",    # ACHIEVEMENT COMPLETED: ...
    "end.hint": "small",                # the key hint at the bottom of the popup

    # ---- survivors screen ---------------------------------------------------------------------------------------
    "survivors.subtitle": "body",      # People travelling with your convoy.
    "survivors.total": "body",         # TOTAL SURVIVORS: 12
    "survivors.conditions": "body",   # the three cells: hunger, thirst, injury (a narrow cell uses a shorter wording)
    "survivors.heading": "body",       # NAME / GENDER / AGE / VEHICLE
    "survivors.row": "body",           # the table rows (a cell too wide for its column is cut with ...)
    "survivors.footer": "body",        # Showing 1-8 of 12 / PAGE 1/2

    # ---- missions screen ----------------------------------------------------------------------------------------
    "missions.subtitle": "body",
    "missions.page": "body",           # PAGE 1/2
    "missions.card_title": "body",    # a mission card's title
    "missions.card_text": "body",     # status, objectives, Objectives: a/b, the Requires: hint

    # ---- both list screens --------------------------------------------------------------------------------------
    "list.notice": "body",            # 'manager is not connected' (only seen if something is broken)

    # ---- convoy screen (ui/convoy_ui.py) ------------------------------------------------------------------------
    "convoy.vehicle_label": "body",   # a vehicle's name under it, and the "2+" counts at the scene's edges (cut with ... if too wide)
    "convoy.front_hint": "body",      # FIRST BONUS: +3 DEF / IF FIRST: +8 DEF above a vehicle
    "convoy.control": "body",         # the selected vehicle's [<] [>] [i] buttons
    "convoy.caption": "body",         # WEST <---, CONVOY ON THE ROAD, WEATHER: ... on the scene
    "convoy.events": "body",           # the RECENT EVENTS log
    "convoy.events_tag": "body",       # the HISTORY [H] tag in the log's corner
    "convoy.info_heading": "body",    # CURRENT STOP
    "convoy.info_name": "body",        # the stop's name (up to two lines)
    "convoy.info_site": "body",       # a site's name (green)
    "convoy.info_detail": "body",     # a site's description
    "convoy.action_header": "body",    # ACTIONS / MANAGEMENT

    # ---- HUD (ui/hud_ui.py) -------------------------------------------------------------------------------------
    "hud.title": "heading",             # THE LAST CONVOY (left block; dropped, never cut, when it does not fit)
    "hud.location": "body",            # LOCATION: ... (one line, or two when the first is not enough)
    "hud.day": "body",                  # DAY 12
    "hud.label": "body",                # the label over every stat bar: FUEL, CONVOY HP, HORDE, CARGO, SURVIVORS
    "hud.icon_letter": "body",          # the letter shown when a background has no icon file
    "hud.tooltip": "small",             # BACKGROUND under the icon while hovered

    # ---- upgrade screen (upgrade_screen.py) -------------------------------------------------------------------
    "upgrade.heading": "heading",     # UPGRADE VEHICLE: <vehicle name>
    "upgrade.table_head": "body",     # the heading row of the table: UPGRADE / EFFECT / COST
    "upgrade.row": "body",            # the table cells (a name or effect may wrap to a second line; the cost stays on one)
    "upgrade.page": "body",           # Page 1 / 3 between the PREVIOUS and NEXT buttons
    "upgrade.status": "body",         # the two lines under the table: what is selected and its cost, then why it can't be installed (or that it can)
    "upgrade.card_name": "body",      # the vehicle's name at the top of the card
    "upgrade.card_text": "body",      # the upgrade's description and its stat changes (the last visible line is cut with ... if there is no room)
    "upgrade.preview": "body",        # the PREVIEW tag on the picture

    # ---- vehicles screen (vehicles_screen.py) -----------------------------------------------------------------
    "vehicles.heading": "heading",    # VEHICLE MANAGEMENT
    "vehicles.subtitle": "body",      # Select a vehicle to upgrade or abandon it ... (a shorter wording when narrow)
    "vehicles.summary": "body",       # the convoy totals box: the 8 cells for the whole convoy
    "vehicles.table_head": "body",    # the heading row of the table: VEHICLE / STATUS / SPD / HP ...
    "vehicles.row": "body",           # the table cells (a vehicle name uses its short form when the full one is too wide)
    "vehicles.tooltip": "body",       # the popup naming a stat (SPD -> Speed) while the mouse is on a column heading
    "vehicles.page": "body",          # Page 1 / 2 between the PREV and NEXT buttons
    "vehicles.card_name": "body",     # the selected vehicle's name at the top of the card (short form if too wide)
    "vehicles.card_role": "body",     # what the vehicle is for, under the name (2-3 lines; dropped when the card has no room)
    "vehicles.card_ability": "body",  # the vehicle's special ability: its name and effect (green when owned, grey when not)
    "vehicles.card_status": "body",   # NOT OWNED / OWNED / OWNED +2 (upgrades installed)
    "vehicles.card_detail": "body",   # Health 80/100 with its bar, or the recovery cost and "Starts at 70% health."
    "vehicles.card_stats": "body",    # the key stats under the picture (upgraded values are coloured)
    "vehicles.status": "body",        # the two lines at the bottom: Selected: ... | Scrap: n, then what can be done with it or why not

    # ---- history screen (history_screen.py) -------------------------------------------------------------------
    "history.heading": "heading",     # EVENT HISTORY
    "history.row": "body",            # the messages and their "Day 8 - <place>" group headers
    "history.subtitle": "body",       # Everything that happened this run, newest first.
    "history.footer": "body",         # Rows 1-9 of 40
    "history.hint": "small",          # the key hint (Wheel / PgUp / PgDn ... Esc: back)

    # ---- instructions screen (instructions_screen.py) ---------------------------------------------------------
    "instructions.title": "heading",  # INSTRUCTIONS, at the top left of the page
    "instructions.heading": "body",     # the page headings (MISSION, CONTROLS ...)
    "instructions.text": "body",      # the page text (a long page drops its grey secondary paragraphs first, then scrolls)
    "instructions.hint": "small",      # the scroll key hint in the title row (only shown when the page scrolls and there is room)
    "instructions.page": "body",      # Page 1 / 5, at the top right

    # ---- background screen (ui/background_screen.py; also the read-only YOUR BACKGROUND screen) -----------------
    "background.heading": "heading",   # CHOOSE YOUR BACKGROUND / YOUR BACKGROUND
    "background.card_name": "body",    # the chosen background's name in the details box
    "background.details": "body",     # the blurb and every block's text (8 px at Normal)
    "background.label": "body",       # STARTING VEHICLES, BACKGROUND ABILITY ... above each block
    "background.hint": "small",        # the key hint and the placeholder note

    # ---- credits screen (ui/credits_screen.py, credits_items.py) ------------------------------------------------
    "credits.heading": "heading",
    "credits.section": "body",         # the section headings (Music, Sound effects (CC0) ...)
    "credits.text": "body",            # the credit lines and links
    "credits.page": "body",            # Page 1 / 3
    "credits.hint": "small",           # PgUp / PgDn: turn page

    # ---- achievements screen (ui/achievements_screen.py, layout/achievements_layout.py) -------------------------
    "achievements.heading": "heading",
    "achievements.subtitle": "body",   # "5 of 24 completed", and the "not connected" line
    "achievements.card_title": "body", # a card's name and its status (COMPLETED, 2/3 ...)
    "achievements.card_text": "body",  # description, reward, date earned, and the empty-list line
    "achievements.page": "body",

    # ---- highway map drawing (ui/map_system.py, layout/map_layout.py) --------------------------------------------
    "map.stop_label": "small",         # a stop's name on the map
    "map.stop_tag": "body",            # the 1, 2, M ... (or X / !) inside a stop's circle
    "map.convoy_label": "small",       # CONVOY and HORDE: ... next to the ring and the horde front
    "map.danger_word": "small",        # OVERRUN / RISKY under a stop's name
    "map.legend": "small",             # "X overrun  ! risky" in a corner of the map
    "map.minimap_tag": "body",         # the tag inside a stop of the minimap (convoy screen)
    "map.minimap_label": "small",      # CONVOY, HORDE and the legend on the minimap
    "map.info_heading": "body",        # SELECTED: <stop> in the info panel
    "map.info_main": "body",           # fuel / distance / travel time, NOT ENOUGH FUEL, the supply warning
    "map.info_minor": "body",         # status lines, rough road, weather, the stop's description

    # ---- event and result popups (ui/event_ui.py, layout/popups_layout.py) -----------------------------------------
    "event.title": "heading",           # the event's title (also the result popup's)
    "event.text": "body",               # the event description
    "event.choice": "body",             # the choice buttons (long ones wrap, then are cut with ...)
    "event.result": "body",             # the result popup: what you chose, the outcome, RESULT and its list
    "event.hint": "small",              # 1-3: choose | Tab: move | ENTER: select

    # ---- ABANDON A VEHICLE popup (ui/abandon_popup.py) ---------------------------------------------------------
    "abandon.heading": "heading",
    "abandon.message": "body",          # Not enough adult drivers. Pick 1 vehicle ...
    "abandon.row": "body",              # the figures beside each vehicle (Seats / Cargo / Defense ...)
    "abandon.hint": "small",

    # ---- SCAVENGE site picker (ui/sites_popup.py) --------------------------------------------------------------
    "scavenge.heading": "heading",      # SEARCH WHICH SITE?
    "scavenge.detail": "body",          # what each site offers (the site buttons use "button")
    "scavenge.hint": "small",

    # ---- "are you sure?" popup (ui/confirm_popup.py) ------------------------------------------------------------
    "confirm.heading": "heading",
    "confirm.text": "body",             # the message (a long one is cut with "...")
    "confirm.hint": "small",

    # ---- loading screen (ui/loading_screen.py) and travel banner (ui/travel_banner.py) --------------------------
    "loading.title": "body",            # LOADING GAME
    "loading.percent": "body",          # 42%
    "brand.text": "title",              # the logo's name on the loading screen (draw_brand(element="brand.text")); the title screen keeps title.game_title
    "travel.banner": "body",           # TRAVELLING... to <stop> - day x of y (8 px at Normal, as before; the strip grows with it)
}


# ---- LINE SPACING -------------------------------------------------------------------------------------------------
# Extra pixels between text lines at the Normal setting (0 = tight). Names follow ELEMENTS where the gap belongs to one text
# element. "x_max" entries are the largest gap a screen may grow to when it has spare height (the plain entry is the minimum).
GAPS = {
    # ---- convoy screen and HUD ----------------------------------------------------------------------------------
    "convoy.info_detail": 8,           # the site descriptions in the CURRENT STOP column
    "convoy.events": 8,                # the RECENT EVENTS log in the wide layout (the compact layout's two-line strip is not affected)
    "hud.line": 8,                     # the left block (THE LAST CONVOY / LOCATION / DAY): the MINIMUM gap, used to decide what fits
    "hud.line_max": 16,                # the same block: with spare height the gap grows up to this, so the lines spread out evenly
    "hud.top_pad_max": 16,             # the same block: extra space above the title when there is spare height

    # ---- screens ------------------------------------------------------------------------------------------------
    "vehicles.card": 4,                # vehicles screen: the preview card (role, ability, stats), the help lines and the status lines
    "instructions.text": 4,            # instructions screen: every paragraph and row
    "difficulty.text": 8,              # difficulty screen: stat lines, blurbs and notes: the MINIMUM gap (layout/menus_layout.py reserves room for it)
    "difficulty.text_max": 12,         # the same lines: in a taller window the gap grows up to this, as far as the text still fits
    "difficulty.section": 28,          # difficulty cards: the space BETWEEN the sections (name / stats / description), not between lines. It is the MOST it grows to: it gives way (down to 4) before any text is lost
    "lore.text": 6,                    # the story
    "background.details": 6,           # "choose your background": the details text
    "background.section": 40,          # "choose your background": the space BETWEEN the sections (blurb / vehicles / ability ...). The MOST it grows to: it gives way (down to 16) before any text is lost
    "history.row": 6,                  # event history: space between rows, wrapped lines included
    "map.info_line": 8,                # map screen: the info panel under the map (selected stop, trip costs, warnings, description)
    "map.info_section": 16,            # map screen: extra space between the groups of rows in the info panel

    # ---- popups -------------------------------------------------------------------------------------------------
    "event.text": 14,                  # event popup: the description
    "event.result": 12,                # event RESULT popup: the outcome and the list of changes
    "event.result_section": 14,        # event RESULT popup: space above and below the RESULT heading and after the "You chose" line
    "confirm.text": 4,                 # "are you sure?" popup: the message
    "abandon.message": 2,              # ABANDON A VEHICLE popup: the message
    "end.reason": 4,                   # victory / game over popup: the reason text
    "scavenge.detail": 4,              # SCAVENGE popup: the site descriptions
}


# ---- BOX SIZES ----------------------------------------------------------------------------------------------------
# The largest size a button, card or icon grows to in a big window (small windows keep their smaller size). Pixels at the Normal
# text setting, multiplied by the layout's k with tpx(), so they grow with the text-size setting; a few entries are plain fractions
# (marked). Use layout_size("name") to read one. The layouts keep their own module constants (MENU_ITEM_MAX_H ...) set from here.
SIZES = {
    # ---- pause menu (layout/menus_layout.py menu_layout) ----------------------------------------------------------
    "menu.item_max_h": 64,            # the height of every button in the pause menu column

    # ---- difficulty screen (layout/menus_layout.py difficulty_layout, menu_card_layout) ---------------------------
    "menu.card_min_h": 200,           # below this height the notes under the cards are left out
    "menu.card_max_h": 410,           # a difficulty card grows with the window up to this height ...
    "menu.card_max_w": 600,           # ... and this width
    "menu.card_button_max_h": 52,     # the Easy / Normal / Hard button at the bottom of a card
    "menu.notes_gap": 16,             # extra space between the cards and the two notes under them

    # ---- lore, background and difficulty (new-game) screens: BACK / CONTINUE / START GAME (layout/title_layout.py) --
    "newgame.button_max_h": 68,       # their height in a big window (the title screen's PLAY button is 68 high too)
    "newgame.start_max_w": 300,       # the width of CONTINUE / START GAME in a big window (PLAY is 300 wide)
    "newgame.back_max_w": 200,        # the width of BACK in a big window

    # ---- background screen (layout/backgrounds_layout.py) ------------------------------------------------------------
    "background.card_max_h": 60,      # the height of the six background cards
    "background.icon_max": 304,       # the largest the background icon gets (the icon files are 512 x 512)
    "background.icon_share": 0.27,    # (a fraction) the most of the details box's width the icon may take
    "background.detail_pad": 18,      # the space between the details box's edge and its text (and icon)
}


# ---- the lookup (no need to edit below) ---------------------------------------------------------------------------
import sys

from textscale import PIXEL_SIZES, shift_px

_WARNED = set()


def _resolve(value, where):
    """The pixel size (at Normal) that a ROLES / ELEMENTS value stands for: a role name from ROLES or a size written out."""
    if isinstance(value, bool):
        raise ValueError(f"layout_sizes: {where} = {value!r} is not a size")
    if isinstance(value, int):
        if value not in PIXEL_SIZES:
            raise ValueError(f"layout_sizes: {where} = {value} is not one of the sizes {PIXEL_SIZES}")
        return value
    if value not in ROLES:
        raise ValueError(f"layout_sizes: {where} = {value!r} is not a role from ROLES {tuple(ROLES)} "
                         f"nor one of the sizes {PIXEL_SIZES}")
    px = ROLES[value]
    if px not in PIXEL_SIZES:
        raise ValueError(f"layout_sizes: ROLES[{value!r}] = {px} is not one of the sizes {PIXEL_SIZES}")
    return px


_BASE = {name: _resolve(value, f"ELEMENTS[{name!r}]") for name, value in ELEMENTS.items()}   # a mistake fails when the game starts
for _name, _gap in GAPS.items():   # a mistake in GAPS fails when the game starts too
    if isinstance(_gap, bool) or not isinstance(_gap, int) or _gap < 0:
        raise ValueError(f"layout_sizes: GAPS[{_name!r}] = {_gap!r} is not a whole number of pixels (0 or more)")
for _role, _px in ROLES.items():
    _resolve(_px, f"ROLES[{_role!r}]")
for _name, _size in SIZES.items():   # a mistake in SIZES fails when the game starts too
    if isinstance(_size, bool) or not isinstance(_size, (int, float)) or _size < 0:
        raise ValueError(f"layout_sizes: SIZES[{_name!r}] = {_size!r} is not a number (0 or more)")


def element_px(name):
    """The size (8 ... 40) of text element `name` at the Normal setting."""
    px = _BASE.get(name)
    if px is None:
        if name not in _WARNED:
            _WARNED.add(name)
            print(f"layout_sizes: no entry for the text element {name!r}; using 'body'. Add it to ELEMENTS.", file=sys.stderr)
        px = _resolve("body", "body")
    return px


def element_size(name):
    """The size (8 ... 40) of text element `name` with the CURRENT text-size setting."""
    return shift_px(element_px(name))


def line_gap(name):
    """The extra pixels between the lines of text element `name` at the Normal setting (see GAPS). Callers multiply it by
    the layout's k with tpx(line_gap("name"), k), so it grows with the text-size setting."""
    gap = GAPS.get(name)
    if gap is None:
        if name not in _WARNED:
            _WARNED.add(name)
            print(f"layout_sizes: no entry for the line gap {name!r}; using 4. Add it to GAPS.", file=sys.stderr)
        gap = 4
    return gap


def layout_size(name):
    """The value of SIZES[name]: a maximum size in pixels at the Normal setting (callers multiply it with tpx(..., k)), or a
    fraction for the entries marked as one. A name that is not in SIZES raises KeyError, so a typo fails at once."""
    try:
        return SIZES[name]
    except KeyError:
        raise KeyError(f"layout_sizes: no entry {name!r} in SIZES; add it there") from None

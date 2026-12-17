"""THE SIZE CONSTANTS OF THE LAYOUT: which text size each text element uses, the gaps between lines and sections, and the
smallest and largest sizes of rows, cards, buttons, popups and icons. Edit this file to change them (restart the game afterwards).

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
    "scavenge.map_tag": "body",         # the 1 / 2 / 3 on a site's block of the popup's minimap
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
    "instructions.text": 6,            # instructions screen: every paragraph and row
    "instructions.section": 32,        # instructions screen: the space between the end of one section and the heading of the next when they share a page (24 = one empty line at Normal; 0 = none). A section only joins a page if ALL of it fits, so a bigger gap can move a section to the next page
    "credits.link_underline": 3,       # credits screen: extra pixels between a link's text and its underline (0 = as close as before). The room under the link grows by the same amount
    "difficulty.text": 8,              # difficulty screen: stat lines, blurbs and notes: the MINIMUM gap (layout/menus_layout.py reserves room for it)
    "difficulty.text_max": 12,         # the same lines: in a taller window the gap grows up to this, as far as the text still fits
    "difficulty.section": 28,          # difficulty cards: the space BETWEEN the sections (name / stats / description), not between lines. It is the MOST it grows to: it gives way (down to 4) before any text is lost
    "lore.text": 6,                    # the story
    "background.details": 6,           # "choose your background": the details text
    "background.section": 40,          # "choose your background": the space BETWEEN the sections (blurb / vehicles / ability ...). The MOST it grows to: it gives way (down to 16) before any text is lost
    "saves.line": 12,                   # save / load page: space between the lines of a slot card (its title and the lines under it)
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
    "scavenge.detail": 8,              # SCAVENGE popup: the site descriptions
}


# ---- BOX SIZES ----------------------------------------------------------------------------------------------------
# The smallest and largest sizes of rows, cards, buttons, popups and icons (a window gives them as much as it has, between the two).
# Pixels at the Normal text setting, multiplied by the layout's k with tpx(), so they grow with the text-size setting. Entries marked
# (plain px) are NOT multiplied by k (the layout uses them as they are), and entries marked (a fraction) are shares, not pixels.
# Use layout_size("name") to read one. The layouts keep their own module constants (MENU_ITEM_MAX_H ...) set from here.
# A minimum above a maximum, or a maximum that is too small for the text, makes text lose lines: change them in small steps.
SIZES = {
    # ---- pause menu (layout/menus_layout.py menu_layout) ----------------------------------------------------------
    "menu.item_max_h": 64,            # the height of every button in the pause menu column

    # ---- difficulty screen (layout/menus_layout.py difficulty_layout, menu_card_layout) ---------------------------
    "menu.card_min_h": 200,           # below this height the notes under the cards are left out
    "menu.card_max_h": 410,           # a difficulty card grows with the window up to this height ...
    "menu.card_max_w": 600,           # ... and this width
    "menu.stack_card_min_h": 240,     # narrow (portrait) window, cards stacked: below this card height the notes under them are left out
    "menu.stack_button_h": 36,        # narrow window: the Easy / Normal / Hard button in the top row of a stacked card
    "menu.stack_card_max_h": 340,     # narrow window: a stacked card grows with the window up to this height
    "menu.card_button_max_h": 52,     # the Easy / Normal / Hard button at the bottom of a card
    "menu.notes_gap": 16,             # extra space between the cards and the two notes under them

    # ---- title screen and lore, background and difficulty (new-game) screens (layout/title_layout.py) ------------------
    # The title screen's PLAY / LOAD GAME buttons read the same two entries, so they always match CONTINUE / START GAME.
    "newgame.button_max_h": 68,       # their height in a big window (also the title screen's PLAY / LOAD GAME)
    "newgame.start_max_w": 300,       # the width of CONTINUE / START GAME in a big window (also PLAY / LOAD GAME)
    "newgame.back_max_w": 200,        # the width of BACK in a big window

    # ---- background screen (layout/backgrounds_layout.py) ------------------------------------------------------------
    "background.card_max_h": 60,      # the height of the six background cards
    "background.icon_max": 304,       # the largest the background icon gets (the icon files are 512 x 512)
    "background.icon_share": 0.27,    # (a fraction) the most of the details box's width the icon may take
    "background.detail_pad": 18,      # the space between the details box's edge and its text (and icon)
    "background.column_min_ratio": 3.0, # (a fraction) WIDE, SHORT WINDOWS: when the text area is at least this many times wider than it is tall, the six cards become a column on the left (a 16:9 window is about 2.2, a 1280 x 500 one 3.5)
    "background.column_w": 220,       # that column's width for the names (an icon's width is added; at most 0.3 of the text area; "GOVERNMENT" fits at every text size)

    # ---- title screen: the MENU button in the top right corner (layout/title_layout.py) ---------------------------------
    "title.menu_w": 120,              # its width
    "title.menu_h": 42,               # its height

    # ---- every framed screen (layout/frame_layout.py screen_frame): menu, vehicles, lists, map, settings ... -------------
    "frame.header_min_h": 22,         # the title row at the top of the panel (never below what a heading needs)
    "frame.header_max_h": 34,
    "frame.button_min_h": 28,         # the button row at the bottom of the panel (BACK, NEXT ...; never below what a label needs)
    "frame.button_max_h": 42,
    "table.head_h": 22,               # (used by the vehicles, survivors and upgrade tables) the heading row of EVERY table: vehicles, survivors and upgrades (scaled by the text size). Its text is centred in it, so a taller row adds space above and below the text; keep it at least ~18 for 16 px text

    # ---- convoy screen and HUD (layout/convoy_layout.py, layout/hud_layout.py) ------------------------------------------
    "hud.min_h": 104,                  # (plain px) the HUD panel is a share of the window height, at least this ...
    "hud.max_h": 116,                 # (plain px) ... and at most this (then multiplied by the text factor)
    "hud.stats_top_pad": 16,          # the space between the top of the HUD and the first row of stat labels (FUEL, CONVOY HP, HORDE)
    "hud.stats_bottom_pad": 10,       # the space kept under the last row of stat bars; the HUD is never shorter than the stat rows plus this (so hud.min_h can never cause an overflow)
    "hud.row_pitch": 48,              # the distance between the two rows of stat cells
    "hud.label_h": 20,                # the label line of a stat cell
    "hud.bar_gap": 22,                # from the top of a cell to its bar
    "hud.bar_h": 7,                   # the stat bars
    "hud.icon_gap": 8,                # the background icon button: space around it
    "hud.icon_pad": 6,                # ... space above and below it when it stands left of the stat grid
    "hud.icon_side_min": 40,          # ... smallest size it has beside the grid
    "hud.icon_side_min_share": 0.75,  # (a fraction) ... and the least share of the HUD's height it must have there, else it goes under MENU
    "hud.icon_under_min": 28,         # ... smallest size it has under the MENU button, else it is dropped
    "convoy.action_row_min_h": 44,    # the action buttons (ACTIONS / MANAGEMENT, wide and compact layouts) are never shorter than this (never below what a label needs, button_min_h)
    "convoy.action_row_max_h": 88,    # the action buttons grow to this height (wide layout; the stacked compact layout)
    "convoy.events_max_h": 64,        # compact layout: the RECENT EVENTS strip
    "convoy.events_stack_max_h": 170, # compact layout, narrow and tall (minimap under the buttons): spare height goes to the events box up to this
    "convoy.events_top_pad": 10,      # (plain px, not text-scaled) the gap between the top of the RECENT EVENTS box (wide layout) and its first line
    "convoy.ultra_min_aspect": 2.3,   # (a ratio) width / height from which the wide layout's lower row is events | actions | minimap side by side
    "convoy.ultra_events_share": 0.30,   # (a fraction) the three panels' shares of that row's width; the actions panel is never narrower
    "convoy.ultra_actions_share": 0.38,  # than its labels need, so the real shares can differ a bit
    "convoy.ultra_minimap_share": 0.32,
    "convoy.compact_lower_min_h": 172,  # compact layout: the least height kept for the actions + minimap row

    # ---- survivors, missions and every list footer / subtitle (layout/lists_layout.py) ---------------------------------
    "list.subtitle_h": 24,            # the subtitle row under a list screen's title
    "list.footer_h": 24,              # the "Showing 1-8 of 12" / "PAGE 1/2" row at the bottom of a list
    "survivors.row_min_h": 30,        # a survivor row; as many as fit are shown per page
    "survivors.row_max_h": 36,
    "survivors.comfort_min_rows": 8,  # (a count) rows are as tall as row_max_h while at least this many still fit on a page; in a shorter window they are row_min_h tall (as many as fit)
    "missions.card_min_h": 114,       # the pitch (card + gap) of a mission card
    "missions.card_max_h": 144,
    "missions.card_gap": 6,           # the space between two mission cards
    "missions.line_h": 22,            # one objective line in a mission card

    # ---- achievements screen (layout/achievements_layout.py) -------------------------------------------------------------
    "achievements.card_min_h": 90,    # the pitch (card + gap) of an achievement card
    "achievements.card_max_h": 112,
    "achievements.card_gap": 6,       # the space between two cards
    "achievements.desc_gap": 4,       # the space between a card's title row and its description
    "achievements.reward_gap": 2,     # the space between a card's description and its reward row

    # ---- vehicles screen (layout/vehicles_layout.py) ---------------------------------------------------------------------
    "vehicles.row_min_h": 24,         # a row of the vehicle table
    "vehicles.row_max_h": 48,
    "vehicles.row_comfort_h": 36,     # rows this tall are comfortable: the layout squeezes below it only before dropping anything
    "vehicles.pager_h": 28,           # the "< PREV   Page 1/2   NEXT >" row under a paged table
    "vehicles.pager_btn_w": 140,      # its PREV / NEXT buttons
    "vehicles.button_min_w": 250,     # ABANDON VEHICLE / RECOVER VEHICLE (never narrower than their label)
    "vehicles.button_max_w": 300,
    "vehicles.summary_side_w": 270,   # (no longer sets the layout: the column's width now follows summary_min_chars / summary_full_chars; kept so old imports work)
    "vehicles.summary_min_chars": 12,   # (plain number of characters) the narrowest the side column gets (characters x text size + 16 px): the table is given its room first, the totals use their shortest wordings

    "vehicles.summary_full_chars": 26,  # (plain number of characters) the longest full wording of a totals line ("SPEED 45 (slowest vehicle)"): that column grows to hold it (characters x text size) whenever the table keeps its minimum width, so every line reads in full
    "vehicles.summary_cell_h": 30,    # height of one line of the convoy totals box (grid / row shapes): bigger = more line spacing, but the table loses the same height
    "vehicles.card_min_w": 200,       # the preview card (in a window wide enough for it)
    "vehicles.card_max_w": 360,
    "vehicles.card_short_w": 250,     # the narrowest the preview card gets (short stat labels) when the window is narrow: the convoy totals shorten first, then the card, then the table
    "vehicles.ultra_min_aspect": 2.3, # (a ratio) width / height from which the preview card rises to the top of the convoy totals box (the totals then end at the card's left edge)
    "vehicles.card_picture_min_h": 110,   # the card keeps its role text only if the picture can stay this tall
    "vehicles.ability_picture_min_h": 80,  # the picture keeps this much while the ability block has all three lines

    "card.stacked_max_w": 700,        # (plain px) the vehicles and upgrade screens put the card above the table when the inner panel is narrower than this ...
    "card.stacked_min_aspect": 0.9,   # (a fraction) ... and the window is at least this many times as tall as it is wide
    "vehicles.stacked_picture_share": 0.45,   # (a fraction) the stacked card: the share of its inner width taken by the picture column
    "upgrade.stacked_picture_share": 0.42,    # (a fraction) the same on the upgrade screen
    "card.picture_aspect": 0.6,       # (a fraction) the vehicle picture box on the vehicles and upgrade screens' cards is at most this many times the card's inner width tall (the sprite is width-limited, so a taller box is only empty sky)

    # ---- upgrade screen (layout/upgrade_layout.py) -----------------------------------------------------------------------
    "upgrade.row_min_h": 40,          # a row of the upgrade table (two lines: a name or effect may wrap)
    "upgrade.row_max_h": 46,
    "upgrade.pager_h": 26,            # the "PREV  Page 1 / 2  NEXT" row under a paged table
    "upgrade.pager_btn_w": 90,        # its PREV / NEXT buttons
    "upgrade.status_line_h": 22,      # each of the two status lines under the table
    "upgrade.card_line_h": 20,        # one line of the card's text
    "upgrade.picture_min_h": 50,      # (plain px) the vehicle picture on the card is never shorter than this
    "upgrade.picture_max_h": 260,     # ... and at most this tall (the card's width limits it first: 0.6 x its inner width)
    "upgrade.card_min_w": 220,        # the vehicle card (in a window wide enough for it)
    "upgrade.card_max_w": 380,
    "upgrade.stacked_card_h": 150,    # the full-width card of a narrow, tall window: the height it would like ...
    "upgrade.stacked_card_min_h": 90, # ... and the least it may have (below that the card stays beside the table)

    # ---- popups (layout/popups_layout.py) --------------------------------------------------------------------------------
    "popup.event_w_min": 520,         # (plain px) the event and result popups: width ...
    "popup.event_w_max": 1000,
    "popup.event_h_min": 380,         # (plain px) ... and height
    "popup.event_h_max": 760,
    "popup.event_btn_min_h": 30,      # an event choice button (never below two lines of text)
    "popup.event_btn_max_h": 68,
    "popup.end_w_min": 680,           # (plain px) the ending popup: width ...
    "popup.end_w_max": 1000,
    "popup.end_h_min": 440,           # (plain px) ... and height
    "popup.end_h_max": 800,
    "end.stat_row_min_h": 20,         # a row of the journey summary; the popup tries 36, 32 ... down to this, in steps of 4
    "end.stat_row_max_h": 36,
    "popup.confirm_w_min": 500,       # (plain px) the "are you sure?" popup width
    "popup.confirm_w_max": 640,
    "scavenge.row_min_h": 30,         # a site row of the SCAVENGE popup (a description line gap is added on top)
    "scavenge.row_max_h": 68,
    "site.map_min_h": 100,            # (plain px) least height of the SCAVENGE popup minimap (less room: no map)
    "site.map_max_h": 240,            # (plain px) most
    "site.map_aspect": 0.34,          # (a fraction) most of the popup inner width its height may be
    "abandon.row_min_h": 40,          # a vehicle row of the ABANDON A VEHICLE popup
    "abandon.row_max_h": 48,

    # ---- settings, save / load, credits and instructions (layout/menus_layout.py) ----------------------------------------
    "settings.row_max_h": 40,         # a row of the settings page (single-column and compact layouts)
    "settings.compact_row_h": 30,     # below this single-column row height the settings use the compact two-column layout
    "settings.toggle_min_w": 70,      # an ON / OFF button of the single-column settings page
    "settings.toggle_max_w": 110,
    "button.label_pad": 8,            # (plain px, not text-scaled) space a button label keeps free in total (half each side): label_width() sizes buttons for it and Button.draw / pager_label cut labels to it
    "saves.card_max_h": 130,          # a save slot card: the TALLEST it grows to when the window has spare height (a compact window keeps the smaller height its room gives, so it is not affected)
    "saves.button_h": 40,             # SAVE / LOAD / DELETE
    "saves.button_min_w": 100,
    "saves.button_max_w": 140,
    "credits.text_max_w": 850,        # the width of the credits text area
    "instructions.page_w": 170,       # "Page 1 / 5" at the top right
    "instructions.button_min_w": 220, # PREVIOUS PAGE / NEXT PAGE (never narrower than their label)
    "instructions.button_max_w": 260,
    "instructions.col_gap": 28,       # (plain px) the gap between the two text columns of page 1
    "instructions.left_share": 0.46,  # (a fraction) the left column's share of the body width

    # ---- map screen (layout/map_layout.py) ---------------------------------------------------------------------------------
    "map.subtitle_h": 20,             # the line under HIGHWAY MAP
    "map.info_min_h": 92,             # the info panel under the map (stacked layout)
    "map.info_max_h": 150,
    "map.side_info_min_h": 210,       # side-by-side layout: the info column's least height ...
    "map.side_info_min_w": 300,       # ... and its width limits
    "map.side_info_max_w": 480,
    "map.side_info_frac": 0.30,       # (a fraction) ... and its share of the body width
    "map.side_status_h": 76,          # the "Fuel available / Horde gap" strip at the bottom of that column
    "map.stop_radius": 17,            # (plain px, at the old 1000 px map size; scaled with the map) a stop's circle
    "map.stop_ring": 8,               # (plain px, scaled like the radius) the CONVOY ring's distance from the circle

    # ---- shared by several screens (one value instead of a copy in each layout file) ----
    "button.back_w": 135,             # the BACK button's width (at least this, then multiplied by the text factor)
    "button.std_share": 0.15,         # (a fraction) the standard footer button's share of the inner width ...
    "button.std_min_w": 80,           # ... never narrower than this ...
    "button.std_max_w": 140,          # ... nor wider than this (then multiplied by the text factor)
    "gap.head_below": 4,              # (plain px) the gap under a settings section heading
    "pad.head_text": 4,               # (plain px) padding added to a heading row's text height
    "gap.subtitle_offset": 2,         # (plain px) the gap between the header and the subtitle / info row under it
    "gap.item_max": 10,               # (plain px) the most space between buttons / cards (the usual gap is smaller on small windows)
    "gap.row_max": 8,                 # (plain px) the most space between rows on the settings and ending screens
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


def label_pad():
    """The total space (px) a button label keeps free: label_width() adds it when sizing a button, and Button.draw and
    pager_label subtract it when cutting a label. Read from SIZES["button.label_pad"], so layout and drawing always agree."""
    return max(0, int(SIZES["button.label_pad"]))


def layout_size(name):
    """The value of SIZES[name]: a maximum size in pixels at the Normal setting (callers multiply it with tpx(..., k)), or a
    fraction for the entries marked as one. A name that is not in SIZES raises KeyError, so a typo fails at once."""
    try:
        return SIZES[name]
    except KeyError:
        raise KeyError(f"layout_sizes: no entry {name!r} in SIZES; add it there") from None

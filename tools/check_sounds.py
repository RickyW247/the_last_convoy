"""Listen to the game's sounds. Two tabs (TAB, or click a tab, switches; the other tab's sound stops).

EVENT POPUPS tab: what the player hears while an event popup is open (the cues of sound_manager.EVENT_SOUNDS).
  UP / DOWN: previous / next event (hold to keep switching)
  SPACE: play, pause (the pause menu over the popup), resume     ENTER: play from the start
  1 / 2 / 3 / 4: the player picks that option: its result sound plays (sound_data.EVENT_CHOICE_SOUNDS), or the event's own
                 sound again when the option has none
  S: stop (the popup closed: the sound fades out)                A: only events with a sound / all events
  The event's description and its options are shown under the title.
  As in the game: looping sounds (zombie clips, horde murmur / roar) fade out after sound_manager.EVENT_SOUND_SECONDS;
  one-shots (horde build, the engine start) always play to their end.

RAW SOUNDS tab: the continuous zombie clips and the horde recording on their own.
  SPACE: play, pause, resume     S: stop (fade out)
  UP / DOWN: number of zombie layers     1 / 2 / 3: horde murmur / build / roar     0: horde off

Both tabs: LEFT / RIGHT = sound-effect volume, ESC = quit.

Put this file in the project folder (next to sound_manager.py) and run: python check_sounds.py
(If you move it into tools/, it still works: the project folder is added to the import path.)"""
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.path.insert(0, str(here.parent))

import pygame
from data.sound_data import EVENT_CHOICE_SOUNDS, has_own_sound
from sound_manager import DEFAULT_EVENT_SOUND, EVENT_LOOP_SECONDS, EVENT_SOUND_DURATIONS, EVENT_SOUND_SECONDS, EVENT_SOUNDS, HORDE_SECTIONS, SoundManager, cue_list

try:
    from game.event_data import EVENTS
except ImportError:   # the game package is not importable from here: only the events of EVENT_SOUNDS are listed
    EVENTS = []

# pygame.init() would open the audio device twice; the SoundManager opens the mixer itself.
pygame.display.init()
pygame.font.init()
screen = pygame.display.set_mode((860, 602))
pygame.display.set_caption("Sound check")
font = pygame.font.Font(None, 30)
small = pygame.font.Font(None, 24)
clock = pygame.time.Clock()

WHITE, GREY, GOLD, GREEN, RED = (230, 230, 230), (150, 150, 150), (255, 210, 120), (120, 220, 120), (230, 120, 120)

sound = SoundManager()
# The SoundManager loads its big sounds a little at a time (update_preload, which the game's main loop calls every frame).
# This window has no such loop, so without this only ONE zombie clip would ever be loaded and it would repeat forever.
sound.preload_all()
print(f"Loaded {len(sound.zombie_sounds)} zombie sounds, {len(sound.horde_sounds)} horde sections, "
      f"{len(sound.event_sfx)} event effects")

TABS = ["EVENT POPUPS", "RAW SOUNDS"]
TAB_RECTS = [pygame.Rect(16 + i * 216, 12, 206, 38) for i in range(len(TABS))]
tab = 0

# --- event popups tab -----------------------------------------------------------------------------------------------
only_with_sound = True
popup = "closed"   # "closed", "open" (the popup is up and playing) or "paused" (the pause menu is over it)
index = 0
choice_playing = None   # the option number (1, 2, ...) whose result sound plays now; None: the event's own sound

# --- raw sounds tab -------------------------------------------------------------------------------------------------
horde_names = list(HORDE_SECTIONS)   # keys 1, 2, 3 pick these in order
horde = None                         # the horde section being asked for (None: none)
active, hold = False, False          # the zombie clips


def is_loop(kind, value):
    """True for a sound that loops (zombie clips, a looping horde section), False for a one-shot."""
    if kind == "horde":
        return HORDE_SECTIONS.get(value, (None, True))[1]
    return kind == "zombies"


def describe(cue):
    """One cue as text: 'effect engine_start (one-shot) + horde murmur (loops)'; a sequence as 'effects a > b (in sequence, one-shots)'."""
    parts = []
    for kind, value in cue_list(cue):
        if kind == "sfx_seq":   # value is a tuple of effect names, played one after the other
            parts.append("effects " + " > ".join(value) + " (in sequence, one-shots)")
            continue
        name = {"sfx": "effect", "horde": "horde", "zombies": "zombies x"}.get(kind, kind)
        parts.append(f"{name}{'' if kind == 'zombies' else ' '}{value} ({'loops' if is_loop(kind, value) else 'one-shot'})")
    return " + ".join(parts) or "silent"


# The event's description is shown under the list. The first of these keys that holds text is used.
DESCRIPTION_KEYS = ("description", "desc", "text", "body", "flavor", "flavour", "intro")
DESCRIPTION_LINES = 3   # how many lines of the description are shown (longer ones end in "...")
EVENT_BY_ID = {e.get("id"): e for e in EVENTS}


def description_of(event_id):
    event = EVENT_BY_ID.get(event_id)
    if event is None:
        return "(this event is not in EVENTS, so it has no description)"
    for key in DESCRIPTION_KEYS:
        value = event.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, (list, tuple)) and value and all(isinstance(v, str) for v in value):
            return " ".join(value)
    return "(no description found: the event has no " + "/".join(DESCRIPTION_KEYS) + " text)"


OPTION_LIST_KEYS = ("choices", "options")                          # the event dict key that holds the options
OPTION_TEXT_KEYS = ("text", "label", "title", "name", "description")   # the key of an option that holds its button text
MAX_OPTIONS = 4   # keys 1-4, as in the game


def options_of(event_id):
    """The button texts of an event's options, in order (a list of str), or None when the event or its option list is not found."""
    event = EVENT_BY_ID.get(event_id)
    if event is None:
        return None
    for list_key in OPTION_LIST_KEYS:
        found = event.get(list_key)
        if isinstance(found, (list, tuple)) and found:
            texts = []
            for number, option in enumerate(found, 1):
                if isinstance(option, str):
                    texts.append(option)
                    continue
                text = next((option[k] for k in OPTION_TEXT_KEYS if isinstance(option, dict) and isinstance(option.get(k), str)), None)
                texts.append(text if text else f"(option {number}: no text found)")
            return texts
    return None


def choice_cue(event_id, number):
    """The cue the result popup plays for option `number` (1-based): its EVENT_CHOICE_SOUNDS entry, else the event's own sound."""
    entry = EVENT_CHOICE_SOUNDS.get((event_id, number))
    return entry if entry is not None else EVENT_SOUNDS.get(event_id, DEFAULT_EVENT_SOUND)


def fit(text, f, width):
    """`text` cut with "..." so that it fits `width` pixels in font `f`."""
    if f.size(text)[0] <= width:
        return text
    while text and f.size(text + "...")[0] > width:
        text = text[:-1]
    return text.rstrip() + "..."


def wrap(text, f, width):
    """`text` broken into lines that fit `width` pixels in font `f`."""
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            trial = f"{current} {word}".strip()
            if f.size(trial)[0] <= width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def build_events():
    """[(event id, title)] to cycle through: the events with a sound of their own (EVENT_SOUNDS order), or every event."""
    titles = {e.get("id"): e.get("title", "") for e in EVENTS}
    if only_with_sound or not EVENTS:
        return [(event_id, titles.get(event_id, "(not in EVENTS)")) for event_id in EVENT_SOUNDS if has_own_sound(event_id)]
    return [(e.get("id"), e.get("title", "")) for e in EVENTS]


events = build_events()


def current_cue():
    """What plays now: the picked option's result sound, or the event's own sound."""
    if not events:
        return None
    if choice_playing is not None:
        return choice_cue(events[index][0], choice_playing)
    return EVENT_SOUNDS.get(events[index][0], DEFAULT_EVENT_SOUND)


def close_popup():
    """The choice is made (or the tab changed): everything the popup started fades out."""
    global popup, choice_playing
    sound.set_event_sound(None, active=False, hold=False)
    popup = "closed"
    choice_playing = None


def open_popup():
    """Open the popup of the current event (an open one is closed first, so the sound starts from the beginning)."""
    global popup
    if popup != "closed":
        close_popup()
    popup = "open"


def play_choice(number):
    """The player picks option `number` (1-based): the popup's sound is closed and the option's result sound opens, as the game does."""
    global popup, choice_playing
    if not events:
        return
    close_popup()
    choice_playing = number
    popup = "open"


def move(step):
    """Another event. An open popup is closed and opened again for the new one, as the game does between events."""
    global index
    if not events:
        return
    was_open = popup != "closed"
    if was_open:
        close_popup()
    index = (index + step) % len(events)
    if was_open:
        open_popup()


def stop_raw():
    global active, hold, horde
    active, hold, horde = False, False, None
    sound.set_zombies(False)
    sound.set_horde(None)


def switch_tab(number):
    """Change tab: whatever the old tab was playing stops."""
    global tab
    if number == tab:
        return
    close_popup()
    stop_raw()
    tab = number


def toggle_filter():
    global only_with_sound, events, index
    close_popup()
    current = events[index][0] if events else None
    only_with_sound = not only_with_sound
    events = build_events()
    ids = [e[0] for e in events]
    index = ids.index(current) if current in ids else 0


def handle_key(key):
    global popup, active, hold, horde
    if key == pygame.K_TAB:
        switch_tab((tab + 1) % len(TABS))
    elif key == pygame.K_RIGHT:
        sound.increase_volume()
    elif key == pygame.K_LEFT:
        sound.decrease_volume()
    elif tab == 0:   # event popups
        if key == pygame.K_DOWN:
            move(1)
        elif key == pygame.K_UP:
            move(-1)
        elif key == pygame.K_SPACE:
            popup = {"closed": "open", "open": "paused", "paused": "open"}[popup]
        elif key == pygame.K_RETURN:
            open_popup()
        elif key == pygame.K_s:
            close_popup()
        elif key == pygame.K_a:
            toggle_filter()
        elif key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
            play_choice(key - pygame.K_1 + 1)
    else:   # raw sounds
        if key == pygame.K_SPACE:
            active = not active
            hold = True           # SPACE pauses and resumes the same clip
        elif key == pygame.K_s:
            active, hold = False, False   # S fades out and the next start picks a new clip
        elif key == pygame.K_UP:
            sound.set_zombie_layers(len(sound.zombie_layers) + 1)
        elif key == pygame.K_DOWN:
            sound.set_zombie_layers(len(sound.zombie_layers) - 1)
        elif key in (pygame.K_1, pygame.K_2, pygame.K_3):
            number = key - pygame.K_1
            if number < len(horde_names):
                horde = horde_names[number]
        elif key == pygame.K_0:
            horde = None


y = 0


def line(text, colour=WHITE, f=font, gap=34, x=16):
    global y
    screen.blit(f.render(text, True, colour), (x, y))
    y += gap


def draw_tabs():
    for number, rect in enumerate(TAB_RECTS):
        selected = number == tab
        pygame.draw.rect(screen, (70, 60, 30) if selected else (40, 40, 40), rect, border_radius=6)
        pygame.draw.rect(screen, GOLD if selected else (80, 80, 80), rect, 2, border_radius=6)
        label = font.render(TABS[number], True, GOLD if selected else GREY)
        screen.blit(label, label.get_rect(center=rect.center))
    hint = small.render("TAB: other tab", True, GREY)
    screen.blit(hint, (TAB_RECTS[-1].right + 16, 22))


def draw_events():
    global y
    y = 62
    kind = "only events with a sound of their own" if only_with_sound else "every event"
    line(f"Showing: {kind}  (A to change)", GREY, small, 30)
    if not events:
        line("No events to list.")
    else:
        event_id, title = events[index]
        head = font.render(f"{index + 1} / {len(events)}   {event_id}", True, WHITE)
        screen.blit(head, (16, y))
        screen.blit(small.render(title, True, GREY), (16 + head.get_width() + 18, y + 6))
        y += 32
        # the description sits under the title; DESCRIPTION_LINES lines are always reserved, so nothing below jumps around
        text_lines = wrap(description_of(event_id), small, 828)
        if len(text_lines) > DESCRIPTION_LINES:
            text_lines = text_lines[:DESCRIPTION_LINES]
            text_lines[-1] = text_lines[-1].rstrip(" .,;") + " ..."
        top = y
        for text in text_lines:
            line(text, (190, 190, 190), small, 22)
        y = top + DESCRIPTION_LINES * 22 + 6
        # the options: the button texts, each with what its result plays (keys 1-4 play it); the playing one is green
        texts = options_of(event_id)
        if texts is None:
            line("(no option text found: the event has no " + "/".join(OPTION_LIST_KEYS) + " list)", GREY, small, 22)
            y += (MAX_OPTIONS - 1) * 22
        else:
            for number in range(1, MAX_OPTIONS + 1):
                if number > len(texts):
                    y += 22
                    continue
                own = (event_id, number) in EVENT_CHOICE_SOUNDS
                playing = popup != "closed" and choice_playing == number
                colour = GREEN if playing else WHITE
                screen.blit(small.render(fit(f"{number}. {texts[number - 1]}", small, 520), True, colour), (16, y))
                note = fit(describe(EVENT_CHOICE_SOUNDS[(event_id, number)]), small, 290) if own else "same as the event"
                screen.blit(small.render(note, True, GOLD if own else (110, 110, 110)), (550, y))
                y += 22
        y += 8
        line(f"Sound: {describe(EVENT_SOUNDS.get(event_id, DEFAULT_EVENT_SOUND))}", GOLD)
        seconds = f"{sound.event_sound_elapsed_ms / 1000:.1f} s"
        kinds = [is_loop(kind, value) for kind, value in cue_list(current_cue())]
        if any(kinds):
            limit = EVENT_LOOP_SECONDS.get(event_id) or EVENT_SOUND_DURATIONS.get(event_id, EVENT_SOUND_SECONDS)
            rule = f"looping sounds fade out at {limit:.0f} s" + ("; one-shots play to their end" if not all(kinds) else "")
        else:
            rule = "plays to its end"
        which = f"option {choice_playing}'s result" if choice_playing is not None else "event"
        if popup == "open" and sound.event_sound_finished:
            state = (f"Popup open ({which}): finished after {seconds}, silent (ENTER plays the event again)", GREY)
        elif popup == "open":
            state = (f"Popup open ({which}): playing, {seconds}", GREEN)
        elif popup == "paused":
            state = (f"Pause menu over the popup ({which}): paused at {seconds}", RED)
        else:
            state = ("Popup closed (silent)", GREY)
        # the rule (how the sound ends) goes at the end of the status line, cut with "..." if it would run off the window
        status = font.render(state[0], True, state[1])
        screen.blit(status, (16, y))
        if popup == "open" and not sound.event_sound_finished:
            rule_x = 16 + status.get_width() + 16
            screen.blit(small.render(fit(rule, small, screen.get_width() - 16 - rule_x), True, GREY), (rule_x, y + 5))
        y += 36
        # a few events around the current one, so you can see what comes next
        first = max(0, min(index - 2, len(events) - 7))
        for number in range(first, min(len(events), first + 7)):
            event_id, title = events[number]
            marker = ">" if number == index else " "
            note = describe(EVENT_SOUNDS.get(event_id)) if has_own_sound(event_id) else ""
            colour = WHITE if number == index else GREY
            line(f"{marker} {event_id}", colour, small, 24)
            if note:
                screen.blit(small.render(note, True, GOLD if number == index else (110, 95, 60)), (330, y - 24))
    y += 6
    line("UP / DOWN: event    SPACE: play / pause / resume    ENTER: play from start    S: stop", GREY, small, 26)
    line("1-4: play option sound    A: own sound / all events    LEFT / RIGHT: volume    ESC: quit", GREY, small, 26)


def draw_raw():
    global y
    y = 68
    clips = ", ".join(str(layer["last"] + 1) if layer["last"] >= 0 else "-" for layer in sound.zombie_layers)
    line("Zombie clips", GOLD)
    line(f"{'PLAYING' if active else 'STOPPED / PAUSED'}      layers: {len(sound.zombie_layers)}", GREEN if active else GREY)
    line(f"last clip per layer: {clips}", GREY, small, 46)
    line("Horde recording", GOLD)
    line(horde or "off", GREEN if horde else GREY, font, 46)
    y = 470
    line("SPACE: play / pause / resume    S: stop    UP / DOWN: zombie layers", GREY, small, 26)
    line("1 / 2 / 3: horde murmur / build / roar    0: horde off    LEFT / RIGHT: volume    ESC: quit", GREY, small, 26)


# Holding UP / DOWN (event popups tab) keeps switching events: after HOLD_DELAY_MS the event changes every HOLD_REPEAT_MS.
HOLD_DELAY_MS, HOLD_REPEAT_MS = 400, 70
held_key, held_since, held_last = None, 0, 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False
        elif event.type == pygame.KEYDOWN:
            handle_key(event.key)
            if event.key in (pygame.K_UP, pygame.K_DOWN):
                held_key, held_since, held_last = event.key, pygame.time.get_ticks(), 0
        elif event.type == pygame.KEYUP and event.key == held_key:
            held_key = None
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for number, rect in enumerate(TAB_RECTS):
                if rect.collidepoint(event.pos):
                    switch_tab(number)

    if held_key is not None and tab == 0:
        now = pygame.time.get_ticks()
        if now - held_since >= HOLD_DELAY_MS and now - held_last >= HOLD_REPEAT_MS:
            held_last = now
            move(1 if held_key == pygame.K_DOWN else -1)

    # The same calls the game's main loop makes every frame.
    if tab == 0:
        if popup != "closed":
            sound.set_event_sound(current_cue(), active=popup == "open", hold=True,
                                  seconds=EVENT_SOUND_DURATIONS.get(events[index][0]) if events else None,
                                  loop_seconds=EVENT_LOOP_SECONDS.get(events[index][0]) if events else None)
    else:
        sound.set_zombies(active, hold=hold)
        sound.set_horde(horde)

    screen.fill((20, 20, 20))
    draw_tabs()
    if tab == 0:
        draw_events()
    else:
        draw_raw()
    volume = small.render(f"Volume: {sound.volume:.2f}", True, WHITE)
    screen.blit(volume, (screen.get_width() - 16 - volume.get_width(), 22))
    pygame.display.flip()
    clock.tick(60)

sound.shutdown()
pygame.quit()

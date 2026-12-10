"""The full event history of a run (pure logic: no pygame and no import of the game package, so widgets.py, achievements.py and
game/ can all import it without a cycle): every message the game said, with the day and the place it
happened, grouped under headers like "Day 8 - Riverton" for the history screen."""

HISTORY_LIMIT = 500   # the oldest entries are dropped beyond this many
TONES = ("good", "bad")   # what a marked piece of a message means: drawn green / red by the screens (widgets.colored_parts)


class Marked(str):
    """A message (a normal str everywhere) that also says which parts of it are good or bad news: `marks` is a tuple of
    (start, end, tone) character ranges, tone "good" or "bad". The rules know this when they write the sentence (a gain of
    food is good, a loss of survivors is bad), so the screens never have to guess it from the words."""
    marks = ()

    def __new__(cls, text="", marks=()):
        obj = super().__new__(cls, text)
        clean = []
        for mark in marks if isinstance(marks, (list, tuple)) else ():
            try:
                start, end, tone = mark
                start, end = int(start), int(end)
            except (TypeError, ValueError):
                continue   # a damaged mark in a save file is skipped, never fatal
            if tone in TONES and 0 <= start < end <= len(obj):
                clean.append((start, end, tone))
        obj.marks = tuple(clean)
        return obj


def note(text, tone=None):
    """A short effect note ("Food +4") that is wholly good ("good"), wholly bad ("bad") or plain (None)."""
    return Marked(text, [(0, len(text), tone)] if tone else [])


def compose(*parts):
    """A Marked message built from pieces: a plain str, or (text, "good" / "bad") for a piece to colour. The rules use it
    to say what is good or bad news in a sentence they write: compose("Found ", ("3 scrap", "good"), " by the road.")"""
    text, marks = "", []
    for part in parts:
        piece, tone = part if isinstance(part, tuple) else (part, None)
        if tone and piece:
            marks.append((len(text), len(text) + len(piece), tone))
        text += piece
    return Marked(text, marks)


def with_notes(text, notes):
    """`text` followed by " (note; note)" as one Marked message that carries every note's marks."""
    out = str(text)
    marks = list(getattr(text, "marks", ()))
    if notes:
        out += " ("
        for index, item in enumerate(notes):
            if index:
                out += "; "
            offset = len(out)
            out += str(item)
            marks += [(a + offset, b + offset, tone) for a, b, tone in getattr(item, "marks", ())]
        out += ")"
    return Marked(out, marks)


def prefixed(prefix, text):
    """prefix + text as a Marked message (the marks of `text` move along)."""
    shift = len(prefix)
    return Marked(prefix + str(text), [(a + shift, b + shift, tone) for a, b, tone in getattr(text, "marks", ())])


def add_entry(history, day, location, text, kind="line"):
    """Append one message (newest last) and keep at most HISTORY_LIMIT entries. `kind` is "line" for an ordinary message
    or an event title (drawn white) and "result" for what an event's choice led to (drawn grey on the history screen)."""
    entry = {"day": int(day), "location": str(location), "text": str(text)}
    marks = getattr(text, "marks", ())
    if marks:
        entry["marks"] = [list(mark) for mark in marks]   # which parts are good / bad news (see Marked)
    if kind != "line":
        entry["kind"] = str(kind)   # only stored when it is not the default, so old saves and entries stay valid
    history.append(entry)
    del history[:-HISTORY_LIMIT]


def header(day, location):
    return f"Day {day} - {location}"


def history_rows(history):
    """Display rows, NEWEST first like the RECENT EVENTS bar: ("header", text) once per run of messages from the same
    day and place, each followed by its ("line", text) rows (newest first within the group); a message added with
    kind="result" comes as ("result", text) instead."""
    rows = []
    group = None
    for entry in reversed(history):
        key = (entry["day"], entry["location"])
        if key != group:
            group = key
            rows.append(("header", header(*key)))
        rows.append((entry.get("kind", "line"), Marked(entry["text"], entry.get("marks", ()))))
    return rows


def clamp_scroll(offset, row_count, visible):
    """A scroll offset (first visible row) kept within the rows."""
    return max(0, min(int(offset), max(0, row_count - max(1, visible))))

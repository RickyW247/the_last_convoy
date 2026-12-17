"""Lists vehicle role / ability texts that are too long for the vehicle preview card.

Run from the game folder (so the real config is imported):   python tools/check_vehicle_text.py [card_text_width_px]
The text sizes come from layout_sizes.py ("vehicles.card_role" and "vehicles.card_ability" at the current text-size setting).
The pixel font is 1 em wide per character, so a line holds  card_text_width // size  characters. The default width
(440 px = the card text area at 1920 px wide) is the card of the 1920 px wide screenshots; pass your own to check
another window size. What the card can show (see vehicles_screen.py):
  role         up to 3 lines (the third only while the picture keeps its minimum height, so 2 is safer)
  ability name 1 line (the "ABILITY: " prefix is dropped when too wide)
  effect text  up to 2 lines; a longer one is replaced by the short form
  short form   up to 2 lines (only used when the effect text is too long)
Text is never made smaller to fit: anything over these is cut with "...". "note" lines are fine but show the short form is
being used.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from layout_sizes import element_size
from data.vehicle_data import VEHICLE_ABILITIES, VEHICLE_ROLES, ability_info

WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 440
ROLE_PX = element_size("vehicles.card_role")
PX = element_size("vehicles.card_ability")
PER_LINE = WIDTH // PX
ROLE_PER_LINE = WIDTH // ROLE_PX


def lines_needed(text, per_line=None):
    """Greedy word wrap at `per_line` characters (default PER_LINE; a word longer than a line counts as its own line)."""
    per_line = per_line or PER_LINE
    count, current = 0, ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if current and len(trial) > per_line:
            count, current = count + 1, word
        else:
            current = trial
    return count + (1 if current else 0)


problems = []
for vehicle in sorted(set(VEHICLE_ROLES) | set(VEHICLE_ABILITIES)):
    role = VEHICLE_ROLES.get(vehicle)
    if role and lines_needed(role, ROLE_PER_LINE) > 3:
        problems.append((vehicle, "role", len(role), f"{lines_needed(role, ROLE_PER_LINE)} lines", role))
    info = ability_info(vehicle)
    if info:
        if len(info["name"]) > PER_LINE:
            problems.append((vehicle, "ability name", len(info["name"]), "needs 1 line", info["name"]))
        if lines_needed(info["text"]) > 2:
            kind = "ability note" if lines_needed(info["short"]) <= 2 else "ability text"
            problems.append((vehicle, kind, len(info["text"]), f"{lines_needed(info['text'])} lines", info["text"]))
        if lines_needed(info["short"]) > 2:
            problems.append((vehicle, "ability short", len(info["short"]), f"{lines_needed(info['short'])} lines", info["short"]))

print(f"{PER_LINE} characters per line at {PX} px (role: {ROLE_PER_LINE} at {ROLE_PX} px) in a {WIDTH} px wide text area\n")
if not problems:
    print("Everything fits.")
for vehicle, kind, length, need, text in problems:
    print(f"{vehicle:<24} {kind:<14} {length:>3} chars ({need}): {text}")

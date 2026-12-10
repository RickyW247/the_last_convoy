"""Developer check for layout_sizes.py (run from the project folder: python tools/check_text_elements.py).

Scans every .py file for the text element names the code asks for (element_font("x"), element_size("x"), element_px("x"),
element="x") and compares them with layout_sizes.ELEMENTS:
  - a name used in the code but missing from ELEMENTS is an error (the game would print a warning and use "body");
  - a name in ELEMENTS that no code asks for is listed as not wired yet (a note, not an error);
  - the same two checks for the line gaps: line_gap("x") in the code against layout_sizes.GAPS.
"button" and "heading" are used implicitly (Button, draw_heading), so they count as used. Exit code 1 on an error."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if os.path.basename(os.path.dirname(os.path.abspath(__file__))) == "tools" \
    else os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from layout_sizes import ELEMENTS, GAPS  # noqa: E402

PATTERN = re.compile(r"""(?:element_font|element_size|element_px)\(\s*["']([\w.]+)["']|element\s*=\s*["']([\w.]+)["']""")
GAP_PATTERN = re.compile(r"""line_gap\(\s*["']([\w.]+)["']""")
used = {"button", "heading"}
gaps_used = set()
for folder, _dirs, files in os.walk(ROOT):
    if any(part in (".git", "__pycache__", "assets") for part in folder.split(os.sep)):
        continue
    for name in files:
        if name.endswith(".py") and name not in ("layout_sizes.py", "text_sizes.py", os.path.basename(__file__)):
            with open(os.path.join(folder, name), encoding="utf-8") as handle:
                source = handle.read()
            for match in PATTERN.finditer(source):
                used.add(match.group(1) or match.group(2))
            for match in GAP_PATTERN.finditer(source):
                gaps_used.add(match.group(1))

missing = sorted(used - set(ELEMENTS))
unwired = sorted(set(ELEMENTS) - used)
for name in missing:
    print(f"ERROR   used in the code but not in layout_sizes.ELEMENTS: {name}")
for name in unwired:
    print(f"note    in ELEMENTS but no code asks for it yet: {name}")
gap_missing = sorted(gaps_used - set(GAPS))
gap_unwired = sorted(set(GAPS) - gaps_used)
for name in gap_missing:
    print(f"ERROR   line_gap used in the code but not in layout_sizes.GAPS: {name}")
for name in gap_unwired:
    print(f"note    in GAPS but no code asks for it yet: {name}")
print(f"{len(used) - len(missing)} elements wired, {len(missing)} missing, {len(unwired)} not wired yet")
print(f"{len(gaps_used) - len(gap_missing)} line gaps wired, {len(gap_missing)} missing, {len(gap_unwired)} not wired yet")
sys.exit(1 if missing or gap_missing else 0)

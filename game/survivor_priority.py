"""Survivor priority mode of THE LAST CONVOY: who the convoy keeps when survivors have to be lost.

The player picks one mode in the first event of every run (event_data/priority_event_data.py). Until then (and in old saves) no mode is set
and losses are fully random. A mode only protects its own group: the survivors it names are removed last, everybody
else is removed in random order. Special survivors are protected ONLY in the "special" mode.
Pygame-free.
"""

PRIORITY_MODES = {
    "special": "Special survivors",
    "children": "Children",
    "adults": "Adults",
}

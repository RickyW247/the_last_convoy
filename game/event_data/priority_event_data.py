"""The first event of every run: the player picks the survivor priority mode (merged into EVENTS by the event_data package). Data only.

It carries "trigger": "priority" and weight 0: EventManager.start_for_arrival never draws it, and
TravelMixin.travel opens it by id (EventManager.start_priority_event) when the convoy sets off on its first journey,
so until then survivors are lost at random. Each choice sets the mode with a set_priority
effect (effect_handler.py); the modes are the keys of survivor_priority.PRIORITY_MODES. The mode decides who
SurvivorManager.remove_survivors takes last: only the chosen group is protected.
"""

PRIORITY_EVENTS = [
    {
        "id": "survivor_priority",
        "trigger": "priority",
        "weight": 0,
        "title": "Who Comes First?",
        "description": "The convoy is rolling out, and you must decide whose lives it protects when the road takes people. When survivors are lost, the others go first and the ones you choose are lost last.",
        "choices": [
            {
                "label": "Protect special survivors",
                "outcome": "Special survivors come first. Everyone else is lost before them.",
                "effects": [{"type": "set_priority", "mode": "special"}],
            },
            {
                "label": "Protect children",
                "outcome": "Children come first. Adults are lost before them, and fewer adults can drive.",
                "effects": [{"type": "set_priority", "mode": "children"}],
            },
            {
                "label": "Protect adults",
                "outcome": "Adults come first. Children are lost before them.",
                "effects": [{"type": "set_priority", "mode": "adults"}],
            },
        ],
    },
]

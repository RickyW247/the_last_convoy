
"""Mission activation, objective tracking, stages, and lifecycle management.

A mission with a "stages" list (mission_data.py) plays one stage at a time. state["data"] is then a view of the mission
(_stage_view) whose "objectives" and "description" are the CURRENT stage's, so every screen that already reads
state["data"]["objectives"] and state["progress"] shows the stage in progress without knowing about stages.
state["stage"] is the index of that stage (savegame.py must keep it, next to "status" and "progress").

A mission can also FAIL (mission_data.py "failure_conditions"; fail_mission). A failed mission stays failed for the run:
  {"type": "vehicle_lost", "vehicle": name, "from_stage": n}   the convoy no longer owns that vehicle (destroyed, abandoned
                        or given up) while the mission is Active and at stage n (0-based) or later. Stateless: re-derived
                        every frame from the stage and the convoy (check_failures), so it needs nothing in the save file.
  {"type": "event_failed", "event_id": id}   the mission event was resolved with a risky choice whose roll went wrong.
Missions whose last stage is delivered at the Pacific ("deliver" objectives) are won or lost when the run ends
(on_run_ended). A choice of a mission event may carry "mission_flag": the manager remembers it for the mission that was
waiting for the event (set_flag / has_flag) and a "deliver" objective can ask for something only when it was set.
"""

from history_log import Marked, compose   # a message that knows its good / bad parts (history_log.Marked)
from data.map_data import NODES, show_launch_pad
from .effect_handler import apply_effects, free_seats, owned_vehicle_names, special_keys_absent, special_name
from .event_data import EVENTS
from .mission_data import MISSIONS
from .mission_handler import apply_rewards
from .survivor_data import SPECIAL_SURVIVORS
from data.vehicle_data import VEHICLE_SPECS

# Objective types that are a LEVEL (what the convoy holds right now) instead of a running total.
LEVEL_TYPES = ("stockpile", "vehicle")
# Objective types that are only decided when the run ends (the Pacific evacuation): escort and deliver.
END_OF_RUN_TYPES = ("escort", "deliver")
FAILURE_TYPES = ("vehicle_lost", "event_failed")
REVEALS = ("launch_pad",)   # what a stage's "reveals" may name (secret map stops, see _set_stage)
FLAG_PREFIX = "flag:"   # mission flags are saved with the "not now" answers (see set_flag), which savegame.py already keeps


def _stage_view(mission, index):
    """The mission dict as the screens should see it while stage `index` is current (a plain mission: itself)."""
    stages = mission.get("stages")
    if not stages:
        return mission
    stage = stages[index]
    view = dict(mission)
    view["objectives"] = stage.get("objectives", [])
    view["description"] = stage.get("description") or mission.get("description", "")
    view["stage"] = index + 1
    view["stage_count"] = len(stages)
    view["stage_title"] = stage.get("title", "")
    return view


def _all_objectives(mission):
    """Every objective of a mission, whatever shape it has (flat or staged)."""
    if mission.get("stages"):
        return [o for stage in mission["stages"] for o in stage.get("objectives", [])]
    return list(mission.get("objectives", []))


def validate_mission(mission):
    """[problem] for one mission definition (empty: fine). Checked when the manager loads, so a typo fails loudly."""
    problems = []
    name = mission.get("id", "?")
    if mission.get("stages") and mission.get("objectives"):
        problems.append(f"mission {name}: give either objectives or stages, not both")
    if "stages" in mission and not mission["stages"]:
        problems.append(f"mission {name}: stages is empty")
    mission_events = {e.get("id"): e for e in EVENTS}
    mission_flags = {c.get("mission_flag") for e in EVENTS for c in e.get("choices", []) or [] if c.get("mission_flag")}
    for objective in _all_objectives(mission):
        if objective.get("type") == "event":
            event = mission_events.get(objective.get("event_id"))
            if event is None:
                problems.append(f"mission {name}: unknown event {objective.get('event_id')!r}")
            elif event.get("trigger") != "mission":
                problems.append(f"mission {name}: event {objective.get('event_id')!r} needs \"trigger\": \"mission\"")
        elif objective.get("type") == "escort" and objective.get("special") not in SPECIAL_SURVIVORS:
            problems.append(f"mission {name}: escort objective needs a \"special\" survivor key, "
                            f"got {objective.get('special')!r}")
        elif objective.get("type") == "deliver":
            problems += _validate_deliver(name, objective, mission_flags)
        if objective.get("type") == "event" and objective.get("escorts") not in (None, *SPECIAL_SURVIVORS):
            problems.append(f"mission {name}: event objective \"escorts\" needs a special survivor key, "
                            f"got {objective.get('escorts')!r}")
        if objective.get("guards") not in (None, *SPECIAL_SURVIVORS):
            problems.append(f"mission {name}: objective \"guards\" needs a special survivor key, "
                            f"got {objective.get('guards')!r}")
    for stage in mission.get("stages") or []:
        if stage.get("reveals") not in (None, *REVEALS):
            problems.append(f"mission {name}: stage \"reveals\" must be one of {REVEALS}, got {stage.get('reveals')!r}")
    for objective in _all_objectives(mission):
        if "at_node_flag" in objective and (objective.get("type") != "event" or not isinstance(objective["at_node_flag"], str)):
            problems.append(f"mission {name}: \"at_node_flag\" is a node flag name and only goes on an event objective")
    stage_count = len(mission["stages"]) if mission.get("stages") else 1
    for condition in mission.get("failure_conditions") or []:
        kind = condition.get("type") if isinstance(condition, dict) else None
        if kind not in FAILURE_TYPES:
            problems.append(f"mission {name}: unknown failure condition {condition!r} (types: {FAILURE_TYPES})")
        elif kind == "vehicle_lost":
            from_stage = condition.get("from_stage", 0)
            if condition.get("vehicle") not in VEHICLE_SPECS:
                problems.append(f"mission {name}: vehicle_lost needs a vehicle type, got {condition.get('vehicle')!r}")
            if not isinstance(from_stage, int) or isinstance(from_stage, bool) or not 0 <= from_stage < stage_count:
                problems.append(f"mission {name}: vehicle_lost from_stage must be a stage index "
                                f"0..{stage_count - 1}, got {from_stage!r}")
        elif kind == "event_failed":
            event = mission_events.get(condition.get("event_id"))
            if event is None or event.get("trigger") != "mission":
                problems.append(f"mission {name}: event_failed needs a mission event id, got {condition.get('event_id')!r}")
    return problems


def _validate_deliver(name, objective, mission_flags):
    """[problem] for a "deliver" objective: what must be true when the run is won (vehicle / children / special_any)."""
    problems = []
    keys = objective.get("special_any")
    if not any(key in objective for key in ("vehicle", "children", "special_any")):
        problems.append(f"mission {name}: deliver objective needs a vehicle, children or special_any")
    if "vehicle" in objective and objective["vehicle"] not in VEHICLE_SPECS:
        problems.append(f"mission {name}: deliver vehicle {objective['vehicle']!r} is not a vehicle type")
    if "children" in objective:
        count = objective["children"]
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            problems.append(f"mission {name}: deliver children must be a whole number >= 1, got {count!r}")
    if keys is not None and (not isinstance(keys, (list, tuple)) or not keys
                             or any(key not in SPECIAL_SURVIVORS for key in keys)):
        problems.append(f"mission {name}: deliver special_any must be a list of special survivor keys, got {keys!r}")
    if "if_flag" in objective:
        if keys is None:
            problems.append(f"mission {name}: deliver if_flag only applies to special_any")
        if objective["if_flag"] not in mission_flags:
            problems.append(f"mission {name}: deliver if_flag {objective['if_flag']!r} is not the \"mission_flag\" "
                            f"of any mission event choice")
    return problems


class MissionManager:
    def __init__(self):
        self.missions = {}
        self._applying_rewards = False
        self._owed_survivors = 0   # survivors a mission reward promised that did not fit yet (see settle_owed_survivors)
        self._launched = set()   # special survivors who lifted off by rocket (note_launched): they left on purpose
        self._declined = {}   # mission event id -> game.travel_count when the player said "not now" (see open_stage_event)
        self._load_missions()

    def _load_missions(self):
        """Load mission definitions and initialize their states."""
        for mission in MISSIONS:
            mission_id = mission["id"]

            if mission_id in self.missions:
                raise ValueError(f"Duplicate mission ID: {mission_id}")

            problems = validate_mission(mission)
            if problems:
                raise ValueError("bad mission data:\n  " + "\n  ".join(problems))

            view = _stage_view(mission, 0)
            self.missions[mission_id] = {
                "data": view,                 # the current stage's view (the mission itself when it has no stages)
                "mission": mission,           # the full definition
                "stage": 0,
                "status": "Locked" if mission.get("prerequisites") else "Available",
                "progress": [0] * len(view.get("objectives", [])),
            }

    def declined_events(self):
        """A copy of the \"not now\" answers (mission event id -> travel_count), for savegame.py. It also carries the
        mission flags (keys that start with FLAG_PREFIX, value 1), so they are saved and loaded with it."""
        return dict(self._declined)

    def restore_declined(self, declined):
        """Put the \"not now\" answers back (loading a save). Entries that are not {str: int} are ignored."""
        self._declined = {event_id: count for event_id, count in dict(declined or {}).items()
                          if isinstance(event_id, str) and isinstance(count, int) and not isinstance(count, bool)}

    # ---- mission flags: a choice of a mission event that carries "mission_flag" is remembered for its mission ----
    @staticmethod
    def _flag_key(mission_id, flag):
        return f"{FLAG_PREFIX}{mission_id}:{flag}"

    def set_flag(self, mission_id, flag):
        """Remember that `flag` happened in this mission (kept in _declined, so the save file needs nothing new)."""
        self._declined[self._flag_key(mission_id, flag)] = 1

    def has_flag(self, mission_id, flag):
        return self._flag_key(mission_id, flag) in self._declined

    def _clear_flags(self, mission_id):
        """Forget a mission's flags (it was accepted again or abandoned)."""
        prefix = f"{FLAG_PREFIX}{mission_id}:"
        for key in [k for k in self._declined if k.startswith(prefix)]:
            del self._declined[key]

    def owed_survivors(self):
        """How many reward survivors are still waiting for a free seat, for savegame.py."""
        return self._owed_survivors

    def owe_survivors(self, amount):
        """A mission reward promised `amount` survivors but the convoy had no seat for them: they join later."""
        if isinstance(amount, int) and not isinstance(amount, bool) and amount > 0:
            self._owed_survivors += amount

    def restore_owed(self, amount):
        """Put the owed survivors back (loading a save). Anything that is not a whole number >= 0 counts as none."""
        valid = isinstance(amount, int) and not isinstance(amount, bool) and amount >= 0
        self._owed_survivors = amount if valid else 0

    def settle_owed_survivors(self, game):
        """Let owed reward survivors (see owe_survivors) aboard as seats open up. Cheap; called from
        on_resources_changed, which main.py runs every frame while playing. Nothing is owed once the run is over, and
        nothing happens while the player still has to pick a vehicle to abandon. Like every reward, they are not
        progress for other missions."""
        if self._owed_survivors <= 0:
            return
        if getattr(game, "status", "playing") != "playing":
            self._owed_survivors = 0
            return
        abandon_needed = getattr(game, "abandon_pick_needed", None)
        if abandon_needed is not None and abandon_needed():
            return
        joining = min(self._owed_survivors, free_seats(game))
        if joining <= 0:
            return
        self._owed_survivors -= joining
        self._applying_rewards = True
        try:
            notes = apply_effects(game, [{"type": "survivors", "amount": joining}])
        finally:
            self._applying_rewards = False
        if notes:
            game.say(self._rewards_message(notes))

    def restore_stage(self, mission_id, index):
        """Put a mission back at stage `index` (loading a save). False (nothing changes) for an unknown mission, a plain
        mission or an index outside its stages."""
        state = self.missions.get(mission_id)
        stages = state["mission"].get("stages") if state else None
        if not stages or not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(stages):
            return False
        self._set_stage(state, index)
        return True

    def _set_stage(self, state, index):
        """Make stage `index` current: new view, fresh progress."""
        state["stage"] = index
        state["data"] = _stage_view(state["mission"], index)
        state["progress"] = [0 for _ in state["data"].get("objectives", [])]
        stages = state["mission"].get("stages")
        if stages and stages[index].get("reveals") == "launch_pad":
            show_launch_pad()   # the secret Launch Pad appears on the map (also when loading a save that is at this stage)

    def _refresh_availability(self):
        """Unlock missions whose prerequisites have been completed."""
        for mission_id, state in self.missions.items():
            if state["status"] != "Locked":
                continue

            prerequisites = state["data"].get("prerequisites", [])

            if all(
                self.missions.get(pid, {}).get("status") == "Completed"
                for pid in prerequisites
            ):
                state["status"] = "Available"

    def get_available_missions(self):
        """Return missions that can currently be accepted."""
        self._refresh_availability()
        return [
            state["data"]
            for state in self.missions.values()
            if state["status"] == "Available"
        ]

    def get_active_missions(self):
        """Return missions currently being tracked."""
        return [
            state["data"]
            for state in self.missions.values()
            if state["status"] == "Active"
        ]

    def get_mission(self, mission_id):
        """Return mission data and runtime state."""
        return self.missions.get(mission_id)

    def accept_mission(self, game, mission_id):
        """Accept an available mission."""
        self._refresh_availability()
        state = self.missions.get(mission_id)

        if not state or state["status"] != "Available":
            return False

        state["status"] = "Active"
        self._set_stage(state, 0)
        self._clear_flags(mission_id)

        game.say(f"Mission accepted: {state['data']['title']}.")
        # A stockpile objective may already be satisfied by what the convoy holds right now.
        self._refresh_stockpiles(game, state)
        # A destination can already be reached when the mission is accepted (the player stands at or beyond it), and no
        # arrival is coming to credit it. Collection missions are not back-filled: they count only what is collected
        # after acceptance.
        position = getattr(game, "position", None)
        if position is not None:
            self.on_destination_reached(game, position)
        self._check_completion(game, mission_id)
        return True

    def on_resource_collected(self, game, resource, amount):
        """Track newly collected fuel, food, water, or scrap."""
        if self._applying_rewards:
            return

        if not isinstance(amount, (int, float)) or amount <= 0:
            return

        self._update_objectives(
            game,
            "collection",
            lambda objective: objective.get("resource") == resource,
            amount,
        )

    @staticmethod
    def _refresh_stockpiles(game, state):
        """Set every level objective's progress to what the convoy holds now: "stockpile" (a resource, capped at the
        target) and "vehicle" (1 while the convoy owns that vehicle type).

        Unlike collection, this is a level, not a running total: it can go down again when the resource is spent or the
        vehicle is lost."""
        owned = None
        for index, objective in enumerate(state["data"].get("objectives", [])):
            if objective.get("type") == "vehicle":
                owned = owned_vehicle_names(game) if owned is None else owned
                wanted = str(objective.get("vehicle", "")).strip().lower()
                state["progress"][index] = 1 if wanted in owned else 0
                continue
            if objective.get("type") != "stockpile":
                continue
            held = getattr(game, objective.get("resource", ""), 0)
            if not isinstance(held, (int, float)) or isinstance(held, bool):
                held = 0
            state["progress"][index] = max(0, min(objective.get("target", 1), held))

    def on_resources_changed(self, game):
        """Re-read what the convoy holds: updates the progress of active stockpile missions and completes those that
        are met. Cheap, so it is safe to call often: Game.gain / gain_cargo and the fuel effect call it when supplies
        rise (so headless play completes missions), and main.py calls it every frame while playing (so the missions
        screen also shows a drop after supplies were spent)."""
        if self._applying_rewards:
            return

        self._check_escorts(game)   # an escorted special survivor who is gone fails the mission at once
        self.check_failures(game)   # a guarded vehicle that is gone fails the mission at once
        self.settle_owed_survivors(game)   # reward survivors who had no seat join as soon as one is free

        for mission_id, state in list(self.missions.items()):
            if state["status"] != "Active":
                continue
            if any(o.get("type") in LEVEL_TYPES for o in state["data"].get("objectives", [])):
                self._check_completion(game, mission_id)

    def check_failures(self, game):
        """Fail every Active mission whose "vehicle_lost" condition holds: the convoy no longer owns the vehicle (it was
        destroyed, abandoned or given up) and the mission has reached the stage the guard starts at ("from_stage": the
        stage after the one that hands the vehicle out). Stateless, so it needs nothing in the save file. Does nothing
        once the run is over: the vehicles are then part of the ending, not a loss."""
        if getattr(game, "status", "playing") != "playing":
            return
        owned = owned_vehicle_names(game)
        for mission_id, state in list(self.missions.items()):
            if state["status"] != "Active":
                continue
            for condition in state["mission"].get("failure_conditions") or []:
                if condition.get("type") != "vehicle_lost" or state["stage"] < condition.get("from_stage", 0):
                    continue
                if str(condition["vehicle"]).strip().lower() not in owned:
                    self.fail_mission(game, mission_id, condition.get("reason") or f"The {condition['vehicle']} is lost.")
                    break

    # ---- "escort" objectives: keep a special survivor (objective "special": key) alive and aboard until the run ends ----
    def note_launched(self, key):
        """The special survivor `key` lifted off by rocket (effect_handler.launch_special). He is gone from the convoy
        on purpose, so he no longer counts as a missing escort (the mission that guarded him is finished next)."""
        self._launched.add(key)

    def _escort_aboard(self, game, key):
        """True while the special survivor `key` is in the convoy (a survivor who left or died is absent), or when he
        has left by rocket on purpose."""
        return key in self._launched or not special_keys_absent(game, [key])

    def _escorts(self, state):
        """[(index, objective)] of the unmet escort objectives of an active mission's current stage."""
        return [(i, o) for i, o in enumerate(state["data"].get("objectives", []))
                if o.get("type") == "escort" and state["progress"][i] < o.get("target", 1)]

    def _guarded_keys(self, state):
        """Special survivors an active mission must keep aboard right now: the ones of the stage's unmet escort
        objectives, and the ones a MET event objective brought aboard (event objective "escorts": key). The second kind
        guards the stretch between the event and the escort stage, so losing him there fails the mission at once."""
        keys = [objective["special"] for _, objective in self._escorts(state)]
        progress = state["progress"]
        for index, objective in enumerate(state["data"].get("objectives", [])):
            key = objective.get("escorts")
            if (objective.get("type") == "event" and key and index < len(progress)
                    and progress[index] >= objective.get("target", 1) and key not in keys):
                keys.append(key)
            key = objective.get("guards")   # guarded while the objective is still open (the event that sends him off)
            if key and index < len(progress) and progress[index] < objective.get("target", 1) and key not in keys:
                keys.append(key)
        return keys

    def _check_escorts(self, game):
        """Fail every active mission whose escorted survivor is no longer in the convoy (left, died or was lost)."""
        for mission_id, state in list(self.missions.items()):
            if state["status"] != "Active":
                continue
            for key in self._guarded_keys(state):
                if not self._escort_aboard(game, key):
                    self.fail_mission(game, mission_id, f"{special_name(key)} is no longer in the convoy.")
                    break

    def _deliveries(self, state):
        """[(index, objective)] of the unmet "deliver" objectives of an active mission's current stage."""
        return [(i, o) for i, o in enumerate(state["data"].get("objectives", []))
                if o.get("type") == "deliver" and state["progress"][i] < o.get("target", 1)]

    @staticmethod
    def _children_aboard(game):
        """How many of the survivor records are children (after the evacuation they are the people who boarded)."""
        manager = getattr(game, "survivor_manager", None)
        return sum(1 for survivor in getattr(manager, "survivors", ()) if survivor.get("is_child"))

    def _end_problem(self, game, mission_id, objective, escaped):
        """Why an escort / deliver objective is NOT met now that the run is over (None: it is met). `escaped` is True
        when the run was won (the Pacific evacuation succeeded and the survivor records are the people who boarded)."""
        if objective.get("type") == "escort":
            key = objective["special"]
            if escaped and self._escort_aboard(game, key):
                return None
            return f"{special_name(key)} did not reach the ship."
        if not escaped:
            return "The convoy never reached the ship."
        vehicle = objective.get("vehicle")
        if vehicle and str(vehicle).strip().lower() not in owned_vehicle_names(game):
            return f"The {vehicle} did not reach the ship."
        wanted = objective.get("children")
        if wanted and self._children_aboard(game) < wanted:
            return f"Only {self._children_aboard(game)} of the {wanted} children needed reached the ship."
        keys = objective.get("special_any")
        flag = objective.get("if_flag")
        if keys and (not flag or self.has_flag(mission_id, flag)) and special_keys_absent(game, keys):
            return f"None of {objective.get('group', 'them')} reached the ship."   # absent = none of the keys is aboard
        return None

    def delivery_status(self, game, mission_id, objective):
        """(text, met_now) for the missions screen's live counter of a "deliver" objective: how the convoy stands right
        now against what the ship will ask for. It is a snapshot of the convoy, not a promise: the evacuation trims the
        survivors to the berths, so who is "aboard" now may still be left on the dock (on_run_ended decides)."""
        parts, met = [], True
        wanted = objective.get("children")
        if wanted:
            have = self._children_aboard(game)
            parts.append(f"{have}/{wanted} now")
            met = met and have >= wanted
        vehicle = objective.get("vehicle")
        if vehicle:
            have_it = str(vehicle).strip().lower() in owned_vehicle_names(game)
            parts.append("with us" if have_it else "lost")
            met = met and have_it
        keys = objective.get("special_any")
        flag = objective.get("if_flag")
        if keys and (not flag or self.has_flag(mission_id, flag)):
            count = sum(1 for key in keys if not special_keys_absent(game, [key]))
            parts.append(f"{count} of {objective.get('group', 'them')}")
            met = met and count >= 1
        return ", ".join(parts) or "at the ship", met

    def on_run_ended(self, game):
        """The run is over (main.py calls this every frame once Game.status is no longer "playing"; it does nothing
        when no escort / deliver objective is pending). Such an objective is met when the run was WON (the Pacific
        evacuation succeeded: evacuation.complete_evacuation trims the survivor records to the people who boarded) and
        what it asks for holds (an escorted special survivor aboard; a "deliver" objective's vehicle still in the
        convoy, enough children aboard, one of its "special_any" survivors aboard); otherwise the mission fails. A lost
        run is never a success, even though a ship with no berths ends the run as "lost" with Game.survivors untouched."""
        status = getattr(game, "status", "playing")
        if status == "playing":
            return
        escaped = status == "won"
        for mission_id, state in list(self.missions.items()):
            if state["status"] != "Active":
                continue
            pending = self._escorts(state) + self._deliveries(state)
            if not pending:
                continue   # nothing waiting: a stockpile / vehicle mission must not complete after the run ended
            for index, objective in pending:
                problem = self._end_problem(game, mission_id, objective, escaped)
                if problem:
                    self.fail_mission(game, mission_id, problem)
                    break
                state["progress"][index] = objective.get("target", 1)
            else:
                self._check_completion(game, mission_id)

    def on_destination_reached(self, game, stop_id):
        """Track arrival at a specific map stop."""
        self._update_objectives(
            game,
            "destination",
            lambda objective: self._stop_matches(objective, stop_id),
            1,
        )

    @staticmethod
    def _stop_matches(objective, stop_id):
        """True if arriving at stop_id satisfies a destination objective."""
        if "node_flag" in objective:
            try:
                return bool(NODES[stop_id].get(objective["node_flag"]))
            except (IndexError, KeyError, TypeError, AttributeError):
                return False
        if "min_axis" in objective:
            try:
                return NODES[stop_id]["axis"] >= objective["min_axis"]
            except (IndexError, KeyError, TypeError):
                return False
        return stop_id in objective.get("stop_ids", [objective.get("stop_id")])

    def on_journey_completed(self, game):
        """The convoy arrived at a stop: counts for "travel" objectives (with "vehicle": only if that vehicle is owned)."""
        owned = owned_vehicle_names(game)

        def matches(objective):
            wanted = objective.get("vehicle")
            return wanted is None or str(wanted).strip().lower() in owned

        self._update_objectives(game, "travel", matches, 1)

    def _waiting_for_event(self, event_id):
        """Ids of the active missions whose current stage still waits for this mission event."""
        waiting = []
        for mission_id, state in self.missions.items():
            if state["status"] != "Active":
                continue
            for index, objective in enumerate(state["data"].get("objectives", [])):
                if (objective.get("type") == "event" and objective.get("event_id") == event_id
                        and state["progress"][index] < objective.get("target", 1)):
                    waiting.append(mission_id)
                    break
        return waiting

    def on_event_resolved(self, game, event_id, failed=False, flag=None):
        """The player picked a choice of a mission event (not a "declines_mission" one): its "event" objective is done.
        `flag` is the choice's "mission_flag" (remembered for the mission that waited for the event). `failed` is True
        when the choice was risky and its roll went wrong: a mission with an "event_failed" failure condition for this
        event fails then, and the event does not count as done."""
        self._declined.pop(event_id, None)
        waiting = self._waiting_for_event(event_id)
        if flag:
            for mission_id in waiting:
                self.set_flag(mission_id, flag)
        if failed:
            for mission_id in waiting:
                for condition in self.missions[mission_id]["mission"].get("failure_conditions") or []:
                    if condition.get("type") == "event_failed" and condition.get("event_id") == event_id:
                        self.fail_mission(game, mission_id, condition.get("reason") or "It went wrong.")
                        break
        # A mission that just failed is no longer Active, so the objective update below leaves it alone.
        self._update_objectives(game, "event", lambda objective: objective.get("event_id") == event_id, 1)

    def on_event_declined(self, game, event_id):
        """The player said "not now" to a mission event: it does not count, and comes back at the next stop."""
        self._declined[event_id] = getattr(game, "travel_count", 0)

    def pending_event_ids(self, game):
        """Ids of the mission events that are ready: every other objective of the stage is met, the event is not."""
        ready = []
        for state in self.missions.values():
            if state["status"] != "Active":
                continue
            self._refresh_stockpiles(game, state)
            objectives = state["data"].get("objectives", [])
            progress = state["progress"]
            waiting = [i for i, o in enumerate(objectives)
                       if o.get("type") == "event" and progress[i] < o.get("target", 1)]
            others_met = all(progress[i] >= o.get("target", 1)
                             for i, o in enumerate(objectives) if o.get("type") not in ("event", *END_OF_RUN_TYPES))
            if waiting and others_met and self._is_here(game, objectives[waiting[0]]):
                ready.append(objectives[waiting[0]]["event_id"])
        return ready

    @staticmethod
    def _is_here(game, objective):
        """False while an event objective with "at_node_flag" waits for a stop that the convoy is not at (game.position)."""
        flag = objective.get("at_node_flag")
        position = getattr(game, "position", None)
        if not flag or position is None:
            return True
        try:
            return bool(NODES[position].get(flag))
        except (IndexError, KeyError, TypeError):
            return False

    @staticmethod
    def show_saved_stops(saved_missions):
        """Loading a save: put back the secret stops that the saved stages have revealed (saved_missions: id -> {"stage": n}),
        BEFORE the saved position is checked against the map. (_set_stage does the same later, for the running game.)"""
        for mission in MISSIONS:
            stages = mission.get("stages") or []
            stage = (saved_missions.get(mission["id"]) or {}).get("stage", 0)
            if 0 <= stage < len(stages) and stages[stage].get("reveals") == "launch_pad":
                show_launch_pad()

    def open_stage_event(self, game):
        """Open the dedicated event of a stage that is ready. Only at a stop on the convoy screen with nothing else
        open (never mid-journey). An event the player declined waits for the next arrival. Returns True if one opened.
        Call it after an arrival and once a frame while playing (main.py)."""
        manager = getattr(game, "event_manager", None)
        if (manager is None or game.status != "playing" or game.journey or getattr(game, "evacuation", None)
                or manager.active or manager.result or game.screen != "convoy"
                or getattr(game, "confirm_popup", None) or getattr(game, "site_picker", False)
                or game.abandon_pick_needed()):
            return False
        for event_id in self.pending_event_ids(game):
            if self._declined.get(event_id, -1) >= getattr(game, "travel_count", 0):
                continue
            if manager.start_event(game, event_id, announce="Mission"):
                return True
        return False

    def on_survivors_recruited(self, game, amount=1):
        """Track newly recruited survivors."""
        if self._applying_rewards:
            return

        if not isinstance(amount, (int, float)) or amount <= 0:
            return

        self._update_objectives(
            game,
            "rescue",
            lambda objective: True,
            amount,
        )

    def _update_objectives(
        self, game, objective_type, matches, amount
    ):
        """Update matching objectives across all active missions."""
        for mission_id, state in self.missions.items():
            if state["status"] != "Active":
                continue

            objectives = state["data"].get("objectives", [])

            for index, objective in enumerate(objectives):
                if objective.get("type") != objective_type:
                    continue

                if not matches(objective):
                    continue

                target = objective.get("target", 1)
                current = state["progress"][index]
                state["progress"][index] = min(
                    target, current + amount
                )

            self._check_completion(game, mission_id)

    def _check_completion(self, game, mission_id):
        """Complete a mission once all objectives are met."""
        state = self.missions[mission_id]

        if state["status"] != "Active":
            return False

        objectives = state["data"].get("objectives", [])

        # Stockpile objectives are levels: re-read them now so the check below never uses a stale amount.
        self._refresh_stockpiles(game, state)

        if not all(
            state["progress"][index] >= objective.get("target", 1)
            for index, objective in enumerate(objectives)
        ):
            return False

        stages = state["mission"].get("stages")
        if stages and state["stage"] < len(stages) - 1:
            return self._advance_stage(game, mission_id, state, stages)

        # Change state before applying rewards to prevent duplicate claims.
        state["status"] = "Completed"

        # Rewards are not progress: don't let them advance other missions.
        self._applying_rewards = True

        # A mission finished by the run ending (an escort to the ship) pays nothing: the convoy has left the game's map,
        # and a survivors reward would change the final head count.
        rewards = state["data"].get("rewards", []) if getattr(game, "status", "playing") == "playing" else []
        try:
            notes = apply_rewards(game, rewards)
        finally:
            self._applying_rewards = False

        game.say(compose((f"Mission completed: {state['data']['title']}!", "good")))

        if notes:
            game.say(self._rewards_message(notes))

        achieve = getattr(game, "_achieve", None)
        if achieve is not None:
            achieve("on_mission", mission_id)   # achievements.AchievementTracker.on_mission ("Presidential Protection")

        self._refresh_availability()
        # The rewards may have lifted a stockpile past another mission's target (rewards themselves are never progress,
        # but what they leave in the cargo hold is what the convoy holds). The status is already "Completed", so this
        # cannot loop.
        self.on_resources_changed(game)
        return True

    @staticmethod
    def _rewards_message(notes):
        """"Rewards: a; b" as one Marked message that keeps the good / bad marks of every reward note. A note without
        marks (a plain str) is a reward, so it is drawn as good news."""
        text, marks = "Rewards: ", []
        for index, item in enumerate(notes):
            if index:
                text += "; "
            item_marks = list(getattr(item, "marks", ())) or ([(0, len(str(item)), "good")] if str(item) else [])
            marks += [(a + len(text), b + len(text), tone) for a, b, tone in item_marks]
            text += str(item)
        return Marked(text, marks)

    def _advance_stage(self, game, mission_id, state, stages):
        """The current stage is done: pay its rewards, move to the next one (which may already be met)."""
        finished = stages[state["stage"]]
        self._applying_rewards = True   # stage rewards are not progress either
        try:
            notes = apply_rewards(game, finished.get("rewards", []))
        finally:
            self._applying_rewards = False
        self._set_stage(state, state["stage"] + 1)
        game.say(compose((f"Stage complete: {finished.get('title', 'Stage')}.", "good"),
                         f" Next: {state['data'].get('stage_title', '')}."))
        if notes:
            game.say(self._rewards_message(notes))
        # Like accept_mission: a destination of the new stage may already be reached, and levels may already hold.
        position = getattr(game, "position", None)
        if position is not None:
            self.on_destination_reached(game, position)
        self._check_completion(game, mission_id)
        return True

    def fail_mission(self, game, mission_id, reason=""):
        """Fail an active mission."""
        state = self.missions.get(mission_id)

        if not state or state["status"] != "Active":
            return False

        state["status"] = "Failed"
        game.say(compose((f"Mission failed: {state['data']['title']}.", "bad"), *((f" {reason}",) if reason else ())))
        return True

    def abandon_mission(self, game, mission_id):
        """Abandon an active mission."""
        state = self.missions.get(mission_id)

        if not state or state["status"] != "Active":
            return False

        # Abandoning returns the mission to the board so it can be accepted
        # again; a permanent status here would lock every mission that
        # lists it as a prerequisite.
        state["status"] = "Available"
        self._set_stage(state, 0)
        self._clear_flags(mission_id)
        game.say(f"Mission abandoned: {state['data']['title']}.")
        return True

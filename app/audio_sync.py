"""Per-frame sound and music upkeep of THE LAST CONVOY (no gameplay, no drawing: it only tells the sound and music managers what
the game is doing right now). Not to be confused with game/audio.py, the Game mixin; this module is the main loop's side of it.

main.py keeps one `audio = AudioSync()` and calls:
  audio.update(game, away)   once per frame (after the journey clock): the engine loop, sound preloading, music ducking and the
                             zombie / event sounds of the open event popup and its result popup. `away` is focus.away.
  audio.choose(choice)       when the player picks an option of an event popup (0, 1, ...): the result popup plays that option's sound.
"""
from sound_manager import EVENT_GROUP_PRELOAD, cue_for_event, cue_for_choice, loop_seconds_for_event, seconds_for_event


class AudioSync:
    """Which event's sound the result popup plays again, and which option was picked on it."""

    def __init__(self):
        self.event = None         # the event whose sound the result popup of its chosen option plays again (None: none)
        self.restarted = False    # the result popup's sound has been started from the beginning
        self.choice = None        # which option (0, 1, ...) the player picked on that event

    def choose(self, choice):
        """The player picked option `choice` of the open event popup."""
        self.choice = choice

    def update(self, game, away):
        """One frame of sound and music upkeep. `away`: the window lost focus or is minimized (event sounds pause)."""
        # hold: while a journey is only interrupted (event, result, abandon popup, pause menu) the engine pauses and carries on
        # from the same spot; it fades out only when the journey has really ended (arrival, run over).
        game.sound_manager.set_loop("engine", game.travelling(),
                                    hold=bool(game.journey) and game.status == "playing")
        # Sounds are loaded a few ms per frame, only the groups that are likely soon (sound_manager.PRELOAD_GROUPS): the everyday
        # ones (ambushes and sirens included) from the start, the port when the evacuation opens, a mission's own sounds when it is accepted.
        game.sound_manager.preload_for_missions(game.mission_manager)   # A Little Sweetness / Strange Music: their sounds load once accepted
        # The chosen background's own events (Civilian: the community garden) and the unlocked special survivor events load too, so none
        # of them has to be read from disk when its popup opens. The background only counts once the game has started.
        if game.started:
            game.sound_manager.request_group("startup")   # the everyday sounds load once the run begins, not at launch (free once queued)
            game.sound_manager.preload_for_background(game.background)
        if game.achievements is not None:
            game.sound_manager.preload_for_event_groups(
                EVENT_GROUP_PRELOAD if game.sandbox else game.achievements.unlocked_event_groups())   # (sandbox allows every group)
        game.sound_manager.preload_for_event(game.event_manager.current_event)
        game.sound_manager.update_preload()
        # The music stays dipped for the whole journey (engine, event popups, results), so it doesn't pump up and down at
        # every stop. It goes much quieter while an event popup's sound plays, and only returns to full once the journey ends.
        journey_on = bool(game.journey) and game.status == "playing"
        event_sfx = game.sound_manager.event_sound_playing()
        game.music_manager.set_ducking(
            game.sound_manager.enabled and (journey_on or event_sfx), deep=event_sfx)
        # Zombie sounds of the open event popup (sound_manager.EVENT_SOUNDS): they play while the popup is open, pause while the
        # pause menu is over it (or the window is out of focus) and fade out once the choice is made.
        # After a choice the result popup plays the sound of the chosen option (sound_data.EVENT_CHOICE_SOUNDS), or the event's own
        # sound again when that option has none. The event is remembered while it is open, and its result uses it until dismissed.
        open_event = game.event_manager.current_event
        if open_event:
            self.event, self.restarted, self.choice = open_event, False, None
        elif not game.event_result:
            self.event = None
        sound_event = open_event or (self.event if game.event_result else None)
        if sound_event is open_event:
            event_cue = cue_for_event(sound_event) if game.status == "playing" else None
        else:
            event_cue = cue_for_choice(sound_event, self.choice) if game.status == "playing" else None
            if not self.restarted:   # the result has just opened: its sound starts from the beginning
                self.restarted = True
                game.sound_manager.restart_event_sound()
                if event_cue != cue_for_event(sound_event):   # a sound of its own: the description's sound fades out first
                    game.sound_manager.set_event_sound(None, active=False, hold=False)
        game.sound_manager.set_event_sound(event_cue, active=not (game.popups_suspended() or away),
                                           hold=event_cue is not None,
                                           seconds=seconds_for_event(sound_event),
                                           loop_seconds=loop_seconds_for_event(sound_event))

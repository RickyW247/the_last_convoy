
"""Sound effect management for THE LAST CONVOY."""

import random
import time
from pathlib import Path

import pygame

from config import TYPING_SOUND_INTERVAL_MS
from platform_web import IS_WEB
from data.sound_data import (   # the data lives in sound_data.py; re-exported here so older imports keep working
    BUTTON_CLICK_SOUNDS, DEFAULT_CLICK, BUTTON_CLICK_FOLDER, TYPING_SOUND_FOLDER,
    TYPING_SOUND_PATTERN, TYPING_SOUND_COUNT, LOOP_SOUNDS, LOOP_SOUND_FOLDER, LOOP_FADE_IN_MS,
    LOOP_FADE_OUT_MS, ZOMBIE_SOUND_FOLDER, ZOMBIE_SOUND_PATTERN, ZOMBIE_SOUND_COUNT,
    ZOMBIE_LAYERS, ZOMBIE_MAX_LAYERS, ZOMBIE_LAYER_STAGGER_MS, ZOMBIE_SOUND_GAIN,
    HORDE_SECTIONS, HORDE_FADE_MS, EVENT_SOUND_SECONDS, EVENT_SOUND_FADE_MS,
    EVENT_SFX, EVENT_SOUND_FOLDER,
    EVENT_SFX_FADE_PREFIXES, EVENT_BED_GAIN, EVENT_BED_LOOPS, EVENT_BED_FADE_IN_MS,
    DEFAULT_EVENT_SOUND, EVENT_SOUNDS, EVENT_TRIGGER_SOUNDS, EVENT_SOUND_DURATIONS, EVENT_LOOP_SECONDS,
    PRELOAD_GROUPS, EVENT_PRELOAD, EVENT_TRIGGER_PRELOAD, MISSION_PRELOAD, BACKGROUND_PRELOAD, EVENT_GROUP_PRELOAD,
    loop_seconds_for_event, REPAIR_SOUND, REPAIR_SOUND_SECONDS, REPAIR_SOUND_FADE_MS,
    SCAVENGE_SOUND, SCAVENGE_SOUND_SECONDS, SCAVENGE_SOUND_FADE_MS, SCAVENGE_ZIPPER_SOUND, SCAVENGE_ZIPPER_GAP_MS, WRECK_SOUND, WRECK_SOUND_SECONDS, WRECK_SOUND_FADE_MS,
    AMBUSH_SOUND, AMBUSH_SOUND_SECONDS, AMBUSH_SOUND_FADE_MS,
    seconds_for_event, cue_for_event, cue_for_choice, EVENT_CHOICE_SOUNDS, cue_list, _normal_label,
    _label_to_file,
)


# The sound-effect folder next to this file, so the audio works wherever the game is launched from.
_DEFAULT_SOUND_DIR = Path(__file__).resolve().parent / "assets" / "sound_effects"


class SoundManager:
    def __init__(self, sound_dir=None, volume=0.5):
        self.sound_dir = _DEFAULT_SOUND_DIR if sound_dir is None else Path(sound_dir)
        self.volume = max(0.0, min(1.0, float(volume)))
        self.enabled = True
        self.sounds = {}
        self.loops = {}                        # LOOP_SOUNDS name -> loaded Sound
        self.loop_channels = {}                # LOOP_SOUNDS name -> the channel it plays on
        self.loop_paused = {}                  # LOOP_SOUNDS name -> True while its channel is paused (see set_loop)
        self.initialized = False
        self._last_typing = -10_000           # time (ms) of the last typing sound
        self.typing_sounds = []               # the loaded keypress sounds (TYPING_SOUND_PATTERN)
        self._last_typing_index = -1          # which one played last, so the same one never plays twice in a row
        self.click_files = _label_to_file()   # button label -> sound file (BUTTON_CLICK_SOUNDS)
        self.pending_label = None             # the label of the button just pressed (see note_button)
        self.zombie_sounds = []               # the zombie clips loaded so far (grows while the preload queue runs)
        self.zombie_files = {}                # clip number -> path (every clip that can be loaded)
        self.zombie_loaded = set()            # clip numbers already in zombie_sounds
        self.zombie_failed = set()            # clip numbers whose file is missing / unreadable
        self.horde_files = {}                 # HORDE_SECTIONS name -> (path, loops, gain)
        self.horde_failed = set()
        self._preload_queue = []              # [(kind, key)] still to load, the next one LAST (see update_preload)
        self._requested_groups = set()        # PRELOAD_GROUPS names already queued
        self._effect_fades = []               # (channel, Sound, stop time in ms, fade ms) of the play_effect sounds that are timed (see update_effects)
        self._effect_pending = []             # (start time in ms, name, seconds, fade ms, tag) of the play_effect sounds that start later (delay_ms)
        self._effect_channels = {}            # tag -> (channel, Sound) of the last play_effect sound started under that tag (see fade_effect)
        self._sound_by_path = {}              # path -> Sound, so two effects on one file (the soft jingle) share one copy in memory
        self.zombie_layers = [self.new_zombie_layer() for _ in range(min(ZOMBIE_LAYERS, ZOMBIE_MAX_LAYERS))]   # one dict per layer (see set_zombies)
        self.horde_sounds = {}                # HORDE_SECTIONS name -> (Sound, loops, gain)
        self.horde_section = None             # the section set_horde started last (None: silent)
        self.horde_channel = None             # the channel it plays on
        self.horde_sound = None               # the Sound playing on it (see channel_plays)
        self.horde_paused = False             # True while that channel is paused (see set_horde)
        self.event_sfx = {}                   # EVENT_SFX name -> (Sound, gain): only the ones loaded so far (see get_event_sfx)
        self.event_sfx_files = {}             # EVENT_SFX name -> (path, gain): every effect that CAN be loaded (nothing is read at startup)
        self.event_sfx_failed = set()         # names whose file is missing or unreadable (not tried again)
        self.event_sfx_name = None            # the effect set_event_sfx played last for the open popup (None: none yet)
        self.event_sfx_channel = None         # the channel it plays on
        self.event_sfx_sound = None           # the Sound playing on it (see channel_plays)
        self.event_sfx_paused = False         # True while that channel is paused (see set_event_sfx)
        self.event_bed_name = None            # the ambient bed set_event_bed played last for the open popup (None: none yet)
        self.event_bed_channel = None         # the channel it plays on
        self.event_bed_sound = None           # the Sound playing on it (see channel_plays)
        self.event_bed_paused = False         # True while that channel is paused (see set_event_bed)
        self._event_tick = 0                  # time (ms) of the last set_event_sound call
        self._event_cue = None                # the cue of the popup the clock below belongs to
        self._event_active = False            # True while that popup's sound is allowed to play (not paused by the pause menu)
        self.event_sound_elapsed_ms = 0       # how long that popup's sound has played (not counting pauses)
        self.event_sound_finished = False     # True once EVENT_SOUND_SECONDS are up: it fades out and stays silent
        self.event_seq_index = 0              # which effect of a ("sfx_seq", (a, b, ...)) cue is playing now (see set_event_sound)
        self.event_seq_len = 0                # how many effects the open popup's sequence has (0: no sequence)

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            self.initialized = True

            # Different sounds can play simultaneously.
            pygame.mixer.set_num_channels(16)

            # Every file named in BUTTON_CLICK_SOUNDS (and the default click) is loaded once from the button_clicks
            # folder. The sound is stored under its plain file name ("click5.wav"), which is what click_sound_for() returns.
            files = set(BUTTON_CLICK_SOUNDS) | {DEFAULT_CLICK}
            self.load_sounds({filename: f"{BUTTON_CLICK_FOLDER}/{filename}" for filename in sorted(files)})
            self.load_loops()
            self.load_typing_sounds()
            # The big sounds are NOT read here (that stalled the startup): they are registered, then loaded a little at a
            # time by update_preload(), which main() calls every frame. Anything needed earlier loads on the spot.
            self.register_zombie_sounds()
            self.register_horde_sounds()
            self.load_event_sfx()
            # (the "startup" group is NOT queued here any more: main() requests it once the game has started)

        except pygame.error as exc:
            print(f"Sound initialization failed: {exc}")

    @staticmethod
    def channel_plays(channel, sound):
        """True while `channel` is still playing `sound`. A channel that is only kept is not enough: when its sound has
        ended, the mixer gives the same channel to the next sound that starts, and a kept channel would then be taken
        for the old sound (and faded out or paused by mistake, which cut the new sound again and again)."""
        if channel is None or sound is None:
            return False
        try:
            return bool(channel.get_busy()) and channel.get_sound() is sound   # (a paused channel still counts as busy)
        except pygame.error:
            return False

    def load_sound(self, name, filename):
        """Load one sound effect."""
        if not self.initialized:
            return False

        path = self.sound_dir / filename

        if not path.is_file():
            print(f"Sound file not found: {path}")
            return False

        try:
            sound = pygame.mixer.Sound(str(path))
            sound.set_volume(self.volume)
            self.sounds[name] = sound
            return True

        except pygame.error as exc:
            print(f"Could not load sound {filename}: {exc}")
            return False

    def load_loops(self):
        """Load every file of LOOP_SOUNDS (kept apart from the click sounds). A missing file only means silence."""
        for name, (filename, _gain) in LOOP_SOUNDS.items():
            path = self.sound_dir / LOOP_SOUND_FOLDER / filename
            if IS_WEB and path.suffix.lower() == ".mp3":
                path = path.with_suffix(".ogg")   # see tools/convert_audio.py
            try:
                self.loops[name] = pygame.mixer.Sound(str(path))
            except (pygame.error, FileNotFoundError, OSError) as exc:
                print(f"Could not load looping sound {path}: {exc}")

    def set_loop(self, name, active, hold=False):
        """Keep a looping sound (LOOP_SOUNDS) playing while `active`. When not active: with `hold` (the activity is only
        interrupted, e.g. an event popup) the sound is paused and carries on from the same spot; without it, it fades out.
        Cheap enough to call every frame with the current state; it follows the sound-effect volume and the enabled switch."""
        sound = self.loops.get(name)
        if not self.initialized or sound is None:
            return
        channel = self.loop_channels.get(name)
        playing = self.channel_plays(channel, sound)
        if not playing:
            self.loop_paused[name] = False   # stopped, or cut by stop_all(): nothing to resume
        paused = self.loop_paused.get(name, False)

        if not (active and self.enabled):
            if playing and not paused:
                if hold and self.enabled:
                    channel.pause()
                    self.loop_paused[name] = True
                else:
                    channel.fadeout(LOOP_FADE_OUT_MS)
            elif playing and paused and not hold:   # the journey ended while it was paused
                channel.stop()
                self.loop_paused[name] = False
            return

        sound.set_volume(self.volume * LOOP_SOUNDS[name][1])
        if playing and paused:
            channel.unpause()
            self.loop_paused[name] = False
        elif not playing:
            self.loop_channels[name] = sound.play(loops=-1, fade_ms=LOOP_FADE_IN_MS)

    def load_sounds(self, sound_files):
        """Load multiple sounds from a name-to-filename dictionary."""
        for name, filename in sound_files.items():
            self.load_sound(name, filename)

    def play_sound(self, name):
        """Play a loaded sound effect."""
        if not self.initialized or not self.enabled:
            return False

        sound = self.sounds.get(name)
        if sound is None:
            return False

        sound.set_volume(self.volume)
        return sound.play() is not None

    def load_typing_sounds(self):
        """Load keypress-001.wav ... keypress-032.wav from the keyboard_clicks folder. Files that are missing or cannot be
        read are skipped, so a few gaps only mean less variety."""
        folders = [self.sound_dir / TYPING_SOUND_FOLDER,
                   self.sound_dir.parent / "sound_effect" / TYPING_SOUND_FOLDER]
        folder = next((f for f in folders if f.is_dir()), None)
        if folder is None:
            print(f"Typing sound folder not found: {folders[0]}")
            return
        for number in range(1, TYPING_SOUND_COUNT + 1):
            path = folder / TYPING_SOUND_PATTERN.format(number)
            try:
                self.typing_sounds.append(pygame.mixer.Sound(str(path)))
            except (pygame.error, FileNotFoundError, OSError) as exc:
                print(f"Could not load typing sound {path}: {exc}")

    def register_zombie_sounds(self):
        """Note zombie-1.wav ... zombie-24.wav of the zombie_sounds folder (nothing is read yet, see load_zombie)."""
        folder = self.sound_dir / ZOMBIE_SOUND_FOLDER
        for number in range(1, ZOMBIE_SOUND_COUNT + 1):
            self.zombie_files[number] = folder / ZOMBIE_SOUND_PATTERN.format(number)

    def load_zombie(self, number):
        """Load one zombie clip into zombie_sounds (True when it is loaded). Missing files are skipped, reported once."""
        if number in self.zombie_loaded:
            return True
        path = self.zombie_files.get(number)
        if path is None or number in self.zombie_failed:
            return False
        try:
            self.zombie_sounds.append(pygame.mixer.Sound(str(path)))
        except (pygame.error, FileNotFoundError, OSError) as exc:
            print(f"Could not load zombie sound {path}: {exc}")
            self.zombie_failed.add(number)
            return False
        self.zombie_loaded.add(number)
        return True

    @staticmethod
    def new_zombie_layer():
        """The state of one zombie layer: its channel, whether it is paused, the clip it played last, whether it
        starts fresh (after silence: it waits its stagger time first) and when its next clip may start (ms)."""
        return {"channel": None, "sound": None, "paused": False, "last": -1, "fresh": True, "next_at": 0}

    def set_zombie_layers(self, count):
        """Change how many zombie layers play at once, from 0 to ZOMBIE_MAX_LAYERS (extra layers fade out; new ones
        start staggered)."""
        count = max(0, min(ZOMBIE_MAX_LAYERS, int(count)))
        for layer in self.zombie_layers[count:]:
            if self.channel_plays(layer["channel"], layer["sound"]):
                layer["channel"].fadeout(LOOP_FADE_OUT_MS)
        del self.zombie_layers[count:]
        while len(self.zombie_layers) < count:
            self.zombie_layers.append(self.new_zombie_layer())

    def set_zombies(self, active, hold=False, fade_ms=None):
        """Keep ZOMBIE_LAYERS layers of random zombie clips playing while `active` (call it every frame). Each layer
        plays one clip after another; the layers overlap, which makes the crowd. When not active: with `hold` the
        clips are paused and carry on later; without it they fade out."""
        if not self.initialized or not self.zombie_files:
            return
        run = active and self.enabled
        if run and not self.zombie_sounds:   # needed before the queue got to them: load one now (the rest follow)
            if not any(self.load_zombie(n) for n in sorted(self.zombie_files)):
                return
        now = pygame.time.get_ticks()

        for i, layer in enumerate(self.zombie_layers):
            channel = layer["channel"]
            playing = self.channel_plays(channel, layer["sound"])
            if not playing:
                layer["paused"] = False

            if not run:
                if playing and not layer["paused"]:
                    if hold and self.enabled:
                        channel.pause()
                        layer["paused"] = True
                    else:
                        channel.fadeout(fade_ms or LOOP_FADE_OUT_MS)
                elif playing and layer["paused"] and not hold:
                    channel.stop()
                    layer["paused"] = False
                if not playing:
                    layer["fresh"] = True   # silent: the next start staggers again
                continue

            if playing:
                if layer["paused"]:
                    channel.unpause()
                    layer["paused"] = False
                continue   # this layer's clip is still playing: wait for it to end

            if layer["fresh"]:
                layer["fresh"] = False
                layer["next_at"] = now + i * ZOMBIE_LAYER_STAGGER_MS
            if now < layer["next_at"]:
                continue

            # A new clip: not this layer's last one, and not one another layer is playing right now.
            others = {o["last"] for o in self.zombie_layers
                      if o is not layer and self.channel_plays(o["channel"], o["sound"])}
            everything = range(len(self.zombie_sounds))
            choices = ([n for n in everything if n != layer["last"] and n not in others]
                       or [n for n in everything if n != layer["last"]] or [0])
            layer["last"] = random.choice(choices)
            sound = self.zombie_sounds[layer["last"]]
            sound.set_volume(self.volume * ZOMBIE_SOUND_GAIN)
            layer["channel"] = sound.play()
            layer["sound"] = sound

    def register_horde_sounds(self):
        """Note every file of HORDE_SECTIONS in the zombie_sounds folder (nothing is read yet, see get_horde)."""
        folder = self.sound_dir / ZOMBIE_SOUND_FOLDER
        for name, (filename, loops, gain) in HORDE_SECTIONS.items():
            self.horde_files[name] = (folder / filename, loops, gain)

    def get_horde(self, name):
        """(Sound, loops, gain) of a horde section, loading it now if the queue has not got to it yet. None: unknown or unreadable."""
        loaded = self.horde_sounds.get(name)
        if loaded is not None:
            return loaded
        entry = self.horde_files.get(name)
        if entry is None or name in self.horde_failed:
            return None
        path, loops, gain = entry
        try:
            self.horde_sounds[name] = (pygame.mixer.Sound(str(path)), loops, gain)
        except (pygame.error, FileNotFoundError, OSError) as exc:
            print(f"Could not load horde sound {path}: {exc}")
            self.horde_failed.add(name)
            return None
        return self.horde_sounds[name]

    def set_horde(self, section, active=True, hold=False, fade_ms=None):
        """Play one section of the horde recording (a key of HORDE_SECTIONS, e.g. "roar"); call it every frame with the
        section the situation needs. A section that loops carries on until another is asked for; one that does not loop
        plays once and then stays silent (it starts again only after the section changed, or None stopped it). A new
        section fades in while the old one fades out. Section None, or not `active`: with `hold` (and active False) the
        sound is paused and carries on later; without it, it fades out."""
        if not self.initialized or not self.horde_files:
            return
        channel = self.horde_channel
        playing = self.channel_plays(channel, self.horde_sound)
        if not playing:
            self.horde_paused = False

        run = active and self.enabled and section in self.horde_files and section not in self.horde_failed
        if not run:
            pausing = hold and self.enabled and self.horde_section is not None
            if playing and not self.horde_paused:
                if pausing:
                    channel.pause()
                    self.horde_paused = True
                else:
                    channel.fadeout(fade_ms or HORDE_FADE_MS)
            elif playing and self.horde_paused and not pausing:
                channel.stop()
                self.horde_paused = False
            if not pausing:
                self.horde_section = None   # silent: the next section starts afresh
            return

        if section != self.horde_section or not playing:
            if self.get_horde(section) is None:   # (loads it now if the queue has not got to it yet)
                self.horde_section = None
                return
        sound, loops, gain = self.horde_sounds[section]
        if section == self.horde_section and (playing or not loops):
            if playing and self.horde_paused:
                channel.unpause()
                self.horde_paused = False
            return   # the same section: a loop carries on, a one-shot stays finished

        if playing:   # a different section (or a loop that was cut): the old sound goes
            if self.horde_paused:
                channel.stop()
            else:
                channel.fadeout(HORDE_FADE_MS)
        sound.set_volume(self.volume * gain)
        self.horde_channel = sound.play(loops=-1 if loops else 0, fade_ms=HORDE_FADE_MS)
        self.horde_sound = sound
        self.horde_section = section if self.horde_channel is not None else None   # no free channel: try again next frame
        self.horde_paused = False

    def load_event_sfx(self):
        """Register every file of EVENT_SFX WITHOUT reading it: decoding all of them made the startup
        stall. update_preload() loads them in the background; one needed sooner loads on the spot (get_event_sfx)."""
        for name, (filename, gain) in EVENT_SFX.items():
            self.event_sfx_files[name] = (self.sound_dir / EVENT_SOUND_FOLDER / filename, gain)

    def get_event_sfx(self, name):
        """(Sound, gain) of an event effect, loading its file now if this is the first time it is needed. None when the
        name is unknown or its file is missing / unreadable (that is reported once; the event is then silent)."""
        loaded = self.event_sfx.get(name)
        if loaded is not None:
            return loaded
        entry = self.event_sfx_files.get(name)
        if entry is None or name in self.event_sfx_failed:
            return None
        path, gain = entry
        try:
            sound = self._sound_by_path.get(path)
            if sound is None:
                sound = self._sound_by_path[path] = pygame.mixer.Sound(str(path))
            self.event_sfx[name] = (sound, gain)
        except (pygame.error, FileNotFoundError, OSError) as exc:
            print(f"Could not load event sound {path}: {exc}")
            self.event_sfx_failed.add(name)
            return None
        return self.event_sfx[name]

    def _preload_items(self, group):
        """The (kind, key) pairs of a PRELOAD_GROUPS group, as the queue holds them ("zombies" expanded)."""
        items = []
        for kind, value in PRELOAD_GROUPS.get(group, ()):
            if kind == "sfx" and value in self.event_sfx_files:
                items.append(("sfx", value))
            elif kind == "horde" and value in self.horde_files:
                items.append(("horde", value))
            elif kind == "zombies":
                items += [("zombie", number) for number in self.zombie_files]
        return items

    def _item_path(self, item):
        kind, key = item
        if kind == "sfx":
            return self.event_sfx_files[key][0]
        if kind == "horde":
            return self.horde_files[key][0]
        return self.zombie_files[key]

    def _item_loaded(self, item):
        kind, key = item
        if kind == "sfx":
            return key in self.event_sfx
        if kind == "horde":
            return key in self.horde_sounds
        return key in self.zombie_loaded

    def request_group(self, group):
        """Queue the sounds of a PRELOAD_GROUPS group for loading (once; asking again is free, so it can be called every
        frame). They load smallest file first, ahead of anything queued before."""
        if not self.initialized or group in self._requested_groups or group not in PRELOAD_GROUPS:
            return
        self._requested_groups.add(group)

        def size(item):
            try:
                return self._item_path(item).stat().st_size
            except OSError:
                return 0
        wanted = [i for i in self._preload_items(group) if not self._item_loaded(i) and i not in self._preload_queue]
        wanted.sort(key=size, reverse=True)   # the next one to load is the LAST (pop)
        self._preload_queue += wanted

    def preload_pending(self):
        """How many sounds are still waiting in the preload queue (the loading screen's progress)."""
        return len(self._preload_queue)

    def request_run_sounds(self, game):
        """Queue every sound a run is likely to need (the "startup" group, the chosen background's, active missions', unlocked
        event groups') and return how many are waiting. The main loop repeats these requests later (asking again is free)."""
        self.request_group("startup")
        self.preload_for_missions(game.mission_manager)
        self.preload_for_background(game.background)
        if game.achievements is not None:
            self.preload_for_event_groups(EVENT_GROUP_PRELOAD if game.sandbox else game.achievements.unlocked_event_groups())
        return self.preload_pending()

    def preload_for_event(self, event):
        """Request the groups that an OPEN event dict makes likely (the evacuation port opening: its warzone sound is two
        events away). Cheap, call it every frame with the current event (None is fine)."""
        if not event:
            return
        group = EVENT_PRELOAD.get(event.get("id")) or EVENT_TRIGGER_PRELOAD.get(event.get("trigger"))
        if group:
            self.request_group(group)

    def preload_for_missions(self, mission_manager):
        """Request the sounds of the Active missions that have their own (MISSION_PRELOAD). Cheap: call it every frame with
        game.mission_manager (None is fine). A loaded save with such a mission active queues them straight away."""
        for mission_id, state in (getattr(mission_manager, "missions", None) or {}).items():
            group = MISSION_PRELOAD.get(mission_id)
            if group and state.get("status") == "Active":
                self.request_group(group)

    def preload_for_background(self, background):
        """Request the sounds of the chosen player background's own events (BACKGROUND_PRELOAD). Cheap: call it every frame."""
        group = BACKGROUND_PRELOAD.get(background)
        if group:
            self.request_group(group)

    def preload_for_event_groups(self, unlocked_groups):
        """Request the sounds of the event groups that are unlocked (EVENT_GROUP_PRELOAD), e.g. the special survivor events once
        The Long Road Again is earned. `unlocked_groups`: a set of group names. Cheap: call it every frame."""
        for name in unlocked_groups or ():
            group = EVENT_GROUP_PRELOAD.get(name)
            if group:
                self.request_group(group)

    def preload_all(self):
        """Load every registered sound right now (the sound test window, tools): nothing is anticipated, everything is read."""
        for group in PRELOAD_GROUPS:
            self.request_group(group)
        for name in list(self.event_sfx_files):
            self.get_event_sfx(name)
        for name in list(self.horde_files):
            self.get_horde(name)
        for number in list(self.zombie_files):
            self.load_zombie(number)
        self._preload_queue.clear()

    def update_preload(self, budget_ms=3.0):
        """Load the requested sounds (request_group) in the background of the main loop: call it every frame. It loads at least one sound per
        call and keeps going until `budget_ms` is used up (one big file can still take longer than that, it is a single
        read). Returns how many are still waiting (0 = everything is loaded, the call is then free)."""
        self.update_effects()   # (the timed fade-outs of play_effect ride on this per-frame call)
        if not self.initialized or not self._preload_queue:
            return 0
        start = time.perf_counter()
        while self._preload_queue:
            kind, key = self._preload_queue.pop()
            if kind == "sfx":
                self.get_event_sfx(key)
            elif kind == "horde":
                self.get_horde(key)
            else:
                self.load_zombie(key)
            if (time.perf_counter() - start) * 1000.0 >= budget_ms:
                break
        return len(self._preload_queue)

    def preload_event_sfx(self, names=None):
        """Optional: load the effects of `names` (default: all of them) right now, e.g. behind a loading screen. Not needed:
        update_preload() does it a little at a time."""
        for name in (self.event_sfx_files if names is None else names):
            self.get_event_sfx(name)

    def set_event_sfx(self, name, active=True, hold=False, fade_ms=None):
        """Play the EVENT_SFX effect `name` once for the open event popup; call it every frame with the popup's effect
        (None: none). It starts when the popup opens and is not repeated while the popup stays open. Not `active`: with
        `hold` (the pause menu is over the popup) a playing effect is paused and carries on later; without it, it
        fades out (the choice was made) and the next popup starts afresh."""
        if not self.initialized or not self.event_sfx_files:
            return
        channel = self.event_sfx_channel
        playing = self.channel_plays(channel, self.event_sfx_sound)
        if not playing:
            self.event_sfx_paused = False

        run = active and self.enabled and name in self.event_sfx_files and name not in self.event_sfx_failed
        if not run:
            pausing = hold and self.enabled and self.event_sfx_name is not None
            if playing and not self.event_sfx_paused:
                if pausing:
                    channel.pause()
                    self.event_sfx_paused = True
                else:
                    channel.fadeout(fade_ms or LOOP_FADE_OUT_MS)
            elif playing and self.event_sfx_paused and not pausing:
                channel.stop()
                self.event_sfx_paused = False
            if not pausing:
                self.event_sfx_name = None   # popup closed: the next one plays its effect again
            return

        if name == self.event_sfx_name:   # same popup: it already played (or is playing), never twice
            if playing and self.event_sfx_paused:
                channel.unpause()
                self.event_sfx_paused = False
            return

        loaded = self.get_event_sfx(name)   # first use: the file is read now
        if loaded is None:
            return
        sound, gain = loaded
        sound.set_volume(self.volume * gain)
        self.event_sfx_channel = sound.play()
        self.event_sfx_sound = sound
        self.event_sfx_name = name if self.event_sfx_channel is not None else None   # no free channel: try again next frame
        self.event_sfx_paused = False

    def play_effect(self, name, seconds=None, fade_ms=0, delay_ms=0, tag=None):
        """Play the EVENT_SFX effect `name` once, right now, for something that is not an event popup (a button's action, such
        as the wrench of REPAIR). Unlike set_event_sfx it has no popup clock: it plays on any free channel, so it never cuts an
        open popup's sound and is never cut by it. With `seconds` it plays for that long, then fades out over `fade_ms` (0: it
        just stops); without, it plays to its end. With `delay_ms` it starts that long from now instead (update_effects starts
        it). It does nothing while a copy of it is still playing, so it never stacks. It follows the sound-effect volume and the
        enabled switch. With `tag` the channel is remembered under that tag, so fade_effect(tag) can fade just this
        sound out early. Returns True when it started (or was queued)."""
        if not self.initialized or not self.enabled:
            return False
        if delay_ms > 0:
            self._effect_pending.append((pygame.time.get_ticks() + int(delay_ms), name, seconds, fade_ms, tag))
            return True
        loaded = self.get_event_sfx(name)   # loads the file now if the preload queue has not got to it yet
        if loaded is None:
            return False
        sound, gain = loaded
        if sound.get_num_channels() > 0:
            return False
        sound.set_volume(self.volume * gain)
        channel = sound.play()
        if channel is None:   # no free channel
            return False
        if tag is not None:
            self._effect_channels[tag] = (channel, sound)
        if seconds is not None:
            self._effect_fades.append((channel, sound, pygame.time.get_ticks() + int(seconds * 1000), int(fade_ms)))
        return True

    def play_repair_sound(self):
        """The sound of REPAIR (Game.repair): REPAIR_SOUND for REPAIR_SOUND_SECONDS, then a fade of REPAIR_SOUND_FADE_MS (sound_data.py)."""
        return self.play_effect(REPAIR_SOUND, seconds=REPAIR_SOUND_SECONDS, fade_ms=REPAIR_SOUND_FADE_MS)

    def play_scavenge_sound(self):
        """The sound of SCAVENGE (Game.scavenge): SCAVENGE_SOUND for SCAVENGE_SOUND_SECONDS, then a fade of SCAVENGE_SOUND_FADE_MS, then the
        SCAVENGE_ZIPPER_SOUND (sound_data.py)."""
        started = self.play_effect(SCAVENGE_SOUND, seconds=SCAVENGE_SOUND_SECONDS, fade_ms=SCAVENGE_SOUND_FADE_MS, tag="scavenge")
        if started:   # then the zipper, once the wrench has played its seconds and faded out
            delay = int(SCAVENGE_SOUND_SECONDS * 1000) + SCAVENGE_SOUND_FADE_MS + SCAVENGE_ZIPPER_GAP_MS
            self.play_effect(SCAVENGE_ZIPPER_SOUND, delay_ms=delay, tag="scavenge_zipper")
        return started

    def fade_effect(self, tag, fade_ms=500):
        """Fade out the play_effect sound started under `tag` (if it is still playing) over `fade_ms`. Does nothing when it
        already ended, so it is safe to call whenever."""
        entry = self._effect_channels.pop(tag, None)
        if not self.initialized or entry is None:
            return
        channel, sound = entry
        if self.channel_plays(channel, sound):
            channel.fadeout(int(fade_ms))

    def stop_scavenge_sound(self):
        """The result popup of SCAVENGE was closed (OK): fade the scavenge sound out (and drop the zipper if it has not started) (SCAVENGE_SOUND_FADE_MS) if it still plays."""
        self.fade_effect("scavenge", SCAVENGE_SOUND_FADE_MS)
        self._effect_pending = [e for e in self._effect_pending if e[4] != "scavenge_zipper"]   # the zipper has not started yet: it never will
        self.fade_effect("scavenge_zipper", SCAVENGE_SOUND_FADE_MS)   # or it is playing: fade it too

    def play_wreck_sound(self, after_ambush=False):
        """The sound of a vehicle being wrecked (Game.remove_wrecks): WRECK_SOUND for WRECK_SOUND_SECONDS, then a fade of WRECK_SOUND_FADE_MS (sound_data.py).
        `after_ambush`: the plain road ambush's sound was just started (play_ambush_sound), so this one waits until it is over."""
        delay = int(AMBUSH_SOUND_SECONDS * 1000) + AMBUSH_SOUND_FADE_MS if after_ambush else 0
        return self.play_effect(WRECK_SOUND, seconds=WRECK_SOUND_SECONDS, fade_ms=WRECK_SOUND_FADE_MS, delay_ms=delay)

    def play_ambush_sound(self):
        """The sound of the plain road ambush (travel.py ambush()): AMBUSH_SOUND for AMBUSH_SOUND_SECONDS, then a fade of AMBUSH_SOUND_FADE_MS (sound_data.py)."""
        return self.play_effect(AMBUSH_SOUND, seconds=AMBUSH_SOUND_SECONDS, fade_ms=AMBUSH_SOUND_FADE_MS)

    def update_effects(self):
        """Start the queued play_effect sounds whose time has come (delay_ms), and fade out (or stop) the timed ones whose time is up.
        update_preload() calls this every frame, so the main loop needs nothing extra; it is free when nothing is waiting."""
        if not self._effect_fades and not self._effect_pending:
            return
        now = pygame.time.get_ticks()
        if self._effect_pending:
            due = [entry for entry in self._effect_pending if now >= entry[0]]
            self._effect_pending = [entry for entry in self._effect_pending if now < entry[0]]
            for _start, name, seconds, fade_ms, tag in due:
                self.play_effect(name, seconds=seconds, fade_ms=fade_ms, tag=tag)
        waiting = []
        for entry in self._effect_fades:
            channel, sound, stop_at, fade_ms = entry
            if not self.channel_plays(channel, sound):
                continue   # it ended on its own, or was cut by stop_all()
            if now < stop_at:
                waiting.append(entry)
            elif fade_ms > 0:
                channel.fadeout(fade_ms)
            else:
                channel.stop()
        self._effect_fades = waiting

    def set_event_bed(self, name, active=True, hold=False, fade_ms=None):
        """Like set_event_sfx, but for the ambient layer that plays UNDER another effect (see EVENT_BED_GAIN). It has its own
        channel, loops while the popup's sound lasts (EVENT_BED_LOOPS) and fades out over `fade_ms` when the time is up."""
        if not self.initialized or not self.event_sfx_files:
            return
        channel = self.event_bed_channel
        playing = self.channel_plays(channel, self.event_bed_sound)
        if not playing:
            self.event_bed_paused = False

        run = active and self.enabled and name in self.event_sfx_files and name not in self.event_sfx_failed
        if not run:
            pausing = hold and self.enabled and self.event_bed_name is not None
            if playing and not self.event_bed_paused:
                if pausing:
                    channel.pause()
                    self.event_bed_paused = True
                else:
                    channel.fadeout(fade_ms or LOOP_FADE_OUT_MS)
            elif playing and self.event_bed_paused and not pausing:
                channel.stop()
                self.event_bed_paused = False
            if not pausing:
                self.event_bed_name = None
            return

        if name == self.event_bed_name:
            if playing and self.event_bed_paused:
                channel.unpause()
                self.event_bed_paused = False
            return

        loaded = self.get_event_sfx(name)
        if loaded is None:
            return
        sound, gain = loaded
        sound.set_volume(self.volume * gain)
        channel = sound.play(loops=-1 if EVENT_BED_LOOPS else 0, fade_ms=EVENT_BED_FADE_IN_MS)
        if channel is not None:
            channel.set_volume(EVENT_BED_GAIN)   # (set after play(): starting a sound resets its channel's volume)
        self.event_bed_channel = channel
        self.event_bed_sound = sound
        self.event_bed_name = name if channel is not None else None
        self.event_bed_paused = False

    def event_oneshot_playing(self):
        """True while a one-shot of an event popup (a non-looping horde section such as "build", or an EVENT_SFX effect) is
        still playing; the time limit of set_event_sound waits for it."""
        if self.horde_section in self.horde_sounds and not self.horde_sounds[self.horde_section][1] \
                and self.channel_plays(self.horde_channel, self.horde_sound):
            return True
        if self.event_seq_index < self.event_seq_len - 1:
            return True    # a sequence of effects (("sfx_seq", ...)) still has effects to come: wait for them
        if self.event_sfx_name is not None and self.event_sfx_name.startswith(EVENT_SFX_FADE_PREFIXES):
            return False   # wind: the time limit fades it out, it is never waited for
        return self.event_sfx_name is not None and self.channel_plays(self.event_sfx_channel, self.event_sfx_sound)

    def event_sound_playing(self):
        """True while an event popup's sound is audible (the popup is open and not paused, and the sound has not timed
        out yet). main.py uses it to duck the music, like it does for the engine."""
        return (self.initialized and self.enabled and self._event_cue is not None and self._event_active
                and not self.event_sound_finished)

    def restart_event_sound(self):
        """Start the open popup's sound clock again (used when an event's result popup reuses the event's sound): a sound
        that has timed out plays again, one that is still playing carries on for another full time limit."""
        self.event_sound_elapsed_ms = 0
        self.event_sound_finished = False
        self.event_seq_index = 0

    def set_event_sound(self, cue, active=True, hold=False, seconds=None, loop_seconds=None):
        """The sound of an open event popup (a cue from EVENT_SOUNDS, a list of cues, or None). Call it every frame.
        `active` False with a cue and `hold` True pauses the sound (the pause menu is over the popup) and carries on later;
        a cue of None fades whatever this started out. The sound plays for `seconds` (default EVENT_SOUND_SECONDS) only, then fades out over
        EVENT_SOUND_FADE_MS and stays silent until the popup is closed (event_sound_finished). The zombie clips, the horde
        recording and the effects are all driven from here, so only the ones the cue names play."""
        cues = cue_list(cue)
        self._event_active = bool(cues) and active
        now = pygame.time.get_ticks()
        dt = max(0, min(now - self._event_tick, 250))   # (a long gap, such as a stalled frame, is not counted)
        self._event_tick = now
        if not cues or cue != self._event_cue:   # the popup closed, or another event opened: the clock starts again
            self._event_cue = cue if cues else None
            self.event_sound_elapsed_ms = 0
            self.event_sound_finished = False
            self.event_seq_index = 0
            self.event_seq_len = 0
        elif active and self.enabled and not self.event_sound_finished:   # the clock runs only while it plays
            self.event_sound_elapsed_ms += dt
            if self.event_sound_elapsed_ms >= (seconds or EVENT_SOUND_SECONDS) * 1000 and not self.event_oneshot_playing():
                self.event_sound_finished = True

        fade = None
        if self.event_sound_finished:   # time is up: fade out whatever still plays, start nothing
            cues, fade = [], EVENT_SOUND_FADE_MS
        layers = next((value for kind, value in cues if kind == "zombies"), None)
        section = next((value for kind, value in cues if kind == "horde"), None)
        sfx_names = [value for kind, value in cues if kind == "sfx"]
        # ("sfx_seq", (a, b, ...)): the effects play one after the other on the popup's effect channel. The next one starts
        # once the current one has been played and has ended (a choice fades the sound out first, so the rest is skipped).
        seq = next((value for kind, value in cues if kind == "sfx_seq"), None)
        if seq:
            self.event_seq_len = len(seq)
            if (self.event_seq_index < len(seq) - 1 and self.event_sfx_name == seq[self.event_seq_index]
                    and not self.event_sfx_paused
                    and not self.channel_plays(self.event_sfx_channel, self.event_sfx_sound)):
                self.event_seq_index += 1
            sfx_names.append(seq[min(self.event_seq_index, len(seq) - 1)])
        sfx = bed = None
        if len(sfx_names) > 1:   # two effects: the ambient one becomes a bed under the other
            def is_ambient(n):
                return n.startswith(EVENT_SFX_FADE_PREFIXES)
            beds = [n for n in sfx_names if is_ambient(n)]
            others = [n for n in sfx_names if not is_ambient(n)]
            bed = beds[0] if beds else None
            sfx = others[0] if others else (beds[1] if len(beds) > 1 else None)
        elif sfx_names:
            sfx = sfx_names[0]
        loop_fade = fade
        if loop_seconds is not None and self.event_sound_elapsed_ms >= loop_seconds * 1000:
            layers, section, loop_fade = None, None, EVENT_SOUND_FADE_MS   # the looping sounds are done, an effect plays on
        pausing = bool(cues) and hold and not active
        if layers is not None and len(self.zombie_layers) != layers:
            self.set_zombie_layers(layers)
        self.set_zombies(layers is not None and active, hold=pausing and layers is not None, fade_ms=loop_fade)
        self.set_horde(section, active=section is not None and active, hold=pausing and section is not None, fade_ms=loop_fade)
        self.set_event_sfx(sfx, active=sfx is not None and active, hold=pausing and sfx is not None, fade_ms=fade)
        self.set_event_bed(bed, active=bed is not None and active, hold=pausing and bed is not None, fade_ms=fade)

    def play_typing(self):
        """One keystroke of the lore screen's typing effect: a random keypress sound (never the one that just played),
        at most one per TYPING_SOUND_INTERVAL_MS."""
        if not self.initialized or not self.enabled or not self.typing_sounds:
            return False
        now = pygame.time.get_ticks()
        if now - self._last_typing < TYPING_SOUND_INTERVAL_MS:
            return False
        self._last_typing = now
        choices = [i for i in range(len(self.typing_sounds)) if i != self._last_typing_index] or [0]
        index = random.choice(choices)
        self._last_typing_index = index
        sound = self.typing_sounds[index]
        sound.set_volume(self.volume)
        return sound.play() is not None

    def note_button(self, label):
        """Remember which button is being pressed; the next play_button_click() uses its sound. (buttons.py calls
        this from every button's action, so the click that main.py / keys.py play afterwards fits the button.)"""
        self.pending_label = label

    def click_sound_for(self, label=None):
        """The sound name for a button label (its entry in BUTTON_CLICK_SOUNDS, else DEFAULT_CLICK)."""
        if label is None:
            return DEFAULT_CLICK
        return self.click_files.get(_normal_label(label), DEFAULT_CLICK)

    def play_button_click(self, label=None):
        """Play the click sound of a button: `label` if given, else the button noted by note_button (used once), else
        the default click."""
        if label is None:
            label = self.pending_label
        self.pending_label = None
        return self.play_sound(self.click_sound_for(label))

    def set_volume(self, volume):
        """Set sound-effect volume between 0.0 and 1.0."""
        self.volume = max(0.0, min(1.0, float(volume)))

        for sound in self.sounds.values():
            sound.set_volume(self.volume)
        for sound in self.typing_sounds:
            sound.set_volume(self.volume)
        for name, sound in self.loops.items():
            sound.set_volume(self.volume * LOOP_SOUNDS[name][1])
        for sound in self.zombie_sounds:
            sound.set_volume(self.volume * ZOMBIE_SOUND_GAIN)
        for sound, _loops, gain in self.horde_sounds.values():
            sound.set_volume(self.volume * gain)
        for sound, gain in self.event_sfx.values():
            sound.set_volume(self.volume * gain)

    def decrease_volume(self):
        """Decrease the sound-effect volume by 5%."""
        self.set_volume(self.volume - 0.05)

    def increase_volume(self):
        """Increase the sound-effect volume by 5%."""
        self.set_volume(self.volume + 0.05)

    def set_enabled(self, enabled):
        """Switch sound effects on or off (off also cuts any that are playing)."""
        self.enabled = bool(enabled)
        if not self.enabled:
            self.stop_all()
        return self.enabled

    def toggle_sound(self):
        """Enable or disable sound effects."""
        return self.set_enabled(not self.enabled)

    def stop_all(self):
        """Stop currently playing sound effects."""
        if self.initialized:
            pygame.mixer.stop()
            self._effect_pending.clear()   # (and the ones queued to start later)

    def shutdown(self):
        """Stop sound effects and clear loaded sounds."""
        if self.initialized:
            self.stop_all()
            self.sounds.clear()
            self.typing_sounds.clear()
            self.loops.clear()
            self.loop_channels.clear()
            self.loop_paused.clear()
            self.zombie_sounds.clear()
            self.zombie_files.clear()
            self.zombie_loaded.clear()
            self.zombie_failed.clear()
            self.horde_files.clear()
            self.horde_failed.clear()
            self._preload_queue.clear()
            self._requested_groups.clear()
            self._sound_by_path.clear()
            self._effect_fades.clear()
            self._effect_pending.clear()
            self._effect_channels.clear()
            self.zombie_layers.clear()
            self.horde_sounds.clear()
            self.horde_channel = None
            self.horde_section = None
            self.event_sfx.clear()
            self.event_sfx_files.clear()
            self.event_sfx_failed.clear()
            self.event_sfx_channel = None
            self.event_sfx_name = None
            self.event_bed_channel = None
            self.event_bed_name = None

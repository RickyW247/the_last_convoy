"""Cut the zombie horde recording into its sections (the clips sound_manager.HORDE_SECTIONS plays).

The recording (crowd-of-zombies-groaning.ogg) grows from a far-off murmur to a full roar. Each section below is cut out
with ffmpeg and saved as its own .ogg next to the source. A section that LOOPS (the two steady ones) is cross-faded
into itself, so it repeats without a click or a jump; a section that does not loop gets a short fade at both ends.

Run from the project folder (ffmpeg must be on the PATH, like tools/convert_audio.py):
    python tools/split_horde.py                                  # source and output: assets/sound_effects/zombie_sounds
    python tools/split_horde.py path/to/source.ogg path/to/output_folder

To move a boundary, change the numbers in SECTIONS (seconds into the recording) and run it again. The file names must
match HORDE_SECTIONS in sound_manager.py.
"""
import subprocess
import sys
from pathlib import Path

DEFAULT_FOLDER = Path(__file__).resolve().parent.parent / "assets" / "sound_effects" / "zombie_sounds"
SOURCE_NAME = "crowd-of-zombies-groaning.ogg"

# name: (start, end, loops)   seconds into the recording
SECTIONS = {
    "murmur": (2.5, 9.0, True),     # far off: low, steady groaning (before it, the recording fades in from silence)
    "build": (9.0, 14.5, False),    # it swells towards full strength
    "roar": (14.5, 21.5, True),     # the full horde, steady (after it, the recording fades out)
}
# name: (dB added at the start of the clip, dB added at the end). The recording grows about 22 dB from murmur to roar, so the
# quiet sections are lifted to bring them closer to the roar without losing the rise. The build must meet both of its
# neighbours: it starts at the murmur's boost and ends at the roar's (no boost), rising by a ramp in between. A looping clip
# has ONE level (the first number): a ramp would make the loop jump when it repeats. Raise the numbers for louder, 0 = as recorded.
# (The volume setting in the game cannot do this: the clips already play at 0.8 of full volume.)
LEVELS = {
    "murmur": (8.0, 8.0),
    "build": (8.0, 0.0),
    "roar": (0.0, 0.0),
}
LOOP_CROSSFADE = 1.0    # seconds: a looping clip is this much shorter than its section (the end melts into the start)
ONE_SHOT_FADE_IN = 0.05
ONE_SHOT_FADE_OUT = 0.5
QUALITY = "5"           # libvorbis quality, 0-10 (5 is about 160 kbit/s)


def filter_for(start, end, loops, level=(0.0, 0.0)):
    """The ffmpeg filter graph for one section. `level` is (dB at the start, dB at the end) from LEVELS."""
    length = end - start
    db_start, db_end = level
    if not loops:
        # the gain ramps in dB over the length of the clip (a constant when both numbers are the same)
        gain = f"volume=volume='pow(10,({db_start}+({db_end}-{db_start})*t/{length})/20)':eval=frame"
        return (f"atrim=start={start}:end={end},asetpts=PTS-STARTPTS,{gain},"
                f"afade=t=in:d={ONE_SHOT_FADE_IN},afade=t=out:st={length - ONE_SHOT_FADE_OUT}:d={ONE_SHOT_FADE_OUT}")
    fade = LOOP_CROSSFADE
    # A = the section without its first `fade` seconds; B = just those first seconds. A's last `fade` seconds melt into B,
    # so the clip ends exactly where A's start (the second `fade` of the section) began: the loop point is seamless.
    # The source is read twice (input 0 for A, input 1 for B): splitting one input made ffmpeg output nothing.
    return (f"[0:a]atrim=start={start + fade}:end={end},asetpts=PTS-STARTPTS[a];"
            f"[1:a]atrim=start={start}:end={start + fade},asetpts=PTS-STARTPTS[b];"
            f"[a][b]acrossfade=d={fade}:c1=qsin:c2=qsin,volume={db_start}dB")


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_FOLDER / SOURCE_NAME
    folder = Path(sys.argv[2]) if len(sys.argv) > 2 else source.parent
    if not source.is_file():
        sys.exit(f"Source not found: {source}")
    folder.mkdir(parents=True, exist_ok=True)
    for name, (start, end, loops) in SECTIONS.items():
        out = folder / f"horde_{name}.ogg"
        inputs = ["-i", str(source)] * (2 if loops else 1)
        level = LEVELS.get(name, (0.0, 0.0))
        command = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filter_for(start, end, loops, level),
                   "-c:a", "libvorbis", "-q:a", QUALITY, str(out)]
        try:
            subprocess.run(command, check=True)
        except FileNotFoundError:
            sys.exit("ffmpeg was not found on the PATH.")
        except subprocess.CalledProcessError as exc:
            sys.exit(f"ffmpeg failed for {name}: {exc}")
        print(f"{out.name}: {start}-{end} s, {'loops' if loops else 'plays once'}, level {level[0]:+} to {level[1]:+} dB")


if __name__ == "__main__":
    main()

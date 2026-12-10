"""A silent stand-in for MusicManager / SoundManager, for tests and headless runs: `Game(music=NullAudio(),
sound=NullAudio())` needs no display, no sound device and no settings.json. Every method call does nothing.
Because any unknown name answers with a callable, never use getattr(audio, "name", None) to test for a feature
(it can not return None here): call the method, or give the real manager the method."""


class NullAudio:
    """Accepts any method call (play_music, pause_music, set_loop, play_click, ...) and ignores it."""

    volume = 0.0
    muted = False

    def __init__(self, *args, **kwargs):
        self.calls = []   # (method name, args), so a test can check what the game asked for

    def set_ducking(self, on):
        """Explicit, because it is part of MusicManager's interface (main.py calls it every frame)."""
        self.calls.append(("set_ducking", (on,)))

    def __getattr__(self, name):
        if name.startswith("__"):   # keep copy / pickle / repr protocols working
            raise AttributeError(name)

        def method(*args, **kwargs):
            self.calls.append((name, args))

        return method

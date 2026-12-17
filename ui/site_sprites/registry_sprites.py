"""The sprite registry of the SCAVENGE minimap. Every look with a sprite of its own registers its drawing function with
@register_look(look, accent) when its module in ui/site_sprites/ is imported, so adding a sprite is one function: ui/site_map._site_block
dispatches through SPRITES, _site_look asks it whether a look has a sprite, and _ACCENT takes the accent colours from it.
  look     the look name (the second part of a SITE_STYLE entry in data/map_data.py).
  accent   the colour the sprite is drawn in; it is passed to the function as its `accent` argument.
  context  True: the function also takes (rng, water_side) (the marina, which depends on where the river is); the highway takes rng for its cars and ignores water_side
  outline  False: the function draws its own outline; otherwise _site_block adds the shared one.
The look must also be listed in data/map_data.SPRITE_LOOKS (that module cannot import this one); ui/site_map._check_looks raises at start-up
if the two disagree, or if a look in SITE_STYLE / SITE_FALLBACK has no accent colour."""
SPRITES = {}   # look -> (drawing function, accent colour, takes rng + water_side, gets the shared outline)


def register_look(look, accent, context=False, outline=True):
    def register(fn):
        if look in SPRITES:
            raise ValueError(f"site_map: the look {look!r} is registered twice")
        SPRITES[look] = (fn, accent, context, outline)
        return fn
    return register

"""The sprites of the SCAVENGE minimap (ui/site_map.py): one drawing function per look, each drawn for a 100x70 block (scaled for other sizes)
and registered with @register_look(look, accent) (registry.py) when its module is imported.
  civic_sprites.py       police station, hospital, church, school, fire station, survivor shelter, water tower, swimming pool, suburb
  retail_sprites.py      supermarket, mall, convenience store, hardware store, pharmacy, parking garage
  roadside_sprites.py    gas station, truck stop, diner, motel
  industrial_sprites.py  warehouse, lumber yard, scrapyard, repair depot, auto shop
  military_sprites.py    military installation, barracks, motor pool
  rural_sprites.py       orchard
  space_sprites.py       launch pad (the Rocket Man launch complex)
  transport_sprites.py   highway (the starting highway and the Mountain Pass road), airfield, marina
  common_sprites.py      the helpers several of them share: _clamp, _shade, _scale, _outline, _ribs, _ribs_across, _ribbed_roof, _roofed, _body,
                         _car, _car_side, _tarmac, _lawn_rows, _stripe_ground, the parking-bay painters (BAY_LINE, _bay_row, _fill_bays, _side_bays), and the pixel
                         lettering (_GLYPHS, _pixel_text)
  palette_sprites.py     the RGB values that several of them use identically, by name (GLASS, RED_SIGN, STEEL_DARK, ...)
To add a sprite: write the function in the module that fits (or in a new module, imported below), decorate it with @register_look, add its look
to data/map_data.SPRITE_LOOKS and use it in SITE_STYLE. ui/site_map._check_looks raises at start-up if the registry and SPRITE_LOOKS disagree."""
from . import civic_sprites, transport_sprites, industrial_sprites, military_sprites, retail_sprites, roadside_sprites, rural_sprites, space_sprites   # noqa: F401  (importing a module registers its sprites)
from .registry_sprites import SPRITES, register_look
from .common_sprites import _clamp, _shade

__all__ = ["SPRITES", "register_look", "_clamp", "_shade"]

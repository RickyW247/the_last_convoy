"""Image-based pixel-art vehicle sprites for THE LAST CONVOY.

Sprites are authored as transparent PNG assets in assets/vehicles. The PNGs are enlarged pixel art (about 4 source
pixels per art pixel), so each is shrunk once on loading to its true low resolution (pixel_art.pixelate) and cached;
the screens then draw it at whole-number scales (nearest-neighbour), which keeps every art pixel the same size.
A second, coarser version (2 x 2 art pixels merged) exists for small scenes where whole-number scales of the fine one
leave too much room empty (pixel_art.choose_pixel_scale decides which to draw).

A sprite that cannot be loaded (missing or unreadable PNG) is replaced by a plain placeholder rectangle, so one bad
file never crashes the game; a warning is printed once.
"""
import os
import sys

import pygame

from data.vehicle_data import SPRITE_PLACEHOLDERS, VEHICLE_SCENE_SIZE
from data.upgrade_data import TRAILER_SCENE_SIZE   # the towed trailers' size factors live with the upgrades
from data.upgrade_overlays import OVERLAY_FILES, OVERLAY_LAYOUTS, has_overlay   # pieces that upgrades paste onto a vehicle's picture
from .pixel_art import ART_BLOCK, COARSE, pixelate

_ASSET_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "assets",
    "vehicles",
)
_UPGRADE_DIR = os.path.join(_ASSET_DIR, "upgrades")   # the pieces of upgrade_overlays.OVERLAY_FILES
# The caches below are keyed by the vehicle type, or by (vehicle type, overlays) for a vehicle drawn with upgrade overlays.
_SPRITE_CACHE = {}   # vehicle type -> loaded (or placeholder) sprite
_COARSE_CACHE = {}
_SOURCE_CACHE = {}   # vehicle type -> the full-resolution PNG (bottom trimmed), or None when it cannot be loaded
_PIECE_CACHE = {}    # (file name, scale) -> an overlay piece at its size, or None when it cannot be loaded
_PLACEHOLDER_SIZE = (40, 20)   # in art pixels: about the size of a real sprite at its low resolution
_SPRITE_FILES = {
    "Pickup Truck": "pickup_truck.png",
    "Passenger Van": "passenger_van.png",
    "School Bus": "school_bus.png",
    "Semi-Truck": "semi_truck.png",
    "Fuel Tanker": "fuel_tanker.png",
    "Ambulance": "ambulance.png",
    "Military Humvee": "military_humvee.png",
    "Tow/Recovery Truck": "tow_recovery_truck.png",
    "Sedan": "sedan.png",
    "Civilian SUV": "civilian_suv.png",
    "Utility SUV": "offroad_suv.png",
    "Postal Van": "postal_van.png",
    "Box Truck": "box_truck.png",
    "City Bus": "city_bus.png",
    "Motorhome": "rv.png",
    "Fire Engine": "fire_engine.png",
    "Hatchback": "hatchback.png",
    "Coach Bus": "coach_bus.png",
    "Motorcycle": "motorcycle.png",
    "Dirt Bike": "dirt_bike.png",
    "Delivery Van": "delivery_van.png",
    "Flatbed Truck": "flatbed_truck.png",
    "Dump Truck": "dump_truck.png",
    "Military Cargo Truck": "military_cargo_truck.png",
    "Minivan": "minivan.png",
    "Police Sedan": "police_sedan.png",
    "Police SUV": "police_suv.png",
    "Prison Transport Bus": "prison_transport_bus.png",
    "Scooter": "scooter.png",
    "Sports Car": "sports_car.png",
    "Station Wagon": "station_wagon.png",
    "Taxi": "taxi.png",
    "Armored Personnel Carrier": "armored_personnel_carrier.png",
    "Bulldozer": "bulldozer.png",
    "Clown Car": "clown_car.png",
    "Excavator": "excavator.png",
    "Food Truck": "food_truck.png",
    "Garbage Truck": "garbage_truck.png",
    "Hearse": "hearse.png",
    "Ice Cream Van": "ice_cream_truck.png",
    "Limousine": "limo.png",
    "Tank": "military_tank.png",
    "Mobile Command Vehicle": "mobile_command_vehicle.png",
    "TV Broadcasting Van": "tv_news_van.png",
    "Presidential Limo": "presidential_limo.png",
    "Moving Truck": "moving_truck.png",
    "Utility Service Truck": "utility_service_truck.png",
    "Refrigerated Truck": "refrigerated_truck.png",
    "Landscaping Truck": "landscaping_truck.png",
    "Car Carrier Truck": "car_carrier_truck.png",
    "Road Maintenance Truck": "road_maintenance_truck.png",
    "Armored Cash Truck": "armored_cash_truck.png",
    "Crane Truck": "crane_truck.png",
    "Monster Truck": "monster_truck.png",
    "Tourist Bus": "tourist_bus.png",
    "Mobile Laboratory": "mobile_laboratory.png",
    "Vintage Police Car": "vintage_police_car.png",
    "Wrecking Ball Truck": "wrecking_ball_truck.png",
    "Prototype Military Vehicle": "prototype_military_vehicle.png",
    "Formula 1 Car": "formula_1_car.png",
    "Moon Rover": "moon_rover.png",
    # Not a vehicle type: the look of the Semi-Truck once its cargo upgrade (the trailer) is installed (upgrade_data.py,
    # Vehicle.sprite_type). Nothing iterates this table; the convoy scene sizes itself from the real vehicle types only.
    "Semi-Truck Trailer": "semi_truck_trailer.png",
    # Towed trailers (upgrade_data.py, `trailer`): drawn behind a vehicle by get_rig_sprite / get_rig_source, never alone.
    "Utility Trailer": "utility_trailer.png",
    "Flatbed Trailer": "flatbed_trailer.png",
    "Travel Trailer": "travel_trailer.png",
}

# Vehicles that have no PNG yet borrow the file of a similar vehicle (vehicle_data.SPRITE_PLACEHOLDERS). setdefault, so a
# vehicle with its own entry in the table above always wins, even if its placeholder line has not been deleted yet.
for _type, _stand_in in SPRITE_PLACEHOLDERS.items():
    _SPRITE_FILES.setdefault(_type, _SPRITE_FILES[_stand_in])

# Sprites that are not drawn from the usual 4 px art pixels: source pixels per art pixel, measured for the sprite (instead of
# ART_BLOCK["vehicle"] / the scene size factor). The Semi-Truck + trailer PNG is the semi at about 1.7 times the size of
# semi_truck.png; 5.5 makes its tractor as big in the convoy scene as the plain semi's (4 / 1.25 x 1.7).
SPRITE_BLOCK = {"Semi-Truck Trailer": 5.5}
TRAILER_HITCH_OVERLAP = 0.06   # share of the trailer's width that sits under the vehicle's rear end (the hitch)
_RIG_CACHE = {}


def vehicle_scene_size(vehicle_type):
    """Size factor of this vehicle in the convoy scene (vehicles.VEHICLE_SCENE_SIZE; 1.0 when it has none)."""
    return TRAILER_SCENE_SIZE.get(vehicle_type) or VEHICLE_SCENE_SIZE.get(vehicle_type, 1.0)


def _trim_empty_bottom(sprite):
    """Cut the fully transparent rows off the bottom of a sprite.

    Vehicles are placed by the bottom edge of their image, so those rows would make a vehicle float above the
    road by a different amount for each PNG. The other three sides are left as they are.
    """
    bottom = sprite.get_bounding_rect().bottom
    if 0 < bottom < sprite.get_height():
        return sprite.subsurface((0, 0, sprite.get_width(), bottom)).copy()
    return sprite


def _placeholder_sprite():
    """A plain grey vehicle-shaped rectangle (cab window on the left, as the sprites face west), used when a PNG
    cannot be loaded. It is built at the same low resolution as a loaded sprite, so it is drawn the same way."""
    width, height = _PLACEHOLDER_SIZE
    sprite = pygame.Surface((width, height), pygame.SRCALPHA)
    sprite.fill((120, 120, 130))
    pygame.draw.rect(sprite, (60, 60, 70), sprite.get_rect(), 1)
    pygame.draw.rect(sprite, (170, 200, 220), (3, 3, width // 4, height // 3))
    return sprite


def _applicable_overlays(vehicle_type, overlays):
    """Only the overlays that have a layout for this vehicle (the others change nothing, so they must not make a second
    cache entry), as (cache key, overlays)."""
    overlays = tuple(o for o in overlays if has_overlay(vehicle_type, o))
    return ((vehicle_type, overlays) if overlays else vehicle_type), overlays


def _overlay_piece(filename, scale, flip=False):
    """One overlay piece (assets/vehicles/upgrades) at `scale`, mirrored left to right when `flip`, cached; None (and one
    warning) when it cannot be loaded."""
    key = (filename, scale, flip)
    if key not in _PIECE_CACHE:
        path = os.path.join(_UPGRADE_DIR, filename)
        try:
            piece = pygame.image.load(path).convert_alpha()
            if scale != 1.0:
                piece = pygame.transform.smoothscale(
                    piece, (max(1, round(piece.get_width() * scale)), max(1, round(piece.get_height() * scale))))
            if flip:
                piece = pygame.transform.flip(piece, True, False)
        except (pygame.error, OSError) as exc:
            print(f"Warning: could not load upgrade picture {path!r} ({exc}); it is left out.", file=sys.stderr)
            piece = None
        _PIECE_CACHE[key] = piece
    return _PIECE_CACHE[key]


def _pieces(vehicle_type, overlays):
    """[(picture, x, y)] of every piece of `overlays` on this vehicle, in pasting order; x and y are measured from the top-left of
    the vehicle's own PNG (negative: left of / above it). A piece that cannot be loaded is left out."""
    placed = []
    for overlay in overlays:
        for piece, x, y, scale, *flip in OVERLAY_LAYOUTS[overlay][vehicle_type]:   # an optional 5th item True mirrors the piece
            picture = _overlay_piece(OVERLAY_FILES[overlay][piece], scale, bool(flip and flip[0]))
            if picture is not None:
                placed.append((picture, x, y))
    return placed


def _overhang_of(vehicle_type, overlays, width):
    """(left, top, right): how many PNG pixels the pieces stick out of a vehicle PNG `width` pixels wide at each side (0 for
    a side where nothing does). Nothing is ever added at the bottom: the vehicle rests on the road by its bottom edge."""
    left = top = right = 0
    for picture, x, y in _pieces(vehicle_type, overlays):
        left, top = max(left, -x), max(top, -y)
        right = max(right, x + picture.get_width() - width)
    return left, top, right


_OVERHANG_CACHE = {}


def overhang(vehicle_type, overlays=()):
    """(left, top, right) in PNG pixels: how far the pieces of `overlays` stick out of the vehicle's own PNG (a front bumper at
    the left, a roof rack or gun above it, a rear piece at the right). (0, 0, 0) when nothing does. The pictures that
    get_vehicle_source / get_vehicle_sprite / get_rig_* return with overlays are this much bigger than the plain PNG:
    the vehicle itself sits `left` pixels in from the left edge and `top` pixels down from the top."""
    key, overlays = _applicable_overlays(vehicle_type, overlays)
    if not overlays:
        return 0, 0, 0
    if key not in _OVERHANG_CACHE:
        plain = get_vehicle_source(vehicle_type)
        _OVERHANG_CACHE[key] = (0, 0, 0) if plain is None else _overhang_of(vehicle_type, overlays, plain.get_width())
    return _OVERHANG_CACHE[key]


def convoy_pads(vehicle_look, trailer, overlays, scale):
    """(left, top, right) in SCREEN pixels of the room the overlay pieces need around a vehicle drawn at `scale` (screen pixels per
    art pixel, as in ui/convoy.py), so the convoy can leave that room and keep the vehicle itself where it would be.
    A vehicle with a trailer has no right pad (a piece there lies over the trailer)."""
    left, top, right = overhang(vehicle_look, overlays)
    if not (left or top or right):
        return 0, 0, 0
    factor = scale / block_size(vehicle_look)   # screen pixels per PNG pixel
    return round(left * factor), round(top * factor), 0 if trailer else round(right * factor)


def _add_overlays(vehicle_type, image, overlays, part="all"):
    """The vehicle's full-resolution PNG with the pieces of each overlay pasted on (layouts: upgrade_overlays.py). A piece that
    sticks out of the PNG is kept: the picture grows by overhang() at the left, top and right, and the vehicle's own PNG sits
    at (left, top) in it. Without overlays (or when nothing sticks out) the picture keeps the PNG's size.
    `part` splits the result into two layers of the SAME size, so the convoy scene can draw the spinning wheels between them
    (wheels under the upgrade pieces): "base" is the vehicle's PNG alone, "pieces" is only the pasted pieces on a transparent
    canvas, "all" (the default) is both in one picture."""
    if not overlays:
        return image
    left, top, right = _overhang_of(vehicle_type, overlays, image.get_width())
    size = (image.get_width() + left + right, image.get_height() + top)
    if part == "pieces":
        canvas = pygame.Surface(size, pygame.SRCALPHA)
    elif left or top or right:
        canvas = pygame.Surface(size, pygame.SRCALPHA)
        canvas.blit(image, (left, top))
    else:
        canvas = image.copy()
    if part != "base":
        for picture, x, y in _pieces(vehicle_type, overlays):
            canvas.blit(picture, (left + x, top + y))
    return canvas


def get_vehicle_sprite(vehicle_type, coarse=False, overlays=()):
    """Return a cached transparent pixel-art sprite facing left (west), at its true low resolution (about 1/4 of the PNG; finer for a vehicle whose scene size factor is above 1).
    With coarse=True: the same sprite with 2 x 2 art pixels merged (about 1/8 of the PNG). Draw either at a whole-number
    scale (pixel_art.whole_scale).
    `overlays`: the picture overlays of the installed upgrades (upgrade_data.overlays_of), pasted onto the sprite."""
    key, overlays = _applicable_overlays(vehicle_type, overlays)
    if coarse:
        if key not in _COARSE_CACHE:
            _COARSE_CACHE[key] = _trim_empty_bottom(pixelate(get_vehicle_sprite(vehicle_type, False, overlays), COARSE))
        return _COARSE_CACHE[key]
    if key in _SPRITE_CACHE:
        return _SPRITE_CACHE[key]
    filename = _SPRITE_FILES.get(vehicle_type)
    if filename is None:
        raise KeyError(f"Unknown vehicle type: {vehicle_type}")   # a programming error, not a missing file
    # The PNG comes from get_vehicle_source (read and bottom-trimmed once, shared with the sharp picture, the wheels and the
    # treads), so a vehicle's file is no longer loaded twice. get_vehicle_source prints the warning when it cannot be read.
    source = get_vehicle_source(vehicle_type)
    if source is None:
        sprite = _placeholder_sprite()
    else:
        try:
            # A vehicle drawn bigger (vehicle_scene_size > 1) is shrunk less, so it has more art pixels; it is still drawn at
            # the same whole-number scale as the rest, so every art pixel is the same size on screen.
            block = block_size(vehicle_type)
            # Trim again after shrinking: rounding in pixelate can leave a transparent row under the wheels even when the
            # PNG itself was trimmed (the vehicle would then float above the road).
            sprite = _trim_empty_bottom(pixelate(_add_overlays(vehicle_type, source, overlays), block))
        except (pygame.error, ValueError) as exc:
            print(f"Warning: could not shrink vehicle sprite {vehicle_type!r} ({exc}); drawing a placeholder.", file=sys.stderr)
            sprite = _placeholder_sprite()
    _SPRITE_CACHE[key] = sprite   # the placeholder is cached too, so the file is not retried every frame
    return sprite


# Fine reference height (art pixels at size factor 1.0) of each vehicle type, so the convoy scene can size itself from
# the tallest vehicle without loading every PNG at launch. Measured once from the PNGs: when a PNG changes or a vehicle
# is added, run tools/dump_reference_heights.py and paste its output here. A type missing from the table is measured
# from its PNG as before, so a stale table never breaks anything (it only costs launch time).
_REFERENCE_HEIGHTS = {
    'Pickup Truck': 71,
    'Passenger Van': 75,
    'School Bus': 66,
    'Semi-Truck': 80,
    'Fuel Tanker': 67,
    'Ambulance': 63,
    'Military Humvee': 62,
    'Tow/Recovery Truck': 62,
    'Sedan': 52,
    'Civilian SUV': 56,
    'Utility SUV': 59,
    'Postal Van': 66,
    'Box Truck': 71,
    'City Bus': 62,
    'Motorhome': 72,
    'Fire Engine': 70,
    'Hatchback': 56,
    'Taxi': 60,
    'Station Wagon': 59,
    'Minivan': 57,
    'Coach Bus': 70,
    'Sports Car': 50,
    'Motorcycle': 66,
    'Dirt Bike': 68,
    'Scooter': 66,
    'Delivery Van': 58,
    'Moving Truck': 67,
    'Utility Service Truck': 68,
    'Flatbed Truck': 64,
    'Refrigerated Truck': 64,
    'Dump Truck': 72,
    'Landscaping Truck': 66,
    'Garbage Truck': 65,
    'Car Carrier Truck': 70,
    'Police SUV': 63,
    'Police Sedan': 57,
    'Prison Transport Bus': 64,
    'Road Maintenance Truck': 82,
    'Military Cargo Truck': 66,
    'Armored Personnel Carrier': 69,
    'Mobile Command Vehicle': 72,
    'Hearse': 49,
    'Limousine': 46,
    'Presidential Limo': 49,
    'Ice Cream Van': 66,
    'TV Broadcasting Van': 65,
    'Clown Car': 67,
    'Tank': 66,
    'Excavator': 70,
    'Bulldozer': 61,
    'Crane Truck': 65,
    'Wrecking Ball Truck': 99,
    'Monster Truck': 94,
    'Armored Cash Truck': 74,
    'Vintage Police Car': 67,
    'Tourist Bus': 85,
    'Mobile Laboratory': 89,
    'Food Truck': 66,
    'Prototype Military Vehicle': 100,
    'Moon Rover': 86,
    'Formula 1 Car': 59,
}


# Fine width (art pixels) of each sprite, like _REFERENCE_HEIGHTS but for the width the sprite really has in the game (so
# vehicles enlarged by VEHICLE_SCENE_SIZE, SPRITE_BLOCK entries and the trailers are all included). The convoy screen lays the
# whole convoy out from these widths and loads a picture only for the vehicles in view, so scrolling a convoy of 60 vehicles
# does not have to build 60 sprites. Measured once from the PNGs: when a PNG, ART_BLOCK["vehicle"], VEHICLE_SCENE_SIZE,
# TRAILER_SCENE_SIZE or SPRITE_BLOCK changes, or a vehicle is added, run tools/dump_widths.py and paste its output here
# (tools/dump_widths.py --check says whether the table is still right). A name missing from the table is measured from its
# PNG as before, so a stale or incomplete table never breaks the layout of a vehicle that is not in it (it only costs time).
_REFERENCE_WIDTHS = {
    'Pickup Truck': 177,
    'Passenger Van': 178,
    'School Bus': 253,
    'Semi-Truck': 236,
    'Fuel Tanker': 270,
    'Ambulance': 201,
    'Military Humvee': 191,
    'Tow/Recovery Truck': 229,
    'Sedan': 158,
    'Civilian SUV': 176,
    'Utility SUV': 170,
    'Postal Van': 162,
    'Box Truck': 222,
    'City Bus': 264,
    'Motorhome': 206,
    'Fire Engine': 228,
    'Hatchback': 131,
    'Coach Bus': 281,
    'Motorcycle': 89,
    'Dirt Bike': 81,
    'Delivery Van': 185,
    'Flatbed Truck': 228,
    'Dump Truck': 210,
    'Military Cargo Truck': 237,
    'Minivan': 160,
    'Police Sedan': 162,
    'Police SUV': 163,
    'Prison Transport Bus': 261,
    'Scooter': 71,
    'Sports Car': 138,
    'Station Wagon': 165,
    'Taxi': 158,
    'Armored Personnel Carrier': 263,
    'Bulldozer': 214,
    'Clown Car': 140,
    'Excavator': 231,
    'Food Truck': 220,
    'Garbage Truck': 261,
    'Hearse': 202,
    'Ice Cream Van': 184,
    'Limousine': 262,
    'Tank': 269,
    'Mobile Command Vehicle': 224,
    'TV Broadcasting Van': 197,
    'Presidential Limo': 214,
    'Moving Truck': 240,
    'Utility Service Truck': 231,
    'Refrigerated Truck': 241,
    'Landscaping Truck': 211,
    'Car Carrier Truck': 516,
    'Road Maintenance Truck': 191,
    'Armored Cash Truck': 230,
    'Crane Truck': 490,
    'Monster Truck': 193,
    'Tourist Bus': 284,
    'Mobile Laboratory': 194,
    'Vintage Police Car': 174,
    'Wrecking Ball Truck': 295,
    'Prototype Military Vehicle': 285,
    'Formula 1 Car': 204,
    'Moon Rover': 284,
    'Semi-Truck Trailer': 395,
    'Utility Trailer': 163,
    'Flatbed Trailer': 184,
    'Travel Trailer': 247,
}


def reference_sprite_width(vehicle_type, coarse=False):
    """Width in art pixels of the sprite get_vehicle_sprite returns (the table _REFERENCE_WIDTHS; measured from the PNG when
    the type is not in it). With coarse=True: the width of the coarse sprite (2 x 2 art pixels merged)."""
    fine = _REFERENCE_WIDTHS.get(vehicle_type)
    if fine is None:
        size = _art_size(vehicle_type)   # worked out from the PNG's size: nothing is shrunk for it
        fine = size[0] if size else get_vehicle_sprite(vehicle_type).get_width()
    return max(1, round(fine / COARSE)) if coarse else fine


def _art_size(vehicle_type, overlays=()):
    """(width, height) in art pixels of the sprite get_vehicle_sprite(vehicle_type, overlays=overlays) returns, worked out from
    the full PNG's size and the block pixelate() would use, WITHOUT shrinking anything. None when the PNG cannot be loaded.

    The width is exact. The height can be up to one art pixel more than the sprite's: get_vehicle_sprite trims a transparent
    bottom row that only exists after the shrink (see tools/check_art_sizes.py), which this does not repeat."""
    plain = get_vehicle_source(vehicle_type)
    if plain is None:
        return None
    left, top, right = overhang(vehicle_type, overlays)   # (0, 0, 0) without overlays
    block = block_size(vehicle_type)
    return (max(1, round((plain.get_width() + left + right) / block)),
            max(1, round((plain.get_height() + top) / block)))


def art_rig_size(vehicle_look, trailer, overlays=()):
    """(width, height) in art pixels of get_rig_sprite(vehicle_look, trailer, overlays=overlays) (the fine sprite), worked out
    without building any sprite (same arithmetic as get_rig_sprite; see _art_size for the height). None when a PNG cannot be
    loaded, so the caller can fall back to the sprite itself."""
    vehicle = _art_size(vehicle_look, overlays)
    if vehicle is None or not trailer:
        return vehicle
    tow, plain = _art_size(trailer), _art_size(vehicle_look)
    if tow is None:
        return None
    pad = round(overhang(vehicle_look, overlays)[0] / block_size(vehicle_look))   # the vehicle's own part starts this far in
    hitch = pad + plain[0] - rig_overlap(tow[0])                              # where the trailer starts
    return max(vehicle[0], hitch + tow[0]), max(vehicle[1], tow[1])


def reference_rig_width(vehicle_look, trailer, coarse=False):
    """Width in art pixels of get_rig_sprite(vehicle_look, trailer, coarse), worked out without loading any picture when the
    widths are in _REFERENCE_WIDTHS (same arithmetic as get_rig_sprite: the trailer overlaps the vehicle by the hitch)."""
    width = reference_sprite_width(vehicle_look, coarse)
    if not trailer:
        return width
    tow = reference_sprite_width(trailer, coarse)
    return width + tow - rig_overlap(tow)


def reference_sprite_height(vehicle_type, coarse=False):
    """Height in art pixels the sprite would have at size factor 1.0 (the convoy scene sizes its scale from the tallest
    of these, so enlarging a vehicle does not change the scale, and so the size, of all the others)."""
    fine = _REFERENCE_HEIGHTS.get(vehicle_type)
    if fine is not None:   # measured once from the PNGs (see _REFERENCE_HEIGHTS): no image has to be loaded for it
        return max(1, round(fine / COARSE)) if coarse else fine
    source = get_vehicle_source(vehicle_type)
    if source is None:   # the placeholder is never enlarged
        return get_vehicle_sprite(vehicle_type, coarse).get_height()
    fine = max(1, round(source.get_height() / ART_BLOCK["vehicle"]))
    return max(1, round(fine / COARSE)) if coarse else fine


def get_vehicle_source(vehicle_type, overlays=(), part="all"):
    """The vehicle's full-resolution PNG (transparent rows trimmed off the bottom, facing left), cached, or None when the
    file cannot be loaded (the caller then falls back to get_vehicle_sprite). For big pictures such as the vehicles
    screen's card: the PNGs are not perfectly regular pixel art, so shrinking them to ART_BLOCK and enlarging that by
    3x / 4x makes them blurry; a smooth shrink of the original stays sharp.
    `overlays`: the picture overlays of the installed upgrades (upgrade_data.overlays_of), pasted onto the picture.
    `part`: "all" (picture + pieces), "base" (the picture alone, on the same bigger canvas) or "pieces" (only the pieces, same
    canvas; None when the vehicle has no applicable overlays): see _add_overlays."""
    key, overlays = _applicable_overlays(vehicle_type, overlays)
    if overlays:
        plain = get_vehicle_source(vehicle_type)
        cache_key = key if part == "all" else (key, part)
        if cache_key not in _SOURCE_CACHE:
            _SOURCE_CACHE[cache_key] = None if plain is None else _add_overlays(vehicle_type, plain, overlays, part)
        return _SOURCE_CACHE[cache_key]
    if part == "pieces":
        return None
    if vehicle_type not in _SOURCE_CACHE:
        filename = _SPRITE_FILES.get(vehicle_type)
        if filename is None:
            raise KeyError(f"Unknown vehicle type: {vehicle_type}")
        path = os.path.join(_ASSET_DIR, filename)
        try:
            _SOURCE_CACHE[vehicle_type] = _trim_empty_bottom(pygame.image.load(path).convert_alpha())
        except (pygame.error, OSError) as exc:   # OSError covers FileNotFoundError and unreadable files
            print(f"Warning: could not load vehicle sprite {path!r} ({exc}); drawing a placeholder.", file=sys.stderr)
            _SOURCE_CACHE[vehicle_type] = None   # cached, so the file is not retried (and the warning not repeated) every frame
    return _SOURCE_CACHE[vehicle_type]


def block_size(name):
    """Source pixels per art pixel of this sprite (as get_vehicle_sprite works it out)."""
    return SPRITE_BLOCK.get(name) or ART_BLOCK["vehicle"] / vehicle_scene_size(name)


def rig_overlap(trailer_width):
    return int(trailer_width * TRAILER_HITCH_OVERLAP)


def get_rig_sprite(vehicle_look, trailer, coarse=False, overlays=()):
    """The vehicle and the trailer it tows as ONE art-pixel sprite (vehicle in front on the left, trailer behind it on the
    right, wheels on the same road line, hitch overlapping a little). Without a trailer: the vehicle's own sprite."""
    sprite = get_vehicle_sprite(vehicle_look, coarse, overlays)   # `overlays`: the vehicle's upgrade overlays (a trailer has none)
    if not trailer:
        return sprite
    key = (vehicle_look, trailer, coarse, _applicable_overlays(vehicle_look, overlays)[1])
    if key not in _RIG_CACHE:
        tow = get_vehicle_sprite(trailer, coarse)
        overlap = rig_overlap(tow.get_width())
        # The vehicle's own part of `sprite` starts `pad` pixels in from its left edge when overlay pieces stick out (overhang).
        pad = round(overhang(vehicle_look, overlays)[0] / block_size(vehicle_look) / (COARSE if coarse else 1))
        hitch = pad + get_vehicle_sprite(vehicle_look, coarse).get_width() - overlap   # where the trailer starts
        rig = pygame.Surface((max(sprite.get_width(), hitch + tow.get_width()), max(sprite.get_height(), tow.get_height())),
                             pygame.SRCALPHA)
        rig.blit(tow, (hitch, rig.get_height() - tow.get_height()))   # behind: drawn first
        rig.blit(sprite, (0, rig.get_height() - sprite.get_height()))
        _RIG_CACHE[key] = rig
    return _RIG_CACHE[key]


def rig_dust_points(vehicle_look, trailer, vehicle_fractions, trailer_fractions, coarse=False):
    """Wheel dust points (fractions of the rig's width) of a vehicle and its trailer drawn by get_rig_sprite."""
    vw = reference_sprite_width(vehicle_look, coarse)   # the same widths the sprites have, without building them
    tw = reference_sprite_width(trailer, coarse)
    total = vw + tw - rig_overlap(tw)
    return tuple(f * vw / total for f in vehicle_fractions) + tuple((vw - rig_overlap(tw) + f * tw) / total
                                                                    for f in trailer_fractions)


def get_rig_source(vehicle_look, trailer, overlays=(), part="all"):
    """Full-resolution picture of a vehicle with its trailer (for the upgrade screen's card), or None when a PNG cannot be
    loaded. The trailer is resized so that it keeps the size relative to the vehicle it has in the convoy scene."""
    vehicle, tow = get_vehicle_source(vehicle_look, overlays, part), get_vehicle_source(trailer)
    if vehicle is None or tow is None:
        return None
    full = get_vehicle_source(vehicle_look, overlays)   # the layers all have the size of the whole picture
    key = ("source", vehicle_look, trailer, _applicable_overlays(vehicle_look, overlays)[1], part)
    if key not in _RIG_CACHE:
        ratio = block_size(vehicle_look) / block_size(trailer)
        tow = pygame.transform.smoothscale(tow, (max(1, round(tow.get_width() * ratio)), max(1, round(tow.get_height() * ratio))))
        overlap = rig_overlap(tow.get_width())
        _left, _top, right = overhang(vehicle_look, overlays)   # overlay pieces sticking out of the vehicle's PNG (a trailer has none)
        hitch = vehicle.get_width() - right - overlap   # where the trailer starts: the vehicle's own PNG ends `right` pixels before the picture does
        rig = pygame.Surface((max(full.get_width(), hitch + tow.get_width()), max(full.get_height(), tow.get_height())),
                             pygame.SRCALPHA)
        if part != "pieces":   # the pieces layer holds only the vehicle's upgrade pieces, never the trailer
            rig.blit(tow, (hitch, rig.get_height() - tow.get_height()))
        rig.blit(vehicle, (0, rig.get_height() - vehicle.get_height()))
        _RIG_CACHE[key] = rig
    return _RIG_CACHE[key]

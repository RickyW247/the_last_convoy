"""Parts that upgrades add to a vehicle's PICTURE in THE LAST CONVOY (data only: no pygame, no game state).

An upgrade with an `overlay` key in upgrade_data.UPGRADES (so far eight: "armor_plating", "reinforced_bumper", "engine_tuneup",
"fuel_injectors", "extra_tank", "cargo_rack", "extra_seating" and "mounted_gun", see OVERLAYS) is drawn on top of the vehicle's own PNG once it is installed: ui/vehicle_rendering.py pastes the pieces
listed here onto the full-resolution PNG, and everything that draws the vehicle (convoy scene, vehicles screen, upgrade
card and its PREVIEW) shows the result. An overlay's pieces are pasted in the order of the upgrades in
upgrade_data.UPGRADES (upgrade_data.overlays_of), so a later upgrade's pieces lie over an earlier one's: the rack over the plates, the gun over the rack and the seats.

ADDING THE PICTURE OF A NEW UPGRADE (one that has no entry in OVERLAYS yet): three steps, nothing else in the game or in
tools/overlay_viewer.py needs a change (the viewer, the TO DO lists, the PREVIEW and the convoy scene all follow OVERLAYS).
  1. Put the picture file(s) in assets/vehicles/upgrades.
  2. Add an entry to OVERLAYS below: the overlay's name, its title and short name (for the viewer), the id of the upgrade and
     `files` ({piece number: file name}). Keep OVERLAYS in the same order as the upgrades in upgrade_data.UPGRADES (checked at start).
  3. Add `"overlay": "<name>"` to that upgrade in upgrade_data.UPGRADES (also checked at start: an upgrade with an overlay that is not
     in OVERLAYS, or an entry here whose upgrade does not name it, raises a ValueError).
Then make the layouts with tools/overlay_viewer.py (A shows ALL UPGRADES, O goes through the overlays that fit the vehicle; N adds a
piece, C copies the layout) and paste them into OVERLAY_LAYOUTS (an overlay with no entry there yet needs none: it starts empty).

Each vehicle has its OWN layout, because the body panels, doors and windows sit in different places on every PNG. A layout
is a list of pieces `(piece, x, y, scale)` or `(piece, x, y, scale, True)` for a piece that is mirrored left to right: which picture of the overlay's `files` (by number), where its top-left corner goes on
the vehicle's PNG (in PNG pixels, measured from the top-left of the file) and how much it is scaled (1.0 = as drawn). The
pieces are pasted in list order, so a later one lies over an earlier one.

SCALE RULE: a piece may only be scaled between OVERLAY_SCALE_MIN (0.9) and OVERLAY_SCALE_MAX (1.1); the pieces are pixel art and
more scaling than that makes them blurry or lumpy next to the vehicle. A layout outside that range raises a ValueError when
the game starts, so choose positions that fit the plates at about their drawn size instead of shrinking them to fit. Keep them clear of the wheels (ui/wheels_ui.py
draws the spinning tyres over the picture). The pictures live in assets/vehicles/upgrades.

PIECES PER OVERLAY (the files are in OVERLAYS): armour plating 1-7, reinforced bumper 1-2, engine tune-up 1, fuel injectors 1-2,
extra tank 1, cargo rack 1-2, extra seating 1, mounted gun 1-2. Where an overlay has several pieces, the file numbered _1 is the
original picture (renamed when more pieces were added); the other numbers came later.

REINFORCED BUMPER pieces: 1 and 2 (reinforced_bumper_1.png, reinforced_bumper_2.png, both 234 x 185) are orange riveted ram
plows, a scoop-shaped blade with side wings; 1 has a bundle of dark pipes standing up behind the blade, 2 has riveted plates
there instead (a lower, plainer back). Their layouts use negative x: the bumper hangs off the front of the PNG.

FUEL INJECTOR pieces: 1 (fuel_injectors_1.png, 277 x 51) is a long fuel rail: a vented cylinder at the left, a long bar and hoses
looping underneath; 2 (fuel_injectors_2.png, 163 x 51) is the short version, the same vented cylinder with the hoses at the right.

ARMOUR PLATING pieces: 1-4 are flat panels (side panels, bed sides, the lower body); 5 and 6 are tall door / window covers
with a viewing slit (5 has a flag, 6 has crossed straps); 7 (armor_plating_7.png, 173 x 65) is a wide, flat camouflage panel split
into two plates, for long flat body sides.

CARGO RACK piece: 1 (cargo_racks_1.png, 227 x 58 PNG pixels) is a roof / bed rack loaded with crates, jerry cans and a bedroll. It is one wide piece,
placed on the roof or the load bed, so most vehicles need just one entry; use the scale 0.9-1.1 and the mirror flag to fit it
(a vehicle that is narrower than the rack cannot take it without a bigger rack picture). Piece 2 (cargo_racks_2.png, 165 x 50) is not
a rack but three small separate loads side by side (an orange crate, a dark green box and a low bundle), for roofs or beds that are
too short or too narrow for the whole rack.

MOUNTED GUN pieces: 1 (mounted_gun_1.png, 212 x 77) is a dark machine gun on a swivel mount with its long barrel pointing left, standing on
a flat olive-yellow base plate that is part of the picture (the strip under the gun): for a flat roof or load bed that has nothing to bolt
the gun to. 2 (mounted_gun_2.png, 212 x 63) is the same gun without the base plate (14 px shorter): for a vehicle that already has a
hatch, ring or hard point to sit the mount on. Only the vehicles that are armoured already can mount a gun (upgrade_data.GUN_TYPES is
ALREADY_ARMOURED: armour plating and the gun never fit the same vehicle). Piece 1 was mounted_gun.png before the second one was added.

TO DO: a vehicle that has no layout below is NOT drawn with its upgrade yet (the upgrade still works, it just looks the
same). Layouts are only made for vehicles whose PNG has been looked at, never guessed. The vehicles still missing, per overlay,
are in OVERLAY_TODO; run
`python data/upgrade_overlays.py` to print them (and to see which picture files are missing). To add a vehicle: put its entry in
OVERLAY_LAYOUTS[<overlay>] (it leaves the list by itself).
"""
import os

from . import upgrade_data

# THE REGISTRY. overlay name -> {"title": the viewer's name for it, "short": its short name in the viewer's status line,
# "upgrade": the id of the upgrade (upgrade_data.UPGRADES) that shows it, "files": {piece number: file name in
# assets/vehicles/upgrades}}. In the order of the upgrades in upgrade_data.UPGRADES.
OVERLAYS = {
    "armor_plating": {
        "title": "ARMOUR PLATING", "short": "plating", "upgrade": "armor_plating",
        "files": {1: "armor_plating.png", 2: "armor_plating_2.png", 3: "armor_plating_3.png",
                  4: "armor_plating_4.png", 5: "armor_plating_5.png", 6: "armor_plating_6.png",
                  7: "armor_plating_7.png"},
    },
    "reinforced_bumper": {
        "title": "REINFORCED BUMPER", "short": "bumper", "upgrade": "reinforced_bumper",
        "files": {1: "reinforced_bumper_1.png", 2: "reinforced_bumper_2.png"},
    },
    "engine_tuneup": {
        "title": "ENGINE TUNE-UP", "short": "engine", "upgrade": "engine_tuneup",
        "files": {1: "engine_tuneup_1.png", 2: "engine_tuneup_2.png"},
    },
    "fuel_injectors": {
        "title": "FUEL INJECTORS", "short": "injectors", "upgrade": "fuel_injectors",
        "files": {1: "fuel_injectors_1.png", 2: "fuel_injectors_2.png"},
    },
    "extra_tank": {
        "title": "EXTRA FUEL TANK", "short": "tank", "upgrade": "extra_tank",
        "files": {1: "extra_tank.png"},
    },
    "cargo_rack": {
        "title": "CARGO RACK", "short": "rack", "upgrade": "cargo_racks",
        "files": {1: "cargo_racks_1.png", 2: "cargo_racks_2.png"},
    },
    "extra_seating": {
        "title": "EXTRA SEATING", "short": "seats", "upgrade": "extra_seating",
        "files": {1: "extra_seating.png"},
    },
    "mounted_gun": {
        "title": "MOUNTED GUN", "short": "gun", "upgrade": "mounted_gun",
        "files": {1: "mounted_gun_1.png", 2: "mounted_gun_2.png"},
    },
}

# Derived from the registry (the names the rest of the game and the viewer use).
# overlay name -> {piece number: file name in assets/vehicles/upgrades}
OVERLAY_FILES = {name: dict(spec["files"]) for name, spec in OVERLAYS.items()}
# overlay name -> the vehicle types its upgrade can be installed on: the vehicles the layouts may cover, and the ones the TO DO
# lists and tools/overlay_viewer.py go through (upgrade_data.UPGRADES[...]["types"] of the overlay's upgrade).
OVERLAY_TYPES = {name: tuple(upgrade_data.get_upgrade(spec["upgrade"])["types"]) for name, spec in OVERLAYS.items()}

OVERLAY_SCALE_MIN = 0.9   # see SCALE RULE in the header
OVERLAY_SCALE_MAX = 1.1

# Looks that are not vehicle types but a bigger drawing of one: look name -> (the vehicle type it shows, how many times bigger its PNG is
# than that vehicle's own PNG). They get their own layouts (copied from the vehicle's and converted by that factor, then free to be
# adjusted); the pieces are scaled by the same factor, so the SCALE RULE range is multiplied by it for them.
OVERLAY_LOOKS = {"Semi-Truck Trailer": ("Semi-Truck", 1.745)}

# overlay name -> {vehicle sprite name: [(piece, x, y, scale), ...]}
OVERLAY_LAYOUTS = {
    "armor_plating": {
        "Pickup Truck": [(5, 235, 67, 1.10), (6, 336, 70, 1.07)],
        "Passenger Van": [(1, 355, 71, 1.08), (3, 471, 72, 1.06), (4, 274, 73, 1.08), (6, 186, 76, 1.07, True),
                  (4, 578, 76, 1.00, True)],
        "School Bus": [(1, 637, 53, 0.90), (2, 303, 50, 0.98), (3, 199, 50, 0.94), (4, 465, 54, 0.90),
                        (3, 527, 49, 1.00, True)],
        "Semi-Truck": [(6, 364, 88, 1.01), (2, 605, 147, 1.00, True), (4, 560, 149, 1.00), (3, 470, 148, 1.00)],
        "Semi-Truck Trailer": [(6, 632, 173, 1.76), (3, 1597, 370, 1.75), (2, 1487, 374, 1.75), (4, 1396, 373, 1.75),
                       (3, 1234, 371, 1.75), (1, 988, 246, 1.57), (1, 1141, 248, 1.57), (1, 1293, 246, 1.57),
                       (1, 1442, 246, 1.57), (1, 1593, 244, 1.57), (1, 1743, 244, 1.57), (1, 988, 144, 1.57),
                       (1, 1144, 146, 1.57), (1, 1297, 148, 1.57)],
        "Fuel Tanker": [(6, 135, 66, 0.90, True), (1, 518, 168, 1.00), (1, 610, 169, 0.99)],
        "Ambulance": [(5, 175, 63, 0.97)],
        "Tow/Recovery Truck": [(6, 191, 62, 0.97, True), (1, 292, 120, 1.10, True)],
        "Sedan": [(5, 238, 26, 1.10), (6, 342, 26, 1.10)],
        "Civilian SUV": [(1, 297, 31, 1.07), (4, 495, 35, 0.96, True), (3, 414, 31, 1.02, True), (5, 200, 30, 1.04)],
        "Utility SUV": [(1, 306, 54, 0.94), (2, 398, 57, 0.90, True), (5, 209, 52, 1.09)],
        "Postal Van": [(5, 167, 45, 1.08), (1, 278, 143, 1.00, True), (1, 360, 143, 1.00), (1, 439, 143, 1.00, True)],
        "Box Truck": [(5, 167, 60, 1.02), (1, 303, 100, 1.00), (1, 393, 100, 1.00), (1, 483, 99, 1.00), (1, 564, 99, 1.00),
              (1, 302, 46, 1.00), (1, 392, 46, 1.00), (1, 482, 46, 1.00), (1, 563, 45, 1.00), (3, 472, 166, 1.00),
              (3, 578, 165, 1.00)],
        "City Bus": [(1, 171, 68, 0.95), (2, 319, 68, 1.00), (1, 254, 69, 0.95), (4, 567, 69, 0.95), (3, 479, 70, 0.95),
             (1, 398, 70, 0.94), (1, 617, 68, 0.95)],
        "Motorhome": [(1, 453, 68, 1.00), (1, 280, 66, 1.02), (5, 142, 91, 1.00)],
        "Fire Engine": [(6, 186, 58, 0.92), (5, 107, 55, 0.93), (3, 364, 146, 1.00), (2, 363, 90, 1.01)],
        "Hatchback": [(5, 239, 20, 1.10), (6, 340, 18, 1.10)],
        "Taxi": [(6, 358, 48, 1.10), (5, 252, 44, 1.10)],
        "Station Wagon": [(7, 408, 28, 1.04), (5, 234, 31, 1.10), (6, 329, 31, 1.10)],
        "Minivan": [(1, 339, 26, 1.00), (6, 317, 26, 1.10), (5, 214, 25, 1.09), (3, 437, 25, 1.03), (4, 512, 31, 0.99, True)],
        "Coach Bus": [(1, 120, 44, 1.02), (7, 436, 45, 1.00, True), (3, 688, 47, 1.00), (1, 598, 44, 1.02), (1, 218, 45, 1.02),
              (3, 310, 48, 1.00), (4, 381, 49, 0.98)],
        "Sports Car": [(5, 283, 15, 1.10)],
        "Delivery Van": [(5, 187, 22, 1.06), (1, 520, 26, 1.04), (7, 287, 92, 1.04), (7, 288, 27, 1.03, True),
                 (4, 570, 82, 1.02, True)],
        "Moving Truck": [(5, 156, 67, 0.99), (1, 283, 109, 1.00), (1, 377, 111, 1.00, True), (1, 471, 111, 1.00),
                 (1, 566, 112, 1.00), (1, 471, 53, 1.00, True), (1, 566, 54, 1.00)],
        "Tourist Bus": [(4, 409, 93, 0.90), (2, 286, 92, 0.90), (1, 160, 146, 1.10), (1, 261, 147, 1.10), (3, 364, 147, 1.10),
                (1, 474, 148, 1.10), (4, 510, 236, 1.10, True)],
    },
    "reinforced_bumper": {
        "Pickup Truck": [(2, -96, 70, 1.00)],
        "Passenger Van": [(1, -99, 95, 1.00)],
        "School Bus": [(2, -131, 73, 1.00)],
        "Semi-Truck": [(1, -97, 126, 1.00)],
        "Semi-Truck Trailer": [(1, -172, 239, 1.75)],
        "Fuel Tanker": [(1, -144, 70, 1.00)],
        "Ambulance": [(1, -110, 62, 1.00)],
        "Military Humvee": [(2, -127, 46, 1.00)],
        "Tow/Recovery Truck": [(1, -103, 49, 1.00)],
        "Sedan": [(2, -90, 15, 1.00)],
        "Civilian SUV": [(2, -116, 32, 1.00)],
        "Utility SUV": [(2, -105, 36, 1.00)],
        "Postal Van": [(2, -97, 72, 1.00)],
        "Box Truck": [(1, -116, 76, 1.00)],
        "City Bus": [(2, -131, 64, 1.00)],
        "Motorhome": [(1, -132, 88, 1.00)],
        "Fire Engine": [(1, -124, 110, 0.90)],
        "Hatchback": [(1, -120, 27, 1.00)],
        "Taxi": [(2, -103, 44, 1.00)],
        "Station Wagon": [(1, -120, 36, 1.00)],
        "Delivery Van": [(1, -119, 39, 1.00)],
        "Moving Truck": [(2, -129, 79, 1.00)],
        "Coach Bus": [(1, -142, 85, 1.00)],
        "Sports Car": [(2, -113, 2, 1.05)],
        "Utility Service Truck": [(2, -122, 87, 1.00)],
        "Motorcycle": [(1, -50, 47, 1.00)],
        "Dirt Bike": [(1, -58, 54, 1.00)],
        "Scooter": [(2, -110, 62, 1.00)],
        "Formula 1 Car": [(1, -88, 33, 1.10)],
    },
    "engine_tuneup": {
        "Pickup Truck": [(1, 212, 203, 1.00)],
        "Passenger Van": [(1, 207, 233, 1.00)],
        "School Bus": [(1, 201, 207, 0.90)],
        "Fuel Tanker": [(1, 307, 174, 0.90)],
        "Ambulance": [(2, 257, -4, 0.92)],
        "Tow/Recovery Truck": [(2, 265, -15, 0.90)],
        "Sedan": [(1, 205, 152, 1.00)],
        "Civilian SUV": [(1, 180, 169, 0.95)],
        "Postal Van": [(2, 257, -13, 1.00)],
        "Box Truck": [(2, 259, -18, 0.90)],
        "Military Humvee": [(1, 163, 183, 0.90)],
        "Hatchback": [(1, 182, 165, 0.92)],
        "Taxi": [(1, 197, 175, 0.98)],
        "Station Wagon": [(1, 184, 167, 1.00)],
        "Minivan": [(1, 181, 167, 1.00)],
        "Motorhome": [(2, 222, -1, 1.00)],
        "Fire Engine": [(2, 270, -18, 1.00)],
        "Formula 1 Car": [(1, 379, 154, 1.00)],        
    },
    "fuel_injectors": {
        "Pickup Truck": [(2, 66, 88, 0.90)],
        "Passenger Van": [(2, 193, 23, 0.90)],
        "Formula 1 Car": [(1, 623, 76, 1.00)],
    },
    "extra_tank": {
        "Pickup Truck": [(1, 497, 63, 1.04)],
        "Passenger Van": [(1, 341, 175, 0.99)],
        "School Bus": [(1, 590, 140, 1.00)],
        "Ambulance": [(1, 284, 177, 1.00)],
        "Tow/Recovery Truck": [(1, 187, 171, 1.00)],
        "City Bus": [(1, 377, 171, 0.90)],
    },
    "cargo_rack": {
        "Pickup Truck": [(1, 246, 16, 0.98)],
        "Passenger Van": [(1, 308, 3, 1.10)],
        "Ambulance": [(2, 302, -23, 1.00), (1, 386, -36, 1.05)],
        "Tow/Recovery Truck": [(1, 395, 72, 1.00)],
        "Civilian SUV": [(2, 254, -26, 0.90), (1, 340, -25, 1.00)],
        "City Bus": [(1, 292, -27, 1.00)],
        "Station Wagon": [(1, 285, -32, 1.10)],
        "Tourist Bus": [(1, 593, 30, 1.10, True), (1, 369, 30, 1.10, True), (1, 180, 30, 1.10, True)],
    },
    "mounted_gun": {
        "Garbage Truck": [(1, 251, -45, 1.00)],
        "Presidential Limo": [(1, 273, -60, 1.00)],
        "Military Humvee": [(1, 161, 125, 1.00)],
        "Military Cargo Truck": [(2, 137, -14, 0.90)],
        "Armored Personnel Carrier": [(1, 292, 77, 0.90)],
        "Tank": [(1, 295, 124, 0.90)],
        "Prototype Military Vehicle": [(2, 779, 114, 1.01), (2, 713, 10, 1.00), (2, 1034, 20, 1.00, True), (2, 275, 76, 1.00)],
    },
    # Extra seating: no layouts placed yet (they start empty by themselves).
}
for _overlay in OVERLAYS:   # an overlay that has no layouts yet (a new one) simply starts empty
    OVERLAY_LAYOUTS.setdefault(_overlay, {})

# Fail loudly at import on a registry that does not match upgrade_data, or on a piece that is scaled out of range or does not exist.
_with_overlay = [u["overlay"] for u in upgrade_data.UPGRADES if u.get("overlay")]
for _overlay, _spec in OVERLAYS.items():
    _upgrade = upgrade_data.get_upgrade(_spec["upgrade"])
    if _upgrade is None:
        raise ValueError(f"{_overlay}: there is no upgrade with the id {_spec['upgrade']!r} in upgrade_data.UPGRADES")
    if _upgrade.get("overlay") != _overlay:
        raise ValueError(f"{_overlay}: add \"overlay\": \"{_overlay}\" to the upgrade {_spec['upgrade']!r} in upgrade_data.UPGRADES")
    if not _spec["files"] or not all(isinstance(_number, int) for _number in _spec["files"]):
        raise ValueError(f"{_overlay}: `files` must map piece numbers (1, 2, ...) to file names")
for _name in _with_overlay:
    if _name not in OVERLAYS:
        raise ValueError(f"upgrade_data.UPGRADES has an upgrade with the overlay {_name!r}, which is not in upgrade_overlays.OVERLAYS")
if _with_overlay != list(OVERLAYS):   # overlays_of() pastes them in catalogue order, so the viewer must show them in that order
    raise ValueError(f"OVERLAYS must be in the order of upgrade_data.UPGRADES: {_with_overlay} (catalogue) vs {list(OVERLAYS)} (here)")
for _overlay, _layouts in OVERLAY_LAYOUTS.items():
    if _overlay not in OVERLAYS:
        raise ValueError(f"OVERLAY_LAYOUTS has layouts for {_overlay!r}, which is not in OVERLAYS")
    for _vehicle, _pieces in _layouts.items():
        _base, _size = OVERLAY_LOOKS.get(_vehicle, (_vehicle, 1.0))
        if _base not in OVERLAY_TYPES[_overlay]:
            raise ValueError(f"{_overlay} / {_vehicle}: this vehicle cannot have that upgrade (see its `types` in upgrade_data.py), or its name is mistyped")
        for _entry in _pieces:
            if len(_entry) not in (4, 5):
                raise ValueError(f"{_overlay} / {_vehicle}: {_entry} must be (piece, x, y, scale) or (piece, x, y, scale, True)")
            _piece, _x, _y, _scale = _entry[:4]
            if _piece not in OVERLAY_FILES[_overlay]:
                raise ValueError(f"{_overlay} / {_vehicle}: there is no piece {_piece}")
            if not OVERLAY_SCALE_MIN * _size - 0.01 <= _scale <= OVERLAY_SCALE_MAX * _size + 0.01:
                raise ValueError(f"{_overlay} / {_vehicle}: piece {_piece} is scaled {_scale}, outside "
                                 f"{OVERLAY_SCALE_MIN * _size:.2f}-{OVERLAY_SCALE_MAX * _size:.2f}")

# Vehicles that can have each overlay's upgrade but have no layout yet (see the note at the top).
OVERLAY_TODO = {name: tuple(t for t in OVERLAY_TYPES[name] if t not in OVERLAY_LAYOUTS[name]) for name in OVERLAYS}


def has_overlay(vehicle_type, overlay):
    """True when `overlay` has a layout for this vehicle (so installing the upgrade changes its picture)."""
    return vehicle_type in OVERLAY_LAYOUTS.get(overlay, {})


if __name__ == "__main__":
    picture_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "vehicles", "upgrades")
    for name, spec in OVERLAYS.items():
        todo = OVERLAY_TODO[name]
        print(f"{spec['title'].title()}: {len(OVERLAY_LAYOUTS[name])} vehicles done, {len(todo)} still to do:")
        for vehicle in todo:
            print("  ", vehicle)
        missing = [file for file in spec["files"].values() if not os.path.exists(os.path.join(picture_dir, file))]
        if missing:
            print(f"   !! picture files missing from {picture_dir}: {', '.join(missing)}")

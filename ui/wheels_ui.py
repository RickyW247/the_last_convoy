"""Spinning wheels for the vehicles of THE LAST CONVOY's convoy scene (the title screen draws the same scene).

The vehicle PNGs have their wheels painted in. For a vehicle listed in VEHICLE_WHEELS the wheels are taken out again as
separate pictures (assets/vehicles/wheels/): every frame the painted wheel is covered with a small dark plug (the shape
of the tyre, so nothing of the old wheel shows) and the loose tyre is drawn on top, turned a little further. The body is
untouched, so the vehicles screen, the upgrade screen and the trailers keep using the plain PNG.

The turning follows ui.convoy_scene.animation_time(): it stops in the pause menu and runs faster while SPACE is held. Speed and
an on / off switch are in config.py (WHEEL_SPIN_REVS_PER_SECOND, WHEEL_STEPS_PER_REV, WHEELS_ANIMATED; for the tracks TREAD_LINKS_PER_SECOND,
TREAD_STEPS, TREAD_PHASE, TREAD_SHADE, TREAD_GLINT).

The dust the wheels kick up in the convoy scene (VEHICLE_DUST_POINTS, TRAILER_DUST, dust_points) is listed below the wheels, since it
belongs to the same wheels: when you add or move a wheel, check its dust point too.

To animate another vehicle: save its tyres as PNGs in assets/vehicles/wheels/ and add an entry to VEHICLE_WHEELS (below).
`hub` is the middle of the wheel and `scale` the size of the tyre picture relative to the PNG (1.0 = as it is, 0.82 = 82%),
both measured on the vehicle's own full-size PNG (the one in assets/vehicles, not the shrunk sprite). Wheels of different
vehicles can share one tyre picture: the van and the bus use the pickup's tyres, drawn smaller or larger through `scale`.
The point a tyre picture turns around is set per picture in TYRE_CENTERS. A vehicle with no entry is not animated. A towed trailer's wheels are listed the same way in TRAILER_WHEELS (hubs measured on the trailer's own PNG).
A wheel with no "image" but a "radius" (the Clown Car) spins its OWN painted wheel: a round piece of the vehicle's PNG, `radius`
PNG pixels around `hub`, is cut out and turned over the place it came from (no plug is needed, it covers itself). Use this for
wheels that look too different from the pickup's tyres.
A tracked machine (the Bulldozer, the Excavator) has no tyres to turn: it is listed in VEHICLE_TREADS (below) instead, and
its tracks are shaded with light and dark bands that run round the track (along the top, round the sprocket, back along the
bottom), one band per link, so the tracks look as if they move. The links themselves stay painted; only the shading moves.
It is drawn from the vehicle's own PNG, like the wheels, and follows the same animation clock and on / off switch.
"""
import math
import os
import sys
from functools import lru_cache

import pygame

from config import (WHEELS_ANIMATED, WHEEL_SPIN_REVS_PER_SECOND, WHEEL_STEPS_PER_REV,
                    TREAD_LINKS_PER_SECOND, TREAD_STEPS, TREAD_PHASE, TREAD_SHADE, TREAD_GLINT)
from data.vehicle_data import SPRITE_PLACEHOLDERS
from .vehicle_rendering import block_size, get_rig_source, get_vehicle_source, rig_overlap

_WHEEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "vehicles", "wheels")

# The point each tyre picture is turned around, in the picture's own pixels (the hub, nudged towards the middle of the
# tyre's outline so the tread does not wobble).
TYRE_CENTERS = {
    "pickup_truck_front.png": (61, 62),
    "pickup_truck_rear.png": (63, 61),
    # The Monster Truck's own tyres, cropped from monster_truck.png (front at (48, 180), rear at (400, 169) in that PNG, an
    # exact match at scale 1.0). The centres are the hubs' positions inside the crops, measured on the files.
    "monster_truck_front.png": (109, 100),
    "monster_truck_rear.png": (112, 111),
    # The Prototype Military Vehicle's own tyres, cropped from prototype_military_vehicle.png (top-left corners at (213, 194),
    # (511, 202) and (887, 198) in that PNG, an exact match at scale 1.0). The centres are the middle of each tyre's outline
    # inside its crop, measured on the files.
    "prototype_military_vehicle_front.png": (110, 108),
    "prototype_military_vehicle_middle.png": (105, 100),
    "prototype_military_vehicle_rear.png": (107, 103),
    # The Dirt Bike's spoked tyres, cropped from dirt_bike.png (top-left corners at (0, 138) and (258, 147) in that PNG, an
    # exact match at scale 1.0). The centres are the middle of each tyre's outline inside its crop, measured on the files.
    "dirt_bike_front.png": (69, 66),
    "dirt_bike_rear.png": (68, 64),
    # The Scooter's tyre (its front wheel, cropped from scooter.png); the rear wheel uses the same picture. The centre is the
    # middle of the tyre's outline inside the crop, measured on the file.
    "scooter_wheel.png": (48, 45),
    # The Motorcycle's own tyres (cropped from motorcycle.png). The centres are the middle of each tyre's outline inside its
    # crop, measured on the files (the rear crop has some empty space above the tyre).
    "motorcycle_front.png": (71, 70),
    "motorcycle_back.png": (70, 80),
    # The Car Carrier Truck's tyre (its front wheel, cropped from car_carrier_truck.png: an exact match at (87, 178) at scale 1.0);
    # all five wheels use this one picture, drawn smaller through `scale`. The centre is the middle of the tyre's outline inside
    # the crop, measured on the file.
    "car_carrier_truck_wheel.png": (55, 55),
    # The Wrecking Ball Truck's own tyres, cropped from wrecking_ball_truck.png (top-left corners at (179, 222), (698, 236) and
    # (841, 234) in that PNG, an exact match at scale 1.0). The centres are between the hub and the middle of each tyre's
    # outline inside its crop, measured on the files.
    "wrecking_ball_truck_front.png": (92, 89),
    "wrecking_ball_truck_middle.png": (85, 79),
    "wrecking_ball_truck_rear.png": (80, 81),
}

# Vehicles whose body is drawn OVER the spinning wheels (instead of the wheels over the body): vehicle sprite name -> a PNG
# of the same size as the vehicle's own PNG with the wheels taken out (assets/vehicles/wheels/). Use it when something of the
# body (forks, swingarm, mudguard) passes in front of the wheel, so a tyre drawn on top would cover it. draw_wheels draws
# the plug and the tyre as usual and then this picture on top, scaled to the vehicle.
VEHICLE_BODY_OVERLAYS = {
    "Dirt Bike": "dirt_bike_wheelless.png",
    "Scooter": "scooter_wheelless.png",
    "Motorcycle": "motorcycle_wheelless.png",
}

# vehicle sprite name -> its wheels, front first. All of these were fitted to the vehicles' PNGs by matching the tyre picture
# against the painted wheel (the pickup's two tyres were cut out of pickup_truck.png, an exact match at scale 1.0).
VEHICLE_WHEELS = {
    "Pickup Truck": (
        {"image": "pickup_truck_front.png", "hub": (154, 229), "scale": 1.0},
        {"image": "pickup_truck_rear.png", "hub": (544, 231), "scale": 1.0},
    ),
    "Passenger Van": (
        {"image": "pickup_truck_front.png", "hub": (152, 242), "scale": 1.0},
        {"image": "pickup_truck_rear.png", "hub": (546, 244), "scale": 1.0},
    ),
    "School Bus": (
        {"image": "pickup_truck_front.png", "hub": (110, 217), "scale": 0.82},
        {"image": "pickup_truck_rear.png", "hub": (548, 219), "scale": 0.82},
    ),
    "Ambulance": (
        {"image": "pickup_truck_front.png", "hub": (133, 203), "scale": 0.81},
        {"image": "pickup_truck_rear.png", "hub": (491, 203), "scale": 0.81},
    ),
    "Box Truck": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (134, 227), "scale": 1.0},
        {"image": "pickup_truck_rear.png", "hub": (526, 229), "scale": 1.0},
        {"image": "pickup_truck_rear.png", "hub": (628, 229), "scale": 1.0},
    ),
    "City Bus": (
        {"image": "pickup_truck_front.png", "hub": (222, 203), "scale": 0.83},
        {"image": "pickup_truck_rear.png", "hub": (569, 204), "scale": 0.83},
    ),
    "Armored Personnel Carrier": (   # four axles (8x8); hubs measured on the PNG. The front tyre is drawn a little larger than the three rear ones, like the painted wheels
        {"image": "pickup_truck_front.png", "hub": (196, 217), "scale": 1.06},
        {"image": "pickup_truck_rear.png", "hub": (331, 217), "scale": 0.98},
        {"image": "pickup_truck_rear.png", "hub": (470, 217), "scale": 0.98},
        {"image": "pickup_truck_rear.png", "hub": (603, 217), "scale": 0.98},
    ),
    "Civilian SUV": (
        {"image": "pickup_truck_front.png", "hub": (127, 178), "scale": 0.87},
        {"image": "pickup_truck_rear.png", "hub": (486, 180), "scale": 0.87},
    ),
    "Coach Bus": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (166, 230), "scale": 0.88},
        {"image": "pickup_truck_rear.png", "hub": (570, 229), "scale": 0.88},
        {"image": "pickup_truck_rear.png", "hub": (661, 229), "scale": 0.88},
    ),
    "Crane Truck": (   # seven axles: one front wheel and six rear wheels
        {"image": "pickup_truck_front.png", "hub": (220, 210), "scale": 0.89},
        {"image": "pickup_truck_rear.png", "hub": (523, 210), "scale": 0.89},
        {"image": "pickup_truck_rear.png", "hub": (624, 210), "scale": 0.89},
        {"image": "pickup_truck_rear.png", "hub": (888, 210), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (995, 210), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (1101, 210), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (1210, 210), "scale": 0.90},
    ),
    "Delivery Van": (
        {"image": "pickup_truck_front.png", "hub": (139, 182), "scale": 0.92},
        {"image": "pickup_truck_rear.png", "hub": (524, 182), "scale": 0.88},
    ),
    "Dump Truck": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (130, 229), "scale": 1.05},
        {"image": "pickup_truck_rear.png", "hub": (458, 231), "scale": 1.04},
        {"image": "pickup_truck_rear.png", "hub": (564, 230), "scale": 1.05},
    ),
    "Moon Rover": (   # four axles (8x8); hubs fitted to the copper rings
        {"image": "pickup_truck_front.png", "hub": (154, 293), "scale": 0.86},
        {"image": "pickup_truck_rear.png", "hub": (356, 293), "scale": 0.86},
        {"image": "pickup_truck_rear.png", "hub": (506, 293), "scale": 0.86},
        {"image": "pickup_truck_rear.png", "hub": (644, 293), "scale": 0.86},
    ),
    "Fire Engine": (
        {"image": "pickup_truck_front.png", "hub": (189, 224), "scale": 1.02},
        {"image": "pickup_truck_rear.png", "hub": (586, 224), "scale": 1.02},
    ),
    "Flatbed Truck": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (129, 194), "scale": 0.98},
        {"image": "pickup_truck_rear.png", "hub": (580, 200), "scale": 0.97},
        {"image": "pickup_truck_rear.png", "hub": (693, 200), "scale": 0.97},
    ),
    "Food Truck": (
        {"image": "pickup_truck_front.png", "hub": (129, 216), "scale": 0.85},
        {"image": "pickup_truck_rear.png", "hub": (563, 216), "scale": 0.85},
    ),
    "Fuel Tanker": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (105, 212), "scale": 0.88},
        {"image": "pickup_truck_rear.png", "hub": (567, 220), "scale": 0.88},
        {"image": "pickup_truck_rear.png", "hub": (662, 220), "scale": 0.88},
    ),
    "Garbage Truck": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (115, 214), "scale": 0.87},
        {"image": "pickup_truck_rear.png", "hub": (453, 212), "scale": 0.87},
        {"image": "pickup_truck_rear.png", "hub": (554, 214), "scale": 0.87},
    ),
    "Hatchback": (
        {"image": "pickup_truck_front.png", "hub": (134, 173), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (487, 172), "scale": 0.90},
    ),
    "Hearse": (
        {"image": "pickup_truck_front.png", "hub": (131, 157), "scale": 0.72},
        {"image": "pickup_truck_rear.png", "hub": (540, 158), "scale": 0.72},
    ),
    "Ice Cream Van": (
        {"image": "pickup_truck_front.png", "hub": (132, 218), "scale": 0.85},
        {"image": "pickup_truck_rear.png", "hub": (460, 218), "scale": 0.85},
    ),
    "Landscaping Truck": (
        {"image": "pickup_truck_front.png", "hub": (137, 211), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (535, 216), "scale": 0.90},
    ),
    "Limousine": (
        {"image": "pickup_truck_front.png", "hub": (130, 138), "scale": 0.82},
        {"image": "pickup_truck_rear.png", "hub": (671, 139), "scale": 0.82},
    ),
    "Military Cargo Truck": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (150, 207), "scale": 0.93},
        {"image": "pickup_truck_rear.png", "hub": (532, 212), "scale": 0.94},
        {"image": "pickup_truck_rear.png", "hub": (642, 212), "scale": 0.94},
    ),
    "Military Humvee": (   # the spare tyre on the back is not a wheel and stays still
        {"image": "pickup_truck_front.png", "hub": (121, 200), "scale": 0.88},
        {"image": "pickup_truck_rear.png", "hub": (424, 204), "scale": 0.88},
    ),
    "Minivan": (
        {"image": "pickup_truck_front.png", "hub": (131, 178), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (499, 178), "scale": 0.90},
    ),
    "Mobile Command Vehicle": (
        {"image": "pickup_truck_front.png", "hub": (116, 243), "scale": 0.80},
        {"image": "pickup_truck_rear.png", "hub": (531, 243), "scale": 0.80},
    ),
    "Moving Truck": (   # a second rear wheel is only half visible behind the first and stays painted
        {"image": "pickup_truck_front.png", "hub": (125, 218), "scale": 0.85},
        {"image": "pickup_truck_rear.png", "hub": (551, 223), "scale": 0.85},
    ),
    "Utility SUV": (
        {"image": "pickup_truck_front.png", "hub": (145, 185), "scale": 0.92},
        {"image": "pickup_truck_rear.png", "hub": (421, 184), "scale": 0.92},
    ),
    "Police Sedan": (
        {"image": "pickup_truck_front.png", "hub": (145, 178), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (504, 175), "scale": 0.90},
    ),
    "Police SUV": (
        {"image": "pickup_truck_front.png", "hub": (147, 194), "scale": 1.00},
        {"image": "pickup_truck_rear.png", "hub": (487, 196), "scale": 1.00},
    ),
    "Postal Van": (
        {"image": "pickup_truck_front.png", "hub": (146, 213), "scale": 0.88},
        {"image": "pickup_truck_rear.png", "hub": (439, 212), "scale": 0.88},
    ),
    "Presidential Limo": (
        {"image": "pickup_truck_front.png", "hub": (141, 151), "scale": 0.82},
        {"image": "pickup_truck_rear.png", "hub": (583, 150), "scale": 0.82},
    ),
    "Prison Transport Bus": (
        {"image": "pickup_truck_front.png", "hub": (105, 207), "scale": 0.85},
        {"image": "pickup_truck_rear.png", "hub": (641, 211), "scale": 0.85},
    ),
    "Refrigerated Truck": (
        {"image": "pickup_truck_front.png", "hub": (142, 205), "scale": 0.86},
        {"image": "pickup_truck_rear.png", "hub": (574, 210), "scale": 0.86},
    ),
    "Road Maintenance Truck": (
        {"image": "pickup_truck_front.png", "hub": (174, 258), "scale": 1.08},
        {"image": "pickup_truck_rear.png", "hub": (625, 269), "scale": 1.06},
    ),
    "Motorhome": (   # the spare tyre on the back is not a wheel and stays still
        {"image": "pickup_truck_front.png", "hub": (113, 236), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (515, 236), "scale": 0.90},
    ),
    "Sedan": (
        {"image": "pickup_truck_front.png", "hub": (154, 157), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (481, 159), "scale": 0.90},
    ),
    "Semi-Truck": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (155, 262), "scale": 0.98},
        {"image": "pickup_truck_rear.png", "hub": (562, 262), "scale": 0.98},
        {"image": "pickup_truck_rear.png", "hub": (658, 262), "scale": 0.98},
    ),
    "Semi-Truck Trailer": (   # the Semi-Truck once its cargo upgrade is installed: its PNG is about 2.9x the size of the semi's, so the tyres are too
        {"image": "pickup_truck_front.png", "hub": (273, 478), "scale": 1.56},
        {"image": "pickup_truck_rear.png", "hub": (985, 484), "scale": 1.56},
        {"image": "pickup_truck_rear.png", "hub": (1135, 485), "scale": 1.56},
        {"image": "pickup_truck_rear.png", "hub": (1884, 481), "scale": 1.56},
        {"image": "pickup_truck_rear.png", "hub": (2032, 481), "scale": 1.56},
    ),
    "Station Wagon": (
        {"image": "pickup_truck_front.png", "hub": (133, 181), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (498, 180), "scale": 0.90},
    ),
    "Taxi": (
        {"image": "pickup_truck_front.png", "hub": (145, 189), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (502, 188), "scale": 0.90},
    ),
    "Tow/Recovery Truck": (   # one front wheel and two rear wheels (a double axle)
        {"image": "pickup_truck_front.png", "hub": (143, 205), "scale": 0.85},
        {"image": "pickup_truck_rear.png", "hub": (522, 203), "scale": 0.85},
        {"image": "pickup_truck_rear.png", "hub": (617, 206), "scale": 0.85},
    ),
    "TV Broadcasting Van": (
        {"image": "pickup_truck_front.png", "hub": (131, 214), "scale": 0.82},
        {"image": "pickup_truck_rear.png", "hub": (505, 214), "scale": 0.82},
    ),
    "Utility Service Truck": (
        {"image": "pickup_truck_front.png", "hub": (133, 221), "scale": 0.87},
        {"image": "pickup_truck_rear.png", "hub": (523, 220), "scale": 0.87},
    ),
    "Clown Car": (   # its wheels look nothing like the pickup's tyres: its own painted wheels are turned instead
        {"hub": (112, 221), "radius": 32},
        {"hub": (376, 221), "radius": 32},
    ),
    "Tourist Bus": (
        {"hub": (216, 283), "radius": 53},
        {"hub": (649, 284), "radius": 49},
        {"hub": (742, 285), "radius": 48},
    ),
    "Mobile Laboratory": (
        {"hub": (122, 295), "radius": 54},
        {"hub": (542, 300), "radius": 51},
    ),
    "Vintage Police Car": (   # the far-side wheels painted behind the car stay still
        {"hub": (208, 208), "radius": 53},
        {"hub": (551, 208), "radius": 51},
    ),
    "Wrecking Ball Truck": (   # a front axle and a rear tandem; its own cropped tyres (wrecking_ball_truck_front/middle/rear.png, hubs = crop corner + centre)
        {"image": "wrecking_ball_truck_front.png", "hub": (271, 311), "scale": 1.0},
        {"image": "wrecking_ball_truck_middle.png", "hub": (783, 315), "scale": 1.0},
        {"image": "wrecking_ball_truck_rear.png", "hub": (921, 315), "scale": 1.0},
    ),
    # Hubs and radii below are estimated by eye from the PNGs (not measured on the files); re-measure if a wheel looks off.
    "Formula 1 Car": (   # slick tyres with yellow sidewalls: their own painted wheels are turned (hubs measured on the PNG)
        {"hub": (313, 158), "radius": 56},
        {"hub": (1048, 158), "radius": 56},
    ),
    "Prototype Military Vehicle": (   # three axles; its own cropped tyres (prototype_military_vehicle_front/middle/rear.png, hubs = crop corner + centre); the far-side wheel painted between the 2nd and 3rd stays still
        {"image": "prototype_military_vehicle_front.png", "hub": (323, 302), "scale": 1.0},
        {"image": "prototype_military_vehicle_middle.png", "hub": (616, 302), "scale": 1.0},
        {"image": "prototype_military_vehicle_rear.png", "hub": (994, 301), "scale": 1.0},
    ),
    "Sports Car": (
        {"hub": (155, 149), "radius": 50},
        {"hub": (474, 146), "radius": 50},
    ),
    "Armored Cash Truck": (
        {"hub": (175, 230), "radius": 56},
        {"hub": (631, 236), "radius": 54},
    ),
    "Car Carrier Truck": (   # front axle, a second axle under the cab and a three-axle trailer bogie; one tyre picture (the front wheel's crop) for all five, the others drawn smaller (hubs and scales fitted by matching the tyre against each painted wheel)
        {"image": "car_carrier_truck_wheel.png", "hub": (142, 233), "scale": 1.0},
        {"image": "car_carrier_truck_wheel.png", "hub": (433, 239), "scale": 0.83},
        {"image": "car_carrier_truck_wheel.png", "hub": (1056, 237), "scale": 0.87},
        {"image": "car_carrier_truck_wheel.png", "hub": (1150, 237), "scale": 0.87},
        {"image": "car_carrier_truck_wheel.png", "hub": (1242, 237), "scale": 0.87},
    ),
    "Tank": (   # the seven road wheels between the tracks turn (hubs measured on the PNG); the track, the front idler and the rear sprocket stay painted and still
        {"hub": (178, 221), "radius": 27},
        {"hub": (251, 221), "radius": 27},
        {"hub": (321, 221), "radius": 27},
        {"hub": (393, 221), "radius": 27},
        {"hub": (465, 221), "radius": 27},
        {"hub": (534, 221), "radius": 27},
        {"hub": (602, 221), "radius": 27},
    ),
    "Excavator": (   # only the rear drive sprocket turns (hub measured on the PNG); the front idler stays painted
        {"hub": (596, 236), "radius": 24},
    ),
    "Bulldozer": (   # only the rear drive sprocket turns (hub measured on the PNG, radius kept just inside the track's band of links); the front idler stays painted
        {"hub": (507, 190), "radius": 26},
    ),
    "Dirt Bike": (   # its own cropped spoked tyres (dirt_bike_front/rear.png); the body (dirt_bike_wheelless.png) is drawn over them
        {"image": "dirt_bike_front.png", "hub": (69, 204), "scale": 1.0},
        {"image": "dirt_bike_rear.png", "hub": (326, 211), "scale": 1.0},
    ),
    "Scooter": (   # one tyre picture for both wheels (the front wheel's crop, an exact match at (1, 174) in scooter.png; the rear wheel is the same tyre drawn at (215, 176))
        {"image": "scooter_wheel.png", "hub": (49, 219), "scale": 1.0},
        {"image": "scooter_wheel.png", "hub": (263, 221), "scale": 1.0},
    ),
    "Motorcycle": (   # its own cropped tyres (motorcycle_front/back.png); the body (motorcycle_wheelless.png) is drawn over them; tyre crops found at (0, 125) and (281, 120) in motorcycle.png
        {"image": "motorcycle_front.png", "hub": (71, 195), "scale": 1.0},
        {"image": "motorcycle_back.png", "hub": (351, 200), "scale": 1.0},
    ),
    "Monster Truck": (   # its own cropped tyres (monster_truck_front/rear.png); the second pair painted behind them are on the far side and stay still
        {"image": "monster_truck_front.png", "hub": (157, 280), "scale": 1.0},
        {"image": "monster_truck_rear.png", "hub": (512, 280), "scale": 1.0},
    ),
}

# Tracked machines: vehicle sprite name -> {"pitch": the distance between two links in PNG pixels, "tracks": the tracks, the one
# in front first}. A track is either ((left, right, top, bottom), thickness): the outer edge of the track's rounded outline and
# how many PNG pixels deep the band of links is inside it, optionally followed by a third number: how many pixels deeper the
# band goes round the left (front) end, where the links are drawn at a slant and look wider (it is deepest at the tip of the
# end and fades to nothing where the end meets the top and bottom runs); or {"path": points, "reach": pixels}: a line along the middle of
# the links (for a track that is not an oval; a point is (x, y) or (x, y, reach)), both measured on the vehicle's own full-size PNG. Where a path starts and
# ends, and so which way the links run, matters: the bands move from the end of the path towards its start. A track further
# back (the Excavator's far side) is only shaded where the one in front does not cover it.
VEHICLE_TREADS = {
    # The Bulldozer's track is a closed loop whose top run is not flat (it rises towards the sprocket at the right), so it is a
    # path too: along the top to the right, down round the sprocket, back along the bottom, up round the front end. The pitch
    # is 15.037 so that exactly 50 links fit the loop and the bands join up where the path starts and ends.
    "Bulldozer": {"pitch": 15.037, "tracks": ({"path": ((246, 157.5, 5), (300, 157, 5), (340, 155.5, 5.5), (370, 152.5, 6),
                                                        (400, 151, 6), (450, 149.5, 6), (500, 148.5, 6), (518, 150),
                                                        (529, 155), (536, 165), (540, 178), (541, 190), (539, 203),
                                                        (533, 214), (524, 224), (512, 229.5), (500, 230), (255, 230),
                                                        (240, 229, 5.5), (227, 223, 6), (218, 214, 7), (212, 203, 8),
                                                        (210, 190, 8), (214, 178, 8), (222, 168, 7), (232, 160, 6),
                                                        (246, 157.5, 5)),
                                              "reach": 5.5},)},
    "Excavator": {"pitch": 16, "tracks": (((287, 636, 198, 273), 10, 16), ((243, 592, 198, 273), 10, 16))},
    # The Tank's track is not a rounded oval (its top run is hidden under the hull), so it is a path instead: the points
    # run from the top of the rear end, down and along the bottom, up to the top of the front end; `reach` is how many PNG
    # pixels either side of the path still count as track (a point can give its own, as the front end of the track, which is
    # drawn at a slant and so looks wider, does).
    "Tank": {"pitch": 17, "tracks": ({"path": ((686, 184), (684, 196), (675, 209), (664, 219), (652, 228), (641, 236), (631, 244),
                                                (620, 251), (606, 256.5), (158, 256.5, 6), (143, 250, 7), (129, 242, 8),
                                                (116, 233, 9), (104, 224, 10), (97, 212, 10), (92, 197, 10), (92, 194, 10)),
                                      "reach": 6},)},
}

# Towed trailers (upgrade_data.py `trailer`) -> their wheels, measured on the trailer's own full-size PNG like VEHICLE_WHEELS.
# A trailer is drawn as part of its vehicle's rig (vehicle_rendering.get_rig_sprite), so its wheels are drawn by draw_wheels
# whenever the vehicle tows it, whatever the vehicle is (the vehicle's own wheels are animated or not independently).
# `scale` is relative to the trailer's own PNG; draw_wheels adds the size the trailer has next to its vehicle.
TRAILER_WHEELS = {
    "Flatbed Trailer": (   # a double axle
        {"image": "pickup_truck_rear.png", "hub": (456, 129), "scale": 0.90},
        {"image": "pickup_truck_rear.png", "hub": (543, 129), "scale": 0.90},
    ),
    "Utility Trailer": (   # a double axle
        {"image": "pickup_truck_rear.png", "hub": (403, 170), "scale": 0.84},
        {"image": "pickup_truck_rear.png", "hub": (481, 171), "scale": 0.84},
    ),
    "Travel Trailer": (   # a double axle
        {"image": "pickup_truck_rear.png", "hub": (439, 197), "scale": 0.72},
        {"image": "pickup_truck_rear.png", "hub": (512, 197), "scale": 0.72},
    ),
}

# Wheel dust. Where each vehicle's wheels kick up dust in the convoy scene: the x of the back (right) edge of every wheel where it
# meets the road, as a fraction of the sprite's width (the vehicles face left, so the front wheel comes first). Measured
# on the PNGs; a vehicle with two rear axles lists both. A type that is missing here uses DEFAULT_DUST_POINTS.
DEFAULT_DUST_POINTS = (0.25, 0.80)
VEHICLE_DUST_POINTS = {
    "Pickup Truck": (0.28, 0.83),
    "Passenger Van": (0.28, 0.83),
    "School Bus": (0.19, 0.755),
    "Semi-Truck": (0.26, 0.79, 0.92),
    "Fuel Tanker": (0.17, 0.78, 0.90),
    "Ambulance": (0.25, 0.785),
    "Military Humvee": (0.29, 0.845),
    "Tow/Recovery Truck": (0.235, 0.735, 0.855),
    # Estimated from the new sprites; re-measure if the dust looks off.
    "Sedan": (0.31, 0.83),
    "Civilian SUV": (0.32, 0.79),
    "Utility SUV": (0.28, 0.80),
    "Postal Van": (0.32, 0.80),
    "Box Truck": (0.26, 0.78, 0.92),
    "City Bus": (0.36, 0.81),
    "Motorhome": (0.23, 0.80),
    "Fire Engine": (0.30, 0.83),
    # Measured on the new PNGs (rear edge of each wheel where it meets the road).
    "Hatchback": (0.28, 0.88),
    "Coach Bus": (0.23, 0.73, 0.84),
    "Motorcycle": (0.24, 0.91),
    "Dirt Bike": (0.22, 0.89),
    "Delivery Van": (0.25, 0.81),
    "Flatbed Truck": (0.19, 0.75, 0.89),
    "Dump Truck": (0.23, 0.70, 0.85),
    "Military Cargo Truck": (0.23, 0.77, 0.91),
    "Minivan": (0.25, 0.83),
    "Police Sedan": (0.27, 0.83),
    "Police SUV": (0.29, 0.84),
    "Prison Transport Bus": (0.16, 0.83),
    "Scooter": (0.21, 0.89),
    "Sports Car": (0.30, 0.84),
    "Station Wagon": (0.25, 0.80),
    "Taxi": (0.27, 0.80),
    # Measured on the third batch of PNGs (rear edge of each wheel where it meets the road). The tracked machines
    # (Bulldozer, Excavator, Tank) list the rear end of the track and one point part-way along it.
    "Armored Personnel Carrier": (0.30, 0.48, 0.67, 0.84),
    "Bulldozer": (0.45, 0.79),
    "Clown Car": (0.30, 0.84),
    "Excavator": (0.52, 0.91),
    "Food Truck": (0.22, 0.81),
    "Garbage Truck": (0.19, 0.65, 0.79),
    "Hearse": (0.22, 0.80),
    "Ice Cream Van": (0.28, 0.84),
    "Limousine": (0.20, 0.84),
    "Tank": (0.35, 0.87),
    "Mobile Command Vehicle": (0.20, 0.78),
    "TV Broadcasting Van": (0.25, 0.845),
    "Presidential Limo": (0.24, 0.85),
    # Fourth batch of PNGs (estimated from the pictures; re-measure if the dust looks off). The Car Carrier has a
    # front axle, a second axle under the cab and a three-axle trailer bogie.
    "Moving Truck": (0.25, 0.84),
    "Utility Service Truck": (0.25, 0.81),
    "Refrigerated Truck": (0.26, 0.85),
    "Landscaping Truck": (0.27, 0.80),
    "Car Carrier Truck": (0.13, 0.32, 0.75, 0.81, 0.87),
    "Road Maintenance Truck": (0.29, 0.88),
    # Fifth batch (estimated from the pictures; re-measure if the dust looks off). The Crane Truck has seven axles.
    "Armored Cash Truck": (0.30, 0.89),
    "Crane Truck": (0.19, 0.41, 0.48, 0.67, 0.74, 0.82, 0.90),
    "Monster Truck": (0.40, 0.97),
    "Tourist Bus": (0.31, 0.81, 0.91),
    # Sixth batch (estimated from the pictures; re-measure if the dust looks off).
    "Mobile Laboratory": (0.25, 0.87),
    "Vintage Police Car": (0.34, 0.80),
    # Seventh batch (estimated from the pictures; re-measure if the dust looks off). The Prototype has three axles; the
    # Wrecking Ball Truck has a front axle and a rear tandem (the swinging ball itself kicks up no dust).
    "Prototype Military Vehicle": (0.33, 0.55, 0.855),
    "Wrecking Ball Truck": (0.26, 0.65, 0.76),
    # Eighth batch (estimated from the picture; re-measure if the dust looks off).
    "Formula 1 Car": (0.33, 0.97),
    # Moon Rover: four wheels, rear edge of each tyre (hub x + ~130 px) over the PNG's 1892 px width.
    "Moon Rover": (0.27, 0.54, 0.74, 0.92),
    "Semi-Truck Trailer": (0.16, 0.48, 0.55, 0.895, 0.96),   # the Semi-Truck once its cargo upgrade is installed
}

# Towed trailers (upgrade_data.py `trailer`): where each one kicks up dust, as the x of the back edge of each wheel on the
# road, as a fraction of the trailer sprite's own width. Estimated from the PNGs: re-measure if the dust looks off.
TRAILER_DUST = {
    "Utility Trailer": (0.68, 0.80),
    "Flatbed Trailer": (0.67, 0.80),
    "Travel Trailer": (0.67, 0.78),
}
# A vehicle drawn with a stand-in sprite (vehicle_data.SPRITE_PLACEHOLDERS) kicks up the stand-in's dust until it has its own.
for _type, _stand_in in SPRITE_PLACEHOLDERS.items():
    VEHICLE_DUST_POINTS.setdefault(_type, VEHICLE_DUST_POINTS[_stand_in])


def dust_points(look):
    """The dust points of the sprite `look` (its sprite name, upgraded looks included), or DEFAULT_DUST_POINTS."""
    return VEHICLE_DUST_POINTS.get(look) or DEFAULT_DUST_POINTS


WHEEL_PLUG_COLOR = (22, 20, 22)   # the dark inside of the wheel arch, painted over the old wheel
WHEEL_PLUG_GROW = 2               # the plug is this many PNG pixels bigger than the tyre all round, so no edge of the old wheel peeks out
WHEEL_PHASE = 37                  # degrees: each vehicle's wheels start this much further round than the previous one's

_LOADED = {}   # tyre file name, or (vehicle, hub, radius) for a vehicle's own wheel -> (tyre, plug, side) at full size, or None when it cannot be loaded


def _wheel_key(look, wheel):
    return wheel["image"] if "image" in wheel else (look, wheel["hub"], wheel["radius"])


def _load_wheel(look, wheel):
    """(tyre, plug, side): the tyre on a square canvas with its turning centre in the middle, the dark plug of the same
    size (None for a vehicle's own wheel, which needs none) and the canvas side in PNG pixels; None (and one warning)
    when the picture cannot be loaded."""
    key = _wheel_key(look, wheel)
    if key in _LOADED:
        return _LOADED[key]
    if "image" not in wheel:   # the vehicle's own wheel: a round piece of its picture
        source = get_vehicle_source(look)
        if source is None:
            _LOADED[key] = None
            return None
        radius, (hx, hy) = wheel["radius"], wheel["hub"]
        disc = pygame.Surface((2 * radius, 2 * radius), pygame.SRCALPHA)
        disc.blit(source, (radius - hx, radius - hy))
        round_mask = pygame.Surface(disc.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(round_mask, (255, 255, 255, 255), (radius, radius), radius)
        disc.blit(round_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        _LOADED[key] = (disc, None, 2 * radius)
        return _LOADED[key]
    image = key
    path = os.path.join(_WHEEL_DIR, image)
    try:
        tyre = pygame.image.load(path).convert_alpha()
    except (pygame.error, OSError) as exc:
        print(f"Warning: could not load wheel {path!r} ({exc}); the wheel is not animated.", file=sys.stderr)
        _LOADED[key] = None
        return None
    cx, cy = TYRE_CENTERS[image]
    half = max(cx, tyre.get_width() - cx, cy, tyre.get_height() - cy) + WHEEL_PLUG_GROW + 1
    canvas = pygame.Surface((2 * half, 2 * half), pygame.SRCALPHA)
    canvas.blit(tyre, (half - cx, half - cy))
    shape = pygame.mask.from_surface(canvas, 1).to_surface(setcolor=(*WHEEL_PLUG_COLOR, 255), unsetcolor=(0, 0, 0, 0))
    plug = pygame.Surface(canvas.get_size(), pygame.SRCALPHA)
    grow = WHEEL_PLUG_GROW
    for dx in range(-grow, grow + 1):
        for dy in range(-grow, grow + 1):
            if dx * dx + dy * dy <= grow * grow + 1:
                plug.blit(shape, (dx, dy))
    _LOADED[key] = (canvas, plug, 2 * half)
    return _LOADED[key]


@lru_cache(maxsize=512)   # one per (tyre picture, size): a full convoy of different vehicles needs well over 256 (ui/warmup_ui.py fills it ahead of time)
def _plug_picture(key, side):
    return pygame.transform.scale(_LOADED[key][1], (side, side))   # nearest: a hard edge, nothing of the old wheel shows


_OVERLAY_SOURCES = {}   # vehicle sprite name -> its wheelless picture at full size (cut to the trimmed PNG's height), or None when it cannot be loaded


def _overlay_source(look):
    """The wheelless picture of `look` at full size, read from disk once (a failure is cached too, with one warning)."""
    if look in _OVERLAY_SOURCES:
        return _OVERLAY_SOURCES[look]
    path = os.path.join(_WHEEL_DIR, VEHICLE_BODY_OVERLAYS[look])
    try:
        picture = pygame.image.load(path).convert_alpha()
        source = get_vehicle_source(look)
        if source is not None and picture.get_height() > source.get_height():
            picture = picture.subsurface((0, 0, picture.get_width(), source.get_height())).copy()
    except (pygame.error, OSError) as exc:
        print(f"Warning: could not load body overlay {path!r} ({exc}); the {look} wheels are drawn over its body.", file=sys.stderr)
        picture = None
    _OVERLAY_SOURCES[look] = picture
    return picture


@lru_cache(maxsize=64)
def _body_overlay(look, width, height):
    """The wheelless picture of `look` scaled to width x height pixels, or None when it cannot be loaded. Only the scaling
    is cached per size; the file itself is read once (_overlay_source)."""
    picture = _overlay_source(look)
    if picture is None:
        return None
    try:
        return pygame.transform.smoothscale(picture, (max(1, width), max(1, height)))
    except (pygame.error, ValueError):
        return None


@lru_cache(maxsize=3000)
def _tyre_picture(key, side, step):
    """The tyre at `side` pixels, turned `step` / WHEEL_STEPS_PER_REV of a revolution anticlockwise (the convoy drives west,
    so its wheels roll anticlockwise)."""
    flat = pygame.transform.smoothscale(_LOADED[key][0], (side, side))
    return pygame.transform.rotozoom(flat, step * 360.0 / WHEEL_STEPS_PER_REV, 1.0) if step else flat


_TREAD_DATA = {}   # vehicle sprite name -> (pixels, left, top, width, height) of its tracks at full size, or None when it cannot be done


def _stadium_depth(outer, x, y):
    """How many pixels inside the rounded outline `outer` (left, right, top, bottom) the point is (negative: outside)."""
    left, right, top, bottom = outer
    radius, mid = (bottom - top) / 2, (top + bottom) / 2
    return radius - math.hypot(x - min(max(x, left + radius), right - radius), y - mid)


def _track_arclength(outer, x, y):
    """Where the point is along the track, going clockwise from the left end of the top run: along the top run (rightwards),
    round the right end, back along the bottom run, round the left end."""
    left, right, top, bottom = outer
    radius, mid = (bottom - top) / 2, (top + bottom) / 2
    xa, xb = left + radius, right - radius
    run = xb - xa
    if xa <= x <= xb:
        return x - xa if y <= mid else run + math.pi * radius + (xb - x)
    angle = math.atan2(y - mid, x - (xb if x > xb else xa))
    if x > xb:
        return run + radius * (angle + math.pi / 2)
    if angle < 0:
        angle += 2 * math.pi
    return 2 * run + math.pi * radius + radius * (angle - math.pi / 2)


def _path_position(segments, x, y):
    """(distance from the path, how far along it, how far from the path still counts as track there) for the path's
    nearest point to (x, y), or None when no part of the path is near; `segments` come from _path_segments."""
    best = None
    for ax, ay, dx, dy, length, start, reach_a, reach_b, left, right, top, bottom in segments:
        if x < left or x > right or y < top or y > bottom:
            continue
        along = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (length * length)))
        distance = math.hypot(x - (ax + along * dx), y - (ay + along * dy))
        if best is None or distance < best[0]:
            best = (distance, start + along * length, reach_a + along * (reach_b - reach_a))
    return best


def _path_segments(path, reach):
    """The straight pieces of a path as (x, y of the start, dx, dy, length, distance along the path to the start, reach at
    the start, reach at the end and the box that holds every pixel in reach of the piece). A point is (x, y) or
    (x, y, reach): the reach is how many pixels either side of the path count as track, `reach` where a point gives none."""
    segments, start = [], 0.0
    for a, b in zip(path, path[1:]):
        ax, ay, reach_a = a[0], a[1], (a[2] if len(a) > 2 else reach)
        bx, by, reach_b = b[0], b[1], (b[2] if len(b) > 2 else reach)
        length = math.hypot(bx - ax, by - ay)
        wide = max(reach_a, reach_b)
        segments.append((ax, ay, bx - ax, by - ay, length, start, reach_a, reach_b,
                         min(ax, bx) - wide, max(ax, bx) + wide, min(ay, by) - wide, max(ay, by) + wide))
        start += length
    return segments


def _tread_pixels(spec, size, get_pixel):
    """[(x, y, arclength, (r, g, b, a))] for every visible pixel in the bands of links of the tracks in `spec`, where
    get_pixel(x, y) reads the vehicle's PNG (`size` = its width and height)."""
    width, height = size
    pixels, in_front = [], []
    for track in spec["tracks"]:
        if isinstance(track, dict):   # a path: every pixel within `reach` of it
            path, reach = track["path"], track["reach"]
            segments = _path_segments(path, reach)
            xs, ys = [p[0] for p in path], [p[1] for p in path]
            wide = max([reach] + [p[2] for p in path if len(p) > 2])
            for y in range(max(0, int(min(ys) - wide)), min(height, int(max(ys) + wide) + 1)):
                for x in range(max(0, int(min(xs) - wide)), min(width, int(max(xs) + wide) + 1)):
                    nearest = _path_position(segments, x, y)
                    if nearest is not None and nearest[0] <= nearest[2]:
                        arclength = nearest[1]
                        colour = get_pixel(x, y)
                        if colour[3] > 0:
                            pixels.append((x, y, arclength, tuple(colour[:4])))
            continue
        outer, thickness = track[0], track[1]
        front_extra = track[2] if len(track) > 2 else 0   # more depth at the left (front) end of the track, see VEHICLE_TREADS
        left, right, top, bottom = outer
        radius, mid = (bottom - top) / 2, (top + bottom) / 2
        for y in range(max(0, int(top)), min(height, int(bottom) + 1)):
            for x in range(max(0, int(left)), min(width, int(right) + 1)):
                depth = _stadium_depth(outer, x, y)
                reach = thickness
                if front_extra and x < left + radius:   # round the front end: the deepest at its tip, none where it meets the runs
                    reach += front_extra * max(0.0, -math.cos(math.atan2(y - mid, x - (left + radius))))
                if depth < 0 or depth > reach:
                    continue
                if any(_stadium_depth(front, x, y) >= 0 for front in in_front):
                    continue   # covered by the track in front
                colour = get_pixel(x, y)
                if colour[3] > 0:
                    pixels.append((x, y, _track_arclength(outer, x, y), tuple(colour[:4])))
        in_front.append(outer)
    return pixels


def _shade_tread(colour, arclength, pitch, phase):
    """The colour of a track pixel in the animation position `phase` (0 to pitch): the bands move towards smaller arclengths,
    that is forwards along the top run, so the convoy's vehicles (which drive west) have their tracks run the right way."""
    wave = math.cos(2 * math.pi * (arclength + phase) / pitch)
    factor, glint = 1 + TREAD_SHADE * wave, TREAD_GLINT * max(wave, 0.0)
    return tuple(max(0, min(255, int(colour[i] * factor + glint))) for i in range(3)) + (colour[3],)


def _load_treads(look):
    """The pixels of the tracks of `look` (see _tread_pixels) with the box they lie in, read once; None (and one warning)
    when the vehicle's picture cannot be loaded."""
    if look in _TREAD_DATA:
        return _TREAD_DATA[look]
    result = None
    source = get_vehicle_source(look)
    if source is None:
        print(f"Warning: could not load the picture of {look!r}; its tracks are not animated.", file=sys.stderr)
    else:
        pixels = _tread_pixels(VEHICLE_TREADS[look], source.get_size(), lambda x, y: source.get_at((x, y)))
        if pixels:
            left, top = min(p[0] for p in pixels), min(p[1] for p in pixels)
            width, height = max(p[0] for p in pixels) - left + 1, max(p[1] for p in pixels) - top + 1
            result = (pixels, left, top, width, height)
    _TREAD_DATA[look] = result
    return result


@lru_cache(maxsize=64)
def _tread_layer(look, step):
    """The shaded track pixels of `look` for animation position `step` (0 to TREAD_STEPS - 1) at full size: a picture that is
    transparent except for the bands of links, to be drawn over the vehicle's own picture."""
    pixels, left, top, width, height = _TREAD_DATA[look]
    pitch = VEHICLE_TREADS[look]["pitch"]
    layer = pygame.Surface((width, height), pygame.SRCALPHA)
    for x, y, arclength, colour in pixels:
        layer.set_at((x - left, y - top), _shade_tread(colour, arclength, pitch, pitch * step / TREAD_STEPS))
    return layer


@lru_cache(maxsize=512)
def _tread_picture(look, step, width, height):
    return pygame.transform.smoothscale(_tread_layer(look, step), (width, height))


def _draw_treads(surface, look, body, scale, topleft, bottom, now, number):
    """Draw the moving shading over the tracks of `look` (`body` is its full-size picture, `scale` = (drawn width / PNG
    width, drawn height / PNG height), `bottom` the road line the vehicle sits on)."""
    loaded = _load_treads(look)
    if loaded is None:
        return
    _, left, top, width, height = loaded
    step = int((now / 1000.0 * TREAD_LINKS_PER_SECOND + number * TREAD_PHASE) * TREAD_STEPS) % TREAD_STEPS
    picture = _tread_picture(look, step, max(1, round(width * scale[0])), max(1, round(height * scale[1])))
    surface.blit(picture, (topleft[0] + round(left * scale[0]), bottom - round((body.get_height() - top) * scale[1])))


def draw_wheels(surface, look, trailer, sprite_size, topleft, now, number=0):
    """Draw the turning wheels of the vehicle `look` (its sprite name) over its already drawn picture.

    `sprite_size` and `topleft` are the size and position of that picture on `surface` (a vehicle towing a `trailer` is
    one picture with the trailer, which is why the trailer is needed); `now` is ui.convoy_scene.animation_time() and `number`
    the vehicle's place in the convoy (so the wheels of different vehicles are not in step). Does nothing for a vehicle
    without VEHICLE_WHEELS, or when the pictures cannot be loaded."""
    wheels = VEHICLE_WHEELS.get(look)
    tow_wheels = TRAILER_WHEELS.get(trailer) if trailer else None
    treads = look in VEHICLE_TREADS
    if not (wheels or tow_wheels or treads) or not WHEELS_ANIMATED:
        return
    try:
        body = get_vehicle_source(look)
        whole = get_rig_source(look, trailer) if trailer else body
    except KeyError:
        return
    if body is None or whole is None:
        return
    width, height = sprite_size
    fx, fy = width / whole.get_width(), height / whole.get_height()   # drawn size / PNG size
    bottom = topleft[1] + height   # vehicles (and trailers) sit on the road by their bottom edge
    # The wheels jump from one of WHEEL_STEPS_PER_REV positions to the next (a frame-by-frame, pixel-art look), not smoothly.
    turns = now / 1000.0 * WHEEL_SPIN_REVS_PER_SECOND + number * WHEEL_PHASE / 360.0
    step = int(turns * WHEEL_STEPS_PER_REV) % WHEEL_STEPS_PER_REV
    if treads:   # the shading of the tracks goes on first, so a sprocket that turns (VEHICLE_WHEELS) is drawn over it
        _draw_treads(surface, look, body, (fx, fy), topleft, bottom, now, number)
    placed = []   # (wheel, hub on the surface, size factor of its picture on the surface)
    for wheel in wheels or ():
        placed.append((look, wheel,
                       (round(topleft[0] + wheel["hub"][0] * fx), round(bottom - (body.get_height() - wheel["hub"][1]) * fy)),
                       fx))
    if tow_wheels:
        # Where get_rig_source puts the trailer: shrunk by ratio, its left edge under the vehicle's rear end (the hitch overlap),
        # its bottom on the road line.
        tow = get_vehicle_source(trailer)
        if tow is not None:
            ratio = block_size(look) / block_size(trailer)
            left = body.get_width() - rig_overlap(max(1, round(tow.get_width() * ratio)))
            for wheel in tow_wheels:
                placed.append((trailer, wheel,
                               (round(topleft[0] + (left + wheel["hub"][0] * ratio) * fx),
                                round(bottom - (tow.get_height() - wheel["hub"][1]) * ratio * fy)),
                               fx * ratio))
    for owner, wheel, hub, factor in placed:
        loaded = _load_wheel(owner, wheel)
        if loaded is None:
            continue
        key = _wheel_key(owner, wheel)
        side = max(2, round(loaded[2] * wheel.get("scale", 1.0) * factor))
        if loaded[1] is not None:
            plug = _plug_picture(key, side)
            surface.blit(plug, plug.get_rect(center=hub))
        tyre = _tyre_picture(key, side, step)
        surface.blit(tyre, tyre.get_rect(center=hub))
    if wheels and look in VEHICLE_BODY_OVERLAYS:
        # The body goes back on top of the tyres. It covers the vehicle's own part of the picture (not a trailer behind it).
        body_w, body_h = max(1, round(body.get_width() * fx)), max(1, round(body.get_height() * fy))
        overlay = _body_overlay(look, body_w, body_h)
        if overlay is not None:
            surface.blit(overlay, (topleft[0], bottom - body_h))


def warm_wheels(look, trailer, sprite_size):
    """A generator that builds, ahead of time, every picture draw_wheels will ask for on the vehicle `look` (towing `trailer`,
    or None) when its picture is `sprite_size` = (width, height) on screen: the tyre pictures of all WHEEL_STEPS_PER_REV
    positions, the plugs, the body overlay and the track shading of all TREAD_STEPS positions. It does one piece of work per
    `yield`, so ui/warmup_ui.py can stop between the pieces when the frame's time is used up. Nothing is drawn.

    The sizes are worked out exactly as draw_wheels works them out (the same factors and roundings), so the pictures land in
    the caches under the keys draw_wheels will use; when you change the maths there, change it here too. A vehicle that
    draw_wheels does nothing for gives an empty generator."""
    wheels = VEHICLE_WHEELS.get(look)
    tow_wheels = TRAILER_WHEELS.get(trailer) if trailer else None
    treads = look in VEHICLE_TREADS
    if not (wheels or tow_wheels or treads) or not WHEELS_ANIMATED:
        return
    try:
        body = get_vehicle_source(look)
        whole = get_rig_source(look, trailer) if trailer else body
    except KeyError:
        return
    if body is None or whole is None:
        return
    width, height = sprite_size
    fx, fy = width / whole.get_width(), height / whole.get_height()   # drawn size / PNG size (as in draw_wheels)

    owners = [(look, wheel, fx) for wheel in wheels or ()]   # (owner, wheel, size factor of its picture on the screen)
    if tow_wheels:
        tow = get_vehicle_source(trailer)
        if tow is not None:
            ratio = block_size(look) / block_size(trailer)
            owners.extend((trailer, wheel, fx * ratio) for wheel in tow_wheels)

    if treads:
        loaded = _load_treads(look)   # the slow one-off: every pixel of the tracks is read once
        yield
        if loaded is not None:
            _, _left, _top, tread_w, tread_h = loaded
            size = (max(1, round(tread_w * fx)), max(1, round(tread_h * fy)))
            for step in range(TREAD_STEPS):
                _tread_picture(look, step, *size)
                yield

    for owner, wheel, factor in owners:
        loaded = _load_wheel(owner, wheel)
        if loaded is None:
            continue
        key = _wheel_key(owner, wheel)
        side = max(2, round(loaded[2] * wheel.get("scale", 1.0) * factor))
        if loaded[1] is not None:
            _plug_picture(key, side)
        yield
        for step in range(WHEEL_STEPS_PER_REV):
            _tyre_picture(key, side, step)
            yield

    if wheels and look in VEHICLE_BODY_OVERLAYS:
        _body_overlay(look, max(1, round(body.get_width() * fx)), max(1, round(body.get_height() * fy)))
        yield

"""The colours that several sprites of the SCAVENGE minimap share, exactly: every value below is used 2 or more times across ui/site_sprites/.
Near-duplicates within dE 4 were merged into one value in 3.35 (the colours added when the threshold went from 4 uses to 3, and then to 2, were not
checked for that); colours that differ more, or that one sprite uses together as a deliberate contrast, are kept apart on purpose."""

# glass
GLASS       = (150, 170, 200)   # windscreens and window glass
GLASS_BLUE  = (110, 160, 200)   # skylights and lift-shaft glass
GLASS_SHINE = (190, 220, 238)   # the glint line on glass and skylights
GLASS_PALE  = (176, 208, 230)   # pale glass: window mullions
WATER_BLUE  = (60, 150, 212)   # pool water
AQUA        = (110, 192, 232)   # aqua: splashes and EV charger lights

# reds and lights
RED_SIGN       = (186, 52, 52)   # sign bands, company stripes, the red cross
RED_BRIGHT     = (200, 60, 50)   # pumps, fuel cans, small signs
LIGHT_BAR_BLUE = (60, 120, 210)   # the blue of an emergency light bar
LIGHT_BAR_RED  = (210, 60, 60)   # the red of an emergency light bar
RED_DARK       = (100, 28, 26)   # dark red: sign borders and dots
BRICK          = (160, 80, 60)   # brick red: bricks and warm walls

# whites
PURE_WHITE    = (255, 255, 255)   # pure white: glints, highlights and small lights (theme.WHITE is a softer off-white)
WHITE_WALL    = (236, 236, 232)   # white walls, signs and markings
WHITE_BODY    = (235, 235, 240)   # white patrol cars, ambulances and boat hulls
MARKING_WHITE = (225, 228, 235)   # pale pad and runway markings, the plane
LINE_WHITE    = (240, 240, 232)   # bright parking-bay lines, sign lettering and specks
ICE_WHITE     = (226, 240, 248)   # icy white: splashes and glints

# steel and slate
STEEL_DARK       = (96, 100, 108)   # dark steel: roofs, fences and posts
STEEL            = (120, 124, 132)   # mid steel: units, rails, trim, pipes and valves
STEEL_LIGHT      = (150, 154, 162)   # light steel: doors and panels
SLATE            = (84, 88, 98)   # slate-grey walls
SILVER           = (206, 208, 212)   # light silver: vents, windows, rails, roof ribs and lines
STEEL_PALE       = (196, 196, 200)   # pale steel: crates, hubs, trim, pale grey roofs and lines
ROOF_GREY        = (176, 178, 182)   # pale grey roofs and poles
CHARCOAL         = (60, 60, 66)   # charcoal doors, vents and cabs
DARK_METAL       = (40, 42, 50)   # dark metal: axles, wheel hubs, door panels
TYRE             = (30, 30, 36)   # tyres and wheels
WORKSHOP_WALL    = (66, 72, 82)   # the walls of the workshops and fuel stations; dark iron pipes, trailers and wheels
PAD_GREY         = (104, 110, 118)   # dark blue-grey pads and roofs
FENCE_GREY       = (96, 96, 90)   # grey fences and enclosure roofs
STEEL_BLUE       = (96, 112, 134)   # blue steel: the water tower's tank
STEEL_BLUE_LIGHT = (120, 138, 164)   # light blue steel: tank ribs and rims
CONCRETE_COOL    = (128, 130, 138)   # cool concrete: pads and slabs
STEEL_RIB        = (138, 144, 152)   # ribs on steel roofs
STEEL_COOL       = (156, 162, 170)   # cool steel: roofs and ladders
ROOF_COOL        = (150, 164, 184)   # cool blue-grey roofs and lines
POST_GREY        = (70, 70, 64)   # grey fence posts and tanks

# ground and plants
TREE_GREEN   = (36, 88, 48)   # the crown of a small tree
SHRUB_GREEN  = (70, 130, 70)   # the lighter crown of a shrub or small tree
GRASS        = (92, 146, 84)   # a lawn
GRASS_BLADE  = (104, 158, 94)   # the lighter stripes on a lawn
GREEN_DEEP   = (30, 64, 40)   # deep green: pad signs and outlines
GREEN_DARK   = (44, 92, 62)   # dark green: signs and hedges
BUSH_GREEN   = (46, 104, 56)   # bushes and the darker tree crowns
DIRT         = (170, 150, 108)   # packed earth, sandbags
LAWN_OLIVE   = (78, 92, 62)   # the olive lawn of the military sprites
POST_BROWN   = (80, 68, 50)   # wooden posts and fence ties
BROWN_DARK   = (96, 84, 60)   # dark brown: crates and camouflage
GRAVEL       = (150, 150, 140)   # gravel and hardstanding
GRAVEL_LIGHT = (120, 120, 112)   # lighter gravel and bunds
HARDSTAND    = (104, 108, 102)   # green-grey hardstanding
CONCRETE     = (178, 178, 172)   # pale concrete: paths and pads
STONE        = (196, 190, 178)   # stone walls and paving
TAN          = (176, 164, 146)   # tan stucco: towers, offices, gates
OLIVE_LIGHT  = (112, 124, 88)   # olive roofs and canvas, fuel tanks and storage
OLIVE_DRAB   = (84, 98, 66)   # olive drab: military vehicles and the jeep
OLIVE_DARK   = (52, 60, 42)   # dark olive: military walls and vehicle hulls
OLIVE_SHADOW = (36, 42, 32)   # darkest olive: tank tracks and shadows
SAGE         = (126, 136, 100)   # sage: huts and sheds
KHAKI        = (120, 104, 72)   # khaki: vehicles and buildings
KHAKI_LIGHT  = (190, 180, 120)   # light khaki: road and apron markings
GREIGE       = (150, 142, 130)   # warm grey: roof trim, gutters and fittings
CONCRETE_MID = (136, 140, 134)   # mid concrete: roll-up doors, helipads and aprons
STONE_PALE   = (206, 196, 178)   # pale stone: shed and shop roofs
EARTH        = (150, 120, 84)   # packed earth: roofs and yard ground
SAND         = (176, 160, 130)   # sand: warm roofs and entrance paths
SANDBAG      = (160, 136, 90)   # sandbags
TAN_LIGHT    = (200, 188, 150)   # light tan: tents and awnings

# signs, paint and trucks
BLUE_MID    = (70, 120, 170)   # mid blue: water pipes and a blue utility truck
ORANGE_SIGN = (216, 110, 30)   # orange sign bands and lettering
YELLOW_GOLD = (206, 160, 40)   # darker yellow: gate posts and lane markings
SIGN_GREEN  = (46, 150, 84)   # the green of a pharmacy sign
MINT        = (206, 232, 214)   # mint: the pale band of a pharmacy cross
GOLD_DARK   = (120, 90, 20)   # dark gold: crane outlines
LAMP_YELLOW = (240, 210, 80)   # yellow lamps and fruit

# vehicles
YELLOW_SAFETY = (232, 190, 50)   # safety yellow: dock lines, cans, outlines, signs and price boards
CAR_RED       = (176, 60, 52)   # a red car
CAR_BLUE      = (52, 100, 160)   # a blue car
CAR_GREEN     = (70, 130, 90)   # a green car
CAR_GOLD      = (208, 152, 52)   # a gold or mustard car
VEHICLE_WHITE = (214, 214, 208)   # a white trailer or van

# browns and gold
TAUPE        = (92, 84, 78)   # taupe roofs, pumps, scorch marks
BROWN_GREY   = (110, 98, 88)   # brown-grey cabins, crates and towers
DOOR_BROWN   = (60, 50, 46)   # dark brown doors
AMBER        = (222, 176, 40)   # amber: crane, barrels, forklifts
TIMBER       = (126, 88, 54)   # timber: planks, lumber ends and roof ribs
TIMBER_DARK  = (120, 80, 44)   # dark timber: log piles and crates
TIMBER_DEEP  = (110, 76, 46)   # deep timber: outlines and frames
TIMBER_LIGHT = (140, 98, 60)   # light timber: piers and log ends
TIMBER_PALE  = (150, 108, 66)   # pale timber: pallets and stacks
RUST         = (150, 100, 70)   # rust: scrap and corrugated roofs
FENCE_BROWN  = (112, 96, 72)   # wooden fence rails and posts

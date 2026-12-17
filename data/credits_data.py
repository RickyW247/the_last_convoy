"""Credits text for THE LAST CONVOY (edit here).
Third-party licence text is taken from LICENSES.txt."""

CREDITS_TITLE = "CREDITS"


class Link(str):
    """A credits line that opens a web page when clicked (or ENTER on the keyboard): Link("text shown", "https://...").
    It is a str, so everything that handles plain lines handles a Link too; the address is its .url."""

    def __new__(cls, text, url):
        line = super().__new__(cls, text)
        line.url = url
        return line


CC0 = Link("Licence: CC0 1.0 (public domain)", "https://creativecommons.org/publicdomain/zero/1.0/")
CC_BY = Link("Licence: CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/")
PD = Link("Licence: Public domain", "https://creativecommons.org/publicdomain/mark/1.0/")


# (heading, [lines]) blocks, drawn top to bottom.
# Keep individual lines short enough to fit the two-column layout. A line is a plain string or a Link(text, url).
# Layout rule used below: an entry is its text lines first, then its link(s). A text line that follows a link starts
# a new entry (credits_items.py puts a bigger gap there), so a "Changes:" note must come BEFORE the entry's link.
# Entries that share one licence are grouped under a single heading with the licence link once.

CREDITS = [
    (
        "A game by",
        ["RW"]
    ),

    (
        "Design and programming",
        ["RW, Claude, GPT"]
    ),

    (
        "Art",
        ["GPT - DALL·E 3"]
    ),

    (
        "Music",
        [
            "After The Disaster Pt. 1 through 8 by Ilker Yalciner (onemansymphony)",
            "No changes were made to the original music.",
            CC_BY,
            Link("Source: OpenGameArt", "https://opengameart.org/content/after-the-disaster-pt-1-through-8"),

            "We Are Americans, Praise the Lord by Bertha Houston and her congregation",
            "Field recording: Willis James, Library of Congress, 1943",
            "Changes: cut to a short excerpt and converted to OGG.",
            PD,
            Link("Source: Wikimedia Commons", "https://commons.wikimedia.org/wiki/File:Bertha_Houston_-_We_are_Americans,_Praise_the_Lord.ogg"),

            "Hail to the Chief by United States Air Force Concert Band",
            PD,
            Link("Source: Wikimedia Commons", "https://commons.wikimedia.org/wiki/File:United_States_Air_Force_Concert_Band_-_Hail_to_the_Chief.ogg"),
        ]
    ),

    (
        "Sound effects (CC0)",
        [
            CC0,

            "87 Clickety Clips by OwlishMedia",
            Link("Source: OpenGameArt", "https://opengameart.org/content/87-clickety-clips"),

            "Keyboard Soundpack #1 by unicaegames",
            Link("Source: OpenGameArt", "https://opengameart.org/content/keyboard-soundpack-1-typing-and-single-keystrokes"),

            "Parisian Ring Road, Cockpit by Joseph SARDIN",
            Link("Source: BigSoundBank", "https://bigsoundbank.com/parisian-ring-road-cockpit-s1079.html"),

            "Parisian Ring Road #1 by Joseph SARDIN",
            Link("Source: BigSoundBank", "https://bigsoundbank.com/parisian-ring-road-s1080.html"),

            "Crowd Of Zombies Groaning by ShangusBurger",
            Link("Source: Freesound", "https://freesound.org/people/ShangusBurger/sounds/764250/"),

            "Zombies Sound Pack by artisticdude",
            Link("Source: OpenGameArt", "https://opengameart.org/content/zombies-sound-pack"),

            "Repeated Cranking Car Engine Start 02 by SFXMint",
            Link("Source: SFXMint", "https://sfxmint.com/sounds/car-engine-start-02"),

            "Distant War Zone Ambiance by Dragout",
            Link("Source: SFX Free", "https://sfxfree.com/sound/fs-150305-distant-war-zone-ambiance"),

            "Gunshots by kurt",
            Link("Source: OpenGameArt", "https://opengameart.org/content/gunshots"),

            "The Free Firearm Sound Library by Ben Jaszczak, Brian Nelson, Kevin Heras and Matthew Nanney",
            Link("Source: OpenGameArt", "https://opengameart.org/content/the-free-firearm-sound-library"),

            "wind1 by Luke.RUSTLTD",
            Link("Source: OpenGameArt", "https://opengameart.org/content/wind1"),

            "Radio Static 08 and Walkie Talkie 03 by SFXMint",
            Link("Source: SFXMint", "https://sfxmint.com/sound-effects/radio-static"),

            "traffic jam by isohoo",
            Link("Source: Freesound", "https://freesound.org/people/isohoo/sounds/501820/"),

            "R04-30-Music Box by craigsmith",
            Link("Source: Freesound", "https://freesound.org/people/craigsmith/sounds/486239/"),

            "AMB Rain Loop 2 by Kresiek The Furry",
            Link("Source: OpenGameArt", "https://opengameart.org/content/amb-rain-loop-2"),

            "Sea and river wave sounds by RandomMind",
            Link("Source: OpenGameArt", "https://opengameart.org/content/sea-and-river-wave-sounds"),

            "Distant Fog Ship Horn 06 by SFXMint",
            Link("Source: SFXMint", "https://sfxmint.com/sounds/ship-horn-06"),

            "Harbor Ambience 01, 05 and 06 by SFXMint",
            Link("Source: SFXMint", "https://sfxmint.com/sounds/harbor-ambience"),

            "Children Playing, Laughing And Screaming (Playground ambience) by Eightmate",
            Link("Source: Freesound", "https://freesound.org/people/Eightmate/sounds/752675/"),

            "CUA bells rear by dnlucex",
            Link("Source: Freesound", "https://freesound.org/people/dnlucex/sounds/321207/"),

            "Car Honking by MicktheMicGuy",
            Link("Source: Freesound", "https://freesound.org/people/MicktheMicGuy/sounds/434878/"),

            "Random Sounds Samples (dog barking) by Augmentality (Brandon Morris)",
            Link("Source: OpenGameArt", "https://opengameart.org/content/random-sounds-samples"),

            "Night Ambience w/ Crickets by clif_creates",
            Link("Source: Freesound", "https://freesound.org/people/clif_creates/sounds/253664/"),

            "Zipper by AntumDeluge",
            Link("Source: OpenGameArt", "https://opengameart.org/content/zipper"),

            "Some clips were cut shorter, had their volume adjusted, or were converted to OGG; the crowd recording was cut into sections with loops cross-faded. No other changes were made.",
        ]
    ),

    (
        "Sound effects (CC BY 4.0)",
        [
            CC_BY,

            "Ambience, Creepy Wind, A.wav by InspectorJ (www.jshaw.co.uk)",
            "Changes: converted to OGG.",
            Link("Source: Freesound", "https://freesound.org/people/InspectorJ/sounds/413549/"),

            "Roll Up by Yubatake",
            "Changes: shortened to the first 30 seconds and converted to OGG.",
            Link("Source: OpenGameArt", "https://opengameart.org/content/roll-up"),

            "Toolbox Wrench Drawer Rummage 2 by j_soundeffects",
            "Changes: converted to OGG.",
            Link("Source: Freesound", "https://freesound.org/people/j_soundeffects/sounds/847738/"),
        ]
    ),

    (
        "Font",
        [
            "Press Start 2P by CodeMan38",
            "Copyright 2012 The Press Start 2P Project Authors",
            "No changes were made to the original font.",
            Link("Licence: SIL OFL 1.1", "https://openfontlicense.org/open-font-license-official-text/"),
            Link("Source: Google Fonts", "https://fonts.google.com/specimen/Press+Start+2P"),
        ]
    ),

    (
        "Special thanks",
        ["Earn to Die and Organ Trail"]
    ),

    (
        "Licence notice",
        [
            "Each third-party asset remains subject to its own licence.",
            "No ownership of third-party music, sound effects or fonts is claimed.",
            "See LICENSES.txt for the full text.",
        ]
    ),
]

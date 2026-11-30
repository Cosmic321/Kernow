# -*- coding: utf-8 -*-
"""Source art for the loading screens and the main-menu background.

Every entry is ``(name, source, crop)`` where *source* is a path relative to
the repository root and *crop* is ``(left, top, right, bottom)`` in fractions
of the source image, or ``None`` to centre-crop.  The crop is applied first;
the result is then cropped to 4:3 and scaled to 1920 x 1440, the size vanilla
uses for ``gfx/loadingscreens`` and for ``gfx/main_menu/main_menu.dds``.

The 1920 x 1440 canvas matters: the frontend shows loading art as a 4:3
picture, and the background picker reads its tile from a 192 x 144 thumbnail.
The old 1280 x 720 files could not be used for either.

``docs/ART_CREDITS.md`` keeps the attribution for the same list; edit both
together.
"""

# name, source, crop
SCREENS = [
    ("kernow_load_0",
     "image-search/edgehill-1642-battle-painting-english-ci-2.jpg", None),
    ("kernow_load_1",
     "image-search/cromwell-at-dunbar-1650-painting-andrew--3.jpg", None),
    ("kernow_load_2",
     "image-search/battle-of-naseby-1645-painting-civil-war-2.jpg",
     (0.10, 0.00, 0.86, 1.00)),
    ("kernow_load_3",
     "image-search/battle-of-marston-moor-1644-painting-cro-2.jpg", None),
    ("kernow_load_4",
     "image-search/charles-i-equestrian-portrait-van-dyck-p-4.jpg",
     (0.00, 0.00, 1.00, 0.667)),
]

# The main menu is the first thing a player sees, so it gets its own painting
# rather than repeating one of the five loading screens.
MAIN_MENU = ("main_menu",
             "image-search/battle-of-naseby-1645-painting-civil-war-1.jpg", None)

SCREEN_SIZE = (1920, 1440)
THUMB_SIZE = (192, 144)

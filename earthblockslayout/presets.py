# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""The models of the plugin: the five original shapes (1, 2, 3, 3 portrait and 4 blocks), in beige and blue.

Each model is a full-page image laid above the maps; the blocks are transparent windows in it. Frames are fractions
of the page: (x1, y1, x2, y2), y measured from the TOP. They are a little larger than the transparent windows: the
image itself clips the rounded corners and lets the map show through the glass sides."""

import os

PRESETS = {
    "1_bloc": {
        "shape": "square", "landscape": True,
        "blocks": [(0.3305, 0.1660, 0.6527, 0.7650)],
    },
    "2_blocs": {
        "shape": "square", "landscape": True,
        "blocks": [(0.1817, 0.2180, 0.4543, 0.7030),
                   (0.5457, 0.2180, 0.8190, 0.7030)],
    },
    "3_blocs": {
        "shape": "square", "landscape": True,
        "blocks": [(0.1419, 0.2850, 0.3364, 0.6285),
                   (0.4074, 0.2850, 0.6022, 0.6285),
                   (0.6730, 0.2850, 0.8665, 0.6285)],
    },
    "3_blocs_portrait": {
        "shape": "square", "landscape": False,
        "blocks": [(0.3502, 0.0759, 0.6500, 0.3134),
                   (0.3502, 0.3777, 0.6500, 0.6153),
                   (0.3502, 0.6734, 0.6500, 0.9109)],
    },
    "4_blocs": {
        "shape": "square", "landscape": True,
        "blocks": [(0.2763, 0.1090, 0.4882, 0.4870),
                   (0.5107, 0.1090, 0.7203, 0.4870),
                   (0.2763, 0.5256, 0.4882, 0.9000),
                   (0.5107, 0.5256, 0.7203, 0.9000)],
    },
}

# Display order and labels (English; French is in i18n)
PRESET_LABELS = [
    ("1_bloc", "1 block (landscape)"),
    ("2_blocs", "2 blocks (landscape)"),
    ("3_blocs", "3 blocks (landscape)"),
    ("3_blocs_portrait", "3 blocks (portrait)"),
    ("4_blocs", "4 blocks (landscape)"),
]

COLORS = [("beige", "Beige"), ("bleu", "Blue")]

BACKGROUND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backgrounds")


def overlay_path(preset, color="beige"):
    """Full-page image of a model in a colour."""
    return os.path.join(BACKGROUND_DIR, "orig_%s_%s.webp" % (preset, color))


def default_page_size(preset, width_mm=None):
    """(width, height) in mm: 16:9 in landscape (420 mm wide), 4:5 in portrait (240 mm wide)."""
    if PRESETS[preset]["landscape"]:
        w = width_mm or 420.0
        return w, w * 9.0 / 16.0
    w = width_mm or 240.0
    return w, w * 5.0 / 4.0

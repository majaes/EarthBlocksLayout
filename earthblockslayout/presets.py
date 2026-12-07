# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Block geometry of each preset (square presets follow the ArcGIS Pro "Earth Blocks" project that inspired the
plugin; rectangular, mixed and circular presets are original).

Frames are fractions of the page: (x1, y1, x2, y2), y measured from the TOP. They are a little larger than the
transparent openings of the overlay image: the overlay itself clips the rounded corners and lets the map show
through the glass sides of the block."""

import os

PRESETS = {
    "1_bloc": {
        "shape": "square",
        "landscape": True,
        "blocks": [(0.3305, 0.1660, 0.6527, 0.7650)],
    },
    "2_blocs": {
        "shape": "square",
        "landscape": True,
        "blocks": [(0.1817, 0.2180, 0.4543, 0.7030),
                   (0.5457, 0.2180, 0.8190, 0.7030)],
    },
    "3_blocs": {
        "shape": "square",
        "landscape": True,
        "blocks": [(0.1419, 0.2850, 0.3364, 0.6285),
                   (0.4074, 0.2850, 0.6022, 0.6285),
                   (0.6730, 0.2850, 0.8665, 0.6285)],
    },
    "3_blocs_portrait": {
        "shape": "square",
        "landscape": False,
        "blocks": [(0.3502, 0.0759, 0.6500, 0.3134),
                   (0.3502, 0.3777, 0.6500, 0.6153),
                   (0.3502, 0.6734, 0.6500, 0.9109)],
    },
    "4_blocs": {
        "shape": "square",
        "landscape": True,
        "blocks": [(0.2800, 0.1100, 0.4800, 0.4656),
                   (0.5200, 0.1100, 0.7200, 0.4656),
                   (0.2800, 0.5250, 0.4800, 0.8806),
                   (0.5200, 0.5250, 0.7200, 0.8806)],
        # frames of the very first version: they match the original overlay images
        "original_blocks": [(0.2763, 0.1090, 0.4882, 0.4870),
                            (0.5107, 0.1090, 0.7203, 0.4870),
                            (0.2763, 0.5256, 0.4882, 0.9000),
                            (0.5107, 0.5256, 0.7203, 0.9000)],
    },
    # --- rectangular blocks (landscape page)
    "rect_1h": {
        "shape": "rect",
        "landscape": True,
        "blocks": [(0.1700, 0.2000, 0.8300, 0.8000)],
    },
    "rect_1v": {
        "shape": "rect",
        "landscape": True,
        "blocks": [(0.3500, 0.1300, 0.6500, 0.8700)],
    },
    "rect_2h": {
        "shape": "rect",
        "landscape": True,
        "blocks": [(0.2500, 0.1200, 0.7500, 0.4800),
                   (0.2500, 0.5400, 0.7500, 0.9000)],
    },
    "rect_2v": {
        "shape": "rect",
        "landscape": True,
        "blocks": [(0.2200, 0.1400, 0.4600, 0.8600),
                   (0.5400, 0.1400, 0.7800, 0.8600)],
    },
    "rect_4h": {
        "shape": "rect",
        "landscape": True,
        "blocks": [(0.1200, 0.1400, 0.4800, 0.4600),
                   (0.5200, 0.1400, 0.8800, 0.4600),
                   (0.1200, 0.5400, 0.4800, 0.8600),
                   (0.5200, 0.5400, 0.8800, 0.8600)],
    },
    "rect_4v": {
        "shape": "rect",
        "landscape": True,
        "blocks": [(0.1000, 0.1700, 0.2700, 0.8300),
                   (0.3100, 0.1700, 0.4800, 0.8300),
                   (0.5200, 0.1700, 0.6900, 0.8300),
                   (0.7300, 0.1700, 0.9000, 0.8300)],
    },
    # --- mixed: horizontal rectangles with squares / circles (frames of squares and circles are square on the page)
    "mix_rect_carre": {
        "shape": "mixed",
        "shapes": ["rect", "square"],
        "landscape": True,
        "blocks": [(0.0650, 0.2500, 0.5950, 0.7500),
                   (0.6550, 0.2500, 0.9360, 0.7500)],
    },
    "mix_rect_cercle": {
        "shape": "mixed",
        "shapes": ["rect", "circle"],
        "landscape": True,
        "blocks": [(0.0650, 0.2500, 0.5950, 0.7500),
                   (0.6550, 0.2500, 0.9360, 0.7500)],
    },
    "mix_2rect_2carres": {
        "shape": "mixed",
        "shapes": ["rect", "rect", "square", "square"],
        "landscape": True,
        "blocks": [(0.1550, 0.1600, 0.6150, 0.4600),
                   (0.1550, 0.5400, 0.6150, 0.8400),
                   (0.6750, 0.1600, 0.8436, 0.4600),
                   (0.6750, 0.5400, 0.8436, 0.8400)],
    },
    "mix_2rect_2cercles": {
        "shape": "mixed",
        "shapes": ["rect", "rect", "circle", "circle"],
        "landscape": True,
        "blocks": [(0.1550, 0.1600, 0.6150, 0.4600),
                   (0.1550, 0.5400, 0.6150, 0.8400),
                   (0.6750, 0.1600, 0.8436, 0.4600),
                   (0.6750, 0.5400, 0.8436, 0.8400)],
    },
    # --- circular blocks (frames are square on the page: width fraction = height fraction x H / W)
    "cercle_1": {
        "shape": "circle",
        "landscape": True,
        "blocks": [(0.33125, 0.2000, 0.66875, 0.8000)],
    },
    "cercle_2": {
        "shape": "circle",
        "landscape": True,
        "blocks": [(0.1425, 0.2200, 0.4575, 0.7800),
                   (0.5425, 0.2200, 0.8575, 0.7800)],
    },
    "cercle_3": {
        "shape": "circle",
        "landscape": True,
        "blocks": [(0.09625, 0.2800, 0.34375, 0.7200),
                   (0.37625, 0.2800, 0.62375, 0.7200),
                   (0.65625, 0.2800, 0.90375, 0.7200)],
    },
}

# Display order and labels (English; French is in i18n)
PRESET_LABELS = [
    ("1_bloc", "1 block (landscape)"),
    ("2_blocs", "2 blocks (landscape)"),
    ("3_blocs", "3 blocks (landscape)"),
    ("3_blocs_portrait", "3 blocks (portrait)"),
    ("4_blocs", "4 blocks (landscape)"),
    ("rect_1h", "1 horizontal rectangle"),
    ("rect_1v", "1 vertical rectangle"),
    ("rect_2h", "2 horizontal rectangles"),
    ("rect_2v", "2 vertical rectangles"),
    ("rect_4h", "4 horizontal rectangles"),
    ("rect_4v", "4 vertical rectangles"),
    ("mix_rect_carre", "1 rectangle + 1 square"),
    ("mix_rect_cercle", "1 rectangle + 1 circle"),
    ("mix_2rect_2carres", "2 rectangles + 2 squares"),
    ("mix_2rect_2cercles", "2 rectangles + 2 circles"),
    ("cercle_1", "1 circle"),
    ("cercle_2", "2 circles"),
    ("cercle_3", "3 circles"),
]

# Border types, chosen before the preset: a thick translucent glass edge, or a solid frame
BORDERS = [("translucent", "Translucent border"), ("solid", "Solid border"), ("original", "Original border")]

# The very first shapes: the five square presets, in beige and blue, with the full-page images of the first version
# (paper and shadow are part of the image, so the shadow controls and the background option do not apply)
ORIGINAL_PRESETS = ("1_bloc", "2_blocs", "3_blocs", "3_blocs_portrait", "4_blocs")
ORIGINAL_COLORS = ("beige", "bleu")

COLORS = [("beige", "Beige"), ("bleu", "Blue"), ("ardoise", "Slate"), ("sauge", "Sage"), ("perle", "Pearl")]

BACKGROUND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backgrounds")


def background_path(preset, color, border="translucent"):
    """Overlay image holding only the blocks, for a preset, a colour and a border type."""
    return os.path.join(BACKGROUND_DIR, "bg_%s_%s_%s.webp" % (preset, color, border))


def has_original(preset, color):
    return preset in ORIGINAL_PRESETS and color in ORIGINAL_COLORS


def original_path(preset, color):
    """Full-page image of the first version (the blocks are transparent windows in it)."""
    return os.path.join(BACKGROUND_DIR, "orig_%s_%s.webp" % (preset, color))


def blocks_for(preset, border="translucent"):
    """Frames of the blocks; the original border keeps the frames of the first version."""
    cfg = PRESETS[preset]
    if border == "original" and "original_blocks" in cfg:
        return cfg["original_blocks"]
    return cfg["blocks"]


def paper_path(color, landscape=True):
    """Paper of a colour theme (no blocks, no shadow)."""
    return os.path.join(BACKGROUND_DIR, "paper_%s_%s.webp" % (color, "landscape" if landscape else "portrait"))


def block_shapes(preset):
    """Shape of each block: 'square', 'rect' or 'circle'."""
    cfg = PRESETS[preset]
    return cfg.get("shapes") or [cfg["shape"]] * len(cfg["blocks"])


def default_page_size(preset, width_mm=None):
    """(width, height) in mm: 16:9 in landscape (420 mm wide), 4:5 in portrait (240 mm wide)."""
    if PRESETS[preset]["landscape"]:
        w = width_mm or 420.0
        return w, w * 9.0 / 16.0
    w = width_mm or 240.0
    return w, w * 5.0 / 4.0

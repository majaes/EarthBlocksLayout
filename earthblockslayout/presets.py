# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""The models of the plugin: the five original shapes (1, 2, 3, 3 portrait and 4 blocks), in beige and blue, and the
round and rectangular models (1, 2 and 3 blocks); every model has a white (default), a beige and a blue paper.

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

# The round and rectangular models (the square ones are the original models). Each one comes as three images of the
# same size (the canvas `size`, in pixels):
#   shape_<key>_final.webp   the finished model (paper + shadows + glass shapes), used as it is for the beige paper
#   shape_<key>_fond.webp    the paper with texture, shadows and orange glow, and the exact openings of the blocks
#   shape_<key>_forme.webp   the glass shapes alone, laid over the paper
# White and blue only recolour the paper of the "fond" (see tint.py); texture, shadows, glow and glass are kept.
# `windows` are the transparent openings in pixels (x1, y1, x2, y2); the map frames are OUTSET px larger on each side,
# the image clips them to the shape. The 2 and 3 block images are made by dev/build_shapes.py from the single block.
OUTSET = 8
_C, _H, _V = (2400, 1350), (2800, 1350), (2400, 2800)
_SHAPES = {
    "shape_circle": dict(key="circle", size=_C, landscape=True, width=420.0, windows=[(788, 237, 1570, 1038)]),
    "shape_circle_2": dict(key="circle_2", size=_C, landscape=True, width=420.0,
                           windows=[(436, 287, 1090, 957), (1311, 287, 1965, 957)]),
    "shape_circle_3": dict(key="circle_3", size=_C, landscape=True, width=420.0,
                           windows=[(340, 378, 808, 856), (978, 378, 1446, 856), (1614, 378, 2080, 856)]),
    "shape_rect_h": dict(key="rect_h", size=_H, landscape=True, width=420.0, windows=[(455, 263, 2346, 1036)]),
    "shape_rect_h_2": dict(key="rect_h_2", size=_H, landscape=True, width=420.0,
                           windows=[(899, 175, 1901, 585), (899, 685, 1901, 1095)]),
    "shape_rect_h_3": dict(key="rect_h_3", size=_H, landscape=True, width=420.0,
                           windows=[(1045, 130, 1755, 420), (1045, 490, 1755, 780), (1045, 850, 1755, 1140)]),
    "shape_rect_v": dict(key="rect_v", size=_V, landscape=False, width=240.0, windows=[(823, 445, 1578, 2354)]),
    "shape_rect_v_2": dict(key="rect_v_2", size=_V, landscape=False, width=240.0,
                           windows=[(432, 467, 1092, 2133), (1308, 467, 1968, 2133)]),
    "shape_rect_v_3": dict(key="rect_v_3", size=_V, landscape=False, width=240.0,
                           windows=[(245, 651, 759, 1949), (943, 651, 1457, 1949), (1641, 651, 2155, 1949)]),
}
for _name, _cfg in _SHAPES.items():
    _w, _h = _cfg["size"]
    PRESETS[_name] = {
        "shape": _cfg["key"], "landscape": _cfg["landscape"], "tintable": True,
        "aspect": (_w, _h), "base_width": _cfg["width"], "image_key": _cfg["key"],
        "blocks": [(round((x1 - OUTSET) / _w, 4), round((y1 - OUTSET) / _h, 4),
                    round((x2 + OUTSET) / _w, 4), round((y2 + OUTSET) / _h, 4)) for x1, y1, x2, y2 in _cfg["windows"]],
    }

# Display order and labels (English; French is in i18n)
PRESET_LABELS = [
    ("1_bloc", "1 square block (landscape)"),
    ("2_blocs", "2 square blocks (landscape)"),
    ("3_blocs", "3 square blocks (landscape)"),
    ("3_blocs_portrait", "3 square blocks (portrait)"),
    ("4_blocs", "4 square blocks (landscape)"),
    ("shape_circle", "1 round block (landscape)"),
    ("shape_circle_2", "2 round blocks (landscape)"),
    ("shape_circle_3", "3 round blocks (landscape)"),
    ("shape_rect_h", "1 rectangular block (landscape)"),
    ("shape_rect_h_2", "2 rectangular blocks (landscape)"),
    ("shape_rect_h_3", "3 rectangular blocks (landscape)"),
    ("shape_rect_v", "1 rectangular block (portrait)"),
    ("shape_rect_v_2", "2 rectangular blocks (portrait)"),
    ("shape_rect_v_3", "3 rectangular blocks (portrait)"),
]

# Paper colours, in the order of the slider (the first one is the default). White is made from the beige image.
COLORS = [("white", "White"), ("beige", "Beige"), ("bleu", "Blue")]

BACKGROUND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backgrounds")


def overlay_path(preset, color="beige"):
    """Full-page image of an original model, in beige or blue."""
    return os.path.join(BACKGROUND_DIR, "orig_%s_%s.webp" % (preset, color))


def overlay_layers(preset, color="white"):
    """Pictures to stack above the maps, bottom first: [(item id, image path, recolor)], `recolor` being None (use the
    file as it is), "white" or "bleu" (recolour the paper, see tint.py)."""
    if is_tintable(preset):
        if color == "beige":
            return [("Earth Blocks overlay", shape_image_path(preset, "final"), None)]
        return [("Earth Blocks background", shape_image_path(preset, "fond"), color),
                ("Earth Blocks shape", shape_image_path(preset, "forme"), None)]
    if color == "white":
        return [("Earth Blocks overlay", overlay_path(preset, "beige"), "white")]
    return [("Earth Blocks overlay", overlay_path(preset, color), None)]


def is_tintable(preset):
    """True for the single-block shapes (paper and glass shape are separate images)."""
    return bool(PRESETS[preset].get("tintable"))


def shape_image_path(preset, part):
    """Image of a single-block shape: part is "final", "fond" or "forme"."""
    return os.path.join(BACKGROUND_DIR, "shape_%s_%s.webp" % (PRESETS[preset]["image_key"], part))


def default_page_size(preset, width_mm=None):
    """(width, height) in mm: 16:9 in landscape (420 mm wide), 4:5 in portrait (240 mm wide); the single-block shapes
    follow the aspect of their canvas."""
    cfg = PRESETS[preset]
    if "aspect" in cfg:   # single-block shapes: the page has the aspect of their canvas
        w = width_mm or cfg["base_width"]
        return w, w * cfg["aspect"][1] / float(cfg["aspect"][0])
    if cfg["landscape"]:
        w = width_mm or 420.0
        return w, w * 9.0 / 16.0
    w = width_mm or 240.0
    return w, w * 5.0 / 4.0

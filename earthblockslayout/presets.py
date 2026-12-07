# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""The models of the plugin: the five original shapes (1, 2, 3, 3 portrait and 4 blocks), in beige and blue, and the
round and rectangular models (1 to 4 blocks); every model has a white (default), a beige and a blue paper.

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

# The round and rectangular models (the square ones are the original models). Each one is a full-page image per paper
# colour, shape_<key>_<white|beige|bleu>.webp, made of the paper (texture, shadows, orange glow) and the glass shapes
# with transparent openings, like the original models. `windows` are the openings in pixels (x1, y1, x2, y2), in
# reading order; the map frames are OUTSET px larger on each side, the image clips them to the shape.
OUTSET = 8
_C, _H, _V = (2400, 1350), (2800, 1350), (2400, 2800)
_SHAPES = {
    "shape_circle": dict(size=_C, landscape=True, width=420.0, windows=[(787, 236, 1572, 1022)]),
    "shape_circle_2": dict(size=_C, landscape=True, width=420.0,
                           windows=[(436, 287, 1092, 944), (1311, 287, 1967, 944)]),
    "shape_circle_3": dict(size=_C, landscape=True, width=420.0,
                           windows=[(340, 377, 808, 847), (978, 377, 1447, 847), (1613, 377, 2081, 847)]),
    "shape_circle_4": dict(size=_C, landscape=True, width=420.0,
                           windows=[(664, 149, 1168, 653), (1224, 149, 1728, 653),
                                    (664, 708, 1168, 1212), (1224, 708, 1728, 1212)]),
    "shape_rect_h": dict(size=_H, landscape=True, width=420.0, windows=[(455, 262, 2347, 1020)]),
    "shape_rect_h_2": dict(size=_H, landscape=True, width=420.0,
                           windows=[(898, 176, 1901, 577), (899, 686, 1901, 1087)]),
    "shape_rect_h_3": dict(size=_H, landscape=True, width=420.0,
                           windows=[(1046, 130, 1756, 414), (1046, 490, 1756, 774), (1046, 850, 1756, 1134)]),
    "shape_rect_h_4": dict(size=_H, landscape=True, width=420.0,
                           windows=[(424, 274, 1373, 653), (1427, 274, 2376, 653),
                                    (424, 707, 1373, 1086), (1427, 707, 2376, 1086)]),
    "shape_rect_v": dict(size=_V, landscape=False, width=240.0, windows=[(822, 445, 1580, 2337)]),
    "shape_rect_v_2": dict(size=_V, landscape=False, width=240.0,
                           windows=[(431, 467, 1093, 2118), (1308, 467, 1969, 2118)]),
    "shape_rect_v_3": dict(size=_V, landscape=False, width=240.0,
                           windows=[(245, 651, 759, 1939), (943, 651, 1458, 1939), (1641, 651, 2155, 1939)]),
}
for _name, _cfg in _SHAPES.items():
    _w, _h = _cfg["size"]
    PRESETS[_name] = {
        "shape": _name[len("shape_"):], "landscape": _cfg["landscape"], "own_images": True,
        "aspect": (_w, _h), "base_width": _cfg["width"],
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
    ("shape_circle_4", "4 round blocks (landscape)"),
    ("shape_rect_h", "1 rectangular block (landscape)"),
    ("shape_rect_h_2", "2 rectangular blocks (landscape)"),
    ("shape_rect_h_3", "3 rectangular blocks (landscape)"),
    ("shape_rect_h_4", "4 rectangular blocks (landscape)"),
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
    """Pictures to stack above the maps: [(item id, image path, recolor)], `recolor` being None (use the file as it
    is) or "white" (the original models have no white image: their beige paper is whitened, see tint.py)."""
    if PRESETS[preset].get("own_images"):
        return [("Earth Blocks overlay", shape_image_path(preset, color), None)]
    if color == "white":
        return [("Earth Blocks overlay", overlay_path(preset, "beige"), "white")]
    return [("Earth Blocks overlay", overlay_path(preset, color), None)]


def shape_image_path(preset, color):
    """Image of a round or rectangular model in a paper colour (white, beige or bleu)."""
    return os.path.join(BACKGROUND_DIR, "%s_%s.webp" % (preset, color))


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

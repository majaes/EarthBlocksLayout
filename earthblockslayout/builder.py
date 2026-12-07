# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Builds the "Earth Blocks" print layout.

Layers, from bottom to top: the paper (optional), the soft shadows of the blocks (vector shapes with a blur effect,
oriented by the light direction), the maps (each clipped to the shape of its block) and the overlay that holds only
the blocks (translucent glass or solid frame, transparent everywhere else), then the texts."""

import math
import os

from qgis.core import (
    Qgis, QgsBlurEffect, QgsFillSymbol, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture,
    QgsLayoutItemShape, QgsLayoutMeasurement, QgsLayoutSize, QgsPrintLayout, QgsProject, QgsRectangle, QgsTextFormat,
)
from qgis.PyQt.QtCore import QRectF, Qt
from qgis.PyQt.QtGui import QColor, QFont

from . import presets

MM = Qgis.LayoutUnit.Millimeters
POINTS = Qgis.RenderUnit.Points
CREATED_KEY = "earthblockslayout/created"

TEXT_COLORS = {
    "beige": QColor(106, 41, 35),
    "bleu": QColor(35, 52, 82),
    "ardoise": QColor(232, 237, 246),
    "sauge": QColor(47, 74, 58),
    "perle": QColor(39, 50, 74),
}

# Cast shadow of each theme: colour and strength of the main shadow; the translucent glass also casts a tinted glow
SHADOWS = {
    "beige": ((110, 60, 20), 0.46), "bleu": ((20, 40, 85), 0.46), "ardoise": ((2, 4, 10), 0.62),
    "sauge": ((40, 62, 44), 0.42), "perle": ((60, 72, 110), 0.34),
}
GLOW = {
    "beige": (245, 165, 65), "bleu": (95, 160, 235), "ardoise": (105, 135, 185),
    "sauge": (150, 205, 150), "perle": (185, 205, 240),
}

# Colour of the paper seen through the glass where the map has no data (middle of the paper gradient)
PAPER_COLORS = {
    "beige": (239, 215, 180), "bleu": (182, 200, 226), "ardoise": (26, 31, 43), "sauge": (196, 209, 188),
    "perle": (234, 236, 243),
}
MAP_GRAY = (235, 235, 235)

DEFAULT_LIGHT = 315          # the light comes from the top left: the shadow falls to the bottom right

# Geometry of a block, relative to the page width
WINDOW_INSET = 0.0075        # solid frame: the map frame is a little larger than the window
SOLID_RADIUS = 0.020
SOLID_RING = 0.0125          # width of the solid frame
TRANSLUCENT_RADIUS = 0.016
THICKNESS_TRANSLUCENT = 0.017    # visible thickness of the tile under its top face (as drawn in the overlays)
THICKNESS_SOLID = 0.007


class BuildOptions(object):
    """Everything the builder needs. `layers_per_block[i]` is a list of QgsMapLayer, or None = visible layers.
    `light_angle` is the direction the light comes from, in degrees clockwise from the top."""

    def __init__(self, preset="2_blocs", color="beige", name="EarthBlocks", title="", subtitle="", credits="",
                 width_mm=None, margin_mm=0.0, extent=None, crs=None, layers_per_block=None,
                 transparent_background=False, fill_frames=True, border="translucent", shadow=True,
                 light_angle=DEFAULT_LIGHT):
        self.preset = preset
        self.color = color
        self.name = name
        self.title = title
        self.subtitle = subtitle
        self.credits = credits
        self.width_mm = width_mm
        self.margin_mm = margin_mm
        self.extent = extent
        self.crs = crs
        self.layers_per_block = layers_per_block or []
        self.transparent_background = transparent_background
        self.fill_frames = fill_frames
        self.border = border
        self.shadow = shadow
        self.light_angle = light_angle


# ---- geometry shared by the layout and the panel preview ---------------------------------------------------------

def map_background(color, border):
    """Background of the maps: the paper colour under the translucent glass, light grey behind a solid frame."""
    return PAPER_COLORS.get(color, PAPER_COLORS["beige"]) if border == "translucent" else MAP_GRAY


def frames_mm(preset, width, height, margin=0.0, border="translucent"):
    """Map frames (x, y, w, h) in mm."""
    result = []
    for (x1, y1, x2, y2) in presets.blocks_for(preset, border):
        result.append((x1 * width - margin, y1 * height - margin,
                       (x2 - x1) * width + 2 * margin, (y2 - y1) * height + 2 * margin))
    return result


def windows_mm(preset, width, height, border="solid"):
    """Transparent window of each block: (x, y, w, h, shape, corner radius) in mm. A solid frame leaves a ring around
    the window; a translucent border covers the whole frame, so its window is the frame itself."""
    result = []
    solid = border == "solid"
    inset = WINDOW_INSET * width if solid else 0.0
    shapes = presets.block_shapes(preset)
    for shape, (x, y, w, h) in zip(shapes, frames_mm(preset, width, height)):
        x, y, w, h = x + inset, y + inset, w - 2 * inset, h - 2 * inset
        radius = min(w, h) / 2 if shape == "circle" else (SOLID_RADIUS if solid else TRANSLUCENT_RADIUS) * width
        result.append((x, y, w, h, shape, radius))
    return result


def outlines_mm(preset, width, height, border="solid"):
    """Outer outline of each block (window plus the solid frame): (x, y, w, h, shape, corner radius) in mm."""
    ring = SOLID_RING * width if border == "solid" else 0.0
    return [(x - ring, y - ring, w + 2 * ring, h + 2 * ring, shape, radius + ring)
            for (x, y, w, h, shape, radius) in windows_mm(preset, width, height, border)]


def shadow_direction(light_angle):
    """Unit vector (dx, dy), y pointing down, in which the shadow falls: opposite to the light."""
    phi = math.radians((light_angle + 180.0) % 360.0)
    return math.sin(phi), -math.cos(phi)


def shadow_specs(preset, color, width, height, border, light_angle):
    """Soft shadows of the blocks as plain dicts: (x, y, w, h, shape, radius) in mm, blur in mm, colour, opacity.

    The blocks stand on the paper: the shadows start from the footprint of the base (the top face moved down by the
    visible thickness), not from the top face. From the bottom up: the long cast shadow, a tinted glow for the
    translucent glass, a close ambient shadow all around the base and a tight one at the contact."""
    dx, dy = shadow_direction(light_angle)
    shadow_color, strength = SHADOWS.get(color, SHADOWS["beige"])
    drop = (THICKNESS_TRANSLUCENT if border == "translucent" else THICKNESS_SOLID) * width
    specs = []
    for (x, y, w, h, shape, radius) in outlines_mm(preset, width, height, border):
        y += drop                                                  # footprint of the base on the paper
        # diffuse shadows: a very wide and faint one, a wider mid one, then the tight ones at the base
        layers = [(0.052, 0.018, 0.090, shadow_color, strength * 0.55, "normal"),
                  (0.032, 0.008, 0.046, shadow_color, strength * 0.75, "normal")]
        if border == "translucent":    # light that goes through the glass lights the paper next to the block
            layers.append((0.020, 0.008, 0.034, GLOW.get(color, GLOW["beige"]), 0.55, "glow"))
        layers += [(0.0, 0.003, 0.010, shadow_color, 0.42, "normal"), (0.005, 0.0, 0.005, shadow_color, 0.30, "normal")]
        for distance, grow, blur, rgb, opacity, blend in layers:
            g = grow * width
            specs.append(dict(x=x + dx * distance * width - g, y=y + dy * distance * width - g, w=w + 2 * g, h=h + 2 * g,
                              shape=shape, radius=radius + g, blur=blur * width, color=rgb, opacity=opacity,
                              blend=blend))
    return specs


def frame_extent(extent, frame_w, frame_h, fill=True):
    """Extent shown in a frame of the given size. With `fill` the canvas extent is cropped (centred) to the aspect of
    the frame, so the map fills the whole frame; otherwise the whole extent is kept and the frame shows more."""
    if extent is None or extent.isEmpty() or not fill or frame_w <= 0 or frame_h <= 0:
        return extent
    frame_ratio = frame_w / frame_h
    ratio = extent.width() / extent.height()
    cx, cy = extent.center().x(), extent.center().y()
    if frame_ratio > ratio:      # wider frame: keep the width, crop the height
        w, h = extent.width(), extent.width() / frame_ratio
    else:                        # taller frame: keep the height, crop the width
        w, h = extent.height() * frame_ratio, extent.height()
    return QgsRectangle(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def label_specs(preset, color, width, height, title, subtitle, credits):
    """Title, subtitle and credits as plain dicts (text, x, y, w, h in mm, size in points, style, alignment, colour).
    Title and subtitle sit above the first row of blocks, whatever the preset."""
    cfg = presets.PRESETS[preset]
    scale = width / 487.68
    text_color = TEXT_COLORS.get(color, TEXT_COLORS["beige"])
    top = min(block[1] for block in cfg["blocks"]) * height
    pt_per_mm = 72.0 / 25.4
    title_h, sub_h = 0.42 * top, 0.34 * top
    base = 20 * scale * 1.6 if cfg["landscape"] else 16 * scale * 2.0
    x, w = (width * 0.2, width * 0.6) if cfg["landscape"] else (width * 0.1, width * 0.8)
    return [
        dict(text=title, x=x, y=0.12 * top, w=w, h=title_h, size=min(base, title_h * pt_per_mm * 0.62),
             bold=True, italic=False, align="center", color=text_color),
        dict(text=subtitle, x=x, y=0.56 * top, w=w, h=sub_h, size=min(base * 0.7, sub_h * pt_per_mm * 0.62),
             bold=False, italic=True, align="center", color=text_color),
        dict(text=credits, x=6, y=height - 9, w=width * 0.6, h=6, size=6 * scale * 1.6,
             bold=False, italic=False, align="left", color=text_color),
    ]


# ---- layouts created by the plugin --------------------------------------------------------------------------------

def plugin_layouts(project=None):
    """Layouts of the project that were created by this plugin, in the order of the layout manager."""
    project = project or QgsProject.instance()
    return [layout for layout in project.layoutManager().layouts() if layout.customProperty(CREATED_KEY)]


def unique_name(name, project=None):
    """`name` if it is free, otherwise `name 2`, `name 3`..."""
    project = project or QgsProject.instance()
    manager = project.layoutManager()
    if manager.layoutByName(name) is None:
        return name
    n = 2
    while manager.layoutByName("%s %d" % (name, n)) is not None:
        n += 1
    return "%s %d" % (name, n)


# ---- building ------------------------------------------------------------------------------------------------------

def _text_format(size_pt, color, bold=False, italic=False):
    font = QFont()
    font.setPointSizeF(size_pt)
    font.setBold(bold)
    font.setItalic(italic)
    fmt = QgsTextFormat()
    fmt.setFont(font)
    fmt.setSize(size_pt)
    fmt.setSizeUnit(POINTS)
    fmt.setColor(color)
    return fmt


def _add_label(layout, spec):
    label = QgsLayoutItemLabel(layout)
    label.setText(spec["text"])
    label.setTextFormat(_text_format(spec["size"], spec["color"], spec["bold"], spec["italic"]))
    label.setHAlign(Qt.AlignmentFlag.AlignHCenter if spec["align"] == "center" else Qt.AlignmentFlag.AlignLeft)
    label.setVAlign(Qt.AlignmentFlag.AlignVCenter)
    label.attemptSetSceneRect(QRectF(spec["x"], spec["y"], spec["w"], spec["h"]))
    layout.addLayoutItem(label)
    return label


def _shape_type(name):
    try:
        return getattr(QgsLayoutItemShape.Shape, name)
    except AttributeError:
        return getattr(QgsLayoutItemShape, name)


def _add_shape(layout, spec_rect, symbol, item_id):
    x, y, w, h, shape, radius = spec_rect
    item = QgsLayoutItemShape(layout)
    item.setId(item_id)
    item.setShapeType(_shape_type("Ellipse" if shape == "circle" else "Rectangle"))
    if shape != "circle":
        item.setCornerRadius(QgsLayoutMeasurement(radius, MM))
    item.setSymbol(symbol)
    item.attemptSetSceneRect(QRectF(x, y, w, h))
    layout.addLayoutItem(item)
    return item


def _add_clip_shape(layout, window, index):
    """Invisible shape with the outline of a block window; the map of the block is clipped to it."""
    symbol = QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_style": "no"})
    return _add_shape(layout, window, symbol, "Block %d window" % (index + 1))


def _add_shadow(layout, spec, index):
    r, g, b = spec["color"]
    symbol = QgsFillSymbol.createSimple({"color": "%d,%d,%d,%d" % (r, g, b, int(round(spec["opacity"] * 255))),
                                         "outline_style": "no"})
    effect = QgsBlurEffect()
    try:
        effect.setBlurMethod(QgsBlurEffect.BlurMethod.GaussianBlur)
    except AttributeError:
        effect.setBlurMethod(QgsBlurEffect.GaussianBlur)
    effect.setBlurLevel(spec["blur"])
    effect.setBlurUnit(Qgis.RenderUnit.Millimeters)
    symbol.symbolLayer(0).setPaintEffect(effect)
    rect = (spec["x"], spec["y"], spec["w"], spec["h"], spec["shape"], spec["radius"])
    return _add_shape(layout, rect, symbol, ("Glow %d" if spec.get("blend") == "glow" else "Shadow %d") % (index + 1))


def build_layout(options, project=None, register=True):
    """Create the layout and return it. With `register` (default) it is added to the project, replacing a layout of
    the same name. Raises FileNotFoundError / ValueError."""
    if options.preset not in presets.PRESETS:
        raise ValueError("Unknown preset: %s" % options.preset)
    cfg = presets.PRESETS[options.preset]
    original = options.border == "original"
    if original and not presets.has_original(options.preset, options.color):
        raise ValueError("The original border exists only for the five square presets in beige and blue")
    transparent = options.transparent_background and not original
    overlay_path = (presets.original_path(options.preset, options.color) if original
                    else presets.background_path(options.preset, options.color, options.border))
    paper_path = presets.paper_path(options.color, cfg["landscape"])
    for path in (overlay_path,) if original else (overlay_path, paper_path):
        if not os.path.isfile(path):
            raise FileNotFoundError(path)

    project = project or QgsProject.instance()
    width, height = presets.default_page_size(options.preset, options.width_mm)

    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(options.name)
    layout.setCustomProperty(CREATED_KEY, True)
    layout.setCustomProperty("earthblockslayout/preset", options.preset)
    layout.setCustomProperty("earthblockslayout/color", options.color)
    layout.setCustomProperty("earthblockslayout/border", options.border)
    layout.setCustomProperty("earthblockslayout/light", options.light_angle)
    if register:
        manager = project.layoutManager()
        for existing in list(manager.layouts()):
            if existing.name() == options.name:
                manager.removeLayout(existing)
        manager.addLayout(layout)
    layout.pageCollection().page(0).setPageSize(QgsLayoutSize(width, height, MM))
    if transparent:
        layout.pageCollection().setPageStyleSymbol(
            QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_style": "no"}))

    crs = options.crs or project.crs()
    extent = options.extent
    windows = windows_mm(options.preset, width, height, options.border)

    # 1) paper (the original images carry their own paper and shadow)
    if not transparent and not original:
        paper = QgsLayoutItemPicture(layout)
        paper.setId("Paper")
        paper.setPicturePath(paper_path)
        paper.attemptSetSceneRect(QRectF(0, 0, width, height))
        paper.setResizeMode(QgsLayoutItemPicture.ResizeMode.Stretch)
        layout.addLayoutItem(paper)

    # 2) shadows
    if options.shadow and not original:
        for i, spec in enumerate(shadow_specs(options.preset, options.color, width, height, options.border,
                                              options.light_angle)):
            _add_shadow(layout, spec, i)

    # 3) maps, each clipped to the shape of its block
    for i, (x, y, w, h) in enumerate(frames_mm(options.preset, width, height, options.margin_mm, options.border)):
        item = QgsLayoutItemMap(layout)
        item.setId("Block %d" % (i + 1))
        item.setCrs(crs)
        item.attemptSetSceneRect(QRectF(x, y, w, h))
        item.setFrameEnabled(False)
        item.setBackgroundColor(QColor(*map_background(options.color, options.border)))
        item.setBackgroundEnabled(not transparent)
        layout.addLayoutItem(item)
        if extent is not None and not extent.isEmpty():
            item.zoomToExtent(frame_extent(extent, w, h, options.fill_frames))
        if i < len(options.layers_per_block) and options.layers_per_block[i]:
            item.setLayers(list(options.layers_per_block[i]))
            item.setKeepLayerSet(True)
        if not original:      # the original image cuts its own rounded windows
            clip = _add_clip_shape(layout, windows[i], i)
            settings = item.itemClippingSettings()
            settings.setSourceItem(clip)
            settings.setEnabled(True)

    # 4) the blocks (border), above the maps
    overlay = QgsLayoutItemPicture(layout)
    overlay.setId("Earth Blocks overlay")
    overlay.setPicturePath(overlay_path)
    overlay.attemptSetSceneRect(QRectF(0, 0, width, height))
    overlay.setResizeMode(QgsLayoutItemPicture.ResizeMode.Stretch)
    layout.addLayoutItem(overlay)

    # 5) texts
    for spec in label_specs(options.preset, options.color, width, height,
                            options.title, options.subtitle, options.credits):
        _add_label(layout, spec)
    return layout

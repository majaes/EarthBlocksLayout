# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Builds the "Earth Blocks" print layout.

Principle: an overlay image is placed ABOVE the maps. It is opaque (paper, shadows, reflections) except inside the
blocks, which are transparent: the maps show through, with rounded corners.

With `transparent_background`, a variant of the overlay that holds only the blocks is used, the page is made
transparent and each map is clipped to the shape of its block, so the result can be exported with a transparent
background."""

import os

from qgis.core import (
    Qgis, QgsFillSymbol, QgsRectangle, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture, QgsLayoutItemShape,
    QgsLayoutMeasurement, QgsLayoutSize, QgsPrintLayout, QgsProject, QgsTextFormat,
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

# Window of a block, relative to the page width: the map frame is a little larger than the transparent window
WINDOW_INSET = 0.0075
WINDOW_RADIUS = 0.020


class BuildOptions(object):
    """Everything the builder needs. `layers_per_block[i]` is a list of QgsMapLayer, or None = visible layers."""

    def __init__(self, preset="2_blocs", color="beige", name="EarthBlocks", title="", subtitle="", credits="",
                 width_mm=None, margin_mm=0.0, extent=None, crs=None, layers_per_block=None,
                 transparent_background=False, fill_frames=True, border="translucent"):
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


# ---- geometry shared by the layout and the panel preview ---------------------------------------------------------

def frames_mm(preset, width, height, margin=0.0):
    """Map frames (x, y, w, h) in mm."""
    result = []
    for (x1, y1, x2, y2) in presets.PRESETS[preset]["blocks"]:
        result.append((x1 * width - margin, y1 * height - margin,
                       (x2 - x1) * width + 2 * margin, (y2 - y1) * height + 2 * margin))
    return result


def windows_mm(preset, width, height, border="solid"):
    """Transparent window of each block: (x, y, w, h, shape, corner radius) in mm. A solid frame leaves a ring around
    the window; a translucent border covers the whole frame, so its window is the frame itself."""
    result = []
    inset = WINDOW_INSET * width if border == "solid" else 0.0
    shapes = presets.block_shapes(preset)
    for shape, (x, y, w, h) in zip(shapes, frames_mm(preset, width, height)):
        x, y, w, h = x + inset, y + inset, w - 2 * inset, h - 2 * inset
        radius = min(w, h) / 2 if shape == "circle" else (WINDOW_RADIUS if border == "solid" else 0.022) * width
        result.append((x, y, w, h, shape, radius))
    return result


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


def _add_clip_shape(layout, window, index):
    """Invisible shape with the outline of a block window; the map of the block is clipped to it."""
    x, y, w, h, shape, radius = window
    item = QgsLayoutItemShape(layout)
    item.setId("Block %d window" % (index + 1))
    item.setShapeType(_shape_type("Ellipse" if shape == "circle" else "Rectangle"))
    if shape != "circle":
        item.setCornerRadius(QgsLayoutMeasurement(radius, MM))
    item.setSymbol(QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_style": "no"}))
    item.attemptSetSceneRect(QRectF(x, y, w, h))
    layout.addLayoutItem(item)
    return item


def build_layout(options, project=None, register=True):
    """Create the layout and return it. With `register` (default) it is added to the project, replacing a layout of
    the same name. Raises FileNotFoundError / ValueError."""
    if options.preset not in presets.PRESETS:
        raise ValueError("Unknown preset: %s" % options.preset)
    cfg = presets.PRESETS[options.preset]
    transparent = options.transparent_background
    background = presets.background_path(options.preset, options.color, transparent, options.border)
    if not os.path.isfile(background):
        raise FileNotFoundError(background)

    project = project or QgsProject.instance()
    width, height = presets.default_page_size(options.preset, options.width_mm)

    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(options.name)
    layout.setCustomProperty(CREATED_KEY, True)
    layout.setCustomProperty("earthblockslayout/preset", options.preset)
    layout.setCustomProperty("earthblockslayout/color", options.color)
    layout.setCustomProperty("earthblockslayout/border", options.border)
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

    # 1) maps (underneath)
    for i, (x, y, w, h) in enumerate(frames_mm(options.preset, width, height, options.margin_mm)):
        item = QgsLayoutItemMap(layout)
        item.setId("Block %d" % (i + 1))
        item.setCrs(crs)
        item.attemptSetSceneRect(QRectF(x, y, w, h))
        item.setFrameEnabled(False)
        item.setBackgroundColor(QColor(235, 235, 235))
        item.setBackgroundEnabled(not transparent)
        layout.addLayoutItem(item)
        if extent is not None and not extent.isEmpty():
            item.zoomToExtent(frame_extent(extent, w, h, options.fill_frames))
        if i < len(options.layers_per_block) and options.layers_per_block[i]:
            item.setLayers(list(options.layers_per_block[i]))
            item.setKeepLayerSet(True)
        if transparent:   # nothing of the map may show outside the block
            clip = _add_clip_shape(layout, windows[i], i)
            settings = item.itemClippingSettings()
            settings.setSourceItem(clip)
            settings.setEnabled(True)

    # 2) overlay above the maps
    overlay = QgsLayoutItemPicture(layout)
    overlay.setId("Earth Blocks overlay")
    overlay.setPicturePath(background)
    overlay.attemptSetSceneRect(QRectF(0, 0, width, height))
    overlay.setResizeMode(QgsLayoutItemPicture.ResizeMode.Stretch)
    layout.addLayoutItem(overlay)

    # 3) texts
    for spec in label_specs(options.preset, options.color, width, height,
                            options.title, options.subtitle, options.credits):
        _add_label(layout, spec)
    return layout

# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Builds the "Earth Blocks" print layout.

Principle: the maps are placed first; a full-page image is placed ABOVE them. It is opaque (paper, shadows,
reflections) except inside the blocks, which are transparent windows: the maps show through, with rounded corners."""

import os

from qgis.core import (
    Qgis, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture, QgsLayoutSize, QgsPrintLayout, QgsProject,
    QgsRectangle, QgsTextFormat,
)
from qgis.PyQt.QtCore import QRectF, Qt
from qgis.PyQt.QtGui import QColor, QFont, QImage

from . import presets

MM = Qgis.LayoutUnit.Millimeters
POINTS = Qgis.RenderUnit.Points
CREATED_KEY = "earthblockslayout/created"

TEXT_COLORS = {"beige": QColor(106, 41, 35), "bleu": QColor(35, 52, 82), "white": QColor(58, 62, 70)}
MAP_BACKGROUND = QColor(235, 235, 235)


class BuildOptions(object):
    """Everything the builder needs. `layers_per_block[i]` is a list of QgsMapLayer, or None = visible layers.
    `color` is the paper colour (white, beige or blue), which also sets the colour of the texts."""

    def __init__(self, preset="2_blocs", color="white", name="EarthBlocks", title="", subtitle="", credits="",
                 width_mm=None, margin_mm=0.0, extent=None, crs=None, layers_per_block=None, fill_frames=True,
                 block_texts=None):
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
        self.fill_frames = fill_frames
        self.block_texts = block_texts or []     # description of each block (models with several blocks)


# ---- geometry shared by the layout and the panel preview ---------------------------------------------------------

def frames_mm(preset, width, height, margin=0.0):
    """Map frames (x, y, w, h) in mm."""
    result = []
    for (x1, y1, x2, y2) in presets.PRESETS[preset]["blocks"]:
        result.append((x1 * width - margin, y1 * height - margin,
                       (x2 - x1) * width + 2 * margin, (y2 - y1) * height + 2 * margin))
    return result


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


def description_mode(preset):
    """Where the description of each block goes: None (one block: no description), "above" each block, or "side" for
    the 2x2 models: to the left of the blocks of the left column and to the right of those of the right column."""
    count = len(presets.PRESETS[preset]["blocks"])
    if count <= 1:
        return None
    return "side" if count == 4 else "above"


def label_specs(preset, color, width, height, title, subtitle, credits, block_texts=None, margin_mm=0.0):
    """Title, subtitle, credits and the descriptions of the blocks as plain dicts (text, x, y, w, h in mm, size in
    points, style, alignment, vertical alignment, colour). Title and subtitle sit above the first row of blocks (and
    of their descriptions), whatever the preset."""
    cfg = presets.PRESETS[preset]
    scale = width / 487.68
    text_color = TEXT_COLORS.get(color, TEXT_COLORS["beige"])
    pt_per_mm = 72.0 / 25.4
    mode = description_mode(preset)
    desc_size = 8.5 * scale * (1.6 if cfg["landscape"] else 2.0)
    line_h = desc_size / pt_per_mm * 1.5
    gap = 1.5
    reserve = (line_h + gap) if mode == "above" else 0.0
    top = min(block[1] for block in cfg["blocks"]) * height - reserve
    title_h, sub_h = 0.42 * top, 0.34 * top
    base = 20 * scale * 1.6 if cfg["landscape"] else 16 * scale * 2.0
    x, w = (width * 0.2, width * 0.6) if cfg["landscape"] else (width * 0.1, width * 0.8)
    specs = [
        dict(text=title, x=x, y=0.12 * top, w=w, h=title_h, size=min(base, title_h * pt_per_mm * 0.62),
             bold=True, italic=False, align="center", valign="center", color=text_color),
        dict(text=subtitle, x=x, y=0.56 * top, w=w, h=sub_h, size=min(base * 0.7, sub_h * pt_per_mm * 0.62),
             bold=False, italic=True, align="center", valign="center", color=text_color),
        dict(text=credits, x=6, y=height - 9, w=width * 0.6, h=6, size=6 * scale * 1.6,
             bold=False, italic=False, align="left", valign="center", color=text_color),
    ]
    if mode:
        texts = list(block_texts or [])
        for i, (fx, fy, fw, fh) in enumerate(frames_mm(preset, width, height, margin_mm)):
            text = texts[i] if i < len(texts) else ""
            spec = dict(id="Description %d" % (i + 1), text=text, size=desc_size, bold=False, italic=False,
                        color=text_color)
            if mode == "above":
                spec.update(x=fx, y=fy - gap - line_h, w=fw, h=line_h, align="center", valign="bottom")
            elif fx + fw / 2.0 < width / 2.0:     # 2x2, left column: the text sits on the left of the block
                room = min(0.2 * width, max(10.0, fx - 5.0 - 6.0))
                spec.update(x=fx - 5.0 - room, y=fy, w=room, h=fh, align="right", valign="center")
            else:                                 # 2x2, right column: on the right of the block
                room = min(0.2 * width, max(10.0, width - (fx + fw + 12.0) - 6.0))
                spec.update(x=fx + fw + 12.0, y=fy, w=room, h=fh, align="left", valign="center")
            specs.append(spec)
    return specs


def qt_alignment(spec):
    """Qt alignment flags of a label spec."""
    horizontal = {"center": Qt.AlignmentFlag.AlignHCenter, "right": Qt.AlignmentFlag.AlignRight}.get(
        spec["align"], Qt.AlignmentFlag.AlignLeft)
    vertical = {"top": Qt.AlignmentFlag.AlignTop, "bottom": Qt.AlignmentFlag.AlignBottom}.get(
        spec.get("valign"), Qt.AlignmentFlag.AlignVCenter)
    return horizontal, vertical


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
    horizontal, vertical = qt_alignment(spec)
    label.setHAlign(horizontal)
    label.setVAlign(vertical)
    if spec.get("id"):
        label.setId(spec["id"])
    label.attemptSetSceneRect(QRectF(spec["x"], spec["y"], spec["w"], spec["h"]))
    layout.addLayoutItem(label)
    return label


def _add_picture(layout, item_id, path, width, height):
    picture = QgsLayoutItemPicture(layout)
    picture.setId(item_id)
    picture.setPicturePath(path)
    picture.attemptSetSceneRect(QRectF(0, 0, width, height))
    picture.setResizeMode(QgsLayoutItemPicture.ResizeMode.Stretch)
    layout.addLayoutItem(picture)
    return picture


def _layer_path(path, recolor):
    """The picture path of an overlay image: the file itself, or the recoloured paper stored inside the project."""
    if recolor is None:
        return path
    from . import tint
    image = QImage(path)
    if image.isNull():
        raise ValueError("Cannot read %s (Qt WebP plugin missing?)" % path)
    return tint.image_to_data_path(tint.recolor_image(image, recolor))


def build_layout(options, project=None, register=True):
    """Create the layout and return it. With `register` (default) it is added to the project, replacing a layout of
    the same name. Raises FileNotFoundError / ValueError."""
    if options.preset not in presets.PRESETS:
        raise ValueError("Unknown preset: %s" % options.preset)
    if options.color not in dict(presets.COLORS):
        raise ValueError("Unknown colour: %s" % options.color)
    layers = presets.overlay_layers(options.preset, options.color)
    for _item_id, path, _recolor in layers:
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
    if register:
        manager = project.layoutManager()
        for existing in list(manager.layouts()):
            if existing.name() == options.name:
                manager.removeLayout(existing)
        manager.addLayout(layout)
    layout.pageCollection().page(0).setPageSize(QgsLayoutSize(width, height, MM))

    crs = options.crs or project.crs()
    extent = options.extent

    # 1) maps (underneath)
    for i, (x, y, w, h) in enumerate(frames_mm(options.preset, width, height, options.margin_mm)):
        item = QgsLayoutItemMap(layout)
        item.setId("Block %d" % (i + 1))
        item.setCrs(crs)
        item.attemptSetSceneRect(QRectF(x, y, w, h))
        item.setFrameEnabled(False)
        item.setBackgroundColor(MAP_BACKGROUND)
        layout.addLayoutItem(item)
        if extent is not None and not extent.isEmpty():
            item.zoomToExtent(frame_extent(extent, w, h, options.fill_frames))
        if i < len(options.layers_per_block) and options.layers_per_block[i]:
            item.setLayers(list(options.layers_per_block[i]))
            item.setKeepLayerSet(True)

    # 2) the image above the maps (transparent windows)
    for item_id, path, recolor in layers:
        _add_picture(layout, item_id, _layer_path(path, recolor), width, height)

    # 3) texts
    for spec in label_specs(options.preset, options.color, width, height,
                            options.title, options.subtitle, options.credits,
                            options.block_texts, options.margin_mm):
        _add_label(layout, spec)
    return layout

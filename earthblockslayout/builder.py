# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Builds the "Earth Blocks" print layout.

Principle: an overlay image is placed ABOVE the maps. It is opaque (paper, shadows, reflections) except inside the
blocks, which are transparent: the maps show through, with rounded corners."""

import os

from qgis.core import (
    Qgis, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture, QgsLayoutSize, QgsPrintLayout,
    QgsProject, QgsTextFormat,
)
from qgis.PyQt.QtCore import QRectF, Qt
from qgis.PyQt.QtGui import QColor, QFont

from . import presets

MM = Qgis.LayoutUnit.Millimeters
POINTS = Qgis.RenderUnit.Points

TEXT_COLORS = {
    "beige": QColor(106, 41, 35),
    "bleu": QColor(35, 52, 82),
    "ardoise": QColor(232, 237, 246),
    "sauge": QColor(47, 74, 58),
    "perle": QColor(39, 50, 74),
}


class BuildOptions(object):
    """Everything the builder needs. `layers_per_block[i]` is a list of QgsMapLayer, or None = visible layers."""

    def __init__(self, preset="2_blocs", color="beige", name="EarthBlocks", title="", subtitle="", credits="",
                 width_mm=None, margin_mm=0.0, extent=None, crs=None, layers_per_block=None):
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


def _add_label(layout, text, x, y, w, h, size_pt, color, bold=False, italic=False,
               align=Qt.AlignmentFlag.AlignHCenter):
    label = QgsLayoutItemLabel(layout)
    label.setText(text)
    label.setTextFormat(_text_format(size_pt, color, bold, italic))
    label.setHAlign(align)
    label.setVAlign(Qt.AlignmentFlag.AlignVCenter)
    label.attemptSetSceneRect(QRectF(x, y, w, h))
    layout.addLayoutItem(label)
    return label


def build_layout(options, project=None):
    """Create the layout, register it in the project and return it. Raises FileNotFoundError / ValueError."""
    if options.preset not in presets.PRESETS:
        raise ValueError("Unknown preset: %s" % options.preset)
    cfg = presets.PRESETS[options.preset]
    background = presets.background_path(options.preset, options.color)
    if not os.path.isfile(background):
        raise FileNotFoundError(background)

    project = project or QgsProject.instance()
    width, height = presets.default_page_size(options.preset, options.width_mm)

    manager = project.layoutManager()
    for existing in list(manager.layouts()):
        if existing.name() == options.name:
            manager.removeLayout(existing)

    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(options.name)
    manager.addLayout(layout)
    layout.pageCollection().page(0).setPageSize(QgsLayoutSize(width, height, MM))

    crs = options.crs or project.crs()
    extent = options.extent

    # 1) maps (underneath)
    for i, (x1, y1, x2, y2) in enumerate(cfg["blocks"]):
        margin = options.margin_mm
        x = x1 * width - margin
        y = y1 * height - margin
        w = (x2 - x1) * width + 2 * margin
        h = (y2 - y1) * height + 2 * margin

        item = QgsLayoutItemMap(layout)
        item.setId("Block %d" % (i + 1))
        item.setCrs(crs)
        item.attemptSetSceneRect(QRectF(x, y, w, h))
        item.setFrameEnabled(False)
        item.setBackgroundColor(QColor(235, 235, 235))
        layout.addLayoutItem(item)
        if extent is not None and not extent.isEmpty():
            item.zoomToExtent(extent)
        if i < len(options.layers_per_block) and options.layers_per_block[i]:
            item.setLayers(list(options.layers_per_block[i]))
            item.setKeepLayerSet(True)

    # 2) overlay above the maps (transparent blocks)
    overlay = QgsLayoutItemPicture(layout)
    overlay.setId("Earth Blocks overlay")
    overlay.setPicturePath(background)
    overlay.attemptSetSceneRect(QRectF(0, 0, width, height))
    overlay.setResizeMode(QgsLayoutItemPicture.ResizeMode.Stretch)
    layout.addLayoutItem(overlay)

    # 3) texts
    scale = width / 487.68
    color = TEXT_COLORS.get(options.color, TEXT_COLORS["beige"])
    # title and subtitle sit above the first row of blocks, whatever the preset
    top = min(block[1] for block in cfg["blocks"]) * height
    pt_per_mm = 72.0 / 25.4
    title_h, sub_h = 0.42 * top, 0.34 * top
    base = 20 * scale * 1.6 if cfg["landscape"] else 16 * scale * 2.0
    x, w = (width * 0.2, width * 0.6) if cfg["landscape"] else (width * 0.1, width * 0.8)
    _add_label(layout, options.title, x, 0.12 * top, w, title_h,
               min(base, title_h * pt_per_mm * 0.62), color, bold=True)
    _add_label(layout, options.subtitle, x, 0.56 * top, w, sub_h,
               min(base * 0.7, sub_h * pt_per_mm * 0.62), color, italic=True)
    _add_label(layout, options.credits, 6, height - 9, width * 0.6, 6, 6 * scale * 1.6, color,
               align=Qt.AlignmentFlag.AlignLeft)
    return layout

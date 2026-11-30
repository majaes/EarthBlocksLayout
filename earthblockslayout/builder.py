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

TEXT_COLORS = {"beige": QColor(106, 41, 35), "bleu": QColor(35, 52, 82)}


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
    if cfg["landscape"]:
        _add_label(layout, options.title, width * 0.2, height * 0.025, width * 0.6, height * 0.07,
                   20 * scale * 1.6, color, bold=True)
        _add_label(layout, options.subtitle, width * 0.2, height * 0.095, width * 0.6, height * 0.05,
                   14 * scale * 1.6, color, italic=True)
    else:
        _add_label(layout, options.title, width * 0.1, height * 0.02, width * 0.8, height * 0.04,
                   16 * scale * 2.0, color, bold=True)
        _add_label(layout, options.subtitle, width * 0.1, height * 0.055, width * 0.8, height * 0.03,
                   12 * scale * 2.0, color, italic=True)
    _add_label(layout, options.credits, 6, height - 9, width * 0.6, 6, 6 * scale * 1.6, color,
               align=Qt.AlignmentFlag.AlignLeft)
    return layout

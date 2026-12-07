# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Preview of the layout that will be created: paper, shadows, the maps of the blocks (current canvas extent and
chosen layers), the overlay of the chosen border, preset and colour, and the title / subtitle / credits.

The maps are rendered in the background (one job per block) and cached: changing a text, the colour, the light
direction or the background option only repaints."""

from qgis.core import QgsMapRendererParallelJob, QgsMapSettings
from qgis.PyQt.QtCore import QObject, QRectF, QSize, Qt, pyqtSignal
from qgis.PyQt.QtGui import (
    QColor, QFont, QImage, QImageReader, QPainter, QPainterPath, QPixmap, QTextOption,
)

from . import builder, presets

BOX = (330, 215)            # the preview fits in this box, in pixels


def _block_path(window, ratio):
    x, y, w, h, shape, radius = window
    rect = QRectF(x * ratio, y * ratio, w * ratio, h * ratio)
    path = QPainterPath()
    if shape == "circle":
        path.addEllipse(rect)
    else:
        path.addRoundedRect(rect, radius * ratio, radius * ratio)
    return path


class LayoutPreview(QObject):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pixmap = QPixmap()
        self._maps = {}       # block index -> rendered QImage
        self._keys = {}       # block index -> key of the render in `_maps` (or of the job running)
        self._jobs = {}       # block index -> running job
        self._images = {}     # cache of the scaled overlay and paper images
        self._last = None

    # ---- public --------------------------------------------------------------------------------------------------
    def update(self, options, layers_per_block, default_layers, extent, crs):
        """`layers_per_block[i]` is a list of layers or None (= `default_layers`, the visible ones)."""
        self._last = (options, layers_per_block, default_layers, extent, crs)
        width, height = presets.default_page_size(options.preset, options.width_mm)
        ratio = min(BOX[0] / width, BOX[1] / height)
        size = QSize(max(1, int(round(width * ratio))), max(1, int(round(height * ratio))))
        frames = builder.frames_mm(options.preset, width, height, options.margin_mm, options.border)
        for i, (x, y, w, h) in enumerate(frames):
            layers = layers_per_block[i] if i < len(layers_per_block) and layers_per_block[i] else default_layers
            fw, fh = max(1, int(round(w * ratio))), max(1, int(round(h * ratio)))
            block_extent = builder.frame_extent(extent, w, h, options.fill_frames)
            key = (options.preset, i, fw, fh, tuple(layer.id() for layer in layers),
                   block_extent.toString(4) if block_extent is not None and not block_extent.isEmpty() else "",
                   crs.authid() if crs is not None else "", options.margin_mm, options.color, options.border)
            if self._keys.get(i) != key:
                self._keys[i] = key
                self._start_job(i, key, layers, block_extent, crs, QSize(fw, fh))
        for i in [k for k in self._keys if k >= len(frames)]:   # preset with fewer blocks
            self._cancel(i)
            self._keys.pop(i, None)
            self._maps.pop(i, None)
        self._compose(options, size, ratio, width, height, frames)

    def cancel(self):
        for i in list(self._jobs):
            self._cancel(i)

    # ---- map jobs ------------------------------------------------------------------------------------------------
    def _cancel(self, i):
        job = self._jobs.pop(i, None)
        if job is not None:
            try:
                job.cancelWithoutBlocking()
            except RuntimeError:
                pass

    def _start_job(self, i, key, layers, extent, crs, size):
        options = self._last[0]
        self._color, self._border = options.color, options.border
        self._cancel(i)
        self._maps.pop(i, None)
        if not layers or extent is None or extent.isEmpty() or crs is None:
            return
        settings = QgsMapSettings()
        settings.setLayers(list(layers))
        settings.setDestinationCrs(crs)
        settings.setExtent(extent)
        settings.setOutputSize(size)
        settings.setBackgroundColor(QColor(*builder.map_background(self._color, self._border)))
        job = QgsMapRendererParallelJob(settings)
        self._jobs[i] = job
        job.finished.connect(lambda i=i, job=job, key=key: self._job_done(i, job, key))
        job.start()

    def _job_done(self, i, job, key):
        if self._jobs.get(i) is job:
            self._jobs.pop(i, None)
        if self._keys.get(i) == key:
            self._maps[i] = QImage(job.renderedImage())
            if self._last is not None:
                self.update(*self._last)
        job.deleteLater()

    # ---- painting --------------------------------------------------------------------------------------------------
    def _scaled(self, path, size):
        key = (path, size.width(), size.height())
        if key not in self._images:
            reader = QImageReader(path)
            reader.setScaledSize(size)
            self._images[key] = reader.read()
        return self._images[key]

    def _shadow_layer(self, size, specs, ratio):
        """The soft shadows, blurred by drawing them small and scaling them up."""
        layer = QImage(size, QImage.Format.Format_ARGB32_Premultiplied)
        layer.fill(Qt.GlobalColor.transparent)
        painter = QPainter(layer)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        for spec in specs:
            factor = max(1, min(26, int(spec["blur"] * ratio * 0.45)))
            small = QImage(max(1, size.width() // factor), max(1, size.height() // factor),
                           QImage.Format.Format_ARGB32_Premultiplied)
            small.fill(Qt.GlobalColor.transparent)
            sp = QPainter(small)
            sp.setRenderHint(QPainter.RenderHint.Antialiasing)
            sp.scale(1.0 / factor, 1.0 / factor)
            color = QColor(*spec["color"])
            color.setAlphaF(spec["opacity"])
            window = (spec["x"], spec["y"], spec["w"], spec["h"], spec["shape"], spec["radius"])
            sp.fillPath(_block_path(window, ratio), color)
            sp.end()
            painter.drawImage(QRectF(0, 0, size.width(), size.height()), small)
        painter.end()
        return layer

    def _compose(self, options, size, ratio, width, height, frames):
        pix = QPixmap(size)
        pix.fill(QColor(255, 255, 255))
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        original = options.border == "original"
        if original:
            pass        # the image of the first version carries its own paper and shadow
        elif options.transparent_background:   # checkerboard: shows what stays transparent
            cell = 8
            for cy in range(0, size.height(), cell):
                for cx in range(0, size.width(), cell):
                    if (cx // cell + cy // cell) % 2:
                        painter.fillRect(cx, cy, cell, cell, QColor(225, 225, 225))
        else:
            paper = self._scaled(presets.paper_path(options.color, presets.PRESETS[options.preset]["landscape"]), size)
            if paper is not None and not paper.isNull():
                painter.drawImage(0, 0, paper)

        if options.shadow and not original:
            specs = builder.shadow_specs(options.preset, options.color, width, height, options.border,
                                         options.light_angle)
            painter.drawImage(0, 0, self._shadow_layer(size, specs, ratio))

        windows = None if original else builder.windows_mm(options.preset, width, height, options.border)
        for i, (x, y, w, h) in enumerate(frames):
            painter.save()
            if windows is not None:
                painter.setClipPath(_block_path(windows[i], ratio))
            target = QRectF(x * ratio, y * ratio, w * ratio, h * ratio)
            image = self._maps.get(i)
            if image is not None and not image.isNull():
                painter.drawImage(target, image)
            elif not options.transparent_background:
                painter.fillRect(target, QColor(*builder.map_background(options.color, options.border)))
            painter.restore()

        overlay_path = (presets.original_path(options.preset, options.color) if original
                        else presets.background_path(options.preset, options.color, options.border))
        overlay = self._scaled(overlay_path, size)
        if overlay is not None and not overlay.isNull():
            painter.drawImage(0, 0, overlay)

        for spec in builder.label_specs(options.preset, options.color, width, height,
                                        options.title, options.subtitle, options.credits):
            if not spec["text"]:
                continue
            font = QFont()
            font.setBold(spec["bold"])
            font.setItalic(spec["italic"])
            font.setPixelSize(max(4, int(round(spec["size"] * 25.4 / 72.0 * ratio))))
            painter.setFont(font)
            painter.setPen(spec["color"])
            align = Qt.AlignmentFlag.AlignHCenter if spec["align"] == "center" else Qt.AlignmentFlag.AlignLeft
            painter.drawText(QRectF(spec["x"] * ratio, spec["y"] * ratio, spec["w"] * ratio, spec["h"] * ratio),
                             spec["text"], QTextOption(align | Qt.AlignmentFlag.AlignVCenter))
        painter.end()
        self.pixmap = pix
        self.changed.emit()

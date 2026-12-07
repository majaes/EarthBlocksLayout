# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Preview of the layout that will be created: the maps of the blocks (current canvas extent and chosen layers), the
image of the chosen model above them, and the title / subtitle / credits.

The maps are rendered in the background (one job per block) and cached: changing a text or the colour only
repaints."""

from qgis.core import QgsMapRendererParallelJob, QgsMapSettings
from qgis.PyQt.QtCore import QObject, QRectF, QSize, Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QFont, QImage, QImageReader, QPainter, QPixmap, QTextOption

from . import builder, presets

BOX = (330, 215)            # the preview fits in this box, in pixels


class LayoutPreview(QObject):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pixmap = QPixmap()
        self._maps = {}       # block index -> rendered QImage
        self._keys = {}       # block index -> key of the render in `_maps` (or of the job running)
        self._jobs = {}       # block index -> running job
        self._images = {}     # cache of the scaled overlay images
        self._last = None

    # ---- public --------------------------------------------------------------------------------------------------
    def update(self, options, layers_per_block, default_layers, extent, crs):
        """`layers_per_block[i]` is a list of layers or None (= `default_layers`, the visible ones)."""
        self._last = (options, layers_per_block, default_layers, extent, crs)
        width, height = presets.default_page_size(options.preset, options.width_mm)
        ratio = min(BOX[0] / width, BOX[1] / height)
        size = QSize(max(1, int(round(width * ratio))), max(1, int(round(height * ratio))))
        frames = builder.frames_mm(options.preset, width, height, options.margin_mm)
        for i, (x, y, w, h) in enumerate(frames):
            layers = layers_per_block[i] if i < len(layers_per_block) and layers_per_block[i] else default_layers
            fw, fh = max(1, int(round(w * ratio))), max(1, int(round(h * ratio)))
            block_extent = builder.frame_extent(extent, w, h, options.fill_frames)
            key = (options.preset, i, fw, fh, tuple(layer.id() for layer in layers),
                   block_extent.toString(4) if block_extent is not None and not block_extent.isEmpty() else "",
                   crs.authid() if crs is not None else "", options.margin_mm)
            if self._keys.get(i) != key:
                self._keys[i] = key
                self._start_job(i, key, layers, block_extent, crs, QSize(fw, fh))
        for i in [k for k in self._keys if k >= len(frames)]:   # model with fewer blocks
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
        self._cancel(i)
        self._maps.pop(i, None)
        if not layers or extent is None or extent.isEmpty() or crs is None:
            return
        settings = QgsMapSettings()
        settings.setLayers(list(layers))
        settings.setDestinationCrs(crs)
        settings.setExtent(extent)
        settings.setOutputSize(size)
        settings.setBackgroundColor(builder.MAP_BACKGROUND)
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

    def _tinted(self, path, size, hue):
        key = (path, size.width(), size.height(), hue)
        if key not in self._images:
            if len(self._images) > 80:   # dragging the hue slider makes many images
                self._images.clear()
            from . import tint
            image = self._scaled(path, size)
            self._images[key] = tint.tint_image(image, hue) if not image.isNull() else image
        return self._images[key]

    def _compose(self, options, size, ratio, width, height, frames):
        pix = QPixmap(size)
        pix.fill(QColor(255, 255, 255))
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        for i, (x, y, w, h) in enumerate(frames):
            target = QRectF(x * ratio, y * ratio, w * ratio, h * ratio)
            image = self._maps.get(i)
            if image is not None and not image.isNull():
                painter.drawImage(target, image)
            else:
                painter.fillRect(target, builder.MAP_BACKGROUND)

        hue = builder.active_hue(options.preset, options.hue)
        if presets.is_tintable(options.preset):
            if hue is None:
                layers = [self._scaled(presets.shape_image_path(options.preset, "final"), size)]
            else:
                layers = [self._tinted(presets.shape_image_path(options.preset, "fond"), size, hue),
                          self._scaled(presets.shape_image_path(options.preset, "forme"), size)]
        else:
            layers = [self._scaled(presets.overlay_path(options.preset, options.color), size)]
        for overlay in layers:
            if overlay is not None and not overlay.isNull():
                painter.drawImage(0, 0, overlay)

        for spec in builder.label_specs(options.preset, options.color, width, height,
                                        options.title, options.subtitle, options.credits, hue):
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

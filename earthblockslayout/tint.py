# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Recolours the paper of a single-block shape ("fond" image) with a hue slider.

Only the paper changes colour: every pixel is multiplied by the ratio between the wanted paper colour and the original
beige, so the texture, the grain and the shadows (which are darker paper) are kept. The orange glow under the block is
saturated, so it is left out by a saturation mask, and the alpha channel (the opening of the shape) is untouched.
The glass shape is a separate image and is never recoloured."""

import base64

import numpy as np
from qgis.PyQt.QtCore import QBuffer, QByteArray, QIODevice
from qgis.PyQt.QtGui import QColor, QImage

PAPER = np.array([233.0, 223.0, 208.0], dtype=np.float32) / 255.0   # original beige paper
DEFAULT_HUE = 36            # hue of the original paper
SATURATION = 0.30           # saturation of the recoloured paper (the original beige is much paler)
SAT_FROM, SAT_TO = 0.20, 0.38   # pixels more saturated than this are glow, not paper


def paper_color(hue):
    """The paper colour for a hue (0-359), as QColor. Same lightness as the original beige."""
    return QColor.fromHsvF((hue % 360) / 360.0, SATURATION, float(PAPER.max()))


def text_color(hue):
    """Dark colour of the same hue, for the title, subtitle and credits."""
    return QColor.fromHsvF((hue % 360) / 360.0, 0.75, 0.34)


def _to_array(image):
    image = image.convertToFormat(QImage.Format.Format_RGBA8888)
    w, h = image.width(), image.height()
    ptr = image.constBits()
    ptr.setsize(image.sizeInBytes())
    return np.frombuffer(ptr, dtype=np.uint8).reshape(h, image.bytesPerLine() // 4, 4)[:, :w, :].copy()


def _to_image(array):
    h, w = array.shape[:2]
    array = np.ascontiguousarray(array)
    return QImage(array.data, w, h, w * 4, QImage.Format.Format_RGBA8888).copy()


def tint_array(rgba, hue):
    """`rgba`: uint8 array (h, w, 4), straight alpha. Returns the recoloured copy."""
    c = paper_color(hue)
    target = np.array([c.redF(), c.greenF(), c.blueF()], dtype=np.float32)
    ratio = target / PAPER
    rgb = rgba[..., :3].astype(np.float32) / 255.0
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    t = np.clip((sat - SAT_FROM) / (SAT_TO - SAT_FROM), 0.0, 1.0)
    weight = 1.0 - t * t * (3.0 - 2.0 * t)                     # 1 on paper, 0 on the glow
    out = np.clip(rgb * (1.0 + weight[..., None] * (ratio - 1.0)), 0.0, 1.0)
    result = rgba.copy()
    result[..., :3] = np.rint(out * 255.0).astype(np.uint8)
    return result


def tint_image(image, hue):
    """Recoloured copy of a QImage (the "fond" image, at any size)."""
    return _to_image(tint_array(_to_array(image), hue))


def image_to_data_path(image, quality=92):
    """A `base64:` picture path holding the image (WebP), usable by a layout picture item: the recoloured paper is
    stored in the project and needs no file next to it."""
    data = QByteArray()
    buf = QBuffer(data)
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(buf, "WEBP", quality):
        raise RuntimeError("Could not encode the recoloured background")
    buf.close()
    return "base64:" + base64.b64encode(bytes(data)).decode("ascii")

# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Recolours the paper of a model image: white (every model) or blue (the single-block shapes, whose original image
is beige).

Only the paper changes colour; texture, grain and shadows (darker paper) are kept. The orange glow under the blocks is
saturated, so a saturation mask leaves it alone, and the alpha channel (the openings) is untouched. The glass of the
single-block shapes is a separate image that is never recoloured."""

import base64

import numpy as np
from qgis.PyQt.QtCore import QBuffer, QByteArray, QIODevice
from qgis.PyQt.QtGui import QImage

PAPER = np.array([233.0, 223.0, 208.0], dtype=np.float32) / 255.0    # beige paper of the single-block shapes
BLUE = np.array([205.0, 213.0, 232.0], dtype=np.float32) / 255.0     # blue paper of the original models
WHITE_GAIN = 1.10           # the grey of the beige paper is lifted to white
SAT_BLUE = (0.20, 0.38)     # pixels more saturated than this are glow, not paper
SAT_WHITE = (0.32, 0.62)    # white also neutralises the brownish shadows of the original models; the glow stays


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


def _paper_weight(rgb, limits):
    """1 on the paper, 0 on the saturated glow, smooth in between."""
    lo, hi = limits
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    t = np.clip((sat - lo) / (hi - lo), 0.0, 1.0)
    return 1.0 - t * t * (3.0 - 2.0 * t)


def recolor_array(rgba, mode):
    """`rgba`: uint8 array (h, w, 4), straight alpha, beige paper. `mode`: "white" or "bleu". Returns a copy."""
    rgb = rgba[..., :3].astype(np.float32) / 255.0
    weight = _paper_weight(rgb, SAT_WHITE if mode == "white" else SAT_BLUE)[..., None]
    if mode == "white":
        grey = np.minimum(rgb.mean(axis=-1, keepdims=True) * WHITE_GAIN, 1.0)
        out = rgb + weight * (grey - rgb)
    elif mode == "bleu":
        out = rgb * (1.0 + weight * (BLUE / PAPER - 1.0))
    else:
        raise ValueError("Unknown paper colour: %s" % mode)
    result = rgba.copy()
    result[..., :3] = np.rint(np.clip(out, 0.0, 1.0) * 255.0).astype(np.uint8)
    return result


def recolor_image(image, mode):
    """Recoloured copy of a QImage (any size)."""
    return _to_image(recolor_array(_to_array(image), mode))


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

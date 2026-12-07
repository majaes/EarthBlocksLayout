# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Builds the 2 and 3 block images of the circle and rectangle models from the single-block pieces.

Usage (QGIS python, needs numpy, scipy and Pillow):
    python-qgis.bat dev/build_shapes.py <folder of the unzipped pieces> <output folder>
The input folder holds Cercle/, Rectangle_horizontal/ and Rectangle_vertical/ (Fond_*.png, Forme_*_alignee.png).
The output folder gets shape_<key>_<n>_{final,fond,forme}.png (convert them to WebP afterwards) and windows.json.

Principle: the shadow and the orange glow of a block are measured on the single-block "fond" (its colour divided by
the smooth paper colour), scaled with the block, and multiplied onto a clean paper (smooth paper colour x the grain of
the original, mirrored to fill the canvas). Each block is the glass shape ("forme") scaled the same way, so the
shadows and lights are the ones of the single-block models. The hole of each block is cut in the alpha channel."""

import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

# per shape: folder, file stem, canvas, and the arrangements (scale, window centres in canvas pixels)
SHAPES = {
    "circle": dict(folder="Cercle", stem="cercle", variants={
        2: (654 / 782.0, [(763, 622), (1638, 622)]),
        3: (467 / 782.0, [(574, 617), (1212, 617), (1847, 617)]),
    }),
    "rect_h": dict(folder="Rectangle_horizontal", stem="rectangle_horizontal", variants={
        2: (0.53, [(1400, 380), (1400, 890)]),
        3: (0.375, [(1400, 275), (1400, 635), (1400, 995)]),
    }),
    "rect_v": dict(folder="Rectangle_vertical", stem="rectangle_vertical", variants={
        2: (0.873, [(762, 1300), (1638, 1300)]),
        3: (0.68, [(502, 1300), (1200, 1300), (1898, 1300)]),
    }),
}
PAD_BEFORE, PAD_AFTER = 150, 600       # shadow zone around the hole (left/top, right/bottom)


def load(path):
    return np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32) / 255.0


def save(path, array):
    Image.fromarray(np.rint(np.clip(array, 0, 1) * 255).astype(np.uint8), "RGBA").save(path)


def resize(channel, scale, size=None):
    h, w = channel.shape
    new = size or (max(1, int(round(w * scale))), max(1, int(round(h * scale))))
    return np.asarray(Image.fromarray(channel.astype(np.float32), "F").resize(new, Image.LANCZOS), dtype=np.float32)


def mirror_tile(strip, height, width):
    """Fills (height, width) with the strip mirrored alternately (the grain has no visible structure)."""
    sh, sw = strip.shape[:2]
    cols = int(np.ceil(width / sw))
    row = np.concatenate([strip if i % 2 == 0 else strip[:, ::-1] for i in range(cols)], axis=1)[:, :width]
    rows = int(np.ceil(height / sh))
    return np.concatenate([row if i % 2 == 0 else row[::-1] for i in range(rows)], axis=0)[:height]


def blur_norm(values, valid, sigma):
    """Gaussian blur of `values` counting only the `valid` pixels (normalised convolution)."""
    weight = gaussian_filter(valid.astype(np.float32), sigma, mode="nearest")
    out = np.empty_like(values)
    for c in range(values.shape[2]):
        out[..., c] = gaussian_filter(values[..., c] * valid, sigma, mode="nearest") / np.maximum(weight, 1e-30)
    return out, weight


def plane_fit(rgb, mask):
    """Least-squares plane a + b*x + c*y per channel on the `mask` pixels (subsampled), evaluated everywhere."""
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sel = mask[::6, ::6]
    A = np.stack([np.ones(sel.sum()), xx[::6, ::6][sel] / w, yy[::6, ::6][sel] / h], axis=1)
    out = np.empty_like(rgb)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, rgb[::6, ::6, c][sel], rcond=None)
        out[..., c] = coef[0] + coef[1] * xx / w + coef[2] * yy / h
    return out


def analyse(fond):
    """Paper grain and shadow/glow ratio of a single-block fond."""
    h, w = fond.shape[:2]
    alpha = fond[..., 3]
    ys, xs = np.where(alpha < 8 / 255.0)
    x1, y1, x2, y2 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    zone = np.zeros((h, w), bool)
    zone[max(0, y1 - PAD_BEFORE):y2 + PAD_AFTER, max(0, x1 - PAD_BEFORE):x2 + PAD_AFTER] = True
    rgb = fond[..., :3]
    paper = plane_fit(rgb, ~zone)                 # smooth paper colour: a plane fitted on the clean margins
    strip_w = max(0, x1 - PAD_BEFORE)
    if strip_w < 200:
        raise ValueError("no clean strip for the grain")
    grain = rgb[:, :strip_w] / paper[:, :strip_w]
    base = paper * mirror_tile(grain, h, w)
    valid = (alpha >= 250 / 255.0)
    ratio_raw = rgb / paper
    fine, weight = blur_norm(ratio_raw, valid, 1.5)
    coarse, _ = blur_norm(ratio_raw, valid, 6.0)     # shadows are smooth: this removes the grain
    near = np.clip(distance_transform_edt(valid) / 40.0, 0, 1)[..., None]
    ratio = fine * (1 - near) + coarse * near
    ratio[weight < 0.05] = 1.0                       # the hole itself is cut by alpha; its colour is irrelevant
    window = (x1, y1, x2, y2)
    return base, ratio, alpha, window


def crop_box(window, size):
    x1, y1, x2, y2 = window
    w, h = size
    return max(0, x1 - PAD_BEFORE), max(0, y1 - PAD_BEFORE), min(w, x2 + PAD_AFTER), min(h, y2 + PAD_AFTER)


def feather(h, w, ramp):
    ramp = max(1, int(ramp))
    ex = np.minimum(np.arange(w), np.arange(w)[::-1]).astype(np.float32)
    ey = np.minimum(np.arange(h), np.arange(h)[::-1]).astype(np.float32)
    return np.clip(np.minimum(ey[:, None], ex[None, :]) / ramp, 0, 1)


def build_variant(base, ratio, alpha, window, forme, scale, centres):
    h, w = base.shape[:2]
    cx0, cy0 = (window[0] + window[2]) / 2.0, (window[1] + window[3]) / 2.0
    bx1, by1, bx2, by2 = crop_box(window, (w, h))
    unit_ratio = ratio[by1:by2, bx1:bx2]
    unit_alpha = alpha[by1:by2, bx1:bx2]
    r_s = np.stack([resize(unit_ratio[..., c] - 1.0, scale) for c in range(3)], axis=-1)
    a_s = resize(unit_alpha, scale)
    fe = feather(r_s.shape[0], r_s.shape[1], 150 * scale)
    r_s = r_s * fe[..., None] + 1.0

    gal = forme[..., 3]
    gys, gxs = np.where(gal > 0)
    gx1, gy1, gx2, gy2 = max(0, gxs.min() - 4), max(0, gys.min() - 4), min(w, gxs.max() + 5), min(h, gys.max() + 5)
    glass = forme[gy1:gy2, gx1:gx2].copy()
    glass[..., :3] *= glass[..., 3:4]                                  # premultiplied for resizing
    g_s = np.stack([resize(glass[..., c], scale) for c in range(4)], axis=-1)

    rgb = base.copy()
    out_alpha = np.ones((h, w), np.float32)
    glass_layer = np.zeros((h, w, 4), np.float32)
    windows = []
    for (tx, ty) in centres:
        # crop origin so that the scaled hole centre lands on (tx, ty)
        ox = int(round(tx - (cx0 - bx1) * scale))
        oy = int(round(ty - (cy0 - by1) * scale))
        paste(rgb, r_s, ox, oy, mode="mul")
        paste(out_alpha, a_s, ox, oy, mode="min")
        gox = int(round(tx - (cx0 - gx1) * scale))
        goy = int(round(ty - (cy0 - gy1) * scale))
        paste(glass_layer, g_s, gox, goy, mode="add")
        windows.append([int(round(tx - (window[2] - window[0]) * scale / 2)),
                        int(round(ty - (window[3] - window[1]) * scale / 2)),
                        int(round(tx + (window[2] - window[0]) * scale / 2)),
                        int(round(ty + (window[3] - window[1]) * scale / 2))])
    fond = np.dstack([np.clip(rgb, 0, 1), out_alpha])
    forme_out = glass_layer.copy()
    a = np.maximum(forme_out[..., 3:4], 1e-6)
    forme_out[..., :3] = np.where(forme_out[..., 3:4] > 0, forme_out[..., :3] / a, 0)
    return fond, np.clip(forme_out, 0, 1), windows


def paste(target, patch, ox, oy, mode):
    h, w = target.shape[:2]
    ph, pw = patch.shape[:2]
    x1, y1, x2, y2 = max(0, ox), max(0, oy), min(w, ox + pw), min(h, oy + ph)
    if x2 <= x1 or y2 <= y1:
        return
    sub = patch[y1 - oy:y2 - oy, x1 - ox:x2 - ox]
    region = target[y1:y2, x1:x2]
    if mode == "mul":
        region *= sub
    elif mode == "min":
        np.minimum(region, sub, out=region)
    else:
        region += sub


def over(top, bottom):
    """`top` over `bottom` (straight alpha RGBA)."""
    at, ab = top[..., 3:4], bottom[..., 3:4]
    a = at + ab * (1 - at)
    rgb = (top[..., :3] * at + bottom[..., :3] * ab * (1 - at)) / np.maximum(a, 1e-6)
    return np.dstack([rgb, a[..., 0]])


def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    windows = {}
    for key, cfg in SHAPES.items():
        fond = load(os.path.join(src, cfg["folder"], "Fond_%s.png" % cfg["stem"]))
        forme = load(os.path.join(src, cfg["folder"], "Forme_%s_alignee.png" % cfg["stem"]))
        zip_final = load(os.path.join(src, cfg["folder"], "Modele_final_%s.png" % cfg["stem"]))
        base, ratio, alpha, window = analyse(fond)
        # check: rebuilding the single block must give back the model of the zip
        cx, cy = (window[0] + window[2]) / 2.0, (window[1] + window[3]) / 2.0
        f1, g1, _ = build_variant(base, ratio, alpha, window, forme, 1.0, [(cx, cy)])
        diff = np.abs(over(g1, f1)[..., :3] - zip_final[..., :3]) * (zip_final[..., 3:4] > 0.99)
        print(key, "single-block check: mean diff %.4f, 99.9%% %.4f" % (diff.mean(), np.percentile(diff, 99.9)))
        for n, (scale, centres) in cfg["variants"].items():
            f, g, wins = build_variant(base, ratio, alpha, window, forme, scale, centres)
            name = "shape_%s_%d" % (key, n)
            save(os.path.join(dst, name + "_fond.png"), f)
            save(os.path.join(dst, name + "_forme.png"), g)
            save(os.path.join(dst, name + "_final.png"), over(g, f))
            windows[name] = wins
            print(name, wins)
    with open(os.path.join(dst, "windows.json"), "w") as fh:
        json.dump(windows, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

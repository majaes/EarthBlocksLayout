# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless tests: run with the Python bundled with QGIS (3.44 and 4.x), see DEVELOPMENT.md."""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from qgis.core import (  # noqa: E402
    QgsApplication, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture, QgsProject, QgsRectangle,
)

from earthblockslayout import builder, presets  # noqa: E402

_app = QgsApplication([], False)
_app.initQgis()


class BuilderTest(unittest.TestCase):
    def test_every_image_exists(self):
        for key, _label in presets.PRESET_LABELS:
            for color, _ in presets.COLORS:
                for _id, path, _recolor in presets.overlay_layers(key, color):
                    self.assertTrue(os.path.isfile(path), (key, color, path))

    def test_models_and_images(self):
        self.assertEqual(sorted(k for k, _ in presets.PRESET_LABELS), sorted(presets.PRESETS))
        shapes = ["shape_%s%s" % (k, n) for k, counts in (("circle", "1234"), ("rect_h", "1234"), ("rect_v", "123"))
                  for n in ("" if c == "1" else "_" + c for c in counts)]
        self.assertEqual(sorted(presets.PRESETS), sorted(["1_bloc", "2_blocs", "3_blocs", "3_blocs_portrait", "4_blocs"] + shapes))
        self.assertEqual([len(presets.PRESETS[k]["blocks"]) for k in shapes], [1, 2, 3, 4, 1, 2, 3, 4, 1, 2, 3])
        self.assertEqual([c for c, _ in presets.COLORS], ["white", "beige", "bleu"])   # white is the default
        expected = ["orig_%s_%s.webp" % (k, c) for k in presets.PRESETS if not presets.PRESETS[k].get("own_images")
                    for c in ("beige", "bleu")]
        expected += ["%s_%s.webp" % (k, c) for k in shapes for c, _ in presets.COLORS]
        self.assertEqual(sorted(os.listdir(presets.BACKGROUND_DIR)), sorted(expected))

    def test_original_models_are_untouched(self):
        """The first shapes keep the frames of the first version."""
        self.assertEqual(presets.PRESETS["1_bloc"]["blocks"], [(0.3305, 0.1660, 0.6527, 0.7650)])
        self.assertEqual(presets.PRESETS["4_blocs"]["blocks"][0], (0.2763, 0.1090, 0.4882, 0.4870))
        self.assertEqual(presets.PRESETS["3_blocs_portrait"]["blocks"][2], (0.3502, 0.6734, 0.6500, 0.9109))

    def test_layouts_have_expected_items(self):
        for key, _label in presets.PRESET_LABELS:
            for color, _ in presets.COLORS:
                project = QgsProject()
                opts = builder.BuildOptions(preset=key, color=color, name="T", title="a", subtitle="b", credits="c",
                                            extent=QgsRectangle(0, 0, 10, 10), crs=project.crs())
                layout = builder.build_layout(opts, project)
                items = list(layout.items())
                self.assertEqual(len([i for i in items if isinstance(i, QgsLayoutItemMap)]),
                                 len(presets.PRESETS[key]["blocks"]), key)
                pics = {i.id(): i for i in items if isinstance(i, QgsLayoutItemPicture)}
                self.assertEqual(len(pics), len(presets.overlay_layers(key, color)), (key, color))
                blocks = len(presets.PRESETS[key]["blocks"])
                self.assertEqual(len([i for i in items if isinstance(i, QgsLayoutItemLabel)]),
                                 3 + (blocks if blocks > 1 else 0), key)   # a description label per block
                self.assertIs(project.layoutManager().layoutByName("T"), layout)
                for item_id, path, recolor in presets.overlay_layers(key, color):
                    picture_path = pics[item_id].picturePath()
                    if recolor is None:
                        self.assertEqual(os.path.normpath(picture_path), os.path.normpath(path))
                    else:   # recoloured paper is stored inside the layout
                        self.assertTrue(picture_path.startswith("base64:"), (key, color))

    def test_each_model_has_its_own_image_per_colour(self):
        for key in presets.PRESETS:
            for color, _ in presets.COLORS:
                layers = presets.overlay_layers(key, color)
                self.assertEqual(len(layers), 1)
                if presets.PRESETS[key].get("own_images"):
                    self.assertTrue(layers[0][1].endswith("%s_%s.webp" % (key, color)))
                    self.assertIsNone(layers[0][2])
                else:   # original models: beige and blue are files, white is the whitened beige
                    self.assertEqual(layers[0][2], "white" if color == "white" else None)

    def test_windows_are_inside_the_image(self):
        from qgis.PyQt.QtGui import QImage
        for key, cfg in presets.PRESETS.items():
            if not cfg.get("own_images"):
                continue
            image = QImage(presets.shape_image_path(key, "white"))
            self.assertEqual((image.width(), image.height()), cfg["aspect"], key)
            for (x1, y1, x2, y2) in cfg["blocks"]:
                self.assertTrue(0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1, key)
                # the centre of every opening is translucent glass, not paper
                self.assertLess(image.pixelColor(int((x1 + x2) / 2 * image.width()),
                                                 int((y1 + y2) / 2 * image.height())).alpha(), 250, key)

    def test_whitening_keeps_opening_and_glow(self):
        from qgis.PyQt.QtGui import QImage
        from earthblockslayout import tint
        src = QImage(presets.overlay_path("1_bloc", "beige")).convertToFormat(QImage.Format.Format_RGBA8888)
        white = tint.recolor_image(src, "white")
        p = white.pixelColor(5, 5)
        self.assertGreater(min(p.red(), p.green(), p.blue()), 235)           # paper turned white
        self.assertLess(max(p.red(), p.green(), p.blue()) - min(p.red(), p.green(), p.blue()), 8)
        self.assertEqual(src.pixelColor(5, 5).alpha(), p.alpha())
        with self.assertRaises(ValueError):
            tint.recolor_image(src, "bleu")

    def test_block_descriptions_position(self):
        """Above each block; for the 4 block models on the left of the left column / on the right of the right one."""
        for key in presets.PRESETS:
            count = len(presets.PRESETS[key]["blocks"])
            width, height = presets.default_page_size(key)
            frames = builder.frames_mm(key, width, height)
            specs = builder.label_specs(key, "white", width, height, "t", "s", "c", ["a", "b", "c", "d"][:count])
            descriptions = [sp for sp in specs if sp.get("id", "").startswith("Description")]
            self.assertEqual(len(descriptions), count if count > 1 else 0, key)
            title_bottom = max(sp["y"] + sp["h"] for sp in specs[:2])
            for (fx, fy, fw, fh), sp in zip(frames, descriptions):
                if count == 4:
                    self.assertEqual(sp["align"], "right" if fx + fw / 2 < width / 2 else "left", key)
                    if sp["align"] == "right":
                        self.assertLessEqual(sp["x"] + sp["w"], fx, key)
                    else:
                        self.assertGreaterEqual(sp["x"], fx + fw, key)
                        self.assertLessEqual(sp["x"] + sp["w"], width, key)
                    self.assertGreaterEqual(sp["x"], 0, key)
                else:
                    self.assertLessEqual(sp["y"] + sp["h"], fy, key)             # above the block
                    self.assertAlmostEqual(sp["x"], fx)
                    self.assertAlmostEqual(sp["w"], fw)
            if count in (2, 3):                                                   # the title stays above them
                self.assertLessEqual(title_bottom, min(sp["y"] for sp in descriptions) + 1e-6, key)

    def test_page_size(self):
        self.assertEqual(presets.default_page_size("shape_circle"), (420.0, 236.25))
        self.assertEqual(presets.default_page_size("shape_rect_v"), (240.0, 280.0))
        self.assertEqual(presets.default_page_size("2_blocs"), (420.0, 236.25))
        self.assertEqual(presets.default_page_size("3_blocs_portrait"), (240.0, 300.0))

    def test_unknown_values(self):
        with self.assertRaises(ValueError):
            builder.build_layout(builder.BuildOptions(preset="nope"), QgsProject())
        with self.assertRaises(ValueError):
            builder.build_layout(builder.BuildOptions(preset="2_blocs", color="sauge"), QgsProject())
        self.assertEqual(builder.BuildOptions().color, "white")


if __name__ == "__main__":
    unittest.main()

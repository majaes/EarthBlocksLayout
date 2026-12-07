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
        shapes = ["shape_%s%s" % (k, n) for k in ("circle", "rect_h", "rect_v") for n in ("", "_2", "_3")]
        self.assertEqual(sorted(presets.PRESETS), sorted(["1_bloc", "2_blocs", "3_blocs", "3_blocs_portrait", "4_blocs"] + shapes))
        self.assertEqual([len(presets.PRESETS[k]["blocks"]) for k in shapes], [1, 2, 3] * 3)
        self.assertEqual([c for c, _ in presets.COLORS], ["white", "beige", "bleu"])   # white is the default
        expected = ["orig_%s_%s.webp" % (k, c) for k in presets.PRESETS if not presets.is_tintable(k)
                    for c in ("beige", "bleu")]
        expected += ["shape_%s%s_%s.webp" % (k, n, p) for k in ("circle", "rect_h", "rect_v") for n in ("", "_2", "_3")
                     for p in ("final", "fond", "forme")]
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
                self.assertEqual(len([i for i in items if isinstance(i, QgsLayoutItemLabel)]), 3)
                self.assertIs(project.layoutManager().layoutByName("T"), layout)
                for item_id, path, recolor in presets.overlay_layers(key, color):
                    picture_path = pics[item_id].picturePath()
                    if recolor is None:
                        self.assertEqual(os.path.normpath(picture_path), os.path.normpath(path))
                    else:   # recoloured paper is stored inside the layout
                        self.assertTrue(picture_path.startswith("base64:"), (key, color))

    def test_beige_shapes_use_the_final_model_as_it_is(self):
        for key in presets.PRESETS:
            if not presets.is_tintable(key):
                continue
            layers = presets.overlay_layers(key, "beige")
            self.assertEqual(len(layers), 1)
            self.assertTrue(layers[0][1].endswith("shape_%s_final.webp" % presets.PRESETS[key]["image_key"]))
            self.assertEqual([l[2] for l in presets.overlay_layers(key, "white")], ["white", None])   # paper + glass

    def test_recolouring_keeps_opening_and_glow(self):
        from qgis.PyQt.QtGui import QImage
        from earthblockslayout import tint
        src = QImage(presets.shape_image_path("shape_circle", "fond")).convertToFormat(QImage.Format.Format_RGBA8888)
        white = tint.recolor_image(src, "white")
        blue = tint.recolor_image(src, "bleu")
        p = white.pixelColor(5, 5)
        self.assertGreater(min(p.red(), p.green(), p.blue()), 235)           # paper turned white
        self.assertLess(max(p.red(), p.green(), p.blue()) - min(p.red(), p.green(), p.blue()), 8)
        self.assertGreater(blue.pixelColor(5, 5).blue(), blue.pixelColor(5, 5).red())
        self.assertEqual(white.pixelColor(1200, 600).alpha(), 0)             # opening stays transparent
        self.assertEqual(src.pixelColor(5, 5).alpha(), white.pixelColor(5, 5).alpha())

    def test_layouts_made_by_the_plugin_are_recognised(self):
        project = QgsProject()
        builder.build_layout(builder.BuildOptions(name="A"), project)
        self.assertEqual([l.name() for l in builder.plugin_layouts(project)], ["A"])
        self.assertEqual(builder.unique_name("A", project), "A 2")
        self.assertEqual(builder.unique_name("Free", project), "Free")
        builder.build_layout(builder.BuildOptions(name="A 2"), project)
        self.assertEqual(builder.unique_name("A", project), "A 3")
        builder.build_layout(builder.BuildOptions(name="A", title="again"), project)   # same name: replaced
        self.assertEqual(len(project.layoutManager().layouts()), 2)

    def test_frame_extent_fills_the_frame(self):
        ext = QgsRectangle(0, 0, 8, 6)                      # canvas 4:3
        wide = builder.frame_extent(ext, 200, 50)           # 4:1 -> keep the width, crop the height
        self.assertAlmostEqual(wide.width(), 8)
        self.assertAlmostEqual(wide.height(), 2)
        tall = builder.frame_extent(ext, 50, 100)           # 1:2 -> keep the height, crop the width
        self.assertAlmostEqual(tall.height(), 6)
        self.assertAlmostEqual(tall.width(), 3)
        self.assertIs(builder.frame_extent(ext, 200, 50, fill=False), ext)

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

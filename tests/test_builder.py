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
            if presets.is_tintable(key):
                for part in ("final", "fond", "forme"):
                    self.assertTrue(os.path.isfile(presets.shape_image_path(key, part)), (key, part))
                continue
            for color, _ in presets.COLORS:
                self.assertTrue(os.path.isfile(presets.overlay_path(key, color)), (key, color))

    def test_models_and_images(self):
        self.assertEqual(sorted(k for k, _ in presets.PRESET_LABELS), sorted(presets.PRESETS))
        self.assertEqual(list(presets.PRESETS), ["1_bloc", "2_blocs", "3_blocs", "3_blocs_portrait", "4_blocs",
                                                 "shape_square", "shape_circle", "shape_rect_h", "shape_rect_v"])
        self.assertEqual([c for c, _ in presets.COLORS], ["beige", "bleu"])
        expected = ["orig_%s_%s.webp" % (k, c) for k in presets.PRESETS if not presets.is_tintable(k)
                    for c, _ in presets.COLORS]
        expected += ["shape_%s_%s.webp" % (k, p) for k in ("square", "circle", "rect_h", "rect_v")
                     for p in ("final", "fond", "forme")]
        self.assertEqual(sorted(os.listdir(presets.BACKGROUND_DIR)), sorted(expected))

    def test_original_models_are_untouched(self):
        """The first shapes keep the frames of the first version."""
        self.assertEqual(presets.PRESETS["1_bloc"]["blocks"], [(0.3305, 0.1660, 0.6527, 0.7650)])
        self.assertEqual(presets.PRESETS["4_blocs"]["blocks"][0], (0.2763, 0.1090, 0.4882, 0.4870))
        self.assertEqual(presets.PRESETS["3_blocs_portrait"]["blocks"][2], (0.3502, 0.6734, 0.6500, 0.9109))

    def test_layouts_have_expected_items(self):
        for key, _label in presets.PRESET_LABELS:
            if presets.is_tintable(key):
                continue
            project = QgsProject()
            opts = builder.BuildOptions(preset=key, color="bleu", name="T", title="a", subtitle="b", credits="c",
                                        extent=QgsRectangle(0, 0, 10, 10), crs=project.crs())
            layout = builder.build_layout(opts, project)
            items = list(layout.items())
            self.assertEqual(len([i for i in items if isinstance(i, QgsLayoutItemMap)]), len(presets.PRESETS[key]["blocks"]), key)
            pics = [i for i in items if isinstance(i, QgsLayoutItemPicture)]
            self.assertEqual(len(pics), 1)
            self.assertEqual(len([i for i in items if isinstance(i, QgsLayoutItemLabel)]), 3)
            self.assertIs(project.layoutManager().layoutByName("T"), layout)
            self.assertTrue(pics[0].picturePath().endswith("orig_%s_bleu.webp" % key), pics[0].picturePath())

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

    def test_shapes_default_to_the_final_model(self):
        for key in ("shape_square", "shape_circle", "shape_rect_h", "shape_rect_v"):
            project = QgsProject()
            layout = builder.build_layout(builder.BuildOptions(preset=key, name="S", extent=QgsRectangle(0, 0, 10, 10),
                                                               crs=project.crs()), project)
            pics = [i for i in layout.items() if isinstance(i, QgsLayoutItemPicture)]
            self.assertEqual(len(pics), 1)
            self.assertTrue(pics[0].picturePath().endswith("shape_%s_final.webp" % presets.PRESETS[key]["image_key"]))
            self.assertEqual(len([i for i in layout.items() if isinstance(i, QgsLayoutItemMap)]), 1)

    def test_hue_recolours_only_the_paper(self):
        from qgis.PyQt.QtGui import QImage
        from earthblockslayout import tint
        project = QgsProject()
        opts = builder.BuildOptions(preset="shape_circle", name="H", hue=210, extent=QgsRectangle(0, 0, 10, 10),
                                    crs=project.crs())
        layout = builder.build_layout(opts, project)
        pics = {i.id(): i for i in layout.items() if isinstance(i, QgsLayoutItemPicture)}
        self.assertEqual(sorted(pics), ["Earth Blocks background", "Earth Blocks shape"])
        self.assertTrue(pics["Earth Blocks background"].picturePath().startswith("base64:"))
        self.assertTrue(pics["Earth Blocks shape"].picturePath().endswith("shape_circle_forme.webp"))
        # the paper is bluer, the alpha (opening) and the orange glow are kept
        src = QImage(presets.shape_image_path("shape_circle", "fond")).convertToFormat(QImage.Format.Format_RGBA8888)
        out = tint.tint_image(src, 210)
        self.assertEqual(out.pixelColor(5, 5).alpha(), src.pixelColor(5, 5).alpha())
        self.assertGreater(out.pixelColor(5, 5).blue(), out.pixelColor(5, 5).red())
        self.assertEqual(out.pixelColor(1200, 600).alpha(), 0)       # opening stays transparent
        self.assertIsNone(builder.active_hue("2_blocs", 210))         # original models are not recoloured
        self.assertEqual(tint.tint_image(src, tint.DEFAULT_HUE).pixelColor(5, 5).hue() // 10, 3)

    def test_page_size(self):
        self.assertEqual(presets.default_page_size("shape_square"), (420.0, 236.25))
        self.assertEqual(presets.default_page_size("shape_rect_v"), (240.0, 280.0))
        self.assertEqual(presets.default_page_size("2_blocs"), (420.0, 236.25))
        self.assertEqual(presets.default_page_size("3_blocs_portrait"), (240.0, 300.0))

    def test_unknown_values(self):
        with self.assertRaises(ValueError):
            builder.build_layout(builder.BuildOptions(preset="nope"), QgsProject())
        with self.assertRaises(ValueError):
            builder.build_layout(builder.BuildOptions(preset="2_blocs", color="sauge"), QgsProject())


if __name__ == "__main__":
    unittest.main()

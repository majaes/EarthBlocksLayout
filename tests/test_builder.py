# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless tests: run with the Python bundled with QGIS (3.44 and 4.x), see DEVELOPMENT.md."""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from qgis.core import (  # noqa: E402
    QgsApplication, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture, QgsLayoutItemShape, QgsProject,
    QgsRectangle,
)

from earthblockslayout import builder, presets  # noqa: E402

_app = QgsApplication([], False)
_app.initQgis()


class BuilderTest(unittest.TestCase):
    def test_every_background_exists(self):
        for key, _label in presets.PRESET_LABELS:
            for color, _ in presets.COLORS:
                for border in ("translucent", "solid"):
                    self.assertTrue(os.path.isfile(presets.background_path(key, color, border)), (key, color, border))
                if presets.has_original(key, color):
                    self.assertTrue(os.path.isfile(presets.original_path(key, color)), (key, color, "original"))
        for color, _ in presets.COLORS:
            for landscape in (True, False):
                self.assertTrue(os.path.isfile(presets.paper_path(color, landscape)), (color, landscape))

    def test_labels_cover_every_preset(self):
        self.assertEqual(sorted(k for k, _ in presets.PRESET_LABELS), sorted(presets.PRESETS))

    def test_shapes_and_square_frames(self):
        for key, cfg in presets.PRESETS.items():
            width, height = presets.default_page_size(key)
            shapes = presets.block_shapes(key)
            self.assertEqual(len(shapes), len(cfg["blocks"]), key)
            for shape, (x1, y1, x2, y2) in zip(shapes, cfg["blocks"]):
                ratio = (x2 - x1) * width / ((y2 - y1) * height)
                if shape in ("square", "circle"):
                    self.assertAlmostEqual(ratio, 1.0, delta=0.05, msg=key)
                elif key.startswith("rect_") and key.endswith("v"):
                    self.assertLess(ratio, 0.8, key)       # vertical rectangles
                else:
                    self.assertGreater(ratio, 1.2, key)    # horizontal rectangles (also in the mixed presets)

    def test_layouts_have_expected_items(self):
        for key, _label in presets.PRESET_LABELS:
            project = QgsProject()
            opts = builder.BuildOptions(preset=key, color="bleu", name="T", title="a", subtitle="b", credits="c",
                                        extent=QgsRectangle(0, 0, 10, 10), crs=project.crs())
            layout = builder.build_layout(opts, project)
            maps = [i for i in layout.items() if isinstance(i, QgsLayoutItemMap)]
            pics = [i for i in layout.items() if isinstance(i, QgsLayoutItemPicture)]
            labels = [i for i in layout.items() if isinstance(i, QgsLayoutItemLabel)]
            self.assertEqual(len(maps), len(presets.PRESETS[key]["blocks"]), key)
            self.assertEqual(len(pics), 2)          # paper and overlay
            self.assertEqual(len(labels), 3)
            self.assertIs(project.layoutManager().layoutByName("T"), layout)

    def test_transparent_background(self):
        project = QgsProject()
        opts = builder.BuildOptions(preset="mix_2rect_2cercles", color="sauge", name="N",
                                    extent=QgsRectangle(0, 0, 10, 10), crs=project.crs(),
                                    transparent_background=True)
        layout = builder.build_layout(opts, project)
        maps = [i for i in layout.items() if isinstance(i, QgsLayoutItemMap)]
        shapes = [i for i in layout.items() if isinstance(i, QgsLayoutItemShape)]
        pic = [i for i in layout.items() if isinstance(i, QgsLayoutItemPicture)][0]
        windows = [s for s in shapes if s.id().endswith("window")]
        self.assertEqual(len(windows), 4)
        self.assertTrue(all(m.itemClippingSettings().enabled() for m in maps))
        self.assertTrue(pic.picturePath().endswith("_translucent.webp"))
        pics = [i for i in layout.items() if isinstance(i, QgsLayoutItemPicture)]
        self.assertEqual(len(pics), 1)                       # no paper when the background is removed

    def test_border_types_change_the_window(self):
        solid = builder.windows_mm("2_blocs", 420, 236.25, "solid")[0]
        translucent = builder.windows_mm("2_blocs", 420, 236.25, "translucent")[0]
        self.assertGreater(translucent[2], solid[2])          # no ring: the window is the whole frame
        project = QgsProject()
        layout = builder.build_layout(builder.BuildOptions(
            preset="cercle_2", border="solid", name="B"), project)
        pic = [i for i in layout.items() if isinstance(i, QgsLayoutItemPicture) and i.id() != "Paper"][0]
        self.assertTrue(pic.picturePath().endswith("_solid.webp"))

    def test_shadows_follow_the_light(self):
        project = QgsProject()
        for angle, sign in ((315, (1, 1)), (45, (-1, 1)), (135, (-1, -1)), (225, (1, -1))):
            specs = builder.shadow_specs("1_bloc", "beige", 420, 236.25, "solid", angle)
            base = builder.outlines_mm("1_bloc", 420, 236.25, "solid")[0]
            main = specs[0]
            foot_y = base[1] + builder.THICKNESS_SOLID * 420            # base footprint, lower than the top face
            self.assertGreater((main["x"] + main["w"] / 2 - (base[0] + base[2] / 2)) * sign[0], 0, angle)
            self.assertGreater((main["y"] + main["h"] / 2 - (foot_y + base[3] / 2)) * sign[1], 0, angle)
        ambient = [s for s in builder.shadow_specs("1_bloc", "beige", 420, 236.25, "solid", 315) if 3.5 < s["blur"] < 5.0][0]
        self.assertGreater(ambient["w"], builder.outlines_mm("1_bloc", 420, 236.25, "solid")[0][2])   # all around the base
        with_shadow = builder.build_layout(builder.BuildOptions(name="S1"), project)
        without = builder.build_layout(builder.BuildOptions(name="S2", shadow=False), project)
        count = lambda lay: len([i for i in lay.items() if isinstance(i, QgsLayoutItemShape) and i.id().startswith("Shadow")])  # noqa: E731
        self.assertGreater(count(with_shadow), 0)
        self.assertEqual(count(without), 0)

    def test_layouts_made_by_the_plugin_are_recognised(self):
        project = QgsProject()
        builder.build_layout(builder.BuildOptions(name="A"), project)
        self.assertEqual([l.name() for l in builder.plugin_layouts(project)], ["A"])
        self.assertEqual(builder.unique_name("A", project), "A 2")
        self.assertEqual(builder.unique_name("Free", project), "Free")
        builder.build_layout(builder.BuildOptions(name="A 2"), project)
        self.assertEqual(builder.unique_name("A", project), "A 3")
        # overwriting: same name -> one layout only
        builder.build_layout(builder.BuildOptions(name="A", title="again"), project)
        self.assertEqual(len(project.layoutManager().layouts()), 2)

    def test_frame_extent_fills_the_frame(self):
        ext = QgsRectangle(0, 0, 8, 6)                      # canvas 4:3
        wide = builder.frame_extent(ext, 200, 50)           # 4:1 -> keep the width, crop the height
        self.assertAlmostEqual(wide.width(), 8)
        self.assertAlmostEqual(wide.height(), 2)
        tall = builder.frame_extent(ext, 50, 100)           # 1:2 -> keep the height, crop the width
        self.assertAlmostEqual(tall.height(), 6)
        self.assertAlmostEqual(tall.width(), 3)
        self.assertAlmostEqual(tall.center().x(), 4)
        self.assertIs(builder.frame_extent(ext, 200, 50, fill=False), ext)

    def test_original_border_restores_the_first_shapes(self):
        project = QgsProject()
        for key in presets.ORIGINAL_PRESETS:
            for color in presets.ORIGINAL_COLORS:
                layout = builder.build_layout(builder.BuildOptions(preset=key, color=color, border="original", name="o",
                                                                   extent=QgsRectangle(0, 0, 10, 10), crs=project.crs()),
                                              project)
                items = [i for i in layout.items()]
                self.assertEqual(len([i for i in items if isinstance(i, QgsLayoutItemMap)]), len(presets.PRESETS[key]["blocks"]))
                self.assertEqual(len([i for i in items if isinstance(i, QgsLayoutItemShape)]), 0)     # no shadow, no clip
                pics = [i for i in items if isinstance(i, QgsLayoutItemPicture)]
                self.assertEqual(len(pics), 1)                                                         # the image only
                self.assertTrue(pics[0].picturePath().endswith("orig_%s_%s.webp" % (key, color)))
        # frames of the first version for the four-block preset
        self.assertEqual(presets.blocks_for("4_blocs", "original")[0], (0.2763, 0.1090, 0.4882, 0.4870))
        with self.assertRaises(ValueError):
            builder.build_layout(builder.BuildOptions(preset="cercle_1", border="original"), project)

    def test_page_size(self):
        self.assertEqual(presets.default_page_size("2_blocs"), (420.0, 236.25))
        self.assertEqual(presets.default_page_size("3_blocs_portrait"), (240.0, 300.0))

    def test_unknown_preset(self):
        with self.assertRaises(ValueError):
            builder.build_layout(builder.BuildOptions(preset="nope"), QgsProject())


if __name__ == "__main__":
    unittest.main()

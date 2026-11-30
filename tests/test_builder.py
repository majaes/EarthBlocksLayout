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
    def test_every_background_exists(self):
        for key, _label in presets.PRESET_LABELS:
            for color, _ in presets.COLORS:
                self.assertTrue(os.path.isfile(presets.background_path(key, color)), (key, color))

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
            self.assertEqual(len(pics), 1)
            self.assertEqual(len(labels), 3)
            self.assertIs(project.layoutManager().layoutByName("T"), layout)

    def test_page_size(self):
        self.assertEqual(presets.default_page_size("2_blocs"), (420.0, 236.25))
        self.assertEqual(presets.default_page_size("3_blocs_portrait"), (240.0, 300.0))

    def test_unknown_preset(self):
        with self.assertRaises(ValueError):
            builder.build_layout(builder.BuildOptions(preset="nope"), QgsProject())


if __name__ == "__main__":
    unittest.main()

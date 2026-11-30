# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Builds the installable plugin archive: dist/earthblockslayout-<version>.zip (version read from metadata.txt).

Usage (any Python 3):  python dev/build_zip.py
The archive holds a single top-level `earthblockslayout/` folder (what QGIS expects), without caches."""

import configparser
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "earthblockslayout"
PLUGIN = os.path.join(ROOT, NAME)
DIST = os.path.join(ROOT, "dist")


def version():
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(os.path.join(PLUGIN, "metadata.txt"), encoding="utf8")
    return cfg["general"]["version"].strip()


def main():
    os.makedirs(DIST, exist_ok=True)
    target = os.path.join(DIST, "%s-%s.zip" % (NAME, version()))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        # plugins.qgis.org wants the licence inside the package
        z.write(os.path.join(ROOT, "LICENSE"), "%s/LICENSE" % NAME)
        for folder, dirs, files in os.walk(PLUGIN):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in sorted(files):
                if name.endswith((".pyc", ".pyo")):
                    continue
                full = os.path.join(folder, name)
                z.write(full, os.path.join(NAME, os.path.relpath(full, PLUGIN)).replace(os.sep, "/"))
    print("Built", target, "(%.1f MB)" % (os.path.getsize(target) / 1048576.0))
    return target


if __name__ == "__main__":
    main()

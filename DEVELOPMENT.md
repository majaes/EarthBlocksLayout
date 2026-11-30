# Development

Pure-Python QGIS plugin, no compiled code.

## Layout

```
earthblockslayout/    the plugin (what gets installed)
  __init__.py         classFactory
  plugin.py           menu entry + toolbar button
  dialog.py           settings tab and About tab (version, optional update repository)
  builder.py          builds the print layout (maps, overlay, labels)
  presets.py          block geometry of each preset, background image paths, page sizes
  updates.py          optional anbmng.com plugin repository registration (QgsSettings only)
  i18n.py             English/French strings
  log.py              QGIS message log helper
  backgrounds/        overlay images (WebP with alpha, ~9 MB total)
  metadata.txt        plugin metadata (QGIS plugin repository)
tests/                headless tests (builder, presets)
dev/build_zip.py      builds dist/earthblockslayout-<version>.zip
dev/release_notes.py  prints the CHANGELOG section of the current version
install.ps1           copies the plugin into the QGIS 3 / QGIS 4 profiles (Windows)
.github/workflows/    release workflow (tag v<version> -> GitHub release with the zip)
```

## Design notes

- Overlay above the maps: opaque except inside the blocks. Frames in `presets.py` are slightly larger than the
  transparent openings; the overlay clips the rounded corners.
- Overlays are lossy WebP (quality 95, full alpha); the original PNGs were 45 MB, over the 25 MB limit of
  plugins.qgis.org, and a 256-colour PNG showed visible banding in the glass sides.
- **Qt5 / Qt6**: only `qgis.PyQt` imports, scoped enums (`Qt.AlignmentFlag.AlignHCenter`), `QAction` imported from
  `QtGui` when available, `exec()` instead of `exec_()`.
- **i18n**: UI strings are English; `i18n.FR` maps them to French, chosen from the QGIS locale.

## Tests

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
& "C:\Program Files\QGIS 4.0.1\bin\python-qgis.bat" -m unittest discover -s tests -v
& "C:\Program Files\QGIS 3.44.15\bin\python-qgis-ltr.bat" -m unittest discover -s tests -v
```

Before a release also check the dialog by hand on QGIS 3.44 (Qt5) and QGIS 4 (Qt6).

## Release process

1. Bump `version=` and `changelog=` in `earthblockslayout/metadata.txt`; add a `## [x.y.z] - date` section to
   `CHANGELOG.md`.
2. `python dev/build_zip.py` (check the size stays under 25 MB).
3. Commit (`Release x.y.z`), tag `vx.y.z`, push the commit and the tag: the workflow publishes the GitHub release.
4. Upload the zip on <https://plugins.qgis.org/plugins/add/> (OSGeo account) and on the anbmng.com admin.
5. Keep `experimental=True` until the plugin has been tested by more users.

## Conventions

- Short imperative commit summary, details in the body. No co-author trailers.
- New UI strings are written in English and added to `i18n.FR`.
- License: GPL v3 or later; keep the `SPDX-License-Identifier` header in every source file.

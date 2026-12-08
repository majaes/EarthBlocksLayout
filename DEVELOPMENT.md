# Development

Pure-Python QGIS plugin, no compiled code.

## Layout

```
earthblockslayout/    the plugin (what gets installed)
  __init__.py         classFactory
  plugin.py           toolbar button + Plugins-menu entry, docked panel (QgsDockWidget)
  dialog.py           the panel: Settings / Log / About tabs, preview, layers per block
  builder.py          builds the print layout (maps, image above them, labels)
  presets.py          the five models: frames of the blocks, image paths, page sizes
  updates.py          optional anbmng.com plugin repository registration (QgsSettings only)
  about.py            About tab content (HTML, EN/FR)
  i18n.py             English/French strings, EN/FR switch and listeners
  log.py              QGIS message log (Log Messages panel)
  tint.py             whitens the paper of the original models (numpy)
  backgrounds/        full-page WebP images with alpha: orig_<model>_<beige|bleu>.webp (original square models) and
                      shape_<shape>[_n]_<white|beige|bleu>.webp (round and rectangular models, 33 files)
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
- The paper of the original models is whitened on the fly (`tint.py`) and stored inside the layout (`base64:` path).
- Overlays are lossy WebP (quality 86, full alpha); the original PNGs were 45 MB, over the 25 MB limit of
  plugins.qgis.org, and a 256-colour PNG showed visible banding in the glass sides.
- **Qt5 / Qt6**: only `qgis.PyQt` imports, scoped enums (`Qt.AlignmentFlag.AlignHCenter`), `QAction` imported from
  `QtGui` when available, `exec()` instead of `exec_()`.
- **i18n**: UI strings are English; `i18n.FR` maps them to French. The EN/FR buttons of the panel switch live; the first run follows the QGIS locale. Widgets register their texts with `_t(setter, text)`.
- **Theme**: native QGIS widgets (`QgsCollapsibleGroupBox`, `QgsDoubleSpinBox`) and `QgsApplication.getThemeIcon`, no custom stylesheet.

## Tests

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
& "C:\Program Files\QGIS 4.0.1\bin\python-qgis.bat" -m unittest discover -s tests -v
& "C:\Program Files\QGIS 3.44.15\bin\python-qgis-ltr.bat" -m unittest discover -s tests -v
```

Before a release also check the dialog by hand on QGIS 3.44 (Qt5) and QGIS 4 (Qt6).

## Release process

1. Bump `version=` in `earthblockslayout/metadata.txt` and add a **brief** line for the new version in its `changelog=`,
   in `dev/listing.json` (`releases`, EN and FR) and in `CHANGELOG.md`. Keep `dev/listing.json` (tagline, features,
   FAQ, data safety) up to date: the build embeds it as `anbmng_listing.json`, which anbmng.com reads on upload
   (the build stops if the tagline is over 50 characters or the current version has no release note).
2. `python dev/build_zip.py` (check the size stays under 25 MB).
3. Commit (`Release x.y.z`), tag `vx.y.z`, push the commit and the tag: the workflow publishes the GitHub release.
4. Upload the zip on <https://plugins.qgis.org/plugins/add/> (OSGeo account) and on the anbmng.com admin.
5. `experimental=False` since 0.9.1 (the plugin shows in QGIS without ticking "Show experimental plugins").

## Conventions

- Short imperative commit summary, details in the body. No co-author trailers.
- New UI strings are written in English and added to `i18n.FR`.
- License: GPL v3 or later; keep the `SPDX-License-Identifier` header in every source file.

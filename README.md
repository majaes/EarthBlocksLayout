# Earth Blocks Layout

QGIS plugin that builds **"Earth Blocks" print layouts**: your maps appear inside rounded, glass-like blocks lying on
a textured sheet of paper. *(Version française : [README.fr.md](README.fr.md))*

- Presets: 1 block, 2 blocks, 3 blocks, 3 blocks portrait, 4 blocks, in beige or blue.
- Title, subtitle and credits; optional layers per block; maps start on the current canvas extent.
- Each map remains a normal layout map: change extent, scale or layers in the Layout Designer.
- Works with **QGIS 3.44+ (Qt5) and QGIS 4.x (Qt6)**. English and French interface.
- Free software, **GNU GPL v3 or later**.

## How it works

A transparent overlay image (paper, shadows, reflections) is placed **above** the maps. It is opaque everywhere
except inside the blocks, so the maps show through with rounded corners.

## Install

- From the QGIS plugin manager (*Plugins > Manage and Install Plugins*, tick *Show experimental plugins* while the
  plugin is flagged experimental), or
- download `earthblockslayout-<version>.zip` from the [Releases](https://github.com/majaes/EarthBlocksLayout/releases)
  page and use *Install from ZIP*.

Optional updates through the author's repository: in the plugin's **About** tab, tick *Report new versions in QGIS*.
This adds the `ANB MNG` repository (`https://anbmng.com/plugins.xml`) to the plugin manager; the plugin itself sends
no request.

## Use

1. Open your project (DEM, hillshade, palette...) and frame the view in the main canvas.
2. Click the Earth Blocks Layout toolbar button (or *Plugins > Earth Blocks Layout*): a panel docks on the right (Settings, Log, About tabs).
3. Choose the preset and colour, type the texts, optionally pick the layers of each block, then *Create layout*.
4. In the Layout Designer, select a block and adjust its extent / scale / layers in *Item Properties*.

Tip: for the 3D look, put the DEM hillshade above the colour palette with the *Multiply* blend mode, opacity 40-60 %.

## Development

See [DEVELOPMENT.md](DEVELOPMENT.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). Copyright (C) 2026 ANABA MANGA.

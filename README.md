# Earth Blocks Layout

**Build "Earth Blocks" print layouts in QGIS** — your maps inside rounded, glass-like blocks lying on a textured sheet
of paper, in one click, with a live preview of the chosen preset.

![QGIS 3.44+ / 4.x](https://img.shields.io/badge/QGIS-3.44%2B%20%7C%204.x-589632?logo=qgis&logoColor=white)
![License: GPL v3+](https://img.shields.io/badge/license-GPL%20v3%2B-blue)
![Version](https://img.shields.io/badge/version-0.7.0-orange)
![Languages: EN / FR](https://img.shields.io/badge/UI-English%20%7C%20Fran%C3%A7ais-lightgrey)

*[Version française](README.fr.md)*

Earth Blocks Layout creates ready-to-use QGIS print layouts in which your maps appear inside rounded blocks that
look like thick glass tiles resting on paper. A transparent overlay image (paper, shadows, reflections) is placed
**above** the maps: it is opaque everywhere except inside the blocks, so each map shows through with rounded corners.
Every map stays a normal layout map, so extent, scale and layers remain editable in the Layout Designer.

## Screenshots

**Layouts built by the plugin** (synthetic terrain, for illustration):

| 2 blocks, beige | 4 blocks, blue |
|---|---|
| ![2 blocks, beige](docs/images/layout_2_blocs_beige.png) | ![4 blocks, blue](docs/images/layout_4_blocs_bleu.png) |

**The two border types**, available on every shape (translucent glass edge, solid frame):

| Translucent border | Solid border |
|---|---|
| ![Translucent](docs/images/border_translucent.png) | ![Solid](docs/images/border_solid.png) |

**Rectangular, mixed and circular presets**, here with the background removed (blocks only, shown on a blue
background):

| Rectangles + circles | 3 circles |
|---|---|
| ![Mixed](docs/images/layout_mix_nobg.png) | ![Circles](docs/images/layout_cercles_nobg.png) |

The **portrait** preset (3 blocks):

![3 blocks portrait](docs/images/layout_3_blocs_portrait_beige.png)

**The docked panel** (English / French toggle at the top) and the **About** tab:

| Settings | About |
|---|---|
| ![Panel](docs/images/panel_en.png) | ![About tab](docs/images/about_en.png) |

## Features

- **Docked panel** on the right of the QGIS window, opened from the toolbar button or from *Plugins ▸ Earth Blocks
  Layout*. It also opens once right after installation.
- **Three border types**, chosen first: a **translucent** glass edge or a **solid** frame on every shape, and the
  **original** border (the very first shapes: five square presets, beige and blue).
- **Light and shadow**: soft cast shadows on every shape, with a **circular dial** for the direction of the light.
- **18 presets**: square blocks (1, 2, 3, 3 portrait, 4), horizontal or vertical rectangles (1, 2, 4), rectangles mixed
  with squares or circles, and circles (1, 2, 3), in **beige**, **blue**, **slate**, **sage** or **pearl**.
- **Live preview** of the future layout: your maps with the chosen layers, the preset, the colour and the texts.
- **Remove the background** to keep only the block(s) on a transparent page.
- **Overwrite or create new** when a layout of the plugin already exists in the project.
- **Texts**: title, subtitle and credits, placed above the blocks whatever the preset.
- **Layers per block**: every block shows all visible layers of the project, or a chosen subset (one tab per block).
  The lists follow the project when layers are added or removed.
- **Maps start on the current canvas extent**, cropped to fill each block (option in *Advanced*); each one is a normal
  layout map to adjust in the Layout Designer.
- **Advanced**: layout name (an existing layout of the same name is replaced after confirmation), page width, extra
  margin around each map frame.
- **Log tab** (save / copy / clear) and a **Reset** button.
- **Bilingual interface** (English, French) with a toggle in the panel; the choice is remembered.
- **Follows the QGIS theme**: native QGIS widgets and theme icons only.
- **Optional update channel** (About tab, off by default): adds the anbmng.com plugin repository to QGIS so it reports
  new versions.

## Requirements

| Component | Version |
|---|---|
| QGIS | 3.44 or later (LTR, Qt5), 4.x (Qt6) |
| Qt WebP image plugin | bundled with QGIS (overlay images are WebP) |
| Python | bundled with QGIS (no extra installation, no extra library) |
| Tested on | QGIS 3.44.15 and 4.0.1, Windows 11 |

## Installation

- **From the QGIS Plugin Repository** (once published): *Plugins ▸ Manage and Install Plugins…*, search for
  **Earth Blocks Layout** (tick *Show experimental plugins* in *Settings* while the plugin is flagged experimental).
- **From a ZIP file**: download `earthblockslayout-<version>.zip` from the
  [Releases](https://github.com/majaes/EarthBlocksLayout/releases) page, or build it with
  `python dev/build_zip.py`, then *Plugins ▸ Manage and Install Plugins… ▸ Install from ZIP*.
- **From the sources (Windows)**: `powershell -ExecutionPolicy Bypass -File install.ps1` copies `earthblockslayout`
  into the QGIS 3 and QGIS 4 user profiles.

Restart QGIS after installing or updating, then enable **Earth Blocks Layout** in the plugin manager.

**Optional updates through the author's repository**: in the **About** tab, tick *Updates from anbmng.com*. This adds
the `ANB MNG` repository (`https://anbmng.com/plugins.xml`) to the plugin manager; the plugin itself sends no request.

## Usage

1. Open your project (DEM, hillshade, palette…) and frame the view in the main canvas.
2. Open the panel: toolbar button, or *Plugins ▸ Earth Blocks Layout*.
3. Choose the **border type** (translucent or solid), then the **preset** and the **colour theme**; type the title, subtitle and credits.
4. Optionally, in *Layers shown in each block*, pick the layers of each block (otherwise all visible layers are shown).
5. Click **Create layout**: the layout opens in the Layout Designer.
6. Select a block and adjust its extent, scale or layers in *Item Properties*; export as usual.

Tip: for the 3D look, put the DEM hillshade above the colour palette with the *Multiply* blend mode, opacity 40–60 %.

## Credits and license

Created and maintained by **ANABA MANGA** ([@majaes](https://github.com/majaes)).

**Inspiration**: the "Earth Blocks" look is inspired by the ArcGIS Pro project
[Earth Blocks](https://www.arcgis.com/home/item.html?id=226757e0ebb64354a0d084fd01d1812a#overview) by **John Nelson** ([author page](https://www.esri.com/arcgis-blog/author/j_nelson)). The QGIS plugin is an independent
implementation, not affiliated with or endorsed by John Nelson or Esri; he published no plugin or source code for it.
The example terrain in the screenshots is synthetic.

Earth Blocks Layout is free software released under the
[GNU General Public License v3 or later](https://www.gnu.org/licenses/gpl-3.0.html), see [LICENSE](LICENSE).

Questions, bug reports and suggestions: please use the [issue tracker](https://github.com/majaes/EarthBlocksLayout/issues).
See the [changelog](CHANGELOG.md) for the release history and [DEVELOPMENT.md](DEVELOPMENT.md) to contribute.

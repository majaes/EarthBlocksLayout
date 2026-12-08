# Earth Blocks Layout

**Build "Earth Blocks" print layouts in QGIS** — your maps inside rounded, glass-like blocks lying on a textured sheet
of paper, in one click, with a live preview of the chosen model.

![QGIS 3.44+ / 4.x](https://img.shields.io/badge/QGIS-3.44%2B%20%7C%204.x-589632?logo=qgis&logoColor=white)
![License: GPL v3+](https://img.shields.io/badge/license-GPL%20v3%2B-blue)
![Version](https://img.shields.io/badge/version-0.9.0-orange)
![Languages: EN / FR](https://img.shields.io/badge/UI-English%20%7C%20Fran%C3%A7ais-lightgrey)

*[Version française](README.fr.md)*

Earth Blocks Layout creates ready-to-use QGIS print layouts in which your maps appear inside rounded blocks that
look like thick glass tiles resting on paper. A full-page image (paper, shadows, reflections) is placed **above** the
maps: it is opaque everywhere except inside the blocks, so each map shows through with rounded corners. Every map
stays a normal layout map, so extent, scale and layers remain editable in the Layout Designer.

## Screenshots

**The sixteen models** (the example terrain is synthetic; the square ones are the original models):

![All the models](docs/images/models_overview.jpg)

| 4 round blocks (descriptions beside the blocks) | 3 rectangular blocks |
|---|---|
| ![4 round blocks](docs/images/model_shape_circle_4.jpg) | ![3 rectangular blocks](docs/images/model_shape_rect_h_3.jpg) |

**Three paper colours** (white by default, beige, blue), chosen with a slider:

![White, beige and blue](docs/images/colours.jpg)

**The docked panel** (English / French toggle at the top) and the **About** tab:

| Settings | About |
|---|---|
| ![Panel](docs/images/panel_en.png) | ![About tab](docs/images/about_en.png) |

## Features

- **Docked panel** on the right of the QGIS window, opened from the toolbar button or from *Plugins ▸ Earth Blocks
  Layout*. It also opens once right after installation.
- **Sixteen models**: square (the original ones), round and rectangular, from 1 to 4 blocks, landscape or portrait, on **white** (default), **beige** or **blue** paper chosen with a slider.
- **Live preview** of the future layout: your maps with the chosen layers, the model, the colour and the texts.
- **Overwrite or create new** when a layout of the plugin already exists in the project.
- **Texts**: title, subtitle and credits, plus a description above each block (beside the blocks on the 4 block models); the fields come filled with example texts.
- **Layers per block**: every block shows all visible layers of the project, or a chosen subset (one tab per block).
  The lists follow the project when layers are added or removed.
- **Maps start on the current canvas extent**, cropped to fill each block (option in *Advanced*); each one is a normal
  layout map to adjust in the Layout Designer.
- **Advanced**: layout name, page width, extra margin around each map frame.
- **Log tab** (save / copy / clear) and a **Reset** button.
- **Bilingual interface** (English, French) with a toggle in the panel; the choice is remembered.
- **Follows the QGIS theme**: native QGIS widgets and theme icons only.
- **Optional update channel** (About tab, off by default): adds the anbmng.com plugin repository to QGIS so it reports
  new versions.

## Requirements

| Component | Version |
|---|---|
| QGIS | 3.44 or later (LTR, Qt5), 4.x (Qt6) |
| Qt WebP image plugin | bundled with QGIS (the images are WebP) |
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
3. Choose the **model** and the **colour**; type the title, subtitle and credits.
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

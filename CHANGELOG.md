# Changelog

All notable changes to Earth Blocks Layout are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/) and the project uses [semantic versioning](https://semver.org/).

## [0.9.3] - 2026-12-17

### Changed
- The **Support Earth Blocks Layout** button is active: it opens the donation page (https://boutique.anbmng.com/prd_aqlibv1z) in the web browser. Nothing is stored or sent by the plugin.

## [0.9.2] - 2026-12-08

### Changed
- The deprecated `supportsQt6` flag is removed from `metadata.txt` (QGIS 4 compatibility comes from `qgisMaximumVersion`).

## [0.9.1] - 2026-12-08

### Changed
- The plugin is no longer flagged experimental: it shows in QGIS without ticking *Show experimental plugins*.
- The **Log** tab of the panel is removed (messages still go to the QGIS *Log Messages* panel).

## [0.9.0] - 2026-12-08

### Added
- **Description of each block** for the models with several blocks: a text field per block in the panel, shown
  above each block; on the 4 block (2 x 2) models, to the left of the blocks of the left column and to the right of
  those of the right column. The title and subtitle stay above the first row of descriptions.
- **Round and rectangular models**, each with its own finished image in white, beige and blue (corrected variants of
  the original models, same effects, glow, shadows and texture): 1 to 4 round blocks, 1 to 4 rectangular blocks
  (landscape) and 1 to 3 rectangular blocks (portrait). The square models are the original ones.
- The text fields (title, subtitle, credits and the description of each block) are **filled by default** with example
  texts, in the language of the panel, until you edit them.
- **White paper** for every model, and it is the new default (the original square models get a whitened beige paper).

### Changed
- The colour list is replaced by a **background colour slider**: 1 white (default), 2 beige, 3 blue, with only a
  colour swatch next to it.
- The model names say the shape: "1 bloc carré", "2 blocs ronds", "1 bloc rectangle (portrait)"...

## [0.8.0] - 2026-12-07

### Changed
- Only the **original models** remain: 1, 2, 3, 3 portrait and 4 blocks, in beige or blue. The models added in
  0.2.0 to 0.7.0 (rectangles, circles, mixed shapes, themes, translucent and solid borders, shadows with a light
  dial, transparent background) are removed, and so are their images. Use the tag `v0.7.0` to get them back.
- The panel keeps its live preview, the layers per block, the overwrite / create new choice, the texts, the log and
  the English / French interface.

## [0.7.0] - 2026-12-07

### Added
- **Original border**: the very first shapes are back, as a third border type. The five square presets (1, 2, 3, 3
  portrait, 4 blocks), in beige and blue, use the full-page images of the first version, with their own paper and
  shadow. The preset and colour lists grey out what the original border does not offer, and the shadow and
  background options are disabled for it.

## [0.6.3] - 2026-12-07

### Fixed
- Under the translucent glass, where the map has no data, the paper colour of the theme is shown instead of the
  shadow, which made a dark patch inside the block.

### Tested
- The plugin was run inside real QGIS 3.44.15 and 4.0.1 (isolated profile): load, toolbar button, docked panel,
  live preview, light dial, layout creation, layout designer, PNG export, "overwrite or create new", language switch,
  unload and reload, without error.

## [0.6.2] - 2026-12-06

### Changed
- The translucent border is redrawn as a block of clear glass: the map shows through the whole face, frosted lit
  edges, a bright glossy rim with an inner reflection, thick translucent amber edge made of stacked layers,
  luminous right side and glints at the corners. The map background of the glass blocks is transparent, so the paper
  and the shadows show through.
- Shadows are soft and diffuse: a very wide faint one, a wider mid one, tight ones at the base, and for the glass a
  warm glow of light on the paper next to the block.

### Fixed
- The blocks now stand on the paper: the shadows start from the footprint of the base (the top face moved down by the
  visible thickness) instead of the top face, and a close contact shadow runs all around the base, so the shapes no
  longer look as if they float above the background.

## [0.6.1] - 2026-12-06

### Fixed
- Every preset was tested with both border types, the five themes, with and without background, shadow and fill
  (720 layouts built and 360 created through the panel, on QGIS 3.44 and 4.0.1, without error).
- The 4-block preset leaves more room between its rows, so the thickness of the upper blocks no longer touches the
  lower ones.
- The message shown after creating a layout names the preset, the colour and the border type.

## [0.6.0] - 2026-12-06

### Added
- Soft cast shadows on every shape and border type, with a circular dial for the direction of the light and a
  checkbox to remove the shadow. The shadows are vector shapes with a blur effect, editable in the layout.
- Translucent border redrawn after a glass tile: milky lit edges, thick layered amber edge, glints.

### Changed
- The overlays now hold only the blocks; the paper, the shadows and the maps are separate layout items. The ten
  images taken from the ArcGIS Pro project are no longer shipped: every overlay is original artwork.
- The maps are always clipped to the shape of their block.

## [0.5.0] - 2026-12-06

### Added
- Two border types, **translucent** (thick glass edge) and **solid** (opaque frame), for every preset, colour and
  with or without background. The border type is chosen first, then the preset.

## [0.4.1] - 2026-12-01

### Added
- Inactive "Support Earth Blocks Layout" button at the bottom of the panel (the donation page is not set up yet).

### Fixed
- Maps now fill their whole frame: the canvas extent is cropped to the shape of the block (wide and tall rectangles,
  circles) instead of leaving empty sides. Option "Fill each frame with the map" in Advanced to keep the old behaviour.

## [0.4.0] - 2026-12-01

### Added
- 13 new presets: horizontal and vertical rectangles (1, 2, 4), mixed rectangles with squares or circles, circles
  (1, 2, 3). All five colour themes are available for each of them.
- The preview of the panel shows the future layout: the maps with the chosen layers, the preset, the colour and the
  title, subtitle and credits.
- "Remove the background" option: only the block(s) remain, on a transparent page; each map is clipped to its block.
- When the project already holds a layout made by the plugin, creating a new one asks to overwrite it or to create a
  new one.

### Changed
- The preview note under the picture is removed.

## [0.3.3] - 2026-12-01

### Changed
- FAQ of the anbmng.com plugin page expanded to 12 questions specific to this plugin.

## [0.3.2] - 2026-12-01

### Added
- Every build embeds `anbmng_listing.json` (description, features, FAQ, data safety, brief release note) so that
  anbmng.com can fill the plugin page on upload. Source: `dev/listing.json`.

## [0.3.1] - 2026-11-30

### Changed
- New plugin icon (two glass blocks with a landscape).
- One-line description shortened to 50 characters so that anbmng.com can use it as the plugin tagline.

## [0.3.0] - 2026-11-30

### Added
- Three new colour themes for all five presets: **slate** (dark), **sage** and **pearl** (light, clean). The overlay
  images are original artwork generated for this plugin (about 1.5 MB more).

## [0.2.2] - 2026-11-30

### Added
- Credit to John Nelson's ArcGIS Pro "Earth Blocks" project, which inspired the look (About tab, README, metadata).

## [0.2.1] - 2026-11-30

### Fixed
- Title and subtitle are placed above the first row of blocks and sized to fit (they overlapped the blocks in the
  4-block preset).

### Changed
- README rewritten with screenshots, features, requirements and usage (English and French).

## [0.2.0] - 2026-11-30

### Changed
- The dialog is replaced by a docked panel (Settings, Log, About tabs) built from native QGIS widgets and theme
  icons, so it follows the QGIS theme. It opens once after installation.

### Added
- Preview of the chosen preset and colour, EN / FR language switch, Reset button, Log tab (save / copy / clear).
- Layer lists follow the project (layers added or removed while the panel is open).

## [0.1.0] - 2026-11-30

### Added
- Dialog to build an "Earth Blocks" print layout: 5 presets (1, 2, 3, 3 portrait and 4 blocks), beige and blue
  themes, title / subtitle / credits, page width, margin around the map frames.
- Layers per block (all visible layers, or a chosen subset); the maps start on the current canvas extent.
- Transparent WebP overlay images (about 9 MB for the ten of them) laid above the maps.
- Optional update channel: a box in the About tab (off by default) adds the anbmng.com plugin repository to QGIS.
- English and French interface (follows the QGIS locale).
- QGIS 3.44 (Qt5) and QGIS 4.x (Qt6) support.

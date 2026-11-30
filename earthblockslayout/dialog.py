# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""The plugin dialog: settings tab (preset, colours, texts, layers per block) and About tab (version, updates)."""

import configparser
import os

from qgis.core import QgsProject, QgsMapLayer
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QImageReader
from qgis.PyQt.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QGroupBox, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMessageBox, QRadioButton, QTabWidget, QVBoxLayout, QWidget,
)

from . import builder, log, presets, updates
from .i18n import tr

HOMEPAGE = "https://github.com/majaes/EarthBlocksLayout"


def plugin_version():
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "metadata.txt"), encoding="utf8")
    try:
        return cfg["general"]["version"].strip()
    except KeyError:
        return "?"


class BlockLayers(QWidget):
    """Layer choice for one block: all visible layers, or a checked subset."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        self.all_radio = QRadioButton(tr("All visible layers of the project"))
        self.some_radio = QRadioButton(tr("Only these layers:"))
        self.all_radio.setChecked(True)
        self.list = QListWidget()
        self.list.setEnabled(False)
        lay.addWidget(self.all_radio)
        lay.addWidget(self.some_radio)
        lay.addWidget(self.list)
        self.some_radio.toggled.connect(self.list.setEnabled)

    def fill(self, layers):
        self.list.clear()
        for layer in layers:
            item = QListWidgetItem(layer.name())
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, layer.id())
            self.list.addItem(item)

    def selected_layers(self):
        """None = visible layers of the project; otherwise the list of checked layers."""
        if self.all_radio.isChecked():
            return None
        project = QgsProject.instance()
        result = []
        for i in range(self.list.count()):
            item = self.list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                layer = project.mapLayer(item.data(Qt.ItemDataRole.UserRole))
                if layer is not None:
                    result.append(layer)
        return result or None


class EarthBlocksDialog(QDialog):
    def __init__(self, iface, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.setWindowTitle("Earth Blocks Layout")
        self.setMinimumWidth(520)
        root = QVBoxLayout(self)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs)
        self.tabs.addTab(self._build_settings_tab(), tr("Settings"))
        self.tabs.addTab(self._build_about_tab(), tr("About"))

        buttons = QDialogButtonBox()
        self.create_button = buttons.addButton(tr("Create layout"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(tr("Close"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self._create)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)
        self._on_preset_changed()

    # ---- settings tab -------------------------------------------------
    def _build_settings_tab(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        form = QFormLayout()

        self.preset_combo = QComboBox()
        for key, label in presets.PRESET_LABELS:
            self.preset_combo.addItem(tr(label), key)
        self.preset_combo.setCurrentIndex(1)
        self.color_combo = QComboBox()
        for key, label in presets.COLORS:
            self.color_combo.addItem(tr(label), key)
        self.name_edit = QLineEdit("EarthBlocks")
        self.width_spin = QDoubleSpinBox()
        self.width_spin.setRange(0, 5000)
        self.width_spin.setDecimals(0)
        self.width_spin.setSpecialValueText("-")
        self.margin_spin = QDoubleSpinBox()
        self.margin_spin.setRange(0, 50)
        self.margin_spin.setDecimals(1)
        form.addRow(tr("Preset"), self.preset_combo)
        form.addRow(tr("Colour theme"), self.color_combo)
        form.addRow(tr("Layout name"), self.name_edit)
        form.addRow(tr("Page width (mm), 0 = default"), self.width_spin)
        form.addRow(tr("Extra margin around each map frame (mm)"), self.margin_spin)
        outer.addLayout(form)

        texts = QGroupBox(tr("Texts"))
        tform = QFormLayout(texts)
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText(tr("Map title"))
        self.subtitle_edit = QLineEdit()
        self.subtitle_edit.setPlaceholderText(tr("Subtitle text"))
        self.credits_edit = QLineEdit()
        self.credits_edit.setPlaceholderText(tr("Data: ... - Made by: ..."))
        tform.addRow(tr("Title"), self.title_edit)
        tform.addRow(tr("Subtitle"), self.subtitle_edit)
        tform.addRow(tr("Credits"), self.credits_edit)
        outer.addWidget(texts)

        self.block_tabs = QTabWidget()
        self.block_widgets = []
        outer.addWidget(self.block_tabs)

        tip = QLabel(tr("Tip: for a 3D look, put the DEM hillshade above the colour palette with the Multiply "
                        "blend mode, opacity 40-60 %."))
        tip.setWordWrap(True)
        outer.addWidget(tip)

        self.preset_combo.currentIndexChanged.connect(self._on_preset_changed)
        return page

    def _project_layers(self):
        root = QgsProject.instance().layerTreeRoot()
        layers = []
        for node in root.findLayers():
            layer = node.layer()
            if layer is not None and layer.type() in (QgsMapLayer.LayerType.VectorLayer,
                                                      QgsMapLayer.LayerType.RasterLayer,
                                                      QgsMapLayer.LayerType.MeshLayer):
                layers.append(layer)
        return layers

    def _on_preset_changed(self):
        preset = self.preset_combo.currentData()
        count = len(presets.PRESETS[preset]["blocks"])
        layers = self._project_layers()
        self.block_tabs.clear()
        self.block_widgets = []
        for i in range(count):
            w = BlockLayers()
            w.fill(layers)
            self.block_widgets.append(w)
            self.block_tabs.addTab(w, tr("Block %d") % (i + 1))

    # ---- about tab ------------------------------------------------------
    def _build_about_tab(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        info = QLabel(
            "<h3>Earth Blocks Layout</h3>"
            "<p>%s: %s<br>%s: ANABA MANGA<br>%s<br><a href=\"%s\">%s</a></p>"
            % (tr("Version"), plugin_version(), tr("Author"), tr("Free software, GNU GPL v3 or later."),
               HOMEPAGE, tr("Source code and bug reports")))
        info.setOpenExternalLinks(True)
        info.setWordWrap(True)
        lay.addWidget(info)

        self.updates_box = QCheckBox(tr("Report new versions in QGIS (anbmng.com plugin repository)"))
        self.updates_box.setChecked(updates.wants_updates())
        self.updates_box.toggled.connect(self._on_updates_toggled)
        note = QLabel(tr("Ticking this box adds the \"ANB MNG\" repository to the QGIS plugin manager. QGIS then "
                         "reports new versions itself; the plugin sends no request of its own. Unticking "
                         "removes it again."))
        note.setWordWrap(True)
        lay.addWidget(self.updates_box)
        lay.addWidget(note)
        lay.addStretch(1)
        return page

    def _on_updates_toggled(self, checked):
        updates.set_wanted(checked)
        if checked:
            added = updates.register_repository()
            msg = (tr("Repository added. Open Plugins > Manage and Install Plugins to check for updates.")
                   if added else tr("The repository was already declared in QGIS; it was left unchanged."))
        else:
            updates.unregister_repository()
            msg = tr("Repository removed.")
        self.iface.messageBar().pushInfo("Earth Blocks Layout", msg)

    # ---- action ---------------------------------------------------------
    def _create(self):
        if b"webp" not in [bytes(f).lower() for f in QImageReader.supportedImageFormats()]:
            QMessageBox.warning(self, "Earth Blocks Layout",
                                tr("This QGIS cannot read WebP images, which the overlay images need "
                                   "(Qt WebP plugin)."))
            return
        name = self.name_edit.text().strip() or "EarthBlocks"
        manager = QgsProject.instance().layoutManager()
        if manager.layoutByName(name) is not None:
            answer = QMessageBox.question(
                self, "Earth Blocks Layout", tr("A layout named \"%s\" already exists. Replace it?") % name)
            if answer != QMessageBox.StandardButton.Yes:
                return

        canvas = self.iface.mapCanvas()
        options = builder.BuildOptions(
            preset=self.preset_combo.currentData(),
            color=self.color_combo.currentData(),
            name=name,
            title=self.title_edit.text(),
            subtitle=self.subtitle_edit.text(),
            credits=self.credits_edit.text(),
            width_mm=self.width_spin.value() or None,
            margin_mm=self.margin_spin.value(),
            extent=canvas.extent(),
            crs=canvas.mapSettings().destinationCrs(),
            layers_per_block=[w.selected_layers() for w in self.block_widgets],
        )
        try:
            layout = builder.build_layout(options)
        except FileNotFoundError as exc:
            QMessageBox.critical(self, "Earth Blocks Layout", tr("Background image not found: %s") % exc)
            return
        except Exception as exc:  # report, never crash QGIS
            log.warning("Layout creation failed: %r" % (exc,))
            QMessageBox.critical(self, "Earth Blocks Layout", "%s\n%s" % (tr("Could not create the layout"), exc))
            return
        width, height = presets.default_page_size(options.preset, options.width_mm)
        self.iface.messageBar().pushSuccess(
            "Earth Blocks Layout",
            tr("Layout \"%s\" created (%s, %s): %.0f x %.0f mm") % (name, options.preset, options.color, width, height))
        self.iface.openLayoutDesigner(layout)
        self.accept()

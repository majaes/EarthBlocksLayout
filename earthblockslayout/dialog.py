# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Earth Blocks Layout panel, hosted in a QgsDockWidget docked on the right of the QGIS window.

Native QGIS widgets and theme icons only (no custom stylesheet), so the panel follows the QGIS theme.
Tabs: Settings, Log, About (with the optional update repository)."""

from qgis.core import QgsApplication, QgsMapLayer, QgsProject
from qgis.gui import QgsCollapsibleGroupBox, QgsDoubleSpinBox
from qgis.PyQt.QtCore import Qt, QTimer, pyqtSignal
from qgis.PyQt.QtGui import QColor, QIcon, QImageReader, QPainter, QPixmap
from qgis.PyQt.QtWidgets import (
    QApplication, QDial, QButtonGroup, QCheckBox, QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMessageBox, QPushButton, QRadioButton, QScrollArea, QTabWidget, QTextBrowser,
    QTextEdit, QToolButton, QVBoxLayout, QWidget,
)

from . import builder, i18n, log, presets, updates
from .preview import LayoutPreview
from .about import about_html
from .i18n import tr

SWATCHES = {"beige": QColor(236, 210, 172), "bleu": QColor(70, 105, 160), "ardoise": QColor(34, 41, 56),
            "sauge": QColor(190, 206, 182), "perle": QColor(236, 239, 245)}


def _theme_icon(*names):
    for name in names:
        icon = QgsApplication.getThemeIcon(name)
        if not icon.isNull():
            return icon
    return QIcon()


def _tool_button(icon_names, fallback_text, tooltip=""):
    button = QToolButton()
    icon = _theme_icon(*icon_names)
    if icon.isNull():
        button.setText(fallback_text)
    else:
        button.setIcon(icon)
    button.setToolTip(tooltip)
    button.setAutoRaise(True)
    return button


class BlockLayers(QWidget):
    """Layer choice for one block: all visible layers, or a checked subset."""

    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        self.all_radio = QRadioButton()
        self.some_radio = QRadioButton()
        self.all_radio.setChecked(True)
        self.list = QListWidget()
        self.list.setEnabled(False)
        self.list.setMinimumHeight(90)
        lay.addWidget(self.all_radio)
        lay.addWidget(self.some_radio)
        lay.addWidget(self.list)
        self.some_radio.toggled.connect(self.list.setEnabled)
        self.some_radio.toggled.connect(lambda *_: self.changed.emit())
        self.list.itemChanged.connect(lambda *_: self.changed.emit())
        self.retranslate()

    def retranslate(self):
        self.all_radio.setText(tr("All visible layers of the project"))
        self.some_radio.setText(tr("Only these layers:"))

    def checked_ids(self):
        ids = set()
        for i in range(self.list.count()):
            item = self.list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                ids.add(item.data(Qt.ItemDataRole.UserRole))
        return ids

    def fill(self, layers):
        keep = self.checked_ids()
        self.list.blockSignals(True)
        self.list.clear()
        for layer in layers:
            item = QListWidgetItem(layer.name())
            item.setIcon(QgsApplication.getThemeIcon("/mIconRasterLayer.svg")
                         if layer.type() == QgsMapLayer.LayerType.RasterLayer
                         else QgsApplication.getThemeIcon("/mIconVectorLayer.svg"))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if layer.id() in keep else Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, layer.id())
            self.list.addItem(item)
        self.list.blockSignals(False)

    def selected_layers(self):
        """None = visible layers of the project; otherwise the list of checked layers."""
        if self.all_radio.isChecked():
            return None
        project = QgsProject.instance()
        result = []
        for layer_id in self.checked_ids():
            layer = project.mapLayer(layer_id)
            if layer is not None:
                result.append(layer)
        return result or None


class EarthBlocksPanel(QWidget):
    LIGHT_DEFAULT_DIAL = 135      # dial position of the default light, from the top left (315 degrees)
    COMPASS = ["top", "top right", "right", "bottom right", "bottom", "bottom left", "left", "top left"]

    def __init__(self, iface, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.dock = None   # set by the plugin
        self._tr_items = []   # (setter, English source text), re-applied on language change
        self.block_widgets = []
        self._preview = LayoutPreview(self)
        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.timeout.connect(self._refresh_preview)
        self.setWindowTitle(tr("Create an Earth Blocks layout"))
        self.setMinimumWidth(360)
        self._build()
        self.refresh_layers()
        self._preview.changed.connect(self._show_preview)
        canvas = self.iface.mapCanvas()
        canvas.extentsChanged.connect(self._schedule_preview)
        canvas.layersChanged.connect(self._schedule_preview)
        self._schedule_preview()
        i18n.add_listener(self.retranslate)
        log.add_listener(self._on_log)
        # the layer lists follow the project (debounced: several layers are often added at once)
        self._project_timer = QTimer(self)
        self._project_timer.setSingleShot(True)
        self._project_timer.timeout.connect(self.refresh_layers)
        project = QgsProject.instance()
        project.layersAdded.connect(self._schedule_refresh)
        project.layersRemoved.connect(self._schedule_refresh)

    # ---- i18n helpers --------------------------------------------------
    def _t(self, setter, text):
        self._tr_items.append((setter, text))
        setter(tr(text))

    def _label(self, text, layout):
        lbl = QLabel()
        self._t(lbl.setText, text)
        layout.addWidget(lbl)
        return lbl

    def _schedule_refresh(self, *_):
        self._project_timer.start(200)

    def disconnect_project(self):
        project = QgsProject.instance()
        for sig in (project.layersAdded, project.layersRemoved):
            try:
                sig.disconnect(self._schedule_refresh)
            except (TypeError, RuntimeError):
                pass
        self._project_timer.stop()
        self._preview_timer.stop()
        self._preview.cancel()
        canvas = self.iface.mapCanvas()
        for sig in (canvas.extentsChanged, canvas.layersChanged):
            try:
                sig.disconnect(self._schedule_preview)
            except (TypeError, RuntimeError):
                pass
        i18n.remove_listener(self.retranslate)
        log.remove_listener(self._on_log)

    # ---- UI ----------------------------------------------------------------
    def _build(self):
        root = QVBoxLayout(self)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)

        # Settings tab (scroll area)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        page = QWidget()
        scroll.setWidget(page)
        v = QVBoxLayout(page)

        lang_row = QHBoxLayout()
        lang_row.addStretch(1)
        self.btn_en, self.btn_fr = QPushButton("EN"), QPushButton("FR")
        group = QButtonGroup(self)
        group.setExclusive(True)
        for b in (self.btn_en, self.btn_fr):
            b.setCheckable(True)
            b.setFixedWidth(46)
            group.addButton(b)
            lang_row.addWidget(b)
        self.btn_en.setChecked(i18n.language() == "en")
        self.btn_fr.setChecked(i18n.language() == "fr")
        self.btn_en.toggled.connect(lambda c: c and i18n.set_language("en"))
        self.btn_fr.toggled.connect(lambda c: c and i18n.set_language("fr"))
        v.addLayout(lang_row)

        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(self.preview)

        self._label("Border type", v)
        self.border_combo = QComboBox()
        for key, _label in presets.BORDERS:
            self.border_combo.addItem("", key)
        v.addWidget(self.border_combo)

        self._label("Preset", v)
        self.preset_combo = QComboBox()
        for key, _label in presets.PRESET_LABELS:
            self.preset_combo.addItem("", key)
        self.preset_combo.setCurrentIndex(1)
        v.addWidget(self.preset_combo)

        self._label("Colour theme", v)
        self.color_combo = QComboBox()
        for key, _label in presets.COLORS:
            pix = QPixmap(16, 16)
            pix.fill(SWATCHES[key])
            self.color_combo.addItem(QIcon(pix), "", key)
        v.addWidget(self.color_combo)

        self.chk_nobg = QCheckBox()
        self._t(self.chk_nobg.setText, "Remove the background (keep only the blocks)")
        self._t(self.chk_nobg.setToolTip, "The page and the paper are transparent: only the block(s) remain, ready to be exported with a transparent background.")
        v.addWidget(self.chk_nobg)

        # light: cast shadow and the direction the light comes from (circular dial)
        light_row = QHBoxLayout()
        light_col = QVBoxLayout()
        self.chk_shadow = QCheckBox()
        self.chk_shadow.setChecked(True)
        self._t(self.chk_shadow.setText, "Cast a shadow")
        self.lbl_light = QLabel()
        self.lbl_light.setWordWrap(True)
        light_col.addWidget(self.chk_shadow)
        light_col.addWidget(self.lbl_light)
        light_col.addStretch(1)
        self.dial = QDial()
        self.dial.setRange(0, 359)
        self.dial.setWrapping(True)
        self.dial.setNotchesVisible(True)
        self.dial.setNotchTarget(45.0)
        self.dial.setFixedSize(72, 72)
        self.dial.setValue(self.LIGHT_DEFAULT_DIAL)
        self._t(self.dial.setToolTip, "Direction of the light: the shadow falls on the opposite side")
        light_row.addLayout(light_col, 1)
        light_row.addWidget(self.dial)
        v.addLayout(light_row)

        self.grp_texts = QgsCollapsibleGroupBox()
        self._t(self.grp_texts.setTitle, "Texts")
        form = QFormLayout(self.grp_texts)
        self.title_edit, self.subtitle_edit, self.credits_edit = QLineEdit(), QLineEdit(), QLineEdit()
        self.lbl_title, self.lbl_subtitle, self.lbl_credits = QLabel(), QLabel(), QLabel()
        for lbl, text, edit in ((self.lbl_title, "Title", self.title_edit),
                                (self.lbl_subtitle, "Subtitle", self.subtitle_edit),
                                (self.lbl_credits, "Credits", self.credits_edit)):
            self._t(lbl.setText, text)
            form.addRow(lbl, edit)
        v.addWidget(self.grp_texts)

        self.grp_layers = QgsCollapsibleGroupBox()
        self._t(self.grp_layers.setTitle, "Layers shown in each block")
        gl = QVBoxLayout(self.grp_layers)
        self.block_tabs = QTabWidget()
        gl.addWidget(self.block_tabs)
        self.grp_layers.setCollapsed(True)
        v.addWidget(self.grp_layers)

        self.grp_adv = QgsCollapsibleGroupBox()
        self._t(self.grp_adv.setTitle, "Advanced")
        af = QFormLayout(self.grp_adv)
        self.name_edit = QLineEdit("EarthBlocks")
        self.width_spin = QgsDoubleSpinBox()
        self.width_spin.setRange(0, 5000)
        self.width_spin.setDecimals(0)
        self.margin_spin = QgsDoubleSpinBox()
        self.margin_spin.setRange(0, 50)
        self.margin_spin.setDecimals(1)
        self.chk_fill = QCheckBox()
        self.chk_fill.setChecked(True)
        self._t(self.chk_fill.setText, "Fill each frame with the map (crop the canvas extent)")
        self._t(self.chk_fill.setToolTip, "Checked: the map fills the whole block, the canvas extent is cropped to its shape. Unchecked: the whole canvas extent is kept and wide or tall blocks show more around it.")
        af.addRow(self.chk_fill)
        self.lbl_name, self.lbl_width, self.lbl_margin = QLabel(), QLabel(), QLabel()
        for lbl, text, w in ((self.lbl_name, "Layout name", self.name_edit),
                             (self.lbl_width, "Page width (mm)", self.width_spin),
                             (self.lbl_margin, "Extra margin around each map frame (mm)", self.margin_spin)):
            self._t(lbl.setText, text)
            af.addRow(lbl, w)
        self.grp_adv.setCollapsed(True)
        v.addWidget(self.grp_adv)
        v.addStretch(1)
        self.tabs.addTab(scroll, "")

        # Log tab
        page_log = QWidget()
        lv = QVBoxLayout(page_log)
        lv.setContentsMargins(0, 0, 0, 0)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        lv.addWidget(self.log, 1)
        tb = QHBoxLayout()
        tb.addStretch(1)
        self.btn_log_save = _tool_button(["/mActionFileSave.svg"], "S")
        self.btn_log_copy = _tool_button(["/mActionEditCopy.svg"], "C")
        self.btn_log_clear = _tool_button(["/console/iconClearConsole.svg", "/mActionDeleteSelected.svg"], "X")
        self._t(self.btn_log_save.setToolTip, "Save the log to a file")
        self._t(self.btn_log_copy.setToolTip, "Copy the log to the clipboard")
        self._t(self.btn_log_clear.setToolTip, "Clear the log")
        for b in (self.btn_log_save, self.btn_log_copy, self.btn_log_clear):
            tb.addWidget(b)
        lv.addLayout(tb)
        self.tabs.addTab(page_log, "")
        self.btn_log_save.clicked.connect(self._save_log)
        self.btn_log_copy.clicked.connect(lambda: QApplication.clipboard().setText(self.log.toPlainText()))
        self.btn_log_clear.clicked.connect(self.log.clear)

        # About tab
        page_about = QWidget()
        abv = QVBoxLayout(page_about)
        abv.setContentsMargins(0, 0, 0, 0)
        self.chk_updates = QCheckBox()
        self._t(self.chk_updates.setText, "Updates from anbmng.com (optional)")
        self._t(self.chk_updates.setToolTip,
                "Adds the anbmng.com plugin repository to QGIS (Plugins > Manage and Install Plugins > Settings): "
                "QGIS then tells you when a new version is available. Earth Blocks Layout sends nothing itself. "
                "Unticking removes the repository.")
        self.chk_updates.setChecked(updates.wants_updates())   # off by default
        self.chk_updates.toggled.connect(self._on_updates_toggled)
        abv.addWidget(self.chk_updates)
        self.about = QTextBrowser()
        self.about.setOpenExternalLinks(True)
        abv.addWidget(self.about, 1)
        self.tabs.addTab(page_about, "")

        # Buttons
        row = QHBoxLayout()
        self.btn_reset = QPushButton()
        self._t(self.btn_reset.setText, "Reset")
        self._t(self.btn_reset.setToolTip, "Reset all settings to their default values")
        self.btn_create = QPushButton()
        self.btn_create.setIcon(_theme_icon("/mActionNewLayout.svg", "/mActionFilePrint.svg"))
        self._t(self.btn_create.setText, "Create layout")
        self._t(self.btn_create.setToolTip, "Create the layout from the current map canvas")
        self.btn_close = QPushButton()
        self._t(self.btn_close.setText, "Close")
        row.addWidget(self.btn_reset)
        row.addStretch(1)
        row.addWidget(self.btn_create)
        row.addWidget(self.btn_close)
        root.addLayout(row)
        # support button, inactive until the donation page exists (same as the author's other plugins)
        self.btn_support = QPushButton()
        self._t(self.btn_support.setText, "Support Earth Blocks Layout")
        self._t(self.btn_support.setToolTip, "Coming soon: support the development of Earth Blocks Layout")
        self.btn_support.setEnabled(False)
        root.addWidget(self.btn_support)

        self.btn_create.clicked.connect(self.create_layout)
        self.btn_reset.clicked.connect(self.reset)
        self.btn_close.clicked.connect(lambda: self.dock.hide() if self.dock is not None else self.close())
        self.preset_combo.currentIndexChanged.connect(self._on_preset_changed)
        self.border_combo.currentIndexChanged.connect(self._apply_border_constraints)
        self.border_combo.currentIndexChanged.connect(self._schedule_preview)
        self.color_combo.currentIndexChanged.connect(self._schedule_preview)
        self.chk_nobg.toggled.connect(self._schedule_preview)
        self.chk_shadow.toggled.connect(self._schedule_preview)
        self.chk_shadow.toggled.connect(self.dial.setEnabled)
        self.dial.valueChanged.connect(self._on_light_changed)
        self.dial.valueChanged.connect(self._schedule_preview)
        self.chk_fill.toggled.connect(self._schedule_preview)
        for edit in (self.title_edit, self.subtitle_edit, self.credits_edit):
            edit.textChanged.connect(self._schedule_preview)
        self.width_spin.valueChanged.connect(self._schedule_preview)
        self.margin_spin.valueChanged.connect(self._schedule_preview)
        self._apply_static_texts()

    def _apply_static_texts(self):
        """Texts that are not plain setter calls (combo items, placeholders, tab titles, About page)."""
        for i, (_key, label) in enumerate(presets.BORDERS):
            self.border_combo.setItemText(i, tr(label))
        for i, (_key, label) in enumerate(presets.PRESET_LABELS):
            self.preset_combo.setItemText(i, tr(label))
        for i, (_key, label) in enumerate(presets.COLORS):
            self.color_combo.setItemText(i, tr(label))
        self.title_edit.setPlaceholderText(tr("Map title"))
        self.subtitle_edit.setPlaceholderText(tr("Subtitle text"))
        self.credits_edit.setPlaceholderText(tr("Data: ... - Made by: ..."))
        self.width_spin.setSpecialValueText(tr("default"))
        self.tabs.setTabText(0, tr("Settings"))
        self.tabs.setTabText(1, tr("Log"))
        self.tabs.setTabText(2, tr("About"))
        self.about.setHtml(about_html(i18n.language()))
        for i, w in enumerate(self.block_widgets):
            w.retranslate()
            self.block_tabs.setTabText(i, tr("Block %d") % (i + 1))
        self.setWindowTitle(tr("Create an Earth Blocks layout"))
        self._on_light_changed()

    def retranslate(self):
        for setter, text in self._tr_items:
            setter(tr(text))
        self._apply_static_texts()
        for b, code in ((self.btn_en, "en"), (self.btn_fr, "fr")):
            b.blockSignals(True)
            b.setChecked(i18n.language() == code)
            b.blockSignals(False)

    # ---- preview and block tabs ----------------------------------------
    def light_angle(self):
        """Direction the light comes from, degrees clockwise from the top (the dial is 0 at the bottom)."""
        return (self.dial.value() + 180) % 360

    def _apply_border_constraints(self, *_):
        """The original border exists for the five square presets in beige and blue only, and its image carries its own
        paper and shadow: other choices are greyed out and the shadow and background options are disabled."""
        original = self.border_combo.currentData() == "original"
        for combo, allowed in ((self.preset_combo, presets.ORIGINAL_PRESETS), (self.color_combo, presets.ORIGINAL_COLORS)):
            model = combo.model()
            for i in range(combo.count()):
                item = model.item(i) if hasattr(model, "item") else None
                if item is not None:
                    item.setEnabled(not original or combo.itemData(i) in allowed)
            if original and combo.currentData() not in allowed:
                for i in range(combo.count()):
                    if combo.itemData(i) in allowed:
                        combo.setCurrentIndex(i)
                        break
        for widget in (self.chk_nobg, self.chk_shadow):
            widget.setEnabled(not original)
        self.dial.setEnabled(not original and self.chk_shadow.isChecked())

    def _on_light_changed(self, *_):
        angle = self.light_angle()
        name = self.COMPASS[int(round(angle / 45.0)) % 8]
        self.lbl_light.setText(tr("Light from the %s") % tr(name))

    def _schedule_preview(self, *_):
        self._preview_timer.start(350)   # debounced: typing, panning the canvas...

    def _show_preview(self):
        self.preview.setPixmap(self._preview.pixmap)

    def _refresh_preview(self):
        if self.dock is not None and not self.dock.isVisible():
            return
        options = self.build_options()
        canvas = self.iface.mapCanvas()
        layers = [w.selected_layers() for w in self.block_widgets]
        self._preview.update(options, layers, list(canvas.layers()), canvas.extent(),
                             canvas.mapSettings().destinationCrs())

    def build_options(self, name=None):
        """Options of the layout from the panel settings."""
        canvas = self.iface.mapCanvas()
        return builder.BuildOptions(
            preset=self.preset_combo.currentData(),
            color=self.color_combo.currentData(),
            name=name or self.name_edit.text().strip() or "EarthBlocks",
            title=self.title_edit.text(),
            subtitle=self.subtitle_edit.text(),
            credits=self.credits_edit.text(),
            width_mm=self.width_spin.value() or None,
            margin_mm=self.margin_spin.value(),
            extent=canvas.extent(),
            crs=canvas.mapSettings().destinationCrs(),
            layers_per_block=[w.selected_layers() for w in self.block_widgets],
            transparent_background=self.chk_nobg.isChecked() and self.border_combo.currentData() != "original",
            fill_frames=self.chk_fill.isChecked(),
            border=self.border_combo.currentData(),
            shadow=self.chk_shadow.isChecked(),
            light_angle=self.light_angle(),
        )

    def _on_preset_changed(self, *_):
        self._schedule_preview()
        self._rebuild_block_tabs()

    def _project_layers(self):
        layers = []
        for node in QgsProject.instance().layerTreeRoot().findLayers():
            layer = node.layer()
            if layer is not None and layer.type() in (QgsMapLayer.LayerType.VectorLayer,
                                                      QgsMapLayer.LayerType.RasterLayer):
                layers.append(layer)
        return layers

    def _rebuild_block_tabs(self):
        count = len(presets.PRESETS[self.preset_combo.currentData()]["blocks"])
        layers = self._project_layers()
        previous = self.block_widgets
        self.block_tabs.clear()
        self.block_widgets = []
        for i in range(count):
            w = BlockLayers()
            if i < len(previous):   # keep what was already chosen when the preset changes
                w.all_radio.setChecked(previous[i].all_radio.isChecked())
                w.some_radio.setChecked(previous[i].some_radio.isChecked())
                w.list.setEnabled(previous[i].some_radio.isChecked())
                w.fill(layers)
                for j in range(w.list.count()):
                    if w.list.item(j).data(Qt.ItemDataRole.UserRole) in previous[i].checked_ids():
                        w.list.item(j).setCheckState(Qt.CheckState.Checked)
            else:
                w.fill(layers)
            w.changed.connect(self._schedule_preview)
            self.block_widgets.append(w)
            self.block_tabs.addTab(w, tr("Block %d") % (i + 1))

    def refresh_layers(self):
        if not self.block_widgets:
            self._rebuild_block_tabs()
            return
        layers = self._project_layers()
        for w in self.block_widgets:
            w.fill(layers)

    # ---- log -------------------------------------------------------------
    def _on_log(self, line):
        self.log.append(line)

    def _save_log(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("Save the log"), "earthblockslayout.log", "*.log *.txt")
        if path:
            with open(path, "w", encoding="utf8") as f:
                f.write(self.log.toPlainText())

    # ---- updates ---------------------------------------------------------
    def _on_updates_toggled(self, checked):
        updates.set_wanted(checked)
        bar = self.iface.messageBar()
        if checked:
            if updates.register_repository():
                bar.pushInfo("Earth Blocks Layout", tr("The anbmng.com repository was added: QGIS will report new "
                                                       "versions (reopen the plugin manager to see it)"))
        elif updates.unregister_repository():
            bar.pushInfo("Earth Blocks Layout", tr("The anbmng.com repository was removed"))

    # ---- actions ---------------------------------------------------------
    def reset(self):
        self.preset_combo.setCurrentIndex(1)
        self.color_combo.setCurrentIndex(0)
        self.chk_nobg.setChecked(False)
        self.chk_fill.setChecked(True)
        self.border_combo.setCurrentIndex(0)
        self.chk_shadow.setChecked(True)
        self.dial.setValue(self.LIGHT_DEFAULT_DIAL)
        for edit in (self.title_edit, self.subtitle_edit, self.credits_edit):
            edit.clear()
        self.name_edit.setText("EarthBlocks")
        self.width_spin.setValue(0)
        self.margin_spin.setValue(0)
        self.block_widgets = []
        self._rebuild_block_tabs()

    def _ask_existing(self, name):
        """When the project already has a layout made by the plugin (or one with this name), asks whether to
        overwrite it or to create a new one. Returns the name to build with, or None to cancel."""
        project = QgsProject.instance()
        same = project.layoutManager().layoutByName(name)
        made = builder.plugin_layouts(project)
        if same is None and not made:
            return name
        target = same if same is not None else made[-1]
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle("Earth Blocks Layout")
        if target.customProperty(builder.CREATED_KEY):
            box.setText(tr("The layout \"%s\" was already created by the plugin.") % target.name())
        else:
            box.setText(tr("A layout named \"%s\" already exists.") % target.name())
        box.setInformativeText(tr("Overwrite it, or create a new layout?"))
        overwrite = box.addButton(tr("Overwrite"), QMessageBox.ButtonRole.DestructiveRole)
        create_new = box.addButton(tr("Create a new one"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(create_new)
        box.exec()
        clicked = box.clickedButton()
        if clicked is overwrite:
            return target.name()
        if clicked is create_new:
            return builder.unique_name(name, project)
        return None

    def create_layout(self):
        if b"webp" not in [bytes(f).lower() for f in QImageReader.supportedImageFormats()]:
            QMessageBox.warning(self, "Earth Blocks Layout",
                                tr("This QGIS cannot read WebP images, which the overlay images need "
                                   "(Qt WebP plugin)."))
            return
        name = self._ask_existing(self.name_edit.text().strip() or "EarthBlocks")
        if name is None:
            return
        options = self.build_options(name)
        try:
            layout = builder.build_layout(options)
        except FileNotFoundError as exc:
            log.warning("Background image not found: %s" % exc)
            QMessageBox.critical(self, "Earth Blocks Layout", tr("Background image not found: %s") % exc)
            return
        except Exception as exc:  # noqa: BLE001  (report it, never crash QGIS)
            log.warning("Layout creation failed: %r" % (exc,))
            QMessageBox.critical(self, "Earth Blocks Layout", "%s\n%s" % (tr("Could not create the layout"), exc))
            return
        width, height = presets.default_page_size(options.preset, options.width_mm)
        names = (dict(presets.PRESET_LABELS).get(options.preset, options.preset),
                 dict(presets.COLORS).get(options.color, options.color),
                 dict(presets.BORDERS).get(options.border, options.border))
        message = tr("Layout \"%s\" created (%s, %s, %s): %.0f x %.0f mm") % (
            (name,) + tuple(tr(n) for n in names) + (width, height))
        log.info(message)
        self.iface.messageBar().pushSuccess("Earth Blocks Layout", message)
        self.iface.openLayoutDesigner(layout)

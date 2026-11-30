# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Plugin entry point: toolbar button and Plugins-menu entry that show a docked panel."""

import os

from qgis.core import QgsSettings
from qgis.gui import QgsDockWidget
from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtGui import QIcon

try:  # Qt6: QAction is in QtGui; Qt5: in QtWidgets
    from qgis.PyQt.QtGui import QAction
except ImportError:  # pragma: no cover
    from qgis.PyQt.QtWidgets import QAction

from . import i18n
from .i18n import tr

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = os.path.join(HERE, "icon.svg")
TITLE = "Create an Earth Blocks layout"


class EarthBlocksPlugin(object):
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.toolbar = None
        self.dock = None
        self.panel = None

    def initGui(self):
        self.action = QAction(QIcon(ICON), "Earth Blocks Layout", self.iface.mainWindow())
        self.action.setToolTip(tr(TITLE))
        self.action.setCheckable(True)
        self.action.toggled.connect(self.toggle)
        i18n.add_listener(self._retranslate)
        self.toolbar = self.iface.addToolBar("Earth Blocks Layout")
        self.toolbar.setObjectName("EarthBlocksLayoutToolbar")
        self.toolbar.addAction(self.action)
        self.iface.pluginMenu().addAction(self.action)
        # right after an installation, open the panel once (QGIS has just activated the plugin)
        QTimer.singleShot(1200, self._open_after_install)

    def _open_after_install(self):
        """Opens the panel the first time the plugin runs after being installed (marker file in the plugin folder,
        which disappears when the plugin is removed or replaced)."""
        if self.action is None:
            return
        marker = os.path.join(HERE, ".opened_after_install")
        key = "EarthBlocksLayout/openedAfterInstall"
        if os.path.exists(marker):
            return
        try:
            with open(marker, "w", encoding="utf8") as f:
                f.write("1")
        except OSError:   # read-only plugin folder: remember it in the QGIS settings instead
            settings = QgsSettings()
            if settings.value(key, False, type=bool):
                return
            settings.setValue(key, True)
        self.action.setChecked(True)

    def unload(self):
        i18n.remove_listener(self._retranslate)
        if self.action is not None:
            self.iface.pluginMenu().removeAction(self.action)
            self.toolbar.removeAction(self.action)
            self.toolbar.deleteLater()
            self.toolbar = None
            if self.panel is not None:
                self.panel.disconnect_project()
            if self.dock is not None:
                self.iface.removeDockWidget(self.dock)
                self.dock.deleteLater()
            self.dock = None
            self.panel = None
            self.action = None

    def _retranslate(self):
        if self.action is not None:
            self.action.setToolTip(tr(TITLE))
        if self.dock is not None:
            self.dock.setWindowTitle(tr(TITLE))

    def _ensure_dock(self):
        if self.dock is None:
            from .dialog import EarthBlocksPanel

            self.panel = EarthBlocksPanel(self.iface)
            self.dock = QgsDockWidget(tr(TITLE), self.iface.mainWindow())
            self.dock.setObjectName("EarthBlocksLayoutDock")
            self.dock.setWindowIcon(QIcon(ICON))
            self.dock.setWidget(self.panel)
            self.panel.dock = self.dock
            self.iface.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dock)
            self.dock.visibilityChanged.connect(self._sync_action)
        return self.dock

    def _sync_action(self, visible):
        if self.action is not None:
            self.action.blockSignals(True)
            self.action.setChecked(bool(visible))
            self.action.blockSignals(False)

    def toggle(self, checked):
        dock = self._ensure_dock()
        if checked:
            self.panel.refresh_layers()
            dock.show()
            dock.raise_()
        else:
            dock.hide()

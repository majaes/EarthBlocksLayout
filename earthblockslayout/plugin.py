# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Plugin entry point: one menu entry and one toolbar button that open the dialog."""

import os

from qgis.PyQt.QtGui import QIcon

try:  # Qt6 moved QAction to QtGui
    from qgis.PyQt.QtGui import QAction
except ImportError:
    from qgis.PyQt.QtWidgets import QAction

from .i18n import tr

MENU = "Earth Blocks Layout"


class EarthBlocksPlugin(object):
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dialog = None

    def initGui(self):
        icon = QIcon(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.svg"))
        self.action = QAction(icon, tr("Create an Earth Blocks layout..."), self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addPluginToMenu(MENU, self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.action is not None:
            self.iface.removePluginMenu(MENU, self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action.deleteLater()
            self.action = None
        if self.dialog is not None:
            self.dialog.deleteLater()
            self.dialog = None

    def run(self):
        from .dialog import EarthBlocksDialog
        # Rebuilt every time so the layer lists follow the project
        self.dialog = EarthBlocksDialog(self.iface, self.iface.mainWindow())
        self.dialog.exec()

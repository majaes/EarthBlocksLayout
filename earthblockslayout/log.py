# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Writes to the QGIS message log (View > Panels > Log Messages > Earth Blocks Layout)."""

from qgis.core import Qgis, QgsMessageLog

TAG = "Earth Blocks Layout"


def info(message):
    QgsMessageLog.logMessage(str(message), TAG, Qgis.MessageLevel.Info)


def warning(message):
    QgsMessageLog.logMessage(str(message), TAG, Qgis.MessageLevel.Warning)

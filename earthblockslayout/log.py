# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Logging helper: writes to the QGIS message log (Log Messages panel > Earth Blocks Layout) and to the panel's
Log tab, through listeners."""

import time

from qgis.core import Qgis, QgsMessageLog

TAG = "Earth Blocks Layout"
_listeners = []


def add_listener(fn):
    if fn not in _listeners:
        _listeners.append(fn)


def remove_listener(fn):
    if fn in _listeners:
        _listeners.remove(fn)


def _emit(level, message):
    line = "%s  [%s] %s" % (time.strftime("%H:%M:%S"), level, message)
    for fn in list(_listeners):
        try:
            fn(line)
        except RuntimeError:
            _listeners.remove(fn)   # the widget behind the listener was deleted


def info(message):
    QgsMessageLog.logMessage(str(message), TAG, Qgis.MessageLevel.Info)
    _emit("info", message)


def warning(message):
    QgsMessageLog.logMessage(str(message), TAG, Qgis.MessageLevel.Warning)
    _emit("warning", message)

# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""English/French interface. UI strings in the code are English; FR maps them to French.

The language is chosen with the EN / FR buttons of the panel (remembered). The first time, it follows the QGIS
locale. Widgets register their texts and re-apply them through listeners when the language changes."""

from qgis.core import QgsSettings
from qgis.PyQt.QtCore import QLocale

LANGUAGES = ("en", "fr")
SETTINGS_KEY = "EarthBlocksLayout/language"
_lang = None
_listeners = []


def _default_language():
    loc = QgsSettings().value("locale/userLocale", "") or ""
    if not loc or not QgsSettings().value("locale/overrideFlag", False, type=bool):
        loc = QLocale().name()
    return "fr" if str(loc).lower().startswith("fr") else "en"


def language():
    global _lang
    if _lang is None:
        value = QgsSettings().value(SETTINGS_KEY, "")
        _lang = value if value in LANGUAGES else _default_language()
    return _lang


def set_language(code):
    """Changes the language (remembered) and notifies the subscribed widgets."""
    global _lang
    if code not in LANGUAGES or code == _lang:
        return
    _lang = code
    QgsSettings().setValue(SETTINGS_KEY, code)
    for fn in list(_listeners):
        try:
            fn()
        except RuntimeError:
            _listeners.remove(fn)   # the widget behind the listener was deleted


def add_listener(fn):
    if fn not in _listeners:
        _listeners.append(fn)


def remove_listener(fn):
    if fn in _listeners:
        _listeners.remove(fn)


def tr(text):
    return FR.get(text, text) if language() == "fr" else text


FR = {
    # panel
    "Earth Blocks Layout": "Earth Blocks Layout",
    "Create an Earth Blocks layout": "Créer une mise en page Earth Blocks",
    "Settings": "Paramètres",
    "Log": "Journal",
    "About": "À propos",
    "Create layout": "Créer la mise en page",
    "Create the layout from the current map canvas": "Crée la mise en page depuis le canevas actuel",
    "Reset": "Réinitialiser",
    "Reset all settings to their default values": "Remet tous les réglages à leurs valeurs par défaut",
    "Close": "Fermer",
    # models
    "Model": "Modèle",
    "Background colour": "Couleur du fond",
    "White": "Blanc",
    "Beige": "Beige",
    "Blue": "Bleu",
    "1 square block (landscape)": "1 bloc carré (paysage)",
    "2 square blocks (landscape)": "2 blocs carrés (paysage)",
    "3 square blocks (landscape)": "3 blocs carrés (paysage)",
    "3 square blocks (portrait)": "3 blocs carrés (portrait)",
    "4 square blocks (landscape)": "4 blocs carrés (paysage)",
    "1 round block (landscape)": "1 bloc rond (paysage)",
    "2 round blocks (landscape)": "2 blocs ronds (paysage)",
    "3 round blocks (landscape)": "3 blocs ronds (paysage)",
    "4 round blocks (landscape)": "4 blocs ronds (paysage)",
    "1 rectangular block (landscape)": "1 bloc rectangle (paysage)",
    "2 rectangular blocks (landscape)": "2 blocs rectangles (paysage)",
    "3 rectangular blocks (landscape)": "3 blocs rectangles (paysage)",
    "4 rectangular blocks (landscape)": "4 blocs rectangles (paysage)",
    "1 rectangular block (portrait)": "1 bloc rectangle (portrait)",
    "2 rectangular blocks (portrait)": "2 blocs rectangles (portrait)",
    "3 rectangular blocks (portrait)": "3 blocs rectangles (portrait)",
    "The layout \"%s\" was already created by the plugin.": "La mise en page « %s » a déjà été créée par l'extension.",
    "A layout named \"%s\" already exists.": "Une mise en page nommée « %s » existe déjà.",
    "Overwrite it, or create a new layout?": "L'écraser, ou créer une nouvelle mise en page ?",
    "Overwrite": "Écraser",
    "Support Earth Blocks Layout": "Soutenir Earth Blocks Layout",
    "Coming soon: support the development of Earth Blocks Layout": "Bientôt : soutenir le développement d'Earth Blocks Layout",
    "Fill each frame with the map (crop the canvas extent)": "Remplir chaque cadre avec la carte (recadrer l'étendue du canevas)",
    "Checked: the map fills the whole block, the canvas extent is cropped to its shape. Unchecked: the whole canvas "
    "extent is kept and wide or tall blocks show more around it.":
        "Coché : la carte remplit tout le bloc, l'étendue du canevas est recadrée à sa forme. Décoché : toute l'étendue "
        "du canevas est conservée et les blocs larges ou hauts montrent davantage autour.",
    "Create a new one": "Créer une nouvelle",
    "Cancel": "Annuler",
    # texts
    "Texts": "Textes",
    "Title": "Titre",
    "Subtitle": "Sous-titre",
    "Credits": "Crédits",
    "Map title": "Titre de la carte",
    "Subtitle text": "Sous-titre",
    "Data: ... - Made by: ...": "Données : ... - Réalisation : ...",
    # layers
    "Layers shown in each block": "Couches affichées dans chaque bloc",
    "Block %d": "Bloc %d",
    "Description": "Description",
    "General description": "Description générale",
    "Coordinate system; Data source; Made by ...; City, month year":
        "Système de coordonnées ; Source des données ; Réalisé par ... ; Ville, mois année",
    "Block %d description": "Description bloc%d",
    "Description of each block": "Description de chaque bloc",
    "Shown above each block. On the models with 4 blocks (2 x 2) it is shown to the left of the blocks of the left "
    "column and to the right of those of the right column.":
        "Affichée au-dessus de chaque bloc. Sur les modèles à 4 blocs (2 x 2), elle est affichée à gauche des blocs de "
        "la colonne de gauche et à droite de ceux de la colonne de droite.",
    "All visible layers of the project": "Toutes les couches visibles du projet",
    "Only these layers:": "Seulement ces couches :",
    # advanced
    "Advanced": "Avancé",
    "Layout name": "Nom de la mise en page",
    "Page width (mm)": "Largeur de la page (mm)",
    "default": "par défaut",
    "Extra margin around each map frame (mm)": "Marge supplémentaire autour de chaque cadre (mm)",
    # messages
    "Layout \"%s\" created (%s): %.0f x %.0f mm": "Mise en page « %s » créée (%s) : %.0f x %.0f mm",
    "Could not create the layout": "Impossible de créer la mise en page",
    "Background image not found: %s": "Image de fond introuvable : %s",
    "This QGIS cannot read WebP images, which the overlay images need (Qt WebP plugin).":
        "Ce QGIS ne sait pas lire les images WebP nécessaires aux images de fond (module Qt WebP).",
    "Save the log to a file": "Enregistrer le journal dans un fichier",
    "Copy the log to the clipboard": "Copier le journal dans le presse-papiers",
    "Clear the log": "Effacer le journal",
    "Save the log": "Enregistrer le journal",
    # updates
    "Updates from anbmng.com (optional)": "Mises à jour depuis anbmng.com (facultatif)",
    "Adds the anbmng.com plugin repository to QGIS (Plugins > Manage and Install Plugins > Settings): QGIS then "
    "tells you when a new version is available. Earth Blocks Layout sends nothing itself. Unticking removes the "
    "repository.":
        "Ajoute le dépôt de plugins anbmng.com à QGIS (Extensions > Installer/Gérer les extensions > Paramètres) : "
        "QGIS vous signale alors les nouvelles versions. Earth Blocks Layout n'envoie rien lui-même. Décocher "
        "retire le dépôt.",
    "The anbmng.com repository was added: QGIS will report new versions (reopen the plugin manager to see it)":
        "Le dépôt anbmng.com a été ajouté : QGIS signalera les nouvelles versions (rouvrez le gestionnaire "
        "d'extensions pour le voir)",
    "The anbmng.com repository was removed": "Le dépôt anbmng.com a été retiré",
}

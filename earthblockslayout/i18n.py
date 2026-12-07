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
    # model
    "Preset": "Modèle",
    "Colour theme": "Thème de couleur",
    "Beige": "Beige",
    "Blue": "Bleu",
    "Slate": "Ardoise",
    "Sage": "Sauge",
    "Pearl": "Perle",
    "1 block (landscape)": "1 bloc (paysage)",
    "2 blocks (landscape)": "2 blocs (paysage)",
    "3 blocks (landscape)": "3 blocs (paysage)",
    "3 blocks (portrait)": "3 blocs (portrait)",
    "4 blocks (landscape)": "4 blocs (paysage)",
    "1 horizontal rectangle": "1 rectangle horizontal",
    "1 vertical rectangle": "1 rectangle vertical",
    "2 horizontal rectangles": "2 rectangles horizontaux",
    "2 vertical rectangles": "2 rectangles verticaux",
    "4 horizontal rectangles": "4 rectangles horizontaux",
    "4 vertical rectangles": "4 rectangles verticaux",
    "1 rectangle + 1 square": "1 rectangle + 1 carré",
    "1 rectangle + 1 circle": "1 rectangle + 1 cercle",
    "2 rectangles + 2 squares": "2 rectangles + 2 carrés",
    "2 rectangles + 2 circles": "2 rectangles + 2 cercles",
    "1 circle": "1 cercle",
    "2 circles": "2 cercles",
    "3 circles": "3 cercles",
    "Remove the background (keep only the blocks)": "Retirer l'arrière-plan (garder seulement les blocs)",
    "The page and the paper are transparent: only the block(s) remain, ready to be exported with a transparent "
    "background.":
        "La page et le papier sont transparents : seuls le ou les blocs restent, prêts à être exportés avec un fond "
        "transparent.",
    "The layout \"%s\" was already created by the plugin.": "La mise en page « %s » a déjà été créée par l'extension.",
    "A layout named \"%s\" already exists.": "Une mise en page nommée « %s » existe déjà.",
    "Overwrite it, or create a new layout?": "L'écraser, ou créer une nouvelle mise en page ?",
    "Overwrite": "Écraser",
    "Cast a shadow": "Projeter une ombre",
    "Direction of the light: the shadow falls on the opposite side": "Direction de la lumière : l'ombre tombe du côté opposé",
    "Light from the %s": "Lumière venant du %s",
    "top": "haut",
    "top right": "haut droit",
    "right": "droit",
    "bottom right": "bas droit",
    "bottom": "bas",
    "bottom left": "bas gauche",
    "left": "gauche",
    "top left": "haut gauche",
    "Border type": "Type de bordure",
    "Translucent border": "Bordure translucide",
    "Solid border": "Bordure solide",
    "Original border": "Bordure d'origine",
    "Support Earth Blocks Layout": "Soutenir Earth Blocks Layout",
    "Coming soon: support the development of Earth Blocks Layout": "Bientôt : soutenir le développement d'Earth Blocks Layout",
    "Fill each frame with the map (crop the canvas extent)": "Remplir chaque cadre avec la carte (recadrer l'étendue du canevas)",
    "Checked: the map fills the whole block, the canvas extent is cropped to its shape. Unchecked: the whole canvas "
    "extent is kept and wide or tall blocks show more around it.":
        "Coché : la carte remplit tout le bloc, l'étendue du canevas est recadrée à sa forme. Décoché : toute l'étendue "
        "du canevas est conservée et les blocs larges ou hauts montrent davantage autour.",
    "Create a new one": "Créer une nouvelle",
    "Cancel": "Annuler",
    "Preview: the grey areas are the blocks, where your maps will show.":
        "Aperçu : les zones grises sont les blocs, où vos cartes apparaîtront.",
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
    "All visible layers of the project": "Toutes les couches visibles du projet",
    "Only these layers:": "Seulement ces couches :",
    # advanced
    "Advanced": "Avancé",
    "Layout name": "Nom de la mise en page",
    "Page width (mm)": "Largeur de la page (mm)",
    "default": "par défaut",
    "Extra margin around each map frame (mm)": "Marge supplémentaire autour de chaque cadre (mm)",
    # messages
    "A layout named \"%s\" already exists. Replace it?": "Une mise en page nommée « %s » existe déjà. La remplacer ?",
    "Layout \"%s\" created (%s, %s, %s): %.0f x %.0f mm": "Mise en page « %s » créée (%s, %s, %s) : %.0f x %.0f mm",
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

# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""English/French strings. UI strings in the code are English; the French translation follows the QGIS locale."""

from qgis.core import QgsSettings
from qgis.PyQt.QtCore import QLocale

FR = {
    "Create an Earth Blocks layout...": "Créer une mise en page Earth Blocks...",
    "Preset": "Modèle",
    "Colour theme": "Thème de couleur",
    "Beige": "Beige",
    "Blue": "Bleu",
    "1 block (landscape)": "1 bloc (paysage)",
    "2 blocks (landscape)": "2 blocs (paysage)",
    "3 blocks (landscape)": "3 blocs (paysage)",
    "3 blocks (portrait)": "3 blocs (portrait)",
    "4 blocks (landscape)": "4 blocs (paysage)",
    "Layout name": "Nom de la mise en page",
    "Page width (mm), 0 = default": "Largeur de la page (mm), 0 = par défaut",
    "Texts": "Textes",
    "Title": "Titre",
    "Subtitle": "Sous-titre",
    "Credits": "Crédits",
    "Map title": "Titre de la carte",
    "Subtitle text": "Sous-titre",
    "Data: ... - Made by: ...": "Données : ... - Réalisation : ...",
    "Block %d": "Bloc %d",
    "All visible layers of the project": "Toutes les couches visibles du projet",
    "Only these layers:": "Seulement ces couches :",
    "Starting extent": "Étendue de départ",
    "Extra margin around each map frame (mm)": "Marge supplémentaire autour de chaque cadre (mm)",
    "Create layout": "Créer la mise en page",
    "Close": "Fermer",
    "Settings": "Paramètres",
    "About": "À propos",
    "A layout named \"%s\" already exists. Replace it?": "Une mise en page nommée « %s » existe déjà. La remplacer ?",
    "Layout \"%s\" created (%s, %s): %.0f x %.0f mm": "Mise en page « %s » créée (%s, %s) : %.0f x %.0f mm",
    "Could not create the layout": "Impossible de créer la mise en page",
    "Background image not found: %s": "Image de fond introuvable : %s",
    "This QGIS cannot read WebP images, which the overlay images need (Qt WebP plugin).":
        "Ce QGIS ne sait pas lire les images WebP nécessaires aux images de fond (module Qt WebP).",
    "Report new versions in QGIS (anbmng.com plugin repository)":
        "Signaler les nouvelles versions dans QGIS (dépôt de plugins anbmng.com)",
    "Ticking this box adds the \"ANB MNG\" repository to the QGIS plugin manager. QGIS then reports new versions "
    "itself; the plugin sends no request of its own. Unticking removes it again.":
        "Cocher cette case ajoute le dépôt « ANB MNG » au gestionnaire d'extensions de QGIS. QGIS signale alors "
        "lui-même les nouvelles versions ; l'extension n'envoie aucune requête de son côté. Décocher le retire.",
    "Repository added. Open Plugins > Manage and Install Plugins to check for updates.":
        "Dépôt ajouté. Ouvrez Extensions > Installer/Gérer les extensions pour vérifier les mises à jour.",
    "The repository was already declared in QGIS; it was left unchanged.":
        "Le dépôt était déjà déclaré dans QGIS ; il n'a pas été modifié.",
    "Repository removed.": "Dépôt retiré.",
    "Version": "Version",
    "Author": "Auteur",
    "Source code and bug reports": "Code source et signalement de bogues",
    "Free software, GNU GPL v3 or later.": "Logiciel libre, GNU GPL v3 ou ultérieure.",
    "Tip: for a 3D look, put the DEM hillshade above the colour palette with the Multiply blend mode, "
    "opacity 40-60 %.":
        "Astuce : pour l'effet 3D, placez l'ombrage du MNT au-dessus de la palette de couleurs en mode de fusion "
        "« Produit », opacité 40-60 %.",
}


def language():
    loc = QgsSettings().value("locale/userLocale", "") or ""
    if not loc or not QgsSettings().value("locale/overrideFlag", False, type=bool):
        loc = QLocale().name()
    return "fr" if str(loc).lower().startswith("fr") else "en"


def tr(text):
    return FR.get(text, text) if language() == "fr" else text

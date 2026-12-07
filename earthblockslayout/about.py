# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ANABA MANGA
"""Content of the About tab (HTML, English / French)."""

import configparser
import os

REPO = "https://github.com/majaes/EarthBlocksLayout"
TRACKER = REPO + "/issues"
DOCS = REPO + "#readme"
CHANGELOG = REPO + "/blob/main/CHANGELOG.md"
ITEM_URL = "https://www.arcgis.com/home/item.html?id=226757e0ebb64354a0d084fd01d1812a#overview"
BLOG_URL = "https://www.esri.com/arcgis-blog/author/j_nelson"
LICENSE_URL = "https://www.gnu.org/licenses/gpl-3.0.html"
DEVELOPER = "ANABA MANGA"
DEVELOPER_PROFILE = "https://github.com/majaes"


def metadata():
    cfg = configparser.ConfigParser(interpolation=None)
    try:
        cfg.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "metadata.txt"), encoding="utf8")
        return dict(cfg["general"])
    except (configparser.Error, KeyError, OSError):
        return {}


def about_html(lang):
    fr = lang == "fr"

    def t(en, fr_):
        return fr_ if fr else en

    return """
<h2 style="margin-bottom:0">Earth Blocks Layout</h2>
<p style="margin-top:2px"><b>{tagline}</b> &nbsp;&mdash;&nbsp; {ver} {version}</p>
<p>{desc}</p>

<h3>{h_dev}</h3>
<p><b>{dev}</b><br>GitHub : <a href="{profile}">@majaes</a></p>

<h3>{h_links}</h3>
<ul>
<li>{l_repo} : <a href="{repo}">{repo}</a></li>
<li>{l_tracker} : <a href="{tracker}">{tracker}</a></li>
<li>{l_docs} : <a href="{docs}">README</a></li>
<li>{l_changelog} : <a href="{changelog}">CHANGELOG.md</a></li>
</ul>

<h3>{h_inspiration}</h3>
<p>{inspiration}</p>

<h3>{h_license}</h3>
<p>{license}</p>

<h3>{h_compat}</h3>
<p>{compat}</p>

<h3>{h_tip}</h3>
<p>{tip}</p>
""".format(
        tagline=t("Maps in glass blocks lying on paper", "Vos cartes dans des blocs de verre posés sur du papier"),
        ver=t("Version", "Version"),
        version=metadata().get("version", ""),
        desc=t("Builds ready-to-use print layouts (the original shapes: 1, 2, 3 or 4 blocks, in beige or blue). The maps stay normal layout maps: "
               "adjust extent, scale and layers in the Layout Designer.",
               "Crée des mises en page prêtes à l'emploi (les formes d'origine : 1, 2, 3 ou 4 blocs, en beige ou bleu). Les cartes restent des cartes "
               "de mise en page normales : réglez étendue, échelle et couches dans le Gestionnaire de mises en page."),
        h_dev=t("Developer", "Développeur"),
        dev=DEVELOPER,
        profile=DEVELOPER_PROFILE,
        h_links=t("Links", "Liens"),
        l_repo=t("Source code", "Code source"),
        repo=REPO,
        l_tracker=t("Bug reports", "Signaler un bogue"),
        tracker=TRACKER,
        l_docs=t("Documentation", "Documentation"),
        docs=DOCS,
        l_changelog=t("Changes", "Historique des versions"),
        changelog=CHANGELOG,
        h_inspiration=t("Inspiration", "Inspiration"),
        inspiration=t(
            "The Earth Blocks look is inspired by the ArcGIS Pro project <a href=\"%s\">Earth Blocks</a> by "
            "<b>John Nelson</b> (<a href=\"%s\">author page</a>). This plugin is an independent implementation, "
            "not affiliated with or endorsed by him or Esri." % (ITEM_URL, BLOG_URL),
            "Le style Earth Blocks s'inspire du projet ArcGIS Pro <a href=\"%s\">Earth Blocks</a> de "
            "<b>John Nelson</b> (<a href=\"%s\">page de l'auteur</a>). Cette extension est une implémentation "
            "indépendante, sans affiliation ni approbation de sa part ni d'Esri." % (ITEM_URL, BLOG_URL)),
        h_license=t("License", "Licence"),
        license=t("Free software, <a href=\"%s\">GNU GPL v3 or later</a>." % LICENSE_URL,
                  "Logiciel libre, <a href=\"%s\">GNU GPL v3 ou ultérieure</a>." % LICENSE_URL),
        h_compat=t("Compatibility", "Compatibilité"),
        compat=t("QGIS 3.44 and later (Qt5) and QGIS 4.x (Qt6).", "QGIS 3.44 et suivants (Qt5) et QGIS 4.x (Qt6)."),
        h_tip=t("Tip", "Astuce"),
        tip=t("For a 3D look, put the DEM hillshade above the colour palette with the Multiply blend mode, "
              "opacity 40-60 %.",
              "Pour l'effet 3D, placez l'ombrage du MNT au-dessus de la palette de couleurs en mode de fusion "
              "&laquo;&nbsp;Produit&nbsp;&raquo;, opacité 40-60 %."),
    )

# Earth Blocks Layout

Extension QGIS qui crée des **mises en page « Earth Blocks »** : vos cartes apparaissent dans des blocs arrondis, façon
verre, posés sur une feuille de papier texturée. *(English version: [README.md](README.md))*

- Modèles : 1 bloc, 2 blocs, 3 blocs, 3 blocs portrait, 4 blocs, en beige ou en bleu.
- Titre, sous-titre et crédits ; couches au choix par bloc ; les cartes démarrent sur l'étendue du canevas actuel.
- Chaque carte reste une carte de mise en page normale : étendue, échelle et couches se règlent dans le
  Gestionnaire de mises en page.
- Compatible **QGIS 3.44+ (Qt5) et QGIS 4.x (Qt6)**. Interface en français et en anglais.
- Logiciel libre, **GNU GPL v3 ou ultérieure**.

## Principe

Une image transparente (papier, ombres, reflets) est posée **par-dessus** les cartes. Elle est opaque partout sauf dans
les blocs : les cartes apparaissent à travers, avec des coins arrondis.

## Installation

- Depuis le gestionnaire d'extensions de QGIS (*Extensions > Installer/Gérer les extensions*, cocher *Afficher les
  extensions expérimentales* tant que l'extension est marquée expérimentale), ou
- télécharger `earthblockslayout-<version>.zip` sur la page des
  [Releases](https://github.com/majaes/EarthBlocksLayout/releases) puis *Installer depuis un ZIP*.

Mises à jour via le dépôt de l'auteur : dans l'onglet **À propos**, cocher *Signaler les nouvelles versions dans QGIS*.
Cela ajoute le dépôt `ANB MNG` (`https://anbmng.com/plugins.xml`) au gestionnaire d'extensions ; l'extension elle-même
n'envoie aucune requête.

## Utilisation

1. Ouvrez votre projet (MNT, ombrage, palette...) et cadrez la vue dans le canevas principal.
2. Cliquez sur le bouton Earth Blocks Layout de la barre d'outils (ou *Extensions > Earth Blocks Layout*) : un panneau s'ancre à droite (onglets Paramètres, Journal, À propos).
3. Choisissez le modèle et la couleur, saisissez les textes, choisissez éventuellement les couches de chaque bloc,
   puis *Créer la mise en page*.
4. Dans le Gestionnaire de mises en page, sélectionnez un bloc et réglez étendue / échelle / couches dans
   *Propriétés de l'objet*.

Astuce : pour l'effet 3D, placez l'ombrage du MNT au-dessus de la palette en mode de fusion *Produit*, opacité 40-60 %.

## Développement

Voir [DEVELOPMENT.md](DEVELOPMENT.md). Les changements sont dans [CHANGELOG.md](CHANGELOG.md).

## Licence

GPL-3.0-or-later, voir [LICENSE](LICENSE). Copyright (C) 2026 ANABA MANGA.

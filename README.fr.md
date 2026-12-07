# Earth Blocks Layout

**Créez des mises en page « Earth Blocks » dans QGIS** — vos cartes dans des blocs arrondis façon verre épais, posés
sur une feuille de papier texturée, en un clic, avec un aperçu en direct du modèle choisi.

![QGIS 3.44+ / 4.x](https://img.shields.io/badge/QGIS-3.44%2B%20%7C%204.x-589632?logo=qgis&logoColor=white)
![Licence : GPL v3+](https://img.shields.io/badge/licence-GPL%20v3%2B-blue)
![Version](https://img.shields.io/badge/version-0.7.0-orange)
![Langues : EN / FR](https://img.shields.io/badge/UI-English%20%7C%20Fran%C3%A7ais-lightgrey)

*[English version](README.md)*

Earth Blocks Layout crée des mises en page QGIS prêtes à l'emploi dans lesquelles vos cartes apparaissent dans des
blocs arrondis qui ressemblent à de grosses tuiles de verre posées sur du papier. Une image de fond transparente
(papier, ombres, reflets) est posée **par-dessus** les cartes : elle est opaque partout sauf dans les blocs, si bien
que chaque carte apparaît à travers, avec des coins arrondis. Chaque carte reste une carte de mise en page normale :
étendue, échelle et couches restent modifiables dans le Gestionnaire de mises en page.

## Captures d'écran

**Mises en page créées par l'extension** (terrain synthétique, à titre d'illustration) :

| 2 blocs, beige | 4 blocs, bleu |
|---|---|
| ![2 blocs, beige](docs/images/layout_2_blocs_beige.png) | ![4 blocs, bleu](docs/images/layout_4_blocs_bleu.png) |

**Les deux types de bordure**, disponibles sur chaque forme (bord de verre translucide, cadre solide) :

| Bordure translucide | Bordure solide |
|---|---|
| ![Translucide](docs/images/border_translucent.png) | ![Solide](docs/images/border_solid.png) |

**Modèles rectangulaires, mixtes et circulaires**, ici sans arrière-plan (seulement les blocs, affichés sur fond bleu) :

| Rectangles + cercles | 3 cercles |
|---|---|
| ![Mixte](docs/images/layout_mix_nobg.png) | ![Cercles](docs/images/layout_cercles_nobg.png) |

Le modèle **portrait** (3 blocs) :

![3 blocs portrait](docs/images/layout_3_blocs_portrait_beige.png)

**Le panneau ancré** (bascule français / anglais en haut) :

| Paramètres | À propos (EN) |
|---|---|
| ![Panneau](docs/images/panel_fr.png) | ![Onglet À propos](docs/images/about_en.png) |

## Fonctionnalités

- **Panneau ancré** à droite de la fenêtre QGIS, ouvert depuis le bouton de la barre d'outils ou depuis
  *Extensions ▸ Earth Blocks Layout*. Il s'ouvre aussi une fois juste après l'installation.
- **Trois types de bordure**, à choisir d'abord : un bord de verre **translucide** ou un cadre **solide** sur chaque forme, et la
  bordure **d'origine** (les toutes premières formes : cinq modèles carrés, beige et bleu).
- **Lumière et ombre** : ombres portées douces sur chaque forme, avec un **bouton circulaire** pour la direction de la lumière.
- **18 modèles** : blocs carrés (1, 2, 3, 3 portrait, 4), rectangles horizontaux ou verticaux (1, 2, 4), rectangles mixtes
  avec carrés ou cercles, et cercles (1, 2, 3), en **beige**, **bleu**, **ardoise**, **sauge** ou **perle**.
- **Aperçu en direct** de la future mise en page : vos cartes avec les couches choisies, le modèle, la couleur et les textes.
- **Retirer l'arrière-plan** pour garder seulement le ou les blocs sur une page transparente.
- **Écraser ou créer** quand une mise en page de l'extension existe déjà dans le projet.
- **Textes** : titre, sous-titre et crédits, placés au-dessus des blocs quel que soit le modèle.
- **Couches par bloc** : chaque bloc affiche toutes les couches visibles du projet, ou une sélection (un onglet par
  bloc). Les listes suivent le projet quand des couches sont ajoutées ou retirées.
- **Les cartes démarrent sur l'étendue du canevas actuel**, recadrée pour remplir chaque bloc (option dans *Avancé*) ; chacune est une carte de mise en page normale, à régler
  dans le Gestionnaire de mises en page.
- **Avancé** : nom de la mise en page (une mise en page du même nom est remplacée après confirmation), largeur de
  page, marge supplémentaire autour de chaque cadre de carte.
- **Onglet Journal** (enregistrer / copier / effacer) et bouton **Réinitialiser**.
- **Interface bilingue** (anglais, français) avec une bascule dans le panneau ; le choix est mémorisé.
- **Suit le thème QGIS** : widgets natifs de QGIS et icônes du thème uniquement.
- **Canal de mise à jour facultatif** (onglet À propos, désactivé par défaut) : ajoute le dépôt de plugins
  anbmng.com à QGIS pour qu'il signale les nouvelles versions.

## Prérequis

| Composant | Version |
|---|---|
| QGIS | 3.44 ou plus récent (LTR, Qt5), 4.x (Qt6) |
| Module d'images Qt WebP | fourni avec QGIS (les images de fond sont en WebP) |
| Python | fourni avec QGIS (aucune installation ni bibliothèque supplémentaire) |
| Testé sur | QGIS 3.44.15 et 4.0.1, Windows 11 |

## Installation

- **Depuis le dépôt officiel de plugins QGIS** (une fois publié) : *Extensions ▸ Installer/Gérer les extensions…*,
  rechercher **Earth Blocks Layout** (cocher *Afficher les extensions expérimentales* dans *Paramètres* tant que
  l'extension est marquée expérimentale).
- **Depuis un fichier ZIP** : télécharger `earthblockslayout-<version>.zip` sur la page des
  [Releases](https://github.com/majaes/EarthBlocksLayout/releases), ou le construire avec
  `python dev/build_zip.py`, puis *Extensions ▸ Installer/Gérer les extensions… ▸ Installer depuis un ZIP*.
- **Depuis les sources (Windows)** : `powershell -ExecutionPolicy Bypass -File install.ps1` copie
  `earthblockslayout` dans les profils utilisateur QGIS 3 et QGIS 4.

Redémarrez QGIS après l'installation ou la mise à jour, puis activez **Earth Blocks Layout** dans le gestionnaire
d'extensions.

**Mises à jour facultatives via le dépôt de l'auteur** : dans l'onglet **À propos**, cocher *Mises à jour depuis
anbmng.com*. Cela ajoute le dépôt `ANB MNG` (`https://anbmng.com/plugins.xml`) au gestionnaire d'extensions ;
l'extension elle-même n'envoie aucune requête.

## Utilisation

1. Ouvrez votre projet (MNT, ombrage, palette…) et cadrez la vue dans le canevas principal.
2. Ouvrez le panneau : bouton de la barre d'outils, ou *Extensions ▸ Earth Blocks Layout*.
3. Choisissez le **type de bordure** (translucide ou solide), puis le **modèle** et le **thème de couleur** ; saisissez le titre, le sous-titre et les crédits.
4. Au besoin, dans *Couches affichées dans chaque bloc*, choisissez les couches de chaque bloc (sinon toutes les
   couches visibles sont affichées).
5. Cliquez sur **Créer la mise en page** : elle s'ouvre dans le Gestionnaire de mises en page.
6. Sélectionnez un bloc et réglez son étendue, son échelle ou ses couches dans *Propriétés de l'objet* ; exportez
   comme d'habitude.

Astuce : pour l'effet 3D, placez l'ombrage du MNT au-dessus de la palette en mode de fusion *Produit*, opacité 40–60 %.

## Crédits et licence

Créé et maintenu par **ANABA MANGA** ([@majaes](https://github.com/majaes)).

**Inspiration** : le style « Earth Blocks » s'inspire du projet ArcGIS Pro
[Earth Blocks](https://www.arcgis.com/home/item.html?id=226757e0ebb64354a0d084fd01d1812a#overview) de **John Nelson** ([page de l'auteur](https://www.esri.com/arcgis-blog/author/j_nelson)). L'extension QGIS est une
implémentation indépendante, sans affiliation ni approbation de John Nelson ou d'Esri ; il n'a publié ni extension ni
code source pour ce projet. Le terrain des captures d'écran est synthétique.

Earth Blocks Layout est un logiciel libre publié sous
[licence GNU GPL v3 ou ultérieure](https://www.gnu.org/licenses/gpl-3.0.html), voir [LICENSE](LICENSE).

Questions, bogues et suggestions : utilisez le [suivi des tickets](https://github.com/majaes/EarthBlocksLayout/issues).
Voir l'[historique des versions](CHANGELOG.md) et [DEVELOPMENT.md](DEVELOPMENT.md) pour contribuer.

# Dictionnaire de recettes (page /oishinbo/ du site)

Une fiche = un fichier texte dans `oishinbo/` ou `yakitate/` (copier `_modele.txt`).
Les fichiers commençant par `_` sont ignorés. Puis : `python scripts/cuisine_vers_site.py`.
Image : la déposer dans `images/`, écrire son nom sur la ligne `image:`. Elle est réduite à 600 px.
Tout ce qui est dans `images/` est visible sur le dépôt public : n'y mettre que de petits extraits, jamais des pages.
Les scans eux-mêmes ne vont jamais sur GitHub.

## Remplir des fiches à partir de scans
Donner à Claude les pages d'un tome avec cette consigne :
> Pour chaque plat, ingrédient ou technique culinaire de ces pages, crée une fiche au format de
> `cuisine/_modele.txt`. Indique tome, chapitre et pages. Résume avec tes mots, sans recopier les
> dialogues. Pas de résumé d'histoire : les informations seulement, corrigées si besoin (note interne). Complète une fiche existante plutôt que d'en créer un doublon.
Après relecture, remplacer `statut: à vérifier` par rien (ligne vide après les deux-points).

## Noms et liens
`romaji`, `anglais`, `francais` (seulement s'il existe), `en_clair` (toujours), `autres_noms`.
`liens: identifiant, identifiant` ou `[[identifiant]]` dans le texte (identifiant = nom du fichier).
Non exportés sur le site : `note_interne`, `sources`, `verification`, `pages`, bloc « Dans le manga ».
Le dépôt reste public : ces champs se lisent sur GitHub.

## Thèmes
Grand thème : `type: thème`. Petite fiche : `theme: identifiant-du-parent` (plusieurs niveaux possibles).

## Sens littéral
`litteral:` sens mot à mot du nom d'origine, affiché entre guillemets. Étymologie incertaine : le dire.

## Recherche du site (page /oishinbo/)
Menu déroulant de recherches prêtes + barre « Rechercher » + bouton « + » pour les autres filtres. Les recherches sont définies dans `gabarit/cuisine.js` (objet `PRETS`, par manga) ; le menu se règle aussi par l'adresse (`?manga=yakitate&p=vienn`).
Elles s'appuient sur les champs des fiches, rien à ajouter en général :
- origine : `pays` (Europe, Japon, Corée, Chine, Asie hors Japon, autres) ;
- `type` : plat/fabrication, technique, ustensile, ingrédient, thème/notion ;
- étapes et durée : calculées d'après « Recette simple » (≤ 3 étapes, ≤ 4 étapes avec peu d'ingrédients, durée ≤ 30 min lue dans les étapes) : écrire les durées en minutes (« 20 minutes »), et « heure », « nuit », « jour » pour une préparation longue ;
- étiquette `insolite` : plats vraiment hors du commun (choisie à la main) ;
- étiquettes `fermentation`, `séchage`, `conservation`… : recherche « À sécher, fermenter ou conserver » ;
- Yakitate : étiquette `viennoiserie` (ou `feuilletage`) pour classer en viennoiserie, sinon pain ; étiquette `pâte de pâtisserie` pour le menu des pâtes.

## Cuissons au four
Toujours donner la chaleur statique d'abord, puis la chaleur tournante entre parenthèses (environ 20 °C de moins, durée un peu plus courte). Chaleur pulsée = tournante. Détail dans `yakitate/cuisson.txt`.

## Grandes fiches de techniques (08/12/2026)
Les petites fiches techniques d'Oishinbo ont été regroupées en cinq grandes fiches (`type: technique`), une section `###` par ancienne fiche : `poisson-decoupe`, `cuissons-et-feu`, `decoupes-et-outils`, `riz-pates-desserts`, `bouillons-et-fonds`. Les anciens identifiants sont redirigés dans les liens `[[id|nom]]`. Les techniques n'apparaissent plus dans la liste générale mais dans la recherche « Techniques » (menus déroulants). Pour une nouvelle technique, ajouter une section à l'une de ces fiches plutôt que créer une fiche. Pas encore de fiche sur la découpe de la viande : à créer en section de `decoupes-et-outils` ou en nouvelle grande fiche quand le sujet apparaîtra.

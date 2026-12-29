# Dictionnaire de recettes (page /oishinbo/ du site)

Une fiche = un fichier texte dans `oishinbo/` ou `yakitate/` (copier `_modele.txt`).
Les fichiers commençant par `_` sont ignorés. Puis : `python scripts/cuisine_vers_site.py`.
Image : la déposer dans `images/`, écrire son nom sur la ligne `image:`. Elle est réduite à 600 px.
Tout ce qui est dans `images/` est visible sur le dépôt public : n'y mettre que de petits extraits, jamais des pages.
Les scans eux-mêmes ne vont jamais sur GitHub.

## Règles de travail pour chaque tome (obligatoires)
1. **Lecture propre** : « proprement » veut dire lire le tome en entier, page par page, de la première à la dernière, en regardant chaque planche (feuilles de contact, puis agrandissement si besoin). L'OCR, la recherche de mots-clés et le survol de quelques pages ne comptent pas comme une lecture : l'OCR des bandes dessinées est mauvais et rate des scènes. Ne jamais conclure « ce n'est pas dans ce tome » sans avoir vu toutes les pages. Utiliser la table des matières (numéros de chapitres) pour vérifier qu'aucun chapitre n'a été sauté, et le noter dans la note de collecte (« lu page par page, p.1-N »).
2. **Si un tome a déjà été traité** sans cette lecture complète, le relire proprement avant de le déclarer fini.
3. **Accès à yakitate.fandom.com à trouver** : il est bloqué pour Claude en session cloud (erreur de chargement, archive.org bloqué). Pistes : Claude in Chrome (navigateur de l'utilisateur), export XML via Special:Export, pages enregistrées en PDF/HTML ou collées dans la conversation. Tant qu'il n'est pas accessible, le dire.
4. **Sources externes obligatoires** pour chaque recette : consulter, pour chaque Ja-pan et pour les pains des annexes, ces sites et reprendre leurs grammages, conseils et photos : yakitate.fandom.com, aus2usa.wordpress.com, pepperbento.wordpress.com, et le site de fans japan.nusutto.jp. Les citer dans `sources:`.
5. Les chapitres du manga ne coïncident pas avec les numéros de Ja-pan : une indication « Ja-pan n° X, chapitres Y » reçue d'ailleurs se vérifie dans le tome contenant ces chapitres.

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

## Tome et chapitre (règle)

Chaque fiche indique **tome et chapitre**. `chapitre:` contient des numéros de chapitre de la série (tome 1 = 1 à 9, tome 19 = 169 à 177), séparés par des virgules ; plusieurs tomes et chapitres possibles. Jamais de titre japonais à cet endroit.

- `chapitres/oishinbo.tsv` : tous les chapitres (tome, numéro, japonais, anglais, français, page, récit, thèmes). À compléter à chaque tome lu : la frise et la recherche viennent de là.
- `python3 scripts/cuisine_chapitres.py --ecrire` : rattache les fiches et met à jour `chapitres/fiches-sans-chapitre.md`.
- `en/<manga>/<id>.txt` : traduction anglaise facultative d'une fiche (mêmes blocs : nom, en_clair, resume, puis sections). Le bouton de langue apparaît quand le fichier existe.

`en_clair` et `resume` (français et anglais) sont des phrases : majuscule au début, point à la fin.

Les mots japonais reçoivent un lien automatique (liste `MOTS_JP` de `gabarit/cuisine.js`) : un nouveau terme doit y être ajouté avec sa fiche. La famille et le poisson proche en France sont dans `poissons.json` : y ajouter toute nouvelle fiche de poisson.

## Présentation d'une fiche (règles de Jean)

- Une fiche est une **synthèse** : on fond en un seul texte, rangé par sujet, tout ce que disent les tomes, le jeu DS et les notes de traducteurs.
  Pas de section « tome N », « Dans le manga (tome N) » ou « Notes de … » ; le texte ne dit pas qui dit quoi.
- Les images vont à leur place dans le texte : une ligne `{{nom-du-fichier}}` (sans extension, plusieurs possibles sur la ligne),
  manga et photos mêlés. Ce qui n'est pas placé tombe dans la galerie « En images ».
- Les références de chapitres sont en bas (2 visibles, le reste sous un « + » au-delà de 3).
- Le crédit est en bas de fiche : photos `mw-…` automatiquement ; notes avec l'en-tête `notes_mw: oui`.
- Pas d'agrandissement au clic des photos (elles sont petites). Les photos `mw-CCC-…` servent aussi de miniatures dans la frise.

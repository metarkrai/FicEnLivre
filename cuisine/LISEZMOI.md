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

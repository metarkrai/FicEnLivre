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
> dialogues. « Dans le manga » : seulement ce que montrent les pages. Si la recette est incomplète
> dans le manga, signale ce que tu ajoutes. Complète une fiche existante plutôt que d'en créer un doublon.
Après relecture, remplacer `statut: à vérifier` par rien (ligne vide après les deux-points).

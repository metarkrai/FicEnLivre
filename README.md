# FicEnLivre

Site de lecture généré à partir de fichiers ODT.

    scripts/   odt_vers_site.py, mesurer_odt.py, FicEnLivre-SansDoc.py
    odt/       vos livres (jamais envoyés)
    fiches/    catalogue.csv (créé au premier livre), couvertures, polices/
    docs/      site publié

## Ajouter un livre
1. `pip install pillow`
2. Mettre l'ODT dans `odt/`, lancer `python scripts/odt_vers_site.py`
3. Compléter `fiches/catalogue.csv` (surnom, genres, synopsis, pdf), relancer
4. Envoyer `docs/` et `fiches/` avec GitHub Desktop

## Publication
Settings > Pages > branche `main`, dossier `/docs`.

Les valeurs `#[Modif]` de `FicEnLivre-SansDoc.py` se remplissent sur votre PC.
Ne jamais envoyer ici cookie, identifiants Google ou chemins personnels.

## Sommaires (structure lue dans l'ODT)
Le **sommaire de l'ODT** (table des matières) fait foi : seuls ses titres entrent dans le sommaire du site,
avec sa hiérarchie (niveau 1 = arc, niveau 2 = segment / partie, niveau 3 = chapitre). Un titre absent de ce
sommaire reste dans le texte, en intertitre gras. Les titres « Chapitre N » / « Épisode N » s'affichent « N ».
Sans sommaire dans l'ODT, les titres de niveau 1 à 3 sont repris ; deux titres de groupe de suite sans texte
(Arc puis Segment) sont emboîtés. Un titre commençant par « Annexe » placé avant le dernier chapitre numéroté
reste dans son chapitre. Le script affiche un avertissement si le sommaire de l'ODT ne correspond pas au texte.

## Liens entre chapitres (spin-offs, pavés)
`fiches/liens-chapitres.csv` (`;`) : `fiction ; chapitre ; vers_fiction ; vers_chapitre ; libelle`.
fiction : nom de fichier du catalogue ; chapitre : numéro du titre (`92`), `#12` (page) ou titre exact ;
vers_chapitre peut rester vide (ouvre le sommaire). Le lien inverse est créé automatiquement.
Le chapitre affiche « À lire aussi » (à droite sur grand écran) ; la cible affiche « Retour ».

## Autres réglages
`fiches/auteurs-fictions.json` (facultatif) : `{"Fic Paderi Pavés": ["MasskoDeter", "AutreAuteur", "XXX"]}`.
Sans lui, un recueil « Collectif » reprend l'auteur principal des autres tomes de sa série + XXX.
La recherche de l'accueil ne porte que sur les titres (fictions, arcs, parties, chapitres).

## Textes libres et statuts
`fiches/introduction.html` et `fiches/pdf-imprimables.html` : texte des pages « Introduction » et « PDF imprimables ».
`fiches/infos-fictions.txt` : par fiction, statut (étiquette sur la fiche et l'accueil), liens du topic original et du sommaire
(boutons sur la fiche ; menu déroulant s'il y en a plusieurs). Mode d'emploi en tête du fichier.
Relancer `python scripts/odt_vers_site.py` après modification.

## Étiquettes des nouveaux tomes
Ne pas remplir les genres ni l'univers (étiquettes) d'un nouveau tome : le propriétaire du site s'en charge.
Se contenter de déposer le tome et de le chapitrer proprement. Ne pas retoucher les étiquettes existantes sans demande.

## Nouveautés et fictions en cours
`fiches/nouveautes.txt` alimente la page Nouveautés et les bandeaux NEW / UP de l'accueil (entrées des 3 jours
précédant la plus récente, réglage `BANDEAU_JOURS`). Les livres nouveaux ou rallongés y sont ajoutés tout seuls.
Les fictions « En cours » ont un message à la dernière page de leur dernier tome : remplir `Arrêt :` (page du topic)
et, s'il existe, `Suite :` (Google Doc) dans `fiches/infos-fictions.txt`.

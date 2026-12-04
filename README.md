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

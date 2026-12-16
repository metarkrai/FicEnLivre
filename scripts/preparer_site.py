#!/usr/bin/env python3
"""
preparer_site.py : prépare tous les ODT d'un dossier pour le site, en version compacte.

Mettre dans un même dossier : ce script, odt_vers_site.py et les .odt, puis lancer
    python preparer_site.py            (--tout : reconvertit aussi les ODT inchangés)

Résultat dans export_site/ :
    envoi/lot-01.zip...   ce qu'il faut transmettre (25 Mo par lot au plus)
    rapport.txt           bilan
    docs/, fiches/        le détail ; fiches/catalogue.csv peut être complété avant de relancer
Les images identiques d'un ODT à l'autre ne sont enregistrées qu'une fois. Les ODT ne sont
pas modifiés. Python 3.8 ou plus ; pip install pillow
"""
import json, re, sys, zipfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
SORTIE, LOT = ICI / "export_site", 25 * 1024 * 1024

def choisir():
    """Les ODT du dossier ; pour X.odt et X_images.odt, le plus récent."""
    livres = {}
    for f in sorted(ICI.glob("*.odt")):
        if f.name.startswith((".", "~")) or f.stem.lower() in ("modele", "modèle"):
            continue
        cle = re.sub(r"_images$", "", f.stem)
        if cle not in livres or f.stat().st_mtime > livres[cle].stat().st_mtime:
            livres[cle] = f
    return list(livres.values())

def empreinte(f):
    s = f.stat()
    return [s.st_size, int(s.st_mtime)]

def lots(fichiers):
    dossier = SORTIE / "envoi"
    dossier.mkdir(exist_ok=True)
    for vieux in dossier.glob("lot-*.zip"):
        vieux.unlink()
    groupes, taille = [[]], 0
    for f in fichiers:
        poids = f.stat().st_size + 200
        if groupes[-1] and taille + poids > LOT:
            groupes.append([])
            taille = 0
        groupes[-1].append(f)
        taille += poids
    for n, groupe in enumerate(groupes, 1):
        with zipfile.ZipFile(dossier / ("lot-%02d.zip" % n), "w") as z:
            for f in groupe:
                z.write(f, f.relative_to(SORTIE).as_posix(),
                        zipfile.ZIP_STORED if f.suffix == ".webp" else zipfile.ZIP_DEFLATED)
    return len(groupes)

def main():
    try:
        import odt_vers_site as site
    except ImportError as e:
        print("Il manque quelque chose :", e)
        print("odt_vers_site.py doit être à côté de ce script, et Pillow installé (pip install pillow).")
        return
    livres = choisir()
    if not livres:
        print("Aucun .odt dans", ICI)
        return
    site.RACINE, site.SITE, site.FICHES, site.ODT = SORTIE, SORTIE / "docs", SORTIE / "fiches", SORTIE / "odt"
    SORTIE.mkdir(exist_ok=True)
    suivi = SORTIE / "etat.json"
    etat = json.loads(suivi.read_text(encoding="utf-8")) if suivi.exists() else {}
    def meta(f):
        return site.SITE / "fictions" / site.slug(re.sub(r"_images$", "", f.stem)) / "meta.json"
    a_faire = [f for f in livres if "--tout" in sys.argv or etat.get(f.name) != empreinte(f) or not meta(f).exists()]
    print(len(livres), "ODT, dont", len(a_faire), "à convertir")
    for f in a_faire:
        if meta(f).exists():
            meta(f).unlink()        # réapparaît seulement si la conversion réussit
    options = ["--videos"] if "--videos" in sys.argv else []
    sys.argv = [sys.argv[0]] + [str(f) for f in a_faire] + options
    convertir = site.convertir
    def convertir_et_noter(f, catalogue):      # un livre terminé n'est pas refait si l'on interrompt
        convertir(f, catalogue)
        etat[f.name] = empreinte(f)
        suivi.write_text(json.dumps(etat, ensure_ascii=False, indent=1), encoding="utf-8")
    site.convertir = convertir_et_noter
    site.main()
    rates = [f.name for f in a_faire if not meta(f).exists()]
    for f in a_faire:
        if f.name not in rates:
            etat[f.name] = empreinte(f)
    suivi.write_text(json.dumps(etat, ensure_ascii=False, indent=1), encoding="utf-8")

    fichiers = [f for d in ("img", "couvertures", "fictions") for f in sorted((site.SITE / d).rglob("*")) if f.is_file()]
    fichiers += [f for f in (site.FICHES / "catalogue.csv", site.FICHES / "youtube.json",
                             site.FICHES / "videos-a-verifier.csv") if f.exists()]
    n = lots(fichiers)
    affichees = sum(len(re.findall(r"<img src=\"../../img/", p.read_text(encoding="utf-8")))
                    for p in site.SITE.glob("fictions/*/[0-9]*.html"))
    images = list((site.SITE / "img").rglob("*.webp"))
    mo = lambda l: sum(f.stat().st_size for f in l) / 1048576
    bilan = ["ODT dans le dossier : %d (%.0f Mo)" % (len(livres), mo(livres)),
             "Images affichées : %d ; fichiers d'images, variantes comprises : %d (%.1f Mo)" % (affichees, len(images), mo(images)),
             "À transmettre : %d lot(s), %.1f Mo, dans export_site/envoi/" % (n, mo((SORTIE / "envoi").glob("lot-*.zip")))]
    if rates:
        bilan.append("EN ÉCHEC : " + ", ".join(rates))
    (SORTIE / "rapport.txt").write_text("\n".join(bilan) + "\n", encoding="utf-8-sig")
    print("\n" + "\n".join(bilan))

if __name__ == "__main__":
    main()
    if sys.platform == "win32":
        input("Entrée pour fermer...")

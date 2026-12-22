#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Relève le nombre de pages de chaque ODT (noté par LibreOffice) dans fiches/pages.csv,
pour la page « État du projet » du site.

    python compter_pages.py "dossier des ODT" [pages.csv]

Le nom du fichier ODT doit être celui du catalogue (ex. « Fic Alter Tome 1.odt »).
"""
import csv, re, sys, zipfile
from pathlib import Path

def pages(chemin):
    try:
        with zipfile.ZipFile(chemin) as z:
            m = re.search(rb'meta:page-count="(\d+)"', z.read("meta.xml"))
        return int(m[1]) if m else 0
    except (OSError, KeyError, zipfile.BadZipFile):
        return 0

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    sortie = Path(sys.argv[2] if len(sys.argv) > 2 else "pages.csv")
    res = {}
    for f in sorted(Path(sys.argv[1]).rglob("*.odt")):
        n = pages(f)
        if n:
            res[re.sub(r"_images$", "", f.stem)] = n
        else:
            print("  pas de nombre de pages :", f.name)
    with open(sortie, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["fichier", "pages"])
        w.writerows(res.items())
    print(len(res), "ODT relevés,", sum(res.values()), "pages au total :", sortie.resolve())

if __name__ == "__main__":
    main()
    if sys.platform == "win32":
        input("Entrée pour fermer...")

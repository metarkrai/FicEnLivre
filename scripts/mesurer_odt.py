#!/usr/bin/env python3
"""Mesure le poids réel des .odt (dossier courant et sous-dossiers)."""
import hashlib, pathlib, zipfile

total = texte = 0
uniques = {}
for f in pathlib.Path('.').rglob('*.odt'):
    try:
        with zipfile.ZipFile(f) as z:
            texte += z.getinfo('content.xml').file_size
            for i in z.infolist():
                if i.filename.startswith('Pictures/'):
                    d = z.read(i)
                    uniques[hashlib.md5(d).hexdigest()] = len(d)
        total += f.stat().st_size
    except Exception as e:
        print("Ignoré :", f, e)

Mo = 1024 * 1024
print(f"ODT : {total/Mo:.0f} Mo")
print(f"Texte (XML brut) : {texte/Mo:.0f} Mo")
print(f"Images uniques : {len(uniques)}, {sum(uniques.values())/Mo:.0f} Mo")
input("Entrée pour fermer")

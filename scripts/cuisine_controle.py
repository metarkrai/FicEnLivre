#!/usr/bin/env python3
"""Contrôle des tomes lus : chapitres complets, images sur la frise, numéro de chapitre dans les fiches.
Usage (depuis la racine du dépôt) : python3 scripts/cuisine_controle.py [premier_tome=21]
Sort en erreur (code 1) s'il manque quelque chose."""
import re, sys, pathlib

C = pathlib.Path(__file__).resolve().parent.parent / "cuisine"
# tome « lu » = sa note collecte/oishinbo/tome-N.md contient « page par page »
MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 21
lus = {int(m[1]) for p in (C / "collecte" / "oishinbo").glob("tome-*.md") if (m := re.fullmatch(r"tome-(\d+)", p.stem)) and "page par page" in p.read_text(encoding="utf-8").lower()}

def table(nom):
    return [l.split("\t") for l in (C / "chapitres" / nom).read_text(encoding="utf-8").rstrip("\n").split("\n")[1:]]

chaps = {int(r[1]): r for r in table("oishinbo.tsv") if r[1].isdigit()}
tome_de = {n: int(r[0]) for n, r in chaps.items()}
erreurs = []
for t in sorted(t for t in lus if t >= MIN):
    cs = [n for n in chaps if tome_de[n] == t]
    if not cs:
        erreurs.append(f"tome {t} : aucun chapitre dans oishinbo.tsv")
    for n in cs:
        r = chaps[n] + [""] * 9
        for i, nom in ((2, "japonais"), (4, "français"), (5, "page"), (6, "récit (arc)")):
            if not r[i].strip():
                erreurs.append(f"tome {t}, ch. {n} : {nom} manquant")

avec_image = {int(r[0]) for r in table("vignettes.tsv") if (C / "images" / r[1]).is_file()}
dans_tomes = {}
for p in sorted((C / "oishinbo").glob("*.txt")):
    s = p.read_text(encoding="utf-8")
    def champ(k):
        m = re.search(rf"^{k}:(.*)$", s, re.M)
        return m[1].strip() if m else ""
    ch = [int(x) for x in re.findall(r"\d+", champ("chapitre"))]
    if ch and champ("planches"):
        avec_image.add(ch[0])
    for t in (int(x) for x in re.findall(r"\d+", champ("tome"))):
        if t >= MIN and t in lus and not any(tome_de.get(c) == t for c in ch):
            erreurs.append(f"fiche {p.stem} : tome {t} sans numéro de chapitre")

# chaque récit de la frise (ou chapitre sans récit) doit avoir au moins une image
for n, r in sorted(chaps.items()):
    t = tome_de[n]
    if t < MIN or t not in lus:
        continue
    arc = r[6] if len(r) > 6 else ""
    recit = [m for m in chaps if m == n or (arc and tome_de[m] == t and chaps[m][6] == arc)]
    if not avec_image.intersection(recit):
        erreurs.append(f"tome {t}, ch. {n} : aucune image sur la frise")

# résumés affichés (fr et en) : majuscule au début, point à la fin
for p in sorted(C.glob("oishinbo/*.txt")) + sorted(C.glob("yakitate/*.txt")) + sorted(C.glob("en/*/*.txt")):
    for k, v in re.findall(r"^(en_clair|resume):[ \t]*(\S.*?)\s*$", p.read_text(encoding="utf-8"), re.M):
        debut = re.sub(r"^\W+", "", v)
        if (debut[:1].islower() and not debut[1:2].isupper()) or not re.search(r"[.!?…][»”\")\s]*$", v):
            erreurs.append(f"{p.relative_to(C)} : {k} sans majuscule ou sans point")

print("\n".join(erreurs) if erreurs else f"Contrôle OK (tomes lus à partir de {MIN}).")
sys.exit(1 if erreurs else 0)

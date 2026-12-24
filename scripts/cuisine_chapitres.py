"""Rattache chaque fiche Oishinbo à ses chapitres et dresse la liste de ce qui manque.
Usage : python3 scripts/cuisine_chapitres.py [--ecrire]
Sources : champ « chapitre: » déjà rempli, puis pages des légendes de vignettes (tomes dont le sommaire est connu)."""
import re, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent / "cuisine"
TABLE = RACINE / "chapitres" / "oishinbo.tsv"

def champ(t, k):
    m = re.search(r"^%s:[ \t]*(.*)$" % k, t, re.M)
    return m.group(1).strip() if m else ""

def poser(t, k, v, avant):
    if re.search(r"^%s:" % k, t, re.M):
        return re.sub(r"^%s:.*$" % k, lambda m: f"{k}: {v}", t, count=1, flags=re.M)
    return re.sub(r"^%s:" % avant, lambda m: f"{k}: {v}\n{avant}:", t, count=1, flags=re.M)

def liens_des_notes(lignes):
    """Notes de collecte : le récit numéro k d'un tome, ou une ligne « (ch. N) », cite des [[fiches]]."""
    recits = {}
    for l in lignes:
        r = recits.setdefault(int(l[0]), [])
        if l[6] and (not r or r[-1][0] != l[6]):
            r.append((l[6], []))
        if l[6]:
            r[-1][1].append(int(l[1]))
    res = {}
    for p in sorted((RACINE / "collecte" / "oishinbo").glob("tome-*.md")):
        tome = int(p.stem.split("-")[1])
        for ligne in p.read_text(encoding="utf-8").split("\n"):
            ids = re.findall(r"\[\[([a-z0-9-]+)", ligne)
            if not ids or tome not in recits:
                continue
            m = re.search(r"\(ch\. (\d+)(?:-(\d+))?\)", ligne)
            k = re.match(r"(\d+)\. ", ligne)
            if m:
                cs = list(range(int(m[1]), int(m[2] or m[1]) + 1))
            elif k and int(k[1]) <= len(recits[tome]):
                cs = recits[tome][int(k[1]) - 1][1]
            else:
                continue
            for i in ids:
                res.setdefault(i, []).append((tome, cs))
    return res

def main(ecrire):
    lignes = [l.split("\t") for l in TABLE.read_text(encoding="utf-8").rstrip("\n").split("\n")[1:]]
    tome_de = {int(l[1]): int(l[0]) for l in lignes}
    debuts = {}
    for l in lignes:
        if l[5]:
            debuts.setdefault(int(l[0]), []).append((int(l[5]), int(l[1])))
    notes = liens_des_notes(lignes)
    manques, ignores = [], []
    for f in sorted((RACINE / "oishinbo").glob("*.txt")):
        t = f.read_text(encoding="utf-8")
        tomes = {int(x) for x in re.findall(r"\d+", champ(t, "tome"))}
        chap, brut = set(), champ(t, "chapitre")
        if re.fullmatch(r"[\d ,\-–]*", brut):
            for a, b in re.findall(r"(\d+)(?:\s*[-–]\s*(\d+))?", brut):
                chap |= set(range(int(a), int(b or a) + 1))
        else:
            ignores.append((f.stem, brut))
        for tome, page in re.findall(r"\bt(\d+)-[a-z0-9-]+\.jpg[^;\n]*?: p\.(\d+)", t):
            d = [c for p, c in debuts.get(int(tome), []) if p <= int(page)]
            if d:
                chap.add(d[-1])
        for tome, cs in notes.get(f.stem, []):
            if tome not in {tome_de.get(c) for c in chap}:
                chap |= set(cs)
        chap = sorted(c for c in chap if c in tome_de)
        tous = tomes | {tome_de[c] for c in chap}
        sans = sorted(tous - {tome_de[c] for c in chap})
        if sans or not tous:
            manques.append((f.stem, champ(t, "nom"), sans, chap))
        if ecrire:
            n = poser(t, "chapitre", ", ".join(map(str, chap)), "pages" if re.search(r"^pages:", t, re.M) else "resume")
            if tous:
                n = poser(n, "tome", ", ".join(map(str, sorted(tous))), "chapitre")
            if n != t:
                f.write_text(n, encoding="utf-8")
    return manques, ignores

def rapport(manques):
    sans_tome = [m for m in manques if not m[2]]
    par = {}
    for i, nom, sans, _ in manques:
        for x in sans:
            par.setdefault(x, []).append((i, nom))
    s = ["# Fiches Oishinbo sans numéro de chapitre", "",
         "Liste produite par `scripts/cuisine_chapitres.py`. Une fiche peut avoir des chapitres pour un tome et aucun pour un autre.", "",
         f"- Fiches à compléter pour au moins un tome : {len(manques) - len(sans_tome)}",
         f"- Fiches sans tome ni chapitre (jeu DS ou origine inconnue) : {len(sans_tome)}", ""]
    for x in sorted(par):
        s += [f"## Tome {x} ({len(par[x])})", ""] + [f"- {nom} (`{i}`)" for i, nom in par[x]] + [""]
    s += [f"## Sans tome ({len(sans_tome)})", ""] + [f"- {nom} (`{i}`)" for i, nom, *_ in sans_tome]
    yaki = []
    for f in sorted((RACINE / "yakitate").glob("*.txt")):
        t = f.read_text(encoding="utf-8")
        if not f.name.startswith("_") and not champ(t, "chapitre"):
            yaki.append(f"- {champ(t, 'nom')} (`{f.stem}`), tome {champ(t, 'tome') or 'inconnu'}")
    s += ["", f"## Yakitate!! Japan sans chapitre ({len(yaki)})", ""] + yaki
    return "\n".join(s) + "\n"

if __name__ == "__main__":
    ecrire = "--ecrire" in sys.argv
    manques, ignores = main(ecrire)
    r = rapport(manques)
    if ecrire:
        (RACINE / "chapitres" / "fiches-sans-chapitre.md").write_text(r, encoding="utf-8")
    print(r[:400])
    print("valeurs non numériques remplacées :", ignores)

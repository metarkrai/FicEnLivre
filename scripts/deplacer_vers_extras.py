#!/usr/bin/env python3
"""
deplacer_vers_extras.py : déplace d'un tome les pages qui ne sont ni un chapitre ni un bonus (spoils, droits de réponse,
résultats de tirage, pavés...) vers le tome extra de la fiction, rattachées au chapitre (ou bonus) qui les suit.

  python scripts/deplacer_vers_extras.py          (depuis la racine du dépôt ; à faire AVANT construire_paves.py)

Écrit fiches/paves/ajouts/<tome extra>.csv (titre ; chapitre ; origine) lu par construire_paves.py, qui range ensuite
ces pages au début du groupe de leur chapitre. Sans danger à relancer : un tome déjà nettoyé est laissé tel quel.
"""
import csv, difflib, html, re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import odt_vers_site as S
import retoucher_bl0op as R

# tome à nettoyer -> tome extra
TOMES = {"fic-bl0op-tome-5": "fic-bl0op-speciaux"}
CHAPITRE = re.compile(r"^(?:Chapitre \d+|[IVXLC]+)\s*:")
VALEURS = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def entier(r):
    t = 0
    for i, c in enumerate(r):
        v = VALEURS[c]
        t += -v if i + 1 < len(r) and VALEURS[r[i + 1]] > v else v
    return t


def reference(titre):
    """« Chapitre 99 : ... » -> « Chapitre 99 » ; « XXV : ... » -> « Chapitre BONUS #25 »."""
    m = re.match(r"^Chapitre (\d+)", titre)
    return "Chapitre " + m[1] if m else "Chapitre BONUS #%d" % entier(titre.split(":")[0].strip())


def propre(h):
    """Texte d'une page sans balises, sans caractères invisibles (filigrane des copies du forum), en minuscules."""
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    return " ".join(re.sub("[\u200b-\u200f\u2060\ufeff]", "", t).lower().split())


def invisibles(h):
    return len(re.findall("[\u200b-\u200f\u2060\ufeff]", html.unescape(h)))


def images(h):
    return re.findall(r'<img[^>]*src="([^"]+)"', h)


def meme_page(a, b):
    ta, tb = propre(a), propre(b)
    if not ta and not tb:
        return images(a) == images(b)
    return bool(ta and tb) and difflib.SequenceMatcher(None, ta, tb, autojunk=False).quick_ratio() > .9 \
        and difflib.SequenceMatcher(None, ta, tb, autojunk=False).ratio() > .9


def retirer_doublons(extra, titres, catalogue):
    """Une page déplacée qui existe déjà dans le tome extra (même message, repris du classeur) n'y est gardée qu'une fois :
    la version la plus propre (sans caractères invisibles), à défaut la dernière."""
    meta, chs = R.lire(extra)
    cles = {S.slug(x).replace("-", "") for x in titres}
    sortir = set()
    for i, c in enumerate(chs):
        if S.slug(c["titre"]).replace("-", "") not in cles or i in sortir:
            continue
        for j in range(len(chs)):
            if j == i or j in sortir or not meme_page("".join(c["html"]), "".join(chs[j]["html"])):
                continue
            garde_i = invisibles("".join(c["html"])) <= invisibles("".join(chs[j]["html"]))
            sortir.add(j if garde_i else i)
            if not garde_i:
                break
    if not sortir:
        return 0
    chs = [c for k, c in enumerate(chs) if k not in sortir]
    S.ecrire_pages(extra, meta["fichier"], meta["titre"], meta["couverture"], chs, meta["fiche"]["avatar"],
                   meta["fiche"]["police"], catalogue[meta["fichier"]])
    return len(sortir)


def main():
    catalogue = S.lire_catalogue()
    for tome, extra in TOMES.items():
        meta, chs = R.lire(tome)
        hors = [i for i, c in enumerate(chs) if not CHAPITRE.match(c["titre"])]
        if not hors:
            print(tome, ": rien à déplacer")
            continue
        ajouts = []
        for i in hors:
            suite = next((c for c in chs[i + 1:] if CHAPITRE.match(c["titre"])), None)
            if not suite:
                print("  ! pas de chapitre après", chs[i]["titre"], ": laissé dans le tome")
                continue
            ajouts.append((i, chs[i], reference(suite["titre"])))
        if not ajouts:
            continue
        # tome extra : les pages s'ajoutent à la fin (construire_paves.py les range)
        m2, chs2 = R.lire(extra)
        for _, c, _ in ajouts:
            c["groupes"] = []
            chs2.append(c)
        S.ecrire_pages(extra, m2["fichier"], m2["titre"], m2["couverture"], chs2, m2["fiche"]["avatar"],
                       m2["fiche"]["police"], catalogue[m2["fichier"]])
        pris = {i for i, _, _ in ajouts}
        reste = [c for i, c in enumerate(chs) if i not in pris]
        S.ecrire_pages(tome, meta["fichier"], meta["titre"], meta["couverture"], reste, meta["fiche"]["avatar"],
                       meta["fiche"]["police"], catalogue[meta["fichier"]])
        dossier = S.FICHES / "paves" / "ajouts"
        dossier.mkdir(parents=True, exist_ok=True)
        f = dossier / (extra + ".csv")
        anciens = list(csv.reader(open(f, encoding="utf-8-sig"), delimiter=";"))[1:] if f.exists() else []
        with open(f, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["titre", "chapitre", "origine"])
            w.writerows(anciens + [(c["titre"], ref, meta["fichier"]) for _, c, ref in ajouts])
        for _, c, ref in ajouts:
            print("  ", c["titre"], "->", ref)
    for extra in set(TOMES.values()):
        f = S.FICHES / "paves" / "ajouts" / (extra + ".csv")
        if f.exists():
            titres = [l["titre"] for l in csv.DictReader(open(f, encoding="utf-8-sig", newline=""), delimiter=";")]
            n = retirer_doublons(extra, titres, catalogue)
            print(extra, ":", n, "page(s) en double retirée(s) du tome extra")


if __name__ == "__main__":
    main()

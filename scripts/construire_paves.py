#!/usr/bin/env python3
"""
construire_paves.py : relie les « tomes extras » (pavés, oracles, théories des lecteurs) aux chapitres de la fiction.

  python scripts/construire_paves.py "Sommaires remaniés.xlsx"      (depuis la racine du dépôt)

Le classeur est celui de remanier_sommaires.py : une feuille « <Nom> - spéciaux » par fiction, avec
    A = titre du message, B = lien, D = chapitre auquel le rattacher (« Chapitre 90 », « Chapitre 12.1 »,
        « Chapitre BONUS #5 », un titre exact, ou « (fin du livre) »).
Les messages des feuilles sont dans l'ordre des pages du tome extra (page 1 = avant-propos, puis une page par message).

Résultat : fiches/paves/<slug du tome extra>.csv  (séparateur ;)
    pave ; fiction ; chapitre ; titre
    pave     = numéro de page dans le tome extra
    fiction  = nom de fichier (catalogue) de la fiction qui reçoit le pavé
    chapitre = numéro de page du chapitre dans cette fiction
    titre    = titre du message (contrôle) ; libellé du chapitre dans la colonne suivante pour relecture
et fiches/sommaires/<slug>.json (groupes) pour que le sommaire du tome extra soit rangé par chapitre.
Un tome extra qui a un fichier fiches/paves/<slug>.csv n'est pas affiché sur l'accueil, ni dans les listes
(auteurs, univers, genres, PDF) : on y accède depuis la fiche et depuis les chapitres de la fiction.
Les cas non résolus sont listés à la fin et laissés vides dans le fichier (à compléter à la main).
"""
import csv, difflib, json, re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import odt_vers_site as S

# feuille du classeur -> (tome extra, fictions qui reçoivent les pavés, dans l'ordre de lecture)
FICTIONS = {
    "Soul Society - spéciaux": ("Fic Bl0op - spéciaux", [f"Fic Bl0op - Tome {i}" for i in range(1, 6)]),
    "Crim 2 - spéciaux": ("Crim 2 - spéciaux", ["Crim 2"]),
}
ROMAINS = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def romain(n):
    s = ""
    for v, r in ROMAINS:
        while n >= v:
            s, n = s + r, n - v
    return s


def norme(t):
    return re.sub(r"\W+", "", S.slug(str(t))).lower()


def charger(nom):
    meta = json.loads((S.SITE / "fictions" / S.slug(nom) / "meta.json").read_text(encoding="utf-8"))
    pages = {}
    for e in meta["fiche"]["sommaire"]:
        h = (S.SITE / "fictions" / meta["slug"] / f"{e['n']}.html").read_text(encoding="utf-8")
        pages[e["n"]] = re.sub(r"<[^>]+>", "\n", re.search(r"<main>(.*?)</main>", h, re.S).group(1))
    return meta, pages


class Chapitres:
    """Retrouve la page d'un chapitre (« Chapitre 90 », « Chapitre 5.1 », « BONUS #5 ») dans les fictions réceptrices."""

    def __init__(self, noms):
        self.noms, self.entrees, self.textes = noms, [], {}
        for nom in noms:
            meta, pages = charger(nom)
            for e in meta["fiche"]["sommaire"]:
                self.entrees.append((nom, e))
                self.textes[(nom, e["n"])] = pages[e["n"]]

    def trouver(self, ref):
        """(fiction, n, libellé) ou None."""
        ref = " ".join(str(ref or "").replace("\xa0", " ").split())
        if not ref:
            return None
        if "fin du livre" in ref.lower():
            nom, e = self.entrees[-1]
            return nom, e["n"], "fin du livre"
        m = re.match(r"^chapitre\s+bonus\s*(?:#|n°|n)?\s*(\d+)$", ref, re.I)
        if m:
            cle = "bonus" + romain(int(m[1])).lower()
            for nom, e in self.entrees:
                if re.match(r"^(?:bonus\s+)?" + romain(int(m[1])) + r"\s*:", e["titre"], re.I):
                    return nom, e["n"], e["titre"]
            return None
        m = re.match(r"^chapitre\s+(\d+)(?:\.\d+)?$", ref, re.I)
        if m:
            n = int(m[1])
            for nom, e in self.entrees:           # 1) page dont le titre est ce chapitre
                if e["num"] == str(n):
                    return nom, e["n"], e["titre"]
            cherche = re.compile(r"^\s*chapitre\s+%d\s*(?::|$)" % n, re.I | re.M)
            for nom, e in self.entrees:           # 2) intertitre « CHAPITRE N » dans le texte d'une page
                if cherche.search(self.textes[(nom, e["n"])]):
                    return nom, e["n"], e["titre"] + " (intertitre « Chapitre %d »)" % n
            avant = [(nom, e) for nom, e in self.entrees if e["num"].isdigit() and int(e["num"]) < n]
            if avant:                             # 3) le dernier chapitre numéroté qui précède
                nom, e = avant[-1]
                return nom, e["n"], e["titre"] + " (chapitre %d absent du sommaire : précédent)" % n
            return None
        for nom, e in self.entrees:               # titre exact
            if norme(e["titre"]) == norme(ref) or norme(e["court"]) == norme(ref):
                return nom, e["n"], e["titre"]
        for nom, e in self.entrees:               # titre qui contient le texte (« BONUS : LA RECETTE DE LA CARBONARA »)
            if len(norme(ref)) > 8 and norme(ref) in norme(e["titre"]):
                return nom, e["n"], e["titre"]
        return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    import openpyxl
    wb = openpyxl.load_workbook(sys.argv[1])
    catalogue = S.lire_catalogue()
    (S.FICHES / "paves").mkdir(parents=True, exist_ok=True)
    (S.FICHES / "sommaires").mkdir(parents=True, exist_ok=True)
    for feuille, (extra, receveurs) in FICTIONS.items():
        if feuille not in wb.sheetnames:
            print("feuille absente :", feuille)
            continue
        lignes = [r for r in wb[feuille].iter_rows(values_only=True) if r and r[0]]
        meta, _ = charger(extra)
        es = meta["fiche"]["sommaire"]
        if len(es) != len(lignes) + 1:
            print(f"! {extra} : {len(es)} pages pour {len(lignes)} lignes de la feuille")
        rc = Chapitres(receveurs)
        sortie, inconnus, ecarts = [], [], []
        for ligne, e in zip(lignes, es[1:]):
            if difflib.SequenceMatcher(None, norme(ligne[0]), norme(e["titre"])).ratio() < 0.6:
                ecarts.append((e["n"], e["titre"], ligne[0]))
            r = rc.trouver(ligne[3] if len(ligne) > 3 else "")
            if not r:
                inconnus.append((e["n"], e["titre"], ligne[3]))
            fic, n, lib = r or ("", "", "")
            sortie.append((e["n"], fic, n, e["titre"], lib, str(ligne[3] or "")))
        f = S.FICHES / "paves" / (meta["slug"] + ".csv")
        with open(f, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["pave", "fiction", "chapitre", "titre", "libelle_du_chapitre", "reference_du_classeur"])
            w.writerows(sortie)
        print(f"{f.relative_to(S.RACINE)} : {len(sortie)} pavés, {len(inconnus)} sans chapitre")
        for x in ecarts:
            print("  titre différent de la feuille : page %s « %s » / feuille « %s »" % x)
        for x in inconnus:
            print("  NON RÉSOLU : page %s « %s » (colonne D : %r)" % x)
        approx = [s for s in sortie if "absent" in s[4] or "intertitre" in s[4]]
        for s in approx:
            print("  approximatif : page %s « %s » -> %s p.%s : %s" % (s[0], s[3], s[1], s[2], s[4]))
        groupes(meta, sortie, rc)


def etiquette(ref):
    """« Chapitre BONUS #5 » -> « Bonus V » ; « Chapitre 5.1 » reste tel quel ; un titre reste un titre."""
    ref = " ".join(str(ref).split())
    m = re.match(r"^chapitre\s+bonus\s*(?:#|n°|n)?\s*(\d+)$", ref, re.I)
    if m:
        return "Bonus " + romain(int(m[1]))
    return ref if ref and "fin du livre" not in ref.lower() else "Fin du livre"


def groupes(meta, sortie, rc):
    """Sommaire du tome extra rangé par chapitre d'accueil : un groupe « Chapitre 90 » par chapitre."""
    marques, prec = [{"n": 1, "debut": meta["fiche"]["sommaire"][0]["titre"], "niveaux": []}], None
    for n, fic, c, titre, _, ref in sortie:
        if (fic, c, ref) != prec:
            marques.append({"n": n, "debut": titre, "niveaux": [etiquette(ref) or "Sans chapitre"]})
            prec = (fic, c, ref)
    cfg = {"source": "classeur de correspondance (construire_paves.py)", "groupes": marques,
           "titres": [norme(e["titre"]) for e in meta["fiche"]["sommaire"]]}
    (S.FICHES / "sommaires" / (meta["slug"] + ".json")).write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

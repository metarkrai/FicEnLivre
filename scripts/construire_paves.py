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
Les messages intitulés « Citation… » étaient postés avant le message de leur chapitre : ils sont rattachés au chapitre
précédent, et les pages du tome extra sont rangées dans cet ordre (réécrites une seule fois ; relancer sans danger).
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
CITATION = re.compile(r"^citations?\b", re.I)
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

    def est_chapitre(self, e):
        return e["num"].isdigit() or bool(re.match(r"^[IVXLC]+\s*:", e["titre"]))

    def precedent(self, fic, n):
        """Le chapitre (numéroté ou bonus) qui précède la page n de la fiction, dans l'ordre de lecture ; (fic, n, libellé)."""
        i = next(k for k, (nom, e) in enumerate(self.entrees) if nom == fic and e["n"] == n)
        for nom, e in reversed(self.entrees[:i]):
            if self.est_chapitre(e):
                return nom, e["n"], e["titre"]
        return fic, n, self.entrees[i][1]["titre"]

    def rang(self, fic, n):
        return next(k for k, (nom, e) in enumerate(self.entrees) if nom == fic and e["n"] == n)

    def etiquette_chapitre(self, fic, n):
        e = next(e for nom, e in self.entrees if nom == fic and e["n"] == n)
        return "Chapitre " + e["num"] if e["num"].isdigit() else "Bonus " + e["titre"].split(":")[0].strip()

    def trouver(self, ref):
        """(fiction, n, libellé) ou None."""
        ref = " ".join(str(ref or "").replace("\xa0", " ").split())
        if not ref:
            return None
        if "fin du livre" in ref.lower():
            # les annexes de fin de tome (dictionnaire, références poétiques, grimoire) ne comptent pas comme fin du livre
            nom, e = next((x for x in reversed(self.entrees) if x[1]["titre"] not in ("Dictionnaire", "Références poétiques", "Grimoire")), self.entrees[-1])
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
        fa = S.FICHES / "paves" / "ajouts" / (meta["slug"] + ".csv")
        n_excel = len(lignes)
        if fa.exists():        # pages déplacées d'un tome vers le tome extra (deplacer_vers_extras.py)
            ajouts = list(csv.DictReader(open(fa, encoding="utf-8-sig", newline=""), delimiter=";"))
            deja = {norme(l["titre"]) for l in ajouts}       # la ligne du classeur est remplacée par la page déplacée
            lignes = [r for r in lignes if norme(r[0]) not in deja]
            n_excel = len(lignes)
            lignes += [(l["titre"], None, None, l["chapitre"]) for l in csv.DictReader(open(fa, encoding="utf-8-sig", newline=""), delimiter=";")]
        if len(es) != len(lignes) + 1:
            print(f"! {extra} : {len(es)} pages pour {len(lignes)} lignes (feuille + ajouts)")
        rc = Chapitres(receveurs)
        cibles = []
        for ligne in lignes:
            r = rc.trouver(ligne[3] if len(ligne) > 3 else "")
            ref = str(ligne[3] or "")
            if r and CITATION.match(str(ligne[0]).strip()):      # les citations étaient postées AVANT le message du chapitre :
                r = rc.precedent(r[0], r[1])                     # elles vont au chapitre précédent
                ref = rc.etiquette_chapitre(r[0], r[1])
            cibles.append((r, ref))
        # ordre des pages du tome extra : par chapitre ; au début du groupe les pages déplacées d'un tome (ajouts), à la fin les citations
        est_citation = lambda i: bool(CITATION.match(str(lignes[i][0]).strip()))
        def cle(i):
            return (rc.rang(cibles[i][0][0], cibles[i][0][1]) if cibles[i][0] else 10 ** 6, est_citation(i), i < n_excel, i)
        ordre = sorted(range(len(lignes)), key=cle)
        # état actuel des pages : ordre du classeur, ordre final, ou ordre final du classeur seul + ajouts à la suite
        intermediaire = sorted(range(n_excel), key=cle) + list(range(n_excel, len(lignes)))
        titres_pages = [norme(e["titre"]) for e in es[1:]]
        rapport = lambda c: [difflib.SequenceMatcher(None, norme(lignes[i][0]), x).ratio() for i, x in zip(c, titres_pages)]
        proche = lambda c: sum(r > .6 for r in rapport(c))
        # on départage les ordres par la ressemblance exacte des titres (les derniers ajouts changent peu de choses)
        # ordre actuel lu directement sur les titres : chaque page prend la ligne qui lui ressemble le plus (sans doublon)
        paires = sorted(((difflib.SequenceMatcher(None, norme(lignes[i][0]), x).ratio(), k, i)
                         for k, x in enumerate(titres_pages) for i in range(len(lignes))), reverse=True)
        pris_i, pris_k, lu = set(), set(), {}
        for r, k, i in paires:
            if r > .6 and i not in pris_i and k not in pris_k:
                lu[k] = i
                pris_i.add(i)
                pris_k.add(k)
        lu_ordre = [lu[k] for k in range(len(titres_pages))] if len(lu) == len(titres_pages) == len(lignes) else None
        candidats = [c for c in (ordre, intermediaire, list(range(len(lignes))), lu_ordre) if c]
        actuel = max(candidats, key=lambda c: (proche(c), sum(rapport(c))))
        if proche(actuel) < .9 * len(lignes):
            actuel = None
        if actuel is None:
            print(f"! {extra} : l'ordre des pages ne correspond ni au classeur ni à l'ordre final : rien n'est changé, vérifier à la main")
            continue
        if actuel != ordre:
            pos = {i: k for k, i in enumerate(actuel)}
            reordonner(extra, meta, [pos[i] for i in ordre])
            meta, _ = charger(extra)
            es = meta["fiche"]["sommaire"]
        lignes = [lignes[i] for i in ordre]
        cibles = [cibles[i] for i in ordre]
        sortie, inconnus, ecarts = [], [], []
        for (ligne, e), (r, ref) in zip(zip(lignes, es[1:]), cibles):
            if difflib.SequenceMatcher(None, norme(ligne[0]), norme(e["titre"])).ratio() < 0.6:
                ecarts.append((e["n"], e["titre"], ligne[0]))
            if not r:
                inconnus.append((e["n"], e["titre"], ligne[3]))
            fic, n, lib = r or ("", "", "")
            sortie.append((e["n"], fic, n, e["titre"], lib, ref))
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


def reordonner(extra, meta, ordre):
    """Réécrit les pages du tome extra dans le nouvel ordre (page 1 = avant-propos reste en tête)."""
    import retoucher_bl0op as R
    meta, chs = R.lire(meta["slug"])
    chs = [chs[0]] + [chs[1 + i] for i in ordre]
    S.ecrire_pages(meta["slug"], meta["fichier"], meta["titre"], meta["couverture"], chs, meta["fiche"]["avatar"],
                   meta["fiche"]["police"], S.lire_catalogue()[meta["fichier"]])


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

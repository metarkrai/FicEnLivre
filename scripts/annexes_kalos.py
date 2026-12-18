#!/usr/bin/env python3
"""
annexes_kalos.py : annexes « Dictionnaire », « Références poétiques » et « Grimoire » de Soul Society.

  python scripts/annexes_kalos.py          (depuis la racine du dépôt ; relancer sans danger)
  puis : python scripts/construire_paves.py "<classeur>.xlsx" ; python scripts/odt_vers_site.py

Données : fiches/annexes/dictionnaire.json et grimoire.json (chaque entrée porte le tome de sa première apparition ;
tome None = jamais trouvé dans le texte : seulement dans les versions complètes) ; les références poétiques sont plus bas.
 - fin de chaque tome N (1 à 5) : trois pages cumulatives = ce qui apparaît dans les tomes 1..N (tome 5 = tout) ;
   tome 2 : les pages « Dictionnaire » et « Références poétiques » de l'auteur sont remplacées, « Grimoire » s'y ajoute ;
 - tome extra (Fic Bl0op - spéciaux) : « GRIMOIRE » remplacé par la version complète, « Dictionnaire » et
   « Références poétiques » complets ajoutés (rattachés au dernier chapitre par fiches/paves/ajouts/).
"""
import csv, html, json, re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import odt_vers_site as S
import retoucher_bl0op as R

TOMES = {n: f"fic-bl0op-tome-{n}" for n in range(1, 6)}
EXTRA = "fic-bl0op-speciaux"
TITRES = ("Dictionnaire", "Références poétiques", "Grimoire")
ANNEXES = S.FICHES / "annexes"
STICKER_REFS = '<img src="../../img/1f/1f24113ffa24022d.webp" loading="lazy" alt="" width="136" height="102" data-sf="../../img/1f/1f24113ffa24022d-sf.webp" style="width:4.636em">'

# (auteur, [(poème, tome de première apparition ou None)], note éventuelle) ; ordre de lecture de l'auteur, les ajouts s'y glissent
REFS = [
    ("Marie de France", [("Le Lai du chèvrefeuille", 1)], ""),
    ("Rutebeuf", [("La Complainte", 1)], ""),
    ("Christine de Pisan", [("Je chante par couverture...", None), ("Je ne sais comment je dure...", 1)], ""),
    ("François Villon", [("Ballade des pendus", 5)], ""),
    ("Clément Marot", [("Plus ne suis ce que j'ai été", None), ("Amour, tu as été mon maître", 2), ("Petite épître au roi", 3)], ""),
    ("Joachim du Bellay", [("Heureux qui, comme Ulysse...", 2)], ""),
    ("Pernette du Guillet", [("Si ne suis telle que fus hier...", 2)], ""),
    ("Jean de La Fontaine", [("Le Loup et l'Agneau", 5)], ""),
    ("Marceline Desbordes-Valmore", [("Élégies", 2)], "Note du narrateur : il semble que l'auteur ait un faible pour cette personne."),
    ("Gérard de Nerval", [("El Desdichado", 1), ("Fantaisie", 1)], ""),
    ("Alfred de Vigny", [("La Mort du loup", 1), ("Moïse", None)], ""),
    ("Victor Hugo", [("Demain, dès l'aube...", 4), ("Je ne songeais pas à Rose...", 5), ("Fonction du poète", 5)], ""),
    ("Théophile Gautier", [("Premier sourire du printemps", 4), ("L'Art", 4)], ""),
    ("Charles Baudelaire", [("L'Invitation au voyage", 1), ("Spleen", 2), ("Le Serpent qui danse", 2), ("Élévation", 3),
                            ("L'Ennemi", 4), ("L'Albatros", 4), ("À une Madone", 4), ("Correspondances", 4), ("Le Chat", 5)], ""),
    ("Paul Verlaine", [("Mon rêve familier", 3), ("Il pleure dans mon cœur...", None), ("Charleroi", 4)], ""),
    ("Stéphane Mallarmé", [("L'Azur", 4)], ""),
    ("Edmond Haraucourt", [("Rondel de l'adieu", 3)], ""),
    ("Guillaume Apollinaire", [("Le Pont Mirabeau", 1)], ""),
    ("Blaise Cendrars", [("Partir", 5)], ""),
    ("Jules Supervielle", [("Vivre encore", None)], ""),
    ("Paul Éluard", [("La Courbe de tes yeux...", 3), ("Dit de la force et de l'amour", None), ("Le Phénix", None), ("Liberté", 2)], ""),
    ("Philippe Soupault", [("Rien", None)], ""),
    ("Robert Desnos", [("J'ai tant rêvé de toi...", None)], ""),
]
# paragraphes de l'auteur : coupures avant ces auteurs
COUPURES = {"Marceline Desbordes-Valmore", "Gérard de Nerval"}


def e(t):
    return html.escape(t, quote=True)


def page_dictionnaire(jusque):
    d = json.loads((ANNEXES / "dictionnaire.json").read_text(encoding="utf-8"))
    lignes = [x["html"] for x in d["entrees"] if jusque is None or (x["tome"] is not None and x["tome"] <= jusque)]
    return f'<p>{d["sticker"]}</p>\n<p><span class="i">{d["intro"]}</span></p>\n<p>' + "<br>".join(lignes) + "</p>\n"


def page_references(jusque):
    paras, cour = [], []
    for auteur, poemes, note in REFS:
        ps = [p for p, t in poemes if jusque is None or (t is not None and t <= jusque)]
        if not ps:
            continue
        if auteur in COUPURES and cour:
            paras.append(cour)
            cour = []
        cour.append(f'<span class="g">{e(auteur)}</span> - {e(", ".join(ps))}' + (f'<br><span class="i">{e(note)}</span>' if note else ""))
    paras.append(cour)
    intro = "Sans manquer de respect à l'autrice du Carnet Noir, il convient de rendre hommage aux poètes et poétesses cités par l'auteur."
    return f'<p>{STICKER_REFS}</p>\n<p><span class="i">{e(intro)}</span></p>\n' + "\n".join("<p>" + "<br>".join(p) + "</p>" for p in paras) + "\n"


def page_grimoire(jusque):
    g = json.loads((ANNEXES / "grimoire.json").read_text(encoding="utf-8"))
    return "\n".join(x["html"] for x in g if x["tome"] == 0 or jusque is None or x["tome"] <= jusque) + "\n"


PAGES = {"Dictionnaire": page_dictionnaire, "Références poétiques": page_references, "Grimoire": page_grimoire}


def chapitre(titre, corps):
    return {"titre": titre, "niveau": 3, "html": [corps], "groupes": [], "images": []}


def ecrire(slug, meta, chs, catalogue):
    S.ecrire_pages(slug, meta["fichier"], meta["titre"], meta["couverture"], chs, meta["fiche"]["avatar"],
                   meta["fiche"]["police"], catalogue[meta["fichier"]])


def main():
    catalogue = S.lire_catalogue()
    for n, slug in TOMES.items():
        meta, chs = R.lire(slug)
        noms = [c["titre"] for c in chs]
        nouveaux = {t: chapitre(t, PAGES[t](None if n == max(TOMES) else n)) for t in TITRES}   # dernier tome = version complète
        for t in TITRES:                       # pages déjà là (de l'auteur, ou d'une exécution précédente) : remplacées sur place
            if t in noms:
                chs[noms.index(t)] = nouveaux.pop(t)
        if "Grimoire" in nouveaux and "Références poétiques" in noms:
            chs.insert(noms.index("Références poétiques") + 1, nouveaux.pop("Grimoire"))
        chs += [nouveaux[t] for t in TITRES if t in nouveaux]
        ecrire(slug, meta, chs, catalogue)
        print(f"tome {n} : {len(chs)} pages (annexes cumulatives jusqu'au tome {n})")
    # tome extra : versions complètes
    meta, chs = R.lire(EXTRA)
    noms = [c["titre"] for c in chs]
    i = next(k for k, t in enumerate(noms) if t.strip().lower() == "grimoire")
    chs[i]["html"] = [page_grimoire(None)]
    ajoutes = []
    for t in ("Dictionnaire", "Références poétiques"):
        c = chapitre(t, PAGES[t](None))
        if t in noms:
            chs[noms.index(t)] = c
        else:
            chs.append(c)
            ajoutes.append(t)
    ecrire(EXTRA, meta, chs, catalogue)
    f = S.FICHES / "paves" / "ajouts" / (EXTRA + ".csv")
    lignes = list(csv.reader(open(f, encoding="utf-8-sig"), delimiter=";"))[1:] if f.exists() else []
    connus = {l[0] for l in lignes}
    lignes += [(t, "Chapitre 104", "Annexes Kalos") for t in ("Dictionnaire", "Références poétiques") if t not in connus]
    with open(f, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["titre", "chapitre", "origine"])
        w.writerows(lignes)
    print("tome extra : grimoire complet remplacé ;", len(ajoutes), "page(s) ajoutée(s)")


if __name__ == "__main__":
    main()

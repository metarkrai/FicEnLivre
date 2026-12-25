"""Construit le dictionnaire de recettes (docs/oishinbo/) à partir des fiches de cuisine/.
Usage : python scripts/cuisine_vers_site.py      (pip install pillow seulement s'il y a des images)"""
import hashlib, json, re, shutil
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
FICHES, SITE = RACINE / "cuisine", RACINE / "docs" / "oishinbo"
MANGAS = {"oishinbo": "Oishinbo", "yakitate": "Yakitate!! Japan"}   # dossier : titre de l'onglet
LISTES = ("familles", "etiquettes", "pays", "saveur", "saison", "conservation")

def lire(p):
    tete, *blocs = re.split(r"^## +", p.read_text(encoding="utf-8-sig"), flags=re.M)
    r = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in tete.splitlines() if ":" in l)}
    if not r.get("nom"):
        raise SystemExit(f"{p} : ligne « nom: » manquante")
    for k in ("note_interne", "sources", "verification", "pages", "tome_jeu_ds"):
        r.pop(k, None)
    for k in LISTES + ("liens",):
        r[k] = [x.strip() for x in r.get(k, "").split(",") if x.strip()]
    for k in ("tome", "episode"):
        r[k] = [x.strip() for x in r.get(k, "").split(",") if x.strip()]
    r["sections"] = {b.split("\n", 1)[0].strip(): b.partition("\n")[2].strip() for b in blocs}
    r["sections"].pop("Dans le manga", None)
    r["id"] = p.stem
    r["tome"] = [str(n) for n in nombres(",".join(r["tome"]))]
    r["chap"] = nombres(r.get("chapitre", "")) if re.match(r"\s*\d", r.get("chapitre", "")) else []
    en = anglais(p.parent.name, p.stem)
    if en:
        r["en"] = en
    return r

def nombres(texte):
    """« 1, 3-5 » → [1, 3, 4, 5]"""
    n = set()
    for a, b in re.findall(r"(\d+)(?:\s*[-–]\s*(\d+))?", texte):
        n |= set(range(int(a), int(b or a) + 1))
    return sorted(n)

def table_chapitres(cle):
    """cuisine/chapitres/<manga>.tsv : une ligne par chapitre."""
    p = FICHES / "chapitres" / f"{cle}.tsv"
    if not p.is_file():
        return []
    tete, *lignes = p.read_text(encoding="utf-8").rstrip("\n").split("\n")
    champs = ("tome", "n", "ja", "en", "fr", "page", "arc", "themes", "episode")
    res = []
    for l in lignes:
        r = dict(zip(champs, l.split("\t")))
        r["tome"], r["n"] = int(r["tome"]), int(r["n"])
        r.pop("page"), r.pop("episode")
        res.append(r)
    return res

def anglais(cle, ident):
    """Traduction facultative : cuisine/en/<manga>/<id>.txt (nom, en_clair, resume, puis sections)."""
    p = FICHES / "en" / cle / f"{ident}.txt"
    if not p.is_file():
        return None
    tete, *blocs = re.split(r"^## +", p.read_text(encoding="utf-8-sig"), flags=re.M)
    r = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in tete.splitlines() if ":" in l)}
    r["sections"] = {b.split("\n", 1)[0].strip(): b.partition("\n")[2].strip() for b in blocs}
    return r

def vignette(nom):
    """Convertit une image de cuisine/images/ en webp gris léger ; une même source ne donne qu'un fichier."""
    src = FICHES / "images" / nom
    if not src.is_file():
        print(f"  image introuvable : {src}")
        return ""
    from PIL import Image
    couleur = nom.startswith("ds-")      # photos du jeu DS : on garde la couleur
    im = Image.open(src).convert("RGB" if couleur else "L")
    im.thumbnail((480, 480))
    cible = SITE / "img" / f"{empreinte(src)}.webp"
    cible.parent.mkdir(parents=True, exist_ok=True)
    im.save(cible, "WEBP", quality=70 if couleur else 68, method=6)
    return f"img/{cible.name}"

def image(r):
    nom = r.pop("image", "")
    if nom:
        r["image"] = vignette(nom)

def planches(r):
    """planches: fichier.jpg | légende ; fichier2.jpg | légende"""
    liste = []
    for x in r.pop("planches", "").split(";"):
        nom, _, legende = (v.strip() for v in x.partition("|"))
        src = vignette(nom) if nom else ""
        if src:
            liste.append({"src": src, "legende": legende})
    r["planches"] = liste
    if r.get("en"):     # légendes anglaises : « legendes: a | b | c », dans l'ordre des planches
        brut = r["en"].pop("legendes", "")
        # les légendes vides gardent leur place : « | b | » = 3 images
        leg = [x.strip() for x in brut.split("|")] if brut else []
        if leg and len(leg) != len(liste):
            print(f"  légendes anglaises : {len(leg)} pour {len(liste)} images ({r['id']})")
        for p, l in zip(liste, leg):
            if l:
                p["en"] = l

def empreinte(p):
    return hashlib.sha1(p.read_bytes()).hexdigest()[:8]

def main():
    SITE.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(SITE / "img", ignore_errors=True)
    donnees = []
    for cle, titre in MANGAS.items():
        fiches = [lire(p) for p in sorted((FICHES / cle).glob("*.txt")) if not p.name.startswith("_")]
        for r in fiches:
            image(r)
            planches(r)
        ids = {r["id"] for r in fiches}
        for r in fiches:
            if r.get("theme") and r["theme"] not in ids:
                print(f"  thème inconnu dans {r['id']} : {r['theme']}")
                r["theme"] = ""
            cites = re.findall(r"\[\[([^\]|]+)", " ".join(r["sections"].values()))
            r["liens"] = list(dict.fromkeys(r["liens"] + cites))
            for x in [x for x in r["liens"] if x not in ids]:
                print(f"  lien inconnu dans {r['id']} : {x}")
            r["liens"] = [x for x in r["liens"] if x in ids and x != r["id"]]
        donnees.append({"cle": cle, "titre": titre, "recettes": fiches, "chapitres": table_chapitres(cle)})
        print(f"{titre} : {len(fiches)} fiches")
    (SITE / "donnees.js").write_text("const MANGAS=" + json.dumps(donnees, ensure_ascii=False) + ";\n", encoding="utf-8")
    termes = FICHES / "en" / "termes.json"
    with (SITE / "donnees.js").open("a", encoding="utf-8") as f:
        f.write("const TERMES_EN=" + (termes.read_text(encoding="utf-8").strip() if termes.is_file() else "{}") + ";\n")
    for n in ("langue.js", "menu.js", "cuisine.css", "cuisine.js", "frise.js", "dossiers.js", "dossiers-donnees.js", "glossaire.js", "quiz.js", "quiz-donnees.js"):
        shutil.copy(FICHES / "gabarit" / n, SITE / n)
    # vignettes de passage (frise et dossiers) : cuisine/chapitres/vignettes.tsv
    lignes = (FICHES / "chapitres" / "vignettes.tsv").read_text(encoding="utf-8").strip().split("\n")[1:]
    vig = []
    for ligne in lignes:
        ch, fichier, fiche, legende, dossier = (ligne.split("\t") + [""])[:5]
        src = vignette(fichier)
        if src:
            vig.append({"ch": int(ch), "src": src, "fiche": fiche, "legende": legende, "dossier": dossier})
        else:
            print("vignette absente :", fichier)
    with (SITE / "dossiers-donnees.js").open("a", encoding="utf-8") as f:
        f.write("const VIGNETTES=" + json.dumps(vig, ensure_ascii=False) + ";\n")
    # anglais des dossiers et du quiz : remplace le français quand la langue est l'anglais
    for donnee, source, code in (("dossiers-donnees.js", "dossiers.json", "for(const d of DOSSIERS){const e=DOSSIERS_EN[d.id];if(!e)continue;const{srcn,...t}=e;Object.assign(d,t);if(srcn)d.sources=d.sources.map((s,i)=>[srcn[i]||s[0],s[1]])}"),
                                 ("quiz-donnees.js", "quiz.json", "if(QUIZ_EN.length===QUIZ.length)QUIZ.forEach((q,i)=>Object.assign(q,QUIZ_EN[i]))")):
        nom = "DOSSIERS_EN" if source == "dossiers.json" else "QUIZ_EN"
        with (SITE / donnee).open("a", encoding="utf-8") as f:
            f.write(f"\nconst {nom}=" + (FICHES / "en" / source).read_text(encoding="utf-8") + f";\nif(typeof LANGUE!=='undefined'&&LANGUE==='en'){{{code}}}\n")
    for nom_page in ("index.html", "frise.html", "dossiers.html", "glossaire.html", "quiz.html"):
        page = (FICHES / "gabarit" / nom_page).read_text(encoding="utf-8")
        for n in ("../assets/style.css", "cuisine.css", "langue.js", "donnees.js", "menu.js", "cuisine.js", "frise.js", "dossiers.js", "dossiers-donnees.js", "glossaire.js", "quiz.js", "quiz-donnees.js"):
            if f'"{n}"' in page:
                page = page.replace(f'"{n}"', f'"{n}?v={empreinte(SITE / n)}"')
        (SITE / nom_page).write_text(page, encoding="utf-8")

if __name__ == "__main__":
    main()

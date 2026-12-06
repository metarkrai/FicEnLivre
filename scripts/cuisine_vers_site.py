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
    for k in ("note_interne", "sources", "verification", "pages"):
        r.pop(k, None)
    for k in LISTES + ("liens",):
        r[k] = [x.strip() for x in r.get(k, "").split(",") if x.strip()]
    for k in ("tome", "episode"):
        r[k] = [x.strip() for x in r.get(k, "").split(",") if x.strip()]
    r["sections"] = {b.split("\n", 1)[0].strip(): b.partition("\n")[2].strip() for b in blocs}
    r["sections"].pop("Dans le manga", None)
    r["id"] = p.stem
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
        donnees.append({"cle": cle, "titre": titre, "recettes": fiches})
        print(f"{titre} : {len(fiches)} fiches")
    (SITE / "donnees.js").write_text("const MANGAS=" + json.dumps(donnees, ensure_ascii=False) + ";\n", encoding="utf-8")
    for n in ("cuisine.css", "cuisine.js", "quiz.js", "quiz-donnees.js", "quiz.html"):
        shutil.copy(FICHES / "gabarit" / n, SITE / n)
    page = (FICHES / "gabarit" / "index.html").read_text(encoding="utf-8")
    for n in ("../assets/style.css", "cuisine.css", "donnees.js", "cuisine.js"):
        page = page.replace(f'"{n}"', f'"{n}?v={empreinte(SITE / n)}"')
    (SITE / "index.html").write_text(page, encoding="utf-8")

if __name__ == "__main__":
    main()

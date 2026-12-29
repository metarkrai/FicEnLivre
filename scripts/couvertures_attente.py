#!/usr/bin/env python3
"""
couvertures_attente.py : couvertures « d'attente » dessinées (même gabarit que les couvertures de Soul Society) pour les fictions
qui n'ont pas de vraie couverture : titre de la fiction dans un panneau coloré, avatar de l'auteur, auteur, genres, logo.
La couleur du panneau change d'une fiction à l'autre ; les tomes d'une même série gardent la même couleur et
portent un bandeau « TOME N ».

  python scripts/couvertures_attente.py        (depuis la racine du dépôt ; relancer sans danger)

Écrit fiches/couvertures-attente/<slug>.webp pour chaque ligne de fiches/catalogue.csv dont la colonne « couverture »
vaut couvertures-attente/<slug>.webp (la vraie couverture du livre, quand il en aura une, prend le pas sur celle-ci).
L'avatar vient de docs/assets/catalogue.js (AUTEURS).
"""
import csv, json, re, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import couvertures_tomes as C

RACINE = C.RACINE
# (panneau, bordure, accent, crème) : tons soutenus, un jeu par fiction ou série
PALETTES = [
    ((22, 40, 43), (23, 117, 124), (242, 106, 128), (242, 230, 196)),     # sarcelle (Soul Society)
    ((24, 32, 66), (58, 92, 168), (244, 184, 72), (240, 232, 214)),       # marine
    ((66, 22, 38), (158, 52, 78), (248, 196, 150), (246, 232, 220)),      # bordeaux
    ((24, 54, 40), (62, 128, 86), (244, 200, 96), (238, 236, 208)),       # forêt
    ((48, 28, 68), (118, 72, 162), (255, 170, 190), (240, 230, 244)),     # prune
    ((40, 38, 42), (214, 106, 40), (255, 190, 110), (246, 234, 214)),     # anthracite et orange
    ((60, 38, 24), (160, 102, 56), (240, 200, 120), (246, 236, 214)),     # brun
    ((20, 46, 80), (36, 140, 172), (255, 150, 120), (236, 240, 240)),     # bleu nuit et cyan
    ((52, 30, 30), (190, 70, 60), (250, 214, 150), (248, 234, 224)),      # brique
    ((34, 36, 58), (96, 104, 170), (170, 226, 214), (236, 238, 248)),     # ardoise
]
EMOJIS = re.compile("[\U00010000-\U0010ffff\u2300-\u23ff\u2600-\u27bf\u2b00-\u2bff\ufe0f\u200d]")


def melange(a, b, t):
    return tuple(round(x * (1 - t) + y * t) for x, y in zip(a, b))


def ajuste(d, texte, maxi, mini, graisse, largeur):
    for taille in range(maxi, mini - 1, -1):
        f = C.police(taille, graisse)
        if d.textlength(texte, font=f) <= largeur:
            return f
    return C.police(mini, graisse)


def dessiner(titre, auteur, genres, avatar, palette, tome=None):
    panneau, bord, accent, creme = palette
    fond = melange((238, 243, 238), bord, .06)
    im = Image.new("RGB", (500, 750), bord)
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, 487, 737), fill=fond)
    d.rectangle((26, 26, 473, 318), fill=panneau)
    bas = 236 if tome else 300                      # le bandeau TOME N occupe le bas du panneau
    mot = re.sub(r" ([!?:;»])", "\u00a0\\1", EMOJIS.sub("", titre).replace("  ", " ").strip())
    for taille in (44, 40, 36, 32, 29, 26, 24, 22, 20):
        f = C.police(taille, 800)
        lignes = textwrap.wrap(mot, max(10, int(425 / (taille * 0.56))))
        if len(lignes) * (taille + 10) <= bas - 46 and all(d.textlength(l, font=f) <= 430 for l in lignes):
            break
    haut = 26 + (bas - 26 - len(lignes) * (taille + 10)) / 2 + 3
    for l in lignes:
        C.centre(d, haut, l, f, (255, 255, 255))
        haut += taille + 10
    if tome:
        d.line((120, 246, 380, 246), fill=accent, width=2)
        C.centre(d, 252, "TOME %s" % tome.upper(), C.police(50, 800), creme)
    else:
        d.line((190, 300, 310, 300), fill=accent, width=2)
    cx, cy = 145, 345
    d.ellipse((cx - 5, cy - 5, cx + 215, cy + 215), fill=bord)
    if avatar and (RACINE / avatar).exists():
        av = Image.open(RACINE / avatar).convert("RGB").resize((210, 210), Image.LANCZOS)
        masque = Image.new("L", (210, 210), 0)
        ImageDraw.Draw(masque).ellipse((0, 0, 209, 209), fill=255)
        im.paste(av, (cx, cy), masque)
    else:
        d.ellipse((cx, cy, cx + 210, cy + 210), fill=panneau)
        fi = C.police(120, 800)
        ini = auteur[0].upper()
        d.text((cx + (210 - d.textlength(ini, font=fi)) / 2, cy + 22), ini, font=fi, fill=creme)
    texte = "par " + auteur
    C.centre(d, 572, texte, ajuste(d, texte, 30, 16, 700, 440), panneau)
    g = [x.strip() for x in genres.split(",") if x.strip()]
    lignes_g = textwrap.wrap(" · ".join(g), 46)[:2]
    for k, l in enumerate(lignes_g):
        C.centre(d, 616 + k * 20 - (len(lignes_g) - 1) * 4, l, C.police(16, 600), (86, 104, 105))
    logo = RACINE / "fiches" / "logo.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA")
        lg.thumbnail((56, 56))
        im.paste(lg, ((500 - lg.width) // 2, 676), lg)
    return im


def main():
    lignes = list(csv.DictReader(open(RACINE / "fiches" / "catalogue.csv", encoding="utf-8-sig"), delimiter=";"))
    js = (RACINE / "docs" / "assets" / "catalogue.js").read_text(encoding="utf-8")
    auteurs = json.loads(re.search(r"const AUTEURS=(\{.*?\});\nconst SPINOFFS", js, re.S)[1])
    series, palette_de = [], {}
    sortie = RACINE / "fiches" / "couvertures-attente"
    sortie.mkdir(exist_ok=True)
    for l in lignes:
        if not (l["couverture"] or "").startswith("couvertures-attente/"):
            continue
        m = re.match(r"^(.*?)\s*[–-]\s*Tome\s+(\d+|extra)\s*$", l["titre"])
        titre, tome = (m[1], m[2]) if m else (l["titre"], None)
        serie = (l["auteur"], titre if tome else l["fichier"])
        if serie not in palette_de:
            palette_de[serie] = PALETTES[len(palette_de) % len(PALETTES)]
        av = auteurs.get(l["auteur"], {}).get("avatar")
        nom = Path(l["couverture"]).name
        dessiner(titre, l["auteur"], l["genres"], "docs/" + av if av else None, palette_de[serie], tome).save(sortie / nom, quality=88)
        print(nom, "|", titre[:45], "| tome", tome)


if __name__ == "__main__":
    main()

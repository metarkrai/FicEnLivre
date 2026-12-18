#!/usr/bin/env python3
"""
couvertures_tomes.py : couvertures dessinées (500x750, même gabarit que « 24h pour se DÉPUCELER ») pour les tomes
d'une série qui n'ont pas encore de vraie couverture : titre de la série, numéro du tome, titre du tome,
avatar de l'auteur, auteur, genres, logo.

  python scripts/couvertures_tomes.py          (depuis la racine du dépôt)

Écrit fiches/couvertures/<slug>.webp ; la colonne « couverture » de fiches/catalogue.csv doit valoir
couvertures/<slug>.webp (le script de conversion la reprend sans reconvertir l'ODT).
"""
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf"
FOND, ENCRE, CREME, ROSE, MER = (238, 243, 238), (22, 40, 43), (242, 230, 196), (242, 106, 128), (23, 117, 124)

SERIES = [
    {"ligne1": "CÉLESTIN À LA", "ligne2": "SOUL SOCIETY", "auteur": "Bl0op", "avatar": "docs/img/av/Bl0op.webp",
     "genres": "Fiction à choix · Fantastique · Action",
     "tomes": [("fic-bl0op-tome-1", 1, "Vous ne serez plus jamais seul"),
               ("fic-bl0op-tome-2", 2, "La Mort et ses dieux"),
               ("fic-bl0op-tome-3", 3, "Miracles de Noël"),
               ("fic-bl0op-tome-4", 4, "Les Voies du Narrateur sont impénétrables"),
               ("fic-bl0op-tome-5", 5, "")]},
]


def police(taille, graisse=700):
    f = ImageFont.truetype(FONT, taille)
    try:
        f.set_variation_by_axes([graisse, 100])
    except Exception:
        pass
    return f


def centre(d, y, texte, f, fill, largeur=500):
    w = d.textlength(texte, font=f)
    d.text(((largeur - w) / 2, y), texte, font=f, fill=fill)


def couverture(s, n, sous_titre):
    im = Image.new("RGB", (500, 750), MER)
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, 487, 737), fill=FOND)
    d.rectangle((26, 26, 473, 318), fill=ENCRE)
    centre(d, 44, s["ligne1"], police(36, 700), (255, 255, 255))
    centre(d, 90, s["ligne2"], police(52, 800), ROSE)
    d.line((120, 164, 380, 164), fill=CREME, width=2)
    centre(d, 174, "TOME %d" % n, police(64, 800), CREME)
    y = 252
    if sous_titre:
        lignes = textwrap.wrap(sous_titre, 30)[:2]
        f = police(22 if len(lignes) == 1 else 21, 600)
        y = 262 if len(lignes) == 1 else 252
        for l in lignes:
            centre(d, y, l, f, (255, 255, 255))
            y += 28
    av = Image.open(RACINE / s["avatar"]).convert("RGB").resize((210, 210), Image.LANCZOS)
    masque = Image.new("L", (210, 210), 0)
    ImageDraw.Draw(masque).ellipse((0, 0, 209, 209), fill=255)
    cx, cy = 145, 345
    d.ellipse((cx - 5, cy - 5, cx + 215, cy + 215), fill=MER)
    im.paste(av, (cx, cy), masque)
    centre(d, 572, "par " + s["auteur"], police(30, 700), ENCRE)
    centre(d, 614, s["genres"], police(17, 600), (86, 104, 105))
    logo = RACINE / "fiches" / "logo.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA")
        lg.thumbnail((80, 80))
        im.paste(lg, ((500 - lg.width) // 2, 648), lg)
    return im


def main():
    dest = RACINE / "fiches" / "couvertures"
    dest.mkdir(exist_ok=True)
    for s in SERIES:
        for slug, n, sous in s["tomes"]:
            couverture(s, n, sous).save(dest / (slug + ".webp"), quality=88)
            print(slug)


if __name__ == "__main__":
    main()

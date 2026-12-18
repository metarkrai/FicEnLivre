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


def couverture_simple(titre, auteur, genres, avatar=None, bandeau=None, ligne1=None, ligne2=None):
    """Couverture d'une fiction sans numéro de tome : titre dans le panneau sombre (ou série + bandeau « TOME EXTRA »),
    avatar de l'auteur (à défaut une pastille avec son initiale), auteur, genres, logo."""
    im = Image.new("RGB", (500, 750), MER)
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, 487, 737), fill=FOND)
    d.rectangle((26, 26, 473, 318), fill=ENCRE)
    if ligne1:
        centre(d, 44, ligne1, police(36, 700), (255, 255, 255))
        centre(d, 90, ligne2, police(52, 800), ROSE)
        d.line((120, 164, 380, 164), fill=CREME, width=2)
        centre(d, 186, bandeau, police(58, 800), CREME)
    else:
        for taille in (40, 36, 32, 28, 25, 22):
            f = police(taille, 800)
            lignes = textwrap.wrap(titre, max(12, int(430 / (taille * 0.58))))
            if len(lignes) * (taille + 10) <= 250:
                break
        y = 172 - len(lignes) * (taille + 10) / 2 + 20
        for l in lignes:
            centre(d, y, l, f, ROSE if l is lignes[0] and len(lignes) > 2 else (255, 255, 255))
            y += taille + 10
    cx, cy = 145, 345
    d.ellipse((cx - 5, cy - 5, cx + 215, cy + 215), fill=MER)
    if avatar and (RACINE / avatar).exists():
        av = Image.open(RACINE / avatar).convert("RGB").resize((210, 210), Image.LANCZOS)
        masque = Image.new("L", (210, 210), 0)
        ImageDraw.Draw(masque).ellipse((0, 0, 209, 209), fill=255)
        im.paste(av, (cx, cy), masque)
    else:
        d.ellipse((cx, cy, cx + 210, cy + 210), fill=ENCRE)
        f = police(120, 800)
        ini = auteur[0].upper()
        w = d.textlength(ini, font=f)
        d.text((cx + (210 - w) / 2, cy + 22), ini, font=f, fill=CREME)
    centre(d, 572, "par " + auteur, police(30 if len(auteur) < 16 else 24, 700), ENCRE)
    centre(d, 614, genres, police(17, 600), (86, 104, 105))
    logo = RACINE / "fiches" / "logo.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA")
        lg.thumbnail((80, 80))
        im.paste(lg, ((500 - lg.width) // 2, 648), lg)
    return im


AUTRES = [
    ("fic-pension-almaroy", "Vous êtes déjà venu à la pension Almaroy ?", "PubliusOvidius", "Fiction à choix · Humour", "fiches/avatars/PubliusOvidius.webp", {}),
    ("crim-2-brigade", "Quelqu’un sait où est passée la brigade de Célestin Chancla ?", "PubliusOvidius", "Fiction à choix · Policier · Enquête", "fiches/avatars/PubliusOvidius.webp", {}),
    ("fic-entretien-d-embauche", "Bonjour madame, je viens pour un entretien d'embauche", "Brad_Delsonne", "Fiction à choix · Humour", "fiches/avatars/Brad_Delsonne.webp", {}),
    ("crim-2-brigade-extra", "Quelqu’un sait où est passée la brigade de Célestin Chancla ?", "PubliusOvidius", "Fiction à choix · Policier · Enquête", "fiches/avatars/PubliusOvidius.webp",
     {"ligne1": "CRIM 2", "ligne2": "LA BRIGADE", "bandeau": "TOME EXTRA"}),
    ("fic-bl0op-speciaux", "Célestin à la Soul Society", "Bl0op", "Fiction à choix · Fantastique · Action", "docs/img/av/Bl0op.webp",
     {"ligne1": "CÉLESTIN À LA", "ligne2": "SOUL SOCIETY", "bandeau": "TOME EXTRA"}),
]


def main():
    dest = RACINE / "fiches" / "couvertures"
    dest.mkdir(exist_ok=True)
    for s in SERIES:
        for slug, n, sous in s["tomes"]:
            couverture(s, n, sous).save(dest / (slug + ".webp"), quality=88)
            print(slug)
    for slug, titre, auteur, genres, avatar, serie in AUTRES:
        couverture_simple(titre, auteur, genres, avatar, **serie).save(dest / (slug + ".webp"), quality=88)
        print(slug)


if __name__ == "__main__":
    main()

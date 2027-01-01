#!/usr/bin/env python3
"""Images « à agrandir » : affichées en taille sticker pendant la lecture, avec un petit +, et au clic à la taille
qu'elles ont dans l'ODT (même part de la largeur du texte).

fiches/agrandissables.txt :
    nom-de-la-fic                      -> toutes ses images affichées plus grandes qu'un sticker
    nom-de-la-fic  nom-de-l-image      -> en plus, une image précise restée petite (nom du fichier, sans .webp)
    nom-de-la-fic  -nom-de-l-image     -> jamais de + sur cette image
    nom-de-la-fic  =nom-de-l-image     -> + sur les seules images ainsi listées (séries de photos), à leur taille de l'ODT

Image ratée : déposer sa version en grand dans fiches/images-en-grand/<nom-de-la-fic>/ (nom de fichier libre).
La petite image ressemblante est retrouvée dans la fiction et remplacée.

Usage : python3 scripts/agrandissables.py   (relancé aussi à la fin de odt_vers_site.py ; sans risque de doublon)
"""
import hashlib, io, re
from pathlib import Path
from PIL import Image

RACINE = Path(__file__).resolve().parent.parent
HAUTEUR = 3.583      # hauteur d'un sticker, en em
# zone de texte du modèle : page A4 21 cm, marges 2,3 et 1,3 cm = 17,4 cm, soit en em à 11,3 pt
LARGEUR_TEXTE = 17.4 * 72 / 2.54 / 11.3
# tailles de grandes_images.py : 2 ou 3,3 stickers (9,558 ou 15,771 em), ou la zone de texte moins 1 cm
GRAND_FORCE = 15.771     # image restée petite dans l'ODT, ou fournie dans images-en-grand : 3,3 stickers
BALISE = re.compile(r'<img src="\.\./\.\./img/[0-9a-f]{2}/([0-9a-f]{16})[^"]*"[^>]*>')

def part(em):
    """Largeur agrandie, en pourcentage de la zone de texte."""
    # en dessous de 20 em, taille liée au texte (comme dans l'ODT) : en %, elle devient minuscule sur téléphone
    if em < 20:
        return "min(100%%, %.2fem)" % em
    return "%.1f%%" % min(100, 100 * em / LARGEUR_TEXTE)

def marquer(balise, nom, forcees):
    if "data-grand" in balise or " class=" in balise:
        return balise
    l, h = re.search(r' width="(\d+)"', balise), re.search(r' height="(\d+)"', balise)
    em = re.search(r' style="width:([\d.]+)em"', balise)
    if not (l and h and em):
        return balise
    l, h, em = int(l[1]), int(h[1]), float(em[1])
    seules = any(f.startswith("=") for f in forcees)
    if "-" + nom in forcees or (seules and "=" + nom not in forcees):
        return balise
    if nom in forcees:
        grand = part(GRAND_FORCE)
    elif seules or em * h / l > 5:
        grand = part(em)
    else:
        return balise
    petit = min(HAUTEUR * l / h, 6.5, em)
    return balise.replace(em_style(balise), ' data-grand="%s" style="width:%.3fem"' % (grand, petit))

def em_style(balise):
    return re.search(r' style="width:[\d.]+em"', balise)[0]

def empreinte(source):
    with Image.open(source) as im:
        im = im.convert("RGBA")
        fond = Image.new("RGBA", im.size, "white")
        fond.alpha_composite(im)
        return fond.convert("RGB").resize((24, 24), Image.BOX).tobytes()

def remplacer(racine, dossier, fichier):
    """Remplace dans la fiction la petite version d'une image par la grande, repliée avec un +."""
    data = fichier.read_bytes()
    try:
        modele = empreinte(io.BytesIO(data))
    except Exception:
        print("agrandissables : ce n'est pas une image :", fichier.name)
        return
    cle = hashlib.sha1(data).hexdigest()[:16]
    rel = f"{cle[:2]}/{cle}.webp"
    with Image.open(io.BytesIO(data)) as im:
        im = im.convert("RGBA" if im.mode in ("P", "RGBA", "LA") else "RGB")
        im.thumbnail((1600, 1600))
        L, H = im.size
        cache, nb, deja = {}, 0, 0
        for page in dossier.glob("[0-9]*.html"):
            texte = page.read_bytes().decode("utf-8")
            def change(m):
                nonlocal nb, deja
                nom = re.search(r'src="\.\./\.\./img/([^"]+)"', m[0])[1]
                if nom not in cache:
                    ref = empreinte(racine / "docs" / "img" / nom)
                    cache[nom] = sum(abs(x - y) for x, y in zip(ref, modele)) / len(modele) < 9
                if not cache[nom] or " class=" in m[0]:
                    return m[0]
                if "data-grand" in m[0]:
                    deja += 1
                    return m[0]
                nb += 1
                return (f'<img src="../../img/{rel}" loading="lazy" alt="" width="{L}" height="{H}" '
                        f'data-grand="{part(GRAND_FORCE)}" style="width:{min(HAUTEUR * L / H, 6.5):.3f}em">')
            debut, fin = texte.find("<main"), texte.find("</main>")
            if debut < 0 or fin < 0:
                continue
            neuf = texte[:debut] + BALISE.sub(change, texte[debut:fin]) + texte[fin:]
            if neuf != texte:
                dest = racine / "docs" / "img" / rel
                if not dest.exists():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    im.save(dest, "WEBP", quality=80)
                page.write_bytes(neuf.encode("utf-8"))
    print("agrandissables :", fichier.name, ":", nb, "image(s) remplacée(s)" if nb or deja else ": aucune image ressemblante")

def appliquer(racine=RACINE):
    liste = racine / "fiches" / "agrandissables.txt"
    if not liste.exists():
        return
    fics = {}
    for ligne in liste.read_text(encoding="utf-8-sig").splitlines():
        mots = ligne.split()
        if mots and not mots[0].startswith("#"):
            fics.setdefault(mots[0], set()).update(m.removesuffix(".webp").removesuffix("-sf").removesuffix("-r") for m in mots[1:])
    for fic, forcees in fics.items():
        dossier = racine / "docs" / "fictions" / fic
        if not dossier.is_dir():
            print("agrandissables : fiction introuvable :", fic)
            continue
        for fichier in sorted(f for f in (racine / "fiches" / "images-en-grand" / fic).glob("*") if f.suffix.lower() != ".txt"):
            remplacer(racine, dossier, fichier)
        total = 0
        for page in dossier.glob("[0-9]*.html"):
            texte = page.read_bytes().decode("utf-8")
            debut, fin = texte.find("<main"), texte.find("</main>")
            if debut < 0 or fin < 0:
                continue
            # l'avatar de l'auteur n'est pas concerné
            morceaux = re.split(r'(<p class="avatar">.*?</p>)', texte[debut:fin], flags=re.S)
            for i in range(0, len(morceaux), 2):
                morceaux[i] = BALISE.sub(lambda m: marquer(m[0], m[1], forcees), morceaux[i])
            neuf = texte[:debut] + "".join(morceaux) + texte[fin:]
            if neuf != texte:
                total += neuf.count("data-grand=") - texte.count("data-grand=")
                page.write_bytes(neuf.encode("utf-8"))
        print("agrandissables :", fic, ":", total, "nouvelle(s) image(s)")

if __name__ == "__main__":
    appliquer()

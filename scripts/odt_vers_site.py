#!/usr/bin/env python3
"""
odt_vers_site.py : génère le site de lecture dans docs/ (GitHub Pages).

    python scripts/odt_vers_site.py              convertit tous les .odt de odt/
    python scripts/odt_vers_site.py livre.odt    convertit un seul livre

Chaque nouveau livre ajoute une ligne à fiches/catalogue.csv (séparateur ";",
à ouvrir avec LibreOffice) : surnom, titre, auteur, univers (Original, Pokémon,
Harry Potter...), genres (univers et genres : séparés par des virgules), synopsis, couverture, pdf. Couvertures dans fiches/, polices
facultatives (.ttf, .otf, .woff2) dans fiches/polices/. Style personnel :
docs/assets/perso.css. Vidéos YouTube : titres et états gardés dans
fiches/youtube.json, revérifiés tous les 30 jours (option --videos : tout de suite) ;
liens à problème listés dans fiches/videos-a-verifier.csv. Dépendance : pip install pillow
"""
import collections, concurrent.futures, csv, datetime, difflib, hashlib, html, io, json, os, posixpath, re, shutil, sys, threading, unicodedata, zipfile
from urllib.parse import urlparse, parse_qs, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageChops
sys.path.insert(0, str(Path(__file__).resolve().parent))
import agrandissables

RACINE = Path(__file__).resolve().parent.parent
SITE, FICHES, ODT = RACINE / "docs", RACINE / "fiches", RACINE / "odt"
MAX_PX = 800        # plus grand côté d'une image
QUALITE = 80        # qualité WebP

def q(prefixe, nom):
    ns = {"text": "text:1.0", "draw": "drawing:1.0", "office": "office:1.0",
          "style": "style:1.0", "fo": "xsl-fo-compatible:1.0",
          "svg": "svg-compatible:1.0"}[prefixe]
    return "{urn:oasis:names:tc:opendocument:xmlns:%s}%s" % (ns, nom)

HREF = "{http://www.w3.org/1999/xlink}href"
SAUT = '<div class="saut"></div>'
SEP = re.compile(r"^\s*={5,}\s*$")

# Lignes de séparation (-----, =====, _____, ~~~~~) : au-delà de ce nombre de caractères elles passent à la ligne sur téléphone
TRAIT_MAX = {"-": 40, "=": 20, "_": 24, "~": 16}
TRAIT = re.compile(r"([-=_~])\1{%d,}" % 15)

def raccourcir_traits(html_):
    """Raccourcit les longues lignes de -, =, _, ~ (hors balises) au maximum de TRAIT_MAX."""
    def court(m):
        c = m.group(1)
        return c * TRAIT_MAX[c] if len(m.group(0)) > TRAIT_MAX[c] else m.group(0)
    return "".join(x if x.startswith("<") else TRAIT.sub(court, x) for x in re.split(r"(<[^>]*>)", html_))

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "fiction"

def lire_styles(racines):
    """nom de style -> (parent, ensemble de classes CSS)"""
    styles = {}
    for r in racines:
        for st in r.iter(q("style", "style")):
            c = set()
            for p in st:
                if p.get(q("fo", "font-weight")) == "bold": c.add("g")
                if p.get(q("fo", "font-style")) == "italic": c.add("i")
                if p.get(q("style", "text-underline-style"), "none") != "none": c.add("s")
                if p.get(q("style", "text-line-through-style"), "none") != "none": c.add("b")
                if p.tag == q("style", "paragraph-properties"):
                    if p.get(q("fo", "background-color"), "transparent").lower() not in ("transparent", "#ffffff"):
                        c.add("cit")
                    if p.get(q("fo", "text-align")) == "center": c.add("centre")
                    if p.get(q("fo", "break-before")) == "page": c.add("saut-avant")
                    if p.get(q("fo", "break-after")) == "page": c.add("saut-apres")
            if st.get(q("style", "master-page-name")): c.add("saut-avant")
            styles[st.get(q("style", "name"))] = (st.get(q("style", "parent-style-name")), c)
    return styles

def classes(styles, nom):
    c, vus = set(), set()
    while nom in styles and nom not in vus:
        vus.add(nom)
        nom, propres = styles[nom]
        c |= propres
    return c

def police_dominante(racines, corps):
    """(nom de police, taille en pt) les plus utilisés dans le texte."""
    faces, st, defaut = {}, {}, {}
    def props(e):
        r = {}
        for p in e.findall(q("style", "text-properties")):
            n, t = p.get(q("style", "font-name")), p.get(q("fo", "font-family"))
            if n or t: r["police"] = faces.get(n, n or t).strip("'\"")
            m = re.match(r"([\d.]+)pt$", p.get(q("fo", "font-size"), ""))
            if m: r["taille"] = float(m.group(1))
        return r
    for r in racines:
        for f in r.iter(q("style", "font-face")):
            faces[f.get(q("style", "name"))] = f.get(q("svg", "font-family"), f.get(q("style", "name")))
    for r in racines:
        for e in r.iter(q("style", "default-style")):
            if e.get(q("style", "family")) == "paragraph": defaut = props(e)
        for e in r.iter(q("style", "style")):
            st[e.get(q("style", "name"))] = (e.get(q("style", "parent-style-name")), props(e))
    def resoudre(nom):
        r, vus = {}, set()
        while nom in st and nom not in vus:
            vus.add(nom)
            nom, p = st[nom]
            r = {**p, **r}
        return r
    polices, tailles = collections.Counter(), collections.Counter()
    def parcourir(e, herite):
        ici = {**herite, **resoudre(e.get(q("text", "style-name")))}
        def compter(texte, v):
            k = len((texte or "").strip())
            if k:
                polices[v.get("police", "Arial")] += k
                tailles[v.get("taille", 12)] += k
        compter(e.text, ici)
        for f in e:
            parcourir(f, ici)
            compter(f.tail, ici)
    parcourir(corps, defaut)
    return (polices.most_common(1) or [("Arial", 0)])[0][0], (tailles.most_common(1) or [(defaut.get("taille", 12), 0)])[0][0]

EN_PT = {"pt": 1, "in": 72, "cm": 72 / 2.54, "mm": 72 / 25.4}

STICKER_PX = 300    # au-delà, ce n'est plus un sticker

FONDS = {}      # image -> True si son fond blanc est à retirer (analyse faite une seule fois)
# stickers retirés comme doublons : empreinte -> [fichier gardé, valeur de data-sf ("1", "fond" ou "")]
DOUBLONS = json.loads(f.read_text(encoding="utf-8")) if (f := RACINE / "fiches" / "doublons-stickers.json").exists() else {}

def sans_fond(dest):
    if dest not in FONDS:
        FONDS[dest] = detourable(dest)
    return FONDS[dest]

def ecrire_image(im, dest):
    """Écriture en deux temps : une interruption ne laisse jamais une image tronquée."""
    temp = dest.with_name("%s.%d.tmp" % (dest.name, threading.get_ident()))
    im.save(temp, "WEBP", quality=QUALITE)
    temp.replace(dest)

def intacte(f):
    try:
        with Image.open(f) as im:
            im.load()
        return True
    except Exception:
        return False

def relie_au_bord(masque, l, h):
    """masque : un octet par pixel (255 = blanc). Rend le blanc relié au bord (remplissage par lignes)."""
    reste, fond = bytearray(masque), bytearray(l * h)
    pile = [i for x in range(l) for i in (x, (h - 1) * l + x)] + [i for y in range(h) for i in (y * l, y * l + l - 1)]
    while pile:
        i = pile.pop()
        if not reste[i]:
            continue
        debut = i - i % l
        g = reste.rfind(0, debut, i) + 1 or debut
        d = reste.find(0, i, debut + l)
        if d < 0: d = debut + l
        n = d - g
        fond[g:d] = b"\xff" * n
        reste[g:d] = bytes(n)
        for v in (g - l, g + l):        # un point de départ par segment blanc voisin
            if 0 <= v < l * h:
                j = reste.find(255, v, v + n)
                while j >= 0:
                    pile.append(j)
                    k = reste.find(0, j, v + n)
                    if k < 0: break
                    j = reste.find(255, k, v + n)
    return bytes(fond)

def detourable(dest):
    """Sticker sur fond blanc : le navigateur sait alors le rendre transparent (fonction detourer de lecture.js,
    même calcul). Aucune copie n'est enregistrée."""
    with Image.open(dest) as im:
        if max(im.size) > STICKER_PX:
            return False
        im = im.convert("RGBA")
    r, v, b, _ = im.split()
    blanc = ImageChops.darker(ImageChops.darker(r, v), b).point(lambda x: 255 if x >= 232 else 0)
    l, h = im.size
    bord = [blanc.getpixel((x, y)) for x in range(l) for y in (0, h - 1)] + [blanc.getpixel((x, y)) for y in range(h) for x in (0, l - 1)]
    if bord.count(255) < len(bord) * .2:
        return False
    fond = Image.frombytes("L", (l, h), relie_au_bord(blanc.tobytes(), l, h))     # seul le blanc relié au bord est retiré
    return .03 < fond.histogram()[255] / (l * h) < .92

SCENE_SOMBRE = 60


def bandes_noires(im):
    """(gauche, haut, droite, bas) sans les bandes noires ajoutées autour d'une image, sinon None.
    Prudent : on ne retire qu'une bande franchement noire dont le bord est net."""
    l, h = im.size
    if l < 40 or h < 40:
        return None
    if im.mode in ("P", "RGBA", "LA") and im.convert("RGBA").getchannel("A").getextrema()[0] < 250:
        return None     # image à transparence : rien à rogner
    r, v, b = im.convert("RGB").split()
    noir = ImageChops.lighter(ImageChops.lighter(r, v), b).point(lambda x: 255 if x <= 30 else 0)
    zone = [0, 0, l, h]
    for axe, long_ in ((0, l), (1, h)):
        parts = list(noir.resize((l, 1) if axe == 0 else (1, h), Image.BOX).tobytes())
        def bande(p):
            n = 0
            while n < long_ and p[n] >= 250: n += 1
            # part de noir juste après la bande (en sautant le liseré de compression)
            apres = min(p[n + 1:n + 4], default=255) / 255
            return n, apres
        a, apres_a = bande(parts)
        z, apres_z = bande(parts[::-1])
        if a + z > long_ * .85:
            continue
        paire = min(a, z) >= 3 and abs(a - z) <= max(2, long_ * .02) and apres_a <= (1 if abs(l * 3 - h * 4) <= 4 else .97) and apres_z <= (1 if abs(l * 3 - h * 4) <= 4 else .97)     # bandes symétriques : même devant un fond sombre (image au format 4/3 du forum)
        coupe_a = a + 1 if a >= 2 and (paire or apres_a <= .1) else 0
        coupe_z = z + 1 if z >= 2 and (paire or apres_z <= .1) else 0
        if not paire:     # d'un seul côté : l'image doit être claire juste après, sinon c'est une scène sombre
            gris = list(im.convert("L").resize((l, 1) if axe == 0 else (1, h), Image.BOX).tobytes())
            if coupe_a and max(gris[coupe_a:coupe_a + 3], default=0) < SCENE_SOMBRE:
                coupe_a = 0
            if coupe_z and max(gris[::-1][coupe_z:coupe_z + 3], default=0) < SCENE_SOMBRE:
                coupe_z = 0
        zone[axe], zone[axe + 2] = coupe_a, long_ - coupe_z
    return tuple(zone) if zone != [0, 0, l, h] else None

# images à ne jamais publier (empreinte du fichier contenu dans l'ODT) : ni copiées sur le site, ni affichées
INTERDITES = {"4c92bc6d2e7c70a3", "7c8b43811d36251c", "a7a5a3bb2815ee57", "ef11724ade6d9ea2"}
ROGNAGES = {}   # empreinte -> (zone à garder ou None, part de la largeur conservée)
# bandes noires repérées après coup, à l'œil : empreinte -> zone à garder (après le rognage automatique)
RECADRAGES = json.loads(f.read_text(encoding="utf-8")) if (f := RACINE / "fiches" / "recadrages.json").exists() else {}
PRETES = {}     # empreinte -> (nom du fichier, attributs HTML, part de la largeur conservée)
LUES = {}       # (ODT, chemin dans l'ODT) -> empreinte

def preparer(cle, data):
    """Écrit l'image du site (une seule fois par contenu différent)."""
    if cle in PRETES:
        return PRETES[cle]
    if cle not in ROGNAGES:
        with Image.open(io.BytesIO(data)) as im:
            zone = bandes_noires(im)
            if cle in RECADRAGES:
                x, y = zone[:2] if zone else (0, 0)
                g, h, d, bas = RECADRAGES[cle]
                zone = (x + g, y + h, x + d, y + bas)
            ROGNAGES[cle] = zone, (zone[2] - zone[0]) / im.width if zone else 1
    zone, garde = ROGNAGES[cle]
    if cle in DOUBLONS and (SITE / "img" / DOUBLONS[cle][0]).exists():
        nom, fond = DOUBLONS[cle]
        with Image.open(SITE / "img" / nom) as im:
            dim = ' width="%d" height="%d"' % im.size
        PRETES[cle] = nom, dim + (' data-sf="%s"' % fond if fond else ""), garde
        return PRETES[cle]
    nom = cle[:2] + "/" + cle + ("-r" if zone else "") + ".webp"
    dest = SITE / "img" / nom
    if not (dest.exists() and intacte(dest)):
        dest.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(io.BytesIO(data)) as im:
            im = im.convert("RGBA" if im.mode in ("P", "RGBA", "LA") else "RGB")
            if zone:
                im = im.crop(zone)
            im.thumbnail((MAX_PX, MAX_PX))
            ecrire_image(im, dest)
    with Image.open(dest) as im:
        dim = ' width="%d" height="%d"' % im.size
    if sans_fond(dest):
        dim += ' data-sf="1"'
    PRETES[cle] = nom, dim, garde
    return PRETES[cle]

def preparer_images(z, contenu):
    """Traite d'avance les images du livre, sur plusieurs coeurs, en affichant l'avancement."""
    uniques = {}
    for chemin in {posixpath.normpath(i.get(HREF, "")) for i in contenu.iter(q("draw", "image"))}:
        try:
            cle = LUES[z.filename, chemin] = hashlib.sha1(z.read(chemin)).hexdigest()[:16]
            uniques[cle] = chemin
        except Exception:
            pass        # signalée au moment de l'affichage
    a_faire = [(c, p) for c, p in uniques.items() if c not in PRETES and c not in INTERDITES]
    if not a_faire:
        return
    print("  ", len(a_faire), "image(s) à préparer", flush=True)
    def une(x):
        try:
            preparer(x[0], z.read(x[1]))
        except Exception:
            pass
    with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 2)) as ex:
        for n, _ in enumerate(ex.map(une, a_faire), 1):
            if n % 50 == 0 or n == len(a_faire):
                print("    images : %d / %d" % (n, len(a_faire)), flush=True)

def image(z, cadre, base):
    img = cadre.find(".//" + q("draw", "image"))
    if img is None:
        return ""
    chemin = posixpath.normpath(img.get(HREF, ""))
    try:
        cle = LUES.get((z.filename, chemin))
        if cle in INTERDITES:
            return ""
        if cle not in PRETES:
            data = z.read(chemin)
            cle = LUES[z.filename, chemin] = hashlib.sha1(data).hexdigest()[:16]
            if cle in INTERDITES:
                return ""
            preparer(cle, data)
        nom, dim, garde = PRETES[cle]
    except Exception as e:
        print("  image ignorée :", chemin, e)
        return ""
    # taille d'affichage reprise du document
    m = re.match(r"([\d.]+)(cm|mm|in|pt)", cadre.get(q("svg", "width"), ""))
    # en "em" : le rapport image / texte reste celui du document
    style = ' style="width:%.3fem"' % (float(m.group(1)) * garde * EN_PT[m.group(2)] / base) if m else ""
    return '<img src="../../img/%s" loading="lazy" alt=""%s%s>' % (nom, dim, style)

def rendre(z, styles, el, base):
    """Contenu d'un élément -> HTML."""
    out = [html.escape(el.text or "")]
    for e in el:
        t = e.tag
        if t == q("text", "line-break"): out.append("<br>")
        elif t == q("text", "s"): out.append(" " * int(e.get(q("text", "c"), "1")))
        elif t == q("text", "tab"): out.append(" ")
        elif t == q("draw", "frame"): out.append(image(z, e, base))
        elif t in (q("text", "note"), q("office", "annotation")): pass
        else:
            interieur = rendre(z, styles, e, base)
            if t == q("text", "a") and e.get(HREF, "").startswith(("http://", "https://")):
                interieur = lien(html.escape(e.get(HREF)), interieur)
            elif t == q("text", "span"):
                c = classes(styles, e.get(q("text", "style-name")))
                if c:
                    interieur = '<span class="%s">%s</span>' % (" ".join(sorted(c)), interieur)
            out.append(interieur)
        out.append(html.escape(e.tail or ""))
    return "".join(out)

def youtube(url):
    """(identifiant, début en secondes) si l'URL est une vidéo YouTube."""
    u = urlparse(url)
    h = re.sub(r"^(?:(?:www|m|music)\.)+", "", u.hostname or "")
    p = parse_qs(u.query)
    v = ""
    if h == "youtu.be": v = u.path.strip("/")
    elif h == "youtube.com":
        v = p.get("v", [""])[0]
        m = re.match(r"/(?:shorts|embed|live)/([^/]+)", u.path)
        if m: v = m.group(1)
    if not re.fullmatch(r"[\w-]{11}", v): return None
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?", p.get("t", p.get("start", [""]))[0])
    t = sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
    return v, t

# vidéos faites pour être regardées (et non écoutées) : liste tenue à la main
A_REGARDER = ({l.split()[0] for l in f.read_text(encoding="utf-8-sig").splitlines() if l.strip() and not l.lstrip().startswith("#")}
              if (f := RACINE / "fiches" / "videos-a-regarder.txt").exists() else set())

def nommer_videos(h):
    """« Musique d'ambiance : » écrit devant une vidéo à regarder devient « Vidéo : »."""
    return re.sub(r"[Mm]usique d(?:’|'|&#x27;)[Aa]mbiance(?=\s*:?\s*\(?\s*<span class=\"video\">)", "Vidéo", h)

def lien(url, texte):
    """url et texte sont déjà échappés pour le HTML."""
    a = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, texte)
    y = youtube(html.unescape(url))
    if y and y[0] in A_REGARDER:
        court = ' data-court="1"' if "/shorts/" in url else ""    # format vertical
        a = ('<span class="video"><button type="button" data-v="%s" data-t="%d"%s>▶ Voir la vidéo</button> '
             % (*y, court)) + a + '</span>'
    elif y:
        a = ('<span class="musique"><button type="button" data-v="%s" data-t="%d">▶ Musique d\'ambiance</button> '
             % y) + a + '</span>'
    return a

def liens_bruts(h):
    """Rend cliquables les adresses restées en texte."""
    morceaux, dans_lien = re.split(r"(<[^>]*>)", h), False
    for i, m in enumerate(morceaux):
        if i % 2:
            if m.startswith("<a "): dans_lien = True
            elif m == "</a>": dans_lien = False
        elif not dans_lien:
            morceaux[i] = re.sub(r"https?://[^\s<]+[^\s<.,;:!?)\]]", lambda x: lien(x[0], x[0]), m)
    return "".join(morceaux)

def blocs(el):
    ignores = (q("text", "table-of-content"), q("text", "tracked-changes"))
    for e in el:
        if e.tag in (q("text", "p"), q("text", "h")): yield e
        elif e.tag not in ignores: yield from blocs(e)

SEULS = re.compile(r"^(introduction|prologue|avant[- ]propos|[ée]pilogue|annexes?|bonus|remerciements?|postface)\b", re.I)
ANNEXE = re.compile(r"^(annexes?|bonus|remerciements?|postface|hors[- ]s[ée]rie)\b", re.I)

def propre(t):
    """Titre sans " :" final ni tirets décoratifs."""
    t = " ".join(t.split())
    return re.sub(r"^[-–—]\s+|\s*[-–—]$|\s*:$", "", t).strip()

def debut_numerote(racines, ps):
    """Rang du grand titre qui ouvre la partie numérotée (titre + auteur), sinon None."""
    st = {e.get(q("style", "name")): e for r in racines for e in r.iter(q("style", "style"))}
    for i, p in enumerate(ps):
        e = st.get(p.get(q("text", "style-name")))
        if p.tag == q("text", "h") and e is not None and (e.get(q("style", "master-page-name")) or "").startswith("num"):
            return i

def texte_lignes(p):
    if p.tag in (q("svg", "title"), q("svg", "desc")):
        return ""
    t = p.text or ""
    for e in p:
        t += "\n" if e.tag == q("text", "line-break") else " " if e.tag == q("text", "s") else texte_lignes(e)
        t += e.tail or ""
    return t

def entete(z):
    """(titre, auteur) lus dans le grand titre "Titre / par Auteur"."""
    contenu = ET.fromstring(z.read("content.xml"))
    ps = list(blocs(contenu.find(q("office", "body"))))
    i = debut_numerote([ET.fromstring(z.read("styles.xml")), contenu], ps)
    if i is None:
        return "", ""
    t = " ".join(texte_lignes(ps[i]).split())
    m = re.match(r"(.*?)\s*\bpar\s+(\S.*)$", texte_lignes(ps[i]).replace("\n", " \n "), re.S)
    return (" ".join(m[1].split()), " ".join(m[2].split())) if m else (t, "")

def vide(bloc):
    """Séparateur ou paragraphe sans texte ni image."""
    return "<img" not in bloc and not html.unescape(re.sub(r"<[^>]*>", "", bloc)).strip()

def texte_brut(e):
    """Texte d'un paragraphe, sans les notes de bas de page ni les commentaires."""
    t = e.text or ""
    for f in e:
        if f.tag == q("text", "line-break"):
            t += " "       # retour à la ligne dans un titre : "Titre / par Auteur" ne doit pas se coller
        elif f.tag not in (q("text", "note"), q("office", "annotation"), q("svg", "title"), q("svg", "desc")):
            t += texte_brut(f)
        t += f.tail or ""
    return t

NUMEROTE = re.compile(r"^(?:chapitre|[ée]pisode)\s*(?:\d+|[IVXL]+\b)", re.I)
BLOC = re.compile(r'<p(?: [^>]*)?>.*?</p>|<hr>|<div class="saut"></div>', re.S)

def titres_en_plus(chs):
    """Ajoute au sommaire les "Chapitre N" restés en texte simple (livres listés dans
    fiches/titres-en-plus.txt)."""
    res = []
    for c in chs:
        cour = {**c, "html": []}
        for h in c["html"]:
            lignes = html.unescape(re.sub(r"<[^>]*>", "", h.replace("<br>", "\n"))).strip().split("\n")
            l = lignes[0].strip().replace("Chapitre VXI ", "Chapitre XVI ")
            if h.startswith("<p") and NUMEROTE.match(l) and len(l) <= 100 and (len(lignes) == 1 or l.endswith(":")):
                if all(vide(x) for x in cour["html"]) and not NUMEROTE.match(cour["titre"]):
                    cour = {**cour, "groupes": cour["groupes"] or ([] if cour["titre"] == "Avant-propos" else [[cour["titre"], ""]]),
                            "titre": propre(l), "html": []}
                else:
                    res.append(cour)
                    cour = {**cour, "titre": propre(l), "html": []}
                if len(lignes) == 1:
                    continue
            cour["html"].append(h)
        res.append(cour)
    for c in res:
        while c["html"] and vide(c["html"][0]): c["html"].pop(0)
        while c["html"] and vide(c["html"][-1]): c["html"].pop()
    return [c for c in res if c["html"]]

def provisoire(couv, nom):
    """Vrai si la couverture est l'image d'attente (fiches/couverture-provisoire.webp)."""
    modele = FICHES / "couverture-provisoire.webp"
    if not couv or not modele.exists() or nom.startswith(("Kalos", "Fic Avaltout")):
        return False
    def mini(f):
        with Image.open(f) as im:
            return im.convert("L").resize((32, 48))
    ecart = ImageChops.difference(mini(SITE / couv), mini(modele)).histogram()
    return sum(i * n for i, n in enumerate(ecart)) / (32 * 48) < 4

def largeur_cm(cadre):
    m = re.match(r"([\d.]+)(cm|mm|in|pt)", cadre.get(q("svg", "width"), ""))
    return float(m[1]) * EN_PT[m[2]] * 2.54 / 72 if m else 0

def page_cm(racines):
    """Largeur de la page (cm) d'après le style de page, sinon None."""
    for r in racines:
        for e in r.iter(q("style", "page-layout-properties")):
            m = re.match(r"([\d.]+)(cm|mm|in|pt)", e.get(q("fo", "page-width"), ""))
            if m:
                return float(m[1]) * EN_PT[m[2]] * 2.54 / 72

def norme(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)

def texte_toc(e):
    t = e.text or ""
    for f in e:
        if f.tag == q("text", "tab"): t += "\t"
        elif f.tag not in (q("text", "note"), q("office", "annotation")): t += texte_toc(f)
        t += f.tail or ""
    return t

def sommaire_odt(corps, racines):
    """[(niveau, titre normalisé, titre tel qu'écrit)] lus dans le sommaire (table des matières) de l'ODT : c'est lui qui
    dit quels titres sont des entrées du sommaire du site."""
    parents = {e.get(q("style", "name")): e.get(q("style", "parent-style-name")) for r in racines for e in r.iter(q("style", "style"))}
    def niveau(nom):
        vus = set()
        while nom and nom not in vus:
            vus.add(nom)
            m = re.fullmatch(r"Contents_(?:20_)?(\d+)", nom)
            if m: return int(m[1])
            nom = parents.get(nom)
        return 1
    res = []
    for toc in corps.iter(q("text", "table-of-content")):
        for corps_toc in toc.iter(q("text", "index-body")):
            for p in corps_toc:
                if p.tag != q("text", "p"): continue
                t = texte_toc(p)
                bout = t.rsplit("\t", 1)
                if len(bout) == 2 and bout[1].strip().isdigit(): t = bout[0]
                if norme(t): res.append((niveau(p.get(q("text", "style-name"))), norme(t), " ".join(t.split())))
    return res

def apparier(ps, toc):
    """({rang du titre: niveau dans le sommaire}, entrées du sommaire sans titre correspondant).
    Chaque entrée du sommaire de l'ODT est mise en regard du titre du texte qui lui correspond, dans l'ordre, sur
    TOUT le livre (alignement des deux listes) : une entrée absente du texte ou un titre absent du sommaire ne
    décale plus les suivants."""
    rangs = [i for i, p in enumerate(ps) if p.tag == q("text", "h")]
    sm = difflib.SequenceMatcher(None, [t for _, t, _ in toc], [norme(texte_brut(ps[i])) for i in rangs], autojunk=False)
    res, pris = {}, set()
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            res[rangs[b + k]] = toc[a + k][0]
            pris.add(a + k)
    return res, [o for k, (_, _, o) in enumerate(toc) if k not in pris]

NUM = re.compile(r"^(?:chapitre|[ée]pisode)\s+(\d+|[IVXLC]+)\s*(?:(?::|[–—-](?=\s*partie\b))\s*(.*))?$", re.I)

def court(titre):
    """(libellé du sommaire, numéro) : "Chapitre 38" -> "38" ; les autres titres restent entiers."""
    m = NUM.match(titre.strip())
    if not m: return titre, ""
    sous = (m[2] or "").strip()
    return m[1] + (" · " + sous if sous else ""), m[1]

def chapitres(z):
    contenu = ET.fromstring(z.read("content.xml"))
    preparer_images(z, contenu)
    racines = [ET.fromstring(z.read("styles.xml")), contenu]
    styles = lire_styles(racines)
    corps = contenu.find(q("office", "body"))
    police, base = police_dominante(racines, corps)
    ps = list(blocs(corps))
    debut = debut_numerote(racines, ps)
    # titres retenus : ceux du sommaire de l'ODT s'il y en a un (et qu'il correspond au texte)
    toc = sommaire_odt(corps, racines)
    niv_toc, sans_titre = apparier(ps, toc) if toc else ({}, [])
    mode_toc = bool(toc) and len(niv_toc) >= max(1, len(toc) * .5)
    if toc and not mode_toc:
        print("  sommaire de l'ODT non reconnu (%d entrées, %d retrouvées) : titres lus dans le texte" % (len(toc), len(niv_toc)))
    elif sans_titre:
        print("  ! %d entrée(s) du sommaire de l'ODT sans titre correspondant dans le texte (mise à jour du sommaire oubliée ?) : %s"
              % (len(sans_titre), " | ".join(sans_titre[:5])))
    intertitres = []
    dernier_num = max([i for i, p in enumerate(ps) if p.tag == q("text", "h") and NUMEROTE.match(" ".join(texte_brut(p).split()))] or [-1])
    pc = page_cm(racines)
    seuil = (pc or 15) * .7
    extra = {"couverture": None, "avatar": "", "couvs": []}
    res = [{"titre": "Avant-propos", "niveau": 3, "html": []}]
    apres_sep = False
    for i, p in enumerate(ps):
        avant = debut is not None and i < debut
        # sans grand titre reconnu : une image pleine page tout au début est aussi une couverture
        en_tete = avant or (debut is None and i < 5)
        fin = i >= len(ps) - 3 and not "".join(texte_brut(p).split())      # 4e de couverture en fin de livre
        if en_tete or fin:     # image pleine page = couverture (1re, 4e...)
            for cadre in p.iter(q("draw", "frame")):
                img = cadre.find(q("draw", "image"))
                if largeur_cm(cadre) >= (seuil if en_tete else (pc or 99) * .95) and img is not None:
                    extra["couvs"].append(posixpath.normpath(img.get(HREF)))
                    cadre.clear()
        brut = " ".join(texte_brut(p).split())
        if i == debut:
            res.append({"titre": "", "niveau": 0, "html": []})    # page de titre
            continue
        if avant and brut.lower() == "introduction":
            continue
        h = nommer_videos(liens_bruts(rendre(z, styles, p, base)))
        cl = classes(styles, p.get(q("text", "style-name")))
        if "saut-avant" in cl:
            res[-1]["html"].append(SAUT)
        if SEP.match(brut):
            apres_sep = True
            res[-1]["html"].append("<hr>")
            continue
        titre, niveau, inter = None, 3, False
        if p.tag == q("text", "h") and brut and (int(p.get(q("text", "outline-level"), "1")) < 4 or (mode_toc and i in niv_toc)):
            niveau = int(p.get(q("text", "outline-level"), "1"))
            if mode_toc:
                # toute entrée du sommaire de l'ODT est un titre du site, quel que soit son niveau (Titre 4, 5... : petits éléments)
                if i in niv_toc: titre, niveau = propre(brut), min(niv_toc[i], 3)
                else: inter, _ = True, intertitres.append(brut)
            elif niveau >= 2 and ANNEXE.match(brut) and i < dernier_num:
                inter = True        # annexe d'un chapitre : reste dans le chapitre
            else:
                titre = propre(brut)
        elif apres_sep and NUMEROTE.match(brut) and brut.endswith(":") and len(brut) <= 150:
            titre = propre(brut)
        if brut or "<img" in h:
            apres_sep = False
        if titre:
            res.append({"titre": titre, "niveau": niveau, "html": [], "images": re.findall(r"<img[^>]*>", h)})
            continue
        if inter:
            cl = cl | {"inter", "g"}
        c = " ".join(sorted(cl - {"saut-avant", "saut-apres"}))
        res[-1]["html"].append('<p%s>%s</p>' % (' class="%s"' % c if c else "", h or "<br>"))
        if "saut-apres" in cl:
            res[-1]["html"].append(SAUT)
    extra["couverture"] = extra["couvs"][0] if extra["couvs"] else None
    if intertitres:
        print("  %d titre(s) du texte absents du sommaire de l'ODT, gardés en intertitre gras (ex. : %s)" % (len(intertitres), " | ".join(intertitres[:3])))
    # contenu propre, puis hiérarchie : arc > segment > chapitre
    for c in res:
        while c["html"] and vide(c["html"][0]): c["html"].pop(0)
        while c["html"] and vide(c["html"][-1]): c["html"].pop()
        c["plein"] = bool(re.search(r"<img|>[^<]*\w", "".join(c["html"])))
    titres = [j for j, c in enumerate(res) if j and c["niveau"] > 0]
    eff = {j: res[j]["niveau"] for j in titres}
    for a, b in zip(titres, titres[1:]):    # deux titres de groupe de suite, sans texte : le second est dans le premier
        if not res[a]["plein"] and eff[a] <= 2 and eff[b] <= eff[a]:
            eff[b] = eff[a] + 1
    groupes = {a for a, b in zip(titres, titres[1:]) if eff[b] > eff[a]}
    final, pile, attente = [], [], []
    for j, c in enumerate(res):
        if c["niveau"] == 0:
            m = re.search(r"<img[^>]*>", "".join(c["html"]))
            extra["avatar"] = m[0] if m else ""
            continue
        if j == 0:
            if c["plein"]: final.append({**c, "groupes": []})
            continue
        images, niveau = c.get("images", []), eff[j]
        if niveau == 1:
            attente = []
        while pile and pile[-1][0] >= niveau:
            pile.pop()
        if j in groupes:
            pile.append((niveau, c["titre"], "".join(images)))
            images = []
        elif not c["plein"]:
            attente += images
            continue
        if c["plein"]:      # l'image d'un grand titre reste sur celui-ci, pas sur chaque chapitre
            final.append({**c, "groupes": [[t, im] for _, t, im in pile], "images": attente + images})
            attente = []
    return final, police, extra

THEME = ("<script>try{var t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t}"
         "catch(e){}</script>")
BASCULE = ("var r=document.documentElement,s=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;"
           "r.dataset.theme=s?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}")

def page(titre, corps, racine, attrs="", scripts=()):
    noms = ["catalogue.js", "menu.js", *scripts]
    js = "".join(f'<script src="{racine}assets/{n}"></script>' for n in noms)
    marque = (f'<a class="marque" href="{racine}index.html"><img class="logo" src="{racine}assets/logo.webp" alt="FicEnLivre">'
              f'<img class="tetiere" src="{racine}assets/icone.png" alt=""><b>FicEnLivre</b></a>')
    rail = (f'<aside id="rail">{marque}<button type="button" id="bmenu">☰ Menu</button><nav id="nav"></nav>'
            f'<div class="pied-rail"><button type="button" onclick="{html.escape(BASCULE)}">◐ Thème clair / sombre</button></div></aside>')
    tete = (f'<header id="top"><b>{html.escape(titre)}</b><form action="{racine}index.html">'
            '<input id="q" name="q" type="search" placeholder="Chercher un titre ou un auteur"></form></header>')
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex">' + THEME +
            f'<link rel="icon" href="{racine}assets/icone.png"><link rel="apple-touch-icon" href="{racine}assets/icone.png">'
            f'<title>{html.escape(titre)}</title><link rel="stylesheet" href="{racine}assets/style.css">'
            f'<link rel="stylesheet" href="{racine}assets/perso.css">'
            f'</head><body data-racine="{racine}" {attrs}>{rail}<div id="droite">{tete}<div id="page">{corps}</div></div>{js}</body></html>')

def ecrire_listes():
    """Pages Introduction, Auteurs, Univers, Genres, PDF imprimables. Le texte libre vient de
    fiches/introduction.html et fiches/pdf-imprimables.html ; les listes sont remplies par listes.js."""
    def libre(nom):
        f = FICHES / nom
        return f.read_text(encoding="utf-8-sig") if f.exists() else '<p class="attente">Explications à venir.</p>'
    pages = (("introduction", "Introduction", "", "introduction.html"),
             ("auteurs", "Auteurs", "Tous les auteurs de fictions, de spin-offs ou de risitas présents dans le projet FicEnLivre.", ""),
             ("univers", "Univers", "Les univers dont les fictions sont tirées.", ""),
             ("genres", "Genres", "Les fictions classées par genre.", ""),
             ("pdf", "PDF imprimables", "", "pdf-imprimables.html"))
    for cle, titre, intro, texte in pages:
        corps = f'<div class="tete"><h1>{titre}</h1>' + (f"<p>{intro}</p>" if intro else "") + "</div>"
        corps += f'<div class="texte-page">{libre(texte)}</div>' if texte else ""
        corps += '<div id="contenu"></div>'
        (SITE / f"{cle}.html").write_text(page(titre, corps, "", f'data-page="{cle}"', ["listes.js"]), encoding="utf-8")

def pages_odt(chemin):
    """Nombre de pages noté par LibreOffice dans l'ODT (meta.xml), ou 0."""
    try:
        with zipfile.ZipFile(chemin) as z:
            m = re.search(rb'meta:page-count="(\d+)"', z.read("meta.xml"))
        return int(m[1]) if m else 0
    except (OSError, KeyError, zipfile.BadZipFile):
        return 0

MOTS_HP = 1_200_000     # saga Harry Potter en français : estimation (1 084 170 mots en anglais, + environ 10 %)
GRANDE_EM = 28          # image (ou rangée de mosaïque) qui prend presque toute la largeur du texte

def compter_images(main):
    """(images affichées, grandes images ; une mosaïque entière compte pour une)."""
    em = lambda t: float((re.search(r"width:([\d.]+)em", t) or [0, 0])[1])
    total, grandes, en_mosaique = 0, 0, False
    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", main, re.S):
        texte = re.sub(r"<[^>]+>", "", p).strip()
        for ligne in re.split(r"<br\s*/?>", p):
            imgs = re.findall(r"<img\b[^>]*>", ligne)
            if not imgs and not re.sub(r"<[^>]+>", "", ligne).strip():
                continue
            seule = not re.sub(r"<[^>]+>", "", ligne).strip()
            if seule and len(imgs) > 1 and all(em(i) for i in imgs) and GRANDE_EM <= sum(map(em, imgs)) <= 46:
                grandes += not en_mosaique
                en_mosaique = True
                continue
            en_mosaique = False
            grandes += sum(em(i) >= GRANDE_EM or "width:100%" in i for i in imgs)
        if texte:
            en_mosaique = False
    total = len(re.findall(r"<img\b", main))
    return total, grandes

def statistiques(metas, livres, spins, catalogue):
    r = dict.fromkeys(("chapitres", "mots", "images", "grandes", "pages", "tomes_pages"), 0)
    distinctes = set()
    f = FICHES / "pages.csv"       # fait par scripts/compter_pages.py
    pages = {}
    if f.exists():
        pages = {l["fichier"]: int(l["pages"]) for l in csv.DictReader(io.StringIO(f.read_text(encoding="utf-8-sig")), delimiter=";")}
    for m in metas:
        d, som = SITE / "fictions" / m["slug"], m["fiche"]["sommaire"]
        if not re.search(r"paves|speciaux", m["slug"]):
            num = sum(1 for e in som if e.get("num"))
            r["chapitres"] += num if num >= 5 else sum(1 for e in som if not re.match(r"avant-propos|annexe|remerciements|sommaire", e["titre"], re.I))
        n = 0 if m.get("risitas") else m.get("pages") or pages.get(m["fichier"], 0)   # un risitas n'est pas un tome
        r["pages"] += n
        r["tomes_pages"] += bool(n)
        for e in som:
            p = d / f"{e['n']}.html"
            if not p.exists():
                continue
            h = p.read_text(encoding="utf-8")
            art = h[h.find("<article"):h.rfind("</article>")]
            main = art[art.find("<main>") + 6:art.rfind("</main>")]
            texte = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</?(?:b|i|em|strong|span|a|u|s|sup|sub)\b[^>]*>", "", main)))
            r["mots"] += len(re.findall(r"\w+(?:['’\-]\w+)*", texte))
            t, gr = compter_images(main)
            r["images"] += t
            r["grandes"] += gr
            distinctes.update(re.findall(r'<img\b[^>]*?\ssrc="\.\./\.\./(img/[^"]+)"', art))
    r["distinctes"] = len(distinctes)
    # musiques d'ambiance : une vidéo reprise sur plusieurs pages ne compte qu'une fois
    r["musiques"] = len({i for p in SITE.glob("fictions/*/[0-9]*.html")
                         for i in re.findall(r'data-v="([\w-]{11})"', p.read_text(encoding="utf-8"))} - A_REGARDER)
    visibles = [l for l in livres if not l.get("cache")]
    de = lambda ls: {a for l in ls for a in l.get("auteurs", [l["auteur"]]) if a != "XXX" and a.strip().lower() not in COLLECTIFS}
    fics = [l for l in visibles if not l.get("risitas")]
    auteurs_f, auteurs_r = de(fics), de(l for l in visibles if l.get("risitas"))
    auteurs_s = {x["a"] for x in spins if x["a"].strip().lower() not in COLLECTIFS}
    r.update(auteurs=len(auteurs_f | auteurs_s | auteurs_r), auteurs_fics=len(auteurs_f), auteurs_spins=len(auteurs_s),
             auteurs_risitas=len(auteurs_r), fics_et_spins=len(auteurs_f & auteurs_s),
             fictions=len({serie_de(l["titre"]) for l in fics}), risitas=len({serie_de(l["titre"]) for l in visibles if l.get("risitas")}),
             tomes=sum(not l.get("risitas") for l in livres))
    imp, noms = lire_impression(), {l["fichier"] for l in livres}
    lignes = [v for k, v in imp.items() if k in noms]
    r.update(pdf=sum(bool(l.get("pdf")) for l in livres), a5=sum(bool(v.get("a5")) for v in lignes),
             pdf_autres=len({u for b in lire_infos().values() for _, u in b.get("pdf", [])}))
    attente = sum("attente" in (catalogue.get(l["fichier"], {}).get("couverture") or "") for l in livres)
    r.update(attente=attente, couvertures=sum(bool(l.get("couverture")) for l in livres) - attente,
             totales=sum(bool(v.get("couverture_totale")) for v in lignes),
             quatriemes=sum(bool(v.get("couverture_4")) for v in lignes), tranches=sum(bool(v.get("tranche")) for v in lignes))
    return r

def ecrire_etat(r):
    n = lambda x: f"{x:,}".replace(",", "\u202f")
    tuile = lambda v, t, note="": f'<div class="tuile"><b>{v}</b><span>{t}</span>' + (f"<small>{note}</small>" if note else "") + "</div>"
    bloc = lambda titre, *t: f'<h2 class="sec">{titre}</h2><div class="tuiles">{"".join(t)}</div>'
    pages = tuile(n(r["pages"]), "pages", f'sur {r["tomes_pages"]} tomes mesurés sur {r["tomes"]}' if r["tomes_pages"] < r["tomes"] else "des ODT") if r["pages"] else ""
    fois = f'{r["mots"] / MOTS_HP:.1f}'.replace(".", ",")
    corps = ('<div class="tete"><h1>État du projet</h1><p>Le bilan de la bibliothèque, recalculé à chaque mise à jour du site.</p></div>'
        + bloc("Les auteurs", tuile(n(r["auteurs"]), "auteurs au total"), tuile(n(r["auteurs_fics"]), "auteurs de fictions"),
               tuile(n(r["auteurs_spins"]), "auteurs de spin-offs", f'dont {r["fics_et_spins"]} ont écrit fictions et spin-offs'),
               tuile(n(r["auteurs_risitas"]), "auteurs de risitas"))
        + bloc("La bibliothèque", tuile(n(r["fictions"]), "fictions"), tuile(n(r["risitas"]), "risitas"), tuile(n(r["tomes"]), "tomes", "Tomes annexes inclus"),
               tuile(n(r["chapitres"]), "chapitres", "Hors annexes"), tuile(n(r["mots"]), "mots"), pages)
        + f'<div class="hp"><b>≈ {fois} fois la saga Harry Potter</b><span>En nombre de mots (la saga en français fait environ 1,2 million de mots)… '
          f'et sans compter les {n(r["images"])} images !</span></div>'
        + bloc("Les images", tuile(n(r["images"]), "images affichées"), tuile(n(r["distinctes"]), "images différentes"),
               tuile(n(r["grandes"]), "grandes images"))
        + bloc("La musique d’ambiance", tuile(n(r["musiques"]), "vidéos YouTube différentes"))
        + bloc("Les PDF", tuile(n(r["pdf"]), "PDF listés"), tuile(n(r["a5"]), "PDF imprimables A5"), tuile(n(r["pdf_autres"]), "autres éditions", "PDF issus d’autres maisons d’éditions"))
        + bloc("Les couvertures", tuile(n(r["couvertures"]), "1res de couverture", f'+ {r["attente"]} provisoires'),
               tuile(n(r["totales"]), "couvertures totales"), tuile(n(r["quatriemes"]), "4èmes de couverture"), tuile(n(r["tranches"]), "tranches")))
    (SITE / "etat.html").write_text(page("État du projet", corps, "", 'data-page="etat"'), encoding="utf-8")

def versionner():
    """Ajoute ?v=empreinte aux fichiers d'assets : le navigateur recharge ceux qui changent."""
    v = {f.name: hashlib.sha1(f.read_bytes()).hexdigest()[:8] for f in (SITE / "assets").glob("*") if f.is_file()}
    for p in [SITE / "index.html", *SITE.glob("*.html"), *SITE.glob("fictions/*/*.html")]:
        t = p.read_text(encoding="utf-8")
        n = re.sub(r'(assets/([\w.-]+\.(?:css|js)))(?:\?v=\w+)?"', lambda m: f'{m[1]}?v={v[m[2]]}"' if m[2] in v else m[0], t)
        if n != t:
            p.write_text(n, encoding="utf-8")

SOMBRE = "--bg:#0e1a1d;--surface:#15262a;--surface2:#1a2f33;--ink:#e6efec;--muted:#93a8a6;--line:#294045;--sea:#5cc6c4;--sea-soft:#17383c;--marker:#f26a80;--sand:#3a3524;--shadow:0 1px 2px #0006,0 8px 22px #0005;color-scheme:dark"
CSS_PLUS = """.carte.courte{display:flex;flex-direction:column;gap:6px;padding:10px 14px}.carte.courte .ligne{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px}.carte.courte h3{margin:0}.carte.courte .bandeau{position:static;transform:none}.carte.courte .ligne>small{margin-right:auto}.carte.courte .ligne:first-child>small{margin-right:0}.types{display:inline-flex;gap:6px}.tag.risitas{background:var(--sand);color:var(--ink);font-weight:700}.pli button{all:unset;cursor:pointer;display:inline-block}.pli button:focus-visible{outline:2px solid var(--sea)}.pli i{font-style:normal}#liste[hidden],#liste-r[hidden]{display:none}.zoom{display:inline-block;position:relative;max-width:100%;cursor:zoom-in}.zoom::after{content:"+";position:absolute;right:2px;bottom:2px;width:17px;height:17px;border-radius:4px;background:#000b;color:#fff;font:700 15px/16px sans-serif;text-align:center;pointer-events:none}.zoom img{display:block}.zoom.grand{cursor:zoom-out}.zoom.grand::after{content:"−"}

.tbtn{display:none;min-height:40px;margin-top:8px;padding:6px 14px;border:1px solid var(--line);border-radius:8px;background:var(--surface2);font-weight:700}
#voile{display:none}#recherche input{flex:1 1 7rem;min-width:0}#plusf{flex:0 0 auto;min-width:44px;justify-content:center;font-size:20px;line-height:1}
@media(max-width:820px){#nav{position:fixed;left:8px;right:8px;top:64px;max-height:calc(100vh - 80px);overflow:auto;padding:10px;background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow);z-index:60}
body.menu #nav{display:flex}.pied-rail{display:none!important}.tbtn{display:flex;justify-content:center}body.menu #voile{display:block;position:fixed;inset:0;background:#0006;z-index:55}}
.liste-cartes{display:grid;align-items:start;gap:12px;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}.filtres-auteurs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}.liste-cartes>[hidden]{display:none}
.auteur-carte{display:flex;gap:12px;align-items:flex-start}.auteur-carte .av{flex:0 0 72px;height:72px;border-radius:10px;background:var(--sea-soft);display:grid;place-items:center;overflow:hidden;font:700 28px var(--display);color:var(--sea)}.auteur-carte .av img{width:100%;height:100%;object-fit:contain}
.auteur-carte h3{font-size:19px}.auteur-carte ul,.groupe ul{list-style:none;margin-top:6px;display:flex;flex-direction:column;gap:3px}.auteur-carte p{color:var(--muted);font-size:14px;margin-top:4px}
.groupe{margin-bottom:22px}.groupe h2{font-size:22px;margin-bottom:6px}.groupe h2 small{font:400 14px var(--body);color:var(--muted)}
.groupe li a,.auteur-carte li a{display:flex;gap:10px;align-items:center;text-decoration:none;color:var(--ink);padding:4px 0}.groupe li img,.auteur-carte li img{width:34px;height:51px;object-fit:fill;border-radius:4px;flex:0 0 auto}.groupe li small,.auteur-carte li small{color:var(--muted)}
.texte-page p{max-width:68ch;margin:0 0 12px}.attente{color:var(--muted);font-style:italic}
.rang{display:flex;align-items:flex-end;width:100%}.rang img{min-width:0;height:auto;border-radius:0}
main p.mosaique{min-height:0}main p.capture img{display:block;max-width:100%;height:auto;margin:0 auto;border-radius:0}
main p.colle{margin-bottom:0}.lecture [hidden]{display:none}
.lecture header img,.ltoc img{width:auto!important;height:auto!important;max-height:64px;max-width:85px;vertical-align:middle}
.ltoc img{max-height:44px;max-width:59px}
.serie{display:flex;flex-direction:column;gap:8px;min-width:0}.serie>.carte{flex:0 0 auto}.serie .plus{align-self:flex-start}
.suite{display:flex;flex-direction:column;gap:10px;padding-left:14px;border-left:3px solid var(--sea)}.suite:empty{display:none}
p.lien-serie{text-align:center}.lien-serie{color:var(--sea);font-weight:700}
.ltoc h4,.ltoc h5{margin:12px 0 6px 10px;font:700 13px var(--body);color:var(--muted)}.ltoc h5{margin-left:20px}.ltoc.petit h4,.ltoc.petit h5{font-size:11px}
.couvs{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin:0 0 22px}.couvs figure{flex:1 1 260px;max-width:430px;margin:0}
.couvs img{display:block;width:100%;height:auto;border:1px solid var(--line)}.couvs figcaption{text-align:center;color:var(--muted);font-size:.8em;margin-top:4px}
main p.inter{margin-top:1.6em}
.autres{display:flex;flex-wrap:wrap;align-items:center;gap:8px}.autres b{color:var(--muted)}.autres .btn{min-height:34px;padding:3px 12px}
.auteur-carte .gauche{flex:0 0 116px;display:flex;flex-direction:column;align-items:center;gap:8px}.auteur-carte .gauche .av{flex:0 0 72px;width:72px}
.minis{display:flex;flex-wrap:wrap;gap:4px;justify-content:center}.minis img{width:34px;height:51px;object-fit:cover;border-radius:3px;display:block}
.auteur-carte li{margin-bottom:5px}.auteur-carte li a.t{display:inline-block;padding:1px 9px;margin:2px 4px 2px 0;border:1px solid var(--line);border-radius:6px;background:var(--surface2)}
.auteur-carte li b{display:block}.repli.ferme{max-height:210px;overflow:hidden;-webkit-mask-image:linear-gradient(#000 70%,transparent);mask-image:linear-gradient(#000 70%,transparent)}.auteur-carte .plus-auteur{margin-top:6px;padding:3px 12px;font-size:13px}.auteur-carte details.spins{margin-top:10px;border-top:1px dashed var(--line);padding-top:6px}.auteur-carte .spins summary{cursor:pointer;font-weight:600;font-size:14px;color:var(--muted)}.auteur-carte .spins li{font-style:italic;margin-bottom:6px}.auteur-carte .spins small{display:block;color:var(--muted)}.tag-spin{display:inline-block;font-style:normal;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--sea);background:var(--sea-soft);border-radius:5px;padding:1px 6px;margin-right:6px}.auteur-carte li a.seul{display:inline;padding:0}
.liens-ch{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 14px;font-size:14px}.liens-ch b{color:var(--muted)}
.liens-ch a{padding:3px 11px;border:1px solid var(--sea);border-radius:999px;text-decoration:none;color:var(--sea);background:var(--sea-soft)}
@media(min-width:1380px){.liens-ch{position:absolute;left:calc(100% + 18px);top:0;width:190px;flex-direction:column;align-items:flex-start}.lecture{position:relative}}
.plus-paves{float:right;margin:2px 0 0 12px;padding:3px 12px;border:1px solid var(--sea);border-radius:999px;background:var(--sea-soft);color:var(--sea);font-weight:700;font-size:14px;cursor:pointer}
.paves{display:flex;flex-direction:column;align-items:flex-start;gap:6px;margin:0 0 16px;padding:10px 14px;border:1px solid var(--line);border-left:4px solid var(--sea);border-radius:8px;background:var(--surface2);font-size:15px}.paves[hidden]{display:none}.paves b{color:var(--muted)}
.retour-chap{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;margin:0 0 14px;padding:8px 12px;border:1px solid var(--sea);border-radius:8px;background:var(--sea-soft);font-size:15px}.retour-chap.bas{margin:18px 0 0}
.retour-chap a{font-weight:700;text-decoration:none;color:var(--sea)}.retour-chap span{color:var(--muted)}.retour-chap .suiv{margin-left:auto}
.ltoc li.avec-extras{display:flex;position:relative}.ltoc li.avec-extras>a:first-child{border-radius:6px 0 0 6px}
.ltoc li.avec-extras .plus-li{white-space:nowrap;flex:none;margin:0 0 0 -1px;padding:0 9px;display:flex;align-items:center;border:1px solid var(--sea);border-radius:0 6px 6px 0;font:700 12px var(--body);color:var(--sea);background:var(--sea-soft);cursor:pointer}
.ltoc li.avec-extras .plus-li:hover,.ltoc li.avec-extras .plus-li[aria-expanded=true]{background:var(--sea);color:var(--surface)}
.ltoc .paves-pop{position:absolute;left:0;top:100%;z-index:20;margin-top:4px;min-width:240px;max-width:min(380px,86vw);background:var(--surface);border:1px solid var(--sea);border-radius:8px;padding:6px;box-shadow:0 6px 18px rgba(0,0,0,.18)}
.ltoc .paves-pop[hidden]{display:none}
.ltoc .paves-pop a{display:block;border:0;background:none;border-radius:6px;padding:6px 9px;font-size:13px;line-height:1.3;color:var(--ink);text-decoration:none}.ltoc .paves-pop a:hover{background:var(--sea-soft);color:var(--sea)}
.plus-li,.vers-chap{margin-left:6px;padding:1px 8px;border:1px solid var(--sea);border-radius:999px;font-size:12px;text-decoration:none;color:var(--sea);background:var(--sea-soft)}
.vers-chap{font-weight:400}
.retour{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:45;display:flex;gap:8px;align-items:center;padding:6px 8px 6px 14px;background:var(--surface);border:1px solid var(--sea);border-radius:999px;box-shadow:var(--shadow)}
.retour a{font-weight:700;text-decoration:none}.retour button{border:0;background:none;font-size:16px}
.carte.extra{grid-column:1/-1}.extra-duo{display:flex;gap:10px}.extra-duo .cv{flex:0 0 92px}
#nav a span svg{display:block;margin:auto}
@media(min-width:821px){#nav .bloc.etat a{flex-basis:100%}}
#compte{font-weight:400;color:var(--muted)}
.tuiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px;margin:0 0 22px}
.tuile{display:flex;flex-direction:column;align-items:center;text-align:center;gap:2px;padding:14px 8px;background:var(--surface);border:1px solid var(--line);border-top:4px solid var(--sea);border-radius:10px;box-shadow:var(--shadow)}
.tuile b{font:700 26px/1.2 var(--display);color:var(--sea);font-variant-numeric:tabular-nums}.tuile span{font-weight:700}.tuile small{color:var(--muted);font-size:13px;line-height:1.3}
.hp{margin:0 0 22px;padding:16px;text-align:center;background:var(--sand);border-radius:10px;color:#16282b}.hp b{display:block;font:700 22px var(--display);margin-bottom:4px}
#resultats-titres a{display:block;padding:8px 12px;margin-top:6px;border:1px solid var(--line);border-radius:8px;background:var(--surface2);text-decoration:none;color:var(--ink)}
#resultats-titres a b{display:block;font-size:14px;color:var(--sea)}#resultats-titres>p{margin-top:8px;color:var(--muted)}
"""

CSS = """:root{--bg:#eef3ee;--surface:#fff;--surface2:#f5f8f4;--ink:#16282b;--muted:#566869;--line:#d3ddd5;--sea:#17757c;--sea-soft:#dbeeec;--marker:#c22f47;--sand:#f2e6c4;--shadow:0 1px 2px #16282b14,0 6px 18px #16282b0f;--display:"Outfit","Trebuchet MS",Verdana,sans-serif;--body:"Atkinson Hyperlegible","Segoe UI",Roboto,Helvetica,Arial,sans-serif;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){SOMBRE}}
:root[data-theme="dark"]{SOMBRE}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 var(--body);overflow-wrap:break-word}
button,input,select{font:inherit;color:inherit}button{cursor:pointer}a{color:var(--sea)}
img{max-width:100%;height:auto;vertical-align:middle}main img,.avatar img{vertical-align:baseline}
h1,h2,h3{font-family:var(--display);font-weight:700;line-height:1.15;text-wrap:balance}
:focus-visible{outline:3px solid var(--sea);outline-offset:2px}
#rail{position:fixed;top:0;bottom:0;left:0;width:248px;display:flex;flex-direction:column;gap:14px;padding:18px 12px;overflow-y:auto;background:var(--surface);border-right:1px solid var(--line);z-index:30}
.marque{display:flex;justify-content:center;align-items:center;gap:8px;padding:0 6px 12px;border-bottom:2px dashed var(--line);text-decoration:none;color:var(--ink)}
.marque .logo{width:180px}.marque .tetiere,.marque b,.accueil-logo{display:none}.marque b{font:700 21px var(--display)}
#nav{display:flex;flex-direction:column;gap:2px}
#nav a{display:flex;gap:10px;padding:8px 10px;border-radius:8px;text-decoration:none;color:var(--ink);font-weight:700;font-size:15px}
#nav a span{flex:0 0 20px;text-align:center;color:var(--muted)}#nav a em{margin-left:auto;font-style:normal;font-weight:400;color:var(--muted)}
#nav a:hover{background:var(--surface2)}#nav a.on{background:var(--sea-soft);color:var(--sea)}
#nav b{font-size:11px;text-transform:uppercase;letter-spacing:.09em;color:var(--muted);padding:12px 10px 3px}
#nav .bloc{display:flex;flex-wrap:wrap;gap:2px}#nav .bloc a{flex:1 1 auto}#nav .bloc+.bloc{border-top:1px dashed var(--line);margin-top:6px;padding-top:6px}
#nav .duo a{gap:6px;padding:8px 6px;font-size:14px}
.pied-rail{margin-top:auto}.pied-rail button{width:100%}#rail #bmenu{display:none}
#droite{margin-left:248px}
#top{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:14px;min-height:60px;padding:8px clamp(14px,3vw,40px);background:var(--bg);border-bottom:1px solid var(--line)}
#top b{font:700 18px var(--display);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
#top form{margin-left:auto;flex:0 1 360px}#top input{width:100%}
body[data-chap] #top{position:static}
.pied-rail button,#bmenu,.btn,.outils button,.musique button,.video button{min-height:40px;padding:6px 14px;border:1px solid var(--line);border-radius:8px;background:var(--surface2);font-weight:700;text-decoration:none;display:inline-flex;align-items:center;gap:6px}
.pied-rail button:hover,#bmenu:hover,.btn:hover,.outils button:hover,.musique button:hover,.video button:hover{border-color:var(--sea)}
.btn.plein{background:var(--sea);border-color:var(--sea);color:var(--surface)}
.btn.off{opacity:.45;cursor:default;border-style:dashed}
.tete{margin-bottom:18px}.tete h1{font-size:clamp(28px,4vw,36px)}.tete p{color:var(--muted);max-width:68ch;margin-top:4px}
.chercher{display:flex;gap:8px;flex-wrap:wrap}.chercher input{flex:1 1 12rem}
#trouves a{display:block;padding:10px 12px;margin-top:8px;border:1px solid var(--line);border-radius:8px;background:var(--surface2);text-decoration:none;color:var(--ink)}
#trouves a b{display:block;font-size:14px;color:var(--sea)}#trouves>p{margin-top:10px;color:var(--muted)}mark{background:var(--sand);color:inherit}
main p.hit{background:var(--sand);box-shadow:0 0 0 6px var(--sand)}
#page{max-width:1180px;margin:0 auto;padding:22px clamp(14px,3vw,40px) 80px;display:flow-root}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px;box-shadow:var(--shadow);margin-bottom:18px}
.sec{display:flex;align-items:center;gap:10px;font:700 14px var(--body);text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:4px 0 14px}
.sec::after{content:'';flex:1;border-top:2px dashed var(--line)}
.filtres{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}
input,select{padding:9px 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface);min-width:0}
.filtres select{flex:0 1 14rem}
#liste,#liste-r{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.carte{display:flex;gap:14px;padding:14px;background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow);text-decoration:none;color:inherit}
.carte:hover{border-color:var(--sea)}.carte h3 a{text-decoration:none;color:inherit}.carte .row{gap:8px}.carte .btn{min-height:34px;padding:3px 14px}
.cv{flex:0 0 92px;aspect-ratio:2/3;align-self:flex-start;border-radius:6px;overflow:hidden;background:var(--sea-soft);border:1px solid var(--line);display:grid;place-items:center;font:700 26px var(--display);color:var(--sea)}
.cv img{width:100%;height:100%;object-fit:fill}
.cv{position:relative}.cv .bandeau{position:absolute;left:0;bottom:6px;border-radius:0 4px 4px 0}
.bandeau{display:inline-block;padding:2px 6px;border-radius:4px;background:var(--marker);color:#fff;font:700 10px/1.3 sans-serif;letter-spacing:.06em}.bandeau.up{background:var(--sea);color:var(--surface)}
.nouv{margin-bottom:16px}.nouv h3{margin:12px 0 6px}.nouv ul{padding-left:20px}.nouv li{margin:4px 0}.nouv small{color:var(--muted)}
.suite{max-width:72ch;margin:28px auto 0;padding:14px 18px;border:2px solid var(--marker);border-radius:10px;background:var(--surface2)}.suite p{margin:4px 0}
.infos{display:flex;flex-direction:column;gap:6px;min-width:0;flex:1}.infos h3{font-size:21px}.infos small{color:var(--muted)}
.tag{display:inline-block;border:1px solid var(--line);background:var(--surface2);color:var(--muted);border-radius:999px;padding:0 .7em;margin:0 4px 4px 0;font-size:.8rem}
.tag.statut{color:#fff;font-weight:700;border-color:transparent}.tag.terminee{background:#1e7a46}.tag.en-cours{background:#1f65b7}.tag.hiatus{background:#9a5700}.tag.arretee{background:#6b6f80}.tag.incomplete{background:#8a3b6b}
.texte-page h2:not(.sec){margin:22px 0 8px;font-size:1.3em}.texte-page p,.texte-page ul{margin-bottom:.8em}.texte-page ul{padding-left:1.3em}.texte-page hr{margin:1.2em 22%}
.deroulant{background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow);margin-bottom:12px}
.deroulant>summary{padding:14px 18px;cursor:pointer;font:700 18px var(--display)}.deroulant>div{padding:4px 18px 10px;border-top:1px dashed var(--line)}.deroulant>div>p:first-child{margin-top:10px}
.detail{margin:8px 0;padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface2)}.detail summary{cursor:pointer;font-weight:700}
img.stk{width:68px;vertical-align:middle;border-radius:4px}img.smiley{vertical-align:middle}
.photo img{width:150px;height:150px;object-fit:cover;margin:0 4px 8px 0;border-radius:8px}
.nom-auteur{border:0;background:none;padding:0;font:inherit;font-weight:700;color:var(--sea);text-decoration:underline;cursor:pointer}
.tiroir .auteur-carte{display:block;margin:0}.tiroir .auteur-carte .gauche{margin-bottom:12px}
.site-carte{display:flex;gap:14px;align-items:flex-start;border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}
.site-carte h3{margin:0}.site-carte p{margin:4px 0 0}.site-carte .par{color:var(--muted)}
.site-icone{flex:none;position:relative;display:flex;align-items:center;justify-content:center;width:56px;height:56px;overflow:hidden;border-radius:12px;background:var(--surface2);font:700 22px var(--display)}
.site-icone img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:cover}
.ligne-auteur{display:flex;flex-wrap:wrap;align-items:center;gap:12px}.auteur-liens{display:flex;flex-wrap:wrap;align-items:center;gap:10px}.liens-fic{display:flex;flex-wrap:wrap;align-items:flex-start;gap:10px}#bienvenue{position:fixed;inset:0;z-index:1000;background:#16282b99;display:flex;align-items:center;justify-content:center;padding:16px}.bv-boite{background:var(--surface);color:var(--ink);border-radius:14px;box-shadow:var(--shadow);max-width:560px;max-height:90vh;overflow:auto;padding:22px 24px}.bv-boite h2{font-family:var(--display);margin:0 0 12px;color:var(--sea)}.bv-boite p{margin:0 0 12px;line-height:1.5}.bv-ok{margin-top:6px}.liens-impr{display:flex;flex-direction:column;gap:10px;margin-top:10px}.liens-impr>div{display:flex;flex-wrap:wrap;align-items:flex-start;gap:10px}
.menu-liens>summary{list-style:none;cursor:pointer}.menu-liens>summary::-webkit-details-marker{display:none}
.menu-liens>div{display:flex;flex-direction:column;margin-top:6px;border:1px solid var(--line);border-radius:8px;background:var(--surface2);overflow:hidden}
.menu-liens .choix{padding:8px 14px;text-decoration:none;font-weight:700}.menu-liens .choix+.choix{border-top:1px solid var(--line)}.menu-liens .choix:hover{background:var(--sea-soft)}
.jauge{height:6px;border-radius:3px;background:var(--line);overflow:hidden;margin-top:auto}.jauge i{display:block;height:100%;background:var(--sea)}
.tag.univers{background:var(--sea-soft);border-color:var(--sea);color:var(--sea);font-weight:700}
.fiche{display:flex;flex-wrap:wrap;gap:18px}.fiche .couv{width:min(220px,60%);aspect-ratio:2/3;object-fit:fill;height:auto;border-radius:8px;border:1px solid var(--line);margin:0 auto}
.fiche .texte{flex:1 1 260px;display:flex;flex-direction:column;gap:10px;align-items:flex-start}.fiche h1{font-size:clamp(26px,5vw,36px)}
.surnom,.auteur{color:var(--muted)}.avatar{font-size:11px}.avatar img{border-radius:8px}.avatar:empty{display:none}
progress{width:100%;height:8px;border:0;border-radius:4px;overflow:hidden;background:var(--line);accent-color:var(--sea);appearance:none}
progress::-webkit-progress-bar{background:var(--line)}progress::-webkit-progress-value{background:var(--sea)}progress::-moz-progress-bar{background:var(--sea)}
.row{display:flex;flex-wrap:wrap;gap:10px}
.ltoc h3{margin:16px 0 8px;font:700 13px var(--body);text-transform:uppercase;letter-spacing:.06em;color:var(--sea)}
.ltoc ul{list-style:none;display:flex;flex-wrap:wrap;gap:6px}
.ltoc li a{display:block;border:1px solid var(--line);background:var(--surface2);border-radius:6px;padding:7px 11px;text-decoration:none;color:var(--ink)}
.ltoc li a:hover{border-color:var(--sea)}.ltoc li.lu a{background:var(--sea-soft);color:var(--sea)}
#marques ul{list-style:none}#marques li{display:flex;gap:8px;margin-bottom:8px}
#marques li a{flex:1;min-width:0;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface2);text-decoration:none;color:var(--ink)}
#marques li button{flex:none;width:40px;border:1px solid var(--line);border-radius:8px;background:var(--surface2)}
#marques h3{margin:4px 0 8px}
.outils{position:sticky;top:0;z-index:15;display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:8px 0;margin-bottom:14px;background:var(--bg);border-bottom:1px solid var(--line)}
.outils .ou{order:-1;flex:1 1 100%;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px}
.outils .jauge{flex:1 1 100%;height:4px}
.lecture+.lecture{margin-top:34px;padding-top:30px;border-top:2px dashed var(--line)}
.haut,.bas{text-align:center;max-width:72ch;margin:0 auto}.haut .btn{margin-bottom:16px}.bas{padding-top:26px;color:var(--muted)}.bas h3{margin-bottom:12px;color:var(--ink)}
body.bloque{overflow:hidden}.masque{position:fixed;top:0;right:0;bottom:0;left:0;z-index:50;background:rgba(0,0,0,.65);display:flex;justify-content:flex-end}
.tiroir{width:min(520px,100%);height:100%;overflow-y:auto;overscroll-behavior:contain;background:var(--surface);padding:0 18px 40px}
.tiroir .entete{position:sticky;top:0;display:flex;gap:8px;align-items:center;padding:12px 0;background:var(--surface);border-bottom:1px solid var(--line);margin-bottom:12px;z-index:1}
.tiroir .entete .btn{white-space:nowrap}.tiroir .entete b{margin-right:auto;font:700 20px var(--display)}.tiroir .mq:not(:empty){margin-bottom:16px}
.tiroir .mq ul{list-style:none}.tiroir .mq li{display:flex;gap:8px;margin-bottom:8px}.tiroir .mq li a{flex:1;min-width:0;padding:8px 10px;border:1px solid var(--line);border-radius:8px;text-decoration:none;color:var(--ink)}.tiroir .mq li button{flex:none;width:40px;border:1px solid var(--line);border-radius:8px;background:var(--surface2)}
.ltoc li.ici a{background:var(--sea);border-color:var(--sea);color:var(--surface);font-weight:700}
main img.sf,.avatar img.sf{border-radius:0}
main img.blanc,.avatar img.blanc{background:#fff}
.lecture{max-width:72ch;margin:0 auto;font-size:calc(18px * var(--z,1))}
.lecture header{margin-bottom:18px}.lecture h2{font-size:1.5em}
.arc{font:700 13px var(--body);text-transform:uppercase;letter-spacing:.08em;color:var(--sea);margin-bottom:4px}
main{line-height:1.7}.image-debut{text-align:center}.image-debut img{max-width:min(100%,520px)}main p{margin:0 0 .6em;min-height:1em}main img{border-radius:6px}
hr{border:0;border-top:1px solid var(--line);margin:1.5em 22%}
.g{font-weight:bold}.i{font-style:italic}.s{text-decoration:underline}.b{text-decoration:line-through}.centre{text-align:center}
main .cit{margin:0 0 .3em 1em;padding:.35em .8em;background:var(--surface2);border-left:3px solid var(--muted);border-radius:0 6px 6px 0;font-size:.93em}
nav.pied{display:flex;justify-content:space-between;gap:8px;max-width:72ch;margin:28px auto 0;padding-top:18px;border-top:1px dashed var(--line)}
.saut{height:3.5rem}.musique{display:inline-block;max-width:100%}
#lecteur{position:fixed;right:10px;bottom:10px;z-index:40;width:216px;padding:7px;background:var(--surface);border:1px solid var(--line);border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.35)}
#lecteur div{display:flex;align-items:center;gap:6px;margin-bottom:6px;font-size:13px}#lecteur span{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#lecteur button{border:1px solid var(--line);background:var(--surface2);border-radius:6px;width:30px;height:28px}#lecteur iframe{display:block;width:200px;height:200px;border:0;border-radius:6px}
.video{display:block}.video button{text-align:left}.video iframe{display:block;width:100%;aspect-ratio:16/9;border:0;border-radius:6px;margin:.3em 0}.video iframe.court{max-width:340px;aspect-ratio:9/16}
.musique:has(.lecteur-drive){display:block}.lecteur-drive{display:block;max-width:420px;margin:.3em 0;border:1px solid var(--line);border-radius:10px;background:var(--surface);overflow:hidden}.lecteur-drive .barre{display:flex;align-items:center;gap:8px;padding:2px 4px 2px 8px;font-size:13px;line-height:1.3}.lecteur-drive .barre button{min-height:28px;padding:0 10px;font-size:13px}.lecteur-drive b{flex:1;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.lecteur-drive .cadre{display:block;height:80px;overflow:hidden}.lecteur-drive iframe{display:block;width:200%;height:160px;border:0;transform:scale(.5);transform-origin:0 0}
.musique:has(.lecteur-yt){display:block}.lecteur-yt{display:block;max-width:640px;margin:.3em 0;border:1px solid var(--line);border-radius:10px;background:var(--surface);overflow:hidden}.lecteur-yt .barre{display:flex;align-items:center;gap:8px;padding:2px 4px 2px 8px;font-size:13px;line-height:1.3}.lecteur-yt .barre button{min-height:28px;padding:0 10px;font-size:13px}.lecteur-yt b{flex:1;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.lecteur-yt iframe{display:block;width:100%;height:220px;border:0}
.musique button{text-align:left}.morte{color:var(--muted);font-size:.9em}
[hidden]{display:none!important}
@media(max-width:699px){.outils .btn,.outils button{padding:6px 10px;font-size:14px;min-height:36px}}
@media(max-width:820px){#rail{position:static;width:auto;flex-direction:row;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:8px 12px;border-right:0;border-bottom:1px solid var(--line)}
.marque{border:0;padding:0}.marque .logo{display:none}.marque .tetiere{display:block;width:44px;height:44px}.marque b{display:block}.accueil-logo{display:block;width:min(230px,64%);margin:0 auto 16px}#rail #bmenu{display:inline-flex}#nav,.pied-rail{display:none;flex:1 1 100%}body.menu #nav,body.menu .pied-rail{display:flex}body.menu .pied-rail{display:block}
#droite{margin-left:0}#top{position:static}#top b{display:none}#top form{flex:1}}
@media(min-width:700px){.outils .ou{order:0;flex:1 1 12rem}.fiche .couv{margin:0}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
""".replace("SOMBRE}", SOMBRE + "}")

LECTURE = r"""const d=document.body.dataset,k='fic:'+d.fic;
function lire(c,def){try{return JSON.parse(localStorage.getItem(c))??def}catch(x){return def}}
function noter(c,v){try{localStorage.setItem(c,JSON.stringify(v))}catch(x){}}
function etat(){return {lus:[],pos:{},marques:[],...lire(k,{})}}
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
// retour vers la fiction d'où l'on vient (liens entre chapitres, fiches/liens-chapitres.csv)
try{const r=JSON.parse(sessionStorage.getItem('retour')||'null');if(r&&r.s===d.fic)sessionStorage.removeItem('retour');
 else if(r){const b=el('div','','retour'),a=el('a','← Retour : '+r.t);a.href='../'+r.s+'/'+r.n+'.html#reprise';
  a.onclick=()=>sessionStorage.removeItem('retour');b.append(a,bouton('✕',()=>{sessionStorage.removeItem('retour');b.remove()}));document.body.append(b)}}catch(x){}
function liensCh(a){const L=(typeof LIENSCH==='undefined'?{}:LIENSCH)[d.fic],l=L&&L[a.dataset.n];if(!l||a.querySelector('.liens-ch'))return;
 const z=el('aside','','liens-ch'),f0=CATALOGUE.find(y=>y.slug===d.fic)||{},nom=a.querySelector('header h2')?.textContent||'';z.append(el('b','À lire aussi :'));
 l.forEach(x=>{if(!CATALOGUE.find(y=>y.slug===x.s))return;const b=el('a',x.t);b.href='../'+x.s+'/'+(x.n?x.n+'.html':'index.html');
  b.onclick=()=>{try{sessionStorage.setItem('retour',JSON.stringify({s:d.fic,n:+a.dataset.n,t:((f0.titre||'').split(' – ')[1]||f0.titre||'')+' · '+nom}))}catch(e){}};z.append(b)});
 if(z.childElementCount>1)a.querySelector('header').after(z)}
// tomes extras (fiches/paves/<tome extra>.csv) : « ＋N extras » au titre du chapitre ; dans un extra, retour au chapitre
const PV=typeof PAVES==='undefined'?{extras:{},chap:{}}:PAVES;
const tomeDe=s=>{const f=CATALOGUE.find(y=>y.slug===s);return f&&f.titre.includes(' – ')?f.titre.split(' – ')[1]:''};
function paves(a){const n=+a.dataset.n,h=a.querySelector('header');if(!h||a.dataset.paves)return;a.dataset.paves=1;
 const L=(PV.chap[d.fic]||{})[n],X=PV.extras[d.fic],q=X&&X.p[n];
 if(L){const b=el('button','＋'+L.length+(L.length>1?' extras':' extra'),'plus-paves'),z=el('aside','','paves');
  b.type='button';b.title='Extras à lire avec ce chapitre';b.setAttribute('aria-expanded','false');z.hidden=true;
  z.append(el('b','À lire avec ce chapitre :'));
  L.forEach(x=>{const l=el('a',x[2]);l.href='../'+x[0]+'/'+x[1]+'.html';z.append(l)});
  b.onclick=()=>{z.hidden=!z.hidden;b.setAttribute('aria-expanded',!z.hidden)};h.append(b);h.after(z)}
 if(q){const f=tomeDe(q[0]),nom=q[2]+(f&&X.de.length>1?' ('+f+')':''),mm=(PV.chap[q[0]]||{})[q[1]]||[],i=mm.findIndex(x=>x[0]===d.fic&&x[1]===n),
  haut=el('div','','retour-chap'),bas=el('div','','retour-chap bas'),r=()=>{const l=el('a','← Retour au '+nom.charAt(0).toLowerCase()+nom.slice(1));l.href='../'+q[0]+'/'+q[1]+'.html#reprise';return l};
  haut.append(r());if(mm.length>1)haut.append(el('span',(i+1)+' / '+mm.length+' pour ce chapitre'));
  bas.append(r());if(i>=0&&i<mm.length-1){const s=el('a','Extra suivant de ce chapitre : '+mm[i+1][2]+' →','suiv');s.href=mm[i+1][1]+'.html';bas.append(s)}
  h.after(haut);a.append(bas)}}
function bouton(t,f,c){const b=el('button',t,c);b.type='button';b.onclick=()=>f(b);return b}
let taille=lire('taille',100),sansFond=lire('sansfond',false);
function regler(p){taille=Math.min(180,Math.max(70,taille+p));document.documentElement.style.setProperty('--z',taille/100);noter('taille',taille)}
// stickers : version à fond transparent, préparée par le script
// mosaïques réduites à la largeur de l'écran ; captures d'écran qui se suivent collées entre elles
const em=i=>parseFloat(i.style.width)||0;
function lignes(p){const l=[[]];[...p.childNodes].forEach(n=>{if(n.nodeName==='BR')l.push([]);else l[l.length-1].push(n)});return l}
const seules=l=>l.every(n=>n.nodeName==='IMG'||(n.nodeType===3&&!n.textContent.trim()));
function composer(zone){zone.querySelectorAll('main:not([data-mis])').forEach(m=>{m.dataset.mis=1;let avant=null,vides=[];
 [...m.children].forEach(x=>{
  const vide=x.matches('.saut')||(x.tagName==='P'&&!x.textContent.trim()&&!x.querySelector('img'));
  if(vide){vides.push(x);return}
  let genre=null;
  if(x.tagName==='P'){const L=lignes(x),I=[...x.querySelectorAll('img')];
   if(I.length&&!x.textContent.trim()&&I.every(i=>em(i)>=18)&&L.every(seules)){genre='capture';x.replaceChildren(...I);x.classList.add('capture')}
   else{let rangs=0;const neuf=[];
    L.forEach((l,k)=>{const i=l.filter(n=>n.nodeName==='IMG'),w=i.reduce((t,n)=>t+em(n),0);
     if(i.length>1&&seules(l)&&i.every(em)&&w<=46){const r=document.createElement('span');r.className='rang';r.style.maxWidth=w+'em';
      i.forEach(n=>{n.style.flex=em(n)+' 1 0';r.append(n)});neuf.push({r:1,n:[r]});rangs++}else neuf.push({r:0,n:l})});
    if(rangs){x.replaceChildren();neuf.forEach((l,k)=>{if(k&&!l.r&&!neuf[k-1].r)x.append(document.createElement('br'));x.append(...l.n)});
     if(rangs===neuf.length){genre='mosaique';x.classList.add('mosaique')}}}}
  if(genre&&avant&&avant.genre===genre){vides.forEach(v=>v.hidden=true);avant.x.classList.add('colle')}
  avant={genre,x};vides=[]})})}
// images « à agrandir » (data-grand) : petites avec un +, en grand au clic
function agrandissables(zone){zone.querySelectorAll('img[data-grand]').forEach(i=>{if(i.parentNode.classList.contains('zoom'))return;
 const z=document.createElement('span'),petit=i.style.width;z.className='zoom';z.tabIndex=0;z.setAttribute('role','button');z.setAttribute('aria-label','Agrandir l’image');
 i.replaceWith(z);z.append(i);const basculer=v=>{v.preventDefault();v.stopPropagation();const g=z.classList.toggle('grand');z.style.width=g?(i.dataset.grand||'60%'):'';i.style.width=g?'100%':petit;z.setAttribute('aria-label',g?'Réduire l’image':'Agrandir l’image')};
 z.addEventListener('click',basculer);z.addEventListener('keydown',v=>{if(v.key==='Enter'||v.key===' ')basculer(v)})})}
// data-sf : "1" = fond blanc retiré ici, à la demande ; "fond" = image déjà transparente, posée sur du blanc ;
// un chemin = copie transparente enregistrée (anciennes pages)
const DETOURES=new Map();
function detourer(i){const l=i.naturalWidth,h=i.naturalHeight,c=document.createElement('canvas');c.width=l;c.height=h;
 const x=c.getContext('2d');x.drawImage(i,0,0);const im=x.getImageData(0,0,l,h),p=im.data,vu=new Uint8Array(l*h),pile=[];
 const voir=n=>{if(!vu[n]&&Math.min(p[4*n],p[4*n+1],p[4*n+2])>=232){vu[n]=1;pile.push(n)}};
 for(let a=0;a<l;a++){voir(a);voir((h-1)*l+a)}for(let b=0;b<h;b++){voir(b*l);voir(b*l+l-1)}
 while(pile.length){const n=pile.pop(),a=n%l;p[4*n+3]=0;if(a)voir(n-1);if(a<l-1)voir(n+1);if(n>=l)voir(n-l);if(n<l*(h-1))voir(n+l)}
 x.putImageData(im,0,0);return c.toDataURL('image/webp',.9)}
function fond(i){const v=i.dataset.sf,o=i.dataset.o=i.dataset.o||i.getAttribute('src');
 const poser=(s,sf)=>{if(i.getAttribute('src')!==s)i.setAttribute('src',s);i.classList.toggle('sf',sf)};
 if(v==='fond'){i.classList.toggle('blanc',!sansFond);i.classList.toggle('sf',sansFond)}
 else if(!sansFond)poser(o,false);
 else if(v!=='1')poser(v,true);
 else if(DETOURES.has(o))poser(DETOURES.get(o),true);
 else if(i.complete&&i.naturalWidth&&i.getAttribute('src')===o){try{DETOURES.set(o,detourer(i))}catch(e){return}poser(DETOURES.get(o),true)}
 else i.addEventListener('load',()=>fond(i),{once:true})}
function stickers(zone){agrandissables(zone);composer(zone);decorer(zone);zone.querySelectorAll('img[data-sf]').forEach(fond)}
const nomFond=()=>sansFond?'◧ Stickers sans fond':'◨ Stickers avec fond';
function boutonFond(c){return bouton(nomFond(),b=>{sansFond=!sansFond;noter('sansfond',sansFond);stickers(document);b.textContent=nomFond()},c)}
function listeMarques(zone,ouvrir){const l=etat().marques;zone.replaceChildren();if(!l.length)return false;
 const u=el('ul');l.forEach(q=>{const li=el('li'),a=el('a',q.titre+(q.t?' : « '+q.t+'… »':''));a.href=q.c+'.html#m'+q.d;
  if(ouvrir)a.onclick=v=>{v.preventDefault();ouvrir(q)};
  li.append(a,bouton('✕',()=>{const s=etat();s.marques=s.marques.filter(y=>y.d!==q.d);noter(k,s);listeMarques(zone,ouvrir)}));u.append(li)});
 zone.append(el('h3','Marque-pages'),u);return true}
// titres et états des vidéos, relevés par le script (assets/videos.js)
// SoundCloud et Vocaroo : un bouton, puis le lecteur dans le texte.
// Les sons privés de SoundCloud ne s'ouvrent qu'avec leur adresse « api » et leur clé.
const SOUNDCLOUD={"https://on.soundcloud.com/t49He":["https://api.soundcloud.com/tracks/1166063398","We Wish You a Merry Christmas by Simon Beck 3"],"https://soundcloud.com/anime-enix/28-m27":["https://api.soundcloud.com/tracks/235171951","28. M27 by Animenix"],"https://soundcloud.com/hector-dauphin/1a-1/s-he0gpVKeAoQ":["https://api.soundcloud.com/tracks/1788030889?secret_token=s-he0gpVKeAoQ","昏き玉座 (1) by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/7-weights/s-K5OkNreZAPd":["https://api.soundcloud.com/tracks/1786889839?secret_token=s-K5OkNreZAPd","7 - Weights by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/brothers-in-arms/s-zR9q6zZc82E":["https://api.soundcloud.com/tracks/1837367334?secret_token=s-zR9q6zZc82E","Brothers In Arms by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/creepy-anxiety/s-v9PMf1S3Xm9":["https://api.soundcloud.com/tracks/1814634933?secret_token=s-v9PMf1S3Xm9","Creepy anxiety by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/dead-angle/s-utpSFpSBkeq":["https://api.soundcloud.com/tracks/1788461212?secret_token=s-utpSFpSBkeq","Dead Angle by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/fascism/s-P3fG861Iyp3":["https://api.soundcloud.com/tracks/1790227114?secret_token=s-P3fG861Iyp3","Fascism by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/golden-sneer/s-WrK20QlMmxS":["https://api.soundcloud.com/tracks/1810057764?secret_token=s-WrK20QlMmxS","Golden Sneer by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/goldenslaughterer/s-I77obfAlNFj":["https://api.soundcloud.com/tracks/1830354462?secret_token=s-I77obfAlNFj","Goldenslaughterer by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/gray-empty-smile/s-atH3VP6JxU2":["https://api.soundcloud.com/tracks/1792741702?secret_token=s-atH3VP6JxU2","Gray Empty Smile by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/itsuka-no-daichi-e/s-pR4kJlSpVSY":["https://api.soundcloud.com/tracks/1826431119?secret_token=s-pR4kJlSpVSY","Itsuka No Daichi E by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/k6xrgdiuc7wd/s-Wlsv7UmmK4H":["https://api.soundcloud.com/tracks/1801079394?secret_token=s-Wlsv7UmmK4H","木の棒 by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/lie-lies-lies-lie/s-pyuRr81eypb":["https://api.soundcloud.com/tracks/1835877579?secret_token=s-pyuRr81eypb","Lie Lies Lies Lie by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/mado-to-hikari/s-vvmxyjF2o5o":["https://api.soundcloud.com/tracks/1820424816?secret_token=s-vvmxyjF2o5o","Mado To Hikari by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/nocturne/s-jFUXZd2yaYh":["https://api.soundcloud.com/tracks/1809177462?secret_token=s-jFUXZd2yaYh","Nocturne by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/not-tomorrow/s-aGi02GLFPfq":["https://api.soundcloud.com/tracks/1788028057?secret_token=s-aGi02GLFPfq","Not Tomorrow by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/on-the-green-road/s-hTNfHtqysjw":["https://api.soundcloud.com/tracks/1820424900?secret_token=s-hTNfHtqysjw","On The Green Road by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/red-dread/s-HyvI2yIwsbX":["https://api.soundcloud.com/tracks/1794789859?secret_token=s-HyvI2yIwsbX","Red Dread by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/requiem-for-fallen-angels/s-oj6qKvCYQ0X":["https://api.soundcloud.com/tracks/1788028228?secret_token=s-oj6qKvCYQ0X","Requiem For Fallen Angels by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/requiem-for-the-disaster/s-q2SQMsJGQBY":["https://api.soundcloud.com/tracks/1836050757?secret_token=s-q2SQMsJGQBY","Requiem For The Disaster by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/schizophrenia/s-00UmQo3ZD96":["https://api.soundcloud.com/tracks/1807839162?secret_token=s-00UmQo3ZD96","SCHIZOPHRENIA by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/shoese-of-glass/s-Zj8ncd5NHyd":["https://api.soundcloud.com/tracks/1806183348?secret_token=s-Zj8ncd5NHyd","Shoese Of Glass by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/siren/s-w2uEwDtz8Ca":["https://api.soundcloud.com/tracks/1800333517?secret_token=s-w2uEwDtz8Ca","Siren by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/smile-less-soiree/s-ElClc2SV3mI":["https://api.soundcloud.com/tracks/1813014876?secret_token=s-ElClc2SV3mI","Smile - Less Soiree by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/soldiers-of-the-sea/s-OmmxQnAzwHB":["https://api.soundcloud.com/tracks/1788029830?secret_token=s-OmmxQnAzwHB","Soldiers Of The Sea by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/system-zero/s-H0MFbDveH9j":["https://api.soundcloud.com/tracks/1797949420?secret_token=s-H0MFbDveH9j","System Zero by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/the-great-detective-knows/s-VBC3w6pkArA":["https://api.soundcloud.com/tracks/1788469522?secret_token=s-VBC3w6pkArA","The Great Detective Knows by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/the-sun-rises-for-ones-who-smile/s-XWK3xZlBqSO":["https://api.soundcloud.com/tracks/1798582702?secret_token=s-XWK3xZlBqSO","The Sun Rises For Ones Who Smile by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/winter/s-RoZIlsrPJ3v":["https://api.soundcloud.com/tracks/1809898350?secret_token=s-RoZIlsrPJ3v","Winter by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/yoru-no-himawari/s-MPE9lYDsHp5":["https://api.soundcloud.com/tracks/1788031018?secret_token=s-MPE9lYDsHp5","Yoru No Himawari by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/yuria-ai-no/s-jykHTTQgAi6":["https://api.soundcloud.com/tracks/1788029968?secret_token=s-jykHTTQgAi6","Yuria Ai No by Sinoza-Burger"],"https://soundcloud.com/patate-910733317/heaven-is-a-place-on-earth/s-JPQoXnVd0Fx":["https://api.soundcloud.com/tracks/2081812812?secret_token=s-JPQoXnVd0Fx","Heaven Is A Place On Earth by Patate"],"https://soundcloud.com/patate-910733317/masquerade-of-lies/s-aV8FP4n7q0T":["https://api.soundcloud.com/tracks/2081817453?secret_token=s-aV8FP4n7q0T","Masquerade of Lies by Patate"],"https://soundcloud.com/patatechaude316/7-weights/s-wCzKrCbKZ2F":["https://api.soundcloud.com/tracks/1474529086?secret_token=s-wCzKrCbKZ2F","7-Weights by Patatechaude316"],"https://soundcloud.com/patatechaude316/briefing/s-AMmP01eaPaR":["https://api.soundcloud.com/tracks/1479800569?secret_token=s-AMmP01eaPaR","Briefing by Patatechaude316"],"https://soundcloud.com/patatechaude316/gengaozo-1/s-GFaQgx4wu8I":["https://api.soundcloud.com/tracks/1465428448?secret_token=s-GFaQgx4wu8I","Gengaozo by Patatechaude316"],"https://soundcloud.com/patatechaude316/hesitation/s-nzYTsPhYRXS":["https://api.soundcloud.com/tracks/1484494396?secret_token=s-nzYTsPhYRXS","Hesitation by Patatechaude316"],"https://soundcloud.com/patatechaude316/leirion-giftent/s-X5IqnVLTEyJ":["https://api.soundcloud.com/tracks/1474449541?secret_token=s-X5IqnVLTEyJ","Leirion Gift by Patatechaude316"],"https://soundcloud.com/patatechaude316/moon-1/s-QcDmxUfORa4":["https://api.soundcloud.com/tracks/1474490434?secret_token=s-QcDmxUfORa4","Moon by Patatechaude316"],"https://soundcloud.com/patatechaude316/moon-princessre/s-aUn14ni4mcZ":["https://api.soundcloud.com/tracks/1488278347?secret_token=s-aUn14ni4mcZ","Moon Princessre by Patatechaude316"],"https://soundcloud.com/patatechaude316/onlymp3to-zero-no-kiseki-ost-on-the-green-road-vrqztgxxogq-256k-1656149451664-1/s-uKAYMbSUTp2":["https://api.soundcloud.com/tracks/1484432344?secret_token=s-uKAYMbSUTp2","On the green road by Patatechaude316"],"https://soundcloud.com/patatechaude316/requiem/s-hbcGEapItXU":["https://api.soundcloud.com/tracks/1490051278?secret_token=s-hbcGEapItXU","Requiem by Patatechaude316"],"https://soundcloud.com/patatechaude316/tension-1/s-rmYZ6lBwp7q":["https://api.soundcloud.com/tracks/1474535506?secret_token=s-rmYZ6lBwp7q","Tension by Patatechaude316"],"https://soundcloud.com/patatechaude316/yoru-no-himawari/s-J7QjgpbOgb1":["https://api.soundcloud.com/tracks/1488838732?secret_token=s-J7QjgpbOgb1","Yoru No Himawari by Patatechaude316"],"https://soundcloud.com/spin0zaburger/escape/s-4Mp1iCoPJ6j":["https://api.soundcloud.com/tracks/1576770047?secret_token=s-4Mp1iCoPJ6j","Escape by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/i-believe-in-you/s-09QECGlHZS1":["https://api.soundcloud.com/tracks/1586286419?secret_token=s-09QECGlHZS1","I Believe In You by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/nighteyes/s-DaCxIDUBY3I":["https://api.soundcloud.com/tracks/1575311110?secret_token=s-DaCxIDUBY3I","Nighteyes by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/pure-furies/s-d36rlSVzy7I":["https://api.soundcloud.com/tracks/1567195819?secret_token=s-d36rlSVzy7I","Pure Furies by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/thanks-for-all-people/s-ZhRYtinroGF":["https://api.soundcloud.com/tracks/1586280331?secret_token=s-ZhRYtinroGF","Thanks For All People by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/the-lords-in-his-heaven/s-slNTgOXPhuR":["https://api.soundcloud.com/tracks/1586117223?secret_token=s-slNTgOXPhuR","The Lord's In His Heaven by Spin0zaBurger"]};
const SONS_MORTS=["https://soundcloud.com/spin0zaburger/deep-blue-jeer/s-OgvqgQASUIk", "https://soundcloud.com/spin0zaburger/magan-kaihou-1/s-j4QmhpvoQGO"];
function sons(zone){zone.querySelectorAll('a[href*="soundcloud.com/"],a[href*="vocaroo.com/"],a[href*="voca.ro/"]').forEach(a=>{
 if(a.closest('.musique'))return;
 const u=a.href.split(/[?#]/)[0].replace(/[).,;\/]+$/,'');if(SONS_MORTS.includes(u))return;
 let src,h,nom;
 if(u.includes('soundcloud.com/')){const s=SOUNDCLOUD[u];
  src='https://w.soundcloud.com/player/?auto_play=true&visual=false&url='+encodeURIComponent(s?s[0]:u);h=166;nom=s&&s[1]||'SoundCloud'}
 else{const m=u.match(/(?:voca\.ro|vocaroo\.com)\/(\w+)$/);if(!m)return;src='https://vocaroo.com/embed/'+m[1]+'?autoplay=0';h=60;nom='Vocaroo'}
 const z=el('span','','musique'),b=el('button','▶ '+(nom==='Vocaroo'?'Écouter le Vocaroo':nom));b.type='button';
 b.dataset.son=src;b.dataset.h=h;b.dataset.nom=nom;a.before(z);z.append(b,' ',a);if(a.textContent.trim().startsWith('http'))a.hidden=true})}
function decorer(zone){sons(zone);const V=typeof VIDEOS==='undefined'?{}:VIDEOS;zone.querySelectorAll('.musique button:not([data-vu]),.video button:not([data-vu])').forEach(b=>{b.dataset.vu=1;
 const i=b.dataset.v,v=V[i];if(!v)return;if(v.d){b.dataset.d=v.d;const u=b.parentNode.querySelector('a');if(u&&u.textContent.trim().startsWith('http'))u.hidden=true;b.dataset.nom=v.t;if(v.t)b.textContent='▶ '+v.t;return}
 if(v.r){b.dataset.v=v.r;b.dataset.t=0;b.textContent=b.closest('.video')?'▶ Voir la vidéo (autre version)':'▶ Musique d\'ambiance (autre version)';return}
 const nom=v.t||'titre inconnu';b.dataset.nom=v.t;
 if(v.e==='ok'){if(v.t)b.textContent='▶ '+v.t;return}
 const s=el('span','','morte'),a=el('a',v.e==='restreinte'?'Ouvrir sur YouTube':'Chercher une autre version');a.target='_blank';a.rel='noopener';
 a.href=v.e==='restreinte'||!v.t?'https://www.youtube.com/watch?v='+i:'https://www.youtube.com/results?search_query='+encodeURIComponent(v.t);
 if(v.e!=='restreinte'&&!v.t)a.textContent='Voir le lien';
 s.append((v.e==='restreinte'?'♪ Lecture impossible ici : ':'✖ Vidéo indisponible : ')+nom+' · ',a);b.replaceWith(s)})}
// un seul petit lecteur, fixe : la musique continue pendant le défilement
// un seul son à la fois : retirer un cadre coupe son son, son bouton revient
function arreter(){document.getElementById('lecteur')?.remove();document.querySelectorAll('.lecteur-drive,.lecteur-yt,.video iframe').forEach(x=>x.replaceWith(x.bouton))}
document.addEventListener('click',v=>{const b=v.target.closest('.musique button');if(!b||!(b.dataset.v||b.dataset.son))return;arreter();
 if(b.dataset.son){const z=el('span','','lecteur-yt'),t=el('span','','barre'),f=document.createElement('iframe');
  t.append(el('b','♪ '+b.dataset.nom),bouton('✕ Fermer',arreter));
  f.src=b.dataset.son;f.style.height=b.dataset.h+'px';f.allow='autoplay; encrypted-media';f.title=b.dataset.nom;
  z.bouton=b;z.append(t,f);b.replaceWith(z);return}
 // musique sur Drive : lecteur dans le texte, à la place du bouton
 if(b.dataset.d){const z=el('span','','lecteur-drive'),t=el('span','','barre'),g=document.createElement('iframe');
  t.append(el('b','♪ '+(b.dataset.nom||'Musique d\'ambiance')),bouton('✕ Fermer',arreter));
  g.src='https://drive.google.com/file/d/'+b.dataset.d+'/preview';g.allow='autoplay';g.title='Lecteur Google Drive';
  const c=el('span','','cadre');c.append(g);z.bouton=b;z.append(t,c);b.replaceWith(z);return}
 // musique sur YouTube : lecteur dans le texte, à la place du bouton
 const z=el('span','','lecteur-yt'),t=el('span','','barre'),f=document.createElement('iframe');
 t.append(el('b','♪ '+(b.dataset.nom||'Musique d\'ambiance')),bouton('✕ Fermer',arreter));
 f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1&start='+b.dataset.t;
 f.allow='autoplay; encrypted-media';f.referrerPolicy='strict-origin-when-cross-origin';f.title='Lecteur YouTube';
 z.bouton=b;z.append(t,f);b.replaceWith(z)});
// vidéo à regarder : lecteur en grand, dans le texte, à la place du bouton
document.addEventListener('click',v=>{const b=v.target.closest('.video button');if(!b)return;arreter();
 const f=document.createElement('iframe');f.bouton=b;if(b.dataset.court)f.className='court';
 f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1&start='+b.dataset.t;
 f.allow='autoplay; encrypted-media; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';f.title=b.dataset.nom||'Vidéo YouTube';
 b.replaceWith(f)});

if(d.chap){
 const total=(CATALOGUE.find(f=>f.slug===d.fic)||{}).n||+d.chap,page=document.getElementById('page'),pied=page.querySelector('nav.pied');
 const flux=el('div'),haut=el('div','','haut'),bas=el('div','','bas'),premier=page.querySelector('article.lecture');
 premier.dataset.n=d.chap;premier.before(haut,flux,bas);flux.append(premier);stickers(premier);liensCh(premier);paves(premier);
 let courant=+d.chap,occupe=false,continu=true,pret=false,minuteur;
 const barre=el('div','','outils'),ou=el('span','','ou'),jauge=el('div','','jauge'),trait=el('i');jauge.append(trait);
 const art=n=>flux.querySelector('article[data-n="'+n+'"]');
 const nomDe=a=>[...a.querySelectorAll('header>*')].map(x=>x.textContent).join(' · ');
 const paras=()=>[...art(courant).querySelectorAll('main>p')];
 const hb=()=>barre.offsetHeight;
 // premier paragraphe visible sous la barre, et part déjà lue de ce paragraphe
 const ici=()=>{const h=hb(),ps=paras(),i=Math.max(0,ps.findIndex(p=>p.getBoundingClientRect().bottom>h+1));
  const r=ps[i]?.getBoundingClientRect();return {i,f:r&&r.height?Math.max(0,(h-r.top)/r.height):0,t:(ps[i]?.textContent||'').trim().slice(0,80)}};
 const aller=q=>{const ps=paras();let p=ps[q.i];if(q.t&&!p?.textContent.trim().startsWith(q.t))p=ps.find(x=>x.textContent.trim().startsWith(q.t))||p;
  if(p){const r=p.getBoundingClientRect();scrollTo(0,scrollY+r.top+q.f*r.height-hb())}};
 const garder=()=>{const e=etat();e.dernier=courant;e.pos[courant]=ici();if(!e.lus.includes(courant))e.lus.push(courant);noter(k,e)};
 function suivre(){const h=hb(),l=[...flux.children],a=l.find(x=>x.getBoundingClientRect().bottom>h+40)||l[l.length-1],n=+a.dataset.n;
  if(n!==courant){courant=n;try{history.replaceState(null,'',n+'.html')}catch(x){}}
  const nom=nomDe(a),r=a.getBoundingClientRect(),f=Math.min(1,Math.max(0,(innerHeight-r.top)/(r.height||1)));
  ou.textContent=nom;document.title=nom;trait.style.width=100*(n-1+f)/total+'%'}
 async function chercher(n){const r=await fetch(n+'.html');if(!r.ok)throw new Error(r.status);
  const doc=new DOMParser().parseFromString(await r.text(),'text/html'),a=document.importNode(doc.querySelector('article.lecture'),true);
  a.dataset.n=n;stickers(a);liensCh(a);paves(a);return a}
 function bords(){const a=+flux.firstElementChild.dataset.n,b=+flux.lastElementChild.dataset.n;
  haut.replaceChildren();if(continu&&a>1)haut.append(bouton('↑ Chapitre précédent',avant,'btn'));
  if(!continu)return;pied.hidden=true;bas.replaceChildren();
  if(b>=total){const s=el('a','☰ Sommaire','btn plein');s.href='index.html';s.onclick=v=>{v.preventDefault();sommaire()};bas.append(el('h3','Fin'),s)}
  else bas.append(el('p','Chargement de la suite…'))}
 // les chapitres suivants s'ajoutent avant qu'on arrive en bas
 async function remplir(){if(occupe||!continu)return;occupe=true;
  try{let b;while((b=+flux.lastElementChild.dataset.n)<total&&bas.getBoundingClientRect().top<innerHeight+2500){
    const a=await chercher(b+1);if(+flux.lastElementChild.dataset.n!==b)continue;flux.append(a);bords()}}
  catch(x){continu=false;pied.hidden=false;bas.replaceChildren();haut.replaceChildren()}
  occupe=false}
 async function avant(){const x=flux.firstElementChild,y=x.getBoundingClientRect().top,a=await chercher(+x.dataset.n-1);
  flux.prepend(a);bords();scrollBy(0,x.getBoundingClientRect().top-y);suivre()}
 async function ouvrir(n,q){fermer();
  try{if(!art(n)){const a=await chercher(n);pret=false;flux.replaceChildren(a)}}catch(x){location.href=n+'.html'+(q?'#m'+q.d:'');return}
  courant=n;bords();try{history.replaceState(null,'',n+'.html')}catch(x){}
  if(q){aller(q);await remplir();aller(q)}else scrollTo(0,scrollY+art(n).getBoundingClientRect().top-hb()-8);
  pret=true;suivre();garder();remplir()}
 // sommaire par-dessus la page
 let masque;
 function fermer(){if(masque){masque.remove();masque=null;document.body.classList.remove('bloque')}}
 async function sommaire(){let doc;
  try{const r=await fetch('index.html');if(!r.ok)throw 0;doc=new DOMParser().parseFromString(await r.text(),'text/html')}catch(x){location.href='index.html';return}
  fermer();masque=el('div','','masque');const f=el('div','','tiroir ltoc'),t=el('div','','entete'),m=el('div','','mq'),fiche=el('a','Fiche','btn');
  fiche.href='index.html';t.append(el('b','Sommaire'),fiche,bouton('✕ Fermer',fermer,'btn'));
  const s=document.importNode(doc.querySelector('.ltoc'),true);s.querySelector('h2')?.remove();
  const lus=etat().lus;s.querySelectorAll('li').forEach(li=>{const n=+li.id.slice(1);li.removeAttribute('id');if(lus.includes(n))li.classList.add('lu');
   if(n===courant)li.classList.add('ici');li.querySelector('a').onclick=v=>{v.preventDefault();ouvrir(n)};
   const L=(PV.chap[d.fic]||{})[n];if(L){const a=el('a','＋'+L.length,'plus-li');a.href='../'+L[0][0]+'/'+L[0][1]+'.html';
    a.title=L.length+(L.length>1?' extras':' extra')+' avec ce chapitre : '+L[0][2];li.classList.add('avec-extras');li.append(a)}});
  listeMarques(m,q=>ouvrir(q.c,q));f.append(t,m,...s.childNodes);masque.append(f);masque.onclick=v=>{if(v.target===masque)fermer()};
  document.body.append(masque);document.body.classList.add('bloque');f.querySelector('.ici')?.scrollIntoView({block:'center'})}
 addEventListener('keydown',v=>{if(v.key==='Escape')fermer()});
 const changer=p=>{const q=ici();regler(p);aller(q);garder()};
 const so=bouton('☰ Sommaire',sommaire,'btn');
 barre.append(ou,so,bouton('A−',()=>changer(-10)),bouton('A+',()=>changer(10)),
  bouton('🔖 Marquer',b=>{const e=etat();e.marques=[{c:courant,...ici(),titre:nomDe(art(courant)),d:Date.now()},...e.marques].slice(0,60);
   noter(k,e);b.textContent='🔖 Ajouté';setTimeout(()=>b.textContent='🔖 Marquer',1500)}));
 if(CATALOGUE.find(f=>f.slug===d.fic))barre.append(boutonFond());
 barre.append(jauge);page.prepend(barre);regler(0);ou.textContent=nomDe(premier);
 history.scrollRestoration='manual';
 addEventListener('load',async()=>{const h=location.hash,e=etat(),ps=paras();let q=null;
  if(h==='#reprise')q=e.pos[courant];else if(h.startsWith('#m'))q=e.marques.find(x=>x.d===+h.slice(2));
  else if(h.startsWith('#q=')){const plat=t=>t.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/’/g,"'"),m=plat(decodeURIComponent(h.slice(3))),i=ps.findIndex(p=>plat(p.textContent).includes(m));if(i>=0){ps[i].classList.add('hit');q={i,f:0}}}
  else if(performance.getEntriesByType('navigation')[0]?.type!=='navigate')q=e.pos[courant];
  bords();if(q){aller(q);await remplir();aller(q)}
  setTimeout(()=>{pret=true;suivre();const e=etat();e.dernier=courant;if(!e.lus.includes(courant))e.lus.push(courant);noter(k,e);remplir()},100)});
 addEventListener('scroll',()=>{if(!pret)return;suivre();remplir();clearTimeout(minuteur);minuteur=setTimeout(garder,250)},{passive:true});
 addEventListener('pagehide',()=>{if(pret)garder()});
}else{regler(0);stickers(document);
 {const f0=CATALOGUE.find(x=>x.slug===d.fic),S=f0&&f0.titre.split(' – ')[0],fr=f0?CATALOGUE.filter(x=>!x.cache&&x.slug!==d.fic&&x.titre.split(' – ')[0]===S):[],
  rg=f=>{const s=f.titre.split(' – ')[1]||'',n=+(s.match(/\d+/)||[0])[0];return (/extra/i.test(s)?3000:s.startsWith('Tome')?0:s.startsWith('Spin')?1000:2000)+n};
  if(fr.length){const z=el('div','','autres');z.append(el('b','Autres tomes :'));fr.sort((a,b)=>rg(a)-rg(b)).forEach(f=>{const a=el('a',f.titre.split(' – ')[1]||f.titre,'btn');a.href='../'+f.slug+'/index.html';z.append(a)});
   {const t=document.querySelector('.fiche .texte'),l=t&&t.querySelector('.liens-impr,.liens-fic');if(t)l?t.insertBefore(z,l):t.append(z)}}}
// tomes extras : bouton vers le tome extra et pastilles « ＋N » dans le sommaire ; dans un tome extra, d'où il vient
 {const t=document.querySelector('.fiche .texte'),l=t&&t.querySelector('.liens-impr,.liens-fic'),mettre=z=>l?t.insertBefore(z,l):t.append(z),
  E=Object.entries(PV.extras).filter(([s,x])=>x.de.includes(d.fic)&&CATALOGUE.find(y=>y.slug===s)?.cache),Y=PV.extras[d.fic];
  if(t&&E.length){let z=t.querySelector('.autres');const neuf=!z;if(neuf){z=el('div','','autres');z.append(el('b','Autres tomes :'))}
   E.forEach(([s])=>{const a=el('a','Tome extra','btn');a.href='../'+s+'/index.html';z.append(a)});if(neuf)mettre(z)}
  if(t&&Y){const z=el('div','','autres');z.append(el('b','À lire en parallèle de :'));Y.de.forEach(s=>{const f=CATALOGUE.find(y=>y.slug===s);if(!f)return;const a=el('a',f.titre,'btn');a.href='../'+s+'/index.html';z.append(a)});mettre(z)}
  const C=PV.chap[d.fic]||{};
  document.addEventListener('click',e=>{if(!e.target.closest('.avec-extras'))document.querySelectorAll('.paves-pop').forEach(x=>x.hidden=true)});
  for(const n in C){const li=document.getElementById('c'+n);if(!li)continue;const b=el('button','＋'+C[n].length,'plus-li'),p=el('div','','paves-pop');b.type='button';
   b.title=C[n].length+(C[n].length>1?' extras':' extra')+' avec ce chapitre';b.setAttribute('aria-expanded','false');p.hidden=true;
   C[n].forEach(x=>{const a=el('a',x[2]);a.href='../'+x[0]+'/'+x[1]+'.html';p.append(a)});
   b.onclick=e=>{e.preventDefault();const o=p.hidden;document.querySelectorAll('.paves-pop').forEach(y=>y.hidden=true);p.hidden=!o;b.setAttribute('aria-expanded',String(o))};
   li.classList.add('avec-extras');li.append(b,p)}
  if(Y)document.querySelectorAll('.ltoc h3,.ltoc h4').forEach(h=>{let u=h.nextElementSibling;while(u&&u.tagName!=='UL')u=u.nextElementSibling;const li=u&&u.querySelector('li'),q=li&&Y.p[+li.id.slice(1)];
   if(q){const a=el('a','↩ chapitre','vers-chap');a.href='../'+q[0]+'/'+q[1]+'.html';h.append(' ',a)}})}
const e=etat(),b=document.querySelector('progress');b.value=e.lus.filter(n=>n<=b.max).length;
 e.lus.forEach(n=>document.getElementById('c'+n)?.classList.add('lu'));
 if(e.dernier&&e.dernier<=b.max){const a=document.getElementById('reprendre');a.href=e.dernier+'.html#reprise';a.hidden=false;document.getElementById('debut').classList.remove('plein')}
 // nom de l'auteur : sa fiche par-dessus la page
 {const f0=CATALOGUE.find(x=>x.slug===d.fic),p=document.querySelector('.fiche .auteur'),noms=f0?(f0.auteurs||[f0.auteur]).filter(a=>a!=='XXX'):[];
  let masque;const fermer=()=>{if(masque){masque.remove();masque=null;document.body.classList.remove('bloque')}};
  const ouvrir=n=>{fermer();masque=el('div','','masque');const f=el('div','','tiroir'),t=el('div','','entete');
   t.append(el('b','Auteur'),bouton('✕ Fermer',fermer,'btn'));
   f.append(t,carteAuteur(n,VISIBLES.filter(x=>(x.auteurs||[x.auteur]).includes(n)),'../../'));
   masque.append(f);masque.onclick=v=>{if(v.target===masque)fermer()};document.body.append(masque);document.body.classList.add('bloque')};
  if(p&&noms.length){p.textContent='par ';noms.forEach((n,i)=>{if(i)p.append(i===noms.length-1?' et ':', ');p.append(bouton(n,()=>ouvrir(n),'nom-auteur'))})}
  addEventListener('keydown',v=>{if(v.key==='Escape')fermer()})}
 listeMarques(document.getElementById('marques'));addEventListener('pageshow',v=>{if(v.persisted)location.reload()})}
"""

MENU = r"""// fiche d'un auteur : page « Auteurs » et fenêtre ouverte depuis une fiction
function carteAuteur(n,fs,R){const A=typeof AUTEURS==='undefined'?{}:AUTEURS;
 const el=(t,x,c)=>{const e=document.createElement(t);if(x)e.textContent=x;if(c)e.className=c;return e},lien=(x,t)=>{const a=el('a',t);a.href=x;return a},
  chez=x=>/^(https?:|data:)/.test(x)?x:R+x,fiche=f=>chez('fictions/'+f.slug+'/index.html'),
  rg=f=>{const s=f.titre.split(' – ')[1]||'',n=+(s.match(/\d+/)||[0])[0];return (/extra/i.test(s)?3000:s.startsWith('Tome')?0:s.startsWith('Spin')?1000:2000)+n};
 const d=el('div','','panel auteur-carte'),gc=el('div','','gauche'),av=el('div','','av'),mi=el('div','','minis'),a=A[n]||{},c=el('div'),ul=el('ul');
 if(a.avatar){const i=el('img');i.src=chez(a.avatar);i.alt='';i.loading='lazy';av.append(i)}else av.textContent=n.replace(/[^\p{L}\p{N}]/gu,'')[0]||'?';
 c.append(el('h3',n));if(a.infos)c.append(el('p',a.infos));
 const S=new Map();fs=[...fs].sort((x,y)=>x.titre.localeCompare(y.titre,'fr'));
 fs.forEach(f=>{const k=f.titre.split(' – ')[0];if(!S.has(k))S.set(k,[]);S.get(k).push(f)});
 S.forEach((v,k)=>{v.sort((x,y)=>rg(x)-rg(y));const li=el('li');
  if(v.length===1&&!v[0].titre.includes(' – ')){const x=lien(fiche(v[0]),v[0].titre);x.className='seul';li.append(x)}
  else{li.append(el('b',k));v.forEach(f=>{const x=lien(fiche(f),f.titre.split(' – ')[1]||f.titre);x.className='t';li.append(x)})}
  ul.append(li)});
 fs.forEach(f=>{if(f.couverture){const x=lien(fiche(f)),i=el('img');i.src=chez(f.mini||f.couverture);i.alt=f.titre;i.title=f.titre;i.loading='lazy';x.append(i);mi.append(x)}});
 const w=el('div','','repli');w.append(ul);c.append(w);
 {const b=el('button','Tout voir','btn plus-auteur');b.type='button';b.hidden=true;let vu=false,o=false;
  const mm=[...mi.children],maj=()=>{w.classList.toggle('ferme',!o);mm.forEach((x,i)=>x.hidden=!o&&i>=6);b.textContent=o?'− Replier':'+ Tout voir';b.setAttribute('aria-expanded',o)};
  b.onclick=()=>{o=!o;maj()};c.append(b);
  new ResizeObserver(()=>{if(vu||!w.clientHeight)return;vu=true;if(w.scrollHeight>230){b.hidden=false;maj()}}).observe(w)}
 const sp=(typeof SPINOFFS==='undefined'?[]:SPINOFFS).filter(x=>x.a===n),C=typeof CATALOGUE==='undefined'?[]:CATALOGUE;
 if(sp.length){const dt=el('details','','spins'),sm=el('summary','Spin-offs ('+sp.length+')'),u2=el('ul');
  sp.forEach(x=>{const f=C.find(y=>y.slug===x.s),li=el('li'),t=lien(chez('fictions/'+x.s+'/'+x.n+'.html'),x.t);li.append(el('span','spin-off','tag-spin'),t);if(f)li.append(el('small',' dans '+f.titre));u2.append(li)});
  dt.append(sm,u2);c.append(dt)}
 if(a.lien){const p=el('p'),x=lien(a.lien,'Page JVFlux');x.target='_blank';x.rel='noopener';p.append(x);c.append(p)}
 (a.liens||[]).forEach(([t,u])=>{const p=el('p'),x=lien(u,t);x.target='_blank';x.rel='noopener';p.append(x);c.append(p)});
 gc.append(av,mi);d.append(gc,c);return d}

// message d'accueil : une seule fois par navigateur
(function(){try{if(localStorage.getItem('accueil-vu'))return}catch(e){}
const f=document.createElement('div');f.id='bienvenue';f.setAttribute('role','dialog');f.setAttribute('aria-modal','true');
f.innerHTML='<div class="bv-boite"><h2>Bienvenue sur le github du projet FicEnLivre !</h2>'
+'<p><b>Nouveauté de cette page :</b> toutes les fictions sont maintenant lisibles directement depuis votre navigateur ! Dans leur version remise en forme, avec sommaire, 0 stickers morts, musiques d’ambiance intégrées, couvertures, et tout le toutim qui fait plaisir quand on profite d’un contenu écrit de qualité.</p>'
+'<p>Vous trouverez à votre gauche dans le menu différentes sections sur le projet, l’impression de pdf en livre, la liste d’auteurs, ainsi qu’un extra de ma part sur mes deux mangas de cuisine favoris (Yakitate ! Japan ! et Oishinbo).</p>'
+'<p>Je vous souhaite une bonne lecture.</p><button type="button" class="btn bv-ok">C’est parti !</button></div>';
function fermer(){try{localStorage.setItem('accueil-vu','1')}catch(e){}f.remove()}
f.addEventListener('click',e=>{if(e.target===f||e.target.classList.contains('bv-ok'))fermer()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&f.isConnected)fermer()});
document.body.appendChild(f);f.querySelector('.bv-ok').focus()})();
""" + """(()=>{const R=document.body.dataset.racine,nav=document.getElementById('nav'),P=new URLSearchParams(location.search),moi=document.body.dataset.fic;
document.getElementById('bmenu').onclick=()=>document.body.classList.toggle('menu');
const voile=document.createElement('div');voile.id='voile';document.body.append(voile);
const ferme=()=>document.body.classList.remove('menu');voile.onclick=ferme;addEventListener('keydown',e=>{if(e.key==='Escape')ferme()});
document.getElementById('bmenu').onclick=()=>{nav.style.top=Math.max(8,64-scrollY)+'px';document.body.classList.toggle('menu')};
function lien(ico,texte,url,actif){const a=document.createElement('a'),i=document.createElement('span');a.href=R+url;if(ico[0]==='<')i.innerHTML=ico;else i.textContent=ico;a.append(i,texte);if(actif)a.className='on';ou.append(a)}
let ou=nav;function bloc(c){ou=document.createElement('div');ou.className='bloc'+(c?' '+c:'');nav.append(ou)}
function titre(t){const b=document.createElement('b');b.textContent=t;nav.append(b)}
const page=document.body.dataset.page||(moi?'':(P.get('auteur')||P.get('genre')||P.get('univers')?'':'fictions'));
const f=CATALOGUE.find(x=>x.slug===moi);
if(f){titre(f.risitas?'Ce risitas':'Cette fiction');lien('☰',document.body.dataset.chap?'Retour au sommaire':'Sommaire','fictions/'+moi+'/index.html',!document.body.dataset.chap);
 try{const d=JSON.parse(localStorage.getItem('fic:'+moi)).dernier;if(d)lien('▶','Reprendre','fictions/'+moi+'/'+d+'.html#reprise')}catch(x){}titre('Site')}
bloc('duo');
lien('ⓘ','Introduction','introduction.html',page==='introduction');
lien('⌂','Fictions','index.html',page==='fictions');
bloc();
lien('★','Nouveautés','nouveautes.html',page==='nouveautes');
bloc('duo etat');
lien('✎','Auteurs','auteurs.html',page==='auteurs');
lien('▤','État du projet','etat.html',page==='etat');
bloc('duo');
lien('◎','Univers','univers.html',page==='univers');
lien('✦','Genres','genres.html',page==='genres');
bloc();
lien('⎙','PDF imprimables','pdf.html',page==='pdf');
lien('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3v6a2 2 0 0 0 4 0V3M8 11v10M17 21V3c-2.5 1-4 4-4 8 0 2 1 3 4 3"/></svg>','Extra : lectures culinaires','oishinbo/index.html');
const tb=document.querySelector('.pied-rail button');if(tb){const c=tb.cloneNode(true);c.className='tbtn';nav.append(c)}
})();
"""

ACCUEIL = """const $=i=>document.getElementById(i);
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function options(s,v){[...new Set(v)].sort((a,b)=>a.localeCompare(b,'fr')).forEach(x=>s.add(new Option(x,x)))}
function lus(f){try{return JSON.parse(localStorage.getItem('fic:'+f.slug)).lus.filter(n=>n<=f.n).length}catch(x){return 0}}
const auts=f=>f.auteurs||[f.auteur];options($('auteur'),VISIBLES.flatMap(f=>auts(f).filter(a=>a!=='XXX')));options($('genre'),VISIBLES.flatMap(f=>f.genres));options($('univers'),VISIBLES.flatMap(f=>f.univers||[]));
const ORDRE=['en-cours','hiatus','terminee','incomplete','arretee'],rs=f=>{const i=ORDRE.indexOf(f.statut);return i<0?ORDRE.length:i};
ORDRE.forEach(s=>{const f=VISIBLES.find(f=>f.statut===s);if(f)$('statut').add(new Option(f.statut_nom,s))});
const P=new URLSearchParams(location.search);for(const k of ['q','auteur','genre','univers','statut','tri'])if(P.get(k))$(k).value=P.get(k);
const plat=t=>t.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/’/g,"'");
const VUS={f:true,r:true},PLIE={f:false,r:false},genreDe=f=>f.risitas?'r':'f';
function filtrees(mot=true){const t=plat($('q').value),m=mot?plat($('mot').value.trim()):'',a=$('auteur').value,g=$('genre').value,u=$('univers').value,tri=$('tri').value,st=$('statut').value;
 return VISIBLES.filter(f=>VUS[genreDe(f)]&&(!st||f.statut===st||(f.aussi||[]).some(x=>x[0]===st))&&(!a||auts(f).includes(a))&&(!g||f.genres.includes(g))&&(!u||(f.univers||[]).includes(u))&&plat(f.titre+' '+f.surnom+' '+auts(f).join(' ')).includes(t)&&plat(f.titre+' '+f.surnom+' '+auts(f).join(' ')).includes(m))
 .sort((x,y)=>(tri==='statut'?rs(x)-rs(y):x[tri].localeCompare(y[tri],'fr'))||x.titre.localeCompare(y.titre,'fr'))}
function bouton(t,url,c){const a=el(url?'a':'span',t,'btn '+c);if(url)a.href=url;return a}
const serie=f=>f.titre.split(' – ')[0],ouvertes=new Set();
const rang=f=>{const s=f.titre.split(' – ')[1]||'',n=+(s.match(/\\d+/)||[0])[0];return (/extra/i.test(s)?3000:s.startsWith('Tome')?0:s.startsWith('Spin')?1000:2000)+n};
function afficher(){const l=filtrees(),parSerie=v=>{const G=new Map();v.forEach(f=>{if(!G.has(serie(f)))G.set(serie(f),[]);G.get(serie(f)).push(f)});return G},
 G=parSerie(l.filter(f=>!f.risitas)),GR=parSerie(l.filter(f=>f.risitas));
 $('compte').textContent='('+G.size+')';$('compte-r').textContent='('+GR.size+')';
 for(const [k,t,z] of [['f','titre-f','liste'],['r','titre-r','liste-r']]){const b=$(t).firstChild;$(t).hidden=!VUS[k];$(z).hidden=!VUS[k]||PLIE[k];b.setAttribute('aria-expanded',!PLIE[k]);b.querySelector('i').textContent=PLIE[k]?'▸':'▾'}
 const courte=f=>{const base='fictions/'+f.slug+'/',k=lus(f),d=el('div','','carte courte'),t=el('div','','ligne'),h=el('h3'),n=el('a',f.surnom||f.titre),tags=el('div'),r=el('div','','ligne');
  n.href=base+'index.html';h.append(n);t.append(h,el('small','par '+f.auteur));if(f.badge)t.append(el('span',f.badge.toUpperCase(),'bandeau '+f.badge));
  tags.append(el('span','Risitas','tag risitas'));if(f.statut)tags.append(el('span',f.statut_nom,'tag statut '+f.statut));(f.univers||[]).forEach(x=>tags.append(el('span','Univers : '+x,'tag univers')));f.genres.forEach(x=>tags.append(el('span',x,'tag')));
  const pdf=bouton('PDF',f.pdf,f.pdf?'':'off');if(!f.pdf)pdf.title='Lien pas encore ajouté';
  r.append(el('small',k?k+' / '+f.n+' chapitres lus':f.n+' chapitres'),bouton('Lire',base+(k?'index.html':'1.html'),'plein'),pdf);d.append(t,tags,r);return d};
 const carte=(f,b=f.badge)=>{if(f.risitas)return courte(f);const base='fictions/'+f.slug+'/',k=lus(f),d=el('div','','carte'),cv=el('a',f.couverture?'':f.titre[0],'cv'),c=el('div','','infos'),h=el('h3'),n=el('a',f.surnom||f.titre),tags=el('div'),r=el('div','','row');
  cv.href=n.href=base+'index.html';if(f.couverture){const i=el('img');i.src=f.mini||f.couverture;i.alt='';i.loading='lazy';cv.append(i)}if(b)cv.append(el('span',b.toUpperCase(),'bandeau '+b));h.append(n);
  c.append(h,el('small',(f.surnom?f.titre+' · ':'')+'par '+f.auteur+(auts(f).length>1||auts(f)[0]!==f.auteur?' ('+auts(f).join(', ')+')':'')),el('small',k?k+' / '+f.n+' chapitres lus':f.n+' chapitres'));
  if(f.statut)tags.append(el('span',f.statut_nom,'tag statut '+f.statut));(f.aussi||[]).forEach(x=>tags.append(el('span',x[1],'tag statut '+x[0])));(f.univers||[]).forEach(x=>tags.append(el('span','Univers : '+x,'tag univers')));f.genres.forEach(x=>tags.append(el('span',x,'tag')));if(tags.childElementCount)c.append(tags);
  const j=el('div','','jauge'),i=el('i');i.style.width=(f.n?100*k/f.n:0)+'%';j.append(i);
  const pdf=bouton('PDF',f.pdf,f.pdf?'':'off');if(!f.pdf)pdf.title='Lien pas encore ajouté';
  r.append(bouton('Lire',base+(k?'index.html':'1.html'),'plein'),pdf);c.append(j,r);d.append(cv,c);return d};
 const cartes=S=>[...S].map(([nom,v])=>{v.sort((a,b)=>rang(a)-rang(b));const premier=carte(v[0],v[0].badge||(v.slice(1).some(f=>f.badge)?'up':undefined)),L=typeof LIENS==='undefined'?null:LIENS[nom];
  if(v.length<2&&!L)return premier;const z=el('div','','serie'),suite=el('div','','suite');z.append(premier);
  if(L){const a=el('a',L.texte,'lien-serie');a.href=L.url;a.target='_blank';a.rel='noopener';z.append(a)}
  if(v.length>1){const b=el('button','','btn plus'),n=v.length-1,maj=()=>{const o=ouvertes.has(nom);b.textContent=(o?'− Replier':'+ '+n+(n>1?' autres tomes':' autre tome'));b.setAttribute('aria-expanded',o);
     suite.replaceChildren(...(o?v.slice(1).map(f=>carte(f)):[]))};
   b.type='button';b.onclick=()=>{ouvertes.has(nom)?ouvertes.delete(nom):ouvertes.add(nom);maj()};maj();z.append(b,suite)}
  return z});
 $('liste').replaceChildren(...cartes(G));$('liste-r').replaceChildren(...cartes(GR));
 // entrées hors fictions (fiches/extras.json), toujours en dernier
 const X=(typeof EXTRAS==='undefined'?[]:EXTRAS).filter(x=>VUS.f&&!$('statut').value&&!$('auteur').value&&!$('genre').value&&!$('univers').value&&plat(x.titre+' '+x.texte).includes(plat($('q').value))&&plat(x.titre+' '+x.texte).includes(plat($('mot').value.trim())));
 X.forEach(x=>{const d=el('div','','carte extra'),duo=el('div','','extra-duo'),c=el('div','','infos'),h=el('h3',x.titre),r=el('div','','row');
  (x.liens||[{nom:'Ouvrir',url:x.url,couverture:x.couverture}]).forEach(l=>{const cv=el('a','','cv'),i=el('img');cv.href=l.url;cv.title=l.nom;i.src=l.couverture;i.alt=l.nom;i.loading='lazy';cv.append(i);duo.append(cv);r.append(bouton(l.nom,l.url,'plein'))});
  c.append(h,el('small',x.texte),r);d.append(duo,c);$('liste').append(d)});
 if(VUS.f&&!G.size&&!X.length)$('liste').append(el('p','Aucune fiction ne correspond.'));
 if(VUS.r&&!GR.size)$('liste-r').append(el('p','Aucun risitas ne correspond.'));$('aucun-type').hidden=VUS.f||VUS.r}
['f','r'].forEach(k=>{const b=$('voir-'+k);b.onclick=()=>{VUS[k]=!VUS[k];b.classList.toggle('plein',VUS[k]);b.setAttribute('aria-pressed',VUS[k]);afficher();if($('mot').value.trim())chercherTitres()};
 $('titre-'+k).firstChild.onclick=()=>{PLIE[k]=!PLIE[k];afficher()}});
['q','mot','auteur','genre','univers','statut','tri'].forEach(i=>$(i).addEventListener('input',afficher));
const ouvrirF=o=>{$('filtres').hidden=!o;$('plusf').textContent=o?'−':'+';$('plusf').setAttribute('aria-expanded',o)};
$('plusf').onclick=()=>ouvrirF($('filtres').hidden);ouvrirF(['auteur','genre','univers','statut'].some(k=>$(k).value));
$('q').form.onsubmit=e=>e.preventDefault();afficher();
let titres;
function chargerTitres(){return titres||(titres=new Promise((ok,non)=>{const x=document.createElement('script');x.src='assets/titres.js';x.onload=ok;x.onerror=non;document.head.append(x)}))}
// recherche sur les titres seulement : fictions, arcs, parties, chapitres (pas dans le texte)
function chercherTitres(){const m=plat($('mot').value.trim()),z=$('trouves');if(m.length<2){z.replaceChildren();return}
 chargerTitres().then(()=>{const r=[];let total=0;
  for(const f of filtrees(false))for(const [n,titre,gs] of TITRES[f.slug]||[]){
   const g=gs.find(x=>plat(x).includes(m)),t=plat(titre).includes(m);if(!t&&!g)continue;
   if(!t&&r.some(y=>y.f===f&&y.g===g))continue;
   total++;if(r.length<80)r.push({f,n,g,lib:t?titre:g,ctx:t?gs.join(' › '):gs.slice(0,gs.indexOf(g)).join(' › ')})}
  z.replaceChildren(el('h2',total?'Dans les sommaires : '+total+' résultat(s)'+(total>80?', 80 affichés':''):'Dans les sommaires : aucun résultat','sec'),...r.map(y=>{const a=el('a'),p=el('span',(y.ctx?y.ctx+' › ':'')+y.lib);a.href='fictions/'+y.f.slug+'/'+y.n+'.html';a.append(el('b',y.f.surnom||y.f.titre),p);return a}))
 }).catch(()=>z.replaceChildren(el('p','Recherche indisponible.')))}
$('recherche').onsubmit=e=>{e.preventDefault();chercherTitres()};$('mot').addEventListener('input',chercherTitres);
if(location.hash==='#recherche')$('mot').focus();
addEventListener('hashchange',()=>{if(location.hash==='#recherche')$('mot').focus()});
"""

LISTES = r"""(()=>{const $=i=>document.getElementById(i),type=document.body.dataset.page,z=$('contenu'),A=typeof AUTEURS==='undefined'?{}:AUTEURS;
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function lien(x,t){const a=el('a',t);a.href=x;return a}
const tri=l=>[...l].sort((a,b)=>a.localeCompare(b,'fr'));
const ligne=f=>{const li=el('li'),a=lien('fictions/'+f.slug+'/index.html'),sp=el('span');if(f.couverture){const i=el('img');i.src=f.mini||f.couverture;i.alt='';i.loading='lazy';a.append(i)}
 sp.append(f.titre);if(type!=='auteurs'){sp.append(el('br'),el('small','par '+f.auteur))}a.append(sp);li.append(a);return li};
if(type==='auteurs'){const g=new Map(),SP=typeof SPINOFFS==='undefined'?[]:SPINOFFS;VISIBLES.forEach(f=>(f.auteurs||[f.auteur]).filter(a=>a!=='XXX').forEach(a=>{if(!g.has(a))g.set(a,[]);g.get(a).push(f)}));
 SP.forEach(x=>{if(!g.has(x.a))g.set(x.a,[])});
 const sp=new Set(SP.map(x=>x.a)),fic=n=>g.get(n).some(f=>!f.risitas),ris=n=>g.get(n).some(f=>f.risitas),noms=tri(g.keys()),cartes=new Map(),
  l=el('div','','liste-cartes'),lr=el('div','','liste-cartes'),hr=el('h2','Auteurs de risitas','sec'),barre=el('div','','filtres-auteurs'),E={f:true,s:true,r:true},
  vide=el('p','Aucun filtre actif : activez « Fictions », « Spin-offs » ou « Risitas » pour voir des auteurs.','attente');
 // les auteurs qui n'ont écrit que des risitas sont rangés après les autres
 noms.forEach(n=>{const c=carteAuteur(n,g.get(n),'');cartes.set(n,c);(ris(n)&&!fic(n)&&!sp.has(n)?lr:l).append(c)});
 const maj=()=>{let k=0;noms.forEach(n=>{const v=(E.f&&fic(n))||(E.s&&sp.has(n))||(E.r&&ris(n));cartes.get(n).hidden=!v;if(v)k++});vide.hidden=k>0;hr.hidden=![...lr.children].some(c=>!c.hidden)};
 [['f','Fictions',noms.filter(fic).length],['s','Spin-offs',noms.filter(n=>sp.has(n)).length],['r','Risitas',noms.filter(ris).length]].forEach(([k,t,c])=>{const b=el('button',t+' ('+c+')','btn plein');b.type='button';b.setAttribute('aria-pressed','true');
  b.onclick=()=>{E[k]=!E[k];b.classList.toggle('plein',E[k]);b.setAttribute('aria-pressed',E[k]);maj()};barre.append(b)});
 z.append(barre,vide,l,hr,lr);maj()}
else if(type==='univers'||type==='genres'){const cle=type==='univers'?'univers':'genre',val=f=>type==='univers'?(f.univers||[]):f.genres,g=new Map();
 VISIBLES.forEach(f=>val(f).forEach(v=>{if(!g.has(v))g.set(v,[]);g.get(v).push(f)}));
 if(!g.size)z.append(el('p','Aucun pour le moment.','attente'));
 tri(g.keys()).forEach(n=>{const d=el('section','','groupe panel'),h=el('h2',n+' '),ul=el('ul'),fs=g.get(n);h.append(el('small','('+fs.length+')'));
  fs.sort((x,y)=>x.titre.localeCompare(y.titre,'fr')).forEach(f=>ul.append(ligne(f)));
  const p=el('p'),x=lien('index.html?'+cle+'='+encodeURIComponent(n),'Voir dans la bibliothèque');p.append(x);d.append(h,ul,p);z.append(d)})}
else if(type==='pdf'){const l=VISIBLES.filter(f=>f.pdf);
 if(l.length){const d=el('section','','groupe panel'),ul=el('ul');d.append(el('h2','PDF disponibles'));l.forEach(f=>{const li=el('li'),a=lien(f.pdf,f.titre+' (PDF)');li.append(a);ul.append(li)});d.append(ul);z.append(d)}}
})();
"""

COLONNES = ["fichier", "titre", "surnom", "auteur", "univers", "genres", "synopsis", "couverture", "pdf"]

def lire_catalogue():
    f = FICHES / "catalogue.csv"
    if not f.exists():
        return {}
    brut = f.read_bytes()
    try: texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError: texte = brut.decode("cp1252")
    sep = max(";,\t", key=texte.split("\n")[0].count)
    return {l["fichier"]: {k: (l.get(k) or "").strip() for k in COLONNES}
            for l in csv.DictReader(io.StringIO(texte, newline=""), delimiter=sep) if l.get("fichier")}

def ajouter_au_catalogue(fichiers):
    lignes = lire_catalogue()
    neufs = {re.sub(r"_images$", "", f.stem): f for f in fichiers}
    neufs = {n: f for n, f in neufs.items() if n not in lignes}
    for n, f in neufs.items():
        try:
            with zipfile.ZipFile(f) as z:
                titre, auteur = entete(z)
        except Exception:
            titre, auteur = "", ""
        lignes[n] = {**dict.fromkeys(COLONNES, ""), "fichier": n, "titre": titre or n, "auteur": auteur or "Inconnu"}
    if neufs:
        with open(FICHES / "catalogue.csv", "w", encoding="utf-8-sig", newline="") as s:
            w = csv.DictWriter(s, COLONNES, delimiter=";")
            w.writeheader()
            w.writerows(lignes.values())
        print(len(neufs), "ligne(s) ajoutée(s) à fiches/catalogue.csv")
    return lignes

def lire_genres(texte):
    return list({g.strip().lower(): g.strip().capitalize() for g in texte.split(",") if g.strip()}.values())

def enregistrer_couverture(source, s):
    with Image.open(source) as im:
        im = im.convert("RGB")
        im = im.resize((400, 600), Image.LANCZOS)     # même format partout : léger étirement, rien de rogné
        im.save(SITE / "couvertures" / (s + ".webp"), "WEBP", quality=QUALITE)
    return "couvertures/" + s + ".webp"

def couverture(fiche, s):
    if not fiche["couverture"]:
        return ""
    try:
        return enregistrer_couverture(FICHES / fiche["couverture"], s)
    except Exception as e:
        print("  couverture ignorée :", e)
        return ""

def liens_series():
    """fiches/liens-series.json : {"Nom de la série": {"texte": ..., "url": ...}}"""
    f = FICHES / "liens-series.json"
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}

def lire_auteurs():
    f = FICHES / "auteurs.json"
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}

def auteurs():
    """Avatar (repris des fictions) et infos des auteurs ; fiches/auteurs.json complète ou remplace :
    {"Pseudo": {"avatar": "img/..", "infos": "texte", "lien": "https://..."}}"""
    res = {}
    for m in sorted(SITE.glob("fictions/*/meta.json")):
        d = json.loads(m.read_text(encoding="utf-8"))
        a = re.search(r'<img [^>]*src="\.\./\.\./(img/[^"]+)"', d["fiche"]["avatar"])
        if a and d["auteur"] not in res:
            res[d["auteur"]] = {"avatar": a[1]}
    f = FICHES / "auteurs.json"
    if f.exists():
        for k, v in json.loads(f.read_text(encoding="utf-8-sig")).items():
            res.setdefault(k, {}).update(v)
    return res

def extras():
    """fiches/extras.json : entrées de l'accueil qui ne sont pas des fictions."""
    f = FICHES / "extras.json"
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else []

def lien_serie(titre):
    l = liens_series().get(titre.split(" – ")[0])
    return '<p class="lien-serie"><a href="%s" target="_blank" rel="noopener">%s</a></p>' % (html.escape(l["url"]), html.escape(l["texte"])) if l else ""

IMG = re.compile(r"<img[^>]*>")

def entree(n, titre, groupes, images=""):
    lib, num = court(titre)
    return {"n": n, "titre": titre, "court": lib, "num": num, "g": groupes, "img": images}

def sommaire_html(es):
    """Liste du sommaire : groupes (arc, segment...) en titres, chapitres en pastilles (numéro seul si "Chapitre N").
    Une entrée masquée (e["cache"]) reste lisible mais n'est pas listée ; si elle porte le nom de son groupe,
    c'est le titre du groupe qui devient le lien vers elle."""
    out, ouvert = "", None
    for i, e in enumerate(es):
        g = e["g"]
        if g != ouvert:
            if ouvert is not None:
                out += "</ul>"
            d0 = next((d for d, (a, b) in enumerate(zip(g, ouvert or [])) if a[0] != b[0]), min(len(g), len(ouvert or [])))
            for d in range(d0, len(g)):
                h = min(6, 3 + d)
                nom = html.escape(g[d][0])
                if d == len(g) - 1 and e.get("cache") and e["titre"] == g[d][0]:
                    nom = f'<a href="{e["n"]}.html">{nom}</a>'
                out += f'<h{h}>{nom}{g[d][1] and " " + g[d][1]}</h{h}>'
            out += "<ul>"
            ouvert = g
        if e.get("cache"):
            continue
        tip = f' title="{html.escape(e["titre"])}"' if e["court"] != e["titre"] else ""
        out += f'<li id="c{e["n"]}"><a href="{e["n"]}.html"{tip}>{html.escape(e["court"])}{e["img"] and " " + e["img"]}</a></li>'
    return out + ("</ul>" if es else "")

def ligne_arc(g, prec_g, titre):
    """Ligne « Arc › Segment » affichée au-dessus du titre d'un chapitre ('' s'il n'y a pas de groupe)."""
    etiquettes = []
    for k, (t, im) in enumerate(g):
        if k == len(g) - 1 and t == titre:
            continue        # le chapitre porte le nom de son groupe
        nouveau = g[:k + 1] != prec_g[:k + 1]
        etiquettes.append(html.escape(t) + (" " + im if im and nouveau else ""))
    return f'<p class="arc">{" › ".join(etiquettes)}</p>' if etiquettes else ""

def recaler(meta, cfg, chemin):
    """Les retouches visent des numéros de page. "titres" garde les titres de ces pages : si la fiction a été mise à
    jour (chapitres ajoutés, retirés ou déplacés), les numéros sont recalés sur les nouveaux et le fichier réécrit."""
    es = meta["fiche"]["sommaire"]
    cle = lambda t: slug(t).replace("-", "")      # insensible aux retouches d'espaces des titres renommés
    avant, apres = cfg.get("titres"), [cle(e["titre"]) for e in es]
    if avant == apres:
        return
    if avant:
        num, neufs = {}, []
        for op, a, b, c, d in difflib.SequenceMatcher(None, avant, apres, autojunk=False).get_opcodes():
            for k in range(min(b - a, d - c)):
                num[a + k + 1] = c + k + 1
            neufs += range(c + max(b - a, 0), d)
        perdus = []
        def nouveau(n):
            if int(n) not in num:
                perdus.append(int(n))
            return num.get(int(n))
        marques = []
        for m in cfg.get("groupes", []):
            n = nouveau(m["n"])
            if n:
                marques.append({**m, "n": n, **({"debut": es[n - 1]["titre"]} if m.get("debut") else {})})
        if "groupes" in cfg:
            cfg["groupes"] = marques
        for k in ("masquer", "sans_titre"):
            if k in cfg:
                cfg[k] = [x for x in map(nouveau, cfg[k]) if x]
        for k in ("renommer", "court", "image_debut", "images_grandes"):
            if k in cfg:
                cfg[k] = {str(nouveau(n)): v for n, v in cfg[k].items() if int(n) in num}
        print(f"  ! {meta['slug']} : fiction mise à jour ({len(avant)} -> {len(apres)} pages), sommaire recalé ; à relire :")
        for i in neufs:
            print(f"      nouvelle page {i + 1} : {es[i]['titre']}")
        if perdus:
            print("      retouches perdues (page disparue), anciens numéros :", sorted(set(perdus)))
    cfg["titres"] = apres
    chemin.write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

def appliquer_structure(meta):
    """Retouches du sommaire lues dans fiches/sommaires/<slug>.json, SÉPARÉES du texte de la fiction.
    Clés : "groupes" (partie/arc/segment : pile complète à partir de la page n), "masquer" (pages lisibles mais
    absentes du sommaire), "renommer" ({n: titre}, sommaire + page de lecture), "court" ({n: libellé du lien}),
    "sans_titre" (pages dont le titre n'est pas affiché en lecture), "image_debut" ({n: image}), "segments_petits".
    Fichier absent : rien ne change. Renvoie True si des retouches ont été appliquées."""
    p = FICHES / "sommaires" / (meta["slug"] + ".json")
    if not p.exists():
        return False
    cfg = json.loads(p.read_text(encoding="utf-8"))
    recaler(meta, cfg, p)
    es = meta["fiche"]["sommaire"]
    d = SITE / "fictions" / meta["slug"]
    if cfg.get("groupes"):
        marques = {m["n"]: m for m in cfg["groupes"]}
        images = {t: im for e in es for t, im in e["g"] if im}
        pile = []
        for e in es:
            m = marques.get(e["n"])
            if m:
                if m.get("debut") and slug(m["debut"]).replace("-", "") != slug(e["titre"]).replace("-", ""):
                    print(f"  ! {meta['slug']} : l'entrée {e['n']} s'appelle « {e['titre']} » (structure : « {m['debut']} »)")
                pile = [[t, images.get(t, "")] for t in m["niveaux"]]
            e["g"] = [list(x) for x in pile]
    par_n = {e["n"]: e for e in es}
    cache = set(cfg.get("masquer", [])) | set(cfg.get("sans_titre", []))
    for e in es:
        e.pop("cache", None)
        if e["n"] in cache:
            e["cache"] = True
    for n, t in cfg.get("renommer", {}).items():
        e = par_n.get(int(n))
        if e:
            e["titre"] = t
            e["court"], e["num"] = court(t)
    for n, t in cfg.get("court", {}).items():
        e = par_n.get(int(n))
        if e:
            e["court"] = t
    if cfg.get("segments_petits"):
        meta["fiche"]["segments_petits"] = True
    else:
        meta["fiche"].pop("segments_petits", None)
    sans = set(cfg.get("sans_titre", []))
    prec = []
    for e in es:
        page_ = d / f"{e['n']}.html"
        if page_.exists():
            h = page_.read_text(encoding="utf-8")
            titre_h = "" if e["n"] in sans else f'<h2>{html.escape(e["titre"])}{(" " + e["img"]) if e["img"] else ""}</h2>'
            h2 = re.sub(r'<header>(?:<p class="arc">.*?</p>)?<h2>.*?</h2></header>',
                        lambda _: "<header>" + ligne_arc(e["g"], prec, e["titre"]) + titre_h + "</header>", h, count=1, flags=re.S)
            h2 = re.sub(r"<title>.*?</title>", lambda _: "<title>" + html.escape(e["titre"]) + "</title>", h2, count=1, flags=re.S) if "renommer" in cfg and str(e["n"]) in cfg["renommer"] else h2
            if "renommer" in cfg and str(e["n"]) in cfg["renommer"]:
                h2 = re.sub(r'(<header id="top"><b>).*?(</b>)', lambda m: m[1] + html.escape(e["titre"]) + m[2], h2, count=1, flags=re.S)
            img = cfg.get("image_debut", {}).get(str(e["n"]))
            if img:
                img, _, larg = img.partition("@")       # "img/..@9.292" : largeur en em (40 par défaut)
                if img not in h2:
                    h2 = h2.replace("<main>", f'<main><p class="centre g s image-debut"><img src="../../{img}" loading="lazy" alt="" style="width:{larg or 40}em;max-width:100%"></p>\n', 1)
            for g in cfg.get("images_grandes", {}).get(str(e["n"]), []):
                h2 = remplacer_par_grande(h2, g["ancienne"], g["fichier"])
            if h2 != h:
                page_.write_text(h2, encoding="utf-8")
        prec = e["g"]
    return True

GRANDE_PX = 1000    # largeur des images affichées pleine largeur (images_grandes)

def remplacer_par_grande(h, ancienne, fichier):
    """Remplace, dans une page, le sticker `ancienne` (empreinte) par une grande image pleine largeur.
    Le fichier source est dans fiches/ (hors ODT) ; le sticker reste ailleurs dans le livre."""
    motif = re.compile(r'<img src="\.\./\.\./img/[0-9a-f]{2}/%s(?:-r)?(?:-sf)?\.webp"[^>]*>' % re.escape(ancienne))
    if not motif.search(h):
        return h
    data = (RACINE / fichier).read_bytes()
    cle = hashlib.sha1(data).hexdigest()[:16]
    nom = cle[:2] + "/" + cle + "-g.webp"
    dest = SITE / "img" / nom
    with Image.open(io.BytesIO(data)) as im:
        im = im.convert("RGB")
        if im.width > GRANDE_PX:
            im = im.resize((GRANDE_PX, round(im.height * GRANDE_PX / im.width)), Image.LANCZOS)
        if not (dest.exists() and intacte(dest)):
            dest.parent.mkdir(parents=True, exist_ok=True)
            im.save(dest, "WEBP", quality=78, method=6)
        dim = ' width="%d" height="%d"' % im.size
    balise = '<img src="../../img/%s" loading="lazy" alt=""%s style="width:100%%;display:block;margin:0 auto">' % (nom, dim)
    return motif.sub(lambda _: balise, h, count=1)

STATUTS = {"terminee": "Terminée", "en-cours": "En cours", "hiatus": "Hiatus", "arretee": "Abandonnée", "incomplete": "Incomplète"}

def cle_infos(titre, auteur):
    return slug(titre.replace("’", "'")), slug(auteur)

def lire_infos():
    """fiches/infos-fictions.txt : blocs « [Titre | Auteur] » suivis de lignes « Statut : », « Topic : »,
    « Sommaire : » (lien, ou « Nom = lien » ; lignes répétées pour plusieurs liens).
    Le titre sans « – Tome N » vaut pour toute la série ; un bloc au titre complet d'un tome l'emporte."""
    f, res, bloc = FICHES / "infos-fictions.txt", {}, None
    if not f.exists():
        return res
    brut = f.read_bytes()
    try: texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError: texte = brut.decode("cp1252")
    for l in texte.splitlines():
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        if l.startswith("[") and l.endswith("]") and "|" in l:
            titre, auteur = l[1:-1].rsplit("|", 1)
            bloc = res.setdefault(cle_infos(titre.strip(), auteur.strip()), {})
            continue
        cle, _, val = (x.strip() for x in l.partition(":"))
        cle = slug(cle)
        if bloc is None or not val:
            continue
        if cle == "statut":
            sts = []
            for v in val.split(","):
                st = {"abandonnee": "arretee", "inachevee": "incomplete"}.get(slug(v), slug(v))
                if st in STATUTS:
                    sts.append(st)
                else:
                    print("  statut inconnu, ignoré :", v.strip())
            if sts:
                bloc["statut"], bloc["aussi"] = sts[0], sts[1:]
        elif cle == "arret" and val.isdigit():
            bloc["arret"] = int(val)
        elif cle in ("topic", "sommaire", "pdf", "suite") and re.search(r"https?://\S+", val):
            m = re.search(r"https?://\S+", val)
            bloc.setdefault(cle, []).append((val[:m.start()].strip(" =:-"), m[0]))
        else:
            print("  ligne non comprise, ignorée :", l)
    return res

def bouton_liens(liens, seul, plusieurs, gdocs=False):
    """Un lien : un bouton ; plusieurs : un menu déroulant. gdocs : « (gdocs) » après les liens Google Docs/Sheets."""
    a = lambda u, t, c: f'<a class="{c}" href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(t)}</a>'
    marque = lambda u: " (gdocs)" if gdocs and "docs.google.com" in u else ""
    if not liens:
        return ""
    if len(liens) == 1:
        return a(liens[0][1], seul + marque(liens[0][1]), "btn")
    l = "".join(a(u, (nom or f"Lien {n}") + marque(u), "choix") for n, (nom, u) in enumerate(liens, 1))
    return f'<details class="menu-liens"><summary class="btn">{plusieurs} ▾</summary><div>{l}</div></details>'

def boutons_pdf(liens):
    """Autres PDF (faits par d'autres personnes) : lignes « PDF : Édition Pichon | Tome 3 = lien » de infos-fictions.txt.
    Texte avant « | » = édition ; un seul lien pour une édition : bouton « Autre PDF (édition) » ; plusieurs : menu."""
    groupes = {}
    for nom, u in liens or []:
        ed, _, sous = (x.strip() for x in nom.partition("|"))
        groupes.setdefault(ed, []).append((sous, u))
    res = ""
    for ed, l in groupes.items():
        suite = f" ({ed})" if ed else ""
        if len(l) == 1:
            res += bouton_liens([("", l[0][1])], "Autre PDF" + suite, "")
        else:
            res += bouton_liens([(n or f"PDF {i}", u) for i, (n, u) in enumerate(l, 1)], "", "Autres PDF" + suite)
    return res

def lire_impression():
    """fiches/liens-impression.csv (;) : fichier ; a5 ; couverture_totale ; couverture_1 ; couverture_4 ; tranche (liens Drive)."""
    f = FICHES / "liens-impression.csv"
    if not f.exists():
        return {}
    texte = f.read_bytes().decode("utf-8-sig")
    return {l["fichier"]: {k: (v or "").strip() for k, v in l.items()}
            for l in csv.DictReader(io.StringIO(texte, newline=""), delimiter=";") if l.get("fichier")}

def liens_impression(fichier):
    """Ligne 1 : « PDF imprimable (A5) » et « Couverture totale » ; ligne 2 : menu « Couverture ▾ » (1ère, 4e, tranche)."""
    r = lire_impression().get(fichier)
    if not r:
        return ""
    a = lambda u, t, c="btn": f'<a class="{c}" href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(t)}</a>'
    l1 = (a(r["a5"], "PDF imprimable (A5)") if r.get("a5") else "") + (a(r["couverture_totale"], "Couverture totale") if r.get("couverture_totale") else "")
    choix = "".join(a(r[k], t, "choix") for k, t in (("couverture_1", "Couverture (1ère)"), ("couverture_4", "Couverture (4e)"), ("tranche", "Couverture (Tranche)")) if r.get(k))
    l2 = f'<details class="menu-liens"><summary class="btn">Couverture ▾</summary><div>{choix}</div></details>' if choix else ""
    return '<div class="liens-impr">' + (f"<div>{l1}</div>" if l1 else "") + (f"<div>{l2}</div>" if l2 else "") + "</div>" if (l1 or l2) else ""

def lire_carnets():
    """fiches/carnet-<nom>.txt : carnet évolutif d'une série, chaque information rattachée à son chapitre."""
    res = {}
    for f in sorted(FICHES.glob("carnet-*.txt")):
        c = {"titre": f.stem, "fictions": [], "parties": []}
        entree_, libelle = None, ""
        for ligne in f.read_text(encoding="utf-8-sig").splitlines():
            l = ligne.strip()
            if not l or l.startswith("#"):
                continue
            if l.startswith("@titre "):
                c["titre"] = l[7:].strip()
            elif l.startswith("@fictions "):
                c["fictions"] = l[10:].split()
            elif l.startswith("== "):
                entree_, libelle = [l[3:], []], ""
                c["parties"][-1][1].append(entree_)
            elif l.startswith("= "):
                c["parties"].append([l[2:], []])
            elif l.startswith("* "):
                libelle = l[2:]
            elif m := re.match(r"\[(\d+)(?:([>-])(\d+))?\]\s*(.+)", l):
                fin = int(m[3] or 0)
                entree_[1].append([int(m[1]), fin if m[2] == ">" else 0, libelle, m[4], fin if m[2] == "-" else 0])
            else:
                print("  carnet :", f.name, "ligne ignorée :", l)
        res[f.stem[len("carnet-"):]] = c
    return res

def lien_carnet(slug):
    return "".join(f'<p class="lien-serie"><a class="btn" href="../../carnet/{n}.html">📓 {html.escape(c["titre"])}</a></p>'
                   for n, c in lire_carnets().items() if slug in c["fictions"])

def ecrire_carnets(metas):
    """Une page par carnet : n'affiche que ce que le lecteur a atteint, sauf s'il choisit un autre chapitre."""
    for nom, c in lire_carnets().items():
        chapitres, pages = {}, {}
        for m in metas:
            if m["slug"] not in c["fictions"]:
                continue
            for e in m["fiche"]["sommaire"]:
                if e.get("num", "").isdigit():
                    n = int(e["num"])
                    pages.setdefault(m["slug"], {})[e["n"]] = n
                    chapitres.setdefault(n, re.sub(r"\s*\([^)]*partie\)", "", e["court"].split("·", 1)[-1].strip(), flags=re.I))
        donnees = json.dumps({"parties": c["parties"], "chapitres": chapitres, "pages": pages}, ensure_ascii=False).replace("</", "<\\/")
        retour = "".join(f'<a href="../fictions/{m["slug"]}/index.html">{html.escape(m["titre"])}</a>' for x in c["fictions"] for m in metas if m["slug"] == x)
        corps = (f'<style>{CSS_CARNET}</style><article class="carnet"><header><p class="orn">❦</p><h1>{html.escape(c["titre"])}</h1>'
                 '<p class="sous">Ce que Léon sait, au fil des chapitres</p><label>Version affichée<select id="version"></select></label>'
                 '<p id="etat"></p></header><nav id="plan"></nav><div id="livre"><noscript>Cette page a besoin de JavaScript.</noscript></div>'
                 f'<footer>{retour}</footer></article><script>const C={donnees};\n{JS_CARNET}</script>')
        (SITE / "carnet").mkdir(exist_ok=True)
        (SITE / "carnet" / f"{nom}.html").write_text(page(c["titre"], corps, "../"), encoding="utf-8")

CSS_CARNET = """.carnet{max-width:40rem;margin:0 auto;padding:28px clamp(18px,6vw,52px) 40px;background:var(--surface);border:1px solid var(--line);border-radius:6px;box-shadow:var(--shadow);font-family:Georgia,'Times New Roman',serif;line-height:1.65}
.carnet header,.carnet h2,.carnet h3{text-align:center}.carnet h1{font:700 1.7rem/1.25 Georgia,serif;margin:4px 0}.carnet .orn{color:var(--sea);font-size:1.4rem;margin:0}
.carnet .sous,.carnet #etat{font-style:italic;color:var(--muted);margin:4px 0}.carnet label{display:block;margin-top:16px;font-size:.9rem}
.carnet select{display:block;width:100%;margin-top:4px;padding:8px;font:inherit;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px}
.carnet #plan{margin:24px 0;border-block:1px solid var(--line);padding:10px 0;text-align:center}.carnet #plan:empty{display:none}.carnet #plan a{display:inline-block;margin:2px 10px;color:var(--sea);text-decoration:none}
.carnet h2{font:400 1.35rem Georgia,serif;font-variant:small-caps;letter-spacing:.06em;margin:48px 0 6px}.carnet h2::after{content:"⁂";display:block;color:var(--sea);font-size:1rem}
.carnet h3{font:700 1.08rem Georgia,serif;margin:32px 0 8px}.carnet h4{font:italic 400 1rem Georgia,serif;color:var(--sea);margin:14px 0 2px}
.carnet section p{margin:0;text-indent:1.4em;hyphens:auto}.carnet h4+p{text-indent:0}.carnet .fait{color:var(--muted)}.carnet .fait::after{content:" ✓";color:var(--sea)}
.carnet footer{display:flex;flex-direction:column;gap:6px;margin-top:48px;text-align:center}.carnet footer a{color:var(--sea)}"""

JS_CARNET = r"""(function(){
const nums=Object.keys(C.chapitres).map(Number).sort((a,b)=>a-b),s=document.getElementById('version'),livre=document.getElementById('livre'),plan=document.getElementById('plan'),etat=document.getElementById('etat');
let lu=0;
for(const[f,p]of Object.entries(C.pages)){try{for(const n of JSON.parse(localStorage.getItem('fic:'+f)).lus||[])lu=Math.max(lu,p[n]||0)}catch(e){}}
const el=(t,texte,cl)=>{const x=document.createElement(t);x.textContent=texte;if(cl)x.className=cl;return x};
s.add(new Option(lu?'Selon ma lecture (chapitre '+lu+')':'Selon ma lecture (rien de lu)',''));
for(const n of nums)s.add(new Option('Chapitre '+n+' · '+C.chapitres[n],n));
function afficher(){
 const v=s.value?+s.value:lu;livre.textContent='';plan.textContent='';
 C.parties.forEach(([partie,entrees],i)=>{let bloc=null;
  for(const[titre,faits]of entrees){const vus=faits.filter(f=>f[0]<=v&&!(f[4]&&f[4]<v));if(!vus.length)continue;
   if(!bloc){bloc=document.createElement('section');const h=el('h2',partie);h.id='p'+i;bloc.append(h);livre.append(bloc);const a=el('a',partie);a.href='#p'+i;plan.append(a)}
   bloc.append(el('h3',titre));let lib=null;
   for(const[,fin,l,texte]of vus){if(l!==lib){lib=l;if(l)bloc.append(el('h4',l))}bloc.append(el('p',texte,fin&&fin<=v?'fait':''))}}});
 etat.textContent=!v?'Rien à dévoiler pour le moment : avancez dans la lecture, ou choisissez un chapitre.':v>lu?'⚠ Cette version va plus loin que votre lecture.':'';
 if(v&&!livre.firstChild)etat.textContent='Rien à noter à ce stade.';
}
s.onchange=afficher;addEventListener('pageshow',afficher);afficher();
})();"""

def lire_risitas():
    """fiches/risitas.txt : un nom de fichier ODT (sans « .odt ») par ligne. Ces livres sont des risitas, pas des
    fictions : listés à part sur l'accueil, la page Auteurs et l'état du projet."""
    f = FICHES / "risitas.txt"
    if not f.exists():
        return set()
    return {l.strip() for l in f.read_text(encoding="utf-8-sig").splitlines() if l.strip() and not l.lstrip().startswith("#")}

def ecrire_fiche(meta, ligne):
    """Page de présentation d'une fiction, d'après sa ligne du catalogue ; complète meta."""
    s, couv, f = meta["slug"], meta["couverture"], meta["fiche"]
    titre = ligne["titre"] or meta["fichier"]
    genres = lire_genres(ligne["genres"])
    univers = [u.strip() for u in ligne["univers"].split(",") if u.strip()]
    lien_pdf = ligne["pdf"] if ligne["pdf"].startswith("https://") else ""
    img = f'<img class="couv" src="../../{couv}" alt="Couverture">' if couv else ""
    toutes = lire_infos()
    infos = {**toutes.get(cle_infos(serie_de(titre), ligne["auteur"]), {}), **toutes.get(cle_infos(titre, ligne["auteur"]), {})}
    statut = infos.get("statut")
    liens = (bouton_liens(infos.get("topic"), "Topic original", "Consulter les topics")
             + bouton_liens(infos.get("sommaire"), "Sommaire original", "Consulter les sommaires", gdocs=True)
             + boutons_pdf(infos.get("pdf")))
    tags = f'<span class="tag statut {statut}">{STATUTS[statut]}</span>' if statut else ""
    aussi = infos.get("aussi", [])
    tags += "".join(f'<span class="tag statut {x}">{STATUTS[x]}</span>' for x in aussi)
    risitas = meta["fichier"] in lire_risitas()
    if risitas:     # pas un tome : ni couverture ni vignette
        tags = '<span class="tag risitas">Risitas</span>' + tags
        couv, img = "", ""
        meta["couverture"] = ""
    tags += "".join(f'<span class="tag univers">Univers : {html.escape(u)}</span>' for u in univers)
    tags += "".join(f'<span class="tag">{html.escape(g)}</span>' for g in genres)
    synopsis = "".join(f"<p>{html.escape(l)}</p>" for l in ligne["synopsis"].splitlines() if l.strip())
    pdf = f'<a class="btn" href="{html.escape(lien_pdf)}">Télécharger le PDF</a>' if lien_pdf else ""
    surnom = f'<p class="surnom"><i>{html.escape(ligne["surnom"])}</i></p>' if ligne["surnom"] else ""
    style_police = "<style>main,.avatar{font-family:'%s',Arial,Helvetica,sans-serif}</style>" % f["police"]
    if not f["avatar"]:     # auteur dont fiches/auteurs.json demande l'image sur la fiche ("fiche": true)
        a = lire_auteurs().get(ligne["auteur"], {})
        if a.get("fiche") and a.get("avatar"):
            f = {**f, "avatar": '<img src="../../%s" loading="lazy" alt="" width="140" height="140" style="width:9.292em">' % a["avatar"]}
    corps = (style_police + f'<section class="panel fiche">{img}<div class="texte"><h1>{html.escape(titre)}</h1>{surnom}'
             f'<div class="ligne-auteur"><p class="auteur">par {html.escape(ligne["auteur"])}</p><div class="auteur-liens"><p class="avatar">{f["avatar"]}</p></div></div><div>{tags}</div>{synopsis}'
             f'<progress max="{meta["n"]}" value="0"></progress><div class="row"><a class="btn plein" id="reprendre" hidden>Reprendre la lecture</a>'
             f'<a class="btn plein" id="debut" href="1.html">Commencer</a>{pdf}</div>{liens_impression(meta["fichier"])}{f'<div class="liens-fic">{liens}</div>' if liens else ""}</div></section>'
             f'{lien_serie(titre)}{lien_carnet(s)}<div id="marques"></div><section class="panel ltoc{" petit" if f.get("segments_petits") else ""}"><h2 class="sec">Sommaire</h2>{sommaire_html(f["sommaire"])}</section>')
    d = SITE / "fictions" / s
    (d / "index.html").write_text(page(titre, corps, "../../", f'data-fic="{s}"', ["videos.js", "lecture.js"]), encoding="utf-8")
    meta.update(titre=titre, statut=statut or "", statut_nom=STATUTS.get(statut, ""), aussi=[[x, STATUTS[x]] for x in aussi], surnom=ligne["surnom"], auteur=ligne["auteur"], univers=univers, genres=genres, pdf=lien_pdf)
    meta.pop("risitas", None)
    if risitas:
        meta["risitas"] = True

def migrer(meta):
    """Fictions converties avant la structure en arbre : sommaire reconstruit d'après l'ancienne liste."""
    f, d = meta["fiche"], SITE / "fictions" / meta["slug"]
    if "sommaire" not in f:
        txt = lambda x: " ".join(html.unescape(re.sub(r"<[^>]*>", "", x)).split())
        es, g = [], []
        for m in re.finditer(r'<h3>(.*?)</h3>|<li id="c(\d+)"><a href="\d+\.html">(.*?)</a></li>', f.pop("liste", ""), re.S):
            if m[1] is not None:
                g = [[txt(m[1]), " ".join(IMG.findall(m[1]))]] if txt(m[1]) else []
            else:
                es.append(entree(int(m[2]), txt(m[3]), g, " ".join(IMG.findall(m[3]))))
        f["sommaire"] = es
    if f["sommaire"] and f["sommaire"][0]["titre"] == "Début":
        f["sommaire"][0] = entree(1, "Avant-propos", f["sommaire"][0]["g"], f["sommaire"][0]["img"])
        p = d / "1.html"
        if p.exists():
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("<h2>Début</h2>", "<h2>Avant-propos</h2>").replace("<title>Début</title>", "<title>Avant-propos</title>"), encoding="utf-8")
    (d / "texte.js").unlink(missing_ok=True)      # la recherche ne porte plus que sur les titres

def refaire_fiches(catalogue):
    """Reporte les changements du catalogue sur les fictions déjà converties."""
    for m in SITE.glob("fictions/*/meta.json"):
        meta = json.loads(m.read_text(encoding="utf-8"))
        if "fiche" in meta and meta.get("fichier") in catalogue:
            migrer(meta)
            appliquer_structure(meta)
            meta.pop("v", None)
            if catalogue[meta["fichier"]]["couverture"]:      # couverture indiquée dans le catalogue : reprise sans reconvertir l'ODT
                meta["couverture"] = couverture(catalogue[meta["fichier"]], meta["slug"]) or meta["couverture"]
            ecrire_fiche(meta, catalogue[meta["fichier"]])
            m.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

def couverture_grande(z, chemin):
    """Couverture du livre en grand (lecture) -> img/cv/<empreinte>.webp ; chemin relatif au site, ou None."""
    try:
        data = z.read(chemin)
        cle = hashlib.sha1(data).hexdigest()[:16]
        dest = SITE / "img" / "cv" / (cle + ".webp")
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(io.BytesIO(data)) as im:
                im = im.convert("RGB")
                im.thumbnail((1100, 1100))
                im.save(dest, "WEBP", quality=82)
        return "img/cv/" + cle + ".webp"
    except Exception as e:
        print("  couverture ignorée :", chemin, e)

def convertir(odt, catalogue):
    nom = re.sub(r"_images$", "", odt.stem)
    s = slug(nom)
    print("Conversion :", odt.name)
    fiche = dict(catalogue[nom])
    titre = fiche["titre"] or nom
    with zipfile.ZipFile(odt) as z:
        chs, police, extra = chapitres(z)
        attente = fiche["couverture"].startswith("couvertures-attente/")
        couv = "" if attente else couverture(fiche, s)
        if not couv and extra["couverture"]:      # couverture reprise du livre
            try:
                couv = enregistrer_couverture(io.BytesIO(z.read(extra["couverture"])), s)
            except Exception as e:
                print("  couverture du livre ignorée :", e)
        grandes = []
        for c in extra["couvs"]:
            g = couverture_grande(z, c)
            if g and g not in grandes:
                grandes.append(g)
    if provisoire(couv, nom):
        (SITE / couv).unlink()
        couv = ""
    if not couv and attente:      # image d'attente, tant que le livre n'a pas sa couverture
        couv = couverture(fiche, s)
    liste_titres = FICHES / "titres-en-plus.txt"
    if liste_titres.exists() and nom in liste_titres.read_text(encoding="utf-8-sig").splitlines():
        chs = titres_en_plus(chs)
    if grandes:     # première (et quatrième) de couverture, en grand, au début du livre
        noms = ["Couverture"] if len(grandes) == 1 else ["Première de couverture"] + ["Couverture"] * (len(grandes) - 2) + ["Quatrième de couverture"]
        bloc = '<div class="couvs">' + "".join(f'<figure><img src="../../{g}" alt="{n}" loading="lazy"><figcaption>{n}</figcaption></figure>' for g, n in zip(grandes, noms)) + "</div>"
        if not chs or chs[0]["titre"] != "Avant-propos" or chs[0]["groupes"]:
            chs.insert(0, {"titre": "Avant-propos", "niveau": 3, "html": [], "groupes": [], "images": [], "plein": True})
        chs[0]["html"].insert(0, bloc)
    police_css = re.sub(r"[^\w -]", "", re.split(r"[;,]", police)[0]).strip()
    print("  police :", police_css)
    ecrire_pages(s, nom, titre, couv, chs, extra["avatar"], police_css, fiche)
    n, m = pages_odt(odt), SITE / "fictions" / s / "meta.json"
    if n and m.exists():
        d = json.loads(m.read_text(encoding="utf-8"))
        d["pages"] = n
        m.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")

def images_titre(c):
    i = "".join(c.get("images", []))
    return i and " " + i

def ecrire_pages(s, nom, titre, couv, chs, avatar, police_css, fiche):
    style_police = "<style>main,.avatar{font-family:'%s',Arial,Helvetica,sans-serif}</style>" % police_css
    d = SITE / "fictions" / s
    d.mkdir(parents=True, exist_ok=True)
    for vieux in d.glob("*.html"):
        vieux.unlink()
    (d / "texte.js").unlink(missing_ok=True)
    es, prec_g = [], []
    for n, c in enumerate(chs, 1):
        prec = f'<a class="btn" href="{n-1}.html">← Précédent</a>' if n > 1 else "<span></span>"
        suiv = f'<a class="btn plein" href="{n+1}.html">Suivant →</a>' if n < len(chs) else '<a class="btn" href="index.html">Sommaire</a>'
        nav = f'<nav class="pied">{prec}{suiv}</nav>'
        g = c["groupes"]
        sur = ligne_arc(g, prec_g, c["titre"])
        prec_g = g
        corps = (style_police + f'<article class="lecture"><header>{sur}<h2>{html.escape(c["titre"])}{images_titre(c)}</h2></header><main>'
                 + "\n".join(c["html"]) + "</main></article>" + nav)
        corps = re.sub(r"(?<=\w)\u200d(?=\w)", "", corps)  # caractères invisibles (ZWJ) restés dans certains ODT
        corps = raccourcir_traits(corps)
        (d / f"{n}.html").write_text(page(c["titre"], corps, "../../", f'data-fic="{s}" data-chap="{n}"', ["videos.js", "lecture.js"]), encoding="utf-8")
        es.append(entree(n, c["titre"], g, "".join(c.get("images", []))))
    # tout ce qu'il faut pour refaire la fiche sans l'ODT, quand le catalogue change
    meta = {"slug": s, "fichier": nom, "titre": titre, "couverture": couv, "n": len(chs),
            "fiche": {"sommaire": es, "avatar": avatar, "police": police_css}}
    appliquer_structure(meta)
    ecrire_fiche(meta, fiche)
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    print(f"  {len(chs)} chapitre(s)")

def miniatures(livres):
    """Petites couvertures (couvertures/mini/) pour les listes : bien plus légères que l'originale."""
    for l in livres:
        c = l.get("couverture")
        if not c or not (SITE / c).exists():
            continue
        mini = "couvertures/mini/" + Path(c).name
        src, dest = SITE / c, SITE / mini
        if not dest.exists() or dest.stat().st_mtime < src.stat().st_mtime:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(src) as im:
                im = im.convert("RGB")
                im.thumbnail((150, 225))
                im.save(dest, "WEBP", quality=75)
        l["mini"] = mini

COLLECTIFS = {"collectif", "collectifs", "divers", "inconnu", ""}

def serie_de(titre):
    return titre.split(" – ")[0]

def attribuer_auteurs(livres):
    """"auteurs" de chaque fiction. Un recueil collectif reprend l'auteur principal des autres tomes de sa série,
    puis "XXX" pour les auteurs non listés. fiches/auteurs-fictions.json (optionnel) donne la liste exacte :
    {"Fic Paderi Pavés": ["MasskoDeter", "AuteurB", "XXX"]}"""
    f = FICHES / "auteurs-fictions.json"
    voulus = json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}
    principaux = {}
    for l in livres:
        if l["auteur"].strip().lower() not in COLLECTIFS:
            principaux.setdefault(serie_de(l["titre"]), [])
            if l["auteur"] not in principaux[serie_de(l["titre"])]:
                principaux[serie_de(l["titre"])].append(l["auteur"])
    for l in livres:
        if l["fichier"] in voulus:
            l["auteurs"] = voulus[l["fichier"]]
        elif l["auteur"].strip().lower() in COLLECTIFS and principaux.get(serie_de(l["titre"])):
            l["auteurs"] = principaux[serie_de(l["titre"])] + ["XXX"]
        else:
            l["auteurs"] = [l["auteur"]]

def spinoffs(livres, avatars):
    """Spin-offs repérés dans les sommaires (arc ou partie dont le titre commence par « Spin-off ») : l'auteur est lu
    dans le titre (« … par X » ou « … (X) »), son image au tout début de la première page du spin-off.
    Complète avatars (auteur -> {"avatar"}) pour les auteurs sans image ; renvoie la liste pour la page Auteurs.
    fiches/spinoffs-auteurs.json (optionnel) : {"noms": {"Variante": "Nom"}, "avatars": {"Nom": "img/.."}, "auteurs": {"Titre du spin-off": "Nom"}, "ajouts": [{"a": "Nom", "s": "slug", "page": "titre de la page", "t": "libellé"}]}"""
    f = FICHES / "spinoffs-auteurs.json"
    reglages = json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}
    cle = lambda a: slug(a).replace("-", "")
    connus = {cle(a): a for a in avatars}
    for l in livres:
        for a in l.get("auteurs", []):
            connus.setdefault(cle(a), a)
    for v, a in reglages.get("noms", {}).items():
        connus[cle(v)] = a
    trouves, sans_auteur, images = [], [], {}
    for l in livres:
        d = SITE / "fictions" / l["slug"]
        vus = set()
        for e in l["fiche"]["sommaire"]:
            for g, _ in e["g"]:
                if g in vus or not re.match(r"spin-?offs?\b", g, re.I):
                    continue
                vus.add(g)
                a = reglages.get("auteurs", {}).get(g)
                if not a:
                    m = re.search(r"\bpar\s+(.+?)\s*$", g) or re.search(r"\(([^()]+)\)\s*$", g) or re.match(r"spin-?off de ([^\s:]+)\s*:", g, re.I)
                    a = m[1].strip() if m else None
                if not a:
                    sans_auteur.append((l["titre"], e["n"], g))
                    continue
                if a.lower() == "divers auteurs":      # recueil de plusieurs mains : pas de fiche d'auteur
                    continue
                a = connus.setdefault(cle(a), a)
                page_ = d / f"{e['n']}.html"
                im = None
                if page_.exists():
                    main = page_.read_text(encoding="utf-8").split("<main>", 1)[-1]
                    m = re.search(r'<img[^>]*src="\.\./\.\./(img/[^"]+)"', main)
                    if m and m.start() < 60:
                        im = m[1]
                label = re.sub(r"\s+(par\s+.+|\([^()]+\))\s*$", "", g)
                label = re.sub(r"^(spin-?offs?) de " + re.escape(a) + r"\s*:\s*", r"\1 ", label, flags=re.I)
                label = re.sub(r"^spin-?offs?\s*[:\-–]?\s*", "", label, flags=re.I).strip() or g
                label = re.sub(r"^avec\s+[^-–]+?\s+[-–]\s+(?=\S)", "", label)   # « Spin-off avec Frodon - Titre » : la fiche d'auteur ne garde que « Titre »
                if label.startswith("("):    # « Spin-off (dramatisé ?) du jour où… » : « Spin-off » fait partie du nom
                    label = "Spin-off " + label
                trouves.append({"a": a, "s": l["slug"], "n": e["n"], "t": label})
                if im:
                    images.setdefault(a, im)
    for x in reglages.get("ajouts", []):      # spin-offs déclarés à la main (titre de page), sans groupe « Spin-off » au sommaire
        n = next((e["n"] for l in livres if l["slug"] == x["s"] for e in l["fiche"]["sommaire"] if e["titre"] == x["page"]), None)
        if n:
            trouves.append({"a": x["a"], "s": x["s"], "n": n, "t": x["t"]})
            page_ = SITE / "fictions" / x["s"] / f"{n}.html"      # image de l'auteur au tout début du spin-off
            if page_.exists():
                m = re.search(r'<img[^>]*src="\.\./\.\./(img/[^"]+)"', page_.read_text(encoding="utf-8").split("<main>", 1)[-1])
                if m and m.start() < 60:
                    images.setdefault(x["a"], m[1])
        else:
            print("  ! spin-off ajouté introuvable :", x["s"], x["page"])
    for a, im in {**images, **reglages.get("avatars", {})}.items():
        if not avatars.get(a, {}).get("avatar"):
            avatars.setdefault(a, {})["avatar"] = im
    sans_image = sorted({x["a"] for x in trouves if not avatars.get(x["a"], {}).get("avatar")})
    partage = collections.defaultdict(set)
    for a, im in images.items():
        partage[im].add(a)
    if sans_image:
        print("  ! auteurs de spin-offs sans image :", ", ".join(sans_image))
    for im, aa in partage.items():
        if len(aa) > 1:
            print("  ! même image pour plusieurs auteurs de spin-offs :", ", ".join(sorted(aa)), "(" + im + ")")
    for t, n, g in sans_auteur:
        print(f"  ! spin-off sans auteur indiqué : {t}, page {n} : {g}")
    return trouves

def liens_chapitres(metas):
    """fiches/liens-chapitres.csv (;) : fiction ; chapitre ; vers_fiction ; vers_chapitre ; libelle
    Relie un chapitre à un spin-off, un pavé... (le lien inverse est créé tout seul).
    fiction : nom de fichier du catalogue ; chapitre : numéro du titre (92), ou #page, ou titre exact."""
    f = FICHES / "liens-chapitres.csv"
    if not f.exists():
        return {}
    brut = f.read_bytes()
    try: texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError: texte = brut.decode("cp1252")
    sep = max(";,\t", key=texte.split("\n")[0].count)
    par = {}
    for m in metas:
        par[m["fichier"].lower()] = par[m["slug"]] = m
    def trouver(nom):
        m = par.get(nom.strip().lower()) or par.get(slug(nom))
        if not m: print("  liens-chapitres : fiction inconnue :", nom)
        return m
    def page_de(m, ref):
        ref = ref.strip()
        if not ref: return 0
        es = m["fiche"]["sommaire"]
        if ref.startswith("#") and ref[1:].isdigit() and int(ref[1:]) <= len(es): return int(ref[1:])
        for e in es:
            if ref in (e["num"], e["titre"]) or ref.lower() == e["titre"].lower(): return e["n"]
        print("  liens-chapitres : chapitre introuvable :", m["fichier"], ref)
    def nom(m, n):
        e = next((e for e in m["fiche"]["sommaire"] if e["n"] == n), None)
        suite = m["titre"].split(" – ", 1)[1] if " – " in m["titre"] else m["titre"]
        return suite + (" · " + e["court"] if e else "")
    res = {}
    def ajouter(m, n, cible, ncible, t):
        l = res.setdefault(m["slug"], {}).setdefault(str(n), [])
        if not any(x["s"] == cible["slug"] and x["n"] == ncible for x in l):
            l.append({"s": cible["slug"], "n": ncible, "t": t})
    for l in csv.DictReader(io.StringIO(texte, newline=""), delimiter=sep):
        a, b = trouver(l.get("fiction") or ""), trouver(l.get("vers_fiction") or "")
        if not a or not b: continue
        na, nb = page_de(a, l.get("chapitre") or ""), page_de(b, l.get("vers_chapitre") or "")
        if na is None or nb is None or not na: continue
        ajouter(a, na, b, nb or 1, (l.get("libelle") or "").strip() or nom(b, nb))
        if nb: ajouter(b, nb, a, na, nom(a, na))
    return res

def paves(metas):
    """fiches/paves/<slug du tome extra>.csv (; pave ; fiction ; chapitre ; titre ...), fait par construire_paves.py.
    Un « tome extra » (pavés, oracles, théories des lecteurs) est lu en parallèle de la fiction : il n'est pas listé
    sur l'accueil, et chaque chapitre de la fiction annonce « ＋N extras » ; chaque extra propose le retour au chapitre.
    pave = numéro de page dans le tome extra ; fiction = nom de fichier du catalogue ; chapitre = numéro de page.
    Renvoie {"extras": {slug du tome extra: {"de": [fictions], "p": {page: [fiction, page du chapitre, libellé]}}},
             "chap": {fiction: {page du chapitre: [[tome extra, page, titre], ...]}}}"""
    res = {"extras": {}, "chap": {}}
    dossier = FICHES / "paves"
    if not dossier.exists():
        return res
    par = {m["slug"]: m for m in metas}
    par_nom = {m["fichier"].lower(): m for m in metas}
    for f in sorted(dossier.glob("*.csv")):
        extra = par.get(f.stem)
        if not extra:
            print("  paves : tome extra introuvable :", f.name)
            continue
        brut = f.read_bytes()
        try: texte = brut.decode("utf-8-sig")
        except UnicodeDecodeError: texte = brut.decode("cp1252")
        sep = max(";,\t", key=texte.split("\n")[0].count)
        titres = {e["n"]: e["titre"] for e in extra["fiche"]["sommaire"]}
        p, de = {}, []
        for l in csv.DictReader(io.StringIO(texte, newline=""), delimiter=sep):
            fic = par_nom.get((l.get("fiction") or "").strip().lower()) or par.get(slug(l.get("fiction") or ""))
            pave, chap = (l.get("pave") or "").strip(), (l.get("chapitre") or "").strip()
            if not fic or not pave.isdigit() or not chap.isdigit() or int(pave) not in titres:
                print("  paves : ligne ignorée (%s) :" % f.name, dict(l))
                continue
            e = next((e for e in fic["fiche"]["sommaire"] if e["n"] == int(chap)), None)
            if not e:
                print("  paves : chapitre introuvable (%s) :" % f.name, dict(l))
                continue
            lib = ("Chapitre " + e["court"]) if e["num"] else e["court"]
            p[pave] = [fic["slug"], int(chap), lib]
            res["chap"].setdefault(fic["slug"], {}).setdefault(chap, []).append([extra["slug"], int(pave), titres[int(pave)]])
            if fic["slug"] not in de:
                de.append(fic["slug"])
        res["extras"][extra["slug"]] = {"de": de, "p": p}
    return res

def dedoublonner():
    """Images identiques à l'octet sous des noms différents : les chapitres pointent vers un seul fichier."""
    ref = re.compile(r"(?<=img/)[0-9a-f]{2}/[0-9a-f]{16}(?:-r)?(?:-sf)?\.webp")
    chapitres = [p for p in SITE.glob("fictions/*/*.html") if p.name != "index.html"]
    # une image citée ailleurs (couverture, avatar, page de texte) garde toujours son fichier
    autres = [p for d in (SITE, FICHES) for p in d.rglob("*") if p.suffix in (".html", ".js", ".json", ".css") and p not in set(chapitres)]
    gardees = {n for p in autres for n in ref.findall(p.read_text(encoding="utf-8", errors="ignore"))}
    memes = collections.defaultdict(list)
    for f in SITE.glob("img/??/*.webp"):
        memes[hashlib.sha1(f.read_bytes()).digest()].append(f.parent.name + "/" + f.name)
    vers = {}
    for noms in memes.values():
        noms.sort(key=lambda n: (n not in gardees, n))
        vers.update((n, noms[0]) for n in noms[1:] if n not in gardees)
    for p in chapitres:
        texte = p.read_bytes().decode("utf-8")
        neuf = ref.sub(lambda m: vers.get(m[0], m[0]), texte)
        if neuf != texte:
            p.write_bytes(neuf.encode("utf-8"))
    for n in vers:
        (SITE / "img" / n).unlink()
    print(f"Images en double : {len(vers)} remplacées par un seul exemplaire")

def introuvable():
    """docs/404.html : affichée par GitHub Pages pour une adresse inconnue (chemins complets obligatoires)."""
    base = "/FicEnLivre/"
    (SITE / "404.html").write_text(
        '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex"><script>try{var t=localStorage.getItem(\'theme\');if(t)document.documentElement.dataset.theme=t}catch(e){}</script>'
        f'<title>Page introuvable</title><link rel="stylesheet" href="{base}assets/style.css"></head><body>'
        f'<main style="max-width:32rem;margin:0 auto;padding:40px 20px;text-align:center"><img src="{base}assets/logo.webp" alt="FicEnLivre" style="width:180px;max-width:60%">'
        '<h1>Page introuvable</h1><p>Cette page n\'existe pas ou a changé d\'adresse.</p>'
        f'<p style="margin-top:20px"><a class="btn" href="{base}index.html">Retour aux fictions</a></p></main></body></html>', encoding="utf-8")

def nettoyer_images():
    """Supprime les images qui ne sont plus utilisées par aucun chapitre."""
    utilisees = set()
    for p in SITE.glob("fictions/*/*.html"):
        utilisees.update(re.findall(r'(?:src|data-sf)="../../img/(../[0-9a-f]+(?:-r)?(?:-sf)?\.webp)"', p.read_text(encoding="utf-8")))
    for f in SITE.glob("img/*/*.webp"):
        if not re.fullmatch(r"[0-9a-f]{2}", f.parent.name):      # img/cv (grandes couvertures), img/av (avatars d'auteurs) : gardés
            continue
        if f.parent.name + "/" + f.name not in utilisees:
            f.unlink()

def logo():
    """fiches/logo.png (fond transparent) -> logo du site et icône d'onglet."""
    source = FICHES / "logo.png"
    if not source.exists():
        return
    with Image.open(source) as im:
        im = im.convert("RGBA")
        petit = im.copy()
        petit.thumbnail((460, 460))
        petit.save(SITE / "assets/logo.webp", "WEBP", quality=90)
        l, h = im.size      # icône : le visage, en carré
        c = round(l * .72)
        x = round(l * .61 - c / 2)
        im.crop((x, 0, x + c, c)).resize((192, 192), Image.LANCZOS).save(SITE / "assets/icone.png", optimize=True)

def telecharger(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 FicEnLivre"}), timeout=15) as r:
        return r.read(2_000_000).decode("utf-8", "replace")

def titre_archive(i):
    """Titre d'une vidéo disparue, d'après la Wayback Machine (pas toujours disponible)."""
    try:
        r = json.loads(telecharger("https://archive.org/wayback/available?url=" + quote("youtube.com/watch?v=" + i, safe="")))
        page_archivee = telecharger(r["archived_snapshots"]["closest"]["url"].replace("http://", "https://", 1))
        m = (re.search(r'<meta (?:property|name)="(?:og:)?title" content="([^"]+)"', page_archivee)
             or re.search(r"<title>\s*(.+?) - YouTube\s*</title>", page_archivee, re.S))
        t = " ".join(html.unescape(m[1]).split()) if m else ""
        return "" if t.lower() in ("", "youtube") else t
    except Exception:
        return ""

def tester_video(i):
    """(état, titre) ; None si YouTube n'a pas pu être interrogé."""
    try:
        r = json.loads(telecharger("https://www.youtube.com/oembed?format=json&url=" + quote("https://www.youtube.com/watch?v=" + i, safe="")))
        return "ok", r.get("title", "")
    except HTTPError as e:
        if e.code in (400, 404): return "indisponible", ""
        if e.code in (401, 403): return "restreinte", ""    # privée, ou lecture hors YouTube refusée
    except Exception:
        pass

def musiques_drive():
    """{identifiant YouTube : identifiant Drive}, d'après fiches/musiques-drive.csv (youtube;drive;fichier)."""
    f = FICHES / "musiques-drive.csv"
    if not f.exists():
        return {}
    with open(f, encoding="utf-8-sig", newline="") as entree:
        return {l["youtube"].strip(): l["drive"].strip() for l in csv.DictReader(entree, delimiter=";") if l.get("drive")}

def videos(forcer=False):
    """Vérifie les vidéos citées dans le site ; écrit youtube.json, videos-a-verifier.csv et assets/videos.js."""
    cites = {}
    for p in sorted(SITE.glob("fictions/*/[0-9]*.html"), key=lambda p: (p.parent.name, int(p.stem))):
        for i in re.findall(r'data-v="([\w-]{11})"', p.read_text(encoding="utf-8")):
            cites.setdefault(i, []).append(f"{p.parent.name}/{p.name}")
    f = FICHES / "youtube.json"
    connu = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    jour = datetime.date.today()
    limite = (jour - datetime.timedelta(days=30)).isoformat()
    a_voir = [i for i in cites if forcer or connu.get(i, {}).get("date", "") < limite]
    if a_voir:
        print("Vérification de", len(a_voir), "vidéo(s) YouTube...")
        def voir(i):
            r = tester_video(i)
            if r and r[0] != "ok" and not connu.get(i, {}).get("titre"):
                r = r[0], titre_archive(i)
            return i, r
        echecs = 0
        with concurrent.futures.ThreadPoolExecutor(6) as ex:
            for n, (i, r) in enumerate(ex.map(voir, a_voir), 1):
                if n % 20 == 0:
                    print("    vidéos : %d / %d" % (n, len(a_voir)), flush=True)
                    f.write_text(json.dumps(connu, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
                if not r:
                    echecs += 1
                    continue
                v = connu.setdefault(i, {"titre": "", "remplacement": ""})
                v.update(etat=r[0], titre=r[1] or v.get("titre", ""), date=jour.isoformat())
        if echecs:
            print(" ", echecs, "vidéo(s) non vérifiée(s) : pas de réponse de YouTube")
    f.write_text(json.dumps(connu, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    site, soucis = {}, []
    for i, lieux in cites.items():
        v = connu.get(i)
        if not v:
            continue
        r = youtube(v.get("remplacement", "")) if v.get("remplacement") else None
        site[i] = {"t": v.get("titre", ""), "e": v.get("etat", ""), "r": r[0] if r else ""}
        if v.get("etat") not in (None, "ok") and not r:
            soucis.append([v["etat"], v.get("titre", ""), "https://www.youtube.com/watch?v=" + i, " ".join(lieux)])
    with open(FICHES / "videos-a-verifier.csv", "w", encoding="utf-8-sig", newline="") as sortie:
        w = csv.writer(sortie, delimiter=";")
        w.writerows([["etat", "titre", "lien", "pages"], *soucis])
    # musiques hébergées sur Drive (fiches/musiques-drive.csv) : lecteur Drive à la place de celui de YouTube
    for i, d in musiques_drive().items():
        if i in site:
            site[i]["d"] = d
    (SITE / "assets/videos.js").write_text("const VIDEOS=" + json.dumps(site, ensure_ascii=False) + ";", encoding="utf-8")
    if soucis:
        print(" ", len(soucis), "vidéo(s) à vérifier : fiches/videos-a-verifier.csv")

def polices_site():
    """Polices de l'habillage (fiches/polices-site/, nom : Famille--poids-style--jeu.woff2)."""
    css = ""
    plages = {"latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+FFFD",
              "latin-ext": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20C0,U+2C60-2C7F,U+A720-A7FF"}
    for f in sorted((FICHES / "polices-site").glob("*.woff2")):
        famille, forme, jeu = f.stem.split("--")
        poids, style = forme.split("-")
        (SITE / "assets/polices").mkdir(exist_ok=True)
        dest = slug(f.stem) + ".woff2"
        shutil.copy(f, SITE / "assets/polices" / dest)
        css += ("@font-face{font-family:'%s';font-weight:%s;font-style:%s;font-display:swap;src:url('polices/%s');unicode-range:%s}\n"
                % (famille, poids, style, dest, plages[jeu]))
    return css

def noter_detoures():
    """fiches/stickers-detoures.txt : les stickers dont le fond blanc est retiré à l'affichage."""
    vus = set()
    for p in SITE.glob("fictions/*/*.html"):
        vus.update(re.findall(r'<img src="../../img/([^"]+)"[^>]*? data-sf="(?!fond)', p.read_text(encoding="utf-8")))
    (FICHES / "stickers-detoures.txt").write_text("".join(n + "\n" for n in sorted(vus)), encoding="utf-8")

def polices():
    """Copie les fichiers de fiches/polices/ ; le nom du fichier = nom de la police."""
    css = ""
    for f in (FICHES / "polices").glob("*"):
        if f.suffix.lower() in (".ttf", ".otf", ".woff", ".woff2"):
            (SITE / "assets/polices").mkdir(exist_ok=True)
            dest = slug(f.stem) + f.suffix.lower()
            shutil.copy(f, SITE / "assets/polices" / dest)
            css += "@font-face{font-family:'%s';src:url('polices/%s')}\n" % (re.sub(r"[^\w -]", "", f.stem), dest)
    return css

def agrandir_pokemons():
    """Stickers de Pokémon (liste fiches/pokemons-stickers.txt) des fictions de l'univers Pokémon : affichage agrandi de 40 %,
    seulement s'ils sont à la taille de base (ceux déjà agrandis à la main ne bougent pas). Les images ne sont pas modifiées."""
    f = FICHES / "pokemons-stickers.txt"
    if not f.exists():
        return
    liste = {l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    balise = re.compile(r'<img src="(\.\./\.\./img/[0-9a-f]{2}/([0-9a-f]{16})(?:-r)?(?:-sf)?\.webp)"([^>]*?) width="(\d+)" height="(\d+)"([^>]*?) style="width:([0-9.]+)em"')
    def agrandir(m):
        em, larg = float(m[7]), int(m[4])
        if m[2] not in liste or not 0.032 <= em / larg < 0.0425 or "data-pk" in m[3] + m[6]:
            return m[0]
        return f'<img src="{m[1]}"{m[3]} width="{m[4]}" height="{m[5]}"{m[6]} data-pk="1" style="width:{em * 1.4:.3f}em"'
    n = 0
    for meta in SITE.glob("fictions/*/meta.json"):
        if "Pokémon" not in json.loads(meta.read_text(encoding="utf-8")).get("univers", []):
            continue
        for p in meta.parent.glob("*.html"):
            texte = p.read_bytes().decode("utf-8")
            neuf = balise.sub(agrandir, texte)
            if neuf != texte:
                n += len(re.findall("data-pk", neuf)) - len(re.findall("data-pk", texte))
                p.write_bytes(neuf.encode("utf-8"))
    print(f"Stickers de Pokémon agrandis de 40 % : {n} nouveau(x)")

BANDEAU_JOURS = 3      # bandeau NEW / UP : entrées datées de moins de N jours avant la plus récente

def lire_nouveautes():
    """fiches/nouveautes.txt : « date | new, up ou masque | slugs séparés par des virgules | texte facultatif »."""
    f, res = FICHES / "nouveautes.txt", []
    if f.exists():
        for l in f.read_text(encoding="utf-8-sig").splitlines():
            x = [c.strip() for c in l.split("|", 3)] + [""]
            if not l.lstrip().startswith("#") and len(x) > 3 and re.fullmatch(r"\d{4}-\d\d-\d\d", x[0]) and x[1] in ("new", "up", "masque"):
                res.append({"date": x[0], "type": x[1], "slugs": [a.strip() for a in x[2].split(",") if a.strip()], "texte": x[3]})
    return res

def noter_nouveautes(metas):
    """Ajoute à nouveautes.txt les livres inconnus (new) et ceux qui ont gagné des pages (up)."""
    f, c = FICHES / "nouveautes.txt", FICHES / "nouveautes-comptes.json"
    if not f.exists():
        return
    avant = json.loads(c.read_text(encoding="utf-8")) if c.exists() else {}
    connus = {a for e in lire_nouveautes() for a in e["slugs"]}
    jour = datetime.date.today().isoformat()
    neufs = [m["slug"] for m in metas if m["slug"] not in connus]
    lignes = [f"{jour} | new | {', '.join(neufs)} |"] if neufs else []
    for m in metas:
        ajout = m["n"] - avant.get(m["slug"], m["n"])
        if m["slug"] in connus and ajout > 0:
            lignes.append(f"{jour} | up | {m['slug']} | {ajout} page(s) de plus")
    if lignes:
        t = f.read_text(encoding="utf-8-sig")
        f.write_text(t.rstrip("\n") + "\n" + "\n".join(lignes) + "\n", encoding="utf-8")
        print("Nouveautés notées dans fiches/nouveautes.txt (à relire) :", *lignes, sep="\n  ")
    c.write_text(json.dumps({m["slug"]: m["n"] for m in metas}, indent=0, sort_keys=True), encoding="utf-8")

def bandeaux(livres):
    """Champ « badge » (new ou up) des livres ajoutés ou complétés récemment."""
    es = [e for e in lire_nouveautes() if e["type"] != "masque"]
    if not es:
        return
    seuil = (datetime.date.fromisoformat(max(e["date"] for e in es)) - datetime.timedelta(days=BANDEAU_JOURS - 1)).isoformat()
    b = {}
    for e in sorted(es, key=lambda e: e["date"]):
        if e["date"] >= seuil:
            for a in e["slugs"]:
                b[a] = "new" if b.get(a) == "new" else e["type"]
    for l in livres:
        if l["slug"] in b:
            l["badge"] = b[l["slug"]]

def ecrire_nouveautes(metas):
    """docs/nouveautes.html : l'historique des ajouts, du plus récent au plus ancien."""
    M = {m["slug"]: m for m in metas}
    es = [e for e in lire_nouveautes() if e["type"] != "masque"]
    mois = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
    def date(d):
        a, m, j = map(int, d.split("-"))
        return f"{'1er' if j == 1 else j} {mois[m-1]} {a}"
    debut = date(min(e["date"] for e in es)) if es else ""
    corps = f'<div class="tete"><h1>Nouveautés</h1><p>Les fictions ajoutées ou complétées sur le site, depuis son ouverture le {debut}.</p></div>'
    for d in sorted({e["date"] for e in es}, reverse=True):
        corps += f'<section class="panel nouv"><h2 class="sec">{date(d)}</h2>'
        for type_, titre in (("new", "Ajouts"), ("up", "Mises à jour")):
            bloc = ""
            for e in (e for e in es if e["date"] == d and e["type"] == type_):
                items = "".join(f'<li><a href="fictions/{a}/index.html">{html.escape(M[a]["titre"])}</a> <small>par {html.escape(M[a]["auteur"])}</small>' + (' <span class="tag risitas">Risitas</span>' if M[a].get("risitas") else "") + '</li>'
                                for a in e["slugs"] if a in M)
                texte = f"<p>{html.escape(e['texte'])}</p>" if e["texte"] else ""
                if len(e["slugs"]) > 20:
                    items = f"<details><summary>Voir les {len(e['slugs'])} titres</summary><ul>{items}</ul></details>"
                elif items:
                    items = f"<ul>{items}</ul>"
                bloc += texte + items
            if bloc:
                corps += f'<h3><span class="bandeau {type_}">{type_.upper()}</span> {titre}</h3>{bloc}'
        corps += "</section>"
    (SITE / "nouveautes.html").write_text(page("Nouveautés", corps, "", 'data-page="nouveautes"'), encoding="utf-8")

def message_suite(info):
    """Encadré de fin d'une fiction en cours : Google Doc (« Suite : » ou sommaire) sinon topic à la page d'arrêt."""
    lien = lambda u, t: f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{t}</a>'
    google = [u for _, u in info.get("suite", []) + info.get("sommaire", []) if "docs.google.com" in u]
    autre = [u for _, u in info.get("suite", [])]
    topics, arret = info.get("topic", []), info.get("arret")
    t = "<p><b>Cette fiction n’est pas terminée.</b></p>"
    if google:
        t += f'<p>Pour lire la suite, consultez {lien(google[0], "le Google Doc suivant")}.</p>'
    elif autre:
        t += f'<p>Pour lire la suite, {lien(autre[-1], "allez ici")}.</p>'
    if topics:
        u, ou = topics[-1][1], "sur le topic"
        if arret:
            u, n = re.subn(r"(/forums/\d+-\d+-\d+-)\d+(-)", rf"\g<1>{arret}\g<2>", u)
            if n:
                ou = f"sur le topic, à partir de la page {arret}"
        t += f'<p>{"Ou continuez" if google or autre else "Pour lire la suite, allez"} {lien(u, ou)}.</p>'
    return f'<aside class="suite">{t}</aside>'

def messages_suite(metas):
    """Pose le message sur la dernière page du dernier tome de chaque fiction « En cours » (le retire des autres)."""
    infos, dernier = lire_infos(), {}
    for m in metas:
        serie, _, tome = m["titre"].partition(" – ")
        num = re.fullmatch(r"(?:Tome (\d+))?", tome)
        if num:       # ni pavés, ni spin-offs, ni tomes extras
            k, n = (serie, m["auteur"]), int(num[1] or 0)
            if k not in dernier or n > dernier[k][0]:
                dernier[k] = (n, m)
    cibles = {}
    for (serie, auteur), (_, m) in dernier.items():
        i = {**infos.get(cle_infos(serie, auteur), {}), **infos.get(cle_infos(m["titre"], auteur), {})}
        if i.get("statut") == "en-cours":
            cibles[SITE / "fictions" / m["slug"] / f"{m['n']}.html"] = message_suite(i)
    motif = re.compile(r'<aside class="suite">.*?</aside>', re.S)
    for p in SITE.glob("fictions/*/[0-9]*.html"):
        texte = p.read_bytes().decode("utf-8")
        if p not in cibles and '<aside class="suite">' not in texte:
            continue
        neuf = motif.sub("", texte)
        if p in cibles:
            neuf = neuf.replace("</main></article>", "</main>" + cibles[p] + "</article>", 1)
        if neuf != texte:
            p.write_bytes(neuf.encode("utf-8"))
    print(f"Message « à suivre » : {len(cibles)} fiction(s) en cours")

def main():
    for d in (SITE / "assets", SITE / "img", SITE / "couvertures", SITE / "fictions", FICHES / "polices", ODT):
        d.mkdir(parents=True, exist_ok=True)
    forcer = "--videos" in sys.argv
    fichiers = [Path(a) for a in sys.argv[1:] if a != "--videos"] or sorted(ODT.rglob("*.odt"))
    if not fichiers:
        print("Aucun .odt dans", ODT, ": seul l'accueil est régénéré.")
    for nom, texte in (("assets/style.css", CSS + CSS_PLUS + polices_site() + polices()), ("assets/perso.css", "/* vos retouches */\n"), ("assets/lecture.js", LECTURE), ("assets/accueil.js", ACCUEIL), ("assets/menu.js", MENU), ("assets/listes.js", LISTES), (".nojekyll", "")):
        f = SITE / nom
        if nom != "assets/perso.css" or not f.exists():   # seul perso.css est conservé
            f.write_text(texte, encoding="utf-8")
    gi = RACINE / ".gitignore"
    if not gi.exists():
        gi.write_text("odt/*\n*.odt\n*.pdf\n", encoding="utf-8")
    catalogue = ajouter_au_catalogue(fichiers)
    erreurs = 0
    for f in fichiers:
        try:
            convertir(f, catalogue)
        except Exception as e:
            erreurs += 1
            print("  ERREUR :", e)
    if fichiers and not erreurs:
        nettoyer_images()
        noter_detoures()
    refaire_fiches(catalogue)
    if not erreurs:
        agrandir_pokemons()
        agrandissables.appliquer()
        dedoublonner()
    metas = [json.loads(m.read_text(encoding="utf-8")) for m in sorted(SITE.glob("fictions/*/meta.json"))]
    metas = [m for m in metas if "sommaire" in m.get("fiche", {})]
    pav = paves(metas)
    # tomes reliés aux chapitres mais qui restent listés comme des tomes normaux (un slug par ligne)
    f = FICHES / "paves-visibles.txt"
    visibles = set(f.read_text(encoding="utf-8-sig").split()) if f.exists() else set()
    caches = set(pav["extras"]) - visibles
    titres = {m["slug"]: [[e["n"], e["titre"], [g[0] for g in e["g"]]] for e in m["fiche"]["sommaire"] if not e.get("cache")] for m in metas if m["slug"] not in caches}
    (SITE / "assets/titres.js").write_text("const TITRES=" + json.dumps(titres, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8")
    liens_ch = liens_chapitres(metas)
    livres = [{**{k: v for k, v in m.items() if k != "fiche"}, **({"cache": True} if m["slug"] in caches else {})} for m in metas]       # la fiche sert à refaire la page, inutile à l'accueil ; "cache" = tome extra, hors des listes
    noter_nouveautes(metas)
    bandeaux(livres)
    ecrire_nouveautes(metas)
    messages_suite(metas)
    miniatures(livres)
    attribuer_auteurs(livres)
    aut = auteurs()
    spins = spinoffs(metas, aut)
    (SITE / "assets/catalogue.js").write_text("const CATALOGUE=" + json.dumps(livres, ensure_ascii=False) + ";\nconst LIENS=" + json.dumps(liens_series(), ensure_ascii=False) + ";\nconst EXTRAS=" + json.dumps(extras(), ensure_ascii=False) + ";\nconst AUTEURS=" + json.dumps(aut, ensure_ascii=False) + ";\nconst SPINOFFS=" + json.dumps(spins, ensure_ascii=False) + ";\nconst LIENSCH=" + json.dumps(liens_ch, ensure_ascii=False) + ";\nconst PAVES=" + json.dumps(pav, ensure_ascii=False, separators=(",", ":")) + ";\nconst VISIBLES=CATALOGUE.filter(f=>!f.cache);", encoding="utf-8")
    corps = ('<img class="accueil-logo" src="assets/logo.webp" alt="FicEnLivre"><div class="tete"><h1>Bibliothèque</h1><p>Lisez les fictions directement ici, ou ouvrez leur PDF. '
             'Le site retient où vous vous êtes arrêté et vos marque-pages (sur cet appareil). Fictions ajoutées ou complétées : voir les <a href="nouveautes.html">Nouveautés</a>.</p></div>'
             '<section class="panel" id="recherche-zone"><form id="recherche" class="chercher"><input id="mot" type="search" placeholder="Titre de fiction, arc, partie ou chapitre">'
             '<button class="btn">Rechercher</button><button type="button" class="btn" id="plusf" aria-expanded="false" aria-controls="filtres" title="Filtres">+</button><span class="types" role="group" aria-label="Afficher"><button type="button" class="btn plein" id="voir-f" aria-pressed="true">Fictions</button><button type="button" class="btn plein" id="voir-r" aria-pressed="true">Risitas</button></span><select id="tri" aria-label="Tri"><option value="titre">Tri alphabétique</option><option value="auteur">Tri par auteur</option><option value="statut">Tri par statut</option></select></form></section>'
             '<h2 class="sec pli" id="titre-f"><button type="button" aria-controls="liste">Fictions <span id="compte"></span> <i aria-hidden="true">▾</i></button></h2><div class="filtres" id="filtres" hidden>'
             '<select id="auteur"><option value="">Tous les auteurs</option></select>'
             '<select id="univers"><option value="">Tous les univers</option></select>'
             '<select id="genre"><option value="">Tous les genres</option></select>'
             '<select id="statut"><option value="">Tous les statuts</option></select>'
             '</div>'
             '<p id="aucun-type" hidden>Activez « Fictions » ou « Risitas » pour afficher la bibliothèque.</p><div id="liste"></div>'
             '<h2 class="sec pli" id="titre-r"><button type="button" aria-controls="liste-r">Risitas <span id="compte-r"></span> <i aria-hidden="true">▾</i></button></h2>'
             '<div id="liste-r"></div><div id="trouves"></div>')
    (SITE / "index.html").write_text(page("Bibliothèque", corps, "", 'data-page="fictions"', scripts=["accueil.js"]), encoding="utf-8")
    ecrire_listes()
    ecrire_etat(statistiques(metas, livres, spins, lire_catalogue()))
    ecrire_carnets(metas)
    videos(forcer)
    logo()
    introuvable()
    versionner()
    poids = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    print(f"Poids du site : {poids/1048576:.1f} Mo (limite GitHub Pages : 1 Go)")

if __name__ == "__main__":
    main()
    if sys.platform == "win32":
        input("Entrée pour fermer...")

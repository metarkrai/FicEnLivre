#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FicEnLivre-SansDoc.py : Google Sheets (liens) -> un fichier .odt par feuille.

    python FicEnLivre-SansDoc.py                 construit les livres
    python FicEnLivre-SansDoc.py --rafraichir    relit aussi les messages déjà en cache

Feuille : colonne B = lien, colonne A =
    Chapitre 1                    titre intermédiaire (Titre 3, dans le sommaire)
    # Arc 1 : Nom                 grand titre (Titre 1)
    # Arc 1 : Nom | Chapitre 1    les deux
    -                             ligne de === seule
    (vide)                        suite du message précédent
La lecture s'arrête à la première feuille dont B1 est vide.
Dossiers créés : cache_messages/, cache_images/ (communs à toutes les fictions), livres/.
Un livre existant n'est jamais écrasé. modele.odt (obligatoire) : le fichier vierge
(couvertures, introduction, sommaire conservés ; le contenu remplace la partie numérotée).
"""
import hashlib, io, json, os, re, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
from xml.sax.saxutils import escape, quoteattr

import requests
from bs4 import BeautifulSoup, NavigableString, Comment
from PIL import Image

# ===================== RÉGLAGES =====================
SHEET_ID = 'COLLER_ICI_L_ID_DU_GOOGLE_SHEETS'  #[Modif]
CHROME_PROFILE = r"C:\Users\VOTRE_NOM\AppData\Local\Google\Chrome\User Data\Default"  #[Modif]
UBLOCK = CHROME_PROFILE + r"\Extensions\cjpalhdlnbpafiamejdnhcphjbkeiagm\1.73.0_0"  #[Modif]
CHROMEDRIVER = r"C:\chemin\vers\chromedriver.exe"  #[Modif]
JVC_COOKIE = 'COLLER_ICI_LE_COOKIE_CONIUNCTIO'  #[Modif]

MODELE = "modele.odt"
DOSSIER_MSG, DOSSIER_IMG, DOSSIER_LIVRES = "cache_messages", "cache_images", "livres"
IMAGES_PARALLELES, ESSAIS_IMAGE, TIMEOUT_IMAGE = 6, 3, 20
MAX_PX = 136
STABILITE_HTML = 0.3


# ===================== GOOGLE SHEETS =====================
def lire_sheets():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
    jeton, creds = 'token_sheets.json', None
    if os.path.exists(jeton):
        creds = Credentials.from_authorized_user_file(jeton, scopes)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds = InstalledAppFlow.from_client_secrets_file('credentials.json', scopes).run_local_server(port=0)
        with open(jeton, 'w') as f:
            f.write(creds.to_json())
    api = build('sheets', 'v4', credentials=creds).spreadsheets()
    meta = api.get(spreadsheetId=SHEET_ID, fields='sheets(properties(title,index))').execute()
    noms = [s['properties']['title'] for s in sorted(meta.get('sheets', []), key=lambda s: s['properties']['index'])]
    if not noms:
        return []
    plages = ["'%s'!A:B" % n.replace("'", "''") for n in noms]
    res = api.values().batchGet(spreadsheetId=SHEET_ID, ranges=plages).execute()['valueRanges']
    feuilles = []
    for nom, plage in zip(noms, res):
        lignes = plage.get('values', [])
        if not lignes or len(lignes[0]) < 2 or not str(lignes[0][1]).strip():
            print("Arrêt : B1 est vide dans la feuille %r." % nom)
            break
        posts = []
        for l in lignes:
            lien = str(l[1]).strip() if len(l) > 1 else ''
            if not lien:
                break
            posts.append((str(l[0]).strip(), lien))
        feuilles.append((nom, posts))
    return feuilles


# ===================== MESSAGES =====================
def chemin_message(url):
    return os.path.join(DOSSIER_MSG, hashlib.sha1(url.encode()).hexdigest() + ".json")


def ouvrir_chrome():
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    o = Options()
    o.page_load_strategy = 'eager'
    for a in ("--user-data-dir=" + CHROME_PROFILE, "--no-first-run", "--no-default-browser-check",
              "--disable-blink-features=AutomationControlled", "--use-gl=swiftshader", "--disable-gpu",
              "--load-extension=" + UBLOCK, "--disable-notifications", "--blink-settings=imagesEnabled=false"):
        o.add_argument(a)
    o.add_experimental_option("excludeSwitches", ["enable-automation"])
    o.add_experimental_option('useAutomationExtension', False)
    d = webdriver.Chrome(service=Service(executable_path=CHROMEDRIVER), options=o)
    d.get("https://www.jeuxvideo.com")
    time.sleep(2)
    if JVC_COOKIE and not JVC_COOKIE.startswith('COLLER_'):
        d.add_cookie({'name': 'coniunctio', 'value': JVC_COOKIE, 'domain': '.www.jeuxvideo.com',
                      'path': '/', 'secure': True, 'httpOnly': True, 'sameSite': 'Lax'})
        d.refresh()
        time.sleep(2)
    return d


def attendre_html(d, selecteurs, delai_max=15):
    from selenium.webdriver.common.by import By
    limite, precedent = time.time() + delai_max, None
    while time.time() < limite:
        try:
            complet = d.execute_script('return document.readyState') != 'loading'
            els = next((e for s in selecteurs if (e := d.find_elements(By.CSS_SELECTOR, s))), None)
            actuel = els[0].get_attribute('innerHTML') if els else None
        except Exception:
            complet, actuel = False, None
        if complet and actuel and actuel == precedent:
            return actuel
        precedent = actuel
        time.sleep(STABILITE_HTML)
    return precedent


def recuperer_messages(urls, rafraichir, navigateur, suivre):
    """Lit les messages manquants ; suivre(url) lance aussitôt leurs images."""
    manquants = []
    for u in dict.fromkeys(urls):
        if rafraichir or not os.path.exists(chemin_message(u)):
            manquants.append(u)
        else:
            suivre(u)
    print("Messages : %d à récupérer" % len(manquants))
    for i, url in enumerate(manquants, 1):
        debut = time.time()
        print("[%d/%d] %s" % (i, len(manquants), url))
        try:
            if not navigateur:
                navigateur.append(ouvrir_chrome())
            d = navigateur[0]
            d.get(url)
            if "jeuxvideo.com" in url:
                sel = ['div.messageUser__msg.js-message-user-msg', 'div.messageUser__msg']
            elif "jvarchive.top" in url or "jvarchive.net" in url:
                sel = ['div.message-content.mt-3.mb-4']
            else:
                sel = ['div.txt-msg.text-enrichi-forum']
            h = attendre_html(d, sel)
            if not h:
                c = BeautifulSoup(d.page_source, 'lxml').find('div', class_=re.compile(r"User__msg|txt-msg"))
                h = str(c) if c else None
            if not h:
                print("   → message introuvable (sera retenté au prochain lancement)")
            else:
                with open(chemin_message(url), 'w', encoding='utf-8') as f:
                    json.dump({'url': url, 'base': d.current_url, 'html': h}, f, ensure_ascii=False)
                print("   %.1f s" % (time.time() - debut))
        except Exception as e:
            print("   → erreur :", e)
        suivre(url)     # même après un échec : une ancienne copie peut exister


# ===================== HTML -> PARAGRAPHES =====================
class Flux:
    """Paragraphes = [style, [éléments]] ; un "\\n" ouvre un nouveau paragraphe."""
    def __init__(self):
        self.paras, self.cour = [], []

    def fin(self, style):
        self.paras.append([style, self.cour])
        self.cour = []

    def texte(self, t, fmt, lien, style):
        t = t.replace('\r', '')
        for i, bout in enumerate(t.split('\n')):
            if i:
                self.fin(style)
            if bout:
                self.cour.append(('t', bout, fmt, lien))


def parcourir(el, flux, base, fmt=frozenset(), lien=None, dans_p=False, style="Fic Texte"):
    if isinstance(el, Comment):
        return
    if isinstance(el, NavigableString):
        flux.texte(str(el), fmt, lien, style)
        return
    nom, cl = el.name, el.get('class') or []
    if nom in ('script', 'style') or (nom == 'label' and 'barre-head' in cl):
        return
    if nom == 'span' and any(c in cl for c in ('message__spoilLabel', 'message__spoilDisplay', 'message__spoilMask')):
        return
    if nom == 'blockquote':
        citation(el, flux, base, lien)
        return
    if nom == 'br':
        if dans_p:
            flux.cour.append(('br',))
        else:
            flux.fin(style)
        return
    if nom == 'img':
        src = el.get('src')
        if src:
            try:
                w, h = int(el.get('width') or 0), int(el.get('height') or 0)
            except ValueError:
                w, h = 0, 0
            sticker = 'message__sticker' in cl or 'sticker' in src
            if not sticker and 0 < w < 40:
                boite = (w, h or w)
            elif not sticker and ((w and w == h) or '/smileys/' in src):
                boite = (18, 18)
            else:
                boite = (54, 51)
            flux.cour.append(('img', urljoin(base, src), boite, lien))
        return
    if nom == 'a' and el.get('href'):
        lien = urljoin(base, el['href'])
    s = el.get('style', '').lower().replace(' ', '')
    ajout = set()
    if nom in ('strong', 'b') or 'font-weight:bold' in s: ajout.add('g')
    if nom in ('em', 'i') or 'font-style:italic' in s: ajout.add('i')
    if nom == 'u' or 'text-decoration:underline' in s: ajout.add('s')
    if nom in ('s', 'strike', 'del') or 'text-decoration:line-through' in s: ajout.add('b')
    nouveau = nom == 'span' and 'message__spoilContent' in cl
    spoiler = nouveau or nom == 'spoiler' or (nom == 'span' and 'bloc-spoil-jv' in cl)
    if spoiler: ajout.add('x')
    fmt = fmt | ajout
    if nom == 'li':
        style = style if style == "Fic Citation" else "Fic Liste"
        flux.texte('• ', fmt, lien, style)
    if spoiler: flux.texte('(', fmt, lien, style)
    for e in el.children:
        parcourir(e, flux, base, fmt, lien, dans_p or nom in ('p', 'li'), style)
    if spoiler: flux.texte(')', fmt, lien, style)
    if nom in ('p', 'li', 'spoiler'):
        flux.fin(style)
    if nouveau:
        flux.texte(' ', frozenset(), None, style)


def citation(bloc, flux, base, lien):
    """Citations imbriquées : une unité par niveau, séparées par --------."""
    unites = []

    def collecter(n):
        cour = []

        def vider():
            if any((str(x) if isinstance(x, NavigableString) else x.get_text()).strip() for x in cour):
                unites.append(list(cour))
            cour.clear()
        for e in n.children:
            if getattr(e, 'name', None) == 'blockquote':
                vider()
                collecter(e)
            else:
                cour.append(e)
        vider()

    collecter(bloc)
    if flux.cour:
        flux.fin("Fic Texte")
    for k, noeuds in enumerate(unites):
        for n in noeuds:
            parcourir(n, flux, base, frozenset(), lien, True, "Fic Citation")
        if flux.cour:
            flux.fin("Fic Citation")
        if k < len(unites) - 1:
            flux.paras.append(["Fic Citation", [('t', '--------', frozenset(), None)]])


def paragraphes_message(msg):
    """HTML d'un message -> liste de paragraphes."""
    soup = BeautifulSoup(msg['html'], 'html.parser')
    flux = Flux()
    for e in soup.children:
        parcourir(e, flux, msg['base'])
    if flux.cour:
        flux.fin("Fic Texte")
    return flux.paras


# ===================== IMAGES =====================
def variantes(url):
    """Miniature Noelshack d'abord, puis l'adresse d'origine."""
    m = re.match(r"https?://(?:www\.)?noelshack\.com/(\d{4})-(\d+)-(\d+)-(.+)$", url)
    if m:
        url = "https://image.noelshack.com/fichiers/%s/%s/%s/%s" % m.groups()
    if "image.noelshack.com/fichiers/" in url:
        return [re.sub(r"\.\w+$", ".png", url.replace("/fichiers/", "/minis/")), url]
    return [url]


def image_en_cache(url):
    cle = os.path.join(DOSSIER_IMG, hashlib.sha1(url.encode()).hexdigest())
    for ext in (".png", ".jpg"):
        if os.path.exists(cle + ext):
            return cle + ext
    entetes = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
               'Referer': 'https://www.jeuxvideo.com/'}
    for adresse in variantes(url):
        for essai in range(ESSAIS_IMAGE):
            try:
                r = requests.get(adresse, headers=entetes, timeout=TIMEOUT_IMAGE)
                if 400 <= r.status_code < 500 and r.status_code != 429:
                    break                       # image absente : inutile d'insister
                r.raise_for_status()
                with Image.open(io.BytesIO(r.content)) as im:
                    im = im.convert("RGBA")     # GIF : première image
                im.thumbnail((MAX_PX, MAX_PX), Image.LANCZOS)
                if im.getextrema()[3][0] < 255:
                    ext, fmt = ".png", "PNG"
                else:
                    ext, fmt, im = ".jpg", "JPEG", im.convert("RGB")
                im.save(cle + ".tmp", fmt, quality=90, optimize=True)
                os.replace(cle + ".tmp", cle + ext)   # jamais de fichier à moitié écrit
                return cle + ext
            except Exception:
                time.sleep(1 + 2 * essai)
    return None


class Images:
    """Téléchargements en arrière-plan ; chaque adresse n'est demandée qu'une fois."""
    def __init__(self):
        self.ex = ThreadPoolExecutor(IMAGES_PARALLELES)
        self.taches = {}

    def suivre(self, url_message):
        """Appelé par le fil principal dès qu'un message est disponible."""
        try:
            for _, els in paragraphes_livre([("", url_message)]):
                for e in els:
                    if e[0] == 'img' and e[1] not in self.taches:
                        self.taches[e[1]] = self.ex.submit(image_en_cache, e[1])
        except Exception as e:
            print("   → images non préparées :", e)


# ===================== ODT =====================
NS = ' '.join('xmlns:%s="urn:oasis:names:tc:opendocument:xmlns:%s"' % p for p in (
    ("office", "office:1.0"), ("style", "style:1.0"), ("text", "text:1.0"), ("draw", "drawing:1.0"),
    ("fo", "xsl-fo-compatible:1.0"), ("svg", "svg-compatible:1.0"))) + ' xmlns:xlink="http://www.w3.org/1999/xlink"'

# ajoutés au modèle s'il ne les définit pas : (style parent, paragraphe, texte)
STYLES = {
    "Fic Texte": ("normal", 'fo:margin-top="0cm" fo:margin-bottom="0.2cm" fo:line-height="115%"', ''),
    "Fic Liste": ("Fic_20_Texte", 'fo:margin-left="0.5cm"', ''),
    "Fic Separateur": ("Fic_20_Texte", 'fo:text-align="center" fo:margin-bottom="0.4cm"', ''),
}
# styles du modèle utilisés tels quels
EXISTANTS = {"Fic Citation": "GrisDecale", "Fic Titre1": "Heading_20_1", "Fic Titre3": "Heading_20_3"}
NIVEAUX = {"Fic Titre1": 1, "Fic Titre3": 3}
CADRE = ('<style:style style:name="FicImage" style:family="graphic"><style:graphic-properties '
         'style:wrap="none" style:vertical-pos="top" style:vertical-rel="baseline" fo:margin-left="0cm" '
         'fo:margin-right="0cm" fo:padding="0cm" fo:border="none"/></style:style>')
FORMATS = {'g': 'fo:font-weight="bold"', 'i': 'fo:font-style="italic"',
           's': 'style:text-underline-style="solid"', 'b': 'style:text-line-through-style="solid"',
           'x': 'fo:color="#646464"'}


def nom_interne(nom):
    return EXISTANTS.get(nom, nom.replace(" ", "_20_"))


def ajouter_dans(xml, balise, ajout):
    """Ajoute à la fin de <balise> (même vide : <balise/>)."""
    if "</%s>" % balise in xml:
        i = xml.rindex("</%s>" % balise)
        return xml[:i] + ajout + xml[i:]
    xml, n = re.subn(r"<%s(\s[^>]*)?/>" % balise,
                     lambda m: "<%s%s>%s</%s>" % (balise, m[1] or "", ajout, balise), xml, count=1)
    if not n:
        raise ValueError("modèle inattendu : pas de " + balise)
    return xml


def declarer_espaces(xml):
    m = re.search(r"<office:document-\w+\b[^>]*>", xml)
    manque = "".join(" " + d for d in NS.split(" ") if d.split("=")[0] + "=" not in m[0])
    return xml.replace(m[0], m[0][:-1] + manque + ">", 1)


def xml_texte(t):
    t = re.sub(r"[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", "", t)
    t = escape(t.replace("\u000b", " "))
    t = re.sub(r"  +", lambda m: ' <text:s text:c="%d"/>' % (len(m[0]) - 1), t)
    if t.startswith(" "):
        t = "<text:s/>" + t[1:]
    return t.replace("\t", "<text:tab/>")


def remplacer_contenu(contenu, titre, corps):
    """Remplace tout ce qui suit le premier grand titre en page "numéro"."""
    numerotes = {m[1] for m in re.finditer(r'<style:style\b([^>]*)>', contenu)
                 if re.search(r'style:master-page-name="num[^"]*"', m[1])
                 for m in [re.search(r'style:name="([^"]+)"', m[1])] if m}
    fin = contenu.rindex("</office:text>")
    for h in re.finditer(r'<text:h [^>]*text:style-name="([^"]+)"[^>]*>', contenu):
        if h[1] in numerotes:
            entete = ('<text:h text:style-name="%s" text:outline-level="1" text:is-list-header="true">%s'
                      '<text:line-break/>par xxx</text:h>' % (h[1], xml_texte(titre)))
            return contenu[:h.start()] + entete + corps + contenu[fin:]
    raise ValueError("modèle : grand titre de début de numérotation introuvable")


def construire_odt(sortie, paras, images, titre):
    if not os.path.exists(MODELE):
        raise FileNotFoundError("placez le fichier vierge sous le nom " + MODELE)
    autos, pictures, num = {}, {}, [0]

    def element(e):
        if e[0] == 'br':
            return "<text:line-break/>"
        if e[0] == 't':
            _, t, fmt, lien = e
            x = xml_texte(t)
            if fmt:
                nom = "FicT_" + "".join(sorted(fmt))
                autos[nom] = " ".join(FORMATS[f] for f in sorted(fmt))
                x = '<text:span text:style-name="%s">%s</text:span>' % (nom, x)
        else:
            _, url, (bw, bh), lien = e
            fichier = images.get(url)
            if not fichier:
                return xml_texte(url + " ")     # reprise possible avec corriger_images_odt.py
            interne = "Pictures/" + os.path.basename(fichier)
            pictures[interne] = fichier
            with Image.open(fichier) as im:
                w, h = im.size
            k = min(bw / w, bh / h)
            num[0] += 1
            x = ('<draw:frame draw:style-name="FicImage" draw:name="FicImg%d" text:anchor-type="as-char" '
                 'svg:width="%.2fpt" svg:height="%.2fpt"><draw:image xlink:href="%s" xlink:type="simple" '
                 'xlink:show="embed" xlink:actuate="onLoad"/></draw:frame>' % (num[0], w * k, h * k, interne))
            if lien:
                return '<draw:a xlink:type="simple" xlink:href=%s>%s</draw:a>' % (quoteattr(lien), x)
            return x
        if lien and lien.startswith(("http://", "https://")):
            x = '<text:a xlink:type="simple" xlink:href=%s>%s</text:a>' % (quoteattr(lien), x)
        return x

    def paragraphe(style, els):
        x = "".join(map(element, els))
        if style in NIVEAUX:
            return '<text:h text:style-name="%s" text:outline-level="%d">%s</text:h>' % (nom_interne(style), NIVEAUX[style], x)
        return '<text:p text:style-name="%s">%s</text:p>' % (nom_interne(style), x)

    corps = "".join(paragraphe(*p) for p in paras)
    with zipfile.ZipFile(MODELE) as zin:
        contenu = declarer_espaces(zin.read("content.xml").decode("utf-8"))
        styles = declarer_espaces(zin.read("styles.xml").decode("utf-8"))
        manifeste = zin.read("META-INF/manifest.xml").decode("utf-8")
        absents = [n for n in EXISTANTS.values() if 'style:name="%s"' % n not in styles]
        if absents:
            raise ValueError("styles absents du modèle : " + ", ".join(absents))
        manquants = "".join(
            '<style:style style:name="%s" style:display-name="%s" style:family="paragraph" style:parent-style-name="%s">'
            '<style:paragraph-properties %s/><style:text-properties %s/></style:style>'
            % (nom_interne(n), n, parent, p, t)
            for n, (parent, p, t) in STYLES.items() if 'style:name="%s"' % nom_interne(n) not in styles)
        if manquants:
            styles = ajouter_dans(styles, "office:styles", manquants)
        automatiques = CADRE + "".join(
            '<style:style style:name="%s" style:family="text"><style:text-properties %s/></style:style>' % a
            for a in autos.items())
        if "office:automatic-styles" not in contenu:
            contenu = contenu.replace("<office:body", "<office:automatic-styles/><office:body", 1)
        contenu = ajouter_dans(contenu, "office:automatic-styles", automatiques)
        contenu = remplacer_contenu(contenu, titre, corps)
        manifeste = ajouter_dans(manifeste, "manifest:manifest", "".join(
            '<manifest:file-entry manifest:full-path="%s" manifest:media-type="image/%s"/>'
            % (p, "png" if p.endswith(".png") else "jpeg") for p in pictures))
        nouveaux = {"content.xml": contenu, "styles.xml": styles, "META-INF/manifest.xml": manifeste}
        with zipfile.ZipFile(sortie + ".tmp", "w", zipfile.ZIP_DEFLATED) as zout:
            zout.writestr("mimetype", "application/vnd.oasis.opendocument.text", compress_type=zipfile.ZIP_STORED)
            for item in zin.infolist():
                if item.filename != "mimetype":
                    zout.writestr(item.filename, nouveaux.get(item.filename) or zin.read(item.filename))
            for interne, fichier in pictures.items():
                zout.write(fichier, interne, compress_type=zipfile.ZIP_STORED)
    os.replace(sortie + ".tmp", sortie)


# ===================== ASSEMBLAGE =====================
def simple(style, texte=""):
    return [style, [('t', texte, frozenset(), None)] if texte else []]


def paragraphes_livre(posts):
    paras = []
    for titre, url in posts:
        paras.append(simple("Fic Texte"))
        if titre:
            paras.append(simple("Fic Separateur", "==============="))
        if titre and titre != "-":
            arc, chapitre = "", titre
            if titre.startswith("#"):
                arc, _, chapitre = titre.lstrip("# ").partition("|")
            if arc.strip():
                paras.append(simple("Fic Titre1", arc.strip()))
            if chapitre.strip():
                paras.append(simple("Fic Titre3", chapitre.strip().rstrip(" :") + " :"))
        if os.path.exists(chemin_message(url)):
            with open(chemin_message(url), encoding='utf-8') as f:
                paras += paragraphes_message(json.load(f))
        else:
            paras.append(simple("Fic Texte", "Message 410 ou lien noelshack."))
            paras.append(["Fic Texte", [('t', url, frozenset(), url)]])
    return paras


def nom_libre(nom):
    base = re.sub(r'[<>:"/\\|?*]', "_", nom).strip(" .") or "livre"
    chemin, n = os.path.join(DOSSIER_LIVRES, base + ".odt"), 2
    while os.path.exists(chemin):
        chemin, n = os.path.join(DOSSIER_LIVRES, "%s (%d).odt" % (base, n)), n + 1
    return chemin


def assembler(nom, posts, taches):
    """Attend les images de la feuille puis écrit son livre."""
    try:
        paras = paragraphes_livre(posts)
        urls = dict.fromkeys(e[1] for _, els in paras for e in els if e[0] == 'img')
        images = {u: taches[u].result() if u in taches else image_en_cache(u) for u in urls}
        sortie = nom_libre(nom)
        construire_odt(sortie, paras, images, nom)
        print("\nLivre créé : %s (%d images, %d en échec laissées en lien)"
              % (sortie, len(images), sum(f is None for f in images.values())))
    except Exception as e:
        print("\nERREUR sur la feuille %r : %s" % (nom, e))


def main():
    if not os.path.exists(MODELE):
        sys.exit("Placez le fichier vierge à côté du script sous le nom " + MODELE)
    for d in (DOSSIER_MSG, DOSSIER_IMG, DOSSIER_LIVRES):
        os.makedirs(d, exist_ok=True)
    debut = time.time()
    feuilles = lire_sheets()
    images, navigateur = Images(), []
    with ThreadPoolExecutor(1) as assemblage:     # un livre à la fois, en arrière-plan
        try:
            for nom, posts in feuilles:
                print("\n=== %s : %d messages ===" % (nom, len(posts)))
                recuperer_messages([u for _, u in posts], "--rafraichir" in sys.argv, navigateur, images.suivre)
                assemblage.submit(assembler, nom, posts, dict(images.taches))
        finally:
            if navigateur:
                navigateur[0].quit()
            print("\nMessages terminés, fin des images et des livres...")
    images.ex.shutdown()
    print("Durée totale : %d s" % (time.time() - debut))


if __name__ == "__main__":
    main()

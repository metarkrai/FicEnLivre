#!/usr/bin/env python3
"""
odt_vers_site.py : génère le site de lecture dans docs/ (GitHub Pages).

    python scripts/odt_vers_site.py              convertit tous les .odt de odt/
    python scripts/odt_vers_site.py livre.odt    convertit un seul livre

Chaque nouveau livre ajoute une ligne à fiches/catalogue.csv (séparateur ";",
à ouvrir avec LibreOffice) : surnom, titre, auteur, genres (séparés par des
virgules), synopsis, couverture, pdf. Couvertures dans fiches/, polices
facultatives (.ttf, .otf, .woff2) dans fiches/polices/. Style personnel :
docs/assets/perso.css. Dépendance : pip install pillow
"""
import collections, csv, hashlib, html, io, json, posixpath, re, shutil, sys, unicodedata, zipfile
from urllib.parse import urlparse, parse_qs
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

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

def image(z, cadre, base):
    img = cadre.find(".//" + q("draw", "image"))
    if img is None:
        return ""
    chemin = posixpath.normpath(img.get(HREF, ""))
    try:
        data = z.read(chemin)
        nom = hashlib.sha1(data).hexdigest()[:16] + ".webp"
        nom = nom[:2] + "/" + nom
        dest = SITE / "img" / nom
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(io.BytesIO(data)) as im:
                im = im.convert("RGBA" if im.mode in ("P", "RGBA", "LA") else "RGB")
                im.thumbnail((MAX_PX, MAX_PX))
                im.save(dest, "WEBP", quality=QUALITE)
        with Image.open(dest) as im:
            dim = ' width="%d" height="%d"' % im.size
    except Exception as e:
        print("  image ignorée :", chemin, e)
        return ""
    # taille d'affichage reprise du document
    m = re.match(r"([\d.]+)(cm|mm|in|pt)", cadre.get(q("svg", "width"), ""))
    # en "em" : le rapport image / texte reste celui du document
    style = ' style="width:%.3fem"' % (float(m.group(1)) * EN_PT[m.group(2)] / base) if m else ""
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
    h = (u.hostname or "").removeprefix("www.").removeprefix("m.").removeprefix("music.")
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

def lien(url, texte):
    """url et texte sont déjà échappés pour le HTML."""
    a = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, texte)
    y = youtube(html.unescape(url))
    if y:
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

def chapitres(z):
    contenu = ET.fromstring(z.read("content.xml"))
    racines = [ET.fromstring(z.read("styles.xml")), contenu]
    styles = lire_styles(racines)
    police, base = police_dominante(racines, contenu.find(q("office", "body")))
    ps = list(blocs(contenu.find(q("office", "body"))))
    debut = debut_numerote(racines, ps)
    extra = {"couverture": None, "avatar": ""}
    res = [{"titre": "Avant-propos" if debut is not None else "Début", "niveau": 3, "html": []}]
    apres_sep = False
    for i, p in enumerate(ps):
        avant = debut is not None and i < debut
        if avant:       # une image pleine page est la couverture
            for cadre in p.iter(q("draw", "frame")):
                m = re.match(r"([\d.]+)cm", cadre.get(q("svg", "width"), ""))
                img = cadre.find(q("draw", "image"))
                if m and float(m[1]) > 15 and img is not None:
                    extra["couverture"] = extra["couverture"] or posixpath.normpath(img.get(HREF))
                    cadre.clear()
        brut = " ".join("".join(p.itertext()).split())
        if i == debut:
            res.append({"titre": "", "niveau": 0, "html": []})    # page de titre
            continue
        if avant and brut.lower() == "introduction":
            continue
        h = liens_bruts(rendre(z, styles, p, base))
        cl = classes(styles, p.get(q("text", "style-name")))
        if "saut-avant" in cl:
            res[-1]["html"].append(SAUT)
        if SEP.match(brut):
            apres_sep = True
            res[-1]["html"].append("<hr>")
            continue
        titre, niveau = None, 3
        if p.tag == q("text", "h") and brut:
            titre, niveau = propre(brut), int(p.get(q("text", "outline-level"), "1"))
        elif apres_sep and brut.endswith(":") and len(brut) <= 150:
            titre = propre(brut)
        if brut or "<img" in h:
            apres_sep = False
        if titre:
            res.append({"titre": titre, "niveau": niveau, "html": []})
            continue
        c = " ".join(sorted(cl - {"saut-avant", "saut-apres"}))
        res[-1]["html"].append('<p%s>%s</p>' % (' class="%s"' % c if c else "", h or "<br>"))
        if "saut-apres" in cl:
            res[-1]["html"].append(SAUT)
    final, arc = [], ""
    for c in res:   # arcs, annexes ; pas d'espace inutile au début ou à la fin
        while c["html"] and vide(c["html"][0]): c["html"].pop(0)
        while c["html"] and vide(c["html"][-1]): c["html"].pop()
        plein = bool(re.search(r"<img|>[^<]*\w", "".join(c["html"])))
        if c["niveau"] == 0:
            m = re.search(r"<img[^>]*>", "".join(c["html"]))
            extra["avatar"] = m[0] if m else ""
            continue
        if c["niveau"] == 1:
            arc = "" if plein and SEULS.match(c["titre"]) else c["titre"]
        if ANNEXE.match(c["titre"]):
            arc = "Annexes"
        if plein:
            c["arc"] = arc
            final.append(c)
    return final, police, extra

def page(titre, corps, racine, attrs="", scripts=()):
    js = "".join(f'<script src="{racine}assets/{n}"></script>' for n in scripts)
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex">'
            f'<title>{html.escape(titre)}</title><link rel="stylesheet" href="{racine}assets/style.css">'
            f'<link rel="stylesheet" href="{racine}assets/perso.css">'
            f'</head><body {attrs}>{corps}{js}</body></html>')

CSS = """body{max-width:46rem;margin:auto;padding:1rem;font:1.05rem/1.6 Arial,Helvetica,sans-serif;overflow-wrap:break-word}
img{max-width:100%;height:auto;vertical-align:middle}p{margin:.4em 0}
.g{font-weight:bold}.i{font-style:italic}.s{text-decoration:underline}.b{text-decoration:line-through}
.centre{text-align:center}.cit{background:#8883;border-left:2px solid;padding:0 .8em;margin:0 0 .2em 1em}
.arc{opacity:.7;margin:0;font-size:.9em}ul{padding-left:1.2em}
nav{display:flex;justify-content:space-between;gap:1rem;margin:1.5rem 0}
progress{width:100%}li{margin:.4em 0}li.lu a{opacity:.55}
.filtres{display:flex;flex-wrap:wrap;gap:.5rem}input,select{font:inherit;padding:.3rem}
#liste{display:grid;grid-template-columns:repeat(auto-fill,minmax(9rem,1fr));gap:1rem;margin-top:1rem}
#liste a{text-decoration:none;color:inherit}#liste img,.couv{width:100%;aspect-ratio:2/3;object-fit:cover}
.couv{max-width:14rem;display:block}.tag{display:inline-block;background:#8883;border-radius:1em;padding:0 .7em;margin:.15em;font-size:.85em}
.saut{height:4rem}.musique{display:inline-block;max-width:100%}.musique button{font:inherit;padding:.3em .8em}
.musique iframe{display:block;width:20rem;max-width:100%;height:200px;border:0;margin:.5em 0}
.outils{position:sticky;top:0;display:flex;gap:.5rem;justify-content:flex-end;padding:.4rem 0;background:Canvas;z-index:1}
.outils button{font:14px sans-serif;padding:.4em .8em}
[hidden]{display:none!important}
:root{color-scheme:light dark}
"""

LECTURE = """const d=document.body.dataset,k='fic:'+d.fic;
function lire(c,def){try{return JSON.parse(localStorage.getItem(c))??def}catch(x){return def}}
function noter(c,v){try{localStorage.setItem(c,JSON.stringify(v))}catch(x){}}
function etat(){return {lus:[],pos:{},marques:[],...lire(k,{})}}
let taille=lire('taille',100);
function regler(p){taille=Math.min(180,Math.max(70,taille+p));document.body.style.fontSize=(1.05*taille/100)+'rem';noter('taille',taille)}
if(d.chap){const n=+d.chap,ps=[...document.querySelectorAll('main>p')];
 const barre=document.createElement('div');barre.className='outils';
 const bouton=(t,f)=>{const b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=()=>f(b);barre.append(b)};
 // premier paragraphe visible sous la barre, et part déjà lue de ce paragraphe
 const ici=()=>{const h=barre.offsetHeight,i=Math.max(0,ps.findIndex(p=>p.getBoundingClientRect().bottom>h+1));
  const r=ps[i]?.getBoundingClientRect();return {i,f:r&&r.height?Math.max(0,(h-r.top)/r.height):0,t:(ps[i]?.textContent||'').trim().slice(0,80)}};
 const aller=q=>{let p=ps[q.i];if(q.t&&!p?.textContent.trim().startsWith(q.t))p=ps.find(x=>x.textContent.trim().startsWith(q.t))||p;
  if(p){const r=p.getBoundingClientRect();scrollTo(0,scrollY+r.top+q.f*r.height-barre.offsetHeight)}};
 const garder=()=>{const e=etat();e.dernier=n;e.pos[n]=ici();noter(k,e)};
 const changer=p=>{const q=ici();regler(p);aller(q);garder()};
 bouton('A−',()=>changer(-10));bouton('A+',()=>changer(10));
 bouton('🔖 Marquer ici',b=>{const e=etat();e.marques=[{c:n,...ici(),titre:document.querySelector('h2').textContent,d:Date.now()},...e.marques].slice(0,60);
  noter(k,e);b.textContent='🔖 Ajouté';setTimeout(()=>b.textContent='🔖 Marquer ici',1500)});
 document.body.prepend(barre);regler(0);
 const e=etat();e.dernier=n;if(!e.lus.includes(n))e.lus.push(n);noter(k,e);
 let pret=false,m;history.scrollRestoration='manual';
 addEventListener('load',()=>{const h=location.hash;let q=null;
  if(h==='#reprise')q=e.pos[n];else if(h.startsWith('#m'))q=e.marques.find(x=>x.d===+h.slice(2));
  else if(performance.getEntriesByType('navigation')[0]?.type!=='navigate')q=e.pos[n];
  if(q)aller(q);setTimeout(()=>pret=true,100)});
 addEventListener('scroll',()=>{if(!pret)return;clearTimeout(m);m=setTimeout(garder,250)},{passive:true});
 addEventListener('pagehide',()=>{if(pret)garder()});
}else{regler(0);const e=etat(),b=document.querySelector('progress');b.value=e.lus.filter(n=>n<=b.max).length;
 e.lus.forEach(n=>document.getElementById('c'+n)?.classList.add('lu'));
 if(e.dernier&&e.dernier<=b.max){const a=document.getElementById('reprendre');a.href=e.dernier+'.html#reprise';a.hidden=false}
 const zone=document.getElementById('marques');
 function lister(){const l=etat().marques;zone.replaceChildren();if(!l.length)return;
  const t=document.createElement('h3');t.textContent='Marque-pages';const u=document.createElement('ul');
  l.forEach(q=>{const li=document.createElement('li'),a=document.createElement('a'),x=document.createElement('button');
   a.href=q.c+'.html#m'+q.d;a.textContent=q.titre+(q.t?' : « '+q.t+'… »':'');x.type='button';x.textContent='✕';x.title='Supprimer';
   x.onclick=()=>{const s=etat();s.marques=s.marques.filter(y=>y.d!==q.d);noter(k,s);lister()};li.append(a,' ',x);u.append(li)});
  zone.append(t,u)}
 lister();addEventListener('pageshow',v=>{if(v.persisted)location.reload()})}
"""

LECTURE += """
document.querySelectorAll('.musique button').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('.musique iframe').forEach(f=>{f.previousElementSibling.hidden=false;f.remove()});
 const f=document.createElement('iframe');
 f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1&start='+b.dataset.t;
 f.allow='autoplay; encrypted-media';f.referrerPolicy='strict-origin-when-cross-origin';f.title='Lecteur YouTube';
 b.after(f);b.hidden=true});
"""

ACCUEIL = """const $=i=>document.getElementById(i);
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function options(s,v){[...new Set(v)].sort((a,b)=>a.localeCompare(b,'fr')).forEach(x=>s.add(new Option(x,x)))}
options($('auteur'),CATALOGUE.map(f=>f.auteur));options($('genre'),CATALOGUE.flatMap(f=>f.genres));
function afficher(){const t=$('q').value.toLowerCase(),a=$('auteur').value,g=$('genre').value,tri=$('tri').value;
 $('liste').replaceChildren(...CATALOGUE.filter(f=>(!a||f.auteur===a)&&(!g||f.genres.includes(g))&&(f.titre+' '+f.surnom+' '+f.auteur).toLowerCase().includes(t))
 .sort((x,y)=>x[tri].localeCompare(y[tri],'fr')||x.titre.localeCompare(y.titre,'fr'))
 .map(f=>{const l=el('a');l.href='fictions/'+f.slug+'/index.html';
  if(f.couverture){const i=el('img');i.src=f.couverture;i.alt='';i.loading='lazy';l.append(i)}
  l.append(el('div',f.surnom||f.titre,'g'),el('div',f.auteur));f.genres.forEach(x=>l.append(el('span',x,'tag')));return l}))}
['q','auteur','genre','tri'].forEach(i=>$(i).addEventListener('input',afficher));afficher();
"""

COLONNES = ["fichier", "titre", "surnom", "auteur", "genres", "synopsis", "couverture", "pdf"]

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
    neufs = {f.stem.removesuffix("_images"): f for f in fichiers}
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
        im.thumbnail((500, 750))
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

def convertir(odt, catalogue):
    nom = odt.stem.removesuffix("_images")
    s = slug(nom)
    print("Conversion :", odt.name)
    fiche = dict(catalogue[nom])
    titre = fiche["titre"] or nom
    fiche["genres"] = lire_genres(fiche["genres"])
    with zipfile.ZipFile(odt) as z:
        chs, police, extra = chapitres(z)
        couv = couverture(fiche, s)
        if not couv and extra["couverture"]:      # couverture reprise du livre
            try:
                couv = enregistrer_couverture(io.BytesIO(z.read(extra["couverture"])), s)
            except Exception as e:
                print("  couverture du livre ignorée :", e)
    police_css = re.sub(r"[^\w -]", "", re.split(r"[;,]", police)[0]).strip()
    print("  police :", police_css)
    style_police = "<style>body{font-family:'%s',Arial,Helvetica,sans-serif}</style>" % police_css
    d = SITE / "fictions" / s
    d.mkdir(parents=True, exist_ok=True)
    for vieux in d.glob("*.html"):
        vieux.unlink()
    for n, c in enumerate(chs, 1):
        prec = f'<a href="{n-1}.html">← Précédent</a>' if n > 1 else "<span></span>"
        suiv = f'<a href="{n+1}.html">Suivant →</a>' if n < len(chs) else "<span></span>"
        nav = f'<nav>{prec}<a href="index.html">Sommaire</a>{suiv}</nav>'
        sur = f'<p class="arc">{html.escape(c["arc"])}</p>' if c["arc"] and c["arc"] != c["titre"] else ""
        corps = style_police + nav + sur + f'<h2>{html.escape(c["titre"])}</h2><main>' + "\n".join(c["html"]) + "</main>" + nav
        (d / f"{n}.html").write_text(page(c["titre"], corps, "../../", f'data-fic="{s}" data-chap="{n}"', ["lecture.js"]), encoding="utf-8")
    liste, arc = "", None
    for n, c in enumerate(chs, 1):
        if c["arc"] != arc:
            liste += "</ul>" if arc is not None else ""
            arc = c["arc"]
            liste += (f'<h3>{html.escape(arc)}</h3>' if arc else "") + "<ul>"
        liste += f'<li id="c{n}"><a href="{n}.html">{html.escape(c["titre"])}</a></li>'
    liste += "</ul>" if chs else ""
    img = f'<img class="couv" src="../../{couv}" alt="Couverture">' if couv else ""
    tags = "".join(f'<span class="tag">{html.escape(g)}</span>' for g in fiche["genres"])
    synopsis = "".join(f"<p>{html.escape(l)}</p>" for l in fiche["synopsis"].splitlines() if l.strip())
    pdf = f'<p><a href="{html.escape(fiche["pdf"])}">Télécharger le PDF</a></p>' if fiche["pdf"].startswith("https://") else ""
    corps = (f'<p><a href="../../index.html">← Accueil</a></p>{img}<h1>{html.escape(titre)}</h1>'
             f'<p><i>{html.escape(fiche["surnom"])}</i></p><p>par {html.escape(fiche["auteur"])}</p><p class="avatar">{extra["avatar"]}</p><p>{tags}</p>{synopsis}{pdf}'
             f'<progress max="{len(chs)}" value="0"></progress><p><a id="reprendre" hidden>Reprendre la lecture</a></p><div id="marques"></div>{liste}')
    (d / "index.html").write_text(page(titre, corps, "../../", f'data-fic="{s}"', ["lecture.js"]), encoding="utf-8")
    meta = {"slug": s, "titre": titre, "surnom": fiche["surnom"], "auteur": fiche["auteur"], "genres": fiche["genres"], "couverture": couv}
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    print(f"  {len(chs)} chapitre(s)")

def nettoyer_images():
    """Supprime les images qui ne sont plus utilisées par aucun chapitre."""
    utilisees = set()
    for p in SITE.glob("fictions/*/*.html"):
        utilisees.update(re.findall(r'src="../../img/(../[0-9a-f]+\.webp)"', p.read_text(encoding="utf-8")))
    for f in SITE.glob("img/*/*.webp"):
        if f.parent.name + "/" + f.name not in utilisees:
            f.unlink()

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

def main():
    for d in (SITE / "assets", SITE / "img", SITE / "couvertures", SITE / "fictions", FICHES / "polices", ODT):
        d.mkdir(parents=True, exist_ok=True)
    fichiers = [Path(a) for a in sys.argv[1:]] or sorted(ODT.rglob("*.odt"))
    if not fichiers:
        print("Aucun .odt dans", ODT, ": seul l'accueil est régénéré.")
    for nom, texte in (("assets/style.css", CSS + polices()), ("assets/perso.css", "/* vos retouches */\n"), ("assets/lecture.js", LECTURE), ("assets/accueil.js", ACCUEIL), (".nojekyll", "")):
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
    livres = [json.loads(m.read_text(encoding="utf-8")) for m in SITE.glob("fictions/*/meta.json")]
    (SITE / "assets/catalogue.js").write_text("const CATALOGUE=" + json.dumps(livres, ensure_ascii=False) + ";", encoding="utf-8")
    corps = ('<h1>Bibliothèque</h1><div class="filtres"><input id="q" type="search" placeholder="Rechercher">'
             '<select id="auteur"><option value="">Tous les auteurs</option></select>'
             '<select id="genre"><option value="">Tous les genres</option></select>'
             '<select id="tri"><option value="titre">Tri par titre</option><option value="auteur">Tri par auteur</option></select></div>'
             '<div id="liste"></div>')
    (SITE / "index.html").write_text(page("Bibliothèque", corps, "", scripts=["catalogue.js", "accueil.js"]), encoding="utf-8")
    poids = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    print(f"Poids du site : {poids/1048576:.1f} Mo (limite GitHub Pages : 1 Go)")

if __name__ == "__main__":
    main()
    if sys.platform == "win32":
        input("Entrée pour fermer...")

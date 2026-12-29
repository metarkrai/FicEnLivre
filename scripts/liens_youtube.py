#!/usr/bin/env python3
"""
liens_youtube.py : liste les liens YouTube des fictions, sans doublon, et les teste.

    python liens_youtube.py                    liste les liens des .odt (dossier courant ou odt/)
    python liens_youtube.py livre.odt dossier  fichiers ou dossiers précis (.odt, .html, .txt)
    python liens_youtube.py --tester           liste puis vérifie chaque vidéo en ligne
    python liens_youtube.py liens_youtube.txt --tester     vérifie une liste déjà faite

Résultats : liens_youtube.txt et, avec --tester, youtube_etat.txt (problèmes en tête).
Aucune installation, pas de navigateur. Python 3.8 ou plus.
"""
import concurrent.futures, html, json, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

URL = re.compile(r"""(?:https?://)?(?:[\w-]+\.)*youtu(?:\.be|be(?:-nocookie)?\.com)/[^\s"'<>]*""", re.I)
IDENT = re.compile(r"(?:youtu\.be/|[?&]v=|/(?:shorts|embed|live|v)/)([\w-]{11})")
HREF = "{http://www.w3.org/1999/xlink}href"
TEXTE = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"

def textes(f):
    """Morceaux de texte d'un fichier où chercher des adresses."""
    if f.suffix.lower() != ".odt":
        yield html.unescape(f.read_text(encoding="utf-8", errors="replace"))
        return
    with zipfile.ZipFile(f) as z:
        racine = ET.fromstring(z.read("content.xml"))
    for e in racine.iter():
        if e.get(HREF):
            yield e.get(HREF)
        if e.tag in (TEXTE + "p", TEXTE + "h"):    # adresse parfois coupée entre plusieurs styles
            yield "".join(e.itertext())

def fichiers(args):
    if not args:
        args = ["odt"] if Path("odt").is_dir() else ["."]
    for a in map(Path, args):
        if a.is_dir():
            yield from sorted(a.rglob("*.odt"))
        elif a.exists():
            yield a
        else:
            print("Introuvable :", a)

def lister(args):
    videos, autres = {}, {}
    for f in fichiers(args):
        try:
            for t in textes(f):
                for url in URL.findall(t):
                    url = url.rstrip(".,;:!?)]")
                    m = IDENT.search(url)
                    cible, cle = (videos, m[1]) if m else (autres, url)
                    cible.setdefault(cle, set()).add(f.name)
        except Exception as e:
            print("Illisible :", f, e)
    return videos, autres

def lire(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 FicEnLivre"}), timeout=15) as r:
        return r.read(2000000).decode("utf-8", "replace")

def titre_archive(i):
    """Titre d'une vidéo disparue d'après la Wayback Machine (pas toujours disponible)."""
    try:
        r = json.loads(lire("https://archive.org/wayback/available?url=" + quote("youtube.com/watch?v=" + i, safe="")))
        p = lire(r["archived_snapshots"]["closest"]["url"].replace("http://", "https://", 1))
        m = (re.search(r'<meta (?:property|name)="(?:og:)?title" content="([^"]+)"', p)
             or re.search(r"<title>\s*(.+?) - YouTube\s*</title>", p, re.S))
        t = " ".join(html.unescape(m[1]).split()) if m else ""
        return "" if t.lower() == "youtube" else t
    except Exception:
        return ""

def tester(i):
    try:
        r = json.loads(lire("https://www.youtube.com/oembed?format=json&url=" + quote("https://www.youtube.com/watch?v=" + i, safe="")))
        return i, "OK", r.get("title", "")
    except HTTPError as e:
        if e.code in (400, 404):
            return i, "SUPPRIMEE", titre_archive(i)
        if e.code in (401, 403):
            return i, "RESTREINTE", titre_archive(i)    # privée, ou lecture hors YouTube refusée
        return i, "NON VERIFIEE", "erreur %s" % e.code
    except Exception as e:
        return i, "NON VERIFIEE", str(e)

def lien(i):
    return "https://www.youtube.com/watch?v=" + i

def main():
    args = [a for a in sys.argv[1:] if a != "--tester"]
    videos, autres = lister(args)
    # une liste relue ne doit pas être écrasée par elle-même
    if not any(Path(a).name == "liens_youtube.txt" for a in args):
        lignes = ["%s\t%s" % (lien(i), ", ".join(sorted(v))) for i, v in videos.items()]
        if autres:
            lignes += ["", "# Autres liens YouTube (chaîne, liste de lecture...)"]
            lignes += ["# %s\t%s" % (u, ", ".join(sorted(v))) for u, v in autres.items()]
        Path("liens_youtube.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8-sig")
        print(len(videos), "vidéo(s) différente(s) dans liens_youtube.txt")
    if "--tester" not in sys.argv:
        return
    res = []
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        for n, r in enumerate(ex.map(tester, videos), 1):
            res.append(r)
            print("%d/%d %s %s" % (n, len(videos), r[1], r[0]))
    ordre = ["SUPPRIMEE", "RESTREINTE", "NON VERIFIEE", "OK"]
    res.sort(key=lambda r: ordre.index(r[1]))
    bilan = ", ".join("%s : %d" % (e, sum(r[1] == e for r in res)) for e in ordre)
    lignes = [bilan, ""] + ["%s\t%s\t%s\t%s" % (e, lien(i), t or "(titre introuvable)", ", ".join(sorted(videos[i]))) for i, e, t in res]
    Path("youtube_etat.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8-sig")
    print(bilan, "-> youtube_etat.txt")

if __name__ == "__main__":
    main()
    if sys.platform == "win32":
        input("Entrée pour fermer...")

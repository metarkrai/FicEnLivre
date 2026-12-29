#!/usr/bin/env python3
"""
retoucher_bl0op.py : remet en forme les tomes « Célestin à la Soul Society » (Fic Bl0op - Tome 1 à 5) déjà
convertis dans docs/fictions/, SANS repasser par les ODT.

  python scripts/retoucher_bl0op.py            (depuis la racine du dépôt)

Ce que fait le script, tome par tome (les tomes ont une mise en page à la main : pas de styles de titre) :
  - retire la page de garde (titre, « Par », illustration, épigraphe, sommaire manuel) : la fiction n'a pas d'avant-propos ;
  - tomes 1 et 2 : découpe la page unique en chapitres (chaque chapitre commence par un saut de page, puis le numéro
    et le titre en lignes centrées) ;
  - tomes 3 à 5 : le numéro (et le titre quand il est dans le texte) est regroupé en « Chapitre N : Titre » ou
    « XVIII : Titre » (bonus) ; les lignes de titre déjà reprises en tête de page sont retirées du texte ;
  - recrée les pages, la fiche et meta.json avec odt_vers_site.ecrire_pages (même gabarit que le reste du site).
Le texte des chapitres n'est pas modifié. Relancer sans danger : un tome déjà retouché est laissé tel quel.
"""
import html, json, re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import odt_vers_site as S

TOMES = ["fic-bl0op-tome-%d" % i for i in range(1, 6)]
SEP = '<div class="saut"></div>'
ROMAIN = re.compile(r"^(?:BONUS\s+)?([IVXLC]+)$", re.I)
VIDES = re.compile(r'^(?:<p(?: class="[^"]*")?><br></p>\s*)+')
TITRE_P = re.compile(r'^<p class="centre(?: g)?">(.*?)</p>\s*', re.S)
SPAN_G = re.compile(r'</?span(?: class="g")?>|<br>')


def texte(h):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", h)).split())


def lire(slug):
    d = S.SITE / "fictions" / slug
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    chs = []
    for e in meta["fiche"]["sommaire"]:
        h = (d / f"{e['n']}.html").read_text(encoding="utf-8")
        main = re.search(r"<main>(.*)</main>", h, re.S).group(1)
        chs.append({"titre": e["titre"], "niveau": 3, "html": [main], "groupes": [list(g) for g in e["g"]],
                    "images": [e["img"]] if e["img"] else []})
    return meta, chs


def etiquette(num, titre):
    """« 56 » + « Tu » -> « Chapitre 56 : Tu » ; « BONUS XVIII » + « Point final » -> « Bonus XVIII : Point final »."""
    titre = re.sub(r"(?<=\S)\s{2,}(?=\S)", " ", titre.replace("\xa0", " ")).strip()
    n = num.strip()
    if n.isdigit():
        pre = "Chapitre " + n
    else:
        pre = ROMAIN.match(n).group(1).upper()      # « Bonus » n'est pas répété dans le titre (trop long dans le sommaire)
    return pre + (" : " + titre if titre else "")


def titre_en_tete(main):
    """(libellé, texte restant) si le texte commence par une ou deux lignes centrées en gras (numéro, titre)."""
    m = TITRE_P.match(main)
    if m and not re.search(r"<(?!img)", SPAN_G.sub("", m.group(1))) and 0 < len(texte(m.group(1))) < 140:
        return m.group(1), main[m.end():]
    return None, main


def lignes_sommaire(blocs):
    """{numéro : titre} d'après le sommaire écrit à la main dans le livre (« 23 – Einmal ist keinmal 323 », « I – Titre 96 »)."""
    res = {}
    for bloc in blocs:
        if "SOMMAIRE" not in texte(bloc)[:20].upper():
            continue
        for x in re.findall(r"<p[^>]*>(.*?)</p>", bloc, re.S):
            m = re.match(r"^(\d+|[IVXLC]+)\s+[–-]\s+(.*?)\s+\d+$", texte(x))
            if m:
                res[m[1].upper()] = m[2]
    return res


def decouper_page_unique(main):
    """Tomes 1 et 2 : sauts de page -> chapitres. Les blocs sans numéro (garde) sont ignorés ; le dictionnaire,
    les références et les explications de votes finales gardent leur titre. Le titre est celui du sommaire du livre ;
    si le texte en porte un plus long, cette ligne reste en tête du chapitre."""
    blocs = main.split(SEP)
    som = lignes_sommaire(blocs)
    cle = lambda s: re.sub(r"\W+", "", s.lower())
    res = []
    for bloc in blocs:
        bloc = VIDES.sub("", bloc.strip())
        l1, reste = titre_en_tete(bloc)
        if l1 is None:
            continue
        t1 = texte(l1)
        if ROMAIN.match(t1) or t1.isdigit():
            l2, reste2 = titre_en_tete(reste)
            titre_texte = texte(l2) if l2 else ""
            titre_som = som.get(re.sub(r"^BONUS\s+", "", t1, flags=re.I).upper(), titre_texte)
            corps = reste2 if l2 else reste
            if l2 and cle(titre_som) != cle(titre_texte):      # titre du texte plus long que celui du sommaire
                corps = '<p class="centre g">%s</p>\n' % l2 + corps
            titre = etiquette(t1, titre_som)
        elif t1.lower().startswith(("dictionnaire", "références", "explications")):
            titre, corps = t1, reste
        else:
            continue     # page de garde, épigraphe, sommaire
        corps = VIDES.sub("", corps)
        res.append({"titre": titre, "niveau": 3, "html": [corps.strip("\n")], "groupes": [], "images": []})
    return res


def sommaire_manuel(chs):
    """Tome 3 : {titre de page : « Chapitre 46 : titre »} d'après la page « SOMMAIRE » du livre."""
    page = next((c for c in chs if c["titre"].upper() == "SOMMAIRE"), None)
    if not page:
        return {}
    lignes = [texte(x) for x in re.findall(r"<p[^>]*>(.*?)</p>", page["html"][0], re.S)]
    res = {}
    for l in lignes:
        m = re.match(r"^(?:(Bonus)\s+)?(\d+|[IVXLC]+)\s+[–-]\s+(.*?)\s+\d+$", l)
        if m:
            cle = S.slug(m[3]).replace("-", "")
            res[cle] = etiquette(("BONUS " if m[1] else "") + m[2], m[3])
    return res


def fusionner(chs):
    """Tomes 3 à 5. Renvoie la nouvelle liste (page de garde et sommaire manuel retirés)."""
    manuel = sommaire_manuel(chs)
    neufs, renom = [], {}
    for c in chs:
        t = c["titre"]
        if t == "Avant-propos" or t.upper() == "SOMMAIRE":
            continue
        cle = S.slug(t).replace("-", "")
        if t.isdigit() or ROMAIN.match(t) and t.upper().startswith("BONUS"):
            ligne, reste = titre_en_tete(VIDES.sub("", c["html"][0].lstrip()))
            if ligne is not None:
                t = etiquette(t, texte(ligne))
                c["html"] = [VIDES.sub("", reste)]
        elif cle in manuel:
            t = manuel[cle]
        elif t.upper().startswith("BONUS ") or ROMAIN.match(t):
            pass
        renom[c["titre"]] = t
        c["titre"] = t
        neufs.append(c)
    for c in neufs:        # les groupes portent le titre de leur chapitre (ex. annexe rangée sous le chapitre 90)
        c["groupes"] = [[renom.get(g[0], g[0]), g[1]] for g in c["groupes"]]
    return neufs


def retirer_bonus(slug):
    """Tomes déjà retouchés : « Bonus XVIII : Titre » devient « XVIII : Titre » (titres, groupes, sommaire)."""
    meta, chs = lire(slug)
    if not any(re.match(r"^Bonus [IVXLC]+ :", c["titre"]) for c in chs):
        return False
    neuf = lambda s: re.sub(r"^Bonus (?=[IVXLC]+ :)", "", s)
    for c in chs:
        c["titre"] = neuf(c["titre"])
        c["groupes"] = [[neuf(g[0]), g[1]] for g in c["groupes"]]
    S.ecrire_pages(slug, meta["fichier"], meta["titre"], meta["couverture"], chs, meta["fiche"]["avatar"],
                   meta["fiche"]["police"], S.lire_catalogue()[meta["fichier"]])
    return True


def main():
    catalogue = S.lire_catalogue()
    for slug in TOMES:
        d = S.SITE / "fictions" / slug
        if not (d / "meta.json").exists():
            print(slug, ": absent, ignoré")
            continue
        meta, chs = lire(slug)
        if chs and chs[0]["titre"] != "Avant-propos" and not any(c["titre"].upper() == "SOMMAIRE" for c in chs):
            print(slug, ": déjà retouché" + (" ; « Bonus » retiré des titres" if retirer_bonus(slug) else ""))
            continue
        if len(chs) == 1:
            chs = decouper_page_unique(chs[0]["html"][0])
        else:
            chs = fusionner(chs)
        S.ecrire_pages(slug, meta["fichier"], meta["titre"], meta["couverture"], chs, meta["fiche"]["avatar"],
                       meta["fiche"]["police"], catalogue[meta["fichier"]])
        print(slug, ":", len(chs), "pages")


if __name__ == "__main__":
    main()

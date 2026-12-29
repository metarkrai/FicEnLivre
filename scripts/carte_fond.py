"""Construit le fond de la carte du Japon (cuisine/gabarit/carte-fond.js).
Usage : python scripts/carte_fond.py japan.geojson ne_10m_lakes.geojson
Sources : préfectures « 地球地図日本 » (GSI, via github.com/dataofjapan/land) ; lacs Natural Earth (domaine public).
Les rivières sont tracées à main levée (schéma, pas un relevé)."""
import json, math, sys
from pathlib import Path

K = math.cos(math.radians(36))
ECH = 100                                   # unités SVG par degré de latitude

def proj(lon, lat):
    return (round((lon - 128) * K * ECH, 1), round((46 - lat) * ECH, 1))

def proj_okinawa(lon, lat):                 # encart en haut à gauche
    return (round((lon - 122.8) * K * ECH * .9 + 20, 1), round((28.2 - lat) * ECH * .9 + 30, 1))

def simplifier(pts, eps):
    if len(pts) < 3:
        return pts
    garde = {0, len(pts) - 1}
    pile = [(0, len(pts) - 1)]
    while pile:
        a, b = pile.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy)
        loin, i_max = 0, None
        for i in range(a + 1, b):
            x, y = pts[i]
            d = abs(dy * (x - x1) - dx * (y - y1)) / n if n else math.hypot(x - x1, y - y1)
            if d > loin:
                loin, i_max = d, i
        if loin > eps:
            garde.add(i_max)
            pile += [(a, i_max), (i_max, b)]
    return [pts[i] for i in sorted(garde)]

def aire(pts):
    return abs(sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))) / 2

def chemin(anneaux, f):
    return "".join("M" + "L".join("%g %g" % f(*p) for p in a) + "Z" for a in anneaux)

def polygones(geo):
    c = geo["coordinates"]
    return c if geo["type"] == "MultiPolygon" else [c]

RIVIERES = {   # id : points (longitude, latitude), de la source à la mer
    "ishikari": [(142.8,43.6),(142.4,43.77),(141.9,43.55),(141.75,43.2),(141.4,43.25)],
    "kitakami": [(141.2,39.95),(141.15,39.7),(141.13,39.3),(141.2,38.9),(141.3,38.45)],
    "mogami": [(140.1,37.8),(140.35,38.4),(140.3,38.75),(140.0,38.75),(139.84,38.93)],
    "shinano": [(138.7,35.9),(138.2,36.4),(138.5,36.9),(138.85,37.3),(139.06,37.95)],
    "tone": [(139.1,36.85),(139.05,36.35),(139.7,36.12),(140.2,35.88),(140.87,35.73)],
    "kiso": [(137.7,36.0),(137.5,35.6),(137.0,35.42),(136.73,35.03)],
    "nagara": [(136.85,36.0),(136.95,35.7),(136.76,35.43),(136.72,35.08)],
    "yodo": [(135.65,35.2),(135.57,35.02),(135.72,34.9),(135.55,34.75),(135.4,34.68)],
    "yoshino": [(133.3,33.75),(133.75,33.95),(134.1,34.05),(134.6,34.08)],
    "shimanto": [(133.1,33.45),(132.93,33.2),(132.95,33.05),(132.75,33.1),(132.97,32.93)],
    "chikugo": [(131.1,33.1),(130.9,33.33),(130.5,33.32),(130.35,33.15)],
}

def courbe(p):
    """Ligne adoucie (Catmull-Rom) passant par les points donnés."""
    d = "M%g %g" % p[0]
    for i in range(len(p) - 1):
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        d += "C%g %g %g %g %g %g" % (round(b[0] + (c[0] - a[0]) / 6, 1), round(b[1] + (c[1] - a[1]) / 6, 1),
                                     round(c[0] - (e[0] - b[0]) / 6, 1), round(c[1] - (e[1] - b[1]) / 6, 1), *c)
    return d

def main():
    pref = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    prefs = []
    for f in pref["features"]:
        p = f["properties"]
        princ, oki = [], []
        for poly in polygones(f["geometry"]):
            a = poly[0]
            lat = sum(y for _, y in a) / len(a)
            if lat < 24 or (lat < 30 and p["id"] != 47 and p["id"] != 46):
                continue                    # îles trop lointaines (Ogasawara…)
            if aire(a) < .0004:
                continue
            a = simplifier([tuple(x) for x in a], .012)
            if len(a) < 4:
                continue
            (oki if p["id"] == 47 else princ).append(a)
        d = chemin(oki, proj_okinawa) if p["id"] == 47 else chemin(princ, proj)
        prefs.append({"id": p["id"], "ja": p["nam_ja"], "en": "Hokkaido" if p["id"] == 1 else p["nam"].rsplit(" ", 1)[0], "d": d})
    lacs = []
    for f in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))["features"]:
        if not f["geometry"]:
            continue
        for poly in polygones(f["geometry"]):
            x, y = poly[0][0]
            if 129 < x < 146 and 31 < y < 45.6 and not (x < 139 and y > 41):
                lacs.append({"nom": f["properties"].get("name") or "", "d": chemin([simplifier([tuple(q) for q in poly[0]], .006)], proj)})
    lacs.append({"nom": "Shinji", "d": chemin([[(132.84,35.45),(132.9,35.42),(133.0,35.43),(133.04,35.46),(132.95,35.47),(132.86,35.47)]], proj)})
    riv = {k: courbe([proj(*p) for p in v]) for k, v in RIVIERES.items()}
    sortie = Path(__file__).resolve().parent.parent / "cuisine" / "gabarit" / "carte-fond.js"
    sortie.write_text("/* généré par scripts/carte_fond.py : ne pas modifier à la main */\nconst FOND=" +
                      json.dumps({"prefs": prefs, "lacs": lacs, "rivieres": riv}, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(len(prefs), "préfectures,", len(lacs), "lacs,", [l["nom"] for l in lacs], sortie.stat().st_size, "octets")

main()

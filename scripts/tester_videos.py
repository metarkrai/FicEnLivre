#!/usr/bin/env python3
"""
tester_videos.py : vérifie les vidéos YouTube du site, sans reconvertir les ODT.

Mettre dans un même dossier ce script et videos-liste.csv, être connecté à internet, puis :
    python tester_videos.py
Il écrit youtube.json (à transmettre) et videos-a-verifier.csv. On peut l'interrompre et le
relancer : les vidéos déjà vérifiées ne sont pas refaites. Aucun module à installer.
"""
import concurrent.futures, csv, datetime, json, sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "youtube.json"

def tester(i):
    """(état, titre) ; None si YouTube n'a pas répondu."""
    url = "https://www.youtube.com/oembed?format=json&url=" + quote("https://www.youtube.com/watch?v=" + i, safe="")
    try:
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 FicEnLivre"}), timeout=15) as r:
            return "ok", json.loads(r.read().decode("utf-8")).get("title", "")
    except HTTPError as e:
        if e.code in (400, 404): return "indisponible", ""
        if e.code in (401, 403): return "restreinte", ""
    except Exception:
        pass

def ecrire(connu, liste):
    temp = SORTIE.with_suffix(".tmp")
    temp.write_text(json.dumps(connu, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    temp.replace(SORTIE)
    with open(ICI / "videos-a-verifier.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["etat", "titre", "lien", "pages"])
        for i, l in liste.items():
            v = connu.get(i)
            if v and v.get("etat") != "ok" and not v.get("remplacement"):
                w.writerow([v["etat"], v.get("titre", ""), l["lien"], l["pages"]])

def main():
    with open(ICI / "videos-liste.csv", encoding="utf-8-sig", newline="") as f:
        liste = {l["id"]: l for l in csv.DictReader(f, delimiter=";")}
    connu = json.loads(SORTIE.read_text(encoding="utf-8")) if SORTIE.exists() else {}
    a_voir = [i for i in liste if not connu.get(i, {}).get("etat")]
    print(len(liste), "vidéo(s), dont", len(a_voir), "à vérifier")
    if a_voir and not any(tester(i) for i in a_voir[:5]):
        print("YouTube ne répond pas : vérifiez la connexion internet, puis relancez.")
        return
    jour, rates = datetime.date.today().isoformat(), 0
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        for n, (i, r) in enumerate(zip(a_voir, ex.map(tester, a_voir)), 1):
            if r:
                v = connu.setdefault(i, {"titre": "", "remplacement": ""})
                v.update(etat=r[0], titre=r[1] or v.get("titre", ""), date=jour)
            else:
                rates += 1
            if n % 25 == 0 or n == len(a_voir):
                print("  %d / %d (sans réponse : %d)" % (n, len(a_voir), rates), flush=True)
                ecrire(connu, liste)
    ecrire(connu, liste)
    bilan = {}
    for i in liste:
        e = connu.get(i, {}).get("etat", "non vérifiée")
        bilan[e] = bilan.get(e, 0) + 1
    print(bilan)
    if rates:
        print("Relancez le script pour réessayer les vidéos sans réponse.")
    print("À transmettre : youtube.json")

if __name__ == "__main__":
    main()
    if sys.platform == "win32":
        input("Entrée pour fermer...")

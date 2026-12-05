#!/usr/bin/env python3
"""Busca e baixa imagens de dominio publico do Wikimedia Commons (checa a licenca).
uso: commons.py busca "termo" [n]      -> lista titulo | licenca | tamanho
     commons.py baixa "File:..." destino.jpg [largura]  (recusa se nao for PD/CC0)"""
import json, sys, urllib.parse, urllib.request, time
UA = "ArenaNeonBot/1.0 (github.com/mateusvidalz/tiktok-videos)"
API = "https://commons.wikimedia.org/w/api.php?"
OK = ("public domain", "pd", "cc0", "no restrictions")
def get(params):
    for i in range(5):
        try:
            req = urllib.request.Request(API + urllib.parse.urlencode(params), headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            time.sleep(2 + 3 * i)
    raise SystemExit("falha API")
def info(titles, w=1920):
    d = get({"action": "query", "titles": "|".join(titles), "prop": "imageinfo", "iiprop": "url|size|extmetadata",
             "iiurlwidth": w, "format": "json"})
    out = []
    for p in d["query"]["pages"].values():
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "?")
        out.append((p["title"], lic, ii.get("width"), ii.get("height"), (ii.get("url") if (ii.get("width") or 0) == 0 else (ii.get("thumburl") or ii.get("url"))), ii.get("descriptionurl")))
    return out
def is_pd(lic):
    l = lic.lower()
    return any(l.startswith(k) or k in l for k in OK) and "cc by" not in l and "cc-by" not in l
if __name__ == "__main__":
    if sys.argv[1] == "busca":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        d = get({"action": "query", "list": "search", "srnamespace": 6, "srsearch": sys.argv[2], "format": "json", "srlimit": n})
        ts = [x["title"] for x in d["query"]["search"]]
        if ts:
            for t, lic, w, h, u, du in info(ts):
                print(("PD " if is_pd(lic) else "-- ") + f"{t} | {lic} | {w}x{h}")
    elif sys.argv[1] == "baixa":
        w = int(sys.argv[4]) if len(sys.argv) > 4 else 1920
        t, lic, ww, hh, u, du = info([sys.argv[2]], w)[0]
        if not is_pd(lic):
            raise SystemExit(f"RECUSADO (licenca {lic}): {t}")
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        for k in range(7):
            try:
                data = urllib.request.urlopen(req, timeout=60).read(); break
            except Exception as e:
                if k == 6: raise
                time.sleep(4 * (k + 1))
        open(sys.argv[3], "wb").write(data)
        print(f"ok {sys.argv[3]} <- {t} [{lic}] {du}")

#!/usr/bin/env python3
"""Baixa uma lista de imagens (Commons ou NASA) numa pasta, numeradas, e monta a folha de contato.
uso: baixa_lista.py lista.txt pasta
lista.txt: uma por linha, "File:..." (Commons), "nasa:<nasa_id>" (NASA Image Library)
ou "loc:<id do item>" (Library of Congress, so itens com direitos livres)
ou "met:<objectID>" (The Met Open Access, so isPublicDomain true)
ou "eu:/<id Europeana>" (Europeana, so Public Domain Mark ou CC0)."""
import json, os, subprocess, sys, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
UA = "ArenaNeonBot/1.0 (github.com/mateusvidalz/tiktok-videos)"


def nasa(nid, dest):
    d = json.load(urllib.request.urlopen(f"https://images-api.nasa.gov/asset/{nid}", timeout=30))
    hs = [x["href"] for x in d["collection"]["items"]]
    u = ([h for h in hs if "~large" in h] or [h for h in hs if h.lower().endswith(".jpg")])[0]
    u = urllib.parse.quote(u, safe=":/~")
    open(dest, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60).read())
    print(f"ok {dest} <- NASA {nid} [Public domain] https://images.nasa.gov/details/{nid}")


def loc(iid, dest, maxw=6000):
    """Library of Congress: baixa o maior JPEG ate maxw de largura e mostra o aviso de direitos."""
    raw = subprocess.run(["curl", "-s", "--max-time", "90", f"https://www.loc.gov/item/{iid}/?fo=json"],
                         capture_output=True, check=True).stdout
    d = json.loads(raw)
    it = d.get("item", {})
    r = it.get("rights_advisory") or it.get("rights") or ""
    r = r[0] if isinstance(r, list) and r else r
    fs = [f for grp in d["resources"][0]["files"] for f in grp if f.get("mimetype") == "image/jpeg" and f.get("width")]
    ok = [f for f in fs if f["width"] <= maxw] or fs
    f = max(ok, key=lambda x: x["width"])
    subprocess.run(["curl", "-s", "--max-time", "180", "-o", dest, f["url"]], check=True)
    from PIL import Image
    im = Image.open(dest).convert("RGB")
    if max(im.size) > 2400:
        im.thumbnail((2400, 2400))
    im.save(dest, quality=92)
    print(f"ok {dest} <- LoC {iid} {f['width']}x{f['height']} [{str(r)[:70]}] https://www.loc.gov/item/{iid}/")


def met(oid, dest):
    """The Met Open Access: so baixa se isPublicDomain for true (CC0)."""
    o = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}", headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
    if not o.get("isPublicDomain"):
        raise RuntimeError(f"RECUSADO: Met {oid} nao e dominio publico")
    subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "--max-time", "180", "-o", dest, o["primaryImage"]], check=True)
    from PIL import Image
    im = Image.open(dest).convert("RGB")
    if max(im.size) > 2400:
        im.thumbnail((2400, 2400))
    im.save(dest, quality=92)
    print(f"ok {dest} <- Met {oid} {im.size} [CC0] {o.get('objectURL')}")


def europeana(rid, dest):
    """Europeana: so baixa se o direito for Public Domain Mark ou CC0 (publicdomain/mark ou zero)."""
    u = f"https://api.europeana.eu/record/v2{rid}.json?wskey=api2demo"
    d = json.loads(subprocess.run(["curl", "-s", "--max-time", "60", u], capture_output=True, check=True).stdout)
    agg = d["object"]["aggregations"][0]
    rights = json.dumps(agg.get("edmRights", {}))
    if "publicdomain/mark" not in rights and "publicdomain/zero" not in rights:
        raise RuntimeError(f"RECUSADO: Europeana {rid} direitos {rights[:80]}")
    subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "--max-time", "180", "-o", dest, agg["edmIsShownBy"]], check=True)
    from PIL import Image
    im = Image.open(dest).convert("RGB")
    if max(im.size) > 2400:
        im.thumbnail((2400, 2400))
    im.save(dest, quality=92)
    print(f"ok {dest} <- Europeana {rid} {im.size} [{rights[:60]}] https://www.europeana.eu/item{rid}")


def main():
    lista, pasta = sys.argv[1], sys.argv[2]
    os.makedirs(pasta, exist_ok=True)
    linhas = [l.strip() for l in open(lista, encoding="utf-8") if l.strip() and not l.startswith("#")]
    for i, t in enumerate(linhas, 1):
        dest = os.path.join(pasta, f"{i:02d}.jpg")
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            continue
        try:
            if t.startswith("nasa:"):
                nasa(t[5:], dest)
            elif t.startswith("eu:"):
                europeana(t[3:].split()[0], dest)
            elif t.startswith("met:"):
                met(t[4:].split()[0], dest)
            elif t.startswith("loc:"):
                loc(t[4:], dest)
            else:
                subprocess.run([sys.executable, os.path.join(HERE, "commons.py"), "baixa", t, dest, "1280"], check=True)
        except Exception as e:
            print("FALHA", t, e)
        time.sleep(1.2)
    from PIL import Image, ImageDraw
    fs = sorted(f for f in os.listdir(pasta) if f.endswith(".jpg"))
    W, S = 6, 300
    H = (len(fs) + W - 1) // W
    sheet = Image.new("RGB", (W * S, H * S), "white")
    d = ImageDraw.Draw(sheet)
    for k, f in enumerate(fs):
        im = Image.open(os.path.join(pasta, f)).convert("RGB")
        print(f, im.size)
        im.thumbnail((S - 6, S - 24))
        x, y = (k % W) * S, (k // W) * S
        sheet.paste(im, (x + 3, y + 20))
        d.text((x + 5, y + 3), f, fill="red")
    sheet.save(os.path.join(pasta, "_contato.jpg"))


if __name__ == "__main__":
    main()

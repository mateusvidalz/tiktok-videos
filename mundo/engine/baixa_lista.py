#!/usr/bin/env python3
"""Baixa uma lista de imagens (Commons ou NASA) numa pasta, numeradas, e monta a folha de contato.
uso: baixa_lista.py lista.txt pasta
lista.txt: uma por linha, "File:..." (Commons) ou "nasa:<nasa_id>" (NASA Image Library)."""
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
            else:
                subprocess.run([sys.executable, os.path.join(HERE, "commons.py"), "baixa", t, dest, "1920"], check=True)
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

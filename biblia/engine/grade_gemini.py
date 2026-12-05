#!/usr/bin/env python3
"""Gera as grades 2x2 de ilustracao pela API Gemini (Nano Banana), no lugar da ElevenLabs.

Uso: python3 grade_gemini.py roteiro.json pasta_saida [--modelo gemini-3.1-flash-image] [--so 1,3]
Le os prompts de produz_biblia.py prompts (3 por video), gera cada grade 3:4 em 2K
e salva pasta_saida/grade1.png .. grade3.png. Depois recorte com split_grid.py.
A chave vem de GEMINI_API_KEY ou do arquivo ~/.gemini_key.
"""
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))


def chave():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k and os.path.exists(os.path.expanduser("~/.gemini_key")):
        k = open(os.path.expanduser("~/.gemini_key")).read().strip()
    if not k:
        sys.exit("ERRO GEMINI: sem chave (GEMINI_API_KEY ou ~/.gemini_key)")
    return k


def gera(prompt, modelo, k, destino):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    corpo = {"contents": [{"parts": [{"text": prompt}]}],
             "generationConfig": {"responseModalities": ["IMAGE"],
                                  "imageConfig": {"aspectRatio": "3:4", "imageSize": "2K"}}}
    req = urllib.request.Request(url, json.dumps(corpo).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": k})
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:400]
            if e.code in (429, 500, 503) and tentativa < 2:
                time.sleep(20)
                continue
            sys.exit(f"ERRO GEMINI {e.code}: {msg}")
    for c in d.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if "inlineData" in p:
                open(destino, "wb").write(base64.b64decode(p["inlineData"]["data"]))
                u = d.get("usageMetadata", {})
                print(f"ok {destino} (tokens saida {u.get('candidatesTokenCount')})", flush=True)
                return
    sys.exit(f"ERRO GEMINI: resposta sem imagem: {json.dumps(d)[:400]}")


def main():
    args = [a for a in sys.argv[1:]]
    modelo = "gemini-3.1-flash-image"
    so = None
    if "--modelo" in args:
        i = args.index("--modelo"); modelo = args[i + 1]; del args[i:i + 2]
    if "--so" in args:
        i = args.index("--so"); so = {int(x) for x in args[i + 1].split(",")}; del args[i:i + 2]
    roteiro, pasta = args[0], args[1]
    os.makedirs(pasta, exist_ok=True)
    prompts = json.loads(subprocess.run([sys.executable, os.path.join(HERE, "produz_biblia.py"), "prompts", roteiro],
                                        capture_output=True, text=True, check=True).stdout)
    k = chave()
    for n, p in enumerate(prompts, 1):
        if so and n not in so:
            continue
        gera(p, modelo, k, os.path.join(pasta, f"grade{n}.png"))


if __name__ == "__main__":
    main()

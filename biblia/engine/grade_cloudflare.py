#!/usr/bin/env python3
"""Gera as grades 2x2 de ilustracao no Cloudflare Workers AI (FLUX.2 klein 4B, Apache-2.0).

Cota gratis: 10.000 neuronios/dia; cada grade 1536x2048 custa ~310, entao 9 grades/dia ficam
bem dentro do gratis. Substitui a ElevenLabs nas ilustracoes.

Uso: python3 grade_cloudflare.py roteiro.json pasta_saida [--so 1,3] [--seed N]
Le os prompts de produz_biblia.py prompts (3 por video) e salva pasta_saida/grade1.png..grade3.png.
Depois recorte com split_grid.py.
Credenciais: CF_ACCOUNT_ID e CF_API_TOKEN (ou arquivos ~/.cf_account e ~/.cf_token).
"""
import base64, json, os, subprocess, sys, time, uuid, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
MODELO = "@cf/black-forest-labs/flux-2-klein-4b"


def cred(env, arq):
    v = os.environ.get(env, "").strip()
    if not v and os.path.exists(os.path.expanduser(arq)):
        v = open(os.path.expanduser(arq)).read().strip()
    if not v:
        sys.exit(f"ERRO CLOUDFLARE: falta {env} (ou {arq})")
    return v


def multipart(campos):
    b = uuid.uuid4().hex
    out = b""
    for k, v in campos.items():
        out += (f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n").encode()
    return out + f"--{b}--\r\n".encode(), f"multipart/form-data; boundary={b}"


def gera(prompt, conta, token, destino, seed=None):
    url = f"https://api.cloudflare.com/client/v4/accounts/{conta}/ai/run/{MODELO}"
    campos = {"prompt": prompt, "width": 1536, "height": 2048}
    if seed is not None:
        campos["seed"] = seed
    corpo, ctype = multipart(campos)
    req = urllib.request.Request(url, corpo, {"Authorization": f"Bearer {token}", "Content-Type": ctype})
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)
            if d.get("success") and d.get("result", {}).get("image"):
                open(destino, "wb").write(base64.b64decode(d["result"]["image"]))
                print(f"ok {destino}", flush=True)
                return
            msg = json.dumps(d)[:400]
        except urllib.error.HTTPError as e:
            msg = f"{e.code} {e.read().decode()[:400]}"
            if e.code in (400, 401, 403):
                sys.exit(f"ERRO CLOUDFLARE {msg}")
        except Exception as e:
            msg = repr(e)
        if tentativa < 2:
            time.sleep(15)
    sys.exit(f"ERRO CLOUDFLARE: {msg}")


def main():
    args = sys.argv[1:]
    so, seed = None, None
    if "--so" in args:
        i = args.index("--so"); so = {int(x) for x in args[i + 1].split(",")}; del args[i:i + 2]
    if "--seed" in args:
        i = args.index("--seed"); seed = int(args[i + 1]); del args[i:i + 2]
    roteiro, pasta = args[0], args[1]
    os.makedirs(pasta, exist_ok=True)
    prompts = json.loads(subprocess.run([sys.executable, os.path.join(HERE, "produz_biblia.py"), "prompts", roteiro],
                                        capture_output=True, text=True, check=True).stdout)
    conta, token = cred("CF_ACCOUNT_ID", "~/.cf_account"), cred("CF_API_TOKEN", "~/.cf_token")
    for n, p in enumerate(prompts, 1):
        if so and n not in so:
            continue
        gera(p, conta, token, os.path.join(pasta, f"grade{n}.png"), seed)


if __name__ == "__main__":
    main()

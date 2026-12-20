#!/usr/bin/env python3
"""Locucao gratis e local com Kokoro-82M (Apache-2.0), voz pt-BR pm_santa.

Uso: python3 voz_kokoro.py roteiro.json saida_tts.mp3 [--voz pm_santa]

Gera cada frase separada e junta com pausas (o motor usa as pausas para alinhar
as legendas). Ajusta a velocidade para a voz bruta ficar perto da duracao do video
(roteiro["dur"], padrao 40s), que o produz_biblia.py acelera de leve para caber.
Baixa o modelo (~310 MB) da Hugging Face na primeira vez, em ~/tts.
Requer: pip install kokoro-onnx soundfile
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

HF = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/"
DIR = os.path.expanduser("~/tts")


def baixa(url, dest):
    if not os.path.exists(dest) or os.path.getsize(dest) == 0:
        print("baixando", os.path.basename(dest), flush=True)
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", dest, url], check=True)


def carrega(voz):
    os.makedirs(DIR, exist_ok=True)
    baixa(HF + "onnx/model.onnx", os.path.join(DIR, "kokoro.onnx"))
    baixa(HF + f"voices/{voz}.bin", os.path.join(DIR, f"{voz}.bin"))
    vpath = os.path.join(DIR, f"voices_{voz}.npz")
    if not os.path.exists(vpath):
        arr = np.fromfile(os.path.join(DIR, f"{voz}.bin"), dtype=np.float32).reshape(-1, 1, 256)
        np.savez(vpath, **{voz: arr})
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(DIR, "kokoro.onnx"), vpath)


def sintetiza(k, frases, voz, speed):
    partes, sr = [], 24000
    for i, f in enumerate(frases):
        a, sr = k.create(f["fala"], voice=voz, speed=speed, lang="pt-br")
        a = np.trim_zeros(a, "fb") if a.size else a
        pausa = 0.6 if f.get("tipo") in ("hook", "verso") else 0.4
        partes += [a.astype(np.float32), np.zeros(int(sr * pausa), np.float32)]
    return np.concatenate(partes), sr


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    voz = sys.argv[sys.argv.index("--voz") + 1] if "--voz" in sys.argv else "pm_santa"
    if "--voz" in sys.argv:
        args.remove(voz)
    roteiro, saida = args[0], args[1]
    r = json.load(open(roteiro, encoding="utf-8"))
    frases = r["frases"]
    alvo = float(r.get("dur", 40)) - 1.5
    k = carrega(voz)
    speed = 1.0
    a, sr = sintetiza(k, frases, voz, speed)
    dur = len(a) / sr
    if not alvo * 0.96 <= dur <= alvo * 1.04:
        speed = max(0.9, min(1.15, speed * dur / alvo))
        a, sr = sintetiza(k, frases, voz, speed)
        dur = len(a) / sr
    a = 0.9 * a / max(1e-6, float(np.abs(a).max()))
    wav = saida.rsplit(".", 1)[0] + ".wav"
    sf.write(wav, a, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "128k", saida], check=True)
    os.remove(wav)
    print(f"voz kokoro {voz}: {dur:.1f}s (alvo {alvo:.1f}s), speed {speed:.2f}, {len(frases)} frases -> {saida}")


if __name__ == "__main__":
    main()

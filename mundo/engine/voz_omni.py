#!/usr/bin/env python3
"""Locucao gratis e local com OmniVoice (k2-fsa, Apache 2.0) na voz fixa do canal: "narrador jovem".

Uso: python3 voz_omni.py roteiro.json saida.mp3 [--steps 32]

A voz e travada por clonagem de uma referencia fixa (vozes/narrador_jovem.wav). Se a referencia
nao existir, ela e recriada de forma deterministica pelo voice design (mesma instrucao, semente e frase).
Gera em blocos de 3 a 4 frases (o mundo_engine.py alinha as frases pelas pausas naturais da fala). Requer: pip install omnivoice (torch CPU) e soundfile. ~10x mais lento que tempo real em 2 CPUs.
"""
import json, os, subprocess, sys, time
import numpy as np
import soundfile as sf
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
VOZ_DIR = os.path.join(HERE, "vozes")
REF = os.path.join(VOZ_DIR, "narrador_jovem.wav")
REF_TXT = ("Em mil quatrocentos e noventa e quatro, dois reinos dividiram o planeta inteiro ao meio. "
           "Com uma linha, num pedaço de papel.")
INSTRUCT = "male, young adult, moderate pitch"
SEED = 7
SR = 24000


def carrega():
    from omnivoice import OmniVoice
    torch.set_num_threads(os.cpu_count())
    return OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)


def referencia(m):
    if not os.path.exists(REF):
        os.makedirs(VOZ_DIR, exist_ok=True)
        torch.manual_seed(SEED)
        a = m.generate(text=REF_TXT, language="pt", instruct=INSTRUCT, num_step=32)[0]
        sf.write(REF, a, SR)
        print("referencia de voz recriada", flush=True)
    return m.create_voice_clone_prompt(ref_audio=REF, ref_text=REF_TXT)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    steps = int(sys.argv[sys.argv.index("--steps") + 1]) if "--steps" in sys.argv else 32
    if "--steps" in sys.argv:
        args.remove(str(steps))
    roteiro, saida = args[0], args[1]
    frases = json.load(open(roteiro, encoding="utf-8"))["frases"]
    t0 = time.time()
    m = carrega()
    prompt = referencia(m)
    # blocos de ~12s de fala (3 a 4 frases): a referencia de voz pesa em cada chamada,
    # entao poucas chamadas maiores saem bem mais rapido que frase por frase
    blocos, cur, chars = [], [], 0
    for f in frases:
        if cur and (chars + len(f["fala"]) > 190 or f.get("tipo") == "hook" or cur[-1].get("tipo") == "hook"):
            blocos.append(cur); cur, chars = [], 0
        cur.append(f); chars += len(f["fala"])
    if cur:
        blocos.append(cur)
    partes = []
    for i, bl in enumerate(blocos):
        torch.manual_seed(SEED + i)
        txt = " ".join(f["fala"] for f in bl)
        a = m.generate(text=txt, language="pt", voice_clone_prompt=prompt, num_step=steps, speed=1.1)[0]
        a = np.trim_zeros(np.asarray(a, np.float32), "fb")
        pausa = 0.55 if bl[-1].get("tipo") == "hook" else 0.4
        partes += [a, np.zeros(int(SR * pausa), np.float32)]
        print(f"  bloco {i + 1}/{len(blocos)}: {len(bl)} frases, {len(a) / SR:.1f}s ({time.time() - t0:.0f}s)", flush=True)
    a = np.concatenate(partes)
    a = 0.9 * a / max(1e-6, float(np.abs(a).max()))
    wav = saida.rsplit(".", 1)[0] + ".wav"
    sf.write(wav, a, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "128k", saida], check=True)
    os.remove(wav)
    print(f"voz omnivoice narrador_jovem: {len(a) / SR:.1f}s, {len(frases)} frases, {time.time() - t0:.0f}s -> {saida}")


if __name__ == "__main__":
    main()

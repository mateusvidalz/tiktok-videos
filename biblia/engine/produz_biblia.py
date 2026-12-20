#!/usr/bin/env python3
"""Pipeline do canal "Sabia que na Biblia".

FORMATO CURTO (desde 20/12/2026): videos de 40s, gancho misterioso no primeiro segundo,
8 cenas (2 grades 2x2). A duracao vem de roteiro["dur"] (padrao 40) ou de --dur.

Subcomandos:
  prompts  roteiro.json            -> imprime os prompts das grades 2x2 (1 por 4 cenas), em JSON
  tts      roteiro.json            -> imprime o texto da locucao
  montar   roteiro.json voz.mp3 paineis_dir saida.mp4 [--dur 40]
           acelera/ajusta a voz para caber em DUR, acha as pausas, alinha as frases,
           monta o spec e renderiza com biblia_engine.py (mesma pasta).
  verificar saida.mp4 --dur 40     -> confere duracao e voz audivel (sem --dur assume 70s)

roteiro.json:
{
  "id": "2026-12-20-1",
  "dur": 40,
  "molde": "A",                                  # molde do gancho (A, B ou C), para o balanco semanal
  "legenda": "O homem que não morreu",           # ate 4 palavras (tiktokData.title), sem nome, sem spoiler
  "hook": "o homem que\\nnunca morreu",          # texto grande na tela desde o 1o frame
  "personagem": "Enoch, an elderly man with a long grey beard, sand robe, olive-green mantle, wooden staff",
  "frases": [
    {"fala": "Na Bíblia existe um homem que nunca morreu.", "tipo": "hook"},
    {"fala": "Ele não ficou doente. Não foi enterrado."},
    {"fala": "Ele simplesmente sumiu."},
    {"fala": "O nome dele era Enoque."},
    {"fala": "E andou Enoque com Deus...", "tipo": "verso", "verso": "E andou Enoque com Deus; e não apareceu mais, porquanto Deus para si o tomou.", "ref": "Gênesis 5:24"},
    {"fala": "Ele tinha trezentos e sessenta e cinco anos.", "tela": "Ele tinha 365 anos.", "destaque": "365 anos"}
  ],
  "cenas": ["descricao em ingles da cena 1", ... 8 cenas],
  "fx": [["stars","dust"], ...]   # opcional, 1 por cena
  "end_ref": "Gênesis 5:21-24",
  "capa_titulo": "O homem que nunca morreu",   # titulo da capa (3 a 7 palavras)
  "capa_cena": 0                               # indice do quadro usado na capa
}
A capa vira o cartao final do video (ultimos ~2s) e e salva como <saida>_capa.png.
No Metricool use videoCoverMilliseconds = (DUR - 0.4) * 1000 (39600 para 40s).
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DUR_PADRAO = 40.0
STYLE = ("hand-painted gouache illustration style, vintage storybook look, soft dry-brush texture, visible paper grain, "
         "muted palette of sand beige, ochre gold, sage and deep forest green, dusty blue, small terracotta accents")


def load(p):
    return json.load(open(p, encoding="utf-8"))


def cmd_prompts(r):
    cenas = r["cenas"]
    pers = r.get("personagem", "")
    out = []
    for g in range(0, len(cenas), 4):
        quad = cenas[g:g + 4]
        while len(quad) < 4:
            quad.append(quad[-1])
        pos = ["top left", "top right", "bottom left", "bottom right"]
        txt = ("A storyboard sheet: one image divided into a 2x2 grid of four equal vertical panels (each panel 3:4 portrait), "
               "separated by thin plain cream paper gutters (#F8EBD4). All four panels share the same " + STYLE + ". "
               "Each panel is a full-bleed painted scene filling its frame edge to edge, rich detail, main subject large in the frame.")
        if pers:
            txt += " The same characters appear consistently across panels: " + pers + "."
        for i, c in enumerate(quad):
            txt += f"\nPanel {i + 1} ({pos[i]}): {c}"
        txt += "\nNo text, no numbers, no captions, no borders other than the cream gutters."
        out.append(txt)
    print(json.dumps(out, ensure_ascii=False, indent=1))


def cmd_tts(r):
    print("\n\n".join(f["fala"] for f in r["frases"]))


def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def speech_segments(p):
    log = subprocess.run(["ffmpeg", "-i", p, "-af", "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    total = dur_of(p)
    sil = []
    for i, s in enumerate(st):
        e = en[i] if i < len(en) else total
        sil.append((s, e))
    segs, cur = [], 0.0
    for s, e in sil:
        if s - cur > 0.08:
            segs.append([cur, s])
        cur = e
    if total - cur > 0.08:
        segs.append([cur, total])
    return segs, total


def align(segs, n, weights):
    """Agrupa os trechos de fala em n frases (programacao dinamica): duracao de cada bloco
    proporcional ao tamanho do texto, preferindo cortar nas pausas mais longas."""
    k = len(segs)
    if k <= n:
        t0, t1 = segs[0][0], segs[-1][1]
        tot = sum(weights)
        out, acc = [], t0
        for w in weights:
            dd = (t1 - t0) * w / tot
            out.append([acc, acc + dd]); acc += dd
        return out
    T = segs[-1][1] - segs[0][0]
    W = float(sum(weights))
    exp = [T * w / W for w in weights]
    gap = [segs[i + 1][0] - segs[i][1] for i in range(k - 1)] + [1.0]
    INF = 1e18
    dp = [[INF] * (k + 1) for _ in range(n + 1)]
    bk = [[0] * (k + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for i in range(1, n + 1):
        for j in range(i, k - (n - i) + 1):
            best, arg = INF, 0
            for s0 in range(i - 1, j):
                if dp[i - 1][s0] >= INF:
                    continue
                dur = segs[j - 1][1] - segs[s0][0]
                c = dp[i - 1][s0] + (dur - exp[i - 1]) ** 2 / max(0.5, exp[i - 1]) - 2.5 * gap[j - 1]
                if c < best:
                    best, arg = c, s0
            dp[i][j], bk[i][j] = best, arg
    cuts, j = [], k
    for i in range(n, 0, -1):
        s0 = bk[i][j]; cuts.append((s0, j)); j = s0
    cuts.reverse()
    return [[segs[a][0], segs[b - 1][1]] for a, b in cuts]


def cmd_montar(r, voz, pdir, saida, DUR):
    work = os.path.dirname(os.path.abspath(saida)) or "."
    fr = r["frases"]
    raw = dur_of(voz)
    nchar = sum(len(f["fala"]) for f in fr)
    # checagem 1: voz bruta compativel com o texto (~14 a 17 caracteres por segundo)
    if raw < DUR * 0.6 or raw < nchar / 22.0:
        sys.exit(f"ERRO VOZ: arquivo de voz curto demais ({raw:.1f}s para {nchar} caracteres). Gere de novo e confira.")
    target = DUR - 2.5  # 0.2s de entrada + ~2.3s de respiro final (cartao da capa)
    tempo = max(1.0, min(1.25, raw / target))
    vr = os.path.join(work, r["id"] + "_voz_final.mp3")
    if os.path.abspath(vr) == os.path.abspath(voz):
        vr = os.path.join(work, r["id"] + "_voz_final2.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voz, "-af", f"atempo={tempo:.4f}", vr], check=True)
    segs, vdur = speech_segments(vr)
    # checagem 2: voz final com duracao e pausas suficientes
    fala_total = sum(b - a for a, b in segs)
    if vdur < DUR * 0.7 or vdur > DUR - 1 or len(segs) < len(fr) * 0.6 or fala_total < DUR * 0.5:
        sys.exit(f"ERRO VOZ: voz final {vdur:.1f}s, {len(segs)} trechos, {fala_total:.1f}s de fala para {len(fr)} frases. Montagem abortada.")
    blocks = align(segs, len(fr), [max(8, len(f["fala"])) for f in fr])
    d = 0.2  # voz entra quase junto com o primeiro frame
    caps, verse, his, hook, cta = [], None, [], None, None
    for i, (f, (a, b)) in enumerate(zip(fr, blocks)):
        nxt = blocks[i + 1][0] if i + 1 < len(blocks) else b + 1.5
        b2 = min(b + 0.4, nxt - 0.08)
        t0, t1 = round(max(0.0, a + d - 0.1), 2), round(b2 + d, 2)
        tipo = f.get("tipo")
        if tipo == "hook":
            # gancho na tela desde o frame 0, legivel sem som
            hook = {"t0": 0.0, "t1": max(2.5, t1), "text": r.get("hook", f["fala"])}
            continue
        if tipo == "verso":
            verse = {"t0": t0, "t1": t1 + 0.3, "text": f["verso"], "ref": f["ref"]}
            continue
        if tipo == "cta":
            cta = {"t0": t0, "t1": DUR - 0.3, "text": f.get("tela", f["fala"])}
            continue
        caps.append({"t0": t0, "t1": t1, "text": f.get("tela", f["fala"])})
        if f.get("destaque"):
            his.append({"t0": t0, "t1": t1 + 0.6, "text": f["destaque"]})
    pan = sorted(p for p in os.listdir(pdir) if p.lower().endswith(".png"))
    n = len(pan)
    fxs = r.get("fx") or []
    pans = [[0, -20], [30, 0], [0, -25], [-30, -10], [0, -20], [30, 0], [-25, -10], [0, -25]]
    zs = [[1.0, 1.08], [1.03, 1.10], [1.0, 1.10], [1.08, 1.0]]
    scenes, step = [], DUR / n
    for i, p in enumerate(pan):
        scenes.append({"img": os.path.join(os.path.abspath(pdir), p), "start": round(i * step, 2), "end": round((i + 1) * step, 2),
                       "zoom": zs[i % len(zs)], "pan": pans[i % len(pans)],
                       "fx": fxs[i] if i < len(fxs) else (["dust", "birds"] if i % 2 else ["dust"])})
    spec = {"audio": os.path.abspath(vr), "voice_delay": d, "duration": DUR, "seed": 5, "scenes": scenes, "captions": caps,
            "hook": hook, "verse": verse, "highlights": his, "end_ref": r.get("end_ref"), "cta": cta}
    ci = int(r.get("capa_cena", 0))
    spec["cover"] = {"img": scenes[min(ci, n - 1)]["img"], "title": r.get("capa_titulo") or r.get("legenda", "")}
    sp = os.path.join(work, r["id"] + "_spec.json")
    json.dump(spec, open(sp, "w"), ensure_ascii=False, indent=1)
    print(f"voz bruta {raw:.1f}s, tempo {tempo:.3f}, voz final {vdur:.1f}s, {len(segs)} trechos -> {len(fr)} frases, {n} cenas, {DUR:.0f}s")
    subprocess.run([sys.executable, os.path.join(HERE, "biblia_engine.py"), sp, saida], check=True)
    verifica(saida, DUR)


def verifica(mp4, DUR=DUR_PADRAO):
    """checagem 3: o MP4 final tem DUR segundos e voz audivel do inicio ao fim (banda de fala vs graves)."""
    import numpy as np
    d = dur_of(mp4)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(float)
    sr, ruins = 16000, []
    for s0 in range(0, int(min(d, DUR)) - 5, 5):
        seg = x[s0 * sr:(s0 + 5) * sr]
        F = np.abs(np.fft.rfft(seg)); fq = np.fft.rfftfreq(len(seg), 1 / sr)
        ratio = F[(fq > 300) & (fq < 3400)].sum() / max(1.0, F[fq < 300].sum())
        if ratio < 0.85:
            ruins.append(s0)
    if abs(d - DUR) > 0.3 or len(ruins) > 1:
        sys.exit(f"ERRO VIDEO: duracao {d:.1f}s (esperado {DUR:.0f}s), trechos sem voz em {ruins}. NAO publicar.")
    print(f"OK video {d:.1f}s com voz em todos os trechos")


def arg_dur(r=None):
    if "--dur" in sys.argv:
        return float(sys.argv[sys.argv.index("--dur") + 1])
    if r and r.get("dur"):
        return float(r["dur"])
    return DUR_PADRAO


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "verificar":
        # sem --dur assume 70s (compatibilidade com o canal de curiosidades, que usa este verificador)
        verifica(sys.argv[2], float(sys.argv[sys.argv.index("--dur") + 1]) if "--dur" in sys.argv else 70.0); sys.exit(0)
    r = load(sys.argv[2])
    if c == "prompts":
        cmd_prompts(r)
    elif c == "tts":
        cmd_tts(r)
    elif c == "montar":
        cmd_montar(r, sys.argv[3], sys.argv[4], sys.argv[5], arg_dur(r))

#!/usr/bin/env python3
"""CURIOSIDADES DO MUNDO (match cut) - videos narrados de 70s para o @arena_neon_games.

Uso:
  python3 mundo_engine.py roteiro.json voz.mp3 pasta_imagens saida.mp4 [--preview 2,15,40]

- voz.mp3: locucao do voz_kokoro.py (frases separadas por pausas curtas).
- A voz e acelerada de leve para caber em ~67s, as pausas sao achadas e cada frase e alinhada
  (programacao dinamica, mesmo metodo do canal Sabia que na Biblia).
- Imagens: so dominio publico das 10 bibliotecas aprovadas (ver commons.py / baixa_lista.py).
- Corte seco (match cut) a cada cena, com o assunto sempre no centro da tela e um "punch" curto.
- Legenda pequena, CAIXA ALTA, centralizada (y 1240), palavra falada em amarelo neon.
- Trilha de dominio publico/CC0 baixinha, abaixando sozinha quando a voz fala (sidechain).

roteiro.json: id, frases[{fala, tela?, tipo?}], cenas[{img, frase, mode cover|fit, focus [x,y], zoom [z0,z1]}],
              creditos, musica (caminho relativo ao roteiro), musica_inicio (s), capa_titulo.
"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 70.0
DELAY = 0.5
CAP_Y = 1240
YEL = (255, 237, 89)
WHITE = (255, 255, 255)
FONT_DIR = os.path.expanduser("~/.fonts")
F_BLACK = os.path.join(FONT_DIR, "InterDisplay-Black.ttf")
F_XB = os.path.join(FONT_DIR, "InterDisplay-ExtraBold.ttf")


# ---------------- audio / alinhamento ----------------
def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def speech_segments(p, noise=-35):
    log = subprocess.run(["ffmpeg", "-i", p, "-af", f"silencedetect=noise={noise}dB:d=0.15", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    total = dur_of(p)
    segs, cur = [], 0.0
    for i, s in enumerate(st):
        e = en[i] if i < len(en) else total
        if s - cur > 0.08:
            segs.append([cur, s])
        cur = e
    if total - cur > 0.08:
        segs.append([cur, total])
    return segs, total


def align(segs, n, weights):
    k = len(segs)
    if k <= n:
        t0, t1 = segs[0][0], segs[-1][1]
        tot = sum(weights); out, acc = [], t0
        for w in weights:
            dd = (t1 - t0) * w / tot; out.append([acc, acc + dd]); acc += dd
        return out
    T = segs[-1][1] - segs[0][0]; Wt = float(sum(weights))
    exp = [T * w / Wt for w in weights]
    gap = [segs[i + 1][0] - segs[i][1] for i in range(k - 1)] + [1.0]
    INF = 1e18
    dp = [[INF] * (k + 1) for _ in range(n + 1)]; bk = [[0] * (k + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for i in range(1, n + 1):
        for j in range(i, k - (n - i) + 1):
            best, arg = INF, 0
            for s0 in range(i - 1, j):
                if dp[i - 1][s0] >= INF:
                    continue
                d = segs[j - 1][1] - segs[s0][0]
                c = dp[i - 1][s0] + (d - exp[i - 1]) ** 2 / max(0.5, exp[i - 1]) - 2.5 * gap[j - 1]
                if c < best:
                    best, arg = c, s0
            dp[i][j], bk[i][j] = best, arg
    cuts, j = [], k
    for i in range(n, 0, -1):
        s0 = bk[i][j]; cuts.append((s0, j)); j = s0
    cuts.reverse()
    return [[segs[a][0], segs[b - 1][1]] for a, b in cuts]


def prepara_voz(voz, work, rid, nfr):
    raw = dur_of(voz)
    tempo = max(1.0, min(1.25, raw / (DUR - 3.0)))
    vr = os.path.join(work, rid + "_voz_final.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voz, "-af", f"atempo={tempo:.4f}", "-ar", "44100", vr], check=True)
    segs, vdur = speech_segments(vr)
    if len(segs) < nfr * 0.6:  # piso de ruido mais alto: tenta limiar menos sensivel
        segs, vdur = speech_segments(vr, -30)
    if vdur > DUR - 1.2 or vdur < 50 or len(segs) < nfr * 0.6:
        sys.exit(f"ERRO VOZ: voz final {vdur:.1f}s, {len(segs)} trechos para {nfr} frases")
    print(f"voz bruta {raw:.1f}s, tempo {tempo:.3f}, final {vdur:.1f}s, {len(segs)} trechos")
    return vr, segs, vdur


# ---------------- legendas ----------------
def chunks_da_frase(texto, t0, t1, maxc=22, maxw=4):
    words = texto.upper().split()
    wts = [len(w) + 1.5 for w in words]
    tot = sum(wts); acc = t0; times = []
    for w in wts:
        d = (t1 - t0) * w / tot; times.append((acc, acc + d)); acc += d
    out, cur = [], []
    for i, w in enumerate(words):
        if cur and (len(" ".join(words[j] for j in cur + [i])) > maxc or len(cur) >= maxw):
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    res = []
    for c in out:
        res.append({"t0": times[c[0]][0], "t1": times[c[-1]][1], "words": [(words[i], times[i][0], times[i][1]) for i in c]})
    return res


_fcache = {}


def font(path, size):
    k = (path, size)
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(path, size)
    return _fcache[k]


def draw_caption(img, chunk, t, size=54):
    d = ImageDraw.Draw(img)
    f = font(F_BLACK, size)
    sp = f.getlength(" ")
    ws = chunk["words"]
    widths = [f.getlength(w) for w, _, _ in ws]
    total = sum(widths) + sp * (len(ws) - 1)
    # pop curto na entrada do bloco
    age = t - chunk["t0"]
    x = W / 2 - total / 2
    y = CAP_Y - (6 if age < 0.08 else 0)
    for (w, a, b), wd in zip(ws, widths):
        col = YEL if a <= t < b + 0.05 else WHITE
        d.text((x + 3, y + 5), w, font=f, fill=(0, 0, 0), anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0))
        d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0))
        x += wd + sp


def draw_small(img, text, y, size=26, alpha=200):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((W / 2, y), text, font=font(F_XB, size), fill=(255, 255, 255, alpha), anchor="mm",
           stroke_width=3, stroke_fill=(0, 0, 0, alpha))
    img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"))


# ---------------- imagens ----------------
class Cena:
    def __init__(self, c, pasta):
        self.im = Image.open(os.path.join(pasta, c["img"])).convert("RGB")
        iw, ih = self.im.size
        # REGRA 9:16: so imagem vertical (largura/altura <= 0.85) ocupa a tela cheia.
        # Horizontal ou quadrada entra inteira, com fundo da propria imagem preenchendo a tela.
        self.mode = "cover" if iw / ih <= 0.85 else "fit"
        self.focus = c.get("focus", [0.5, 0.5]) if self.mode == "cover" else c.get("focus_fit", [0.5, 0.5])
        self.zoom = c.get("zoom", [1.0, 1.1])
        if self.mode == "cover":
            self.zoom = [max(1.0, z) for z in self.zoom]
        else:
            self.zoom = [min(z, 1.12) for z in self.zoom]
        if self.mode == "fit":
            self.bg = fundo(self.im)

    def frame(self, u, punch):
        """u: progresso 0..1 dentro da cena; punch: fator extra de zoom do corte."""
        z = (self.zoom[0] + (self.zoom[1] - self.zoom[0]) * ease(u)) * punch
        iw, ih = self.im.size
        fx, fy = self.focus
        if self.mode == "cover":
            s = max(W / iw, H / ih) * z
            vw, vh = W / s, H / s
            cx = min(max(fx * iw, vw / 2), iw - vw / 2)
            cy = min(max(fy * ih, vh / 2), ih - vh / 2)
            return self.im.resize((W, H), Image.BILINEAR, box=(cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2))
        out = self.bg.copy()
        s = min(W / iw, 1250 / ih) * z
        dw, dh = iw * s, ih * s
        # parte visivel (a imagem pode passar da largura quando da zoom)
        cx, cy = fx * dw, fy * dh
        left = W / 2 - cx + (cx - dw / 2) * 0  # foco puxa o centro devagar
        ox = W / 2 - dw / 2 - (fx - 0.5) * dw * (z - 1)
        oy = 900 - dh / 2 - (fy - 0.5) * dh * (z - 1)
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(W, ox + dw), min(H, oy + dh)
        box = ((x0 - ox) / s, (y0 - oy) / s, (x1 - ox) / s, (y1 - oy) / s)
        part = self.im.resize((int(x1 - x0), int(y1 - y0)), Image.BILINEAR, box=box)
        out.paste(part, (int(x0), int(y0)))
        return out


def fundo(im):
    """Fundo 9:16 feito da propria imagem: ampliada, desfocada e com brilho controlado
    (nunca preto nem branco chapado)."""
    iw, ih = im.size
    s = max(W / iw, H / ih) * 1.15
    bw, bh = int(iw * s), int(ih * s)
    bg = im.resize((bw, bh), Image.BILINEAR)
    bg = bg.crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
    bg = bg.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    a = np.asarray(bg, dtype=np.float32)
    lum = float((a @ np.array([0.299, 0.587, 0.114], np.float32)).mean())
    alvo = min(max(lum, 85.0), 150.0)
    a = a * (alvo / max(lum, 1.0))
    # se a imagem for quase sem cor (papel, preto e branco), tinge de leve com a cor media da foto
    sat = float(np.abs(a - a.mean(axis=2, keepdims=True)).mean())
    if sat < 12:
        media = np.asarray(im.resize((1, 1), Image.BILINEAR), np.float32).reshape(3)
        tom = np.array([0.55, 0.42, 0.95], np.float32) * 255 if media.std() < 8 else media
        a = a * 0.8 + tom * 0.2 * (alvo / 128.0)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def ease(u):
    return u * u * (3 - 2 * u)


def vinheta():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    v = np.clip(1.08 - 0.55 * r ** 2.2, 0.35, 1.0)
    return v[..., None].astype(np.float32)


# ---------------- montagem ----------------
def monta(rot_path, voz, pasta, saida, preview=None):
    r = json.load(open(rot_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(rot_path))
    work = os.path.dirname(os.path.abspath(saida)) or "."
    fr = r["frases"]
    vr, segs, vdur = prepara_voz(voz, work, r["id"], len(fr))
    blocks = align(segs, len(fr), [max(8, len(f["fala"])) for f in fr])
    blocks = [[a + DELAY, b + DELAY] for a, b in blocks]
    # legendas
    chunks = []
    for i, (f, (a, b)) in enumerate(zip(fr, blocks)):
        chunks += chunks_da_frase(f.get("tela", f["fala"]), a, b)
    for i in range(len(chunks) - 1):  # segura o bloco na tela ate o proximo
        chunks[i]["show1"] = min(chunks[i]["t1"] + 0.35, chunks[i + 1]["t0"])
    chunks[-1]["show1"] = chunks[-1]["t1"] + 0.8
    # cenas: comecam junto com a frase; varias cenas na mesma frase dividem o tempo
    cenas = r["cenas"]
    starts = []
    for i, c in enumerate(cenas):
        fi = c["frase"]
        a = 0.0 if fi == 0 else blocks[fi][0] - 0.05
        b = blocks[fi][1]
        irmas = [j for j, cc in enumerate(cenas) if cc["frase"] == fi]
        k = irmas.index(i)
        starts.append(a + (b - a) * k / len(irmas) if k else a)
    starts[0] = 0.0
    ends = starts[1:] + [DUR]
    objs = [Cena(c, pasta) for c in cenas]
    vin = vinheta()
    end_voice = blocks[-1][1]

    def render(t):
        si = max(i for i, s in enumerate(starts) if s <= t)
        u = (t - starts[si]) / max(0.1, ends[si] - starts[si])
        dt = t - starts[si]
        punch = 1.0 + 0.06 * max(0.0, 1 - dt / 0.22) ** 2 if si > 0 else 1.0
        img = objs[si].frame(u, punch)
        a = np.asarray(img, dtype=np.float32) * vin
        if si > 0 and dt < 0.12:  # flash curtinho do corte
            a = a + (255 - a) * 0.22 * (1 - dt / 0.12)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        for c in chunks:
            if c["t0"] <= t < c["show1"]:
                draw_caption(img, c, t)
                break
        if t > end_voice + 0.3:
            draw_small(img, r.get("creditos", ""), CAP_Y + 110, 24, 190)
        return img

    if preview:
        for t in preview:
            render(t).save(os.path.join(work, f"prev_{t:05.1f}.png"))
        print("preview ok")
        return

    # audio: voz + trilha com ducking
    mus = os.path.join(base, r["musica"])
    mix = os.path.join(work, r["id"] + "_mix.m4a")
    ms = float(r.get("musica_inicio", 0))
    fc = (f"[0:a]adelay={int(DELAY*1000)}|{int(DELAY*1000)},apad,atrim=0:{DUR},loudnorm=I=-16:LRA=9,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[v][sc];"
          f"[1:a]atrim={ms}:{ms+DUR},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,loudnorm=I=-27:LRA=6,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
          f"afade=t=in:d=1.5,afade=t=out:st={DUR-2.5}:d=2.5[m];"
          f"[m][sc]sidechaincompress=threshold=0.025:ratio=6:attack=25:release=450[md];"
          f"[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vr, "-i", mus, "-filter_complex", fc, "-map", "[out]",
                    "-t", str(DUR), "-ar", "44100", "-c:a", "aac", "-b:a", "192k", mix], check=True)

    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                          "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
                          "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        p.stdin.write(render(k / FPS).tobytes())
        if k % 300 == 0:
            print(f"  quadro {k}/{n}", flush=True)
    p.stdin.close(); p.wait()
    # capa
    capa = saida.rsplit(".", 1)[0] + "_capa.png"
    render(1.2).save(capa)
    d = dur_of(saida)
    print(f"OK {saida} {d:.1f}s | capa {capa}")


if __name__ == "__main__":
    a = sys.argv[1:]
    prev = None
    if "--preview" in a:
        i = a.index("--preview"); prev = [float(x) for x in a[i + 1].split(",")]; del a[i:i + 2]
    monta(a[0], a[1], a[2], a[3], prev)

// ============================== FILM ==============================
// "A vida de Jesus em 15 segundos": one story, five looks (STYLE). Same words, timing, narration and cues in all five,
// so the looks can be compared side by side. Visual ID of @sabia_que_na_biblia: cream window with faded top and bottom,
// handle + "VOCÊ SABIA QUE NA BÍBLIA..." + ochre rule on top, Cormorant Garamond titles, Lora labels, end cover card.
// Everything is drawn in a 1080x1920 design space (scaled to the render size).
const STYLE = '__STYLE__';
const STYLE_NAMES = { 'realismo': 'Realismo cinematografico', 'livro-pastel': 'Livro ilustrado pastel',
  'aguada-nanquim': 'Aguada de nanquim', 'comercial-premium': 'Comercial premium', 'colagem-papel': 'Colagem de papel' };
const TITLE = 'A vida de Jesus - ' + (STYLE_NAMES[STYLE] || STYLE);
const PURPOSE = 'cinematic';
const LOOKS = {
  'realismo': { grade: 'contrast(1.08) saturate(0.95)', bloom: 0.3, texture: null, vignette: 0.45, grain: 0.05, grainHold: 1, hold: 24, line: 0, steps: 0,
    palette: { bg: '#0b1220', ink: '#f3e6cf', accent: '#e8b363', dim: '#1c2a3a' } },
  'livro-pastel': { grade: 'saturate(0.95) brightness(1.02)', bloom: 0.05, texture: 'paper', vignette: 0.1, grain: 0.02, grainHold: Infinity, hold: 24, line: 0.002, steps: 0,
    palette: { bg: '#f8e8ce', ink: '#4a3a2a', accent: '#b0843e', dim: '#c9d4c0' } },
  'aguada-nanquim': { grade: 'contrast(1.04)', bloom: 0, texture: 'paper', vignette: 0.16, grain: 0.035, grainHold: Infinity, hold: 12, line: 0.003, steps: 0,
    palette: { bg: '#f4e9d4', ink: '#1d1915', accent: '#a8402e', dim: '#8c8475' } },
  'comercial-premium': { grade: 'contrast(1.05) saturate(1.05)', bloom: 0.14, texture: null, vignette: 0.08, grain: 0.012, grainHold: 1, hold: 24, line: 0, steps: 0,
    palette: { bg: '#f6ecdc', ink: '#2b2118', accent: '#b0843e', dim: '#e3d2b4' } },
  'colagem-papel': { grade: 'contrast(1.03)', bloom: 0, texture: 'paper', vignette: 0.1, grain: 0.04, grainHold: Infinity, hold: 12, line: 0.0015, steps: 2,
    palette: { bg: '#f3e3c6', ink: '#3a2c1f', accent: '#b8643e', dim: '#7d95a8' } },
};
const STOCK_LOOKS = ['cinematic-realistic', 'anime-cel', 'pastel-storybook', 'claymation', 'papercut-collage',
                     'retro-synthwave-vhs', 'glossy-commercial', 'handmade-ink'];
const LOOK_ID = new URLSearchParams(location.search).get('look') || STYLE;
const LOOK = LOOKS[LOOK_ID] ?? LOOKS['livro-pastel'];
const FINISH = { shutter: null, weave: 0, tone: LOOK_ID === 'realismo' ? { lift: 0.035, knee: 0.72, contrast: 0.12, split: 0.02 } : null };
const FPS = 24;
const DURATION = 15;
const BPM = 80;                             // one bar = 3 s: the harmony changes with the story beats
const BEAT0 = 0;
const beat = (n) => BEAT0 + n * 60 / BPM, bar = (n) => beat(4 * n);
const OWN_MUSIC = null;
const INSTRUMENTS = [];
const CAST = {};
const FORMULAS = {};
const PALETTE = { ...LOOK.palette };
const TYPE = {
  lang: 'pt',
  roles: {
    display: { family: 'Cormorant Garamond', files: { var: 'fonts/Cormorant.ttf' }, axes: { wght: [300, 700] } },
    text: { family: 'Lora', files: { var: 'fonts/Lora.ttf' }, axes: { wght: [400, 700] } },
    mono: null,
  },
  check: { strings: { display: ['A vida de Jesus', 'JESUS', 'manjedoura Nazaré águas'], text: ['VOCÊ SABIA QUE NA BÍBLIA...', '@sabia_que_na_biblia'] }, sizes: { text: 0.039 } },
};

const CUES = { manger: 0, carpenter: 3.0, sea: 5.9, cross: 9.3, rise: 11.5, name: 12.7, cover: 13.7, end: DURATION };
// Narration (Kokoro pm_santa, the channel's voice): measured WAV lengths.
const VO = [
  { id: 'VO1', at: 0.25, dur: 2.35 }, { id: 'VO2', at: 3.15, dur: 2.33 }, { id: 'VO3', at: 6.0, dur: 3.07 },
  { id: 'VO4', at: 9.4, dur: 3.01 }, { id: 'VO5', at: 12.85, dur: 1.56 },
];
const CAPTIONS = null;
const CAPTION_STYLE = { role: 'display', accentRole: 'display', size: 0.062, caps: false, ink: PALETTE.ink, hi: PALETTE.ink, accent: PALETTE.accent, punch: 0.07 };

// ---------- the style sheet: colours by role, and how each look lays a shape ----------
const ST = {
  'realismo': { band: '#0b1220', text: '#f3e6cf', sub: '#e8b363', handle: '#f3e6cf', label: '#e8b363',
    sky: ['#05080f', '#13243a', '#3b3a4a'], far: '#1a2433', mid: '#121a26', near: '#0a0f17', fig: '#151a22', figAcc: '#2a2f3a',
    prop: '#1c1712', wood: '#3a2a1c', water: '#0f2236', water2: '#1d3c57', stone: '#1b1e24', glow: '#ffd58a', light: '#ffcf7a', sun: '#ffe3a6' },
  'livro-pastel': { band: '#f8e8ce', text: '#4a3a2a', sub: '#b0843e', handle: '#4a3a2a', label: '#b0843e',
    sky: ['#f8e8ce', '#f4dcc0', '#e9cfb5'], far: '#c9d4c0', mid: '#a9bba0', near: '#8ea586', fig: '#f6efe3', skin: '#e8b98f', figAcc: '#7d95a8',
    prop: '#d9b48a', wood: '#c99a6a', water: '#a8c1cf', water2: '#cfe0e6', stone: '#d8ccb8', glow: '#ffe7a8', light: '#ffe2a0', sun: '#f6c978' },
  'aguada-nanquim': { band: '#f4e9d4', text: '#1d1915', sub: '#a8402e', handle: '#1d1915', label: '#a8402e',
    sky: ['#f4e9d4', '#efe2ca', '#e8d8bd'], far: 'rgba(29,25,21,0.18)', mid: 'rgba(29,25,21,0.38)', near: 'rgba(29,25,21,0.62)', fig: 'rgba(22,19,15,0.88)', skin: 'rgba(22,19,15,0.8)', figAcc: 'rgba(22,19,15,0.55)',
    prop: 'rgba(22,19,15,0.75)', wood: 'rgba(60,40,25,0.7)', water: 'rgba(29,25,21,0.28)', water2: 'rgba(29,25,21,0.14)', stone: 'rgba(29,25,21,0.5)', glow: 'rgba(168,64,46,0.9)', light: '#a8402e', sun: '#b3452f' },
  'comercial-premium': { band: '#f6ecdc', text: '#2b2118', sub: '#b0843e', handle: '#2b2118', label: '#b0843e',
    sky: ['#fbf4e8', '#f1e2c8', '#e6cfa8'], far: '#e3cfae', mid: '#d4b98f', near: '#c3a275', fig: '#f7f0e4', skin: '#d9a77c', figAcc: '#b0843e',
    prop: '#c8a06b', wood: '#b88a55', water: '#8fb0c4', water2: '#cfe1ea', stone: '#e8dcc6', glow: '#fff1cc', light: '#ffe6a8', sun: '#f2c46b' },
  'colagem-papel': { band: '#f3e3c6', text: '#3a2c1f', sub: '#b8643e', handle: '#3a2c1f', label: '#b8643e',
    sky: ['#f3e3c6', '#ecd4ad', '#e3c596'], far: '#9bb0a0', mid: '#5c6e54', near: '#2f4a3a', fig: '#f7ecd8', skin: '#d69a6a', figAcc: '#b8643e',
    prop: '#c98a4e', wood: '#a86b3c', water: '#7d95a8', water2: '#a9bccb', stone: '#cbb89a', glow: '#f6d27a', light: '#f6d27a', sun: '#e7a24a' },
}[LOOK_ID] || {};

// ---------- shapes: point lists, so every look can lay them its own way ----------
const P = {
  rect: (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]],
  ellipse: (cx, cy, rx, ry, n = 40, a0 = 0, a1 = TAU) => Array.from({ length: n }, (_, i) => { const a = a0 + (a1 - a0) * i / (a1 === TAU ? n : n - 1); return [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]; }),
  hills: (y, amp, seed, freq = 1) => { const pts = [[-60, 2000]]; for (let x = -60; x <= 1140; x += 30) pts.push([x, y - amp * (0.55 * Math.sin(x / 1080 * TAU * freq + seed) + 0.45 * Math.sin(x / 1080 * TAU * freq * 2.3 + seed * 1.7))]); pts.push([1140, 2000]); return pts; },
  waves: (y, amp, ph, len = 180) => { const pts = [[-80, 2000]]; for (let x = -80; x <= 1160; x += 20) pts.push([x, y + amp * Math.sin(x / len * TAU + ph) + amp * 0.4 * Math.sin(x / (len * 0.43) * TAU - ph * 1.3)]); pts.push([1160, 2000]); return pts; },
  rot: (pts, cx, cy, a) => pts.map(([x, y]) => [cx + (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), cy + (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a)]),
  star: (cx, cy, r, inner = 0.22) => Array.from({ length: 8 }, (_, i) => { const a = -Math.PI / 2 + i * Math.PI / 4, rr = i % 2 ? r * inner : r * (i % 4 === 0 ? 1.35 : 1); return [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]; }),
};
// A robed figure, feet at (x, y), h tall. arms: 'down' | 'open' | 'reach' | 'work'. Returns [robe, head, (veil)].
function figure(x, y, h, o = {}) {
  const sh = y - h * 0.8, hem = y, w = h * (o.kneel ? 0.5 : 0.36), hr = h * 0.085, f = o.face || 1;
  const robe = [[x - w * 0.22, sh], [x + w * 0.22, sh]];
  const arm = o.arms || 'down';
  if (arm === 'open') robe.push([x + h * 0.42, sh + h * 0.02], [x + h * 0.44, sh + h * 0.09], [x + w * 0.3, sh + h * 0.16]);
  else if (arm === 'reach') robe.push([x + f * h * 0.38, sh - h * 0.06], [x + f * h * 0.4, sh + 0.02 * h], [x + w * 0.3, sh + h * 0.14]);
  else if (arm === 'work') robe.push([x + f * h * 0.3, sh + h * 0.2], [x + f * h * 0.3, sh + h * 0.27], [x + w * 0.32, sh + h * 0.3]);
  robe.push([x + w * 0.5, hem - h * 0.05], [x + w * 0.56, hem], [x - w * 0.56, hem], [x - w * 0.5, hem - h * 0.05]);
  if (arm === 'open') robe.push([x - w * 0.3, sh + h * 0.16], [x - h * 0.44, sh + h * 0.09], [x - h * 0.42, sh + h * 0.02]);
  else if (arm === 'reach' && o.both) robe.push([x - w * 0.3, sh + h * 0.14], [x - f * h * 0.4, sh + 0.02 * h], [x - f * h * 0.38, sh - h * 0.06]);
  const head = P.ellipse(x + f * h * 0.01, sh - hr * 0.95, hr * 0.92, hr, 28);
  const out = [{ pts: robe, role: 'fig' }, { pts: head, role: 'skin' }];
  if (o.veil) out.push({ pts: [[x - hr * 1.25, sh - hr * 0.6], [x - hr * 0.9, sh - hr * 2.1], [x + hr * 0.9, sh - hr * 2.1], [x + hr * 1.3, sh - hr * 0.6], [x + w * 0.3, sh + h * 0.25], [x - w * 0.3, sh + h * 0.25]], role: 'figAcc' });
  if (o.sash) out.push({ pts: [[x - w * 0.24, sh + h * 0.02], [x - w * 0.1, sh], [x + w * 0.36, hem - h * 0.1], [x + w * 0.2, hem - h * 0.06]], role: 'figAcc' });
  return out;
}

// ---------- how each look lays a shape ----------
function jitter(pts, amt, salt) {            // a torn paper / wet brush edge, seeded, steady for the whole shot
  const out = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    const segs = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 26));
    for (let s = 0; s < segs; s++) {
      const k = s / segs, n = hash1(salt * 131 + i * 17 + s) - 0.5, m = hash1(salt * 71 + i * 29 + s + 0.5) - 0.5;
      out.push([lerp(a[0], b[0], k) + n * amt, lerp(a[1], b[1], k) + m * amt]);
    }
  }
  return out;
}
function tracePath(g, pts, smooth) {
  g.beginPath();
  if (!smooth || pts.length < 9) { g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.closePath(); return; }
  const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  let m = mid(pts[pts.length - 1], pts[0]); g.moveTo(m[0], m[1]);
  for (let i = 0; i < pts.length; i++) { const n = mid(pts[i], pts[(i + 1) % pts.length]); g.quadraticCurveTo(pts[i][0], pts[i][1], n[0], n[1]); }
  g.closePath();
}
function bbox(pts) { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of pts) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); } return [x0, y0, x1, y1]; }
function roleColor(role) { return role === 'skin' ? (ST.skin || ST.fig) : (ST[role] || ST.mid); }
// light: { x, y, r } in design space: the scene's key light, used for rims (realism), highlights (premium)
function lay(g, sh, i, light, t) {
  const col = roleColor(sh.role), z = sh.z ?? 0.5;
  if (LOOK_ID === 'realismo') {
    const c = sh.role === 'skin' ? '#2a211b' : col;
    tracePath(g, sh.pts, true); g.fillStyle = c; g.fill();
    if (light && sh.role !== 'glow') {            // rim light: the key light grazing the edge that faces it
      g.save(); tracePath(g, sh.pts, true); g.clip();
      const [x0, y0, x1, y1] = bbox(sh.pts), dx = Math.sign(light.x - (x0 + x1) / 2) * 10, dy = Math.sign(light.y - (y0 + y1) / 2) * 10;
      g.translate(-dx * 1.2, -dy * 1.2); tracePath(g, sh.pts, true); g.restore();
      g.save(); tracePath(g, sh.pts, true); g.clip();
      const gr = g.createRadialGradient(light.x, light.y, 0, light.x, light.y, light.r);
      gr.addColorStop(0, 'rgba(255,200,120,0.55)'); gr.addColorStop(0.5, 'rgba(255,170,90,0.16)'); gr.addColorStop(1, 'rgba(255,160,80,0)');
      g.globalCompositeOperation = 'lighter'; g.fillStyle = gr; g.fillRect(x0 - 20, y0 - 20, x1 - x0 + 40, y1 - y0 + 40);
      g.lineWidth = 5; g.strokeStyle = 'rgba(255,205,140,0.35)'; g.stroke();
      g.restore();
    }
  } else if (LOOK_ID === 'livro-pastel') {
    tracePath(g, sh.pts, true); g.fillStyle = col; g.fill();
    g.save(); g.clip(); const [x0, y0, x1, y1] = bbox(sh.pts);
    const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, 'rgba(255,255,255,0.22)'); gr.addColorStop(1, 'rgba(120,80,60,0.10)');
    g.fillStyle = gr; g.fillRect(x0, y0, x1 - x0, y1 - y0); g.restore();
    if (z < 0.8) { g.lineJoin = 'round'; g.lineWidth = 3.5; g.strokeStyle = 'rgba(74,58,42,0.55)'; tracePath(g, sh.pts, true); g.stroke(); }
  } else if (LOOK_ID === 'aguada-nanquim') {
    const blur = z * 10;
    const p = jitter(sh.pts, 5 + z * 6, i + 3);
    g.save(); g.filter = `blur(${(blur + 1.5).toFixed(1)}px)`;
    tracePath(g, p, true); g.fillStyle = col; g.fill();
    g.globalAlpha = 0.35; g.filter = `blur(${(blur + 8).toFixed(1)}px)`; tracePath(g, p, true); g.fill();   // the wash bleeding into the paper
    g.restore();
    if (z < 0.6 && sh.role !== 'water' && sh.role !== 'water2') { g.save(); g.lineJoin = 'round'; g.lineWidth = 3 + (1 - z) * 3; g.strokeStyle = 'rgba(22,19,15,0.55)'; g.filter = 'blur(0.6px)'; tracePath(g, jitter(sh.pts, 3, i + 9), true); g.stroke(); g.restore(); }
  } else if (LOOK_ID === 'comercial-premium') {
    const [x0, y0, x1, y1] = bbox(sh.pts);
    g.save();
    if (z < 0.7) { g.shadowColor = 'rgba(70,45,20,0.28)'; g.shadowBlur = 40; g.shadowOffsetY = 18; }
    const gr = g.createLinearGradient(x0, y0, x1 * 0.2 + x0 * 0.8, y1);
    gr.addColorStop(0, shade(col, 0.68)); gr.addColorStop(0.55, col); gr.addColorStop(1, shade(col, 0.34));
    tracePath(g, sh.pts, true); g.fillStyle = gr; g.fill(); g.restore();
    if (z < 0.7 && sh.role !== 'water') lightSweep(g, x0, y0, x1 - x0, y1 - y0, ((t * 0.35 + i * 0.13) % 1.6) / 1.6,
      { clip: (g) => tracePath(g, sh.pts, true), angle: 20, width: 0.25, strength: 0.35 });
  } else {                                        // colagem-papel
    const p = jitter(sh.pts, 4.5, i + 11);
    g.save(); g.shadowColor = 'rgba(40,25,10,0.35)'; g.shadowBlur = 10; g.shadowOffsetX = 6; g.shadowOffsetY = 9;
    tracePath(g, p, false); g.fillStyle = col; g.fill(); g.restore();
    g.save(); tracePath(g, p, false); g.clip();     // paper fibre and a torn white core along the edge
    g.lineWidth = 7; g.strokeStyle = 'rgba(255,250,238,0.35)'; g.stroke(); g.restore();
  }
}
function skyOf(g, k, warm = 0) {
  const gr = g.createLinearGradient(0, 0, 0, 1920);
  gr.addColorStop(0, ST.sky[0]); gr.addColorStop(0.55, ST.sky[1]); gr.addColorStop(1, warm ? ST.light : ST.sky[2]);
  g.fillStyle = gr; g.fillRect(-100, -100, 1280, 2120);
  if (LOOK_ID === 'aguada-nanquim') {               // soft grey washes across the paper
    g.save(); g.filter = 'blur(40px)'; g.fillStyle = 'rgba(29,25,21,0.07)';
    g.beginPath(); g.ellipse(300, 700, 500, 160, -0.2, 0, TAU); g.fill(); g.beginPath(); g.ellipse(800, 1100, 420, 120, 0.15, 0, TAU); g.fill(); g.restore();
  }
}
function glowAt(g, x, y, r, a = 1) {
  g.save(); g.globalCompositeOperation = LOOK_ID === 'realismo' ? 'lighter' : 'source-over';
  const gr = g.createRadialGradient(x, y, 0, x, y, r), c = ST.glow;
  const rgba = (al) => { if (c.startsWith('rgba')) return c.replace(/[\d.]+\)$/, `${al})`); const n = parseInt(c.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${al})`; };
  gr.addColorStop(0, rgba(0.95 * a)); gr.addColorStop(0.25, rgba(0.45 * a)); gr.addColorStop(1, rgba(0));
  g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore();
}
function rays(g, x, y, t, a = 1, spread = 0.9) {   // god rays: realism and premium; a soft fan elsewhere
  g.save(); g.globalCompositeOperation = LOOK_ID === 'realismo' ? 'lighter' : 'source-over';
  g.filter = `blur(${LOOK_ID === 'aguada-nanquim' ? 10 : 18}px)`;
  for (let i = 0; i < 9; i++) {
    const ang = Math.PI / 2 + (i - 4) * 0.13 * spread + 0.03 * Math.sin(t * 0.6 + i), L = 1500, wd = 40 + 30 * hash1(i);
    const al = a * (LOOK_ID === 'realismo' ? 0.16 : 0.1) * (0.6 + 0.4 * Math.sin(t * 0.9 + i * 1.7));
    g.fillStyle = LOOK_ID === 'aguada-nanquim' ? `rgba(168,64,46,${al * 0.6})` : `rgba(255,220,150,${al})`;
    g.beginPath(); g.moveTo(x - 8, y); g.lineTo(x + 8, y); g.lineTo(x + Math.cos(ang) * L + wd, y + Math.sin(ang) * L); g.lineTo(x + Math.cos(ang) * L - wd, y + Math.sin(ang) * L); g.fill();
  }
  g.restore();
}
function motes(g, t, n, area, salt = 1) {          // dust in the light · sparkles · bokeh · paper flecks
  const r = rng(salt);
  for (let i = 0; i < n; i++) {
    const x0 = area[0] + r() * area[2], y0 = area[1] + r() * area[3], sp = 8 + r() * 20, ph = r() * TAU, s = 2 + r() * 4;
    const x = x0 + 14 * Math.sin(t * 0.4 + ph), y = y0 - ((t * sp) % 160);
    const a = 0.35 + 0.35 * Math.sin(t * 1.3 + ph);
    if (LOOK_ID === 'realismo') { g.fillStyle = `rgba(255,222,160,${a})`; g.beginPath(); g.arc(x, y, s * 0.6, 0, TAU); g.fill(); }
    else if (LOOK_ID === 'livro-pastel') { g.fillStyle = `rgba(246,201,120,${a + 0.2})`; fillShape(g, P.star(x, y, s * 2.2, 0.35), g.fillStyle, 1); }
    else if (LOOK_ID === 'comercial-premium') { g.save(); g.filter = 'blur(6px)'; g.fillStyle = `rgba(255,236,190,${a * 0.6})`; g.beginPath(); g.arc(x, y, s * 4, 0, TAU); g.fill(); g.restore(); }
    else if (LOOK_ID === 'colagem-papel') { g.fillStyle = ['#b8643e', '#f6d27a', '#7d95a8'][i % 3]; g.save(); g.translate(x0, y0 + 6 * Math.sin(Math.floor(t * 12) * 0.9 + ph)); g.rotate(ph); g.fillRect(-s, -s * 0.6, s * 2.2, s * 1.2); g.restore(); }
  }
}
// camera: a slow push with parallax; z 0 = near (moves most), 1 = far
function withCam(g, cam, k, z, fn) {
  const e = EASE[cam.e || 'inOut'](k), s = lerp(cam.s0, cam.s1, e), px = lerp(cam.x0, cam.x1, e), py = lerp(cam.y0 || 0, cam.y1 || 0, e);
  const f = 1 - z * 0.65;
  g.save(); g.translate(540 + px * f, 1000 + py * f); g.scale(1 + (s - 1) * f, 1 + (s - 1) * f); g.translate(-540, -1000); fn(g); g.restore();
}
function layAll(g, shapes, light, t, z) { shapes.forEach((sh, i) => { sh.z ??= z; lay(g, sh, i + Math.round(z * 50), light, t); }); }
const D = (g, S) => g.scale(S.W / 1080, S.H / 1920);   // design space

// ---------- the scenes (same story, same beats in every look) ----------
function mangerNight(g, k, t, S) {                 // a star over the stable; the light falls on the manger
  D(g, S); const cam = { s0: 1.3, s1: 1.0, x0: 90, x1: -10, y0: 60, y1: 0, e: 'out' };
  const L = { x: 560, y: 1090, r: 520 };
  skyOf(g, k);
  withCam(g, cam, k, 1, (g) => {
    const st = rng(4); for (let i = 0; i < 70; i++) { const x = st() * 1080, y = 380 + st() * 600, a = 0.4 + 0.5 * Math.sin(t * 2 + i); if (LOOK_ID !== 'comercial-premium') { g.fillStyle = LOOK_ID === 'realismo' ? `rgba(255,240,210,${a})` : `rgba(176,132,62,${a * 0.5})`; g.fillRect(x, y, 3, 3); } }
    const sy = 470 + 10 * Math.sin(t); glowAt(g, 720, sy, 180 + 30 * Math.sin(t * 2), 1);
    layAll(g, [{ pts: P.star(720, sy, 42 + 4 * Math.sin(t * 3)), role: 'glow', z: 0.2 }], null, t, 0.9);
    layAll(g, [{ pts: P.hills(1130, 70, 1.2, 0.8), role: 'far' }], L, t, 1);
  });
  withCam(g, cam, k, 0.5, (g) => {
    rays(g, 720, 470, t, 0.8, 0.7);
    layAll(g, [{ pts: P.hills(1260, 50, 3.1, 1.1), role: 'mid' }], L, t, 0.6);
    const stable = [
      { pts: [[250, 1250], [250, 900], [830, 900], [830, 1250]], role: 'stone' },
      { pts: [[200, 920], [540, 700], [880, 920], [860, 950], [540, 745], [220, 950]], role: 'wood' },
      { pts: P.rect(270, 930, 24, 330), role: 'wood' }, { pts: P.rect(786, 930, 24, 330), role: 'wood' },
    ];
    layAll(g, stable, L, t, 0.45);
  });
  withCam(g, cam, k, 0.1, (g) => {
    glowAt(g, 560, 1140, 300, 0.9);
    const manger = [
      { pts: [[440, 1130], [680, 1130], [650, 1210], [470, 1210]], role: 'wood' },
      { pts: P.rot(P.rect(455, 1190, 14, 110), 462, 1190, 0.35), role: 'wood' }, { pts: P.rot(P.rect(650, 1190, 14, 110), 657, 1190, -0.35), role: 'wood' },
      { pts: P.ellipse(560, 1118, 80, 26), role: 'prop' },
      { pts: P.ellipse(560, 1100, 54, 22), role: 'fig' }, { pts: P.ellipse(510, 1092, 19, 18), role: 'skin' },
    ];
    layAll(g, manger, L, t, 0.15);
    layAll(g, figure(350, 1330, 330, { kneel: true, veil: true, face: 1 }), L, t, 0.1);                 // Mary
    layAll(g, figure(790, 1340, 400, { arms: 'down', face: -1, sash: true }), L, t, 0.1);               // Joseph
    layAll(g, [{ pts: P.hills(1420, 30, 5.2, 1.4), role: 'near' }], L, t, 0.05);
    motes(g, t, 28, [200, 700, 700, 700], 7);
  });
}
function carpenter(g, k, t, S) {                   // Nazareth: a young carpenter at the bench, a hammer falling on the beat
  D(g, S); const cam = { s0: 1.0, s1: 1.18, x0: 60, x1: -40, e: 'out' };
  const L = { x: 880, y: 620, r: 900 };
  skyOf(g, k, 1);
  withCam(g, cam, k, 1, (g) => {
    glowAt(g, 880, 620, 260, 0.7); layAll(g, [{ pts: P.ellipse(880, 620, 70, 70), role: 'sun', z: 0.9 }], null, t, 0.95);
    layAll(g, [{ pts: P.hills(1050, 90, 0.4, 0.7), role: 'far' }], L, t, 1);
    const houses = []; for (let i = 0; i < 6; i++) { const x = 90 + i * 160, h = 90 + 50 * hash1(i + 3); houses.push({ pts: P.rect(x, 1040 - h, 120, h + 40), role: 'stone' }); }
    layAll(g, houses, L, t, 0.85);
  });
  withCam(g, cam, k, 0.35, (g) => {
    rays(g, 880, 620, t, 0.55, 1.1);
    layAll(g, [{ pts: P.hills(1250, 30, 2.2, 1.0), role: 'mid' }], L, t, 0.5);
  });
  withCam(g, cam, k, 0.05, (g) => {
    const tap = Math.max(0, Math.sin((t - CUES.carpenter) * TAU / (60 / BPM)));    // the hammer keeps the beat
    layAll(g, figure(430, 1380, 470, { arms: 'work', face: 1, sash: true }), L, t, 0.08);
    const bench = [{ pts: P.rect(500, 1210, 420, 34), role: 'wood' }, { pts: P.rect(530, 1240, 26, 150), role: 'wood' }, { pts: P.rect(870, 1240, 26, 150), role: 'wood' },
      { pts: P.rect(560, 1180, 330, 30), role: 'prop' }];
    layAll(g, bench, L, t, 0.1);
    const a = -0.9 + 0.9 * tap, hx = 585, hy = 1120;
    layAll(g, [{ pts: P.rot(P.rect(hx - 6, hy - 10, 12, 120), hx, hy + 100, a), role: 'wood' }, { pts: P.rot(P.rect(hx - 34, hy - 26, 68, 30), hx, hy + 100, a), role: 'stone' }], L, t, 0.05);
    const r = rng(9); g.fillStyle = ST.prop; for (let i = 0; i < 18; i++) { const x = 600 + r() * 300, y = 1170 - ((t * 60 + r() * 200) % 200) * tap; g.globalAlpha = 0.5; g.fillRect(x, y, 5, 3); } g.globalAlpha = 1;
    layAll(g, [{ pts: P.hills(1440, 24, 4.4, 1.3), role: 'near' }], L, t, 0.04);
    motes(g, t, 22, [600, 500, 480, 800], 12);
  });
}
function seaWalk(g, k, t, S) {                     // he walks on the water; the storm calms as he comes
  D(g, S); const cam = { s0: 1.0, s1: 1.2, x0: -60, x1: 50, y0: 0, y1: -40, e: 'out' };
  const calm = EASE.inOut(clamp((t - CUES.sea - 1.2) / 1.8)), storm = 1 - calm;
  const L = { x: 540, y: 560, r: 900 };
  skyOf(g, k);
  withCam(g, cam, k, 1, (g) => {
    glowAt(g, 540, 560, 240 + 160 * calm, 0.4 + 0.6 * calm);
    if (LOOK_ID !== 'comercial-premium') { g.save(); g.filter = 'blur(30px)'; g.fillStyle = LOOK_ID === 'realismo' ? `rgba(8,12,20,${0.75 * storm})` : `rgba(90,90,100,${0.25 * storm})`; g.beginPath(); g.ellipse(540, 600, 700, 240, 0, 0, TAU); g.fill(); g.restore(); }
    rays(g, 540, 560, t, calm, 0.9);
  });
  withCam(g, cam, k, 0.6, (g) => {
    layAll(g, [{ pts: P.waves(1010, 8 + 22 * storm, t * (1 + 2 * storm), 420), role: 'water2' }], L, t, 0.8);
    const bx = 250, by = 1050 + 14 * Math.sin(t * 2.4) * (0.3 + storm);
    layAll(g, [{ pts: [[bx - 120, by], [bx + 120, by], [bx + 80, by + 50], [bx - 85, by + 50]], role: 'wood' }, { pts: P.rect(bx - 4, by - 190, 8, 190), role: 'wood' },
      { pts: [[bx + 6, by - 180], [bx + 110, by - 40], [bx + 6, by - 40]], role: 'stone' }], L, t, 0.55);
  });
  withCam(g, cam, k, 0.2, (g) => {
    layAll(g, [{ pts: P.waves(1180, 10 + 30 * storm, t * (1.3 + 2.5 * storm) + 1, 380), role: 'water' }], L, t, 0.4);
    const wx = 640, wy = 1290 - 6 * Math.sin(t * 1.5);
    glowAt(g, wx, wy - 250, 260, 0.35 + 0.5 * calm);
    layAll(g, figure(wx, wy, 430, { arms: 'reach', both: true, face: -1, sash: true }), L, t, 0.15);
    g.save(); g.globalAlpha = 0.25 + 0.2 * calm; layAll(g, [{ pts: P.ellipse(wx, wy + 8, 130, 16), role: 'glow' }], null, t, 0.1); g.restore();
    layAll(g, [{ pts: P.waves(1400, 8 + 24 * storm, t * (1.6 + 3 * storm) + 2.2, 330), role: 'water' }], L, t, 0.05);
    motes(g, t, 18, [300, 500, 500, 700], 21);
  });
}
function crossHill(g, k, t, S) {                   // three crosses on a hill; the sky darkens
  D(g, S); const cam = { s0: 1.32, s1: 1.02, x0: -50, x1: 0, y0: 90, y1: 0, e: 'out' };
  const L = { x: 540, y: 820, r: 700 };
  skyOf(g, k);
  withCam(g, cam, k, 1, (g) => {
    if (LOOK_ID === 'realismo' || LOOK_ID === 'aguada-nanquim') { g.save(); g.filter = 'blur(40px)'; g.fillStyle = LOOK_ID === 'realismo' ? 'rgba(0,0,0,0.5)' : 'rgba(29,25,21,0.16)'; g.fillRect(-100, 300, 1280, 600); g.restore(); }
    glowAt(g, 540, 820, 340, 0.6);
    for (let i = 0; i < 4; i++) { const cx = ((i * 330 + (t - CUES.cross) * 160) % 1500) - 200; g.save(); g.filter = 'blur(26px)'; g.fillStyle = LOOK_ID === 'realismo' ? 'rgba(0,0,0,0.55)' : LOOK_ID === 'aguada-nanquim' ? 'rgba(29,25,21,0.18)' : 'rgba(90,80,90,0.18)'; g.beginPath(); g.ellipse(cx, 520 + 90 * (i % 2), 230, 70, 0, 0, TAU); g.fill(); g.restore(); }
    layAll(g, [{ pts: P.hills(1150, 60, 2.7, 0.9), role: 'far' }], L, t, 1);
  });
  withCam(g, cam, k, 0.3, (g) => {
    layAll(g, [{ pts: [[-60, 2000], [-60, 1250], [300, 1120], [540, 1050], [780, 1120], [1140, 1250], [1140, 2000]], role: 'mid' }], L, t, 0.5);
    const cross = (x, y, h) => [{ pts: P.rect(x - h * 0.045, y - h, h * 0.09, h), role: 'wood' }, { pts: P.rect(x - h * 0.3, y - h * 0.78, h * 0.6, h * 0.08), role: 'wood' }];
    layAll(g, [...cross(330, 1130, 300), ...cross(750, 1130, 300)], L, t, 0.35);
    layAll(g, cross(540, 1065, 470), L, t, 0.3);
    layAll(g, [{ pts: P.hills(1470, 30, 0.9, 1.2), role: 'near' }], L, t, 0.05);
  });
}
function emptyTomb(g, k, t, S) {                   // the third day: the stone rolled away, the sun comes up out of the tomb
  D(g, S); const cam = { s0: 1.0, s1: 1.22, x0: 40, x1: -20, y0: 0, y1: -40, e: 'out' };
  const burst = EASE.out(clamp((t - CUES.rise + 0.1) / 0.6));
  const L = { x: 600, y: 1060, r: 600 + 400 * burst };
  skyOf(g, k, 1);
  withCam(g, cam, k, 1, (g) => {
    glowAt(g, 820, 700, 300, 0.7); layAll(g, [{ pts: P.ellipse(820, 700 + 40 * (1 - burst), 80, 80), role: 'sun', z: 0.9 }], null, t, 0.95);
    rays(g, 820, 700, t, 0.6 + 0.6 * burst, 1.2);
    layAll(g, [{ pts: P.hills(1130, 70, 4.1, 0.8), role: 'far' }], L, t, 1);
  });
  withCam(g, cam, k, 0.2, (g) => {
    layAll(g, [{ pts: [[80, 1400], [140, 980], [360, 860], [640, 880], [820, 1000], [900, 1400]], role: 'stone' }], L, t, 0.35);
    g.save(); tracePath(g, P.ellipse(560, 1200, 120, 150, 40), true); g.fillStyle = LOOK_ID === 'realismo' ? '#000' : 'rgba(40,30,20,0.55)'; g.fill(); g.restore();
    glowAt(g, 560, 1200, 180 + 260 * burst, 0.5 + 0.5 * burst);
    rays(g, 560, 1200, t, burst, 2.2);
    const roll = lerp(0, 1, burst), sx = 560 + 260 * roll;
    layAll(g, [{ pts: P.rot(P.ellipse(sx, 1250, 125, 125, 40), sx, 1250, roll * 2), role: 'stone' }], L, t, 0.2);
    layAll(g, [{ pts: P.hills(1440, 30, 1.9, 1.3), role: 'near' }], L, t, 0.05);
    motes(g, t, 30, [300, 800, 600, 700], 31);
  });
}
function nameHolds(g, k, t, S) {                   // the risen Lord, arms open in the light; his name lands
  D(g, S); const cam = { s0: 1.3, s1: 1.02, x0: 0, x1: 0, y0: 80, y1: 0, e: 'out' };
  const L = { x: 540, y: 760, r: 800 };
  skyOf(g, k, 1);
  withCam(g, cam, k, 1, (g) => { glowAt(g, 540, 760, 520, 1); rays(g, 540, 700, t, 1.1, 2.6); layAll(g, [{ pts: P.hills(1200, 60, 0.3, 0.7), role: 'far' }], L, t, 1); });
  withCam(g, cam, k, 0.15, (g) => {
    layAll(g, figure(540, 1330 - 50 * EASE.out(k), 560, { arms: 'open', face: 1, sash: true }), L, t, 0.12);
    layAll(g, [{ pts: P.hills(1440, 26, 2.8, 1.1), role: 'near' }], L, t, 0.05);
    motes(g, t, 40, [150, 500, 780, 900], 41);
  });
}

const SCENES = [
  { chapter: 'C1', from: CUES.manger, to: CUES.carpenter, draw: mangerNight, action: 'the star pulses over the manger as the camera pushes in', amb: { kind: 'air', gain: 0.04 } },
  { chapter: 'C1', from: CUES.carpenter, to: CUES.sea, draw: carpenter, action: 'the carpenter hammers on the beat', in: { type: LOOK_ID === 'comercial-premium' ? 'whip' : LOOK_ID === 'colagem-papel' ? 'wipe' : 'dissolve', dur: 0.5, dir: 1 }, amb: { kind: 'room', gain: 0.04 } },
  { chapter: 'C1', from: CUES.sea, to: CUES.cross, draw: seaWalk, action: 'he walks on the water and the storm calms', in: { type: LOOK_ID === 'comercial-premium' ? 'whip' : LOOK_ID === 'colagem-papel' ? 'wipe' : 'dissolve', dur: 0.5, dir: 1 }, amb: { kind: 'water', gain: 0.06 } },
  { chapter: 'C1', from: CUES.cross, to: CUES.rise, draw: crossHill, action: 'the sky darkens over the three crosses', in: { type: 'dissolve', dur: 0.6 }, amb: { kind: 'air', gain: 0.05 } },
  { chapter: 'C1', from: CUES.rise, to: CUES.name, draw: emptyTomb, action: 'the stone rolls away and light bursts from the tomb', in: { type: LOOK_ID === 'colagem-papel' ? 'wipe' : 'dissolve', dur: 0.4, dir: -1 }, amb: { kind: 'air', gain: 0.04 } },
  { chapter: 'C1', from: CUES.name, to: CUES.end, draw: nameHolds, action: 'the risen figure opens his arms as his name lands', in: { type: 'dissolve', dur: 0.5 }, amb: { kind: 'air', gain: 0.03 } },
];

// ---------- words on screen (the channel's layout: text in the lower band, brand on top, cover card at the end) ----------
const WORDS = [
  { t0: 0, t1: 2.9, text: 'nasceu numa\nmanjedoura' },
  { t0: 3.1, t1: 5.8, text: 'carpinteiro\nem Nazaré' },
  { t0: 6.0, t1: 9.2, text: 'andou sobre\nas águas' },
  { t0: 9.4, t1: 11.4, text: 'morreu\nnuma cruz' },
  { t0: 11.55, t1: 12.6, text: 'ao terceiro dia,\nressuscitou' },
];
function words(g, t) {
  const w = WORDS.find((x) => t >= x.t0 && t < x.t1);
  if (w) {
    const k = clamp((t - w.t0) / 0.35), out = clamp((w.t1 - t) / 0.3), lines = w.text.split('\n');
    const px = 104;
    setType(g, TYPE, 'display', px, { weight: 700, track: 0 }); g.textAlign = 'center'; g.textBaseline = 'middle';
    const y0 = 1560 - (lines.length - 1) * px * 0.5;
    if (LOOK_ID === 'colagem-papel') {               // the words on a torn paper strip
      const wmax = Math.max(...lines.map((l) => g.measureText(l).width)) + 80;
      g.save(); g.globalAlpha = Math.min(k, out); g.translate(540, 1560); g.rotate(-0.02);
      g.shadowColor = 'rgba(40,25,10,0.35)'; g.shadowBlur = 8; g.shadowOffsetY = 6;
      tracePath(g, jitter(P.rect(-wmax / 2, -lines.length * px * 0.55 - 10, wmax, lines.length * px * 1.1 + 20), 5, 77), false); g.fillStyle = '#fbf3e2'; g.fill(); g.restore();
    }
    lines.forEach((ln, i) => {
      const y = y0 + i * px;
      if (LOOK_ID === 'comercial-premium') { g.fillStyle = ST.text; typeReveal(g, ln, 540, y, clamp((t - w.t0 - i * 0.05) / 0.35), { unit: 'word', spread: 0.4 }); }
      else {
        g.save(); g.globalAlpha = Math.min(k, out);
        if (LOOK_ID === 'realismo') { g.shadowColor = 'rgba(0,0,0,0.85)'; g.shadowBlur = 24; }
        else if (LOOK_ID !== 'colagem-papel') { g.shadowColor = 'rgba(248,232,206,0.95)'; g.shadowBlur = 18; }
        g.fillStyle = ST.text; g.fillText(ln, 540, y + (1 - EASE.out(k)) * 14); g.restore();
      }
    });
  }
  if (t >= CUES.name && t < CUES.cover + 0.6) {      // his name
    const k = clamp((t - CUES.name - 0.15) / 0.5), out = clamp((CUES.cover + 0.6 - t) / 0.5);
    g.save(); g.globalAlpha = Math.min(k, out); g.textAlign = 'center'; g.textBaseline = 'middle';
    setType(g, TYPE, 'text', 42, { weight: 600, track: 0.12 }); g.fillStyle = ST.sub; g.fillText('O NOME DELE É', 540, 1440);
    setType(g, TYPE, 'display', 190, { weight: 700, track: 0.06 });
    if (LOOK_ID === 'realismo') { g.shadowColor = 'rgba(255,200,120,0.7)'; g.shadowBlur = 40; } else if (LOOK_ID !== 'colagem-papel') { g.shadowColor = 'rgba(248,232,206,0.95)'; g.shadowBlur = 24; }
    g.fillStyle = ST.text; g.fillText('JESUS', 540, 1575 + (1 - EASE.out(k)) * 20); g.restore();
  }
}
function brand(g) {                                  // the channel's header, identical in every look
  g.save(); g.textAlign = 'center'; g.textBaseline = 'middle';
  setType(g, TYPE, 'text', 42, { weight: 600, track: 0 }); g.fillStyle = ST.handle; g.fillText('@sabia_que_na_biblia', 540, 225);
  setType(g, TYPE, 'text', 42, { weight: 600, track: 0.12 }); g.fillStyle = ST.label; g.fillText('VOCÊ SABIA QUE NA BÍBLIA...', 540, 300);
  g.fillStyle = ST.label; g.globalAlpha = 0.8; g.fillRect(460, 348, 160, 4); g.restore();
}
function bands(g) {                                  // the cream (or night) window: faded top and bottom, as in every channel video
  const c = ST.band, n = parseInt(c.slice(1), 16), rgb = `${n >> 16},${(n >> 8) & 255},${n & 255}`;
  let gr = g.createLinearGradient(0, 0, 0, 480); gr.addColorStop(0, `rgba(${rgb},1)`); gr.addColorStop(0.7, `rgba(${rgb},0.92)`); gr.addColorStop(1, `rgba(${rgb},0)`);
  g.fillStyle = gr; g.fillRect(0, 0, 1080, 480);
  gr = g.createLinearGradient(0, 1340, 0, 1620); gr.addColorStop(0, `rgba(${rgb},0)`); gr.addColorStop(1, `rgba(${rgb},${LOOK_ID === 'realismo' ? 0.9 : 0.96})`);
  g.fillStyle = gr; g.fillRect(0, 1340, 1080, 580);
}
function coverCard(g, t) {                           // the end cover: cream card with the label and the title
  const k = EASE.inOut(clamp((t - CUES.cover) / 0.7));
  if (k <= 0) return;
  g.save(); g.globalAlpha = k;
  const cw = 900, ch = 330, x = 90, y = 1130 + (1 - k) * 30;
  g.shadowColor = 'rgba(60,40,20,0.35)'; g.shadowBlur = 30; g.shadowOffsetY = 12;
  if (LOOK_ID === 'colagem-papel') tracePath(g, jitter(P.rect(x, y, cw, ch), 5, 91), false); else { g.beginPath(); g.roundRect(x, y, cw, ch, 28); }
  g.fillStyle = 'rgba(248,232,206,0.97)'; g.fill(); g.shadowColor = 'transparent';
  g.lineWidth = 3; g.strokeStyle = 'rgba(176,132,62,0.7)'; g.stroke();
  g.textAlign = 'center'; g.textBaseline = 'middle';
  setType(g, TYPE, 'text', 40, { weight: 600, track: 0.1 }); g.fillStyle = '#b0843e'; g.fillText('VOCÊ SABIA QUE NA BÍBLIA...', 540, y + 62);
  g.fillRect(480, y + 92, 120, 4);
  setType(g, TYPE, 'display', 104, { weight: 700, track: 0 }); g.fillStyle = '#4a3a2a'; g.fillText('A vida de Jesus', 540, y + 175);
  setType(g, TYPE, 'display', 62, { weight: 600, track: 0 }); g.fillStyle = '#5c6e54'; g.fillText('em 15 segundos', 540, y + 262);
  g.restore();
}
// drawn after the look pass, so the brand keeps its exact colours in every look (engine hook: overlay())
function overlay(g, t, S) {
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); D(g, S);
  bands(g); brand(g); words(g, t); coverCard(g, t);
  g.restore();
}

// ---------- sound: one score on the same bars, coloured by the look ----------
const SFX = [
  { at: CUES.rise - 1.2, voice: 'riser', dur: 1.2, gain: 0.22, wet: 0.3 },    // builds into the empty tomb
  { at: CUES.rise, voice: 'hit', gain: 0.55, wet: 0.5 },                     // the light bursts out
  { at: CUES.name + 0.15, voice: 'hit', gain: 0.4, wet: 0.5 },               // his name lands
];
const ROOM = { secs: LOOK_ID === 'comercial-premium' ? 1.6 : 2.8, decay: 3.0, tone: 5200 };
const PROG = ['Dmaj7', 'Bm7', 'Gmaj7', 'Em7', 'D'];         // one chord per bar = one per story beat
const ARRANGEMENT = [
  { section: 'birth', from: 0, to: bar(1), parts: ['pad', 'bell'] },
  { section: 'life', from: bar(1), to: bar(3), parts: ['pad', 'bell', 'bass', 'groove'] },
  { section: 'cross', from: bar(3), to: CUES.rise, parts: ['pad', 'bass'] },
  { section: 'rise', from: CUES.rise, to: DURATION, parts: ['pad', 'bell', 'bass', 'groove'] },
];
function score(ctx, out) {
  const S_ = LOOK_ID;
  const padGain = { 'realismo': 0.2, 'livro-pastel': 0.12, 'aguada-nanquim': 0.08, 'comercial-premium': 0.12, 'colagem-papel': 0.1 }[S_] ?? 0.12;
  for (const [a, b] of spans('pad')) for (let n = Math.floor(a / bar(1)); n * bar(1) < b - 1e-6; n++) {
    const t0 = Math.max(a, n * bar(1)), t1 = Math.min(b, (n + 1) * bar(1));
    pad(ctx, out, t0, t1 - t0 + 0.4, chord(PROG[Math.min(n, PROG.length - 1)], S_ === 'realismo' ? 2 : 3, { open: true }), padGain);
  }
  // the bell line: a music box (pastel), a low pluck (ink wash), a glassy pluck (premium), marimba-like (collage), warm (realism)
  const oct = { 'livro-pastel': 5, 'aguada-nanquim': 3, 'comercial-premium': 5, 'colagem-papel': 4, 'realismo': 4 }[S_] ?? 4;
  const every = S_ === 'aguada-nanquim' ? 60 / BPM * 2 : S_ === 'colagem-papel' ? 60 / BPM / 2 : 60 / BPM;
  beats('bell', every).forEach((t, i) => {
    const c = chord(chordAt(PROG, t, 1), 3).map((f) => f * Math.pow(2, oct - 3));
    const f = S_ === 'aguada-nanquim' ? [hz('D4'), hz('E4'), hz('F#4'), hz('A4'), hz('B4')][(i * 3) % 5] : c[(i * 2) % c.length];
    pluck(ctx, out, t, f, S_ === 'colagem-papel' ? 0.11 : 0.14);
  });
  for (const t of beats('bass', 60 / BPM * 2)) sub808(ctx, out, t, 60 / BPM * 1.9, chord(chordAt(PROG, t, 1), 2)[0], S_ === 'comercial-premium' ? 0.35 : 0.2);
  if (S_ === 'comercial-premium') {                   // a clean modern pulse
    for (const s of grid('groove', 'X.......x.......')) kick(ctx, out, s.t, s.accent ? 0.5 : 0.3);
    for (const s of grid('groove', '..x...x...x...x.')) hat(ctx, out, s.t, 0.06);
  } else if (S_ === 'colagem-papel') {               // handmade: claps and ticks
    for (const s of grid('groove', '....x.......x...')) clap(ctx, out, s.t, 0.12);
    for (const s of grid('groove', 'x.x.x.x.x.x.x.x.')) tick(ctx, out, s.t, 0.05);
  } else if (S_ === 'realismo') {                    // a slow heartbeat under the life
    for (const s of grid('groove', 'X.......X.......')) kick(ctx, out, s.t, 0.28);
  }
}

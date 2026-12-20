// Shared kit for the 5 s motion tests: easing, panels, motion-blurred 3D layer, word-synced centre captions.
// Page contract (same as the motion-design skill): canvas #c, window.renderAt(t), window.TOTAL, window.ready, window.EVENTS.
const FX = (() => {
  const W = 1080, H = 1920, TS = 2, F = 'Inter, system-ui, sans-serif';
  const clamp01 = v => Math.max(0, Math.min(1, v)), lerp = (a, b, k) => a + (b - a) * k, prog = (t, a, b) => clamp01((t - a) / (b - a));
  const outExpo = k => (k = clamp01(k)) >= 1 ? 1 : 1 - Math.pow(2, -10 * k), sine = k => 0.5 - 0.5 * Math.cos(Math.PI * clamp01(k));
  const inOutCubic = k => { k = clamp01(k); return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; }, inCubic = k => clamp01(k) ** 3;
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  function setup() {
    const cv = document.getElementById('c'); cv.width = W; cv.height = H;
    const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
    return { cv, ctx: cv.getContext('2d'), S3: GL3D.create(W, H), ACC: mk(), TMP: mk() };
  }
  function panel(S3, w, h, draw) {   // a 2D-canvas texture; .redraw(...args) repaints only when args change
    const c = document.createElement('canvas'); c.width = w * TS; c.height = h * TS; const g = c.getContext('2d');
    const p = { w, h, tex: null, key: null };
    p.redraw = (...a) => { const k = JSON.stringify(a); if (k === p.key && p.tex) return p; p.key = k; g.setTransform(TS, 0, 0, TS, 0, 0); g.clearRect(0, 0, w, h); draw(g, w, h, ...a); if (p.tex) p.tex.update(); else p.tex = S3.texture(c); return p; };
    return p;
  }
  // 3D layer with motion blur: average SUB sub-frames across a 180-degree shutter (the skill's method)
  function layer(E, t, total, sceneAt, SUB = 8, fps = 30) {
    const A = E.ACC.getContext('2d'); A.setTransform(1, 0, 0, 1, 0, 0); A.globalAlpha = 1; A.clearRect(0, 0, W, H);
    for (let i = 0; i < SUB; i++) {
      const ts = Math.max(0, Math.min(total, t + (SUB > 1 ? (i / (SUB - 1) - 0.5) : 0) * (0.5 / fps)));
      const g = E.TMP.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H);
      sceneAt(ts, g); A.globalAlpha = 1 / (i + 1); A.drawImage(E.TMP, 0, 0);
    }
    return E.ACC;
  }
  // Captions: centre of the screen, 1-2 words at a time, each chunk appears on its first word's start time.
  // Entrance is the skill's: blur to sharp with a small rise (no bounce, no scale pop).
  function chunks(words) {
    const out = []; let i = 0;
    while (i < words.length) {
      const a = words[i], b = words[i + 1];
      const pair = b && !/[.,!?]$/.test(a.w) && (a.w.length + b.w.length) <= 11;
      out.push({ text: pair ? [a.w, b.w] : [a.w], t0: a.t0, t1: (pair ? b : a).t1 }); i += pair ? 2 : 1;
    }
    out.forEach((c, k) => { c.end = out[k + 1] && out[k + 1].t0 - c.t1 < 0.5 ? out[k + 1].t0 : c.t1 + 0.35; });
    return out;
  }
  function captions(ctx, t, list, style) {
    const c = list.find(c => t >= c.t0 - 0.02 && t < c.end); if (!c) return;
    const k = outExpo(prog(t, c.t0 - 0.02, c.t0 + 0.14)), y = H * 0.5 + (1 - k) * 26;
    ctx.save(); ctx.font = `900 ${style.size}px ${F}`; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.lineJoin = 'round';
    const gap = 26, ws = c.text.map(w => ctx.measureText(w).width), tot = ws.reduce((s, v) => s + v, 0) + gap * (ws.length - 1);
    ctx.filter = `blur(${(1 - k) * 10}px)`; ctx.globalAlpha = k; let x = (W - tot) / 2;
    c.text.forEach((w, i) => {
      ctx.lineWidth = style.stroke; ctx.strokeStyle = style.outline; ctx.strokeText(w, x, y);
      const bare = w.replace(/[^A-Za-z0-9]/g, '').toLowerCase();
      ctx.fillStyle = style.keys.includes(bare) ? style.key : style.fill; ctx.fillText(w, x, y); x += ws[i] + gap;
    });
    ctx.restore();
  }
  function vignette(ctx, a = 0.5) { const v = ctx.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${a})`); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H); }
  function glow(ctx, x, y, r, col, a) { if (a <= 0) return; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col.replace('A', a)); g.addColorStop(1, col.replace('A', 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }
  function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
  return { W, H, F, clamp01, lerp, prog, outExpo, sine, inOutCubic, inCubic, rr, setup, panel, layer, chunks, captions, vignette, glow, rng };
})();

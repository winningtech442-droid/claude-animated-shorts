// Time-travel spice (WIB house rule 2b, 24 Dec 2026). One call wraps an episode:
//   withTimeTravel(ep.Comp, { words, pastRanges: [[tYearWord, tTodayWord, 'rewind']], keep })
// For each range:
//   1. REWIND (0.8 s) starting 0.15 s before the year word: the picture plays backwards at 3x (the last 2.4 s of the
//      shot run in reverse), VHS tracking lines roll up, an RGB split, a little jitter and a "◀◀ REWIND" OSD.
//   2. THE PAST: black and white with film grain, a soft vignette and a faint flicker until the "today" word.
//   3. FAST-FORWARD (0.4 s) at the "today" word: "▶▶ FF" OSD, tracking lines, colour snapping back.
// Captions are drawn here, on top of everything, at real time and in full colour (pass noCaps to makeEpisode3).
// `keep(t)` draws overlays that keep their colour through the B&W (chart numbers), above the grade.
// The episode gives the old character looks itself (accessories via Actor.headProp), since only it knows its cast.
import React from 'react';
import { AbsoluteFill, Freeze, useCurrentFrame, useVideoConfig } from 'remotion';

export type PastRange = [number, number, 'rewind'];
type Wd = { text: string; start: number; end: number; speaker: string; line: number };
export const RW = 0.8, RW_LEAD = 0.15, RW_SPEED = 3, FF = 0.4;

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
const hash = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------- captions (same look as kit3 'centre': 1-2 words, fade up blurred to sharp) ----------
const SPEAKER_COLOUR: Record<string, string> = { narrator: '#FFFFFF', alfie: '#9FD0FF', mate: '#BDE58F', nan: '#F7B2DC', producer: '#FFC94D' };
const OUTLINE = '-4px 0 0 #000, 4px 0 0 #000, 0 -4px 0 #000, 0 4px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 8px 14px rgba(0,0,0,.55)';
type Page = { words: number[]; start: number; end: number };
const pagesOf = (W: Wd[], maxWords = 2, maxLen = 11): Page[] => {
  const pages: Page[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) pages.push({ words: cur, start: W[cur[0]].start, end: W[cur[cur.length - 1]].end }); cur = []; };
  W.forEach((w, i) => {
    if (cur.length) {
      const prev = W[cur[cur.length - 1]];
      const len = cur.map((k) => W[k].text).join(' ').length + 1 + w.text.length;
      if (w.line !== prev.line || cur.length >= maxWords || len > maxLen || /[.?!,:]$/.test(prev.text.replace(/\*/g, ''))) flush();
    }
    cur.push(i);
  });
  flush(); return pages;
};
const Captions: React.FC<{ words: Wd[]; pages: Page[]; t: number; H: number }> = ({ words, pages, t, H }) => {
  const page = pages.find((pg, k) => t >= pg.start - 0.04 && t < (pages[k + 1]?.start ?? Infinity) - 0.04 && t < pg.end + 0.35);
  if (!page) return null;
  const k = prog(t, page.start - 0.04, page.start + 0.12);
  return (
    <div style={{ position: 'absolute', left: 40, right: 40, top: H / 2 - 70, textAlign: 'center', filter: `blur(${10 * (1 - k)}px)`, opacity: prog(t, page.start - 0.04, page.start + 0.1), transform: `translateY(${24 * (1 - k)}px)` }}>
      {page.words.map((wi, j) => {
        const w = words[wi];
        return <span key={wi} style={{ display: 'inline-block', marginRight: j < page.words.length - 1 ? 22 : 0, fontFamily: 'Inter', fontWeight: 900, fontSize: 120, color: SPEAKER_COLOUR[w.speaker] ?? '#8FE8E4', textShadow: OUTLINE }}>{w.text.replace(/\*/g, '')}</span>;
      })}
    </div>
  );
};

// ---------- the tape look ----------
const Tracking: React.FC<{ t: number; W: number; H: number; n?: number; up?: boolean; strength?: number }> = ({ t, W, H, n = 5, up = true, strength = 1 }) => (
  <AbsoluteFill style={{ pointerEvents: 'none' }}>
    {Array.from({ length: n }).map((_, i) => {
      const speed = 1400 + 500 * hash(i);
      const y0 = (i * H) / n + speed * t * (up ? -1 : 1);
      const y = ((y0 % H) + H) % H;
      const h = 18 + 60 * hash(i + 9);
      return <div key={i} style={{ position: 'absolute', left: 0, width: W, top: y, height: h, opacity: 0.55 * strength,
        background: `repeating-linear-gradient(90deg, rgba(255,255,255,.85) 0 ${6 + 10 * hash(i + 3)}px, rgba(255,255,255,.1) ${8 + 14 * hash(i + 4)}px ${26 + 30 * hash(i + 5)}px)`,
        filter: 'blur(1.5px)', mixBlendMode: 'screen', transform: `translateX(${(hash(i + Math.floor(t * 30)) - 0.5) * 40}px)` }} />;
    })}
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 70, background: 'linear-gradient(0deg, rgba(255,255,255,.35), rgba(0,0,0,0))', opacity: strength }} />
  </AbsoluteFill>
);
const OSD: React.FC<{ text: string; blink?: boolean; t: number }> = ({ text, blink, t }) => (
  <div style={{ position: 'absolute', left: 64, top: 150, fontFamily: '"JetBrains Mono", monospace', fontWeight: 500, fontSize: 92, letterSpacing: 4,
    color: '#FFFFFF', opacity: blink && Math.floor(t * 6) % 2 ? 0.55 : 1, textShadow: '4px 4px 0 #000, 0 0 18px rgba(120,200,255,.8)' }}>{text}</div>
);
const SvgDefs: React.FC<{ seed: number; split: number }> = ({ seed, split }) => (
  <svg width={0} height={0} style={{ position: 'absolute' }}>
    <defs>
      <filter id="tt-rgbsplit" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
        <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
        <feOffset in="r" dx={split} dy={0} result="r2" />
        <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="gb" />
        <feOffset in="gb" dx={-split} dy={0} result="gb2" />
        <feBlend in="r2" in2="gb2" mode="screen" />
      </filter>
      <filter id="tt-grain" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
    </defs>
  </svg>
);

export const withTimeTravel = (Comp: React.FC, cfg: { words: Wd[]; pastRanges: PastRange[]; keep?: (t: number) => React.ReactNode }) => {
  const pages = pagesOf(cfg.words);
  const Wrapped: React.FC = () => {
    const f = useCurrentFrame(); const { fps, width: W, height: H } = useVideoConfig();
    const t = f / fps;
    let mode: 'now' | 'rew' | 'past' | 'ff' = 'now', k = 0, disp = t;
    for (const [ty, tn] of cfg.pastRanges) {
      const r0 = ty - RW_LEAD, r1 = r0 + RW, f0 = tn - 0.05, f1 = f0 + FF;
      if (t >= r0 && t < r1) { mode = 'rew'; k = (t - r0) / RW; disp = Math.max(0, r0 - RW_SPEED * (t - r0)); }
      else if (t >= r1 && t < f0) mode = 'past';
      else if (t >= f0 && t < f1) { mode = 'ff'; k = (t - f0) / FF; }
    }
    const flick = mode === 'past' ? 0.96 + 0.05 * hash(f) : 1;
    const grey = mode === 'past' ? 1 : mode === 'ff' ? 1 - clamp(k * 1.6) : mode === 'rew' ? clamp((k - 0.55) / 0.4) : 0;
    const jit = mode === 'rew' || mode === 'ff' ? [(hash(f * 3) - 0.5) * 16, (hash(f * 7) - 0.5) * 10] : [0, 0];
    const split = mode === 'rew' ? 9 : mode === 'ff' ? 6 : 0;
    const filters = [split ? 'url(#tt-rgbsplit)' : '', grey > 0 ? `grayscale(${grey}) contrast(${1 + 0.12 * grey}) brightness(${flick})` : ''].filter(Boolean).join(' ');
    const scene = <Comp />;
    return (
      <AbsoluteFill style={{ background: '#000' }}>
        <SvgDefs seed={f % 97} split={split} />
        <AbsoluteFill style={{ filter: filters || undefined, transform: `translate(${jit[0]}px, ${jit[1]}px) ${mode === 'rew' ? `scaleY(${1 + 0.01 * Math.sin(f)})` : ''}` }}>
          {mode === 'rew' ? <Freeze frame={Math.round(disp * fps)}>{scene}</Freeze> : scene}
        </AbsoluteFill>
        {mode === 'past' || (mode === 'ff' && k < 0.6) || (mode === 'rew' && k > 0.55) ? (
          <AbsoluteFill style={{ pointerEvents: 'none', opacity: mode === 'past' ? 1 : 0.7 }}>
            <AbsoluteFill style={{ filter: 'url(#tt-grain)', opacity: 0.16, mixBlendMode: 'overlay' }} />
            <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 52%, rgba(0,0,0,.55) 100%)' }} />
            {hash(f * 11) > 0.82 ? <div style={{ position: 'absolute', top: 0, bottom: 0, left: W * hash(f * 13), width: 3, background: 'rgba(255,255,255,.25)' }} /> : null}
          </AbsoluteFill>
        ) : null}
        {mode === 'rew' ? <><Tracking t={t} W={W} H={H} n={6} up /><OSD text="◀◀ REWIND" t={t} /></> : null}
        {mode === 'ff' ? <><Tracking t={t} W={W} H={H} n={4} up={false} strength={1 - k * 0.6} /><OSD text="▶▶ FF" t={t} /></> : null}
        {cfg.keep?.(t)}
        <Captions words={cfg.words} pages={pages} t={t} H={H} />
      </AbsoluteFill>
    );
  };
  return Wrapped;
};

// The time-travel spice (WIB_EPISODE_RULES 2b), built once for EP23 and meant to be lifted into a shared kit later.
// One call: pastRanges: [[yearWordTime, backToTodayTime, 'rewind'], ...]. For each range:
//   1. REWIND, starting 0.1 s before the year word, 0.8 s long: the shot on screen plays backwards at 3x (scene time
//      remapped), VHS tracking lines roll up, RGB split, jitter, and a "◀◀ REWIND" OSD in the corner.
//   2. THE PAST: from the end of the rewind until backToToday the 3D layer is black and white with grain, a soft
//      vignette and a faint flicker. HTML overlays (chart numbers, captions) sit above the graded layer and stay in colour.
//   3. FF back, 0.4 s around backToToday (only when no other range starts there): ▶▶ FF OSD, streaks, colour snaps back.
// Everything is a pure function of the real time t, like the rest of the kit.
import React from 'react';
import { AbsoluteFill } from 'remotion';

export type TimeTravel = [number, number, 'rewind'][];
export const REW_PRE = 0.1, REW_LEN = 0.8, REW_SPEED = 3, FF_LEN = 0.4;
const FPS = 30;
const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const hash = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const rewindOf = (r: TimeTravel, t: number) => {
  for (const [y] of r) { const a = y - REW_PRE; if (t >= a && t < a + REW_LEN) return { a, u: (t - a) / REW_LEN }; }
  return null;
};
const ffOf = (r: TimeTravel, t: number) => {
  for (const [, e] of r) {
    if (r.some(([y]) => Math.abs(y - e) < 0.5)) continue; // chained into another past range: no FF here
    const a = e - 0.1; if (t >= a && t < a + FF_LEN) return { a, u: (t - a) / FF_LEN };
  }
  return null;
};

/** The time the scene is drawn at: backwards during a rewind, a quick speed-up then settle during the FF. */
export const sceneTime = (r: TimeTravel, t: number) => {
  const rw = rewindOf(r, t);
  if (rw) return rw.a - REW_SPEED * (t - rw.a);
  const ff = ffOf(r, t);
  if (ff) return t + (FF_LEN / Math.PI) * 0.9 * Math.sin(Math.PI * ff.u);
  return t;
};

/** 0..1 how "past" (black and white) the picture is at real time t. */
export const pastAt = (r: TimeTravel, t: number) => {
  let k = 0;
  for (const [y, e] of r) {
    const a = y - REW_PRE, on = a + REW_LEN - 0.25;
    const chained = r.some(([y2]) => Math.abs(y2 - e) < 0.5);
    const off = chained ? e + REW_LEN : e + 0.15;
    if (t >= on && t < off) k = Math.max(k, clamp((t - on) / 0.2) * (chained ? 1 : 1 - clamp((t - (e - 0.1)) / 0.25)));
  }
  return k;
};

export const TTFilters: React.FC = () => (
  <svg width={0} height={0} style={{ position: 'absolute' }}>
    <filter id="ttRGB" x="0" y="0" width="100%" height="100%">
      <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
      <feOffset in="r" dx="9" dy="0" result="r2" />
      <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g" />
      <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b" />
      <feOffset in="b" dx="-9" dy="0" result="b2" />
      <feBlend in="r2" in2="g" mode="screen" result="rg" />
      <feBlend in="rg" in2="b2" mode="screen" />
    </filter>
  </svg>
);

const OSD: React.FC<{ text: string; blink?: boolean; t: number }> = ({ text, blink, t }) => (
  <div style={{ position: 'absolute', top: 120, left: 70, fontFamily: '"DejaVu Sans Mono", monospace', fontWeight: 700, fontSize: 82, letterSpacing: 4,
    color: '#F2F2F2', textShadow: '0 0 10px rgba(255,255,255,.6), 4px 4px 0 #000', opacity: blink && Math.floor(t * 8) % 2 ? 0.55 : 1 }}>{text}</div>
);

/** Everything the episode needs at real time t: the grade for the 3D layer, the grain/lines layer and the OSD. */
export const ttState = (r: TimeTravel, t: number) => {
  const rw = rewindOf(r, t), ff = ffOf(r, t), past = pastAt(r, t);
  const f = Math.round(t * FPS);
  const tape = rw ? Math.sin(Math.PI * clamp(rw.u * 1.15)) : ff ? Math.sin(Math.PI * ff.u) : 0;
  const flicker = past > 0 ? 0.035 * (hash(f) - 0.5) : 0;
  const jitter = tape > 0 ? (hash(f + 7) - 0.5) * 14 * tape : 0;
  const filters = [
    past > 0 ? `grayscale(${past}) contrast(${1 + 0.12 * past}) brightness(${1 - 0.02 * past + flicker}) sepia(${0.12 * past})` : '',
    tape > 0.15 ? 'url(#ttRGB)' : '',
  ].filter(Boolean).join(' ');
  const style: React.CSSProperties = { filter: filters || undefined, transform: jitter ? `translateX(${jitter}px)` : undefined };
  const lines = tape > 0 ? Array.from({ length: 5 }).map((_, i) => {
    const y = ((1 - ((t * 2.2 + i * 0.23) % 1)) * 2100) - 90; // rolling up
    return <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: y, height: 26 + 30 * hash(i + f), opacity: 0.55 * tape,
      background: 'repeating-linear-gradient(90deg, rgba(255,255,255,.85) 0 3px, rgba(0,0,0,.3) 3px 7px, rgba(255,255,255,.4) 7px 11px)', mixBlendMode: 'screen' }} />;
  }) : null;
  const layer = (past > 0 || tape > 0) ? (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {past > 0 ? <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(0,0,0,.55) 100%)', opacity: past }} /> : null}
      {past > 0 ? (
        <svg width="100%" height="100%" style={{ position: 'absolute', opacity: 0.2 * past, mixBlendMode: 'overlay' }}>
          <filter id={`ttgrain${f % 6}`}><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 97} /><feColorMatrix type="saturate" values="0" /></filter>
          <rect width="100%" height="100%" filter={`url(#ttgrain${f % 6})`} />
        </svg>
      ) : null}
      {lines}
      {tape > 0 ? <AbsoluteFill style={{ background: `rgba(255,255,255,${0.06 * tape})` }} /> : null}
    </AbsoluteFill>
  ) : null;
  const osd = rw ? <OSD t={t} text="◀◀ REWIND" /> : ff ? <OSD t={t} text="▶▶ FF" /> : null;
  return { style, layer, osd, past, rew: !!rw, ff: !!ff };
};

// Time-travel spice (WIB rules 2b), built once for EP24 and written to be reused: makeEpisodeTT is makeEpisode3 plus
//   past: [[tStart, tEnd, 'rewind']]  -> rewind (VHS, picture runs backwards ~3x, 0.75 s) from tStart, B&W film look
//                                        held until tEnd, then a 0.4 s fast-forward (colour snaps back) at tEnd
//   rewinds: extra rewind times inside a past range (a second year said while already in the past)
// The picture (sets, cameras, actors) runs on a remapped clock; captions and the voice stay on the real clock and in colour.
// Shot overlays sit outside the grade, so chart labels drawn as overlays keep their colour in the past.
import React from 'react';
import { AbsoluteFill, getInputProps, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { Person } from '../../cast/Person';
import { CAST } from '../../cast/cast';
import { Shot, Actor, actorAt, SPEAKER_COLOUR } from '../kit3';
import { EASE, clamp, prog, blink, CamSync, project, Cam, V3 } from '../../tests/ActingTest';

export const RW = 0.75, RW_SPEED = 3, FF = 0.4, FF_SPEED = 3;
export type PastRange = [number, number, 'rewind'];
export type TTActor = Actor & { head?: (ts: number, past: boolean) => React.ReactNode };

type Wd = { text: string; start: number; end: number; speaker: string; line: number };
type Page = { words: number[]; start: number; end: number };

/** The picture clock: backwards ~3x during a rewind, forwards ~3x during a fast-forward (ending exactly on real time). */
export const pictureTime = (t: number, past: PastRange[], extra: number[] = []) => {
  for (const a of [...past.map((p) => p[0]), ...extra]) if (t >= a && t < a + RW) return a - (t - a) * RW_SPEED;
  for (const [, b] of past) if (t >= b && t < b + FF) return b + FF - (b + FF - t) * FF_SPEED;
  return t;
};
/** 0..1 how "in the past" a moment is (grade amount). */
export const pastness = (t: number, past: PastRange[]) => {
  let g = 0;
  for (const [a, b] of past) {
    if (t < a || t > b + FF) continue;
    g = Math.max(g, Math.min(prog(t, a, a + 0.3, 'out'), 1 - prog(t, b, b + FF, 'in')));
  }
  return g;
};
export const inPast = (t: number, past: PastRange[]) => past.some(([a, b]) => t >= a && t < b);

const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/** VHS tape look during a rewind / fast-forward window. kind 'rw' | 'ff'. u = 0..1 through the window. */
const Tape: React.FC<{ f: number; u: number; kind: 'rw' | 'ff'; W: number; H: number }> = ({ f, u, kind, W, H }) => {
  const roll = (f * (kind === 'rw' ? 61 : -83)) % H;
  const bars = [0, 1, 2].map((i) => ({ y: (roll + i * H / 3 + H) % H, h: 18 + 40 * rnd(f + i * 7) }));
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* fine scanlines */}
      <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.22) 0px, rgba(0,0,0,.22) 2px, transparent 2px, transparent 6px)' }} />
      {/* rolling tracking bars */}
      {bars.map((b, i) => <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: b.y, height: b.h,
        background: `linear-gradient(90deg, rgba(255,255,255,${0.12 + 0.2 * rnd(f * 3 + i)}), rgba(255,255,255,.55) ${30 + 40 * rnd(f + i)}%, rgba(255,255,255,.08))`,
        transform: `translateX(${(rnd(f * 5 + i) - 0.5) * 60}px)`, mixBlendMode: 'screen' }} />)}
      {/* bottom head-switch noise */}
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 34, background: `repeating-linear-gradient(90deg, #fff 0 ${3 + 6 * rnd(f)}px, #000 0 ${9 + 8 * rnd(f + 1)}px)`, opacity: 0.5 }} />
      {/* OSD */}
      <div style={{ position: 'absolute', left: 70, top: 150, fontFamily: '"JetBrains Mono", monospace', fontWeight: 800, fontSize: 92, color: '#FFFFFF', letterSpacing: 4,
        textShadow: '4px 4px 0 #1030FF, -3px 0 0 #FF2050', opacity: f % 8 < 6 ? 1 : 0.75 }}>{kind === 'rw' ? '◀◀ REWIND' : '▶▶ FF'}</div>
      {/* the click at the end: a white flash */}
      <AbsoluteFill style={{ background: '#fff', opacity: u > 0.86 ? (u - 0.86) / 0.14 * 0.45 : 0 }} />
    </AbsoluteFill>
  );
};

/** B&W film look: grain, vignette (flicker is applied as a brightness filter on the picture). */
const Film: React.FC<{ f: number; g: number }> = ({ f, g }) => g <= 0.01 ? null : (
  <AbsoluteFill style={{ pointerEvents: 'none', opacity: g }}>
    <svg width="100%" height="100%" style={{ position: 'absolute', inset: 0, mixBlendMode: 'overlay', opacity: 0.55 }}>
      <filter id={`grain${f}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 97} stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
      <rect width="100%" height="100%" filter={`url(#grain${f})`} />
    </svg>
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(0,0,0,.62) 100%)' }} />
    {/* an occasional scratch */}
    {rnd(f * 0.37) > 0.7 ? <div style={{ position: 'absolute', top: 0, bottom: 0, left: `${100 * rnd(f)}%`, width: 3, background: 'rgba(255,255,255,.35)' }} /> : null}
  </AbsoluteFill>
);

const pagesOf = (W: Wd[], maxWords: number, maxLen: number): Page[] => {
  const pages: Page[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) pages.push({ words: cur, start: W[cur[0]].start, end: W[cur[cur.length - 1]].end }); cur = []; };
  W.forEach((w, i) => {
    if (cur.length) {
      const prev = W[cur[cur.length - 1]];
      const len = cur.map((k) => W[k].text).join(' ').length + 1 + w.text.length;
      if (w.line !== prev.line || cur.length >= maxWords || len > maxLen || /[.?!,]$/.test(prev.text.replace(/\*/g, ''))) flush();
    }
    cur.push(i);
  });
  flush(); return pages;
};
const OUTLINE = '-4px 0 0 #000, 4px 0 0 #000, 0 -4px 0 #000, 0 4px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 8px 14px rgba(0,0,0,.55)';
const GUEST_COLOUR = '#8FE8E4';
const SPEAKER_OF: Record<string, string> = { lead: 'alfie' };

const camAt = (keys: [number, Cam, any?][], t: number): Cam => {
  let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = b[0] === a[0] ? 1 : (EASE as any)[b[2] ?? 'io'](clamp((t - a[0]) / (b[0] - a[0])));
  const L = (u: V3, v: V3) => u.map((x, j) => x + (v[j] - x) * k) as V3;
  return { p: L(a[1].p, b[1].p), t: L(a[1].t, b[1].t), fov: a[1].fov + (b[1].fov - a[1].fov) * k };
};

const ActorTT: React.FC<{ a: TTActor; ts: number; talk: number; past: boolean }> = ({ a, ts, talk, past }) => {
  const { body, root, vis } = actorAt(a, ts);
  if (!vis) return null;
  const look = a.look ?? CAST[a.who];
  const f0 = blink(body.faceMix, ts + (a.seed ?? 0), a.seed ?? 0.5);
  const face = talk > 0 ? { ...f0, open: Math.max(f0.open, talk), teeth: Math.max(f0.teeth, 0.5 * talk), width: f0.width * (1 - 0.15 * talk) } : f0;
  return (
    <group position={[body.x ?? 0, root.y, root.z]} rotation={[root.rx, root.ry, root.rz]} scale={root.scale}>
      <Person look={look} face={face} body={body} rotationY={body.turnY ?? 0} heldL={a.heldL?.(ts)} heldR={a.heldR?.(ts)} headExtra={a.head?.(ts, past)} />
    </group>
  );
};

export type TTShot = Omit<Shot, 'cast'> & { cast: TTActor[] };

export const makeEpisodeTT = (cfg: { id: string; shots: TTShot[]; words: Wd[]; total: number; past: PastRange[]; rewinds?: number[] }) => {
  const pages = pagesOf(cfg.words, 2, 11);
  const talkOf = (speaker: string, t: number) => {
    for (const w of cfg.words) {
      if (w.speaker !== speaker || t < w.start || t > w.end) continue;
      const env = clamp((t - w.start) / 0.05) * clamp((w.end - t) / 0.05);
      return env * (0.22 + 0.48 * Math.abs(Math.sin(Math.PI * (t - w.start) / 0.17)));
    }
    return 0;
  };
  const rwStarts = [...cfg.past.map((p) => p[0]), ...(cfg.rewinds ?? [])];
  const Comp: React.FC = () => {
    const f = useCurrentFrame(); const { fps, width: W, height: H } = useVideoConfig();
    const t = f / fps;
    const tp = Math.max(0, pictureTime(t, cfg.past, cfg.rewinds));
    const shot = cfg.shots.find((s) => tp >= s.t0 && tp < s.t1) ?? cfg.shots[cfg.shots.length - 1];
    const ts = tp - shot.t0;
    let cm = camAt(shot.cam as any, ts);
    for (const [at, s] of shot.shake ?? []) {
      const fr = Math.round((ts - at) * fps);
      if (fr >= 0 && fr < 8) { const a = s * (1 - fr / 8) * (fr % 2 ? -1 : 1); cm = { ...cm, p: [cm.p[0] + 0.03 * a, cm.p[1] + 0.022 * a, cm.p[2]], t: [cm.t[0] + 0.03 * a, cm.t[1] + 0.02 * a, cm.t[2]] }; }
    }
    const proj = (w: V3) => project(cm, w, W, H) as [number, number];
    const ctx = { t: tp, ts, sw: 0, cam: cm, proj };
    const g = pastness(t, cfg.past);
    const past = inPast(tp, cfg.past) || g > 0.5;
    const rwA = rwStarts.find((a) => t >= a && t < a + RW);
    const ffB = cfg.past.find(([, b]) => t >= b && t < b + FF)?.[1];
    const tape = rwA !== undefined ? { kind: 'rw' as const, u: (t - rwA) / RW } : ffB !== undefined ? { kind: 'ff' as const, u: (t - ffB) / FF } : null;
    const jit = tape ? (rnd(f) - 0.5) * 14 : 0;
    const split = tape ? 6 + 8 * rnd(f + 3) : 0;
    const flick = g > 0 ? 1 + (rnd(f * 1.7) - 0.5) * 0.08 * g : 1;
    const filter = `grayscale(${g}) contrast(${1 + 0.18 * g}) brightness(${flick})${tape ? ' url(#ttsplit)' : ''}`;
    const page = pages.find((pg, k) => t >= pg.start - 0.04 && t < (pages[k + 1]?.start ?? Infinity) - 0.04 && t < pg.end + 0.35);
    return (
      <AbsoluteFill style={{ background: '#0b0b10' }}>
        <svg width="0" height="0" style={{ position: 'absolute' }}>
          <filter id="ttsplit" x="0" y="0" width="100%" height="100%">
            <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
            <feOffset in="r" dx={split} dy="0" result="r2" />
            <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="gb" />
            <feOffset in="gb" dx={-split} dy="0" result="gb2" />
            <feBlend in="r2" in2="gb2" mode="screen" />
          </filter>
        </svg>
        <AbsoluteFill style={{ filter, transform: `translateX(${jit}px)` }}>
          <ThreeCanvas width={W} height={H} camera={{ position: cm.p, fov: cm.fov, near: 0.03, far: 80 }} onCreated={({ camera }) => camera.lookAt(...cm.t)}>
            <CamSync cam={cm} />
            {shot.set(ctx)}
            {shot.cast.map((a, i) => <ActorTT key={a.who + i} a={a} ts={ts} past={past} talk={a.mute ? 0 : talkOf(SPEAKER_OF[a.who] ?? a.who, t)} />)}
          </ThreeCanvas>
        </AbsoluteFill>
        <Film f={f} g={g} />
        {shot.overlay?.(ctx)}
        {tape ? <Tape f={f} u={tape.u} kind={tape.kind} W={W} H={H} /> : null}
        {page && !getInputProps().clean ? ( // clean=1: caption-free stills for the cover
          <div style={{ position: 'absolute', left: 40, right: 40, top: H / 2 - 70, textAlign: 'center', filter: `blur(${10 * (1 - prog(t, page.start - 0.04, page.start + 0.12, 'out'))}px)`, opacity: prog(t, page.start - 0.04, page.start + 0.1), transform: `translateY(${24 * (1 - prog(t, page.start - 0.04, page.start + 0.14, 'out'))}px)` }}>
            {page.words.map((wi, k) => {
              const w = cfg.words[wi]; const raw = w.text; const pop = /^\*.*\*[^*]*$/.test(raw) && !/^\w\*+/.test(raw);
              const colour = pop ? '#FF4040' : SPEAKER_COLOUR[w.speaker] ?? GUEST_COLOUR;
              return <span key={wi} style={{ display: 'inline-block', marginRight: k < page.words.length - 1 ? 22 : 0, fontFamily: 'Inter', fontWeight: 900, fontSize: 120, color: colour, textShadow: OUTLINE }}>{pop ? raw.replace(/^\*/, '').replace(/\*([^*]*)$/, '$1') : raw}</span>;
            })}
          </div>
        ) : null}
      </AbsoluteFill>
    );
  };
  return { Comp, frames: Math.ceil(cfg.total * 30) };
};

// ---------- the old looks: head-space accessories (head radius ~0.118; face front at z ~0.12) ----------
const HM: React.FC<{ c: string; r?: number }> = ({ c, r = 0.8 }) => <meshStandardMaterial color={c} roughness={r} />;
/** 2019: hipster beard, man-bun, big round glasses */
export const Hipster2019: React.FC = () => (
  <group>
    <mesh position={[0, -0.128, 0.06]} scale={[0.95, 0.5, 0.62]}><sphereGeometry args={[0.1, 24, 18]} /><HM c="#6B4A2E" r={0.95} /></mesh>
    <mesh position={[0, -0.03, 0.122]} scale={[1.5, 0.4, 0.5]}><sphereGeometry args={[0.035, 16, 10]} /><HM c="#6B4A2E" /></mesh>
    <mesh position={[0, 0.16, -0.03]}><sphereGeometry args={[0.06, 20, 16]} /><HM c="#3B2618" r={0.95} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.045, 0.03, 0.132]}><torusGeometry args={[0.036, 0.006, 8, 24]} /><HM c="#111" r={0.3} /></mesh>)}
    <mesh position={[0, 0.03, 0.135]}><boxGeometry args={[0.02, 0.005, 0.005]} /><HM c="#111" /></mesh>
  </group>
);
/** 2022: lockdown hair (a huge mop), the face mask pulled down under the chin */
export const Lockdown2022: React.FC = () => (
  <group>
    {Array.from({ length: 11 }).map((_, i) => { const a = (i / 11) * Math.PI * 2; return <mesh key={i} position={[Math.cos(a) * 0.08, 0.11 + Math.sin(a * 2) * 0.015, Math.sin(a) * 0.06 - 0.01]}><sphereGeometry args={[0.06, 14, 10]} /><HM c="#3B2618" r={0.95} /></mesh>; })}
    <mesh position={[0, 0.16, -0.01]}><sphereGeometry args={[0.075, 16, 12]} /><HM c="#3B2618" r={0.95} /></mesh>
    <mesh position={[0, -0.112, 0.06]} rotation={[0.5, 0, 0]} scale={[1, 0.5, 0.8]}><sphereGeometry args={[0.085, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /><HM c="#8EC5E8" r={0.9} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.1, -0.06, 0.0]} rotation={[0, 0, s * 0.6]}><torusGeometry args={[0.05, 0.004, 6, 16, Math.PI]} /><HM c="#F2F2F2" /></mesh>)}
  </group>
);

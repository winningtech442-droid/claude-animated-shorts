// The time-travel spice (WIB rules 2b), built once for EP27 and meant to be reused: a VHS rewind into the past,
// a black-and-white past with grain, vignette and flicker, era head props for the old looks, and a fast-forward back
// to colour. One call: timeTravel(shots, [[rewindStart, todayAt], ...]) wraps every shot's overlay. Put a rewind shot
// (rewindShot(prev, t0, t1)) where the picture should run backwards. Captions are drawn after shot overlays by kit3,
// so they stay in colour and readable throughout.
import React from 'react';
import { AbsoluteFill } from 'remotion';
import type { Shot, Actor, Key3, Ctx } from '../kit3';
import { clamp, prog } from '../kit3';

export type PastRange = [number, number]; // [rewind start (just before the year word), the moment we are back "today"]
export const REWIND = 0.75, FF = 0.4;

/** A shot that replays the last REWIND*speed seconds of `prev` backwards, fast. Lips stay shut. */
export const rewindShot = (prev: Shot, t0: number, t1: number, speed = 3): Shot => {
  const end = t0 - prev.t0; // prev's local time at the cut
  const back = (ts: number) => Math.max(0, end - ts * speed);
  const revKeys = <T,>(keys: [number, T, any?][]): [number, T, any?][] => {
    // the reversed timeline: a key at prev time k plays at (end - k) / speed
    const r = keys.map(([k, v, e]) => [(end - k) / speed, v, e] as [number, T, any?]).sort((a, b) => a[0] - b[0]);
    return r;
  };
  const revActor = (a: Actor): Actor => {
    // carry forward so every key is complete before flipping the order
    let acc = {}; const full = a.keys.map(([k, p, e]) => { acc = { ...acc, ...p }; return [k, { ...acc }, e] as Key3; });
    return { ...a, mute: true, keys: revKeys(full) as Key3[], heldL: a.heldL ? (ts) => a.heldL!(back(ts)) : undefined, heldR: a.heldR ? (ts) => a.heldR!(back(ts)) : undefined };
  };
  return {
    id: `${prev.id}-rew`, t0, t1,
    cam: revKeys(prev.cam) as Shot['cam'],
    set: (c) => prev.set({ ...c, ts: back(c.ts), t: prev.t0 + back(c.ts) }),
    cast: prev.cast.map(revActor),
    shake: [[0.05, 1], [0.3, 0.7], [0.55, 0.8]],
    overlay: (c) => prev.overlay?.({ ...c, ts: back(c.ts), t: prev.t0 + back(c.ts) }),
  };
};

// ---------- the looks ----------
const hash = (n: number) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
/** Rolling VHS tracking bands, a little colour fringe, and an OSD label in the corner. */
const Tape: React.FC<{ t: number; k: number; label: string }> = ({ t, k, label }) => {
  const f = Math.floor(t * 30);
  const bands = Array.from({ length: 6 }).map((_, i) => {
    const y = ((hash(i + 1) * 1920 - t * 2600 * (0.7 + 0.5 * hash(i + 9))) % 1920 + 1920) % 1920;
    const h = 8 + 40 * hash(i + 3);
    return <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: y, height: h, background: `rgba(255,255,255,${0.18 + 0.22 * hash(i + f)})`, mixBlendMode: 'screen', transform: `translateX(${(hash(f + i) - 0.5) * 60}px)` }} />;
  });
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', opacity: k }}>
      {/* RGB split: red and cyan ghosts pushed sideways over the picture */}
      <AbsoluteFill style={{ background: 'rgba(255,0,40,0.10)', mixBlendMode: 'screen', transform: `translateX(${8 + 6 * hash(f)}px)` }} />
      <AbsoluteFill style={{ background: 'rgba(0,220,255,0.10)', mixBlendMode: 'screen', transform: `translateX(${-8 - 6 * hash(f + 1)}px)` }} />
      {bands}
      {/* a noisy strip at the bottom like a mistracked tape head */}
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 40 + 30 * hash(f), height: 26, background: 'repeating-linear-gradient(90deg, rgba(255,255,255,.55) 0 7px, rgba(0,0,0,.3) 7px 13px)', transform: `translateX(${(hash(f + 5) - 0.5) * 120}px)` }} />
      <div style={{ position: 'absolute', left: 70, top: 120, fontFamily: '"JetBrains Mono", monospace', fontWeight: 500, fontSize: 84, color: '#FFFFFF', letterSpacing: 4,
        textShadow: '4px 4px 0 #000, -2px 0 0 rgba(255,0,60,.8), 2px 0 0 rgba(0,220,255,.8)', opacity: Math.floor(t * 4) % 2 ? 1 : 0.85 }}>{label}</div>
    </AbsoluteFill>
  );
};
/** The past: grey picture, grain, a soft vignette, a faint flicker. `sat` 1 = full black and white. */
const OldFilm: React.FC<{ t: number; sat: number }> = ({ t, sat }) => {
  const f = Math.floor(t * 30);
  const flicker = 0.92 + 0.08 * hash(f * 3.1);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: '#808080', mixBlendMode: 'saturation', opacity: sat }} />
      <AbsoluteFill style={{ background: `rgba(20,14,8,${0.16 * sat})`, mixBlendMode: 'multiply' }} />
      <AbsoluteFill style={{ opacity: 0.22 * sat, mixBlendMode: 'overlay' }}>
        <svg width="1080" height="1920"><filter id={`g${f}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 97} /></filter><rect width="1080" height="1920" filter={`url(#g${f})`} /></svg>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 48%, rgba(0,0,0,${0.62 * sat}) 100%)` }} />
      <AbsoluteFill style={{ background: `rgba(255,250,235,${(1 - flicker) * 1.2 * sat})` }} />
      {/* a hair and a scratch now and then */}
      {hash(f + 11) > 0.6 ? <div style={{ position: 'absolute', top: 0, bottom: 0, left: 100 + 880 * hash(f + 2), width: 2, background: `rgba(255,255,255,${0.35 * sat})` }} /> : null}
    </AbsoluteFill>
  );
};

/** Wrap every shot's overlay with the time-travel looks for the given past ranges. */
export const timeTravel = (shots: Shot[], ranges: PastRange[]): Shot[] => shots.map((s) => ({
  ...s,
  overlay: (c) => {
    const t = c.t;
    let node: React.ReactNode = null;
    for (const [r0, today] of ranges) {
      if (t >= r0 && t < r0 + REWIND) {
        // during the rewind the picture greys out as it runs backwards
        node = <><OldFilm t={t} sat={prog(t, r0 + REWIND * 0.4, r0 + REWIND)} /><Tape t={t} k={1 - prog(t, r0 + REWIND - 0.08, r0 + REWIND)} label="◀◀ REWIND" /></>;
      } else if (t >= r0 + REWIND && t < today) {
        node = <OldFilm t={t} sat={1} />;
      } else if (t >= today && t < today + FF) {
        const k = prog(t, today, today + FF);
        node = <><OldFilm t={t} sat={clamp(1 - k * 1.6)} /><Tape t={t} k={1 - prog(t, today + FF - 0.1, today + FF)} label="▶▶ FF" /></>;
      }
    }
    // `pop`: shot overlays that keep their colour over the black-and-white past (chart numbers that must pop)
    const pop = (s as Shot & { pop?: (x: Ctx) => React.ReactNode }).pop;
    return <>{s.overlay?.(c)}{node}{pop?.(c)}</>;
  },
}));

// ---------- era head props (Look.headProp, head space: R = 0.118, face toward +z) ----------
const Mat: React.FC<{ c: string; r?: number }> = ({ c, r = 0.9 }) => <meshStandardMaterial color={c} roughness={r} />;
/** a tall 60s beehive */
export const Beehive: React.FC<{ c: string }> = ({ c }) => (
  <group>
    <mesh position={[0, 0.17, -0.02]} scale={[0.95, 1.45, 0.95]}><sphereGeometry args={[0.1, 24, 18]} /><Mat c={c} /></mesh>
    <mesh position={[0, 0.27, -0.03]} scale={[0.7, 0.8, 0.7]}><sphereGeometry args={[0.09, 20, 14]} /><Mat c={c} /></mesh>
    <mesh position={[0, 0.09, 0.075]} rotation={[0.5, 0, 0]} scale={[1.6, 0.6, 0.6]}><sphereGeometry args={[0.05, 16, 10]} /><Mat c={c} /></mesh>
  </group>
);
/** a big droopy moustache */
export const Moustache: React.FC<{ c: string }> = ({ c }) => (
  <group position={[0, -0.042, 0.128]}>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.03, -0.004, 0]} rotation={[0, 0, s * -0.35]} scale={[1.7, 0.75, 0.7]}><sphereGeometry args={[0.024, 14, 10]} /><Mat c={c} /></mesh>)}
  </group>
);
/** a 90s centre-parted "curtains" haircut */
export const Curtains: React.FC<{ c: string }> = ({ c }) => (
  <group>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.055, 0.075, 0.07]} rotation={[0.3, 0, s * -0.55]} scale={[1.25, 0.6, 0.8]}><sphereGeometry args={[0.06, 16, 12]} /><Mat c={c} /></mesh>)}
    <mesh position={[0, 0.1, -0.005]} scale={[1.05, 0.55, 1.05]}><sphereGeometry args={[0.125, 24, 16]} /><Mat c={c} /></mesh>
  </group>
);
/** a 2000s bucket hat */
export const BucketHat: React.FC<{ c: string }> = ({ c }) => (
  <group position={[0, 0.1, 0]} rotation={[-0.08, 0, 0]}>
    <mesh position={[0, 0.03, 0]}><cylinderGeometry args={[0.1, 0.122, 0.09, 28]} /><Mat c={c} /></mesh>
    <mesh position={[0, -0.015, 0]}><cylinderGeometry args={[0.155, 0.175, 0.012, 28]} /><Mat c={c} /></mesh>
    <mesh position={[0, 0.076, 0]}><cylinderGeometry args={[0.098, 0.1, 0.004, 28]} /><Mat c={c} /></mesh>
  </group>
);

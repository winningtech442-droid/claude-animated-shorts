// Time-travel spice (WIB rules 2b), built once for EP25 and meant to be reused: one call, pastRanges.
//   pastRanges: [[tYear, tToday, 'rewind']]  -> a VHS rewind starting 0.1 s before the year word (0.75 s, the last
//   ~2.25 s of the shot played backwards at 3x), black and white with grain, vignette and flicker until tToday, then a
//   0.4 s fast-forward (the past shot runs forward at 3x, colour snapping back) into the "today" shot.
// Everything is a pure function of real time t: sceneTime(t) remaps the picture, grade(t) says what to draw on top.
// Captions are drawn outside the graded layer, so they stay in colour and readable.
import React from 'react';
import { AbsoluteFill } from 'remotion';

export type PastRange = [number, number, 'rewind'];
export const RW_LEAD = 0.1, RW_LEN = 0.75, RW_SPEED = 3, FF_LEN = 0.4, FF_SPEED = 3;

/** where the picture is at real time t (shots, camera and actors use this; captions and lip flap use t) */
export const sceneTime = (t: number, ranges: PastRange[]) => {
  for (const [y, today] of ranges) {
    const r0 = y - RW_LEAD, r1 = r0 + RW_LEN;
    if (t >= r0 && t < r1) return r0 - RW_SPEED * (t - r0); // backwards, fast
    if (t >= today && t < today + FF_LEN) return today + FF_LEN - FF_SPEED * FF_LEN + FF_SPEED * (t - today); // forwards, fast
  }
  return t;
};
/** the past shots must start where the rewind ends */
export const pastStart = (tYear: number) => tYear - RW_LEAD + RW_LEN;

export type Grade = { rw: number; ff: number; bw: number; k: number };
export const gradeAt = (t: number, ranges: PastRange[]): Grade => {
  for (const [y, today] of ranges) {
    const r0 = y - RW_LEAD, r1 = r0 + RW_LEN;
    if (t >= r0 && t < r1) return { rw: 1, ff: 0, bw: Math.max(0, (t - (r1 - 0.2)) / 0.2), k: (t - r0) / RW_LEN };
    if (t >= r1 && t < today) return { rw: 0, ff: 0, bw: 1, k: 0 };
    if (t >= today && t < today + FF_LEN) return { rw: 0, ff: 1, bw: 1 - (t - today) / FF_LEN, k: (t - today) / FF_LEN };
  }
  return { rw: 0, ff: 0, bw: 0, k: 0 };
};
export const isPast = (t: number, ranges: PastRange[]) => gradeAt(t, ranges).bw > 0.5;

/** CSS filter for the 3D layer */
export const gradeFilter = (g: Grade, t: number) => {
  const flick = g.bw > 0 ? 1 + 0.035 * Math.sin(t * 61) * Math.sin(t * 23.7) : 1;
  const parts = [`grayscale(${g.bw.toFixed(3)})`];
  if (g.bw > 0) parts.push(`contrast(${(1 + 0.12 * g.bw).toFixed(3)})`, `brightness(${(flick * (1 - 0.04 * g.bw)).toFixed(3)})`, `sepia(${(0.08 * g.bw).toFixed(3)})`);
  if (g.rw) parts.push('saturate(1.3)', 'contrast(1.08)');
  return parts.join(' ');
};
/** jitter for the 3D layer while the tape rewinds (px), frame-stable */
export const gradeShift = (g: Grade, f: number): [number, number] => g.rw || g.ff ? [((f * 7919) % 13) - 6, ((f * 104729) % 7) - 3] : [0, 0];

const VCR: React.CSSProperties = { fontFamily: '"JetBrains Mono", monospace', fontWeight: 800, color: '#FFFFFF', textShadow: '3px 3px 0 #000, 0 0 12px rgba(255,255,255,.6)', letterSpacing: 4 };

/** everything drawn over the 3D layer (but under the captions) */
export const TimeFX: React.FC<{ g: Grade; t: number; f: number; label?: string }> = ({ g, t, f, label }) => {
  if (!g.rw && !g.ff && !g.bw) return null;
  const seed = f % 997;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {g.bw > 0 ? <>
        {/* film grain: an SVG noise tile, re-seeded every frame */}
        <svg width="100%" height="100%" style={{ position: 'absolute', inset: 0, opacity: 0.16 * g.bw, mixBlendMode: 'overlay' }}>
          <filter id={`gr${seed}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} /><feColorMatrix type="saturate" values="0" /></filter>
          <rect width="100%" height="100%" filter={`url(#gr${seed})`} />
        </svg>
        <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 45%, rgba(0,0,0,${0.55 * g.bw}) 100%)` }} />
        {/* a couple of scratches */}
        {[0, 1].map((i) => { const x = ((seed * (37 + i * 11)) % 1080); return (f + i) % 5 < 2 ? <div key={i} style={{ position: 'absolute', left: x, top: 0, width: 2, height: 1920, background: `rgba(255,255,255,${0.18 * g.bw})` }} /> : null; })}
      </> : null}
      {g.rw || g.ff ? <>
        {/* tracking lines rolling up, and a soft RGB fringe band */}
        {[0, 1, 2].map((i) => { const y = 1920 - (((t * (g.rw ? 2600 : 3400)) + i * 700) % 2300); return <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: y, height: 26 + i * 10, background: 'linear-gradient(180deg, rgba(255,255,255,0) 0%, rgba(255,255,255,.55) 45%, rgba(0,0,0,.35) 60%, rgba(255,255,255,0) 100%)', mixBlendMode: 'screen' }} />; })}
        <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.12) 0px, rgba(0,0,0,.12) 2px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 6px)' }} />
        <AbsoluteFill style={{ boxShadow: 'inset 9px 0 0 rgba(255,0,60,.35), inset -9px 0 0 rgba(0,220,255,.35)' }} />
        <div style={{ ...VCR, position: 'absolute', left: 70, top: 150, fontSize: 64 }}>{g.rw ? '◀◀ REWIND' : '▶▶ FF'}</div>
        {g.rw && label ? <div style={{ ...VCR, position: 'absolute', right: 70, top: 150, fontSize: 64, opacity: g.k > 0.35 ? 1 : 0 }}>{label}</div> : null}
      </> : null}
      {g.bw > 0.5 && !g.rw && !g.ff && label ? <div style={{ ...VCR, position: 'absolute', right: 70, top: 150, fontSize: 56, opacity: 0.85 }}>{label}</div> : null}
    </AbsoluteFill>
  );
};

// ---------- era accessories (Look.headExtra, head space: head centre at 0, face towards +z, R ~ 0.118) ----------
const M: React.FC<{ c: string; r?: number }> = ({ c, r = 0.9 }) => <meshStandardMaterial color={c} roughness={r} />;
export const Moustache: React.FC<{ c?: string }> = ({ c = '#2A1A10' }) => (
  <group position={[0, -0.036, 0.122]}>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.026, -0.004, 0]} rotation={[0, 0, s * -0.35]} scale={[1.9, 0.75, 0.8]}><sphereGeometry args={[0.02, 14, 10]} /><M c={c} /></mesh>)}
    <mesh scale={[1.6, 0.8, 0.85]}><sphereGeometry args={[0.018, 14, 10]} /><M c={c} /></mesh>
  </group>
);
export const FlatCap: React.FC<{ c?: string }> = ({ c = '#6E6253' }) => (
  <group position={[0, 0.088, 0.004]} rotation={[0.16, 0, 0]}>
    <mesh scale={[1, 0.36, 1.08]}><sphereGeometry args={[0.13, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2]} /><M c={c} /></mesh>
    <mesh position={[0, 0.004, 0.115]} rotation={[0.1, 0, 0]} scale={[1, 0.12, 0.55]}><sphereGeometry args={[0.1, 20, 10]} /><M c={c} /></mesh>
    <mesh position={[0, 0.01, 0]}><cylinderGeometry args={[0.131, 0.133, 0.012, 28]} /><M c="#4E4438" /></mesh>
  </group>
);
export const BigGlasses: React.FC = () => (
  <group position={[0, 0.03, 0.137]}>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.045, -0.004, 0]} scale={[1, 1.12, 1]}><torusGeometry args={[0.04, 0.006, 8, 28]} /><M c="#3A2A1E" r={0.4} /></mesh>)}
    <mesh position={[0, 0.006, 0]}><boxGeometry args={[0.012, 0.006, 0.006]} /><M c="#3A2A1E" /></mesh>
  </group>
);
export const Beehive: React.FC<{ c?: string }> = ({ c = '#7A4E2C' }) => (
  <group>
    <mesh position={[0, 0.15, -0.02]} scale={[0.9, 1.55, 0.92]}><sphereGeometry args={[0.105, 28, 20]} /><M c={c} /></mesh>
    <mesh position={[0, 0.05, -0.01]} scale={[1.02, 0.9, 1.0]}><sphereGeometry args={[0.125, 28, 20, 0, Math.PI * 2, 0, Math.PI * 0.55]} /><M c={c} /></mesh>
    <mesh position={[0, 0.215, 0.05]} rotation={[0.5, 0, 0]}><torusGeometry args={[0.055, 0.008, 8, 24]} /><M c="#E04A7A" r={0.5} /></mesh>
  </group>
);
/** 90s curtains: a centre parting with two floppy wings */
export const Curtains: React.FC<{ c?: string }> = ({ c = '#16110E' }) => (
  <group position={[0, 0.07, 0.07]}>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.05, 0, 0]} rotation={[0.5, 0, s * 0.5]} scale={[1.3, 0.5, 0.9]}><sphereGeometry args={[0.05, 14, 10]} /><M c={c} /></mesh>)}
  </group>
);

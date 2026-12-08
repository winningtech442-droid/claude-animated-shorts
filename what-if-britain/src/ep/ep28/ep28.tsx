// EP28 Stuck at Sea (What the World Wants, Part 4: Christmas shipping). TEST BUILD: the cold open only (voice lines 1-6).
// Every time comes from src/episodes/ep28/lines.json. 1 bait | 2-3 Booth | 4-6 the what-if quay at teatime.
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep28/words.json';
import lines from '../../episodes/ep28/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp } from '../kit3';
import { Quay, Booth, Clipboard, Container, Avalanche, Splash, swingAt, CRANE, CTR, QUAY, MATE_SPOT, CONTAINER_COLOURS } from './sets';

const PI = Math.PI;
type V3 = [number, number, number];
const LN = lines as { i: number; start: number; end: number }[];
const S = (n: number) => LN.find((l) => l.i === n)!.start;
const E = (n: number) => LN.find((l) => l.i === n)!.end;

// ---------- helpers (as EP27) ----------
const from = (a: Actor, t0: number): Actor => ({
  ...a, keys: a.keys.map(([t, p, e]) => [t - t0, p, e] as Key3),
  heldL: a.heldL && ((ts) => a.heldL!(ts + t0)), heldR: a.heldR && ((ts) => a.heldR!(ts + t0)), pin: a.pin && ((ts) => a.pin!(ts + t0)),
  bounce: typeof a.bounce === 'function' ? ((ts) => (a.bounce as (x: number) => number)(ts + t0)) : a.bounce,
  shuffle: a.shuffle?.map(([s0, s1]) => [s0 - t0, s1 - t0] as [number, number]),
});
const shot = (id: string, t0: number, t1: number, c0: [V3, V3, number], c1: [V3, V3, number], set: Shot['set'], cast: Actor[], extra: Partial<Shot> = {}): Shot => ({
  id, t0, t1, cam: [[0, cam(c0[0], c0[1], c0[2])], [t1 - t0, cam(c1[0], c1[1], c1[2]), 'lin']], set, cast: cast.map((a) => from(a, t0)), ...extra,
});
const SEAT = { sit: true, hipL: [88, 8] as [number, number], knL: 88, hipR: [88, 8] as [number, number], knR: 88 };
const STAND = { sit: false, hipL: [0, 3] as [number, number], knL: 0, hipR: [0, 3] as [number, number], knR: 0 };

// ---------- anchors ----------
const T_CUT = E(1);                    // the narrator is cut off: the crane whips
const T_SNEEZE = T_CUT - 0.55;
const T_DOORS = T_CUT + 0.03;
const T_FLUNG = T_CUT + 0.3;
const T_SPLASH = T_CUT + 0.95;
const T_BOOTH = S(2) - 0.05;
const T_B2 = S(3) - 0.1;
const T_SWITCH = E(3) + 0.05;
const T_ALFSAY = E(4) + 0.15;
const T_HORIZON = S(5) + 0.9;
const T_MATE6 = S(6) - 0.15;
const SPLASH_AT: V3 = [-1.0, QUAY.water, -6.2];
const BOLLARD: V3 = [-1.6, 0.44, QUAY.edge + 0.55];

// ---------- the hanging container (a pure function of t) ----------
const Rope: React.FC<{ a: V3; b: V3 }> = ({ a, b }) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  return <mesh position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q}><cylinderGeometry args={[0.035, 0.035, d.length(), 6]} /><meshStandardMaterial color="#2A2D33" /></mesh>;
};
const Hanging: React.FC<{ t: number }> = ({ t }) => {
  const { p, ax, az } = swingAt(t, T_CUT);
  const door = t > T_DOORS ? 1.9 * prog(t, T_DOORS, T_DOORS + 0.25, 'out') : 0;
  const top: V3 = [p[0], p[1] + CTR.h / 2, p[2]];
  return (
    <group>
      <Rope a={[CRANE.x, CRANE.y - 0.2, CRANE.z]} b={top} />
      <group position={p} rotation={[az * 0.1, 0, -ax * 0.22]}><Container c={CONTAINER_COLOURS[0]} door={door} /></group>
    </group>
  );
};
const REMOTE: React.FC<{ hot: boolean }> = ({ hot }) => (
  <group position={[0, -0.05, 0.04]}>
    <mesh><boxGeometry args={[0.05, 0.11, 0.025]} /><meshStandardMaterial color="#222" /></mesh>
    <mesh position={[0, 0.025, 0.014]}><sphereGeometry args={[0.013, 10, 8]} /><meshStandardMaterial color="#E02424" emissive="#FF3030" emissiveIntensity={hot ? 4 : 0.4} toneMapped={false} /></mesh>
  </group>
);

const day = (t: number, extra: React.ReactNode = null) => (
  <Quay t={t} stacks={1}>
    <Hanging t={t} />
    <Avalanche t={t} t0={T_DOORS + 0.08} tCut={T_CUT} />
    <group position={SPLASH_AT} scale={2.6}><Splash t={t} t0={T_SPLASH} at={[0, 0, 0]} /></group>
    {extra}
  </Quay>
);
const night = (t: number, extra: React.ReactNode = null) => (
  <Quay t={t} dusk={0.7} sw={0.55} ships={1} hatch stacks={0}>
    <Hanging t={t} />
    {extra}
  </Quay>
);

// ---------- Alfie rides the container, then is flung into the harbour ----------
const rideKeys = (): Key3[] => {
  const ks: Key3[] = [];
  for (let t = 0; t < T_CUT; t += 0.1) {
    const { p, ax } = swingAt(t, T_CUT);
    const w = Math.sin(t * 5);
    ks.push([t, { x: p[0], y: p[1] + CTR.h / 2, z: p[2], ry: 0.15 - ax, ...STAND, shL: [150 + 10 * w, 20], elL: 10, shR: [150 - 10 * w, 20], elR: 10, handL: 'open', handR: 'open', face: 'laugh', headNod: -6 + 4 * w, headTurn: 0, rz: -ax * 0.22 }, 'lin']);
  }
  return ks;
};
const alfBait: Actor = {
  who: 'lead', seed: 0.3, bounce: (t) => (t < T_CUT - 0.1 ? 1 : 0),
  keys: [
    ...rideKeys(),
    [T_CUT, { ...(() => { const { p } = swingAt(T_CUT, T_CUT); return { x: p[0], y: p[1] + CTR.h / 2, z: p[2] }; })(), face: 'shock', shL: [170, 20], elL: 5, shR: [170, 20], elR: 5 }],
    // the whip throws him: up and out over the harbour
    [T_FLUNG, { x: -0.8, y: 5.0, z: -3.0, ry: 0.4, rx: 0.9, fz: 0.6, face: 'scream' }, 'out'],
    [T_SPLASH - 0.02, { x: SPLASH_AT[0], y: QUAY.water + 0.3, z: SPLASH_AT[2], rx: 1.3, fz: 1.4, face: 'scream' }, 'in'],
    [T_SPLASH + 0.05, { y: QUAY.water - 1.5, vis: 0 }],
    // dusk: he's out and sat dripping on the bollard
    [T_SWITCH, { x: BOLLARD[0], y: BOLLARD[1] + 0.05, z: BOLLARD[2], ry: 0.4, rx: 0, rz: 0, fz: 0, vis: 1, ...SEAT, spine: 12, face: 'worried', shL: [30, 30], elL: 40, shR: [30, 30], elR: 40, handL: 'open', handR: 'open', headNod: 14, headTurn: -20 }],
    [S(5) - 0.3, { headNod: 4, headTurn: 0 }],
    [S(5), { face: 'disbelief', headTurn: -45, headNod: 0, shR: [100, 50], elR: 10, handR: 'point' }, 'out'],
    [E(5), { face: 'angry' }],
  ],
};
const mateBait: Actor = {
  who: 'mate', seed: 2.2,
  heldR: (t) => (t < T_SNEEZE + 0.12 ? <REMOTE hot={t > T_CUT - 1.0} /> : null),
  keys: [
    [0, { x: MATE_SPOT[0], y: 0, z: MATE_SPOT[2], ry: -0.1, ...STAND, shR: [40, 18], elR: 35, handR: 'fist', shL: [12, 15], elL: 20, face: 'smug', headNod: -22, headTurn: 8 }],
    [T_SNEEZE - 1.2, { face: 'smug', headNod: -30, headTurn: -6 }],
    [T_SNEEZE - 0.15, { face: 'worried', headNod: -34, shR: [45, 18] }],
    [T_SNEEZE + 0.12, { face: 'scream', headNod: 24, spine: -8, shR: [140, 30], elR: 20, shL: [130, 30], elL: 20 }, 'out'],
    [T_CUT + 0.25, { face: 'shock', headNod: -6, spine: 0, shR: [150, 30], elR: 20, shL: [150, 30], elL: 20 }],
    // buried under the avalanche
    [T_CUT + 0.8, { y: -0.35, crouch: 0.6, spine: 24, face: 'scream' }],
    // dusk: dug out and dazed on the bare quay
    [T_SWITCH, { x: 0.9, y: 0, z: 0.9, ry: -0.3, crouch: 0, spine: 0, ...STAND, face: 'disbelief', shL: [30, 20], elL: 30, shR: [30, 20], elR: 30, handL: 'open', handR: 'open', headNod: 6, headTurn: 18 }],
    [S(4), { face: 'worried', shL: [70, 30], elL: 40, shR: [70, 30], elR: 40, headTurn: -8 }],
    [S(4) + 0.6, { shL: [95, 40], elL: 20, shR: [95, 40], elR: 20 }],
    [T_MATE6, { x: 0.4, ry: PI - 0.25, shR: [100, -15], elR: 5, handR: 'point', face: 'shock', headNod: -4, headTurn: 0 }, 'out'],
  ],
};

const s1 = shot('ride', 0, 3.2,
  [[0.2, 3.4, 3.9], [-0.1, 4.25, -0.9], 48], [[0.0, 3.5, 3.6], [-0.1, 4.3, -0.9], 46], (c) => day(c.t), [alfBait]);
const s2 = shot('remote', 3.2, 6.6,
  [[1.8, 1.4, 3.4], [0.5, 1.9, 0.6], 54], [[1.4, 1.35, 2.9], [0.6, 1.9, 0.8], 50], (c) => day(c.t), [mateBait, alfBait]);
const s3 = shot('whip', 6.6, 8.45,
  [[0.9, 1.6, 6.4], [-0.2, 2.6, -0.4], 58], [[0.7, 1.7, 6.2], [-0.4, 2.3, -0.8], 58], (c) => day(c.t), [alfBait, mateBait], { shake: [[T_CUT - 6.6, 0.8], [T_CUT - 6.6 + 0.6, 0.5]] });
const s4 = shot('splash', 8.45, T_BOOTH,
  [[2.6, 1.6, 2.2], [-0.8, 1.6, -3.6], 64], [[2.4, 1.2, 1.4], [-1.0, 0.0, -5.4], 58], (c) => day(c.t), [alfBait], { shake: [[T_SPLASH - 8.45, 0.7]] });

// ---------- the Booth ----------
const producer = (keys: Key3[]): Actor => ({ who: 'producer', seed: 1.7, keys, heldL: () => <Clipboard /> });
const prodBase = { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8] as [number, number], elL: 75, twL: 30, handL: 'fist' as const, shR: [10, 10] as [number, number], elR: 20 };
const booth1: Shot = {
  id: 'booth-prod', t0: T_BOOTH, t1: T_B2,
  cam: [[0, cam([0.05, 1.55, 2.2], [0.75, 1.25, -0.2], 44)], [T_B2 - T_BOOTH, cam([0.15, 1.55, 1.95], [0.75, 1.28, -0.2], 44), 'lin']],
  shake: [[0.1, 0.4]], set: () => <Booth />,
  cast: [from(producer([
    [T_BOOTH, { ...prodBase, face: 'angry', spine: 4 }],
    [T_BOOTH + 0.12, { face: 'scream', shR: [150, 30], elR: 30, handR: 'fist' }],
    [T_BOOTH + 0.7, { shR: [108, 20], elR: 6, handR: 'point', face: 'scream', headTurn: -10 }, 'out'],
  ]), T_BOOTH)],
};
const narrator: Actor = {
  who: 'narrator', seed: 0.9,
  keys: [
    [T_B2, { x: 0, y: 0.04, z: 0.02, ry: PI, ...SEAT, spine: 8, shL: [50, 10], elL: 60, shR: [50, 10], elR: 60, face: 'neutral' }],
    [T_B2 + 0.15, { spine: 20, shL: [40, 10], elL: 90, shR: [40, 10], elR: 90, headNod: 22 }, 'out'],
  ],
};
const booth2: Shot = {
  id: 'booth-narr', t0: T_B2, t1: T_SWITCH,
  cam: [[0, cam([-0.6, 1.7, 2.1], [0.2, 1.0, -0.5], 48)], [T_SWITCH - T_B2, cam([-0.5, 1.68, 1.9], [0.2, 1.0, -0.5], 48), 'lin']],
  set: () => <Booth />,
  cast: [from(narrator, T_B2), from(producer([[T_B2, { ...prodBase, face: 'worried', spine: 8 }], [T_B2 + 0.5, { face: 'shock', spine: 12 }]]), T_B2)],
};

// ---------- the drop: the same quay at teatime, the what-if ----------
const d1 = shot('bare', T_SWITCH, T_ALFSAY,
  [[-0.2, 1.5, 4.4], [-0.3, 1.0, -0.4], 58], [[-0.2, 1.45, 3.9], [-0.3, 1.0, -0.5], 56],
  (c) => night(c.t), [alfBait, mateBait], { sw: 1, crack: 0.05, shake: [[0.4, 0.3]] });
const d2 = shot('who', T_ALFSAY, T_HORIZON,
  [[0.6, 1.3, 1.4], [-1.6, 0.95, QUAY.edge + 0.55], 38], [[0.2, 1.3, 1.0], [-1.6, 0.97, QUAY.edge + 0.55], 36],
  (c) => night(c.t), [alfBait], { sw: 1 });
const d3 = shot('parked', T_HORIZON, T_MATE6,
  [[-1.0, 1.4, -0.2], [-0.3, 1.3, -30], 72], [[-1.0, 1.4, -0.5], [-0.3, 1.3, -30], 64],
  (c) => night(c.t), [], { sw: 1, onScreen: ['alfie'] });
const TEND = E(6) + 0.6;
const d4 = shot('all', T_MATE6, TEND,
  [[0.2, 1.3, 1.9], [0.1, 1.3, -20], 66], [[0.15, 1.35, 1.2], [0.1, 1.3, -20], 56],
  (c) => night(c.t), [mateBait], { sw: 1 });

const BOOST = 2.6;
const boost = (sh: Shot): Shot => {
  if (sh.cam.length !== 2) return sh;
  const [[t0, c0, e0], [t1, c1, e1]] = sh.cam;
  const B = (a: number[], b: number[]) => b.map((x, i) => x - (x - a[i]) * BOOST) as V3;
  return { ...sh, cam: [[t0, { p: B(c0.p, c1.p), t: B(c0.t, c1.t), fov: c1.fov - (c1.fov - c0.fov) * BOOST }, e0], [t1, c1, e1 ?? 'lin']] };
};

export const TOTAL = TEND;
export const ep28 = makeEpisode3({
  id: 'ep28',
  shots: [s1, s2, s3, s4, booth1, booth2, d1, d2, d3, d4].map(boost),
  words: words as any,
  total: TOTAL,
  blackAt: TOTAL,
  title: { at: 99, until: 100 },
  hook: { node: <>Christmas <span style={{ color: '#FFD43B' }}>postage</span>?</>, until: 3.0 },
});
void lerp;

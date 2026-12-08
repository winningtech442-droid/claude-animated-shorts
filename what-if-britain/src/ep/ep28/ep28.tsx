// EP28 Stuck at Sea (What the World Wants, Part 4: Christmas shipping). TEST BUILD: the cold open only (voice lines 1-6).
// Every time comes from src/episodes/ep28/lines.json. 1 bait | 2-3 Booth | 4-6 the what-if quay at teatime.
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep28/words.json';
import lines from '../../episodes/ep28/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp } from '../kit3';
import { Quay, Booth, Clipboard, Container, Present, Splash, Spray, Speedboat, Buoy, waveH, swingAt, BOAT, CRANE, CTR, QUAY, CONTAINER_COLOURS } from './sets';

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
const T_CUT = E(1);                    // the narrator is cut off: the boat hits the buoy
const T_SPLASH = T_CUT + 0.95;
const T_BOOTH = S(2) - 0.05;
const T_B2 = S(3) - 0.1;
const T_SWITCH = E(3) + 0.05;
const T_ALFSAY = E(4) + 0.15;
const T_HORIZON = S(5) + 0.9;
const T_MATE6 = S(6) - 0.15;
const SPLASH_AT: V3 = [0.5, QUAY.water, -5.4];
const BOLLARD: V3 = [-1.6, 0.44, QUAY.edge + 0.55];
const W = QUAY.water;

// ---------- the speedboat run (a pure function of t) ----------
// the boat jumps a roller at each of these (start, airtime, height); it slams down at start + airtime
const JUMPS: [number, number, number][] = [[1.2, 0.5, 0.55], [2.4, 0.6, 0.95], [4.15, 0.85, 1.6], [5.6, 0.5, 0.75]];
const LANDS = JUMPS.map(([a, d]) => a + d);
const BUOY: V3 = [0.65, W, -9.2];
const zAt = (t: number) => (t <= T_CUT ? -50 + 40.2 * Math.pow(Math.max(0, t) / T_CUT, 0.9) : -9.8 - 0.7 * (1 - Math.exp(-(t - T_CUT) * 5)));
const xAt = (t: number) => 1.1 * Math.sin(Math.min(t, T_CUT) * 0.9) - 0.12 * Math.min(t, T_CUT) * 0 ;
export const boatAt = (t: number) => {
  const x = xAt(t), z = zAt(t);
  let air = 0, nose = 0;
  for (const [a, d, h] of JUMPS) { const u = (t - a) / d; if (u > 0 && u < 1) { air += h * 4 * u * (1 - u); nose += -0.45 * h * (1 - 2 * u); } }
  const hb = waveH(x, z - 1.5, t), hf = waveH(x, z + 1.5, t), hl = waveH(x - 0.8, z, t), hr = waveH(x + 0.8, z, t);
  let rx = -Math.atan2(hf - hb, 3) * 1.2 + nose - 0.08, rz = Math.atan2(hr - hl, 1.6) * 1.2 + 0.12 * Math.sin(t * 3.1);
  let y = W + (hb + hf) / 2 + 0.05 + air;
  if (t > T_CUT) { const k = Math.exp(-(t - T_CUT) * 3); rx = 0.55 * k * Math.cos((t - T_CUT) * 9); rz *= 0.5; y = W + waveH(x, z, t) + 0.05 + 0.3 * k; } // stopped dead: the nose digs in and rocks
  const dt = 0.05, vx = (xAt(t + dt) - xAt(t - dt)) / (2 * dt), vz = (zAt(t + dt) - zAt(t - dt)) / (2 * dt);
  const ry = t > T_CUT ? Math.atan2(xAt(T_CUT + 0.01) - xAt(T_CUT - 0.01), 0.3) : Math.atan2(vx, Math.max(vz, 0.1));
  return { p: [x, y, z] as V3, rx, ry, rz, air };
};
/** A point on the boat, from boat-local to world. */
const onBoat = (t: number, local: V3): V3 => {
  const b = boatAt(t);
  const v = new THREE.Vector3(...local).applyEuler(new THREE.Euler(b.rx, b.ry, b.rz, 'XYZ'));
  return [b.p[0] + v.x, b.p[1] + v.y, b.p[2] + v.z];
};
const keepAt = (t: number) => (t < LANDS[1] ? 6 : t < LANDS[2] ? 5 : t < LANDS[3] ? 4 : t < T_CUT ? 3 : 0);
const DROPS = [LANDS[1], LANDS[2], LANDS[3]];       // a present flies off the back at each of these slams
const Flyers: React.FC<{ t: number }> = ({ t }) => (
  <group>
    {DROPS.map((td, i) => {
      const u = t - td; if (u < 0 || u > 1.6) return null;
      const p0 = onBoat(td, [0, 0.9, -1.45]);
      const p: V3 = [p0[0] + (i - 1) * 1.2 * u, Math.max(W, p0[1] + 4 * u - 4.9 * u * u), p0[2] - 5 * u];
      return <group key={i} position={p} rotation={[u * 7, u * 5, u * 3]}><Present i={5 - i} s={0.32} /></group>;
    })}
    {t > T_CUT ? [0, 1, 2].map((i) => {                // the last three carry on over the bow
      const u = t - T_CUT; if (u > 1.4) return null;
      const p0 = onBoat(T_CUT, [(i - 1) * 0.3, 0.9, -1.45]);
      const p: V3 = [p0[0] + (i - 1) * 0.9 * u, Math.max(W, p0[1] + 5 * u - 4.9 * u * u), p0[2] + (4.5 + i) * u];
      return <group key={'b' + i} position={p} rotation={[u * 6, u * 4 * i, u * 2]}><Present i={i} s={0.32} /></group>;
    }) : null}
  </group>
);
const sprayBursts = (() => {
  const bs: { t: number; p: V3; n?: number; v?: number; dir?: V3 }[] = [];
  for (let t = 0.1; t < T_CUT; t += 0.22) bs.push({ t, p: onBoat(t, [(Math.floor(t * 10) % 2 ? 0.8 : -0.8), -0.1, 1.2]), n: 12, v: 2.6, dir: [0, 0, 3] });
  LANDS.forEach((t) => { bs.push({ t, p: onBoat(t, [0, -0.1, 1.0]), n: 50, v: 5.5, dir: [0, 0, 2] }); bs.push({ t: t + 0.05, p: onBoat(t, [0, 0.2, -0.4]), n: 24, v: 3.5 }); });
  bs.push({ t: T_CUT, p: [BUOY[0], W + 0.3, BUOY[2]], n: 50, v: 6, dir: [0, 0, 1] });
  return bs;
})();
const Wake: React.FC<{ t: number }> = ({ t }) => (
  <group>
    {Array.from({ length: 12 }).map((_, k) => {
      const tk = Math.min(t, T_CUT) - 0.1 * (k + 1); if (tk < 0) return null;
      const b = boatAt(tk); const p = onBoat(tk, [0, 0, -2.2]);
      return <mesh key={k} position={[p[0], W + waveH(p[0], p[2], t) + 0.04, p[2]]} rotation={[-PI / 2, 0, b.ry]}><circleGeometry args={[0.45 + 0.22 * k, 14]} /><meshBasicMaterial color="#F4FBFF" transparent opacity={0.75 * (1 - k / 12)} /></mesh>;
    })}
  </group>
);
const BoatNow: React.FC<{ t: number }> = ({ t }) => {
  const b = boatAt(t);
  return <group position={b.p} rotation={[b.rx, b.ry, b.rz]}><Speedboat keep={keepAt(t)} t={t} throttle={t < T_CUT ? 1 : 0} /></group>;
};
const hit = (t: number) => (t > T_CUT ? Math.exp(-(t - T_CUT) * 2.5) * Math.sin((t - T_CUT) * 12) : 0);
const day = (t: number, extra: React.ReactNode = null) => (
  <Quay t={t} stacks={1} waves>
    <Hanging t={t} />
    <BoatNow t={t} />
    <Wake t={t} />
    <Flyers t={t} />
    <Spray t={t} bursts={sprayBursts} />
    <group position={[BUOY[0], W + waveH(BUOY[0], BUOY[2], t) - 0.15, BUOY[2]]}><Buoy hit={hit(t)} /></group>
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

// the hanging container on the crane: a gentle swing (the parcel for later in the episode)
const Rope: React.FC<{ a: V3; b: V3 }> = ({ a, b }) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  return <mesh position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q}><cylinderGeometry args={[0.035, 0.035, d.length(), 6]} /><meshStandardMaterial color="#2A2D33" /></mesh>;
};
function Hanging({ t }: { t: number }) {
  const { p, ax, az } = swingAt(t * 0.5, 1e9);
  return (
    <group>
      <Rope a={[CRANE.x, CRANE.y - 0.2, CRANE.z]} b={[p[0], p[1] + CTR.h / 2, p[2]]} />
      <group position={p} rotation={[az * 0.1, 0, -ax * 0.22]}><Container c={CONTAINER_COLOURS[0]} /></group>
    </group>
  );
}

// ---------- Alfie fights the boat, then is launched into the harbour ----------
const runKeys = (): Key3[] => {
  const ks: Key3[] = [];
  for (let f = 0; f <= Math.floor(T_CUT * 30); f++) {
    const t = f / 30, b = boatAt(t);
    // how hard he's being thrown: spikes at each slam, lifted clean off his feet on the big jump
    let slam = 0; for (const L of LANDS) { const u = t - L; if (u > -0.05 && u < 0.35) slam = Math.max(slam, Math.exp(-u * 9)); }
    const big = JUMPS[2], ub = (t - big[0]) / big[1], lifted = ub > 0.15 && ub < 0.95 ? Math.sin(PI * (ub - 0.15) / 0.8) : 0;
    const oneHand = t > LANDS[3] - 0.05 && t < LANDS[3] + 0.9;   // loses his right hand off the wheel
    const local: V3 = [BOAT.stand[0] + 0.05 * Math.sin(t * 13), BOAT.stand[1] + 0.55 * lifted, BOAT.stand[2] - 0.15 * lifted];
    const p = onBoat(t, local);
    const jit = Math.sin(t * 17) * 0.5 + Math.sin(t * 23) * 0.5;
    ks.push([t, {
      x: p[0], y: p[1], z: p[2], rx: b.rx - 0.9 * lifted, ry: b.ry, rz: b.rz * 1.3 + 0.08 * jit,
      ...STAND, crouch: 0.28 + 0.35 * slam, spine: 18 + 22 * slam - 30 * lifted + 4 * jit,
      hipL: [20 + 50 * lifted + 10 * slam, 12] as [number, number], knL: 35 + 40 * slam + 50 * lifted,
      hipR: [10 - 30 * lifted, 10] as [number, number], knR: 30 + 30 * slam + 70 * lifted,
      shL: [72 + 30 * lifted, 12] as [number, number], elL: 55 - 30 * lifted, handL: 'fist',
      shR: oneHand ? [160 + 15 * Math.sin(t * 14), 45] as [number, number] : [72 + 30 * lifted, 12] as [number, number], elR: oneHand ? 20 : 55 - 30 * lifted, handR: oneHand ? 'open' : 'fist',
      face: lifted > 0.2 || oneHand ? 'scream' : slam > 0.4 ? 'shock' : f % 50 < 25 ? 'angry' : 'scream',
      headNod: -10 + 25 * slam + 6 * jit, headTurn: 6 * jit, headTilt: 8 * Math.sin(t * 5),
    }, 'lin']);
  }
  return ks;
};
const P_CUT = onBoat(T_CUT, BOAT.stand);
const alfBait: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6,
  keys: [
    ...runKeys(),
    // the buoy stops the boat dead: he carries on, over the windscreen, tumbling head over heels
    [T_CUT + 0.3, { x: lerp(P_CUT[0], SPLASH_AT[0], 0.35), y: P_CUT[1] + 2.4, z: lerp(P_CUT[2], SPLASH_AT[2], 0.4), rx: 1.6, rz: 0.3, ...STAND, crouch: 0, spine: 0, knL: 20, knR: 60, hipL: [60, 30], hipR: [-20, 20], shL: [170, 40], elL: 10, shR: [170, 40], elR: 10, handL: 'open', handR: 'open', face: 'scream' }, 'out'],
    [T_SPLASH - 0.02, { x: SPLASH_AT[0], y: W + 0.2, z: SPLASH_AT[2], rx: 3.4, rz: 0.5 }, 'in'],
    [T_SPLASH + 0.05, { y: W - 1.5, vis: 0 }],
    // dusk: he's out and sat dripping on the bollard
    [T_SWITCH, { x: BOLLARD[0], y: BOLLARD[1] + 0.05, z: BOLLARD[2], ry: 0.4, rx: 0, rz: 0, fz: 0, vis: 1, ...SEAT, spine: 12, face: 'worried', shL: [30, 30], elL: 40, shR: [30, 30], elR: 40, handL: 'open', handR: 'open', headNod: 14, headTurn: -20, headTilt: 0 }],
    [S(5) - 0.3, { headNod: 4, headTurn: 0 }],
    [S(5), { face: 'disbelief', headTurn: -45, headNod: 0, shR: [100, 50], elR: 10, handR: 'point' }, 'out'],
    [E(5), { face: 'angry' }],
  ],
};
const mateBait: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    // dusk: on the bare quay
    [T_SWITCH, { x: 0.9, y: 0, z: 0.9, ry: -0.3, ...STAND, face: 'disbelief', shL: [30, 20], elL: 30, shR: [30, 20], elR: 30, handL: 'open', handR: 'open', headNod: 6, headTurn: 18 }],
    [S(4), { face: 'worried', shL: [70, 30], elL: 40, shR: [70, 30], elR: 40, headTurn: -8 }],
    [S(4) + 0.6, { shL: [95, 40], elL: 20, shR: [95, 40], elR: 20 }],
    [T_MATE6, { x: 0.4, ry: PI - 0.25, shR: [100, -15], elR: 5, handR: 'point', face: 'shock', headNod: -4, headTurn: 0 }, 'out'],
  ],
};

/** A camera that rides along with the boat (smoothed, so the boat still bucks in frame). */
const follow = (id: string, t0: number, t1: number, off: V3, aim: V3, fov: [number, number], extra: Partial<Shot> = {}): Shot => {
  const keys: [number, ReturnType<typeof cam>, 'lin'][] = [];
  for (let t = t0; t <= t1 + 1e-6; t += 0.1) {
    const b = boatAt(t), base: V3 = [b.p[0], W + 0.35 + 0.8 * (b.p[1] - W - 0.35), b.p[2]];
    const u = (t - t0) / (t1 - t0);
    keys.push([t - t0, cam([base[0] + off[0], base[1] + off[1], base[2] + off[2] - 0.6 * u], [base[0] + aim[0], base[1] + aim[1], base[2] + aim[2]], lerp(fov[0], fov[1], u)), 'lin']);
  }
  return { id, t0, t1, cam: keys, set: (c) => day(c.t), cast: [from(alfBait, t0)], ...extra };
};
const kick = (t0: number, ts: number[], k = 0.9) => ts.filter((x) => x > t0).map((x) => [x - t0, k] as [number, number]);
const s1 = follow('helm', 0, 1.9, [1.3, 2.3, 3.2], [0, 1.2, -0.3], [40, 37], { shake: kick(0, LANDS) });
const s2 = follow('side', 1.9, 3.5, [4.8, 1.0, 1.0], [0, 1.4, -0.4], [60, 56], { shake: kick(1.9, LANDS) });
const s3 = follow('jump', 3.5, 5.1, [-5.4, 1.9, 0.2], [0, 1.9, -0.8], [64, 60], { shake: kick(3.5, LANDS, 1.0) });
const s4 = follow('grip', 5.1, 6.35, [0.9, 1.6, 2.8], [0, 1.25, -0.3], [44, 40], { shake: kick(5.1, LANDS, 1.0) });
// the harbour: from the quay, the boat roaring in, the buoy, the launch
const s5: Shot = (() => {
  const t0 = 6.35, t1 = 8.3, keys: [number, ReturnType<typeof cam>, 'lin'][] = [];
  for (let t = t0; t <= t1 + 1e-6; t += 0.1) {
    const b = boatAt(Math.min(t, T_CUT));
    const aim: V3 = t < T_CUT ? [b.p[0], b.p[1] + 0.9, b.p[2]] : [lerp(b.p[0], SPLASH_AT[0], prog(t, T_CUT, T_SPLASH)), lerp(b.p[1] + 0.9, W + 1.6, prog(t, T_CUT, T_SPLASH)), lerp(b.p[2], SPLASH_AT[2], prog(t, T_CUT, T_SPLASH))];
    keys.push([t - t0, cam([1.9, 1.5, -1.3], aim, lerp(34, 56, prog(t, t0, T_CUT + 0.3))), 'lin']);
  }
  return { id: 'harbour', t0, t1, cam: keys, set: (c) => day(c.t), cast: [from(alfBait, t0)], shake: [[T_CUT - t0, 1.0], [T_SPLASH - t0, 0.8]] };
})();
const s6 = shot('splash', 8.3, T_BOOTH,
  [[2.4, 1.6, -0.6], [0.5, 0.2, -5.4], 56], [[2.3, 1.4, -1.0], [0.5, -0.2, -5.4], 52], (c) => day(c.t), [alfBait], { shake: [[T_SPLASH - 8.3, 0.7]] });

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
  shots: [s1, s2, s3, s4, s5, s6, booth1, booth2, d1, d2, d3, d4].map(boost),
  words: words as any,
  total: TOTAL,
  blackAt: TOTAL,
  title: { at: 99, until: 100 },
  hook: { node: <>Christmas <span style={{ color: '#FFD43B' }}>postage</span>?</>, until: 3.0 },
});
void lerp;

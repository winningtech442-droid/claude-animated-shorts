// EP28 Stuck at Sea (What the World Wants, Part 4: Christmas shipping). TEST BUILD: the cold open only (voice lines 1-6).
// Every time comes from src/episodes/ep28/lines.json. 1 bait | 2-3 Booth | 4-6 the what-if quay at teatime.
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep28/words.json';
import lines from '../../episodes/ep28/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp } from '../kit3';
import { Quay, Booth, Clipboard, Container, Present, Splash, Spray, Speedboat, Buoy, waveH, swingAt, BOAT, CRANE, CTR, QUAY, CONTAINER_COLOURS,
  ShipDeck, DECK, ToyShop, SHOP, CraneCab, CAB, LastBox, CAPTAIN, SHOPKEEPER, SHOPPER } from './sets';
import { FactCard } from '../kit3';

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
const T_HORIZON = E(5) - 0.35;
const T_MATE6 = S(6) - 0.15;
const LADDER_T = { go: E(15) + 0.45, land: S(17) - 0.15 };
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
const sailAt = (t: number) => (t < LADDER_T.go ? 0 : 1.6 * (t - LADDER_T.go));
const strobeK = (t: number) => (Math.floor(t * 30 / 3) % 2 ? 1 : 0);
const night = (t: number, extra: React.ReactNode = null, o: { wall?: boolean } = {}) => (
  <Quay t={t} dusk={0.7} sw={0.55} ships={1} hatch={!o.wall} stacks={0} sail={sailAt(t)} wall={o.wall} craneLit={t > LADDER_T.go && t < LADDER_T.go + 2.5 ? strobeK(t) : 0}>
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
const lowerAt = (t: number) => (t > E(17) + 1.0 ? 0 : 2.2 * prog(t, LADDER_T.go + 0.3, LADDER_T.land, 'io'));
function Hanging({ t }: { t: number }) {
  const { p: p0, ax, az } = swingAt(t * 0.5, 1e9);
  const p: V3 = [p0[0], p0[1] - lowerAt(t), p0[2]];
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
const TEND = S(7) - 0.3;
const d4 = shot('all', T_MATE6, TEND,
  [[0.2, 1.3, 1.9], [0.1, 1.3, -20], 66], [[0.15, 1.35, 1.2], [0.1, 1.3, -20], 56],
  (c) => night(c.t), [mateBait], { sw: 1 });


// =========================================== 0:17 WHAT IF BRITAIN ===========================================
const T_WHATIF = S(7) - 0.3, T_DECK = E(7) + 0.3;
export const TITLE = { at: S(7) + 0.36, until: S(7) + 2.1 };
const whatif = shot('whatif', T_WHATIF, T_DECK,
  [[2.5, 4.2, 6.5], [-1.0, 0.2, -14], 56], [[2.2, 4.0, 5.8], [-1.0, 0.2, -14], 56], (c) => night(c.t), [
    { who: 'lead', seed: 0.3, pin: () => 0.6, bounce: 1, keys: [[T_WHATIF, { x: -0.4, y: 0, z: -0.6, ry: PI, ...STAND, shL: [20, 20], elL: 20, shR: [20, 20], elR: 20, face: 'worried' }]] },
    { who: 'mate', seed: 2.2, keys: [[T_WHATIF, { x: 0.5, y: 0, z: -0.4, ry: PI - 0.2, ...STAND, shR: [100, -15], elR: 5, handR: 'point', shL: [20, 15], elL: 20, face: 'shock' }]] },
  ], { sw: 1 });

// =========================================== 0:21 Beat 1: the ship's deck, a canyon of boxes ===========================================
const T_TAG = S(8) - 0.05, T_INV = S(9) - 0.1, T_PAYS = S(10) - 0.05, T_SHOP = E(10) + 0.4;
const deck = (t: number) => <ShipDeck t={t} wobble={t > S(8) && t < T_INV + 0.5 ? 1 : 0}><Bx2 /></ShipDeck>;
function Bx2() { return <mesh position={[0.9, 0.22, DECK.capZ + 0.6]}><boxGeometry args={[0.5, 0.44, 0.5]} /><meshStandardMaterial color="#6B4A2A" /></mesh>; }
const captain: Actor = {
  who: 'captain', look: CAPTAIN, seed: 4.4, mute: true,
  keys: [[0, { x: 0.9, y: 0.44, z: DECK.capZ + 0.6, ry: 0.3, ...SEAT, spine: 25, shL: [10, 15], elL: 20, shR: [10, 15], elR: 20, face: 'bored', headNod: 32, headTilt: 14 }],
    ...Array.from({ length: 30 }).map((_, i) => [i * 0.9, { spine: i % 2 ? 22 : 28, headNod: i % 2 ? 28 : 34 }] as Key3)],
};
const alfDeck: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6, bounce: 1, shuffle: [[S(9), E(9) + 0.3]],
  keys: [
    [T_DECK, { x: -0.5, y: 0, z: 0.4, ry: PI - 0.2, ...STAND, shL: [30, 20], elL: 20, shR: [30, 20], elR: 20, face: 'disbelief', headNod: -12 }],
    [T_TAG, { x: -DECK.wallX + 0.55, z: -2.3, ry: -PI / 2 + 0.3, face: 'happy', shL: [95, 10], elL: 20, handL: 'fist', shR: [95, 10], elR: 20, handR: 'fist', headNod: 0, headTurn: 20 }],
    [S(8) + 0.3, { spine: -18, shL: [80, 10], shR: [80, 10] }],
    [S(8) + 0.8, { spine: 10, shL: [100, 10], shR: [100, 10] }],
    [T_INV, { x: 0.3, z: -0.4, ry: 0.4, spine: 0, shL: [30, 20], elL: 30, shR: [30, 20], elR: 30, handL: 'open', handR: 'open', face: 'shock', headTurn: -30 }],
    [S(10), { face: 'angry', shL: [70, 40], elL: 30, shR: [70, 40], elR: 30, headTurn: 0 }],
  ],
};
const mateDeck: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [T_DECK, { x: 0.5, y: 0, z: 0.8, ry: PI + 0.2, ...STAND, shL: [20, 20], elL: 20, shR: [20, 20], elR: 20, face: 'neutral', headNod: -14 }],
    [T_INV, { x: DECK.wallX - 0.75, z: DECK.invoiceZ - 1.0, ry: 0.9, shR: [95, 5], elR: 10, handR: 'point', face: 'shock', headNod: 4, headTurn: 0 }],
    [S(9) + 0.6, { face: 'scream', shL: [90, 40], elL: 30 }],
    [S(10), { face: 'disbelief', shR: [30, 20], elR: 30, handR: 'open', shL: [30, 20], elL: 30, headTurn: -25 }],
  ],
};
const deckWide = shot('deck-wide', T_DECK, T_TAG,
  [[0.1, 0.9, 3.4], [0, 1.6, -7], 60], [[0.05, 1.0, 2.9], [0, 1.6, -7], 58], (c) => deck(c.t), [alfDeck, mateDeck, captain], { sw: 1 });
const deckTag = shot('deck-tag', T_TAG, T_INV,
  [[0.9, 1.3, -0.6], [-DECK.wallX + 0.4, 1.1, -2.4], 46], [[0.8, 1.3, -0.9], [-DECK.wallX + 0.4, 1.1, -2.4], 44], (c) => deck(c.t), [alfDeck], { sw: 1 });
const deckInv = shot('deck-invoice', T_INV, T_PAYS,
  [[0.2, 1.45, 0.2], [DECK.wallX, 1.25, DECK.invoiceZ], 40], [[0.55, 1.35, -0.2], [DECK.wallX, 1.25, DECK.invoiceZ], 34], (c) => deck(c.t), [mateDeck], { sw: 1 });
const deckPays = shot('deck-pays', T_PAYS, T_SHOP,
  [[0.9, 1.4, 1.6], [0.2, 1.3, -1.5], 50], [[0.8, 1.4, 1.3], [0.2, 1.3, -1.5], 48], (c) => deck(c.t), [alfDeck, mateDeck, captain], { sw: 1 });

// =========================================== 0:28 Beat 2: the bare toy shop ===========================================
const T_NANQ = S(11) - 0.05, T_ALFUP = S(12) - 0.05, T_MATESH = S(13) - 0.05, T_HARB = E(13) + 0.4;
const shop = (t: number) => <ToyShop t={t} />;
const Receipt: React.FC = () => <mesh position={[0, -0.35, 0.05]} rotation={[0.1, 0, 0]}><planeGeometry args={[0.1, 0.75]} /><meshStandardMaterial color="#FAFAF6" side={THREE.DoubleSide} /></mesh>;
const keeper: Actor = {
  who: 'keeper', look: SHOPKEEPER, seed: 6.1, mute: true,
  keys: [[0, { x: 0.35, y: 0, z: SHOP.counterZ - 0.6, ry: -0.2, ...STAND, spine: 30, shL: [70, 10], elL: 60, handL: 'open', shR: [70, -10], elR: 60, handR: 'open', face: 'smug', headNod: 18 }],
    ...Array.from({ length: 16 }).map((_, i) => [T_SHOP + i * 0.5, { headTurn: i % 2 ? -20 : 15, spine: i % 2 ? 34 : 26 }] as Key3)],
};
const shopper = (k: number, z: number): Actor => ({
  who: 'shopper' + k, look: SHOPPER(k), seed: 7 + k, mute: true,
  keys: [[0, { x: -0.2 + 0.1 * k, y: 0, z, ry: PI, ...STAND, shL: [15, 15], elL: 30, shR: [15, 15], elR: 30, face: 'bored', headNod: -4 }]],
});
const NAN_SQ = { x: -0.1, z: 1.9 };
const nanShop: Actor = {
  who: 'nan', seed: 1.1, heldR: () => <Receipt />,
  keys: [
    [T_SHOP, { ...NAN_SQ, y: 0, ry: PI - 0.3, ...STAND, shR: [40, 15], elR: 60, handR: 'fist', shL: [15, 15], elL: 30, face: 'angry', headTurn: 0 }],
    [S(11), { ry: 0.5, shR: [130, 15], elR: 20, face: 'angry', headTurn: 0, headNod: -6 }, 'out'],
    [E(11) + 0.3, { shR: [90, 15], elR: 40, face: 'disbelief' }],
  ],
};
const alfShop: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6, bounce: 1,
  keys: [
    [T_SHOP, { x: 1.0, y: 0, z: 1.4, ry: -0.5, ...STAND, shL: [30, 20], elL: 30, shR: [30, 20], elR: 30, face: 'worried', headTurn: -20 }],
    [S(12), { x: 0.85, z: -0.4, ry: -0.6, shR: [150, 10], elR: 5, handR: 'point', face: 'angry', headNod: -14, headTurn: -10 }, 'out'],
  ],
};
const mateShop: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [T_SHOP, { x: -1.1, y: 0, z: 1.3, ry: 0.5, ...STAND, shL: [30, 20], elL: 30, shR: [30, 20], elR: 30, face: 'neutral', headTurn: 20 }],
    [S(13), { shL: [150, 30], elL: 20, shR: [150, 30], elR: 20, face: 'scream', headNod: -10 }, 'out'],
  ],
};
const shopCast = [keeper, shopper(0, 0.0), shopper(1, 0.8), nanShop, alfShop, mateShop];
const shopWide = shot('shop-wide', T_SHOP, T_NANQ,
  [[0.6, 1.9, 5.4], [0, 1.1, -1.2], 54], [[0.5, 1.8, 4.9], [0, 1.1, -1.2], 54], (c) => shop(c.t), shopCast, { sw: 1 });
const shopNan = shot('shop-nan', T_NANQ, T_ALFUP,
  [[0.9, 1.25, 3.4], [NAN_SQ.x, 1.0, NAN_SQ.z], 40], [[0.85, 1.25, 3.2], [NAN_SQ.x, 1.02, NAN_SQ.z], 38], (c) => shop(c.t), [nanShop, alfShop], { sw: 1 });
const shopAlf = shot('shop-alf', T_ALFUP, T_MATESH,
  [[-0.4, 1.4, 1.4], [0.5, 1.3, -1.1], 46], [[-0.35, 1.4, 1.15], [0.5, 1.3, -1.1], 44], (c) => shop(c.t), [alfShop, keeper], { sw: 1 });
const shopMate = shot('shop-mate', T_MATESH, T_HARB,
  [[-0.2, 1.6, 3.4], [-1.1, 1.4, 1.3], 44], [[-0.25, 1.6, 3.1], [-1.1, 1.45, 1.3], 42], (c) => shop(c.t), [mateShop, nanShop], { sw: 1 });

// =========================================== 0:36 Beat 3: the harbour wall, the crane cab, the ships move ===========================================
const T_MTEA = S(15) - 0.05, T_CAB = E(15) + 0.1, T_PARCEL = S(17) - 0.25, T_TWIST = E(17) + 1.0;
const ALF_W = { x: -3.6, z: 3.4 };
const alfWall: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6, bounce: 1,
  keys: [
    [T_HARB, { ...ALF_W, y: 0, ry: PI - 0.6, ...STAND, shL: [30, 20], elL: 30, shR: [120, -10], elR: 10, handR: 'point', face: 'shock', headNod: -8 }],
    [S(14) + 0.8, { ry: 0.4, face: 'disbelief', shR: [40, 20], elR: 30, handR: 'open', headNod: 0 }],
  ],
};
const mateWall: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [T_HARB, { x: -2.2, y: 0, z: 3.1, ry: PI - 0.3, ...STAND, shL: [30, 20], elL: 30, shR: [30, 20], elR: 30, face: 'neutral', headNod: -10 }],
    [S(15), { ry: 0.1, face: 'scream', shL: [140, 30], elL: 30, shR: [140, 30], elR: 30, headNod: -4 }, 'out'],
  ],
};
const PRESS = (t: number) => (t > LADDER_T.go - 0.05 && t < LADDER_T.go + 0.3 ? 1 : 0);
const alfCab: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.8, bounce: (t) => (t > LADDER_T.go + 0.3 ? 1 : 0), shuffle: [[S(16), E(16) + 0.3]],
  keys: [
    [T_CAB, { x: CAB[0], y: CAB[1], z: CAB[2] - 0.15, ry: PI, ...STAND, shR: [170, 10], elR: 10, handR: 'fist', shL: [40, 20], elL: 30, face: 'angry', headNod: 10 }],
    [LADDER_T.go, { shR: [80, 10], elR: 10, spine: 25, face: 'scream' }, 'in'],
    [S(16), { ry: 0.2, spine: 0, shL: [160, 25], elL: 10, shR: [160, 25], elR: 10, handL: 'fist', handR: 'fist', face: 'laugh', headNod: -10 }, 'out'],
  ],
};
const PARCEL_AT: V3 = [-0.5, 0.18, 1.5];
const Parcel: React.FC<{ t: number }> = ({ t }) => {
  if (t < T_PARCEL) return null;
  const u = prog(t, T_PARCEL, T_PARCEL + 0.35, 'in');
  const torn = prog(t, S(17) + 0.3, E(17) + 0.4);
  return (
    <group position={[PARCEL_AT[0], lerp(4, PARCEL_AT[1], u), PARCEL_AT[2]]}>
      <mesh><boxGeometry args={[0.5, 0.36, 0.4]} /><meshStandardMaterial color="#B8915E" /></mesh>
      <mesh position={[0, 0.19, 0]} rotation={[-1.4 * torn, 0, 0]}><boxGeometry args={[0.5, 0.02, 0.4]} /><meshStandardMaterial color="#A8814E" /></mesh>
    </group>
  );
};
const mateParcel: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [T_PARCEL, { x: -0.4, y: 0, z: 2.2, ry: PI + 0.1, ...STAND, shL: [30, 20], elL: 30, shR: [30, 20], elR: 30, face: 'shock', headNod: 20 }],
    [T_PARCEL + 0.45, { crouch: 0.45, spine: 35, shL: [70, 20], elL: 40, shR: [70, 20], elR: 40, handL: 'fist', handR: 'fist', face: 'happy', headNod: 15 }],
    ...Array.from({ length: 8 }).map((_, i) => [S(17) + 0.3 + i * 0.15, { shL: [i % 2 ? 90 : 60, 20], shR: [i % 2 ? 60 : 90, 20] }] as Key3),
  ],
};
const harbWall = shot('harb-wall', T_HARB, T_MTEA,
  [[-1.8, 2.0, 8.9], [-4.9, 2.35, 1.6], 54], [[-1.9, 2.0, 8.5], [-4.9, 2.35, 1.6], 52], (c) => night(c.t, null, { wall: true }), [alfWall, mateWall], { sw: 1 });
const harbTea = shot('harb-tea', T_MTEA, T_CAB,
  [[-4.0, 1.55, 5.2], [-2.2, 1.45, 3.1], 42], [[-3.9, 1.55, 5.0], [-2.2, 1.47, 3.1], 40], (c) => night(c.t, null, { wall: true }), [mateWall, alfWall], { sw: 1 });
const cab = shot('cab', T_CAB, T_PARCEL,
  [[CAB[0] - 0.95, CAB[1] + 1.5, CAB[2] + 0.95], [CAB[0] + 0.55, CAB[1] + 1.1, CAB[2] - 1.5], 70], [[CAB[0] - 0.93, CAB[1] + 1.5, CAB[2] + 0.93], [CAB[0] + 0.55, CAB[1] + 1.08, CAB[2] - 1.5], 69],
  (c) => night(c.t, <CraneCab press={PRESS(c.t)} />), [alfCab], { sw: 1, shake: [[LADDER_T.go - T_CAB, 0.8]] });
const parcelShot = shot('parcel', T_PARCEL, T_TWIST,
  [[0.4, 1.4, -0.6], [-0.4, 0.8, 2.0], 50], [[0.35, 1.38, -0.4], [-0.4, 0.8, 2.0], 48], (c) => night(c.t, <Parcel t={c.t} />), [mateParcel], { sw: 1, shake: [[0.35, 0.6]] });

// =========================================== 0:46 the twist: the real quay, daylight ===========================================
const flick = (ts: number) => (ts < 0.5 ? (Math.floor(ts * 12) % 2 ? 0.8 : 0) : 0);
const real = (t: number, extra: React.ReactNode = null, swv = 0) => (
  <Quay t={t} sw={swv} ships={1} stacks={1} sail={6 + 1.4 * (t - T_TWIST)} craneLit={0}>
    <Hanging t={t} />
    {extra}
  </Quay>
);
const T_NAN2 = S(19) - 0.1, T_ALFOUT = E(20) + 0.2, T_NAN3 = S(22) - 0.1, T_BOX = E(22) + 0.45, T_SHOUT = S(23) - 0.05, T_LAST = S(24) - 0.02;
const NAN_B = { x: 2.4, z: QUAY.edge + 0.55 };
const Flask: React.FC = () => <mesh position={[0, -0.05, 0.05]}><cylinderGeometry args={[0.04, 0.04, 0.2, 12]} /><meshStandardMaterial color="#2E8B57" /></mesh>;
const nanReal: Actor = {
  who: 'nan', seed: 1.1, heldR: () => <Flask />,
  keys: [
    [T_TWIST, { ...NAN_B, y: 0.46, ry: -0.5, ...SEAT, shR: [55, 10], elR: 95, handR: 'fist', shL: [20, 15], elL: 30, handL: 'open', face: 'warm', headTurn: -10 }],
    [S(19), { headTurn: -25, face: 'warm', shL: [50, 25], elL: 50 }],
    [S(20) + 0.3, { face: 'neutral', headNod: -6 }],
    [S(22), { face: 'warm', headTurn: -30, shL: [30, 20], elL: 40 }],
    [E(22), { face: 'smug', headTilt: 10 }],
  ],
};
const ALF_EDGE = { x: 0.6, z: QUAY.edge + 0.35 };
const alfReal: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.3,
  keys: [
    [T_TWIST, { ...ALF_EDGE, y: 0.02, ry: 0.5, ...SEAT, spine: 18, shL: [20, 25], elL: 30, shR: [20, 25], elR: 30, face: 'worried', headNod: 12 }],
    [S(21), { face: 'shock', spine: 0, shL: [80, 40], elL: 20, shR: [80, 40], elR: 20, handL: 'open', handR: 'open', headTurn: 40, headNod: 0 }, 'out'],
    [E(21) + 0.3, { face: 'disbelief', shL: [30, 25], elL: 30, shR: [30, 25], elR: 30 }],
  ],
};
const tWide = shot('twist-wide', T_TWIST, T_NAN2,
  [[1.4, 2.0, 6.0], [1.2, 0.6, -6], 54], [[1.3, 1.9, 5.5], [1.2, 0.6, -6], 54], (c) => real(c.t, null, c.sw), [nanReal, alfReal], { crack: 0.02, sw: flick });
const tNan = shot('twist-nan', T_NAN2, T_ALFOUT,
  [[1.4, 1.2, 0.6], [NAN_B.x, 1.35, NAN_B.z], 44], [[1.45, 1.2, 0.45], [NAN_B.x, 1.37, NAN_B.z], 42], (c) => real(c.t), [nanReal],
  { overlay: (c) => <FactCard t={c.t} at={S(20)} until={T_ALFOUT} source="City St George's, University of London, 2026">Doubling container freight costs raises UK inflation by about 0.2 percentage points over two years.</FactCard> });
const tAlf = shot('twist-alf', T_ALFOUT, T_NAN3,
  [[1.7, 1.0, 0.6], [ALF_EDGE.x, 0.8, ALF_EDGE.z], 40], [[1.65, 1.0, 0.45], [ALF_EDGE.x, 0.82, ALF_EDGE.z], 38], (c) => real(c.t), [alfReal], { shake: [[0.05, 0.3]] });
const tNan3 = shot('twist-nan3', T_NAN3, T_BOX,
  [[0.4, 1.4, 2.4], [1.6, 0.8, QUAY.edge + 0.4], 46], [[0.45, 1.4, 2.2], [1.6, 0.82, QUAY.edge + 0.4], 44], (c) => real(c.t), [nanReal, alfReal]);

// =========================================== 0:58 the cliffhanger: FROM ALFIE, TO ALFIE ===========================================
const BOX_AT: V3 = [-1.6, CTR.h * 0.8, 1.6];
const openAt = (t: number) => prog(t, T_BOX + 0.35, T_BOX + 1.1, 'out');
const cBox = shot('last-box', T_BOX, T_SHOUT,
  [[2.8, 1.4, 5.6], [-1.3, 0.8, 1.6], 48], [[2.6, 1.35, 5.2], [-1.2, 0.8, 1.6], 46],
  (c) => real(c.t, <group position={BOX_AT} rotation={[0, -0.22, 0]}><LastBox open={openAt(c.t)} glint={c.t > T_BOX + 0.8 ? 0.6 + 0.4 * Math.sin(c.t * 20) : 0} /></group>),
  [], { shake: [[0.4, 0.3]], onScreen: [] });
const cBooth: Shot = {
  id: 'booth-shout', t0: T_SHOUT, t1: T_LAST,
  cam: [[0, cam([0.05, 1.55, 2.3], [0.75, 1.3, -0.2], 42)], [T_LAST - T_SHOUT, cam([0.12, 1.55, 2.1], [0.75, 1.32, -0.2], 42), 'lin']],
  shake: [[0.05, 0.4]], set: () => <Booth />,
  cast: [from(producer([[T_SHOUT, { ...prodBase, spine: 18, face: 'scream', shR: [108, 20], elR: 6, handR: 'point', headTurn: -10 }], [T_SHOUT + 0.4, { spine: 22, shR: [116, 20] }], [T_SHOUT + 0.85, { spine: 20 }]]), T_SHOUT)],
};
const alfLast: Actor = {
  who: 'lead', seed: 0.3, pin: (t) => (strobeK(t) ? 1 : 0.2),
  keys: [
    [T_LAST, { x: 0.2, y: 0, z: 2.6, ry: -0.5, ...STAND, shL: [70, 10], elL: 120, handL: 'open', shR: [40, 30], elR: 30, face: 'shock', headNod: 10, spine: 4 }],
    [T_LAST + 0.8, { face: 'scream', headNod: 0, spine: -8, shR: [150, 40], elR: 20, shL: [150, 40], elL: 20 }],
  ],
};
const cAlf = shot('alf-last', T_LAST, E(24),
  [[0.9, 1.5, 4.3], [0.2, 1.5, 2.6], 40], [[0.8, 1.5, 3.9], [0.2, 1.52, 2.6], 38],
  (c) => real(c.t, <group position={BOX_AT} rotation={[0, -0.22, 0]}><LastBox open={1} glint={0.6 + 0.4 * Math.sin(c.t * 20)} /></group>), [alfLast],
  { shake: [[E(24) - T_LAST - 0.45, 0.6]] });
const BOOST = 2.6;
const boost = (sh: Shot): Shot => {
  if (sh.cam.length !== 2) return sh;
  const [[t0, c0, e0], [t1, c1, e1]] = sh.cam;
  const B = (a: number[], b: number[]) => b.map((x, i) => x - (x - a[i]) * BOOST) as V3;
  return { ...sh, cam: [[t0, { p: B(c0.p, c1.p), t: B(c0.t, c1.t), fov: c1.fov - (c1.fov - c0.fov) * BOOST }, e0], [t1, c1, e1 ?? 'lin']] };
};

export const TOTAL = E(24) + 0.4;
export const ep28 = makeEpisode3({
  id: 'ep28',
  shots: [s1, s2, s3, s4, s5, s6, booth1, booth2, d1, d2, d3, d4, whatif, deckWide, deckTag, deckInv, deckPays, shopWide, shopNan, shopAlf, shopMate,
    harbWall, harbTea, cab, parcelShot, tWide, tNan, tAlf, tNan3, cBox, cBooth, cAlf].map(boost),
  words: words as any,
  total: TOTAL,
  blackAt: E(24),
  title: TITLE,
  hook: { node: <>Christmas <span style={{ color: '#FFD43B' }}>postage</span>?</>, until: 3.0 },
});
void lerp;

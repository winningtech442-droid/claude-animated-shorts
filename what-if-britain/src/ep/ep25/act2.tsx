// EP25 The Present That Never Came, 0:22 to the end: "What if Britain...?", the ladder (the cardboard chase, the parcel
// depot, Nan's front room), the twist (daylight comes back, the box is still empty) and the cliffhanger (Grandad's note).
// Wider framing throughout (the user's EP24 note). Every window is tied to src/episodes/ep25/lines.json.
import React from 'react';
import lines from '../../episodes/ep25/lines.json';
import { cam, Shot, Actor, Key3, prog, lerp, FactCard } from '../kit3';
import { Market, CardFront, GiftBox, SELLER, Booth, Clipboard } from './sets';
import { Depot, DEPOT, DEPOT_WORKER, Parcel, Brick, ReportsTag, FrontRoom, NAN_CHAIR, EmptyCoat, GrandadNote } from './sets2';

const PI = Math.PI;
const LN = lines as { i: number; start: number; end: number }[];
export const S = (n: number) => LN.find((l) => l.i === n)!.start;
export const E = (n: number) => LN.find((l) => l.i === n)!.end;
const T0 = E(7) + 0.6; // where the cold open ends

// ---------- helpers ----------
const run = (t0: number, t1: number, x: number, z0: number, z1: number, ry: number, period = 0.28): Key3[] => {
  const k: Key3[] = [];
  for (let t = t0, i = 0; t <= t1 + 1e-6; t += period / 2, i++) {
    const u = (t - t0) / (t1 - t0), s = i % 2 ? 1 : -1;
    k.push([t, { x, z: lerp(z0, z1, u), ry, hipL: [30 * s, 0], knL: s > 0 ? 10 : 60, hipR: [-30 * s, 0], knR: s > 0 ? 60 : 10, shL: [-35 * s, 12], elL: 70, shR: [35 * s, 12], elR: 70, spine: 14 }, 'lin']);
  }
  return k;
};
// a row of cardboard fronts on the right of the aisle (facing -x) that fall into the aisle like dominoes
const ROW = [-0.6, -1.5, -2.4, -3.3, -4.2];
const ROW_LABELS = [['TELLY', '#C8102E'], ['TOYS', '#2F5D9A'], ['SCARVES', '#2E7D4F'], ['GIFTS', '#9A3F8E'], ['PERFUME', '#C8102E']] as const;
const Row: React.FC<{ fallAt: (i: number) => number }> = ({ fallAt }) => (
  <group>
    {ROW.map((z, i) => <CardFront key={z} p={[1.25, 0, z]} ry={-PI / 2} s={0.8} label={ROW_LABELS[i][0]} colour={ROW_LABELS[i][1]} fall={fallAt(i)} />)}
  </group>
);

// ===================================== 0:22 "What if Britain's Christmas presents never turned up?" =====================================
const T_CHASE = E(8) + 0.3;
const whatif: Shot = {
  id: 'whatif', t0: T0, t1: T_CHASE,
  cam: [[0, cam([0.1, 1.5, 2.6], [0.1, 1.1, -2.0], 50)], [T_CHASE - T0, cam([0.1, 1.48, 2.1], [0.1, 1.15, -2.0], 50), 'lin']],
  sw: 1,
  set: (c) => <Market sw={1} card rainU={c.t + 2}><Row fallAt={() => 0} /></Market>,
  cast: [
    { who: 'lead', seed: 0.3, pin: (ts) => 0.6 + 0.4 * Math.sin(ts * 6), keys: [
      [0, { x: 0.2, z: -0.6, ry: -0.3, face: 'worried', shL: [20, 25], elL: 40, shR: [20, 25], elR: 40, shrug: 0.6 }],
      [1.0, { ry: 0.3, headTurn: 20, face: 'disbelief' }],
      [2.4, { ry: -0.1, headTurn: -15, shrug: 0.8, face: 'worried' }],
    ] },
    { who: 'mate', seed: 2.2, keys: [[0, { x: -0.6, z: -0.35, ry: 0.35, face: 'angry', shR: [20, 10], elR: 60, shL: [20, 10], elL: 60 }], [1.6, { headTurn: 25, face: 'worried' }]] },
    // the Seller, far down the aisle, peeks out and grins
    { who: 'seller', look: SELLER, seed: 4.1, keys: [[0, { x: 0.35, z: -4.6, ry: 0.1, face: 'smug', shR: [120, 40], elR: 30, handR: 'open' }], [1.6, { shR: [140, 40], face: 'laugh' }]] },
  ],
};

// ===================================== 0:26 the chase: the fronts fall like dominoes behind him =====================================
const T_COAT = S(9) - 0.1;
const sellerZ = (t: number) => lerp(-1.2, -5.2, prog(t, T_CHASE, T_COAT, 'lin'));
const fallAtT = (t: number) => (i: number) => {
  // each front falls just as the Seller has run past it
  const tPass = T_CHASE + ((-1.2 - ROW[i]) / 4.0) * (T_COAT - T_CHASE);
  return prog(t, tPass + 0.05, tPass + 0.35, 'in');
};
const chase: Shot = {
  id: 'chase', t0: T_CHASE, t1: T_COAT,
  cam: [[0, cam([-0.4, 1.9, 2.4], [0.4, 0.9, -3.0], 52)], [T_COAT - T_CHASE, cam([-0.35, 1.85, 1.9], [0.4, 0.9, -3.2], 52), 'lin']],
  sw: 1,
  set: (c) => <Market sw={1} card rainU={c.t + 2}><Row fallAt={fallAtT(c.t)} /></Market>,
  cast: [
    { who: 'seller', look: SELLER, seed: 4.1, keys: run(0, T_COAT - T_CHASE, 0.45, -1.2, -5.2, PI).map(([t, p, e]) => [t, { ...p, face: 'laugh' }, e] as Key3) },
    { who: 'lead', seed: 0.3, pin: () => 0.8, keys: run(0, T_COAT - T_CHASE, 0.2, 0.2, -1.9, PI, 0.3).map(([t, p, e]) => [t, { ...p, face: 'angry' }, e] as Key3) },
    { who: 'mate', seed: 2.2, keys: run(0, T_COAT - T_CHASE, -0.35, 0.6, -1.4, PI, 0.32).map(([t, p, e]) => [t, { ...p, face: 'angry' }, e] as Key3) },
  ],
};
void sellerZ;

// ---------- 0:27 "He's vanished!": Mate on his knees with the empty coat; the badge flips to PROFILE GONE ----------
const T_MONEY = E(9) + 0.25;
const COAT_P: [number, number, number] = [-0.15, 1.05, -1.35];
const coat: Shot = {
  id: 'coat', t0: T_COAT, t1: T_MONEY,
  cam: [[0, cam([0.35, 1.3, 0.6], [-0.25, 0.95, -1.6], 46)], [T_MONEY - T_COAT, cam([0.3, 1.28, 0.4], [-0.25, 0.95, -1.6], 46), 'lin']],
  shake: [[0.05, 0.6]],
  sw: 1,
  set: (c) => (
    <Market sw={1} card rainU={c.t + 2}>
      <Row fallAt={() => 1} />
      <group position={COAT_P} rotation={[0.1, 0.35, 0.05 * Math.sin(c.ts * 9)]}><EmptyCoat badgeFlip={prog(c.ts, 0.55, 0.85, 'back')} badgeS={2.4} /></group>
    </Market>
  ),
  cast: [{ who: 'mate', seed: 2.2, keys: [
    [0, { x: -0.45, z: -1.6, ry: 0.35, crouch: 0.55, spine: 20, face: 'shock', shL: [95, 20], elL: 30, shR: [95, -10], elR: 30, handL: 'fist', handR: 'fist' }],
    [0.5, { crouch: 0.45, spine: 10, face: 'angry', headNod: -6 }],
    [0.9, { face: 'disbelief', headNod: 6 }],
  ] }],
};

// ---------- 0:28 "With everyone's money?" ----------
const T_NOREF = S(11) - 0.1;
const alfMoney: Shot = {
  id: 'alf-money', t0: T_MONEY, t1: T_NOREF,
  cam: [[0, cam([-0.6, 1.6, 1.4], [0.15, 1.3, -1.2], 46)], [T_NOREF - T_MONEY, cam([-0.55, 1.6, 1.2], [0.15, 1.32, -1.2], 46), 'lin']],
  sw: 1,
  set: (c) => <Market sw={1} card rainU={c.t + 2}><Row fallAt={() => 1} /></Market>,
  cast: [{ who: 'lead', seed: 0.3, pin: (ts) => 0.6 + 0.3 * Math.sin(ts * 7), keys: [
    [0, { x: 0.25, z: -1.4, ry: -0.5, face: 'disbelief', shL: [60, 40], elL: 30, handL: 'open', shR: [60, 40], elR: 30, handR: 'open', shrug: 0.5 }],
    [0.5, { face: 'angry', ry: -0.3, headTurn: 15 }],
  ] }],
};

// ---------- 0:30 "No refunds! Merry Christmas!": a voice from nowhere over the flattened row ----------
const T_DEPOT = E(11) + 0.5;
const noRefunds: Shot = {
  id: 'no-refunds', t0: T_NOREF, t1: T_DEPOT,
  cam: [[0, cam([0.2, 2.6, 2.8], [0.2, 0.6, -2.4], 50)], [T_DEPOT - T_NOREF, cam([0.2, 2.9, 3.2], [0.2, 0.5, -2.4], 50), 'lin']],
  sw: 1,
  set: (c) => (
    <Market sw={1} card rainU={c.t + 2}>
      <Row fallAt={() => 1} />
      <group position={[-0.15, 0.04, -1.35]} rotation={[-PI / 2, 0, 0.4]}><EmptyCoat badgeFlip={1} /></group>
    </Market>
  ),
  cast: [
    { who: 'lead', seed: 0.3, pin: () => 0.7, keys: [[0, { x: 0.3, z: -1.6, ry: 0.6, face: 'angry', headTurn: -25, shL: [30, 30], elL: 60, shR: [30, 30], elR: 60 }], [1.0, { ry: -0.4, headTurn: 25 }], [1.8, { ry: 0.2, face: 'disbelief' }]] },
    { who: 'mate', seed: 2.2, keys: [[0, { x: -0.6, z: -1.2, ry: -0.6, face: 'angry', headTurn: 25, shL: [20, 15], elL: 60, shR: [20, 15], elR: 60 }], [1.2, { ry: 0.5, headTurn: -20 }]] },
  ],
};

// ===================================== 0:32 the parcel depot =====================================
const T_TAG = E(12) + 0.3;
const depotWide: Shot = {
  id: 'depot-wide', t0: T_DEPOT, t1: T_TAG,
  cam: [[0, cam([0.3, 1.45, 0.9], [-0.1, 1.0, -2.6], 52)], [T_TAG - T_DEPOT, cam([0.28, 1.42, 0.6], [-0.1, 1.05, -2.6], 52), 'lin']],
  sw: 1,
  set: (c) => <Depot sw={1} flicker={c.ts % 1.3 < 0.08 ? 0.4 : 1} />,
  cast: [
    // Alfie on the first row of parcels, staring up the pile
    { who: 'lead', seed: 0.3, pin: () => 0.6, keys: [[0, { x: -0.35, y: 0, z: -2.05, ry: 0.5, face: 'disbelief', headNod: -18, shL: [150, 30], elL: 30, shR: [40, 20], elR: 40 }], [0.9, { headTurn: -20, face: 'shock' }]] },
    // Mate sliding down the pile on a flattened box
    { who: 'mate', seed: 2.2, keys: [
      [0, { x: 0.7, y: 1.6, z: -3.4, ry: 0.2, sit: true, hipL: [80, 10], knL: 30, hipR: [80, 10], knR: 30, rx: -0.4, face: 'shock', shL: [140, 40], elL: 20, shR: [140, 40], elR: 20 }],
      [1.3, { y: 0.05, z: -1.4, rx: 0 }, 'in'],
      [1.6, { face: 'disbelief', shL: [30, 30], elL: 50, shR: [30, 30], elR: 50 }],
    ] },
  ],
};
const workerAt = (keys: Key3[]): Actor => ({ who: 'worker', look: DEPOT_WORKER, seed: 5.3, keys: [[0, { x: DEPOT.counterX + 0.6, z: DEPOT.counterZ + 0.1, ry: -PI / 2, face: 'bored', shL: [10, 10], elL: 30, shR: [10, 10], elR: 30 }], ...keys], mute: true });
const T_BRICK = E(13) + 0.2;
const tagUp = (ts: number) => prog(ts, 0.1, 0.45, 'out');
const tag: Shot = {
  id: 'tag', t0: T_TAG, t1: T_BRICK,
  cam: [[0, cam([-0.7, 1.65, 2.0], [0.8, 1.15, -0.6], 46)], [T_BRICK - T_TAG, cam([-0.6, 1.62, 1.8], [0.85, 1.18, -0.6], 46), 'lin']],
  sw: 1,
  set: (c) => (
    <Depot sw={1}>
      <group position={[DEPOT.tagP[0], lerp(1.6, DEPOT.tagP[1], tagUp(c.ts)), DEPOT.tagP[2]]} rotation={[0, -0.6 + 0.08 * Math.sin(c.ts * 5), 0]}><ReportsTag /></group>
    </Depot>
  ),
  cast: [
    workerAt([[0, { shR: [150, -10], elR: 10, handR: 'fist', face: 'neutral' }], [0.5, { shR: [20, 10], elR: 40, face: 'bored' }]]),
    { who: 'lead', seed: 0.3, pin: () => 0.6, keys: [[0, { x: -0.1, z: -0.25, ry: 1.1, face: 'neutral', spine: 10 }], [0.5, { spine: 18, headNod: 8, face: 'shock', shL: [40, 30], elL: 60, shR: [40, 30], elR: 60 }]] },
  ],
};
// ---------- "Is that my telly?": the Worker rips open a box marked TV; a single brick inside; Mate holds it up ----------
const T_NAN = E(14) + 0.45;
const brick: Shot = {
  id: 'brick', t0: T_BRICK, t1: T_NAN,
  cam: [[0, cam([-0.5, 1.6, 2.0], [0.6, 1.15, -0.7], 46)], [T_NAN - T_BRICK, cam([-0.45, 1.58, 1.8], [0.6, 1.17, -0.7], 46), 'lin']],
  sw: 1,
  set: (c) => (
    <Depot sw={1}>
      <group position={[DEPOT.tagP[0], DEPOT.tagP[1], DEPOT.tagP[2]]} rotation={[0, -0.6, 0]}><ReportsTag /></group>
      <group position={[DEPOT.counterX - 0.1, 1.04, DEPOT.counterZ + 0.2]} rotation={[0, -0.5, 0]}><Parcel s={[0.55, 0.38, 0.4]} mark="TV" flaps={prog(c.ts, 0.0, 0.25, 'back')} /></group>
    </Depot>
  ),
  cast: [
    workerAt([[0, { shL: [70, 10], elL: 30, shR: [70, -10], elR: 30, face: 'neutral' }], [0.3, { shL: [100, 50], shR: [100, 50], elL: 10, elR: 10, face: 'bored' }]]),
    { who: 'mate', seed: 2.2, heldR: (ts) => (ts > 0.35 ? <group position={[0, -0.04, 0.05]}><Brick s={1.2} /></group> : null), keys: [
      [0, { x: 0.15, z: -0.35, ry: 0.9, face: 'worried', shR: [40, 10], elR: 60 }],
      [0.35, { shR: [100, 10], elR: 60, handR: 'fist', face: 'disbelief' }],
      [0.8, { shR: [120, 5], elR: 40, face: 'angry', headTilt: 10 }],
    ] },
  ],
};

// ===================================== 0:38 Nan's front room, Christmas morning =====================================
const NAN_SEAT = { x: NAN_CHAIR.x, y: 0.12, z: NAN_CHAIR.z + 0.05, ry: 0.25, sit: true, hipL: [90, 8] as [number, number], knL: 88, hipR: [90, 8] as [number, number], knR: 88 };
const nan = (keys: Key3[]): Actor => ({ who: 'nan', seed: 1.1, keys: [[0, { ...NAN_SEAT, spine: 8, face: 'neutral', shL: [45, 15], elL: 70, handL: 'open', shR: [45, -15], elR: 70, handR: 'open' }], ...keys] });
const BOX_P: [number, number, number] = [NAN_CHAIR.x + 0.12, 0.52, NAN_CHAIR.z + 0.58];
const ALF_R = { x: 0.55, z: -0.35, ry: -1.25 };
const alfR = (keys: Key3[], pin: (ts: number) => number = () => 0.5): Actor => ({ who: 'lead', seed: 0.3, pin, keys: [[0, { ...ALF_R, face: 'worried', shL: [15, 8], elL: 20, shR: [15, 8], elR: 20 }], ...keys] });
const mateR = (keys: Key3[] = []): Actor => ({ who: 'mate', seed: 2.2, keys: [[0, { x: 1.05, z: 0.15, ry: -1.6, face: 'neutral', shL: [15, 10], elL: 20, shR: [15, 10], elR: 20 }], ...keys] });
const T_AIR = E(15) + 0.15;
const room = (sw: number, lights = 1, extra: React.ReactNode = null, lid = 1) => (
  <FrontRoom sw={sw} lights={lights}>
    <group position={BOX_P} rotation={[0, 0.25, 0]}><GiftBox s={0.85} lid={lid} noLid={lid >= 1} /></group>
    {extra}
  </FrontRoom>
);
const nanWide: Shot = {
  id: 'nan-wide', t0: T_NAN, t1: T_AIR,
  cam: [[0, cam([0.35, 1.6, 2.7], [0.0, 0.95, -1.3], 50)], [T_AIR - T_NAN, cam([0.3, 1.55, 2.3], [0.0, 0.95, -1.3], 50), 'lin']],
  sw: 1,
  set: (c) => room(1, 1, null, c.ts < 1.0 ? prog(c.ts, 0.35, 0.8, 'back') : 1),
  cast: [
    nan([[0, { shL: [70, 10], elL: 40, shR: [70, -10], elR: 40, face: 'happy' }], [0.35, { shL: [110, 30], elL: 30, face: 'happy' }], [0.9, { shL: [45, 15], elL: 70, face: 'neutral', headNod: 14 }], [1.8, { face: 'bored', headTilt: 8 }]]),
    alfR([[0, { face: 'happy', shrug: 0.2 }], [0.9, { face: 'worried' }]]),
    mateR([[0, { face: 'happy' }], [0.9, { face: 'worried' }]]),
  ],
};
const T_TAKE = E(16) + 0.2;
const nanAir: Shot = {
  id: 'nan-air', t0: T_AIR, t1: T_TAKE,
  cam: [[0, cam([0.2, 1.75, 0.75], [NAN_CHAIR.x, 0.9, NAN_CHAIR.z], 44)], [T_TAKE - T_AIR, cam([0.17, 1.72, 0.6], [NAN_CHAIR.x, 0.9, NAN_CHAIR.z], 44), 'lin']],
  sw: 1,
  set: () => room(1),
  cast: [nan([[0, { spine: 22, headNod: 20, face: 'thinking' }], [0.6, { spine: 12, headNod: 0, face: 'bored', shR: [80, -10], elR: 30, handR: 'open' }]])],
};
const T_TOPS = E(17) + 0.15;
const alfTake: Shot = {
  id: 'alf-take', t0: T_TAKE, t1: T_TOPS,
  cam: [[0, cam([-0.25, 1.5, 1.2], [0.55, 1.35, -0.35], 44)], [T_TOPS - T_TAKE, cam([-0.2, 1.5, 1.05], [0.55, 1.37, -0.35], 44), 'lin']],
  sw: 1,
  set: () => room(1),
  cast: [alfR([[0, { face: 'sad', spine: 10, headNod: 10, shrug: 0.4 }], [0.6, { face: 'worried', headTurn: -10 }]]), mateR()],
};
const T_FLICK = E(18) + 0.4;
const mateTops: Shot = {
  id: 'mate-tops', t0: T_TOPS, t1: T_FLICK,
  cam: [[0, cam([-0.3, 1.55, 1.2], [1.0, 1.35, 0.1], 44)], [T_FLICK - T_TOPS, cam([-0.2, 1.55, 1.05], [1.0, 1.37, 0.1], 44), 'lin']],
  sw: 1,
  set: () => room(1),
  cast: [mateR([[0, { face: 'happy', shR: [70, 20], elR: 60, handR: 'point', headTilt: 6 }], [0.8, { face: 'smug', shR: [40, 20], elR: 70, shrug: 0.5 }]])],
};

// ===================================== 0:45 the twist: the room flickers back to daylight; the box is still empty =====================================
const realAt = (t: number) => (t >= T_FLICK && t < T_FLICK + 0.1) || (t >= T_FLICK + 0.18 && t < T_FLICK + 0.34) || t >= T_FLICK + 0.46;
const T_REAL = S(19) - 0.1;
const flick: Shot = {
  id: 'flick', t0: T_FLICK, t1: T_REAL,
  cam: [[0, cam([0.0, 1.9, 1.2], [BOX_P[0], BOX_P[1], BOX_P[2]], 40)], [T_REAL - T_FLICK, cam([0.0, 1.8, 0.95], [BOX_P[0], BOX_P[1], BOX_P[2]], 40), 'lin']],
  sw: (ts) => (realAt(ts + T_FLICK) ? 0 : 1),
  set: (c) => room(c.sw),
  cast: [nan([[0, { face: 'sad', headNod: 18 }]])],
};
const T_AVG = E(19) + 0.2;
const nanReal: Shot = {
  id: 'nan-real', t0: T_REAL, t1: T_AVG,
  cam: [[0, cam([0.45, 1.3, 0.75], [NAN_CHAIR.x, 1.0, NAN_CHAIR.z], 42)], [T_AVG - T_REAL, cam([0.4, 1.28, 0.6], [NAN_CHAIR.x, 1.0, NAN_CHAIR.z], 42), 'lin']],
  sw: 0,
  set: () => room(0),
  cast: [nan([[0, { face: 'warm', headTilt: 6, ry: 0.5 }], [0.8, { headNod: 8 }]])],
};
const T_CARD = S(20) + 2.2;
const nanAvg: Shot = {
  id: 'nan-avg', t0: T_AVG, t1: T_CARD,
  cam: [[0, cam([-0.25, 1.35, 0.7], [NAN_CHAIR.x, 1.0, NAN_CHAIR.z], 42)], [T_CARD - T_AVG, cam([-0.22, 1.33, 0.5], [NAN_CHAIR.x, 1.0, NAN_CHAIR.z], 42), 'lin']],
  sw: 0,
  set: () => room(0),
  cast: [nan([[0, { face: 'sad', ry: 0.1, shR: [40, -10], elR: 60 }], [1.2, { face: 'warm', headNod: 6 }]])],
};
const T_EACH = E(20) + 0.15;
const avgCard: Shot = {
  id: 'avg-card', t0: T_CARD, t1: T_EACH,
  cam: [[0, cam([0.3, 1.6, 2.4], [0.1, 0.95, -1.2], 48)], [T_EACH - T_CARD, cam([0.3, 1.58, 2.1], [0.1, 0.95, -1.2], 48), 'lin']],
  sw: 0,
  overlay: (c) => <FactCard t={c.t} at={T_CARD + 0.1} until={T_EACH} source="Report Fraud, 23 Nov 2026">£1,278 lost on average, per person who reported</FactCard>,
  set: () => room(0),
  cast: [nan([[0, { face: 'warm' }]]), alfR([[0, { face: 'shock', spine: -6 }]]), mateR([[0, { face: 'shock' }]])],
};
const T_MIL = E(21) + 0.12;
const alfEach: Shot = {
  id: 'alf-each', t0: T_EACH, t1: T_MIL,
  cam: [[0, cam([-0.15, 1.5, 0.95], [0.55, 1.38, -0.35], 40)], [T_MIL - T_EACH, cam([-0.1, 1.5, 0.8], [0.55, 1.4, -0.35], 40), 'lin']],
  shake: [[0.05, 0.4]],
  sw: 0,
  set: () => room(0),
  cast: [alfR([[0, { face: 'shock', spine: -10, shL: [60, 40], elL: 20, handL: 'open', shR: [60, 40], elR: 20, handR: 'open' }]])],
};
const T_COME = E(22) + 0.15;
const nanMil: Shot = {
  id: 'nan-mil', t0: T_MIL, t1: T_COME,
  cam: [[0, cam([0.5, 1.4, 1.1], [NAN_CHAIR.x, 0.95, NAN_CHAIR.z], 44)], [T_COME - T_MIL, cam([0.45, 1.38, 0.85], [NAN_CHAIR.x, 0.95, NAN_CHAIR.z], 44), 'lin']],
  sw: 0,
  overlay: (c) => <FactCard t={c.t} at={T_MIL + 0.4} until={T_COME} source="Report Fraud, 23 Nov 2026">£18.3m stolen from online shoppers, Nov 2025 to Jan 2026</FactCard>,
  set: () => room(0),
  cast: [nan([[0, { face: 'sad', ry: 0.45, headNod: 6 }], [1.4, { face: 'warm', headTilt: -6 }]])],
};
const T_GOES = E(23) + 0.12;
const alfCome: Shot = {
  id: 'alf-come', t0: T_COME, t1: T_GOES,
  cam: [[0, cam([-0.4, 1.55, 1.6], [0.75, 1.2, -0.2], 48)], [T_GOES - T_COME, cam([-0.35, 1.55, 1.45], [0.75, 1.22, -0.2], 48), 'lin']],
  sw: 0,
  set: () => room(0),
  cast: [alfR([[0, { face: 'sad', shrug: 0.5, headTilt: -6 }]]), mateR([[0, { face: 'sad', headNod: 10 }]])],
};
const nanMoney: Shot = {
  id: 'nan-money', t0: T_GOES, t1: E(24),
  cam: [[0, cam([0.2, 1.4, 1.3], [NAN_CHAIR.x, 0.95, NAN_CHAIR.z], 44)], [E(24) - T_GOES, cam([0.18, 1.38, 1.0], [NAN_CHAIR.x, 0.95, NAN_CHAIR.z], 44), 'lin']],
  sw: 0,
  set: () => room(0),
  cast: [nan([[0, { face: 'sad', ry: 0.35 }], [1.3, { face: 'warm', headNod: 10 }]])],
};

// ===================================== 1:02 the cliffhanger: Grandad's note =====================================
const strobe = (t: number) => (Math.floor(t * 30 / 2) % 2 ? 1 : 0.15);
const T_SHOUT = S(25) - 0.05;
const noteSlide = (t: number) => prog(t, E(24) + 0.1, E(24) + 0.5, 'in');
const tip: Shot = {
  id: 'tip', t0: E(24), t1: T_SHOUT,
  cam: [[0, cam([0.5, 1.3, 1.2], [BOX_P[0], 0.6, BOX_P[2] - 0.2], 46)], [T_SHOUT - E(24), cam([0.45, 1.28, 1.05], [BOX_P[0], 0.6, BOX_P[2] - 0.2], 46), 'lin']],
  set: (c) => {
    const k = noteSlide(c.t);
    return (
      <FrontRoom sw={0}>
        <group position={BOX_P} rotation={[0, 0.25, -0.9 * prog(c.ts, 0, 0.2, 'out')]}><GiftBox s={0.85} lid={1} noLid /></group>
        <group position={[BOX_P[0] + 0.25 + 0.15 * k, lerp(0.75, 0.03, k), BOX_P[2] + 0.1 * k]} rotation={[lerp(-0.3, -PI / 2, k), 0, 0.3]}><GrandadNote open={0.3} /></group>
      </FrontRoom>
    );
  },
  cast: [nan([[0, { shL: [80, 20], elL: 30, shR: [80, -20], elR: 30, face: 'neutral', headNod: 18, spine: 18 }], [0.35, { face: 'shock' }]])],
};
const boothShout: Shot = {
  id: 'booth-shout', t0: T_SHOUT, t1: S(26) - 0.02,
  cam: [[0, cam([0.05, 1.55, 2.3], [0.75, 1.3, -0.2], 42)], [S(26) - 0.02 - T_SHOUT, cam([0.12, 1.55, 2.1], [0.75, 1.32, -0.2], 42), 'lin']],
  shake: [[0.05, 0.4]],
  set: () => <Booth />,
  cast: [{ who: 'producer', seed: 1.7, heldL: () => <Clipboard />, keys: [[0, { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8], elL: 75, twL: 30, handL: 'fist', spine: 18, face: 'scream', shR: [108, 20], elR: 6, handR: 'point', headTurn: -10 }], [0.4, { spine: 22, shR: [116, 20] }], [0.85, { spine: 20 }]] }],
};
// Alfie reads it out; his pin flares and the tree lights strobe; cut to black on "pi-"
const NOTE_P: [number, number, number] = [ALF_R.x - 0.5, 1.2, ALF_R.z + 0.2];
const alfRead: Shot = {
  id: 'alf-read', t0: S(26) - 0.02, t1: E(26),
  cam: [[0, cam([-0.9, 1.5, 0.85], [ALF_R.x - 0.1, 1.4, ALF_R.z], 42)], [E(26) - S(26) + 0.02, cam([-0.75, 1.48, 0.7], [ALF_R.x - 0.1, 1.4, ALF_R.z], 42), 'lin']],
  shake: [[E(26) - S(26) - 0.4, 0.6]],
  sw: (ts) => (ts > 1.0 ? (strobe(ts) > 0.5 ? 0.6 : 0) : 0),
  set: (c) => (
    <FrontRoom sw={c.sw} lights={c.ts > 1.0 ? strobe(c.t) * 1.5 : 1}>
      <group position={BOX_P} rotation={[0, 0.25, -0.9]}><GiftBox s={0.85} lid={1} noLid /></group>
      <group position={NOTE_P} rotation={[0, -0.77, 0.04 * Math.sin(c.ts * 20)]} scale={1.35}><GrandadNote open={prog(c.ts, 0, 0.35, 'out')} glow={c.ts > 1.0 ? strobe(c.t) : 0} /></group>
    </FrontRoom>
  ),
  cast: [alfR([[0, { face: 'worried', shL: [70, 10], elL: 40, handL: 'fist', shR: [70, -10], elR: 40, handR: 'fist', headNod: 14, spine: 6 }], [1.0, { face: 'shock', spine: -4 }], [2.0, { face: 'scream', spine: -8 }]], (ts) => (ts > 1.0 ? strobe(ts) : 0.6))],
};

export const ACT2: Shot[] = [
  whatif, chase, coat, alfMoney, noRefunds,
  depotWide, tag, brick,
  nanWide, nanAir, alfTake, mateTops,
  flick, nanReal, nanAvg, avgCard, alfEach, nanMil, alfCome, nanMoney,
  tip, boothShout, alfRead,
];
export const TITLE = { at: S(8) + 0.36, until: S(8) + 2.1 };
export const BLACK_AT = E(26);
export const TOTAL = E(26) + 0.4;

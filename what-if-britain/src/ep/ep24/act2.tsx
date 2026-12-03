// EP24 Out of Gas, 0:20 to the end: "What if Britain...?", the ladder (the clifftop gas store, the harbour quay, the
// Post Office queue), the twist in the queue and the cliffhanger on Grandad's meter key. Wider framing throughout
// (the user's note on the test render, 29 Nov 2026). Shot windows are tied to src/episodes/ep24/lines.json.
import React from 'react';
import lines from '../../episodes/ep24/lines.json';
import { cam, Shot, Actor, Key3, prog, lerp, FactCard } from '../kit3';
import { Hallway, Booth, Clipboard, DuvetWrap } from './sets';
import { Clifftop, Quay, PostOffice, BillLetter, MeterKey, STOREKEEPER, TANK, PIPES } from './sets2';

const PI = Math.PI;
const LN = lines as { start: number; end: number }[];
export const S = (n: number) => LN[Math.min(n, LN.length) - 1].start;
export const E = (n: number) => LN[Math.min(n, LN.length) - 1].end;
const tea = () => (
  <group position={[0, -0.08, 0.05]}>
    <mesh position={[0, 0.05, 0]}><cylinderGeometry args={[0.04, 0.035, 0.1, 16]} /><meshStandardMaterial color="#C8102E" roughness={0.5} /></mesh>
  </group>
);

// ===================================== 0:20 "What if Britain actually ran out of gas in January?" =====================================
const T0 = 20.0;
const CLIFF0 = E(8) + 0.4;
const whatif: Shot = {
  id: 'whatif', t0: T0, t1: CLIFF0,
  cam: [[0, cam([0.05, 1.45, 2.15], [0.05, 1.1, -1.4], 52)], [CLIFF0 - T0, cam([0.05, 1.42, 1.6], [0.05, 1.15, -1.4], 52), 'lin']],
  sw: 1,
  set: (c) => (
    <Hallway sw={1} rollOut={-1} meter="----" coatBunch={1} frost={1} ice={1} snowU={c.t - 15.5 + 3}>
      <DuvetWrap p={[0.4, 0, -0.6]} />
    </Hallway>
  ),
  cast: [
    { who: 'lead', seed: 0.3, pin: (ts) => 0.6 + 0.4 * Math.sin(ts * 6), keys: [
      [0, { x: -0.35, z: -0.9, ry: 0.3, face: 'worried', shL: [20, 25], elL: 40, shR: [20, 25], elR: 40, shrug: 0.6, headNod: -4 }],
      [0.8, { ry: -0.2, headTurn: -15, face: 'disbelief' }],
      [2.2, { ry: 0.1, headTurn: 10, shrug: 0.8, face: 'worried' }],
    ] },
    { who: 'mate', seed: 2.2, keys: [[0, { x: 0.4, z: -0.6, ry: -0.2, face: 'worried', shR: [20, 10], elR: 60, shL: [20, 10], elL: 60, shrug: 0.8 }], [1.5, { headTurn: -20 }]] },
  ],
};

// ===================================== 0:24 the clifftop gas store =====================================
const SK_POS = { x: TANK.x, y: 2.36, z: TANK.z + 0.45 };
const sk = (keys: Key3[], held?: Actor['heldR']): Actor => ({ who: 'storekeeper', look: STOREKEEPER, seed: 3.1, keys: [[0, { ...SK_POS, ry: 0, face: 'happy', shR: [60, 10], elR: 90, handR: 'fist', shL: [10, 12], elL: 20 }], ...keys], heldR: held ?? (() => tea()) });
const ALF_C = { x: -0.45, z: -1.2 };
const alfC = (keys: Key3[]): Actor => ({ who: 'lead', seed: 0.3, pin: () => 0.5, keys: [[0, { ...ALF_C, ry: 0.5, face: 'worried', spine: 10, shL: [30, 20], elL: 50, shR: [30, 20], elR: 50 }], ...keys] });
const mateC = (keys: Key3[]): Actor => ({ who: 'mate', seed: 2.2, keys: [[0, { x: -1.35, z: -0.55, ry: 0.6, face: 'worried', spine: 12, shrug: 0.6, shL: [40, 20], elL: 90, shR: [40, 20], elR: 90 }], ...keys] });
const T_BONG = CLIFF0 + 1.15;
const cliffWide: Shot = {
  id: 'cliff-wide', t0: CLIFF0, t1: S(9) + 0.05,
  cam: [[0, cam([-0.5, 1.5, 4.6], [0.1, 1.6, -2.2], 50)], [S(9) + 0.05 - CLIFF0, cam([-0.45, 1.45, 4.2], [0.1, 1.6, -2.2], 50), 'lin']],
  sw: 1,
  set: (c) => <Clifftop t={c.t} ring={c.t > T_BONG ? Math.max(0, 1 - (c.t - T_BONG) / 1.2) : 0} />,
  cast: [
    alfC([
      [0, { x: -2.2, z: -0.4, ry: 1.2, spine: 18, face: 'worried' }],
      [0.85, { x: -0.6, z: -1.1, ry: 1.0 }],
      [1.0, { ry: 0.6, shR: [100, 10], elR: 20, handR: 'fist', spine: 6, face: 'angry' }],
      [1.15, { shR: [92, 6], elR: 8 }, 'out'],
      [1.4, { shR: [60, 10], elR: 40, face: 'shock', headNod: -20 }],
    ]),
    mateC([[0, { x: -2.8, z: 0.2, ry: 1.0 }], [1.0, { x: -1.45, z: -0.45 }], [1.4, { headNod: -20, face: 'disbelief' }]]),
    sk([[0.4, { shR: [80, 10], elR: 70 }], [1.15, { face: 'shock', shrug: 0.4 }], [1.6, { face: 'happy', shrug: 0 }]]),
  ],
};
const skTop: Shot = {
  id: 'sk-top', t0: S(9) + 0.05, t1: E(9) + 0.15,
  cam: [[0, cam([-0.1, 1.3, 2.4], [0.4, 2.9, -2.6], 52)], [E(9) + 0.15 - (S(9) + 0.05), cam([-0.05, 1.3, 2.15], [0.4, 2.95, -2.6], 52), 'lin']],
  sw: 1,
  set: (c) => <Clifftop t={c.t} />,
  cast: [sk([[0, { face: 'happy', shL: [40, 30], elL: 30, handL: 'open', headTilt: 6 }], [0.6, { shL: [110, 40], elL: 10 }], [1.4, { shL: [60, 30], elL: 30 }]])],
};
const alfEmpty: Shot = {
  id: 'alf-empty', t0: E(9) + 0.15, t1: E(10) + 0.2,
  cam: [[0, cam([0.6, 1.5, 1.4], [-0.45, 1.35, -1.2], 46)], [E(10) + 0.2 - (E(9) + 0.15), cam([0.5, 1.5, 1.2], [-0.45, 1.38, -1.2], 46), 'lin']],
  sw: 1,
  set: (c) => <Clifftop t={c.t} />,
  cast: [alfC([[0, { x: -0.55, z: -1.15, ry: 0.4, face: 'angry', spine: 0, shL: [60, 40], elL: 30, handL: 'open', shR: [60, 40], elR: 30, handR: 'open', headNod: -18 }], [0.4, { shL: [90, 50], shR: [90, 50] }]]),
    mateC([[0, { x: -1.4, z: -0.5 }]])],
};
// the gauge: the needle sits under a quarter and trembles
const gauge: Shot = {
  id: 'gauge', t0: E(10) + 0.2, t1: E(11) + 0.15,
  cam: [[0, cam([0.55, 1.75, 1.25], [0.7, 2.0, -1.8], 60)], [E(11) + 0.15 - (E(10) + 0.2), cam([0.55, 1.72, 0.95], [0.7, 1.95, -1.8], 58), 'lin']],
  sw: 1,
  set: (c) => <Clifftop t={c.t} needle={0.23 + 0.015 * Math.sin(c.t * 23)} />,
  cast: [sk([[0, { face: 'happy', spine: 18, headNod: 18, shL: [70, 20], elL: 20, handL: 'point' }], [0.8, { face: 'smug' }]])],
};
const alfFrom: Shot = {
  id: 'alf-from', t0: E(11) + 0.15, t1: E(12) + 0.15,
  cam: [[0, cam([-1.6, 1.45, 1.4], [-0.75, 1.3, -1.0], 46)], [E(12) + 0.15 - (E(11) + 0.15), cam([-1.5, 1.45, 1.2], [-0.75, 1.32, -1.0], 46), 'lin']],
  sw: 1,
  set: (c) => <Clifftop t={c.t} />,
  cast: [
    alfC([[0, { x: -0.55, z: -1.15, ry: 0.2, face: 'worried', spine: 4, shL: [40, 30], elL: 60, shR: [70, 30], elR: 30, handR: 'open', headTurn: -10 }]]),
    mateC([[0, { x: -1.4, z: -0.5, ry: 0.4, face: 'thinking', shR: [100, 30], elR: 130, twR: 20 }]]),
  ],
};
// "Pipes and ships": the Storekeeper points out to sea; we look past him at the grey sea and a tanker on the horizon
const skSea: Shot = {
  id: 'sk-sea', t0: E(12) + 0.15, t1: E(13) + 0.45,
  cam: [[0, cam([1.6, 3.2, 0.6], [0.2, 2.6, -6.5], 54)], [E(13) + 0.45 - (E(12) + 0.15), cam([1.5, 3.1, 0.2], [0.1, 2.5, -6.5], 54), 'lin']],
  sw: 1,
  set: (c) => (
    <Clifftop t={c.t} far={70}>
      <group position={[-4, -1.8, -26]}><mesh><boxGeometry args={[9, 1.6, 1.5]} /><meshStandardMaterial color="#8E2F2A" /></mesh><mesh position={[3.4, 1.2, 0]}><boxGeometry args={[1.5, 1.2, 1.3]} /><meshStandardMaterial color="#F4F1EA" /></mesh></group>
    </Clifftop>
  ),
  cast: [sk([[0, { ry: PI - 0.4, face: 'happy', shR: [10, 10], elR: 20, shL: [100, 30], elL: 5, handL: 'point', headTurn: -20 }], [0.5, { shL: [96, 10], ry: PI - 0.2 }], [1.5, { shL: [96, -10] }]])],
};

// ===================================== 0:36 the harbour quay =====================================
const Q0 = E(13) + 0.45;
const T_GRAB = Q0 + 0.5;
const pullAt = (t: number) => 1.6 * prog(t, T_GRAB + 0.25, S(15) - 0.35, 'in');
const mateQ = (t0: number): Actor => ({
  who: 'mate', seed: 2.2,
  keys: [
    [Q0 - t0, { x: PIPES[1].x - 0.05, z: 0.45, ry: PI, face: 'happy', spine: 20, crouch: 0.3, shL: [80, 10], elL: 30, shR: [80, -10], elR: 30, handL: 'fist', handR: 'fist' }],
    [T_GRAB - t0, { spine: 34, crouch: 0.5, face: 'angry' }],
    [T_GRAB + 0.25 - t0, { spine: 8, crouch: 0.2, ry: PI + 0.15, face: 'shock', shL: [100, 10], shR: [100, -10], elL: 5, elR: 5 }],
    [S(15) - 0.35 - t0, { x: PIPES[1].x - 0.05, z: 2.05, ry: PI - 0.2, spine: -12, face: 'scream', hipL: [-30, 6], knL: 10, hipR: [30, 6], knR: 30 }, 'in'],
    [S(15) + 0.4 - t0, { face: 'disbelief', spine: -4 }],
  ],
});
const alfQ = (t0: number, keys: Key3[] = []): Actor => ({ who: 'lead', seed: 0.3, pin: () => 0.5, keys: [[Q0 - t0, { x: 0.95, z: 0.6, ry: -0.6, face: 'worried', shL: [20, 10], elL: 30, shR: [20, 10], elR: 30 }], ...keys] });
const quayWide: Shot = {
  id: 'quay-wide', t0: Q0, t1: S(15) - 0.6,
  cam: [[0, cam([0.2, 2.1, 5.2], [0.0, 1.0, -1.0], 52)], [S(15) - 0.6 - Q0, cam([0.2, 1.95, 4.6], [0.0, 1.0, -0.6], 52), 'lin']],
  sw: 1,
  set: (c) => <Quay t={c.t} pull={pullAt(c.t)} />,
  cast: [mateQ(Q0), alfQ(Q0, [[S(14) - Q0, { headTurn: 25, face: 'disbelief' }]])],
};
const T_FLIP = S(15) - 0.4;
const board: Shot = {
  id: 'board', t0: S(15) - 0.6, t1: E(15) + 0.95,
  cam: [[0, cam([0.0, 1.85, 2.6], [1.25, 1.9, -1.3], 50)], [E(15) + 0.95 - (S(15) - 0.6), cam([0.1, 1.85, 2.35], [1.25, 1.95, -1.3], 50), 'lin']],
  shake: [[T_FLIP + 0.25 - (S(15) - 0.6), 0.6]],
  sw: 1,
  overlay: (c) => <FactCard t={c.t} at={S(15) + 0.5} until={E(15) + 0.95} source="Ofgem, 25 Nov 2026">Wholesale gas prices: roughly tripled</FactCard>,
  set: (c) => <Quay t={c.t} pull={1.6} board="×3" flip={prog(c.t, T_FLIP, T_FLIP + 0.25, 'out')} />,
  cast: [alfQ(S(15) - 0.6, [[S(15) - 0.6 - (S(15) - 0.6) + 0.0, { x: 0.6, z: 0.6, ry: 0.55, headNod: -22, face: 'worried' }], [0.35, { face: 'shock', shL: [150, 40], elL: 30, shR: [150, 40], elR: 30, handL: 'open', handR: 'open' }, 'out']]), mateQ(S(15) - 0.6)],
};

// ===================================== 0:41 the Post Office queue =====================================
const P0 = E(15) + 0.95;
const NAN_P = { x: -0.25, z: -1.05 };
const nanP = (keys: Key3[], held?: Actor['heldR']): Actor => ({ who: 'nan', seed: 1.1, keys: [[0, { ...NAN_P, ry: 0.35, face: 'neutral', shL: [50, 10], elL: 70, handL: 'fist', shR: [55, -10], elR: 70, handR: 'fist' }], ...keys], heldR: held });
const ALF_P = { x: 0.35, z: -0.25, ry: -2.6 };
const alfP = (keys: Key3[], pin: (ts: number) => number = () => 0.5): Actor => ({ who: 'lead', seed: 0.3, pin, keys: [[0, { ...ALF_P, face: 'worried', shL: [15, 8], elL: 20, shR: [15, 8], elR: 20 }], ...keys] });
const mateP = (keys: Key3[] = []): Actor => ({ who: 'mate', seed: 2.2, keys: [[0, { x: 0.75, z: 0.55, ry: -2.7, face: 'worried', shrug: 0.4, shL: [15, 10], elL: 20, shR: [15, 10], elR: 20 }], ...keys] });
const LETTER_P: [number, number, number] = [NAN_P.x + 0.05, 1.02, NAN_P.z + 0.3];
const Letter: React.FC<{ open: number }> = ({ open }) => (
  <group position={LETTER_P} rotation={[-0.35, 0.35, 0]}>
    <group scale={[1, Math.max(0.05, open), 1]}><BillLetter s={1.15} /></group>
    {open < 1 ? <mesh position={[0, -0.03, -0.005]}><planeGeometry args={[0.25, 0.15]} /><meshStandardMaterial color="#C9A86A" /></mesh> : null}
  </group>
);
const poWide: Shot = {
  id: 'po-wide', t0: P0, t1: S(16) + 0.25,
  cam: [[0, cam([0.35, 1.65, 3.4], [-0.05, 1.0, -1.2], 50)], [S(16) + 0.25 - P0, cam([0.3, 1.6, 3.0], [-0.05, 1.0, -1.2], 50), 'lin']],
  sw: 1,
  set: (c) => <PostOffice><Letter open={prog(c.ts, 0.7, 1.2, 'out')} /></PostOffice>,
  cast: [
    nanP([[0.3, { spine: 10, shR: [70, -10], elR: 40 }], [0.8, { shR: [60, -10], elR: 60, face: 'thinking' }]]),
    alfP([[0, { x: 0.9, z: 1.4 }], [0.6, { ...ALF_P }], [0.9, { face: 'disbelief' }]]),
    mateP([[0, { x: 1.2, z: 2.2 }], [0.7, { x: 0.75, z: 0.55 }]]),
  ],
};
const letter: Shot = {
  id: 'letter', t0: S(16) + 0.25, t1: E(16) + 0.2,
  cam: [[0, cam([0.25, 1.45, 0.75], [-0.15, 1.05, -0.85], 44)], [E(16) + 0.2 - (S(16) + 0.25), cam([0.22, 1.42, 0.55], [-0.15, 1.05, -0.85], 44), 'lin']],
  sw: 1,
  overlay: (c) => <FactCard t={c.t} at={S(16) + 0.6} until={E(16) + 0.2} source="Ofgem price cap, 1 Jan 2027">Typical bill: £1,723 → £2,166 a year</FactCard>,
  set: () => <PostOffice><Letter open={1} /></PostOffice>,
  cast: [nanP([[0, { face: 'bored', headNod: 10 }], [0.8, { face: 'disbelief' }]]), alfP([[0, { face: 'shock', spine: 14, headNod: 14 }]])],
};
const alfCapped: Shot = {
  id: 'alf-capped', t0: E(16) + 0.2, t1: E(17) + 0.55,
  cam: [[0, cam([-0.75, 1.62, -1.75], [0.4, 1.35, -0.1], 46)], [E(17) + 0.55 - (E(16) + 0.2), cam([-0.68, 1.62, -1.62], [0.4, 1.37, -0.1], 46), 'lin']],
  sw: 1,
  set: () => <PostOffice />,
  cast: [alfP([[0, { face: 'happy', shR: [70, 30], elR: 60, handR: 'point', headTilt: 6 }], [0.9, { face: 'worried', shR: [40, 20] }]]), mateP()],
};

// ===================================== 0:49 the twist: the real Britain flickers through =====================================
const T_FLICK = E(17) + 0.55;
const realAt = (t: number) => (t >= T_FLICK && t < T_FLICK + 0.12) || (t >= T_FLICK + 0.2 && t < T_FLICK + 0.38) || (t >= T_FLICK + 0.5 && t < T_FLICK + 0.9);
const meterAt = (t: number) => `£${(4.12 + 2.5 * Math.max(0, t - T_FLICK) ** 1.6).toFixed(2)}`;
const flick: Shot = {
  id: 'flick', t0: T_FLICK, t1: S(18) - 0.05,
  cam: [[0, cam([0.15, 1.5, 0.15], [0.55, 1.3, -1.9], 42)], [S(18) - 0.05 - T_FLICK, cam([0.2, 1.48, -0.25], [0.55, 1.3, -1.9], 42), 'lin']],
  sw: (ts) => (realAt(ts + T_FLICK) ? 0 : 1),
  set: (c) => <PostOffice sw={c.sw} steam={c.sw ? 0.8 : 0.1} meter={meterAt(c.t)} />,
  cast: [],
};
const nanTwist: Shot = {
  id: 'nan-twist', t0: S(18) - 0.05, t1: E(18) + 0.15,
  cam: [[0, cam([0.5, 1.4, 0.9], [-0.25, 1.1, -1.05], 42)], [E(18) + 0.15 - (S(18) - 0.05), cam([0.45, 1.38, 0.7], [-0.25, 1.12, -1.05], 42), 'lin']],
  sw: 1,
  overlay: (c) => <FactCard t={c.t} at={S(18) + 1.0} until={E(18) + 0.15} source="Ofgem, 25 Nov 2026">The cap limits the price per unit. Not your total bill.</FactCard>,
  set: (c) => <PostOffice meter={meterAt(c.t)} />,
  cast: [nanP([[0, { ry: 0.6, face: 'warm', shR: [40, -10], elR: 60, headTilt: 6 }], [0.6, { headNod: 6 }]])],
};
const alfDoes: Shot = {
  id: 'alf-does', t0: E(18) + 0.15, t1: E(19) + 0.1,
  cam: [[0, cam([-0.7, 1.62, -1.75], [0.4, 1.35, -0.1], 44)], [E(19) + 0.1 - (E(18) + 0.15), cam([-0.64, 1.62, -1.64], [0.4, 1.37, -0.1], 44), 'lin']],
  sw: 1,
  set: (c) => <PostOffice meter={meterAt(c.t)} />,
  cast: [alfP([[0, { face: 'disbelief', shL: [40, 30], elL: 50, handL: 'open', shR: [40, 30], elR: 50, handR: 'open' }]]), mateP()],
};
// "Each unit. Use more, pay more.": Nan taps the meter on the counter; it counts up faster and faster
const nanUnit: Shot = {
  id: 'nan-unit', t0: E(19) + 0.1, t1: E(20) + 0.15,
  cam: [[0, cam([0.1, 1.55, 0.6], [0.3, 1.2, -1.8], 46)], [E(20) + 0.15 - (E(19) + 0.1), cam([0.15, 1.5, 0.3], [0.35, 1.22, -1.8], 46), 'lin']],
  sw: 1,
  set: (c) => <PostOffice meter={meterAt(c.t)} />,
  cast: [nanP([
    [0, { x: 0.15, z: -1.45, ry: 0.5, face: 'warm', shR: [30, -10], elR: 60, shL: [20, 10], elL: 40 }],
    [0.45, { shR: [95, -30], elR: 20, handR: 'point', ry: 0.1 }],
    [1.3, { shR: [60, -20], elR: 50, handR: 'open', ry: 0.5 }],
  ])],
};
const alfOut: Shot = {
  id: 'alf-out', t0: E(20) + 0.15, t1: E(21) + 0.1,
  cam: [[0, cam([-0.72, 1.62, -1.72], [0.4, 1.37, -0.1], 42)], [E(21) + 0.1 - (E(20) + 0.15), cam([-0.64, 1.62, -1.6], [0.4, 1.39, -0.1], 42), 'lin']],
  sw: 1,
  set: (c) => <PostOffice meter={meterAt(c.t)} />,
  cast: [alfP([[0, { face: 'worried', shrug: 0.5, headTilt: -6 }], [0.5, { face: 'shock', shrug: 0.7 }]]), mateP()],
};
const nanMoney: Shot = {
  id: 'nan-money', t0: E(21) + 0.1, t1: E(22) + 0.3,
  cam: [[0, cam([-1.0, 1.4, 0.9], [-0.05, 1.05, -1.1], 44)], [E(22) + 0.3 - (E(21) + 0.1), cam([-0.9, 1.38, 0.65], [-0.05, 1.05, -1.1], 44), 'lin']],
  sw: 1,
  set: (c) => <PostOffice meter={meterAt(c.t)} />,
  cast: [nanP([[0, { x: 0.0, z: -1.15, ry: 0.0, face: 'sad', shR: [30, -10], elR: 60 }], [1.0, { face: 'warm', headNod: 8 }]]), alfP([[0, { face: 'sad', headNod: 12, shrug: -0.5 }]])],
};

// ===================================== 0:58 the cliffhanger: Grandad's meter key =====================================
const strobe = (t: number) => (Math.floor(t * 30 / 2) % 2 ? 1 : 0.2);
const KEY_P: [number, number, number] = [0.12, 1.02, -0.66];
const keyUp = (t: number) => prog(t, E(22) + 0.35, E(22) + 0.75, 'out');
const KeyProp: React.FC<{ t: number }> = ({ t }) => {
  const k = keyUp(t);
  return k > 0 ? <group position={[KEY_P[0], lerp(0.95, KEY_P[1], k), KEY_P[2]]} rotation={[PI / 2 - 0.15, 0, 0.3 + 0.05 * Math.sin(t * 9)]} scale={2.2}><MeterKey glow={t > E(22) + 0.75 ? strobe(t) : 0} /></group> : null;
};
const keyShot: Shot = {
  id: 'key', t0: E(22) + 0.3, t1: S(23) - 0.02,
  cam: [[0, cam([0.35, 1.4, 0.95], [0.03, 1.22, -0.85], 38)], [S(23) - 0.02 - (E(22) + 0.3), cam([0.3, 1.38, 0.7], [0.03, 1.24, -0.85], 38), 'lin']],
  shake: [[0.5, 0.5]],
  sw: (ts) => (ts > 0.45 ? (strobe(ts) > 0.5 ? 1 : 0.35) : 1),
  set: (c) => <PostOffice sw={c.sw} lights={c.ts > 0.45 ? 0.4 + 0.6 * strobe(c.t) : 1}><KeyProp t={c.t} /><pointLight position={[KEY_P[0], KEY_P[1] + 0.1, KEY_P[2] + 0.25]} intensity={c.ts > 0.45 ? 1.2 * strobe(c.t) : 0} distance={1.4} color="#FFD873" /></PostOffice>,
  cast: [nanP([[0, { x: 0.0, z: -1.15, ry: 0.0, face: 'thinking', shR: [70, -10], elR: 40, handR: 'fist', headNod: 14 }], [0.5, { face: 'shock', spine: -4 }]])],
};
const boothShout: Shot = {
  id: 'booth-shout', t0: S(23) - 0.02, t1: E(23) + 0.12,
  cam: [[0, cam([0.05, 1.5, 2.1], [0.75, 1.3, -0.2], 40)], [E(23) + 0.14 - S(23), cam([0.12, 1.5, 1.9], [0.75, 1.32, -0.2], 40), 'lin']],
  shake: [[0.05, 0.4]],
  set: () => <Booth tip={0} spill={0} />,
  cast: [{ who: 'producer', seed: 1.7, heldL: () => <Clipboard />, keys: [[0, { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8], elL: 75, twL: 30, handL: 'fist', spine: 18, face: 'scream', shR: [108, 20], elR: 6, handR: 'point', headTurn: -10 }], [0.4, { spine: 22, shR: [116, 20] }], [0.85, { spine: 20 }]] }],
};
const nanKey: Shot = {
  id: 'nan-key', t0: E(23) + 0.12, t1: E(24),
  cam: [[0, cam([-0.9, 1.45, 1.0], [0.0, 1.15, -0.95], 42)], [E(24) - (E(23) + 0.12), cam([-0.7, 1.4, 0.5], [0.02, 1.15, -0.95], 42), 'lin']],
  shake: [[E(24) - (E(23) + 0.12) - 0.3, 0.6]],
  sw: (ts) => (strobe(ts) > 0.5 ? 1 : 0.4),
  set: (c) => <PostOffice sw={c.sw} lights={0.4 + 0.6 * strobe(c.t)}><KeyProp t={c.t} /><pointLight position={[KEY_P[0], KEY_P[1] + 0.1, KEY_P[2] + 0.25]} intensity={1.2 * strobe(c.t)} distance={1.4} color="#FFD873" /></PostOffice>,
  cast: [
    nanP([[0, { x: 0.0, z: -1.15, ry: 0.0, face: 'shock', shR: [70, -10], elR: 40, handR: 'fist', headNod: -6, spine: -4 }], [1.0, { face: 'scream' }]]),
    alfP([[0, { face: 'shock', spine: -6 }]], (ts) => strobe(ts)),
  ],
};

export const ACT2: Shot[] = [
  whatif, cliffWide, skTop, alfEmpty, gauge, alfFrom, skSea,
  quayWide, board,
  poWide, letter, alfCapped,
  flick, nanTwist, alfDoes, nanUnit, alfOut, nanMoney,
  keyShot, boothShout, nanKey,
];
export const TITLE = { at: S(8) + 0.36, until: S(8) + 2.1 };
export const BLACK_AT = E(24);
export const TOTAL = E(24) + 0.4;
export const T_BONG_AT = T_BONG;

// EP26 Golden Britain, 0:21 to the end: the ladder (the price-board street, the vault), the twist (back in the real
// jeweller's in daylight: Nan and Grandad's sovereign) and the cliffhanger (Alfie's pin, engraved on the back of it).
// Kinetic test (the user's call, 5 Dec): Alfie bounces the whole time; a money shuffle and a bar-toss fidget only on
// the beats that need them. Every window is tied to src/episodes/ep26/lines.json.
import React from 'react';
import lines from '../../episodes/ep26/lines.json';
import { cam, Shot, Actor, Key3, prog, lerp, FactCard } from '../kit3';
import { Jewellers, GoldBar, Booth, Clipboard, JEWELLER, COUNTER } from './sets';
import { PriceStreet, Vault, VAULT_GUARD, Sovereign, Scales } from './sets2';

const PI = Math.PI;
const LN = lines as { i: number; start: number; end: number }[];
const S = (n: number) => LN.find((l) => l.i === n)!.start;
const E = (n: number) => LN.find((l) => l.i === n)!.end;
// voice.txt lines: 7-9 the street, 10-13 the vault, 14-20 the twist, 21-22 the cliffhanger
export const T0 = E(6) + 0.5; // where the cold open ends

// ---------- the bar: it shrinks on every tick of the board ----------
const T_TICK1 = T0 + 0.7, T_TICK2 = S(7) + 0.8, T_TICK3 = E(8) + 0.4, T_CRUMB = E(12) + 0.95;
const T_TWIST = E(13) + 1.05;
const SIZES: [number, number][] = [[T_TICK1, 1.2], [T_TICK2, 0.95], [T_TICK3, 0.7], [T_CRUMB, 0.16]];
const barScale = (t: number) => {
  if (t >= T_TWIST) return 1.5; // the real world: a normal bar again
  let s = 1.5;
  for (const [tk, to] of SIZES) {
    if (t < tk) break;
    const u = prog(t, tk, tk + 0.14, 'out');
    s = lerp(s, to, u) * (1 - 0.12 * Math.sin(PI * u)); // a squeeze as it goes
  }
  return s;
};
const toss = (t: number, t0: number, dur = 0.55, h = 0.28) => {
  const u = prog(t, t0, t0 + dur, 'lin');
  return u > 0 && u < 1 ? { y: 4 * h * u * (1 - u), r: 2 * PI * u } : { y: 0, r: 0 };
};
const T_TOSS1 = T0 + 0.05, T_TOSS2 = T_TWIST + 0.7;
const bar = (t: number) => {
  const k = toss(t, t < T_TWIST ? T_TOSS1 : T_TOSS2);
  const s = barScale(t);
  return <group position={[0, -0.03 + k.y, 0.05]} rotation={[k.r, PI / 2, 0]}><GoldBar s={s} glint={0.5} /></group>;
};

// Alfie in a shot that starts at t0 (episode time): keys in shot time; the bounce runs under everything.
const alf = (t0: number, base: Record<string, unknown>, keys: Key3[] = [], o: { pin?: (t: number) => number; shuffle?: [number, number][]; noBar?: boolean } = {}): Actor => ({
  who: 'lead', seed: 0.3, bounce: 1,
  heldR: o.noBar ? undefined : (ts) => bar(ts + t0),
  pin: (ts) => (o.pin ? o.pin(ts + t0) : 0.55),
  shuffle: o.shuffle?.map(([a, b]) => [a - t0, b - t0] as [number, number]),
  keys: [[0, base as Key3[1]], ...keys],
});
const mate = (base: Record<string, unknown>, keys: Key3[] = []): Actor => ({ who: 'mate', seed: 2.2, keys: [[0, base as Key3[1]], ...keys] });
const HOLD = { shR: [55, 10] as [number, number], elR: 100, handR: 'fist' as const, shL: [45, 20] as [number, number], elL: 95, handL: 'open' as const };

// ===================================== 0:21 the street under the price board =====================================
const flipAt = (t: number, at: number) => prog(t, at, at + 0.3, 'out') % 1;
const flips = (t: number) => [
  Math.max(flipAt(t, T_TICK1), flipAt(t, T_TICK2), flipAt(t, T_TICK3)),       // GOLD, down, every tick
  Math.max(flipAt(t, T_TICK1 + 0.08), flipAt(t, S(8) + 0.05)),                  // BREAD
  Math.max(flipAt(t, T_TICK2 + 0.08), flipAt(t, S(8) + 0.13)),                  // CHIPS
  Math.max(flipAt(t, T_TICK2 + 0.16), flipAt(t, S(8) + 0.21)),                  // RENT
];
const tickGlow = (t: number) => Math.max(...[T_TICK1, T_TICK2, T_TICK3, S(8) + 0.05].map((k) => (t >= k && t < k + 0.3 ? 1 - (t - k) / 0.3 : 0)));
const street = (t: number) => <PriceStreet sw={1} flip={flips(t)} glow={tickGlow(t)} />;
const ALF_S = { x: -0.45, z: 0.1, ry: 0.35 };
const MATE_S = { x: 0.5, z: -0.25, ry: -0.4 };
const T_HANDS = S(7) - 0.1, T_MPT = S(8) - 0.15, T_ABOARD = E(8) + 0.3, T_VAULT = E(9) + 0.45;
const stWide: Shot = {
  id: 'street-wide', t0: T0, t1: T_HANDS,
  cam: [[0, cam([0.35, 1.45, 3.6], [0.0, 2.0, -1.6], 56)], [T_HANDS - T0, cam([0.3, 1.45, 3.2], [0.0, 2.05, -1.6], 56), 'lin']],
  sw: 1,
  set: (c) => street(c.t),
  cast: [
    alf(T0, { ...ALF_S, ...HOLD, face: 'happy', headNod: 10 }, [[T_TICK1 - T0 + 0.05, { face: 'shock', headNod: 22, spine: 8 }]]),
    mate({ ...MATE_S, face: 'neutral', shL: [15, 10], elL: 20, shR: [15, 10], elR: 20, headNod: -14 }),
  ],
};
const stHands: Shot = {
  id: 'alf-hands', t0: T_HANDS, t1: T_MPT,
  cam: [[0, cam([0.05, 1.55, 1.95], [ALF_S.x, 1.3, ALF_S.z], 42)], [T_MPT - T_HANDS, cam([0.02, 1.55, 1.8], [ALF_S.x, 1.3, ALF_S.z], 42), 'lin']],
  sw: 1,
  set: (c) => street(c.t),
  cast: [alf(T_HANDS, { ...ALF_S, ...HOLD, face: 'shock', headNod: 22, spine: 8 }, [[0.5, { face: 'worried' }], [T_TICK2 - T_HANDS + 0.05, { face: 'scream', spine: -4, headNod: 10 }], [T_TICK2 - T_HANDS + 0.5, { face: 'disbelief', headNod: 18 }]])],
};
const stMate: Shot = {
  id: 'mate-board', t0: T_MPT, t1: T_ABOARD,
  cam: [[0, cam([1.3, 1.45, 2.6], [0.25, 1.9, -1.8], 52)], [T_ABOARD - T_MPT, cam([1.25, 1.45, 2.4], [0.25, 1.92, -1.8], 52), 'lin']],
  sw: 1,
  set: (c) => street(c.t),
  cast: [mate({ ...MATE_S, face: 'angry', shL: [150, 15], elL: 10, handL: 'point', shR: [20, 10], elR: 30, headNod: -18, headTurn: 10 }, [[0.3, { face: 'scream' }], [1.0, { face: 'angry', shL: [140, 15] }]])],
};
const stBoard: Shot = {
  id: 'alf-board', t0: T_ABOARD, t1: T_VAULT,
  // low, behind Alfie's shoulder, looking up at the board as GOLD ticks down
  cam: [[0, cam([-0.85, 1.05, 1.0], [0.0, 2.7, -3.4], 50)], [T_VAULT - T_ABOARD, cam([-0.8, 1.05, 0.8], [0.0, 2.75, -3.4], 50), 'lin']],
  sw: 1,
  set: (c) => street(c.t),
  cast: [alf(T_ABOARD, { ...ALF_S, ry: -0.35, ...HOLD, face: 'worried', headNod: -20 }, [[T_TICK3 - T_ABOARD + 0.05, { face: 'shock', headNod: -24, spine: -6 }]]), mate({ ...MATE_S, face: 'worried', shL: [15, 10], elL: 20, shR: [15, 10], elR: 20, headNod: -18 })],
};

// ===================================== 0:27 the vault =====================================
// They stand in the aisle facing -z, the open door behind them; the Guard (huge) stands in the aisle at GZ facing +z.
const GZ = -1.45;
const ALF_V = { x: -0.32, z: 0, ry: PI };
const MATE_V = { x: 0.38, z: 0.1, ry: PI };
// two big fingers on the raised hand, so "two" reads at phone size (the hand's own fingers point along -y)
const TwoFingers: React.FC = () => (
  <group position={[0, -0.09, 0]}>
    {[-1, 1].map((k) => (
      <mesh key={k} position={[k * 0.02, -0.06, 0]} rotation={[0, 0, k * 0.04]}>
        <capsuleGeometry args={[0.02, 0.1, 4, 10]} />
        <meshStandardMaterial color="#9A6A4A" roughness={0.6} />
      </mesh>
    ))}
  </group>
);
const guard = (keys: Key3[] = [], two?: (ts: number) => boolean): Actor => ({
  who: 'guard', look: VAULT_GUARD, seed: 4.4, mute: true,
  heldR: two ? (ts) => (two(ts) ? <TwoFingers /> : null) : undefined,
  keys: [[0, { x: 0, z: GZ, ry: 0, scale: 1.4, face: 'bored', shL: [10, 10], elL: 15, shR: [10, 10], elR: 15, headNod: 10 }], ...keys],
});
const T_GUARD = E(10) + 0.15, T_ONE = E(11) + 0.15, T_SHAKE = E(12) + 0.1, T_CRH = T_SHAKE + 0.75, T_ALFC = S(13) - 0.1;
const FINGERS = { shR: [140, 12] as [number, number], elR: 45, handR: 'two' as const };
const crumbDip = (t: number) => (t >= T_CRUMB && t < T_CRUMB + 0.5 ? 1 - (t - T_CRUMB) / 0.5 : 0);
const vWide: Shot = {
  id: 'vault-wide', t0: T_VAULT, t1: T_GUARD,
  cam: [[0, cam([0.25, 1.25, -1.9], [0.0, 1.45, 0.6], 54)], [T_GUARD - T_VAULT, cam([0.2, 1.2, -1.6], [0.0, 1.5, 0.6], 54), 'lin']],
  crack: 0.05,
  shake: [[0.08, 0.6]],
  sw: 1,
  set: () => <Vault sw={1} />,
  cast: [
    alf(T_VAULT, { ...ALF_V, ...HOLD, face: 'shock', headNod: -16, headTurn: 25 }, [[1.2, { headTurn: -25, face: 'disbelief' }]], { pin: (t) => (t < T_VAULT + 0.6 ? 1 : 0.6) }),
    mate({ ...MATE_V, face: 'shock', shL: [40, 25], elL: 30, handL: 'open', shR: [40, 25], elR: 30, handR: 'open', headNod: -20, headTurn: -15 }, [[1.1, { face: 'disbelief', headTurn: 20 }]]),
  ],
};
const vGuard: Shot = {
  id: 'guard-two', t0: T_GUARD, t1: T_ONE,
  // side-on: Alfie on the left looking up at the Guard on the right, the endless aisle behind
  cam: [[0, cam([0.05, 1.05, 0.75], [0.0, 2.15, -1.45], 70)], [T_ONE - T_GUARD, cam([0.05, 1.05, 0.65], [0.0, 2.17, -1.45], 70), 'lin']],
  sw: 1,
  set: () => <Vault sw={1} />,
  cast: [
    guard([[0.25, {}], [0.6, { ...FINGERS }, 'out']], (ts) => ts > 0.45),
    alf(T_GUARD, { ...ALF_V, x: -0.5, ry: PI - 0.3, ...HOLD, face: 'worried', headNod: -22 }, [[0.75, { face: 'disbelief' }]]),
    mate({ ...MATE_V, x: 0.6, ry: PI + 0.3, face: 'shock', shL: [15, 10], elL: 20, shR: [15, 10], elR: 20, headNod: -22 }),
  ],
};
const vOne: Shot = {
  id: 'mate-one', t0: T_ONE, t1: T_CRH,
  // over the Guard's shoulder onto Mate's hopeful face; the head-shake lands at the end
  cam: [[0, cam([0.98, 2.0, -2.3], [0.15, 1.3, 0.1], 50)], [T_CRH - T_ONE, cam([0.96, 1.98, -2.18], [0.15, 1.3, 0.1], 50), 'lin']],
  sw: 1,
  set: () => <Vault sw={1} />,
  cast: [
    guard([[0, { ...FINGERS }], [T_SHAKE - T_ONE - 0.2, { shR: [10, 10], elR: 15, handR: 'open' }], [T_SHAKE - T_ONE, { headTurn: 25 }], [T_SHAKE - T_ONE + 0.2, { headTurn: -25 }], [T_SHAKE - T_ONE + 0.4, { headTurn: 25 }], [T_SHAKE - T_ONE + 0.6, { headTurn: 0 }]], (ts) => ts < T_SHAKE - T_ONE - 0.1),
    mate({ ...MATE_V, face: 'warm', shL: [70, 20], elL: 80, handL: 'open', shR: [70, 20], elR: 80, handR: 'open', headNod: -18, headTilt: 10 }, [[T_SHAKE - T_ONE + 0.2, { face: 'sad', headNod: 4 }]]),
    alf(T_ONE, { ...ALF_V, ...HOLD, face: 'worried', headNod: -18 }),
  ],
};
const vCrumbHands: Shot = {
  id: 'crumb-hands', t0: T_CRH, t1: T_ALFC,
  cam: [[0, cam([ALF_V.x + 0.35, 1.6, -2.1], [ALF_V.x, 1.15, 0.0], 40)], [T_ALFC - T_CRH, cam([ALF_V.x + 0.33, 1.58, -1.98], [ALF_V.x, 1.15, 0.0], 40), 'lin']],
  shake: [[T_CRUMB - T_CRH, 0.7]],
  sw: 1,
  set: (c) => <Vault sw={1} tick={crumbDip(c.t)} />,
  cast: [alf(T_CRH, { ...ALF_V, ...HOLD, face: 'worried', headNod: 26, spine: 10 }, [[T_CRUMB - T_CRH + 0.05, { face: 'scream' }]])],
};
const vCrumb: Shot = {
  id: 'alf-crumb', t0: T_ALFC, t1: T_TWIST,
  cam: [[0, cam([-0.05, 1.5, -1.6], [ALF_V.x, 1.3, 0.0], 44)], [T_TWIST - T_ALFC, cam([-0.05, 1.48, -1.35], [ALF_V.x, 1.32, 0.0], 44), 'lin']],
  sw: 1,
  set: () => <Vault sw={1} />,
  cast: [
    alf(T_ALFC, { ...ALF_V, ...HOLD, shR: [85, 10], elR: 60, face: 'scream', headNod: 8, spine: -4 }, [[0.9, { face: 'sad', headNod: 14 }], [E(13) - T_ALFC + 0.3, { face: 'sad', headNod: 20, spine: 10 }]]),
    mate({ ...MATE_V, face: 'sad', shL: [15, 10], elL: 20, shR: [15, 10], elR: 20, headNod: 14 }),
  ],
};

// ===================================== 0:37 the twist: the real jeweller's, in daylight =====================================
const NAN_P = { x: 0.18, z: -1.3, ry: PI / 2 - 0.7 };
const ALF_J = { x: -0.32, z: -0.4, ry: PI / 2 - 0.55 };
const SCALES_P: [number, number, number] = [COUNTER.x - 0.05, COUNTER.h, COUNTER.z - 0.35];
const nan = (keys: Key3[] = []): Actor => ({ who: 'nan', seed: 1.1, keys: [[0, { ...NAN_P, face: 'warm', spine: 6, shL: [35, 15], elL: 80, handL: 'open', shR: [20, 10], elR: 30, handR: 'open', headTurn: -15 }], ...keys] });
const jeweller = (keys: Key3[] = []): Actor => ({
  who: 'jeweller', look: JEWELLER, seed: 6.1, mute: true,
  keys: [[0, { x: COUNTER.x + 0.5, z: COUNTER.z - 0.35, ry: -PI / 2, face: 'neutral', spine: 18, shL: [45, 10], elL: 70, shR: [45, 10], elR: 70, headNod: 22 }], ...keys],
});
const mateJ = (keys: Key3[] = []): Actor => ({ who: 'mate', seed: 2.2, keys: [[0, { x: -0.95, z: -1.35, ry: 0.65, face: 'neutral', shL: [15, 10], elL: 20, shR: [15, 10], elR: 20 }], ...keys] });
const day = (sw: number, extra: React.ReactNode = null, lamp = 1) => (
  <Jewellers sw={sw} hole={0} night={false} lamp={lamp}>
    <group position={SCALES_P}><Scales tip={0.4} /><group position={[0.11, 0.18, 0]} rotation={[-PI / 2, 0, 0]}><Sovereign s={1.6} /></group></group>
    {extra}
  </Jewellers>
);
// the grade flickers back: three violet-teal stutters over half a second, then plain daylight
const flick = (ts: number) => (ts < 0.5 ? (Math.floor(ts * 12) % 2 ? 0.8 : 0) : 0);
const T_NAN2 = E(14) + 0.2, T_ALFQ = E(15) + 0.2, T_SCALES = E(16) + 0.2, T_QUID = E(17) + 0.2, T_ALFUP = E(18) + 0.3, T_CENT = E(19) + 0.2, T_TURN = E(20) + 0.25;
const tWide: Shot = {
  id: 'twist-wide', t0: T_TWIST, t1: T_NAN2,
  cam: [[0, cam([-0.3, 1.65, 2.5], [0.3, 1.0, -0.9], 50)], [T_NAN2 - T_TWIST, cam([-0.25, 1.62, 2.2], [0.3, 1.02, -0.9], 50), 'lin']],
  crack: 0.02,
  sw: flick,
  set: (c) => day(c.sw),
  cast: [
    alf(T_TWIST, { ...ALF_J, shR: [30, 10], elR: 70, handR: 'fist', shL: [10, 10], elL: 20, face: 'shock', headNod: 4 }, [[0.6, { face: 'disbelief', shR: [60, 10], elR: 100, headNod: 16 }], [T_TOSS2 - T_TWIST, { face: 'happy' }]], { pin: () => 0.3 }),
    nan([[S(14) - T_TWIST, { headTurn: -30, face: 'warm' }]]),
    jeweller(),
    mateJ([[0.2, { face: 'shock' }], [1.0, { face: 'neutral' }]]),
  ],
};
const tNan: Shot = {
  id: 'nan-quarter', t0: T_NAN2, t1: T_ALFQ,
  cam: [[0, cam([0.85, 1.2, 0.95], [NAN_P.x, 1.15, NAN_P.z], 42)], [T_ALFQ - T_NAN2, cam([0.82, 1.2, 0.8], [NAN_P.x, 1.15, NAN_P.z], 42), 'lin']],
  sw: 0,
  overlay: (c) => <FactCard t={c.t} at={S(15) + 0.5} until={T_ALFQ} source="Chards; BullionVault, Dec 2026">Gold: about £4,040 an ounce in January. Under £3,000 now.</FactCard>,
  set: () => day(0),
  cast: [nan([[0, { headTurn: 0, face: 'warm', headNod: -8 }], [1.2, { shL: [60, 15], elL: 60, headNod: -2 }]]), jeweller()],
};
const tAlfQ: Shot = {
  id: 'alf-quarter', t0: T_ALFQ, t1: T_SCALES,
  cam: [[0, cam([0.45, 1.45, 0.85], [ALF_J.x, 1.3, ALF_J.z], 40)], [T_SCALES - T_ALFQ, cam([0.42, 1.45, 0.75], [ALF_J.x, 1.3, ALF_J.z], 40), 'lin']],
  shake: [[0.05, 0.35]],
  sw: 0,
  set: () => day(0),
  cast: [alf(T_ALFQ, { ...ALF_J, shR: [60, 10], elR: 100, handR: 'fist', shL: [40, 20], elL: 60, face: 'shock', spine: -6 }, [], { pin: () => 0.3 })],
};
const tScales: Shot = {
  id: 'scales', t0: T_SCALES, t1: T_QUID,
  // across the counter: the sovereign on the little brass pan, Nan beyond it
  cam: [[0, cam([1.7, 1.25, 0.45], [0.3, 1.0, -1.3], 40)], [T_QUID - T_SCALES, cam([1.65, 1.24, 0.33], [0.3, 1.0, -1.3], 40), 'lin']],
  sw: 0,
  set: () => day(0),
  cast: [nan([[0, { headTurn: 0, face: 'warm', shL: [55, 15], elL: 70, handL: 'point', headNod: -4 }]])],
};
const tQuid: Shot = {
  id: 'nan-quid', t0: T_QUID, t1: T_ALFUP,
  cam: [[0, cam([1.3, 1.2, 0.7], [NAN_P.x, 1.08, NAN_P.z], 42)], [T_ALFUP - T_QUID, cam([1.27, 1.2, 0.57], [NAN_P.x, 1.08, NAN_P.z], 42), 'lin']],
  sw: 0,
  set: () => day(0),
  cast: [nan([[0, { headTurn: 0, face: 'warm', shL: [40, 15], elL: 80, headNod: -6 }], [1.4, { face: 'happy', headTilt: 8 }]]), jeweller(), alf(T_QUID, { ...ALF_J, shR: [55, 10], elR: 100, handR: 'fist', shL: [15, 10], elL: 20, face: 'disbelief' }, [], { pin: () => 0.3 })],
};
const tAlfUp: Shot = {
  id: 'alf-up', t0: T_ALFUP, t1: T_CENT,
  cam: [[0, cam([0.45, 1.45, 0.9], [ALF_J.x, 1.25, ALF_J.z], 44)], [T_CENT - T_ALFUP, cam([0.4, 1.45, 0.75], [ALF_J.x, 1.26, ALF_J.z], 44), 'lin']],
  sw: 0,
  set: () => day(0),
  // the money shuffle: "So gold does go up?", grinning at his bar
  cast: [alf(T_ALFUP, { ...ALF_J, shR: [70, 10], elR: 100, handR: 'fist', shL: [30, 15], elL: 60, face: 'happy', headNod: 6 }, [[0.6, { face: 'laugh' }]], { pin: () => 0.3, shuffle: [[S(19) + 0.2, E(19) + 0.2]] })],
};
const tCent: Shot = {
  id: 'nan-century', t0: T_CENT, t1: T_TURN,
  cam: [[0, cam([-0.15, 1.5, 1.6], [0.1, 1.05, -0.9], 46)], [T_TURN - T_CENT, cam([-0.12, 1.48, 1.35], [0.1, 1.06, -0.9], 46), 'lin']],
  sw: 0,
  set: () => day(0),
  cast: [
    nan([[0, { headTurn: -45, face: 'warm', shL: [30, 15], elL: 60 }], [1.6, { headNod: 10 }]]),
    jeweller([[1.6, { shR: [60, 10], elR: 60, face: 'neutral' }]]),
    alf(T_CENT, { ...ALF_J, shR: [55, 10], elR: 100, handR: 'fist', shL: [15, 10], elL: 20, face: 'neutral', headTurn: 10 }, [[1.8, { face: 'smug' }]], { pin: () => 0.3 }),
    mateJ([[0, { face: 'neutral', headTurn: 20 }]]),
  ],
};

// ===================================== 0:56 the cliffhanger: the back of the sovereign =====================================
const strobe = (t: number) => (Math.floor(t * 30 / 2) % 2 ? 1 : 0.15);
const T_SHOUT = S(21) - 0.05, T_LAST = S(22) - 0.02;
const COIN_P: [number, number, number] = [COUNTER.x - 0.12, 1.2, COUNTER.z - 0.2];
const turnAt = (t: number) => prog(t, T_TURN + 0.25, T_TURN + 0.75, 'io');
const cTurn: Shot = {
  id: 'coin-turn', t0: T_TURN, t1: T_SHOUT,
  // the Jeweller holds it up under his lamp and turns it over: the pin, scratched into the gold
  cam: [[0, cam([COUNTER.x - 0.5, 1.24, COUNTER.z + 0.25], COIN_P, 34)], [T_SHOUT - T_TURN, cam([COUNTER.x - 0.42, 1.23, COUNTER.z + 0.17], COIN_P, 34), 'lin']],
  sw: (ts) => (ts > 1.0 ? (strobe(ts) > 0.5 ? 0.5 : 0) : 0),
  set: (c) => day(c.sw, <group position={COIN_P} rotation={[0, -0.95, 0]}><Sovereign s={7} turn={turnAt(c.t)} glow={c.t > T_TURN + 0.75 ? strobe(c.t) : 0} /></group>, c.ts > 1.0 ? strobe(c.t) * 1.5 : 1),
  cast: [],
};
const producer = (keys: Key3[]): Actor => ({ who: 'producer', seed: 1.7, keys, heldL: () => <Clipboard /> });
const cBooth: Shot = {
  id: 'booth-shout', t0: T_SHOUT, t1: T_LAST,
  cam: [[0, cam([0.05, 1.55, 2.3], [0.75, 1.3, -0.2], 42)], [T_LAST - T_SHOUT, cam([0.12, 1.55, 2.1], [0.75, 1.32, -0.2], 42), 'lin']],
  shake: [[0.05, 0.4]],
  set: () => <Booth />,
  cast: [producer([[0, { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8], elL: 75, twL: 30, handL: 'fist', spine: 18, face: 'scream', shR: [108, 20], elR: 6, handR: 'point', headTurn: -10 }], [0.4, { spine: 22, shR: [116, 20] }], [0.85, { spine: 20 }]])],
};
// Alfie: the pin flares, the shop lights strobe, cut to black on "Gra-"
const cAlf: Shot = {
  id: 'alf-pin', t0: T_LAST, t1: E(22),
  cam: [[0, cam([0.55, 1.5, 0.95], [ALF_J.x, 1.4, ALF_J.z], 40)], [E(22) - T_LAST, cam([0.5, 1.5, 0.8], [ALF_J.x, 1.4, ALF_J.z], 40), 'lin']],
  shake: [[E(22) - T_LAST - 0.45, 0.6]],
  sw: (ts) => (strobe(ts) > 0.5 ? 0.6 : 0),
  set: (c) => day(c.sw, null, strobe(c.t) * 1.5),
  cast: [alf(T_LAST, { ...ALF_J, shR: [60, 10], elR: 100, handR: 'fist', shL: [70, 10], elL: 120, handL: 'open', face: 'shock', headNod: 16, spine: 4 }, [[0.9, { face: 'scream', headNod: 0, spine: -8 }]], { pin: (t) => strobe(t) })],
};

export const ACT2: Shot[] = [
  stWide, stHands, stMate, stBoard,
  vWide, vGuard, vOne, vCrumbHands, vCrumb,
  tWide, tNan, tAlfQ, tScales, tQuid, tAlfUp, tCent,
  cTurn, cBooth, cAlf,
];
export const BLACK_AT = E(22);
export const TOTAL = E(22) + 0.4;

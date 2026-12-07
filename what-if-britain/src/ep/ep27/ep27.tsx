// EP27 Lights or Servers (What the World Wants, Part 3: electricity for AI data centres). The whole episode.
// Every time comes from src/episodes/ep27/lines.json, so a retake moves the shots with it.
// Kinetic test unchanged from EP26: Alfie bounces whenever he is on his feet (or a ladder), a money shuffle on the board
// beat and on "Lights are back!", one prop toss (the plug). New (the user's call, 7 Dec): a follow ask at ~0:22.
import React from 'react';
import words from '../../episodes/ep27/words.json';
import lines from '../../episodes/ep27/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp, clamp, FactCard } from '../kit3';
import {
  Street, DataHall, Substation, Booth, Clipboard, MARSHAL, LIGHT_ON, Plug, Kettle, Bill, HandPhone, Cuppa, Smoke, RackTrolley,
  ROW, SOCKET, METER, LADDER, HEDGE, SANTA, DC, HALL, SUB, SpinMeter,
} from './sets';

const PI = Math.PI;
type V3 = [number, number, number];
const LN = lines as { i: number; start: number; end: number }[];
const S = (n: number) => LN.find((l) => l.i === n)!.start;
const E = (n: number) => LN.find((l) => l.i === n)!.end;
// voice.txt lines: 1 opener | 2-3 Booth | 4-6 what-if street | 7 "What if Britain" | 8 follow ask | 9-10 hall |
// 11-14 substation | 15-17 the lever | 18-23 twist | 24-25 cliffhanger

// ---------- helpers ----------
const from = (a: Actor, t0: number): Actor => ({
  ...a, keys: a.keys.map(([t, p, e]) => [t - t0, p, e] as Key3),
  heldL: a.heldL && ((ts) => a.heldL!(ts + t0)), heldR: a.heldR && ((ts) => a.heldR!(ts + t0)), pin: a.pin && ((ts) => a.pin!(ts + t0)),
  bounce: typeof a.bounce === 'function' ? ((ts) => (a.bounce as (x: number) => number)(ts + t0)) : a.bounce,
  shuffle: a.shuffle?.map(([s0, s1]) => [s0 - t0, s1 - t0] as [number, number]),
});
/** A shot whose actors are written in episode time. */
const shot = (id: string, t0: number, t1: number, c0: [V3, V3, number], c1: [V3, V3, number], set: Shot['set'], cast: Actor[], extra: Partial<Shot> = {}): Shot => ({
  id, t0, t1, cam: [[0, cam(c0[0], c0[1], c0[2])], [t1 - t0, cam(c1[0], c1[1], c1[2]), 'lin']], set, cast: cast.map((a) => from(a, t0)), ...extra,
});
const strobe = (t: number) => (Math.floor(t * 30 / 2) % 2 ? 1 : 0.15);
const SEAT = { sit: true, hipL: [88, 8] as [number, number], knL: 88, hipR: [88, 8] as [number, number], knR: 88 };
const STAND = { sit: false, hipL: [0, 3] as [number, number], knL: 0, hipR: [0, 3] as [number, number], knR: 0 };
const ARMS_DOWN = { shL: [10, 10] as [number, number], elL: 15, shR: [10, 10] as [number, number], elR: 15, handL: 'open' as const, handR: 'open' as const };

// =========================================== 0:00 the bait: the street in daylight ===========================================
const T_CUT = E(1);                     // the narrator is cut off: the fuse blows
const T_TOSS = T_CUT - 1.35;            // Alfie tosses the plug down to Mate
const T_CATCH = T_TOSS + 0.6;
const T_PLUG = T_CUT - 0.08;            // Mate shoves it in
const T_LAND = T_CUT + 0.5;             // Alfie lands head-first in the hedge
const T_BOOTH = S(2) - 0.05;
const T_B2 = S(3) - 0.1;
const T_SWITCH = E(3) + 0.05;

const fuseAt = (t: number) => (t >= T_CUT && t < T_CUT + 0.35 ? 1 - (t - T_CUT) / 0.35 : 0);
const lightsAt = (t: number) => (t < T_CUT ? 1 : t < T_CUT + 0.12 ? 2.2 : 0); // a last blaze, then dark
const santaAt = (t: number) => prog(t, T_CUT + 0.15, T_CUT + 0.9, 'out');
const spinAt = (t: number) => (t < T_CUT ? t * (1.2 + 0.25 * t) : T_CUT * (1.2 + 0.25 * T_CUT)); // speeds up, then stops dead

// the plug's flight from Alfie's hand to Mate's (a world-space prop while it flies)
const HAND_TOP: V3 = [-0.45, 2.55, -0.85], HAND_MATE: V3 = [0.1, 1.15, -0.35];
const PlugFly: React.FC<{ t: number }> = ({ t }) => {
  const u = prog(t, T_TOSS, T_CATCH, 'lin');
  if (u <= 0 || u >= 1) return null;
  const p = HAND_TOP.map((a, i) => lerp(a, HAND_MATE[i], u)) as V3;
  p[1] += 0.6 * 4 * u * (1 - u);
  return <group position={p} rotation={[u * 9, 0, u * 4]}><Plug /></group>;
};
// the flash pattern escalates: twinkle while the groups pop on, then chase, alternate, and everything flashing at once
const modeAt = (t: number) => (t < 2.9 ? 0 : t < 4.6 ? 1 : t < T_TOSS ? 2 : 3);
const day = (t: number, extra: React.ReactNode = null) => (
  <Street t={t} dusk={0.85} night={1} seq={t} mode={modeAt(t)} lights={lightsAt(t)} spin={spinAt(t)} santa={santaAt(t)} fuse={fuseAt(t)} dcGlow={0.25}>
    <PlugFly t={t} />
    {t > T_CUT ? <Smoke p={[1.45, 1.3, ROW.z + 0.1]} t={t} /> : null}
    {extra}
  </Street>
);

// Alfie on the ladder, back to it, hanging a string of lights over his head; then the blast into the hedge.
const ON_LADDER = { x: LADDER.x + 0.05, y: 1.2, z: -1.05, ry: 0.35 };
const IN_HEDGE = { x: HEDGE.x + 0.05, y: 1.62, z: HEDGE.z, ry: 0.4, fz: PI }; // legs up out of the hedge
const alfBait: Actor = {
  who: 'lead', seed: 0.3,
  bounce: (t) => (t < T_CUT ? 1 : 0),
  heldR: (t) => (t < T_TOSS ? <group position={[0, -0.06, 0.03]} rotation={[0, 0, PI]}><Plug /></group> : null),
  heldL: (t) => (t < T_CUT ? <Clicker t={t} /> : null),
  keys: [
    [0, { ...ON_LADDER, ...STAND, shL: [95, 25], elL: 35, handL: 'fist', shR: [60, 20], elR: 70, handR: 'fist', face: 'smug', headNod: -4, headTurn: 20 }],
    ...LIGHT_ON.slice(1).flatMap((k, i): Key3[] => [
      [k - 0.22, { shL: [95, 25], elL: 40, face: 'smug', headTurn: 20 - 8 * i, headNod: -4 }],
      [k, { shL: [125, 20], elL: 0, face: i % 2 ? 'laugh' : 'happy', headTurn: 10 - 8 * i, headNod: -14 }, 'out'],
    ]),
    [T_TOSS - 0.5, { shR: [70, 20], elR: 70, face: 'smug', headNod: 14, headTurn: 25 }],
    [T_TOSS, { shR: [40, 30], elR: 10, handR: 'open', face: 'happy' }, 'out'],
    [T_CUT - 0.2, { shL: [150, 15], elL: 30, shR: [120, 20], elR: 30, face: 'happy', headNod: -8, headTurn: 0 }],
    [T_CUT + 0.05, { face: 'shock', shR: [170, 20], elR: 5, shL: [170, 20], elL: 5 }],
    // the blast: up and over, head-first into the hedge
    [T_CUT + 0.25, { x: -1.15, y: 2.7, z: -0.75, fz: 1.7, face: 'scream' }, 'out'],
    [T_LAND, { ...IN_HEDGE, face: 'scream', shL: [175, 25], elL: 5, shR: [175, 25], elR: 5 }, 'in'],
  ],
};
// Mate: holds the ladder with a mince pie, catches the plug, shoves it in, gets flattened by Santa
const MATE_LAD = { x: LADDER.x + 0.75, z: -0.45, ry: -0.35 };
const mateBait: Actor = {
  who: 'mate', seed: 2.2,
  heldL: (t) => (t < T_TOSS ? <mesh position={[0, -0.04, 0.03]}><cylinderGeometry args={[0.04, 0.035, 0.03, 14]} /><meshStandardMaterial color="#D9A25A" /></mesh> : null),
  heldR: (t) => (t >= T_CATCH && t < T_PLUG + 0.02 ? <group position={[0, -0.05, 0.03]}><Plug /></group> : null),
  keys: [
    [0, { ...MATE_LAD, ...STAND, shL: [55, 10], elL: 90, handL: 'fist', shR: [70, -10], elR: 40, handR: 'fist', face: 'bored', headNod: -18, headTurn: -20 }],
    [2.4, { headNod: -6, headTurn: 10, face: 'neutral' }],
    [T_TOSS, { face: 'shock', shR: [120, 10], elR: 20, handR: 'open', headNod: -20 }],
    [T_CATCH, { face: 'smug', shR: [60, 10], elR: 70, handR: 'fist', headNod: 4 }],
    // steps to the socket and bends down to it
    [T_CATCH + 0.4, { x: SOCKET[0] - 0.15, z: ROW.z + 0.55, ry: PI - 0.35, spine: 30, crouch: 0.35, shR: [80, 10], elR: 20 }],
    [T_PLUG, { shR: [95, 5], elR: 5, face: 'smug' }],
    [T_CUT + 0.05, { face: 'shock', spine: -10, crouch: 0, shR: [150, 30], elR: 20, shL: [150, 30], elL: 20 }],
    [T_CUT + 0.75, { face: 'scream', crouch: 0.6, spine: 20 }],
  ],
};

const bait = shot('bait', 0, 3.1,
  [[0.45, 1.45, 4.4], [-0.1, 3.05, -1.7], 62], [[0.2, 1.75, 3.4], [-0.3, 3.0, -1.5], 58],
  (c) => day(c.t), [alfBait, mateBait]);
const meter = shot('meter', 3.1, 3.85,
  [[0.95, 1.22, -0.95], [1.0, 1.08, ROW.z], 44], [[0.95, 1.2, -1.05], [0.98, 1.08, ROW.z], 44],
  (c) => day(c.t), []);
const wide = shot('wide', 3.85, T_LAND + 0.45,
  [[0.35, 1.95, 4.4], [-0.25, 1.55, -1.2], 54], [[0.3, 1.9, 4.0], [-0.35, 1.5, -1.2], 54],
  (c) => day(c.t), [alfBait, mateBait], { shake: [[T_CUT - 3.85, 1.0], [T_LAND - 3.85, 0.5]] });
// the stillness: one bauble rolls down the path, Alfie's legs up out of the hedge behind it
const T_STILL = T_LAND + 0.45;
/** Alfie's light-show remote: the red button lights each time he clicks. */
function Clicker({ t }: { t: number }) {
  const hot = LIGHT_ON.slice(1).some((k) => t >= k - 0.05 && t < k + 0.15);
  return (
    <group position={[0, -0.05, 0.04]}>
      <mesh><boxGeometry args={[0.05, 0.11, 0.025]} /><meshStandardMaterial color="#222" /></mesh>
      <mesh position={[0, 0.025, 0.014]}><sphereGeometry args={[0.012, 10, 8]} /><meshStandardMaterial color="#E02424" emissive="#FF3030" emissiveIntensity={hot ? 4 : 0.3} toneMapped={false} /></mesh>
    </group>
  );
}
const Bauble: React.FC<{ t: number }> = ({ t }) => {
  const u = prog(t, T_STILL, T_BOOTH, 'out');
  return <mesh position={[lerp(-0.15, 0.25, u), 0.05, lerp(-1.1, 0.35, u)]} rotation={[u * 8, 0, 0]}><sphereGeometry args={[0.05, 16, 12]} /><meshStandardMaterial color="#C8102E" metalness={0.6} roughness={0.2} /></mesh>;
};
const still = shot('still', T_STILL, T_BOOTH,
  [[0.55, 0.32, 0.95], [-0.7, 0.55, -0.6], 46], [[0.5, 0.32, 0.85], [-0.7, 0.55, -0.6], 46],
  (c) => day(c.t, <Bauble t={c.t} />), [alfBait, mateBait]);

// ---------- the Booth, 3 s ----------
const producer = (keys: Key3[]): Actor => ({ who: 'producer', seed: 1.7, keys, heldL: () => <Clipboard /> });
const prodBase = { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8] as [number, number], elL: 75, twL: 30, handL: 'fist' as const, shR: [10, 10] as [number, number], elR: 20 };
const booth1: Shot = {
  id: 'booth-prod', t0: T_BOOTH, t1: T_B2,
  cam: [[0, cam([0.05, 1.55, 2.2], [0.75, 1.25, -0.2], 44)], [T_B2 - T_BOOTH, cam([0.15, 1.55, 1.95], [0.75, 1.28, -0.2], 44), 'lin']],
  shake: [[0.1, 0.4]],
  set: () => <Booth />,
  cast: [producer([
    [0, { ...prodBase, face: 'angry', spine: 4 }],
    [0.12, { face: 'scream', shR: [150, 30], elR: 30, handR: 'fist' }],
    [0.7, { shR: [108, 20], elR: 6, handR: 'point', face: 'scream', headTurn: -10 }, 'out'],
  ])],
};
const narrator: Actor = {
  who: 'narrator', seed: 0.9,
  keys: [
    [0, { x: 0, y: 0.04, z: 0.02, ry: PI, ...SEAT, spine: 8, shL: [50, 10], elL: 60, shR: [50, 10], elR: 60, face: 'neutral' }],
    [0.15, { spine: 20, shL: [40, 10], elL: 90, shR: [40, 10], elR: 90, headNod: 22 }, 'out'], // leans right over the desk
  ],
};
const booth2: Shot = {
  id: 'booth-narr', t0: T_B2, t1: T_SWITCH,
  cam: [[0, cam([-0.6, 1.7, 2.1], [0.2, 1.0, -0.5], 48)], [T_SWITCH - T_B2, cam([-0.5, 1.68, 1.9], [0.2, 1.0, -0.5], 48), 'lin']],
  set: () => <Booth />,
  cast: [narrator, producer([[0, { ...prodBase, face: 'worried', spine: 8 }], [0.5, { face: 'shock', spine: 12 }]])],
};

// =========================================== 0:10 the drop: the same street at teatime, the what-if ===========================================
const night = (t: number, extra: React.ReactNode = null, o: { dcGlow?: number } = {}) => (
  <Street sw={1} dusk={1} t={t} lights={0} santa={1} levers ladder dcGlow={o.dcGlow ?? 1}>{extra}</Street>
);
const T_MATEK = S(4) - 0.1, T_ALFWHO = E(4) + 0.15, T_THEM = S(6) - 0.15, T_WHATIF = S(7) - 0.3, T_FOLLOW = S(8) - 0.2;
export const TITLE = { at: S(7) + 0.36, until: S(7) + 2.1 };
const SIT_HEDGE = { x: HEDGE.x + 0.15, y: HEDGE.h - 0.12, z: HEDGE.z + 0.1, ry: 0.35, fz: 0, ...SEAT };
const alfDrop: Actor = {
  who: 'lead', seed: 0.3, pin: (t) => (t < T_SWITCH + 1.2 ? 0.5 + 0.5 * Math.abs(Math.sin(t * 7)) : 0.6),
  keys: [
    [T_SWITCH, { ...IN_HEDGE, face: 'scream', shL: [175, 25], elL: 5, shR: [175, 25], elR: 5 }],
    [T_SWITCH + 0.45, { ...SIT_HEDGE, face: 'shock', shL: [40, 30], elL: 30, shR: [40, 30], elR: 30, spine: 10, headNod: 10 }, 'out'],
    [T_SWITCH + 1.1, { face: 'disbelief', headNod: -6, headTurn: 20 }],
    // stands up out of the hedge for his line
    [T_ALFWHO, { x: HEDGE.x + 0.55, y: 0, z: HEDGE.z + 0.55, ry: 0.55, ...STAND, face: 'disbelief', spine: 0, shL: [60, 30], elL: 40, shR: [60, 30], elR: 40, handL: 'open', handR: 'open', headNod: -4, headTurn: 25 }],
    [S(5) + 0.4, { face: 'angry', shL: [90, 40], elL: 20 }],
  ],
  bounce: (t) => (t > T_ALFWHO ? 1 : 0),
};
const MATE_DOOR = { x: 3.3, z: ROW.z + 0.35, ry: -0.35 };
const mateKettle: Actor = {
  who: 'mate', seed: 2.2,
  heldR: (t) => <group position={[0, -0.05 + 0.03 * Math.sin(t * 22), 0.06]} rotation={[0, PI / 2, 0.15 * Math.sin(t * 22)]}><Kettle s={1.2} /></group>,
  keys: [
    [0, { ...MATE_DOOR, ...STAND, shR: [70, 10], elR: 60, handR: 'fist', shL: [20, 15], elL: 30, face: 'angry', headNod: 8 }],
    [S(4) + 0.3, { shR: [95, 10], elR: 40, face: 'scream', headNod: -6 }],
    [E(4), { face: 'angry', headTurn: -30 }],
    // "Them.": he swings round and points down the street at the data centre
    [S(6) - 0.1, { ry: -0.9, shL: [100, -20], elL: 5, handL: 'point', face: 'angry', headTurn: 15, headNod: -6 }, 'out'],
  ],
};
const drop = shot('drop', T_SWITCH, T_MATEK,
  [[-0.5, 1.55, 1.9], [HEDGE.x + 0.15, 1.3, HEDGE.z + 0.1], 48], [[-0.55, 1.5, 1.7], [HEDGE.x + 0.15, 1.3, HEDGE.z + 0.1], 48],
  (c) => night(c.t, <Smoke p={[HEDGE.x + 0.15, 1.85, HEDGE.z + 0.1]} t={c.t} n={4} s={0.8} />), [alfDrop],
  { crack: 0.05, sw: (ts) => (ts < 0.05 ? 0 : 1), shake: [[0.45, 0.8]] });
const mateK = shot('mate-kettle', T_MATEK, T_ALFWHO,
  [[2.45, 1.55, 0.75], [3.3, 1.35, ROW.z], 44], [[2.5, 1.55, 0.6], [3.3, 1.38, ROW.z], 44],
  (c) => night(c.t, <pointLight position={[2.9, 2.2, ROW.z + 1.0]} color="#FFC98A" intensity={6} distance={4} decay={1.5} />), [mateKettle], { sw: 1 });
const alfWho = shot('alf-who', T_ALFWHO, T_THEM,
  [[-0.45, 1.5, 1.75], [HEDGE.x + 0.55, 1.35, HEDGE.z + 0.55], 42], [[-0.5, 1.5, 1.55], [HEDGE.x + 0.55, 1.38, HEDGE.z + 0.55], 42],
  (c) => night(c.t), [alfDrop], { sw: 1 });
// "Them.": over Mate's shoulder, down the street to the data centre glowing at the end
const them = shot('them', T_THEM, T_WHATIF,
  [[-0.8, 1.8, 2.7], [DC.x - DC.w / 2, 2.6, DC.z], 50], [[-0.5, 1.85, 2.6], [DC.x - DC.w / 2, 2.8, DC.z], 46],
  (c) => night(c.t), [], { sw: 1, onScreen: ['mate'] });
// "What if Britain had to choose...": high and wide, the whole terrace dark, the warehouse humming
const whatif = shot('whatif', T_WHATIF, T_FOLLOW,
  [[-1.5, 3.6, 5.4], [3.0, 1.6, -2.0], 54], [[-1.2, 3.4, 4.9], [3.2, 1.6, -2.0], 54],
  (c) => night(c.t), [
    { ...alfDrop, pin: () => 0.6, keys: [[0, { x: 0.9, z: 0.45, ry: 0.9, ...STAND, ...ARMS_DOWN, face: 'worried', headTurn: 20 }]], bounce: 1 },
    { ...mateKettle, keys: [[0, { x: 1.7, z: 0.3, ry: 1.1, ...STAND, shR: [40, 10], elR: 60, handR: 'fist', shL: [100, -20], elL: 5, handL: 'point', face: 'angry' }]] },
  ], { sw: 1 });
// the follow ask: Alfie grabs the fat cable on the kerb, turns to camera and jabs a thumb at the glow
const ALF_CABLE = { x: 1.4, z: 1.45, ry: -0.25 };
const alfFollow: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.7, bounce: 1,
  keys: [
    [T_FOLLOW, { ...ALF_CABLE, ...STAND, spine: 25, crouch: 0.3, shL: [70, 10], elL: 30, handL: 'fist', shR: [60, 10], elR: 30, handR: 'fist', face: 'angry', headNod: 10 }],
    [S(8) + 0.25, { spine: 4, crouch: 0, shL: [30, 15], elL: 40, shR: [40, 85], elR: 25, handR: 'point', face: 'smug', headNod: 0, headTurn: -10 }, 'out'],
    [S(8) + 1.0, { shR: [45, 95], elR: 15, face: 'happy', headTilt: 8 }],
  ],
};
const FollowTag: React.FC<{ t: number }> = ({ t }) => {
  const at = S(8) + 0.1, until = at + 1.6;
  if (t < at || t >= until) return null;
  const k = prog(t, at, at + 0.18, 'back'), out = 1 - prog(t, until - 0.2, until);
  return (
    <div style={{ position: 'absolute', top: 170, width: '100%', textAlign: 'center', opacity: clamp(k * 2) * out, transform: `scale(${0.5 + 0.5 * k})` }}>
      <span style={{ display: 'inline-block', background: '#E8263A', color: '#fff', fontFamily: 'Inter', fontWeight: 900, fontSize: 96, padding: '10px 46px', borderRadius: 60, border: '6px solid #111', boxShadow: '0 10px 0 rgba(0,0,0,.35)' }}>FOLLOW</span>
    </div>
  );
};
const follow = shot('follow', T_FOLLOW, E(8) + 0.3,
  [[1.15, 1.45, 3.05], [1.45, 1.25, 1.2], 44], [[1.2, 1.45, 2.8], [1.45, 1.28, 1.2], 44],
  (c) => night(c.t), [alfFollow], { sw: 1, overlay: (c) => <FollowTag t={c.t} /> });

// =========================================== 0:24 the data centre's gate hall ===========================================
const T_HALL = E(8) + 0.3, T_OTS = S(9) - 0.05, T_MATEH = S(10) - 0.05, T_SUB = E(10) + 0.55;
const flipAt = (t: number) => prog(t, T_HALL + 0.25, T_HALL + 1.2, 'out');
const hall = (t: number) => <DataHall t={t} flip={flipAt(t)} />;
const ALF_H = { x: -0.35, z: 0.9, ry: PI };
const MATE_H = { x: 0.45, z: 1.05, ry: PI };
const alfHall: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6, bounce: (t) => (t > T_HALL + 0.6 ? 1 : 0), shuffle: [[S(9) + 0.3, E(9) + 0.35]],
  keys: [
    // stumbles in over the cable
    [T_HALL, { ...ALF_H, z: 2.6, ...STAND, spine: 35, shL: [90, 30], elL: 20, shR: [90, 30], elR: 20, face: 'shock', headNod: 10 }],
    [T_HALL + 0.6, { ...ALF_H, spine: 0, shL: [15, 10], elL: 20, shR: [15, 10], elR: 20, face: 'disbelief', headNod: -24 }, 'out'],
    [S(9), { face: 'shock', headNod: -28, shL: [60, 40], elL: 30, shR: [60, 40], elR: 30 }],
  ],
};
const mateHall: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [T_HALL, { ...MATE_H, z: 2.9, ...STAND, spine: 25, ...ARMS_DOWN, face: 'worried', headNod: 6 }],
    [T_HALL + 0.7, { ...MATE_H, spine: 0, face: 'disbelief', headNod: -24 }, 'out'],
    [S(10), { face: 'shock', shL: [120, 20], elL: 20, handL: 'point', headNod: -20 }],
    [S(10) + 0.6, { face: 'angry', headTurn: -30, headNod: -6 }],
  ],
};
const hallWide = shot('hall-wide', T_HALL, T_OTS,
  [[0.9, 1.35, 4.6], [0.0, 2.2, -3.0], 54], [[0.8, 1.35, 4.2], [0.0, 2.35, -3.0], 54],
  (c) => hall(c.t), [alfHall, mateHall], { sw: 1, crack: 0.05 });
const hallOts = shot('hall-ots', T_OTS, T_MATEH,
  [[0.15, 2.0, 2.9], [0.0, HALL.boardY - 0.15, HALL.boardZ], 40], [[0.15, 2.0, 2.7], [0.0, HALL.boardY - 0.1, HALL.boardZ], 40],
  (c) => hall(c.t), [alfHall, mateHall], { sw: 1, onScreen: ['alfie'] });
const hallMate = shot('hall-mate', T_MATEH, T_SUB,
  [[0.35, 1.55, -0.6], [0.2, 1.5, 1.0], 46], [[0.32, 1.55, -0.45], [0.2, 1.5, 1.0], 46],
  (c) => hall(c.t), [alfHall, mateHall], { sw: 1 });

// =========================================== 0:30 the substation in the rain ===========================================
const T_NANQ = S(11) + 0.55, T_ALFPAY = E(11) + 0.15, T_BILL = S(13) - 0.1, T_MATEB = S(14) + 0.25, T_LEVER = E(14) + 0.3;
const T_CLANK = E(14) + 0.85, T_PHONE = S(16) - 0.1, T_BOTH = E(16) + 0.15, T_TWIST = E(17) + 1.0;
const pullAt = (t: number) => prog(t, T_CLANK - 0.3, T_CLANK, 'in');
const floodAt = (t: number) => prog(t, T_CLANK, T_CLANK + 0.25, 'out');
// the queue of racks rolls in from the right, past Nan, to the gate on the left
const Queue: React.FC<{ t: number }> = ({ t }) => (
  <group>
    {Array.from({ length: 11 }).map((_, i) => {
      const x = (((9 - i * 1.1 - 0.6 * t) + 3) % 12 + 12) % 12 - 3;
      return <group key={i} position={[x, 0, 0.15]}><RackTrolley t={t + i} /></group>;
    })}
  </group>
);
const sub = (t: number, queue = true) => <Substation t={t} pull={pullAt(t)} flood={floodAt(t)}>{queue ? <Queue t={t} /> : null}</Substation>;
const NAN_Q = { x: 4.9, z: 1.15, ry: -0.75 };
const ALF_Q = { x: 3.7, z: 1.55, ry: 0.65 };
const MATE_Q = { x: 4.45, z: 2.15, ry: -0.2 };
const nanQ: Actor = {
  who: 'nan', seed: 1.1,
  heldL: () => <group position={[0, -0.04, 0.05]} rotation={[0, PI / 2, 0]}><Kettle s={0.9} /></group>,
  heldR: (t) => <group position={[0, 0.12, 0.05]} rotation={[0, 0, PI]}><Bill glow={t > S(13) ? 1 : 0} s={1.4} /></group>,
  keys: [
    [0, { ...NAN_Q, ...STAND, shL: [25, 15], elL: 40, handL: 'fist', shR: [40, 15], elR: 70, handR: 'fist', face: 'angry', headNod: -6 }],
    [S(11) + 0.2, { shR: [70, 15], elR: 50, face: 'angry', headNod: -12 }],
    [S(13) - 0.05, { shR: [135, 15], elR: 25, face: 'angry', headNod: -14 }, 'out'], // the bill up high
    [E(13) + 0.6, { shR: [120, 15], elR: 30, face: 'warm' }],
  ],
};
const marshal: Actor = {
  who: 'marshal', look: MARSHAL, seed: 5.5, mute: true,
  heldL: () => <Clipboard />,
  keys: [
    [0, { x: -1.0, z: 1.25, ry: 0.9, ...STAND, shL: [16, -8], elL: 75, twL: 30, handL: 'fist', shR: [90, 40], elR: 60, handR: 'open', face: 'bored' }],
    ...Array.from({ length: 24 }).map((_, i) => [T_LEVER - 9 + i * 0.6, { shR: [90, i % 2 ? 10 : 60], elR: i % 2 ? 90 : 30 }] as Key3), // waving them through
  ],
};
const alfQ: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6, bounce: 1,
  keys: [
    [0, { ...ALF_Q, ...STAND, ...ARMS_DOWN, face: 'disbelief', headTurn: 20 }],
    [S(12), { face: 'worried', shL: [60, 30], elL: 40, shR: [60, 30], elR: 40, headTurn: 35 }],
    [E(12) + 0.2, { face: 'shock' }],
  ],
};
const mateQ: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [0, { ...MATE_Q, ...STAND, ...ARMS_DOWN, face: 'neutral', headTurn: 25 }],
    [S(14), { face: 'scream', shL: [80, 40], elL: 30, shR: [80, 40], elR: 30, headNod: -8 }],
    [E(14), { face: 'angry' }],
  ],
};
const subWide = shot('sub-wide', T_SUB, T_NANQ,
  [[1.4, 2.4, 6.6], [1.6, 1.0, -0.5], 56], [[1.6, 2.3, 6.1], [1.8, 1.0, -0.5], 56],
  (c) => sub(c.t), [nanQ, marshal, alfQ, mateQ], { sw: 1, crack: 0.05 });
const subNan = shot('nan-queue', T_NANQ, T_ALFPAY,
  [[4.0, 1.05, 2.6], [NAN_Q.x, 0.95, NAN_Q.z], 40], [[4.05, 1.05, 2.45], [NAN_Q.x, 0.97, NAN_Q.z], 40],
  (c) => sub(c.t), [nanQ], { sw: 1 });
const subAlf = shot('alf-pay', T_ALFPAY, T_BILL,
  [[4.45, 1.5, 3.25], [ALF_Q.x, 1.38, ALF_Q.z], 42], [[4.4, 1.5, 3.05], [ALF_Q.x, 1.4, ALF_Q.z], 42],
  (c) => sub(c.t), [alfQ, nanQ], { sw: 1 });
const BillCard: React.FC<{ t: number }> = ({ t }) => {
  const at = S(13) - 0.05; if (t < at) return null;
  const k = prog(t, at, at + 0.2, 'back');
  return (
    <div style={{ position: 'absolute', top: 260, left: 190, width: 700, transform: `translateY(${(1 - k) * 500}px) rotate(-3deg)`, background: '#F6F3EA', border: '6px solid #111', borderRadius: 14, boxShadow: '0 14px 0 rgba(0,0,0,.35)', fontFamily: 'Inter', color: '#111', overflow: 'hidden' }}>
      <div style={{ background: '#1F2F4F', color: '#fff', fontWeight: 900, fontSize: 52, padding: '16px 30px' }}>ELECTRICITY BILL</div>
      <div style={{ padding: '18px 30px 26px' }}>
        {['Energy used', 'Standing charge'].map((x) => <div key={x} style={{ fontSize: 40, fontWeight: 700, opacity: 0.45, margin: '8px 0' }}>{x}</div>)}
        <div style={{ fontSize: 66, fontWeight: 900, background: '#FFD400', padding: '6px 14px', marginTop: 10, borderRadius: 8 }}>NETWORK COSTS</div>
      </div>
    </div>
  );
};
const subBill = shot('nan-bill', T_BILL, T_MATEB,
  [[4.2, 1.45, 2.3], [NAN_Q.x - 0.05, 1.3, NAN_Q.z], 34], [[4.25, 1.42, 2.15], [NAN_Q.x - 0.05, 1.32, NAN_Q.z], 34],
  (c) => sub(c.t), [nanQ], { sw: 1, overlay: (c) => <BillCard t={c.t} /> });
const subMate = shot('mate-bills', T_MATEB, T_LEVER,
  [[3.8, 1.6, 3.6], [MATE_Q.x, 1.45, MATE_Q.z], 42], [[3.85, 1.6, 3.4], [MATE_Q.x, 1.48, MATE_Q.z], 42],
  (c) => sub(c.t), [mateQ, nanQ], { sw: 1 });
// the lever: Alfie hangs off it with his whole weight, Mate grabs his legs; it clanks over to HOMES
const LEV = { x: SUB.leverX, z: SUB.leverZ + 0.45 };
const alfLever: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.7,
  bounce: (t) => (t > T_CLANK + 0.2 ? 1 : 0), shuffle: [[S(15) + 0.05, E(15) + 0.3]],
  keys: [
    [T_LEVER, { x: LEV.x, y: 0.75, z: LEV.z, ry: PI - 0.25, ...STAND, shL: [178, 10], elL: 5, handL: 'fist', shR: [178, 10], elR: 5, handR: 'fist', knL: 60, knR: 60, hipL: [30, 5], hipR: [30, 5], face: 'scream', headNod: -20 }],
    [T_CLANK, { y: 0.3, knL: 20, knR: 20, hipL: [5, 5], hipR: [5, 5] }, 'in'],
    [T_CLANK + 0.25, { y: 0, ry: 0.4, z: LEV.z + 0.4, ...STAND, shL: [160, 30], elL: 15, shR: [160, 30], elR: 15, handL: 'fist', handR: 'fist', face: 'laugh', headNod: -10 }, 'out'],
  ],
};
const mateLever: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [T_LEVER, { x: LEV.x + 0.35, z: LEV.z + 0.55, ry: PI + 0.5, ...STAND, spine: 35, crouch: 0.3, shL: [80, 10], elL: 60, handL: 'fist', shR: [80, 10], elR: 60, handR: 'fist', face: 'angry', headNod: -14 }],
    [T_CLANK + 0.1, { spine: -20, crouch: 0.5, face: 'shock' }],
    [T_CLANK + 0.5, { x: LEV.x + 1.0, ry: 0.3, spine: 0, crouch: 0, face: 'happy', ...ARMS_DOWN }],
  ],
};
const lever = shot('lever', T_LEVER, T_PHONE,
  [[1.3, 1.9, 1.7], [LEV.x, 1.9, LEV.z - 0.3], 54], [[1.2, 1.9, 1.5], [LEV.x, 1.9, LEV.z - 0.3], 54],
  (c) => sub(c.t, false), [alfLever, mateLever], { sw: 1, shake: [[T_CLANK - T_LEVER, 1.0]] });
// the phone dies in Mate's hand
const matePhone: Actor = {
  who: 'mate', seed: 2.2,
  heldR: (t) => <group position={[0, -0.02, 0.06]}><HandPhone lit={t < S(16) + 0.05 ? 1 : 0} /></group>,
  keys: [
    [T_PHONE, { x: LEV.x + 0.75, z: LEV.z + 0.95, ry: -0.35, ...STAND, shR: [70, 10], elR: 95, handR: 'fist', shL: [15, 10], elL: 20, face: 'happy', headNod: 24 }],
    [S(16) + 0.1, { face: 'scream', shR: [95, 10], elR: 70, headNod: 16, spine: 6 }],
  ],
};
const phone = shot('phone', T_PHONE, T_BOTH,
  [[LEV.x + 0.5, 1.45, LEV.z + 3.0], [LEV.x + 0.75, 1.35, LEV.z + 0.95], 46], [[LEV.x + 0.55, 1.45, LEV.z + 2.8], [LEV.x + 0.75, 1.37, LEV.z + 0.95], 46],
  (c) => sub(c.t, false), [matePhone], { sw: 1 });
const alfBoth: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6, bounce: 1,
  keys: [
    [T_BOTH, { x: LEV.x, z: LEV.z + 0.85, ry: 0.35, ...STAND, shL: [30, 20], elL: 40, shR: [30, 20], elR: 40, face: 'disbelief', headTurn: 25 }],
    [S(17) + 0.3, { face: 'worried', shL: [60, 40], elL: 30, shR: [60, 40], elR: 30, headTurn: 0, headTilt: 10 }],
  ],
};
const both = shot('both', T_BOTH, T_TWIST,
  [[LEV.x + 0.45, 1.5, LEV.z + 2.45], [LEV.x, 1.4, LEV.z + 0.85], 42], [[LEV.x + 0.42, 1.5, LEV.z + 2.2], [LEV.x, 1.42, LEV.z + 0.85], 42],
  (c) => sub(c.t, false), [alfBoth, matePhone], { sw: 1 });

// =========================================== 0:46 the twist: back in the real street, daylight ===========================================
const flick = (ts: number) => (ts < 0.5 ? (Math.floor(ts * 12) % 2 ? 0.8 : 0) : 0);
const real = (t: number, sw = 0, extra: React.ReactNode = null, o: { screens?: number; strobe?: number } = {}) => (
  <Street sw={sw} dusk={0.85} night={1} t={t} lights={1} santa={0} ladder dcGlow={0.6} screens={o.screens ?? 0} strobe={o.strobe ?? 1}>{extra}</Street>
);
const T_NAN2 = S(19) - 0.1, T_ALFOUT = E(20) + 0.2, T_NAN3 = S(22) - 0.1, T_SCREENS = E(23) + 0.45, T_SHOUT = S(24) - 0.05, T_LAST = S(25) - 0.02;
const NAN_D = { x: 0.05, z: ROW.z + 0.45, ry: -0.15 };
const nanD: Actor = {
  who: 'nan', seed: 1.1,
  heldR: () => <group position={[0, -0.03, 0.06]}><Cuppa /></group>,
  keys: [
    [T_TWIST, { ...NAN_D, ...STAND, shR: [55, 10], elR: 95, handR: 'fist', shL: [20, 15], elL: 30, handL: 'open', face: 'warm', headTurn: -30 }],
    [S(19), { headTurn: -10, face: 'warm', shL: [50, 25], elL: 50 }],
    [S(20) + 0.3, { face: 'neutral', headNod: -6 }],
    [S(22), { face: 'warm', headTurn: -25, shL: [30, 20], elL: 40 }],
    [S(23) + 0.2, { face: 'smug', headTilt: 10, shL: [60, 30], elL: 40, handL: 'open' }],
  ],
};
const alfReal: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.3,
  bounce: 0,
  keys: [
    [T_TWIST, { ...IN_HEDGE, face: 'shock', shL: [175, 25], elL: 5, shR: [175, 25], elR: 5 }],
    // sits up on the hedge for "So the lights go out?"
    [T_ALFOUT - 0.35, { ...IN_HEDGE }],
    [T_ALFOUT, { ...SIT_HEDGE, face: 'shock', shL: [40, 30], elL: 30, shR: [40, 30], elR: 30, spine: 8, headTurn: 30 }, 'out'],
    [E(21) + 0.3, { face: 'disbelief' }],
    [S(23) + 0.4, { face: 'laugh', headNod: -6 }],
    [T_SCREENS, { face: 'neutral', headTurn: 60 }],
  ],
};
const tWide = shot('twist-wide', T_TWIST, T_NAN2,
  [[0.6, 1.6, 3.4], [-0.55, 1.0, -1.0], 50], [[0.55, 1.58, 3.1], [-0.55, 1.02, -1.0], 50],
  (c) => real(c.t, c.sw), [alfReal, nanD], { crack: 0.02, sw: flick });
const tNan = shot('nan-asked', T_NAN2, T_ALFOUT,
  [[0.45, 1.3, 0.55], [NAN_D.x - 0.25, 1.3, NAN_D.z], 46], [[0.4, 1.3, 0.4], [NAN_D.x - 0.25, 1.3, NAN_D.z], 46],
  (c) => real(c.t), [nanD],
  { overlay: (c) => <FactCard t={c.t} at={S(20)} until={T_ALFOUT} source="Ofgem, Jul 2026; NESO, Jun 2026">Data centres have asked for 80 GW. Britain's peak last winter: 47 GW.</FactCard> });
const tAlf = shot('alf-out', T_ALFOUT, T_NAN3,
  [[-0.65, 1.55, 1.55], [HEDGE.x + 0.15, 1.45, HEDGE.z + 0.1], 44], [[-0.7, 1.55, 1.4], [HEDGE.x + 0.15, 1.47, HEDGE.z + 0.1], 44],
  (c) => real(c.t), [alfReal], { shake: [[0.05, 0.35]] });
const tNan3 = shot('nan-towels', T_NAN3, T_SCREENS,
  [[-0.75, 1.55, 3.4], [-0.75, 1.0, -0.9], 52], [[-0.75, 1.55, 3.15], [-0.75, 1.02, -0.9], 52],
  (c) => real(c.t), [nanD, alfReal]);

// =========================================== 0:58 the cliffhanger: PIN 2 OF 2 ===========================================
const screensAt = (t: number) => (t > T_SCREENS + 0.45 ? 1 : 0);
const cScreens = shot('screens', T_SCREENS, T_SHOUT,
  [[1.2, 1.7, 2.6], [DC.x - DC.w / 2, 3.4, DC.z + 0.3], 50], [[1.6, 1.7, 2.5], [DC.x - DC.w / 2, 3.4, DC.z + 0.3], 48],
  (c) => real(c.t, c.t > T_SCREENS + 0.45 ? (strobe(c.t) > 0.5 ? 0.5 : 0) : 0, null, { screens: screensAt(c.t), strobe: c.t > T_SCREENS + 0.45 ? strobe(c.t) : 1 }),
  [], { shake: [[0.5, 0.5]], onScreen: [] });
const cBooth: Shot = {
  id: 'booth-shout', t0: T_SHOUT, t1: T_LAST,
  cam: [[0, cam([0.05, 1.55, 2.3], [0.75, 1.3, -0.2], 42)], [T_LAST - T_SHOUT, cam([0.12, 1.55, 2.1], [0.75, 1.32, -0.2], 42), 'lin']],
  shake: [[0.05, 0.4]],
  set: () => <Booth />,
  cast: [producer([[0, { ...prodBase, spine: 18, face: 'scream', shR: [108, 20], elR: 6, handR: 'point', headTurn: -10 }], [0.4, { spine: 22, shR: [116, 20] }], [0.85, { spine: 20 }]])],
};
const alfLast: Actor = {
  who: 'lead', seed: 0.3, pin: (t) => strobe(t),
  keys: [
    [T_LAST, { ...SIT_HEDGE, ry: 0.2, shL: [70, 10], elL: 120, handL: 'open', shR: [40, 30], elR: 30, face: 'shock', headNod: 16, spine: 4 }],
    [T_LAST + 0.9, { face: 'scream', headNod: 0, spine: -8, shR: [70, 40], elR: 30 }],
  ],
};
const cAlf = shot('alf-pin', T_LAST, E(25),
  [[-0.8, 1.6, 1.45], [HEDGE.x + 0.15, 1.5, HEDGE.z + 0.1], 42], [[-0.85, 1.6, 1.3], [HEDGE.x + 0.15, 1.52, HEDGE.z + 0.1], 42],
  (c) => real(c.t, strobe(c.t) > 0.5 ? 0.6 : 0, null, { screens: 1, strobe: strobe(c.t) }), [alfLast],
  { shake: [[E(25) - T_LAST - 0.45, 0.6]] });

// EP24 QA: a small move inside a shot reads as a held still. Every two-key move starts 2.6x further back.
const BOOST = 2.6;
const boost = (sh: Shot): Shot => {
  if (sh.cam.length !== 2) return sh;
  const [[t0, c0, e0], [t1, c1, e1]] = sh.cam;
  const B = (a: number[], b: number[]) => b.map((x, i) => x - (x - a[i]) * BOOST) as [number, number, number];
  return { ...sh, cam: [[t0, { p: B(c0.p, c1.p), t: B(c0.t, c1.t), fov: c1.fov - (c1.fov - c0.fov) * BOOST }, e0], [t1, c1, e1 ?? 'lin']] };
};

export const BLACK_AT = E(25);
export const TOTAL = E(25) + 0.4;
export const ep27 = makeEpisode3({
  id: 'ep27',
  shots: [
    bait, meter, wide, still, booth1, booth2,
    drop, mateK, alfWho, them, whatif, follow,
    hallWide, hallOts, hallMate,
    subWide, subNan, subAlf, subBill, subMate, lever, phone, both,
    tWide, tNan, tAlf, tNan3,
    cScreens, cBooth, cAlf,
  ].map(boost),
  words: words as any,
  total: TOTAL,
  blackAt: BLACK_AT,
  title: TITLE,
  hook: { node: <>Christmas lights <span style={{ color: '#FFD43B' }}>bill</span>?</>, until: 3.0 },
});
// unused imports kept out of the bundle
void METER; void SANTA; void SpinMeter;

// EP26 Golden Britain (What the World Wants, gold). This file holds the cold open (the test render, 0:00 to the
// "What if Britain...?" title). Every time comes from src/episodes/ep26/lines.json, so a retake moves the shots with it.
// v3.1: the Booth is 3 s at most and the drop lands by ~11.5 s. Wider framing throughout (the user's EP24 note).
import React from 'react';
import words from '../../episodes/ep26/words.json';
import lines from '../../episodes/ep26/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp } from '../kit3';
import { ACT2, BLACK_AT, TOTAL } from './act2';
import { Jewellers, Chippy, GoldBar, Coin, Loupe, SavingsJar, Booth, Clipboard, Note, JEWELLER, COUNTER, TRAP, CHIPPY } from './sets';

const PI = Math.PI;
const LN = lines as { i: number; start: number; end: number }[];
const S = (n: number) => LN.find((l) => l.i === n)!.start;
const E = (n: number) => LN.find((l) => l.i === n)!.end;
// voice.txt lines: 1 opener, 2-3 Booth, 4 Mate, 5 Alfie, 6 "What if Britain..."
const T_CUT = E(1);                  // the narrator is cut off mid-word: the floor goes
const T_LIFT = T_CUT - 1.3;          // Alfie hoists the bar over his head
const T_HOLE0 = T_CUT - 0.12, T_HOLE1 = T_CUT + 0.08;
const T_GONE = T_CUT + 0.3;           // he is through the floor
const T_BOOTH = S(2) - 0.05;
const T_B2 = S(3) - 0.15;
const T_SWITCH = E(3) + 0.05;
const T_MATE = S(4) - 0.1;
const T_RICH = E(4) + 0.15;
const T_WHATIF = S(6) - 0.3;
export const TEST_END = E(6) + 0.5;
export const TITLE = { at: S(6) + 0.36, until: S(6) + 2.1 };

const from = (a: Actor, t0: number): Actor => ({
  ...a, keys: a.keys.map(([t, p, e]) => [t - t0, p, e] as Key3),
  heldL: a.heldL && ((ts) => a.heldL!(ts + t0)), heldR: a.heldR && ((ts) => a.heldR!(ts + t0)), pin: a.pin && ((ts) => a.pin!(ts + t0)),
  bounce: typeof a.bounce === 'function' ? ((ts) => (a.bounce as (x: number) => number)(ts + t0)) : a.bounce,
  shuffle: a.shuffle?.map(([s0, s1]) => [s0 - t0, s1 - t0] as [number, number]),
});
// the fidget: he tosses the bar and catches it (a spinning arc above his hand) inside [t0, t0 + dur]
const toss = (ts: number, t0: number, dur = 0.55, h = 0.28) => {
  const u = prog(ts, t0, t0 + dur, 'lin');
  return u > 0 && u < 1 ? { y: 4 * h * u * (1 - u), r: 2 * PI * u } : { y: 0, r: 0 };
};

// ---------- the bait: Alfie over the trapdoor, three-quarters to camera, the counter on his left-front ----------
const AX = TRAP.x, AZ = TRAP.z;
const alfBait: Actor = {
  who: 'lead', seed: 0.3,
  bounce: (t) => (t < T_HOLE0 ? 1 : 0), shuffle: [[1.95, 2.95]],
  heldR: (t) => {
    if (t <= 1.6) return null;
    const k = toss(t, 4.5);
    return <group position={[0, -0.03 + k.y, 0.04]} rotation={[k.r, PI / 2, 0]}><GoldBar s={1.5} glint={0.4} /></group>;
  },
  keys: [
    // frame 1: the jar is already tipping in his left hand, coins pouring onto the counter
    [0, { x: AX, z: AZ, ry: PI / 2 - 0.55, spine: 8, shL: [80, 30], elL: 30, handL: 'fist', shR: [30, 10], elR: 60, face: 'happy', headNod: 6 }],
    [0.9, { shL: [95, 20], elL: 15, spine: 12, face: 'smug' }],
    [1.4, { shL: [20, 10], elL: 30, handL: 'open', shR: [60, 10], elR: 40, handR: 'open', face: 'happy' }],
    // the bar slides into his right hand; he kisses it
    [1.8, { shR: [70, 10], elR: 110, handR: 'fist', face: 'happy', headNod: 8 }],
    [3.4, { shR: [80, 20], elR: 140, face: 'smug', headNod: 14, spine: 6 }],
    [4.4, { shR: [70, 10], elR: 110, face: 'happy', headNod: 4 }],
    // the lift: both arms straight up, beaming
    [T_LIFT, { shR: [100, 10], elR: 60, shL: [60, 20], elL: 40, face: 'happy' }],
    [T_LIFT + 0.4, { shR: [172, 8], elR: 5, shL: [172, 8], elL: 5, spine: -6, face: 'laugh', headNod: -14 }, 'out'],
    [T_HOLE0, { face: 'laugh' }],
    [T_HOLE0 + 0.08, { face: 'shock', crouch: 0.1 }],
    [T_GONE, { y: -2.4, face: 'scream', shR: [176, 4], elR: 0, shL: [176, 4], elL: 0 }, 'in'],
  ],
};
const jeweller = (keys: Key3[]): Actor => ({
  who: 'jeweller', look: JEWELLER, seed: 6.1, mute: true,
  keys: [[0, { x: COUNTER.x + 0.5, z: COUNTER.z + 0.05, ry: -PI / 2, face: 'bored', spine: 14, shL: [30, 10], elL: 60, shR: [30, 10], elR: 60, headNod: 12 }], ...keys],
});
const mateBack = (keys: Key3[] = []): Actor => ({
  who: 'mate', seed: 2.2,
  heldR: () => <mesh position={[0, -0.05, 0.03]}><cylinderGeometry args={[0.04, 0.032, 0.13, 14]} /><meshStandardMaterial color="#F4F1EA" roughness={0.6} /></mesh>,
  keys: [[0, { x: -0.85, z: -1.45, ry: 0.55, face: 'bored', shR: [60, 8], elR: 100, handR: 'fist', shL: [5, 10], elL: 15 }], ...keys],
});
// the jar on the counter and the coins it spills (already pouring on frame 1)
const COINS = Array.from({ length: 22 }).map((_, i) => ({ x: COUNTER.x - 0.18 + ((i * 37) % 11) / 30, z: COUNTER.z + 0.45 + ((i * 53) % 13) / 18 - 0.35, c: i % 4 ? '#C9C2B2' : '#C8A44E', t: 0.04 * i }));
const Spill: React.FC<{ t: number }> = ({ t }) => (
  <group>
    <group position={[COUNTER.x - 0.15, COUNTER.h, COUNTER.z + 0.55]} rotation={[0, 0, PI / 2 - 0.2]}><SavingsJar /></group>
    {COINS.map((c, i) => {
      const u = prog(t, c.t, c.t + 0.35, 'in');
      return u > 0 ? <group key={i} position={[c.x, lerp(COUNTER.h + 0.25, COUNTER.h + 0.003, u), c.z]}><Coin c={c.c} /></group> : null;
    })}
    <group position={[COUNTER.x - 0.05, COUNTER.h + 0.003, COUNTER.z + 0.1]} rotation={[-PI / 2, 0, 0.4]}><Note value="20" s={0.9} /></group>
    {/* the bar the Jeweller slides across, until Alfie takes it */}
    {t < 1.75 ? <group position={[lerp(COUNTER.x + 0.15, COUNTER.x - 0.18, prog(t, 0.9, 1.5, 'out')), COUNTER.h, COUNTER.z + 0.3]}><GoldBar s={1.5} glint={0.5} /></group> : null}
  </group>
);
const holeAt = (t: number) => prog(t, T_HOLE0, T_HOLE1, 'in');
const lampAt = (t: number) => (t > T_HOLE0 && t < T_HOLE0 + 0.4 ? 0.5 + 0.5 * Math.abs(Math.sin(t * 40)) : 1);

const bait: Shot = {
  id: 'bait', t0: 0, t1: 3.0,
  cam: [[0, cam([0.75, 1.6, 1.6], [0.2, 1.15, -0.85], 46)], [3.0, cam([0.68, 1.58, 1.45], [0.2, 1.15, -0.85], 46), 'lin']],
  set: (c) => <Jewellers lamp={lampAt(c.t)}><Spill t={c.t} /></Jewellers>,
  cast: [alfBait, jeweller([[0.9, { shL: [70, 10], elL: 20, spine: 20, face: 'neutral' }], [1.6, { shL: [30, 10], elL: 60, spine: 14, face: 'bored' }]]), mateBack()],
};
const wide: Shot = {
  id: 'wide', t0: 3.0, t1: T_GONE + 0.25,
  cam: [
    [0, cam([-0.55, 1.75, 2.5], [0.3, 1.0, -0.9], 50)],
    [T_HOLE0 - 3.0, cam([-0.5, 1.72, 2.3], [0.3, 1.0, -0.9], 50), 'lin'],
    [T_GONE + 0.25 - 3.0, cam([-0.45, 1.85, 2.1], [0.0, 0.2, -0.75], 54), 'out'],
  ],
  shake: [[T_HOLE0 - 3.0, 0.7]],
  set: (c) => <Jewellers hole={holeAt(c.t)} lamp={lampAt(c.t)}><Spill t={c.t} /></Jewellers>,
  cast: [from(alfBait, 3.0), jeweller([[T_HOLE0 - 3.0, { face: 'bored' }], [T_HOLE0 + 0.15 - 3.0, { face: 'shock', spine: 4, headNod: -4 }]]),
    mateBack([[1.5, { headTurn: 20, face: 'neutral' }], [T_HOLE0 + 0.12 - 3.0, { face: 'shock', spine: -6, shL: [120, 30], elL: 30 }]])],
};
// the stillness: the Jeweller's loupe pops out and rolls across the glass
const T_STILL = T_GONE + 0.25;
const loupe: Shot = {
  id: 'loupe', t0: T_STILL, t1: T_BOOTH,
  cam: [[0, cam([0.25, 1.3, -0.05], [COUNTER.x + 0.05, COUNTER.h, COUNTER.z], 40)], [T_BOOTH - T_STILL, cam([0.27, 1.28, -0.12], [COUNTER.x + 0.05, COUNTER.h, COUNTER.z], 40), 'lin']],
  set: (c) => {
    const u = prog(c.ts, 0, 0.9, 'out');
    return <Jewellers hole={1}><Spill t={9} /><group position={[COUNTER.x + 0.05, COUNTER.h + 0.02, lerp(COUNTER.z - 0.4, COUNTER.z + 0.25, u)]} rotation={[u * 9, 0, PI / 2]} scale={2.2}><Loupe /></group></Jewellers>;
  },
  cast: [jeweller([[0, { face: 'shock', spine: 4, headNod: -6, shL: [10, 10], elL: 20, shR: [10, 10], elR: 20 }]])],
};

// ---------- the Booth, 3 s: "He's gone through the floor." / "F***'s sake. The pin!" ----------
const producer = (keys: Key3[]): Actor => ({ who: 'producer', seed: 1.7, keys, heldL: () => <Clipboard /> });
const prodBase = { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8] as [number, number], elL: 75, twL: 30, handL: 'fist' as const, shR: [10, 10] as [number, number], elR: 20 };
const narrator: Actor = {
  who: 'narrator', seed: 0.9,
  keys: [
    [0, { x: 0, y: 0.04, z: 0.02, ry: PI, sit: true, hipL: [90, 8], knL: 88, hipR: [90, 8], knR: 88, spine: 8, shL: [50, 10], elL: 60, shR: [50, 10], elR: 60, face: 'neutral' }],
    [0.15, { spine: 16, shL: [40, 10], elL: 90, shR: [40, 10], elR: 90, headNod: 18 }, 'out'], // leans over the desk, peering down
  ],
};
const booth1: Shot = {
  id: 'booth-narr', t0: T_BOOTH, t1: T_B2,
  cam: [[0, cam([-0.6, 1.7, 2.1], [0.2, 1.0, -0.5], 48)], [T_B2 - T_BOOTH, cam([-0.5, 1.68, 1.9], [0.2, 1.0, -0.5], 48), 'lin']],
  set: () => <Booth />,
  cast: [narrator, producer([[0, { ...prodBase, face: 'worried', spine: 8 }], [0.6, { face: 'shock', spine: 12 }]])],
};
const booth2: Shot = {
  id: 'booth-prod', t0: T_B2, t1: T_SWITCH,
  cam: [[0, cam([0.05, 1.55, 2.2], [0.75, 1.25, -0.2], 44)], [T_SWITCH - T_B2, cam([0.15, 1.55, 1.95], [0.75, 1.28, -0.2], 44), 'lin']],
  shake: [[0.1, 0.4]],
  set: () => <Booth />,
  cast: [producer([
    [0, { ...prodBase, face: 'angry', spine: 4 }],
    [0.12, { face: 'scream', shL: [16, -8], shR: [150, 30], elR: 30, handR: 'fist' }],   // slaps his forehead
    [0.7, { shR: [108, 20], elR: 6, handR: 'point', face: 'scream', headTurn: -10 }, 'out'],
  ])],
};

// ---------- the drop: the white crack; Alfie crashes down onto the chippy bench, the bar in his lap ----------
const SEAT = { x: CHIPPY.benchX + 0.02, y: 0.06, z: CHIPPY.benchZ, ry: PI / 2, sit: true, hipL: [88, 8] as [number, number], knL: 88, hipR: [88, 8] as [number, number], knR: 88 };
const barLap = (ts = 0, t0 = -9) => {
  const k = toss(ts, t0);
  return <group position={[0, -0.03 + k.y, 0.05]} rotation={[k.r, PI / 2, 0]}><GoldBar s={1.5} glint={0.6} /></group>;
};
const alfDrop: Actor = {
  who: 'lead', seed: 0.3, pin: (ts) => 0.5 + 0.5 * Math.abs(Math.sin(ts * 7)), heldR: () => barLap(),
  bounce: (ts) => prog(ts, 0.6, 1.0, 'io'), // lands, then the bounce comes straight back
  keys: [
    [0, { ...SEAT, y: 2.6, sit: false, shR: [170, 10], elR: 5, shL: [170, 10], elL: 5, face: 'scream' }],
    [0.32, { ...SEAT, shR: [60, 10], elR: 80, shL: [40, 20], elL: 60, spine: 18, face: 'shock', headNod: 14 }, 'in'],
    [0.55, { spine: 4, headNod: -4, face: 'disbelief' }, 'out'],
  ],
};
const drop: Shot = {
  id: 'drop', t0: T_SWITCH, t1: T_MATE,
  cam: [[0, cam([0.4, 1.4, 1.6], [CHIPPY.benchX + 0.3, 0.9, CHIPPY.benchZ], 48)], [T_MATE - T_SWITCH, cam([0.32, 1.38, 1.45], [CHIPPY.benchX + 0.3, 0.9, CHIPPY.benchZ], 48), 'lin']],
  crack: 0.05,
  shake: [[0.33, 0.8]],
  sw: (ts) => (ts < 0.05 ? 0 : 1),
  set: (c) => <Chippy sw={c.sw} />,
  cast: [alfDrop],
};

// ---------- "Chips cost a flake of gold!": Mate at the hatch, holding up his gold flake, under the menu board ----------
const mateFlake: Actor = {
  who: 'mate', seed: 2.2,
  heldR: () => <group position={[0, -0.02, 0.03]}><GoldBar s={0.45} glint={0.5} /></group>,
  keys: [
    [0, { x: CHIPPY.hatchX - 0.1, z: CHIPPY.counterZ + 0.6, ry: -0.25, face: 'angry', shR: [70, 10], elR: 90, handR: 'fist', shL: [60, 30], elL: 60, handL: 'point' }],
    [0.4, { shR: [120, 10], elR: 40, face: 'scream', headNod: -8 }, 'out'],
    [1.2, { shL: [130, 10], elL: 20, headTurn: 25, face: 'angry' }],   // jabs at the menu board
  ],
};
const mate1: Shot = {
  id: 'mate-flake', t0: T_MATE, t1: T_RICH,
  cam: [[0, cam([-0.35, 1.6, 1.3], [0.3, 1.6, -1.8], 50)], [T_RICH - T_MATE, cam([-0.3, 1.6, 1.1], [0.3, 1.62, -1.8], 50), 'lin']],
  sw: 1,
  set: () => <Chippy />,
  cast: [mateFlake],
};

// ---------- "So my bar makes me rich?": Alfie on the bench, grinning at the bar ----------
const alfRich: Actor = {
  who: 'lead', seed: 0.3, pin: () => 0.6, heldR: (ts) => barLap(ts, 0.15),
  bounce: 1, shuffle: [[1.35, 2.5]], // "...makes me rich?": the money shuffle on the bench
  keys: [
    [0, { ...SEAT, ry: PI / 2 - 0.4, shR: [55, 10], elR: 95, shL: [30, 20], elL: 70, spine: 14, face: 'disbelief', headNod: 18 }],
    [0.6, { face: 'smug', headNod: 10, headTilt: 8 }],
    [1.2, { face: 'laugh', shR: [90, 10], elR: 110, headNod: 4 }],
  ],
};
const rich: Shot = {
  id: 'rich', t0: T_RICH, t1: T_WHATIF,
  cam: [[0, cam([-0.2, 1.2, 0.75], [CHIPPY.benchX + 0.15, 0.95, CHIPPY.benchZ], 42)], [T_WHATIF - T_RICH, cam([-0.25, 1.18, 0.6], [CHIPPY.benchX + 0.15, 0.95, CHIPPY.benchZ], 42), 'lin']],
  sw: 1,
  set: () => <Chippy />,
  cast: [alfRich],
};

// ---------- "What if Britain's pound was still made of gold?": the whole chippy ----------
const whatif: Shot = {
  id: 'whatif', t0: T_WHATIF, t1: TEST_END,
  cam: [[0, cam([0.35, 1.7, 2.7], [-0.3, 1.0, -1.2], 52)], [TEST_END - T_WHATIF, cam([0.35, 1.68, 2.35], [-0.3, 1.02, -1.2], 52), 'lin']],
  sw: 1,
  set: () => <Chippy />,
  cast: [
    { ...alfRich, shuffle: [], heldR: () => barLap(), keys: [[0, { ...SEAT, ry: PI / 2 - 0.6, shR: [50, 10], elR: 110, shL: [50, 20], elL: 110, spine: 18, face: 'happy', headNod: 12 }], [1.5, { face: 'smug', headTilt: -6 }]] },
    { ...mateFlake, keys: [[0, { x: 0.35, z: -0.95, ry: -0.8, face: 'bored', shR: [40, 10], elR: 100, handR: 'fist', shL: [10, 10], elL: 20 }], [1.4, { headTurn: -20, face: 'disbelief' }]] },
  ],
};

// EP24 QA: a small move inside a shot reads as a held still. Every two-key move starts 2.6x further back.
const BOOST = 2.6;
const boost = (sh: Shot): Shot => {
  if (sh.cam.length !== 2) return sh;
  const [[t0, c0, e0], [t1, c1, e1]] = sh.cam;
  const B = (a: number[], b: number[]) => b.map((x, i) => x - (x - a[i]) * BOOST) as [number, number, number];
  return { ...sh, cam: [[t0, { p: B(c0.p, c1.p), t: B(c0.t, c1.t), fov: c1.fov - (c1.fov - c0.fov) * BOOST }, e0], [t1, c1, e1 ?? 'lin']] };
};

export const ep26 = makeEpisode3({
  id: 'ep26',
  shots: [bait, wide, loupe, booth1, booth2, drop, mate1, rich, whatif, ...ACT2].map(boost),
  words: words as any,
  total: TOTAL,
  blackAt: BLACK_AT,
  title: TITLE,
  hook: { node: <>Savings into <span style={{ color: '#FFD43B' }}>gold</span>?</>, until: 3.0 },
});

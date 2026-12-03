// EP25 The Present That Never Came (Christmas Money Traps, Part 1). This file holds the cold open (the test render,
// 0:00 to "Where'd he go?"). Every time comes from src/episodes/ep25/lines.json (tools/cast_voice.py), so a retake
// moves the shots with it. v3.1 test: the Booth is 3 s at most and the drop lands by ~11 s.
import React from 'react';
import words from '../../episodes/ep25/words.json';
import lines from '../../episodes/ep25/lines.json';
import { makeEpisode3, cam, Shot, Actor, prog, lerp } from '../kit3';
import { ACT2, TITLE, BLACK_AT, TOTAL } from './act2';
import { Market, FlatCard, CardFront, GiftBox, Star, Booth, Clipboard, FallingNote, Note, SELLER, STALL } from './sets';

const PI = Math.PI;
const L = (i: number) => (lines as { i: number; start: number; end: number }[]).find((l) => l.i === i)!;
// line numbers in voice.txt: 1 opener, 2-3 Booth, 4 Mate, 5 Alfie, 6 Seller, 7 Alfie ("Where'd he go?")
const T_CUT = L(1).end;          // the narrator is cut off mid-word
const T_SLAM = T_CUT - 0.06;      // the hatch slams on Alfie's arm (that is what cuts him off)
const T_FOLD0 = T_SLAM + 0.2, T_FOLD1 = T_SLAM + 0.62; // the stall tips over on top of him
const T_BOOTH = L(2).start - 0.05;
const T_SWITCH = L(3).end + 0.05; // the pin fires under the cardboard
const T_MATE = L(4).start - 0.35;
const T_ALF = L(5).start - 0.25;
const T_SELL = L(6).start - 0.45;
const T_GONE = L(6).end + 0.1;
export const TEST_END = L(7).end + 0.6;

// an actor keyed in episode time, played inside a shot that starts at t0
const from = (a: Actor, t0: number): Actor => ({
  ...a, keys: a.keys.map(([t, p, e]) => [t - t0, p, e] as Actor['keys'][number]),
  heldL: a.heldL && ((ts) => a.heldL!(ts + t0)), heldR: a.heldR && ((ts) => a.heldR!(ts + t0)), pin: a.pin && ((ts) => a.pin!(ts + t0)),
});

// ---------- the bait: Alfie at the hatch, facing +x; his right hand (with the notes) is on the camera side ----------
const AX = 0.3, AZ = STALL.z + 0.05;
const fling = (t0: number, n: number, period = 0.55): Actor['keys'] => {
  const k: Actor['keys'] = [];
  for (let i = 0; i < n; i++) {
    const t = t0 + i * period;
    k.push([t, { shR: [70, 8], elR: 95, spine: -4, headNod: 2, face: i % 2 ? 'happy' : 'smug' }]);
    k.push([t + period * 0.4, { shR: [92, 2], elR: 8, spine: 10, headNod: 8 }, 'out']);
  }
  return k;
};
const N_FLING = Math.floor((T_SLAM - 0.4) / 0.55);
const alfFling: Actor = {
  who: 'lead', seed: 0.3,
  keys: [
    [0, { x: AX, z: AZ, ry: PI / 2, spine: 4, shL: [30, 14], elL: 80, handL: 'fist', shR: [70, 8], elR: 95, handR: 'open', face: 'smug', headNod: 2 }],
    ...fling(0.05, N_FLING),
    [T_SLAM - 0.15, { shR: [90, 2], elR: 4, spine: 12, face: 'happy' }],
    // the hatch comes down on his arm
    [T_SLAM, { face: 'shock', shR: [86, 0], elR: 0, spine: 16, headNod: 10 }],
    [T_SLAM + 0.12, { face: 'scream', spine: 6, headNod: -12, shL: [120, 40], elL: 30, crouch: 0.15 }, 'out'],
    // the stall comes down on top of him
    [T_FOLD0 + 0.15, { face: 'scream', headNod: -25, fz: 0.15, crouch: 0.3 }],
    [T_FOLD1 - 0.05, { fz: 1.2, vis: 1 }, 'in'],
    [T_FOLD1, { vis: 0 }],
  ],
};
const mateBehind = (keys: Actor['keys']): Actor => ({
  who: 'mate', seed: 2.2,
  keys: [[0, { x: -0.55, z: -1.75, ry: 0.85, face: 'neutral', shR: [60, 8], elR: 100, handR: 'fist', shL: [5, 10], elL: 15, headTurn: 20 }], ...keys],
});

/** The notes Alfie throws: one leaves his hand on every fling and sails into the hatch. */
const ThrownNotes: React.FC<{ t: number }> = ({ t }) => (
  <group>
    {Array.from({ length: N_FLING }).map((_, i) => {
      const t0 = 0.05 + i * 0.55 + 0.2, u = prog(t, t0, t0 + 0.4, 'lin');
      if (u <= 0 || u >= 1) return null;
      return <FallingNote key={i} from={[AX + 0.35, 1.42, AZ + 0.22]} to={[STALL.front + 0.35, 1.35, AZ + 0.1 * ((i % 3) - 1)]} u={u} spin={1.2} />;
    })}
  </group>
);
const hatchAt = (t: number) => (t < T_SLAM - 0.08 ? 1 : 1 - prog(t, T_SLAM - 0.08, T_SLAM, 'in'));
const foldAt = (t: number) => prog(t, T_FOLD0, T_FOLD1, 'in');

// ---------- 0:00 bait: close on Alfie flinging twenties into the hatch, already moving on frame 1 ----------
const flingClose: Shot = {
  id: 'fling', t0: 0, t1: 3.0,
  cam: [[0, cam([0.05, 1.85, 2.5], [0.65, 1.35, -0.95], 50)], [3.0, cam([0.1, 1.82, 2.35], [0.65, 1.35, -0.95], 50), 'lin']],
  set: (c) => <Market rainU={c.t + 2}><ThrownNotes t={c.t} /></Market>,
  cast: [alfFling, mateBehind([[1.0, { headTurn: 30, shR: [80, 8], elR: 130 }], [1.6, { shR: [60, 8], elR: 100 }]])],
};

// ---------- 0:03 wide: the stall, Alfie, Mate sipping; the hatch slams, the stall folds on him ----------
const wide: Shot = {
  id: 'wide', t0: 3.0, t1: T_FOLD1 + 0.35,
  cam: [
    [0, cam([-1.0, 1.7, 2.4], [0.35, 1.25, -1.0], 50)],
    [T_SLAM - 3.0, cam([-0.95, 1.68, 2.25], [0.35, 1.2, -1.0], 50), 'lin'],
    [T_FOLD1 + 0.35 - 3.0, cam([-0.9, 1.5, 2.2], [0.1, 0.6, -1.0], 54), 'out'],
  ],
  shake: [[T_SLAM - 3.0, 0.5], [T_FOLD1 - 3.0, 1.0]],
  set: (c) => <Market rainU={c.t + 2} hatch={hatchAt(c.t)} fold={foldAt(c.t)} lightsOff={prog(c.t, T_FOLD1 + 0.15, T_FOLD1 + 0.6) * 0.7}><ThrownNotes t={c.t} /></Market>,
  cast: [from(alfFling, 3.0), mateBehind([[0.3, { headTurn: 30 }], [1.2, { shR: [80, 8], elR: 130, headNod: -6 }], [1.9, { shR: [60, 8], elR: 100, headNod: 0 }],
    [T_SLAM - 3.0, { face: 'neutral' }], [T_SLAM + 0.2 - 3.0, { face: 'shock', spine: -8, headTurn: 5 }], [T_FOLD1 - 3.0, { face: 'scream', shL: [120, 30], elL: 20 }]])],
};

// ---------- the stillness: one gold star rolls across the wet cobbles from the flattened stall ----------
const still: Shot = {
  id: 'star', t0: T_FOLD1 + 0.35, t1: T_BOOTH,
  cam: [[0, cam([-0.2, 0.35, 0.6], [-0.9, 0.1, -1.0], 48)], [T_BOOTH - T_FOLD1 - 0.35, cam([-0.25, 0.33, 0.5], [-0.9, 0.1, -1.0], 48), 'lin']],
  set: (c) => {
    const u = prog(c.ts, 0, 0.9, 'out');
    return (
      <Market rainU={c.t + 2} hatch={0} fold={1} lightsOff={0.7}>
        <group position={[lerp(-0.3, -1.1, u), 0.1, -0.85]} rotation={[0, PI / 2, -u * 6]}><Star /></group>
      </Market>
    );
  },
  cast: [],
};

// ---------- the Booth, 3 s: "That's not the script." / "Oh s***. His pin!" ----------
const producer = (keys: Actor['keys']): Actor => ({ who: 'producer', seed: 1.7, keys, heldL: () => <Clipboard /> });
const prodBase = { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8] as [number, number], elL: 75, twL: 30, handL: 'fist' as const, shR: [10, 10] as [number, number], elR: 20 };
const narrator: Actor = {
  who: 'narrator', seed: 0.9,
  keys: [
    [0, { x: 0, y: 0.04, z: 0.02, ry: PI, sit: true, hipL: [90, 8], knL: 88, hipR: [90, 8], knR: 88, spine: 8, shL: [50, 10], elL: 60, shR: [50, 10], elR: 60, face: 'neutral' }],
    [0.15, { spine: -14, shL: [150, 40], elL: 25, shR: [150, 40], elR: 25, headTilt: -8 }, 'out'],
  ],
};
const T_B2 = L(3).start - 0.15;
const booth1: Shot = {
  id: 'booth-narr', t0: T_BOOTH, t1: T_B2,
  cam: [[0, cam([0.75, 1.75, 2.2], [0.2, 1.0, -0.5], 48)], [T_B2 - T_BOOTH, cam([0.65, 1.7, 2.0], [0.2, 1.0, -0.5], 48), 'lin']],
  shake: [[0.15, 0.3]],
  set: () => <Booth />,
  cast: [narrator, producer([[0, { ...prodBase, face: 'disbelief', spine: 6 }], [0.5, { face: 'worried', spine: 12 }]])],
};
const booth2: Shot = {
  id: 'booth-prod', t0: T_B2, t1: T_SWITCH,
  cam: [[0, cam([0.05, 1.5, 2.1], [0.75, 1.25, -0.2], 42)], [T_SWITCH - T_B2, cam([0.15, 1.5, 1.85], [0.75, 1.28, -0.2], 42), 'lin']],
  shake: [[0.1, 0.4]],
  set: () => <Booth />,
  cast: [producer([
    [0, { ...prodBase, face: 'shock', spine: 4 }],
    [0.15, { face: 'scream', shrug: 0.5, shR: [70, 10], elR: 40 }],
    [0.6, { shR: [108, 20], elR: 6, handR: 'point', face: 'scream', headTurn: -10 }, 'out'],
  ])],
};

// ---------- the drop: the pin glows under the cardboard; the white crack; Alfie shoves it off ----------
const T_UP = T_MATE - T_SWITCH;
const alfOut: Actor = {
  who: 'lead', seed: 0.3, pin: (ts) => 0.5 + 0.5 * Math.abs(Math.sin(ts * 7)),
  keys: [
    [0, { x: -0.25, y: -0.45, z: AZ + 0.1, ry: 0.6, sit: true, hipL: [88, 10], knL: 20, hipR: [84, 6], knR: 30, spine: -10, face: 'disbelief', shL: [150, 30], elL: 20, shR: [150, 30], elR: 20, headNod: -10 }],
    [0.35, { spine: 6, shL: [170, 20], shR: [170, 20], face: 'angry' }, 'out'],
    [Math.max(0.6, T_UP), { spine: 2, shL: [20, 20], elL: 40, shR: [30, 20], elR: 40, face: 'disbelief', headTurn: -20 }],
  ],
};
const drop: Shot = {
  id: 'drop', t0: T_SWITCH, t1: T_MATE,
  cam: [[0, cam([-1.1, 1.0, 1.4], [-0.1, 0.55, -0.95], 46)], [T_MATE - T_SWITCH, cam([-1.0, 1.0, 1.25], [-0.1, 0.6, -0.95], 46), 'lin']],
  crack: 0.05,
  sw: (ts) => (ts < 0.05 ? 0 : 1),
  set: (c) => <Market sw={c.sw} card rainU={c.t + 2}><FlatCard lift={prog(c.ts, 0.25, 0.65, 'out')} /></Market>,
  cast: [alfOut],
};

// ---------- "Hundred and fifty quid! It's empty!": Mate shakes the big present; the lid pops, nothing inside ----------
const MX = -0.7, MZ = -0.3;
const mateBox: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [0, { x: MX, z: MZ, ry: 0.35, face: 'worried', shL: [62, 14], elL: 40, shR: [62, 14], elR: 40, spine: 4, headNod: 6 }],
    ...Array.from({ length: 6 }).map((_, i) => [0.15 + i * 0.16, { shL: [i % 2 ? 70 : 56, 14], shR: [i % 2 ? 56 : 70, 14], face: i < 3 ? 'angry' : 'shock', spine: i % 2 ? 6 : 2 }] as Actor['keys'][number]),
    [1.4, { shL: [55, 20], shR: [55, 20], elL: 50, elR: 50, face: 'shock', headNod: 18 }],
    [2.4, { face: 'angry', headNod: -4, headTurn: 15 }],
  ],
};
const boxAt = (ts: number) => {
  const sh = ts < 1.12 ? 0.25 * Math.sin(ts * 38) : 0;
  return <group position={[MX + 0.18, 0.86 + 0.03 * Math.sin(ts * 30) * (ts < 1.12 ? 1 : 0), MZ + 0.42]} rotation={[0.2, 0.35, sh]}><GiftBox s={0.62} lid={prog(ts, 1.15, 1.45, 'back')} /></group>;
};
const T_SPIN = T_ALF;
const mate1: Shot = {
  id: 'mate-box', t0: T_MATE, t1: T_SPIN,
  cam: [[0, cam([-0.15, 1.6, 2.2], [-0.6, 1.1, -0.3], 46)], [T_SPIN - T_MATE, cam([-0.15, 1.6, 2.05], [-0.6, 1.1, -0.3], 46), 'lin']],
  shake: [[1.15, 0.5]],
  sw: 1,
  set: (c) => <Market sw={1} card rainU={c.t + 2}><FlatCard lift={1} />{boxAt(c.ts)}</Market>,
  cast: [mateBox],
};

// ---------- "Where's the seller?": Alfie spins round in the cardboard market ----------
const alfSpin: Actor = {
  who: 'lead', seed: 0.3, pin: (ts) => 0.5 + 0.3 * Math.sin(ts * 6),
  keys: [
    [0, { x: 0.15, z: -0.6, ry: 0.4, face: 'disbelief', shL: [30, 20], elL: 40, shR: [30, 20], elR: 40 }],
    [0.45, { ry: -0.9, face: 'angry', headTurn: 20, shL: [60, 40], shR: [60, 40] }, 'out'],
    [1.0, { ry: -0.5, headTurn: -15, face: 'worried' }],
  ],
};
const spin: Shot = {
  id: 'spin', t0: T_SPIN, t1: T_SELL,
  cam: [[0, cam([-0.75, 1.65, 1.75], [0.1, 1.25, -0.7], 46)], [T_SELL - T_SPIN, cam([-0.7, 1.65, 1.6], [0.1, 1.25, -0.7], 46), 'lin']],
  sw: 1,
  set: (c) => <Market sw={1} card rainU={c.t + 2}><FlatCard lift={1} /></Market>,
  cast: [alfSpin],
};

// ---------- "Five stars! Pay now, today only!": the Seller pops up behind a cardboard front, then ducks; it falls flat ----------
const SZ = -2.05, CX = -0.45, CS = 0.68; // the cardboard front is short, so the Seller shows from the chest up
const seller: Actor = {
  who: 'seller', look: SELLER, seed: 4.1,
  keys: [
    [0, { x: CX, y: -1.4, z: SZ - 0.35, ry: 0.15, face: 'happy', shL: [40, 30], elL: 30, shR: [40, 30], elR: 30 }],
    [0.3, { y: 0, shL: [120, 50], elL: 20, shR: [120, 50], elR: 20, face: 'laugh', handL: 'open', handR: 'open' }, 'back'],
    [0.9, { shR: [100, 20], elR: 10, handR: 'point', shL: [60, 30], face: 'happy', headTilt: 8 }],
    [T_GONE - T_SELL - 0.2, { y: 0, face: 'smug' }],
    [T_GONE - T_SELL + 0.15, { y: -1.6 }, 'in'],
  ],
};
const sell: Shot = {
  id: 'seller', t0: T_SELL, t1: T_GONE + 0.55,
  cam: [[0, cam([CX + 0.3, 1.9, 1.3], [CX, 1.45, SZ], 42)], [T_GONE + 0.55 - T_SELL, cam([CX + 0.25, 1.85, 1.1], [CX, 1.4, SZ], 42), 'lin']],
  shake: [[T_GONE - T_SELL + 0.3, 0.6]],
  sw: 1,
  set: (c) => (
    <Market sw={1} card rainU={c.t + 2}>
      <CardFront p={[CX, 0, SZ]} s={CS} label="5★ DEALS" colour="#C8102E" fall={prog(c.t, T_GONE + 0.05, T_GONE + 0.4, 'in')} />
    </Market>
  ),
  cast: [seller],
};

// ---------- "Where'd he go?": Alfie and Mate staring at the flat cardboard ----------
const alfStare: Actor = {
  who: 'lead', seed: 0.3, pin: (ts) => 0.5 + 0.3 * Math.sin(ts * 6),
  keys: [[0, { x: 0.1, z: -0.6, ry: -0.3, face: 'disbelief', shL: [40, 40], elL: 60, shR: [40, 40], elR: 60, handL: 'open', handR: 'open', shrug: 0.6 }],
    [0.6, { headTilt: 10, face: 'worried' }]],
};
const mateStare: Actor = {
  who: 'mate', seed: 2.2,
  keys: [[0, { x: -0.7, z: -0.45, ry: 0.3, face: 'angry', shL: [20, 15], elL: 30, shR: [20, 15], elR: 30 }]],
  heldL: () => null,
};
const gone: Shot = {
  id: 'gone', t0: T_GONE + 0.55, t1: TEST_END,
  cam: [[0, cam([-0.3, 1.55, 2.2], [-0.3, 1.0, -1.2], 48)], [TEST_END - T_GONE - 0.55, cam([-0.3, 1.52, 2.05], [-0.3, 1.0, -1.2], 48), 'lin']],
  sw: 1,
  set: (c) => (
    <Market sw={1} card rainU={c.t + 2}>
      <FlatCard lift={1} />
      <CardFront p={[CX, 0, SZ]} s={CS} label="5★ DEALS" colour="#C8102E" fall={1} />
    </Market>
  ),
  cast: [alfStare, mateStare],
};

// EP24 QA: a small move inside a shot reads as a held still. Every two-key move starts 2.6x further back along the same
// path and ends on the set framing.
const BOOST = 2.6;
const boost = (sh: Shot): Shot => {
  if (sh.cam.length !== 2) return sh;
  const [[t0, c0, e0], [t1, c1, e1]] = sh.cam;
  const B = (a: number[], b: number[]) => b.map((x, i) => x - (x - a[i]) * BOOST) as [number, number, number];
  return { ...sh, cam: [[t0, { p: B(c0.p, c1.p), t: B(c0.t, c1.t), fov: c1.fov - (c1.fov - c0.fov) * BOOST }, e0], [t1, c1, e1 ?? 'lin']] };
};
export const ep25 = makeEpisode3({
  id: 'ep25',
  shots: [flingClose, wide, still, booth1, booth2, drop, mate1, spin, sell, gone, ...ACT2].map(boost),
  words: words as any,
  total: TOTAL,
  title: TITLE,
  blackAt: BLACK_AT,
  hook: { node: <><span style={{ color: '#FFD43B' }}>£200</span> bargain telly?</>, until: 3.0 },
});
export { Note };

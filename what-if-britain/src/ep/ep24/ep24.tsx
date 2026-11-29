// EP24 Out of Gas (What the World Wants, 1 of 10). This file holds the cold open (0:00-0:20, the test render).
// Timings follow src/episodes/ep24/lines.json (tools/cast_voice.py): narrator cut at 6.87, Mate 7.87, the Booth
// 9.2-15.1, Alfie 16.0, Mate 18.2-19.3.
import React from 'react';
import words from '../../episodes/ep24/words.json';
import { makeEpisode3, cam, Shot, Actor, prog, lerp } from '../kit3';
import { ACT2, TITLE, BLACK_AT, TOTAL } from './act2';
import { Hallway, Booth, Clipboard, Mug, FallingNote, RollingPin, NoteRoll, DuvetWrap, FrozenMug, CUP, HOOKS } from './sets';

const PI = Math.PI;
const T_SPIT = 6.8;   // the meter fires the roll back out, cutting the narrator off mid-word
const T_HIT = 6.9;    // it smacks Alfie in the face; he topples back into the coats
const TEST_END = 20.0;
// an actor keyed in episode time, played inside a shot that starts at t0
const from = (a: Actor, t0: number): Actor => ({
  ...a, keys: a.keys.map(([t, p, e]) => [t - t0, p, e] as Actor['keys'][number]),
  heldL: a.heldL && ((ts) => a.heldL!(ts + t0)), heldR: a.heldR && ((ts) => a.heldR!(ts + t0)), pin: a.pin && ((ts) => a.pin!(ts + t0)),
});

// Alfie stands at the cupboard facing +x (ry = PI/2); his right hand (with the rolling pin) is on the camera side.
const AX = 0.36, AZ = CUP.z;
const ram = (t0: number, n: number, period = 0.42): Actor['keys'] => {
  const k: Actor['keys'] = [];
  for (let i = 0; i < n; i++) {
    const t = t0 + i * period;
    k.push([t, { shR: [82, 4], elR: 48, spine: 10, headNod: 6, face: i % 2 ? 'angry' : 'smug' }]);
    k.push([t + period * 0.45, { shR: [88, 2], elR: 6, spine: 18, headNod: 12 }, 'out']);
  }
  return k;
};
const alfRam: Actor = {
  who: 'lead', seed: 0.3,
  keys: [
    [0, { x: AX, z: AZ, ry: PI / 2, spine: 14, crouch: 0.12, shL: [40, 18], elL: 70, handL: 'open', shR: [84, 4], elR: 30, handR: 'fist', face: 'smug', headNod: 8 }],
    ...ram(0.1, 15),
    [T_SPIT - 0.05, { shR: [86, 4], elR: 20, spine: 16, face: 'smug' }],
    [T_HIT, { face: 'shock', spine: 4, headNod: -10 }],
    [T_HIT + 0.32, { fz: 0.7, face: 'scream', spine: -6, shL: [140, 45], elL: 20, shR: [140, 45], elR: 20, hipL: [25, 6], knL: 20, hipR: [-5, 6], knR: 5, headNod: -14 }, 'out'],
    [T_HIT + 0.55, { fz: 0.64, face: 'shock' }, 'io'],
    [T_HIT + 1.4, { fz: 0.66, face: 'disbelief', shL: [120, 40], shR: [120, 40] }],
  ],
  heldR: () => null,
};
const mateWatch = (keys: Actor['keys']): Actor => ({
  who: 'mate', seed: 2.2,
  keys: [[0, { x: -0.38, z: -1.5, ry: 0.95, face: 'neutral', shR: [60, 8], elR: 100, handR: 'fist', shL: [5, 10], elL: 15, headTurn: 30 }], ...keys],
  heldR: () => <group position={[0, -0.08, 0.06]}><Mug /></group>,
});

const pinX = (t: number) => { const ph = (Math.max(0, t - 0.1) % 0.42) / 0.42; return 0.66 + 0.1 * (ph < 0.45 ? Math.sin(Math.PI / 2 * ph / 0.45) : Math.cos(Math.PI / 2 * (ph - 0.45) / 0.55)); };
const RamPin: React.FC<{ t: number }> = ({ t }) => (t < T_HIT ? <group position={[pinX(t), CUP.y - 0.05, AZ]} rotation={[0, 0, 0]}><RollingPin /></group> : null);

// ---------- 0:00 bait: close on Alfie ramming the roll into the meter, already moving on frame 1 ----------
const cram: Shot = {
  id: 'cram', t0: 0, t1: 3.3,
  cam: [[0, cam([0.22, 1.5, 1.35], [0.58, 1.28, -0.95], 46)], [3.3, cam([0.26, 1.5, 1.1], [0.58, 1.3, -0.95], 46), 'lin']],
  set: (c) => <Hallway rollOut={0.8 - 0.5 * prog(c.ts, 0, 3.3, 'lin')} meter="£0.00"><RamPin t={c.t} /></Hallway>,
  cast: [alfRam, mateWatch([[1.2, { headTurn: 25 }]])],
};

// ---------- 0:03.3 wide: Mate sipping tea; the meter spits the roll back; Alfie into the coats ----------
const rollAt = (ts: number): [number, number, number] | null => {
  if (ts < T_SPIT) return null;
  const u = prog(ts, T_SPIT, T_HIT, 'lin'), v = prog(ts, T_HIT, T_HIT + 0.6, 'out');
  if (ts < T_HIT) return [lerp(CUP.x - 0.2, AX + 0.18, u), lerp(CUP.y - 0.05, 1.62, u), AZ];
  return [lerp(AX + 0.18, AX + 0.45, v), lerp(1.62, 0.05, v * v), AZ + 0.25 * v];
};
const wide: Shot = {
  id: 'wide', t0: 3.3, t1: 7.85,
  cam: [
    [0, cam([0.25, 1.5, 2.15], [0.1, 1.0, -0.95], 54)],
    [T_HIT - 3.3, cam([0.22, 1.5, 2.0], [0.08, 1.0, -0.95], 54), 'lin'],
    [7.85 - 3.3, cam([0.2, 1.5, 1.98], [0.0, 0.98, -0.95], 54)],
  ],
  shake: [[T_SPIT - 3.3, 0.5], [T_HIT + 0.32 - 3.3, 0.6]],
  set: (c) => {
    const t = c.t;
    const land = t - (T_HIT + 0.32);
    const sway = land < 0 ? 0 : 0.5 * Math.exp(-land * 3) * Math.sin(land * 14);
    const r = rollAt(t);
    return (
      <Hallway rollOut={t < T_SPIT ? 0.3 : -1} meter="£0.00" coatSway={sway} coatBunch={prog(t, T_HIT + 0.25, T_HIT + 0.45)} shake={t > T_SPIT && t < T_SPIT + 0.3 ? 1 : 0}>
        <RamPin t={t} />
        {r ? <group position={r} rotation={[0, 0, t * 18]}><NoteRoll /></group> : null}
        {t > T_HIT ? [0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
          <FallingNote key={i} from={[AX + 0.15, 1.65, AZ]} to={[-0.6 + 0.2 * i, 0.02, -1.6 + 0.3 * ((i * 3) % 6)]}
            u={prog(t, T_HIT + 0.03 * i, T_HIT + 2.2 + 0.15 * i, 'lin')} spin={0.5 + 0.12 * i} />
        )) : null}
        {t > T_HIT + 0.05 ? <group position={[AX - 0.05, 0.03, AZ + 0.45]} rotation={[PI / 2, 0, 0.6]}><RollingPin /></group> : null}
      </Hallway>
    );
  },
  cast: [from(alfRam, 3.3), mateWatch([[0.4, { headTurn: 25 }], [1.5, { shR: [80, 8], elR: 130, headNod: -6 }], [2.2, { shR: [60, 8], elR: 100, headNod: 0 }],
    [T_HIT - 3.3, { face: 'neutral' }], [T_HIT + 0.25 - 3.3, { face: 'shock', headTurn: 10, spine: -6 }]])],
};

// ---------- 0:07.85 Mate peers into the empty cupboard: "...It's full." ----------
const matePeer: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [0, { x: -0.35, z: -0.92, ry: PI / 2, face: 'thinking', spine: 18, shR: [55, 8], elR: 100, handR: 'fist', shL: [70, 10], elL: 40, headTurn: -10, headNod: 8 }],
    [0.4, { spine: 26, headNod: 14 }],
    [1.1, { face: 'disbelief', headTurn: -25 }],
  ],
  heldR: () => <group position={[0, -0.08, 0.06]}><Mug /></group>,
};
const peer: Shot = {
  id: 'peer', t0: 7.85, t1: 9.15,
  cam: [[0, cam([0.9, 1.35, -0.8], [-0.2, 1.35, -0.95], 64)], [1.3, cam([0.88, 1.35, -0.86], [-0.2, 1.38, -0.95], 60), 'lin']],
  set: () => <Hallway rollOut={-1} meter="£0.00" coatBunch={1} />,
  cast: [matePeer],
};

// ---------- 0:09.15 the Booth: "Did the meter just spit?" / "Who gave him a rolling pin?" / "Oh b*****... His pin's going." ----------
const producer = (keys: Actor['keys']): Actor => ({ who: 'producer', seed: 1.7, keys, heldL: () => <Clipboard /> });
const prodBase = { x: 0.85, y: 0, z: -0.15, ry: -0.75, shL: [16, -8] as [number, number], elL: 75, twL: 30, handL: 'fist' as const, shR: [10, 10] as [number, number], elR: 20 };
const narrator: Actor = {
  who: 'narrator', seed: 0.9,
  keys: [
    [0, { x: 0, y: 0.04, z: 0.02, ry: PI, sit: true, hipL: [90, 8], knL: 88, hipR: [90, 8], knR: 88, spine: 8, shL: [50, 10], elL: 60, shR: [50, 10], elR: 60, face: 'neutral' }],
  ],
};
const narrUp: Actor = {
  ...narrator,
  keys: [
    narrator.keys[0],
    [0.15, { spine: -14, shL: [150, 40], elL: 25, shR: [150, 40], elR: 25, headTilt: -8 }, 'out'],
    [1.4, { spine: -10, shL: [140, 40], shR: [140, 40], headTilt: 6 }],
  ],
};
const booth1: Shot = {
  id: 'booth-prod1', t0: 9.15, t1: 10.95,
  cam: [[0, cam([-0.35, 1.5, 2.4], [0.6, 1.2, -0.25], 44)], [1.8, cam([-0.25, 1.5, 2.2], [0.6, 1.22, -0.25], 44), 'lin']],
  set: () => <Booth />,
  cast: [producer([[0, { ...prodBase, face: 'disbelief', spine: 4 }], [0.35, { spine: 14, face: 'disbelief', headTilt: -10, headNod: 6 }], [1.8, { spine: 16 }]]), narrator],
};
const booth2: Shot = {
  id: 'booth-narr', t0: 10.95, t1: 12.8,
  cam: [[0, cam([0.75, 1.75, 2.2], [0.2, 1.0, -0.5], 48)], [1.85, cam([0.65, 1.7, 2.0], [0.2, 1.0, -0.5], 48), 'lin']],
  shake: [[0.2, 0.4]],
  set: () => <Booth />,
  cast: [narrUp, producer([[0, { ...prodBase, face: 'worried', spine: 12 }]])],
};
const booth3: Shot = {
  id: 'booth-prod2', t0: 12.8, t1: 15.2,
  cam: [[0, cam([0.05, 1.5, 2.1], [0.75, 1.25, -0.2], 42)], [2.4, cam([0.15, 1.5, 1.85], [0.75, 1.28, -0.2], 42), 'lin']],
  shake: [[0.15, 0.4]],
  set: () => <Booth />,
  cast: [producer([
    [0, { ...prodBase, face: 'shock', spine: 4 }],
    [0.15, { face: 'scream', shrug: 0.5 }],
    [1.0, { face: 'shock', shrug: 0.2 }],
    [1.25, { shR: [108, 20], elR: 6, handR: 'point', face: 'scream', headTurn: -10 }, 'out'],
  ]), narrUp],
};

// ---------- 0:15.2 the pin fires in the coats: glow, the white crack, the switch ----------
const alfInCoats: Actor = {
  who: 'lead', seed: 0.3, pin: (ts) => 0.4 + 0.6 * Math.abs(Math.sin(ts * 6)),
  keys: [[0, { x: AX, z: AZ, ry: PI / 2, fz: 0.66, face: 'disbelief', spine: -6, shL: [120, 40], elL: 20, shR: [120, 40], elR: 20, hipL: [25, 6], knL: 20, hipR: [-5, 6], knR: 5, headNod: -14 }]],
};
const glow: Shot = {
  id: 'pin-glow', t0: 15.2, t1: 16.0,
  cam: [[0, cam([0.4, 1.35, 1.5], [-0.25, 1.05, -0.95], 48)], [0.8, cam([0.36, 1.35, 1.35], [-0.25, 1.05, -0.95], 48), 'lin']],
  crack: 0.3,
  sw: (ts) => (ts < 0.3 ? 0 : 1),
  set: (c) => <Hallway sw={c.sw} rollOut={-1} meter={c.sw > 0.5 ? '----' : '£0.00'} coatBunch={1} frost={c.sw ? 0.9 : 0.25} ice={c.sw ? 0.6 : 0} snowU={c.sw ? c.ts - 0.3 + 3 : undefined} />,
  cast: [alfInCoats],
};

// ---------- 0:16.0 switched: snowing indoors; Alfie slumped in the fallen coats, pin glowing ----------
const alfSitUp: Actor = {
  who: 'lead', seed: 0.3, pin: (ts) => 0.55 + 0.45 * Math.sin(ts * 7),
  keys: [
    [0, { x: -0.55, y: -0.47, z: -0.7, ry: 0.75, sit: true, hipL: [88, 10], knL: 12, hipR: [84, 6], knR: 25, spine: -12, face: 'disbelief', shL: [20, 40], elL: 30, shR: [20, 40], elR: 30, headNod: -18, headTurn: 10 }],
    [0.4, { spine: 4, headNod: -24, face: 'worried', shR: [70, 20], elR: 40, handR: 'open' }],
    [1.0, { headTurn: -15, face: 'disbelief' }],
    [1.9, { headNod: -20 }],
  ],
};
const coatPile = (
  <group>
    {[['#2F4A3A', -0.75, -1.0, 0.4], ['#7A2E2E', -0.42, -0.95, 1.4], ['#C9A15A', -0.8, -0.45, 2.3]].map(([c, x, z, r], i) => (
      <mesh key={i} position={[x as number, 0.08, z as number]} rotation={[0, r as number, 0]} scale={[0.32, 0.09, 0.22]}><sphereGeometry args={[1, 16, 12]} /><meshStandardMaterial color={c as string} roughness={0.95} /></mesh>
    ))}
  </group>
);
const snowing: Shot = {
  id: 'snowing', t0: 16.0, t1: 17.95,
  cam: [[0, cam([0.5, 1.2, 1.55], [-0.45, 0.62, -0.75], 46)], [1.95, cam([0.45, 1.18, 1.35], [-0.45, 0.62, -0.75], 46), 'lin']],
  sw: 1,
  set: (c) => <Hallway sw={1} rollOut={-1} meter="----" coatBunch={1} frost={0.95} ice={0.8 + 0.2 * prog(c.ts, 0, 1.95)} snowU={c.t - 15.5 + 3}>{coatPile}</Hallway>,
  cast: [alfSitUp],
};

// ---------- 0:17.95 Mate in a duvet, holding his tea upside down: it's frozen solid. "Where's the gas gone?" ----------
const MX = 0.25, MZ = -0.35;
const mateDuvet: Actor = {
  who: 'mate', seed: 2.2,
  keys: [
    [0, { x: MX, z: MZ, ry: -0.35, face: 'worried', shR: [20, 10], elR: 60, handR: 'fist', shL: [30, 10], elL: 90, shrug: 0.7, headNod: 4 }],
    [0.25, { shR: [25, 10], elR: 60, face: 'disbelief' }],
    [0.9, { shrug: 0.9, headTilt: 8, face: 'worried' }],
    [1.6, { headTurn: 12 }],
  ],
  mute: false,
};
const duvet: Shot = {
  id: 'duvet', t0: 17.95, t1: TEST_END,
  cam: [[0, cam([-0.2, 1.45, 2.15], [0.2, 1.05, -0.35], 46)], [2.05, cam([-0.15, 1.45, 1.95], [0.2, 1.08, -0.35], 46), 'lin']],
  shake: [[0.0, 0.3]],
  sw: 1,
  set: (c) => (
    <Hallway sw={1} rollOut={-1} meter="----" coatBunch={1} frost={0.95} ice={1} snowU={c.t - 15.5 + 3}>
      <DuvetWrap p={[MX, 0, MZ]} />
      <group position={[MX - 0.02, 1.32 + 0.03 * Math.sin(c.ts * 9), MZ + 0.45]}>
        <mesh position={[0.075, 0.0, 0]} scale={[0.05, 0.045, 0.05]}><sphereGeometry args={[1, 14, 10]} /><meshStandardMaterial color="#8D5A3B" roughness={0.7} /></mesh>
        <group position={[0, -0.05, 0]} rotation={[-2.3 * prog(c.ts, 0.15, 0.4, 'out'), 0, 0.1]} scale={1.6}><FrozenMug /></group>
      </group>
      {coatPile}
    </Hallway>
  ),
  cast: [mateDuvet],
};

// QA (29 Nov): the slow move inside each shot was too small (44 % of frames read as held still). Every two-key camera
// move starts 2.6x further back along the same path and ends on the approved framing, so each shot keeps drifting.
const BOOST = 2.6;
const boost = (sh: Shot): Shot => {
  if (sh.cam.length !== 2) return sh;
  const [[t0, c0, e0], [t1, c1, e1]] = sh.cam;
  // start further back along the same path and end on the approved framing (never closer than it)
  const L = (a: number[], b: number[]) => b.map((x, i) => x - (x - a[i]) * BOOST) as [number, number, number];
  return { ...sh, cam: [[t0, { p: L(c0.p, c1.p), t: L(c0.t, c1.t), fov: c1.fov - (c1.fov - c0.fov) * BOOST }, e0], [t1, c1, e1 ?? 'lin']] };
};
export const ep24 = makeEpisode3({
  id: 'ep24',
  shots: [cram, wide, peer, booth1, booth2, booth3, glow, snowing, duvet, ...ACT2].map(boost),
  words: words as any,
  total: TOTAL,
  title: TITLE,
  blackAt: BLACK_AT,
  hook: { node: <>Winter's <span style={{ color: '#FFD43B' }}>gas money</span>?</>, until: 3.0 },
});
export const HOOKS_INFO = HOOKS;

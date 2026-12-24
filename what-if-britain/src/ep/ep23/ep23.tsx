// What If Britain EP23 "Rent vs Pay" (v1, 24 Dec 2026). Narrator-led; 3D charts built on Alfie's street.
// Facts (src/episodes/ep23/facts.md): ONS PIPR UK average rent £1,415 (Nov 2026, +3.6%); ONS AWE regular pay KAI7 (GB)
// Oct-on-Oct growth 2017-21 avg 3.3% vs rent 1.6%; 2023 rent 8.4% vs pay 6.2%, 2024 8.6% vs 6.1%; today 3.6% vs 3.4%.
// Time travel (rules 2b): rewind at "2016" and "2023", B&W past, FF back at "today".
import React from 'react';
import * as THREE from 'three';
import '@fontsource/inter/700.css';
import '@fontsource/inter/900.css';
import { continueRender, delayRender } from 'remotion';
import words from '../../episodes/ep23/words.json';
import lines from '../../episodes/ep23/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp, clamp, Ctx } from './kit23';
import { Street } from '../../worlds/outdoor';
import { textTexture } from '../../kit/text';
import { CAST } from '../../cast/cast';
import { Look } from '../../cast/Person';
import { Teacup, SavingsJar } from '../ep21/sets2';
import { Envelope, FallingNote } from '../ep21/sets';

const PI = Math.PI;
// canvas labels use Inter 700/900: hold the render until those faces are in, or the textures fall back to serif
if (typeof document !== 'undefined') {
  const h = delayRender('ep23 fonts');
  Promise.all(['700 40px Inter', '900 40px Inter', '800 40px Inter'].map((f) => document.fonts.load(f))).then(() => continueRender(h));
}
type Wd = { text: string; start: number; end: number; speaker: string; line: number };
const W = (words as unknown as Wd[]).map((w) => ({ ...w, speaker: w.speaker === 'michael' ? 'narrator' : w.speaker }));
const LN = lines as unknown as { i: number; start: number; end: number }[];
const S = (n: number) => LN[n - 1].start, E = (n: number) => LN[n - 1].end;
const at = (line: number, txt: string) => {
  const w = W.find((x) => x.line === line && x.text.replace(/\*/g, '').replace(/[.,?!]+$/, '').toLowerCase().startsWith(txt.toLowerCase()));
  if (!w) throw new Error(`no word ${txt} in line ${line}`);
  return w.start;
};
const NL = LN.length;
const TOTAL = E(NL) + 0.15;
const RED = '#C8102E', GREEN = '#2F8F4F', CREAM = '#F4EAD5', GOLD = '#FFD400', NAVY = '#12264D';

// ---------- the time-travel beats ----------
const T_2016 = at(4, '2016'), T_2023 = at(7, '2023'), T_TODAY = at(10, 'today');
const PAST: [number, number, 'rewind'][] = [[T_2016, T_2023, 'rewind'], [T_2023, T_TODAY, 'rewind']];

// ---------- guests and era looks ----------
const LANDLORD: Look = { name: 'Landlord', skin: '#EAC3A4', skinShade: '#D5AC8C', hair: '#5A4632', hairStyle: 'crop', eyes: '#3A4A5A',
  jacket: '#3A2E4A', jacketTrim: '#2A2036', top: '#E9E2D2', legs: '#2A2A30', shoes: '#1A1A1A', sole: '#111', height: 1.82, build: 1.12, collar: 'suit', belly: 0.8, chin: 0.5 };
const ALF16: Look = { ...CAST.lead, acc: ['flatcap', 'moustache'], glasses: true, glassesSize: 1.5 };
const ALF23: Look = { ...CAST.lead, acc: ['bucket', 'curtains'] };
const LORD16: Look = { ...LANDLORD, acc: ['sideburns', 'moustache'] };
const NAN_LOOK = CAST.nan;

// ---------- props ----------
const tag = (key: string, big: string, small: string, bg: string, w = 512) => textTexture(key, { w, h: 256, bg, lines: [{ text: big, x: w / 2, y: 112, size: 132, color: '#FFFFFF', weight: 900 }, { text: small, x: w / 2, y: 214, size: 48, color: CREAM, weight: 800 }] });
const Label: React.FC<{ p: [number, number, number]; w: number; tex: THREE.Texture | null; rot?: number }> = ({ p, w, tex, rot = 0 }) => tex ? (
  <mesh position={p} rotation={[0, rot, 0]}><planeGeometry args={[w, w / 2]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>) : null;
const Letter: React.FC<{ word: string; c: string }> = ({ word, c }) => {
  const tx = textTexture(`ltr${word}`, { w: 512, h: 340, bg: '#F6F1E4', lines: [{ text: word, x: 256, y: 150, size: Math.min(120, Math.floor(820 / word.length)), color: c, weight: 900 }, { text: 'LETTER', x: 256, y: 270, size: 44, color: '#666', weight: 800 }] });
  return <group><mesh><boxGeometry args={[0.34, 0.23, 0.004]} /><meshStandardMaterial color="#F6F1E4" /></mesh>
    <mesh position={[0, 0, 0.003]}><planeGeometry args={[0.33, 0.22]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh>
    <mesh position={[0, 0, -0.003]} rotation={[0, PI, 0]}><planeGeometry args={[0.33, 0.22]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh></group>;
};
const Coin: React.FC<{ s?: number }> = ({ s = 1 }) => <mesh rotation={[PI / 2, 0, 0]} scale={s}><cylinderGeometry args={[0.05, 0.05, 0.012, 24]} /><meshStandardMaterial color="#E7C65A" metalness={0.6} roughness={0.3} /></mesh>;
const Payslip: React.FC<{ txt?: string }> = ({ txt = 'PAY RISE' }) => {
  const tx = textTexture(`pslip${txt}`, { w: 512, h: 320, bg: '#EEF6EE', lines: [{ text: 'PAYSLIP', x: 256, y: 70, size: 54, color: '#555', weight: 800 }, { text: txt, x: 256, y: 200, size: Math.min(92, Math.floor(880 / txt.length)), color: GREEN, weight: 900 }] });
  return <group rotation={[0.15, 0, 0]}>
    <mesh position={[0, 0, 0.001]}><planeGeometry args={[0.3, 0.19]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh>
    <mesh position={[0, 0, -0.001]} rotation={[0, PI, 0]}><planeGeometry args={[0.3, 0.19]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh></group>;
};
const Phone: React.FC = () => (
  <group rotation={[0.1, 0, 0]}>
    <mesh><boxGeometry args={[0.075, 0.15, 0.009]} /><meshStandardMaterial color="#15161A" roughness={0.3} /></mesh>
    <mesh position={[0, 0, 0.005]}><planeGeometry args={[0.066, 0.14]} /><meshStandardMaterial color="#9FD0FF" emissive="#6FA8E0" emissiveIntensity={0.7} /></mesh>
  </group>
);
const MoneyBag: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const tx = textTexture('bagL', { w: 128, h: 128, bg: '#B89A5A', lines: [{ text: '£', x: 64, y: 70, size: 100, color: '#3A2A10', weight: 900 }] });
  return <group scale={s}><mesh position={[0, 0.14, 0]} scale={[1, 1.05, 0.9]}><sphereGeometry args={[0.15, 20, 16]} /><meshStandardMaterial color="#B89A5A" roughness={0.9} /></mesh>
    <mesh position={[0, 0.3, 0]}><cylinderGeometry args={[0.04, 0.07, 0.07, 14]} /><meshStandardMaterial color="#9A7E44" /></mesh>
    <mesh position={[0, 0.15, 0.137]}><planeGeometry args={[0.13, 0.13]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh></group>;
};
/** The boiler on the wall by the door: grey box, smoke puffs when broken. */
const Boiler: React.FC<{ t: number; p: [number, number, number] }> = ({ t, p }) => {
  const tx = textTexture('boilerL', { w: 256, h: 128, bg: '#E8E8E4', lines: [{ text: 'BOILER', x: 128, y: 48, size: 40, color: '#333', weight: 900 }, { text: 'ERROR', x: 128, y: 98, size: 44, color: RED, weight: 900 }] });
  return <group position={p}>
    <mesh><boxGeometry args={[0.5, 0.7, 0.3]} /><meshStandardMaterial color="#E8E8E4" roughness={0.4} /></mesh>
    <mesh position={[0, 0.12, 0.151]}><planeGeometry args={[0.4, 0.2]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh>
    {Array.from({ length: 6 }).map((_, i) => { const u = ((t * 0.9 + i / 6) % 1); return <mesh key={i} position={[0.05 * Math.sin(i * 2 + t), 0.4 + u * 0.9, 0.05]} scale={0.6 + u * 1.6}>
      <sphereGeometry args={[0.07, 10, 8]} /><meshStandardMaterial color="#5A5A5A" transparent opacity={0.65 * (1 - u)} /></mesh>; })}
  </group>;
};

// ---------- the chart towers: one slice per year, slice height = that year's growth ----------
const PCT = 0.05; // metres per percentage point
type Slice = { y: string; pct: number };
const PAY_EARLY: Slice[] = [{ y: '2017', pct: 2.4 }, { y: '2018', pct: 3.4 }, { y: '2019', pct: 3.2 }, { y: '2020', pct: 3.5 }, { y: '2021', pct: 4.0 }];
const RENT_EARLY: Slice[] = [{ y: '2017', pct: 1.8 }, { y: '2018', pct: 1.0 }, { y: '2019', pct: 2.2 }, { y: '2020', pct: 1.5 }, { y: '2021', pct: 1.7 }];
const PAY_LATE: Slice[] = [{ y: '2022', pct: 6.6 }, { y: '2023', pct: 6.2 }, { y: '2024', pct: 6.1 }];
const RENT_LATE: Slice[] = [{ y: '2022', pct: 5.2 }, { y: '2023', pct: 8.4 }, { y: '2024', pct: 8.6 }];
const BASE = 0.55, TW = 0.78;
/** Draws slices[0..] landing one after another from t0 (gap apart); returns the group and the top height. */
const tower = (key: string, slices: Slice[], ts: number, t0: number, gap: number, c: string, cLite: string, start = 0, startTop = BASE) => {
  let top = startTop; const out: React.ReactNode[] = [];
  slices.forEach((sl, i) => {
    const ti = t0 + (i - start) * gap; const h = sl.pct * PCT;
    if (i < start) { out.push(<mesh key={i} position={[0, top + h / 2, 0]}><boxGeometry args={[TW, h - 0.008, TW]} /><meshStandardMaterial color={i % 2 ? c : cLite} roughness={0.5} /></mesh>); top += h; return; }
    if (ts < ti) return;
    const u = prog(ts, ti, ti + 0.18, 'in');
    out.push(<group key={i} position={[0, top + h / 2 + (1 - u) * 2.2, 0]}>
      <mesh castShadow><boxGeometry args={[TW, h - 0.008, TW]} /><meshStandardMaterial color={i % 2 ? c : cLite} roughness={0.5} /></mesh>
      {h > 0.12 ? <mesh position={[0, 0, TW / 2 + 0.002]}><planeGeometry args={[TW * 0.9, Math.min(h * 0.8, 0.3)]} /><meshBasicMaterial map={textTexture(`sl${key}${sl.y}`, { w: 256, h: 96, bg: i % 2 ? c : cLite, lines: [{ text: `${sl.y}  +${sl.pct}%`, x: 128, y: 50, size: 40, color: '#FFFFFF', weight: 900 }] })} toneMapped={false} /></mesh> : null}
    </group>);
    top += h * u;
  });
  return { node: <group key={key}>{out}</group>, top };
};
const Base: React.FC<{ c: string; word: string }> = ({ c, word }) => (
  <group>
    <mesh position={[0, BASE / 2, 0]} castShadow><boxGeometry args={[TW, BASE, TW]} /><meshStandardMaterial color={c} roughness={0.55} /></mesh>
    <mesh position={[0, BASE / 2, TW / 2 + 0.002]}><planeGeometry args={[TW * 0.92, BASE * 0.6]} /><meshBasicMaterial map={textTexture(`base${word}`, { w: 256, h: 128, bg: c, lines: [{ text: word, x: 128, y: 70, size: 72, color: '#FFFFFF', weight: 900 }] })} toneMapped={false} /></mesh>
  </group>
);
/** HTML chart tag that stays in colour above the B&W layer, pinned to a 3D point. */
const HTag: React.FC<{ c: Ctx; p: [number, number, number]; big: string; small: string; bg: string; at: number; scale?: number }> = ({ c, p, big, small, bg, at, scale = 1 }) => {
  if (c.t < at) return null; const [x, y] = c.proj(p); const k = prog(c.t, at, at + 0.2, 'back');
  return <div style={{ position: 'absolute', left: x - 170 * scale, top: y - 120 * scale, width: 340 * scale, transform: `scale(${k})`, background: bg, border: '5px solid #111', borderRadius: 22, padding: '10px 0',
    textAlign: 'center', fontFamily: 'Inter', color: '#fff', boxShadow: '0 10px 0 rgba(0,0,0,.35)' }}>
    <div style={{ fontSize: 76 * scale, fontWeight: 900, lineHeight: 1 }}>{big}</div><div style={{ fontSize: 34 * scale, fontWeight: 800, color: CREAM }}>{small}</div></div>;
};

// ---------- helpers ----------
// the right hand's rig is mirrored (scale x -1): un-mirror whatever it holds so text on it reads the right way round
const actor = (who: string, keys: Key3[], extra: Partial<Actor> = {}): Actor => {
  const a: Actor = { who, seed: 0.4, keys, ...extra };
  if (extra.heldR) { const h = extra.heldR; a.heldR = (ts) => { const n = h(ts); return n ? <group scale={[1, -1, 1]}>{n}</group> : null; }; }
  return a;
};
const ARMS = { shL: [8, 8] as [number, number], elL: 15, shR: [8, 8] as [number, number], elR: 15 };
const DOOR_X = 1.1; // house 3's front door
const streetCam = (p: [number, number, number], t: [number, number, number], fov = 44) => cam(p, t, fov);
const St: React.FC<{ c: Ctx }> = ({ c }) => <Street t={c.t} night={0.15} />;

// 1: the landlord at the door with the RENT UP letter; Alfie's tiny pay rise
const T_COVER = at(1, 'cover');
const shotA: Shot = {
  id: 'door', t0: 0, t1: S(2) - 0.05,
  cam: [[0, streetCam([1.2, 1.4, 5.8], [1.2, 1.2, 0.6], 40)], [S(2), streetCam([1.2, 1.4, 5.4], [1.2, 1.2, 0.6], 40), 'lin']],
  set: (c) => <group><St c={c} /></group>,
  cast: [
    actor('landlord', [[0, { x: DOOR_X + 0.55, z: 0.75, ry: -0.5, face: 'smug', ...ARMS, shR: [70, 15], elR: 40 }], [1.2, { shR: [80, 15], elR: 30 }], [T_COVER, { face: 'happy' }]],
      { look: LANDLORD, seed: 2.1, mute: true, heldR: () => <group position={[0, 0.02, 0.06]} rotation={[0, PI + 0.4, 0]} scale={1.5}><Letter word="RENT ↑" c={RED} /></group> }),
    actor('lead', [[0, { x: DOOR_X - 0.35, z: 0.5, ry: 0.35, face: 'worried', ...ARMS, shR: [55, 10], elR: 85 }], [T_COVER - 0.3, { face: 'sad', headNod: 14, shR: [60, 10], elR: 95 }]],
      { heldR: () => <group position={[0, 0.05, 0.08]} scale={1.7}><Payslip txt="+£ PAY RISE" /></group> }),
  ],
};
// 2: the average rent as a tower of £ notes rising out of the pavement
const T_RENT = at(2, '£1,415');
const shotB: Shot = {
  id: 'rentTower', t0: S(2) - 0.05, t1: S(3) - 0.05,
  cam: [[0, streetCam([0.1, 1.6, 6.6], [0.1, 1.6, 0.9], 44)], [S(3) - S(2), streetCam([0.1, 1.7, 6.3], [0.1, 1.7, 0.9], 44), 'lin']],
  set: (c) => { const u = prog(c.t, T_RENT - 0.8, T_RENT + 0.2, 'out'); const H = 2.6 * u;
    return <group><St c={c} />
      {H > 0.05 ? <group position={[0.0, 0, 0.9]}>
        {Array.from({ length: Math.ceil(H / 0.06) }).map((_, i) => <mesh key={i} position={[0, i * 0.06 + 0.03, 0]} rotation={[0, i * 0.37, 0]}><boxGeometry args={[0.9, 0.05, 0.45]} /><meshStandardMaterial color={i % 2 ? '#9C7CC4' : '#B391D6'} roughness={0.8} /></mesh>)}
        <Label p={[0, H + 0.36, 0.1]} w={1.0} tex={tag(`rent${Math.round(1415 * u)}`, `£${Math.round(1415 * u).toLocaleString('en-GB')}`, 'A MONTH · UK 2026', RED)} />
      </group> : null}
    </group>; },
  cast: [actor('lead', [[0, { x: 0.85, z: 1.2, ry: -0.3, face: 'worried', ...ARMS, headTurn: -20, turnY: -0.2 }], [T_RENT - S(2), { face: 'shock', headNod: -22, headTurn: -30 }, 'out']])],
};
// 3: Alfie puzzled: "it wasn't always like this"
const shotC: Shot = {
  id: 'puzzle', t0: S(3) - 0.05, t1: S(4) - 0.05,
  cam: [[0, streetCam([0.7, 1.5, 3.1], [0.7, 1.42, 1.2], 40)], [S(4) - S(3), streetCam([0.7, 1.5, 2.9], [0.7, 1.44, 1.2], 40), 'lin']],
  set: (c) => <group><St c={c} /></group>,
  cast: [actor('lead', [[0, { x: 0.7, z: 1.2, ry: 0, face: 'thinking', ...ARMS, shR: [120, 30], elR: 130, handR: 'point', headTilt: 10 }], [0.8, { headTilt: -8 }], [1.6, { headTilt: 10, face: 'disbelief' }]])],
  overlay: (c) => c.t > S(3) + 0.2 ? <div style={{ position: 'absolute', left: 640, top: 380, fontSize: 260, fontFamily: 'Inter', fontWeight: 900, color: GOLD, textShadow: '6px 6px 0 #111', transform: `rotate(${10 * Math.sin(c.t * 5)}deg) scale(${prog(c.t, S(3) + 0.2, S(3) + 0.45, 'back')})` }}>?</div> : null,
};
// 4-6: 2016 (B&W). Pay and rent towers race; pay is taller every year. Alfie (flat cap, moustache) fills his savings jar.
const TW_X = { pay: -0.6, rent: 0.3 }, TOW_Z = 0.4;
const T_PAYW = at(4, 'winning'), T_3PC = at(5, 'three'), T_TWO = at(5, 'two'), T_AHEAD = at(6, 'ahead');
const earlyTowers = (ts: number, done = false) => {
  const p = tower('pe', PAY_EARLY, done ? 99 : ts, T_PAYW - 0.2, 0.32, GREEN, '#4FB06E');
  const r = tower('re', RENT_EARLY, done ? 99 : ts, T_TWO - 1.2, 0.3, RED, '#E0485E');
  return { p, r, node: <group>
    <group position={[TW_X.pay, 0, TOW_Z]}><Base c={GREEN} word="PAY" />{p.node}</group>
    <group position={[TW_X.rent, 0, TOW_Z]}><Base c={RED} word="RENT" />{r.node}</group>
  </group> };
};
const jarFill = (t: number) => prog(t, T_AHEAD - 0.6, T_AHEAD + 0.6, 'io');
const shotD: Shot = {
  id: 'past2016', t0: T_2016 - 0.02, t1: T_2023 - 0.02,
  cam: [[0, streetCam([0.45, 1.7, 8.8], [0.45, 1.5, 0.6], 40)], [S(6) - T_2016, streetCam([0.45, 1.7, 8.5], [0.45, 1.5, 0.6], 40), 'lin'], [T_2023 - T_2016 - 0.1, streetCam([1.35, 1.5, 3.5], [1.35, 1.35, 1.3], 40), 'io']],
  set: (c) => { const tw = earlyTowers(c.t); const fill = jarFill(c.t);
    return <group><St c={c} />{tw.node}
      {Array.from({ length: 8 }).map((_, i) => { const t0 = T_AHEAD - 0.7 + i * 0.13, u = prog(c.t, t0, t0 + 0.6, 'io'); return c.t > t0 && u < 1 ? <FallingNote key={i} from={[1.65, 2.3, 1.3]} to={[1.6 + 0.02 * (i % 3), 0.95, 1.35]} u={u} spin={1 + (i % 3)} s={2} /> : null; })}
      <group position={[1.6, 0.62, 1.35]} scale={1.6 + 0.4 * fill}><SavingsJar /></group>
      <mesh position={[1.6, 0.3, 1.35]}><cylinderGeometry args={[0.28, 0.32, 0.6, 20]} /><meshStandardMaterial color="#7A5A3A" /></mesh>
    </group>; },
  cast: [
    actor('lead', [[0, { x: 1.05, z: 1.35, ry: -0.35, face: 'happy', ...ARMS, headTurn: -25, turnY: -0.2 }], [T_3PC - T_2016, { face: 'happy', shL: [40, 30], elL: 60 }], [T_AHEAD - T_2016 - 0.3, { headTurn: 20, turnY: 0.3, face: 'laugh', shR: [90, 20], elR: 50, handR: 'open' }, 'out'], [S(7) - T_2016, { face: 'smug' }]],
      { look: ALF16, seed: 1.3 }),
    actor('landlord', [[0, { x: 2.1, z: 0.6, ry: -0.6, face: 'bored', ...ARMS }], [T_AHEAD - T_2016, { face: 'sad', headNod: 10 }]], { look: LORD16, seed: 4.2, mute: true }),
  ],
  overlay: (c) => { const tw = earlyTowers(c.t); return <>
    <HTag c={c} p={[TW_X.pay, tw.p.top + 0.05, TOW_Z]} big="+3%" small="PAY A YEAR" bg={GREEN} at={T_3PC} scale={0.8} />
    <HTag c={c} p={[TW_X.rent, tw.r.top + 0.05, TOW_Z]} big="<2%" small="RENT A YEAR" bg={RED} at={T_TWO} scale={0.8} />
    <YearStamp t={c.rt ?? c.t} from={T_2016 + 0.7} until={T_2023 - 0.1} txt="2016" />
  </>; },
};
const YearStamp: React.FC<{ t: number; from: number; until: number; txt: string }> = ({ t, from, until, txt }) => t < from || t > until ? null : (
  <div style={{ position: 'absolute', top: 120, left: 70, fontFamily: '"DejaVu Sans Mono", monospace', fontWeight: 700, fontSize: 70, color: '#F2F2F2', textShadow: '4px 4px 0 #000' }}>PLAY ▶ {txt}</div>);
// 7-9: 2023 (B&W). Everything flips: rent slices of 8.4 and 8.6 smash down; pay only 6.2 and 6.1. Alfie (bucket hat): "Two years in a row?!"
const T_JUMP = at(8, 'jumped'), T_SIX = at(8, 'six');
const lateTowers = (ts: number, done = false) => {
  const e = earlyTowers(0, true);
  const p = tower('pl', [...PAY_EARLY, ...PAY_LATE], done ? 99 : ts, T_SIX - 0.75, 0.3, GREEN, '#4FB06E', 5);
  const r = tower('rl', [...RENT_EARLY, ...RENT_LATE], done ? 99 : ts, T_JUMP - 0.15, 0.55, RED, '#E0485E', 5);
  void e;
  return { p, r, node: <group>
    <group position={[TW_X.pay, 0, TOW_Z]}><Base c={GREEN} word="PAY" />{p.node}</group>
    <group position={[TW_X.rent, 0, TOW_Z]}><Base c={RED} word="RENT" />{r.node}</group>
  </group> };
};
const shotE: Shot = {
  id: 'past2023', t0: T_2023 - 0.02, t1: S(9) - 0.05,
  cam: [[0, streetCam([0.2, 1.8, 8.2], [0.2, 1.55, 0.6], 40)], [S(9) - T_2023, streetCam([0.2, 1.85, 7.8], [0.2, 1.6, 0.6], 40), 'lin']],
  set: (c) => <group><St c={c} />{lateTowers(c.t).node}</group>,
  shake: [[T_JUMP - (T_2023 - 0.02) + 0.03, 1], [T_JUMP + 0.55 - (T_2023 - 0.02) + 0.03, 1]],
  cast: [actor('lead', [[0, { x: 1.05, z: 1.4, ry: -0.4, face: 'neutral', ...ARMS, headTurn: -25 }], [T_JUMP - T_2023, { face: 'shock', headNod: -20, headTurn: -30, spine: -8 }, 'out']], { look: ALF23, seed: 1.3 })],
  overlay: (c) => { const tw = lateTowers(c.t); return <>
    <HTag c={c} p={[TW_X.rent, tw.r.top + 0.05, TOW_Z]} big="+8%" small="RENT 2023 & 2024" bg={RED} at={T_JUMP + 0.6} scale={0.8} />
    <HTag c={c} p={[TW_X.pay, tw.p.top + 0.05, TOW_Z]} big="+6%" small="PAY" bg={GREEN} at={T_SIX} scale={0.8} />
    <YearStamp t={c.rt ?? c.t} from={T_2023 + 0.7} until={T_TODAY - 0.1} txt="2023" />
  </>; },
};
// Alfie's line, still in 2023
const shotF: Shot = {
  id: 'alfie2023', t0: S(9) - 0.05, t1: S(10) - 0.05,
  cam: [[0, streetCam([1.9, 1.45, 3.7], [1.9, 1.38, 1.3], 40)], [S(10) - S(9), streetCam([1.9, 1.45, 3.5], [1.9, 1.38, 1.3], 40), 'lin']],
  set: (c) => <group><St c={c} />{lateTowers(99, true).node}</group>,
  cast: [actor('lead', [[0, { x: 1.9, z: 1.3, ry: 0, face: 'shock', shL: [60, 30], elL: 90, shR: [60, 30], elR: 90, twL: 50, twR: 50, spine: -6 }], [0.5, { headNod: -10 }], [0.9, { headNod: 4 }]], { look: ALF23, seed: 1.3 })],
};
// 10-11: FF back to today (colour). 3.6% vs 3.4%; four "RENT WON" badges, 2023 to 2026
const T_36 = at(10, '3.6%'), T_34 = at(10, '3.4%'), T_FOUR = at(11, 'four');
const shotG: Shot = {
  id: 'today', t0: S(10) - 0.05, t1: S(12) - 0.05,
  cam: [[0, streetCam([0.2, 1.8, 8.2], [0.2, 1.55, 0.6], 40)], [S(12) - S(10), streetCam([0.2, 1.9, 7.6], [0.2, 1.65, 0.6], 40), 'lin']],
  set: (c) => { const lt = lateTowers(99, true);
    const p2 = tower('pt', [{ y: '2025', pct: 4.6 }, { y: '2026', pct: 3.4 }], c.t, T_34 - 0.35, 0.3, GREEN, '#4FB06E', 0, lt.p.top);
    const r2 = tower('rt', [{ y: '2025', pct: 5.0 }, { y: '2026', pct: 3.6 }], c.t, T_36 - 0.35, 0.3, RED, '#E0485E', 0, lt.r.top);
    return <group><St c={c} />{lt.node}
      <group position={[TW_X.pay, 0, TOW_Z]}>{p2.node}</group><group position={[TW_X.rent, 0, TOW_Z]}>{r2.node}</group>
    </group>; },
  cast: [actor('lead', [[0, { x: 1.05, z: 1.4, ry: -0.4, face: 'worried', ...ARMS, headTurn: -25 }], [T_FOUR - S(10), { face: 'angry', headTurn: 0, ry: 0, shL: [30, 20], elL: 100, shR: [30, 20], elR: 100 }]])],
  overlay: (c) => <>
    {c.t > T_36 - 0.1 && c.t < T_FOUR - 0.1 ? <div style={{ position: 'absolute', top: 260, left: 60, right: 60, display: 'flex', justifyContent: 'space-around', fontFamily: 'Inter', fontWeight: 900 }}>
      <div style={{ background: RED, color: '#fff', border: '5px solid #111', borderRadius: 22, padding: '12px 28px', fontSize: 90, transform: `scale(${prog(c.t, T_36 - 0.1, T_36 + 0.1, 'back')})` }}>RENT 3.6%</div>
      {c.t > T_34 - 0.1 ? <div style={{ background: GREEN, color: '#fff', border: '5px solid #111', borderRadius: 22, padding: '12px 28px', fontSize: 90, transform: `scale(${prog(c.t, T_34 - 0.1, T_34 + 0.1, 'back')})` }}>PAY 3.4%</div> : null}
    </div> : null}
    {c.t > T_FOUR - 0.1 ? <div style={{ position: 'absolute', top: 250, left: 40, right: 40, display: 'flex', justifyContent: 'space-between' }}>
      {['2023', '2024', '2025', '2026'].map((y, i) => { const k = prog(c.t, T_FOUR - 0.1 + i * 0.18, T_FOUR + 0.1 + i * 0.18, 'back');
        return <div key={y} style={{ width: 230, background: RED, border: '5px solid #111', borderRadius: 20, textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, color: '#fff', padding: '10px 0', transform: `scale(${k})` }}>
          <div style={{ fontSize: 62 }}>{y}</div><div style={{ fontSize: 34, color: CREAM }}>RENT WON</div></div>; })}
    </div> : null}
  </>,
};
// 12: Alfie's pay as a giant coin cut like a pie; the landlord's slice grows and he carries it off
const T_SLICE = at(12, 'bigger');
const PaySlice: React.FC<{ k: number }> = ({ k }) => {
  const share = lerp(0.3, 0.45, k), R = 0.72;
  return <group rotation={[PI / 2 - 0.35, 0, 0]}>
    <mesh rotation={[0, PI / 2, 0]}><cylinderGeometry args={[R, R, 0.16, 48, 1, false, 0, 2 * PI * (1 - share)]} /><meshStandardMaterial color="#E7C65A" metalness={0.5} roughness={0.35} /></mesh>
    <group position={[0.12 * k, 0, -0.12 * k]}><mesh rotation={[0, PI / 2 + 2 * PI * (1 - share), 0]}><cylinderGeometry args={[R, R, 0.16, 48, 1, false, 0, 2 * PI * share]} /><meshStandardMaterial color={RED} metalness={0.2} roughness={0.45} /></mesh></group>
  </group>;
};
const shotH: Shot = {
  id: 'slice', t0: S(12) - 0.05, t1: S(13) - 0.05,
  cam: [[0, streetCam([0.5, 1.6, 7.4], [0.5, 1.5, 0.6], 40)], [S(13) - S(12), streetCam([0.5, 1.6, 7.0], [0.5, 1.5, 0.6], 40), 'lin']],
  set: (c) => { const k = prog(c.t, T_SLICE - 0.2, E(12), 'io');
    return <group><St c={c} /><group position={[0.35, 1.55, 0.6]}><PaySlice k={k} /></group>
      <Label p={[-0.35, 2.75, 0.7]} w={0.9} tex={tag('slcY', 'YOU', 'WHAT YOU KEEP', '#B8960A')} />
      <Label p={[1.3, 2.75, 0.7]} w={0.9} tex={tag('slcL', 'RENT', 'TO THE LANDLORD', RED)} />
    </group>; },
  cast: [
    actor('landlord', [[0, { x: 1.55, z: 1.2, ry: -0.5, face: 'smug', ...ARMS, shR: [70, 20], elR: 60, handR: 'open' }], [T_SLICE - S(12) + 0.4, { face: 'happy', shR: [110, 20], elR: 30 }]], { look: LANDLORD, seed: 2.1, mute: true, heldL: () => <group position={[0, -0.05, 0]}><MoneyBag s={1.2} /></group> }),
    actor('lead', [[0, { x: -0.6, z: 1.2, ry: 0.45, face: 'sad', ...ARMS, shR: [40, 10], elR: 70 }]], { heldR: () => <Coin s={0.8} /> }),
  ],
};
// 13: Nan on her doorstep
const shotI: Shot = {
  id: 'nan', t0: S(13) - 0.05, t1: S(14) - 0.05,
  cam: [[0, streetCam([-2.95, 1.2, 3.7], [-3.25, 1.0, 0.45], 40)], [S(14) - S(13), streetCam([-2.95, 1.2, 3.4], [-3.25, 1.0, 0.45], 40), 'lin']],
  set: (c) => <group><St c={c} /></group>,
  cast: [actor('nan', [[0, { x: -3.3, z: 0.4, ry: 0.25, face: 'warm', shL: [10, 8], elL: 20, shR: [30, 10], elR: 95, headTilt: 6 }], [0.9, { face: 'smug', headNod: 6 }]], { seed: 1.1, look: NAN_LOOK, heldR: () => <Teacup /> })],
};
// 14-15: the good news: rent growth sliding down from 9% to 3.6% while pay holds at 3.4%: almost catching up
const T_NINE = at(14, 'nine'), T_UNDER = at(14, 'under'), T_CATCH = at(15, 'catching');
const RATE: [number, number][] = [[2016, 3.3], [2017, 1.6], [2018, 1.1], [2019, 2.1], [2020, 1.3], [2021, 2.0], [2022, 5.5], [2023, 8.4], [2024, 9.0], [2025, 4.4], [2026, 3.6]]; // Nov each year
const RX = (y: number) => -1.2 + (y - 2016) * 0.24, RY = (v: number) => 0.3 + v * 0.32;
const RateHill: React.FC<{ t: number }> = ({ t }) => {
  const draw = prog(t, S(14) - 0.05, T_NINE + 0.1, 'io'), slide = prog(t, T_NINE + 0.1, T_UNDER + 0.3, 'io');
  const curve = new THREE.CatmullRomCurve3(RATE.map(([y, v]) => new THREE.Vector3(RX(y), RY(v), 0)), false, 'centripetal');
  const upto = Math.min(1, lerp(0.04, 0.82, draw) + 0.18 * slide);
  const sub = new THREE.CatmullRomCurve3(Array.from({ length: 40 }).map((_, i) => curve.getPointAt((i / 39) * upto)));
  const geo = new THREE.TubeGeometry(sub, 60, 0.05, 10, false);
  const bp = curve.getPointAt(upto);
  const payW = (RX(2026) - RX(2016)) * prog(t, T_CATCH - 0.6, T_CATCH, 'out');
  return <group>
    <mesh geometry={geo}><meshStandardMaterial color={RED} roughness={0.4} /></mesh>
    <mesh position={[bp.x, bp.y + 0.1, bp.z]}><sphereGeometry args={[0.11, 20, 16]} /><meshStandardMaterial color={RED} emissive="#800010" emissiveIntensity={0.3} /></mesh>
    {payW > 0.01 ? <mesh position={[RX(2016) + payW / 2, RY(3.4), 0.02]} rotation={[0, 0, PI / 2]}><cylinderGeometry args={[0.04, 0.04, payW, 10]} /><meshStandardMaterial color={GREEN} /></mesh> : null}
    {[2016, 2020, 2024, 2026].map((y) => <Label key={y} p={[RX(y), 0.06, 0.03]} w={0.36} tex={textTexture(`ry${y}`, { w: 256, h: 128, bg: '#F6F1E4', lines: [{ text: String(y), x: 128, y: 64, size: 70, color: '#333', weight: 900 }] })} />)}
  </group>;
};
const shotJ: Shot = {
  id: 'slowing', t0: S(14) - 0.05, t1: S(16) - 0.05,
  cam: [[0, streetCam([0.0, 1.9, 6.9], [0.0, 1.9, 0.5], 46)], [S(16) - S(14), streetCam([0.0, 1.8, 6.5], [0.0, 1.8, 0.5], 46), 'io']],
  set: (c) => <group><St c={c} />
    <mesh position={[0, 1.95, 0.42]}><boxGeometry args={[3.1, 3.7, 0.06]} /><meshStandardMaterial color="#F6F1E4" roughness={0.9} /></mesh>
    <group position={[0, 0.15, 0.5]}><RateHill t={c.t} /></group>
  </group>,
  cast: [],
  overlay: (c) => <>
    <HTag c={c} p={[RX(2024), RY(9.0) + 0.45, 0.5]} big="9%" small="RENT 2024" bg={RED} at={T_NINE - 0.1} scale={0.75} />
    <HTag c={c} p={[RX(2026) - 0.1, RY(3.6) + 0.55, 0.5]} big="3.6%" small="RENT NOW" bg={RED} at={T_UNDER} scale={0.75} />
    <HTag c={c} p={[RX(2018), RY(3.4) + 0.4, 0.5]} big="3.4%" small="PAY NOW" bg={GREEN} at={T_CATCH - 0.3} scale={0.75} />
    {c.t > S(14) ? <div style={{ position: 'absolute', top: 1720, left: 0, right: 0, textAlign: 'center', fontFamily: 'Inter', fontWeight: 800, fontSize: 40, color: '#fff', textShadow: '3px 3px 0 #000' }}>UK rent growth, % a year (Nov) · ONS</div> : null}
  </>,
};
// 16: the landlord still winning; the boiler still broken; Alfie in a scarf, freezing
const shotK: Shot = {
  id: 'boiler', t0: S(16) - 0.05, t1: S(17) - 0.05,
  cam: [[0, streetCam([0.95, 1.4, 5.8], [0.95, 1.2, 0.6], 40)], [S(17) - S(16), streetCam([0.95, 1.4, 5.5], [0.95, 1.2, 0.6], 40), 'lin']],
  set: (c) => <group><St c={c} /><Boiler t={c.t} p={[DOOR_X - 0.9, 1.25, 0.05]} /></group>,
  cast: [
    actor('landlord', [[0, { x: DOOR_X + 0.6, z: 0.75, ry: -0.4, face: 'smug', ...ARMS, shL: [40, 30], elL: 100, shR: [40, 30], elR: 100, twL: 30, twR: 30 }], [at(16, 'boiler') - S(16), { shrug: 0.8, face: 'happy' }]], { look: LANDLORD, seed: 2.1, mute: true, heldL: () => <group position={[0, -0.05, 0]}><MoneyBag s={1.1} /></group> }),
    actor('lead', [[0, { x: DOOR_X - 0.2, z: 0.65, ry: 0.2, face: 'worried', shL: [30, 40], elL: 120, shR: [30, 40], elR: 120, twL: 50, twR: 50, spine: 8 }], ...[0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, 1.2, 1.35, 1.5, 1.65, 1.8].map((d, i) => [d, { x: DOOR_X - 0.2 + (i % 2 ? 0.012 : -0.012) }] as Key3)]),
  ],
};
// 17: send to your flatmate (Mate); share sheet; Follow pop
const T_FLAT = at(17, 'flatmate'), T_FOLLOW = at(17, 'follow');
const ShareSheet: React.FC<{ t: number; at: number; pick: number }> = ({ t, at, pick }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.25, 'out'), sel = t > pick;
  const who = ['Mum', 'Flatmate', 'Group chat', 'Nan'];
  return <div style={{ position: 'absolute', left: 60, right: 60, bottom: 160, background: '#FFFFFF', borderRadius: 40, padding: 34, transform: `translateY(${(1 - k) * 700}px)`, fontFamily: 'Inter', boxShadow: '0 -10px 40px rgba(0,0,0,.4)' }}>
    <div style={{ fontSize: 40, fontWeight: 900, color: '#111', marginBottom: 24 }}>Send to</div>
    <div style={{ display: 'flex', justifyContent: 'space-between' }}>{who.map((n, i) => <div key={n} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: 210 }}>
      <div style={{ width: 130, height: 130, borderRadius: 65, background: ['#F7B2DC', '#BDE58F', '#9FD0FF', '#FFC94D'][i], border: sel && i === 1 ? '8px solid #1E5BC6' : '8px solid transparent', transform: sel && i === 1 ? 'scale(1.12)' : 'none', fontSize: 60, fontWeight: 900, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{n[0]}</div>
      <div style={{ fontSize: 30, fontWeight: 800, marginTop: 10, color: '#222' }}>{n}</div></div>)}</div></div>;
};
const FollowPop: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.15) return null; const k = prog(t, at - 0.15, at + 0.1, 'back'), done = t > at + 0.35;
  return <div style={{ position: 'absolute', left: 190, right: 190, top: 330, transform: `scale(${k})`, background: done ? '#2A2A30' : '#E8263A', borderRadius: 60, padding: '30px 0', textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.45)' }}>{done ? 'Following ✓' : '+ Follow'}</div>;
};
const shotL: Shot = {
  id: 'share', t0: S(17) - 0.05, t1: S(18) - 0.05,
  cam: [[0, streetCam([0.8, 1.4, 5.8], [0.8, 1.2, 0.9], 40)], [S(18) - S(17), streetCam([0.8, 1.4, 5.5], [0.8, 1.2, 0.9], 40), 'lin']],
  set: (c) => <group><St c={c} /></group>,
  cast: [
    actor('lead', [[0, { x: 0.35, z: 0.95, ry: 0.25, face: 'happy', ...ARMS, shR: [70, 10], elR: 70, headNod: 14 }]], { heldR: () => <Phone /> }),
    actor('mate', [[0, { x: 1.25, z: 0.85, ry: -0.35, face: 'happy', ...ARMS, shR: [60, 20], elR: 70, handR: 'open' }], [T_FLAT - S(17) + 0.2, { face: 'laugh', shR: [95, 20], elR: 50 }]], { seed: 2.2, mute: true, heldR: (ts) => ts > T_FLAT - S(17) + 0.2 ? <Payslip txt="PAY RISE!" /> : null }),
  ],
  overlay: (c) => <><ShareSheet t={c.t} at={S(17) + 0.2} pick={T_FLAT} /><FollowPop t={c.t} at={T_FOLLOW} /></>,
};
// 18: the pay rise flies straight into the landlord's bag; eye-roll on "Classic"
const T_STRAIGHT = at(18, 'straight'), T_CLASSIC = at(18, 'Classic');
const EyeRoll: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.22, 'back'), sh = Math.sin((t - at) * 40) * Math.exp(-(t - at) * 6) * 10;
  return <div style={{ position: 'absolute', left: 0, right: 0, top: 1240, textAlign: 'center', fontSize: 300 * (0.3 + 0.7 * k), lineHeight: 1, transform: `rotate(${sh}deg)`, fontFamily: 'Noto Color Emoji' }}>🙄</div>;
};
const shotM: Shot = {
  id: 'straight', t0: S(18) - 0.05, t1: S(19) - 0.05,
  cam: [[0, streetCam([0.85, 1.45, 6.6], [0.85, 1.25, 0.9], 40)], [S(19) - S(18), streetCam([0.85, 1.45, 6.3], [0.85, 1.25, 0.9], 40), 'lin']],
  set: (c) => <group><St c={c} />
    {Array.from({ length: 12 }).map((_, i) => { const t0 = T_STRAIGHT - 0.3 + i * 0.08, u = prog(c.t, t0, t0 + 0.55, 'io'); if (c.t < t0 || u >= 1) return null;
      return <group key={i} position={[lerp(0.15, 1.55, u), 1.35 + Math.sin(u * PI) * 0.6, lerp(1.05, 0.95, u)]} rotation={[u * 6, u * 4, 0]}><Coin s={1.1} /></group>; })}
  </group>,
  cast: [
    actor('lead', [[0, { x: 0.05, z: 1.0, ry: 0.35, face: 'happy', ...ARMS, shR: [70, 10], elR: 60 }], [T_STRAIGHT - S(18), { face: 'shock', shR: [90, 10], elR: 30 }], [T_CLASSIC - S(18), { face: 'bored', headNod: -6, headTilt: 10 }]], { heldR: () => <group position={[0, 0.05, 0.08]} scale={1.6}><Payslip txt="PAY RISE" /></group> }),
    actor('landlord', [[0, { x: 1.65, z: 0.9, ry: -0.45, face: 'happy', ...ARMS, shL: [50, 30], elL: 70 }]], { look: LANDLORD, seed: 2.1, mute: true, heldL: () => <group position={[0, -0.05, 0.05]}><MoneyBag s={1.3} /></group> }),
  ],
  overlay: (c) => <EyeRoll t={c.t} at={T_CLASSIC} />,
};
// 19: next episode: an energy bill lands on the doormat
const shotN: Shot = {
  id: 'energy', t0: S(19) - 0.05, t1: S(20) - 0.05,
  cam: [[0, streetCam([1.1, 0.75, 1.9], [1.1, 0.32, 0.55], 44)], [S(20) - S(19), streetCam([1.1, 0.72, 1.8], [1.12, 0.3, 0.5], 42), 'lin']],
  set: (c) => { const u = prog(c.ts, 0.15, 1.2, 'io');
    return <group><St c={c} />
      <group position={[1.02, 0.12 + (1 - u) * 0.6, lerp(0.2, 0.55, u)]} rotation={[-PI / 2 * u, 0, 0.12]} scale={1.15}><Letter word="ENERGY BILL" c="#E08A00" /></group>
    </group>; },
  cast: [],
};
// 20: loop: the landlord walks up to the door with another letter (back to line 1)
const shotO: Shot = {
  id: 'loop', t0: S(20) - 0.05, t1: TOTAL + 1,
  cam: [[0, streetCam([1.5, 1.45, 7.0], [1.5, 1.2, 0.6], 40)], [3, streetCam([1.5, 1.45, 6.7], [1.5, 1.2, 0.6], 40), 'lin']],
  set: (c) => <group><St c={c} /></group>,
  cast: [actor('landlord', [[0, { x: DOOR_X + 1.6, z: 0.9, ry: -1.2, face: 'smug', ...ARMS, shR: [70, 15], elR: 40 }], [1.6, { x: DOOR_X + 0.55, z: 0.75, ry: -0.5 }, 'lin']],
    { look: LANDLORD, seed: 2.1, mute: true, heldR: () => <group position={[0, 0.02, 0.06]} rotation={[0, PI + 0.4, 0]} scale={1.5}><Letter word="RENT ↑" c={RED} /></group> }),
    actor('lead', [[0, { x: DOOR_X - 0.35, z: 0.5, ry: 0.35, face: 'neutral', ...ARMS }], [1.2, { face: 'worried' }]])],
};

export const ep23 = makeEpisode3({ id: 'ep23', shots: [shotA, shotB, shotC, shotD, shotE, shotF, shotG, shotH, shotI, shotJ, shotK, shotL, shotM, shotN, shotO], words: W, total: TOTAL, caps: 'centre', pastRanges: PAST });
export const EP23_TIMES = { T_2016, T_2023, T_TODAY, TOTAL };

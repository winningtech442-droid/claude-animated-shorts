// What If Britain EP27 "Council tax since 1993" (24 Dec 2026). Narrator-led, 3D charts on Alfie's street.
// Facts (England, average Band D incl. parish and adult social care, MHCLG): 1993-94 £568, 2026-27 £2,392 (+£111, 4.9%),
// 2003-04 +12.9%, care precept £35 this year. See src/episodes/ep27/facts.md.
// Time travel (rules 2b): rewind into 1993 and into 2003, black and white while in the past, era looks, FF back on "today".
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep27/words.json';
import lines from '../../episodes/ep27/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp, clamp, Ctx } from '../kit3';
import { Street } from '../../worlds/outdoor';
import { CornerShop, Tabletop } from '../../worlds/indoor';
import { textTexture } from '../../kit/text';
import { Look } from '../../cast/Person';
import { CAST } from '../../cast/cast';
import { FallingNote } from '../ep21/sets';
import { timeTravel, rewindShot, REWIND, Beehive, BucketHat, Curtains, Moustache } from './timeTravel';

const PI = Math.PI;
type Wd = { text: string; start: number; end: number; speaker: string; line: number };
const W = (words as unknown as Wd[]).map((w) => ({ ...w, speaker: w.speaker === 'michael' ? 'narrator' : w.speaker }));
const LN = lines as unknown as { i: number; start: number; end: number }[];
const S = (n: number) => LN[n - 1].start, E = (n: number) => LN[n - 1].end;
const at = (line: number, txt: string) => {
  const w = W.find((w) => w.line === line && w.text.replace(/\*/g, '').replace(/[.,?!]+$/, '').toLowerCase().startsWith(txt.toLowerCase()));
  if (!w) throw new Error(`no word ${txt} in line ${line}`);
  return w.start;
};
const NL = LN.length;
const TOTAL = E(NL) + 0.15;
const NAVY = '#12264D', RED = '#C8102E', CREAM = '#F4EAD5', GOLD = '#FFD400', GREEN = '#2F6B4F';

// ---------- looks ----------
const ALFIE = CAST.lead, NAN = CAST.nan, MATE = CAST.mate;
// 1993: Nan thirty-odd years younger, standing straight, brown beehive, smaller specs
const NAN93: Look = { ...NAN, name: 'Nan 1993', hair: '#6E4426', hairStyle: 'crop', stoop: 0.1, height: 1.6, glassesSize: 1.1, jacket: '#3F7A5A', jacketTrim: '#2E5E44', headProp: <Beehive c="#6E4426" /> };
// 1993: Grandad next door with a big moustache and a flat-cap feel
const GRANDAD93: Look = { name: 'Grandad 1993', skin: '#E3B496', skinShade: '#CE9E80', hair: '#3A2A1E', hairStyle: 'crop', eyes: '#4E5E4A', jacket: '#7A5A3A', jacketTrim: '#5E4530',
  top: '#D8CDB5', legs: '#4A4C55', shoes: '#3A2C22', sole: '#2A201A', height: 1.76, build: 1.08, collar: 'cardigan', glasses: true, glassesSize: 1.5,
  headProp: <><Moustache c="#3A2A1E" /><group position={[0, 0.105, 0.01]} rotation={[-0.12, 0, 0]}><mesh scale={[1, 0.32, 1.12]}><sphereGeometry args={[0.13, 24, 14, 0, PI * 2, 0, PI / 2]} /><meshStandardMaterial color="#5C5348" roughness={0.95} /></mesh><mesh position={[0, 0, 0.11]} scale={[1, 0.15, 0.6]}><sphereGeometry args={[0.1, 18, 10]} /><meshStandardMaterial color="#5C5348" roughness={0.95} /></mesh></group></> };
// 2003: Alfie the teenager, bucket hat and giant glasses; Mate in curtains and a shell suit
const ALFIE03: Look = { ...ALFIE, name: 'Alfie 2003', glasses: true, glassesSize: 1.75, headProp: <BucketHat c="#C9B27A" />, jacket: '#2D4F9A', jacketTrim: '#E8E8E8' };
const MATE03: Look = { ...MATE, name: 'Mate 2003', headProp: <Curtains c="#16110E" />, jacket: '#5B2A86', jacketTrim: '#1FA7A0', top: '#1FA7A0', legs: '#5B2A86', collar: 'harrington' };
const CLERK: Look = { name: 'Clerk', skin: '#C99474', skinShade: '#B48060', hair: '#1E1A16', hairStyle: 'bun', eyes: '#3A2A20', jacket: '#B3262E', jacketTrim: '#8E1E25',
  top: '#F2F2F2', legs: '#2A2A2E', shoes: '#1A1A1A', sole: '#111', height: 1.68, build: 0.95, collar: 'cardigan' };
const CARER: Look = { name: 'Carer', skin: '#8D5A3B', skinShade: '#7A4C31', hair: '#16110E', hairStyle: 'bun', eyes: '#3A2618', jacket: '#3C8FC9', jacketTrim: '#2C6FA0',
  top: '#E8F2FA', legs: '#2E3A55', shoes: '#EDEAE2', sole: '#D9D4C8', height: 1.66, build: 0.98, collar: 'hoodie' };
const OLDMAN: Look = { name: 'Old man', skin: '#E9C2A2', skinShade: '#D4AB8B', hair: '#D8D4CC', hairStyle: 'grey', eyes: '#3A4A5A', jacket: '#5A5E4A', jacketTrim: '#44483A',
  top: '#D8CDB5', legs: '#4A4C55', shoes: '#3A2C22', sole: '#2A201A', height: 1.66, build: 0.95, collar: 'cardigan', stoop: 0.7, glasses: true };

// ---------- props ----------
const tag = (key: string, big: string, small: string, bg: string) => textTexture(key, { w: 512, h: 256, bg, lines: [{ text: big, x: 256, y: 116, size: 132, color: '#FFFFFF', weight: 900 }, { text: small, x: 256, y: 214, size: 50, color: CREAM, weight: 800 }] });
const Tag: React.FC<{ p: [number, number, number]; k: string; big: string; small: string; bg: string; s?: number }> = ({ p, k, big, small, bg, s = 1 }) =>
  <mesh position={p} scale={s}><planeGeometry args={[0.8, 0.4]} /><meshBasicMaterial map={tag(k, big, small, bg)} toneMapped={false} /></mesh>;
// one block = £100 of council tax, like the approved "1 YEAR OF PAY" blocks
const BW = 0.5, BH = 0.1;
const blkTex = (c: string) => textTexture(`ctblk${c}`, { w: 256, h: 64, bg: c, lines: [{ text: '£100', x: 128, y: 44, size: 40, color: CREAM, weight: 900 }] });
/** A tower of £100 blocks that drop in one by one up to `total` pounds; its tag counts up. */
const Tower: React.FC<{ ts: number; t0: number; gap: number; total: number; c: string; x: number; z: number; label: string; year: string; tagOn?: boolean }> = ({ ts, t0, gap, total, c, x, z, label, year, tagOn = true }) => {
  const n = Math.ceil(total / 100 - 1e-6), blocks = []; let top = 0;
  for (let i = 0; i < n; i++) {
    const fill = Math.min(1, total / 100 - i), ti = t0 + i * gap; if (ts < ti) break;
    const u = prog(ts, ti, ti + 0.14, 'in'); const h = BH * fill;
    blocks.push(<group key={i} position={[0, i * BH + h / 2 + (1 - u) * 1.8, 0]}>
      <mesh castShadow><boxGeometry args={[BW, h - 0.008, BW]} /><meshStandardMaterial color={c} roughness={0.55} /></mesh>
      {fill > 0.9 ? <mesh position={[0, 0, BW / 2 + 0.002]}><planeGeometry args={[BW * 0.7, h * 0.78]} /><meshStandardMaterial map={blkTex(c)} roughness={0.6} /></mesh> : null}
    </group>);
    top = i * BH + BH * fill * u;
  }
  const count = ts < t0 ? 0 : Math.min(total, Math.round(Math.max(0, ((ts - t0) / gap + 1) * 100)));
  const shown = count >= total - 1 ? total : count;
  return <group position={[x, 0.1, z]}>{blocks}
    {tagOn && ts >= t0 ? <Tag p={[0, top + 0.3, 0]} k={`tw${label}${shown}`} big={`£${shown.toLocaleString('en-GB')}`} small={year} bg={c} /> : null}
    <mesh position={[0, 0.003, 0]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[BW + 0.3, BW + 0.3]} /><meshBasicMaterial color={c} transparent opacity={0.35} /></mesh>
  </group>;
};
/** the council tax bill: a letter with the amount on it */
const Bill: React.FC<{ amt: string; year: string; old?: boolean; s?: number }> = ({ amt, year, old = false, s = 1 }) => {
  const tx = textTexture(`bill${amt}${year}${old}`, { w: 360, h: 480, bg: old ? '#EFE3C4' : '#FFFFFF', lines: [
    { text: 'COUNCIL TAX', x: 180, y: 70, size: 44, color: old ? '#4A3A2A' : NAVY, weight: 900 }, { text: `BILL ${year}`, x: 180, y: 124, size: 34, color: '#555', weight: 800 },
    { text: 'BAND D', x: 180, y: 220, size: 34, color: '#555', weight: 800 }, { text: amt, x: 180, y: 320, size: 92, color: old ? '#4A3A2A' : RED, weight: 900 }, { text: 'TO PAY', x: 180, y: 400, size: 34, color: '#555', weight: 800 }] });
  return <group scale={s} rotation={[0.15, 0, 0]}><mesh><planeGeometry args={[0.15, 0.2]} /><meshStandardMaterial map={tx} roughness={0.8} side={THREE.DoubleSide} /></mesh></group>;
};
const Wallet: React.FC<{ open?: number }> = ({ open = 1 }) => <group rotation={[0.3, 0, 0]}>
  <mesh position={[-0.05, 0, 0]}><boxGeometry args={[0.1, 0.085, 0.012]} /><meshStandardMaterial color="#5A3520" roughness={0.7} /></mesh>
  <group rotation={[0, -open * 2.6, 0]}><mesh position={[0.05, 0, 0]}><boxGeometry args={[0.1, 0.085, 0.012]} /><meshStandardMaterial color="#6A4028" roughness={0.7} /></mesh></group>
  <mesh position={[-0.05, 0, 0.007]}><planeGeometry args={[0.085, 0.07]} /><meshStandardMaterial color="#3A2214" /></mesh>
</group>;
const Cash: React.FC = () => <group rotation={[0.2, 0, 0.3]}>{[0, 1, 2].map((i) => <mesh key={i} position={[i * 0.012, i * 0.004, i * 0.003]} rotation={[0, 0, i * 0.15]}><boxGeometry args={[0.13, 0.065, 0.002]} /><meshStandardMaterial color="#B98A55" roughness={0.8} /></mesh>)}</group>;
const Phone: React.FC = () => <group rotation={[0.1, 0, 0]}>
  <mesh><boxGeometry args={[0.075, 0.15, 0.009]} /><meshStandardMaterial color="#15161A" roughness={0.3} /></mesh>
  <mesh position={[0, 0, 0.005]}><planeGeometry args={[0.066, 0.14]} /><meshStandardMaterial color="#9FD0FF" emissive="#6FA8E0" emissiveIntensity={0.7} /></mesh>
</group>;
const WheelieBin: React.FC<{ c: string; lid?: number }> = ({ c, lid = 0 }) => <group>
  <mesh position={[0, 0.5, 0]} castShadow><boxGeometry args={[0.58, 1.0, 0.7]} /><meshStandardMaterial color={c} roughness={0.6} /></mesh>
  <group position={[0, 1.02, -0.36]} rotation={[-lid * 1.6, 0, 0]}><mesh position={[0, 0, 0.37]}><boxGeometry args={[0.62, 0.05, 0.76]} /><meshStandardMaterial color={c} roughness={0.6} /></mesh></group>
  {[-1, 1].map((s) => <mesh key={s} position={[s * 0.26, 0.09, -0.36]} rotation={[0, 0, PI / 2]}><cylinderGeometry args={[0.09, 0.09, 0.06, 16]} /><meshStandardMaterial color="#111" /></mesh>)}
</group>;
const WalkingFrame: React.FC = () => <group>{[[-0.2, -0.15], [0.2, -0.15], [-0.2, 0.15], [0.2, 0.15]].map(([x, z], i) => <mesh key={i} position={[x, 0.42, z]}><cylinderGeometry args={[0.012, 0.012, 0.84, 8]} /><meshStandardMaterial color="#B8BCC4" metalness={0.7} roughness={0.3} /></mesh>)}
  <mesh position={[0, 0.84, 0.15]} rotation={[0, 0, PI / 2]}><cylinderGeometry args={[0.014, 0.014, 0.42, 8]} /><meshStandardMaterial color="#B8BCC4" metalness={0.7} roughness={0.3} /></mesh></group>;

// ---------- HTML helpers (pinned to 3D with ctx.proj) ----------
const Pin: React.FC<{ c: Ctx; w: [number, number, number]; on: number; children: React.ReactNode; bg?: string; size?: number }> = ({ c, w, on, children, bg = GOLD, size = 64 }) => {
  if (c.t < on) return null; const k = prog(c.t, on, on + 0.18, 'back'); const [x, y] = c.proj(w);
  return <div style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${k})`, background: bg, border: '6px solid #111', borderRadius: 20, padding: '10px 26px', fontFamily: 'Inter', fontWeight: 900, fontSize: size, color: bg === GOLD ? '#111' : '#fff', whiteSpace: 'nowrap', boxShadow: '0 10px 0 rgba(0,0,0,.35)' }}>{children}</div>;
};
const Qmarks: React.FC<{ t: number; on: number; until: number }> = ({ t, on, until }) => t < on || t > until ? null : <>{[0, 1, 2].map((i) => {
  const k = prog(t, on + i * 0.15, on + i * 0.15 + 0.2, 'back');
  return <div key={i} style={{ position: 'absolute', left: 260 + i * 230, top: 360 + (i % 2) * 90, fontFamily: 'Inter', fontWeight: 900, fontSize: 190 * k, color: GOLD, textShadow: '0 0 0 #000, 6px 6px 0 #000', transform: `rotate(${(i - 1) * 14 + Math.sin((t - on) * 6 + i) * 6}deg)` }}>?</div>;
})}</>;
const Emoji: React.FC<{ t: number; at: number; until?: number; e: string; top?: number }> = ({ t, at, until = 999, e, top = 1150 }) => {
  if (t < at || t > until) return null; const k = prog(t, at, at + 0.22, 'back'), sh = Math.sin((t - at) * 40) * Math.exp(-(t - at) * 6) * 10;
  return <div style={{ position: 'absolute', left: 0, right: 0, top, textAlign: 'center', fontSize: 360 * (0.3 + 0.7 * k), lineHeight: 1, transform: `rotate(${sh}deg)`, fontFamily: 'Noto Color Emoji' }}>{e}</div>;
};
const ShareSheet: React.FC<{ t: number; at: number; pick: number }> = ({ t, at, pick }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.25, 'out'), sel = t > pick;
  const who = ['Mum', 'Dad', 'Group chat', 'Nan'];
  return <div style={{ position: 'absolute', left: 60, right: 60, bottom: 170, background: '#FFFFFF', borderRadius: 40, padding: 34, transform: `translateY(${(1 - k) * 700}px)`, fontFamily: 'Inter', boxShadow: '0 -10px 40px rgba(0,0,0,.4)' }}>
    <div style={{ fontSize: 40, fontWeight: 900, color: '#111', marginBottom: 24 }}>Send to</div>
    <div style={{ display: 'flex', justifyContent: 'space-between' }}>{who.map((n, i) => <div key={n} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: 200 }}>
      <div style={{ width: 130, height: 130, borderRadius: 65, background: ['#F7B2DC', '#9FD0FF', '#BDE58F', '#FFC94D'][i], border: sel && i === 3 ? '8px solid #1E5BC6' : '8px solid transparent', transform: sel && i === 3 ? 'scale(1.12)' : 'none', fontSize: 60, fontWeight: 900, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{n[0]}</div>
      <div style={{ fontSize: 30, fontWeight: 800, marginTop: 10, color: '#222' }}>{n}</div></div>)}</div></div>;
};
const FollowPop: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.15) return null; const k = prog(t, at - 0.15, at + 0.1, 'back'), done = t > at + 0.35;
  return <div style={{ position: 'absolute', left: 190, right: 190, top: 330, transform: `scale(${k})`, background: done ? '#2A2A30' : '#E8263A', borderRadius: 60, padding: '30px 0', textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.45)' }}>{done ? 'Following ✓' : '+ Follow'}</div>;
};

// ---------- timings ----------
const T_BILL = at(1, '£2,392'), T_93 = at(3, '1993'), T_568 = at(3, '£568'), T_47 = at(5, '£47'), T_TODAY = at(6, 'today'), T_199 = at(6, '£199');
const T_FOUR = at(7, 'four'), T_JUMP = at(9, 'jumped'), T_03 = at(10, '2003'), T_13 = at(10, '13%'), T_THIS = at(11, 'this'), T_111 = at(11, '£111');
const T_BINS = at(14, 'Bins'), T_ROADS = at(14, 'roads'), T_LIGHTS = at(14, 'street'), T_CARE = at(14, 'care'), T_35 = at(14, '£35');
const T_NAN = at(15, 'nan'), T_FOLLOW = at(15, 'follow'), T_CLASSIC = at(16, 'Classic');
const R1 = T_93 - 0.1, R2 = T_03 - 0.1;   // rewinds start just before the year word
const actor = (who: string, keys: Key3[], extra: Partial<Actor> = {}): Actor => ({ who, seed: 0.4, keys, ...extra });
const ARMS = { shL: [8, 8] as [number, number], elL: 15, shR: [8, 8] as [number, number], elR: 15 };
const rel = (keys: Key3[], t0: number): Key3[] => keys.map(([t, p, e]) => [t - t0, p, e]);
const TW = { x: -0.45, z: 1.1 };

// 1-2: Alfie at his front door opens the bill; the red tower of £100 blocks rises to £2,392
const alfDoor = (t0: number, loop = false) => actor('lead', rel([
  [t0, { x: 0.55, z: 1.3, ry: -0.25, face: 'neutral', ...ARMS, shR: [55, 10], elR: 70, handR: 'open' }],
  [t0 + 0.6, { shL: [50, 10], elL: 65 }],
  ...(loop ? [] : [
    [T_BILL, { face: 'shock', headTurn: -30, headNod: -16, turnY: -0.35 }, 'out'],
    [S(2) + 0.2, { face: 'disbelief', headTurn: -18, headNod: -10, shL: [60, 30], elL: 120, handL: 'open' }],
    [S(2) + 0.9, { headTurn: -34, face: 'worried' }], [S(2) + 1.6, { headTurn: -10, face: 'disbelief', shrug: 0.5 }],
  ] as Key3[]),
], t0), { heldR: () => <group position={[0, 0.02, 0.05]}><Bill amt="£2,392" year="2026" /></group> });
const shotA: Shot = {
  id: 'door', t0: 0, t1: R1,
  cam: [[0, cam([0.3, 1.5, 6.4], [0.05, 1.35, 1.0], 46)], [R1, cam([0.3, 1.5, 5.9], [0.05, 1.35, 1.0], 46), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.15} /><Tower ts={c.t} t0={T_BILL - 0.9} gap={0.04} total={2392} c={RED} x={TW.x} z={TW.z} label="a" year="2026" /></group>,
  cast: [alfDoor(0)],
  overlay: (c) => <>{c.t > 0.3 && c.t < S(2) ? <Pin c={c} w={[0.6, 2.15, 1.3]} on={0.3} size={50}>COUNCIL TAX BILL</Pin> : null}<Qmarks t={c.t} on={S(2) + 0.3} until={E(2) + 0.1} /></>,
};
const rew1 = rewindShot(shotA, R1, R1 + REWIND);
// 3-5: 1993, black and white: young Nan with her beehive at the same door, a little navy tower of £568
const nan93 = (t0: number): Actor => ({ who: 'nan', look: NAN93, seed: 1.1, keys: rel([
  [t0, { x: 0.35, z: 1.25, ry: -0.2, face: 'neutral', ...ARMS, shR: [55, 10], elR: 70, handR: 'open' }],
  [T_568, { face: 'happy', headTurn: -20, turnY: -0.25 }, 'out'],
  [S(4), { face: 'happy', headTurn: -6, headNod: 6, shL: [70, 30], elL: 60, handL: 'open', bounce: 0.02 }, 'back'],
  [S(4) + 0.6, { headTilt: 10 }], [E(4), { headTilt: -6, face: 'warm' }],
  [S(5), { face: 'warm', headTurn: -26, shL: [8, 8], elL: 15 }],
], t0), heldR: () => <group position={[0, 0.02, 0.05]}><Bill amt="£568" year="1993" old /></group> });
const grandad93 = (t0: number): Actor => ({ who: 'grandad', look: GRANDAD93, seed: 2.7, mute: true, keys: rel([
  [t0, { x: 1.1, z: 1.0, ry: -0.45, face: 'happy', ...ARMS }], [S(4), { face: 'happy', shR: [100, 20], elR: 30, handR: 'open' }, 'back'], [S(5), { shR: [8, 8], elR: 15 }],
], t0) });
const shotB: Shot = {
  id: '1993', t0: R1 + REWIND, t1: T_TODAY - 0.05,
  cam: [[0, cam([0.1, 1.5, 6.2], [0.1, 1.3, 1.0], 50)], [T_568 + 0.5 - (R1 + REWIND), cam([0.1, 1.5, 6.0], [0.1, 1.3, 1.0], 50), 'lin'], [S(4) + 0.4 - (R1 + REWIND), cam([0.45, 1.5, 3.9], [0.45, 1.35, 1.0], 42), 'io'],
    [S(5) - (R1 + REWIND), cam([0.45, 1.5, 3.9], [0.45, 1.35, 1.0], 42)], [S(5) - (R1 + REWIND) + 0.4, cam([0.0, 1.5, 5.6], [-0.1, 1.3, 1.0], 46), 'out']],
  set: (c) => <group><Street t={c.t} night={0.15} era="1988" />
    <Tower ts={c.t} t0={T_568 - 0.3} gap={0.05} total={568} c={NAVY} x={TW.x} z={TW.z} label="b" year="1993" />
    {c.t > T_47 - 0.2 ? <group position={[TW.x + 0.42, 0.1, TW.z + 0.65]} scale={[1, prog(c.t, T_47 - 0.2, T_47 + 0.05, 'back'), 1]}>
      <mesh position={[0, 0.047 / 2 * 1, 0]}><boxGeometry args={[BW * 0.8, 0.047, BW * 0.8]} /><meshStandardMaterial color={GREEN} /></mesh>
      <Tag p={[0, 2.25, 0]} k="m47" big="£47" small="A MONTH" bg={GREEN} s={0.8} /></group> : null}
  </group>,
  cast: [nan93(R1 + REWIND), grandad93(R1 + REWIND)],
  overlay: (c) => c.t < S(4) ? <Pin c={c} w={[0.3, 2.55, 1.0]} on={at(3, 'started') - 0.5} size={52} bg="#EFE3C4">COUNCIL TAX STARTS · 1993</Pin> : null,
};
// 6-8: FF back to today: Alfie, £199 a month; then the two towers side by side, 4.2x
const shotC: Shot = {
  id: 'today', t0: T_TODAY - 0.05, t1: S(8) - 0.05,
  cam: [[0, cam([-0.1, 1.5, 5.4], [-0.1, 1.35, 1.0], 52)], [T_FOUR - T_TODAY - 0.3, cam([-0.1, 1.5, 5.2], [-0.1, 1.35, 1.0], 52), 'lin'], [T_FOUR - T_TODAY + 0.2, cam([-0.1, 1.6, 7.0], [-0.1, 1.45, 1.0], 48), 'out']],
  set: (c) => <group><Street t={c.t} night={0.15} />
    <Tower ts={99} t0={0} gap={0.05} total={568} c={NAVY} x={TW.x - 0.4} z={TW.z} label="b" year="1993" />
    <Tower ts={c.t} t0={T_FOUR - 0.6} gap={0.025} total={2392} c={RED} x={TW.x + 0.35} z={TW.z} label="c" year="2026" />
    {c.t > T_199 - 0.25 && c.t < T_FOUR - 0.4 ? <group position={[TW.x + 0.45, 0.1, TW.z + 0.5]} scale={[1, prog(c.t, T_199 - 0.25, T_199 + 0.05, 'back'), 1]}>
      <mesh position={[0, 0.0995, 0]}><boxGeometry args={[BW * 0.8, 0.199, BW * 0.8]} /><meshStandardMaterial color={GREEN} /></mesh>
      <Tag p={[0, 2.25, 0]} k="m199" big="£199" small="A MONTH" bg={GREEN} s={0.8} /></group> : null}
  </group>,
  cast: [actor('lead', rel([[T_TODAY - 0.05, { x: 0.8, z: 1.4, ry: -0.3, face: 'neutral', ...ARMS, headTurn: -20 }], [T_199, { face: 'disbelief', headTurn: -28, headNod: -6 }], [T_FOUR, { face: 'shock', headTurn: -34, headNod: -20 }, 'out']], T_TODAY - 0.05))],
  overlay: (c) => <Pin c={c} w={[TW.x - 0.1, 3.35, TW.z]} on={T_FOUR} size={90}>4.2×</Pin>,
};
const shotD: Shot = {   // 8: "Four times?!"
  id: 'shock', t0: S(8) - 0.05, t1: S(9) - 0.05,
  cam: [[0, cam([0.85, 1.62, 2.6], [0.8, 1.52, 1.4], 36)], [E(8) - S(8) + 0.3, cam([0.85, 1.6, 2.35], [0.8, 1.52, 1.4], 36), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.15} /><Tower ts={99} t0={0} gap={0.05} total={2392} c={RED} x={TW.x + 0.35} z={TW.z} label="c" year="2026" /></group>,
  cast: [actor('lead', [[0, { x: 0.8, z: 1.4, ry: -0.15, face: 'shock', shL: [60, 30], elL: 110, shR: [60, 30], elR: 110, handL: 'open', handR: 'open', headNod: -8, spine: -8 }], [0.4, { headTilt: 8 }], [0.9, { headTilt: -6 }]])],
};
// 9-11: the year-by-year bars along the street; 2003 jumps (rewind, B&W, teen Alfie and Mate); this year's +£111
const SERIES = [568, 580, 609, 646, 688, 747, 798, 847, 901, 976, 1102, 1167, 1214, 1268, 1321, 1373, 1414, 1439, 1439, 1444, 1456, 1468, 1484, 1530, 1591, 1671, 1750, 1818, 1898, 1966, 2065, 2171, 2280, 2392];
const BX0 = -1.5, BDX = 0.075, BAR_H = 1 / 1000, BZ = 1.0;
const barX = (i: number) => BX0 + i * BDX;
const Bars: React.FC<{ t: number; grow0: number; hi03?: number; add111?: number }> = ({ t, grow0, hi03, add111 }) => <group>
  {SERIES.map((v, i) => {
    const u = prog(t, grow0 + i * 0.045, grow0 + i * 0.045 + 0.25, 'out'); if (u < 0.05) return null;
    const last = i === SERIES.length - 1, base = last && add111 !== undefined ? 2280 : v;
    const jump = i === 10 && hi03 !== undefined ? 976 + (1102 - 976) * prog(t, hi03, hi03 + 0.35, 'back') : base;
    const h = (i === 10 && hi03 !== undefined ? jump : base) * BAR_H * u;
    const glow = i === 10 && hi03 !== undefined && t > hi03;
    return <group key={i} position={[barX(i), 0.1, BZ]}>
      <mesh position={[0, h / 2, 0]} castShadow><boxGeometry args={[0.062, h, 0.062]} /><meshStandardMaterial color={glow ? GOLD : i === 0 ? NAVY : last ? RED : '#7A8AA8'} emissive={glow ? '#FFB000' : '#000'} emissiveIntensity={glow ? 0.5 : 0} roughness={0.5} /></mesh>
      {last && add111 !== undefined && t > add111 - 0.3 ? <mesh position={[0, h + 0.111 / 2 + (1 - prog(t, add111 - 0.3, add111, 'in')) * 1.2, 0]}><boxGeometry args={[0.062, 0.111, 0.062]} /><meshStandardMaterial color={GOLD} emissive="#FFB000" emissiveIntensity={0.5} /></mesh> : null}
    </group>;
  })}
  <mesh position={[barX(16.5), 0.105, BZ + 0.09]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[BDX * 35, 0.03]} /><meshBasicMaterial color="#222" /></mesh>
</group>;
const BarLabels: React.FC<{ c: Ctx; past?: boolean }> = ({ c }) => <>
  {[[0, '1993'], [10, '2003'], [33, '2026']].map(([i, y]) => { const [x, yy] = c.proj([barX(i as number), 0.02, BZ + 0.15]); return <div key={y} style={{ position: 'absolute', left: x, top: yy + 10, transform: 'translateX(-50%)', fontFamily: 'Inter', fontWeight: 900, fontSize: 40, color: '#fff', textShadow: '3px 3px 0 #000' }}>{y}</div>; })}
</>;
const shotE: Shot = {
  id: 'bars', t0: S(9) - 0.05, t1: R2,
  cam: [[0, cam([-1.3, 1.0, 3.6], [-1.3, 0.75, BZ], 48)], [R2 - S(9), cam([-0.15, 1.45, 6.8], [-0.15, 1.2, BZ], 50), 'io']],
  set: (c) => <group><Street t={c.t} night={0.15} /><Bars t={c.t} grow0={S(9)} /></group>,
  cast: [actor('lead', [[0, { x: 1.15, z: 1.7, ry: -0.5, face: 'worried', ...ARMS, headTurn: -20 }], [T_JUMP - S(9), { face: 'shock', headNod: -14 }, 'out']])],
  overlay: (c) => <BarLabels c={c} />,
};
const rew2 = rewindShot(shotE, R2, R2 + REWIND);
const shotF: Shot = {
  id: '2003', t0: R2 + REWIND, t1: T_THIS - 0.05,
  cam: [[0, cam([-0.72, 1.35, 4.5], [-0.72, 1.15, BZ], 50)], [T_THIS - R2 - REWIND, cam([-0.72, 1.35, 4.3], [-0.72, 1.15, BZ], 50), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.15} /><Bars t={c.t} grow0={-99} hi03={T_13 - 0.25} /></group>,
  cast: [
    actor('lead', rel([[R2 + REWIND, { x: -0.25, z: 1.35, ry: -0.35, face: 'happy', ...ARMS, headTurn: -15 }], [T_13, { face: 'shock', headTurn: -30, headNod: -18, shL: [60, 30], elL: 110, handL: 'open' }, 'out']], R2 + REWIND), { look: ALFIE03 }),
    { who: 'mate', look: MATE03, seed: 2.2, mute: true, keys: rel([[R2 + REWIND, { x: -1.25, z: 1.35, ry: 0.35, face: 'happy', ...ARMS, headTurn: 15 }], [T_13, { face: 'shock', headTurn: 28, headNod: -18, shR: [60, 30], elR: 110, handR: 'open' }, 'out']], R2 + REWIND) },
  ],
  overlay: (c) => <BarLabels c={c} />,
  pop: (c: Ctx) => <Pin c={c} w={[barX(10), 1.55, BZ]} on={T_13 - 0.1} size={80} bg={RED}>+12.9%</Pin>,
} as Shot;
const shotG: Shot = {   // 11: back to today, +£111 lands on this year's bar
  id: '111', t0: T_THIS - 0.05, t1: S(12) - 0.05,
  cam: [[0, cam([0.45, 1.65, 4.6], [0.55, 1.55, BZ], 46)], [S(12) - T_THIS, cam([0.5, 1.65, 4.3], [0.55, 1.6, BZ], 46), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.15} /><Bars t={c.t} grow0={-99} add111={T_111} /></group>,
  cast: [actor('lead', [[0, { x: 1.1, z: 1.7, ry: -0.5, face: 'worried', ...ARMS, headTurn: -25 }], [T_111 - T_THIS, { face: 'shock', headNod: -24, headTurn: -30 }, 'out']])],
  overlay: (c) => <><BarLabels c={c} /><Pin c={c} w={[barX(33) - 0.35, 2.85, BZ]} on={T_111} size={72} bg={RED}>+£111</Pin></>,
};
// 12: the wallet empties into the council tax tower before he buys a thing
const shotH: Shot = {
  id: 'wallet', t0: S(12) - 0.05, t1: S(13) - 0.05,
  cam: [[0, cam([0.35, 1.5, 4.9], [0.1, 1.4, 1.1], 46)], [S(13) - S(12), cam([0.35, 1.5, 4.5], [0.1, 1.4, 1.1], 46), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.15} /><Tower ts={99} t0={0} gap={0.05} total={2392} c={RED} x={TW.x} z={TW.z} label="a" year="2026" />
    {Array.from({ length: 12 }).map((_, i) => { const t0 = S(12) + 0.2 + i * 0.16, u = prog(c.t, t0, t0 + 0.8, 'io'); return c.t > t0 && u < 1 ? <FallingNote key={i} from={[0.42, 1.1, 1.55]} to={[TW.x + ((i % 3) - 1) * 0.1, 2.55, TW.z]} u={u} spin={1 + (i % 3)} s={2} /> : null; })}
  </group>,
  cast: [actor('lead', [[0, { x: 0.55, z: 1.35, ry: -0.3, face: 'worried', ...ARMS, shR: [55, 10], elR: 95, headNod: 14 }], [E(12) - S(12) - 0.6, { face: 'sad', shrug: 0.5 }]],
    { heldR: (ts) => <group scale={2.2} position={[0, 0.05, 0.08]}><Wallet open={prog(ts, 0.05, 0.4, 'out')} /></group> })],
  overlay: (c) => <Pin c={c} w={[0.55, 0.45, 1.35]} on={E(12) - 0.9} size={56} bg="#2A2A30">WALLET: EMPTY</Pin>,
};
// 13: Mate, arms out: what do I get?
const shotI: Shot = {
  id: 'mate', t0: S(13) - 0.05, t1: S(14) - 0.05,
  cam: [[0, cam([-0.1, 1.55, 3.4], [-0.2, 1.4, 1.2], 40)], [S(14) - S(13), cam([-0.1, 1.55, 3.15], [-0.2, 1.4, 1.2], 40), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.15} /></group>,
  cast: [{ who: 'mate', seed: 2.2, keys: [[0, { x: -0.2, z: 1.2, ry: 0.05, face: 'disbelief', ...ARMS }], [0.35, { shL: [40, 50], elL: 40, shR: [40, 50], elR: 40, handL: 'open', handR: 'open', shrug: 0.8, headTilt: 10 }, 'back'], [1.2, { headTilt: -8, face: 'angry' }]] }],
};
// 14: bins, roads, street lights and care: each one pops as it is said
const shotJ: Shot = {
  id: 'services', t0: S(14) - 0.05, t1: S(15) - 0.05,
  cam: [[0, cam([0.8, 1.9, 8.4], [0.8, 1.6, 1.4], 55)], [S(15) - S(14), cam([0.8, 1.85, 7.9], [0.8, 1.6, 1.4], 55), 'lin']],
  set: (c) => { const lamp = c.t > T_LIGHTS ? 1 : 0;
    return <group><Street t={c.t} night={0.15 + 0.4 * lamp} />
      {[0, 1, 2].map((i) => <group key={i} position={[-0.8 + i * 0.62, 0.1, 1.25]} scale={c.t > T_BINS - 0.15 ? 1 + 0.15 * Math.exp(-(c.t - T_BINS) * 5) * Math.sin((c.t - T_BINS) * 20) : 1}><WheelieBin c={['#2E2E33', '#2F6B4F', '#3A5FA8'][i]} lid={prog(c.t, T_BINS, T_BINS + 0.3, 'back') * 0.6} /></group>)}
      {c.t > T_ROADS - 0.1 ? [0, 1, 2, 3].map((i) => <mesh key={i} position={[-0.9 + i * 1.2, 0.012, 3.4]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[0.9 * prog(c.t, T_ROADS - 0.1 + i * 0.08, T_ROADS + 0.15 + i * 0.08), 0.16]} /><meshBasicMaterial color="#FFFFFF" /></mesh>) : null}
      {c.t > T_CARE - 0.3 ? <group position={[2.3, 0.1, 1.6]}><WalkingFrame /></group> : null}
      <group position={[1.15, 0, 2.0]}><mesh position={[0, 2.0, 0]}><cylinderGeometry args={[0.05, 0.06, 4.0, 12]} /><meshStandardMaterial color="#2B2F36" /></mesh>
        <mesh position={[0, 4.0, 0.2]}><boxGeometry args={[0.22, 0.1, 0.5]} /><meshStandardMaterial color="#2B2F36" /></mesh>
        <mesh position={[0, 3.93, 0.36]}><sphereGeometry args={[0.12, 12, 8]} /><meshStandardMaterial color="#FFE3A8" emissive="#FFC864" emissiveIntensity={lamp ? 2.5 : 0.2} /></mesh>
        {lamp ? <pointLight position={[0, 3.7, 0.5]} intensity={5} distance={6} color="#FFC864" /> : null}</group>
    </group>; },
  cast: [
    { who: 'oldman', look: OLDMAN, seed: 4.4, mute: true, keys: [[0, { x: 2.3, z: 1.3, ry: -0.2, vis: 0, face: 'warm', shL: [40, 10], elL: 40, shR: [40, 10], elR: 40, handL: 'fist', handR: 'fist' }], [T_CARE - 0.3 - (S(14) - 0.05), { vis: 1 }], [T_CARE - (S(14) - 0.05) + 0.4, { face: 'happy' }]] },
    { who: 'carer', look: CARER, seed: 5.5, mute: true, keys: [[0, { x: 1.7, z: 1.4, ry: 0.5, vis: 0, face: 'happy', shR: [50, 20], elR: 40, handR: 'open', shL: [8, 8], elL: 15 }], [T_CARE - 0.3 - (S(14) - 0.05), { vis: 1 }]] },
  ],
  overlay: (c) => <>
    <Pin c={c} w={[-0.18, 0.45, 1.65]} on={T_BINS} size={58}>BINS</Pin>
    <Pin c={c} w={[0.3, 0.25, 3.4]} on={T_ROADS} size={58}>ROADS</Pin>
    <Pin c={c} w={[1.15, 4.35, 2.0]} on={T_LIGHTS} size={58}>STREET LIGHTS</Pin>
    <Pin c={c} w={[2.0, 2.15, 1.35]} on={T_CARE} size={58} bg={RED}>CARE {c.t > T_35 - 0.05 ? '£35' : ''}</Pin>
  </>,
};
// 15-16: Nan pays in cash at the post office; share sheet picks Nan; follow pop; then her grudge and the 1993 bill
const PO: React.FC<{ t: number }> = ({ t }) => {
  const sign = textTexture('posign', { w: 512, h: 128, bg: '#C3191F', lines: [{ text: 'POST OFFICE', x: 256, y: 72, size: 76, color: '#FFD45A', weight: 900 }] });
  return <group><CornerShop t={t} /><mesh position={[-0.6, 2.55, -0.92]}><planeGeometry args={[2.3, 0.6]} /><meshStandardMaterial color="#E9DFC9" /></mesh>
    <mesh position={[1.15, 2.2, -0.45]} rotation={[0, -0.4, 0]}><planeGeometry args={[1.3, 0.34]} /><meshStandardMaterial map={sign} emissive="#ffffff" emissiveMap={sign} emissiveIntensity={0.3} /></mesh></group>;
};
const nanPO = (t0: number, grudge: boolean): Actor => ({ who: 'nan', seed: 1.1, keys: grudge
  ? [[0, { x: 1.05, z: 1.35, ry: 0.2, face: 'angry', ...ARMS, shL: [30, -6], elL: 100, twL: 70, handL: 'fist', shR: [55, 10], elR: 95, handR: 'open' }], [0.5, { headTurn: 14 }], [1.2, { headTurn: -10 }], [T_CLASSIC - t0, { face: 'smug', headTilt: 10 }]]
  : [[0, { x: 1.2, z: 1.3, ry: 0.9, face: 'neutral', ...ARMS, shR: [70, 10], elR: 40, handR: 'open' }], [0.8, { shR: [80, 10], elR: 25 }], [1.6, { shR: [70, 10], elR: 40 }], [2.6, { face: 'smug', shR: [8, 8], elR: 15 }]],
  heldR: (ts) => grudge ? <group position={[0, 0.06, 0.08]}><Bill amt="£568" year="1993" old s={2.4} /></group> : ts < 2.4 ? <group scale={2}><Cash /></group> : null });
const shotK: Shot = {
  id: 'post', t0: S(15) - 0.05, t1: S(16) - 0.05,
  cam: [[0, cam([2.9, 1.55, 3.9], [1.4, 1.15, 0.8], 42)], [S(16) - S(15), cam([2.8, 1.55, 3.6], [1.4, 1.15, 0.8], 42), 'lin']],
  set: (c) => <group><PO t={c.t} /></group>,
  cast: [nanPO(S(15) - 0.05, false), { who: 'clerk', look: CLERK, seed: 3.3, mute: true, keys: [[0, { x: 1.85, z: 0.05, ry: -0.5, face: 'happy', ...ARMS, shL: [60, 10], elL: 50, handL: 'open' }]] }],
  overlay: (c) => <><ShareSheet t={c.t} at={S(15) + 0.15} pick={T_NAN} /><FollowPop t={c.t} at={T_FOLLOW} /></>,
};
const shotL: Shot = {
  id: 'grudge', t0: S(16) - 0.05, t1: S(17) - 0.05,
  cam: [[0, cam([1.05, 1.25, 3.5], [1.05, 0.98, 1.35], 40)], [S(17) - S(16), cam([1.05, 1.25, 3.25], [1.05, 0.98, 1.35], 40), 'lin']],
  set: (c) => <group><PO t={c.t} /></group>,
  cast: [nanPO(S(16) - 0.05, true)],
  overlay: (c) => <Emoji t={c.t} at={T_CLASSIC} e="😤" />,
};
// 17: the tease: a £1 coin spins on the table
const Coin: React.FC<{ spin: number }> = ({ spin }) => <group rotation={[0, spin, 0]}>
  <mesh rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.12, 0.12, 0.02, 12]} /><meshStandardMaterial color="#D8B45A" metalness={0.85} roughness={0.25} /></mesh>
  {[1, -1].map((s) => <mesh key={s} position={[0, 0, s * 0.0105]} rotation={[0, s > 0 ? 0 : PI, 0]}><planeGeometry args={[0.16, 0.16]} /><meshBasicMaterial map={textTexture('coin1', { w: 128, h: 128, bg: '#D8B45A', lines: [{ text: '£1', x: 64, y: 82, size: 64, color: '#6A4E1A', weight: 900 }] })} transparent opacity={0.95} /></mesh>)}
</group>;
const shotM: Shot = {
  id: 'tease', t0: S(17) - 0.05, t1: S(18) - 0.05,
  cam: [[0, cam([0, 0.32, 0.9], [0, 0.14, 0], 40)], [S(18) - S(17), cam([0, 0.3, 0.75], [0, 0.14, 0], 40), 'lin']],
  set: (c) => <group><Tabletop t={c.t} /><group position={[0, 0.14, 0]}><Coin spin={c.ts * 9} /></group></group>,
  cast: [],
  overlay: (c) => <div style={{ position: 'absolute', top: 300, left: 0, right: 0, textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 76, color: '#fff', textShadow: '5px 5px 0 #000', opacity: prog(c.ts, 0.1, 0.4) }}>NEXT: £1 IN YOUR<br />BIRTH YEAR?</div>,
};
// 18: back at the door, the bill again; the tower starts to rise (loops to line 1)
const shotN: Shot = {
  id: 'loop', t0: S(18) - 0.05, t1: TOTAL + 1,
  cam: [[0, cam([0.3, 1.5, 6.4], [0.05, 1.35, 1.0], 46)], [3, cam([0.3, 1.5, 6.0], [0.05, 1.35, 1.0], 46), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.15} /><Tower ts={c.ts} t0={0.6} gap={0.06} total={2392} c={RED} x={TW.x} z={TW.z} label="a" year="2026" tagOn={false} /></group>,
  cast: [alfDoor(0, true)],
};

const SHOTS = timeTravel([shotA, rew1, shotB, shotC, shotD, shotE, rew2, shotF, shotG, shotH, shotI, shotJ, shotK, shotL, shotM, shotN],
  [[R1, T_TODAY], [R2, T_THIS]]);
export const ep27 = makeEpisode3({ id: 'ep27', shots: SHOTS, words: W, total: TOTAL, caps: 'centre' });
export const EP27_TIMES = { R1, R2, T_93, T_03, T_TODAY, T_THIS };

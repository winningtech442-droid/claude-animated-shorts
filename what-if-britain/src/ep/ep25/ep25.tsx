// What If Britain EP25 "Ticket Minutes" (24 Dec 2026). Narrator-led; 3D charts built on an original station platform.
// Facts (src/episodes/ep25/facts.md): ORR Table 7180 fares index (1995=100), all tickets 1997 105.2 -> 2026 296.5
// (a £10 ticket -> £28.18); regulated standard 105.3 -> 257.0 (x2.44); first class unregulated 104.9 -> 420.4 (x4.01).
// ONS ASHE Table 2 median full-time hourly pay excl. overtime: April 1997 £7.83, April 2026 £20.81 (x2.66).
// Minutes of work: 10/7.83*60 = 76.6 (77); 28.18/20.81*60 = 81.3 (81).
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep25/words.json';
import lines from '../../episodes/ep25/lines.json';
import { cam, Shot, Actor, Key3, prog, lerp, clamp } from '../kit3';
import { makeEpisodeTT } from './kit25';
import { PastRange, pastStart, FF_LEN, Moustache, FlatCap, BigGlasses, Beehive, Curtains } from './timeTravel';
import { Street } from '../../worlds/outdoor';
import { textTexture } from '../../kit/text';
import { Look } from '../../cast/Person';
import { CAST } from '../../cast/cast';

const PI = Math.PI;
type WW = { text: string; start: number; end: number; speaker: string; line: number };
const W = (words as unknown as WW[]).map((w) => ({ ...w, speaker: w.speaker === 'michael' ? 'narrator' : w.speaker }));
const LN = lines as unknown as { i: number; start: number; end: number }[];
const S = (n: number) => LN[n - 1].start, E = (n: number) => LN[n - 1].end;
const at = (line: number, txt: string) => {
  const w = W.find((x) => x.line === line && x.text.replace(/\*/g, '').replace(/[.,?!:]+$/, '').toLowerCase().startsWith(txt.toLowerCase()));
  if (!w) throw new Error(`no word ${txt} in line ${line}`); return w.start;
};
const NL = LN.length;
const TOTAL = E(NL) + 0.15;
const NAVY = '#12264D', RED = '#C8102E', CREAM = '#F4EAD5', GOLD = '#FFD400', GREEN = '#2F6B4F', ORANGE = '#E8731C', PURPLE = '#5B2A86';

// ---------- the time travel: 1997 (lines 3-5) and Nan's "in my day" (line 14) ----------
const T97 = at(3, '1997'), T_TODAY = at(6, 'today') - 0.12;
const T_DAY = at(14, 'In'), T_BACK = S(15) - 0.05;
const PAST: PastRange[] = [[T97, T_TODAY, 'rewind'], [T_DAY, T_BACK, 'rewind']];
const P97 = pastStart(T97), PDAY = pastStart(T_DAY);

// ---------- looks ----------
const ALFIE97: Look = { ...CAST.lead, name: 'Alfie 1997', jacket: '#6B4A2E', jacketTrim: '#4E3520', collar: 'cardigan', pin: false,
  headExtra: <><Moustache /><FlatCap /><BigGlasses /></> };
const MATE97: Look = { ...CAST.mate, name: 'Mate 1997', jacket: '#1FA39A', jacketTrim: '#7B2FA8', top: '#F2D21B', legs: '#5A2A8A', collar: 'harrington', headExtra: <Curtains /> };
const NAN_YOUNG: Look = { ...CAST.nan, name: 'Young Nan', hair: '#7A4E2C', hairStyle: 'bald', stoop: 0.05, height: 1.62, glasses: false, jacket: '#2E7D9A', jacketTrim: '#245E74',
  headExtra: <Beehive /> };
const COMMUTER: Look = { name: 'Commuter', skin: '#B98563', skinShade: '#A4714F', hair: '#1D1612', hairStyle: 'bun', eyes: '#3A2A20',
  jacket: '#3C5A78', jacketTrim: '#2C4458', top: '#F2EEE6', legs: '#2A2E36', shoes: '#1A1A1A', sole: '#111', height: 1.7, build: 0.95, collar: 'suit' };
const SHOWOFF: Look = { name: 'Show-off', skin: '#F0C7A8', skinShade: '#DDB094', hair: '#C9A14A', hairStyle: 'quiff', eyes: '#3E5A6A',
  jacket: '#E8E2D0', jacketTrim: '#C9A44A', top: '#7A1E3A', legs: '#E8E2D0', shoes: '#7A4A2A', sole: '#4A2A1A', height: 1.8, build: 1, collar: 'suit', glasses: true };
const WORKER: Look = { name: 'Worker', skin: '#E0B08E', skinShade: '#CA9A78', hair: '#5A3E28', hairStyle: 'crop', eyes: '#3E5A6A',
  jacket: '#F2C200', jacketTrim: '#C8C8C8', top: '#3B4A63', legs: '#2E3A55', shoes: '#3A2C22', sole: '#2A201A', height: 1.78, build: 1.08, collar: 'hoodie' };

// ---------- the station (original set): platform, yellow line, track, canopy, departure board, ticket machine ----------
const boardTex = (key: string, rows: [string, string, string][], head = 'DEPARTURES') => textTexture(key, { w: 512, h: 256, bg: '#0E0F14', lines: [
  { text: head, x: 256, y: 30, size: 30, color: '#FFB300', weight: 900 },
  ...rows.flatMap(([a, b, c], i) => [
    { text: a, x: 30, y: 82 + i * 56, size: 32, color: '#FFB300', weight: 800, align: 'left' as const, font: 'JetBrains Mono' as const },
    { text: b, x: 130, y: 82 + i * 56, size: 32, color: '#FFB300', weight: 800, align: 'left' as const },
    { text: c, x: 490, y: 82 + i * 56, size: 32, color: c === 'DELAYED' ? '#FF4A3A' : '#FFB300', weight: 900, align: 'right' as const },
  ])] });
const Machine: React.FC<{ screen?: string }> = ({ screen = 'TICKETS' }) => (
  <group>
    <mesh position={[0, 0.85, 0]} castShadow><boxGeometry args={[0.7, 1.7, 0.45]} /><meshStandardMaterial color="#C8102E" roughness={0.5} /></mesh>
    <mesh position={[0, 1.25, 0.228]}><planeGeometry args={[0.5, 0.34]} /><meshBasicMaterial map={textTexture(`scr${screen}`, { w: 256, h: 176, bg: '#103A6A', lines: [{ text: screen, x: 128, y: 88, size: 40, color: '#FFFFFF', weight: 900 }] })} toneMapped={false} /></mesh>
    <mesh position={[0, 0.86, 0.23]}><boxGeometry args={[0.3, 0.12, 0.02]} /><meshStandardMaterial color="#222" /></mesh>
    <mesh position={[0, 1.6, 0.23]}><planeGeometry args={[0.6, 0.12]} /><meshBasicMaterial map={textTexture('mchead', { w: 256, h: 52, bg: '#FFFFFF', lines: [{ text: 'TICKETS', x: 128, y: 27, size: 38, color: RED, weight: 900 }] })} /></mesh>
  </group>
);
const Bench: React.FC = () => (
  <group>
    {[-0.55, 0.55].map((x) => <mesh key={x} position={[x, 0.22, 0]}><boxGeometry args={[0.06, 0.44, 0.4]} /><meshStandardMaterial color="#333" /></mesh>)}
    <mesh position={[0, 0.45, 0]}><boxGeometry args={[1.3, 0.05, 0.42]} /><meshStandardMaterial color="#2F6B4F" /></mesh>
    <mesh position={[0, 0.72, -0.19]}><boxGeometry args={[1.3, 0.4, 0.04]} /><meshStandardMaterial color="#2F6B4F" /></mesh>
  </group>
);
const Carriage: React.FC<{ len: number; c: string; label?: string }> = ({ len, c, label }) => (
  <group>
    <mesh position={[0, 0.95, 0]} castShadow><boxGeometry args={[len, 1.5, 1.2]} /><meshStandardMaterial color={c} roughness={0.45} /></mesh>
    <mesh position={[0, 1.15, 0.605]}><planeGeometry args={[len * 0.92, 0.42]} /><meshStandardMaterial color="#1A2430" roughness={0.15} metalness={0.3} /></mesh>
    <mesh position={[0, 0.42, 0.605]}><planeGeometry args={[len, 0.12]} /><meshStandardMaterial color={GOLD} /></mesh>
    {label ? <mesh position={[0, 0.7, 0.607]}><planeGeometry args={[Math.min(len * 0.9, 1.6), 0.24]} /><meshBasicMaterial map={textTexture(`car${label}`, { w: 512, h: 76, bg: c, lines: [{ text: label, x: 256, y: 40, size: 56, color: '#FFFFFF', weight: 900 }] })} toneMapped={false} /></mesh> : null}
    {[-0.35, 0.35].map((dx) => <mesh key={dx} position={[len / 2 - 0.5 + dx, 0.18, 0.5]} rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.16, 0.16, 0.1, 18]} /><meshStandardMaterial color="#222" /></mesh>)}
  </group>
);
const Station: React.FC<{ t: number; past?: boolean; board?: [string, string, string][]; machine?: string; noMachine?: boolean; mx?: number }> = ({ t, past = false, board, machine, noMachine, mx = -1.15 }) => (
  <group>
    <ambientLight intensity={0.6} color="#EAF0FF" />
    <directionalLight position={[3, 6, 5]} intensity={1.7} color="#FFF1DC" castShadow />
    <pointLight position={[0, 3.0, 1]} intensity={6} distance={9} color="#FFF4E0" />
    <color attach="background" args={[past ? '#8C8A84' : '#9CC4E8']} />
    <fog attach="fog" args={[past ? '#8C8A84' : '#9CC4E8', 12, 30]} />
    {/* platform, edge, yellow line */}
    <mesh position={[0, -0.05, 0.5]} receiveShadow><boxGeometry args={[16, 0.1, 6]} /><meshStandardMaterial color="#9A968E" roughness={0.9} /></mesh>
    <mesh position={[0, 0.003, 3.1]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[16, 0.12]} /><meshStandardMaterial color={GOLD} /></mesh>
    <mesh position={[0, -0.6, 4.6]}><boxGeometry args={[16, 0.1, 3]} /><meshStandardMaterial color="#5A534A" /></mesh>
    {[4.0, 5.2].map((z) => <mesh key={z} position={[0, -0.5, z]}><boxGeometry args={[16, 0.08, 0.08]} /><meshStandardMaterial color="#8A8F96" metalness={0.7} roughness={0.3} /></mesh>)}
    {/* back wall (brick) and canopy */}
    <mesh position={[0, 2, -2.4]}><planeGeometry args={[16, 4.4]} /><meshStandardMaterial color={past ? '#7E5A48' : '#9A5A44'} roughness={0.95} /></mesh>
    {Array.from({ length: 14 }).map((_, i) => <mesh key={i} position={[0, 0.3 + i * 0.3, -2.39]}><planeGeometry args={[16, 0.012]} /><meshBasicMaterial color="#6E3E2E" /></mesh>)}
    <mesh position={[0, 3.6, 0.4]}><boxGeometry args={[16, 0.08, 5.2]} /><meshStandardMaterial color="#E8E4DA" /></mesh>
    {[-4.5, -1.5, 1.5, 4.5].map((x) => <mesh key={x} position={[x, 1.8, 2.4]}><cylinderGeometry args={[0.07, 0.07, 3.6, 12]} /><meshStandardMaterial color="#2E4A3A" /></mesh>)}
    {/* departure board */}
    <group position={[-1.9, 2.75, -2.3]}>
      <mesh><boxGeometry args={[1.7, 0.9, 0.08]} /><meshStandardMaterial color="#222" /></mesh>
      <mesh position={[0, 0, 0.045]}><planeGeometry args={[1.6, 0.8]} /><meshBasicMaterial map={boardTex(`board${past}${JSON.stringify(board)}`, board ?? (past ? [['0815', 'LONDON', 'ON TIME'], ['0832', 'LEEDS', 'ON TIME'], ['0840', 'BRISTOL', 'DELAYED']] : [['08:15', 'LONDON', 'ON TIME'], ['08:32', 'LEEDS', 'ON TIME'], ['08:40', 'BRISTOL', 'DELAYED']]), past ? 'DEPARTURES 1997' : 'DEPARTURES')} toneMapped={false} /></mesh>
    </group>
    {/* platform clock */}
    <group position={[1.9, 2.9, -2.3]}>
      <mesh rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.32, 0.32, 0.06, 32]} /><meshStandardMaterial color="#F4F2EC" /></mesh>
      <mesh position={[0, 0, 0.035]} rotation={[0, 0, -t * 0.4]}><boxGeometry args={[0.02, 0.24, 0.01]} /><meshStandardMaterial color="#111" /></mesh>
      <mesh position={[0, 0, 0.04]} rotation={[0, 0, -t * 4]}><boxGeometry args={[0.014, 0.28, 0.01]} /><meshStandardMaterial color={RED} /></mesh>
    </group>
    {noMachine ? null : <group position={[mx, 0, -1.5]}><Machine screen={machine ?? (past ? 'CASH ONLY' : 'TAP CARD')} /></group>}
    <group position={[3.2, 0, -1.7]}><Bench /></group>
  </group>
);

// ---------- chart props ----------
/** a generic train ticket card (cream with an orange band), standing on its end as a chart bar */
const Ticket: React.FC<{ h: number; w?: number; band?: string; label?: string }> = ({ h, w = 0.7, band = ORANGE, label }) => h < 0.05 ? null : (
  <group>
    <mesh position={[0, h / 2, 0]} castShadow><boxGeometry args={[w, h, 0.05]} /><meshStandardMaterial color="#F6EFDD" roughness={0.7} /></mesh>
    <mesh position={[0, h - Math.min(0.12, h * 0.15), 0.027]}><planeGeometry args={[w, Math.min(0.2, h * 0.25)]} /><meshStandardMaterial color={band} /></mesh>
    {[0.25, 0.45, 0.65].map((k) => h * k > 0.12 ? <mesh key={k} position={[0, h * k, 0.027]}><planeGeometry args={[w * 0.7, 0.02]} /><meshBasicMaterial color="#B9AE95" /></mesh> : null)}
    {label && h > 0.5 ? <mesh position={[0, h * 0.5, 0.028]}><planeGeometry args={[w * 0.8, 0.16]} /><meshBasicMaterial map={textTexture(`tk${label}`, { w: 256, h: 52, bg: '#F6EFDD', lines: [{ text: label, x: 128, y: 28, size: 34, color: '#333', weight: 900 }] })} /></mesh> : null}
  </group>
);
const tag = (key: string, big: string, small: string, bg: string) => textTexture(key, { w: 512, h: 256, bg, lines: [{ text: big, x: 256, y: 116, size: 132, color: '#FFFFFF', weight: 900 }, { text: small, x: 256, y: 214, size: 48, color: CREAM, weight: 800 }] });
const Tag: React.FC<{ p: [number, number, number]; tex: THREE.Texture | null; s?: number }> = ({ p, tex, s = 1 }) => <mesh position={p} scale={s}><planeGeometry args={[0.86, 0.43]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>;
/** ten minutes of work: a block with a clock face; a stack of them is a chart bar (the last one partial) */
const tenTex = (glow: boolean) => textTexture(`tenblk${glow}`, { w: 256, h: 96, bg: glow ? GOLD : GREEN, lines: [{ text: '10 MIN', x: 128, y: 44, size: 46, color: glow ? '#111' : CREAM, weight: 900 }, { text: 'OF WORK', x: 128, y: 82, size: 26, color: glow ? '#111' : CREAM, weight: 700 }] });
const BW_ = 0.62, BH_ = 0.17;
const MinStack: React.FC<{ ts: number; t0: number; mins: number; gap: number; x: number; z: number; label: string; glowFrom?: number; glowAt?: number }> = ({ ts, t0, mins, gap, x, z, label, glowFrom, glowAt }) => {
  const total = mins / 10, n = Math.ceil(total - 1e-6), out = []; let top = 0;
  for (let i = 0; i < n; i++) {
    const fill = Math.min(1, total - i), ti = t0 + i * gap; if (ts < ti) break;
    const u = prog(ts, ti, ti + 0.14, 'in'), h = BH_ * fill;
    const glow = glowFrom !== undefined && glowAt !== undefined && ts > glowAt && i * 10 + 10 * fill > glowFrom;
    out.push(<group key={i} position={[0, i * BH_ + h / 2 + (1 - u) * 2.2, 0]}>
      <mesh castShadow><boxGeometry args={[BW_, h - 0.01, BW_]} /><meshStandardMaterial color={glow ? GOLD : GREEN} roughness={0.5} emissive={glow ? '#FFB000' : '#000'} emissiveIntensity={glow ? 0.5 : 0} /></mesh>
      {fill > 0.6 ? <mesh position={[0, 0, BW_ / 2 + 0.002]}><planeGeometry args={[BW_ * 0.9, (h - 0.01) * 0.9]} /><meshStandardMaterial map={tenTex(glow)} roughness={0.6} /></mesh> : null}
    </group>);
    top = i * BH_ + h * u;
  }
  const cnt = ts < t0 ? 0 : Math.min(mins, Math.round(mins * clamp((ts - t0) / (gap * n))));
  const tx = textTexture(`mt${label}${cnt}`, { w: 512, h: 200, bg: GREEN, lines: [{ text: `${cnt} MIN`, x: 256, y: 106, size: 118, color: '#FFFFFF', weight: 900 }, { text: label, x: 256, y: 180, size: 44, color: CREAM, weight: 800 }] });
  return <group position={[x, 0, z]}>{out}{ts >= t0 ? <mesh position={[0, top + 0.3, 0]}><planeGeometry args={[0.86, 0.34]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh> : null}</group>;
};
const Payslip: React.FC<{ ts: number; t0: number; year: string; amount: string; x: number; y: number; z: number }> = ({ ts, t0, year, amount, x, y, z }) => {
  if (ts < t0 - 0.3) return null;
  const u = prog(ts, t0 - 0.3, t0 + 0.2, 'out'), sw = Math.sin((ts - t0) * 9) * Math.exp(-(ts - t0) * 3) * 0.25;
  const tx = textTexture(`slip${year}`, { w: 512, h: 300, bg: '#F6F1E4', lines: [{ text: `PAYSLIP · ${year}`, x: 256, y: 70, size: 46, color: '#555', weight: 800 }, { text: amount, x: 256, y: 180, size: 120, color: NAVY, weight: 900 }, { text: 'AN HOUR', x: 256, y: 262, size: 46, color: NAVY, weight: 800 }] });
  return <group position={[x, lerp(y + 0.7, y, u), z]} rotation={[0, 0, sw]}><mesh><planeGeometry args={[0.95, 0.56]} /><meshStandardMaterial map={tx} roughness={0.8} side={THREE.DoubleSide} /></mesh></group>;
};
const Card: React.FC = () => <mesh rotation={[0, 0, 0.2]}><boxGeometry args={[0.085, 0.054, 0.004]} /><meshStandardMaterial color="#1E5BC6" roughness={0.4} /></mesh>;
const CashNote: React.FC = () => <mesh rotation={[0, 0, 0.2]}><boxGeometry args={[0.13, 0.065, 0.003]} /><meshStandardMaterial color="#7A5A9A" roughness={0.7} /></mesh>;
const Phone: React.FC = () => (
  <group rotation={[0.1, 0, 0]}>
    <mesh><boxGeometry args={[0.075, 0.15, 0.009]} /><meshStandardMaterial color="#15161A" roughness={0.3} /></mesh>
    <mesh position={[0, 0, 0.005]}><planeGeometry args={[0.066, 0.14]} /><meshStandardMaterial color="#9FD0FF" emissive="#6FA8E0" emissiveIntensity={0.7} /></mesh>
  </group>
);
const SeasonCard: React.FC = () => <group rotation={[0, 0, 0.15]}>
  <mesh><boxGeometry args={[0.11, 0.07, 0.004]} /><meshStandardMaterial color="#F6EFDD" /></mesh>
  <mesh position={[0, 0.022, 0.003]}><planeGeometry args={[0.11, 0.022]} /><meshStandardMaterial color={GREEN} /></mesh>
</group>;
const Glass: React.FC = () => <group><mesh position={[0, 0.06, 0]}><cylinderGeometry args={[0.03, 0.02, 0.12, 16]} /><meshPhysicalMaterial color="#FFF" transparent opacity={0.35} /></mesh><mesh position={[0, 0.075, 0]}><cylinderGeometry args={[0.027, 0.02, 0.07, 16]} /><meshStandardMaterial color="#F2D27A" /></mesh></group>;

const actor = (who: string, keys: Key3[], extra: Partial<Actor> = {}): Actor => ({ who, seed: 0.4, keys, ...extra });
const ARMS = { shL: [8, 8] as [number, number], elL: 15, shR: [8, 8] as [number, number], elR: 15 };
const shift = (a: Actor, d: number): Actor => ({ ...a, keys: a.keys.map(([t, p, e]) => [t - d, p, e]) });

// ---------- timings ----------
const T_PRICE = at(1, '£28.18'), T_EVERY = at(2, 'everything'), T_10 = at(3, '£10'), T_783 = at(4, '£7.83'), T_77 = at(5, '77');
const T_2081 = at(6, '£20.81'), T_81 = at(7, '81');
const T_CAP = at(11, 'capped'), T_SLOW = at(11, 'slower'), T_UNC = at(12, 'uncapped'), T_RAN = at(12, 'ran'), T_FOUR = at(13, 'four');
const T_BOOK = at(15, 'book'), T_OFF = at(15, 'off-peak'), T_SHOW = at(15, 'show-offs'), T_FRIEND = at(16, 'friend'), T_FOLLOW = at(16, 'follow');
const T_LATE = at(17, 'late'), T_NEVER = at(17, 'never');
const H_NOW = 2.0, H_97 = H_NOW * 105.2 / 296.5; // the tickets are drawn to scale: £10 against £28.18
const TK_NOW = { x: 0.75, z: 0.4 }, TK_97 = { x: -0.75, z: 0.4 };

// 1-2: Alfie taps his card at the machine; a giant ticket rises out of the platform, the counter racing to £28.18
const camOpen: Shot['cam'] = [[0, cam([0.1, 1.45, 6.6], [0.05, 1.3, 0.2], 46)], [6, cam([0.1, 1.42, 6.2], [0.05, 1.3, 0.2], 46), 'lin']];
const priceK = (ts: number) => prog(ts, T_PRICE - 0.8, T_PRICE + 0.1, 'out');
const PriceTags: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.1) return null;
  const items = ['🍞', '⛽', '🍺', '💡'];
  return <>{items.map((e, i) => { const k = prog(t, at - 0.1 + i * 0.12, at + 0.15 + i * 0.12, 'back'), y = 520 + (i % 2) * 210, x = 120 + i * 230;
    return <div key={i} style={{ position: 'absolute', left: x, top: y + 680 - 30 * k, transform: `scale(${k})`, background: '#fff', border: '5px solid #111', borderRadius: 26, padding: '12px 20px', fontFamily: 'Inter', fontWeight: 900, fontSize: 64, color: RED, boxShadow: '0 10px 0 rgba(0,0,0,.3)' }}><span style={{ fontFamily: 'Noto Color Emoji' }}>{e}</span> ↑</div>; })}</>;
};
const shotA: Shot = {
  id: 'open', t0: 0, t1: P97, cam: camOpen,
  set: (c) => { const k = priceK(c.ts); return <group><Station t={c.t} />
    <group position={[TK_NOW.x, 0, TK_NOW.z]}><Ticket h={H_NOW * k} label="ANYWHERE" /></group>
    {k > 0.05 ? <Tag p={[TK_NOW.x, H_NOW * k + 0.32, TK_NOW.z]} tex={tag(`tp${Math.round(2818 * k)}`, `£${(28.18 * k).toFixed(2)}`, 'A TICKET · 2026', ORANGE)} /> : null}
  </group>; },
  cast: [actor('lead', [
    [0, { x: -0.55, z: -0.35, ry: -0.75, face: 'happy', ...ARMS, shR: [70, 10], elR: 60, handR: 'open' }],
    [T_PRICE - 0.5, { ry: -0.2, shR: [40, 10], elR: 40 }],
    [T_PRICE, { ry: 0.1, face: 'shock', headTurn: 30, headNod: -20, turnY: 0.3, shR: [10, 8], elR: 15 }, 'out'],
    [S(2) + 0.3, { face: 'disbelief' }],
    [T_EVERY, { face: 'thinking', headTurn: 0, turnY: 0, headNod: 0, shL: [30, 35], elL: 70, shR: [30, 35], elR: 70, shrug: 0.8 }],
    [E(2), { shrug: 0.4 }],
  ], { heldR: (ts) => ts < T_PRICE - 0.5 ? <Card /> : null })],
  overlay: (c) => <PriceTags t={c.t} at={T_EVERY} />,
};
// 3-5 (1997, B&W): the same platform; Alfie with a moustache, flat cap and big glasses buys a £10 ticket with cash;
// Mate in a 90s shell suit (curtains haircut) gets his payslip; the ticket crumbles into 77 minutes of work
const alf97 = (t0: number) => actor('lead', [
  [0, { x: -0.05, z: 1.1, ry: -0.2, face: 'happy', ...ARMS, shR: [60, 10], elR: 70, handR: 'open' }],
  [T_10 - t0, { face: 'happy', headTurn: 25, turnY: 0.2, shR: [80, 10], elR: 40 }, 'out'],
  [T_783 - t0, { headTurn: -30, turnY: -0.2, face: 'neutral', shR: [10, 8], elR: 15 }],
  [T_77 - t0, { headTurn: 20, face: 'thinking' }],
], { look: ALFIE97, heldR: (ts) => ts < T_10 - P97 + 0.6 ? <CashNote /> : null });
const shotB: Shot = {
  id: 'past97', t0: P97, t1: T_TODAY,
  cam: [[0, cam([0, 1.5, 6.9], [0, 1.28, 0.3], 46)], [T_TODAY - P97, cam([0, 1.48, 6.5], [0, 1.28, 0.3], 46), 'lin']],
  set: (c) => { const up = prog(c.t, T_10 - 0.35, T_10 + 0.1, 'back'), crumble = 1 - prog(c.t, T_77 - 0.35, T_77 - 0.05, 'in');
    return <group><Station t={c.t} past />
      {up * crumble > 0.05 ? <group position={[TK_97.x, 0, TK_97.z]} scale={[1, up * crumble, 1]}><Ticket h={H_97} band={NAVY} /></group> : null}
      {up > 0.5 && c.t < T_77 - 0.2 ? <Tag p={[TK_97.x, H_97 * up + 0.32, TK_97.z]} tex={tag('tp97', '£10', 'A TICKET · 1997', NAVY)} /> : null}
      <Payslip ts={c.t} t0={T_783} year="1997" amount="£7.83" x={0.62} y={2.45} z={0.9} />
      <MinStack ts={c.t} t0={T_77 - 0.1} mins={77} gap={0.09} x={TK_97.x} z={TK_97.z} label="1997" />
    </group>; },
  cast: [alf97(P97), { who: 'mate', look: MATE97, seed: 2.2, mute: true, keys: [
    [0, { x: 0.85, z: 0.2, ry: -0.35, face: 'happy', shL: [10, 8], elL: 20, shR: [60, 10], elR: 50, handR: 'open' }],
    [T_783 - P97, { shR: [130, 15], elR: 15, face: 'laugh' }, 'out'], [T_783 - P97 + 0.8, { face: 'happy' }]] }],
};
// 6-7 (today, colour): the 2026 payslip, the £28.18 ticket crumbles into 81 minutes beside the 1997 stack
const alfNow = (t0: number) => actor('lead', [
  [0, { x: 0.0, z: 1.5, ry: 0, face: 'neutral', ...ARMS }],
  [T_2081 - t0, { headTurn: 28, turnY: 0.2, face: 'thinking' }],
  [T_81 - t0, { headTurn: 0, turnY: 0, face: 'shock', spine: -8, headNod: -10 }, 'out'],
]);
const shotC: Shot = {
  id: 'minutes', t0: T_TODAY, t1: S(8) - 0.05,
  cam: [[0, cam([0, 1.5, 7.0], [0, 1.28, 0.3], 46)], [S(8) - T_TODAY, cam([0, 1.48, 6.6], [0, 1.28, 0.3], 46), 'lin']],
  set: (c) => { const crumble = 1 - prog(c.t, T_81 - 0.35, T_81 - 0.05, 'in');
    return <group><Station t={c.t} />
      <MinStack ts={c.t} t0={-10} mins={77} gap={0.01} x={TK_97.x} z={TK_97.z} label="1997" />
      {crumble > 0.05 ? <group position={[TK_NOW.x, 0, TK_NOW.z]} scale={[1, crumble, 1]}><Ticket h={H_NOW} label="ANYWHERE" /></group> : null}
      {c.t < T_81 - 0.2 ? <Tag p={[TK_NOW.x, H_NOW + 0.32, TK_NOW.z]} tex={tag('tp2818', '£28.18', 'A TICKET · 2026', ORANGE)} /> : null}
      <Payslip ts={c.t} t0={T_2081} year="2026" amount="£20.81" x={-0.1} y={2.55} z={0.9} />
      <MinStack ts={c.t} t0={T_81 - 0.1} mins={81} gap={0.08} x={TK_NOW.x} z={TK_NOW.z} label="2026" glowFrom={77} glowAt={S(8) - 0.3} />
    </group>; },
  cast: [alfNow(T_TODAY)],
};
// 8: Alfie (British, shocked) on a train seat: "Four more minutes, for the same seat?!"
const Seat: React.FC = () => (
  <group>
    <mesh position={[0, 0.45, 0]}><boxGeometry args={[0.55, 0.12, 0.5]} /><meshStandardMaterial color="#2B4A8A" roughness={0.8} /></mesh>
    <mesh position={[0, 0.95, -0.22]}><boxGeometry args={[0.55, 0.9, 0.12]} /><meshStandardMaterial color="#2B4A8A" roughness={0.8} /></mesh>
    <mesh position={[0, 1.36, -0.2]}><boxGeometry args={[0.45, 0.14, 0.14]} /><meshStandardMaterial color="#E8E4DA" /></mesh>
    <mesh position={[0, 0.2, 0]}><boxGeometry args={[0.4, 0.4, 0.4]} /><meshStandardMaterial color="#333" /></mesh>
  </group>
);
const shotD: Shot = {
  id: 'seat', t0: S(8) - 0.05, t1: S(9) - 0.05,
  cam: [[0, cam([0.1, 1.4, 3.6], [0.0, 1.15, 0.3], 44)], [E(8) - S(8) + 0.3, cam([0.1, 1.38, 3.3], [0.0, 1.15, 0.3], 44), 'lin']],
  set: (c) => <group><Station t={c.t} noMachine />
    <group position={[-0.62, 0, 0.35]} rotation={[0, 0.5, 0]}><Seat /></group>
    <group position={[0.62, 0, -0.5]}><MinStack ts={99} t0={0} mins={81} gap={0.01} x={0} z={0} label="2026" glowFrom={77} glowAt={-1} /></group>
  </group>,
  cast: [actor('lead', [[0, { x: 0.05, z: 0.55, ry: -0.3, face: 'shock', ...ARMS, shL: [40, 30], elL: 60, shR: [40, 30], elR: 60, headNod: -10 }],
    [0.5, { shL: [70, 10], elL: 30, handL: 'point', face: 'disbelief', headTurn: -30 }], [1.3, { shL: [40, 30], elL: 60, headTurn: 20, face: 'shock' }]])],
  overlay: (c) => c.ts > 0.4 ? <div style={{ position: 'absolute', right: 90, top: 380, transform: `scale(${prog(c.ts, 0.4, 0.65, 'back')})`, background: GOLD, border: '6px solid #111', borderRadius: 30, padding: '18px 34px', fontFamily: 'Inter', fontWeight: 900, fontSize: 92, color: '#111' }}>+4 MIN</div> : null,
};
const TW = { cap: -0.45, pay: 0.35, first: 1.15 }, UNIT = 0.65;
const Bar: React.FC<{ x: number; k: number; mult: number; c: string; band: string; lab: string; sub: string }> = ({ x, k, mult, c, band, lab, sub }) => {
  const h = UNIT * mult * k;
  return <group position={[x, 0, 0.3]}>
    <Ticket h={h} w={0.6} band={band} />
    {k > 0.08 ? <Tag s={0.8} p={[0, h + 0.28, 0]} tex={tag(`bar${lab}${(mult * k).toFixed(2)}`, `×${(mult * k).toFixed(2)}`, sub, c)} /> : null}
  </group>;
};
// 9: fares vs pay as two ticket bars (x2.82 against x2.66, 1997 to 2026); a train rushes past behind; a clock eats the day
const shotE: Shot = {
  id: 'race', t0: S(9) - 0.05, t1: S(10) - 0.05,
  cam: [[0, cam([0, 1.5, 7.4], [0, 1.45, 0.3], 40)], [S(10) - S(9), cam([0, 1.5, 7.0], [0, 1.45, 0.3], 40), 'lin']],
  set: (c) => { const kf = prog(c.t, at(9, 'Fares') - 0.1, at(9, 'faster') + 0.3, 'out'), kp = prog(c.t, at(9, 'pay') - 0.2, at(9, 'pay') + 0.4, 'out');
    return <group><Station t={c.t * 6} noMachine />
      <group position={[lerp(-16, 16, prog(c.ts, 0.2, 2.4, 'lin')), -0.45, 4.4]}><Carriage len={8} c="#4A5866" /></group>
      <Bar x={-0.5} k={kf} mult={2.82} c={ORANGE} band={ORANGE} lab="fares" sub="FARES" />
      <Bar x={0.5} k={kp} mult={2.66} c={NAVY} band={NAVY} lab="pay9" sub="PAY" />
    </group>; },
  cast: [],
  overlay: (c) => <>
    {c.t > at(9, 'same') - 0.1 ? <div style={{ position: 'absolute', left: 0, right: 0, top: 1250, textAlign: 'center', transform: `scale(${prog(c.t, at(9, 'same') - 0.1, at(9, 'same') + 0.15, 'back')})`, fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#fff', textShadow: '0 5px 12px rgba(0,0,0,.7)' }}><span style={{ fontFamily: 'Noto Color Emoji', fontSize: 120, display: 'inline-block', transform: `rotate(${c.t * 400}deg)` }}>⏰</span><br />+4 MIN OF YOUR DAY</div> : null}
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 120, textAlign: 'center', fontFamily: 'Inter', fontWeight: 800, fontSize: 40, color: '#fff', textShadow: '0 3px 8px rgba(0,0,0,.8)' }}>1997 → 2026 · Sources: ORR, ONS</div></>,
};
// 10: "But wait, here's the twist!" - whip in, Alfie spins round
const shotF: Shot = {
  id: 'twist', t0: S(10) - 0.05, t1: S(11) - 0.05,
  cam: [[0, cam([-2.5, 1.4, 3.6], [-0.5, 1.3, 0.4], 50)], [0.35, cam([0.2, 1.5, 2.8], [0.05, 1.4, 0.5], 38), 'out'], [2, cam([0.2, 1.5, 2.6], [0.05, 1.4, 0.5], 38), 'lin']],
  set: (c) => <group><Station t={c.t} /></group>,
  cast: [actor('lead', [[0, { x: 0, z: 0.55, ry: -1.2, face: 'neutral', ...ARMS }], [0.35, { ry: 0, face: 'smug', shR: [120, 10], elR: 20, handR: 'point' }, 'back'], [1.2, { headTilt: 10 }]])],
  overlay: (c) => c.ts > 0.3 ? <div style={{ position: 'absolute', left: 0, right: 0, top: 330, textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 220, color: GOLD, textShadow: '0 8px 0 #111', transform: `rotate(${-8 + 8 * prog(c.ts, 0.3, 0.6, 'back')}deg) scale(${prog(c.ts, 0.3, 0.55, 'back')})` }}>?!</div> : null,
};
// 11-13: three ticket towers against the pay line: CAPPED x2.44 (season ticket), PAY x2.66, FIRST CLASS x4.01 runs away
const shotG: Shot = {
  id: 'towers', t0: S(11) - 0.05, t1: PDAY,
  cam: [[0, cam([0.2, 1.5, 7.4], [0.2, 1.45, 0.3], 40)], [T_UNC - S(11), cam([0.2, 1.5, 7.6], [0.2, 1.45, 0.3], 40), 'lin'], [T_FOUR - S(11) + 0.3, cam([0.45, 1.9, 7.4], [0.45, 1.7, 0.3], 40), 'io'], [9, cam([0.45, 1.9, 7.2], [0.45, 1.7, 0.3], 40), 'lin']],
  set: (c) => { const kp = prog(c.t, S(11) - 0.05, S(11) + 0.4, 'out'), kc = prog(c.t, T_CAP, T_CAP + 0.6, 'out'), kf = prog(c.t, T_UNC, T_RAN + 0.4, 'out');
    const run = prog(c.t, T_RAN, T_RAN + 0.5, 'back');
    return <group><Station t={c.t} noMachine />
      <Bar x={TW.cap} k={kc} mult={2.44} c={GREEN} band={GREEN} lab="cap" sub="CAPPED FARES" />
      <Bar x={TW.pay} k={kp} mult={2.66} c={NAVY} band={NAVY} lab="pay" sub="PAY" />
      <group position={[0, 0, 0]} rotation={[0, 0, -0.05 * run * Math.sin(c.t * 18) * (1 - prog(c.t, T_RAN + 0.5, T_RAN + 1))]}><Bar x={TW.first} k={kf} mult={4.01} c={PURPLE} band={GOLD} lab="first" sub="FIRST CLASS" /></group>
      {/* the pay line across all three */}
      {kp > 0.9 ? <mesh position={[0.35, UNIT * 2.66, 0.36]}><boxGeometry args={[2.4, 0.03, 0.03]} /><meshBasicMaterial color="#FFFFFF" /></mesh> : null}
      {c.t > T_SLOW ? <mesh position={[TW.cap, UNIT * 2.44 + 0.68, 0.4]}><planeGeometry args={[0.72, 0.24]} /><meshBasicMaterial map={textTexture('slower', { w: 300, h: 100, bg: GREEN, lines: [{ text: 'SLOWER ✓', x: 150, y: 52, size: 54, color: '#fff', weight: 900 }] })} toneMapped={false} /></mesh> : null}
    </group>; },
  cast: [{ who: 'commuter', look: COMMUTER, seed: 4.4, mute: true, keys: [[0, { x: -1.0, z: 0.7, ry: 0.35, face: 'happy', shL: [8, 8], elL: 15, shR: [70, 10], elR: 60, handR: 'open' }], [T_CAP - S(11), { shR: [110, 10], elR: 20 }, 'back']], heldR: () => <group scale={2}><SeasonCard /></group> }],
  overlay: (c) => c.t > T_UNC - 0.1 && c.t < S(13) + 0.6 ? <div style={{ position: 'absolute', right: 70, top: 300, background: '#fff', border: '6px solid #111', borderRadius: 24, padding: '14px 26px', fontFamily: 'Inter', fontWeight: 900, fontSize: 52, color: PURPLE }}>UNCAPPED</div> : null,
};
// 14 (in my day, B&W): young Nan with a beehive walks past the station on a 1975-style street
const shotH: Shot = {
  id: 'nanwalk', t0: PDAY, t1: T_BACK,
  cam: [[0, cam([0.55, 1.25, 6.0], [0.45, 1.0, 1.3], 40)], [2.5, cam([0.15, 1.25, 5.7], [0.05, 1.0, 1.3], 40), 'lin']],
  set: (c) => <group><Street t={c.t} night={0} era="1975" /><pointLight position={[0.2, 2.2, 2.6]} intensity={9} distance={6} color="#FFF4E0" /></group>,
  cast: [actor('nan', [[0, { x: 0.75, z: 1.35, ry: -0.85, face: 'smug', shL: [20, 8], elL: 20, shR: [-20, 8], elR: 15, bounce: 0 }],
    ...[0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1].map((d, i) => [d, { x: 0.75 - d * 0.42, shL: [i % 2 ? -20 : 20, 8], shR: [i % 2 ? 20 : -20, 8], bounce: i % 2 ? 0.02 : 0 }] as Key3)],
    { look: NAN_YOUNG, seed: 1.1 })],
};
// 15: book early (calendar), the off-peak ticket on the machine, a show-off in a first class seat with a drink
const MachineScreen: React.FC<{ t: number }> = ({ t }) => {
  const k = prog(t, T_BOOK - 0.15, T_BOOK + 0.1, 'back');
  const row = (on: boolean, txt: string, good: boolean) => <div style={{ display: 'flex', alignItems: 'center', gap: 20, fontSize: 60, fontWeight: 900, color: '#111', opacity: on ? 1 : 0.15, marginTop: 18 }}>
    <span style={{ width: 70, height: 70, borderRadius: 14, background: good ? GREEN : RED, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{good ? '✓' : '✗'}</span>{txt}</div>;
  return <div style={{ position: 'absolute', left: 110, top: 1180, width: 860, transform: `scale(${k})`, background: '#F6F2E8', border: '8px solid #111', borderRadius: 40, padding: '30px 40px', fontFamily: 'Inter', boxShadow: '0 20px 40px rgba(0,0,0,.45)' }}>
    {row(t > T_BOOK - 0.1, 'Book early', true)}{row(t > T_OFF - 0.1, 'Off-peak ticket', true)}{row(t > T_SHOW - 0.6, 'First class', false)}</div>;
};
const shotI: Shot = {
  id: 'tips', t0: T_BACK, t1: S(16) - 0.05,
  cam: [[0, cam([-0.6, 1.3, 3.6], [-0.8, 1.15, -1.0], 46)], [T_SHOW - T_BACK - 0.6, cam([-0.6, 1.3, 3.3], [-0.8, 1.15, -1.0], 46), 'lin'], [T_SHOW - T_BACK - 0.3, cam([1.1, 1.3, 3.2], [1.4, 1.05, 0.0], 42), 'out'], [6, cam([1.1, 1.3, 3.0], [1.4, 1.05, 0.0], 42), 'lin']],
  set: (c) => <group><Station t={c.t} machine="OFF-PEAK" />
    <group position={[1.4, 0, -0.25]} rotation={[0, -0.3, 0]}><Seat /><mesh position={[0, 1.5, -0.2]}><planeGeometry args={[0.5, 0.16]} /><meshBasicMaterial map={textTexture('firstlbl', { w: 256, h: 82, bg: PURPLE, lines: [{ text: '1ST CLASS', x: 128, y: 44, size: 40, color: GOLD, weight: 900 }] })} toneMapped={false} /></mesh></group>
  </group>,
  cast: [actor('lead', [[0, { x: -0.45, z: -0.55, ry: -0.7, face: 'happy', ...ARMS, shR: [80, 10], elR: 40, handR: 'point' }], [T_OFF - T_BACK, { face: 'smug', headTurn: 20 }]]),
    { who: 'showoff', look: SHOWOFF, seed: 6.6, mute: true, keys: [[0, { x: 1.4, z: 0.1, ry: -0.3, face: 'smug', headTilt: 10, shL: [8, 8], elL: 15, shR: [60, 10], elR: 100 }], [T_SHOW - T_BACK, { shR: [75, 10], elR: 120, headNod: -10 }], [T_SHOW - T_BACK + 0.6, { shR: [60, 10], elR: 100, headNod: 0 }]], heldR: () => <Glass /> }],
  overlay: (c) => c.t < T_SHOW - 0.3 ? <MachineScreen t={c.t} /> : null,
};
// 16: share sheet, "Friend" picked; the friend with the season ticket; + Follow
const ShareSheet: React.FC<{ t: number; at: number; pick: number }> = ({ t, at, pick }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.25, 'out'), sel = t > pick;
  const who = ['Mum', 'Friend', 'Group chat', 'Nan'];
  return <div style={{ position: 'absolute', left: 60, right: 60, bottom: 200, background: '#FFFFFF', borderRadius: 40, padding: 34, transform: `translateY(${(1 - k) * 700}px)`, fontFamily: 'Inter', boxShadow: '0 -10px 40px rgba(0,0,0,.4)' }}>
    <div style={{ fontSize: 40, fontWeight: 900, color: '#111', marginBottom: 24 }}>Send to</div>
    <div style={{ display: 'flex', justifyContent: 'space-between' }}>{who.map((n, i) => <div key={n} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: 200 }}>
      <div style={{ width: 130, height: 130, borderRadius: 65, background: ['#F7B2DC', '#9FD0FF', '#BDE58F', '#FFC94D'][i], border: sel && i === 1 ? '8px solid #1E5BC6' : '8px solid transparent', transform: sel && i === 1 ? 'scale(1.12)' : 'none', fontSize: 60, fontWeight: 900, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{n[0]}</div>
      <div style={{ fontSize: 30, fontWeight: 800, marginTop: 10, color: '#222' }}>{n}</div></div>)}</div></div>;
};
const FollowPop: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.15) return null; const k = prog(t, at - 0.15, at + 0.1, 'back'), done = t > at + 0.35;
  return <div style={{ position: 'absolute', left: 190, right: 190, top: 330, transform: `scale(${k})`, background: done ? '#2A2A30' : '#E8263A', borderRadius: 60, padding: '30px 0', textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.45)' }}>{done ? 'Following ✓' : '+ Follow'}</div>;
};
const shotJ: Shot = {
  id: 'share', t0: S(16) - 0.05, t1: S(17) - 0.05,
  cam: [[0, cam([0.0, 1.45, 3.8], [0, 1.3, 0.5], 42)], [S(17) - S(16), cam([0.0, 1.45, 3.5], [0, 1.3, 0.5], 42), 'lin']],
  set: (c) => <group><Station t={c.t} /></group>,
  cast: [actor('lead', [[0, { x: 0.45, z: 0.6, ry: -0.3, face: 'happy', ...ARMS, shR: [70, 10], elR: 70, headNod: 14 }]], { heldR: () => <Phone /> }),
    { who: 'commuter', look: COMMUTER, seed: 4.4, mute: true, keys: [[0, { x: -0.5, z: 0.5, ry: 0.4, face: 'neutral', shL: [8, 8], elL: 15, shR: [60, 10], elR: 70 }], [T_FRIEND - S(16) + 0.2, { face: 'happy', shR: [90, 10], elR: 30 }, 'back']], heldR: () => <group scale={1.8}><SeasonCard /></group> }],
  overlay: (c) => <><ShareSheet t={c.t} at={S(16) + 0.15} pick={T_FRIEND} /><FollowPop t={c.t} at={T_FOLLOW} /></>,
};
// 17: the board flips to DELAYED; the friend and Alfie sigh. "That part never changed": the 1997 board said DELAYED too
const shotK: Shot = {
  id: 'late', t0: S(17) - 0.05, t1: S(18) - 0.05,
  cam: [[0, cam([-0.6, 1.6, 4.6], [-0.9, 1.5, -1.0], 50)], [T_LATE - S(17) + 0.4, cam([-1.85, 2.25, 0.2], [-1.9, 2.2, -2.3], 44), 'out'], [T_NEVER - S(17), cam([-0.6, 1.6, 4.6], [-0.9, 1.5, -1.0], 50), 'io'], [5, cam([-0.6, 1.6, 4.4], [-0.9, 1.5, -1.0], 50), 'lin']],
  set: (c) => <group><Station t={c.t} board={c.t > T_LATE - 0.1 ? [['08:15', 'LONDON', 'DELAYED'], ['08:32', 'LEEDS', 'DELAYED'], ['08:40', 'BRISTOL', 'DELAYED']] : [['08:15', 'LONDON', 'ON TIME'], ['08:32', 'LEEDS', 'ON TIME'], ['08:40', 'BRISTOL', 'DELAYED']]} /></group>,
  cast: [actor('lead', [[0, { x: -0.1, z: 0.7, ry: -0.2, face: 'neutral', ...ARMS, headNod: -14, headTurn: -20 }], [T_LATE - S(17) + 0.3, { face: 'bored', headNod: -10, shrug: 0.7 }], [T_NEVER - S(17), { face: 'laugh', shrug: 0 }]]),
    { who: 'commuter', look: COMMUTER, seed: 4.4, mute: true, keys: [[0, { x: -1.0, z: 0.5, ry: 0.3, face: 'neutral', ...ARMS, headNod: -14 }], [T_LATE - S(17) + 0.3, { face: 'sad', spine: 10, headNod: 10 }], [T_NEVER - S(17) + 0.2, { face: 'laugh', spine: 0 }]] }],
  overlay: (c) => c.t > T_NEVER - 0.05 ? <div style={{ position: 'absolute', right: 80, top: 330, width: 460, transform: `rotate(-4deg) scale(${prog(c.t, T_NEVER - 0.05, T_NEVER + 0.2, 'back')})`, background: '#0E0F14', border: '8px solid #FFB300', borderRadius: 20, padding: '20px 24px', fontFamily: '"JetBrains Mono", monospace', fontWeight: 900, fontSize: 46, color: '#FFB300', filter: 'grayscale(0.7) sepia(0.3)' }}>1997<br /><span style={{ color: '#FF4A3A' }}>DELAYED</span></div> : null,
};
// 18: next episode: a snack bag on the bench shrinks while its price tag stays
const shotL: Shot = {
  id: 'snack', t0: S(18) - 0.05, t1: S(19) - 0.05,
  cam: [[0, cam([3.3, 0.75, 0.3], [3.3, 0.42, -1.7], 42)], [S(19) - S(18), cam([3.3, 0.72, 0.0], [3.3, 0.42, -1.7], 40), 'lin']],
  set: (c) => { const s = 1 - 0.45 * prog(c.ts, 0.5, 2.2, 'io');
    return <group><Station t={c.t} noMachine />
      <group position={[3.2, 0.48, -1.65]}>
        <mesh position={[0, 0.2 * s, 0]} scale={[s, s, s]}><boxGeometry args={[0.3, 0.4, 0.1]} /><meshStandardMaterial color="#E8263A" roughness={0.4} metalness={0.2} /></mesh>
        <mesh position={[0, 0.22 * s, 0.051 * s]} scale={[s, s, 1]}><planeGeometry args={[0.26, 0.12]} /><meshBasicMaterial map={textTexture('snk', { w: 256, h: 118, bg: '#E8263A', lines: [{ text: 'SNACK', x: 128, y: 62, size: 64, color: '#FFF', weight: 900 }] })} toneMapped={false} /></mesh>
        <mesh position={[0.32, 0.12, 0.1]} rotation={[0, -0.3, 0]}><planeGeometry args={[0.24, 0.13]} /><meshBasicMaterial map={textTexture('snkp', { w: 256, h: 140, bg: GOLD, lines: [{ text: '£1.25', x: 128, y: 74, size: 80, color: '#111', weight: 900 }] })} toneMapped={false} /></mesh>
      </group>
    </group>; },
  cast: [],
  overlay: (c) => c.ts > 0.2 ? <div style={{ position: 'absolute', left: 0, right: 0, top: 330, textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 64, color: '#fff', textShadow: '0 5px 12px rgba(0,0,0,.7)', opacity: prog(c.ts, 0.2, 0.4) }}>NEXT: SHRINKFLATION</div> : null,
};
// 19: back at the machine, the ticket starts to rise again (loops to line 1)
const shotM: Shot = {
  id: 'loop', t0: S(19) - 0.05, t1: TOTAL + 1, cam: camOpen,
  set: (c) => { const k = prog(c.ts, 0.3, 1.8, 'in') * 0.55; return <group><Station t={c.t} /><group position={[TK_NOW.x, 0, TK_NOW.z]}><Ticket h={H_NOW * k} label="ANYWHERE" /></group></group>; },
  cast: [actor('lead', [[0, { x: -0.35, z: 0.7, ry: -0.5, face: 'happy', ...ARMS, shR: [70, 10], elR: 60, handR: 'open' }]], { heldR: () => <Card /> })],
};

const label = (t: number) => (t >= T97 - 0.1 && t < T_TODAY ? '1997' : t >= T_DAY - 0.1 && t < T_BACK ? 'IN MY DAY' : undefined);
export const ep25 = makeEpisodeTT({ id: 'ep25', shots: [shotA, shotB, shotC, shotD, shotE, shotF, shotG, shotH, shotI, shotJ, shotK, shotL, shotM], words: W, total: TOTAL, pastRanges: PAST, pastLabel: label });
export const EP25_TIMES = { T97, T_TODAY, T_DAY, T_BACK, P97, PDAY, FF_LEN };

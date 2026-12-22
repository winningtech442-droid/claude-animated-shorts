// What If Britain EP22 "Beer Minutes" (v2 script, 22 Dec 2026). Narrator-led, in the user's style; 3D charts built in the world.
// Facts: ONS RPI average price, draught lager (CZMS) 1997 181p, 2024 477p; ONS ASHE Table 2 median full-time hourly pay
// excl. overtime 1997 £7.83, 2024 £18.66 -> 13.9 and 15.3 minutes; ONS Housing affordability 2025: 3.5 years (1997) vs 7.6 (2025).
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep22/words.json';
import lines from '../../episodes/ep22/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp, clamp } from '../kit3';
import { Street } from '../../worlds/outdoor';
import { textTexture } from '../../kit/text';
import { Look } from '../../cast/Person';
import { Teacup } from '../ep21/sets2';
import { Envelope, FallingNote } from '../ep21/sets';

const PI = Math.PI;
const W = (words as { text: string; start: number; end: number; speaker: string; line: number }[]).map((w) => ({ ...w, speaker: w.speaker === 'michael' ? 'narrator' : w.speaker }));
const LN = lines as unknown as { start: number; end: number }[];
const S = (n: number) => LN[n - 1].start, E = (n: number) => LN[n - 1].end;
const at = (line: number, txt: string) => W.find((w) => w.line === line && w.text.replace(/\*/g, '').replace(/[.,?!]+$/, '').toLowerCase().startsWith(txt.toLowerCase()))!.start;
const TOTAL = E(23) + 0.15;
const NAVY = '#12264D', RED = '#C8102E', CREAM = '#F4EAD5', AMBER = '#E39B22', GOLD = '#FFD400';

// ---------- guests ----------
const SUIT: Look = { name: 'Suit', skin: '#E9C2A2', skinShade: '#D4AB8B', hair: '#2B2B2E', hairStyle: 'crop', eyes: '#3A4A5A',
  jacket: '#22283A', jacketTrim: '#1A1F2C', top: '#F2F2F2', legs: '#22283A', shoes: '#1A1A1A', sole: '#111', height: 1.84, build: 1, collar: 'suit', chin: 0.3 };
const BARMAN: Look = { name: 'Barman', skin: '#C99474', skinShade: '#B48060', hair: '#1E1A16', hairStyle: 'crop', eyes: '#3A2A20',
  jacket: '#2A2A2E', jacketTrim: '#1A1A1E', top: '#EDE7DA', legs: '#2A2A2E', shoes: '#1A1A1A', sole: '#111', height: 1.8, build: 1.05, collar: 'cardigan' };
const WORKER: Look = { name: 'Worker', skin: '#E0B08E', skinShade: '#CA9A78', hair: '#5A3E28', hairStyle: 'crop', eyes: '#3E5A6A',
  jacket: '#F2C200', jacketTrim: '#C8C8C8', top: '#3B4A63', legs: '#2E3A55', shoes: '#3A2C22', sole: '#2A201A', height: 1.78, build: 1.08, collar: 'hoodie' };
const FRIEND: Look = { name: 'Friend', skin: '#F0C7A8', skinShade: '#DDB094', hair: '#C8862E', hairStyle: 'quiff', eyes: '#4A6A3A',
  jacket: '#8A2E3A', jacketTrim: '#6A2430', top: '#E8E2D6', legs: '#3A3E4A', shoes: '#EDEAE2', sole: '#D9D4C8', height: 1.74, build: 0.95, collar: 'harrington' };
const DAD: Look = { name: 'Dad', skin: '#E3B496', skinShade: '#CE9E80', hair: '#B9B4AC', hairStyle: 'grey', eyes: '#4E5E4A',
  jacket: '#7A5A3A', jacketTrim: '#5E4530', top: '#D8CDB5', legs: '#4A4C55', shoes: '#3A2C22', sole: '#2A201A', height: 1.76, build: 1.12, collar: 'cardigan', belly: 0.7, glasses: true };

// ---------- props ----------
const tag = (key: string, big: string, small: string, bg: string) => textTexture(key, { w: 512, h: 256, bg, lines: [{ text: big, x: 256, y: 116, size: 140, color: '#FFFFFF', weight: 900 }, { text: small, x: 256, y: 214, size: 50, color: CREAM, weight: 800 }] });
/** A beer glass as a chart bar: height h (metres), radius r; amber beer, white head. */
const BeerGlass: React.FC<{ h: number; r: number; fill?: number }> = ({ h, r, fill = 1 }) => h <= 0.005 ? null : (
  <group>
    <mesh position={[0, h / 2, 0]}><cylinderGeometry args={[r, r * 0.82, h, 40, 1, true]} /><meshPhysicalMaterial color="#FFFFFF" transparent opacity={0.22} roughness={0.05} side={THREE.DoubleSide} /></mesh>
    <mesh position={[0, (h * 0.86 * fill) / 2 + 0.005, 0]}><cylinderGeometry args={[r * (0.97 - 0.15 * (1 - 0.86 * fill)), r * 0.8, h * 0.86 * fill, 40]} /><meshStandardMaterial color={AMBER} roughness={0.25} emissive="#7A4200" emissiveIntensity={0.25} /></mesh>
    {fill > 0.98 ? <mesh position={[0, h * 0.86 + h * 0.06, 0]}><cylinderGeometry args={[r * 0.985, r * 0.97, h * 0.12, 40]} /><meshStandardMaterial color="#FFF8EA" roughness={0.9} /></mesh> : null}
  </group>
);
/** one minute of work: a block with a clock face, like the approved "1 YEAR OF PAY" blocks */
const minTex = (glow: boolean) => textTexture(`minblk${glow}`, { w: 256, h: 96, bg: glow ? GOLD : '#2F6B4F', lines: [{ text: '1 MIN', x: 128, y: 44, size: 46, color: glow ? '#111' : CREAM, weight: 900 }, { text: 'OF WORK', x: 128, y: 82, size: 26, color: glow ? '#111' : CREAM, weight: 700 }] });
const MBW = 0.56, MBH = 0.12;
const MinStack: React.FC<{ ts: number; t0: number; n: number; gap: number; glowAt?: number; x: number; z: number; label: string; tagAt?: number }> = ({ ts, t0, n, gap, glowAt, x, z, label, tagAt }) => {
  const out = []; let top = 0;
  for (let i = 0; i < n; i++) {
    const ti = t0 + i * gap; if (ts < ti) break;
    const u = prog(ts, ti, ti + 0.14, 'in'); const glow = glowAt !== undefined && i === n - 1 && ts > glowAt;
    const pulse = glow ? 1 + 0.06 * Math.sin((ts - glowAt!) * 14) * Math.exp(-(ts - glowAt!) * 2) : 1;
    out.push(<group key={i} position={[0, i * MBH + MBH / 2 + (1 - u) * 2.2, 0]} scale={[pulse, 1, pulse]}>
      <mesh castShadow><boxGeometry args={[MBW, MBH - 0.01, MBW]} /><meshStandardMaterial color={glow ? GOLD : '#2F6B4F'} roughness={0.5} emissive={glow ? '#FFB000' : '#000'} emissiveIntensity={glow ? 0.6 : 0} /></mesh>
      <mesh position={[0, 0, MBW / 2 + 0.002]}><planeGeometry args={[MBW * 0.9, (MBH - 0.01) * 0.92]} /><meshStandardMaterial map={minTex(glow)} roughness={0.6} /></mesh>
    </group>);
    top = i * MBH + MBH * u;
  }
  const cnt = ts < t0 ? 0 : Math.min(n, Math.floor((ts - t0) / gap) + 1);
  const tx = textTexture(`mtag${label}${cnt}`, { w: 512, h: 200, bg: '#2F6B4F', lines: [{ text: `${cnt} MIN`, x: 256, y: 110, size: 120, color: '#FFFFFF', weight: 900 }, { text: label, x: 256, y: 180, size: 44, color: CREAM, weight: 800 }] });
  return <group position={[x, 0, z]}>{out}{ts >= (tagAt ?? t0) && cnt > 0 ? <mesh position={[0, top + 0.28, 0]}><planeGeometry args={[0.8, 0.31]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh> : null}</group>;
};
// the approved house towers (from the 20 Dec sample): one block = one year's pay
const BW = 0.62, BH = 0.3;
const yearTex = (c: string) => textTexture(`yearblk${c}`, { w: 256, h: 128, bg: c, lines: [{ text: '1 YEAR', x: 128, y: 52, size: 46, color: CREAM, weight: 900 }, { text: 'OF PAY', x: 128, y: 96, size: 30, color: CREAM, weight: 700 }] });
const Tower: React.FC<{ ts: number; t0: number; gap: number; total: number; c: string; x: number; z: number; label: string; year: string }> = ({ ts, t0, gap, total, c, x, z, label, year }) => {
  const n = Math.ceil(total - 1e-6), blocks = []; let top = 0;
  for (let i = 0; i < n; i++) {
    const fill = Math.min(1, total - i), ti = t0 + i * gap; if (ts < ti) break;
    const u = prog(ts, ti, ti + 0.16, 'in'), settle = ts > ti + 0.16 ? 0.025 * Math.exp(-(ts - ti - 0.16) * 18) * Math.sin((ts - ti - 0.16) * 40) : 0;
    const h = BH * fill;
    blocks.push(<group key={i} position={[0, i * BH + h / 2 + (1 - u) * 2.6 + settle, 0]}>
      <mesh castShadow><boxGeometry args={[BW, h - 0.012, BW]} /><meshStandardMaterial color={c} roughness={0.55} /></mesh>
      {fill > 0.9 ? <mesh position={[0, 0, BW / 2 + 0.002]}><planeGeometry args={[BW * 0.86, h * 0.8]} /><meshStandardMaterial map={yearTex(c)} roughness={0.6} /></mesh> : null}
    </group>);
    top = i * BH + BH * fill * u;
  }
  const count = ts < t0 ? 0 : Math.min(total, Math.max(0, (ts - t0) / gap + 1));
  const tx = textTexture(`tag${label}${count.toFixed(1)}`, { w: 512, h: 256, bg: c, lines: [{ text: `${count.toFixed(1)}×`, x: 256, y: 112, size: 150, color: '#FFFFFF', weight: 900 }, { text: year, x: 256, y: 214, size: 52, color: CREAM, weight: 800 }] });
  return (
    <group position={[x, 0.1, z]}>
      {blocks}
      {ts >= t0 ? <mesh position={[0, top + 0.36, 0]}><planeGeometry args={[0.78, 0.39]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh> : null}
      <mesh position={[0, 0.003, 0]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[BW + 0.3, BW + 0.3]} /><meshBasicMaterial color={c} transparent opacity={0.35} /></mesh>
    </group>
  );
};
const Phone: React.FC = () => (
  <group rotation={[0.1, 0, 0]}>
    <mesh><boxGeometry args={[0.075, 0.15, 0.009]} /><meshStandardMaterial color="#15161A" roughness={0.3} /></mesh>
    <mesh position={[0, 0, 0.005]}><planeGeometry args={[0.066, 0.14]} /><meshStandardMaterial color="#9FD0FF" emissive="#6FA8E0" emissiveIntensity={0.7} /></mesh>
  </group>
);
const Pint: React.FC = () => <group position={[0, -0.02, 0.04]}><BeerGlass h={0.16} r={0.042} /></group>;
const Wallet: React.FC<{ open?: number }> = ({ open = 1 }) => <group rotation={[0.3, 0, 0]}>
  <mesh position={[-0.05, 0, 0]}><boxGeometry args={[0.1, 0.085, 0.012]} /><meshStandardMaterial color="#5A3520" roughness={0.7} /></mesh>
  <group position={[0, 0, 0]} rotation={[0, -open * 2.6, 0]}><mesh position={[0.05, 0, 0]}><boxGeometry args={[0.1, 0.085, 0.012]} /><meshStandardMaterial color="#6A4028" roughness={0.7} /></mesh></group>
  <mesh position={[-0.05, 0, 0.007]}><planeGeometry args={[0.085, 0.07]} /><meshStandardMaterial color="#3A2214" /></mesh>
</group>;
const Card: React.FC = () => <mesh rotation={[0, 0, 0.2]}><boxGeometry args={[0.085, 0.054, 0.004]} /><meshStandardMaterial color="#1E5BC6" roughness={0.4} /></mesh>;

// ---------- the pub (original set): bar, back shelves, Christmas lights ----------
const woodTex = () => textTexture('pubwood', { w: 64, h: 64, bg: '#5A3620', lines: [] });
const Pub: React.FC<{ t: number }> = ({ t }) => (
  <group>
    <ambientLight intensity={0.55} color="#FFE2C0" />
    <directionalLight position={[2, 5, 6]} intensity={1.6} color="#FFE7CC" castShadow />
    <pointLight position={[0, 2.6, 0.6]} intensity={8} distance={8} color="#FFC27A" />
    <color attach="background" args={['#24160E']} />
    {/* floor and walls */}
    <mesh rotation={[-PI / 2, 0, 0]} receiveShadow><planeGeometry args={[14, 10]} /><meshStandardMaterial color="#6B4428" roughness={0.75} /></mesh>
    <mesh position={[0, 2, -2.4]}><planeGeometry args={[14, 4]} /><meshStandardMaterial color="#5E1E22" roughness={0.9} /></mesh>
    <mesh position={[0, 0.55, -2.39]}><planeGeometry args={[14, 1.1]} /><meshStandardMaterial color="#3B2414" roughness={0.6} /></mesh>
    {/* back bar: shelves of bottles, a mirror */}
    <mesh position={[0, 2.05, -2.37]}><planeGeometry args={[3.6, 1.2]} /><meshStandardMaterial color="#B9C4C8" metalness={0.6} roughness={0.15} /></mesh>
    {[1.45, 2.75].map((y, j) => <group key={j}>
      <mesh position={[0, y, -2.2]}><boxGeometry args={[4.6, 0.05, 0.36]} /><meshStandardMaterial color="#4A2C18" /></mesh>
      {Array.from({ length: 18 }).map((_, i) => <mesh key={i} position={[-2.1 + i * 0.25, y + 0.16, -2.2]}><cylinderGeometry args={[0.045, 0.05, 0.28, 12]} /><meshStandardMaterial color={['#2E6B3A', '#7A3A1A', '#C9A44A', '#3A4A7A', '#8A1E2A'][(i * 7 + j) % 5]} roughness={0.15} transparent opacity={0.9} /></mesh>)}
    </group>)}
    {/* the bar counter */}
    <mesh position={[0, 0.52, -1.45]} castShadow><boxGeometry args={[5.4, 1.04, 0.62]} /><meshStandardMaterial color="#6E4024" roughness={0.45} /></mesh>
    <mesh position={[0, 1.06, -1.42]}><boxGeometry args={[5.6, 0.06, 0.74]} /><meshStandardMaterial color="#3E2414" roughness={0.25} /></mesh>
    {[-1.6, -0.4, 0.8].map((x, i) => <group key={i} position={[x, 1.09, -1.6]}>
      <mesh position={[0, 0.25, 0]}><cylinderGeometry args={[0.035, 0.035, 0.5, 12]} /><meshStandardMaterial color="#C9A44A" metalness={0.8} roughness={0.25} /></mesh>
      <mesh position={[0, 0.48, 0.07]}><boxGeometry args={[0.06, 0.14, 0.04]} /><meshStandardMaterial color={['#C8102E', '#12264D', '#2F6B4F'][i]} /></mesh>
    </group>)}
    {/* Christmas lights strung along the wall, twinkling */}
    {Array.from({ length: 28 }).map((_, i) => {
      const x = -4.2 + i * 0.31, y = 3.35 - 0.18 * Math.sin((i % 7) / 6 * PI);
      const on = 0.6 + 0.4 * Math.sin(t * 3 + i * 1.7);
      return <mesh key={i} position={[x, y, -2.3]}><sphereGeometry args={[0.04, 8, 8]} /><meshStandardMaterial color={['#FF4040', '#FFD040', '#40C070', '#4080FF'][i % 4]} emissive={['#FF2020', '#FFC000', '#20B050', '#3070FF'][i % 4]} emissiveIntensity={1.5 * on} /></mesh>;
    })}
    {/* pendant lamps */}
    {[-1.8, 0, 1.8].map((x, i) => <group key={i} position={[x, 3.0, -0.4]}>
      <mesh position={[0, 0.5, 0]}><cylinderGeometry args={[0.006, 0.006, 1, 6]} /><meshStandardMaterial color="#222" /></mesh>
      <mesh><coneGeometry args={[0.22, 0.2, 20, 1, true]} /><meshStandardMaterial color="#1F3A2E" side={THREE.DoubleSide} /></mesh>
      <mesh position={[0, -0.06, 0]}><sphereGeometry args={[0.06, 12, 12]} /><meshStandardMaterial color="#FFE8B0" emissive="#FFD080" emissiveIntensity={2} /></mesh>
    </group>)}
  </group>
);

// ---------- timings ----------
const T_PRICE = at(1, '£4.77'), T_181 = at(3, '£1.81'), T_PAY = at(4, '£7.83'), T_14 = at(5, '14'), T_15 = at(6, '15'), T_ONE = at(7, 'one');
const T_35 = at(10, 'three'), T_76 = at(11, '7.6'), T_DAD = at(20, 'dad'), T_CLASSIC = at(21, 'Classic');
const GLASS_H = 1.9, SMALL_H = GLASS_H * 181 / 477;   // the glasses are drawn to scale: £1.81 against £4.77
const BIG = { x: 0.85, z: 0.2 }, SMALL = { x: -0.85, z: 0.2 };
const shift = (a: Actor, d: number): Actor => ({ ...a, keys: a.keys.map(([t, p, e]) => [t - d, p, e]) });
const actor = (who: string, keys: Key3[], extra: Partial<Actor> = {}): Actor => ({ who, seed: 0.4, keys, ...extra });
const ARMS = { shL: [8, 8] as [number, number], elL: 15, shR: [8, 8] as [number, number], elR: 15 };

// Alfie at the bar: pays by card, then stares up at the giant glass
const alfBar = actor('lead', [
  [0, { x: 0, z: 0.55, ry: 0, face: 'happy', ...ARMS, shR: [55, 10], elR: 70, handR: 'open' }],
  [T_PRICE - 0.4, { shR: [40, 10], elR: 40 }],
  [T_PRICE, { face: 'shock', headTurn: 28, headNod: -20, turnY: 0.3, shR: [10, 8], elR: 15 }, 'out'],
  [S(2) + 0.3, { face: 'disbelief', headTurn: 18, headNod: -16 }],
  [S(2) + 0.8, { headTurn: 34 }], [S(2) + 1.3, { headTurn: 16 }], [S(2) + 1.8, { headTurn: 30, face: 'worried' }],
], { heldR: (ts) => ts < T_PRICE - 0.4 ? <Card /> : null });
const camBar = (t0: number, t1: number): Shot['cam'] => [[0, cam([0.2, 1.25, 4.6], [0.3, 1.1, 0.2], 44)], [t1 - t0, cam([0.25, 1.2, 4.1], [0.32, 1.15, 0.2], 44), 'lin']];
const shotA: Shot = {   // 1-2: the beer price as a glass rising out of the floor
  id: 'bar', t0: 0, t1: S(3) - 0.05, cam: camBar(0, S(3)),
  set: (c) => <group><Pub t={c.t} />
    <group position={[BIG.x, 0, BIG.z]}><BeerGlass h={GLASS_H * prog(c.ts, T_PRICE - 0.7, T_PRICE + 0.1, 'out')} r={0.34} /></group>
    {c.ts > T_PRICE - 0.7 ? <mesh position={[BIG.x, GLASS_H * prog(c.ts, T_PRICE - 0.7, T_PRICE + 0.1, 'out') + 0.32, BIG.z]}><planeGeometry args={[0.8, 0.4]} /><meshBasicMaterial map={tag(`bp${Math.round(477 * prog(c.ts, T_PRICE - 0.7, T_PRICE + 0.1, 'out'))}`, `£${(4.77 * prog(c.ts, T_PRICE - 0.7, T_PRICE + 0.1, 'out')).toFixed(2)}`, 'A BEER · 2024', '#B8650A')} toneMapped={false} /></mesh> : null}
  </group>,
  cast: [alfBar, { who: 'barman', look: BARMAN, seed: 5.2, mute: true, keys: [[0, { x: -0.9, z: -2.05, ry: 0.2, face: 'happy', shL: [50, 20], elL: 80, shR: [40, 10], elR: 70, handR: 'open' }], [1.2, { shL: [55, 25], elL: 60 }], [2.4, { shL: [50, 20], elL: 80 }]] }],
};
// 3-4: the 1997 glass pops up beside it; a 1997 payslip swings down
const Slip: React.FC<{ ts: number; t0: number }> = ({ ts, t0 }) => {
  if (ts < t0 - 0.3) return null;
  const u = prog(ts, t0 - 0.3, t0 + 0.2, 'out'), sw = Math.sin((ts - t0) * 9) * Math.exp(-(ts - t0) * 3) * 0.25;
  const tx = textTexture('slip97', { w: 512, h: 300, bg: '#F6F1E4', lines: [{ text: 'PAYSLIP · 1997', x: 256, y: 70, size: 46, color: '#555', weight: 800 }, { text: '£7.83', x: 256, y: 180, size: 120, color: NAVY, weight: 900 }, { text: 'AN HOUR', x: 256, y: 262, size: 46, color: NAVY, weight: 800 }] });
  return <group position={[-0.55, lerp(3.0, 2.35, u), 1.5]} rotation={[0, 0.3, sw]}><mesh><planeGeometry args={[0.95, 0.56]} /><meshStandardMaterial map={tx} roughness={0.8} side={THREE.DoubleSide} /></mesh></group>;
};
const alfMid = (t0: number) => actor('lead', [
  [0, { x: 0, z: 0.55, ry: 0, face: 'disbelief', headTurn: 25, headNod: -12, turnY: 0.25, ...ARMS }],
  [T_181 - t0, { headTurn: -30, turnY: -0.3, headNod: -4, face: 'shock' }, 'out'],
  [T_181 - t0 + 0.8, { face: 'thinking' }],
  [T_14 - t0, { headTurn: -22, face: 'thinking' }],
  [T_15 - t0, { headTurn: 26, turnY: 0.3, face: 'neutral' }],
  [T_ONE - t0, { headTurn: 0, turnY: 0, face: 'disbelief', spine: 10, headNod: 6 }, 'out'],
]);
const camWide = (d: number): Shot['cam'] => [[0, cam([0, 1.5, 6.6], [0, 1.2, 0.2], 46)], [d, cam([0, 1.45, 6.2], [0, 1.18, 0.2], 46), 'lin']];
const shotB: Shot = {
  id: 'glasses', t0: S(3) - 0.05, t1: S(5) - 0.05, cam: camWide(S(5) - S(3)),
  set: (c) => { const tt = c.t; const up = prog(tt, T_181 - 0.35, T_181 + 0.1, 'back');
    return <group><Pub t={tt} />
      <group position={[BIG.x, 0, BIG.z]}><BeerGlass h={GLASS_H} r={0.34} /></group>
      <mesh position={[BIG.x, GLASS_H + 0.32, BIG.z]}><planeGeometry args={[0.8, 0.4]} /><meshBasicMaterial map={tag('bp477', '£4.77', 'A BEER · 2024', '#B8650A')} toneMapped={false} /></mesh>
      {up > 0.03 ? <group position={[SMALL.x, 0, SMALL.z]} scale={[1, up, 1]}><BeerGlass h={SMALL_H} r={0.34} /></group> : null}
      {up > 0.5 ? <mesh position={[SMALL.x, SMALL_H * up + 0.32, SMALL.z]}><planeGeometry args={[0.8, 0.4]} /><meshBasicMaterial map={tag('bp181', '£1.81', 'A BEER · 1997', NAVY)} toneMapped={false} /></mesh> : null}
      <Slip ts={tt} t0={T_PAY} />
    </group>; },
  cast: [alfMid(S(3) - 0.05), { who: 'worker', look: WORKER, seed: 6.1, mute: true, keys: [[0, { x: -0.95, z: 1.45, ry: 0.3, vis: 0, face: 'happy', shL: [10, 8], elL: 20, shR: [100, 20], elR: 30, handR: 'open' }], [T_PAY - 0.45 - (S(3) - 0.05), { vis: 1 }], [T_PAY - (S(3) - 0.05), { shR: [140, 15], elR: 15 }, 'out']] }],
};
// 5-7: each glass crumbles into minutes of work; 14 against 15
const shotC: Shot = {
  id: 'minutes', t0: S(5) - 0.05, t1: S(8) - 0.1, cam: [[0, cam([0, 1.3, 6.4], [0, 1.15, 0.2], 46)], [S(7) - S(5), cam([0, 1.3, 6.1], [0, 1.15, 0.2], 46), 'lin'], [S(8) - S(5), cam([0.6, 1.95, 4.0], [0.85, 1.85, 0.2], 46), 'out']],
  set: (c) => { const tt = c.t; const kS = 1 - prog(tt, T_14 - 0.35, T_14 - 0.05, 'in'), kB = 1 - prog(tt, T_15 - 0.35, T_15 - 0.05, 'in');
    return <group><Pub t={tt} />
      {kS > 0 ? <group position={[SMALL.x, 0, SMALL.z]} scale={[1, kS, 1]}><BeerGlass h={SMALL_H} r={0.34} /></group> : null}
      {kB > 0 ? <group position={[BIG.x, 0, BIG.z]} scale={[1, kB, 1]}><BeerGlass h={GLASS_H} r={0.34} /></group> : null}
      <MinStack ts={tt} t0={T_14 - 0.1} n={14} gap={0.05} x={SMALL.x} z={SMALL.z} label="1997" />
      <MinStack ts={tt} t0={T_15 - 0.1} n={15} gap={0.045} glowAt={T_ONE} x={BIG.x} z={BIG.z} label="2024" />
    </group>; },
  cast: [shift(alfMid(S(3) - 0.05), S(5) - S(3))],
};
// 8: relief
const shotD: Shot = {
  id: 'relief', t0: S(8) - 0.1, t1: S(9) - 0.05,
  cam: [[0, cam([0.1, 1.5, 2.9], [0.05, 1.42, 0.55], 38)], [E(8) - S(8) + 0.3, cam([0.1, 1.48, 2.6], [0.05, 1.42, 0.55], 38), 'lin']],
  set: (c) => <group><Pub t={c.t} /></group>,
  cast: [actor('lead', [[0, { x: 0, z: 0.55, face: 'sad', ...ARMS, shR: [55, 10], elR: 95, headNod: 18, shrug: 0.6 }], [at(8, 'broke') - S(8) + 0.1, { face: 'disbelief', shrug: 0 }], [at(8, 'broke') - S(8) + 0.7, { face: 'happy', headNod: 0, headTilt: 8, shR: [20, 30], elR: 60 }]],
    { heldR: (ts) => ts < at(8, 'broke') - S(8) + 0.6 ? <group scale={2.4} position={[0, 0.05, 0.08]}><Wallet open={prog(ts, 0.1, 0.5, 'out')} /></group> : null })],
};
// 9-13: whip to the street; the approved towers
const A = { x: -0.88, z: 0.95 }, Bt = { x: 1.08, z: 0.95 };
const alfStreet = (t0: number) => actor('lead', [
  [0, { x: 0.08, z: 1.6, ry: 0, face: 'neutral', headTurn: -20, turnY: -0.15, ...ARMS }],
  [T_35 - t0, { headTurn: -28, face: 'thinking' }],
  [T_76 - t0 - 0.2, { headTurn: 0, turnY: 0, face: 'neutral' }],
  [T_76 - t0 + 0.3, { headTurn: 30, turnY: 0.2, face: 'worried', headNod: -10 }],
  [S(12) - t0, { headTurn: 34, headNod: -24, face: 'shock', spine: -10, shL: [40, 30], elL: 60, shR: [40, 30], elR: 60, z: 1.85 }, 'out'],
  [E(12) - t0, { face: 'shock' }],
  [S(13) - t0 + 0.5, { headNod: -30, spine: -6, face: 'worried' }],
]);
const towers = (tt: number) => <group>
  <Tower ts={tt} t0={T_35} gap={0.17} total={3.5} c={NAVY} x={A.x} z={A.z} label="a" year="1997" />
  <Tower ts={tt} t0={T_76 - 0.15} gap={0.11} total={7.6} c={RED} x={Bt.x} z={Bt.z} label="b" year="2025" />
</group>;
const shotE: Shot = {
  id: 'towers', t0: S(9) - 0.05, t1: S(14) - 0.05,
  cam: [[0, cam([-2.6, 1.3, 5.2], [-3.5, 1.2, 1.0], 50)], [0.45, cam([0.2, 1.1, 6.0], [0.1, 1.2, 1.0], 52), 'out'], [S(12) - S(9), cam([0.35, 0.85, 6.1], [0.12, 1.3, 1.0], 55), 'lin'],
    [S(13) - S(9), cam([0.35, 0.85, 6.1], [0.12, 1.3, 1.0], 55)], [S(14) - S(9), cam([0.6, 2.6, 5.4], [0.6, 2.4, 1.0], 55), 'io']],
  set: (c) => <group><Street t={c.t} night={0.3} />{towers(c.t)}
    {Array.from({ length: 18 }).map((_, i) => { const t0 = S(13) - 0.1 + i * 0.12, u = prog(c.t, t0, t0 + 0.9, 'io'); return c.t > t0 && u < 1 ? <FallingNote key={i} from={[0.15 + (i % 3) * 0.08, 1.15, 1.75]} to={[Bt.x + ((i % 5) - 2) * 0.08, 7.6 * 0.3 + 0.15, Bt.z]} u={u} spin={1 + (i % 4)} s={2.2} /> : null; })}
  </group>,
  cast: [alfStreet(S(9) - 0.05)],
};
// Nan on her doorstep
const shotF: Shot = {
  id: 'nan', t0: S(14) - 0.05, t1: S(15) - 0.05,
  cam: [[0, cam([0.6, 1.25, 3.4], [0.1, 1.05, 0.6], 40)], [E(14) - S(14) + 0.4, cam([0.55, 1.2, 3.0], [0.1, 1.05, 0.6], 40), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.3} /></group>,
  cast: [actor('nan', [[0, { x: 0.1, z: 0.45, ry: -0.2, face: 'warm', shL: [10, 8], elL: 20, shR: [30, 10], elR: 95, headTilt: 6 }], [0.9, { face: 'smug', headNod: 6 }]], { seed: 1.1, heldR: () => <Teacup /> })],
};
// 15-16: the man in the suit wags his finger at Alfie's beer; Alfie shows him the chart
const suit = (t0: number): Actor => ({ who: 'suit', look: SUIT, seed: 2.3, keys: [
  [0, { x: -0.55, z: 0.5, ry: 0.5, face: 'smug', shL: [8, 8], elL: 15, shR: [70, 20], elR: 60, handR: 'point' }],
  ...[0.25, 0.5, 0.75, 1.0, 1.25, 1.5].map((d, i) => [d, { elR: i % 2 ? 60 : 40 }] as Key3),
  [S(16) - t0 + 0.3, { face: 'disbelief', shR: [10, 8], elR: 15, handR: 'open', headNod: -8 }],
] });
const alfPhone = (t0: number) => actor('lead', [
  [0, { x: 0.5, z: 0.6, ry: -0.45, face: 'bored', ...ARMS, shR: [40, 10], elR: 70 }],
  [S(16) - t0, { face: 'smug', shR: [80, 10], elR: 40, shL: [8, 8] }, 'out'],
], { heldR: (ts) => ts < S(16) - t0 ? <Pint /> : <Phone /> });
const PhoneCharts: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.25, 'back');
  const bar = (h: number, c: string, lab: string, v: string) => <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: 180 }}>
    <div style={{ fontSize: 52, fontWeight: 900, color: c }}>{v}</div>
    <div style={{ width: 120, height: h * 1.3 * k, background: c, borderRadius: 8 }} /><div style={{ fontSize: 40, fontWeight: 800, color: '#333', marginTop: 6 }}>{lab}</div></div>;
  return <div style={{ position: 'absolute', left: 150, top: 380, width: 780, height: 1200, background: '#111', borderRadius: 56, padding: 18, transform: `translateY(${(1 - k) * 600}px) rotate(${(1 - k) * 8}deg)`, boxShadow: '0 30px 60px rgba(0,0,0,.5)' }}>
    <div style={{ background: '#F6F2E8', borderRadius: 40, width: '100%', height: '100%', fontFamily: 'Inter', padding: '40px 20px', boxSizing: 'border-box' }}>
      <div style={{ fontSize: 54, fontWeight: 900, color: '#111', textAlign: 'center' }}>A BEER: minutes of work</div>
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'flex-end', height: 300, gap: 50, marginTop: 10 }}>{bar(130, '#2F6B4F', '1997', '14')}{bar(140, '#2F6B4F', '2024', '15')}</div>
      <div style={{ fontSize: 54, fontWeight: 900, color: '#111', textAlign: 'center', marginTop: 40 }}>A HOME: years of pay</div>
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'flex-end', height: 470, gap: 50, marginTop: 10 }}>{bar(130, NAVY, '1997', '3.5')}{bar(282, RED, '2025', '7.6')}</div>
      <div style={{ fontSize: 32, fontWeight: 700, color: '#666', textAlign: 'center', marginTop: 20 }}>Source: ONS</div>
    </div></div>;
};
const shotG: Shot = {
  id: 'suit', t0: S(15) - 0.05, t1: S(17) - 0.05,
  cam: [[0, cam([0.0, 1.45, 4.6], [0, 1.25, 0.5], 42)], [S(17) - S(15), cam([0.0, 1.45, 4.3], [0, 1.25, 0.5], 42), 'lin']],
  set: (c) => <group><Pub t={c.t} /></group>,
  cast: [suit(S(15) - 0.05), alfPhone(S(15) - 0.05)],
  overlay: (c) => <PhoneCharts t={c.t} at={S(16) + 0.1} />,
};
// 17: the beer stacks look tiny next to the house tower
const shotH: Shot = {
  id: 'compare', t0: S(17) - 0.05, t1: S(18) - 0.05,
  cam: [[0, cam([0.2, 1.6, 6.6], [0.1, 1.4, 1.0], 55)], [S(18) - S(17), cam([0.2, 1.5, 7.2], [0.1, 1.35, 1.0], 55), 'lin']],
  set: (c) => { const shrink = 1 - 0.55 * prog(c.t, at(17, 'Homes') - 0.6, at(17, 'Homes'), 'io');
    return <group><Street t={c.t} night={0.3} />{towers(99)}
      <group position={[-0.35, 0, 2.3]} scale={shrink}><BeerGlass h={SMALL_H * 0.5} r={0.14} /></group>
      <group position={[0.15, 0, 2.3]} scale={shrink}><BeerGlass h={GLASS_H * 0.5} r={0.14} /></group>
    </group>; },
  cast: [actor('lead', [[0, { x: 0.65, z: 2.0, face: 'smug', headTurn: 20, ...ARMS, shL: [30, 40], elL: 90, shR: [30, 40], elR: 90, twL: 40, twR: 40 }]])],
};
// 18-19: the friends still blame the beer; Alfie, calm
const mateMoan: Actor = { who: 'mate', seed: 2.2, keys: [
  [0, { x: -0.38, z: 0.45, ry: 0.35, face: 'angry', shL: [60, 10], elL: 70, shR: [8, 8], elR: 30, handL: 'point' }],
  [0.4, { shL: [70, 10], elL: 40 }], [0.8, { shL: [60, 10], elL: 70 }], [1.2, { shL: [75, 15], elL: 35 }], [1.7, { face: 'sad', shL: [10, 8], elL: 20 }],
], heldR: () => <Pint /> };
const shotI: Shot = {
  id: 'friends', t0: S(18) - 0.05, t1: S(20) - 0.05,
  cam: [[0, cam([0.0, 1.45, 4.6], [0, 1.25, 0.4], 42)], [S(19) - S(18), cam([0.0, 1.45, 4.3], [0, 1.25, 0.4], 42), 'lin'], [S(20) - S(18), cam([0.5, 1.55, 2.8], [0.55, 1.45, 0.45], 38), 'out']],
  set: (c) => <group><Pub t={c.t} /></group>,
  cast: [mateMoan, { who: 'friend', look: FRIEND, seed: 7.3, mute: true, keys: [[0, { x: -0.62, z: 1.45, ry: 0.4, face: 'angry', shL: [8, 8], elL: 15, shR: [55, 15], elR: 75, handR: 'point' }], [0.5, { shR: [70, 15], elR: 45 }], [1.0, { shR: [55, 15], elR: 75 }], [1.5, { face: 'sad', shR: [10, 8], elR: 20 }]], heldL: () => <Pint /> }, actor('lead', [[0, { x: 0.5, z: 0.5, ry: -0.3, face: 'neutral', ...ARMS }], [S(19) - S(18), { face: 'smug', ry: 0, headTurn: 0, headTilt: 6 }]])],
};
// 20-21: send it to Dad; Dad's "in my day"; Alfie's eye-roll
const ShareSheet: React.FC<{ t: number; at: number; pick: number }> = ({ t, at, pick }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.25, 'out'), sel = t > pick;
  const who = ['Mum', 'Dad', 'Group chat', 'Nan'];
  return <div style={{ position: 'absolute', left: 60, right: 60, bottom: 200, background: '#FFFFFF', borderRadius: 40, padding: 34, transform: `translateY(${(1 - k) * 700}px)`, fontFamily: 'Inter', boxShadow: '0 -10px 40px rgba(0,0,0,.4)' }}>
    <div style={{ fontSize: 40, fontWeight: 900, color: '#111', marginBottom: 24 }}>Send to</div>
    <div style={{ display: 'flex', justifyContent: 'space-between' }}>{who.map((n, i) => <div key={n} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: 200 }}>
      <div style={{ width: 130, height: 130, borderRadius: 65, background: ['#F7B2DC', '#9FD0FF', '#BDE58F', '#FFC94D'][i], border: sel && i === 1 ? '8px solid #1E5BC6' : '8px solid transparent', transform: sel && i === 1 ? 'scale(1.12)' : 'none', fontSize: 60, fontWeight: 900, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{n[0]}</div>
      <div style={{ fontSize: 30, fontWeight: 800, marginTop: 10, color: '#222' }}>{n}</div></div>)}</div></div>;
};
const shotJ: Shot = {
  id: 'share', t0: S(20) - 0.05, t1: S(21) - 0.05,
  cam: [[0, cam([0.2, 1.45, 2.9], [0.1, 1.3, 0.55], 40)], [S(21) - S(20), cam([0.2, 1.45, 2.7], [0.1, 1.3, 0.55], 40), 'lin']],
  set: (c) => <group><Pub t={c.t} /></group>,
  cast: [actor('lead', [[0, { x: 0, z: 0.55, face: 'happy', ...ARMS, shR: [70, 10], elR: 70, headNod: 14 }]], { heldR: () => <Phone /> })],
  overlay: (c) => <><ShareSheet t={c.t} at={S(20) + 0.2} pick={T_DAD} /><FollowPop t={c.t} at={at(20, 'follow')} /></>,
};
const FollowPop: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.15) return null; const k = prog(t, at - 0.15, at + 0.1, 'back'), done = t > at + 0.35;
  return <div style={{ position: 'absolute', left: 190, right: 190, top: 420, transform: `scale(${k})`, background: done ? '#2A2A30' : '#E8263A', borderRadius: 60, padding: '30px 0', textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.45)' }}>{done ? 'Following ✓' : '+ Follow'}</div>;
};
const DadBubble: React.FC<{ t: number; at: number; until: number }> = ({ t, at, until }) => {
  if (t < at || t > until) return null; const k = prog(t, at, at + 0.2, 'back');
  return <div style={{ position: 'absolute', left: 80, top: 430, width: 560, transform: `scale(${k})`, transformOrigin: '20% 100%', background: '#fff', border: '6px solid #111', borderRadius: 40, padding: '26px 30px', fontFamily: 'Inter', fontWeight: 900, fontSize: 56, lineHeight: 1.1, color: '#111' }}>"In my day, a beer was £1.81!"</div>;
};
const EyeRoll: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.22, 'back'), sh = Math.sin((t - at) * 40) * Math.exp(-(t - at) * 6) * 10;
  return <div style={{ position: 'absolute', left: 0, right: 0, top: 960 + 300 - 240, textAlign: 'center', fontSize: 420 * (0.3 + 0.7 * k), lineHeight: 1, transform: `rotate(${sh}deg)`, fontFamily: 'Noto Color Emoji' }}>🙄</div>;
};
const shotK: Shot = {
  id: 'dad', t0: S(21) - 0.05, t1: S(22) - 0.05,
  cam: [[0, cam([0.0, 1.45, 4.4], [0, 1.25, 0.45], 42)], [S(22) - S(21), cam([0.0, 1.45, 4.1], [0, 1.25, 0.45], 42), 'lin']],
  set: (c) => <group><Pub t={c.t} /></group>,
  cast: [{ who: 'dad', look: DAD, seed: 3.1, keys: [[0, { x: -0.5, z: 0.5, ry: 0.45, face: 'happy', shL: [50, 20], elL: 60, shR: [8, 8], elR: 30, handL: 'open' }], [0.5, { shL: [70, 30], elL: 40 }], [1.0, { shL: [50, 20], elL: 70 }], [1.5, { shL: [75, 30], elL: 35, face: 'smug' }]], heldR: () => <Pint /> },
    actor('lead', [[0, { x: 0.5, z: 0.55, ry: -0.4, face: 'neutral', ...ARMS }], [T_CLASSIC - S(21), { face: 'bored', headNod: -6, headTilt: 10 }]])],
  overlay: (c) => <><DadBubble t={c.t} at={S(21)} until={T_CLASSIC - 0.1} /><EyeRoll t={c.t} at={T_CLASSIC} /></>,
};
// 22: the rent letter slides under Nan's door
const shotL: Shot = {
  id: 'rent', t0: S(22) - 0.05, t1: S(23) - 0.05,
  cam: [[0, cam([0.0, 0.7, 2.0], [0.0, 0.06, 0.6], 44)], [S(23) - S(22), cam([0.0, 0.66, 1.85], [0.03, 0.06, 0.55], 42), 'lin']],
  set: (c) => { const u = prog(c.ts, 0.2, 1.6, 'io');
    const lab = textTexture('rentlbl', { w: 256, h: 96, bg: '#E3D3A6', lines: [{ text: 'RENT', x: 128, y: 62, size: 64, color: RED, weight: 900 }] });
    return <group><Street t={c.t} night={0.3} />
      <group position={[-0.12, 0.06, lerp(0.9, 0.3, u)]} scale={1.5}><Envelope fat={0.3} />
        <mesh position={[0, 0.03, 0.01]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[0.2, 0.075]} /><meshBasicMaterial map={lab} /></mesh></group>
      <group position={[0.1, 0.06, lerp(1.1, 0.75, prog(c.ts, 0.4, 2.2, 'io'))]} scale={1.35}><Envelope fat={0.3} />
        <mesh position={[0, 0.03, 0.01]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[0.2, 0.075]} /><meshBasicMaterial map={textTexture('paylbl', { w: 256, h: 96, bg: '#E3D3A6', lines: [{ text: 'PAY', x: 128, y: 62, size: 64, color: '#2F6B4F', weight: 900 }] })} /></mesh></group>
    </group>; },
  cast: [],
};
// 23: back at the bar, the glass starts to rise again (loops to the start)
const shotM: Shot = {
  id: 'loop', t0: S(23) - 0.05, t1: TOTAL + 1, cam: camBar(0, 3),
  set: (c) => <group><Pub t={c.t} /><group position={[BIG.x, 0, BIG.z]}>{prog(c.ts, 0.4, 1.8, 'in') > 0.08 ? <BeerGlass h={GLASS_H * 0.5 * prog(c.ts, 0.4, 1.8, 'in')} r={0.34} /> : null}</group></group>,
  cast: [actor('lead', [[0, { x: 0, z: 0.55, face: 'happy', ...ARMS, shR: [55, 10], elR: 70, handR: 'open' }]], { heldR: () => <Card /> })],
};

export const ep22 = makeEpisode3({ id: 'ep22', shots: [shotA, shotB, shotC, shotD, shotE, shotF, shotG, shotH, shotI, shotJ, shotK, shotL, shotM], words: W, total: TOTAL, caps: 'centre' });

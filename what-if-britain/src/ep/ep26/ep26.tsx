// What If Britain EP26 "Shrinkflation: same price, smaller snack" (24 Dec 2026). Narrator-led, kit3 + the time-travel spice.
// Facts (src/episodes/ep26/facts.md): ONS 24 Jul 2017 (85g -> 80g example = about 6% more; chocolate & sweets index 1.22
// points above the unadjusted one, Jan 2012 - Jun 2017); ONS 21 Jan 2019 (206 products shrank, 79 grew, Sep 2015 - Jun 2017,
// 2.6 times as many). UK. Generic snacks only, no brands.
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep26/words.json';
import lines from '../../episodes/ep26/lines.json';
import { makeEpisode3, cam, Shot, Actor, Key3, prog, lerp, clamp } from '../kit3';
import { Street } from '../../worlds/outdoor';
import { textTexture } from '../../kit/text';
import { Look } from '../../cast/Person';
import { CAST } from '../../cast/cast';
import { CornerShop, NanKitchen, SHOPKEEPER, Teacup, Magnifier } from '../ep21/sets2';
import { Envelope, Clipboard } from '../ep21/sets';
import { withTimeTravel, PastRange, RW, RW_LEAD } from './timeTravel';

const PI = Math.PI;
type Wd = { text: string; start: number; end: number; speaker: string; line: number };
const W = (words as unknown as Wd[]).map((w) => ({ ...w, speaker: w.speaker === 'michael' ? 'narrator' : w.speaker }));
const LN = lines as unknown as { i: number; start: number; end: number }[];
const S = (n: number) => LN[n - 1].start, E = (n: number) => LN[n - 1].end;
const at = (line: number, txt: string) => {
  const w = W.find((x) => x.line === line && x.text.replace(/\*/g, '').replace(/[.,?!:]+$/, '').toLowerCase().startsWith(txt.toLowerCase()));
  if (!w) throw new Error(`no word "${txt}" in line ${line}`);
  return w.start;
};
const NL = LN.length;
export const TOTAL26 = E(NL) + 0.2;
const NAVY = '#12264D', RED = '#C8102E', CREAM = '#F4EAD5', GOLD = '#FFD400', CHOC = '#5A3320', WRAP = '#E2562B', TEAL = '#1F7A7A';

// ---------- the time travel: back to 2015 on the year word, forward on "today" ----------
const T_2015 = at(6, '2015'), T_TODAY = at(12, 'today');
const R1 = T_2015 - RW_LEAD + RW; // the rewind ends here: the past shot starts
export const PAST: PastRange[] = [[T_2015, T_TODAY, 'rewind']];

// ---------- guests ----------
const CHECKER: Look = { name: 'Checker', skin: '#D9A47E', skinShade: '#C48F6A', hair: '#2A1E18', hairStyle: 'bun', eyes: '#3A2A20',
  jacket: '#2F4E7A', jacketTrim: '#243D60', top: '#F2F2F2', legs: '#2A2E38', shoes: '#1A1A1A', sole: '#111', height: 1.68, build: 0.95, collar: 'harrington', glasses: true };
const MUM: Look = { name: 'Mum', skin: '#EBC2A4', skinShade: '#D6AC8E', hair: '#7A4A2A', hairStyle: 'bun', eyes: '#4A6A5A',
  jacket: '#C9566B', jacketTrim: '#A8445A', top: '#F4EEDF', legs: '#3E4656', shoes: '#3A2C22', sole: '#2A201A', height: 1.66, build: 1.02, collar: 'cardigan', belly: 0.3 };
// Alfie in 2015: man bun, giant glasses, a handlebar moustache and a lumberjack shirt (accessory + look override, same rig)
const ALFIE_2015: Look = { ...CAST.lead, hairStyle: 'bun', glasses: true, glassesSize: 1.7, top: '#B23A3A', jacket: '#3E5A3A', jacketTrim: '#2E4430' };
const Moustache: React.FC = () => (
  <group position={[0, -0.038, 0.128]}>
    {[-1, 1].map((s) => (
      <group key={s}>
        <mesh position={[s * 0.032, 0, 0]} rotation={[0, 0, s * 0.25]} scale={[1, 0.55, 0.6]}><capsuleGeometry args={[0.018, 0.04, 6, 12]} /><meshStandardMaterial color="#2A1A10" roughness={0.9} /></mesh>
        <mesh position={[s * 0.07, 0.018, -0.004]} rotation={[0, 0, s * -0.9]} scale={[1, 0.6, 0.6]}><capsuleGeometry args={[0.011, 0.03, 6, 10]} /><meshStandardMaterial color="#2A1A10" roughness={0.9} /></mesh>
      </group>
    ))}
  </group>
);
const Crumbs: React.FC<{ n?: number; spread?: number; y?: number; z?: number }> = ({ n = 9, spread = 0.05, y = -0.08, z = 0.12 }) => (
  <group position={[0, y, z]}>{Array.from({ length: n }).map((_, i) => (
    <mesh key={i} position={[spread * Math.cos(i * 2.4) * (0.4 + (i % 3) * 0.3), 0.012 * Math.sin(i * 1.7), 0.004 * (i % 2)]}><boxGeometry args={[0.012, 0.009, 0.008]} /><meshStandardMaterial color="#D9A55A" roughness={0.9} /></mesh>
  ))}</group>
);

// ---------- props ----------
const barTex = () => textTexture('chocbar26', { w: 512, h: 224, bg: WRAP, lines: [{ text: 'CHOC', x: 256, y: 120, size: 130, color: CREAM, weight: 900 }, { text: 'MILK CHOCOLATE', x: 256, y: 190, size: 34, color: '#FFE2B0', weight: 800 }] });
/** a generic chocolate bar: orange wrapper, "CHOC" (no brand). k = how much it has shrunk (1 = full size). */
const ChocBar: React.FC<{ s?: number; k?: number; ghost?: boolean }> = ({ s = 1, k = 1, ghost }) => (
  <group scale={s}>
    <group scale={[k, 1, 1]}>
      <mesh><boxGeometry args={[0.17, 0.075, 0.018]} /><meshStandardMaterial color={WRAP} roughness={0.45} /></mesh>
      <mesh position={[0, 0, 0.0095]}><planeGeometry args={[0.165, 0.072]} /><meshStandardMaterial map={barTex()} roughness={0.5} /></mesh>
      {[-1, 1].map((e) => <mesh key={e} position={[e * 0.088, 0, 0]}><boxGeometry args={[0.012, 0.082, 0.012]} /><meshStandardMaterial color="#C9C9CC" metalness={0.7} roughness={0.3} /></mesh>)}
    </group>
    {ghost ? <mesh><boxGeometry args={[0.17 * 1.12, 0.075 * 1.08, 0.02]} /><meshBasicMaterial color="#FFFFFF" wireframe transparent opacity={0.85} /></mesh> : null}
  </group>
);
const sign = (key: string, w: number, h: number, bg: string, ls: { text: string; y: number; size: number; color: string; font?: 'Inter' | 'JetBrains Mono' }[]) =>
  textTexture(key, { w, h, bg, lines: ls.map((l) => ({ ...l, x: w / 2, weight: 900 })) });
const Plane: React.FC<{ p: [number, number, number]; w: number; h: number; tex: THREE.Texture | null; rot?: [number, number, number]; glow?: boolean }> = ({ p, w, h, tex, rot, glow = true }) => (
  <mesh position={p} rotation={rot}><planeGeometry args={[w, h]} />{glow ? <meshBasicMaterial map={tex ?? undefined} toneMapped={false} side={THREE.DoubleSide} /> : <meshStandardMaterial map={tex ?? undefined} roughness={0.7} />}</mesh>
);
const SamePrice: React.FC<{ glow?: number }> = ({ glow = 0 }) => (
  <group>
    <mesh position={[0, -0.25, 0]}><cylinderGeometry args={[0.012, 0.012, 0.5, 8]} /><meshStandardMaterial color="#888" /></mesh>
    <Plane p={[0, 0.08, 0]} w={0.62} h={0.31} tex={sign('sameprice', 512, 256, GOLD, [{ text: 'SAME', y: 112, size: 120, color: '#111' }, { text: 'PRICE', y: 220, size: 92, color: RED }])} />
    {glow > 0 ? <mesh position={[0, 0.08, -0.01]}><planeGeometry args={[0.7 + 0.1 * glow, 0.39 + 0.1 * glow]} /><meshBasicMaterial color="#FFFFFF" transparent opacity={0.35 * glow} /></mesh> : null}
  </group>
);
/** the giant kitchen scale: a platform and a readout that counts the grams */
const Scale: React.FC<{ g: number }> = ({ g }) => (
  <group>
    <mesh position={[0, 0.06, 0]} castShadow><boxGeometry args={[2.2, 0.12, 0.9]} /><meshStandardMaterial color="#E9E6DF" roughness={0.35} /></mesh>
    <mesh position={[0, 0.125, 0]}><boxGeometry args={[2.05, 0.012, 0.78]} /><meshStandardMaterial color="#BFC4C9" metalness={0.6} roughness={0.25} /></mesh>
    <mesh position={[0, 0.07, 0.47]}><boxGeometry args={[0.7, 0.1, 0.04]} /><meshStandardMaterial color="#1B1D22" /></mesh>
    <Plane p={[0, 0.07, 0.492]} w={0.62} h={0.085} tex={sign(`scale${g}`, 512, 72, '#0E1A12', [{ text: `${g}g`, y: 40, size: 64, color: '#7CFFA0', font: 'JetBrains Mono' }])} />
    <Plane p={[0, 0.78, 0.25]} w={0.7} h={0.25} tex={sign(`scalebig${g}`, 512, 180, '#0E1A12', [{ text: `${g}g`, y: 108, size: 150, color: '#7CFFA0', font: 'JetBrains Mono' }])} />
  </group>
);
/** the price per gram as a block chart: the old price, and the thin gold slice of +6% on top */
const PerGram: React.FC<{ u: number; glow: number }> = ({ u, glow }) => (
  <group>
    <mesh position={[0, 0.6, 0]}><boxGeometry args={[0.5, 1.2, 0.5]} /><meshStandardMaterial color={NAVY} roughness={0.55} /></mesh>
    <Plane p={[0, 0.6, 0.252]} w={0.44} h={0.5} tex={sign('pergram', 256, 288, NAVY, [{ text: 'PRICE', y: 90, size: 56, color: CREAM }, { text: 'PER', y: 160, size: 56, color: CREAM }, { text: 'GRAM', y: 230, size: 56, color: CREAM }])} glow={false} />
    {u > 0.05 ? <group position={[0, 1.2 + 0.075 * u, 0]} scale={[1, u, 1]}>
      <mesh><boxGeometry args={[0.5, 0.15, 0.5]} /><meshStandardMaterial color={GOLD} emissive="#FFB000" emissiveIntensity={0.3 + 0.5 * glow} roughness={0.4} /></mesh>
    </group> : null}
    {u > 0.5 ? <Plane p={[0, 1.62, 0]} w={0.7} h={0.35} tex={sign('plus6', 512, 256, GOLD, [{ text: '+6%', y: 150, size: 190, color: '#111' }])} /> : null}
  </group>
);
const Phone: React.FC = () => (
  <group rotation={[0.1, 0, 0]}>
    <mesh><boxGeometry args={[0.075, 0.15, 0.009]} /><meshStandardMaterial color="#15161A" roughness={0.3} /></mesh>
    <mesh position={[0, 0, 0.005]}><planeGeometry args={[0.066, 0.14]} /><meshStandardMaterial color="#9FD0FF" emissive="#6FA8E0" emissiveIntensity={0.7} /></mesh>
  </group>
);
const Scanner: React.FC = () => (
  <group rotation={[0.4, 0, 0]}>
    <mesh><boxGeometry args={[0.07, 0.16, 0.035]} /><meshStandardMaterial color="#F2C200" roughness={0.5} /></mesh>
    <mesh position={[0, 0.03, 0.018]}><planeGeometry args={[0.055, 0.06]} /><meshStandardMaterial color="#9FE0B0" emissive="#5FC080" emissiveIntensity={0.8} /></mesh>
  </group>
);
const CrispBag: React.FC<{ k?: number; empty?: boolean }> = ({ k = 1, empty }) => (
  <group scale={[k, k, empty ? 0.25 : k]} rotation={[0, 0, empty ? PI : 0]}>
    <mesh scale={[1, 1, 0.45]}><sphereGeometry args={[0.1, 20, 14]} /><meshStandardMaterial color="#F2C14E" roughness={0.35} metalness={0.3} /></mesh>
    <mesh position={[0, 0.095, 0]}><boxGeometry args={[0.15, 0.02, 0.03]} /><meshStandardMaterial color="#D9A53A" /></mesh>
    <mesh position={[0, 0, 0.046]}><planeGeometry args={[0.11, 0.06]} /><meshBasicMaterial map={sign('crisps26', 256, 128, '#C8102E', [{ text: 'CRISPS', y: 78, size: 64, color: '#FFF' }])} /></mesh>
  </group>
);
const Biscuit: React.FC<{ thin?: number }> = ({ thin = 1 }) => (
  <mesh rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.045, 0.045, 0.012 * thin, 24]} /><meshStandardMaterial color="#D6A257" roughness={0.9} /></mesh>
);
const EmptyTin: React.FC = () => (
  <group>
    <mesh position={[0, 0.06, 0]}><cylinderGeometry args={[0.13, 0.13, 0.12, 32, 1, true]} /><meshStandardMaterial color="#2D4F8E" metalness={0.4} roughness={0.4} side={THREE.DoubleSide} /></mesh>
    <mesh position={[0, 0.004, 0]} rotation={[-PI / 2, 0, 0]}><circleGeometry args={[0.13, 32]} /><meshStandardMaterial color="#1E3A6A" /></mesh>
    <group position={[0.2, 0.02, 0.06]} rotation={[0.1, 0.4, -1.3]}><mesh><cylinderGeometry args={[0.137, 0.137, 0.03, 32]} /><meshStandardMaterial color="#B3262E" metalness={0.3} roughness={0.4} /></mesh></group>
  </group>
);
/** a shop shelf unit full of chocolate bars; shrink(i) gives each bar's size */
const BarShelf: React.FC<{ rows?: number; cols?: number; shrink?: (i: number) => number; label?: boolean }> = ({ rows = 3, cols = 9, shrink, label = true }) => (
  <group>
    <mesh position={[0, 0.9, -0.2]}><boxGeometry args={[2.3, 1.8, 0.05]} /><meshStandardMaterial color="#D8CDB5" /></mesh>
    {Array.from({ length: rows }).map((_, r) => (
      <group key={r} position={[0, 0.45 + 0.42 * r, 0]}>
        <mesh><boxGeometry args={[2.3, 0.03, 0.42]} /><meshStandardMaterial color="#B7A27F" /></mesh>
        <mesh position={[0, -0.02, 0.215]}><boxGeometry args={[2.3, 0.06, 0.01]} /><meshStandardMaterial color="#F4F1EA" /></mesh>
        {Array.from({ length: cols }).map((_, i) => {
          const k = shrink ? shrink(r * cols + i) : 1;
          return <group key={i} position={[-1.0 + (2.0 * i) / (cols - 1), 0.12, 0.05]} rotation={[-0.25, 0, PI / 2]}><ChocBar s={1.25} k={k} /></group>;
        })}
      </group>
    ))}
    {label ? <Plane p={[-0.3, 1.88, -0.15]} w={0.95} h={0.3} tex={sign('aislechoc2', 512, 160, '#4A2A5A', [{ text: 'CHOCOLATE', y: 70, size: 66, color: '#FFFFFF' }, { text: '& SWEETS', y: 135, size: 52, color: '#FFD400' }])} /> : null}
  </group>
);
/** one bin of packs: n packs drop in one by one from t0, gap apart, stacked 4 x 4 a layer */
const PackBin: React.FC<{ ts: number; t0: number; n: number; gap: number; label: string; c: string; x: number }> = ({ ts, t0, n, gap, label, c, x }) => {
  const out = [];
  for (let i = 0; i < n; i++) {
    const ti = t0 + i * gap; if (ts < ti) break;
    const u = prog(ts, ti, ti + 0.18, 'in');
    const layer = Math.floor(i / 16), j = i % 16;
    out.push(<mesh key={i} position={[-0.27 + 0.18 * (j % 4), 0.06 + layer * 0.115 + (1 - u) * 1.8, -0.27 + 0.18 * Math.floor(j / 4)]} rotation={[0, (i * 0.7) % 0.6 - 0.3, 0]}>
      <boxGeometry args={[0.16, 0.1, 0.12]} /><meshStandardMaterial color={['#D9473B', '#F2C14E', '#3A7CC1', '#4FA36B', '#E58B3A'][i % 5]} roughness={0.5} />
    </mesh>);
  }
  return (
    <group position={[x, 0, 0]}>
      {out}
      <mesh position={[0, 0.85, 0]}><boxGeometry args={[0.78, 1.7, 0.78]} /><meshPhysicalMaterial color="#FFFFFF" transparent opacity={0.12} roughness={0.05} depthWrite={false} /></mesh>
      <Plane p={[0, 1.95, 0]} w={0.9} h={0.3} tex={sign(`bin${label}`, 512, 170, c, [{ text: label, y: 110, size: 100, color: '#FFFFFF' }])} />
    </group>
  );
};

// ---------- colour overlays that stay in colour through the B&W (chart numbers) ----------
const OUT = '-3px 0 0 #000, 3px 0 0 #000, 0 -3px 0 #000, 0 3px 0 #000';
const Card: React.FC<{ t: number; at: number; until: number; left?: number; top?: number; width?: number; bg: string; big: string; small: string; color?: string }> = ({ t, at, until, left = 60, top = 120, width = 440, bg, big, small, color = '#fff' }) => {
  if (t < at || t >= until) return null;
  const k = prog(t, at, at + 0.2, 'back'), o = 1 - prog(t, until - 0.15, until);
  return <div style={{ position: 'absolute', left, top, width, transform: `scale(${0.5 + 0.5 * k}) rotate(${(1 - k) * -6}deg)`, opacity: clamp(k * 2) * o, background: bg, border: '6px solid #111', borderRadius: 26, padding: '14px 10px 18px', textAlign: 'center', fontFamily: 'Inter', boxShadow: '0 12px 0 rgba(0,0,0,.35)' }}>
    <div style={{ fontSize: 120, fontWeight: 900, lineHeight: 1, color, textShadow: color === '#fff' ? OUT : undefined }}>{big}</div>
    <div style={{ fontSize: 38, fontWeight: 800, color, marginTop: 6, opacity: 0.95 }}>{small}</div>
  </div>;
};
const count = (t: number, t0: number, gap: number, n: number) => (t < t0 ? 0 : Math.min(n, Math.floor((t - t0) / gap) + 1));
const T_206 = at(7, '206'), T_79 = at(8, '79'), T_26 = at(9, '2.6'), T_WORST = at(10, 'worst'), T_CHOC = at(10, 'Chocolate'), T_12 = at(11, '1.2%');
const GAP_A = 0.012, GAP_B = 0.018;
const keep = (t: number) => (<>
  <Card t={t} at={T_206 - 0.1} until={S(10) - 0.05} bg={RED} big={`${count(t, T_206 - 0.25, GAP_A, 206)}`} small="GOT SMALLER" />
  <Card t={t} at={T_79 - 0.1} until={S(10) - 0.05} left={580} bg={'#2F6B4F'} big={`${count(t, T_79 - 0.25, GAP_B, 79)}`} small="GOT BIGGER" />
  <Card t={t} at={T_26 - 0.05} until={S(10) - 0.05} left={250} top={1420} width={580} bg={GOLD} big="2.6×" small="MORE SHRINKING" color="#111" />
  <Card t={t} at={T_12 - 0.15} until={S(12) + 0.25} left={140} top={160} width={800} bg={RED} big="+1.2%" small="REAL PRICE · CHOC & SWEETS · 2012–17" />
  {t >= T_206 - 0.1 && t < S(10) - 0.05 ? <div style={{ position: 'absolute', left: 0, right: 0, top: 1790, textAlign: 'center', fontFamily: 'Inter', fontWeight: 800, fontSize: 34, color: '#fff', textShadow: OUT }}>UK products, Sep 2015 – Jun 2017 · Source: ONS</div> : null}
</>);

// ---------- helpers ----------
const actor = (who: string, keys: Key3[], extra: Partial<Actor> = {}): Actor => ({ who, seed: 0.4, keys, ...extra });
const ARMS = { shL: [8, 8] as [number, number], elL: 15, shR: [8, 8] as [number, number], elR: 15 };
const HOLD_UP = { shR: [48, 12] as [number, number], elR: 85, twR: 15 };
const rel = (t0: number, keys: Key3[]): Key3[] => keys.map(([t, p, e]) => [t - t0, p, e]);
const keeper = (keys: Key3[]): Actor => ({ who: 'shopkeeper', look: SHOPKEEPER, seed: 4.1, mute: true, keys });
const KEEP = { x: 0.95, y: 0, z: -1.32, ry: 0, face: 'bored' as const, shL: [22, 14] as [number, number], elL: 112, twL: 65, shR: [22, 14] as [number, number], elR: 112, twR: 65, headNod: 6 };

// 1-3: the corner shop. Alfie holds his bar up: a white outline shows how big it used to be; SAME PRICE tag on the counter.
const camShop = (d: number): Shot['cam'] => [[0, cam([0.05, 1.45, 3.0], [0.05, 1.3, -0.3], 42)], [d, cam([0.05, 1.45, 2.7], [0.05, 1.32, -0.3], 42), 'lin']];
const T_SMALLER = at(1, 'smaller'), T_CRAZY = at(1, 'right') + 0.2, T_SHRINK = at(2, 'shrinkflation'), T_TRICK = at(2, 'trick');
const shotA: Shot = {
  id: 'shop', t0: 0, t1: S(3) - 0.05, cam: camShop(S(3)),
  set: (c) => <CornerShop sw={0}>
    <group position={[0.5, 2.0, -0.5]} rotation={[0, -0.15, 0]} scale={0.8}><SamePrice glow={prog(c.t, at(1, 'same') - 0.1, at(1, 'same') + 0.2) * (1 - prog(c.t, at(1, 'same') + 0.6, at(1, 'same') + 1.2))} /></group>
  </CornerShop>,
  cast: [
    actor('lead', [
      [0, { x: 0.05, z: 0.3, ry: 0, face: 'happy', ...ARMS, ...HOLD_UP }],
      [T_SMALLER - 0.3, { face: 'thinking', headNod: 8, headTilt: 10, spine: 6 }],
      [T_SMALLER + 0.2, { face: 'disbelief', headTilt: -6 }],
      [T_CRAZY - 0.1, { face: 'worried', headTurn: 14, shL: [70, 20], elL: 130, twL: 50, handL: 'point' }],
      [S(2), { face: 'shock', headTurn: 0, shL: [8, 8], elL: 15, handL: 'open' }, 'out'],
      [T_TRICK, { face: 'angry', headTurn: 25, turnY: 0.3 }],
    ], { heldR: (ts) => <group position={[0.02, -0.02, 0.06]} rotation={[0.2, 0.3, 0]}><ChocBar s={1.7} k={0.88} ghost={ts > T_SMALLER - 0.15} /></group> }),
    keeper([[0, { ...KEEP, x: -0.5 }], [T_TRICK - 0.1, { ...KEEP, x: -0.5, face: 'smug', headTilt: 10, headNod: 0 }]]),
  ],
  overlay: (c) => {
    if (c.t < T_SHRINK - 0.1) return null;
    const k = prog(c.t, T_SHRINK - 0.1, T_SHRINK + 0.12, 'back');
    return <div style={{ position: 'absolute', left: 60, right: 60, top: 270, textAlign: 'center', transform: `scale(${1.6 - 0.6 * k}) rotate(-4deg)`, opacity: clamp(k * 2), fontFamily: 'Inter', fontWeight: 900, fontSize: 112, color: RED, background: CREAM, border: '10px solid ' + RED, borderRadius: 24, padding: '10px 0' }}>SHRINKFLATION</div>;
  },
};

// 4-5: the giant bar on the giant scale. 85g counts down to 80g, the SAME PRICE tag does not move; the +6% slice drops on.
const T_85 = at(3, '85g'), T_80 = at(3, '80g'), T_SAME = at(3, 'same'), T_6 = at(4, '6%'), T_NOBODY = at(4, 'nobody');
const shotB: Shot = {
  id: 'scale', t0: S(3) - 0.05, t1: S(5) - 0.05,
  cam: [[0, cam([0.0, 1.3, 4.3], [0.0, 1.25, 0], 44)], [S(5) - S(3), cam([0.0, 1.3, 4.0], [0.0, 1.25, 0], 44), 'lin']],
  set: (c) => { const u = prog(c.t, T_80 - 0.5, T_80 + 0.1, 'io'); const k = 1 - (5 / 85) * u; const g = Math.round(85 - 5 * u);
    return <CornerShop sw={0}>
      <group position={[0, 0, 0.6]}><Scale g={c.t < T_85 - 0.2 ? 0 : g} />
        <group position={[0, 0.13 + 0.26, 0]}><ChocBar s={7} k={k} /></group>
        {c.t < T_80 + 0.1 ? null : <mesh position={[0, 0.39, -0.02]}><boxGeometry args={[0.17 * 7 * 1.0, 0.075 * 7 * 1.03, 0.1]} /><meshBasicMaterial color="#FFFFFF" wireframe transparent opacity={0.9} /></mesh>}
      </group>
      <group position={[-0.42, 2.25, 0.4]} scale={0.85}><SamePrice glow={prog(c.t, T_SAME - 0.1, T_SAME + 0.15) * (1 - prog(c.t, T_SAME + 0.5, T_SAME + 1.0))} /></group>
      {c.t > T_6 - 0.6 ? <group position={[0.42, 1.55, 0.4]} scale={0.55}><PerGram u={prog(c.t, T_6 - 0.35, T_6, 'back')} glow={prog(c.t, T_6, T_6 + 0.3)} /></group> : null}
    </CornerShop>; },
  cast: [keeper([[0, { ...KEEP, x: 0.15, z: -1.35, ry: 0 }], [T_NOBODY - S(3) - 0.2, { ...KEEP, x: 0.15, z: -1.35, ry: 2.4, face: 'smug', headTurn: 30, shL: [10, 30], elL: 100, twL: 90, shR: [10, 30], elR: 100, twR: 90 }]])],
  overlay: (c) => c.t > T_NOBODY - 0.1 ? <div style={{ position: 'absolute', left: 560, top: 560, fontSize: 110, opacity: prog(c.t, T_NOBODY - 0.1, T_NOBODY + 0.1), transform: `translateY(${-30 * Math.sin((c.t - T_NOBODY) * 6)}px)`, fontFamily: 'Noto Color Emoji' }}>🎵</div> : null,
};

// 6 + the start of 7: Alfie, shocked, with the tiny bar; pull back to a whole shelf of bars ("not just one bar")
const T_NOTJUST = at(6, 'But');
const shotC: Shot = {
  id: 'alfie', t0: S(5) - 0.05, t1: R1,
  cam: [[0, cam([0.0, 1.62, 1.55], [0.0, 1.55, 0.2], 36)], [E(5) - S(5) + 0.1, cam([0.0, 1.6, 1.4], [0.0, 1.55, 0.2], 36), 'lin'], [T_NOTJUST - S(5) + 0.6, cam([0.2, 1.5, 3.4], [0.0, 1.2, -0.5], 46), 'io'], [R1 - S(5), cam([0.25, 1.5, 3.6], [0.0, 1.2, -0.5], 46), 'lin']],
  set: () => <CornerShop sw={0}><group position={[0.0, 0, -1.4]}><BarShelf /></group></CornerShop>,
  cast: [actor('lead', rel(S(5) - 0.05, [
    [S(5) - 0.05, { x: 0, z: 0.2, ry: 0, face: 'shock', ...ARMS, ...HOLD_UP, headNod: -4, spine: -6 }],
    [S(5) + 0.6, { shL: [40, 30], elL: 60, face: 'scream' }],
    [E(5), { face: 'angry', shL: [8, 8], elL: 15 }],
    [T_NOTJUST + 0.2, { headTurn: -40, turnY: -0.4, face: 'disbelief' }],
  ]), { heldR: () => <group position={[0.02, -0.02, 0.06]} rotation={[0.2, 0.3, 0]}><ChocBar s={1.2} k={0.88} /></group> })],
};

// 7 (past, B&W): the price checker goes through the shop with a clipboard and a scanner; Alfie-2015 in the background
const alf15 = (keys: Key3[], extra: Partial<Actor> = {}): Actor => ({ who: 'lead', look: ALFIE_2015, seed: 0.4, keys, headProp: () => <Moustache />, ...extra });
const shotD: Shot = {
  id: 'checker', t0: R1, t1: S(7) - 0.05,
  cam: [[0, cam([0.0, 1.5, 3.0], [0.0, 1.25, -0.5], 44)], [S(7) - R1, cam([0.05, 1.5, 2.8], [0.0, 1.25, -0.5], 44), 'lin']],
  set: () => <CornerShop sw={0}><group position={[0.0, 0, -1.4]}><BarShelf label={false} /></group></CornerShop>,
  cast: [
    { who: 'checker', look: CHECKER, seed: 2.7, mute: true, keys: [
      [0, { x: -0.45, z: -0.25, ry: 0.5, face: 'thinking', shL: [50, 10], elL: 80, shR: [60, 10], elR: 70, headTurn: -30 }],
      [0.7, { x: -0.35, ry: 0.4, headTurn: -40, shR: [80, 10], elR: 50 }],
      [1.4, { x: -0.25, ry: 0.3, headTurn: -20, shR: [60, 10], elR: 70 }],
      [2.1, { x: -0.15, ry: 0.2, headTurn: -35, shR: [85, 10], elR: 45 }],
    ], heldL: () => <Clipboard />, heldR: () => <Scanner /> },
    alf15([[0, { x: 0.32, z: 0.75, ry: -0.25, face: 'happy', ...ARMS, ...HOLD_UP, headTilt: 8 }], [1.4, { face: 'smug', headTilt: -6 }]], { heldR: () => <group position={[0.02, -0.02, 0.06]}><ChocBar s={1.4} /></group> }),
  ],
};

// 8-10 (past): two clear bins: 206 packs rain into SMALLER, 79 into BIGGER (numbers in colour cards above)
const shotE: Shot = {
  id: 'bins', t0: S(7) - 0.05, t1: S(10) - 0.05,
  cam: [[0, cam([0.0, 1.7, 4.4], [0.0, 1.0, 0], 46)], [S(9) - S(7), cam([0.0, 1.65, 4.0], [0.0, 1.0, 0], 46), 'lin'], [S(10) - S(7), cam([0.5, 1.4, 3.6], [0.3, 1.0, 0], 46), 'io']],
  set: (c) => <CornerShop sw={0}>
    <PackBin ts={c.t} t0={T_206 - 0.25} n={206} gap={GAP_A} label="SMALLER" c={RED} x={-0.6} />
    <PackBin ts={c.t} t0={T_79 - 0.25} n={79} gap={GAP_B} label="BIGGER" c={'#2F6B4F'} x={0.6} />
  </CornerShop>,
  cast: [alf15([[0, { x: 0.66, z: 2.0, ry: -0.3, face: 'thinking', ...ARMS, headTurn: -20 }], [T_79 - S(7) + 0.4, { face: 'shock', headTurn: -35, shL: [40, 30], elL: 60, shR: [40, 30], elR: 60 }, 'out'], [T_26 - S(7), { face: 'angry', headTurn: -10 }]])],
};

// 11-12 (past): the chocolate and sweets aisle; spotlight on "Chocolate"; the bars shrink one by one along the shelf
const shotF: Shot = {
  id: 'aisle', t0: S(10) - 0.05, t1: S(12) - 0.05,
  cam: [[0, cam([0.1, 1.4, 3.4], [0.0, 1.2, -0.6], 46)], [T_CHOC - S(10), cam([0.05, 1.4, 3.1], [0.0, 1.25, -0.6], 44), 'io'], [S(12) - S(10), cam([0.05, 1.35, 2.9], [0.0, 1.25, -0.6], 42), 'lin']],
  set: (c) => <CornerShop sw={0}>
    <group position={[0, 0, -1.0]}><BarShelf shrink={(i) => 1 - 0.22 * prog(c.t, S(11) + 0.15 + i * 0.06, S(11) + 0.45 + i * 0.06, 'io')} /></group>
    {c.t > T_CHOC - 0.1 ? <spotLight position={[0, 3.2, 1.0]} angle={0.5} intensity={30 * prog(c.t, T_CHOC - 0.1, T_CHOC + 0.1)} distance={8} target-position={[0, 1, -1]} /> : null}
  </CornerShop>,
  cast: [alf15([[0, { x: 0.45, z: 1.0, ry: -0.35, face: 'neutral', ...ARMS, headTurn: -25 }], [T_WORST - S(10) + 0.4, { face: 'disbelief' }], [S(11) - S(10) + 0.4, { face: 'sad', headTurn: -10, headNod: 8 }], [S(11) - S(10) + 1.0, { headTurn: -30 }], [S(11) - S(10) + 1.6, { headTurn: -5 }], [S(11) - S(10) + 2.2, { headTurn: -30 }]])],
};

// 13-14 (today, colour after the FF): the shelf label: ignore SAME PRICE, the magnifier finds the price per 100g
const T_IGNORE = at(12, 'ignore'), T_TINY = at(12, 'tiny'), T_HIDE = at(13, 'hide'), T_PACK = at(13, 'pack');
const labelTex = (hot: boolean) => textTexture(`shelflbl${hot}`, { w: 512, h: 300, bg: '#FFFFFF', lines: [
  { text: 'CHOC BAR', x: 256, y: 52, size: 40, color: '#333', weight: 800 },
  { text: 'SAME PRICE', x: 256, y: 150, size: 74, color: '#111', weight: 900 },
  { text: hot ? 'PRICE PER 100g ▲' : 'PRICE PER 100g', x: 256, y: 250, size: 46, color: hot ? RED : '#1E5BC6', weight: 900 },
] });
const LBL: [number, number, number] = [0.0, 0.37, 1.13];
const shotG: Shot = {
  id: 'label', t0: S(12) - 0.05, t1: S(14) - 0.05,
  cam: [[0, cam([0.0, 0.62, 2.75], [0.0, 0.55, 1.0], 40)], [T_TINY - S(12), cam([0.0, 0.58, 2.5], [0.0, 0.52, 1.0], 40), 'io'], [S(14) - S(12), cam([0.0, 0.58, 2.42], [0.0, 0.52, 1.0], 40), 'lin']],
  set: (c) => { const hot = c.t > T_HIDE - 0.1; const strike = prog(c.t, T_IGNORE, T_IGNORE + 0.35);
    return <CornerShop sw={0}>
      <group position={[0, 0, 0.9]}><BarShelf rows={2} label={false} shrink={(i) => (i === 4 ? 1 - 0.3 * prog(c.t, T_PACK, T_PACK + 0.6, 'io') : 1)} /></group>
      <group position={LBL}>
        <mesh><planeGeometry args={[0.4, 0.234]} /><meshBasicMaterial map={labelTex(hot)} toneMapped={false} /></mesh>
        {strike > 0 ? <mesh position={[-0.19 + 0.19 * strike, 0.006, 0.003]}><planeGeometry args={[0.38 * strike, 0.014]} /><meshBasicMaterial color={RED} /></mesh> : null}
        {hot ? <mesh position={[0, -0.083, -0.003]}><planeGeometry args={[0.43, 0.08]} /><meshBasicMaterial color={GOLD} transparent opacity={0.5 + 0.4 * Math.sin((c.t - T_HIDE) * 12)} /></mesh> : null}
      </group>
      {c.t > T_TINY - 0.5 ? <group position={[lerp(0.35, 0.08, prog(c.t, T_TINY - 0.5, T_TINY, 'out')), LBL[1] - 0.06, LBL[2] + 0.06]} rotation={[0, 0, 0.5]} scale={1.3}><Magnifier /></group> : null}
    </CornerShop>; },
  cast: [],
};

// 15: Nan in her kitchen holds a thin biscuit up to the light
const shotH: Shot = {
  id: 'nan', t0: S(14) - 0.05, t1: S(15) - 0.05,
  cam: [[0, cam([0.05, 1.25, 1.75], [-0.12, 1.1, -0.4], 38)], [E(14) - S(14) + 0.3, cam([0.03, 1.22, 1.55], [-0.12, 1.1, -0.4], 38), 'lin']],
  set: () => <NanKitchen sw={0}><group position={[0.25, 0.775, -0.6]}><Teacup /></group></NanKitchen>,
  cast: [actor('nan', [[0, { x: -0.15, z: -0.2, ry: 0.15, face: 'thinking', shL: [10, 8], elL: 20, shR: [100, 12], elR: 75, headNod: -10, headTilt: 6 }], [0.9, { face: 'smug', headNod: 0, headTurn: 18 }]], { seed: 1.1, heldR: () => <group position={[0, 0.05, 0.03]} scale={1.7}><Biscuit thin={0.25} /></group> })],
};

// 16-17: Mate on the street with crisps; the bag shrinks; then crumbs all over him, empty bag, guilty
const T_MOSTLY = at(16, 'mostly');
const shotI: Shot = {
  id: 'mate', t0: S(15) - 0.05, t1: S(17) - 0.05,
  cam: [[0, cam([0.3, 1.5, 2.6], [0.1, 1.35, 0.4], 40)], [S(16) - S(15), cam([0.2, 1.5, 2.3], [0.0, 1.35, 0.4], 40), 'lin'], [S(17) - S(15), cam([0.1, 1.55, 1.9], [0.0, 1.45, 0.4], 38), 'io']],
  set: () => <Street t={0} night={0.1} />,
  cast: [actor('mate', rel(S(15) - 0.05, [
    [S(15) - 0.05, { x: -0.05, z: 0.5, ry: -0.3, face: 'worried', shL: [8, 8], elL: 15, shR: [50, 10], elR: 85, headNod: 6 }],
    [S(15) + 0.4, { shR: [70, 15], elR: 130 }], [S(15) + 0.8, { shR: [50, 10], elR: 85 }], [S(15) + 1.2, { shR: [70, 15], elR: 130 }], [E(15), { shR: [50, 10], elR: 85, face: 'disbelief' }],
    [T_MOSTLY - 0.1, { face: 'sad', headNod: 14, shL: [30, 20], elL: 40 }],
  ]), { seed: 2.2, heldR: (ts) => { const t = ts + S(15) - 0.05; return <group position={[0, 0.02, 0.05]} scale={1.4}><CrispBag k={1 - 0.35 * prog(t, S(15) + 0.3, E(15), 'io')} empty={t > T_MOSTLY - 0.1} /></group>; },
    headProp: (ts) => ts + S(15) - 0.05 > T_MOSTLY - 0.1 ? <Crumbs n={12} spread={0.06} y={-0.1} z={0.11} /> : null })],
  overlay: (c) => c.t > T_MOSTLY - 0.1 ? <>{Array.from({ length: 14 }).map((_, i) => <div key={i} style={{ position: 'absolute', left: 420 + 240 * Math.cos(i * 2.1) * (0.3 + (i % 4) * 0.2), top: 1250 + 120 * Math.sin(i * 1.3) + 30 * (i % 3), width: 18, height: 14, background: '#E0B060', borderRadius: 4, transform: `rotate(${i * 40}deg)` }} />)}</> : null,
};

// 18: the share sheet ("Mum" picked) and the follow pop
const ShareSheet: React.FC<{ t: number; at: number; pick: number }> = ({ t, at, pick }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.25, 'out'), sel = t > pick;
  const who = ['Mum', 'Dad', 'Group chat', 'Nan'];
  return <div style={{ position: 'absolute', left: 60, right: 60, bottom: 200, background: '#FFFFFF', borderRadius: 40, padding: 34, transform: `translateY(${(1 - k) * 700}px)`, fontFamily: 'Inter', boxShadow: '0 -10px 40px rgba(0,0,0,.4)' }}>
    <div style={{ fontSize: 40, fontWeight: 900, color: '#111', marginBottom: 24 }}>Send to</div>
    <div style={{ display: 'flex', justifyContent: 'space-between' }}>{who.map((n, i) => <div key={n} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: 200 }}>
      <div style={{ width: 130, height: 130, borderRadius: 65, background: ['#F7B2DC', '#9FD0FF', '#BDE58F', '#FFC94D'][i], border: sel && i === 0 ? '8px solid #1E5BC6' : '8px solid transparent', transform: sel && i === 0 ? 'scale(1.12)' : 'none', fontSize: 60, fontWeight: 900, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{n[0]}</div>
      <div style={{ fontSize: 30, fontWeight: 800, marginTop: 10, color: '#222' }}>{n}</div></div>)}</div></div>;
};
const FollowPop: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.15) return null; const k = prog(t, at - 0.15, at + 0.1, 'back'), done = t > at + 0.35;
  return <div style={{ position: 'absolute', left: 190, right: 190, top: 330, transform: `scale(${k})`, background: done ? '#2A2A30' : '#E8263A', borderRadius: 60, padding: '30px 0', textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.45)' }}>{done ? 'Following ✓' : '+ Follow'}</div>;
};
const shotJ: Shot = {
  id: 'share', t0: S(17) - 0.05, t1: S(18) - 0.05,
  cam: [[0, cam([0.2, 1.45, 2.9], [0.1, 1.3, 0.2], 40)], [S(18) - S(17), cam([0.2, 1.45, 2.7], [0.1, 1.3, 0.2], 40), 'lin']],
  set: () => <CornerShop sw={0} />,
  cast: [actor('lead', [[0, { x: 0, z: 0.2, face: 'happy', ...ARMS, shR: [70, 10], elR: 70, headNod: 14 }]], { heldR: () => <Phone /> })],
  overlay: (c) => <><ShareSheet t={c.t} at={S(17) + 0.2} pick={at(17, 'mum')} /><FollowPop t={c.t} at={at(17, 'follow')} /></>,
};

// 19: Mum by the empty biscuit tin, crumbs on her chin: "They used to be BIGGER!"; Alfie's eye-roll
const T_CLASSIC = at(18, 'Classic'), T_WHO = at(18, 'who');
const MumBubble: React.FC<{ t: number; at: number; until: number }> = ({ t, at, until }) => {
  if (t < at || t > until) return null; const k = prog(t, at, at + 0.2, 'back');
  return <div style={{ position: 'absolute', left: 70, top: 300, width: 600, transform: `scale(${k})`, transformOrigin: '20% 100%', background: '#fff', border: '6px solid #111', borderRadius: 40, padding: '24px 30px', fontFamily: 'Inter', fontWeight: 900, fontSize: 60, lineHeight: 1.1, color: '#111' }}>"Snacks used to be BIGGER!"</div>;
};
const EyeRoll: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.22, 'back'), sh = Math.sin((t - at) * 40) * Math.exp(-(t - at) * 6) * 10;
  return <div style={{ position: 'absolute', right: 60, top: 260, fontSize: 300 * (0.3 + 0.7 * k), lineHeight: 1, transform: `rotate(${sh}deg)`, fontFamily: 'Noto Color Emoji' }}>🙄</div>;
};
const shotK: Shot = {
  id: 'mum', t0: S(18) - 0.05, t1: S(19) - 0.05,
  cam: [[0, cam([0.0, 1.45, 3.4], [0, 1.2, -0.4], 42)], [S(19) - S(18), cam([0.0, 1.45, 3.1], [0, 1.2, -0.4], 42), 'lin']],
  set: () => <NanKitchen sw={0}><group position={[-0.25, 0.775, -0.65]}><EmptyTin /></group></NanKitchen>,
  cast: [
    { who: 'mum', look: MUM, seed: 3.3, mute: true, keys: [[0, { x: -0.36, z: -0.15, ry: 0.4, face: 'angry', shL: [55, 20], elL: 70, handL: 'point', shR: [40, 10], elR: 100 }], [0.5, { shL: [70, 20], elL: 45 }], [1.0, { shL: [55, 20], elL: 70 }],
      [T_WHO - S(18) + 0.05, { face: 'shock', shL: [10, 8], elL: 20, handL: 'open', shR: [60, 14], elR: 125, blush: 1 } as never]],
      heldR: () => <group position={[0, 0.02, 0.04]}><Biscuit /></group>, headProp: (ts) => ts > T_WHO - S(18) ? <Crumbs n={10} spread={0.045} y={-0.085} z={0.115} /> : null },
    actor('lead', [[0, { x: 0.4, z: 0.2, ry: -0.4, face: 'neutral', ...ARMS }], [T_CLASSIC - S(18), { face: 'bored', headNod: -10, headTilt: 10, headTurn: -20 }]]),
  ],
  overlay: (c) => <><MumBubble t={c.t} at={S(18) + 0.1} until={T_CLASSIC - 0.1} /><EyeRoll t={c.t} at={T_CLASSIC} /></>,
};

// 20: the council tax letter slides under the door
const shotL: Shot = {
  id: 'tax', t0: S(19) - 0.05, t1: S(20) - 0.05,
  cam: [[0, cam([0.0, 0.55, 1.45], [0.0, 0.04, 0.5], 44)], [S(20) - S(19), cam([0.0, 0.52, 1.35], [0.0, 0.04, 0.48], 42), 'lin']],
  set: (c) => { const u = prog(c.ts, 0.2, 1.6, 'io');
    const lab = textTexture('ctaxlbl', { w: 512, h: 128, bg: '#E3D3A6', lines: [{ text: 'COUNCIL TAX', x: 256, y: 82, size: 62, color: RED, weight: 900 }] });
    return <group><Street t={c.t} night={0.3} />
      <group position={[0, 0.06, lerp(0.9, 0.35, u)]} scale={1.6}><Envelope fat={0.3} />
        <mesh position={[0, 0.03, 0.01]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[0.2, 0.05]} /><meshBasicMaterial map={lab} toneMapped={false} /></mesh></group>
    </group>; },
  cast: [],
};

// 21: back in the shop, Alfie picks up the bar again (loops to the start)
const shotM: Shot = {
  id: 'loop', t0: S(20) - 0.05, t1: TOTAL26 + 1, cam: camShop(3),
  set: () => <CornerShop sw={0}><group position={[0.5, 2.0, -0.5]} rotation={[0, -0.15, 0]} scale={0.8}><SamePrice /></group></CornerShop>,
  cast: [actor('lead', [[0, { x: 0.05, z: 0.3, face: 'happy', ...ARMS, shR: [20, 10], elR: 30 }], [1.0, { ...HOLD_UP }]], { heldR: (ts) => ts > 0.8 ? <group position={[0.02, -0.02, 0.06]} rotation={[0.2, 0.3, 0]}><ChocBar s={1.7} k={0.88} /></group> : null }),
    keeper([[0, { ...KEEP, x: -0.5 }]])],
};

const base = makeEpisode3({ id: 'ep26', shots: [shotA, shotB, shotC, shotD, shotE, shotF, shotG, shotH, shotI, shotJ, shotK, shotL, shotM], words: W, total: TOTAL26, caps: 'centre', noCaps: true });
export const ep26 = { Comp: withTimeTravel(base.Comp, { words: W, pastRanges: PAST, keep }), frames: base.frames };

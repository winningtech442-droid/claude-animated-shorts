// What If Britain EP24 "Your energy bill, then vs now" (24 Dec 2026). Narrator-led (Michael, US), Alfie and Nan British.
// Facts (src/episodes/ep24/facts.md): Ofgem typical dual-fuel Direct Debit cap, Great Britain: Jan 2019 £1,137; Oct 2022 £3,549;
// Oct-Dec 2026 £1,723; Jan-Mar 2027 £2,166 (+26%). Typical home now uses ~17% less gas (TDCV 2026). Gas ~x3 since the Middle East conflict.
// Time travel (rules 2b): rewind + B&W + old looks from "2019" to Alfie's "now", a second rewind on "2022", FF back to colour.
import React from 'react';
import * as THREE from 'three';
import words from '../../episodes/ep24/words.json';
import lines from '../../episodes/ep24/lines.json';
import { cam, Key3, prog, lerp, clamp } from '../kit3';
import { textTexture } from '../../kit/text';
import { Look } from '../../cast/Person';
import { CAST } from '../../cast/cast';
import { Teacup } from '../ep21/sets2';
import { Envelope, FallingNote } from '../ep21/sets';
import { makeEpisodeTT, TTShot, TTActor, PastRange, RW, Hipster2019, Lockdown2022 } from './timeTravel';

const PI = Math.PI;
type V3 = [number, number, number];
const W = (words as unknown as { text: string; start: number; end: number; speaker: string; line: number }[]).map((w) => ({ ...w, speaker: w.speaker === 'michael' ? 'narrator' : w.speaker }));
const LN = lines as unknown as { i: number; start: number; end: number }[];
const S = (n: number) => LN[n - 1].start, E = (n: number) => LN[n - 1].end;
const at = (line: number, txt: string) => {
  const w = W.find((w) => w.line === line && w.text.replace(/\*/g, '').replace(/[.,?!]+$/, '').toLowerCase().startsWith(txt.toLowerCase()));
  if (!w) throw new Error(`no word ${txt} in line ${line}`);
  return w.start;
};
const NL = LN.length;
const TOTAL = E(NL) + 0.2;
const NAVY = '#12264D', RED = '#C8102E', CREAM = '#F4EAD5', AMBER = '#E39B22', GOLD = '#FFD400', GREEN = '#2F8F5B';

// ---------- timings ----------
const T19 = at(3, '2019'), T22 = at(4, '2022');
const A19 = T19 - 0.1, A22 = T22 - 0.1, B_NOW = S(6) - 0.05;
const PAST: PastRange[] = [[A19, B_NOW, 'rewind']];
const T_2166 = at(1, '£2,166'), T_26 = at(2, '26%'), T_CAP = at(3, 'price'), T_1137 = at(3, '£1,137');
const T_BOOM = at(4, 'exploded'), T_3549 = at(4, '£3,549'), T_GOV = at(5, 'government'), T_PAY = at(5, 'pay');
const T_TODAY = at(7, 'Today'), T_1723 = at(7, '£1,723'), T_2166B = at(7, '£2,166'), T_DOUBLE = at(8, 'double');
const T_17 = at(9, '17%'), T_LESS = at(10, 'less'), T_MORE = at(10, 'more');
const T_TRIPLE = at(12, 'tripled'), T_MIDDLE = at(12, 'Middle'), T_100 = at(13, '£100'), T_443 = at(13, '£443');
const T_MATE = at(14, 'mate'), T_FOLLOW = at(14, 'follow'), T_COSY = at(15, 'cosy'), T_BANK = at(15, 'bank');
const T_TRAIN = at(16, 'train'), T_WAGES = at(16, 'wages');

// ---------- guests and looks ----------
const MINISTER: Look = { name: 'Minister', skin: '#E9C2A2', skinShade: '#D4AB8B', hair: '#5A5550', hairStyle: 'grey', eyes: '#3A4A5A',
  jacket: '#1E2433', jacketTrim: '#C8102E', top: '#F2F2F2', legs: '#1E2433', shoes: '#1A1A1A', sole: '#111', height: 1.82, build: 1.05, collar: 'suit', chin: 0.4 };
const MATE_HOT: Look = { ...CAST.mate, jacket: '#E8E4DA', jacketTrim: '#D8D2C4', top: '#E8E4DA', legs: '#3A6EA5', collar: undefined };
const ALFIE_COLD: Look = { ...CAST.lead };

// ---------- props ----------
const M: React.FC<{ c: string; r?: number; e?: string; ei?: number; m?: number }> = ({ c, r = 0.8, e, ei = 0, m = 0 }) => <meshStandardMaterial color={c} roughness={r} metalness={m} emissive={e ?? '#000'} emissiveIntensity={ei} />;
const Bx: React.FC<{ p: V3; s: V3; c: string; r?: number; e?: string; ei?: number; rot?: V3 }> = ({ p, s, c, r, e, ei, rot }) => <mesh position={p} rotation={rot} castShadow receiveShadow><boxGeometry args={s} /><M c={c} r={r} e={e} ei={ei} /></mesh>;
const Plane: React.FC<{ p: V3; w: number; h: number; tex: THREE.Texture | null; rot?: V3; basic?: boolean }> = ({ p, w, h, tex, rot, basic }) => (
  <mesh position={p} rotation={rot}><planeGeometry args={[w, h]} />{basic ? <meshBasicMaterial map={tex} toneMapped={false} /> : <meshStandardMaterial map={tex} roughness={0.7} />}</mesh>
);

/** wall calendar: one big page */
const calTex = (top: string, big: string, red = true) => textTexture(`cal_${top}_${big}_${red}`, { w: 256, h: 300, bg: '#FBF8F0', lines: [
  { text: top, x: 128, y: 0, size: 1, color: '#fff' }, { text: big, x: 128, y: 190, size: big.length > 4 ? 64 : 120, color: '#151515', weight: 900 }],
  draw: (g) => { g.fillStyle = red ? RED : NAVY; g.fillRect(0, 0, 256, 80); g.fillStyle = '#fff'; g.font = '900 52px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(top, 128, 42); } });
const Calendar: React.FC<{ top: string; big: string; flipAt?: number; t?: number; prev?: [string, string]; red?: boolean }> = ({ top, big, flipAt, t = 0, prev, red = true }) => {
  const u = flipAt === undefined ? 1 : prog(t, flipAt, flipAt + 0.35, 'in');
  return <group>
    <Plane p={[0, 0, 0]} w={0.5} h={0.58} tex={calTex(top, big, red)} />
    {prev && u < 1 ? <group position={[0, 0.29, 0.01]} rotation={[-u * 2.6, 0, 0]}><Plane p={[0, -0.29, 0]} w={0.5} h={0.58} tex={calTex(prev[0], prev[1])} /></group> : null}
    <Bx p={[0, 0.3, 0.005]} s={[0.52, 0.04, 0.02]} c="#333" />
  </group>;
};

/** smart meter display panel */
const meterTex = (title: string, val: string, sub: string, c: string) => textTexture(`meter_${title}_${val}_${sub}`, { w: 512, h: 340, bg: '#10161C', lines: [
  { text: title, x: 256, y: 52, size: 40, color: '#9FB4C4', weight: 800, font: 'JetBrains Mono' },
  { text: val, x: 256, y: 168, size: 118, color: c, weight: 900 }, { text: sub, x: 256, y: 280, size: 40, color: '#DDE6EE', weight: 700 }], border: '#3A4A58' });

/** the home: an original kitchen set (no table, so the bars stand on a clear floor). wall/floor vary per home. */
const Home: React.FC<{ t: number; wall?: string; floor?: string; snow?: boolean; heat?: number; flame?: number; boom?: number; night?: boolean; cal?: React.ReactNode; meter?: [string, string, string, string]; radOff?: boolean; thermo?: string; tv?: React.ReactNode; calPos?: V3; thermoPos?: V3; radX?: number; meterOn?: boolean }> = ({
  t, wall = '#D7E3D6', floor = '#B79C7E', snow = true, heat = 0, flame = 0, boom = 0, night = true, cal, meter, radOff, thermo, tv, calPos = [-2.45, 1.75, -0.97], thermoPos = [2.0, 1.45, -0.97], radX = 2.5, meterOn = true }) => (
  <group>
    <ambientLight intensity={0.62} color="#FFE6C4" />
    <directionalLight position={[2, 5, 6]} intensity={1.4} color="#FFF1DE" castShadow />
    <pointLight position={[0, 2.5, 1.2]} intensity={6} distance={9} color="#FFD7A0" />
    <color attach="background" args={['#2E2A30']} />
    <mesh rotation={[-PI / 2, 0, 0]} receiveShadow><planeGeometry args={[12, 12]} /><M c={floor} r={0.85} /></mesh>
    <mesh position={[0, 1.6, -1.0]}><planeGeometry args={[12, 3.2]} /><M c={wall} r={0.9} /></mesh>
    <mesh position={[-3.2, 1.6, 1.5]} rotation={[0, PI / 2, 0]}><planeGeometry args={[6, 3.2]} /><M c={wall} r={0.9} /></mesh>
    <mesh position={[3.2, 1.6, 1.5]} rotation={[0, -PI / 2, 0]}><planeGeometry args={[6, 3.2]} /><M c={wall} r={0.9} /></mesh>
    {/* units and worktop along the back wall */}
    <Bx p={[-0.6, 0.45, -0.7]} s={[4.6, 0.9, 0.56]} c="#3F5D73" />
    <Bx p={[-0.6, 0.92, -0.7]} s={[4.7, 0.05, 0.6]} c="#E8E2D6" />
    {Array.from({ length: 5 }).map((_, i) => <Bx key={i} p={[-2.6 + i * 1.0, 0.45, -0.41]} s={[0.02, 0.8, 0.02]} c="#2F4757" />)}
    {Array.from({ length: 12 }).map((_, i) => <Bx key={`t${i}`} p={[-2.9 + i * 0.45, 1.18, -0.985]} s={[0.43, 0.43, 0.01]} c={i % 2 ? '#F2EFE8' : '#E7E3DA'} />)}
    {/* window with the night and the snow */}
    <group position={[0.1, 1.85, -0.98]}>
      <Bx p={[0, 0, 0]} s={[1.3, 0.9, 0.02]} c="#F2EEE6" />
      <mesh position={[0, 0, 0.012]}><planeGeometry args={[1.18, 0.78]} /><meshBasicMaterial color={night ? '#1B2A44' : '#BFD8EE'} /></mesh>
      <Bx p={[0, 0, 0.02]} s={[0.03, 0.8, 0.02]} c="#F2EEE6" />
      {night ? <mesh position={[0.35, 0.2, 0.014]}><circleGeometry args={[0.07, 20]} /><meshBasicMaterial color="#F4F0DC" /></mesh> : null}
      {snow ? Array.from({ length: 34 }).map((_, i) => { const y = 0.38 - (((i * 0.37) % 1 * 0.76 + t * 0.3) % 0.76);
        return <mesh key={i} position={[((i * 0.61) % 1 - 0.5) * 1.1 + Math.sin(t * 2 + i) * 0.02, y, 0.016]}><circleGeometry args={[0.011, 6]} /><meshBasicMaterial color="#FFFFFF" /></mesh>; }) : null}
    </group>
    {/* hob with gas flames (flame 0..1, boom = the 2022 burst) */}
    <group position={[-1.75, 0.95, -0.7]}>
      <Bx p={[0, 0.005, 0]} s={[0.6, 0.02, 0.5]} c="#1C1C1E" r={0.3} />
      {[[-0.14, -0.1], [0.14, -0.1], [-0.14, 0.12], [0.14, 0.12]].map(([x, z], i) => <group key={i} position={[x, 0.02, z]}>
        <mesh><cylinderGeometry args={[0.06, 0.06, 0.015, 20]} /><M c="#444" /></mesh>
        {flame > 0.03 ? Array.from({ length: 8 }).map((_, j) => <mesh key={j} position={[Math.cos(j / 8 * 2 * PI) * 0.05, 0.03 * flame, Math.sin(j / 8 * 2 * PI) * 0.05]} scale={[1, flame * (1 + 0.15 * Math.sin(t * 20 + j)), 1]}>
          <coneGeometry args={[0.012, 0.06, 6]} /><meshBasicMaterial color="#3D8BFF" /></mesh>) : null}
      </group>)}
      {boom > 0.02 ? <group position={[0, 0.25 + boom * 0.3, 0]} scale={0.2 + boom * 0.9}>
        {Array.from({ length: 9 }).map((_, j) => <mesh key={j} position={[Math.cos(j * 2.3) * 0.25, Math.sin(j * 1.7) * 0.2, Math.sin(j * 2.3) * 0.2]}><sphereGeometry args={[0.22, 12, 10]} /><meshBasicMaterial color={j % 3 ? '#FF8A20' : '#FFD040'} transparent opacity={clamp(1.4 - boom)} /></mesh>)}
      </group> : null}
    </group>
    {/* kettle */}
    <group position={[0.95, 0.95, -0.7]}><mesh position={[0, 0.13, 0]}><cylinderGeometry args={[0.1, 0.11, 0.26, 20]} /><M c="#C8CCD0" r={0.25} m={0.8} /></mesh></group>
    {/* smart meter on the wall */}
    {meterOn ? <group position={[1.55, 1.62, -0.97]}>
      <Bx p={[0, 0, 0]} s={[0.66, 0.46, 0.04]} c="#E9E9E6" />
      {meter ? <Plane p={[0, 0, 0.022]} w={0.6} h={0.4} tex={meterTex(meter[0], meter[1], meter[2], meter[3])} basic /> : <Plane p={[0, 0, 0.022]} w={0.6} h={0.4} tex={meterTex('ENERGY', '£ / yr', 'SMART METER', '#7FE0A0')} basic />}
    </group> : null}
    {/* radiator */}
    <group position={[radX, 0.55, -0.95]}>{Array.from({ length: 8 }).map((_, i) => <Bx key={i} p={[i * 0.08 - 0.3, 0, 0]} s={[0.05, 0.6, 0.1]} c="#F2F0EA" e="#FF7A2E" ei={heat * (0.55 + 0.1 * Math.sin(t * 5 + i))} />)}
      {heat > 0 ? <pointLight position={[0, 0.2, 0.4]} intensity={heat * 4} distance={2.5} color="#FF8A3D" /> : null}
      {radOff ? <Plane p={[0, -0.05, 0.07]} w={0.4} h={0.18} tex={textTexture('radoff', { w: 256, h: 112, bg: NAVY, lines: [{ text: 'OFF', x: 128, y: 60, size: 80, color: '#fff', weight: 900 }] })} basic /> : null}
    </group>
    {thermo ? <group position={thermoPos}><Bx p={[0, 0, 0]} s={[0.36, 0.36, 0.04]} c="#F4F4F2" />
      <Plane p={[0, 0, 0.022]} w={0.3} h={0.3} tex={textTexture(`thermo${thermo}`, { w: 256, h: 256, bg: '#C8102E', lines: [{ text: thermo, x: 128, y: 120, size: 96, color: '#fff', weight: 900 }, { text: 'HEATING ON', x: 128, y: 210, size: 30, color: '#fff', weight: 800 }] })} basic /></group> : null}
    {cal ? <group position={calPos}>{cal}</group> : null}
    {tv}
  </group>
);

// ---------- the chart: bars of £ a year, 0.7 m per £1,000 ----------
const K = 0.7 / 1000;
const BARS = {
  y19: { x: -1.2, v: 1137, c: '#3F7FB0', lab: 'JAN 2019' },
  y22: { x: -0.4, v: 3549, c: RED, lab: 'OCT 2022' },
  now: { x: 0.4, v: 1723, c: AMBER, lab: 'NOW · OCT 2026' },
  j27: { x: 1.2, v: 2166, c: '#E8263A', lab: 'JAN 2027' },
};
const BZ = 0.35, BWD = 0.5;
const stripes = (c: string) => textTexture(`barstripe${c}`, { w: 128, h: 128, bg: c, lines: [], draw: (g) => { g.fillStyle = 'rgba(255,255,255,.12)'; for (let y = 0; y < 128; y += 32) g.fillRect(0, y, 128, 12); } });
const Bar: React.FC<{ x: number; h: number; c: string; z?: number; split?: [number, string]; glow?: [number, number] }> = ({ x, h, c, z = BZ, split, glow }) => h <= 0.01 ? null : (
  <group position={[x, 0, z]}>
    <mesh position={[0, h / 2, 0]} castShadow><boxGeometry args={[BWD, h, BWD]} /><meshStandardMaterial color={c} roughness={0.5} map={stripes(c)} /></mesh>
    {split && h > split[0] ? <mesh position={[0, (split[0] + h) / 2, 0]}><boxGeometry args={[BWD + 0.02, h - split[0], BWD + 0.02]} /><meshStandardMaterial color={split[1]} roughness={0.5} emissive={split[1]} emissiveIntensity={0.35} /></mesh> : null}
    {glow && h > glow[0] ? <mesh position={[0, (glow[0] + Math.min(h, glow[1])) / 2, 0]}><boxGeometry args={[BWD + 0.03, Math.min(h, glow[1]) - glow[0], BWD + 0.03]} /><meshStandardMaterial color={GOLD} emissive="#FFB000" emissiveIntensity={0.6} /></mesh> : null}
    <mesh position={[0, 0.004, 0]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[BWD + 0.25, BWD + 0.25]} /><meshBasicMaterial color={c} transparent opacity={0.3} /></mesh>
  </group>
);
/** a literal price cap: a baseball cap that says PRICE CAP */
const capTex = () => textTexture('pricecap', { w: 256, h: 96, bg: '#1F2F4F', lines: [{ text: 'PRICE CAP', x: 128, y: 50, size: 44, color: GOLD, weight: 900 }] });
const Cap: React.FC<{ glow?: number }> = ({ glow = 0 }) => (
  <group scale={1.6}>
    <mesh position={[0, 0, 0]}><sphereGeometry args={[0.16, 24, 14, 0, PI * 2, 0, PI / 2]} /><M c="#1F2F4F" r={0.7} e={GOLD} ei={glow} /></mesh>
    <mesh position={[0, 0.005, 0.2]} rotation={[-0.15, 0, 0]} scale={[1, 0.12, 0.75]}><cylinderGeometry args={[0.15, 0.15, 0.08, 24]} /><M c="#16223A" /></mesh>
    {/* label wrapped on the crown (a flat plane cut into the dome and read "PRI CAP") */}
    <mesh><sphereGeometry args={[0.164, 32, 8, PI / 2 - 0.78, 1.56, 0.92, 0.5]} /><meshBasicMaterial map={capTex()} toneMapped={false} side={THREE.DoubleSide} /></mesh>
    <mesh position={[0, 0.16, 0]}><sphereGeometry args={[0.018, 8, 8]} /><M c="#16223A" /></mesh>
  </group>
);
/** HTML tag above a bar (outside the grade: keeps its colour in the B&W past) */
const Tag: React.FC<{ proj: (w: V3) => [number, number]; p: V3; val: string; lab: string; c: string; k?: number; size?: number }> = ({ proj, p, val, lab, c, k = 1, size = 1 }) => {
  if (k <= 0.02) return null;
  const [x, y] = proj(p);
  return <div style={{ position: 'absolute', left: x - 230 * size, top: y - 150 * size, width: 460 * size, textAlign: 'center', transform: `scale(${0.5 + 0.5 * k})`, transformOrigin: '50% 100%', opacity: clamp(k * 2) }}>
    <div style={{ display: 'inline-block', background: c, border: '6px solid #111', borderRadius: 22, padding: `${8 * size}px ${22 * size}px`, boxShadow: '0 10px 0 rgba(0,0,0,.35)', fontFamily: 'Inter', color: '#fff' }}>
      <div style={{ fontSize: 76 * size, fontWeight: 900, lineHeight: 1 }}>{val}</div>
      <div style={{ fontSize: 30 * size, fontWeight: 800, marginTop: 2, color: CREAM }}>{lab}</div>
    </div></div>;
};
const fmt = (v: number) => '£' + Math.round(v).toLocaleString('en-GB');

const Note100: React.FC = () => (
  <group>
    <mesh><boxGeometry args={[0.3, 0.15, 0.004]} /><M c="#C9473E" r={0.7} /></mesh>
    <mesh position={[0, 0, 0.003]}><planeGeometry args={[0.28, 0.13]} /><meshBasicMaterial map={textTexture('n100', { w: 256, h: 120, bg: '#E9D7C7', lines: [{ text: '£100', x: 128, y: 52, size: 64, color: RED, weight: 900 }, { text: 'HELP', x: 128, y: 100, size: 26, color: '#333', weight: 800 }] })} /></mesh>
  </group>
);
const Phone: React.FC = () => (
  <group rotation={[0.1, 0, 0]}><mesh><boxGeometry args={[0.075, 0.15, 0.009]} /><M c="#15161A" r={0.3} /></mesh>
    <mesh position={[0, 0, 0.005]}><planeGeometry args={[0.066, 0.14]} /><meshStandardMaterial color="#9FD0FF" emissive="#6FA8E0" emissiveIntensity={0.7} /></mesh></group>
);
const Banana: React.FC = () => <group rotation={[0, 0, 0.3]}><mesh><boxGeometry args={[0.2, 0.08, 0.09]} /><M c="#9A6030" /></mesh><mesh position={[0, 0.045, 0]}><boxGeometry args={[0.19, 0.01, 0.085]} /><M c="#6E3E1A" /></mesh></group>;
const Spinner: React.FC<{ t: number }> = ({ t }) => <group rotation={[PI / 2, 0, t * 25]}>{[0, 1, 2].map((i) => <mesh key={i} position={[Math.cos(i * 2.09) * 0.04, Math.sin(i * 2.09) * 0.04, 0]}><cylinderGeometry args={[0.02, 0.02, 0.012, 14]} /><M c="#3D8BFF" m={0.4} /></mesh>)}<mesh><cylinderGeometry args={[0.014, 0.014, 0.014, 12]} /><M c="#ddd" m={0.8} /></mesh></group>;

const ARMS = { shL: [8, 8] as [number, number], elL: 15, shR: [8, 8] as [number, number], elR: 15 };
const COLD = { shL: [30, -10] as [number, number], elL: 110, twL: 60, shR: [30, -10] as [number, number], elR: 110, twR: 60, handL: 'fist' as const, handR: 'fist' as const };
const actor = (who: string, keys: Key3[], extra: Partial<TTActor> = {}): TTActor => ({ who, seed: 0.4, keys, ...extra });
const rel = (t0: number, keys: Key3[]): Key3[] => keys.map(([t, p, e]) => [t - t0, p, e]);

// ---------- shots ----------
// A (1-2): Jan 1st, the 2027 bar rises; +26%; snow, Alfie cold
const shotA: TTShot = {
  id: 'jan', t0: 0, t1: A19 + RW,
  cam: [[0, cam([0.45, 1.45, 5.2], [0.45, 1.15, 0.4], 46)], [S(2), cam([0.45, 1.4, 4.9], [0.5, 1.15, 0.4], 46), 'lin'], [A19, cam([0.45, 1.35, 4.7], [0.5, 1.15, 0.4], 46), 'lin']],
  set: (c) => { const u = prog(c.t, T_2166 - 0.8, T_2166 + 0.1, 'out');
    return <group><Home t={c.t} snow cal={<Calendar top="JANUARY" big="1" flipAt={0.2} t={c.t} prev={['DECEMBER', '31']} />} meter={['ENERGY BILL', fmt(1723 + 443 * u), 'A YEAR', u > 0.5 ? '#FF6B6B' : '#FFFFFF']} flame={0.5} calPos={[0.98, 1.95, -0.97]} />
      <Bar x={BARS.j27.x} h={BARS.j27.v * K * u} c={BARS.j27.c} />
    </group>; },
  cast: [actor('lead', [[0, { x: -0.15, z: 1.0, ry: 0.35, face: 'neutral', ...ARMS }], [T_2166, { face: 'shock', headTurn: 25, headNod: -14 }, 'out'],
    [S(2), { face: 'worried', ...COLD, headTurn: 10, headNod: 4 }], [S(2) + 0.4, { sway: 0.01 }], [S(2) + 0.6, { sway: -0.01 }], [S(2) + 0.8, { sway: 0.01 }], [S(2) + 1.0, { sway: -0.01 }]], { look: ALFIE_COLD })],
  overlay: (c) => { const u = prog(c.t, T_2166 - 0.8, T_2166 + 0.1, 'out'), h = BARS.j27.v * K;
    return <><Tag proj={c.proj} p={[BARS.j27.x, h * u + 0.05, BZ]} val={fmt(2166 * u)} lab="A YEAR · JAN 2027 · GB" c={BARS.j27.c} k={u} />
      {c.t > T_26 - 0.1 ? <UpBadge t={c.t} at={T_26} proj={c.proj} p={[BARS.j27.x - 0.5, h * 0.55, BZ]} txt="+26%" /> : null}</>; },
};
const UpBadge: React.FC<{ t: number; at: number; proj: (w: V3) => [number, number]; p: V3; txt: string; c?: string }> = ({ t, at, proj, p, txt, c = RED }) => {
  const k = prog(t, at - 0.1, at + 0.15, 'back'); const [x, y] = proj(p);
  return <div style={{ position: 'absolute', left: x - 170, top: y - 70, width: 340, textAlign: 'center', transform: `scale(${k}) rotate(-6deg)`, fontFamily: 'Inter', fontWeight: 900, fontSize: 96, color: '#fff', background: c, border: '6px solid #111', borderRadius: 26, boxShadow: '0 10px 0 rgba(0,0,0,.35)' }}>{txt} ▲</div>;
};

// B (3): 2019, in black and white. Hipster Alfie, the cap arrives, £1,137
const capOn = (x: number, h: number, ts: number, t0: number): V3 => [x, lerp(h + 1.6, h, prog(ts, t0, t0 + 0.4, 'in')), BZ];
const shotB: TTShot = {
  id: 'y2019', t0: A19 + RW, t1: A22 + RW,
  cam: [[0, cam([-0.75, 1.45, 4.4], [-0.75, 1.1, 0.4], 44)], [A22 - A19, cam([-0.7, 1.4, 4.1], [-0.72, 1.1, 0.4], 44), 'lin']],
  set: (c) => { const h = BARS.y19.v * K * prog(c.t, T_CAP - 0.5, T_CAP, 'out');
    return <group><Home t={c.t} snow={false} night={false} cal={<Calendar top="2019" big="JAN" />} calPos={[-1.45, 1.85, -0.97]} meter={['ENERGY BILL', '£1,137', 'A YEAR', '#7FE0A0']} flame={0.5} />
      <Bar x={BARS.y19.x} h={h} c={BARS.y19.c} />
      {c.t > T_CAP - 0.1 ? <group position={capOn(BARS.y19.x, BARS.y19.v * K, c.t, T_CAP - 0.1)}><Cap /></group> : null}
    </group>; },
  cast: [actor('lead', rel(A19 + RW, [[A19 + RW, { x: -0.25, z: 1.15, ry: -0.35, face: 'happy', ...ARMS, shR: [50, 10], elR: 80 }], [T_1137, { face: 'laugh', headTilt: 8 }], [T_1137 + 0.6, { face: 'happy' }]]),
    { head: () => <Hipster2019 />, heldR: (ts) => <Spinner t={ts} /> })],
  overlay: (c) => <Tag proj={c.proj} p={[BARS.y19.x, BARS.y19.v * K + 0.32, BZ]} val="£1,137" lab="A YEAR · JAN 2019" c={BARS.y19.c} k={prog(c.t, T_1137 - 0.25, T_1137 + 0.05, 'out')} />,
};

// C (4): 2022, still B&W, a second rewind. Lockdown Alfie; the hob bursts; the bar shoots up and launches the cap
const shotC: TTShot = {
  id: 'y2022', t0: A22 + RW, t1: S(5) - 0.05,
  cam: [[0, cam([-1.05, 1.45, 3.9], [-1.3, 1.1, -0.3], 46)], [T_3549 - (A22 + RW) - 0.35, cam([-1.0, 1.45, 3.7], [-1.25, 1.1, -0.3], 46), 'lin'], [T_3549 - (A22 + RW) + 0.5, cam([-0.6, 1.7, 5.6], [-0.65, 1.55, 0.3], 50), 'out'], [S(5) - (A22 + RW), cam([-0.6, 1.7, 5.4], [-0.65, 1.55, 0.3], 50), 'lin']],
  shake: [[T_BOOM - (A22 + RW), 1], [T_3549 - (A22 + RW), 1.3]],
  set: (c) => { const u = prog(c.t, T_3549 - 0.4, T_3549 + 0.15, 'out'), h = BARS.y22.v * K * u; const boom = prog(c.t, T_BOOM - 0.05, T_BOOM + 0.6, 'out');
    return <group><Home t={c.t} snow={false} night={false} cal={<Calendar top="2022" big="OCT" />} calPos={[-2.25, 1.85, -0.97]} meter={['ENERGY BILL', fmt(1137 + (3549 - 1137) * u), 'A YEAR', '#FF6B6B']} flame={0.5 + 1.2 * boom} boom={c.t < T_BOOM + 0.9 ? boom : 0} />
      <Bar x={BARS.y19.x} h={BARS.y19.v * K} c={BARS.y19.c} />
      <group position={[BARS.y19.x, BARS.y19.v * K, BZ]}>{u < 0.05 ? <Cap /> : null}</group>
      <Bar x={BARS.y22.x} h={h} c={BARS.y22.c} />
      {u >= 0.05 ? <group position={[BARS.y22.x, h, BZ]} rotation={[0, 0, Math.sin(c.t * 9) * 0.15 * (1 - u)]}><Cap /></group> : null}
    </group>; },
  cast: [actor('lead', rel(A22 + RW, [[A22 + RW, { x: -0.85, z: 1.5, ry: -0.6, face: 'neutral', ...ARMS, shR: [45, 10], elR: 85 }], [T_BOOM, { face: 'shock', headTurn: -20, spine: -8 }, 'out'], [T_3549, { face: 'scream', headNod: -25, headTurn: -15, shL: [60, 30], elL: 40 }, 'out']]),
    { head: () => <Lockdown2022 />, heldR: () => <Banana /> })],
  overlay: (c) => <><Fire proj={c.proj} p={[-1.75, 1.75, -0.7]} t={c.t} at={T_BOOM} size={1.1} label="BOOM!" until={T_3549 - 0.2} />
    <Tag proj={c.proj} p={[BARS.y19.x, BARS.y19.v * K + 0.32, BZ]} val="£1,137" lab="JAN 2019" c={BARS.y19.c} size={0.8} />
    <Tag proj={c.proj} p={[BARS.y22.x, BARS.y22.v * K * prog(c.t, T_3549 - 0.4, T_3549 + 0.15, 'out') + 0.42, BZ]} val={fmt(1137 + (3549 - 1137) * prog(c.t, T_3549 - 0.4, T_3549 + 0.15, 'out'))} lab="A YEAR · OCT 2022" c={RED} k={prog(c.t, T_3549 - 0.4, T_3549, 'out')} /></>,
};

// D (5): the government steps in: a minister hands money that pours into the 2022 bar; the top part turns "GOV PAID"
const GOV_SPLIT = 2500 * K;
const shotD: TTShot = {
  id: 'gov', t0: S(5) - 0.05, t1: B_NOW,
  cam: [[0, cam([-0.1, 1.55, 5.4], [-0.2, 1.4, 0.4], 48)], [E(5) - S(5) + 0.3, cam([-0.1, 1.55, 5.1], [-0.2, 1.4, 0.4], 48), 'lin']],
  set: (c) => { const paid = prog(c.t, T_PAY - 0.3, T_PAY + 0.3, 'io');
    return <group><Home t={c.t} snow={false} night={false} cal={<Calendar top="2022" big="OCT" />} flame={0.8} />
      <Bar x={BARS.y19.x} h={BARS.y19.v * K} c={BARS.y19.c} />
      <Bar x={BARS.y22.x} h={BARS.y22.v * K} c={BARS.y22.c} split={paid > 0.05 ? [lerp(BARS.y22.v * K, GOV_SPLIT, paid), GREEN] : undefined} />
      <group position={[BARS.y22.x, BARS.y22.v * K, BZ]}><Cap /></group>
      {Array.from({ length: 14 }).map((_, i) => { const t0 = T_GOV + 0.1 + i * 0.1, u = prog(c.t, t0, t0 + 0.8, 'io');
        return c.t > t0 && u < 1 ? <FallingNote key={i} from={[0.25, 1.35, 1.3]} to={[BARS.y22.x + ((i % 3) - 1) * 0.12, 2.1, BZ + 0.3]} u={u} spin={1 + (i % 3)} s={2.2} /> : null; })}
    </group>; },
  cast: [{ who: 'minister', look: MINISTER, seed: 2.7, mute: true, keys: rel(S(5) - 0.05, [[S(5) - 0.05, { x: 1.6, z: 1.3, ry: -1.2, face: 'smug', ...ARMS, shR: [60, 15], elR: 50 }], [T_GOV, { x: 0.5, ry: -0.8 }, 'out'], [T_GOV + 0.3, { shR: [90, 10], elR: 20, handR: 'open' }], [T_PAY + 0.6, { face: 'happy' }]]),
    heldR: (ts) => ts < T_PAY - (S(5) - 0.05) ? <group scale={1.6}><Envelope fat={1.4} /></group> : null },
    actor('lead', rel(S(5) - 0.05, [[S(5) - 0.05, { x: -0.85, z: 1.6, ry: 0.5, face: 'worried', ...ARMS }], [T_PAY + 0.3, { face: 'happy', headTilt: 8 }]]), { head: () => <Lockdown2022 /> })],
  overlay: (c) => <><Tag proj={c.proj} p={[BARS.y22.x, BARS.y22.v * K + 0.42, BZ]} val="£3,549" lab="OCT 2022" c={RED} size={0.8} />
    {c.t > T_PAY - 0.1 ? <SideTag proj={c.proj} p={[BARS.y22.x + 0.3, (GOV_SPLIT + BARS.y22.v * K) / 2, BZ]} t={c.t} at={T_PAY} txt="GOV PAID PART" c={GREEN} /> : null}</>,
};
const Fire: React.FC<{ proj: (w: V3) => [number, number]; p: V3; t: number; at: number; size?: number; label?: string; until?: number }> = ({ proj, p, t, at, size = 1, label, until = Infinity }) => {
  if (t < at - 0.05 || t > until) return null;
  const k = prog(t, at - 0.05, at + 0.2, 'back'); const [x, y] = proj(p); const wob = 1 + 0.06 * Math.sin(t * 22);
  return <div style={{ position: 'absolute', left: x - 200 * size, top: y - 220 * size, width: 400 * size, textAlign: 'center', transform: `scale(${k * wob})`, transformOrigin: '50% 80%' }}>
    <div style={{ fontFamily: 'Noto Color Emoji', fontSize: 260 * size, lineHeight: 1 }}>🔥</div>
    {label ? <div style={{ fontFamily: 'Inter', fontWeight: 900, fontSize: 90 * size, color: '#FFD400', textShadow: '-5px 0 0 #000, 5px 0 0 #000, 0 5px 0 #000, 0 -5px 0 #000', marginTop: -30 * size, transform: 'rotate(-8deg)' }}>{label}</div> : null}
  </div>;
};
const SideTag: React.FC<{ proj: (w: V3) => [number, number]; p: V3; t: number; at: number; txt: string; c: string; left?: boolean }> = ({ proj, p, t, at, txt, c, left }) => {
  const k = prog(t, at - 0.1, at + 0.15, 'back'); const [x, y] = proj(p);
  return <div style={{ position: 'absolute', ...(left ? { right: 1080 - x + 10 } : { left: x + 10 }), top: y - 45, transform: `scale(${k})`, transformOrigin: left ? '100% 50%' : '0% 50%', fontFamily: 'Inter', fontWeight: 900, fontSize: left ? 66 : 52, color: '#fff', background: c, border: '5px solid #111', borderRadius: 18, padding: '6px 18px', whiteSpace: 'nowrap' }}>{left ? `${txt} ▶` : `◀ ${txt}`}</div>;
};

// E (6): back to today (FF), Alfie hopeful: "So we're fine now, right?"
const shotE: TTShot = {
  id: 'fine', t0: B_NOW, t1: S(7) - 0.05,
  cam: [[0, cam([0.0, 1.45, 3.0], [-0.05, 1.22, 0.8], 40)], [E(6) - S(6) + 0.3, cam([0.0, 1.45, 2.8], [-0.05, 1.22, 0.8], 40), 'lin']],
  set: (c) => <group><Home t={c.t} cal={<Calendar top="TODAY" big="DEC" red={false} />} flame={0.5} /></group>,
  cast: [actor('lead', [[0, { x: 0, z: 0.85, face: 'happy', ...ARMS }], [0.25, { shR: [120, 20], elR: 40, handR: 'fist', headTilt: 10, face: 'happy' }, 'back']])],
};

// F (7-8): today £1,723, January £2,166; all four bars; almost double the 2019 start
const ALL = (c: { t: number }, opts: { now?: number; j27?: number; glow19?: number; gap?: boolean } = {}) => <group>
  <Bar x={BARS.y19.x} h={BARS.y19.v * K} c={BARS.y19.c} />
  <group position={[BARS.y19.x, BARS.y19.v * K, BZ]}><Cap glow={opts.glow19 ?? 0} /></group>
  <Bar x={BARS.y22.x} h={BARS.y22.v * K} c={BARS.y22.c} split={[GOV_SPLIT, GREEN]} />
  <Bar x={BARS.now.x} h={BARS.now.v * K * (opts.now ?? 1)} c={BARS.now.c} />
  <Bar x={BARS.j27.x} h={BARS.j27.v * K * (opts.j27 ?? 1)} c={BARS.j27.c} glow={opts.gap ? [BARS.now.v * K, BARS.j27.v * K] : undefined} />
</group>;
const shotF: TTShot = {
  id: 'now', t0: S(7) - 0.05, t1: S(9) - 0.05,
  cam: [[0, cam([0.6, 1.3, 4.4], [0.75, 1.0, 0.35], 46)], [T_2166B - S(7) + 0.4, cam([0.6, 1.3, 4.2], [0.75, 1.0, 0.35], 46), 'lin'], [S(8) - S(7) + 0.5, cam([0, 0.75, 7.6], [0, 2.3, 0.35], 50), 'io'], [S(9) - S(7), cam([0, 0.75, 7.4], [0, 2.3, 0.35], 50), 'lin']],
  set: (c) => <group><Home t={c.t} cal={<Calendar top="TODAY" big="DEC" red={false} />} flame={0.5} />
    {ALL(c, { now: prog(c.t, T_1723 - 0.6, T_1723 + 0.05, 'out'), j27: prog(c.t, T_2166B - 0.6, T_2166B + 0.05, 'out'), glow19: c.t > T_DOUBLE - 0.2 ? 0.5 + 0.3 * Math.sin(c.t * 8) : 0 })}</group>,
  cast: [],
  overlay: (c) => { const wide = c.t > S(8) - 0.1; const sz = wide ? 0.62 : 0.85;
    return <>
      {wide ? <Tag proj={c.proj} p={[BARS.y19.x, BARS.y19.v * K + 0.36, BZ]} val="£1,137" lab="2019" c={BARS.y19.c} size={sz} /> : null}
      {wide ? <Tag proj={c.proj} p={[BARS.y22.x, BARS.y22.v * K + 0.08, BZ]} val="£3,549" lab="2022" c={RED} size={sz} /> : null}
      <Tag proj={c.proj} p={[BARS.now.x, BARS.now.v * K * prog(c.t, T_1723 - 0.6, T_1723 + 0.05, 'out') + 0.05, BZ]} val="£1,723" lab={wide ? 'NOW' : 'NOW · OCT 2026'} c={AMBER} size={sz} k={prog(c.t, T_1723 - 0.3, T_1723 + 0.05, 'out')} />
      <Tag proj={c.proj} p={[BARS.j27.x, BARS.j27.v * K * prog(c.t, T_2166B - 0.6, T_2166B + 0.05, 'out') + 0.05, BZ]} val="£2,166" lab={wide ? 'JAN 2027' : 'A YEAR · JAN 2027'} c={BARS.j27.c} size={sz} k={prog(c.t, T_2166B - 0.3, T_2166B + 0.05, 'out')} />
      {c.t > T_DOUBLE - 0.15 ? <DoubleBracket c={c} /> : null}
    </>; },
};
const DoubleBracket: React.FC<{ c: { t: number; proj: (w: V3) => [number, number] } }> = ({ c }) => {
  const k = prog(c.t, T_DOUBLE - 0.15, T_DOUBLE + 0.2, 'back');
  const [x1, y1] = c.proj([BARS.y19.x, -0.02, BZ + 0.3]), [x2] = c.proj([BARS.j27.x, -0.02, BZ + 0.3]);
  return <div style={{ position: 'absolute', left: x1, width: x2 - x1, top: y1 + 10, height: 150, transform: `scaleX(${k})`, borderLeft: '8px solid #FFD400', borderRight: '8px solid #FFD400', borderBottom: '8px solid #FFD400', borderRadius: '0 0 24px 24px', textAlign: 'center' }}>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 40, fontFamily: 'Inter', fontWeight: 900, fontSize: 84, color: GOLD, textShadow: '0 0 0 #000, -4px 0 0 #000, 4px 0 0 #000, 0 4px 0 #000, 0 -4px 0 #000' }}>ALMOST ×2</div></div>;
};

// G (9): the smart meter: gas use down 17%; the hob flame gets smaller
const shotG: TTShot = {
  id: 'meter', t0: S(9) - 0.05, t1: S(10) - 0.05,
  cam: [[0, cam([1.15, 1.35, 2.6], [1.4, 1.2, -0.9], 42)], [S(10) - S(9), cam([1.15, 1.35, 2.35], [1.4, 1.2, -0.9], 42), 'lin']],
  set: (c) => { const u = prog(c.t, T_17 - 0.6, T_17 + 0.1, 'io'); const pct = Math.round(100 - 17 * u);
    return <group><Home t={c.t} cal={<Calendar top="TODAY" big="DEC" red={false} />} meter={['GAS YOU USE', u > 0.95 ? '-17%' : `${pct}%`, 'vs LAST REVIEW', u > 0.95 ? '#7FE0A0' : '#FFFFFF']} flame={0.9 - 0.4 * u} /></group>; },
  cast: [actor('lead', [[0, { x: 0.95, z: 0.55, ry: 0.5, face: 'thinking', ...ARMS, shR: [70, 20], elR: 30, handR: 'point' }]])],
};
// G2 (10): use less, pay more: two bars beside Alfie, one going down, one going up
const shotG2: TTShot = {
  id: 'lessmore', t0: S(10) - 0.05, t1: S(11) - 0.05,
  cam: [[0, cam([0, 1.3, 4.4], [0, 1.25, 0.4], 46)], [S(11) - S(10), cam([0, 1.3, 4.2], [0, 1.25, 0.4], 46), 'lin']],
  set: (c) => { const d = prog(c.t, T_LESS - 0.3, T_LESS + 0.3, 'io'), up = prog(c.t, T_MORE - 0.3, T_MORE + 0.3, 'io');
    return <group><Home t={c.t} cal={<Calendar top="TODAY" big="DEC" red={false} />} flame={0.5} />
      <Bar x={-0.62} h={1.3 - 0.45 * d} c={GREEN} /><Bar x={0.62} h={1.0 + 0.75 * up} c={RED} /></group>; },
  cast: [actor('lead', [[0, { x: 0, z: 1.1, face: 'thinking', ...ARMS }], [T_LESS - (S(10) - 0.05), { headTurn: -30, face: 'neutral' }], [T_MORE - (S(10) - 0.05), { headTurn: 30, face: 'disbelief', shL: [120, 22], elL: 115, twL: 40 }, 'out']])],
  overlay: (c) => { const d = prog(c.t, T_LESS - 0.3, T_LESS + 0.3, 'io'), up = prog(c.t, T_MORE - 0.3, T_MORE + 0.3, 'io');
    return <><Tag proj={c.proj} p={[-0.62, 1.3 - 0.45 * d + 0.05, BZ]} val="USE ▼" lab="ENERGY" c={GREEN} size={0.8} k={prog(c.t, 0, 0.3)} />
      <Tag proj={c.proj} p={[0.62, 1.0 + 0.75 * up + 0.05, BZ]} val="PAY ▲" lab="£ A YEAR" c={RED} size={0.8} k={prog(c.t, 0.1, 0.4)} /></>; },
};

// H (11): Nan, heating off since October: coat, blanket, cold breath, a cup of tea, radiator OFF, October calendar
const Blanket: React.FC = () => <group position={[0, 1.12, -0.05]}><mesh scale={[1, 1.1, 0.55]}><sphereGeometry args={[0.24, 18, 14, 0, PI * 2, 0, PI / 1.6]} /><M c="#B0453A" r={0.95} /></mesh></group>;
const shotH: TTShot = {
  id: 'nan', t0: S(11) - 0.05, t1: S(12) - 0.05,
  cam: [[0, cam([1.75, 1.25, 3.0], [2.05, 1.05, 0.0], 44)], [S(12) - S(11), cam([1.75, 1.22, 2.8], [2.05, 1.05, 0.0], 44), 'lin']],
  set: (c) => <group><Home t={c.t} wall="#E6D6C2" floor="#8E7058" radOff radX={2.55} meterOn={false} calPos={[1.95, 1.9, -0.97]} cal={<Calendar top="OCTOBER" big="OFF" />} />
    <group position={[1.75, 0, 0.45]}><Blanket /></group>
    {Array.from({ length: 4 }).map((_, i) => { const k = ((c.t * 0.9 + i * 0.25) % 1); return <mesh key={i} position={[1.76 + k * 0.12, 1.2 + k * 0.12, 0.62 + k * 0.1]} scale={0.03 + k * 0.05}><sphereGeometry args={[1, 10, 8]} /><meshStandardMaterial color="#FFFFFF" transparent opacity={0.45 * (1 - k)} /></mesh>; })}
  </group>,
  cast: [actor('nan', [[0, { x: 1.75, z: 0.45, ry: -0.15, face: 'warm', shL: [30, -10], elL: 100, twL: 60, shR: [30, 10], elR: 95, headTilt: 6 }], [0.9, { face: 'smug', headNod: 6 }]], { seed: 1.1, heldR: () => <Teacup /> })],
};

// I (12): the news on the TV: gas prices x3 since the conflict in the Middle East; three flames stack up
const mapTex = (pulse: number, x3: number) => textTexture(`map${pulse}_${x3}`, { w: 640, h: 380, bg: '#18385A', lines: [], draw: (g) => {
  g.fillStyle = '#5F8C5A';
  const blob = (pts: number[][]) => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); };
  blob([[150, 40], [330, 30], [370, 120], [300, 170], [250, 160], [180, 140], [140, 90]]);            // Europe
  blob([[95, 70], [115, 50], [125, 95], [105, 110]]);                                                   // Britain
  blob([[360, 180], [470, 160], [540, 230], [490, 320], [400, 300], [350, 240]]);                       // Middle East
  blob([[170, 200], [330, 190], [360, 360], [230, 380], [160, 300]]);                                   // Africa
  g.strokeStyle = '#FFD400'; g.setLineDash([14, 10]); g.lineWidth = 7; g.beginPath(); g.moveTo(440, 240); g.quadraticCurveTo(260, 140, 115, 85); g.stroke(); g.setLineDash([]);
  g.fillStyle = `rgba(232,38,58,${0.35 + 0.4 * pulse})`; g.beginPath(); g.arc(445, 240, 40 + 20 * pulse, 0, PI * 2); g.fill();
  g.fillStyle = '#4A4E58'; [[420, 200], [450, 190], [480, 205]].forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 26, 0, PI * 2); g.fill(); });
  g.fillStyle = '#fff'; g.font = '900 36px Inter'; g.textAlign = 'center'; g.fillText('MIDDLE EAST', 450, 300); g.fillText('UK', 110, 140);
  g.fillStyle = '#C8102E'; g.fillRect(0, 330, 640, 50); g.fillStyle = '#fff'; g.font = '900 34px Inter'; g.fillText(x3 ? 'GAS PRICES ROUGHLY ×3' : 'GAS PRICES', 320, 366);
} });
const Flame: React.FC<{ s: number; t: number }> = ({ s, t }) => s <= 0.05 ? null : <group scale={s}>
  <mesh position={[0, 0.18, 0]} scale={[1, 1 + 0.08 * Math.sin(t * 14), 1]}><coneGeometry args={[0.12, 0.36, 16]} /><meshBasicMaterial color="#3D8BFF" /></mesh>
  <mesh position={[0, 0.13, 0.02]}><coneGeometry args={[0.06, 0.22, 12]} /><meshBasicMaterial color="#BFE0FF" /></mesh></group>;
const shotI: TTShot = {
  id: 'news', t0: S(12) - 0.05, t1: S(13) - 0.05,
  cam: [[0, cam([-0.95, 1.3, 2.9], [-1.15, 1.15, -0.6], 44)], [S(13) - S(12), cam([-0.95, 1.3, 2.7], [-1.15, 1.15, -0.6], 44), 'lin']],
  set: (c) => { const x3 = c.t > T_TRIPLE - 0.1 ? 1 : 0, pulse = c.t > T_MIDDLE - 0.2 ? Math.round((0.5 + 0.5 * Math.sin(c.t * 8)) * 4) / 4 : 0;
    return <group><Home t={c.t} cal={<Calendar top="TODAY" big="DEC" red={false} />} flame={0.5}
      tv={<group position={[-1.45, 1.6, -0.94]}><Bx p={[0, 0, 0]} s={[1.18, 0.72, 0.05]} c="#111" r={0.3} /><Plane p={[0, 0, 0.03]} w={1.1} h={0.65} tex={mapTex(pulse, x3)} basic /></group>} />
    </group>; },
  overlay: (c) => <>{[0, 1, 2].map((i) => <Fire key={i} proj={c.proj} p={[-0.72, 1.05 + i * 0.32, -0.6]} t={c.t} at={T_TRIPLE + i * 0.15} size={0.55} />)}</>,
  cast: [actor('lead', [[0, { x: -0.2, z: 0.9, ry: -0.7, face: 'worried', ...ARMS }], [T_TRIPLE - (S(12) - 0.05), { face: 'shock', headNod: -6 }]])],
};

// J (13): £100 of help flutters into Alfie's hand; the January jump glows: +£443
const shotJ: TTShot = {
  id: 'help', t0: S(13) - 0.05, t1: S(14) - 0.05,
  cam: [[0, cam([0.3, 1.35, 4.3], [0.4, 1.1, 0.35], 48)], [S(14) - S(13), cam([0.3, 1.35, 4.1], [0.4, 1.1, 0.35], 48), 'lin']],
  set: (c) => { const fall = prog(c.t, T_100 - 0.6, T_100 + 0.4, 'out');
    return <group><Home t={c.t} cal={<Calendar top="JANUARY" big="1" />} calPos={[-0.45, 1.85, -0.97]} flame={0.5} />
      <Bar x={BARS.now.x} h={BARS.now.v * K} c={BARS.now.c} />
      <Bar x={BARS.j27.x} h={BARS.j27.v * K} c={BARS.j27.c} glow={c.t > T_443 - 0.2 ? [BARS.now.v * K, BARS.j27.v * K] : undefined} />
      {fall < 1 ? <group position={[lerp(-0.05, -0.18, fall) + 0.1 * Math.sin(c.t * 6) * (1 - fall), lerp(2.6, 1.15, fall), 1.15]} rotation={[0.3, Math.sin(c.t * 5) * 0.6 * (1 - fall), Math.sin(c.t * 4) * 0.4]} scale={1.4}><Note100 /></group> : null}
    </group>; },
  cast: [actor('lead', [[0, { x: -0.25, z: 1.1, ry: 0.25, face: 'neutral', ...ARMS, shR: [55, 10], elR: 60, handR: 'open' }], [T_100 + 0.4 - (S(13) - 0.05), { face: 'happy' }], [T_443 - (S(13) - 0.05), { face: 'sad', headTurn: 30, headNod: -10 }]],
    { heldR: (ts) => ts > T_100 + 0.4 - (S(13) - 0.05) ? <group scale={1.4}><Note100 /></group> : null })],
  overlay: (c) => <><Tag proj={c.proj} p={[BARS.now.x, BARS.now.v * K + 0.05, BZ]} val="£1,723" lab="NOW" c={AMBER} size={0.7} />
    <Tag proj={c.proj} p={[BARS.j27.x, BARS.j27.v * K + 0.05, BZ]} val="£2,166" lab="JAN 2027" c={BARS.j27.c} size={0.7} />
    {c.t > T_443 - 0.15 ? <SideTag proj={c.proj} p={[BARS.j27.x - 0.27, (BARS.now.v + BARS.j27.v) / 2 * K + 0.3, BZ]} t={c.t} at={T_443} txt="+£443" c="#B07800" left /> : null}</>,
};

// K (14): send it to your mate who leaves the heating on all day: Mate sweating in a T-shirt, 28°C; share sheet, follow
const Sweat: React.FC<{ t: number }> = ({ t }) => <group>{[0, 1, 2].map((i) => { const k = ((t * 1.2 + i * 0.33) % 1); return <mesh key={i} position={[-0.12 + i * 0.12, 1.86 - k * 0.25, 0.2]}><sphereGeometry args={[0.018, 8, 8]} /><meshStandardMaterial color="#9FD8FF" transparent opacity={1 - k} /></mesh>; })}</group>;
const ShareSheet: React.FC<{ t: number; at: number; pick: number }> = ({ t, at, pick }) => {
  if (t < at) return null; const k = prog(t, at, at + 0.25, 'out'), sel = t > pick;
  const who = ['Mum', 'Mate', 'Group chat', 'Nan'];
  return <div style={{ position: 'absolute', left: 60, right: 60, bottom: 200, background: '#FFFFFF', borderRadius: 40, padding: 34, transform: `translateY(${(1 - k) * 700}px)`, fontFamily: 'Inter', boxShadow: '0 -10px 40px rgba(0,0,0,.4)' }}>
    <div style={{ fontSize: 40, fontWeight: 900, color: '#111', marginBottom: 24 }}>Send to</div>
    <div style={{ display: 'flex', justifyContent: 'space-between' }}>{who.map((n, i) => <div key={n} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: 200 }}>
      <div style={{ width: 130, height: 130, borderRadius: 65, background: ['#F7B2DC', '#BDE58F', '#9FD0FF', '#FFC94D'][i], border: sel && i === 1 ? '8px solid #1E5BC6' : '8px solid transparent', transform: sel && i === 1 ? 'scale(1.12)' : 'none', fontSize: 60, fontWeight: 900, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{n[0]}</div>
      <div style={{ fontSize: 30, fontWeight: 800, marginTop: 10, color: '#222' }}>{n}</div></div>)}</div></div>;
};
const FollowPop: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.15) return null; const k = prog(t, at - 0.15, at + 0.1, 'back'), done = t > at + 0.35;
  return <div style={{ position: 'absolute', left: 190, right: 190, top: 420, transform: `scale(${k})`, background: done ? '#2A2A30' : '#E8263A', borderRadius: 60, padding: '30px 0', textAlign: 'center', fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.45)' }}>{done ? 'Following ✓' : '+ Follow'}</div>;
};
const mateHot = (t0: number): TTActor => ({ who: 'mate', look: MATE_HOT, seed: 2.2, mute: true, keys: rel(t0, [[t0, { x: 0.95, z: 0.7, ry: -0.15, face: 'happy', shL: [8, 8], elL: 15, shR: [100, 30], elR: 60, handR: 'open' }],
  ...[0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.4].map((d, i) => [t0 + d, { elR: i % 2 ? 60 : 30 }] as Key3)]) });
const shotK: TTShot = {
  id: 'mate', t0: S(14) - 0.05, t1: S(15) - 0.05,
  cam: [[0, cam([1.3, 1.4, 4.0], [1.35, 1.25, 0.0], 46)], [S(15) - S(14), cam([1.3, 1.4, 3.7], [1.35, 1.25, 0.0], 46), 'lin']],
  set: (c) => <group><Home t={c.t} wall="#E8C9A8" floor="#7E5E44" snow heat={1} thermo="28°C" meterOn={false} thermoPos={[1.8, 1.55, -0.97]} radX={2.1} /><group position={[0.95, 0, 0.7]}><Sweat t={c.t} /></group></group>,
  cast: [mateHot(S(14) - 0.05)],
  overlay: (c) => <><ShareSheet t={c.t} at={T_MATE - 0.35} pick={T_MATE} /><FollowPop t={c.t} at={T_FOLLOW} /></>,
};
// L (15): "He calls it cosy" (Mate happy, bubble) / "His bank calls it a crime!" (bank alert on his phone, red siren light)
const shotL: TTShot = {
  id: 'cosy', t0: S(15) - 0.05, t1: S(16) - 0.05,
  cam: [[0, cam([0.1, 1.4, 3.3], [-0.1, 1.2, 0.7], 42)], [S(16) - S(15), cam([0.1, 1.4, 3.1], [-0.1, 1.2, 0.7], 42), 'lin']],
  set: (c) => <group><Home t={c.t} wall="#E8C9A8" floor="#7E5E44" snow heat={1} thermo="28°C" meterOn={false} thermoPos={[0.6, 1.6, -0.97]} radX={-1.0} />
    {c.t > T_BANK ? <pointLight position={[0.6, 2.0, 1.6]} intensity={Math.sin(c.t * 18) > 0 ? 14 : 0} distance={6} color="#FF2030" /> : null}</group>,
  cast: [{ who: 'mate', look: MATE_HOT, seed: 2.2, mute: true, keys: rel(S(15) - 0.05, [[S(15) - 0.05, { x: -0.1, z: 0.7, face: 'happy', shL: [30, -6], elL: 100, twL: 70, shR: [30, -6], elR: 100, twR: 70, headTilt: 10, handL: 'fist', handR: 'fist' }],
    [T_BANK, { face: 'shock', shR: [70, 10], elR: 70, shL: [8, 8], elL: 15, headNod: -10, headTilt: 0 }, 'out']]), heldR: (ts) => ts > T_BANK - (S(15) - 0.05) ? <Phone /> : null }],
  overlay: (c) => <>{c.t > T_COSY - 0.1 && c.t < T_BANK - 0.05 ? <Bubble t={c.t} at={T_COSY - 0.1} txt="So cosy!" /> : null}{c.t > T_BANK - 0.05 ? <BankAlert t={c.t} at={T_BANK - 0.05} /> : null}</>,
};
const Bubble: React.FC<{ t: number; at: number; txt: string }> = ({ t, at, txt }) => { const k = prog(t, at, at + 0.2, 'back');
  return <div style={{ position: 'absolute', left: 520, top: 330, transform: `scale(${k})`, transformOrigin: '10% 100%', background: '#fff', border: '6px solid #111', borderRadius: 40, padding: '22px 34px', fontFamily: 'Inter', fontWeight: 900, fontSize: 70, color: '#111' }}>{txt}</div>; };
const BankAlert: React.FC<{ t: number; at: number }> = ({ t, at }) => { const k = prog(t, at, at + 0.25, 'out');
  return <div style={{ position: 'absolute', left: 60, right: 60, top: 260, transform: `translateY(${(1 - k) * -400}px)`, background: '#FFFFFF', borderRadius: 34, padding: '26px 34px', fontFamily: 'Inter', boxShadow: '0 14px 40px rgba(0,0,0,.5)', borderLeft: '18px solid #C8102E' }}>
    <div style={{ fontSize: 34, fontWeight: 800, color: '#666' }}>YOUR BANK · now</div>
    <div style={{ fontSize: 64, fontWeight: 900, color: '#111', marginTop: 6 }}><span style={{ fontFamily: 'Noto Color Emoji' }}>🚨</span> Heating bill: this is a crime.</div></div>; };

// M (16): next: the train ticket that grew faster than wages: a toy train passes, the ticket outgrows the payslip
const ticketTex = () => textTexture('ticket', { w: 256, h: 512, bg: '#F2B630', lines: [{ text: 'TRAIN', x: 128, y: 110, size: 60, color: '#111', weight: 900 }, { text: 'TICKET', x: 128, y: 180, size: 50, color: '#111', weight: 900 }, { text: '▲', x: 128, y: 330, size: 140, color: RED, weight: 900 }], border: '#111' });
const wageTex = () => textTexture('wages', { w: 256, h: 512, bg: '#F6F1E4', lines: [{ text: 'YOUR', x: 128, y: 110, size: 54, color: NAVY, weight: 900 }, { text: 'WAGES', x: 128, y: 180, size: 54, color: NAVY, weight: 900 }, { text: '£', x: 128, y: 330, size: 140, color: GREEN, weight: 900 }], border: '#111' });
const Train: React.FC = () => <group>
  <Bx p={[0, 0.12, 0]} s={[0.5, 0.18, 0.2]} c="#2E6BB0" /><Bx p={[0.18, 0.25, 0]} s={[0.14, 0.12, 0.18]} c="#1E4A80" />
  {[-0.17, 0, 0.17].map((x) => <mesh key={x} position={[x, 0.03, 0.1]} rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.04, 0.04, 0.02, 14]} /><M c="#222" /></mesh>)}
  <Bx p={[-0.55, 0.1, 0]} s={[0.5, 0.16, 0.2]} c="#E8263A" /></group>;
const shotM: TTShot = {
  id: 'next', t0: S(16) - 0.05, t1: S(17) - 0.05,
  cam: [[0, cam([0.1, 1.35, 3.0], [0.1, 1.0, 0.3], 42)], [S(17) - S(16), cam([0.1, 1.35, 2.8], [0.1, 1.0, 0.3], 42), 'lin']],
  set: (c) => { const g = prog(c.t, T_WAGES - 0.4, T_WAGES + 0.5, 'out');
    return <group><Home t={c.t} cal={<Calendar top="NEXT" big="EP" red={false} />} flame={0.5} />
      <group position={[lerp(1.6, -1.6, prog(c.t, T_TRAIN - 0.5, T_TRAIN + 1.8, 'lin')), 0.95, -0.6]}><Train /></group>
      <group position={[0.45, 0, 0.3]} scale={[0.6, 0.6 + 1.4 * g, 0.6]}><mesh position={[0, 0.5, 0]}><boxGeometry args={[0.5, 1, 0.03]} /><meshStandardMaterial map={ticketTex()} /></mesh></group>
      <group position={[-0.25, 0, 0.3]} scale={[0.6, 0.6 + 0.35 * g, 0.6]}><mesh position={[0, 0.5, 0]}><boxGeometry args={[0.5, 1, 0.03]} /><meshStandardMaterial map={wageTex()} /></mesh></group>
    </group>; },
  cast: [],
};
// N (17): the loop: the calendar flips to January 1st and the bar starts to rise again
const shotN: TTShot = {
  id: 'loop', t0: S(17) - 0.05, t1: TOTAL + 1,
  cam: [[0, cam([0.45, 1.45, 5.2], [0.45, 1.15, 0.4], 46)], [3, cam([0.45, 1.45, 5.0], [0.45, 1.15, 0.4], 46), 'lin']],
  set: (c) => <group><Home t={c.t} snow calPos={[0.98, 1.95, -0.97]} cal={<Calendar top="JANUARY" big="1" flipAt={c.t - c.ts + 0.2} t={c.t} prev={['DECEMBER', '31']} />} flame={0.5} />
    <Bar x={BARS.j27.x} h={BARS.j27.v * K * 0.5 * prog(c.ts, 0.4, 2.0, 'in')} c={BARS.j27.c} /></group>,
  cast: [actor('lead', [[0, { x: -0.15, z: 1.0, ry: 0.35, face: 'worried', ...COLD }]])],
};

export const ep24 = makeEpisodeTT({ id: 'ep24', shots: [shotA, shotB, shotC, shotD, shotE, shotF, shotG, shotG2, shotH, shotI, shotJ, shotK, shotL, shotM, shotN], words: W, total: TOTAL, past: PAST, rewinds: [A22] });
export const EP24_TIMES = { T19, T22, A19, A22, B_NOW, TOTAL };

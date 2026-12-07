// EP27 Lights or Servers (What the World Wants, Part 3: electricity for AI data centres). The sets (v3: built for the
// story, retired after it). Metres, floor y = 0, the camera mostly looks down -z.
// Scene 1, a terraced street: a row of brick house fronts along x (facades at z = ROW.z, facing +z), front gardens
// with a hedge, the pavement and road towards the camera. Alfie's house is the middle one (door at x = 0): reindeer
// on the gutter, light strings, a giant inflatable Santa, twenty leads into one porch socket, a spinning meter.
// The same street in the what-if grade at teatime: every door has a HOMES / DATA lever clamped on DATA, a lamppost
// sign HOMES OFF 4-7, and at the far end of the street (+x) a giant windowless data centre that hums and glows.
// Scene 3, the data centre's gate hall: rows of blinking racks and a departures-style board with the two sourced numbers.
// Scene 4, a substation in the rain: transformers behind a fence, the queue of server racks on trolleys, and the giant
// HOMES / DATA lever. No company, operator, tech brand or logo anywhere.
import React from 'react';
import { Look } from '../../cast/Person';
import { textTexture } from '../../kit/text';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC } from '../ep21/sets';

type V3 = [number, number, number];
const PI = Math.PI;
export { Booth, Clipboard } from '../ep21/sets';

// ---------- the silent guest ----------
/** The Queue Marshal: very tall and lanky, hi-vis, clipboard. */
export const MARSHAL: Look = {
  name: 'Marshal', skin: '#D9A88A', skinShade: '#C49276', hair: '#7A4A2A', hairStyle: 'crop', eyes: '#3A4A3A',
  jacket: '#E4F03A', jacketTrim: '#C9CCD0', top: '#2A2D33', legs: '#24262C', shoes: '#1A1A1C', sole: '#0E0E10',
  height: 2.02, build: 0.72, collar: 'hoodie', limbs: 0.72, legLen: 1.18, armLen: 1.15, head: 0.95,
};

// ---------- layout ----------
export const ROW = { z: -1.7 };                 // house facades
export const DOOR = { x: 0, w: 0.9, h: 2.05 };
/** The opener: when each group of lights pops on (s). 0 gutter, 1 front string, 2 windows, 3 door, 4 roof, 5 hedge. */
export const LIGHT_ON = [-1, 0.45, 1.0, 1.55, 2.15, 3.95];
export const SOCKET: V3 = [0.75, 0.95, ROW.z + 0.03]; // the porch socket with the leads
export const METER: V3 = [1.05, 1.15, ROW.z + 0.05];  // the old spinning-disc meter in its box
export const LADDER = { x: -0.75, foot: -0.75, top: 2.55 }; // foot at z = foot, leaning on the wall
export const HEDGE = { x: -1.55, z: -0.45, w: 1.6, d: 0.55, h: 0.75 };
export const SANTA: V3 = [1.05, 0, -0.35];
export const DC = { x: 12.5, z: 0.5, w: 6, h: 6, d: 12 }; // across the end of the road // the data centre at the end of the street

// ---------- textures ----------
const brick = () => canvasTex('ep27-brick', 256, 256, (g) => {
  g.fillStyle = '#C9C2B8'; g.fillRect(0, 0, 256, 256);
  for (let j = 0; j < 16; j++) for (let i = 0; i < 8; i++) {
    const v = ((i * 37 + j * 11) % 23) - 11;
    g.fillStyle = `rgb(${154 + v},${78 + v / 2},${56 + v / 3})`;
    g.fillRect(i * 32 + (j % 2) * 16 + 1, j * 16 + 1, 30, 14);
  }
}, [3, 3]);
const tarmac = () => canvasTex('ep27-tarmac', 128, 128, (g) => {
  g.fillStyle = '#4A4C52'; g.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 500; i++) { g.fillStyle = i % 2 ? 'rgba(0,0,0,.12)' : 'rgba(255,255,255,.07)'; g.fillRect((i * 37) % 128, (i * 61) % 128, 2, 2); }
}, [10, 4]);
const slabs = () => canvasTex('ep27-slabs', 128, 128, (g) => {
  g.fillStyle = '#B9B4AA'; g.fillRect(0, 0, 128, 128);
  g.strokeStyle = '#8E8A82'; g.lineWidth = 3;
  for (let i = 0; i <= 2; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 128); g.moveTo(0, i * 64); g.lineTo(128, i * 64); g.stroke(); }
}, [12, 2]);
const leafTex = () => canvasTex('ep27-hedge', 128, 128, (g) => {
  g.fillStyle = '#2F5A2A'; g.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 400; i++) { g.fillStyle = ['#3E7334', '#24461F', '#4F8A3E'][i % 3]; g.beginPath(); g.arc((i * 37) % 128, (i * 53) % 128, 3 + (i % 3), 0, 2 * PI); g.fill(); }
}, [2, 1]);
const rackTex = (on: number) => canvasTex('ep27-rack' + on, 128, 256, (g) => {
  g.fillStyle = '#16181D'; g.fillRect(0, 0, 128, 256);
  for (let j = 0; j < 16; j++) {
    g.fillStyle = '#23262D'; g.fillRect(6, j * 16 + 2, 116, 12);
    for (let i = 0; i < 4; i++) {
      const lit = ((i * 7 + j * 13 + on * 5) % 5) < 2;
      g.fillStyle = lit ? ['#5BFF9A', '#5BC8FF', '#FFD24A'][(i + j) % 3] : '#2E3A33';
      g.fillRect(90 + i * 7, j * 16 + 6, 4, 4);
    }
  }
}, [1, 1]);
const leverPlate = () => textTexture('ep27-lever', {
  w: 256, h: 320, bg: '#1A1C22', border: '#F2C230',
  lines: [
    { text: 'HOMES', x: 128, y: 60, size: 54, color: '#FFFFFF', weight: 900 },
    { text: 'DATA', x: 128, y: 266, size: 58, color: '#5BC8FF', weight: 900 },
  ],
});
const peakSign = () => textTexture('ep27-peak', {
  w: 512, h: 256, bg: '#C8102E', border: '#FFFFFF',
  lines: [
    { text: 'HOMES OFF', x: 256, y: 88, size: 92, color: '#FFFFFF', weight: 900 },
    { text: '4 - 7', x: 256, y: 190, size: 92, color: '#FFFFFF', weight: 900 },
  ],
});
export const boardRow = (top: string, val: string, colour: string) => textTexture('ep27-board-' + val, {
  w: 1024, h: 300, bg: '#0B0D10',
  lines: [
    { text: top, x: 40, y: 80, size: 70, color: '#E9E2D3', weight: 800, align: 'left', font: 'JetBrains Mono' },
    { text: val, x: 984, y: 210, size: 150, color: colour, weight: 900, align: 'right', font: 'JetBrains Mono' },
  ],
});
const dataTag = () => textTexture('ep27-datatag', { w: 256, h: 96, bg: '#0B0D10', border: '#5BC8FF', lines: [{ text: 'DATA', x: 128, y: 50, size: 64, color: '#5BC8FF', weight: 900 }] });
const billTex = () => textTexture('ep27-bill', {
  w: 400, h: 560, bg: '#F6F3EA',
  draw: (g) => { g.fillStyle = '#1F2F4F'; g.fillRect(0, 0, 400, 70); g.fillStyle = '#D8D2C2'; for (let i = 0; i < 6; i++) g.fillRect(30, 130 + i * 40, 220 - (i % 3) * 40, 14); g.fillStyle = '#FFD400'; g.fillRect(16, 390, 368, 90); },
  lines: [
    { text: 'ELECTRICITY BILL', x: 200, y: 38, size: 36, color: '#FFFFFF', weight: 900 },
    { text: 'NETWORK', x: 200, y: 418, size: 52, color: '#111111', weight: 900 },
    { text: 'COSTS', x: 200, y: 462, size: 52, color: '#111111', weight: 900 },
  ],
});
export const pinScreen = (lit: number) => textTexture('ep27-pin' + lit, {
  w: 512, h: 512, bg: lit ? '#071226' : '#0B0D10',
  draw: lit ? (g) => {
    // the pin: a round Union Jack
    g.save(); g.beginPath(); g.arc(256, 210, 150, 0, 2 * PI); g.clip();
    g.fillStyle = '#012169'; g.fillRect(0, 0, 512, 512);
    g.strokeStyle = '#FFFFFF'; g.lineWidth = 50; g.beginPath(); g.moveTo(106, 60); g.lineTo(406, 360); g.moveTo(406, 60); g.lineTo(106, 360); g.stroke();
    g.strokeStyle = '#C8102E'; g.lineWidth = 18; g.stroke();
    g.fillStyle = '#FFFFFF'; g.fillRect(106, 175, 300, 70); g.fillRect(221, 60, 70, 300);
    g.fillStyle = '#C8102E'; g.fillRect(106, 190, 300, 40); g.fillRect(236, 60, 40, 300);
    g.restore();
    g.strokeStyle = '#F2C230'; g.lineWidth = 10; g.beginPath(); g.arc(256, 210, 150, 0, 2 * PI); g.stroke();
  } : undefined,
  lines: lit ? [{ text: 'PIN 2 OF 2', x: 256, y: 440, size: 84, color: '#FF4040', weight: 900, font: 'JetBrains Mono' }] : [],
});

// ---------- props ----------
/** An aluminium ladder, its feet at the origin, leaning back towards -z to the height `top`. */
export const Ladder: React.FC<{ top: number; lean?: number }> = ({ top, lean = 0.32 }) => {
  const L = top / Math.cos(lean);
  return (
    <group rotation={[-lean, 0, 0]}>
      {[-0.22, 0.22].map((x) => <Bx key={x} p={[x, L / 2, 0]} s={[0.04, L, 0.05]} c="#C9CDD2" r={0.35} />)}
      {Array.from({ length: Math.floor(L / 0.3) }).map((_, i) => <Bx key={i} p={[0, 0.25 + i * 0.3, 0]} s={[0.44, 0.03, 0.04]} c="#B5BABF" r={0.35} />)}
    </group>
  );
};
/** A string of Christmas bulbs from a to b, sagging; on 0..1 dims them; t twinkles. */
/** How bright bulb i is under a flash pattern: 0 twinkle, 1 chase, 2 alternate, 3 all flash together. */
export const bulbPat = (mode: number, t: number, i: number) =>
  mode === 1 ? 0.2 + 0.8 * Math.pow(Math.max(0, Math.cos(i * 0.9 - t * 11)), 6)
  : mode === 2 ? ((i + Math.floor(t * 5)) % 2 ? 1 : 0.12)
  : mode === 3 ? (Math.floor(t * 7) % 2 ? 1 : 0.1)
  : 0.7 + 0.3 * Math.sin(t * 6 + i * 1.7);
export const LightString: React.FC<{ a: V3; b: V3; n?: number; on?: number; t?: number; sag?: number; pop?: number; mode?: number; r?: number }> = ({ a, b, n = 14, on = 1, t = 0, sag = 0.12, pop = 1, mode = 0, r = 0.055 }) => (
  <group>
    {Array.from({ length: n }).map((_, i) => {
      const u = n > 1 ? i / (n - 1) : 0;
      const c = ['#FFE08A', '#FF5B5B', '#8FE3FF', '#B7FF8A'][i % 4];
      const k = pop * (n + 1) - i;                       // >0 once this bulb has come on
      const lit = k <= 0 ? 0 : k < 1.6 ? 1.9 - 0.55 * k : 1; // a flare as it comes on
      const e = on * lit * bulbPat(mode, t, i);
      return (
        <group key={i} position={[a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag * Math.sin(PI * u), a[2] + (b[2] - a[2]) * u]}>
          <mesh><sphereGeometry args={[r, 10, 8]} /><meshStandardMaterial color={e > 0.05 ? c : '#3A3A3A'} emissive={c} emissiveIntensity={2.6 * e} toneMapped={false} /></mesh>
          {e > 0.05 ? <mesh><sphereGeometry args={[r * 2.6, 10, 8]} /><meshBasicMaterial color={c} transparent opacity={Math.min(0.45, 0.22 * e)} blending={2} depthWrite={false} toneMapped={false} /></mesh> : null}
        </group>
      );
    })}
  </group>
);
/** A light-up star for the roof ridge. */
const RoofStar: React.FC<{ on: number }> = ({ on }) => (
  <group>
    {[0, PI / 2, PI / 4, -PI / 4].map((rz, i) => (
      <mesh key={i} rotation={[0, 0, rz]}><boxGeometry args={[i < 2 ? 0.62 : 0.4, 0.09, 0.05]} /><meshStandardMaterial color="#FFF3D0" emissive="#FFD84A" emissiveIntensity={3 * on} toneMapped={false} /></mesh>
    ))}
  </group>
);
/** The giant inflatable Santa: deflate 0..1 squashes him into a puddle (he topples forwards onto whoever is there). */
export const Santa: React.FC<{ deflate?: number }> = ({ deflate = 0 }) => {
  const sy = 1 - 0.85 * deflate, tip = 0.9 * deflate;
  return (
    <group rotation={[0, 0, tip]} scale={[1 + 0.25 * deflate, sy, 1 + 0.25 * deflate]}>
      <mesh position={[0, 0.65, 0]}><sphereGeometry args={[0.55, 20, 16]} /><M c="#D2232A" r={0.45} /></mesh>
      <mesh position={[0, 0.65, 0.05]} scale={[1, 0.15, 1]}><sphereGeometry args={[0.56, 20, 8]} /><M c="#1A1A1A" r={0.5} /></mesh>
      <mesh position={[0, 1.38, 0]}><sphereGeometry args={[0.34, 20, 16]} /><M c="#F2C9A8" r={0.6} /></mesh>
      <mesh position={[0, 1.25, 0.16]} scale={[1, 0.9, 0.7]}><sphereGeometry args={[0.3, 16, 12]} /><M c="#F4F1EA" r={0.9} /></mesh>
      <mesh position={[0, 1.72, 0]}><coneGeometry args={[0.3, 0.5, 20]} /><M c="#D2232A" r={0.45} /></mesh>
      <mesh position={[0, 1.98, 0]}><sphereGeometry args={[0.08, 12, 10]} /><M c="#F4F1EA" /></mesh>
      {[-1, 1].map((k) => <mesh key={k} position={[k * 0.12, 1.45, 0.29]}><sphereGeometry args={[0.035, 10, 8]} /><M c="#111" /></mesh>)}
    </group>
  );
};
/** A reindeer cut-out of lights for the roof. */
const Reindeer: React.FC<{ on: number }> = ({ on }) => (
  <group>
    {[[0, 0.35, 0.5, 0.25], [0.3, 0.6, 0.18, 0.16], [-0.15, 0.12, 0.05, 0.3], [0.15, 0.12, 0.05, 0.3]].map(([x, y, w, h], i) => (
      <mesh key={i} position={[x, y, 0]}><boxGeometry args={[w, h, 0.04]} /><meshStandardMaterial color="#FFF3D0" emissive="#FFE7A0" emissiveIntensity={1.6 * on} toneMapped={false} /></mesh>
    ))}
  </group>
);
/** The old electricity meter: a box with a window onto a spinning disc. spin = turns so far. */
export const SpinMeter: React.FC<{ spin: number; s?: number }> = ({ spin, s = 1 }) => (
  <group scale={s}>
    <Bx p={[0, 0, 0]} s={[0.3, 0.38, 0.12]} c="#2A2D33" />
    <mesh position={[0, 0.02, 0.061]}><planeGeometry args={[0.22, 0.24]} /><M c="#E9E6DF" r={0.4} /></mesh>
    <mesh position={[0, -0.03, 0.065]} rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.085, 0.085, 0.004, 32]} /><M c="#C9CDD2" m={0.7} r={0.25} /></mesh>
    {/* the red mark on the disc rim swings round as it turns */}
    <mesh position={[0.08 * Math.sin(2 * PI * spin), -0.03 - 0.01 * Math.cos(2 * PI * spin), 0.07]}><boxGeometry args={[0.024, 0.008, 0.006]} /><M c="#E8263A" e="#E8263A" ei={0.6} /></mesh>
    {[0, 1, 2, 3, 4].map((i) => <mesh key={i} position={[-0.08 + i * 0.04, 0.09, 0.066]}><planeGeometry args={[0.03, 0.045]} /><M c="#111" /></mesh>)}
  </group>
);
/** A plug on the end of a lead (the lead trails down -y). */
export const Plug: React.FC = () => (
  <group>
    <Bx p={[0, 0, 0]} s={[0.05, 0.06, 0.03]} c="#F4F1EA" r={0.4} />
    {[-0.012, 0.012].map((x) => <Bx key={x} p={[x, 0.04, 0]} s={[0.006, 0.02, 0.003]} c="#C9A64E" r={0.3} />)}
    <mesh position={[0, -0.2, 0]}><cylinderGeometry args={[0.006, 0.006, 0.36, 6]} /><M c="#F4F1EA" /></mesh>
  </group>
);
/** A kettle, spout towards +x. */
export const Kettle: React.FC<{ s?: number }> = ({ s = 1 }) => (
  <group scale={s}>
    <mesh position={[0, 0.11, 0]}><cylinderGeometry args={[0.07, 0.09, 0.2, 20]} /><M c="#DADDE0" m={0.6} r={0.25} /></mesh>
    <mesh position={[0, 0.23, 0]}><cylinderGeometry args={[0.04, 0.07, 0.04, 20]} /><M c="#2A2D33" /></mesh>
    <mesh position={[0.1, 0.15, 0]} rotation={[0, 0, -0.9]}><cylinderGeometry args={[0.012, 0.02, 0.1, 8]} /><M c="#DADDE0" m={0.6} r={0.25} /></mesh>
    <mesh position={[-0.08, 0.15, 0]} rotation={[PI / 2, 0, 0]}><torusGeometry args={[0.06, 0.012, 8, 16, PI]} /><M c="#2A2D33" /></mesh>
  </group>
);
/** Nan's bill, held up: the NETWORK COSTS line glows. */
export const Bill: React.FC<{ glow?: number; s?: number }> = ({ glow = 0, s = 1 }) => {
  const tex = billTex();
  return (
    <group scale={s}>
      {[0, PI].map((ry) => (
        <mesh key={ry} rotation={[0, ry, 0]} position={[0, 0, ry ? -0.001 : 0.001]}><planeGeometry args={[0.2, 0.28]} /><meshStandardMaterial map={tex ?? undefined} emissive="#FFE680" emissiveMap={tex ?? undefined} emissiveIntensity={0.25 + 0.9 * glow} /></mesh>
      ))}
    </group>
  );
};
/** A phone held flat in the hand: lit or dead. */
export const HandPhone: React.FC<{ lit: number }> = ({ lit }) => (
  <group rotation={[0.3, 0, 0]}>
    <Bx p={[0, 0, 0]} s={[0.075, 0.15, 0.01]} c="#1A1A1A" />
    <mesh position={[0, 0, 0.006]}><planeGeometry args={[0.066, 0.135]} /><meshStandardMaterial color={lit ? '#3A7BD5' : '#050505'} emissive="#3A7BD5" emissiveIntensity={1.4 * lit} toneMapped={false} /></mesh>
  </group>
);
/** A mug of tea. */
export const Cuppa: React.FC = () => (
  <group>
    <mesh position={[0, 0.045, 0]}><cylinderGeometry args={[0.04, 0.036, 0.09, 16]} /><M c="#2F5D9A" r={0.4} /></mesh>
    <mesh position={[0, 0.087, 0]} rotation={[-PI / 2, 0, 0]}><circleGeometry args={[0.036, 16]} /><M c="#8A5A34" r={0.2} /></mesh>
  </group>
);
/** Smoke puffs rising from p (u = time). */
export const Smoke: React.FC<{ p: V3; t: number; n?: number; s?: number }> = ({ p, t, n = 5, s = 1 }) => (
  <group position={p}>
    {Array.from({ length: n }).map((_, i) => {
      const u = ((t * 0.6 + i / n) % 1);
      return <mesh key={i} position={[0.05 * Math.sin(i * 2.1 + t), u * 0.6 * s, 0.03 * Math.cos(i)]} scale={(0.4 + u) * s}><sphereGeometry args={[0.06, 10, 8]} /><meshStandardMaterial color="#8C8C8C" transparent opacity={0.55 * (1 - u)} depthWrite={false} /></mesh>;
    })}
  </group>
);
/** A server rack on a trolley, with a DATA tag. */
export const RackTrolley: React.FC<{ t?: number }> = ({ t = 0 }) => {
  const rt = rackTex(Math.floor(t * 4) % 3), tag = dataTag();
  return (
    <group>
      <Bx p={[0, 0.08, 0]} s={[0.7, 0.05, 0.9]} c="#3A3D44" />
      {[[-0.3, -0.38], [0.3, -0.38], [-0.3, 0.38], [0.3, 0.38]].map(([x, z], i) => <mesh key={i} position={[x, 0.04, z]} rotation={[0, 0, PI / 2]}><cylinderGeometry args={[0.04, 0.04, 0.04, 12]} /><M c="#111" /></mesh>)}
      <Bx p={[0, 1.05, 0]} s={[0.6, 1.9, 0.8]} c="#1A1C22" />
      <mesh position={[0, 1.05, 0.401]}><planeGeometry args={[0.56, 1.86]} /><meshStandardMaterial map={rt ?? undefined} emissive="#ffffff" emissiveMap={rt ?? undefined} emissiveIntensity={0.9} /></mesh>
      <mesh position={[0, 2.15, 0.2]} rotation={[0, 0, 0]}><planeGeometry args={[0.42, 0.16]} /><meshBasicMaterial map={tag ?? undefined} toneMapped={false} side={2} /></mesh>
    </group>
  );
};
/** The giant two-way lever: pull 0 = DATA (handle down), 1 = HOMES (handle up). */
export const BigLever: React.FC<{ pull: number; s?: number }> = ({ pull, s = 1 }) => {
  const plate = leverPlate();
  return (
    <group scale={s}>
      <Bx p={[0, 0, -0.05]} s={[0.7, 0.9, 0.08]} c="#2A2D33" />
      <mesh position={[0, 0, -0.005]}><planeGeometry args={[0.64, 0.82]} /><meshBasicMaterial map={plate ?? undefined} toneMapped={false} /></mesh>
      <group rotation={[0, 0, 0]} position={[0, 0, 0.05]}>
        <group rotation={[(-0.9 + 1.8 * pull) * -1 + PI, 0, 0]}>
          <mesh position={[0, 0.3, 0]}><cylinderGeometry args={[0.025, 0.025, 0.6, 10]} /><M c="#C9CDD2" m={0.7} r={0.3} /></mesh>
          <mesh position={[0, 0.62, 0]}><sphereGeometry args={[0.07, 14, 12]} /><M c="#E8263A" r={0.4} /></mesh>
        </group>
        <mesh rotation={[0, 0, PI / 2]}><cylinderGeometry args={[0.06, 0.06, 0.16, 16]} /><M c="#55595F" m={0.6} /></mesh>
      </group>
    </group>
  );
};
/** A door lever plate (small) for the what-if street. */
const DoorLever: React.FC = () => {
  const plate = leverPlate();
  return (
    <group>
      <mesh><planeGeometry args={[0.2, 0.25]} /><meshBasicMaterial map={plate ?? undefined} toneMapped={false} /></mesh>
      <mesh position={[0, -0.06, 0.04]} rotation={[0.9, 0, 0]}><cylinderGeometry args={[0.01, 0.01, 0.12, 8]} /><M c="#C9CDD2" m={0.7} /></mesh>
    </group>
  );
};

// ---------- the data centre building (seen from the street) ----------
export const DataCentre: React.FC<{ glow?: number; screens?: number; t?: number }> = ({ glow = 1, screens = 0, t = 0 }) => {
  const ps = pinScreen(screens > 0.5 ? 1 : 0);
  return (
    <group position={[DC.x, 0, DC.z]}>
      <Bx p={[0, DC.h / 2, 0]} s={[DC.w, DC.h, DC.d]} c="#9EA4AB" r={0.6} />
      {/* ribbed cladding and the glowing vents */}
      {Array.from({ length: 9 }).map((_, i) => <Bx key={i} p={[-DC.w / 2 - 0.02, DC.h / 2, -DC.d / 2 + 0.5 + i * 1.0]} s={[0.04, DC.h, 0.12]} c="#8A9097" />)}
      {Array.from({ length: 4 }).map((_, i) => (
        <mesh key={i} position={[-DC.w / 2 - 0.05, 1.2 + i * 1.2, 0]} rotation={[0, -PI / 2, 0]}>
          <planeGeometry args={[DC.d - 1, 0.18]} /><meshStandardMaterial color="#9FE8FF" emissive="#5BC8FF" emissiveIntensity={1.6 * glow * (0.85 + 0.15 * Math.sin(t * 3 + i))} toneMapped={false} />
        </mesh>
      ))}
      {/* the row of screens behind the window strip, facing up the street (-x) */}
      {[-3.1, -1.05, 1.05, 3.1].map((z, i) => (
        <group key={i} position={[-DC.w / 2 - 0.06, 3.4, z]} rotation={[0, -PI / 2, 0]}>
          <Bx p={[0, 0, -0.03]} s={[2.0, 2.0, 0.04]} c="#0B0D10" />
          <mesh><planeGeometry args={[1.9, 1.9]} /><meshBasicMaterial map={ps ?? undefined} toneMapped={false} /></mesh>
        </group>
      ))}
      {/* rooftop chillers and steam */}
      {[-2, 0, 2].map((z) => <Bx key={z} p={[0, DC.h + 0.4, z]} s={[2.0, 0.8, 1.4]} c="#7C8289" />)}
      <pointLight position={[-DC.w / 2 - 1.5, 3, 0]} intensity={4 * glow + 6 * screens} distance={10} color={screens > 0.5 ? '#FF4A5A' : '#5BC8FF'} />
    </group>
  );
};

// ---------- Scene 1 / 2 / twist: the terraced street ----------
export const Street: React.FC<{
  sw?: number; dusk?: number; t?: number; lights?: number; spin?: number; santa?: number; fuse?: number; ladder?: boolean;
  levers?: boolean; dcGlow?: number; screens?: number; strobe?: number; seq?: number; mode?: number; night?: number; children?: React.ReactNode;
}> = ({ sw = 0, dusk = 0, t = 0, lights = 1, spin = 0, santa = 0, fuse = 0, ladder = true, levers = false, dcGlow = 0.4, screens = 0, strobe = 1, seq, mode = 0, night = 0, children }) => {
  // the opener: each group of lights pops on in turn (seq = seconds since the episode started); otherwise all on
  const P = (k: number) => (seq === undefined ? 1 : Math.max(0, Math.min(1, (seq - LIGHT_ON[k]) / 0.4)));
  const L = lights * strobe;
  const br = brick(), tm = tarmac(), sl = slabs(), lf = leafTex(), ps = peakSign();
  const sky = mixC(mixC(mixC('#BFDDF5', '#E8A27A', dusk), '#1C2650', night), '#4E4890', sw);
  const dim = 1 - 0.68 * night;
  const winLit = levers ? 0 : 0.15;
  return (
    <group>
      <Bg color={sky} fog={[sky, 14, 40]} />
      <ambientLight intensity={(0.5 - 0.15 * dusk) * dim} color={mixC('#FFF1DE', '#B8B0FF', sw)} />
      <hemisphereLight args={[mixC('#DCEBFF', '#9FB7FF', sw), mixC('#7A6A56', '#4A3F7A', sw), 0.75 * dim]} />
      <directionalLight position={[4, 6, 5]} intensity={(1.5 - 0.7 * dusk) * dim} color={mixC(mixC('#FFF2DC', '#FFB070', dusk), '#C6CCFF', sw)} />
      <directionalLight position={[-3, 3, -4]} intensity={0.5 * dim} color={mixC('#FFFFFF', '#8FF0E0', sw)} />
      {/* road, kerb, pavement, front gardens */}
      <mesh rotation={[-PI / 2, 0, 0]} position={[4, 0, 2.6]}><planeGeometry args={[40, 3.2]} /><M c="#ffffff" map={tm} r={0.9} /></mesh>
      <Bx p={[4, 0.06, 0.95]} s={[40, 0.12, 0.12]} c="#9A968E" />
      <mesh rotation={[-PI / 2, 0, 0]} position={[4, 0.005, 0.4]}><planeGeometry args={[40, 1.1]} /><M c="#ffffff" map={sl} r={0.85} /></mesh>
      <mesh rotation={[-PI / 2, 0, 0]} position={[4, 0.003, -0.8]}><planeGeometry args={[40, 1.8]} /><M c="#6E8F4E" r={0.95} /></mesh>
      {/* the path to Alfie's door */}
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0.008, -0.8]}><planeGeometry args={[0.9, 1.8]} /><M c="#ffffff" map={sl} r={0.85} /></mesh>
      {/* the terrace: a long brick wall with a door and two windows per house, roofs above */}
      {[-6.6, -3.3, 0, 3.3, 6.6].map((hx, i) => (
        <group key={i} position={[hx, 0, ROW.z]}>
          <mesh position={[0, 2.4, 0]}><planeGeometry args={[3.3, 4.8]} /><M c="#ffffff" map={br} r={0.9} /></mesh>
          <Bx p={[0, 5.0, -0.6]} s={[3.32, 0.12, 1.4]} rot={[0.5, 0, 0]} c="#4A4E57" />
          <Bx p={[0, 4.85, 0.08]} s={[3.3, 0.1, 0.14]} c="#2A2D33" />
          {/* door */}
          <Bx p={[0, DOOR.h / 2, 0.03]} s={[DOOR.w, DOOR.h, 0.06]} c={['#1F3A5F', '#7A1E2E', '#2E7D4F', '#2F2F35', '#9A3F8E'][i]} />
          <Bx p={[0.3, 1.05, 0.07]} s={[0.04, 0.04, 0.04]} c="#C9A64E" />
          {/* windows */}
          {[[1.05, 1.35], [-0.95, 3.5], [0.95, 3.5]].map(([wx, wy], k) => (
            <group key={k} position={[wx, wy, 0.04]}>
              <Bx p={[0, 0, 0]} s={[0.95, 1.05, 0.06]} c="#F2EEE6" />
              <mesh position={[0, 0, 0.035]}><planeGeometry args={[0.83, 0.93]} /><meshStandardMaterial color={mixC(mixC('#41536A', '#1A2238', night), '#2A2550', sw)} emissive="#FFB860" emissiveIntensity={(winLit + 0.25 * dusk * (levers ? 0 : 1)) * (1 - 0.5 * night)} roughness={0.2} /></mesh>
            </group>
          ))}
          {/* the what-if: a HOMES / DATA lever by every door, clamped on DATA */}
          {levers ? <group position={[-0.68, 1.3, 0.08]}><DoorLever /></group> : null}
          {/* front garden wall */}
          {i !== 2 ? <Bx p={[0, 0.3, 1.6]} s={[3.2, 0.6, 0.2]} c="#8E5A44" /> : null}
        </group>
      ))}
      {/* Alfie's house: the hedge, the socket, the meter, the lights, the reindeer, the Santa, the ladder */}
      <mesh position={[HEDGE.x, HEDGE.h / 2, HEDGE.z]}><boxGeometry args={[HEDGE.w, HEDGE.h, HEDGE.d]} /><M c="#ffffff" map={lf} r={1} /></mesh>
      <Bx p={[SOCKET[0], SOCKET[1], SOCKET[2]]} s={[0.12, 0.12, 0.04]} c="#F4F1EA" r={0.4} />
      {Array.from({ length: 6 }).map((_, i) => (
        <mesh key={i} position={[SOCKET[0] + 0.02 * (i - 3), SOCKET[1] / 2, SOCKET[2] + 0.06 + 0.02 * i]}><cylinderGeometry args={[0.008, 0.008, SOCKET[1], 6]} /><M c={['#F4F1EA', '#2A2D33', '#E8B528', '#F4F1EA', '#C8102E', '#2A2D33'][i]} /></mesh>
      ))}
      <group position={METER}><SpinMeter spin={spin} /></group>
      {/* the fuse box beside the meter: a flash and smoke when it blows */}
      <Bx p={[1.45, 1.15, ROW.z + 0.05]} s={[0.25, 0.3, 0.1]} c="#E9E6DF" e="#FFF6C0" ei={6 * fuse} />
      {fuse > 0 ? <pointLight position={[1.45, 1.2, ROW.z + 0.6]} intensity={30 * fuse} distance={4} color="#FFF6C0" /> : null}
      {/* 0: the gutter string and its icicle drops */}
      <LightString a={[-1.6, 4.75, ROW.z + 0.15]} b={[1.6, 4.75, ROW.z + 0.15]} n={18} on={L} t={t} sag={0.05} pop={P(0)} mode={mode} />
      {Array.from({ length: 10 }).map((_, i) => (
        <LightString key={i} a={[-1.45 + i * 0.32, 4.7, ROW.z + 0.14]} b={[-1.45 + i * 0.32, 4.3 - 0.12 * (i % 3), ROW.z + 0.14]} n={4} sag={0} r={0.045} on={L} t={t + i} pop={P(0)} mode={mode} />
      ))}
      {/* 1: the long string across the front */}
      <LightString a={[-1.55, 2.25, ROW.z + 0.12]} b={[1.55, 2.25, ROW.z + 0.12]} n={16} on={L} t={t + 1} pop={P(1)} mode={mode} />
      {/* 2: the upstairs windows, outlined */}
      {[-0.95, 0.95].map((wx, w) => (
        <group key={w}>
          {[[[-0.52, -0.57], [0.52, -0.57]], [[0.52, -0.57], [0.52, 0.57]], [[0.52, 0.57], [-0.52, 0.57]], [[-0.52, 0.57], [-0.52, -0.57]]].map(([p0, p1], e) => (
            <LightString key={e} a={[wx + p0[0], 3.5 + p0[1], ROW.z + 0.1]} b={[wx + p1[0], 3.5 + p1[1], ROW.z + 0.1]} n={7} sag={0} r={0.048} on={L} t={t + e + w * 3} pop={Math.max(0, Math.min(1, P(2) * 2 - w))} mode={mode} />
          ))}
        </group>
      ))}
      {/* 3: the front door, arched in bulbs */}
      <LightString a={[-DOOR.w / 2 - 0.08, 0.05, ROW.z + 0.1]} b={[-DOOR.w / 2 - 0.08, DOOR.h + 0.08, ROW.z + 0.1]} n={8} sag={0} r={0.048} on={L} t={t + 5} pop={P(3)} mode={mode} />
      <LightString a={[-DOOR.w / 2 - 0.08, DOOR.h + 0.08, ROW.z + 0.1]} b={[DOOR.w / 2 + 0.08, DOOR.h + 0.08, ROW.z + 0.1]} n={5} sag={-0.18} r={0.048} on={L} t={t + 6} pop={P(3)} mode={mode} />
      <LightString a={[DOOR.w / 2 + 0.08, DOOR.h + 0.08, ROW.z + 0.1]} b={[DOOR.w / 2 + 0.08, 0.05, ROW.z + 0.1]} n={8} sag={0} r={0.048} on={L} t={t + 7} pop={P(3)} mode={mode} />
      {/* 4: the reindeer and the star on the roof */}
      <group position={[-0.9, 5.25, ROW.z - 0.4]} scale={0.9}><Reindeer on={L * P(4) * bulbPat(mode, t, 0)} /></group>
      <group position={[0.6, 5.25, ROW.z - 0.4]} scale={0.9}><Reindeer on={L * P(4) * bulbPat(mode, t, 1)} /></group>
      <group position={[0, 5.75, ROW.z - 0.55]}><RoofStar on={L * P(4) * (mode === 3 ? bulbPat(3, t, 0) : 1)} /></group>
      {/* 5: the hedge, netted */}
      {[0.35, 0.55, 0.75].map((hy, k) => (
        <LightString key={k} a={[HEDGE.x - HEDGE.w / 2 + 0.05, hy, HEDGE.z + HEDGE.d / 2 + 0.03]} b={[HEDGE.x + HEDGE.w / 2 - 0.05, hy, HEDGE.z + HEDGE.d / 2 + 0.03]} n={9} sag={0.03} r={0.048} on={L} t={t + 2 + k} pop={P(5)} mode={mode} />
      ))}
      {/* coloured washes on the brickwork once the whole house is going */}
      {seq !== undefined && L * P(5) > 0.05
        ? ['#FF4D6D', '#4DD8FF', '#7CFF6B'].map((c, k) => (
          <pointLight key={k} position={[-1.2 + 1.2 * k, 1.6 + 1.6 * (k % 2), ROW.z + 1.1]} color={c} distance={3.2} decay={1.6}
            intensity={L * P(5) * (mode >= 2 ? 3.5 * bulbPat(mode, t, k) : 1.8)} />
        ))
        : null}
      <group position={SANTA}><Santa deflate={santa} /></group>
      {ladder ? <group position={[LADDER.x, 0, LADDER.foot]}><Ladder top={LADDER.top} lean={Math.atan((ROW.z - LADDER.foot) / -LADDER.top)} /></group> : null}
      {/* the lamppost with the peak sign (what-if only) */}
      <group position={[2.6, 0, 0.7]}>
        <Bx p={[0, 2.0, 0]} s={[0.1, 4.0, 0.1]} c="#2A2D33" />
        <Bx p={[-0.3, 4.0, 0]} s={[0.7, 0.08, 0.1]} c="#2A2D33" />
        <mesh position={[-0.6, 3.92, 0]}><sphereGeometry args={[0.1, 12, 10]} /><M c="#FFF1C8" e="#FFD27A" ei={levers ? 0 : 1.5 * dusk} /></mesh>
        {levers ? <mesh position={[0, 2.5, 0.06]}><planeGeometry args={[0.8, 0.4]} /><meshBasicMaterial map={ps ?? undefined} toneMapped={false} /></mesh> : null}
      </group>
      {levers ? Array.from({ length: 12 }).map((_, i) => <mesh key={i} position={[-1.2 + i * 0.9, 0.13, 1.18 + 0.05 * Math.sin(i * 1.3)]} rotation={[0, 0, PI / 2]}><cylinderGeometry args={[0.12, 0.12, 0.95, 14]} /><M c="#1A1A1E" r={0.6} /></mesh>) : null}
      <DataCentre glow={dcGlow} screens={screens} t={t} />
      {children}
    </group>
  );
};

// ---------- Scene 3: the data centre's gate hall ----------
export const HALL = { boardY: 3.1, boardZ: -4.2 };
export const DataHall: React.FC<{ sw?: number; t: number; flip?: number; children?: React.ReactNode }> = ({ sw = 1, t, flip = 1, children }) => {
  const r1 = boardRow('DATA CENTRES ASKED FOR', '80 GW', '#5BC8FF'), r2 = boardRow('ALL OF BRITAIN AT PEAK', '47 GW', '#FFD43B');
  return (
    <group>
      <Bg color={mixC('#1A2230', '#2A2558', sw * 0.6)} fog={[mixC('#1A2230', '#2A2558', sw * 0.6), 6, 18]} />
      <ambientLight intensity={0.45} color="#BFD8FF" />
      <hemisphereLight args={['#9FC8FF', '#1A1C22', 0.6]} />
      <directionalLight position={[1, 4, 3]} intensity={0.9} color="#D8E8FF" />
      <pointLight position={[0, HALL.boardY, HALL.boardZ + 1.6]} intensity={3} distance={7} color="#9FD8FF" />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, -3]}><planeGeometry args={[10, 14]} /><M c="#3A3E46" r={0.35} m={0.2} /></mesh>
      {/* rows of racks either side of the aisle */}
      {[-1, 1].map((k) => Array.from({ length: 7 }).map((_, i) => {
        const tx = rackTex((i + (k > 0 ? 1 : 0) + Math.floor(t * 4)) % 3);
        return (
          <group key={k + '-' + i} position={[k * 1.7, 0, 0.6 - i * 1.0]} rotation={[0, -k * PI / 2, 0]}>
            <Bx p={[0, 1.1, -0.3]} s={[0.95, 2.2, 0.6]} c="#15171C" />
            <mesh position={[0, 1.1, 0.001]}><planeGeometry args={[0.9, 2.1]} /><meshStandardMaterial map={tx ?? undefined} emissive="#ffffff" emissiveMap={tx ?? undefined} emissiveIntensity={1.0} /></mesh>
          </group>
        );
      }))}
      {/* the fat cable snaking in along the floor */}
      {Array.from({ length: 10 }).map((_, i) => <mesh key={i} position={[0.25 * Math.sin(i * 0.9), 0.12, 2.5 - i * 0.7]} rotation={[PI / 2, 0, 0.25 * Math.cos(i * 0.9)]}><cylinderGeometry args={[0.12, 0.12, 0.75, 14]} /><M c="#1A1A1E" r={0.6} /></mesh>)}
      {/* the departures-style board: two rows that flip in (flip 0..1) */}
      <group position={[0, HALL.boardY, HALL.boardZ]}>
        <Bx p={[0, 0, -0.06]} s={[2.6, 1.65, 0.1]} c="#15171C" e="#5BC8FF" ei={0.25} />
        {[r1, r2].map((tx, i) => (
          <group key={i} position={[0, 0.39 - i * 0.78, 0.01]} rotation={[(1 - Math.min(1, Math.max(0, (flip - i * 0.25) / 0.75))) * PI, 0, 0]}>
            <mesh><planeGeometry args={[2.45, 0.72]} /><meshBasicMaterial map={tx ?? undefined} toneMapped={false} side={2} /></mesh>
          </group>
        ))}
        {[-1, 1].map((k) => <Bx key={k} p={[k * 1.35, -HALL.boardY / 2 + 0.3, -0.06]} s={[0.12, HALL.boardY + 0.6, 0.12]} c="#2A2D33" />)}
      </group>
      {children}
    </group>
  );
};

// ---------- Scene 4: the substation in the rain ----------
export const SUB = { leverX: -1.6, leverY: 1.55, leverZ: -1.05, fenceZ: -1.15 };
export const Substation: React.FC<{ sw?: number; t: number; flood?: number; pull?: number; children?: React.ReactNode }> = ({ sw = 1, t, flood = 0, pull = 0, children }) => {
  const tm = tarmac();
  const sky = mixC('#3A4250', '#3A3478', sw * 0.8);
  return (
    <group>
      <Bg color={sky} fog={[sky, 7, 20]} />
      <ambientLight intensity={0.45 + 0.4 * flood} color={mixC('#C8D4E8', '#FFE7B0', flood)} />
      <hemisphereLight args={['#9FB0D0', '#22242A', 0.6]} />
      <directionalLight position={[-2, 5, 4]} intensity={0.8 + 1.2 * flood} color={mixC('#C6CCFF', '#FFE2B0', flood)} />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, -3]}><planeGeometry args={[14, 14]} /><M c="#ffffff" map={tm} r={0.25} m={0.15} /></mesh>
      {/* the fence: posts and wire panels */}
      {Array.from({ length: 13 }).map((_, i) => <Bx key={i} p={[-6 + i * 1.0, 1.1, SUB.fenceZ]} s={[0.06, 2.2, 0.06]} c="#5A5E66" />)}
      <mesh position={[0, 1.1, SUB.fenceZ]}><planeGeometry args={[12, 2.1]} /><meshStandardMaterial color="#9AA0A8" transparent opacity={0.22} side={2} /></mesh>
      {/* transformers behind it */}
      {[-3.2, 0, 3.2].map((x, i) => (
        <group key={i} position={[x, 0, -3.6]}>
          <Bx p={[0, 1.2, 0]} s={[2.0, 2.4, 1.4]} c="#6C7A6A" />
          {Array.from({ length: 8 }).map((_, k) => <Bx key={k} p={[-0.85 + k * 0.24, 1.1, 0.75]} s={[0.05, 1.8, 0.12]} c="#5C6A5A" />)}
          {[-0.5, 0, 0.5].map((dx) => <mesh key={dx} position={[dx, 2.75, 0]}><cylinderGeometry args={[0.07, 0.11, 0.7, 10]} /><M c="#8A5A3A" r={0.4} /></mesh>)}
          <pointLight position={[0, 3.2, 1]} intensity={1 + 4 * flood} distance={4} color={mixC('#9FD8FF', '#FFE7B0', flood)} />
        </group>
      ))}
      {/* the giant lever on the fence */}
      <group position={[SUB.leverX, SUB.leverY, SUB.leverZ]}><BigLever pull={pull} s={1.6} /></group>
      {/* floodlights that come on when HOMES wins */}
      {[-4, 4].map((x) => (
        <group key={x} position={[x, 0, -0.5]}>
          <Bx p={[0, 2.2, 0]} s={[0.08, 4.4, 0.08]} c="#2A2D33" />
          <mesh position={[0, 4.4, 0.1]}><boxGeometry args={[0.4, 0.25, 0.1]} /><meshStandardMaterial color="#FFF3D0" emissive="#FFE7A0" emissiveIntensity={0.2 + 3 * flood} toneMapped={false} /></mesh>
        </group>
      ))}
      {/* rain: thin streaks falling (cycled on t) */}
      {Array.from({ length: 140 }).map((_, i) => {
        const x = ((i * 0.618) % 1) * 9 - 4.5, z = ((i * 0.371) % 1) * 7 - 4;
        const y = 5 - (((t * 7 + i * 0.37) % 5));
        return <mesh key={i} position={[x, y, z]}><boxGeometry args={[0.008, 0.28, 0.008]} /><meshBasicMaterial color="#C8D8F0" transparent opacity={0.5} /></mesh>;
      })}
      {children}
    </group>
  );
};

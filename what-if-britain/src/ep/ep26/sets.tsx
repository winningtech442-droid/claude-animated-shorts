// EP26 Golden Britain: the cold-open sets (v3: built for the story, retired after it).
// Metres, floor y = 0, the camera mostly looks down -z.
// Scene 1, a jeweller's at closing time: a glass counter running along z on the right (x = COUNTER.x), the Jeweller
// behind it facing -x, Alfie in front of it turned three-quarters to camera; a trapdoor of floorboards under Alfie.
// Scene 2, a chippy in Golden Britain: white tiles, a steel counter with a hatch at the back, a menu board priced in
// grams of gold, a bench on the left. No brand, dealer or bank name anywhere.
import React from 'react';
import { Look } from '../../cast/Person';
import { textTexture } from '../../kit/text';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC, RoomLights } from '../ep21/sets';
import { SavingsJar } from '../ep21/sets2';

type V3 = [number, number, number];
const PI = Math.PI;
export { Booth, Clipboard, FallingNote } from '../ep21/sets';
export { Note } from '../../props';
export { SavingsJar };

// ---------- the silent guests ----------
/** The Jeweller: thin, stooped, cardigan, a loupe screwed into one eye (a prop on his face). */
export const JEWELLER: Look = {
  name: 'Jeweller', skin: '#EBC9AE', skinShade: '#D6AF92', hair: '#B9B4AA', hairStyle: 'grey', eyes: '#3A4A5A',
  jacket: '#4E5E3E', jacketTrim: '#3E4A30', top: '#E9E2D3', legs: '#3A3A40', shoes: '#2A221C', sole: '#1E1814',
  height: 1.8, build: 0.78, collar: 'cardigan', limbs: 0.75, legLen: 1.05, armLen: 1.08, head: 1.0, stoop: 0.45,
};

export const COUNTER = { x: 0.75, z: -0.95, len: 1.8, h: 0.95, w: 0.55 };
export const TRAP = { x: -0.05, z: -0.7, w: 0.9, d: 0.8 };

// ---------- props ----------
/** A gold bar (the 1 kg brick shape), its long side along x. */
export const GoldBar: React.FC<{ s?: number; glint?: number }> = ({ s = 1, glint = 0.25 }) => (
  <group scale={s}>
    <mesh position={[0, 0.025, 0]}><boxGeometry args={[0.16, 0.05, 0.075]} /><M c="#E8B528" m={0.85} r={0.22} e="#7A5500" ei={glint} /></mesh>
    <mesh position={[0, 0.054, 0]}><boxGeometry args={[0.14, 0.008, 0.06]} /><M c="#F4CB4A" m={0.85} r={0.18} e="#8A6400" ei={glint} /></mesh>
  </group>
);
/** A coin lying flat. */
export const Coin: React.FC<{ c?: string; r?: number }> = ({ c = '#C9C2B2', r = 0.012 }) => (
  <mesh rotation={[0, 0, 0]}><cylinderGeometry args={[r, r, 0.003, 18]} /><M c={c} m={0.7} r={0.35} /></mesh>
);
/** The Jeweller's loupe: a small black eyepiece. */
export const Loupe: React.FC = () => (
  <group>
    <mesh rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.022, 0.018, 0.035, 16]} /><M c="#141414" r={0.4} /></mesh>
    <mesh position={[0, 0, 0.018]} rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.016, 0.016, 0.002, 16]} /><M c="#9FD8FF" m={0.2} r={0.05} o={0.7} /></mesh>
  </group>
);

// ---------- textures ----------
const boards = () => canvasTex('ep26-boards', 256, 256, (g) => {
  for (let i = 0; i < 8; i++) {
    const v = 120 + ((i * 37) % 30);
    g.fillStyle = `rgb(${v},${Math.round(v * 0.68)},${Math.round(v * 0.42)})`; g.fillRect(i * 32, 0, 32, 256);
    g.fillStyle = 'rgba(40,20,10,.35)'; g.fillRect(i * 32, 0, 2, 256);
    g.fillRect(i * 32, ((i * 97) % 200) + 20, 32, 2);
  }
}, [3, 3]);
const wallTex = () => canvasTex('ep26-wall', 128, 128, (g) => {
  g.fillStyle = '#244A3C'; g.fillRect(0, 0, 128, 128);
  g.fillStyle = 'rgba(255,255,255,.05)'; for (let x = 0; x < 128; x += 16) g.fillRect(x, 0, 2, 128);
}, [4, 2]);
const windowSign = () => textTexture('ep26-webuy', {
  w: 512, h: 160, bg: '#101418', border: '#F2C230',
  lines: [{ text: 'WE BUY GOLD', x: 256, y: 100, size: 78, color: '#F2C230', weight: 900 }],
});
const tiles = () => canvasTex('ep26-tiles', 128, 128, (g) => {
  g.fillStyle = '#F2F2EE'; g.fillRect(0, 0, 128, 128);
  g.strokeStyle = '#C9CCC6'; g.lineWidth = 3;
  for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, 128); g.moveTo(0, i * 32); g.lineTo(128, i * 32); g.stroke(); }
}, [8, 4]);
const lino = () => canvasTex('ep26-lino', 128, 128, (g) => {
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i + j) % 2 ? '#2F3A44' : '#D8D2C2'; g.fillRect(i * 32, j * 32, 32, 32); }
}, [6, 6]);
const menuTex = () => textTexture('ep26-menu', {
  w: 640, h: 400, bg: '#14161A', border: '#F2C230',
  lines: [
    { text: 'PRICES IN GOLD', x: 320, y: 62, size: 54, color: '#F2C230', weight: 900 },
    { text: 'CHIPS ........ 0.04 g', x: 320, y: 145, size: 44, color: '#FFFFFF', weight: 800 },
    { text: 'FISH & CHIPS .. 0.12 g', x: 320, y: 215, size: 44, color: '#FFFFFF', weight: 800 },
    { text: 'MUSHY PEAS .... 0.02 g', x: 320, y: 285, size: 44, color: '#FFFFFF', weight: 800 },
    { text: 'CURRY SAUCE ... 0.02 g', x: 320, y: 355, size: 44, color: '#FFFFFF', weight: 800 },
  ],
});

// ---------- Scene 1: the jeweller's ----------
const ShopLights: React.FC<{ sw: number; lamp?: number }> = ({ sw, lamp = 1 }) => (
  <>
    <RoomLights sw={sw} />
    <pointLight position={[COUNTER.x - 0.1, 2.1, COUNTER.z]} intensity={1.4 * lamp} distance={3.2} color="#FFE2B0" />
  </>
);
/** hole 0..1 swings the trapdoor planks down; the void under it is black. */
export const Jewellers: React.FC<{ sw?: number; hole?: number; lamp?: number; night?: boolean; children?: React.ReactNode }> = ({ sw = 0, hole = 0, lamp = 1, night = true, children }) => {
  const fl = boards(), wall = wallTex(), ws = windowSign();
  const C = COUNTER, T = TRAP;
  return (
    <group>
      <ShopLights sw={sw} lamp={lamp} />
      <Bg color={night ? mixC('#1C2A44', '#4E4890', sw) : mixC('#DCE9F5', '#6D63B8', sw)} />
      {/* the floor, in four pieces around the trapdoor */}
      {[
        [(-2.5 + (T.x - T.w / 2)) / 2, -0.7, (T.x - T.w / 2) + 2.5, 5],
        [((T.x + T.w / 2) + 2.5) / 2, -0.7, 2.5 - (T.x + T.w / 2), 5],
        [T.x, (T.z - T.d / 2 - 3.2) / 2, T.w, (T.z - T.d / 2) + 3.2],
        [T.x, (T.z + T.d / 2 + 1.8) / 2, T.w, 1.8 - (T.z + T.d / 2)],
      ].map(([x, z, w, d], i) => <mesh key={i} rotation={[-PI / 2, 0, 0]} position={[x, 0, z]}><planeGeometry args={[w, d]} /><M c="#ffffff" map={fl} r={0.7} /></mesh>)}
      {/* the void and the two trapdoor planks (hinged at x edges, swinging down) */}
      <Bx p={[T.x, -1.53, T.z]} s={[T.w - 0.01, 3, T.d - 0.01]} c="#050505" r={1} />
      {[-1, 1].map((k) => (
        <group key={k} position={[T.x + k * T.w / 2, 0, T.z]} rotation={[0, 0, -k * hole * 1.45]}>
          <mesh position={[-k * T.w / 4, -0.01, 0]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[T.w / 2, T.d]} /><M c="#ffffff" map={fl} r={0.7} side={2} /></mesh>
        </group>
      ))}
      {/* walls */}
      <mesh position={[0, 1.6, -3.2]}><planeGeometry args={[5, 3.2]} /><M c="#ffffff" map={wall} r={0.9} /></mesh>
      <mesh position={[2.3, 1.6, -0.7]} rotation={[0, -PI / 2, 0]}><planeGeometry args={[5, 3.2]} /><M c="#ffffff" map={wall} r={0.9} /></mesh>
      {/* the shop window on the left: night street blue, Christmas lights, the WE BUY GOLD sign */}
      <group position={[-1.9, 1.35, -1.6]} rotation={[0, PI / 2, 0]}>
        <Bx p={[0, 0, -0.03]} s={[2.0, 1.9, 0.06]} c="#1A1A1E" />
        <mesh position={[0, 0, 0.005]}><planeGeometry args={[1.85, 1.75]} /><M c={mixC('#2A3E66', '#5E57A8', sw)} e={mixC('#22365C', '#4E4890', sw)} ei={night ? 0.7 : 1.4} r={0.1} /></mesh>
        <mesh position={[0, 0.55, 0.02]}><planeGeometry args={[1.1, 0.34]} /><meshBasicMaterial map={ws ?? undefined} toneMapped={false} /></mesh>
        {Array.from({ length: 16 }).map((_, i) => {
          const c = ['#FFE08A', '#FF6B6B', '#8FE3FF', '#B7FF8A'][i % 4];
          return <mesh key={i} position={[-0.85 + i * 0.113, 0.82 - 0.06 * Math.sin((i / 15) * PI), 0.03]}><sphereGeometry args={[0.02, 8, 6]} /><meshStandardMaterial color={c} emissive={c} emissiveIntensity={1.6} toneMapped={false} /></mesh>;
        })}
      </group>
      {/* shelves of clocks and ring boxes on the back wall */}
      {[0.9, 1.45, 2.0].map((y) => <Bx key={y} p={[0.9, y, -3.05]} s={[2.2, 0.04, 0.25]} c="#5A3A22" />)}
      {Array.from({ length: 12 }).map((_, i) => {
        const y = [0.9, 1.45, 2.0][i % 3] + 0.12, x = -0.05 + Math.floor(i / 3) * 0.6 + (i % 3) * 0.1;
        return i % 2
          ? <mesh key={i} position={[x, y + 0.04, -3.0]} rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.1, 0.1, 0.05, 20]} /><M c="#E9E2D3" /></mesh>
          : <Bx key={i} p={[x, y - 0.03, -2.98]} s={[0.12, 0.1, 0.1]} c="#7A1E2E" />;
      })}
      {/* the glass counter: wooden base, glass case, velvet tray with rings */}
      <group position={[C.x, 0, C.z]}>
        <Bx p={[0, 0.35, 0]} s={[C.w, 0.7, C.len]} c="#5A3A22" />
        <Bx p={[0, 0.72, 0]} s={[C.w - 0.04, 0.04, C.len - 0.04]} c="#5E1A2A" r={1} />
        {Array.from({ length: 9 }).map((_, i) => <mesh key={i} position={[-0.12 + (i % 3) * 0.12, 0.75, -0.6 + Math.floor(i / 3) * 0.6]} rotation={[PI / 2, 0, 0]}><torusGeometry args={[0.02, 0.006, 8, 16]} /><M c="#F2C230" m={0.8} r={0.25} /></mesh>)}
        <mesh position={[0, 0.84, 0]}><boxGeometry args={[C.w, 0.24, C.len]} /><meshStandardMaterial color="#DDEFF5" transparent opacity={0.22} roughness={0.05} metalness={0.1} /></mesh>
        <Bx p={[0, C.h - 0.005, 0]} s={[C.w + 0.03, 0.02, C.len + 0.03]} c="#C9D8DE" r={0.15} />
        {/* the brass lamp over the counter */}
        <Bx p={[-0.05, 2.25, 0]} s={[0.02, 0.5, 0.02]} c="#3A2A1A" />
        <mesh position={[-0.05, 1.95, 0]}><coneGeometry args={[0.18, 0.16, 20, 1, true]} /><M c="#2E4A3A" r={0.5} side={2} /></mesh>
        <mesh position={[-0.05, 1.9, 0]}><sphereGeometry args={[0.05, 12, 10]} /><M c="#FFF1C8" e="#FFE2A0" ei={1.8 * lamp} /></mesh>
      </group>
      {children}
    </group>
  );
};

// ---------- Scene 2: the chippy in Golden Britain ----------
export const CHIPPY = { counterZ: -1.6, hatchX: 0.45, benchX: -1.05, benchZ: -0.55 };
export const Chippy: React.FC<{ sw?: number; children?: React.ReactNode }> = ({ sw = 1, children }) => {
  const t = tiles(), fl = lino(), menu = menuTex();
  return (
    <group>
      <Bg color={mixC('#F4F1EA', '#4E4890', sw * 0.8)} fog={[mixC('#F4F1EA', '#5B53A0', sw * 0.7), 6, 16]} />
      <ambientLight intensity={0.55} color={mixC('#FFFFFF', '#C8C0FF', sw)} />
      <hemisphereLight args={[mixC('#FFFFFF', '#A8B4FF', sw), mixC('#6A645C', '#3E3570', sw), 0.8]} />
      <directionalLight position={[-2, 4, 3]} intensity={1.1} color={mixC('#FFF6E8', '#C6CCFF', sw)} />
      <directionalLight position={[3, 3, -2]} intensity={0.45} color={mixC('#FFE8C4', '#8FF0E0', sw)} />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, -0.6]}><planeGeometry args={[6, 5]} /><M c="#ffffff" map={fl} r={0.45} /></mesh>
      <mesh position={[0, 1.6, -2.4]}><planeGeometry args={[6, 3.2]} /><M c="#ffffff" map={t} r={0.3} /></mesh>
      <mesh position={[-2.2, 1.6, -0.6]} rotation={[0, PI / 2, 0]}><planeGeometry args={[4, 3.2]} /><M c="#ffffff" map={t} r={0.3} /></mesh>
      {/* the steel counter with a glass hot cabinet and the till */}
      <Bx p={[0.2, 0.5, CHIPPY.counterZ]} s={[2.8, 1.0, 0.6]} c="#AEB4B8" r={0.25} />
      <Bx p={[0.2, 1.02, CHIPPY.counterZ]} s={[2.85, 0.04, 0.65]} c="#D9DEE0" r={0.2} />
      <mesh position={[-0.35, 1.22, CHIPPY.counterZ]}><boxGeometry args={[0.9, 0.36, 0.45]} /><meshStandardMaterial color="#FFE7B0" transparent opacity={0.3} roughness={0.05} emissive="#FFB040" emissiveIntensity={0.25} /></mesh>
      {Array.from({ length: 8 }).map((_, i) => <Bx key={i} p={[-0.7 + i * 0.1, 1.1, CHIPPY.counterZ + 0.05 * ((i % 2) - 0.5)]} s={[0.025, 0.12, 0.025]} rot={[0, 0, 0.3 * ((i % 3) - 1)]} c="#E8C65A" />)}
      <Bx p={[CHIPPY.hatchX + 0.35, 1.15, CHIPPY.counterZ]} s={[0.3, 0.22, 0.25]} c="#2A2D33" />
      {/* the fryers behind */}
      <Bx p={[0.2, 0.55, -2.25]} s={[2.6, 1.1, 0.25]} c="#8C9296" r={0.3} />
      {/* the menu board, priced in grams of gold */}
      <mesh position={[0.2, 2.25, -2.36]}><planeGeometry args={[1.9, 1.19]} /><meshStandardMaterial map={menu ?? undefined} emissive="#ffffff" emissiveMap={menu ?? undefined} emissiveIntensity={0.35} /></mesh>
      {/* the bench and table on the left */}
      <group position={[CHIPPY.benchX, 0, CHIPPY.benchZ]}>
        <Bx p={[0, 0.42, 0]} s={[0.45, 0.06, 1.2]} c="#B3262E" r={0.5} />
        <Bx p={[0, 0.2, 0]} s={[0.3, 0.4, 1.0]} c="#3A3D44" />
        <Bx p={[0.55, 0.72, 0]} s={[0.55, 0.04, 1.0]} c="#E9E2D3" r={0.4} />
        <Bx p={[0.55, 0.36, 0]} s={[0.06, 0.72, 0.06]} c="#3A3D44" />
        {/* salt, vinegar, a cone of chips */}
        <mesh position={[0.6, 0.8, -0.3]}><cylinderGeometry args={[0.025, 0.025, 0.12, 12]} /><M c="#E9E2D3" r={0.2} /></mesh>
        <mesh position={[0.65, 0.81, -0.2]}><cylinderGeometry args={[0.03, 0.03, 0.14, 12]} /><M c="#6B3A1A" r={0.1} o={0.8} /></mesh>
      </group>
      {children}
    </group>
  );
};

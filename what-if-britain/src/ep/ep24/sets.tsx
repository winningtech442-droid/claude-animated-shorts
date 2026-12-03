// EP24 Out of Gas: the sets for the cold open (v3: built for the story, retired after it). Metres, floor y = 0.
// The hallway of a terraced house: the camera looks down -z towards the front door; the meter cupboard is in the
// right-hand wall (x = +HALL.w), the coat hooks on the left. The Booth is reused from EP21 (the only set that repeats).
import React from 'react';
import * as THREE from 'three';
import { Note } from '../../props';
import { textTexture } from '../../kit/text';
import { lerp, clamp } from '../kit3';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC } from '../ep21/sets';

type V3 = [number, number, number];
export { Booth, Clipboard, Mug, FallingNote } from '../ep21/sets';

export const HALL = { w: 0.95, back: -3.0, front: 2.2 };
export const CUP = { x: 0.95, z: -0.95, y: 1.18 }; // the meter cupboard opening (in the right wall, facing -x)
export const HOOKS = { x: -0.93, z: -0.8, y: 1.62 };

// ---------- textures ----------
const stripes = () => canvasTex('ep24-wall', 256, 256, (g) => {
  g.fillStyle = '#E9DCC0'; g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#DCCBA8'; for (let x = 0; x < 256; x += 32) g.fillRect(x, 0, 12, 256);
}, [5, 2]);
const tiles = () => canvasTex('ep24-tiles', 256, 256, (g) => {
  const C = ['#8E2F2A', '#EFE6D2', '#1F2F4F', '#EFE6D2'];
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = C[(x + y) % 4]; g.fillRect(x * 32, y * 32, 32, 32); }
  g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 2; for (let i = 0; i <= 256; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); }
}, [3, 7]);
const frostTex = () => canvasTex('ep24-frost', 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 70; i++) {
    const x = (i * 97) % 256, y = (i * 53) % 256, r = 6 + (i * 13) % 26;
    g.strokeStyle = `rgba(255,255,255,${0.35 + ((i * 7) % 10) / 25})`; g.lineWidth = 2;
    for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2 + i; g.beginPath(); g.moveTo(x, y); g.lineTo(x + r * Math.cos(a), y + r * Math.sin(a)); g.stroke(); }
  }
  const grd = g.createRadialGradient(128, 128, 40, 128, 128, 180); grd.addColorStop(0, 'rgba(255,255,255,0)'); grd.addColorStop(1, 'rgba(255,255,255,.75)');
  g.fillStyle = grd; g.fillRect(0, 0, 256, 256);
});
const meterFace = (v: string, sw: boolean) => textTexture(`ep24-meter-${v}-${sw}`, {
  w: 320, h: 200, bg: sw ? '#1A1C2A' : '#0F2A1D',
  lines: [{ text: sw ? 'NO SUPPLY' : 'CREDIT', x: 160, y: 46, size: 34, color: sw ? '#FF6A6A' : '#9FC4B0', weight: 700, font: 'JetBrains Mono' },
    { text: v, x: 160, y: 128, size: 78, color: sw ? '#FF6A6A' : '#7CF2A8', weight: 800 }],
});

// ---------- lights ----------
export const HallLights: React.FC<{ sw: number }> = ({ sw }) => (
  <>
    <ambientLight intensity={0.6} color={mixC('#FFF1DE', '#B8B0FF', sw)} />
    <hemisphereLight args={[mixC('#FFF4E2', '#9FB7FF', sw), mixC('#8C7A64', '#4A3F7A', sw), 0.65]} />
    {/* winter morning sun through the front door glass, and a warm fill from the kitchen behind camera */}
    <directionalLight position={[-0.6, 2.6, -4.5]} intensity={1.1} color={mixC('#FFE6C4', '#BFEFFF', sw)} />
    <directionalLight position={[1.8, 2.8, 3.5]} intensity={1.25} color={mixC('#FFE2BC', '#C6CCFF', sw)} />
    <pointLight position={[0, 2.3, -0.4]} intensity={0.5 * (1 - sw)} distance={3} color="#FFD9A0" />
  </>
);

// ---------- props ----------
/** A rolling pin, along its local x. */
export const RollingPin: React.FC = () => (
  <group>
    <mesh rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.032, 0.032, 0.3, 20]} /><M c="#D9B27C" r={0.7} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.2, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.014, 0.016, 0.1, 12]} /><M c="#B8864E" r={0.7} /></mesh>)}
  </group>
);
/** A fat roll of £20 notes with a red band, along its local x. */
export const NoteRoll: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const t = canvasTex('ep24-roll', 128, 64, (g) => {
    g.fillStyle = '#9C7BC0'; g.fillRect(0, 0, 128, 64);
    g.fillStyle = '#7E5AA6'; for (let y = 4; y < 64; y += 9) g.fillRect(0, y, 128, 3);
    g.fillStyle = '#EDE3F7'; g.fillRect(18, 0, 6, 64);
  });
  return (
    <group scale={s}>
      <mesh rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.045, 0.045, 0.15, 24]} /><M c="#ffffff" map={t} r={0.85} /></mesh>
      <mesh rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.047, 0.047, 0.025, 24]} /><M c="#C8102E" r={0.6} /></mesh>
    </group>
  );
};
/** A hanging coat on a hook: sway rocks it, bunch squashes it (Alfie lands in them). */
const Coat: React.FC<{ c: string; sway?: number; bunch?: number; L?: number }> = ({ c, sway = 0, bunch = 0, L = 0.85 }) => (
  <group rotation={[0, 0, sway]}>
    <mesh position={[0.06, -L / 2, 0]} scale={[0.17 * (1 + 0.5 * bunch), L / 2 * (1 - 0.25 * bunch), 0.2]}><sphereGeometry args={[1, 18, 14]} /><M c={c} r={0.95} /></mesh>
    <mesh position={[0.08, -0.08, 0]} scale={[0.12, 0.1, 0.16]}><sphereGeometry args={[1, 14, 10]} /><M c={c} r={0.95} /></mesh>
  </group>
);

/** The snow falling inside the house after the switch: deterministic flakes, u = seconds since it started. */
export const Snow: React.FC<{ u: number; n?: number; box?: [number, number, number, number] }> = ({ u, n = 90, box = [-0.9, 0.9, -2.8, 0.2] }) => (
  <group>
    {Array.from({ length: n }).map((_, i) => {
      const r1 = ((i * 7919) % 1000) / 1000, r2 = ((i * 104729) % 1000) / 1000, r3 = ((i * 1299709) % 1000) / 1000;
      const sp = 0.25 + 0.2 * r3, y = 2.55 - (((u * sp + r1 * 2.6) % 2.6));
      const x = lerp(box[0], box[1], r2) + 0.05 * Math.sin(u * 1.3 + i), z = lerp(box[2], box[3], r3);
      return <mesh key={i} position={[x, y, z]}><sphereGeometry args={[0.008 + 0.006 * r1, 6, 5]} /><meshBasicMaterial color="#FFFFFF" /></mesh>;
    })}
  </group>
);

// ---------- the hallway ----------
export const Hallway: React.FC<{
  sw?: number; cupDoor?: number; meter?: string; rollOut?: number; coatSway?: number; coatBunch?: number;
  frost?: number; ice?: number; snowU?: number; shake?: number; children?: React.ReactNode;
}> = ({ sw = 0, cupDoor = 1.35, meter = '£0.00', rollOut = 0.5, coatSway = 0, coatBunch = 0, frost = 0.25, ice = 0, snowU, shake = 0, children }) => {
  const wall = stripes(), floor = tiles(), fr = frostTex();
  const W = HALL.w, L = HALL.front - HALL.back, zc = (HALL.front + HALL.back) / 2;
  const mf = meterFace(meter, sw > 0.5);
  return (
    <group>
      <HallLights sw={sw} />
      <Bg color={mixC('#E7EEF6', '#6D63B8', sw)} />
      {/* floor (Victorian tiles), walls, ceiling, skirting, dado rail */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, zc]}><planeGeometry args={[2 * W, L]} /><M c="#ffffff" map={floor} r={0.6} /></mesh>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[s * W, 1.35, zc]} rotation={[0, -s * Math.PI / 2, 0]}><planeGeometry args={[L, 2.7]} /><M c="#ffffff" map={wall} /></mesh>
          <Bx p={[s * (W - 0.01), 0.06, zc]} s={[0.02, 0.12, L]} c="#F4F1EA" />
          <Bx p={[s * (W - 0.01), 0.95, zc]} s={[0.025, 0.04, L]} c="#F4F1EA" />
        </group>
      ))}
      <mesh position={[0, 2.7, zc]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[2 * W, L]} /><M c="#F6F2EA" /></mesh>
      <mesh position={[0, 2.25, HALL.back + 0.15]} rotation={[Math.PI / 2, 0, 0]}><circleGeometry args={[0.12, 20]} /><M c="#FFF6DA" e="#FFE9B0" ei={0.6 * (1 - sw)} /></mesh>
      {/* the back wall with the front door: navy, a frosted glass panel with winter light behind it */}
      <mesh position={[0, 1.35, HALL.back]}><planeGeometry args={[2 * W, 2.7]} /><M c="#ffffff" map={wall} /></mesh>
      <group position={[0.1, 0, HALL.back + 0.02]}>
        <Bx p={[0, 1.04, 0]} s={[0.98, 2.08, 0.05]} c="#F4F1EA" />
        <Bx p={[0, 1.02, 0.03]} s={[0.86, 2.0, 0.04]} c="#1F2F4F" />
        <mesh position={[0, 1.5, 0.055]}><planeGeometry args={[0.56, 0.7]} /><M c={mixC('#DCEBFA', '#8FE8E0', sw)} e={mixC('#F1F7FF', '#A8FFF4', sw)} ei={0.9} r={0.2} /></mesh>
        <mesh position={[0, 1.5, 0.06]}><planeGeometry args={[0.56, 0.7]} /><meshBasicMaterial map={fr ?? undefined} transparent opacity={clamp(frost)} depthWrite={false} /></mesh>
        <Bx p={[0, 0.72, 0.06]} s={[0.3, 0.05, 0.02]} c="#C8A44E" />
        <mesh position={[0.32, 1.0, 0.07]}><sphereGeometry args={[0.025, 12, 10]} /><M c="#C8A44E" m={0.7} r={0.3} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 0.45]}><planeGeometry args={[0.8, 0.5]} /><M c="#7A5A3A" r={1} /></mesh>
      </group>
      {/* the stairs going up on the left, at the back */}
      <group position={[-0.45, 0, -1.9]}>
        {Array.from({ length: 9 }).map((_, i) => <Bx key={i} p={[0, 0.1 + i * 0.2, -i * 0.12]} s={[0.95, 0.2 + i * 0.4 > 0 ? 0.2 : 0.2, 0.3]} c={i % 2 ? '#B4563F' : '#A44E3A'} />)}
        <Bx p={[0.5, 1.4, -0.5]} s={[0.05, 0.05, 1.4]} rot={[0.95, 0, 0]} c="#C99A62" />
      </group>
      {/* the radiator on the left wall, near camera: icicles after the switch */}
      <group position={[-W + 0.06, 0.45, 0.55]} rotation={[0, Math.PI / 2, 0]}>
        {Array.from({ length: 9 }).map((_, i) => <Bx key={i} p={[-0.4 + i * 0.1, 0, 0]} s={[0.07, 0.6, 0.06]} c={mixC('#F2F0EA', '#DDF3FF', ice)} r={0.4} />)}
        {ice > 0 ? Array.from({ length: 9 }).map((_, i) => (
          <mesh key={i} position={[-0.4 + i * 0.1, -0.32 - 0.07 * ice * (1 + (i % 3) * 0.4), 0.02]} rotation={[Math.PI, 0, 0]}>
            <coneGeometry args={[0.018, 0.14 * ice * (1 + (i % 3) * 0.4), 8]} /><M c="#E8FBFF" r={0.1} o={0.85} e="#BFEFFF" ei={0.3} />
          </mesh>
        )) : null}
      </group>
      {/* the coat hooks on the left wall */}
      <group position={[HOOKS.x, HOOKS.y, HOOKS.z]}>
        <Bx p={[0.02, 0.05, 0]} s={[0.03, 0.08, 0.9]} c="#8A6A4A" />
        {[['#2F4A3A', -0.32], ['#7A2E2E', -0.08], ['#3B3F4A', 0.16], ['#C9A15A', 0.36]].map(([c, z], i) => (
          <group key={i} position={[0.06, 0, z as number]}>
            <Coat c={c as string} sway={coatSway * (i % 2 ? 1 : -0.7)} bunch={coatBunch} L={0.8 + 0.06 * (i % 2)} />
          </group>
        ))}
      </group>
      {/* the meter cupboard: a box in the right wall, door hinged at its front edge, the meter inside */}
      <group position={[CUP.x, CUP.y, CUP.z]} rotation={[0, 0.02 * shake, 0]}>
        <Bx p={[-0.02, 0, 0]} s={[0.04, 0.72, 0.62]} c="#F4F1EA" />
        <Bx p={[0.12, 0, 0]} s={[0.22, 0.64, 0.54]} c="#3A342E" />
        <Bx p={[0.0, -0.31, 0]} s={[0.24, 0.02, 0.54]} c="#5A5048" />
        {/* the meter: a cream box with a screen and a slot */}
        <group position={[-0.01, 0.04, 0]} rotation={[0, -Math.PI / 2, 0]}>
          <Bx p={[0, 0, 0]} s={[0.3, 0.36, 0.1]} c="#E9E6DF" r={0.5} />
          <mesh position={[0, 0.07, 0.051]}><planeGeometry args={[0.2, 0.125]} /><meshBasicMaterial map={mf ?? undefined} toneMapped={false} /></mesh>
          <Bx p={[0, -0.09, 0.05]} s={[0.17, 0.035, 0.01]} c="#151515" />
          <Bx p={[0.1, -0.14, 0.05]} s={[0.04, 0.03, 0.01]} c="#C8102E" />
        </group>
        {/* the roll of notes stuck in the slot; rollOut = how far it pokes out (0 = all the way in) */}
        {rollOut > -0.5 ? <group position={[-0.06 - 0.15 * rollOut, -0.05, 0]}><NoteRoll /></group> : null}
        {/* the door, hinged at its back edge, swung open into the hall (behind Alfie as the camera sees it) */}
        <group position={[-0.02, 0, -0.31]} rotation={[0, -cupDoor, 0]}>
          <Bx p={[0, 0, 0.27]} s={[0.025, 0.64, 0.54]} c="#F0EBDF" />
          <Bx p={[-0.015, 0, 0.27]} s={[0.006, 0.5, 0.42]} c="#E3DCCB" />
          <mesh position={[-0.025, 0, 0.48]}><sphereGeometry args={[0.016, 10, 8]} /><M c="#B89A5A" m={0.6} r={0.3} /></mesh>
        </group>
      </group>
      {/* a hall table with post on it */}
      <group position={[0.72, 0, 0.6]}>
        <Bx p={[0, 0.78, 0]} s={[0.36, 0.04, 0.6]} c="#8A5A35" />
        {[[-0.14, -0.26], [0.14, -0.26], [-0.14, 0.26], [0.14, 0.26]].map(([x, z], i) => <Bx key={i} p={[x, 0.38, z]} s={[0.035, 0.76, 0.035]} c="#6B4428" />)}
        <Bx p={[-0.02, 0.81, 0.05]} s={[0.2, 0.01, 0.14]} c="#E3D3A6" rot={[0, 0.3, 0]} />
        <Bx p={[0.02, 0.815, -0.1]} s={[0.18, 0.01, 0.12]} c="#F4F1EA" rot={[0, -0.2, 0]} />
      </group>
      {/* contact shadows */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.72, 0.008, 0.6]}><planeGeometry args={[0.5, 0.8]} /><meshBasicMaterial color="#000" transparent opacity={0.18} depthWrite={false} /></mesh>
      {snowU !== undefined ? <Snow u={snowU} /> : null}
      {snowU !== undefined ? <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -0.5]}><planeGeometry args={[1.8, 3.4]} /><meshStandardMaterial color="#FFFFFF" transparent opacity={clamp(0.25 + 0.1 * snowU, 0, 0.6)} roughness={1} depthWrite={false} /></mesh> : null}
      {children}
    </group>
  );
};

/** A duvet wrapped round Mate after the switch (placed in the world at his position). */
export const DuvetWrap: React.FC<{ p: V3 }> = ({ p }) => {
  const t = canvasTex('ep24-duvet', 128, 128, (g) => {
    g.fillStyle = '#F2EEE4'; g.fillRect(0, 0, 128, 128);
    g.fillStyle = 'rgba(179,38,46,.7)'; for (let i = 0; i < 128; i += 32) { g.fillRect(i, 0, 10, 128); g.fillRect(0, i, 128, 10); }
  }, [2, 3]);
  return (
    <group position={p}>
      <mesh position={[0, 0.85, 0]} scale={[0.42, 0.82, 0.36]}><sphereGeometry args={[1, 24, 18, 0, Math.PI * 2, 0.25, Math.PI * 0.72]} /><M c="#ffffff" map={t} r={1} side={THREE.DoubleSide} /></mesh>
      <mesh position={[0, 1.55, 0]} rotation={[0.2, 0, 0]}><torusGeometry args={[0.2, 0.07, 10, 24]} /><M c="#ffffff" map={t} r={1} /></mesh>
    </group>
  );
};

/** The frozen tea: a mug whose tea has set into an ice block with the spoon stuck upright. */
export const FrozenMug: React.FC = () => (
  <group>
    <mesh position={[0, 0.05, 0]}><cylinderGeometry args={[0.042, 0.04, 0.1, 24]} /><M c="#1F3A68" r={0.4} /></mesh>
    <mesh position={[0, 0.103, 0]}><cylinderGeometry args={[0.04, 0.04, 0.012, 24]} /><M c="#D9F3FF" r={0.1} e="#BFEFFF" ei={0.3} /></mesh>
    <mesh position={[0.01, 0.16, 0.005]} rotation={[0, 0, 0.12]}><boxGeometry args={[0.008, 0.12, 0.003]} /><M c="#C9CDD4" m={0.8} r={0.25} /></mesh>
    <mesh position={[0.05, 0.055, 0]} rotation={[0, 0, Math.PI / 2]}><torusGeometry args={[0.025, 0.007, 8, 16, Math.PI]} /><M c="#1F3A68" /></mesh>
  </group>
);

export { Note };

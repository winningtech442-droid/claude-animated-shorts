// EP24 Out of Gas, 0:20 to the end: the ladder sets (built for the story, retired after it) and this episode's guest.
// 1. a windy clifftop on the East Yorkshire coast with Britain's gas store (a big round tank) and its gauge
// 2. a grey harbour quay: a gas tanker, three fat pipes up the quay, a price board
// 3. a Post Office queue: counter, screens, queue posts, steamed-up windows (the twist and the cliffhanger play here)
// All after the switch, so the violet-teal grade (sw) is on unless a shot flickers to the real Britain.
import React from 'react';
import * as THREE from 'three';
import { Look } from '../../cast/Person';
import { textTexture } from '../../kit/text';
import { clamp, lerp } from '../kit3';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC } from '../ep21/sets';
import { Snow } from './sets';

type V3 = [number, number, number];

// ---------- the guest ----------
export const STOREKEEPER: Look = {
  name: 'Storekeeper', skin: '#F0C2A2', skinShade: '#DCA986', hair: '#C2571F', hairStyle: 'crop', eyes: '#4A6A3A',
  jacket: '#D7EE2E', jacketTrim: '#C9CDD4', top: '#C9DE2A', legs: '#26324A', shoes: '#2A221C', sole: '#1E1814',
  height: 1.72, build: 1.18, collar: 'hoodie', belly: 1, limbs: 0.72, legLen: 0.8, head: 1.05, chin: 0.7,
};

// ---------- outdoor light ----------
const Outdoor: React.FC<{ sw: number; top: string; fog: string; near?: number; far?: number }> = ({ sw, top, fog, near = 8, far = 40 }) => (
  <>
    <Bg color={mixC(top, '#5E57A8', sw * 0.7)} fog={[mixC(fog, '#6D63B8', sw * 0.7), near, far]} />
    <hemisphereLight args={[mixC('#E4ECF4', '#A8B4FF', sw), mixC('#5A5A50', '#3E3570', sw), 0.85]} />
    <ambientLight intensity={0.35} color={mixC('#FFFFFF', '#C8C0FF', sw)} />
    <directionalLight position={[4, 7, 6]} intensity={1.15} color={mixC('#FFF1DE', '#C6CCFF', sw)} />
    <directionalLight position={[-5, 3, -4]} intensity={0.45} color={mixC('#CFE0FF', '#8FF0E0', sw)} />
  </>
);

// ---------- 1. the clifftop gas store ----------
export const TANK = { x: 0.6, z: -3.2, r: 1.55, h: 2.3 };
const gaugeTex = (pct: number) => canvasTex(`ep24-gauge-${pct}`, 256, 256, (g) => {
  g.fillStyle = '#F4F1EA'; g.beginPath(); g.arc(128, 128, 120, 0, Math.PI * 2); g.fill();
  g.lineWidth = 10; g.strokeStyle = '#1F2F4F'; g.stroke();
  // red zone (low), the scale from 7 o'clock to 5 o'clock
  const a0 = Math.PI * 0.75, a1 = Math.PI * 2.25, at = (k: number) => a0 + (a1 - a0) * k;
  g.lineWidth = 18; g.strokeStyle = '#C8102E'; g.beginPath(); g.arc(128, 128, 92, at(0), at(0.3)); g.stroke();
  g.strokeStyle = '#2E7D4F'; g.beginPath(); g.arc(128, 128, 92, at(0.3), at(1)); g.stroke();
  g.fillStyle = '#111'; g.font = '800 30px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('E', 128 + 70 * Math.cos(at(0)), 128 + 70 * Math.sin(at(0))); g.fillText('F', 128 + 70 * Math.cos(at(1)), 128 + 70 * Math.sin(at(1)));
  g.font = '900 54px Inter'; g.fillStyle = '#C8102E'; g.fillText(`${pct}%`, 128, 188);
  g.font = '700 22px Inter'; g.fillStyle = '#1F2F4F'; g.fillText('GAS STORE', 128, 70);
});
/** Britain's gas store: a big round tank, a ladder, a gauge on its face; needle 0..1 (0 = empty). */
export const GasTank: React.FC<{ needle: number; pct: number; ring?: number }> = ({ needle, pct, ring = 0 }) => {
  const gt = gaugeTex(pct);
  const a = Math.PI * 0.75 + Math.PI * 1.5 * needle;
  const wob = 0.012 * ring * Math.sin(ring * 40);
  return (
    <group position={[TANK.x, 0, TANK.z]} scale={[1 + wob, 1, 1 + wob]}>
      <mesh position={[0, TANK.h / 2, 0]}><cylinderGeometry args={[TANK.r, TANK.r, TANK.h, 40]} /><M c="#7D9A86" r={0.55} m={0.25} /></mesh>
      <mesh position={[0, TANK.h - TANK.r * Math.cos(0.42), 0]}><sphereGeometry args={[TANK.r, 40, 12, 0, Math.PI * 2, 0, 0.42]} /><M c="#86A390" r={0.55} m={0.25} /></mesh>
      {[0.5, 1.15, 1.8].map((y) => <mesh key={y} position={[0, y, 0]}><torusGeometry args={[TANK.r + 0.01, 0.025, 8, 48]} /><M c="#5E7A68" r={0.5} m={0.3} /></mesh>)}
      {/* ladder on the left of the face */}
      <group position={[-0.95, 0, TANK.r * 0.8]} rotation={[0, -0.65, 0]}>
        {[-0.18, 0.18].map((x) => <Bx key={x} p={[x, TANK.h / 2 + 0.1, 0.05]} s={[0.04, TANK.h + 0.2, 0.04]} c="#C9CDD4" />)}
        {Array.from({ length: 9 }).map((_, i) => <Bx key={i} p={[0, 0.2 + i * 0.26, 0.05]} s={[0.36, 0.03, 0.03]} c="#C9CDD4" />)}
      </group>
      {/* the gauge on the face, towards camera */}
      <group position={[0.15, 1.25, TANK.r + 0.02]}>
        <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.4, 0.4, 0.06, 32]} /><M c="#2A2A2E" m={0.4} r={0.4} /></mesh>
        <mesh position={[0, 0, 0.035]} rotation={[0, 0, 0]}><circleGeometry args={[0.36, 40]} /><meshBasicMaterial map={gt ?? undefined} toneMapped={false} /></mesh>
        <group position={[0, 0, 0.045]} rotation={[0, 0, -a]}>
          <mesh position={[0.13, 0, 0]}><boxGeometry args={[0.26, 0.025, 0.01]} /><M c="#111" /></mesh>
        </group>
        <mesh position={[0, 0, 0.05]}><circleGeometry args={[0.03, 16]} /><M c="#111" /></mesh>
      </group>
      {/* a stencilled sign */}
      <mesh position={[-0.35, 2.0, TANK.r + 0.015]} rotation={[0, -0.22, 0]}>
        <planeGeometry args={[1.1, 0.28]} />
        <meshBasicMaterial map={textTexture('ep24-tanksign', { w: 512, h: 128, bg: '#F4F1EA', lines: [{ text: "BRITAIN'S GAS", x: 256, y: 66, size: 64, color: '#1F2F4F', weight: 900 }], border: '#1F2F4F' }) ?? undefined} toneMapped={false} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 0]}><circleGeometry args={[TANK.r + 0.35, 40]} /><meshBasicMaterial color="#000" transparent opacity={0.22} depthWrite={false} /></mesh>
    </group>
  );
};
const grassTex = () => canvasTex('ep24-grass', 128, 128, (g) => {
  g.fillStyle = '#6E8A4E'; g.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 1200; i++) { g.fillStyle = i % 3 ? 'rgba(40,70,30,.25)' : 'rgba(200,220,150,.2)'; g.fillRect((i * 37) % 128, (i * 61) % 128, 1, 3); }
}, [20, 20]);
export const Clifftop: React.FC<{ sw?: number; t: number; needle?: number; pct?: number; ring?: number; far?: number; children?: React.ReactNode }> = ({ sw = 1, t, needle = 0.23, pct = 23, ring = 0, far = 30, children }) => {
  const gr = grassTex();
  return (
    <group>
      <Outdoor sw={sw} top="#9DAAB6" fog="#AEB8C2" near={6} far={far} />
      {/* the grass runs to a cliff edge at z = 1.8 (the camera side is inland: we look out to sea past the tank) */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -4]}><planeGeometry args={[30, 14]} /><M c="#ffffff" map={gr} r={1} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -6, -25]}><planeGeometry args={[120, 30]} /><M c={mixC('#5F7380', '#4A4F8A', sw * 0.6)} r={0.3} m={0.2} /></mesh>
      <mesh position={[0, -3, -11]}><boxGeometry args={[30, 6, 0.2]} /><M c="#B9A88A" r={1} /></mesh>
      {/* a fence and a lifebuoy post at the edge */}
      {Array.from({ length: 12 }).map((_, i) => <Bx key={i} p={[-6 + i * 1.1, 0.45, -10.6]} s={[0.07, 0.9, 0.07]} c="#6B5A45" />)}
      <Bx p={[0, 0.75, -10.6]} s={[13, 0.05, 0.05]} c="#6B5A45" />
      <GasTank needle={needle} pct={pct} ring={ring} />
      {/* sleet driving sideways */}
      <group rotation={[0, 0, -0.5]}><Snow u={t} n={110} box={[-3, 3, -6, 1.5]} /></group>
      {children}
    </group>
  );
};

// ---------- 2. the harbour quay ----------
const concreteTex = () => canvasTex('ep24-concrete', 128, 128, (g) => {
  g.fillStyle = '#9C9A94'; g.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 700; i++) { g.fillStyle = i % 2 ? 'rgba(60,60,60,.12)' : 'rgba(255,255,255,.1)'; g.fillRect((i * 29) % 128, (i * 71) % 128, 2, 2); }
  g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 0, 128, 2); g.fillRect(0, 0, 2, 128);
}, [10, 10]);
const tagTex = (s: string) => textTexture(`ep24-tag-${s}`, { w: 256, h: 96, bg: '#FFD400', lines: [{ text: s, x: 128, y: 50, size: 56, color: '#111', weight: 900 }], border: '#111' });
const boardTex = (k: string) => textTexture(`ep24-board-${k}`, {
  w: 512, h: 320, bg: '#121418',
  lines: [{ text: 'GAS PRICE', x: 256, y: 72, size: 58, color: '#FFD43B', weight: 800, font: 'JetBrains Mono' },
    { text: k, x: 256, y: 205, size: 150, color: k === '×1' ? '#7CF2A8' : '#FF4A4A', weight: 900 }],
});
export const PIPES = [{ x: -0.7, tag: 'N.SEA' }, { x: 0.0, tag: 'NORWAY' }, { x: 0.7, tag: 'SHIPS' }];
/** pull = how far the middle pipe has dragged (metres, along +z towards the camera) */
export const Quay: React.FC<{ sw?: number; t: number; board?: string; flip?: number; pull?: number; children?: React.ReactNode }> = ({ sw = 1, t, board = '×1', flip = 0, pull = 0, children }) => {
  const ct = concreteTex();
  const bob = 0.05 * Math.sin(t * 0.9);
  return (
    <group>
      <Outdoor sw={sw} top="#A7B2BC" fog="#B6BEC6" near={8} far={45} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -2]}><planeGeometry args={[14, 10]} /><M c="#ffffff" map={ct} r={0.95} /></mesh>
      <Bx p={[0, 0.06, -6.9]} s={[14, 0.12, 0.25]} c="#D9B23A" />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.2, -25]}><planeGeometry args={[120, 36]} /><M c={mixC('#4F6470', '#3E4380', sw * 0.6)} r={0.25} m={0.2} /></mesh>
      {/* bollards */}
      {[-3, 3].map((x) => <mesh key={x} position={[x, 0.3, -6.6]}><cylinderGeometry args={[0.18, 0.22, 0.6, 16]} /><M c="#2A2A2E" r={0.5} /></mesh>)}
      {/* the tanker: a long hull side-on, white superstructure, round gas tanks on deck */}
      <group position={[0, -0.6 + bob, -10.5]}>
        <Bx p={[0, 2.0, 0]} s={[22, 4.0, 3]} c="#8E2F2A" />
        <Bx p={[0, 4.05, 0]} s={[22, 0.1, 3]} c="#3A3A40" />
        <Bx p={[8.5, 5.5, 0]} s={[3.2, 3.0, 2.8]} c="#F4F1EA" />
        {[-6, -1.5, 3].map((x) => <mesh key={x} position={[x, 4.9, 0]}><sphereGeometry args={[1.5, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2]} /><M c="#E9E6DF" r={0.5} /></mesh>)}
        <mesh position={[-1.5, 2.3, 1.52]}><planeGeometry args={[6, 0.8]} /><meshBasicMaterial map={textTexture('ep24-lng', { w: 512, h: 96, bg: '#8E2F2A', lines: [{ text: 'LNG', x: 256, y: 50, size: 80, color: '#F4F1EA', weight: 900 }] }) ?? undefined} toneMapped={false} /></mesh>
      </group>
      {/* three fat pipes come up the quay out of the water towards the camera */}
      {PIPES.map((p, i) => {
        const dz = i === 1 ? pull : 0;
        return (
          <group key={p.tag} position={[p.x, 0.22, -3.2 + dz]}>
            <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.2, 0.2, 7, 24]} /><M c={['#3E5A76', '#4F6F3E', '#7A5A2E'][i]} r={0.5} m={0.3} /></mesh>
            <mesh position={[0, 0, 3.5]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.24, 0.24, 0.1, 24]} /><M c="#2A2A2E" m={0.5} r={0.4} /></mesh>
            <group position={[0, 0.34, 1.9]} rotation={[-0.4, 0, 0]}>
              <mesh><planeGeometry args={[0.55, 0.21]} /><meshBasicMaterial map={tagTex(p.tag) ?? undefined} toneMapped={false} /></mesh>
            </group>
          </group>
        );
      })}
      {/* the price board on a post, right of frame: flip 0..1 rotates the panel over */}
      <group position={[1.55, 0, -1.6]} rotation={[0, -0.35, 0]}>
        <Bx p={[0, 1.2, -0.05]} s={[0.1, 2.4, 0.1]} c="#3A3A40" />
        <Bx p={[0, 2.35, 0]} s={[1.3, 0.85, 0.08]} c="#2A2A2E" />
        <group position={[0, 2.35, 0.05]} rotation={[Math.PI * flip, 0, 0]}>
          <mesh rotation={[flip < 0.5 ? 0 : Math.PI, 0, 0]}><planeGeometry args={[1.18, 0.74]} /><meshBasicMaterial map={boardTex(flip < 0.5 ? '×1' : board) ?? undefined} toneMapped={false} side={THREE.DoubleSide} /></mesh>
        </group>
      </group>
      {children}
    </group>
  );
};

// ---------- 3. the Post Office queue ----------
const poWall = () => canvasTex('ep24-pow', 256, 256, (g) => {
  g.fillStyle = '#E8E2D4'; g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#C8102E'; g.fillRect(0, 200, 256, 20);
}, [4, 1]);
const lino = () => canvasTex('ep24-lino', 128, 128, (g) => {
  g.fillStyle = '#B8B2A4'; g.fillRect(0, 0, 128, 128);
  g.fillStyle = '#A8A294'; for (let y = 0; y < 128; y += 32) for (let x = 0; x < 128; x += 32) if ((x + y) % 64 === 0) g.fillRect(x, y, 32, 32);
}, [8, 8]);
const counterSign = () => textTexture('ep24-posign', { w: 512, h: 112, bg: '#C8102E', lines: [{ text: 'POST OFFICE', x: 256, y: 58, size: 70, color: '#FFD400', weight: 900 }] });
const queueSign = () => textTexture('ep24-queue', { w: 256, h: 96, bg: '#1F2F4F', lines: [{ text: 'QUEUE HERE', x: 128, y: 50, size: 40, color: '#FFFFFF', weight: 800 }] });
/** the smart meter display seen on the counter; spin 0..1 = how fast it is counting up */
const meterTex = (v: string) => textTexture(`ep24-smart-${v}`, { w: 320, h: 160, bg: '#0F2A1D', lines: [{ text: 'COST TODAY', x: 160, y: 38, size: 28, color: '#9FC4B0', weight: 700, font: 'JetBrains Mono' }, { text: v, x: 160, y: 108, size: 70, color: '#7CF2A8', weight: 800 }] });
export const SmartMeter: React.FC<{ value: string }> = ({ value }) => (
  <group>
    <Bx p={[0, 0, 0]} s={[0.36, 0.22, 0.05]} c="#E9E6DF" r={0.5} />
    <mesh position={[0, 0.01, 0.026]}><planeGeometry args={[0.3, 0.15]} /><meshBasicMaterial map={meterTex(value) ?? undefined} toneMapped={false} /></mesh>
  </group>
);
export const PostOffice: React.FC<{ sw?: number; steam?: number; lights?: number; meter?: string; children?: React.ReactNode }> = ({ sw = 1, steam = 0.8, lights = 1, meter = '£4.12', children }) => {
  const wl = poWall(), fl = lino(), cs = counterSign(), qs = queueSign();
  return (
    <group>
      <Bg color={mixC('#E7EEF6', '#6D63B8', sw)} />
      <ambientLight intensity={0.55 * lights} color={mixC('#FFF6EA', '#B8B0FF', sw)} />
      <hemisphereLight args={[mixC('#FFF8EC', '#9FB7FF', sw), mixC('#8C7A64', '#4A3F7A', sw), 0.6 * lights]} />
      <directionalLight position={[2.5, 3.2, 3.5]} intensity={1.2 * lights} color={mixC('#FFF1DE', '#C6CCFF', sw)} />
      <directionalLight position={[-2.5, 3, -2]} intensity={0.55 * lights} color={mixC('#FFFFFF', '#8FF0E0', sw)} />
      {/* floor, walls, ceiling */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}><planeGeometry args={[6, 7]} /><M c="#ffffff" map={fl} r={0.7} /></mesh>
      <mesh position={[0, 1.5, -3.0]}><planeGeometry args={[6, 3]} /><M c="#ffffff" map={wl} /></mesh>
      <mesh position={[-2.6, 1.5, 0]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[7, 3]} /><M c="#ffffff" map={wl} /></mesh>
      <mesh position={[2.6, 1.5, 0]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[7, 3]} /><M c="#ffffff" map={wl} /></mesh>
      <mesh position={[0, 3.0, 0]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[6, 7]} /><M c="#F4F2EE" /></mesh>
      {[-1.2, 1.2].map((x) => <mesh key={x} position={[x, 2.98, -0.8]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[1.2, 0.25]} /><M c="#FFFFFF" e="#FFFFFF" ei={0.8 * lights} /></mesh>)}
      {/* the counter along the back with glass screens and the red sign */}
      <Bx p={[0, 0.55, -2.4]} s={[4.6, 1.1, 0.7]} c="#C9B79A" />
      <Bx p={[0, 1.12, -2.25]} s={[4.7, 0.05, 0.9]} c="#8A6A4A" />
      {[-1.5, 0, 1.5].map((x) => (
        <group key={x} position={[x, 1.65, -2.1]}>
          <mesh><planeGeometry args={[1.3, 1.0]} /><M c="#DDEEF6" o={0.25} r={0.1} /></mesh>
          <Bx p={[0, -0.5, 0.01]} s={[1.32, 0.04, 0.04]} c="#9A9AA0" />
          <Bx p={[0.66, 0, 0.01]} s={[0.04, 1.0, 0.04]} c="#9A9AA0" />
        </group>
      ))}
      <mesh position={[0, 2.5, -2.97]}><planeGeometry args={[2.4, 0.52]} /><meshBasicMaterial map={cs ?? undefined} toneMapped={false} /></mesh>
      {/* the clerk's smart-meter display on the counter, facing the queue */}
      <group position={[0.55, 1.28, -1.9]} rotation={[-0.15, -0.2, 0]}><SmartMeter value={meter} /></group>
      {/* queue posts and rope, left side, running towards camera */}
      {[0.2, 1.3, 2.4].map((z) => (
        <group key={z} position={[-0.75, 0, -1.6 + z]}>
          <mesh position={[0, 0.5, 0]}><cylinderGeometry args={[0.03, 0.03, 1.0, 12]} /><M c="#C9A44E" m={0.7} r={0.3} /></mesh>
          <mesh position={[0, 0.02, 0]}><cylinderGeometry args={[0.15, 0.15, 0.04, 20]} /><M c="#C9A44E" m={0.7} r={0.3} /></mesh>
        </group>
      ))}
      <mesh position={[-0.75, 0.9, -0.5]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.015, 0.015, 2.2, 8]} /><M c="#8E1D2A" r={0.8} /></mesh>
      <group position={[-0.75, 1.15, -1.4]}><mesh><planeGeometry args={[0.5, 0.19]} /><meshBasicMaterial map={qs ?? undefined} toneMapped={false} /></mesh></group>
      {/* the window on the right wall, steamed up, a radiator under it */}
      <group position={[2.58, 1.55, -0.4]} rotation={[0, -Math.PI / 2, 0]}>
        <Bx p={[0, 0, 0]} s={[1.6, 1.2, 0.05]} c="#F4F1EA" />
        <mesh position={[0, 0, 0.03]}><planeGeometry args={[1.5, 1.1]} /><M c={mixC('#CFE6FF', '#7FE8DA', sw)} e={mixC('#E8F3FF', '#9FFFF0', sw)} ei={0.7} r={0.2} /></mesh>
        <mesh position={[0, 0, 0.035]}><planeGeometry args={[1.5, 1.1]} /><meshStandardMaterial color="#FFFFFF" transparent opacity={clamp(steam * 0.75)} roughness={1} /></mesh>
        {Array.from({ length: 8 }).map((_, i) => <Bx key={i} p={[-0.5 + i * 0.14, -0.95, 0.08]} s={[0.1, 0.5, 0.06]} c="#F2F0EA" r={0.4} />)}
      </group>
      {/* posters */}
      <mesh position={[-2.58, 1.7, -1.4]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[0.6, 0.85]} /><meshBasicMaterial map={textTexture('ep24-poster', { w: 256, h: 360, bg: '#1F2F4F', lines: [{ text: 'STAMPS', x: 128, y: 120, size: 50, color: '#FFD400', weight: 900 }, { text: 'PARCELS', x: 128, y: 190, size: 46, color: '#FFFFFF', weight: 800 }, { text: 'BILLS', x: 128, y: 255, size: 46, color: '#FFFFFF', weight: 800 }] }) ?? undefined} toneMapped={false} /></mesh>
      {children}
    </group>
  );
};

/** Nan's letter: £1,723 → £2,166 (Ofgem's typical bill from 1 January). Faces +z. */
export const BillLetter: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const t = textTexture('ep24-letter', {
    w: 360, h: 480, bg: '#FBF8F0',
    lines: [
      { text: 'YOUR ENERGY', x: 180, y: 60, size: 38, color: '#1F2F4F', weight: 900 },
      { text: 'from 1 January', x: 180, y: 110, size: 26, color: '#555', weight: 600 },
      { text: '£1,723', x: 180, y: 200, size: 64, color: '#555', weight: 800 },
      { text: '↓', x: 180, y: 268, size: 54, color: '#C8102E', weight: 900 },
      { text: '£2,166', x: 180, y: 350, size: 84, color: '#C8102E', weight: 900 },
      { text: 'a year (typical)', x: 180, y: 420, size: 26, color: '#555', weight: 600 },
    ],
    border: '#1F2F4F',
  });
  return (
    <group scale={s}>
      <mesh><planeGeometry args={[0.21, 0.28]} /><meshBasicMaterial map={t ?? undefined} toneMapped={false} side={THREE.DoubleSide} /></mesh>
    </group>
  );
};

/** Grandad's old brass meter key with a little Union Jack stamped on its bow. Faces +z. */
export const MeterKey: React.FC<{ glow?: number }> = ({ glow = 0 }) => {
  const uj = canvasTex('ep24-ujstamp', 120, 80, (g) => {
    g.fillStyle = '#012169'; g.fillRect(0, 0, 120, 80);
    g.strokeStyle = '#FFFFFF'; g.lineWidth = 14; g.beginPath(); g.moveTo(0, 0); g.lineTo(120, 80); g.moveTo(120, 0); g.lineTo(0, 80); g.stroke();
    g.strokeStyle = '#C8102E'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 0); g.lineTo(120, 80); g.moveTo(120, 0); g.lineTo(0, 80); g.stroke();
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 28, 120, 24); g.fillRect(48, 0, 24, 80);
    g.fillStyle = '#C8102E'; g.fillRect(0, 33, 120, 14); g.fillRect(53, 0, 14, 80);
  });
  return (
    <group>
      <mesh><cylinderGeometry args={[0.045, 0.045, 0.012, 28]} /><M c="#C8A44E" m={0.85} r={0.3} /></mesh>
      <mesh position={[0, 0, -0.1]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.01, 0.01, 0.13, 10]} /><M c="#C8A44E" m={0.85} r={0.3} /></mesh>
      <Bx p={[0.015, 0, -0.15]} s={[0.03, 0.01, 0.03]} c="#C8A44E" />
      <mesh position={[0, 0.0065, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.05, 0.034]} /><M c="#ffffff" map={uj} e="#FFD873" ei={glow} /></mesh>
    </group>
  );
};
export { lerp };

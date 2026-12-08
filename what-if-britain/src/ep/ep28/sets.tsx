// EP28 Stuck at Sea (What the World Wants, Part 4: Christmas shipping). Sets, test build: the container quay by day (the bait),
// the same quay at teatime in the what-if grade (ships anchored to the horizon, a PRESENTS hatch and its queue, a lamppost sign).
// Metres, floor y = 0, the quay edge at z = QUAY.edge, water at y = QUAY.water, the camera mostly looks down -z. No brands.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { textTexture } from '../../kit/text';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC } from '../ep21/sets';
export { Booth, Clipboard } from '../ep21/sets';

type V3 = [number, number, number];
const PI = Math.PI;
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const eio = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };

export const QUAY = { edge: -2.2, water: -1.4 };
export const CRANE = { x: -0.2, z: -0.6, y: 7.0, rope: 3.6 };          // the trolley and rope length
export const CTR = { l: 2.3, h: 0.95, d: 0.95 };                        // the container on the hook (a toy-scale one)
export const MATE_SPOT: V3 = [0.7, 0, 1.0];
export const T_CUT_DEFAULT = 7.63;

/** Where the hanging container is: a lazy swing before the cut, a violent whip out over the water after it. */
export const swingAt = (t: number, tCut: number) => {
  const amp = 0.55 + 0.45 * clamp01(t / 4);
  let ax = 0.3 * amp * Math.sin(1.5 * t), az = 0.2 * amp * Math.sin(1.1 * t + 1);
  if (t >= tCut) {
    const u = eio((t - tCut) / 0.5);
    const ax0 = 0.3 * Math.sin(1.5 * tCut), az0 = 0.2 * Math.sin(1.1 * tCut + 1);
    ax = ax0 * (1 - u); az = az0 + (-0.72 - az0) * u + 0.1 * Math.sin((t - tCut) * 9) * Math.exp(-(t - tCut) * 1.6) * u;
  }
  const p: V3 = [CRANE.x + CRANE.rope * Math.sin(ax), CRANE.y - CRANE.rope * Math.cos(ax) * Math.cos(az), CRANE.z + CRANE.rope * Math.sin(az)];
  return { p, ax, az };
};

// ---------- textures ----------
const concrete = () => canvasTex('ep28-conc', 256, 256, (g) => {
  g.fillStyle = '#B7B3AA'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 700; i++) { g.fillStyle = i % 2 ? 'rgba(0,0,0,.07)' : 'rgba(255,255,255,.08)'; g.fillRect((i * 37) % 256, (i * 61) % 256, 3, 3); }
  g.strokeStyle = '#8F8B82'; g.lineWidth = 3; g.strokeRect(0, 0, 256, 256);
}, [10, 5]);
const corr = (c: string) => canvasTex('ep28-corr' + c, 256, 128, (g) => {
  g.fillStyle = c; g.fillRect(0, 0, 256, 128);
  for (let i = 0; i < 32; i++) { g.fillStyle = i % 2 ? 'rgba(0,0,0,.18)' : 'rgba(255,255,255,.10)'; g.fillRect(i * 8, 0, 4, 128); }
  g.fillStyle = 'rgba(255,255,255,.55)'; g.fillRect(14, 106, 60, 6);
}, [1, 1]);
const SIGN_PRESENTS = () => textTexture('ep28-presents', { w: 512, h: 160, bg: '#B3122A', border: '#FFE9A8', lines: [{ text: 'PRESENTS', x: 256, y: 84, size: 92, color: '#FFFFFF', weight: 900 }] });
const SIGN_ONE = () => textTexture('ep28-oneper', { w: 512, h: 220, bg: '#1A1C22', border: '#F2C230', lines: [{ text: '1 PER FAMILY', x: 256, y: 116, size: 70, color: '#FFD43B', weight: 900 }] });

export const CONTAINER_COLOURS = ['#C8372D', '#2F6DB5', '#E0A92C', '#2E8B57', '#7A4FA0', '#D9662B', '#3AA0A8'];

/** A toy-scale container, centred on its origin; doors on the +x end open by `door` (0..1.9 rad). */
export const Container: React.FC<{ c?: string; door?: number; s?: number }> = ({ c = '#C8372D', door = 0, s = 1 }) => {
  const tx = corr(c);
  return (
    <group scale={s}>
      <mesh><boxGeometry args={[CTR.l, CTR.h, CTR.d]} /><M c="#ffffff" map={tx} r={0.6} m={0.2} /></mesh>
      {door > 0 ? (
        <>
          <mesh position={[CTR.l / 2 - 0.02, 0, 0]}><boxGeometry args={[0.04, CTR.h * 0.94, CTR.d * 0.94]} /><M c="#2A2118" r={1} /></mesh>
          {[1, -1].map((sd) => (
            <group key={sd} position={[CTR.l / 2, 0, sd * CTR.d / 2]} rotation={[0, sd * door, 0]}>
              <mesh position={[0.0, 0, -sd * CTR.d / 4]}><boxGeometry args={[0.05, CTR.h * 0.97, CTR.d / 2]} /><M c="#ffffff" map={tx} r={0.6} m={0.2} /></mesh>
            </group>
          ))}
        </>
      ) : null}
    </group>
  );
};

/** One present, deterministic colours. */
export const Present: React.FC<{ i: number; s?: number }> = ({ i, s = 0.3 }) => {
  const c = ['#E8344A', '#2F9E6A', '#F2C230', '#3C7BE0', '#B45AD0', '#FF8A3D'][i % 6];
  const rb = ['#FFE9A8', '#FFFFFF', '#C8102E'][i % 3];
  return (
    <group scale={s}>
      <mesh><boxGeometry args={[1, 0.8, 0.9]} /><M c={c} r={0.6} /></mesh>
      <mesh><boxGeometry args={[1.02, 0.82, 0.14]} /><M c={rb} r={0.5} /></mesh>
      <mesh><boxGeometry args={[0.14, 0.82, 0.92]} /><M c={rb} r={0.5} /></mesh>
    </group>
  );
};

/** The avalanche: presents burst from the container door and rain down on a spot. Deterministic in t. */
export const Avalanche: React.FC<{ t: number; t0: number; tCut: number; n?: number }> = ({ t, t0, tCut, n = 34 }) => {
  if (t < t0) return null;
  return (
    <group>
      {Array.from({ length: n }).map((_, i) => {
        const r = (k: number) => { const x = Math.sin((i + 1) * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
        const tr = t0 + i * 0.025;
        if (t < tr) return null;
        const rel = swingAt(tr, tCut).p;
        const from: V3 = [rel[0] + 1.05, rel[1] - 0.1, rel[2]];
        const to: V3 = [MATE_SPOT[0] + (r(1) - 0.5) * 1.6, 0.12 + 0.2 * Math.floor(r(2) * 3) * (r(3) > 0.55 ? 1 : 0), MATE_SPOT[2] + (r(4) - 0.5) * 1.4];
        const u = clamp01((t - tr) / (0.65 + 0.2 * r(5)));
        const p: V3 = [from[0] + (to[0] - from[0]) * u, from[1] + (to[1] - from[1]) * u * u + 0.5 * Math.sin(u * PI) * (1 - u), from[2] + (to[2] - from[2]) * u];
        return <group key={i} position={p} rotation={[u * 5 * r(6), u * 6 * r(7), u * 4 * r(8)]}><Present i={i} s={0.26 + 0.1 * r(9)} /></group>;
      })}
    </group>
  );
};

export const Splash: React.FC<{ t: number; t0: number; at: V3 }> = ({ t, t0, at }) => {
  const u = (t - t0) / 1.0;
  if (u < 0 || u > 1) return null;
  return (
    <group position={at}>
      {Array.from({ length: 16 }).map((_, i) => {
        const a = (i / 16) * 2 * PI, sp = 0.5 + 0.35 * ((i * 7) % 5) / 4;
        return <mesh key={i} position={[Math.cos(a) * sp * u, 1.6 * u * (1 - u) * 2.2 * (0.6 + 0.4 * ((i * 3) % 4) / 3), Math.sin(a) * sp * u]}><sphereGeometry args={[0.1 * (1 - 0.5 * u), 8, 6]} /><M c="#EAF6FF" r={0.3} o={1 - u * 0.6} /></mesh>;
      })}
      <mesh position={[0, 0.02, 0]} rotation={[-PI / 2, 0, 0]}><ringGeometry args={[0.3 + 1.6 * u, 0.38 + 1.7 * u, 28]} /><meshBasicMaterial color="#EAF6FF" transparent opacity={0.8 * (1 - u)} /></mesh>
    </group>
  );
};

/** A ship at anchor on the horizon: hull, bridge, a deck full of containers. */
const Ship: React.FC<{ x: number; z: number; k: number; lit: number }> = ({ x, z, k, lit }) => (
  <group position={[x, QUAY.water, z]} rotation={[0, (k % 3 - 1) * 0.12, 0]} scale={1.5 + 0.3 * (k % 3)}>
    <Bx p={[0, 0.35, 0]} s={[8, 0.9, 1.5]} c={['#6B7388', '#8A4A5A', '#4F7596'][k % 3]} r={0.8} />
    <Bx p={[3.1, 1.3, 0]} s={[1.1, 1.2, 1.3]} c="#E9E6DF" />
    <mesh position={[3.1, 1.95, 0]}><sphereGeometry args={[0.07, 8, 6]} /><M c="#FFF1C8" e="#FFD27A" ei={3 * lit} /></mesh>
    {[-2.8, -1.7, -0.6, 0.5, 1.6].map((cx, i) => [0, 1, 2].slice(0, 1 + ((i + k) % 3)).map((cy) => (
      <Bx key={`${i}-${cy}`} p={[cx, 1.05 + cy * 0.4, 0]} s={[0.95, 0.38, 1.1]} c={CONTAINER_COLOURS[(i + cy + k) % 7]} r={0.7} />
    )))}
  </group>
);

export const Quay: React.FC<{
  t?: number; dusk?: number; sw?: number; ships?: number; hatch?: boolean; stacks?: number; waves?: boolean; children?: React.ReactNode;
}> = ({ t = 0, dusk = 0, sw = 0, ships = 0, hatch = false, stacks = 1, waves = false, children }) => {
  const sky = mixC(mixC('#7FC6FF', '#E8A27A', dusk), '#4E4890', sw);
  const water = mixC(mixC('#2C86C4', '#2A3A66', dusk), '#2B2B6A', sw);
  const dim = 1 + 0.15 * dusk;
  const cn = concrete();
  return (
    <group>
      <Bg color={sky} fog={[sky, 40, 150]} />
      <ambientLight intensity={(0.62 - 0.12 * dusk) * dim} color={mixC('#FFF4E4', '#B8B0FF', sw)} />
      <hemisphereLight args={[mixC('#DCEBFF', '#9FB7FF', sw), mixC('#8A7A66', '#4A3F7A', sw), 0.8 * dim]} />
      <directionalLight position={[5, 8, 6]} intensity={(1.7 - 0.8 * dusk) * dim} color={mixC(mixC('#FFF6E4', '#FFB070', dusk), '#C6CCFF', sw)} />
      <directionalLight position={[-4, 4, -5]} intensity={0.5} color={mixC('#FFFFFF', '#8FF0E0', sw)} />
      {/* the quay deck, its wall, and the harbour */}
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, 4]}><planeGeometry args={[40, 12.4]} /><M c="#ffffff" map={cn} r={0.9} /></mesh>
      <Bx p={[0, QUAY.water / 2, QUAY.edge]} s={[40, -QUAY.water, 0.4]} c="#7C7A74" r={0.9} />
      <Bx p={[0, 0.03, QUAY.edge + 0.25]} s={[40, 0.02, 0.14]} c="#F2C230" />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, QUAY.water - (waves ? 0.6 : 0), -90]}><planeGeometry args={[400, 200]} /><M c={water} r={0.25} m={0.3} /></mesh>
      {waves ? <Waves t={t} /> : null}
      {/* bollards along the edge */}
      {[-3.4, -1.6, 2.4].map((bx, i) => <mesh key={i} position={[bx, 0.22, QUAY.edge + 0.55]}><cylinderGeometry args={[0.16, 0.2, 0.44, 14]} /><M c="#2A2D33" r={0.6} /></mesh>)}
      {/* the crane: a tower on the right, a boom across the top, a trolley, the rope drawn by the child */}
      <Bx p={[4.4, CRANE.y / 2, CRANE.z]} s={[0.5, CRANE.y, 0.5]} c="#E0A92C" r={0.6} />
      <Bx p={[4.4 + 0.0, 1.2, CRANE.z + 1.0]} s={[0.12, 2.4, 0.12]} c="#E0A92C" />
      <Bx p={[4.4, 0.2, CRANE.z]} s={[1.2, 0.4, 1.2]} c="#7A7A80" />
      <Bx p={[0.9, CRANE.y + 0.25, CRANE.z]} s={[8.6, 0.36, 0.4]} c="#E0A92C" r={0.6} />
      <Bx p={[CRANE.x, CRANE.y - 0.05, CRANE.z]} s={[0.6, 0.3, 0.6]} c="#2A2D33" />
      {/* container stacks framing both sides */}
      {stacks > 0 ? [[-5.6, 0], [-5.6, 1], [-5.6, 2], [-3.9, 0], [-3.9, 1], [5.8, 0], [5.8, 1], [5.8, 2], [7.5, 0], [7.5, 1]].map(([sx, sy], i) => (
        <group key={i} position={[sx, CTR.h / 2 + sy * CTR.h, 0.4 + (i % 3) * 0.1]} rotation={[0, PI / 2, 0]}><Container c={CONTAINER_COLOURS[(i * 3 + sy) % 7]} /></group>
      )) : null}
      {/* the what-if: ships anchored all the way to the horizon, the PRESENTS hatch, the queue, the lamppost sign */}
      {ships > 0 ? Array.from({ length: 12 }).map((_, i) => (
        <Ship key={i} x={-24 + i * 4.4} z={-11 - (i % 5) * 6.5} k={i} lit={ships} />
      )) : null}
      {hatch ? (
        <group>
          <group position={[3.5, 0, 0.9]}>
            <Bx p={[0, 1.0, 0]} s={[1.5, 2.0, 1.1]} c="#F2EEE6" />
            <Bx p={[0, 1.15, 0.56]} s={[0.9, 0.45, 0.04]} c="#1A1A1E" />
            <Bx p={[0, 1.0, 0.62]} s={[1.1, 0.06, 0.2]} c="#8E8A82" />
            <mesh position={[0, 2.25, 0.05]}><planeGeometry args={[1.6, 0.5]} /><meshBasicMaterial map={SIGN_PRESENTS() ?? undefined} toneMapped={false} /></mesh>
            <pointLight position={[0, 1.4, 1.2]} color="#FFC98A" intensity={5} distance={4} decay={1.5} />
          </group>
          {Array.from({ length: 6 }).map((_, i) => (
            <group key={i} position={[3.5 + 0.0, 0, 1.9 + i * 0.6]}>
              <mesh position={[-0.5, 0.45, 0]}><cylinderGeometry args={[0.04, 0.04, 0.9, 8]} /><M c="#2A2D33" /></mesh>
              <mesh position={[0.5, 0.45, 0]}><cylinderGeometry args={[0.04, 0.04, 0.9, 8]} /><M c="#2A2D33" /></mesh>
              {i < 5 ? <Bx p={[-0.5, 0.78, 0.3]} s={[0.02, 0.06, 0.6]} c="#E8344A" /> : null}
              {i < 5 ? <Bx p={[0.5, 0.78, 0.3]} s={[0.02, 0.06, 0.6]} c="#E8344A" /> : null}
            </group>
          ))}
          <group position={[-3.2, 0, 1.2]}>
            <Bx p={[0, 2.0, 0]} s={[0.1, 4.0, 0.1]} c="#2A2D33" />
            <mesh position={[0, 3.4, 0.07]}><planeGeometry args={[1.5, 0.64]} /><meshBasicMaterial map={SIGN_ONE() ?? undefined} toneMapped={false} /></mesh>
            <mesh position={[0, 4.05, 0]}><sphereGeometry args={[0.12, 12, 10]} /><M c="#FFF1C8" e="#FFD27A" ei={1.2} /></mesh>
          </group>
        </group>
      ) : null}
      {children}
    </group>
  );
};


// ================= the open sea (the bait): rolling waves, a speedboat, a buoy =================
/** Wave height (m, above QUAY.water) at a point: big rollers offshore, calmer inside the harbour. Rolls towards +z. */
export const waveAmp = (z: number) => 0.22 + 1.25 * clamp01((-z - 13) / 14);
export const waveH = (x: number, z: number, t: number) =>
  waveAmp(z) * (0.6 * Math.sin(0.5 * z - 2.4 * t + 0.3 * Math.sin(0.2 * x)) + 0.28 * Math.sin(0.95 * z + 0.4 * x - 3.3 * t) + 0.14 * Math.sin(1.8 * z - 0.9 * x - 4.6 * t));

const C_DEEP = new THREE.Color('#145E96'), C_MID = new THREE.Color('#2A93CF'), C_FOAM = new THREE.Color('#F2FAFF');
export const Waves: React.FC<{ t: number }> = ({ t }) => {
  const { geo, base } = useMemo(() => {
    const g = new THREE.PlaneGeometry(80, 88, 150, 170);
    g.rotateX(-PI / 2); g.translate(0, 0, -46.2);
    const n = g.attributes.position.count;
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    return { geo: g, base: Float32Array.from(g.attributes.position.array as Float32Array) };
  }, []);
  const pos = geo.attributes.position.array as Float32Array, col = geo.attributes.color.array as Float32Array;
  const c = new THREE.Color();
  for (let i = 0; i < pos.length; i += 3) {
    const x = base[i], z = base[i + 2], h = waveH(x, z, t), a = waveAmp(z);
    pos[i + 1] = h;
    const k = h / a;                                        // -1..1
    if (k > 0.55) c.copy(C_MID).lerp(C_FOAM, clamp01((k - 0.55) / 0.3));
    else c.copy(C_DEEP).lerp(C_MID, clamp01((k + 0.8) / 1.35));
    col[i] = c.r; col[i + 1] = c.g; col[i + 2] = c.b;
  }
  geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true;
  geo.computeVertexNormals();
  return <mesh geometry={geo} position={[0, QUAY.water, 0]}><meshStandardMaterial vertexColors flatShading roughness={0.3} metalness={0.1} /></mesh>;
};

/** The speedboat, bow towards +z, deck at y = BOAT.deck. Presents strapped at the stern (`keep` = how many are still aboard). */
export const BOAT = { deck: 0.35, len: 4.4, wheel: [0, 1.12, 0.32] as V3, stand: [0, 0.35, -0.32] as V3, stern: [0, 0.35, -1.45] as V3 };
export const Speedboat: React.FC<{ keep?: number; t?: number; throttle?: number }> = ({ keep = 6, t = 0, throttle = 1 }) => (
  <group>
    <Bx p={[0, 0.1, -0.4]} s={[1.7, 0.5, 3.2]} c="#F4F1EA" r={0.4} />
    <Bx p={[0, -0.12, -0.4]} s={[1.6, 0.1, 3.2]} c="#C8102E" r={0.5} />
    <Bx p={[0, 0.28, -0.4]} s={[1.72, 0.08, 3.22]} c="#1F3A5F" r={0.5} />
    <group position={[0, 0.1, 1.15]} rotation={[0, PI / 4, 0]} scale={[1, 1, 1]}><Bx p={[0, 0, 0]} s={[1.2, 0.5, 1.2]} c="#F4F1EA" r={0.4} /></group>
    <group position={[0, 0.28, 1.15]} rotation={[0, PI / 4, 0]}><Bx p={[0, 0, 0]} s={[1.22, 0.08, 1.22]} c="#1F3A5F" r={0.5} /></group>
    {/* deck, console, windscreen, wheel */}
    <Bx p={[0, BOAT.deck + 0.01, -0.4]} s={[1.5, 0.02, 3.0]} c="#C9B48A" r={0.9} />
    <Bx p={[0, 0.7, 0.55]} s={[1.1, 0.7, 0.4]} c="#F4F1EA" r={0.5} />
    <mesh position={[0, 1.22, 0.72]} rotation={[-0.5, 0, 0]}><planeGeometry args={[1.1, 0.5]} /><meshStandardMaterial color="#BFE6FF" transparent opacity={0.45} roughness={0.1} side={THREE.DoubleSide} /></mesh>
    <mesh position={BOAT.wheel} rotation={[-0.75, 0, t * 0 + Math.sin(t * 7) * 0.6]}><torusGeometry args={[0.17, 0.025, 8, 20]} /><meshStandardMaterial color="#1A1A1E" /></mesh>
    <Bx p={[0, 1.05, 0.45]} s={[0.05, 0.05, 0.2]} c="#1A1A1E" />
    {/* the outboard */}
    <Bx p={[0, 0.55, -2.1]} s={[0.4, 0.6, 0.35]} c="#2A2D33" r={0.5} />
    <Bx p={[0, 0.05, -2.15]} s={[0.12, 0.6, 0.12]} c="#2A2D33" />
    <mesh position={[0, -0.2, -2.25]} rotation={[0, 0, t * 40 * throttle]}><boxGeometry args={[0.35, 0.05, 0.02]} /><meshStandardMaterial color="#9A9A9A" /></mesh>
    {/* presents strapped at the stern */}
    {Array.from({ length: keep }).map((_, i) => (
      <group key={i} position={[(i % 2 ? 0.28 : -0.28), BOAT.deck + 0.14 + Math.floor(i / 2) * 0.27, -1.45 + 0.05 * Math.sin(t * 9 + i)]} rotation={[0, 0.2 * (i % 3), 0.06 * Math.sin(t * 11 + i)]}><Present i={i} s={0.3} /></group>
    ))}
    <Bx p={[0, BOAT.deck + 0.42, -1.45]} s={[0.9, 0.02, 0.03]} c="#E0A92C" />
  </group>
);

export const Buoy: React.FC<{ hit?: number }> = ({ hit = 0 }) => (
  <group rotation={[0.6 * hit, 0, 0.3 * hit]}>
    <mesh position={[0, 0.25, 0]}><sphereGeometry args={[0.45, 16, 12]} /><M c="#E8344A" r={0.5} /></mesh>
    <mesh position={[0, 0.85, 0]}><coneGeometry args={[0.25, 0.7, 12]} /><M c="#E8344A" r={0.5} /></mesh>
    <mesh position={[0, 0.5, 0]}><cylinderGeometry args={[0.47, 0.47, 0.12, 16]} /><M c="#F4F1EA" r={0.5} /></mesh>
  </group>
);

/** White spray: bursts of droplets thrown up at given world points and times, falling under gravity. */
export const Spray: React.FC<{ t: number; bursts: { t: number; p: V3; n?: number; v?: number; dir?: V3 }[] }> = ({ t, bursts }) => (
  <group>
    {bursts.map((b, j) => {
      const u = t - b.t;
      if (u < 0 || u > 0.9) return null;
      const n = b.n ?? 14, v = b.v ?? 4, d = b.dir ?? [0, 0, 0];
      return Array.from({ length: n }).map((_, i) => {
        const r = (k: number) => { const x = Math.sin((i + 1) * 12.9898 + (j + 1) * 7.1 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
        const a = r(1) * 2 * PI, up = v * (0.6 + 0.6 * r(2)), out = v * 0.45 * (0.4 + r(3));
        const p: V3 = [b.p[0] + (Math.cos(a) * out + d[0]) * u, b.p[1] + up * u - 4.9 * u * u, b.p[2] + (Math.sin(a) * out + d[2]) * u];
        return <mesh key={`${j}-${i}`} position={p}><sphereGeometry args={[0.03 + 0.05 * r(4) * (1 - u), 6, 5]} /><meshBasicMaterial color="#FFFFFF" transparent opacity={0.95 * (1 - u)} /></mesh>;
      });
    })}
  </group>
);

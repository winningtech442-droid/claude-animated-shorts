// EP25 The Present That Never Came: the sets for the cold open (v3: built for the story, retired after it).
// Metres, floor y = 0, the camera mostly looks down -z.
// A Christmas market on a rainy high street: wet cobbles, a row of shops behind, fairy lights strung across, a few
// stalls. The hero stall ("BARGAIN TELLY £200") stands on the right with its hatch facing -x, towards Alfie.
// After the switch every stall is a flat cardboard front propped on a stick, with nothing behind it.
// The Booth is reused from EP21 (the only set that repeats).
import React from 'react';
import * as THREE from 'three';
import { Look } from '../../cast/Person';
import { textTexture } from '../../kit/text';
import { lerp, clamp } from '../kit3';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC } from '../ep21/sets';

type V3 = [number, number, number];
export { Booth, Clipboard, Mug, FallingNote } from '../ep21/sets';
export { Note } from '../../props';

// ---------- the guest ----------
/** The Seller: tall and lanky, sheepskin coat, slicked hair, a too-white grin. */
export const SELLER: Look = {
  name: 'Seller', skin: '#E9BE9C', skinShade: '#D4A684', hair: '#141210', hairStyle: 'quiff', eyes: '#2C2A26',
  jacket: '#8A5A34', jacketTrim: '#F1E6CF', top: '#1B1B1E', legs: '#2A2A30', shoes: '#3A2618', sole: '#1E140C',
  height: 1.97, build: 0.86, collar: 'suit', legLen: 1.16, armLen: 1.12, limbs: 0.85, head: 0.95,
};

// the hero stall: its hatch opening faces -x; FRONT is the x of its front face, z its centre
export const STALL = { front: 0.85, z: -0.95, depth: 0.85, width: 1.5, counter: 1.0, top: 1.9, roof: 2.4 };

// ---------- textures ----------
const cobbles = () => canvasTex('ep25-cobbles', 256, 256, (g) => {
  g.fillStyle = '#3E3D40'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 6; x++) {
    const ox = (y % 2) * 21, sh = 70 + ((x * 31 + y * 17) % 30);
    g.fillStyle = `rgb(${sh},${sh - 2},${sh + 4})`;
    g.beginPath(); g.ellipse(x * 43 + ox + 20, y * 32 + 16, 19, 13, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = 'rgba(255,255,255,.10)'; g.beginPath(); g.ellipse(x * 43 + ox + 15, y * 32 + 11, 8, 4, 0, 0, Math.PI * 2); g.fill();
  }
}, [6, 8]);
const stripeTex = (a: string, b: string, key: string) => canvasTex(key, 256, 64, (g) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? b : a; g.fillRect(i * 32, 0, 32, 64); }
  g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(0, 56, 256, 8);
});
const signTex = () => textTexture('ep25-sign', {
  w: 640, h: 260, bg: '#14213D', border: '#FFD43B',
  lines: [
    { text: 'BARGAIN TELLY', x: 320, y: 70, size: 76, color: '#FFFFFF', weight: 900 },
    { text: '£200', x: 320, y: 158, size: 96, color: '#FFD43B', weight: 900 },
    { text: '★★★★★', x: 320, y: 228, size: 52, color: '#FFD43B', weight: 900 },
  ],
});
const cardTex = (key: string, label: string, colour: string) => canvasTex(key, 256, 320, (g) => {
  // a cardboard sheet with a stall drawn on it in marker: an awning, a counter, a price
  g.fillStyle = '#B98F5E'; g.fillRect(0, 0, 256, 320);
  g.fillStyle = 'rgba(90,60,30,.18)'; for (let x = 0; x < 256; x += 9) g.fillRect(x, 0, 3, 320);
  g.lineWidth = 6; g.strokeStyle = '#2A1E14'; g.lineJoin = 'round';
  for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? '#F2EAD8' : colour; g.beginPath(); g.moveTo(18 + i * 37, 40); g.lineTo(55 + i * 37, 40); g.lineTo(55 + i * 37, 90); g.lineTo(18 + i * 37, 90); g.closePath(); g.fill(); g.stroke(); }
  g.strokeRect(30, 120, 196, 150);
  g.fillStyle = '#2A1E14'; g.font = '900 34px Inter'; g.textAlign = 'center'; g.fillText(label, 128, 200);
  g.font = '900 26px Inter'; g.fillText('★★★★★', 128, 245);
  g.strokeStyle = 'rgba(60,40,20,.5)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 300); g.lineTo(256, 296); g.stroke();
});
const shopTex = (key: string, body: string, name: string) => textTexture(key, {
  w: 256, h: 320, bg: body,
  lines: [{ text: name, x: 128, y: 40, size: 34, color: '#F4F1EA', weight: 800 }],
  draw: (g) => {
    g.fillStyle = '#F4F1EA'; g.fillRect(0, 60, 256, 6);
    for (let x = 0; x < 2; x++) { g.fillStyle = '#F7D99A'; g.fillRect(24 + x * 112, 90, 96, 110); g.strokeStyle = '#F4F1EA'; g.lineWidth = 6; g.strokeRect(24 + x * 112, 90, 96, 110); }
    g.fillStyle = '#2B2520'; g.fillRect(96, 220, 64, 100);
  },
});

// ---------- lights: a bright, wet late morning; the switch cools it to violet-teal ----------
const MarketLights: React.FC<{ sw: number }> = ({ sw }) => (
  <>
    <Bg color={mixC('#C9D6E2', '#5E57A8', sw * 0.75)} fog={[mixC('#C9D6E2', '#6D63B8', sw * 0.7), 7, 22]} />
    <hemisphereLight args={[mixC('#EEF3F8', '#A8B4FF', sw), mixC('#5A544C', '#3E3570', sw), 0.9]} />
    <ambientLight intensity={0.35} color={mixC('#FFFFFF', '#C8C0FF', sw)} />
    <directionalLight position={[-3, 6, 5]} intensity={1.2} color={mixC('#FFF1DE', '#C6CCFF', sw)} />
    <directionalLight position={[4, 3, -3]} intensity={0.45} color={mixC('#FFE0B8', '#8FF0E0', sw)} />
  </>
);

// ---------- props ----------
/** A gift-wrapped box (red, gold ribbon). lid 0..1 lifts the lid; it is empty inside. */
export const GiftBox: React.FC<{ s?: number; lid?: number; colour?: string; noLid?: boolean }> = ({ s = 1, lid = 0, colour = '#B3262E', noLid = false }) => (
  <group scale={s}>
    <Bx p={[0, 0.17, 0]} s={[0.42, 0.34, 0.42]} c={colour} r={0.5} />
    <Bx p={[0, 0.17, 0]} s={[0.07, 0.345, 0.425]} c="#E8B93A" r={0.35} />
    <Bx p={[0, 0.17, 0]} s={[0.425, 0.345, 0.07]} c="#E8B93A" r={0.35} />
    {/* the inside: dark and empty */}
    {lid > 0 ? <Bx p={[0, 0.335, 0]} s={[0.4, 0.004, 0.4]} c="#2A0E10" r={1} /> : null}
    {noLid ? null : <group position={[0, 0.35 + 0.25 * lid, -0.1 * lid]} rotation={[-0.9 * lid, 0, 0]}>
      <Bx p={[0, 0, 0]} s={[0.45, 0.05, 0.45]} c={colour} r={0.5} />
      <Bx p={[0, 0, 0]} s={[0.075, 0.055, 0.455]} c="#E8B93A" r={0.35} />
      <Bx p={[0, 0, 0]} s={[0.455, 0.055, 0.075]} c="#E8B93A" r={0.35} />
      {[-1, 1].map((k) => <mesh key={k} position={[0.06 * k, 0.06, 0]} rotation={[0, 0, k * 0.6]} scale={[1, 0.6, 0.5]}><torusGeometry args={[0.06, 0.018, 8, 18]} /><M c="#E8B93A" r={0.35} /></mesh>)}
    </group>}
  </group>
);
/** The gold star off the stall's sign, rolling on its edge. */
export const Star: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const shape = React.useMemo(() => {
    const sh = new THREE.Shape();
    for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.045 : 0.1, a = Math.PI / 2 + (i * Math.PI) / 5; (i ? sh.lineTo : sh.moveTo).call(sh, r * Math.cos(a), r * Math.sin(a)); }
    return sh;
  }, []);
  return <mesh scale={s}><extrudeGeometry args={[shape, { depth: 0.025, bevelEnabled: false }]} /><M c="#F2C230" m={0.6} r={0.3} e="#7A5A00" ei={0.3} /></mesh>;
};

/** Rain: deterministic streaks; u = seconds. */
const Rain: React.FC<{ u: number; n?: number }> = ({ u, n = 70 }) => (
  <group>
    {Array.from({ length: n }).map((_, i) => {
      const r1 = ((i * 7919) % 1000) / 1000, r2 = ((i * 104729) % 1000) / 1000, r3 = ((i * 1299709) % 1000) / 1000;
      const y = 3.2 - ((u * 5.5 + r1 * 3.2) % 3.2);
      return <mesh key={i} position={[lerp(-2.5, 2.5, r2), y, lerp(-4.5, 1.2, r3)]}><boxGeometry args={[0.004, 0.16, 0.004]} /><meshBasicMaterial color="#DCE8F4" transparent opacity={0.45} /></mesh>;
    })}
  </group>
);

/** Fairy lights on a sagging wire across the street at depth z; off 0..1 fizzles them out. */
const FairyLights: React.FC<{ z: number; off?: number; seed?: number }> = ({ z, off = 0, seed = 0 }) => (
  <group>
    {Array.from({ length: 22 }).map((_, i) => {
      const x = -2.6 + i * 0.25, sag = 2.65 - 0.35 * Math.sin((i / 21) * Math.PI);
      const c = ['#FFE08A', '#FF6B6B', '#8FE3FF', '#B7FF8A'][(i + seed) % 4];
      const lit = off > 0 && ((i * 7 + seed) % 10) / 10 < off ? 0 : 1;
      return <mesh key={i} position={[x, sag, z]}><sphereGeometry args={[0.025, 8, 6]} /><meshStandardMaterial color={c} emissive={c} emissiveIntensity={1.6 * lit} toneMapped={false} /></mesh>;
    })}
  </group>
);

/** A plain market stall (left-hand side), facing +x. */
const SideStall: React.FC<{ p: V3; colour: string; ry?: number }> = ({ p, colour, ry = Math.PI / 2 }) => {
  const st = stripeTex(colour, '#F4F1EA', `ep25-stripe-${colour}`);
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <Bx p={[0, 0.5, 0]} s={[1.3, 1.0, 0.7]} c="#6B4A35" />
      <Bx p={[0, 1.02, 0.05]} s={[1.35, 0.04, 0.8]} c="#8A6448" />
      {[-0.62, 0.62].map((x) => <Bx key={x} p={[x, 1.6, 0.3]} s={[0.05, 1.2, 0.05]} c="#3A2A20" />)}
      <mesh position={[0, 2.15, 0.15]} rotation={[-0.35, 0, 0]}><boxGeometry args={[1.45, 0.03, 0.95]} /><M c="#ffffff" map={st} r={0.7} /></mesh>
      {[0, 1, 2, 3, 4].map((i) => <mesh key={i} position={[-0.48 + i * 0.24, 1.12, 0.1]}><sphereGeometry args={[0.08, 12, 10]} /><M c={['#C83C3C', '#E8B93A', '#2E7D4F', '#2F5D9A', '#E8E2CF'][i]} r={0.6} /></mesh>)}
    </group>
  );
};

/** A cardboard stall front: a flat sheet with a stall drawn on it, propped on a stick, nothing behind.
 *  fall 0..1 tips it flat on its back. */
export const CardFront: React.FC<{ p: V3; ry?: number; label: string; colour: string; fall?: number; s?: number }> = ({ p, ry = 0, label, colour, fall = 0, s = 1 }) => {
  const t = cardTex(`ep25-card-${label}-${colour}`, label, colour);
  return (
    <group position={p} rotation={[0, ry, 0]} scale={s}>
      <group rotation={[-fall * Math.PI / 2, 0, 0]}>
        <mesh position={[0, 1.1, 0]}><boxGeometry args={[1.5, 2.2, 0.015]} /><M c="#ffffff" map={t} r={0.95} /></mesh>
      </group>
      {fall < 0.3 ? <Bx p={[0, 0.8, -0.35]} s={[0.03, 1.7, 0.03]} rot={[-0.22, 0, 0]} c="#A07A4E" /> : null}
    </group>
  );
};

// ---------- the market ----------
export const Market: React.FC<{
  sw?: number; hatch?: number; fold?: number; lightsOff?: number; rainU?: number; shake?: number;
  card?: boolean; children?: React.ReactNode;
}> = ({ sw = 0, hatch = 1, fold = 0, lightsOff = 0, rainU = 0, shake = 0, card = false, children }) => {
  const floor = cobbles(), stripes = stripeTex('#C8102E', '#F4F1EA', 'ep25-hero-stripe'), sign = signTex();
  const shops = [['#1F3A5F', 'BAKERY'], ['#7A2E2E', 'BOOKS'], ['#2E5B45', 'CAFE'], ['#5A4A7A', 'GIFTS'], ['#8A5A2E', 'TOYS']] as const;
  const S = STALL;
  const back = S.front + S.depth;
  return (
    <group>
      <MarketLights sw={sw} />
      {/* wet cobbles: a low roughness so the lights glint in them */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -2]}><planeGeometry args={[9, 12]} /><M c={mixC('#FFFFFF', '#C9C2FF', sw * 0.5)} map={floor} r={0.32} m={0.1} /></mesh>
      {/* the shop row across the back */}
      {shops.map(([c, n], i) => {
        const t = shopTex(`ep25-shop-${n}`, c, n);
        return <mesh key={n} position={[-3.2 + i * 1.6, 1.6, -5.6]}><boxGeometry args={[1.58, 3.2, 0.3]} /><M c="#ffffff" map={t} r={0.8} /></mesh>;
      })}
      <FairyLights z={-1.6} off={lightsOff} seed={1} />
      <FairyLights z={-3.4} off={lightsOff} seed={3} />
      {card ? (
        <>
          <CardFront p={[-1.35, 0, -1.4]} ry={Math.PI / 2} label="SCARVES" colour="#2E7D4F" />
          <CardFront p={[-1.3, 0, -3.2]} ry={Math.PI / 2} label="TOYS" colour="#2F5D9A" />
          <CardFront p={[0.6, 0, -3.6]} ry={-0.2} label="PERFUME" colour="#9A3F8E" />
        </>
      ) : (
        <>
          <SideStall p={[-1.6, 0, -1.4]} colour="#2E7D4F" />
          <SideStall p={[-1.6, 0, -3.2]} colour="#2F5D9A" />
          <SideStall p={[0.7, 0, -3.9]} colour="#9A3F8E" ry={0.1} />
        </>
      )}
      {/* the hero stall, pivoting at its front-bottom edge so fold 1 lays it flat towards -x (on top of Alfie) */}
      {!card ? (
        <group position={[S.front, 0, S.z]} rotation={[0.012 * shake, 0, fold * Math.PI / 2 * 0.97]}>
          <group position={[S.depth / 2, 0, 0]}>
            {/* the counter box with its window cut-out (built from four panels) */}
            <Bx p={[0, S.counter / 2, 0]} s={[S.depth, S.counter, S.width]} c="#5E3B26" />
            <Bx p={[-S.depth / 2 + 0.03, S.counter + 0.02, 0]} s={[0.12, 0.04, S.width]} c="#8A6448" />
            <Bx p={[0, (S.top + S.roof) / 2 - 0.1, 0]} s={[S.depth, S.roof - S.top + 0.2, S.width]} c="#5E3B26" />
            {[-1, 1].map((k) => <Bx key={k} p={[0, (S.counter + S.top) / 2, k * (S.width / 2 - 0.05)]} s={[S.depth, S.top - S.counter, 0.1]} c="#5E3B26" />)}
            {/* inside: dark, with a telly box on the back shelf */}
            <Bx p={[S.depth / 2 - 0.04, (S.counter + S.top) / 2, 0]} s={[0.04, S.top - S.counter, S.width - 0.1]} c="#1E140E" />
            <Bx p={[0.18, S.counter + 0.3, 0.1]} s={[0.25, 0.5, 0.75]} c="#B98F5E" />
            {/* the hatch: hinged at the top of the window, swung up and out (1 = open), slams down (0) */}
            <group position={[-S.depth / 2, S.top, 0]} rotation={[0, 0, -hatch * 2.55]}>
              <Bx p={[-0.02, -(S.top - S.counter) / 2, 0]} s={[0.04, S.top - S.counter, S.width - 0.12]} c="#7A4E30" />
              <Bx p={[-0.045, -(S.top - S.counter) / 2, 0]} s={[0.01, 0.06, S.width - 0.3]} c="#C8A44E" />
            </group>
            {/* the striped canopy, sloping out over the hatch */}
            <mesh position={[-0.2, S.roof + 0.08, 0]} rotation={[0, 0, 0.28]}><boxGeometry args={[1.35, 0.03, S.width + 0.2]} /><M c="#ffffff" map={stripes} r={0.7} /></mesh>
            {[-1, 1].map((k) => <Bx key={k} p={[-0.82, S.roof - 0.42, k * (S.width / 2 + 0.05)]} s={[0.04, 0.95, 0.04]} c="#3A2A20" />)}
            {/* the sign on the canopy front */}
            <mesh position={[-0.86, S.roof + 0.42, 0]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[1.3, 0.53]} /><meshStandardMaterial map={sign ?? undefined} emissive="#ffffff" emissiveMap={sign ?? undefined} emissiveIntensity={0.25} /></mesh>
          </group>
        </group>
      ) : null}
      {rainU > 0 ? <Rain u={rainU} /> : null}
      {children}
    </group>
  );
};

/** The flattened stall after the switch: a sheet of cardboard lying on the cobbles where the stall fell, lift 0..1
 *  as Alfie pushes it up and off. */
export const FlatCard: React.FC<{ lift?: number }> = ({ lift = 0 }) => {
  const t = cardTex('ep25-card-hero', 'TELLY £200', '#C8102E');
  return (
    <group position={[STALL.front, 0.02, STALL.z]} rotation={[0, 0, Math.PI / 2 * 0.97 - lift * 1.1]}>
      <mesh position={[0.02, 1.15, 0]} rotation={[0, Math.PI / 2, 0]}><boxGeometry args={[1.5, 2.3, 0.015]} /><M c="#ffffff" map={t} r={0.95} /></mesh>
    </group>
  );
};

export { clamp };

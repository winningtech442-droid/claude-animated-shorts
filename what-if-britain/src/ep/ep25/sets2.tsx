// EP25 act 2 sets: the parcel depot (switched world) and Nan's front room on Christmas morning (the twist turns it
// back to normal daylight). Plus the chase props: a row of cardboard fronts, the Seller's empty coat and badge.
// Metres, floor y = 0, the camera mostly looks down -z. No brand, shop, courier or platform name anywhere.
import React from 'react';
import { Look } from '../../cast/Person';
import { textTexture } from '../../kit/text';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC, RoomLights } from '../ep21/sets';
import { GiftBox } from './sets';

type V3 = [number, number, number];
const PI = Math.PI;

// ---------- the silent guest ----------
/** The Depot Worker: tiny, round, swamped by a huge hi-vis jacket. Never speaks. */
export const DEPOT_WORKER: Look = {
  name: 'Depot Worker', skin: '#C98E6B', skinShade: '#B07A58', hair: '#3A2A1E', hairStyle: 'crop', eyes: '#2C2A26',
  jacket: '#DCEB2E', jacketTrim: '#C9CFD4', top: '#2A2D33', legs: '#30343C', shoes: '#1E1E22', sole: '#0E0E10',
  height: 1.18, build: 1.35, collar: 'hoodie', head: 1.15, legLen: 0.85, armLen: 0.95, limbs: 1.1, belly: 0.4,
};

// ---------- small props ----------
const tagTex = () => textTexture('ep25-tag', {
  w: 384, h: 224, bg: '#F4F1EA', border: '#C8102E',
  lines: [
    { text: '14,000+', x: 192, y: 100, size: 92, color: '#C8102E', weight: 900 },
    { text: 'REPORTS', x: 192, y: 180, size: 56, color: '#1E1E1E', weight: 900 },
  ],
});
/** The tag the Depot Worker hangs on the counter: "14,000+ REPORTS". */
export const ReportsTag: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const t = tagTex();
  return (
    <group scale={s}>
      <mesh position={[0, 0.14, 0]}><torusGeometry args={[0.02, 0.005, 6, 12]} /><M c="#C8A44E" m={0.6} r={0.3} /></mesh>
      <mesh position={[0, 0, 0.003]}><planeGeometry args={[0.42, 0.245]} /><meshStandardMaterial map={t ?? undefined} roughness={0.8} emissive="#ffffff" emissiveMap={t ?? undefined} emissiveIntensity={0.25} /></mesh>
      <Bx p={[0, 0, -0.002]} s={[0.43, 0.255, 0.004]} c="#C8102E" />
    </group>
  );
};
export const Brick: React.FC<{ s?: number }> = ({ s = 1 }) => (
  <group scale={s}>
    <Bx p={[0, 0, 0]} s={[0.22, 0.07, 0.105]} c="#A8472E" r={0.95} />
    <Bx p={[0, 0.036, 0]} s={[0.1, 0.004, 0.05]} c="#7A3020" r={1} />
  </group>
);
const boxTex = (key: string, mark: string, red: boolean) => canvasTex(key, 128, 128, (g) => {
  g.fillStyle = '#B98F5E'; g.fillRect(0, 0, 128, 128);
  g.fillStyle = 'rgba(90,60,30,.25)'; g.fillRect(0, 56, 128, 16);
  if (mark) { g.fillStyle = '#2A1E14'; g.font = '900 34px Inter'; g.textAlign = 'center'; g.fillText(mark, 64, 46); }
  if (red) { g.strokeStyle = '#C8102E'; g.lineWidth = 9; g.beginPath(); g.moveTo(24, 82); g.lineTo(104, 120); g.moveTo(104, 82); g.lineTo(24, 120); g.stroke(); }
});
/** A cardboard parcel box; flaps 0..1 opens the top. */
export const Parcel: React.FC<{ s?: V3; mark?: string; red?: boolean; flaps?: number }> = ({ s = [0.5, 0.4, 0.45], mark = '', red = false, flaps = 0 }) => {
  const t = boxTex(`ep25-box-${mark}-${red}`, mark, red);
  return (
    <group>
      <mesh position={[0, s[1] / 2, 0]}><boxGeometry args={s} /><M c="#ffffff" map={t} r={0.95} /></mesh>
      {flaps > 0 ? (
        <>
          <Bx p={[0, s[1] + 0.001, 0]} s={[s[0] - 0.02, 0.002, s[2] - 0.02]} c="#3A2614" r={1} />
          {[-1, 1].map((k) => (
            <group key={k} position={[k * s[0] / 2, s[1], 0]} rotation={[0, 0, k * flaps * 2.2]}>
              <Bx p={[-k * s[0] / 4, 0, 0]} s={[s[0] / 2, 0.01, s[2]]} c="#A87F50" r={0.95} />
            </group>
          ))}
        </>
      ) : null}
    </group>
  );
};

// a seeded pile of parcels: a mountain sloping up towards the back
const PILE = (() => {
  const out: { p: V3; s: V3; ry: number; mark: string; red: boolean }[] = [];
  let k = 7;
  const r = () => { k = (k * 16807) % 2147483647; return (k % 1000) / 1000; };
  for (let row = 0; row < 7; row++) {
    const n = 9 - row, z = -2.9 + row * 0.18, y0 = row * 0.36;
    for (let i = 0; i < n; i++) {
      const w = 0.4 + r() * 0.25, h = 0.3 + r() * 0.12;
      out.push({ p: [-2.0 + (row * 0.22) + i * 0.5 + r() * 0.08, y0, z - r() * 0.3 - row * 0.12], s: [w, h, 0.4 + r() * 0.2], ry: (r() - 0.5) * 0.5, mark: r() > 0.7 ? 'RETURN' : '', red: r() > 0.6 });
    }
  }
  return out;
})();

// ---------- the parcel depot (switched world: violet-teal, strip lights) ----------
const concrete = () => canvasTex('ep25-concrete', 256, 256, (g) => {
  g.fillStyle = '#6E6A72'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 400; i++) { const v = 90 + ((i * 37) % 40); g.fillStyle = `rgba(${v},${v},${v + 6},.35)`; g.fillRect((i * 97) % 256, (i * 61) % 256, 3, 3); }
  g.strokeStyle = 'rgba(40,40,46,.6)'; g.lineWidth = 3; g.strokeRect(0, 0, 256, 256);
  g.fillStyle = '#E8C23A'; g.fillRect(0, 120, 256, 14);
}, [3, 3]);
const corrugated = () => canvasTex('ep25-corr', 256, 64, (g) => {
  for (let x = 0; x < 256; x += 16) { g.fillStyle = '#5B6470'; g.fillRect(x, 0, 8, 64); g.fillStyle = '#4A525C'; g.fillRect(x + 8, 0, 8, 64); }
}, [6, 1]);
export const DEPOT = { counterX: 1.25, counterZ: -0.9, tagP: [1.05, 1.32, -0.55] as V3 };
export const Depot: React.FC<{ sw?: number; flicker?: number; children?: React.ReactNode }> = ({ sw = 1, flicker = 1, children }) => {
  const fl = concrete(), wall = corrugated();
  return (
    <group>
      <Bg color={mixC('#C8CDD4', '#4E4890', sw * 0.8)} fog={[mixC('#C8CDD4', '#5B53A0', sw * 0.7), 6, 18]} />
      <ambientLight intensity={0.45} color={mixC('#FFFFFF', '#C8C0FF', sw)} />
      <hemisphereLight args={[mixC('#F2F6FF', '#A8B4FF', sw), mixC('#55524C', '#3E3570', sw), 0.8]} />
      <directionalLight position={[-2, 5, 3]} intensity={1.0 * flicker} color={mixC('#F4FBFF', '#C6CCFF', sw)} />
      <directionalLight position={[3, 3, -2]} intensity={0.5} color={mixC('#FFE8C4', '#8FF0E0', sw)} />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, -1.5]}><planeGeometry args={[9, 9]} /><M c="#ffffff" map={fl} r={0.55} /></mesh>
      <mesh position={[0, 2.5, -4.2]}><planeGeometry args={[9, 5]} /><M c="#ffffff" map={wall} r={0.6} m={0.3} /></mesh>
      {[-1, 1].map((k) => <mesh key={k} position={[k * 2.9, 2.5, -1.5]} rotation={[0, -k * PI / 2, 0]}><planeGeometry args={[6, 5]} /><M c="#ffffff" map={wall} r={0.6} m={0.3} /></mesh>)}
      {/* strip lights */}
      {[-1.6, -0.2, 1.2].map((z) => <Bx key={z} p={[0, 3.05, z]} s={[2.4, 0.05, 0.12]} c="#ffffff" e="#EAF6FF" ei={1.6 * flicker} />)}
      {/* the mountain of parcels */}
      {PILE.map((b, i) => <group key={i} position={b.p} rotation={[0, b.ry, 0]}><Parcel s={b.s} mark={b.mark} red={b.red} /></group>)}
      {/* the counter by the door on the right */}
      <Bx p={[DEPOT.counterX, 0.5, DEPOT.counterZ]} s={[0.7, 1.0, 1.4]} c="#3E4A5A" />
      <Bx p={[DEPOT.counterX, 1.02, DEPOT.counterZ]} s={[0.78, 0.04, 1.48]} c="#C9CFD4" r={0.4} />
      <Bx p={[DEPOT.counterX + 0.2, 1.25, -1.9]} s={[1.0, 2.5, 0.08]} c="#2A3240" />
      <Bx p={[DEPOT.counterX + 0.2, 1.25, -1.85]} s={[0.85, 2.3, 0.02]} c={mixC('#E7F0FF', '#8FF0E0', sw)} e={mixC('#F4F8FF', '#8FF0E0', sw)} ei={0.6} />
      {children}
    </group>
  );
};

// ---------- Nan's front room, Christmas morning ----------
const carpet = () => canvasTex('ep25-carpet', 128, 128, (g) => {
  g.fillStyle = '#7A2E3A'; g.fillRect(0, 0, 128, 128);
  g.strokeStyle = '#C9A04A'; g.lineWidth = 4;
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(16 + i * 32, 16 + j * 32, 9, 0, PI * 2); g.stroke(); }
}, [5, 5]);
const paper = () => canvasTex('ep25-wallpaper', 128, 128, (g) => {
  g.fillStyle = '#E9DFC6'; g.fillRect(0, 0, 128, 128);
  g.fillStyle = '#B8C49A';
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.beginPath(); g.ellipse(16 + i * 32 + (j % 2) * 16, 16 + j * 32, 5, 9, 0.5, 0, PI * 2); g.fill(); }
}, [6, 3]);
/** A Christmas tree with baubles and lights; strobe 0..1 scales the lights (the cliffhanger strobes them). */
const Tree: React.FC<{ p: V3; lights?: number }> = ({ p, lights = 1 }) => (
  <group position={p}>
    <Bx p={[0, 0.15, 0]} s={[0.3, 0.3, 0.3]} c="#B3262E" />
    {[0, 1, 2, 3].map((i) => <mesh key={i} position={[0, 0.55 + i * 0.36, 0]}><coneGeometry args={[0.62 - i * 0.13, 0.62, 18]} /><M c="#2E6B3F" r={0.8} /></mesh>)}
    {Array.from({ length: 26 }).map((_, i) => {
      const a = i * 2.4, h = 0.5 + (i / 26) * 1.4, r = 0.55 - (i / 26) * 0.42;
      const c = ['#FFE08A', '#FF6B6B', '#8FE3FF', '#B7FF8A'][i % 4];
      return <mesh key={i} position={[r * Math.cos(a), h, r * Math.sin(a)]}><sphereGeometry args={[i % 3 ? 0.025 : 0.045, 8, 6]} /><meshStandardMaterial color={c} emissive={c} emissiveIntensity={(i % 3 ? 1.8 : 0.3) * lights} toneMapped={false} /></mesh>;
    })}
    <mesh position={[0, 2.0, 0]}><octahedronGeometry args={[0.08]} /><M c="#F2C230" e="#F2C230" ei={0.8 * lights} m={0.5} /></mesh>
  </group>
);
/** Nan's armchair, facing +z. */
const Armchair: React.FC<{ p: V3; ry?: number }> = ({ p, ry = 0 }) => (
  <group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, 0.22, 0]} s={[0.85, 0.44, 0.75]} c="#5E7A6A" r={0.95} />
    <Bx p={[0, 0.5, 0.02]} s={[0.6, 0.14, 0.62]} c="#6E8A7A" r={0.95} />
    <Bx p={[0, 0.85, -0.32]} s={[0.85, 0.95, 0.18]} c="#5E7A6A" r={0.95} />
    {[-1, 1].map((k) => <Bx key={k} p={[k * 0.37, 0.62, 0]} s={[0.14, 0.38, 0.75]} c="#5E7A6A" r={0.95} />)}
    <Bx p={[0, 1.05, -0.2]} s={[0.4, 0.3, 0.06]} c="#F4F1EA" r={1} />
  </group>
);
export const NAN_CHAIR = { x: -0.35, z: -1.35 };
export const FrontRoom: React.FC<{ sw?: number; lights?: number; children?: React.ReactNode }> = ({ sw = 1, lights = 1, children }) => {
  const cp = carpet(), wp = paper();
  return (
    <group>
      <RoomLights sw={sw} />
      <Bg color={mixC('#F4E8D6', '#6D63B8', sw)} />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, -0.5]}><planeGeometry args={[6, 6]} /><M c="#ffffff" map={cp} r={1} /></mesh>
      <mesh position={[0, 1.5, -2.4]}><planeGeometry args={[6, 3]} /><M c="#ffffff" map={wp} r={0.9} /></mesh>
      <mesh position={[-2.2, 1.5, -0.5]} rotation={[0, PI / 2, 0]}><planeGeometry args={[4, 3]} /><M c="#ffffff" map={wp} r={0.9} /></mesh>
      <Bx p={[0, 0.06, -2.38]} s={[6, 0.12, 0.03]} c="#F4F1EA" />
      {/* the window: the daylight that comes back in the twist */}
      <group position={[0.75, 1.55, -2.37]}>
        <Bx p={[0, 0, 0]} s={[1.1, 1.0, 0.05]} c="#F4F1EA" />
        <mesh position={[0, 0, 0.03]}><planeGeometry args={[0.98, 0.88]} /><M c={mixC('#DDEEFF', '#8FF0E0', sw)} e={mixC('#F2F8FF', '#7FE8D8', sw)} ei={1.0} r={0.2} /></mesh>
        <Bx p={[0, 0, 0.045]} s={[0.04, 0.88, 0.02]} c="#F4F1EA" />
        {[-1, 1].map((k) => <Bx key={k} p={[k * 0.62, -0.05, 0.08]} s={[0.22, 1.15, 0.03]} c="#B3262E" r={0.95} />)}
      </group>
      {/* the mantelpiece with cards and a carriage clock */}
      <group position={[-1.2, 0, -2.25]}>
        <Bx p={[0, 0.55, 0]} s={[1.1, 1.1, 0.25]} c="#E9E2D3" />
        <Bx p={[0, 0.4, 0.13]} s={[0.55, 0.55, 0.02]} c="#2A1E1A" />
        <Bx p={[0, 1.12, 0.03]} s={[1.25, 0.05, 0.36]} c="#D8CDB8" />
        {[-0.4, -0.15, 0.25, 0.42].map((x, i) => <Bx key={x} p={[x, 1.24, 0.05]} s={[0.12, 0.18, 0.01]} rot={[0, (i - 1.5) * 0.3, 0]} c={['#C8102E', '#2E6B3F', '#F4F1EA', '#2F5D9A'][i]} />)}
        <Bx p={[0.07, 1.22, 0.04]} s={[0.12, 0.15, 0.08]} c="#C8A44E" r={0.4} />
      </group>
      <Tree p={[1.45, 0, -1.7]} lights={lights} />
      {/* wrapped presents under the tree (all opened, flat paper) */}
      {[[1.05, -1.3, '#2F5D9A'], [1.8, -1.2, '#2E6B3F']].map(([x, z, c]) => <Bx key={String(x)} p={[Number(x), 0.04, Number(z)]} s={[0.4, 0.04, 0.3]} rot={[0, 0.4, 0]} c={String(c)} r={0.9} />)}
      <Armchair p={[NAN_CHAIR.x, 0, NAN_CHAIR.z]} ry={0.25} />
      {/* the side table with a sherry */}
      <group position={[-1.15, 0, -1.0]}>
        <mesh position={[0, 0.55, 0]}><cylinderGeometry args={[0.22, 0.22, 0.03, 24]} /><M c="#7A5232" /></mesh>
        <mesh position={[0, 0.27, 0]}><cylinderGeometry args={[0.03, 0.05, 0.54, 10]} /><M c="#6B4A32" /></mesh>
        <mesh position={[0.05, 0.62, 0]}><cylinderGeometry args={[0.025, 0.015, 0.1, 12]} /><M c="#C9DDE8" o={0.6} r={0.1} /></mesh>
      </group>
      {children}
    </group>
  );
};

// ---------- the chase props ----------
/** The Seller's sheepskin coat with nobody in it. Origin at the collar. */
export const EmptyCoat: React.FC<{ badgeFlip?: number; badgeS?: number }> = ({ badgeFlip = 0, badgeS = 1 }) => (
  <group>
    <Bx p={[0, -0.32, 0]} s={[0.46, 0.62, 0.12]} c="#8A5A34" r={0.95} />
    <Bx p={[0, -0.03, 0.01]} s={[0.5, 0.08, 0.14]} c="#F1E6CF" r={1} />
    {[-1, 1].map((k) => <Bx key={k} p={[k * 0.3, -0.36, 0]} rot={[0, 0, k * 0.25]} s={[0.1, 0.58, 0.1]} c="#8A5A34" r={0.95} />)}
    <group position={[0.12, -0.18, 0.075]} rotation={[0, badgeFlip * PI, 0]}><Badge s={badgeS} /></group>
  </group>
);
const badgeTex = (key: string, txt: string, bg: string, fg: string, size: number) => textTexture(key, { w: 256, h: 128, bg, lines: [{ text: txt, x: 128, y: 80, size, color: fg, weight: 900 }] });
/** The gold badge: "★★★★★" on the front, "PROFILE GONE" on the back. */
export const Badge: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const a = badgeTex('ep25-badge-a', '★★★★★', '#F2C230', '#5A3A00', 52), b = badgeTex('ep25-badge-b', 'PROFILE GONE', '#1E1E1E', '#FF4040', 34);
  return (
    <group scale={s}>
      <mesh position={[0, 0, 0.004]}><planeGeometry args={[0.2, 0.1]} /><meshStandardMaterial map={a ?? undefined} emissive="#ffffff" emissiveMap={a ?? undefined} emissiveIntensity={0.3} /></mesh>
      <mesh position={[0, 0, -0.004]} rotation={[0, PI, 0]}><planeGeometry args={[0.2, 0.1]} /><meshStandardMaterial map={b ?? undefined} emissive="#ffffff" emissiveMap={b ?? undefined} emissiveIntensity={0.3} /></mesh>
    </group>
  );
};
/** Grandad's note: an old folded sheet; open 0..1 unfolds it. */
const noteTex = () => canvasTex('ep25-grandad-note', 256, 192, (g) => {
  g.fillStyle = '#E9D9A8'; g.fillRect(0, 0, 256, 192);
  g.fillStyle = 'rgba(120,90,30,.25)'; g.fillRect(0, 94, 256, 3);
  g.fillStyle = '#2A2418'; g.font = 'italic 700 28px Georgia'; g.textAlign = 'left';
  g.fillText('Alfie.', 22, 46); g.font = 'italic 600 20px Georgia';
  g.fillText('Whatever you do,', 22, 86); g.fillText("don't trust the pi", 22, 120);
  g.strokeStyle = '#2A2418'; g.lineWidth = 2; g.beginPath(); g.moveTo(186, 116); g.lineTo(236, 150); g.stroke();
});
export const GrandadNote: React.FC<{ open?: number; glow?: number }> = ({ open = 1, glow = 0 }) => {
  const t = noteTex();
  return (
    <group scale={[1, Math.max(0.06, open), 1]}>
      <mesh><planeGeometry args={[0.32, 0.24]} /><meshStandardMaterial map={t ?? undefined} roughness={0.9} emissive="#FFD873" emissiveIntensity={0.25 * glow} side={2} /></mesh>
    </group>
  );
};
export { GiftBox };

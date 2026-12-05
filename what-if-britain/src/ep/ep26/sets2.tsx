// EP26 Golden Britain, act 2 sets (v3: built for the story, retired after it). Metres, floor y = 0.
// Scene 3, the high street under the price board: shopfronts down both sides of a cobbled street running along -z, a
//   gantry across the street at z = BOARD.z carrying a departures-style board (GOLD, BREAD, CHIPS, RENT). Arrows only,
//   no prices: nothing unsourced on screen.
// Scene 4, the vault: an endless aisle of shelves stacked with gold bars, fogged into the dark. Unnamed: no bank, no logo.
// Props: Grandad's sovereign (the back carries Alfie's pin, hand-engraved), a little brass balance for the counter.
import React from 'react';
import { Look } from '../../cast/Person';
import { textTexture } from '../../kit/text';
import { Bg } from '../../worlds/kit';
import { M, Bx, canvasTex, mixC } from '../ep21/sets';

type V3 = [number, number, number];
const PI = Math.PI;

// ---------- the silent guest ----------
/** The Vault Guard: enormous, stone-faced, dark uniform. Played at scale ~1.25. */
export const VAULT_GUARD: Look = {
  name: 'Guard', skin: '#9A6A4A', skinShade: '#7E5438', hair: '#1A1410', hairStyle: 'bald', eyes: '#2A2018',
  jacket: '#3A4A6E', jacketTrim: '#C8A44E', top: '#E9E2D3', legs: '#2A3348', shoes: '#0E0E10', sole: '#080808',
  height: 1.95, build: 1.5, collar: 'suit', limbs: 1.25, legLen: 1.0, armLen: 1.0, head: 0.95,
};

// ---------- Scene 3: the high street under the price board ----------
export const BOARD = { y: 3.05, z: -3.4, w: 3.0, h: 1.7 };
export const ROWS = ['GOLD', 'BREAD', 'CHIPS', 'RENT'] as const;
const rowTex = (label: string) => textTexture('ep26-row-' + label, {
  w: 512, h: 128, bg: '#0B0D10',
  lines: [{ text: label, x: 30, y: 66, size: 84, color: '#FFD43B', weight: 900, align: 'left', font: 'JetBrains Mono' }],
});
const cobbles = () => canvasTex('ep26-cobbles', 256, 256, (g) => {
  g.fillStyle = '#3A3A44'; g.fillRect(0, 0, 256, 256);
  for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) {
    const v = 70 + ((i * 31 + j * 17) % 25);
    g.fillStyle = `rgb(${v},${v},${v + 10})`;
    g.fillRect(i * 32 + (j % 2) * 16 + 2, j * 32 + 2, 28, 28);
  }
}, [4, 8]);
/** A red arrow, a flat triangle facing +z; up = true points up. */
const Arrow: React.FC<{ up: boolean; s?: number }> = ({ up, s = 1 }) => (
  <group rotation={[0, 0, up ? PI : 0]} scale={s}>
    <mesh rotation={[PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.14, 0.14, 0.01, 3]} />
      <meshStandardMaterial color="#FF3B3B" emissive="#FF2020" emissiveIntensity={1.3} toneMapped={false} side={2} />
    </mesh>
  </group>
);
// (a 3-segment cylinder turned to face +z points down; a half turn about z points it up)
/** The board. flip[i] 0..1 spins row i once (a departures-board tick); glow pulses the frame. */
export const PriceBoard: React.FC<{ flip?: number[]; glow?: number }> = ({ flip = [], glow = 0 }) => (
  <group position={[0, BOARD.y, BOARD.z]}>
    <Bx p={[0, 0, -0.06]} s={[BOARD.w + 0.12, BOARD.h + 0.12, 0.1]} c="#15171C" e="#FFD43B" ei={0.15 + 0.6 * glow} />
    {ROWS.map((r, i) => {
      const tex = rowTex(r);
      const y = BOARD.h / 2 - 0.24 - i * 0.4;
      return (
        <group key={r} position={[0, y, 0.01]} rotation={[2 * PI * (flip[i] ?? 0), 0, 0]}>
          <mesh position={[-0.35, 0, 0]}><planeGeometry args={[2.1, 0.36]} /><meshBasicMaterial map={tex ?? undefined} toneMapped={false} side={2} /></mesh>
          <group position={[1.05, 0, 0.02]}><Arrow up={r !== 'GOLD'} /></group>
        </group>
      );
    })}
    {/* the gantry legs */}
    {[-1, 1].map((k) => <Bx key={k} p={[k * 2.05, -BOARD.y / 2 + 0.2, -0.06]} s={[0.12, BOARD.y + 0.6, 0.12]} c="#2A2D33" />)}
    <Bx p={[0, BOARD.h / 2 + 0.12, -0.06]} s={[4.2, 0.1, 0.1]} c="#2A2D33" />
  </group>
);
const FRONTS = [
  ['#7A1E2E', '#FFE7B0'], ['#2F5D9A', '#DDEBFF'], ['#2E7D4F', '#E6FFE0'], ['#9A3F8E', '#FFE0F4'], ['#C8102E', '#FFF0C0'],
] as const;
export const PriceStreet: React.FC<{ sw?: number; flip?: number[]; glow?: number; children?: React.ReactNode }> = ({ sw = 1, flip, glow, children }) => {
  const cb = cobbles();
  return (
    <group>
      <Bg color={mixC('#2A3E66', '#4E4890', sw)} fog={[mixC('#2A3E66', '#4E4890', sw), 7, 18]} />
      <ambientLight intensity={0.6} color={mixC('#FFE9D0', '#C8C0FF', sw)} />
      <hemisphereLight args={[mixC('#BFD4FF', '#A8B4FF', sw), mixC('#3A3020', '#3E3570', sw), 0.7]} />
      <directionalLight position={[-2, 5, 4]} intensity={0.9} color={mixC('#FFE8C4', '#C6CCFF', sw)} />
      <pointLight position={[0, BOARD.y - 0.4, BOARD.z + 1.2]} intensity={2.2} distance={6} color="#FFD27A" />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, -4]}><planeGeometry args={[6, 16]} /><M c="#ffffff" map={cb} r={0.8} /></mesh>
      {/* pavements and shopfronts down both sides */}
      {[-1, 1].map((k) => (
        <group key={k}>
          <Bx p={[k * 2.15, 0.06, -4]} s={[0.9, 0.12, 16]} c="#8C8C94" />
          {FRONTS.map(([fc, wc], i) => {
            const z = 0.8 - i * 2.1 - (k > 0 ? 1.0 : 0);
            return (
              <group key={i} position={[k * 2.7, 0, z]} rotation={[0, -k * PI / 2, 0]}>
                <Bx p={[0, 1.9, -0.1]} s={[2.0, 3.8, 0.2]} c={mixC('#C9B79A', '#8A80C8', sw * 0.6)} />
                <Bx p={[0, 2.55, 0.02]} s={[1.9, 0.35, 0.08]} c={fc} />
                <mesh position={[0, 1.25, 0.01]}><planeGeometry args={[1.5, 1.3]} /><M c={wc} e={wc} ei={0.9} r={0.2} /></mesh>
                <Bx p={[0, 0.3, 0.03]} s={[1.6, 0.6, 0.06]} c="#2A2D33" />
              </group>
            );
          })}
        </group>
      ))}
      {/* two street lamps */}
      {[[-1.65, -1.2], [1.65, -5.4]].map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}>
          <Bx p={[0, 1.5, 0]} s={[0.06, 3.0, 0.06]} c="#1E2026" />
          <mesh position={[0, 3.05, 0]}><sphereGeometry args={[0.12, 12, 10]} /><M c="#FFF1C8" e="#FFD27A" ei={2} /></mesh>
        </group>
      ))}
      <PriceBoard flip={flip} glow={glow} />
      {children}
    </group>
  );
};

// ---------- Scene 4: the vault ----------
const barsTex = () => canvasTex('ep26-bars', 256, 64, (g) => {
  g.fillStyle = '#2A1E08'; g.fillRect(0, 0, 256, 64);
  for (let r = 0; r < 2; r++) for (let i = 0; i < 8; i++) {
    const x = i * 32 + (r % 2) * 16, y = r * 32;
    g.fillStyle = '#C9921C'; g.fillRect(x + 2, y + 4, 28, 26);
    g.fillStyle = '#F4CB4A'; g.fillRect(x + 5, y + 7, 22, 16);
    g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(x + 5, y + 7, 22, 3);
  }
}, [20, 1]);
export const VAULT = { aisle: 1.1, len: 22 };
export const Vault: React.FC<{ sw?: number; tick?: number; children?: React.ReactNode }> = ({ sw = 1, tick = 0, children }) => {
  const bt = barsTex();
  return (
    <group>
      <Bg color={mixC('#0E0C14', '#1C1734', sw)} fog={[mixC('#0E0C14', '#1C1734', sw), 4, 15]} />
      <ambientLight intensity={0.45} color={mixC('#FFE2B0', '#C8C0FF', sw)} />
      <hemisphereLight args={[mixC('#FFE8C4', '#B0A8FF', sw), '#14101E', 0.6]} />
      <directionalLight position={[1, 5, 3]} intensity={0.8} color="#FFE2B0" />
      {/* the tick from upstairs: the lights dip */}
      <pointLight position={[0, 2.6, -1]} intensity={2.6 * (1 - 0.6 * tick)} distance={7} color="#FFD27A" />
      <pointLight position={[0, 2.6, -6]} intensity={2.0 * (1 - 0.6 * tick)} distance={7} color="#FFD27A" />
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, 0, -VAULT.len / 2 + 2]}><planeGeometry args={[4, VAULT.len]} /><M c="#4A4650" r={0.35} m={0.2} /></mesh>
      <mesh position={[0, 1.8, -VAULT.len + 2]}><planeGeometry args={[4, 3.6]} /><M c="#1C1A22" /></mesh>
      {/* the way in, behind them: a steel wall with the round vault door standing open */}
      <mesh position={[0, 1.8, 2]} rotation={[0, PI, 0]}><planeGeometry args={[4.4, 3.6]} /><M c="#3A3D44" r={0.5} m={0.3} /></mesh>
      <mesh position={[0, 1.25, 1.98]} rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[1.0, 1.0, 0.02, 40]} /><M c="#101014" /></mesh>
      <group position={[0.95, 1.25, 1.4]} rotation={[0, -0.6, 0]}>
        <mesh rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.98, 0.98, 0.3, 40]} /><M c="#9AA0A6" m={0.8} r={0.3} /></mesh>
        {Array.from({ length: 10 }).map((_, i) => { const a = (i / 10) * 2 * PI; return <mesh key={i} position={[0.8 * Math.cos(a), 0.8 * Math.sin(a), -0.16]} rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[0.06, 0.06, 0.06, 12]} /><M c="#C8CCD0" m={0.9} r={0.2} /></mesh>; })}
        <mesh position={[0, 0, -0.17]}><torusGeometry args={[0.3, 0.035, 8, 24]} /><M c="#C8CCD0" m={0.9} r={0.2} /></mesh>
      </group>
      {/* a cool key light on the Guard's spot, so the big man reads against the dark */}
      <pointLight position={[0.4, 2.7, -0.9]} intensity={2.2} distance={4} color="#D8E4FF" />
      {[-1, 1].map((k) => (
        <group key={k} position={[k * (VAULT.aisle + 0.3), 0, -VAULT.len / 2 + 2]}>
          {[0.25, 0.85, 1.45, 2.05, 2.65].map((y) => (
            <group key={y}>
              <Bx p={[0, y - 0.03, 0]} s={[0.6, 0.04, VAULT.len]} c="#3A3D44" r={0.4} />
              <mesh position={[-k * 0.28, y + 0.13, 0]} rotation={[0, -k * PI / 2, 0]}><planeGeometry args={[VAULT.len, 0.28]} /><M c="#ffffff" map={bt} m={0.6} r={0.3} e="#7A5500" ei={0.35} /></mesh>
            </group>
          ))}
          {/* the uprights */}
          {Array.from({ length: 12 }).map((_, i) => <Bx key={i} p={[-k * 0.28, 1.45, VAULT.len / 2 - i * 2]} s={[0.05, 2.9, 0.05]} c="#2A2D33" />)}
        </group>
      ))}
      {children}
    </group>
  );
};

// ---------- props ----------
const sovTex = (back: boolean) => canvasTex(back ? 'ep26-sov-back' : 'ep26-sov-front', 256, 256, (g) => {
  const grd = g.createRadialGradient(110, 100, 10, 128, 128, 130);
  grd.addColorStop(0, '#FFE58A'); grd.addColorStop(1, '#C8901E');
  g.fillStyle = grd; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = '#8A5A10'; g.lineWidth = 6; g.beginPath(); g.arc(128, 128, 116, 0, 2 * PI); g.stroke();
  g.lineWidth = 2; g.beginPath(); g.arc(128, 128, 104, 0, 2 * PI); g.stroke();
  if (!back) {
    // the face: a laurel wreath and a date, no real coin design
    for (let i = 0; i < 18; i++) { const a = (i / 18) * 2 * PI; g.fillStyle = '#9A6A14'; g.beginPath(); g.ellipse(128 + 88 * Math.cos(a), 128 + 88 * Math.sin(a), 10, 5, a + 0.6, 0, 2 * PI); g.fill(); }
    g.fillStyle = '#7A4A08'; g.font = '900 56px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('1911', 128, 132);
  } else {
    // the back: Alfie's pin, hand-scratched: a circle, the cross and the saltire, in rough engraved strokes
    g.strokeStyle = '#6A3E04'; g.lineCap = 'round';
    g.lineWidth = 5; g.beginPath(); g.arc(128, 128, 62, 0, 2 * PI); g.stroke();
    g.lineWidth = 14; g.beginPath(); g.moveTo(128, 70); g.lineTo(128, 186); g.moveTo(70, 128); g.lineTo(186, 128); g.stroke();
    g.lineWidth = 6; g.beginPath(); g.moveTo(86, 86); g.lineTo(170, 170); g.moveTo(170, 86); g.lineTo(86, 170); g.stroke();
    g.lineWidth = 1.5; g.strokeStyle = 'rgba(90,50,0,.6)';
    for (let i = 0; i < 40; i++) { const a = i * 2.39, r = 70 + (i % 5) * 6; g.beginPath(); g.moveTo(128 + r * Math.cos(a), 128 + r * Math.sin(a)); g.lineTo(128 + (r + 6) * Math.cos(a + 0.05), 128 + (r + 6) * Math.sin(a + 0.05)); g.stroke(); }
  }
});
/** Grandad's sovereign, standing on edge facing +z. turn 0 shows the face, 1 the back (a half turn about y).
 *  s scales it up for the close-ups (a real one is 22 mm). glow lights the engraving. */
export const Sovereign: React.FC<{ s?: number; turn?: number; glow?: number }> = ({ s = 1, turn = 0, glow = 0 }) => {
  const f = sovTex(false), b = sovTex(true);
  const r = 0.011;
  return (
    <group scale={s} rotation={[0, PI * turn, 0]}>
      <mesh rotation={[PI / 2, 0, 0]}><cylinderGeometry args={[r, r, 0.0016, 32]} /><M c="#D9A63A" m={0.85} r={0.25} /></mesh>
      <mesh position={[0, 0, 0.00085]}><circleGeometry args={[r * 0.98, 32]} /><M c="#ffffff" map={f} m={0.6} r={0.3} e="#7A5500" ei={0.15} /></mesh>
      <mesh position={[0, 0, -0.00085]} rotation={[0, PI, 0]}><circleGeometry args={[r * 0.98, 32]} /><M c="#ffffff" map={b} m={0.6} r={0.3} e="#FFB020" ei={0.15 + 1.2 * glow} /></mesh>
      {glow > 0.01 ? <pointLight position={[0, 0, -0.03]} intensity={0.4 * glow} distance={0.4} color="#FFE27A" /> : null}
    </group>
  );
};
/** A small brass balance: base, post, beam, two pans. tip -1..1 tilts the beam. */
export const Scales: React.FC<{ tip?: number }> = ({ tip = 0 }) => (
  <group>
    <Bx p={[0, 0.01, 0]} s={[0.2, 0.02, 0.1]} c="#3A2A1A" />
    <Bx p={[0, 0.12, 0]} s={[0.015, 0.22, 0.015]} c="#C8A44E" r={0.3} />
    <group position={[0, 0.23, 0]} rotation={[0, 0, 0.15 * tip]}>
      <Bx p={[0, 0, 0]} s={[0.24, 0.01, 0.01]} c="#C8A44E" r={0.3} />
      {[-1, 1].map((k) => (
        <group key={k} position={[k * 0.11, -0.06, 0]} rotation={[0, 0, -0.15 * tip]}>
          <Bx p={[0, 0.03, 0]} s={[0.003, 0.06, 0.003]} c="#8A6A2A" />
          <mesh><cylinderGeometry args={[0.04, 0.03, 0.008, 20]} /><M c="#D9B45A" m={0.8} r={0.3} /></mesh>
        </group>
      ))}
    </group>
  </group>
);

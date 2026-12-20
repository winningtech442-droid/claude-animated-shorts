// What If Britain 5 s sample (20 Dec 2026, for approval): an animated 3D chart in the house style.
// "A home cost three and a half years of pay. Now? Seven point six."
// Source: ONS, Housing affordability in England and Wales: 2025 (median house price to median full-time earnings,
// England: 3.5 in 1997, 7.6 in 2025: £300,000 against £39,300).
// The chart is built in the world: each block is one year's pay, dropped onto the pavement as the number is said, so the
// towers ARE the bar chart. A live counter rides on top of each tower. Captions: the centre proposal (1-2 words).
import React from 'react';
import words from '../../episodes/sample/words.json';
import { makeEpisode3, cam, Shot, Actor, prog, lerp } from '../kit3';
import { Street } from '../../worlds/outdoor';
import { textTexture } from '../../kit/text';

const PI = Math.PI;
const W = words as { text: string; start: number; end: number; speaker: string; line: number }[];
const at = (txt: string) => W.find((w) => w.text.replace(/\*/g, '') === txt)!.start;
const T35 = at('3.5'), TNOW = at('Now?'), T76 = at('7.6'), TOTAL = 5.25;
const BW = 0.62, BH = 0.3, NAVY = '#12264D', RED = '#C8102E', CREAM = '#F4EAD5';
const A = { x: -0.88, z: 0.95 }, Bt = { x: 1.08, z: 0.95 };

// one block = one year's pay; `fill` < 1 makes the last part-block (0.5 of a year, 0.6 of a year)
const yearTex = (c: string) => textTexture(`yearblk${c}`, { w: 256, h: 128, bg: c, lines: [{ text: '1 YEAR', x: 128, y: 52, size: 46, color: CREAM, weight: 900 }, { text: 'OF PAY', x: 128, y: 96, size: 30, color: CREAM, weight: 700 }] });
const Block: React.FC<{ y: number; fill: number; c: string; drop: number }> = ({ y, fill, c, drop }) => {
  const h = BH * fill, tex = yearTex(c);
  return (
    <group position={[0, y + h / 2 + drop, 0]}>
      <mesh castShadow><boxGeometry args={[BW, h - 0.012, BW]} /><meshStandardMaterial color={c} roughness={0.55} /></mesh>
      {fill > 0.9 ? <mesh position={[0, 0, BW / 2 + 0.002]}><planeGeometry args={[BW * 0.86, h * 0.8]} /><meshStandardMaterial map={tex} roughness={0.6} /></mesh> : null}
    </group>
  );
};
// a tower: n blocks fall one after another from `t0`, `gap` apart, with a quick ease-in drop and a tiny settle
const Tower: React.FC<{ ts: number; t0: number; gap: number; total: number; c: string; x: number; z: number; label: string; year: string }> = ({ ts, t0, gap, total, c, x, z, label, year }) => {
  const n = Math.ceil(total - 1e-6), blocks = [];
  let top = 0;
  for (let i = 0; i < n; i++) {
    const fill = Math.min(1, total - i), ti = t0 + i * gap; if (ts < ti) break;
    const u = prog(ts, ti, ti + 0.16, 'in'), settle = ts > ti + 0.16 ? 0.025 * Math.exp(-(ts - ti - 0.16) * 18) * Math.sin((ts - ti - 0.16) * 40) : 0;
    blocks.push(<Block key={i} y={i * BH} fill={fill} c={c} drop={(1 - u) * 2.6 + settle} />);
    top = i * BH + BH * fill * u;
  }
  const shown = Math.min(total, Math.max(0, (ts - t0) / gap + 1) * 1) ; const count = ts < t0 ? 0 : Math.min(total, shown);
  const tag = textTexture(`tag${label}${count.toFixed(1)}`, { w: 512, h: 256, bg: c, lines: [{ text: `${count.toFixed(1)}×`, x: 256, y: 112, size: 150, color: '#FFFFFF', weight: 900 }, { text: year, x: 256, y: 214, size: 52, color: CREAM, weight: 800 }] });
  return (
    <group position={[x, 0.1, z]}>
      {blocks}
      {ts >= t0 ? <mesh position={[0, top + 0.36, 0]}><planeGeometry args={[0.78, 0.39]} /><meshBasicMaterial map={tag} toneMapped={false} /></mesh> : null}
      {/* the chart's base line, drawn on the pavement */}
      <mesh position={[0, 0.003, 0]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[BW + 0.3, BW + 0.3]} /><meshBasicMaterial color={c} transparent opacity={0.35} /></mesh>
    </group>
  );
};

// Alfie between the towers: proud at the small one, then his head tips up and up as the big one climbs past him
const alfie: Actor = {
  who: 'lead', seed: 0.4,
  keys: [
    [0, { x: 0.08, z: 1.1, ry: 0, face: 'happy', headTurn: -20, turnY: -0.15, shL: [20, 10], elL: 30, shR: [62, 12], elR: 40, handR: 'open' }],
    [T35, { headTurn: -28, face: 'smug', shR: [75, 10], elR: 15 }],
    [TNOW - 0.2, { headTurn: 0, turnY: 0, face: 'neutral', shR: [12, 8], elR: 20 }],
    [T76, { headTurn: 30, turnY: 0.2, face: 'worried', headNod: -6 }],
    [T76 + 0.7, { headTurn: 34, headNod: -22, face: 'shock', spine: -8, shL: [40, 30], elL: 60, shR: [40, 30], elR: 60 }, 'out'],
    [TOTAL, { headNod: -26, spine: -10 }],
  ],
};
const shotA: Shot = {   // 0 - Now?: medium on Alfie and the 1997 tower, slow push (never held still)
  id: 'a', t0: 0, t1: TNOW - 0.05,
  cam: [[0, cam([-0.4, 1.15, 5.1], [-0.4, 0.78, 1.0], 42)], [TNOW, cam([-0.5, 1.1, 4.6], [-0.42, 0.78, 1.0], 42), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.25} /><Tower ts={c.t} t0={T35} gap={0.17} total={3.5} c={NAVY} x={A.x} z={A.z} label="a" year="1997" /><Tower ts={c.t} t0={99} gap={0.1} total={7.6} c={RED} x={Bt.x} z={Bt.z} label="b" year="2025" /></group>,
  cast: [alfie],
};
const shift = (a: Actor, d: number): Actor => ({ ...a, keys: a.keys.map(([t, p, e]) => [t - d, p, e]) });   // actor keys run on shot time
const shotB: Shot = {   // Now? - end: low, wide, both towers; the 2025 tower stacks fast and out-climbs Alfie
  id: 'b', t0: TNOW - 0.05, t1: TOTAL + 1,
  cam: [[0, cam([0.45, 0.75, 6.4], [0.1, 1.15, 1.0], 55)], [TOTAL - TNOW, cam([0.35, 0.72, 6.0], [0.12, 1.22, 1.0], 55), 'lin']],
  set: (c) => <group><Street t={c.t} night={0.25} /><Tower ts={c.t} t0={T35} gap={0.17} total={3.5} c={NAVY} x={A.x} z={A.z} label="a" year="1997" /><Tower ts={c.t} t0={T76 - 0.15} gap={0.11} total={7.6} c={RED} x={Bt.x} z={Bt.z} label="b" year="2025" /></group>,
  cast: [shift(alfie, TNOW - 0.05)],
};

export const sample = makeEpisode3({ id: 'sample', shots: [shotA, shotB], words: W, total: TOTAL, caps: 'centre' });

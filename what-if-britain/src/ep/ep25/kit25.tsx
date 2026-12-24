// makeEpisode3 (kit3) plus the time-travel spice: the 3D layer runs on sceneTime(t) and is graded (rewind / B&W / FF);
// captions and lip flap run on real t, so they stay in sync with the voice and in colour.
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { ActorView, Shot, Ctx, SPEAKER_COLOUR, Cam, Ease, EASE, clamp, lerp, prog } from '../kit3';
import { CamSync, project, V3 } from '../../tests/ActingTest';
import { PastRange, sceneTime, gradeAt, gradeFilter, gradeShift, TimeFX } from './timeTravel';

type Wd = { text: string; start: number; end: number; speaker: string; line: number };
type Page = { words: number[]; start: number; end: number };
const pagesOf = (W: Wd[], maxWords: number, maxLen: number): Page[] => {
  const pages: Page[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) pages.push({ words: cur, start: W[cur[0]].start, end: W[cur[cur.length - 1]].end }); cur = []; };
  W.forEach((w, i) => {
    if (cur.length) {
      const prev = W[cur[cur.length - 1]];
      const len = cur.map((k) => W[k].text).join(' ').length + 1 + w.text.length;
      if (w.line !== prev.line || cur.length >= maxWords || len > maxLen || /[.?!,:]$/.test(prev.text.replace(/\*/g, ''))) flush();
    }
    cur.push(i);
  });
  flush(); return pages;
};
const camAt = (keys: [number, Cam, Ease?][], t: number): Cam => {
  let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = b[0] === a[0] ? 1 : EASE[b[2] ?? 'io'](clamp((t - a[0]) / (b[0] - a[0])));
  const L = (u: V3, v: V3) => u.map((x, j) => lerp(x, v[j], k)) as V3;
  return { p: L(a[1].p, b[1].p), t: L(a[1].t, b[1].t), fov: lerp(a[1].fov, b[1].fov, k) };
};
const OUTLINE = '-4px 0 0 #000, 4px 0 0 #000, 0 -4px 0 #000, 0 4px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 8px 14px rgba(0,0,0,.55)';
const SPEAKER_OF: Record<string, string> = { lead: 'alfie' };

export const makeEpisodeTT = (cfg: { id: string; shots: Shot[]; words: Wd[]; total: number; pastRanges: PastRange[]; pastLabel?: (t: number) => string | undefined }) => {
  const pages = pagesOf(cfg.words, 2, 11);
  const talkOf = (speaker: string, t: number) => {
    for (const w of cfg.words) {
      if (w.speaker !== speaker || t < w.start || t > w.end) continue;
      const env = clamp((t - w.start) / 0.05) * clamp((w.end - t) / 0.05);
      return env * (0.22 + 0.48 * Math.abs(Math.sin(Math.PI * (t - w.start) / 0.17)));
    }
    return 0;
  };
  const Comp: React.FC = () => {
    const f = useCurrentFrame(); const { fps, width: W, height: H } = useVideoConfig();
    const t = f / fps;
    const st = sceneTime(t, cfg.pastRanges);
    const shot = cfg.shots.find((s) => st >= s.t0 && st < s.t1) ?? (st < cfg.shots[0].t0 ? cfg.shots[0] : cfg.shots[cfg.shots.length - 1]);
    const ts = st - shot.t0;
    let cm = camAt(shot.cam, ts);
    for (const [at, s] of shot.shake ?? []) {
      const fr = Math.round((ts - at) * fps);
      if (fr >= 0 && fr < 8) { const a = s * (1 - fr / 8) * (fr % 2 ? -1 : 1); cm = { ...cm, p: [cm.p[0] + 0.03 * a, cm.p[1] + 0.022 * a, cm.p[2]], t: [cm.t[0] + 0.03 * a, cm.t[1] + 0.02 * a, cm.t[2]] }; }
    }
    const proj = (w: V3) => project(cm, w, W, H) as [number, number];
    const ctx: Ctx = { t: st, ts, sw: 0, cam: cm, proj };
    const g = gradeAt(t, cfg.pastRanges); const [jx, jy] = gradeShift(g, f);
    const page = pages.find((pg, k) => t >= pg.start - 0.04 && t < (pages[k + 1]?.start ?? Infinity) - 0.04 && t < pg.end + 0.35);
    return (
      <AbsoluteFill style={{ background: '#0b0b10' }}>
        <AbsoluteFill style={{ filter: gradeFilter(g, t), transform: `translate(${jx}px, ${jy}px)${g.rw ? ' scale(1.02)' : ''}` }}>
          <ThreeCanvas width={W} height={H} camera={{ position: cm.p, fov: cm.fov, near: 0.03, far: 80 }} onCreated={({ camera }) => camera.lookAt(...cm.t)}>
            <CamSync cam={cm} />
            {shot.set(ctx)}
            {shot.cast.map((a, i) => <ActorView key={a.who + i} a={a} ts={ts} t={st} talk={a.mute ? 0 : talkOf(SPEAKER_OF[a.who] ?? a.who, t)} />)}
          </ThreeCanvas>
        </AbsoluteFill>
        <TimeFX g={g} t={t} f={f} label={cfg.pastLabel?.(t)} />
        {shot.overlay?.({ ...ctx, t: st })}
        {page ? (
          <div style={{ position: 'absolute', left: 40, right: 40, top: H / 2 - 70, textAlign: 'center', filter: `blur(${10 * (1 - prog(t, page.start - 0.04, page.start + 0.12, 'out'))}px)`, opacity: prog(t, page.start - 0.04, page.start + 0.1), transform: `translateY(${24 * (1 - prog(t, page.start - 0.04, page.start + 0.14, 'out'))}px)` }}>
            {page.words.map((wi, k) => {
              const w = cfg.words[wi];
              return <span key={wi} style={{ display: 'inline-block', marginRight: k < page.words.length - 1 ? 22 : 0, fontFamily: 'Inter', fontWeight: 900, fontSize: 120, color: SPEAKER_COLOUR[w.speaker] ?? '#8FE8E4', textShadow: OUTLINE }}>{w.text.replace(/\*/g, '')}</span>;
            })}
          </div>
        ) : null}
      </AbsoluteFill>
    );
  };
  return { Comp, frames: Math.ceil(cfg.total * 30) };
};

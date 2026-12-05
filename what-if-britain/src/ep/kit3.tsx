// v3 episode kit (27 Nov 2026): story scenes built per episode, any cast per shot, whole-body stunts (characters can
// fly, flop and tumble), the timeline switch, captions coloured by speaker. Everything is a pure function of the frame.
// STUDIO-RULES v3: one location per scene, a new angle every ~2 s, captions bold with a black outline in the lower third.
import React from 'react';
import * as THREE from 'three';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { Person, Look } from '../cast/Person';
import { CAST } from '../cast/cast';
import { EASE, clamp, lerp, prog, poseAt, breathe, blink, CamSync, Crack, project, Key, Cam, Ease, V3 } from '../tests/ActingTest';

export type { Key, Cam, Ease, V3 };
export { clamp, lerp, prog, EASE };

// ---------- actors ----------
/** A pose key plus the root transform: position y/z (x is in Pose) and whole-body rotation (radians, applied
 *  innermost rz, then ry, then rx). vis 0 hides the actor (e.g. inside a wardrobe). Fields carry forward from the
 *  previous key, so each key only lists what changes. */
export type Pose3 = Key[1] & { y?: number; z?: number; rx?: number; ry?: number; rz?: number; fz?: number; vis?: number; scale?: number };
// fz: a topple about the world z axis (radians, + tips the head towards -x), applied outside rx/ry/rz, for a side-on fall.
export type Key3 = [number, Pose3, Ease?];
export type Actor = {
  who: string; // cast key in CAST, or a guest
  look?: Look;
  keys: Key3[];
  pin?: (ts: number) => number; // pin glow
  heldL?: (ts: number) => React.ReactNode; heldR?: (ts: number) => React.ReactNode;
  seed?: number; noBreath?: boolean;
  mute?: boolean; // no lip flap (e.g. the speaker's mouth is hidden or the line is a voice in their head)
  // EP26 kinetic test: a constant heel-bounce (amplitude 0..1, by shot time so a fall can switch it off), phased on
  // episode time so it runs straight across cuts; and momentary money shuffles [shot t0, t1].
  bounce?: number | ((ts: number) => number);
  shuffle?: [number, number][];
};

const ROOT = ['y', 'z', 'rx', 'ry', 'rz', 'fz', 'scale'] as const;
const carry = (keys: Key3[]): Key3[] => {
  let acc: Pose3 = {};
  return keys.map(([t, p, e]) => { acc = { ...acc, ...p }; return [t, acc, e] as Key3; });
};
export const actorAt = (a: Actor, ts: number) => {
  const keys = carry(a.keys);
  const body = poseAt(keys as Key[], ts) as any;
  let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= ts) i++;
  const ka = keys[i], kb = keys[Math.min(i + 1, keys.length - 1)];
  const k = kb[0] === ka[0] ? 1 : EASE[kb[2] ?? 'io'](clamp((ts - ka[0]) / (kb[0] - ka[0])));
  const root: Record<string, number> = {};
  for (const n of ROOT) root[n] = lerp((ka[1][n] as number) ?? (n === 'scale' ? 1 : 0), (kb[1][n] as number) ?? (ka[1][n] as number) ?? (n === 'scale' ? 1 : 0), k);
  const vis = (k < 1 ? ka[1].vis : kb[1].vis) ?? 1;
  body.sit = (k < 0.5 ? ka[1].sit : kb[1].sit) ?? false; // poseAt only blends numbers: carry the sit flag across
  return { body: a.noBreath ? body : breathe(body, ts, 3.4, 0.8), root, vis };
};

const BOUNCE_HZ = 2.1; // ~126 bpm: a happy heel-bounce, not a jog
const kinetic = (a: Actor, b0: any, r0: Record<string, number>, ts: number, t: number) => {
  const amp = typeof a.bounce === 'function' ? a.bounce(ts) : a.bounce ?? 0;
  let sh = 0; // shuffle envelope 0..1, eased in and out over 0.15 s
  for (const [s0, s1] of a.shuffle ?? []) sh = Math.max(sh, Math.min(clamp((ts - s0) / 0.15), clamp((s1 - ts) / 0.15)));
  if (!amp && !sh) return { body: b0, root: r0 };
  const body = { ...b0 }, root = { ...r0 };
  const ph = 2 * Math.PI * BOUNCE_HZ * t;
  const dip = (1 - Math.cos(ph)) / 2; // 0 up on the toes .. 1 knees bent
  if (body.sit) {
    root.y += 0.022 * amp * Math.abs(Math.sin(ph / 2)); // a seated bounce on the bench
    body.spine = (body.spine ?? 0) + 3 * amp * dip;
  } else {
    body.crouch = Math.max(body.crouch ?? 0, 0) + 0.13 * amp * dip;
    root.y += 0.028 * amp * (1 - dip);
  }
  body.headNod = (body.headNod ?? 0) + 4 * amp * dip;
  if (sh) { // the money shuffle: shoulders shimmy and he shifts side to side at double time
    const w = Math.sin(2 * ph);
    body.x = (body.x ?? 0) + 0.05 * sh * Math.sin(ph);
    root.fz += 0.05 * sh * Math.sin(ph);
    const shL = (body.shL ?? [0, 0]) as [number, number], shR = (body.shR ?? [0, 0]) as [number, number];
    body.shL = [shL[0] + 12 * sh * w, shL[1]]; body.shR = [shR[0] - 12 * sh * w, shR[1]];
    body.shrug = (body.shrug ?? 0) + 0.4 * sh * Math.max(0, w);
    body.headTilt = (body.headTilt ?? 0) + 7 * sh * Math.sin(ph);
  }
  return { body, root };
};

export const ActorView: React.FC<{ a: Actor; ts: number; t: number; talk?: number }> = ({ a, ts, t, talk = 0 }) => {
  const { body: b0, root: r0, vis } = actorAt(a, ts);
  if (!vis) return null;
  const { body, root } = kinetic(a, b0, r0, ts, t);
  const look = a.look ?? CAST[a.who];
  const f0 = blink(body.faceMix, ts + (a.seed ?? 0), a.seed ?? 0.5);
  const face = talk > 0 ? { ...f0, open: Math.max(f0.open, talk), teeth: Math.max(f0.teeth, 0.5 * talk), width: f0.width * (1 - 0.15 * talk) } : f0;
  return (
    <group position={[body.x ?? 0, root.y, root.z]} rotation={[0, 0, root.fz]}>
      <group rotation={[root.rx, root.ry, root.rz]} scale={root.scale}>
        <Person look={look} face={face} body={body} rotationY={body.turnY ?? 0}
          pinGlow={a.pin ? a.pin(ts) : 0} heldL={a.heldL?.(ts)} heldR={a.heldR?.(ts)} />
      </group>
    </group>
  );
};

// ---------- shots ----------
export type Ctx = { t: number; ts: number; sw: number; cam: Cam; proj: (w: V3) => [number, number] };
export type Shot = {
  id: string; t0: number; t1: number;
  cam: [number, Cam, Ease?][];
  set: (c: Ctx) => React.ReactNode;
  cast: Actor[];
  sw?: number | ((ts: number) => number); // timeline switch: violet-teal grade
  crack?: number; // shot time of the white crack
  shake?: [number, number][]; // [shot time, strength]: impact kicks that flip every frame and die in ~7 frames
  overlay?: (c: Ctx) => React.ReactNode;
  onScreen?: string[]; // extra speakers counted as on screen (e.g. only their hands are in shot)
};

export const cam = (p: V3, t: V3, fov = 40): Cam => ({ p, t, fov });
const camAt = (keys: [number, Cam, Ease?][], t: number): Cam => {
  let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = b[0] === a[0] ? 1 : EASE[b[2] ?? 'io'](clamp((t - a[0]) / (b[0] - a[0])));
  const L = (u: V3, v: V3) => u.map((x, j) => lerp(x, v[j], k)) as V3;
  return { p: L(a[1].p, b[1].p), t: L(a[1].t, b[1].t), fov: lerp(a[1].fov, b[1].fov, k) };
};

// ---------- captions ----------
export const SPEAKER_COLOUR: Record<string, string> = {
  narrator: '#FFFFFF', alfie: '#9FD0FF', mate: '#BDE58F', nan: '#F7B2DC', producer: '#FFC94D',
};
const GUEST_COLOUR = '#8FE8E4';
const SPEAKER_OF: Record<string, string> = { lead: 'alfie' }; // cast key -> caption speaker
type Wd = { text: string; start: number; end: number; speaker: string; line: number };
type Page = { words: number[]; start: number; end: number; speaker: string };
const pagesOf = (W: Wd[]): Page[] => {
  const pages: Page[] = []; let cur: number[] = [];
  const flush = () => { if (cur.length) pages.push({ words: cur, start: W[cur[0]].start, end: W[cur[cur.length - 1]].end, speaker: W[cur[0]].speaker }); cur = []; };
  W.forEach((w, i) => {
    if (cur.length) {
      const prev = W[cur[cur.length - 1]];
      const len = cur.map((k) => W[k].text).join(' ').length + 1 + w.text.length;
      if (w.line !== prev.line || cur.length >= 3 || len > 18 || /[.?!,]$/.test(prev.text.replace(/\*/g, ''))) flush();
    }
    cur.push(i);
  });
  flush(); return pages;
};

const OUTLINE = '-4px 0 0 #000, 4px 0 0 #000, 0 -4px 0 #000, 0 4px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 8px 14px rgba(0,0,0,.55)';

// ---------- a fact card: a shelf-edge style card that slaps in near the top, for one number and its source ----------
export const FactCard: React.FC<{ t: number; at: number; until: number; children: React.ReactNode; source?: string }> = ({ t, at, until, children, source }) => {
  if (t < at || t >= until) return null;
  const k = prog(t, at, at + 0.18, 'back'), out = 1 - prog(t, until - 0.15, until);
  return (
    <div style={{ position: 'absolute', top: 300, left: 70, right: 70, opacity: clamp(k * 2) * out, transform: `translateX(${(1 - k) * -120}px) rotate(${-2 + 2 * k}deg)`,
      background: '#FFD400', border: '6px solid #111', borderRadius: 18, padding: '22px 30px', boxShadow: '0 12px 0 rgba(0,0,0,.35)', fontFamily: 'Inter', color: '#111' }}>
      <div style={{ fontSize: 58, fontWeight: 900, lineHeight: 1.08 }}>{children}</div>
      {source ? <div style={{ marginTop: 10, fontSize: 30, fontWeight: 700, opacity: 0.75 }}>{source}</div> : null}
    </div>
  );
};

// ---------- the episode ----------
export const makeEpisode3 = (cfg: {
  id: string; shots: Shot[]; words: Wd[]; total: number;
  hook?: { node: React.ReactNode; until: number };
  title?: { at: number; until: number };
  blackAt?: number; // the hard cut to black after the cliffhanger: pure black, no captions, to the end
}) => {
  const pages = pagesOf(cfg.words);
  // lip flap: while a word is being said, the speaker's mouth opens and closes about once a syllable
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
    if (cfg.blackAt !== undefined && t >= cfg.blackAt) return <AbsoluteFill style={{ background: '#000' }} />;
    const shot = cfg.shots.find((s) => t >= s.t0 && t < s.t1) ?? cfg.shots[cfg.shots.length - 1];
    const ts = t - shot.t0;
    let cm = camAt(shot.cam, ts);
    for (const [at, s] of shot.shake ?? []) {
      const fr = Math.round((ts - at) * fps);
      if (fr >= 0 && fr < 8) {
        const a = s * (1 - fr / 8) * (fr % 2 ? -1 : 1);
        cm = { ...cm, p: [cm.p[0] + 0.03 * a, cm.p[1] + 0.022 * a, cm.p[2]], t: [cm.t[0] + 0.03 * a, cm.t[1] + 0.02 * a, cm.t[2]] };
      }
    }
    const sw = typeof shot.sw === 'function' ? shot.sw(ts) : shot.sw ?? 0;
    const proj = (w: V3) => project(cm, w, W, H) as [number, number];
    const ctx: Ctx = { t, ts, sw, cam: cm, proj };
    const inShot = new Set([...shot.cast.map((a) => SPEAKER_OF[a.who] ?? a.who), ...(shot.onScreen ?? [])]);
    const page = pages.find((pg, k) => t >= pg.start - 0.04 && t < (pages[k + 1]?.start ?? Infinity) - 0.04 && t < pg.end + 0.35);

    return (
      <AbsoluteFill style={{ background: '#0b0b10' }}>
        <ThreeCanvas width={W} height={H} camera={{ position: cm.p, fov: cm.fov, near: 0.03, far: 80 }} onCreated={({ camera }) => camera.lookAt(...cm.t)}>
          <CamSync cam={cm} />
          {shot.set(ctx)}
          {shot.cast.map((a, i) => <ActorView key={a.who + i} a={a} ts={ts} t={t} talk={a.mute ? 0 : talkOf(SPEAKER_OF[a.who] ?? a.who, t)} />)}
        </ThreeCanvas>

        {/* the timeline switch: cooler violet-teal grade with a vignette */}
        {sw > 0 ? <AbsoluteFill style={{ pointerEvents: 'none', background: `radial-gradient(ellipse at 50% 45%, rgba(40,20,110,0) 40%, rgba(30,12,80,${0.55 * sw}) 100%)`, boxShadow: `inset 0 0 0 2000px rgba(90,70,220,${0.13 * sw})`, mixBlendMode: 'normal' }} /> : null}
        {shot.overlay?.(ctx)}
        {shot.crack !== undefined && ts >= shot.crack - 0.02 && ts < shot.crack + 0.9
          ? <Crack k={prog(ts, shot.crack, shot.crack + 0.3, 'out')} fade={1 - prog(ts, shot.crack + 0.6, shot.crack + 0.9)} flash={Math.max(0, 1 - (ts - shot.crack) / 0.2)} />
          : null}

        {cfg.hook && t < cfg.hook.until ? (
          <div style={{ position: 'absolute', top: 200, left: 40, right: 40, textAlign: 'center', opacity: clamp(t / 0.15) * (1 - prog(t, cfg.hook.until - 0.3, cfg.hook.until)),
            fontFamily: 'Inter', fontWeight: 800, fontSize: 84, lineHeight: 1.08, color: '#fff', textShadow: OUTLINE }}>{cfg.hook.node}</div>
        ) : null}

        {cfg.title && t >= cfg.title.at && t < cfg.title.until ? (() => {
          const k = prog(t, cfg.title.at, cfg.title.at + 0.22, 'back'), out = 1 - prog(t, cfg.title.until - 0.25, cfg.title.until);
          return (
            <div style={{ position: 'absolute', top: 560, width: '100%', textAlign: 'center', transform: `scale(${0.4 + 0.6 * k})`, opacity: clamp(k * 1.5) * out, fontFamily: 'Inter', fontWeight: 900, letterSpacing: -2 }}>
              <div style={{ fontSize: 150, lineHeight: 0.95, color: '#fff', textShadow: OUTLINE }}>WHAT IF</div>
              <div style={{ fontSize: 150, lineHeight: 0.95, color: '#E8263A', textShadow: OUTLINE }}>BRITAIN</div>
            </div>
          );
        })() : null}

        {page ? (
          <div style={{ position: 'absolute', left: 50, right: 50, top: 1300, textAlign: 'center' }}>
            {page.words.map((wi, k) => {
              const w = cfg.words[wi]; const raw = w.text; const pop = /^\*.*\*[^*]*$/.test(raw) && !/^\w\*+/.test(raw); const said = w.start <= t;
              const colour = pop ? '#FF4040' : SPEAKER_COLOUR[w.speaker] ?? GUEST_COLOUR;
              return (
                <span key={wi} style={{ display: 'inline-block', marginRight: k < page.words.length - 1 ? 28 : 0, fontFamily: 'Inter', fontWeight: 800, fontSize: 82,
                  fontStyle: inShot.has(w.speaker) ? 'normal' : 'italic', color: colour, opacity: said ? 1 : 0.0, textShadow: OUTLINE,
                  transform: said && t < w.start + 0.1 ? 'scale(1.08)' : undefined }}>{pop ? raw.replace(/^\*/, '').replace(/\*([^*]*)$/, '$1') : raw}</span>
              );
            })}
          </div>
        ) : null}
      </AbsoluteFill>
    );
  };
  return { Comp, frames: Math.ceil(cfg.total * 30) };
};

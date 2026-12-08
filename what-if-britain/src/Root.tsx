import React from 'react';
import { Composition } from 'remotion';
import { CastSheet } from './CastSheet';
import { makeEpisode } from './engine/Episode';
import { demo } from './episodes/demo/episode';
import { setPreview } from './episodes/set-preview/episode';
import { ep20 } from './ep/ep20';
import { ep21 } from './ep/ep21/ep21';
import { ep24 } from './ep/ep24/ep24';
import { ep25 } from './ep/ep25/ep25';
import { ep26 } from './ep/ep26/ep26';
import { ep27 } from './ep/ep27/ep27';
import { ep28 } from './ep/ep28/ep28';
import { waitFonts } from './kit/fonts';
import { ActingTest } from './tests/ActingTest';
import { PoseLab } from './tests/PoseLab';
import { LEN as ACT_LEN } from './tests/actingBeats';

// v3 (27 Nov 2026): the posted v2 episodes were archived (scripts and facts in archive/episodes/).
// ep20 stays as the latest hand-built reference (src/ep/), demo and set-preview as examples of the shot engine
// (src/engine/) and its parts library (src/worlds/, src/props/). Add each new episode here. 30 fps, no motion blur.
const ENGINE_EXAMPLES = [demo, setPreview].map((ep) => ({ ep, ...makeEpisode(ep) }));

export const Root: React.FC = () => {
  waitFonts();
  return (
    <>
      <Composition id="CastSheet" component={CastSheet} durationInFrames={16} fps={30} width={1080} height={1920} />
      <Composition id="PoseLab" component={PoseLab} durationInFrames={1} fps={30} width={1080} height={1920} />
      <Composition id="ActingTest" component={ActingTest} durationInFrames={Math.round(ACT_LEN * 30)} fps={30} width={1080} height={1920} />
      <Composition id="ep28" component={ep28.Comp} durationInFrames={ep28.frames} fps={30} width={1080} height={1920} />
      <Composition id="ep27" component={ep27.Comp} durationInFrames={ep27.frames} fps={30} width={1080} height={1920} />
      <Composition id="ep26" component={ep26.Comp} durationInFrames={ep26.frames} fps={30} width={1080} height={1920} />
      <Composition id="ep25" component={ep25.Comp} durationInFrames={ep25.frames} fps={30} width={1080} height={1920} />
      <Composition id="ep24" component={ep24.Comp} durationInFrames={ep24.frames} fps={30} width={1080} height={1920} />
      <Composition id="ep21" component={ep21.Comp} durationInFrames={ep21.frames} fps={30} width={1080} height={1920} />
      <Composition id="ep20" component={ep20.Comp} durationInFrames={ep20.frames} fps={30} width={1080} height={1920} />
      {ENGINE_EXAMPLES.map(({ ep, Comp, frames }) => (
        <Composition key={ep.id} id={ep.id} component={Comp} durationInFrames={frames} fps={30} width={1080} height={1920} />
      ))}
    </>
  );
};

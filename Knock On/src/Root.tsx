import React from 'react';
import { Composition } from 'remotion';
import { Video } from './Video';
import { FPS, DURATION } from './timing';
import { VideoEp02 } from './ep02/Video';
import { DURATION as D2 } from './ep02/timing';
import { VideoEp03 } from './ep03/Video';
import { DURATION as D3, FPS as F3 } from './ep03/timing';

// Private compositions live in src/*.local.tsx (gitignored), each with a default export of <Composition>s.
// A clone without any simply gets the public ones.
// @ts-expect-error webpack resolves require.context at bundle time
const ctx = require.context('./', false, /\.local\.tsx$/) as { keys(): string[]; (k: string): { default: React.FC } };
const Local = ctx.keys().map((k) => ({ k, C: ctx(k).default }));

export const Root: React.FC = () => (
  <>
    <Composition id="KnockOnEp01" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURATION * FPS)} />
    <Composition id="KnockOnEp02" component={VideoEp02} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(D2 * FPS)} />
    <Composition id="KnockOnEp03" component={VideoEp03} width={1080} height={1920} fps={F3} durationInFrames={Math.round(D3 * F3)} defaultProps={{}} />
    {Local.map(({ k, C }) => <C key={k} />)}
  </>
);

import React from 'react';
import { Composition } from 'remotion';
import { Video } from './Video';
import { FPS, DURATION } from './timing';
import { VideoEp02 } from './ep02/Video';
import { DURATION as D2 } from './ep02/timing';

export const Root: React.FC = () => (
  <>
    <Composition id="KnockOnEp01" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURATION * FPS)} />
    <Composition id="KnockOnEp02" component={VideoEp02} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(D2 * FPS)} />
  </>
);

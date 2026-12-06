import React from 'react';
import { Composition } from 'remotion';
import { Video } from './Video';
import { FPS, DURATION } from './timing';

export const Root: React.FC = () => (
  <Composition id="KnockOnEp01" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURATION * FPS)} />
);

import React from 'react';
import { Composition } from 'remotion';
import { Video } from './Video';
import { FPS, DURATION } from './timing';
import { VideoEp02 } from './ep02/Video';
import { DURATION as D2 } from './ep02/timing';
import { VideoEp03 } from './ep03/Video';
import { DURATION as D3, FPS as F3 } from './ep03/timing';
import { Essay, type TL } from './wv/Essay';
import WV1 from './wv/p1.json';
import WV2 from './wv/p2.json';

export const Root: React.FC = () => (
  <>
    <Composition id="KnockOnEp01" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURATION * FPS)} />
    <Composition id="KnockOnEp02" component={VideoEp02} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(D2 * FPS)} />
    <Composition id="KnockOnEp03" component={VideoEp03} width={1080} height={1920} fps={F3} durationInFrames={Math.round(D3 * F3)} defaultProps={{}} />
    <Composition id="WV01" component={Essay} width={1440} height={1080} fps={24} durationInFrames={Math.round((WV1 as TL).dur * 24)} defaultProps={{ tl: WV1 as TL }} />
    <Composition id="WV02" component={Essay} width={1440} height={1080} fps={24} durationInFrames={Math.round((WV2 as TL).dur * 24)} defaultProps={{ tl: WV2 as TL }} />
  </>
);

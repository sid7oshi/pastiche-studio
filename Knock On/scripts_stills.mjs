// Render a list of stills (seconds) in one bundle: node scripts_stills.mjs 1.6 3.9 ...
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import path from 'node:path';
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const log = (l) => console.log('[browser]', l.type, l.text.slice(0, 300));
const comp = await selectComposition({ serveUrl, id: 'KnockOnEp01', onBrowserLog: log, timeoutInMilliseconds: 60000 });
console.log('selected', comp.durationInFrames);
for (const s of process.argv.slice(2)) {
  const frame = Math.round(Number(s) * comp.fps);
  await renderStill({ serveUrl, composition: comp, frame, output: `out/stills/f_${String(s).padStart(5, '0')}.jpg`, imageFormat: 'jpeg', scale: 0.5 });
  console.log('still', s);
}

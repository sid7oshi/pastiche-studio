// Print index.html → field-manual.pdf (+ optional PNG proofs) through Remotion's bundled headless Chrome, over CDP.
// usage: node print.mjs [--png]
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const CH = process.env.CHROME || `${process.env.HOME}/Desktop/Claude Video Editor v2.0/Knock On/node_modules/.remotion/chrome-headless-shell/158.0.8127.2-remotion-v3/mac-arm64/chrome-headless-shell-mac-arm64/chrome-headless-shell`;
const PORT = 9339;
const png = process.argv.includes('--png');

const proc = spawn(CH, ['--no-sandbox', '--disable-gpu', `--remote-debugging-port=${PORT}`, '--allow-file-access-from-files',
  `--user-data-dir=${here}/.chrome`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

let ws;
for (let i = 0; i < 50; i++) {
  try { const t = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); const p = t.find(x => x.type === 'page'); if (p) { ws = new WebSocket(p.webSocketDebuggerUrl); break; } } catch {}
  await sleep(200);
}
await new Promise(r => ws.addEventListener('open', r));
let id = 0; const pending = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.method === 'Runtime.exceptionThrown') console.log('PAGE ERROR:', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text, 'line', m.params.exceptionDetails.lineNumber); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });

await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 794, height: 1123, deviceScaleFactor: Number(process.env.DSF||1), mobile: false });
await send('Page.navigate', { url: 'file://' + path.join(here, 'index.html') });
const evalJS = async expr => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value;
for (let i = 0; i < 100; i++) { if (await evalJS('document.readyState') === 'complete') break; await sleep(200); }
await evalJS('document.fonts.ready.then(()=>true)');
await evalJS('Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r})))');
await sleep(800);
console.log('fonts loaded:', await evalJS('[...document.fonts].filter(f=>f.status=="loaded").map(f=>f.family).filter((v,i,a)=>a.indexOf(v)==i).join(", ")'));
console.log('QA:', JSON.stringify(await evalJS('window.__qa ? window.__qa() : []'), null, 1));
console.log('index overflow:', await evalJS('window.__idxOverflow'), '| pages:', await evalJS('document.querySelectorAll(".page").length'));

if (png) {
  mkdirSync(path.join(here, 'proof'), { recursive: true });
  const n = await evalJS('document.querySelectorAll(".page").length');
  await evalJS('document.body.style.background="#fff";document.querySelectorAll(".page").forEach(p=>{p.style.margin="0";p.style.boxShadow="none"})');
  for (let i = 0; i < n; i++) {
    const r = await evalJS(`(()=>{const b=document.querySelectorAll('.page')[${i}].getBoundingClientRect();return {x:b.x+scrollX,y:b.y+scrollY,w:b.width,h:b.height}})()`);
    const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 82, captureBeyondViewport: true, clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: 1 } });
    writeFileSync(path.join(here, 'proof', `p${String(i + 1).padStart(2, '0')}.jpg`), Buffer.from(shot.result.data, 'base64'));
  }
  console.log('wrote', n, 'proofs');
}
if (!process.argv.includes('--no-pdf')) {
  const t0=Date.now();
  if (process.env.PCSS) await evalJS(`document.head.insertAdjacentHTML('beforeend', ${JSON.stringify('<style>'+process.env.PCSS+'</style>')})`);
  if (process.env.ONLY) await evalJS(`[...document.querySelectorAll('.page')].forEach((p,i)=>{ if(!${JSON.stringify(process.env.ONLY)}.split(',').includes(String(i+1))) p.remove() })`);
  const pdf = await send('Page.printToPDF', { printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false, marginTop: 0, marginBottom: 0, marginLeft: 0, marginRight: 0 });
  writeFileSync(path.join(here, 'field-manual.pdf'), Buffer.from(pdf.result.data, 'base64'));
  console.log('wrote field-manual.pdf');
  console.log('pdf seconds', (Date.now()-t0)/1000);
}
ws.close(); proc.kill();
process.exit(0);

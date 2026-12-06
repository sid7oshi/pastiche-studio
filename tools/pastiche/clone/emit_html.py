"""CloneSpec -> one self-contained index.html: an editable preview with a player (scrub, step, compare with the reference).

The JS runtime mirrors raster.py: same easing, same key interpolation, same reveal rules. Paths are flattened in
Python (raster.parse_path) and shipped as polylines, so draw-on matches the scorer exactly.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import fonts
from .raster import parse_path
from .spec import CloneSpec

GENERIC = {"serif": "Georgia, 'Times New Roman', serif", "condensed": "'DIN Condensed', Impact, sans-serif",
           "mono": "Menlo, 'Courier New', monospace", "hand": "'Marker Felt', 'Comic Sans MS', cursive",
           "sans": "'Helvetica Neue', Arial, sans-serif"}

RUNTIME = r"""
const S = window.SPEC, PROPS = ['x','y','w','h','opacity','scale','rotation','reveal','blur'];
function ease(n, q){ q = Math.min(1, Math.max(0, q));
  if(n==='linear') return q; if(n==='hold') return 0; if(n==='in') return q*q*q; if(n==='out') return 1-Math.pow(1-q,3);
  if(n==='inout') return q<.5 ? 4*q*q*q : 1-Math.pow(-2*q+2,3)/2; if(n==='expo') return q>=1 ? 1 : 1-Math.pow(2,-10*q);
  if(n==='back'){ const c1=1.70158, c3=c1+1; return 1+c3*Math.pow(q-1,3)+c1*Math.pow(q-1,2); }
  if(n==='elastic'){ if(q===0||q===1) return q; return Math.pow(2,-10*q)*Math.sin((q*10-.75)*(2*Math.PI)/3)+1; }
  return q; }
function pose(l, t){ const k=l.keys; const pick=f=>Object.fromEntries(PROPS.map(p=>[p,f[p]]));
  if(t<=k[0].t || k.length===1) return pick(k[0]); if(t>=k[k.length-1].t) return pick(k[k.length-1]);
  for(let i=0;i<k.length-1;i++){ const a=k[i], b=k[i+1]; if(a.t<=t && t<b.t){
    const q = b.t>a.t ? ease(a.ease,(t-a.t)/(b.t-a.t)) : 1; const o={}; for(const p of PROPS) o[p]=a[p]+(b[p]-a[p])*q; return o; } }
  return pick(k[k.length-1]); }
function rgba(h){ const a = h.length===9 ? parseInt(h.slice(7,9),16)/255 : 1;
  return `rgba(${parseInt(h.slice(1,3),16)},${parseInt(h.slice(3,5),16)},${parseInt(h.slice(5,7),16)},${a.toFixed(3)})`; }
function truncate(subs, f){ if(f>=1) return subs; const L=subs.map(([p,c])=>{const s=c?p.concat([p[0]]):p; let n=0; for(let i=1;i<s.length;i++) n+=Math.hypot(s[i][0]-s[i-1][0],s[i][1]-s[i-1][1]); return n;});
  let budget=L.reduce((a,b)=>a+b,0)*Math.max(0,f); const out=[];
  for(let j=0;j<subs.length;j++){ const [p,c]=subs[j]; const s=c?p.concat([p[0]]):p.slice();
    if(budget>=L[j]){ out.push([s,false]); budget-=L[j]; continue; }
    const kept=[s[0]]; for(let i=1;i<s.length;i++){ const seg=Math.hypot(s[i][0]-s[i-1][0],s[i][1]-s[i-1][1]);
      if(budget>=seg){ kept.push(s[i]); budget-=seg; } else { const q=seg?budget/seg:0; kept.push([s[i-1][0]+(s[i][0]-s[i-1][0])*q, s[i-1][1]+(s[i][1]-s[i-1][1])*q]); break; } }
    if(kept.length>1) out.push([kept,false]); break; }
  return out; }
const stage=document.getElementById('stage'), nodes={}, items=[];
stage.style.width=S.width+'px'; stage.style.height=S.height+'px'; stage.style.background=S.background;
for(const l of S.layers){
  const el=document.createElement('div'); el.className='layer '+l.kind; el.dataset.id=l.id; const st=l.style||{};
  if(l.kind==='text'){ el.style.fontFamily=l._font; el.style.fontSize=(st.size||24)+'px'; el.style.fontWeight=st.weight||400;
    el.style.fontStyle=st.italic?'italic':'normal'; el.style.letterSpacing=(st.tracking||0)+'px'; el.style.lineHeight=(st.leading||1.15);
    el.style.textAlign=st.align||'left'; el.style.color=rgba(st.fill||'#FFFFFF'); if(st.shadow) el.style.textShadow=`${st.shadow_x||0}px ${st.shadow_y||0}px ${st.shadow_blur||0}px ${rgba(st.shadow)}`; }
  else if(l.kind==='path'){ el.innerHTML='<svg width="100%" height="100%" style="overflow:visible"><path/></svg>'; const p=el.querySelector('path');
    p.setAttribute('fill', st.fill?rgba(st.fill):'none'); if(st.stroke){ p.setAttribute('stroke',rgba(st.stroke)); p.setAttribute('stroke-width',st.stroke_width||1); }
    p.setAttribute('stroke-linecap','round'); p.setAttribute('stroke-linejoin','round'); if(st.shadow) el.style.filter=`drop-shadow(${st.shadow_x||0}px ${st.shadow_y||0}px ${(st.shadow_blur||0)/2}px ${rgba(st.shadow)})`; }
  else if(l.kind!=='group'){ const bg = st.fill2 ? `linear-gradient(${st.angle??180}deg, ${rgba(st.fill)}, ${rgba(st.fill2)})` : (st.fill?rgba(st.fill):(l.kind==='plate'?'#6e6e6e':'transparent'));
    el.style.background=bg; if(l.kind==='ellipse') el.style.borderRadius='50%'; else el.style.borderRadius=(st.radius||0)+'px';
    if(st.stroke && st.stroke_width) el.style.boxShadow=`inset 0 0 0 ${st.stroke_width}px ${rgba(st.stroke)}`;
    if(st.shadow) el.style.boxShadow=(el.style.boxShadow?el.style.boxShadow+', ':'')+`${st.shadow_x||0}px ${st.shadow_y||0}px ${st.shadow_blur||0}px ${rgba(st.shadow)}`;
    if(l.kind==='plate') el.textContent='PLATE: '+l.text; }
  (nodes[l.parent]||stage).appendChild(el); nodes[l.id]=el; items.push([el,l]); }
const vig=document.createElement('div'); vig.className='vignette'; vig.style.opacity=S.vignette||0; stage.appendChild(vig);
const grain=document.createElement('canvas'); grain.className='grain'; grain.width=320; grain.height=180; grain.style.opacity=(S.grain||0)*0.9; stage.appendChild(grain);
function drawGrain(t){ if(!S.grain) return; const g=grain.getContext('2d'), d=g.createImageData(320,180); let s=Math.round(t*S.fps)*9301+49297;
  for(let i=0;i<d.data.length;i+=4){ s=(s*9301+49297)%233280; const v=s/233280*255; d.data[i]=d.data[i+1]=d.data[i+2]=v; d.data[i+3]=60; } g.putImageData(d,0,0); }
function drawFrame(t){
  for(const [el,l] of items){ const on = t>=l.start && t<l.end; el.style.display = on ? '' : 'none'; if(!on) continue;
    const p=pose(l,t), st=l.style||{};
    el.style.left=p.x+'px'; el.style.top=p.y+'px'; el.style.width=p.w+'px'; el.style.height=p.h+'px';
    el.style.transform=`rotate(${p.rotation}deg) scale(${p.scale})`; el.style.opacity=p.opacity;
    const blur = p.blur>0 ? `blur(${p.blur}px)` : '';
    if(l.kind==='text'){ let txt = st.caps ? l.text.toUpperCase() : l.text;
      if(p.reveal<1){ const n=Math.ceil(txt.replace(/\n/g,'').length*p.reveal); let out='', c=0; for(const ch of txt){ if(ch==='\n'){ out+=ch; continue; } if(c>=n) break; out+=ch; c++; } txt=out; }
      el.textContent=txt; el.style.filter=blur; }
    else if(l.kind==='path'){ const subs=l._poly.map(([pts,c])=>[pts.map(([x,y])=>[x/100*p.w, y/100*p.h]), c]);
      const vis = (st.stroke && p.reveal<1) ? truncate(subs,p.reveal) : subs;
      el.querySelector('path').setAttribute('d', vis.map(([pts,c])=>'M'+pts.map(q=>q[0].toFixed(2)+' '+q[1].toFixed(2)).join('L')+(c?'Z':'')).join(' '));
      el.style.clipPath = (!st.stroke && p.reveal<1) ? `inset(-50% ${(1-p.reveal)*100}% -50% -50%)` : '';
      el.style.filter=[el.style.filter.replace(/blur\([^)]*\)/,'').trim(), blur].join(' ').trim(); }
    else if(l.kind!=='group'){ el.style.clipPath = p.reveal<1 ? `inset(-50% ${(1-p.reveal)*100}% -50% -50%)` : ''; el.style.filter=blur; }
  }
  drawGrain(t); }
window.drawFrame=drawFrame;
// ---- player
const fit=document.getElementById('fit'), scrub=document.getElementById('scrub'), clock=document.getElementById('clock'), ref=document.getElementById('ref');
let t=0, playing=false, last=0;
scrub.max=S.duration; scrub.step=1/S.fps;
function layout(){ const both = document.body.classList.contains('compare'); const avail=window.innerWidth/(both?2:1)-24, availH=window.innerHeight-90;
  const k=Math.min(avail/S.width, availH/S.height); fit.style.transform=`scale(${k})`; fit.style.width=S.width+'px'; fit.style.height=S.height+'px';
  fit.parentElement.style.width=S.width*k+'px'; fit.parentElement.style.height=S.height*k+'px'; ref.style.width=S.width*k+'px'; ref.style.height=S.height*k+'px'; }
function show(nt){ t=Math.max(0,Math.min(S.duration-1e-6,nt)); drawFrame(t); scrub.value=t; clock.textContent=t.toFixed(2)+'s · f'+Math.round(t*S.fps)+' / '+S.duration.toFixed(2)+'s';
  if(document.body.classList.contains('compare') && ref.readyState>=1 && (!playing || Math.abs(ref.currentTime-t)>0.1)) ref.currentTime=t; }
function tick(now){ if(!playing) return; const dt=(now-last)/1000; last=now; let nt=t+dt; if(nt>=S.duration) nt=0; show(nt); requestAnimationFrame(tick); }
function toggle(){ playing=!playing; document.getElementById('play').textContent=playing?'❚❚':'▶';
  if(playing){ last=performance.now(); requestAnimationFrame(tick); if(document.body.classList.contains('compare')) ref.play().catch(()=>{}); } else ref.pause(); }
document.getElementById('play').onclick=toggle; scrub.oninput=()=>show(+scrub.value);
document.getElementById('cmp').onclick=()=>{ document.body.classList.toggle('compare'); layout(); show(t); };
ref.onerror=()=>{ document.getElementById('cmp').disabled=true; document.getElementById('cmp').title='reference not found at '+ref.getAttribute('src'); };
window.addEventListener('keydown',e=>{ if(e.code==='Space'){ e.preventDefault(); toggle(); } if(e.code==='ArrowRight') show(t+1/S.fps); if(e.code==='ArrowLeft') show(t-1/S.fps); });
window.addEventListener('resize',layout); layout(); show(0);
"""

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<style>
html,body{{margin:0;background:#141414;color:#F2EDE4;font:13px/1.4 Menlo,monospace;overflow:hidden}}
#wrap{{display:flex;gap:12px;justify-content:center;padding:12px}} .frame{{position:relative;overflow:hidden;box-shadow:0 0 0 1px #333}}
#fit{{transform-origin:0 0;position:absolute;left:0;top:0}} #stage{{position:relative;overflow:hidden}}
.layer{{position:absolute;box-sizing:border-box;transform-origin:center;white-space:pre}} .layer.group{{overflow:visible}}
.layer.plate{{color:#e6e6e6;font:12px Menlo,monospace;padding:8px;overflow:hidden;white-space:normal}}
.vignette{{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at center,transparent 40%,rgba(0,0,0,.55) 100%)}}
.grain{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;mix-blend-mode:overlay;image-rendering:pixelated}}
#ref{{display:none;background:#000}} body.compare #ref{{display:block}}
#bar{{position:fixed;left:0;right:0;bottom:0;display:flex;gap:10px;align-items:center;padding:10px 14px;background:#1d1d1d;border-top:1px solid #333}}
#bar button{{background:#FFE14D;border:0;color:#141414;font:bold 13px Menlo;padding:6px 10px;cursor:pointer}} #bar button:disabled{{opacity:.35}}
#scrub{{flex:1;accent-color:#E8372C}} #title{{color:#999}}
</style></head><body>
<div id="wrap"><div class="frame"><div id="fit"><div id="stage"></div></div></div><video id="ref" src="{ref}" muted playsinline preload="auto"></video></div>
<div id="bar"><button id="play">▶</button><input id="scrub" type="range" min="0" value="0"><span id="clock"></span>
<button id="cmp" title="show the reference side by side">COMPARE</button><span id="title">{title_short} · pastiche clone · space = play, ←/→ = frame</span></div>
<script>window.SPEC={spec};</script><script>{runtime}</script></body></html>
"""


def font_stack(family: str, weight: int, italic: bool) -> str:
    face, _ = fonts.resolve(family or "Helvetica Neue", weight, italic)
    first = f"'{face.family}', " if face else ""
    asked = f"'{family}', " if family and (not face or face.family != family) else ""
    return asked + first + GENERIC[fonts.genre(family or "")]


def spec_for_web(spec: CloneSpec) -> dict:
    data = spec.model_dump()
    for layer, d in zip(spec.layers, data["layers"]):
        if layer.kind == "text":
            d["_font"] = font_stack(layer.style.font, layer.style.weight, layer.style.italic)
        if layer.kind == "path":
            d["_poly"] = [[[list(p) for p in pts], closed] for pts, closed in parse_path(layer.path)]
    return data


def write_html(spec: CloneSpec, out: Path, ref_src: str = "") -> Path:
    data = json.dumps(spec_for_web(spec), separators=(",", ":")).replace("</", "<\\/")
    title = spec.title.replace("<", "&lt;")
    out.write_text(PAGE.format(title=title, title_short=title[:60], ref=ref_src.replace('"', "%22"), spec=data,
                               runtime=RUNTIME), encoding="utf-8")
    return out

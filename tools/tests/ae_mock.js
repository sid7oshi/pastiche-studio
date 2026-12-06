// A small mock of the After Effects scripting DOM: enough to EXECUTE a generated clone.jsx and catch
// runtime mistakes (wrong match names, bad key arrays, ES3 slips). Prints a JSON summary on stdout.
// usage: node ae_mock.js clone.jsx
const fs = require('fs');
const vm = require('vm');
const src = fs.readFileSync(process.argv[2], 'utf8');
const log = { comps: 0, layers: [], keys: 0, expressions: 0, effects: [], masks: 0, alerts: [], errors: [] };

const PVT = { NO_VALUE: 0, ThreeD_SPATIAL: 1, ThreeD: 2, TwoD_SPATIAL: 3, TwoD: 4, OneD: 5, COLOR: 6, CUSTOM_VALUE: 7, SHAPE: 8, TEXT_DOCUMENT: 9 };
const KIT = { LINEAR: 6612, BEZIER: 6613, HOLD: 6614 };
// what a property holds, by match name (anything unknown is a 1D property)
const VALUE_TYPES = {
  'ADBE Position': [PVT.ThreeD_SPATIAL, true], 'ADBE Anchor Point': [PVT.ThreeD_SPATIAL, true], 'ADBE Scale': [PVT.ThreeD, false],
  'ADBE Vector Rect Size': [PVT.TwoD, false], 'ADBE Vector Ellipse Size': [PVT.TwoD, false], 'ADBE Vector Fill Color': [PVT.COLOR, false],
  'ADBE Vector Stroke Color': [PVT.COLOR, false], 'ADBE Vector Shape': [PVT.SHAPE, false], 'ADBE Mask Shape': [PVT.SHAPE, false],
  'ADBE Text Document': [PVT.TEXT_DOCUMENT, false],
};
const GROUPS = new Set(['ADBE Transform Group', 'ADBE Root Vectors Group', 'ADBE Vector Group', 'ADBE Vectors Group', 'ADBE Effect Parade',
  'ADBE Mask Parade', 'ADBE Mask Atom', 'ADBE Text Properties', 'ADBE Vector Shape - Rect', 'ADBE Vector Shape - Ellipse',
  'ADBE Vector Shape - Group', 'ADBE Vector Graphic - Fill', 'ADBE Vector Graphic - Stroke', 'ADBE Vector Filter - Trim',
  'ADBE Slider Control', 'ADBE Gaussian Blur 2', 'ADBE Drop Shadow']);
const ADDABLE = { 'ADBE Root Vectors Group': ['ADBE Vector Group'],
  'ADBE Vectors Group': ['ADBE Vector Shape - Rect', 'ADBE Vector Shape - Ellipse', 'ADBE Vector Shape - Group', 'ADBE Vector Graphic - Fill', 'ADBE Vector Graphic - Stroke', 'ADBE Vector Filter - Trim'],
  'ADBE Effect Parade': ['ADBE Slider Control', 'ADBE Gaussian Blur 2', 'ADBE Drop Shadow'], 'ADBE Mask Parade': ['ADBE Mask Atom'] };
const CHILDREN = { 'ADBE Vector Group': ['ADBE Vectors Group'], 'ADBE Vector Shape - Rect': ['ADBE Vector Rect Size', 'ADBE Vector Rect Roundness'],
  'ADBE Vector Shape - Ellipse': ['ADBE Vector Ellipse Size'], 'ADBE Vector Shape - Group': ['ADBE Vector Shape'],
  'ADBE Vector Graphic - Fill': ['ADBE Vector Fill Color', 'ADBE Vector Fill Opacity'],
  'ADBE Vector Graphic - Stroke': ['ADBE Vector Stroke Color', 'ADBE Vector Stroke Width', 'ADBE Vector Stroke Line Cap', 'ADBE Vector Stroke Line Join'],
  'ADBE Vector Filter - Trim': ['ADBE Vector Trim Start', 'ADBE Vector Trim End'], 'ADBE Mask Atom': ['ADBE Mask Shape'],
  'ADBE Slider Control': [1], 'ADBE Gaussian Blur 2': [1, 2], 'ADBE Drop Shadow': [1, 2, 3, 4, 5],
  'ADBE Transform Group': ['ADBE Anchor Point', 'ADBE Position', 'ADBE Scale', 'ADBE Rotate Z', 'ADBE Opacity'], 'ADBE Text Properties': ['ADBE Text Document'] };

class Prop {
  constructor(match, owner) { this.matchName = match; this.owner = owner; this.name = String(match); this.keys = []; this.value = undefined; this._expr = '';
    const vt = typeof match === 'number' ? [PVT.CUSTOM_VALUE, false] : (VALUE_TYPES[match] || [PVT.OneD, false]); this.propertyValueType = vt[0]; this.isSpatial = vt[1];
    if (match === 'ADBE Text Document') this.value = new TextDocument(owner._text || '');
    this.kids = {}; this.order = []; for (const c of (CHILDREN[match] || [])) this._make(c); }
  _make(c) { const p = new Prop(c, this.owner); this.kids[c] = p; this.order.push(p); return p; }
  property(n) { if (typeof n === 'number') { const p = this.order[n - 1]; if (!p) throw new Error(`${this.matchName}: no property #${n}`); return p; }
    if (this.kids[n]) return this.kids[n]; if (GROUPS.has(this.matchName) && (CHILDREN[this.matchName] || []).length === 0 && !ADDABLE[this.matchName]) return this._make(n);
    throw new Error(`${this.matchName}: no property "${n}"`); }
  addProperty(m) { const ok = ADDABLE[this.matchName]; if (!ok || !ok.includes(m)) throw new Error(`${this.matchName} cannot addProperty("${m}")`);
    if (this.matchName === 'ADBE Effect Parade') log.effects.push(m); if (m === 'ADBE Mask Atom') log.masks++; return this._make(m); }
  _check(v) { const t = this.propertyValueType;
    if ((t === PVT.TwoD) && !(Array.isArray(v) && v.length === 2)) throw new Error(`${this.matchName}: expects [x,y], got ${JSON.stringify(v)}`);
    if ((t === PVT.ThreeD_SPATIAL || t === PVT.ThreeD) && !(Array.isArray(v) && (v.length === 2 || v.length === 3))) throw new Error(`${this.matchName}: expects an array, got ${JSON.stringify(v)}`);
    if (t === PVT.COLOR && !(Array.isArray(v) && (v.length === 3 || v.length === 4))) throw new Error(`${this.matchName}: expects a colour`);
    if (t === PVT.OneD && typeof v !== 'number') throw new Error(`${this.matchName}: expects a number, got ${JSON.stringify(v)}`);
    if (t === PVT.SHAPE && !(v instanceof Shape)) throw new Error(`${this.matchName}: expects a Shape`);
    if (v instanceof Shape && !(Array.isArray(v.vertices) && v.vertices.length >= 2)) throw new Error(`${this.matchName}: shape needs >=2 vertices`); }
  setValue(v) { if (this.keys.length) throw new Error(`${this.matchName}: setValue on a keyed property`); this._check(v); this.value = v; }
  setValueAtTime(t, v) { if (typeof t !== 'number' || isNaN(t)) throw new Error('bad key time'); this._check(v); this.keys.push({ t, v }); this.keys.sort((a, b) => a.t - b.t); log.keys++; }
  get numKeys() { return this.keys.length; }
  keyValue(k) { return this.keys[k - 1].v; }
  _k(k) { if (k < 1 || k > this.keys.length) throw new Error(`${this.matchName}: key ${k} out of range`); return this.keys[k - 1]; }
  setTemporalEaseAtKey(k, i, o) { this._k(k); const n = this.isSpatial ? 1 : (this.propertyValueType === PVT.ThreeD ? 3 : this.propertyValueType === PVT.TwoD ? 2 : 1);
    if (i.length !== n || o.length !== n) throw new Error(`${this.matchName}: ease arrays must have ${n} entries`); }
  setInterpolationTypeAtKey(k, a, b) { this._k(k); if (![a, b].every(x => Object.values(KIT).includes(x))) throw new Error('bad interpolation type'); }
  setSpatialAutoBezierAtKey(k) { this._k(k); } setSpatialContinuousAtKey(k) { this._k(k); }
  setSpatialTangentsAtKey(k, a, b) { this._k(k); if (a.length !== this.keyValue(k).length) throw new Error('tangent dims'); }
  set expression(e) { this._expr = e; log.expressions++; } get expression() { return this._expr; }
}
class TextDocument { constructor(t) { this.text = t; } resetCharStyle() {} resetParagraphStyle() {} }
class Shape { constructor() { this.vertices = []; this.inTangents = []; this.outTangents = []; this.closed = true; } }
class KeyframeEase { constructor(speed, influence) { if (influence < 0.1 || influence > 100) throw new Error('influence out of range ' + influence); this.speed = speed; this.influence = influence; } }
class Layer {
  constructor(comp, kind, extra) { this.kind = kind; this.comp = comp; Object.assign(this, extra || {}); this.name = kind; this.comment = '';
    this._root = new Prop('root', this); this._root.kids = {}; this._root.order = [];
    for (const g of ['ADBE Transform Group', 'ADBE Effect Parade', 'ADBE Mask Parade']) this._root._make(g);
    if (kind === 'shape') this._root._make('ADBE Root Vectors Group'); if (kind === 'text') this._root._make('ADBE Text Properties');
    this._in = 0; this._out = comp.duration; this._parent = null; log.layers.push(this); }
  property(n) { return this._root.property(n); }
  set parent(p) { if (!(p instanceof Layer)) throw new Error('parent must be a layer'); if (p.comp !== this.comp) throw new Error('parent in another comp'); this._parent = p; }
  get parent() { return this._parent; }
  set inPoint(t) { if (t < 0 || t > this.comp.duration) throw new Error('inPoint out of comp'); this._in = t; } get inPoint() { return this._in; }
  set outPoint(t) { if (t <= this._in) throw new Error(`outPoint ${t} <= inPoint ${this._in}`); this._out = t; } get outPoint() { return this._out; }
  sourceRectAtTime() { return { left: 0, top: -30, width: 200, height: 40 }; }
}
class Comp { constructor(name, w, h, par, dur, fps) { if (!(w > 0 && h > 0 && dur > 0 && fps > 0)) throw new Error('bad comp args'); Object.assign(this, { name, width: w, height: h, duration: dur, frameRate: fps }); log.comps++;
    const c = this; this.layers = { addShape: () => new Layer(c, 'shape'), addText: (t) => new Layer(c, 'text', { _text: t }), addNull: () => new Layer(c, 'null'),
      addSolid: (col, name, w, h) => { if (!(w >= 1 && h >= 1 && w <= 30000)) throw new Error('bad solid size'); return new Layer(c, 'solid'); } }; }
  openInViewer() {} }
const app = { project: { items: { addComp: (...a) => new Comp(...a), addFolder: (n) => ({ name: n }) } }, beginUndoGroup() {}, endUndoGroup() {} };
const ctx = { app, KeyframeInterpolationType: KIT, PropertyValueType: PVT, KeyframeEase, Shape, ParagraphJustification: { LEFT_JUSTIFY: 1, CENTER_JUSTIFY: 2, RIGHT_JUSTIFY: 3 },
  alert: (m) => log.alerts.push(String(m)) };
vm.createContext(ctx);
try { vm.runInContext(src, ctx, { filename: 'clone.jsx' }); } catch (e) { log.errors.push(String(e && e.stack || e).split('\n').slice(0, 3).join(' | ')); }
const summary = { comps: log.comps, layers: log.layers.length, kinds: log.layers.reduce((a, l) => (a[l.kind] = (a[l.kind] || 0) + 1, a), {}),
  parented: log.layers.filter(l => l._parent).length, keys: log.keys, expressions: log.expressions, effects: log.effects, masks: log.masks,
  alerts: log.alerts, errors: log.errors };
process.stdout.write(JSON.stringify(summary));

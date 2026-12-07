import React from 'react';
import { geoNaturalEarth1, geoPath, geoInterpolate } from 'd3-geo';
import { feature } from 'topojson-client';
import land50 from 'world-atlas/land-50m.json';
import countries50 from 'world-atlas/countries-50m.json';
import { C, kf, prog, pop, easeInOut, boilT } from '../lib';
import { FONT } from '../ui';
import { S, T } from './timing';

// Atlantic-centred projection: the US and Spain share one frame.
const proj = geoNaturalEarth1().rotate([48, 0]).scale(560).translate([540, 900]);
const path = geoPath(proj);
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const LAND = path(feature(land50 as any, (land50 as any).objects.land) as any) ?? '';
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const ctry = feature(countries50 as any, (countries50 as any).objects.countries) as any;
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const shape = (id: string) => path(ctry.features.find((f: any) => String(f.id) === id)) ?? '';
const USA = shape('840');
const SPAIN = shape('724');
const pt = (lon: number, lat: number) => proj([lon, lat]) as [number, number];
const MADRID: [number, number] = [-3.7, 40.4];
const DC: [number, number] = [-77.0, 38.9];
const P = { madrid: pt(...MADRID), dc: pt(...DC) };
// great-circle arc Madrid -> Washington, drawn as the claim travels
const ARC = (() => {
  const g = geoInterpolate(MADRID, DC);
  return Array.from({ length: 41 }, (_, i) => pt(...(g(i / 40) as [number, number])))
    .map(([x, y], i) => `${i ? 'L' : 'M'} ${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
})();
const MID: [number, number] = [(P.madrid[0] + P.dc[0]) / 2, (P.madrid[1] + P.dc[1]) / 2 + 30];

const camera = (t: number) => {
  const keys = (i: 0 | 1 | 2): [number, number][] => {
    const v = (a: [number, number], z: number) => (i === 0 ? a[0] : i === 1 ? a[1] : z);
    return [
      [S.origin, v([P.dc[0] + 40, P.dc[1]], 1.55)], [T.first, v([P.dc[0] + 80, P.dc[1]], 1.45)],
      [T.spanish - 0.25, v(MID, 0.98)], [T.article, v(MID, 1.0)], [S.maths, v(MID, 1.02)],
    ];
  };
  return { cx: kf(t, keys(0)), cy: kf(t, keys(1)), z: kf(t, keys(2)) };
};

const Pin: React.FC<{ x: number; y: number; t: number; t0: number; z: number; color?: string }> = ({ x, y, t, t0, z, color = C.red }) => {
  const p = pop(t, t0, 0.35);
  if (p <= 0) return null;
  const pulse = ((t - t0) % 1.1) / 1.1;
  const r = 13 / z;
  return (
    <g transform={`translate(${x} ${y})`}>
      <circle r={r * (1 + pulse * 2.6)} fill="none" stroke={color} strokeWidth={3 / z} opacity={1 - pulse} />
      <circle r={r * p} fill={color} stroke={C.ink} strokeWidth={3 / z} />
    </g>
  );
};

const Label: React.FC<{ x: number; y: number; s: number; step: number; seed: number; text: string; sub?: string }> = ({ x, y, s, step, seed, text, sub }) => (
  <div style={{ position: 'absolute', left: x, top: y, transform: `${boilT(step, seed, 0.8)} scale(${s})`, transformOrigin: 'left bottom',
    fontFamily: FONT.head, fontSize: 50, color: C.paper, letterSpacing: 1.5, WebkitTextStroke: `10px ${C.ink}`, paintOrder: 'stroke fill',
    whiteSpace: 'nowrap', lineHeight: 1 }}>
    {text}
    {sub && <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 26, WebkitTextStroke: '0', color: C.yellow, textShadow: `3px 3px 0 ${C.ink}`, marginTop: 6, letterSpacing: 1 }}>{sub}</div>}
  </div>
);

export const MapEp02: React.FC<{ t: number; step: number }> = ({ t, step }) => {
  if (t < S.origin || t >= S.maths) return null;
  const { cx, cy, z } = camera(t);
  const oy = 860;
  const fill = prog(t, S.origin, 0.35);
  const usa = prog(t, T.that + 0.05, 0.25);
  const spain = prog(t, T.spanish - 0.05, 0.25);
  const arc = easeInOut(prog(t, T.spanish + 0.25, 0.7));
  const dim = t >= T.article - 0.05 ? 0.45 : 1;
  const sw = 1 / z;
  const scr = (p: [number, number]) => [540 + (p[0] - cx) * z, oy + (p[1] - cy) * z];
  const [ux, uy] = scr(P.dc);
  const [mx, my] = scr(P.madrid);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: dim, transform: boilT(step, 5, 0.5),
      WebkitMaskImage: 'linear-gradient(to bottom, transparent 240px, #000 340px, #000 1580px, transparent 1680px)',
      maskImage: 'linear-gradient(to bottom, transparent 240px, #000 340px, #000 1580px, transparent 1680px)' }}>
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <pattern id="hatch2" width={10} height={10} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <line x1={0} y1={0} x2={0} y2={10} stroke={C.ink} strokeWidth={2.2} opacity={0.22} />
          </pattern>
        </defs>
        <g transform={`translate(540 ${oy}) scale(${z}) translate(${-cx} ${-cy})`}>
          <path d={LAND} transform={`translate(${9 / z} ${11 / z})`} fill={C.navy} opacity={0.35 * fill} />
          <path d={LAND} fill="#E2DCD0" opacity={0.93 * fill} />
          <path d={LAND} fill="url(#hatch2)" opacity={0.25 * fill} />
          <path d={USA} fill={C.yellow} opacity={usa} stroke={C.ink} strokeWidth={2.2 * sw} />
          <path d={SPAIN} fill={C.red} opacity={spain} stroke={C.ink} strokeWidth={2.2 * sw} />
          <path d={LAND} fill="none" stroke={C.ink} strokeWidth={2.4 * sw} opacity={fill} />
          {arc > 0 && <path d={ARC} fill="none" stroke={C.red} strokeWidth={7 * sw} strokeLinecap="round" pathLength={1}
            strokeDasharray={`${arc} 1`} />}
          <Pin x={P.dc[0]} y={P.dc[1]} t={t} t0={T.that + 0.1} z={z} color={C.yellow} />
          <Pin x={P.madrid[0]} y={P.madrid[1]} t={t} t0={T.spanish} z={z} />
        </g>
      </svg>
      {usa > 0 && <Label x={ux + 40} y={uy - 190} s={pop(t, T.that + 0.05, 0.3)} step={step} seed={61} text="USA" sub="WHERE THE “$1B” LANDED" />}
      {spain > 0 && <Label x={mx - 60} y={my - 160} s={pop(t, T.spanish, 0.3)} step={step} seed={62} text="SPAIN" sub="WHERE IT STARTED" />}
    </div>
  );
};

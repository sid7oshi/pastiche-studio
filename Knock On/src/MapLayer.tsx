import React from 'react';
import { geoNaturalEarth1, geoPath, geoArea } from 'd3-geo';
import { feature } from 'topojson-client';
import land50 from 'world-atlas/land-50m.json';
import countries50 from 'world-atlas/countries-50m.json';
import indiaPov from './india_pov.json';
import { C, kf, prog, pop, clamp, easeInOut, boilT, snap } from './lib';
import { S, T } from './timing';
import { FONT } from './ui';

// Projection centred on the Pacific so Korea and the US share one frame.
const proj = geoNaturalEarth1().rotate([-175, 0]).scale(390).translate([540, 900]);
const path = geoPath(proj);
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const LAND = path(feature(land50 as any, (land50 as any).objects.land) as any) ?? '';
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const ctry = feature(countries50 as any, (countries50 as any).objects.countries) as any;
// Korea and the US are filled from world-atlas. India is filled from Natural Earth's official *India point of view*
// boundaries (public domain), so the outline matches the Survey of India map (all of J&K and Ladakh, Arunachal).
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const shape = (id: string) => path(ctry.features.find((f: any) => String(f.id) === id)) ?? '';
const KOREA = shape('410');
// d3 wants clockwise outer rings; re-wind any polygon that would otherwise cover the whole globe
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const rewind = (f: any) => {
  const g = f.geometry;
  const polys: number[][][][] = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  const fixed = polys.map((rings) => {
    const area = geoArea({ type: 'Polygon', coordinates: rings } as never);
    return area > 2 * Math.PI ? rings.map((r) => [...r].reverse()) : rings;
  });
  return { ...f, geometry: { type: 'MultiPolygon', coordinates: fixed } };
};
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const INDIA = path(rewind(indiaPov as any)) ?? '';
const USA = shape('840');

const pt = (lon: number, lat: number) => proj([lon, lat]) as [number, number];
const P = { korea: pt(127.4, 36.9), boise: pt(-116.2, 43.6), india: pt(78.5, 22.5) };
const MID: [number, number] = [(P.korea[0] + P.boise[0]) / 2 - 90, (P.korea[1] + P.boise[1]) / 2 + 40];

const visible = (t: number) => (t >= S.map && t < S.dram) || (t >= S.india && t < S.verdict);

const camera = (t: number) => {
  const keys = (i: 0 | 1 | 2): [number, number][] => {
    const v = (a: [number, number], z: number) => (i === 0 ? a[0] : i === 1 ? a[1] : z);
    const k = P.korea;
    return [
      [S.map, v(MID, 0.94)], [S.fab - 0.05, v(MID, 1.02)], [S.fab + 0.75, v([k[0], k[1] - 25], 5.2)], [S.dram, v([k[0], k[1] - 25], 5.5)],
      [S.india, v([k[0], k[1]], 2.0)], [S.india + 0.8, v([P.india[0] + 4, P.india[1] + 33], 2.4)], [S.verdict, v([P.india[0] + 4, P.india[1] + 33], 2.5)], // whole of India in y≈540–1020, above the cards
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

export const MapLayer: React.FC<{ t: number; step: number }> = ({ t, step }) => {
  if (!visible(t)) return null;
  const { cx, cy, z } = camera(t);
  const drawOn = easeInOut(prog(t, S.map, 0.75));
  const fill = prog(t, S.map + 0.35, 0.5);
  const korea = prog(t, T.nine - 0.05, 0.25);
  const usa = prog(t, T.three, 0.25);
  const dim = t >= S.fab + 0.9 && t < S.dram ? 0.38 : 1;
  const sw = 1 / z;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: dim, transform: boilT(step, 5, 0.5),
      // the map lives on the 3:4 stage (y 240..1680) and fades out at its edges
      WebkitMaskImage: 'linear-gradient(to bottom, transparent 240px, #000 340px, #000 1580px, transparent 1680px)',
      maskImage: 'linear-gradient(to bottom, transparent 240px, #000 340px, #000 1580px, transparent 1680px)' }}>
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <pattern id="hatch" width={10} height={10} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <line x1={0} y1={0} x2={0} y2={10} stroke={C.ink} strokeWidth={2.2} opacity={0.22} />
          </pattern>
        </defs>
        <g transform={`translate(540 ${t >= S.india ? 860 : 900}) scale(${z}) translate(${-cx} ${-cy})`}>
          {/* hard paper shadow */}
          <path d={LAND} transform={`translate(${9 / z} ${11 / z})`} fill={C.navy} opacity={0.35 * fill} />
          <path d={LAND} fill="#E2DCD0" opacity={0.93 * fill} />
          <path d={LAND} fill="url(#hatch)" opacity={0.25 * fill} />
          <path d={KOREA} fill={C.yellow} opacity={korea} stroke={C.ink} strokeWidth={2 * sw} />
          <path d={USA} fill={C.yellow} opacity={usa * (t < S.india ? 1 : 0)} stroke={C.ink} strokeWidth={2 * sw} />
          <path d={LAND} fill="none" stroke={C.ink} strokeWidth={2.4 * sw} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - drawOn} />
          {t < S.india && <Pin x={P.korea[0]} y={P.korea[1]} t={t} t0={T.nine} z={z} />}
          {t < S.fab && <Pin x={P.boise[0]} y={P.boise[1]} t={t} t0={T.three + 0.1} z={z} />}
          {t >= S.india && (
            <>
              <path d={INDIA} transform={`translate(${6 / z} ${7 / z})`} fill={C.navy} opacity={0.35 * prog(t, T.india2 - 0.05, 0.25)} />
              <path d={INDIA} fill={C.yellow} opacity={prog(t, T.india2 - 0.05, 0.25)} stroke={C.ink} strokeWidth={2.6 * sw} strokeLinejoin="round" />
              <path d={INDIA} fill="none" stroke={C.ink} strokeWidth={4 * sw} strokeLinejoin="round" pathLength={1} strokeDasharray="1 1"
                strokeDashoffset={1 - easeInOut(prog(t, T.india2 - 0.05, 0.6))} />
              <Pin x={P.india[0]} y={P.india[1]} t={t} t0={T.india2} z={z} />
            </>
          )}
        </g>
      </svg>
      {/* labels live in screen space so they stay crisp */}
      {t < S.fab && <MapLabels t={t} step={step} cx={cx} cy={cy} z={z} />}
      {t >= S.india && (() => {
        const [x, y] = toScreen(P.india, cx, cy, z, 860);
        const p = pop(t, T.india2, 0.3);
        return p > 0 ? <Label x={x + 34} y={y - 92} s={p} step={step} seed={61} text="INDIA" /> : null;
      })()}
    </div>
  );
};

const toScreen = (p: [number, number], cx: number, cy: number, z: number, oy = 900) => [540 + (p[0] - cx) * z, oy + (p[1] - cy) * z];

const Label: React.FC<{ x: number; y: number; s: number; step: number; seed: number; text: string; sub?: string; color?: string }> = ({
  x, y, s, step, seed, text, sub, color = C.ink,
}) => (
  <div style={{ position: 'absolute', left: x, top: y, transform: `${boilT(step, seed, 0.8)} scale(${s})`, transformOrigin: 'left bottom',
    fontFamily: FONT.head, fontSize: 50, color: C.paper, letterSpacing: 1.5, WebkitTextStroke: `10px ${color}`, paintOrder: 'stroke fill',
    whiteSpace: 'nowrap', lineHeight: 1 }}>
    {text}
    {sub && <div style={{ fontFamily: FONT.serif, fontSize: 40, WebkitTextStroke: '0', color: C.yellow, textShadow: `3px 4px 0 ${C.ink}`, marginTop: 4 }}>{sub}</div>}
  </div>
);

const MapLabels: React.FC<{ t: number; step: number; cx: number; cy: number; z: number }> = ({ t, step, cx, cy, z }) => {
  const [kx, ky] = toScreen(P.korea, cx, cy, z);
  const [bx, by] = toScreen(P.boise, cx, cy, z);
  const s1 = pop(t, T.three - 0.15, 0.3);
  const s2 = pop(t, T.three + 0.05, 0.3);
  const s3 = pop(t, T.companies, 0.3);
  return (
    <>
      {s1 > 0 && <Label x={kx + 36} y={ky - 330} s={s1} step={step} seed={51} text="SAMSUNG" sub="37.8%" />}
      {s2 > 0 && <Label x={kx + 60} y={ky + 40} s={s2} step={step} seed={52} text="SK HYNIX" sub="28.7%" />}
      {s3 > 0 && <Label x={bx - 120} y={by - 230} s={s3} step={step} seed={53} text="MICRON" sub="20.6%" />}
      <Share t={t} step={step} />
    </>
  );
};

/** Stacked share bar: three firms = 87% of world DRAM revenue (TrendForce, Q3 2026). */
const Share: React.FC<{ t: number; step: number }> = ({ t, step }) => {
  const p = pop(t, T.nine, 0.35);
  if (p <= 0) return null;
  const segs: [string, number, string][] = [['SAMSUNG', 37.8, C.yellow], ['SK HYNIX', 28.7, '#F6C945'], ['MICRON', 20.6, '#E9B93B'], ['OTHERS', 12.9, 'rgba(242,237,228,0.25)']];
  const fillP = clamp(prog(t, T.nine + 0.1, 1.6));
  let acc = 0;
  return (
    <div style={{ position: 'absolute', left: 90, top: 1190, width: 900, transform: `${boilT(step, 55, 0.7)} scale(${p})`, transformOrigin: 'left center' }}>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 16, fontFamily: FONT.sans, fontWeight: 800, color: C.paper, fontSize: 30, marginBottom: 12, textShadow: `3px 3px 0 ${C.navy}` }}>
        <span style={{ fontFamily: FONT.serif, fontSize: 84, color: C.yellow, fontWeight: 400 }}>{Math.round(87 * clamp(prog(snap(t), T.nine + 0.1, 1.6)))}%</span>
        <span>of the world&apos;s memory chips (DRAM)</span>
      </div>
      <div style={{ position: 'relative', height: 40, border: `4px solid ${C.ink}`, background: 'rgba(242,237,228,0.12)', boxShadow: `7px 8px 0 ${C.shadow}` }}>
        {segs.map(([n, v, col], i) => {
          const left = acc;
          acc += v;
          const w = Math.max(0, Math.min(v, fillP * 100 - left));
          return <div key={n} style={{ position: 'absolute', top: 0, bottom: 0, left: `${left}%`, width: `${w}%`, background: col, borderRight: i < 3 && w > 0 ? `3px solid ${C.ink}` : undefined }} />;
        })}
      </div>
    </div>
  );
};

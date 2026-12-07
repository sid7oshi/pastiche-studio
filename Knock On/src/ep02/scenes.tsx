import React from 'react';
import { Img, staticFile } from 'remotion';
import { C, pop, prog, clamp, easeOut, easeInOut, boilT, kf, snap } from '../lib';
import { Paper, Headline, Draw, Source, Credit, Domino, Highlighter, FONT, P } from '../ui';
import { T, S, FPS } from './timing';

export const GREEN = '#46C46E';
const inS = (t: number, a: number, b: number) => t >= a && t < b;
const ROCKSTAR = 'FOOTAGE: ROCKSTAR GAMES / TAKE-TWO';

/** Fair-use insert treatment: our frame, desaturated, dot screen, a blue cast. Never full-bleed, never with its audio. */
const Screen: React.FC<{ src: string; pos?: string; push?: number }> = ({ src, pos = 'center', push = 1 }) => (
  <>
    <Img src={staticFile(src)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos,
      transform: `scale(${push})`, filter: 'saturate(0.62) contrast(1.18) brightness(1.02)' }} />
    <div style={{ position: 'absolute', inset: 0, backgroundImage: 'radial-gradient(rgba(10,10,10,0.34) 1.3px, transparent 1.9px)', backgroundSize: '6px 6px', mixBlendMode: 'multiply' }} />
    <div style={{ position: 'absolute', inset: 0, background: C.blue, mixBlendMode: 'screen', opacity: 0.14 }} />
  </>
);
/** A trailer shot as an image sequence, picked by (posterized) time; rate < 1 slows it down. */
const clipSrc = (dir: string, n: number, t: number, t0: number, rate: number) => {
  const i = clamp(Math.floor((t - t0) * FPS * rate), 0, n - 1) + 1;
  return `rockstar/${dir}/f_${String(i).padStart(3, '0')}.jpg`;
};

/* ---------- 1 · HOOK: one game, a billion dollars ---------- */
const Hook: React.FC<P> = ({ t, step }) => {
  const art = pop(t, 0.1, 0.45);
  const post = pop(t, T.cost - 0.1, 0.4);
  const count = easeOut(prog(snap(t), T.billion, 1.1));
  const v = Math.round(1_000_000_000 * count / 1_000_000) * 1_000_000;
  const claim = t >= T.apparently ? pop(t, T.apparently, 0.22) : 0;
  return (
    <>
      {t < T.billion - 0.05 ? (
        <Headline t={t} step={step} words={[['ONE', 0.02], ['GAME', T.game, C.yellow]]} />
      ) : (
        <Headline t={t} step={step} words={[['$1', T.billion - 0.05, C.red], ['BILLION?', T.billion + 0.12, C.red]]} />
      )}
      <Paper x={70} y={540} w={560} h={380} rot={-4} s={art} step={step} seed={101} color={C.ink} border={`12px solid #F7F4EE`} radius={4}>
        <Screen src="rockstar/keyart.jpg" pos="28% 30%" push={1.05 + 0.05 * prog(t, 0, 5)} />
      </Paper>
      {art > 0 && <Credit text={ROCKSTAR} x={46} y={930} />}
      <Paper x={390} y={770} w={610} h={300} rot={3} s={post} step={step} seed={102} color={C.paper} radius={18} border={`5px solid ${C.ink}`}>
        <div style={{ position: 'absolute', left: 26, top: 22, width: 58, height: 58, borderRadius: 29, background: '#9aa3b5' }} />
        <div style={{ position: 'absolute', left: 100, top: 28, width: 210, height: 16, borderRadius: 8, background: C.ink, opacity: 0.75 }} />
        <div style={{ position: 'absolute', left: 100, top: 54, width: 140, height: 12, borderRadius: 6, background: C.ink, opacity: 0.3 }} />
        <div style={{ position: 'absolute', left: 26, right: 22, top: 98, fontFamily: FONT.kin, fontWeight: 700, fontSize: 31, color: C.ink, lineHeight: 1.2 }}>
          1.5M Americans called in sick for GTA 6. Cost to the economy:
        </div>
        <div style={{ position: 'absolute', left: 26, top: 196, fontFamily: FONT.serif, fontSize: 64, color: C.red, lineHeight: 1 }}>
          ${v.toLocaleString('en-US')}
        </div>
      </Paper>
      {claim > 0 && (
        <div style={{ position: 'absolute', left: 650, top: 640, transform: `${boilT(step, 105, 0.8)} rotate(-12deg) scale(${1.6 - 0.6 * claim})`,
          border: `8px solid ${C.red}`, color: C.red, fontFamily: FONT.head, fontSize: 76, padding: '0 22px', letterSpacing: 4, background: 'rgba(242,237,228,0.9)' }}>
          VIRAL CLAIM
        </div>
      )}
    </>
  );
};

/* ---------- 2 · 1.5 MILLION SICK DAYS? knock it down ---------- */
const Fake: React.FC<P> = ({ t, step }) => {
  const knock = t >= T.knock - 0.05;
  const phone = knock ? 0 : pop(t, S.fake + 0.05, 0.4);
  const toTracker = prog(t, S.origin - 0.35, 0.3);
  return (
    <>
      {!knock ? (
        <Headline t={t} step={step} size={96} words={[['1.5 MILLION', S.fake + 0.02, C.yellow], ['SICK', T.sick], ['DAYS?', T.sick + 0.18]]} />
      ) : (
        <Headline t={t} step={step} words={[['KNOCK', T.knock - 0.05], ['IT', T.knock + 0.14], ['DOWN', T.down, C.yellow]]} />
      )}
      {phone > 0 && (
        <>
          <Paper x={96} y={520} w={420} h={760} radius={54} rot={-3} s={phone} step={step} seed={110} color={C.ink} border={`14px solid ${C.ink}`}>
            <Screen src={clipSrc('beach', 44, t, S.fake + 0.05, 0.62)} pos="42% 50%" />
            <div style={{ position: 'absolute', left: 18, right: 18, top: 22, background: 'rgba(242,237,228,0.92)', borderRadius: 14, padding: '8px 14px',
              fontFamily: FONT.kin, fontWeight: 800, fontSize: 26, color: C.ink }}>
              “out sick”
            </div>
          </Paper>
          <Credit text={ROCKSTAR} x={64} y={1270} />
        </>
      )}
      {knock && (
        <div style={{ position: 'absolute', left: 0, right: 0, top: 860 - toTracker * 462, display: 'flex', justifyContent: 'center', gap: 34,
          transform: `scale(${1 - toTracker * 0.55})`, opacity: 1 - toTracker * 0.9 }}>
          {[1, 2, 3, 4, 5, 6].map((n, i) => {
            const s = pop(t, T.knock + 0.05 + i * 0.07, 0.32);
            return (
              <div key={n} style={{ transform: `translateY(${(1 - clamp(s)) * 300}px)`, opacity: s > 0 ? 1 : 0 }}>
                <Domino n={n} w={120} fall={0} step={step} seed={200 + i} />
              </div>
            );
          })}
        </div>
      )}
    </>
  );
};

/* ---------- 3 · ORIGIN: a Spanish article, no source ---------- */
const Origin: React.FC<P> = ({ t, step }) => {
  const card = pop(t, T.article - 0.05, 0.4);
  const box = prog(t, T.source - 0.05, 0.45);
  const q = pop(t, T.number, 0.3);
  return (
    <>
      <Headline t={t} step={step} size={96} words={[['WHERE', S.origin + 0.02], ['DID', T.first], ['$1B', T.first + 0.2, C.yellow], ['START?', T.spanish - 0.2]]} />
      {card > 0 && (
        <Paper x={120} y={760} w={840} h={560} rot={-2} s={card} step={step} seed={301} color={C.paper} radius={6} border={`5px solid ${C.ink}`}>
          <div style={{ position: 'absolute', left: 36, top: 26, fontFamily: FONT.serif, fontSize: 52, color: C.ink, letterSpacing: 1 }}>CADENA SER</div>
          <div style={{ position: 'absolute', right: 36, top: 44, fontFamily: FONT.sans, fontWeight: 800, fontSize: 26, color: C.ink, opacity: 0.6 }}>28 JUL 2025 · WEB</div>
          <div style={{ position: 'absolute', left: 36, right: 36, top: 100, height: 5, background: C.ink }} />
          {[0, 1, 2].map((i) => (
            <div key={i} style={{ position: 'absolute', left: 36, top: 132 + i * 42, width: [700, 640, 430][i], height: 22, borderRadius: 4, background: C.ink, opacity: 0.22 }} />
          ))}
          <div style={{ position: 'absolute', left: 36, top: 262, fontFamily: FONT.kin, fontWeight: 800, fontSize: 52, color: C.ink }}>
            <Highlighter p={prog(t, T.article + 0.2, 0.35)}>$1 BILLION</Highlighter>
          </div>
          <div style={{ position: 'absolute', left: 36, top: 350, fontFamily: FONT.sans, fontWeight: 800, fontSize: 26, color: C.ink, opacity: 0.55, letterSpacing: 1 }}>SOURCE FOR THE NUMBER:</div>
          <svg width={840} height={560} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
            <Draw d="M 40 400 C 260 394 520 398 790 402 C 796 450 794 488 788 528 C 520 534 260 530 44 526 C 38 486 40 444 40 400" p={box} width={8} />
          </svg>
          {q > 0 && (
            <div style={{ position: 'absolute', left: 0, width: '100%', top: 400, textAlign: 'center', fontFamily: FONT.head, fontSize: 104, color: C.red, lineHeight: '130px',
              transform: `${boilT(step, 302, 1)} scale(${q})` }}>?</div>
          )}
        </Paper>
      )}
      <Source t={t} step={step} t0={T.number + 0.1} t1={S.maths} text="POLITIFACT, 18 NOV 2026 (CITING CADENA SER)" />
    </>
  );
};

/* ---------- 4 · THE MATHS IS REAL (and the input is invented) ---------- */
const Maths: React.FC<P> = ({ t, step }) => {
  const sheet = pop(t, S.maths + 0.05, 0.4);
  const line = (t0: number) => ({ opacity: t >= t0 ? 1 : 0, transform: `translateX(${(1 - easeOut(prog(t, t0, 0.25))) * -30}px)`, filter: t >= t0 && t < t0 + 0.2 ? `blur(${(1 - prog(t, t0, 0.2)) * 6}px)` : undefined });
  const total = easeOut(prog(snap(t), T.b1, 0.5));
  const circle = prog(t, T.b1 + 0.12, 0.42);
  const note = pop(t, T.b1 + 0.4, 0.3);
  const num: React.CSSProperties = { fontFamily: FONT.serif, fontSize: 108, color: C.ink, lineHeight: 1 };
  const unit: React.CSSProperties = { fontFamily: FONT.sans, fontWeight: 800, fontSize: 34, color: C.ink, opacity: 0.6, marginLeft: 18, letterSpacing: 1 };
  return (
    <>
      <Headline t={t} step={step} words={[['THE', S.maths + 0.02], ['MATHS', T.maths + 0.05], ['IS', T.real - 0.1], ['REAL', T.real + 0.05, C.yellow]]} />
      <Paper x={110} y={520} w={860} h={860} rot={1.2} s={sheet} step={step} seed={401} color={C.paper} radius={6} border={`5px solid ${C.ink}`}
        style={{ backgroundImage: `linear-gradient(rgba(43,89,195,0.18) 2px, transparent 2px), linear-gradient(90deg, rgba(43,89,195,0.18) 2px, transparent 2px), url(${staticFile('img/paper.jpg')})`,
          backgroundSize: '48px 48px, 48px 48px, 512px' }}>
        <div style={{ position: 'absolute', left: 70, top: 60 }}>
          <div style={{ display: 'flex', alignItems: 'baseline', ...line(T.m15b) }}><span style={{ ...num, color: C.red }}>1.5 M</span><span style={{ ...unit, opacity: note > 0 ? 0 : 0.6 }}>WORKERS</span></div>
          <div style={{ display: 'flex', alignItems: 'baseline', marginTop: 28, ...line(T.eight) }}><span style={num}>× 8 h</span><span style={unit}>A WORKDAY</span></div>
          <div style={{ display: 'flex', alignItems: 'baseline', marginTop: 28, ...line(T.d83) }}><span style={num}>× $83.50</span><span style={unit}>OUTPUT / HOUR</span></div>
          <div style={{ width: 700, height: 8, background: C.ink, marginTop: 34, ...line(T.b1 - 0.15) }} />
          <div style={{ display: 'flex', alignItems: 'baseline', marginTop: 26, ...line(T.b1) }}>
            <span style={{ ...num, fontSize: 132 }}>= ${(1.0 * total).toFixed(1)} B</span>
          </div>
        </div>
        <svg width={860} height={860} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
          <Draw d="M 330 92 C 380 30 140 20 60 70 C 0 120 30 200 160 196 C 300 190 380 150 336 80" p={circle} width={9} />
        </svg>
        {note > 0 && (
          <div style={{ position: 'absolute', left: 360, top: 88, transform: `${boilT(step, 402, 1)} rotate(-4deg) scale(${note})`, transformOrigin: 'left center',
            fontFamily: FONT.head, fontSize: 50, color: C.red, letterSpacing: 1 }}>← NO SURVEY. NO STUDY.</div>
        )}
      </Paper>
      <Source t={t} step={step} t0={T.d83 + 0.2} t1={S.normal} text="US OUTPUT PER HOUR WORKED, 2023: OUR WORLD IN DATA VIA POLITIFACT" />
    </>
  );
};

/* ---------- 5 · A NORMAL DAY: 3.9 M are off anyway; and a day moved, not lost ---------- */
const Person: React.FC<{ color: string; s: number }> = ({ color, s }) => (
  <svg width={44} height={70} viewBox="0 0 44 70" style={{ transform: `scale(${s})`, transformOrigin: '50% 100%' }}>
    <circle cx={22} cy={12} r={10} fill={color} stroke={C.ink} strokeWidth={3} />
    <path d="M 6 66 L 8 34 Q 22 22 36 34 L 38 66 Z" fill={color} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
  </svg>
);
const Normal: React.FC<P> = ({ t, step }) => {
  const cal = t >= T.economists - 0.1;
  if (!cal) {
    const claimRow = t >= T.americans + 0.3;
    return (
      <>
        <Headline t={t} step={step} words={[['A', S.normal + 0.02], ['NORMAL', T.normal], ['DAY', T.normal + 0.25, C.yellow]]} />
        <div style={{ position: 'absolute', left: 120, top: 560, fontFamily: FONT.sans, fontWeight: 800, fontSize: 30, color: C.paper, letterSpacing: 1.5, textShadow: `3px 3px 0 ${C.navy}`,
          opacity: prog(t, T.m39, 0.2) }}>
          <span style={{ fontFamily: FONT.serif, fontSize: 84, color: C.yellow, fontWeight: 400, marginRight: 16 }}>3.9 M</span>OFF WORK · ANY WEEKDAY
        </div>
        <div style={{ position: 'absolute', left: 120, top: 680, width: 860, display: 'flex', flexWrap: 'wrap', gap: '10px 30px' }}>
          {Array.from({ length: 39 }, (_, i) => <Person key={i} color={C.yellow} s={pop(t, T.m39 + 0.04 * i, 0.25)} />)}
        </div>
        {claimRow && (
          <>
            <div style={{ position: 'absolute', left: 120, top: 1040, fontFamily: FONT.sans, fontWeight: 800, fontSize: 30, color: C.paper, letterSpacing: 1.5, textShadow: `3px 3px 0 ${C.navy}` }}>
              <span style={{ fontFamily: FONT.serif, fontSize: 84, color: C.red, fontWeight: 400, marginRight: 16 }}>1.5 M</span>THE VIRAL CLAIM
            </div>
            <div style={{ position: 'absolute', left: 120, top: 1160, width: 860, display: 'flex', flexWrap: 'wrap', gap: '10px 30px' }}>
              {Array.from({ length: 15 }, (_, i) => <Person key={i} color={C.red} s={pop(t, T.americans + 0.35 + 0.04 * i, 0.25)} />)}
            </div>
          </>
        )}
        <div style={{ position: 'absolute', left: 120, top: 1300, fontFamily: FONT.sans, fontWeight: 700, fontSize: 20, color: 'rgba(242,237,228,0.75)', letterSpacing: 1, opacity: prog(t, T.m39 + 0.3, 0.3) }}>1 FIGURE = 100,000 PEOPLE</div>
        <Source t={t} step={step} t0={T.m39 + 0.3} t1={T.economists} text="3.2% DAILY ABSENCE × 121 M FULL-TIME WORKERS · US BLS VIA POLITIFACT" />
      </>
    );
  }
  // calendar: a day off slid onto launch day, it wasn't added
  const days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
  const first = 16; // Mon 16 Nov 2026 … Sun 29 Nov
  const cell = (d: number): [number, number] => { const k = d - first; return [70 + (k % 7) * 110, 150 + Math.floor(k / 7) * 130]; };
  const xFrom = cell(27);
  const xTo = cell(19);
  const slide = easeInOut(prog(t, T.moved - 0.05, 0.5));
  const xPos: [number, number] = [xFrom[0] + (xTo[0] - xFrom[0]) * slide, xFrom[1] + (xTo[1] - xFrom[1]) * slide];
  const xs = pop(t, T.lose - 0.1, 0.3);
  return (
    <>
      <Headline t={t} step={step} words={[['LOST?', T.economists - 0.08, C.red], ['OR', T.lose + 0.3], ['MOVED?', T.moved - 0.05, C.yellow]]} />
      <Paper x={110} y={560} w={860} h={480} rot={-1.5} s={pop(t, T.economists - 0.08, 0.35)} step={step} seed={501} color={C.paper} radius={8} border={`5px solid ${C.ink}`}>
        <div style={{ position: 'absolute', left: 70, top: 22, fontFamily: FONT.head, fontSize: 52, color: C.ink, letterSpacing: 2 }}>NOVEMBER 2026</div>
        {days.map((d, i) => (
          <div key={d} style={{ position: 'absolute', left: 70 + i * 110, top: 96, width: 90, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 800, fontSize: 22, color: C.ink, opacity: 0.55 }}>{d}</div>
        ))}
        {Array.from({ length: 14 }, (_, k) => {
          const d = first + k;
          const [x, y] = cell(d);
          const launch = d === 19;
          return (
            <div key={d} style={{ position: 'absolute', left: x, top: y, width: 90, height: 110, borderRadius: 8, border: `4px solid ${C.ink}`,
              background: launch ? C.yellow : 'transparent', fontFamily: FONT.serif, fontSize: 46, color: C.ink, textAlign: 'center', lineHeight: '106px' }}>{d}</div>
          );
        })}
        {xs > 0 && (
          <svg width={860} height={480} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
            <g transform={`translate(${xPos[0] + 45} ${xPos[1] + 55}) scale(${xs})`}>
              <path d="M -34 -38 L 34 38 M 34 -38 L -34 38" stroke={C.red} strokeWidth={12} strokeLinecap="round" />
            </g>
          </svg>
        )}
        <div style={{ position: 'absolute', left: 70, top: 418, fontFamily: FONT.sans, fontWeight: 800, fontSize: 24, color: C.ink, opacity: prog(t, T.moved + 0.3, 0.3) }}>
          THU 19 NOV: LAUNCH DAY · A DAY OFF TAKEN EARLY ≈ NET ZERO
        </div>
      </Paper>
      <Source t={t} step={step} t0={T.economists + 0.4} t1={S.twist} text="ECONOMISTS N. HUNTINGTON-KLEIN & N. BLOOM (STANFORD) VIA POLITIFACT" />
    </>
  );
};

/* ---------- 6 · TWIST: the money changed hands ---------- */
const Twist: React.FC<P> = ({ t, step }) => {
  const tv = pop(t, S.twist + 0.05, 0.4);
  const v = 3.79 * easeOut(prog(snap(t), T.b379, 0.9));
  const stamp = t >= T.oneday ? pop(t, T.oneday, 0.25) : 0;
  return (
    <>
      <Headline t={t} step={step} words={[['MEANWHILE…', S.twist + 0.02, C.paper]]} />
      <Paper x={90} y={520} w={900} h={506} rot={-1.5} s={tv} step={step} seed={601} color={C.ink} radius={10} border={`16px solid #F7F4EE`}>
        <Screen src={clipSrc('neon', 45, t, S.twist + 0.05, 0.7)} pos="50% 55%" />
        <Img src={staticFile('rockstar/logo_vi.png')} style={{ position: 'absolute', right: 24, bottom: 18, width: 170, opacity: prog(t, T.gta2, 0.3), filter: 'drop-shadow(3px 4px 0 rgba(0,0,0,0.5))' }} />
      </Paper>
      {tv > 0 && <Credit text={ROCKSTAR} x={60} y={1030} />}
      {t >= T.b379 - 0.05 && (
        <div style={{ position: 'absolute', top: 1080, width: '100%', textAlign: 'center', transform: `${boilT(step, 602, 0.8)} scale(${pop(t, T.b379 - 0.05, 0.3)})` }}>
          <span style={{ fontFamily: FONT.serif, fontSize: 150, color: GREEN, textShadow: `6px 7px 0 ${C.navy}`, lineHeight: 1 }}>${v.toFixed(2)}B</span>
          <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 30, color: C.paper, letterSpacing: 2, textShadow: `3px 3px 0 ${C.navy}`, marginTop: 6 }}>DAY-ONE RETAIL SALES</div>
        </div>
      )}
      {stamp > 0 && (
        <div style={{ position: 'absolute', left: 540, top: 1292, transform: `${boilT(step, 603, 0.8)} rotate(6deg) scale(${1.6 - 0.6 * stamp})`,
          border: `8px solid ${GREEN}`, color: GREEN, fontFamily: FONT.head, fontSize: 64, padding: '0 18px', letterSpacing: 3, background: 'rgba(11,26,74,0.85)' }}>
          IN ONE DAY
        </div>
      )}
      <Source t={t} step={step} t0={T.b379 + 0.3} t1={S.verdict} text="TAKE-TWO INTERACTIVE; REUTERS, 20 NOV 2026" />
    </>
  );
};

/* ---------- 7 · VERDICT ---------- */
const Verdict: React.FC<P> = ({ t, step }) => {
  const st = t >= T.mostly ? pop(t, T.mostly, 0.22) : 0;
  const slam = t >= T.mostly ? 1.7 - 0.7 * clamp(easeOut(prog(t, T.mostly, 0.16))) : 0;
  const pills: [string, number, string, string][] = [
    ['NO STUDY BEHIND “1.5 M”', T.falseW + 0.3, C.paper, C.ink],
    ['3.9 M ARE OFF ANY DAY', T.money - 0.05, C.yellow, C.ink],
    ['MONEY MOVED, NOT LOST', T.changed, GREEN, C.ink],
  ];
  return (
    <>
      {t < T.mostly ? (
        <Headline t={t} step={step} words={[['SO…', S.verdict + 0.3], ['TRUE?', T.sickday, C.yellow]]} />
      ) : (
        <Headline t={t} step={step} words={[['VERDICT', T.mostly - 0.02]]} />
      )}
      {st > 0 && (
        <div style={{ position: 'absolute', left: 90, top: 540, width: 900, height: 200, transform: `${boilT(step, 801, 0.8)} rotate(-7deg) scale(${slam})`, transformOrigin: 'center' }}>
          <svg width={900} height={200} style={{ position: 'absolute', inset: 0 }}>
            <defs>
              <filter id="ink2" x="0" y="0" width="100%" height="100%">
                <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={7} result="n" />
                <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.3 1.38" result="m" />
                <feComposite in="SourceGraphic" in2="m" operator="in" />
              </filter>
            </defs>
            <g filter="url(#ink2)">
              <rect x={10} y={10} width={880} height={180} rx={18} fill="none" stroke={C.red} strokeWidth={14} />
              <rect x={30} y={30} width={840} height={140} rx={10} fill="none" stroke={C.red} strokeWidth={5} />
              <text x={450} y={142} textAnchor="middle" fontFamily="Anton" fontSize={124} fill={C.red} letterSpacing={6}>MOSTLY FALSE</text>
            </g>
          </svg>
        </div>
      )}
      {pills.map(([txt, t0, bg, fg], i) => {
        const s = pop(t, t0, 0.3);
        return s > 0 ? (
          <div key={txt} style={{ position: 'absolute', top: 790 + i * 92, width: '100%', display: 'flex', justifyContent: 'center' }}>
            <div style={{ transform: `${boilT(step, 810 + i, 0.8)} rotate(${[-2, 1.5, -1][i]}deg) scale(${s})`, background: bg, color: fg, border: `5px solid ${C.ink}`,
              padding: '6px 26px 4px', fontFamily: FONT.head, fontSize: 52, letterSpacing: 1, boxShadow: `7px 8px 0 ${C.shadow}` }}>
              {txt}
            </div>
          </div>
        ) : null;
      })}
      <Source t={t} step={step} t0={T.mostly + 0.3} t1={S.outro} text="FULL SOURCES IN THE DESCRIPTION" />
    </>
  );
};

/* ---------- 8 · OUTRO ---------- */
const Outro: React.FC<P> = ({ t, step }) => {
  const letters = 'KNOCK-ON'.split('');
  const next = pop(t, T.follow, 0.4);
  return (
    <>
      <div style={{ position: 'absolute', top: 560, width: '100%', display: 'flex', justifyContent: 'center', gap: 10 }}>
        {letters.map((ch, i) => {
          const t0 = S.outro + 0.1 + i * 0.07;
          const fall = 1 - easeInOut(prog(t, t0, 0.25));
          const dash = ch === '-';
          return (
            <div key={i} style={{ width: dash ? 60 : 108, height: 150, transformOrigin: '0% 100%', transform: `${boilT(step, 900 + i, 0.8)} rotate(${-80 * fall}deg)`,
              opacity: t < t0 ? 0 : 1, background: dash ? C.yellow : C.paper, border: `6px solid ${C.ink}`, borderRadius: 14, boxShadow: `8px 9px 0 ${C.shadow}`,
              fontFamily: FONT.head, fontSize: 104, textAlign: 'center', lineHeight: '140px', color: C.ink }}>
              {dash ? '' : ch}
            </div>
          );
        })}
      </div>
      <div style={{ position: 'absolute', top: 760, width: '100%', textAlign: 'center', fontFamily: FONT.serif, fontSize: 50, color: C.paper,
        opacity: prog(t, S.outro + 0.8, 0.3), transform: boilT(step, 920, 0.6), textShadow: `3px 3px 0 ${C.navy}` }}>
        Weird chains. Real facts.
      </div>
      {next > 0 && (
        <Paper x={150} y={880} w={780} h={190} rot={-1.5} s={next} step={step} seed={930} color={C.paper} radius={10} border={`6px solid ${C.ink}`}>
          <div style={{ position: 'absolute', left: 30, top: 22, background: C.red, color: C.paper, fontFamily: FONT.head, fontSize: 34, padding: '0 14px' }}>NEXT CHAIN</div>
          <div style={{ position: 'absolute', left: 30, right: 30, top: 74, fontFamily: FONT.sans, fontWeight: 800, fontSize: 40, color: C.ink, lineHeight: 1.15 }}>
            Is astrology making your wedding expensive?
          </div>
        </Paper>
      )}
      <div style={{ position: 'absolute', left: 330, right: 50, top: 1150, fontFamily: FONT.sans, fontWeight: 700, fontSize: 19, lineHeight: 1.5,
        color: 'rgba(242,237,228,0.82)', textAlign: 'right', opacity: prog(t, S.outro + 0.6, 0.4) }}>
        SOURCES: PolitiFact (18 Nov 2026) · US BLS · Our World in Data · Take-Two / Reuters (20 Nov 2026) · Cadena SER (28 Jul 2025)<br />
        FOOTAGE: Rockstar Games / Take-Two (GTA VI Trailer 1, key art) · fair-use commentary<br />
        MAP: Natural Earth · VOICE: ElevenLabs · FULL LIST IN DESCRIPTION
      </div>
    </>
  );
};

export const ScenesEp02: React.FC<P> = ({ t, step }) => (
  <>
    {inS(t, S.hook, S.fake) && <Hook t={t} step={step} />}
    {inS(t, S.fake, S.origin) && <Fake t={t} step={step} />}
    {inS(t, S.origin, S.maths) && <Origin t={t} step={step} />}
    {inS(t, S.maths, S.normal) && <Maths t={t} step={step} />}
    {inS(t, S.normal, S.twist) && <Normal t={t} step={step} />}
    {inS(t, S.twist, S.verdict) && <Twist t={t} step={step} />}
    {inS(t, S.verdict, S.outro) && <Verdict t={t} step={step} />}
    {inS(t, S.outro, S.end) && <Outro t={t} step={step} />}
  </>
);
export const _unused = { kf };

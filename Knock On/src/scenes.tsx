import React from 'react';
import { Img, staticFile } from 'remotion';
import { C, pop, prog, clamp, kf, easeOut, easeInOut, boilT, rand } from './lib';
import { T, S } from './timing';
import { Paper, Headline, Draw, Counter, Source, Credit, Domino, Highlighter, FONT, P } from './ui';

const inS = (t: number, a: number, b: number) => t >= a && t < b;

/** Halftone B&W photo fill (the Vox b-roll treatment) for cut-out cards. */
export const Halftone: React.FC<{ src: string; pos?: string; tint?: string; push?: number }> = ({ src, pos = 'center', tint = C.blue, push = 1 }) => (
  <>
    <Img src={staticFile(src)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos,
      transform: `scale(${push})`, filter: 'grayscale(1) contrast(1.4) brightness(1.06)' }} />
    <div style={{ position: 'absolute', inset: 0, backgroundImage: 'radial-gradient(rgba(10,10,10,0.4) 1.3px, transparent 1.8px)', backgroundSize: '6px 6px', mixBlendMode: 'multiply' }} />
    <div style={{ position: 'absolute', inset: 0, background: tint, mixBlendMode: 'screen', opacity: 0.16 }} />
  </>
);

/* ---------- 1 · HOOK: your next phone costs more ---------- */
const PhoneIllo: React.FC<{ t: number; step: number }> = ({ t, step }) => {
  const s = pop(t, 0.12, 0.45);
  return (
    <>
      <Paper x={110} y={540} w={360} h={680} radius={50} s={s} step={step} seed={101} rot={-3} color={C.ink} border={`10px solid ${C.ink}`}>
        <Halftone src="img/phone_redmi.jpg" push={1 + 0.04 * prog(t, 0, 5)} />
      </Paper>
      {s > 0 && <Credit text="PHOTO: JGBLUE1509 / WIKIMEDIA · CC0" x={64} y={1200} />}
    </>
  );
};
const PriceTag: React.FC<{ t: number; step: number }> = ({ t, step }) => {
  const s = pop(t, 0.5, 0.35);
  const up = t >= T.cost;
  const kick = up ? pop(t, T.cost, 0.3) : 1;
  return (
    <Paper x={330} y={600} w={250} h={120} radius={14} rot={14} s={s * (0.9 + 0.1 * kick)} step={step} seed={102} color={up ? C.red : C.yellow} border={`6px solid ${C.ink}`}>
      <div style={{ position: 'absolute', left: 18, top: 44, width: 22, height: 22, borderRadius: 11, background: C.ink }} />
      <div style={{ position: 'absolute', left: 56, right: 6, top: 4, fontFamily: FONT.serif, fontSize: up ? 70 : 78, color: up ? C.paper : C.ink, textAlign: 'center' }}>
        {up ? '₹₹₹' : '₹'}
      </div>
    </Paper>
  );
};
const Hook: React.FC<P> = ({ t, step }) => {
  const arrow = prog(t, T.more - 0.05, 0.35);
  const bubble = pop(t, T.chatgpt, 0.4);
  const hl = prog(t, T.chatgpt + 0.25, 0.3);
  return (
    <>
      {t < T.reason - 0.1 ? (
        <Headline t={t} step={step} words={[['YOUR', 0.02], ['NEXT', T.next], ['PHONE', T.phone, C.yellow]]} />
      ) : (
        <Headline t={t} step={step} words={[['BLAME', T.reason - 0.1], ['CHATGPT?', T.chatgpt, C.yellow]]} />
      )}
      <PhoneIllo t={t} step={step} />
      <PriceTag t={t} step={step} />
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, transform: boilT(step, 103, 1) }}>
        <Draw d="M 640 770 C 656 690 650 620 664 545 M 628 600 L 666 538 L 702 602" p={arrow} />
      </svg>
      {bubble > 0 && (
        <Paper x={590} y={850} w={370} h={124} radius={62} rot={-5} s={bubble} step={step} seed={104} color={C.paper} border={`6px solid ${C.ink}`}
          style={{ overflow: 'visible' }}>
          <div style={{ position: 'absolute', width: '100%', top: 20, textAlign: 'center', fontFamily: FONT.kin, fontWeight: 800, fontSize: 58, letterSpacing: -1, color: C.ink, lineHeight: '72px' }}>
            <Highlighter p={hl}>ChatGPT</Highlighter>
          </div>
        </Paper>
      )}
    </>
  );
};

/* ---------- 2 · SOUNDS FAKE? knock it down ---------- */
const Fake: React.FC<P> = ({ t, step }) => {
  const knock = t >= T.knock - 0.05;
  const wob = t >= T.domino ? Math.sin(prog(t, T.domino, 0.6) * Math.PI * 3) * (1 - prog(t, T.domino, 0.6)) : 0;
  const toTracker = prog(t, S.dc - 0.35, 0.3);
  return (
    <>
      {!knock ? (
        <Headline t={t} step={step} words={[['SOUNDS', S.fake + 0.02], ['FAKE?', T.fake, C.yellow]]} />
      ) : (
        <Headline t={t} step={step} words={[['KNOCK', T.knock - 0.05], ['IT', T.knock + 0.18], ['DOWN', T.knock + 0.38, C.yellow]]} />
      )}
      {knock && (
        <div style={{ position: 'absolute', left: 0, right: 0, top: 860 - toTracker * 462, display: 'flex', justifyContent: 'center', gap: 34,
          transform: `scale(${1 - toTracker * 0.55})`, opacity: 1 - toTracker * 0.9 }}>
          {[1, 2, 3, 4, 5, 6].map((n, i) => {
            const s = pop(t, T.knock + 0.05 + i * 0.09, 0.35);
            return (
              <div key={n} style={{ transform: `translateY(${(1 - clamp(s)) * 300}px) rotate(${i === 0 ? wob * 9 : 0}deg)`, opacity: s > 0 ? 1 : 0, transformOrigin: '100% 100%' }}>
                <Domino n={n} w={120} fall={0} active={i === 0 && t >= T.domino} step={step} seed={200 + i} />
              </div>
            );
          })}
        </div>
      )}
      {knock && (
        <div style={{ position: 'absolute', top: 1175, width: '100%', textAlign: 'center', fontFamily: FONT.serif, fontSize: 44, color: C.paper,
          opacity: prog(t, T.domino, 0.3), transform: boilT(step, 210, 0.6), textShadow: `3px 3px 0 ${C.navy}` }}>
          one domino at a time
        </div>
      )}
    </>
  );
};

/* ---------- 3 · DATA CENTRE (b-roll collage, credited) ---------- */
export const Photo: React.FC<{ src: string; x: number; y: number; w: number; h: number; rot: number; s: number; push: number; step: number; seed: number }> = ({
  src, x, y, w, h, rot, s, push, step, seed,
}) =>
  s <= 0 ? null : (
    <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, transform: `${boilT(step, seed, 1)} rotate(${rot}deg) scale(${s})`,
      border: '14px solid #F7F4EE', boxShadow: `12px 14px 0 ${C.shadow}`, overflow: 'hidden', background: '#ddd' }}>
      <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${push})`,
        filter: 'grayscale(1) contrast(1.45) brightness(1.06)' }} />
      <div style={{ position: 'absolute', inset: 0, backgroundImage: 'radial-gradient(rgba(10,10,10,0.42) 1.3px, transparent 1.8px)', backgroundSize: '6px 6px', mixBlendMode: 'multiply' }} />
      <div style={{ position: 'absolute', inset: 0, background: C.blue, mixBlendMode: 'screen', opacity: 0.18 }} />
    </div>
  );
const DataCentre: React.FC<P> = ({ t, step }) => {
  const s1 = pop(t, S.dc + 0.02, 0.4);
  const push = 1 + 0.1 * prog(t, S.dc, S.map - S.dc);
  const s2 = pop(t, T.memchips - 0.05, 0.4);
  const tag = pop(t, T.datac, 0.3);
  const circ = prog(t, T.memchips + 0.15, 0.4);
  const ram = pop(t, T.memchips + 0.3, 0.35);
  return (
    <>
      {t < T.datac - 0.1 ? (
        <Headline t={t} step={step} words={[['EVERY', S.dc + 0.04], ['AI', T.every + 0.36, C.yellow], ['ANSWER', T.every + 0.6]]} />
      ) : (
        <Headline t={t} step={step} words={[['RUNS', T.datac - 0.1], ['ON', T.datac + 0.1], ['MEMORY', T.memchips, C.yellow]]} />
      )}
      <Photo src="img/datacenter_racks_cc.jpg" x={70} y={520} w={860} h={580} rot={-3} s={s1} push={push} step={step} seed={301} />
      {s1 > 0 && <Credit text="PHOTO: CARL LENDER / WIKIMEDIA COMMONS · CC BY 2.0" x={44} y={1110} />}
      {tag > 0 && (
        <Paper x={120} y={1040} w={420} h={96} rot={-5} s={tag} step={step} seed={302} color={C.yellow} radius={4} border={`5px solid ${C.ink}`}>
          <div style={{ fontFamily: FONT.head, fontSize: 62, textAlign: 'center', lineHeight: '86px', color: C.ink }}>DATA CENTRE</div>
        </Paper>
      )}
      <Photo src="img/nersc_rack_closeup.jpg" x={600} y={700} w={380} h={560} rot={5} s={s2} push={1.05 + 0.05 * prog(t, T.memchips, 1.5)} step={step} seed={303} />
      {s2 > 0 && <Credit text="PHOTO: DERRICK COETZEE / WIKIMEDIA · CC0" x={1000} y={720} rot={90} />}
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, transform: boilT(step, 304, 1) }}>
        <Draw d="M 830 902 C 712 896 640 985 656 1088 C 673 1196 862 1228 944 1142 C 1004 1078 990 950 884 910 C 846 897 800 899 760 918" p={circ} color={C.yellow} width={11} />
      </svg>
      {ram > 0 && (
        <Paper x={470} y={1290} w={540} h={110} rot={3} s={ram} step={step} seed={305} color={C.paper} radius={6} border={`5px solid ${C.ink}`}>
          <div style={{ position: 'absolute', left: 16, top: 16, width: 160, height: 70, border: `4px solid ${C.ink}`, borderRadius: 4, overflow: 'hidden' }}>
            <Halftone src="img/ram_ddr5.jpg" tint="#2F8F5B" />
          </div>
          <div style={{ position: 'absolute', left: 190, top: 22, fontFamily: FONT.head, fontSize: 50, color: C.ink }}>MEMORY CHIPS</div>
        </Paper>
      )}
    </>
  );
};

/* ---------- 4 · map headline (the map itself is MapLayer) ---------- */
const MapHead: React.FC<P> = ({ t, step }) => (
  <>
    {t < T.three - 0.05 ? (
      <Headline t={t} step={step} words={[['9', T.nine, C.yellow], ['IN', T.nine + 0.2], ['10', T.nine + 0.45, C.yellow], ['CHIPS', T.nine + 0.9]]} />
    ) : (
      <Headline t={t} step={step} words={[['JUST', T.three - 0.3], ['3', T.three, C.yellow], ['COMPANIES', T.companies]]} />
    )}
    <Source t={t} step={step} t0={T.nine + 0.4} t1={S.fab} text="TRENDFORCE, DRAM REVENUE SHARE, Q3 2026" />
  </>
);

/* ---------- 5 · same factories, AI pays more ---------- */
const Fab: React.FC<P> = ({ t, step }) => {
  const fab = pop(t, T.factories - 0.1, 0.4);
  const phones = pop(t, T.phones2, 0.35);
  const ai = pop(t, T.ai3, 0.35);
  const money = t >= T.ai3 + 0.25;
  const switched = t >= T.followed;
  const laneP = easeOut(prog(t, T.phones2 + 0.1, 0.4));
  const laneA = easeOut(prog(t, T.ai3 + 0.1, 0.4));
  const xStamp = pop(t, T.money, 0.3);
  const chips = Array.from({ length: 10 }, (_, i) => i);
  return (
    <>
      {t < T.but - 0.05 ? (
        <Headline t={t} step={step} words={[['SAME', S.fab + 0.05], ['FACTORIES', T.factories, C.yellow]]} />
      ) : !switched ? (
        <Headline t={t} step={step} words={[['AI', T.ai3, C.yellow], ['PAYS', T.ai3 + 0.22], ['MORE', T.ai3 + 0.5]]} />
      ) : (
        <Headline t={t} step={step} words={[['FOLLOW', T.followed], ['THE', T.followed + 0.3], ['MONEY', T.money, C.yellow]]} />
      )}
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, transform: boilT(step, 401, 1) }}>
        {laneP > 0 && <path d="M 540 860 L 290 1090" stroke={switched ? 'rgba(242,237,228,0.35)' : C.paper} strokeWidth={8} strokeDasharray={switched ? '6 18' : '18 14'} strokeDashoffset={-t * 60} pathLength={undefined} opacity={laneP} fill="none" />}
        {laneA > 0 && <path d="M 540 860 L 790 1090" stroke={C.yellow} strokeWidth={switched ? 14 : 8} strokeDasharray="18 14" strokeDashoffset={-t * 60} opacity={laneA} fill="none" />}
        {chips.map((i) => {
          if (t < T.phones2 + 0.3) return null;
          const ph = ((t - T.phones2) * 0.9 + i / chips.length) % 1;
          // before the switch chips alternate lanes; after it, every chip goes to AI
          const toAI = switched ? true : t < T.ai3 + 0.2 ? false : i % 2 === 0;
          const x = 540 + (toAI ? 250 : -250) * ph;
          const y = 860 + 230 * ph;
          return <rect key={i} x={x - 14} y={y - 10} width={28} height={20} rx={3} fill="#2F8F5B" stroke={C.ink} strokeWidth={4} />;
        })}
      </svg>
      {fab > 0 && (
        <>
          <Paper x={320} y={520} w={440} h={250} s={fab} rot={-1.5} step={step} seed={402} color={C.ink} radius={6} border={`8px solid #F7F4EE`}>
            <Halftone src="img/fab_cleanroom.jpg" pos="30% 40%" push={1.04 + 0.05 * prog(t, S.fab, 2)} />
          </Paper>
          <Paper x={350} y={752} w={380} h={68} s={fab} rot={1.5} step={step} seed={406} color={C.yellow} radius={4} border={`5px solid ${C.ink}`}>
            <div style={{ fontFamily: FONT.head, fontSize: 42, textAlign: 'center', lineHeight: '58px', color: C.ink }}>MEMORY FAB · KOREA</div>
          </Paper>
          <Credit text="PHOTO: WHITE HOUSE · PUBLIC DOMAIN" x={786} y={530} rot={90} />
        </>
      )}
      {phones > 0 && (
        <Paper x={120} y={1090} w={340} h={190} s={phones} rot={-3} step={step} seed={403} color={switched ? '#B9B4AC' : C.paper} radius={8} border={`6px solid ${C.ink}`}>
          <div style={{ position: 'absolute', left: 18, top: 12, width: 86, height: 156, borderRadius: 14, border: `5px solid ${C.ink}`, overflow: 'hidden', opacity: switched ? 0.6 : 1 }}>
            <Halftone src="img/phone_redmi.jpg" />
          </div>
          <div style={{ position: 'absolute', left: 120, top: 54, fontFamily: FONT.head, fontSize: 70, color: C.ink }}>PHONES</div>
        </Paper>
      )}
      {xStamp > 0 && (
        <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, transform: `${boilT(step, 404, 1)}` }}>
          <Draw d="M 175 1110 L 405 1265 M 405 1110 L 175 1265" p={xStamp} color={C.red} width={16} />
        </svg>
      )}
      {ai > 0 && (
        <Paper x={620} y={1090} w={340} h={190} s={ai * (money ? 1 + 0.06 * pop(t, T.ai3 + 0.25, 0.3) : 1)} rot={3} step={step} seed={405} color={C.yellow} radius={8} border={`6px solid ${C.ink}`}>
          <div style={{ position: 'absolute', left: 18, top: 12, width: 120, height: 156, borderRadius: 6, border: `5px solid ${C.ink}`, overflow: 'hidden' }}>
            <Halftone src="img/nersc_rack_closeup.jpg" />
          </div>
          <div style={{ position: 'absolute', left: 170, top: 54, fontFamily: FONT.head, fontSize: 70, color: C.ink }}>AI</div>
        </Paper>
      )}
      {money && [0, 1, 2].map((i) => {
        const s = pop(t, T.ai3 + 0.3 + i * 0.12, 0.3);
        return s > 0 ? (
          <div key={i} style={{ position: 'absolute', left: 900 - i * 8, top: 1060 - i * 50, width: 110, height: 44, borderRadius: '50%', background: C.yellow,
            border: `5px solid ${C.ink}`, transform: `${boilT(step, 410 + i, 1)} scale(${s})`, boxShadow: `5px 6px 0 ${C.shadow}`,
            fontFamily: FONT.serif, fontSize: 30, textAlign: 'center', lineHeight: '36px' }}>$</div>
        ) : null;
      })}
    </>
  );
};

/* ---------- 6 · phone memory gets scarce, +50% ---------- */
const Dram: React.FC<P> = ({ t, step }) => {
  const sticks = [0, 1, 2, 3, 4, 5];
  const gone = [1, 2, 4, 5];
  const card = pop(t, T.jumped - 0.1, 0.4);
  const bar = easeOut(prog(t, T.jumped + 0.15, 0.7));
  const swipe = prog(t, T.fifty, 0.32);
  return (
    <>
      {t < T.scarce - 0.05 ? (
        <Headline t={t} step={step} words={[['PHONE', T.so1 + 0.3], ['MEMORY', T.so1 + 0.62, C.yellow]]} />
      ) : t < T.jumped - 0.1 ? (
        <Headline t={t} step={step} words={[['RUNS', T.scarce - 0.05], ['SHORT', T.scarce + 0.15, C.yellow]]} />
      ) : (
        <Headline t={t} step={step} words={[['PRICE', T.jumped - 0.1], ['JUMPS', T.jumped + 0.1, C.red]]} />
      )}
      <div style={{ position: 'absolute', top: 560 - card * 70, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 22 }}>
        {sticks.map((i) => {
          const s0 = pop(t, S.dram + 0.1 + i * 0.07, 0.3);
          const gi = gone.indexOf(i);
          const out = gi >= 0 ? clamp(prog(t, T.scarce + 0.05 + gi * 0.13, 0.18)) : 0;
          return (
            <div key={i} style={{ position: 'relative', width: 120, height: 300, transform: boilT(step, 600 + i, 0.8) }}>
              <div style={{ position: 'absolute', inset: 0, border: `4px dashed rgba(242,237,228,0.55)`, borderRadius: 8 }} />
              <div style={{ position: 'absolute', inset: 0, border: `5px solid ${C.ink}`, borderRadius: 6, boxShadow: `7px 8px 0 ${C.shadow}`, overflow: 'hidden',
                transform: `scale(${s0 * (1 - out)}) translateY(${-out * 60}px)`, opacity: 1 - out, background: '#2F8F5B' }}>
                <div style={{ position: 'absolute', left: -90, top: 90, width: 300, height: 120, transform: 'rotate(90deg)' }}>
                  <Halftone src="img/ram_ddr5.jpg" tint="#2F8F5B" />
                </div>
              </div>
            </div>
          );
        })}
      </div>
      {card > 0 && (
        <Paper x={110} y={870} w={860} h={500} rot={-2} s={card} step={step} seed={620} color={C.paper} radius={6}>
          <div style={{ position: 'absolute', left: 40, top: 30, fontFamily: FONT.sans, fontWeight: 800, fontSize: 28, letterSpacing: 2, color: C.ink, opacity: 0.7 }}>
            PHONE MEMORY PRICE · QUARTER ON QUARTER
          </div>
          {[['Q4 2025', 100, '#8E8A83'], ['Q1 2026', 150 * 1, C.red]].map(([lbl, v, col], i) => (
            <div key={String(lbl)} style={{ position: 'absolute', left: 50 + i * 160, bottom: 70, width: 120, height: (Number(v) / 150) * 300 * (i === 0 ? clamp(card) : bar),
              background: String(col), border: `5px solid ${C.ink}` }}>
              <div style={{ position: 'absolute', bottom: -52, width: 200, left: -40, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 800, fontSize: 24, color: C.ink }}>{lbl}</div>
            </div>
          ))}
          <div style={{ position: 'absolute', right: 50, top: 130 }}>
            <div style={{ position: 'relative' }}>
              <Highlighter p={swipe}><Counter t={t} t0={T.jumped + 0.15} dur={0.75} to={50} size={168} color={C.red} /></Highlighter>
            </div>
            <div style={{ position: 'relative', fontFamily: FONT.sans, fontWeight: 800, fontSize: 30, color: C.ink, textAlign: 'right' }}>in 3 months</div>
          </div>
        </Paper>
      )}
      <Source t={t} step={step} t0={T.jumped + 0.3} t1={S.india} text="COUNTERPOINT RESEARCH · MOBILE DRAM, Q1 2026" />
      {t >= S.dram + 0.1 && <Credit text="PHOTO: 4300STREETCAR / WIKIMEDIA · CC BY 4.0" x={1040} y={500} rot={90} />}
    </>
  );
};

/* ---------- 7 · India: +16%, budget phones +32% ---------- */
const India: React.FC<P> = ({ t, step }) => {
  const c1 = pop(t, T.rose - 0.1, 0.4);
  const c2 = pop(t, T.budget, 0.4);
  return (
    <>
      {t < T.budget - 0.05 ? (
        <Headline t={t} step={step} words={[['IN', S.india + 0.05], ['INDIA', T.india2, C.yellow]]} />
      ) : (
        <Headline t={t} step={step} words={[['BUDGET', T.budget], ['PHONES', T.budget + 0.3, C.yellow]]} />
      )}
      {c1 > 0 && (
        <Paper x={60} y={1060} w={460} h={300} rot={-2.5} s={c1} step={step} seed={701} color={C.paper} radius={6}>
          <div style={{ position: 'absolute', width: '100%', top: 26, textAlign: 'center' }}>
            <Counter t={t} t0={T.rose} dur={0.6} to={16} size={150} />
          </div>
          <div style={{ position: 'absolute', width: '100%', bottom: 30, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 800, fontSize: 27, color: C.ink, lineHeight: 1.25 }}>
            avg. smartphone price<br />Jan–Jun 2026
          </div>
        </Paper>
      )}
      {c2 > 0 && (
        <Paper x={560} y={1050} w={460} h={300} rot={2.5} s={c2} step={step} seed={702} color={C.yellow} radius={6}>
          <div style={{ position: 'absolute', width: '100%', top: 26, textAlign: 'center' }}>
            <Counter t={t} t0={T.budget + 0.2} dur={T.t32 + 0.35 - (T.budget + 0.2)} to={32} size={150} color={C.red} />
          </div>
          <div style={{ position: 'absolute', width: '100%', bottom: 30, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 800, fontSize: 27, color: C.ink, lineHeight: 1.25 }}>
            phones under ₹10,000<br />Jan–Jun 2026
          </div>
        </Paper>
      )}
      <Source t={t} step={step} t0={T.rose + 0.2} t1={S.verdict} text="COUNTERPOINT RESEARCH, SEP 2026" />
    </>
  );
};

/* ---------- 8 · VERDICT ---------- */
const Verdict: React.FC<P> = ({ t, step }) => {
  const st = t >= T.mostly ? pop(t, T.mostly, 0.22) : 0;
  const slam = t >= T.mostly ? 1.7 - 0.7 * clamp(easeOut(prog(t, T.mostly, 0.16))) : 0;
  const pills: [string, number, string, string][] = [
    ['NOT JUST CHATGPT', T.not, C.paper, C.ink],
    ['THE WHOLE AI BOOM', T.whole - 0.15, C.yellow, C.ink],
    ['+ A WEAKER RUPEE', T.plus, C.red, C.paper],
  ];
  return (
    <>
      {t < T.mostly ? (
        <Headline t={t} step={step} words={[['SO…', S.verdict + 0.3], ['TRUE?', T.did + 0.2, C.yellow]]} />
      ) : (
        <Headline t={t} step={step} words={[['VERDICT', T.mostly - 0.02]]} />
      )}
      {st > 0 && (
        <div style={{ position: 'absolute', left: 90, top: 540, width: 900, height: 200, transform: `${boilT(step, 801, 0.8)} rotate(-7deg) scale(${slam})`, transformOrigin: 'center' }}>
          <svg width={900} height={200} style={{ position: 'absolute', inset: 0 }}>
            <defs>
              <filter id="ink" x="0" y="0" width="100%" height="100%">
                <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={7} result="n" />
                <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.3 1.38" result="m" />
                <feComposite in="SourceGraphic" in2="m" operator="in" />
              </filter>
            </defs>
            <g filter="url(#ink)">
              <rect x={10} y={10} width={880} height={180} rx={18} fill="none" stroke={C.yellow} strokeWidth={14} />
              <rect x={30} y={30} width={840} height={140} rx={10} fill="none" stroke={C.yellow} strokeWidth={5} />
              <text x={450} y={142} textAnchor="middle" fontFamily="Anton" fontSize={128} fill={C.yellow} letterSpacing={6}>MOSTLY TRUE</text>
            </g>
          </svg>
        </div>
      )}
      {pills.map(([txt, t0, bg, fg], i) => {
        const s = pop(t, t0, 0.3);
        return s > 0 ? (
          <div key={txt} style={{ position: 'absolute', top: 790 + i * 92, width: '100%', display: 'flex', justifyContent: 'center' }}>
            <div style={{ transform: `${boilT(step, 810 + i, 0.8)} rotate(${[-2, 1.5, -1][i]}deg) scale(${s})`, background: bg, color: fg, border: `5px solid ${C.ink}`,
              padding: '6px 26px 4px', fontFamily: FONT.head, fontSize: 52, letterSpacing: 1, boxShadow: `7px 8px 0 ${C.shadow}`,
              textDecoration: i === 0 && t > T.whole - 0.15 ? 'line-through' : undefined, textDecorationThickness: 6, opacity: i === 0 && t > T.whole - 0.15 ? 0.75 : 1 }}>
              {txt}
            </div>
          </div>
        ) : null;
      })}
      <Source t={t} step={step} t0={T.plus + 0.2} t1={S.outro} text="COUNTERPOINT VIA ECONOMIC TIMES, 2026" />
    </>
  );
};

/* ---------- 9 · OUTRO: KNOCK-ON logo of falling tiles ---------- */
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
            Did GTA 6 cause a $1 billion sick day?
          </div>
        </Paper>
      )}
      <div style={{ position: 'absolute', left: 330, right: 50, top: 1150, fontFamily: FONT.sans, fontWeight: 700, fontSize: 19, lineHeight: 1.5,
        color: 'rgba(242,237,228,0.82)', textAlign: 'right', opacity: prog(t, S.outro + 0.6, 0.4) }}>
        SOURCES: Counterpoint Research (Q1 2026; Sep 2026) · TrendForce (Dec 2026) · Economic Times (2026)<br />
        PHOTOS: Carl Lender, CC BY 2.0 · Derrick Coetzee, CC0 · JGBlue1509, CC0 · 4300streetcar, CC BY 4.0 · White House, PD — via Wikimedia Commons<br />
        MAP: Natural Earth (India POV) · VOICE: ElevenLabs
      </div>
    </>
  );
};

/** All foreground scenes; hard cuts between them (Vox: cut on the idea, never dissolve). */
export const Scenes: React.FC<P> = ({ t, step }) => (
  <>
    {inS(t, S.hook, S.fake) && <Hook t={t} step={step} />}
    {inS(t, S.fake, S.dc) && <Fake t={t} step={step} />}
    {inS(t, S.dc, S.map) && <DataCentre t={t} step={step} />}
    {inS(t, S.map, S.fab) && <MapHead t={t} step={step} />}
    {inS(t, S.fab, S.dram) && <Fab t={t} step={step} />}
    {inS(t, S.dram, S.india) && <Dram t={t} step={step} />}
    {inS(t, S.india, S.verdict) && <India t={t} step={step} />}
    {inS(t, S.verdict, S.outro) && <Verdict t={t} step={step} />}
    {inS(t, S.outro, S.end) && <Outro t={t} step={step} />}
  </>
);
export const _unused = { kf, rand };

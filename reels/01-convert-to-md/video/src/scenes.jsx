import React from 'react';
import {Img, staticFile, random} from 'remotion';
import {C, HEAD, BODY, MONO, At, Headline, FileCard, Cursor, Ripple, ramp, mix, pop, glass, inOut} from './lib';

/* Each scene gets t (seconds since scene start), d (length) and cue (start of each spoken line, scene time). */

// 1 ─ "Imagine this. You put your files into AI. Processing takes a lot of time."
export const Imagine = ({t, cue}) => {
  const [c0, c1, c2] = cue;
  const up = ramp(t, c1 - 0.25, c1 + 0.35, inOut);
  const boxIn = pop(t, c1 - 0.15);
  const zoom = ramp(t, c2 - 1.0, c2 - 0.35, inOut) * (1 - ramp(t, c2 + 0.05, c2 + 0.6, inOut));
  const press = ramp(t, c2 - 0.3, c2 - 0.18) * (1 - ramp(t, c2 - 0.1, c2 + 0.02));
  const think = ramp(t, c2 + 0.15, c2 + 0.7);
  const cards = [
    ['PDF', 'report.pdf', -420, 420, c1 + 0.25, -14],
    ['PPT', 'slides.pptx', 560, 300, c1 + 0.55, 10],
    ['DOC', 'notes.docx', 1120, 620, c1 + 0.85, -6],
  ];
  const sx = 892, sy = 1165;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, transformOrigin: `${sx}px ${sy}px`,
        transform: `translate(${(540 - sx) * zoom}px, ${(880 - sy) * zoom}px) scale(${1 + zoom * 1.7})`}}>
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${mix(430, 0, up)}px) scale(${mix(1.45, 1, up)})`,
          transformOrigin: '540px 360px', opacity: 1 - think}}>
          <Headline t={t} at={c0} text="Imagine this." mark="this." />
        </div>
        <div style={{position: 'absolute', inset: 0, perspective: 1600, opacity: Math.min(1, boxIn) * (1 - think * 0.85),
          filter: `blur(${think * 8}px)`}}>
          <At y={950} w={920} h={580} style={{...glass(), transform: `translateY(${(1 - boxIn) * 500}px) rotateX(${mix(38, 8, boxIn) * (1 - zoom)}deg) rotateY(${Math.sin(t * 0.9) * 4 * (1 - zoom)}deg)`}}>
            <div style={{position: 'absolute', left: 44, top: 36, display: 'flex', gap: 14}}>
              {[C.red, C.warn, C.done].map((c) => <div key={c} style={{width: 20, height: 20, borderRadius: 20, background: c}} />)}
            </div>
            <div style={{position: 'absolute', left: 44, bottom: 42, right: 44, height: 112, borderRadius: 56, background: 'rgba(5,8,18,0.75)', border: `1px solid ${C.line}`}}>
              <div style={{position: 'absolute', left: 40, top: 36, fontFamily: BODY, fontSize: 34, color: C.sub}}>Ask AI to read this…</div>
              <div style={{position: 'absolute', right: 14, top: 13, width: 86, height: 86, borderRadius: 50, background: C.accent,
                transform: `scale(${1 - press * 0.2})`, color: '#fff', fontSize: 50, fontFamily: BODY, textAlign: 'center', lineHeight: '82px'}}>↑</div>
            </div>
          </At>
        </div>
        {cards.map(([k, n, fx, fy, at, rot], i) => {
          const p = ramp(t, at, at + 0.75, inOut);
          if (p <= 0) return null;
          return (
            <div key={k} style={{position: 'absolute', left: mix(fx, 200 + i * 236, p), top: mix(fy, 750, p) - Math.sin(p * Math.PI) * 180,
              opacity: 1 - think, transform: `perspective(900px) rotateY(${(1 - p) * 180 * (i % 2 ? 1 : -1)}deg) rotate(${rot * (1 - p) + (i - 1) * 3}deg)`}}>
              <FileCard kind={k} name={n} w={205} />
            </div>
          );
        })}
        {t > c2 - 1.1 && think < 0.5 ? <Cursor x={mix(1100, sx - 10, ramp(t, c2 - 1.1, c2 - 0.4))} y={mix(1500, sy - 6, ramp(t, c2 - 1.1, c2 - 0.4))} press={press} /> : null}
        <Ripple t={t} at={c2 - 0.18} x={sx} y={sy} size={300} />
      </div>
      {think > 0 ? (
        <>
          <At y={890} w={440} h={440} style={{opacity: think, transform: `scale(${mix(0.4, 1, pop(t, c2 + 0.15))})`}}>
            <div style={{position: 'absolute', inset: 0, borderRadius: '50%', transform: `rotate(${t * 220}deg)`,
              background: `conic-gradient(from 0deg, transparent, ${C.accent}, ${C.light}, transparent 75%)`,
              WebkitMaskImage: 'radial-gradient(circle, transparent 62%, black 63%)'}} />
            <div style={{position: 'absolute', inset: 40, borderRadius: '50%', ...glass({borderRadius: '50%'})}} />
            <div style={{position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center', fontFamily: MONO, fontSize: 92, color: C.text}}>
              0:{String(Math.floor(mix(3, 58, ramp(t, c2 + 0.2, c2 + 2.3, (x) => x)))).padStart(2, '0')}
            </div>
            <div style={{position: 'absolute', left: 0, right: 0, top: 262, textAlign: 'center', fontFamily: BODY, fontSize: 32, color: C.sub}}>
              reading{'.'.repeat(1 + (Math.floor(t * 3) % 3))}
            </div>
          </At>
          <Headline t={t} at={c2 + 0.2} text="Still processing..." mark="processing..." />
        </>
      ) : null}
    </>
  );
};

// 2 ─ "You go to check the usage, and it has consumed way more than required."
export const Usage = ({t, cue}) => {
  const [c0, c1] = cue;
  const enter = pop(t, 0.05);
  const click = c0 + 1.5;
  const zoom = ramp(t, click + 0.1, click + 0.8, inOut);
  const fill = mix(0.16, 0.2, ramp(t, 0.3, c1)) + ramp(t, c1 + 0.1, c1 + 1.0, inOut) * 0.74;
  const hot = ramp(t, c1 + 0.35, c1 + 0.8);
  const shake = t > c1 + 0.9 && t < c1 + 1.4 ? Math.sin(t * 90) * 12 * (1 - ramp(t, c1 + 0.9, c1 + 1.4)) : 0;
  const color = hot > 0.5 ? C.warn : C.accent;
  return (
    <>
      {t < c1 ? <Headline t={t} at={0.1} text="You check your usage." mark="usage." />
        : <Headline t={t} at={c1 + 0.2} text="A lot of it, gone." mark="gone." color={C.warn} />}
      <div style={{position: 'absolute', inset: 0, perspective: 1500}}>
        <At y={930} w={900} h={520} style={{...glass({border: `2px solid ${hot > 0.5 ? 'rgba(251,191,36,0.7)' : 'rgba(165,180,252,0.18)'}`}),
          transform: `translateX(${shake}px) scale(${mix(0.6, 1, enter) * (1 + zoom * 0.1)}) rotateY(${mix(-38, 0, zoom) + Math.sin(t) * 2}deg) rotateX(${mix(16, 0, zoom)}deg)`}}>
          <div style={{position: 'absolute', left: 60, top: 56, fontFamily: HEAD, fontWeight: 700, fontSize: 52, color: C.text}}>Usage limit</div>
          <div style={{position: 'absolute', left: 60, top: 132, fontFamily: BODY, fontSize: 32, color: C.sub}}>One file uploaded</div>
          <div style={{position: 'absolute', left: 60, right: 60, top: 250, height: 76, borderRadius: 40, background: 'rgba(5,8,18,0.8)', overflow: 'hidden'}}>
            <div style={{width: `${fill * 100}%`, height: '100%', borderRadius: 40, background: `linear-gradient(90deg, ${C.accent}, ${color})`, boxShadow: `0 0 50px ${color}`}} />
          </div>
          <div style={{position: 'absolute', left: 60 + 780 * 0.3, top: 226, height: 124, borderLeft: `4px dashed ${C.done}`, opacity: ramp(t, click + 0.3, click + 0.7)}} />
          <div style={{position: 'absolute', left: 60 + 780 * 0.3 - 140, width: 280, top: 370, textAlign: 'center', fontFamily: BODY, fontWeight: 600,
            fontSize: 30, color: C.done, opacity: ramp(t, click + 0.3, click + 0.7)}}>what you expected</div>
          <div style={{position: 'absolute', right: 60, top: 430, fontFamily: MONO, fontWeight: 700, fontSize: 36, color: C.warn, opacity: hot}}>what you got ↑</div>
        </At>
      </div>
      <Cursor x={mix(1080, 700, ramp(t, click - 0.8, click))} y={mix(1450, 940, ramp(t, click - 0.8, click))} press={ramp(t, click, click + 0.1) * (1 - ramp(t, click + 0.15, click + 0.25))} />
      <Ripple t={t} at={click + 0.1} x={705} y={945} />
    </>
  );
};

// 3 ─ "That limit is precious, exhausted for no reason, just on that PDF or PPT."
const Layer = ({z, label, color, children, p}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: 440, height: 560, borderRadius: 30, transformStyle: 'preserve-3d',
    transform: `translateZ(${z * p}px)`, background: 'rgba(24,35,61,0.82)', border: `2px solid ${color}`, boxShadow: '0 20px 60px rgba(0,0,0,0.4)'}}>
    {children}
    <div style={{position: 'absolute', right: -30, top: 30, padding: '10px 24px', borderRadius: 40, background: color, color: '#0B1120',
      fontFamily: BODY, fontWeight: 700, fontSize: 32, opacity: ramp(p, 0.4, 0.9)}}>{label}</div>
  </div>
);

export const Precious = ({t}) => {
  const [c1, c2] = [-0.5, 0.15];
  const explode = ramp(t, c2 + 0.2, c2 + 1.3, inOut);
  const toDoc = ramp(t, c2 - 0.3, c2 + 0.5, inOut);
  const level = mix(0.94, 0.1, ramp(t, c1, c2 + 2.4, (x) => x));
  const orbY = 720;
  return (
    <>
      <Headline t={t} at={0.05} text="And for what?" mark="what?" color={C.warn} />
      <At x={540} y={mix(orbY, 560, toDoc)} w={400} h={400} style={{borderRadius: '50%', overflow: 'hidden', ...glass({borderRadius: '50%'}),
        transform: `scale(${mix(0.3, 1, pop(t, 0.15)) * mix(1, 0.42, toDoc)})`}}>
        <div style={{position: 'absolute', left: -100, width: 600, height: 600, top: 400 - level * 400, borderRadius: '42%',
          background: `linear-gradient(${level < 0.4 ? C.warn : C.light}, ${level < 0.4 ? '#B45309' : C.accent})`, transform: `rotate(${t * 70}deg)`}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 165, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 58, color: '#fff', textShadow: '0 4px 20px rgba(0,0,0,.7)'}}>your limit</div>
      </At>
      {/* particles draining out of the orb into the two files */}
      {t > c1 - 0.2 && t < c2 + 0.3 ? Array.from({length: 34}).map((_, i) => {
        const p = (t * 0.9 + random(`d${i}`)) % 1;
        const side = i % 2 ? 1 : -1;
        const x = 540 + side * (Math.sin(p * Math.PI * 0.5) * 250 + Math.sin(p * 9 + i) * 14);
        return <div key={i} style={{position: 'absolute', left: x, top: mix(orbY + 160, 1130, p), width: 14, height: 14, borderRadius: 14,
          background: C.warn, boxShadow: `0 0 24px ${C.warn}`, opacity: Math.sin(p * Math.PI) * (1 - toDoc)}} />;
      }) : null}
      {['PDF', 'PPT'].map((k, i) => (
        <div key={k} style={{position: 'absolute', left: i ? 680 : 180, top: 1050, opacity: 1 - toDoc,
          transform: `scale(${pop(t, c1 - 0.1 + i * 0.15)}) rotate(${(i ? 1 : -1) * 6}deg)`}}>
          <FileCard kind={k} w={220} />
        </div>
      ))}
      {toDoc > 0 ? (
        <div style={{position: 'absolute', left: 320, top: 690, width: 440, height: 560, perspective: 2200, opacity: toDoc}}>
          <div style={{position: 'absolute', inset: 0, transformStyle: 'preserve-3d',
            transform: `rotateX(${mix(0, 52, explode)}deg) rotateZ(${mix(0, -34, explode) - ramp(t, c2 + 1.3, c2 + 3.2) * 8}deg) scale(${mix(1, 0.84, explode)})`}}>
            <Layer z={-230} p={explode} color={C.done} label="words">
              {Array.from({length: 9}).map((_, i) => <div key={i} style={{margin: '34px 40px 0', height: 18, width: 220 + (i % 3) * 60, borderRadius: 9, background: C.done, opacity: 0.8}} />)}
            </Layer>
            <Layer z={-40} p={explode} color={C.blue} label="layout">
              <div style={{position: 'absolute', left: 34, top: 110, width: 170, height: 400, border: `4px dashed ${C.blue}`, borderRadius: 18}} />
              <div style={{position: 'absolute', right: 34, top: 110, width: 170, height: 400, border: `4px dashed ${C.blue}`, borderRadius: 18}} />
            </Layer>
            <Layer z={150} p={explode} color={C.orange} label="images">
              <div style={{position: 'absolute', left: 50, top: 130, width: 250, height: 170, borderRadius: 18, background: `linear-gradient(135deg, ${C.orange}, ${C.red})`}} />
              <div style={{position: 'absolute', right: 50, bottom: 60, width: 190, height: 190, borderRadius: 100, background: `conic-gradient(${C.warn}, ${C.red}, ${C.accent}, ${C.warn})`}} />
            </Layer>
            <Layer z={340} p={explode} color={C.light} label="fonts">
              <div style={{position: 'absolute', left: 50, top: 180, fontFamily: HEAD, fontWeight: 700, fontSize: 200, color: C.light}}>Aa</div>
            </Layer>
          </div>
        </div>
      ) : null}
    </>
  );
};

// 4 ─ "Now this is where the MD format comes into play in AI models."
export const Enter = ({t, cue}) => {
  const flip = pop(t, 0.2, 11, 1);
  const zoom = ramp(t, 0.2, 4.8, (x) => x);
  return (
    <div style={{position: 'absolute', inset: 0, transform: `scale(${1 + zoom * 0.1})`, transformOrigin: '540px 900px'}}>
      <Headline t={t} at={0.15} text="Enter: MD" mark="MD" size={120} />
      <Ripple t={t} at={0.55} x={540} y={900} size={1100} n={5} />
      <Ripple t={t} at={2.2} x={540} y={900} size={900} n={4} />
      <svg width="1080" height="1920" style={{position: 'absolute', inset: 0}}>
        {[[190, 690], [890, 690], [190, 1180], [890, 1180]].map(([x, y], i) => (
          <path key={i} d={`M 540 900 C ${540} ${y}, ${x} ${900}, ${x} ${y}`} fill="none" stroke={C.light} strokeWidth="4" strokeLinecap="round"
            pathLength="1" strokeDasharray="1" strokeDashoffset={1 - ramp(t, 1.4 + i * 0.16, 2.3 + i * 0.16)} opacity="0.55" />
        ))}
      </svg>
      {[['AI chat', 190, 690], ['AI agents', 890, 690], ['your notes', 190, 1180], ['your docs', 890, 1180]].map(([s, x, y], i) => (
        <At key={s} x={x} y={y} w={260} h={96} style={{...glass({borderRadius: 48}), transform: `scale(${pop(t, 2.0 + i * 0.16)})`,
          fontFamily: BODY, fontWeight: 600, fontSize: 36, color: C.text, textAlign: 'center', lineHeight: '96px'}}>{s}</At>
      ))}
      <div style={{position: 'absolute', inset: 0, perspective: 1200}}>
        <At y={900} w={360} h={360} style={{borderRadius: 86, background: `linear-gradient(145deg, #818CF8, #4338CA)`,
          boxShadow: `0 0 ${110 + Math.sin(t * 4) * 30}px rgba(99,102,241,0.85), inset 0 3px 0 rgba(255,255,255,0.35)`,
          transform: `scale(${mix(0.2, 1, flip)}) rotateY(${(1 - flip) * -200}deg) translateY(${Math.sin(t * 2) * 10}px)`,
          fontFamily: MONO, fontWeight: 700, fontSize: 150, color: '#fff', textAlign: 'center', lineHeight: '360px'}}>.md</At>
      </div>
    </div>
  );
};

// 5 ─ "MD means Markdown. Plain text with headings and lists, so much less to read."
const SRC = ['# Project plan', '', '## Goals', '- Ship the app', '- Tell people'];
export const Md = ({t, cue}) => {
  const [c0, c1, c2] = cue;
  const chars = Math.floor(ramp(t, c0 + 0.25, c2 - 0.1, (x) => x) * SRC.join('\n').length);
  const typed = SRC.join('\n').slice(0, chars).split('\n');
  const cmp = ramp(t, c2, c2 + 0.55, inOut);
  return (
    <>
      {t < c2 ? <Headline t={t} at={0.1} text="MD refers to Markdown" mark="Markdown" />
        : <Headline t={t} at={c2 + 0.05} text="Easier. Faster." mark="Faster." color={C.done} />}
      <div style={{position: 'absolute', inset: 0, perspective: 1600, opacity: 1 - cmp,
        transform: `scale(${1 - cmp * 0.3}) translateY(${-cmp * 120}px)`}}>
        <At y={890} w={900} h={640} style={{...glass(), transform: `rotateY(${mix(34, -5, pop(t, 0.1))}deg) rotateX(${5}deg)`}}>
          <div style={{position: 'absolute', left: 48, top: 30, fontFamily: MONO, fontSize: 30, color: C.sub}}>plan.md</div>
          <div style={{position: 'absolute', left: 60, top: 120, fontFamily: MONO, fontSize: 60, lineHeight: 1.6, color: C.text, whiteSpace: 'pre'}}>
            {typed.map((l, i) => {
              const m = l.match(/^(#+|-)(.*)$/);
              return (
                <div key={i} style={{minHeight: 96}}>
                  {m ? <><span style={{color: C.light, fontWeight: 700}}>{m[1]}</span>{m[2]}</> : l}
                  {i === typed.length - 1 && Math.floor(t * 3) % 2 === 0 ? <span style={{color: C.accent}}>▍</span> : null}
                </div>
              );
            })}
          </div>
        </At>
      </div>
      {cmp > 0 ? (
        <>
          {[['PDF page', 270, ['text', 'picture'], C.warn], ['Markdown', 810, ['text'], C.done]].map(([title, x, blocks, col], k) => (
            <React.Fragment key={title}>
              {blocks.map((b, i) => {
                const p = pop(t, c2 + 0.15 + k * 0.25 + i * 0.22);
                const h = b === 'picture' ? 340 : 170;
                return (
                  <At key={b} x={x} y={1210 - (i ? 170 + 18 : 0) - h / 2 - (1 - p) * 500} w={340} h={h} style={{opacity: Math.min(1, p * 1.5),
                    borderRadius: 30, background: `linear-gradient(160deg, ${col}, ${col}99)`, boxShadow: `0 0 50px ${col}55`,
                    fontFamily: HEAD, fontWeight: 700, fontSize: 50, color: '#0B1120', textAlign: 'center', lineHeight: `${h}px`}}>{b}</At>
                );
              })}
              <At x={x} y={1265} w={400} h={60} style={{fontFamily: BODY, fontWeight: 600, fontSize: 40, color: C.text, textAlign: 'center', opacity: cmp}}>{title}</At>
            </React.Fragment>
          ))}
        </>
      ) : null}
    </>
  );
};

// 6 ─ "But who's going to retype all that?"
export const Retype = ({t, d}) => {
  const push = ramp(t, 0, d, (x) => x);
  return (
    <>
      <Headline t={t} at={0.05} text="Every single time?" mark="single" color={C.warn} />
      <div style={{position: 'absolute', inset: 0, perspective: 1100, perspectiveOrigin: '50% 42%'}}>
        <div style={{position: 'absolute', inset: 0, transformStyle: 'preserve-3d', transform: `translateZ(${push * 260}px)`}}>
          {Array.from({length: 22}).map((_, k) => {
            const i = 21 - k;
            const p = pop(t, i * 0.025);
            return (
              <div key={i} style={{position: 'absolute', left: 250 + i * 78, top: 620 - i * 30, width: 440, height: 580, borderRadius: 24,
                background: i ? `rgb(${190 - i * 7},${196 - i * 7},${214 - i * 6})` : '#F4F6FB', boxShadow: '0 20px 50px rgba(0,0,0,0.45)',
                transform: `translateZ(${-i * 90}px) translateY(${(1 - p) * 700}px)`, opacity: Math.min(1, p)}}>
                {Array.from({length: 11}).map((_, j) => (
                  <div key={j} style={{margin: '30px 40px 0', height: 16, width: 240 + random(`r${i}-${j}`) * 120, borderRadius: 8, background: '#64748B', opacity: i ? 0.5 : 0.28}} />
                ))}
                {!i && Math.floor(t * 4) % 2 === 0 ? <div style={{position: 'absolute', left: 40, top: 26, width: 10, height: 60, background: C.accent}} /> : null}
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
};

// 7 ─ "Nobody. So I built an app. Drop your files in, and out comes Markdown."
const SHOT_W = 1000, S = SHOT_W / 1244;
export const App = ({t, cue}) => {
  const [c0, c1, c2] = cue;
  const up = ramp(t, c2 - 0.1, c2 + 0.4, inOut);
  const fly = ramp(t, c2 + 0.9, c2 + 1.8, inOut);
  const slam = 1 - ramp(t, c0 + 0.55, c0 + 0.85, inOut);
  const win = pop(t, c0 + 0.6);
  const startAt = c1 + 2.9;
  const zoom = ramp(t, startAt - 0.55, startAt - 0.1, inOut) * (1 - ramp(t, startAt + 0.25, startAt + 0.65, inOut));
  const done = t > startAt + 0.45;
  const out = pop(t, startAt + 0.65);
  const left = 40, top = 540;
  const bx = left + 1152 * S, by = top + 775 * S;
  return (
    <>
      {slam > 0 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 760, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 210, color: C.text,
          opacity: slam, transform: `scale(${mix(2.0, 1, pop(t, 0, 14)) * mix(1.25, 1, slam)})`}}><span style={{fontSize: 130}}>Windows users,</span></div>
      ) : null}
      {t > c0 + 0.6 ? <div style={{opacity: (1 - Math.min(1, zoom * 3)) * (1 - up)}}><Headline t={t} at={c0 + 0.7} text="We built an app." mark="an app." /></div> : null}
      <div style={{position: 'absolute', inset: 0, transformOrigin: `${bx}px ${by}px`,
        transform: `translate(${(540 - bx) * zoom}px, ${(900 - by) * zoom}px) scale(${1 + zoom * 1.5})`}}>
        <div style={{position: 'absolute', inset: 0, perspective: 1700, opacity: Math.min(1, win) * (1 - out * 0.45) * (1 - up)}}>
          <Img src={staticFile(done ? 'shots/done.png' : 'shots/queued.png')} style={{position: 'absolute', left, top, width: SHOT_W, borderRadius: 18,
            border: '1px solid rgba(165,180,252,0.35)', boxShadow: '0 50px 120px rgba(0,0,0,0.7), 0 0 90px rgba(99,102,241,0.35)',
            transform: `translateY(${(1 - win) * 900}px) rotateX(${mix(40, 9, win) * (1 - zoom)}deg) rotateY(${mix(-24, 7, ramp(t, c0 + 0.6, startAt)) * (1 - zoom)}deg)`}} />
        </div>
        {['PDF', 'PPT', 'DOC', 'XLS'].map((k, i) => {
          const p = ramp(t, c1 + i * 0.14, c1 + 0.65 + i * 0.14, inOut);
          if (p <= 0 || p >= 1) return null;
          return (
            <div key={k} style={{position: 'absolute', left: mix(i % 2 ? 1100 : -220, 180, p), top: mix(380 + i * 80, 810, p) - Math.sin(p * Math.PI) * 120,
              transform: `scale(${1 - p * 0.55}) rotate(${(1 - p) * (i % 2 ? 40 : -40)}deg)`, opacity: 1 - ramp(p, 0.85, 1)}}>
              <FileCard kind={k} w={180} />
            </div>
          );
        })}
        {t > startAt - 0.6 && t < startAt + 0.7 ? <Cursor x={mix(900, bx - 12, ramp(t, startAt - 0.6, startAt - 0.05))} y={mix(1550, by - 8, ramp(t, startAt - 0.6, startAt - 0.05))}
          press={ramp(t, startAt, startAt + 0.08) * (1 - ramp(t, startAt + 0.12, startAt + 0.22))} /> : null}
        <Ripple t={t} at={startAt + 0.02} x={bx} y={by} size={300} />
      </div>
      {up > 0 ? (
        <>
          <Headline t={t} at={c2 + 0.1} text="Upload without the fear." mark="without the fear." color={C.done} />
          <At y={1060} w={900} h={300} style={{...glass(), opacity: up, transform: `translateY(${(1 - up) * 300}px)`}}>
            <div style={{position: 'absolute', left: 50, top: 40, fontFamily: HEAD, fontWeight: 700, fontSize: 40, color: C.text}}>Usage limit</div>
            <div style={{position: 'absolute', left: 50, right: 50, top: 120, height: 56, borderRadius: 30, background: 'rgba(5,8,18,0.8)'}}>
              <div style={{width: `${8 + ramp(t, c2 + 1.8, c2 + 2.8) * 9}%`, height: '100%', borderRadius: 30, background: C.done, boxShadow: `0 0 40px ${C.done}`}} />
            </div>
          </At>
          <Ripple t={t} at={c2 + 1.75} x={540} y={1060} color={C.done} size={800} />
          <At y={720} w={760} h={240} style={{...glass(), transform: `scale(${pop(t, c2 + 1.75)})`}}>
            <div style={{position: 'absolute', left: 44, top: 44, width: 152, height: 152, borderRadius: 30, background: C.accent, color: '#fff', textAlign: 'center',
              fontFamily: MONO, fontWeight: 700, fontSize: 54, lineHeight: '152px'}}>.md</div>
            <div style={{position: 'absolute', left: 232, top: 58, fontFamily: MONO, fontSize: 48, color: C.text}}>report.md</div>
            <div style={{position: 'absolute', left: 232, top: 138, fontFamily: BODY, fontWeight: 600, fontSize: 36, color: C.done}}>✓ uploaded to AI</div>
          </At>
        </>
      ) : null}
      {out > 0 ? (
        <>
          <Ripple t={t} at={startAt + 0.75} x={540} y={960} size={900} n={4} />
          <div style={{position: 'absolute', left: 385, top: mix(mix(740, 500, up), 930, fly), opacity: 1 - ramp(fly, 0.8, 1),
            transform: `scale(${out * (1 - fly * 0.6)}) rotate(${(1 - out) * -25 + Math.sin(t * 2.2) * 4}deg)`, filter: 'drop-shadow(0 0 60px rgba(99,102,241,0.9))'}}>
            <FileCard kind="MD" name="report.md" w={310} />
          </div>
        </>
      ) : null}
    </>
  );
};

// 8 ─ "It comes with a combiner that allows multiple MD files to be combined into one. How cool is that?"
export const Combine = ({t, cue}) => {
  const [c0, c1] = cue;
  const join = ramp(t, c0 + 2.3, c0 + 3.4, inOut);
  const out = pop(t, c0 + 3.2, 10);
  const spots = [[190, 700, -14], [540, 640, 3], [890, 700, 13], [330, 1090, 8], [750, 1090, -9]];
  const names = ['report.md', 'slides.md', 'notes.md', 'plan.md', 'data.md'];
  return (
    <>
      {t < c1 ? <Headline t={t} at={0.1} text="Many files. One upload." mark="One upload." color={C.done} />
        : <Headline t={t} at={c1} text="How cool is that?" mark="cool" size={100} />}
      {spots.map(([x, y, r], i) => {
        const p = pop(t, 0.2 + i * 0.22);
        return (
          <div key={i} style={{position: 'absolute', left: mix(x, 540, join) - 105, top: mix(y, 900, join) - 132 + Math.sin(t * 2 + i) * 12 * (1 - join),
            opacity: Math.min(1, p) * (1 - ramp(join, 0.8, 1)), transform: `scale(${p * (1 - join * 0.35)}) rotate(${r * (1 - join) + join * 360}deg)`}}>
            <FileCard kind="MD" name={names[i]} w={210} />
          </div>
        );
      })}
      {out > 0 ? (
        <>
          <Ripple t={t} at={c0 + 3.3} x={540} y={900} size={1000} n={4} />
          <div style={{position: 'absolute', left: 355, top: 670, transform: `scale(${out}) translateY(${Math.sin(t * 2.4) * 10}px)`, filter: 'drop-shadow(0 0 70px rgba(99,102,241,0.9))'}}>
            <FileCard kind="MD" name="Combined.md" w={370} />
          </div>
        </>
      ) : null}
    </>
  );
};

// 9 ─ "It completely runs offline. No internet required."
export const Offline = ({t}) => (
  <div style={{position: 'absolute', inset: 0, perspective: 1400}}>
    <Headline t={t} at={0.05} text="Runs fully offline." mark="offline." color={C.done} />
    <Ripple t={t} at={0.35} x={540} y={900} color={C.done} size={900} />
    <div style={{position: 'absolute', left: 170, top: 650, width: 740, height: 470, borderRadius: 30, border: `10px solid ${C.line}`, background: C.surface,
      transform: `rotateX(${mix(60, 6, pop(t, 0.1))}deg)`}}>
      <Img src={staticFile('shots/done.png')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top', borderRadius: 20}} />
    </div>
    <div style={{position: 'absolute', left: 100, top: 1118, width: 880, height: 28, borderRadius: '0 0 30px 30px', background: C.line}} />
    <div style={{position: 'absolute', left: 230, top: 1200, width: 620, height: 96, borderRadius: 50, background: C.done, color: '#052E1C', textAlign: 'center',
      fontFamily: BODY, fontWeight: 700, fontSize: 40, lineHeight: '96px', transform: `scale(${pop(t, 1.3)})`}}>✓ no internet required</div>
  </div>
);

// 10 ─ "Want it? Comment MD."
export const Cta = ({t, cue}) => {
  const [c0, c1] = cue;
  const word = c1;
  const send = c1 + 1.3;
  const typed = 'MD'.slice(0, Math.floor(ramp(t, word + 0.35, word + 0.75, (x) => x) * 2.01));
  const icon = pop(t, 0.05, 10, 1);
  return (
    <>
      <Ripple t={t} at={0.2} x={540} y={600} size={900} n={4} />
      <Ripple t={t} at={send + 0.05} x={892} y={1225} size={500} n={4} />
      <Img src={staticFile('shots/icon.png')} style={{position: 'absolute', left: 420, top: 480, width: 240, height: 240, transform: `scale(${icon}) rotate(${(1 - icon) * -60}deg)`, filter: 'drop-shadow(0 0 60px rgba(99,102,241,0.9))'}} />
      <Headline t={t} at={c0} text="Ready to try it out?" y={790} size={82} />
      <Headline t={t} at={word} text={'Comment "MD"'} mark={'"MD"'} y={920} size={104} />
      <Headline t={t} at={c1 + 1.1} text="and I'll send you the link directly" y={1060} size={42} />
      <div style={{position: 'absolute', left: 100, top: 1165, width: 880, height: 120, ...glass({borderRadius: 60}), transform: `translateY(${(1 - pop(t, word + 0.1)) * 400}px)`, opacity: Math.min(1, pop(t, word + 0.1))}}>
        <div style={{position: 'absolute', left: 46, top: 36, fontFamily: BODY, fontWeight: typed ? 700 : 400, fontSize: 40, color: typed ? C.text : C.sub}}>{typed || 'Add a comment…'}</div>
        <div style={{position: 'absolute', right: 20, top: 16, width: 144, height: 88, borderRadius: 50, background: C.accent, color: '#fff', textAlign: 'center',
          fontFamily: BODY, fontWeight: 700, fontSize: 36, lineHeight: '88px', transform: `scale(${1 - ramp(t, send, send + 0.08) * (1 - ramp(t, send + 0.1, send + 0.2)) * 0.2})`}}>Post</div>
      </div>
      <Cursor x={mix(1100, 880, ramp(t, send - 0.6, send))} y={mix(1600, 1220, ramp(t, send - 0.6, send))} press={ramp(t, send, send + 0.08) * (1 - ramp(t, send + 0.1, send + 0.2))} />
    </>
  );
};

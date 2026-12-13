import React from 'react';
import {Easing, interpolate, random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as grotesk} from '@remotion/google-fonts/SpaceGrotesk';
import {loadFont as inter} from '@remotion/google-fonts/Inter';
import {loadFont as mono} from '@remotion/google-fonts/JetBrainsMono';

export const HEAD = grotesk('normal', {weights: ['500', '700'], subsets: ['latin']}).fontFamily;
export const BODY = inter('normal', {weights: ['400', '500', '600', '700'], subsets: ['latin']}).fontFamily;
export const MONO = mono('normal', {weights: ['400', '700'], subsets: ['latin']}).fontFamily;

export const C = {
  bg: '#05060B', surface: '#111A2E', card: '#18233D', line: '#2A3557', text: '#F4F6FB',
  sub: '#8A94A8', accent: '#6366F1', light: '#A5B4FC', warn: '#FBBF24', done: '#34D399',
  red: '#F87171', blue: '#60A5FA', orange: '#FB923C',
};

export const useT = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return f / fps;
};

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const inOut = Easing.bezier(0.76, 0, 0.24, 1);
/** 0..1 between times a and b (seconds) */
export const ramp = (t, a, b, e = ease) => interpolate(t, [a, b], [0, 1], {...clamp, easing: e});
export const mix = (a, b, p) => a + (b - a) * p;
/** springy 0..1 starting at `at` seconds */
export const pop = (t, at, damping = 13, mass = 0.8) =>
  t < at ? 0 : spring({frame: (t - at) * 30, fps: 30, config: {damping, mass, stiffness: 130}});

export const glass = (extra = {}) => ({
  background: 'linear-gradient(160deg, rgba(34,46,79,0.92), rgba(15,22,40,0.94))',
  border: '1px solid rgba(165,180,252,0.18)',
  borderRadius: 32,
  boxShadow: '0 40px 90px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.07)',
  ...extra,
});

/** absolute box centred on (x, y) */
export const At = ({x = 540, y, w, h, style, children}) => (
  <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, ...style}}>{children}</div>
);

export const Headline = ({t, at = 0, text, mark, y = 290, size = 84, color = C.light}) => {
  const words = text.split(' ');
  return (
    <div style={{position: 'absolute', left: 64, right: 64, top: y, textAlign: 'center', fontFamily: HEAD,
      fontWeight: 700, fontSize: size, lineHeight: 1.08, color: C.text, letterSpacing: -2, perspective: 900}}>
      {words.map((w, i) => {
        const p = pop(t, at + i * 0.07);
        const marked = mark && mark.split(' ').includes(w);
        return (
          <span key={i} style={{display: 'inline-block', marginRight: 20, opacity: Math.min(1, p * 1.4),
            transform: `translateY(${(1 - p) * 70}px) rotateX(${(1 - p) * -80}deg)`, position: 'relative',
            color: marked ? color : C.text}}>
            {w}
            {marked ? <span style={{position: 'absolute', left: 0, bottom: -10, height: 8, borderRadius: 8,
              width: `${ramp(t, at + 0.45, at + 0.95) * 100}%`, background: color}} /> : null}
          </span>
        );
      })}
    </div>
  );
};

export const FileCard = ({kind, name, w = 210, style}) => {
  const tint = {PDF: C.red, PPT: C.orange, DOC: C.blue, XLS: C.done, TXT: C.sub, MD: C.accent}[kind];
  return (
    <div style={{width: w, height: w * 1.26, ...glass({borderRadius: w * 0.11}), position: 'relative', ...style}}>
      <div style={{position: 'absolute', left: w * 0.12, top: w * 0.12, right: w * 0.12}}>
        {[0.9, 0.7, 0.82, 0.55].map((l, i) => (
          <div key={i} style={{height: w * 0.04, width: `${l * 100}%`, marginBottom: w * 0.065, borderRadius: 9, background: 'rgba(255,255,255,0.14)'}} />
        ))}
      </div>
      <div style={{position: 'absolute', left: w * 0.12, bottom: w * (name ? 0.24 : 0.12), padding: `${w * 0.035}px ${w * 0.08}px`,
        borderRadius: w * 0.06, background: tint, color: '#0B1120', fontFamily: MONO, fontWeight: 700, fontSize: w * 0.13}}>{kind}</div>
      {name ? <div style={{position: 'absolute', left: w * 0.12, bottom: w * 0.09, fontFamily: MONO, fontSize: w * 0.085, color: C.sub}}>{name}</div> : null}
    </div>
  );
};

export const Cursor = ({x, y, press = 0}) => (
  <svg width="74" height="90" viewBox="0 0 24 30" style={{position: 'absolute', left: x, top: y,
    transform: `scale(${1 - press * 0.18})`, filter: 'drop-shadow(0 10px 14px rgba(0,0,0,.6))', zIndex: 20}}>
    <path d="M2 2 L2 23 L8 18 L12 27 L16 25 L12 17 L20 17 Z" fill="#fff" stroke="#0B1120" strokeWidth="1.5" strokeLinejoin="round" />
  </svg>
);

export const Ripple = ({t, at, x, y, color = C.light, size = 380, n = 3}) => (
  <>
    {Array.from({length: n}).map((_, i) => {
      const p = ramp(t, at + i * 0.14, at + i * 0.14 + 0.9);
      if (p <= 0 || p >= 1) return null;
      const s = 40 + p * size;
      return <div key={i} style={{position: 'absolute', left: x - s / 2, top: y - s / 2, width: s, height: s,
        borderRadius: '50%', border: `${3 * (1 - p) + 1}px solid ${color}`, opacity: 1 - p}} />;
    })}
  </>
);

export const Background = ({t, hue}) => {
  const gx = 540 + Math.sin(t * 0.35) * 160;
  return (
    <div style={{position: 'absolute', inset: 0, background: C.bg, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: gx - 800, top: 80, width: 1600, height: 1600,
        background: `radial-gradient(circle, ${hue} 0%, transparent 60%)`, opacity: 0.34}} />
      <div style={{position: 'absolute', left: -700, right: -700, bottom: -300, height: 900,
        transform: 'perspective(700px) rotateX(64deg)', transformOrigin: '50% 100%',
        backgroundImage: 'linear-gradient(rgba(165,180,252,0.16) 2px, transparent 2px), linear-gradient(90deg, rgba(165,180,252,0.16) 2px, transparent 2px)',
        backgroundSize: '120px 120px', backgroundPosition: `0 ${(t * 36) % 120}px`,
        maskImage: 'linear-gradient(transparent, black 70%)', WebkitMaskImage: 'linear-gradient(transparent, black 70%)'}} />
      {Array.from({length: 46}).map((_, i) => {
        const s = 2 + random(`s${i}`) * 5;
        const y = (random(`y${i}`) * 2000 - t * (10 + random(`v${i}`) * 34) + 4000) % 2000 - 40;
        return <div key={i} style={{position: 'absolute', left: random(`x${i}`) * 1080, top: y, width: s, height: s,
          borderRadius: 9, background: C.light, opacity: 0.12 + random(`o${i}`) * 0.3}} />;
      })}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,0.78) 100%)'}} />
    </div>
  );
};

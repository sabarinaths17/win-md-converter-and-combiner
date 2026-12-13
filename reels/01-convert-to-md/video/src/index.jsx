import React from 'react';
import {AbsoluteFill, Audio, Composition, Sequence, registerRoot, staticFile, interpolate} from 'remotion';
import timeline from './timeline.json';
import {Background, C, useT, ramp, clamp, inOut} from './lib';
import {Imagine, Usage, Precious, Enter, Md, Retype, App, Combine, Offline, Cta} from './scenes';

const FPS = 30;
const TOTAL = timeline.total + 0.7; // hold on the call to action
const ORDER = [
  ['imagine', Imagine, '#4F46E5'], ['usage', Usage, '#B45309'], ['precious', Precious, '#9A3412'], ['retype', Retype, '#92400E'],
  ['enter', Enter, '#6366F1'], ['md', Md, '#4F46E5'], ['app', App, '#4F46E5'], ['combine', Combine, '#6366F1'],
  ['offline', Offline, '#0F766E'], ['cta', Cta, '#6366F1'],
];
const scenes = ORDER.map(([id, Comp, hue]) => {
  const lines = timeline.lines.filter((l) => l.scene === id);
  return {id, Comp, hue, lines, from: id === 'imagine' ? 0 : lines[0].start - 0.18};
}).map((s, i, all) => ({...s, to: all[i + 1] ? all[i + 1].from : TOTAL}));

/** zoom-through cut: each scene arrives from slightly far, leaves toward the camera */
const Shell = ({s, first, last}) => {
  const t = useT();
  const d = s.to - s.from;
  const inn = first ? 1 : ramp(t, 0, 0.34);
  const out = last ? 0 : ramp(t, d - 0.22, d, inOut);
  return (
    <AbsoluteFill style={{opacity: Math.min(inn, 1 - out), filter: `blur(${(1 - inn) * 14 + out * 14}px)`,
      transform: `translateY(150px) scale(${(0.82 + inn * 0.18) * (1 + out * 0.45)})`, transformOrigin: '50% 45%'}}>
      <s.Comp t={t} d={d} cue={s.lines.map((l) => l.start - s.from)} />
    </AbsoluteFill>
  );
};


const Reel = () => {
  const t = useT();
  const s = scenes.find((x) => t >= x.from && t < x.to) ?? scenes[scenes.length - 1];
  const f = (sec) => Math.round(sec * FPS);
  const at = (id) => scenes.find((x) => x.id === id);
  const cue = (id, i = 0) => at(id).lines[i].start;
  const sfx = [
    ['whoosh', 0.05, 0.3], ['whoosh', cue('imagine', 1), 0.35], ['pop', cue('imagine', 1) + 0.95, 0.5], ['pop', cue('imagine', 1) + 1.25, 0.5],
    ['pop', cue('imagine', 1) + 1.55, 0.5], ['click', cue('imagine', 2) - 0.25, 0.8], ['click', cue('usage') + 1.5, 0.8],
    ['thud', cue('usage', 1) + 0.9, 0.5], ['whoosh', cue('precious') + 0.2, 0.45], ['whoosh', cue('retype'), 0.45], ['chime', cue('enter') + 0.2, 0.5],
    ['key', cue('md', 1) + 0.1, 0.5], ['key', cue('md', 1) + 0.7, 0.5], ['pop', cue('md', 2) + 0.3, 0.45], ['thud', cue('app'), 0.45],
    ['click', cue('app', 1) + 2.9, 0.9], ['chime', cue('app', 1) + 3.55, 0.45], ['whoosh', cue('app', 2) + 0.9, 0.35], ['pop', cue('app', 2) + 1.8, 0.45],
    ...[0, 1, 2, 3, 4].map((i) => ['pop', cue('combine') + 0.2 + i * 0.22, 0.35]),
    ['whoosh', cue('combine') + 2.3, 0.5], ['chime', cue('combine') + 3.3, 0.5], ['shimmer', cue('offline') + 0.35, 0.35], ['pop', cue('offline') + 1.3, 0.5],
    ['pop', cue('cta'), 0.5], ['click', cue('cta', 1) + 1.3, 0.9], ['chime', cue('cta', 1) + 1.4, 0.4],
    ...scenes.slice(1).map((x) => ['swish', x.from - 0.1, 0.2]),
  ];
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <Background t={t} hue={s.hue} />
      {scenes.map((x, i) => (
        <Sequence key={x.id} from={f(x.from)} durationInFrames={f(x.to) - f(x.from)}>
          <Shell s={x} first={i === 0} last={i === scenes.length - 1} />
        </Sequence>
      ))}
      <div style={{position: 'absolute', left: 64, top: 180, height: 6, borderRadius: 6, width: (t / TOTAL) * 952, background: C.accent, opacity: 0.85}} />
      {timeline.lines.map((l) => (
        <Sequence key={l.file} from={f(l.start)}><Audio src={staticFile(l.file)} /></Sequence>
      ))}
      <Audio src={staticFile('audio/music.wav')} volume={(fr) => interpolate(fr, [0, 30, f(TOTAL) - 45, f(TOTAL)], [0, 0.18, 0.18, 0], clamp)} />
      {sfx.map(([n, time, v], i) => (
        <Sequence key={i} from={Math.max(0, f(time))}><Audio src={staticFile(`audio/${n}.wav`)} volume={v} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="Reel" component={Reel} durationInFrames={Math.round(TOTAL * FPS)} fps={FPS} width={1080} height={1920} />);

// Narration, made on this PC with Kokoro. Writes one wav per phrase and timeline.json.
// To use his own recording later, replace public/voice/*.wav and rerun with --keep.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {execFileSync} from 'node:child_process';
import {pathToFileURL} from 'node:url';

const cache = path.join(os.homedir(), '.cache', 'explainroo');
const runtime = path.join(cache, 'runtime', 'win32-x64-bd0aa85fe750', 'node_modules');
const keep = process.argv.includes('--keep');
const VOICE = 'am_puck';
const SPEED = 1.0;

// [scene, caption text, pause after in seconds, spoken text if different]
const lines = [
  ["imagine", "Imagine the scenario.", 0.3],
  ["imagine", "You put your files into AI for it to read.", 0.2],
  ["imagine", "It starts processing, and you see that it's taking quite a lot of time.", 0.3],
  ["usage", "Once it's finished, you check your usage,", 0.05],
  ["usage", "you see that a lot of it is exhausted.", 0.3],
  ["precious", "And for what?", 0.45],
  ["retype", "What if you have to do all this file processing frequently?", 0.35],
  ["enter", "Now, this is where the MD format comes into play.", 0.3],
  ["md", "MD refers to Markdown.", 0.15],
  ["md", "This is just a plain text format with simple headings in it.", 0.2],
  ["md", "And AI reads MD format way more easily and faster compared to others.", 0.35],
  ["app", "Windows users, we built an app.", 0.2],
  ["app", "This will convert all your files, be it PPT, PDF, so on, into MD,", 0.05],
  ["app", "so that you can directly upload everything into AI without the fear of losing your credits.", 0.3],
  ["combine", "It comes with a combiner that allows multiple MD files to be combined into one.", 0.15,
    "It comes with a combyner that allows multiple MD files to be combined into one."],
  ["combine", "How cool is that?", 0.25],
  ["offline", "It completely runs offline. No internet required.", 0.35],
  ["cta", "Ready to try it out?", 0.15],
  ["cta", "Comment MD and I'll send you the link directly.", 0.3],
];

const dir = path.join(import.meta.dirname, 'public', 'voice');
fs.mkdirSync(dir, {recursive: true});

let tts;
if (!keep) {
  const hf = await import(pathToFileURL(path.join(runtime, '@huggingface', 'transformers', 'dist', 'transformers.node.mjs')).href);
  hf.env.cacheDir = path.join(cache, 'models');
  hf.env.allowRemoteModels = false;
  const {KokoroTTS} = await import(pathToFileURL(path.join(runtime, 'kokoro-js', 'dist', 'kokoro.js')).href);
  tts = await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', {dtype: 'fp32', device: 'cpu'});
}

let t = 0.25;
const out = [];
for (const [i, [scene, text, pause, spoken]] of lines.entries()) {
  const file = path.join(dir, `${String(i).padStart(2, '0')}.wav`);
  if (!keep) {
    const audio = await tts.generate((spoken ?? text).replace(/\bMD\b/g, 'M D'), {voice: VOICE, speed: SPEED});
    const raw = file.replace('.wav', '.raw.wav');
    await audio.save(raw);
    // trim the silence Kokoro adds at both ends, so pauses are ours
    const trim = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse';
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', raw, '-af', trim, '-ar', '48000', file]);
    fs.rmSync(raw);
  }
  const dur = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]).toString());
  out.push({scene, text, start: t, dur, file: `voice/${path.basename(file)}`});
  t += dur + pause;
}
fs.mkdirSync(path.join(import.meta.dirname, 'src'), {recursive: true});
fs.writeFileSync(path.join(import.meta.dirname, 'src', 'timeline.json'), JSON.stringify({total: t, lines: out}, null, 1));
console.log('total', t.toFixed(2));
for (const l of out) console.log(l.start.toFixed(2), l.dur.toFixed(2), l.scene, l.text);

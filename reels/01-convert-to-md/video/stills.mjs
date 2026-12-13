// Preview frames with one bundle and one browser: node stills.mjs 1.2 4.4 ...
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const serveUrl = await bundle({entryPoint: path.resolve('src/index.jsx')});
console.log('bundled');
const browser = await openBrowser('chrome');
const composition = await selectComposition({serveUrl, id: 'Reel', puppeteerInstance: browser});
for (const s of process.argv.slice(2)) {
  const started = Date.now();
  await renderStill({serveUrl, composition, puppeteerInstance: browser, frame: Math.round(Number(s) * 30), scale: 0.25, output: path.resolve(`out/s_${s}.png`)});
  console.log(s, ((Date.now() - started) / 1000).toFixed(1) + 's');
}
await browser.close({silent: true});

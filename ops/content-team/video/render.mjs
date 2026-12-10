import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition, renderStill} from '@remotion/renderer';
import path from 'path'; import fs from 'fs';
const sites = JSON.parse(fs.readFileSync('src/sites.json','utf8'));
const only = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const browserExecutable = '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome';
for (const s of sites) {
  if (only.length && !only.includes(s.k)) continue;
  const id = 'P' + s.id.replace(/[^0-9a-z]/gi, '');
  const composition = await selectComposition({serveUrl, id, inputProps:{s}, browserExecutable});
  if (process.env.STILL) { await renderStill({composition, serveUrl, output:`out/${s.id}.png`, frame:+process.env.STILL, inputProps:{s}, browserExecutable}); continue; }
  await renderMedia({composition, serveUrl, codec:'h264', outputLocation:`out/GIP_${s.id}_소개영상.mp4`, inputProps:{s}, browserExecutable, concurrency:2, crf:23, x264Preset:'veryfast', chromiumOptions:{gl:'swangle'}});
  console.log('done', s.id);
}

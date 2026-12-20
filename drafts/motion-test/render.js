// node render.js <page.html> stills <outdir> t1 t2 ...   |   node render.js <page.html> video <out.mp4> <audio.wav>
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const { spawnSync } = require('child_process');
(async () => {
  const [page, mode, out, ...rest] = process.argv.slice(2); const dir = __dirname;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.join(dir, page)); await p.evaluate(() => window.ready); const c = await p.$('#c');
  if (mode === 'stills') { fs.mkdirSync(out, { recursive: true });
    for (const t of rest) { await p.evaluate(t => window.renderAt(+t), t); await c.screenshot({ path: path.join(out, `t${(+t).toFixed(2)}.jpg`), type: 'jpeg', quality: 90 }); } }
  else { const fdir = out + '_frames'; fs.mkdirSync(fdir, { recursive: true }); const total = await p.evaluate(() => window.TOTAL), N = Math.round(total * 30); const t0 = Date.now();
    for (let i = 0; i < N; i++) { const f = path.join(fdir, `${String(i).padStart(4, '0')}.jpg`); if (fs.existsSync(f)) continue;
      await p.evaluate(t => window.renderAt(t), i / 30); await c.screenshot({ path: f, type: 'jpeg', quality: 93 }); if (i % 30 === 0) console.log(page, i, '/', N, ((Date.now() - t0) / 1000).toFixed(0) + 's'); }
    const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '30', '-i', path.join(fdir, '%04d.jpg'), '-i', rest[0], '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]); console.log('done', out, r.status); }
  await b.close();
})();

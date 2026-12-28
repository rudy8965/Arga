// Render frame video dengan mesin game di Chrome tanpa layar (WebGL lewat SwiftShader, jalan di CPU tanpa GPU).
// node mesin_game/render.mjs --video uji_mesin_game --dari 1 --sampai 280 --keluar /tmp/frame [--proses 2] [--w 1080 --h 1920]
// node mesin_game/render.mjs --video uji_mesin_game --sampul /tmp/sampul        (sampul.png, sampul_tokoh.png, judul.json)
// Butuh data wajah dulu: python mesin_game/wajah_game.py <video>
import puppeteer from 'puppeteer'; import fs from 'fs'; import http from 'http'; import path from 'path';
import { fileURLToPath } from 'url';

const AKAR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = {}; for (let i = 2; i < process.argv.length; i += 2) arg[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const W = +(arg.w || 1080), H = +(arg.h || 1920), PROSES = +(arg.proses || 1);
const JENIS = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((q, s) => {
  const p = path.join(AKAR, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(AKAR) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { 'Content-Type': JENIS[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(s);
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const URL = `http://127.0.0.1:${server.address().port}/mesin_game/index.html?video=${arg.video}&w=${W}&h=${H}`;

async function buka() {
  const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', `--window-size=${W},${H}`] });
  const p = await b.newPage(); await p.setViewport({ width: W, height: H });
  p.on('pageerror', e => console.log('[galat halaman]', e.message));
  p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[halaman]', m.text()); });
  await p.goto(URL); await p.waitForFunction('window.dimuat === true', { timeout: 300000 }); await p.evaluate('window.siap');
  return { b, p };
}
const simpan = (f, d) => fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64'));

if (arg.sampul) {
  fs.mkdirSync(arg.sampul, { recursive: true });
  const { b, p } = await buka(); const s = await p.evaluate(() => window.renderSampul());
  simpan(`${arg.sampul}/sampul.png`, s.penuh); simpan(`${arg.sampul}/sampul_tokoh.png`, s.tokoh);
  fs.writeFileSync(`${arg.sampul}/judul.json`, JSON.stringify(s.judul));
  await b.close(); console.log('sampul selesai');
} else {
  fs.mkdirSync(arg.keluar, { recursive: true });
  const dari = +arg.dari, sampai = +arg.sampai, n = sampai - dari + 1, per = Math.ceil(n / PROSES), t0 = Date.now();
  await Promise.all([...Array(PROSES).keys()].map(async i => {
    const a = dari + i * per, z = Math.min(sampai, a + per - 1); if (a > z) return;
    const { b, p } = await buka();
    for (let f = a; f <= z; f++) {
      simpan(`${arg.keluar}/${String(f).padStart(4, '0')}.jpg`, await p.evaluate(f => window.renderFrame(f), f));
      if ((f - a) % 50 === 0) console.log(`proses ${i}: frame ${f}`);
    }
    await b.close();
  }));
  console.log(`${n} frame, ${((Date.now() - t0) / 1000 / n).toFixed(2)} detik per frame (${PROSES} proses)`);
}
server.close();

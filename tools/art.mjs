#!/usr/bin/env node
/**
 * Brings the drawings from the app into the website.
 *
 *   npm install --prefix tools          (once: a browser without a window, it only draws the pictures)
 *   node tools/art.mjs [../FocusLagoon/assets] [--only friends,faces,decor,worlds,extras,shots,share] [--pick turtle,whale]
 *                      [--shots <folder with the raw screenshots>]
 *   python3 tools/build.py
 *   node tools/art.mjs --only share    (the picture for shared links: a photo of the finished home page)
 *
 * For every friend and every piece of decor the page uses (tools/art.json) it writes
 *   assets/rive/…/<name>.riv.gz   the Rive file itself, packed, played live on the page
 *   assets/art/…/<name>.webp      a still of it: shown first, and instead of it with Reduce Motion or without JavaScript
 *   assets/art/…/<name>-night.webp  the same in the moonlight, where the drawing has a night of its own (tools/nights.json)
 * So after new drawings land in the app, this one command puts them on every page. Nothing is ever read from a network.
 */
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const option = (name) => { const i = args.indexOf(`--${name}`); return i < 0 ? null : args[i + 1].split(','); };
const app = path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : path.join(root, '../FocusLagoon/assets'));
const only = option('only'), pick = option('pick');
const wants = (part) => !only || only.includes(part);
const picked = (id) => !pick || pick.includes(id);
const art = JSON.parse(fs.readFileSync(path.join(root, 'tools/art.json'), 'utf8'));
const friends = JSON.parse(fs.readFileSync(path.join(root, 'tools/friends.json'), 'utf8'));
if (!fs.existsSync(path.join(app, 'rive'))) { console.error(`No Rive files in ${app}/rive. Give the app's assets folder as the first argument.`); process.exit(1); }

/* A little server for the page that draws: the website itself, and the app's assets under /app. */
const types = { '.html': 'text/html', '.css': 'text/css', '.woff2': 'font/woff2', '.mjs': 'text/javascript', '.js': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
const server = http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
  const file = p.startsWith('/app/') ? path.join(app, p.slice(4)) : path.join(root, p);
  if (!file.startsWith(root) && !file.startsWith(app)) return res.writeHead(403).end();
  fs.readFile(file, (err, data) => (err ? res.writeHead(404).end() : res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' }).end(data)));
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));

const puppeteer = (await import('puppeteer').catch(() => import('puppeteer-core'))).default;
const browser = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME || undefined, args: ['--no-first-run', '--enable-gpu', ...(process.platform === 'darwin' ? ['--use-angle=metal'] : [])] }); // without the graphics card, fine lines appear between small glowing dots
const page = await browser.newPage();
page.on('pageerror', (e) => console.error('page:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/tools/art.html`);
await page.waitForFunction('window.ready');

const save = (file, data) => { const f = path.join(root, 'assets/art', file); fs.mkdirSync(path.dirname(f), { recursive: true }); const b = Buffer.from(data.split(',')[1], 'base64'); fs.writeFileSync(f, b); return b.length; };
const pack = (from, to) => { const f = path.join(root, 'assets/rive', `${to}.riv.gz`); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, zlib.gzipSync(fs.readFileSync(path.join(app, 'rive', `${from}.riv`)), { level: 9 })); };
const log = (what, bytes) => console.log(`${what.padEnd(34)} ${(bytes / 1024).toFixed(1)} KB`);
/* What has a night of its own (drawings from 1.1 on) also gets a still of it, and the pages know about it from nights.json. */
const nightsFile = path.join(root, 'tools/nights.json');
const nights = new Set(fs.existsSync(nightsFile) ? JSON.parse(fs.readFileSync(nightsFile, 'utf8')) : []);
async function still(name, o) {
  const { data, box, ownNight } = await page.evaluate((o) => window.still(o), o); log(name, save(`${name}.webp`, data));
  if (ownNight) { nights.add(name); const { data } = await page.evaluate((o) => window.still(o), { ...o, night: true }); log(`${name}-night`, save(`${name}-night.webp`, data)); }
  return box;
}
const boxesFile = path.join(root, 'tools/boxes.json');
const boxes = fs.existsSync(boxesFile) ? JSON.parse(fs.readFileSync(boxesFile, 'utf8')) : {};

if (wants('friends')) for (const f of friends.filter((f) => picked(f.id))) {
  const pose = art.poses[f.id] || {};
  boxes[f.id] = await still(`friends/${f.file}`, { url: `/app/rive/${f.file}.riv`, size: 520, state: pose.state ?? 1, t: pose.t ?? 1.1 }); pack(f.file, `friends/${f.file}`);
}
if (wants('faces')) for (const f of friends.filter((f) => picked(f.id))) {
  const { data } = await page.evaluate((o) => window.convert(o), { url: `/app/live-activity/${f.id}.png`, width: 168 });
  log(`faces/${f.file}`, save(`faces/${f.file}.webp`, data));
}
if (wants('decor')) for (const id of art.decor.filter(picked)) {
  boxes[`decor/${id}`] = await still(`decor/${id}`, { url: `/app/rive/decor/${id}.riv`, size: art.big.includes(id) ? 560 : art.small.includes(id) ? 200 : 360, t: 1.1 });
}
if (wants('decor')) for (const id of art.liveDecor.filter(picked)) pack(`decor/${id}`, `decor/${id}`);
if (wants('worlds')) for (const [id, spec] of Object.entries(art.worlds)) if (picked(id)) for (const night of [false, true]) {
  const { data } = await page.evaluate((o) => window.place(o), { app: '/app', id, spec, night });
  log(`worlds/${id}${night ? '-night' : ''}`, save(`worlds/${id}${night ? '-night' : ''}.webp`, data));
}
if (wants('extras')) for (const x of art.extras.filter((x) => picked(x.to))) {
  if (x.still) boxes[x.to] = await still(x.to, { url: `/app/rive/${x.from}.riv`, size: x.w, height: x.h, state: x.state ?? null, t: x.t ?? 1.1 });
  if (x.live) pack(x.from, x.to);
}
/* Screenshots of the app and its icon. Without the folder of raw screenshots the ones on the page stay. */
const raw = option('shots')?.[0] || path.join(app, '../art/work/store-shots/raw-1.1');
if (wants('shots')) for (const [id, s] of Object.entries(art.shots)) if (picked(id)) for (const lang of ['de', 'en']) {
  const from = path.join(raw, s.from.replace('{lang}', lang));
  if (!fs.existsSync(from)) { console.log(`shots/${lang}/${id}: no ${from}, keeping the old one`); continue; }
  const url = `data:image/png;base64,${fs.readFileSync(from).toString('base64')}`;
  const { data } = await page.evaluate((o) => window.convert(o), { url, width: s.width });
  log(`shots/${lang}/${id}`, save(`shots/${lang}/${id}.webp`, data));
}
if (wants('shots') && picked('icon')) for (const [file, width] of [['icon.webp', 256], ['favicon.png', 64], ['apple-touch-icon.png', 180]]) {
  const { data } = await page.evaluate((o) => window.convert(o), { url: '/app/icon.png', width, quality: 0.9, png: file.endsWith('.png') }); log(file, save(file, data));
}
/* The picture that shows up where someone shares a link: the first screen of the page itself, in both languages. */
if (wants('share')) for (const lang of ['de', 'en']) {
  await page.setViewport({ width: 1200, height: 630, deviceScaleFactor: 1 });
  await page.goto(`http://127.0.0.1:${server.address().port}/${lang === 'de' ? '' : 'en/'}index.html`, { waitUntil: 'load' });
  await page.addStyleTag({ content: `
    .pal canvas { display: none !important; } .pal img { opacity: 1 !important; } /* their stills: nobody blinks in the photo */
    nav, .actions, .note, .lead, .gauge, .cloud-b { display: none !important; } .surface ~ * { visibility: hidden !important; } *, *::before, *::after { animation: none !important; }
    .site-head { top: 16px !important; } .brand { font-size: 29px !important; gap: 14px !important; } .brand img { width: 54px !important; height: 54px !important; border-radius: 14px !important; }
    .surface { min-height: 630px !important; height: 630px; overflow: hidden; --below: 196px !important; --pw: 222px !important; }
    .hero-text { padding-top: 124px !important; min-height: 0 !important; } h1 { font-size: 74px !important; }
    .along { transform: none !important; left: 70px !important; top: 372px !important; width: 262px !important; }` });
  await new Promise((done) => setTimeout(done, 1500));
  const file = path.join(root, `assets/share-${lang}.jpg`);
  await page.screenshot({ path: file, type: 'jpeg', quality: 88 }); log(`share-${lang}.jpg`, fs.statSync(file).size);
}
fs.writeFileSync(boxesFile, JSON.stringify(boxes, null, 0).replaceAll('],"', '],\n"') + '\n');
fs.writeFileSync(nightsFile, JSON.stringify([...nights].sort(), null, 1) + '\n');
await browser.close(); server.close();

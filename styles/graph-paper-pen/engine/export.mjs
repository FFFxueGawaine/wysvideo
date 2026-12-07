// Render page.html frame by frame in headless Chrome and encode it with mix.wav as an MP4.
//   node export.mjs [--dir 正片] [--workers 4] [--fps 30] [--crf 18] [--from 0] [--to <end>] [--out out/x.mp4]
//   node export.mjs --shots 5,60,150        (single frames to shots/ for checking)
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync, statSync, mkdirSync, writeFileSync, readFileSync, readdirSync } from 'node:fs';
import { EventEmitter, once } from 'node:events';
import { tmpdir } from 'node:os';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, all) => (v.startsWith('--') ? [...a, [v.slice(2), all[i + 1]]] : a), []));
// 页面目录：--dir，缺省为当前目录（样片/ 或 正片/）。读 page.html、mix.wav，写 shots/ 和 out/
const here = resolve(args.dir || process.cwd());
const FPS = +(args.fps || 30), CRF = +(args.crf || 18), WORKERS = args.shots ? 1 : +(args.workers || 4);
const OUT = resolve(here, args.out || 'out/video.mp4');
const CHROME = [process.env.CHROME, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p => p && existsSync(p));
if (!CHROME) throw new Error('Chrome / Edge not found (set CHROME=path)');
const sleep = ms => new Promise(r => setTimeout(r, ms));
// Chrome 还占着文件时 exit 里的 rmSync 会静默失败，每次运行漏一个 ~32 MB 的 %TEMP%\kypv-*；启动时清掉一小时以前的
for (const d of readdirSync(tmpdir())) if (d.startsWith('kypv-')) { const p = join(tmpdir(), d); try { if (Date.now() - statSync(p).mtimeMs > 3600e3) rmSync(p, { recursive: true, force: true }); } catch {} }
const browsers = []; let ff = null, ffError = null;
process.on('exit', () => { for (const b of browsers) { try { b.proc.kill(); } catch {} try { rmSync(b.profile, { recursive: true, force: true }); } catch {} } try { ff && ff.exitCode === null && ff.kill(); } catch {} });
process.on('SIGINT', () => process.exit(130));
process.on('unhandledRejection', e => { console.error('export failed:', e && e.message); process.exit(1); });

async function launch(id) {
  const profile = mkdtempSync(join(tmpdir(), 'kypv-'));
  const proc = spawn(CHROME, [...(process.env.CHROME_FLAGS ? process.env.CHROME_FLAGS.split(' ') : []), '--headless=new', '--disable-gpu', '--remote-debugging-port=0', '--remote-allow-origins=*', `--user-data-dir=${profile}`,
    '--window-size=1920,1080', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--allow-file-access-from-files', '--force-device-scale-factor=1', 'about:blank'], { stdio: 'ignore' });
  browsers.push({ proc, profile });
  let port = 0, target = null;
  for (let i = 0; i < 120 && !port; i++) { try { port = +readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch {} if (!port) await sleep(250); }
  for (let i = 0; i < 80 && !target; i++) { try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {} if (!target) await sleep(250); }
  if (!target) throw new Error(`worker ${id}: Chrome did not start`);
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let seq = 0; const pending = new Map();
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.method === 'Runtime.exceptionThrown') console.error(`worker ${id} page error:`, m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') console.error(`worker ${id} console.error:`, m.params.args.map(a => a.value ?? a.description).join(' '));
    const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result);
  };
  const send = (method, params = {}) => new Promise((res, rej) => { const i = ++seq; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
  const evaluate = async expression => {
    const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: pathToFileURL(join(here, 'page.html')).href + '?export=1' + (args.query ? '&' + args.query : '') });
  let ready = false;
  for (let i = 0; i < 120 && !ready; i++) { await sleep(250); try { ready = await evaluate("typeof __ready === 'function' && __ready()"); } catch {} }
  if (!ready) throw new Error(`worker ${id}: page not ready`);
  const frame = async t => {
    await evaluate(`__seek(${t})`);
    const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 93, clip: { x: 0, y: 0, width: 1920, height: 1080, scale: 1 } });
    return Buffer.from(r.data, 'base64');
  };
  return { evaluate, frame };
}

const workers = await Promise.all(Array.from({ length: WORKERS }, (_, i) => launch(i)));
if (args.shots) {
  const dir = args.shotdir ? resolve(args.shotdir) : join(here, 'shots'); mkdirSync(dir, { recursive: true });
  for (const t of args.shots.split(',').map(Number)) writeFileSync(join(dir, `t${t.toFixed(1).padStart(6, '0')}.jpg`), await workers[0].frame(t));
  console.log('shots written'); process.exit(0);
}
const DUR = await workers[0].evaluate('__duration');
const FROM = +(args.from || 0), TO = Math.min(+(args.to || DUR), DUR), N = Math.round((TO - FROM) * FPS);
console.log(`rendering ${N} frames with ${WORKERS} workers -> ${OUT}`);
ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
  '-ss', String(FROM), '-t', String(TO - FROM), '-i', join(here, 'mix.wav'), '-map', '0:v:0', '-map', '1:a:0',
  '-c:v', 'libx264', '-preset', 'medium', '-crf', String(CRF), '-pix_fmt', 'yuv420p', '-r', String(FPS),
  '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
const ffDone = once(ff, 'exit');
ff.stdin.on('error', e => { ffError = e; });
const ev = new EventEmitter(); ev.setMaxListeners(0);
const ready = new Map(); let nextTake = 0, nextWrite = 0; const AHEAD = 12 * WORKERS;
async function work(w) {
  while (nextTake < N) {
    if (nextTake >= nextWrite + AHEAD) { await once(ev, 'written'); continue; }
    const i = nextTake++; ready.set(i, await w.frame(FROM + i / FPS)); ev.emit('rendered');
  }
}
const t0 = Date.now(); let lastLog = 0;
async function write() {
  while (nextWrite < N) {
    if (ffError) throw ffError;
    const buf = ready.get(nextWrite); if (!buf) { await once(ev, 'rendered'); continue; }
    ready.delete(nextWrite);
    if (!ff.stdin.write(buf)) await once(ff.stdin, 'drain');
    nextWrite++; ev.emit('written');
    const now = Date.now();
    if (now - lastLog > 15000 || nextWrite === N) { lastLog = now; const r = nextWrite / ((now - t0) / 1000); console.log(`frame ${nextWrite}/${N}  ${r.toFixed(1)} fps  eta ${Math.round((N - nextWrite) / r)}s`); }
  }
}
await Promise.all([write(), ...workers.map(work)]);
ff.stdin.end();
const [code] = await ffDone;
if (code !== 0) throw new Error(`ffmpeg exited with ${code}`);
console.log(`done: ${OUT} (${(statSync(OUT).size / 1e6).toFixed(1)} MB, ${((Date.now() - t0) / 60000).toFixed(1)} min)`);
process.exit(0);

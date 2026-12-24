#!/usr/bin/env node



import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf(name); return i < 0 ? null : args.splice(i, 2)[1]; };
const outArg = opt('--out');
const required = [];
while (args.includes('--require-visible')) {
  const term = opt('--require-visible')?.trim();
  if (!term || term.startsWith('--')) {
    console.error('Each --require-visible needs a nonempty literal.');
    process.exit(2);
  }
  required.push(term);
}
const expanded = args.includes('--expanded');
const asJson = args.includes('--json');
const file = args.find((a) => !a.startsWith('--'));
if (!file || !existsSync(file)) { console.error('Usage: node check.mjs <page.html> [--out <dir>] [--json] [--expanded] [--require-visible <text>]…'); process.exit(2); }
const page = resolve(file);
const out = resolve(outArg ?? join(dirname(page), 'shots'));
mkdirSync(out, { recursive: true });

const chrome = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => p && existsSync(p));
if (!chrome) { console.error('Chrome not found. CHROME_PATH  sets the executable path.'); process.exit(2); }

const VIEWS = [
  { name: 'light', width: 1280, height: 800, scheme: 'light' },
  { name: 'dark', width: 1280, height: 800, scheme: 'dark' },
  { name: 'phone', width: 390, height: 844, scheme: 'light', mobile: true },
];

function inspect(isPhone, required) {
  const bad = [], warn = [];
  const seen = (el) => { const s = getComputedStyle(el), r = el.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05 && r.width > 0 && r.height > 0; };
  const cut = (t) => { t = t.replace(/\s+/g, ' ').trim(); return t.length > 28 ? t.slice(0, 28) + '…' : t; };
  const W = document.documentElement.clientWidth;
  if (required.length) {
    const normalize = text => text.replace(/\s+/g, ' ').trim();
    const visible = normalize(document.body.innerText);
    for (const term of required) {
      if (!visible.includes(normalize(term))) bad.push('Missing from default text: ' + term);
    }
  }

  if (document.documentElement.scrollWidth > W + 1) {
    const who = [...document.body.querySelectorAll('*')].find((e) => seen(e) && e.getBoundingClientRect().right > W + 1);
    bad.push(`Horizontal overflow (${document.documentElement.scrollWidth}px > ${W}px)${who ? `: <${who.tagName.toLowerCase()}> ${cut(who.textContent)}` : ''}`);
  }
  for (const e of document.querySelectorAll('.mermaid, code.language-mermaid')) if (!e.querySelector('svg') && /graph|flowchart|sequenceDiagram|stateDiagram|erDiagram/.test(e.textContent)) bad.push('Mermaid source is visible instead of a diagram');
  const left = document.body.innerText.match(/\{\{[^}]*\}\}/); if (left) bad.push(`Unfilled placeholder: ${left[0]}`);

  for (const e of document.body.querySelectorAll('*')) {
    if (e.closest('svg') || !seen(e)) continue;
    const s = getComputedStyle(e);
    if (/hidden|clip/.test(s.overflowX) && s.textOverflow !== 'ellipsis' && e.scrollWidth > e.clientWidth + 2 && e.innerText) bad.push(`Clipped text: ${cut(e.innerText)}`);
  }

  for (const e of document.querySelectorAll('td, th, li, p, dd, dt, h1, h2, h3, figcaption')) {
    if (!seen(e) || e.children.length > 3) continue;
    const t = e.innerText.trim(), r = e.getBoundingClientRect(), fs = parseFloat(getComputedStyle(e).fontSize);
    if (t.length >= 8 && r.width < fs * 3.2) bad.push(`Column too narrow (${Math.round(r.width)}px): ${cut(t)}`);
  }

  const svgs = [...document.querySelectorAll('svg')].filter((s) => seen(s) && s.getBoundingClientRect().width >= 160 && s.querySelector('text'));
  let small = 0;
  for (const svg of svgs) {
    const box = svg.getBoundingClientRect();
    const texts = [...svg.querySelectorAll('text')].filter((t) => seen(t) && t.textContent.trim());
    const items = texts.map((t) => ({ t, r: t.getBoundingClientRect(), s: cut(t.textContent) }));
    for (const { r, s } of items) if (r.left < box.left - 2 || r.right > box.right + 2 || r.top < box.top - 3 || r.bottom > box.bottom + 3) bad.push(`Text outside SVG: ${s}`);
    for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
      const a = items[i].r, b = items[j].r;
      const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (x > 3 && y > Math.min(a.height, b.height) * 0.35) bad.push(`Overlapping labels: ${items[i].s} / ${items[j].s}`);
    }

    const rects = [...svg.querySelectorAll('rect')].filter(seen).map((e) => e.getBoundingClientRect());
    for (const { r, s } of items) {
      const cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2;
      const host = rects.filter((q) => cx > q.left && cx < q.right && cy > q.top && cy < q.bottom).sort((p, q) => p.width * p.height - q.width * q.height)[0];
      if (host && host.width > 40 && (r.left < host.left - 1 || r.right > host.right + 1)) bad.push(`Text outside box: ${s}`);
    }

    for (const { r, s } of items) for (const q of rects) {
      const x = Math.min(r.right, q.right) - Math.max(r.left, q.left), y = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
      if (x > 4 && y > 0.25 * r.height && y < 0.75 * r.height) bad.push(`Text on box edge: ${s}`);
    }

    for (const line of svg.querySelectorAll('path, line, polyline')) {
      const st = getComputedStyle(line);
      if (line.getTotalLength() === 0 || line.closest('defs, marker') || st.stroke === 'none' || st.fill !== 'none' && line.tagName === 'path') continue;
      const m = line.getScreenCTM(), len = line.getTotalLength();
      for (const { r, s } of items) {
        let hit = 0;
        for (let d = 0; d <= len; d += Math.max(2, len / 200)) { const p = line.getPointAtLength(d).matrixTransform(m); if (p.x > r.left + 2 && p.x < r.right - 2 && p.y > r.top + r.height * 0.3 && p.y < r.bottom - r.height * 0.3) hit++; }

        const cover = hit && [...svg.querySelectorAll('rect')].some((q) => { const b = q.getBoundingClientRect(); return line.compareDocumentPosition(q) & 4 && getComputedStyle(q).fill !== 'none' && b.left <= r.left && b.right >= r.right && b.top <= r.top + 2 && b.bottom >= r.bottom - 2; });
        if (hit && !cover) bad.push(`Line crosses text: ${s}`);
      }
    }

    const k = box.width / (svg.viewBox.baseVal?.width || box.width);
    const tiny = texts.filter((t) => parseFloat(getComputedStyle(t).fontSize) * k < 10.5).length;
    if (tiny) { small += tiny; warn.push(`Small SVG labels:  ${tiny} below  10.5px `); }
  }

  const rgb = (c) => (c.match(/[\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
  const low = new Set();
  for (const e of document.body.querySelectorAll('p, li, td, th, h1, h2, h3, h4, figcaption, dd, dt, span, b, a, code')) {
    if (e.closest('svg') || !seen(e) || ![...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim())) continue;
    let bg = null; for (let p = e; p; p = p.parentElement) { const s = getComputedStyle(p); if (s.backgroundImage !== 'none') break; const c = rgb(s.backgroundColor); if (c.length === 3 || c[3] === 1) { bg = c; break; } if (c[3] > 0) break; if (p === document.documentElement) bg = matchMedia('(prefers-color-scheme:dark)').matches && s.colorScheme.includes('dark') ? [18, 18, 18] : [255, 255, 255]; }
    if (!bg) continue;
    const f = rgb(getComputedStyle(e).color); if (f.length < 3 || (f.length > 3 && f[3] < 1)) continue;
    const [x, y] = [lum(f), lum(bg)].sort((p, q) => q - p);
    if ((x + 0.05) / (y + 0.05) < 3) low.add(cut(e.innerText));
  }
  for (const t of [...low].slice(0, 5)) bad.push(`Low text contrast: ${t}`);

  const vh = innerHeight;
  const pics = [...svgs, ...[...document.querySelectorAll('img, canvas, .mermaid svg')].filter((e) => seen(e) && e.getBoundingClientRect().width >= 160)];
  const firstPic = pics.some((e) => { const r = e.getBoundingClientRect(), top = r.top + scrollY; return top < vh && Math.min(vh, top + r.height) - top >= Math.min(120, r.height * 0.5); });
  if (!isPhone && pics.length && !firstPic) warn.push('First viewport(1280×800) has no visible diagram');
  return { bad: [...new Set(bad)], warn: [...new Set(warn)], info: { figures: pics.length, firstPic, height: document.documentElement.scrollHeight, words: document.body.innerText.split(/\s+/).filter(Boolean).length, smallText: small } };
}

// Runs only inside the temporary Chrome target, after default screenshots.
function expandEvidence() {
  const root = document.querySelector('main') || document.body;
  const folds = [...root.querySelectorAll('details')].filter(d => !d.closest('nav, .side'));
  const closed = folds.filter(d => !d.open);
  if (!closed.length) return 0;
  // Named accordions otherwise close their siblings when opened.
  for (const fold of folds) fold.removeAttribute('name');
  for (const fold of closed) fold.open = true;
  return closed.length;
}

const profile = mkdtempSync(join(tmpdir(), 'reader-doc-'));
const proc = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--hide-scrollbars', '--window-size=1280,2400', '--disable-extensions', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const stop = () => { proc.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }); } catch {  } };
const seconds = expanded ? 120 : 60;
const guard = setTimeout(() => { console.error(seconds + ' second timeout'); stop(); process.exit(2); }, seconds * 1000);

try {
  const wsUrl = await new Promise((ok, no) => { let b = ''; proc.stderr.on('data', (d) => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) ok(m[0]); }); proc.on('exit', () => no(new Error('Chrome exited immediately'))); });
  const ws = new WebSocket(wsUrl); await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
  let id = 0; const wait = new Map(), on = [];
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { const w = wait.get(m.id); wait.delete(m.id); m.error ? w.no(new Error(m.error.message)) : w.ok(m.result); } else on.forEach((f) => f(m)); };
  const raw = (method, params = {}, sessionId) => new Promise((ok, no) => { const i = ++id; wait.set(i, { ok, no }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });

  const shoot = async (v) => {
    const { targetId } = await raw('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await raw('Target.attachToTarget', { targetId, flatten: true });
    const send = (m, p) => raw(m, p, sessionId);
    const external = new Set();
    let loaded; const load = new Promise((ok) => { loaded = ok; });
    on.push((m) => { if (m.sessionId !== sessionId) return; if (m.method === 'Network.requestWillBeSent' && /^https?:/.test(m.params.request.url)) external.add(new URL(m.params.request.url).host); if (m.method === 'Page.loadEventFired') loaded(); });
    await Promise.all([send('Page.enable'), send('Network.enable'), send('Runtime.enable')]);
    await send('Emulation.setDeviceMetricsOverride', { width: v.width, height: v.height, deviceScaleFactor: 1, mobile: !!v.mobile });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: v.scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
    await send('Page.navigate', { url: pathToFileURL(page).href });
    await Promise.race([load, new Promise((r) => setTimeout(r, 10000))]);
    await new Promise((r) => setTimeout(r, 400));
    const evaluate = async (fn, ...args) => {
      const expression = `(${fn})(...${JSON.stringify(args)})`;
      const { result, exceptionDetails } = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
      if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? 'Page inspection failed');
      return result.value;
    };
    const stem = basename(page).replace(/\.html?$/, '');
    const grab = async (clip) => (await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, scale: 1, ...clip } })).data;
    const save = async (name, clip) => {

      let data = await grab(clip);
      for (let i = 0; i < 5; i++) { const again = await grab(clip); if (again === data) break; data = again; }
      const p = join(out, `${stem}-${name}.png`); writeFileSync(p, Buffer.from(data, 'base64')); return p;
    };
    const capture = async (view, terms) => {
      const r = await evaluate(inspect, !!v.mobile, terms);
      const shots = [await save(`${view}-first`, { y: 0, width: v.width, height: v.height })];
      const step = v.mobile ? 2400 : 1600;
      for (let y = 0, n = 1; y < r.info.height && n <= 12; y += step, n++) {
        shots.push(await save(`${view}-${n}`, { y, width: v.width, height: Math.min(step, r.info.height - y) }));
      }
      return { view, ...r, external: [...external], shots };
    };
    const views = [await capture(v.name, required)];
    if (expanded) {
      const opened = await evaluate(expandEvidence);
      if (opened) {
        // Chrome may throttle page timers on background targets.
        await new Promise(resolve => setTimeout(resolve, 400));
        const remaining = await evaluate(() => {
          const root = document.querySelector('main') || document.body;
          return [...root.querySelectorAll('details:not([open])')].some(d => !d.closest('nav, .side'));
        });
        if (remaining) throw new Error('Evidence did not stay open');
        const extra = await capture(v.name + '-expanded', []);
        extra.info.opened = opened;
        views.push(extra);
      }
    }
    await raw('Target.closeTarget', { targetId });
    return views;
  };
  const groups = await Promise.all(VIEWS.map(shoot));
  const views = [...groups.map(group => group[0]), ...groups.flatMap(group => group.slice(1))];
  const ext = [...new Set(views.flatMap((v) => v.external))];
  if (ext.length) views[0].bad.push(`External resources: ${ext.join(', ')} (may break offline)`);
  if (!/<meta[^>]+charset/i.test(readFileSync(page, 'utf8').slice(0, 2048))) views[0].warn.push('<meta charset>  missing');
  const fails = views.reduce((n, v) => n + v.bad.length, 0);
  if (asJson) console.log(JSON.stringify({ file: page, fails, views }, null, 1));
  else {
    for (const v of views) {
      console.log(`[${v.view}] Figures ${v.info.figures} · first viewport  ${v.info.firstPic ? 'yes' : 'no'} · ${v.info.words} words · height  ${v.info.height}px`);
      v.bad.forEach((m) => console.log('  ✗ ' + m)); v.warn.forEach((m) => console.log('  △ ' + m));
      console.log('  ' + v.shots.join('\n  '));
    }
    console.log(fails ? `✗ ${fails} issues. Fix and rerun.` : 'No failures. Inspect the screenshots now.');
  }
  clearTimeout(guard); stop(); process.exit(fails ? 1 : 0);
} catch (e) { console.error('Check failed: ' + (e.message ?? e)); stop(); process.exit(2); }

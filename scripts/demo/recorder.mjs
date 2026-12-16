// Headless Chromium for sharp screen recordings: CDP screencast frames (JPEG, device pixels) are kept on disk with
// their timestamps, then encoded once at a constant frame rate by the system ffmpeg. Capture never waits on the
// encoder, so fast transitions are not smeared or dropped.
//
// Needs Google Chrome and ffmpeg on PATH. Rules for demo clips: .agents/demo-clips.md.
//
//   import { launch, record } from './recorder.mjs';
//   const { browser, page } = await launch();          // 1600x1000 CSS px @2x → 3200x2000 frames
//   const rec = await record(page);                     // start
//   ...                                                  // drive the page; a visible pointer follows the mouse
//   await rec.squeeze(() => waitForAnswer(), 1.2);       // a slow wait plays as a ≤1.2 s time-lapse
//   await rec.stop('/abs/out.mp4');                      // encode: H.264, 60 fps CFR, CRF 16
// Narration (title card, captions, boxes, brisk clicks): demo-kit.mjs.
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

export async function launch({ width = 1600, height = 1000, scale = 2, ...contextOpts } = {}) {
  const browser = await chromium.launch({
    channel: 'chrome', // the installed Google Chrome, "new headless": the same renderer as a headed window
    headless: true,
    // Chromium 160 captures screencast frames in CSS pixels unless the scale is forced at browser level
    args: [`--force-device-scale-factor=${scale}`, '--ignore-gpu-blocklist', '--enable-gpu-rasterization'],
  });
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale, ...contextOpts });
  await context.addInitScript(CURSOR);
  const page = await context.newPage();
  return { browser, context, page };
}

export async function record(page, { quality = 92 } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'rec-'));
  const frames = []; // { file, t, wall } — t: Chrome's frame timestamp (s); wall: when it arrived
  const squeezes = []; // { a, b, max } wall-clock seconds of a wait to play back in at most `max` s
  const cdp = await page.context().newCDPSession(page);
  const vp = page.viewportSize();
  const scale = await page.evaluate(() => devicePixelRatio);
  cdp.on('Page.screencastFrame', ({ data, metadata, sessionId }) => {
    cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
    const file = join(dir, `f${String(frames.length).padStart(6, '0')}.jpg`);
    writeFileSync(file, Buffer.from(data, 'base64'));
    frames.push({ file, t: metadata.timestamp, wall: Date.now() / 1000 });
  });
  await cdp.send('Page.startScreencast', {
    format: 'jpeg', quality, everyNthFrame: 1,
    maxWidth: Math.round(vp.width * scale), maxHeight: Math.round(vp.height * scale),
  });
  return {
    async squeeze(fn, max = 1.2) {
      const a = Date.now() / 1000;
      try { return await fn(); } finally { squeezes.push({ a, b: Date.now() / 1000, max }); }
    },
    async stop(out, { fps = 60, crf = 16, hold = 1.5 } = {}) {
      await cdp.send('Page.stopScreencast').catch(() => {});
      const end = Date.now() / 1000;
      if (!frames.length) throw new Error('no frames captured');
      // concat list: each frame lasts until the next one; the last is held `hold` s so the end state can be read.
      // Squeezed waits shrink every frame's share of them by the same factor (wall clock → frame clock via `off`).
      const off = frames[0].t - frames[0].wall;
      const cuts = squeezes.map(({ a, b, max }) => ({ a: a + off, b: b + off, k: Math.min(1, max / Math.max(b - a, 1e-6)) }));
      const shown = (s, e) => cuts.reduce((d, c) => d - Math.max(0, Math.min(e, c.b) - Math.max(s, c.a)) * (1 - c.k), e - s);
      const lines = []; let seconds = 0;
      frames.forEach((f, i) => {
        const next = i + 1 < frames.length ? frames[i + 1].t : f.t + (end - f.wall) + hold;
        const d = Math.max(shown(f.t, next), 1e-4); seconds += d; // fps filter drops frames shorter than 1/fps
        lines.push(`file '${f.file}'`, `duration ${d.toFixed(4)}`);
      });
      lines.push(`file '${frames.at(-1).file}'`);
      const list = join(dir, 'list.txt');
      writeFileSync(list, lines.join('\n'));
      const r = spawnSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list,
        '-vf', `fps=${fps},format=yuv420p`, '-c:v', 'libx264', '-preset', 'slow', '-crf', String(crf),
        '-tune', 'animation', '-movflags', '+faststart', out], { stdio: 'inherit' });
      rmSync(dir, { recursive: true, force: true });
      if (r.error) throw r.error;
      if (r.status !== 0) throw new Error(`ffmpeg failed (${r.status})`);
      return { frames: frames.length, seconds: +seconds.toFixed(1),
        squeezed: squeezes.map(({ a, b, max }) => `${(b - a).toFixed(1)}s → ${Math.min(max, b - a).toFixed(1)}s`) };
    },
  };
}

// A visible pointer: the screencast has no cursor, so draw one that follows the mouse and pulses on press.
const CURSOR = `(() => {
  if (window.__cursor) return; window.__cursor = 1;
  const add = () => {
    const c = document.createElement('div');
    c.style.cssText = 'position:fixed;left:0;top:0;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;' +
      'background:rgba(255,196,0,.45);border:2px solid rgba(255,196,0,.95);z-index:2147483647;pointer-events:none;' +
      'transition:transform .12s ease;transform:translate(-100px,-100px)';
    document.documentElement.appendChild(c);
    let x = -100, y = -100, s = 1;
    const put = () => c.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')';
    addEventListener('mousemove', e => { x = e.clientX; y = e.clientY; put(); }, true);
    addEventListener('mousedown', () => { s = .7; put(); }, true);
    addEventListener('mouseup', () => { s = 1; put(); }, true);
  };
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', add) : add();
})();`;

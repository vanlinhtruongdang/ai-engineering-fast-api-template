// Narration for demo clips: a title card, a caption box that always names the clip, labelled boxes around what the
// caption talks about, brisk clicks, and slow waits played as a time-lapse. Rules: .agents/demo-clips.md.
//
//   import { launch } from '../recorder.mjs';            // from a scenario in scripts/demo/out/
//   import { director } from '../demo-kit.mjs';
//   const { browser, page } = await launch(); ...log in, open the start page...
//   const d = director(page);
//   await d.record();                                   // after the start page has loaded
//   await d.title('Health check reports readiness', 'The ready probe shows every dependency it checked');
//   const off = await d.box(locator, 'Status'); await d.say('…'); await off();
//   await d.click(button); await d.wait(() => panel.waitFor(), 'Waiting for the response');
//   console.log(await d.stop('/abs/out.mp4'));
import { record } from './recorder.mjs';

const ACCENT = '#f59e0b';
// time to read a caption: ~30 characters a second, never under 1.4 s
const readMs = text => Math.max(1400, 800 + text.length * 34);

export function director(page) {
  let rec = null, heading = '', boxes = 0;
  const caption = (title, text) => page.evaluate(([title, text]) => {
    let c = document.getElementById('__sub');
    if (!c) {
      c = document.createElement('div'); c.id = '__sub';
      c.style.cssText = 'position:fixed;left:24px;bottom:24px;max-width:46vw;padding:10px 18px 12px;border-radius:10px;' +
        'background:rgba(17,17,17,.88);color:#fff;font:500 19px/1.45 system-ui,"Segoe UI",Arial,sans-serif;' +
        'z-index:2147483646;pointer-events:none;box-shadow:0 6px 24px rgba(0,0,0,.25);transition:opacity .15s';
      c.innerHTML = '<div style="font-size:13px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;opacity:.7;margin-bottom:2px"></div><div></div>';
      document.body.appendChild(c);
    }
    c.children[0].textContent = title; c.children[0].style.display = title ? '' : 'none';
    c.children[1].textContent = text; c.style.opacity = text ? '1' : '0';
  }, [title, text]);

  return {
    async record() { rec = await record(page); },
    async stop(out) { await caption('', ''); return rec.stop(out, { hold: 0.6 }); },

    // full-screen title card, then the title stays as the caption's heading
    async title(title, sub = '') {
      heading = title;
      await page.evaluate(([title, sub]) => {
        const t = document.createElement('div'); t.id = '__title';
        t.style.cssText = 'position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;' +
          'gap:14px;background:rgba(15,23,42,.93);color:#fff;z-index:2147483646;pointer-events:none;text-align:center;' +
          'font-family:system-ui,"Segoe UI",Arial,sans-serif;transition:opacity .3s;padding:0 12vw';
        t.innerHTML = '<div style="font-size:44px;font-weight:700;line-height:1.25"></div><div style="font-size:24px;line-height:1.45;opacity:.8"></div>';
        t.children[0].textContent = title; t.children[1].textContent = sub;
        document.body.appendChild(t);
      }, [title, sub]);
      await page.waitForTimeout(readMs(title + sub));
      await page.evaluate(() => { const t = document.getElementById('__title'); t.style.opacity = '0'; setTimeout(() => t.remove(), 300); });
      await page.waitForTimeout(300);
    },

    // caption held exactly as long as it takes to read
    async say(text, ms) { await caption(heading, text); await page.waitForTimeout(ms ?? readMs(text)); },

    // labelled box that follows the element (scrolls, resizes); returns a function that removes it
    async box(locator, label = '') {
      // centre it when it is off screen or low enough for the bottom-left caption to cover it
      await locator.evaluate(el => {
        const r = el.getBoundingClientRect();
        if (r.top < 0 || r.bottom > innerHeight - 140) el.scrollIntoView({ block: 'center' });
      });
      const id = `__box${++boxes}`;
      await locator.evaluate((el, [id, label, accent]) => {
        const b = document.createElement('div'); b.id = id;
        b.style.cssText = `position:fixed;border:3px solid ${accent};border-radius:8px;box-shadow:0 0 0 4px rgba(245,158,11,.25);` +
          'z-index:2147483645;pointer-events:none;transition:opacity .15s';
        if (label) {
          const l = document.createElement('div'); l.textContent = label;
          l.style.cssText = `position:absolute;left:-3px;bottom:100%;margin-bottom:6px;background:${accent};color:#111;` +
            'font:600 15px/1.3 system-ui,"Segoe UI",Arial,sans-serif;padding:3px 10px;border-radius:6px;white-space:nowrap';
          b.appendChild(l);
        }
        document.body.appendChild(b);
        const place = () => {
          if (!b.isConnected) return;
          const r = el.getBoundingClientRect();
          Object.assign(b.style, { left: r.left - 6 + 'px', top: r.top - 6 + 'px', width: r.width + 12 + 'px', height: r.height + 12 + 'px' });
          requestAnimationFrame(place);
        };
        place();
      }, [id, label, ACCENT]);
      return () => page.evaluate(id => document.getElementById(id)?.remove(), id);
    },

    // brisk, visible pointer move, then click
    async click(locator) {
      await locator.scrollIntoViewIfNeeded();
      const b = await locator.boundingBox();
      if (!b) throw new Error('element not visible');
      await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2, { steps: 10 });
      await page.waitForTimeout(80);
      await page.mouse.down(); await page.mouse.up();
    },

    // a wait the viewer does not need to sit through: shown as a ≤1.2 s time-lapse with a "⏩" caption
    async wait(fn, label = 'Waiting', max = 1.2) {
      await caption(heading, `⏩ ${label}`);
      return rec ? rec.squeeze(fn, max) : fn();
    },
  };
}

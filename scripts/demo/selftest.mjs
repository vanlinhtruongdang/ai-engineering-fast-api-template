// Smoke check for the recorder and kit: records a page whose answer takes 6 s and checks that the wait was squeezed.
// Run after changing either file: node scripts/demo/selftest.mjs /tmp/selftest.mp4, then look at the clip.
import assert from 'node:assert/strict';
import { launch } from './recorder.mjs';
import { director } from './demo-kit.mjs';

const out = process.argv[2];
if (!out) throw new Error('usage: node scripts/demo/selftest.mjs <out.mp4>');
const { browser, page } = await launch();
await page.setContent(`<body style="font:20px system-ui;padding:60px"><h1>Demo page</h1>
<button id=go style="font-size:20px;padding:10px 20px">Ask</button><div id=ans></div>
<script>go.onclick=()=>setTimeout(()=>ans.innerHTML='<p id=a style="margin-top:300px;width:400px;padding:20px;background:#eef">Answer ready</p>',6000)</script></body>`);
const d = director(page);
await d.record();
await d.title('Clip title', 'What this clip proves');
await d.say('Click the button to ask.');
await d.click(page.locator('#go'));
await d.wait(() => page.locator('#a').waitFor(), 'Waiting for the answer');
const off = await d.box(page.locator('#a'), 'Answer');
await d.say('The answer appears, boxed.');
await off();
const r = await d.stop(out);
await browser.close();
console.log(JSON.stringify(r));
assert.equal(r.squeezed.length, 1);
assert.ok(r.seconds < 10, `6 s wait not squeezed: ${r.seconds} s`);

# Demo clips

How to record the browser clips that prove user-visible behaviour on a pull request: a frontend screen, an agent's
answer in a chat UI, or an API flow shown through `/docs`. Behaviour a test or a quoted command output proves needs no
clip.

Record last: after the [pull request review loop](agent-orchestration.md#pull-request-review-loop) has no P0/P1 open,
on a local run of the pull request head. A fix after recording means recording again.

A reviewer watches a clip once, without sound, often without the issue open. The clip has to say what it proves, show
it fast, and point at it.

## Tools

Install Node.js, Google Chrome and FFmpeg on the recording machine. From the repository root, run
`npm ci --prefix scripts/demo` to install Playwright and `mkdir -p scripts/demo/out` for local scenarios and clips.

- `recorder.mjs` (`launch`, `record`): headless Chrome at 1600×1000 @2x, CDP screencast encoded once to H.264 60 fps
  CRF 16, so fast transitions stay sharp. Draws a visible pointer, which the screencast lacks.
- `demo-kit.mjs`: `director(page)` → `record`, `title`, `say`, `box`, `click`, `wait`, `stop`. Use it for every clip;
  do not copy its helpers into a scenario script.
- `selftest.mjs`: records a sample page and checks that a 6 s wait is squeezed. Run it after changing either file.
- Scenario scripts and clips go in `scripts/demo/out/` (ignored by Git), run with `node` from the repository root.
  Clips are attached to the pull request, never committed.

## Rules

1. **One scenario, one clip, at most 45 s** (hard limit 60 s). Longer means two scenarios: split them.
2. **Open with a title card**: `d.title(<what is shown>, <what it proves>)`, one line each. The title then stays as
   the heading of every caption, so a viewer who jumps in mid-clip still knows which clip this is.
3. **Narrate every step with a caption** (`d.say`), one idea, at most ~90 characters, in the language the reviewers
   read. Say *what to look at and why it matters*, not "click the button". The caption appears while the screen
   changes, not before it.
4. **Box what the caption talks about**: `const off = await d.box(locator, '<short label>')`, then `say`, then
   `off()`. One box per point, removed before the next point. Never leave the viewer hunting for what a caption means.
5. **No idle time.** The only holds are `say` (reading time follows the caption length) and the title card. No bare
   `waitForTimeout`. Any wait over ~1 s (an agent answer, a job, a slow panel) goes through
   `d.wait(fn, '<what we wait for>')`: it shows a "⏩" caption and plays the wait as a ≤1.2 s time-lapse. `d.stop`
   reports each squeezed wait (`"42.0s → 1.2s"`); quote the real times next to the clip.
6. **Brisk pointer**: `d.click` (10 steps, 80 ms before the click). No hovering, no wandering between steps.
7. **Start recording on a loaded page** and end on the result: the last caption states the outcome, then `d.stop`
   (0.6 s hold).
8. **Clean data**: test data with no customer names or real credentials, the user already logged in before recording.
   Stop before any irreversible action and undo test changes afterwards. A clip with a mistake in it is re-recorded,
   not explained.

## Check before posting

- `ffprobe` each clip: 3200×2000, 60 fps, duration under the limit.
- Build a contact sheet and read it:
  `ffmpeg -i clip.mp4 -vf "fps=1/2.5,scale=640:-1,tile=4x3" -frames:v 1 sheet.png`. Look for the title card, legible
  captions that do not cover the boxed element, boxes on the right element, and no blank or loading frames that last.
- Attach each clip to the pull request so it plays inline, with one line on what it proves, the commit it ran on and
  the squeezed wait times. Say what was not recorded and what covers it instead.

## Show the player on GitHub

Drag the MP4 into the pull request description or a comment. Leave the URL GitHub inserts on its own line, with
a blank line above and below it. Keep the explanation in a separate paragraph. Save the edit, reload the pull
request and press Play to verify that the video plays in the conversation.

## Skeleton

`scripts/demo/out/ready-probe.mjs`:

```js
import { launch } from '../recorder.mjs';
import { director } from '../demo-kit.mjs';

const { browser, page } = await launch();
await page.goto('http://localhost:1114/docs');
await page.getByText('/health/ready').first().waitFor();
const d = director(page);
await d.record();
await d.title('Readiness probe', 'GET /api/v1/health/ready answers ok with no external dependency');
const op = page.locator('.opblock').filter({ hasText: '/health/ready' }).first();
const off = await d.box(op, 'Readiness');
await d.say('The versioned readiness route, documented with its response schema.');
await off();
await d.click(op.locator('.opblock-summary'));
await d.click(page.getByRole('button', { name: 'Try it out' }));
await d.click(page.getByRole('button', { name: 'Execute' }));
const body = op.locator('.responses-wrapper .response .highlight-code').first();
await d.wait(() => body.waitFor(), 'Waiting for the response');
const off2 = await d.box(body, 'Response');
await d.say('Status ok: the service is ready to take traffic.');
await off2();
console.log(await d.stop('scripts/demo/out/ready-probe.mp4'));
await browser.close();
```

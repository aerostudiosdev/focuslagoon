/* FocusLagoon website: draws the living friends, off the page's own thread so scrolling stays smooth.
   Everything it needs comes from this site: the Rive runtime (rive/runtime, MIT) and the friends (rive/friends). */

/* The runtime asks the page for a scratch canvas. There is no page in here, so it gets one of the worker's own. */
self.document = { createElement: () => new OffscreenCanvas(1, 1) };

const files = new Map();
const actors = new Map();
let rive = null, running = false, last = 0, busy = 0, turn = 0;
const frame = self.requestAnimationFrame ? (fn) => self.requestAnimationFrame(fn) : (fn) => setTimeout(() => fn(performance.now()), 16);

const ready = (async () => {
  const [{ default: Rive }, wasmBinary] = await Promise.all([import(`./runtime/rive.mjs${self.location.search}`), bytes(new URL(`./runtime/rive.wasm.gz${self.location.search}`, import.meta.url))]);
  rive = await Rive({ wasmBinary });
})();
ready.catch((e) => postMessage({ say: 'off', why: String(e) }));

/** The packed file (gzip), unpacked. A server that already unpacked it on the way is fine too. */
async function bytes(url) {
  const answer = await fetch(url);
  if (!answer.ok) throw new Error(`${answer.status} ${url}`);
  const raw = new Uint8Array(await answer.arrayBuffer());
  if (raw[0] !== 0x1f || raw[1] !== 0x8b) return raw;
  return new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}
function open(url) {
  if (!files.has(url)) files.set(url, Promise.all([bytes(url), ready]).then(([b]) => rive.load(b)));
  return files.get(url);
}

async function add({ id, canvas, url, state, on }) {
  const actor = { id, canvas, on, state, until: 0, board: null, first: true };
  actors.set(id, actor);
  try {
    const file = await open(url);
    if (!actors.has(id)) return;
    const board = file.defaultArtboard();
    const machine = new rive.StateMachineInstance(board.stateMachineByIndex(0), board);
    /* Friends have moods, decor (state: null) doesn't. */
    const model = state === null ? null : file.defaultArtboardViewModel(board);
    if (model) {
      const values = model.defaultInstance() || model.instance();
      board.bindViewModelInstance(values); machine.bindViewModelInstance(values);
      actor.mood = values.number('state');
    }
    Object.assign(actor, { board, machine, renderer: rive.makeRenderer(canvas) });
    if (actor.mood) actor.mood.value = actor.state;
    /* A little way into the movement, so friends of a kind don't all move as one. */
    const start = 0.4 + (id % 7) * 0.31;
    for (let t = 0; t < start; t += 1 / 30) { machine.advance(1 / 30); board.advance(1 / 30); }
    wake();
  } catch (e) { postMessage({ say: 'gone', id, why: String(e) }); }
}

function paint(actor, seconds, now) {
  if (actor.until && now > actor.until) { actor.until = 0; if (actor.mood) actor.mood.value = actor.state; }
  if (actor.size) { [actor.canvas.width, actor.canvas.height] = actor.size; actor.size = null; }
  actor.machine.advance(seconds); actor.board.advance(seconds);
  const r = actor.renderer;
  r.clear(); r.save();
  r.align(rive.Fit.contain, rive.Alignment.center, { minX: 0, minY: 0, maxX: actor.canvas.width, maxY: actor.canvas.height }, actor.board.bounds);
  actor.board.draw(r);
  r.restore(); r.flush?.();
  if (actor.first) { actor.first = false; postMessage({ say: 'here', id: actor.id }); }
}

function loop(now) {
  const seconds = Math.min(0.1, (now - last) / 1000); last = now; turn ^= 1;
  const begun = performance.now(); let shown = 0;
  /* On slow devices each friend is drawn every other frame. */
  const half = busy > 9;
  for (const actor of actors.values()) {
    if (!actor.on || !actor.board) continue;
    shown++;
    actor.owed = (actor.owed || 0) + seconds;
    if (half && !actor.first && (shown & 1) === turn) continue;
    paint(actor, Math.min(0.1, actor.owed), now); actor.owed = 0;
  }
  rive.resolveAnimationFrame();
  busy += (performance.now() - begun - busy) * 0.08;
  if (shown) frame(loop); else running = false;
}
function wake() { if (!running && rive) { running = true; last = performance.now(); frame(loop); } }

onmessage = ({ data: m }) => {
  if (m.do === 'add') return void add(m);
  if (m.do === 'load') return void open(m.url).catch(() => {});
  const actor = actors.get(m.id); if (!actor) return;
  if (m.do === 'size') actor.size = [m.w, m.h];
  if (m.do === 'show') { actor.on = m.on; actor.owed = 0; if (m.on) wake(); }
  if (m.do === 'mood') {
    if (m.ms) actor.until = performance.now() + m.ms; else { actor.state = m.state; actor.until = 0; }
    if (actor.mood) actor.mood.value = m.state;
  }
  if (m.do === 'end') { actors.delete(m.id); actor.machine?.delete(); actor.board?.delete(); }
};

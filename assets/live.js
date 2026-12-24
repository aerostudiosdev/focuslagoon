/* FocusLagoon website: brings the friends on a page to life.
   A friend is <span class="pal" data-riv="turtle" data-state="1"><img …></span>: the picture is there from the start and stays
   where there is no live version (Reduce Motion, data saver, older browsers). Otherwise a canvas takes its place once it is drawn. */
export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const here = new URL('.', import.meta.url);
const version = new URL(import.meta.url).search;
const able = !calm && !navigator.connection?.saveData && 'OffscreenCanvas' in window && 'DecompressionStream' in window
  && 'transferControlToOffscreen' in HTMLCanvasElement.prototype && typeof WebAssembly === 'object';
export const STATE = { idle: 0, swim: 1, joy: 2, sad: 3, fly: 4, walk: 5, dive: 6, leap: 7, eat: 8, sleepy: 9 };

/** Where a friend can be told to look (drawings from 1.1 on). */
export const LOOK = { free: 0, ahead: 1, up: 2, down: 3, back: 4 };

const pals = new Map();
let worker = null, count = 0, started = false, night = matchMedia('(prefers-color-scheme: dark)').matches;
/** Dusk or dawn: friends that have a night of their own change their light. */
export function nightfall(on) { night = on; for (const p of pals.values()) p.light(); }

function stage() {
  if (worker) return worker;
  worker = new Worker(new URL(`rive/stage.js${version}`, here), { type: 'module' });
  worker.onmessage = ({ data: m }) => {
    if (m.say === 'off') { for (const p of pals.values()) p.rest(); return; }
    const pal = pals.get(m.id); if (!pal) return;
    if (m.say === 'here') pal.arrived(m.acts); else pal.rest();
  };
  worker.onerror = () => { for (const p of pals.values()) p.rest(); };
  return worker;
}

/* Close to the screen: load and draw. Off the screen: rest. */
const near = able ? new IntersectionObserver((entries) => {
  for (const e of entries) { const pal = e.target.pal; if (!pal) continue; pal.near = e.isIntersecting; pal.update(); }
}, { rootMargin: '120px' }) : null;
const sizes = able ? new ResizeObserver((entries) => { for (const e of entries) e.target.pal?.measure(); }) : null;

class Pal {
  constructor(el) {
    this.el = el; this.id = ++count; this.state = +(el.dataset.state || 1); this.near = false; this.live = false; this.gone = false; this.acts = false; this.eyes = 0; this.dark = 'dark' in el.dataset; this.lit = night || this.dark;
    el.pal = this; pals.set(this.id, this);
    if (able) { near.observe(el); sizes.observe(el); }
  }
  get url() { return new URL(`rive/${this.el.dataset.kind || 'friends'}/${this.el.dataset.riv}.riv.gz${version}`, here).href; }
  update() {
    if (!able || !started || this.gone) return;
    if (this.near && !this.canvas) this.enter();
    else if (this.canvas) stage().postMessage({ do: 'show', id: this.id, on: this.near });
  }
  enter() {
    const canvas = this.canvas = document.createElement('canvas'); canvas.setAttribute('aria-hidden', 'true');
    this.el.append(canvas);
    const [w, h] = this.pixels(); canvas.width = w; canvas.height = h;
    const off = canvas.transferControlToOffscreen();
    stage().postMessage({ do: 'add', id: this.id, canvas: off, url: this.url, state: this.el.dataset.kind ? null : this.state, night: this.lit, on: true }, [off]);
    this.size = `${w}x${h}`;
  }
  /* The canvas can be larger than its friend's place (style.css, .lively), so what swims by isn't cut off. */
  pixels() { const k = Math.min(2, devicePixelRatio || 1); return [Math.max(2, Math.round(this.canvas.offsetWidth * k)), Math.max(2, Math.round(this.canvas.offsetHeight * k))]; }
  measure() {
    if (!this.canvas) return; const [w, h] = this.pixels(); const size = `${w}x${h}`;
    if (size !== this.size && w > 2) { this.size = size; stage().postMessage({ do: 'size', id: this.id, w, h }); }
  }
  arrived(acts) { this.live = true; this.acts = acts; this.el.classList.add('live'); }
  /** Back to the picture: something didn't load. */
  rest() { this.gone = true; this.live = false; this.el.classList.remove('live'); this.canvas?.remove(); }
  /** How it feels: for good, or for `ms` milliseconds. */
  mood(state, ms) { if (!ms) this.state = state; if (this.canvas && !this.gone) stage().postMessage({ do: 'mood', id: this.id, state, ms }); }
  tell(message) { if (this.canvas && !this.gone) stage().postMessage({ ...message, id: this.id }); }
  /** Day or night: that of the page, or always night where the water is dark. */
  dim(on) { if (on !== this.dark) { this.dark = on; this.light(); } }
  light() { const on = night || this.dark; if (on !== this.lit) { this.lit = on; this.tell({ do: 'night', on }); } }
  look(to) { if (this.acts && to !== this.eyes) { this.eyes = to; this.tell({ do: 'look', to }); } }
  turn(on) { this.tell({ do: 'turn', on }); }
  /** Its own answer to a tap. False if its drawing has none. */
  tap() { if (this.acts) this.tell({ do: 'tap' }); return this.acts; }
  /** Someone else takes this place. `still`: their picture, as HTML. */
  become(riv, still, state = this.state) {
    this.leave(); const el = this.el; el.dataset.riv = riv; el.dataset.state = state; el.classList.remove('live');
    el.querySelector('picture, img').outerHTML = still;
    return new Pal(el);
  }
  leave() { near?.unobserve(this.el); sizes?.unobserve(this.el); if (this.canvas && !this.gone) stage().postMessage({ do: 'end', id: this.id }); this.canvas?.remove(); pals.delete(this.id); this.el.pal = null; this.el.classList.remove('live'); }
}

export const pal = (el) => el.pal || new Pal(el);
export const canLive = able;
/** Fetches a friend ahead of time. */
export const fetchPal = (riv) => { if (able && started) stage().postMessage({ do: 'load', url: new URL(`rive/friends/${riv}.riv.gz${version}`, here).href }); };

/** Once the page itself is there and has a quiet moment. */
export function start() {
  document.querySelectorAll('.pal').forEach(pal);
  if (!able) return;
  const go = () => { started = true; for (const p of pals.values()) p.update(); };
  const quiet = () => ('requestIdleCallback' in window ? requestIdleCallback(go, { timeout: 1500 }) : setTimeout(go, 200));
  if (document.readyState === 'complete') quiet(); else addEventListener('load', quiet, { once: true });
}

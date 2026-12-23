/* FocusLagoon website: tap the water and bubbles rise, tap a friend and it is happy and says something.
   Shared by the dive (dive.js) and the text pages (page.js). */
const { calm, STATE, pal } = await import(`./live.js${new URL(import.meta.url).search}`);

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

/** `n` bubbles from a point inside `host` (which has to be positioned). */
export function bubbles(host, x, y, n = 7, spread = 40) {
  if (calm) return;
  for (let i = 0; i < n; i++) {
    const b = document.createElement('i'), s = 6 + Math.random() * 14;
    b.className = 'burst';
    b.style.cssText = `left:${x - s / 2 + (Math.random() - 0.5) * spread}px;top:${y - s / 2 + (Math.random() - 0.5) * 20}px;width:${s}px;height:${s}px;--dx:${((Math.random() - 0.5) * 60) | 0}px;--dy:${(-120 - Math.random() * 140) | 0}px;animation-delay:${i * 45}ms`;
    b.addEventListener('animationend', () => b.remove());
    host.append(b);
  }
}

let speaking = null;
/** A speech bubble over the friend; it goes along while the friend swims on. */
export function say(el, text) {
  speaking?.remove();
  const s = speaking = document.createElement('div'); s.className = 'say'; s.setAttribute('role', 'status'); s.textContent = text;
  document.body.append(s);
  const w = s.offsetWidth, h = s.offsetHeight;
  const place = () => {
    if (!s.isConnected) return;
    const r = el.getBoundingClientRect(), mid = r.left + r.width / 2;
    const x = clamp(mid - w / 2, 12, innerWidth - w - 12);
    const above = r.top + r.height * 0.14 - h - 10, below = above < 8;
    s.classList.toggle('below', below);
    s.style.setProperty('--tip', `${clamp(mid - x, 24, w - 24)}px`);
    s.style.translate = `${x}px ${below ? r.top + r.height * 0.9 + 10 : above}px`;
    requestAnimationFrame(place);
  };
  place();
  s.addEventListener('animationend', () => s.remove());
  if (calm) setTimeout(() => s.remove(), 4200);
}

const taps = new WeakMap();
/** Tapped: bubbles, a line, and either its own answer (drawings from 1.1 on, every other time) or joy and a little hop.
    `water` is where the bubbles rise. */
export function greet(el, line, water) {
  const n = (taps.get(el) ?? 0) + 1; taps.set(el, n);
  el.classList.remove('hop');
  if (n % 2 === 0 || !pal(el).tap()) { pal(el).mood(STATE.joy, 1700); void el.offsetWidth; el.classList.add('hop'); }
  if (water) { const r = el.getBoundingClientRect(), z = water.getBoundingClientRect(); bubbles(water, r.left - z.left + r.width / 2, r.top - z.top + r.height * 0.4); }
  say(el, line);
}

const turns = {};
/** The next line of a friend, one after the other. */
export const nextLine = (who, lines) => lines[turns[who] = ((turns[who] ?? -1) + 1) % lines.length];

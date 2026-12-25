/* FocusLagoon website, home page: everything on the dive that moves or answers.
   No tracking, no cookies, nothing stored, nothing fetched from anywhere but this site. */
const version = new URL(import.meta.url).search;
const [{ calm, STATE, LOOK, pal, canLive, fetchPal, nightfall, start }, talk] = await Promise.all([import(`./live.js${version}`), import(`./talk.js${version}`)]);
const { bubbles, nextLine: lineOf } = talk;

const root = document.documentElement;
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const de = root.lang === 'de';
const up = new URL('..', import.meta.url).href;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const mix = (a, b, t) => a + (b - a) * t;
const smooth = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const later = (ms) => new Promise((done) => setTimeout(done, ms));
const words = (el) => JSON.parse($('script.words', el).textContent);
const FRIENDS = JSON.parse($('#friends-data').textContent);
/** The picture of a friend, with its night if it has one. */
const still = (riv) => `<picture>${FRIENDS[idOf(riv)]?.d ? `<source class="night-pic" media="${nightSheet.media}" srcset="${up}assets/art/friends/${riv}-night.webp">` : ''}<img src="${up}assets/art/friends/${riv}.webp" alt=""></picture>`;
root.classList.add('alive');

/** A friend that was tapped is happy and says its next line (or the given one). */
const greet = (el, id, line) => talk.greet(el, line || lineOf(id, FRIENDS[id].l), el.closest('.zone'));
const idOf = (riv) => Object.keys(FRIENDS).find((id) => FRIENDS[id].r === riv);

/* ---------- Night ---------- */
const nightSheet = $('#night'), system = matchMedia('(prefers-color-scheme: dark)');
const nightSwitch = $('.switch'), sun = $('.sun');
let night = system.matches, byHand = false;
const skyNow = () => getComputedStyle(root).getPropertyValue('--sky-1');
function showNight(on) {
  night = on; const was = skyNow();
  if (byHand) {
    nightSheet.media = on ? 'all' : 'not all';
    for (const s of $$('source.night-pic')) s.media = nightSheet.media;
  }
  nightSwitch.setAttribute('aria-checked', on);
  sun.dayLabel ??= sun.getAttribute('aria-label'); sun.setAttribute('aria-label', on ? sun.dataset.day : sun.dayLabel);
  colours = null; nightfall(on); dive();
  /* Safari only puts the other stylesheet on a moment later, so the water is read again once it is there. */
  if (byHand) { let tries = 0; const again = () => { if (skyNow() !== was) { colours = null; dive(); } else if (++tries < 90) requestAnimationFrame(again); }; requestAnimationFrame(again); }
}
function flipNight() {
  byHand = true;
  const go = () => showNight(!night);
  if (document.startViewTransition && !calm) { root.classList.add('night-falls'); document.startViewTransition(go).finished.finally(() => { root.classList.remove('night-falls'); if (tint) { tinted = ''; setTimeout(retint, 60); } }); } else go();
}
nightSwitch.addEventListener('click', flipNight); sun.addEventListener('click', flipNight);
system.addEventListener('change', () => { if (!byHand) showNight(system.matches); });

/* ---------- How deep we are ---------- */
const zones = $$('.zone'), marks = $$('[data-depth]');
const head = $('.site-head'), themes = $$('meta[name="theme-color"]');
let colours = null, bounds = null;
const hex = (c) => { const n = parseInt(c.trim().slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
function measure() {
  const y = scrollY;
  bounds = marks.map((el) => ({ el, y: el.getBoundingClientRect().top + y, m: +el.dataset.depth }));
  bounds.end = document.scrollingElement.scrollHeight - innerHeight;
  colours = null;
}
/** The colour of the water at each height of the page, as the zones paint it. */
function readColours() {
  const css = getComputedStyle(root), c = (n) => hex(css.getPropertyValue(n)), y = scrollY, stops = [];
  const at = (el) => { const r = el.getBoundingClientRect(); return [r.top + y, r.bottom + y]; };
  const [s0, s1] = at(zones[0]), below = parseFloat(getComputedStyle(zones[0]).getPropertyValue('--below'));
  stops.push([s0, c('--sky-1')], [s0 + (s1 - below - s0) * 0.62, c('--sky-2')], [s1 - below - 1, c('--sky-3')], [s1 - below, c('--sea-1')], [s1, c('--sea-2')]);
  const [, l1] = at(zones[1]); stops.push([l1 - 900, c('--sea-3')], [l1, c('--sea-4')]);
  ['--sea-5', '--sea-6', '--sea-7', '--sea-9', '--sea-10'].forEach((n, i) => stops.push([at(zones[i + 2])[1], c(n)]));
  return stops;
}
function waterAt(y) {
  const s = colours ??= readColours(); let i = 1;
  while (i < s.length - 1 && s[i][0] < y) i++;
  const [y0, a] = s[i - 1], [y1, b] = s[i], t = clamp((y - y0) / Math.max(1, y1 - y0), 0, 1);
  return `rgb(${a.map((v, k) => Math.round(mix(v, b[k], t))).join()})`;
}
let metres = 0, zoneNow = 0;
function depthAt(y) {
  const probe = y + innerHeight * 0.45; let i = 0;
  while (i < bounds.length - 1 && bounds[i + 1].y < probe) i++;
  zoneNow = i;
  const a = bounds[i], b = bounds[i + 1];
  if (y > bounds.end - 4) return 3800;
  return b ? mix(a.m, b.m, (probe - a.y) / Math.max(1, b.y - a.y)) : a.m;
}

/* ---------- How friends turn and where they look ---------- */
const MIDDLE = 230; /* ms: a friend that turns by itself looks the same mirrored at this moment */
/** Turns `f` to its `face`: its own way if its drawing can (from 1.1 on), otherwise with a quick roll. */
function swing(f, now, dt, pace) {
  const p = f.el.pal; f.turn ??= 1;
  if (!p?.acts) { f.turn = mix(f.turn, f.face, 1 - Math.exp(-dt * pace)); return; }
  const there = Math.sign(f.turn) === f.face;
  if (there) { f.turn = f.face; if (f.middle) { f.middle = 0; p.turn(false); } }
  else if (!f.middle) { f.middle = now + MIDDLE; p.turn(true); }
  else if (now >= f.middle) { f.middle = 0; f.turn = f.face; p.turn(false); }
}
/** From a friend `size` wide to something `dx`, `dy` away. What touches it already, it needn't look for. */
const lookTo = (dx, dy, face, size) => (Math.hypot(dx, dy) < size * 0.4 ? LOOK.free : Math.abs(dy) > Math.abs(dx) * 1.1 ? (dy < 0 ? LOOK.up : LOOK.down) : dx * face < 0 ? LOOK.back : LOOK.ahead);

/* ---------- The turtle dives along ---------- */
const COMMENTS = de
  ? { 0: 'Das Wasser ist herrlich. Kommst du mit?', 30: 'Komm, ich zeig dir meine Lieblingsorte.', 180: 'Hier draußen kenne ich jeden.', 420: 'Pst. Hier schlafen gerade ein paar Apps.', 1600: 'Hier unten leuchtet jeder ein bisschen.', 2900: 'Was ich weiß, bleibt unter uns.', 3800: 'Tiefer geht’s nicht. Jedenfalls nicht beim Scrollen.' }
  : { 0: 'The water’s lovely. Are you coming?', 30: 'Come on, I’ll show you my favorite places.', 180: 'I know everyone out here.', 420: 'Shh. A few apps are asleep down here.', 1600: 'Everyone glows a little down here.', 2900: 'What I know stays between us.', 3800: 'This is as deep as it gets. By scrolling, anyway.' };
const wide = matchMedia('(min-width: 1420px)');
const gauge = document.createElement('nav'); gauge.className = 'gauge'; gauge.setAttribute('aria-label', de ? 'Tauchtiefe' : 'Depth');
gauge.innerHTML = `<ol>${zones.map((z) => `<li><a href="#${z.id}"><i class="pearl"></i><span>${z.dataset.name}</span></a></li>`).join('')}</ol><p class="metres" aria-hidden="true"><b>0</b> m</p>`;
document.body.append(gauge);
const number = $('.metres b', gauge), depthMark = $('.metres', gauge), beads = $$('li', gauge);

const diver = $('.diver');
let swimmer = null;
if (canLive && diver) {
  const spot = document.createElement('span'); spot.className = 'diver spot'; diver.before(spot);
  diver.classList.remove('diver'); diver.classList.add('along'); document.body.append(diver);
  swimmer = { el: diver, spot, x: 0, y: 0, vx: 0, vy: 0, s: 1, face: 1, tilt: 0, placed: false, afloat: false, state: STATE.swim };
  let told = null; /* first what fits the place, then what it always wanted to say */
  const speak = () => { const m = bounds[zoneNow].m; greet(diver, 'turtle', COMMENTS[m] && told !== m ? COMMENTS[m] : null); told = m; };
  diver.setAttribute('role', 'button'); diver.tabIndex = 0; diver.setAttribute('aria-label', FRIENDS.turtle.n);
  diver.addEventListener('click', speak); diver.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); speak(); } });
}
if (!swimmer && diver) { /* it stays up there, so on small screens its picture sits next to the depth */
  const picture = $('picture, img', diver).cloneNode(true); picture.classList.add('aboard'); gauge.append(picture);
}
let gliding = false, before = 0;
function aim() {
  const { spot } = swimmer, r = spot.getBoundingClientRect(), w = r.width, g = gauge.getBoundingClientRect();
  const t = smooth((scrollY - innerHeight * 0.12) / (innerHeight * 0.75));
  const size = wide.matches ? 88 : 58, k = size / w;
  const down = clamp(scrollY / Math.max(1, bounds.end), 0, 1);
  const dock = wide.matches ? [g.right - 40 - size / 2, g.top + 10 + down * (g.height - 20)] : [g.left + 34, g.top + g.height / 2 - 2];
  return { x: mix(r.left + w / 2, dock[0], t), y: mix(r.top + w / 2, dock[1], t), s: mix(1, k, t), w, t };
}
function glide(now) {
  const m = swimmer, dt = Math.min(0.05, (now - before) / 1000 || 0.016); before = now;
  const goal = aim();
  if (!m.placed) { m.x = goal.x; m.y = goal.y; m.s = goal.s; m.placed = true; }
  const pull = 26 + goal.t * 20, drag = 10;
  m.vx += ((goal.x - m.x) * pull - m.vx * drag) * dt; m.vy += ((goal.y - m.y) * pull - m.vy * drag) * dt;
  m.x += m.vx * dt; m.y += m.vy * dt; m.s = mix(m.s, goal.s, 1 - Math.exp(-dt * 7));
  /* It looks where it swims, and noses up or down with the scroll. */
  if (Math.abs(m.vx) > 60) m.face = m.vx > 0 ? 1 : -1; else if (goal.t > 0.98) m.face = wide.matches ? -1 : 1; else if (goal.t < 0.02) m.face = 1;
  const nose = clamp(m.vy * 0.05, -26, 26) * m.face;
  m.tilt = mix(m.tilt, nose, 1 - Math.exp(-dt * 6)); swing(m, now, dt, 9);
  if (Math.abs(m.vy) > 220) { m.ahead = true; m.el.pal?.look(m.vy > 0 ? LOOK.down : LOOK.up); } else if (m.ahead) { m.ahead = false; m.el.pal?.look(LOOK.free); }
  const flip = Math.abs(m.turn) < 0.12 ? 0.12 * Math.sign(m.turn || 1) : m.turn;
  /* Safari on the iPhone shows the page beneath its bar, but cuts off there whatever is fixed. So down there it belongs to the page. */
  const low = m.y + goal.w * m.s * 0.5 - innerHeight; if (m.afloat ? low < -8 : low > -2) m.el.classList.toggle('afloat', (m.afloat = !m.afloat));
  const sea = m.afloat ? scrollY : 0;
  m.el.style.width = `${goal.w}px`;
  m.el.style.transform = `translate3d(${m.x - goal.w / 2}px,${m.y - goal.w / 2 + sea}px,0) scale(${m.s}) rotate(${m.tilt.toFixed(2)}deg) scaleX(${flip.toFixed(3)})`;
  const still = Math.hypot(m.vx, m.vy) < 2 && Math.hypot(goal.x - m.x, goal.y - m.y) < 0.6 && Math.abs(goal.s - m.s) < 0.004 && Math.abs(m.turn - m.face) < 0.01 && Math.abs(m.tilt) < 0.2;
  if (still) gliding = false; else requestAnimationFrame(glide);
}
/* In between it watches the mouse or the finger. */
if (swimmer) {
  let seen = null, soon = 0, bored = 0;
  const watchIt = () => { soon = 0; if (swimmer.ahead) return; diver.pal?.look(lookTo(seen.x - swimmer.x, seen.y - swimmer.y, swimmer.face, diver.offsetWidth * swimmer.s)); clearTimeout(bored); bored = setTimeout(() => diver.pal?.look(LOOK.free), 2600); };
  const notice = (e) => { seen = { x: e.clientX, y: e.clientY }; soon ||= setTimeout(watchIt, 180); };
  addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') notice(e); }, { passive: true }); addEventListener('pointerdown', notice, { passive: true });
}
const move = () => { if (swimmer && bounds && !gliding) { gliding = true; before = performance.now(); requestAnimationFrame(glide); } };

/* Safari on the iPhone paints the strip behind the clock like whatever is fixed to the top edge (.tint), but it looks at
   the colour of each element only once. So while the water changes, it gets a fresh one now and then. */
let tint = CSS.supports('-webkit-touch-callout', 'none') ? $('.tint') : null, tinted = '', tinting = 0;
function retint() {
  tinting = 0; const colour = waterAt(scrollY + 3); if (colour === tinted) return;
  const next = tint.cloneNode(); next.style.backgroundColor = tinted = colour; tint.replaceWith(next); tint = next;
}
let due = false, shown = '';
function dive() {
  due = false; if (!bounds) return;
  const y = scrollY, colour = waterAt(y + 31), m = metres = Math.max(0, Math.round(depthAt(y)));
  head.style.setProperty('--here', y > 6 ? colour : 'transparent'); head.classList.toggle('scrolled', y > 6);
  document.body.classList.toggle('deep-down', night || y + 31 > bounds[2].y - 420);
  if (swimmer) pal(diver).dim(y + innerHeight * 0.5 > bounds[4].y); /* from the twilight on it swims in the moonlight */
  document.body.classList.toggle('below', y > innerHeight * 3);
  if (tint && !tinting) tinting = setTimeout(retint, 120);
  if (colour !== shown) { shown = colour; for (const t of themes) t.content = colour; }
  const text = m.toLocaleString(root.lang); if (number.textContent !== text) number.textContent = text;
  gauge.classList.toggle('there', y > innerHeight * (wide.matches ? 0.4 : 0.78)); /* on phones it is the turtle's little boat: it comes when the turtle does */
  const z = Math.max(0, zones.findLastIndex((el) => el.offsetTop < y + innerHeight * 0.45));
  beads.forEach((b, i) => { b.classList.toggle('now', i === z); b.classList.toggle('past', i < z); });
  depthMark.style.setProperty('--down', clamp(y / Math.max(1, bounds.end), 0, 1).toFixed(4));
  move();
}
let resting = 0;
const onScroll = () => {
  gauge.classList.add('going'); clearTimeout(resting); resting = setTimeout(() => gauge.classList.remove('going'), 1600);
  if (!due) { due = true; requestAnimationFrame(dive); }
};
addEventListener('scroll', onScroll, { passive: true });
const remeasure = () => { measure(); dive(); };
new ResizeObserver(remeasure).observe($('main')); addEventListener('resize', remeasure);
measure(); showNight(night);

/* Off the screen everything rests: no animation runs where nobody looks. */
const watch = new IntersectionObserver((es) => { for (const e of es) e.target.classList.toggle('here', e.isIntersecting); }, { rootMargin: '80px' });
zones.forEach((z) => watch.observe(z));

/* ---------- Friends that swim about (lagoon and open ocean) ---------- */
const MANNERS = { whale: 'calm', dolphin: 'curious', octopus: 'shy', sunfish: 'calm', clownfish: 'shy', seaOtter: 'curious', mantaRay: 'calm' };
class School {
  constructor(el) {
    this.el = el; this.fish = []; this.pointer = null; this.on = false; this.last = 0;
    this.size();
    for (const f of $$('.pal', el)) this.join(f);
    if (calm) return;
    new ResizeObserver(() => this.size()).observe(el);
    new IntersectionObserver(([e]) => { this.on = e.isIntersecting; if (this.on) this.run(); }, { rootMargin: '60px' }).observe(el);
    const zone = el.closest('.zone');
    zone.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' || e.buttons) this.point(e); }, { passive: true });
    zone.addEventListener('pointerdown', (e) => this.point(e), { passive: true });
    zone.addEventListener('pointerleave', () => { this.pointer = null; });
  }
  size() { const w = this.el.clientWidth, h = this.el.clientHeight; if (this.w && w) for (const f of this.fish) { f.x *= w / this.w; f.y *= h / this.h; } this.w = w; this.h = h; }
  point(e) { const r = this.el.getBoundingClientRect(); this.pointer = { x: e.clientX - r.left, y: e.clientY - r.top, at: performance.now() }; }
  join(el, from) {
    const s = el.offsetWidth, id = el.dataset.id || idOf(el.dataset.riv);
    const f = { el, id, s, speed: +(el.dataset.speed || 28), x: from ? from.x : el.offsetLeft + s / 2, y: from ? from.y : el.offsetTop + s / 2, vx: 0, vy: 0, face: 1, turn: 1, tilt: 0, rest: 0, manner: MANNERS[id] || 'curious' };
    f.goal = from ? { x: from.to.x, y: from.to.y } : null;
    if (!calm) { el.style.left = el.style.top = '0'; el.style.translate = 'none'; }
    this.fish.push(f); if (!calm) this.put(f);
    el.addEventListener('click', () => { greet(el, id); f.rest = 1.4; });
    return f;
  }
  somewhere(f) {
    const m = f.s * 0.42;
    return { x: mix(m, this.w - m, Math.random()), y: mix(m, this.h - m, Math.random()) };
  }
  run() { if (this.running || calm) return; this.running = true; this.last = performance.now(); requestAnimationFrame((t) => this.step(t)); }
  step(now) {
    if (!this.on) { this.running = false; return; }
    const dt = Math.min(0.05, (now - this.last) / 1000); this.last = now;
    if (this.pointer && now - this.pointer.at > 2600) this.pointer = null;
    for (const f of this.fish) {
      if (!f.goal || Math.hypot(f.goal.x - f.x, f.goal.y - f.y) < f.s * 0.35) f.goal = this.somewhere(f);
      let gx = f.goal.x, gy = f.goal.y, speed = f.speed;
      const p = this.pointer;
      if (p) {
        const dx = p.x - f.x, dy = p.y - f.y, d = Math.hypot(dx, dy) || 1;
        f.el.pal?.look(d < 520 ? lookTo(dx, dy, f.face, f.s) : LOOK.free);
        if (f.manner === 'shy' && d < f.s * 1.5) { gx = f.x - (dx / d) * f.s * 2; gy = f.y - (dy / d) * f.s * 2; speed *= 3.4; f.goal = { x: clamp(gx, f.s / 2, this.w - f.s / 2), y: clamp(gy, f.s / 2, this.h - f.s / 2) }; }
        else if (f.manner === 'curious' && d < 460) { gx = p.x - (dx / d) * f.s * 0.62; gy = p.y - (dy / d) * f.s * 0.62; speed *= d > f.s ? 2.2 : 0.8; if (d < f.s * 0.8) speed = 0; }
      } else f.el.pal?.look(LOOK.free);
      if (f.rest > 0) { f.rest -= dt; speed = 0; }
      const dx = gx - f.x, dy = gy - f.y, d = Math.hypot(dx, dy) || 1, ease = 1 - Math.exp(-dt * (speed > f.speed * 2 ? 4 : 1.4));
      f.vx += ((dx / d) * speed - f.vx) * ease; f.vy += ((dy / d) * speed * 0.7 - f.vy) * ease;
      /* Friends keep a little room between them. */
      for (const o of this.fish) if (o !== f) { const ox = f.x - o.x, oy = f.y - o.y, od = Math.hypot(ox, oy) || 1, room = (f.s + o.s) * 0.36; if (od < room) { f.vx += (ox / od) * (room - od) * dt * 1.6; f.vy += (oy / od) * (room - od) * dt * 1.6; } }
      f.x = clamp(f.x + f.vx * dt, f.s * 0.3, this.w - f.s * 0.3); f.y = clamp(f.y + f.vy * dt, f.s * 0.3, this.h - f.s * 0.3);
      if (Math.abs(f.vx) > 5) f.face = Math.sign(f.vx);
      swing(f, now, dt, 6); f.tilt = mix(f.tilt, clamp(f.vy * 0.35, -16, 16) * f.face, 1 - Math.exp(-dt * 3));
      this.put(f);
    }
    requestAnimationFrame((t) => this.step(t));
  }
  put(f) {
    const flip = Math.abs(f.turn) < 0.1 ? 0.1 * Math.sign(f.turn || 1) : f.turn;
    f.el.style.transform = `translate3d(${(f.x - f.s / 2).toFixed(1)}px,${(f.y - f.s / 2).toFixed(1)}px,0) rotate(${f.tilt.toFixed(1)}deg) scaleX(${flip.toFixed(3)})`;
  }
}
const schools = Object.fromEntries($$('.school').map((el) => [el.dataset.school, new School(el)]));

/* Everyone else answers a tap too. */
function answer(el) { const id = el.dataset.id || idOf(el.dataset.riv); if (id) el.addEventListener('click', () => greet(el, el.dataset.id || idOf(el.dataset.riv))); }
$$('.who, .on-water, .mate, .strolls, .swims, .peeks').forEach(answer);
/* In the decor drawn for 1.1 somebody is at home: the octopus in the chest, the little fish in the castle. */
$$('.bed .lively, .grave .decor.lively').forEach((d) => d.addEventListener('click', () => pal(d).tap()));

/* ---------- 5 m: a little focus session to try ---------- */
{
  const box = $('.session'), w = words(box), knob = $('.knob', box), arc = $('.arc', box), time = $('.time', box), hint = $('.readout .hint', box), go = $('.go', box), mate = $('.mate', box);
  const steps = $$('.steps li'), faces = $$('.face', box), dial = $('.dial', box);
  let minutes = 25, who = 'turtle', running = false; const moved = new Set();
  const step = (n) => steps.forEach((s, i) => s.classList.toggle('now', i === n));
  const show = (m, s = 0) => { time.textContent = `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`; };
  function set(m, byKey) {
    m = clamp(Math.round(m / 5) * 5, 5, 120); if (m === minutes && !byKey) return; minutes = m;
    knob.style.setProperty('--min', m); arc.setAttribute('stroke-dasharray', `${m} 200`); show(m);
    knob.setAttribute('aria-valuenow', m); knob.setAttribute('aria-valuetext', `${m} ${w.minutes}`);
    if (navigator.vibrate && !byKey) navigator.vibrate(4);
  }
  const angle = (e) => { const r = dial.getBoundingClientRect(); let a = Math.atan2(e.clientX - r.left - r.width / 2, -(e.clientY - r.top - r.height / 2)) * 180 / Math.PI; return a < 0 ? a + 360 : a; };
  let last = 0;
  const drag = (e) => { const m = angle(e) / 3; if (Math.abs(m - last) > 60) return set(last > 60 ? 120 : 5); last = m; set(m); };
  knob.addEventListener('pointerdown', (e) => { if (running) return; knob.setPointerCapture(e.pointerId); last = minutes; step(1); knob.addEventListener('pointermove', drag); });
  for (const end of ['pointerup', 'pointercancel']) knob.addEventListener(end, () => knob.removeEventListener('pointermove', drag));
  $('.track', dial).addEventListener('click', (e) => { if (!running) { last = angle(e) / 3; set(last); step(1); } });
  knob.addEventListener('keydown', (e) => {
    const by = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5, PageUp: 15, PageDown: -15 }[e.key];
    if (by) { e.preventDefault(); set(minutes + by, true); } else if (e.key === 'Home') { e.preventDefault(); set(5, true); } else if (e.key === 'End') { e.preventDefault(); set(120, true); }
  });
  faces.forEach((f, i) => {
    f.tabIndex = i ? -1 : 0;
    f.addEventListener('click', () => {
      if (running) return; who = f.dataset.id; step(0);
      faces.forEach((x) => { x.setAttribute('aria-checked', x === f); x.tabIndex = x === f ? 0 : -1; });
      const p = pal(mate).become(w.friends[who].riv, still(w.friends[who].riv), who === 'hermitCrab' ? STATE.idle : STATE.swim); mate.dataset.id = who; p.update(); p.mood(STATE.joy, 1200);
    });
    f.addEventListener('keydown', (e) => { const by = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (by) { e.preventDefault(); const n = faces[(i + by + faces.length) % faces.length]; n.focus(); n.click(); } });
    f.addEventListener('pointerenter', () => fetchPal(w.friends[f.dataset.id].riv), { once: true });
  });
  function gain(n) { const g = document.createElement('b'); g.className = 'gain'; g.innerHTML = `<i class="pearl"></i>+${n}`; dial.append(g); g.addEventListener('animationend', () => g.remove()); if (calm) setTimeout(() => g.remove(), 2600); }
  /** The friend swims out of the dial and down into the lagoon. */
  function moveIn() {
    if (moved.has(who) || calm) return; moved.add(who);
    const lagoon = schools.lagoon, r = dial.getBoundingClientRect(), z = lagoon.el.getBoundingClientRect(), f = document.createElement('span');
    f.className = 'pal swim in'; f.dataset.riv = w.friends[who].riv; f.dataset.id = who; f.dataset.state = 1; f.dataset.speed = who === 'turtle' ? 34 : 24;
    f.innerHTML = still(w.friends[who].riv); f.style.setProperty('--s', `${innerWidth < 900 ? 96 : 136}px`);
    lagoon.el.append(f);
    lagoon.join(f, { x: clamp(r.left - z.left + r.width / 2, 80, z.width - 80), y: 40, to: { x: z.width * (0.24 + Math.random() * 0.4), y: z.height * 0.5 } });
    pal(f).update();
  }
  async function dip() {
    if (running) return; running = true; step(1); box.classList.add('running'); go.disabled = true; go.textContent = w.running; hint.textContent = w.lapse.replace('{n}', minutes);
    const total = minutes * 60, length = calm ? 1200 : 5600, begun = performance.now(); pal(mate).mood(STATE.swim);
    await new Promise((done) => {
      const tick = (now) => {
        const t = clamp((now - begun) / length, 0, 1), left = Math.round(total * (1 - t));
        show(Math.floor(left / 60), left % 60); arc.setAttribute('stroke-dasharray', `${(minutes * (1 - t)).toFixed(2)} 200`);
        if (Math.random() < 0.07) bubbles(dial, dial.clientWidth * (0.3 + Math.random() * 0.4), dial.clientHeight * 0.66, 1);
        if (t < 1) requestAnimationFrame(tick); else done();
      };
      requestAnimationFrame(tick);
    });
    step(2); pal(mate).mood(STATE.joy, 3200); time.textContent = w.done; time.classList.add('word'); hint.textContent = w.friends[who].joined; gain(minutes); bubbles(dial, dial.clientWidth / 2, dial.clientHeight / 2, 12, 160);
    await later(900); moveIn(); await later(2300);
    time.classList.remove('word'); running = false; box.classList.remove('running'); go.disabled = false; go.textContent = w.again; const m = minutes; minutes = 0; set(m); hint.textContent = w.hint;
  }
  go.addEventListener('click', dip);
}

/* ---------- 30 m: one bubble, seven places ---------- */
{
  const globe = $('#world'), inside = $('.globe-in', globe), about = $('.about'), orbs = $$('button.orb');
  function visit(orb) {
    if (orb.getAttribute('aria-selected') === 'true') return;
    orbs.forEach((o) => { o.setAttribute('aria-selected', o === orb); o.tabIndex = o === orb ? 0 : -1; });
    for (const f of $$('.pal', inside)) { pal(f).leave(); f.remove(); }
    const pic = $('picture', inside), next = $('picture', orb).cloneNode(true); const img = $('img', next); img.removeAttribute('loading'); pic.replaceWith(next);
    for (const [riv, x, y, s, state] of JSON.parse(orb.dataset.live)) {
      const f = document.createElement('span'); f.className = 'pal who'; f.dataset.riv = riv; f.dataset.state = state; f.style.cssText = `--x:${x}%;--y:${y}%;--s:${s}%`; f.innerHTML = still(riv);
      inside.append(f); answer(f); pal(f).update();
    }
    $('h3', about).textContent = $('.orb-name', orb).textContent; $('.into', about).textContent = orb.dataset.into; $('.unlock span', about).textContent = orb.dataset.note;
    globe.setAttribute('aria-labelledby', orb.id);
    globe.classList.remove('turning'); void globe.offsetWidth; globe.classList.add('turning');
    const z = globe.closest('.zone'), g = globe.getBoundingClientRect(), r = z.getBoundingClientRect(); bubbles(z, g.left - r.left + g.width / 2, g.top - r.top + g.height * 0.9, 14, g.width * 0.8);
    if (innerWidth < 900) orb.scrollIntoView({ inline: 'center', block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
  }
  orbs.forEach((o, i) => {
    o.tabIndex = o.getAttribute('aria-selected') === 'true' ? 0 : -1; o.addEventListener('click', () => visit(o));
    o.addEventListener('keydown', (e) => { const by = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (by) { e.preventDefault(); const n = orbs[(i + by + orbs.length) % orbs.length]; n.focus(); visit(n); } });
  });
}

/* ---------- 180 m: who is who ---------- */
{
  const card = $('.who-card'), big = $('.big', card), name = $('h3', card), line = $('.line', card), price = $('.price', card), faces = $$('.homes .face');
  let who = 'whale';
  const meet = (id) => {
    const f = FRIENDS[id]; who = id;
    faces.forEach((x) => x.setAttribute('aria-pressed', x.dataset.id === id));
    if (big.dataset.riv !== f.r) pal(big).become(f.r, still(f.r), STATE.swim).update();
    pal(big).mood(STATE.joy, 1500); name.textContent = f.n; line.textContent = lineOf(`card-${id}`, f.l); price.textContent = f.p;
  };
  faces.forEach((f) => { f.addEventListener('click', () => { meet(f.dataset.id); if (innerWidth < 900) { const r = card.getBoundingClientRect(); if (r.bottom < 180) card.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); } }); f.addEventListener('pointerenter', () => fetchPal(FRIENDS[f.dataset.id].r), { once: true }); });
  big.addEventListener('click', () => meet(who));
}

/* ---------- 420 m: small things to try ---------- */
{
  const zone = $('.twilight'), w = words(zone);
  /* Apps that sleep */
  const box = $('.sleepers'), screen = $('.homescreen', box), lull = $('.lull', box), hint = $('.hint', box), shield = $('.shield', box), back = $('.btn', shield);
  const raise = (on) => { shield.classList.toggle('up', on); back.tabIndex = on ? 0 : -1; };
  lull.addEventListener('click', () => { const asleep = screen.classList.toggle('asleep'); raise(false); lull.textContent = asleep ? w.wake : w.sleep; hint.textContent = asleep ? w.tap : w.free; });
  for (const app of $$('.app', box)) app.addEventListener('click', () => { if (screen.classList.contains('asleep')) raise(true); else { app.classList.remove('hop'); void app.offsetWidth; app.classList.add('hop'); } });
  back.addEventListener('click', () => raise(false));
  /* The Dynamic Island opens; its clock runs */
  const island = $('.island'); const open = () => island.setAttribute('aria-expanded', island.getAttribute('aria-expanded') !== 'true');
  island.addEventListener('click', open);
  if (!calm) new IntersectionObserver(([e], io) => { if (e.isIntersecting) { io.disconnect(); setTimeout(() => island.setAttribute('aria-expanded', true), 700); } }, { threshold: 1 }).observe(island);
  const clocks = $$('.time[data-left]'); let left = +clocks[0].dataset.left;
  setInterval(() => { left = left > 0 ? left - 1 : 1500; const t = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`; for (const c of clocks) c.textContent = t; const run = `${(100 - left / 15).toFixed(1)} 100`; $$('.run', zone).forEach((r) => r.setAttribute('stroke-dasharray', run)); }, 1000);
  /* Message in a bottle */
  const letter = $('.letter'), bottle = $('.bottle'); let at = 1;
  const next = () => {
    at = (at + 1) % w.letters.length; const [text, from] = w.letters[at];
    $('p', letter).textContent = text; $('footer', letter).textContent = from ? `${de ? '–' : '—'} ${from}` : ''; letter.style.clipPath = w.torn[at % w.torn.length];
    pal($('.pal', bottle)).tap(); letter.classList.remove('out'); void letter.offsetWidth; letter.classList.add('out');
    bubbles(bottle.parentElement, bottle.offsetLeft + bottle.offsetWidth * 0.9, bottle.offsetTop + bottle.offsetHeight * 0.4, 6);
  };
  bottle.addEventListener('click', next); $('.more').addEventListener('click', next);
  /* The day's goal as a tank */
  const card = $('.tank-card'), pour = $('.pour'), fish = $('.swims', card); let min = 50;
  const fill = () => {
    card.style.setProperty('--level', `${14 + 0.86 * min}%`); $('.n', card).textContent = min; $('.left', card).textContent = min >= 100 ? w.goal : w.left.replace('{n}', 100 - min);
    $('.today', card).style.setProperty('--v', min * 0.84 + 8); pour.textContent = min >= 100 ? w.new : w.add;
  };
  pour.addEventListener('click', () => { min = min >= 100 ? 0 : min + 25; fill(); if (min >= 100) pal(fish).mood(STATE.joy, 2600); bubbles($('.tank', card), $('.tank', card).clientWidth * 0.5, 150, min ? 9 : 0, 260); });
  fill();
  /* Decor to drag; the hermit crab comes and looks */
  const sand = $('.pieces'), visitor = $('.visitor', sand), crab = { x: 60, to: 60 }; let z = 200, walking = false;
  const walk = (t0) => { let last = t0; const step = (now) => { const dt = Math.min(0.05, (now - last) / 1000); last = now; const d = crab.to - crab.x; if (Math.abs(d) < 3) { walking = false; pal(visitor).mood(STATE.joy, 1500); pal(visitor).state = STATE.idle; return; } crab.x += Math.sign(d) * Math.min(Math.abs(d), 74 * dt); visitor.style.setProperty('--at', `${crab.x}px`); visitor.style.setProperty('--look', Math.sign(d)); requestAnimationFrame(step); }; requestAnimationFrame(step); };
  const call = (piece) => { if (calm) return; const s = visitor.offsetWidth, x = piece.offsetLeft - piece.offsetWidth / 2; crab.to = clamp(crab.x < x ? x - s * 0.8 : x + piece.offsetWidth * 0.86, 0, sand.clientWidth - s); if (!walking && Math.abs(crab.to - crab.x) > 3) { walking = true; pal(visitor).mood(STATE.walk); walk(performance.now()); } };
  for (const p of $$('.piece', sand)) {
    let from = null, dragged = false;
    const depth = () => p.style.setProperty('--z', Math.round(parseFloat(getComputedStyle(p).bottom)));
    depth();
    p.addEventListener('pointerdown', (e) => { p.setPointerCapture(e.pointerId); from = { x: e.clientX, y: e.clientY, left: p.offsetLeft, bottom: sand.clientHeight - p.offsetTop - p.offsetHeight }; dragged = false; });
    p.addEventListener('pointermove', (e) => {
      if (!from) return; const dx = e.clientX - from.x, dy = e.clientY - from.y; if (!dragged && Math.hypot(dx, dy) < 6) return; dragged = true; p.classList.add('held');
      p.style.setProperty('--x', `${clamp(from.left + dx, p.offsetWidth * 0.3, sand.clientWidth - p.offsetWidth * 0.3)}px`); p.style.setProperty('--b', `${clamp(from.bottom - dy, 4, 128)}px`); depth();
    });
    for (const end of ['pointerup', 'pointercancel']) p.addEventListener(end, () => { from = null; p.classList.remove('held'); if (dragged) call(p); });
    const turn = () => { p.style.setProperty('--turn', p.style.getPropertyValue('--turn') === '-1' ? 1 : -1); call(p); };
    p.addEventListener('click', () => { if (!dragged) turn(); dragged = false; });
    p.addEventListener('keydown', (e) => { const by = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, 12], ArrowDown: [0, -12] }[e.key]; if (!by) return; e.preventDefault(); p.style.setProperty('--x', `${clamp(p.offsetLeft + by[0], 20, sand.clientWidth - 20)}px`); p.style.setProperty('--b', `${clamp(sand.clientHeight - p.offsetTop - p.offsetHeight + by[1], 4, 128)}px`); depth(); call(p); });
  }
}

/* ---------- 2,900 m: a light in the dark ---------- */
{
  const dark = $('.dark'), angler = $('.angler', dark); let x = 0, y = 0, tx = 0, ty = 0, on = false, led = 0, running = false;
  const home = () => (innerWidth < 600 ? [dark.clientWidth * 0.5 + 92, 58] : [dark.clientWidth * 0.76, 66]);
  const put = () => { dark.style.setProperty('--px', `${x.toFixed(1)}px`); dark.style.setProperty('--py', `${y.toFixed(1)}px`); dark.style.setProperty('--lx', `${x.toFixed(1)}px`); dark.style.setProperty('--ly', `${y.toFixed(1)}px`); };
  [x, y] = [tx, ty] = home(); put();
  const lead = (e) => { const r = dark.getBoundingClientRect(); tx = e.clientX - r.left; ty = e.clientY - r.top; led = performance.now(); run(); };
  let last = 0;
  const step = (now) => {
    if (!on) { running = false; return; } const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (now - led > 3500) { const [hx, hy] = home(); tx = hx + Math.sin(now / 2600) * Math.min(110, innerWidth * 0.12); ty = hy + Math.sin(now / 1900) * 26; }
    const k = 1 - Math.exp(-dt * 3.2), dx = tx - x; x += dx * k; y += (ty - y) * k; put();
    if (Math.abs(dx) > 46) dark.classList.toggle('back', dx < 0);
    requestAnimationFrame(step);
  };
  const run = () => { if (!running && on && !calm) { running = true; last = performance.now(); requestAnimationFrame(step); } };
  new IntersectionObserver(([e]) => { on = e.isIntersecting; run(); }).observe(dark);
  dark.addEventListener('pointermove', lead, { passive: true }); dark.addEventListener('pointerdown', lead, { passive: true });
  addEventListener('resize', () => { if (calm) { [x, y] = home(); put(); } });
}

/* ---------- Tap the water ---------- */
for (const z of zones) z.addEventListener('pointerdown', (e) => { if (e.target.closest('a,button,.pal,.phone,.tablet,.knob,.letter,.tank-card,summary')) return; const r = z.getBoundingClientRect(); if (z === zones[0] && e.clientY - r.top < r.height - parseFloat(getComputedStyle(z).getPropertyValue('--below'))) return; bubbles(z, e.clientX - r.left, e.clientY - r.top); });

start();

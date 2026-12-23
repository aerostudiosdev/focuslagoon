/* FocusLagoon website, text pages: the friend at the top comes to life and answers a tap, and the water makes bubbles.
   The pages work without it; nothing is stored and nothing is fetched from anywhere but this site. */
const version = new URL(import.meta.url).search;
const [{ start, nightfall }, { bubbles, greet, nextLine }] = await Promise.all([import(`./live.js${version}`), import(`./talk.js${version}`)]);

const water = document.querySelector('.water');
for (const friend of document.querySelectorAll('.buddy')) {
  const lines = JSON.parse(friend.dataset.lines);
  const answer = () => greet(friend, nextLine(friend.dataset.riv, lines), water);
  friend.setAttribute('role', 'button'); friend.tabIndex = 0; friend.setAttribute('aria-label', friend.dataset.name);
  friend.addEventListener('click', answer);
  friend.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); answer(); } });
}
water?.addEventListener('pointerdown', (e) => {
  if (e.target.closest('a, button, .pal')) return;
  const r = water.getBoundingClientRect(); bubbles(water, e.clientX - r.left, e.clientY - r.top);
});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => nightfall(e.matches));
start();

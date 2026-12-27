/* SNDT website: light/dark switch (shared with the editor through localStorage sndt:theme), the phone menu,
   cards rising into view, opening animation for changelog versions, and contents rails that follow the scroll. */
(() => {
'use strict';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], root = document.documentElement;
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
// light or dark only, light by default (an old 'auto' reads as light)
const pref = () => { try { return localStorage.getItem('sndt:theme') === 'dark' ? 'dark' : 'light' } catch (e) { return 'light' } };
function paint() {
  const p = pref(), dark = p === 'dark';
  root.dataset.theme = p; root.toggleAttribute('data-dark', dark);
  const b = $('#themeBtn'); if (b) b.setAttribute('aria-pressed', String(dark));
}
paint();
addEventListener('storage', e => { if (e.key === 'sndt:theme') paint() });
// the new theme spreads out as a circle from the button (View Transitions); other browsers get a short cross-fade
function themeSwap(fn, el) {
  const r = el.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
  if (reduce.matches) { fn(); return }
  if (document.startViewTransition) {
    const rad = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    try {
      const t = document.startViewTransition(fn);
      t.ready.then(() => root.animate({ clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${rad}px at ${x}px ${y}px)`] },
        { duration: 620, easing: 'cubic-bezier(.65,0,.35,1)', pseudoElement: '::view-transition-new(root)' })).catch(() => {});
      return;
    } catch (e) {}
  }
  root.classList.add('theme-fade'); fn(); setTimeout(() => root.classList.remove('theme-fade'), 420);
}
$('#themeBtn')?.addEventListener('click', e => {
  const next = root.hasAttribute('data-dark') ? 'light' : 'dark';
  themeSwap(() => { try { localStorage.setItem('sndt:theme', next) } catch (e) {} paint() }, e.currentTarget);
});

// phone menu
const mb = $('#menuBtn'), mn = $('#mnav');
if (mb && mn) {
  const set = o => { mn.classList.toggle('open', o); mb.setAttribute('aria-expanded', String(o)) };
  mb.addEventListener('click', e => { e.stopPropagation(); set(!mn.classList.contains('open')) });
  document.addEventListener('click', e => { if (!e.target.closest('#mnav')) set(false) });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') set(false) });
}

// cards further down the page rise in when they scroll into view
const rise = $$('.rise');
if (rise.length) {
  if (reduce.matches || !('IntersectionObserver' in window)) rise.forEach(el => el.classList.add('seen'));
  else {
    const io = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { e.target.classList.add('seen'); io.unobserve(e.target) } }, { rootMargin: '0px 0px -8% 0px' });
    rise.forEach(el => io.observe(el));
  }
}

// details.fold: glide open and shut instead of jumping
for (const d of $$('details.fold')) {
  const s = d.querySelector('summary'), body = d.querySelector('.fold-b');
  if (!s || !body) continue;
  s.addEventListener('click', e => {
    if (reduce.matches || !body.animate) return;
    e.preventDefault();
    if (d._a) d._a.cancel();
    if (!d.open) {
      d.open = true;
      const h = body.offsetHeight;
      d._a = body.animate([{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.2,.8,.2,1)' });
    } else {
      const h = body.offsetHeight;
      d._a = body.animate([{ height: h + 'px', opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 300, easing: 'cubic-bezier(.2,.8,.2,1)' });
      d._a.onfinish = () => { d.open = false };
    }
    d._a.addEventListener('finish', () => { d._a = null });
  });
}

// contents rails: the section nearest the top of the screen is marked
const spies = [];
for (const rail of $$('[data-spy]')) {
  const links = [...rail.querySelectorAll('a[href^="#"]')];
  const pairs = links.map(a => [a, document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)))]).filter(p => p[1]);
  if (pairs.length) spies.push(pairs);
}
let spyQ = 0;
function spy() {
  spyQ = 0;
  for (const pairs of spies) {
    let cur = pairs[0];
    for (const p of pairs) if (p[1].getBoundingClientRect().top <= Math.max(130, innerHeight * .3)) cur = p;
    const H = document.documentElement.scrollHeight;
    if (H > innerHeight + 40 && innerHeight + scrollY >= H - 4) {
      // at the very bottom, the last section on screen wins
      for (const p of pairs) if (p[1].getBoundingClientRect().top < innerHeight * .6) cur = p;
    }
    for (const p of pairs) p[0].classList.toggle('on', p === cur);
  }
}
if (spies.length) { addEventListener('scroll', () => { if (!spyQ) spyQ = requestAnimationFrame(spy) }, { passive: true }); addEventListener('resize', spy); spy(); }
// background: the dot grid plus a few transit lines in the side margins, drifting at 45% of the scroll (parallax)
(function bg() {
  const K = reduce.matches ? 1 : .45, COLS = ['#e61919', '#1d5fd0', '#12945a', '#f2a900', '#8932b8'];
  const layer = document.createElement('div'); layer.className = 'bgx'; layer.setAttribute('aria-hidden', 'true');
  document.body.prepend(layer); root.classList.add('bgx-on');
  // the dot grid is its own layer moved with a transform (modulo one 24 px cell), so scrolling never repaints it
  const dots = document.createElement('i'); dots.className = 'bgd'; layer.appendChild(dots);
  const NS = 'http://www.w3.org/2000/svg';
  let svgs = [], lastKey = '', drawnH = 0;
  // a small seeded random, so the lines are the same on every visit
  const rnd = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  // the corners of a line drawn as short arcs (quadratic curves), like the editor's rounded bends
  function soft(pts, R = 34) {
    let out = `M${pts[0][0]} ${pts[0][1]}`;
    for (let i = 1; i < pts.length - 1; i++) {
      const [ax, ay] = pts[i - 1], [bx, by] = pts[i], [cx, cy] = pts[i + 1];
      const l1 = Math.hypot(bx - ax, by - ay), l2 = Math.hypot(cx - bx, cy - by), q = Math.min(R, l1 / 2, l2 / 2);
      out += `L${bx - (bx - ax) / l1 * q} ${by - (by - ay) / l1 * q}Q${bx} ${by} ${bx + (cx - bx) / l2 * q} ${by + (cy - by) / l2 * q}`;
    }
    const z = pts[pts.length - 1]; return out + `L${z[0]} ${z[1]}`;
  }
  function line(r, x0, xmin, xmax, H) {
    // runs downwards in straight stretches, jogging sideways at 45° now and then; stops on the straight parts
    let x = x0, y = -40; const d = [`M${x} ${y}`], st = [];
    while (y < H + 40) {
      const run = 180 + r() * 340; y += run; d.push(`L${x} ${y}`);
      if (r() < .8) st.push([x, y - run * (.3 + r() * .4)]);
      let nx = x + (r() < .5 ? -1 : 1) * (40 + Math.round(r() * 3) * 20);
      nx = Math.max(xmin, Math.min(xmax, nx));
      if (nx !== x) { y += Math.abs(nx - x); x = nx; d.push(`L${x} ${y}`); }
    }
    return { d: soft(d.map(c => c.slice(1).split(' ').map(Number))), st };
  }
  function build() {
    const main = document.querySelector('.hb') || document.querySelector('main') || document.body, cr = main.getBoundingClientRect();
    const W = innerWidth, left = Math.max(0, cr.left), right = Math.max(0, W - cr.right);
    // drawn well past the end (two screens, in 1000 px steps), so a page that grows (a changelog version opening)
    // already has its lines; it is only redrawn when it outgrows them, and never shortened
    const need = Math.ceil((document.documentElement.scrollHeight - innerHeight) * K + innerHeight + 80);
    const side = [W, Math.round(left), Math.round(right)].join();
    if (side === lastKey && need <= drawnH) return;
    const H = Math.max(side === lastKey ? drawnH : 0, Math.ceil((need + 2 * innerHeight) / 1000) * 1000);
    lastKey = side; drawnH = H;
    svgs.forEach(x => x.remove()); svgs = [];
    if (left < 150 && right < 150) return;
    // each line has its own seed: a taller page (a version opened in the changelog) only adds track at the bottom,
    // the part already on screen keeps its shape (with one shared sequence every later line used to change)
    let ci = 0, html = '', stops = '';
    for (const [a, b] of [[24, left - 60], [W - right + 60, W - 24]]) {
      if (b - a < 90) { ci += 2; continue; }
      const n = b - a > 260 ? 3 : 2; html = ''; stops = '';
      for (let k = 0; k < n; k++) {
        const x0 = Math.round(a + (b - a) * (k + .5) / n);
        const L = line(rnd(20261227 + ci * 7919), x0, a, b, H);
        html += `<path class="ln" d="${L.d}" stroke="${COLS[ci++ % COLS.length]}"/>`;
        stops += L.st.map(([x, y]) => `<circle class="st" cx="${x}" cy="${y}" r="7"/>`).join('');
      }
      // one narrow picture per margin (a full-width one was W × H pixels of layer, mostly empty)
      const ox = a - 20, w = b - a + 40, svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('width', w); svg.setAttribute('height', H); svg.style.left = ox + 'px';
      svg.innerHTML = `<g transform="translate(${-ox} 0)">${html + stops}</g>`;
      layer.appendChild(svg); svgs.push(svg);
    }
    move();
  }
  function move() {
    const y = -scrollY * K;
    dots.style.transform = `translate3d(0,${(y % 24).toFixed(2)}px,0)`;
    for (const svg of svgs) svg.style.transform = `translate3d(0,${y}px,0)`;
  }
  let q = 0;
  addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(() => { q = 0; move() }) }, { passive: true });
  // width changes wait for the resize to settle; height changes are checked on the next frame (cheap unless more is needed)
  let rq = 0, fq = 0; const rebuild = () => { clearTimeout(rq); rq = setTimeout(build, 120) };
  const grow = () => { if (!fq) fq = requestAnimationFrame(() => { fq = 0; build() }) };
  addEventListener('resize', rebuild);
  if ('ResizeObserver' in window) new ResizeObserver(grow).observe(document.body);
  build();
})();
})();

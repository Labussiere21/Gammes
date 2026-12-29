/* neck.js — manche réaliste partagé par les outils (notes du manche, oreille).
 * SBNeck.draw(boîte, {tuning, frets, name(pc), cell(s,f), label(s,f)}) -> {dot, clear, row, cells}
 * tuning : notes MIDI des cordes à vide, de la plus grave à la plus aiguë. */
(function (g) {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const el = (n, a, t) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
  let uid = 0;
  function draw(box, o) {
    const n = o.tuning.length, N = o.frets, id = 'nk' + (++uid);
    const avail = box.clientWidth || 800, small = avail < 620;
    const RH = small ? 46 : (n > 5 ? 46 : 56), PAD = 8, OPEN = small ? 44 : 64;
    const W = Math.max(avail, OPEN + N * (N > 9 ? 56 : 50)), H = n * RH + 2 * PAD, NUM = 30;
    const end = 1 - Math.pow(2, -N / 12), LEN = W - OPEN - 6;
    // écarts réels des frettes, un peu adoucis pour que les cases aiguës restent touchables
    const real = f => (1 - Math.pow(2, -f / 12)) / end, x = f => OPEN + LEN * (0.75 * real(f) + 0.25 * f / N);
    const mid = f => f === 0 ? OPEN / 2 : (x(f - 1) + x(f)) / 2, y = s => PAD + (n - 1 - s) * RH + RH / 2;
    const svg = el('svg', { viewBox: `0 0 ${W} ${H + NUM}`, width: W, height: H + NUM, class: 'neck' });
    const defs = el('defs', {}), flt = el('filter', { id: id, x: 0, y: 0, width: '100%', height: '100%' });
    flt.appendChild(el('feTurbulence', { type: 'fractalNoise', baseFrequency: '0.0035 0.22', numOctaves: 4, seed: 11 }));
    flt.appendChild(el('feColorMatrix', { type: 'matrix', values: '0 0 0 0 0.10  0 0 0 0 0.045  0 0 0 0 0.03  1.9 0 0 0 -0.62' }));
    defs.appendChild(flt); svg.appendChild(defs);
    svg.appendChild(el('rect', { x: OPEN, y: 0, width: W - OPEN, height: H, class: 'nk-wood' }));
    svg.appendChild(el('rect', { x: OPEN, y: 0, width: W - OPEN, height: H, filter: `url(#${id})` }));
    [0, H - 3].forEach(yy => svg.appendChild(el('rect', { x: OPEN, y: yy, width: W - OPEN, height: 3, class: 'nk-bind' })));
    [3, 5, 7, 9].filter(f => f <= N).forEach(f => svg.appendChild(el('circle', { cx: mid(f), cy: H / 2, r: small ? 7 : 9, class: 'nk-inlay' })));
    if (N >= 12) [-1, 1].forEach(d => svg.appendChild(el('circle', { cx: mid(12), cy: H / 2 + d * RH, r: small ? 7 : 9, class: 'nk-inlay' })));
    for (let f = 0; f <= N; f++) {
      svg.appendChild(el('rect', { x: x(f) - (f ? 2 : 4), y: 0, width: f ? 4 : 8, height: H, class: f ? 'nk-fret' : 'nk-nut' }));
      if (f) svg.appendChild(el('rect', { x: x(f) - 1, y: 0, width: 1.4, height: H, class: 'nk-shine' }));
      svg.appendChild(el('text', { x: mid(f), y: H + 21, class: 'nk-num' }, f));
    }
    const bass = o.tuning[0] < 38;
    for (let s = 0; s < n; s++) {
      const w = bass ? 2.5 + (n - 1 - s) * 1.25 : 1.4 + (n - 1 - s) * 0.55;
      svg.appendChild(el('rect', { x: 0, y: y(s) + w / 2 + 2, width: W, height: 3, class: 'nk-shadow' }));
      svg.appendChild(el('rect', { x: 0, y: y(s) - w / 2, width: W, height: w, class: 'nk-str', 'data-row': s }));
    }
    const heat = el('g', {}), layer = el('g', {}); svg.appendChild(heat); svg.appendChild(layer);
    if (o.names !== false) for (let s = 0; s < n; s++) {
      svg.insertBefore(el('circle', { cx: mid(0), cy: y(s), r: 13, class: 'nk-sb' }), heat);
      svg.insertBefore(el('text', { x: mid(0), y: y(s) + 5, class: 'nk-sn' }, o.name(o.tuning[s] % 12)), heat);
    }
    if (o.cell) for (let s = n - 1; s >= 0; s--) for (let f = 0; f <= N; f++) {
      const x0 = f ? x(f - 1) : 0, c = el('rect', { x: x0, y: y(s) - RH / 2, width: x(f) - x0, height: RH, class: 'nk-cell', tabindex: -1 });
      c.addEventListener('click', () => o.cell(s, f)); svg.appendChild(c);
    }
    svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', o.aria || '');
    box.innerHTML = ''; box.appendChild(svg);
    const R = small ? 16 : 19;
    return {
      dot(s, f, cls, txt) {
        const q = el('g', { class: 'nk-dot ' + (cls || '') });
        q.appendChild(el('circle', { cx: mid(f), cy: y(s), r: R }));
        if (txt) q.appendChild(el('text', { x: mid(f), y: y(s) + 5, 'font-size': txt.length > 3 ? 12 : 15 }, txt));
        layer.appendChild(q);
        const vis = mid(f) - box.scrollLeft; if (W > avail && (vis < 20 || vis > avail - 20)) box.scrollLeft = mid(f) - avail / 2;
      },
      clear() { layer.innerHTML = ''; svg.querySelectorAll('.nk-str').forEach(e => e.classList.remove('hot')); },
      row(s) { const e = svg.querySelector(`.nk-str[data-row="${s}"]`); if (e) e.classList.add('hot'); },
    };
  }
  g.SBNeck = { draw };
})(window);

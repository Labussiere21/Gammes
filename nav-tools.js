/* ================================================================
 * nav-tools.js — comportement du menu « Outils » (tactile, mobile) et
 * traduction FR/EN de ses libellés. Fonctionne par délégation d'événements,
 * donc aussi avec une navigation construite dynamiquement (sb-tools.js).
 * ================================================================ */
(function () {
  'use strict';
  var PAIRS = [['Outils', 'Tools'], ['Métronome', 'Metronome'], ['Accordeur', 'Tuner'], ['Grilles', 'Chord charts'], ['Notes du manche', 'Fretboard trainer'], ['Oreille', 'Ear training']];
  var URLS = [['metronome.html', '/en/metronome/'], ['accordeur.html', '/en/tuner/'], ['grilles.html', '/en/chord-charts/'], ['notes-manche.html', '/en/fretboard-trainer/'], ['oreille.html', '/en/ear-training/'], ['/fr/guides/', '/en/guides/']];
  function lang() { try { return localStorage.getItem('sblang') || 'fr'; } catch (e) { return 'fr'; } }
  function translate() {
    var en = lang() === 'en';
    document.querySelectorAll('.sb-fr-only').forEach(function (el) { el.style.display = en ? 'none' : ''; });
    document.querySelectorAll('.sb-en-only').forEach(function (el) { el.style.display = en ? '' : 'none'; });
    // Pages qui ont une URL par langue
    [['index.html', '/en/', 'Manche', 'Fretboard'], ['analyse.html', '/en/decoder/', 'Décodeur', 'Decoder']].forEach(function (p) {
      document.querySelectorAll('.site-nav > a, .inst-bar .bass-btn').forEach(function (a) {
        var h = a.getAttribute('href');
        if (h !== p[0] && h !== p[1]) return;
        a.setAttribute('href', en ? p[1] : p[0]);
        if (a.classList.contains('nav-link')) a.textContent = en ? p[3] : p[2];
      });
    });
    document.querySelectorAll('.nav-drop a').forEach(function (a) {
      PAIRS.forEach(function (p) { if (a.textContent === p[en ? 0 : 1]) a.textContent = p[en ? 1 : 0]; });
      var h = a.getAttribute('href') || '', q = '', i = h.indexOf('?');
      if (i >= 0) { q = h.slice(i); h = h.slice(0, i); }
      URLS.forEach(function (u) { if (h === u[0] || h === u[1] || h === '/' + u[0]) a.setAttribute('href', (en ? u[1] : u[0]) + q); });
    });
  }
  function place(d) {
    var m = d.querySelector('.nav-menu'), t = d.querySelector('.nav-link');
    if (!m || !t) return;
    if (window.innerWidth > 760) { m.style.top = m.style.left = ''; return; }
    var r = t.getBoundingClientRect();
    m.style.top = (r.bottom + 6) + 'px';
    m.style.left = Math.max(8, Math.min(window.innerWidth - m.offsetWidth - 8, r.right - m.offsetWidth)) + 'px';
  }
  function closeAll(except) {
    document.querySelectorAll('.nav-drop.open').forEach(function (d) { if (d !== except) d.classList.remove('open'); });
  }
  document.addEventListener('click', function (e) {
    var top = e.target.closest ? e.target.closest('.nav-drop > .nav-link') : null;
    var drop = top ? top.parentNode : null;
    closeAll(drop);
    if (top) {
      var touch = window.matchMedia('(hover:none)').matches || window.innerWidth <= 760;
      if (touch && !drop.classList.contains('open')) {
        e.preventDefault(); drop.classList.add('open');
        requestAnimationFrame(function () { place(drop); });
      }
    }
    if (e.target.closest && e.target.closest('#lang-seg')) {
      setTimeout(translate, 0);
      // Accueil et Décodeur : une URL par langue, le bouton FR/EN change de page
      var b = e.target.closest('button[data-lang]'), d = document.documentElement.dataset;
      if (b && d.home && b.dataset.lang !== d.home) location.href = (d.alt || (d.home === 'fr' ? '/en/' : '/')) + location.search;
    }
  });
  window.addEventListener('resize', function () { document.querySelectorAll('.nav-drop.open').forEach(place); });
  window.addEventListener('scroll', function () { if (window.innerWidth <= 760) closeAll(); }, { passive: true });
  document.addEventListener('DOMContentLoaded', translate);
  window.SBNavTranslate = translate;
})();

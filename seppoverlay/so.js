/* SeppOverlay: Menü am Handy, Bilder groß ansehen, Filter und Suche */
(function () {
  document.documentElement.classList.add('js');
  var m = document.querySelector('.menu'), n = document.getElementById('nav');
  if (m) m.addEventListener('click', function () { var a = n.classList.toggle('auf'); m.setAttribute('aria-expanded', a); });
  var d;
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-gross]'); if (!a || !window.HTMLDialogElement || e.ctrlKey || e.metaKey) return; e.preventDefault();
    if (!d) { d = document.createElement('dialog'); d.innerHTML = '<img alt=""><button type="button">Schließen</button>'; document.body.appendChild(d); d.addEventListener('click', function () { d.close(); }); }
    var i = d.querySelector('img'); i.src = a.href; i.alt = a.querySelector('img').alt; d.showModal();
  });
  document.querySelectorAll('.filter').forEach(function (f) {
    var L = document.querySelectorAll('#' + f.dataset.fuer + ' [data-g]');
    f.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; f.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); L.forEach(function (x) { x.hidden = !!b.dataset.z && x.dataset.g !== b.dataset.z; }); });
  });
  var s = document.querySelector('.suche');
  if (s) s.addEventListener('input', function () { var q = s.value.trim().toLowerCase(), t = 0; document.querySelectorAll('details').forEach(function (x) { var g = x.closest('.fgruppe'), h = g ? g.querySelector('h2').textContent : ''; var ok = !q || (h + ' ' + x.textContent).toLowerCase().indexOf(q) >= 0; x.hidden = !ok; if (ok) t++; }); document.querySelectorAll('.fgruppe').forEach(function (g) { g.hidden = !g.querySelector('details:not([hidden])'); }); document.getElementById('nix').hidden = t > 0; });
})();
/* Bewegung (Stile dazu am Ende von so.css) */
(function () {
  var kopf = document.querySelector('.kopf'), nav = document.getElementById('nav'), D = document;
  if (kopf) {
    var y = kopf.offsetTop, schmal = function () { kopf.classList.toggle('schmal', scrollY > y + 30); };
    addEventListener('scroll', schmal, { passive: true }); schmal();
    if (nav && window.MutationObserver) new MutationObserver(function () { kopf.classList.toggle('offen', nav.classList.contains('auf')); }).observe(nav, { attributes: true, attributeFilter: ['class'] });
  }
  if (!window.matchMedia || matchMedia('(prefers-reduced-motion:reduce)').matches) return;

  // Abschnitte gleiten herein. Was beim Laden schon zu sehen ist, bleibt einfach stehen.
  if (window.IntersectionObserver) {
    var io = new IntersectionObserver(function (L) {
      var n = 0;
      L.forEach(function (x) {
        if (!x.isIntersecting && x.boundingClientRect.top > 0) return;
        var t = x.target; io.unobserve(t); t.style.setProperty('--w', Math.min(n++, 5) * 0.07 + 's'); t.classList.add('da');
        setTimeout(function () { t.classList.remove('gleit', 'da'); t.style.removeProperty('--w'); }, 1300);
      });
    }, { rootMargin: '0px 0px -7% 0px' });
    D.querySelectorAll('.reihe>.text,.reihe>.bild,.karte,.zahlen>div,.ruf>*,.wand>*,.fgruppe').forEach(function (e) {
      if (e.getBoundingClientRect().top > innerHeight) { e.classList.add('gleit'); io.observe(e); }
    });
    // Mit der Tabulator-Taste angesprungen: sofort zeigen
    D.addEventListener('focusin', function (e) { var g = e.target.closest('.gleit'); if (g) { io.unobserve(g); g.classList.remove('gleit', 'da'); } });
  }
  if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return; // ab hier nur mit Maus

  var knoepfe = [].slice.call(D.querySelectorAll('.knoepfe .btn[href]')).filter(function (b) { return !b.classList.contains('zwei'); });
  var karten = D.querySelectorAll('.karten'), ev = null, karte = null;
  function los(k) { if (k) { k.classList.add('kippt-zu'); k.style.setProperty('--rx', '0deg'); k.style.setProperty('--ry', '0deg'); } }
  function weg() { los(karte); karte = null; karten.forEach(function (g) { g.classList.remove('licht'); }); knoepfe.forEach(function (b) { b.classList.remove('zieht'); b.style.transform = ''; b._x = b._y = 0; }); }
  function bild() {
    var e = ev, g, k; ev = null; if (!e) return;
    // Download-Knopf: ab 70 px Abstand zieht er sich bis zu 9 px zur Maus
    knoepfe.forEach(function (b) {
      var r = b.getBoundingClientRect(), l = r.left - (b._x || 0), t = r.top - (b._y || 0), dx = e.clientX - l - r.width / 2, dy = e.clientY - t - r.height / 2;
      if (Math.abs(dx) < r.width / 2 + 70 && Math.abs(dy) < r.height / 2 + 70) { b._x = Math.max(-9, Math.min(9, dx * 0.12)); b._y = Math.max(-7, Math.min(7, dy * 0.18)); b.classList.add('zieht'); b.style.transform = 'translate(' + b._x + 'px,' + b._y + 'px)'; }
      else if (b.style.transform) { b._x = b._y = 0; b.classList.remove('zieht'); b.style.transform = ''; }
    });
    // Lichtkegel über alle Karten, die Karte unter der Maus kippt
    g = e.target.closest && e.target.closest('.karten'); karten.forEach(function (x) { x.classList.toggle('licht', x === g); });
    k = g && e.target.closest('.karte'); if (k !== karte) { los(karte); karte = k; if (k) { k.classList.add('kippt'); k.classList.remove('kippt-zu'); } }
    if (!g) return;
    var R = [].map.call(g.children, function (c) { return c.getBoundingClientRect(); });
    [].forEach.call(g.children, function (c, i) {
      var r = R[i]; if (r.bottom < -300 || r.top > innerHeight + 300) return;
      c.style.setProperty('--x', e.clientX - r.left + 'px'); c.style.setProperty('--y', e.clientY - r.top + 'px');
      if (c === k) { c.style.setProperty('--ry', ((e.clientX - r.left) / r.width - 0.5) * 9 + 'deg'); c.style.setProperty('--rx', (0.5 - (e.clientY - r.top) / r.height) * 9 + 'deg'); }
    });
  }
  D.addEventListener('pointermove', function (e) { if (e.pointerType === 'touch') return; if (!ev) requestAnimationFrame(bild); ev = e; }, { passive: true });
  D.documentElement.addEventListener('pointerleave', weg); addEventListener('blur', weg);
})();

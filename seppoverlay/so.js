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

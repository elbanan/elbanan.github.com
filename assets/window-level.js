// Window/level on the portrait, the way a PACS viewer does it:
// drag sideways for width, up and down for level, double-click to reset.
(function () {
  var figure = document.getElementById('portrait');
  if (!figure) return;
  var img = figure.querySelector('img');
  var readout = figure.querySelector('figcaption');
  var hint = 'Drag to window and level';
  var width = 1, level = 0.5, start = null;

  function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

  function apply(w, l) {
    width = clamp(w, 0.08, 1.8);
    level = clamp(l, 0.1, 0.9);
    var untouched = width === 1 && level === 0.5;
    // out = (in - level) / width + 0.5, expressed as CSS brightness then contrast
    img.style.filter = untouched ? '' :
      'brightness(' + 1 / (2 * level) + ') contrast(' + (2 * level) / width + ')';
    readout.textContent = untouched ? hint :
      'W ' + Math.round(width * 255) + '  L ' + Math.round(level * 255);
  }

  img.addEventListener('pointerdown', function (e) {
    if (e.button !== 0) return;
    start = { x: e.clientX, y: e.clientY, w: width, l: level };
    img.setPointerCapture(e.pointerId);
  });
  img.addEventListener('pointermove', function (e) {
    if (!start) return;
    apply(start.w + (e.clientX - start.x) / 220, start.l + (e.clientY - start.y) / 320);
  });
  ['pointerup', 'pointercancel'].forEach(function (type) {
    img.addEventListener(type, function () { start = null; });
  });
  img.addEventListener('dblclick', function () { apply(1, 0.5); });

  figure.tabIndex = 0;
  figure.setAttribute('role', 'group');
  figure.setAttribute('aria-label', 'Portrait. Arrow keys change window width and level, Escape resets.');
  figure.addEventListener('keydown', function (e) {
    var step = { ArrowLeft: [-0.08, 0], ArrowRight: [0.08, 0], ArrowUp: [0, -0.04], ArrowDown: [0, 0.04] }[e.key];
    if (step) { e.preventDefault(); apply(width + step[0], level + step[1]); }
    if (e.key === 'Escape') apply(1, 0.5);
  });

  readout.hidden = false;
  figure.classList.add('is-live');
  apply(1, 0.5);
})();

// Post pages: share, copy code, enlarge screenshots, and mark the current section.
(function () {
  var canCopy = navigator.clipboard && navigator.clipboard.writeText;
  var touch = window.matchMedia('(pointer: coarse)').matches;
  var canShare = touch && typeof navigator.share === 'function';

  function copy(button, text, done) {
    var label = button.textContent;
    navigator.clipboard.writeText(text).then(function () { button.textContent = done; },
      function () { button.textContent = 'Copy failed'; })
      .then(function () { setTimeout(function () { button.textContent = label; }, 2000); });
  }

  var share = document.querySelector('[data-share]');
  if (share && (canShare || canCopy)) {
    share.hidden = false;
    share.addEventListener('click', function () {
      var url = location.origin + location.pathname;
      if (canShare) navigator.share({ title: document.querySelector('h1').textContent, url: url }).catch(function () {});
      else copy(share, url, 'Link copied');
    });
  }

  if (canCopy) document.querySelectorAll('.prose .codehilite').forEach(function (block) {
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy';
    button.textContent = 'Copy';
    button.addEventListener('click', function () { copy(button, block.querySelector('pre').textContent, 'Copied'); });
    block.appendChild(button);
  });

  var viewer = document.createElement('dialog');
  if (viewer.showModal) {
    viewer.className = 'viewer';
    viewer.innerHTML = '<button type="button" aria-label="Close"><img alt=""></button>';
    document.body.appendChild(viewer);
    viewer.addEventListener('click', function () { viewer.close(); });
    document.querySelectorAll('.prose figure > img').forEach(function (img) {
      var open = document.createElement('button');
      open.type = 'button';
      open.className = 'zoom';
      open.setAttribute('aria-label', 'Enlarge image');
      img.replaceWith(open);
      open.appendChild(img);
      open.addEventListener('click', function () {
        viewer.querySelector('img').src = img.src;
        viewer.querySelector('img').alt = img.alt;
        viewer.showModal();
      });
    });
  }

  var links = Array.prototype.slice.call(document.querySelectorAll('.toc a'));
  if (!links.length) return;
  var heads = links.map(function (a) { return document.getElementById(decodeURIComponent(a.hash.slice(1))); });
  var queued = false;
  function mark() {
    queued = false;
    var now = -1;
    heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < innerHeight * 0.3) now = i; });
    links.forEach(function (a, i) {
      if (i === now) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
  }
  addEventListener('scroll', function () { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
  mark();
})();

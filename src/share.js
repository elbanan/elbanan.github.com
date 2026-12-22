// Share buttons: the device's share sheet on touch devices, otherwise copy the link.
(function () {
  var touch = window.matchMedia('(pointer: coarse)').matches;
  var canShare = touch && typeof navigator.share === 'function';
  var canCopy = navigator.clipboard && navigator.clipboard.writeText;
  if (!canShare && !canCopy) return;
  document.querySelectorAll('[data-share]').forEach(function (button) {
    button.hidden = false;
    button.setAttribute('aria-live', 'polite');
    button.addEventListener('click', function () {
      var url = location.origin + location.pathname;
      if (canShare) {
        navigator.share({ title: document.querySelector('h1').textContent, url: url }).catch(function () {});
        return;
      }
      navigator.clipboard.writeText(url).then(function () {
        button.textContent = 'Link copied';
        setTimeout(function () { button.textContent = 'Share'; }, 2000);
      }, function () {
        button.textContent = 'Copy failed';
      });
    });
  });
})();

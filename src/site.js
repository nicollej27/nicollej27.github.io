// mekar. — tiny bits of interactivity: the Los Angeles clock and the slide decks.
(function () {
  var clock = document.getElementById('la-time');
  function tick() {
    if (!clock) return;
    try {
      clock.textContent = new Date().toLocaleTimeString('en-US', {
        timeZone: 'America/Los_Angeles', hour: 'numeric', minute: '2-digit', second: '2-digit'
      }).toLowerCase();
    } catch (e) { clock.textContent = ''; }
  }
  tick();
  setInterval(tick, 1000);

  var decks = window.DECKS || {};
  var pos = {};
  function show(key) {
    var slides = decks[key]; if (!slides) return;
    var n = slides.length, i = ((pos[key] || 0) % n + n) % n;
    pos[key] = i;
    var img = document.querySelector('[data-deck-img="' + key + '"]');
    var label = document.querySelector('[data-deck-label="' + key + '"]');
    if (img) img.src = slides[i];
    if (label) label.textContent = (i + 1) + ' / ' + n;
  }
  document.querySelectorAll('[data-deck]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var key = btn.getAttribute('data-deck');
      pos[key] = (pos[key] || 0) + Number(btn.getAttribute('data-dir'));
      show(key);
    });
  });
  // preload the next slide of each deck so clicking feels instant
  Object.keys(decks).forEach(function (k) { decks[k].forEach(function (src) { var im = new Image(); im.src = src; }); });
})();

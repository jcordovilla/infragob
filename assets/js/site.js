// 1. Opening paragraph: the first real text paragraph of an article.
document.querySelectorAll('.post-body').forEach(function (body) {
  var ps = body.querySelectorAll(':scope > p');
  for (var i = 0; i < ps.length; i++) {
    var p = ps[i];
    if (p.querySelector('img') || p.textContent.trim().length < 140) continue;
    p.classList.add('lede'); break;
  }
});

// 2. Acronyms (PPP, ICE, BOE...) set slightly smaller so they do not shout.
(function () {
  var re = /\b([A-ZÁÉÍÓÚÑ]{3,})(s?)\b/g;
  document.querySelectorAll('.post-body p, .post-body li, .entry p, .series-line').forEach(function (el) {
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), nodes = [], n;
    while ((n = walker.nextNode())) nodes.push(n);
    nodes.forEach(function (node) {
      if (node.parentNode.closest('strong, b, a')) return;
      if (!re.test(node.nodeValue)) return; re.lastIndex = 0;
      var span = document.createElement('span');
      span.innerHTML = node.nodeValue.replace(/[&<>]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]; })
        .replace(re, '<span class="acr">$1</span>$2');
      node.parentNode.replaceChild(span, node);
    });
  });
})();

// 3. Topic and language filters on the home page (combined).
(function () {
  var state = { topic: 'all', lang: 'all' };
  function apply() {
    document.querySelectorAll('.entry').forEach(function (e) {
      var okTopic = state.topic === 'all' || (e.dataset.topics || '').split(' ').indexOf(state.topic) > -1;
      var okLang = state.lang === 'all' || e.dataset.lang === state.lang;
      e.hidden = !(okTopic && okLang);
    });
    document.querySelectorAll('.year-block').forEach(function (y) {
      y.hidden = !y.querySelector('.entry:not([hidden])');
    });
    var mono = document.getElementById('monografico');
    if (mono) mono.hidden = !(state.topic === 'all' || state.topic === 'ppp');
  }
  function wire(sel, key) {
    var bar = document.querySelector(sel); if (!bar) return;
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      state[key] = b.dataset[key];
      bar.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      apply();
    });
  }
  wire('.subjects', 'topic');
  wire('.langs', 'lang');
})();

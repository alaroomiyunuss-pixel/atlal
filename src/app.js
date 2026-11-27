// أطلال — تفاعلات الواجهة
(function () {
  // قائمة الجوال
  var mb = document.querySelector('.menu-btn'), nav = document.querySelector('.nav');
  if (mb && nav) mb.addEventListener('click', function () {
    var o = nav.classList.toggle('open'); mb.setAttribute('aria-expanded', o);
  });

  // التبويبات
  document.querySelectorAll('[data-tabs]').forEach(function (box) {
    var btns = box.querySelectorAll('[role=tab]');
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        btns.forEach(function (x) {
          var on = x === b; x.setAttribute('aria-selected', on);
          var p = document.getElementById(x.getAttribute('aria-controls'));
          if (p) p.hidden = !on;
        });
        if (box.dataset.hash) history.replaceState(null, '', '#' + b.dataset.key);
      });
    });
    if (box.dataset.hash && location.hash) {
      var t = box.querySelector('[data-key="' + location.hash.slice(1) + '"]');
      if (t) t.click();
    }
  });

  // تلميح الأعمدة
  var tip = document.createElement('div'); tip.className = 'tip'; tip.setAttribute('role', 'tooltip');
  document.body.appendChild(tip);
  document.querySelectorAll('[data-tip]').forEach(function (el) {
    el.addEventListener('mousemove', function (e) {
      tip.textContent = el.dataset.tip; tip.classList.add('on');
      var x = e.clientX - tip.offsetWidth / 2, y = e.clientY - tip.offsetHeight - 14;
      tip.style.left = Math.max(8, Math.min(x, innerWidth - tip.offsetWidth - 8)) + 'px';
      tip.style.top = Math.max(8, y) + 'px';
    });
    el.addEventListener('mouseleave', function () { tip.classList.remove('on'); });
  });

  // تطبيع النص العربي للبحث
  function norm(s) {
    return (s || '').toLowerCase()
      .replace(/[ً-ْـ]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي')
      .replace(/[^\w؀-ۿ ]+/g, ' ').replace(/\s+/g, ' ').trim();
  }

  // المقبرة: بحث + فلاتر + ترتيب
  var grid = document.getElementById('grid');
  if (grid) {
    var cards = Array.prototype.slice.call(grid.children);
    cards.forEach(function (c) { c._q = norm(c.dataset.q); });
    var q = document.getElementById('q'), sels = document.querySelectorAll('[data-f]'),
        sort = document.getElementById('sort'), cnt = document.getElementById('cnt'),
        empty = document.getElementById('empty');
    var params = new URLSearchParams(location.search);
    if (params.get('q')) q.value = params.get('q');
    sels.forEach(function (s) { var v = params.get(s.dataset.f); if (v) s.value = v; });
    if (params.get('sort')) sort.value = params.get('sort');

    function apply() {
      var t = norm(q.value), f = {}, n = 0;
      sels.forEach(function (s) { if (s.value) f[s.dataset.f] = s.value; });
      cards.forEach(function (c) {
        var ok = !t || t.split(' ').every(function (w) { return c._q.indexOf(w) > -1; });
        for (var k in f) {
          if (k === 'region') { if (+c.dataset[f[k]] < 8) ok = false; }
          else if (c.dataset[k] !== f[k]) ok = false;
        }
        c.hidden = !ok; if (ok) n++;
      });
      var key = sort.value, dir = { name: 1 }[key] ? 1 : -1;
      cards.slice().sort(function (a, b) {
        if (key === 'name') return a.dataset.name.localeCompare(b.dataset.name);
        var av = +a.dataset[key] || 0, bv = +b.dataset[key] || 0;
        return (bv - av) || a.dataset.name.localeCompare(b.dataset.name);
      }).forEach(function (c) { grid.appendChild(c); });
      cnt.textContent = n; empty.hidden = n > 0;
      var p = new URLSearchParams();
      if (q.value) p.set('q', q.value);
      for (var k2 in f) p.set(k2, f[k2]);
      if (key !== 'score') p.set('sort', key);
      var s = p.toString(); history.replaceState(null, '', location.pathname + (s ? '?' + s : ''));
    }
    q.addEventListener('input', apply);
    sels.forEach(function (s) { s.addEventListener('change', apply); });
    sort.addEventListener('change', apply);
    document.getElementById('reset').addEventListener('click', function () {
      q.value = ''; sels.forEach(function (s) { s.value = ''; }); sort.value = 'score'; apply();
    });
    apply();
  }

  // فرص الاستنساخ: فلتر رأس المال
  document.querySelectorAll('[data-capf]').forEach(function (sel) {
    sel.addEventListener('change', function () {
      var cap = document.querySelector('[data-capf="cap"]').value,
          dif = document.querySelector('[data-capf="dif"]').value;
      document.querySelectorAll('.opp').forEach(function (o) {
        o.hidden = (cap && o.dataset.cap !== cap) || (dif && o.dataset.dif !== dif);
      });
    });
  });
})();

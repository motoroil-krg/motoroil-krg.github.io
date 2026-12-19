/* MOTOR OIL — клиентский скрипт: меню, статусы филиалов, «Мой автомобиль», карта, аналитика. Без библиотек. */
(function () {
  var d = document, w = window, MO = w.MO || {};
  d.documentElement.classList.add('js');
  var reduce = w.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Аналитика ----------
     ID счётчиков задаются в _src/config.json (analytics.ga4_id, analytics.yandex_metrika_id).
     Пока ID пустые, внешние скрипты не загружаются, события копятся только в window.dataLayer.
     В события НЕ передаются VIN, телефоны, имена и тексты сообщений. */
  w.dataLayer = w.dataLayer || [];
  var utm = {};
  try {
    var qp = new URLSearchParams(location.search), keys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
    keys.forEach(function (k) { var v = qp.get(k); if (v) utm[k] = v.slice(0, 80); });
    if (Object.keys(utm).length) sessionStorage.setItem('mo-utm', JSON.stringify(utm));
    else utm = JSON.parse(sessionStorage.getItem('mo-utm') || '{}');
  } catch (e) {}
  function loadScript(src) { var s = d.createElement('script'); s.async = true; s.src = src; d.head.appendChild(s); }
  if (MO.ga4 && !MO.preview) {
    loadScript('https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(MO.ga4));
    w.gtag = function () { w.dataLayer.push(arguments); };
    w.gtag('js', new Date()); w.gtag('config', MO.ga4, { anonymize_ip: true });
  }
  if (MO.ym && !MO.preview) {
    w.ym = w.ym || function () { (w.ym.a = w.ym.a || []).push(arguments); }; w.ym.l = +new Date();
    loadScript('https://mc.yandex.ru/metrika/tag.js');
    w.ym(+MO.ym, 'init', { clickmap: true, trackLinks: true, accurateTrackBounce: true, webvisor: false });
  }
  function track(name, params) {
    params = params || {};
    var p = { page: location.pathname };
    for (var k in params) if (params[k]) p[k] = String(params[k]).slice(0, 60);
    for (var u in utm) p[u] = utm[u];
    w.dataLayer.push({ event: 'mo_' + name, params: p });
    try { if (w.gtag && MO.ga4) w.gtag('event', name, p); } catch (e) {}
    try { if (w.ym && MO.ym) w.ym(+MO.ym, 'reachGoal', name, p); } catch (e) {}
  }
  w.moTrack = track;
  d.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('[data-ev]');
    if (!a) return;
    track(a.getAttribute('data-ev'), { place: a.getAttribute('data-place'), branch: a.getAttribute('data-branch'), map: a.getAttribute('data-map') });
  });

  /* ---------- Автообновление страницы при выходе новой версии ---------- */
  (function () {
    if (MO.preview || !w.fetch) return;
    var m = d.querySelector('meta[name=build]'); if (!m) return;
    var cur = m.content, busy = 0;
    try { var q = new URL(location.href); if (q.searchParams.get('v') === cur) { q.searchParams.delete('v'); history.replaceState(null, '', q.toString()); } } catch (e) {}
    function check() {
      if (busy || d.hidden) return; busy = 1;
      fetch('/version.json?t=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
        busy = 0; if (!j || !j.v || j.v === cur) return;
        var k = 'mo-rl-' + j.v; try { if (sessionStorage.getItem(k)) return; sessionStorage.setItem(k, 1); } catch (e) {}
        var u = new URL(location.href); u.searchParams.set('v', j.v); location.replace(u.toString());
      }).catch(function () { busy = 0; });
    }
    setTimeout(check, 1500); d.addEventListener('visibilitychange', check);
    w.addEventListener('pageshow', function (e) { if (e.persisted) check(); }); setInterval(check, 180000);
  })();

  /* ---------- Меню ---------- */
  var burger = d.querySelector('.burger'), nav = d.getElementById('nav');
  if (burger && nav) {
    burger.addEventListener('click', function () {
      var open = !nav.classList.contains('open');
      nav.classList.toggle('open', open); d.body.classList.toggle('menu-open', open);
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      burger.querySelector('use').setAttribute('href', open ? '#i-close' : '#i-menu');
    });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) burger.click(); });
  }

  /* ---------- Статус «открыто / закрыто» по времени Караганды ---------- */
  function fmt(m) { return Math.floor(m / 60) + ':' + ('0' + (m % 60)).slice(-2); }
  var tz = typeof MO.tz === 'number' ? MO.tz : 5, now = new Date();
  var k = new Date(now.getTime() + now.getTimezoneOffset() * 60000 + tz * 3600000);
  var day = k.getDay(), mins = k.getHours() * 60 + k.getMinutes();
  d.querySelectorAll('[data-hours]').forEach(function (el) {
    var h = el.getAttribute('data-hours').split(',').map(Number); // пн–сб откр, закр, вс откр, закр
    var today = day === 0 ? [h[2], h[3]] : [h[0], h[1]];
    var open = mins >= today[0] && mins < today[1], txt;
    if (open) txt = 'Открыто до ' + fmt(today[1]);
    else if (mins < today[0]) txt = 'Закрыто · откроется в ' + fmt(today[0]);
    else { var tmr = day === 6 ? h[2] : h[0]; txt = 'Закрыто · откроется завтра в ' + fmt(tmr); }
    el.classList.add(open ? 'open' : 'closed');
    var s = el.querySelector('span'); if (s) s.textContent = txt;
    el.title = 'Время Караганды';
  });

  /* ---------- Появление блоков ---------- */
  var els = d.querySelectorAll('.rv');
  if ('IntersectionObserver' in w && !reduce) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: .08, rootMargin: '0px 0px -40px 0px' });
    els.forEach(function (el) { io.observe(el); });
  } else els.forEach(function (el) { el.classList.add('in'); });

  /* ---------- Интерактивная карта (загружается по кнопке) ---------- */
  d.querySelectorAll('.netmap-load').forEach(function (b) {
    b.addEventListener('click', function () {
      var box = b.closest('.netmap-box'), f = d.createElement('iframe');
      f.src = box.getAttribute('data-src'); f.title = 'Карта филиалов MOTOR OIL'; f.loading = 'lazy'; f.allowFullscreen = true;
      box.appendChild(f); b.remove();
    });
  });

  /* ---------- Фильтр каталога (работает, когда в catalog.json есть товары) ---------- */
  var catf = d.getElementById('catalog');
  if (catf && catf.querySelector('.pcard')) {
    var cardsAll = catf.querySelectorAll('.pcard');
    var apply = function () {
      var f = {}, shown = 0;
      catf.querySelectorAll('[data-facet]').forEach(function (el) { f[el.getAttribute('data-facet')] = el.value.trim().toLowerCase(); });
      cardsAll.forEach(function (c) {
        var ok = (!f.brand || c.dataset.brand.toLowerCase() === f.brand) && (!f.viscosity || c.dataset.viscosity.toLowerCase() === f.viscosity) &&
          (!f.category || c.dataset.category.toLowerCase() === f.category) && (!f.approval || c.dataset.approval.toLowerCase().split('|').indexOf(f.approval) > -1) &&
          (!f.q || c.dataset.q.indexOf(f.q) > -1);
        c.hidden = !ok; if (ok) shown++;
      });
      catf.querySelector('.empty-f').hidden = shown > 0;
    };
    catf.addEventListener('input', apply); catf.addEventListener('change', apply);
  }

  /* ---------- Модуль «Мой автомобиль» ---------- */
  var form = d.getElementById('calc-form'), dataEl = d.getElementById('calc-data');
  if (form && dataEl) {
    var D = JSON.parse(dataEl.textContent), root = form.closest('.calc'), mode = 'car';
    var F = function (n) { return form.elements[n]; };
    var out = function (n) { return form.querySelector('[data-out="' + n + '"]'); };
    var brandBy = {}; D.brands.forEach(function (b) { brandBy[b.s] = b; });
    var svcBy = {}; D.services.forEach(function (s) { svcBy[s.s] = s; });
    var brBy = {}; D.branches.forEach(function (b) { brBy[b.s] = b; });
    var VIN_RE = /^[A-HJ-NPR-Z0-9]{17}$/;

    function showFld(name, show) { var l = form.querySelector('[data-for="' + name + '"]'); if (l) l.hidden = !show; if (!show && F(name)) F(name).value = ''; }
    function fillModels() {
      var b = brandBy[F('brand').value], sel = F('model'), dl = d.getElementById('engines');
      sel.innerHTML = ''; dl.innerHTML = '';
      showFld('brand_other', F('brand').value === 'other');
      if (!F('brand').value) { sel.disabled = true; sel.add(new Option('Сначала марка', '')); showFld('model_other', false); return; }
      sel.disabled = false; sel.add(new Option(b && b.m.length ? 'Выберите модель' : 'Укажите модель', ''));
      (b ? b.m : []).forEach(function (m) { sel.add(new Option(m.n, m.id)); });
      sel.add(new Option('Другая модель', 'other'));
      if (!b || !b.m.length) { sel.value = 'other'; }
      showFld('model_other', sel.value === 'other');
    }
    function fillEngines() {
      var b = brandBy[F('brand').value], dl = d.getElementById('engines'); dl.innerHTML = '';
      showFld('model_other', F('model').value === 'other');
      if (!b) return;
      var m = b.m.filter(function (x) { return x.id === F('model').value; })[0];
      if (m) m.e.split(/[,;]| с | или /).forEach(function (part) {
        var t = part.trim(); if (/\d\.\d/.test(t)) { var o = d.createElement('option'); o.value = t; dl.appendChild(o); }
      });
      var hint = m ? 'Чаще всего: ' + m.e : 'Например, 1.5T';
      F('engine').placeholder = hint.length > 42 ? hint.slice(0, 40) + '…' : hint;
    }
    function carText() {
      if (mode === 'vin') { var v = F('vin').value.trim().toUpperCase(); return v ? 'VIN ' + v : ''; }
      var b = F('brand').value === 'other' ? F('brand_other').value.trim() : (brandBy[F('brand').value] || {}).n || '';
      var mm = F('model').value, mb = brandBy[F('brand').value];
      var model = mm === 'other' ? F('model_other').value.trim() : (mb && mm ? (mb.m.filter(function (x) { return x.id === mm; })[0] || {}).n || '' : '');
      return [b, model, F('year').value, F('engine').value.trim()].filter(Boolean).join(', ');
    }
    function update() {
      var vin = F('vin').value.trim().toUpperCase(), vinOk = !vin || VIN_RE.test(vin);
      form.querySelector('.fld-e').hidden = vinOk || vin.length < 17;
      var car = carText(), s = svcBy[F('service').value], br = brBy[F('branch').value];
      out('car').textContent = car || (mode === 'vin' ? 'Укажите VIN' : 'Автомобиль не выбран');
      out('svc').textContent = s ? s.n + (br ? ' · ' + br.n : ' · любой филиал') : 'Выберите услугу, чтобы увидеть цену работы';
      out('price').textContent = s ? 'Работа: ' + s.p : '';
      out('note').textContent = s ? ((s.note ? s.note + ' ' : '') + 'Масло и материалы считаются отдельно, итог подтвердит администратор.') : '';
      var lines = ['Здравствуйте! Хочу рассчитать обслуживание.'];
      if (car) lines.push((mode === 'vin' ? '' : 'Автомобиль: ') + car);
      if (s) lines.push('Услуга: ' + s.n);
      lines.push('Филиал: ' + (br ? br.n : 'любой удобный'));
      lines.push('(запрос с сайта)');
      out('wa').href = 'https://wa.me/' + D.wa + '?text=' + encodeURIComponent(lines.join('\n'));
      root.classList.toggle('is-ready', !!(car && s && vinOk));
    }
    form.querySelectorAll('.seg button').forEach(function (b) {
      b.addEventListener('click', function () {
        mode = b.getAttribute('data-mode');
        form.querySelectorAll('.seg button').forEach(function (x) { x.setAttribute('aria-selected', x === b ? 'true' : 'false'); });
        form.querySelector('[data-pane="car"]').hidden = mode !== 'car';
        form.querySelector('[data-pane="vin"]').hidden = mode !== 'vin';
        if (mode === 'vin') F('vin').focus();
        update();
      });
    });
    F('brand').addEventListener('change', function () { fillModels(); fillEngines(); update(); });
    F('model').addEventListener('change', function () { fillEngines(); update(); });
    F('vin').addEventListener('blur', function () { var v = F('vin').value; if (v && v.length < 17) form.querySelector('.fld-e').hidden = false; });
    F('vin').addEventListener('input', function () { var p = F('vin').selectionStart; F('vin').value = F('vin').value.toUpperCase().replace(/[^A-Z0-9]/g, ''); try { F('vin').setSelectionRange(p, p); } catch (e) {} });
    form.addEventListener('input', update); form.addEventListener('change', update);
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    F('service').addEventListener('change', function () { var s = svcBy[F('service').value]; if (s) track('calc_service', { service: s.s }); });
    F('branch').addEventListener('change', function () { if (F('branch').value) track('branch_select', { branch: F('branch').value, place: 'calc' }); });
    out('wa').addEventListener('click', function () {
      // только категория запроса, без VIN и данных автомобиля, кроме марки
      track('calc_request', { service: F('service').value, branch: F('branch').value, brand: mode === 'car' ? F('brand').value : 'vin' });
    });
    // предзаполнение из ссылок: /raschet/?service=...&brand=...&model=...&branch=...
    try {
      var q = new URLSearchParams(location.search);
      if (q.get('brand') && (brandBy[q.get('brand')] || q.get('brand') === 'other')) { F('brand').value = q.get('brand'); fillModels(); }
      if (q.get('model')) { F('model').value = q.get('model'); fillEngines(); }
      if (q.get('service') && svcBy[q.get('service')]) F('service').value = q.get('service');
      if (q.get('branch') && brBy[q.get('branch')]) F('branch').value = q.get('branch');
    } catch (e) {}
    update();
  }
})();

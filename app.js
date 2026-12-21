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


  /* ---------- Первый экран: 3D-масло (WebGL, raymarching), падающая капля и волна ----------
     Рисуется только когда блок на экране и вкладка активна; на слабых устройствах снижается разрешение.
     При prefers-reduced-motion или без WebGL остаётся статичная капля (SVG). */
  function initOil() {
    var stage = d.getElementById('stage'), c = d.getElementById('oil');
    if (!stage || !c || reduce) return;
    var gl = c.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
    if (!gl) return;
    var vs = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
    var fs = [
      'precision highp float;uniform vec2 R;uniform float T;uniform vec2 M;',
      'float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}',
      'float sdE(vec3 p,vec3 r){float k0=length(p/r);float k1=length(p/(r*r));return k0*(k0-1.)/k1;}',
      'float cyc(){return fract(T/3.4);}',
      'float map(vec3 p){',
      ' float u=cyc();',
      // лужа-капля внизу: эллипсоид с медленной «дыханием» и волной от удара
      ' vec3 q=p-vec3(0.,-.62,0.);',
      ' float age=u<.78?u+.22:u-.78;', // время с момента удара
      ' float rr=length(q.xz);',
      ' float wave=.035*sin(rr*16.-age*15.)*exp(-age*4.)*smoothstep(.0,.15,age);',
      ' float pool=sdE(q,vec3(.6+.03*sin(T*.9),.27+.02*sin(T*1.3),.6))-wave;',
      // висящая капля у «носика» и отрыв
      ' float g=smoothstep(0.,.5,u);',
      ' vec3 nz=p-vec3(0.,1.18,0.);',
      ' float spout=length(nz-vec3(0.,.25,0.))-.12;',
      ' float fall=u>.5?(u-.5)/.28:0.;',
      ' float y=u>.5?1.0-fall*fall*1.62:1.02-.1*g;',
      ' float rd=u>.5?.17:.06+.11*g;',
      ' float st=u>.5?1.+.35*clamp(fall,0.,1.):1.+.25*g;',
      ' vec3 dp=p-vec3(0.,y,0.);dp.y/=st;',
      ' float drop=(length(dp)-rd)*min(st,1.2);',
      ' float top=smin(spout,drop,u>.5?.18*(1.-clamp(fall*3.,0.,1.))+.001:.22);',
      ' if(u>.78){drop=1e3;top=smin(spout,length(nz-vec3(0.,.17,0.))-.06,.2);}',
      // два спутника вокруг лужи — ощущение «живого» масла
      ' vec3 s1=p-vec3(sin(T*.6)*.66,-.5+.06*sin(T*1.1),cos(T*.6)*.35);',
      ' vec3 s2=p-vec3(cos(T*.45+2.)*.55,-.42,sin(T*.45+2.)*.4);',
      ' float d=pool+.012*sin(q.x*5.+T*.8)*sin(q.z*4.-T*.6);',
      ' d=smin(d,top,.22);',
      ' return d;}',
      'vec3 nor(vec3 p){vec2 e=vec2(.0015,0);return normalize(vec3(map(p+e.xyy)-map(p-e.xyy),map(p+e.yxy)-map(p-e.yxy),map(p+e.yyx)-map(p-e.yyx)));}',
      'vec3 env(vec3 r){',
      ' vec3 c=mix(vec3(.05,.055,.06),vec3(.16,.17,.19),smoothstep(-.4,.8,r.y));',
      ' c+=vec3(1.,.93,.8)*smoothstep(.55,.95,r.y)*smoothstep(.65,.0,abs(r.x+.25))*1.6;', // софтбокс сверху
      ' c+=vec3(1.,.76,.18)*smoothstep(.6,1.,r.x)*smoothstep(.6,-.2,abs(r.y))*1.1;', // жёлтый контровой справа
      ' c+=vec3(.9)*smoothstep(.85,1.,-r.x)*smoothstep(.5,0.,abs(r.y-.2))*.6;',
      ' return c;}',
      'void main(){',
      ' vec2 uv=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);',
      ' vec3 ro=vec3(M.x*.35,.12+M.y*.15,5.1),ta=vec3(0.,.1,0.);',
      ' vec3 f=normalize(ta-ro),rgt=normalize(cross(vec3(0,1,0),f)),up=cross(f,rgt);',
      ' vec3 rd=normalize(f*2.3+uv.x*rgt+uv.y*up);',
      ' float t=0.,h;vec3 p;bool hit=false;',
      ' for(int i=0;i<72;i++){p=ro+rd*t;h=map(p);if(h<.0012){hit=true;break;}t+=h*.9;if(t>8.)break;}',
      ' if(!hit){gl_FragColor=vec4(0.);return;}',
      ' vec3 n=nor(p),rf=reflect(rd,n);',
      ' float fr=.04+.96*pow(1.-max(dot(n,-rd),0.),5.);',
      ' float th=pow(max(dot(n,-rd),0.),1.6);', // «толщина» — свет сквозь масло в центре
      ' vec3 deep=vec3(.11,.05,.008),amber=vec3(1.,.62,.09);',
      ' vec3 body=mix(deep,amber*.95,th*.85)+amber*.25*pow(max(dot(n,normalize(vec3(.3,-1.,.2))),0.),2.);',
      ' vec3 col=mix(body,env(rf),fr*.9)+vec3(1.,.95,.85)*pow(max(dot(rf,normalize(vec3(-.25,.9,.35))),0.),90.)*2.2;',
      ' col=col/(1.+col*.25);',
      ' gl_FragColor=vec4(col,1.);}'
    ].join('\n');
    function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) { console.warn(gl.getShaderInfoLog(o)); return null; } return o; }
    var v = sh(gl.VERTEX_SHADER, vs), f = sh(gl.FRAGMENT_SHADER, fs); if (!v || !f) return;
    var pr = gl.createProgram(); gl.attachShader(pr, v); gl.attachShader(pr, f); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr);
    var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    var uR = gl.getUniformLocation(pr, 'R'), uT = gl.getUniformLocation(pr, 'T'), uM = gl.getUniformLocation(pr, 'M');
    var q = Math.min(w.devicePixelRatio || 1, innerWidth < 700 ? 1.25 : 1.5), mx = 0, my = 0, tx = 0, ty = 0;
    function size() { var r = c.getBoundingClientRect(); c.width = Math.max(1, Math.round(r.width * q)); c.height = Math.max(1, Math.round(r.height * q)); gl.viewport(0, 0, c.width, c.height); }
    size(); addEventListener('resize', size);
    stage.addEventListener('pointermove', function (e) { var r = stage.getBoundingClientRect(); tx = ((e.clientX - r.left) / r.width - .5) * 2; ty = -((e.clientY - r.top) / r.height - .5) * 2; }, { passive: true });
    stage.addEventListener('pointerleave', function () { tx = 0; ty = 0; });
    var visible = true, t0 = performance.now(), last = t0, slow = 0, raf = 0;
    if ('IntersectionObserver' in w) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible && !raf) raf = requestAnimationFrame(frame); }).observe(stage);
    function frame(now) {
      raf = 0; if (!visible || d.hidden) return;
      var dt = now - last; last = now; if (dt > 40) slow++; else slow = Math.max(0, slow - 1);
      if (slow > 30 && q > .55) { q *= .8; size(); slow = 0; }
      mx += (tx - mx) * .06; my += (ty - my) * .06;
      gl.uniform2f(uR, c.width, c.height); gl.uniform1f(uT, (now - t0) / 1000); gl.uniform2f(uM, mx, my);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      raf = requestAnimationFrame(frame);
    }
    d.addEventListener('visibilitychange', function () { if (!d.hidden && !raf) { last = performance.now(); raf = requestAnimationFrame(frame); } });
    raf = requestAnimationFrame(function (n) { stage.classList.add('gl-on'); frame(n); });
  }
  // запускаем после загрузки страницы, чтобы компиляция шейдера не мешала первому показу
  if (d.getElementById('stage')) {
    // сцена ниже первого экрана: компилируем шейдер, только когда до неё доскроллили
    var startOil = function () {
      var st = d.getElementById('stage');
      if (!('IntersectionObserver' in w)) { (w.requestIdleCallback || setTimeout)(initOil, { timeout: 1200 }); return; }
      var io0 = new IntersectionObserver(function (en) {
        if (en[0].isIntersecting) { io0.disconnect(); (w.requestIdleCallback || setTimeout)(initOil, { timeout: 600 }); }
      }, { rootMargin: '0px' });
      io0.observe(st);
    };
    if (d.readyState === 'complete') startOil(); else w.addEventListener('load', startOil);
  }

  /* ---------- Чертёж автомобиля: выбор узла ---------- */
  var bpd = d.getElementById('bp-data');
  if (bpd) {
    var BP = JSON.parse(bpd.textContent), wrapBp = bpd.closest('.bp-w'), card = wrapBp.querySelector('.bp-card');
    var setBp = function (i, user) {
      var x = BP[i]; if (!x) return;
      wrapBp.querySelectorAll('[data-i]').forEach(function (el) { el.classList.toggle('on', +el.getAttribute('data-i') === i); });
      card.querySelector('.bp-l').textContent = x.l; card.querySelector('.bp-n').textContent = x.n; card.querySelector('.bp-d').textContent = x.d;
      var pe = card.querySelector('.bp-p'); pe.textContent = x.p; var sm = d.createElement('small'); sm.textContent = x.pn; pe.appendChild(sm);
      var cb = card.querySelector('.bp-c-btn'); cb.setAttribute('href', (MO.preview ? '../'.repeat(0) : '') + cb.getAttribute('href').replace(/service=[^&]*/, x.c.split('service=')[1] ? 'service=' + x.c.split('service=')[1] : ''));
      var u = card.querySelector('.bp-u'); u.hidden = !x.u; if (x.u) u.setAttribute('href', u.getAttribute('href').replace(/uslugi\/[^/]+\//, x.u.replace(/^\//, '')));
      card.classList.remove('swap'); void card.offsetWidth; card.classList.add('swap');
      if (user) track('blueprint_select', { service: x.c.split('service=')[1] });
    };
    wrapBp.addEventListener('click', function (e) { var t = e.target.closest('[data-i]'); if (t) setBp(+t.getAttribute('data-i'), true); });
    wrapBp.addEventListener('keydown', function (e) { var t = e.target.closest('.bp-s'); if (t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); setBp(+t.getAttribute('data-i'), true); } });
  }

  /* ---------- Счётчики в цифрах первого экрана ---------- */
  if (!reduce && 'IntersectionObserver' in w) {
    var kio = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return; kio.unobserve(en.target);
        var el = en.target, txt = el.textContent, m = txt.match(/^(\d+)([,.]\d+)?(.*)$/); if (!m) return;
        var end = parseFloat(m[1] + (m[2] || '').replace(',', '.')), dec = m[2] ? 1 : 0, t0 = performance.now();
        (function step(now) { var k = Math.min((now - t0) / 900, 1), v = end * (1 - Math.pow(1 - k, 3));
          el.textContent = (dec ? v.toFixed(1).replace('.', ',') : Math.round(v)) + m[3]; if (k < 1) requestAnimationFrame(step); })(t0);
      });
    }, { threshold: .6 });
    d.querySelectorAll('.kpi b').forEach(function (b) { kio.observe(b); });
  }

  /* ---------- Параллакс фона первого экрана ---------- */
  var par = d.querySelector('[data-parallax]');
  if (par && !reduce) addEventListener('scroll', function () { var y = scrollY; if (y < innerHeight * 1.2) par.style.transform = 'translate3d(0,' + (y * .25).toFixed(1) + 'px,0)'; }, { passive: true });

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

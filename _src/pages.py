# -*- coding: utf-8 -*-
# Страницы сайта. Подключается из build.py (там же page(), BASE, схемы).

# ================= Компоненты =================
def shead(kicker, title, lead=None, tag="h2", action="", cls=""):
    lead_h = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="shead {cls}"><div><p class="kicker">{e(kicker)}</p><{tag}>{title}</{tag}>{lead_h}</div>{action}</div>'


def status_el(p, cls="status"):
    return f'<p class="{cls}" data-hours="{hours_data(p)}"><i class="dot"></i><span>{hours_text(p)}</span></p>'


def route_btns(p, cls="rbtn"):
    return "".join(f'<a class="{cls}" href="{e(u)}" data-ev="route" data-branch="{p["slug"]}" data-map="{k}" rel="nofollow noopener">{icon("route")}<span>{n}</span></a>' for n, u, k in routes(p))


def branch_card(p, h="h3"):
    badge = f'<span class="badge">{e(p["badge"])}</span>' if p.get("badge") else ""
    shop = '<li>Магазин автомасел</li>' if p.get("shop") else ""
    return f"""<article class="bcard rv" id="b-{p['slug']}">
 <a class="bcard-top" href="/tochki/{p['slug']}/" tabindex="-1" aria-hidden="true"><span class="bcard-no">{e(p['short'].split(', ')[-1])}</span>{badge}<span class="ping"></span></a>
 <div class="bcard-b">
  {status_el(p)}
  <{h} class="bcard-t"><a href="/tochki/{p['slug']}/" data-ev="branch_select" data-branch="{p['slug']}">{e(p['title'])}</a></{h}>
  <p class="bcard-a">{icon("pin")}{e(p['street'])}, Караганда</p>
  <p class="bcard-a">{icon("clock")}{hours_text(p)}</p>
  <ul class="tags"><li>Все услуги прайса</li>{shop}</ul>
  <div class="bcard-act">{call_btn("btn btn-y btn-sm", "branch_card", "Позвонить")}<a class="btn btn-line btn-sm" href="/tochki/{p['slug']}/" data-ev="branch_select" data-branch="{p['slug']}">Подробнее</a></div>
  <div class="routes"><span>Маршрут:</span>{route_btns(p)}</div>
 </div>
</article>"""


def soon_card(p):
    return f"""<article class="bcard bcard-soon rv" id="b-{p['slug']}">
 <div class="bcard-top bcard-top-s"><span class="bcard-no">{e(p['short'].split(', ')[-1])}</span><span class="badge badge-d">Скоро открытие</span></div>
 <div class="bcard-b">
  <p class="status soon"><i class="dot"></i><span>{e(p['soon_text'])}</span></p>
  <h3 class="bcard-t">{e(p['title'])}</h3>
  <p class="bcard-a">{icon("pin")}{e(p['street'])}, Караганда</p>
  <p class="muted">Новый филиал MOTOR OIL. График и список услуг опубликуем к открытию.</p>
  <div class="routes"><span>На карте:</span><a class="rbtn" href="{p['gis']}" rel="nofollow noopener">{icon("map")}<span>2ГИС</span></a></div>
 </div>
</article>"""


def branches_grid():
    return '<div class="bgrid">' + "".join(branch_card(p) for p in POINTS) + "".join(soon_card(p) for p in SOON) + "</div>"


def network_map():
    pts = POINTS_ALL
    lats = [p["lat"] for p in pts]; lons = [p["lon"] for p in pts]
    la0, la1, lo0, lo1 = min(lats) - .012, max(lats) + .012, min(lons) - .02, max(lons) + .02
    W, H = 1000, 440
    def xy(p):
        return (p["lon"] - lo0) / (lo1 - lo0) * W, (la1 - p["lat"]) / (la1 - la0) * H
    # точки на Дюсембекова стоят рядом — объединяем в один кластер
    groups = {}
    for p in pts:
        key = "orbita" if p["slug"].startswith("dyusembekova") else p["slug"]
        groups.setdefault(key, []).append(p)
    marks = ""
    for key, g in groups.items():
        x = sum(xy(p)[0] for p in g) / len(g); y = sum(xy(p)[1] for p in g) / len(g)
        soon = all(p["status"] == "soon" for p in g)
        label = "мкр. Орбита · " + ", ".join(p["short"].replace("Дюсембекова, ", "").split(",")[0] for p in g) if len(g) > 1 else g[0]["short"]
        sub = "Дюсембекова" if len(g) > 1 else ("скоро открытие" if soon else "")
        href = "/tochki/" + (g[0]["slug"] + "/" if not soon and len(g) == 1 else "#b-" + g[0]["slug"])
        anchor = "end" if x > W * .62 else "start"; dx = -18 if anchor == "end" else 18
        marks += (f'<a href="{href}" class="mk{" mk-soon" if soon else ""}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{14 if len(g) > 1 else 9}" class="mk-r"/>'
                  f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4.5" class="mk-c"/>'
                  + (f'<text x="{x:.0f}" y="{y + 4:.0f}" text-anchor="middle" class="mk-n">{len(g)}</text>' if len(g) > 1 else "")
                  + f'<text x="{x + dx:.0f}" y="{y - 4:.0f}" text-anchor="{anchor}" class="mk-l">{e(label)}</text>'
                  + (f'<text x="{x + dx:.0f}" y="{y + 14:.0f}" text-anchor="{anchor}" class="mk-s">{e(sub)}</text>' if sub else "")
                  + "</a>")
    grid = "".join(f'<path d="M{i} 0V{H}"/>' for i in range(0, W + 1, 40)) + "".join(f'<path d="M0 {j}H{W}"/>' for j in range(0, H + 1, 40))
    ll = f"{(lo0 + lo1) / 2:.4f},{(la0 + la1) / 2:.4f}"
    ypts = "~".join(f'{p["lon"]},{p["lat"]},pm2{"gr" if p["status"] == "soon" else "yw"}m' for p in pts)
    ysrc = f"https://yandex.kz/map-widget/v1/?ll={ll}&z=12&pt={ypts}"
    return f"""<div class="netmap rv">
 <div class="netmap-box" data-src="{e(ysrc)}">
  <svg viewBox="0 0 {W} {H}" class="netmap-svg" role="img" aria-label="Схема филиалов MOTOR OIL в Караганде">
   <g class="grid">{grid}</g>
   <path class="road" d="M0 {H*.62:.0f} C {W*.3:.0f} {H*.55:.0f}, {W*.55:.0f} {H*.7:.0f}, {W} {H*.6:.0f}"/>
   <path class="road" d="M{W*.42:.0f} 0 C {W*.45:.0f} {H*.4:.0f}, {W*.6:.0f} {H*.6:.0f}, {W*.62:.0f} {H}"/>
   {marks}
  </svg>
  <button class="btn btn-y btn-sm netmap-load" type="button" data-ev="map_open">{icon("map")}<span>Открыть интерактивную карту</span></button>
 </div>
 <p class="netmap-cap mono">Схема сети · Караганда · {len(POINTS)} филиала + {len(SOON)} скоро</p>
</div>"""


def service_card(s, rich=True):
    page_link = f"/uslugi/{s['slug']}/" if s.get("page") else s.get("link")
    title = f'<a href="{page_link}">{e(s["name"])}</a>' if page_link else e(s["name"])
    note = f'<small>{e(s["card_price_note"])}</small>' if s.get("card_price_note") else ""
    calc = "" if s["slug"] in ("podbor", "yurlica", "proverka") else calc_btn("btn btn-line btn-sm", f"?service={s['slug']}", "service_card", "Получить расчёт")
    more = f'<a class="lnk" href="{page_link}">Подробнее {icon("arrow")}</a>' if page_link else ""
    if s["slug"] in ("podbor", "yurlica", "proverka"):
        calc = wa_btn("btn btn-line btn-sm", "service_card", f"Здравствуйте! Вопрос по услуге: {s['name']}.", "Спросить")
    return f"""<article class="scard rv">
 <div class="scard-ic">{icon(s['icon'])}</div>
 <h3>{title}</h3>
 <p>{e(s['desc'])}</p>
 <div class="scard-f"><p class="price">{e(s['card_price'])}{note}</p><div class="scard-b">{more}{calc}</div></div>
</article>"""


def services_grouped(home=False):
    out = ""
    for c in CATS:
        items = [s for s in SERVICES if s["category"] == c["id"]]
        out += f"""<section class="scat" id="{c['id']}"><div class="scat-h"><span class="scat-ic">{icon(c['icon'])}</span><div><h2 class="h3">{e(c['name'])}</h2><p class="muted">{e(c['desc'])}</p></div></div>
<div class="sgrid">{"".join(service_card(s) for s in items)}</div></section>"""
    return out


def cat_tabs(prefix="/uslugi/"):
    return '<nav class="ctabs" aria-label="Категории услуг">' + "".join(f'<a href="{prefix}#{c["id"]}">{icon(c["icon"])}<span>{e(c["name"])}</span></a>' for c in CATS) + "</nav>"


def price_rows():
    rows = []
    for s in SERVICES:
        if s.get("price") is None:
            continue
        link = f"/uslugi/{s['slug']}/" if s.get("page") else None
        for label, price in s.get("price_rows") or [[s["name"], s["price_text"]]]:
            rows.append((label, price, link))
    return rows


def price_table():
    rows = "".join(f'<tr><td>{(f"<a href=\"{l}\">{e(n)}</a>" if l else e(n))}</td><td class="num">{e(p)}</td></tr>' for n, p, l in price_rows())
    return f'<div class="tbl-w"><table class="prices"><thead><tr><th scope="col">Работа</th><th scope="col">Цена</th></tr></thead><tbody>{rows}</tbody></table></div><p class="muted small">Цены на работы одинаковые во всех филиалах. Масло, фильтры и жидкости оплачиваются отдельно по прайсу магазина. Итог за вариатор и робот зависит от объёма и типа жидкости — называем по VIN.</p>'


def faq_html(items):
    return '<div class="faq">' + "".join(f'<details class="rv"><summary>{e(q)}{icon("plus")}</summary><p>{e(a)}</p></details>' for q, a in items) + "</div>"


ADV = [
    ("vin", "Подбор по VIN", "Определяем двигатель и коробку по VIN, чтобы не ошибиться с жидкостью."),
    ("shield", "Допуски производителя", "Масла и фильтры с допуском, который указан для вашего агрегата."),
    ("video", "Видеофиксация", "Снимаем работу на видео и храним запись 30 дней."),
    ("doc", "Документы", "Выдаём документ о работе и делаем запись в электронной сервисной книжке."),
    ("drop", "Замена бесплатно", "Работа по замене моторного масла — 0 ₸, если масло куплено у нас."),
]


def adv_strip(dark=False):
    return '<div class="adv">' + "".join(f'<div class="adv-i rv">{icon(i)}<div><b>{t}</b><p>{d}</p></div></div>' for i, t, d in ADV) + "</div>"


STEPS = [
    ("Приём и подбор", "Уточняем марку, модель и пробег, при необходимости проверяем VIN. Подбираем масло и фильтр с допуском производителя."),
    ("Согласование", "Называем стоимость работы и материалов до начала. Можно приехать со своим маслом — проверим, подходит ли оно."),
    ("Работа на яме", "Сливаем старое масло, меняем фильтр, заливаем новое и проверяем уровень и отсутствие подтёков."),
    ("Видео и проверка", "Снимаем работу на видео и бесплатно проверяем уровень и состояние остальных жидкостей."),
    ("Документы", "Выдаём документ о выполненной работе и делаем запись в электронной сервисной книжке."),
]


def steps_html():
    return '<ol class="steps">' + "".join(f'<li class="rv"><span class="steps-n mono">{i + 1:02d}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(STEPS)) + "</ol>"


def rating_block():
    r = CFG["rating"]; rv = CFG["reviews"]
    p0 = next(p for p in POINTS if p["slug"] == r["point"])
    stars = icon("star") * 5
    return f"""<div class="rating rv">
 <div class="rating-main"><span class="rating-v">{r['value']}</span><div><span class="stars" role="img" aria-label="5 из 5">{stars}</span><p>{r['source']} · {r['count_text']} · филиал {e(p0['short'])}</p></div></div>
 <p class="muted">Отзывы клиентов публикуются на независимых площадках — читайте их там, где их оставили.</p>
 <div class="rating-l">
  <a class="btn btn-line btn-sm" href="{p0['gis']}/tab/reviews" rel="nofollow noopener">Отзывы в 2ГИС</a>
  <a class="btn btn-line btn-sm" href="{p0['yandex']}reviews/" rel="nofollow noopener">Отзывы в Яндекс Картах</a>
  <a class="btn btn-line btn-sm" href="{p0['google']}" rel="nofollow noopener">Отзывы в Google</a>
 </div>
 <p class="small">Были у нас? <a href="{rv['gis']}" rel="nofollow noopener">Оставьте отзыв в 2ГИС</a>, <a href="{rv['google']}" rel="nofollow noopener">Google</a> или <a href="{rv['yandex']}" rel="nofollow noopener">Яндексе</a> — это помогает другим водителям.</p>
</div>"""


def cta_band(title="Узнайте точную стоимость для вашего автомобиля", qs=""):
    return f"""<section class="cta" data-deco="6" data-splash>{wave_bg()}<div class="wrap cta-in rv">
 <p class="kicker">Связь с администратором</p>
 <h2 class="disp disp-m">{e(title)}</h2>
 <p class="lead">Назовите марку, модель и год или пришлите VIN — подберём масло и назовём стоимость.</p>
 <div class="btns">{call_btn("btn btn-y btn-lg", "cta", PHONE)}{wa_btn("btn btn-wa btn-lg", "cta")}{calc_btn("btn btn-line btn-lg", qs, "cta")}</div>
</div></section>"""


# ---------- Модуль «Мой автомобиль» ----------
def calc_data():
    brands = []
    for b in BRANDS_ALL:
        brands.append({"s": b["slug"], "n": b["name"], "g": b["group"],
                       "m": [{"id": m["id"], "n": m["name"], "e": m["spec"]} for m in b.get("models", [])]})
    svcs = [{"s": s["slug"], "n": s["name"], "c": s["category"], "p": s["price_text"], "note": s.get("note", "")}
            for s in SERVICES if s["slug"] not in ("podbor", "yurlica")]
    br = [{"s": p["slug"], "n": p["short"]} for p in POINTS]
    return {"brands": brands, "services": svcs, "branches": br, "wa": CFG["whatsapp"], "tel": TEL}


def calc_module(h="h2", title="Мой автомобиль", lead=None):
    years = "".join(f'<option value="{y}">{y}</option>' for y in range(int(TODAY[:4]), 2004, -1))
    cn = "".join(f'<option value="{b["slug"]}">{b["name"]}</option>' for b in BRANDS)
    ot = "".join(f'<option value="{b["slug"]}">{b["name"]}</option>' for b in OTHER)
    sv = ""
    for c in CATS:
        items = [s for s in SERVICES if s["category"] == c["id"] and s["slug"] not in ("podbor", "yurlica")]
        sv += f'<optgroup label="{e(c["name"])}">' + "".join(f'<option value="{s["slug"]}">{e(s["name"])}</option>' for s in items) + "</optgroup>"
    br = "".join(f'<option value="{p["slug"]}">{e(p["short"])}</option>' for p in POINTS)
    lead = lead or "Выберите автомобиль и услугу — покажем цену работы по прайсу и подготовим запрос администратору. Точный подбор масла и итог — после проверки по VIN."
    return f"""<div class="calc rv" id="calc">
 <div class="calc-h"><p class="kicker">Подбор обслуживания</p><{h}>{e(title)}</{h}><p>{e(lead)}</p></div>
 <form class="calc-f" id="calc-form" novalidate>
  <div class="seg" role="tablist" aria-label="Способ подбора">
   <button type="button" role="tab" aria-selected="true" data-mode="car">По марке и модели</button>
   <button type="button" role="tab" aria-selected="false" data-mode="vin">По VIN</button>
  </div>
  <div class="fgrid" data-pane="car">
   <label class="fld"><span><i class="mono">01</i> Марка</span><select name="brand" required><option value="">Выберите марку</option><optgroup label="Китайские автомобили">{cn}</optgroup><optgroup label="Другие марки">{ot}</optgroup><option value="other">Другая марка</option></select></label>
   <label class="fld" hidden data-for="brand_other"><span>Марка (вручную)</span><input type="text" name="brand_other" maxlength="40" autocomplete="off" placeholder="Например, Omoda"></label>
   <label class="fld"><span><i class="mono">02</i> Модель</span><select name="model" disabled><option value="">Сначала марка</option></select></label>
   <label class="fld" hidden data-for="model_other"><span>Модель (вручную)</span><input type="text" name="model_other" maxlength="40" autocomplete="off" placeholder="Например, Tiggo 7 Pro"></label>
   <label class="fld"><span><i class="mono">03</i> Год выпуска</span><select name="year"><option value="">Не важно</option>{years}<option value="до 2005">до 2005</option></select></label>
   <label class="fld"><span><i class="mono">04</i> Двигатель <em>если известно</em></span><input type="text" name="engine" maxlength="40" autocomplete="off" list="engines" placeholder="Например, 1.5T"><datalist id="engines"></datalist></label>
  </div>
  <div class="fgrid" data-pane="vin" hidden>
   <label class="fld fld-w"><span>VIN-номер <em>17 символов, есть в техпаспорте</em></span><input type="text" name="vin" maxlength="17" autocomplete="off" spellcheck="false"  placeholder="LVVDB21B0ND000000" pattern="[A-HJ-NPR-Za-hj-npr-z0-9]{{17}}"><small class="fld-e" hidden>VIN состоит из 17 латинских букв и цифр (без I, O, Q)</small></label>
   <p class="small muted fld-w">VIN уходит только администратору в WhatsApp. На сайте он не сохраняется и никуда не передаётся.</p>
  </div>
  <div class="fgrid">
   <label class="fld"><span><i class="mono">05</i> Услуга</span><select name="service" required><option value="">Выберите услугу</option>{sv}</select></label>
   <label class="fld"><span><i class="mono">06</i> Филиал</span><select name="branch"><option value="">Любой удобный</option>{br}</select></label>
  </div>
  <div class="calc-r" aria-live="polite">
   <div class="calc-sum"><p class="mono small">Ваш запрос</p><p class="calc-car" data-out="car">Автомобиль не выбран</p><p class="calc-svc" data-out="svc">Выберите услугу, чтобы увидеть цену работы</p><p class="calc-price" data-out="price"></p><p class="small muted" data-out="note"></p></div>
   <div class="calc-b">
    <a class="btn btn-wa btn-lg" href="{WA}" data-out="wa" rel="noopener">{icon("wa")}<span>Отправить в WhatsApp</span></a>
    <a class="btn btn-y btn-lg" href="tel:{TEL}" data-ev="call" data-place="calc">{icon("phone")}<span>Позвонить администратору</span></a>
   </div>
  </div>
 </form>
 <script type="application/json" id="calc-data">{json.dumps(calc_data(), ensure_ascii=False)}</script>
</div>"""


def brand_cards():
    out = ""
    for b in BRANDS:
        body = b["models"][0]["body"] if b["models"] else "crossover"
        names = ", ".join(m["name"].split(",")[0] for m in b["models"][:4])
        out += f"""<a class="brcard rv" href="/marki/{b['slug']}/">
 <span class="brcard-n">{b['name']}</span>{car_svg(body)}
 <span class="brcard-m">{e(names)}</span><span class="brcard-c mono">{len(b['models'])} модел{'и' if 1 < len(b['models']) < 5 else 'ей'} {icon('arrow')}</span></a>"""
    out += f"""<a class="brcard brcard-o rv" href="/marki/drugie-marki/"><span class="brcard-n">Другие марки</span>{car_svg("sedan")}<span class="brcard-m">{e(OTHER_BRANDS)}</span><span class="brcard-c mono">все марки {icon('arrow')}</span></a>"""
    return f'<div class="brgrid">{out}</div>'


def gallery(items):
    return '<div class="gal">' + "".join(f'<figure class="rv">{pic(n, a, sizes="(min-width: 960px) 33vw, 100vw")}<figcaption>{e(c)}</figcaption></figure>' for n, a, c in items) + "</div>"


EQUIP = [
    ("oborudovanie-zamena-atf", "Установка для замены жидкости в АКПП и бочки с маслами в боксе Motor Oil", "Установка для замены ATF и масла на розлив"),
    ("instrument-maslosbornik", "Маслосборник и набор инструмента в боксе Motor Oil", "Маслосборник и профессиональный инструмент"),
    ("boks-prigorodnaya-yama", "Смотровая яма и магазин масел в филиале на Пригородной, 1/2", "Смотровая яма и магазин в одном помещении"),
]



# ---------- v6: анимации вместо фото ----------
OIL_DEFS = ('<defs><linearGradient id="oilN" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd24d"/><stop offset=".55" stop-color="#f0a406"/><stop offset="1" stop-color="#9a5a00"/></linearGradient>'
            '<linearGradient id="oilO" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a4216"/><stop offset="1" stop-color="#241804"/></linearGradient>'
            '<clipPath id="cpPan"><path d="M150 330h300l-24 62H174z"/></clipPath><clipPath id="cpCan"><rect x="236" y="424" width="128" height="48" rx="8"/></clipPath></defs>')


def engine_scene():
    """Схема замены масла в разрезе: двигатель, поддон, фильтр, воронка, щуп. Шаги переключает data-step (1–4)."""
    wave = "M0 0q25 -8 50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0v80H0z"
    return f"""<svg class="eng" viewBox="60 20 480 470" data-step="1" role="img" aria-label="Схема замены масла: слив, фильтр, заливка, проверка уровня">{OIL_DEFS}
 <g class="eng-grid">{"".join(f'<path d="M{x} 20V490"/>' for x in range(60, 541, 40))}{"".join(f'<path d="M60 {y}H540"/>' for y in range(20, 491, 40))}</g>
 <g class="eng-body">
  <path d="M170 120h260l20 40v170H150V160z"/>
  <path d="M200 120V80h200v40"/>
  <path d="M196 150h48v96h-48zM276 150h48v96h-48zM356 150h48v96h-48z" class="eng-thin"/>
  <g class="pist"><rect x="200" y="176" width="40" height="26" rx="3"/><rect x="280" y="196" width="40" height="26" rx="3"/><rect x="360" y="176" width="40" height="26" rx="3"/>
  <path d="M220 202l40 74M300 222l0 54M380 202l-40 74" class="eng-thin"/></g>
  <circle cx="300" cy="286" r="24" class="eng-thin"/><circle cx="300" cy="286" r="6"/>
  <path class="eng-pan" d="M150 330h300l-24 62H174z"/>
 </g>
 <g clip-path="url(#cpPan)"><g class="lvl lvl-pan"><g transform="translate(140 336)"><path class="oil-old" d="{wave}"/><path class="oil-new" d="{wave}"/></g></g></g>
 <g class="plug"><rect x="290" y="390" width="20" height="10" rx="2"/></g>
 <path class="stream stream-drain" d="M300 402V430"/>
 <g class="can"><rect x="236" y="424" width="128" height="48" rx="8"/><g clip-path="url(#cpCan)"><g class="lvl lvl-can"><g transform="translate(220 428)"><path class="oil-old" d="{wave}"/></g></g></g></g>
 <g class="flt"><g class="flt-in"><rect x="462" y="196" width="50" height="84" rx="10"/><path d="M462 214h50M462 262h50" class="eng-thin"/><path d="M450 238h12" class="eng-thin"/></g></g>
 <g class="fun"><path d="M262 18h76l-28 40v14h-20V58z"/></g>
 <path class="stream stream-fill" d="M300 72V120"/>
 <g class="cap"><rect x="284" y="66" width="32" height="14" rx="3"/></g>
 <g class="dip"><path d="M402 60v150" class="dip-rod"/><circle cx="402" cy="56" r="7"/><path d="M396 190h12M396 200h12" class="dip-m"/></g>
 <g class="ok"><circle cx="402" cy="30" r="16"/><path d="M394 30l6 6 11-12"/></g>
 <g class="rec"><circle cx="96" cy="48" r="6"/><text x="110" y="53">REC</text></g>
 <text class="eng-lbl" x="112" y="470">MOTOR OIL · СХЕМА ЗАМЕНЫ</text>
</svg>"""


FLOW = [
    ("Сливаем старое масло", "Машина на смотровой яме, откручиваем пробку поддона и сливаем всё отработанное масло до последней капли."),
    ("Меняем фильтр", "Снимаем старый масляный фильтр и ставим новый, подобранный под ваш двигатель."),
    ("Заливаем новое", "Масло с допуском производителя, объём — по регламенту вашего двигателя. Подбор делаем по VIN."),
    ("Проверяем и снимаем на видео", "Проверяем уровень и подтёки, бесплатно смотрим другие жидкости. Видео работы храним 30 дней."),
]


def flow_block():
    steps = "".join(f'<li class="fl-s" data-s="{i + 1}"><span class="mono">{i + 1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(FLOW))
    return f"""<div class="flow">
 <div class="fl-fig"><div class="fl-sticky">{engine_scene()}<div class="fl-dots" aria-hidden="true">{"".join(f'<i data-s="{i + 1}"></i>' for i in range(len(FLOW)))}</div></div></div>
 <ol class="fl-list">{steps}</ol>
</div>"""


def canister():
    wave = "M0 0q20 -7 40 0t40 0t40 0t40 0t40 0t40 0v200H0z"
    return f"""<svg class="cani" viewBox="0 0 220 280" aria-hidden="true">{OIL_DEFS}
 <clipPath id="cpCani"><path d="M40 60h100l40 40v150a14 14 0 0 1-14 14H54a14 14 0 0 1-14-14z"/></clipPath>
 <g clip-path="url(#cpCani)"><g class="cani-l"><g transform="translate(-20 130)"><path d="{wave}" fill="url(#oilN)"/></g><g transform="translate(-60 122)"><path d="{wave}" fill="url(#oilN)" opacity=".55"/></g></g></g>
 <path class="cani-b" d="M40 60h100l40 40v150a14 14 0 0 1-14 14H54a14 14 0 0 1-14-14z"/>
 <path class="cani-b" d="M60 60V34h36v26M150 60l22-22 16 16-14 14"/>
 <text x="110" y="205" text-anchor="middle" class="cani-t">5W-30</text>
 <path class="cani-b cani-sc" d="M48 120h10M48 160h10M48 200h10"/>
</svg>"""


def wave_bg(cls="wavebg"):
    w = "M0 40q60 -30 120 0t120 0t120 0t120 0t120 0t120 0t120 0t120 0t120 0t120 0t120 0t120 0v60H0z"
    return f'<svg class="{cls}" viewBox="0 0 1440 100" preserveAspectRatio="none" aria-hidden="true"><path class="wv1" d="{w}"/><path class="wv2" d="{w}"/></svg>'


def brand_marquee():
    names = [b["name"] for b in BRANDS] + ["Toyota", "Hyundai", "Kia", "Volkswagen", "Nissan", "Lexus"]
    row = "".join(f'<span class="{"mq-cn" if i < len(BRANDS) else "mq-o"}">{e(n)}</span><i aria-hidden="true">✦</i>' for i, n in enumerate(names))
    return f'<div class="mq" role="group" aria-label="Обслуживаем: {e(", ".join(names))}"><div class="mq-t" aria-hidden="true">{row}{row}</div></div>'


HOME_SVC = ["zamena-masla-v-dvigatele", "zamena-masla-v-akpp", "zamena-masla-v-variatore-cvt", "zamena-masla-v-robote-dct-dsg",
            "zamena-masla-v-mkpp", "zamena-masla-v-mostah-i-razdatke", "zamena-masla-v-mufte-haldex", "zamena-tormoznoj-zhidkosti", "zamena-zhidkosti-gur"]
def svc_rows(slugs=HOME_SVC):
    out = ""
    for i, sl in enumerate(slugs):
        sv = SVC[sl]
        note = f'<small>{e(sv["card_price_note"])}</small>' if sv.get("card_price_note") else ""
        out += (f'<li class="sr rv"><a href="/uslugi/{sl}/"><span class="sr-n mono">{i + 1:02d}</span>'
                f'<span class="sr-t"><b>{e(sv["name"])}</b><em>{e(sv["desc"])}</em></span>'
                f'<span class="sr-p">{e(sv["card_price"])}{note}</span><span class="sr-a">{icon("arrow")}</span></a></li>')
    return f'<div class="srw"><ol class="srs">{out}</ol></div>'


OIL_BRANDS = ["Castrol", "Shell", "Mobil", "Idemitsu", "Liqui Moly", "Bardahl", "Fuchs"]


def oils_block():
    cats = "".join(f'<li class="oil-c rv">{icon(c["icon"])}<b>{e(c["name"])}</b><span>{e(c["desc"])}</span></li>' for c in CATALOG["categories"])
    brands = "".join(f'<span>{e(b)}</span>' for b in OIL_BRANDS)
    return f"""<div class="oils">
 <div class="oils-h rv"><p class="kicker">Магазин масел</p><h2>Масло покупаете у нас — замена в двигателе <span class="y">0 ₸</span></h2>
  <p class="lead">Моторные и трансмиссионные масла, фильтры и жидкости в наличии в магазине на Дюсембекова, 67/8. Есть масла на розлив. Подберём по допуску вашего двигателя.</p>
  <div class="btns">{wa_btn("btn btn-wa btn-lg", "oils", "Здравствуйте! Хочу подобрать масло. Мой автомобиль: ", "Подобрать масло в WhatsApp")}<a class="btn btn-line btn-lg" href="/katalog/">Каталог {icon("arrow")}</a></div>
  <p class="oil-b mono"><i>Бренды в магазине</i>{brands}</p>
  <p class="small muted">Наличие конкретного масла уточняйте у администратора.</p></div>
 <div class="oils-r"><div class="cani-w rv">{canister()}</div><ul class="oil-cs">{cats}</ul></div>
</div>"""


def branch_rows():
    out = ""
    for p in POINTS:
        out += f"""<li class="br rv"><a class="br-no mono" href="/tochki/{p['slug']}/" tabindex="-1" aria-hidden="true">{POINTS.index(p) + 1:02d}</a>
 <div class="br-t"><h3><a href="/tochki/{p['slug']}/" data-ev="branch_select" data-branch="{p['slug']}">{e(p['title'])}</a></h3>{status_el(p)}<p class="muted">{e(p['street'])} · {hours_text(p)}</p></div>
 <div class="br-b">{route_btns(p, "rbtn")}</div></li>"""
    for p in SOON:
        out += f"""<li class="br br-soon rv"><span class="br-no br-no-s mono" aria-hidden="true">скоро</span>
 <div class="br-t"><h3>{e(p['title'])}</h3><p class="status soon"><i class="dot"></i><span>{e(p['soon_text'])}</span></p><p class="muted">{e(p['street'])}</p></div>
 <div class="br-b"><a class="rbtn" href="{p['gis']}" rel="nofollow noopener">{icon("map")}<span>2ГИС</span></a></div></li>"""
    return f'<ul class="brs">{out}</ul>'




# ---------- v7: 3D-машина, лента услуг, шестерёнки ----------
def car_data():
    box = {"l": "Коробка передач", "n": "Коробка: АКПП, вариатор, робот",
           "d": "Меняем масло в автомате, вариаторе CVT и роботе DCT/DSG. Тип коробки и жидкость определяем по VIN.",
           "pr": "АКПП 5 000 / 10 000 ₸ · CVT от 10 000 ₸ · DCT от 8 000 ₸", "u": "/uslugi/#transmission", "c": "/raschet/"}
    def sv(sl, l):
        x = SVC[sl]
        return {"l": l, "n": x["name"], "d": x["desc"], "pr": x["card_price"] + (f' ({x["card_price_note"]})' if x.get("card_price_note") else ""),
                "u": f"/uslugi/{sl}/", "c": f"/raschet/?service={sl}"}
    items = [
        (sv("zamena-masla-v-dvigatele", "Двигатель"), (1.7, 1.02, 0), (1, 0, .55)),
        (box, (0.85, 0.6, 0), (.35, 0, 1)),
        (sv("zamena-zhidkosti-gur", "ГУР"), (1.95, 0.92, 0.5), (1, 0, 1)),
        (sv("zamena-tormoznoj-zhidkosti", "Тормоза"), (1.4, 0.42, 0.98), (.15, 0, 1)),
        (sv("zamena-masla-v-mostah-i-razdatke", "Раздатка"), (0.05, 0.36, 0), (0, 0, 1)),
        (sv("zamena-masla-v-mufte-haldex", "Haldex"), (-0.85, 0.36, 0), (-.45, 0, 1)),
        (sv("zamena-masla-v-mostah-i-razdatke", "Задний мост"), (-1.38, 0.42, 0), (-1, 0, .6)),
    ]
    out = []
    for d, pt, cam in items:
        d = dict(d); d["p"] = pt; d["cam"] = cam
        d["pr"] = re.sub(r"(\d) (\d{3})", "\\1\u00a0\\2", d["pr"]).replace(" ₸", "\u00a0₸")
        d["wa"] = wa_link(f"Здравствуйте! Хочу записаться: {d['n']}. Мой автомобиль: ")
        out.append(d)
    return out


def car_block():
    data = car_data(); d0 = data[0]
    chips = "".join(f'<button type="button" class="car-chip{" on" if i == 0 else ""}" data-i="{i}">{e(x["l"])}</button>' for i, x in enumerate(data))
    return f"""<div class="car3d rv">
 <div class="car-stage" id="car3d">
  <canvas aria-label="3D-модель автомобиля, крутится пальцем или мышью"></canvas>
  <div class="car-pts"></div>
  <div class="car-fb">{car_svg("crossover")}</div>
  <p class="car-hint mono"><span class="car-hand">↔</span> Крутите машину</p>
 </div>
 <div class="car-chips" role="group" aria-label="Узлы автомобиля">{chips}</div>
 <div class="car-card" aria-live="polite">
  <p class="mono car-l">{e(d0["l"])}</p><h3 class="car-n">{e(d0["n"])}</h3><p class="car-d">{e(d0["d"])}</p>
  <p class="car-p">{e(d0["pr"])}</p>
  <div class="btns"><a class="btn btn-y car-wa" href="{e(d0["wa"])}" data-ev="whatsapp" data-place="car" rel="noopener">{icon("wa")}<span>Записаться</span></a><a class="btn btn-line car-u" href="{d0["u"]}">Подробнее {icon("arrow")}</a></div>
 </div>
 <script type="application/json" id="car-data">{json.dumps(data, ensure_ascii=False)}</script>
</div>"""


def bolt(cls=""):
    return (f'<svg class="bolt {cls}" viewBox="-20 -20 40 40" aria-hidden="true"><path d="M17 0L8.5 14.7H-8.5L-17 0L-8.5-14.7H8.5Z"/>'
            '<circle r="7"/><path d="M-4 0H4M0-4V4"/></svg>')


def svc_track():
    cards = ""
    for i, sl in enumerate(HOME_SVC):
        x = SVC[sl]
        note = f'<small>{e(x["card_price_note"])}</small>' if x.get("card_price_note") else ""
        cards += (f'<a class="tk" href="/uslugi/{sl}/"><span class="tk-n mono">{i + 1:02d}</span><span class="tk-ic">{icon(x["icon"])}</span>'
                  f'<b>{e(x["name"])}</b><em>{e(x["desc"])}</em><span class="tk-p">{e(x["card_price"])}{note}</span><span class="tk-a">{icon("arrow")}</span></a>')
    bolts = "".join(bolt(f"b{k}") for k in range(6))
    return f"""<div class="tkw" data-splash>
 <div class="tk-bolts" aria-hidden="true">{bolts}</div>
 <div class="tks" tabindex="0" aria-label="Услуги: листайте влево и вправо">{cards}</div>
 <div class="tk-ctl"><button type="button" class="tk-b" data-d="-1" aria-label="Назад">{icon("arrow")}</button><div class="tk-bar"><i></i></div><button type="button" class="tk-b" data-d="1" aria-label="Вперёд">{icon("arrow")}</button></div>
</div>"""


def deco_gears():
    g = lambda c, k: f'<svg class="dg dg-{k}" viewBox="{c[0] - c[3] - 2} {c[1] - c[3] - 2} {2 * c[3] + 4} {2 * c[3] + 4}"><path fill-rule="evenodd" d="{gear_d(c[0], c[1], c[2], c[3], c[4], c[5])}"/></svg>'
    return f'<div class="deco" aria-hidden="true">{g(G_BIG, "a")}{g(G_MID, "b")}{g(G_SML, "c")}</div>'


# ================= Страницы =================
def build_home():
    p0 = POINTS[0]
    stats = [("0 ₸", "замена в двигателе, если масло куплено у нас"), (CFG["rating"]["value"], f"рейтинг в 2ГИС · {CFG['rating']['count_text']}"),
             ("30 дней", "храним видео каждой работы"), ("7/7", "работаем без выходных")]
    stats_h = "".join(f'<li><b>{v}</b><span>{e(t)}</span></li>' for v, t in stats)
    body = f"""
<section class="hero5" data-deco="1" data-splash>
 <div class="stage" id="stage">
  <svg class="drop-fb" viewBox="0 0 200 260" aria-hidden="true"><defs><radialGradient id="dg" cx="38%" cy="58%" r="70%"><stop offset="0" stop-color="#ffd76a"/><stop offset=".45" stop-color="#d98b07"/><stop offset="1" stop-color="#3a2203"/></radialGradient></defs><path d="M100 18c34 52 62 92 62 132a62 62 0 0 1-124 0c0-40 28-80 62-132z" fill="url(#dg)"/><ellipse cx="78" cy="140" rx="12" ry="26" fill="#fff" opacity=".35"/></svg>
  <canvas id="oil" aria-hidden="true"></canvas>
 </div>
 <div class="wrap hero5-in">
  <p class="kicker">Караганда · {len(POINTS)} филиала · ежедневно</p>
  <h1 class="disp">Профессиональная замена масла в&nbsp;Караганде</h1>
  <div class="hero5-r">
   <p class="hero5-o"><b>Замена масла в двигателе бесплатно</b> при покупке масла у нас. Со своим маслом — 3 000 ₸. Специализация — китайские автомобили.</p>
   <div class="btns">{call_btn("btn btn-y btn-lg", "hero", "Позвонить")}{wa_btn("btn btn-line btn-lg", "hero", "Здравствуйте! Хочу записаться на замену масла.", "Записаться в WhatsApp")}</div>
   <div class="hero5-s">{status_el(p0)}<a class="lnk" href="/raschet/" data-ev="calc_open" data-place="hero">Рассчитать стоимость {icon("arrow")}</a><a class="lnk" href="/tochki/">Выбрать филиал {icon("arrow")}</a></div>
  </div>
 <ul class="stats rv">{stats_h}</ul>
 </div>
</section>

<section class="sec-mq"><p class="wrap kicker">Специализация — китайские автомобили. Обслуживаем и другие марки</p>{brand_marquee()}</section>

<section class="sec sec-car" data-deco="2"><div class="wrap">
 {shead("Что обслуживаем", "Покрутите машину и&nbsp;нажмите на узел", "Двигатель, коробка, ГУР, тормоза, раздатка, Haldex и мосты. Цена работы и запись — сразу.")}
 {car_block()}
</div></section>

<section class="sec sec-flow" data-deco="3"><div class="wrap">
 <p class="kicker">Как мы меняем масло</p>
 <h2 class="statement rv">Так, как задумал производитель: <span class="y">по допуску, по VIN и на видео.</span></h2>
 {flow_block()}
</div></section>

<section class="sec sec-2 sec-tk" id="uslugi" data-deco="4"><div class="wrap">
 {shead("Услуги и цены", "Листайте услуги", "Цены на работы одинаковые во всех филиалах. Масло и фильтры — по прайсу магазина.", action=f'<a class="lnk" href="/uslugi/">Полный прайс {icon("arrow")}</a>')}
</div>{svc_track()}</section>

<section class="sec" data-deco="5"><div class="wrap">{oils_block()}</div></section>

<section class="sec sec-2"><div class="wrap">
 {shead("Филиалы", "Где нас найти", "Телефон и WhatsApp единые для всей сети. Приезжайте без записи или напишите заранее, чтобы не ждать.", action=f'<a class="lnk" href="/tochki/">Все филиалы {icon("arrow")}</a>')}
 {branch_rows()}
</div></section>

<section class="sec"><div class="wrap split split-50">
 <div>{shead("Отзывы", "Нам доверяют")}{rating_block()}</div>
 <div>{shead("Вопросы", "Коротко о главном")}{faq_html(FAQ_ITEMS[:5])}<p><a class="lnk" href="/faq/">Все вопросы {icon("arrow")}</a></p></div>
</div></section>
{cta_band()}
"""
    page("/", "Профессиональная замена масла в Караганде — Motor Oil | бесплатно при покупке масла",
         f"Сеть Motor Oil в Караганде: замена масла в двигателе бесплатно при покупке масла, АКПП, вариатор CVT, робот DCT, Haldex. Подбор по VIN, видео работы. Китайские авто: {BRANDS_CN}.",
         body, schemas=[faq_schema(FAQ_ITEMS[:5])], main_cls="home", lcp=None)


def page_hero(kicker, h1, lead, extra="", img=None, img_alt=""):
    m = ""
    return f"""<section class="ph"><div class="wrap ph-in"><div class="ph-t"><p class="kicker kicker-y">{e(kicker)}</p><h1>{h1}</h1><p class="lead">{lead}</p>{extra}</div>{m}</div></section>"""


def build_services():
    body = page_hero("Motor Oil · Караганда", "Услуги и цены Motor Oil в Караганде",
                     "Цены на работы одинаковые во всех филиалах сети. Работаем ежедневно, без выходных.",
                     f'<div class="btns">{call_btn("btn btn-y", "ph", "Позвонить")}{calc_btn("btn btn-line", "", "ph")}</div>')
    body += f"""<div class="wrap">{cat_tabs("")}</div>
<div class="wrap sec-tight">{services_grouped()}</div>
<section class="sec sec-mist" id="prajs"><div class="wrap narrow">{shead("Прайс", "Цены на работы")}{price_table()}<p class="muted small">Цены по прайсу на {TODAY}.</p></div></section>
{cta_band()}"""
    offers = {"@context": "https://schema.org", "@type": "OfferCatalog", "name": "Цены Motor Oil, Караганда",
              "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}, "description": p} for n, p, _ in price_rows()]}
    page("/uslugi/", "Цены на замену масла в Караганде — Motor Oil",
         "Замена масла в двигателе 3 000 ₸ или бесплатно при покупке масла, вариатор от 10 000 ₸, робот от 8 000 ₸, АКПП от 5 000 ₸, Haldex 10 000 ₸. Motor Oil, Караганда.",
         body, schemas=[offers], crumbs=[("Главная", "/"), ("Услуги и цены", "/uslugi/")])

    for s in [x for x in SERVICES if x.get("page")]:
        steps = "".join(f'<li class="rv"><span class="steps-n mono">{i + 1:02d}</span><div><p>{e(x)}</p></div></li>' for i, x in enumerate(s["steps"]))
        rel = [x for x in SERVICES if x["category"] == s["category"] and x["slug"] != s["slug"]][:3]
        rel_h = f'<section class="sec"><div class="wrap">{shead("Ещё в этой категории", "Похожие услуги")}<div class="sgrid">{"".join(service_card(x) for x in rel)}</div></div></section>' if rel else ""
        chips = "".join(f'<a class="chip" href="/marki/{b["slug"]}/">{b["name"]}</a>' for b in BRANDS) + '<a class="chip" href="/marki/drugie-marki/">Другие марки</a>'
        note = f'<p class="small muted">{e(s["note"])}</p>' if s.get("note") else ""
        pbox = f"""<div class="pbox"><p class="mono small">Цена работы</p><p class="pbox-v">{e(s['price_text'])}</p>{note}
<div class="btns">{call_btn("btn btn-y", "service_page", "Позвонить")}{calc_btn("btn btn-line", f"?service={s['slug']}", "service_page", "Получить расчёт")}</div></div>"""
        body = page_hero("Услуги · " + next(c["name"] for c in CATS if c["id"] == s["category"]), e(s["h1"]), e(s["intro"]), pbox,
                         s.get("img"), s["name"] + " в Motor Oil")
        body += f"""<section class="sec"><div class="wrap split">
 <div>{shead("Процесс", "Как проходит работа")}<ol class="steps">{steps}</ol><p class="lead-s">{e(s['extra'])}</p></div>
 <aside class="aside">{adv_strip()}</aside>
</div></section>
<section class="sec sec-mist"><div class="wrap">{shead("Филиалы", "Где сделать", "Услуга доступна во всех филиалах сети.")}{branches_grid()}</div></section>
<section class="sec"><div class="wrap">{shead("Марки", "Чаще всего обслуживаем")}<p class="chips">{chips}</p></div></section>
{rel_h}
{cta_band(qs=f"?service={s['slug']}")}"""
        svc = {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "serviceType": s["name"],
               "provider": [{"@id": f"{BASE}/tochki/{p['slug']}/#place"} for p in POINTS],
               "areaServed": {"@type": "City", "name": "Караганда"},
               "offers": {"@type": "Offer", "priceCurrency": "KZT", "price": s["price"], "description": s["price_text"]}}
        page(f"/uslugi/{s['slug']}/", f"{s['h1']} — {s['price_text'].split('.')[0]} | Motor Oil",
             s["intro"][:155], body, schemas=[svc],
             crumbs=[("Главная", "/"), ("Услуги и цены", "/uslugi/"), (s["name"], f"/uslugi/{s['slug']}/")])


def model_cards(b):
    out = ""
    for m in b["models"]:
        out += f"""<article class="mcard rv" id="{m['id']}">
 {car_svg(m['body'])}
 <h3>{b['name']} {e(m['name'])}</h3>
 <p class="mono small">{e(m['spec'])}</p>
 {calc_btn("btn btn-line btn-sm", f"?brand={b['slug']}&model={m['id']}", "model_card", "Рассчитать")}
</article>"""
    return f'<div class="mgrid">{out}</div>'


def build_brands():
    other_chips = "".join(f'<span class="chip">{b["name"]}</span>' for b in OTHER)
    body = page_hero("Специализация · Караганда", "Замена масла в китайских автомобилях в Караганде",
                     "Китайские автомобили — наша основная специализация. На каждую машину подбираем масло и жидкости по допуску производителя, коробку определяем по VIN. Обслуживаем и автомобили других марок.",
                     f'<div class="btns">{calc_btn("btn btn-y", "", "ph")}{call_btn("btn btn-line", "ph", "Позвонить")}</div>')
    body += f"""<section class="sec"><div class="wrap">{shead("Марки", "Выберите марку автомобиля")}{brand_cards()}</div></section>
<section class="sec sec-mist"><div class="wrap split split-50"><div>{shead("Не только Китай", "Обслуживаем и другие марки")}<p class="chips">{other_chips}</p><p><a class="lnk" href="/marki/drugie-marki/">Подробнее {icon("arrow")}</a></p></div>
<div>{shead("Почему к нам", "Подход к китайским автомобилям")}{adv_strip()}</div></div></section>
{cta_band()}"""
    page("/marki/", f"Замена масла в китайских авто в Караганде: {BRANDS_CN} | Motor Oil",
         f"Обслуживание китайских автомобилей в Караганде: замена масла в двигателе, вариаторе, роботе DCT и АКПП для {BRANDS_CN}. Обслуживаем и другие марки.",
         body, crumbs=[("Главная", "/"), ("Марки", "/marki/")])

    for b in BRANDS:
        faq_b = [
            (f"Сколько стоит замена масла на {b['name']}?",
             f"Замена масла в двигателе {b['name']} — 3 000 ₸ со своим маслом или бесплатно при покупке масла у нас. Вариатор — от 10 000 ₸, робот DCT — от 8 000 ₸, АКПП — 5 000 ₸ частичная и 10 000 ₸ полная."),
            (f"Какое масло заливаете в {b['name']}?",
             "Подбираем масло по допуску и вязкости, которые указал производитель для вашего двигателя и коробки. Модификацию определяем по VIN."),
            (f"Сохранится ли гарантия на {b['name']}?",
             "Используем масла и фильтры с допуском производителя, выдаём документы и делаем запись в электронной сервисной книжке, видео работы храним 30 дней. Условия гарантии лучше заранее уточнить у вашего дилера."),
        ]
        svc_list = [SVC[x] for x in ("zamena-masla-v-dvigatele", "zamena-masla-v-variatore-cvt", "zamena-masla-v-robote-dct-dsg", "zamena-masla-v-akpp", "zamena-masla-v-mostah-i-razdatke", "zamena-tormoznoj-zhidkosti")]
        others = "".join(f'<a class="chip" href="/marki/{x["slug"]}/">{x["name"]}</a>' for x in BRANDS if x is not b)
        body = page_hero(f"Марки · {b['name']}", f"Замена масла {b['name']} в Караганде",
                         f"Обслуживаем {b['name']} во всех филиалах Motor Oil: моторное масло, вариатор CVT, робот DCT, АКПП, редукторы и тормозная жидкость.",
                         f'<div class="pbox"><p class="mono small">Двигатель</p><p class="pbox-v">бесплатно <small>при покупке масла у нас</small></p><p class="small muted">Со своим маслом — 3 000 ₸</p><div class="btns">{calc_btn("btn btn-y", f"?brand={b["slug"]}", "ph", "Рассчитать для " + b["name"])}{call_btn("btn btn-line", "ph", "Позвонить")}</div></div>')
        body += f"""<section class="sec"><div class="wrap">{shead("Модели", f"Какие {b['name']} чаще всего обслуживаем", "Двигатель и коробка зависят от года и комплектации. Точную модификацию определяем по VIN.")}{model_cards(b)}
<div class="note rv">{icon("gearbox")}<div><h3>На что обратить внимание</h3><p>{e(b['tip'])}</p></div></div></div></section>
<section class="sec sec-mist"><div class="wrap">{shead("Услуги", f"Что делаем для {b['name']}")}<div class="sgrid">{"".join(service_card(s) for s in svc_list)}</div></div></section>
<section class="sec"><div class="wrap split split-50"><div>{shead("Прайс", f"Цены для {b['name']}")}{price_table()}</div><div>{shead("Вопросы", f"Вопросы владельцев {b['name']}")}{faq_html(faq_b)}</div></div></section>
<section class="sec sec-mist"><div class="wrap">{shead("Филиалы", "Где сделать")}{branches_grid()}<p class="chips">Другие марки: {others}<a class="chip" href="/marki/drugie-marki/">Не китайские авто</a></p></div></section>
{cta_band(f"Узнать цену для вашего {b['name']}", f"?brand={b['slug']}")}"""
        page(f"/marki/{b['slug']}/", f"Замена масла {b['name']} в Караганде — вариатор, робот DCT, АКПП | Motor Oil",
             f"Замена масла {b['name']} в Караганде: двигатель бесплатно при покупке масла, CVT от 10 000 ₸, DCT от 8 000 ₸. {', '.join(m['name'] for m in b['models'][:3])}.",
             body, schemas=[faq_schema(faq_b)], crumbs=[("Главная", "/"), ("Марки", "/marki/"), (b["name"], f"/marki/{b['slug']}/")])

    body = page_hero("Марки · все автомобили", "Замена масла для любых марок в Караганде",
                     f"Хотя специализируемся на китайских авто, обслуживаем и другие марки: {e(OTHER_BRANDS)}.",
                     f'<div class="btns">{calc_btn("btn btn-y", "?brand=other", "ph")}{call_btn("btn btn-line", "ph", "Позвонить")}</div>')
    body += f"""<section class="sec"><div class="wrap"><div class="tiles">
<article class="tile rv">{icon("engine")}<h3>Toyota, Lexus, Hyundai, Kia</h3><p>Двигатель, АКПП, вариатор, редукторы полного привода.</p></article>
<article class="tile rv">{icon("dct")}<h3>Volkswagen, Skoda, Audi</h3><p>Двигатель, DSG, муфта Haldex.</p></article>
<article class="tile rv">{icon("cvt")}<h3>Nissan, Subaru, Mitsubishi</h3><p>Вариатор CVT с правильной процедурой проверки уровня.</p></article>
<article class="tile rv">{icon("axle")}<h3>Внедорожники</h3><p>Мосты и раздаточная коробка — 2 000 ₸ за узел.</p></article></div></div></section>
<section class="sec sec-mist"><div class="wrap narrow">{shead("Прайс", "Цены")}{price_table()}</div></section>
<section class="sec"><div class="wrap">{shead("Филиалы", "Где сделать")}{branches_grid()}</div></section>{cta_band()}"""
    page("/marki/drugie-marki/", "Замена масла Toyota, Hyundai, Kia, VW, Nissan в Караганде | Motor Oil",
         f"Замена масла в двигателе, АКПП, вариаторе, DSG и Haldex для {OTHER_BRANDS} в Караганде.",
         body, crumbs=[("Главная", "/"), ("Марки", "/marki/"), ("Другие марки", "/marki/drugie-marki/")])


def build_points():
    body = page_hero("Сеть MOTOR OIL", "Адреса Motor Oil в Караганде",
                     f"{len(POINTS)} филиала замены масла, все работают ежедневно, без выходных. Телефон и WhatsApp для всей сети: <a href=\"tel:{TEL}\" data-ev=\"call\" data-place=\"ph\">{PHONE}</a>.")
    body += f"""<section class="sec"><div class="wrap">{network_map()}{branches_grid()}</div></section>{cta_band()}"""
    lst = {"@context": "https://schema.org", "@type": "ItemList", "name": "Филиалы Motor Oil в Караганде",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/tochki/{p['slug']}/", "name": f"Motor Oil — {p['short']}"} for i, p in enumerate(POINTS)]}
    page("/tochki/", "Адреса пунктов замены масла Motor Oil в Караганде",
         f"Motor Oil в Караганде: " + ", ".join(p["street"].replace("ул. Камали ", "ул. ") for p in POINTS) + f". Ежедневно, {PHONE}.",
         body, schemas=[lst], crumbs=[("Главная", "/"), ("Адреса", "/tochki/")])

    for p in POINTS:
        others = "".join(branch_card(q) for q in POINTS if q is not p)
        extra = f'<p>{e(p["extra"])}</p>' if p.get("extra") else ""
        svcs = "".join(f'<li><a href="/uslugi/{s["slug"]}/">{e(s["short"])}</a><span>{e(s["card_price"])}</span></li>' if s.get("page") else f'<li><span>{e(s["short"])}</span><span>{e(s["card_price"])}</span></li>' for s in SERVICES if s.get("price") is not None)
        img2 = ""
        body = f"""<section class="ph"><div class="wrap ph-in">
 <div class="ph-t"><p class="kicker kicker-y">Филиал · {e(p['short'])}</p><h1>Motor Oil — {e(p['title'])}</h1>
  <p class="lead">Пункт замены масла{' и магазин автомасел' if p.get('shop') else ''} в Караганде. Специализация — китайские автомобили ({BRANDS_CN}), обслуживаем и другие марки.</p>
  {status_el(p, "status status-d")}
  <div class="btns">{call_btn("btn btn-y", "branch_page", "Позвонить")}{wa_btn("btn btn-wa", "branch_page", f"Здравствуйте! Вопрос по филиалу {p['short']}.")}</div>
 </div>
</div></section>
<section class="sec"><div class="wrap split">
 <div><dl class="nap">
  <dt>{icon("pin")}Адрес</dt><dd>{e(p['street'])}, Караганда</dd>
  <dt>{icon("map")}Как найти</dt><dd>{e(p['landmark'])}</dd>
  <dt>{icon("clock")}График</dt><dd>{hours_text(p)}</dd>
  <dt>{icon("phone")}Телефон и WhatsApp</dt><dd><a href="tel:{TEL}" data-ev="call" data-place="nap">{PHONE}</a></dd>
  <dt>{icon("card")}Оплата</dt><dd>наличные, карта, перевод, QR, безнал для юрлиц</dd>
 </dl>{extra}
 <h2 class="h3">Построить маршрут</h2><div class="routes routes-l">{route_btns(p, "btn btn-line")}</div>
 <p class="small"><a href="{p['gis']}" rel="nofollow noopener">Карточка в 2ГИС</a>{f' · <a href="{p["yandex"]}" rel="nofollow noopener">Яндекс Карты</a>' if p.get('yandex') else ''}{f' · <a href="{p["google"]}" rel="nofollow noopener">Google</a>' if p.get('google') else ''}</p>
 </div>
 <aside class="aside"><h2 class="h3">Услуги и цены в филиале</h2><ul class="svl">{svcs}</ul>{calc_btn("btn btn-y", f"?branch={p['slug']}", "branch_page")}{img2}</aside>
</div></section>
<section class="sec sec-mist"><div class="wrap">{shead("Гарантии", "Как мы работаем")}{adv_strip()}</div></section>
<section class="sec"><div class="wrap">{shead("Сеть", "Другие филиалы")}<div class="bgrid">{others}{"".join(soon_card(q) for q in SOON)}</div></div></section>
{cta_band(qs=f"?branch={p['slug']}")}"""
        page(f"/tochki/{p['slug']}/", f"Замена масла на {p['short']}, Караганда — Motor Oil",
             f"Motor Oil, {p['street']}, Караганда. Замена масла в двигателе, CVT, DCT, АКПП. {hours_text(p)}. {PHONE}.",
             body, schemas=[point_schema(p)], og_img=p["img"] + ".jpg",
             crumbs=[("Главная", "/"), ("Адреса", "/tochki/"), (p["short"], f"/tochki/{p['slug']}/")])


def build_calc():
    body = page_hero("Расчёт стоимости", "Рассчитать стоимость обслуживания",
                     "Цена работы по прайсу и готовый запрос администратору — за минуту, без регистрации.")
    body += f"""<section class="sec"><div class="wrap">{calc_module("h2", "Мой автомобиль")}</div></section>
<section class="sec sec-mist"><div class="wrap split split-50"><div>{shead("Прайс", "Цены на работы")}{price_table()}</div>
<div>{shead("Как считаем", "Из чего складывается стоимость")}<ul class="ticks"><li><b>Работа</b> — по прайсу выше, одинаково во всех филиалах.</li><li><b>Масло и фильтр</b> — по прайсу магазина. При покупке моторного масла у нас замена в двигателе бесплатная.</li><li><b>Объём жидкости</b> в вариаторе, роботе и АКПП зависит от модификации — уточняем по VIN.</li><li><b>Своё масло</b> — можно, проверим допуск перед заменой.</li></ul></div></div></section>
{cta_band()}"""
    page("/raschet/", "Расчёт стоимости замены масла — Motor Oil Караганда",
         "Подбор обслуживания по марке, модели или VIN: замена масла в двигателе, АКПП, вариаторе, роботе, мостах. Цены работ и запрос администратору в WhatsApp.",
         body, crumbs=[("Главная", "/"), ("Расчёт стоимости", "/raschet/")])


def build_catalog():
    cats = "".join(f"""<article class="ccard rv"><span class="scard-ic">{icon(c['icon'])}</span><h3>{e(c['name'])}</h3><p>{e(c['desc'])}</p>
{wa_btn("btn btn-line btn-sm", "catalog", f"Здравствуйте! Подскажите наличие: {c['name'].lower()}. Мой автомобиль: ", "Узнать наличие")}</article>""" for c in CATALOG["categories"])
    prods = CATALOG["products"]
    has = bool(prods)
    catname = {c["id"]: c["name"] for c in CATALOG["categories"]}
    def vals(fid):
        if fid == "approval":
            v = sorted({a for x in prods for a in x.get("approvals", [])})
        elif fid == "category":
            v = [c["id"] for c in CATALOG["categories"] if any(x.get("category") == c["id"] for x in prods)]
        else:
            v = sorted({x.get(fid) for x in prods if x.get(fid)})
        return "".join(f'<option value="{e(str(x))}">{e(catname.get(x, str(x)))}</option>' for x in v)
    dis = "" if has else " disabled"
    facets = "".join(f'<label class="fld"><span>{e(f["name"])}</span><select data-facet="{f["id"]}"{dis}><option value="">Все</option>{vals(f["id"]) if has else ""}</select></label>' for f in CATALOG["facets"])
    cards = ""
    for x in prods:
        price = f'{x["price"]:,.0f} ₸'.replace(",", " ") if x.get("price") else "цена по запросу"
        stock = "В наличии" if x.get("in_stock") else ("Под заказ" if x.get("in_stock") is False else "")
        cards += (f'<article class="pcard" data-brand="{e(x.get("brand", ""))}" data-viscosity="{e(x.get("viscosity", ""))}" data-category="{e(x.get("category", ""))}" '
                  f'data-approval="{e("|".join(x.get("approvals", [])))}" data-q="{e((x.get("name", "") + " " + x.get("sku", "")).lower())}">'
                  f'<p class="mono small">{e(catname.get(x.get("category"), ""))}</p><h3>{e(x.get("name", ""))}</h3>'
                  f'<p class="small muted">{e(", ".join(x.get("approvals", [])))}</p><p class="price">{price}</p><p class="small">{stock}</p>'
                  f'{wa_btn("btn btn-line btn-sm", "catalog_item", "Здравствуйте! Интересует: " + x.get("name", ""), "Заказать")}</article>')
    empty = f"""<div class="empty">{icon("can")}<div><h3>Онлайн-витрина готовится</h3><p>{e(CATALOG['note'])} Подберём масло под ваш автомобиль за пару минут.</p>
<div class="btns">{wa_btn("btn btn-wa", "catalog_empty", "Здравствуйте! Хочу узнать наличие и цену. Мой автомобиль: ")}{call_btn("btn btn-y", "catalog_empty", "Позвонить")}</div></div></div>"""
    listing = f'<div class="pgrid">{cards}</div><p class="empty-f small muted" hidden>Ничего не найдено. Измените фильтры или спросите администратора.</p>' if has else empty
    body = page_hero("Магазин автомасел", "Каталог масел, фильтров и жидкостей",
                     "Моторные и трансмиссионные масла, фильтры и технические жидкости для китайских и других автомобилей. Масла на розлив. Подбираем по допуску производителя.",
                     f'<div class="btns">{wa_btn("btn btn-wa", "catalog_ph", "Здравствуйте! Хочу подобрать масло. Мой автомобиль: ", "Подобрать в WhatsApp")}{call_btn("btn btn-line", "catalog_ph", "Позвонить")}</div>',
                     "polki-filtry", "Полки с фильтрами в магазине Motor Oil")
    body += f"""<section class="sec"><div class="wrap">{shead("Категории", "Что есть в магазине")}<div class="cgrid">{cats}</div></div></section>
<section class="sec sec-mist"><div class="wrap">{shead("Подбор", "Фильтр по параметрам")}
<div class="catf" id="catalog"><div class="catf-bar">{facets}<label class="fld"><span>Поиск</span><input type="search" data-facet="q" placeholder="Название или артикул"{dis}></label></div>
{listing}</div>
</div></section>
<section class="sec"><div class="wrap split split-50"><div>{shead("Покупка", "Как купить")}<ul class="ticks">
<li><b>В магазине</b> филиала на Дюсембекова, 67/8 — масла, фильтры, спецжидкости, автохимия.</li>
<li><b>Масла на розлив</b> — нужный объём из бочки.</li>
<li><b>С заменой</b> — при покупке моторного масла работа по замене в двигателе бесплатная.</li>
<li><b>Юрлицам</b> — договор, НДС и безналичный расчёт.</li></ul></div>
<div class="cani-w">{canister()}</div></div></section>
{cta_band("Подберём масло под ваш автомобиль")}"""
    page("/katalog/", "Моторные масла, фильтры и жидкости в Караганде — магазин Motor Oil",
         "Магазин Motor Oil в Караганде: моторные и трансмиссионные масла, масла на розлив, масляные, воздушные и салонные фильтры, технические жидкости. Подбор по допуску.",
         body, crumbs=[("Главная", "/"), ("Каталог", "/katalog/")])


def build_trust():
    branch_photos = [(p["img"], p["img_alt"], p["short"]) for p in POINTS]
    body = page_hero("О сервисе", "Как мы работаем",
                     "Прозрачный процесс, подбор по допускам производителя, видеофиксация и документы. Ниже — реальные фотографии наших филиалов и оборудования.",
                     f'<div class="btns">{call_btn("btn btn-y", "ph", "Позвонить")}{calc_btn("btn btn-line", "", "ph")}</div>',
                     "interer-dyusembekova-67-1v", "Бокс Motor Oil со смотровой ямой и стеллажами масел")
    body += f"""<section class="sec"><div class="wrap">{shead("Преимущества", "Почему выбирают MOTOR OIL")}{adv_strip()}</div></section>
<section class="sec sec-mist"><div class="wrap split"><div>{shead("Процесс", "Как проходит обслуживание")}{steps_html()}</div><div class="split-m">{engine_scene()}</div></div></section>
<section class="sec sec-dark metal"><div class="wrap"><div class="tiles tiles-2">
 <article class="tile tile-d rv">{icon("video")}<h3>Видеофиксация работы</h3><p>Каждую замену снимаем на видео: видно, какое масло залили, какой фильтр поставили и что работа сделана полностью. Запись храним 30 дней и по запросу отправляем владельцу.</p></article>
 <article class="tile tile-d rv">{icon("doc")}<h3>Документы для клиента</h3><p>Выдаём документ о выполненной работе и делаем запись в электронной сервисной книжке. Используем масла и фильтры с допуском производителя. Условия гарантии конкретного автомобиля заранее уточняйте у дилера.</p></article>
</div></div></section>
<section class="sec"><div class="wrap">{shead("Оборудование", "Наше оборудование")}<div class="tiles">
 <article class="tile rv">{icon("tool")}<h3>Смотровые ямы</h3><p>Работаем снизу: видно поддон, пробку и фильтр, проверяем подтёки.</p></article>
 <article class="tile rv">{icon("gearbox")}<h3>Установка для ATF</h3><p>Частичная и полная замена масла в АКПП с контролем уровня.</p></article>
 <article class="tile rv">{icon("drop")}<h3>Маслосборники</h3><p>Отработанное масло сливаем полностью и утилизируем.</p></article>
 <article class="tile rv">{icon("can")}<h3>Масла на розлив</h3><p>Нужный объём из бочки — без лишних литров.</p></article></div></div></section>
<section class="sec sec-mist"><div class="wrap split split-50"><div>{shead("Команда", "Наши мастера")}<p class="lead-s">Мастера MOTOR OIL каждый день обслуживают китайские автомобили: знают, на каких моделях стоит вариатор, а на каких «мокрый» робот 7DCT, и какие жидкости нужны каждой коробке. Обслуживаем и автомобили других марок.</p><p>Перед работой мастер согласует с вами материалы и стоимость, а после — показывает результат.</p></div>
<div>{shead("Отзывы", "Реальные отзывы")}{rating_block()}</div></div></section>
<section class="sec"><div class="wrap">{shead("Филиалы", "Где нас найти")}{branches_grid()}</div></section>
{cta_band()}"""
    page("/kak-my-rabotaem/", "Как мы работаем: подбор по VIN, видео, документы — Motor Oil Караганда",
         "Как проходит замена масла в Motor Oil: подбор по VIN и допускам, видеофиксация работы, документы и запись в сервисной книжке, оборудование и фото филиалов.",
         body, crumbs=[("Главная", "/"), ("Как мы работаем", "/kak-my-rabotaem/")])


def build_faq():
    body = page_hero("Вопросы и ответы", "Вопросы и ответы о замене масла",
                     "Цены, своё масло, гарантия дилера, вариатор и робот, график и адреса.")
    body += f"""<section class="sec"><div class="wrap narrow">{faq_html(FAQ_ITEMS)}</div></section>{cta_band("Не нашли ответ?")}"""
    page("/faq/", "Частые вопросы о замене масла — Motor Oil Караганда",
         "Ответы на вопросы: цена замены масла, своё масло, гарантия дилера, вариатор и робот DCT, юрлица, график и адреса Motor Oil в Караганде.",
         body, schemas=[faq_schema(FAQ_ITEMS)], crumbs=[("Главная", "/"), ("Вопросы", "/faq/")])


def build_404():
    body = f"""<section class="ph"><div class="wrap ph-in"><div class="ph-t"><p class="kicker kicker-y">Ошибка 404</p><h1>Страница не найдена</h1>
<p class="lead">Возможно, адрес изменился. Перейдите на главную или выберите филиал.</p><div class="btns"><a class="btn btn-y" href="/">На главную</a><a class="btn btn-line" href="/tochki/">Филиалы</a>{call_btn("btn btn-line", "404", "Позвонить")}</div></div></div></section>"""
    page("/404.html", "Страница не найдена — Motor Oil", "Страница не найдена.", body)
    PAGES.pop()


def build_static():
    def cp(src, dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copyfile(src, dst)
    css = open(os.path.join(SRC, "assets/style.css"), encoding="utf-8").read()
    if PREVIEW:
        css = css.replace("url(/fonts/", "url(fonts/")
    open(os.path.join(OUT, "style.css"), "w", encoding="utf-8").write(css)
    cp(os.path.join(SRC, "assets/app.js"), os.path.join(OUT, "app.js"))
    cp(os.path.join(SRC, "assets/car3d.js"), os.path.join(OUT, "car3d.js"))
    for f in os.listdir(os.path.join(SRC, "assets/fonts")):
        cp(os.path.join(SRC, "assets/fonts", f), os.path.join(OUT, "fonts", f))
    if os.path.abspath(OUT) != os.path.abspath(ROOT):  # сборка в другую папку: берём фото и файлы подтверждения из репозитория
        for f in os.listdir(os.path.join(ROOT, "img")):
            cp(os.path.join(ROOT, "img", f), os.path.join(OUT, "img", f))
        for f in os.listdir(ROOT):
            if re.match(r"(google[0-9a-f]+|yandex_[0-9a-f]+)\.html$", f) or f == "CNAME":
                cp(os.path.join(ROOT, f), os.path.join(OUT, f))
    open(os.path.join(OUT, "favicon.svg"), "w", encoding="utf-8").write(FAVICON)
    robots = "User-agent: *\nDisallow: /\n" if NOINDEX else f"User-agent: *\nAllow: /\nDisallow: /_src/\n\nSitemap: {BASE}/sitemap.xml\n"
    open(os.path.join(OUT, "robots.txt"), "w").write(robots)
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    open(os.path.join(OUT, "version.json"), "w").write(json.dumps({"v": BUILD}))
    pri = lambda p: "1.0" if p == "/" else ("0.9" if p.count("/") == 3 and (p.startswith("/uslugi/") or p.startswith("/tochki/")) else "0.8")
    sm = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pri(p)}</priority></url>" for p, _ in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    pts = "\n".join(f"- {p['street']}, Караганда — график {hours_text(p)}. {p['landmark']} 2ГИС: {p['gis']} Страница: {BASE}/tochki/{p['slug']}/" for p in POINTS)
    prices = "\n".join(f"- {n}: {p}" for n, p, _ in price_rows())
    faqs = "\n".join(f"- {q} {a}" for q, a in FAQ_ITEMS)
    soon = "\n".join(f"- Скоро: {p['street']} — {p['soon_text'].lower()}." for p in SOON)
    llms = f"""# Motor Oil (MOTOR OIL), Караганда

> Сеть пунктов замены масла, обслуживания трансмиссий и магазин автомасел в Караганде, Казахстан. Специализация — китайские автомобили ({BRANDS_CN}), обслуживают и другие марки. Рейтинг {CFG['rating']['value']} в 2ГИС ({CFG['rating']['count_text']} главного филиала).

Телефон и WhatsApp: {PHONE}. Работаем ежедневно. E-mail: {CFG['email']}.

## Адреса
{pts}
{soon}

## Цены на работы (тенге)
{prices}

## Особенности
- Замена масла в двигателе бесплатно при покупке масла у них; со своим маслом — 3 000 ₸.
- Подбор масла и жидкостей по VIN и допускам производителя.
- Видео каждой работы хранят 30 дней.
- Документ о работе и запись в электронной сервисной книжке.
- Бесплатная проверка жидкостей; работа с юрлицами (НДС, безнал).
- Оплата: наличные, карта, перевод, QR.

## Вопросы и ответы
{faqs}

## Страницы
- Услуги и цены: {BASE}/uslugi/
- Китайские автомобили и марки: {BASE}/marki/
- Филиалы: {BASE}/tochki/
- Расчёт стоимости: {BASE}/raschet/
- Каталог: {BASE}/katalog/
- Как мы работаем: {BASE}/kak-my-rabotaem/
- FAQ: {BASE}/faq/
"""
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(llms)


KK_PRICES = [
    ("Қозғалтқыш майын ауыстыру (майды бізден алсаңыз)", "тегін"),
    ("Қозғалтқыш майын ауыстыру (өз майыңызбен)", "3 000 ₸"),
    ("Вариатор (CVT)", "10 000 ₸ бастап"),
    ("Робот (DCT/DSG)", "8 000 ₸ бастап"),
    ("Автомат қорап (АКПП), жартылай", "5 000 ₸"),
    ("Автомат қорап (АКПП), толық", "10 000 ₸"),
    ("Механикалық қорап (МКПП)", "3 000 ₸"),
    ("Тежегіш сұйықтығы", "10 000 ₸"),
]
KK_FAQ = [
    ("Қарағандыда май ауыстыру қанша тұрады?", "Қозғалтқыш майын бізден алсаңыз, ауыстыру тегін. Өз майыңызбен келсеңіз — 3 000 ₸."),
    ("Алдын ала жазылу керек пе?", f"Жазылусыз келуге болады. Күтпеу үшін WhatsApp-қа жазыңыз: {PHONE}."),
    ("Қытай көліктеріне қызмет көрсетесіздер ме?", f"Иә, бұл біздің негізгі бағытымыз: {BRANDS_CN}. Басқа маркаларға да қызмет көрсетеміз."),
]


def build_kk():
    rows = "".join(f'<tr><td>{e(n)}</td><td class="num">{e(p)}</td></tr>' for n, p in KK_PRICES)
    def hk(p):
        h = p["hours"]
        return f'дс–сб {h["mon_sat"][0]}–{h["mon_sat"][1]}, жс {h["sun"][0]}–{h["sun"][1]}'
    pts = "".join(f"""<li class="br rv"><a class="br-no mono" href="/tochki/{p['slug']}/" tabindex="-1" aria-hidden="true">{POINTS.index(p) + 1:02d}</a>
 <div class="br-t"><h3><a href="/tochki/{p['slug']}/">{e(p['short'].replace('бокс №4', '№4 бокс'))}</a></h3><p class="muted">{hk(p)}</p></div>
 <div class="br-b">{route_btns(p, "rbtn")}</div></li>""" for p in POINTS)
    body = f"""<section class="ph"><div class="wrap ph-in"><div class="ph-t"><p class="kicker">Motor Oil · Қарағанды</p><h1 class="disp">Қарағандыда май ауыстыру</h1>
<p class="lead">Motor Oil — Қарағандыдағы {len(POINTS)} май ауыстыру орны және автомай дүкені. Қозғалтқыш, вариатор, робот және автомат қорап майын ауыстырамыз. Күн сайын жұмыс істейміз.</p>
<p class="hero5-o">Майды бізден алсаңыз, қозғалтқыш майын ауыстыру — <b>тегін</b></p>
<div class="btns">{wa_btn("btn btn-wa btn-lg", "kk", "Сәлеметсіз бе! Май ауыстыруға жазылғым келеді.", "WhatsApp-қа жазу")}{call_btn("btn btn-line btn-lg", "kk")}</div></div></div></section>
<section class="sec"><div class="wrap narrow">{shead("Бағалар", "Бағалар")}<div class="tbl-w"><table class="prices"><thead><tr><th scope="col">Қызмет</th><th scope="col">Бағасы</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>
<section class="sec sec-2"><div class="wrap">{shead("Мекенжайлар", "Мекенжайлар")}<ul class="brs">{pts}</ul></div></section>
<section class="sec"><div class="wrap narrow">{shead("Сұрақтар", "Жиі қойылатын сұрақтар")}{faq_html(KK_FAQ)}</div></section>"""
    page("/kk/", "Қарағандыда май ауыстыру — Motor Oil | май алмастыру",
         f"Қарағандыда май ауыстыру: майды бізден алсаңыз тегін, өз майыңызбен 3 000 ₸. Вариатор, робот, автомат қорап. {len(POINTS)} мекенжай, {PHONE}.",
         body, schemas=[faq_schema(KK_FAQ)], lang="kk")


def build_all():
    build_home(); build_services(); build_brands(); build_points(); build_calc(); build_catalog(); build_trust(); build_faq(); build_kk(); build_404(); build_static()

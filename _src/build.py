# -*- coding: utf-8 -*-
"""Генератор статического сайта MOTOR OIL (GitHub Pages / любой статический хостинг).

Запуск:  python3 _src/build.py <out_dir> [base_url] [--preview]
  out_dir   — куда собрать сайт (для GitHub Pages: корень репозитория, «.»)
  base_url  — адрес сайта для canonical, sitemap и schema.org; если не указан, берётся из _src/config.json
  --preview — тестовая сборка: относительные ссылки, noindex, без автообновления

Данные (филиалы, услуги, марки, каталог, вопросы) лежат в _src/data/*.json, настройки — в _src/config.json.
"""
import os, sys, re, json, shutil, hashlib
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_lib import *  # noqa

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PREVIEW = "--preview" in sys.argv
OUT = args[0] if args else "site"
BASE = (args[1] if len(args) > 1 else CFG["base_url"]).rstrip("/")
NOINDEX = PREVIEW or CFG.get("noindex")


def _h(*paths):
    m = hashlib.md5()
    for p in paths:
        m.update(open(os.path.join(SRC, p), "rb").read())
    return m.hexdigest()[:8]


V_CSS, V_JS, V_CAR = _h("assets/style.css"), _h("assets/app.js"), _h("assets/car3d.js")
BUILD = hashlib.md5((V_CSS + V_JS + _h("build.py", "site_lib.py", "config.json", "data/points.json", "data/services.json",
                                         "data/brands.json", "data/faq.json", "data/catalog.json")).encode()).hexdigest()[:10]
PAGES = []

NAV = [("/uslugi/", "Услуги"), ("/marki/", "Китайские авто"), ("/katalog/", "Масла"),
       ("/tochki/", "Филиалы"), ("/faq/", "Вопросы")]
BOOK = "Здравствуйте! Хочу записаться на замену масла."


def org_ref():
    return {"@type": "Organization", "@id": BASE + "/#org", "name": CFG["brand_name"]}


def point_schema(p):
    addr = {"@type": "PostalAddress", "streetAddress": p["street"], "addressLocality": "Караганда",
            "addressRegion": "Карагандинская область", "addressCountry": "KZ"}
    if p.get("postal"):
        addr["postalCode"] = p["postal"]
    return {
        "@context": "https://schema.org", "@type": ["AutoRepair", "AutoPartsStore"],
        "@id": f"{BASE}/tochki/{p['slug']}/#place", "name": CFG["brand_name"],
        "alternateName": f"MOTOR OIL — {p['short']}",
        "description": f"Пункт замены масла и магазин автомасел Motor Oil в Караганде, {p['street']}. Специализация — китайские автомобили ({BRANDS_CN}), обслуживаем и другие марки.",
        "url": f"{BASE}/tochki/{p['slug']}/", "image": f"{BASE}/img/{p['img']}.jpg",
        "telephone": TEL, "email": CFG["email"], "address": addr,
        "geo": {"@type": "GeoCoordinates", "latitude": p["lat"], "longitude": p["lon"]},
        "hasMap": p["gis"], "openingHoursSpecification": hours_spec(p),
        "priceRange": "2 000–10 000 ₸", "currenciesAccepted": "KZT",
        "paymentAccepted": "Наличные, банковская карта, перевод, QR-код, безналичный расчёт",
        "areaServed": {"@type": "City", "name": "Караганда"}, "parentOrganization": org_ref(),
        "sameAs": [u for u in (p["gis"], p.get("yandex"), p.get("google")) if u],
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": f"{BASE}/uslugi/{s['slug']}/"},
             "priceSpecification": {"@type": "PriceSpecification", "price": s["price"], "priceCurrency": "KZT",
                                    **({"minPrice": s["price"]} if s.get("price_from") else {})}}
            for s in SERVICES if s.get("page")],
    }


def org_schema():
    return {
        "@context": "https://schema.org", "@type": "Organization", "@id": BASE + "/#org",
        "name": CFG["brand_name"], "alternateName": ["MOTOR OIL", "Мотор Ойл", "Моторойл Караганда"],
        "url": BASE + "/", "logo": BASE + "/img/logo.png", "image": BASE + "/img/og-image.jpg",
        "description": f"Сеть пунктов замены масла, обслуживания трансмиссий и магазинов автомасел в Караганде. Специализация — китайские автомобили: {BRANDS_CN}.",
        "telephone": TEL, "email": CFG["email"], "areaServed": {"@type": "City", "name": "Караганда"},
        "knowsAbout": ["замена масла в двигателе", "замена масла в вариаторе CVT", "замена масла в роботе DCT",
                       "замена масла в АКПП", "муфта Haldex", "китайские автомобили"] + [b["name"] for b in BRANDS],
        "contactPoint": {"@type": "ContactPoint", "telephone": TEL, "contactType": "customer service", "availableLanguage": ["ru", "kk"]},
        "subOrganization": [{"@id": f"{BASE}/tochki/{p['slug']}/#place"} for p in POINTS],
        "sameAs": [p["gis"] for p in POINTS] + ["https://yandex.kz/maps/org/181033960981/", "https://g.page/r/CSo-78WEpjbKEBM", CFG["instagram"]],
    }


def website_schema():
    return {"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/",
            "name": "Motor Oil Караганда", "inLanguage": "ru-KZ", "publisher": {"@id": BASE + "/#org"}}


def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def crumbs_schema(trail):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(trail)]}


def faq_items():
    out = []
    for f in FAQ:
        a = f["a"]
        if a == "__HOURS__":
            a = "Работаем ежедневно, без выходных. " + "; ".join(f"{p['short']}: {hours_text(p)}" for p in POINTS) + "."
        out.append((f["q"], a))
    return out


FAQ_ITEMS = faq_items()


# ---------- Каркас страницы ----------
def analytics_head():
    a = CFG["analytics"]
    cfg = {"ga4": a.get("ga4_id", ""), "ym": a.get("yandex_metrika_id", ""), "tz": CFG["timezone_offset_hours"],
           "build": BUILD, "preview": PREVIEW, "car": V_CAR}
    return f"<script>window.MO={json.dumps(cfg)}</script>"


def page(path, title, desc, body, schemas=(), crumbs=None, og_img="og-image.jpg", main_cls="", lead_dark=False, lcp=None, lang="ru"):
    preload = (f'<link rel="preload" as="image" type="image/webp" imagesrcset="/img/{lcp}-640.webp 640w, /img/{lcp}.webp 1100w" imagesizes="100vw" fetchpriority="high">' if lcp else "")
    url = BASE + path
    sc = [org_schema(), website_schema()] if path == "/" else []
    sc += list(schemas)
    if crumbs:
        sc.append(crumbs_schema(crumbs))
    nav = "".join(f'<a href="{u}"{" aria-current=\"page\"" if path.startswith(u) else ""}>{n}</a>' for u, n in NAV)
    bc = ""
    if crumbs:
        bc = ('<nav class="crumbs wrap" aria-label="Хлебные крошки">' + "".join(
            (f'<a href="{u}">{e(n)}</a>' if i < len(crumbs) - 1 else f'<span aria-current="page">{e(n)}</span>')
            for i, (n, u) in enumerate(crumbs)) + "</nav>")
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{u}">' for l, u in (("ru", "/"), ("kk", "/kk/"), ("x-default", "/"))) if path in ("/", "/kk/") else ""
    robots = '<meta name="robots" content="noindex, nofollow">' if NOINDEX else ""
    branches_foot = "".join(f'<li><a href="/tochki/{p["slug"]}/">{e(p["short"])}</a> <span>{hours_text(p)}</span></li>' for p in POINTS)
    branches_foot += "".join(f'<li class="soon">{e(p["short"])} <span>скоро открытие</span></li>' for p in SOON)
    svc_foot = "".join(f'<li><a href="/uslugi/{s["slug"]}/">{e(s["name"])}</a></li>' for s in SERVICES if s.get("page"))
    brand_foot = "".join(f'<li><a href="/marki/{b["slug"]}/">Обслуживание {b["name"]}</a></li>' for b in BRANDS) + '<li><a href="/marki/drugie-marki/">Другие марки</a></li>'
    doc = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{url}">{alt}
<meta property="og:type" content="website">
<meta property="og:locale" content="{"kk_KZ" if lang == "kk" else "ru_KZ"}">
<meta property="og:site_name" content="Motor Oil Караганда">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/img/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0c0c0c">
<meta name="format-detection" content="telephone=no">
<meta name="build" content="{BUILD}">
{f'<meta name="msvalidate.01" content="{CFG["analytics"]["bing_msvalidate"]}">' if path == "/" and CFG["analytics"].get("bing_msvalidate") else ""}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/onest-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="/style.css?v={V_CSS}">
{analytics_head()}
{"".join(ld(s) for s in sc)}
</head>
<body>
{sprite()}
<a class="skip" href="#main">К содержимому</a>
{deco_gears()}<canvas class="splash" aria-hidden="true"></canvas>
<header class="hdr" id="top">
 <div class="wrap hdr-in">
  <a class="logo" href="/">{LOGO}<span class="logo-t"><b>MOTOR OIL</b><small>Караганда</small></span></a>
  <nav class="nav" id="nav" aria-label="Основное меню">{nav}<a class="nav-kk" href="/kk/" lang="kk">Қаз</a>
   <div class="nav-m">{call_btn("btn btn-y btn-lg", "menu")}{wa_btn("btn btn-wa btn-lg", "menu", BOOK, "Записаться в WhatsApp")}</div>
  </nav>
  <div class="hdr-cta">
   <a class="hdr-phone" href="tel:{TEL}" data-ev="call" data-place="header">{icon("phone")}<span>{PHONE}</span></a>
   {wa_btn("btn btn-y btn-sm hide-m", "header", BOOK, "Записаться")}
   <button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="Меню">{icon("menu")}</button>
  </div>
 </div>
</header>
<main id="main" class="{main_cls}">
{bc}
{body}
</main>
<footer class="ftr">
 <div class="wrap ftr-grid">
  <div class="ftr-brand">
   <a class="logo" href="/">{LOGO}<span class="logo-t"><b>MOTOR OIL</b><small>Караганда</small></span></a>
   <p>Сеть пунктов замены масла, обслуживания трансмиссий и магазин автомасел в Караганде. Специализация — китайские автомобили, обслуживаем и другие марки.</p>
   <p class="ftr-c">{call_btn("btn btn-y btn-sm", "footer")}{wa_btn("btn btn-wa btn-sm", "footer")}</p>
   <p class="muted-d">{e(CFG["email"])} · <a href="{CFG["instagram"]}" rel="noopener">Instagram</a></p>
  </div>
  <div><h3 class="ftr-h">Филиалы</h3><ul class="ftr-l">{branches_foot}</ul></div>
  <div><h3 class="ftr-h">Услуги</h3><ul class="ftr-l">{svc_foot}</ul></div>
  <div><h3 class="ftr-h">Марки</h3><ul class="ftr-l">{brand_foot}</ul></div>
 </div>
 <div class="wrap ftr-b"><span>© {TODAY[:4]} Motor Oil, Караганда</span><span>Цены и данные обновлены {TODAY}</span><a href="/kak-my-rabotaem/">О сервисе</a><a href="/faq/">Вопросы и ответы</a><a href="/kk/" lang="kk">Қазақша</a></div>
</footer>
<nav class="dock" aria-label="Быстрые действия">
 <a href="tel:{TEL}" class="dock-call" data-ev="call" data-place="dock">{icon("phone")}<span>Позвонить</span></a>
 <a href="{e(wa_link(BOOK))}" class="dock-wa" data-ev="whatsapp" data-place="dock" rel="noopener">{icon("wa")}<span>Записаться</span></a>
</nav>
<script src="/app.js?v={V_JS}" defer></script>
</body>
</html>
"""
    doc = re.sub(r"\n\s*\n", "\n", doc)
    if PREVIEW:
        doc = relativize(doc, path)
    if path.endswith(".html"):
        fn = os.path.join(OUT, path.strip("/"))
    else:
        d = os.path.join(OUT, path.strip("/"))
        os.makedirs(d, exist_ok=True)
        fn = os.path.join(d, "index.html")
    with open(fn, "w", encoding="utf-8") as f:
        f.write(doc)
    PAGES.append((path, title))


def relativize(doc, path):
    """Для тестовой сборки: /uslugi/ → ../uslugi/index.html, чтобы сайт открывался с любого адреса."""
    depth = 0 if path.endswith(".html") else len([x for x in path.strip("/").split("/") if x])
    pre = "../" * depth or "./"

    def fix(m):
        attr, q, u = m.group(1), m.group(2), m.group(3)
        if u.startswith("//"):
            return m.group(0)
        base, _, frag = u.partition("#")
        base, _, qs = base.partition("?")
        if base.endswith("/"):
            base += "index.html"
        r = pre + base.lstrip("/")
        if qs:
            r += "?" + qs
        if frag:
            r += "#" + frag
        return f"{attr}={q}{r}{q}"

    doc = re.sub(r'(href|src)=(["\'])(/[^"\']*)\2', fix, doc)
    doc = re.sub(r'(srcset|imagesrcset)="([^"]+)"', lambda m: m.group(1) + '="' + re.sub(r"(^|, )/", lambda k: k.group(1) + pre, m.group(2)) + '"', doc)
    doc = doc.replace("url(/fonts/", "url(" + pre + "fonts/")
    return doc


exec(open(os.path.join(SRC, "pages.py"), encoding="utf-8").read())

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build_all()
    print(len(PAGES), "pages ->", OUT, "| base:", BASE, "| preview" if PREVIEW else "")

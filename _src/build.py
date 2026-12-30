# -*- coding: utf-8 -*-
"""Генератор статического сайта MOTOR OIL. Запуск: python3 build.py <out_dir> [base_url]"""
import json, os, sys, html, datetime, hashlib
_SRC = os.path.dirname(os.path.abspath(__file__))
def _h(*names):
    m = hashlib.md5()
    for n in names: m.update(open(os.path.join(_SRC, n), "rb").read())
    return m.hexdigest()[:8]
V_CSS, V_JS, V_PY = _h("style.css"), _h("app.js"), _h("build.py")
BUILD = hashlib.md5((V_CSS + V_JS + V_PY).encode()).hexdigest()[:10]

OUT = sys.argv[1] if len(sys.argv) > 1 else "site"
BASE = (sys.argv[2] if len(sys.argv) > 2 else "https://motoroil-krg.github.io").rstrip("/")
TODAY = datetime.date.today().isoformat()

PHONE_DISPLAY = "+7 747 151 15 63"
PHONE_TEL = "+77471511563"
WA = "https://wa.me/77471511563"
EMAIL = "motoroil_krg@mail.ru"
REVIEW_GOOGLE = "https://g.page/r/CSo-78WEpjbKEBM/review"
REVIEW_YANDEX = "https://yandex.kz/maps/org/181033960981/reviews/?add-review=true"
# График по точкам (эталон — 2ГИС, подтвердил владелец 15.12.2026)
def hours(wd_from, wd_to, su_from, su_to):
    t = lambda x: x.lstrip("0")
    text = f"пн–сб {t(wd_from)}–{wd_to}, вс {su_from}–{su_to}"
    spec = [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": wd_from, "closes": wd_to},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": su_from, "closes": su_to},
    ]
    return text, spec
H_MAIN = hours("09:00", "20:00", "10:00", "19:00")
H_SMALL = hours("09:00", "18:00", "10:00", "18:00")
H_PRIG = hours("10:00", "19:00", "10:00", "18:00")
HOURS_TEXT = "ежедневно, без выходных (график у каждой точки свой)"
BRANDS_CN = "Jetour, Chery, Haval, Geely, Changan, Exeed"

# ---------- Точки (эталон — 2ГИС) ----------
POINTS = [
    dict(slug="dyusembekova-67-8", short="Дюсембекова, 67/8", title="Дюсембекова, 67/8 (главная точка)",
         street="ул. Камали Дюсембекова, 67/8", postal="100022", lat=49.781532, lon=73.127417,
         landmark="Микрорайон Орбита, рядом с фитнес-клубом «Орбита». Главная точка сети: замена масла и магазин автомасел.",
         extra="Здесь же магазин: моторные и трансмиссионные масла, масла на розлив, фильтры, спецжидкости, автохимия и автокосметика.",
         gis="https://2gis.kz/karaganda/firm/70000001047994150",
         yandex="https://yandex.kz/maps/org/181033960981/", google="https://g.page/r/CSo-78WEpjbKEBM",
         main=True, img="vyveska-motor-oil", hours=H_MAIN),
    dict(slug="dyusembekova-67-1v", short="Дюсембекова, 67/1в", title="Дюсембекова, 67/1в",
         street="ул. Камали Дюсембекова, 67/1в", postal="100022", lat=49.781678, lon=73.126951,
         landmark="Микрорайон Орбита, в соседнем здании с главной точкой 67/8.",
         extra="", gis="https://2gis.kz/karaganda/firm/70000001062457449",
         yandex="https://yandex.kz/maps/org/239384853867/", google=None, img="interer-yama-zamena-masla", hours=H_SMALL),
    dict(slug="dyusembekova-67-6", short="Дюсембекова, 67/6 (бокс №4)", title="Дюсембекова, 67/6, бокс №4",
         street="ул. Камали Дюсембекова, 67/6, бокс 4", postal="100022", lat=49.781986, lon=73.126248,
         landmark="Микрорайон Орбита. Ищите бокс №4 с вывеской Castrol / Motor Oil.",
         extra="", gis="https://2gis.kz/karaganda/firm/70000001111674160",
         yandex="https://yandex.kz/maps/org/120317920574/", google=None, img="boks-4-dyusembekova-67-6", hours=H_SMALL),
    dict(slug="prigorodnaya-1-2", short="Пригородная, 1/2", title="Пригородная, 1/2",
         street="ул. Пригородная, 1/2", postal=None, lat=49.823056, lon=73.11875,
         landmark="Северо-восток города, ул. Пригородная. Из наших точек эта ближе всего к Майкудуку, Пришахтинску и Новому городу.",
         extra="", gis="https://2gis.kz/karaganda/firm/70000001117208517",
         yandex="https://yandex.kz/maps/org/88023532499/", google="https://g.page/r/Cf5da74iur7jEBM", img="filtry-v-nalichii", hours=H_PRIG),
]
SOON = dict(slug="bukhar-zhyrau-80-2", short="Бухар-жырау, 80/2", street="пр. Бухар-жырау, 80/2",
            lat=49.791757, lon=73.098834, gis="https://2gis.kz/karaganda/firm/70000001120214699",
            when="середина января 2027")

# ---------- Услуги и цены (эталон — 2ГИС) ----------
SERVICES = [
    dict(slug="zamena-masla-v-dvigatele", name="Замена масла в двигателе", short="Двигатель", price=3000, frm=False,
         price_text="3 000 ₸ со своим маслом. Бесплатно, если масло куплено у нас",
         note="В стоимость входят работа и масляный фильтр (по прайсу 2ГИС)."),
    dict(slug="zamena-masla-v-variatore-cvt", name="Замена масла в вариаторе (CVT)", short="Вариатор CVT", price=10000, frm=True,
         price_text="от 10 000 ₸"),
    dict(slug="zamena-masla-v-robote-dct-dsg", name="Замена масла в роботе (DCT/DSG)", short="Робот DCT/DSG", price=8000, frm=True,
         price_text="от 8 000 ₸"),
    dict(slug="zamena-masla-v-akpp", name="Замена масла в АКПП", short="АКПП", price=5000, frm=False,
         price_text="частичная 5 000 ₸, полная 10 000 ₸"),
    dict(slug="zamena-masla-v-mufte-haldex", name="Замена масла в муфте Haldex", short="Муфта Haldex", price=10000, frm=False,
         price_text="10 000 ₸"),
    dict(slug="zamena-tormoznoj-zhidkosti", name="Замена тормозной жидкости", short="Тормозная жидкость", price=10000, frm=False,
         price_text="10 000 ₸"),
    dict(slug="zamena-masla-v-mostah-i-razdatke", name="Замена масла в мостах и раздатке", short="Мосты и раздатка", price=2000, frm=False,
         price_text="2 000 ₸"),
    dict(slug="zamena-masla-v-mkpp", name="Замена масла в МКПП", short="МКПП", price=3000, frm=False,
         price_text="3 000 ₸"),
    dict(slug="zamena-zhidkosti-gur", name="Замена жидкости ГУР", short="ГУР", price=3000, frm=False,
         price_text="3 000 ₸"),
]
CARD_PRICE = {"zamena-masla-v-dvigatele": "0 ₸ / 3 000 ₸", "zamena-masla-v-variatore-cvt": "от 10 000 ₸", "zamena-masla-v-robote-dct-dsg": "от 8 000 ₸",
    "zamena-masla-v-akpp": "от 5 000 ₸", "zamena-masla-v-mufte-haldex": "10 000 ₸", "zamena-tormoznoj-zhidkosti": "10 000 ₸", "zamena-masla-v-mostah-i-razdatke": "2 000 ₸",
    "zamena-masla-v-mkpp": "3 000 ₸", "zamena-zhidkosti-gur": "3 000 ₸"}
PRICE_ROWS = [
    ("Замена масла в двигателе (со своим маслом)", "3 000 ₸", "zamena-masla-v-dvigatele"),
    ("Замена масла в двигателе при покупке масла у нас", "бесплатно", "zamena-masla-v-dvigatele"),
    ("Вариатор (CVT)", "от 10 000 ₸", "zamena-masla-v-variatore-cvt"),
    ("Робот (DCT/DSG)", "от 8 000 ₸", "zamena-masla-v-robote-dct-dsg"),
    ("АКПП, частичная замена", "5 000 ₸", "zamena-masla-v-akpp"),
    ("АКПП, полная замена", "10 000 ₸", "zamena-masla-v-akpp"),
    ("МКПП", "3 000 ₸", "zamena-masla-v-mkpp"),
    ("ГУР", "3 000 ₸", "zamena-zhidkosti-gur"),
    ("Муфта Haldex", "10 000 ₸", "zamena-masla-v-mufte-haldex"),
    ("Тормозная жидкость", "10 000 ₸", "zamena-tormoznoj-zhidkosti"),
    ("Мосты, раздаточная коробка (за узел)", "2 000 ₸", "zamena-masla-v-mostah-i-razdatke"),
    ("Проверка уровня и состояния жидкостей", "бесплатно", None),
]

# ---------- Марки ----------
BRANDS = [
    dict(slug="chery", name="Chery", models=[
        ("Tiggo 2 Pro", "1.5, вариатор CVT"),
        ("Tiggo 4 Pro", "1.5 / 1.5T, вариатор CVT"),
        ("Tiggo 7 Pro, Tiggo 7 Pro Max", "1.5T с вариатором CVT, 1.6T с роботом 7DCT"),
        ("Tiggo 8 Pro, Tiggo 8 Pro Max", "1.6T / 2.0T, робот 7DCT"),
        ("Arrizo 8", "1.6T, робот 7DCT"),
    ], tip="У Chery с мотором 1.5T часто стоит вариатор, а у 1.6T и 2.0T — «мокрый» робот 7DCT. Это разные жидкости, поэтому коробку определяем по VIN до начала работы."),
    dict(slug="jetour", name="Jetour", models=[
        ("X70, X70 Plus", "1.5T / 1.6T, робот DCT"),
        ("X90 Plus", "1.6T / 2.0T, робот 7DCT"),
        ("Dashing", "1.5T / 1.6T, робот 7DCT"),
        ("Traveller (T2)", "2.0T, робот 7DCT, есть полноприводные версии"),
    ], tip="Jetour построены на агрегатах Chery, поэтому регламент похож. На полноприводном Traveller есть ещё масло в редукторах и муфте подключения задней оси."),
    dict(slug="haval", name="Haval", models=[
        ("Jolion", "1.5T, робот 7DCT"),
        ("H6", "1.5T / 2.0T, робот 7DCT"),
        ("F7, F7x", "1.5T / 2.0T, робот 7DCT"),
        ("Dargo", "2.0T, робот 7DCT, есть полный привод"),
        ("H9", "2.0T, автомат 8AT, полный привод"),
    ], tip="Почти все Haval у нас — с «мокрым» роботом 7DCT. При езде в пробках и зимой масло в нём стареет быстрее, поэтому интервал лучше не растягивать."),
    dict(slug="geely", name="Geely", models=[
        ("Coolray", "1.5T, робот 7DCT"),
        ("Atlas Pro", "1.5T, робот 7DCT"),
        ("Monjaro", "2.0T, автомат 8AT, есть полный привод"),
        ("Tugella", "2.0T, автомат 8AT, полный привод"),
        ("Emgrand", "1.5, вариатор CVT"),
    ], tip="На Monjaro и Tugella классический автомат и муфта полного привода, на Coolray и Atlas Pro — робот 7DCT. Подбираем жидкость под конкретную коробку."),
    dict(slug="changan", name="Changan", models=[
        ("CS35 Plus", "1.4T с роботом 7DCT или 1.6 с автоматом"),
        ("CS55 Plus", "1.5T, робот 7DCT"),
        ("CS75 Plus", "1.5T / 2.0T, автомат"),
        ("UNI-K", "2.0T, автомат 8AT, есть полный привод"),
        ("UNI-V", "1.5T, робот 7DCT"),
    ], tip="У Changan в одной модели может стоять как робот, так и классический автомат — зависит от года и мотора. Уточняем по VIN или по документам."),
    dict(slug="exeed", name="Exeed", models=[
        ("LX", "1.5T с вариатором CVT, 1.6T с роботом 7DCT"),
        ("TXL", "1.6T / 2.0T, робот 7DCT"),
        ("VX", "2.0T, робот 7DCT"),
        ("RX", "2.0T, робот 7DCT"),
    ], tip="Exeed — премиальная линейка Chery, на гарантии у дилера. Мы даём документы и делаем запись в электронной сервисной книжке, чтобы обслуживание у нас подтверждалось."),
]
OTHER_BRANDS = "Toyota, Lexus, Hyundai, Kia, Volkswagen, Skoda, Audi, Nissan, Mitsubishi, Subaru, Chevrolet, Lada и другие"

# ---------- FAQ ----------
FAQ = [
    ("Сколько стоит замена масла в двигателе?",
     "3 000 ₸, если вы приезжаете со своим маслом. Если покупаете моторное масло у нас, замена бесплатная."),
    ("Можно приехать со своим маслом и фильтром?",
     "Да. Работа со своим маслом стоит 3 000 ₸. Перед заменой проверим, подходит ли масло по допуску производителя для вашего двигателя, и подскажем, если нет."),
    ("Вы обслуживаете китайские автомобили?",
     f"Да, это наша основная специализация: {BRANDS_CN} и другие китайские марки. Знаем, где у них вариатор, а где робот DCT, и какие жидкости нужны каждой коробке. Обслуживаем и другие марки: {OTHER_BRANDS}."),
    ("Сохранится ли гарантия дилера, если менять масло у вас?",
     "Мы используем масла и фильтры с допуском производителя, выдаём документы о выполненной работе и делаем запись в электронной сервисной книжке. Видео каждой работы храним 30 дней, его можно показать дилеру. Условия конкретной гарантии лучше заранее уточнить у вашего дилера."),
    ("Зачем вы снимаете видео работы?",
     "Чтобы было видно, какое масло залили, какой фильтр поставили и что работа сделана полностью. Видео храним 30 дней и по запросу отправляем владельцу."),
    ("Сколько стоит замена масла в вариаторе и роботе?",
     "Вариатор (CVT) — от 10 000 ₸, робот DCT/DSG — от 8 000 ₸. Итог зависит от объёма и типа жидкости, точную сумму скажем по VIN или по марке и модели."),
    ("Чем частичная замена масла в АКПП отличается от полной?",
     "Частичная (5 000 ₸) — сливаем то, что вытекает из картера, и доливаем свежее, обычно это часть объёма. Полная (10 000 ₸) — заменяем почти всё масло в коробке. Полную советуем при большом пробеге или тёмном масле."),
    ("Как часто менять масло в двигателе?",
     "Ориентируйтесь на регламент производителя. В Караганде много коротких поездок, пробок и морозов, поэтому мы советуем не растягивать интервал и менять масло примерно каждые 7–10 тысяч км или раз в год."),
    ("Как часто менять масло в роботе DCT и вариаторе?",
     "Многие производители пишут «на весь срок службы», но на практике свежее масло продлевает жизнь коробки. Наш ориентир — каждые 40–60 тысяч км, при тяжёлых условиях чаще."),
    ("Нужно ли записываться заранее?",
     f"Можно приехать без записи. Чтобы не ждать, напишите или позвоните в WhatsApp: {PHONE_DISPLAY}."),
    ("Какой график работы?",
     "Работаем ежедневно, без выходных. " + "; ".join(f"{p['short']}: {p['hours'][0]}" for p in POINTS) + "."),
    ("Где вы находитесь?",
     "В Караганде: ул. Камали Дюсембекова, 67/8 (главная, у фитнес-клуба «Орбита»), 67/1в и 67/6 (бокс №4), а также ул. Пригородная, 1/2. В январе 2027 откроется точка на пр. Бухар-жырау, 80/2."),
    ("Работаете с юридическими лицами?",
     "Да, обслуживаем автопарки компаний, работаем с НДС, по договору и безналичному расчёту."),
    ("Какие способы оплаты?",
     "Наличные, банковская карта, перевод, оплата по QR-коду и безналичный расчёт через банк."),
    ("Проверяете ли вы другие жидкости?",
     "Да, при любой замене бесплатно проверяем уровень и состояние остальных жидкостей и говорим, если что-то пора менять."),
]

# ---------- Вспомогательные ----------
e = html.escape

def money(n):
    return f"{n:,}".replace(",", " ") + " ₸"

def org_ref():
    return {"@type": "Organization", "@id": BASE + "/#org", "name": "Motor Oil"}

def point_schema(p):
    addr = {"@type": "PostalAddress", "streetAddress": p["street"], "addressLocality": "Караганда",
            "addressRegion": "Карагандинская область", "addressCountry": "KZ"}
    if p.get("postal"):
        addr["postalCode"] = p["postal"]
    same = [u for u in (p["gis"], p.get("yandex"), p.get("google")) if u]
    return {
        "@context": "https://schema.org",
        "@type": ["AutoRepair", "AutoPartsStore"],
        "@id": f"{BASE}/tochki/{p['slug']}/#place",
        "name": "Motor Oil",
        "alternateName": f"MOTOR OIL — {p['short']}",
        "description": f"Пункт замены масла и магазин автомасел Motor Oil в Караганде, {p['street']}. Специализация — китайские автомобили ({BRANDS_CN}).",
        "url": f"{BASE}/tochki/{p['slug']}/",
        "image": f"{BASE}/img/{p['img']}.jpg",
        "telephone": PHONE_TEL,
        "email": EMAIL,
        "address": addr,
        "geo": {"@type": "GeoCoordinates", "latitude": p["lat"], "longitude": p["lon"]},
        "hasMap": p["gis"],
        "openingHoursSpecification": p["hours"][1],
        "priceRange": "2 000–10 000 ₸",
        "currenciesAccepted": "KZT",
        "paymentAccepted": "Наличные, банковская карта, перевод, QR-код, безналичный расчёт",
        "areaServed": {"@type": "City", "name": "Караганда"},
        "parentOrganization": org_ref(),
        "sameAs": same,
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": f"{BASE}/uslugi/{s['slug']}/"},
             "priceSpecification": {"@type": "PriceSpecification", "price": s["price"], "priceCurrency": "KZT",
                                    **({"minPrice": s["price"]} if s["frm"] else {})}}
            for s in SERVICES
        ],
    }

def org_schema():
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": BASE + "/#org",
        "name": "Motor Oil",
        "alternateName": ["MOTOR OIL", "Мотор Ойл", "Моторойл Караганда"],
        "url": BASE + "/",
        "logo": BASE + "/img/logo.png",
        "image": BASE + "/img/og-image.jpg",
        "description": f"Сеть пунктов замены масла и магазинов автомасел в Караганде. Специализация — китайские автомобили: {BRANDS_CN}.",
        "telephone": PHONE_TEL,
        "email": EMAIL,
        "areaServed": {"@type": "City", "name": "Караганда"},
        "knowsAbout": ["замена масла в двигателе", "замена масла в вариаторе CVT", "замена масла в роботе DCT",
                       "замена масла в АКПП", "муфта Haldex", "китайские автомобили"] + [b["name"] for b in BRANDS],
        "contactPoint": {"@type": "ContactPoint", "telephone": PHONE_TEL, "contactType": "customer service",
                         "availableLanguage": ["ru", "kk"]},
        "subOrganization": [{"@id": f"{BASE}/tochki/{p['slug']}/#place"} for p in POINTS],
        "sameAs": [p["gis"] for p in POINTS] + ["https://yandex.kz/maps/org/181033960981/", "https://g.page/r/CSo-78WEpjbKEBM"],
    }

def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def crumbs_schema(trail):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(trail)]}

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>"

def pic(name, alt, cls="", eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture><source srcset="/img/{name}.webp" type="image/webp">'
            f'<img src="/img/{name}.jpg" alt="{e(alt)}" class="{cls}" {load} decoding="async"></picture>')

NAV = [("/", "Главная"), ("/uslugi/", "Услуги и цены"), ("/marki/", "Марки"), ("/tochki/", "Адреса"), ("/faq/", "Вопросы"), ("/kk/", "Қазақша")]

ALT = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{u}">' for l, u in (("ru", "/"), ("kk", "/kk/"), ("x-default", "/")))

def page(path, title, desc, body, schemas=(), crumbs=None, og_img="og-image.jpg", lang="ru"):
    url = BASE + path
    sc = [org_schema()] if path == "/" else []
    sc += list(schemas)
    if crumbs:
        sc.append(crumbs_schema(crumbs))
    nav = "".join(f'<a href="{u}"{" aria-current=page" if u == path else ""}>{n}</a>' for u, n in NAV)
    bc = ""
    if crumbs:
        bc = '<nav class="crumbs" aria-label="Навигация">' + " › ".join(
            (f'<a href="{u}">{e(n)}</a>' if i < len(crumbs) - 1 else f"<span>{e(n)}</span>") for i, (n, u) in enumerate(crumbs)) + "</nav>"
    doc = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">{ALT if path in ("/", "/kk/") else ""}
<meta property="og:type" content="website">
<meta property="og:locale" content="{'kk_KZ' if lang == 'kk' else 'ru_KZ'}">
<meta property="og:site_name" content="Motor Oil Караганда">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/img/{og_img}">
<meta name="theme-color" content="#05080a">
<meta name="build" content="{BUILD}">
{'<meta name="msvalidate.01" content="A5C91429208600CE5E65E26221DB3336">' if path == "/" else ""}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700;800&family=JetBrains+Mono:wght@500;700&display=swap">
<link rel="stylesheet" href="/style.css?v={V_CSS}">
{"".join(ld(s) for s in sc)}
</head>
<body>
<canvas id="gl" aria-hidden="true"></canvas>
<header class="top">
 <div class="wrap top-in">
  <a class="logo" href="/" aria-label="Motor Oil — на главную"><img src="/favicon.svg" alt="" width="36" height="36"><span>MOTOR&nbsp;OIL<small>Oil change · KRG</small></span></a>
  <nav class="menu">{nav}</nav>
  <a class="btn btn-sm" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
 </div>
</header>
<main>
<div class="wrap">{bc}</div>
{body}
</main>
<footer class="foot">
 <div class="wrap foot-in">
  <div><strong>Motor Oil</strong> — пункты замены масла и магазин автомасел в Караганде.<br>Специализация — китайские автомобили: {BRANDS_CN}.</div>
  <div><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> · <a href="{WA}">WhatsApp</a><br>Главная 67/8: {POINTS[0]["hours"][0]}</div>
  <div>{" · ".join(f'<a href="/tochki/{p["slug"]}/">{e(p["short"])}</a>' for p in POINTS)} · <a href="/kk/">Қазақша</a></div>
  <div class="muted">Обновлено {TODAY}</div>
 </div>
</footer>
<script src="/app.js?v={V_JS}" defer></script>
<div class="callbar"><a href="tel:{PHONE_TEL}">Позвонить</a><a href="{WA}" class="wa">WhatsApp</a></div>
</body>
</html>
"""
    if path.endswith(".html"):
        fn = os.path.join(OUT, path.strip("/"))
    else:
        d = os.path.join(OUT, path.strip("/"))
        os.makedirs(d, exist_ok=True)
        fn = os.path.join(d, "index.html")
    with open(fn, "w", encoding="utf-8") as f:
        f.write(doc)
    PAGES.append((path, title))

PAGES = []

def cta(text="Узнать точную цену для вашей машины"):
    return f"""<section class="cta"><div class="wrap rv"><span class="hud">Связь</span><h2>{e(text)}</h2>
<p>Напишите марку, модель и год или пришлите VIN — подберём масло и скажем стоимость.</p>
<p class="btns"><a class="btn" href="{WA}">Написать в WhatsApp</a> <a class="btn btn-ghost" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p></div></section>"""

def price_table():
    rows = "".join(
        f"<tr><td>{(f'<a href=\"/uslugi/{s}/\">{e(n)}</a>' if s else e(n))}</td><td class='num'>{e(p)}</td></tr>" for n, p, s in PRICE_ROWS)
    return f'<table class="prices"><thead><tr><th>Услуга</th><th>Цена</th></tr></thead><tbody>{rows}</tbody></table>'

def points_cards():
    out = []
    for p in POINTS:
        links = [f'<a href="{p["gis"]}" rel="nofollow">2ГИС</a>']
        if p.get("yandex"):
            links.append(f'<a href="{p["yandex"]}" rel="nofollow">Яндекс Карты</a>')
        gq = f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}"
        links.append(f'<a href="{gq}" rel="nofollow">Google Maps</a>')
        out.append(f"""<article class="card">
<h3><a href="/tochki/{p['slug']}/">{e(p['title'])}</a></h3>
<p>{e(p['street'])}, Караганда</p><p class="muted">{e(p['landmark'])}</p>
<p>{p["hours"][0]}<br><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
<p class="links">{" · ".join(links)}</p></article>""")
    out.append(f"""<article class="card soon"><h3>{e(SOON['short'])} — скоро</h3><p>{e(SOON['street'])}, Караганда</p>
<p class="muted">Открытие — {e(SOON['when'])}.</p><p class="links"><a href="{SOON['gis']}" rel="nofollow">2ГИС</a></p></article>""")
    return '<div class="grid">' + "".join(out) + "</div>"

def faq_html(items):
    return '<div class="faq">' + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items) + "</div>"

TRUST = f"""<ul class="trust">
<li><b>Видео каждой работы</b> храним 30 дней — видно, что залили и что поменяли.</li>
<li><b>Масло и фильтры по допуску</b> производителя, подбираем по VIN.</li>
<li><b>Документы для гарантии</b> и запись в электронной сервисной книжке.</li>
<li><b>Бесплатная проверка</b> уровня и состояния всех жидкостей.</li>
<li><b>Замена бесплатно</b>, если моторное масло куплено у нас.</li>
<li><b>Юрлица</b>: договор, НДС, безналичный расчёт.</li>
</ul>"""

# ================= СТРАНИЦЫ =================
def build_home():
    brands = "".join(f'<a class="chip" href="/marki/{b["slug"]}/">{b["name"]}</a>' for b in BRANDS) + '<a class="chip" href="/marki/drugie-marki/">Другие марки</a>'
    svc = "".join(f'<a href="/uslugi/{s["slug"]}/"><span class="n">{i+1:02d} / SERVICE</span><span class="t">{e(s["name"])}</span><span class="p">{e(CARD_PRICE[s["slug"]])}</span></a>' for i, s in enumerate(SERVICES))
    body = f"""
<section class="hero"><div class="wrap hero-in">
 <div class="rv in">
  <p class="status" id="status"><i class="dot"></i><span>Главная 67/8: {POINTS[0]["hours"][0]}</span></p>
  <h1>Замена масла <span class="grad">в Караганде</span></h1>
  <p class="lead">Сеть из 4 пунктов замены масла Motor Oil и магазин автомасел. Можно приехать без записи и со своим маслом. Специалисты по китайским авто: {BRANDS_CN}. Двигатель, вариатор CVT, робот DCT, АКПП, Haldex.</p>
  <p class="price-hero">Замена масла в двигателе — <b>бесплатно</b> при покупке масла у нас, со своим маслом — <b>3 000 ₸</b></p>
  <p class="btns"><a class="btn" href="{WA}">Написать в WhatsApp</a> <a class="btn btn-ghost" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
 </div>
 <div class="orbit" aria-hidden="true">
  <span class="tag o1">ДВС <b>3 000 ₸</b></span>
  <span class="tag o2">CVT <b>от 10 000 ₸</b></span>
  <span class="tag o3">Видео работы <b>30 дней</b></span>
  <span class="tag o4">2ГИС <b>★ 5,0</b></span>
 </div>
</div><div class="scroll-hint" aria-hidden="true">scroll<i></i></div></section>

<div class="marquee" aria-hidden="true"><div class="mq">{"".join(f"<span>{x}</span>" for x in (["JETOUR","CHERY","HAVAL","GEELY","CHANGAN","EXEED","TOYOTA","HYUNDAI","KIA","VW"]*2))}</div></div>

<section><div class="wrap">
 <div class="stats rv">
  <div class="stat"><b>4</b><span>пункта в Караганде</span></div>
  <div class="stat"><b>5,0</b><span>рейтинг в 2ГИС</span></div>
  <div class="stat"><b>280+</b><span>оценок клиентов</span></div>
  <div class="stat"><b>30</b><span>дней храним видео работы</span></div>
 </div>
</div></section>

<section><div class="wrap rv">
 <span class="hud">Услуги и цены</span>
 <h2>Что меняем</h2>
 <div class="svc">{svc}</div>
</div></section>

<section class="kinetic"><div class="sticky"><div class="wrap">
 <span class="hud">Как мы работаем</span>
 <span class="kw">Подбор <em>по VIN</em></span>
 <span class="kw">Масло <em>по допуску</em></span>
 <span class="kw">Видео <em>каждой работы</em></span>
 <span class="kw">Документы <em>для гарантии</em></span>
 <div class="kbar"></div>
 <p class="kcap">Определяем двигатель и коробку по VIN, заливаем масло с допуском производителя, снимаем работу на видео и храним запись 30 дней, делаем запись в электронной сервисной книжке.</p>
</div></div></section>

<section class="alt"><div class="wrap rv">
 <span class="hud">Гарантии</span>
 <h2>Почему к нам едут</h2>{TRUST}
</div></section>

<section><div class="wrap rv">
 <span class="hud">Прайс</span>
 <h2>Цены на замену масла</h2>
 <p class="muted">Цены одинаковые на всех точках. Точную сумму за вариатор и робот называем по VIN — она зависит от объёма и жидкости.</p>
 {price_table()}
</div></section>

<section class="alt"><div class="wrap rv">
 <span class="hud">Китайские авто</span>
 <h2>Знаем каждую коробку</h2>
 <p class="lead">Знаем, на каких моделях стоит вариатор, а на каких — «мокрый» робот 7DCT, и какие жидкости нужны каждой коробке. Обслуживаем и другие марки.</p>
 <p class="chips">{brands}</p>
</div></section>

<section><div class="wrap rv">
 <span class="hud">Боксы</span>
 <h2>Как у нас</h2>
 <div class="gallery">
  {pic("interer-yama-zamena-masla", "Смотровая яма и стеллажи с маслами в пункте Motor Oil")}
  {pic("boks-4-dyusembekova-67-6", "Бокс №4 Motor Oil на ул. Дюсембекова, 67/6")}
  {pic("filtry-v-nalichii", "Фильтры и масла в наличии в Motor Oil")}
 </div>
</div></section>

<section class="alt"><div class="wrap rv">
 <span class="hud">Адреса</span>
 <h2>4 точки в Караганде</h2>
 {points_cards()}
</div></section>

<section><div class="wrap rv">
 <span class="hud">FAQ</span>
 <h2>Частые вопросы</h2>
 {faq_html(FAQ[:6])}
 <p><a href="/faq/">Все вопросы и ответы →</a></p>
</div></section>

<section class="alt"><div class="wrap rv">
 <span class="hud">Отзывы</span>
 <h2>Оставьте отзыв</h2>
 <p class="muted">Отзывы помогают другим водителям найти нас. Спасибо, что пишете!</p>
 <p class="btns"><a class="btn btn-ghost" href="{REVIEW_GOOGLE}" rel="nofollow">Отзыв в Google</a> <a class="btn btn-ghost" href="{REVIEW_YANDEX}" rel="nofollow">Отзыв в Яндексе</a> <a class="btn btn-ghost" href="{POINTS[0]['gis']}/tab/reviews" rel="nofollow">Отзыв в 2ГИС</a></p>
</div></section>
{cta()}
"""
    page("/", "Замена масла в Караганде — 4 пункта Motor Oil | от 0 ₸",
         f"Пункты замены масла Motor Oil в Караганде: двигатель бесплатно при покупке масла, CVT, DCT, АКПП, Haldex. {BRANDS_CN}. 4 адреса, работаем ежедневно.",
         body, schemas=[faq_schema(FAQ[:6])])

SERVICE_TEXT = {
 "zamena-masla-v-dvigatele": dict(
    h1="Замена масла в двигателе в Караганде",
    intro="Меняем моторное масло и масляный фильтр на всех четырёх точках Motor Oil. Если покупаете масло у нас — работа бесплатная. Со своим маслом — 3 000 ₸.",
    steps=["Определяем двигатель по VIN или документам и подбираем масло по допуску производителя.",
           "Сливаем старое масло, меняем масляный фильтр.",
           "Заливаем новое масло, проверяем уровень и отсутствие подтёков.",
           "Бесплатно проверяем остальные жидкости, делаем запись в электронной сервисной книжке.",
           "Снимаем работу на видео и храним запись 30 дней."],
    extra="В магазине на Дюсембекова, 67/8 всегда в наличии популярные масла и фильтры для китайских автомобилей, есть масла на розлив."),
 "zamena-masla-v-variatore-cvt": dict(
    h1="Замена масла в вариаторе (CVT) в Караганде",
    intro="Вариатор стоит на многих Chery, Exeed LX, Geely Emgrand, а также на Nissan, Toyota, Subaru и других. Он чувствителен к качеству и типу жидкости, поэтому используем только жидкость с допуском производителя. Цена — от 10 000 ₸.",
    steps=["Определяем модель вариатора по VIN.", "Подбираем оригинальную или допущенную жидкость CVT.",
           "Сливаем старую жидкость, при необходимости меняем фильтр и прокладку поддона.",
           "Заливаем новую жидкость и проверяем уровень по технологии производителя (с учётом температуры).", "Делаем видео и документы."],
    extra="Ориентир — каждые 40–60 тысяч км. Если вариатор начал дёргаться, гудеть или проскальзывать, приезжайте на проверку жидкости раньше."),
 "zamena-masla-v-robote-dct-dsg": dict(
    h1="Замена масла в роботе DCT / DSG в Караганде",
    intro="«Мокрые» роботы 6DCT и 7DCT стоят на большинстве Haval, Jetour, Chery с мотором 1.6T и 2.0T, Geely Coolray и Atlas Pro, Changan CS55 Plus и UNI-V, а DSG — на Volkswagen, Skoda и Audi. Цена — от 8 000 ₸.",
    steps=["Определяем тип коробки по VIN: «мокрое» или «сухое» сцепление.", "Подбираем жидкость с допуском производителя.",
           "Меняем масло, при необходимости фильтр.", "Проверяем уровень, делаем видео и документы."],
    extra="Езда в пробках и зимний прогрев ускоряют старение масла в роботе. Наш ориентир — каждые 40–60 тысяч км."),
 "zamena-masla-v-akpp": dict(
    h1="Замена масла в АКПП в Караганде: частичная и полная",
    intro="Частичная замена — 5 000 ₸, полная — 10 000 ₸. Классические автоматы стоят на Geely Monjaro и Tugella, Changan UNI-K и CS75 Plus, Haval H9, Toyota, Hyundai, Kia и многих других.",
    steps=["Проверяем уровень и состояние масла в коробке.", "Подбираем ATF с допуском производителя.",
           "Частичная: сливаем масло из картера и доливаем свежее. Полная: заменяем почти весь объём.", "Проверяем уровень на прогретой коробке, делаем видео и документы."],
    extra="Если масло тёмное или пробег большой, советуем полную замену или несколько частичных подряд."),
 "zamena-masla-v-mufte-haldex": dict(
    h1="Замена масла в муфте Haldex в Караганде",
    intro="Муфта Haldex (и похожие муфты подключения полного привода) стоит на полноприводных Volkswagen, Skoda, Audi, Volvo и ряде китайских кроссоверов. Цена — 10 000 ₸.",
    steps=["Сливаем старое масло из муфты.", "При необходимости чистим фильтр и проверяем насос.", "Заливаем новое масло с нужным допуском.", "Делаем видео и документы."],
    extra="Старое масло в муфте — частая причина того, что полный привод перестаёт подключаться. Ориентир — каждые 40–60 тысяч км."),
 "zamena-tormoznoj-zhidkosti": dict(
    h1="Замена тормозной жидкости в Караганде",
    intro="Тормозная жидкость со временем впитывает влагу и хуже работает при нагреве. Меняем её полностью с прокачкой системы. Цена — 10 000 ₸.",
    steps=["Проверяем состояние жидкости.", "Подбираем жидкость нужного класса (DOT 4 и др.).", "Меняем жидкость с прокачкой всех контуров.", "Проверяем работу тормозов."],
    extra="Обычно тормозную жидкость меняют раз в 2–3 года, точный срок указан в регламенте вашей машины."),
 "zamena-masla-v-mostah-i-razdatke": dict(
    h1="Замена масла в мостах и раздаточной коробке в Караганде",
    intro="Для полноприводных автомобилей и внедорожников меняем трансмиссионное масло в переднем и заднем мостах (редукторах) и раздаточной коробке. Цена — 2 000 ₸ за узел.",
    steps=["Определяем, какие узлы есть у машины.", "Подбираем трансмиссионное масло нужной вязкости и класса.", "Меняем масло в каждом узле.", "Делаем видео и документы."],
    extra="Подходит для Haval H9 и Dargo, Jetour Traveller, Toyota Land Cruiser и Prado, Mitsubishi Pajero и других полноприводных авто."),
 "zamena-masla-v-mkpp": dict(
    h1="Замена масла в МКПП в Караганде",
    intro="Меняем трансмиссионное масло в механической коробке передач. Вязкость и класс подбираем по допуску производителя. Цена — 3 000 ₸.",
    steps=["Определяем модель коробки по VIN или документам.", "Подбираем трансмиссионное масло нужной вязкости и класса.", "Сливаем старое масло и заливаем новое.", "Проверяем уровень, делаем видео и документы."],
    extra="Если передачи стали включаться туже, особенно на холодную, приезжайте проверить уровень и состояние масла."),
 "zamena-zhidkosti-gur": dict(
    h1="Замена жидкости ГУР в Караганде",
    intro="Меняем жидкость в гидроусилителе руля. Тип жидкости подбираем по допуску производителя: разные типы смешивать нельзя. Цена — 3 000 ₸.",
    steps=["Проверяем уровень и состояние жидкости.", "Подбираем жидкость, допущенную для вашей машины.", "Меняем жидкость и удаляем воздух из системы.", "Проверяем уровень и работу руля, делаем видео и документы."],
    extra="Потемневшая жидкость или гул при повороте руля — повод приехать на проверку. На машинах с электроусилителем этой жидкости нет."),
}

def build_services():
    cards = "".join(f'<article class="card"><h3><a href="/uslugi/{s["slug"]}/">{e(s["name"])}</a></h3><p class="big">{e(s["price_text"])}</p></article>' for s in SERVICES)
    body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Караганда</span><h1>Услуги и цены Motor Oil в Караганде</h1>
<p class="lead">Цены одинаковые на всех точках сети. Работаем ежедневно, без выходных.</p>{price_table()}
<p class="muted">Цены по прайсу на {TODAY}. Стоимость вариатора и робота зависит от объёма и типа жидкости — уточним по VIN.</p>
<h2>Все услуги</h2><div class="grid">{cards}</div></div></section>{cta()}"""
    offers = {"@context": "https://schema.org", "@type": "OfferCatalog", "name": "Цены Motor Oil, Караганда",
              "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}, "description": p} for n, p, _ in PRICE_ROWS]}
    page("/uslugi/", "Цены на замену масла в Караганде — Motor Oil",
         "Замена масла в двигателе 3 000 ₸ или бесплатно при покупке масла, вариатор от 10 000 ₸, робот от 8 000 ₸, АКПП от 5 000 ₸, Haldex 10 000 ₸. Motor Oil, Караганда.",
         body, schemas=[offers], crumbs=[("Главная", "/"), ("Услуги и цены", "/uslugi/")])
    for s in SERVICES:
        t = SERVICE_TEXT[s["slug"]]
        steps = "".join(f"<li>{e(x)}</li>" for x in t["steps"])
        rel_brands = "".join(f'<a class="chip" href="/marki/{b["slug"]}/">{b["name"]}</a>' for b in BRANDS)
        body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Караганда</span><h1>{e(t['h1'])}</h1>
<p class="lead">{e(t['intro'])}</p>
<p class="price-hero">Цена: <b>{e(s['price_text'])}</b></p>
{('<p class="muted">' + e(s['note']) + '</p>') if s.get('note') else ''}
<h2>Как проходит работа</h2><ol class="steps">{steps}</ol>
<p>{e(t['extra'])}</p>
<h2>Гарантии</h2>{TRUST}
<h2>Где сделать</h2>{points_cards()}
<h2>Марки, которые чаще всего обслуживаем</h2><p class="chips">{rel_brands}<a class="chip" href="/marki/drugie-marki/">Другие марки</a></p>
</div></section>{cta()}"""
        svc = {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "serviceType": s["name"],
               "provider": [{"@id": f"{BASE}/tochki/{p['slug']}/#place"} for p in POINTS],
               "areaServed": {"@type": "City", "name": "Караганда"},
               "offers": {"@type": "Offer", "priceCurrency": "KZT", "price": s["price"], "description": s["price_text"]}}
        page(f"/uslugi/{s['slug']}/", f"{t['h1']} — {s['price_text'].split('.')[0]} | Motor Oil",
             f"{t['intro'][:150]}", body, schemas=[svc],
             crumbs=[("Главная", "/"), ("Услуги и цены", "/uslugi/"), (s["name"], f"/uslugi/{s['slug']}/")])

def build_brands():
    cards = "".join(f'<article class="card"><h3><a href="/marki/{b["slug"]}/">Замена масла {b["name"]}</a></h3><p>{e(", ".join(m for m, _ in b["models"]))}</p></article>' for b in BRANDS)
    cards += f'<article class="card"><h3><a href="/marki/drugie-marki/">Другие марки</a></h3><p>{e(OTHER_BRANDS)}</p></article>'
    body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Караганда</span><h1>Замена масла в китайских автомобилях в Караганде</h1>
<p class="lead">Китайские автомобили — наша основная специализация. На каждую машину подбираем масло и жидкости по допуску производителя, коробку определяем по VIN.</p>
<div class="grid">{cards}</div></div></section>{cta()}"""
    page("/marki/", f"Замена масла в китайских авто в Караганде: {BRANDS_CN} | Motor Oil",
         f"Обслуживание китайских автомобилей в Караганде: замена масла в двигателе, вариаторе, роботе DCT и АКПП для {BRANDS_CN}.",
         body, crumbs=[("Главная", "/"), ("Марки", "/marki/")])
    for b in BRANDS:
        rows = "".join(f"<tr><td>{b['name']} {e(m)}</td><td>{e(g)}</td></tr>" for m, g in b["models"])
        faq_b = [
            (f"Сколько стоит замена масла на {b['name']}?",
             f"Замена масла в двигателе {b['name']} — 3 000 ₸ со своим маслом или бесплатно при покупке масла у нас. Вариатор — от 10 000 ₸, робот DCT — от 8 000 ₸, АКПП — 5 000 ₸ частичная и 10 000 ₸ полная."),
            (f"Какое масло заливаете в {b['name']}?",
             f"Подбираем масло по допуску и вязкости, которые указал производитель для вашего двигателя и коробки. Модификацию определяем по VIN."),
            (f"Сохранится ли гарантия на {b['name']}?",
             "Используем масла и фильтры с допуском производителя, выдаём документы и делаем запись в электронной сервисной книжке, видео работы храним 30 дней. Условия гарантии лучше заранее уточнить у вашего дилера."),
        ]
        body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Караганда</span><h1>Замена масла {b['name']} в Караганде</h1>
<p class="lead">Обслуживаем {b['name']} на всех точках Motor Oil: моторное масло, вариатор CVT, робот DCT, АКПП, редукторы и тормозная жидкость.</p>
<p class="price-hero">Двигатель — <b>бесплатно</b> при покупке масла у нас, со своим маслом — 3 000 ₸</p>
<h2>Какие {b['name']} чаще всего обслуживаем</h2>
<table class="prices"><thead><tr><th>Модель</th><th>Двигатель и коробка</th></tr></thead><tbody>{rows}</tbody></table>
<p class="muted">Двигатель и коробка зависят от года и комплектации. Точную модификацию определяем по VIN.</p>
<h2>На что обратить внимание</h2><p>{e(b['tip'])}</p>
<h2>Цены для {b['name']}</h2>{price_table()}
<h2>Вопросы владельцев {b['name']}</h2>{faq_html(faq_b)}
<h2>Где сделать</h2>{points_cards()}
</div></section>{cta(f"Узнать цену для вашего {b['name']}")}"""
        page(f"/marki/{b['slug']}/", f"Замена масла {b['name']} в Караганде — вариатор, робот DCT, АКПП | Motor Oil",
             f"Замена масла {b['name']} в Караганде: двигатель бесплатно при покупке масла, CVT от 10 000 ₸, DCT от 8 000 ₸. {', '.join(m for m, _ in b['models'][:3])}.",
             body, schemas=[faq_schema(faq_b)], crumbs=[("Главная", "/"), ("Марки", "/marki/"), (b["name"], f"/marki/{b['slug']}/")])
    body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Караганда</span><h1>Замена масла для любых марок в Караганде</h1>
<p class="lead">Хотя специализируемся на китайских авто, обслуживаем и другие марки: {e(OTHER_BRANDS)}.</p>
<ul class="trust"><li><b>Toyota, Lexus, Hyundai, Kia</b> — двигатель, АКПП, вариатор, редукторы полного привода.</li>
<li><b>Volkswagen, Skoda, Audi</b> — двигатель, DSG, муфта Haldex.</li>
<li><b>Nissan, Subaru, Mitsubishi</b> — вариатор CVT с правильной процедурой проверки уровня.</li>
<li><b>Внедорожники</b> — мосты и раздаточная коробка по 2 000 ₸ за узел.</li></ul>
<h2>Цены</h2>{price_table()}<h2>Где сделать</h2>{points_cards()}</div></section>{cta()}"""
    page("/marki/drugie-marki/", "Замена масла Toyota, Hyundai, Kia, VW, Nissan в Караганде | Motor Oil",
         f"Замена масла в двигателе, АКПП, вариаторе, DSG и Haldex для {OTHER_BRANDS} в Караганде.",
         body, crumbs=[("Главная", "/"), ("Марки", "/marki/"), ("Другие марки", "/marki/drugie-marki/")])

def build_points():
    body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Караганда</span><h1>Адреса Motor Oil в Караганде</h1>
<p class="lead">4 пункта замены масла, все работают ежедневно, без выходных. Телефон и WhatsApp для всех точек: <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
{points_cards()}</div></section>{cta()}"""
    page("/tochki/", "Адреса пунктов замены масла Motor Oil в Караганде",
         f"Motor Oil в Караганде: ул. Дюсембекова 67/8, 67/1в, 67/6 (бокс 4), ул. Пригородная 1/2. Ежедневно, {PHONE_DISPLAY}.",
         body, crumbs=[("Главная", "/"), ("Адреса", "/tochki/")])
    for p in POINTS:
        gq = f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}"
        maps = [f'<a class="btn btn-ghost" href="{p["gis"]}" rel="nofollow">Открыть в 2ГИС</a>',
                (f'<a class="btn btn-ghost" href="{p["yandex"]}" rel="nofollow">Яндекс Карты</a>' if p.get("yandex") else ""),
                f'<a class="btn btn-ghost" href="{gq}" rel="nofollow">Google Maps</a>']
        others = " · ".join(f'<a href="/tochki/{q["slug"]}/">{e(q["short"])}</a>' for q in POINTS if q is not p)
        body = f"""<section><div class="wrap two rv in">
<div><span class="hud">Точка · {e(p['short'])}</span><h1>Motor Oil — {e(p['title'])}</h1>
<p class="lead">Пункт замены масла{' и магазин автомасел' if p.get('main') else ''} в Караганде. Специализация — китайские автомобили: {BRANDS_CN}.</p>
<dl class="nap"><dt>Адрес</dt><dd>{e(p['street'])}, Караганда</dd>
<dt>Как найти</dt><dd>{e(p['landmark'])}</dd>
<dt>Телефон и WhatsApp</dt><dd><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></dd>
<dt>График</dt><dd>{p["hours"][0]}</dd>
<dt>Оплата</dt><dd>наличные, карта, перевод, QR, безнал для юрлиц</dd></dl>
{('<p>' + e(p['extra']) + '</p>') if p['extra'] else ''}
<p class="btns">{''.join(maps)}</p></div>
{pic(p['img'], f"Motor Oil, {p['street']}, Караганда", "rounded")}
</div></section>
<section class="alt"><div class="wrap"><h2>Цены на этой точке</h2>{price_table()}
<h2>Гарантии</h2>{TRUST}<p>Другие адреса: {others}</p></div></section>{cta()}"""
        page(f"/tochki/{p['slug']}/", f"Замена масла на {p['short']}, Караганда — Motor Oil",
             f"Motor Oil, {p['street']}, Караганда. Замена масла в двигателе, CVT, DCT, АКПП. {p["hours"][0]}. {PHONE_DISPLAY}.",
             body, schemas=[point_schema(p)], crumbs=[("Главная", "/"), ("Адреса", "/tochki/"), (p["short"], f"/tochki/{p['slug']}/")])

def build_faq():
    body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Караганда</span><h1>Вопросы и ответы о замене масла</h1>{faq_html(FAQ)}</div></section>{cta("Не нашли ответ?")}"""
    page("/faq/", "Частые вопросы о замене масла — Motor Oil Караганда",
         "Ответы на вопросы: цена замены масла, своё масло, гарантия дилера, вариатор и робот DCT, юрлица, график и адреса Motor Oil в Караганде.",
         body, schemas=[faq_schema(FAQ)], crumbs=[("Главная", "/"), ("Вопросы", "/faq/")])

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
    ("Алдын ала жазылу керек пе?", f"Жазылусыз келуге болады. Күтпеу үшін WhatsApp-қа жазыңыз: {PHONE_DISPLAY}."),
    ("Қытай көліктеріне қызмет көрсетесіздер ме?", f"Иә, бұл біздің негізгі бағытымыз: {BRANDS_CN}. Басқа маркаларға да қызмет көрсетеміз."),
]

def build_kk():
    rows = "".join(f"<tr><td>{e(n)}</td><td class='num'>{e(p)}</td></tr>" for n, p in KK_PRICES)
    pts = "".join(f"""<article class="card"><h3><a href="/tochki/{p['slug']}/">{e(p['short'].replace('бокс №4', '№4 бокс'))}</a></h3>
<p>Дс–сб {p['hours'][1][0]['opens']}–{p['hours'][1][0]['closes']}, жс {p['hours'][1][1]['opens']}–{p['hours'][1][1]['closes']}</p>
<p class="links"><a href="{p['gis']}" rel="nofollow">2ГИС</a></p></article>""" for p in POINTS)
    body = f"""<section><div class="wrap rv in"><span class="hud">Motor Oil · Қарағанды</span><h1>Қарағандыда май ауыстыру</h1>
<p class="lead">Motor Oil — Қарағандыдағы 4 май ауыстыру орны және автомай дүкені. Қозғалтқыш, вариатор, робот және автомат қорап майын ауыстырамыз. Күн сайын жұмыс істейміз.</p>
<p class="price-hero">Майды бізден алсаңыз, қозғалтқыш майын ауыстыру — <b>тегін</b></p>
<p class="btns"><a class="btn" href="{WA}">WhatsApp-қа жазу</a> <a class="btn btn-ghost" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
<h2>Бағалар</h2><table class="prices"><thead><tr><th>Қызмет</th><th>Бағасы</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Мекенжайлар</h2><div class="grid">{pts}</div>
<h2>Жиі қойылатын сұрақтар</h2>{faq_html(KK_FAQ)}</div></section>"""
    page("/kk/", "Қарағандыда май ауыстыру — Motor Oil | май алмастыру",
         f"Қарағандыда май ауыстыру: майды бізден алсаңыз тегін, өз майыңызбен 3 000 ₸. Вариатор, робот, автомат қорап. 4 мекенжай, {PHONE_DISPLAY}.",
         body, schemas=[faq_schema(KK_FAQ)], lang="kk")

def build_static():
    css = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css"), encoding="utf-8").read()
    open(os.path.join(OUT, "style.css"), "w", encoding="utf-8").write(css)
    open(os.path.join(OUT, "favicon.svg"), "w", encoding="utf-8").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0b7a3e"/>'
        '<path d="M32 10c6 9 13 17 13 25a13 13 0 0 1-26 0c0-8 7-16 13-25z" fill="#f6c000"/>'
        '<text x="32" y="44" font-family="Arial,sans-serif" font-size="15" font-weight="700" text-anchor="middle" fill="#0b3d20">MO</text></svg>')
    open(os.path.join(OUT, "app.js"), "w", encoding="utf-8").write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.js"), encoding="utf-8").read())
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    open(os.path.join(OUT, "version.json"), "w").write(json.dumps({"v": BUILD}))
    sm = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p, _ in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    pts = "\n".join(f"- {p['street']}, Караганда — график {p['hours'][0]}. {p['landmark']} 2ГИС: {p['gis']} Страница: {BASE}/tochki/{p['slug']}/" for p in POINTS)
    prices = "\n".join(f"- {n}: {p}" for n, p, _ in PRICE_ROWS)
    faqs = "\n".join(f"- {q} {a}" for q, a in FAQ)
    llms = f"""# Motor Oil (MOTOR OIL), Караганда

> Сеть пунктов замены масла и магазин автомасел в Караганде, Казахстан. Специализация — китайские автомобили ({BRANDS_CN}), обслуживают и другие марки. Рейтинг 5,0 в 2ГИС (более 280 оценок).

Телефон и WhatsApp: {PHONE_DISPLAY}. Работаем ежедневно. E-mail: {EMAIL}.

## Адреса
{pts}
- Скоро: {SOON['street']}, открытие {SOON['when']}.

## Цены (тенге)
{prices}

## Особенности
- Видео каждой работы хранят 30 дней.
- Масло и фильтры по допуску производителя, подбор по VIN.
- Документы для гарантии дилера и запись в электронной сервисной книжке.
- Бесплатная проверка жидкостей; работа с юрлицами (НДС, безнал).
- Оплата: наличные, карта, перевод, QR.

## Вопросы и ответы
{faqs}

## Страницы
- Услуги и цены: {BASE}/uslugi/
- Марки: {BASE}/marki/
- Адреса: {BASE}/tochki/
- FAQ: {BASE}/faq/
"""
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(llms)

def build_404():
    body = """<section><div class="wrap"><h1>Страница не найдена</h1><p>Перейдите на <a href="/">главную</a> или посмотрите <a href="/tochki/">адреса</a>.</p></div></section>"""
    page("/404.html", "Страница не найдена — Motor Oil", "Страница не найдена.", body)
    PAGES.pop()

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build_home(); build_services(); build_brands(); build_points(); build_faq(); build_kk(); build_404(); build_static()
    print(len(PAGES), "pages ->", OUT)

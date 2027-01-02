# -*- coding: utf-8 -*-
"""Общие части генератора сайта MOTOR OIL: данные, иконки, разметка страниц."""
import json, os, re, html, hashlib, datetime

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
e = html.escape


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return json.load(f)


CFG = load("config.json")
POINTS_ALL = load("data/points.json")["points"]
POINTS = [p for p in POINTS_ALL if p["status"] == "open"]
SOON = [p for p in POINTS_ALL if p["status"] == "soon"]
_S = load("data/services.json")
CATS, SERVICES = _S["categories"], _S["services"]
SVC = {s["slug"]: s for s in SERVICES}
_B = load("data/brands.json")
BRANDS_ALL = _B["brands"]
BRANDS = [b for b in BRANDS_ALL if b["group"] == "cn"]
OTHER = [b for b in BRANDS_ALL if b["group"] == "other"]
FAQ = load("data/faq.json")
CATALOG = load("data/catalog.json")
IMG = load("data/images.json")

PHONE, TEL = CFG["phone_display"].replace(" ", "\u00a0"), CFG["phone_tel"]
WA = "https://wa.me/" + CFG["whatsapp"]
BRANDS_CN = ", ".join(b["name"] for b in BRANDS)
OTHER_BRANDS = ", ".join(b["name"] for b in OTHER) + " и другие"
TODAY = datetime.date.today().isoformat()


def h2m(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def hours_text(p):
    h = p["hours"]
    t = lambda x: x.lstrip("0")
    return f"пн–сб {t(h['mon_sat'][0])}–{h['mon_sat'][1]}, вс {t(h['sun'][0])}–{h['sun'][1]}"


def hours_data(p):
    h = p["hours"]
    return ",".join(str(h2m(x)) for x in (h["mon_sat"] + h["sun"]))


def hours_spec(p):
    h = p["hours"]
    return [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
         "opens": h["mon_sat"][0], "closes": h["mon_sat"][1]},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": h["sun"][0], "closes": h["sun"][1]},
    ]


def routes(p):
    lat, lon = p["lat"], p["lon"]
    return [
        ("2ГИС", f"https://2gis.kz/karaganda/directions/points/%7C{lon}%2C{lat}%3B{p['gis'].rstrip('/').split('/')[-1]}", "2gis"),
        ("Яндекс Карты", f"https://yandex.kz/maps/?rtext=~{lat},{lon}&rtt=auto", "yandex"),
        ("Google Maps", f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}", "google"),
    ]


# ---------- Иконки (stroke 24×24) ----------
ICONS = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "wa": '<path fill="currentColor" stroke="none" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.4-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35zM12.05 21.5a9.4 9.4 0 0 1-4.8-1.31l-.34-.2-3.57.93.95-3.48-.22-.36a9.4 9.4 0 0 1-1.45-5.02c0-5.2 4.24-9.44 9.45-9.44a9.4 9.4 0 0 1 9.44 9.45c0 5.21-4.24 9.44-9.45 9.44zm8.04-17.48A11.32 11.32 0 0 0 12.04.7C5.77.7.66 5.8.66 12.08c0 2 .52 3.96 1.52 5.69L.57 23.7l6.07-1.6a11.36 11.36 0 0 0 5.4 1.38c6.27 0 11.38-5.1 11.38-11.38 0-3.04-1.18-5.9-3.34-8.05z"/>',
    "route": '<path d="M3 11l19-9-9 19-2-8-8-2z"/>',
    "pin": '<path d="M12 22s7-6.1 7-12a7 7 0 1 0-14 0c0 5.9 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "engine": '<path d="M4 10h2V8h4V6h5v2h2l2 2h2v6h-2l-2 2H8l-2-2H4z"/><path d="M2 11v4M10 12h4"/>',
    "gearbox": '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="7.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/>',
    "cvt": '<path d="M3 6l6 3v6l-6 3zM21 6l-6 3v6l6 3zM9 12h6"/>',
    "dct": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 3v4M12 17v4"/>',
    "manual": '<path d="M6 5v14M12 5v14M18 5v7H6"/><circle cx="6" cy="4" r="1.2"/><circle cx="12" cy="4" r="1.2"/><circle cx="18" cy="4" r="1.2"/>',
    "axle": '<path d="M2 12h20M5 7v10M19 7v10"/><circle cx="12" cy="12" r="3"/>',
    "awd": '<rect x="7" y="3" width="10" height="18" rx="3"/><path d="M4 6v4M20 6v4M4 14v4M20 14v4M12 7v10"/>',
    "brake": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M3.5 7a10 10 0 0 0 0 10"/>',
    "steering": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2"/><path d="M3.5 10.5 10 12M20.5 10.5 14 12M12 14v7"/>',
    "drop": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>',
    "can": '<path d="M7 4h7l4 4v12a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1zM9 4V2h4v2M9 13h6"/>',
    "fleet": '<path d="M2 6h11v10H2zM13 10h4l3 3v3h-7z"/><circle cx="6" cy="17.5" r="1.8"/><circle cx="16.5" cy="17.5" r="1.8"/>',
    "filter": '<rect x="6" y="4" width="12" height="16" rx="2"/><path d="M6 8h12M6 16h12M10 8v8M14 8v8"/>',
    "air": '<path d="M3 8h11a3 3 0 1 0-3-3M3 12h15a3 3 0 1 1-3 3M3 16h7"/>',
    "cabin": '<circle cx="12" cy="12" r="9"/><path d="M12 12c0-4 2-6 4-6M12 12c4 0 6 2 6 4M12 12c0 4-2 6-4 6M12 12c-4 0-6-2-6-4"/>',
    "video": '<rect x="2" y="6" width="14" height="12" rx="2"/><path d="M16 10l6-3v10l-6-3"/>',
    "doc": '<path d="M6 2h9l5 5v15H6zM15 2v5h5M9 13h8M9 17h6"/>',
    "vin": '<path d="M4 6v12M7 6v12M11 6v12M14 6v12M18 6v12M20 6v12"/>',
    "shield": '<path d="M12 2l8 4v6c0 5-3.5 9-8 10-4.5-1-8-5-8-10V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "star": '<path fill="currentColor" stroke="none" d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "calc": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8v4H8zM8.5 14h.01M12 14h.01M15.5 14h.01M8.5 18h.01M12 18h.01M15.5 18h.01"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "users": '<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2M16 3.1a4 4 0 0 1 0 7.8M22 21v-2a4 4 0 0 0-3-3.9"/>',
    "tool": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
    "card": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',
    "camera": '<path d="M3 7h4l2-3h6l2 3h4v13H3z"/><circle cx="12" cy="13" r="4"/>',
    "map": '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14"/>',
    "chev": '<path d="M9 6l6 6-6 6"/>',
}


def icon(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'


def sprite():
    syms = "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items())
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
            '<defs><g id="g"></g></defs>' + syms.replace("<symbol", '<symbol fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"') + "</svg>")


CARS = {
    "crossover": "M16 72c0-7 5-11 14-13l26-6 22-21c4-3 9-5 15-5h68c8 0 14 3 20 8l22 18 20 4c9 2 13 7 13 14v7H16z|M88 51l16-16c3-2 6-3 10-3h28v19zM150 32h22c6 0 10 2 14 5l15 14h-51z",
    "sedan": "M10 74c0-8 6-12 18-14l38-4c18-14 36-20 58-20h26c18 0 34 8 48 20l24 4c10 2 14 8 14 14v6H10z|M78 56c14-10 30-14 48-14h22c14 0 26 6 38 14z",
    "suv": "M14 74V52c0-6 4-8 10-10l28-2 18-18c2-2 6-2 10-2h116c6 0 10 4 12 10l8 16 12 4c4 2 6 6 6 12v12H14z|M78 42l12-14h52v14zM150 28h40l6 14h-46z",
}


def car_svg(body="crossover", cls="car"):
    body_p, win = CARS.get(body, CARS["crossover"]).split("|")
    return (f'<svg class="{cls}" viewBox="0 0 248 100" aria-hidden="true">'
            f'<path class="car-b" d="{body_p}"/><path class="car-w" d="{win}"/>'
            f'<circle class="car-t" cx="62" cy="78" r="15"/><circle class="car-t" cx="190" cy="78" r="15"/>'
            f'<circle class="car-h" cx="62" cy="78" r="5"/><circle class="car-h" cx="190" cy="78" r="5"/>'
            f'<path class="car-g" d="M0 93h248"/></svg>')


import math as _m


def gear_d(cx, cy, teeth, ro, ri, hole=0.0, tw=0.5):
    """Контур шестерёнки (зубья с трапецией) + отверстие; fill-rule evenodd."""
    pts, st = [], 2 * _m.pi / teeth
    for i in range(teeth):
        a = i * st
        for da, r in ((-tw * .62, ri), (-tw * .34, ro), (tw * .34, ro), (tw * .62, ri)):
            pts.append((cx + r * _m.cos(a + da * st), cy + r * _m.sin(a + da * st)))
    d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"
    if hole:
        d += f"M{cx + hole:.2f} {cy:.2f}A{hole} {hole} 0 1 0 {cx - hole:.2f} {cy:.2f}A{hole} {hole} 0 1 0 {cx + hole:.2f} {cy:.2f}Z"
    return d


# Знак MOTOR OIL по вывеске: жёлтая капля, три чёрные шестерёнки (большая, средняя, малая)
DROP_D = "M57 4C61 22 70 34 70 52A26 26 0 0 1 18 56C18 38 42 24 57 4Z"
G_BIG, G_MID, G_SML = (36, 58, 13, 30, 24.5, 13.5), (78, 36, 13, 17.5, 14, 9.5), (76, 74, 11, 12.5, 10, 6.5)


def emblem(cls="emb", gear_fill="#141414", spin=True):
    g = lambda c, k: (f'<g class="eg eg-{k}" style="transform-origin:{c[0]}px {c[1]}px"><path fill-rule="evenodd" fill="{gear_fill}" '
                      f'd="{gear_d(c[0], c[1], c[2], c[3], c[4], c[5])}"/></g>')
    return (f'<svg class="{cls}{" spin" if spin else ""}" viewBox="0 0 100 100" aria-hidden="true">'
            f'<path d="{DROP_D}" fill="#ffc20e"/>{g(G_BIG, "a")}{g(G_MID, "b")}{g(G_SML, "c")}</svg>')


LOGO = ('<span class="logo-mark">' + emblem("emb", "#141414") + '</span>')

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#0b7a4b"/>'
           '<g transform="translate(6 6) scale(.88)">' + emblem("", "#141414", False).split('aria-hidden="true">', 1)[1].replace('</svg>', '') + '</g></svg>')


def pic(name, alt, cls="", eager=False, sizes="(min-width: 960px) 50vw, 100vw"):
    w, h = IMG.get(name, (None, None))
    wh = f' width="{w}" height="{h}"' if w else ""
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    small = os.path.exists(os.path.join(ROOT, "img", name + "-640.webp"))
    srcset = f"/img/{name}-640.webp 640w, /img/{name}.webp {w or 1100}w" if small else f"/img/{name}.webp"
    return (f'<picture class="{cls}"><source type="image/webp" srcset="{srcset}" sizes="{sizes}">'
            f'<img src="/img/{name}.jpg" alt="{e(alt)}"{wh}{load} decoding="async"></picture>')


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


def wa_link(text=None):
    if not text:
        return WA
    from urllib.parse import quote
    return WA + "?text=" + quote(text)


def call_btn(cls="btn btn-y", place="", label=None):
    return f'<a class="{cls}" href="tel:{TEL}" data-ev="call" data-place="{place}">{icon("phone")}<span>{label or PHONE}</span></a>'


def wa_btn(cls="btn btn-wa", place="", text=None, label="WhatsApp"):
    return f'<a class="{cls}" href="{e(wa_link(text))}" data-ev="whatsapp" data-place="{place}" rel="noopener">{icon("wa")}<span>{label}</span></a>'


def calc_btn(cls="btn btn-ghost", qs="", place="", label="Рассчитать стоимость"):
    return f'<a class="{cls}" href="/raschet/{qs}" data-ev="calc_open" data-place="{place}">{icon("calc")}<span>{label}</span></a>'

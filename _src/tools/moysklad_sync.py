# -*- coding: utf-8 -*-
"""Заготовка: выгрузка ассортимента из МойСклад в _src/data/catalog.json (поле products).

Токен НИКОГДА не кладём в код и в репозиторий. Запуск только на сервере сборки
(например, GitHub Actions) с секретом MOYSKLAD_TOKEN:

    MOYSKLAD_TOKEN=... python3 _src/tools/moysklad_sync.py && python3 _src/build.py . <base_url>

В каталог попадают только публичные поля: название, бренд, категория, вязкость, допуски,
объём, розничная цена и признак наличия. Себестоимость, остатки по складам, контрагенты
и прочие внутренние данные на сайт не выгружаются.
Сопоставление папок МойСклад с категориями сайта задаётся в FOLDERS ниже (заполнить).
"""
import json, os, re, sys, urllib.request, datetime

API = "https://api.moysklad.ru/api/remap/1.2"
FOLDERS = {  # "Название папки в МойСклад": "id категории сайта" (см. catalog.json → categories)
    # "Моторные масла": "motor",
    # "Трансмиссионные масла": "transmission",
    # "Фильтры масляные": "oil-filter",
}
VISC = re.compile(r"\b(\d{1,2}W-?\d{2})\b", re.I)


def get(url, token):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            import gzip
            data = gzip.decompress(data)
        return json.loads(data)


def main():
    token = os.environ.get("MOYSKLAD_TOKEN")
    if not token:
        sys.exit("Нет MOYSKLAD_TOKEN: задайте секрет в окружении сборки")
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "catalog.json")
    cat = json.load(open(path, encoding="utf-8"))
    out, offset = [], 0
    while True:
        page = get(f"{API}/entity/assortment?limit=1000&offset={offset}&expand=productFolder", token)
        for it in page.get("rows", []):
            folder = (it.get("productFolder") or {}).get("name", "")
            c = FOLDERS.get(folder)
            if not c or it.get("archived"):
                continue
            name = it.get("name", "")
            price = next((p["value"] / 100 for p in it.get("salePrices", []) if p.get("value")), None)
            m = VISC.search(name)
            out.append({"sku": it.get("article") or it.get("code") or "", "name": name, "category": c,
                        "brand": (name.split() or [""])[0], "viscosity": m.group(1).upper() if m else "",
                        "approvals": [], "volume_l": None, "price": price,
                        "in_stock": (it.get("quantity") or 0) > 0, "updated": datetime.date.today().isoformat()})
        if len(page.get("rows", [])) < 1000:
            break
        offset += 1000
    cat["products"], cat["source"] = out, "moysklad"
    json.dump(cat, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "товаров записано в", path)


if __name__ == "__main__":
    main()

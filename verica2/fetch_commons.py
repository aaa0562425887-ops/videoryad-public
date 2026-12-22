#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Портреты и хроника с Викисклада/Википедии для «Верицы 2» — считается в облаке.

    python3 fetch_commons.py <spec.json> <папка выхода> <REESTR-FOTO.tsv>

spec: {"pages": [[key, "Vladimir Putin"], …],      # заглавная картинка статьи enwiki (pageimages → original)
       "files": [[key, "File:….jpg|webm"], …]}      # конкретный файл Викисклада
Для каждого файла — лицензия и автор из extmetadata (LicenseShortName, Artist, Credit) в реестр.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

UA = "VericaFilm/2.0 (documentary research; contact: cptand@gmail.com)"
spec, out, reestr = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read() if binary else json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            print("  повтор", i + 1, url[:90], e)
            time.sleep(3 + 3 * i)
    return None


def meta(file_title):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "titles": file_title,
                                "iiprop": "url|size|extmetadata|mime"})
    j = get("https://commons.wikimedia.org/w/api.php?" + q)
    if not j:
        return None
    for p in j["query"]["pages"].values():
        ii = (p.get("imageinfo") or [None])[0]
        if ii:
            em = ii.get("extmetadata", {})
            return {"url": ii["url"], "w": ii.get("width"), "h": ii.get("height"), "mime": ii.get("mime", ""),
                    "license": em.get("LicenseShortName", {}).get("value", ""),
                    "artist": em.get("Artist", {}).get("value", "")[:120], "credit": em.get("Credit", {}).get("value", "")[:120],
                    "title": file_title}
    return None


rows = ["файл\tчто\tисточник\tлицензия\tавтор\tразмер\tссылка"]
items = []
for key, title in spec.get("pages", []):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "pageimages", "piprop": "original|name",
                                "titles": title, "redirects": 1})
    j = get("https://en.wikipedia.org/w/api.php?" + q)
    name = None
    if j:
        for p in j["query"]["pages"].values():
            name = p.get("pageimage")
    if not name:
        print("нет картинки статьи:", key, title)
        rows.append("%s\t%s\t—\tНЕТ\t\t\t" % (key, title))
        continue
    items.append((key, "статья «%s»" % title, "File:" + name))
for key, ft in spec.get("files", []):
    items.append((key, ft, ft))
for key, what, ft in items:
    m = meta(ft)
    if not m:
        print("нет метаданных:", key, ft)
        rows.append("%s\t%s\t%s\tНЕТ\t\t\t" % (key, what, ft))
        continue
    ext = os.path.splitext(urllib.parse.unquote(m["url"].split("?")[0]))[1].lower() or ".bin"
    dst = os.path.join(out, key + ext)
    data = get(m["url"], binary=True)
    if not data:
        rows.append("%s\t%s\t%s\tНЕ СКАЧАЛОСЬ\t\t\t" % (key, what, ft))
        continue
    open(dst, "wb").write(data)
    rows.append("\t".join([key + ext, what, "Wikimedia Commons · " + m["title"], m["license"],
                           m["artist"].replace("\t", " ").replace("\n", " "), "%sx%s" % (m["w"], m["h"]), m["url"]]))
    print("·", key + ext, m["license"], "%sx%s" % (m["w"], m["h"]))
for key, url, note in spec.get("urls", []):
    ext = os.path.splitext(urllib.parse.unquote(url.split("?")[0]))[1].lower() or ".jpg"
    data = get(url, binary=True)
    if not data:
        print("не скачалось:", key, url)
        rows.append("%s\t%s\t%s\tНЕ СКАЧАЛОСЬ\t\t\t%s" % (key, note, url, url))
        continue
    open(os.path.join(out, key + ext), "wb").write(data)
    rows.append("\t".join([key + ext, note, "пресса · " + urllib.parse.urlparse(url).netloc, "пресс-фото (документальное использование)", "", "", url]))
    print("·", key + ext, "пресса", len(data) // 1024, "КБ")
open(reestr, "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("реестр:", reestr, len(rows) - 1, "строк")

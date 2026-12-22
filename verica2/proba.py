#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Пробы кадров «Верицы 2» одним листом (смотреть глазами до счёта клипов).

    python3 proba.py "01:0.5,01:4.8,03:2.0" out.jpg      # сцена:секунда через запятую
    python3 proba.py all out.jpg                          # каждая сцена в 5 точках

Лист: плитки 480×270 по 4 в ряд, подпись «сцена @ секунда / длительность».
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C          # noqa: E402
import scenes             # noqa: E402

want, out = sys.argv[1], sys.argv[2]
items = []
if want == "all":
    for sid in [s["id"] for s in C._load_timing()[0]["scenes"]]:
        dur = C.dur_of(sid)
        for f in (0.04, 0.25, 0.5, 0.75, 0.96):
            items.append((sid, round(dur * f, 2)))
else:
    for it in want.split(","):
        sid, sec = it.strip().split(":")
        if sec.startswith("@"):
            items.append((sid, round(C.dur_of(sid) * float(sec[1:]), 2)))
        else:
            items.append((sid, float(sec)))
tw, th, cols = 480, 270, 4
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 34)), (20, 20, 22))
d = ImageDraw.Draw(sheet)
f = C.font("head_r", 22)
for i, (sid, sec) in enumerate(items):
    dur = C.dur_of(sid)
    try:
        im = scenes.SCENES[sid](min(sec, dur - 1e-3), dur).convert("RGB").resize((tw, th), Image.LANCZOS)
    except Exception as e:  # noqa: BLE001 — лист должен выйти даже с битой сценой
        im = Image.new("RGB", (tw, th), (60, 10, 10))
        ImageDraw.Draw(im).text((12, 12), ("%s: %s" % (type(e).__name__, e))[:60], font=f, fill=(255, 200, 200))
        print("ОШИБКА", sid, sec, repr(e))
    x, y = (i % cols) * tw, (i // cols) * (th + 34)
    sheet.paste(im, (x, y))
    d.text((x + 8, y + th + 6), "%s @ %.2f / %.2f с" % (sid, sec, dur), font=f, fill=(230, 230, 230))
sheet.save(out, quality=88)
# куски по 4 ряда — сторож контекста не открывает картинки крупнее ~10 Мп
step = (th + 34) * 4
base, ext = os.path.splitext(out)
for n, y in enumerate(range(0, sheet.size[1], step), 1):
    sheet.crop((0, y, sheet.size[0], min(sheet.size[1], y + step))).save("%s_%d%s" % (base, n, ext), quality=88)
print("лист:", out, len(items), "кадров,", n, "кусков")

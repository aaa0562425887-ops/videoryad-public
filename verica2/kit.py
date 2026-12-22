#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Набор кадров «Верицы 2» для блоков 1-8: сцена собирается из списка кадров по меткам.

SHOTS[sid] = [(когда, вид, параметры), …]
  когда — секунда сцены (число), первые слова фразы диктора (строка) или доля голоса "@0.4";
  вид — имя функции из SHOT (date, title, map, portrait, foto, video, verica, counter, paper, words, stamps, timeline, flip, eu).
Сцена-врезка (kind vrezka/olga в timing.json) собирается сама по данным тайминга.
Все кадры: движение каждую секунду (наезд, рука, свет), подписи честные, поля 96/54.
"""
import glob
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageOps

import core as C
import fx
import karta as K
from core import W, H, SS
import scenes as S0   # хелперы хука: word, red_line, stamp, verica, date_card, dark_paper, map_shot, pulse_rings, cap_v, flash…

SAFE_X = 96
CH = "METANOJA TV"
DATES = {"A": "26.02.2014", "B": "06.06.2015", "C": "25.11.2015", "D": "15.12.2018", "E": "31.12.2018", "F": "27.04.2019", "G": "24.06.2019"}
BALKAN = K.Okno(lon=(13.0, 29.0), lat=(40.5, 47.5))
OKNA = {"UA": K.UA, "EU": S0.EU, "RU": S0.RU, "WORLD": S0.WORLD, "BALKAN": BALKAN}
PT = {"Белград": (20.46, 44.82), "Москва": (37.62, 55.75), "Лондон": (-0.12, 51.5), "Париж": (2.35, 48.86), "Берлин": (13.40, 52.52),
      "Киев": (30.52, 50.45), "Грозный": (45.69, 43.32), "Будапешт": (19.04, 47.50), "Дамаск": (36.29, 33.51), "Кабул": (69.17, 34.53),
      "Тегеран": (51.39, 35.69), "Тель-Авив": (34.78, 32.09), "Санкт-Петербург": (30.32, 59.94), "Обреновац": (20.20, 44.65),
      "Петриня": (16.29, 45.44), "Гаага": (4.30, 52.08), "Приштина": (21.17, 42.66), "Копаоник": (20.82, 43.28), "Баня-Лука": (17.19, 44.77),
      "Пхеньян": (125.75, 39.03), "Сеул": (126.98, 37.57), "Нью-Йорк": (-74.0, 40.71), "Пекин": (116.40, 39.90), "Дели": (77.21, 28.61),
      "Рим": (12.50, 41.90), "Варшава": (21.01, 52.23), "Донецк": (37.80, 48.00), "Ростов-на-Дону": (39.70, 47.23), "Симферополь": (34.10, 44.95), "Вашингтон": (-77.04, 38.90), "Йеллоустон": (-110.5, 44.6),
      "Стамбул": (28.98, 41.01), "София": (23.32, 42.70), "Минск": (27.56, 53.90), "Латакия": (35.78, 35.52), "Гомель": (30.98, 52.43)}

SHOT_TIMES = {}   # sid → [(секунда сцены, вид)] — для звука


# ───────────────────────── файлы архива
def apath_glob(key):
    for p in glob.glob(os.path.join(C.ARCHIV, "foto__" + key + ".*")) + glob.glob(os.path.join(C.ARCHIV, key + ".*")):
        return p
    return None


_img = {}


def image(key):
    """фото/портрет по ключу (foto__key.jpg|png|…); svg и битые — заглушка-досье"""
    if key in _img:
        return _img[key]
    p = apath_glob(key)
    im = None
    if p and not p.lower().endswith(".svg"):
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        except Exception:  # noqa: BLE001
            im = None
    if im is None:
        im = silhouette(key)
    _img[key] = im
    return im


def silhouette(key, w=900, h=1200):
    """нет свободного фото — силуэт со знаком вопроса на бумаге (правило: безымянный/без снимка — силуэт)"""
    im = C.paper(w, h, seed=hash(key) % 50 + 7, tone=(60, 58, 54), dark=0.0)
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h * 0.40
    d.ellipse([cx - 150, cy - 190, cx + 150, cy + 130], fill=(34, 34, 38))
    d.rounded_rectangle([cx - 330, cy + 150, cx + 330, h + 100], radius=170, fill=(34, 34, 38))
    f = C.font("head", 260)
    d.text((cx, cy - 10), "?", font=f, fill=C.GREY2, anchor="mm")
    f2 = C.font("head_l", 44)
    d.text((cx, h * 0.90), "СВОБОДНОГО СНИМКА НЕТ", font=f2, fill=C.GREY, anchor="mm")
    return im


def soft_bg(im, cx=0.5, cy=0.5, dark=0.45, blur=12):
    """фото фоном: затемнить и размыть — под портрет-отпечаток"""
    from PIL import ImageFilter
    bg = C.cover(im, (W, H), cx, cy).filter(ImageFilter.GaussianBlur(blur))
    return C.fade(bg, dark)


# ───────────────────────── кадры
def sh_date(tt, d, t, sid, text, sub=None, seed=23):
    return S0.date_card(text, tt, d, sub, seed)


def sh_title(tt, d, t, sid, name, num=""):
    """титр блока: номер контуром, название, красная черта — на тёмной бумаге"""
    img = C.kb(S0.dark_paper(31), tt / max(d, 0.1), 0.05, 0.5, 0.5)
    img = fx.lampa(img, W / 2, H * 0.40, r=1300, dark=0.14)
    k = C.seg(tt, 0.1, 0.8)
    lays = [S0.word(name, k, H * 0.56, 170, track=0.12),
            S0.red_line(C.seg(tt, 0.5, 1.0), W / 2 - 200, W / 2 + 200, H * 0.56 + 30, 5)]
    if num:
        lays.insert(0, C.text_layer([num], "head_l", 60, C.GREY2, W / 2, H * 0.36, "ms", 0.4, a=C.seg(tt, 0.0, 0.5)))
    return S0.flash(C.over(img, *lays).convert("RGB"), tt, 0.1, 0.5)


def _arc(a, b, bulge=0.16, n=48):
    """дуга между двумя точками (lon, lat), выгнутая к северу — трасса перелёта"""
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if ny < 0:
        nx, ny = -nx, -ny
    cx, cy = (ax + bx) / 2 + nx * L * bulge, (ay + by) / 2 + ny * L * bulge
    return [((1 - u) ** 2 * ax + 2 * (1 - u) * u * cx + u ** 2 * bx, (1 - u) ** 2 * ay + 2 * (1 - u) * u * cy + u ** 2 * by)
            for u in (i / n for i in range(n + 1))]


_PLANE = [(1.0, 0.0), (0.6, 0.1), (0.05, 0.12), (-0.45, 0.62), (-0.68, 0.62), (-0.35, 0.12), (-0.8, 0.1), (-1.0, 0.34), (-1.12, 0.34),
          (-1.0, 0.06), (-1.0, -0.06), (-1.12, -0.34), (-1.0, -0.34), (-0.8, -0.1), (-0.35, -0.12), (-0.68, -0.62), (-0.45, -0.62), (-0.05, -0.12), (-0.6, -0.1)]


def plane_layer(pts, k, size=30, color=C.WHITE):
    """самолётик на доле k ломаной pts (пиксели кадра), носом по ходу, с тенью и свечением"""
    from PIL import ImageFilter
    if k <= 0.0 or len(pts) < 2:
        return None
    segl = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    want = sum(segl) * C.clamp(k)
    run, x, y, ang = 0.0, pts[-1][0], pts[-1][1], 0.0
    for i, L in enumerate(segl):
        a, b = pts[i], pts[i + 1]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        if run + L >= want or i == len(segl) - 1:
            f = C.clamp((want - run) / max(1e-6, L))
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            break
        run += L
    ca, sa = math.cos(ang), math.sin(ang)
    poly = [((x + (px * ca - py * sa) * size) * SS, (y + (px * sa + py * ca) * size) * SS) for px, py in _PLANE]
    lay = C.layer()
    g = C.layer()
    ImageDraw.Draw(g).polygon(poly, fill=color + (170,))
    g = g.filter(ImageFilter.GaussianBlur(9 * SS))
    lay = Image.alpha_composite(lay, g)
    sh = C.layer()
    ImageDraw.Draw(sh).polygon([(px + 6 * SS, py + 8 * SS) for px, py in poly], fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(3 * SS))
    lay = Image.alpha_composite(lay, sh)
    ImageDraw.Draw(lay).polygon(poly, fill=color + (255,))
    return C.done(lay)


def sh_map(tt, d, t, sid, okno="BALKAN", hot="Serbia", label=None, ring=None, zone=None, sub="карта условная", zoom_c=None, word=None, fill=70,
           route=None, plane=False, route_t=None):
    """route=("Москва","Нью-Йорк") — трасса (пунктир, прорисовывается); plane=True — дуга и самолётик по ней; без plane — линия со стрелкой-головой"""
    o = OKNA[okno]
    if zoom_c is None and ring:
        x, y = o.xy(*PT[ring]) if isinstance(ring, str) else o.xy(*ring)
        zoom_c = (C.clamp(x / W, 0.15, 0.85), C.clamp(y / H, 0.15, 0.85))
    img = S0.map_shot(o, hot, tt, d, zoom_c or (0.5, 0.5), 0.18)
    lays = []
    if zone:
        zc = getattr(K, zone) if isinstance(zone, str) else zone
        lays.append(K.zone_layer(zc, C.seg(tt, 0.05, 0.6), okno=o, color=C.RED, fill_a=fill))
    if route:
        pts = [PT[p] if isinstance(p, str) else p for p in route]
        coords = _arc(pts[0], pts[-1]) if (plane and len(pts) == 2) else pts
        t0, t1 = route_t or (0.25, max(1.2, min(d * 0.8, 3.2)))
        k = C.out_cubic(C.seg(tt, t0, t1)) if plane else C.seg(tt, t0, t1)
        lays.append(K.line_layer(coords, k, okno=o, color=C.WHITE if plane else C.RED, width=4, dash=(12, 9), glow=True, head=not plane))
        for p in (pts[0], pts[-1]):
            x, y = o.xy(*p)
            lays.append(S0.pulse_rings(p[0], p[1], tt, n=2, r0=8, r1=70, okno=o) if p is pts[0] else None)
        if plane:
            lays.append(plane_layer(o.pts(coords), k))
    if ring:
        pt = PT[ring] if isinstance(ring, str) else ring
        lays.append(S0.pulse_rings(pt[0], pt[1], tt, okno=o))
        if isinstance(ring, str):
            x, y = o.xy(*pt)
            lays.append(C.text_layer([ring.upper()], "head_r", 30, C.WHITE, x + 18, y + 10, "ls", 0.14, a=C.seg(tt, 0.1, 0.5)))
    if label:
        lays.append(K.date_tag(label, C.seg(tt, 0.05, 0.4), sub=sub))
    if word:
        lays.append(S0.word(word, C.seg(tt, 0.15, 0.6), H * 0.78, 150, track=0.12))
    return S0.flash(C.grain(C.over(img, *lays).convert("RGB"), t, 0.03), tt, 0.08, 0.5)


def sh_portrait(tt, d, t, sid, key, who, what=None, bw=False, cx=0.5, cy=0.3, k_in=0.5):
    """портрет-отпечаток: фото на тёмном размытом фоне, подъезжает; под ним только кто и что"""
    im = image(key)
    if bw:
        im = im.convert("L").convert("RGB")
    bg = soft_bg(im, cx, cy, 0.35, 14)
    bg = C.kb(bg, tt / max(d, 0.1), 0.08, 0.5, 0.5)
    k = C.out_cubic(C.seg(tt, 0.0, k_in))
    ph = int(H * 0.78)
    pw = int(ph * im.size[0] / im.size[1])
    if pw > W * 0.6:
        pw = int(W * 0.6); ph = int(pw * im.size[1] / im.size[0])
    fr = C.kb(im, tt / max(d, 0.1), 0.06, cx, cy, (pw, ph))
    lay = C.layer()
    x = int((W - pw) / 2 + (1 - k) * 80)
    y = int((H - ph) / 2 - 20)
    sh, pad = C.shadow_box((pw, ph), 26, 170)
    sh2 = sh.resize((sh.size[0] * SS, sh.size[1] * SS))
    lay.paste(sh2, ((x - pad) * SS, (y - pad + 14) * SS), sh2)
    lay.paste(fr.convert("RGBA").resize((pw * SS, ph * SS)), (x * SS, y * SS))
    lay = C.alpha(lay, C.clamp(k * 2))
    img = C.over(bg, C.done(lay), C.caption(who, what, None, C.seg(tt, 0.3, 0.8)))
    return S0.flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.08, 0.4)


def sh_foto(tt, d, t, sid, key, place, date=None, cx=0.5, cy=0.5, zoom=0.10, bw=False, word=None):
    im = image(key)
    if bw:
        im = im.convert("L").convert("RGB")
    img = C.kb(im, tt / max(d, 0.1), zoom, cx, cy)
    img = S0.grade(img, 0.5)
    lays = [C.caption(place, date, None, C.seg(tt, 0.3, 0.8))] if place else []
    if word:
        lays.append(S0.word(word, C.seg(tt, 0.15, 0.6), H * 0.76, 150, track=0.1))
    return S0.flash(C.grain(C.over(img, *lays).convert("RGB"), t, 0.03), tt, 0.08, 0.5)


def sh_video(tt, d, t, sid, key, start=0.0, place=None, date=None, rec=False, zoom=1.45, cx=0.5, cy=0.42, word=None, k_grade=0.7):
    p = apath_glob(key) or key
    name = os.path.basename(p)
    fr = S0.vid("%s_%s_%.1f" % (sid, name, start), name, start, zoom=zoom, cx=cx, cy=cy).at(tt)
    hx, hy = fx.handheld(tt, 2.5, hash(key) % 7)
    img = S0.zoom_at(fr, 1.0 + 0.06 * tt, W / 2 + hx, H / 2 + hy)
    img = S0.grade(img, k_grade)
    if rec:
        img = fx.vidoiskatel(img, tt, tc0=0.0, zoom_step=0, rec=True, bw=0.3)
    lays = [C.caption(place, date, None, C.seg(tt, 0.3, 0.8))] if place else []
    if word:
        lays.append(S0.word(word, C.seg(tt, 0.15, 0.6), H * 0.76, 150, track=0.1))
    return S0.flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.45)


def sh_verica(tt, d, t, sid, row=None, offset=0.0, code=None, zoom=1.5, cx=0.5, cy=0.42, word=None, file=None, date=None):
    """её лицо из куска врезки row (vNN.mp4; F — картинка f_vNN.mp4), со сдвигом offset от начала куска"""
    if file is None:
        file = "v%02d.mp4" % row
        if not os.path.exists(C.apath(file)):
            file = "f_v%02d.mp4" % row
    if date is None and code:
        date = DATES[code]
    if row in VZ_FRAME and zoom == 1.5 and cy == 0.42:
        zoom, cx, cy = VZ_FRAME[row]
    img = S0.verica("%s_%s" % (sid, file), file, tt, start=offset, zoom=zoom, cx=cx, cy=cy, push=0.07, hand=2.5)
    lays = [S0.cap_v(date, C.seg(tt, 0.2, 0.7))] if date else []
    if word:
        lays.append(S0.word(word, C.seg(tt, 0.1, 0.5), H * 0.78, 140, track=0.1))
    return S0.flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.45)


def sh_counter(tt, d, t, sid, value, top=None, bottom=None, px=250, color=C.RED, seed=37, count_from=0):
    img = C.kb(S0.dark_paper(seed), tt / max(d, 0.1), 0.05, 0.5, 0.5)
    img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
    k = C.seg(tt, 0.05, max(0.6, d - 0.3))
    return C.over(img, C.big_number(value, top, bottom, k, W / 2, H * 0.5, px, color, count_from=count_from)).convert("RGB")


def sh_paper(tt, d, t, sid, lines, caption=None, head=None, mark=None, seed=41):
    """лист бумаги под лампой, строки появляются по одной; mark — номер строки с красной чертой"""
    p = C.paper(W, H, seed=seed, tone=C.PAPER, dark=0.08)
    img = C.kb(p, tt / max(d, 0.1), 0.08, 0.5, 0.42)
    img = fx.lampa(img, W / 2 + 70 * math.sin(tt * 1.3), H * 0.40, r=1150, dark=0.16, cone=0.85)
    lays = []
    y = H * 0.26
    if head:
        lays.append(C.text_layer([head], "head", 72, C.INK, SAFE_X + 60, y, "ls", 0.02, a=C.seg(tt, 0.05, 0.4)))
        y += 100
    for i, ln in enumerate(lines):
        k = C.seg(tt, 0.2 + i * 0.28, 0.6 + i * 0.28)
        px = 50 if len(ln) < 48 else 40
        lays.append(C.text_layer([ln], "serif", px, C.INK, SAFE_X + 60, y, "ls", 0.0, a=k))
        if mark == i:
            dd = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
            tw = C.text_w(dd, ln, C.font("serif", px * SS)) / SS
            lays.append(S0.red_line(C.seg(tt, 0.7 + i * 0.28, 1.2 + i * 0.28), SAFE_X + 60, SAFE_X + 60 + tw, y + 12, 6))
        y += px * 1.35
    if caption:
        lays.append(C.caption(*caption, C.seg(tt, 0.3, 0.8)) if isinstance(caption, (list, tuple)) else C.caption(caption, None, None, C.seg(tt, 0.3, 0.8)))
    return S0.flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.4)


def sh_words(tt, d, t, sid, text, sub=None, bg=None, seed=43, px=150, color=C.WHITE):
    """крупное слово: на тёмной бумаге или поверх другого кадра (bg = (вид, параметры))"""
    if bg:
        img = SHOT[bg[0]](tt, d, t, sid, **bg[1])
        img = C.fade(img, 0.55)
    else:
        img = C.kb(S0.dark_paper(seed), tt / max(d, 0.1), 0.05, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
    lays = [S0.word(text, C.seg(tt, 0.05, 0.5), H * 0.56, px, track=0.1, color=color),
            S0.red_line(C.seg(tt, 0.35, 0.85), W / 2 - 200, W / 2 + 200, H * 0.56 + 28, 5)]
    if sub:
        lays.append(C.text_layer([sub.upper()], "head_l", 30, C.GREY, W / 2, H * 0.56 + 82, "ms", 0.3, a=C.seg(tt, 0.5, 1.0)))
    return S0.flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.4)


COL = {"red": C.RED, "grey": C.GREY, "white": C.WHITE}


def sh_stamps(tt, d, t, sid, items, bg=None, seed=47, step=0.7, px=92):
    """штампы по одному: items = [(текст, цвет red/grey/white), …]"""
    if bg:
        img = C.fade(SHOT[bg[0]](tt, d, t, sid, **bg[1]), 0.6)
    else:
        img = C.kb(S0.dark_paper(seed), tt / max(d, 0.1), 0.05, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
    n = len(items)
    lays = []
    for i, (text, col) in enumerate(items):
        if n == 1:
            cx, cy, pz = W / 2, H * 0.5, px
        elif n <= 3:
            cx, cy, pz = W / 2 + (-60, 60, -40)[i % 3], H * (0.5 + (i - (n - 1) / 2) * 0.24), max(56, px - 14 * n)
        else:
            rows = (n + 1) // 2
            cx, cy, pz = W * (0.3 if i % 2 == 0 else 0.7), H * (0.5 + (i // 2 - (rows - 1) / 2) * (0.7 / rows)), max(48, px - 10 * n)
        lays.append(S0.stamp(text, C.seg(tt, 0.05 + i * step, 0.5 + i * step), cx, cy, COL[col], (-8, 6, -4)[i % 3], pz))
    return C.over(img, *lays).convert("RGB")


def sh_timeline(tt, d, t, sid, points, active=None, note=None, quotes=None, seed=53, title=None):
    """шкала времени: точки (год, подпись) на красной линии; active — сколько точек уже горит; quotes — цитаты под точками"""
    img = C.kb(S0.dark_paper(seed), tt / max(d, 0.1), 0.04, 0.5, 0.5)
    img = fx.lampa(img, W / 2, H * 0.45, r=1400, dark=0.10)
    n = len(points)
    x0, x1, y = SAFE_X + 160, W - SAFE_X - 160, H * 0.52
    lay = C.layer()
    dd = ImageDraw.Draw(lay)
    k_line = C.out_cubic(C.seg(tt, 0.0, 0.8))
    dd.rectangle([x0 * SS, (y - 3) * SS, (x0 + (x1 - x0) * k_line) * SS, (y + 3) * SS], fill=C.RED + (255,))
    lays = [C.done(lay)]
    act = n if active is None else active
    for i, p in enumerate(points):
        year, lab = (p[0], p[1]) if len(p) > 1 else (p[0], None)
        x = x0 + (x1 - x0) * (i / max(1, n - 1))
        k = C.seg(tt, 0.2 + i * 0.25, 0.5 + i * 0.25)
        on = i < act
        l2 = C.layer()
        d2 = ImageDraw.Draw(l2)
        r = (16 if on else 10) * SS * C.out_back(k)
        col = (C.RED if on else C.GREY2) + (int(255 * k),)
        d2.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=col)
        if on and i == act - 1:
            ph = (tt * 0.8) % 1.0
            rr = (20 + 70 * ph) * SS
            d2.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], outline=C.RED + (int(200 * (1 - ph)),), width=3 * SS)
        lays.append(C.done(l2))
        lays.append(C.text_layer([str(year)], "head", 64 if on else 48, C.WHITE if on else C.GREY, x, y - 44, "ms", 0.04, a=k))
        if lab:
            for j, ln in enumerate(C.wrap(lab, "head_l", 26, 300)):
                lays.append(C.text_layer([ln.upper()], "head_l", 26, C.GREY, x, y + 58 + j * 32, "ms", 0.22, a=k))
        if quotes and i < len(quotes) and quotes[i]:
            kq = C.seg(tt, 0.9 + i * 0.6, 1.4 + i * 0.6) if isinstance(quotes[i], str) else C.seg(tt, quotes[i][1], quotes[i][1] + 0.5)
            q = quotes[i] if isinstance(quotes[i], str) else quotes[i][0]
            for j, ln in enumerate(C.wrap(q, "serif_i", 30, 330)):
                lays.append(C.text_layer([ln], "serif_i", 30, C.WHITE, x, y + 130 + j * 38, "ms", 0.0, a=kq))
    if note:
        lays.append(C.text_layer([note.upper()], "head_l", 26, C.GREY, W / 2, H - 92, "ms", 0.3, a=C.seg(tt, 0.4, 0.9)))
    if title:
        lays.append(C.text_layer([title.upper()], "head_l", 40, C.GREY, W / 2, H * 0.22, "ms", 0.4, a=C.seg(tt, 0.0, 0.5)))
    return C.over(img, *lays).convert("RGB")


def sh_flip(tt, d, t, sid, values, label=None, color=C.RED, px=300, seed=57):
    img = C.kb(S0.dark_paper(seed), tt / max(d, 0.1), 0.06, 0.5, 0.5)
    img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
    lays = [fx.flip_number(values, C.seg(tt, 0.0, max(0.5, d - 0.2)), W / 2, H * 0.5, px, color)]
    if label:
        lays.append(C.text_layer([label.upper()], "head_l", 44, C.GREY, W / 2, H * 0.5 - 200, "ms", 0.4, a=C.seg(tt, 0.0, 0.5)))
    return C.over(img, *lays).convert("RGB")


EU_NAMES = {"Британия": "United Kingdom", "Германия": "Germany", "Франция": "France", "Евросоюз": None, "Венгрия": "Hungary", "Шотландия": "United Kingdom",
            "Сербия": "Serbia", "Польша": "Poland", "Румыния": "Romania"}
EU_PT = {"Британия": (-1.5, 53.0), "Германия": (10.4, 51.2), "Франция": (2.5, 46.6), "Евросоюз": (4.35, 50.85), "Венгрия": (19.5, 47.2), "Шотландия": (-4.2, 56.8),
         "Сербия": (20.9, 44.0), "Польша": (19.4, 52.1), "Румыния": (25.0, 45.9)}


def sh_eu(tt, d, t, sid, lit=(), current=None, stamp=None, stamp_color="red", word=None):
    """тёмная карта Европы: страны загораются по одной (lit — уже горят, current — загорается сейчас), штамп у текущей"""
    base = S0.brighter(K.base(S0.EU, hot=EU_NAMES.get(current) or ""), 1.25)
    img = C.kb(base, tt / max(d, 0.1), 0.10, 0.5, 0.45)
    lays = []
    for name in lit:
        pt = EU_PT[name]
        x, y = S0.EU.xy(*pt)
        l2 = C.layer()
        ImageDraw.Draw(l2).ellipse([x * SS - 10 * SS, y * SS - 10 * SS, x * SS + 10 * SS, y * SS + 10 * SS], fill=C.GREY + (220,))
        lays.append(C.done(l2))
        lays.append(C.text_layer([name.upper()], "head_l", 24, C.GREY, x + 16, y + 8, "ls", 0.16))
    if current:
        pt = EU_PT[current]
        lays.append(S0.pulse_rings(pt[0], pt[1], tt, okno=S0.EU))
        x, y = S0.EU.xy(*pt)
        lays.append(C.text_layer([current.upper()], "head_r", 34, C.WHITE, x + 18, y + 12, "ls", 0.14, a=C.seg(tt, 0.1, 0.5)))
        if stamp:
            lays.append(S0.stamp(stamp, C.seg(tt, 0.6, 1.1), C.clamp(x + 260, 300, W - 300), C.clamp(y - 120, 150, H - 150), COL[stamp_color], -7, 72))
    if word:
        lays.append(S0.word(word, C.seg(tt, 0.1, 0.5), H * 0.80, 150, track=0.12))
    lays.append(K.date_tag("ЕВРОПА", 1.0, sub="карта условная"))
    return S0.flash(C.grain(C.over(img, *lays).convert("RGB"), t, 0.03), tt, 0.08, 0.5)


SHOT = {"date": sh_date, "title": sh_title, "map": sh_map, "portrait": sh_portrait, "foto": sh_foto, "video": sh_video, "verica": sh_verica,
        "counter": sh_counter, "paper": sh_paper, "words": sh_words, "stamps": sh_stamps, "timeline": sh_timeline, "flip": sh_flip, "eu": sh_eu}


_frz = {}


def sh_freeze(tt, d, t, sid, file="v39.mp4", at=34.0, bw=True, word=None, sub=None, date="24.06.2019", dark=0.75):
    """стоп-кадр её лица (ч/б), медленный наезд; полная тишина — звук даёт тайминг"""
    key = (file, at, bw)
    if key not in _frz:
        fr = C.Vid(file, at, zoom=1.5, cx=0.5, cy=0.45).at(0.0).copy()
        fr = S0.grade(fr, 0.9)
        _frz[key] = fr.convert("L").convert("RGB") if bw else fr
    img = C.kb(_frz[key], tt / max(d, 0.1), 0.05, 0.5, 0.42)
    img = C.fade(C.vignette(img, 0.6), dark)
    lays = [S0.cap_v(date, 1.0)] if date else []
    if word:
        lays.append(S0.word(word, C.seg(tt, 0.1, 0.6), H * 0.56, 120, track=0.1))
        lays.append(S0.red_line(C.seg(tt, 0.4, 0.9), W / 2 - 220, W / 2 + 220, H * 0.56 + 26, 5))
    if sub:
        lays.append(C.text_layer([sub.upper()], "head_l", 28, C.GREY, W / 2, H * 0.56 + 78, "ms", 0.3, a=C.seg(tt, 0.5, 1.0)))
    return C.over(img, *lays).convert("RGB")


CREDITS = ["ИСТОЧНИКИ", "записи Верицы Обренович — METANOJA TV VIBRACIONA MEDICINA, 2014–2019", "перевод с сербского — по расшифровкам записей",
           "хроника и фото — Wikimedia Commons (авторы и лицензии в реестре фильма)", "kremlin.ru · CC BY 4.0", "U.S. Department of Defense · public domain",
           "Государственная служба Украины по ЧС · CC BY 4.0", "карты условные · границы и линии приблизительные",
           "рейтинги и итоги голосований — по открытым данным", "музыка — медиатека канала", "©"]


def sh_credits(tt, d, t, sid, lines=None, speed=70.0):
    img = C.kb(S0.dark_paper(99), tt / max(d, 0.1), 0.03, 0.5, 0.5)
    img = fx.lampa(img, W / 2, H * 0.5, r=1500, dark=0.12)
    lay = C.layer()
    dd = ImageDraw.Draw(lay)
    f1 = C.font("head_r", 44 * SS)
    f2 = C.font("head_l", 32 * SS)
    y0 = H + 40 - speed * tt
    for i, ln in enumerate(lines or CREDITS):
        y = y0 + i * 64
        if -80 < y < H + 60:
            a = int(255 * (1 - abs((y - H / 2) / (H / 2)) ** 2.2))
            C.tracked(dd, W / 2 * SS, y * SS, ln, f1 if i == 0 else f2, (C.WHITE if i == 0 else C.GREY) + (max(0, min(255, a)),), 0.1, "ms")
    return C.over(img, C.done(lay)).convert("RGB")


SHOT["freeze"] = sh_freeze
SHOT["credits"] = sh_credits


# ───────────────────────── сборка сцены из кадров
def resolve(sid, when, info):
    """метка кадра → секунда сцены"""
    if isinstance(when, (int, float)):
        return float(when)
    if isinstance(when, str) and when.startswith("@"):
        v = info["dur"] - info["insert"]
        return info["insert"] + float(when[1:]) * v
    return C.cue(sid, when, info["insert"] + 0.6)


def narr(sid, spec):
    """сцена-рассказ: вставка (пауза/титр) в начале, дальше кадры по меткам"""
    def fn(t, dur):
        info = C.scene_info(sid)
        lst = []
        for when, kind, args in spec:
            lst.append((resolve(sid, when, info), kind, args))
        lst.sort(key=lambda x: x[0])
        if sid not in SHOT_TIMES:
            SHOT_TIMES[sid] = [(x[0], x[1]) for x in lst]
        shots = [(t0, (lambda kind, args: (lambda tt, d: SHOT[kind](tt, d, t, sid, **args)))(kind, args)) for t0, kind, args in lst]
        f, tt, d = S0.shots(t, shots, dur)
        img = f(tt, d)
        return C.finish(img, t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.22)
    return fn


def title_then(title, spec):
    """титр блока во время вставки-паузы, потом кадры"""
    return [(0.0, "title", {"name": title})] + spec


VZ_FRAME = {12: (1.25, 0.5, 0.28), 20: (1.25, 0.5, 0.30), 21: (1.25, 0.5, 0.30), 34: (1.0, 0.5, 0.5), 35: (1.0, 0.5, 0.5)}


def vz_frame(row):
    return VZ_FRAME.get(row, (1.5, 0.5, 0.45))


def vrezka_scene(sid):
    """врезка оригинала по тайминг-данным: лицо, дата, вопрос ведущего, перевод печатается"""
    def fn(t, dur):
        info = C.scene_info(sid)
        file = info["file"]
        if file.endswith(".mp3"):
            file = "f_v%02d.mp4" % info["row"]
        pend = info.get("pending", 0.0)
        z, cx, cy = vz_frame(info["row"])
        img = S0.verica("vz_" + sid, file, max(0.0, t - pend), start=info.get("pic_start", 3.0), zoom=z, cx=cx, cy=cy, push=0.05, hand=2.5)
        if t < pend:
            img = C.fade(img, 0.4 + 0.6 * C.seg(t, pend - 0.5, pend))
        lays = [S0.cap_v(info["date"], C.seg(t, pend + 0.3, pend + 0.9))]
        if info.get("host"):
            lays.append(C.text_layer(["ВЕДУЩИЙ: " + info["host"]], "serif_i", 34, C.GREY, SAFE_X, H - 300, "ls", 0.0, a=C.seg(t, pend + 0.2, pend + 0.8)))
        olga_at = pend + (info.get("olga_at", 2.3))
        k_tr = C.seg(t, olga_at, olga_at + max(1.5, info["olga_dur"] * 0.6))
        lays.append(S0.translate_layer(info["ru"], k_tr, t))
        if info.get("final"):
            k_bw = C.seg(t, dur - 3.0, dur - 2.8)
            if k_bw > 0:
                img = Image.blend(img, img.convert("L").convert("RGB"), k_bw)
        return C.finish(C.over(img, *lays), t, dur, fi=0.25, fo=0.3, grain_k=0.03, vig=0.25)
    return fn


def register(SCENES, specs, timing_scenes):
    """specs: sid → список кадров; все сцены kind vrezka/olga из тайминга — автоматически"""
    for sc in timing_scenes:
        sid = sc["id"]
        if sc.get("kind") in ("vrezka", "olga"):
            SCENES[sid] = vrezka_scene(sid)
        elif sid in specs:
            SCENES[sid] = narr(sid, specs[sid])
        elif sc.get("kind") == "narr" or sc.get("kind") == "tail":
            # нет раскадровки — её лицо из ближайшей врезки блока (не чёрный экран)
            SCENES[sid] = narr(sid, [(0.0, "verica", {"row": sc.get("near_row", 9), "offset": 0.0, "code": sc.get("near_code", "D")})])


def events_for(sid):
    """звуки на смене кадров: первый кадр — удар, остальные — свист/щелчок по очереди"""
    ev = []
    for i, (t0, kind) in enumerate(SHOT_TIMES.get(sid, [])):
        snd = "thud" if i == 0 else ("whoosh" if kind in ("map", "eu", "timeline") else ("click" if kind in ("portrait", "foto", "video", "verica") else "swoosh"))
        ev.append((max(0.05, t0 + 0.02), snd))
        if kind in ("stamps", "counter"):
            ev.append((t0 + 0.5, "impact"))
    return ev

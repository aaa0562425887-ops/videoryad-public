#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — третий кусок: блок 3 «Откуда взялся 2028», сцены 40–64 (голос 394,35–600,65 с ≈ 3:26).

Новые приёмы этого куска (на полку после приёмки):
* СТОЛ С ТРЕМЯ ПРЕДМЕТАМИ — письмо, записка, телефон под качающейся лампой; предметы меняются местами
  («их постоянно путают»), свет выбирает один, он подъезжает к камере.
* ХРОНОМЕТР ТИТРОВ — ролик идёт по секундам: шкала 0–21 с под телефоном, красные флажки на секундах,
  где меняется строка; справа набирается протокол строк с отметкой времени.
* ЦЕПОЧКА ПЕРЕСЫЛОК — пять карточек публикаций связываются пунктиром, потом схлопываются в одну стопку.
* ДВЕ РАСШИФРОВКИ — два листа распознанного текста, расхождения подсвечены красным, слова не показаны.
* НАШ РАСЧЁТ — дата публикации + 2 = год: перекидной счётчик щёлкает 2026 → 2028, подпись «наш расчёт».
Метки СКАЗАЛ САМ · НАПИСАНО В ТИТРАХ · ПЕРЕСКАЗАЛ ДРУГОЙ — в деле.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import karta as K
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px
from scenes import rel, badge, map_bg, phone_layer, fyf_frame, fyf_bg, paper_card, silhouette, timer_layer, FYF, PH_W, PH_H, foto_bg, _foto
from scenes2 import card_in, shtamp, seam_split


def yak_or_map(tt, d, dark=0.55, zoom=0.06, cx=0.5, cy=0.5):
    """фон: фото Якутска, если скачано (его слово 10.12: больше картинок), иначе карта с кольцом"""
    if os.path.exists(C.apath(_foto("yakutsk_c"))):
        return foto_bg("yakutsk_c", tt, d, dark=dark, zoom=zoom, cx=cx, cy=cy)
    return map_bg(tt, d, "Якутск", dark=0.5, zoom=0.05, route=False)


def pcard(*a, **k):
    """бумажная карточка в RGBA — для portret_layer (paper_card отдаёт RGB)"""
    return paper_card(*a, **k).convert("RGBA")

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


K.CITIES.setdefault("Кызыл", (94.45, 51.72))

# ─────────────────────────── карточки публикаций блока 3 (снимок есть — страница; нет — типографская) ───────────────────────────
V.SHOTS.update({
    "egorov_yt_1013": ("shot_egorov_yt_1013.png", "YOUTUBE · ВИКТОР ЕГОРОВ", "13 октября 2026", "Габышев: новое предсказание", "Получил от Габышева письмо «Предсказание от шамана». Год — двадцать восьмой."),
    "egorov_tg_s": ("shot_egorov_tg_s.png", "ТЕЛЕГРАМ · ВИКТОР ЕГОРОВ", "22 октября 2026", "Фотография рукописного листка", "«Через два года будут большие события, перемены. Ваш Александр»."),
    "freeyakutia_2320": ("shot_freeyakutia_2320.png", "ТЕЛЕГРАМ · ФОНД «СВОБОДНАЯ ЯКУТИЯ»", "26 октября 2026", "Предсказание шамана", "Ролик длиной двадцать одна секунда. Более ранней публикации мы не нашли."),
    "newtuva_3365": ("shot_newtuva_3365.png", "ТЕЛЕГРАМ · НОВАЯ ТЫВА", "27 октября 2026", "Пересылка ролика", "Источник — фонд «Свободная Якутия»."),
    "volhonsky_yt": ("shot_volhonsky_yt.png", "YOUTUBE · ВОЛХОНСКИЙ", "27 октября 2026", "Разбор ролика в эфире", "Звук ролика повторён в передаче."),
    "x_mirovich": ("shot_x_mirovich.png", "X · MIROVICHMEDIA", "28 октября 2026", "Копия ролика в социальной сети Икс", "Водяной знак фонда «Свободная Якутия»."),
    "league_7467": ("shot_league_7467.png", "ТЕЛЕГРАМ · ЛИГА СВОБОДНЫХ НАЦИЙ", "октябрь 2026", "Копия ролика", "То же описание, та же запись."),
    "pryanik_5700": ("shot_pryanik_5700.png", "ТЕЛЕГРАМ · АЛЕКСЕЙ ПРЯНИШНИКОВ", "декабрь 2026", "Заседание о продлении лечения — 14 декабря", "Видео записали в больнице друзья Габышева."),
})
# окна снимков (y-центр, высота в px снимка 2160 px шириной): виджеты Телеграма — шапка канала и верх видео/текста;
# YouTube — ниже плеера (плашка «не бот» закрывает кадр): заголовок, канал, просмотры
V.SHOT_VIEW.update({"freeyakutia_2320": (240, 420), "newtuva_3365": (260, 420), "league_7467": (240, 420), "pryanik_5700": (200, 420),
                    "egorov_yt_1013": (1000, 520)})
V.SHOT_X.update({"egorov_yt_1013": 560})
for _n in ("egorov_tg_s", "volhonsky_yt", "x_mirovich"):
    V.SHOT_VIEW.setdefault(_n, (650, 1300))   # снимка нет — типографская карточка

CHAIN5 = ["freeyakutia_2320", "newtuva_3365", "volhonsky_yt", "x_mirovich", "league_7467"]
CHAIN5_WHEN = ["26.10", "27.10", "27.10", "28.10", "октябрь"]

# ─────────────────────────── стол под лампой ───────────────────────────
_tex = {}


def stol(tt, d, lx, dark=0.10, zoom=0.03):
    img = C.kb(dark_bg(seed=11, tone=(44, 40, 37)), tt / max(0.5, d), zoom, 0.5, 0.55)
    return fx.lampa(img, lx, -260.0, r=1200.0, dark=max(dark, 0.14), cone=0.8)


def envelope_tex(w=420, h=280, title=None, seal=0.0):
    """конверт: бумага, клапан, тонкая линия адреса; title — строка на конверте; seal — красный сургуч 0…1"""
    key = ("env", w, h, title, round(seal, 2))
    if key in _tex:
        return _tex[key]
    s = 2
    im = C.paper(w * s, h * s, seed=13, tone=(226, 218, 200), dark=0.0).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w * s - 1, h * s - 1], outline=(140, 128, 108, 255), width=2 * s)
    d.polygon([(0, 0), (w * s / 2, h * s * 0.56), (w * s, 0)], outline=(140, 128, 108, 255), fill=(216, 207, 188, 255))
    d.line([(0, 0), (w * s / 2, h * s * 0.56), (w * s, 0)], fill=(140, 128, 108, 255), width=2 * s)
    if title:
        # кегль подгоняется под ширину конверта — надпись не режется краями (его правило 09.12)
        px = int(h * 0.13 * s)
        while px > 10 * s and C.text_w(d, title, C.font("head", px), 0.08) > w * s * 0.86:
            px -= s
        C.tracked(d, w * s / 2, h * s * 0.80, title, C.font("head", px), (56, 50, 46, 255), 0.08, "ms")
    else:
        for i in range(2):
            d.line([(w * s * 0.25, h * s * (0.72 + i * 0.1)), (w * s * 0.75, h * s * (0.72 + i * 0.1))], fill=(170, 160, 142, 255), width=2 * s)
    if seal > 0:
        r = h * 0.11 * s * (0.6 + 0.4 * seal)
        cx, cy = w * s / 2, h * s * 0.56
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C.RED2 + (int(255 * min(1, seal * 2)),))
        d.ellipse([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6], outline=(120, 20, 18, int(255 * min(1, seal * 2))), width=2 * s)
    out = im.resize((w, h), Image.LANCZOS)
    _tex[key] = out
    return out


def note_tex(w=420, h=300):
    """листок записки — чистая бумага с линейкой; слова набираются поверх кодом (fx.typed)"""
    key = ("note", w, h)
    if key in _tex:
        return _tex[key]
    s = 2
    im = C.paper(w * s, h * s, seed=17, tone=(236, 230, 214), dark=0.0).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w * s - 1, h * s - 1], outline=(150, 140, 120, 255), width=2 * s)
    for i in range(6):
        y = h * s * (0.22 + i * 0.13)
        d.line([(w * s * 0.08, y), (w * s * 0.92, y)], fill=(200, 192, 176, 255), width=1 * s)
    out = im.resize((w, h), Image.LANCZOS)
    _tex[key] = out
    return out


PRED = [(W * 0.24, H * 0.60), (W * 0.50, H * 0.60), (W * 0.76, H * 0.60)]


def pred_pos(i, tt, swaps):
    """позиция предмета i с учётом перестановок: swaps — список секунд, когда предметы меняются местами по кругу"""
    idx = i
    x, y = PRED[idx]
    for sw in swaps:
        k = C.seg(tt, sw, sw + 0.55)
        if k <= 0:
            break
        nxt = (idx + 1) % 3
        kk = C.out_cubic(k)
        x = C.lerp(PRED[idx][0], PRED[nxt][0], kk)
        y = PRED[idx][1] - 90 * math.sin(math.pi * kk)
        if k >= 1:
            idx = nxt
    return x, y


def tri_predmeta(tt, ks, pos, lit=None, tv=5.0, sc=1.0):
    """три предмета на столе: письмо, записка, телефон; ks — появление каждого; lit — какой под светом (остальные тускнеют)"""
    lays = []
    for i in range(3):
        k = ks[i]
        if k <= 0:
            continue
        x, y = pos[i]
        a = 1.0 if lit is None or lit == i else 0.45
        if i == 0:
            lays.append(V.portret_layer(envelope_tex(int(420 * sc), int(280 * sc)), x, y, k, ang=-5.0, rise=60, a=a))
        elif i == 1:
            lays.append(V.portret_layer(note_tex(int(420 * sc), int(300 * sc)), x, y, k, ang=4.0, rise=60, a=a))
        else:
            lays.append(phone_layer(fyf_frame(tv), x, y - 20, 0.42 * sc, k, a=a))
    return lays


def pred_numbers(tt, ks, pos):
    lays = []
    for i in range(3):
        if ks[i] > 0:
            x, y = pos[i]
            lays.append(word("0%d" % (i + 1), ks[i], y - 230, 72, "head", C.RED, 0.06, x=x, anchor="ms", rise=20))
    return lays


def predmet_scene(sid, v_pred, v_name, name, idx):
    """«Предмет первый — письмо»: стол, три предмета, свет уходит на один, он подъезжает к камере, имя крупно"""
    def fn(t, dur):
        c_pred, c_name = rel(sid, v_pred), rel(sid, v_name)
        k_sel = C.seg(t, c_pred, c_pred + 0.6)
        lx = C.lerp(W * 0.5, PRED[idx][0], C.out_cubic(k_sel))
        img = stol(t, dur, lx, dark=0.08)
        pos = list(PRED)
        kk = C.out_cubic(C.seg(t, c_name, c_name + 0.7))
        pos[idx] = (C.lerp(PRED[idx][0], W * 0.36, kk), C.lerp(PRED[idx][1], H * 0.56, kk))
        others = [1.0 if j != idx else 0.0 for j in range(3)]
        chosen = [1.0 if j == idx else 0.0 for j in range(3)]
        lays = tri_predmeta(t, others, pos, lit=idx if k_sel > 0 else None, tv=5.0 + t)
        lays += tri_predmeta(t, chosen, pos, lit=idx, tv=5.0 + t, sc=1.0 + 0.6 * kk)
        if kk <= 0:
            lays += pred_numbers(t, [1.0] * 3, pos)
        lays.append(label(("ПРЕДМЕТ ПЕРВЫЙ", "ПРЕДМЕТ ВТОРОЙ", "ПРЕДМЕТ ТРЕТИЙ")[idx], C.seg(t, c_pred, c_pred + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
        lays.append(red_line(C.seg(t, c_pred, c_pred + 0.4), SAFE_X, SAFE_X + 90, 168, 3))
        kn = C.seg(t, c_name, c_name + 0.45)
        if kn > 0:
            lays.append(word(name, kn, H * 0.60, 170, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=40, maxw=W * 0.44))
        out = C.over(img, *lays).convert("RGB")
        return C.finish(flash(out, t - c_name, 0.08, 0.3) if t >= c_name else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)
    return fn


# ─────────────────────────── хронометр титров ───────────────────────────
TOTAL_FYF = 21.6
MARKS = [(1.0, "0:01", "В 2028 ГОДУ УМРЁТ ДЕМОН ПУТИН"),
         (4.0, "0:04", "ОКОНЧИТСЯ ВОЙНА С УКРАИНОЙ"),
         (6.0, "0:06", "С УКРАИНОЙ БУДЕТ ЗАКЛЮЧЁН МИР"),
         (8.0, "0:08", "ГЛОБАЛЬНЫЕ ПЕРЕМЕНЫ В РОССИИ И В МИРЕ"),
         (11.0, "0:11", "ДЕМОКРАТИЧЕСКАЯ РЕВОЛЮЦИЯ В РОССИИ"),
         (15.0, "0:15", "РОССИЯ РАСПАДЁТСЯ"),
         (17.0, "0:17", "НА СВОБОДНЫЕ ДЕМОКРАТИЧЕСКИЕ РЕСПУБЛИКИ"),
         (19.5, "0:19", "УРУЙ АЙХАЛ — ЯКУТСКОЕ БЛАГОПОЖЕЛАНИЕ")]
PHONE_CX, PHONE_CY, PHONE_SC = W * 0.27, H * 0.45, 0.72
RUL_X0, RUL_X1, RUL_Y = W * 0.09, W * 0.45, H - 120


def ruler(tv, k, hits, flags_k):
    """шкала секунд ролика под телефоном: деления, бегунок, красные флажки на секундах смены строки"""
    if k <= 0:
        return None
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    a = int(255 * C.clamp(k))
    x0, x1, y = RUL_X0, RUL_X0 + (RUL_X1 - RUL_X0) * C.out_cubic(k), RUL_Y
    d.line([(x0 * s, y * s), (x1 * s, y * s)], fill=C.GREY2 + (a,), width=2 * s)
    f = C.font("head_r", 22 * s)
    for i in range(int(TOTAL_FYF) + 1):
        x = RUL_X0 + (RUL_X1 - RUL_X0) * i / TOTAL_FYF
        if x > x1:
            break
        hh = 14 if i % 5 == 0 else 7
        d.line([(x * s, (y - hh) * s), (x * s, y * s)], fill=C.GREY + (a,), width=1 * s)
        if i % 5 == 0:
            C.tracked(d, x * s, (y + 30) * s, str(i), f, C.GREY + (a,), 0.04, "ms")
    # бегунок
    xb = RUL_X0 + (RUL_X1 - RUL_X0) * C.clamp(tv / TOTAL_FYF)
    d.rectangle([(xb - 2) * s, (y - 30) * s, (xb + 2) * s, (y + 8) * s], fill=C.WHITE + (a,))
    # флажки
    for (sec, lab, _), fk in zip(MARKS, flags_k):
        if fk <= 0:
            continue
        x = RUL_X0 + (RUL_X1 - RUL_X0) * sec / TOTAL_FYF
        kk = C.out_back(C.clamp(fk))
        hgt = 46 * kk
        d.line([(x * s, y * s), (x * s, (y - hgt) * s)], fill=C.RED + (a,), width=3 * s)
        d.polygon([(x * s, (y - hgt) * s), ((x + 26 * kk) * s, (y - hgt + 9 * kk) * s), (x * s, (y - hgt + 18 * kk) * s)], fill=C.RED + (a,))
    return C.done(lay)


def protocol(tt, rows_k, x=W * 0.52, y0=H * 0.24, step=78):
    """протокол строк титров: время красным, строка белым; появляются по очереди"""
    lays = []
    for i, ((sec, lab, txt), k) in enumerate(zip(MARKS, rows_k)):
        if k <= 0:
            continue
        y = y0 + i * step
        kk = C.out_cubic(k)
        lays.append(C.text_layer([lab], "head_r", 34, C.RED, x + 30 * (1 - kk), y, "ls", 0.04, a=k, halo=0.6))
        px = fit_px(txt, "head", 36, W - SAFE_X - (x + 120))
        lays.append(C.text_layer([txt], "head", px, C.WHITE, x + 110 + 30 * (1 - kk), y, "ls", 0.06, a=k, halo=0.6))
    return lays


def phone_frame_box(cx, cy, sc):
    w, h = PH_W * sc, PH_H * sc
    return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2


def title_box(k, cx=PHONE_CX, cy=PHONE_CY, sc=PHONE_SC):
    """красная рамка вокруг заголовка в верхней части экрана телефона"""
    if k <= 0:
        return None
    x0, y0, x1, y1 = phone_frame_box(cx, cy, sc)
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    a = int(255 * C.clamp(k))
    kk = C.out_cubic(k)
    yy0, yy1 = y0 + (y1 - y0) * 0.055, y0 + (y1 - y0) * 0.16
    xx0 = x0 + 10
    xx1 = xx0 + (x1 - x0 - 20) * kk
    d.rectangle([xx0 * s, yy0 * s, xx1 * s, yy1 * s], outline=C.RED + (a,), width=3 * s)
    return C.done(lay)


def tv_holds(tt, holds, speed=0.25, run=0.6):
    """время ролика: на каждой отметке — стоп-кадр с лёгким досмотром (speed), между отметками — скачок"""
    tv = holds[0][1]
    for c, sec in holds:
        if tt >= c:
            tv = sec + min(run, (tt - c) * speed)
    return tv


def chrono_frame(tt, d, tv, k_ruler, flags, rows, push=0.0, extra=None, k_title=0.0, dark=0.45):
    base = C.kb(fyf_bg(tv, dark), tt / max(0.5, d), 0.04, 0.3, 0.5)
    sc = PHONE_SC * (1.0 + 0.04 * push)
    lays = [phone_layer(fyf_frame(tv), PHONE_CX, PHONE_CY, sc, 1.0),
            timer_layer(tv, TOTAL_FYF, 1.0, x=RUL_X0, y=H - 190),
            ruler(tv, k_ruler, None, flags),
            title_box(k_title, sc=sc)]
    lays += protocol(tt, rows)
    if extra:
        lays += extra
    return C.over(base, *lays).convert("RGB")


# ─────────────────────────── цепочка пересылок ───────────────────────────
def chain_cards(k_list, k_collapse, k_link):
    """пять карточек в ряд (k_list — появление каждой), пунктир между ними (k_link), схлопывание в стопку (k_collapse)"""
    lays = []
    n = len(CHAIN5)
    xs = [SAFE_X + 140 + (W - 2 * SAFE_X - 280) * i / (n - 1) for i in range(n)]
    y = H * 0.56
    kc = C.out_cubic(k_collapse)
    pos = [(C.lerp(xs[i], W * 0.5 + (i - 2) * 14, kc), y + (i - 2) * 10 * kc) for i in range(n)]
    # пунктир
    if k_link > 0 and kc < 1:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        s = SS
        a = int(255 * C.clamp(k_link) * (1 - kc))
        total = xs[-1] - xs[0]
        xend = xs[0] + total * C.out_cubic(k_link)
        x = xs[0] + 120
        while x < xend - 20:
            d.line([(x * s, y * s), ((x + 18) * s, y * s)], fill=C.RED + (a,), width=4 * s)
            x += 30
        lays.append(C.done(lay))
    for i, name in enumerate(CHAIN5):
        k = k_list[i]
        if k <= 0:
            continue
        kk = C.out_back(C.clamp(k))
        card = V.page_card(name)
        cx, cy = pos[i]
        lays.append(V.card_layer(card, cx, cy + 40 * (1 - kk), scale=0.19 * (0.8 + 0.2 * kk), tilt=0.0, rot=(-3 + i * 1.5) * (1 - kc), a=min(1.0, k * 2)))
        if kc < 0.5:
            lays.append(label(CHAIN5_WHEN[i].upper(), k * (1 - 2 * kc), cy + 110, 26, C.GREY_L, x=cx, anchor="ms", track=0.3))
    return lays


# ─────────────────────────── две расшифровки ───────────────────────────
DIFF_L = [0.85, 0.6, 0.9, 0.7, 0.8, 0.55, 0.75]
DIFF_R = [0.8, 0.7, 0.9, 0.65, 0.85, 0.6, 0.7]
DIFF_IDX = [0, 1, 3, 5]      # строки, где тексты расходятся


def text_sheet(key, w, h, lens, seed):
    """лист «распознанного текста»: полосы вместо слов — слов из звука мы не приводим"""
    ck = ("sheet", key, w, h)
    if ck in _tex:
        return _tex[ck]
    s = 2
    im = C.paper(w * s, h * s, seed=seed, tone=(230, 226, 216), dark=0.0).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w * s - 1, h * s - 1], outline=(140, 134, 120, 255), width=2 * s)
    m = 30 * s
    y = m + 40 * s
    for ln in lens:
        d.rectangle([m, y, m + (w * s - 2 * m) * ln, y + 14 * s], fill=(120, 116, 110, 255))
        y += 36 * s
    out = im.resize((w, h), Image.LANCZOS)
    _tex[ck] = out
    return out


def sheets(k_in, k_diff, k_name, k_redact, lx=W * 0.30, rx=W * 0.70, cy=H * 0.56, w=440, h=330):
    lays = []
    for j, (x, lens, seed, head) in enumerate(((lx, DIFF_L, 23, "ПРОГРАММА ПЕРВАЯ"), (rx, DIFF_R, 29, "ПРОГРАММА ВТОРАЯ"))):
        tex = text_sheet(j, w, h, lens, seed)
        lays.append(V.portret_layer(tex, x, cy, k_in, ang=(-2.0 if j == 0 else 2.5), rise=50))
        lays.append(label(head, C.seg(k_in, 0.5, 1.0), cy - h / 2 - 26, 26, C.GREY_L, x=x, anchor="ms", track=0.3))
    if k_in >= 1 and (k_diff > 0 or k_name > 0 or k_redact > 0):
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        s = SS
        for j, (x, lens) in enumerate(((lx, DIFF_L), (rx, DIFF_R))):
            x0 = x - w / 2 + 30
            y0 = cy - h / 2 + 40
            for n, i in enumerate(DIFF_IDX):
                kd = C.seg(k_diff, n * 0.2, n * 0.2 + 0.4)
                if kd <= 0:
                    continue
                y = y0 + i * 36
                ln = lens[i]
                d.rectangle([x0 * s, (y - 4) * s, (x0 + (w - 60) * ln * C.out_cubic(kd)) * s, (y + 18) * s], fill=C.RED + (int(110 * kd),))
            if k_name > 0:
                kk = C.out_cubic(k_name)
                d.rectangle([(x0 - 6) * s, (y0 - 10) * s, (x0 + 110 * kk) * s, (y0 + 24) * s], outline=C.RED + (int(255 * k_name),), width=3 * s)
            if k_redact > 0:
                kr = C.out_cubic(k_redact)
                d.rectangle([(x - w / 2 + 12) * s, (cy - h / 2 + 12) * s, (x - w / 2 + 12 + (w - 24) * kr) * s, (cy + h / 2 - 12) * s], fill=(10, 10, 12, int(235 * min(1, k_redact * 2))))
        lays.append(C.done(lay))
    if k_name > 0:
        lays.append(C.text_layer(["≠"], "head", 150, C.RED, W * 0.5, cy + 50, "ms", 0.0, a=k_name, halo=0.5))
    return lays


# ═════════════════════════ 40 · главный вопрос этого года · откуда 2028 ═════════════════════════
@scene("40")
def s40(t, dur):
    c_glav = rel("40", 394.45)
    c_otk = rel("40", 396.1)
    c_28 = rel("40", 397.0)
    fr = fyf_frame(21.5)
    img = C.kb(fyf_bg(21.5, 0.35), t / max(1, dur), 0.05, 0.5, 0.5)
    k28 = C.seg(t, c_28, c_28 + 0.9)
    lays = [phone_layer(fr, W * 0.14, H * 0.5, 0.55, 1.0, a=0.8),
            label("ГЛАВНЫЙ ВОПРОС ЭТОГО ГОДА", C.seg(t, c_glav, c_glav + 0.4), 150, 40, C.WHITE, x=W * 0.62, anchor="ms", track=0.4),
            red_line(C.seg(t, c_glav, c_glav + 0.4), W * 0.62 - 45, W * 0.62 + 45, 168, 3),
            word("ОТКУДА ВЗЯЛСЯ", C.seg(t, c_otk, c_otk + 0.4), H * 0.5 - 200, 90, "head", C.WHITE, 0.1, x=W * 0.62, anchor="ms", rise=24)]
    if k28 > 0:
        lays.append(V.cifry(k28, t, px=420, text="2028", glow=1.0 if k28 >= 1 else 0.5 * k28))
        lays.append(C.text_layer(["?"], "head", 260, C.RED, W * 0.5 + 540, H * 0.5 + 100, "ms", 0.0, a=C.seg(t, c_28 + 0.7, c_28 + 1.0)))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_28, 0.08, 0.35) if t >= c_28 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 41 · три разных предмета · их постоянно путают ═════════════════════════
@scene("41")
def s41(t, dur):
    c_pod = rel("41", 398.4)
    c_tri = rel("41", 399.2)
    c_put = rel("41", 400.9)
    lx, _ = fx.lampa_pos(t, W * 0.5, 380.0, 3.6)
    img = stol(t, dur, lx, dark=0.08)
    ks = [C.seg(t, c_tri + i * 0.22, c_tri + i * 0.22 + 0.5) for i in range(3)]
    swaps = [c_put, c_put + 0.7]
    pos = [pred_pos(i, t, swaps) for i in range(3)]
    lays = tri_predmeta(t, ks, pos, tv=3.0 + t)
    lays += pred_numbers(t, ks, pos)
    lays.append(label("ПОД ЭТОЙ ДАТОЙ ХОДЯТ", C.seg(t, c_pod, c_pod + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    lays.append(red_line(C.seg(t, c_pod, c_pod + 0.4), SAFE_X, SAFE_X + 90, 168, 3))
    lays.append(word("ТРИ РАЗНЫХ ПРЕДМЕТА", C.seg(t, c_tri, c_tri + 0.45), H * 0.26, 96, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=26))
    kp = C.seg(t, c_put, c_put + 0.4)
    if kp > 0:
        lays.append(label("ИХ ПОСТОЯННО ПУТАЮТ", kp, H - 110, 32, C.GREY_L, track=0.35))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_tri, c_tri + 0.22, c_tri + 0.44):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 42 · предмет первый — письмо ═════════════════════════
SCENES["42"] = predmet_scene("42", 400.95, 403.32, "ПИСЬМО", 0)


# ═════════════════════════ 43 · 13 октября · Егоров · письмо «Предсказание от шамана» · 28 ═════════════════════════
@scene("43")
def s43(t, dur):
    c_13 = rel("43", 404.47)
    c_eg = rel("43", 407.07)
    c_soob = rel("43", 408.9)
    c_pismo = rel("43", 411.6)
    c_nazv = rel("43", 413.05)
    c_god = rel("43", 414.9)
    c_28 = rel("43", 415.97)
    img = map_bg(t, dur, "Якутск", dark=0.5, zoom=0.05, route=False)
    k_env = C.seg(t, c_pismo, c_pismo + 0.6)
    k_titl = C.seg(t, c_nazv, c_nazv + 0.5)
    lays = [K.date_tag("13 ОКТЯБРЯ 2026", C.seg(t, c_13, c_13 + 0.4)),
            label("ВИКТОР ЕГОРОВ · СОРАТНИК", C.seg(t, c_eg, c_eg + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_eg, c_eg + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("pereskaz", C.seg(t, c_soob, c_soob + 0.5), SAFE_X + 230, 215, px=30)]
    lays += card_in("egorov_yt_1013", t, c_eg + 0.2, W * 0.70, H * 0.56, scale=0.56, side=1)
    if k_env > 0:
        tex = envelope_tex(520, 350, title="ПРЕДСКАЗАНИЕ ОТ ШАМАНА" if k_titl >= 1 else None)
        lays.append(V.portret_layer(tex, W * 0.28, H * 0.60, k_env, ang=-4.0, rise=70))
        lays.append(label("ПОЛУЧИЛ ОТ ГАБЫШЕВА ПИСЬМО", C.seg(t, c_pismo, c_pismo + 0.4), H * 0.60 + 230, 28, C.GREY_L, x=W * 0.28, anchor="ms", track=0.3))
    k28 = C.seg(t, c_28, c_28 + 0.6)
    if C.seg(t, c_god, c_god + 0.3) > 0:
        lays.append(label("НАЗЫВАЕТ ГОД", C.seg(t, c_god, c_god + 0.3), H * 0.33, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35))
    if k28 > 0:
        lays.append(word("2028", k28, H * 0.33 + 150, 170, "head", C.WHITE, 0.04, x=W * 0.70, anchor="ms", rise=30))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_28, 0.08, 0.3) if t >= c_28 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 44 · крупный перелом · подробности не читает · письма не видели ═════════════════════════
@scene("44")
def s44(t, dur):
    c_per = rel("44", 417.17)
    c_podr = rel("44", 419.89)
    c_otk = rel("44", 421.3)
    c_pere = rel("44", 422.93)
    c_nevid = rel("44", 423.19)
    c_tekst = rel("44", 424.3)
    lx, _ = fx.lampa_pos(t, W * 0.42, 160.0, 4.0)
    img = stol(t, dur, lx, dark=0.08, zoom=0.04)
    k_seal = C.seg(t, c_otk, c_otk + 0.5)
    tex = envelope_tex(620, 410, title="ПРЕДСКАЗАНИЕ ОТ ШАМАНА", seal=k_seal)
    lays = [V.portret_layer(tex, W * 0.32, H * 0.58, 1.0, ang=-3.0, rise=0),
            label("ГОВОРИТ О КРУПНОМ ПЕРЕЛОМЕ", C.seg(t, c_per, c_per + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_per, c_per + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kp = C.seg(t, c_podr, c_podr + 0.4)
    if kp > 0:
        lays.append(word("ПОДРОБНОСТИ", kp, H * 0.42, 86, "head", C.WHITE, 0.08, x=W * 0.70, anchor="ms", rise=22, maxw=W * 0.38))
    ko = C.seg(t, c_otk, c_otk + 0.4)
    if ko > 0:
        lays.append(word("ЧИТАТЬ ОТКАЗЫВАЕТСЯ", ko, H * 0.42 + 90, 70, "head", C.GREY_L, 0.08, x=W * 0.70, anchor="ms", rise=22, maxw=W * 0.38))
    lays.append(badge("pereskaz", C.seg(t, c_pere, c_pere + 0.5), W * 0.70, H * 0.62, px=40))
    kn = C.seg(t, c_nevid, c_nevid + 0.4)
    if kn > 0:
        lays.append(word("ПИСЬМА МЫ НЕ ВИДЕЛИ", kn, H * 0.84, 64, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.55))
    kt = C.seg(t, c_tekst, c_tekst + 0.4)
    if kt > 0:
        lays.append(label("ТЕКСТ НЕ ОПУБЛИКОВАН", kt, H * 0.84 + 48, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
        for j in range(2):
            kq = C.seg(t, c_tekst + 0.3 + j * 0.2, c_tekst + 0.6 + j * 0.2)
            if kq > 0:
                lays.append(C.text_layer(["?"], "head", int(90 * (1.6 - 0.6 * C.out_cubic(kq))), C.RED, W * 0.32 + 230 + j * 90, H * 0.58 - 160, "ms", 0.0, a=kq))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_otk, 0.08, 0.25) if t >= c_otk else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 45 · предмет второй — записка ═════════════════════════
SCENES["45"] = predmet_scene("45", 425.88, 426.55, "ЗАПИСКА", 1)


# ═════════════════════════ 46 · 21 октября · навещает · публикует фото листка · «через два года…» ═════════════════════════
NOTE_CX, NOTE_CY, NOTE_W, NOTE_H = W * 0.62, H * 0.56, 820, 560


def note_typed(tt, k1, k2, k3, cx=NOTE_CX, cy=NOTE_CY, w=NOTE_W, h=NOTE_H, t=0.0):
    """слова записки набираются на листке: две строки и подпись"""
    x = cx - w / 2 + w * 0.09
    y1 = cy - h / 2 + h * 0.26
    lays = []
    if k1 > 0:
        lays.append(fx.typed("через два года будут", k1, "serif_i", 54, (54, 48, 44), x, y1, 0.0, k1 < 1, t))
    if k2 > 0:
        lays.append(fx.typed("большие события, перемены", k2, "serif_i", 54, (54, 48, 44), x, y1 + h * 0.13, 0.0, k2 < 1, t))
    if k3 > 0:
        lays.append(fx.typed("Ваш Александр", k3, "serif_i", 54, (54, 48, 44), x + w * 0.38, y1 + h * 0.39, 0.0, k3 < 1, t))
    return lays


@scene("46")
def s46(t, dur):
    c_21 = rel("46", 427.40)
    c_nav = rel("46", 430.29)
    c_publ = rel("46", 431.88)
    c_foto = rel("46", 432.7)
    c_nap = rel("46", 434.6)
    c_cherez = rel("46", 435.3)
    c_bol = rel("46", 437.0)

    def a_visit(tt, d):
        img = yak_or_map(tt, d)
        lays = [K.date_tag("21 ОКТЯБРЯ 2026", C.seg(tt, 0.0, 0.4), sub="по его словам"),
                label("ЕГОРОВ НАВЕЩАЕТ ГАБЫШЕВА", C.seg(tt, c_nav - c_21, c_nav - c_21 + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, c_nav - c_21, c_nav - c_21 + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                badge("pereskaz", C.seg(tt, 0.9, 1.4), SAFE_X + 230, 215, px=30),
                silhouette(C.seg(tt, 0.2, 0.7), W * 0.40, H * 0.58, 420),
                silhouette(C.seg(tt, c_nav - c_21, c_nav - c_21 + 0.5), W * 0.60, H * 0.58, 420, q=False)]
        return C.over(img, *lays).convert("RGB")

    def b_note(tt, d):
        lx, _ = fx.lampa_pos(tt, W * 0.6, 120.0, 4.2)
        img = stol(tt, d, lx, dark=0.08, zoom=0.04)
        k_in = C.seg(tt, 0.0, 0.6)
        lays = [V.portret_layer(note_tex(NOTE_W, NOTE_H), NOTE_CX, NOTE_CY, k_in, ang=2.0, rise=80),
                label("НА СЛЕДУЮЩИЙ ДЕНЬ ПУБЛИКУЕТ ФОТОГРАФИЮ ЛИСТКА", C.seg(tt, c_foto - c_publ, c_foto - c_publ + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, c_foto - c_publ, c_foto - c_publ + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        lays += card_in("egorov_tg_s", tt, c_foto - c_publ + 0.2, W * 0.17, H * 0.60, scale=0.30, side=-1) if k_in >= 1 else []
        kn = C.seg(tt, c_nap - c_publ, c_nap - c_publ + 0.3)
        if kn > 0:
            lays.append(label("НА НЁМ НАПИСАНО", kn, H * 0.56 - NOTE_H / 2 - 26, 28, C.GREY_L, x=NOTE_CX, anchor="ms", track=0.35))
        lays += note_typed(tt, C.seg(tt, c_cherez - c_publ, c_cherez - c_publ + 1.3), C.seg(tt, c_bol - c_publ, c_bol - c_publ + 1.4), 0.0, t=tt)
        out = C.over(img, *lays).convert("RGB")
        return flash(out, tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_visit), (c_publ, b_note)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 47 · «Ваш Александр» · даты нет · года нет · 28 получается… ═════════════════════════
@scene("47")
def s47(t, dur):
    c_podp = rel("47", 438.69)
    c_daty = rel("47", 441.0)
    c_net = rel("47", 442.37)
    c_goda = rel("47", 442.8)
    c_net2 = rel("47", 444.6)
    c_28 = rel("47", 445.57)
    c_pol = rel("47", 446.0)
    lx, _ = fx.lampa_pos(t, W * 0.6, 120.0, 4.2, 1.0)
    img = stol(t, dur, lx, dark=0.08, zoom=0.03)
    lays = [V.portret_layer(note_tex(NOTE_W, NOTE_H), NOTE_CX, NOTE_CY, 1.0, ang=2.0, rise=0)]
    lays += note_typed(t, 1.0, 1.0, C.seg(t, c_podp, c_podp + 1.0), t=t)
    # сканирующая рамка ищет дату — не находит
    ks = C.seg(t, c_daty, c_net)
    if 0 < ks < 1:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        y = NOTE_CY - NOTE_H / 2 + 40 + (NOTE_H - 80) * ks
        d.rectangle([(NOTE_CX - NOTE_W / 2 + 30) * SS, (y - 22) * SS, (NOTE_CX + NOTE_W / 2 - 30) * SS, (y + 22) * SS], outline=C.RED + (200,), width=3 * SS)
        lays.append(C.done(lay))
    lays.append(label("ПОДПИСЬ", C.seg(t, c_podp, c_podp + 0.3), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    lays.append(red_line(C.seg(t, c_podp, c_podp + 0.3), SAFE_X, SAFE_X + 90, 168, 3))
    items = [("ДАТЫ НА ЛИСТКЕ", c_daty, "НЕТ", c_net), ("ГОДА ЦИФРАМИ", c_goda, "ТОЖЕ НЕТ", c_net2)]
    for i, (a, ca, b, cb) in enumerate(items):
        ka, kb_ = C.seg(t, ca, ca + 0.4), C.seg(t, cb, cb + 0.4)
        y = H * 0.36 + i * 200
        if ka > 0:
            lays.append(word(a, ka, y, 60, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.34))
        if kb_ > 0:
            lays.append(word(b, kb_, y + 90, 96, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=22, maxw=W * 0.34))
            lays.append(red_line(kb_, SAFE_X, SAFE_X + 220, y + 110, 6))
    k28 = C.seg(t, c_28, c_28 + 0.4)
    if k28 > 0:
        lays.append(word("2028", k28, H * 0.86, 120, "head", C.GREY2, 0.04, x=SAFE_X, anchor="ls", rise=24))
        lays.append(label("ПОЛУЧАЕТСЯ…", C.seg(t, c_pol, c_pol + 0.4), H * 0.86 + 44, 30, C.GREY_L, x=SAFE_X + 330, anchor="ls", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_net, c_net2):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 48 · наш расчёт: 22.10.2026 + 2 = 2028 · не слова автора ═════════════════════════
@scene("48")
def s48(t, dur):
    c_tolko = rel("48", 446.59)
    c_prib = rel("48", 447.5)
    c_date = rel("48", 448.6)
    c_eto = rel("48", 449.73)
    c_nash = rel("48", 450.1)
    c_ne = rel("48", 451.3)
    lx, _ = fx.lampa_pos(t, W * 0.5, 100.0, 4.5, 2.0)
    img = stol(t, dur, lx, dark=0.08, zoom=0.03)
    kk = C.out_cubic(C.seg(t, 0.0, 0.6))
    ncx = C.lerp(NOTE_CX, W * 0.22, kk)
    lays = [V.portret_layer(note_tex(NOTE_W, NOTE_H), ncx, NOTE_CY, 1.0, ang=2.0, rise=0)]
    lays += note_typed(t, 1.0, 1.0, 1.0, cx=ncx)
    lays.append(label("ТОЛЬКО ЕСЛИ ПРИБАВИТЬ ДВА К ДАТЕ ПУБЛИКАЦИИ", C.seg(t, c_tolko, c_tolko + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3))
    lays.append(red_line(C.seg(t, c_tolko, c_tolko + 0.4), SAFE_X, SAFE_X + 90, 168, 3))
    xr = W * 0.66
    kd = C.seg(t, c_prib, c_prib + 0.4)
    if kd > 0:
        lays.append(word("22.10.2026", kd, H * 0.42, 96, "head_r", C.WHITE, 0.04, x=xr, anchor="ms", rise=24))
        lays.append(label("ДАТА ПУБЛИКАЦИИ", kd, H * 0.42 - 100, 28, C.GREY_L, x=xr, anchor="ms", track=0.35))
    kp = C.seg(t, c_date, c_date + 0.4)
    if kp > 0:
        lays.append(word("+ 2 ГОДА", kp, H * 0.42 + 110, 72, "head", C.RED, 0.06, x=xr, anchor="ms", rise=20))
        lays.append(red_line(kp, xr - 300, xr + 300, H * 0.42 + 150, 4))
    kf = C.seg(t, c_date + 0.5, c_eto + 0.3)
    if kf > 0:
        lays.append(fx.flip_number(["2026", "2027", "2028"], kf, xr, H * 0.42 + 290, px=200, color=C.WHITE))
    kn = C.seg(t, c_nash, c_nash + 0.4)
    if kn > 0:
        lays.append(shtamp("НАШ РАСЧЁТ", kn, xr + 20, H * 0.42 + 440, angle=-7.0, px=56))
    kne = C.seg(t, c_ne, c_ne + 0.4)
    if kne > 0:
        lays.append(label("НЕ СЛОВА АВТОРА", kne, H - 110, 32, C.GREY_L, x=xr, anchor="ms", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_nash, 0.08, 0.25) if t >= c_nash else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 49 · предмет третий — ролик ═════════════════════════
SCENES["49"] = predmet_scene("49", 453.83, 455.1, "РОЛИК", 2)


# ═════════════════════════ 50 · 26 октября · фонд «Свободная Якутия» · Новая Тыва · Икс ═════════════════════════
@scene("50")
def s50(t, dur):
    c_26 = rel("50", 457.68)
    c_tg = rel("50", 459.0)
    c_ran = rel("50", 461.12)
    c_nazav = rel("50", 463.0)
    c_tyva = rel("50", 464.0)
    c_x = rel("50", 465.04)
    c_iks = rel("50", 466.6)

    def a_fond(tt, d):
        img = map_bg(tt, d, "Якутск", dark=0.5, zoom=0.05, route=False)
        lays = [K.date_tag("26 ОКТЯБРЯ 2026", C.seg(tt, 0.0, 0.4)),
                label("ТЕЛЕГРАМ · ФОНД «СВОБОДНАЯ ЯКУТИЯ»", C.seg(tt, c_tg - c_26, c_tg - c_26 + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, c_tg - c_26, c_tg - c_26 + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        lays += card_in("freeyakutia_2320", tt, c_tg - c_26 + 0.1, W * 0.34, H * 0.58, scale=0.58, side=-1)
        lays.append(phone_layer(fyf_frame(2.0 + tt), W * 0.78, H * 0.56, 0.5, C.seg(tt, 0.1, 0.6)))
        kr = C.seg(tt, c_ran - c_26, c_ran - c_26 + 0.4)
        if kr > 0:
            lays.append(word("БОЛЕЕ РАННЕЙ ПУБЛИКАЦИИ", kr, H * 0.84, 56, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.5))
            lays.append(word("МЫ НЕ НАШЛИ", C.seg(tt, c_ran - c_26 + 0.3, c_ran - c_26 + 0.7), H * 0.84 + 64, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.5))
        return C.over(img, *lays).convert("RGB")

    def b_chain(tt, d):
        img = map_bg(tt, d, "Кызыл", dark=0.5, zoom=0.05, route=False)
        kx = C.seg(tt, c_x - c_nazav, c_x - c_nazav + 0.4)
        lays = [K.date_tag("28 ОКТЯБРЯ" if kx > 0 else "27 ОКТЯБРЯ", C.seg(tt, 0.0, 0.4), sub="ещё через день" if kx > 0 else "назавтра")]
        lays.append(V.card_layer(V.page_card("freeyakutia_2320"), W * 0.20, H * 0.56, scale=0.30, tilt=0.0, rot=-3.0, a=0.8))
        lays += card_in("newtuva_3365", tt, c_tyva - c_nazav, W * 0.50, H * 0.56, scale=0.40, side=1)
        lays += card_in("x_mirovich", tt, c_x - c_nazav + 0.1, W * 0.80, H * 0.56, scale=0.40, side=1)
        # пунктир между карточками
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        for (xa, xb, k) in ((W * 0.20 + 200, W * 0.50 - 260, C.seg(tt, c_tyva - c_nazav + 0.2, c_tyva - c_nazav + 0.7)),
                            (W * 0.50 + 260, W * 0.80 - 260, C.seg(tt, c_x - c_nazav + 0.3, c_x - c_nazav + 0.8))):
            if k <= 0:
                continue
            x = xa
            xe = xa + (xb - xa) * C.out_cubic(k)
            while x < xe:
                dd.line([(x * SS, H * 0.56 * SS), ((x + 18) * SS, H * 0.56 * SS)], fill=C.RED + (255,), width=4 * SS)
                x += 30
        lays.append(C.done(lay))
        lays.append(label("НАЗАВТРА РОЛИК ПОВТОРЯЕТ «НОВАЯ ТЫВА»", C.seg(tt, 0.0, 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3))
        lays.append(red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3))
        ki = C.seg(tt, c_iks - c_nazav, c_iks - c_nazav + 0.4)
        if ki > 0:
            lays.append(word("В СОЦИАЛЬНОЙ СЕТИ ИКС", ki, H * 0.86, 60, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.6))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_fond), (c_nazav, b_chain)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 51 · пять публикаций — не пять источников, а одна цепочка ═════════════════════════
@scene("51")
def s51(t, dur):
    c_pyat = rel("51", 467.74)
    c_ne = rel("51", 468.80)
    c_odna = rel("51", 470.31)
    c_cep = rel("51", 471.4)
    img = C.kb(fyf_bg(8.0 + t * 0.3, 0.6), t / max(0.5, dur), 0.04, 0.5, 0.5)
    ks = [C.seg(t, c_pyat + i * 0.14, c_pyat + i * 0.14 + 0.4) for i in range(5)]
    k_link = C.seg(t, c_pyat + 0.6, c_ne + 0.4)
    k_col = C.seg(t, c_odna, c_odna + 0.7)
    lays = chain_cards(ks, k_col, k_link)
    lays.append(label("ПЯТЬ ПУБЛИКАЦИЙ", C.seg(t, c_pyat, c_pyat + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    lays.append(red_line(C.seg(t, c_pyat, c_pyat + 0.4), SAFE_X, SAFE_X + 90, 168, 3))
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(word("НЕ ПЯТЬ ИСТОЧНИКОВ", kn, H * 0.30, 80, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=22))
    ko = C.seg(t, c_odna, c_odna + 0.45)
    if ko > 0:
        lays.append(word("ОДНА ЦЕПОЧКА", ko, H * 0.86, 130, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=30))
        lays.append(red_line(C.seg(t, c_cep, c_cep + 0.5), W * 0.5 - 420, W * 0.5 + 420, H * 0.86 + 24, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_odna, 0.08, 0.3) if t >= c_odna else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 52 · впереди две загадки: 36 месяцев · газета 2013 · до первой — несколько минут ═════════════════════════
@scene("52")
def s52(t, dur):
    c_vper = rel("52", 473.36)
    c_36 = rel("52", 474.3)
    c_gaz = rel("52", 475.5)
    c_do = rel("52", 476.79)
    c_min = rel("52", 477.6)
    lx, _ = fx.lampa_pos(t, W * 0.5, 420.0, 3.2)
    img = stol(t, dur, lx, dark=0.08, zoom=0.04)
    c36 = pcard("z36", 520, 600, ["месяцев"], big="36", seed=12)
    cgz = pcard("z2013", 520, 600, ["газета"], big="2013", seed=14)
    lays = [label("ВПЕРЕДИ ЕЩЁ ДВЕ ЗАГАДКИ", C.seg(t, c_vper, c_vper + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vper, c_vper + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(c36, W * 0.33, H * 0.58, C.seg(t, c_36, c_36 + 0.6), ang=-4.0, rise=80),
            V.portret_layer(cgz, W * 0.67, H * 0.58, C.seg(t, c_gaz, c_gaz + 0.6), ang=3.0, rise=80)]
    for j, (x, c) in enumerate(((W * 0.33, c_36), (W * 0.67, c_gaz))):
        kq = C.seg(t, c + 0.5, c + 0.8)
        if kq > 0:
            lays.append(C.text_layer(["?"], "head", int(140 * (1.6 - 0.6 * C.out_cubic(kq))), C.RED, x + 210, H * 0.58 - 230, "ms", 0.0, a=kq))
    kd = C.seg(t, c_do, c_do + 0.4)
    if kd > 0:
        lays.append(word("ДО ПЕРВОЙ — НЕСКОЛЬКО МИНУТ", kd, H - 110, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.8))
    # стрелка часов бежит
    km = C.seg(t, c_min, c_min + 1.2)
    if km > 0:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        cx, cy, r = W - SAFE_X - 70, 180, 54
        d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], outline=C.WHITE + (int(255 * min(1, km * 3)),), width=3 * SS)
        ang = -math.pi / 2 + 2 * math.pi * km * 1.5
        d.line([(cx * SS, cy * SS), ((cx + r * 0.8 * math.cos(ang)) * SS, (cy + r * 0.8 * math.sin(ang)) * SS)], fill=C.RED + (255,), width=4 * SS)
        lays.append(C.done(lay))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 53 · теперь по секундам · заголовок стоит всё время ═════════════════════════
@scene("53")
def s53(t, dur):
    c_sek = rel("53", 478.80)
    c_vverhu = rel("53", 479.44)
    c_zag = rel("53", 481.6)
    c_pod = rel("53", 482.9)
    tv = C.clamp(t * 0.25, 0.0, 0.95)
    k_r = C.seg(t, c_sek, c_sek + 0.8)
    extra = [label("ТЕПЕРЬ ПО СЕКУНДАМ", C.seg(t, c_sek, c_sek + 0.4), 150, 40, C.WHITE, x=W * 0.52, anchor="ls", track=0.35),
             red_line(C.seg(t, c_sek, c_sek + 0.4), W * 0.52, W * 0.52 + 90, 168, 3),
             badge("titry", C.seg(t, c_vverhu, c_vverhu + 0.5), W * 0.52 + 150, 240, px=36)]
    kz = C.seg(t, c_zag, c_zag + 0.45)
    if kz > 0:
        extra.append(word("«ПРЕДСКАЗАНИЕ ШАМАНА»", kz, H * 0.46, 64, "head", C.WHITE, 0.06, x=W * 0.52, anchor="ls", rise=20, maxw=W * 0.44))
        extra.append(label("ЗАГОЛОВОК СТОИТ ВСЁ ВРЕМЯ", C.seg(t, c_zag + 0.3, c_zag + 0.7), H * 0.46 + 50, 30, C.GREY_L, x=W * 0.52, anchor="ls", track=0.3))
    kp = C.seg(t, c_pod, c_pod + 0.4)
    if kp > 0:
        extra.append(word("ПОД НИМ МЕНЯЮТСЯ СТРОКИ", kp, H * 0.70, 56, "head", C.GREY_L, 0.08, x=W * 0.52, anchor="ls", rise=18, maxw=W * 0.44))
    out = chrono_frame(t, dur, tv, k_r, [0.0] * 8, [0.0] * 8, push=C.seg(t, 0, dur), extra=extra, k_title=C.seg(t, c_vverhu, c_vverhu + 0.6))
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


def chrono_scene(sid, holds_v, idx0):
    """сцены 54–55: стоп-кадры по отметкам (секунда голоса → секунда ролика), флажки и протокол"""
    def fn(t, dur):
        holds = [(rel(sid, v), sec) for v, sec in holds_v]
        tv = tv_holds(t, holds)
        flags = [1.0] * idx0 + [C.seg(t, c, c + 0.5) for c, _ in holds] + [0.0] * (8 - idx0 - len(holds))
        rows = [1.0] * idx0 + [C.seg(t, c + 0.15, c + 0.55) for c, _ in holds] + [0.0] * (8 - idx0 - len(holds))
        out = chrono_frame(t, dur, tv, 1.0, flags, rows, push=0.5 + 0.5 * math.sin(t * 0.8), k_title=1.0)
        for c, _ in holds:
            if c > 0 and c <= t < c + 0.08:
                out = flash(out, t - c, 0.08, 0.3)
        return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)
    return fn


SCENES["54"] = chrono_scene("54", [(484.79, 1.0), (487.3, 4.0), (490.4, 6.0)], 0)
SCENES["55"] = chrono_scene("55", [(493.52, 8.0), (496.55, 11.0), (499.95, 15.0), (503.2, 17.0)], 3)


# ═════════════════════════ 56 · «Уруй Айхал» · всё это титры · наложил монтажёр · а что в звуке? ═════════════════════════
@scene("56")
def s56(t, dur):
    c_uruy = rel("56", 507.60)
    c_vse = rel("56", 511.25)
    c_titry = rel("56", 511.8)
    c_nal = rel("56", 512.88)
    c_zvuk = rel("56", 515.0)
    tv = tv_holds(t, [(0.0, 19.5)], speed=0.4, run=2.0)
    flags = [1.0] * 7 + [C.seg(t, c_uruy, c_uruy + 0.5)]
    rows = [1.0] * 7 + [C.seg(t, c_uruy + 0.15, c_uruy + 0.55)]
    extra = []
    kt = C.seg(t, c_titry, c_titry + 0.5)
    if kt > 0:
        extra.append(badge("titry", kt, W * 0.73, H * 0.12, px=48, scale=1.2))
        for i in range(8):
            ks = C.seg(t, c_titry + 0.1 + i * 0.06, c_titry + 0.4 + i * 0.06)
            if ks > 0:
                extra.append(red_line(ks, W * 0.52, W - SAFE_X, H * 0.24 + i * 78 - 14, 2, 140))
    kn = C.seg(t, c_nal, c_nal + 0.4)
    if kn > 0:
        extra.append(word("ИХ НАЛОЖИЛ ТОТ, КТО МОНТИРОВАЛ", kn, H * 0.80, 44, "head", C.WHITE, 0.08, x=W * 0.52, anchor="ls", rise=18, maxw=W * 0.46))
    kz = C.seg(t, c_zvuk, c_zvuk + 0.5)
    if kz > 0:
        env = V.envelope(FYF, 0.0, TOTAL_FYF)
        extra.append(C.alpha(V.oscillo([(env, 0.0, C.RED)], tv, H - 80, 28, W * 0.52, W - SAFE_X, window=4.0), kz))
        extra.append(label("А ЧТО В САМОМ ЗВУКЕ?", kz, H - 130, 34, C.WHITE, x=W * 0.52, anchor="ls", track=0.35))
    out = chrono_frame(t, dur, tv, 1.0, flags, rows, push=0.5, extra=extra, k_title=1.0)
    return C.finish(flash(out, t - c_titry, 0.08, 0.3) if t >= c_titry else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 57 · две программы · два разных текста · имя по-разному · не как в титрах · чей голос? ═════════════════════════
@scene("57")
def s57(t, dur):
    c_prop = rel("57", 516.09)
    c_dve = rel("57", 517.4)
    c_vyshlo = rel("57", 519.6)
    c_imya = rel("57", 521.76)
    c_obe = rel("57", 524.28)
    c_netak = rel("57", 525.6)
    c_chey = rel("57", 527.44)
    env = V.envelope(FYF, 0.0, TOTAL_FYF)

    def a_sheets(tt, d):
        img = C.kb(dark_bg(seed=19, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [V.oscillo([(env, 0.0, C.RED)], tt * 1.4, H * 0.14, 40, SAFE_X, W - SAFE_X, window=6.0),
                label("ДОРОЖКА РОЛИКА — ЧЕРЕЗ ДВЕ ПРОГРАММЫ РАСПОЗНАВАНИЯ РЕЧИ", C.seg(tt, c_prop, c_prop + 0.4), H * 0.14 + 80, 30, C.GREY_L, track=0.3)]
        lays += sheets(C.seg(tt, c_dve, c_dve + 0.7), C.seg(tt, c_vyshlo, c_vyshlo + 1.0), C.seg(tt, c_imya, c_imya + 0.5), 0.0)
        kv = C.seg(tt, c_vyshlo, c_vyshlo + 0.4)
        if kv > 0:
            lays.append(word("ДВА РАЗНЫХ ТЕКСТА", kv, H * 0.30, 72, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
        ki = C.seg(tt, c_imya, c_imya + 0.4)
        if ki > 0:
            lays.append(label("ДАЖЕ ИМЯ В ПЕРВОЙ ФРАЗЕ — ПО-РАЗНОМУ", ki, H * 0.82, 32, C.WHITE, track=0.35))
        ko = C.seg(tt, c_obe, c_obe + 0.5)
        if ko > 0:
            lays.append(badge("titry", ko, W * 0.5, H * 0.90, px=34))
            for sx in (-260, 260):
                lays.append(C.text_layer(["≠"], "head", 70, C.RED, W * 0.5 + sx, H * 0.90 + 24, "ms", 0.0, a=C.seg(tt, c_netak, c_netak + 0.3)))
        out = C.over(img, *lays).convert("RGB")
        return flash(out, tt - c_vyshlo, 0.08, 0.3) if tt >= c_vyshlo else out

    def b_golos(tt, d):
        img = C.kb(dark_bg(seed=19, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        kc = C.seg(tt, 0.0, 0.5)
        lays = [V.oscillo([(env, 0.0, C.RED)], (c_chey + tt) * 1.4, H * 0.14, 40, SAFE_X, W - SAFE_X, window=6.0),
                silhouette(kc, W * 0.5, H * 0.58, 480),
                word("ЧЕЙ ЭТО ГОЛОС?", kc, H * 0.30, 96, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=24)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    fn, tt, d = shots(t, [(0.0, a_sheets), (c_chey, b_golos)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 58 · кто снимал · где · когда · слов из звука не приводим ═════════════════════════
@scene("58")
def s58(t, dur):
    c_kto = rel("58", 530.59)
    c_gde = rel("58", 531.55)
    c_kogda = rel("58", 532.1)
    c_tozhe = rel("58", 532.73)
    c_poetomu = rel("58", 533.5)
    c_slov = rel("58", 534.3)
    img = C.kb(dark_bg(seed=19, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    kr = C.seg(t, c_poetomu, c_poetomu + 0.8)
    lays = sheets(1.0, 1.0, 1.0, kr, cy=H * 0.60, w=380, h=300, lx=W * 0.36, rx=W * 0.64)
    items = [("КТО СНИМАЛ", c_kto, W * 0.22), ("ГДЕ", c_gde, W * 0.5), ("КОГДА", c_kogda, W * 0.78)]
    for txt, c, x in items:
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            lays.append(word(txt, k, H * 0.22, 72, "head", C.WHITE, 0.08, x=x, anchor="ms", rise=20, maxw=W * 0.26))
            kq = C.seg(t, c + 0.15, c + 0.45)
            lays.append(C.text_layer(["?"], "head", int(90 * (1.6 - 0.6 * C.out_cubic(kq))), C.RED, x, H * 0.22 + 100, "ms", 0.0, a=kq))
    kt = C.seg(t, c_tozhe, c_tozhe + 0.4)
    if kt > 0:
        lays.append(red_line(kt, SAFE_X, W - SAFE_X, H * 0.36, 3))
    ks = C.seg(t, c_slov, c_slov + 0.4)
    if ks > 0:
        lays.append(word("СЛОВ ИЗ ЗВУКА МЫ НЕ ПРИВОДИМ", ks, H - 100, 60, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.84))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_kto, c_gde, c_kogda):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 59 · заголовок: «предсказание шамана» ↔ сам Габышев: «я смирился» ═════════════════════════
@scene("59")
def s59(t, dur):
    c_det = rel("59", 535.57)
    c_zag = rel("59", 536.3)
    c_pred = rel("59", 538.35)
    c_sam = rel("59", 540.27)
    c_pomn = rel("59", 541.0)
    c_otk = rel("59", 541.31)
    c_otkaz = rel("59", 543.6)
    img = C.kb(fyf_bg(0.5 + t * 0.2, 0.55), t / max(0.5, dur), 0.04, 0.5, 0.5)
    lays = [label("И ДЕТАЛЬ", C.seg(t, c_det, c_det + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_det, c_det + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kz = C.seg(t, c_zag, c_zag + 0.5)
    if kz > 0 and t < c_otk:
        lays.append(phone_layer(fyf_frame(0.5 + t * 0.2), W * 0.26, H * 0.56, 0.6, kz))
        lays.append(title_box(C.seg(t, c_zag + 0.3, c_zag + 0.8), cx=W * 0.26, cy=H * 0.56, sc=0.6))
        lays.append(badge("titry", C.seg(t, c_pred, c_pred + 0.5), W * 0.68, H * 0.36, px=36))
        lays.append(word("«ПРЕДСКАЗАНИЕ ШАМАНА»", C.seg(t, c_pred, c_pred + 0.4), H * 0.50, 64, "head", C.WHITE, 0.06, x=W * 0.68, anchor="ms", rise=20, maxw=W * 0.5))
    ks = C.seg(t, c_sam, c_sam + 0.5)
    if ks > 0 and t < c_otk:
        lays += card_in("smirilsya", t, c_pomn, W * 0.68, H * 0.70, scale=0.42, side=1)
        lays.append(label("А САМ ГАБЫШЕВ, КАК ВЫ ПОМНИТЕ…", ks, H * 0.58, 30, C.GREY_L, x=W * 0.68, anchor="ms", track=0.3))
    ko = C.seg(t, c_otk, c_otk + 0.7)
    if ko > 0:
        px = min(fit_px("ПРЕДСКАЗАНИЕ ШАМАНА", "head", 84, W / 2 - 60 - SAFE_X), fit_px("«Я СМИРИЛСЯ»", "head", 84, W / 2 - 60 - SAFE_X))
        lays.append(seam_split("ПРЕДСКАЗАНИЕ ШАМАНА", "«Я СМИРИЛСЯ»", ko, t, px=px))
        lays.append(label("ЗАГОЛОВОК РОЛИКА", C.clamp(ko * 2), H * 0.52 + 70, 28, C.GREY_L, x=W / 2 - 60, anchor="rs", track=0.3))
        lays.append(label("САМ ГАБЫШЕВ · 2020", C.clamp(ko * 2), H * 0.52 + 70, 28, C.GREY_L, x=W / 2 + 60, anchor="ls", track=0.3))
        lays.append(badge("sam", C.seg(t, c_otk + 0.5, c_otk + 1.0), W * 0.75, H * 0.30, px=34))
        kk = C.seg(t, c_otkaz, c_otkaz + 0.4)
        if kk > 0:
            lays.append(word("ОТ РОЛИ ПРЕДСКАЗАТЕЛЯ ОТКАЗАЛСЯ", kk, H - 110, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.84))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_otk, 0.08, 0.35) if t >= c_otk else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 60 · видео с больничной койки · 13 октября · Егоров по телефону · отрицает · ИИ? ═════════════════════════
@scene("60")
def s60(t, dur):
    c_ist = rel("60", 544.75)
    c_koyka = rel("60", 546.0)
    c_13 = rel("60", 547.79)
    c_za13 = rel("60", 548.03)
    c_eg = rel("60", 550.91)
    c_tel = rel("60", 552.2)
    c_otr = rel("60", 553.55)
    c_ii = rel("60", 556.91)
    lx, _ = fx.lampa_pos(t, W * 0.35, 90.0, 5.0)
    img = stol(t, dur, lx, dark=0.06, zoom=0.04)
    kph = C.seg(t, c_koyka, c_koyka + 0.6)
    lays = [label("ЕСТЬ И ИСТОРИЯ О ВИДЕО С БОЛЬНИЧНОЙ КОЙКИ", C.seg(t, c_ist, c_ist + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_ist, c_ist + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    if kph > 0:
        # телефон с тёмным экраном: силуэт лежащего человека — видео, которого мы не видели
        scr = Image.new("RGB", (PH_W, PH_H), (16, 16, 19))
        d = ImageDraw.Draw(scr)
        d.rounded_rectangle([60, 520, 480, 640], 40, fill=(52, 52, 58))
        d.ellipse([70, 430, 190, 550], fill=(52, 52, 58))
        f = C.font("head", 150)
        d.text((270, 330), "?", font=f, fill=C.RED, anchor="mm")
        kg = C.seg(t, c_ii, c_ii + 0.6)
        frame = fx.glitch(scr, kg, seed=3, slices=12, shift=70, rgb=12) if kg > 0 else scr
        lays.append(phone_layer(frame, W * 0.30, H * 0.58, 0.72, kph))
    k13 = C.seg(t, c_13, c_13 + 0.4)
    if k13 > 0:
        lays.append(K.date_tag("13 ОКТЯБРЯ 2026", k13, sub="за 13 дней до ролика" if t >= c_za13 else None))
    ke = C.seg(t, c_eg, c_eg + 0.4)
    if ke > 0:
        lays.append(label("ЕГОРОВ · ПО ТЕЛЕФОНУ", ke, H * 0.36, 34, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35))
        lays.append(badge("pereskaz", C.seg(t, c_tel, c_tel + 0.5), W * 0.70, H * 0.36 + 70, px=34))
    ko = C.seg(t, c_otr, c_otr + 0.4)
    if ko > 0:
        lays.append(word("ГАБЫШЕВ ТАКОЕ ВИДЕО", ko, H * 0.56, 60, "head", C.WHITE, 0.08, x=W * 0.70, anchor="ms", rise=18, maxw=W * 0.44))
        lays.append(word("ОТРИЦАЕТ", C.seg(t, c_otr + 0.3, c_otr + 0.7), H * 0.56 + 110, 110, "head", C.WHITE, 0.08, x=W * 0.70, anchor="ms", rise=24))
        lays.append(red_line(C.seg(t, c_otr + 0.3, c_otr + 0.7), W * 0.70 - 260, W * 0.70 + 260, H * 0.56 + 130, 6))
    ki = C.seg(t, c_ii, c_ii + 0.4)
    if ki > 0:
        lays.append(word("ИСКУССТВЕННЫЙ ИНТЕЛЛЕКТ?", ki, H - 110, 56, "head", C.GREY_L, 0.08, x=W * 0.70, anchor="ms", rise=18, maxw=W * 0.5))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ii, 0.08, 0.3) if t >= c_ii else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 61 · Прянишников: записали друзья в больнице · одно ли это видео? ═════════════════════════
@scene("61")
def s61(t, dur):
    c_dek = rel("61", 559.31)
    c_adv = rel("61", 559.9)
    c_ver = rel("61", 561.6)
    c_zap = rel("61", 562.11)
    c_druz = rel("61", 563.6)
    c_odno = rel("61", 565.07)
    c_ne = rel("61", 567.0)

    def a_adv(tt, d):
        img = yak_or_map(tt, d + 6, cx=0.5, cy=0.4)
        lays = [K.date_tag("ДЕКАБРЬ 2026", C.seg(tt, 0.0, 0.4)),
                label("АЛЕКСЕЙ ПРЯНИШНИКОВ · АДВОКАТ", C.seg(tt, c_adv - c_dek, c_adv - c_dek + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, c_adv - c_dek, c_adv - c_dek + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                badge("pereskaz", C.seg(tt, c_ver - c_dek, c_ver - c_dek + 0.5), SAFE_X + 230, 215, px=30)]
        lays += card_in("pryanik_5700", tt, c_adv - c_dek + 0.2, W * 0.70, H * 0.56, scale=0.56, side=1)
        kv = C.seg(tt, c_ver - c_dek, c_ver - c_dek + 0.4)
        if kv > 0:
            lays.append(label("ДРУГАЯ ВЕРСИЯ", kv, H * 0.40, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
        kz = C.seg(tt, c_zap - c_dek, c_zap - c_dek + 0.4)
        if kz > 0:
            lays.append(word("ВИДЕО ЗАПИСАЛИ В БОЛЬНИЦЕ", kz, H * 0.50, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.42))
        kd = C.seg(tt, c_druz - c_dek, c_druz - c_dek + 0.4)
        if kd > 0:
            lays.append(word("ДРУЗЬЯ ГАБЫШЕВА", kd, H * 0.50 + 80, 72, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=20, maxw=W * 0.42))
        return C.over(img, *lays).convert("RGB")

    def b_two(tt, d):
        lx, _ = fx.lampa_pos(tt, W * 0.5, 80.0, 5.0)
        img = stol(tt, d, lx, dark=0.06, zoom=0.03)
        scr = Image.new("RGB", (PH_W, PH_H), (16, 16, 19))
        dd = ImageDraw.Draw(scr)
        dd.rounded_rectangle([60, 520, 480, 640], 40, fill=(52, 52, 58))
        dd.ellipse([70, 430, 190, 550], fill=(52, 52, 58))
        dd.text((270, 330), "?", font=C.font("head", 150), fill=C.RED, anchor="mm")
        k = C.seg(tt, 0.0, 0.6)
        lays = [phone_layer(scr, W * 0.30, H * 0.56, 0.56, k),
                phone_layer(fyf_frame(5.0 + tt), W * 0.70, H * 0.56, 0.56, k),
                label("ВИДЕО ИЗ БОЛЬНИЦЫ", C.clamp(k * 2), H * 0.56 + 300, 28, C.GREY_L, x=W * 0.30, anchor="ms", track=0.3),
                label("НАШ РОЛИК", C.clamp(k * 2), H * 0.56 + 300, 28, C.GREY_L, x=W * 0.70, anchor="ms", track=0.3),
                C.text_layer(["="], "head", 200, C.WHITE, W * 0.5, H * 0.56 + 70, "ms", 0.0, a=C.seg(tt, 0.3, 0.6), halo=0.6),
                C.text_layer(["?"], "head", 120, C.RED, W * 0.5 + 10, H * 0.56 - 140, "ms", 0.0, a=C.seg(tt, 0.5, 0.8)),
                label("ОДНО ЛИ ЭТО ВИДЕО", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        kn = C.seg(tt, c_ne - c_odno, c_ne - c_odno + 0.4)
        if kn > 0:
            lays.append(word("НЕ УСТАНОВЛЕНО", kn, H - 100, 60, "head", C.GREY_L, 0.1, x=W * 0.5, anchor="ms", rise=18))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    fn, tt, d = shots(t, [(0.0, a_adv), (c_odno, b_two)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 62 · куда попала запись: комиссия → суд 14 декабря · продление лечения ═════════════════════════
@scene("62")
def s62(t, dur):
    c_zato = rel("62", 568.28)
    c_kuda = rel("62", 569.4)
    c_slov = rel("62", 570.99)
    c_kom = rel("62", 571.8)
    c_vid = rel("62", 573.9)
    c_14 = rel("62", 576.3)
    c_sud = rel("62", 577.3)
    c_zased = rel("62", 579.6)
    c_prodl = rel("62", 580.7)
    img = map_bg(t, dur, "Якутск", dark=0.5, zoom=0.06, route=False)
    lays = [label("ЗАТО ИЗВЕСТНО, КУДА ЗАПИСЬ ПОПАЛА", C.seg(t, c_zato, c_zato + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_zato, c_zato + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("pereskaz", C.seg(t, c_slov, c_slov + 0.5), SAFE_X + 230, 215, px=30),
            label("ПО СЛОВАМ АДВОКАТА", C.seg(t, c_slov + 0.3, c_slov + 0.7), 262, 26, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
    # маршрут записи: телефон → карточка комиссии → карточка суда
    kph = C.seg(t, c_kuda, c_kuda + 0.5)
    lays.append(phone_layer(fyf_frame(10.0 + t * 0.3), W * 0.16, H * 0.60, 0.42, kph))
    kk = C.seg(t, c_kom, c_kom + 0.6)
    if kk > 0:
        card = pcard("komissia", 560, 380, ["ссылается на видео", "с предсказанием на 2028 год"], big=None, seed=21, blur_lines=False)
        lays.append(V.portret_layer(card, W * 0.47, H * 0.60, kk, ang=-2.0, rise=60))
        lays.append(label("ВРАЧЕБНАЯ КОМИССИЯ", C.clamp(kk * 2), H * 0.60 - 230, 34, C.WHITE, x=W * 0.47, anchor="ms", track=0.35))
    ks = C.seg(t, c_sud, c_sud + 0.6)
    if ks > 0:
        card2 = pcard("sud", 560, 380, ["Якутский городской суд", "заседание о продлении лечения"], big=None, seed=22, blur_lines=False)
        lays.append(V.portret_layer(card2, W * 0.80, H * 0.60, ks, ang=2.5, rise=60))
        lays.append(label("ЯКУТСКИЙ ГОРОДСКОЙ СУД", C.clamp(ks * 2), H * 0.60 - 230, 34, C.WHITE, x=W * 0.80, anchor="ms", track=0.35))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    for (xa, xb, k) in ((W * 0.16 + 140, W * 0.47 - 300, C.seg(t, c_kom + 0.3, c_kom + 0.9)),
                        (W * 0.47 + 300, W * 0.80 - 300, C.seg(t, c_sud + 0.3, c_sud + 0.9))):
        if k <= 0:
            continue
        x = xa
        xe = xa + (xb - xa) * C.out_cubic(k)
        while x < xe:
            d.line([(x * SS, H * 0.60 * SS), ((x + 18) * SS, H * 0.60 * SS)], fill=C.RED + (255,), width=4 * SS)
            x += 30
    lays.append(C.done(lay))
    k14 = C.seg(t, c_14, c_14 + 0.4)
    if k14 > 0:
        lays.append(K.date_tag("14 ДЕКАБРЯ", k14, sub="назначено"))
    kp = C.seg(t, c_prodl, c_prodl + 0.4)
    if kp > 0:
        lays.append(word("ПРОДЛЕНИЕ ЛЕЧЕНИЯ", kp, H - 110, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.8))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_14, 0.08, 0.3) if t >= c_14 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 63 · суд ролик не подтверждал · слова защиты · чем кончилось — в главе о Габышеве · и последнее ═════════════════════════
@scene("63")
def s63(t, dur):
    c_sud = rel("63", 582.27)
    c_ne = rel("63", 583.1)
    c_slova = rel("63", 584.0)
    c_chem = rel("63", 584.99)
    c_skazh = rel("63", 585.93)
    c_glave = rel("63", 587.0)
    c_posl = rel("63", 589.07)

    def a_sud(tt, d):
        img = map_bg(tt, d, "Якутск", dark=0.55, zoom=0.05, route=False)
        card2 = pcard("sud", 560, 380, ["Якутский городской суд", "заседание о продлении лечения"], big=None, seed=22, blur_lines=False)
        kk = C.out_cubic(C.seg(tt, 0.0, 0.5))
        lays = [V.portret_layer(card2, C.lerp(W * 0.80, W * 0.70, kk), H * 0.58, 1.0, ang=2.5, rise=0),
                label("СУД", C.seg(tt, 0.0, 0.3), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.3), SAFE_X, SAFE_X + 90, 168, 3)]
        kn = C.seg(tt, c_ne - c_sud, c_ne - c_sud + 0.4)
        if kn > 0:
            lays.append(word("РОЛИК НЕ ПОДТВЕРЖДАЛ", kn, H * 0.46, 80, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=22, maxw=W * 0.46))
        ks = C.seg(tt, c_slova - c_sud, c_slova - c_sud + 0.5)
        if ks > 0:
            lays.append(badge("pereskaz", ks, SAFE_X + 150, H * 0.46 + 90, px=36))
            lays.append(label("ЭТО СЛОВА ЗАЩИТЫ", C.seg(tt, c_slova - c_sud + 0.3, c_slova - c_sud + 0.7), H * 0.46 + 160, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
        return C.over(img, *lays).convert("RGB")

    def b_glava(tt, d):
        lx, _ = fx.lampa_pos(tt, W * 0.5, 300.0, 3.6)
        img = stol(tt, d, lx, dark=0.08, zoom=0.04)
        card = pcard("glava_gab", 620, 640, ["кто он и что с ним стало"], big="ГЛАВА", seed=31)
        k = C.seg(tt, 0.0, 0.6)
        lays = [V.portret_layer(card, W * 0.62, H * 0.58, k, ang=-3.0, rise=80),
                silhouette(C.seg(tt, 0.2, 0.7), W * 0.26, H * 0.60, 460, q=False),
                label("ЧЕМ КОНЧИЛОСЬ ЗАСЕДАНИЕ", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        kg = C.seg(tt, c_glave - c_chem, c_glave - c_chem + 0.4)
        if kg > 0:
            lays.append(word("СКАЖЕМ В ГЛАВЕ О САМОМ ГАБЫШЕВЕ", kg, H - 110, 52, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.84))
        kp = C.seg(tt, c_posl - c_chem, c_posl - c_chem + 0.4)
        if kp > 0:
            lays.append(word("И ПОСЛЕДНЕЕ", kp, H * 0.30, 96, "head", C.WHITE, 0.1, x=W * 0.26, anchor="ms", rise=24))
        out = C.over(img, *lays).convert("RGB")
        return flash(out, tt - (c_posl - c_chem), 0.08, 0.3) if tt >= c_posl - c_chem else out

    fn, tt, d = shots(t, [(0.0, a_sud), (c_chem, b_glava)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 64 · 2028 не только его год · за год до ролика — шаманка · женщина во главе · а 27-й? ═════════════════════════
@scene("64")
def s64(t, dur):
    c_28 = rel("64", 589.63)
    c_ne = rel("64", 590.75)
    c_zagod = rel("64", 591.9)
    c_sham = rel("64", 593.5)
    c_zhen = rel("64", 595.0)
    c_pravda = rel("64", 597.47)
    c_ogov = rel("64", 597.62)
    c_27 = rel("64", 598.93)
    c_zvuch = rel("64", 599.8)
    img = C.kb(fyf_bg(21.5, 0.5), t / max(0.5, dur), 0.05, 0.5, 0.5)
    k28 = C.seg(t, c_28, c_28 + 0.8)
    lays = []
    if k28 > 0:
        kk = C.out_cubic(C.seg(t, c_sham, c_sham + 0.6))
        lays.append(V.cifry(k28, t, px=int(C.lerp(360, 220, kk)), text="2028", glow=0.8))
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(label("НЕ ТОЛЬКО ЕГО ГОД", kn, H * 0.5 + 240, 36, C.WHITE, track=0.4))
    kz = C.seg(t, c_zagod, c_zagod + 0.4)
    if kz > 0:
        lays.append(K.date_tag("2025", kz, sub="за год до ролика"))
    ks = C.seg(t, c_sham, c_sham + 0.6)
    if ks > 0:
        lays.append(silhouette(ks, W * 0.74, H * 0.60, 460))
        lays.append(label("ШАМАНКА", C.clamp(ks * 2), H * 0.60 + 270, 36, C.WHITE, x=W * 0.74, anchor="ms", track=0.4))
    kw = C.seg(t, c_zhen, c_zhen + 0.4)
    if kw > 0:
        lays.append(word("ВИДИТ ВО ГЛАВЕ РОССИИ", kw, H * 0.30, 56, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.46))
        lays.append(word("ЖЕНЩИНУ", C.seg(t, c_zhen + 0.3, c_zhen + 0.7), H * 0.30 + 110, 110, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=24))
    kp = C.seg(t, c_ogov, c_ogov + 0.4)
    if kp > 0:
        lays.append(label("ПРАВДА, С ОГОВОРКАМИ", kp, H * 0.30 + 170, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    k27 = C.seg(t, c_27, c_27 + 0.4)
    if k27 > 0:
        lays.append(word("2027", k27, H * 0.86, 150, "head", C.GREY2, 0.04, x=W * 0.30, anchor="ms", rise=30))
        lays.append(label("А ОН У НЕЁ ЗВУЧАЛ?", C.seg(t, c_zvuch, c_zvuch + 0.4), H * 0.86 + 50, 32, C.WHITE, x=W * 0.30, anchor="ms", track=0.35))
        lays.append(C.text_layer(["?"], "head", 200, C.RED, W * 0.30 + 330, H * 0.86, "ms", 0.0, a=C.seg(t, c_zvuch + 0.3, c_zvuch + 0.6)))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_28, 0.08, 0.35) if t >= c_28 else out, t, dur, fi=0.0, fo=1.0, grain_k=0.03, vig=0.3)

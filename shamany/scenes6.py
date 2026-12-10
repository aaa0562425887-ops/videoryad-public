#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — блок 6 «Две картины страны: распад и объединение», сцены 103–113 (голос 977,0–1085,2 с ≈ 1:48).

Новые приёмы (на полку после приёмки):
* ТРЕЩИНЫ — по контуру страны на карте расползаются красные трещины («распад» из титров ролика).
* ДЕВЯТЬ ИЗ ШЕСТНАДЦАТИ — ряд клеток-республик: две названы по имени, четыре «названа», три «?».
* МОНЕТА — вращающийся диск «АЛТЫН · ЗОЛОТОЙ ДИНАР» (общая валюта из её рассказа).
* ОДНА КАРТА — ДВЕ КАРТИНЫ — трещины и кольца объединения одновременно, над ними одна дата.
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
from scenes import rel, badge, rings_at, phone_layer, fyf_frame, fyf_bg, paper_card, video_card, foto_bg, silhouette, _foto, map_bg, RUS
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol
from scenes4 import KZ, CAP, kz_frame, kz_card, kaz_bg
from scenes5 import EUR, eur_bg, city_pol

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


V.SHOTS.update({
    "nur_2011": ("shot_nur_2011.png", "NUR.KZ", "сентябрь 2011", "Экстрасенс увидела возможное объединение Казахстана и России", "В 2053 году Казахстан снова повернётся к России. Возможно, две страны соединятся."),
    "mid_plan": ("shot_mid_plan.png", "КАЗТАГ", "2026", "МИД Казахстана и России подписали план сотрудничества на 2027–2028 годы", "План мероприятий между внешнеполитическими ведомствами."),
    "eaeu": ("shot_eaeu.png", "ЕАЭС", "", "Евразийский экономический союз", "Официальный сайт союза."),
})
# окна снимков блоков 6–10 (y-центр на заголовке; ширина — по колонке заголовка; x-центр колонки)
V.SHOT_VIEW.update({"nur_2011": (1000, 0), "mid_plan": (520, 0), "arigus_2019": (430, 0), "baikal_journal_2026": (460, 0),
                    "mospravda_2026": (330, 0), "newbur_2019": (380, 0), "novaya_2026_03": (400, 0), "planeta_2015": (700, 0),
                    "sakhalife_2023": (420, 0), "svoboda_omon": (380, 0)})
V.SHOT_W.update({"nur_2011": 1100, "mid_plan": 1250, "arigus_2019": 1150, "baikal_journal_2026": 1200, "mospravda_2026": 1250,
                 "newbur_2019": 1250, "novaya_2026_03": 1650, "planeta_2015": 1250, "sakhalife_2023": 1250, "svoboda_omon": 1000})
V.SHOT_X.update({"nur_2011": 780, "mid_plan": 640, "arigus_2019": 1185, "baikal_journal_2026": 1045, "mospravda_2026": 1085,
                 "newbur_2019": 1070, "novaya_2026_03": 1020, "planeta_2015": 1185, "sakhalife_2023": 820, "svoboda_omon": 980})
V.SHOT_VIEW.setdefault("eaeu", (650, 1300))   # сайт ЕАЭС без текста на первом экране — типографская карточка

K.CITIES.update({"Казань": (49.11, 55.80), "Уфа": (55.97, 54.73), "Горно-Алтайск": (85.96, 51.96), "Ташкент": (69.24, 41.30),
                 "Бишкек": (74.59, 42.87), "Душанбе": (68.78, 38.56), "Ашхабад": (58.38, 37.95), "Баку": (49.87, 40.41),
                 "Тбилиси": (44.79, 41.72), "Ереван": (44.51, 40.18), "Кишинёв": (28.86, 47.01), "Рига": (24.11, 56.95),
                 "Вильнюс": (25.28, 54.69), "Таллин": (24.75, 59.44)})
CAPS16 = ["Москва", "Астана", "Минск", "Киев", "Ташкент", "Бишкек", "Душанбе", "Ашхабад", "Баку", "Тбилиси", "Ереван", "Кишинёв", "Рига", "Вильнюс", "Таллин", "Казань"]
TURK = ["Астана", "Ташкент", "Бишкек", "Ашхабад", "Баку", "Казань", "Уфа", "Горно-Алтайск", "Кызыл", "Якутск"]


# ─────────────────────────── трещины по карте ───────────────────────────
_cracks = {}


def cracks_layer(k, seed=5, cx=W * 0.55, cy=H * 0.42, n=9, length=520):
    """красные трещины расползаются из точки: ломаные со случайными изломами, рисуются по доле k"""
    if k <= 0:
        return None
    if seed not in _cracks:
        rng = np.random.default_rng(seed)
        lines = []
        for i in range(n):
            ang = rng.uniform(0, 2 * math.pi)
            pts = [(cx, cy)]
            x, y = cx, cy
            L = length * rng.uniform(0.6, 1.2)
            steps = 9
            for j in range(steps):
                ang += rng.uniform(-0.6, 0.6)
                x += math.cos(ang) * L / steps
                y += math.sin(ang) * L / steps * 0.7
                pts.append((x, y))
            lines.append(pts)
        _cracks[seed] = lines
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    kk = C.out_cubic(C.clamp(k))
    for pts in _cracks[seed]:
        m = len(pts) - 1
        pos = kk * m
        seg = [(x * SS, y * SS) for x, y in pts[:int(pos) + 1]]
        if int(pos) < m:
            (xa, ya), (xb, yb) = pts[int(pos)], pts[int(pos) + 1]
            f = pos - int(pos)
            seg.append(((xa + (xb - xa) * f) * SS, (ya + (yb - ya) * f) * SS))
        if len(seg) > 1:
            d.line(seg, fill=C.RED + (230,), width=5 * SS, joint="curve")
            d.line(seg, fill=(255, 120, 110, 90), width=12 * SS, joint="curve")
    out = C.done(lay)
    return out.filter(ImageFilter.GaussianBlur(0.6))


# ─────────────────────────── монета ───────────────────────────
def coin_layer(k, t, cx=W * 0.70, cy=H * 0.56, r=200):
    if k <= 0:
        return None
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.out_back(C.clamp(k))
    rr = r * (0.6 + 0.4 * kk)
    w = abs(math.cos(t * 1.6)) * rr
    a = int(255 * C.clamp(k * 2))
    tone = (206, 186, 120)
    dark = (120, 100, 50)
    d.ellipse([(cx - w) * s, (cy - rr) * s, (cx + w) * s, (cy + rr) * s], fill=tone + (a,), outline=dark + (a,), width=4 * s)
    if w > rr * 0.45:
        d.ellipse([(cx - w * 0.82) * s, (cy - rr * 0.82) * s, (cx + w * 0.82) * s, (cy + rr * 0.82) * s], outline=dark + (a,), width=2 * s)
        f = C.font("head", int(rr * 0.34 * s))
        C.tracked(d, cx * s, (cy + rr * 0.12) * s, "АЛТЫН", f, dark + (a,), 0.1, "ms")
        f2 = C.font("head_l", int(rr * 0.13 * s))
        C.tracked(d, cx * s, (cy + rr * 0.42) * s, "ЗОЛОТОЙ ДИНАР", f2, dark + (a,), 0.3, "ms")
    return C.done(lay)


# ─────────────────────────── девять из шестнадцати ───────────────────────────
def nine_cells(k_in, k_named, k_q, y=H * 0.58):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    n, gap = 9, 16
    cw = (W - 2 * SAFE_X - (n - 1) * gap) / n
    ch = 150
    labels = ["РОССИЯ", "КАЗАХСТАН", "названа", "названа", "названа", "названа", "?", "?", "?"]
    for i in range(n):
        k = C.seg(k_in, i / n, (i + 1) / n)
        if k <= 0:
            continue
        kk = C.out_cubic(k)
        x0 = SAFE_X + i * (cw + gap)
        a = int(255 * C.clamp(k * 2))
        box = [x0 * s, (y - ch / 2 + 20 * (1 - kk)) * s, (x0 + cw) * s, (y + ch / 2 + 20 * (1 - kk)) * s]
        named = i < 2 and k_named > 0
        d.rectangle(box, fill=(236, 236, 240, a) if named else (34, 34, 38, a), outline=(70, 70, 76, a), width=1 * s)
        txt = labels[i]
        if i >= 6:
            if k_q > 0:
                C.tracked(d, (x0 + cw / 2) * s, (y + 30) * s, "?", C.font("head", 90 * s), C.RED + (int(a * C.clamp(k_q)),), 0.0, "ms")
        elif i >= 2:
            if k_named > 0:
                C.tracked(d, (x0 + cw / 2) * s, (y + 10) * s, txt.upper(), C.font("head_l", 22 * s), C.GREY_L + (int(a * C.clamp(k_named)),), 0.25, "ms")
        else:
            px = fit_px(txt, "head", 30, cw - 16)
            C.tracked(d, (x0 + cw / 2) * s, (y + 10) * s, txt, C.font("head", px * s), ((20, 20, 24) if named else C.WHITE) + (a,), 0.06, "ms")
    return C.done(lay)


# ═════════════════════════ 103 · а что будет с самой страной? две разные картины ═════════════════════════
@scene("103")
def s103(t, dur):
    c_chto = rel("103", 977.12)
    c_zdes = rel("103", 978.89)
    c_dve = rel("103", 980.4)
    img = map_bg(t, dur, "Москва", dark=0.45, zoom=0.04, route=False)
    lays = [label("А ЧТО БУДЕТ С САМОЙ СТРАНОЙ?", C.seg(t, c_chto, c_chto + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_chto, c_chto + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kd = C.seg(t, c_dve, c_dve + 0.6)
    if kd > 0:
        lays.append(V.portret_layer(pcard("kart1", 460, 420, ["первая картина"], big="I", seed=91), W * 0.30, H * 0.58, kd, ang=-3.0, rise=70))
        lays.append(V.portret_layer(pcard("kart2", 460, 420, ["вторая картина"], big="II", seed=92), W * 0.70, H * 0.58, C.seg(t, c_dve + 0.2, c_dve + 0.8), ang=3.0, rise=70))
        lays.append(word("ДВЕ РАЗНЫЕ КАРТИНЫ", C.clamp(kd * 2), H * 0.26, 80, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=22))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_dve, 0.08, 0.25) if t >= c_dve else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 104 · первая: в титрах ролика — Россия распадётся (трещины) · это титры, автор не установлен ═════════════════════════
@scene("104")
def s104(t, dur):
    c_perv = rel("104", 981.84)
    c_titr = rel("104", 982.6)
    c_rasp = rel("104", 983.9)
    c_resp = rel("104", 985.6)
    c_napom = rel("104", 987.12)
    c_eto = rel("104", 987.4)
    c_kto = rel("104", 988.3)
    img = map_bg(t, dur, "Москва", dark=0.35, zoom=0.04, route=False)
    tv = 15.0 + min(2.5, t * 0.6)
    lays = [label("ПЕРВАЯ", C.seg(t, c_perv, c_perv + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_perv, c_perv + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            phone_layer(fyf_frame(tv), W * 0.14, H * 0.56, 0.5, C.seg(t, c_titr - 0.3, c_titr + 0.3)),
            badge("titry", C.seg(t, c_titr, c_titr + 0.5), W * 0.14, H * 0.56 + 300, px=28),
            cracks_layer(C.seg(t, c_rasp, c_rasp + 1.8), seed=5, cx=W * 0.60, cy=H * 0.40)]
    kr = C.seg(t, c_rasp, c_rasp + 0.45)
    if kr > 0:
        lays.append(word("РОССИЯ РАСПАДЁТСЯ", kr, H * 0.26, 90, "head", C.WHITE, 0.08, x=W * 0.60, anchor="ms", rise=24))
    ks = C.seg(t, c_resp, c_resp + 0.4)
    if ks > 0:
        lays.append(label("НА СВОБОДНЫЕ ДЕМОКРАТИЧЕСКИЕ РЕСПУБЛИКИ", ks, H * 0.26 + 50, 30, C.GREY_L, x=W * 0.60, anchor="ms", track=0.3))
    kn = C.seg(t, c_eto, c_eto + 0.4)
    if kn > 0:
        lays.append(word("ЭТО ТИТРЫ", kn, H - 150, 72, "head", C.WHITE, 0.08, x=W * 0.60, anchor="ms", rise=20))
    kk = C.seg(t, c_kto, c_kto + 0.4)
    if kk > 0:
        lays.append(label("КТО ИХ НАПИСАЛ — ?", kk, H - 90, 34, C.GREY_L, x=W * 0.60, anchor="ms", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_rasp, 0.08, 0.3) if t >= c_rasp else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 105 · вторая — у Кажетты: не распад, а объединение ═════════════════════════
@scene("105")
def s105(t, dur):
    c_vtor = rel("105", 991.44)
    c_kazh = rel("105", 991.67)
    c_ne = rel("105", 992.4)
    c_ob = rel("105", 993.18)
    img = eur_bg(t, dur, dark=0.4, zoom=0.05, cx=0.6, cy=0.4)
    lays = [label("ВТОРАЯ КАРТИНА", C.seg(t, c_vtor, c_vtor + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vtor, c_vtor + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(kz_card("td_2307", t, 5.0 + t, 460, 420), W * 0.20, H * 0.58, C.seg(t, c_kazh - 0.2, c_kazh + 0.4), ang=-2.0, rise=60)]
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(word("НЕ РАСПАД", kn, H * 0.40, 72, "head", C.GREY_L, 0.08, x=W * 0.62, anchor="ms", rise=20))
        lays.append(red_line(C.seg(t, c_ne + 0.2, c_ne + 0.5), W * 0.62 - 200, W * 0.62 + 200, H * 0.40 - 26, 8))
    ko = C.seg(t, c_ob, c_ob + 0.5)
    if ko > 0:
        lays.append(word("А ОБЪЕДИНЕНИЕ", ko, H * 0.40 + 130, 110, "head", C.WHITE, 0.08, x=W * 0.62, anchor="ms", rise=28))
        for i, name in enumerate(CAPS16[:9]):
            k = C.seg(ko, i / 9, (i + 1) / 9)
            if k > 0:
                x, y = EUR.xy(*K.CITIES[name])
                lays.append(rings_at(x, y, t - i * 0.1, 1.0, a0=int(150 * min(1, k * 2))))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ob, 0.08, 0.3) if t >= c_ob else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 106 · апрель 2022 · девять республик объединятся · 2028–2030 · шесть названы · форма союза? ═════════════════════════
@scene("106")
def s106(t, dur):
    c_apr = rel("106", 996.35)
    c_int = rel("106", 998.35)
    c_devyat = rel("106", 999.6)
    c_srok = rel("106", 1004.91)
    c_28 = rel("106", 1005.6)
    c_shest = rel("106", 1007.95)
    c_ros = rel("106", 1009.6)
    c_forma = rel("106", 1012.43)
    c_neskaz = rel("106", 1013.3)

    def a_card(tt, d):
        img = eur_bg(tt, d, dark=0.5, zoom=0.04, cx=0.6, cy=0.4)
        lays = [K.date_tag("АПРЕЛЬ 2022", C.seg(tt, 0.0, 0.4)),
                label("ИНТЕРВЬЮ КАЗАХСТАНСКОМУ ИЗДАНИЮ", C.seg(tt, c_int - c_apr, c_int - c_apr + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, c_int - c_apr, c_int - c_apr + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                badge("sam", C.seg(tt, c_devyat - c_apr, c_devyat - c_apr + 0.5), SAFE_X + 150, 215, px=30)]
        lays += card_in("nege_2022", tt, c_int - c_apr + 0.2, W * 0.70, H * 0.50, scale=0.52, side=1)
        kd = C.seg(tt, c_devyat - c_apr, c_devyat - c_apr + 0.45)
        if kd > 0:
            lays.append(word("ДЕВЯТЬ БЫВШИХ", kd, H * 0.42, 60, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.4))
            lays.append(word("СОВЕТСКИХ РЕСПУБЛИК", C.seg(tt, c_devyat - c_apr + 0.3, c_devyat - c_apr + 0.75), H * 0.42 + 80, 60, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.4))
            lays.append(word("ОБЪЕДИНЯТСЯ ВНОВЬ", C.seg(tt, c_devyat - c_apr + 1.5, c_devyat - c_apr + 1.95), H * 0.42 + 170, 72, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=20, maxw=W * 0.42))
        return C.over(img, *lays).convert("RGB")

    def b_cells(tt, d):
        img = eur_bg(tt + 8, d + 8, dark=0.55, zoom=0.04, cx=0.6, cy=0.4)
        k28 = C.seg(tt, c_28 - c_srok, c_28 - c_srok + 0.5)
        lays = [label("СРОК", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                nine_cells(C.seg(tt, c_shest - c_srok - 0.6, c_shest - c_srok + 0.6), C.seg(tt, c_ros - c_srok, c_ros - c_srok + 0.5), C.seg(tt, c_forma - c_srok - 1.0, c_forma - c_srok - 0.5))]
        if k28 > 0:
            lays.append(word("С 2028 ПО 2030", k28, H * 0.34, 110, "head", C.WHITE, 0.06, x=W * 0.5, anchor="ms", rise=26))
        ksh = C.seg(tt, c_shest - c_srok, c_shest - c_srok + 0.4)
        if ksh > 0:
            lays.append(label("ПО ИМЕНАМ ОНА НАЗВАЛА ШЕСТЬ", ksh, H * 0.58 - 110, 32, C.GREY_L, track=0.35))
        kf = C.seg(tt, c_forma - c_srok, c_forma - c_srok + 0.4)
        if kf > 0:
            lays.append(word("КАКОЙ БУДЕТ ФОРМА СОЮЗА —", kf, H - 110, 48, "head", C.GREY_L, 0.08, x=W * 0.5 - 120, anchor="rs", rise=16, maxw=W * 0.55))
            lays.append(word("НЕ СКАЗАЛА", C.seg(tt, c_neskaz - c_srok, c_neskaz - c_srok + 0.4), H - 110, 64, "head", C.WHITE, 0.08, x=W * 0.5 - 80, anchor="ls", rise=18))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_card), (c_srok, b_cells)], dur)
    out = fn(tt, d)
    return C.finish(flash(out, t - c_28, 0.08, 0.3) if t >= c_28 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 107 · заголовок: девять из шестнадцати · шестнадцать — общее число ═════════════════════════
@scene("107")
def s107(t, dur):
    c_obr = rel("107", 1013.23)
    c_zag = rel("107", 1014.6)
    c_devyat = rel("107", 1016.03)
    c_16 = rel("107", 1019.62)
    c_obsh = rel("107", 1020.67)
    img = C.kb(dark_bg(seed=93, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    kc = C.out_cubic(C.seg(t, c_obr, c_obr + 0.7))
    card = V.page_card("nege_2022")
    lays = [V.card_layer(card, W * 0.36, H * 0.50, scale=0.62 * (0.9 + 0.1 * kc), tilt=0.0, rot=-1.5, a=min(1.0, kc * 2)),
            label("ОБРАТИТЕ ВНИМАНИЕ НА ЗАГОЛОВОК", C.seg(t, c_obr, c_obr + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_obr, c_obr + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kz = C.seg(t, c_zag, c_zag + 0.5)
    if kz > 0:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        cw, ch = 1280 * 0.62, 760 * 0.62
        x0, y0 = W * 0.36 - cw / 2, H * 0.50 - ch / 2
        kk = C.out_cubic(kz)
        d.rectangle([(x0 + 20) * SS, (y0 + 50) * SS, (x0 + 20 + (cw - 40) * kk) * SS, (y0 + 190) * SS], outline=C.RED + (255,), width=4 * SS)
        lays.append(C.done(lay))
    kd = C.seg(t, c_devyat, c_devyat + 0.5)
    if kd > 0:
        lays.append(label("В ПЕРЕВОДЕ", kd, H * 0.34, 28, C.GREY_L, x=W * 0.76, anchor="ms", track=0.4))
        lays.append(word("ДЕВЯТЬ ИЗ ШЕСТНАДЦАТИ", kd, H * 0.34 + 80, 56, "head", C.WHITE, 0.06, x=W * 0.76, anchor="ms", rise=18, maxw=W * 0.4))
        lays.append(word("СОЮЗНЫХ РЕСПУБЛИК", C.seg(t, c_devyat + 0.3, c_devyat + 0.8), H * 0.34 + 150, 56, "head", C.WHITE, 0.06, x=W * 0.76, anchor="ms", rise=18, maxw=W * 0.4))
    k16 = C.seg(t, c_16, c_16 + 0.6)
    if k16 > 0:
        lays.append(word("16", k16, H * 0.78, 200, "head", C.WHITE, 0.04, x=W * 0.76, anchor="ms", rise=36))
        lays.append(label("ОБЩЕЕ ЧИСЛО", C.seg(t, c_obsh, c_obsh + 0.4), H * 0.78 + 60, 34, C.GREY_L, x=W * 0.76, anchor="ms", track=0.45))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_16, 0.08, 0.3) if t >= c_16 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 108 · июль 2023 · все шестнадцать · общая валюта: золотой динар, алтын · те самые 20 лет ═════════════════════════
@scene("108")
def s108(t, dur):
    c_iyul = rel("108", 1022.91)
    c_td = rel("108", 1023.07)
    c_vseh = rel("108", 1024.51)
    c_val = rel("108", 1027.70)
    c_dinar = rel("108", 1029.5)
    c_altyn = rel("108", 1031.3)
    c_20 = rel("108", 1032.6)
    img = eur_bg(t, dur, dark=0.5, zoom=0.04, cx=0.6, cy=0.4)
    lays = [K.date_tag("ИЮЛЬ 2023", C.seg(t, c_iyul, c_iyul + 0.4), sub="«Тотальный дзен»"),
            V.portret_layer(kz_card("td_2307", t, 0.0 + t, 520, 440), W * 0.22, H * 0.56, C.seg(t, c_td - 0.2, c_td + 0.4), ang=-2.0, rise=60),
            badge("sam", C.seg(t, c_vseh, c_vseh + 0.5), W * 0.22, H * 0.56 + 300, px=30)]
    kv = C.seg(t, c_vseh, c_vseh + 1.6)
    if kv > 0:
        for i, name in enumerate(CAPS16):
            k = C.seg(kv, i / 16, (i + 1) / 16)
            if k > 0:
                x, y = EUR.xy(*K.CITIES[name])
                lays.append(rings_at(x, y, t - i * 0.07, 1.0, a0=int(140 * min(1, k * 2)), r1=110))
        lays.append(word("УЖЕ ВСЕ ШЕСТНАДЦАТЬ", C.clamp(kv * 3), H * 0.26, 64, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=20))
    kval = C.seg(t, c_val, c_val + 0.5)
    if kval > 0:
        lays.append(label("ОБЪЕДИНЯТЬ ИХ БУДЕТ ОБЩАЯ ВАЛЮТА", kval, H * 0.26 + 50, 30, C.GREY_L, x=W * 0.64, anchor="ms", track=0.3))
        lays.append(coin_layer(C.seg(t, c_dinar, c_dinar + 0.6), t, cx=W * 0.70, cy=H * 0.60, r=190))
    k20 = C.seg(t, c_20, c_20 + 0.5)
    if k20 > 0:
        lays.append(word("К ВАЛЮТЕ ОТНОСЯТСЯ ТЕ САМЫЕ 20 ЛЕТ", k20, H - 100, 52, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.84))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_dinar, 0.08, 0.3) if t >= c_dinar else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 109 · девять из шестнадцати в 22-м, шестнадцать в 23-м · один сюжет или два? · тюркские государства и регионы ═════════════════════════
@scene("109")
def s109(t, dur):
    c_itak = rel("109", 1034.96)
    c_9 = rel("109", 1035.4)
    c_16 = rel("109", 1037.45)
    c_odin = rel("109", 1038.9)
    c_dva = rel("109", 1040.43)
    c_neyasno = rel("109", 1041.15)
    c_tyurk = rel("109", 1043.39)

    def a_two(tt, d):
        img = C.kb(dark_bg(seed=95, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [label("ИТАК", C.seg(tt, 0.0, 0.3), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.3), SAFE_X, SAFE_X + 90, 168, 3)]
        k9 = C.seg(tt, c_9 - c_itak, c_9 - c_itak + 0.6)
        k16 = C.seg(tt, c_16 - c_itak, c_16 - c_itak + 0.6)
        if k9 > 0:
            lays.append(V.portret_layer(pcard("c9", 440, 480, ["две тысячи двадцать второй"], big="9/16", seed=96), W * 0.30, H * 0.56, k9, ang=-3.0, rise=70))
        if k16 > 0:
            lays.append(V.portret_layer(pcard("c16", 440, 480, ["две тысячи двадцать третий"], big="16", seed=97), W * 0.70, H * 0.56, k16, ang=3.0, rise=70))
        ko = C.seg(tt, c_odin - c_itak, c_odin - c_itak + 0.5)
        if ko > 0:
            lays.append(word("ОДИН ЭТО СЮЖЕТ ИЛИ ДВА?", ko, H * 0.26, 72, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
            lays.append(C.text_layer(["?"], "head", 200, C.RED, W * 0.5, H * 0.56 + 70, "ms", 0.0, a=C.seg(tt, c_dva - c_itak, c_dva - c_itak + 0.4)))
        kn = C.seg(tt, c_neyasno - c_itak, c_neyasno - c_itak + 0.4)
        if kn > 0:
            lays.append(label("ПО ЗАПИСЯМ НЕ ЯСНО", kn, H - 100, 36, C.GREY_L, track=0.4))
        return C.over(img, *lays).convert("RGB")

    def b_turk(tt, d):
        img = map_bg(tt, d, "Казань", dark=0.4, zoom=0.04, route=False)
        lays = [label("ВО ВТОРОМ РАЗГОВОРЕ", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        km = C.seg(tt, 0.2, 2.2)
        for i, name in enumerate(TURK):
            k = C.seg(km, i / len(TURK), (i + 1) / len(TURK))
            if k > 0 and name in K.CITIES:
                x, y = RUS.xy(*K.CITIES[name])
                lays.append(rings_at(x, y, tt - i * 0.1, 1.0, a0=int(150 * min(1, k * 2)), r1=120))
        lays.append(word("ТЮРКСКИЕ ГОСУДАРСТВА", C.seg(tt, 0.3, 0.7), H * 0.26, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
        lays.append(word("И ТЮРКСКИЕ РЕГИОНЫ РОССИИ", C.seg(tt, 1.6, 2.0), H - 100, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_two), (c_tyurk - 0.3, b_turk)], dur)
    out = fn(tt, d)
    return C.finish(flash(out, t - c_dva, 0.08, 0.25) if t >= c_dva else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 110 · третья версия, самая ранняя: сентябрь 2011 · Казахстан повернётся к России · возможно соединятся · 2053 ═════════════════════════
@scene("110")
def s110(t, dur):
    c_tret = rel("110", 1048.59)
    c_sen = rel("110", 1050.3)
    c_kaz = rel("110", 1051.63)
    c_vozm = rel("110", 1054.56)
    c_soed = rel("110", 1055.62)
    c_god = rel("110", 1057.95)
    c_2053 = rel("110", 1058.19)
    img = map_bg(t, dur, "Астана", dark=0.45, zoom=0.04, route=False)
    xa, ya = RUS.xy(*K.CITIES["Астана"])
    xm, ym = RUS.xy(*K.CITIES["Москва"])
    lays = [label("ЕСТЬ И ТРЕТЬЯ ВЕРСИЯ, САМАЯ РАННЯЯ", C.seg(t, c_tret, c_tret + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_tret, c_tret + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("СЕНТЯБРЬ 2011", C.seg(t, c_sen, c_sen + 0.4))]
    lays += card_in("nur_2011", t, c_sen + 0.2, W * 0.72, H * 0.72, scale=0.42, side=1)
    kk = C.seg(t, c_kaz, c_kaz + 0.8)
    if kk > 0:
        lays.append(rings_at(xa, ya, t, 1.0, a0=160))
        lays.append(rings_at(xm, ym, t, 1.0, a0=160))
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        kl = C.out_cubic(kk)
        x = xa
        xe = xa + (xm - xa) * kl
        while (x - xa) * (xm - xa) >= 0 and abs(x - xa) < abs(xe - xa):
            y = ya + (ym - ya) * (x - xa) / (xm - xa)
            step = 24 if xm > xa else -24
            d.line([(x * SS, y * SS), ((x + step * 0.6) * SS, (y + (ym - ya) * (step * 0.6) / (xm - xa)) * SS)], fill=C.RED + (255,), width=4 * SS)
            x += step
        lays.append(C.done(lay))
        lays.append(word("КАЗАХСТАН СНОВА ПОВЕРНЁТСЯ К РОССИИ", C.clamp(kk * 2), H * 0.26, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.84))
    kv = C.seg(t, c_vozm, c_vozm + 0.4)
    if kv > 0:
        lays.append(label("ВОЗМОЖНО,", kv, H * 0.26 + 60, 36, C.GREY_L, x=W * 0.5, anchor="ms", track=0.4))
    ks = C.seg(t, c_soed, c_soed + 0.45)
    if ks > 0:
        lays.append(word("ДВЕ СТРАНЫ СОЕДИНЯТСЯ", ks, H * 0.26 + 140, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    k53 = C.seg(t, c_2053, c_2053 + 0.6)
    if k53 > 0:
        lays.append(word("2053", k53, H - 90, 170, "head", C.GREY2, 0.04, x=W * 0.28, anchor="ms", rise=30))
        lays.append(label("ГОД", C.seg(t, c_god, c_god + 0.4), H - 90 - 180, 34, C.GREY_L, x=W * 0.28, anchor="ms", track=0.5))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_2053, 0.08, 0.25) if t >= c_2053 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 111 · слово «возможно» здесь главное · а что в реальности? ═════════════════════════
@scene("111")
def s111(t, dur):
    c_slovo = rel("111", 1060.41)
    c_glav = rel("111", 1062.0)
    c_real = rel("111", 1063.55)
    img = C.kb(dark_bg(seed=99, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    kv = C.seg(t, c_slovo, c_slovo + 0.5)
    lays = []
    if kv > 0:
        lays.append(word("«ВОЗМОЖНО»", kv, H * 0.46, 180, "head", C.WHITE, 0.06, x=W * 0.5, anchor="ms", rise=36))
        lays.append(red_line(C.seg(t, c_glav, c_glav + 0.5), W * 0.5 - 420, W * 0.5 + 420, H * 0.46 + 30, 10))
        lays.append(label("ЗДЕСЬ ГЛАВНОЕ", C.seg(t, c_glav, c_glav + 0.4), H * 0.46 + 90, 40, C.GREY_L, track=0.5))
    kr = C.seg(t, c_real, c_real + 0.45)
    if kr > 0:
        lays.append(word("А ЧТО В РЕАЛЬНОСТИ?", kr, H - 110, 80, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=22))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_glav, 0.08, 0.3) if t >= c_glav else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 112 · план МИД на 2027–2028 · ЕАЭС · не девять республик и не новое государство ═════════════════════════
@scene("112")
def s112(t, dur):
    c_mid = rel("112", 1065.84)
    c_plan = rel("112", 1068.64)
    c_eaes = rel("112", 1072.32)
    c_ne9 = rel("112", 1074.6)
    c_negos = rel("112", 1076.2)
    img = foto_bg("astana_a", t + 6, dur + 6, dark=0.65, zoom=0.05, cx=0.5, cy=0.45) if False else kaz_bg(t, dur, "Астана", dark=0.5, zoom=0.04)
    lays = [label("МИНИСТЕРСТВА ИНОСТРАННЫХ ДЕЛ КАЗАХСТАНА И РОССИИ", C.seg(t, c_mid, c_mid + 0.4), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_mid, c_mid + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    lays += card_in("mid_plan", t, c_plan - 0.3, W * 0.30, H * 0.52, scale=0.46, side=-1)
    kp = C.seg(t, c_plan, c_plan + 0.45)
    if kp > 0:
        lays.append(word("ПЛАН СОТРУДНИЧЕСТВА", kp, H * 0.84, 48, "head", C.GREY_L, 0.08, x=W * 0.30, anchor="ms", rise=16, maxw=W * 0.4))
        lays.append(word("2027–2028", C.seg(t, c_plan + 0.3, c_plan + 0.7), H * 0.84 + 80, 72, "head", C.WHITE, 0.06, x=W * 0.30, anchor="ms", rise=18))
    lays += card_in("eaeu", t, c_eaes - 0.2, W * 0.72, H * 0.52, scale=0.46, side=1)
    ke = C.seg(t, c_eaes, c_eaes + 0.45)
    if ke > 0:
        lays.append(word("ЕВРАЗИЙСКИЙ", ke, H * 0.84, 48, "head", C.GREY_L, 0.08, x=W * 0.72, anchor="ms", rise=16))
        lays.append(word("ЭКОНОМИЧЕСКИЙ СОЮЗ", C.seg(t, c_eaes + 0.3, c_eaes + 0.7), H * 0.84 + 80, 60, "head", C.WHITE, 0.06, x=W * 0.72, anchor="ms", rise=18, maxw=W * 0.44))
    for i, (txt, c) in enumerate((("НЕ ДЕВЯТЬ РЕСПУБЛИК", c_ne9), ("НЕ НОВОЕ ГОСУДАРСТВО", c_negos))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            lays.append(word(txt, k, H * 0.26 + i * 70, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16))
            lays.append(red_line(C.seg(t, c + 0.2, c + 0.5), W * 0.5 - 330, W * 0.5 + 330, H * 0.26 + i * 70 - 20, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ne9, 0.08, 0.25) if t >= c_ne9 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 113 · итого на одной карте: распад и объединение · оба с 2028 · территории разные, год один ═════════════════════════
@scene("113")
def s113(t, dur):
    c_itogo = rel("113", 1078.24)
    c_rasp = rel("113", 1078.88)
    c_ob = rel("113", 1079.7)
    c_28 = rel("113", 1081.6)
    c_terr = rel("113", 1083.13)
    c_god = rel("113", 1084.34)
    img = map_bg(t, dur, "Москва", dark=0.4, zoom=0.05, route=False)
    lays = [label("ИТОГО — НА ОДНОЙ КАРТЕ", C.seg(t, c_itogo, c_itogo + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_itogo, c_itogo + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            cracks_layer(C.seg(t, c_rasp, c_rasp + 1.5), seed=7, cx=W * 0.52, cy=H * 0.40, n=8, length=460)]
    kr = C.seg(t, c_rasp, c_rasp + 0.4)
    if kr > 0:
        lays.append(word("РАСПАД", kr, H * 0.30, 80, "head", C.WHITE, 0.08, x=W * 0.26, anchor="ms", rise=20))
    ko = C.seg(t, c_ob, c_ob + 1.2)
    if ko > 0:
        for i, name in enumerate(("Москва", "Астана", "Минск", "Ташкент", "Бишкек", "Баку", "Ереван", "Душанбе", "Ашхабад")):
            k = C.seg(ko, i / 9, (i + 1) / 9)
            if k > 0 and name in K.CITIES:
                x, y = RUS.xy(*K.CITIES[name])
                if 0 < x < W and 0 < y < H:
                    lays.append(rings_at(x, y, t - i * 0.1, 1.0, a0=int(150 * min(1, k * 2)), r1=120))
        lays.append(word("ОБЪЕДИНЕНИЕ", C.clamp(ko * 3), H * 0.30, 80, "head", C.WHITE, 0.08, x=W * 0.74, anchor="ms", rise=20))
    k28 = C.seg(t, c_28, c_28 + 0.8)
    if k28 > 0:
        lays.append(V.cifry(k28, t, px=300, text="2028", glow=0.8))
        lays.append(label("ОБА НАЧИНАЮТСЯ С", C.clamp(k28 * 2), H * 0.5 - 200, 36, C.WHITE, track=0.45))
    kt = C.seg(t, c_terr, c_terr + 0.4)
    if kt > 0:
        lays.append(word("ТЕРРИТОРИИ РАЗНЫЕ", kt, H - 150, 56, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=16))
    kg = C.seg(t, c_god, c_god + 0.45)
    if kg > 0:
        lays.append(word("ГОД ОДИН", kg, H - 70, 90, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=22))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_28, 0.08, 0.35) if t >= c_28 else out, t, dur, fi=0.0, fo=1.0, grain_k=0.035, vig=0.3)

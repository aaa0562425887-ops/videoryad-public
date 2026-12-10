#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — четвёртый кусок: блок 4 «Кажетта: сроки», сцены 65–84 (голос 600,65–773,05 с ≈ 2:52).

Его слово 10.12 по третьему куску: «больше динамики, накидать картинок, графиков, чтобы не заскучал» —
здесь под каждое существительное своя врезка: кадр интервью, карта, снимок издания, планеты, график.

Новые приёмы этого куска (на полку после приёмки):
* РЯД ОТВЕТОВ — кадры шести интервью влетают вразнобой и выстраиваются в ряд.
* ЛИНЕЙКА СРОКОВ — семь клеток внизу кадра: дата записи · что обещано; заполняется по ходу рассказа.
* ГРАФИК СДВИГА — лесенка «когда записано → какой год назван» рисуется по точкам; горизонталь 2030 стоит на месте.
* ТРИ ПЛАНЕТЫ — Луна, Марс, Сатурн (снимки NASA) подъезжают отпечатками.
* НАРЕЗКИ — три телефона с кусками одного выпуска схлопываются в один кадр-исходник.
* ВОЗВРАТ ЗАГАДКИ — карточка «36 месяцев» из блока 3 возвращается и получает штамп «РАЗГАДАНА».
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
from scenes import rel, badge, map_base, rings_at, phone_layer, paper_card, video_card, foto_bg, silhouette, _foto
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


# ─────────────────────────── клипы Кажетты (archiv, 144–240p — только в окне-карточке) ───────────────────────────
KZ = {
    "dimov_2504": "Kazhetta_K-AV01_Dimov_2025-04.mp4",
    "td_2507": "Kazhetta_K-AV02_TotalnyDzen_2025-07.mp4",
    "dimov_2409": "Kazhetta_K-AV04_Dimov_2024-09-12.mp4",
    "nova_2603": "Kazhetta_K-AV05_Nova_2026-03.mp4",
    "td_2307": "Kazhetta_V019_TotalnyDzen_2023-07-29.mp4",
    "td_2510": "Kazhetta_V021_TotalnyDzen_2025-10-16.mp4",
}
CAP = {
    "dimov_2504": ["Кажетта Ахметжанова", "подкаст Димова, апрель 2025"],
    "td_2507": ["Кажетта Ахметжанова", "«Тотальный дзен», июль 2025"],
    "dimov_2409": ["Кажетта Ахметжанова", "подкаст Димова, сентябрь 2024"],
    "nova_2603": ["Кажетта Ахметжанова", "эфир Ксении Новы, март 2026"],
    "td_2307": ["Кажетта Ахметжанова", "«Тотальный дзен», июль 2023"],
    "td_2510": ["Кажетта Ахметжанова", "«Тотальный дзен», октябрь 2025"],
}
CAP_K = ["Кажетта Ахметжанова", "шаманка, Казахстан"]


def kz_frame(key, tt, src=0.0, size=(640, 400)):
    return V.vid("kz_" + key + str(size), KZ[key], src, size=size).at(tt)


def kz_card(key, tt, src, w, h, lines=None):
    return video_card(kz_frame(key, tt, src, (w, h - 60)), w, h, lines or CAP[key])


# ─────────────────────────── карточки публикаций блока 4 ───────────────────────────
V.SHOTS.update({
    "nege_2022": ("shot_nege_2022.png", "NEGE.KZ", "26 апреля 2022", "Кажетта Ахметжанова: интервью на казахском", "Война будет то стихать, то разгораться ещё три года. В том же разговоре — три-четыре."),
    "mk_2022_12": ("shot_mk_2022_12.png", "МК", "27 декабря 2022", "Звезда «Битвы экстрасенсов» назвала неожиданную причину затягивания СВО", "Постепенная развязка — в двадцать третьем."),
    "mk_2023_09": ("shot_mk_2023_09.png", "МК", "10 сентября 2023", "«Для России наступит Золотой век»: экстрасенс раскрыла грядущее завершение СВО", "В 2024 году — переговоры без результата, конец — в 2025."),
    "mk_2024_11": ("shot_mk_2024_11.png", "МК", "17 ноября 2024", "«Наступает крайне опасный период»: звезда «Битвы экстрасенсов» предрекла серьёзные изменения на СВО", "Бои закончатся весной 2025, но провокации возможны до 2027."),
    "mk_2025_02": ("shot_mk_2025_02.png", "МК", "7 февраля 2025", "«Ждут потрясения и разоблачения»: экстрасенс назвала дату завершения СВО", "Тридцатый — это нормализация отношений."),
    "fedpress_2025_04": ("shot_fedpress_2025_04.png", "ФЕДЕРАЛПРЕСС", "апрель 2025", "Ясновидящая Кажетта Ахметжанова рассказала, когда закончится спецоперация", "До 2028 года — разрыв между элитами и обществом."),
    "bitva": ("shot_bitva.png", "ТЕЛЕШОУ", "", "«Битва экстрасенсов»", "Кажетта Ахметжанова — финалистка."),
})
# окна снимков (y-центр, высота; x-центр — SHOT_X): МК — дата + заголовок под баннером; ФедералПресс и NEGE — заголовок и верх фото
# окно — по ШИРИНЕ колонки (SHOT_W), чтобы заголовок входил целиком; y-центр — на заголовке (его замечание №11)
V.SHOT_VIEW.update({"mk_2023_09": (830, 0), "mk_2024_11": (850, 0), "mk_2025_02": (850, 0), "mk_2022_12": (840, 0),
                    "fedpress_2025_04": (540, 0), "nege_2022": (600, 0)})
V.SHOT_W.update({"mk_2023_09": 900, "mk_2024_11": 900, "mk_2025_02": 900, "mk_2022_12": 900, "fedpress_2025_04": 860, "nege_2022": 1080})
V.SHOT_X.update({"mk_2023_09": 800, "mk_2024_11": 800, "mk_2025_02": 800, "mk_2022_12": 800, "fedpress_2025_04": 800, "nege_2022": 790})
V.SHOT_VIEW.setdefault("bitva", (650, 1300))   # снимка нет — типографская карточка

# ─────────────────────────── карта Казахстана ───────────────────────────
K.CITIES.update({"Астана": (71.43, 51.17), "Алматы": (76.95, 43.24)})
KAZ = K.Okno(lon=(44.0, 90.0), lat=(38.0, 58.0))


def kaz_bg(tt, d, city="Астана", dark=0.25, zoom=0.06, gain=2.2):
    key = ("kazbase", gain)
    if key not in _kz_cache:
        base = K.base(KAZ, hot="Kazakhstan").convert("RGB")
        a = np.asarray(base, np.float32) * gain
        _kz_cache[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    img = _kz_cache[key]
    x, y = KAZ.xy(*K.CITIES[city])
    img = C.over(img, rings_at(x, y, tt, 1.0, a0=140)).convert("RGB")
    img = C.kb(img, tt / max(0.5, d), zoom, x / W, y / H)
    return C.fade(img, 1 - dark)


_kz_cache = {}


# ─────────────────────────── линейка сроков (семь клеток внизу) ───────────────────────────
LIN = [("АПР 2022", "+3 ГОДА"), ("ДЕК 2022", "2023"), ("СЕН 2023", "2025"), ("НОЯ 2024", "ВЕСНА 2025"),
       ("АПР 2025", "2026 / 27"), ("ОКТ 2025", "2028?"), ("МАР 2026", "+36 МЕС")]
LIN_Y = H - 150


def lineyka(ks, hl=None, dim=1.0, y=LIN_Y, stamps=None):
    """ks — появление клеток; hl — список индексов, подсвеченных белым; stamps — {i: (текст, k)}"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    gap = 14
    n = len(LIN)
    cw = (W - 2 * SAFE_X - (n - 1) * gap) / n
    ch = 96
    y0 = y - ch / 2
    A = lambda a: int(255 * C.clamp(a) * dim)
    for i, (when, what) in enumerate(LIN):
        k = ks[i] if i < len(ks) else 0.0
        x0 = SAFE_X + i * (cw + gap)
        box = [x0 * s, y0 * s, (x0 + cw) * s, (y0 + ch) * s]
        d.rectangle(box, outline=(70, 70, 76, A(0.9)), width=1 * s)
        if k <= 0:
            continue
        kk = C.out_cubic(k)
        on = hl is not None and i in hl
        d.rectangle(box, fill=(236, 236, 240, A(kk)) if on else (34, 34, 38, A(kk)))
        c1 = (60, 60, 66) if on else C.GREY_L
        c2 = (20, 20, 24) if on else C.WHITE
        C.tracked(d, (x0 + cw / 2) * s, (y0 + 34 + (1 - kk) * 10) * s, when, C.font("head_l", 24 * s), c1 + (A(kk),), 0.2, "ms")
        px = fit_px(what, "head", 34, cw - 16)
        C.tracked(d, (x0 + cw / 2) * s, (y0 + 76 + (1 - kk) * 10) * s, what, C.font("head", px * s), c2 + (A(kk),), 0.06, "ms")
    out = C.done(lay)
    lays = [out]
    if stamps:
        for i, (txt, k) in stamps.items():
            if k > 0:
                x0 = SAFE_X + i * (cw + gap)
                lays.append(shtamp(txt, k, x0 + cw / 2, y, angle=-8.0, px=30))
    return C.over(C.layer(), *lays)


# ─────────────────────────── график сдвига ───────────────────────────
# точки: (доля по X = порядок записи, названный год как число; None — не год)
PTS = [(0, 2025.3), (1, 2023.0), (2, 2025.0), (3, 2025.3), (4, 2026.5), (5, 2028.0), (6, 2029.2)]
GX0, GX1, GY0, GY1 = SAFE_X + 120, W - SAFE_X - 60, H * 0.72, H * 0.20
YEARS = (2023, 2030)


def gxy(i, yr):
    x = GX0 + (GX1 - GX0) * i / 6
    y = GY0 + (GY1 - GY0) * (yr - YEARS[0]) / (YEARS[1] - YEARS[0])
    return x, y


def grafik(k_axes, ks, k_line, k_2030=0.0, past=None, k_shift=0.0):
    """оси, точки (ks), лесенка (k_line 0…1 по всем точкам), горизонталь 2030, штампы «ПРОШЁЛ» (past = {i: k})"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    a = int(255 * C.clamp(k_axes))
    if a > 0:
        d.line([(GX0 * s, GY0 * s), (GX0 * s, GY1 * s)], fill=C.GREY2 + (a,), width=2 * s)
        d.line([(GX0 * s, GY0 * s), ((GX0 + (GX1 - GX0) * C.out_cubic(k_axes)) * s, GY0 * s)], fill=C.GREY2 + (a,), width=2 * s)
        f = C.font("head_r", 26 * s)
        for yr in range(YEARS[0], YEARS[1] + 1):
            _, y = gxy(0, yr)
            d.line([((GX0 - 10) * s, y * s), (GX0 * s, y * s)], fill=C.GREY + (a,), width=1 * s)
            C.tracked(d, (GX0 - 20) * s, (y + 9) * s, str(yr), f, C.GREY + (a,), 0.04, "rs")
        for i, (when, _) in enumerate(LIN):
            x, _ = gxy(i, YEARS[0])
            C.tracked(d, x * s, (GY0 + 36) * s, when, C.font("head_l", 20 * s), C.GREY + (a,), 0.2, "ms")
    # лесенка
    if k_line > 0:
        total = 6.0
        pos = C.clamp(k_line) * total
        pts = []
        for i, (ii, yr) in enumerate(PTS):
            if i <= pos:
                pts.append(gxy(ii, yr))
        if int(pos) < 6 and pos > int(pos):
            (xa, ya), (xb, yb) = gxy(*PTS[int(pos)]), gxy(*PTS[int(pos) + 1])
            f_ = pos - int(pos)
            pts.append((xa + (xb - xa) * f_, ya + (yb - ya) * f_))
        if len(pts) > 1:
            d.line([(x * s, y * s) for x, y in pts], fill=C.RED + (255,), width=5 * s)
    for i, (ii, yr) in enumerate(PTS):
        k = ks[i] if i < len(ks) else 0.0
        if k <= 0:
            continue
        x, y = gxy(ii, yr)
        r = 12 * C.out_back(C.clamp(k))
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=C.WHITE + (int(255 * C.clamp(k * 2)),))
    if k_2030 > 0:
        _, y = gxy(0, 2030)
        xe = GX0 + (GX1 - GX0) * C.out_cubic(k_2030)
        x = GX0
        while x < xe:
            d.line([(x * s, y * s), (min(x + 22, xe) * s, y * s)], fill=C.WHITE + (230,), width=3 * s)
            x += 36
        C.tracked(d, (GX1) * s, (y - 16) * s, "2030 — НА МЕСТЕ", C.font("head_l", 26 * s), C.WHITE + (int(255 * C.clamp(k_2030)),), 0.3, "rs")
    out = C.done(lay)
    lays = [out]
    if past:
        for i, k in past.items():
            if k > 0:
                x, y = gxy(*PTS[i])
                lays.append(shtamp("ПРОШЁЛ", k, x + 10, y - 60, angle=-10.0, px=30))
    if k_shift > 0:
        kk = C.out_cubic(k_shift)
        lay2 = C.layer()
        d2 = ImageDraw.Draw(lay2)
        (xa, ya), (xb, yb) = gxy(1, 2023.4), gxy(6, 2029.6)
        xe, ye = xa + (xb - xa) * kk, ya + (yb - ya) * kk
        d2.line([(xa * s, ya * s), (xe * s, ye * s)], fill=C.GREY_L + (200,), width=3 * s)
        if kk > 0.95:
            ang = math.atan2(yb - ya, xb - xa)
            for sgn in (1, -1):
                d2.line([(xb * s, yb * s), ((xb - 26 * math.cos(ang - sgn * 0.5)) * s, (yb - 26 * math.sin(ang - sgn * 0.5)) * s)], fill=C.GREY_L + (200,), width=3 * s)
        lays.append(C.done(lay2))
    return C.over(C.layer(), *lays)


# ═════════════════════════ 65 · вторая героиня · Кажетта · посчитаем сроки ═════════════════════════
@scene("65")
def s65(t, dur):
    c_vtor = rel("65", 600.73)
    c_kaz = rel("65", 601.79)
    c_sroki = rel("65", 603.23)
    img = kaz_bg(t, dur, "Астана", dark=0.45, zoom=0.05)
    lays = [label("ВТОРАЯ ГЕРОИНЯ", C.seg(t, c_vtor, c_vtor + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vtor, c_vtor + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kk = C.seg(t, c_kaz - 0.3, c_kaz + 0.4)
    if kk > 0:
        lays.append(V.portret_layer(kz_card("td_2307", t, 20.0 + t, 520, 500, CAP_K), W * 0.30, H * 0.56, kk, ang=-2.0, rise=70))
        lays.append(word("КАЖЕТТА", C.seg(t, c_kaz, c_kaz + 0.4), H * 0.46, 120, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=30))
        lays.append(word("АХМЕТЖАНОВА", C.seg(t, c_kaz + 0.25, c_kaz + 0.65), H * 0.46 + 110, 96, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=26))
    ks = C.seg(t, c_sroki, c_sroki + 0.5)
    if ks > 0:
        lays.append(label("У НЕЁ МЫ ПОСЧИТАЕМ СРОКИ", ks, H * 0.46 + 190, 34, C.GREY_L, x=W * 0.64, anchor="ms", track=0.35))
        lays.append(lineyka([0.0] * 7, dim=0.7))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_kaz, 0.08, 0.3) if t >= c_kaz else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 66 · шаманка из Казахстана · финалистка «Битвы экстрасенсов» ═════════════════════════
@scene("66")
def s66(t, dur):
    c_kaz = rel("66", 606.94)
    c_sham = rel("66", 607.73)
    c_kazah = rel("66", 608.4)
    c_fin = rel("66", 609.39)
    c_bitva = rel("66", 610.6)

    def a_kaz(tt, d):
        img = kaz_bg(tt, d, "Астана", dark=0.3, zoom=0.07)
        lays = [word("ШАМАНКА ИЗ КАЗАХСТАНА", C.seg(tt, c_sham - c_kaz, c_sham - c_kaz + 0.45), H * 0.30, 80, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=24),
                K.city_layer(["Астана", "Алматы"], C.seg(tt, 0.2, 0.7), okno=KAZ, px=30)]
        return C.over(img, *lays).convert("RGB")

    def b_astana(tt, d):
        img = foto_bg("astana_a", tt, d, dark=0.45, zoom=0.08, cx=0.5, cy=0.45)
        lays = [C.caption("Астана", None, None, k=C.seg(tt, 0.2, 0.6)),
                word("ШАМАНКА ИЗ КАЗАХСТАНА", 1.0, H * 0.30, 80, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=0)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    def c_show(tt, d):
        img = foto_bg("astana_a", tt + 1.0, d + 1.0, dark=0.6, zoom=0.08, cx=0.5, cy=0.45)
        lays = [label("ФИНАЛИСТКА ТЕЛЕШОУ", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        lays += card_in("bitva", tt, c_bitva - c_fin - 0.3, W * 0.5, H * 0.56, scale=0.6, side=1)
        kb_ = C.seg(tt, c_bitva - c_fin, c_bitva - c_fin + 0.4)
        if kb_ > 0:
            lays.append(word("«БИТВА ЭКСТРАСЕНСОВ»", kb_, H - 110, 72, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20, maxw=W * 0.8))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_kaz), (c_kazah, b_astana), (c_fin, c_show)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 67 · много лет даёт интервью · ряд · вопрос один ═════════════════════════
ROW_KEYS = ["td_2307", "dimov_2409", "dimov_2504", "td_2507", "td_2510", "nova_2603"]


@scene("67")
def s67(t, dur):
    c_mnogo = rel("67", 612.70)
    c_otv = rel("67", 613.98)
    c_ryad = rel("67", 615.3)
    c_vopros = rel("67", 616.46)
    c_kogda = rel("67", 617.3)
    img = C.kb(dark_bg(seed=23, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("МНОГО ЛЕТ ДАЁТ ИНТЕРВЬЮ", C.seg(t, c_mnogo, c_mnogo + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_mnogo, c_mnogo + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    # шесть карточек: сначала вразнобой, потом в ряд
    k_row = C.out_cubic(C.seg(t, c_ryad, c_ryad + 0.8))
    n = len(ROW_KEYS)
    rng = np.random.default_rng(5)
    scatter = [(W * rng.uniform(0.2, 0.8), H * rng.uniform(0.35, 0.75), rng.uniform(-14, 14)) for _ in range(n)]
    for i, key in enumerate(ROW_KEYS):
        k = C.seg(t, c_mnogo + 0.3 + i * 0.18, c_mnogo + 0.7 + i * 0.18)
        if k <= 0:
            continue
        sx, sy, sa = scatter[i]
        rx = SAFE_X + 140 + (W - 2 * SAFE_X - 280) * i / (n - 1)
        ry = H * 0.56
        cx, cy, ang = C.lerp(sx, rx, k_row), C.lerp(sy, ry, k_row), sa * (1 - k_row)
        card = kz_card(key, t, 5.0 + i * 3.0 + t * 0.5, 300, 300, [CAP[key][1].split(", ")[-1]])
        lays.append(V.portret_layer(card, cx, cy, k, ang=ang, rise=60))
    kv = C.seg(t, c_vopros, c_vopros + 0.4)
    if kv > 0:
        lays.append(label("ВОПРОС ВСЕГДА ОДИН", kv, H * 0.24, 34, C.GREY_L, track=0.4))
    kq = C.seg(t, c_kogda, c_kogda + 0.45)
    if kq > 0:
        lays.append(word("КОГДА ЗАКОНЧИТСЯ ВОЙНА?", kq, H - 110, 84, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=24, maxw=W * 0.9))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_kogda, 0.08, 0.3) if t >= c_kogda else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


def lin_scene(sid, v_date, v_card, card, idx, items, v_end_extra=None, bg="kaz", badge_kind="sam", v_badge=None):
    """сцена-клетка линейки: дата справа сверху, карточка издания, строки ответа слева, клетка загорается"""
    def fn(t, dur):
        c_date, c_card = rel(sid, v_date), rel(sid, v_card)
        if bg == "kaz":
            img = kaz_bg(t, dur, "Астана", dark=0.55, zoom=0.04)
        else:
            img = foto_bg(bg, t, dur, dark=0.6, zoom=0.06)
        lays = [K.date_tag(LIN[idx][0].replace("АПР", "АПРЕЛЬ").replace("ДЕК", "ДЕКАБРЬ").replace("СЕН", "СЕНТЯБРЬ").replace("НОЯ", "НОЯБРЬ").replace("ОКТ", "ОКТЯБРЬ").replace("МАР", "МАРТ"), C.seg(t, c_date, c_date + 0.4))]
        if card:
            lays += card_in(card, t, c_card, W * 0.70, H * 0.47, scale=0.52, side=1)
        if v_badge:
            cb = rel(sid, v_badge)
            lays.append(badge(badge_kind, C.seg(t, cb, cb + 0.5), SAFE_X + 150, 150, px=34))
        y = H * 0.30
        for n_, (txt, v, px, col) in enumerate(items):
            if n_ > 0:
                y += px * 1.3          # шаг — по кеглю ТЕКУЩЕЙ строки: крупное слово не лезет на мелкое над ним
            c = rel(sid, v)
            k = C.seg(t, c, c + 0.4)
            if k > 0:
                lays.append(word(txt, k, y, px, "head", col, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.44))
        ks = [1.0] * idx + [C.seg(t, c_date + 0.2, c_date + 0.6)] + [0.0] * (6 - idx)
        lays.append(lineyka(ks, hl=[idx], dim=0.9))
        out = C.over(img, *lays).convert("RGB")
        return C.finish(flash(out, t - c_date, 0.08, 0.25) if t >= c_date else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)
    return fn


# ═════════════════════════ 68 · апрель 2022 · интервью на казахском · три года / три-четыре ═════════════════════════
SCENES["68"] = lin_scene("68", 619.48, 621.42, "nege_2022", 0,
                         [("ВОЙНА БУДЕТ ТО СТИХАТЬ,", 622.0, 56, C.GREY_L), ("ТО РАЗГОРАТЬСЯ", 623.3, 56, C.GREY_L),
                          ("ЕЩЁ ТРИ ГОДА", 625.0, 90, C.WHITE), ("В ТОМ ЖЕ РАЗГОВОРЕ: ТРИ-ЧЕТЫРЕ", 628.59, 48, C.GREY_L)],
                         v_badge=621.42)

# ═════════════════════════ 69 · декабрь 2022 · развязка в 2023 ═════════════════════════
SCENES["69"] = lin_scene("69", 631.74, 632.3, "mk_2022_12", 1,
                         [("ПОСТЕПЕННАЯ РАЗВЯЗКА", 632.6, 60, C.GREY_L), ("В 2023", 633.5, 110, C.WHITE)], bg="step_a")

# ═════════════════════════ 70 · сентябрь 2023 · переговоры без результата · конец в 2025 · золотой век ═════════════════════════
SCENES["70"] = lin_scene("70", 634.70, 635.2, "mk_2023_09", 2,
                         [("2024 — ПЕРЕГОВОРЫ БЕЗ РЕЗУЛЬТАТА", 635.9, 48, C.GREY_L), ("КОНЕЦ — В 2025", 638.07, 96, C.WHITE),
                          ("ДАЛЬШЕ — ЗОЛОТОЙ ВЕК", 639.98, 64, C.WHITE)], v_badge=635.2)

# ═════════════════════════ 71 · ноябрь 2024 · бои до весны 2025 · провокации до 2027 ═════════════════════════
SCENES["71"] = lin_scene("71", 642.94, 643.4, "mk_2024_11", 3,
                         [("БОИ ЗАКОНЧАТСЯ", 644.1, 56, C.GREY_L), ("ВЕСНОЙ 2025", 645.1, 96, C.WHITE),
                          ("ПРОВОКАЦИИ ВОЗМОЖНЫ ДО 2027", 646.6, 52, C.GREY_L)], v_badge=643.4)


# ═════════════════════════ 72 · вот он, 2027, впервые · провокации · не власть и не Путин ═════════════════════════
@scene("72")
def s72(t, dur):
    c_vot = rel("72", 649.66)
    c_27 = rel("72", 649.9)
    c_vperv = rel("72", 650.73)
    c_zap = rel("72", 652.46)
    c_prov = rel("72", 654.9)
    c_ne = rel("72", 655.9)
    c_putin = rel("72", 656.9)
    c_vern = rel("72", 657.3)
    img = C.kb(dark_bg(seed=27, tone=(26, 24, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    k27 = C.seg(t, c_27, c_27 + 0.9)
    kz = C.out_cubic(C.seg(t, c_zap, c_zap + 0.6))
    lays = []
    if k27 > 0:
        lays.append(V.cifry(k27, t, px=int(C.lerp(440, 300, kz)), text="2027", glow=1.0 if k27 >= 1 else 0.5 * k27))
    lays.append(label("ВПЕРВЫЕ", C.seg(t, c_vperv, c_vperv + 0.4), H * 0.5 + 250 - 60 * kz, 44, C.WHITE, track=0.5))
    kzl = C.seg(t, c_zap, c_zap + 0.4)
    if kzl > 0:
        lays.append(label("ЗАПОМНИТЕ, В КАКОМ ВИДЕ ОН ПРОЗВУЧАЛ", kzl, 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
        lays.append(red_line(kzl, SAFE_X, SAFE_X + 90, 168, 3))
    kp = C.seg(t, c_prov, c_prov + 0.45)
    if kp > 0:
        lays.append(word("ПРОВОКАЦИИ", kp, H * 0.84, 110, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=30))
    for j, (txt, c) in enumerate((("НЕ ВЛАСТЬ", c_ne), ("НЕ ПУТИН", c_putin))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            x = W * (0.22 if j == 0 else 0.78)
            lays.append(word(txt, k, H * 0.30, 64, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=18))
            lays.append(red_line(C.seg(t, c + 0.2, c + 0.5), x - 180, x + 180, H * 0.30 - 22, 6))
    kv = C.seg(t, c_vern, c_vern + 0.4)
    if kv > 0:
        lays.append(label("К ЭТОМУ МЫ ВЕРНЁМСЯ", kv, H - 70, 30, C.GREY_L, track=0.35))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_27, 0.08, 0.4) if t >= c_27 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


def video_scene(sid, key, src, v_date, v_card, idx, items, v_badge, date_text):
    """сцена с живым кадром интервью: карточка-видео справа, строки слева, клетка линейки"""
    def fn(t, dur):
        c_date, c_card, c_b = rel(sid, v_date), rel(sid, v_card), rel(sid, v_badge)
        img = C.kb(dark_bg(seed=31 + idx, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
        kc = C.seg(t, c_card, c_card + 0.6)
        lays = [K.date_tag(date_text, C.seg(t, c_date, c_date + 0.4))]
        if kc > 0:
            lays.append(V.portret_layer(kz_card(key, t, src + t, 720, 540), W * 0.68, H * 0.46, kc, ang=-1.5, rise=70))
        lays.append(badge("sam", C.seg(t, c_b, c_b + 0.5), SAFE_X + 150, 150, px=34))
        y = H * 0.30
        for n_, (txt, v, px, col) in enumerate(items):
            if n_ > 0:
                y += px * 1.3
            c = rel(sid, v)
            k = C.seg(t, c, c + 0.4)
            if k > 0:
                lays.append(word(txt, k, y, px, "head", col, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.40))
        ks = [1.0] * idx + [C.seg(t, c_date + 0.2, c_date + 0.6)] + [0.0] * (6 - idx)
        lays.append(lineyka(ks, hl=[idx], dim=0.9))
        out = C.over(img, *lays).convert("RGB")
        return C.finish(flash(out, t - c_card, 0.08, 0.25) if t >= c_card else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)
    return fn


# ═════════════════════════ 73 · апрель 2025 · подкаст Димова · не закончится · 2026/27 · неспокойно до 2030 ═════════════════════════
SCENES["73"] = video_scene("73", "dimov_2504", 2.0, 658.66, 660.79, 4,
                           [("В ЭТОМ ГОДУ ВОЙНА НЕ ЗАКОНЧИТСЯ", 663.02, 48, C.GREY_L), ("ЕСЛИ ЗАКОНЧИТСЯ —", 664.92, 48, C.GREY_L),
                            ("В 2026 ИЛИ 2027", 666.15, 84, C.WHITE), ("НЕСПОКОЙНО — ДО 2030", 668.53, 56, C.GREY_L)],
                           662.78, "АПРЕЛЬ 2025")

# ═════════════════════════ 74 · октябрь 2025 · «Тотальный дзен» · впервые 2028 · видение до 2030 ═════════════════════════
SCENES["74"] = video_scene("74", "td_2510", 4.0, 671.41, 672.97, 5,
                           [("ЗДЕСЬ ВПЕРВЫЕ ПОЯВЛЯЕТСЯ", 674.5, 44, C.GREY_L), ("2028 — НАВЕРНОЕ", 676.14, 96, C.WHITE),
                            ("НО ЕЁ СОБСТВЕННОЕ ВИДЕНИЕ —", 679.10, 44, C.GREY_L), ("ДО 2030 ГОДА", 680.86, 84, C.WHITE)],
                           675.2, "ОКТЯБРЬ 2025")


# ═════════════════════════ 75 · основание — положение Луны, Марса и Сатурна ═════════════════════════
@scene("75")
def s75(t, dur):
    c_osn = rel("75", 684.27)
    c_luna = rel("75", 686.6)
    c_mars = rel("75", 687.66)
    c_sat = rel("75", 688.3)
    img = C.kb(dark_bg(seed=41, tone=(14, 14, 20)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ОСНОВАНИЕ ОНА НАЗЫВАЕТ САМА", C.seg(t, c_osn, c_osn + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_osn, c_osn + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("sam", C.seg(t, c_osn + 0.5, c_osn + 1.0), SAFE_X + 150, 215, px=30),
            V.portret_layer(kz_card("td_2510", t, 12.0 + t, 440, 400), W * 0.17, H * 0.60, C.seg(t, 0.0, 0.6), ang=-2.0, rise=60)]
    for i, (stem, name, c) in enumerate((("luna_a", "Луна", c_luna), ("mars_a", "Марс", c_mars), ("saturn_a", "Сатурн", c_sat))):
        k = C.seg(t, c, c + 0.6)
        if k > 0:
            tex = V.portret(_foto(stem), 400, 400, [name, "снимок NASA"], bw=False, cy_crop=0.5)
            lays.append(V.portret_layer(tex, W * (0.44 + 0.21 * i), H * 0.60, k, ang=(-3.0, 2.0, -2.0)[i], rise=80))
    kp = C.seg(t, c_osn + 0.6, c_osn + 1.0)
    if kp > 0:
        lays.append(word("ПОЛОЖЕНИЕ ПЛАНЕТ", kp, H * 0.30, 72, "head", C.WHITE, 0.08, x=W * 0.62, anchor="ms", rise=20))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_luna, c_mars, c_sat):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.3)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 76 · март 2026 · Ксения Нова · ещё 36 месяцев · с сегодняшнего дня ═════════════════════════
@scene("76")
def s76(t, dur):
    c_mart = rel("76", 690.01)
    c_ved = rel("76", 693.31)
    c_spr = rel("76", 694.83)
    c_otvet = rel("76", 697.3)
    c_36 = rel("76", 697.87)
    c_utoch = rel("76", 700.0)
    c_da = rel("76", 701.05)
    c_seg = rel("76", 701.54)
    img = C.kb(dark_bg(seed=37, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    kc = C.seg(t, c_mart + 0.3, c_mart + 0.9)
    lays = [K.date_tag("МАРТ 2026", C.seg(t, c_mart, c_mart + 0.4), sub="11 марта")]
    if kc > 0:
        lays.append(V.portret_layer(kz_card("nova_2603", t, 10.0 + t, 720, 540), W * 0.30, H * 0.46, kc, ang=1.5, rise=70))
    lays.append(badge("sam", C.seg(t, c_otvet, c_otvet + 0.5), W * 0.70, 150, px=34))
    kv = C.seg(t, c_ved, c_ved + 0.4)
    if kv > 0:
        lays.append(label("ВЕДУЩАЯ КСЕНИЯ НОВА", kv, H * 0.28, 32, C.GREY_L, x=W * 0.55, anchor="ls", track=0.35))
    ks = C.seg(t, c_spr, c_spr + 0.4)
    if ks > 0:
        lays.append(word("— КОГДА ВСЁ ЗАКОНЧИТСЯ?", ks, H * 0.36, 48, "head", C.GREY_L, 0.06, x=W * 0.55, anchor="ls", rise=16, maxw=W * 0.42))
    k36 = C.seg(t, c_36, c_36 + 0.6)
    if k36 > 0:
        lays.append(word("— ЕЩЁ 36 МЕСЯЦЕВ", k36, H * 0.46, 72, "head", C.WHITE, 0.06, x=W * 0.55, anchor="ls", rise=20, maxw=W * 0.42))
    ku = C.seg(t, c_utoch, c_utoch + 0.4)
    if ku > 0:
        lays.append(word("— С СЕГОДНЯШНЕГО ДНЯ?", ku, H * 0.56, 48, "head", C.GREY_L, 0.06, x=W * 0.55, anchor="ls", rise=16, maxw=W * 0.42))
    kd = C.seg(t, c_da, c_da + 0.4)
    if kd > 0:
        lays.append(word("— ДА. С СЕГОДНЯШНЕГО ДНЯ.", kd, H * 0.66, 64, "head", C.WHITE, 0.06, x=W * 0.55, anchor="ls", rise=20, maxw=W * 0.42))
        lays.append(red_line(C.seg(t, c_seg, c_seg + 0.5), W * 0.55, W * 0.55 + 520, H * 0.66 + 24, 6))
    ks7 = [1.0] * 6 + [C.seg(t, c_36, c_36 + 0.5)]
    lays.append(lineyka(ks7, hl=[6], dim=0.9))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_36, 0.08, 0.35) if t >= c_36 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 76b · ВСТАВКА: её собственный голос — «36 месяцев ещё будут идти… с сегодняшнего дня» (клип Новы 8,2–16,0 с) ═════════════════════════
BITE_START, BITE_DUR = 8.2, 7.8


@scene("76b")
def s76b(t, dur):
    img = C.kb(dark_bg(seed=37, tone=(24, 23, 26)), (t + 13) / max(0.5, dur + 13), 0.03, 0.5, 0.5)
    lays = [V.portret_layer(kz_card("nova_2603", t, BITE_START, 900, 640), W * 0.34, H * 0.50, 1.0, ang=1.0, rise=0),
            badge("sam", 1.0, W * 0.72, 150, px=40, scale=1.1),
            K.date_tag("МАРТ 2026", 1.0, sub="11 марта", x=W - SAFE_X, y=H - 120)]
    # её слова — набираются по ходу звука (секунды вставки от начала клипа 8,2)
    x0 = W * 0.60
    for i, (txt, c) in enumerate((("— 36 МЕСЯЦЕВ ЕЩЁ БУДУТ ИДТИ", 1.3), ("— С СЕГОДНЯШНЕГО ДНЯ?", 3.66), ("— ДА, С СЕГОДНЯШНЕГО ДНЯ", 4.5))):
        k = C.seg(t, c, c + 1.2)
        if k > 0:
            px = fit_px(txt, "head", 48 if i != 1 else 40, W - SAFE_X - x0 - 20, 0.04)   # строка не уходит за правый край
            lays.append(fx.typed(txt, k, "head", px, C.WHITE if i != 1 else C.GREY_L, x0, H * 0.36 + i * 100, 0.04, k < 1, t))
    lays.append(lineyka([1.0] * 7, hl=[6], dim=0.9))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 77 · вот и разгадка · 11 марта 2026 + 36 месяцев = март 2029 · наш расчёт ═════════════════════════
@scene("77")
def s77(t, dur):
    c_razg = rel("77", 702.6)
    c_vyp = rel("77", 703.6)
    c_11 = rel("77", 704.75)
    c_prib = rel("77", 707.59)
    c_mart29 = rel("77", 709.6)
    c_nash = rel("77", 711.4)
    c_sama = rel("77", 712.5)
    lx, _ = fx.lampa_pos(t, W * 0.5, 120.0, 4.5, 1.0)
    img = stol(t, dur, lx, dark=0.1, zoom=0.03)
    c36 = pcard("z36", 520, 600, ["месяцев"], big="36", seed=12)
    kk = C.out_cubic(C.seg(t, 0.0, 0.6))
    lays = [V.portret_layer(c36, C.lerp(W * 0.5, W * 0.24, kk), H * 0.56, 1.0, ang=-4.0, rise=0),
            shtamp("РАЗГАДКА", C.seg(t, c_razg, c_razg + 0.5), W * 0.24 + 30, H * 0.56 + 40, angle=-12.0, px=70),
            label("ВОТ И РАЗГАДКА", C.seg(t, c_razg, c_razg + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_razg, c_razg + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    xr = W * 0.68
    k11 = C.seg(t, c_11, c_11 + 0.4)
    if k11 > 0:
        lays.append(label("ВЫПУСК ВЫШЕЛ", C.seg(t, c_vyp, c_vyp + 0.4), H * 0.36 - 100, 28, C.GREY_L, x=xr, anchor="ms", track=0.35))
        lays.append(word("11.03.2026", k11, H * 0.36, 96, "head_r", C.WHITE, 0.04, x=xr, anchor="ms", rise=24))
    kp = C.seg(t, c_prib, c_prib + 0.4)
    if kp > 0:
        lays.append(word("+ 36 МЕСЯЦЕВ", kp, H * 0.36 + 110, 72, "head", C.RED, 0.06, x=xr, anchor="ms", rise=20))
        lays.append(red_line(kp, xr - 320, xr + 320, H * 0.36 + 150, 4))
    kf = C.seg(t, c_prib + 0.5, c_mart29 + 0.4)
    if kf > 0:
        lays.append(fx.flip_number(["МАРТ 2026", "МАРТ 2027", "МАРТ 2028", "МАРТ 2029"], kf, xr, H * 0.36 + 290, px=130, color=C.WHITE))
    kn = C.seg(t, c_nash, c_nash + 0.4)
    if kn > 0:
        lays.append(shtamp("НАШ РАСЧЁТ", kn, xr + 20, H * 0.36 + 440, angle=-7.0, px=56))
    ksm = C.seg(t, c_sama, c_sama + 0.4)
    if ksm > 0:
        lays.append(label("САМА ОНА ГОД НЕ НАЗЫВАЛА", ksm, H - 110, 32, C.GREY_L, x=xr, anchor="ms", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_razg, c_nash):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.3)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 78 · оговорка: ноябрьские ролики — нарезки мартовского выпуска ═════════════════════════
@scene("78")
def s78(t, dur):
    c_ogov = rel("78", 714.90)
    c_kor = rel("78", 716.0)
    c_noya = rel("78", 718.03)
    c_narez = rel("78", 720.58)
    c_mart = rel("78", 722.0)
    c_nov = rel("78", 723.39)
    c_net = rel("78", 725.0)
    img = C.kb(dark_bg(seed=43, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ВАЖНАЯ ОГОВОРКА", C.seg(t, c_ogov, c_ogov + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_ogov, c_ogov + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kc = C.out_cubic(C.seg(t, c_narez, c_narez + 0.8))
    # три телефона с кусками выпуска → схлопываются в один кадр-исходник
    for i in range(3):
        k = C.seg(t, c_kor + i * 0.2, c_kor + 0.5 + i * 0.2)
        if k <= 0:
            continue
        fr = kz_frame("nova_2603", t, 20.0 + i * 30.0, (540, 960))
        x = C.lerp(W * (0.25 + 0.25 * i), W * 0.30, kc)
        lays.append(phone_layer(fr, x, H * 0.56, 0.5, k, a=1 - 0.5 * kc * (i != 1)))
    kn = C.seg(t, c_noya, c_noya + 0.4)
    if kn > 0:
        lays.append(K.date_tag("НОЯБРЬ 2026", kn, sub="короткие ролики"))
    if kc > 0:
        card = kz_card("nova_2603", t, 10.0 + t, 640, 480)
        lays.append(V.portret_layer(card, W * 0.70, H * 0.52, kc, ang=1.5, rise=60))
        lays.append(label("ТОТ ЖЕ МАРТОВСКИЙ ВЫПУСК", C.clamp(kc * 2), H * 0.52 + 290, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35))
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        x = W * 0.30 + 160
        xe = x + (W * 0.70 - 330 - x) * kc
        while x < xe:
            d.line([(x * SS, H * 0.56 * SS), ((x + 18) * SS, H * 0.56 * SS)], fill=C.RED + (255,), width=4 * SS)
            x += 30
        lays.append(C.done(lay))
    km = C.seg(t, c_narez, c_narez + 0.4)
    if km > 0:
        lays.append(word("НАРЕЗКИ", km, H * 0.24, 96, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=24))
    kv = C.seg(t, c_nov, c_nov + 0.4)
    if kv > 0:
        lays.append(word("НОВЫХ ПРОРОЧЕСТВ В НИХ НЕТ", kv, H - 110, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.84))
        lays.append(red_line(C.seg(t, c_net, c_net + 0.4), W * 0.5 - 420, W * 0.5 + 420, H - 90, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_narez, 0.08, 0.3) if t >= c_narez else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 79 · весь ряд: 23 · 25 · 26/27 · 28 · март 29 (график) ═════════════════════════
@scene("79")
def s79(t, dur):
    c_teper = rel("79", 724.5)
    c_ryad = rel("79", 725.9)
    c_23 = rel("79", 726.5)
    c_25 = rel("79", 727.9)
    c_2627 = rel("79", 729.71)
    c_28 = rel("79", 732.5)
    c_29 = rel("79", 733.9)
    img = C.kb(dark_bg(seed=47, tone=(22, 22, 26)), t / max(0.5, dur), 0.02, 0.5, 0.5)
    k_ax = C.seg(t, c_teper, c_teper + 0.8)
    marks = [(c_23, 1), (c_25, 2), (c_2627, 4), (c_28, 5), (c_29, 6)]
    ks = [0.0] * 7
    ks[0] = C.seg(t, c_ryad, c_ryad + 0.4)
    ks[3] = C.seg(t, c_25 + 0.3, c_25 + 0.7)
    for c, i in marks:
        ks[i] = C.seg(t, c, c + 0.4)
    k_line = C.seg(t, c_ryad, c_29 + 0.4)
    lays = [grafik(k_ax, ks, k_line),
            label("ТЕПЕРЬ ПОСМОТРИТЕ НА ВЕСЬ РЯД", C.seg(t, c_teper, c_teper + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_teper, c_teper + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    for (c, i), txt in zip(marks, ("2023", "2025", "2026 / 27", "2028", "МАРТ 2029")):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            x, y = gxy(*PTS[i])
            lays.append(word(txt, k, y - 30, 40, "head", C.WHITE, 0.06, x=x, anchor="ms", rise=14))
    hl = [i for c, i in marks if t >= c]
    lays.append(lineyka([1.0] * 7, hl=hl, dim=0.8))
    out = C.over(img, *lays).convert("RGB")
    for c, _ in marks:
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.2)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 80 · срок сдвигается · первые два прошли · на месте — 2030 ═════════════════════════
@scene("80")
def s80(t, dur):
    c_sdv = rel("80", 735.6)
    c_perv = rel("80", 738.91)
    c_proshli = rel("80", 739.9)
    c_meste = rel("80", 740.6)
    c_30 = rel("80", 741.5)
    img = C.kb(dark_bg(seed=47, tone=(22, 22, 26)), (t + 12) / max(0.5, dur + 12), 0.02, 0.5, 0.5)
    past = {1: C.seg(t, c_proshli, c_proshli + 0.4), 2: C.seg(t, c_proshli + 0.25, c_proshli + 0.65)}
    lays = [grafik(1.0, [1.0] * 7, 1.0, k_2030=C.seg(t, c_meste, c_meste + 0.8), past=past, k_shift=C.seg(t, c_sdv, c_sdv + 1.0)),
            label("СРОК СДВИГАЕТСЯ ОТ ЗАПИСИ К ЗАПИСИ", C.seg(t, c_sdv, c_sdv + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_sdv, c_sdv + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kp = C.seg(t, c_perv, c_perv + 0.4)
    if kp > 0:
        lays.append(label("ПЕРВЫЕ ДВА УЖЕ ПРОШЛИ", kp, 215, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    k30 = C.seg(t, c_30, c_30 + 0.5)
    if k30 > 0:
        lays.append(word("2030", k30, H * 0.20 - 40, 110, "head", C.WHITE, 0.04, x=W - SAFE_X, anchor="rs", rise=24))
    lays.append(lineyka([1.0] * 7, hl=None, dim=0.6, stamps={1: ("ПРОШЁЛ", past[1]), 2: ("ПРОШЁЛ", past[2])}))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_30, 0.08, 0.3) if t >= c_30 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 81 · точность: февраль 2025 — 2030 это нормализация отношений, не дата последнего боя ═════════════════════════
@scene("81")
def s81(t, dur):
    c_toch = rel("81", 742.51)
    c_fev = rel("81", 744.0)
    c_obyas = rel("81", 746.11)
    c_30 = rel("81", 747.54)
    c_norm = rel("81", 748.6)
    c_ne = rel("81", 750.0)
    img = kaz_bg(t, dur, "Астана", dark=0.55, zoom=0.04)
    lays = [label("НО И ТУТ НУЖНА ТОЧНОСТЬ", C.seg(t, c_toch, c_toch + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_toch, c_toch + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("ФЕВРАЛЬ 2025", C.seg(t, c_fev, c_fev + 0.4)),
            badge("sam", C.seg(t, c_obyas, c_obyas + 0.5), SAFE_X + 150, 215, px=30)]
    lays += card_in("mk_2025_02", t, c_fev + 0.2, W * 0.70, H * 0.50, scale=0.52, side=1)
    k30 = C.seg(t, c_30, c_30 + 0.4)
    if k30 > 0:
        lays.append(word("2030 —", k30, H * 0.42, 110, "head", C.WHITE, 0.04, x=SAFE_X, anchor="ls", rise=24))
    kn = C.seg(t, c_norm, c_norm + 0.45)
    if kn > 0:
        lays.append(word("НОРМАЛИЗАЦИЯ ОТНОШЕНИЙ", kn, H * 0.42 + 90, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.42))
    kne = C.seg(t, c_ne, c_ne + 0.4)
    if kne > 0:
        lays.append(word("НЕ ДАТА ПОСЛЕДНЕГО БОЯ", kne, H * 0.42 + 180, 48, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=16, maxw=W * 0.42))
        lays.append(red_line(C.seg(t, c_ne + 0.2, c_ne + 0.5), SAFE_X, SAFE_X + 560, H * 0.42 + 164, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_30, 0.08, 0.25) if t >= c_30 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 82 · Россия изнутри · ФедералПресс · до 2028 — разрыв между элитами и обществом ═════════════════════════
@scene("82")
def s82(t, dur):
    c_odna = rel("82", 751.23)
    c_apr = rel("82", 753.4)
    c_fed = rel("82", 755.2)
    c_per = rel("82", 756.3)
    c_do28 = rel("82", 757.07)
    c_razryv = rel("82", 759.39)
    c_elit = rel("82", 760.2)
    c_obsh = rel("82", 761.0)
    img = foto_bg(pick("moscow_b", "kremlin_b"), t, dur, dark=0.6, zoom=0.06, cx=0.5, cy=0.5)

    def a_card(tt, d):
        lays = [label("ОДНА ФРАЗА ПРО РОССИЮ ИЗНУТРИ", C.seg(tt, c_odna, c_odna + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, c_odna, c_odna + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                K.date_tag("АПРЕЛЬ 2025", C.seg(tt, c_apr, c_apr + 0.4)),
                badge("pereskaz", C.seg(tt, c_per, c_per + 0.5), SAFE_X + 150, 215, px=30),
                word("РОССИЯ ИЗНУТРИ", C.seg(tt, c_odna + 0.4, c_odna + 0.8), H * 0.34, 84, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=22, maxw=W * 0.42)]
        lays += card_in("fedpress_2025_04", tt, c_fed, W * 0.68, H * 0.50, scale=0.52, side=1)
        kd = C.seg(tt, c_do28, c_do28 + 0.4)
        if kd > 0:
            lays.append(word("ДО 2028 ГОДА", kd, H * 0.46, 90, "head", C.WHITE, 0.06, x=SAFE_X, anchor="ls", rise=22, maxw=W * 0.4))
        return C.over(img, *lays).convert("RGB")

    def b_seam(tt, d):
        k = C.seg(tt, 0.0, 0.7)
        px = fit_px("ОБЩЕСТВО", "head", 110, W / 2 - 60 - SAFE_X)
        lays = [seam_split("ЭЛИТЫ", "ОБЩЕСТВО", k, tt, px=px),
                label("РАЗРЫВ", C.clamp(k * 2), H * 0.30, 60, C.WHITE, track=0.6),
                K.date_tag("АПРЕЛЬ 2025", 1.0),
                badge("pereskaz", 1.0, SAFE_X + 150, 150, px=30),
                label("ДО 2028 ГОДА · В ПЕРЕСКАЗЕ ИЗДАНИЯ", C.clamp(k * 2), H - 110, 30, C.GREY_L, track=0.35)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_card), (c_razryv, b_seam)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 83 · это пересказ · сверить не удалось · одна загадка закрыта, остались две ═════════════════════════
@scene("83")
def s83(t, dur):
    c_per = rel("83", 763.99)
    c_sver = rel("83", 765.0)
    c_ne = rel("83", 766.47)
    c_odna = rel("83", 767.4)
    c_dve = rel("83", 768.69)
    lx, _ = fx.lampa_pos(t, W * 0.5, 300.0, 3.6)
    img = stol(t, dur, lx, dark=0.1, zoom=0.04)
    kf = 1.0 - 0.6 * C.out_cubic(C.seg(t, c_odna - 0.3, c_odna + 0.3))
    lays = [V.card_layer(V.page_card("fedpress_2025_04"), W * 0.5, H * 0.58, scale=0.5 * kf, tilt=0.0, rot=-2.0, a=0.6 * kf),
            badge("pereskaz", C.seg(t, c_per, c_per + 0.5), W * 0.5, H * 0.20, px=44, scale=1.2),
            label("СВЕРИТЬ С ЗАПИСЬЮ НЕ УДАЛОСЬ", C.seg(t, c_sver, c_sver + 0.4), H * 0.20 + 70, 32, C.GREY_L, track=0.35)]
    for j in range(2):
        kq = C.seg(t, c_ne + j * 0.2, c_ne + 0.3 + j * 0.2)
        if kq > 0:
            lays.append(C.text_layer(["?"], "head", int(80 * (1.6 - 0.6 * C.out_cubic(kq))), C.RED, W * 0.5 + 330 + j * 70, H * 0.20 + 10, "ms", 0.0, a=kq))
    ko = C.seg(t, c_odna, c_odna + 0.6)
    if ko > 0:
        c36 = pcard("z36", 420, 480, ["месяцев"], big="36", seed=12)
        cgz = pcard("z2013", 420, 480, ["газета"], big="2013", seed=14)
        lays.append(V.portret_layer(c36, W * 0.22, H * 0.60, ko, ang=-4.0, rise=60))
        lays.append(shtamp("РАЗГАДАНА", C.seg(t, c_odna + 0.3, c_odna + 0.7), W * 0.22 + 10, H * 0.60 + 20, angle=-12.0, px=48))
        kd = C.seg(t, c_dve, c_dve + 0.6)
        lays.append(V.portret_layer(cgz, W * 0.52, H * 0.60, kd, ang=3.0, rise=60))
        lays.append(silhouette(kd, W * 0.80, H * 0.62, 400))
        lays.append(label("ЖЕНЩИНА ВО ГЛАВЕ", C.clamp(kd * 2), H * 0.62 + 240, 26, C.GREY_L, x=W * 0.80, anchor="ms", track=0.3))
        lays.append(label("ОДНА ЗАГАДКА ЗАКРЫТА · ОСТАЛИСЬ ДВЕ", C.clamp(kd * 2), H - 90, 32, C.WHITE, track=0.35))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_odna, 0.08, 0.25) if t >= c_odna else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 84 · газета 13-го подождёт · сначала — женщина во главе России ═════════════════════════
@scene("84")
def s84(t, dur):
    c_gaz = rel("84", 770.08)
    c_podozh = rel("84", 771.2)
    c_snach = rel("84", 771.9)
    c_zhen = rel("84", 773.14)
    img = foto_bg(pick("kremlin_d", "moscow_b"), t, dur, dark=0.6, zoom=0.06, cx=0.5, cy=0.4)
    kk = C.out_cubic(C.seg(t, c_podozh, c_podozh + 0.6))
    cgz = pcard("z2013", 420, 480, ["газета"], big="2013", seed=14)
    lays = [V.portret_layer(cgz, C.lerp(W * 0.30, W * 0.12, kk), C.lerp(H * 0.56, H * 0.80, kk), C.seg(t, 0.0, 0.3), ang=3.0, rise=40, a=1 - 0.5 * kk),
            label("ГАЗЕТА 2013 ГОДА ПОДОЖДЁТ", C.seg(t, c_gaz, c_gaz + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_gaz, c_gaz + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    ks = C.seg(t, c_snach, c_snach + 0.6)
    if ks > 0:
        lays.append(silhouette(ks, W * 0.5, H * 0.58, 480))
        lays.append(word("СНАЧАЛА —", C.seg(t, c_snach, c_snach + 0.4), H * 0.28, 56, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=18))
        lays.append(word("ЖЕНЩИНА ВО ГЛАВЕ РОССИИ", C.seg(t, c_snach + 0.3, c_snach + 0.7), H - 110, 84, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=24, maxw=W * 0.9))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_snach, 0.08, 0.3) if t >= c_snach else out, t, dur, fi=0.0, fo=1.0, grain_k=0.035, vig=0.3)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Часть первая, блоки А3 «КРЕМЛЬ, 1974. ТРИ КОНВЕРТА» и А4 «ЧЕЛОВЕК С ГОЛУБЫМИ ГЛАЗАМИ» — сцены 24–39."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import karta as K
import vfx as V
import m
from core import W, H, SS
from m import (SCENES, scene, cue, pod, head, big_date, shtamp, doska, shot_card, outlet_tag, card_in, highlight,
               siluet, konvert, konvert_layer, papki_layer, zal, schetchik, foto_bg, foto_kb, hron, film_t)
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px
from scenes import (bg, fin, map_light, BREZH, CAP_BREZH, POD_SSSR, POD_RASSK, POTS, CAP_POTS, EUROPE)

CAP_KHR = ("Никита Хрущёв", "Вена · 1961", "Госдеп США · общественное достояние")
CAP_AND = ("Юрий Андропов", "1982", "ТАСС · общественное достояние")
CAP_GORB = ("Михаил Горбачёв", "1988", "РИА Новости · CC BY-SA 3.0")
CAP_YEL = ("Борис Ельцин", "1990-е", "kremlin.ru · CC BY 4.0")
CAP_99 = ("Кремль", "31 декабря 1999", "kremlin.ru · CC BY 4.0")
CAP_SOCHI = ("Сочи", "Олимпийский парк", "фото FingerWiki · CC BY-SA 4.0")
UA = K.UA
RUS = K.Okno(lon=(18.0, 62.0), lat=(38.0, 66.0))
K.CITIES.update({"Сочи": (39.72, 43.60), "Симферополь": (34.10, 44.95), "Ставрополь": (41.97, 45.04), "Санкт-Петербург": (30.32, 59.94)})


# ═════════════════════════ 24 · 8 НОЯБРЯ 1974 · Брежнев · «я материалист» ═════════════════════════
@scene("24")
def s24(t, dur):
    c_kab = cue("24", "Кабинет Генерального")
    c_brezh = cue("24", "Брежнев слушает")
    c_mat = cue("24", "я материалист")
    c_part = cue("24", "Партия мистику")

    def a_date(tt, d):
        img = bg(50, (10, 10, 12), tt, d)
        lays = [pod(POD_SSSR, C.seg(tt, 0.3, 0.8))] + big_date("8 НОЯБРЯ 1974", C.seg(tt, 0.1, 0.8), y=H * 0.5, px=170)
        img = C.over(img, *lays).convert("RGB")
        return flash(img, tt - 0.1, 0.08, 0.4) if tt >= 0.1 else img

    def b_brezh(tt, d):
        img = hron("br1", BREZH, tt, 36.0, CAP_BREZH, push=0.03, hand=1.8, k_grade=0.8)
        img = m.bottom_shade(img, 380, 0.55)
        k1 = C.seg(tt, c_mat - c_brezh, c_mat - c_brezh + 0.9)
        k2 = C.seg(tt, c_part - c_brezh, c_part - c_brezh + 1.0)
        lays = [pod(POD_SSSR, 1.0), label("КАБИНЕТ ГЕНЕРАЛЬНОГО СЕКРЕТАРЯ", C.seg(tt, 0.2, 0.7), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.2, 0.7), SAFE_X, SAFE_X + 70, 164, 3)]
        if k1 > 0:
            lays.append(fx.typed("«Вольф Григорьевич, я материалист.", k1, "serif", 54, C.WHITE, SAFE_X, H * 0.72, 0.0, k2 <= 0, t))
        if k2 > 0:
            lays.append(fx.typed("Партия мистику не признаёт».", k2, "serif", 54, C.WHITE, SAFE_X, H * 0.72 + 80, 0.0, True, t))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    fn, tt, d = shots(t, [(0.0, a_date), (c_brezh, b_brezh)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 25 · Сталин · Сталинград · Хрущёв · Карибский кризис · кнопка ═════════════════════════
@scene("25")
def s25(t, dur):
    c_st = cue("25", "товарищ Сталин")
    c_stgr = cue("25", "о Сталинграде")
    c_hr = cue("25", "Никита Сергеевич")
    c_kar = cue("25", "о Карибском")
    c_kn = cue("25", "И не нажал")

    def a_st(tt, d):
        img = foto_bg("hronika/stalin_portrait.jpg", tt, d, ("Иосиф Сталин", "", "Wikimedia Commons · общественное достояние"), dark=0.45, cy=0.25, bw=True)
        lays = [pod(POD_SSSR, 1.0), label("МЕССИНГ НАПОМИНАЕТ", C.seg(tt, 0.0, 0.4), 150, 36, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3),
                word("СТАЛИН ТОЖЕ БЫЛ МАТЕРИАЛИСТОМ", C.seg(tt, 0.3, 0.8), H * 0.5, 64, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=20),
                word("СТАЛИНГРАД", C.seg(tt, c_stgr - c_st, c_stgr - c_st + 0.5), H * 0.5 + 110, 96, "head", C.RED, 0.12, x=SAFE_X, anchor="ls", rise=24)]
        return C.over(img, *lays).convert("RGB")

    def b_hr(tt, d):
        img = foto_bg("foto/khrushchev_1961.jpg", tt, d, CAP_KHR, dark=0.45, cx=0.3, cy=0.35, bw=True)
        lays = [pod(POD_SSSR, 1.0), word("ХРУЩЁВ ПРИСЛУШАЛСЯ", C.seg(tt, 0.2, 0.7), H * 0.5, 64, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=20),
                word("КАРИБСКИЙ КРИЗИС", C.seg(tt, c_kar - c_hr, c_kar - c_hr + 0.5), H * 0.5 + 110, 96, "head", C.RED, 0.12, x=SAFE_X, anchor="ls", rise=24),
                label("И НЕ НАЖАЛ КНОПКУ", C.seg(tt, c_kn - c_hr, c_kn - c_hr + 0.5), H * 0.5 + 180, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_st), (c_hr, b_hr)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 26 · три конверта на зелёном сукне · три срока ═════════════════════════
def sukno(t, d):
    """зелёное сукно стола — плоская фактура"""
    img = C.paper(W, H, seed=61, tone=(34, 60, 44), dark=0.0)
    img = C.kb(img, t / max(d, 0.1), 0.03, 0.5, 0.5)
    return C.vignette(img, 0.6)


@scene("26")
def s26(t, dur):
    c_tri = cue("26", "три конверта")
    c_1 = cue("26", "Первый")
    c_2 = cue("26", "Второй")
    c_3 = cue("26", "Третий")
    c_26 = cue("26", "И вскрыть двадцать шестого")
    c_ni = cue("26", "Ни днём раньше")
    img = sukno(t, dur)
    lays = [pod(POD_SSSR, C.seg(t, 0.2, 0.6))]
    tex = konvert(520, 320, 0.0, False, "", seal=True)
    subs = [("ЧЕРЕЗ 10 ЛЕТ", "ПОСЛЕ МОЕЙ СМЕРТИ", c_1), ("2001", "", c_2), ("2025", "26 ЯНВАРЯ", c_3)]
    for i, (a, b, c) in enumerate(subs):
        k = C.seg(t, c_tri + i * 0.25, c_tri + i * 0.25 + 0.6)
        cx = W * (0.22 + 0.28 * i)
        lays.append(konvert_layer(tex, cx, H * 0.46, k, scale=0.9, rise=60))
        kl = C.seg(t, c, c + 0.5)
        if kl > 0:
            lays.append(word(a, kl, H * 0.46 + 270, 56 if len(a) > 5 else 84, "head", C.WHITE, 0.08, x=cx, rise=18))
            if b:
                lays.append(label(b, C.seg(t, c + 0.3, c + 0.8), H * 0.46 + 320, 26, C.GREY_L, x=cx, track=0.3))
        if i == 2:
            k26 = C.seg(t, c_26, c_26 + 0.5)
            lays.append(label("ВСКРЫТЬ 26 ЯНВАРЯ", k26, H * 0.46 + 320, 26, C.RED, x=cx, track=0.3))
    kn = C.seg(t, c_ni, c_ni + 0.5)
    lays.append(label("НИ ДНЁМ РАНЬШЕ, НИ ДНЁМ ПОЗЖЕ", kn, H - 110, 32, C.WHITE, track=0.3))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 27 · почему этот день · ровно через год и один месяц ═════════════════════════
@scene("27")
def s27(t, dur):
    c_otv = cue("27", "Ответ")
    c_god = cue("27", "ровно через год")
    img = bg(52, (10, 10, 12), t, dur)
    lays = [pod(POD_SSSR, 1.0), label("БРЕЖНЕВ СПРАШИВАЕТ: ПОЧЕМУ ИМЕННО ЭТОТ ДЕНЬ?", C.seg(t, 0.1, 0.6), H * 0.28, 34, C.GREY_L, track=0.3)]
    k = C.seg(t, c_otv, c_otv + 0.5)
    lays.append(word("26.01.2025", k, H * 0.52 + 50, 140, "head", C.WHITE, 0.06, x=W * 0.28, rise=20))
    kl = C.seg(t, c_god, c_god + 1.2)
    lays.append(red_line(kl, W * 0.43, W * 0.57, H * 0.52 + 6, 6))
    kk = C.seg(t, c_god + 0.8, c_god + 1.3)
    lays.append(word("26.02.2026", kk, H * 0.52 + 50, 140, "head", C.RED, 0.06, x=W * 0.72, rise=20))
    lays.append(label("РОВНО ЧЕРЕЗ ГОД И ОДИН МЕСЯЦ", C.seg(t, c_god + 0.3, c_god + 0.8), H * 0.52 - 110, 30, C.WHITE, track=0.4))
    lays.append(label("РЕШИТСЯ СУДЬБА РОССИИ", C.seg(t, c_god + 1.4, c_god + 1.9), H * 0.52 + 150, 40, C.WHITE, track=0.4))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 28 · лента силуэтов · последний без лица ═════════════════════════
LENTA = [("Андропов", False, False), ("человек из Ставрополья", True, False), ("тот, кто любит выпить", False, False), ("подполковник с Невы", False, True)]


@scene("28")
def s28(t, dur):
    c_pred = cue("28", "Предупредите Юрия")
    c_stav = cue("28", "человек из Ставрополья")
    c_mog = cue("28", "могильщиком партии")
    c_pit = cue("28", "кто любит выпить")
    c_pod = cue("28", "подполковнику")
    img = bg(53, (10, 10, 12), t, dur)
    lays = [pod(POD_SSSR, 1.0)] + head("УЖЕ У ДВЕРИ МЕССИНГ ОБОРАЧИВАЕТСЯ", C.seg(t, 0.1, 0.5))
    cs = [c_pred, c_stav, c_pit, c_pod]
    for i, ((name, mark, faceless), c) in enumerate(zip(LENTA, cs)):
        k = C.seg(t, c, c + 0.5)
        lays.append(siluet(k, W * (0.2 + 0.2 * i), H * 0.55, h=260, lit=0.85, mark=mark, faceless=faceless, name=name.upper(), name_k=C.seg(t, c + 0.3, c + 0.8)))
        if i < 3:
            lays.append(red_line(C.seg(t, cs[i + 1] - 0.3, cs[i + 1]), W * (0.2 + 0.2 * i) + 70, W * (0.4 + 0.2 * i) - 70, H * 0.55, 3))
    km = C.seg(t, c_mog, c_mog + 0.5)
    lays.append(label("МОГИЛЬЩИК ПАРТИИ", km, H * 0.55 - 190, 26, C.RED, x=W * 0.4, track=0.3))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 29 · сейф · из рук в руки · полвека под замком ═════════════════════════
@scene("29")
def s29(t, dur):
    c_ruk = cue("29", "из рук в руки")
    c_gen = cue("29", "От генсека")
    c_polv = cue("29", "Полвека")

    def a_seyf(tt, d):
        img = bg(54, (10, 10, 12), tt, d)
        lay = C.layer()
        dr = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, 0.0, 0.8)
        kk = C.out_cubic(k)
        a = int(255 * k)
        x0, y0, sw, sh = W / 2 - 240, H * 0.52 - 240 + (1 - kk) * 40, 480, 480
        dr.rounded_rectangle([x0 * s, y0 * s, (x0 + sw) * s, (y0 + sh) * s], radius=12 * s, fill=(62, 64, 72, a), outline=(140, 142, 150, a), width=5 * s)
        dr.rectangle([(x0 + 40) * s, (y0 + 40) * s, (x0 + sw - 40) * s, (y0 + sh - 40) * s], outline=(110, 112, 120, a), width=3 * s)
        # штурвал замка — поворачивается
        cx, cy = x0 + sw / 2, y0 + sh / 2
        ang = C.seg(tt, 0.8, 1.8) * 240
        dr.ellipse([(cx - 70) * s, (cy - 70) * s, (cx + 70) * s, (cy + 70) * s], outline=(200, 200, 206, a), width=6 * s)
        for i in range(3):
            an = math.radians(ang + i * 120)
            dr.line([(cx * s, cy * s), ((cx + 70 * math.cos(an)) * s, (cy + 70 * math.sin(an)) * s)], fill=(200, 200, 206, a), width=6 * s)
        lays = [C.done(lay), pod(POD_RASSK, 1.0), label("ЛИЧНЫЙ СЕЙФ", C.seg(tt, 0.6, 1.1), H * 0.52 + 300, 36, C.GREY_L, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_chain(tt, d):
        img = bg(55, (10, 10, 12), tt, d)
        years = ["1974", "1982", "1984", "1985", "1991", "1999", "2025"]
        lays = [pod(POD_RASSK, 1.0)] + head("ОТ ГЕНСЕКА К ГЕНСЕКУ · ОТ ПРЕЗИДЕНТА К ПРЕЗИДЕНТУ", C.seg(tt, 0.0, 0.4))
        n = len(years)
        for i, y in enumerate(years):
            k = C.seg(tt, 0.3 + i * 0.35, 0.6 + i * 0.35)
            cx = SAFE_X + 60 + i * (W - 2 * SAFE_X - 120) / (n - 1)
            lays.append(siluet(k, cx, H * 0.5, h=150, lit=0.6 if i < n - 1 else 0.3, faceless=False))
            lays.append(label(y, k, H * 0.5 + 130, 26, C.GREY_L, x=cx, track=0.2))
            if i < n - 1:
                lays.append(red_line(C.seg(tt, 0.5 + i * 0.35, 0.8 + i * 0.35), cx + 60, cx + (W - 2 * SAFE_X - 120) / (n - 1) - 60, H * 0.5, 3))
        kp = C.seg(tt, c_polv - c_gen, c_polv - c_gen + 0.6)
        lays.append(word("ПОЛВЕКА ПОД ЗАМКОМ", kp, H * 0.86, 76, "head", C.WHITE, 0.12, rise=20))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_seyf), (c_gen, b_chain)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 30 · последний силуэт без имени · имя дописали позже ═════════════════════════
@scene("30")
def s30(t, dur):
    c_imya = cue("30", "Имя дописали")
    img = bg(56, (8, 8, 10), t, dur)
    lays = [pod(POD_RASSK, 1.0), siluet(C.seg(t, 0.0, 0.5), W / 2, H * 0.48, h=360, faceless=True),
            label("ОСТАЛСЯ БЕЗ ИМЕНИ", C.seg(t, 0.4, 0.9), H * 0.48 + 260, 36, C.GREY_L, track=0.4)]
    k = C.seg(t, c_imya, c_imya + 1.2)
    if k > 0:
        lays.append(fx.typed("Имя дописали позже.", k, "serif", 60, C.WHITE, W / 2 - 290, H * 0.48 + 350, 0.0, True, t))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 31 · А4 · приметы списком ═════════════════════════
PRIMETY = [("ПРИДЁТ ИЗ ГОРОДА НА НЕВЕ", "Придёт из города"), ("СЛУЖИЛ В ОРГАНАХ", "Служил в органах"), ("ИСЧЕЗНЕТ — И ПОЯВИТСЯ", "Исчезнет из виду"),
           ("НЕВЫСОКИЙ РОСТ · ВНУТРЕННЯЯ СИЛА", "Невысокий рост"), ("ХОЛОДНЫЕ ГОЛУБЫЕ ГЛАЗА", "Холодные голубые"), ("В ЮНОСТИ — БОРЬБА", "В юности"),
           ("НЕ КУРИТ, ПОЧТИ НЕ ПЬЁТ", "Не курит"), ("ГОВОРИТ ТИХО — СЛЫШАТ ГРОМЧЕ КРИКА", "Говорит тихо")]


@scene("31")
def s31(t, dur):
    img = bg(57, (10, 10, 12), t, dur)
    lays = [pod(POD_SSSR, C.seg(t, 0.2, 0.6))] + head("ВОТ КАК, ПО РАССКАЗУ, ОПИСАН ЭТОТ ЧЕЛОВЕК", C.seg(t, 0.1, 0.5))
    lay = C.layer()
    dr = ImageDraw.Draw(lay)
    s = SS
    for i, (txt, key) in enumerate(PRIMETY):
        c = cue("31", key)
        k = C.seg(t, c, c + 0.4)
        if k <= 0:
            continue
        kk = C.out_cubic(k)
        a = int(255 * k)
        y = H * 0.27 + i * 82
        # галочка
        kg = C.seg(t, c + 0.3, c + 0.7)
        bx = SAFE_X + 30
        dr.rectangle([bx * s, (y - 30) * s, (bx + 36) * s, (y + 6) * s], outline=(150, 150, 156, a), width=2 * s)
        if kg > 0:
            pts = [(bx + 6, y - 12), (bx + 15, y - 2), (bx + 32, y - 26)]
            nseg = int(2 * C.out_cubic(kg)) + 1
            dr.line([(p[0] * s, p[1] * s) for p in pts[:nseg + 1]], fill=C.RED + (255,), width=4 * s)
        px = fit_px(txt, "head_r", 44, W - 2 * SAFE_X - 120, 0.04)
        C.tracked(dr, (bx + 70 + (1 - kk) * 40) * s, y * s, txt, C.font("head_r", px * s), C.WHITE + (a,), 0.04, "ls")
    lays.append(C.done(lay))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 32 · последняя примета · фамилия, связанная с дорогой ═════════════════════════
@scene("32")
def s32(t, dur):
    c_fam = cue("32", "Фамилия")
    img = bg(58, (8, 8, 10), t, dur)
    lays = [pod(POD_SSSR, 1.0), label("И ПОСЛЕДНЯЯ ПРИМЕТА", C.seg(t, 0.1, 0.5), H * 0.34, 40, C.GREY_L, track=0.4),
            word("ПУТЬ", C.seg(t, c_fam, c_fam + 0.5), H * 0.5 + 80, 200, "head", C.WHITE, 0.14, rise=30),
            red_line(C.seg(t, c_fam + 0.4, c_fam + 2.0), SAFE_X, W + 300, H * 0.5 + 130, 5)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 33 · август 1999 · подполковник запаса · 31 декабря 1999 (общий план) ═════════════════════════
@scene("33")
def s33(t, dur):
    c_prem = cue("33", "Премьером")
    c_pod = cue("33", "Подполковник запаса")
    c_len = cue("33", "Ленинград")
    c_kgb = cue("33", "Комитет")
    c_dz = cue("33", "Дзюдо")

    def a_99(tt, d):
        img = foto_kb("hronika/yeltsin_1999_12_31_leaving.jpg", tt, d, CAP_99, zoom=0.05, cx=0.5, cy=0.5, k_grade=0.7)
        img = m.bottom_shade(img, 380, 0.55)
        lays = [word("АВГУСТ 1999", C.seg(tt, 0.1, 0.6), H * 0.80, 84, "head", C.WHITE, 0.12, rise=22),
                label("ИМЯ СТРАНЕ ПОЧТИ НИЧЕГО НЕ ГОВОРИТ", C.seg(tt, c_prem + 1.5, c_prem + 2.0), H * 0.80 + 60, 30, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def b_facts(tt, d):
        img = foto_bg("hronika/yeltsin_putin_1999_12_31_office.jpg", tt, d, CAP_99, dark=0.35, cx=0.5, cy=0.5, zoom=0.05)
        lays = []
        for i, (txt, c) in enumerate((("ПОДПОЛКОВНИК ЗАПАСА", c_pod), ("ЛЕНИНГРАД", c_len), ("КОМИТЕТ ГОСБЕЗОПАСНОСТИ", c_kgb), ("ДЗЮДО", c_dz))):
            k = C.seg(tt, c - c_pod, c - c_pod + 0.4)
            if k > 0:
                lays.append(word(txt, k, H * 0.30 + i * 120, 72, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=20))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_99), (c_pod, b_facts)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 34 · папка с записями · читал до утра · «теперь понятно, почему именно я» ═════════════════════════
@scene("34")
def s34(t, dur):
    c_chit = cue("34", "Он читал до утра")
    c_fr = cue("34", "теперь понятно")
    img = bg(59, (10, 10, 12), t, dur)
    k = C.seg(t, 0.1, 0.8)
    lays = [pod(POD_RASSK, C.seg(t, 0.2, 0.6)), papki_layer([k, 0, 0], cy=H * 0.5, xs=(W * 0.3, 0, 0), scale=1.0, labels=["ЗАПИСИ", "", ""]),
            label("ВМЕСТЕ С ВЛАСТЬЮ — ПАПКА С ЗАПИСЯМИ МЕССИНГА", C.seg(t, 0.4, 0.9), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, 0.4, 0.9), SAFE_X, SAFE_X + 70, 164, 3),
            label("ЧИТАЛ ДО УТРА", C.seg(t, c_chit, c_chit + 0.5), H * 0.5, 40, C.WHITE, x=W * 0.56, anchor="ls", track=0.3)]
    kf = C.seg(t, c_fr, c_fr + 1.6)
    if kf > 0:
        lays.append(fx.typed("«Теперь понятно,", kf, "serif", 56, C.WHITE, W * 0.56, H * 0.5 + 100, 0.0, kf < 1, t))
        kf2 = C.seg(t, c_fr + 1.3, c_fr + 2.3)
        if kf2 > 0:
            lays.append(fx.typed("почему именно я».", kf2, "serif", 56, C.WHITE, W * 0.56, H * 0.5 + 180, 0.0, True, t))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 35 · шахматная доска · царь ↔ ферзь · рокировка ═════════════════════════
def chess(k_board, swap_k, cx=W / 2, cy=H * 0.52, cell=76):
    """доска 8×8 плоской графикой и две фигуры (король и ферзь) — знаки шрифта, меняются местами"""
    lay = C.layer()
    dr = ImageDraw.Draw(lay)
    s = SS
    a = int(255 * C.clamp(k_board))
    x0, y0 = cx - 4 * cell, cy - 4 * cell
    for i in range(8):
        for j in range(8):
            dark = (i + j) % 2 == 1
            col = (54, 52, 50, a) if dark else (190, 184, 170, a)
            dr.rectangle([(x0 + i * cell) * s, (y0 + j * cell) * s, (x0 + (i + 1) * cell) * s, (y0 + (j + 1) * cell) * s], fill=col)
    dr.rectangle([x0 * s, y0 * s, (x0 + 8 * cell) * s, (y0 + 8 * cell) * s], outline=(120, 118, 112, a), width=3 * s)
    try:
        f = C.ImageFont.truetype(C.os.path.join(C.FONTS, "DejaVuSans-Bold.ttf"), int(cell * 0.9) * s)
    except Exception:
        f = C.font("head", int(cell * 0.8) * s)
    kk = C.smoother(swap_k)
    # король e1 (i=4,j=7) и ферзь d1 (i=3,j=7); обмен по дуге
    ka = (x0 + 4.5 * cell, y0 + 7.5 * cell)
    kb = (x0 + 3.5 * cell, y0 + 7.5 * cell)
    lift = math.sin(kk * math.pi) * cell * 1.6
    pk = (ka[0] + (kb[0] - ka[0]) * kk, ka[1] - lift)
    pq = (kb[0] + (ka[0] - kb[0]) * kk, kb[1] + lift * 0.5)
    for (px_, py_), ch in ((pk, "♔"), (pq, "♕")):
        dr.text(((px_ + 3) * s, (py_ + 4) * s), ch, font=f, fill=(0, 0, 0, int(a * 0.5)), anchor="mm")
        dr.text((px_ * s, py_ * s), ch, font=f, fill=C.RED + (a,), anchor="mm")
    return C.done(lay)


@scene("35")
def s35(t, dur):
    c_vrem = cue("35", "временной фигурой")
    c_car = cue("35", "Царь станет")
    c_snova = cue("35", "потом они снова")
    c_08 = cue("35", "Две тысячи восьмой")
    c_rok = cue("35", "рокировка")
    img = bg(60, (10, 10, 12), t, dur)
    swap = C.seg(t, c_car, c_car + 1.6) - C.seg(t, c_snova, c_snova + 1.6)
    lays = [pod(POD_RASSK, C.seg(t, 0.2, 0.6)), chess(C.seg(t, 0.1, 0.7), abs(swap), cx=W * 0.36),
            label("СНАЧАЛА — ВРЕМЕННАЯ ФИГУРА", C.seg(t, c_vrem - 0.5, c_vrem), H * 0.30, 32, C.GREY_L, x=W * 0.66, anchor="ls", track=0.3),
            word("ЦАРЬ ↔ ФЕРЗЬ", C.seg(t, c_car, c_car + 0.5), H * 0.46, 64, "head", C.WHITE, 0.1, x=W * 0.66, anchor="ls", rise=20),
            word("2008", C.seg(t, c_08, c_08 + 0.4), H * 0.62, 90, "head", C.RED, 0.06, x=W * 0.66, anchor="ls", rise=20),
            word("2012", C.seg(t, c_08 + 0.9, c_08 + 1.3), H * 0.74, 90, "head", C.RED, 0.06, x=W * 0.66, anchor="ls", rise=20),
            word("РОКИРОВКА", C.seg(t, c_rok, c_rok + 0.5), H * 0.88, 70, "head", C.WHITE, 0.14, x=W * 0.66, anchor="ls", rise=18)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 36 · зима в южной стране · Сочи · Крым ═════════════════════════
@scene("36")
def s36(t, dur):
    c_14 = cue("36", "Две тысячи четырнадцатый")
    c_sochi = cue("36", "Зимняя Олимпиада")
    c_krym = cue("36", "Крым")

    def a_sochi(tt, d):
        img = foto_kb("foto/sochi_2014.jpg", tt, d, CAP_SOCHI, zoom=0.06, cy=0.5, k_grade=0.6)
        img = m.bottom_shade(img, 380, 0.5)
        lays = [pod(POD_RASSK, 1.0), label("«В ГОД, КОГДА ЗИМА ПОБЕДИТ В ЮЖНОЙ СТРАНЕ»", C.seg(tt, 0.2, 0.7), H * 0.78, 34, C.WHITE, track=0.3),
                word("2014 · СОЧИ", C.seg(tt, c_14 - 0.2, c_14 + 0.3), H * 0.78 + 90, 84, "head", C.WHITE, 0.12, rise=22)]
        return C.over(img, *lays).convert("RGB")

    def b_krym(tt, d):
        base = map_light(K.base(UA, hot="Ukraine"))
        kz = C.seg(tt, 0.1, 1.0)
        lays = [K.zone_layer(K.CRIMEA, kz, okno=UA, color=C.RED, fill_a=110), K.city_layer(["Симферополь"], C.seg(tt, 0.5, 0.9), okno=UA, px=30),
                K.date_tag("2014", C.seg(tt, 0.05, 0.5), sub="карта условная"), pod(POD_RASSK, 1.0),
                word("КРЫМ", C.seg(tt, 0.2, 0.6), H - 130, 110, "head", C.RED, 0.14, x=SAFE_X, anchor="ls", rise=24)]
        img = C.over(base, *lays).convert("RGB")
        cx, cy = UA.xy(34.0, 45.3)
        return C.kb(img, tt / d, 0.1, cx / W, cy / H)

    fn, tt, d = shots(t, [(0.0, a_sochi), (c_krym - 0.3, b_krym)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 37 · последние четыре года · брат на брата · 2022 ═════════════════════════
@scene("37")
def s37(t, dur):
    c_brat = cue("37", "Брат пойдёт")
    c_soyuz = cue("37", "Старые союзники")
    c_22 = cue("37", "Две тысячи двадцать второй")
    base = map_light(K.base(UA, hot="Ukraine"))
    kl = C.seg(t, c_brat, c_brat + 2.0)
    lays = [K.line_layer(K.LINE_NOW, kl, okno=UA, width=5, glow=True, head=False), K.date_tag("2022", C.seg(t, c_22, c_22 + 0.5), sub="карта условная · линия приблизительная"),
            pod(POD_RASSK, 1.0), label("ПОСЛЕДНИЕ ЧЕТЫРЕ ГОДА — САМЫЕ ТРУДНЫЕ", C.seg(t, 0.2, 0.7), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.2, 0.7), SAFE_X, SAFE_X + 70, 164, 3),
            word("БРАТ НА БРАТА", C.seg(t, c_brat, c_brat + 0.5), H - 130, 84, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=22),
            label("СТАРЫЕ СОЮЗНИКИ СТАНУТ ВРАГАМИ", C.seg(t, c_soyuz, c_soyuz + 0.5), H - 70, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
    img = C.over(base, *lays).convert("RGB")
    return fin(C.kb(img, t / dur, 0.06, 0.6, 0.5), t, dur)


# ═════════════════════════ 38 · четверть века · двое · с юга и с запада ═════════════════════════
@scene("38")
def s38(t, dur):
    c_pred = cue("38", "И предупреждение")
    c_dvoe = cue("38", "появятся двое")
    c_yug = cue("38", "Один с юга")
    c_zap = cue("38", "другой с запада")
    c_mask = cue("38", "Первый в маске")
    c_mir = cue("38", "Второй говорит о мире")
    c_cel = cue("38", "Цель у обоих")

    def a_25(tt, d):
        img = bg(62, (10, 10, 12), tt, d)
        lays = [pod(POD_RASSK, 1.0), C.big_number("25 ЛЕТ", "У ВЛАСТИ", None, C.seg(tt, 0.1, 1.2), px=320, count_from=0)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.06, 0.3)

    def b_two(tt, d):
        base = map_light(K.base(RUS, hot="Russia"), 1.5)
        mx, my = RUS.xy(*K.CITIES["Москва"])
        lays = [pod(POD_RASSK, 1.0), K.city_layer(["Москва"], C.seg(tt, 0.0, 0.4), okno=RUS, px=34)]
        ky = C.seg(tt, c_yug - c_dvoe, c_yug - c_dvoe + 1.2)
        kz = C.seg(tt, c_zap - c_dvoe, c_zap - c_dvoe + 1.2)
        lays.append(K.line_layer([(42.0, 41.5), K.CITIES["Москва"]], ky, okno=RUS, width=4, dash=(14, 10), head=True))
        lays.append(K.line_layer([(21.0, 54.0), K.CITIES["Москва"]], kz, okno=RUS, width=4, dash=(14, 10), head=True))
        sx, sy = RUS.xy(42.0, 41.5)
        wx, wy = RUS.xy(21.0, 54.0)
        lays.append(siluet(C.seg(tt, c_yug - c_dvoe, c_yug - c_dvoe + 0.5), sx, sy - 40, h=140, lit=0.9, name="С ЮГА · В МАСКЕ ПАТРИОТА", name_k=C.seg(tt, c_mask - c_dvoe, c_mask - c_dvoe + 0.5)))
        lays.append(siluet(C.seg(tt, c_zap - c_dvoe, c_zap - c_dvoe + 0.5), wx, wy - 40, h=140, lit=0.9, name="С ЗАПАДА · ГОВОРИТ О МИРЕ", name_k=C.seg(tt, c_mir - c_dvoe, c_mir - c_dvoe + 0.5)))
        lays.append(K.date_tag("ПОСЛЕДНИЙ ГОД", C.seg(tt, 0.05, 0.5), sub="карта условная", px=48))
        lays.append(word("ПОДТОЛКНУТЬ К НЕВЕРНОМУ ВЫБОРУ", C.seg(tt, c_cel - c_dvoe + 0.6, c_cel - c_dvoe + 1.1), H - 120, 56, "head", C.WHITE, 0.12, rise=18))
        img = C.over(base, *lays).convert("RGB")
        return C.kb(img, tt / d, 0.05, 0.45, 0.45)

    fn, tt, d = shots(t, [(0.0, a_25), (c_dvoe, b_two)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 39 · четверть века · один-единственный день ═════════════════════════
@scene("39")
def s39(t, dur):
    c_odn = cue("39", "одним-единственным")
    img = bg(63, (8, 8, 10), t, dur)
    k = C.seg(t, 0.1, 0.6)
    lays = [pod(POD_RASSK, 1.0), word("ЧЕТВЕРТЬ ВЕКА", k * (1 - 0.5 * C.seg(t, c_odn, c_odn + 0.5)), H * 0.42, 110, "head", C.WHITE, 0.12, rise=24)]
    ko = C.seg(t, c_odn, c_odn + 0.6)
    lays.append(word("26.02.2026", ko, H * 0.62 + 50, 150, "head", C.RED, 0.06, rise=24))
    lays.append(label("ОДИН-ЕДИНСТВЕННЫЙ ДЕНЬ", C.seg(t, c_odn + 0.4, c_odn + 0.9), H * 0.62 + 130, 34, C.GREY_L, track=0.4))
    img = C.over(img, *lays).convert("RGB")
    return fin(flash(img, t - c_odn, 0.08, 0.4) if t >= c_odn else img, t, dur, fo=0.5)

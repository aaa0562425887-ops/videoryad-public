#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Фильм «Будущее Путина и России 2027. Что сказал «спящий пророк» Эдгар Кейси» — хук и блок А1, сцены 01–18
(первый отрезок на утверждение).

Правила: план ≤5 с (отрисовка и страница — исключение), поля 96/54, без субтитров, подписи честные
(чтение · дата · «текст по базе A.R.E. · набор наш»), ничего сверх текста фильма. Одна конструкция — один раз:
кривая звука (01), страница с датой (02), окно оригинала с подчёркиванием (03/12 — разные строки одного чтения),
счётчик (05), цифры 2027 (06), стена с пустыми местами (07), титр (08), карточка ложится (09), грехи списком (11),
три слова на чёрном (13), слово крупно (15), монета (17), перемотка лет (18).
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import k
import vfx as V
from core import W, H, SS
from m import SCENES, scene, cue, pod, head, film_t
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px


def fin(img, t, dur, vig=0.3, fo=0.0, fi=0.0):
    return C.finish(C.grain(img.convert("RGB"), t, 0.035), t, dur, fi=fi, fo=fo, grain_k=0.0, vig=vig)


def bg(seed=9, tone=(12, 12, 14), t=0.0, d=1.0, zoom=0.03):
    return C.kb(dark_bg(seed, tone), t / max(d, 0.1), zoom, 0.5, 0.5)


def xfade(a, b, k):
    if k <= 0:
        return a
    if k >= 1:
        return b
    return Image.blend(a.convert("RGB"), b.convert("RGB"), C.smoother(k))


def lerp_cy(t, keys):
    """keys — [(секунда, строка)] → дробная строка (плавный переезд камеры по листу за 0,9 с)"""
    cy = keys[0][1]
    for i in range(1, len(keys)):
        t0, c1 = keys[i]
        cy = C.lerp(cy, c1, C.smoother(C.seg(t, t0, t0 + 0.9)))
    return cy


# ═════════════════════════ 01 · ХУК · чёрный экран · голос Кейси · кривая звука ═════════════════════════
@scene("01")
def s01(t, dur):
    c_trans = cue("01", "говорит в трансе")
    c_zap = cue("01", "Запись настоящая")
    c_34 = cue("01", "Тридцать четвёртый")
    img = black()
    lays = []
    kc = C.seg(t, 1.0, 1.5)
    if kc > 0:
        cur = k.krivaya(t - 1.0, k.HOOK_AT, 6.0, y=H * 0.46, h=150, window=7.0)
        lays.append(C.alpha(cur, kc))
    lays.append(C.caption("Эдгар Кейси", "запись 1934 года", "A.R.E.", k=C.seg(t, 1.8, 2.5)))
    lays.append(label("ГОВОРИТ В ТРАНСЕ", C.seg(t, c_trans, c_trans + 0.5), H * 0.70, 34, C.GREY_L, track=0.5))
    lays.append(word("1934", C.seg(t, c_34, c_34 + 0.6), H * 0.70 + 120, 120, "head", C.WHITE, 0.08, rise=20))
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 02 · страница стенограммы · дата крупно ═════════════════════════
@scene("02")
def s02(t, dur):
    c_date = cue("02", "Двадцать второе июня")
    c_vb = cue("02", "Вирджиния-Бич")
    c_kush = cue("02", "Тот же человек")
    c_zhena = cue("02", "Жена задаёт")
    c_steno = cue("02", "Стенографистка")
    cy = lerp_cy(t, [(0, 3.2), (c_zhena - 0.3, 7.0)])
    sc = C.lerp(1.52, 1.60, t / max(dur, 1))
    marks = [(4, "22nd day of June, 1944", C.seg(t, c_date, c_date + 0.7)),
             (3, "Virginia Beach, Va.", C.seg(t, c_vb, c_vb + 0.6)),
             (8, "Gertrude Cayce, Conductor", C.seg(t, c_zhena, c_zhena + 0.6)),
             (8, "Gladys Davis", C.seg(t, c_steno, c_steno + 0.5)),
             (9, "Mildred Tansey, Stenos.", C.seg(t, c_steno + 0.2, c_steno + 0.7))]
    img = k.page_view(k.PAGE1, cy, sc, marks, drift=(0.0, 6.0 * math.sin(t * 0.3)), key="p1")
    kd = C.seg(t, c_date + 0.4, c_date + 1.0)
    lays = []
    if kd > 0:
        band = C.layer()
        ImageDraw.Draw(band).rectangle([0, int(H * 0.76) * SS, W * SS, H * SS], fill=(8, 8, 10, int(205 * C.smoother(kd))))
        lays.append(C.done(band))
        lays.append(word("22 ИЮНЯ 1944", kd, H * 0.90, 112, "head", C.WHITE, 0.08, rise=26))
    lays.append(C.caption(*k.CAP_R29, k=C.seg(t, 0.4, 1.0) * (1 - kd)))
    return fin(C.over(img, *lays), t, dur, vig=0.2, fi=0.5)


# ═════════════════════════ 03 · ОЛЬГА · окно оригинала · строка подчёркнута ═════════════════════════
@scene("03")
def s03(t, dur):
    marks = [(8, "Russia comes again the hope of the world.", C.seg(t, 0.15, 1.1))]
    img = k.page_view(k.PAGE_R, 8.0, 1.72, marks, key="pr")
    lays = [C.caption("чтение 3976-29", "22 июня 1944", "текст по базе A.R.E.", k=C.seg(t, 0.2, 0.8))]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 04 · «В Кремле сидит Сталин» · не коммунизм · не большевизм · свобода ═════════════════════════
@scene("04")
def s04(t, dur):
    c_kom = cue("04", "не коммунизм")
    c_bol = cue("04", "Не большевизм")
    c_svo = cue("04", "Свобода")
    c_srok = cue("04", "Срока он не называет")
    cy = lerp_cy(t, [(0, 7.0), (c_kom - 0.4, 5.0)])
    marks = [(4, "Communistic", C.seg(t, c_kom, c_kom + 0.5)),
             (5, "Bolshevistic", C.seg(t, c_bol, c_bol + 0.5)),
             (5, "freedom, freedom!", C.seg(t, c_svo, c_svo + 0.6))]
    img = k.page_view(k.PAGE_R, cy, 1.62, marks, drift=(0.0, 5.0 * math.sin(t * 0.25)), key="pr")
    lays = [C.caption(*k.CAP_R29, k=C.seg(t, 0.3, 0.9)),
            label("СРОКА НЕ НАЗЫВАЕТ", C.seg(t, c_srok, c_srok + 0.5), H * 0.12, 34, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 05 · Эдгар Кейси · счётчик чтений ═════════════════════════
@scene("05")
def s05(t, dur):
    c_name = cue("05", "Эдгар Кейси")
    c_pror = cue("05", "«Спящий пророк»")
    c_14 = cue("05", "четырнадцать тысяч")
    c_30 = cue("05", "меньше трёх десятков")
    img = black()
    k_name = C.seg(t, c_name, c_name + 0.6) * (1 - C.seg(t, c_14 - 0.2, c_14 + 0.4))
    lays = [word("ЭДГАР КЕЙСИ", k_name, H * 0.50, 120, "head", C.WHITE, 0.1, rise=24),
            label("«СПЯЩИЙ ПРОРОК»", C.seg(t, c_pror, c_pror + 0.5) * (1 - C.seg(t, c_14 - 0.2, c_14 + 0.4)), H * 0.50 + 80, 36, C.GREY_L, track=0.4)]
    k14 = C.seg(t, c_14, c_14 + 1.4)
    if k14 > 0:
        a = 1.0 - 0.6 * C.seg(t, c_30, c_30 + 0.5)
        lays.append(C.alpha(k.schet(14307, k14, label_top="записанных сеансов", cx=W / 2, cy=H * 0.46, px=250), a))
    k30 = C.seg(t, c_30, c_30 + 0.6)
    if k30 > 0:
        lays.append(word("МЕНЬШЕ 30", k30, H * 0.84, 96, "head", C.RED, 0.08, rise=20))
        lays.append(label("О СУДЬБАХ МИРА", C.seg(t, c_30 + 0.3, c_30 + 0.8), H * 0.84 + 56, 30, C.GREY_L, track=0.5))
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 06 · красные цифры 2027 ═════════════════════════
@scene("06")
def s06(t, dur):
    c_27 = cue("06", "две тысячи двадцать седьмому")
    img = black()
    kk = C.seg(t, c_27 - 0.1, c_27 + 0.9)
    lays = [V.cifry(kk, t, px=440, text="2027", glow=1.0 if kk >= 1 else 0.6 * kk)] if kk > 0 else []
    return C.finish(C.over(img, *lays), t, dur, fi=0.0, fo=0.0, grain_k=0.04, vig=0.0)


# ═════════════════════════ 07 · стена · пустые места под карточки ═════════════════════════
@scene("07")
def s07(t, dur):
    c_sob = cue("07", "Соберём всё")
    c_pot = cue("07", "Потом откроем")
    c_srok = cue("07", "Один срок")
    kw = C.seg(t, 0.0, 1.2)
    img = xfade(black(), k.wall(), kw)
    lays = [V.cifry(1.0, t, px=440, text="2027", a=0.9 * (1 - C.seg(t, 0.0, 1.0)) + 0.06, glow=0.5)]
    img = C.over(img, *lays).convert("RGB")
    # карточки-призраки настоящего материала проявляются по одной, портрет — в центре; на «проверим» — красная нить
    ks = {n: C.seg(t, c_sob + 0.2 + (n - 1) * 0.45, c_sob + 1.1 + (n - 1) * 0.45) for n in range(1, 6)}
    lays = [k.ghost_layer(ks, blur=2.6, tone=0.82, a=0.9),
            k.portret_center(C.seg(t, c_sob + 2.6, c_sob + 3.4), t, h=520),
            k.thread_layer(C.seg(t, c_pot, c_pot + 2.2)),
            label("ВСЁ, ЧТО ЕМУ ПРИПИСЫВАЮТ", C.seg(t, c_sob + 1.8, c_sob + 2.4), H * 0.10, 34, C.GREY_L, track=0.5),
            label("ПОТОМ — ПРОВЕРИМ КАЖДОЕ СЛОВО", C.seg(t, c_pot, c_pot + 0.5), H * 0.10 + 46, 30, C.GREY_L, track=0.5),
            label("ОДИН СРОК УЖЕ НАСТУПИЛ", C.seg(t, c_srok, c_srok + 0.5), H * 0.92, 34, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.35, fo=0.6)


# ═════════════════════════ 08 · ТИТР · название фильма ═════════════════════════
@scene("08")
def s08(t, dur):
    img = bg(9, (12, 12, 14), t, dur)
    k1 = C.seg(t, 0.2, 0.75)
    px1 = fit_px(k.TITLE_1, "head", 124, W - 2 * SAFE_X, 0.08)
    lays = []
    if k1 > 0:
        sc = 1.5 - 0.5 * C.out_expo(k1)
        lays.append(V.cifry(1.0, t, px=int(300 * sc), a=C.clamp(k1 * 2), glow=0.9, breathe=0.01))
    lays.append(word(k.TITLE_1, C.seg(t, 0.65, 1.2), H * 0.5 - 190, px1, "head", C.WHITE, 0.08, rise=30))
    lays.append(red_line(C.seg(t, 1.1, 1.7), W / 2 - 330, W / 2 + 330, H * 0.5 + 150, 5))
    lays.append(word(k.TITLE_2, C.seg(t, 1.3, 1.9), H * 0.5 + 225, 56, "serif_i", C.GREY, 0.0, rise=16))
    out = C.over(img, *lays).convert("RGB")
    out = flash(out, t - 0.2, 0.1, 0.5) if t >= 0.2 else out
    return C.finish(out, t, dur, fi=0.0, fo=0.8, grain_k=0.04, vig=0.35)


# ═════════════════════════ 09 · А1 · титр блока · карточка №1 ложится на стену ═════════════════════════
@scene("09")
def s09(t, dur):
    c_str = cue("09", "С той самой страницы")
    img = k.wall()
    kc = C.seg(t, c_str - 0.1, c_str + 0.8)
    img = C.over(img, k.ghost_layer({n: 1.0 for n in range(2, 6)}, blur=4.0, tone=0.6, a=0.75)).convert("RGB")
    img = k.card_on_wall(img, 1, kc, k.page_card_img(k.PAGE1, key="p1"), "чтение 3976-29 · 22 июня 1944", C.seg(t, c_str + 0.7, c_str + 1.2))
    lays = head("ИЮНЬ СОРОК ЧЕТВЁРТОГО", C.seg(t, 0.1, 0.7))
    return fin(C.over(img, *lays), t, dur, vig=0.35, fi=0.4)


# ═════════════════════════ 10 · шапка стенограммы · Гертруда · вопрос о народах ═════════════════════════
@scene("10")
def s10(t, dur):
    c_zhena = cue("10", "его жена, Гертруда")
    c_nar = cue("10", "Сказать о народах")
    c_zhd = cue("10", "И что каждого ждёт")
    wall = k.card_on_wall(k.wall(), 1, 1.0, k.page_card_img(k.PAGE1, key="p1"))
    cy = lerp_cy(t, [(0, 3.5), (c_zhena - 0.5, 8.0), (c_nar - 0.5, 17.5)])
    marks = [(8, "Gertrude Cayce, Conductor", C.seg(t, c_zhena, c_zhena + 0.6)),
             (16, "vibrations of nations", C.seg(t, c_nar, c_nar + 0.6)),
             (20, "seven sins and twelve virtues", C.seg(t, c_zhd, c_zhd + 0.6))]
    pg = k.page_view(k.PAGE1, cy, 1.55, marks, drift=(0.0, 5.0 * math.sin(t * 0.27)), key="p1")
    img = xfade(wall, pg, C.seg(t, 0.3, 1.1))
    lays = [C.caption(*k.CAP_R29, k=C.seg(t, 1.0, 1.6))]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 11 · грехи народов · Америка · Англия · Франция · Китай ═════════════════════════
@scene("11")
def s11(t, dur):
    c_am = cue("11", "Америка")
    c_an = cue("11", "Англия")
    c_fr = cue("11", "Франция")
    c_ki = cue("11", "Китай")
    c_ru = cue("11", "И доходит до России")
    cy = lerp_cy(t, [(0, 3.0), (c_an - 0.4, 7.0), (c_fr - 0.4, 11.0), (c_ki - 0.4, 13.0)])
    marks = [(3, "the sin of America", C.seg(t, c_am, c_am + 0.5)),
             (7, "the sin of England", C.seg(t, c_an, c_an + 0.5)),
             (11, "the sin of France", C.seg(t, c_fr, c_fr + 0.5)),
             (13, "The sin of China?", C.seg(t, c_ki, c_ki + 0.5))]
    img = k.page_view(k.PAGE_S, cy, 1.58, marks, drift=(0.0, 4.0 * math.sin(t * 0.3)), key="ps")
    kr = C.seg(t, c_ru, c_ru + 0.8)
    if kr > 0:
        img = C.fade(img, 1 - 0.75 * kr)
    lays = [C.caption(*k.CAP_R29, k=C.seg(t, 0.3, 0.9) * (1 - kr)),
            word("РОССИЯ", C.seg(t, c_ru + 0.3, c_ru + 0.9), H * 0.5 + 40, 150, "head", C.WHITE, 0.1, rise=24)]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 12 · ОЛЬГА · окно оригинала · «In Russia there comes the hope of the world» ═════════════════════════
@scene("12")
def s12(t, dur):
    marks = [(3, "In Russia there comes the hope of the", C.seg(t, 0.9, 1.7)),
             (4, "world", C.seg(t, 1.6, 1.9))]
    img = k.page_view(k.PAGE_R, 3.5, 1.72, marks, key="pr")
    lays = [C.caption("чтение 3976-29", "22 июня 1944", "текст по базе A.R.E.", k=C.seg(t, 0.3, 0.9))]
    return fin(C.over(img, *lays), t, dur, vig=0.25, fi=0.5)


# ═════════════════════════ 13 · НЕ КОММУНИЗМ · НЕ БОЛЬШЕВИЗМ · СВОБОДА ═════════════════════════
@scene("13")
def s13(t, dur):
    c_kom = cue("13", "коммунизмом")
    c_bol = cue("13", "Не большевизм")
    c_svo = cue("13", "Свобода")
    c_bl = cue("13", "ради ближнего")
    img = black()
    lays = [word("НЕ КОММУНИЗМ", C.seg(t, c_kom, c_kom + 0.5), H * 0.30, 96, "head", C.GREY_L, 0.1, rise=22),
            word("НЕ БОЛЬШЕВИЗМ", C.seg(t, c_bol, c_bol + 0.5), H * 0.46, 96, "head", C.GREY_L, 0.1, rise=22),
            word("СВОБОДА", C.seg(t, c_svo, c_svo + 0.6), H * 0.68, 170, "head", C.WHITE, 0.1, rise=30),
            red_line(C.seg(t, c_bl, c_bl + 0.6), W / 2 - 260, W / 2 + 260, H * 0.68 + 26, 6),
            label("«…NOT AS THAT SOMETIMES TERMED OF THE COMMUNISTIC, OF THE BOLSHEVISTIC; NO. BUT FREEDOM, FREEDOM!»",
                  C.seg(t, c_bl + 0.4, c_bl + 1.0), H * 0.88, 26, C.GREY, track=0.2),
            label("ЧТЕНИЕ 3976-29 · 22 ИЮНЯ 1944", C.seg(t, c_bl + 0.6, c_bl + 1.1), H * 0.88 + 40, 24, C.GREY, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 14 · «The principle has been born… years…» ═════════════════════════
@scene("14")
def s14(t, dur):
    c_rod = cue("14", "уже родился")
    c_god = cue("14", "понадобятся годы")
    marks = [(6, "The principle has been born.", C.seg(t, c_rod, c_rod + 0.6)),
             (7, "It will take years for it to be crystallized", C.seg(t, c_god, c_god + 0.8))]
    img = k.page_view(k.PAGE_R, 6.5, 1.8, marks, drift=(0.0, 4.0 * math.sin(t * 0.3)), key="pr")
    lays = [C.caption(*k.CAP_R29, k=C.seg(t, 0.3, 0.9))]
    return fin(C.over(img, *lays), t, dur, vig=0.25, fi=0.4)


# ═════════════════════════ 15 · слово «ГОДЫ» крупно ═════════════════════════
@scene("15")
def s15(t, dur):
    c_sk = cue("15", "Сколько")
    c_ne = cue("15", "Не сказано")
    img = black()
    lays = [word("ГОДЫ", C.seg(t, 0.1, 0.8), H * 0.5 + 90, 320, "head", C.WHITE, 0.06, rise=40),
            label("СКОЛЬКО?", C.seg(t, c_sk, c_sk + 0.5), H * 0.5 + 190, 44, C.GREY_L, track=0.5),
            word("НЕ СКАЗАНО", C.seg(t, c_ne, c_ne + 0.5), H * 0.5 + 290, 60, "head", C.RED, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 16 · «Guided by what? That friendship… In God We Trust» ═════════════════════════
@scene("16")
def s16(t, dur):
    c_pov = cue("16", "Что поведёт")
    c_dr = cue("16", "Дружба")
    c_bog = cue("16", "На Бога уповаем")
    cy = lerp_cy(t, [(0, 8.0), (c_dr - 0.4, 9.5)])
    marks = [(8, "Guided by what?", C.seg(t, c_pov, c_pov + 0.6)),
             (9, "That friendship with the nation", C.seg(t, c_dr, c_dr + 0.7)),
             (10, "\"In God We Trust.\"", C.seg(t, c_bog, c_bog + 0.7))]
    img = k.page_view(k.PAGE_R, cy, 1.8, marks, drift=(0.0, 4.0 * math.sin(t * 0.3)), key="pr")
    lays = [C.caption(*k.CAP_R29, k=C.seg(t, 0.3, 0.9))]
    return fin(C.over(img, *lays), t, dur, vig=0.25, fi=0.4)


# ═════════════════════════ 17 · монета · РОССИЯ · АМЕРИКА ═════════════════════════
@scene("17")
def s17(t, dur):
    c_am = cue("17", "То есть с Америкой")
    c_soyuz = cue("17", "Русские и американцы")
    c_ryad = cue("17", "ставит их рядом")
    img = bg(23, (11, 11, 13), t, dur)
    # настоящая монета (его слово 04.12): десятицентовик США 1943 года, аверс, надпись IN GOD WE TRUST слева от профиля
    kc = C.seg(t, 0.1, 1.0)
    if kc > 0:
        coin = k.coin_photo()
        kk = C.out_cubic(kc)
        # лёгкий наезд к надписи за время сцены
        u = C.smoother(C.clamp((t - 1.0) / max(dur - 1.0, 1)))
        sc = C.lerp(0.78, 0.92, u) * (0.9 + 0.1 * kk)
        cx = C.lerp(W / 2, W * 0.56, u)
        lays = [V.card_layer(coin, cx, H * 0.48, scale=sc, rot=0.0, a=C.clamp(kc * 2), shadow=False)]
    else:
        lays = []
    lays += [C.caption("десятицентовик США, 1943", "аверс", "Викисклад · общественное достояние", k=C.seg(t, 0.8, 1.4)),
             word("РОССИЯ", C.seg(t, c_soyuz, c_soyuz + 0.6), H * 0.5 + 40, 96, "head", C.WHITE, 0.1, x=W * 0.17, rise=20),
             word("АМЕРИКА", C.seg(t, c_soyuz + 0.25, c_soyuz + 0.85), H * 0.5 + 40, 96, "head", C.WHITE, 0.1, x=W * 0.83, rise=20),
             red_line(C.seg(t, c_ryad, c_ryad + 0.7), W * 0.17 - 150, W * 0.83 + 150, H * 0.5 + 72, 5)]
    return fin(C.over(img, *lays), t, dur, vig=0.3, fi=0.4)


# ═════════════════════════ 18 · стена · карточка №1 · 1944 → 1932 ═════════════════════════
@scene("18")
def s18(t, dur):
    c_perv = cue("18", "не было первым")
    c_12 = cue("18", "на двенадцать лет раньше")
    pulse = 0.42 + 0.3 * (0.5 + 0.5 * math.sin(t * 3.0)) * C.seg(t, c_perv, c_perv + 0.6)
    img = C.over(k.wall(), k.ghost_layer({2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0}, blur=4.0, tone=0.6, a=0.75)).convert("RGB")
    img = k.card_on_wall(img, 1, 1.0, k.page_card_img(k.PAGE1, key="p1"), "чтение 3976-29 · 22 июня 1944", 1.0)
    img = k.empty_slots(img, {2: pulse}, a=1.0)
    years = ["%d" % y for y in range(1944, 1931, -1)]
    kf = C.seg(t, c_12, c_12 + 1.4)
    lays = []
    if kf > 0:
        lays.append(C.alpha(fx.flip_number(years, kf, W * 0.5, H * 0.38, px=210), C.clamp(kf * 4)))
        lays.append(label("НА ДВЕНАДЦАТЬ ЛЕТ РАНЬШЕ", C.seg(t, c_12 + 1.2, c_12 + 1.7), H * 0.38 + 150, 32, C.GREY_L, track=0.5))
    return fin(C.over(img, *lays), t, dur, vig=0.35, fo=0.6)


import scenes2  # noqa: E402,F401  — второй отрезок (сцены 19–45) регистрируется в SCENES
import scenes3  # noqa: E402,F401  — третий отрезок (сцены 46–71)
import scenes4  # noqa: E402,F401  — четвёртый отрезок (сцены 72–88)
import scenes5  # noqa: E402,F401  — часть вторая (сцены 89–148)

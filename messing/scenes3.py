#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Часть первая, блоки А5 «ТРИ КРАСНЫЕ ПАПКИ», А6 «ЗНАКИ И СПИСОК 1949», А7 «2027» — сцены 40–57."""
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
from scenes import bg, fin, map_light, POD_SSSR, POD_RASSK
from scenes2 import RUS

WORLD = K.Okno(lon=(-130.0, 170.0), lat=(-45.0, 75.0))
K.CITIES.update({"Новосибирск": (82.92, 55.03), "Якутск": (129.73, 62.03), "Вашингтон": (-77.04, 38.9), "Пекин": (116.4, 39.9)})
POD_TRAKT = "условия по ролику · кто имеется в виду — трактовка пересказчиков"
CAP_ECL = ("Полное солнечное затмение", "2017", "фото Bernd Thaller · CC BY 2.0")
CAP_COMET = ("Комета Хейла — Боппа", "1997", "ESO / E. Slawik · CC BY 4.0")
CAP_KAP = ("Пётр Капица", "1941", "Wikimedia Commons · общественное достояние")
CAP_SPUT = ("Спутник-1 · макет", "", "фото Mys 721tx · CC BY-SA 3.0")
CAP_GAG = ("Юрий Гагарин", "1961", "фото Arto Jousi · общественное достояние")
CAP_CHERN = ("Чернобыль", "саркофаг", "фото Hnapel · CC BY-SA 4.0")
CAP_WALL = ("Берлин", "ноябрь 1989", "фото Raphaël Thiémard · CC BY-SA 2.0")


def world_base():
    base = K.base(WORLD, hot="Russia", relief=False)
    return map_light(base, 1.5)


# ═════════════════════════ 40 · А5 · зал · стол · три красные папки ═════════════════════════
@scene("40")
def s40(t, dur):
    c_zal = cue("40", "Большой зал")
    c_odin = cue("40", "Он почти один")
    c_stol = cue("40", "На столе")
    c_v1 = cue("40", "В одной война")
    c_v2 = cue("40", "В другой капитуляция")
    c_v3 = cue("40", "В третьей")
    img = C.kb(zal(0.0), t / dur, 0.05, 0.5, 0.55)
    img = C.fade(img, 0.35 + 0.65 * C.seg(t, 0.0, 1.2))
    lays = [pod(POD_SSSR, C.seg(t, 0.3, 0.8)), word("ФЕВРАЛЬ 2026", C.seg(t, 0.1, 0.6), 190, 70, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=20),
            label("БОЛЬШОЙ ЗАЛ · ЗОЛОЧЁНЫЕ КОЛОННЫ", C.seg(t, c_zal, c_zal + 0.5), 236, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
    ks = [C.seg(t, c_stol + i * 0.25, c_stol + i * 0.25 + 0.6) for i in range(3)]
    lays.append(papki_layer(ks, cy=H * 0.66, scale=0.62))
    for i, (txt, c) in enumerate((("ВОЙНА", c_v1), ("КАПИТУЛЯЦИЯ", c_v2), ("ТО, ЧЕГО ЕЩЁ НЕ БЫЛО", c_v3))):
        lays.append(label(txt, C.seg(t, c, c + 0.4), H * 0.66 + 190, 28, C.WHITE, x=W * (0.26 + 0.24 * i), track=0.3))
    ko = C.seg(t, c_odin, c_odin + 0.5)
    lays.append(siluet(ko, W * 0.5, H * 0.42, h=110, lit=0.3))
    return fin(C.over(img, *lays), t, dur, vig=0.4)


# ═════════════════════════ 41 · первая папка · путь огня ═════════════════════════
@scene("41")
def s41(t, dur):
    c_ogn = cue("41", "Путь огня")
    c_mal = cue("41", "провокация")
    c_sam = cue("41", "сбитый самолёт")
    c_kor = cue("41", "потопленный корабль")
    c_voj = cue("41", "Чужие войска")
    c_yad = cue("41", "тактический ядерный")
    c_72 = cue("41", "семьдесят два часа")
    c_obe = cue("41", "уже в обе стороны")
    c_pep = cue("41", "Города превращаются")
    c_tret = cue("41", "не больше трети")

    def a_papka(tt, d):
        img = C.fade(C.kb(zal(0.0), tt / d, 0.04, 0.5, 0.55), 0.6)
        ko = C.seg(tt, 0.2, 1.2)
        lays = [pod(POD_SSSR, 1.0), papki_layer([1.0, 0, 0], cy=H * 0.56, xs=(W * 0.5, 0, 0), opens=(ko, 0, 0), scale=0.9, labels=["1", "", ""]),
                word("ПУТЬ ОГНЯ", C.seg(tt, c_ogn, c_ogn + 0.5), H - 120, 96, "head", C.RED, 0.14, rise=24)]
        return C.over(img, *lays).convert("RGB")

    def b_map(tt, d):
        base = world_base()
        lays = [pod(POD_SSSR, 1.0), K.date_tag("ПАПКА 1 · ОГОНЬ", C.seg(tt, 0.05, 0.5), sub="карта условная", px=48)]
        items = [("ПРОВОКАЦИЯ НА ГРАНИЦЕ", c_mal), ("СБИТЫЙ САМОЛЁТ", c_sam), ("ПОТОПЛЕННЫЙ КОРАБЛЬ", c_kor), ("ЧУЖИЕ ВОЙСКА ВХОДЯТ", c_voj), ("ТАКТИЧЕСКИЙ ЯДЕРНЫЙ УДАР", c_yad)]
        for i, (txt, c) in enumerate(items):
            k = C.seg(tt, c - c_mal, c - c_mal + 0.4)
            if k > 0:
                col = C.RED if i == 4 else C.WHITE
                lays.append(label(txt, k, H * 0.30 + i * 60, 30 if i < 4 else 40, col, x=SAFE_X, anchor="ls", track=0.3))
        # кольца удара на карте
        kr = C.seg(tt, c_yad - c_mal, c_yad - c_mal + 2.0)
        if kr > 0:
            lay = C.layer()
            dd = ImageDraw.Draw(lay)
            mx, my = WORLD.xy(37.6, 55.7)
            for j in range(3):
                ph = ((tt - (c_yad - c_mal)) * 0.6 + j * 0.33) % 1.0
                r = (10 + 300 * ph) * SS
                dd.ellipse([mx * SS - r, my * SS - r, mx * SS + r, my * SS + r], outline=C.RED + (int(200 * (1 - ph) * kr),), width=3 * SS)
            lays.append(C.done(lay))
        img = C.over(base, *lays).convert("RGB")
        return C.kb(img, tt / d, 0.05, 0.6, 0.4)

    def c_72h(tt, d):
        img = bg(70, (12, 8, 8), tt, d)
        k = C.seg(tt, 0.1, 1.2)
        lays = [pod(POD_SSSR, 1.0), C.big_number("72 ЧАСА", "ЧЕРЕЗ", "удары летят уже в обе стороны", k, px=300, count_from=0)]
        kp = C.seg(tt, c_pep - c_72, c_pep - c_72 + 0.5)
        lays.append(word("ГОРОДА — В ПЕПЕЛ", kp, H * 0.86, 70, "head", C.RED, 0.14, rise=20))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.5)

    def d_tret(tt, d):
        img = bg(71, (10, 8, 8), tt, d)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, 0.1, 1.4)
        kk = C.out_cubic(k)
        # сто точек-людей, две трети гаснут
        cols, rows = 20, 5
        for i in range(cols * rows):
            x = W * 0.5 - (cols - 1) * 36 + (i % cols) * 72
            y = H * 0.44 - (rows - 1) * 36 + (i // cols) * 72
            alive = (i % 3 == 0)
            a = 255 if alive else int(255 * (1 - kk))
            col = (C.WHITE if alive else (110, 110, 116)) + (a,)
            dd.ellipse([(x - 12) * s, (y - 12) * s, (x + 12) * s, (y + 12) * s], fill=col)
        lays = [C.done(lay), pod(POD_SSSR, 1.0), word("ВЫЖИВАЕТ НЕ БОЛЬШЕ ТРЕТИ", C.seg(tt, 0.6, 1.1), H * 0.82, 76, "head", C.WHITE, 0.12, rise=20)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_papka), (c_mal, b_map), (c_72, c_72h), (c_tret - 0.8, d_tret)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 42 · вторая папка · путь льда ═════════════════════════
@scene("42")
def s42(t, dur):
    c_led = cue("42", "Путь льда")
    c_mir = cue("42", "Мир, подписанный")
    c_flag = cue("42", "Флаг остаётся")
    c_res = cue("42", "Ресурсы вывозят")
    c_20 = cue("42", "Через двадцать лет")
    c_50 = cue("42", "пятьдесят миллионов")
    c_yaz = cue("42", "исчезает язык")
    c_tish = cue("42", "Случится тишина")

    def a_papka(tt, d):
        img = C.fade(C.kb(zal(0.0), tt / d, 0.04, 0.5, 0.55), 0.6)
        ko = C.seg(tt, 0.2, 1.2)
        lays = [pod(POD_SSSR, 1.0), papki_layer([1.0, 0, 0], cy=H * 0.56, xs=(W * 0.5, 0, 0), opens=(ko, 0, 0), scale=0.9, labels=["2", "", ""]),
                word("ПУТЬ ЛЬДА", C.seg(tt, c_led, c_led + 0.5), H - 120, 96, "head", C.WHITE, 0.14, rise=24)]
        return C.over(img, *lays).convert("RGB")

    def b_words(tt, d):
        img = bg(72, (10, 11, 14), tt, d)
        items = [("МИР, ПОДПИСАННЫЙ КАК ПОБЕДА", c_mir), ("ПО СУТИ — КАПИТУЛЯЦИЯ", c_mir + 1.6), ("ФЛАГ ОСТАЁТСЯ, НЕЗАВИСИМОСТЬ УХОДИТ", c_flag), ("РЕСУРСЫ ВЫВОЗЯТ", c_res)]
        lays = [pod(POD_SSSR, 1.0)]
        for i, (txt, c) in enumerate(items):
            k = C.seg(tt, c - c_mir, c - c_mir + 0.5)
            if k > 0:
                lays.append(word(txt, k, H * 0.30 + i * 130, 60, "head", C.WHITE if i != 1 else C.RED, 0.1, x=SAFE_X, anchor="ls", rise=20))
        return C.over(img, *lays).convert("RGB")

    def c_num(tt, d):
        img = bg(73, (10, 11, 14), tt, d)
        k = C.seg(tt, c_50 - c_20 - 0.4, c_50 - c_20 + 1.0)
        lays = [pod(POD_SSSR, 1.0), label("ЧЕРЕЗ ДВАДЦАТЬ ЛЕТ В СТРАНЕ", C.seg(tt, 0.0, 0.4), H * 0.30, 36, C.GREY_L, track=0.4),
                C.big_number("50 000 000 ЧЕЛОВЕК", None, None, k, px=200, count_from=146000000)]
        ky = C.seg(tt, c_yaz - c_20 - 0.6, c_yaz - c_20)
        lays.append(word("К КОНЦУ ВЕКА ИСЧЕЗАЕТ ЯЗЫК", ky, H * 0.80, 64, "head", C.WHITE, 0.12, rise=20))
        return C.over(img, *lays).convert("RGB")

    def d_tish(tt, d):
        img = bg(74, (6, 6, 8), tt, d)
        img = C.fade(img, 1 - 0.6 * C.seg(tt, 0.0, 1.0))
        lays = [pod(POD_SSSR, 1.0), word("ТИШИНА", C.seg(tt, 0.1, 0.8), H * 0.5 + 70, 200, "head", C.GREY_L, 0.3, rise=0)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_papka), (c_mir, b_words), (c_20, c_num), (c_tish - 0.3, d_tish)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 43 · третья папка · путь к звёздам · 2030 · 2040 · 2050 ═════════════════════════
@scene("43")
def s43(t, dur):
    c_zv = cue("43", "Путь к звёздам")
    c_30 = cue("43", "К две тысячи тридцатому")
    c_40 = cue("43", "К две тысячи сороковому")
    c_50 = cue("43", "К две тысячи пятидесятому")

    def a_papka(tt, d):
        img = C.fade(C.kb(zal(0.0), tt / d, 0.04, 0.5, 0.55), 0.6)
        ko = C.seg(tt, 0.2, 1.2)
        lays = [pod(POD_SSSR, 1.0), papki_layer([1.0, 0, 0], cy=H * 0.56, xs=(W * 0.5, 0, 0), opens=(ko, 0, 0), lights=(C.seg(tt, 0.8, 1.6), 0, 0), scale=0.9, labels=["3", "", ""]),
                word("ПУТЬ К ЗВЁЗДАМ", C.seg(tt, c_zv, c_zv + 0.5), H - 120, 96, "head", C.WHITE, 0.14, rise=24)]
        return C.over(img, *lays).convert("RGB")

    def b_line(tt, d):
        img = bg(75, (10, 10, 14), tt, d)
        lays = [pod(POD_SSSR, 1.0), red_line(C.seg(tt, 0.0, 1.5), SAFE_X, W - SAFE_X, H * 0.5, 4)]
        for i, (yr, txt, c) in enumerate((("2030", "ПОБЕЖДЕНО СТАРЕНИЕ", c_30), ("2040", "ТЕРМОЯДЕРНЫЙ СИНТЕЗ", c_40), ("2050", "ЧЕЛОВЕК УХОДИТ К ЗВЁЗДАМ", c_50))):
            k = C.seg(tt, c - c_30, c - c_30 + 0.5)
            cx = SAFE_X + 160 + i * (W - 2 * SAFE_X - 320) / 2
            if k > 0:
                lay = C.layer()
                dd = ImageDraw.Draw(lay)
                r = 14 * SS * C.out_back(k)
                dd.ellipse([cx * SS - r, H * 0.5 * SS - r, cx * SS + r, H * 0.5 * SS + r], fill=C.RED + (255,))
                lays.append(C.done(lay))
                lays.append(word(yr, k, H * 0.5 - 50, 110, "head", C.WHITE, 0.06, x=cx, rise=20))
                lays.append(label(txt, C.seg(tt, c - c_30 + 0.3, c - c_30 + 0.8), H * 0.5 + 90, 28, C.GREY_L, x=cx, track=0.3))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_papka), (c_30 - 0.5, b_line)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 44 · карта мира · три зверя · четвёртая сила без флага ═════════════════════════
@scene("44")
def s44(t, dur):
    c_orel = cue("44", "Орёл")
    c_drak = cue("44", "Дракон")
    c_med = cue("44", "Медведь")
    c_chet = cue("44", "И четвёртая сила")
    c_zol = cue("44", "Она владеет")
    c_str = cue("44", "стравить троих")
    base = world_base()
    lays = [pod(POD_SSSR, 1.0), K.date_tag("ВОКРУГ СТОЛА", C.seg(t, 0.05, 0.5), x=W - SAFE_X, y=H - 90, sub="по рассказу · карта условная", px=48)]
    beasts = [("ОРЁЛ", "Вашингтон", c_orel), ("ДРАКОН", "Пекин", c_drak), ("МЕДВЕДЬ", "Москва", c_med)]
    for name, city, c in beasts:
        k = C.seg(t, c, c + 0.5)
        x, y = WORLD.xy(*K.CITIES[city])
        if k > 0:
            lay = C.layer()
            dd = ImageDraw.Draw(lay)
            r = 40 * SS * C.out_back(k)
            dd.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], outline=C.RED + (255,), width=4 * SS)
            lays.append(C.done(lay))
            lays.append(word(name, k, y - 60, 54, "head", C.WHITE, 0.14, x=x, rise=16))
    k4 = C.seg(t, c_chet, c_chet + 0.6)
    if k4 > 0:
        lays.append(siluet(k4, W * 0.5, H * 0.82, h=150, faceless=True))
        lays.append(label("НИ ФЛАГА, НИ РОДИНЫ", C.seg(t, c_chet + 0.4, c_chet + 0.9), H * 0.82 + 120, 28, C.GREY_L, track=0.3))
        for city in ("Вашингтон", "Пекин", "Москва"):
            x, y = WORLD.xy(*K.CITIES[city])
            lays.append(K.line_layer([(WORLD.lon[0] + (W * 0.5 / W) * (WORLD.lon[1] - WORLD.lon[0]), WORLD.lat[0] + (1 - 0.78) * (WORLD.lat[1] - WORLD.lat[0])), K.CITIES[city]],
                                     C.seg(t, c_str, c_str + 1.2), okno=WORLD, width=3, dash=(12, 10), glow=False, head=True))
    kz = C.seg(t, c_zol, c_zol + 0.5)
    lays.append(label("ЗОЛОТО · ИНФОРМАЦИЯ", kz, 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.4))
    ks = C.seg(t, c_str, c_str + 0.5)
    lays.append(word("СТРАВИТЬ ТРОИХ", ks, 230, 64, "head", C.RED, 0.12, x=SAFE_X, anchor="ls", rise=18))
    img = C.over(base, *lays).convert("RGB")
    return fin(C.kb(img, t / dur, 0.04, 0.5, 0.5), t, dur)


# ═════════════════════════ 45 · четыре условия · трактовка пересказчиков ═════════════════════════
@scene("45")
def s45(t, dur):
    c_1 = cue("45", "Отказаться")
    c_2 = cue("45", "Помириться")
    c_3 = cue("45", "Заключить союз")
    c_4 = cue("45", "И получить технологию")
    c_imen = cue("45", "Имён в записях нет")
    c_te = cue("45", "Те, кто пересказывает")
    c_ukr = cue("45", "читают как Украину")
    c_am = cue("45", "как Америку")
    img = bg(76, (10, 10, 12), t, dur)
    lays = [pod(POD_TRAKT, C.seg(t, 0.2, 0.6))] + head("У ТРЕТЬЕГО ПУТИ ЧЕТЫРЕ УСЛОВИЯ", C.seg(t, 0.1, 0.5))
    items = [("ОТКАЗАТЬСЯ ОТ МЕЧТЫ О МИРОВОМ ГОСПОДСТВЕ", c_1, None), ("ПОМИРИТЬСЯ С БРАТСКИМ НАРОДОМ", c_2, ("УКРАИНА", c_ukr)),
             ("ЗАКЛЮЧИТЬ СОЮЗ С ТЕМ, КТО СЕГОДНЯ ВРАГ", c_3, ("АМЕРИКА", c_am)), ("ПОЛУЧИТЬ ТЕХНОЛОГИЮ ИЗ ЗАКРЫТОЙ ЛАБОРАТОРИИ", c_4, None)]
    for i, (txt, c, tr) in enumerate(items):
        k = C.seg(t, c, c + 0.45)
        y = H * 0.30 + i * 130
        if k > 0:
            kk = C.out_cubic(k)
            lays.append(C.text_layer(["0%d" % (i + 1)], "head_l", 32, C.RED, SAFE_X + 30, y, "ls", 0.1, a=k))
            px = fit_px(txt, "head", 50, W - 2 * SAFE_X - 140 - 380, 0.06)
            lays.append(C.text_layer([txt], "head", px, C.WHITE, SAFE_X + 100 + (1 - kk) * 40, y, "ls", 0.06, a=k))
        if tr:
            kt = C.seg(t, tr[1], tr[1] + 0.5)
            if kt > 0:
                lays.append(shtamp(tr[0], kt, W - SAFE_X - 190, y - 16, angle=-5.0 if i % 2 else 4.0, color=C.GREY_L, px=34))
                lays.append(label("ТРАКТОВКА", C.seg(t, tr[1] + 0.4, tr[1] + 0.8), y + 40, 20, C.GREY, x=W - SAFE_X - 190, track=0.3))
    ki = C.seg(t, c_imen, c_imen + 0.5)
    lays.append(word("ИМЁН В ЗАПИСЯХ НЕТ", ki, H * 0.88, 64, "head", C.RED, 0.12, rise=18))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 46 · «чтобы этот день не пропустили, были названы знаки» ═════════════════════════
@scene("46")
def s46(t, dur):
    c_zn = cue("46", "названы знаки")
    img = bg(77, (10, 10, 12), t, dur)
    tex = konvert(700, 430, 0.0, False, "", seal=True)
    lays = [pod(POD_SSSR, 1.0), konvert_layer(tex, W * 0.34, H * 0.5, C.seg(t, 0.0, 0.6), scale=0.9),
            word("ЗНАКИ", C.seg(t, c_zn, c_zn + 0.5), H * 0.5 + 60, 150, "head", C.RED, 0.14, x=W * 0.74, rise=26)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 47 · А6 · три знака: комета · земля · связь ═════════════════════════
@scene("47")
def s47(t, dur):
    c_kom = cue("47", "За месяц")
    c_zem = cue("47", "За неделю")
    c_sv = cue("47", "За сутки")

    def a_comet(tt, d):
        img = foto_kb("foto/comet_halebopp_1997.jpg", tt, d, CAP_COMET, zoom=0.07, cy=0.4, k_grade=0.5)
        lays = [pod(POD_SSSR, C.seg(tt, 0.2, 0.6)), label("ЗНАКОВ ТРИ", C.seg(tt, 0.1, 0.5), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.4), red_line(C.seg(tt, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
                word("ЗА МЕСЯЦ — КОМЕТА", C.seg(tt, c_kom - 0.0, c_kom + 0.5), H * 0.82, 76, "head", C.WHITE, 0.12, rise=20)]
        return C.over(img, *lays).convert("RGB")

    def b_zem(tt, d):
        base = map_light(K.base(WORLD, hot="Russia", relief=False), 1.4)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        x, y = WORLD.xy(60.0, 30.0)
        for j in range(4):
            ph = (tt * 0.8 + j * 0.25) % 1.0
            r = (10 + 260 * ph) * SS
            dd.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], outline=C.RED + (int(200 * (1 - ph)),), width=3 * SS)
        lays = [C.done(lay), pod(POD_SSSR, 1.0), word("ЗА НЕДЕЛЮ — ЗЕМЛЯ СОДРОГНЁТСЯ", C.seg(tt, 0.1, 0.6), H * 0.82, 70, "head", C.WHITE, 0.12, rise=20),
                label("ТАМ, ГДЕ БЫЛО СПОКОЙНО ТЫСЯЧУ ЛЕТ", C.seg(tt, 1.2, 1.7), H * 0.82 + 60, 28, C.GREY_L, track=0.3)]
        img = C.over(base, *lays).convert("RGB")
        # дрожь кадра
        dx, dy = fx.handheld(tt * 4, 6.0, 1.0)
        return V.zoom_at(img, 1.03, W / 2 + dx, H / 2 + dy)

    def c_svyaz(tt, d):
        img = bg(78, (8, 8, 10), tt, d)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, 0.0, 1.5)
        # волны связи гаснут
        for j in range(5):
            r = (60 + j * 70) * s
            a = int(200 * (1 - C.clamp((k * 6 - j) / 1.0)))
            dd.arc([W / 2 * s - r, H * 0.48 * s - r, W / 2 * s + r, H * 0.48 * s + r], 200, 340, fill=(214, 212, 206, a), width=5 * s)
        dd.ellipse([(W / 2 - 14) * s, (H * 0.48 - 14) * s, (W / 2 + 14) * s, (H * 0.48 + 14) * s], fill=C.RED + (255,))
        lays = [C.done(lay), pod(POD_SSSR, 1.0), word("ЗА СУТКИ — ЧАС БЕЗ СВЯЗИ", C.seg(tt, 0.1, 0.6), H * 0.82, 70, "head", C.WHITE, 0.12, rise=20),
                label("НА ВСЕЙ ПЛАНЕТЕ", C.seg(tt, 1.0, 1.5), H * 0.82 + 60, 28, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_comet), (c_zem, b_zem), (c_sv, c_svyaz)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 48 · небо: тень от Новосибирска до Якутска · пять планет · палиндром ═════════════════════════
@scene("48")
def s48(t, dur):
    c_luna = cue("48", "Луна закроет")
    c_ten = cue("48", "тень пройдёт")
    c_pl = cue("48", "А пять планет")
    c_raz = cue("48", "раз в две тысячи")
    c_data = cue("48", "Даже сама дата")

    def a_ecl(tt, d):
        img = foto_kb("foto/eclipse_2017.jpg", tt, d, CAP_ECL, zoom=0.06, cy=0.5, k_grade=0.4)
        lays = [pod(POD_SSSR, 1.0), word("ЛУНА ЗАКРОЕТ СОЛНЦЕ НАД СИБИРЬЮ", C.seg(tt, 0.2, 0.7), H * 0.82, 64, "head", C.WHITE, 0.12, rise=20)]
        return C.over(img, *lays).convert("RGB")

    def b_map(tt, d):
        base = map_light(K.base(RUS, hot="Russia"), 1.5)
        k = C.seg(tt, 0.0, 1.8)
        lays = [pod(POD_SSSR, 1.0), K.line_layer([K.CITIES["Новосибирск"], K.CITIES["Якутск"]], k, okno=RUS, width=40, glow=True, head=False),
                K.city_layer(["Новосибирск", "Якутск"], C.seg(tt, 0.2, 0.7), okno=RUS, px=30), K.date_tag("26.02.2026", C.seg(tt, 0.05, 0.5), sub="по ролику · карта условная", px=56),
                label("ТЕНЬ ПРОЙДЁТ ОТ НОВОСИБИРСКА ДО ЯКУТСКА", C.seg(tt, 0.4, 0.9), H - 120, 30, C.WHITE)]
        img = C.over(base, *lays).convert("RGB")
        return C.kb(img, tt / d, 0.06, 0.7, 0.4)

    def c_planets(tt, d):
        img = bg(79, (8, 8, 12), tt, d)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, 0.0, 1.6)
        for i in range(5):
            x0 = W * 0.15 + i * W * 0.175
            x = x0 + (W * 0.5 - x0) * C.smoother(k)
            r = (14 + i * 4) * s
            dd.ellipse([x * s - r, H * 0.45 * s - r, x * s + r, H * 0.45 * s + r], fill=(214, 212, 206, 255))
        lays = [C.done(lay), pod(POD_SSSR, 1.0), word("ПЯТЬ ПЛАНЕТ В ОДНОМ ЗНАКЕ", C.seg(tt, 0.1, 0.6), H * 0.72, 64, "head", C.WHITE, 0.12, rise=20),
                label("ТАКОЕ, ГОВОРЯТ, БЫВАЕТ РАЗ В ДВЕ ТЫСЯЧИ ЛЕТ", C.seg(tt, c_raz - c_pl, c_raz - c_pl + 0.5), H * 0.72 + 60, 28, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def d_pal(tt, d):
        img = bg(80, (8, 8, 10), tt, d)
        k = C.seg(tt, 0.1, 0.6)
        lays = [pod(POD_SSSR, 1.0), word("26.02.2026", k, H * 0.5 + 60, 170, "head", C.WHITE, 0.08, rise=20),
                label("ЧИТАЕТСЯ ОДИНАКОВО СЛЕВА НАПРАВО И СПРАВА НАЛЕВО — ТАК ГОВОРИТ РОЛИК", C.seg(tt, 0.8, 1.3), H * 0.5 + 140, 28, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_ecl), (c_ten, b_map), (c_pl, c_planets), (c_data, d_pal)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 49 · декабрь 1949 · лаборатория · Капица ═════════════════════════
@scene("49")
def s49(t, dur):
    c_dek = cue("49", "Декабрь сорок девятого")
    c_kap = cue("49", "академик Капица")
    c_dikt = cue("49", "диктует список")

    def a_q(tt, d):
        img = bg(81, (10, 10, 12), tt, d)
        k = C.seg(tt, 0.1, 1.2)
        lays = [pod(POD_RASSK, C.seg(tt, 0.2, 0.6)), fx.typed("Почему этому верят?", k, "head_r", 80, C.WHITE, SAFE_X, H * 0.5, 0.02, True, t),
                label("ЕСТЬ ЕЩЁ ОДИН ДОКУМЕНТ", C.seg(tt, 1.6, 2.1), H * 0.5 + 80, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def b_kap(tt, d):
        img = foto_bg("foto/kapitsa_1941.jpg", tt, d, CAP_KAP, dark=0.4, cx=0.5, cy=0.3, bw=True, zoom=0.07)
        lays = [pod(POD_RASSK, 1.0), word("ДЕКАБРЬ 1949", C.seg(tt, 0.1, 0.6), H * 0.30, 84, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=22),
                label("ЗАКРЫТАЯ ЛАБОРАТОРИЯ", C.seg(tt, 0.8, 1.3), H * 0.30 + 60, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3),
                word("АКАДЕМИК КАПИЦА", C.seg(tt, c_kap - c_dek, c_kap - c_dek + 0.5), H * 0.56, 70, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=20),
                label("МЕССИНГ ДИКТУЕТ СПИСОК НА ПОЛВЕКА ВПЕРЁД", C.seg(tt, c_dikt - c_dek, c_dikt - c_dek + 0.5), H * 0.80, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_q), (c_dek, b_kap)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 50 · список-лента · штамп «сбылось» на каждой ═════════════════════════
SPISOK = [("1957", "ПЕРВЫЙ СПУТНИК", "Пятьдесят седьмой"), ("1961", "ЧЕЛОВЕК В КОСМОСЕ · ИМЯ НА БУКВУ «Ю»", "Шестьдесят первый"),
          ("1962", "МИР НА ГРАНИ ВОЙНЫ · ОСТРОВ В КАРИБСКОМ МОРЕ", "Шестьдесят второй"), ("1986", "АТОМ ВЫРВЕТСЯ НА СВОБОДУ", "Восемьдесят шестой"),
          ("1989", "ПАДЁТ СТЕНА", "Восемьдесят девятый"), ("1991", "", "Девяносто первый"), ("2014", "", "Две тысячи четырнадцатый"), ("2022", "", "Две тысячи двадцать второй")]


def spisok_layer(t, ks, stamps, last_k=0.0, dim=1.0):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    y0, rh = 215, 86
    for i, (yr, txt, _) in enumerate(SPISOK):
        k = ks[i]
        if k <= 0:
            continue
        a = int(255 * C.clamp(k) * dim)
        y = y0 + i * rh
        kk = C.out_cubic(k)
        C.tracked(d, (SAFE_X + 30) * s, (y + 40) * s, yr, C.font("head", 44 * s), C.WHITE + (a,), 0.04, "ls")
        if txt:
            C.tracked(d, (SAFE_X + 190 + (1 - kk) * 40) * s, (y + 40) * s, txt, C.font("head_l", 30 * s), C.GREY_L + (a,), 0.14, "ls")
        d.line([(SAFE_X * s, (y + 60) * s), ((W - SAFE_X) * s, (y + 60) * s)], fill=(60, 58, 56, a), width=1 * s)
    if last_k > 0:
        y = y0 + len(SPISOK) * rh
        a = int(255 * C.clamp(last_k))
        C.tracked(d, (SAFE_X + 30) * s, (y + 40) * s, "2026", C.font("head", 44 * s), C.RED + (a,), 0.04, "ls")
        C.tracked(d, (SAFE_X + 190) * s, (y + 40) * s, "РЕШАЮЩИЙ ГОД", C.font("head_l", 30 * s), C.WHITE + (a,), 0.14, "ls")
    out = C.done(lay)
    for i in range(len(SPISOK)):
        ks2 = stamps[i]
        if ks2 <= 0:
            continue
        st = shtamp("СБЫЛОСЬ", ks2, W - SAFE_X - 150, y0 + i * rh + 34, angle=-6.0 if i % 2 == 0 else 5.0, color=C.RED, px=30)
        if st is not None:
            out = Image.alpha_composite(out, st)
    return out


@scene("50")
def s50(t, dur):
    img = bg(82, (10, 10, 12), t, dur)
    ks, st = [], []
    for i, (yr, txt, key) in enumerate(SPISOK):
        c = cue("50", key)
        ks.append(C.seg(t, c, c + 0.4))
        st.append(C.seg(t, c + 0.9, c + 1.2))
    lays = [pod(POD_RASSK, 1.0), spisok_layer(t, ks, st)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 51 · все строки сбылись · последняя · 2026 ═════════════════════════
@scene("51")
def s51(t, dur):
    c_ost = cue("51", "Оставалась последняя")
    c_26 = cue("51", "Две тысячи двадцать шестой")
    img = bg(82, (10, 10, 12), t, dur)
    kd = C.seg(t, c_ost, c_ost + 0.6)
    lays = [pod(POD_RASSK, 1.0), spisok_layer(t, [1.0] * 8, [1.0] * 8, last_k=C.seg(t, c_26, c_26 + 0.5), dim=1 - 0.5 * kd),
            label("ВСЕ СТРОКИ СБЫЛИСЬ", C.seg(t, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 52 · 26 февраля прошло · какую папку он открыл? ═════════════════════════
@scene("52")
def s52(t, dur):
    c_kak = cue("52", "Какую папку")
    img = C.fade(C.kb(zal(0.0), t / dur, 0.04, 0.5, 0.55), 0.5)
    lays = [pod(POD_RASSK, 1.0), label("26 ФЕВРАЛЯ ПРОШЛО", C.seg(t, 0.1, 0.5), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.4), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            papki_layer([1.0, 1.0, 1.0], cy=H * 0.62, scale=0.62)]
    kq = C.seg(t, c_kak, c_kak + 1.2)
    if kq > 0:
        lays.append(fx.typed("Какую папку он открыл?", kq, "head_r", 70, C.WHITE, SAFE_X, H * 0.90, 0.02, True, t))
    return fin(C.over(img, *lays), t, dur, vig=0.4)


# ═════════════════════════ 53 · А7 · папка приоткрыта · счётчик · трактовка ═════════════════════════
@scene("53")
def s53(t, dur):
    c_27 = cue("53", "Двадцать седьмой год на пороге")
    c_vyb = cue("53", "выбор уже сделан")
    c_otkr = cue("53", "Папка открыта")
    c_ne = cue("53", "Мы просто не знаем")

    def a_fraza(tt, d):
        img = bg(83, (8, 8, 10), tt, d)
        k = C.seg(tt, 0.1, 2.2)
        lays = [pod("трактовка", C.seg(tt, 0.2, 0.6)), label("ВСПОМНИМ ПЕРВУЮ ФРАЗУ", C.seg(tt, 0.0, 0.4), 150, 36, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3)]
        if k > 0:
            lays.append(fx.typed("«От его решения зависит, увидит ли", k, "serif", 56, C.WHITE, SAFE_X + 30, H * 0.42, 0.0, k < 1, t))
            k2 = C.seg(tt, 1.8, 3.0)
            if k2 > 0:
                lays.append(fx.typed("человечество две тысячи двадцать седьмой год».", k2, "serif", 56, C.WHITE, SAFE_X + 30, H * 0.42 + 90, 0.0, True, t))
        return C.over(img, *lays).convert("RGB")

    def b_counter(tt, d):
        img = black()
        lays = [pod("трактовка", 1.0), schetchik(film_t("53", t), C.seg(tt, 0.0, 0.8), px=130, cy=H * 0.40),
                word("ВЫБОР УЖЕ СДЕЛАН", C.seg(tt, c_vyb - c_27, c_vyb - c_27 + 0.5), H * 0.80, 84, "head", C.WHITE, 0.12, rise=22)]
        return C.over(img, *lays).convert("RGB")

    def c_papka(tt, d):
        img = C.fade(C.kb(zal(0.0), tt / d, 0.04, 0.5, 0.55), 0.5)
        ko = C.seg(tt, 0.2, 1.0) * 0.22
        lays = [pod("трактовка", 1.0), papki_layer([1.0, 1.0, 1.0], cy=H * 0.60, opens=(0, ko, 0), scale=0.62),
                word("МЫ ПРОСТО НЕ ЗНАЕМ, КАКАЯ", C.seg(tt, c_ne - c_otkr, c_ne - c_otkr + 0.5), H * 0.90, 64, "head", C.WHITE, 0.12, rise=18)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_fraza), (c_27, b_counter), (c_otkr, c_papka)], dur)
    return fin(fn(tt, d), t, dur, vig=0.35)


# ═════════════════════════ 54 · огонь · лёд · звёзды · 2027 и есть ответ ═════════════════════════
@scene("54")
def s54(t, dur):
    c_led = cue("54", "лёд")
    c_zv = cue("54", "или звёзды")
    c_27 = cue("54", "двадцать седьмой год и есть")
    c_uvid = cue("54", "В нём мы увидим")
    img = bg(84, (8, 8, 10), t, dur)
    lays = [pod("трактовка", 1.0)]
    for i, (txt, c, col) in enumerate((("ОГОНЬ", 0.1, C.RED), ("ЛЁД", c_led, C.WHITE), ("ЗВЁЗДЫ", c_zv, C.WHITE))):
        k = C.seg(t, c, c + 0.4)
        lays.append(word(txt, k, H * 0.30 + 20, 96, "head", col, 0.14, x=W * (0.22 + 0.28 * i), rise=20))
    k27 = C.seg(t, c_27, c_27 + 0.9)
    lays.append(V.cifry(k27, t, px=380, text="2027", glow=1.0 if k27 >= 1 else 0.6 * k27))
    lays.append(label("И ЕСТЬ ОТВЕТ", C.seg(t, c_27 + 0.8, c_27 + 1.3), H * 0.5 + 260, 40, C.WHITE, track=0.5))
    lays.append(label("В НЁМ МЫ УВИДИМ, ЧТО ЛЕЖАЛО В ПАПКЕ", C.seg(t, c_uvid, c_uvid + 0.5), H - 110, 30, C.GREY_L, track=0.3))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 55 · заголовки: News.ru 9 января · RuNews24 12 января · Жириновский ═════════════════════════
@scene("55")
def s55(t, dur):
    c_yan = cue("55", "Уже в январе")
    c_tri = cue("55", "три сценария")
    c_boy = cue("55", "Бойтесь")
    c_zhir = cue("55", "в один ряд с Жириновским")
    img = bg(85, (12, 12, 14), t, dur)
    lays = [pod("пишут: News.ru, 9 января 2026; RuNews24, 12 января 2026", C.seg(t, 0.2, 0.6)), label("ГАЗЕТЫ ПОНЯЛИ ЭТО РАНЬШЕ НАС", C.seg(t, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    k1 = C.seg(t, c_tri - 0.6, c_tri)
    k2 = C.seg(t, c_boy - 0.4, c_boy + 0.2)
    if k1 > 0:
        lays.append(card_in("newsru27", k1, cx=W * 0.33, cy=H * 0.56, size=(1000, 560), scale=0.9, rot=-2.0))
        lays.append(outlet_tag("newsru27", C.seg(t, c_tri, c_tri + 0.4), x=W * 0.33 + 400, y=H * 0.56 + 300, px=40))
    if k2 > 0:
        lays.append(card_in("runews24", k2, cx=W * 0.69, cy=H * 0.58, size=(1000, 460), scale=0.9, rot=2.0))
        lays.append(outlet_tag("runews24", C.seg(t, c_boy + 0.3, c_boy + 0.7), x=W * 0.69 + 400, y=H * 0.58 + 250, px=40))
    kz = C.seg(t, c_zhir - 0.3, c_zhir + 0.2)
    if kz > 0:
        pr = V.portret("foto/zhirinovsky_2018.jpg", 230, 290, ["Владимир Жириновский", "2018 · kremlin.ru · CC BY 4.0"], bw=True, cy_crop=0.1)
        lays.append(V.portret_layer(pr, W * 0.5, H * 0.60, kz, ang=3.0, rise=40))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 56 · вы услышали всё · конверт · папки · звери · знаки ═════════════════════════
@scene("56")
def s56(t, dur):
    c_konv = cue("56", "Конверт")
    c_pap = cue("56", "Три папки")
    c_zv = cue("56", "Три зверя")
    c_zn = cue("56", "Три знака")
    img = bg(86, (10, 10, 12), t, dur)
    lays = [label("ВЫ УСЛЫШАЛИ ВСЁ, ЧТО ПРИПИСЫВАЮТ МЕССИНГУ", C.seg(t, 0.1, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            label("О ПУТИНЕ · О РОССИИ · О ДВАДЦАТЬ СЕДЬМОМ ГОДЕ", C.seg(t, 0.6, 1.1), 200, 26, C.GREY, x=SAFE_X, anchor="ls", track=0.3)]
    tex = konvert(360, 220, 0.0, False, "", seal=True)
    kk = C.seg(t, c_konv, c_konv + 0.5)
    lays.append(konvert_layer(tex, W * 0.14, H * 0.52, kk, scale=0.9))
    lays.append(label("КОНВЕРТ", kk, H * 0.52 + 190, 28, C.WHITE, x=W * 0.14, track=0.3))
    kp = C.seg(t, c_pap, c_pap + 0.5)
    lays.append(papki_layer([kp, kp, kp], cy=H * 0.52, scale=0.32, xs=(W * 0.34, W * 0.38, W * 0.42)))
    lays.append(label("ТРИ ПАПКИ", kp, H * 0.52 + 190, 28, C.WHITE, x=W * 0.38, track=0.3))
    kz = C.seg(t, c_zv, c_zv + 0.5)
    for i, nm in enumerate(("ОРЁЛ", "ДРАКОН", "МЕДВЕДЬ")):
        lays.append(label(nm, kz, H * 0.52 - 40 + i * 44, 30, C.WHITE, x=W * 0.6, track=0.3))
    lays.append(label("ТРИ ЗВЕРЯ", kz, H * 0.52 + 190, 28, C.WHITE, x=W * 0.6, track=0.3))
    kn = C.seg(t, c_zn, c_zn + 0.5)
    for i, nm in enumerate(("КОМЕТА", "ЗЕМЛЯ", "СВЯЗЬ")):
        lays.append(label(nm, kn, H * 0.52 - 40 + i * 44, 30, C.WHITE, x=W * 0.8, track=0.3))
    lays.append(label("ТРИ ЗНАКА", kn, H * 0.52 + 190, 28, C.WHITE, x=W * 0.8, track=0.3))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 57 · «Кто видел этот конверт?» ═════════════════════════
@scene("57")
def s57(t, dur):
    c_kto = cue("57", "Кто видел")
    img = bg(87, (6, 6, 8), t, dur)
    lays = [label("ОСТАЛСЯ ОДИН ВОПРОС", C.seg(t, 0.0, 0.4) * (1 - C.seg(t, c_kto, c_kto + 0.3)), H * 0.5, 40, C.GREY_L, track=0.4)]
    kq = C.seg(t, c_kto, c_kto + 1.2)
    if kq > 0:
        px = fit_px("Кто видел этот конверт?", "head_r", 84, W - 2 * SAFE_X, 0.02)
        lays.append(fx.typed("Кто видел этот конверт?", kq, "head_r", px, C.WHITE, SAFE_X, H * 0.52, 0.02, True, t))
    return fin(C.over(img, *lays), t, dur, fo=0.6)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Часть вторая «ПРОВЕРКА», блоки Б1 «ОТКРЫВАЕМ КОНВЕРТ САМИ», Б2 «НЕБО НЕ СОШЛОСЬ», Б3 «КАЛЕНДАРЬ ПРОТИВ РОЛИКА» — сцены 58–78."""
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
from scenes import bg, fin, map_light, BREZH, CAP_BREZH
from scenes2 import CAP_AND
from scenes3 import CAP_ECL, CAP_COMET, CAP_KAP

CAP_PLAN = ("Московский планетарий", "", "фото MBH · CC BY 4.0")
CAP_SAKH = ("Андрей Сахаров", "", "РИА Новости · CC BY-SA 3.0")
CAP_PATR = ("Николай Патрушев (справа)", "2008", "kremlin.ru · CC BY 4.0")


# ═════════════════════════ 58 · ТИТР ЧАСТЬ ВТОРАЯ · конверт не видел никто ═════════════════════════
@scene("58")
def s58(t, dur):
    T_T = 4.0
    c_kop = cue("58", "Ни копии")
    c_foto = cue("58", "Ни фотографии")
    c_nom = cue("58", "Ни архивного")
    if t < T_T:
        img = bg(90, (8, 8, 10), t, dur)
        tt = t - 1.0
        lays = [label("ЧАСТЬ ВТОРАЯ", C.seg(tt, 0.0, 0.5), H * 0.5 - 120, 44, C.GREY_L, track=0.5),
                word("ПРОВЕРКА", C.seg(tt, 0.2, 0.8), H * 0.5 + 90, 190, "head", C.WHITE, 0.14, rise=36),
                red_line(C.seg(tt, 0.6, 1.1), W / 2 - 200, W / 2 + 200, H * 0.5 + 125, 5)]
        out = C.over(img, *lays).convert("RGB")
        out = flash(out, tt - 0.2, 0.1, 0.5) if tt >= 0.2 else out
        return C.finish(C.fade(out, 1 - C.seg(t, T_T - 0.5, T_T)), t, dur, fi=0.0, fo=0.0, grain_k=0.04, vig=0.35)
    img = bg(91, (8, 8, 10), t, dur)
    tex = konvert(700, 430, 0.0, False, "", seal=True)
    lays = [konvert_layer(tex, W * 0.5, H * 0.46, C.seg(t, T_T, T_T + 0.6), scale=0.8),
            label("КОНВЕРТ НЕ ВИДЕЛ НИКТО", C.seg(t, T_T + 0.2, T_T + 0.7), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.4), red_line(C.seg(t, T_T + 0.2, T_T + 0.7), SAFE_X, SAFE_X + 70, 164, 3)]
    for i, (txt, c) in enumerate((("КОПИИ", c_kop), ("ФОТОГРАФИИ", c_foto), ("АРХИВНОГО НОМЕРА", c_nom))):
        k = C.seg(t, c, c + 0.4)
        lays.append(shtamp("НЕТ " + txt, k, W * (0.25 + 0.25 * i), H * 0.82, angle=-6.0 if i % 2 == 0 else 5.0, px=34))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 59 · страница ролика: канал · дата · 75 минут · 4,5 млн ═════════════════════════
@scene("59")
def s59(t, dur):
    c_rolik = cue("59", "Ролик на YouTube")
    c_data = cue("59", "Одиннадцатое сентября")
    c_75 = cue("59", "Семьдесят пять минут")
    c_mln = cue("59", "Больше четырёх")
    img = bg(92, (12, 12, 14), t, dur)
    k = C.seg(t, 0.2, 0.9)
    lays = [label("ВСЯ ИСТОРИЯ ВЫШЛА ИЗ ОДНОГО МЕСТА", C.seg(t, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            card_in("moysssr", k, cx=W * 0.5, cy=H * 0.56, size=(1400, 700), scale=1.0), outlet_tag("moysssr", C.seg(t, c_rolik, c_rolik + 0.5), x=W - SAFE_X, y=H - 100, px=40)]
    # карточка 1400 px из кропа x 20..1500 (ширина 1480) → масштаб 0,946; строка просмотров в кропе y ≈ 1120-950=170 → 161 px карточки
    cw, ch = 1400, 700
    sc = cw / 1480.0
    cx0, cy0 = W * 0.5 - cw / 2, H * 0.56 - ch / 2
    kd = C.seg(t, c_data, c_data + 0.6)
    lays.append(highlight(kd, cx0 + 110 * sc, cy0 + 150 * sc, cx0 + 420 * sc, cy0 + 190 * sc))
    km = C.seg(t, c_mln, c_mln + 0.6)
    lays.append(highlight(km, cx0 + 20 * sc, cy0 + 150 * sc, cx0 + 240 * sc, cy0 + 190 * sc))
    lays.append(word("75 МИНУТ", C.seg(t, c_75, c_75 + 0.4), H * 0.56 + 300, 64, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=18))
    lays.append(word("4 594 372", km, H * 0.56 + 380, 76, "head", C.RED, 0.06, x=SAFE_X, anchor="ls", rise=18))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 60 · описание под роликом · дисклеймер крупно ═════════════════════════
@scene("60")
def s60(t, dur):
    c_sam = cue("60", "Там автор сам пишет")
    c_hud = cue("60", "Художественно")
    img = bg(93, (12, 12, 14), t, dur)
    k = C.seg(t, 0.1, 0.8)
    lays = [label("ОТКРОЕМ ОПИСАНИЕ ПОД РОЛИКОМ", C.seg(t, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    # наезд: сначала весь блок дисклеймера, потом крупно первая строка
    kz = C.seg(t, c_hud - 0.3, c_hud + 0.8)
    card = shot_card("moysssr_disc", (1600, 360))
    sc = 1.0 + 0.45 * C.smoother(kz)
    lays.append(V.card_layer(card, W * 0.5 + (W * 0.1) * C.smoother(kz), H * 0.52 + 40 * C.smoother(kz), scale=sc, a=k))
    # рамка на словах «художественно-документальное произведение в жанре альтернативной истории» (первая строка блока)
    kh = C.seg(t, c_hud, c_hud + 0.7)
    lays.append(outlet_tag("moysssr_disc", C.seg(t, 0.5, 0.9), x=W - SAFE_X, y=H - 100, px=36))
    lays.append(word("АВТОР ПИШЕТ САМ", C.seg(t, c_sam, c_sam + 0.4), H * 0.86, 56, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=18))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 61 · «Альтернативная история» · мелким шрифтом ═════════════════════════
@scene("61")
def s61(t, dur):
    c_avt = cue("61", "Автор написал")
    c_mel = cue("61", "Мелким шрифтом")
    img = bg(94, (8, 8, 10), t, dur)
    lays = [word("АЛЬТЕРНАТИВНАЯ", C.seg(t, 0.05, 0.5), H * 0.42, 120, "head", C.WHITE, 0.1, rise=26),
            word("ИСТОРИЯ", C.seg(t, 0.3, 0.8), H * 0.42 + 140, 120, "head", C.RED, 0.14, rise=26),
            label("АВТОР НАПИСАЛ ЭТО САМ", C.seg(t, c_avt, c_avt + 0.5), H * 0.42 + 220, 36, C.GREY_L, track=0.4),
            label("мелким шрифтом, под роликом", C.seg(t, c_mel, c_mel + 0.5), H * 0.42 + 270, 20, C.GREY, track=0.2)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 62 · подполковник Соколов · протокол 74-М · не найдены ═════════════════════════
@scene("62")
def s62(t, dur):
    c_sok = cue("62", "подполковник Соколов")
    c_nik = cue("62", "найти не удалось")
    c_prot = cue("62", "Документа под названием")
    c_net = cue("62", "в архивах нет")
    img = bg(95, (10, 10, 12), t, dur)
    rows = [("Подполковник Соколов", "архивист, который вскрывает конверт", None, "НЕ НАЙДЕН"), ("«Протокол 74-М»", "документ из конверта", None, "В АРХИВАХ НЕТ")]
    ks = [C.seg(t, c_sok - 0.3, c_sok + 0.2), C.seg(t, c_prot, c_prot + 0.5)]
    st = [C.seg(t, c_nik + 0.6, c_nik + 0.9), C.seg(t, c_net, c_net + 0.3)]
    lays = [doska(rows, ks, st, head_k=C.seg(t, 0.0, 0.5), heads=("ПО РОЛИКУ", ""), y0=300, rh=150, stamp_px=44)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 63 · копии и заголовки с датами · «Мессинг предупреждал Путина» ═════════════════════════
@scene("63")
def s63(t, dur):
    c_noy = cue("63", "В ноябре")
    c_kop = cue("63", "Появились копии")
    c_pryamo = cue("63", "имя Путина звучит прямо")
    c_zag = cue("63", "А в заголовках")
    c_pred = cue("63", "Мессинг предупреждал Путина")
    img = bg(96, (12, 12, 14), t, dur)
    lays = [label("ДАЛЬШЕ ВСЁ ПОШЛО САМО", C.seg(t, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    cards = [("rambler26", c_noy, W * 0.26, H * 0.46, -2.5), ("kopiya_sovetera", c_kop, W * 0.52, H * 0.50, 1.5), ("kopiya_shok", c_kop + 0.5, W * 0.74, H * 0.56, 3.0)]
    for name, c, cx, cy, rot in cards:
        k = C.seg(t, c, c + 0.6)
        if k > 0:
            lays.append(card_in(name, k, cx=cx, cy=cy, size=(900, 380), scale=0.85, rot=rot))
            lays.append(outlet_tag(name, C.seg(t, c + 0.4, c + 0.8), x=cx + 330, y=cy + 230, px=30))
    kz = C.seg(t, c_zag, c_zag + 0.6)
    if kz > 0:
        lays.append(card_in("kopiya_putina", kz, cx=W * 0.5, cy=H * 0.60, size=(1300, 330), scale=1.0, rot=0.0))
        lays.append(outlet_tag("kopiya_putina", C.seg(t, c_zag + 0.4, c_zag + 0.8), x=W - SAFE_X, y=H - 100, px=36))
        # имя в заголовке: подсветка слова «Путина» (в кропе заголовок y≈974-950=24 → карточка 1300/1480; слово примерно x 380..520)
        sc = 1300 / 1480.0
        cx0, cy0 = W * 0.5 - 650, H * 0.60 - 165
        lays.append(highlight(C.seg(t, c_pred, c_pred + 0.6), cx0 + 395 * sc, cy0 + 5 * sc, cx0 + 560 * sc, cy0 + 48 * sc))
    lays.append(word("«МЕССИНГ ПРЕДУПРЕЖДАЛ ПУТИНА»", C.seg(t, c_pred + 0.3, c_pred + 0.8), H * 0.90, 56, "head", C.WHITE, 0.1, rise=18))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 64 · теперь по пунктам · доска пустая ═════════════════════════
ZNAKI = [("Затмение", "26 февраля · над Сибирью", "17 февраля · Антарктида · из России не видно", "НЕ СОШЛОСЬ"),
         ("Парад планет", "26 февраля · пять планет", "28 февраля · шесть планет · без Марса", "НЕ СОШЛОСЬ"),
         ("Дата-палиндром", "26.02.2026 читается в обе стороны", "наоборот — другое число", "НЕ СОШЛОСЬ"),
         ("Комета", "за месяц · в небе", "17 февраля · видна в телескоп", "НЕ СОШЛОСЬ"),
         ("Земля", "за неделю · содрогнётся", "в сводках недели — нет", "НЕ СОШЛОСЬ"),
         ("Связь", "за сутки · час тишины на планете", "25 февраля — не было", "НЕ СОШЛОСЬ")]


@scene("64")
def s64(t, dur):
    c_nebo = cue("64", "Начнём с неба")
    img = bg(97, (10, 10, 12), t, dur)
    ks = [C.seg(t, 0.4 + i * 0.15, 0.7 + i * 0.15) for i in range(6)]
    rows = [(r[0], "", None, None) for r in ZNAKI]
    lays = [doska(rows, ks, [0] * 6, head_k=C.seg(t, 0.1, 0.5), heads=("ПО РОЛИКУ", "НА ДЕЛЕ"), y0=230, rh=118),
            word("НАЧНЁМ С НЕБА", C.seg(t, c_nebo, c_nebo + 0.5), H - 90, 56, "head", C.WHITE, 0.12, x=W - SAFE_X, anchor="rs", rise=16)]
    return fin(C.over(img, *lays), t, dur)


def znak_scene(sid, i, c_fact, c_stamp, extra=None, bg_fn=None, dim_bg=1.0):
    """одна строка доски: строка i раскрывается (по ролику → на деле), штамп; остальные строки приглушены"""
    def fn(t, dur):
        img = bg_fn(t, dur) if bg_fn else bg(98 + i, (10, 10, 12), t, dur)
        rows = []
        for j, r in enumerate(ZNAKI):
            if j < i:
                rows.append((r[0], r[1], r[2], r[3]))
            elif j == i:
                rows.append((r[0], r[1], r[2], r[3]))
            else:
                rows.append((r[0], "", None, None))
        ks = [1.0] * 6
        st = [1.0] * i + [C.seg(t, c_stamp, c_stamp + 0.35)] + [0.0] * (5 - i)
        lays = [doska(rows, ks, st, head_k=1.0, heads=("ПО РОЛИКУ", "НА ДЕЛЕ"), y0=230, rh=118)]
        # текущая строка — красная метка слева
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        y = 230 + i * 118
        dd.rectangle([(SAFE_X - 30) * SS, (y + 10) * SS, (SAFE_X - 20) * SS, (y + 80) * SS], fill=C.RED + (255,))
        lays.append(C.done(lay))
        if extra:
            lays += extra(t, dur)
        return fin(C.over(img, *lays), t, dur)
    return fn


# ═════════════════════════ 65 · затмение: 17 февраля · Антарктида · планетарий ═════════════════════════
@scene("65")
def s65(t, dur):
    c_bylo = cue("65", "Оно было")
    c_17 = cue("65", "а семнадцатого")
    c_ant = cue("65", "над Антарктидой")
    c_plan = cue("65", "Московский планетарий")
    c_ne = cue("65", "не увидеть")

    def a_ecl(tt, d):
        img = foto_kb("foto/eclipse_2026.jpg", tt, d, ("Полное солнечное затмение", "2026", "фото Luc Viatour · CC BY-SA 4.0"), zoom=0.06, cy=0.5, k_grade=0.4)
        img = m.bottom_shade(img, 380, 0.5)
        lays = [word("ЗАТМЕНИЕ. ОНО БЫЛО", C.seg(tt, 0.2, 0.7), H * 0.80, 76, "head", C.WHITE, 0.12, rise=20),
                word("17 ФЕВРАЛЯ · АНТАРКТИДА", C.seg(tt, c_17 - c_bylo, c_17 - c_bylo + 0.5), H * 0.80 + 90, 64, "head", C.RED, 0.12, rise=18)]
        return C.over(img, *lays).convert("RGB")

    def b_plan(tt, d):
        img = bg(100, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.0, 0.7)
        lays = [card_in("planetarium", k, cx=W * 0.5, cy=H * 0.46, size=(1300, 560), scale=1.0), outlet_tag("planetarium", C.seg(tt, 0.4, 0.8), x=W - SAFE_X, y=H - 100, px=36),
                word("С ТЕРРИТОРИИ РОССИИ НЕ УВИДЕТЬ", C.seg(tt, c_ne - c_plan - 0.6, c_ne - c_plan), H * 0.88, 60, "head", C.WHITE, 0.1, rise=18)]
        return C.over(img, *lays).convert("RGB")

    def c_board(tt, d):
        return znak_scene("65", 0, 0.0, 0.3)(tt + 0.0, d)

    fn, tt, d = shots(t, [(0.0, a_ecl), (c_plan, b_plan), (c_ne + 0.9, c_board)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 66 · парад планет: 28 февраля · шесть · без Марса ═════════════════════════
@scene("66")
def s66(t, dur):
    c_28 = cue("66", "Двадцать восьмого")
    c_shest = cue("66", "Планет шесть")
    c_mars = cue("66", "И Марса")

    def a_pl(tt, d):
        img = bg(101, (8, 8, 12), tt, d)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, c_shest - 0.2, c_shest + 1.0)
        n = 5 + (1 if k > 0.5 else 0)
        for i in range(n):
            x = W * 0.5 + (i - (n - 1) / 2) * 150
            r = (16 + (i % 3) * 5) * s
            dd.ellipse([x * s - r, H * 0.42 * s - r, x * s + r, H * 0.42 * s + r], fill=(214, 212, 206, 255))
        lays = [C.done(lay), word("ПАРАД ПЛАНЕТ. ОН ТОЖЕ БЫЛ", C.seg(tt, 0.2, 0.7), H * 0.22, 60, "head", C.WHITE, 0.1, rise=18),
                word("28 ФЕВРАЛЯ, А НЕ 26", C.seg(tt, c_28 - 0.1, c_28 + 0.4), H * 0.68, 76, "head", C.RED, 0.12, rise=20),
                label("ШЕСТЬ, А НЕ ПЯТЬ", C.seg(tt, c_shest, c_shest + 0.5), H * 0.68 + 70, 36, C.WHITE, track=0.4),
                label("МАРСА СРЕДИ НИХ НЕТ", C.seg(tt, c_mars, c_mars + 0.5), H * 0.68 + 120, 36, C.WHITE, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_board(tt, d):
        return znak_scene("66", 1, 0.0, 0.3)(tt, d)

    fn, tt, d = shots(t, [(0.0, a_pl), (c_mars + 1.6, b_board)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 67 · палиндром: 26022026 → 62022062 ═════════════════════════
@scene("67")
def s67(t, dur):
    c_prov = cue("67", "Проверьте сами")
    c_dva = cue("67", "Двадцать шесть")
    c_naob = cue("67", "Наоборот выходит")

    def a_pal(tt, d):
        img = bg(102, (8, 8, 10), tt, d)
        digits = "26022026"
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        kf = C.seg(tt, c_naob - 0.2, c_naob + 1.2)
        f = C.font("head", 170 * s)
        for i, ch in enumerate(digits):
            x = W * 0.5 + (i - 3.5) * 190
            # переворот: каждая цифра летит в зеркальную позицию
            xi = W * 0.5 + ((7 - i) - 3.5) * 190
            xx = x + (xi - x) * C.smoother(kf)
            col = C.WHITE if kf < 1 else (C.RED if ch != digits[7 - i] else C.WHITE)
            dd.text((xx * s, (H * 0.46) * s), ch, font=f, fill=col + (255,), anchor="mm")
        lays = [C.done(lay), label("ДАТА, КОТОРАЯ ЧИТАЕТСЯ ОДИНАКОВО В ОБЕ СТОРОНЫ?", C.seg(tt, 0.1, 0.6), H * 0.22, 34, C.GREY_L, track=0.3),
                word("26.02.2026", C.seg(tt, c_dva - 0.2, c_dva + 0.3) * (1 - C.seg(tt, c_naob - 0.3, c_naob)), H * 0.72, 64, "head", C.GREY_L, 0.08, rise=16),
                word("62.02.2062", C.seg(tt, c_naob + 1.0, c_naob + 1.5), H * 0.72, 64, "head", C.RED, 0.08, rise=16),
                label("НАОБОРОТ ВЫХОДИТ ДРУГОЕ ЧИСЛО", C.seg(tt, c_naob + 1.4, c_naob + 1.9), H * 0.72 + 70, 34, C.WHITE, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_board(tt, d):
        return znak_scene("67", 2, 0.0, 0.3)(tt, d)

    fn, tt, d = shots(t, [(0.0, a_pal), (c_naob + 3.4, b_board)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 68 · комета: 17 февраля · телескоп ═════════════════════════
@scene("68")
def s68(t, dur):
    c_bl = cue("68", "Ближе всего")
    c_tel = cue("68", "в телескоп")

    def a_kom(tt, d):
        img = bg(103, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.1, 0.8)
        lays = [card_in("kometa", k, cx=W * 0.64, cy=H * 0.52, size=(1000, 760), scale=0.9, rot=1.5), outlet_tag("kometa", C.seg(tt, 0.5, 0.9), x=W - SAFE_X, y=H - 100, px=36),
                word("КОМЕТА БЫЛА", C.seg(tt, 0.2, 0.7), H * 0.32, 70, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=20),
                word("17 ФЕВРАЛЯ", C.seg(tt, c_bl - 0.0, c_bl + 0.5), H * 0.46, 76, "head", C.RED, 0.1, x=SAFE_X, anchor="ls", rise=20),
                label("ВИДНА В ТЕЛЕСКОП", C.seg(tt, c_tel - 0.3, c_tel + 0.2), H * 0.54, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_board(tt, d):
        return znak_scene("68", 3, 0.0, 0.3)(tt, d)

    fn, tt, d = shots(t, [(0.0, a_kom), (c_tel + 1.4, b_board)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 69 · земля: в сводках не нашли ═════════════════════════
@scene("69")
def s69(t, dur):
    c_net = cue("69", "мы не нашли")
    return znak_scene("69", 4, 0.0, c_net)(t, dur)


# ═════════════════════════ 70 · связь: 25 февраля не было ═════════════════════════
@scene("70")
def s70(t, dur):
    c_net = cue("70", "его не было")
    return znak_scene("70", 5, 0.0, c_net)(t, dur)


# ═════════════════════════ 71 · шесть знаков · ни один ═════════════════════════
@scene("71")
def s71(t, dur):
    c_ni = cue("71", "Ни один")
    img = bg(104, (8, 8, 10), t, dur)
    lays = [doska([(r[0], r[1], r[2], r[3]) for r in ZNAKI], [1.0] * 6, [1.0] * 6, head_k=1.0, y0=230, rh=118, dim=1 - 0.6 * C.seg(t, 0.2, 0.8)),
            word("6 ЗНАКОВ · 0 СОШЛОСЬ", C.seg(t, c_ni - 0.2, c_ni + 0.4), H * 0.5 + 50, 120, "head", C.RED, 0.1, rise=24)]
    img = C.over(img, *lays).convert("RGB")
    return fin(flash(img, t - (c_ni - 0.2), 0.08, 0.4) if t >= c_ni - 0.2 else img, t, dur)


# ═════════════════════════ 72 · 8 НОЯБРЯ 1974 с красной чертой · умер в больнице ═════════════════════════
@scene("72")
def s72(t, dur):
    c_pomn = cue("72", "Помните")
    c_umer = cue("72", "Вольф Мессинг умер")
    c_bol = cue("72", "В московской больнице")
    c_vden = cue("72", "В день, когда")
    img = bg(50, (10, 10, 12), t, dur)
    lays = [label("ТЕПЕРЬ ДАТЫ", C.seg(t, 0.0, 0.5) * (1 - C.seg(t, c_pomn, c_pomn + 0.3)), H * 0.30, 40, C.GREY_L, track=0.4)]
    lays += big_date("8 НОЯБРЯ 1974", C.seg(t, c_pomn - 0.2, c_pomn + 0.4), strike=C.seg(t, c_umer, c_umer + 0.6), y=H * 0.5, px=170)
    lays.append(label("КАБИНЕТ БРЕЖНЕВА · ТРИ КОНВЕРТА — ПО РОЛИКУ", C.seg(t, c_pomn + 0.5, c_pomn + 1.0) * (1 - C.seg(t, c_umer, c_umer + 0.3)), H * 0.5 + 130, 30, C.GREY_L, track=0.3))
    lays.append(word("В ЭТОТ ДЕНЬ ВОЛЬФ МЕССИНГ УМЕР", C.seg(t, c_umer + 0.3, c_umer + 0.8), H * 0.5 + 150, 60, "head", C.WHITE, 0.1, rise=18))
    lays.append(label("МОСКОВСКАЯ БОЛЬНИЦА · ПОСЛЕ ОПЕРАЦИИ", C.seg(t, c_bol, c_bol + 0.5), H * 0.5 + 210, 30, C.GREY_L, track=0.3))
    lays.append(label("ПО РОЛИКУ ОН В ЭТОТ ДЕНЬ СИДЕЛ У БРЕЖНЕВА", C.seg(t, c_vden, c_vden + 0.5), H - 100, 30, C.WHITE, track=0.3))
    img = C.over(img, *lays).convert("RGB")
    return fin(flash(img, t - c_umer, 0.08, 0.4) if t >= c_umer else img, t, dur)


# ═════════════════════════ 73 · ролик хоронит его 10 ноября ═════════════════════════
@scene("73")
def s73(t, dur):
    c_10 = cue("73", "десятого ноября")
    c_dva = cue("73", "На два дня позже")
    img = bg(105, (10, 10, 12), t, dur)
    lays = [label("САМ РОЛИК ХОРОНИТ ЕГО", C.seg(t, 0.0, 0.4), H * 0.30, 36, C.GREY_L, track=0.4),
            word("8 НОЯБРЯ", C.seg(t, 0.1, 0.5), H * 0.5 + 40, 120, "head", C.WHITE, 0.08, x=W * 0.3, rise=20),
            label("БЫЛО", C.seg(t, 0.4, 0.8), H * 0.5 + 110, 30, C.GREY_L, x=W * 0.3, track=0.4),
            word("10 НОЯБРЯ", C.seg(t, c_10, c_10 + 0.5), H * 0.5 + 40, 120, "head", C.RED, 0.08, x=W * 0.7, rise=20),
            label("ПО РОЛИКУ", C.seg(t, c_10 + 0.3, c_10 + 0.7), H * 0.5 + 110, 30, C.GREY_L, x=W * 0.7, track=0.4),
            label("НА ДВА ДНЯ ПОЗЖЕ, ЧЕМ БЫЛО", C.seg(t, c_dva, c_dva + 0.5), H * 0.80, 36, C.WHITE, track=0.4)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 74 · Андропов · март 1984 vs 9 февраля 1984 · Черненко ═════════════════════════
@scene("74")
def s74(t, dur):
    c_mart = cue("74", "в марте восемьдесят четвёртого")
    c_85 = cue("74", "умирает в восемьдесят пятом")
    c_umer = cue("74", "Юрий Андропов умер")
    c_cher = cue("74", "Черненко")

    def a_and(tt, d):
        img = foto_bg("foto/andropov_1982.jpg", tt, d, CAP_AND, dark=0.4, cx=0.5, cy=0.25, bw=True, zoom=0.06)
        lays = [word("АНДРОПОВ", C.seg(tt, 0.1, 0.6), H * 0.30, 96, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=22),
                label("ПО РОЛИКУ: ЧИТАЕТ СВОЙ КОНВЕРТ В МАРТЕ 1984", C.seg(tt, c_mart - 0.8, c_mart - 0.3), H * 0.30 + 70, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3),
                label("И УМИРАЕТ В 1985", C.seg(tt, c_85, c_85 + 0.5), H * 0.30 + 115, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def b_line(tt, d):
        img = bg(106, (10, 10, 12), tt, d)
        lays = [label("НА ДЕЛЕ", C.seg(tt, 0.0, 0.4), H * 0.28, 36, C.GREY_L, x=SAFE_X, anchor="ls", track=0.4), red_line(C.seg(tt, 0.0, 1.2), SAFE_X, W - SAFE_X, H * 0.5, 4)]
        k1 = C.seg(tt, 0.1, 0.6)
        lays.append(word("9 ФЕВРАЛЯ 1984", k1, H * 0.5 - 50, 84, "head", C.WHITE, 0.08, x=W * 0.3, rise=18))
        lays.append(label("АНДРОПОВ УМЕР", k1, H * 0.5 + 60, 30, C.GREY_L, x=W * 0.3, track=0.3))
        k2 = C.seg(tt, c_cher - c_umer, c_cher - c_umer + 0.5)
        lays.append(word("МАРТ 1984", k2, H * 0.5 - 50, 84, "head", C.RED, 0.08, x=W * 0.72, rise=18))
        lays.append(label("СТРАНОЙ УЖЕ МЕСЯЦ РУКОВОДИТ ЧЕРНЕНКО", k2, H * 0.5 + 60, 30, C.WHITE, x=W * 0.72, track=0.3))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_and), (c_umer, b_line)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 75 · 17 ДЕКАБРЯ 1940 с чертой · журнал посетителей · семь фамилий ═════════════════════════
@scene("75")
def s75(t, dur):
    c_vstr = cue("75", "Встреча со Сталиным")
    c_zhur = cue("75", "У кабинета Сталина был журнал")
    c_opub = cue("75", "Этот журнал опубликован")
    c_sem = cue("75", "семь фамилий")
    c_mol = cue("75", "Молотов")
    c_net = cue("75", "Мессинга нет")

    def a_date(tt, d):
        img = bg(41, (10, 10, 12), tt, d)
        lays = big_date("17 ДЕКАБРЯ 1940", C.seg(tt, 0.0, 0.6), strike=0.0, y=H * 0.5, px=170)
        lays.append(label("ВСТРЕЧА СО СТАЛИНЫМ — ПО РОЛИКУ", C.seg(tt, c_vstr - 0.2, c_vstr + 0.3), H * 0.5 + 130, 30, C.GREY_L, track=0.3))
        return C.over(img, *lays).convert("RGB")

    def b_zhur(tt, d):
        img = bg(107, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.0, 0.8)
        lays = [card_in("azbyka", k, cx=W * 0.5, cy=H * 0.5, size=(1300, 580), scale=1.0), outlet_tag("azbyka", C.seg(tt, 0.4, 0.8), x=W - SAFE_X, y=H - 100, px=32),
                label("ДЕЖУРНЫЕ ЗАПИСЫВАЛИ КАЖДОГО, КТО ВОШЁЛ, И ВРЕМЯ ДО МИНУТЫ", C.seg(tt, 0.6, 1.1), 150, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
        # семь строк: подсветка по одной (кроп 450..1500 × 4330..4800 → карточка 1300 px, масштаб 1,238; строки в кропе y ≈ 90 + i*48)
        sc = 1300 / 1050.0
        cx0, cy0 = W * 0.5 - 650, H * 0.5 - 290
        ks = C.seg(tt, c_sem - c_zhur, c_sem - c_zhur + 0.3)
        for i in range(7):
            kh = C.seg(tt, c_mol - c_zhur + i * 0.55, c_mol - c_zhur + i * 0.55 + 0.4)
            if kh > 0:
                y = cy0 + (88 + i * 48) * sc
                lays.append(highlight(kh, cx0 + 100 * sc, y - 18, cx0 + 560 * sc, y + 22, w=3))
        return C.over(img, *lays).convert("RGB")

    def c_net_(tt, d):
        img = bg(41, (10, 10, 12), tt, d)
        lays = big_date("17 ДЕКАБРЯ 1940", 1.0, strike=C.seg(tt, 0.0, 0.6), y=H * 0.5, px=170)
        lays.append(word("МЕССИНГА НЕТ", C.seg(tt, 0.3, 0.8), H * 0.5 + 170, 84, "head", C.RED, 0.12, rise=20))
        img = C.over(img, *lays).convert("RGB")
        return flash(img, tt, 0.08, 0.4)

    fn, tt, d = shots(t, [(0.0, a_date), (c_zhur, b_zhur), (c_net - 0.2, c_net_)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 76 · Капица · 1946 снят · опала · 1955 вернулся ═════════════════════════
@scene("76")
def s76(t, dur):
    c_46 = cue("76", "В сорок шестом")
    c_dacha = cue("76", "жил на даче")
    c_55 = cue("76", "только в пятьдесят пятом")
    c_nik = cue("76", "Никакой закрытой")

    def a_kap(tt, d):
        img = foto_bg("foto/kapitsa_1941.jpg", tt, d, CAP_KAP, dark=0.4, cx=0.5, cy=0.3, bw=True, zoom=0.06)
        lays = [word("СПИСОК 1949 ГОДА И АКАДЕМИК КАПИЦА", C.seg(tt, 0.1, 0.6), H * 0.30, 60, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=18)]
        return C.over(img, *lays).convert("RGB")

    def b_shkala(tt, d):
        img = bg(108, (10, 10, 12), tt, d)
        x0, x1 = SAFE_X + 60, W - SAFE_X - 60
        xs = lambda y: x0 + (x1 - x0) * (y - 1944) / (1957 - 1944)
        lays = [red_line(C.seg(tt, 0.0, 1.2), x0, x1, H * 0.5, 4)]
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        kz = C.seg(tt, c_dacha - c_46, c_dacha - c_46 + 1.0)
        if kz > 0:
            dd.rectangle([xs(1946) * s, (H * 0.5 - 40) * s, (xs(1946) + (xs(1955) - xs(1946)) * C.out_cubic(kz)) * s, (H * 0.5 + 40) * s], fill=(90, 90, 96, 140))
        for yr, txt, c in ((1946, "СНЯТ СО ВСЕХ ПОСТОВ", 0.1), (1949, "", c_dacha - c_46 + 0.5), (1955, "ВЕРНУЛСЯ В ИНСТИТУТ", c_55 - c_46)):
            k = C.seg(tt, c, c + 0.5)
            if k > 0:
                r = 12 * s * C.out_back(k)
                col = C.RED if yr == 1949 else C.WHITE
                dd.ellipse([xs(yr) * s - r, H * 0.5 * s - r, xs(yr) * s + r, H * 0.5 * s + r], fill=col + (255,))
                lays.append(word(str(yr), k, H * 0.5 - 60, 76, "head", col, 0.06, x=xs(yr), rise=16))
                if txt:
                    lays.append(label(txt, C.seg(tt, c + 0.3, c + 0.8), H * 0.5 + 100, 26, C.GREY_L, x=xs(yr), track=0.3))
        lays.insert(1, C.done(lay))
        lays.append(label("ОПАЛА · ДАЧА", C.seg(tt, c_dacha - c_46 + 0.3, c_dacha - c_46 + 0.8), H * 0.5 + 150, 30, C.GREY_L, x=xs(1950.5), track=0.4))
        lays.append(word("ЗАКРЫТОЙ ЛАБОРАТОРИЕЙ В 1949 НЕ РУКОВОДИЛ", C.seg(tt, c_nik - c_46, c_nik - c_46 + 0.6), H * 0.86, 56, "head", C.WHITE, 0.1, rise=18))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_kap), (c_46, b_shkala)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 77 · Сахаров 1968: 47 лет · академик · трижды Герой ═════════════════════════
@scene("77")
def s77(t, dur):
    c_47 = cue("77", "сорок семь")
    c_ak = cue("77", "Он академик")
    c_ger = cue("77", "трижды Герой")
    img = foto_bg("foto/sakharov_rian.jpg", t, dur, CAP_SAKH, dark=0.4, cx=0.5, cy=0.3, bw=True, zoom=0.06)
    lays = [label("ПО РОЛИКУ: ВСТРЕЧА С МОЛОДЫМ ФИЗИКОМ САХАРОВЫМ · 1968", C.seg(t, 0.1, 0.6), 150, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.6), SAFE_X, SAFE_X + 70, 164, 3),
            C.big_number("47 ЛЕТ", "САХАРОВУ В ТОТ ГОД", None, C.seg(t, c_47 - 0.3, c_47 + 0.8), cx=W * 0.5, cy=H * 0.48, px=240, count_from=0),
            label("АКАДЕМИК", C.seg(t, c_ak, c_ak + 0.4), H * 0.78, 40, C.WHITE, x=W * 0.35, track=0.4),
            label("ТРИЖДЫ ГЕРОЙ СОЦИАЛИСТИЧЕСКОГО ТРУДА", C.seg(t, c_ger, c_ger + 0.5), H * 0.78 + 56, 30, C.WHITE, track=0.3)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 78 · «теперь понятно, почему именно я» · Патрушев · не нашли ═════════════════════════
@scene("78")
def s78(t, dur):
    c_patr = cue("78", "Николая Патрушева")
    c_isk = cue("78", "Мы искали")
    c_ne = cue("78", "Не нашли")
    # правая половина снимка: только Патрушев (портретов Путина в упор в фильме нет)
    src = C.foto("foto/patrushev_2008.jpg")
    src = src.crop((int(src.size[0] * 0.5), 0, src.size[0], src.size[1])).convert("L").convert("RGB")
    img = C.kb(src, t / max(dur, 0.1), 0.06, 0.5, 0.35)
    img = C.fade(V.grade(img, 0.5), 0.35)
    img = C.over(m.bottom_shade(V.top_shade(img, 260, 0.5), 300, 0.5), C.caption("Николай Патрушев", "2008", "kremlin.ru · CC BY 4.0", k=C.seg(t, 0.3, 0.9))).convert("RGB")
    k1 = C.seg(t, 0.1, 1.4)
    lays = [label("И ФРАЗА", C.seg(t, 0.0, 0.4), 150, 36, C.GREY_L, x=SAFE_X, anchor="ls", track=0.4), red_line(C.seg(t, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3)]
    if k1 > 0:
        lays.append(fx.typed("«Теперь понятно, почему именно я».", k1, "serif", 56, C.WHITE, SAFE_X, H * 0.42, 0.0, True, t))
    lays.append(label("В РОЛИКЕ — СО ССЫЛКОЙ НА НИКОЛАЯ ПАТРУШЕВА", C.seg(t, c_patr - 0.5, c_patr), H * 0.42 + 70, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    lays.append(label("МЫ ИСКАЛИ ЭТИ СЛОВА ПАТРУШЕВА", C.seg(t, c_isk, c_isk + 0.5), H * 0.66, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3))
    lays.append(shtamp("НЕ НАШЛИ", C.seg(t, c_ne, c_ne + 0.35), W * 0.3, H * 0.80, angle=-6.0, px=60))
    return fin(C.over(img, *lays), t, dur)

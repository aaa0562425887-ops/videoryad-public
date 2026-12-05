#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""НОСТРАДАМУС 2027 — сцены 01–07: эпизод 0 «Холодный старт» и начало эпизода 1 «Власть и Чёрное море».
Первая минута на утверждение (0:00–1:12).

Правила видеоряда проекта «ПРОРОЧЕСТВА»: каждая сцена стоит на картинке, движение в каждой секунде, страница —
в объёмном контейнере, фамилия = портрет, место = карта, метка версии плашкой поверх. Подписи честные.
Камера контейнера непрерывна от сцены к сцене (конец полёта одной = начало следующей), подлёт чередуется слева/справа.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import k
import karta as K
import n
import vfx as V
from core import W, H, SS
from m import SCENES, scene, cue
from vfx import SAFE_X, SAFE_Y, word, label, red_line, shots, black, fit_px

CAP85 = ("Les Prophéties · Утрехт, 1557", "Центурия V · стр. 85", "скан издания")
SUB85 = "1557 · стр. 85"


def fin(img, t, dur, vig=0.25, fo=0.0, fi=0.0):
    return C.finish(C.grain(img.convert("RGB"), t, 0.03), t, dur, fi=fi, fo=fo, grain_k=0.0, vig=vig)


def xfade(a, b, kk):
    if kk <= 0:
        return a
    if kk >= 1:
        return b
    return Image.blend(a.convert("RGB"), b.convert("RGB"), C.smoother(kk))


def lays_over(img, lays):
    return C.over(img, *[l for l in lays if l is not None]).convert("RGB")


# ═════════════════════════ 01 · [тишина 1 с] скан 1557, стр. 85, две строфы рядом ═════════════════════════
@scene("01")
def s01(t, dur):
    c_kniga = cue("01", "Книга пророчеств")
    c_str = cue("01", "Страница восемьдесят")
    c_dve = cue("01", "Две строфы")
    vw = n.view_at(t, [(0, "both")])
    # [v26_head]/[v27_head] — заголовки строф подсвечиваются на словах «Две строфы рядом»
    marks = [("v26_head", C.seg(t, c_dve, c_dve + 0.5)), ("v27_head", C.seg(t, c_dve + 0.3, c_dve + 0.8))]
    img = n.scan_panel(n.P85, vw, t, dur, marks, title="Издание 1557 · Утрехт", sub="Центурия V · страница 85",
                       fly=(26.0, 3.4, 12.0, 2.75), k_in=C.seg(t, 0.0, 0.8))
    lays = [n.plate("1557", C.seg(t, 1.0, 1.6), W * 0.11, H * 0.30, px=110, sub="год издания"),
            C.caption(*CAP85, k=C.seg(t, c_kniga, c_kniga + 0.6)),
            n.plate("85", C.seg(t, c_str, c_str + 0.5), W * 0.11, H * 0.52, px=90, sub="страница")]
    return fin(lays_over(img, lays), t, dur, fi=0.0)


# ═════════════════════════ 02 · «Сменят правителя» · портрет Нострадамуса 1666 ═════════════════════════
@scene("02")
def s02(t, dur):
    c_sm = cue("02", "Сменят правителя")
    vw = n.view_at(t, [(0, "both"), (0.0, "v26")])
    marks = [("v26_3a", C.seg(t, max(0.0, c_sm - 0.1), c_sm + 0.5))]
    img = n.scan_panel(n.P85, vw, t, dur, marks, title="Издание 1557 · Утрехт", sub="Центурия V · страница 85",
                       fly=(12.0, 2.75, 10.0, 2.70))
    # герой фильма проявляется за страницей (портрет 1666) — слева, где свободно
    lays = [n.portret("nostr1666", C.seg(t, 0.1, 0.9), t, cx=W * 0.115, cy=H * 0.55, h=560, ang=-2.0),
            n.plate("«СМЕНЯТ ПРАВИТЕЛЯ»", C.seg(t, c_sm, c_sm + 0.5), W * 0.66, H * 0.86, px=60, sub="катрен XXVI · строка 3"),
            C.caption(*CAP85, k=1.0)]
    return fin(lays_over(img, lays), t, dur)


# ═════════════════════════ 03 · «Огнём и оружием… из Персии занять Трапезунд» · карта Чёрного моря ═════════════════════════
@scene("03")
def s03(t, dur):
    c_more = cue("03", "недалеко от Чёрного моря")
    c_pers = cue("03", "придут из Персии")
    c_trap = cue("03", "Трапезунд")
    vw = n.view_at(t, [(0, "v26"), (0.0, "v27")])
    marks = [("v27_1", C.seg(t, 0.0, 0.6)), ("marnegro", C.seg(t, c_more, c_more + 0.5)),
             ("perse", C.seg(t, c_pers, c_pers + 0.4)), ("trebisonde", C.seg(t, c_trap, c_trap + 0.5))]
    page = n.scan_panel(n.P85, vw, t, dur, marks, title="Издание 1557 · Утрехт", sub="Центурия V · страница 85",
                        fly=(10.0, 2.70, 7.0, 2.66))
    page = lays_over(page, [n.portret("nostr1666", 1.0, t, cx=W * 0.115, cy=H * 0.55, h=560, ang=-2.0, a=1 - C.seg(t, c_more - 0.6, c_more)),
                            C.caption(*CAP85, k=1.0)])
    # карта: Чёрное море, Трапезунд кольцом, стрелка из Ирана
    tm = t - (c_more - 0.3)
    km = C.seg(t, c_more - 0.3, c_more + 0.6)
    if km <= 0:
        return fin(page, t, dur)
    base = n.map_base(n.BSEA, "Turkey", "bsea")
    mp = C.kb(base, C.clamp(tm / max(dur - c_more + 0.3, 0.1)), 0.05, 0.62, 0.45)
    mp = k.light_sweep(mp, t, W * 0.3, W * 0.62, C.clamp(tm / 3.0), dark=0.45)
    kir = C.seg(t, c_pers, c_pers + 0.7)
    ktr = C.seg(t, c_trap, c_trap + 0.6)
    lays = [k.country_layer(n.BSEA, ["Iran"], kir, color=C.RED, fill_a=60, key="iran"),
            n.sea_label("Чёрное море", C.seg(t, c_more, c_more + 0.6), *n.BSEA.xy(34.0, 43.3)),
            n.country_label("Иран", kir, *n.BSEA.xy(50.5, 34.6), px=34),
            n.country_label("Турция", C.seg(t, c_more + 0.3, c_more + 0.9), *n.BSEA.xy(35.0, 38.6), px=30),
            K.line_layer(n.IRAN_TRABZON, C.seg(t, c_pers + 0.2, c_trap + 0.4), okno=n.BSEA, color=C.RED, width=5, dash=(22, 14)),
            k.pulse(n.BSEA, "Трабзон", t, ktr),
            K.city_layer(["Трабзон"], ktr, okno=n.BSEA, px=34, side={"Трабзон": "r"}, color=C.WHITE),
            word("ТРАПЕЗУНД = ТРАБЗОН", C.seg(t, c_trap + 0.3, c_trap + 0.9), H * 0.86, 56, "head", C.WHITE, 0.1, rise=16),
            n.metka("текст", "издание 1557 · стр. 85", C.seg(t, c_more + 0.2, c_more + 0.8)),
            n.karta_uslovna(km)]
    mp = lays_over(mp, lays)
    return fin(xfade(page, mp, km), t, dur)


# ═════════════════════════ 04 · «Имён нет. Года нет…» · 2026 / 2027 · Шольверон · Путин ═════════════════════════
@scene("04")
def s04(t, dur):
    c_no = cue("04", "Но в две тысячи")
    c_per = cue("04", "Первую на двадцать")
    c_vt = cue("04", "Вторую на двадцать")
    c_naz = cue("04", "И назвал")
    c_put = cue("04", "России Путина")
    vw = n.view_at(t, [(0, "both")])
    marks = [("v26_head", C.seg(t, c_per, c_per + 0.5)), ("v27_head", C.seg(t, c_vt, c_vt + 0.5))]
    # подлёт справа (чередование с первой сценой)
    img = n.scan_panel(n.P85, vw, t, dur, marks, title="Издание 1557 · Утрехт", sub="Центурия V · страница 85",
                       fly=(-16.0, 2.95, -6.0, 2.66))
    k_nf = C.seg(t, 0.4, 1.0) * (1 - C.seg(t, c_no - 0.4, c_no))
    lays = [label("ИМЁН НЕТ · ГОДА НЕТ · СТРАНЫ НЕТ", k_nf, H * 0.14, 34, C.GREY_L, track=0.5),
            n.metka("толкование", "Л. Шольверон · astrologie-mondiale.com · 4.08.2026", C.seg(t, c_no, c_no + 0.6)),
            n.plate("2026", C.seg(t, c_per, c_per + 0.5), W * 0.105, H * 0.36, px=110, sub="катрен XXVI"),
            n.plate("2027", C.seg(t, c_vt, c_vt + 0.5), W * 0.105, H * 0.62, px=110, sub="катрен XXVII"),
            n.portret("putin", C.seg(t, c_naz, c_naz + 0.8), t, cx=W * 0.875, cy=H * 0.54, h=560, ang=1.5),
            label("«ЧЬЯ ЭТО МОЖЕТ БЫТЬ ПОБЕДА»", C.seg(t, c_put, c_put + 0.5), H * 0.90, 30, C.GREY_L, x=W * 0.875, track=0.4),
            C.caption(*CAP85, k=1.0)]
    return fin(lays_over(img, lays), t, dur)


# ═════════════════════════ 05 · клякса · «nai…re» ═════════════════════════
@scene("05")
def s05(t, dur):
    c_zal = cue("05", "залито чернильной")
    c_vid = cue("05", "Видны только")
    c_izd = cue("05", "Издатели читают")
    c_sm = cue("05", "От этого меняется")
    vw = n.view_at(t, [(0, "v26_3"), (c_zal - 0.6, "blot")])
    marks = [("v26_3", C.seg(t, 0.0, 0.7) * (1 - C.seg(t, c_zal, c_zal + 0.5)))]
    img = n.scan_panel(n.P85, vw, t, dur, marks, pulse=("blot", C.seg(t, c_zal, c_zal + 0.6)),
                       title="Издание 1557 · Утрехт", sub="Центурия V · страница 85 · строка 3",
                       fly=(-6.0, 2.66, -2.0, 2.62))
    kv = C.seg(t, c_vid, c_vid + 0.6)
    lays = [n.plate("NAI", kv, W * 0.30, H * 0.17, px=84, sub="начало читается"),
            n.plate("RE", C.seg(t, c_vid + 0.4, c_vid + 1.0), W * 0.70, H * 0.17, px=84, sub="конец читается"),
            word("?", C.seg(t, c_izd, c_izd + 0.5), H * 0.56 + 60, 180, "head", C.RED, 0.0, rise=20),
            label("ИЗДАТЕЛИ ЧИТАЮТ ПО-РАЗНОМУ", C.seg(t, c_izd + 0.2, c_izd + 0.8), H * 0.90, 34, C.GREY_L, track=0.5),
            n.metka("текст", "издание 1557 · стр. 85", C.seg(t, c_sm, c_sm + 0.5)),
            C.caption(*CAP85, k=1.0)]
    return fin(lays_over(img, lays), t, dur)


# ═════════════════════════ 06 · стена карточек · ВЛАСТЬ · ВОЙНА · ДЕНЬГИ · титр фильма ═════════════════════════
@scene("06")
def s06(t, dur):
    c_sobr = cue("06", "Мы собрали")
    c_kto = cue("06", "Кто, когда")
    c_vl = cue("06", "Про власть")
    c_vo = cue("06", "Про войну")
    c_de = cue("06", "Про деньги")
    c_met = cue("06", "У каждой версии")
    c_tx = cue("06", "текст, толкование")
    c_resh = cue("06", "Решать вам")
    wall = C.kb(k.wall(5), t / max(dur, 0.1), 0.04, 0.5, 0.45)
    wall = fx.lampa(wall, W * 0.5 + 200 * math.sin(t * 0.4), -200, r=1500, dark=0.35, cone=0.7)
    order = [1, 3, 6, 4, 7, 2, 5]
    ks = {}
    for i, nn in enumerate(order):
        t0 = c_sobr - 0.2 + i * 0.42
        ks[nn] = C.seg(t, t0, t0 + 0.7)
    k_dim = C.seg(t, c_resh - 1.2, c_resh - 0.4)
    img = C.over(wall, n.wall_layer(ks, t)).convert("RGB")
    k_lab = C.seg(t, c_vl - 0.2, c_vl + 0.4)
    img = n.shade(img, max(0.55 * k_dim, 0.30 * k_lab))
    lays = []
    lays += n.yarlyk("ВЛАСТЬ", C.seg(t, c_vl, c_vl + 0.5) * (1 - k_dim), W * 0.22, H * 0.56)
    lays += n.yarlyk("ВОЙНА", C.seg(t, c_vo, c_vo + 0.5) * (1 - k_dim), W * 0.50, H * 0.56)
    lays += n.yarlyk("ДЕНЬГИ", C.seg(t, c_de, c_de + 0.5) * (1 - k_dim), W * 0.78, H * 0.56)
    km = C.seg(t, c_met, c_met + 0.5) * (1 - k_dim)
    kt = C.seg(t, c_tx, c_tx + 1.2)
    lays += [n.metka("текст", "что написано", km * C.clamp(kt * 3), x=W * 0.38, y=H * 0.72),
             n.metka("толкование", "кто и когда увидел", km * C.clamp(kt * 3 - 1), x=W * 0.64, y=H * 0.72),
             n.metka("слух", "передают", km * C.clamp(kt * 3 - 2), x=W * 0.86, y=H * 0.72)]
    lays += n.titr(["БУДУЩЕЕ ПУТИНА И РОССИИ 2027", "ВСЕ ВЕРСИИ ПРЕДСКАЗАНИЙ НОСТРАДАМУСА"], k_dim, y=H * 0.46, px=(100, 50))
    lays.append(label("РЕШАТЬ ВАМ", C.seg(t, c_resh, c_resh + 0.5), H * 0.74, 40, C.WHITE, track=0.6))
    return fin(lays_over(img, lays), t, dur, vig=0.35, fo=0.5)


# ═════════════════════════ 07 · титр «ВЛАСТЬ И ЧЁРНОЕ МОРЕ» · V.26 построчно · перевод ═════════════════════════
PEREVOD26 = [("Народ, названный рабским", "«Народ, названный рабским, воинской удачей поднимется высоко."),
             ("Сменят правителя", "Сменят правителя."),
             ("Войско, собранное", "Войско, собранное в горах, перейдёт море»."),]


@scene("07")
def s07(t, dur):
    c_pyat = cue("07", "Пятая центурия")
    c_per = cue("07", "Перевод наш")
    c_l1 = cue("07", "Народ, названный")
    c_l1b = cue("07", "воинской удачей")
    c_l3 = cue("07", "Сменят правителя")
    c_l4 = cue("07", "Войско, собранное")
    t_map = max(2.6, c_pyat - 0.3)      # титр над картой до «Пятая центурия»

    def a_titr(tt, d):
        base = n.map_base(n.BSEA, "Turkey", "bsea")
        mp = C.kb(base, tt / max(d, 0.1), 0.06, 0.58, 0.42)
        mp = k.light_sweep(mp, tt, W * 0.7, W * 0.35, C.clamp(tt / d), dark=0.5)
        lays = [k.pulse(n.BSEA, "Трабзон", tt, 0.6), n.sea_label("Чёрное море", 1.0, *n.BSEA.xy(34.0, 43.3)),
                label("ЭПИЗОД ПЕРВЫЙ", C.seg(tt, 0.1, 0.6), H * 0.40, 30, C.GREY_L, track=0.6),
                word("ВЛАСТЬ И ЧЁРНОЕ МОРЕ", C.seg(tt, 0.3, 0.9), H * 0.52, 110, "head", C.WHITE, 0.08, rise=30),
                red_line(C.seg(tt, 0.8, 1.4), W / 2 - 80, W / 2 + 80, H * 0.52 + 22, 5), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.35), lays)

    def b_page(tt, d):
        vw = n.view_at(tt, [(0, "v26")])
        marks = [("v26_1", C.seg(t, c_l1, c_l1 + 0.6)), ("v26_2", C.seg(t, c_l1b, c_l1b + 0.6)),
                 ("v26_3a", C.seg(t, c_l3, c_l3 + 0.5)), ("v26_4", C.seg(t, c_l4, c_l4 + 0.6))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title="Издание 1557 · Утрехт", sub="Центурия V · катрен XXVI",
                           fly=(24.0, 3.3, 9.0, 2.66), k_in=C.seg(tt, 0.0, 0.7))
        lays = [n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.4, 1.0)),
                label("ЦЕНТУРИЯ V · КАТРЕН XXVI", C.seg(tt, 0.2, 0.8), H * 0.12, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.5)]
        import m as _m
        img = _m.bottom_shade(img, 260, 0.55)
        # перевод: строка печатается, когда её читает диктор; предыдущая уходит
        cs = [c_l1, c_l3, c_l4]
        for i, (wds, line) in enumerate(PEREVOD26):
            c0 = cs[i]
            c1 = cs[i + 1] if i + 1 < len(cs) else dur + 1
            kk = C.seg(t, c0, c0 + 1.4) * (1 - C.seg(t, c1 - 0.25, c1))
            if kk > 0:
                lays += n.perevod(line, kk, t, y=H - 96, px=46, head="ПЕРЕВОД НАШ, ДОСЛОВНЫЙ" if i == 0 else "")
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, a_titr), (t_map, b_page)], dur)
    return fin(fn(tt, d), t, dur, vig=0.25)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""НОСТРАДАМУС 2027 — сцены 01–07: эпизод 0 «Холодный старт» и начало эпизода 1 «Власть и Чёрное море».
Первая минута на утверждение (0:00–1:12). ВЕРСИЯ 2 — его слово 05.12: «надо больше динамики… иллюстрации этого года,
рыцари, завоеватели»; правило п.10 ПРАВИЛ-ВИДЕОРЯДА: первая минута — бешеная динамика, картинка меняется каждые 1–2 с,
на каждом стыке удар (вспышка + толчок камеры) и звук (zvuk_events.py).

Правила видеоряда проекта «ПРОРОЧЕСТВА»: каждая сцена стоит на картинке, движение в каждой секунде, страница —
в объёмном контейнере, фамилия = портрет, место = карта, метка версии плашкой поверх. Подписи честные:
картины и гравюры XVI века подписаны автором и годом — это иллюстрации эпохи, не «кадры 1557 года».
"""
import math
import os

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
T85 = "Издание 1557 · Утрехт"
S85 = "Центурия V · страница 85"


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


def push(img, t, dur, z=0.04, cx=W / 2, cy=H / 2):
    """непрерывный наезд на готовый кадр (движение в каждой секунде даже поверх статичной картинки)"""
    return V.zoom_at(img, 1.0 + z * C.clamp(t / max(dur, 0.1)), cx, cy)


# ═════════════════════════ 01 · 1557: всадник · ландскнехты · битва · печатня → скан в 3D ═════════════════════════
@scene("01")
def s01(t, dur):
    c_kniga = cue("01", "Книга пророчеств")
    c_str = cue("01", "Страница восемьдесят")
    c_dve = cue("01", "Две строфы")
    t_pech = c_kniga - 0.1                      # «Книга» — печатня
    t_page = c_kniga + 0.85                     # книга раскрыта — страница влетает в 3D
    # четыре удара картин эпохи под «тысяча пятьсот пятьдесят седьмой год», пятый — печатня под «Книга пророчеств»
    cuts = [(0.0, lambda tt, d: n.epoha("karl5_titian.jpg", tt, d, zoom=0.30, cx=0.42, cy=0.30)),
            (0.75, lambda tt, d: n.epoha("landsknecht.jpg", tt, d, zoom=0.16, cx=0.25, cy=0.5, pan=0.45)),
            (1.5, lambda tt, d: n.epoha("marciano_vasari.jpg", tt, d, zoom=0.26, cx=0.55, cy=0.55)),
            (t_pech, lambda tt, d: n.epoha("pechat_stradanus.jpg", tt, d, zoom=0.24, cx=0.30, cy=0.45, pan=0.3))]

    def page(tt, d):
        vw = n.view_at(tt, [(0, "both")])
        marks = [("v26_head", C.seg(t, c_dve, c_dve + 0.5)), ("v27_head", C.seg(t, c_dve + 0.3, c_dve + 0.8))]
        return n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub=S85, fly=(30.0, 3.8, 12.0, 2.75), k_in=C.seg(tt, 0.0, 0.45))

    fn, tt, d = shots(t, cuts + [(t_page, page)], dur)
    img = n.hit(fn(tt, d), tt, a=0.5 if t < t_page else 0.7)
    big = C.seg(t, 0.45, 0.8) * (1 - C.seg(t, t_pech - 0.3, t_pech))          # год крупно по центру, пока идут всадники
    lays = [n.plate("1557", big, W * 0.5, H * 0.5, px=220, sub="год издания", rise=0) if big > 0 else None,
            n.plate("1557", C.seg(t, t_pech - 0.1, t_pech + 0.3), W * 0.11, H * 0.30, px=110, sub="год издания"),
            C.caption(*CAP85, k=C.seg(t, t_page + 0.3, t_page + 0.8)),
            n.plate("85", C.seg(t, c_str, c_str + 0.4), W * 0.11, H * 0.52, px=90, sub="страница")]
    return fin(lays_over(img, lays), t, dur, fi=0.0)


# ═════════════════════════ 02 · «Сменят правителя» · портрет Нострадамуса 1666 влетает ═════════════════════════
@scene("02")
def s02(t, dur):
    c_sm = cue("02", "Сменят правителя")
    vw = n.view_at(t, [(0, "both"), (0.0, "v26")])
    marks = [("v26_3a", C.seg(t, max(0.0, c_sm - 0.1), c_sm + 0.4))]
    img = n.scan_panel(n.P85, vw, t, dur, marks, title=T85, sub=S85, fly=(12.0, 2.75, 9.5, 2.68))
    img = n.hit(img, t - c_sm, d=0.14, a=0.35, jolt=0.03)
    lays = [n.portret("nostr1666", C.seg(t, 0.0, 0.5), t, cx=W * 0.89, cy=H * 0.54, h=520, ang=2.0, rise=140),
            n.plate("«СМЕНЯТ ПРАВИТЕЛЯ»", C.seg(t, c_sm, c_sm + 0.4), W * 0.5, H * 0.925, px=56, sub="катрен XXVI · строка 3"),
            C.caption(*CAP85, k=1.0)]
    return fin(lays_over(img, lays), t, dur)


# ═════════════════════════ 03 · «Огнём и оружием» — Лепанто, Чалдыран · карта Чёрного моря · Персия ═════════════════════════
@scene("03")
def s03(t, dur):
    c_ogn = cue("03", "Огнём и оружием")
    c_more = cue("03", "недалеко от Чёрного моря")
    c_pers = cue("03", "придут из Персии")
    c_trap = cue("03", "Трапезунд")
    t_ogn = max(0.5, c_ogn)
    t_chal = t_ogn + 0.8
    t_map = c_more - 0.2

    def page(tt, d):
        vw = n.view_at(tt, [(0, "v26"), (0.0, "v27")])
        marks = [("v27_1", C.seg(tt, 0.0, 0.45))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub=S85, fly=(9.5, 2.68, 7.0, 2.64))
        return lays_over(img, [n.portret("nostr1666", 1.0, t, cx=W * 0.89, cy=H * 0.54, h=520, ang=2.0, a=1 - C.seg(tt, d - 0.3, d)),
                               C.caption(*CAP85, k=1.0)])

    def karta(tt, d):
        base = n.map_base(n.BSEA, "Turkey", "bsea")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.07, 0.62, 0.45)
        mp = k.light_sweep(mp, tt, W * 0.3, W * 0.62, C.clamp(tt / 2.0), dark=0.45)
        kir = C.seg(t, c_pers, c_pers + 0.6)
        ktr = C.seg(t, c_trap, c_trap + 0.5)
        lays = [k.country_layer(n.BSEA, ["Iran"], kir, color=C.RED, fill_a=60, key="iran"),
                n.sea_label("Чёрное море", C.seg(tt, 0.1, 0.6), *n.BSEA.xy(34.0, 43.3)),
                n.country_label("Иран", kir, *n.BSEA.xy(50.5, 34.6), px=34),
                n.country_label("Турция", C.seg(tt, 0.3, 0.8), *n.BSEA.xy(35.0, 38.6), px=30),
                K.line_layer(n.IRAN_TRABZON, C.seg(t, c_pers + 0.2, c_trap + 0.3), okno=n.BSEA, color=C.RED, width=5, dash=(22, 14)),
                k.pulse(n.BSEA, "Трабзон", t, ktr),
                K.city_layer(["Трабзон"], ktr, okno=n.BSEA, px=34, side={"Трабзон": "r"}, color=C.WHITE),
                # «из Персии» — персидская миниатюра карточкой над Ираном
                n.epoha_card("persia_gayumars.jpg", C.seg(t, c_pers, c_pers + 0.5) * (1 - C.seg(t, c_trap + 0.6, c_trap + 0.9)), t,
                             cx=W * 0.80, cy=H * 0.62, w=330, rot=-3.0, rise=90),
                word("ТРАПЕЗУНД = ТРАБЗОН", C.seg(t, c_trap + 0.25, c_trap + 0.7), H * 0.86, 56, "head", C.WHITE, 0.1, rise=16),
                n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.2, 0.7)),
                n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    cuts = [(0.0, page),
            (t_ogn, lambda tt, d: n.epoha("lepanto_1571.jpg", tt, d, zoom=0.30, cx=0.45, cy=0.55)),
            (t_chal, lambda tt, d: n.epoha("chaldiran_1525.jpg", tt, d, zoom=0.22, cx=0.35, cy=0.45, pan=0.35)),
            (t_map, karta)]
    fn, tt, d = shots(t, cuts, dur)
    img = fn(tt, d)
    if t >= t_ogn:
        img = n.hit(img, tt, a=0.6 if t < t_map else 0.4)
    return fin(img, t, dur)


# ═════════════════════════ 04 · ИМЁН НЕТ · ГОДА НЕТ · СТРАНЫ НЕТ · Франция · 2026 / 2027 · Путин ═════════════════════════
@scene("04")
def s04(t, dur):
    c_imen = cue("04", "Имён нет")
    c_goda = cue("04", "Года нет")
    c_stra = cue("04", "Страны нет")
    c_no = cue("04", "Но в две тысячи")
    c_fr = cue("04", "французский толкователь")
    c_rass = cue("04", "расставил эти строфы")
    c_god = cue("04", "по годам")
    c_per = cue("04", "Первую на двадцать")
    c_vt = cue("04", "Вторую на двадцать")
    c_naz = cue("04", "И назвал")
    c_put = cue("04", "России Путина")
    t_fr = c_fr - 0.1
    t_back = c_rass - 0.1

    def page_a(tt, d):
        vw = n.view_at(tt, [(0, "both")])
        img = n.scan_panel(n.P85, vw, tt, d, [], title=T85, sub=S85, fly=(-20.0, 3.4, -9.0, 2.80), k_in=C.seg(tt, 0.0, 0.4))
        # три удара слов, остаются столбиком до «Но в две тысячи…»; под ними страница темнеет, чтобы белое читалось
        gone = 1 - C.seg(t, c_no - 0.3, c_no)
        img = n.shade(img, 0.62 * C.seg(t, c_imen, c_imen + 0.25) * gone)
        lays = [n.slam("ИМЁН НЕТ", C.seg(t, c_imen, c_imen + 0.3) * gone, H * 0.36, 120),
                n.slam("ГОДА НЕТ", C.seg(t, c_goda, c_goda + 0.3) * gone, H * 0.52, 120),
                n.slam("СТРАНЫ НЕТ", C.seg(t, c_stra, c_stra + 0.3) * gone, H * 0.68, 120),
                red_line(C.seg(t, c_stra + 0.2, c_stra + 0.6) * gone, W / 2 - 120, W / 2 + 120, H * 0.68 + 24, 5),
                n.plate("2026", C.seg(t, c_no + 0.9, c_no + 1.3), W * 0.5, H * 0.5, px=220, sub="год толкования", rise=0),
                C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    def francia(tt, d):
        base = n.map_base(n.FRA, "France", "fra")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.10, 0.40, 0.55)
        mp = k.light_sweep(mp, tt, W * 0.2, W * 0.5, C.clamp(tt / 1.2), dark=0.45)
        kf = C.seg(tt, 0.0, 0.5)
        lays = [k.country_layer(n.FRA, ["France"], kf, color=C.RED, fill_a=70, key="fra"),
                n.country_label("Франция", kf, *n.FRA.xy(2.2, 47.0), px=40),
                k.pulse(n.FRA, "Париж", t, C.seg(tt, 0.3, 0.8)),
                K.city_layer(["Париж"], C.seg(tt, 0.3, 0.8), okno=n.FRA, px=30, side={"Париж": "r"}, color=C.WHITE),
                n.metka("толкование", "Л. Шольверон · astrologie-mondiale.com · 4.08.2026", C.seg(tt, 0.2, 0.7)),
                label("ФРАНЦУЗСКИЙ ТОЛКОВАТЕЛЬ · 2026", C.seg(tt, 0.4, 0.9), H * 0.88, 36, C.WHITE, track=0.5),
                n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def page_b(tt, d):
        vw = n.view_at(tt, [(0, "both")])
        marks = [("v26_head", max(C.seg(t, c_rass, c_rass + 0.4) * (1 - C.seg(t, c_god + 0.6, c_god + 0.9)), C.seg(t, c_per, c_per + 0.4))),
                 ("v27_head", max(C.seg(t, c_rass + 0.25, c_rass + 0.65) * (1 - C.seg(t, c_god + 0.6, c_god + 0.9)), C.seg(t, c_vt, c_vt + 0.4)))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub=S85 + " · по годам", fly=(-9.0, 2.80, -4.0, 2.60), k_in=C.seg(tt, 0.0, 0.35))
        ksil = C.seg(t, c_naz, c_naz + 0.5) * (1 - C.seg(t, c_put - 0.1, c_put + 0.2))
        kpg = C.seg(t, c_god, c_god + 0.3) * (1 - C.seg(t, c_per - 0.3, c_per))
        img = n.shade(img, 0.55 * kpg)
        lays = [n.slam("ПО ГОДАМ", kpg, H * 0.52, 130),n.plate("2026", C.seg(t, c_per, c_per + 0.4), W * 0.105, H * 0.36, px=110, sub="катрен XXVI"),
                n.plate("2027", C.seg(t, c_vt, c_vt + 0.4), W * 0.105, H * 0.62, px=110, sub="катрен XXVII"),
                n.siluet_q(ksil, W * 0.905, H * 0.52, h=420),
                label("ЧЬЯ ПОБЕДА?", ksil, H * 0.84, 34, C.GREY_L, x=W * 0.905, track=0.5),
                n.portret("putin", C.seg(t, c_put, c_put + 0.5), t, cx=W * 0.905, cy=H * 0.54, h=470, ang=1.5, rise=120),
                label("«ЧЬЯ ЭТО МОЖЕТ БЫТЬ ПОБЕДА»", C.seg(t, c_put + 0.3, c_put + 0.7), H * 0.90, 26, C.GREY_L, x=W * 0.905, track=0.4),
                n.metka("толкование", "Л. Шольверон · 2026", C.seg(tt, 0.1, 0.5)),
                C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, page_a), (t_fr, francia), (t_back, page_b)], dur)
    img = fn(tt, d)
    for c, a in ((c_imen, 0.4), (c_goda, 0.4), (c_stra, 0.5), (t_fr, 0.6), (t_back, 0.5), (c_god, 0.35), (c_per, 0.3), (c_vt, 0.3), (c_put, 0.6)):
        img = n.hit(img, t - c, a=a, jolt=0.035)
    return fin(img, t, dur)


# ═════════════════════════ 05 · ДЕТАЛЬ · клякса · «nai…re» · три «?» · строка рвётся ═════════════════════════
@scene("05")
def s05(t, dur):
    c_det = cue("05", "И деталь")
    c_perv = cue("05", "В первой строфе")
    c_zal = cue("05", "залито чернильной")
    c_vid = cue("05", "Видны только")
    c_izd = cue("05", "Издатели читают")
    c_sm = cue("05", "От этого меняется")
    vw = n.view_at(t, [(0, "v26_3"), (c_zal - 0.7, "blot")])
    marks = [("v26_3", C.seg(t, c_perv, c_perv + 0.5) * (1 - C.seg(t, c_zal, c_zal + 0.4)))]
    img = n.scan_panel(n.P85, vw, t, dur, marks, pulse=("blot", C.seg(t, c_zal, c_zal + 0.5)),
                       title=T85, sub=S85 + " · строка 3", fly=(-4.0, 2.60, -1.0, 2.56))
    # «смысл строки меняется» — кадр рвётся помехой двумя короткими импульсами
    g = max(C.seg(t, c_izd, c_izd + 0.12) * (1 - C.seg(t, c_izd + 0.12, c_izd + 0.3)),
            C.seg(t, c_sm, c_sm + 0.15) * (1 - C.seg(t, c_sm + 0.15, c_sm + 0.45)))
    if g > 0:
        img = fx.glitch(img, 0.8 * g, seed=int(t * 7) % 9 + 1)
    kdet = C.seg(t, c_det, c_det + 0.3) * (1 - C.seg(t, c_perv - 0.1, c_perv + 0.2))
    img = n.shade(img, 0.6 * kdet)
    for c, a in ((c_det, 0.5), (c_zal, 0.6), (c_vid, 0.3), (c_izd, 0.4)):
        img = n.hit(img, t - c, a=a, jolt=0.04)
    kv = C.seg(t, c_vid, c_vid + 0.4)
    kq = C.seg(t, c_izd, c_izd + 0.9)
    lays = [n.slam("ДЕТАЛЬ", kdet, H * 0.5, 150),
            n.plate("NAI", kv, W * 0.70, H * 0.15, px=84, sub="начало читается"),
            n.plate("RE", C.seg(t, c_vid + 0.3, c_vid + 0.7), W * 0.88, H * 0.15, px=84, sub="конец читается"),
            word("?", C.clamp(kq * 3), H * 0.56 + 60, 180, "head", C.RED, 0.0, rise=20),
            word("?", C.clamp(kq * 3 - 1), H * 0.40, 120, "head", C.RED, 0.0, x=W * 0.28, rise=20),
            word("?", C.clamp(kq * 3 - 2), H * 0.78, 120, "head", C.RED, 0.0, x=W * 0.74, rise=20),
            label("ИЗДАТЕЛИ ЧИТАЮТ ПО-РАЗНОМУ", C.seg(t, c_izd + 0.2, c_izd + 0.7), H * 0.90, 34, C.GREY_L, track=0.5),
            n.metka("текст", "издание 1557 · стр. 85", C.seg(t, c_sm, c_sm + 0.4)),
            C.caption(*CAP85, k=1.0)]
    return fin(lays_over(img, lays), t, dur)


# ═════════════════════════ 06 · стена карточек · ВЛАСТЬ · ВОЙНА · ДЕНЬГИ · титр фильма ═════════════════════════
@scene("06")
def s06(t, dur):
    c_odna = cue("06", "Это одна версия")
    c_sobr = cue("06", "Мы собрали")
    c_vl = cue("06", "Про власть")
    c_vo = cue("06", "Про войну")
    c_de = cue("06", "Про деньги")
    c_met = cue("06", "У каждой версии")
    c_tx = cue("06", "текст, толкование")
    c_resh = cue("06", "Решать вам")
    wall = C.kb(k.wall(5), t / max(dur, 0.1), 0.06, 0.5, 0.45)
    wall = fx.lampa(wall, W * 0.5 + 420 * math.sin(t * 1.1), -200, r=1500, dark=0.35, cone=0.7)
    order = [1, 3, 6, 4, 7, 2, 5]
    ks = {}
    t0s = []
    for i, nn in enumerate(order):
        t0 = c_sobr - 0.2 + i * 0.30
        if i == 0:                      # «одна версия» — первая карточка (скан 1557) висит с самого начала, слово-удар рядом
            ks[nn] = 1.0
            continue
        t0s.append(t0)
        ks[nn] = C.seg(t, t0, t0 + 0.5)
    k_dim = C.seg(t, c_resh - 1.2, c_resh - 0.4)
    img = C.over(wall, n.wall_layer(ks, t)).convert("RGB")
    # камера дёргается к каждому ярлыку: наезд на треть стены
    for c, cx in ((c_vl, W * 0.22), (c_vo, W * 0.50), (c_de, W * 0.78)):
        u = C.seg(t, c, c + 0.35)
        if 0 < u < 1:
            img = V.zoom_at(img, 1.0 + 0.10 * (1 - u), cx, H * 0.56)
    k_lab = C.seg(t, c_vl - 0.2, c_vl + 0.4)
    img = n.shade(img, max(0.55 * k_dim, 0.30 * k_lab))
    for c in t0s + [c_vl, c_vo, c_de]:
        img = n.hit(img, t - c, d=0.12, a=0.25 if c in t0s else 0.5, jolt=0.02 if c in t0s else 0.04)
    lays = [n.slam("ОДНА ВЕРСИЯ", C.seg(t, c_odna, c_odna + 0.3) * (1 - C.seg(t, c_sobr - 0.2, c_sobr)), H * 0.5, 130, x=W * 0.62)]
    lays += n.yarlyk("ВЛАСТЬ", C.seg(t, c_vl, c_vl + 0.35) * (1 - k_dim), W * 0.22, H * 0.56)
    lays += n.yarlyk("ВОЙНА", C.seg(t, c_vo, c_vo + 0.35) * (1 - k_dim), W * 0.50, H * 0.56)
    lays += n.yarlyk("ДЕНЬГИ", C.seg(t, c_de, c_de + 0.35) * (1 - k_dim), W * 0.78, H * 0.56)
    km = C.seg(t, c_met, c_met + 0.4) * (1 - k_dim)
    kt = C.seg(t, c_tx, c_tx + 1.2)
    lays += [n.metka("текст", "что написано", km * C.clamp(kt * 3), x=W * 0.38, y=H * 0.72),
             n.metka("толкование", "кто и когда увидел", km * C.clamp(kt * 3 - 1), x=W * 0.64, y=H * 0.72),
             n.metka("слух", "передают", km * C.clamp(kt * 3 - 2), x=W * 0.86, y=H * 0.72)]
    lays += n.titr(["БУДУЩЕЕ ПУТИНА И РОССИИ 2027", "ВСЕ ВЕРСИИ ПРЕДСКАЗАНИЙ НОСТРАДАМУСА"], k_dim, y=H * 0.46, px=(100, 50))
    lays.append(label("РЕШАТЬ ВАМ", C.seg(t, c_resh, c_resh + 0.4), H * 0.74, 40, C.WHITE, track=0.6))
    out = lays_over(img, lays)
    if k_dim > 0:
        out = push(out, t - (c_resh - 1.2), dur - (c_resh - 1.2), z=0.05)
    return fin(out, t, dur, vig=0.35, fo=0.5)


# ═════════════════════════ 07 · титр «ВЛАСТЬ И ЧЁРНОЕ МОРЕ» · V.26 построчно · перевод · картины эпохи карточками ═════════════════════════
PEREVOD26 = [("Народ, названный рабским", "«Народ, названный рабским, воинской удачей поднимется высоко."),
             ("Сменят правителя", "Сменят правителя."),
             ("Войско, собранное", "Войско, собранное в горах, перейдёт море»."),]


@scene("07")
def s07(t, dur):
    c_nach = cue("07", "Начнём с того")
    c_pyat = cue("07", "Пятая центурия")
    c_per = cue("07", "Перевод наш")
    c_l1 = cue("07", "Народ, названный")
    c_l1b = cue("07", "воинской удачей")
    c_l3 = cue("07", "Сменят правителя")
    c_l4 = cue("07", "Войско, собранное")
    c_more = cue("07", "перейдёт море")
    t_map = max(2.4, c_pyat - 0.3)      # титр над картой до «Пятая центурия»

    def a_titr(tt, d):
        base = n.map_base(n.BSEA, "Turkey", "bsea")
        mp = C.kb(base, tt / max(d, 0.1), 0.10, 0.58, 0.42)
        mp = k.light_sweep(mp, tt, W * 0.7, W * 0.35, C.clamp(tt / d), dark=0.5)
        lays = [k.pulse(n.BSEA, "Трабзон", tt, 0.6), n.sea_label("Чёрное море", 1.0, *n.BSEA.xy(34.0, 43.3)),
                label("ЭПИЗОД ПЕРВЫЙ", C.seg(tt, 0.1, 0.5), H * 0.40, 30, C.GREY_L, track=0.6),
                n.slam("ВЛАСТЬ И ЧЁРНОЕ МОРЕ", C.seg(tt, 0.3, 0.7), H * 0.52, 110),
                red_line(C.seg(tt, 0.6, 1.1), W / 2 - 80, W / 2 + 80, H * 0.52 + 22, 5), n.karta_uslovna(1.0)]
        return n.hit(lays_over(n.shade(mp, 0.35), lays), tt - 0.3, a=0.45)

    def b_page(tt, d):
        vw = n.view_at(tt, [(0, "v26")])
        marks = [("v26_1", C.seg(t, c_l1, c_l1 + 0.5)), ("v26_2", C.seg(t, c_l1b, c_l1b + 0.5)),
                 ("v26_3a", C.seg(t, c_l3, c_l3 + 0.4)), ("v26_4", C.seg(t, c_l4, c_l4 + 0.5))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub="Центурия V · катрен XXVI",
                           fly=(26.0, 3.6, 9.0, 2.66), k_in=C.seg(tt, 0.0, 0.5))
        lays = [n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.3, 0.8)),
                label("ЦЕНТУРИЯ V · КАТРЕН XXVI", C.seg(tt, 0.2, 0.7), H * 0.12, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.5)]
        # картины эпохи карточками справа — под строкой, которую читает диктор (подписаны автором и годом)
        cards = [(c_l1b, c_l3, "marciano_vasari.jpg", 2.0), (c_l3, c_l4, "karl5_titian.jpg", -2.5), (c_l4, dur + 2, "lepanto_1571.jpg", 2.0)]
        for a0, a1, nm, rot in cards:
            kk = C.seg(t, a0, a0 + 0.45) * (1 - C.seg(t, a1 - 0.3, a1))
            lays.append(n.epoha_card(nm, kk, t, cx=W * 0.79, cy=H * 0.46, w=600, rot=rot, rise=90))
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
        out = lays_over(img, lays)
        for c in (c_l1b, c_l3, c_l4):
            out = n.hit(out, t - c, a=0.3, jolt=0.03)
        return out

    fn, tt, d = shots(t, [(0.0, a_titr), (t_map, b_page)], dur)
    return fin(fn(tt, d), t, dur, vig=0.25)


# ═══════════════════════════════════════════ ОТРЕЗОК 2 · сцены 08–13 · конец эпизода 1 (07.12) ═══════════════════════════════════════════
# Эталон плотности — первая минута v2 (его слово 07.12): врезка под каждое существительное, удар и звук на каждом стыке.
CAP_SCH = ("astrologie-mondiale.com · Лоран Шольверон", "4 августа 2026", "снимок страницы")
CAP_SKY = ("Sky HISTORY · history.co.uk", "11 октября 2026", "снимок страницы")
CAP_LEP = ("Ле Пеллетье, «Les Oracles de Michel de Nostredame»", "Париж, 1867 · fr.wikisource", "снимок страницы")
UK = K.Okno(lon=(-24.0, 26.0), lat=(42.0, 63.0))
BALK = K.Okno(lon=(8.0, 60.0), lat=(30.0, 50.0))         # Македония · Турция · Иран — «Персия идёт на Македонию»
K.CITIES.update({"Скопье": (21.43, 41.99), "Вашингтон": (-77.04, 38.90), "Лондон": (-0.13, 51.51)})


def bsea_map(tt, d, zoom=0.07, cx=0.62, cy=0.45, sweep=(0.3, 0.62), dark=0.45):
    base = n.map_base(n.BSEA, "Turkey", "bsea")
    mp = C.kb(base, C.clamp(tt / max(d, 0.1)), zoom, cx, cy)
    return k.light_sweep(mp, tt, W * sweep[0], W * sweep[1], C.clamp(tt / 2.0), dark=dark)


def hits(img, t, pairs):
    for c, a in pairs:
        img = n.hit(img, t - c, a=a, jolt=0.035)
    return img


# ═════════════════════════ 08 · катрен XXVII · Лепанто · Чёрное море названо прямо · Трапезунд = Трабзон · Персия = Иран ═════════════════════════
@scene("08")
def s08(t, dur):
    c_sled = cue("08", "Следом катрен")
    c_ogn = cue("08", "Огнём и оружием")
    c_more = cue("08", "недалеко от Чёрного моря")
    c_pers = cue("08", "придут из Персии")
    c_zan = cue("08", "занять Трапезунд")
    c_naz = cue("08", "названо прямо")
    c_trap = cue("08", "Трапезунд сегодня")
    c_tur = cue("08", "Это турецкий")
    c_iran = cue("08", "Персия сегодня")
    t_lep = max(0.4, c_ogn - 0.05)
    t_pg2 = t_lep + 0.75
    t_map1 = c_more + 0.55
    t_pg3 = c_pers - 0.1
    t_map2 = c_zan + 0.7

    def page1(tt, d):
        vw = n.view_at(tt, [(0, "v26"), (0.0, "v27")])
        img = n.scan_panel(n.P85, vw, tt, d, [("v27_head", C.seg(tt, 0.1, 0.5))], title=T85, sub=S85 + " · катрен XXVII",
                           fly=(-24.0, 3.5, -10.0, 2.8), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_sled + 0.1, c_sled + 0.4) * (1 - C.seg(t, t_lep - 0.3, t_lep))
        img = n.shade(img, 0.55 * ks)
        return lays_over(img, [n.slam("КАТРЕН XXVII", ks, H * 0.5, 130), n.plate("27", C.seg(tt, 0.5, 0.9), W * 0.11, H * 0.30, px=110, sub="катрен"),
                               C.caption(*CAP85, k=1.0)])

    def page2(tt, d):
        vw = n.view_at(tt, [(0, "v27")])
        marks = [("v27_1", C.seg(tt, 0.0, 0.4)), ("marnegro", C.seg(t, c_more, c_more + 0.4))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub=S85 + " · катрен XXVII", fly=(-10.0, 2.8, -6.0, 2.66))
        return lays_over(img, [n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.1, 0.5)), C.caption(*CAP85, k=1.0)])

    def map1(tt, d):
        mp = bsea_map(tt, d, cx=0.55, cy=0.42)
        lays = [n.sea_label("Чёрное море", C.seg(tt, 0.05, 0.5), *n.BSEA.xy(34.0, 43.3), px=40),
                n.metka("текст", "«non loing de la marnegro»", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def page3(tt, d):
        vw = n.view_at(tt, [(0, "v27_2x")])
        marks = [("perse", C.seg(t, c_pers + 0.3, c_pers + 0.7)), ("trebisonde", C.seg(t, c_zan, c_zan + 0.4))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub="катрен XXVII · строка 2", fly=(14.0, 2.7, 8.0, 2.6), k_in=C.seg(tt, 0.0, 0.35))
        lays = [n.plate("PERSE", C.seg(t, c_pers + 0.4, c_pers + 0.8), W * 0.22, H * 0.16, px=72, sub="Персия"),
                n.plate("TREBISONDE", C.seg(t, c_zan + 0.1, c_zan + 0.5), W * 0.72, H * 0.16, px=72, sub="Трапезунд"),
                C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    def map2(tt, d):
        mp = bsea_map(tt, d, zoom=0.09, cx=0.6, cy=0.48, sweep=(0.75, 0.4))
        kir = C.seg(tt, 0.0, 0.5)
        knaz = C.seg(t, c_naz, c_naz + 0.3) * (1 - C.seg(t, c_trap - 0.3, c_trap))
        ktr = C.seg(t, c_trap, c_trap + 0.5)
        ktu = C.seg(t, c_tur, c_tur + 0.5)
        kirn = C.seg(t, c_iran, c_iran + 0.5)
        mp = n.shade(mp, 0.5 * knaz)
        lays = [k.country_layer(n.BSEA, ["Iran"], max(kir * 0.6, kirn), color=C.RED, fill_a=70, key="iran"),
                k.country_layer(n.BSEA, ["Turkey"], ktu, color=(232, 170, 70), fill_a=55, key="tur"),
                K.line_layer(n.IRAN_TRABZON, kir, okno=n.BSEA, color=C.RED, width=5, dash=(22, 14)),
                n.sea_label("Чёрное море", 1.0, *n.BSEA.xy(34.0, 43.3)),
                n.epoha_card("persia_gayumars.jpg", C.seg(tt, 0.1, 0.6) * (1 - C.seg(t, c_naz - 0.2, c_naz)), t, cx=W * 0.82, cy=H * 0.60, w=330, rot=-3.0, rise=90),
                n.slam("ЧЁРНОЕ МОРЕ НАЗВАНО ПРЯМО", knaz, H * 0.5, 96),
                k.pulse(n.BSEA, "Трабзон", t, max(ktr, ktu)),
                K.city_layer(["Трабзон"], ktr, okno=n.BSEA, px=36, side={"Трабзон": "r"}, color=C.WHITE),
                word("ТРАПЕЗУНД = ТРАБЗОН", ktr * (1 - C.seg(t, c_tur + 0.6, c_tur + 0.9)), H * 0.86, 60, "head", C.WHITE, 0.1, rise=16),
                n.country_label("Турция", ktu, *n.BSEA.xy(35.0, 38.6), px=36),
                label("ТУРЕЦКИЙ ПОРТ", ktu * (1 - C.seg(t, c_iran, c_iran + 0.3)), H * 0.86, 44, C.WHITE, track=0.5),
                n.country_label("Иран", kirn, *n.BSEA.xy(50.5, 34.6), px=36),
                n.plate("ПЕРСИЯ = ИРАН", kirn, W * 0.5, H * 0.86, px=64, sub="сегодня"),
                n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.3, 0.8)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    cuts = [(0.0, page1),
            (t_lep, lambda tt, d: n.epoha("lepanto_1571.jpg", tt, d, zoom=0.32, cx=0.5, cy=0.5, pan=-0.2)),
            (t_pg2, page2), (t_map1, map1), (t_pg3, page3), (t_map2, map2)]
    fn, tt, d = shots(t, cuts, dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(t_lep, 0.6), (t_pg2, 0.4), (t_map1, 0.5), (t_pg3, 0.4), (c_zan, 0.3), (t_map2, 0.5), (c_naz, 0.5), (c_trap, 0.4), (c_tur, 0.3), (c_iran, 0.5)]), t, dur)


# ═════════════════════════ 09 · ТОЛКОВАНИЕ · 4.08.2026 · Шольверон (силуэт, Франция) · сайт · 2026 / 2027 · новый фронт ═════════════════════════
@scene("09")
def s09(t, dur):
    c_tolk = cue("09", "Теперь толкование")
    c_date = cue("09", "Четвёртое августа")
    c_fr = cue("09", "Француз Лоран")
    c_site = cue("09", "автор сайта")
    c_publ = cue("09", "публикует разбор")
    c_26 = cue("09", "Катрен двадцать шесть")
    c_26b = cue("09", "он относит")
    c_27 = cue("09", "семь к двадцать седьмому")
    c_vtor = cue("09", "Во втором он видит")
    c_front = cue("09", "новый фронт")
    t_fr = c_fr - 0.1
    t_site = c_site - 0.1
    t_pg = c_publ - 0.1
    t_map = c_vtor - 0.1

    def page_a(tt, d):
        vw = n.view_at(tt, [(0, "both")])
        img = n.scan_panel(n.P85, vw, tt, d, [], title=T85, sub=S85, fly=(20.0, 3.3, 10.0, 2.8), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_tolk, c_tolk + 0.3) * (1 - C.seg(t, c_date + 0.6, c_date + 0.9))
        img = n.shade(img, 0.6 * ks)
        lays = [n.slam("ТОЛКОВАНИЕ", ks, H * 0.42, 150, color=(232, 170, 70)),
                n.plate("4.08.2026", C.seg(t, c_date, c_date + 0.4) * (1 - C.seg(t, t_fr - 0.2, t_fr)), W * 0.5, H * 0.62, px=120, sub="дата публикации", rise=0),
                C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    def francia(tt, d):
        base = n.map_base(n.FRA, "France", "fra")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.10, 0.40, 0.55)
        mp = k.light_sweep(mp, tt, W * 0.2, W * 0.5, C.clamp(tt / 1.2), dark=0.45)
        kf = C.seg(tt, 0.0, 0.5)
        lays = [k.country_layer(n.FRA, ["France"], kf, color=C.RED, fill_a=70, key="fra"),
                n.country_label("Франция", kf, *n.FRA.xy(2.2, 47.0), px=40),
                n.siluet_q(C.seg(tt, 0.1, 0.6), W * 0.80, H * 0.50, h=420, name="Лоран Шольверон", name_k=C.seg(tt, 0.4, 0.9)),
                label("ФРАНЦУЗ · АСТРОЛОГ · 2026", C.seg(tt, 0.5, 1.0), H * 0.86, 40, C.WHITE, track=0.5),
                n.metka("толкование", "Л. Шольверон · 4.08.2026", C.seg(tt, 0.2, 0.7)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def site(tt, d):
        fc = k.shot_img("shot_scholveron-4-08-2026.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "astrologie-mondiale.com", "4 августа 2026", fly=(-22.0, 3.2, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.epoha_card("karta_1570.jpg", C.seg(tt, 0.5, 1.0), t, cx=W * 0.18, cy=H * 0.62, w=420, rot=3.0, rise=80),
                n.metka("толкование", "Л. Шольверон · astrologie-mondiale.com", C.seg(tt, 0.2, 0.6)),
                C.caption(*CAP_SCH, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def page_b(tt, d):
        vw = n.view_at(tt, [(0, "both")])
        marks = [("v26_head", C.seg(t, c_26, c_26 + 0.4)), ("v27_head", C.seg(t, c_27, c_27 + 0.4))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub=S85 + " · по годам", fly=(-9.0, 2.8, -4.0, 2.6), k_in=C.seg(tt, 0.0, 0.35))
        k26 = C.seg(t, c_26b, c_26b + 0.4)
        k27 = C.seg(t, c_27 + 0.3, c_27 + 0.7)
        lays = [n.plate("2026", k26, W * 0.105, H * 0.36, px=110, sub="катрен XXVI"),
                n.plate("2027", k27, W * 0.105, H * 0.62, px=110, sub="катрен XXVII"),
                n.metka("толкование", "Л. Шольверон · 2026", C.seg(tt, 0.1, 0.5)), C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    def front(tt, d):
        mp = bsea_map(tt, d, zoom=0.09, cx=0.58, cy=0.5, sweep=(0.7, 0.45))
        kir = C.seg(tt, 0.0, 0.5)
        kf = C.seg(t, c_front, c_front + 0.35)
        kt = C.seg(t, c_front + 0.4, c_front + 0.9)
        mp = n.shade(mp, 0.35 * kf)
        lays = [k.country_layer(n.BSEA, ["Iran"], kir, color=C.RED, fill_a=80, key="iran"),
                k.country_layer(n.BSEA, ["Turkey"], kt, color=C.RED, fill_a=40, key="tur_r"),
                K.line_layer([(44.0, 37.5), (41.5, 40.5), (37.0, 41.2), (32.0, 41.7)], kt, okno=n.BSEA, color=C.RED, width=6, dash=(26, 16)),
                n.country_label("Иран", kir, *n.BSEA.xy(50.5, 34.6), px=36),
                n.sea_label("Чёрное море", 1.0, *n.BSEA.xy(34.0, 43.3)),
                label("ТУРЕЦКИЙ БЕРЕГ", kt, H * 0.30, 34, C.WHITE, x=W * 0.42, track=0.5),
                n.slam("НОВЫЙ ФРОНТ", kf, H * 0.5, 140, color=C.RED),
                n.metka("толкование", "Л. Шольверон · 4.08.2026", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    fn, tt, d = shots(t, [(0.0, page_a), (t_fr, francia), (t_site, site), (t_pg, page_b), (t_map, front)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_tolk, 0.5), (c_date, 0.4), (t_fr, 0.5), (t_site, 0.5), (t_pg, 0.4), (c_26b, 0.3), (c_27, 0.3), (t_map, 0.5), (c_front, 0.6)]), t, dur)


# ═════════════════════════ 10 · КТО ТОТ НАРОД? · Россия Путина · Украина · Иран · «restons prudents» ═════════════════════════
@scene("10")
def s10(t, dur):
    c_kto = cue("10", "А кто тот народ")
    c_pod = cue("10", "который поднимется")
    c_sh = cue("10", "Шольверон допускает")
    c_put = cue("10", "Россия Путина")
    c_no = cue("10", "Но тут же")
    c_ukr = cue("10", "Украину")
    c_ir = cue("10", "Иран")
    c_sam = cue("10", "И сам")
    c_ost = cue("10", "будем осторожны")
    t_map = c_sh - 0.1

    def page(tt, d):
        vw = n.view_at(tt, [(0, "v26_1x")])
        marks = [("v26_1a", C.seg(tt, 0.1, 0.5)), ("v26_2", C.seg(t, c_pod, c_pod + 0.5))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, title=T85, sub="катрен XXVI · строка 1", fly=(16.0, 2.9, 7.0, 2.6), k_in=C.seg(tt, 0.0, 0.35))
        ks = C.seg(t, c_kto, c_kto + 0.3) * (1 - C.seg(t, c_pod - 0.1, c_pod + 0.2))
        img = n.shade(img, 0.55 * ks)
        lays = [n.slam("КТО?", ks, H * 0.5, 190, color=C.RED),
                n.plate("LA GENT ESCLAUE", C.seg(t, c_pod, c_pod + 0.4), W * 0.5, H * 0.14, px=64, sub="«народ, названный рабским»"),
                C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    def eura(tt, d):
        base = n.map_base(n.EURA, "Russia", "eura")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.08, 0.55, 0.42)
        mp = k.light_sweep(mp, tt, W * 0.3, W * 0.65, C.clamp(tt / 2.5), dark=0.4)
        kr = C.seg(tt, 0.0, 0.5)
        kp = C.seg(t, c_put, c_put + 0.5)
        ku = C.seg(t, c_ukr, c_ukr + 0.4)
        ki = C.seg(t, c_ir, c_ir + 0.4)
        ko = C.seg(t, c_ost, c_ost + 0.4)
        kno = C.seg(t, c_no, c_no + 0.3) * (1 - C.seg(t, c_ukr - 0.2, c_ukr))
        mp = n.shade(mp, max(0.45 * kno, 0.4 * ko))
        lays = [k.country_layer(n.EURA, ["Russia"], kr, color=C.RED, fill_a=70, key="rus"),
                k.country_layer(n.EURA, ["Ukraine"], ku, color=(232, 170, 70), fill_a=90, key="ukr"),
                k.country_layer(n.EURA, ["Iran"], ki, color=(232, 170, 70), fill_a=90, key="ir"),
                n.country_label("Россия", kr, *n.EURA.xy(45.0, 60.0), px=44),
                n.country_label("Украина", ku, *n.EURA.xy(31.0, 49.0), px=34),
                n.country_label("Иран", ki, *n.EURA.xy(53.0, 32.5), px=34),
                n.portret("putin", kp * (1 - C.seg(t, c_no - 0.2, c_no + 0.1)), t, cx=W * 0.86, cy=H * 0.52, h=470, ang=1.5, rise=120),
                label("«РОССИЯ ПУТИНА»", kp * (1 - C.seg(t, c_no - 0.2, c_no + 0.1)), H * 0.86, 40, C.WHITE, x=W * 0.86, track=0.5),
                n.slam("ДРУГИЕ ИСХОДЫ", kno, H * 0.5, 120),
                n.plate("«RESTONS PRUDENTS»", ko, W * 0.5, H * 0.5, px=84, sub="будем осторожны · Шольверон", rise=0),
                n.metka("толкование", "Л. Шольверон · 4.08.2026", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    fn, tt, d = shots(t, [(0.0, page), (t_map, eura)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_kto, 0.5), (c_pod, 0.3), (t_map, 0.5), (c_put, 0.5), (c_no, 0.4), (c_ukr, 0.4), (c_ir, 0.4), (c_ost, 0.4)]), t, dur)


# ═════════════════════════ 11 · КЛЯКСА · три написания · NAISTRE / ? / MAISTRE · Ле Пеллетье · две буквы — разные будущие ═════════════════════════
@scene("11")
def s11(t, dur):
    c_kl = cue("11", "Теперь клякса")
    c_tr = cue("11", "Третья строка")
    c_sm = cue("11", "Сменят правителя")
    c_pod = cue("11", "затем слово под чернилами")
    c_pro = cue("11", "затем \"провинциал\"")
    c_ott = cue("11", "В оттиске читаются")
    c_posl = cue("11", "и последние")
    c_rod = cue("11", "подходит слово")
    c_rodp = cue("11", "Родится провинциал")
    c_lep = cue("11", "Так даёт в сноске")
    c_izd = cue("11", "издатель девятнадцатого")
    c_osn = cue("11", "В основном")
    c_sch = cue("11", "А у Шольверона")
    c_gosp = cue("11", "и оно значит")
    c_dve = cue("11", "Две буквы под кляксой")
    c_raz = cue("11", "И разные будущие")
    t_lep = c_lep - 0.1
    t_back = c_osn - 0.1

    def page(tt, d):
        vw = n.view_at(tt, [(0, "v26_3"), (c_pod - 0.5, "blot")])
        marks = [("v26_3a", C.seg(t, c_sm, c_sm + 0.4) * (1 - C.seg(t, c_pod, c_pod + 0.3))),
                 ("prouincial", C.seg(t, c_pro, c_pro + 0.4) * (1 - C.seg(t, c_ott, c_ott + 0.3)))]
        img = n.scan_panel(n.P85, vw, tt, d, marks, pulse=("blot", C.seg(t, c_pod, c_pod + 0.5) * (1 - C.seg(t, c_rod, c_rod + 0.3))),
                           title=T85, sub=S85 + " · строка 3", fly=(-18.0, 3.2, -5.0, 2.56), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_kl, c_kl + 0.3) * (1 - C.seg(t, c_tr - 0.1, c_tr + 0.2))
        kd = C.seg(t, c_dve, c_dve + 0.3)
        img = n.shade(img, max(0.6 * ks, 0.55 * kd))
        g = C.seg(t, c_raz, c_raz + 0.15) * (1 - C.seg(t, c_raz + 0.15, c_raz + 0.45))
        if g > 0:
            img = fx.glitch(img, 0.8 * g, seed=int(t * 7) % 9 + 1)
        kv = C.seg(t, c_ott, c_ott + 0.4) * (1 - C.seg(t, c_rod, c_rod + 0.3))
        kp = C.seg(t, c_posl, c_posl + 0.4) * (1 - C.seg(t, c_rod, c_rod + 0.3))
        kr = C.seg(t, c_rod, c_rod + 0.4)
        lays = [n.slam("КЛЯКСА", ks, H * 0.5, 170),
                n.plate("«СМЕНЯТ ПРАВИТЕЛЯ»", C.seg(t, c_sm, c_sm + 0.4) * (1 - C.seg(t, c_pod, c_pod + 0.3)), W * 0.5, H * 0.14, px=56, sub="строка 3 · начало"),
                n.plate("…", C.seg(t, c_pod, c_pod + 0.4) * (1 - C.seg(t, c_pro, c_pro + 0.3)), W * 0.5, H * 0.14, px=72, sub="слово под чернилами"),
                n.plate("PROUINCIAL", C.seg(t, c_pro, c_pro + 0.4) * (1 - C.seg(t, c_ott, c_ott + 0.3)), W * 0.5, H * 0.14, px=72, sub="провинциал"),
                n.plate("NAI", kv, W * 0.30, H * 0.15, px=84, sub="первые буквы"),
                n.plate("RE", kp, W * 0.70, H * 0.15, px=84, sub="последние"),
                n.plate("NAISTRE", kr, W * 0.5, H * 0.15, px=96, sub="«родится»"),
                n.slam("ДВЕ БУКВЫ ПОД КЛЯКСОЙ", kd, H * 0.44, 96),
                n.slam("РАЗНЫЕ БУДУЩИЕ", C.seg(t, c_raz, c_raz + 0.3), H * 0.60, 120, color=C.RED),
                n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.3, 0.8)), C.caption(*CAP85, k=1.0)]
        kpl = C.seg(t, c_rodp, c_rodp + 1.2) * (1 - C.seg(t, t_lep - 0.3, t_lep))
        if kpl > 0:
            import m as _m
            img = _m.bottom_shade(img, 240, 0.5)
            lays += n.perevod("Сменят правителя, родится провинциал.", kpl, t, y=H - 96, px=46, head="ОДНО ИЗ ЧТЕНИЙ СТРОКИ")
        return lays_over(img, lays)

    def lep(tt, d):
        fc = k.shot_img("shot_wikisource-lepelletier-v.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Ле Пеллетье · 1867", "сноска к катрену XXVI", fly=(22.0, 3.1, 10.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        base = n.map_base(n.FRA, "France", "fra")
        kf = C.seg(t, c_izd, c_izd + 0.5)
        lays = [n.plate("1867", C.seg(t, c_izd, c_izd + 0.4), W * 0.11, H * 0.30, px=110, sub="Париж · издатель"),
                n.siluet_q(kf, W * 0.86, H * 0.56, h=380, name="Анатоль Ле Пеллетье", name_k=C.seg(t, c_izd + 0.3, c_izd + 0.8)),
                n.metka("толкование", "Ле Пеллетье · сноска · 1867", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_LEP, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def tri(tt, d):
        vw = n.view_at(tt, [(0, "blot")])
        img = n.scan_panel(n.P85, vw, tt, d, [], pulse=("blot", 1.0), title=T85, sub="слово под кляксой · три чтения", fly=(-6.0, 2.6, 6.0, 2.56), k_in=C.seg(tt, 0.0, 0.35))
        img = n.shade(img, 0.45)
        k1 = C.seg(tt, 0.0, 0.4)
        k2 = C.seg(t, c_osn + 0.3, c_osn + 0.7)
        k3 = C.seg(t, c_sch, c_sch + 0.4)
        kg = C.seg(t, c_gosp, c_gosp + 0.4)
        lays = [n.plate("NAISTRE", k1, W * 0.20, H * 0.30, px=72, sub="Ле Пеллетье · сноска"),
                n.plate("· · ·", k2, W * 0.5, H * 0.30, px=72, sub="Ле Пеллетье · текст"),
                n.plate("MAISTRE", k3, W * 0.80, H * 0.30, px=72, sub="Шольверон · 2026"),
                n.slam("«ГОСПОДИН»", kg, H * 0.64, 110, color=(232, 170, 70)),
                n.metka("толкование", "три чтения одного слова", C.seg(tt, 0.1, 0.5)), C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, page), (t_lep, lep), (t_back, tri), (c_dve - 0.1, page)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_kl, 0.5), (c_tr, 0.3), (c_sm, 0.3), (c_pod, 0.4), (c_pro, 0.3), (c_ott, 0.3), (c_rod, 0.5), (t_lep, 0.5), (c_izd, 0.3), (t_back, 0.5), (c_sch, 0.3), (c_gosp, 0.4), (c_dve, 0.5), (c_raz, 0.5)]), t, dur)


# ═════════════════════════ 12 · Sky HISTORY · Турция-посредник · таблоиды: Трапезунд пропал · Македония · СЛУХ ═════════════════════════
@scene("12")
def s12(t, dur):
    c_dr = cue("12", "Другие читают")
    c_brit = cue("12", "Британский канал")
    c_osen = cue("12", "осенью двадцать")
    c_nev = cue("12", "не войну")
    c_tur = cue("12", "а Турцию как посредника")
    c_tab = cue("12", "А в английских таблоидах")
    c_prop = cue("12", "пропал")
    c_mak = cue("12", "Там Персия идёт на Македонию")
    c_star = cue("12", "В старой книге")
    c_net = cue("12", "в этой строке нет")
    c_sluh = cue("12", "Это слух")
    t_uk = c_brit - 0.1
    t_sky = c_osen - 0.1
    t_map = c_nev - 0.1
    t_pg2 = c_tab - 0.1
    t_balk = c_mak - 0.1
    t_pg3 = c_star - 0.1

    def page1(tt, d):
        vw = n.view_at(tt, [(0, "v27")])
        img = n.scan_panel(n.P85, vw, tt, d, [("v27_1", C.seg(tt, 0.1, 0.5)), ("v27_2", C.seg(tt, 0.3, 0.7))], title=T85, sub=S85 + " · катрен XXVII",
                           fly=(-20.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_dr, c_dr + 0.3) * (1 - C.seg(t, t_uk - 0.3, t_uk))
        img = n.shade(img, 0.5 * ks)
        return lays_over(img, [n.slam("ЧИТАЮТ ИНАЧЕ", ks, H * 0.5, 130), C.caption(*CAP85, k=1.0)])

    def uk(tt, d):
        base = n.map_base(UK, "United Kingdom", "uk")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.10, 0.42, 0.45)
        mp = k.light_sweep(mp, tt, W * 0.2, W * 0.45, C.clamp(tt / 1.2), dark=0.45)
        kf = C.seg(tt, 0.0, 0.5)
        lays = [k.country_layer(UK, ["United Kingdom"], kf, color=C.RED, fill_a=70, key="uk"),
                n.country_label("Великобритания", kf, *UK.xy(-2.0, 55.5), px=36),
                k.pulse(UK, "Лондон", t, C.seg(tt, 0.3, 0.8)), K.city_layer(["Лондон"], C.seg(tt, 0.3, 0.8), okno=UK, px=30, side={"Лондон": "r"}, color=C.WHITE),
                n.plate("SKY HISTORY", C.seg(tt, 0.3, 0.7), W * 0.5, H * 0.86, px=72, sub="британский канал"),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.2, 0.7)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def sky(tt, d):
        fc = k.shot_img("shot_sky-history-2027.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "history.co.uk", "11 октября 2026", fly=(24.0, 3.2, 10.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("ОСЕНЬ 2026", C.seg(tt, 0.4, 0.8), W * 0.11, H * 0.30, px=84, sub="публикация"),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_SKY, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def posrednik(tt, d):
        mp = bsea_map(tt, d, zoom=0.08, cx=0.5, cy=0.5, sweep=(0.3, 0.6))
        knv = C.seg(t, c_nev, c_nev + 0.3) * (1 - C.seg(t, c_tur - 0.1, c_tur + 0.2))
        kt = C.seg(t, c_tur, c_tur + 0.5)
        kl = C.seg(t, c_tur + 0.5, c_tur + 1.3)
        mp = n.shade(mp, 0.5 * knv)
        lays = [k.country_layer(n.BSEA, ["Turkey"], kt, color=(232, 170, 70), fill_a=70, key="tur"),
                k.country_layer(n.BSEA, ["Iran"], kt * 0.6, color=C.RED, fill_a=50, key="iran"),
                K.line_layer([(51.4, 35.7), (44.0, 38.5), (32.9, 39.9)], kl, okno=n.BSEA, color=(232, 170, 70), width=6, dash=(24, 14)),
                K.line_layer([(32.9, 39.9), (28.0, 41.5), (23.5, 42.5)], C.clamp(kl * 1.5 - 0.5), okno=n.BSEA, color=(232, 170, 70), width=6, dash=(24, 14)),
                n.country_label("Иран", kt, *n.BSEA.xy(50.5, 34.6), px=34),
                n.country_label("Турция", kt, *n.BSEA.xy(35.0, 38.6), px=40),
                label("США", C.clamp(kl * 1.5 - 0.5), n.BSEA.xy(24.5, 42.9)[1] - 30, 44, C.WHITE, x=n.BSEA.xy(25.2, 42.9)[0] + 60, track=0.5),
                n.slam("НЕ ВОЙНА", knv, H * 0.5, 150),
                n.slam("ПОСРЕДНИК", kt, H * 0.5, 120, color=(232, 170, 70)),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def page2(tt, d):
        vw = n.view_at(tt, [(0, "v27_2x")])
        kp = C.seg(t, c_prop, c_prop + 0.4)
        img = n.scan_panel(n.P85, vw, tt, d, [("trebisonde", C.seg(tt, 0.1, 0.5))], title=T85, sub="катрен XXVII · строка 2", fly=(12.0, 2.7, 6.0, 2.58), k_in=C.seg(tt, 0.0, 0.35))
        img = n.shade(img, 0.5 * kp)
        import m as _m
        lays = [n.plate("ТАБЛОИДЫ", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.14, px=72, sub="английская пресса", color=C.RED)]
        lays += _m.big_date("ТРАПЕЗУНД", kp, strike=C.seg(t, c_prop + 0.2, c_prop + 0.6), sub="пропал из строки", px=150)
        lays += [n.metka("слух", "таблоиды · 2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    def balk(tt, d):
        base = n.map_base(BALK, "Iran", "balk")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.08, 0.5, 0.5)
        mp = k.light_sweep(mp, tt, W * 0.75, W * 0.25, C.clamp(tt / 1.5), dark=0.45)
        kf = C.seg(tt, 0.0, 0.5)
        km = C.seg(tt, 0.3, 0.8)
        lays = [k.country_layer(BALK, ["Iran"], kf, color=C.RED, fill_a=70, key="iran_b"),
                k.country_layer(BALK, ["North Macedonia", "Macedonia"], km, color=C.RED, fill_a=90, key="mak"),
                K.line_layer([(51.4, 35.7), (44.0, 38.5), (35.0, 39.5), (27.0, 40.8), (21.7, 41.6)], km, okno=BALK, color=C.RED, width=6, dash=(24, 14)),
                n.country_label("Персия = Иран", kf, *BALK.xy(54.0, 33.0), px=34),
                k.pulse(BALK, "Скопье", t, km), K.city_layer(["Скопье"], km, okno=BALK, px=30, side={"Скопье": "l"}, color=C.WHITE),
                n.plate("МАКЕДОНИЯ", C.seg(tt, 0.5, 0.9), W * 0.5, H * 0.86, px=84, sub="по таблоидам", color=C.RED),
                n.metka("слух", "таблоиды · 2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def page3(tt, d):
        vw = n.view_at(tt, [(0, "v27_2x")])
        kn = C.seg(t, c_net, c_net + 0.4)
        ks = C.seg(t, c_sluh, c_sluh + 0.3)
        img = n.scan_panel(n.P85, vw, tt, d, [("v27_2", C.seg(tt, 0.1, 0.6))], title=T85, sub="катрен XXVII · строка 2 · 1557", fly=(-8.0, 2.62, 6.0, 2.56), k_in=C.seg(tt, 0.0, 0.35))
        img = n.shade(img, max(0.4 * kn, 0.6 * ks))
        lays = [n.plate("МАКЕДОНИИ НЕТ", kn * (1 - ks), W * 0.5, H * 0.14, px=72, sub="в строке 1557 года"),
                n.slam("СЛУХ", ks, H * 0.5, 220, color=C.RED),
                n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.2, 0.6) * (1 - ks)),
                n.metka("слух", "не из книги", ks), C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, page1), (t_uk, uk), (t_sky, sky), (t_map, posrednik), (t_pg2, page2), (t_balk, balk), (t_pg3, page3)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_dr, 0.4), (t_uk, 0.5), (t_sky, 0.5), (t_map, 0.5), (c_tur, 0.4), (t_pg2, 0.5), (c_prop, 0.5), (t_balk, 0.5), (t_pg3, 0.4), (c_net, 0.3), (c_sluh, 0.6)]), t, dur)


# ═════════════════════════ 13 · КОНТЕКСТ · календарь: март 2024 · срок шесть лет · 2027 не выборный · ни года, ни страны ═════════════════════════
HRON_INAUG = "inaug_2000.mp4"           # кремль, 7 мая 2000 — кусок хроники в archiv/video (если файла нет — карта Москвы)
CAP_INAUG = ("Москва · Кремль · инаугурация", "7 мая 2000", "kremlin.ru · CC BY 4.0")
MSK = K.Okno(lon=(19.0, 60.0), lat=(44.0, 64.0))


@scene("13")
def s13(t, dur):
    c_kon = cue("13", "И контекст")
    c_ne = cue("13", "Он не из Нострадамуса")
    c_kal = cue("13", "а из календаря")
    c_vyb = cue("13", "Президентские выборы")
    c_mart = cue("13", "в марте")
    c_srok = cue("13", "Срок шесть лет")
    c_27 = cue("13", "седьмой год")
    c_nev = cue("13", "не выборный")
    c_str = cue("13", "А строка")
    c_god = cue("13", "ни года")
    c_stra = cue("13", "ни страны")
    t_kal = c_vyb - 0.1
    t_shk = c_srok - 0.1
    t_pg = c_str - 0.1
    have_hron = os.path.exists(C.apath("video/" + HRON_INAUG)) if hasattr(C, "apath") else False

    def kontekst(tt, d):
        # карта Москвы — место; хроника 2000 года мелкая (352×288) — идёт карточкой-окном поверх карты, не на весь кадр
        base = n.map_base(MSK, "Russia", "msk")
        img = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.10, 0.45, 0.5)
        img = k.light_sweep(img, tt, W * 0.3, W * 0.5, C.clamp(tt / 1.5), dark=0.45)
        lays = [k.country_layer(MSK, ["Russia"], C.seg(tt, 0.0, 0.5), color=C.RED, fill_a=55, key="rus_m"),
                k.pulse(MSK, "Москва", t, C.seg(tt, 0.3, 0.8)),
                K.city_layer(["Москва"], C.seg(tt, 0.3, 0.8), okno=MSK, px=34, side={"Москва": "l"}, color=C.WHITE), n.karta_uslovna(1.0)]
        if have_hron:
            fr = V.vid("inaug", "video/" + HRON_INAUG, 0.0, size=(960, 720)).at(tt)
            fr = V.grade(fr, 0.6)
            card = Image.new("RGB", (1000, 760 + 52), (232, 226, 212))
            card.paste(fr, (20, 20))
            ImageDraw.Draw(card).text((500, 760 + 26), "Кремль · 7 мая 2000 · присяга", font=C.font("serif_i", 26), fill=(60, 56, 52), anchor="mm")
            kc = C.seg(tt, 0.15, 0.7)
            lays.append(V.card_layer(card, W * 0.68, H * 0.50 + (1 - C.out_cubic(kc)) * 60, scale=0.98 + 0.02 * kc, rot=-1.5, a=C.clamp(kc * 2), shadow=True))
            lays.append(C.caption(*CAP_INAUG, k=C.seg(tt, 0.5, 1.0)))
        img = lays_over(img, lays)
        ks = C.seg(t, c_kon, c_kon + 0.3) * (1 - C.seg(t, c_ne - 0.1, c_ne + 0.2))
        kn = C.seg(t, c_ne, c_ne + 0.3) * (1 - C.seg(t, c_kal - 0.1, c_kal + 0.2))
        kk = C.seg(t, c_kal, c_kal + 0.3)
        img = n.shade(img, max(0.55 * ks, 0.45 * kn, 0.45 * kk))
        lays = [n.slam("КОНТЕКСТ", ks, H * 0.5, 160, color=(150, 150, 154)),
                n.slam("НЕ ИЗ НОСТРАДАМУСА", kn, H * 0.5, 110),
                n.slam("ИЗ КАЛЕНДАРЯ", kk, H * 0.5, 130),
                n.metka("контекст", "календарь выборов", C.seg(tt, 0.2, 0.6))]
        return lays_over(img, lays)

    def kalendar(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kc = C.seg(t, c_mart, c_mart + 0.6)
        lays = [k.kalendar(C.seg(tt, 0.0, 0.5), kc, year="2024", month="МАРТ", day=17, cx=W * 0.38, cy=H * 0.5, start=4, ndays=31),
                n.plate("МАРТ 2024", C.seg(t, c_mart, c_mart + 0.4), W * 0.78, H * 0.36, px=84, sub="выборы президента"),
                n.plate("17", kc, W * 0.78, H * 0.62, px=120, sub="день голосования"),
                n.metka("контекст", "ЦИК России · 2024", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def shkala(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.5)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        k27 = C.seg(t, c_27, c_27 + 0.4)
        knv = C.seg(t, c_nev, c_nev + 0.4)
        marks = [(0.0, "2024"), (1.0, "2030")]
        if k27 > 0:
            marks.append((0.5, "2027"))
        lays = [k.shkala(C.seg(tt, 0.0, 0.8), marks, y=H * 0.5),
                n.plate("ШЕСТЬ ЛЕТ", C.seg(tt, 0.3, 0.7), W * 0.5, H * 0.72, px=84, sub="срок полномочий"),
                n.plate("НЕ ВЫБОРНЫЙ", knv, W * 0.5, H * 0.28, px=96, sub="2027 по этому календарю", color=C.RED),
                n.metka("контекст", "календарь выборов", C.seg(tt, 0.2, 0.6))]
        return lays_over(n.shade(bg, 0.3 * knv), lays)

    def page(tt, d):
        vw = n.view_at(tt, [(0, "v26_3")])
        img = n.scan_panel(n.P85, vw, tt, d, [("v26_3a", C.seg(tt, 0.1, 0.5))], title=T85, sub=S85 + " · строка 3", fly=(18.0, 3.0, 8.0, 2.6), k_in=C.seg(tt, 0.0, 0.4))
        kg = C.seg(t, c_god, c_god + 0.3)
        ks = C.seg(t, c_stra, c_stra + 0.3)
        img = n.shade(img, 0.6 * max(kg, ks))
        lays = [n.plate("«СМЕНЯТ ПРАВИТЕЛЯ»", C.seg(tt, 0.1, 0.5), W * 0.5, H * 0.14, px=56, sub="катрен XXVI · строка 3"),
                n.slam("НИ ГОДА", kg, H * 0.42, 130), n.slam("НИ СТРАНЫ", ks, H * 0.60, 130),
                n.metka("текст", "издание 1557 · стр. 85", C.seg(tt, 0.2, 0.6)), C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, kontekst), (t_kal, kalendar), (t_shk, shkala), (t_pg, page)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_kon, 0.5), (c_ne, 0.4), (c_kal, 0.4), (t_kal, 0.5), (c_mart, 0.4), (t_shk, 0.5), (c_27, 0.4), (c_nev, 0.5), (t_pg, 0.5), (c_god, 0.4), (c_stra, 0.5)]), t, dur, fo=0.4)

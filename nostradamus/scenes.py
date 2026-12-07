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
from PIL import Image, ImageDraw, ImageFilter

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
        ksil = C.seg(t, c_naz, c_naz + 0.5) * (1 - C.seg(t, c_put - 0.4, c_put - 0.05))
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
    kdet = C.seg(t, c_det, c_det + 0.3) * (1 - C.seg(t, c_perv - 0.4, c_perv - 0.05))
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
                lays += n.perevod(line, kk, t, y=H - 96, px=46, head="ПЕРЕВОД НАШ, ДОСЛОВНЫЙ" if i == 0 else "", x=SAFE_X)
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
        ks = C.seg(t, c_kto, c_kto + 0.3) * (1 - C.seg(t, c_pod - 0.4, c_pod - 0.05))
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
        ks = C.seg(t, c_kl, c_kl + 0.3) * (1 - C.seg(t, c_tr - 0.4, c_tr - 0.05))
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
            lays += n.perevod("Сменят правителя, родится провинциал.", kpl, t, y=H - 96, px=46, head="ОДНО ИЗ ЧТЕНИЙ СТРОКИ", x=SAFE_X)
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
        knv = C.seg(t, c_nev, c_nev + 0.3) * (1 - C.seg(t, c_tur - 0.4, c_tur - 0.05))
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
        ks = C.seg(t, c_kon, c_kon + 0.3) * (1 - C.seg(t, c_ne - 0.4, c_ne - 0.05))
        kn = C.seg(t, c_ne, c_ne + 0.3) * (1 - C.seg(t, c_kal - 0.4, c_kal - 0.05))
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


# ═══════════════════════════════════════════ ОТРЕЗОК 3 · сцены 14–25 · эпизоды 2 «Убитый господин» и 3 «Северный король» (07.12) ═══════════════════════════════════════════
CAP29 = ("Les Prophéties · Альби, 1555", "Центурия I · катрен LII", "скан первого издания")
T29, S29 = "Издание 1555 · Альби", "Центурия I · катрен LII"
CAP68 = ("Les Prophéties · Лион, 1568", "Письмо Генриху II", "скан издания")
T68, S68a, S68b = "Издание 1568 · Лион", "Письмо Генриху II · короли Аквилона", "Письмо Генриху II · третий король"
CAP41 = ("Les Prophéties · Утрехт, 1557", "Центурия II · стр. 41", "скан издания")
T41, S41 = "Издание 1557 · Утрехт", "Центурия II · катрен LXVIII"
CAP_MH1 = ("Michel-Henri · блог", "14 июля 2022", "снимок страницы")
CAP_MH2 = ("Michel-Henri · блог", "20 июня 2022", "снимок страницы")
CAP_POL = ("Politonline.ru", "22 декабря 2016", "снимок страницы")
ORANGE = (232, 170, 70)
GREY_M = (150, 150, 154)
PEREVOD_Y = H - 300          # его слово 07.12 (дважды): строка перевода выше, ближе к центру, не на подписи источника
PEREVOD52 = ["«Двое злых сойдутся в Скорпионе.", "Великий господин убит в своём зале.", "Чума на церковь от нового короля.", "Европа нижняя и северная»."]
PEREVOD68 = ["«Велики будут усилия Аквилона.", "На океане откроются ворота.", "Власть на острове восстановится.", "Лондон задрожит, увидев паруса»."]
USSR = ["Russia", "Ukraine", "Belarus", "Moldova", "Georgia", "Armenia", "Azerbaijan", "Kazakhstan", "Uzbekistan", "Turkmenistan", "Kyrgyzstan", "Tajikistan", "Estonia", "Latvia", "Lithuania"]
FIN = K.Okno(lon=(4.0, 52.0), lat=(50.0, 72.0))


def eur_map(okno, hot, key, tt, d, zoom=0.08, cx=0.5, cy=0.45, sweep=(0.3, 0.6), dark=0.45):
    base = n.map_base(okno, hot, key)
    mp = C.kb(base, C.clamp(tt / max(d, 0.1)), zoom, cx, cy)
    return k.light_sweep(mp, tt, W * sweep[0], W * sweep[1], C.clamp(tt / 2.0), dark=dark)


def perevod_lines(img, t, lines, cues, dur, head="ПЕРЕВОД НАШ, ДОСЛОВНЫЙ"):
    """строки перевода внизу: каждая печатается по своей реплике, предыдущая уходит"""
    import m as _m
    img = _m.bottom_shade(img, 420, 0.5)
    lays = []
    for i, line in enumerate(lines):
        c0 = cues[i]
        c1 = cues[i + 1] if i + 1 < len(cues) else dur + 1
        kk = C.seg(t, c0, c0 + 1.3) * (1 - C.seg(t, c1 - 0.25, c1))
        if kk > 0:
            lays += n.perevod(line, kk, t, y=PEREVOD_Y, px=46, head=head if i == 0 else "")
    return lays_over(img, lays)


def roza_vetrov(k, t, cx=W * 0.5, cy=H * 0.5, r=300, north_k=0.0):
    """роза ветров: круг, восемь лучей, северный луч наливается светом"""
    if k <= 0:
        return None
    kk = C.out_cubic(C.clamp(k))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    a = int(255 * C.clamp(k * 2))
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], outline=C.GREY_L + (a,), width=3 * s)
    d.ellipse([(cx - r * 0.08) * s, (cy - r * 0.08) * s, (cx + r * 0.08) * s, (cy + r * 0.08) * s], fill=C.WHITE + (a,))
    names = ["С", "СВ", "В", "ЮВ", "Ю", "ЮЗ", "З", "СЗ"]
    for i in range(8):
        ang = math.radians(-90 + i * 45)
        L = r * (1.0 if i % 2 == 0 else 0.62) * kk
        x1, y1 = cx + L * math.cos(ang), cy + L * math.sin(ang)
        col = C.RED if (i == 0 and north_k > 0) else C.GREY_L
        wdt = (10 if i == 0 else 4) * s
        d.line([(cx * s, cy * s), (x1 * s, y1 * s)], fill=col + (a,), width=wdt)
        if i % 2 == 0:
            tx, ty = cx + (r + 46) * math.cos(ang), cy + (r + 46) * math.sin(ang)
            C.tracked(d, tx * s, (ty + 14) * s, names[i], C.font("head", 40 * s), (C.RED if i == 0 and north_k > 0 else C.GREY_L) + (a,), 0.1, "ms")
    if north_k > 0:
        g = C.layer()
        dg = ImageDraw.Draw(g)
        ga = int(160 * C.clamp(north_k))
        dg.polygon([(cx * s, cy * s), ((cx - 60) * s, (cy - r * 1.05) * s), ((cx + 60) * s, (cy - r * 1.05) * s)], fill=C.RED + (ga,))
        g = g.filter(ImageFilter.GaussianBlur(18 * s))
        lay = Image.alpha_composite(g, lay)
    return C.done(lay)


# ═════════════════════════ 14 · «Страшнее» · I.52 в 3D (1555) · Скорпион · господин убит · турнир 1559 · новый король · Европа ═════════════════════════
@scene("14")
def s14(t, dur):
    c_str = cue("14", "Следующая строка страшнее")
    c_perv = cue("14", "Первая центурия")
    c_kat = cue("14", "катрен пятьдесят два")
    c_dvoe = cue("14", "Двое злых")
    c_gosp = cue("14", "Великий господин")
    c_chum = cue("14", "Чума на церковь")
    c_evr = cue("14", "Европа нижняя")
    t_tur = c_gosp + 1.1

    def page(tt, d):
        vw = n.view_at(tt, [(0, "i52"), (c_dvoe - 0.3, "i52t")])
        marks = [("i52_scorp", C.seg(t, c_dvoe + 0.3, c_dvoe + 0.7)), ("i52_1", C.seg(t, c_dvoe, c_dvoe + 0.5) * 0.0),
                 ("i52_2", C.seg(t, c_gosp, c_gosp + 0.5)), ("i52_3", C.seg(t, c_chum, c_chum + 0.5)), ("i52_4", C.seg(t, c_evr, c_evr + 0.5))]
        img = n.scan_panel(n.P29, vw, tt, d, marks, title=T29, sub=S29, fly=(28.0, 3.8, 10.0, 2.7), k_in=C.seg(tt, 0.0, 0.45))
        ks = C.seg(t, c_str, c_str + 0.3) * (1 - C.seg(t, c_perv - 0.4, c_perv - 0.05))
        img = n.shade(img, 0.6 * ks)
        lays = [n.slam("СТРАШНЕЕ", ks, H * 0.5, 170, color=C.RED),
                n.plate("I", C.seg(t, c_perv, c_perv + 0.4), W * 0.11, H * 0.30, px=110, sub="центурия"),
                n.plate("52", C.seg(t, c_kat, c_kat + 0.4), W * 0.11, H * 0.52, px=110, sub="катрен"),
                n.plate("1555", C.seg(tt, 0.5, 0.9) * (1 - C.seg(t, c_perv - 0.2, c_perv)), W * 0.11, H * 0.30, px=110, sub="первое издание"),
                n.metka("текст", "издание 1555 · Альби", C.seg(tt, 0.3, 0.8)), C.caption(*CAP29, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        return perevod_lines(img, t, PEREVOD52, [c_dvoe, c_gosp, c_chum, c_evr], dur)

    def page2(tt, d):
        vw = n.view_at(tt, [(0, "i52t")])
        marks = [("i52_3", C.seg(t, c_chum, c_chum + 0.5)), ("i52_roy", C.seg(t, c_chum + 0.6, c_chum + 1.0)), ("i52_4", C.seg(t, c_evr, c_evr + 0.5))]
        img = n.scan_panel(n.P29, vw, tt, d, marks, title=T29, sub=S29, fly=(10.0, 2.7, 4.0, 2.56), k_in=C.seg(tt, 0.0, 0.35))
        img = lays_over(img, [n.metka("текст", "издание 1555 · Альби", 1.0), C.caption(*CAP29, k=1.0)])
        return perevod_lines(img, t, PEREVOD52, [c_dvoe, c_gosp, c_chum, c_evr], dur)

    cuts = [(0.0, page),
            (t_tur, lambda tt, d: n.epoha("turnir_1559.jpg", tt, d, zoom=0.30, cx=0.5, cy=0.45, pan=0.25)),
            (t_tur + 1.0, page2)]
    fn, tt, d = shots(t, cuts, dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_str, 0.5), (c_perv, 0.3), (c_kat, 0.3), (c_dvoe, 0.4), (c_gosp, 0.5), (t_tur, 0.6), (t_tur + 1.0, 0.4), (c_chum, 0.4), (c_evr, 0.4)]), t, dur)


# ═════════════════════════ 15 · сверили по 1555 · господин ? · король ? · ИМЁН НЕТ · НИ ОДНОГО · НЕТ И СТРАНЫ · Европа северная ═════════════════════════
@scene("15")
def s15(t, dur):
    c_sv = cue("15", "Мы сверили")
    c_god = cue("15", "тысяча пятьсот пятьдесят пятого")
    c_gosp = cue("15", "Великий")
    c_kor = cue("15", "Новый король")
    c_imen = cue("15", "Имён нет")
    c_odn = cue("15", "Ни одного")
    c_str = cue("15", "и страны")
    c_evr = cue("15", "Только Европа")
    c_sev = cue("15", "нижняя и северная")
    t_sil = c_gosp - 0.1
    t_map = c_evr - 0.1

    def page(tt, d):
        vw = n.view_at(tt, [(0, "i52")])
        img = n.scan_panel(n.P29, vw, tt, d, [("i52_seign", C.seg(tt, 0.3, 0.7))], title=T29, sub=S29 + " · сверка", fly=(-22.0, 3.4, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_sv, c_sv + 0.3) * (1 - C.seg(t, c_god - 0.4, c_god - 0.05))
        img = n.shade(img, 0.55 * ks)
        lays = [n.slam("СВЕРИЛИ", ks, H * 0.5, 150),
                n.plate("1555", C.seg(t, c_god, c_god + 0.4), W * 0.5, H * 0.5, px=220, sub="первое издание · Альби", rise=0),
                n.epoha_card("salon_dom.jpg", C.seg(t, c_god + 0.4, c_god + 0.9), t, cx=W * 0.82, cy=H * 0.60, w=360, rot=3.0, rise=90),
                n.metka("текст", "издание 1555 · Альби", C.seg(tt, 0.2, 0.6)), C.caption(*CAP29, k=1.0)]
        return lays_over(img, lays)

    def siluety(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kg = C.seg(t, c_gosp, c_gosp + 0.5)
        kk = C.seg(t, c_kor, c_kor + 0.5)
        ki = C.seg(t, c_imen, c_imen + 0.3)
        ko = C.seg(t, c_odn, c_odn + 0.3)
        ks = C.seg(t, c_str, c_str + 0.3)
        bg = n.shade(bg, 0.35 * max(ki, ko, ks))
        lays = [n.siluet_q(kg, W * 0.30, H * 0.46, h=440, name="великий господин", name_k=C.seg(t, c_gosp + 0.3, c_gosp + 0.8)),
                n.siluet_q(kk, W * 0.70, H * 0.46, h=440, name="новый король", name_k=C.seg(t, c_kor + 0.3, c_kor + 0.8)),
                n.slam("ИМЁН НЕТ", ki * (1 - C.seg(t, c_odn - 0.2, c_odn)), H * 0.90, 100),
                n.slam("НИ ОДНОГО", ko * (1 - C.seg(t, c_str - 0.3, c_str)), H * 0.90, 100, color=C.RED),
                n.slam("НЕТ И СТРАНЫ", ks, H * 0.90, 100),
                n.metka("текст", "издание 1555 · Альби", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def evropa(tt, d):
        mp = eur_map(k.EUR, "France", "eur", tt, d, zoom=0.09, cx=0.5, cy=0.4, sweep=(0.5, 0.5))
        ke = C.seg(tt, 0.0, 0.5)
        kn = C.seg(t, c_sev, c_sev + 0.6)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        # север Европы — полоса света сверху, «нижняя» — внизу
        for i in range(0, int(H * 0.45)):
            a = int(90 * kn * (1 - i / (H * 0.45)))
            dd.line([(0, i * s), (W * s, i * s)], fill=C.RED + (a,), width=s)
        lays = [C.done(lay),
                word("ЕВРОПА", ke, H * 0.5, 170, "head", C.WHITE, 0.12, rise=20),
                label("НИЖНЯЯ И СЕВЕРНАЯ", kn, H * 0.5 + 115, 44, C.GREY_L, track=0.5),
                n.metka("текст", "«L'Europe basse & Septentrionale»", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.3), lays)

    fn, tt, d = shots(t, [(0.0, page), (t_sil, siluety), (t_map, evropa)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_sv, 0.5), (c_god, 0.5), (t_sil, 0.5), (c_kor, 0.3), (c_imen, 0.5), (c_odn, 0.4), (c_str, 0.5), (t_map, 0.5), (c_sev, 0.3)]), t, dur)


# ═════════════════════════ 16 · пять веков · Мишель-Анри (силуэт, Франция) · перевёл заново · Путин и преемник · после марта 2024 · о 2027 нет ═════════════════════════
@scene("16")
def s16(t, dur):
    c_im = cue("16", "Имена появляются")
    c_vek = cue("16", "почти через пять")
    c_fr = cue("16", "Французский автор")
    c_mh = cue("16", "Мишель Анри")
    c_per = cue("16", "перевёл катрены заново")
    c_naz = cue("16", "названы Путин")
    c_pre = cue("16", "и его преемник")
    c_pub = cue("16", "Публикация")
    c_mart = cue("16", "после марта")
    c_vyb = cue("16", "после выборов")
    c_27 = cue("16", "О двадцать седьмом")
    c_net = cue("16", "там речи нет")
    t_fr = c_fr - 0.1
    t_naz = c_naz - 0.3
    t_pub = c_pub - 0.1

    def shkala(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.5)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kv = C.seg(t, c_vek, c_vek + 0.6)
        lays = [k.shkala(C.seg(tt, 0.0, 1.2), [(0.0, "1555"), (1.0, "2024")], y=H * 0.5),
                n.plate("469 ЛЕТ", kv, W * 0.5, H * 0.72, px=96, sub="почти пять веков"),
                n.slam("ИМЕНА ПОЯВЛЯЮТСЯ", C.seg(t, c_im, c_im + 0.3) * (1 - C.seg(t, c_vek - 0.4, c_vek - 0.05)), H * 0.28, 96),
                n.metka("толкование", "XXI век", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def francia(tt, d):
        base = n.map_base(n.FRA, "France", "fra")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.10, 0.45, 0.5)
        mp = k.light_sweep(mp, tt, W * 0.2, W * 0.5, C.clamp(tt / 1.2), dark=0.45)
        kf = C.seg(tt, 0.0, 0.5)
        kp = C.seg(t, c_per, c_per + 0.4)
        lays = [k.country_layer(n.FRA, ["France"], kf, color=C.RED, fill_a=70, key="fra"),
                n.country_label("Франция", kf, *n.FRA.xy(2.2, 47.0), px=40),
                n.siluet_q(C.seg(t, c_mh - 0.1, c_mh + 0.4), W * 0.80, H * 0.48, h=420, name="Мишель-Анри", name_k=C.seg(t, c_mh + 0.2, c_mh + 0.7)),
                label("ФРАНЦУЗСКИЙ АВТОР · ПСЕВДОНИМ", C.seg(tt, 0.3, 0.8), H * 0.86, 36, C.WHITE, track=0.5),
                n.plate("ПЕРЕВЁЛ ЗАНОВО", kp, W * 0.5, H * 0.26, px=84, sub="катрены · XXI век", rise=0),
                n.metka("толкование", "Michel-Henri · 2024", C.seg(tt, 0.2, 0.7)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.35 * kp), lays)

    def imena(tt, d):
        vw = n.view_at(tt, [(0, "i52t")])
        img = n.scan_panel(n.P29, vw, tt, d, [("i52_seign", C.seg(t, c_naz, c_naz + 0.5)), ("i52_roy", C.seg(t, c_pre, c_pre + 0.5))],
                           title=T29, sub=S29 + " · в переводе 2024", fly=(-16.0, 3.0, -6.0, 2.6), k_in=C.seg(tt, -0.25, 0.3))
        kp = C.seg(t, c_naz, c_naz + 0.5)
        kpr = C.seg(t, c_pre, c_pre + 0.5)
        lays = [n.portret("putin", kp, t, cx=W * 0.22, cy=H * 0.52, h=470, ang=-1.5, rise=120),
                label("«ПУТИН»", kp, H * 0.86, 40, C.WHITE, x=W * 0.22, track=0.5),
                n.siluet_q(kpr, W * 0.80, H * 0.50, h=400, name="преемник", name_k=C.clamp(kpr * 1.5 - 0.3)),
                n.metka("толкование", "Michel-Henri · 2024", C.seg(tt, 0.1, 0.5)), C.caption(*CAP29, k=1.0)]
        return lays_over(img, lays)

    def kalendar(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        km = C.seg(t, c_mart, c_mart + 0.5)
        kv = C.seg(t, c_vyb, c_vyb + 0.4)
        k27 = C.seg(t, c_27, c_27 + 0.4)
        kn = C.seg(t, c_net, c_net + 0.3)
        lays = [k.kalendar(C.seg(tt, 0.0, 0.5), km, year="2024", month="МАРТ", day=17, cx=W * 0.36, cy=H * 0.5, start=4, ndays=31),
                n.plate("ПУБЛИКАЦИЯ", C.seg(tt, 0.1, 0.5) * (1 - km), W * 0.76, H * 0.40, px=72, sub="Michel-Henri"),
                n.plate("ПОСЛЕ МАРТА 2024", km, W * 0.76, H * 0.40, px=64, sub="после выборов в России"),
                n.plate("2027", k27 * (1 - kn), W * 0.76, H * 0.64, px=130, sub="о нём — ни слова", color=GREY_M),
                n.slam("РЕЧИ НЕТ", kn, H * 0.64, 96, color=C.RED, x=W * 0.76),
                n.metka("толкование", "Michel-Henri · 2024", C.seg(tt, 0.2, 0.6))]
        return lays_over(n.shade(bg, 0.3 * kn), lays)

    fn, tt, d = shots(t, [(0.0, shkala), (t_fr, francia), (t_naz, imena), (t_pub, kalendar)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_im, 0.4), (c_vek, 0.4), (t_fr, 0.5), (c_mh, 0.3), (c_per, 0.4), (t_naz, 0.5), (c_naz, 0.4), (c_pre, 0.3), (t_pub, 0.5), (c_mart, 0.4), (c_27, 0.3), (c_net, 0.5)]), t, dur)


# ═════════════════════════ 17 · не первая строка · 14.07.2022 · «при одном повсюду мир» · «один» = Путин · город = Киев · месяцем раньше — напрямую ═════════════════════════
@scene("17")
def s17(t, dur):
    c_ne = cue("17", "Это не первая")
    c_date = cue("17", "Четырнадцатого июля")
    c_raz = cue("17", "он разбирал другой катрен")
    c_pri = cue("17", "При одном повсюду")
    c_odin = cue("17", "Этот \"один\"")
    c_put = cue("17", "у него Путин")
    c_gor = cue("17", "Город из той же строфы")
    c_kiev = cue("17", "у него Киев")
    c_mes = cue("17", "А месяцем раньше")
    c_obr = cue("17", "обращался")
    c_pr = cue("17", "напрямую")
    t_shot = c_date - 0.1
    t_odin = c_odin - 0.1
    t_kiev = c_gor - 0.1
    t_mes = c_mes - 0.1

    def intro(tt, d):
        vw = n.view_at(tt, [(0, "i52")])
        img = n.scan_panel(n.P29, vw, tt, d, [], title=T29, sub=S29, fly=(14.0, 3.0, 8.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_ne, c_ne + 0.3)
        img = n.shade(img, 0.55 * ks)
        return lays_over(img, [n.slam("НЕ ПЕРВАЯ СТРОКА", ks, H * 0.5, 120), C.caption(*CAP29, k=1.0)])

    def shot1(tt, d):
        fc = k.shot_img("shot_michelhenri-14-07-2022.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Michel-Henri · блог", "14 июля 2022", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kq = C.seg(t, c_pri, c_pri + 1.3)
        lays = [n.plate("14.07.2022", C.seg(t, c_date, c_date + 0.4), W * 0.11, H * 0.30, px=84, sub="публикация"),
                n.plate("ДРУГОЙ КАТРЕН", C.seg(t, c_raz, c_raz + 0.4), W * 0.11, H * 0.52, px=64, sub="разбор"),
                n.metka("толкование", "Michel-Henri · 14.07.2022", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_MH1, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        if kq > 0:
            import m as _m
            img = _m.bottom_shade(img, 420, 0.5)
            img = lays_over(img, n.perevod("«При одном повсюду провозгласят мир».", kq, t, y=PEREVOD_Y, px=48, head="СТРОКА В ЕГО ПЕРЕВОДЕ"))
        return img

    def odin(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        ko = C.seg(tt, 0.0, 0.4)
        kp = C.seg(t, c_put, c_put + 0.5)
        lays = [n.slam("«ОДИН»", ko * (1 - kp), H * 0.5, 190),
                word("«ОДИН»", kp, H * 0.5 + 60, 150, "head", C.WHITE, 0.1, x=W * 0.30, rise=0),
                label("=", kp, H * 0.5 + 40, 120, C.RED, x=W * 0.52, track=0.0),
                n.portret("putin", kp, t, cx=W * 0.76, cy=H * 0.5, h=520, ang=1.5, rise=120),
                n.metka("толкование", "Michel-Henri · 14.07.2022", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def kiev(tt, d):
        mp = eur_map(K.UA, "Ukraine", "ua", tt, d, zoom=0.10, cx=0.42, cy=0.4, sweep=(0.2, 0.45))
        kg = C.seg(tt, 0.0, 0.4)
        kk = C.seg(t, c_kiev, c_kiev + 0.5)
        lays = [k.country_layer(K.UA, ["Ukraine"], kg * 0.7, color=C.RED, fill_a=50, key="ua_r"),
                n.slam("ГОРОД", kg * (1 - kk), H * 0.5, 150),
                k.pulse(K.UA, "Киев", t, kk), K.city_layer(["Киев"], kk, okno=K.UA, px=44, side={"Киев": "r"}, color=C.WHITE),
                n.plate("ГОРОД = КИЕВ", kk, W * 0.5, H * 0.86, px=72, sub="в его толковании"),
                n.metka("толкование", "Michel-Henri · 14.07.2022", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def shot2(tt, d):
        fc = k.shot_img("shot_michelhenri-20-06-2022.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Michel-Henri · блог", "20 июня 2022", fly=(22.0, 3.2, 9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ko = C.seg(t, c_obr, c_obr + 0.5)
        kp = C.seg(t, c_pr, c_pr + 0.3)
        img = n.shade(img, 0.5 * kp)
        lays = [n.plate("20.06.2022", C.seg(tt, 0.2, 0.6), W * 0.11, H * 0.30, px=84, sub="месяцем раньше"),
                n.portret("putin", ko, t, cx=W * 0.86, cy=H * 0.54, h=440, ang=1.5, rise=120),
                label("К ПРЕЗИДЕНТУ РОССИИ", ko, H * 0.86, 34, C.WHITE, x=W * 0.86, track=0.5),
                n.slam("НАПРЯМУЮ", kp, H * 0.5, 150, color=C.RED),
                n.metka("толкование", "Michel-Henri · 20.06.2022", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_MH2, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, intro), (t_shot, shot1), (t_odin, odin), (t_kiev, kiev), (t_mes, shot2)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_ne, 0.5), (t_shot, 0.5), (c_raz, 0.3), (c_pri, 0.4), (t_odin, 0.5), (c_put, 0.5), (t_kiev, 0.5), (c_kiev, 0.4), (t_mes, 0.5), (c_obr, 0.3), (c_pr, 0.5)]), t, dur)


# ═════════════════════════ 18 · ЗАПОМНИТЕ РАЗНИЦУ · XVI век: господин и король · XXI век: фамилия · так работает толкование · станет смелее ═════════════════════════
@scene("18")
def s18(t, dur):
    c_zap = cue("18", "Запомните разницу")
    c_kn = cue("18", "В книге")
    c_gk = cue("18", "господин и король")
    c_per = cue("18", "В переводе")
    c_fam = cue("18", "фамилия")
    c_tak = cue("18", "Так работает")
    c_sm = cue("18", "Дальше оно станет смелее")
    bg = C.kb(k.wall(5), t / max(dur, 0.1), 0.05, 0.5, 0.5)
    bg = fx.lampa(bg, W * 0.5 + 300 * math.sin(t * 0.9), -200, r=1500, dark=0.35, cone=0.7)
    kz = C.seg(t, c_zap, c_zap + 0.3) * (1 - C.seg(t, c_kn - 0.4, c_kn - 0.05))
    kk = C.seg(t, c_kn, c_kn + 0.5)
    kg = C.seg(t, c_gk, c_gk + 0.5)
    kp = C.seg(t, c_per, c_per + 0.5)
    kf = C.seg(t, c_fam, c_fam + 0.5)
    kt = C.seg(t, c_tak, c_tak + 0.4)
    ks = C.seg(t, c_sm, c_sm + 0.4)
    bg = n.shade(bg, max(0.5 * kz, 0.45 * kt, 0.5 * ks))
    gone = 1 - C.seg(t, c_tak - 0.3, c_tak)
    lays = [n.slam("ЗАПОМНИТЕ РАЗНИЦУ", kz, H * 0.5, 120),
            n.plate("XVI ВЕК", kk * gone, W * 0.27, H * 0.26, px=84, sub="книга · 1555"),
            word("ГОСПОДИН", C.clamp(kg * 1.5) * gone, H * 0.50, 90, "head", C.WHITE, 0.08, x=W * 0.27, rise=20),
            word("КОРОЛЬ", C.clamp(kg * 1.5 - 0.5) * gone, H * 0.64, 90, "head", C.WHITE, 0.08, x=W * 0.27, rise=20),
            n.plate("XXI ВЕК", kp * gone, W * 0.73, H * 0.26, px=84, sub="перевод · 2024"),
            word("ПУТИН", kf * gone, H * 0.57, 110, "head", C.RED, 0.08, x=W * 0.73, rise=20),
            label("469 ЛЕТ", C.clamp(kp * 1.4 - 0.4) * gone, H * 0.86, 44, C.GREY_L, track=0.6),
            n.slam("ТАК РАБОТАЕТ ТОЛКОВАНИЕ", kt * (1 - C.seg(t, c_sm - 0.2, c_sm)), H * 0.5, 96, color=ORANGE),
            n.slam("ДАЛЬШЕ — СМЕЛЕЕ", ks, H * 0.5, 130, color=C.RED),
            n.metka("толкование", "книга и перевод", C.seg(t, c_kn, c_kn + 0.5))]
    lay = C.layer()
    dd = ImageDraw.Draw(lay)
    kv = C.clamp(kp * 1.3 - 0.3) * gone
    if kv > 0:
        dd.line([(W / 2 * SS, H * 0.2 * SS), (W / 2 * SS, (H * 0.2 + H * 0.55 * kv) * SS)], fill=C.GREY + (int(200 * gone),), width=3 * SS)
    lays.append(C.done(lay))
    img = lays_over(bg, lays)
    return fin(hits(img, t, [(c_zap, 0.5), (c_kn, 0.4), (c_gk, 0.3), (c_per, 0.4), (c_fam, 0.5), (c_tak, 0.4), (c_sm, 0.5)]), t, dur, fo=0.4)


# ═════════════════════════ 19 · не только стихи · письмо Генриху II (1568) в 3D · проза · «третий король Аквилона… соберёт великую армию» ═════════════════════════
@scene("19")
def s19(t, dur):
    c_ne = cue("19", "есть не только стихи")
    c_pis = cue("19", "Есть письмо")
    c_gen = cue("19", "Генриху Второму")
    c_pro = cue("19", "Проза")
    c_izd = cue("19", "в издании тысяча")
    c_nash = cue("19", "мы нашли слова")
    c_rus = cue("19", "многие русские версии")
    c_tr = cue("19", "Третий")
    c_kor = cue("19", "король Аквилона")
    c_zhal = cue("19", "услышав жалобу")
    c_arm = cue("19", "соберёт великую армию")
    t_pis = c_pis - 0.1
    t_pg = c_izd - 0.1

    def intro(tt, d):
        vw = n.view_at(tt, [(0, "both")])
        img = n.scan_panel(n.P85, vw, tt, d, [], title=T85, sub=S85, fly=(18.0, 3.2, 10.0, 2.8), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_ne, c_ne + 0.3)
        img = n.shade(img, 0.55 * ks)
        return lays_over(img, [n.slam("НЕ ТОЛЬКО СТИХИ", ks, H * 0.5, 120), C.caption(*CAP85, k=1.0)])

    def pismo(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kp = C.seg(tt, 0.0, 0.5)
        kg = C.seg(t, c_gen, c_gen + 0.5)
        kpr = C.seg(t, c_pro, c_pro + 0.3)
        bg = n.shade(bg, 0.4 * kpr)
        lays = [n.slam("ПИСЬМО", kp * (1 - C.seg(t, c_gen - 0.3, c_gen)), H * 0.5, 190),
                n.portret("henri2", kg, t, cx=W * 0.24, cy=H * 0.50, h=520, ang=-1.5, rise=120),
                n.epoha_card("turnir_1559.jpg", C.clamp(kg * 1.3 - 0.3) * (1 - kpr), t, cx=W * 0.66, cy=H * 0.48, w=440, rot=2.0, rise=90),
                label("ГЕНРИХ II · КОРОЛЬ ФРАНЦИИ", kg, H * 0.92, 36, C.WHITE, x=W * 0.24, track=0.5),
                n.slam("ПРОЗА", kpr, H * 0.5, 170, color=ORANGE, x=W * 0.66),
                n.metka("текст", "письмо Генриху II · 1568", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def page(tt, d):
        vw = n.view_at(tt, [(0, "pis2")])
        marks = [("pis2_tiers", C.seg(t, c_tr, c_tr + 0.4)), ("pis2_1", C.seg(t, c_kor, c_kor + 0.5)), ("pis2_2", C.seg(t, c_zhal, c_zhal + 0.5)), ("pis2_3", C.seg(t, c_arm, c_arm + 0.5))]
        img = n.scan_panel(n.PIS2, vw, tt, d, marks, title=T68, sub=S68b, fly=(-26.0, 3.6, -8.0, 2.62), k_in=C.seg(tt, 0.0, 0.45))
        kn = C.seg(t, c_nash, c_nash + 0.4) * (1 - C.seg(t, c_tr - 0.2, c_tr))
        kr = C.seg(t, c_rus, c_rus + 0.5) * (1 - C.seg(t, c_tr - 0.2, c_tr))
        lays = [n.plate("1568", C.seg(t, c_izd, c_izd + 0.4), W * 0.11, H * 0.30, px=110, sub="издание · Лион"),
                n.plate("НАШЛИ СЛОВА", kn, W * 0.5, H * 0.14, px=64, sub="в письме"),
                n.epoha_card("karta_1569.jpg", kr, t, cx=W * 0.84, cy=H * 0.58, w=340, rot=-3.0, rise=90),
                label("ОПОРА РУССКИХ ВЕРСИЙ", kr, H * 0.86, 34, C.WHITE, x=W * 0.84, track=0.5),
                n.metka("текст", "письмо Генриху II · 1568", C.seg(tt, 0.3, 0.8)), C.caption(*CAP68, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        return perevod_lines(img, t, ["«Третий король Аквилона,", "услышав жалобу своего народа,", "соберёт великую армию»."], [c_tr, c_zhal, c_arm], dur)

    fn, tt, d = shots(t, [(0.0, intro), (t_pis, pismo), (t_pg, page)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_ne, 0.5), (t_pis, 0.5), (c_gen, 0.4), (c_pro, 0.5), (t_pg, 0.5), (c_nash, 0.3), (c_rus, 0.3), (c_tr, 0.4), (c_kor, 0.3), (c_arm, 0.4)]), t, dur)


# ═════════════════════════ 20 · Аквилон = северный ветер · роза ветров · «сила королей Аквилона соединится с восточными» · это в тексте · кто он — текст не говорит ═════════════════════════
@scene("20")
def s20(t, dur):
    c_akv = cue("20", "Аквилон по-латыни")
    c_sev = cue("20", "северный")
    c_tom = cue("20", "В том же письме")
    c_sila = cue("20", "сила королей")
    c_soed = cue("20", "соединится с восточными")
    c_tex = cue("20", "Это в тексте")
    c_kto = cue("20", "кто этот северный король")
    c_neg = cue("20", "текст не говорит")
    t_pg = c_tom - 0.1
    t_kto = c_kto - 0.2

    def roza(tt, d):
        mp = eur_map(k.EUR, "France", "eur", tt, d, zoom=0.08, cx=0.5, cy=0.5, sweep=(0.5, 0.5), dark=0.5)
        mp = n.shade(mp, 0.35)
        kr = C.seg(tt, 0.0, 0.8)
        kn = C.seg(t, c_sev, c_sev + 0.6)
        lays = [roza_vetrov(kr, t, cx=W * 0.5, cy=H * 0.5, r=300, north_k=kn),
                n.plate("AQUILO", C.seg(t, c_akv, c_akv + 0.4), W * 0.5, H * 0.12, px=72, sub="латынь"),
                n.slam("СЕВЕРНЫЙ ВЕТЕР", kn, H * 0.88, 96, color=C.RED),
                n.metka("текст", "aquilo · лат. северный ветер", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def page(tt, d):
        vw = n.view_at(tt, [(0, "pis1")])
        marks = [("pis1_forces", C.seg(t, c_sila, c_sila + 0.5)), ("pis1_aquilon", C.seg(t, c_sila + 0.5, c_sila + 0.9)),
                 ("pis1_seign", C.seg(t, c_soed, c_soed + 0.5)), ("pis1_sur", C.seg(t, c_soed + 0.3, c_soed + 0.8))]
        img = n.scan_panel(n.PIS1, vw, tt, d, marks, title=T68, sub=S68a, fly=(20.0, 3.3, 8.0, 2.6), k_in=C.seg(tt, 0.0, 0.4))
        kt = C.seg(t, c_tex, c_tex + 0.3)
        img = n.shade(img, 0.5 * kt)
        lays = [n.plate("ТО ЖЕ ПИСЬМО", C.seg(tt, 0.1, 0.5) * (1 - C.seg(t, c_sila - 0.2, c_sila)), W * 0.5, H * 0.14, px=64, sub="Генриху II · 1568"),
                n.slam("ЭТО В ТЕКСТЕ", kt, H * 0.5, 130, color=(214, 205, 186)),
                n.metka("текст", "письмо Генриху II · 1568", C.seg(tt, 0.3, 0.8)), C.caption(*CAP68, k=1.0)]
        img = lays_over(img, lays)
        return perevod_lines(img, t, ["«Сила королей Аквилона", "соединится с восточными»."], [c_sila, c_soed], dur, head="ПО ПИСЬМУ, ДОСЛОВНО")

    def kto(tt, d):
        mp = eur_map(k.EUR, "France", "eur", tt, d, zoom=0.09, cx=0.5, cy=0.3, sweep=(0.4, 0.6), dark=0.5)
        kk = C.seg(tt, 0.0, 0.5)
        kn = C.seg(t, c_neg, c_neg + 0.4)
        lays = [n.siluet_q(kk, W * 0.5, H * 0.46, h=460, name="северный король", name_k=C.clamp(kk * 1.5 - 0.3)),
                n.slam("КТО?", C.clamp(kk * 1.3 - 0.3) * (1 - kn), H * 0.86, 120, color=C.RED),
                n.slam("ТЕКСТ НЕ ГОВОРИТ", kn, H * 0.86, 96),
                n.metka("текст", "письмо Генриху II · 1568", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.4), lays)

    fn, tt, d = shots(t, [(0.0, roza), (t_pg, page), (t_kto, kto)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_akv, 0.4), (c_sev, 0.4), (t_pg, 0.5), (c_sila, 0.4), (c_soed, 0.4), (c_tex, 0.5), (t_kto, 0.5), (c_neg, 0.4)]), t, dur)


# ═════════════════════════ 21 · ВЕРСИИ · 22.12.2016 · Политонлайн · Аквилон = Россия · порядок · Сирия · на какую строку — не сказано ═════════════════════════
@scene("21")
def s21(t, dur):
    c_ver = cue("21", "Версии")
    c_date = cue("21", "Двадцать второе декабря")
    c_site = cue("21", "сайт Политонлайн")
    c_ros = cue("21", "Аквилон это Россия")
    c_por = cue("21", "она наведёт порядок")
    c_sir = cue("21", "и речь о Сирии")
    c_kak = cue("21", "На какую строку")
    c_nes = cue("21", "в статье не сказано")
    t_site = c_site - 0.1
    t_map = c_ros - 0.1
    t_pg = c_kak - 0.1

    def versii(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kv = C.seg(t, c_ver, c_ver + 0.3) * (1 - C.seg(t, c_date - 0.4, c_date - 0.05))
        kd = C.seg(t, c_date, c_date + 0.4)
        lays = [n.slam("ВЕРСИИ", kv, H * 0.5, 190, color=ORANGE),
                n.plate("22.12.2016", kd, W * 0.5, H * 0.5, px=130, sub="публикация", rise=0),
                n.metka("толкование", "Politonline · 22.12.2016", C.seg(t, c_date, c_date + 0.5))]
        return lays_over(bg, lays)

    def site(tt, d):
        fc = k.shot_img("shot_politonline-22-12-2016.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "politonline.ru", "22 декабря 2016", fly=(-22.0, 3.2, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("ПОЛИТОНЛАЙН", C.seg(tt, 0.3, 0.7), W * 0.11, H * 0.30, px=64, sub="сайт · 2016"),
                n.metka("толкование", "Politonline · 22.12.2016", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_POL, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def karta(tt, d):
        mp = eur_map(n.EURA, "Russia", "eura", tt, d, zoom=0.09, cx=0.55, cy=0.45, sweep=(0.3, 0.6))
        kr = C.seg(tt, 0.0, 0.5)
        kp = C.seg(t, c_por, c_por + 0.4)
        ks = C.seg(t, c_sir, c_sir + 0.5)
        lays = [k.country_layer(n.EURA, ["Russia"], kr, color=C.RED, fill_a=70, key="rus"),
                n.country_label("Россия", kr, *n.EURA.xy(45.0, 60.0), px=44),
                n.plate("АКВИЛОН = РОССИЯ", kr, W * 0.5, H * 0.14, px=72, sub="по Политонлайн"),
                n.slam("НАВЕДЁТ ПОРЯДОК", kp * (1 - ks), H * 0.5, 110),
                k.country_layer(n.EURA, ["Syria"], ks, color=ORANGE, fill_a=110, key="syr"),
                K.line_layer([(37.62, 55.75), (37.0, 45.0), (36.29, 33.51)], ks, okno=n.EURA, color=C.RED, width=6, dash=(24, 14)),
                k.pulse(n.EURA, "Дамаск", t, ks), K.city_layer(["Дамаск"], ks, okno=n.EURA, px=32, side={"Дамаск": "r"}, color=C.WHITE),
                n.country_label("Сирия", ks, *n.EURA.xy(42.0, 31.5), px=36),
                n.metka("толкование", "Politonline · 22.12.2016", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.3 * kp * (1 - ks)), lays)

    def page(tt, d):
        vw = n.view_at(tt, [(0, "pis1b")])
        img = n.scan_panel(n.PIS1, vw, tt, d, [], title=T68, sub=S68a + " · какая строка?", fly=(16.0, 3.0, 8.0, 2.6), k_in=C.seg(tt, 0.0, 0.4))
        kk = C.seg(tt, 0.1, 0.6)
        kn = C.seg(t, c_nes, c_nes + 0.4)
        img = n.shade(img, 0.5 * max(kk * 0.6, kn))
        lays = [word("?", C.clamp(kk * 3), H * 0.56 + 60, 220, "head", C.RED, 0.0, rise=20),
                word("?", C.clamp(kk * 3 - 1), H * 0.40, 140, "head", C.RED, 0.0, x=W * 0.28, rise=20),
                word("?", C.clamp(kk * 3 - 2), H * 0.78, 140, "head", C.RED, 0.0, x=W * 0.74, rise=20),
                n.slam("НЕ СКАЗАНО", kn, H * 0.88, 96),
                n.metka("толкование", "Politonline · 22.12.2016", C.seg(tt, 0.2, 0.6)), C.caption(*CAP68, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, versii), (t_site, site), (t_map, karta), (t_pg, page)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_ver, 0.5), (c_date, 0.4), (t_site, 0.5), (t_map, 0.5), (c_por, 0.4), (c_sir, 0.5), (t_pg, 0.5), (c_nes, 0.4)]), t, dur)


# ═════════════════════════ 22 · Пензенский, 2018 · Аквилон — просто Север · любой · Путина нет ═════════════════════════
@scene("22")
def s22(t, dur):
    c_ist = cue("22", "Историк Пензенский")
    c_god = cue("22", "тысячи восемнадцатом")
    c_in = cue("22", "отвечал иначе")
    c_sev = cue("22", "просто Север")
    c_lub = cue("22", "Любой")
    c_put = cue("22", "Путина в его")
    c_net = cue("22", "разборе нет")
    mp = eur_map(k.EUR, "Finland", "eur_n", t, dur, zoom=0.10, cx=0.55, cy=0.25, sweep=(0.6, 0.4), dark=0.45)
    ki = C.seg(t, c_ist, c_ist + 0.5)
    kg = C.seg(t, c_god, c_god + 0.4)
    kn = C.seg(t, c_in, c_in + 0.3) * (1 - C.seg(t, c_sev - 0.4, c_sev - 0.05))
    ks = C.seg(t, c_sev, c_sev + 0.5)
    kl = C.seg(t, c_lub, c_lub + 0.4)
    kp = C.seg(t, c_put, c_put + 0.4)
    knet = C.seg(t, c_net, c_net + 0.3)
    mp = n.shade(mp, max(0.45 * kn, 0.3 * ks, 0.5 * knet))
    lay = C.layer()
    dd = ImageDraw.Draw(lay)
    for i in range(0, int(H * 0.5)):
        a = int(110 * ks * (1 - i / (H * 0.5)))
        dd.line([(0, i * SS), (W * SS, i * SS)], fill=C.RED + (a,), width=SS)
    lays = [C.done(lay),
            n.siluet_q(ki, W * 0.80, H * 0.50, h=420, name="А. Пензенский", name_k=C.clamp(ki * 1.5 - 0.3)),
            label("ИСТОРИК", ki, H * 0.86, 40, C.WHITE, x=W * 0.80, track=0.6),
            n.plate("2018", kg, W * 0.11, H * 0.30, px=110, sub="ответ"),
            n.slam("ИНАЧЕ", kn, H * 0.5, 170, x=W * 0.52),
            n.slam("ПРОСТО СЕВЕР", ks * (1 - C.seg(t, c_lub - 0.3, c_lub)), H * 0.5, 130, x=W * 0.52),
            n.slam("ЛЮБОЙ", kl * (1 - C.seg(t, c_put - 0.3, c_put)), H * 0.5, 190, x=W * 0.52, color=C.RED),
            n.portret("putin", kp, t, cx=W * 0.42, cy=H * 0.5, h=440, ang=-1.5, rise=120, a=1 - knet * 0.7),
            n.slam("ПУТИНА НЕТ", knet, H * 0.88, 110, x=W * 0.42),
            n.metka("толкование", "А. Пензенский · историк · 2018", C.seg(t, c_ist, c_ist + 0.5)), n.karta_uslovna(1.0)]
    img = lays_over(mp, lays)
    return fin(hits(img, t, [(c_ist, 0.5), (c_god, 0.3), (c_in, 0.4), (c_sev, 0.5), (c_lub, 0.4), (c_put, 0.4), (c_net, 0.5)]), t, dur)


# ═════════════════════════ 23 · Мишель-Анри, июнь 2022 · семь катренов = одна война · Гог и Магог · «серп» = бывший СССР ═════════════════════════
@scene("23")
def s23(t, dur):
    c_mh = cue("23", "Мишель-Анри в июне")
    c_dal = cue("23", "идёт дальше")
    c_sem = cue("23", "семь катренов")
    c_odn = cue("23", "в одну войну")
    c_gog = cue("23", "войной Гога и Магога")
    c_serp = cue("23", "а слово «серп»")
    c_sssr = cue("23", "бывший Советский Союз")
    t_sem = c_sem - 0.1
    t_map = c_serp - 0.1

    def shot(tt, d):
        fc = k.shot_img("shot_michelhenri-20-06-2022.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Michel-Henri · блог", "20 июня 2022", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kd = C.seg(t, c_dal, c_dal + 0.3)
        img = n.shade(img, 0.5 * kd)
        lays = [n.plate("ИЮНЬ 2022", C.seg(tt, 0.2, 0.6), W * 0.11, H * 0.30, px=84, sub="Michel-Henri"),
                n.siluet_q(C.seg(tt, 0.1, 0.6), W * 0.86, H * 0.56, h=360, name="Мишель-Анри", name_k=C.seg(tt, 0.4, 0.9)),
                n.slam("ДАЛЬШЕ ОСТАЛЬНЫХ", kd, H * 0.5, 110, color=ORANGE),
                n.metka("толкование", "Michel-Henri · 20.06.2022", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_MH2, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def sem(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        ks = C.seg(tt, 0.0, 0.9)
        ko = C.seg(t, c_odn, c_odn + 0.5)
        kg = C.seg(t, c_gog, c_gog + 0.4)
        bg = n.shade(bg, 0.4 * kg)
        lays = []
        for i in range(7):
            kk = C.clamp(ks * 7 - i)
            x = W * (0.2 + 0.1 * i)
            lays.append(n.plate("%d" % (i + 1), kk * (1 - ko), x, H * 0.42, px=72, sub="катрен"))
        lays += [n.slam("ОДНА ВОЙНА", ko * (1 - kg), H * 0.5, 150, color=C.RED),
                 n.slam("ГОГ И МАГОГ", kg, H * 0.5, 150, color=C.RED),
                 label("ВОЙНА ИЗ ПИСАНИЯ · В ЕГО ЧТЕНИИ", kg, H * 0.66, 36, C.GREY_L, track=0.5),
                 n.metka("толкование", "Michel-Henri · 20.06.2022", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def sssr(tt, d):
        mp = eur_map(n.EURA, "Russia", "eura", tt, d, zoom=0.08, cx=0.6, cy=0.45, sweep=(0.3, 0.65))
        ks = C.seg(tt, 0.0, 0.4)
        ku = C.seg(t, c_sssr, c_sssr + 0.8)
        lays = [k.country_layer(n.EURA, USSR, ku, color=C.RED, fill_a=75, key="ussr"),
                n.plate("«СЕРП»", ks * (1 - ku), W * 0.5, H * 0.5, px=150, sub="слово старого текста", rise=0),
                n.plate("«СЕРП» = БЫВШИЙ СССР", ku, W * 0.5, H * 0.86, px=64, sub="в его чтении"),
                n.country_label("бывший Советский Союз", ku, *n.EURA.xy(50.0, 62.0), px=40),
                n.metka("толкование", "Michel-Henri · 20.06.2022", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.3 * ks * (1 - ku)), lays)

    fn, tt, d = shots(t, [(0.0, shot), (t_sem, sem), (t_map, sssr)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_mh, 0.4), (c_dal, 0.4), (t_sem, 0.5), (c_odn, 0.5), (c_gog, 0.5), (t_map, 0.5), (c_sssr, 0.5)]), t, dur)


# ═════════════════════════ 24 · финский блог, сентябрь 2017 · у России золотой век · с 2035 ═════════════════════════
@scene("24")
def s24(t, dur):
    c_fin = cue("24", "Финский блог")
    c_sen = cue("24", "сентябрь")
    c_ros = cue("24", "У России впереди")
    c_zol = cue("24", "золотой век")
    c_35 = cue("24", "С две тысячи тридцать пятого")
    t_shk = c_ros - 0.1

    def finl(tt, d):
        mp = eur_map(FIN, "Finland", "fin", tt, d, zoom=0.10, cx=0.5, cy=0.5, sweep=(0.3, 0.55))
        kf = C.seg(tt, 0.0, 0.5)
        ks = C.seg(t, c_sen, c_sen + 0.4)
        lays = [k.country_layer(FIN, ["Finland"], kf, color=C.RED, fill_a=70, key="fin"),
                n.country_label("Финляндия", kf, *FIN.xy(26.0, 64.5), px=40),
                k.pulse(FIN, "Хельсинки", t, kf), K.city_layer(["Хельсинки"], kf, okno=FIN, px=30, side={"Хельсинки": "r"}, color=C.WHITE),
                n.plate("ФИНСКИЙ БЛОГ", kf, W * 0.5, H * 0.14, px=72, sub="dariantotuus"),
                n.plate("3.09.2017", ks, W * 0.5, H * 0.86, px=84, sub="публикация"),
                n.metka("толкование", "финский блог · 3.09.2017", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def shkala(tt, d):
        mp = eur_map(n.EURA, "Russia", "eura", tt, d, zoom=0.08, cx=0.6, cy=0.4, sweep=(0.3, 0.6))
        kr = C.seg(tt, 0.0, 0.5)
        kz = C.seg(t, c_zol, c_zol + 0.4)
        k35 = C.seg(t, c_35, c_35 + 0.5)
        mp = n.shade(mp, 0.45)
        marks = [(0.0, "2017"), (1.0, "2050")]
        if k35 > 0:
            marks.append((18.0 / 33.0, "2035"))
        lays = [k.country_layer(n.EURA, ["Russia"], kr, color=C.RED, fill_a=60, key="rus"),
                k.shkala(C.seg(tt, 0.2, 1.0), marks, y=H * 0.56),
                n.slam("ЗОЛОТОЙ ВЕК", kz, H * 0.28, 130, color=ORANGE),
                n.plate("С 2035 ГОДА", k35, W * 0.5, H * 0.80, px=84, sub="по финскому блогу", color=ORANGE),
                n.metka("толкование", "финский блог · 3.09.2017", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    fn, tt, d = shots(t, [(0.0, finl), (t_shk, shkala)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_fin, 0.5), (c_sen, 0.3), (t_shk, 0.5), (c_zol, 0.5), (c_35, 0.5)]), t, dur)


# ═════════════════════════ 25 · II.68 в 3D (1557) · Аквилон · океан · остров · Лондон · паруса · не с Москвой · одна книга — одно слово ═════════════════════════
@scene("25")
def s25(t, dur):
    c_str = cue("25", "А вот строка")
    c_rezhe = cue("25", "которую вспоминают реже")
    c_vt = cue("25", "Вторая центурия")
    c_kat = cue("25", "катрен шестьдесят восемь")
    c_l1 = cue("25", "Велики будут усилия")
    c_l2 = cue("25", "На океане")
    c_l3 = cue("25", "Власть на")
    c_l4 = cue("25", "Лондон задрожит")
    c_zd = cue("25", "Здесь Север")
    c_lon = cue("25", "Лондоном")
    c_mos = cue("25", "Не с Москвой")
    c_kn = cue("25", "Одна книга")
    c_sl = cue("25", "Одно слово")
    c_kazh = cue("25", "И каждый берёт")
    c_pod = cue("25", "которая ему подходит")
    t_map = c_zd - 0.1
    t_fin = c_kn - 0.1

    def page(tt, d):
        vw = n.view_at(tt, [(0, "ii68"), (c_l1 - 0.3, "ii68t")])
        marks = [("ii68_head", C.seg(t, c_kat, c_kat + 0.4)), ("ii68_1", C.seg(t, c_l1, c_l1 + 0.5)), ("ii68_2", C.seg(t, c_l2, c_l2 + 0.5)),
                 ("ii68_3", C.seg(t, c_l3, c_l3 + 0.5)), ("ii68_4", C.seg(t, c_l4, c_l4 + 0.5))]
        img = n.scan_panel(n.P41, vw, tt, d, marks, title=T41, sub=S41, fly=(26.0, 3.7, 9.0, 2.62), k_in=C.seg(tt, 0.0, 0.45))
        ks = C.seg(t, c_str, c_str + 0.3) * (1 - C.seg(t, c_vt - 0.4, c_vt - 0.05))
        img = n.shade(img, 0.5 * ks)
        lays = [n.slam("ВСПОМИНАЮТ РЕЖЕ", ks, H * 0.5, 110),
                n.plate("II", C.seg(t, c_vt, c_vt + 0.4), W * 0.11, H * 0.30, px=110, sub="центурия"),
                n.plate("68", C.seg(t, c_kat, c_kat + 0.4), W * 0.11, H * 0.52, px=110, sub="катрен"),
                n.metka("текст", "издание 1557 · стр. 41", C.seg(tt, 0.3, 0.8)), C.caption(*CAP41, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        return perevod_lines(img, t, PEREVOD68, [c_l1, c_l2, c_l3, c_l4], dur)

    def london(tt, d):
        mp = eur_map(UK, "United Kingdom", "uk", tt, d, zoom=0.10, cx=0.42, cy=0.45, sweep=(0.2, 0.45))
        ku = C.seg(tt, 0.0, 0.5)
        kl = C.seg(t, c_lon, c_lon + 0.5)
        km = C.seg(t, c_mos, c_mos + 0.4)
        lays = [k.country_layer(UK, ["United Kingdom"], ku, color=C.RED, fill_a=70, key="uk"),
                n.country_label("остров", ku, *UK.xy(-2.0, 55.5), px=36),
                K.line_layer([(-6.0, 62.5), (-2.5, 57.0), (0.2, 52.5)], ku, okno=UK, color=C.RED, width=6, dash=(24, 14)),
                label("ПАРУСА С СЕВЕРА", ku, UK.xy(-7.0, 57.5)[1], 32, C.GREY_L, x=UK.xy(-7.0, 57.5)[0] - 120, track=0.5),
                k.pulse(UK, "Лондон", t, kl), K.city_layer(["Лондон"], kl, okno=UK, px=44, side={"Лондон": "r"}, color=C.WHITE),
                n.plate("СЕВЕР · ОСТРОВ · ЛОНДОН", C.seg(tt, 0.2, 0.6), W * 0.5, H * 0.14, px=64, sub="в этой строке"),
                n.slam("НЕ С МОСКВОЙ", km, H * 0.86, 120, color=C.RED),
                n.metka("текст", "издание 1557 · стр. 41", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.35 * km), lays)

    def kniga(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5 + 300 * math.sin(tt * 0.9), -200, r=1500, dark=0.35, cone=0.7)
        kk = C.seg(t, c_kn, c_kn + 0.4)
        ks = C.seg(t, c_sl, c_sl + 0.4)
        kz = C.seg(t, c_kazh, c_kazh + 0.9)
        kp = C.seg(t, c_pod, c_pod + 0.4)
        cards = [("1557_p85.jpg", (40, 780, 1000, 1360), -3.0, W * 0.25), ("1568_pis1.jpg", (430, 1300, 2000, 2300), 2.0, W * 0.5), ("1557_p41.jpg", (40, 370, 1020, 950), -1.5, W * 0.75)]
        lays = [n.slam("ОДНА КНИГА", kk * (1 - C.seg(t, c_sl - 0.3, c_sl)), H * 0.5, 150), n.slam("ОДНО СЛОВО", ks * (1 - C.seg(t, c_kazh - 0.4, c_kazh - 0.05)), H * 0.5, 150, color=C.RED)]
        for i, (nm, box, rot, cx) in enumerate(cards):
            kc = C.clamp(kz * 3 - i)
            if kc > 0:
                im = n._scan(nm).crop(box)
                card = n._fit(im, (380, 470), top=0.0)
                lays.append(V.card_layer(card, cx, H * 0.46 + (1 - C.out_cubic(kc)) * 90, scale=0.96 + 0.04 * kc, rot=rot, a=C.clamp(kc * 2), shadow=True))
        lays += [word("АКВИЛОН", kz, H * 0.86, 90, "head", C.WHITE, 0.12, rise=20),
                 label("КАЖДЫЙ БЕРЁТ ТУ СТРОКУ, КОТОРАЯ ЕМУ ПОДХОДИТ", kp, H * 0.93, 32, C.GREY_L, track=0.5),
                 n.metka("толкование", "одно слово — три чтения", kz)]
        return lays_over(n.shade(bg, 0.3 * (kk + ks) * (1 - kz)), lays)

    fn, tt, d = shots(t, [(0.0, page), (t_map, london), (t_fin, kniga)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_str, 0.4), (c_vt, 0.3), (c_kat, 0.3), (c_l1, 0.4), (c_l2, 0.3), (c_l3, 0.3), (c_l4, 0.4), (t_map, 0.5), (c_lon, 0.4), (c_mos, 0.5), (t_fin, 0.5), (c_sl, 0.4), (c_kazh, 0.4)]), t, dur, fo=0.4)


# ═══════════════════════════════════════════ ОТРЕЗОК 4 · сцены 26–32 · эпизод 4 «Чего нет в письме» (07.12) ═══════════════════════════════════════════
K.CITIES.update({"Харьков": (36.23, 49.99), "Белгород": (36.59, 50.60), "Воронеж": (39.20, 51.67)})
CAP_NEWS = ("news.ru", "12 февраля 2026", "снимок страницы")
CAP_AIF = ("Аргументы и факты · aif.ru", "19 февраля 2026", "снимок страницы")
CAP_LEPL = ("Ле Пеллетье, «Les Oracles de Michel de Nostredame» · письмо Генриху II", "Париж, 1867 · fr.wikisource", "снимок страницы")
PAR = K.Okno(lon=(18.0, 62.0), lat=(42.0, 62.0))       # 50-я параллель: Киев · Харьков · Белгород · Воронеж · Москва на 55-й


def parallel_layer(okno, lat, k, color=C.RED, width=6, dash=(26, 16)):
    pts = [(okno.lon[0] + i * (okno.lon[1] - okno.lon[0]) / 24.0, lat) for i in range(25)]
    return K.line_layer(pts, k, okno=okno, color=color, width=width, dash=dash)


def text_card(lines, k, cx, cy, w=760, px=(56, 30), rot=0.0, rise=60.0):
    """карточка-заголовок ролика/канала: тёмная плашка с названием и подписью (видео и звука чужого нет — только название)"""
    if k <= 0:
        return None
    kk = C.out_cubic(C.clamp(k))
    h = px[0] * 1.6 + px[1] * 1.4 * (len(lines) - 1) + 60
    card = Image.new("RGB", (w, int(h)), (18, 18, 22))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, 10, h], fill=C.RED)
    y = 24
    for i, ln in enumerate(lines):
        f = C.font("head" if i == 0 else "head_l", px[0] if i == 0 else px[1])
        d.text((36, y), ln, font=f, fill=(240, 238, 234) if i == 0 else (160, 160, 166))
        y += (px[0] * 1.4 if i == 0 else px[1] * 1.4)
    return V.card_layer(card, cx, cy + (1 - kk) * rise, scale=0.96 + 0.04 * kk, rot=rot, a=C.clamp(k * 2), shadow=True)


# ═════════════════════════ 26 · 12.02.2026 · нейросеть расшифровала · три кодовых имени · 50-я параллель · золотой век ═════════════════════════
@scene("26")
def s26(t, dur):
    c_date = cue("26", "Двенадцатого февраля")
    c_izd = cue("26", "российские издания")
    c_ney = cue("26", "нейросеть расшифровала")
    c_prog = cue("26", "Программа с его именем")
    c_tri = cue("26", "три кодовых имени")
    c_akv = cue("26", "Аквилон")
    c_sla = cue("26", "Славония")
    c_roz = cue("26", "Роза")
    c_mesto = cue("26", "особое место на карте")
    c_par = cue("26", "пятидесятую параллель")
    c_vper = cue("26", "Впереди")
    c_zol = cue("26", "золотой век")
    t_shot = c_izd - 0.1
    t_map = c_tri - 0.1

    def date(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        lays = [V.card_layer(n._shot("shot_newsru-12-02-2026.jpg", 0.0), W * 0.80, H * 0.52 + (1 - C.out_cubic(C.seg(tt, 0.2, 0.7))) * 80, scale=0.9, rot=3.0, a=C.clamp(C.seg(tt, 0.2, 0.7) * 2)) if tt > 0.2 else None,
                n.plate("12.02.2026", C.seg(tt, 0.0, 0.4), W * 0.38, H * 0.5, px=130, sub="российские издания", rise=0),
                n.metka("слух", "нейросеть · news.ru · 12.02.2026", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def shot(tt, d):
        fc = k.shot_img("shot_newsru-12-02-2026.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "news.ru", "12 февраля 2026", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kn = C.seg(t, c_ney, c_ney + 0.3)
        kp = C.seg(t, c_prog, c_prog + 0.4)
        img = n.shade(img, 0.55 * kn)
        g = C.seg(t, c_ney, c_ney + 0.12) * (1 - C.seg(t, c_ney + 0.12, c_ney + 0.35))
        if g > 0:
            img = fx.glitch(img, 0.8 * g, seed=int(t * 7) % 9 + 1)
        lays = [n.slam("НЕЙРОСЕТЬ РАСШИФРОВАЛА", kn * (1 - kp), H * 0.5, 100, color=C.RED),
                n.plate("NOSTRADAMUS", kp, W * 0.5, H * 0.14, px=72, sub="программа с его именем"),
                n.metka("слух", "нейросеть · news.ru · 12.02.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_NEWS, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def karta(tt, d):
        mp = eur_map(n.EURA, "Russia", "eura", tt, d, zoom=0.09, cx=0.6, cy=0.42, sweep=(0.3, 0.65))
        kr = C.seg(tt, 0.0, 0.5)
        ka = C.seg(t, c_akv, c_akv + 0.4)
        ks = C.seg(t, c_sla, c_sla + 0.4)
        kz = C.seg(t, c_roz, c_roz + 0.4)
        km = C.seg(t, c_mesto, c_mesto + 0.3)
        kp = C.seg(t, c_par, c_par + 0.6)
        kv = C.seg(t, c_vper, c_vper + 0.3)
        kg = C.seg(t, c_zol, c_zol + 0.4)
        mp = n.shade(mp, max(0.3 * km, 0.4 * kg))
        lays = [k.country_layer(n.EURA, ["Russia"], kr, color=C.RED, fill_a=60, key="rus"),
                n.plate("ТРИ КОДОВЫХ ИМЕНИ", kr * (1 - ka), W * 0.5, H * 0.14, px=72, sub="по версии машины"),
                n.epoha_card("karta_1569.jpg", km * (1 - C.seg(t, c_vper, c_vper + 0.3)), t, cx=W * 0.16, cy=H * 0.76, w=300, rot=-3.0, rise=90),
                n.portret("nostr1666", kr * (1 - ka), t, cx=W * 0.84, cy=H * 0.56, h=400, ang=2.0, rise=100),
                n.plate("АКВИЛОН", ka, W * 0.22, H * 0.32, px=84, sub="имя 1"),
                n.plate("СЛАВОНИЯ", ks, W * 0.46, H * 0.32, px=84, sub="имя 2"),
                n.plate("РОЗА", kz, W * 0.70, H * 0.32, px=84, sub="имя 3"),
                parallel_layer(n.EURA, 50.0, kp),
                label("50-Я ПАРАЛЛЕЛЬ", kp, n.EURA.xy(60.0, 50.0)[1] - 24, 40, C.WHITE, x=n.EURA.xy(56.0, 50.0)[0], track=0.5),
                n.slam("ОСОБОЕ МЕСТО", km * (1 - kp), H * 0.56, 110),
                n.slam("ЗОЛОТОЙ ВЕК", kg, H * 0.62, 150, color=ORANGE),
                label("ПО ВЕРСИИ МАШИНЫ", kv, H * 0.80, 36, C.GREY_L, track=0.6),
                n.metka("слух", "нейросеть NOSTRADAMUS · 2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    fn, tt, d = shots(t, [(0.0, date), (t_shot, shot), (t_map, karta)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_date, 0.5), (t_shot, 0.5), (c_ney, 0.6), (c_prog, 0.3), (t_map, 0.5), (c_akv, 0.4), (c_sla, 0.4), (c_roz, 0.4), (c_mesto, 0.3), (c_par, 0.5), (c_zol, 0.5)]), t, dur)


# ═════════════════════════ 27 · за недели · параллель по карте: Киев · Харьков · Белгород · Воронеж · ролик: не жертва, а спаситель · письмо · Путина нет ни разу ═════════════════════════
@scene("27")
def s27(t, dur):
    c_raz = cue("27", "Версия разошлась")
    c_zhur = cue("27", "Журналисты проложили")
    c_kiev = cue("27", "Киев")
    c_har = cue("27", "Харьков")
    c_bel = cue("27", "Белгород")
    c_vor = cue("27", "Воронеж")
    c_sen = cue("27", "В сентябре")
    c_rol = cue("27", "вышел ролик")
    c_nezh = cue("27", "не жертва")
    c_spas = cue("27", "а спаситель")
    c_ut = cue("27", "И уточнение")
    c_pis = cue("27", "говорится в письме")
    c_im = cue("27", "Имени Путина")
    c_net = cue("27", "в ролике нет")
    c_niraz = cue("27", "Ни разу")
    t_map = c_zhur - 0.1
    t_rol = c_sen - 0.1
    t_pis = c_ut - 0.1
    t_im = c_im - 0.1

    def nedeli(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kk = C.seg(tt, 0.0, 0.9)
        lays = []
        for i, (nm, rot, cx, cy) in enumerate([("shot_newsru-12-02-2026.jpg", -3.0, W * 0.34, H * 0.44), ("shot_aif-19-02-2026.jpg", 2.0, W * 0.66, H * 0.44)]):
            kc = C.clamp(kk * 3 - i)
            if kc > 0:
                card = n._shot(nm, 0.0)
                lays.append(V.card_layer(card, cx, cy + (1 - C.out_cubic(kc)) * 90, scale=0.96 + 0.04 * kc, rot=rot, a=C.clamp(kc * 2), shadow=True))
        lays += [n.slam("ЗА НЕДЕЛИ", C.seg(t, c_raz + 0.3, c_raz + 0.6), H * 0.86, 110, color=C.RED),
                 n.metka("слух", "пересказы прессы · февраль 2026", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def karta(tt, d):
        mp = eur_map(PAR, "Ukraine", "par", tt, d, zoom=0.10, cx=0.45, cy=0.5, sweep=(0.3, 0.6))
        kl = C.seg(tt, 0.0, 0.8)
        lays = [parallel_layer(PAR, 50.0, kl), label("50°", kl, PAR.xy(60.0, 50.0)[1] - 20, 40, C.WHITE, x=PAR.xy(59.0, 50.0)[0], track=0.3)]
        for nm, c, side in (("Киев", c_kiev, "l"), ("Харьков", c_har, "r"), ("Белгород", c_bel, "r"), ("Воронеж", c_vor, "r")):
            kc = C.seg(t, c, c + 0.4)
            lays += [k.pulse(PAR, nm, t, kc), K.city_layer([nm], kc, okno=PAR, px=36, side={nm: side}, color=C.WHITE)]
        lays += [n.plate("ПАРАЛЛЕЛЬ ПО КАРТЕ", kl, W * 0.5, H * 0.14, px=64, sub="как проложили журналисты"),
                 n.metka("толкование", "пресса · февраль 2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def rolik(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kr = C.seg(t, c_rol, c_rol + 0.5)
        kn = C.seg(t, c_nezh, c_nezh + 0.4)
        ks = C.seg(t, c_spas, c_spas + 0.4)
        bg = n.shade(bg, 0.35 * max(kn, ks))
        import m as _m
        lays = [n.plate("СЕНТЯБРЬ 2026", C.seg(tt, 0.0, 0.4) * (1 - kr), W * 0.5, H * 0.5, px=110, sub="вышел ролик", rise=0),
                text_card(["NOSTRADAMUS TV", "ролик · сентябрь 2026 · видео и звук чужие — не показываем"], kr, W * 0.5, H * 0.36, w=900, rot=-1.5),
                n.portret("nostr1666", kn, t, cx=W * 0.14, cy=H * 0.60, h=380, ang=-2.0, rise=100),
                n.epoha_card("karta_1570.jpg", ks, t, cx=W * 0.86, cy=H * 0.60, w=340, rot=3.0, rise=90)]
        lays += _m.big_date("ЖЕРТВА", kn * (1 - C.seg(t, c_spas - 0.15, c_spas + 0.1)), strike=C.seg(t, c_nezh + 0.15, c_nezh + 0.5), sub="Россия в этой расшифровке", y=H * 0.68, px=130)
        lays += [n.slam("СПАСИТЕЛЬ", ks, H * 0.72, 150, color=ORANGE),
                 n.metka("слух", "NOSTRADAMUS TV · сентябрь 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def pismo(tt, d):
        vw = n.view_at(tt, [(0, "pis1b")])
        img = n.scan_panel(n.PIS1, vw, tt, d, [], title=T68, sub=S68a + " · уточнение", fly=(18.0, 3.1, 8.0, 2.6), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("УТОЧНЕНИЕ", C.seg(tt, 0.1, 0.5), W * 0.5, H * 0.14, px=72, sub="о 50-й параллели — в письме Генриху II"),
                n.metka("слух", "по словам ролика", C.seg(tt, 0.2, 0.6)), C.caption(*CAP68, k=1.0)]
        return lays_over(img, lays)

    def imeni(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kp = C.seg(tt, 0.0, 0.5)
        kn = C.seg(t, c_net, c_net + 0.4)
        kr = C.seg(t, c_niraz, c_niraz + 0.3)
        bg = n.shade(bg, 0.45 * kr)
        lays = [n.portret("putin", kp, t, cx=W * 0.5, cy=H * 0.46, h=520, ang=0.0, rise=120, a=1 - 0.6 * kn),
                n.plate("ИМЕНИ НЕТ", kn * (1 - kr), W * 0.5, H * 0.86, px=96, sub="в ролике"),
                n.slam("НИ РАЗУ", kr, H * 0.5, 190, color=C.RED),
                n.plate("0", kr, W * 0.5, H * 0.84, px=110, sub="упоминаний"),
                n.metka("слух", "NOSTRADAMUS TV · сентябрь 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    fn, tt, d = shots(t, [(0.0, nedeli), (t_map, karta), (t_rol, rolik), (t_pis, pismo), (t_im, imeni)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_raz, 0.4), (t_map, 0.5), (c_kiev, 0.3), (c_har, 0.3), (c_bel, 0.3), (c_vor, 0.3), (t_rol, 0.5), (c_rol, 0.3), (c_nezh, 0.4), (c_spas, 0.5), (t_pis, 0.5), (t_im, 0.5), (c_net, 0.4), (c_niraz, 0.6)]), t, dur)


# ═════════════════════════ 28 · мы открыли письмо · 1568 и перепечатка XIX века · «50-й и 52-й градус высоты» · градусов два · «параллели» нет ═════════════════════════
@scene("28")
def s28(t, dur):
    c_otk = cue("28", "Мы открыли письмо")
    c_izd = cue("28", "Издание тысяча")
    c_per = cue("28", "и перепечатку")
    c_chis = cue("28", "Число пятьдесят там есть")
    c_fr = cue("28", "Фраза такая")
    c_ost = cue("28", "оставляя")
    c_52 = cue("28", "и пятьдесят второй")
    c_dva = cue("28", "Градусов два")
    c_sl = cue("28", "И слова")
    c_net = cue("28", "нет")
    t_per = c_per - 0.1
    t_fr = c_fr - 0.1

    def p1568(tt, d):
        vw = n.view_at(tt, [(0, "pis1b")])
        img = n.scan_panel(n.PIS1, vw, tt, d, [], title=T68, sub="Письмо Генриху II · 1568", fly=(-24.0, 3.5, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ko = C.seg(t, c_otk, c_otk + 0.3) * (1 - C.seg(t, c_izd - 0.4, c_izd - 0.05))
        img = n.shade(img, 0.5 * ko)
        lays = [n.slam("ОТКРЫЛИ ПИСЬМО", ko, H * 0.5, 120),
                n.portret("henri2", C.seg(t, c_izd, c_izd + 0.5), t, cx=W * 0.86, cy=H * 0.54, h=420, ang=2.0, rise=100),
                n.epoha_card("salon_dom.jpg", C.seg(t, c_izd + 0.3, c_izd + 0.8), t, cx=W * 0.14, cy=H * 0.56, w=260, rot=-3.0, rise=80),
                n.plate("1568", C.seg(t, c_izd, c_izd + 0.4), W * 0.11, H * 0.30, px=110, sub="издание · Лион"),
                n.metka("текст", "письмо Генриху II · 1568", C.seg(tt, 0.2, 0.6)), C.caption(*CAP68, k=1.0)]
        return lays_over(img, lays)

    def p1867(tt, d):
        fc = k.shot_img("shot_wikisource-lepelletier-lettre-henri2.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Ле Пеллетье · 1867", "письмо Генриху II · перепечатка", fly=(22.0, 3.2, 9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kc = C.seg(t, c_chis, c_chis + 0.5)
        lays = [n.plate("XIX ВЕК", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=84, sub="перепечатка · 1867"),
                n.portret("cesar", C.seg(tt, 0.3, 0.8) * (1 - kc), t, cx=W * 0.86, cy=H * 0.54, h=400, ang=2.0, rise=100),
                n.plate("50", kc, W * 0.5, H * 0.5, px=220, sub="число в письме есть", rise=0),
                n.metka("текст", "Ле Пеллетье · 1867", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_LEPL, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(n.shade(img, 0.4 * kc), lays)

    def fraza(tt, d):
        vw = n.view_at(tt, [(0, "pis1")])
        img = n.scan_panel(n.PIS1, vw, tt, d, [], title=T68, sub="Письмо Генриху II · градусы", fly=(-8.0, 2.7, 6.0, 2.6), k_in=C.seg(tt, 0.0, 0.35))
        kq = C.seg(t, c_ost, c_ost + 1.6)
        k50 = C.seg(t, c_ost + 0.3, c_ost + 0.7)
        k52 = C.seg(t, c_52, c_52 + 0.4)
        kd = C.seg(t, c_dva, c_dva + 0.3)
        kn = C.seg(t, c_net, c_net + 0.3)
        img = n.shade(img, max(0.45, 0.6 * kd, 0.6 * kn))
        import m as _m
        lays = [n.plate("50°", k50 * (1 - kd), W * 0.36, H * 0.30, px=130, sub="пятидесятый градус высоты"),
                n.plate("52°", k52 * (1 - kd), W * 0.64, H * 0.30, px=130, sub="пятьдесят второй"),
                n.slam("ГРАДУСОВ ДВА", kd * (1 - C.seg(t, c_sl - 0.4, c_sl - 0.05)), H * 0.5, 150),
                n.metka("текст", "письмо Генриху II · по переводу", C.seg(tt, 0.1, 0.5)), C.caption(*CAP68, k=1.0)]
        lays += _m.big_date("«ПАРАЛЛЕЛЬ»", C.seg(t, c_sl, c_sl + 0.4), strike=C.seg(t, c_net, c_net + 0.4), sub="этого слова в фразе нет", y=H * 0.5, px=150)
        img = lays_over(img, lays)
        if kq > 0 and kd <= 0:
            img = _m.bottom_shade(img, 420, 0.5)
            img = lays_over(img, n.perevod("«…оставляя пятидесятый и пятьдесят второй градус высоты».", kq, t, y=PEREVOD_Y, px=44, head="ПИСЬМО ГЕНРИХУ II · ПЕРЕВОД НАШ"))
        return img

    fn, tt, d = shots(t, [(0.0, p1568), (t_per, p1867), (t_fr, fraza)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_otk, 0.5), (c_izd, 0.3), (t_per, 0.5), (c_chis, 0.4), (t_fr, 0.5), (c_52, 0.3), (c_dva, 0.5), (c_sl, 0.3), (c_net, 0.5)]), t, dur)


# ═════════════════════════ 29 · Славонию искали отдельно · поиск по письму · НАЙДЕНО: 0 · ни в старом, ни в перепечатке ═════════════════════════
@scene("29")
def s29(t, dur):
    c_sla = cue("29", "Славонию мы искали")
    c_ne = cue("29", "не нашли")
    c_st = cue("29", "Ни в старом")
    c_per = cue("29", "ни в перепечатке")
    vw = n.view_at(t, [(0, "pis2"), (c_st, "pis1")])
    img = n.scan_panel(n.PIS1 if t >= c_st + 0.45 else n.PIS2, vw, t, dur, [], title=T68, sub="Письмо Генриху II · поиск", fly=(14.0, 2.9, 6.0, 2.6), k_in=C.seg(t, 0.0, 0.4))
    img = n.shade(img, 0.55)
    kt = C.seg(t, c_sla + 0.2, c_sla + 1.4)
    kf = C.seg(t, c_ne, c_ne + 0.4)
    ks = C.seg(t, c_st, c_st + 0.4)
    kp = C.seg(t, c_per, c_per + 0.4)
    lays = [n.portret("nostr1666", ks, t, cx=W * 0.86, cy=H * 0.40, h=340, ang=2.0, rise=80),
            k.search_field("ESCLAVONIE", kt, t, y=H * 0.36, w=1200, px=64),
            k.found(0, kf, y=H * 0.56, color=C.RED, px=200),
            n.plate("1568 · НЕТ", ks, W * 0.32, H * 0.78, px=64, sub="старое издание", color=C.RED),
            n.plate("1867 · НЕТ", kp, W * 0.68, H * 0.78, px=64, sub="перепечатка", color=C.RED),
            n.metka("текст", "письмо Генриху II · 1568 и 1867", C.seg(t, 0.2, 0.6)), C.caption(*CAP68, k=1.0)]
    img = lays_over(img, lays)
    return fin(hits(img, t, [(c_sla, 0.4), (c_ne, 0.5), (c_st, 0.3), (c_per, 0.3)]), t, dur)


# ═════════════════════════ 30 · 19.02.2026 · Пензенский в АиФ · компилирует, а не анализирует · год произвольно · Москва на 55-й, не на 50-й ═════════════════════════
@scene("30")
def s30(t, dur):
    c_date = cue("30", "Девятнадцатого февраля")
    c_ist = cue("30", "историк Пензенский")
    c_aif = cue("30", "в газете")
    c_mash = cue("30", "Машина")
    c_komp = cue("30", "компилирует")
    c_nean = cue("30", "а не анализирует")
    c_god = cue("30", "Год в её прогнозе")
    c_proiz = cue("30", "произвольно")
    c_geo = cue("30", "И география не сходится")
    c_msk = cue("30", "Москва лежит")
    c_55 = cue("30", "пятьдесят пятой")
    c_ne50 = cue("30", "Не на пятидесятой")
    t_aif = c_aif - 0.1
    t_mash = c_mash - 0.1
    t_map = c_geo - 0.1

    def intro(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        ki = C.seg(t, c_ist, c_ist + 0.5)
        lays = [V.card_layer(n._shot("shot_newsru-12-02-2026.jpg", 0.0), W * 0.10, H * 0.56 + (1 - C.out_cubic(C.seg(tt, 0.3, 0.8))) * 80, scale=0.6, rot=-3.0, a=C.clamp(C.seg(tt, 0.3, 0.8) * 2) * (1 - ki)) if tt > 0.3 and ki < 1 else None,
                n.plate("19.02.2026", C.seg(tt, 0.0, 0.4), W * 0.5 if ki <= 0 else W * 0.32, H * 0.5, px=110, sub="ответ нейросети", rise=0),
                n.siluet_q(ki, W * 0.68, H * 0.48, h=440, name="А. Пензенский", name_k=C.clamp(ki * 1.5 - 0.3)),
                label("ИСТОРИК", ki, H * 0.86, 40, C.WHITE, x=W * 0.68, track=0.6),
                n.metka("толкование", "А. Пензенский · АиФ · 19.02.2026", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def aif(tt, d):
        fc = k.shot_img("shot_aif-19-02-2026.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "aif.ru", "19 февраля 2026", fly=(-22.0, 3.2, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("АРГУМЕНТЫ И ФАКТЫ", C.seg(tt, 0.2, 0.6), W * 0.5, H * 0.14, px=64, sub="газета · 19.02.2026"),
                n.metka("толкование", "А. Пензенский · АиФ · 19.02.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_AIF, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def mashina(tt, d):
        bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
        bg = fx.lampa(bg, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
        kk = C.seg(t, c_komp, c_komp + 0.4)
        kn = C.seg(t, c_nean, c_nean + 0.4)
        kg = C.seg(t, c_god, c_god + 0.4)
        kp = C.seg(t, c_proiz, c_proiz + 0.4)
        import m as _m
        lays = [n.plate("МАШИНА", C.seg(tt, 0.0, 0.4) * (1 - kk), W * 0.5, H * 0.5, px=130, sub="по его словам", rise=0),
                n.epoha_card("pechat_stradanus.jpg", kk * (1 - kg), t, cx=W * 0.16, cy=H * 0.52, w=360, rot=-3.0, rise=90),
                n.slam("КОМПИЛИРУЕТ", kk * (1 - C.seg(t, c_god - 0.3, c_god)), H * 0.40, 130)]
        lays += _m.big_date("АНАЛИЗИРУЕТ", kn * (1 - C.seg(t, c_god - 0.3, c_god)), strike=C.clamp(kn * 1.5 - 0.3), sub="— нет", y=H * 0.66, px=130)
        lays += [n.plate("2027", kg, W * 0.5, H * 0.42, px=150, sub="год в прогнозе машины", color=GREY_M),
                 n.slam("ВЗЯТ ПРОИЗВОЛЬНО", kp, H * 0.70, 110, color=C.RED),
                 n.metka("толкование", "А. Пензенский · АиФ · 19.02.2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * kp), lays)

    def karta(tt, d):
        mp = eur_map(PAR, "Russia", "par_m", tt, d, zoom=0.10, cx=0.5, cy=0.3, sweep=(0.4, 0.6))
        kg = C.seg(tt, 0.0, 0.3)
        km = C.seg(t, c_msk, c_msk + 0.5)
        k55 = C.seg(t, c_55, c_55 + 0.6)
        k50 = C.seg(t, c_ne50, c_ne50 + 0.6)
        lays = [n.slam("НЕ СХОДИТСЯ", kg * (1 - km), H * 0.5, 130, color=C.RED),
                k.pulse(PAR, "Москва", t, km), K.city_layer(["Москва"], km, okno=PAR, px=44, side={"Москва": "r"}, color=C.WHITE),
                parallel_layer(PAR, 55.75, k55, color=C.WHITE, width=5, dash=(20, 12)),
                label("55°", k55, PAR.xy(60.0, 55.75)[1] - 20, 44, C.WHITE, x=PAR.xy(59.0, 55.75)[0], track=0.3),
                parallel_layer(PAR, 50.0, k50, color=C.RED),
                label("50°", k50, PAR.xy(60.0, 50.0)[1] - 20, 44, C.RED, x=PAR.xy(59.0, 50.0)[0], track=0.3),
                n.plate("МОСКВА — 55-Я ПАРАЛЛЕЛЬ", k55, W * 0.40, H * 0.14, px=60, sub="не пятидесятая"),
                n.slam("НЕ НА 50-Й", k50, H * 0.86, 110, color=C.RED),
                n.metka("толкование", "А. Пензенский · АиФ · 19.02.2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.35 * kg * (1 - km)), lays)

    fn, tt, d = shots(t, [(0.0, intro), (t_aif, aif), (t_mash, mashina), (t_map, karta)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_date, 0.5), (c_ist, 0.4), (t_aif, 0.5), (t_mash, 0.5), (c_komp, 0.4), (c_nean, 0.4), (c_god, 0.3), (c_proiz, 0.5), (t_map, 0.5), (c_msk, 0.3), (c_55, 0.4), (c_ne50, 0.5)]), t, dur)


# ═════════════════════════ 31 · «Запретные рукописи» · мода на заголовки «ИИ расшифровал пророка» · вывод скептический ═════════════════════════
@scene("31")
def s31(t, dur):
    c_fr = cue("31", "Французский канал")
    c_zap = cue("31", "Запретные рукописи")
    c_moda = cue("31", "разобрал саму")
    c_zag = cue("31", "искусственный интеллект")
    c_vyv = cue("31", "Вывод у него")
    c_sk = cue("31", "скептический")
    mp = eur_map(n.FRA, "France", "fra", t, dur, zoom=0.10, cx=0.4, cy=0.55, sweep=(0.2, 0.5))
    kf = C.seg(t, c_fr, c_fr + 0.5)
    kz = C.seg(t, c_zap, c_zap + 0.5)
    km = C.seg(t, c_moda, c_moda + 0.4)
    kg = C.seg(t, c_zag, c_zag + 1.0)
    kv = C.seg(t, c_vyv, c_vyv + 0.3)
    ks = C.seg(t, c_sk, c_sk + 0.4)
    mp = n.shade(mp, max(0.3 * km, 0.5 * ks))
    lays = [k.country_layer(n.FRA, ["France"], kf, color=C.RED, fill_a=60, key="fra"),
            n.country_label("Франция", kf, *n.FRA.xy(2.2, 47.0), px=36),
            text_card(["MANUSCRITS INTERDITS", "«Запретные рукописи» · канал · видео и звук чужие — не показываем"], kz, W * 0.68, H * 0.30, w=900, rot=1.5),
            n.plate("МОДА НА ЗАГОЛОВКИ", km * (1 - C.seg(t, c_zag - 0.3, c_zag)), W * 0.5, H * 0.62, px=72, sub="разбор канала")]
    for i in range(3):
        kk = C.clamp(kg * 3 - i) * (1 - kv)
        lays.append(n.plate("«ИИ РАСШИФРОВАЛ ПРОРОКА»", kk, W * 0.64 + (i - 1) * 40, H * 0.46 + i * 118, px=48, sub="заголовок"))
    lays += [n.portret("nostr1666", kg * (1 - kv), t, cx=W * 0.14, cy=H * 0.56, h=380, ang=-2.0, rise=100),
             n.slam("СКЕПТИЧЕСКИ", ks, H * 0.84, 130, color=ORANGE, x=W * 0.60),
             label("ВЫВОД КАНАЛА", kv, H * 0.94, 32, C.GREY_L, x=W * 0.60, track=0.6),
             n.metka("толкование", "Manuscrits Interdits · скептики", C.seg(t, c_zap, c_zap + 0.5)), n.karta_uslovna(1.0)]
    img = lays_over(mp, lays)
    return fin(hits(img, t, [(c_fr, 0.4), (c_zap, 0.5), (c_moda, 0.3), (c_zag, 0.4), (c_zag + 0.33, 0.3), (c_zag + 0.66, 0.3), (c_vyv, 0.3), (c_sk, 0.5)]), t, dur)


# ═════════════════════════ 32 · ИТАК · чек-лист: Аквилон есть · третий король есть · 50-й градус есть, но другая фраза · Славония нет · параллель нет · метки ═════════════════════════
@scene("32")
def s32(t, dur):
    c_itak = cue("32", "Итак")
    c_akv = cue("32", "Аквилон в тексте есть")
    c_tr = cue("32", "Третий северный король есть")
    c_50 = cue("32", "Пятидесятый градус есть")
    c_no = cue("32", "но в другой фразе")
    c_sla = cue("32", "Славонии и параллели")
    c_ne = cue("32", "не нашли")
    c_met = cue("32", "Метка у версии нейросети")
    c_sluh = cue("32", "слух")
    c_ist = cue("32", "У ответа историка")
    c_tolk = cue("32", "толкование")
    c_obe = cue("32", "Вы видели обе")
    vw = n.view_at(t, [(0, "pis1")])
    img = n.scan_panel(n.PIS1, vw, t, dur, [("pis1_aquilon", C.seg(t, c_akv, c_akv + 0.5))], title=T68, sub="Письмо Генриху II · итог", fly=(16.0, 3.0, 4.0, 2.56), k_in=C.seg(t, 0.0, 0.4))
    ki = C.seg(t, c_itak, c_itak + 0.3) * (1 - C.seg(t, c_akv - 0.4, c_akv - 0.05))
    img = n.shade(img, max(0.6 * ki, 0.74 * C.seg(t, c_akv, c_akv + 0.5)))
    rows = [("АКВИЛОН", "ЕСТЬ", C.WHITE, c_akv), ("ТРЕТИЙ СЕВЕРНЫЙ КОРОЛЬ", "ЕСТЬ", C.WHITE, c_tr),
            ("50-Й ГРАДУС", "ЕСТЬ · ДРУГАЯ ФРАЗА", ORANGE, c_50), ("СЛАВОНИЯ", "НЕТ", C.RED, c_sla), ("ПАРАЛЛЕЛЬ", "НЕТ", C.RED, c_sla + 0.35)]
    lays = [n.slam("ИТАК", ki, H * 0.5, 190)]
    ko = C.seg(t, c_obe, c_obe + 0.4)
    for i, (name, res, col, c) in enumerate(rows):
        kk = C.seg(t, c, c + 0.4) * (1 - ko)
        if kk <= 0:
            continue
        y = H * 0.20 + i * 120
        kr = (C.seg(t, c + 0.25, c + 0.6) if i < 2 else (C.seg(t, c_no, c_no + 0.4) if i == 2 else C.seg(t, c_ne, c_ne + 0.4))) * (1 - ko)
        lays += [label(name, kk, y, 44, C.WHITE, x=SAFE_X + 40, anchor="ls", track=0.4),
                 label(res, kr, y, 44, col, x=W - SAFE_X - 40, anchor="rs", track=0.4),
                 red_line(C.clamp(kk * 1.5 - 0.5), SAFE_X + 40, W - SAFE_X - 40, y + 18, 2, a=90)]
    km = C.seg(t, c_met, c_met + 0.4)
    ks = C.seg(t, c_sluh, c_sluh + 0.4)
    kt = C.seg(t, c_tolk, c_tolk + 0.4)
    lays += [n.metka("слух", "нейросеть NOSTRADAMUS · 2026", ks, x=W * 0.46, y=H * 0.80),
             n.metka("толкование", "А. Пензенский · историк · 2026", kt, x=W * 0.92, y=H * 0.80),
             label("МЕТКИ ВЕРСИЙ", km, H * 0.76, 32, C.GREY_L, track=0.6),
             n.portret("cesar", ko, t, cx=W * 0.14, cy=H * 0.50, h=380, ang=-2.0, rise=100),
             n.slam("ВЫ ВИДЕЛИ ОБЕ", ko, H * 0.5, 120)]
    img = lays_over(n.shade(img, 0.4 * ko), lays)
    return fin(hits(img, t, [(c_itak, 0.5), (c_akv, 0.4), (c_tr, 0.3), (c_50, 0.3), (c_no, 0.3), (c_sla, 0.3), (c_ne, 0.5), (c_met, 0.3), (c_sluh, 0.4), (c_tolk, 0.4), (c_obe, 0.5)]), t, dur, fo=0.4)


# ═══════════════════════════════════════════ ОТРЕЗОК 5 · сцены 33–42 · эпизод 5 «Числа: двадцать семь лет и девяносто девятый год» (07.12) ═══════════════════════════════════════════
CAP38 = ("Les Prophéties · Лион, 1568", "Центурия VIII · стр. 38", "скан издания")
T38, S38 = "Издание 1568 · Лион", "Центурия VIII · катрен LXXVII"
CAP59 = ("Les Prophéties · Утрехт, 1557", "Центурия III · стр. 59", "скан издания")
T59, S59 = "Издание 1557 · Утрехт", "Центурия III · катрен LXXVII"
CAP71 = ("Les Prophéties · Лион, 1568", "Центурия X · стр. 71", "скан издания")
T71, S71 = "Издание 1568 · Лион", "Центурия X · катрен LXXII"
CAP_MT = ("The Moscow Times", "август 1999 · архив", "снимок страницы")
CAP_ERA = ("«Эра России» · rusrepublic.ru", "№ 63 · сентябрь 2001", "снимок страницы")
CAP_FAK = ("fakty.com.ua", "24 февраля 2017", "снимок страницы")
CAP_SUO = ("Suomi24 · форум", "1 марта 2014", "снимок страницы")
PEREVOD77 = ["«Двадцать семь лет продлится кровавая война.", "Еретики мертвы, в плену, изгнаны»."]
PEREVOD72 = ["«В год тысяча девятьсот девяносто девятый,", "в седьмой месяц,", "с неба придёт великий король ужаса»."]


def wall_bg(tt, d, sway=0.0):
    bg = C.kb(k.wall(5), tt / max(d, 0.1), 0.05, 0.5, 0.45)
    return fx.lampa(bg, W * 0.5 + sway * math.sin(tt * 0.9), -200, r=1500, dark=0.35, cone=0.7)


# ═════════════════════════ 33 · ТЕПЕРЬ ЧИСЛА · 27 · VIII.77 в 3D (1568, стр. 38) · перевод · «антихрист» ═════════════════════════
@scene("33")
def s33(t, dur):
    c_ch = cue("33", "Теперь числа")
    c_27 = cue("33", "Главное из них")
    c_v = cue("33", "Восьмая центурия")
    c_kat = cue("33", "катрен семьдесят семь")
    c_izd = cue("33", "Издание тысяча")
    c_str = cue("33", "страница тридцать восемь")
    c_l1 = cue("33", "Двадцать семь лет продлится")
    c_l2 = cue("33", "Еретики мертвы")
    c_ant = cue("33", "Строфа начинается")
    c_antx = cue("33", "антихрист")
    t_pg = c_v - 0.1

    def chisla(tt, d):
        bg = wall_bg(tt, d)
        kc = C.seg(t, c_ch, c_ch + 0.3) * (1 - C.seg(t, c_27 - 0.4, c_27 - 0.05))
        k27 = C.seg(t, c_27, c_27 + 0.5)
        lays = [n.slam("ТЕПЕРЬ ЧИСЛА", kc, H * 0.5, 150),
                n.portret("nostr1666", k27, t, cx=W * 0.82, cy=H * 0.52, h=420, ang=2.0, rise=100),
                n.plate("27", k27, W * 0.38, H * 0.5, px=260, sub="главное из них", rise=0),
                n.metka("текст", "числа в катренах", C.seg(tt, 0.2, 0.6))]
        return lays_over(n.shade(bg, 0.3 * k27), lays)

    def page(tt, d):
        vw = n.view_at(tt, [(0, "viii77"), (c_l1 - 0.3, "viii77t")])
        marks = [("viii77_head", C.seg(t, c_kat, c_kat + 0.4)), ("viii77_2", C.seg(t, c_l1, c_l1 + 0.5)), ("viii77_27", C.seg(t, c_l1 + 0.5, c_l1 + 0.9)),
                 ("viii77_3", C.seg(t, c_l2, c_l2 + 0.5)), ("viii77_1", C.seg(t, c_ant, c_ant + 0.5)), ("viii77_ante", C.seg(t, c_antx, c_antx + 0.4))]
        img = n.scan_panel(n.P15, vw, tt, d, marks, title=T38, sub=S38, fly=(26.0, 3.7, 9.0, 2.62), k_in=C.seg(tt, 0.0, 0.45))
        ka = C.seg(t, c_antx, c_antx + 0.3)
        img = n.shade(img, 0.5 * ka)
        lays = [n.plate("VIII", C.seg(t, c_v, c_v + 0.4), W * 0.11, H * 0.30, px=110, sub="центурия"),
                n.plate("77", C.seg(t, c_kat, c_kat + 0.4), W * 0.11, H * 0.52, px=110, sub="катрен"),
                n.plate("1568", C.seg(t, c_izd, c_izd + 0.4), W * 0.11, H * 0.74, px=84, sub="издание"),
                n.plate("СТР. 38", C.seg(t, c_str, c_str + 0.4), W * 0.5, H * 0.14, px=64, sub="Лион · 1568"),
                n.epoha_card("lepanto_1571.jpg", C.seg(t, c_l1 + 0.3, c_l1 + 0.8) * (1 - C.seg(t, c_l2 - 0.2, c_l2 + 0.1)), t, cx=W * 0.85, cy=H * 0.36, w=320, rot=3.0, rise=90),
                n.epoha_card("landsknecht.jpg", C.seg(t, c_l2 + 0.3, c_l2 + 0.8) * (1 - C.seg(t, c_ant - 0.2, c_ant + 0.1)), t, cx=W * 0.85, cy=H * 0.36, w=320, rot=-3.0, rise=90),
                n.slam("«АНТИХРИСТ»", ka, H * 0.5, 130, color=C.RED),
                n.metka("текст", "издание 1568 · стр. 38", C.seg(tt, 0.3, 0.8)), C.caption(*CAP38, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        return perevod_lines(img, t, PEREVOD77, [c_l1, c_l2], dur)

    fn, tt, d = shots(t, [(0.0, chisla), (t_pg, page)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_ch, 0.5), (c_27, 0.5), (t_pg, 0.5), (c_kat, 0.3), (c_izd, 0.3), (c_l1, 0.4), (c_l2, 0.3), (c_ant, 0.3), (c_antx, 0.5)]), t, dur)


# ═════════════════════════ 34 · 27 ЛЕТ · не 27-й ГОД · слишком похоже ═════════════════════════
@scene("34")
def s34(t, dur):
    c_let = cue("34", "Двадцать семь лет")
    c_ne = cue("34", "Не двадцать седьмой год")
    c_no = cue("34", "Но число слишком похоже")
    c_zam = cue("34", "чтобы его не заметили")
    bg = wall_bg(t, dur, sway=300)
    kl = C.seg(t, c_let, c_let + 0.5)
    kn = C.seg(t, c_ne, c_ne + 0.5)
    kp = C.seg(t, c_no, c_no + 0.5)
    kz = C.seg(t, c_zam, c_zam + 0.4)
    import m as _m
    lays = [V.card_layer(n._fit(n._scan(n.P15).crop((470, 950, 1970, 1800)), (300, 380)), W * 0.30 if kn > 0 else W * 0.5, H * 0.20 + (1 - C.out_cubic(kl)) * 60, scale=0.55, rot=-2.0, a=C.clamp(kl * 2)) if kl > 0 else None,
            V.card_layer(n._shot("shot_sky-history-2027.jpg", 0.0), W * 0.70, H * 0.20 + (1 - C.out_cubic(kn)) * 60, scale=0.55, rot=2.0, a=C.clamp(kn * 2)) if kn > 0 else None,
            n.plate("27 ЛЕТ", kl, W * 0.30 if kn > 0 else W * 0.5, H * 0.46, px=160, sub="в тексте · 1568", rise=0),
            label("≠", kn, H * 0.46 + 50, 150, C.RED, x=W * 0.5, track=0.0),
            n.plate("2027", kn, W * 0.70, H * 0.46, px=160, sub="год · в толкованиях", color=GREY_M, rise=0),
            n.slam("СЛИШКОМ ПОХОЖЕ", kp * (1 - C.seg(t, c_zam - 0.3, c_zam)), H * 0.84, 110, color=ORANGE),
            label("ЧТОБЫ НЕ ЗАМЕТИТЬ", kz, H * 0.84, 60, C.WHITE, track=0.5),
            n.metka("толкование", "число 27", C.seg(t, c_no, c_no + 0.5))]
    img = lays_over(n.shade(bg, 0.3 * kp), lays)
    g = C.seg(t, c_no, c_no + 0.12) * (1 - C.seg(t, c_no + 0.12, c_no + 0.4))
    if g > 0:
        img = fx.glitch(img, 0.7 * g, seed=int(t * 7) % 9 + 1)
    return fin(hits(img, t, [(c_let, 0.5), (c_ne, 0.5), (c_no, 0.4), (c_zam, 0.3)]), t, dur)


# ═════════════════════════ 35 · Шольверон: хронология большой войны 2013–2027 · Макрон · один автор, одна строфа, два адреса ═════════════════════════
@scene("35")
def s35(t, dur):
    c_sh = cue("35", "Шольверон строит")
    c_hr = cue("35", "хронологию большой войны")
    c_13 = cue("35", "с две тысячи тринадцатого")
    c_27 = cue("35", "по две тысячи двадцать седьмой")
    c_mak = cue("35", "президенту Франции Макрону")
    c_odin = cue("35", "Один автор")
    c_str = cue("35", "одна строфа")
    c_dva = cue("35", "два адреса")
    t_mak = c_mak - 0.3
    t_itog = c_odin - 0.1

    def shkala(tt, d):
        bg = wall_bg(tt, d)
        ks = C.seg(t, c_hr, c_hr + 0.8)
        k13 = C.seg(t, c_13, c_13 + 0.4)
        k27 = C.seg(t, c_27, c_27 + 0.4)
        marks = [(0.0, "2013")] if k13 > 0 else []
        if k27 > 0:
            marks.append((1.0, "2027"))
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        kf = C.seg(t, c_27 + 0.3, c_27 + 1.0)
        if kf > 0:
            x0, x1 = SAFE_X + 60, W - SAFE_X - 60
            dd.rectangle([x0 * SS, (H * 0.5 - 40) * SS, (x0 + (x1 - x0) * C.out_cubic(kf)) * SS, (H * 0.5 + 40) * SS], fill=C.RED + (110,))
        lays = [n.siluet_q(C.seg(tt, 0.0, 0.5), W * 0.86, H * 0.36, h=320, name="Л. Шольверон", name_k=C.seg(tt, 0.3, 0.8)),
                n.epoha_card("chaldiran_1525.jpg", C.seg(t, c_hr, c_hr + 0.5), t, cx=W * 0.14, cy=H * 0.36, w=340, rot=-3.0, rise=80),
                C.done(lay), k.shkala(ks, marks, y=H * 0.5),
                n.plate("БОЛЬШАЯ ВОЙНА", C.seg(t, c_hr, c_hr + 0.4), W * 0.5, H * 0.22, px=84, sub="хронология по катрену", color=C.RED),
                n.metka("толкование", "Л. Шольверон · 2026", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def makron(tt, d):
        base = n.map_base(n.FRA, "France", "fra")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.10, 0.42, 0.5)
        mp = k.light_sweep(mp, tt, W * 0.2, W * 0.5, C.clamp(tt / 1.2), dark=0.45)
        km = C.seg(t, c_mak, c_mak + 0.5)
        lays = [k.country_layer(n.FRA, ["France"], C.seg(tt, 0.0, 0.5), color=C.RED, fill_a=60, key="fra"),
                n.country_label("Франция", C.seg(tt, 0.0, 0.5), *n.FRA.xy(2.2, 47.0), px=36),
                n.portret("macron", km, t, cx=W * 0.80, cy=H * 0.52, h=500, ang=1.5, rise=120),
                label("ПРЕЗИДЕНТ ФРАНЦИИ", km, H * 0.88, 36, C.WHITE, x=W * 0.80, track=0.5),
                n.plate("ТОТ ЖЕ КАТРЕН", C.seg(tt, 0.2, 0.6), W * 0.5, H * 0.14, px=64, sub="приложен к Макрону"),
                n.metka("толкование", "Л. Шольверон · 2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def itog(tt, d):
        bg = wall_bg(tt, d)
        k1 = C.seg(t, c_odin, c_odin + 0.4)
        k2 = C.seg(t, c_str, c_str + 0.4)
        k3 = C.seg(t, c_dva, c_dva + 0.4)
        lays = [n.portret("putin", k3, t, cx=W * 0.70, cy=H * 0.70, h=330, ang=-2.0, rise=60),
                n.portret("macron", k3, t, cx=W * 0.90, cy=H * 0.70, h=330, ang=2.0, rise=60),
                V.card_layer(n._fit(n._scan(n.P15).crop((470, 950, 1970, 1800)), (300, 380)), W * 0.5, H * 0.70 + (1 - C.out_cubic(k2)) * 60, scale=0.75, rot=-2.0, a=C.clamp(k2 * 2)) if k2 > 0 else None,
                n.siluet_q(k1, W * 0.20, H * 0.68, h=300, name="Л. Шольверон", name_k=k1),
                n.plate("ОДИН АВТОР", k1, W * 0.20, H * 0.30, px=56, sub="Шольверон"),
                n.plate("ОДНА СТРОФА", k2, W * 0.5, H * 0.30, px=56, sub="VIII.77"),
                n.plate("ДВА АДРЕСА", k3, W * 0.80, H * 0.30, px=56, sub="Путин · Макрон", color=C.RED),
                n.metka("толкование", "Л. Шольверон · 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    fn, tt, d = shots(t, [(0.0, shkala), (t_mak, makron), (t_itog, itog)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_sh, 0.4), (c_hr, 0.4), (c_13, 0.3), (c_27, 0.4), (t_mak, 0.5), (c_mak, 0.4), (t_itog, 0.5), (c_str, 0.3), (c_dva, 0.5)]), t, dur)


# ═════════════════════════ 36 · Sky HISTORY 11.10.2026 · другой ключ · 27-й катрен каждой центурии · прогноз на 2027 · самого года нет ═════════════════════════
@scene("36")
def s36(t, dur):
    c_sky = cue("36", "Скай Хистори")
    c_date = cue("36", "одиннадцатого октября")
    c_kl = cue("36", "другой ключ")
    c_vz = cue("36", "Взять двадцать седьмой катрен")
    c_kazh = cue("36", "каждой центурии")
    c_prog = cue("36", "Это и будет прогноз")
    c_og = cue("36", "Издание оговаривается")
    c_net = cue("36", "самого года в катренах нет")
    t_vz = c_vz - 0.1
    t_og = c_og - 0.1

    def sky(tt, d):
        fc = k.shot_img("shot_sky-history-2027.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "history.co.uk", "11 октября 2026", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kk = C.seg(t, c_kl, c_kl + 0.3)
        img = n.shade(img, 0.5 * kk)
        lays = [n.plate("11.10.2026", C.seg(t, c_date, c_date + 0.4), W * 0.11, H * 0.30, px=84, sub="Sky HISTORY"),
                n.slam("ДРУГОЙ КЛЮЧ", kk, H * 0.5, 140, color=ORANGE),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_SKY, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def polka(tt, d):
        bg = wall_bg(tt, d)
        kb = C.seg(tt, 0.0, 0.6)
        kk = C.seg(t, c_kazh, c_kazh + 1.2)
        kp = C.seg(t, c_prog, c_prog + 0.4)
        lays = []
        for i in range(10):
            kc = C.clamp(kk * 10 - i) if kk > 0 else 0.0
            x = W * (0.14 + 0.08 * i)
            lays.append(n.plate(["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][i] + ".27", max(kb * 0.0, kc), x, H * 0.44 - 20 * math.sin(i * 0.9), px=34))
        lays += [n.portret("nostr1666", kb * (1 - kp), t, cx=W * 0.90, cy=H * 0.70, h=300, ang=2.0, rise=80),
                 n.plate("27-Й КАТРЕН КАЖДОЙ ЦЕНТУРИИ", kb * (1 - kp), W * 0.5, H * 0.14, px=56, sub="ключ Sky HISTORY"),
                 n.slam("ПРОГНОЗ НА 2027", kp, H * 0.78, 120, color=ORANGE),
                 n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.25 * kp), lays)

    def ogovorka(tt, d):
        vw = n.view_at(tt, [(0, "viii77")])
        img = n.scan_panel(n.P15, vw, tt, d, [], title=T38, sub=S38 + " · оговорка", fly=(14.0, 3.0, 6.0, 2.6), k_in=C.seg(tt, 0.0, 0.4))
        kn = C.seg(t, c_net, c_net + 0.4)
        img = n.shade(img, max(0.35, 0.6 * kn))
        import m as _m
        lays = [n.plate("ОГОВОРКА", C.seg(tt, 0.1, 0.5), W * 0.5, H * 0.14, px=72, sub="издание само уточняет")]
        lays += _m.big_date("2027", C.seg(tt, 0.3, 0.7), strike=kn, sub="самого года в катренах нет", y=H * 0.52, px=220)
        lays += [n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.1, 0.5)), C.caption(*CAP38, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, sky), (t_vz, polka), (t_og, ogovorka)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_sky, 0.5), (c_date, 0.3), (c_kl, 0.5), (t_vz, 0.5), (c_kazh, 0.3), (c_prog, 0.5), (t_og, 0.5), (c_net, 0.5)]), t, dur)


# ═════════════════════════ 37 · «Запретные рукописи»: точку отсчёта для 27 лет каждый выбирает сам · кто-то от 2001 ═════════════════════════
@scene("37")
def s37(t, dur):
    c_zap = cue("37", "Запретные рукописи")
    c_toch = cue("37", "точку отсчёта")
    c_sam = cue("37", "каждый выбирает сам")
    c_kto = cue("37", "Кто-то считает")
    c_01 = cue("37", "от две тысячи первого")
    bg = wall_bg(t, dur, sway=200)
    kz = C.seg(t, c_zap, c_zap + 0.5)
    kt = C.seg(t, c_toch, c_toch + 0.6)
    ks = C.seg(t, c_sam, c_sam + 0.4)
    kk = C.seg(t, c_kto, c_kto + 0.4)
    k01 = C.seg(t, c_01, c_01 + 0.5)
    # бегунок: красная засечка ездит по шкале, пока «каждый выбирает сам», потом встаёт на 2001
    x0, x1 = SAFE_X + 60, W - SAFE_X - 60
    u = 0.5 + 0.45 * math.sin(t * 2.6) if k01 <= 0 else C.lerp(0.5 + 0.45 * math.sin(c_01 * 2.6), 0.0, C.out_cubic(k01))
    lay = C.layer()
    dd = ImageDraw.Draw(lay)
    if kt > 0:
        xm = x0 + (x1 - x0) * u
        a = int(255 * C.clamp(kt * 2))
        dd.polygon([(xm * SS, (H * 0.5 - 50) * SS), ((xm - 22) * SS, (H * 0.5 - 95) * SS), ((xm + 22) * SS, (H * 0.5 - 95) * SS)], fill=C.RED + (a,))
        dd.rectangle([xm * SS - 3 * SS, (H * 0.5 - 50) * SS, xm * SS + 3 * SS, (H * 0.5 + 50) * SS], fill=C.RED + (a,))
    marks = [(0.0, "2001"), (1.0, "2028")] if k01 > 0 else [(1.0, "2028")]
    lays = [text_card(["MANUSCRITS INTERDITS", "«Запретные рукописи» · канал · видео и звук чужие — не показываем"], kz, W * 0.40, H * 0.22, w=820, rot=-1.0),
            n.epoha_card("karta_1569.jpg", kt * (1 - k01), t, cx=W * 0.14, cy=H * 0.72, w=300, rot=-3.0, rise=80),
            k.shkala(kt, marks, y=H * 0.5), C.done(lay),
            n.plate("ТОЧКА ОТСЧЁТА", kt * (1 - ks), W * 0.5, H * 0.72, px=72, sub="для двадцати семи лет"),
            n.slam("КАЖДЫЙ ВЫБИРАЕТ САМ", ks * (1 - kk), H * 0.74, 96, color=ORANGE),
            n.plate("ОТ 2001 ГОДА", k01, W * 0.5, H * 0.74, px=84, sub="кто-то считает так"),
            n.metka("толкование", "Manuscrits Interdits · скептики", C.seg(t, c_zap, c_zap + 0.5))]
    img = lays_over(bg, lays)
    return fin(hits(img, t, [(c_zap, 0.5), (c_toch, 0.4), (c_sam, 0.4), (c_kto, 0.3), (c_01, 0.5)]), t, dur)


# ═════════════════════════ 38 · настоящие годы есть · 1727 (III.77, 1557) · год с месяцем: X.72 (1568) · перевод ═════════════════════════
@scene("38")
def s38(t, dur):
    c_est = cue("38", "Есть ли у Нострадамуса")
    c_da = cue("38", "Есть.")
    c_odn = cue("38", "В одной строфе")
    c_1727 = cue("38", "тысяча семьсот двадцать седьмой")
    c_dr = cue("38", "В другой год назван")
    c_mes = cue("38", "вместе с месяцем")
    c_x = cue("38", "Десятая центурия")
    c_kat = cue("38", "катрен семьдесят два")
    c_l1 = cue("38", "В год тысяча")
    c_l2 = cue("38", "в седьмой месяц")
    c_l3 = cue("38", "с неба придёт")
    t_p59 = c_odn - 0.1
    t_p71 = c_dr - 0.1

    def vopros(tt, d):
        bg = wall_bg(tt, d)
        kq = C.seg(tt, 0.0, 0.4)
        kd = C.seg(t, c_da, c_da + 0.3)
        lays = [n.epoha_card("karta_1570.jpg", kq * (1 - kd), t, cx=W * 0.84, cy=H * 0.50, w=440, rot=3.0, rise=90),
                n.slam("НАСТОЯЩИЕ ГОДЫ?", kq * (1 - kd), H * 0.5, 130, x=W * 0.40),
                n.slam("ЕСТЬ", kd, H * 0.5, 220, color=C.WHITE),
                n.metka("текст", "годы в катренах", C.seg(tt, 0.2, 0.6))]
        return lays_over(n.shade(bg, 0.3 * kd), lays)

    def p59(tt, d):
        vw = n.view_at(tt, [(0, "iii77")])
        marks = [("iii77_2", C.seg(t, c_1727 - 0.2, c_1727 + 0.3)), ("iii77_1727", C.seg(t, c_1727 + 0.3, c_1727 + 0.7))]
        img = n.scan_panel(n.P59, vw, tt, d, marks, title=T59, sub=S59, fly=(-24.0, 3.5, -8.0, 2.62), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("1727", C.seg(t, c_1727 + 0.2, c_1727 + 0.6), W * 0.5, H * 0.14, px=110, sub="год назван в строфе · III.77"),
                n.epoha_card("tabriz_1538.jpg", C.seg(t, c_1727 + 0.6, c_1727 + 1.1), t, cx=W * 0.84, cy=H * 0.60, w=340, rot=3.0, rise=90),
                n.metka("текст", "издание 1557 · стр. 59", C.seg(tt, 0.3, 0.8)), C.caption(*CAP59, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def p71(tt, d):
        vw = n.view_at(tt, [(0, "x72"), (c_l1 - 0.3, "x72t")])
        marks = [("x72_head", C.seg(t, c_kat, c_kat + 0.4)), ("x72_1", C.seg(t, c_l1, c_l1 + 0.5)), ("x72_1999", C.seg(t, c_l1 + 0.6, c_l1 + 1.0)),
                 ("x72_sept", C.seg(t, c_l2, c_l2 + 0.4)), ("x72_2", C.seg(t, c_l3, c_l3 + 0.5))]
        img = n.scan_panel(n.P71, vw, tt, d, marks, title=T71, sub=S71, fly=(26.0, 3.7, 9.0, 2.62), k_in=C.seg(tt, 0.0, 0.45))
        lays = [n.plate("ГОД + МЕСЯЦ", C.seg(t, c_mes, c_mes + 0.4) * (1 - C.seg(t, c_x - 0.2, c_x)), W * 0.5, H * 0.14, px=64, sub="в другой строфе"),
                n.plate("X", C.seg(t, c_x, c_x + 0.4), W * 0.11, H * 0.30, px=110, sub="центурия"),
                n.plate("72", C.seg(t, c_kat, c_kat + 0.4), W * 0.11, H * 0.52, px=110, sub="катрен"),
                n.portret("nostr1666", C.seg(t, c_x, c_x + 0.5) * (1 - C.seg(t, c_l1 + 0.4, c_l1 + 0.7)), t, cx=W * 0.86, cy=H * 0.46, h=360, ang=2.0, rise=90),
                n.plate("1999", C.seg(t, c_l1 + 0.6, c_l1 + 1.0), W * 0.86, H * 0.30, px=96, sub="год в строфе"),
                n.plate("7-Й МЕСЯЦ", C.seg(t, c_l2, c_l2 + 0.4), W * 0.86, H * 0.52, px=72, sub="sept mois"),
                n.metka("текст", "издание 1568 · стр. 71", C.seg(tt, 0.3, 0.8)), C.caption(*CAP71, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        return perevod_lines(img, t, PEREVOD72, [c_l1, c_l2, c_l3], dur)

    fn, tt, d = shots(t, [(0.0, vopros), (t_p59, p59), (t_p71, p71)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_est, 0.4), (c_da, 0.5), (t_p59, 0.5), (c_1727, 0.4), (t_p71, 0.5), (c_x, 0.3), (c_kat, 0.3), (c_l1, 0.4), (c_l2, 0.3), (c_l3, 0.4)]), t, dur)


# ═════════════════════════ 39 · 9 августа 1999 · Ельцин называет премьера и преемника · Путин · 31 декабря уходит ═════════════════════════
@scene("39")
def s39(t, dur):
    c_date = cue("39", "Девятое августа")
    c_el = cue("39", "Президент Ельцин")
    c_prem = cue("39", "называет нового премьера")
    c_pre = cue("39", "и своего преемника")
    c_put = cue("39", "Владимира Путина")
    c_31 = cue("39", "Тридцать первого декабря")
    c_uh = cue("39", "Ельцин уходит")
    bg = wall_bg(t, dur, sway=250)
    kd = C.seg(t, c_date, c_date + 0.5)
    ke = C.seg(t, c_el, c_el + 0.5)
    kpr = C.seg(t, c_prem, c_prem + 0.4)
    kpe = C.seg(t, c_pre, c_pre + 0.4)
    kp = C.seg(t, c_put, c_put + 0.5)
    k31 = C.seg(t, c_31, c_31 + 0.5)
    ku = C.seg(t, c_uh, c_uh + 0.4)
    lays = [n.plate("9.08.1999", kd * (1 - ke), W * 0.28, H * 0.5, px=110, sub="девятое августа", rise=0),
            n.plate("9.08.1999", ke, W * 0.5, H * 0.12, px=72, sub="Кремль"),
            n.portret("yeltsin", ke, t, cx=W * 0.24, cy=H * 0.52, h=500, ang=-1.5, rise=120, a=1 - 0.6 * ku),
            n.portret("putin", kp, t, cx=W * 0.86, cy=H * 0.52, h=500, ang=1.5, rise=120),
            n.plate("ПРЕМЬЕР", kpr, W * 0.55, H * 0.38, px=72, sub="новый"),
            n.plate("ПРЕЕМНИК", kpe, W * 0.55, H * 0.60, px=72, sub="свой"),
            V.card_layer(n._shot("shot_moscowtimes-stepashin.jpg", 0.0), W * 0.70, H * 0.52 + (1 - C.out_cubic(kd)) * 80, scale=0.9, rot=2.0, a=C.clamp(kd * 2) * (1 - ke)) if kd > 0 and ke < 1 else None,
            n.plate("31.12.1999", k31, W * 0.28, H * 0.86, px=72, sub="Ельцин уходит", color=C.RED if ku > 0 else C.WHITE),
            n.metka("контекст", "август — декабрь 1999", C.seg(t, c_date, c_date + 0.5))]
    img = lays_over(n.shade(bg, 0.3 * ku), lays)
    return fin(hits(img, t, [(c_date, 0.5), (c_el, 0.5), (c_prem, 0.3), (c_pre, 0.3), (c_put, 0.5), (c_31, 0.4), (c_uh, 0.4)]), t, dur)


# ═════════════════════════ 40 · сентябрь 2001 · «Эра России» №63 · Попов: король ужаса — август 1999 · Чечня · самый ранний след · юлианский календарь: июль ═════════════════════════
@scene("40")
def s40(t, dur):
    c_sen = cue("40", "Сентябрь две тысячи первого")
    c_izd = cue("40", "Издание")
    c_st = cue("40", "Статья")
    c_pop = cue("40", "Её автор Попов")
    c_kor = cue("40", "король ужаса пришёл")
    c_avg = cue("40", "в августе")
    c_chech = cue("40", "вместе с войной в Чечне")
    c_vzr = cue("40", "и взрывами домов")
    c_ran = cue("40", "Это самый ранний след")
    c_yan = cue("40", "В январе")
    c_prim = cue("40", "добавили примечание")
    c_yul = cue("40", "юлианскому календарю")
    c_iul = cue("40", "выпадает на июль")
    c_sed = cue("40", "На седьмой месяц")
    t_era = c_izd - 0.1
    t_pop = c_pop - 0.1
    t_map = c_chech - 0.1
    t_ran = c_ran - 0.1
    t_kal = c_yan - 0.1

    def sent(tt, d):
        bg = wall_bg(tt, d)
        return lays_over(bg, [n.plate("СЕНТЯБРЬ 2001", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.5, px=110, sub="два года спустя", rise=0),
                              n.metka("толкование", "В. Попов · «Эра России» · 2001", C.seg(tt, 0.2, 0.6))])

    def era(tt, d):
        fc = k.shot_img("shot_rusrepublic-era63.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "«Эра России» · № 63", "сентябрь 2001", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("№ 63", C.seg(tt, 0.2, 0.6), W * 0.11, H * 0.30, px=96, sub="«Эра России»"),
                n.plate("«НОСТРАДАМУС О ПУТИНЕ»", C.seg(t, c_st, c_st + 0.4), W * 0.5, H * 0.14, px=56, sub="статья"),
                n.metka("толкование", "В. Попов · «Эра России» · 2001", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_ERA, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def popov(tt, d):
        bg = wall_bg(tt, d)
        kp = C.seg(tt, 0.0, 0.5)
        kk = C.seg(t, c_kor, c_kor + 0.4)
        ka = C.seg(t, c_avg, c_avg + 0.4)
        lays = [n.portret("putin", kk, t, cx=W * 0.88, cy=H * 0.52, h=380, ang=2.0, rise=100),
                n.siluet_q(kp, W * 0.22, H * 0.48, h=420, name="В. Попов", name_k=C.clamp(kp * 1.5 - 0.3)),
                label("АВТОР СТАТЬИ", kp, H * 0.86, 34, C.WHITE, x=W * 0.22, track=0.6),
                n.plate("«КОРОЛЬ УЖАСА»", kk, W * 0.55, H * 0.38, px=84, sub="из катрена X.72"),
                label("=", ka, H * 0.52 + 40, 110, C.RED, x=W * 0.55, track=0.0),
                n.plate("АВГУСТ 1999", ka, W * 0.55, H * 0.66, px=84, sub="по Попову"),
                n.metka("толкование", "В. Попов · «Эра России» · 2001", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def chechnya(tt, d):
        mp = eur_map(PAR, "Russia", "par_c", tt, d, zoom=0.10, cx=0.75, cy=0.75, sweep=(0.6, 0.75))
        kc = C.seg(tt, 0.0, 0.5)
        kv = C.seg(t, c_vzr, c_vzr + 0.4)
        lays = [k.pulse(PAR, "Грозный", t, kc), K.city_layer(["Грозный"], kc, okno=PAR, px=36, side={"Грозный": "r"}, color=C.WHITE),
                n.plate("ВОЙНА В ЧЕЧНЕ", kc, W * 0.5, H * 0.14, px=72, sub="осень 1999", color=C.RED),
                n.plate("ВЗРЫВЫ ДОМОВ", kv, W * 0.5, H * 0.86, px=72, sub="сентябрь 1999", color=C.RED),
                n.metka("контекст", "1999", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def ranniy(tt, d):
        fc = k.shot_img("shot_rusrepublic-era63.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "«Эра России» · № 63", "сентябрь 2001", fly=(6.0, 2.7, -6.0, 2.6), k_in=C.seg(tt, 0.0, 0.35))
        kr = C.seg(tt, 0.1, 0.5)
        img = n.shade(img, 0.5 * kr)
        lays = [n.portret("nostr1666", kr, t, cx=W * 0.14, cy=H * 0.52, h=380, ang=-2.0, rise=100),
                n.slam("САМЫЙ РАННИЙ СЛЕД", kr, H * 0.5, 110, color=ORANGE),
                label("ТАКОЙ ВЕРСИИ · ИЗ НАЙДЕННЫХ НАМИ", kr, H * 0.62, 32, C.GREY_L, track=0.5),
                n.metka("толкование", "В. Попов · «Эра России» · 2001", 1.0), C.caption(*CAP_ERA, k=1.0)]
        return lays_over(img, lays)

    def kalendar(tt, d):
        bg = wall_bg(tt, d)
        kj = C.seg(t, c_yul, c_yul + 0.5)
        ki = C.seg(t, c_iul, c_iul + 0.5)
        ks = C.seg(t, c_sed, c_sed + 0.4)
        lays = [n.plate("ЯНВАРЬ 2002", C.seg(tt, 0.0, 0.4), W * 0.5 if kj <= 0 else W * 0.78, H * 0.5 if kj <= 0 else H * 0.26, px=84 if kj <= 0 else 56, sub="примечание к статье", rise=0),
                k.kalendar(kj, ki, year="1999", month="ИЮЛЬ · ПО СТАРОМУ СТИЛЮ", day=27, cx=W * 0.36, cy=H * 0.5, start=3, ndays=31),
                n.plate("ЮЛИАНСКИЙ КАЛЕНДАРЬ", kj, W * 0.78, H * 0.46, px=56, sub="9 августа = 27 июля"),
                n.plate("СЕДЬМОЙ МЕСЯЦ", ks, W * 0.78, H * 0.66, px=72, sub="«sept mois»", color=ORANGE),
                n.metka("толкование", "примечание · январь 2002", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    fn, tt, d = shots(t, [(0.0, sent), (t_era, era), (t_pop, popov), (t_map, chechnya), (t_ran, ranniy), (t_kal, kalendar)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_sen, 0.5), (t_era, 0.5), (c_st, 0.3), (t_pop, 0.5), (c_kor, 0.4), (c_avg, 0.4), (t_map, 0.5), (c_vzr, 0.4), (t_ran, 0.5), (t_kal, 0.5), (c_yul, 0.4), (c_iul, 0.3), (c_sed, 0.5)]), t, dur)


# ═════════════════════════ 41 · версия живёт сама · финский форум 2014 · Влад Росс, Одесса, 2017 · Путин — реинкарнация Чингисхана ═════════════════════════
@scene("41")
def s41(t, dur):
    c_dal = cue("41", "Дальше версия живёт сама")
    c_mart = cue("41", "Март две тысячи четырнадцатого")
    c_fin = cue("41", "финский форум")
    c_tot = cue("41", "тот же катрен")
    c_vyv = cue("41", "тот же вывод")
    c_fev = cue("41", "Двадцать четвёртое февраля")
    c_od = cue("41", "одесский астролог")
    c_ross = cue("41", "Влад Росс")
    c_rein = cue("41", "реинкарнация Чингисхана")
    t_fin = c_mart - 0.1
    t_fak = c_fev - 0.1

    def sama(tt, d):
        bg = wall_bg(tt, d)
        ka = C.seg(tt, 0.2, 0.7)
        return lays_over(bg, [V.card_layer(n._shot("shot_suomi24-2014.jpg", 0.0), W * 0.12, H * 0.5 + (1 - C.out_cubic(ka)) * 80, scale=0.6, rot=-3.0, a=C.clamp(ka * 2)) if ka > 0 else None,
                              V.card_layer(n._shot("shot_fakty-nostradamus-putin.jpg", 0.0), W * 0.88, H * 0.5 + (1 - C.out_cubic(ka)) * 80, scale=0.6, rot=3.0, a=C.clamp(ka * 2)) if ka > 0 else None,
                              n.slam("ВЕРСИЯ ЖИВЁТ САМА", C.seg(tt, 0.0, 0.4), H * 0.5, 96, color=ORANGE),
                              n.metka("слух", "2014 = 2017", C.seg(tt, 0.2, 0.6))])

    def finl(tt, d):
        mp = eur_map(FIN, "Finland", "fin", tt, d, zoom=0.10, cx=0.5, cy=0.5, sweep=(0.3, 0.55))
        kf = C.seg(tt, 0.0, 0.5)
        kc = C.seg(t, c_fin + 0.2, c_fin + 0.7)
        kt = C.seg(t, c_tot, c_tot + 0.4)
        kv = C.seg(t, c_vyv, c_vyv + 0.4)
        lays = [k.country_layer(FIN, ["Finland"], kf, color=C.RED, fill_a=60, key="fin"),
                n.country_label("Финляндия", kf, *FIN.xy(26.0, 64.5), px=36),
                n.plate("МАРТ 2014", kf, W * 0.5, H * 0.14, px=84, sub="финский форум"),
                V.card_layer(n._shot("shot_suomi24-2014.jpg", 0.0), W * 0.76, H * 0.52 + (1 - C.out_cubic(kc)) * 80, scale=1.0, rot=2.0, a=C.clamp(kc * 2)) if kc > 0 else None,
                n.plate("ТОТ ЖЕ КАТРЕН", kt, W * 0.26, H * 0.46, px=64, sub="X.72"),
                n.plate("ТОТ ЖЕ ВЫВОД", kv, W * 0.26, H * 0.66, px=64, sub="король ужаса = 1999"),
                n.metka("слух", "Suomi24 · форум · 1.03.2014", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def fakty(tt, d):
        fc = k.shot_img("shot_fakty-nostradamus-putin.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "fakty.com.ua", "24 февраля 2017", fly=(22.0, 3.2, 9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ko = C.seg(t, c_od, c_od + 0.5)
        kr = C.seg(t, c_rein, c_rein + 0.5)
        img = n.shade(img, 0.45 * kr)
        lays = [n.plate("24.02.2017", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=84, sub="публикация"),
                n.siluet_q(ko, W * 0.86, H * 0.54, h=380, name="Влад Росс", name_k=C.clamp(ko * 1.5 - 0.3)),
                label("АСТРОЛОГ · ОДЕССА", ko, H * 0.86, 32, C.WHITE, x=W * 0.86, track=0.5),
                n.portret("putin", kr, t, cx=W * 0.14, cy=H * 0.54, h=380, ang=-2.0, rise=100),
                n.plate("ПУТИН = РЕИНКАРНАЦИЯ ЧИНГИСХАНА", kr, W * 0.5, H * 0.5, px=56, sub="по Владу Россу", color=C.RED, rise=0),
                n.metka("толкование", "Влад Росс · fakty.com.ua · 24.02.2017", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_FAK, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, sama), (t_fin, finl), (t_fak, fakty)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_dal, 0.5), (t_fin, 0.5), (c_fin, 0.3), (c_tot, 0.3), (c_vyv, 0.3), (t_fak, 0.5), (c_od, 0.3), (c_rein, 0.5)]), t, dur)


# ═════════════════════════ 42 · итог по числам · 1727 есть · 1999 есть · 2027 нет — только в толкованиях ═════════════════════════
@scene("42")
def s42(t, dur):
    c_itog = cue("42", "Итог по числам")
    c_1727 = cue("42", "Тысяча семьсот двадцать седьмой")
    c_est1 = cue("42", "в тексте есть")
    c_99 = cue("42", "Девяносто девятый есть")
    c_27 = cue("42", "Две тысячи двадцать седьмого нет")
    c_tolk = cue("42", "только в толкованиях")
    vw = n.view_at(t, [(0, "x72")])
    img = n.scan_panel(n.P71, vw, t, dur, [("x72_1999", C.seg(t, c_99, c_99 + 0.5))], title=T71, sub=S71 + " · итог", fly=(16.0, 3.0, 4.0, 2.56), k_in=C.seg(t, 0.0, 0.4))
    ki = C.seg(t, c_itog, c_itog + 0.3) * (1 - C.seg(t, c_1727 - 0.4, c_1727 - 0.05))
    k1 = C.seg(t, c_1727, c_1727 + 0.4)
    k2 = C.seg(t, c_99, c_99 + 0.4)
    k3 = C.seg(t, c_27, c_27 + 0.4)
    kt = C.seg(t, c_tolk, c_tolk + 0.4)
    img = n.shade(img, max(0.6 * ki, 0.6 * k1, 0.65 * kt))
    lays = [n.slam("ИТОГ ПО ЧИСЛАМ", ki, H * 0.5, 120),
            V.card_layer(n._fit(n._scan(n.P59).crop((30, 1120, 1010, 1700)), (300, 380)), W * 0.25, H * 0.80 + (1 - C.out_cubic(k1)) * 60, scale=0.5, rot=-2.0, a=C.clamp(k1 * 2) * (1 - kt)) if k1 > 0 else None,
            V.card_layer(n._fit(n._scan(n.P71).crop((520, 2150, 2020, 3000)), (300, 380)), W * 0.5, H * 0.80 + (1 - C.out_cubic(k2)) * 60, scale=0.5, rot=2.0, a=C.clamp(k2 * 2) * (1 - kt)) if k2 > 0 else None,
            V.card_layer(n._shot("shot_sky-history-2027.jpg", 0.0), W * 0.75, H * 0.80 + (1 - C.out_cubic(k3)) * 60, scale=0.5, rot=-2.0, a=C.clamp(k3 * 2) * (1 - kt)) if k3 > 0 else None,
            n.plate("1727", k1, W * 0.25, H * 0.46, px=110, sub="в тексте есть · III.77"),
            n.plate("1999", k2, W * 0.5, H * 0.46, px=110, sub="в тексте есть · X.72"),
            n.plate("2027", k3, W * 0.75, H * 0.46, px=110, sub="в тексте нет", color=C.RED),
            red_line(C.clamp(k3 * 1.5 - 0.5), W * 0.75 - 130, W * 0.75 + 130, H * 0.46, 10),
            n.slam("ТОЛЬКО В ТОЛКОВАНИЯХ", kt, H * 0.80, 96, color=ORANGE),
            n.metka("текст", "издания 1557 и 1568", C.seg(t, c_1727, c_1727 + 0.5) * (1 - kt)),
            n.metka("толкование", "2027 — из толкований", kt), C.caption(*CAP71, k=1.0)]
    img = lays_over(img, lays)
    return fin(hits(img, t, [(c_itog, 0.5), (c_1727, 0.4), (c_99, 0.4), (c_27, 0.5), (c_tolk, 0.5)]), t, dur, fo=0.4)


# ═══════════════════════════════════════════ ОТРЕЗОК 6 · сцены 43–52 · эпизоды 6 «Роза» и 7 «Деньги» (07.12) ═══════════════════════════════════════════
CAP96 = ("Les Prophéties · Утрехт, 1557", "Центурия V · стр. 96", "скан издания")
T96, S96 = "Издание 1557 · Утрехт", "Центурия V · катрен XCVI"
CAP30 = ("Les Prophéties · Лион, 1568", "Центурия VIII · стр. 30", "скан издания")
T30, S30 = "Издание 1568 · Лион", "Центурия VIII · катрен XXVIII"
CAP_MAIL = ("Mail.ru", "6 августа 2026", "снимок страницы")
CAP_ABN = ("АБН24 · abnews.ru", "24 октября 2026", "снимок страницы")
CAP_READ = ("Марио Ридинг, «Nostradamus: The Complete Prophecies for the Future»", "2009 · обложка", "OpenLibrary")
CAP_BUD = ("Минфин России · «Бюджет для граждан 2027–2029»", "2026", "официальный документ")
CAP_CBR = ("Банк России · Основные направления ДКП на 2027 год", "2026", "официальный документ")
PEREVOD96 = ["«Посреди большого мира роза.", "Ради новых дел прольётся кровь народа.", "Правду сказать, рты будут закрыты.", "И тогда, в час нужды, с опозданием придёт тот, кого ждали»."]
PEREVOD28 = ["«Раздутые изваяния из золота и серебра", "после похищения брошены в озеро»."]
WORLD = K.Okno(lon=(-130.0, 70.0), lat=(0.0, 72.0))
K.CITIES.update({"Вашингтон": (-77.04, 38.90), "Брюссель": (4.35, 50.85), "Тегеран": (51.39, 35.69)})


def roza_layer(k, t, cx=W * 0.5, cy=H * 0.5, r=260, color=(204, 34, 30), a=1.0):
    """роза: раскрывается слоями лепестков (явная графика, лепестки — эллипсы по кругу)"""
    if k <= 0 or a <= 0:
        return None
    kk = C.out_cubic(C.clamp(k))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    for ring in range(4, 0, -1):
        rr = r * (0.3 + 0.18 * ring) * kk
        n_p = 5 + ring * 2
        col = tuple(int(c * (0.55 + 0.11 * ring)) for c in color)
        for i in range(n_p):
            ang = math.radians(i * 360 / n_p + ring * 17 + t * 6)
            px_, py_ = cx + rr * 0.55 * math.cos(ang), cy + rr * 0.55 * math.sin(ang)
            d.ellipse([(px_ - rr * 0.42) * s, (py_ - rr * 0.42) * s, (px_ + rr * 0.42) * s, (py_ + rr * 0.42) * s], fill=col + (int(235 * a),), outline=(30, 10, 10, int(200 * a)), width=2 * s)
    d.ellipse([(cx - r * 0.12 * kk) * s, (cy - r * 0.12 * kk) * s, (cx + r * 0.12 * kk) * s, (cy + r * 0.12 * kk) * s], fill=(90, 14, 12, int(255 * a)))
    return C.done(lay)


# ═════════════════════════ 43 · ТЕПЕРЬ РОЗА · V.96 в 3D (1557, стр. 96) · роза раскрывается · перевод ═════════════════════════
@scene("43")
def s43(t, dur):
    c_roz = cue("43", "Теперь роза")
    c_v = cue("43", "Пятая центурия")
    c_kat = cue("43", "катрен девяносто шесть")
    c_l1 = cue("43", "Посреди большого мира")
    c_l2 = cue("43", "Ради новых дел")
    c_l3 = cue("43", "Правду сказать")
    c_l4 = cue("43", "И тогда")
    t_pg = c_v - 0.1

    def roza(tt, d):
        bg = wall_bg(tt, d)
        kr = C.seg(tt, 0.0, 1.0)
        lays = [roza_layer(kr, t, cx=W * 0.5, cy=H * 0.5, r=300),
                n.slam("ТЕПЕРЬ РОЗА", C.seg(t, c_roz, c_roz + 0.3), H * 0.88, 110),
                n.metka("текст", "V.96 · «la rose»", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def page(tt, d):
        vw = n.view_at(tt, [(0, "v96"), (c_l1 - 0.3, "v96t")])
        marks = [("v96_head", C.seg(t, c_kat, c_kat + 0.4)), ("v96_1", C.seg(t, c_l1, c_l1 + 0.5)), ("v96_rose", C.seg(t, c_l1 + 0.6, c_l1 + 1.0)),
                 ("v96_2", C.seg(t, c_l2, c_l2 + 0.5)), ("v96_3", C.seg(t, c_l3, c_l3 + 0.5)), ("v96_4", C.seg(t, c_l4, c_l4 + 0.5))]
        img = n.scan_panel(n.P96, vw, tt, d, marks, title=T96, sub=S96, fly=(26.0, 3.7, 9.0, 2.62), k_in=C.seg(tt, 0.0, 0.45))
        lays = [n.plate("V", C.seg(t, c_v, c_v + 0.4), W * 0.11, H * 0.30, px=110, sub="центурия"),
                n.plate("96", C.seg(t, c_kat, c_kat + 0.4), W * 0.11, H * 0.52, px=110, sub="катрен"),
                roza_layer(C.seg(t, c_l1 + 0.5, c_l1 + 1.2), t, cx=W * 0.86, cy=H * 0.40, r=130),
                n.metka("текст", "издание 1557 · стр. 96", C.seg(tt, 0.3, 0.8)), C.caption(*CAP96, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        return perevod_lines(img, t, PEREVOD96, [c_l1, c_l2, c_l3, c_l4], dur)

    fn, tt, d = shots(t, [(0.0, roza), (t_pg, page)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_roz, 0.5), (t_pg, 0.5), (c_kat, 0.3), (c_l1, 0.4), (c_l2, 0.3), (c_l3, 0.3), (c_l4, 0.4)]), t, dur)


# ═════════════════════════ 44 · 1981 · Миттеран · роза — эмблема партии · Фонбрюн: роза найдена · «Спектейтор» ═════════════════════════
@scene("44")
def s44(t, dur):
    c_god = cue("44", "Тысяча девятьсот восемьдесят первый")
    c_mit = cue("44", "социалист Миттеран")
    c_emb = cue("44", "Эмблема его партии")
    c_fon = cue("44", "Жан-Шарль де Фонбрюн")
    c_naid = cue("44", "роза Нострадамуса найдена")
    c_sen = cue("44", "В сентябре")
    c_spec = cue("44", "Спектейтор")
    t_fon = c_fon - 0.3
    t_spec = c_sen - 0.1

    def fr(tt, d):
        base = n.map_base(n.FRA, "France", "fra")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.10, 0.42, 0.5)
        mp = k.light_sweep(mp, tt, W * 0.2, W * 0.5, C.clamp(tt / 1.2), dark=0.45)
        kg = C.seg(t, c_god, c_god + 0.5)
        km = C.seg(t, c_mit, c_mit + 0.5)
        ke = C.seg(t, c_emb, c_emb + 0.6)
        lays = [k.country_layer(n.FRA, ["France"], C.seg(tt, 0.0, 0.5), color=C.RED, fill_a=60, key="fra"),
                k.pulse(n.FRA, "Париж", t, km), K.city_layer(["Париж"], km, okno=n.FRA, px=30, side={"Париж": "r"}, color=C.WHITE),
                n.plate("1981", kg * (1 - km), W * 0.5, H * 0.5, px=220, sub="Франция", rise=0),
                n.plate("1981", km, W * 0.11, H * 0.30, px=110, sub="выборы"),
                n.portret("mitterrand", km, t, cx=W * 0.80, cy=H * 0.50, h=500, ang=1.5, rise=120),
                label("ПРЕЗИДЕНТ ФРАНЦИИ · СОЦИАЛИСТ", km, H * 0.88, 34, C.WHITE, x=W * 0.80, track=0.5),
                roza_layer(ke, t, cx=W * 0.40, cy=H * 0.50, r=170),
                label("ЭМБЛЕМА ПАРТИИ", ke, H * 0.74, 36, C.WHITE, x=W * 0.40, track=0.6),
                n.metka("контекст", "Франция · 1981", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def fonbrun(tt, d):
        bg = wall_bg(tt, d)
        kf = C.seg(tt, 0.0, 0.5)
        kn = C.seg(t, c_naid, c_naid + 0.4)
        lays = [n.siluet_q(kf, W * 0.28, H * 0.48, h=440, name="Ж.-Ш. де Фонбрюн", name_k=C.clamp(kf * 1.5 - 0.3)),
                label("ТОЛКОВАТЕЛЬ", kf, H * 0.86, 36, C.WHITE, x=W * 0.28, track=0.6),
                roza_layer(kn, t, cx=W * 0.68, cy=H * 0.46, r=200),
                n.plate("РОЗА НАЙДЕНА", kn, W * 0.68, H * 0.80, px=84, sub="объявляет Фонбрюн · 1981", color=ORANGE),
                n.metka("толкование", "Ж.-Ш. де Фонбрюн · 1981", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def spect(tt, d):
        bg = wall_bg(tt, d)
        ks = C.seg(t, c_spec, c_spec + 0.5)
        lays = [n.plate("СЕНТЯБРЬ 1981", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.26, px=84, sub="того же года"),
                text_card(["THE SPECTATOR", "британский журнал · сентябрь 1981 · страница не найдена — карточкой"], ks, W * 0.5, H * 0.56, w=940, rot=-1.5),
                n.metka("толкование", "The Spectator · 1981", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    fn, tt, d = shots(t, [(0.0, fr), (t_fon, fonbrun), (t_spec, spect)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_god, 0.5), (c_mit, 0.5), (c_emb, 0.4), (t_fon, 0.5), (c_naid, 0.5), (t_spec, 0.5), (c_spec, 0.3)]), t, dur)


# ═════════════════════════ 45 · сорок пять лет · 6.08.2026 · Mail.ru · роза = Россия · архитектор миропорядка · золотой век · Путина нет ═════════════════════════
@scene("45")
def s45(t, dur):
    c_45 = cue("45", "Проходит сорок пять лет")
    c_date = cue("45", "Шестое августа")
    c_mail = cue("45", "портал Мейл ру")
    c_ros = cue("45", "Роза теперь Россия")
    c_arh = cue("45", "Архитектор нового миропорядка")
    c_zol = cue("45", "золотой век")
    c_im = cue("45", "Имени Путина в статье нет")
    t_mail = c_mail - 0.1
    t_map = c_ros - 0.1

    def let(tt, d):
        bg = wall_bg(tt, d)
        kk = C.seg(tt, 0.0, 0.8)
        kd = C.seg(t, c_date, c_date + 0.4)
        lays = [k.shkala(kk, [(0.0, "1981"), (1.0, "2026")], y=H * 0.5),
                n.plate("45 ЛЕТ", C.clamp(kk * 1.4 - 0.4) * (1 - kd), W * 0.5, H * 0.72, px=96, sub="проходит"),
                n.plate("6.08.2026", kd, W * 0.5, H * 0.72, px=96, sub="Mail.ru"),
                n.metka("толкование", "Mail.ru · 6.08.2026", C.seg(t, c_date, c_date + 0.5))]
        return lays_over(bg, lays)

    def mail(tt, d):
        fc = k.shot_img("shot_mailru-06-08-2026.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "mail.ru", "6 августа 2026", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("MAIL.RU", C.seg(tt, 0.2, 0.6), W * 0.11, H * 0.30, px=84, sub="портал"),
                n.metka("толкование", "Mail.ru · 6.08.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_MAIL, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def karta(tt, d):
        mp = eur_map(n.EURA, "Russia", "eura", tt, d, zoom=0.09, cx=0.6, cy=0.4, sweep=(0.3, 0.65))
        kr = C.seg(tt, 0.0, 0.5)
        ka = C.seg(t, c_arh, c_arh + 0.8)
        kz = C.seg(t, c_zol, c_zol + 0.4)
        ki = C.seg(t, c_im, c_im + 0.4)
        cx, cy = n.EURA.xy(45.0, 60.0)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        if ka > 0:
            for i in range(16):
                ang = math.radians(i * 22.5)
                L = 900 * C.out_cubic(ka)
                dd.line([(cx * SS, cy * SS), ((cx + L * math.cos(ang)) * SS, (cy + L * math.sin(ang)) * SS)], fill=ORANGE + (int(120 * ka),), width=3 * SS)
        lays = [C.done(lay), k.country_layer(n.EURA, ["Russia"], kr, color=C.RED, fill_a=70, key="rus"),
                roza_layer(kr, t, cx=cx, cy=cy, r=120),
                n.plate("РОЗА = РОССИЯ", kr, W * 0.5, H * 0.14, px=72, sub="по Mail.ru · 2026"),
                n.plate("АРХИТЕКТОР НОВОГО МИРОПОРЯДКА", ka * (1 - C.seg(t, c_zol - 0.3, c_zol)), W * 0.5, H * 0.86, px=56, sub="слова статьи"),
                n.slam("ЗОЛОТОЙ ВЕК", kz * (1 - C.seg(t, c_im - 0.3, c_im)), H * 0.86, 110, color=ORANGE),
                n.plate("ИМЕНИ ПУТИНА НЕТ", ki, W * 0.5, H * 0.86, px=72, sub="в статье"),
                n.metka("толкование", "Mail.ru · 6.08.2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    fn, tt, d = shots(t, [(0.0, let), (t_mail, mail), (t_map, karta)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_45, 0.4), (c_date, 0.4), (t_mail, 0.5), (t_map, 0.5), (c_arh, 0.3), (c_zol, 0.5), (c_im, 0.4)]), t, dur)


# ═════════════════════════ 46 · один цветок · французский президент → целая страна · строка не изменилась · тот, кого ждали, не назван ═════════════════════════
@scene("46")
def s46(t, dur):
    c_odin = cue("46", "Один цветок")
    c_fr = cue("46", "Сначала французский президент")
    c_str = cue("46", "Потом целая страна")
    c_ne = cue("46", "Строка за это время не изменилась")
    c_naz = cue("46", "так и не назван")
    mp = eur_map(k.EUR, "France", "eur", t, dur, zoom=0.08, cx=0.5, cy=0.45, sweep=(0.3, 0.7), dark=0.5)
    ko = C.seg(t, c_odin, c_odin + 0.5)
    kf = C.seg(t, c_fr, c_fr + 0.5)
    ks = C.seg(t, c_str, c_str + 0.6)
    kn = C.seg(t, c_ne, c_ne + 0.4)
    knz = C.seg(t, c_naz, c_naz + 0.4)
    fx_, fy_ = k.EUR.xy(2.3, 47.0)
    rx_, ry_ = k.EUR.xy(45.0, 58.0)
    u = C.out_cubic(ks)
    cx = C.lerp(W * 0.5 if kf <= 0 else fx_, rx_, u)
    cy = C.lerp(H * 0.5 if kf <= 0 else fy_, ry_, u)
    lays = [k.country_layer(k.EUR, ["France"], kf * (1 - u), color=C.RED, fill_a=60, key="fra_e"),
            k.country_layer(k.EUR, ["Russia"], ks, color=C.RED, fill_a=60, key="rus_e"),
            roza_layer(ko, t, cx=cx, cy=cy, r=150 + 60 * u),
            n.plate("ОДИН ЦВЕТОК", ko * (1 - kf), W * 0.5, H * 0.86, px=84, sub="одна строка"),
            n.plate("ФРАНЦУЗСКИЙ ПРЕЗИДЕНТ", kf * (1 - ks), W * 0.5, H * 0.86, px=64, sub="1981"),
            n.plate("ЦЕЛАЯ СТРАНА", ks * (1 - kn), W * 0.5, H * 0.86, px=72, sub="2026"),
            n.slam("СТРОКА НЕ ИЗМЕНИЛАСЬ", kn * (1 - C.seg(t, c_naz - 0.3, c_naz)), H * 0.86, 84),
            n.siluet_q(knz, W * 0.5, H * 0.46, h=420, name="тот, кого ждали", name_k=C.clamp(knz * 1.5 - 0.3)),
            n.slam("НЕ НАЗВАН", knz, H * 0.86, 120, color=C.RED),
            n.metka("текст", "V.96 · 1557", C.seg(t, c_ne, c_ne + 0.5)), n.karta_uslovna(1.0)]
    img = lays_over(n.shade(mp, 0.3 * knz), lays)
    return fin(hits(img, t, [(c_odin, 0.5), (c_fr, 0.4), (c_str, 0.5), (c_ne, 0.4), (c_naz, 0.5)]), t, dur)


# ═════════════════════════ 47 · третье будущее: деньги · VIII.28 в 3D (1568, стр. 30) · перевод · изваяния, идолы · раздутое золото · четыре слова — три прогноза ═════════════════════════
@scene("47")
def s47(t, dur):
    c_tr = cue("47", "Третье будущее")
    c_den = cue("47", "деньги")
    c_v = cue("47", "Восьмая центурия")
    c_kat = cue("47", "катрен двадцать восемь")
    c_l1 = cue("47", "Раздутые изваяния")
    c_l2 = cue("47", "после похищения")
    c_sl = cue("47", "Слово в оригинале")
    c_idol = cue("47", "изваяния, идолы")
    c_razd = cue("47", "Раздутое золото")
    c_chet = cue("47", "Четыре слова")
    c_tri = cue("47", "три прогноза")
    t_pg = c_v - 0.1

    def dengi(tt, d):
        bg = wall_bg(tt, d)
        kd = C.seg(t, c_den, c_den + 0.4)
        lays = [n.plate("ТРЕТЬЕ БУДУЩЕЕ", C.seg(tt, 0.0, 0.4) * (1 - kd), W * 0.5, H * 0.5, px=96, sub="после власти и войны", rise=0),
                n.slam("ДЕНЬГИ", kd, H * 0.5, 220, color=ORANGE),
                n.metka("текст", "VIII.28 · 1568", C.seg(tt, 0.2, 0.6))]
        return lays_over(n.shade(bg, 0.3 * kd), lays)

    def page(tt, d):
        vw = n.view_at(tt, [(0, "viii28"), (c_l1 - 0.3, "viii28t")])
        marks = [("viii28_head", C.seg(t, c_kat, c_kat + 0.4)), ("viii28_1", C.seg(t, c_l1, c_l1 + 0.5)), ("viii28_2", C.seg(t, c_l2, c_l2 + 0.5)),
                 ("viii28_lac", C.seg(t, c_l2 + 0.6, c_l2 + 1.0)), ("viii28_or", C.seg(t, c_razd, c_razd + 0.4)), ("viii28_enfl", C.seg(t, c_razd + 0.3, c_razd + 0.7))]
        img = n.scan_panel(n.P13, vw, tt, d, marks, title=T30, sub=S30, fly=(-26.0, 3.7, -9.0, 2.62), k_in=C.seg(tt, 0.0, 0.45))
        ki = C.seg(t, c_idol, c_idol + 0.4)
        kc = C.seg(t, c_chet, c_chet + 0.4)
        kt = C.seg(t, c_tri, c_tri + 0.4)
        img = n.shade(img, max(0.5 * ki, 0.55 * kc))
        lays = [n.plate("VIII", C.seg(t, c_v, c_v + 0.4), W * 0.11, H * 0.30, px=110, sub="центурия"),
                n.plate("28", C.seg(t, c_kat, c_kat + 0.4), W * 0.11, H * 0.52, px=110, sub="катрен"),
                n.plate("SIMULACHRES", C.seg(t, c_sl, c_sl + 0.4), W * 0.5, H * 0.14, px=72, sub="слово в оригинале"),
                n.slam("ИЗВАЯНИЯ · ИДОЛЫ", ki * (1 - C.seg(t, c_razd - 0.4, c_razd - 0.05)), H * 0.5, 110),
                n.plate("РАЗДУТОЕ ЗОЛОТО", C.seg(t, c_razd, c_razd + 0.4) * (1 - kc), W * 0.86, H * 0.40, px=56, sub="«d'or … enflés»", color=ORANGE),
                n.slam("ЧЕТЫРЕ СЛОВА", kc * (1 - kt), H * 0.46, 130),
                n.slam("ТРИ ПРОГНОЗА", kt, H * 0.62, 130, color=ORANGE),
                n.metka("текст", "издание 1568 · стр. 30", C.seg(tt, 0.3, 0.8)), C.caption(*CAP30, k=C.seg(tt, 0.3, 0.8))]
        img = lays_over(img, lays)
        return perevod_lines(img, t, PEREVOD28, [c_l1, c_l2], dur)

    fn, tt, d = shots(t, [(0.0, dengi), (t_pg, page)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_tr, 0.4), (c_den, 0.5), (t_pg, 0.5), (c_kat, 0.3), (c_l1, 0.4), (c_l2, 0.3), (c_sl, 0.3), (c_idol, 0.4), (c_razd, 0.4), (c_chet, 0.4), (c_tri, 0.5)]), t, dur)


# ═════════════════════════ 48 · Sky HISTORY: долговой кризис 2027 · раздутые деньги · по его же ключу катрен не подходит: 28 ≠ 27 · та же статья ═════════════════════════
@scene("48")
def s48(t, dur):
    c_sky = cue("48", "Скай Хистори связывает")
    c_dolg = cue("48", "с долговым кризисом")
    c_razd = cue("48", "Раздутые деньги")
    c_obes = cue("48", "которые обесценятся")
    c_sam = cue("48", "И сам замечает")
    c_ne = cue("48", "катрен не подходит")
    c_28 = cue("48", "Он двадцать восьмой")
    c_ta = cue("48", "Это та же статья")
    t_graf = c_razd - 0.1
    t_sam = c_sam - 0.1
    t_ta = c_ta - 0.1

    def sky(tt, d):
        fc = k.shot_img("shot_sky-history-2027.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "history.co.uk", "11 октября 2026", fly=(-22.0, 3.2, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kd = C.seg(t, c_dolg, c_dolg + 0.4)
        img = n.shade(img, 0.5 * kd)
        lays = [n.plate("SKY HISTORY", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=72, sub="11.10.2026"),
                n.slam("ДОЛГОВОЙ КРИЗИС 2027", kd, H * 0.5, 100, color=C.RED),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_SKY, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def graf(tt, d):
        bg = wall_bg(tt, d)
        kg = C.seg(tt, 0.0, 1.2)
        ko = C.seg(t, c_obes, c_obes + 0.5)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        x0, x1, y0 = SAFE_X + 80, W - SAFE_X - 80, H * 0.72
        pts = []
        N = 40
        for i in range(N + 1):
            u = i / N
            if u > C.out_cubic(kg):
                break
            yv = y0 - (H * 0.36) * (u ** 1.6) * (1 - 0.95 * C.out_cubic(ko) * max(0.0, (u - 0.7) / 0.3)) if u > 0.7 and ko > 0 else y0 - (H * 0.36) * (u ** 1.6)
            pts.append(((x0 + (x1 - x0) * u) * SS, yv * SS))
        if len(pts) > 1:
            dd.line(pts, fill=(ORANGE if ko <= 0 else C.RED) + (255,), width=8 * SS)
        dd.line([(x0 * SS, y0 * SS), (x1 * SS, y0 * SS)], fill=C.GREY + (200,), width=3 * SS)
        lays = [C.done(lay),
                n.plate("РАЗДУТЫЕ ДЕНЬГИ", C.seg(tt, 0.2, 0.6) * (1 - C.seg(t, c_obes - 0.3, c_obes)), W * 0.5, H * 0.16, px=84, sub="по Sky HISTORY", color=ORANGE),
                n.slam("ОБЕСЦЕНЯТСЯ", ko, H * 0.16, 110, color=C.RED),
                label("ГРАФИК УСЛОВЕН", 1.0, H - 44, 20, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def sam(tt, d):
        bg = wall_bg(tt, d)
        kn = C.seg(t, c_ne, c_ne + 0.4)
        k28 = C.seg(t, c_28, c_28 + 0.5)
        lays = [n.plate("САМ ЗАМЕЧАЕТ", C.seg(tt, 0.0, 0.4) * (1 - kn), W * 0.5, H * 0.5, px=96, sub="по своему же ключу", rise=0),
                n.slam("КАТРЕН НЕ ПОДХОДИТ", kn * (1 - k28), H * 0.5, 100),
                n.plate("28", k28, W * 0.36, H * 0.46, px=200, sub="этот катрен"),
                label("≠", k28, H * 0.46 + 60, 150, C.RED, x=W * 0.5, track=0.0),
                n.plate("27", k28, W * 0.64, H * 0.46, px=200, sub="ключ к году", color=GREY_M),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * kn), lays)

    def ta(tt, d):
        fc = k.shot_img("shot_sky-history-2027.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "history.co.uk", "11 октября 2026", fly=(8.0, 2.8, -6.0, 2.6), k_in=C.seg(tt, 0.0, 0.35))
        lays = [n.plate("ТА ЖЕ СТАТЬЯ", C.seg(tt, 0.1, 0.5), W * 0.5, H * 0.14, px=72, sub="где 27-й катрен объявлен ключом"),
                n.metka("толкование", "Sky HISTORY · 11.10.2026", 1.0), C.caption(*CAP_SKY, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, sky), (t_graf, graf), (t_sam, sam), (t_ta, ta)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_sky, 0.4), (c_dolg, 0.5), (t_graf, 0.5), (c_obes, 0.5), (t_sam, 0.5), (c_ne, 0.4), (c_28, 0.5), (t_ta, 0.5)]), t, dur)


# ═════════════════════════ 49 · Марио Ридинг, 2009 · каждому году своя глава · «Шесть удачливых игроков» · крах в 2028 ═════════════════════════
@scene("49")
def s49(t, dur):
    c_rid = cue("49", "Марио Ридинг")
    c_kn = cue("49", "в книге две тысячи девятого")
    c_gl = cue("49", "каждому году свою главу")
    c_27 = cue("49", "Глава о двадцать седьмом")
    c_sh = cue("49", "Шесть удачливых игроков")
    c_krah = cue("49", "Крах у него годом позже")
    c_28 = cue("49", "В двадцать восьмом")
    bg = wall_bg(t, dur, sway=200)
    kr = C.seg(t, c_rid, c_rid + 0.5)
    kk = C.seg(t, c_kn, c_kn + 0.5)
    kg = C.seg(t, c_gl, c_gl + 1.0)
    k27 = C.seg(t, c_27, c_27 + 0.4)
    ks = C.seg(t, c_sh, c_sh + 0.5)
    kkr = C.seg(t, c_krah, c_krah + 0.4)
    k28 = C.seg(t, c_28, c_28 + 0.5)
    lays = [n.siluet_q(kr, W * 0.18, H * 0.48, h=400, name="Марио Ридинг", name_k=C.clamp(kr * 1.5 - 0.3)),
            k.foto_card("ctx_reading-book-cover.jpg", kk, t, cx=W * 0.34, cy=H * 0.50, w=260, cap="книга 2009 года", bw=False, rot=-3.0, rise=90)]
    for i, yr in enumerate(["2025", "2026", "2027", "2028", "2029"]):
        kc = C.clamp(kg * 5 - i)
        col = ORANGE if (yr == "2027" and k27 > 0) else (C.RED if (yr == "2028" and k28 > 0) else C.WHITE)
        lays.append(n.plate(yr, kc, W * 0.70 + (i - 2) * 185, H * 0.26, px=36, sub="глава", color=col))
    lays += [n.plate("«ШЕСТЬ УДАЧЛИВЫХ ИГРОКОВ»", ks, W * 0.70, H * 0.52, px=52, sub="глава о 2027 годе", color=ORANGE),
             n.slam("КРАХ", kkr * (1 - C.seg(t, c_28 - 0.3, c_28)), H * 0.80, 150, color=C.RED, x=W * 0.70),
             n.plate("КРАХ — 2028", k28, W * 0.70, H * 0.80, px=84, sub="годом позже", color=C.RED),
             n.metka("толкование", "М. Ридинг · книга 2009", C.seg(t, c_rid, c_rid + 0.5))]
    img = lays_over(bg, lays)
    return fin(hits(img, t, [(c_rid, 0.5), (c_kn, 0.4), (c_gl, 0.3), (c_27, 0.3), (c_sh, 0.4), (c_krah, 0.5), (c_28, 0.4)]), t, dur)


# ═════════════════════════ 50 · Джон Хог · «Сан» → АБН24 · 2027 тяжёлый: США обвал · НАТО—Россия · Иран ядерный риск · не Нострадамус ═════════════════════════
@scene("50")
def s50(t, dur):
    c_gol = cue("50", "И голос из Америки")
    c_hog = cue("50", "Джон Хог")
    c_okt = cue("50", "В октябре двадцать шестого")
    c_san = cue("50", "британская газета")
    c_ros = cue("50", "российское агентство")
    c_tyaz = cue("50", "у него тяжёлый")
    c_usa = cue("50", "Для Соединённых Штатов")
    c_sverh = cue("50", "конец роли сверхдержавы")
    c_nato = cue("50", "Между НАТО и Россией")
    c_zav = cue("50", "по оружейным заводам")
    c_iran = cue("50", "Вокруг Ирана")
    c_katr = cue("50", "Катренов в пересказе нет")
    c_im = cue("50", "Имени Путина тоже")
    c_slova = cue("50", "Это слова Хога")
    t_abn = c_okt - 0.1
    t_map = c_tyaz - 0.1
    t_fin = c_katr - 0.1

    def golos(tt, d):
        mp = eur_map(WORLD, "United States of America", "world", tt, d, zoom=0.08, cx=0.25, cy=0.4, sweep=(0.2, 0.3), dark=0.5)
        kh = C.seg(t, c_hog, c_hog + 0.5)
        lays = [k.country_layer(WORLD, ["United States of America"], C.seg(tt, 0.0, 0.5), color=C.RED, fill_a=60, key="usa"),
                n.plate("ГОЛОС ИЗ АМЕРИКИ", C.seg(tt, 0.0, 0.4) * (1 - kh), W * 0.5, H * 0.14, px=72, sub="толкователь"),
                n.siluet_q(kh, W * 0.72, H * 0.48, h=420, name="Джон Хог", name_k=C.clamp(kh * 1.5 - 0.3)),
                label("ТОЛКОВАТЕЛЬ НОСТРАДАМУСА · США", kh, H * 0.86, 34, C.WHITE, x=W * 0.72, track=0.5),
                n.metka("толкование", "Дж. Хог · октябрь 2026", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def abn(tt, d):
        fc = k.shot_img("shot_abnews-24-10-2026.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "АБН24 · abnews.ru", "24 октября 2026", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ks = C.seg(t, c_san, c_san + 0.4)
        kr = C.seg(t, c_ros, c_ros + 0.4)
        lays = [n.plate("ОКТЯБРЬ 2026", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=72, sub="прогноз"),
                n.plate("THE SUN", ks, W * 0.11, H * 0.52, px=72, sub="британская газета"),
                n.plate("АБН24", kr, W * 0.11, H * 0.74, px=72, sub="российское агентство"),
                n.metka("толкование", "Дж. Хог · The Sun → АБН24 · 24.10.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_ABN, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def karta(tt, d):
        mp = eur_map(WORLD, "Russia", "world_r", tt, d, zoom=0.07, cx=0.5, cy=0.4, sweep=(0.2, 0.7), dark=0.45)
        kt = C.seg(t, c_tyaz, c_tyaz + 0.4)
        ku = C.seg(t, c_usa, c_usa + 0.5)
        ksv = C.seg(t, c_sverh, c_sverh + 0.4)
        kn = C.seg(t, c_nato, c_nato + 0.6)
        kz = C.seg(t, c_zav, c_zav + 0.4)
        ki = C.seg(t, c_iran, c_iran + 0.5)
        lays = [n.slam("2027 — ТЯЖЁЛЫЙ", kt * (1 - ku), H * 0.5, 120, color=C.RED),
                k.country_layer(WORLD, ["United States of America"], ku, color=C.RED, fill_a=70, key="usa2"),
                n.plate("США: ФИНАНСОВЫЙ ОБВАЛ", ku * (1 - kn), *WORLD.xy(-98.0, 27.0), px=48, sub="конец роли сверхдержавы" if ksv > 0 else "по Хогу", color=C.RED),
                k.country_layer(WORLD, ["Russia"], kn, color=C.RED, fill_a=60, key="rus_w"),
                K.line_layer([(4.35, 50.85), (20.0, 53.0), (37.6, 55.75)], kn, okno=WORLD, color=C.RED, width=6, dash=(24, 14)),
                n.plate("НАТО — РОССИЯ: ЭСКАЛАЦИЯ", kn * (1 - ki), W * 0.60, H * 0.30, px=48, sub="удары по оружейным заводам Европы" if kz > 0 else "по Хогу", color=C.RED),
                k.country_layer(WORLD, ["Iran"], ki, color=ORANGE, fill_a=90, key="iran_w"),
                k.pulse(WORLD, "Тегеран", t, ki),
                n.plate("ИРАН: ЯДЕРНЫЙ РИСК", ki, *WORLD.xy(52.0, 24.0), px=48, sub="по Хогу", color=ORANGE),
                n.metka("толкование", "Дж. Хог · 2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def fin_(tt, d):
        bg = wall_bg(tt, d)
        kk = C.seg(tt, 0.0, 0.4)
        ki = C.seg(t, c_im, c_im + 0.4)
        ks = C.seg(t, c_slova, c_slova + 0.4)
        lays = [n.plate("КАТРЕНОВ НЕТ", kk, W * 0.30, H * 0.40, px=72, sub="в пересказе"),
                n.plate("ИМЕНИ ПУТИНА НЕТ", ki, W * 0.70, H * 0.40, px=72, sub="тоже"),
                n.slam("СЛОВА ХОГА, НЕ НОСТРАДАМУСА", ks, H * 0.70, 84, color=ORANGE),
                n.metka("толкование", "Дж. Хог · 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * ks), lays)

    fn, tt, d = shots(t, [(0.0, golos), (t_abn, abn), (t_map, karta), (t_fin, fin_)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_gol, 0.4), (c_hog, 0.5), (t_abn, 0.5), (c_san, 0.3), (c_ros, 0.3), (t_map, 0.5), (c_usa, 0.5), (c_nato, 0.5), (c_iran, 0.5), (t_fin, 0.5), (c_im, 0.3), (c_slova, 0.5)]), t, dur)


# ═════════════════════════ 51 · контекст · бюджет и прогноз ЦБ в 3D · цифры, а не образы · планы, не итог ═════════════════════════
@scene("51")
def s51(t, dur):
    c_kon = cue("51", "Контекст")
    c_bum = cue("51", "есть свои бумаги")
    c_bud = cue("51", "закон о бюджете")
    c_cb = cue("51", "прогноз Центрального банка")
    c_cif = cue("51", "В них цифры")
    c_plan = cue("51", "Но и это планы")
    c_itog = cue("51", "Не итог")
    t_bud = c_bud - 0.1
    t_cb = c_cb - 0.1

    def kon(tt, d):
        mp = eur_map(MSK, "Russia", "msk", tt, d, zoom=0.10, cx=0.45, cy=0.5, sweep=(0.3, 0.5))
        kb = C.seg(t, c_bum, c_bum + 0.4)
        lays = [k.country_layer(MSK, ["Russia"], C.seg(tt, 0.0, 0.5), color=C.RED, fill_a=55, key="rus_m"),
                k.pulse(MSK, "Москва", t, C.seg(tt, 0.3, 0.8)), K.city_layer(["Москва"], C.seg(tt, 0.3, 0.8), okno=MSK, px=34, side={"Москва": "l"}, color=C.WHITE),
                n.slam("КОНТЕКСТ", C.seg(t, c_kon, c_kon + 0.3) * (1 - kb), H * 0.5, 160, color=GREY_M),
                n.plate("СВОИ БУМАГИ НА 2027", kb, W * 0.5, H * 0.5, px=72, sub="у России", rise=0),
                n.metka("контекст", "официальные документы · 2026", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.35), lays)

    def bud(tt, d):
        fc = k.shot_img("ctx_budget-2027-page2-infografika.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Минфин России", "Бюджет для граждан 2027–2029", fly=(-22.0, 3.2, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("ЗАКОН О БЮДЖЕТЕ", C.seg(tt, 0.1, 0.5), W * 0.5, H * 0.14, px=64, sub="2027–2029"),
                n.metka("контекст", "Минфин России · 2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_BUD, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def cb(tt, d):
        fc = k.shot_img("ctx_cbr-ondkp-page226-tablica.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Банк России", "Основные направления ДКП · 2027", fly=(22.0, 3.2, 9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kc = C.seg(t, c_cif, c_cif + 0.4)
        kp = C.seg(t, c_plan, c_plan + 0.4)
        ki = C.seg(t, c_itog, c_itog + 0.3)
        img = n.shade(img, max(0.4 * kc, 0.55 * kp))
        lays = [n.plate("ПРОГНОЗ ЦБ", C.seg(tt, 0.1, 0.5) * (1 - kc), W * 0.5, H * 0.14, px=64, sub="на 2027 год"),
                n.slam("ЦИФРЫ, А НЕ ОБРАЗЫ", kc * (1 - C.seg(t, c_plan - 0.3, c_plan)), H * 0.5, 100),
                n.slam("НО И ЭТО ПЛАНЫ", kp * (1 - C.seg(t, c_itog - 0.3, c_itog)), H * 0.5, 110, color=GREY_M),
                n.slam("НЕ ИТОГ", ki, H * 0.5, 150, color=C.RED),
                n.metka("контекст", "Банк России · 2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_CBR, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, kon), (t_bud, bud), (t_cb, cb)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_kon, 0.5), (c_bum, 0.3), (t_bud, 0.5), (t_cb, 0.5), (c_cif, 0.4), (c_plan, 0.4), (c_itog, 0.5)]), t, dur)


# ═════════════════════════ 52 · три версии о деньгах · долговой кризис · шесть игроков · обвал доллара · в строке: золото, серебро, озеро ═════════════════════════
@scene("52")
def s52(t, dur):
    c_tri = cue("52", "Три версии о деньгах")
    c_dolg = cue("52", "Долговой кризис")
    c_sh = cue("52", "Шесть удачливых игроков")
    c_ob = cue("52", "Обвал доллара")
    c_str = cue("52", "А в строке")
    c_zol = cue("52", "только золото")
    vw = n.view_at(t, [(0, "viii28t")])
    img = n.scan_panel(n.P13, vw, t, dur, [("viii28_or", C.seg(t, c_zol, c_zol + 0.5)), ("viii28_lac", C.seg(t, c_zol + 0.5, c_zol + 0.9))], title=T30, sub=S30 + " · итог", fly=(16.0, 3.0, 4.0, 2.56), k_in=C.seg(t, 0.0, 0.4))
    kt = C.seg(t, c_tri, c_tri + 0.3) * (1 - C.seg(t, c_dolg - 0.4, c_dolg - 0.05))
    k1 = C.seg(t, c_dolg, c_dolg + 0.4)
    k2 = C.seg(t, c_sh, c_sh + 0.4)
    k3 = C.seg(t, c_ob, c_ob + 0.4)
    ks = C.seg(t, c_str, c_str + 0.4)
    gone = 1 - C.seg(t, c_str - 0.2, c_str + 0.1)
    img = n.shade(img, max(0.6 * kt, 0.6 * k1 * gone))
    lays = [n.slam("ТРИ ВЕРСИИ О ДЕНЬГАХ", kt, H * 0.5, 100),
            n.plate("ДОЛГОВОЙ КРИЗИС", k1 * gone, W * 0.18, H * 0.40, px=44, sub="Sky HISTORY"),
            n.plate("ШЕСТЬ ИГРОКОВ", k2 * gone, W * 0.5, H * 0.52, px=44, sub="М. Ридинг"),
            n.plate("ОБВАЛ ДОЛЛАРА", k3 * gone, W * 0.82, H * 0.40, px=44, sub="Дж. Хог"),
            n.plate("В СТРОКЕ", ks, W * 0.5, H * 0.14, px=72, sub="только"),
            n.plate("ЗОЛОТО · СЕРЕБРО · ОЗЕРО", C.seg(t, c_zol, c_zol + 0.5), W * 0.5, H * 0.86, px=64, sub="и ничего больше", color=ORANGE),
            n.metka("толкование", "три версии · 2009–2026", C.seg(t, c_dolg, c_dolg + 0.5) * gone),
            n.metka("текст", "издание 1568 · стр. 30", ks), C.caption(*CAP30, k=1.0)]
    img = lays_over(img, lays)
    return fin(hits(img, t, [(c_tri, 0.5), (c_dolg, 0.4), (c_sh, 0.4), (c_ob, 0.4), (c_str, 0.5), (c_zol, 0.5)]), t, dur, fo=0.4)


# ═══════════════════════════════════════════ ОТРЕЗОК 7 · сцены 53–65 · эпизоды 8 «Пресса» и 9 «Голоса и скептики» (07.12) ═══════════════════════════════════════════
CAP_BLOK = ("bloknot.ru", "9 декабря 2025", "снимок страницы")
CAP_IRISH = ("The Irish Times", "5 января 2026", "снимок страницы")
CAP_IBT = ("International Business Times", "2026", "снимок страницы")
CAP_TSJ = ("Tiempo de San Juan · Аргентина", "28 февраля 2022", "снимок страницы")
CAP_DG = ("Daily Galaxy · через Wayback", "декабрь 2024", "снимок страницы")
CAP_RAM = ("weekend.rambler.ru", "18 июля 2021", "снимок страницы")
CAP_I26 = ("Les Prophéties · Амстердам, 1668", "Центурия I · катрен XXVI · стр. 41", "скан издания")
SAM = K.Okno(lon=(-90.0, -30.0), lat=(-45.0, 15.0))
WORLD2 = K.Okno(lon=(-30.0, 100.0), lat=(0.0, 70.0))
PRESS4 = ["shot_bloknot-09-12-2025-roy-pchel.jpg", "shot_irishtimes-05-01-2026.jpg", "shot_ibtimes-thunderbolt-2026.jpg", "shot_dailygalaxy-12-2024-wayback.jpg"]


def press_strip(tt, k, names, y=H * 0.5, speed=140.0, w=420):
    """лента карточек прессы едет по экрану (явный монтаж из снятых снимков)"""
    lays = []
    n_ = len(names)
    step = w + 60
    off = (tt * speed) % (step * n_)
    for i in range(n_ * 2 + 2):
        x = W + step - off + (i - n_ - 1) * step
        if -w < x < W + w:
            nm = names[i % n_]
            card = n._fit(Image.open(C.apath(nm)).convert("RGB") if False else n._shot(nm, 0.0), (w, int(w * 1.25)))
            lays.append(V.card_layer(card, x, y + 10 * math.sin(tt + i), scale=1.0, rot=(-2.0 if i % 2 else 2.0), a=C.clamp(k * 2)))
    return lays


# ═════════════════════════ 53 · новая жизнь в газетах · лента заголовков · четыре сюжета · от Индии до Ирландии ═════════════════════════
@scene("53")
def s53(t, dur):
    c_kon = cue("53", "С конца две тысячи двадцать пятого")
    c_zh = cue("53", "началась новая жизнь")
    c_gaz = cue("53", "В газетах")
    c_4 = cue("53", "Четыре сюжета")
    c_ind = cue("53", "от Индии до Ирландии")
    t_map = c_ind - 0.1

    def lenta(tt, d):
        bg = wall_bg(tt, d)
        kg = C.seg(t, c_gaz, c_gaz + 0.5)
        k4 = C.seg(t, c_4, c_4 + 0.4)
        lays = press_strip(tt, kg, PRESS4, y=H * 0.5)
        lays += [n.plate("КОНЕЦ 2025", C.seg(tt, 0.0, 0.4) * (1 - kg), W * 0.5, H * 0.5, px=110, sub="новая жизнь Нострадамуса", rise=0),
                 n.slam("В ГАЗЕТАХ", kg * (1 - k4), H * 0.86, 110),
                 n.plate("ЧЕТЫРЕ СЮЖЕТА", k4, W * 0.5, H * 0.86, px=84, sub="обошли мир"),
                 n.metka("слух", "пресса · 2025–2026", C.seg(t, c_gaz, c_gaz + 0.5))]
        return lays_over(n.shade(bg, 0.25 * kg), lays)

    def karta(tt, d):
        mp = eur_map(WORLD2, "India", "w2", tt, d, zoom=0.07, cx=0.5, cy=0.4, sweep=(0.8, 0.2), dark=0.45)
        kk = C.seg(tt, 0.0, 0.9)
        lays = [k.country_layer(WORLD2, ["India"], C.clamp(kk * 2), color=C.RED, fill_a=60, key="ind"),
                k.country_layer(WORLD2, ["Ireland"], C.clamp(kk * 2 - 1), color=C.RED, fill_a=80, key="irl"),
                K.line_layer([(77.2, 28.6), (45.0, 45.0), (10.0, 52.0), (-6.3, 53.3)], kk, okno=WORLD2, color=C.RED, width=6, dash=(24, 14)),
                n.country_label("Индия", C.clamp(kk * 2), *WORLD2.xy(79.0, 22.0), px=36),
                n.country_label("Ирландия", C.clamp(kk * 2 - 1), *WORLD2.xy(-9.0, 56.5), px=36),
                n.plate("ОТ ИНДИИ ДО ИРЛАНДИИ", kk, W * 0.5, H * 0.86, px=72, sub="четыре сюжета"),
                n.metka("слух", "пресса · 2025–2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    fn, tt, d = shots(t, [(0.0, lenta), (t_map, karta)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_kon, 0.4), (c_gaz, 0.5), (c_4, 0.4), (t_map, 0.5)]), t, dur)


# ═════════════════════════ 54 · первый: рой пчёл · bloknot 19.12 · пчёлы = Путин и Трамп · Украина / Газа · Irish Times 5.01 · номер катрена разный · вирусный слух ═════════════════════════
@scene("54")
def s54(t, dur):
    c_perv = cue("54", "Первый")
    c_roy = cue("54", "Великий рой пчёл")
    c_19 = cue("54", "Девятнадцатого декабря")
    c_pch = cue("54", "пчёлы это Путин и Трамп")
    c_vm = cue("54", "Вместе")
    c_dva = cue("54", "Прочтений два")
    c_ukr = cue("54", "Переговоры об Украине")
    c_gaza = cue("54", "мирный план Трампа для Газы")
    c_5 = cue("54", "Пятого января")
    c_usm = cue("54", "повторяет версию с усмешкой")
    c_nom = cue("54", "Номер катрена в газетах разный")
    c_I = cue("54", "У одних первая")
    c_IV = cue("54", "У других четвёртая")
    c_vir = cue("54", "образцом вирусного слуха")
    t_blok = c_19 - 0.1
    t_pch = c_pch - 0.2
    t_map = c_dva - 0.1
    t_ir = c_5 - 0.1
    t_nom = c_nom - 0.1

    def perv(tt, d):
        bg = wall_bg(tt, d)
        kr = C.seg(t, c_roy, c_roy + 1.2)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        if kr > 0:
            import random
            rnd = random.Random(7)
            for i in range(140):
                ang = rnd.random() * 6.283
                rr = (60 + 420 * rnd.random()) * C.out_cubic(kr)
                x = W * 0.5 + rr * math.cos(ang + t * 0.6) + 8 * math.sin(t * 9 + i)
                y = H * 0.5 + rr * 0.6 * math.sin(ang + t * 0.6) + 8 * math.cos(t * 7 + i)
                dd.ellipse([(x - 6) * SS, (y - 4) * SS, (x + 6) * SS, (y + 4) * SS], fill=ORANGE + (int(220 * kr),))
        lays = [n.plate("ПЕРВЫЙ", C.seg(t, c_perv, c_perv + 0.3) * (1 - kr), W * 0.5, H * 0.5, px=130, sub="сюжет", rise=0),
                C.done(lay), n.plate("«ВЕЛИКИЙ РОЙ ПЧЁЛ ПОДНИМЕТСЯ ИЗ ТЬМЫ»", kr, W * 0.5, H * 0.86, px=48, sub="как цитирует пресса"),
                n.metka("слух", "пересказ прессы · декабрь 2025", C.seg(t, c_roy, c_roy + 0.5))]
        return lays_over(bg, lays)

    def blok(tt, d):
        fc = k.shot_img("shot_bloknot-09-12-2025-roy-pchel.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "bloknot.ru", "9 декабря 2025", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("ДЕКАБРЬ 2025", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=72, sub="российский сайт"),
                n.plate("ПЕРЕСКАЗ БРИТАНСКОЙ ПРЕССЫ", C.seg(tt, 0.4, 0.8), W * 0.5, H * 0.14, px=48, sub="слух в слухе"),
                n.metka("слух", "bloknot.ru · 9.12.2025", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_BLOK, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def pchely(tt, d):
        bg = wall_bg(tt, d)
        kp = C.seg(tt, 0.0, 0.5)
        kv = C.seg(t, c_vm, c_vm + 0.4)
        lays = [n.plate("ПЧЁЛЫ =", kp, W * 0.5, H * 0.14, px=72, sub="по пересказу"),
                n.portret("putin", kp, t, cx=W * 0.34, cy=H * 0.52, h=480, ang=-1.5, rise=120),
                n.portret("trump", C.clamp(kp * 1.3 - 0.3), t, cx=W * 0.66, cy=H * 0.52, h=480, ang=1.5, rise=120),
                n.slam("ВМЕСТЕ · ПРОТИВ ОБЩИХ ВРАГОВ", kv, H * 0.88, 72, color=ORANGE),
                n.metka("слух", "пересказ прессы · 2025", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def karta(tt, d):
        mp = eur_map(n.EURA, "Ukraine", "eura_u", tt, d, zoom=0.08, cx=0.5, cy=0.5, sweep=(0.3, 0.6))
        kd = C.seg(tt, 0.0, 0.4)
        ku = C.seg(t, c_ukr, c_ukr + 0.5)
        kg = C.seg(t, c_gaza, c_gaza + 0.5)
        lays = [n.plate("ПРОЧТЕНИЙ ДВА", kd * (1 - ku), W * 0.5, H * 0.5, px=96, sub="у одного слуха", rise=0),
                k.country_layer(n.EURA, ["Ukraine"], ku, color=ORANGE, fill_a=90, key="ukr"),
                n.plate("1 · ПЕРЕГОВОРЫ ОБ УКРАИНЕ", ku, W * 0.28, H * 0.86, px=48, sub="прочтение первое"),
                k.pulse(n.EURA, "Газа", t, kg), K.city_layer(["Газа"], kg, okno=n.EURA, px=32, side={"Газа": "r"}, color=C.WHITE),
                n.plate("2 · ПЛАН ТРАМПА ДЛЯ ГАЗЫ", kg, W * 0.72, H * 0.86, px=48, sub="прочтение второе"),
                n.metka("слух", "пересказ прессы · 2025", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def irish(tt, d):
        fc = k.shot_img("shot_irishtimes-05-01-2026.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "The Irish Times", "5 января 2026", fly=(22.0, 3.2, 9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ku = C.seg(t, c_usm, c_usm + 0.4)
        lays = [n.plate("5.01.2026", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=84, sub="Ирландия"),
                n.slam("С УСМЕШКОЙ", ku, H * 0.5, 120, color=ORANGE),
                n.metka("толкование", "The Irish Times · 5.01.2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_IRISH, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(n.shade(img, 0.4 * ku), lays)

    def nomer(tt, d):
        bg = wall_bg(tt, d)
        kn = C.seg(tt, 0.0, 0.4)
        k1 = C.seg(t, c_I, c_I + 0.4)
        k4 = C.seg(t, c_IV, c_IV + 0.4)
        kv = C.seg(t, c_vir, c_vir + 0.4)
        lays = [n.plate("НОМЕР КАТРЕНА — РАЗНЫЙ", kn * (1 - kv), W * 0.5, H * 0.14, px=64, sub="в газетах"),
                n.plate("I", k1 * (1 - kv), W * 0.28, H * 0.46, px=200, sub="у одних — первая центурия"),
                n.plate("IV", k4 * (1 - kv), W * 0.72, H * 0.46, px=200, sub="у других — четвёртая"),
                word("?", C.clamp(k4 * 1.5 - 0.5) * (1 - kv), H * 0.46 + 60, 160, "head", C.RED, 0.0, x=W * 0.5, rise=20),
                n.slam("ВИРУСНЫЙ СЛУХ", kv, H * 0.5, 150, color=C.RED),
                label("ТАК НАЗЫВАЮТ ЭТУ ИСТОРИЮ ФРАНЦУЗСКИЕ СКЕПТИКИ", kv, H * 0.68, 32, C.GREY_L, track=0.5),
                n.metka("слух", "пресса · 2025–2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * kv), lays)

    fn, tt, d = shots(t, [(0.0, perv), (t_blok, blok), (t_pch, pchely), (t_map, karta), (t_ir, irish), (t_nom, nomer)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_perv, 0.5), (c_roy, 0.4), (t_blok, 0.5), (t_pch, 0.5), (c_vm, 0.3), (t_map, 0.5), (c_ukr, 0.3), (c_gaza, 0.3), (t_ir, 0.5), (c_usm, 0.4), (t_nom, 0.5), (c_I, 0.3), (c_IV, 0.3), (c_vir, 0.5)]), t, dur)


# ═════════════════════════ 55 · второй: молния среди дня · I.26 (1668) · кто он? Трамп · Путин · «любители заговоров» ═════════════════════════
@scene("55")
def s55(t, dur):
    c_vt = cue("55", "Второй")
    c_mol = cue("55", "Великий муж будет поражён")
    c_kto = cue("55", "Кто он?")
    c_brit = cue("55", "Британское издание")
    c_tr = cue("55", "Трамп")
    c_put = cue("55", "Или Путин")
    c_lub = cue("55", "любителями заговоров")
    t_ibt = c_brit - 0.1
    t_lub = c_lub - 0.3

    def molniya(tt, d):
        bg = wall_bg(tt, d)
        km = C.seg(t, c_mol, c_mol + 0.3)
        kk = C.seg(t, c_kto, c_kto + 0.4)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        if km > 0:
            pts = [(W * 0.5, 0), (W * 0.47, H * 0.18), (W * 0.52, H * 0.22), (W * 0.46, H * 0.38), (W * 0.51, H * 0.40), (W * 0.48, H * 0.52)]
            pts = [(x * SS, y * SS * C.out_cubic(km)) for x, y in pts]
            dd.line(pts, fill=C.WHITE + (255,), width=10 * SS)
            dd.line(pts, fill=(255, 240, 200, 140), width=26 * SS)
        fl = C.seg(t, c_mol, c_mol + 0.08) * (1 - C.seg(t, c_mol + 0.08, c_mol + 0.3))
        lays = [n.plate("ВТОРОЙ", C.seg(t, c_vt, c_vt + 0.3) * (1 - km), W * 0.5, H * 0.5, px=130, sub="сюжет", rise=0),
                C.done(lay), n.siluet_q(km, W * 0.5, H * 0.66, h=360, name="великий муж", name_k=C.clamp(km * 1.5 - 0.3)),
                k.foto_card("1668_p41_i26.jpg", C.seg(t, c_mol + 0.3, c_mol + 0.8), t, cx=W * 0.84, cy=H * 0.50, w=300, cap="I.26 · Амстердам, 1668", bw=False, rot=3.0, rise=90),
                n.plate("«ПОРАЖЁН МОЛНИЕЙ СРЕДИ ДНЯ»", km, W * 0.5, H * 0.14, px=52, sub="катрен I.26 · сверено по скану 1668"),
                n.slam("КТО ОН?", kk, H * 0.5, 110, color=C.RED, x=W * 0.22),
                n.metka("текст", "I.26 · издание 1668 · стр. 41", C.seg(t, c_mol, c_mol + 0.5))]
        out = lays_over(bg, lays)
        return Image.blend(out, Image.new("RGB", out.size, C.WHITE), 0.7 * fl) if fl > 0 else out

    def ibt(tt, d):
        fc = k.shot_img("shot_ibtimes-thunderbolt-2026.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "International Business Times", "2026", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        ktr = C.seg(t, c_tr, c_tr + 0.5)
        kpu = C.seg(t, c_put, c_put + 0.5)
        lays = [n.plate("БРИТАНСКОЕ ИЗДАНИЕ", C.seg(tt, 0.1, 0.5), W * 0.5, H * 0.14, px=56, sub="приводит догадки"),
                n.portret("trump", ktr, t, cx=W * 0.14, cy=H * 0.56, h=400, ang=-2.0, rise=100),
                n.portret("putin", kpu, t, cx=W * 0.86, cy=H * 0.56, h=400, ang=2.0, rise=100),
                word("?", ktr, H * 0.30, 120, "head", C.RED, 0.0, x=W * 0.14, rise=20),
                word("?", kpu, H * 0.30, 120, "head", C.RED, 0.0, x=W * 0.86, rise=20),
                n.metka("слух", "IBTimes · 2026", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_IBT, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def lub(tt, d):
        bg = wall_bg(tt, d)
        kl = C.seg(t, c_lub, c_lub + 0.4)
        lays = [n.plate("АВТОРЫ ДОГАДОК —", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.34, px=72, sub="по словам самого издания"),
                n.slam("«ЛЮБИТЕЛИ ЗАГОВОРОВ»", kl, H * 0.58, 100, color=ORANGE),
                n.metka("слух", "IBTimes · 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * kl), lays)

    fn, tt, d = shots(t, [(0.0, molniya), (t_ibt, ibt), (t_lub, lub)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_vt, 0.5), (c_mol, 0.7), (c_kto, 0.4), (t_ibt, 0.5), (c_tr, 0.3), (c_put, 0.3), (t_lub, 0.5), (c_lub, 0.4)]), t, dur)


# ═════════════════════════ 56 · третий: семь месяцев великой войны · Руан и Эврё · Sky HISTORY → Украина · Трамп и Путин · года в строке нет · 2026 · война не по календарю ═════════════════════════
@scene("56")
def s56(t, dur):
    c_tr = cue("56", "Третий")
    c_sem = cue("56", "Семь месяцев великой войны")
    c_ru = cue("56", "названы Руан и Эврё")
    c_norm = cue("56", "города Нормандии")
    c_sky = cue("56", "Скай Хистори прикладывает")
    c_ukr = cue("56", "к войне России и Украины")
    c_pob = cue("56", "крупные победы")
    c_og = cue("56", "И оговаривается")
    c_net = cue("56", "года в строке нет")
    c_26 = cue("56", "к двадцать шестому году")
    c_priv = cue("56", "нет привычки")
    t_norm = c_ru - 0.1
    t_sky = c_sky - 0.1
    t_og = c_og - 0.1

    def tret(tt, d):
        bg = wall_bg(tt, d)
        ks = C.seg(t, c_sem, c_sem + 0.5)
        lays = [n.plate("ТРЕТИЙ", C.seg(t, c_tr, c_tr + 0.3) * (1 - ks), W * 0.5, H * 0.5, px=130, sub="сюжет", rise=0),
                n.plate("«СЕМЬ МЕСЯЦЕВ ВЕЛИКОЙ ВОЙНЫ»", ks, W * 0.5, H * 0.40, px=56, sub="катрен IV.100 · по базе катренов"),
                text_card(["Sept mois grand' guerre, mort gent de malefice", "IV.100 · текст по базе катренов — скана этой центурии у нас нет"], C.clamp(ks * 1.5 - 0.5), W * 0.5, H * 0.66, w=1100, px=(44, 26)),
                n.metka("толкование", "IV.100 · пресса · 2026", C.seg(t, c_sem, c_sem + 0.5))]
        return lays_over(bg, lays)

    def norm(tt, d):
        base = n.map_base(n.FRA, "France", "fra")
        mp = C.kb(base, C.clamp(tt / max(d, 0.1)), 0.12, 0.38, 0.35)
        mp = k.light_sweep(mp, tt, W * 0.3, W * 0.4, C.clamp(tt / 1.2), dark=0.45)
        kr = C.seg(tt, 0.0, 0.5)
        kn = C.seg(t, c_norm, c_norm + 0.4)
        lays = [k.pulse(n.FRA, "Руан", t, kr), K.city_layer(["Руан", "Эврё"], kr, okno=n.FRA, px=32, side={"Руан": "r", "Эврё": "r"}, color=C.WHITE),
                n.plate("РУАН · ЭВРЁ", kr, W * 0.5, H * 0.14, px=72, sub="названы в строфе"),
                n.plate("НОРМАНДИЯ", kn, W * 0.5, H * 0.86, px=84, sub="Франция, не Восток"),
                n.metka("текст", "IV.100", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def sky(tt, d):
        mp = eur_map(n.EURA, "Ukraine", "eura_u", tt, d, zoom=0.08, cx=0.45, cy=0.5, sweep=(0.2, 0.5))
        ku = C.seg(t, c_ukr, c_ukr + 0.5)
        kp = C.seg(t, c_pob, c_pob + 0.5)
        lays = [k.country_layer(n.EURA, ["Ukraine"], ku, color=C.RED, fill_a=80, key="ukr_r"), k.country_layer(n.EURA, ["Russia"], ku, color=C.RED, fill_a=45, key="rus"),
                K.line_layer([(1.1, 49.4), (15.0, 50.5), (31.0, 49.0)], ku, okno=n.EURA, color=C.RED, width=6, dash=(24, 14)),
                n.plate("SKY HISTORY ПРИКЛАДЫВАЕТ", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.14, px=56, sub="строку — к войне России и Украины"),
                n.portret("trump", kp, t, cx=W * 0.14, cy=H * 0.56, h=380, ang=-2.0, rise=100),
                n.portret("putin", kp, t, cx=W * 0.86, cy=H * 0.56, h=380, ang=2.0, rise=100),
                n.plate("«ЖДУТ ЛИ ИХ КРУПНЫЕ ПОБЕДЫ?»", kp, W * 0.5, H * 0.86, px=48, sub="вопрос издания"),
                n.metka("толкование", "Sky HISTORY · 2026", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def og(tt, d):
        bg = wall_bg(tt, d)
        kn = C.seg(t, c_net, c_net + 0.4)
        k26 = C.seg(t, c_26, c_26 + 0.5)
        kp = C.seg(t, c_priv, c_priv + 0.4)
        import m as _m
        lays = [n.plate("ОГОВАРИВАЕТСЯ", C.seg(tt, 0.0, 0.4) * (1 - kn), W * 0.5, H * 0.5, px=96, sub="то же издание", rise=0)]
        lays += _m.big_date("ГОД", kn * (1 - k26), strike=C.clamp(kn * 1.5 - 0.3), sub="в строке нет", y=H * 0.5, px=180)
        lays += [n.plate("2026", k26 * (1 - C.seg(t, c_priv - 0.3, c_priv)), W * 0.5, H * 0.5, px=180, sub="к нему относят прогноз", rise=0),
                 n.slam("У ВОЙНЫ НЕТ КАЛЕНДАРЯ", kp, H * 0.5, 100, color=ORANGE),
                 n.metka("толкование", "Sky HISTORY · 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * kp), lays)

    fn, tt, d = shots(t, [(0.0, tret), (t_norm, norm), (t_sky, sky), (t_og, og)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_tr, 0.5), (c_sem, 0.4), (t_norm, 0.5), (c_norm, 0.3), (t_sky, 0.5), (c_ukr, 0.4), (c_pob, 0.4), (t_og, 0.5), (c_net, 0.4), (c_26, 0.3), (c_priv, 0.5)]), t, dur)


# ═════════════════════════ 57 · четвёртый: старше и темнее · 28.02.2022 Аргентина · первое лицо умрёт · двое кандидатов · строки нет · 22.03 украинский сайт · чужая версия с датой ═════════════════════════
@scene("57")
def s57(t, dur):
    c_ch = cue("57", "Четвёртый сюжет")
    c_tem = cue("57", "старше и темнее")
    c_date = cue("57", "Двадцать восьмое февраля")
    c_arg = cue("57", "Аргентинское издание")
    c_um = cue("57", "первое лицо внезапно умрёт")
    c_post = cue("57", "поставят другого")
    c_kand = cue("57", "Кандидатов двое")
    c_rf = cue("57", "президент России")
    c_ua = cue("57", "или президент Украины")
    c_net = cue("57", "Строки Нострадамуса в статье нет")
    c_nom = cue("57", "Номера катрена тоже")
    c_tri = cue("57", "Через три недели")
    c_ukr = cue("57", "украинский сайт")
    c_ne = cue("57", "открыть не смогли")
    c_chuz = cue("57", "как чужую версию")
    c_neb = cue("57", "Не больше")
    t_arg = c_date - 0.1
    t_um = c_um - 0.2
    t_net = c_net - 0.1
    t_ukr = c_tri - 0.1

    def chet(tt, d):
        bg = wall_bg(tt, d)
        kt = C.seg(t, c_tem, c_tem + 0.4)
        lays = [n.plate("ЧЕТВЁРТЫЙ", C.seg(t, c_ch, c_ch + 0.3) * (1 - kt), W * 0.5, H * 0.5, px=130, sub="сюжет", rise=0),
                n.slam("СТАРШЕ И ТЕМНЕЕ", kt, H * 0.5, 120, color=GREY_M),
                n.metka("слух", "2022", C.seg(t, c_tem, c_tem + 0.5))]
        return lays_over(n.shade(bg, 0.4 * kt), lays)

    def arg(tt, d):
        mp = eur_map(SAM, "Argentina", "sam", tt, d, zoom=0.08, cx=0.5, cy=0.65, sweep=(0.3, 0.6), dark=0.45)
        ka = C.seg(t, c_arg, c_arg + 0.5)
        lays = [k.country_layer(SAM, ["Argentina"], ka, color=C.RED, fill_a=60, key="arg"),
                k.pulse(SAM, "Сан-Хуан", t, ka), K.city_layer(["Сан-Хуан"], ka, okno=SAM, px=32, side={"Сан-Хуан": "r"}, color=C.WHITE),
                n.plate("28.02.2022", C.seg(tt, 0.0, 0.4), W * 0.11 if ka > 0 else W * 0.5, H * 0.30 if ka > 0 else H * 0.5, px=84 if ka > 0 else 130, sub="Аргентина", rise=0),
                text_card(["TIEMPO DE SAN JUAN", "аргентинское издание · 28.02.2022 · страница сегодня не открывается — только карточка с датой"], ka, W * 0.72, H * 0.46, w=900, rot=2.0),
                n.metka("слух", "Tiempo de San Juan · 28.02.2022", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_TSJ, k=ka), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    def umret(tt, d):
        bg = wall_bg(tt, d)
        ku = C.seg(t, c_um, c_um + 0.5)
        kp = C.seg(t, c_post, c_post + 0.5)
        kk = C.seg(t, c_kand, c_kand + 0.4)
        krf = C.seg(t, c_rf, c_rf + 0.4)
        kua = C.seg(t, c_ua, c_ua + 0.4)
        lays = [n.siluet_q(ku * (1 - kk), W * 0.38, H * 0.48, h=400, name="первое лицо", name_k=C.clamp(ku * 1.5 - 0.3)),
                n.siluet_q(kp * (1 - kk), W * 0.62, H * 0.48, h=400, name="другой", name_k=C.clamp(kp * 1.5 - 0.3)),
                n.plate("«ВНЕЗАПНО УМРЁТ»", ku * (1 - kk), W * 0.5, H * 0.14, px=64, sub="как пересказывает издание", color=C.RED),
                n.plate("КАНДИДАТОВ ДВОЕ", kk, W * 0.5, H * 0.14, px=64, sub="по той же статье"),
                n.siluet_q(krf, W * 0.34, H * 0.50, h=420, name="президент России", name_k=C.clamp(krf * 1.5 - 0.3)),
                n.siluet_q(kua, W * 0.66, H * 0.50, h=420, name="президент Украины", name_k=C.clamp(kua * 1.5 - 0.3)),
                n.metka("слух", "Tiempo de San Juan · 28.02.2022", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def net(tt, d):
        bg = wall_bg(tt, d)
        kn = C.seg(tt, 0.0, 0.4)
        km = C.seg(t, c_nom, c_nom + 0.4)
        lays = [n.plate("СТРОКИ НОСТРАДАМУСА — НЕТ", kn, W * 0.5, H * 0.40, px=64, sub="в статье", color=C.RED),
                n.plate("НОМЕРА КАТРЕНА — НЕТ", km, W * 0.5, H * 0.60, px=64, sub="тоже", color=C.RED),
                n.metka("слух", "Tiempo de San Juan · 28.02.2022", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def ukr(tt, d):
        mp = eur_map(K.UA, "Ukraine", "ua", tt, d, zoom=0.08, cx=0.5, cy=0.5, sweep=(0.3, 0.6))
        ku = C.seg(t, c_ukr, c_ukr + 0.5)
        kne = C.seg(t, c_ne, c_ne + 0.4)
        kch = C.seg(t, c_chuz, c_chuz + 0.4)
        knb = C.seg(t, c_neb, c_neb + 0.3)
        lays = [k.country_layer(K.UA, ["Ukraine"], ku, color=ORANGE, fill_a=50, key="ua_o"),
                n.plate("22.03.2022", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.14, px=84, sub="три недели спустя"),
                text_card(["gazeta.ua · заголовок", "та же версия · текст статьи открыть не смогли — только карточка с датой"], ku, W * 0.5, H * 0.46, w=1000, rot=-1.0),
                n.plate("ОТКРЫТЬ НЕ СМОГЛИ", kne * (1 - kch), W * 0.5, H * 0.86, px=64, sub="текст статьи"),
                n.plate("ЧУЖАЯ ВЕРСИЯ С ДАТОЙ", kch, W * 0.5, H * 0.86, px=64, sub="не больше" if knb > 0 else "так и приводим", color=GREY_M),
                n.metka("слух", "gazeta.ua · 22.03.2022", C.seg(tt, 0.2, 0.6)), n.karta_uslovna(1.0)]
        return lays_over(mp, lays)

    fn, tt, d = shots(t, [(0.0, chet), (t_arg, arg), (t_um, umret), (t_net, net), (t_ukr, ukr)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_ch, 0.5), (c_tem, 0.4), (t_arg, 0.5), (c_arg, 0.3), (t_um, 0.5), (c_post, 0.3), (c_kand, 0.4), (c_rf, 0.3), (c_ua, 0.3), (t_net, 0.5), (c_nom, 0.3), (t_ukr, 0.5), (c_ukr, 0.3), (c_ne, 0.3), (c_chuz, 0.4), (c_neb, 0.4)]), t, dur)


# ═════════════════════════ 58 · что общего? · имена в заголовках есть · в строках их нет ═════════════════════════
@scene("58")
def s58(t, dur):
    c_ob = cue("58", "Что общего")
    c_im = cue("58", "Имена Путина и Трампа")
    c_zag = cue("58", "есть в заголовках")
    c_str = cue("58", "В строках их нет")
    bg = wall_bg(t, dur, sway=200)
    ko = C.seg(t, c_ob, c_ob + 0.3) * (1 - C.seg(t, c_im - 0.4, c_im - 0.05))
    ki = C.seg(t, c_im, c_im + 0.6)
    kz = C.seg(t, c_zag, c_zag + 0.4)
    ks = C.seg(t, c_str, c_str + 0.5)
    lays = [n.slam("ЧТО ОБЩЕГО?", ko, H * 0.5, 140)]
    for i, nm in enumerate(PRESS4):
        kc = C.clamp(ki * 4 - i)
        if kc > 0:
            card = n._fit(n._shot(nm, 0.0), (300, 380))
            lays.append(V.card_layer(card, W * 0.19 + 0.0 * i, H * 0.24 + i * 160 - 60, scale=0.8, rot=(-2 if i % 2 else 2), a=C.clamp(kc * 2)))
    lays += [n.plate("ЗАГОЛОВКИ", kz, W * 0.19, H * 0.88, px=56, sub="Путин · Трамп — есть"),
             label("|", kz, H * 0.56, 300, C.GREY, x=W * 0.5, track=0.0),
             V.card_layer(n._fit(n._scan(n.P85).crop((40, 780, 1000, 1360)), (300, 380)), W * 0.81, H * 0.38 + (1 - C.out_cubic(ks)) * 60, scale=0.9, rot=-2.0, a=C.clamp(ks * 2)) if ks > 0 else None,
             V.card_layer(n._fit(n._scan(n.P15).crop((470, 950, 1970, 1800)), (300, 380)), W * 0.81, H * 0.62 + (1 - C.out_cubic(ks)) * 60, scale=0.9, rot=2.0, a=C.clamp(ks * 2)) if ks > 0 else None,
             n.plate("СТРОКИ", ks, W * 0.81, H * 0.88, px=56, sub="имён — нет", color=C.RED),
             n.metka("текст", "сканы 1557 и 1568", ks)]
    img = lays_over(bg, lays)
    return fin(hits(img, t, [(c_ob, 0.5), (c_im, 0.4), (c_zag, 0.3), (c_str, 0.5)]), t, dur, fo=0.4)


# ═════════════════════════ 59 · теперь те, кто говорит от имени Нострадамуса · экран с карточками роликов ═════════════════════════
@scene("59")
def s59(t, dur):
    c_te = cue("59", "Теперь те")
    bg = wall_bg(t, dur)
    kk = C.seg(t, 0.0, 0.6)
    cards = [["NOSTRADAMUS TV", "сентябрь 2026"], ["КРЕЙГ ГАМИЛЬТОН-ПАРКЕР", "канал о предсказаниях"], ["АТОС САЛОМЕ", "«живой Нострадамус»"]]
    lays = []
    for i, c in enumerate(cards):
        lays.append(text_card(c, C.clamp(kk * 3 - i), W * (0.22 + 0.28 * i), H * 0.44, w=480, px=(40, 24), rot=(-2 if i % 2 else 2)))
    lays += [n.slam("ОТ ИМЕНИ НОСТРАДАМУСА", C.seg(t, c_te + 0.2, c_te + 0.6), H * 0.80, 84),
             n.metka("слух", "видео и звук чужие — не показываем", C.seg(t, 0.2, 0.6))]
    img = lays_over(bg, lays)
    return fin(hits(img, t, [(0.0, 0.4), (c_te + 0.2, 0.4)]), t, dur, fo=0.3)


# ═════════════════════════ 60 · канал с его именем · заголовок обещает Путина · весь ролик о Ванге · два прогноза о Путине: потеряет власть / властелин мира · в одном видео ═════════════════════════
@scene("60")
def s60(t, dur):
    c_kan = cue("60", "Канал с его именем")
    c_zag = cue("60", "Заголовок обещает")
    c_pro = cue("60", "Мы прочли расшифровку")
    c_van = cue("60", "Весь ролик о Ванге")
    c_neup = cue("60", "Нострадамус в нём не упомянут")
    c_dva = cue("60", "прогнозов о Путине два")
    c_pot = cue("60", "Потеряет власть")
    c_vl = cue("60", "властелином мира")
    c_odn = cue("60", "В одном видео")
    t_van = c_van - 0.1
    t_dva = c_dva - 0.1

    def kanal(tt, d):
        bg = wall_bg(tt, d)
        kz = C.seg(t, c_zag, c_zag + 0.5)
        kp = C.seg(t, c_pro, c_pro + 0.4)
        lays = [text_card(["NOSTRADAMUS TV", "сентябрь 2026 · заголовок обещает Путина и Россию · видео и звук чужие — не показываем"], C.seg(tt, 0.0, 0.5), W * 0.5, H * 0.34, w=1000, rot=-1.0),
                n.portret("putin", kz, t, cx=W * 0.5, cy=H * 0.66, h=360, ang=0.0, rise=100),
                n.plate("ПРОЧЛИ РАСШИФРОВКУ ЦЕЛИКОМ", kp, W * 0.5, H * 0.88, px=56, sub="весь текст ролика"),
                n.metka("слух", "NOSTRADAMUS TV · сентябрь 2026", C.seg(tt, 0.2, 0.6))]
        return lays_over(bg, lays)

    def vanga(tt, d):
        bg = wall_bg(tt, d)
        kv = C.seg(tt, 0.0, 0.4)
        kn = C.seg(t, c_neup, c_neup + 0.4)
        import m as _m
        lays = [n.slam("ВЕСЬ РОЛИК — О ВАНГЕ", kv * (1 - kn), H * 0.46, 110, color=ORANGE)]
        lays += _m.big_date("НОСТРАДАМУС", kn, strike=C.clamp(kn * 1.5 - 0.3), sub="в ролике не упомянут", y=H * 0.5, px=150)
        lays += [n.metka("слух", "NOSTRADAMUS TV · сентябрь 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * kn), lays)

    def dva(tt, d):
        bg = wall_bg(tt, d)
        kd = C.seg(tt, 0.0, 0.4)
        kp = C.seg(t, c_pot, c_pot + 0.5)
        kv = C.seg(t, c_vl, c_vl + 0.5)
        ko = C.seg(t, c_odn, c_odn + 0.4)
        lays = [n.plate("ПРОГНОЗОВ О ПУТИНЕ — ДВА", kd * (1 - ko), W * 0.5, H * 0.14, px=56, sub="в одном ролике"),
                n.portret("putin", kd, t, cx=W * 0.5, cy=H * 0.50, h=400, ang=0.0, rise=100),
                n.plate("ПОТЕРЯЕТ ВЛАСТЬ", kp, W * 0.20, H * 0.50, px=56, sub="до начала 2027", color=C.RED),
                n.plate("ВЛАСТЕЛИН МИРА", kv, W * 0.80, H * 0.50, px=56, sub="и это тоже", color=ORANGE),
                n.slam("В ОДНОМ ВИДЕО", ko, H * 0.88, 100),
                n.metka("слух", "NOSTRADAMUS TV · сентябрь 2026", C.seg(tt, 0.1, 0.5))]
        return lays_over(n.shade(bg, 0.3 * ko), lays)

    fn, tt, d = shots(t, [(0.0, kanal), (t_van, vanga), (t_dva, dva)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_kan, 0.5), (c_zag, 0.3), (c_pro, 0.3), (t_van, 0.5), (c_neup, 0.4), (t_dva, 0.5), (c_pot, 0.4), (c_vl, 0.4), (c_odn, 0.5)]), t, dur)


# ═════════════════════════ 61 · Гамильтон-Паркер · Британия · листья Нади · 2027 — о короле Карле, не о Кремле · ролик не слушали ═════════════════════════
@scene("61")
def s61(t, dur):
    c_kr = cue("61", "Крейг Гамильтон-Паркер")
    c_list = cue("61", "по индийским листьям")
    c_27 = cue("61", "двадцать седьмой год у него")
    c_karl = cue("61", "о британском короле Карле")
    c_krem = cue("61", "чем о Кремле")
    c_ne = cue("61", "послушать не смогли")
    mp = eur_map(UK, "United Kingdom", "uk", t, dur, zoom=0.10, cx=0.42, cy=0.45, sweep=(0.2, 0.45))
    kk = C.seg(t, c_kr, c_kr + 0.5)
    kl = C.seg(t, c_list, c_list + 0.5)
    k27 = C.seg(t, c_27, c_27 + 0.4)
    kka = C.seg(t, c_karl, c_karl + 0.5)
    kkr = C.seg(t, c_krem, c_krem + 0.4)
    kne = C.seg(t, c_ne, c_ne + 0.4)
    lays = [k.country_layer(UK, ["United Kingdom"], kk, color=C.RED, fill_a=60, key="uk"),
            n.siluet_q(kk, W * 0.78, H * 0.46, h=420, name="К. Гамильтон-Паркер", name_k=C.clamp(kk * 1.5 - 0.3)),
            label("АВТОР КАНАЛА О ПРЕДСКАЗАНИЯХ", kk, H * 0.84, 32, C.WHITE, x=W * 0.78, track=0.5),
            n.plate("ЛИСТЬЯ НАДИ", kl, W * 0.26, H * 0.20, px=64, sub="индийская традиция · не Нострадамус"),
            n.plate("2027", k27 * (1 - kka), W * 0.26, H * 0.50, px=130, sub="у него"),
            n.plate("КОРОЛЬ КАРЛ", kka, W * 0.26, H * 0.46, px=72, sub="больше о нём", color=ORANGE),
            n.plate("КРЕМЛЬ", kkr, W * 0.26, H * 0.68, px=72, sub="меньше", color=GREY_M),
            n.plate("РОЛИК НЕ ПОСЛУШАЛИ", kne, W * 0.5, H * 0.90, px=48, sub="по пересказам · честно"),
            n.metka("толкование", "К. Гамильтон-Паркер · по пересказам", C.seg(t, c_kr, c_kr + 0.5)), n.karta_uslovna(1.0)]
    img = lays_over(mp, lays)
    return fin(hits(img, t, [(c_kr, 0.5), (c_list, 0.3), (c_27, 0.3), (c_karl, 0.4), (c_krem, 0.3), (c_ne, 0.3)]), t, dur)


# ═════════════════════════ 62 · Атос Саломе · Бразилия · «живой Нострадамус» · 2026: здоровье · 2027: шифры · это Саломе, не Нострадамус ═════════════════════════
@scene("62")
def s62(t, dur):
    c_br = cue("62", "Бразилец Атос Саломе")
    c_zh = cue("62", "живым Нострадамусом")
    c_26 = cue("62", "На двадцать шестой год")
    c_zd = cue("62", "кризисе здоровья")
    c_27 = cue("62", "На двадцать седьмой")
    c_shif = cue("62", "взломают мировые шифры")
    c_eto = cue("62", "Это Саломе")
    c_ne = cue("62", "Не Нострадамус")
    mp = eur_map(SAM, "Brazil", "sam_b", t, dur, zoom=0.08, cx=0.6, cy=0.4, sweep=(0.3, 0.6), dark=0.45)
    kb = C.seg(t, c_br, c_br + 0.5)
    kz = C.seg(t, c_zh, c_zh + 0.4)
    k26 = C.seg(t, c_26, c_26 + 0.4)
    kzd = C.seg(t, c_zd, c_zd + 0.4)
    k27 = C.seg(t, c_27, c_27 + 0.4)
    ksh = C.seg(t, c_shif, c_shif + 0.4)
    ke = C.seg(t, c_eto, c_eto + 0.4)
    kn = C.seg(t, c_ne, c_ne + 0.4)
    lays = [k.country_layer(SAM, ["Brazil"], kb, color=C.RED, fill_a=60, key="bra"),
            n.country_label("Бразилия", kb, *SAM.xy(-52.0, -10.0), px=36),
            n.siluet_q(kb, W * 0.78, H * 0.46, h=420, name="Атос Саломе", name_k=C.clamp(kb * 1.5 - 0.3)),
            n.plate("«ЖИВОЙ НОСТРАДАМУС»", kz, W * 0.78, H * 0.84, px=48, sub="так зовёт его пресса"),
            n.plate("2026", k26, W * 0.22, H * 0.34, px=84, sub="кризис здоровья президента России" if kzd > 0 else "прогноз"),
            n.plate("2027", k27, W * 0.22, H * 0.62, px=84, sub="день, когда взломают мировые шифры" if ksh > 0 else "прогноз"),
            n.slam("ЭТО САЛОМЕ", ke * (1 - C.seg(t, c_ne - 0.3, c_ne)), H * 0.14, 96, color=ORANGE, x=W * 0.42),
            n.slam("НЕ НОСТРАДАМУС", kn, H * 0.14, 96, color=C.RED, x=W * 0.42),
            n.metka("слух", "А. Саломе · в пересказе прессы · 2026", C.seg(t, c_br, c_br + 0.5)), n.karta_uslovna(1.0)]
    img = lays_over(mp, lays)
    return fin(hits(img, t, [(c_br, 0.5), (c_zh, 0.3), (c_26, 0.3), (c_27, 0.3), (c_eto, 0.4), (c_ne, 0.5)]), t, dur)


# ═════════════════════════ 63 · те, кто не верит никому · Daily Galaxy 12.2024 · ни Путина, ни Украины · поиск «Putin» по сканам — 0 · имена приложены задним числом ═════════════════════════
@scene("63")
def s63(t, dur):
    c_est = cue("63", "Есть и те")
    c_dg = cue("63", "Дейли Гэлакси")
    c_ni = cue("63", "ни один катрен")
    c_ukr = cue("63", "ни Украину")
    c_zad = cue("63", "приложены задним числом")
    t_dg = c_dg - 0.3
    t_poisk = c_ni - 0.1

    def skep(tt, d):
        bg = wall_bg(tt, d)
        return lays_over(bg, [n.slam("НЕ ВЕРЯТ НИКОМУ", C.seg(tt, 0.0, 0.4), H * 0.5, 120, color=GREY_M),
                              n.metka("толкование", "скептики", C.seg(tt, 0.2, 0.6))])

    def dg(tt, d):
        fc = k.shot_img("shot_dailygalaxy-12-2024-wayback.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "Daily Galaxy", "декабрь 2024", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        lays = [n.plate("ДЕКАБРЬ 2024", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=72, sub="американское издание"),
                n.metka("толкование", "Daily Galaxy · 12.2024 · скептики", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_DG, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def poisk(tt, d):
        vw = n.view_at(tt, [(0, "both")])
        img = n.scan_panel(n.P85, vw, tt, d, [], title=T85, sub=S85 + " · поиск", fly=(14.0, 2.9, 6.0, 2.6), k_in=C.seg(tt, 0.0, 0.4))
        img = n.shade(img, 0.55)
        kt = C.seg(tt, 0.2, 1.2)
        kf = C.seg(t, c_ukr, c_ukr + 0.4)
        kz = C.seg(t, c_zad, c_zad + 0.4)
        lays = [k.search_field("PUTIN · UKRAINE", kt, t, y=H * 0.36, w=1200, px=64),
                k.found(0, kf, y=H * 0.56, color=C.RED, px=200),
                n.slam("ИМЕНА ПРИЛОЖЕНЫ ЗАДНИМ ЧИСЛОМ", kz, H * 0.80, 64, color=ORANGE),
                n.metka("толкование", "Daily Galaxy · 12.2024", C.seg(tt, 0.1, 0.5)), C.caption(*CAP85, k=1.0)]
        return lays_over(img, lays)

    fn, tt, d = shots(t, [(0.0, skep), (t_dg, dg), (t_poisk, poisk)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_est, 0.4), (t_dg, 0.5), (t_poisk, 0.5), (c_ukr, 0.5), (c_zad, 0.4)]), t, dur)


# ═════════════════════════ 64 · Рамблер · русская история в катренах · Грозный · Годунов · Пётр · Сталин · золотой век с 2014 ═════════════════════════
@scene("64")
def s64(t, dur):
    c_esh = cue("64", "И ещё одна публикация")
    c_fev = cue("64", "Февраль две тысячи двадцатого")
    c_ram = cue("64", "Рамблер")
    c_kom = cue("64", "Комментаторы давно нашли")
    c_gr = cue("64", "Ивана Грозного")
    c_god = cue("64", "Бориса Годунова")
    c_pet = cue("64", "Петра Первого")
    c_st = cue("64", "Сталина")
    c_zol = cue("64", "А золотой век России")
    c_14 = cue("64", "в две тысячи четырнадцатом")
    t_ram = c_ram - 0.1
    t_lenta = c_gr - 0.3
    t_zol = c_zol - 0.1

    def intro(tt, d):
        bg = wall_bg(tt, d)
        return lays_over(bg, [n.plate("ЕЩЁ ОДНА ПУБЛИКАЦИЯ", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.5, px=84, sub="Рамблер · дата в источнике — 18.07.2021", rise=0),
                              n.metka("толкование", "Рамблер · 2021", C.seg(tt, 0.2, 0.6))])

    def ram(tt, d):
        fc = k.shot_img("shot_rambler-4figury-18-07-2021.jpg", top=0)
        img = k.panel_scene(fc, tt, d, "weekend.rambler.ru", "18 июля 2021", fly=(-24.0, 3.3, -9.0, 2.7), k_in=C.seg(tt, 0.0, 0.4))
        kk = C.seg(t, c_kom, c_kom + 0.4)
        lays = [n.plate("РАМБЛЕР", C.seg(tt, 0.1, 0.5), W * 0.11, H * 0.30, px=84, sub="публикация"),
                n.plate("РУССКАЯ ИСТОРИЯ В КАТРЕНАХ", kk, W * 0.5, H * 0.14, px=52, sub="нашли комментаторы"),
                n.metka("толкование", "Рамблер · 18.07.2021", C.seg(tt, 0.2, 0.6)), C.caption(*CAP_RAM, k=C.seg(tt, 0.3, 0.8))]
        return lays_over(img, lays)

    def lenta(tt, d):
        bg = wall_bg(tt, d)
        lays = []
        for i, (who, c) in enumerate([("grozny", c_gr), ("godunov", c_god), ("petr1", c_pet), ("stalin", c_st)]):
            kk = C.seg(t, c, c + 0.5)
            lays.append(n.portret(who, kk, t, cx=W * (0.17 + 0.22 * i), cy=H * 0.50, h=460, ang=(-2.0 if i % 2 else 2.0), rise=120))
        lays += [n.plate("В КАТРЕНАХ — ПО ИХ СЧЁТУ", C.seg(tt, 0.0, 0.4), W * 0.5, H * 0.90, px=48, sub="четыре фигуры русской истории"),
                 n.metka("толкование", "Рамблер · 2021", C.seg(tt, 0.1, 0.5))]
        return lays_over(bg, lays)

    def zol(tt, d):
        mp = eur_map(n.EURA, "Russia", "eura", tt, d, zoom=0.08, cx=0.6, cy=0.4, sweep=(0.3, 0.65))
        kz = C.seg(tt, 0.0, 0.5)
        k14 = C.seg(t, c_14, c_14 + 0.5)
        lays = [k.country_layer(n.EURA, ["Russia"], kz, color=ORANGE, fill_a=70, key="rus_o"),
                n.slam("ЗОЛОТОЙ ВЕК РОССИИ", kz * (1 - C.seg(t, c_14 - 0.3, c_14)), H * 0.5, 110, color=ORANGE),
                n.plate("С 2014 ГОДА", k14, W * 0.5, H * 0.5, px=110, sub="по их счёту", color=ORANGE, rise=0),
                n.metka("толкование", "Рамблер · 2021", C.seg(tt, 0.1, 0.5)), n.karta_uslovna(1.0)]
        return lays_over(n.shade(mp, 0.3), lays)

    fn, tt, d = shots(t, [(0.0, intro), (t_ram, ram), (t_lenta, lenta), (t_zol, zol)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_esh, 0.4), (t_ram, 0.5), (c_kom, 0.3), (t_lenta, 0.5), (c_gr, 0.3), (c_god, 0.3), (c_pet, 0.3), (c_st, 0.4), (t_zol, 0.5), (c_14, 0.5)]), t, dur)


# ═════════════════════════ 65 · скептики и верующие сходятся · строки не меняются пятый век · меняются имена — карусель табличек ═════════════════════════
@scene("65")
def s65(t, dur):
    c_sh = cue("65", "сходятся в одном")
    c_str = cue("65", "Строки не меняются")
    c_im = cue("65", "Меняются имена")
    vw = n.view_at(t, [(0, "v26_3")])
    img = n.scan_panel(n.P85, vw, t, dur, [("v26_3a", C.seg(t, c_str, c_str + 0.5))], title=T85, sub=S85 + " · пятый век", fly=(10.0, 2.7, -10.0, 2.6), k_in=C.seg(t, 0.0, 0.4))
    ks = C.seg(t, c_sh, c_sh + 0.4)
    kst = C.seg(t, c_str, c_str + 0.4)
    ki = C.seg(t, c_im, c_im + 0.8)
    img = n.shade(img, max(0.5 * ks * (1 - kst), 0.3 * ki))
    names = ["ПУТИН", "ТРАМП", "МАКРОН", "МИТТЕРАН", "ЕЛЬЦИН", "ГРОЗНЫЙ", "СТАЛИН", "ЗЕЛЕНСКИЙ"]
    lays = [n.slam("СХОДЯТСЯ В ОДНОМ", ks * (1 - kst), H * 0.5, 110),
            n.plate("СТРОКИ НЕ МЕНЯЮТСЯ", kst * (1 - ki), W * 0.5, H * 0.14, px=64, sub="пятый век")]
    if ki > 0:
        for i, nm in enumerate(names):
            ang = t * 0.9 + i * 2 * math.pi / len(names)
            x = W * 0.5 + W * 0.36 * math.cos(ang)
            y = H * 0.52 + H * 0.26 * math.sin(ang)
            depth = 0.5 + 0.5 * math.sin(ang)
            lays.append(n.plate(nm, ki, x, y, px=int(36 + 30 * depth), sub=None, color=C.WHITE if depth > 0.5 else C.GREY_L))
        lays.append(n.plate("МЕНЯЮТСЯ ИМЕНА", ki, W * 0.5, H * 0.90, px=64, sub="которые в них вписывают", color=ORANGE))
    lays += [n.metka("текст", "издание 1557 · стр. 85", C.seg(t, c_str, c_str + 0.5)), C.caption(*CAP85, k=1.0)]
    img = lays_over(img, lays)
    return fin(hits(img, t, [(c_sh, 0.5), (c_str, 0.5), (c_im, 0.5)]), t, dur, fo=0.4)


# ═══════════════════════════════════════════ ОТРЕЗОК 8 · сцены 66–72 · эпизод 10 «Три карты» · финал (07.12) ═══════════════════════════════════════════
TITRY_N = [
    "ИСТОЧНИКИ",
    "",
    "Сканы изданий «Les Prophéties»: Альби 1555 · Утрехт 1557 · Лион (Rigaud) 1568 · Амстердам 1668",
    "— общественное достояние",
    "А. Ле Пеллетье, «Les Oracles de Michel de Nostredame», Париж, 1867 — fr.wikisource.org",
    "Перевод катренов и письма Генриху II — наш, дословный; база катренов — для IV.100",
    "Толкования и публикации: astrologie-mondiale.com (Л. Шольверон, 4.08.2026) · Sky HISTORY / history.co.uk (11.10.2026)",
    "блог Michel-Henri (20.06.2022, 14.07.2022) · Politonline.ru (22.12.2016) · news.ru (12.02.2026) · aif.ru (19.02.2026)",
    "Mail.ru (6.08.2026) · АБН24 (24.10.2026) · The Irish Times (5.01.2026) · IBTimes (2026) · bloknot.ru (9.12.2025)",
    "Tiempo de San Juan (28.02.2022) · gazeta.ua (22.03.2022) · Daily Galaxy (12.2024) · weekend.rambler.ru (18.07.2021)",
    "«Эра России» № 63 (2001) · Suomi24 (1.03.2014) · fakty.com.ua (24.02.2017) · The Moscow Times (1999)",
    "Manuscrits Interdits · Nostradamus TV · The Spectator (1981)",
    "М. Ридинг, «Nostradamus: The Complete Prophecies for the Future» (2009) — обложка, OpenLibrary",
    "Минфин России, «Бюджет для граждан 2027–2029» · Банк России, Основные направления ДКП на 2027 год",
    "Портреты: Нострадамус (гравюра 1666; портрет работы Сезара де Нотрдам) · Генрих II (мастерская Клуэ) — общественное достояние",
    "В. Путин — kremlin.ru, CC BY 4.0 · Д. Трамп — Белый дом · Б. Ельцин — Викисклад",
    "Э. Макрон — Rémi Jouan, CC BY 4.0 · Ф. Миттеран — Comet Photo AG, CC BY-SA 4.0",
    "Иван Грозный — В. Васнецов, 1897, репродукция Gzen92, CC BY-SA 4.0 · Борис Годунов — Викисклад, CC BY-SA 4.0",
    "Пётр I — Рейксмузеум · И. Сталин — общественное достояние",
    "Картины и гравюры XVI века: Тициан · Бургкмайр · Вазари · Страданус · Тортoрель и Перрисен · Ортелий · Меркатор · Ян Петерс",
    "— общественное достояние, Викисклад",
    "Хроника: присяга 7 мая 2000 — kremlin.ru, CC BY 4.0",
    "Карты: Natural Earth · карты условны",
    "",
    "Все снимки страниц — для цитирования источника.",
    "Метки В ТЕКСТЕ · ТОЛКОВАНИЕ · СЛУХ · КОНТЕКСТ — наши.",
]


def doska(tt, t, title, rows, cards, k_title, sil=None):
    """карта-доска: стена, слева две карточки-крупы сканов, справа строки ТЕКСТ / ТОЛКОВАНИЯ / СЛУХ / НАБЛЮДАТЬ по репликам"""
    bg = wall_bg(tt, 20.0, sway=150)
    ypx = 110 if len(title) <= 8 else 60
    yl = n.yarlyk(title, k_title, W * 0.24, H * 0.16, px=ypx) if k_title > 0 else []
    lays = list(yl)
    for i, (name, box, rot) in enumerate(cards):
        kc = C.clamp(k_title * 2 - i * 0.5)
        if kc > 0:
            card = n._fit(n._scan(name).crop(box), (300, 380))
            lays.append(V.card_layer(card, W * (0.14 + 0.18 * i), H * 0.52 + (1 - C.out_cubic(kc)) * 60, scale=0.9, rot=rot, a=C.clamp(kc * 2), shadow=True))
    y = H * 0.26
    for kind, text, kk in rows:
        if kk <= 0:
            y += 108
            continue
        nm, col = n.METKA[kind] if kind in n.METKA else (kind, C.WHITE)
        lays += [label(nm, kk, y, 26, col, x=W * 0.47, anchor="ls", track=0.4),
                 label(text, kk, y + 50, 40, C.WHITE, x=W * 0.47, anchor="ls", track=0.1),
                 red_line(C.clamp(kk * 1.5 - 0.5), W * 0.47, W * 0.47 + 160, y + 66, 2, a=140)]
        y += 108
    if sil:
        lays.append(sil)
    return lays_over(bg, lays)


# ═════════════════════════ 66 · соберём три карты · стена карточек из начала · ярлыки выезжают ═════════════════════════
@scene("66")
def s66(t, dur):
    c_sob = cue("66", "Соберём три карты")
    wall = C.kb(k.wall(5), t / max(dur, 0.1), 0.06, 0.5, 0.45)
    wall = fx.lampa(wall, W * 0.5, -200, r=1500, dark=0.35, cone=0.7)
    ks = {i: 1.0 for i in range(1, 8)}
    img = C.over(wall, n.wall_layer(ks, t)).convert("RGB")
    kk = C.seg(t, 0.1, 0.8)
    img = n.shade(img, 0.4 * kk)
    lays = n.yarlyk("ВЛАСТЬ", C.clamp(kk * 3), W * 0.22, H * 0.56) + n.yarlyk("ВОЙНА", C.clamp(kk * 3 - 1), W * 0.50, H * 0.56) + n.yarlyk("ДЕНЬГИ", C.clamp(kk * 3 - 2), W * 0.78, H * 0.56)
    lays.append(n.plate("ТРИ КАРТЫ", C.seg(t, c_sob, c_sob + 0.4), W * 0.5, H * 0.14, px=84, sub="соберём"))
    return fin(hits(lays_over(img, lays), t, [(0.0, 0.4), (0.27, 0.3), (0.53, 0.3)]), t, dur, fo=0.3)


# ═════════════════════════ 67 · карта первая: ВЛАСТЬ · текст · толкования · слух · наблюдать: календарь ═════════════════════════
@scene("67")
def s67(t, dur):
    c_k = cue("67", "Карта первая")
    c_vl = cue("67", "Власть")
    c_tx = cue("67", "В тексте")
    c_bez = cue("67", "Без страны и без года")
    c_tolk = cue("67", "Толкования")
    c_sh = cue("67", "Шольверон допускает")
    c_mh = cue("67", "Мишель-Анри вписывает")
    c_pop = cue("67", "Попов и Росс")
    c_sl = cue("67", "Слух")
    c_nab = cue("67", "Что можно наблюдать")
    c_kal = cue("67", "Календарь")
    c_nev = cue("67", "не выборный")
    rows = [("текст", "«сменят правителя» · без страны и без года" if C.seg(t, c_bez, c_bez + 0.3) > 0 else "«сменят правителя»", C.seg(t, c_tx, c_tx + 0.4)),
            ("толкование", "Шольверон: победа России Путина", C.seg(t, c_sh, c_sh + 0.4)),
            ("толкование", "Мишель-Анри: Путин и преемник", C.seg(t, c_mh, c_mh + 0.4)),
            ("толкование", "Попов, Росс: Путин — «король ужаса»", C.seg(t, c_pop, c_pop + 0.4)),
            ("слух", "смена власти до начала 2027", C.seg(t, c_sl, c_sl + 0.4)),
            ("контекст", "НАБЛЮДАТЬ: календарь — 2027 не выборный" if C.seg(t, c_nev, c_nev + 0.3) > 0 else "НАБЛЮДАТЬ: календарь", C.seg(t, c_kal, c_kal + 0.4))]
    sil = n.portret("putin", C.seg(t, c_sh, c_sh + 0.5), t, cx=W * 0.90, cy=H * 0.60, h=220, ang=2.0, rise=60)
    img = doska(t, t, "ВЛАСТЬ", rows, [(n.P85, (40, 780, 1000, 1360), -3.0), (n.P29, (560, 2560, 2080, 3300), 2.0)], C.seg(t, c_vl, c_vl + 0.5), sil=sil)
    kn = C.seg(t, c_nab, c_nab + 0.3) * (1 - C.seg(t, c_kal - 0.4, c_kal - 0.05))
    img = lays_over(n.shade(img, 0.3 * kn), [n.slam("ЧТО НАБЛЮДАТЬ?", kn, H * 0.90, 84, color=GREY_M, x=W * 0.24),
                                              n.plate("КАРТА ПЕРВАЯ", C.seg(t, c_k, c_k + 0.3) * (1 - C.seg(t, c_vl, c_vl + 0.3)), W * 0.5, H * 0.5, px=96, sub="из трёх", rise=0)])
    return fin(hits(img, t, [(c_k, 0.4), (c_vl, 0.5), (c_tx, 0.3), (c_tolk, 0.3), (c_sh, 0.3), (c_mh, 0.3), (c_pop, 0.3), (c_sl, 0.4), (c_nab, 0.4), (c_kal, 0.3), (c_nev, 0.4)]), t, dur)


# ═════════════════════════ 68 · карта вторая: ВОЙНА И ЧЁРНОЕ МОРЕ · текст · толкования · наблюдать: Иран, Трабзон, переговоры ═════════════════════════
@scene("68")
def s68(t, dur):
    c_k = cue("68", "Карта вторая")
    c_v = cue("68", "Война и Чёрное море")
    c_tx = cue("68", "В тексте")
    c_27 = cue("68", "двадцать семь лет войны")
    c_tolk = cue("68", "Толкования")
    c_front = cue("68", "новый фронт")
    c_kon = cue("68", "Конец большой войны")
    c_hog = cue("68", "Эскалация с НАТО")
    c_nab = cue("68", "Что наблюдать")
    c_iran = cue("68", "Иран")
    c_trab = cue("68", "Трабзон")
    c_per = cue("68", "И чем закончатся переговоры")
    c_roy = cue("68", "роем пчёл")
    rows = [("текст", "Персия · Трапезунд · огонь и оружие" + (" · 27 лет войны" if C.seg(t, c_27, c_27 + 0.3) > 0 else ""), C.seg(t, c_tx, c_tx + 0.4)),
            ("толкование", "новый фронт у турецкого берега", C.seg(t, c_front, c_front + 0.4)),
            ("толкование", "конец большой войны в 2027", C.seg(t, c_kon, c_kon + 0.4)),
            ("толкование", "Хог: эскалация с НАТО", C.seg(t, c_hog, c_hog + 0.4)),
            ("контекст", "НАБЛЮДАТЬ: Иран" + (" · Трабзон" if C.seg(t, c_trab, c_trab + 0.2) > 0 else ""), C.seg(t, c_iran, c_iran + 0.4)),
            ("слух", "переговоры — «рой пчёл» в газетах", C.seg(t, c_per, c_per + 0.4))]
    mpk = C.seg(t, c_v, c_v + 0.6)
    sil = None
    if mpk > 0:
        base = n.map_base(n.BSEA, "Turkey", "bsea_card", light=2.3)
        mp = C.over(base, k.pulse(n.BSEA, "Трабзон", t, 1.0), K.city_layer(["Трабзон"], 1.0, okno=n.BSEA, px=30, color=C.RED)).convert("RGB")
        x, y = n.BSEA.xy(*K.CITIES["Трабзон"])
        card = n._fit(mp.crop((int(x - 420), int(y - 300), int(x + 420), int(y + 500))), (300, 380))
        sil = V.card_layer(card, W * 0.90, H * 0.80 + (1 - C.out_cubic(mpk)) * 60, scale=0.8, rot=2.0, a=C.clamp(mpk * 2), shadow=True)
    img = doska(t, t, "ВОЙНА И ЧЁРНОЕ МОРЕ", rows, [(n.P85, (40, 1060, 1000, 1360), -3.0), (n.P15, (470, 950, 1970, 1800), 2.0)], C.seg(t, c_v, c_v + 0.5), sil=sil)
    kn = C.seg(t, c_nab, c_nab + 0.3) * (1 - C.seg(t, c_iran - 0.4, c_iran - 0.05))
    img = lays_over(n.shade(img, 0.3 * kn), [n.slam("ЧТО НАБЛЮДАТЬ?", kn, H * 0.90, 84, color=GREY_M, x=W * 0.24),
                                              n.plate("КАРТА ВТОРАЯ", C.seg(t, c_k, c_k + 0.3) * (1 - C.seg(t, c_v, c_v + 0.3)), W * 0.5, H * 0.5, px=96, sub="из трёх", rise=0)])
    return fin(hits(img, t, [(c_k, 0.4), (c_v, 0.5), (c_tx, 0.3), (c_27, 0.3), (c_front, 0.3), (c_kon, 0.3), (c_hog, 0.3), (c_nab, 0.4), (c_iran, 0.3), (c_trab, 0.3), (c_per, 0.3), (c_roy, 0.4)]), t, dur)


# ═════════════════════════ 69 · карта третья: ДЕНЬГИ И РОЛЬ РОССИИ · текст · толкования · слух · наблюдать: золото, долги, стол ═════════════════════════
@scene("69")
def s69(t, dur):
    c_k = cue("69", "Карта третья")
    c_d = cue("69", "Деньги и роль России")
    c_tx = cue("69", "В тексте")
    c_tolk = cue("69", "Толкования")
    c_dolg = cue("69", "долговой кризис")
    c_ob = cue("69", "Обвал доллара")
    c_arh = cue("69", "Россия как архитектор")
    c_sl = cue("69", "Слух")
    c_nab = cue("69", "Что наблюдать")
    c_zol = cue("69", "Цену золота")
    c_dl = cue("69", "Долги")
    c_stol = cue("69", "И кто сядет за стол")
    rows = [("текст", "раздутое золото · роза посреди мира", C.seg(t, c_tx, c_tx + 0.4)),
            ("толкование", "долговой кризис", C.seg(t, c_dolg, c_dolg + 0.4)),
            ("толкование", "обвал доллара", C.seg(t, c_ob, c_ob + 0.4)),
            ("толкование", "Россия — архитектор нового порядка", C.seg(t, c_arh, c_arh + 0.4)),
            ("слух", "золотой век по расчёту нейросети", C.seg(t, c_sl, c_sl + 0.4)),
            ("контекст", "НАБЛЮДАТЬ: цену золота" + (" · долги" if C.seg(t, c_dl, c_dl + 0.2) > 0 else "") + (" · кто сядет за стол" if C.seg(t, c_stol, c_stol + 0.2) > 0 else ""), C.seg(t, c_zol, c_zol + 0.4))]
    sil = roza_layer(C.seg(t, c_d, c_d + 0.6), t, cx=W * 0.90, cy=H * 0.80, r=110)
    img = doska(t, t, "ДЕНЬГИ И РОЛЬ РОССИИ", rows, [(n.P13, (480, 500, 1980, 1350), -3.0), (n.P96, (90, 1300, 1090, 1860), 2.0)], C.seg(t, c_d, c_d + 0.5), sil=sil)
    kn = C.seg(t, c_nab, c_nab + 0.3) * (1 - C.seg(t, c_zol - 0.4, c_zol - 0.05))
    img = lays_over(n.shade(img, 0.3 * kn), [n.slam("ЧТО НАБЛЮДАТЬ?", kn, H * 0.90, 84, color=GREY_M, x=W * 0.24),
                                              n.plate("КАРТА ТРЕТЬЯ", C.seg(t, c_k, c_k + 0.3) * (1 - C.seg(t, c_d, c_d + 0.3)), W * 0.5, H * 0.5, px=96, sub="из трёх", rise=0)])
    return fin(hits(img, t, [(c_k, 0.4), (c_d, 0.5), (c_tx, 0.3), (c_dolg, 0.3), (c_ob, 0.3), (c_arh, 0.3), (c_sl, 0.4), (c_nab, 0.4), (c_zol, 0.3), (c_dl, 0.3), (c_stol, 0.4)]), t, dur)


# ═════════════════════════ 70 · ни одна не доказана · три карты рядом · проверит только сам 2027 ═════════════════════════
@scene("70")
def s70(t, dur):
    c_ni = cue("70", "Ни одна из этих версий")
    c_pr = cue("70", "Проверить их может")
    c_27 = cue("70", "сам двадцать седьмой год")
    bg = wall_bg(t, dur, sway=300)
    kk = C.seg(t, 0.0, 0.6)
    kn = C.seg(t, c_ni + 0.3, c_ni + 0.7)
    k27 = C.seg(t, c_27, c_27 + 0.6)
    lays = []
    for i, (title, nm, box) in enumerate([("ВЛАСТЬ", n.P85, (40, 780, 1000, 1360)), ("ВОЙНА", n.P15, (470, 950, 1970, 1800)), ("ДЕНЬГИ", n.P13, (480, 500, 1980, 1350))]):
        kc = C.clamp(kk * 3 - i)
        if kc > 0:
            card = n._fit(n._scan(nm).crop(box), (300, 380))
            ang = t * 0.5 + i * 2.094
            lays.append(V.card_layer(card, W * (0.25 + 0.25 * i), H * 0.46 + 12 * math.sin(ang), scale=0.9 - 0.3 * k27, rot=(-3 + 3 * i) + 2 * math.sin(t + i), a=C.clamp(kc * 2) * (1 - 0.5 * k27), shadow=True))
            lays += n.yarlyk(title, kc * (1 - k27), W * (0.25 + 0.25 * i), H * 0.80, px=56)
    lays += [n.plate("НЕ ДОКАЗАНА", kn * (1 - k27), W * 0.5, H * 0.14, px=84, sub="ни одна из версий", color=C.RED),
             n.metka("толкование", "три карты · три метки", C.seg(t, 0.2, 0.6) * (1 - k27))]
    img = lays_over(n.shade(bg, 0.4 * k27), lays)
    if k27 > 0:
        img = lays_over(img, [V.cifry(k27, t, px=380, text="2027"), label("ПРОВЕРИТ ТОЛЬКО ОН САМ", C.clamp(k27 * 1.5 - 0.5), H * 0.80, 40, C.GREY_L, track=0.6)])
    return fin(hits(img, t, [(0.0, 0.4), (0.2, 0.3), (0.4, 0.3), (c_ni + 0.3, 0.4), (c_27, 0.6)]), t, dur)


# ═════════════════════════ 71 · под кляксой на стр. 85 · буквы, которых никто не видел · реприза начала · место для ещё одного имени ═════════════════════════
@scene("71")
def s71(t, dur):
    c_pod = cue("71", "А под кляксой")
    c_buk = cue("71", "так и остались буквы")
    c_nik = cue("71", "которых никто не видел")
    c_mb = cue("71", "Может быть, поэтому")
    c_mes = cue("71", "В ней всегда найдётся место")
    c_im = cue("71", "для ещё одного имени")
    vw = n.view_at(t, [(0, "both"), (c_pod, "v26_3"), (c_buk - 0.2, "blot")])
    img = n.scan_panel(n.P85, vw, t, dur, [("v26_3a", C.seg(t, c_pod, c_pod + 0.4) * (1 - C.seg(t, c_buk, c_buk + 0.3)))], pulse=("blot", C.seg(t, c_buk, c_buk + 0.5)),
                       title=T85, sub=S85 + " · реприза", fly=(26.0, 3.6, 2.0, 2.56), k_in=C.seg(t, 0.0, 0.45))
    kn = C.seg(t, c_nik, c_nik + 0.4)
    km = C.seg(t, c_mb, c_mb + 0.5)
    kmes = C.seg(t, c_mes, c_mes + 0.4)
    ki = C.seg(t, c_im, c_im + 0.5)
    img = n.shade(img, max(0.45 * kn, 0.5 * ki))
    lays = [n.plate("СТР. 85", C.seg(t, c_pod, c_pod + 0.4), W * 0.11, H * 0.30, px=84, sub="под кляксой"),
            n.slam("БУКВЫ, КОТОРЫХ НИКТО НЕ ВИДЕЛ", kn * (1 - C.seg(t, c_mb - 0.3, c_mb)), H * 0.86, 72),
            n.portret("nostr1666", km, t, cx=W * 0.86, cy=H * 0.52, h=460, ang=2.0, rise=120),
            label("ЧИТАЮТ ДО СИХ ПОР", km, H * 0.86, 40, C.WHITE, x=W * 0.86, track=0.5),
            n.plate("МЕСТО ДЛЯ ЕЩЁ ОДНОГО ИМЕНИ", kmes, W * 0.5, H * 0.14, px=56, sub="в ней всегда найдётся"),
            n.siluet_q(ki, W * 0.5, H * 0.52, h=380, name="…", name_k=ki),
            n.metka("текст", "издание 1557 · стр. 85", C.seg(t, c_pod, c_pod + 0.5)), C.caption(*CAP85, k=C.seg(t, 0.3, 0.8))]
    img = lays_over(img, lays)
    return fin(hits(img, t, [(c_pod, 0.4), (c_buk, 0.5), (c_nik, 0.3), (c_mb, 0.4), (c_mes, 0.3), (c_im, 0.5)]), t, dur)


# ═════════════════════════ 72 · напишите слово: власть · война · деньги · я посчитаю · титры источников ═════════════════════════
@scene("72")
def s72(t, dur):
    c_nap = cue("72", "Напишите в комментариях")
    c_vl = cue("72", "власть")
    c_vo = cue("72", "война")
    c_de = cue("72", "или деньги")
    c_kak = cue("72", "Какая карта")
    c_pos = cue("72", "Я посчитаю")
    wall = C.kb(k.wall(5), t / max(dur, 0.1), 0.05, 0.5, 0.45)
    wall = fx.lampa(wall, W * 0.5 + 300 * math.sin(t * 0.7), -200, r=1500, dark=0.35, cone=0.7)
    img = C.over(wall, n.wall_layer({i: 1.0 for i in range(1, 8)}, t, a=0.6)).convert("RGB")
    kt = C.seg(t, c_pos + 0.8, c_pos + 1.3)
    img = n.shade(img, max(0.45, 0.8 * kt))
    lays = [n.plate("НАПИШИТЕ ОДНО СЛОВО", C.seg(t, c_nap, c_nap + 0.4) * (1 - kt), W * 0.5, H * 0.14, px=64, sub="в комментариях")]
    lays += n.yarlyk("ВЛАСТЬ", C.seg(t, c_vl, c_vl + 0.35) * (1 - kt), W * 0.22, H * 0.52)
    lays += n.yarlyk("ВОЙНА", C.seg(t, c_vo, c_vo + 0.35) * (1 - kt), W * 0.50, H * 0.52)
    lays += n.yarlyk("ДЕНЬГИ", C.seg(t, c_de, c_de + 0.35) * (1 - kt), W * 0.78, H * 0.52)
    lays += [label("КАКАЯ КАРТА СЫГРАЕТ?", C.seg(t, c_kak, c_kak + 0.4) * (1 - kt), H * 0.76, 44, C.GREY_L, track=0.6),
             n.plate("Я ПОСЧИТАЮ", C.seg(t, c_pos, c_pos + 0.4) * (1 - kt), W * 0.5, H * 0.88, px=64, sub="итоги — в следующем выпуске")]
    img = lays_over(img, lays)
    if kt > 0:
        img = C.over(img, C.alpha(k.titry_layer(t - (c_pos + 0.8), dur - (c_pos + 0.8), lines=TITRY_N, px=24), kt)).convert("RGB")
    return fin(hits(img, t, [(c_nap, 0.4), (c_vl, 0.4), (c_vo, 0.4), (c_de, 0.4), (c_pos, 0.4)]), t, dur, fo=0.8)

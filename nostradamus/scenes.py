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

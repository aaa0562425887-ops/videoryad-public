#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ПЛАНЕТА 06-12 «Что за спешка?» — первая минута (сцены 01–14, 0:00–1:02).
Правило 05.12: картинка меняется каждые 1–2 с, движение в каждой секунде, под каждое существительное — своя врезка,
удар (вспышка + толчок) и звук на каждом стыке (zvuk_events.py). Фото из постов — только отпечатками (мелкие исходники)."""
import math

import numpy as np
from PIL import Image, ImageChops

import core as C
import fx
import k
import karta as K
import m
import n
import p
import vfx as V
from core import W, H
from m import SCENES, scene, cue
from vfx import SAFE_X, SAFE_Y, word, label, red_line, shots

WALL = lambda: k.wall(3)


def fin(img, t, dur, vig=0.22, fo=0.0, fi=0.0):
    return C.finish(C.grain(img.convert("RGB"), t, 0.025), t, dur, fi=fi, fo=fo, grain_k=0.0, vig=vig)


def lo(img, lays):
    return C.over(img, *[l for l in lays if l is not None]).convert("RGB")


def push(img, tt, d, z=0.05):
    return V.zoom_at(img, 1.0 + z * C.clamp(tt / max(d, 0.1)), W / 2, H / 2)


def hits(img, t, lst):
    for c, a in lst:
        img = n.hit(img, t - c, a=a, jolt=0.04)
    return img


# ═══════════ 01 · «Ну что, припекло наконец?» — четыре лица залпом, слово-удар ═══════════
@scene("01")
def s01(t, dur):
    cuts = [(0.0, lambda tt, d: p.lico("makron", tt, d, zoom=0.34, cy=0.32)),
            (0.45, lambda tt, d: p.lico("merc", tt, d, zoom=0.34, cy=0.30)),
            (0.90, lambda tt, d: p.lico("tusk", tt, d, zoom=0.34, cx=0.62, cy=0.32)),
            (1.35, lambda tt, d: p.lico("vdl", tt, d, zoom=0.30, cy=0.30))]
    fn, tt, d = shots(t, cuts, dur)
    img = fn(tt, d)
    img = lo(img, [n.slam("ПРИПЕКЛО?", C.seg(t, 1.38, 1.7), H * 0.52, 170, C.WHITE),
                   red_line(C.seg(t, 1.55, 1.85), W / 2 - 300, W / 2 + 300, H * 0.52 + 40, 6)])
    return fin(hits(img, t, [(0.0, 0.0), (0.45, 0.45), (0.90, 0.45), (1.35, 0.6)]), t, dur)


# ═══════════ 02 · Европейцы (5 стран) → Кремль → дата → «договорились» ═══════════
@scene("02")
def s02(t, dur):
    c_mos = cue("02", "от Москвы")
    c_data = cue("02", "немедленно назначить")
    c_uv = cue("02", "Причём уверяют")
    c_dog = cue("02", "договорились")

    def evropa(tt, d):
        img = p.karta(p.EUR, "", tt, d, "eur", zoom=0.08, cx=0.42, cy=0.42)
        img = k.light_sweep(img, tt, W * 0.2, W * 0.6, C.clamp(tt / 1.2), dark=0.4)
        lays = []
        for i, nm in enumerate(p.EUR5):
            lays.append(p.strana(p.EUR, [nm], C.seg(tt, 0.05 + i * 0.17, 0.3 + i * 0.17), key=("e5", nm)))
        lays.append(p.gorod(p.EUR, ["Лондон", "Париж", "Берлин", "Рим", "Варшава"], C.seg(tt, 0.5, 1.0), px=26,
                            side={"Лондон": "l", "Париж": "l", "Рим": "r", "Берлин": "r", "Варшава": "r"}))
        lays.append(p.pulse(p.EUR, "Москва", t, C.seg(tt, 0.9, 1.3)))
        lays.append(p.gorod(p.EUR, ["Москва"], C.seg(tt, 0.9, 1.3), px=30, side={"Москва": "r"}))
        lays.append(label("США · НАТО · ЕС · УКРАИНА · ПЯТЬ СТРАН ЕВРОПЫ", C.seg(tt, 0.3, 0.8), H * 0.9, 34, C.GREY_L, track=0.4))
        lays.append(n.karta_uslovna(1.0))
        img = lo(img, lays)
        return hits(img, tt, [(0.05 + i * 0.17, 0.22) for i in range(5)])

    def kreml(tt, d):
        return p.foto("foto/baza/МОСКОВСКИЙ-КРЕМЛЬ-СО/06_4912x3264.jpg", tt, d, cap=("Москва", "Кремль", None), zoom=0.2, cx=0.5, cy=0.42)

    def data(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.04, 0.5, 0.5)
        days = ["6", "7", "8", "9", "10", "12", "15", "18", "20", "25", "?"]
        lays = [label("ДЕКАБРЬ", C.seg(tt, 0.0, 0.3), H * 0.26, 40, C.GREY_L, track=0.5),
                fx.flip_number(days, C.seg(tt, 0.1, 1.5), W / 2, H * 0.50, px=300),
                n.slam("НЕМЕДЛЕННО", C.seg(tt, 0.55, 0.85), H * 0.82, 110, C.RED)]
        return lo(img, lays)

    def zayav(tt, d):
        img = C.fade(C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.05, 0.5, 0.45), 0.25)
        lays = [p.otpechatok("zayavlenie", C.seg(tt, 0.0, 0.45), t, w=720, cy=H * 0.5, rot=-1.5),
                m.shtamp("ДОГОВОРИЛИСЬ", C.seg(t, c_dog, c_dog + 0.35), W * 0.5 + 300, H * 0.28, angle=-12.0, px=80)]
        return lo(img, lays)

    fn, tt, d = shots(t, [(0.0, evropa), (c_mos - 0.05, kreml), (c_data, data), (c_uv - 0.1, zayav)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_mos - 0.05, 0.5), (c_data, 0.5), (c_uv - 0.1, 0.45), (c_dog, 0.4)]), t, dur)


# ═══════════ 03 · Американцы: Трамп → документ без подписи США → штамп ═══════════
@scene("03")
def s03(t, dur):
    c_pod = cue("03", "под этим заявлением")
    c_ne = cue("03", "не подписались")

    def trump(tt, d):
        return p.zhivoy("trump", tt, src=2.0)

    def doc(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.06, 0.5, 0.5)
        rows = [C.seg(tt, 0.1 + i * 0.1, 0.4 + i * 0.1) for i in range(8)]
        lay = p.dokument_layer(C.seg(tt, 0.0, 0.4), rows, t, k_stamp=C.seg(t, c_ne, c_ne + 0.35), scale=0.95)
        return lo(img, [lay])

    fn, tt, d = shots(t, [(0.0, trump), (c_pod - 0.15, doc)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(0.0, 0.55), (c_pod - 0.15, 0.5), (c_ne, 0.6)]), t, dur)


# ═══════════ 04 · «семейная неурядица»: семейный портрет без папы → секундомер ═══════════
@scene("04")
def s04(t, dur):
    c_sem = cue("04", "семейная")
    c_no = cue("04", "Но с чего")

    def doc_hold(tt, d):
        img = C.kb(WALL(), 0.5 + 0.3 * C.clamp(tt / max(d, 0.1)), 0.06, 0.5, 0.5)
        sc = 0.95 - 0.3 * C.seg(tt, 0.0, d)
        return lo(img, [p.dokument_layer(1.0, [1.0] * 8, t, k_stamp=1.0, scale=sc, cursor=False)])

    def semya(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.05, 0.5, 0.5)
        lays = [p.portret("makron", C.seg(tt, 0.0, 0.3), t, cx=W * 0.16, cy=H * 0.36, h=400, ang=-3.0, rise=120),
                p.portret("merc", C.seg(tt, 0.1, 0.4), t, cx=W * 0.16, cy=H * 0.76, h=400, ang=2.0, rise=120),
                p.portret("tusk", C.seg(tt, 0.2, 0.5), t, cx=W * 0.84, cy=H * 0.36, h=400, ang=2.5, rise=120),
                p.portret("vdl", C.seg(tt, 0.3, 0.6), t, cx=W * 0.84, cy=H * 0.76, h=400, ang=-2.0, rise=120),
                p.portret("rutte", C.seg(tt, 0.4, 0.7), t, cx=W * 0.5, cy=H * 0.80, h=380, ang=1.0, rise=120),
                m.siluet(C.seg(tt, 0.55, 0.9), W * 0.5, H * 0.38, h=340, faceless=True),
                label("ПАПА", C.seg(tt, 0.75, 1.05), H * 0.60, 44, C.RED, track=0.5),
                word("СЕМЕЙНЫЙ СОВЕТ", C.seg(tt, 0.8, 1.1), H * 0.12, 64, "head", C.WHITE, 0.1, rise=20)]
        img = lo(img, lays)
        return hits(img, tt, [(0.0, 0.3), (0.1, 0.3), (0.2, 0.3), (0.3, 0.3), (0.4, 0.3), (0.55, 0.45)])

    def chasy(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.05, 0.5, 0.5)
        return lo(img, [p.sekundomer(t, C.seg(tt, 0.0, 0.4), speed=1.2)])

    fn, tt, d = shots(t, [(0.0, doc_hold), (c_sem - 0.75, semya), (c_no - 0.05, chasy)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_sem - 0.75, 0.4), (c_no - 0.05, 0.55)]), t, dur)


# ═══════════ 05 · «спешка? куда делись условия?» — список условий вычёркивается и рассыпается, Путин ═══════════
@scene("05")
def s05(t, dur):
    c_sp = cue("05", "такая спешка")
    c_kuda = cue("05", "куда делись")
    c_bez = cue("05", "без которых")
    c_mosk = cue("05", "с Москвой")
    c_dazhe = cue("05", "даже разговаривать")

    def chasy2(tt, d):
        img = C.kb(WALL(), 0.5, 0.05, 0.5, 0.5)
        sp = 1.2 + 2.5 * C.clamp(tt / max(d, 0.1))
        return lo(img, [p.sekundomer(t * sp / 1.2, 1.0, speed=1.2),
                        n.slam("СПЕШКА?", C.seg(t, c_sp, c_sp + 0.3), H * 0.14, 120, C.WHITE)])

    def ks():
        ins = [C.seg(t, c_kuda + i * 0.3, c_kuda + 0.35 + i * 0.3) for i in range(4)]
        strk = [C.seg(t, c_bez + i * 0.28, c_bez + 0.25 + i * 0.28) for i in range(4)]
        return ins, strk

    def spisok(tt, d):
        img = p.foto("foto/baza/МОСКОВСКИЙ-КРЕМЛЬ-СО/03_3000x1601.jpg", tt, d, cap=("Москва", "условия, которые ставили ещё недавно", None), zoom=0.12, cy=0.45, dark=0.6)
        ins, strk = ks()
        img = lo(img, p.usloviya(ins, strk, t))
        return hits(img, t, [(c_bez + i * 0.28, 0.28) for i in range(4)])

    def moskva(tt, d):
        img = p.zhivoy("putin", tt, src=1.0, dark=0.8)
        ins, strk = ks()
        lst = lo(V.black(), p.usloviya(ins, strk, t))
        kr = C.seg(t, c_dazhe, c_dazhe + 0.9)
        lst = fx.raspad(lst, kr) if kr > 0 else lst
        return ImageChops.add(img, lst)

    fn, tt, d = shots(t, [(0.0, chasy2), (c_kuda - 0.15, spisok), (c_mosk - 0.05, moskva)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_sp, 0.4), (c_kuda - 0.15, 0.5), (c_mosk - 0.05, 0.55)]), t, dur)


# ═══════════ 06 · «в те же самые дни» → стена свежих постов → Сикорский ═══════════
SIK = ("tg/ZeRada1_33262_vid0.mp4", ("Радослав Сикорский", "глава МИД Польши", "Ronzheimer"))


def sik(tt, src=1.0, cap=True):
    return p.hron("sik", SIK[0], tt, src=src, cap=SIK[1] if cap else None, zoom=1.3, cy=0.35, push=0.03, hand=1.2)


@scene("06")
def s06(t, dur):
    c_vot = cue("06", "вот что")
    c_sik = cue("06", "Сикорский")

    def dni(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.05, 0.5, 0.5)
        dn = ["ПОНЕДЕЛЬНИК", "ВТОРНИК", "СРЕДА", "ЧЕТВЕРГ", "ПЯТНИЦА"]
        return lo(img, [label("ТЕ ЖЕ САМЫЕ ДНИ", C.seg(tt, 0.0, 0.3), H * 0.3, 40, C.GREY_L, track=0.5),
                        fx.flip_number(dn, C.seg(tt, 0.1, 1.5), W / 2, H * 0.52, px=150)])

    def stena_s(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.06, 0.5, 0.45)
        img = p.stena(img, [C.seg(tt, i * 0.18, 0.3 + i * 0.18) for i in range(5)])
        return hits(img, tt, [(i * 0.18, 0.25) for i in range(5)])

    fn, tt, d = shots(t, [(0.0, dni), (c_vot - 0.25, stena_s), (c_sik - 0.05, lambda tt, d: sik(tt, 1.0))], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_vot - 0.25, 0.45), (c_sik - 0.05, 0.55)]), t, dur)


# ═══════════ 07 · арифметика Сикорского → британцы на бумаге → карта: Нарва, 130 км ═══════════
def narva(tt, d):
    img = p.karta(p.BALT, "Estonia", tt, d, "balt", zoom=0.10, cx=0.62, cy=0.22)
    kk = C.seg(tt, 0.0, 0.4)
    lays = [p.strana(p.BALT, ["Estonia"], kk, key=("est",)),
            K.line_layer(p.NARVA_ARROW, C.seg(tt, 0.3, 1.1), okno=p.BALT, color=C.RED, width=7, dash=(26, 14)),
            p.pulse(p.BALT, "Нарва", tt, C.seg(tt, 0.25, 0.7)),
            p.gorod(p.BALT, ["Нарва", "Таллин"], C.seg(tt, 0.3, 0.8), px=30, side={"Нарва": "r", "Таллин": "l"}),
            n.country_label("Эстония", kk, *p.BALT.xy(25.8, 58.6), px=36),
            n.country_label("Россия", kk, *p.BALT.xy(31.5, 58.3), px=36),
            label("ШТАБНАЯ ИГРА IISS · ПЛАЦДАРМ 130 КМ", C.seg(tt, 0.8, 1.2), H * 0.9, 34, C.GREY_L, track=0.4),
            n.karta_uslovna(1.0)]
    return lo(img, lays)


@scene("07")
def s07(t, dur):
    c_des = cue("07", "десятилетия")
    c_brit = cue("07", "Британцы")
    c_bum = cue("07", "на бумаге")
    c_pob = cue("07", "побеждают")

    def sik2(tt, d):
        img = sik(tt, src=2.2, cap=False)
        lays = [n.plate("23 ТРЛН $", C.seg(tt, 0.3, 0.6), W * 0.22, H * 0.30, px=96, sub="экономика Запада"),
                n.plate("200 МЛРД $", C.seg(tt, 1.1, 1.4), W * 0.22, H * 0.50, px=96, sub="помощь Украине"),
                n.plate("1 %", C.seg(tt, 1.9, 2.2), W * 0.22, H * 0.70, px=96, sub="годового ВВП"),
                n.slam("ДЕСЯТИЛЕТИЯ", C.seg(t, c_des, c_des + 0.3), H * 0.88, 96, C.WHITE),
                C.caption(*SIK[1], k=1.0)]
        return hits(lo(img, lays), tt, [(0.3, 0.25), (1.1, 0.25), (1.9, 0.25)])

    def brit(tt, d):
        img = C.fade(C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.05, 0.5, 0.5), 0.2)
        lays = [p.otpechatok("soldaty", C.seg(tt, 0.0, 0.4), t, cx=W * 0.30, cy=H * 0.47, w=640, rot=-2.5),
                p.otpechatok("dailymail", C.seg(tt, 0.22, 0.62), t, cx=W * 0.71, cy=H * 0.47, w=560, rot=3.0),
                n.slam("НА БУМАГЕ", C.seg(t, c_bum, c_bum + 0.3), H * 0.9, 100, C.RED)]
        return hits(lo(img, lays), tt, [(0.22, 0.3)])

    fn, tt, d = shots(t, [(0.0, sik2), (c_brit - 0.05, brit), (c_pob + 0.1, narva)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_des, 0.4), (c_brit - 0.05, 0.5), (c_pob + 0.1, 0.5)]), t, dur)


# ═══════════ 08 · «трое суток» → ПВО → карта: перехват над Украиной ═══════════
def patriot(tt, d):
    return p.hron("patr", "video/baza/09_2025_MVS_UA_M01_J5.mp4", tt, src=1.5, cap=("Зенитный комплекс", "пуск", "МВС Украины"), push=0.05)


def perehvat(tt, d):
    img = p.karta(p.POL, "Poland", tt, d, "pol", zoom=0.08, cx=0.45, cy=0.45)
    kl = C.seg(tt, 0.0, 0.8)
    lays = [p.strana(p.POL, ["Poland"], C.seg(tt, 0.0, 0.4), color=C.WHITE, fill_a=40, key=("pl",)),
            K.line_layer(p.RAKETA, kl, okno=p.POL, color=C.RED, width=7, dash=(30, 16)),
            p.pulse(p.POL, "Львов", tt, C.seg(tt, 0.75, 1.1)),
            p.gorod(p.POL, ["Варшава", "Жешув", "Львов"], C.seg(tt, 0.2, 0.7), px=30, side={"Варшава": "r", "Жешув": "l", "Львов": "r"}),
            n.country_label("Польша", C.seg(tt, 0.1, 0.5), *p.POL.xy(18.5, 52.5), px=36),
            n.country_label("Украина", C.seg(tt, 0.1, 0.5), *p.POL.xy(31.0, 49.0), px=36),
            n.slam("ПЕРЕХВАТ", C.seg(tt, 0.8, 1.1), H * 0.86, 110, C.RED),
            n.karta_uslovna(1.0)]
    return hits(lo(img, lays), tt, [(0.8, 0.5)])


@scene("08")
def s08(t, dur):
    c_tri = cue("08", "трое суток")
    c_pol = cue("08", "Поляки")
    c_sb = cue("08", "сбивать")

    def narva2(tt, d):
        img = narva(tt + 1.3, d + 1.3)
        return lo(img, [n.slam("ТРОЕ СУТОК", C.seg(t, c_tri, c_tri + 0.3), H * 0.5, 170, C.WHITE),
                        label("БРИТАНЦЫ — С ТЯЖЁЛЫМИ ПОТЕРЯМИ", C.seg(t, c_tri + 0.5, c_tri + 0.9), H * 0.62, 32, C.GREY_L, track=0.4)])

    fn, tt, d = shots(t, [(0.0, narva2), (c_pol - 0.05, patriot), (c_sb + 0.35, perehvat)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c_tri, 0.45), (c_pol - 0.05, 0.55), (c_sb + 0.35, 0.5)]), t, dur)


# ═══════════ 09 · Варшава → бункеры → Литва (Науседа) ═══════════
NAUS = ("video/baza/17_StateDept_q9XP76.mp4", ("Гитанас Науседа", "президент Литвы", "Госдеп США"))


def nauseda(tt, d):
    return p.hron("naus", NAUS[0], tt, src=2.0, cap=NAUS[1], push=0.04)


@scene("09")
def s09(t, dur):
    c_bunk = cue("09", "бункеры")
    c_lit = cue("09", "Литва")

    def varshava(tt, d):
        return p.foto("foto/baza/СОВЕТ-МИНИСТРОВ-ПОЛЬШИ/01_3763x2520.jpg", tt, d, cap=("Варшава", "канцелярия премьера", None), zoom=0.22, cy=0.4)

    def bunker(tt, d):
        img = p.hron("bunk", "tg/OstashkoNews_230351_vid0.mp4", tt, src=3.0, cap=("Сикорский", "о бункерах", "Ronzheimer"), zoom=1.3, cy=0.35)
        return lo(img, [n.slam("БУНКЕРЫ", C.seg(tt, 0.08, 0.38), H * 0.2, 130, C.WHITE)])

    fn, tt, d = shots(t, [(0.0, varshava), (c_bunk - 0.2, bunker), (c_lit - 0.05, nauseda)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(0.0, 0.5), (c_bunk - 0.2, 0.55), (c_lit - 0.05, 0.5)]), t, dur)


# ═══════════ 10 · Балтика: Литва, Эстония, Калининград, Финский залив → Бундестаг, миллиарды ═══════════
def bundestag(tt, d):
    return p.foto("foto/baza/БУНДЕСТАГ-БЕРЛИНЕ-СТЕКЛЯННЫЙ/01_2000x1325.jpg", tt, d, cap=("Берлин", "Бундестаг", None), zoom=0.2, cy=0.45)


@scene("10")
def s10(t, dur):
    c_kal = cue("10", "Калининграду")
    c_fin = cue("10", "Финскому")
    c_ger = cue("10", "Германия")
    c_mlrd = cue("10", "миллиарды")

    def baltika(tt, d):
        img = p.karta(p.BALT, "", tt, d, "balt2", zoom=0.07, cx=0.35, cy=0.5)
        kk = C.seg(tt, 0.0, 0.4)
        kkal = C.seg(t, c_kal, c_kal + 0.5)
        kfin = C.seg(t, c_fin, c_fin + 0.5)
        lays = [p.strana(p.BALT, ["Lithuania", "Estonia"], kk, key=("lt_ee",)),
                K.zone_layer(p.KALININGRAD, kkal, okno=p.BALT, color=C.RED, fill_a=120),
                p.pulse(p.BALT, "Калининград", t, kkal),
                K.zone_layer(p.FIN_GULF, kfin, okno=p.BALT, color=C.RED, fill_a=80, hatch=True),
                p.gorod(p.BALT, ["Вильнюс", "Таллин"], kk, px=30, side={"Вильнюс": "r", "Таллин": "l"}),
                p.gorod(p.BALT, ["Калининград"], kkal, px=34, side={"Калининград": "l"}),
                n.country_label("Литва", kk, *p.BALT.xy(24.0, 55.5), px=36),
                n.country_label("Эстония", kk, *p.BALT.xy(25.8, 58.6), px=36),
                n.sea_label("Финский залив", kfin, *p.BALT.xy(26.3, 60.28), px=34),
                n.karta_uslovna(1.0)]
        return lo(img, lays)

    def bund(tt, d):
        img = bundestag(tt, d)
        return lo(img, [n.plate("6,7 МЛРД €", C.seg(t, c_mlrd, c_mlrd + 0.35), W / 2, H * 0.5, px=150, sub="на космические вооружения", rise=0)])

    fn, tt, d = shots(t, [(0.0, baltika), (c_ger - 0.05, bund)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(0.0, 0.5), (c_kal, 0.45), (c_fin, 0.4), (c_ger - 0.05, 0.55), (c_mlrd, 0.4)]), t, dur)


# ═══════════ 11 · космос кодом → Южный Кавказ → Трамп и Алиев ═══════════
TA = ("tg/OstashkoNews_230102_vid0.mp4", ("Вашингтон", "Трамп и Алиев подписывают соглашение", None))


def trump_aliev(tt, d):
    return p.hron("ta", TA[0], tt, src=8.0, cap=TA[1], zoom=1.38, cy=0.22, push=0.04)


def kavkaz(tt, d, arm_red=False):
    img = p.karta(p.KAVK, "", tt, d, "kavk", zoom=0.08, cx=0.55, cy=0.5)
    kk = C.seg(tt, 0.0, 0.4)
    lays = [p.strana(p.KAVK, ["Azerbaijan"], kk, key=("az",)),
            p.strana(p.KAVK, ["Armenia"], C.seg(tt, 0.15, 0.55), color=C.RED if arm_red else C.WHITE, fill_a=50, key=("am", arm_red)),
            p.gorod(p.KAVK, ["Баку", "Ереван", "Тбилиси"], C.seg(tt, 0.3, 0.8), px=30, side={"Баку": "r", "Ереван": "l", "Тбилиси": "r"}),
            n.country_label("Азербайджан", kk, *p.KAVK.xy(48.3, 41.0), px=36),
            n.country_label("Армения", C.seg(tt, 0.15, 0.55), *p.KAVK.xy(44.6, 40.6), px=32),
            n.country_label("Россия", kk, *p.KAVK.xy(44.0, 44.2), px=36),
            n.country_label("Иран", kk, *p.KAVK.xy(48.5, 38.3), px=32),
            n.karta_uslovna(1.0)]
    return lo(img, lays)


@scene("11")
def s11(t, dur):
    c_kav = cue("11", "Южном Кавказе")
    c_vash = cue("11", "Вашингтон")

    def kosm(tt, d):
        img = p.kosmos(tt, d)
        return lo(img, [label("ЛАЗЕР ILUM · ДО 45 ТЫСЯЧ КИЛОМЕТРОВ", C.seg(tt, 0.9, 1.3), H * 0.9, 34, C.GREY_L, track=0.4),
                        n.slam("ВОЙНА В КОСМОСЕ", C.seg(tt, 0.95, 1.25), H * 0.14, 96, C.WHITE)])

    fn, tt, d = shots(t, [(0.0, kosm), (c_kav - 0.05, kavkaz), (c_vash - 0.05, trump_aliev)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(0.0, 0.5), (0.9, 0.5), (c_kav - 0.05, 0.5), (c_vash - 0.05, 0.55)]), t, dur)


# ═══════════ 12 · «на место Москвы»: Гюмри → «так к миру не готовятся» — залп повтором ═══════════
@scene("12")
def s12(t, dur):
    c_tak = cue("12", "Так к миру")

    def gyumri(tt, d):
        img = kavkaz(tt + 0.6, d + 0.6, arm_red=True)
        lays = [p.pulse(p.KAVK, "Гюмри", t, C.seg(tt, 0.0, 0.5)),
                p.gorod(p.KAVK, ["Гюмри"], C.seg(tt, 0.0, 0.5), px=34, side={"Гюмри": "l"}),
                p.otpechatok("pashinyan", C.seg(tt, 0.25, 0.65), t, cx=W * 0.80, cy=H * 0.42, w=500, rot=-3.0),
                label("ГЮМРИ · 102-Я РОССИЙСКАЯ БАЗА · ПОГРАНИЧНИКИ ДО 2029", C.seg(tt, 0.5, 0.9), H * 0.9, 32, C.GREY_L, track=0.4)]
        return lo(img, lays)

    step = 0.24
    t0 = c_tak - 0.05
    cuts = [(0.0, gyumri),
            (t0, lambda tt, d: sik(tt + 3.4, src=2.2)),
            (t0 + step, lambda tt, d: lo(C.fade(WALL(), 0.2), [p.otpechatok("soldaty", 1.0, t, cx=W * 0.5, w=700)])),
            (t0 + 2 * step, lambda tt, d: perehvat(tt + 1.2, d + 1.2)),
            (t0 + 3 * step, lambda tt, d: nauseda(tt + 1.0, d)),
            (t0 + 4 * step, lambda tt, d: bundestag(tt + 0.5, d)),
            (t0 + 5 * step, lambda tt, d: p.kosmos(tt + 1.0, d)),
            (t0 + 6 * step, lambda tt, d: trump_aliev(tt + 1.0, d))]
    fn, tt, d = shots(t, cuts, dur)
    img = fn(tt, d)
    if t >= t0:
        img = lo(img, [n.slam("ТАК К МИРУ НЕ ГОТОВЯТСЯ", C.seg(t, t0 + 0.1, t0 + 0.4), H * 0.88, 80, C.WHITE)])
    return fin(hits(img, t, [(0.0, 0.5)] + [(t0 + i * step, 0.4) for i in range(7)]), t, dur)


# ═══════════ 13 · стена постов, красная нить, карточка «?» ═══════════
@scene("13")
def s13(t, dur):
    c_q = cue("13", "К чему именно")
    img = C.kb(WALL(), C.clamp(t / max(dur, 0.1)), 0.07, 0.5, 0.5)
    img = p.stena(img, [1.0] * 5)
    lays = [k.thread_layer(C.seg(t, 0.1, 1.5)),
            p.q_card(C.seg(t, c_q - 0.15, c_q + 0.25), t),
            n.slam("К ЧЕМУ-ТО ДРУГОМУ", C.seg(t, 0.05, 0.35), H * 0.1, 72, C.WHITE)]
    return fin(hits(lo(img, lays), t, [(0.0, 0.45), (c_q - 0.15, 0.5)]), t, dur)


# ═══════════ 14 · шкала «к концу выпуска» → назад в Европу: пять портретов, «ТРЕБУЮТ ДАТУ» ═══════════
@scene("14")
def s14(t, dur):
    c_konc = cue("14", "к концу выпуска")
    c_nach = cue("14", "А начнём")
    c_gr = cue("14", "громче")

    def shk(tt, d):
        img = C.kb(k.wall(4), C.clamp(tt / max(d, 0.1)), 0.04, 0.5, 0.5)
        lays = p.shkala_obeshchanie(C.seg(tt, 0.0, 0.5), C.seg(tt, 0.4, 2.0))
        lays.append(n.plate("К КОНЦУ ВЫПУСКА", C.seg(t, c_konc, c_konc + 0.35), W / 2, H * 0.74, px=64, sub="станет понятно", rise=20))
        return lo(img, lays)

    def finale(tt, d):
        img = p.karta(p.EUR, "", tt, d, "eur", zoom=0.08, cx=0.4, cy=0.4)
        lays = [p.strana(p.EUR, p.EUR5, 1.0, key=("e5all",))]
        who = ["makron", "merc", "tusk", "vdl", "rutte"]
        for i, w in enumerate(who):
            lays.append(p.portret(w, C.seg(tt, i * 0.16, 0.3 + i * 0.16), t, cx=W * (0.14 + 0.18 * i), cy=H * 0.46, h=430, ang=(-3, 2, -2, 3, -1)[i], rise=140))
        lays.append(n.plate("ТРЕБУЮТ ДАТУ", C.seg(t, c_gr - 0.1, c_gr + 0.25), W / 2, H * 0.86, px=90, sub="кто громче всех торопит", rise=20))
        lays.append(n.karta_uslovna(1.0))
        return hits(lo(img, lays), tt, [(i * 0.16, 0.25) for i in range(5)])

    fn, tt, d = shots(t, [(0.0, shk), (c_nach - 0.05, finale)], dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(0.0, 0.45), (c_nach - 0.05, 0.55), (c_gr - 0.1, 0.4)]), t, dur, fo=0.4)



# ═══════════ 15 · «что за спешка?» — вопрос дробится на 5 коротких ударов, не держится дольше 5 сек (минута 2 v2) ═══════════
@scene("15")
def s15(t, dur):
    c_chto = cue("15", "Что случилось")
    c_mosk = cue("15", "Москва сначала")
    c_vypoln = cue("15", "выполнить предварительные")
    c_teper = cue("15", "А теперь что")

    def beat(label_text, color, big=True):
        def _f(tt, d):
            img = C.kb(WALL(), 0.3 + 0.25 * C.clamp(tt / max(d, 0.1)), 0.08, 0.5, 0.5)
            lays = [k.dust_layer(t)]
            if big:
                lays.append(n.slam(label_text, C.seg(tt, 0.0, 0.3), H * 0.5, 100, color))
            else:
                lays.append(word(label_text, C.seg(tt, 0.0, 0.3), H * 0.14, 56, "head", color, 0.1, rise=20))
            return lo(img, lays)
        return _f

    def chasy_beat(tt, d):
        img = C.kb(WALL(), 0.45, 0.06, 0.5, 0.5)
        return lo(img, [k.dust_layer(t), p.sekundomer(t, C.seg(tt, 0.0, 0.4), speed=1.0)])

    def kremlin_beat(tt, d):
        img = p.foto("foto/baza/МОСКОВСКИЙ-КРЕМЛЬ-СО/06_4912x3264.jpg", tt, d,
                     cap=("Москва", "сначала перемирие, потом разговор", None), zoom=0.18, cy=0.42, dark=0.55)
        return C.over(img, k.dust_layer(t)).convert("RGB")

    def uslov_beat(tt, d):
        ins = [C.seg(tt, i * 0.2, 0.2 + i * 0.2) for i in range(4)]
        strk = [C.seg(tt, 0.85 + i * 0.1, 1.05 + i * 0.1) for i in range(4)]
        img = C.kb(WALL(), 0.55, 0.05, 0.5, 0.5)
        lays = [k.dust_layer(t)] + p.usloviya(ins, strk, t)
        return hits(lo(img, lays), tt, [(i * 0.2, 0.25) for i in range(4)])

    beats = [
        (0.0, beat("ЧТО ЗА СПЕШКА?", C.WHITE)),
        (c_chto - 0.05, chasy_beat),
        (c_mosk - 0.2, kremlin_beat),
        (c_vypoln - 0.15, uslov_beat),
        (c_teper - 0.05, beat("А ТЕПЕРЬ ЧТО?", C.RED)),
    ]
    fn, tt, d = shots(t, beats, dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c, 0.4) for c, _ in beats]), t, dur)


# ═══════════ 16 · «семейный совет» — лица влетают по одному каждые ~4 сек, подпись не поставлена (минута 2 v2) ═══════════
@scene("16")
def s16(t, dur):
    c_zaya = cue("16", "В заявлении говорится")
    c_vash = cue("16", "представители Вашингтона")
    c_sovet = cue("16", "Семейный совет")
    c_konstr = cue("16", "Очень удобная конструкция")
    c_resh = cue("16", "решила не подписывать")
    c_pozicii = cue("16", "полностью согласовали")

    def intro(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.07, 0.5, 0.5)
        return lo(img, [k.dust_layer(t), n.slam("САМОЕ ВЕСЁЛОЕ", C.seg(tt, 0.0, 0.3), H * 0.5, 100, C.WHITE)])

    def zayavlenie(tt, d):
        img = C.kb(WALL(), 0.35, 0.05, 0.5, 0.5)
        lays = [k.dust_layer(t),
                p.otpechatok("zayavlenie", C.seg(tt, 0.0, 0.4), t, cx=W * 0.5, cy=H * 0.5, w=820, rot=-1.5, cap=True),
                label("ЗАЯВЛЕНИЕ", C.seg(tt, 0.1, 0.4), H * 0.14, 48, C.GREY_L, track=0.4)]
        return hits(lo(img, lays), tt, [(0.0, 0.3)])

    def soglasovano(tt, d):
        img = C.kb(WALL(), 0.4, 0.06, 0.5, 0.5)
        lays = [k.dust_layer(t),
                p.portret("tusk", C.seg(tt, 0.0, 0.3), t, cx=W * 0.3, cy=H * 0.5, h=440, ang=-2.0, rise=140),
                p.portret("vdl", C.seg(tt, 0.15, 0.45), t, cx=W * 0.7, cy=H * 0.5, h=440, ang=2.0, rise=140),
                word("ПОЗИЦИИ СОГЛАСОВАНЫ", C.seg(tt, 0.3, 0.6), H * 0.12, 54, "head", C.WHITE, 0.1, rise=20)]
        return hits(lo(img, lays), tt, [(0.0, 0.3), (0.15, 0.3)])

    def ne_podpisalsya(tt, d):
        img = C.kb(WALL(), 0.5, 0.06, 0.5, 0.5)
        lays = [k.dust_layer(t),
                n.slam("США НЕ ПОДПИСАЛИСЬ", C.seg(tt, 0.0, 0.3), H * 0.5, 84, C.RED)]
        return lo(img, lays)

    def konstr_beat(tt, d):
        img = C.kb(WALL(), 0.45, 0.06, 0.5, 0.5)
        return lo(img, [k.dust_layer(t), word("ОЧЕНЬ УДОБНАЯ КОНСТРУКЦИЯ", C.seg(tt, 0.0, 0.3), H * 0.14, 50, "head", C.GREY_L, 0.1, rise=20)])

    def resh_beat(tt, d):
        img = C.kb(WALL(), 0.55, 0.06, 0.5, 0.5)
        return lo(img, [k.dust_layer(t), n.slam("НЕ ПОДПИСЫВАЕТ", C.seg(tt, 0.0, 0.3), H * 0.5, 84, C.RED)])

    def semya2(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.05, 0.5, 0.5)
        lays = [k.dust_layer(t),
                p.portret("makron", C.seg(tt, 0.0, 0.3), t, cx=W * 0.16, cy=H * 0.36, h=400, ang=-3.0, rise=120),
                p.portret("merc", C.seg(tt, 0.1, 0.4), t, cx=W * 0.16, cy=H * 0.76, h=400, ang=2.0, rise=120),
                p.portret("tusk", C.seg(tt, 0.2, 0.5), t, cx=W * 0.84, cy=H * 0.36, h=400, ang=2.5, rise=120),
                p.portret("vdl", C.seg(tt, 0.3, 0.6), t, cx=W * 0.84, cy=H * 0.76, h=400, ang=-2.0, rise=120),
                p.portret("rutte", C.seg(tt, 0.4, 0.7), t, cx=W * 0.5, cy=H * 0.80, h=380, ang=1.0, rise=120),
                label("ПРОТОКОЛ НЕ ПОДПИСАЛ", C.seg(t, c_sovet - 0.1, c_sovet + 0.2), H * 0.14, 46, C.RED, track=0.4),
                word("СЕМЕЙНЫЙ СОВЕТ", C.seg(t, c_sovet, c_sovet + 0.3), H * 0.60, 64, "head", C.WHITE, 0.1, rise=20)]
        return hits(lo(img, lays), tt, [(0.0, 0.3), (0.1, 0.3), (0.2, 0.3), (0.3, 0.3), (0.4, 0.3)])

    beats = [(0.0, intro), (c_zaya - 0.1, zayavlenie), (c_pozicii - 0.1, soglasovano), (c_vash - 0.1, ne_podpisalsya),
              (c_konstr - 0.1, konstr_beat), (c_resh - 0.1, resh_beat), (c_sovet - 0.6, semya2)]
    fn, tt, d = shots(t, beats, dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c, 0.4) for c, _ in beats]), t, dur)


# ═══════════ 17 · призыв в комментарии — две короткие фразы с ударом (минута 2 v2) ═══════════
@scene("17")
def s17(t, dur):
    c_chto = cue("17", "Что произошло такого")

    def beat1(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.08, 0.5, 0.5)
        return lo(img, [k.dust_layer(t),
                        n.slam("НАПИШИТЕ В КОММЕНТАРИЯХ", C.seg(tt, 0.0, 0.3), H * 0.46, 64, C.WHITE)])

    def beat2(tt, d):
        img = C.kb(WALL(), 0.5, 0.06, 0.5, 0.5)
        return lo(img, [k.dust_layer(t),
                        word("ЧТО ПРОИЗОШЛО ТАКОГО?", C.seg(tt, 0.0, 0.3), H * 0.5, 58, "head", C.GREY_L, 0.1, rise=20)])

    beats = [(0.0, beat1), (c_chto - 0.1, beat2)]
    fn, tt, d = shots(t, beats, dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c, 0.4) for c, _ in beats]), t, dur)


# ═══════════ 18 · арифметика Сикорского, подробно — цифры выходят по одной каждые ~4 сек (минута 2 v2) ═══════════
@scene("18")
def s18(t, dur):
    c_trln = cue("18", "двадцать три триллиона")
    c_mlrd = cue("18", "Двести миллиардов")
    c_proc = cue("18", "одного процента")
    c_log = cue("18", "Логика ясная")

    def sik_beat(plate_text, sub, cue_t):
        def _f(tt, d):
            img = sik(tt, src=4.0 + (cue_t - (c_trln - 0.3)) * 0.3, cap=False)
            lays = [n.plate(plate_text, C.seg(t, cue_t, cue_t + 0.3), W * 0.22, H * 0.46, px=110, sub=sub),
                    C.caption(*SIK[1], k=1.0)]
            return hits(lo(img, lays), tt, [(cue_t - (cue_t), 0.3)])
        return _f

    c_desh = cue("18", "обходится дешевле")

    def logika(tt, d):
        img = C.kb(WALL(), C.clamp(tt / max(d, 0.1)), 0.06, 0.5, 0.5)
        return lo(img, [k.dust_layer(t), n.slam("ЛОГИКА ЯСНАЯ", C.seg(t, c_log, c_log + 0.3), H * 0.5, 96, C.WHITE)])

    def desh_beat(tt, d):
        img = sik(tt, src=6.5, cap=False)
        lays = [word("ДЕШЕВЛЕ, ЧЕМ СДЕРЖИВАТЬ ДЕСЯТИЛЕТИЯМИ", C.seg(t, c_desh, c_desh + 0.3), H * 0.14, 48, "head", C.WHITE, 0.1, rise=20),
                C.caption(*SIK[1], k=1.0)]
        return lo(img, lays)

    beats = [
        (0.0, sik_beat("23 ТРЛН $", "экономика Запада", c_trln)),
        (c_mlrd - 0.3, sik_beat("200 МЛРД $", "помощь Украине", c_mlrd)),
        (c_proc - 0.3, sik_beat("1 %", "годового ВВП", c_proc)),
        (c_desh - 0.1, desh_beat),
        (c_log - 0.1, logika),
    ]
    fn, tt, d = shots(t, beats, dur)
    img = fn(tt, d)
    return fin(hits(img, t, [(c, 0.4) for c, _ in beats]), t, dur)

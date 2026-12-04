#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Эдгар Кейси 2027» — третий отрезок: блоки А6–А8, сцены 46–71.

Переделка целиком по его замечаниям 04.12 (круг 2): ни одной сцены «слова на чёрном» — в каждой хроника, фото,
портрет, карта и движение; географические названия — картой; фамилии — портретами; Кейси — в кадре.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import k
import karta as K
import vfx as V
from core import W, H, SS
from m import SCENES, scene, cue, pod, head, foto_kb, foto_bg, hron, siluet
from scenes import fin, bg, xfade, lerp_cy
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px

# ─────────────────────────── карты блока: Левант (Кумран), Багамы (Бимини), мир (два полюса) ───────────────────────────
LEVANT = K.Okno(lon=(33.0, 38.2), lat=(29.3, 33.6))
BAHAMA = K.Okno(lon=(-82.6, -75.6), lat=(23.0, 27.6))
MIR = K.Okno(lon=(-135.0, 185.0), lat=(-12.0, 78.0))
K.CITIES.update({"Кумран": (35.459, 31.741), "Иерусалим": (35.21, 31.77), "Амман": (35.93, 31.95), "Тель-Авив": (34.78, 32.08),
                 "Майами": (-80.19, 25.76), "Нассау": (-77.34, 25.06), "Вашингтон": (-77.04, 38.90)})
# Мёртвое море (в ne50 озёр нет) — контур приблизительный, наглядность
DEAD_SEA = [(35.50, 31.77), (35.56, 31.70), (35.58, 31.58), (35.55, 31.45), (35.50, 31.32), (35.46, 31.20), (35.48, 31.08),
            (35.42, 31.00), (35.37, 31.06), (35.40, 31.20), (35.41, 31.36), (35.40, 31.52), (35.44, 31.66), (35.47, 31.75)]

_dsea = {}


def dead_sea_layer(okno, k=1.0):
    """тёмное пятно Мёртвого моря с тонким берегом и подписью"""
    key = (okno.lon, okno.lat)
    if key not in _dsea:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        pts = [(x * SS, y * SS) for x, y in okno.pts(DEAD_SEA)]
        d.polygon(pts, fill=(10, 10, 14, 255), outline=(80, 82, 90, 255))
        x, y = okno.xy(35.75, 31.35)
        C.tracked(d, x * SS, y * SS, "МЁРТВОЕ МОРЕ", C.font("head_l", 22 * SS), C.GREY + (200,), 0.3, "ls")
        _dsea[key] = C.done(lay)
    return C.alpha(_dsea[key], k) if k < 1 else _dsea[key]


def karta_usl():
    return label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)


# ─────────────────────────── подписи источников этого отрезка ───────────────────────────
CAP_NORM = ("Нормандия · высадка союзников", "июнь 1944 · United News", "Национальный архив США · общественное достояние")
CAP_STALIN = ("Иосиф Сталин", "официальный портрет", "Викисклад · общественное достояние")
CAP_YELTSIN = ("Борис Ельцин", "22 августа 1991", "ИТАР-ТАСС · CC BY 4.0")
CAP_REICHSTAG = ("Знамя над Рейхстагом", "май 1945 · Евгений Халдей", "Викисклад · общественное достояние")
CAP_TANKI = ("Москва · танки у Белого дома", "август 1991", "фото Ole Husby · CC BY-SA 2.0")
CAP_BARR = ("Москва · баррикады", "август 1991", "фото Ole Husby · CC BY-SA 2.0")
CAP_KOLONNA = ("Москва · колонна танков", "август 1991", "фото Tove Knutsen · CC BY-SA 2.0")
CAP_T72 = ("Москва · танк Т-72", "август 1991", "фото Ivan Simochkin · CC BY-SA 3.0")
CAP_BIRZHA = ("Нью-Йорк · толпа у биржи", "октябрь 1929", "Викисклад · общественное достояние")
CAP_FDR = ("Франклин Рузвельт", "1944 · фото Леона Перски", "CC BY 2.0")
CAP_JFK = ("Даллас · кортеж Кеннеди", "22 ноября 1963 · фото Виктора Кинга", "общественное достояние")
CAP_ISRAEL = ("Тель-Авив · Бен-Гурион читает декларацию", "14 мая 1948 · фото Руди Вайсенштейна", "CC BY-SA 3.0")
CAP_LASER = ("Лазер обсерватории Джемини", "NOIRLab", "CC BY 4.0")
CAP_KATRINA = ("Ураган «Катрина» · снимок со спутника", "28 августа 2005 · NASA", "общественное достояние")
CAP_QRUINY = ("Кумран · руины поселения ессеев", "фото Денниса Джарвиса", "CC BY-SA 2.0")
CAP_QPESH = ("Кумран · пещеры свитков", "фото Tamarah", "CC BY-SA 2.5")
CAP_SVITOK2 = ("Большой свиток Исайи · Кумран, пещера 1", "около II века до н. э.", "Google Art Project · общественное достояние")
CAP_SVITOK = ("Свиток Исайи · Храм Книги, Иерусалим", "фото Денниса Джарвиса", "CC BY-SA 2.0")
CAP_BIMINI_NASA = ("Бимини · Багамы · снимок со спутника", "NASA / USGS", "общественное достояние")
CAP_BIM_AERO = ("Бимини с воздуха", "фото Oscar Flowers", "CC BY-SA 3.0")
CAP_BIM_OTMEL = ("отмель Большой Багамской банки у Бимини", "съёмка с воздуха, 2013 · фото LBM1948", "CC BY-SA 4.0")
CAP_SPHINX_F = ("Сфинкс · Гиза", "1930-е", "Библиотека Конгресса · общественное достояние")
CAP_GIZA31 = ("Гиза · кинохроника", "1931 · Bray Studios «Father Nile»", "Prelinger Archives · общественное достояние")

# семь пунктов счёта: фото · подпись · кадрирование · ч/б
SCHET_FOTO = [("birzha_1929.jpg", CAP_BIRZHA, 0.5, 0.45, True), ("reichstag_1945.jpg", CAP_REICHSTAG, 0.5, 0.4, True),
              ("roosevelt_1944.jpg", CAP_FDR, 0.5, 0.3, True), ("kennedy_dallas_1963.jpg", CAP_JFK, 0.5, 0.5, False),
              ("israel_1948.jpg", CAP_ISRAEL, 0.5, 0.45, True), ("laser.jpg", CAP_LASER, 0.5, 0.5, False),
              ("katrina_2005.jpg", CAP_KATRINA, 0.5, 0.45, False)]


# ═════════════════════════ 46 · А6 · ДУХ НАРОДА · хроника 1944 · шкала 1944 · 1991 · пусто ═════════════════════════
@scene("46")
def s46(t, dur):
    c_44 = cue("46", "в том же сорок четвёртом")
    img = hron("n44", "normandiya_1944_shtab.mp4", t, 0.0, cap=CAP_NORM, push=0.03, hand=2.0, k_grade=0.8, bw=1.0, dark=0.5, cap_k=C.seg(t, 0.5, 1.1))
    lays = list(head("ДУХ НАРОДА", C.seg(t, 0.1, 0.7))) + [pod(k.POD_PERESKAZ, C.seg(t, 0.2, 0.7)),
            k.shkala(C.seg(t, c_44 - 0.2, c_44 + 1.6), [(0.08, "1944"), (0.52, "1991")], empty_from=0.56),
            label("ДАЛЬШЕ — ПУСТО", C.seg(t, c_44 + 1.4, c_44 + 1.9), H * 0.52 + 70, 30, C.GREY_L, x=W * 0.82, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 47 · первая: задание — обуздать эгоизм · портрет Кейси ═════════════════════════
@scene("47")
def s47(t, dur):
    c_zad = cue("47", "есть задание")
    c_ego = cue("47", "Обуздать эгоизм")
    img = C.kb(k.wall(), t / max(dur, 1), 0.03, 0.4, 0.5)
    lays = [k.portret_center(C.seg(t, 0.1, 0.9), t, cx=W * 0.27, cy=H * 0.52, h=600),
            pod(k.POD_PERESKAZ, 1.0), label("ПЕРВАЯ", C.seg(t, 0.3, 0.8), H * 0.30, 40, C.GREY_L, x=W * 0.69, track=0.6),
            word("У ЭТОГО НАРОДА", C.seg(t, c_zad - 0.5, c_zad + 0.1), H * 0.44, 76, "head", C.WHITE, 0.1, x=W * 0.69, rise=20, maxw=W * 0.5),
            word("ЕСТЬ ЗАДАНИЕ", C.seg(t, c_zad - 0.3, c_zad + 0.3), H * 0.53, 76, "head", C.WHITE, 0.1, x=W * 0.69, rise=20, maxw=W * 0.5),
            word("ОБУЗДАТЬ ЭГОИЗМ", C.seg(t, c_ego, c_ego + 0.5), H * 0.66, 62, "head", C.RED, 0.1, x=W * 0.69, rise=18, maxw=W * 0.5),
            word("ЗАПАДНОЙ ЦИВИЛИЗАЦИИ", C.seg(t, c_ego + 0.2, c_ego + 0.7), H * 0.74, 62, "head", C.RED, 0.1, x=W * 0.69, rise=18, maxw=W * 0.5)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 48 · вторая: власть и флаги сменятся, дух останется · Сталин → Ельцин · знамя · баррикады ═════════════════════════
@scene("48")
def s48(t, dur):
    c_vl = cue("48", "Власть в России")
    c_fl = cue("48", "Флаги будут")
    c_duh = cue("48", "А дух народа")

    def a_vlast(tt, d):
        img = C.kb(k.wall(), tt / max(d, 0.1), 0.03, 0.5, 0.5)
        ps = V.portret("stalin.jpg", 400, 520, ["Иосиф Сталин"], bw=True, cy_crop=0.1)   # его слово 04.12: «общественное достояние» на отпечатках не писать
        pe = V.portret("yeltsin_1991.jpg", 620, 430, ["Борис Ельцин · август 1991", "ИТАР-ТАСС · CC BY 4.0"], bw=True, cy_crop=0.3)
        lays = [V.portret_layer(ps, W * 0.27, H * 0.46, C.seg(tt, 0.0, 0.7), ang=-2.5),
                V.portret_layer(pe, W * 0.70, H * 0.46, C.seg(tt, 0.5, 1.2), ang=2.0),
                pod(k.POD_PERESKAZ, 1.0), label("ВТОРАЯ", C.seg(tt, 0.1, 0.6), H * 0.14, 40, C.GREY_L, track=0.6),
                word("ВЛАСТЬ БУДЕТ МЕНЯТЬСЯ", C.seg(tt, 0.3, 0.9), H * 0.88, 72, "head", C.WHITE, 0.1, rise=18)]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    def b_flag(tt, d):
        img = foto_kb("reichstag_1945.jpg", tt, d, CAP_REICHSTAG, zoom=0.10, cx=0.55, cy=0.35, bw=True)
        return C.over(img, word("ФЛАГИ БУДУТ МЕНЯТЬСЯ", C.seg(tt, 0.1, 0.7), H * 0.88, 72, "head", C.WHITE, 0.1, rise=18)).convert("RGB")

    def c_duh_f(tt, d):
        img = foto_kb("tanki_1991_barrikady.jpg", tt, d, CAP_BARR, zoom=0.09, cx=0.5, cy=0.12, bw=True)
        lays = [word("ДУХ НАРОДА ОСТАНЕТСЯ ПРЕЖНИМ", C.seg(tt, 0.1, 0.7), H * 0.88, 76, "head", C.WHITE, 0.1, rise=22),
                red_line(C.seg(tt, 0.6, 1.2), W / 2 - 300, W / 2 + 300, H * 0.88 + 24, 5)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_vlast), (c_fl - 0.2, b_flag), (c_duh - 0.2, c_duh_f)], dur)
    return fin(fn(tt, d), t, dur, vig=0.3)


# ═════════════════════════ 49 · декабрь 1991 · танки · СССР рассыпается · два полюса на карте мира ═════════════════════════
@scene("49")
def s49(t, dur):
    c_dek = cue("49", "Декабрь девяносто первого")
    c_net = cue("49", "больше нет")
    c_pok = cue("49", "Поклонники Кейси")
    c_pol = cue("49", "два полюса")
    c_vot = cue("49", "Вот оно")
    c_krah = cue("49", "Крах коммунизма")

    def a_tanki(tt, d):
        img = foto_kb("tanki_1991_bely_dom.jpg", tt, d, CAP_TANKI, zoom=0.10, cx=0.5, cy=0.5, bw=True)
        lays = [label("ДЕКАБРЬ 1991", C.seg(tt, 0.1, 0.6), H * 0.16, 44, C.GREY_L, track=0.6),
                word("СОВЕТСКОГО СОЮЗА БОЛЬШЕ НЕТ", C.seg(tt, c_net - c_dek + 0.2, c_net - c_dek + 0.8), H * 0.88, 60, "head", C.WHITE, 0.1, rise=16)]
        return C.over(img, *lays).convert("RGB")

    def b_ussr(tt, d):
        return k.raspad_word("СССР", C.seg(tt, 0.0, 0.4), C.seg(tt, 0.4, 1.7), px=340, y=H * 0.46)

    def c_slova(tt, d):
        img = C.kb(k.wall(), tt / max(d, 0.1), 0.03, 0.5, 0.5)
        img = k.card_on_wall(img, 1, 1.0, k.page_card_img(k.PAGE1, key="p1"))
        lays = [k.portret_center(C.seg(tt, 0.0, 0.7), tt, cx=W * 0.74, cy=H * 0.52, h=520, who="nyt"),
                label("ПОКЛОННИКИ ОТКРЫВАЮТ ЕГО СЛОВА", C.seg(tt, 0.3, 0.8), H * 0.12, 34, C.GREY_L, track=0.5)]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    def d_poles(tt, d):
        base = k.map_base(MIR, "Russia", key="mir", light=1.9)
        img = C.kb(base, tt / max(d, 0.1), 0.04, 0.5, 0.5)
        kg = C.seg(tt, c_vot - c_pol, c_vot - c_pol + 1.2)
        lays = [k.pulse(MIR, "Вашингтон", tt, C.seg(tt, 0.0, 0.6), color=C.WHITE),
                k.pulse(MIR, "Москва", tt, C.seg(tt, 0.2, 0.8) * (1.0 - kg), color=C.WHITE),
                K.city_layer(["Вашингтон", "Москва"], C.seg(tt, 0.4, 0.9), okno=MIR, px=28, side={"Вашингтон": "l"}),
                pod(k.POD_PERESKAZ, 1.0),
                word("В МИРЕ ИСЧЕЗНУТ ДВА ПОЛЮСА", C.seg(tt, 0.3, 0.9), H * 0.80, 72, "head", C.WHITE, 0.1, rise=18),
                label("ВОТ ОНО · ПРЕДСКАЗАЛ", C.seg(tt, c_vot - c_pol, c_vot - c_pol + 0.5), H * 0.80 + 60, 32, C.GREY_L, track=0.5),
                word("КРАХ КОММУНИЗМА ДО КОНЦА ВЕКА", C.seg(tt, c_krah - c_pol, c_krah - c_pol + 0.6), H * 0.93, 56, "head", C.RED, 0.1, rise=16), karta_usl()]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_tanki), (c_net + 0.6, b_ussr), (c_pok + 1.4, c_slova), (c_pol - 0.6, d_poles)], dur)
    return fin(fn(tt, d), t, dur, vig=0.3)


# ═════════════════════════ 50 · прочтение позже события · колонна танков фоном · шкала ═════════════════════════
@scene("50")
def s50(t, dur):
    c_pro = cue("50", "Прочтение пришло")
    img = foto_bg("tanki_1991_kolonna.jpg", t, dur, CAP_KOLONNA, dark=0.38, cx=0.5, cy=0.5, zoom=0.07, bw=True)
    lays = [k.shkala(C.seg(t, 0.2, 1.4), [(0.35, "1991"), (0.72, "ПРОЧТЕНИЕ")], empty_from=None),
            label("СОБЫТИЕ", C.seg(t, 0.8, 1.3), H * 0.52 + 70, 30, C.GREY_L, x=SAFE_X + 60 + (W - 2 * SAFE_X - 120) * 0.35, track=0.5),
            word("ПРОЧТЕНИЕ ПРИШЛО ПОЗЖЕ СОБЫТИЯ", C.seg(t, c_pro, c_pro + 0.6), H * 0.80, 64, "head", C.WHITE, 0.1, rise=18)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 51 · поклонники ведут счёт · стена · портрет ═════════════════════════
@scene("51")
def s51(t, dur):
    c_dl = cue("51", "счёт у них длинный")
    img = C.over(k.wall(), k.ghost_layer({1: 1.0, 2: 1.0, 3: 1.0, 5: 1.0}, blur=4.0, tone=0.6, a=0.75)).convert("RGB")
    img = k.card_on_wall(img, 1, 1.0, k.page_card_img(k.PAGE1, key="p1"))
    lays = [k.portret_center(C.seg(t, 0.0, 0.6), t, cx=W * 0.80, cy=H * 0.5, h=460, a=0.9, who="face"),
            word("СЧЁТ", C.seg(t, 0.2, 0.8), H * 0.5 + 60, 200, "head", C.WHITE, 0.08, x=W * 0.42, rise=26),
            label("И СЧЁТ У НИХ ДЛИННЫЙ", C.seg(t, c_dl, c_dl + 0.5), H * 0.5 + 150, 36, C.GREY_L, x=W * 0.42, track=0.5)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.35)


# ═════════════════════════ 52–59 · А7 · СЧЁТ · нумерованные тезисы · на каждый — кадр ═════════════════════════
@scene("52")
def s52(t, dur):
    img = foto_bg("birzha_1929.jpg", t, dur, None, dark=0.30, cx=0.5, cy=0.45, zoom=0.06, bw=True)
    lays = list(head("СЧЁТ", C.seg(t, 0.1, 0.7))) + [pod("так, как его печатают", C.seg(t, 0.3, 0.8))]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


def _list_scene(sid, n):
    name, cap, cx, cy, bw = SCHET_FOTO[n - 1]

    def s(t, dur):
        img = foto_bg(name, t, dur, cap, dark=0.42, cx=cx, cy=cy, zoom=0.09, bw=bw, k_grade=0.6)
        lays = list(head("СЧЁТ", 1.0)) + [pod("так, как его печатают", 1.0), k.schet_list(n, C.seg(t, 0.1, 0.6))]
        return fin(C.over(img, *lays), t, dur, vig=0.3)
    return s


for _i, _sid in enumerate(["53", "54", "55", "56", "57", "58", "59"]):
    SCENES[_sid] = _list_scene(_sid, _i + 1)


# ═════════════════════════ 60 · ессеи · карта Мёртвого моря · Кумран · свитки ═════════════════════════
@scene("60")
def s60(t, dur):
    c_ess = cue("60", "общину ессеев")
    c_kum = cue("60", "Кумранские свитки")
    c_dva = cue("60", "Через два года")

    def a_karta(tt, d):
        base = k.map_base(LEVANT, "Israel", key="lev", light=2.0)
        img = C.kb(base, tt / max(d, 0.1), 0.06, 0.52, 0.45)
        kq = C.seg(tt, c_ess - 0.3, c_ess + 0.4)
        lays = [dead_sea_layer(LEVANT, C.seg(tt, 0.2, 0.8)), K.city_layer(["Иерусалим", "Амман", "Тель-Авив"], C.seg(tt, 0.4, 0.9), okno=LEVANT, px=28, side={"Тель-Авив": "l", "Иерусалим": "l"}),
                k.pulse(LEVANT, "Кумран", tt, kq), K.city_layer(["Кумран"], kq, okno=LEVANT, px=34, side={"Кумран": "r"}, color=C.RED),
                pod("два случая, которые называют самыми сильными", C.seg(tt, 0.2, 0.7)),
                word("ОБЩИНА ЕССЕЕВ · У МЁРТВОГО МОРЯ", C.seg(tt, c_ess - 0.2, c_ess + 0.4), H * 0.88, 60, "head", C.WHITE, 0.1, rise=16), karta_usl()]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    def b_kumran(tt, d):
        img = foto_kb("qumran_ruiny.jpg", tt, d, CAP_QRUINY, zoom=0.10, cx=0.5, cy=0.5, bw=False, k_grade=0.5)
        card = k.foto_card("qumran_peshchery.jpg", C.seg(tt, 0.6, 1.3), tt, cx=W * 0.78, cy=H * 0.40, w=520, cap="пещеры свитков", bw=False, rot=2.0)
        lays = [card, word("КУМРАН · 1947", C.seg(tt, 0.1, 0.7), H * 0.88, 72, "head", C.WHITE, 0.1, rise=18)]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    def c_svitki(tt, d):
        img = foto_kb("svitok_isaii.jpg", tt, d, CAP_SVITOK2, zoom=0.12, cx=0.35, cy=0.5, bw=False, k_grade=0.5)
        lays = [word("СВИТКИ МЁРТВОГО МОРЯ", C.seg(tt, 0.1, 0.6), H * 0.86, 64, "head", C.WHITE, 0.1, rise=18),
                label("ЧЕРЕЗ ДВА ГОДА ПОСЛЕ ЕГО СМЕРТИ", C.seg(tt, c_dva - c_kum - 1.0, c_dva - c_kum - 0.5), H * 0.86 + 56, 30, C.GREY_L, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_karta), (c_kum - 1.0, b_kumran), (c_kum + 1.4, c_svitki)], dur)
    return fin(fn(tt, d), t, dur, vig=0.25)


# ─────────────────────────── новый элемент: подводная дорога — ряд плит на дне под водой ───────────────────────────
_dor = {}


def doroga_bimini(k_show, t):
    """схема «дороги Бимини»: вид сверху под углом — один ряд крупных плоских плит уходит вдаль наискось,
    тёмная вода, песок между плитами, плывущие блики каустики, редкие пузырьки"""
    if k_show <= 0:
        return None
    key = "dor2"
    if key not in _dor:
        s = 2
        im = Image.new("RGB", (W * s, H * s), (8, 26, 44))
        a = np.asarray(im, np.float32)
        yy, xx = np.mgrid[0:H * s, 0:W * s].astype(np.float32)
        # дно: песок светлее к низу, глубже и синее к верху
        depth = yy / (H * s)
        a[:, :, 0] += 46 * depth
        a[:, :, 1] += 52 * depth
        a[:, :, 2] += 40 * depth
        rng = np.random.RandomState(3)
        a += rng.normal(0, 4.0, a.shape[:2])[:, :, None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = W * 0.08, H * 0.98, W * 0.86, H * 0.40
        n = 15
        for i in range(n):
            u = i / (n - 1)
            cx = C.lerp(x0, x1, u) + rng.uniform(-10, 10)
            cy = C.lerp(y0, y1, u ** 0.85)
            wpl = C.lerp(430, 70, u)
            hpl = C.lerp(190, 28, u)
            sk = C.lerp(90, 14, u)          # скос — плита лежит плоско, видна под углом
            tone = int(C.lerp(132, 72, u))
            poly = [(cx - wpl / 2 + sk + rng.uniform(-9, 9), cy - hpl), (cx + wpl / 2 + sk + rng.uniform(-9, 9), cy - hpl),
                    (cx + wpl / 2 + rng.uniform(-9, 9), cy), (cx - wpl / 2 + rng.uniform(-9, 9), cy)]
            poly = [(x * s, y * s) for x, y in poly]
            d.polygon(poly, fill=(tone, tone + 8, tone - 4), outline=(tone + 36, tone + 44, tone + 30))
            # трещина/шов поперёк плиты
            mx = (poly[0][0] + poly[1][0]) / 2 + rng.uniform(-30, 30) * s
            d.line([(mx, poly[0][1]), (mx - sk * 0.6 * s, poly[3][1])], fill=(tone - 30, tone - 24, tone - 30), width=max(1, int(2 * s * (1 - u) + 1)))
        im = im.filter(ImageFilter.GaussianBlur(1.0)).resize((W, H), Image.LANCZOS)
        # толща воды: синеватая дымка к горизонту
        arr = np.asarray(im, np.float32)
        haze = np.clip(1.0 - np.mgrid[0:H, 0:W][0] / (H * 0.75), 0, 1)[:, :, None] ** 1.6
        arr = arr * (1 - 0.55 * haze) + np.array([10, 40, 70], np.float32) * 0.55 * haze
        _dor[key] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    im = _dor[key]
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    rng = np.random.RandomState(9)
    for i in range(80):
        x = (rng.uniform(0, W) + 26 * math.sin(t * 0.7 + i)) * SS
        y = (rng.uniform(H * 0.25, H) + 12 * math.cos(t * 0.9 + i * 0.7)) * SS
        r = rng.uniform(22, 70) * SS
        al = int(20 + 16 * math.sin(t * 1.6 + i))
        d.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4], fill=(190, 225, 240, max(0, al)))
    for i in range(14):   # пузырьки
        x = (rng.uniform(W * 0.2, W * 0.8) + 8 * math.sin(t * 2 + i)) * SS
        y = ((rng.uniform(0, H) - t * 40 * (1 + i % 3)) % H) * SS
        r = (3 + i % 4) * SS
        d.ellipse([x - r, y - r, x + r, y + r], outline=(210, 235, 245, 120), width=SS)
    caust = C.done(lay).filter(ImageFilter.GaussianBlur(5))
    out = C.over(im, caust).convert("RGB")
    out = V.top_shade(out, 220, 0.5)
    return C.alpha(out.convert("RGBA"), C.clamp(k_show * 2)) if k_show < 0.5 else out.convert("RGBA")


# ═════════════════════════ 61 · Бимини · карта Багам · снимок NASA · дорога на дне ═════════════════════════
@scene("61")
def s61(t, dur):
    c_68 = cue("61", "В шестьдесят восьмом ныряльщики")
    c_dor = min(cue("61", "дорога Бимини"), dur - 1.4)

    def a_karta(tt, d):
        base = k.map_base(BAHAMA, "The Bahamas", key="bah", light=2.0)
        img = C.kb(base, tt / max(d, 0.1), 0.06, 0.45, 0.45)
        kb_ = C.seg(tt, 0.3, 0.9)
        lays = [K.city_layer(["Майами", "Нассау"], C.seg(tt, 0.3, 0.8), okno=BAHAMA, px=28, side={"Майами": "l"}),
                k.pulse(BAHAMA, "Бимини", tt, kb_), K.city_layer(["Бимини"], kb_, okno=BAHAMA, px=36, side={"Бимини": "r"}, color=C.RED),
                K.line_layer([K.CITIES["Майами"], K.CITIES["Бимини"]], C.seg(tt, 0.9, 1.8), okno=BAHAMA, width=4, dash=(16, 12), head=True),
                label("80 КИЛОМЕТРОВ ОТ МАЙАМИ", C.seg(tt, 1.4, 1.9), H * 0.14, 30, C.GREY_L, track=0.5),
                word("БИМИНИ", C.seg(tt, 0.2, 0.8), H * 0.88, 80, "head", C.WHITE, 0.1, rise=18), karta_usl()]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    def b_nasa(tt, d):
        img = foto_kb("bimini_nasa.jpg", tt, d, CAP_BIMINI_NASA, zoom=0.14, cx=0.42, cy=0.42, bw=False, k_grade=0.4)
        lays = [word("ЧАСТЬ АТЛАНТИДЫ ПОДНИМЕТСЯ", C.seg(tt, 0.3, 0.9), H * 0.88, 60, "head", C.WHITE, 0.1, rise=16),
                label("В ШЕСТЬДЕСЯТ ВОСЬМОМ ИЛИ ШЕСТЬДЕСЯТ ДЕВЯТОМ · ПО ПЕРЕСКАЗУ", C.seg(tt, 1.0, 1.5), H * 0.88 + 52, 28, C.GREY_L, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def c_doroga(tt, d):
        # его слово 04.12: рисунок убрать — настоящая съёмка: Бимини с воздуха (дорога лежит у северной оконечности) и отмель Багамской банки
        img = foto_kb("bimini_panoramio.jpg", tt, d, CAP_BIM_AERO, zoom=0.14, cx=0.62, cy=0.40, bw=False, k_grade=0.5)
        lays = [label("ПОД ВОДОЙ У СЕВЕРНОЙ ОКОНЕЧНОСТИ ОСТРОВА · ГЛУБИНА ОКОЛО ПЯТИ МЕТРОВ", C.seg(tt, 0.3, 0.9), H * 0.14, 30, C.GREY_L, track=0.4),
                label("РОВНАЯ ПОЛОСА КАМЕННЫХ ПЛИТ НА ДНЕ · 1968", C.seg(tt, 0.8, 1.3), H * 0.14 + 44, 32, C.GREY_L, track=0.5)]
        return C.over(img, *lays).convert("RGB")

    def d_otmel(tt, d):
        img = foto_kb("bimini_aero_otmel.jpg", tt, d, CAP_BIM_OTMEL, zoom=0.12, cx=0.5, cy=0.5, bw=False, k_grade=0.5)
        lays = [word("«ДОРОГА БИМИНИ»", C.seg(tt, 0.2, 0.8), H * 0.88, 76, "head", C.WHITE, 0.1, rise=18),
                label("ПОДВОДНЫХ СНИМКОВ В ОТКРЫТЫХ АРХИВАХ НЕТ · ВИД С ВОЗДУХА", C.seg(tt, 0.8, 1.3), H * 0.88 + 56, 26, C.GREY, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_karta), (3.4, b_nasa), (c_68 - 0.5, c_doroga), (c_dor - 1.2, d_otmel)], dur)
    return fin(fn(tt, d), t, dur, vig=0.25)


# ═════════════════════════ 62 · семь пунктов и два случая — девять кадров · точная дата ═════════════════════════
GRID62 = [("birzha_1929.jpg", "1929", True), ("reichstag_1945.jpg", "1945", True), ("roosevelt_1944.jpg", "1945", True),
          ("kennedy_dallas_1963.jpg", "1963", True), ("israel_1948.jpg", "1948", True),
          ("laser.jpg", "лазер", False), ("katrina_2005.jpg", "2005", False), ("qumran_ruiny.jpg", "Кумран", False), ("bimini_nasa.jpg", "Бимини", False)]


@scene("62")
def s62(t, dur):
    c_prov = cue("62", "Каждый мы проверим")
    c_gr = cue("62", "самая громкая")
    c_data = min(cue("62", "точная дата"), dur - 0.7)

    def a_grid(tt, d):
        img = C.kb(k.wall(), tt / max(d, 0.1), 0.03, 0.5, 0.5)
        lays = []
        for i, (name, cap, bw) in enumerate(GRID62):
            row, col = (0, i) if i < 5 else (1, i - 5)
            ncol = 5 if row == 0 else 4
            cx = W / 2 + (col - (ncol - 1) / 2) * 352
            cy = H * 0.30 if row == 0 else H * 0.63
            lays.append(k.foto_card(name, C.seg(tt, 0.1 + i * 0.16, 0.6 + i * 0.16), tt, cx=cx, cy=cy, w=300, cap=cap, bw=bw, rot=(-2.0, 1.5, -1.0, 2.2, -1.6)[i % 5]))
        lays += [label("СЕМЬ ПУНКТОВ И ДВА СЛУЧАЯ", C.seg(tt, 0.2, 0.8), H * 0.90, 34, C.GREY_L, track=0.5),
                 label("КАЖДЫЙ МЫ ПРОВЕРИМ", C.seg(tt, c_prov, c_prov + 0.5), H * 0.90 + 46, 30, C.RED, track=0.5)]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    def b_data(tt, d):
        img = hron("gp31", "giza_piramida_1931.mp4", tt, 0.0, cap=CAP_GIZA31, push=0.03, hand=1.5, k_grade=0.7, bw=1.0, dark=0.6, cap_k=C.seg(tt, 0.3, 0.9))
        lays = [label("А ПОКА — САМАЯ ГРОМКАЯ ИСТОРИЯ", C.seg(tt, 0.1, 0.6), H * 0.16, 34, C.GREY_L, track=0.5),
                word("ТА, У КОТОРОЙ БЫЛА ТОЧНАЯ ДАТА", C.seg(tt, c_data - c_gr - 0.6, c_data - c_gr), H * 0.5 + 40, 72, "head", C.WHITE, 0.1, rise=18)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_grid), (c_gr - 0.3, b_data)], dur)
    return fin(fn(tt, d), t, dur, vig=0.3)


# ═════════════════════════ 63 · А8 · 20 МАРТА 2026 · карта: Бимини · Юкатан · Гиза · снимки у точек ═════════════════════════
@scene("63")
def s63(t, dur):
    c_bim = cue("63", "У островов Бимини")
    c_yuk = cue("63", "На Юкатане")
    c_eg = cue("63", "И в Египте")
    base = k.map_base(k.WORLD3, "Egypt", key="w3", light=2.0)
    img = C.kb(base, t / max(dur, 1), 0.05, 0.5, 0.5)
    lays = list(head("20 МАРТА 2026", C.seg(t, 0.1, 0.7))) + [pod("чтения 1933 года", C.seg(t, 0.3, 0.8)),
            k.portret_center(C.seg(t, 0.2, 0.9), t, cx=W * 0.50, cy=H * 0.50, h=340, a=0.9, who="nyt")]   # его слово: в центре, точки не закрывать
    names = []
    for wrd, city, c, strana in (("Бимини", "Бимини", c_bim, "The Bahamas"), ("Юкатан", "Юкатан", c_yuk, "Mexico"), ("Гиза", "Гиза", c_eg, "Egypt")):
        kk = C.seg(t, c, c + 0.6)
        if kk > 0:
            lays.append(k.country_layer(k.WORLD3, [strana], kk, key="w3"))
            lays.append(k.pulse(k.WORLD3, city, t, kk))
            names.append(city)
    if names:
        lays.append(K.city_layer(names, 1.0, okno=k.WORLD3, px=32))
    xb, yb = k.WORLD3.xy(*K.CITIES["Бимини"])
    xg, yg = k.WORLD3.xy(*K.CITIES["Гиза"])
    lays.append(k.foto_card("bimini_nasa.jpg", C.seg(t, c_bim + 0.4, c_bim + 1.0), t, cx=xb + 250, cy=yb - 150, w=260, cap="Бимини", bw=False, rot=-2.0))
    lays.append(k.foto_card("sphinx_34_single.jpg", C.seg(t, c_eg + 0.4, c_eg + 1.0), t, cx=xg + 90, cy=yg - 250, w=300, cap="Гиза · Сфинкс", bw=True, rot=1.5))
    lays.append(word("ТРИ ХРАНИЛИЩА", C.seg(t, c_bim - 1.0, c_bim - 0.4), H * 0.88, 64, "head", C.WHITE, 0.1, rise=18))
    lays.append(karta_usl())
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 64 · Сфинкс · правая лапа обведена ═════════════════════════
@scene("64")
def s64(t, dur):
    c_zal = cue("64", "Зал записей")
    c_lapa = cue("64", "правой лапы")
    img = hron("sf31b", "sfinks_1931_b.mp4", t, 0.0, cap=CAP_GIZA31, push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.45, cap_k=C.seg(t, 0.4, 1.0))
    cw = 820
    card = k.foto_card("sphinx_34_single.jpg", C.seg(t, 0.1, 0.9), t, cx=W * 0.42, cy=H * 0.5, w=cw, cap="Сфинкс, Гиза, 1930-е", bw=True, rot=0.0)
    kl = C.seg(t, c_lapa, c_lapa + 0.9)
    lays = [card, C.caption(*k.CAP_SPHINX, k=C.seg(t, 0.6, 1.2)),
            word("ЗАЛ ЗАПИСЕЙ", C.seg(t, c_zal, c_zal + 0.5), H * 0.5 + 40, 72, "head", C.WHITE, 0.1, x=W * 0.80, rise=18, maxw=W * 0.34)]
    if kl > 0:
        im = C.foto("sphinx_34_single.jpg")
        ch = int(im.size[1] * cw / im.size[0])
        card_w, card_h = cw + 40, ch + 40 + 52
        px_ = W * 0.42 - card_w / 2 + 20 + 0.37 * cw
        py_ = H * 0.5 - card_h / 2 + 20 + 0.745 * ch
        g = C.layer()
        dg = ImageDraw.Draw(g)
        s = SS
        ang = int(360 * C.out_cubic(kl))
        dg.arc([(px_ - 130) * s, (py_ - 60) * s, (px_ + 130) * s, (py_ + 60) * s], start=-90, end=-90 + ang, fill=C.RED + (255,), width=6 * s)
        lays.append(C.done(g))
        lays.append(label("ВХОД СО СТОРОНЫ ПРАВОЙ ЛАПЫ", C.seg(t, c_lapa + 0.6, c_lapa + 1.1), H * 0.5 + 110, 26, C.GREY_L, x=W * 0.80, track=0.3))
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ─────────────────────────── новый элемент: парад планет — точки сходятся в линию ───────────────────────────
def planety(k_al, t, cx=W * 0.5, cy=H * 0.5):
    """солнце и шесть планет на орбитах; по k_al планеты выстраиваются в одну линию"""
    if k_al <= 0:
        return None
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.smoother(C.clamp(k_al))
    d.ellipse([(cx - 22) * s, (cy - 22) * s, (cx + 22) * s, (cy + 22) * s], fill=(255, 236, 200, 255))
    glow = C.layer()
    ImageDraw.Draw(glow).ellipse([(cx - 60) * s, (cy - 60) * s, (cx + 60) * s, (cy + 60) * s], fill=(255, 220, 160, 90))
    rad = [90, 140, 195, 260, 340, 430]
    for i, r in enumerate(rad):
        d.ellipse([(cx - r) * s, (cy - r * 0.42) * s, (cx + r) * s, (cy + r * 0.42) * s], outline=(120, 122, 130, 110), width=max(1, s))
        a0 = 0.9 * i + t * (0.25 - 0.03 * i)
        ang = a0 * (1 - kk) + (-0.35) * kk
        x = cx + r * math.cos(ang)
        y = cy + r * 0.42 * math.sin(ang)
        pr = (7 + 2 * (i % 3)) * s
        d.ellipse([x * s - pr, y * s - pr, x * s + pr, y * s + pr], fill=(230, 230, 236, 255))
    if kk > 0.6:
        al = int(255 * (kk - 0.6) / 0.4)
        x1, y1 = cx + rad[-1] * 1.08 * math.cos(-0.35), cy + rad[-1] * 0.42 * 1.08 * math.sin(-0.35)
        d.line([(cx * s, cy * s), (x1 * s, y1 * s)], fill=C.RED + (al,), width=3 * s)
    return C.over(C.done(glow).filter(ImageFilter.GaussianBlur(10)), C.done(lay))


# ═════════════════════════ 65 · осень 2025 · дата · планеты · «в трансе» · портрет ═════════════════════════
@scene("65")
def s65(t, dur):
    c_data = cue("65", "Двадцатое марта")
    c_ravn = cue("65", "День весеннего")
    c_plan = cue("65", "планеты встанут")
    c_trans = cue("65", "увидел в трансе")

    def a_data(tt, d):
        img = hron("gl31", "giza_lyudi_1931.mp4", tt, 0.0, cap=CAP_GIZA31, push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.38, cap_k=C.seg(tt, 0.4, 1.0))
        lays = [label("ОСЕНЬ 2025 · У ИСТОРИИ ПОЯВЛЯЕТСЯ ДАТА", C.seg(tt, 0.2, 0.8), H * 0.22, 34, C.GREY_L, track=0.5),
                word("20 МАРТА 2026", C.seg(tt, c_data, c_data + 0.6), H * 0.50, 170, "head", C.WHITE, 0.06, rise=30),
                label("ДЕНЬ ВЕСЕННЕГО РАВНОДЕНСТВИЯ", C.seg(tt, c_ravn, c_ravn + 0.5), H * 0.50 + 80, 36, C.GREY_L, track=0.5)]
        return C.over(img, *lays).convert("RGB")

    def b_planety(tt, d):
        img = bg(58, (8, 8, 12), tt, d)
        lays = [planety(C.seg(tt, 0.2, 2.2), tt, cx=W * 0.5, cy=H * 0.46),
                label("ПИШУТ: ПЛАНЕТЫ ВСТАНУТ ОСОБЫМ ОБРАЗОМ, И ЗАЛ ОТКРОЕТСЯ", C.seg(tt, 0.4, 1.0), H * 0.88, 32, C.GREY_L, track=0.4)]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    def c_trans_f(tt, d):
        img = C.kb(k.wall(), tt / max(d, 0.1), 0.03, 0.5, 0.5)
        lays = [k.portret_in(C.seg(tt, 0.0, 1.0), tt, cx=W * 0.70, cy=H * 0.5, h=620),
                word("«ЭТО КЕЙСИ", C.seg(tt, 0.3, 0.8), H * 0.44, 72, "head", C.RED, 0.1, x=W * 0.30, rise=16, maxw=W * 0.42),
                word("УВИДЕЛ В ТРАНСЕ»", C.seg(tt, 0.5, 1.0), H * 0.54, 72, "head", C.RED, 0.1, x=W * 0.30, rise=16, maxw=W * 0.42),
                label("ТАК ПИШУТ · НОМЕРА ЧТЕНИЯ НЕ НАЗЫВАЮТ", C.seg(tt, 1.0, 1.5), H * 0.62, 28, C.GREY_L, x=W * 0.30, track=0.4)]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_data), (c_plan - 0.5, b_planety), (c_trans - 1.6, c_trans_f)], dur)
    return fin(fn(tt, d), t, dur, vig=0.3)


# ═════════════════════════ 66 · заголовки на разных языках ═════════════════════════
SHOTS66 = [("shot_tyla.png", "Tyla", "14 октября 2025"), ("shot_unian.png", "УНИАН", "19 октября 2025"),
           ("shot_life.png", "Life.ru", "20 октября 2025"), ("shot_rambler_cia.png", "Рамблер", "2026")]


@scene("66")
def s66(t, dur):
    c_des = cue("66", "по десяткам сайтов")
    u = C.smoother(C.clamp(t / max(dur, 0.1)))
    base = k.space_bg(t, dur)
    pitch, dist = 3.0, 2.9
    lays = [k.floor_layer(t, pitch, dist, -0.56, a=1.0)]
    shift = C.lerp(1.2, -1.2, u)
    for i, (name, title, sub) in enumerate(SHOTS66):
        kk = C.seg(t, 0.2 + i * 0.5, 0.9 + i * 0.5)
        if kk <= 0:
            continue
        ox = (i - 1.5) * 1.95 + shift
        lays.append(k.panel3d(k.shot_img(name, size=(1600, 900), top=0), t, yaw=8.0, pitch=pitch, dist=dist, title=title, sub=sub, a=C.clamp(kk * 2), ox=ox))
    lays.append(k.dust_layer(t, a=0.8))
    img = C.vignette(C.over(base, *lays).convert("RGB"), 0.3)
    lays2 = [word("ДАТА РАЗЛЕТАЕТСЯ ПО ДЕСЯТКАМ САЙТОВ", C.seg(t, c_des - 0.5, c_des + 0.1), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16),
             C.caption("снимки страниц", "октябрь 2025", "Tyla · УНИАН · Life.ru · Рамблер", k=C.seg(t, 1.0, 1.6))]
    return fin(C.over(img, *lays2), t, dur, vig=0.0)


# ═════════════════════════ 67 · документ ЦРУ · «храм под Сфинксом» ═════════════════════════
@scene("67")
def s67(t, dur):
    c_slova = cue("67", "стоят слова")
    km = C.seg(t, c_slova, c_slova + 0.8)
    img = k.panel_scene(k.cia_panel_img(km), t, dur, "ЦРУ · опись негативов", "форма 1952 · рассекречено 1999",
                        fly=(-26.0, 3.1, -8.0, 2.65), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    lays = [C.caption(*k.CAP_CIA, k=C.seg(t, 1.0, 1.6)),
            word("«ХРАМ ПОД СФИНКСОМ»", C.seg(t, c_slova + 0.6, c_slova + 1.2), H * 0.90, 64, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 68 · радар · второй Сфинкс ═════════════════════════
@scene("68")
def s68(t, dur):
    c_vt = cue("68", "второго Сфинкса")
    img = k.panel_scene(k.shot_img("shot_ao_sphinx.png", top=0), t, dur, "Ancient Origins", "«второй Сфинкс»",
                        fly=(10.0, 2.7, 6.0, 2.62), back=k.PAGE1, back_key="p1")
    lays = [pod("пишут", C.seg(t, 0.3, 0.8)), word("«ВТОРОЙ СФИНКС»", C.seg(t, c_vt - 0.3, c_vt + 0.3), H * 0.90, 64, "head", C.WHITE, 0.1, rise=16),
            C.caption("ancient-origins.net", "снимок страницы", "«будто бы нашёл радар»", k=C.seg(t, 0.8, 1.4))]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 69 · звезда Регул ═════════════════════════
@scene("69")
def s69(t, dur):
    c_reg = cue("69", "звезде Регул")
    c_lva = cue("69", "каменного льва")
    img = foto_kb("sphinx_loc_17964.jpg", t, dur, k.CAP_SPHINX, zoom=0.06, cx=0.55, cy=0.45, bw=True)
    img = C.fade(img, 0.45)
    kz = C.seg(t, c_reg, c_reg + 1.0)
    lays = [pod("пишут", C.seg(t, 0.3, 0.8))]
    if kz > 0:
        g = C.layer()
        dg = ImageDraw.Draw(g)
        s = SS
        x, y = W * 0.22, H * 0.28
        r = (6 + 4 * (0.5 + 0.5 * math.sin(t * 2.0))) * s * kz
        dg.ellipse([x * s - r, y * s - r, x * s + r, y * s + r], fill=C.WHITE + (255,))
        for rr in (22, 44):
            dg.ellipse([x * s - rr * s, y * s - rr * s, x * s + rr * s, y * s + rr * s], outline=C.WHITE + (int(90 * kz),), width=2 * s)
        # луч взгляда льва к звезде
        dg.line([(W * 0.62 * s, H * 0.46 * s), (x * s, y * s)], fill=C.RED + (int(140 * kz),), width=2 * s)
        lays.append(C.done(g))
        lays.append(label("РЕГУЛ", kz, y + 80, 34, C.GREY_L, x=x, track=0.6))
    lays.append(word("ЗВЕЗДА ПЕРЕД ВЗГЛЯДОМ КАМЕННОГО ЛЬВА", C.seg(t, c_lva - 0.8, c_lva - 0.2), H * 0.88, 56, "head", C.WHITE, 0.1, rise=16))
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 70 · календарь · 20 марта наступило · Сфинкс фоном ═════════════════════════
@scene("70")
def s70(t, dur):
    c_nast = cue("70", "наступило")
    img = hron("gv31", "giza_verblyudy_1931.mp4", t, 0.0, cap=CAP_GIZA31, push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.35, cap_k=C.seg(t, 0.3, 0.9))
    lays = [k.kalendar(C.seg(t, 0.1, 0.9), C.seg(t, 0.9, 1.9)),
            word("ДВАДЦАТОЕ МАРТА НАСТУПИЛО", C.seg(t, c_nast - 0.3, c_nast + 0.4), H * 0.92, 56, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 71 · соберём стену целиком ═════════════════════════
@scene("71")
def s71(t, dur):
    c_st = cue("71", "соберём всю стену")
    kw = C.seg(t, c_st - 0.5, c_st + 1.6)
    img = C.over(k.wall(), k.ghost_layer({n: 1.0 for n in range(1, 6)}, blur=4.0 - 3.0 * kw, tone=0.6 + 0.3 * kw, a=0.75 + 0.25 * kw)).convert("RGB")
    lays = [label("ЧТО БЫЛО ДАЛЬШЕ — КОГДА ДОЙДЁМ ДО ПРОВЕРКИ", C.seg(t, 0.2, 0.8), H * 0.12, 34, C.GREY_L, track=0.5),
            word("ВСЯ СТЕНА ЦЕЛИКОМ", C.seg(t, c_st, c_st + 0.6), H * 0.92, 56, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.35, fo=0.6)

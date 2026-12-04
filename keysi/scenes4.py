#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Эдгар Кейси 2027» — четвёртый отрезок: А9 (стена и пять шагов), КТО ОН, поворот; сцены 72–88."""
import math

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import k
import karta as K
import m
import vfx as V
from core import W, H, SS
from m import SCENES, scene, cue, pod, head, foto_kb, foto_bg, hron, siluet
from scenes import fin, bg, xfade, lerp_cy
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px

FULL = {n: 1.0 for n in range(1, 6)}


KENT = K.Okno(lon=(-95.0, -81.0), lat=(33.4, 40.4))     # Кентукки и соседи — для «фермы в Кентукки»
K.CITIES.update({"Иран": (53.7, 32.4), "Израиль": (34.85, 31.3), "Саудовская Аравия": (45.0, 24.0), "Хопкинсвилл": (-87.49, 36.87), "Нашвилл": (-86.78, 36.16), "Луисвилл": (-85.76, 38.25), "Персидский залив": (51.5, 26.5)})
CAP_PUTIN = ["Владимир Путин", "tatarstan.ru · CC BY 4.0"]


def _lines_layers(sid, lines, t):
    out = []
    for i, (txt, c_word, px, col) in enumerate(lines):
        c = cue(sid, c_word)
        out.append(word(txt, C.seg(t, c, c + 0.5), H * 0.90, px, "head", col, 0.1, rise=16) if i == len(lines) - 1 or t < cue(sid, lines[i + 1][1]) else None)
    return out


def _wall_step(sid, n, lines, visual):
    """шаг А9: стена с подсвеченной карточкой n и нитью, затем — живой кадр по теме шага (его слово 04.12: не одни слова)"""
    def s(t, dur):
        c_switch = cue(sid, lines[1][1]) - 0.6
        if t < c_switch:
            img = C.over(k.wall(), k.wall_cards(FULL, bright=n, names={n: C.seg(t, 0.3, 0.8)})).convert("RGB")
            order = [1, 2, 3, 5, 4]
            frac = (order.index(n) + 1) / 5.0
            lays = [k.thread_layer(frac * C.clamp(C.seg(t, 0.0, 0.6) + (1.0 if n > 1 else 0.0)) if n > 1 else frac * C.seg(t, 0.2, 1.0))]
        else:
            img = visual(t - c_switch, dur - c_switch, t)
            lays = []
        lays.append(label("ШАГ %s" % ("ПЕРВЫЙ", "ВТОРОЙ", "ТРЕТИЙ", "ЧЕТВЁРТЫЙ", "ПЯТЫЙ")[n - 1], C.seg(t, 0.1, 0.6), H * 0.10, 36, C.GREY_L, track=0.6))
        lays += _lines_layers(sid, lines, t)
        return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.35)
    return s


def v73(tt, d, t):
    """надежда из России: страница 3976-29, слово years подчёркнуто, шкала 1944 → 2027"""
    img = k.page_view(k.PAGE_R, 7.0, 1.7, [(7, "years", C.seg(tt, 0.3, 0.9))], key="pr")
    img = C.fade(img, 0.75)
    return C.over(img, C.caption(*k.CAP_R29, k=C.seg(tt, 0.4, 1.0)),
                  k.shkala(C.seg(tt, 0.6, 1.8), [(0.10, "1944"), (0.86, "2027")], empty_from=0.14, y=H * 0.30)).convert("RGB")


def v74(tt, d, t):
    """лидер с юга Сибири: карта, свет уходит за Урал, силуэт со знаком вопроса, Москва — январь"""
    base = k.map_base(k.RUS, "Russia", key="rus")
    xm, _ = k.RUS.xy(*K.CITIES["Москва"])
    xs, ys = k.RUS.xy(*K.CITIES["Юг Сибири"])
    img = k.light_sweep(base, tt, xm, xs, C.seg(tt, 0.3, d - 0.5), dark=0.6)
    img = C.kb(img, tt / max(d, 0.1), 0.05, 0.55, 0.5)
    lays = [K.city_layer(["Москва", "Новосибирск"], C.seg(tt, 0.2, 0.7), okno=k.RUS, px=30), k.pulse(k.RUS, "Юг Сибири", tt, C.seg(tt, 0.8, 1.4)),
            siluet(C.seg(tt, 1.0, 1.8), xs, ys - 150, h=320, faceless=True), label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)]
    return C.over(img, *[l for l in lays if l is not None]).convert("RGB")


def v75(tt, d, t):
    """война за ресурсы: карта СЕГОДНЯШНИХ войн (его слово 04.12) — Иран, Израиль, Саудовская Аравия, залив; Ливия/Сирия из слов диктора — тонким контуром"""
    base = k.map_base(k.BV, "Iran", key="bv_iran", light=2.0)
    img = C.kb(base, tt / max(d, 0.1), 0.05, 0.55, 0.5)
    lays = [k.country_layer(k.BV, ["Libya", "Syria"], C.seg(tt, 0.1, 0.7), color=C.GREY_L, fill_a=22, key="bv_dim"),
            k.country_layer(k.BV, ["Iran"], C.seg(tt, 0.4, 1.0), key="bv"), k.country_layer(k.BV, ["Israel"], C.seg(tt, 0.7, 1.3), key="bv"),
            k.country_layer(k.BV, ["Saudi Arabia"], C.seg(tt, 1.0, 1.6), key="bv"),
            k.pulse(k.BV, "Персидский залив", tt, C.seg(tt, 1.2, 1.8)),
            K.city_layer(["Иран", "Израиль", "Саудовская Аравия", "Персидский залив"], C.seg(tt, 1.0, 1.6), okno=k.BV, px=30, side={"Израиль": "l"}),
            label("СЕГОДНЯШНИЕ ВОЙНЫ · ИРАН · ИЗРАИЛЬ · ЗАЛИВ", C.seg(tt, 1.6, 2.1), H * 0.16, 30, C.GREY_L, track=0.5),
            label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)]
    return C.over(img, *[l for l in lays if l is not None]).convert("RGB")


def v76(tt, d, t):
    """дух народа при смене власти: танки 1991 и портрет Путина к словам «после Путина»"""
    img = foto_kb("tanki_1991_bely_dom.jpg", tt, d, ("Москва · август 1991", "танки у Белого дома", "фото Ole Husby · CC BY-SA 2.0"), zoom=0.08, cx=0.5, cy=0.5, bw=True)
    c_p = cue("76", "после Путина")
    pt = V.portret("putin.jpg", 380, 480, CAP_PUTIN, bw=True, cy_crop=0.15)
    return C.over(img, V.portret_layer(pt, W * 0.80, H * 0.44, C.seg(t, c_p - 0.5, c_p + 0.3), ang=2.0)).convert("RGB")


def v77(tt, d, t):
    """зал записей: Сфинкс, дата перечёркнута и переносится"""
    img = foto_kb("sphinx_front_single.jpg", tt, d, k.CAP_SPHINX, zoom=0.07, cx=0.5, cy=0.45, bw=True, k_grade=0.6)
    img = C.fade(img, 0.8)
    c_per = cue("77", "Их переносят")
    k1 = C.seg(t, c_per - 0.2, c_per + 0.5)
    lays = [word("20 МАРТА 2026", C.seg(tt, 0.2, 0.7), H * 0.44, 110, "head", C.GREY_L, 0.06, rise=20),
            red_line(k1, W / 2 - 420, W / 2 + 420, H * 0.44 - 36, 9),
            word("→ 2027", C.seg(t, c_per + 0.3, c_per + 0.8), H * 0.60, 110, "head", C.RED, 0.06, rise=20)]
    return C.over(img, *[l for l in lays if l is not None]).convert("RGB")


# ═════════════════════════ 72 · А9 · титр 2027 · стена целиком · пять шагов ═════════════════════════
@scene("72")
def s72(t, dur):
    c_pyat = cue("72", "Пять шагов")
    ks = {n: C.seg(t, 0.2 + (n - 1) * 0.25, 0.9 + (n - 1) * 0.25) for n in range(1, 6)}
    img = C.over(k.wall(), k.wall_cards(ks, names={n: C.seg(t, 1.6 + (n - 1) * 0.15, 2.1 + (n - 1) * 0.15) for n in range(1, 6)})).convert("RGB")
    lays = list(head("2027", C.seg(t, 0.1, 0.7))) + [k.thread_layer(C.seg(t, 1.2, 3.4)),
            word("ПЯТЬ ШАГОВ", C.seg(t, c_pyat, c_pyat + 0.5), H * 0.90, 64, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.35)


SCENES["73"] = _wall_step("73", 1, [("НАДЕЖДА ИЗ РОССИИ", "Надежда из России", 64, C.WHITE), ("СРОКА НЕТ — ПОДХОДИТ ЛЮБОЙ", "подходит любой", 56, C.WHITE),
                                     ("2027 — ГОД, КОГДА ГОДЫ ИСТЕКАЮТ", "двадцать седьмой называют", 56, C.RED)], v73)
SCENES["74"] = _wall_step("74", 2, [("ЛИДЕР С ЮГА СИБИРИ", "Лидер с юга", 64, C.WHITE), ("ВЛАСТЬ В КРЕМЛЕ МЕНЯЕТСЯ В ЯНВАРЕ", "меняется в январе", 52, C.WHITE),
                                     ("СТАРОЕ УХОДИТ — НОВОЕ ПРИХОДИТ ИЗ-ЗА УРАЛА", "старое уходит", 52, C.RED)], v74)
SCENES["75"] = _wall_step("75", 3, [("ВОЙНА ЗА РЕСУРСЫ", "Война за ресурсы", 64, C.WHITE), ("ЛИВИЯ · СИРИЯ · ПЕРСИДСКИЙ ЗАЛИВ", "Ливия, Сирия", 52, C.WHITE),
                                     ("ПОЛУЧАЕТСЯ: НАЧАЛОСЬ", "началось", 60, C.RED)], v75)
SCENES["76"] = _wall_step("76", 4, [("ДУХ НАРОДА СОХРАНИТСЯ", "Дух народа", 64, C.WHITE), ("ВОПРОС, КОТОРЫЙ ЗАДАЮТ ВСЁ ЧАЩЕ", "который задают", 52, C.WHITE),
                                     ("ВЛАСТЬ СМЕНИТСЯ — РОССИЯ ОСТАНЕТСЯ", "власть сменится", 56, C.RED)], v76)
SCENES["77"] = _wall_step("77", 5, [("ЗАЛ ЗАПИСЕЙ · ДАТА ПРОШЛА", "Зал записей", 64, C.WHITE), ("ДАТЫ В ТАКИХ ИСТОРИЯХ НЕ УМИРАЮТ — ИХ ПЕРЕНОСЯТ", "Их переносят", 48, C.WHITE),
                                     ("НЕ 2026 — ЗНАЧИТ, 2027", "значит, двадцать седьмой", 60, C.RED)], v77)


# ═════════════════════════ 78 · нить замыкается · 2027 в центре ═════════════════════════
@scene("78")
def s78(t, dur):
    c_nad = cue("78", "Надежда мира")
    c_lid = cue("78", "Новый лидер")
    c_voy = cue("78", "Большая война")
    c_sm = cue("78", "Смена власти")
    c_sf = cue("78", "Тайна под Сфинксом")
    c_toch = cue("78", "в одной точке")
    names = {1: C.seg(t, c_nad, c_nad + 0.4), 2: C.seg(t, c_lid, c_lid + 0.4), 3: C.seg(t, c_voy, c_voy + 0.4), 4: C.seg(t, c_sm, c_sm + 0.4), 5: C.seg(t, c_sf, c_sf + 0.4)}
    img = C.over(k.wall(), k.wall_cards(FULL, names=names, tone=0.7)).convert("RGB")
    kz = C.seg(t, 0.0, 2.0)
    k27 = C.seg(t, c_toch - 0.4, c_toch + 0.6)
    lays = [k.thread_layer(kz), label("ПЯТЬ КАРТОЧЕК · ОДНА НИТЬ", C.seg(t, 0.3, 0.8), H * 0.10, 36, C.GREY_L, track=0.6)]
    if k27 > 0:
        lays.append(V.cifry(k27, t, px=300, text="2027", glow=1.0 if k27 >= 1 else 0.6 * k27))
    return fin(C.over(img, *lays), t, dur, vig=0.35)


# ═════════════════════════ 79 · так это приложили · кто он такой ═════════════════════════
@scene("79")
def s79(t, dur):
    c_tak = cue("79", "Так ли он это сказал")
    c_kto = cue("79", "кто он такой")
    img = C.over(k.wall(), k.wall_cards(FULL, tone=0.5), V.cifry(1.0, t, px=300, text="2027", a=0.5 * (1 - C.seg(t, c_tak, c_tak + 0.8)), glow=0.5)).convert("RGB")
    img = C.fade(img, 1 - 0.6 * C.seg(t, c_kto - 0.3, c_kto + 0.5))
    lays = [word("ТАК ЭТО ПРИЛОЖИЛИ", C.seg(t, 0.1, 0.7), H * 0.90, 64, "head", C.WHITE, 0.1, rise=16) if t < c_tak else None,
            word("ТАК ЛИ ОН ЭТО СКАЗАЛ — СЕЙЧАС ПРОВЕРИМ", C.seg(t, c_tak, c_tak + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16) if t < c_kto else None,
            word("КТО ОН ТАКОЙ", C.seg(t, c_kto, c_kto + 0.6), H * 0.5 + 60, 150, "head", C.WHITE, 0.08, rise=26)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.35, fo=0.5)


# ═════════════════════════ 80 · КТО ОН · полоса NYT · портрет въезжает ═════════════════════════
NYT_BOX = (0, 0, 7792, 4383)       # верх полосы: заголовок, подзаголовок, рисунки
HK_BOX = (1750, 200, 3950, 1440)   # колонка VOICE RESTORED с подзаголовком


@scene("80")
def s80(t, dur):
    c_nyt = cue("80", "«Нью-Йорк Таймс»")
    c_zag = cue("80", "Заголовок")
    img = k.panel_scene(k.scan_panel("nyt_1910_sm11.png", NYT_BOX), t, dur, "The New York Times", "9 октября 1910",
                        fly=(26.0, 3.2, 8.0, 2.7), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    kp = C.seg(t, c_nyt + 0.4, c_nyt + 2.0)
    lays = [k.portret_in(kp, t, cx=W * 0.76, cy=H * 0.52, h=600),
            m.shtamp("АРХИВ", C.seg(t, c_nyt + 2.2, c_nyt + 2.7), W * 0.76 + 160, H * 0.52 + 300, angle=-12.0, px=60),
            C.caption(*k.CAP_NYT, k=C.seg(t, 1.0, 1.6)),
            word("НЕГРАМОТНЫЙ ЧЕЛОВЕК ПОД ГИПНОЗОМ СТАНОВИТСЯ ВРАЧОМ", C.seg(t, c_zag + 0.3, c_zag + 0.9), H * 0.92, 44, "head", C.WHITE, 0.1, rise=14)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 81 · родился 1877 · Кентукки · теряет голос ═════════════════════════
@scene("81")
def s81(t, dur):
    c_rod = cue("81", "Родился")
    c_kl = cue("81", "Девять классов")
    c_gol = cue("81", "теряет голос")
    c_sh = cue("81", "только шёпотом")
    base = k.map_base(KENT, "United States of America", key="kent", light=2.0)
    img = C.fade(C.kb(base, t / max(dur, 1), 0.06, 0.5, 0.5), 0.9)
    kh = C.seg(t, c_rod + 0.3, c_rod + 0.9)
    lays = [k.country_layer(KENT, ["United States of America"], 0.0, key="kent"), k.pulse(KENT, "Хопкинсвилл", t, kh),
            K.city_layer(["Хопкинсвилл"], kh, okno=KENT, px=32, side={"Хопкинсвилл": "t"}, color=C.RED),
            label("КЕНТУККИ · КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4),
            k.portret_in(1.0, t, cx=W * 0.30, cy=H * 0.5, h=720),
            word("ЭДГАР КЕЙСИ", C.seg(t, 0.1, 0.7), H * 0.30, 96, "head", C.WHITE, 0.1, x=W * 0.68, rise=20),
            label("1877 · ФЕРМА В КЕНТУККИ", C.seg(t, c_rod, c_rod + 0.5), H * 0.30 + 70, 36, C.GREY_L, x=W * 0.68, track=0.5),
            label("ДЕВЯТЬ КЛАССОВ ШКОЛЫ", C.seg(t, c_kl, c_kl + 0.5), H * 0.30 + 130, 36, C.GREY_L, x=W * 0.68, track=0.5),
            word("В 23 ГОДА ТЕРЯЕТ ГОЛОС", C.seg(t, c_gol, c_gol + 0.5), H * 0.62, 64, "head", C.WHITE, 0.1, x=W * 0.68, rise=16),
            label("ГОВОРИТ ТОЛЬКО ШЁПОТОМ", C.seg(t, c_sh, c_sh + 0.5), H * 0.62 + 60, 34, C.GREY_L, x=W * 0.68, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 82 · Hopkinsville Kentuckian · VOICE RESTORED ═════════════════════════
@scene("82")
def s82(t, dur):
    c_gaz = cue("82", "Местная газета")
    c_ver = cue("82", "«Голос вернулся»")
    c_gip = cue("82", "под гипнозом")
    c_diag = cue("82", "ставить диагнозы")
    img = k.panel_scene(k.scan_panel("hopkinsville_1901_p8.png", HK_BOX), t, dur, "Hopkinsville Kentuckian", "12 февраля 1901",
                        fly=(-24.0, 3.1, -7.0, 2.65), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    lays = [C.caption(*k.CAP_HK, k=C.seg(t, 1.0, 1.6)),
            word("«ГОЛОС ВЕРНУЛСЯ»", C.seg(t, c_ver, c_ver + 0.5), H * 0.92, 60, "head", C.WHITE, 0.1, rise=16) if t < c_diag else None,
            label("ВЕРНУЛ ЕГО ПОД ГИПНОЗОМ", C.seg(t, c_gip, c_gip + 0.5), H * 0.12, 34, C.GREY_L, track=0.5),
            word("И НАЧАЛ СТАВИТЬ ДИАГНОЗЫ ДРУГИМ", C.seg(t, c_diag, c_diag + 0.5), H * 0.92, 52, "head", C.WHITE, 0.1, rise=16) if t >= c_diag else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.0)


# ═════════════════════════ 83 · сорок лет работы · Гладис Дэвис · 9 из 10 ═════════════════════════
@scene("83")
def s83(t, dur):
    c_sor = cue("83", "сорок лет")
    c_pis = cue("83", "Письмо от незнакомого")
    c_gl = cue("83", "Гладис Дэвис")
    c_9 = cue("83", "Девять из десяти")
    c_ne = cue("83", "Не о политике")
    img = C.kb(k.wall(), t / max(dur, 1), 0.04, 0.5, 0.45)
    n = int(C.lerp(0, 12, C.clamp((t - c_sor + 0.3) / 4.0)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rng = np.random.default_rng(5)
    card = k.page_card_img(k.PAGE1, (300, 380), key="p1")
    for i in range(n):
        x = 300 + (i % 6) * 270 + rng.integers(-20, 20)
        y = 330 + (i // 6) * 430 + rng.integers(-15, 15)
        lay.alpha_composite(V.card_layer(card, x, y, scale=1.0, rot=float(rng.uniform(-4, 4)), a=1.0, shadow=True))
    img = C.over(img, lay).convert("RGB")
    lays = [word("СОРОК ЛЕТ ОДНОЙ И ТОЙ ЖЕ РАБОТЫ", C.seg(t, c_sor, c_sor + 0.5), H * 0.10, 44, "head", C.WHITE, 0.1, rise=14),
            label("КУШЕТКА · ЗАКРЫТЫЕ ГЛАЗА · ТОЛЬКО ИМЯ И АДРЕС", C.seg(t, c_pis, c_pis + 0.6), H * 0.10 + 56, 30, C.GREY_L, track=0.4),
            label("С 1923 ГОДА КАЖДОЕ СЛОВО ЗАПИСЫВАЕТ ГЛАДИС ДЭВИС", C.seg(t, c_gl, c_gl + 0.6), H * 0.10 + 96, 30, C.GREY_L, track=0.4)]
    k9 = C.seg(t, c_9, c_9 + 1.0)
    if k9 > 0:
        band = C.layer()
        ImageDraw.Draw(band).rectangle([0, int(H * 0.78) * SS, W * SS, H * SS], fill=(8, 8, 10, int(200 * C.smoother(k9))))
        lays.append(C.done(band))
        lays.append(word("9 ИЗ 10 — О БОЛЕЗНЯХ И О ПРОШЛЫХ ЖИЗНЯХ", k9, H * 0.90, 56, "head", C.WHITE, 0.1, rise=16) if t < c_ne else None)
        lays.append(word("НЕ О ПОЛИТИКЕ", C.seg(t, c_ne, c_ne + 0.5), H * 0.90, 72, "head", C.RED, 0.1, rise=16) if t >= c_ne else None)
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.35)


# ═════════════════════════ 84 · кривая звука · строки 442-2 · «Вот как это звучало» ═════════════════════════
def _zvuk_frame(t, env_t, marks):
    img = k.page_view(k.R442_PAGE, 8.0, 1.5, marks, key="p442", light=0.7)
    band = C.layer()
    ImageDraw.Draw(band).rectangle([0, 0, W * SS, int(H * 0.40) * SS], fill=(8, 8, 10, 215))
    img = C.over(img, C.done(band)).convert("RGB")
    cur = k.krivaya(env_t, k.VOICE_AT, 16.0, y=H * 0.21, h=110, window=8.0)
    return C.over(img, cur, C.caption(*k.CAP_442, k=1.0)).convert("RGB")


@scene("84")
def s84(t, dur):
    img = _zvuk_frame(t, -1.0, [])
    lays = [word("ВОТ КАК ЭТО ЗВУЧАЛО", C.seg(t, 0.8, 1.4), H * 0.92, 56, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.0, fi=0.5)


# ═════════════════════════ 85 · ОЛЬГА · перевод под голос Кейси ═════════════════════════
@scene("85")
def s85(t, dur):
    marks = [(7, "just what the body will absorb, see?", C.seg(t, 0.4, 1.6))]
    img = _zvuk_frame(t, t, marks)
    lays = [label("ПЕРЕВОД — ОЛЬГА", C.seg(t, 2.0, 2.5), H * 0.92, 30, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 86 · «See?» · рецепт растирки · 3 января 1945 ═════════════════════════
@scene("86")
def s86(t, dur):
    c_rec = cue("86", "Рецепт растирки")
    c_ar = cue("86", "дважды арестовывали")
    c_um = cue("86", "Он умер")
    img = _zvuk_frame(t, 6.5 + t, [(7, "see?", C.seg(t, 0.0, 0.4))])
    img = C.fade(img, 1 - 0.5 * C.seg(t, c_ar - 0.3, c_ar + 0.5))
    lays = [word("SEE?", C.seg(t, 0.0, 0.5) * (1 - C.seg(t, c_rec, c_rec + 0.4)), H * 0.62, 120, "head", C.WHITE, 0.1, rise=20),
            word("РЕЦЕПТ РАСТИРКИ", C.seg(t, c_rec, c_rec + 0.5), H * 0.62, 90, "head", C.WHITE, 0.1, rise=20) if t < c_ar else None,
            word("ДВАЖДЫ АРЕСТОВЫВАЛИ: ЗА ГАДАНИЕ И ЗА ЛЕЧЕНИЕ БЕЗ ДИПЛОМА", C.seg(t, c_ar, c_ar + 0.6), H * 0.62, 48, "head", C.WHITE, 0.1, rise=16) if c_ar <= t < c_um else None,
            word("3 ЯНВАРЯ 1945", C.seg(t, c_um, c_um + 0.6), H * 0.62, 110, "head", C.WHITE, 0.08, rise=20) if t >= c_um else None,
            k.portret_center(C.seg(t, c_um - 0.2, c_um + 0.6), t, cx=W * 0.84, cy=H * 0.66, h=320, a=0.95, who="nyt")]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.0, fo=0.6)


# ═════════════════════════ 87 · ТЕПЕРЬ ПРОВЕРИМ · архив · «вот что нашлось» ═════════════════════════
@scene("87")
def s87(t, dur):
    c_arh = cue("87", "Он оставил архив")
    c_14 = cue("87", "Четырнадцать тысяч")
    c_sv = cue("87", "можно сверить")
    c_nash = cue("87", "вот что нашлось")
    img = C.over(k.wall(), k.wall_cards(FULL, tone=0.7)).convert("RGB")
    lays = list(head("ТЕПЕРЬ ПРОВЕРИМ", C.seg(t, 0.1, 0.7))) + [
        label("ОН НЕ ОСТАВИЛ КНИГ — ОН ОСТАВИЛ АРХИВ", C.seg(t, c_arh, c_arh + 0.5), H * 0.90, 34, C.GREY_L, track=0.5) if t < c_14 else None]
    k14 = C.seg(t, c_14, c_14 + 1.2)
    if k14 > 0:
        lays.append(k.schet(14000, k14, label_top="страниц с номерами и датами", cx=W / 2, cy=H * 0.5, px=220) if t < c_sv else None)
    lays.append(word("КАЖДУЮ КАРТОЧКУ МОЖНО СВЕРИТЬ", C.seg(t, c_sv, c_sv + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16) if c_sv <= t < c_nash else None)
    lays.append(word("ВОТ ЧТО НАШЛОСЬ", C.seg(t, c_nash, c_nash + 0.5), H * 0.90, 72, "head", C.RED, 0.1, rise=16) if t >= c_nash else None)
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.35, fo=0.6)


# ═════════════════════════ 88 · ТИТР · ЧАСТЬ ВТОРАЯ. ПРОВЕРКА ═════════════════════════
@scene("88")
def s88(t, dur):
    return C.act_title("II", "Часть вторая. Проверка", t, dur)

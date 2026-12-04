#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Эдгар Кейси 2027» — второй отрезок: блоки А2–А5, сцены 19–45.

Новое по сравнению с первым отрезком: экран-контейнер в пространстве (косая рамка из «Животных», доведённая) — для страниц
других чтений (3976-10, 3976-8, 3976-26), страницы пересказа и отчёта RAND; карты (Россия, Европа, Ближний Восток) кодом,
подписи «карта условна»; слабые (мелкие) фото — только отпечатком, не на весь кадр.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import k
import karta as K
import vfx as V
from core import W, H, SS
from m import SCENES, scene, cue, pod, head, foto_kb, foto_bg, hron, siluet
from scenes import fin, bg, xfade, lerp_cy
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px

MOSK = K.Okno(lon=(28.0, 48.0), lat=(50.5, 61.0))   # Москва и округа — для храма Христа Спасителя


# ═════════════════════════ 19 · А2 · титр · карточка №2 · Депрессия ═════════════════════════
@scene("19")
def s19(t, dur):
    c_amer = cue("19", "Америка на дне")
    c_sup = cue("19", "Очереди за бесплатным")
    c_bank = cue("19", "Банки закрываются")
    c_kush = cue("19", "У кушетки")

    def a_wall(tt, d):
        img = C.over(k.wall(), k.ghost_layer({n: 1.0 for n in range(3, 6)}, blur=4.0, tone=0.6, a=0.75)).convert("RGB")
        img = k.card_on_wall(img, 1, 1.0, k.page_card_img(k.PAGE1, key="p1"))
        img = k.card_on_wall(img, 2, C.seg(tt, 0.2, 1.0), k.page_card_img(k.R10_PAGE, key="p10f"), "чтение 3976-10 · 8 февраля 1932", C.seg(tt, 0.9, 1.4))
        return C.over(img, *head("ФЕВРАЛЬ ТРИДЦАТЬ ВТОРОГО", C.seg(tt, 0.1, 0.7))).convert("RGB")

    def b_soup(tt, d):
        # хроника: очередь безработных (Национальный архив США) — вместо фото
        return hron("d_och", "depressiya_ochered.mp4", tt, 0.0, cap=k.CAP_OCHERED, push=0.03, hand=2.0, k_grade=0.8, bw=1.0)

    def c_bank_f(tt, d):
        return foto_kb("bank_run_1931.jpg", tt, d, k.CAP_BANK, zoom=0.10, cy=0.4, bw=True)

    def d_bread(tt, d):
        img = hron("d_och2", "depressiya_ochered2.mp4", tt, 0.0, cap=k.CAP_OCHERED2, push=0.03, hand=2.0, k_grade=0.8, bw=1.0)
        img = C.over(img, label("ЧТО БУДЕТ С ДЕНЬГАМИ · ЧТО БУДЕТ С МИРОМ", C.seg(tt, c_kush - c_bank + 2.0, c_kush - c_bank + 2.6), H * 0.12, 32, C.GREY_L, track=0.4)).convert("RGB")
        return img

    fn, tt, d = shots(t, [(0.0, a_wall), (c_sup, b_soup), (c_bank, c_bank_f), (c_kush + 1.2, d_bread)], dur)
    return fin(fn(tt, d), t, dur, vig=0.3)


# ═════════════════════════ 20 · контейнер · страница 3976-10 (дебют косой рамки) ═════════════════════════
@scene("20")
def s20(t, dur):
    c_strane = cue("20", "И о стране")
    marks = [(12, "(Q) What should be the attitude of so-called capitalist", C.seg(t, 0.8, 1.4)),
             (13, "nations toward Russia?", C.seg(t, c_strane, c_strane + 0.6))]
    img = k.page_panel(k.R10_PAGE, 9.0, 1.45, t, dur, marks=marks, key="p10f", title="чтение 3976-10", sub="8 февраля 1932",
                       fly=(30.0, 3.3, 10.0, 2.6), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    return fin(C.over(img, C.caption(*k.CAP_R10, k=C.seg(t, 1.2, 1.8))), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 21 · «On Russia's religious development will come the greater hope of the world» ═════════════════════════
@scene("21")
def s21(t, dur):
    c_rel = cue("21", "религиозного развития")
    c_otv = cue("21", "Ответ, которого")
    marks = [(14, "(A) On Russia's religious development will come the greater", C.seg(t, c_otv + 0.3, c_otv + 1.0)),
             (15, "hope of the world.", C.seg(t, c_rel, c_rel + 0.5))]
    img = k.page_panel(k.R10_PAGE, 13.5, 1.6, t, dur, marks=marks, key="p10f", title="чтение 3976-10", sub="8 февраля 1932",
                       fly=(-10.0, 2.6, -7.0, 2.45), back=k.PAGE1, back_key="p1")
    return fin(C.over(img, C.caption(*k.CAP_R10, k=1.0)), t, dur, vig=0.0)


# ═════════════════════════ 22 · РЕЛИГИОЗНОГО · храм Христа Спасителя ═════════════════════════
@scene("22")
def s22(t, dur):
    c_rel = cue("22", "Религиозного")
    c_mos = cue("22", "в Москве взорвали")

    def a_word(tt, d):
        img = black()
        return C.over(img, word("РЕЛИГИОЗНОГО", C.seg(tt, 0.0, 0.6), H * 0.5 + 50, 150, "head", C.WHITE, 0.08, rise=30)).convert("RGB")

    def b_hhs(tt, d):
        # снимки 1931 года существуют только мелкие (800 px) — поэтому карта Москвы с кольцом, снимки карточками (правило: место = карта)
        base = k.map_base(MOSK, "Russia", key="mosk", light=2.0)
        img = C.kb(base, tt / max(d, 0.1), 0.06, 0.5, 0.5)
        kp = C.seg(tt, 0.1, 0.7)
        lays = [k.pulse(MOSK, "Москва", tt, kp), K.city_layer(["Москва"], kp, okno=MOSK, px=34, side={"Москва": "r"}, color=C.RED),
                k.foto_card("hhs_destruction_1931.jpg", C.seg(tt, 0.4, 1.2), tt, cx=W * 0.24, cy=H * 0.46, w=520, cap="храм Христа Спасителя · 1931", rot=-2.0),
                k.foto_card("hhs_explosion_1931.jpg", C.seg(tt, 1.0, 1.8), tt, cx=W * 0.77, cy=H * 0.44, w=600, cap="взрыв храма · 5 декабря 1931", rot=2.0),
                C.caption(*k.CAP_HHS, k=C.seg(tt, 1.4, 2.0)),
                word("МОСКВА · ДЕКАБРЬ 1931", C.seg(tt, 0.2, 0.8), H * 0.88, 60, "head", C.WHITE, 0.1, rise=16),
                label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_word), (c_mos - 1.2, b_hhs)], dur)
    return fin(fn(tt, d), t, dur, vig=0.3)


# ═════════════════════════ 23 · «closer in its relationships… fare the better» ═════════════════════════
@scene("23")
def s23(t, dur):
    c_bl = cue("23", "ближе к России")
    c_leg = cue("23", "легче других")
    marks = [(16, "closer in its relationships, may fare the better in the", C.seg(t, c_bl, c_bl + 0.7)),
             (17, "gradual changes and final settlement", C.seg(t, c_leg, c_leg + 0.6))]
    img = k.page_panel(k.R10_PAGE, 15.5, 1.6, t, dur, marks=marks, key="p10f", title="чтение 3976-10", sub="8 февраля 1932",
                       fly=(7.0, 2.45, 5.0, 2.4), back=k.PAGE1, back_key="p1")
    return fin(C.over(img, C.caption(*k.CAP_R10, k=1.0)), t, dur, vig=0.0)


# ═════════════════════════ 24 · сырьё · умение · снова рядом ═════════════════════════
@scene("24")
def s24(t, dur):
    c_syr = cue("24", "По сырью")
    c_um = cue("24", "По умению")
    c_ryad = cue("24", "Снова рядом")
    marks = [(20, "Russia surpasses all", C.seg(t, c_syr, c_syr + 0.6)),
             (21, "other nations.", C.seg(t, c_syr + 0.4, c_syr + 0.8)),
             (22, "those in the United States are the farthest ahead.", C.seg(t, c_um, c_um + 0.7))]
    img = k.page_panel(k.R10_PAGE, 20.5, 1.6, t, dur, marks=marks, key="p10f", title="чтение 3976-10", sub="8 февраля 1932",
                       fly=(-5.0, 2.4, -3.0, 2.35), back=k.PAGE1, back_key="p1")
    lays = [C.caption(*k.CAP_R10, k=1.0), label("СНОВА ТЕ ЖЕ ДВОЕ · СНОВА РЯДОМ", C.seg(t, c_ryad, c_ryad + 0.5), H * 0.10, 34, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 25 · 1932 · одним словом ═════════════════════════
@scene("25")
def s25(t, dur):
    c_odn = cue("25", "Одним словом")
    # хроника 1932 года приглушённым фоном: флот США идёт на манёвры (Universal Newsreel)
    img = hron("arm32", "armada_1932.mp4", t, 0.0, cap=k.CAP_ARMADA, push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.42, cap_k=C.seg(t, 0.6, 1.2))
    lays = [word("1932", C.seg(t, 0.1, 0.8), H * 0.5 + 70, 230, "head", C.WHITE, 0.05, rise=20),
            label("ЕЩЁ РАЗ О РОССИИ", C.seg(t, 0.8, 1.3), H * 0.5 + 150, 34, C.GREY_L, track=0.5),
            word("ОДНИМ СЛОВОМ", C.seg(t, c_odn, c_odn + 0.5), H * 0.5 + 250, 64, "head", C.RED, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 26 · А3 · ЗАНОЗА · карта Европы ═════════════════════════
@scene("26")
def s26(t, dur):
    c_dom = cue("26", "Европа похожа")
    c_nar = cue("26", "рождается заново")
    c_zan = cue("26", "стал занозой")
    c_vl = cue("26", "Тех, что держат власть")
    base = k.map_base(k.EUR, "Russia", key="eur")
    img = C.kb(base, t / max(dur, 1), 0.06, 0.62, 0.45)
    kz = C.seg(t, c_nar, c_nar + 1.2)
    lays = list(head("ЗАНОЗА", C.seg(t, 0.1, 0.7)))
    lays.append(K.date_tag("1932", C.seg(t, 0.2, 0.7), sub="карта условна · границы современные"))
    lays.append(word("ДОМ, В КОТОРОМ ВСЁ ПЕРЕЛОМАНО", C.seg(t, c_dom + 0.6, c_dom + 1.2) * (1 - C.seg(t, c_zan - 0.3, c_zan)), H * 0.86, 52, "head", C.WHITE, 0.1, rise=16))
    if kz > 0:
        lays.append(k.pulse(k.EUR, "Москва", t, kz))
    lays.append(word("ЗАНОЗА", C.seg(t, c_zan, c_zan + 0.5), H * 0.86, 90, "head", C.RED, 0.1, rise=20) if t >= c_zan else None)
    lays.append(label("ТЕ, ЧТО ДЕРЖАТ ВЛАСТЬ · ТЕ, ЧТО ДЕРЖАТ ДЕНЬГИ", C.seg(t, c_vl, c_vl + 0.6), H * 0.86 + 60, 30, C.GREY_L, track=0.4))
    out = C.over(img, *[l for l in lays if l is not None]).convert("RGB")
    return fin(out, t, dur, vig=0.3)


# ═════════════════════════ 27 · контейнер 3976-8 · «What is the name of that nation referred to?» ═════════════════════════
@scene("27")
def s27(t, dur):
    c_q = cue("27", "что это за народ")
    marks = [(8, "(A) Europe is as a house broken up.", C.seg(t, 0.4, 1.0)),
             (12, "experience of being born again, and is the thorn in the flesh", C.seg(t, 0.9, 1.5)),
             (16, "(Q) What is the name of that nation referred to?", C.seg(t, c_q, c_q + 0.7))]
    img = k.page_panel(k.R8_PAGE, 12.0, 1.5, t, dur, marks=marks, key="p8", title="чтение 3976-8", sub="15 января 1932",
                       fly=(28.0, 3.2, 9.0, 2.55), k_in=C.seg(t, 0.0, 0.6), back=k.R10_PAGE, back_key="p10f")
    return fin(C.over(img, C.caption(*k.CAP_R8, k=C.seg(t, 1.0, 1.6))), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 28 · ОЛЬГА · «Россия!» на чёрном ═════════════════════════
@scene("28")
def s28(t, dur):
    img = black()
    return fin(C.over(img, word("РОССИЯ!", C.seg(t, 0.9, 1.3), H * 0.5 + 80, 240, "head", C.WHITE, 0.06, rise=30)), t, dur, vig=0.0)


# ═════════════════════════ 29 · «Russia!» в стенограмме · запомните слово и вопрос ═════════════════════════
@scene("29")
def s29(t, dur):
    c_zn = cue("29", "С восклицательным")
    c_zap = cue("29", "Запомните")
    c_fam = cue("29", "припишут фамилию")
    marks = [(17, "(A) Russia!", C.seg(t, 0.3, 0.9)), (16, "(Q) What is the name of that nation referred to?", C.seg(t, c_zap, c_zap + 0.6))]
    img = k.page_panel(k.R8_PAGE, 16.5, 2.0, t, dur, marks=marks, key="p8", title="чтение 3976-8", sub="15 января 1932",
                       fly=(-9.0, 2.55, -4.0, 2.3), back=k.R10_PAGE, back_key="p10f")
    lays = [C.caption(*k.CAP_R8, k=1.0),
            label("ОДНО СЛОВО · С ВОСКЛИЦАТЕЛЬНЫМ ЗНАКОМ", C.seg(t, c_zn, c_zn + 0.5), H * 0.10, 34, C.GREY_L, track=0.5),
            label("ЧЕРЕЗ ВОСЕМЬДЕСЯТ ЛЕТ К ЭТОМУ ОТВЕТУ ПРИПИШУТ ФАМИЛИЮ", C.seg(t, c_fam, c_fam + 0.6), H * 0.10 + 46, 30, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 30 · три страницы · это записано · дальше — пересказы ═════════════════════════
@scene("30")
def s30(t, dur):
    c_zap = cue("30", "Это записано")
    c_dal = cue("30", "Дальше начинается")
    img = k.wall()
    kd = C.seg(t, c_dal, c_dal + 0.8)
    ks = [C.seg(t, 0.2 + i * 0.35, 0.9 + i * 0.35) for i in range(3)]
    lays = [k.three_pages(ks, dim=1.0 - 0.55 * kd),
            label("ТРИ ЧТЕНИЯ · ТРИ СТРАНИЦЫ С НОМЕРАМИ И ДАТАМИ", C.seg(t, 1.3, 1.9), H * 0.12, 34, C.GREY_L, track=0.5),
            word("ЭТО ЗАПИСАНО", C.seg(t, c_zap, c_zap + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16) if t < c_dal + 0.4 else None,
            word("ДАЛЬШЕ — ТО, ЧТО РАССКАЗЫВАЮТ", kd, H * 0.90, 56, "head", C.RED, 0.1, rise=16)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.35)


# ═════════════════════════ 31 · А4 · СИБИРЬ · свет уходит за Урал ═════════════════════════
@scene("31")
def s31(t, dur):
    c_str = cue("31", "есть строка")
    base = k.map_base(k.RUS, "Russia", key="rus")
    xm, _ = k.RUS.xy(*K.CITIES["Москва"])
    xu, _ = k.RUS.xy(*K.CITIES["Урал"])
    img = k.light_sweep(base, t, xm, xu + 500, C.seg(t, 0.8, dur - 0.5), dark=0.6)
    img = C.kb(img, t / max(dur, 1), 0.04, 0.55, 0.5)
    lays = list(head("СИБИРЬ", C.seg(t, 0.1, 0.7)))
    lays += [pod(k.POD_PERESKAZ, C.seg(t, 0.3, 0.8)), K.date_tag("", 0.0),
             K.city_layer(["Москва", "Новосибирск"], C.seg(t, 0.5, 1.0), okno=k.RUS, px=30),
             label("СТРОКА, КОТОРОЙ НЕТ НИ НА ОДНОЙ ИЗ ТРЁХ СТРАНИЦ", C.seg(t, c_str, c_str + 0.6), H * 0.90, 32, C.GREY_L, track=0.4),
             label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 32 · пересказ: страница Рамблера в контейнере ═════════════════════════
@scene("32")
def s32(t, dur):
    c_sib = cue("32", "Западной Сибири")
    c_beda = cue("32", "Беда обойдёт")
    img = k.panel_scene(k.shot_img("rambler_sibir.png", top=0), t, dur, "Рамблер", "24 октября 2025 · пересказ",
                        fly=(24.0, 3.1, 10.0, 2.6), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    lays = [pod(k.POD_PERESKAZ, C.seg(t, 0.4, 0.9)),
            word("ЦЕНТР ВОЗРОЖДЕНИЯ — ЗАПАДНАЯ СИБИРЬ", C.seg(t, c_sib - 0.8, c_sib - 0.2), H * 0.90, 50, "head", C.WHITE, 0.1, rise=16),
            C.caption("weekend.rambler.ru", "24 октября 2025", "пересказ без номера чтения", k=C.seg(t, 1.0, 1.6))]
    return fin(C.over(img, *lays), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 33 · точка на юге Сибири · новый лидер ═════════════════════════
@scene("33")
def s33(t, dur):
    c_dom = cue("33", "чей дом стоит")
    c_svet = cue("33", "выходит на свет")
    base = k.map_base(k.RUS, "Russia", key="rus")
    xs, ys = k.RUS.xy(*K.CITIES["Юг Сибири"])
    img = k.light_sweep(base, t, xs, xs, 1.0, rx=W * 0.3, ry=H * 0.6, dark=0.6)
    img = C.kb(img, t / max(dur, 1), 0.10, xs / W, ys / H)
    lays = [pod(k.POD_PERESKAZ, 1.0), k.pulse(k.RUS, "Юг Сибири", t, C.seg(t, c_dom, c_dom + 0.6)),
            siluet(C.seg(t, 0.9, 1.7), W * 0.80, H * 0.46, h=430, faceless=True),
            label("ЮГ СИБИРИ · ПРИМЕРНО", C.seg(t, c_dom + 0.3, c_dom + 0.8), ys + 60, 28, C.GREY_L, x=xs, track=0.4),
            word("НОВЫЙ ЛИДЕР", C.seg(t, 0.9, 1.5), H * 0.88, 72, "head", C.WHITE, 0.1, rise=18),
            label("ДОЛГИЕ ГОДЫ О НЁМ НИКТО НЕ ЗНАЕТ", C.seg(t, c_svet - 1.2, c_svet - 0.6), H * 0.88 + 56, 30, C.GREY_L, track=0.4),
            label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 34 · номера чтения нет ═════════════════════════
@scene("34")
def s34(t, dur):
    c_zap = cue("34", "Запомним и это")
    img = bg(41, (11, 11, 13), t, dur)
    card = k.shot_img("rambler_sibir.png", size=(1100, 620), top=600)
    kk = C.out_cubic(C.seg(t, 0.1, 0.9))
    lays = [V.card_layer(card.convert("RGB"), W * 0.42, H * 0.5 + (1 - kk) * 30, scale=1.0, rot=-1.2, a=C.clamp(kk * 2), shadow=True),
            pod(k.POD_PERESKAZ, 1.0)]
    kb_ = C.seg(t, 0.9, 1.7)
    if kb_ > 0:
        lays.append(m_highlight(kb_, W * 0.69, H * 0.33, W * 0.69 + 420, H * 0.33 + 200))
        lays.append(label("№ ЧТЕНИЯ", C.seg(t, 1.2, 1.7), H * 0.33 + 80, 34, C.GREY_L, x=W * 0.69 + 210, track=0.5))
        lays.append(word("—", C.seg(t, 1.5, 2.0), H * 0.33 + 165, 90, "head", C.RED, 0.0, x=W * 0.69 + 210, rise=0))
    lays.append(word("НОМЕРА ЧТЕНИЯ НЕТ", C.seg(t, c_zap, c_zap + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16))
    return fin(C.over(img, *lays), t, dur, vig=0.3)


def m_highlight(k_, x0, y0, x1, y1):
    import m
    return m.highlight(k_, x0, y0, x1, y1, color=C.RED, w=5)


# ═════════════════════════ 35 · две новости ═════════════════════════
@scene("35")
def s35(t, dur):
    img = black()
    lays = [word("ДВЕ НОВОСТИ", C.seg(t, 0.2, 0.8), H * 0.5 + 40, 120, "head", C.WHITE, 0.1, rise=24),
            label("ПЕРВАЯ", C.seg(t, 1.2, 1.7), H * 0.5 + 130, 40, C.GREY_L, x=W * 0.38, track=0.5),
            label("ВТОРАЯ", C.seg(t, 1.6, 2.1), H * 0.5 + 130, 40, C.GREY_L, x=W * 0.62, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 36 · первая: сибиризация · третья столица ═════════════════════════
@scene("36")
def s36(t, dur):
    c_sib = cue("36", "сибиризацией")
    c_ural = cue("36", "за Урал")
    c_stol = cue("36", "третью столицу")
    c_kar = cue("36", "Сергей Караганов")
    base = k.map_base(k.RUS, "Russia", key="rus")
    img = C.kb(base, t / max(dur, 1), 0.05, 0.5, 0.5)
    kl = C.seg(t, c_ural, c_ural + 1.4)
    lays = [pod("обсуждают в Москве", C.seg(t, 0.3, 0.8)),
            K.city_layer(["Москва", "Новосибирск"], C.seg(t, 0.4, 0.9), okno=k.RUS, px=30),
            word("СИБИРИЗАЦИЯ", C.seg(t, c_sib, c_sib + 0.5), H * 0.88, 80, "head", C.WHITE, 0.1, rise=18) if t < c_stol else None]
    if kl > 0:
        lays.append(K.line_layer([K.CITIES["Москва"], K.CITIES["Новосибирск"]], kl, okno=k.RUS, width=5, dash=(18, 12), head=True))
    lays.append(word("ТРЕТЬЯ СТОЛИЦА — В СИБИРИ", C.seg(t, c_stol, c_stol + 0.5), H * 0.88, 72, "head", C.WHITE, 0.1, rise=18) if t >= c_stol else None)
    lays.append(label("СЕРГЕЙ КАРАГАНОВ · СЕРГЕЙ ШОЙГУ", C.seg(t, c_kar, c_kar + 0.6), H * 0.88 + 56, 32, C.GREY_L, track=0.4))
    # портреты-отпечатки по краям карты, когда звучат фамилии (его слово 04.12)
    pk = V.portret("karaganov.jpg", 400, 500, ["Сергей Караганов", "Chatham House · CC BY 2.0"], bw=True, cy_crop=0.15)
    ps = V.portret("shoigu.jpg", 400, 500, ["Сергей Шойгу", "Минобороны России · CC BY 4.0"], bw=True, cy_crop=0.12)
    lays.append(V.portret_layer(pk, W * 0.17, H * 0.47, C.seg(t, c_kar - 0.3, c_kar + 0.4), ang=-3.0))
    lays.append(V.portret_layer(ps, W * 0.83, H * 0.47, C.seg(t, c_kar + 0.5, c_kar + 1.2), ang=2.5))
    lays.append(label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4))
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 37 · вторая: RAND · «not a prediction» ═════════════════════════
@scene("37")
def s37(t, dur):
    c_rand = cue("37", "корпорации РЭНД")
    c_jan = cue("37", "январь двадцать седьмого")
    c_fsb = cue("37", "бывший генерал")
    c_not = cue("37", "это не предсказание")
    c_upr = cue("37", "Это упражнение")

    def a_cover(tt, d):
        cov = Image.open(C.apath("rand_cover.png")).convert("RGB")
        cw = 1600
        cov = cov.resize((cw, int(cov.size[1] * cw / cov.size[0])), Image.LANCZOS).crop((0, 0, 1600, 900)).convert("RGBA")
        img = k.panel_scene(cov, tt, c_not - 0.5, "RAND", "PEA5505-1 · 2026", fly=(-26.0, 3.1, -9.0, 2.6), k_in=C.seg(tt, 0.0, 0.6), back=k.PAGE1, back_key="p1")
        lays = [C.caption("RAND Corporation", "PEA5505-1 · 2026", "отчёт, 56 страниц", k=C.seg(tt, 1.0, 1.6)),
                word("ЯНВАРЬ 2027", C.seg(tt, c_jan - 1.0, c_jan - 0.4), H * 0.5 + 60, 160, "head", C.RED, 0.08, rise=34),
                label("В КРЕМЛЕ СМЕНЯЕТСЯ ВЛАСТЬ · БЫВШИЙ ГЕНЕРАЛ ФСБ", C.seg(tt, c_fsb - 1.0, c_fsb - 0.4), H * 0.90, 30, C.GREY_L, track=0.4),
                label("ВЫМЫШЛЕННЫЙ ПРЕЕМНИК ПО СЦЕНАРИЮ RAND · НЕ ПУТИН", C.seg(tt, c_fsb - 0.4, c_fsb + 0.2), H * 0.90 + 44, 28, C.GREY_L, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_line(tt, d):
        km = C.seg(tt, 0.6, 1.4)
        img = k.panel_scene(k.rand_line_img(km), tt, d, "RAND", "PEA5505-1 · страница 4", fly=(-9.0, 2.9, -5.0, 2.75), back=k.PAGE1, back_key="p1")
        lays = [C.caption("RAND Corporation", "PEA5505-1 · страница 4", "«not a prediction»", k=C.seg(tt, 0.4, 1.0)),
                word("ЭТО НЕ ПРЕДСКАЗАНИЕ · ЭТО УПРАЖНЕНИЕ", C.seg(tt, c_upr - c_not + 0.5, c_upr - c_not + 1.1), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_cover), (c_not - 0.5, b_line)], dur)
    return fin(fn(tt, d), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 38 · на один стол · Кейси этого не связывал ═════════════════════════
@scene("38")
def s38(t, dur):
    c_str = cue("38", "Строка о лидере")
    c_raz = cue("38", "Разговоры о столице")
    c_sc = cue("38", "Сценарий")
    c_stol = cue("38", "на один стол")
    c_ne = cue("38", "Кейси этого не связывал")
    img = k.wall()
    cards = [("rambler_sibir.png", 0, "строка о лидере из Сибири", W * 0.24, c_str), (None, 1, "столица в Сибири", W * 0.5, c_raz), ("rand_cover.png", 2, "сценарий RAND", W * 0.76, c_sc)]
    lays = []
    for name, i, cap, x, c in cards:
        kk = C.seg(t, c, c + 0.7)
        if kk <= 0:
            continue
        if name:
            im = k.shot_img(name, size=(420, 520), top=0).convert("RGB")
        else:
            im = k.ghost_cards()[3]
        kc = C.out_cubic(kk)
        lays.append(V.card_layer(im, x, H * 0.46 + (1 - kc) * 40, scale=1.0, rot=(-2.0, 1.2, -1.0)[i], a=C.clamp(kk * 2), shadow=True))
        lays.append(label(cap.upper(), kk, H * 0.46 + 300, 26, C.GREY_L, x=x, track=0.3))
    kt = C.seg(t, c_stol, c_stol + 1.2)
    if kt > 0:
        lays.append(red_line(kt, W * 0.24, W * 0.76, H * 0.46 + 330, 4))
    lays.append(k.portret_center(C.seg(t, c_ne - 0.4, c_ne + 0.4), t, cx=W * 0.90, cy=H * 0.26, h=300, a=0.95, who="nyt"))
    lays.append(word("КЕЙСИ ЭТОГО НЕ СВЯЗЫВАЛ", C.seg(t, c_ne, c_ne + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16))
    lays.append(label("ЭТО СВЯЗАЛИ ЗА НЕГО", C.seg(t, c_ne + 1.6, c_ne + 2.1), H * 0.90 + 52, 32, C.RED, track=0.5))
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.35)


# ═════════════════════════ 39 · следующая карточка — к войне ═════════════════════════
@scene("39")
def s39(t, dur):
    c_v = cue("39", "К войне")
    img = C.over(k.wall(), k.ghost_layer({1: 1.0, 2: 1.0, 4: 1.0, 5: 1.0}, blur=4.0, tone=0.6, a=0.75)).convert("RGB")
    img = k.card_on_wall(img, 1, 1.0, k.page_card_img(k.PAGE1, key="p1"))
    pulse_k = 0.45 + 0.35 * (0.5 + 0.5 * math.sin(t * 3.0))
    img = k.empty_slots(img, {3: pulse_k}, a=1.0)
    lays = [word("К ВОЙНЕ", C.seg(t, c_v, c_v + 0.5), H * 0.5 + 60, 170, "head", C.RED, 0.08, rise=26)]
    return fin(C.over(img, *lays), t, dur, vig=0.35, fo=0.5)


# ═════════════════════════ 40 · А5 · ВОЙНА · 28 апреля 1941 · Бронксвилл ═════════════════════════
@scene("40")
def s40(t, dur):
    c_date = cue("40", "Двадцать восьмое апреля")
    c_pearl = cue("40", "До Пёрл-Харбора")
    marks = [(4, "New York, this 28th day of April, 1941", C.seg(t, c_date + 0.3, c_date + 1.0)),
             (3, "Bronxville,", C.seg(t, c_pearl, c_pearl + 0.5))]
    img = k.page_panel(k.R26_PAGE, 4.5, 1.45, t, dur, marks=marks, key="p26", title="чтение 3976-26", sub="28 апреля 1941",
                       fly=(-28.0, 3.2, -9.0, 2.55), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    lays = list(head("ВОЙНА", C.seg(t, 0.1, 0.7))) + [C.caption(*k.CAP_R26, k=C.seg(t, 1.0, 1.6)),
            label("АМЕРИКА ЕЩЁ НЕ ВОЮЕТ · ДО ПЁРЛ-ХАРБОРА БОЛЬШЕ СЕМИ МЕСЯЦЕВ", C.seg(t, c_pearl, c_pearl + 0.6), H * 0.90, 30, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 41 · карта Ближнего Востока · точки по одной ═════════════════════════
PTS41 = [("Ливия", "Ливия"), ("Египет", "Египет"), ("Сирия", "Сирия"), ("Турция", "Анкара"), ("Проливы у Персидского", "Ормузский пролив")]
STRANY41 = {"Ливия": "Libya", "Египет": "Egypt", "Сирия": "Syria", "Анкара": "Turkey"}   # контур страны подсвечивается вместе с точкой


@scene("41")
def s41(t, dur):
    base = k.map_base(k.BV, "Egypt", key="bv", light=2.0)
    img = C.kb(base, t / max(dur, 1), 0.05, 0.5, 0.5)
    lays = [pod("чтение 3976-26 · 28 апреля 1941", C.seg(t, 0.3, 0.8))]
    names = []
    for wrd, city in PTS41:
        c = cue("41", wrd)
        kk = C.seg(t, c, c + 0.6)
        if kk > 0:
            if city in STRANY41:
                lays.append(k.country_layer(k.BV, [STRANY41[city]], kk, key="bv"))
            lays.append(k.pulse(k.BV, city, t, kk))
            names.append(city)
    if names:
        lays.append(K.city_layer(names, 1.0, okno=k.BV, px=30))
    lays.append(label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4))
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 42 · «Великая война за ресурсы» · строка чтения ═════════════════════════
@scene("42")
def s42(t, dur):
    c_imya = cue("42", "громкое имя")

    def a_word(tt, d):
        img = C.fade(C.kb(k.map_base(k.BV, "Egypt", key="bv", light=2.0), tt / max(d, 0.1), 0.03, 0.5, 0.5), 0.3)
        lays = [pod(k.POD_PERESKAZ, C.seg(tt, 0.2, 0.7)),
                word("«ВЕЛИКАЯ ВОЙНА ЗА РЕСУРСЫ»", C.seg(tt, c_imya - 0.3, c_imya + 0.3), H * 0.5 + 40, 110, "head", C.WHITE, 0.08, rise=24),
                label("ТАК ЭТО ЧТЕНИЕ НАЗЫВАЮТ В ПЕРЕСКАЗАХ", C.seg(tt, c_imya + 0.6, c_imya + 1.1), H * 0.5 + 120, 32, C.GREY_L, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_page(tt, d):
        marks = [(11, "Strifes will arise through the period.", C.seg(tt, 0.4, 1.0)),
                 (13, "Watch for them in Libya and in", C.seg(tt, 0.9, 1.4)),
                 (14, "Egypt, in Ankara and in Syria, through the straits about", C.seg(tt, 1.2, 1.8)),
                 (16, "Persian Gulf.", C.seg(tt, 1.7, 2.1))]
        img = k.page_panel(k.R26_PAGE, 13.5, 1.6, tt, d, marks=marks, key="p26", title="чтение 3976-26", sub="28 апреля 1941",
                           fly=(12.0, 2.7, 6.0, 2.45), back=k.PAGE1, back_key="p1")
        return C.over(img, C.caption(*k.CAP_R26, k=C.seg(tt, 0.3, 0.9))).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_word), (c_imya + 2.4, b_page)], dur)
    return fin(fn(tt, d), t, dur, vig=0.0)


# ═════════════════════════ 43 · сегодняшняя карта · нефть · газ · проливы ═════════════════════════
@scene("43")
def s43(t, dur):
    c_sr = cue("43", "Срока он не называет")
    c_seg = cue("43", "сегодняшнюю карту")
    c_neft = cue("43", "Нефть")
    c_gaz = cue("43", "Газ")
    c_pro = cue("43", "Проливы, через")
    c_svod = cue("43", "читают как сводку")
    base = k.map_base(k.BV, "Egypt", key="bv", light=2.0)
    img = C.kb(base, t / max(dur, 1), 0.08, 0.6, 0.5)
    lays = [pod("сегодня", C.seg(t, c_seg, c_seg + 0.5)),
            K.city_layer([c for _, c in PTS41], 1.0, okno=k.BV, px=30),
            label("СРОКА НЕ НАЗЫВАЕТ", C.seg(t, c_sr, c_sr + 0.5) * (1 - C.seg(t, c_seg, c_seg + 0.4)), H * 0.12, 34, C.GREY_L, track=0.5),
            word("НЕФТЬ", C.seg(t, c_neft, c_neft + 0.4), H * 0.88, 80, "head", C.WHITE, 0.1, x=W * 0.25, rise=16),
            word("ГАЗ", C.seg(t, c_gaz, c_gaz + 0.4), H * 0.88, 80, "head", C.WHITE, 0.1, x=W * 0.5, rise=16),
            word("ПРОЛИВЫ", C.seg(t, c_pro, c_pro + 0.4), H * 0.88, 80, "head", C.WHITE, 0.1, x=W * 0.75, rise=16),
            label("ПОЛОВИНА МИРОВОГО ТОПЛИВА", C.seg(t, c_pro + 1.2, c_pro + 1.7), H * 0.88 + 56, 30, C.GREY_L, track=0.4),
            label("ЧТЕНИЕ СОРОК ПЕРВОГО ЧИТАЮТ КАК СВОДКУ", C.seg(t, c_svod, c_svod + 0.5), H * 0.12, 34, C.GREY_L, track=0.5),
            label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)]
    for _, city in PTS41:
        lays.append(k.pulse(k.BV, city, t, 1.0, n=2))
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 44 · это трактовка ═════════════════════════
@scene("44")
def s44(t, dur):
    c_pov = cue("44", "повторяют из года в год")
    base = k.map_base(k.BV, "Egypt", key="bv", light=2.0)
    img = C.fade(C.kb(base, t / max(dur, 1), 0.08, 0.55, 0.5), 0.5)
    lays = [k.portret_center(C.seg(t, 0.1, 0.8), t, cx=W * 0.10, cy=H * 0.62, h=300, a=0.9, who="face"),
            word("ЭТО ТРАКТОВКА", C.seg(t, 0.1, 0.7), H * 0.5 + 50, 140, "head", C.WHITE, 0.08, rise=24),
            label("ЛОЖИТСЯ ТАК РОВНО, ЧТО ЕЁ ПОВТОРЯЮТ ИЗ ГОДА В ГОД", C.seg(t, c_pov - 1.0, c_pov - 0.4), H * 0.5 + 130, 32, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 45 · о самой России, когда сменится власть ═════════════════════════
@scene("45")
def s45(t, dur):
    c_vl = cue("45", "сменится власть")
    img = C.over(k.wall(), k.ghost_layer({1: 1.0, 2: 1.0, 3: 1.0, 5: 1.0}, blur=4.0, tone=0.6, a=0.75)).convert("RGB")
    img = k.card_on_wall(img, 1, 1.0, k.page_card_img(k.PAGE1, key="p1"))
    pulse_k = 0.45 + 0.35 * (0.5 + 0.5 * math.sin(t * 3.0))
    img = k.empty_slots(img, {4: pulse_k}, a=1.0)
    lays = [word("КОГДА СМЕНИТСЯ ВЛАСТЬ", C.seg(t, c_vl - 0.6, c_vl), H * 0.5 + 60, 110, "head", C.WHITE, 0.08, rise=24)]
    return fin(C.over(img, *lays), t, dur, vig=0.35, fo=0.6)

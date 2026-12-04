#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Эдгар Кейси 2027» — часть вторая: Б1–Б5 и финал, сцены 89–148."""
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
from scenes4 import FULL
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px

CAP_ARHIV_FON = ("Эдгар Кейси на кушетке", "1930-е · архив фонда A.R.E.", "edgarcayce.org")
CAP_STUDIYA = ("Кейси в своей фотостудии", "1910-е · архив фонда A.R.E.", "edgarcayce.org")
CAP_PUTIN = ["Владимир Путин", "tatarstan.ru · CC BY 4.0"]


def arhiv_fon(t, dur, cap=None):
    """фон для сцен поиска по архиву: Кейси на кушетке, притемнено (правило: ни одной сцены на пустом фоне)"""
    return foto_bg("cayce_kushetka.jpg", t, dur, cap, dark=0.44, cx=0.5, cy=0.45, zoom=0.05, bw=True, k_grade=0.5)


def _search(sid, text, c_word, n_found=None, c_found=None, color=C.WHITE, extra=None):
    def s(t, dur):
        c = cue(sid, c_word) if c_word else 0.2
        img = arhiv_fon(t, dur)
        lays = [k.search_field(text, C.seg(t, c, c + max(0.6, 0.12 * len(text))), t)]
        if n_found is not None:
            cf = cue(sid, c_found) if c_found else c + 1.0
            lays.append(k.found(n_found, C.seg(t, cf, cf + 0.5), color=color))
        if extra:
            lays += extra(t, dur)
        return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)
    return s


# ═════════════════════════ 89 · Б1 · строка поиска · две копии ═════════════════════════
@scene("89")
def s89(t, dur):
    c_dve = cue("89", "две независимые")
    c_tri = cue("89", "три слова")
    img = arhiv_fon(t, dur, CAP_ARHIV_FON)
    lays = list(head("НОЛЬ", C.seg(t, 0.1, 0.7))) + [k.search_field("", 0.0, t),
            label("КОПИЯ АРХИВА 1 · БОЛЬШЕ 14 000 ФАЙЛОВ", C.seg(t, c_dve, c_dve + 0.5), H * 0.62, 32, C.GREY_L, track=0.4),
            label("КОПИЯ АРХИВА 2 · БОЛЬШЕ 14 000 ФАЙЛОВ", C.seg(t, c_dve + 0.4, c_dve + 0.9), H * 0.62 + 48, 32, C.GREY_L, track=0.4),
            word("ТРИ СЛОВА", C.seg(t, c_tri, c_tri + 0.5), H * 0.86, 64, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


SCENES["90"] = _search("90", "Путин", "Путин")
SCENES["91"] = _search("91", "Путин", None, n_found=0, c_found="Ноль", color=C.RED,
                       extra=lambda t, d: [label("НИ ОДНОГО РАЗА", C.seg(t, cue("91", "Ни одного") , cue("91", "Ни одного") + 0.5), H * 0.90, 34, C.GREY_L, track=0.5)])
SCENES["92"] = _search("92", "2027", "Две тысячи двадцать семь")


# ═════════════════════════ 93 · строки с номером 2027 · номер клиента ═════════════════════════
@scene("93")
def s93(t, dur):
    c_ne = cue("93", "не год")
    c_kl = cue("93", "номер клиента")
    c_god = cue("93", "Как года")
    marks = [(2, "[2027]", C.seg(t, 0.4, 1.0))]
    img = k.page_view(k.R2027_PAGE, 2.5, 1.8, marks, key="p2027")
    lays = [C.caption(*k.CAP_2027, k=C.seg(t, 0.3, 0.9)),
            word("ЭТО НЕ ГОД", C.seg(t, c_ne, c_ne + 0.5), H * 0.86, 72, "head", C.WHITE, 0.1, rise=18) if t < c_kl else None,
            word("ЭТО НОМЕР КЛИЕНТА", C.seg(t, c_kl, c_kl + 0.5), H * 0.86, 72, "head", C.WHITE, 0.1, rise=18) if c_kl <= t < c_god else None,
            word("КАК ГОДА ЭТОГО ЧИСЛА НЕТ НИГДЕ", C.seg(t, c_god, c_god + 0.5), H * 0.86, 56, "head", C.RED, 0.1, rise=16) if t >= c_god else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.25)


SCENES["94"] = _search("94", "Сибирь", "Сибирь")


# ═════════════════════════ 95 · счётчик 1 · география древнего мира ═════════════════════════
@scene("95")
def s95(t, dur):
    c_geo = cue("95", "географии древнего")
    c_ni = cue("95", "Ни лидера")

    def a_count(tt, d):
        img = arhiv_fon(tt, d)
        return C.over(img, k.search_field("Сибирь", 1.0, tt), k.found(1, C.seg(tt, 0.1, 0.6))).convert("RGB")

    def b_page(tt, d):
        marks = [(2, "Siberia", C.seg(tt, 0.3, 0.8))]
        img = k.page_view(k.R364_PAGE, 2.5, 1.8, marks, key="p364")
        lays = [C.caption(*k.CAP_364, k=C.seg(tt, 0.3, 0.9)),
                label("НИ ЛИДЕРА · НИ ВОЗРОЖДЕНИЯ · НИ ДОМА НА ЮГЕ", C.seg(tt, c_ni - c_geo + 0.6, c_ni - c_geo + 1.2), H * 0.88, 34, C.GREY_L, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_count), (c_geo - 0.6, b_page)], dur)
    return fin(fn(tt, d), t, dur, vig=0.25)


# ═════════════════════════ 96 · красная черта · откуда строка · пересказ 2010 ═════════════════════════
@scene("96")
def s96(t, dur):
    c_otk = cue("96", "Тогда откуда")
    c_2010 = cue("96", "Две тысячи десятый")
    c_orig = cue("96", "Английского оригинала")
    c_nom = cue("96", "Номера чтения нет")
    c_per = cue("96", "называет свой текст пересказом")
    img = foto_bg("cayce_fotostudiya.jpg", t, dur, CAP_STUDIYA, dark=0.42, cx=0.5, cy=0.5, zoom=0.06, bw=True, k_grade=0.5)
    kr = C.seg(t, c_2010 - 0.4, c_2010 + 0.4)
    if kr > 0:
        img = C.over(img, V.card_layer(k.shot_img("rambler_sibir.png", size=(400, 500), top=0).convert("RGB"), W * 0.86, H * 0.42 + (1 - C.out_cubic(kr)) * 40, scale=1.0, rot=2.0, a=C.clamp(kr * 2), shadow=True)).convert("RGB")
    k1, k2 = C.seg(t, 0.0, 0.6), C.seg(t, 0.4, 1.0)
    lays = [word("ПУТИН", 1.0, H * 0.40, 120, "head", C.WHITE, 0.1, x=W * 0.33, rise=0),
            word("2027", 1.0, H * 0.40, 120, "head", C.WHITE, 0.1, x=W * 0.67, rise=0),
            red_line(k1, W * 0.33 - 200, W * 0.33 + 200, H * 0.40 - 42, 10), red_line(k2, W * 0.67 - 170, W * 0.67 + 170, H * 0.40 - 42, 10)]
    if t >= c_otk:
        lays = [C.alpha(l, 0.35) if l is not None else None for l in lays]
    lays += [label("ТОГДА ОТКУДА СТРОКА О СИБИРСКОМ ЛИДЕРЕ?", C.seg(t, c_otk, c_otk + 0.5), H * 0.60, 34, C.GREY_L, track=0.4),
             word("2010 · РУССКАЯ ПУБЛИКАЦИЯ", C.seg(t, c_2010, c_2010 + 0.5), H * 0.72, 64, "head", C.WHITE, 0.1, rise=16),
             label("АНГЛИЙСКОГО ОРИГИНАЛА НЕТ", C.seg(t, c_orig, c_orig + 0.5), H * 0.80, 32, C.GREY_L, track=0.4),
             label("НОМЕРА ЧТЕНИЯ НЕТ", C.seg(t, c_nom, c_nom + 0.5), H * 0.80 + 44, 32, C.GREY_L, track=0.4),
             word("ПЕРЕСКАЗ", C.seg(t, c_per, c_per + 0.5), H * 0.94, 56, "head", C.RED, 0.1, rise=14)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 97 · главная страница · ни вождя · ни имени · ни срока ═════════════════════════
@scene("97")
def s97(t, dur):
    c_gert = cue("97", "Гертруда спрашивает")
    c_nad = cue("97", "Надежда в этом чтении")
    c_ni = cue("97", "Ни вождя")
    cy = lerp_cy(t, [(0, 12.0), (c_gert - 0.4, 16.0)])
    marks = [(16, "vibrations of nations", C.seg(t, c_gert, c_gert + 0.6))]
    img = k.page_view(k.PAGE1, cy, 1.5, marks, drift=(0.0, 4.0 * math.sin(t * 0.3)), key="p1")
    img = C.fade(img, 1 - 0.55 * C.seg(t, c_ni - 0.3, c_ni + 0.3))
    pg = V.portret("gertruda.jpg", 270, 350, ["Гертруда Кейси", "около 1903"], bw=True, cy_crop=0.05)
    lays = [C.caption(*k.CAP_R29, k=C.seg(t, 0.3, 0.9)),
            V.portret_layer(pg, W * 0.90, H * 0.28, C.seg(t, c_gert - 0.3, c_gert + 0.5) * (1.0 - C.seg(t, c_ni - 0.6, c_ni)), ang=2.5),
            label("ИЮНЬ СОРОК ЧЕТВЁРТОГО · ПРОЧТИТЕ ЕЁ ЦЕЛИКОМ", C.seg(t, 0.5, 1.0), H * 0.12, 34, C.GREY_L, track=0.5),
            label("НАДЕЖДА — НЕ ЧЕЛОВЕК", C.seg(t, c_nad, c_nad + 0.5), H * 0.12 + 46, 32, C.GREY_L, track=0.5),
            word("НИ ВОЖДЯ · НИ ИМЕНИ · НИ СРОКА", C.seg(t, c_ni, c_ni + 0.6), H * 0.5 + 40, 90, "head", C.WHITE, 0.1, rise=20)]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 98 · имени нет — заголовок есть ═════════════════════════
@scene("98")
def s98(t, dur):
    c_zag = cue("98", "Но заголовок")
    c_otk = cue("98", "Откуда")
    img = foto_bg("shot_bin.png", t, dur, None, dark=0.22, cx=0.5, cy=0.3, zoom=0.08, bw=True, k_grade=0.4)
    lays = [word("ИМЕНИ НЕТ", C.seg(t, 0.1, 0.7), H * 0.42, 120, "head", C.WHITE, 0.1, rise=24),
            word("НО ЗАГОЛОВОК С ИМЕНЕМ ЕСТЬ", C.seg(t, c_zag, c_zag + 0.5), H * 0.60, 72, "head", C.GREY_L, 0.1, rise=18),
            word("ОТКУДА?", C.seg(t, c_otk, c_otk + 0.5), H * 0.78, 96, "head", C.RED, 0.1, rise=20)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 99 · Б2 · блог в окне браузера ═════════════════════════
@scene("99")
def s99(t, dur):
    c_zag = cue("99", "с заголовком")
    c_80 = cue("99", "Восемьдесят лет назад")
    img = k.panel_scene(k.shot_img("shot_bin.png", top=0), t, dur, "Before It's News", "блог · 2015",
                        fly=(-26.0, 3.1, -8.0, 2.65), k_in=C.seg(t, 0.0, 0.6), back=k.R8_PAGE, back_key="p8")
    lays = list(head("ОТКУДА ФАМИЛИЯ", C.seg(t, 0.1, 0.7))) + [C.caption(*k.CAP_BIN, k=C.seg(t, 1.0, 1.6)),
            word("«ЭДГАР КЕЙСИ ПРЕДСКАЗАЛ РОЛЬ ПУТИНА…»", C.seg(t, c_zag + 0.3, c_zag + 0.9), H * 0.90, 48, "head", C.WHITE, 0.1, rise=14) if t < c_80 else None,
            word("«…ВОСЕМЬДЕСЯТ ЛЕТ НАЗАД»", C.seg(t, c_80, c_80 + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=14) if t >= c_80 else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 100 · текст под заголовком: чтение 1932 ═════════════════════════
@scene("100")
def s100(t, dur):
    c_32 = cue("100", "тридцать второго года")
    c_dom = cue("100", "Европа как сломанный")
    c_zan = cue("100", "стал занозой")
    c_q = cue("100", "что это за народ")
    marks = [(8, "(A) Europe is as a house broken up.", C.seg(t, c_dom, c_dom + 0.6)),
             (12, "thorn in the flesh", C.seg(t, c_zan, c_zan + 0.6)),
             (16, "(Q) What is the name of that nation referred to?", C.seg(t, c_q, c_q + 0.6))]
    cy = lerp_cy(t, [(0, 8.0), (c_q - 0.5, 13.0)])
    img = k.page_view(k.R8_PAGE, cy, 1.6, marks, drift=(0.0, 4.0 * math.sin(t * 0.3)), key="p8")
    lays = [C.caption(*k.CAP_R8, k=C.seg(t, 0.3, 0.9)),
            label("ЧТО ПРОЦИТИРОВАНО ПОД ЗАГОЛОВКОМ", C.seg(t, 0.4, 0.9), H * 0.12, 34, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 101 · слово Russia! · пустое место обведено ═════════════════════════
@scene("101")
def s101(t, dur):
    c_ne = cue("101", "Не человек")
    c_str = cue("101", "Страна")
    marks = [(17, "(A) Russia!", C.seg(t, 0.2, 0.8))]
    img = k.page_view(k.R8_PAGE, 16.5, 2.0, marks, key="p8")
    kb_ = C.seg(t, c_ne, c_ne + 0.8)
    lays = [C.caption(*k.CAP_R8, k=1.0)]
    if kb_ > 0:
        lays.append(m.highlight(kb_, W * 0.47, H * 0.44, W * 0.47 + 520, H * 0.44 + 110, color=C.RED, w=5))
        lays.append(label("ФАМИЛИИ НЕТ", C.seg(t, c_ne + 0.5, c_ne + 1.0), H * 0.44 + 70, 34, C.GREY_L, x=W * 0.47 + 260, track=0.5))
    lays.append(word("НЕ ЧЕЛОВЕК · НЕ ФАМИЛИЯ · СТРАНА", C.seg(t, c_str, c_str + 0.6), H * 0.88, 64, "head", C.WHITE, 0.1, rise=16))
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 102 · 1932: за двадцать лет до рождения ═════════════════════════
@scene("102")
def s102(t, dur):
    c_20 = cue("102", "оставалось двадцать лет")
    c_net = cue("102", "Его нет в чтении")
    c_tm = cue("102", "Третьей мировой")
    c_zag = cue("102", "только в заголовке")
    c_osh = cue("102", "ошибся и в годе смерти")
    img = hron("fl32", "flot_1932.mp4", t, 0.0, cap=("Флот США на манёврах", "февраль 1932 · Universal Newsreel", "archive.org · общественное достояние"), push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.35, cap_k=C.seg(t, 0.5, 1.1))
    pt = V.portret("putin.jpg", 360, 450, CAP_PUTIN, bw=True, cy_crop=0.15)
    lays = [V.portret_layer(pt, W * 0.84, H * 0.40, C.seg(t, c_20 - 0.8, c_20) * (1.0 - C.seg(t, c_net + 0.6, c_net + 1.2)), ang=2.0),
            word("1932", C.seg(t, 0.1, 0.7), H * 0.30, 150, "head", C.WHITE, 0.06, rise=24),
            label("ДО РОЖДЕНИЯ ВЛАДИМИРА ПУТИНА — ДВАДЦАТЬ ЛЕТ", C.seg(t, c_20 - 0.5, c_20), H * 0.30 + 70, 34, C.GREY_L, track=0.5),
            word("ЕГО НЕТ В ЧТЕНИИ", C.seg(t, c_net, c_net + 0.5), H * 0.52, 64, "head", C.WHITE, 0.1, rise=16),
            word("ТРЕТЬЕЙ МИРОВОЙ В ЧТЕНИИ НЕТ", C.seg(t, c_tm, c_tm + 0.5), H * 0.63, 64, "head", C.WHITE, 0.1, rise=16),
            word("ВСЁ ЭТО — ТОЛЬКО В ЗАГОЛОВКЕ", C.seg(t, c_zag, c_zag + 0.5), H * 0.76, 72, "head", C.RED, 0.1, rise=16),
            label("АВТОР БЛОГА ОШИБСЯ И В ГОДЕ СМЕРТИ КЕЙСИ — НА ДВА ГОДА", C.seg(t, c_osh, c_osh + 0.6), H * 0.90, 30, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 103 · весь путь: 1932 → 2015 → перепечатки ═════════════════════════
@scene("103")
def s103(t, dur):
    c_slovo = cue("103", "Слово «Россия»")
    c_zag = cue("103", "заголовок")
    c_fakt = cue("103", "перепечатывают как факт")
    img = foto_bg("cayce_fotostudiya.jpg", t, dur, None, dark=0.36, cx=0.4, cy=0.5, zoom=0.06, bw=True, k_grade=0.5)
    ks = [C.seg(t, c_slovo, c_slovo + 0.6), C.seg(t, c_zag - 0.2, c_zag + 0.4), C.seg(t, c_fakt - 0.3, c_fakt + 0.3)]
    lays = [label("ВОТ И ВЕСЬ ПУТЬ", C.seg(t, 0.1, 0.6), H * 0.30, 40, C.GREY_L, track=0.6),
            k.chain(["«Россия» · 1932", "заголовок · 2015", "перепечатки «как факт»"], ks, y=H * 0.5, px=40),
            label("ВОСЕМЬДЕСЯТ ТРИ ГОДА", C.seg(t, c_zag, c_zag + 0.5), H * 0.5 + 90, 30, C.GREY_L, x=W * 0.42, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 104 · с фамилией ясно · теперь дата ═════════════════════════
@scene("104")
def s104(t, dur):
    c_data = cue("104", "Теперь дата")
    c_20 = cue("104", "двадцатое марта")
    img = hron("sf31a", "sfinks_1931_b.mp4", t, 4.0, cap=("Сфинкс · кинохроника", "1931 · «Father Nile»", "Prelinger Archives · общественное достояние"), push=0.03, hand=1.5, k_grade=0.7, bw=1.0, dark=0.4, cap_k=C.seg(t, 0.5, 1.1))   # без интертитра в начале клипа
    lays = [word("С ФАМИЛИЕЙ ЯСНО", C.seg(t, 0.1, 0.7), H * 0.42, 96, "head", C.GREY_L, 0.1, rise=20),
            word("ТЕПЕРЬ ДАТА", C.seg(t, c_data, c_data + 0.5), H * 0.60, 120, "head", C.WHITE, 0.1, rise=24),
            label("ЧЕМ КОНЧИЛОСЬ ДВАДЦАТОЕ МАРТА", C.seg(t, c_20 - 0.4, c_20 + 0.2), H * 0.76, 36, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 105 · Б3 · ДАТА, КОТОРОЙ НЕ БЫЛО · шкала ═════════════════════════
@scene("105")
def s105(t, dur):
    img = hron("sf31b_105", "sfinks_1931_b.mp4", t, 0.0, cap=("Сфинкс · кинохроника", "1931 · «Father Nile»", "Prelinger Archives · общественное достояние"), push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.4, cap_k=C.seg(t, 0.3, 0.9))
    lays = list(head("ДАТА, КОТОРОЙ НЕ БЫЛО", C.seg(t, 0.1, 0.7))) + [k.shkala(C.seg(t, 0.4, 1.6), [], empty_from=None),
            label("ИДЁМ ПО СЛЕДУ · ОТ НАЧАЛА", C.seg(t, 0.8, 1.3), H * 0.52 + 70, 34, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 106 · 20 декабря 1933 · три хранилища ═════════════════════════
@scene("106")
def s106(t, dur):
    c_bim = cue("106", "Бимини, Юкатан")
    c_nast = cue("106", "Оно настоящее")
    c_net = cue("106", "в нём нет")
    base = k.map_base(k.WORLD3, "Egypt", key="w3", light=2.0)
    img = C.kb(base, t / max(dur, 1), 0.04, 0.5, 0.5)
    lays = [K.date_tag("20 ДЕКАБРЯ 1933", C.seg(t, 0.1, 0.6), sub="чтение о трёх хранилищах", px=48)]
    kk = C.seg(t, c_bim, c_bim + 0.8)
    lays.append(k.portret_center(C.seg(t, 0.2, 0.9), t, cx=W * 0.50, cy=H * 0.50, h=320, a=0.9, who="kushetka"))
    if kk > 0:
        for city, strana in (("Бимини", "The Bahamas"), ("Юкатан", "Mexico"), ("Гиза", "Egypt")):
            lays.append(k.country_layer(k.WORLD3, [strana], kk, key="w3"))
            lays.append(k.pulse(k.WORLD3, city, t, kk))
        lays.append(K.city_layer(["Бимини", "Юкатан", "Гиза"], kk, okno=k.WORLD3, px=32))
    lays.append(word("ОНО НАСТОЯЩЕЕ", C.seg(t, c_nast, c_nast + 0.5), H * 0.88, 64, "head", C.WHITE, 0.1, rise=16) if t < c_net - 0.3 else None)
    lays.append(word("ДНЯ, КОГДА ЗАЛ ОТКРОЕТСЯ, В НЁМ НЕТ", C.seg(t, c_net - 0.3, c_net + 0.3), H * 0.88, 56, "head", C.RED, 0.1, rise=16) if t >= c_net - 0.3 else None)
    lays.append(label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4))
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 107 · окно 1958–1998 · радар 1978 ═════════════════════════
@scene("107")
def s107(t, dur):
    c_okno = cue("107", "называли окно")
    c_zak = cue("107", "Окно закрылось")
    c_rad = cue("107", "работал радар")
    c_tr = cue("107", "Обычные трещины")
    img = hron("gl31_107", "giza_lyudi_1931.mp4", t, 0.0, cap=("Гиза · кинохроника", "1931 · «Father Nile»", "Prelinger Archives · общественное достояние"), push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.38, cap_k=C.seg(t, 0.3, 0.9))
    lays = [k.shkala(C.seg(t, c_okno - 0.3, c_okno + 1.2), [(0.15, "1958"), (0.5, "1978"), (0.85, "1998")], empty_from=None),
            label("ОКНО: С 1958 ПО 1998", C.seg(t, c_okno + 0.6, c_okno + 1.1), H * 0.52 + 70, 34, C.GREY_L, track=0.5) if t < c_zak else None,
            word("ОКНО ЗАКРЫЛОСЬ", C.seg(t, c_zak, c_zak + 0.5), H * 0.52 + 100, 56, "head", C.WHITE, 0.1, rise=14) if c_zak <= t < c_rad else None,
            label("1978 · РАДАР У СФИНКСА · ПУСТОТЫ · ПРОБУРИЛИ", C.seg(t, c_rad, c_rad + 0.6), H * 0.52 + 70, 34, C.GREY_L, track=0.5) if t >= c_rad else None,
            word("ОБЫЧНЫЕ ТРЕЩИНЫ В СКАЛЕ", C.seg(t, c_tr, c_tr + 0.5), H * 0.80, 64, "head", C.RED, 0.1, rise=16)]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 108 · 18 марта 2016 · блог A.R.E. · астрология ═════════════════════════
@scene("108")
def s108(t, dur):
    c_sait = cue("108", "На сайте организации")
    c_astr = cue("108", "добавляет к нему астрологию")
    c_plan = cue("108", "Расположение планет")
    c_den = cue("108", "Так появляется день")
    img = k.panel_scene(k.shot_img("shot_are2016.png", top=0), t, dur, "edgarcayce.org · блог A.R.E.", "18 марта 2016",
                        fly=(-26.0, 3.1, -8.0, 2.65), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    lays = [C.caption(*k.CAP_ARE, k=C.seg(t, 1.0, 1.6)),
            word("18 МАРТА 2016", C.seg(t, 0.2, 0.8), H * 0.90, 64, "head", C.WHITE, 0.1, rise=14) if t < c_astr else None,
            label("ЧТЕНИЕ, В КОТОРОМ СРОКА ТОЖЕ НЕТ", C.seg(t, c_sait + 1.0, c_sait + 1.5), H * 0.12, 32, C.GREY_L, track=0.5),
            word("+ АСТРОЛОГИЯ · РАСПОЛОЖЕНИЕ ПЛАНЕТ · СВОЙ РАСЧЁТ", C.seg(t, c_astr, c_astr + 0.6), H * 0.90, 48, "head", C.WHITE, 0.1, rise=14) if c_astr <= t < c_den else None,
            word("ТАК ПОЯВЛЯЕТСЯ ДЕНЬ: 20 МАРТА 2026", C.seg(t, c_den, c_den + 0.6), H * 0.90, 56, "head", C.RED, 0.1, rise=14) if t >= c_den else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 109 · это не Кейси — это астролог ═════════════════════════
@scene("109")
def s109(t, dur):
    c_astr = cue("109", "Это астролог")
    img = foto_bg("shot_are2016.png", t, dur, None, dark=0.22, cx=0.5, cy=0.3, zoom=0.08, bw=True, k_grade=0.4)
    lays = [k.portret_center(C.seg(t, 0.0, 0.6) * (1.0 - C.seg(t, c_astr - 0.3, c_astr + 0.3)), t, cx=W * 0.16, cy=H * 0.52, h=340, a=0.9, who="molodoy"),
            word("ЭТО НЕ КЕЙСИ", C.seg(t, 0.1, 0.7), H * 0.44, 120, "head", C.WHITE, 0.1, rise=24),
            word("ЭТО АСТРОЛОГ, КОТОРЫЙ ПИШЕТ О КЕЙСИ", C.seg(t, c_astr, c_astr + 0.6), H * 0.64, 72, "head", C.RED, 0.1, rise=18)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 110 · девять лет тихо · шесть дней ═════════════════════════
@scene("110")
def s110(t, dur):
    c_6 = cue("110", "за шесть дней")
    img = foto_bg("shot_tyla.png", t, dur, None, dark=0.22, cx=0.5, cy=0.3, zoom=0.08, bw=True, k_grade=0.4)
    lays = [k.shkala(C.seg(t, 0.2, 1.4), [(0.12, "2016"), (0.78, "2025")], empty_from=None),
            label("ДЕВЯТЬ ЛЕТ ДАТА ЛЕЖИТ ТИХО", C.seg(t, 0.8, 1.3), H * 0.52 + 70, 34, C.GREY_L, track=0.5),
            word("ПОТОМ — ЗА ШЕСТЬ ДНЕЙ", C.seg(t, c_6 - 0.4, c_6 + 0.2), H * 0.80, 72, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


def _press_step(sid, name, title, sub, date_word, c_word, extra=None):
    def s(t, dur):
        c = cue(sid, c_word) if c_word else 0.3
        sgn = -1.0 if sid in ("112", "114") else 1.0
        img = k.panel_scene(k.shot_img(name, top=0), t, dur, title, sub, fly=(22.0 * sgn, 3.0, 8.0 * sgn, 2.65), k_in=C.seg(t, 0.0, 0.5), back=k.PAGE1, back_key="p1")
        lays = [C.caption(title, sub, "снимок страницы", k=C.seg(t, 0.8, 1.4)),
                word(date_word, C.seg(t, 0.1, 0.6), H * 0.90, 64, "head", C.WHITE, 0.1, rise=14)]
        if extra:
            lays += extra(t, dur)
        return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.0, fi=0.3)
    return s


SCENES["111"] = _press_step("111", "shot_tyla.png", "Tyla", "14 октября 2025", "14 ОКТЯБРЯ 2025", None,
                            extra=lambda t, d: [label("БРИТАНСКИЙ РАЗВЛЕКАТЕЛЬНЫЙ САЙТ ПЕРЕСКАЗЫВАЕТ ИСТОРИЮ", C.seg(t, cue("111", "Британский"), cue("111", "Британский") + 0.6), H * 0.12, 32, C.GREY_L, track=0.4)])
SCENES["112"] = _press_step("112", "shot_unian.png", "УНИАН", "19 октября 2025", "19 ОКТЯБРЯ", None,
                            extra=lambda t, d: [label("ПЕРЕПЕЧАТЫВАЕТ УКРАИНСКОЕ АГЕНТСТВО", C.seg(t, cue("112", "перепечатывает"), cue("112", "перепечатывает") + 0.6), H * 0.12, 32, C.GREY_L, track=0.4)])
SCENES["113"] = _press_step("113", "shot_life.png", "Life.ru", "20 октября 2025", "20 ОКТЯБРЯ", None,
                            extra=lambda t, d: [label("РОССИЙСКОЕ ИЗДАНИЕ ДЕЛАЕТ ПОСЛЕДНИЙ ШАГ", C.seg(t, cue("113", "последний шаг"), cue("113", "последний шаг") + 0.6), H * 0.12, 32, C.GREY_L, track=0.4),
                                                word("«КЕЙСИ НАЗВАЛ ЭТУ ДАТУ В ТРАНСЕ»", C.seg(t, cue("113", "в трансе") - 0.6, cue("113", "в трансе")), H * 0.90, 56, "head", C.RED, 0.1, rise=14) if t >= cue("113", "в трансе") - 0.6 else None])
SCENES["114"] = _press_step("114", "shot_rambler_1027.png", "Рамблер", "27 октября 2025", "27 ОКТЯБРЯ", None,
                            extra=lambda t, d: [label("КРУПНЫЙ ПОРТАЛ ПОВТОРЯЕТ СЛОВО В СЛОВО", C.seg(t, cue("114", "Крупный портал"), cue("114", "Крупный портал") + 0.6), H * 0.12, 32, C.GREY_L, track=0.4),
                                                word("ДАЛЬШЕ СЧИТАТЬ БЕССМЫСЛЕННО", C.seg(t, cue("114", "Дальше считать"), cue("114", "Дальше считать") + 0.5), H * 0.90, 56, "head", C.GREY_L, 0.1, rise=14) if t >= cue("114", "Дальше считать") else None])


# ═════════════════════════ 115 · цепочка: чтение → астролог → пересказ → пересказ пересказа → слова пророка ═════════════════════════
@scene("115")
def s115(t, dur):
    c1 = cue("115", "Чтение без даты")
    c2 = cue("115", "Астролог")
    c3 = cue("115", "Пересказ.")
    c4 = cue("115", "Пересказ пересказа")
    c5 = cue("115", "слова спящего пророка")
    img = arhiv_fon(t, dur)
    ks = [C.seg(t, c1, c1 + 0.5), C.seg(t, c2, c2 + 0.5), C.seg(t, c3, c3 + 0.5), C.seg(t, c4, c4 + 0.5), C.seg(t, c5 - 0.4, c5 + 0.2)]
    lays = [k.chain(["чтение без даты", "астролог", "пересказ", "пересказ пересказа", "«слова спящего пророка»"], ks, y=H * 0.5, px=30, gap=46),
            label("ЧЕТЫРЕ ШАГА", C.seg(t, c4 + 0.6, c4 + 1.1), H * 0.5 + 90, 34, C.GREY_L, track=0.6)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 116 · календарь · зал не открылся ═════════════════════════
@scene("116")
def s116(t, dur):
    c_ne = cue("116", "не открылся")
    c_nik = cue("116", "Никто его не нашёл")
    c_arh = cue("116", "Ни один археолог")
    img = hron("sf31b_116", "sfinks_1931_b.mp4", t, 2.0, cap=("Сфинкс · кинохроника", "1931 · «Father Nile»", "Prelinger Archives · общественное достояние"), push=0.02, hand=1.5, k_grade=0.7, bw=1.0, dark=0.35, cap_k=C.seg(t, 0.3, 0.9))
    lays = [k.kalendar(C.seg(t, 0.1, 0.9), 1.0),
            word("ЗАЛ ЗАПИСЕЙ НЕ ОТКРЫЛСЯ", C.seg(t, c_ne - 0.3, c_ne + 0.3), H * 0.92, 56, "head", C.WHITE, 0.1, rise=16) if t < c_nik else None,
            word("НИКТО ЕГО НЕ НАШЁЛ", C.seg(t, c_nik, c_nik + 0.5), H * 0.92, 56, "head", C.WHITE, 0.1, rise=16) if c_nik <= t < c_arh else None,
            word("НИ ОДНОЙ НАХОДКИ ПОД СФИНКСОМ", C.seg(t, c_arh, c_arh + 0.5), H * 0.92, 56, "head", C.RED, 0.1, rise=16) if t >= c_arh else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 117 · документ ЦРУ · опись · пункт 15 ═════════════════════════
@scene("117")
def s117(t, dur):
    c_10 = cue("117", "Десять страниц")
    c_op = cue("117", "Это опись")
    c_15 = cue("117", "Пункт пятнадцатый")
    c_pod = cue("117", "Подпись к снимку")
    c_im = cue("117", "Имени Кейси")
    km = C.seg(t, c_15, c_15 + 0.8)
    img = k.panel_scene(k.cia_panel_img(km), t, dur, "ЦРУ · опись негативов", "форма 1952 · рассекречено 1999",
                        fly=(22.0, 3.0, 6.0, 2.62), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    lays = [C.caption(*k.CAP_CIA, k=C.seg(t, 1.0, 1.6)),
            label("ДЕСЯТЬ СТРАНИЦ · ФОРМА ДАТИРОВАНА НОЯБРЁМ 1952", C.seg(t, c_10, c_10 + 0.6), H * 0.12, 32, C.GREY_L, track=0.4),
            word("ЭТО ОПИСЬ ФОТОПЛЁНОК", C.seg(t, c_op, c_op + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=14) if t < c_15 else None,
            word("15: TEMPLE UNDER SPHINX; JULY '50", C.seg(t, c_15, c_15 + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=14) if c_15 <= t < c_pod else None,
            word("ПОДПИСЬ К СНИМКУ", C.seg(t, c_pod, c_pod + 0.5), H * 0.90, 56, "head", C.WHITE, 0.1, rise=14) if c_pod <= t < c_im else None,
            word("ИМЕНИ КЕЙСИ В ДОКУМЕНТЕ НЕТ", C.seg(t, c_im, c_im + 0.5), H * 0.90, 56, "head", C.RED, 0.1, rise=14) if t >= c_im else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 118 · второй Сфинкс · Регул ═════════════════════════
@scene("118")
def s118(t, dur):
    c_vt = cue("118", "Второй Сфинкс")
    c_reg = cue("118", "звезда Регул")
    c_pr = cue("118", "пристегнули")
    img = C.fade(foto_kb("sphinx_loc_17964.jpg", t, dur, k.CAP_SPHINX, zoom=0.05, cx=0.55, cy=0.45, bw=True), 0.4)
    lays = [word("ВТОРОЙ СФИНКС — ЗАЯВЛЕНИЕ БЕЗ РАСКОПОК", C.seg(t, c_vt, c_vt + 0.6), H * 0.42, 56, "head", C.WHITE, 0.1, rise=16),
            word("РЕГУЛ — ИЗ ДРУГОЙ ИСТОРИИ", C.seg(t, c_reg, c_reg + 0.6), H * 0.58, 56, "head", C.WHITE, 0.1, rise=16),
            label("ИЗ ЧУЖОГО ПРОРОЧЕСТВА — К КЕЙСИ ЕЁ ПРИСТЕГНУЛИ", C.seg(t, c_pr - 0.6, c_pr), H * 0.70, 32, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 119 · дата пришла и прошла · переносят ═════════════════════════
@scene("119")
def s119(t, dur):
    c_pr = cue("119", "пришла, прошла")
    c_per = cue("119", "уже переносят")
    img = hron("gp31_119", "giza_piramida_1931.mp4", t, 0.0, cap=("Гиза · кинохроника", "1931 · «Father Nile»", "Prelinger Archives · общественное достояние"), push=0.03, hand=1.5, k_grade=0.7, bw=1.0, dark=0.4, cap_k=C.seg(t, 0.5, 1.1))
    k1 = C.seg(t, c_pr, c_pr + 0.6)
    lays = [word("20 МАРТА 2026", C.seg(t, 0.1, 0.7), H * 0.46, 150, "head", C.WHITE, 0.06, rise=24),
            red_line(k1, W / 2 - 520, W / 2 + 520, H * 0.46 - 50, 10),
            label("ДАТА, КОТОРОЙ ОН НЕ НАЗЫВАЛ · ПРИШЛА · ПРОШЛА · НИЧЕГО НЕ ПРИНЕСЛА", C.seg(t, 0.5, 1.0), H * 0.60, 30, C.GREY_L, track=0.4),
            word("ЕЁ УЖЕ ПЕРЕНОСЯТ → 2027", C.seg(t, c_per - 0.3, c_per + 0.3), H * 0.78, 80, "head", C.RED, 0.1, rise=18)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 120 · остаётся счёт ═════════════════════════
@scene("120")
def s120(t, dur):
    img = C.over(k.wall(), k.wall_cards(FULL, tone=0.5)).convert("RGB")
    lays = [word("ОСТАЁТСЯ СЧЁТ", C.seg(t, 0.2, 0.8), H * 0.5 + 50, 140, "head", C.WHITE, 0.08, rise=24),
            label("ТОТ ДЛИННЫЙ СПИСОК СБЫВШЕГОСЯ", C.seg(t, 1.0, 1.5), H * 0.5 + 130, 36, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.35)


# ═════════════════════════ 121–127 · Б4 · СЧЁТ · две колонки · штампы ═════════════════════════
ROWS = [("1933 → 1936", "землетрясение в Сан-Франциско", "не было", "МИМО", C.RED),
        ("Лос-Анджелес · Сан-Франциско · Нью-Йорк", "гибель городов", "стоят", "МИМО", C.RED),
        ("1958", "смертельный луч Атлантиды", "не открыли", "МИМО", C.RED),
        ("1968", "Китай станет христианским", "не стал", "МИМО", C.RED),
        ("1998", "второе пришествие · Япония под водой", "нет", "МИМО", C.RED)]


def _doska_scene(sid, n_rows, k_stamps=None, head_text=None):
    def s(t, dur):
        img = arhiv_fon(t, dur)
        ks = [1.0] * (n_rows - 1) + [C.seg(t, 0.1, 0.6)] if n_rows > 0 else []
        ks += [0.0] * (5 - len(ks))
        stamps = [0.0] * 5
        if k_stamps:
            stamps = k_stamps(t)
        lays = list(head("СЧЁТ", 1.0)) + [m.doska(ROWS, ks, stamps, heads=("ОН НАЗВАЛ", "НА ДЕЛЕ"), y0=240, rh=118, xm=W * 0.56, stamp_px=44)]
        if head_text:
            lays.append(head_text(t))
        return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)
    return s


SCENES["121"] = _doska_scene("121", 0, head_text=lambda t: label("СНАЧАЛА ТО, ЧТО ОН НАЗЫВАЛ С ДАТАМИ · И ЧТО МОЖНО ПРОВЕРИТЬ", C.seg(t, 0.3, 0.9), H * 0.5, 36, C.GREY_L, track=0.5))
for _i, _sid in enumerate(["122", "123", "124", "125", "126"]):
    SCENES[_sid] = _doska_scene(_sid, _i + 1)


@scene("127")
def s127(t, dur):
    cs = []
    import timing  # noqa — чтобы не зависеть от повторов слова «Мимо», удары равномерно по длине реплики
    v0 = C.scene_info("127")["insert"]
    L = dur - v0
    for i in range(5):
        c = v0 + L * (0.05 + i * 0.19)
        cs.append(C.seg(t, c, c + 0.35))
    return _doska_scene("127", 5, k_stamps=lambda tt: cs)(t, dur)


# ═════════════════════════ 128 · список поклонников — нет страницы ═════════════════════════
@scene("128")
def s128(t, dur):
    c_beda = cue("128", "общая беда")
    c_nom = cue("128", "не прикладывают номер")
    c_str = cue("128", "Нет страницы")
    c_per = cue("128", "Есть только пересказ")
    img = foto_bg("cayce_fotostudiya.jpg", t, dur, None, dark=0.34, cx=0.6, cy=0.5, zoom=0.05, bw=True, k_grade=0.5)
    lays = list(head("СПИСОК ПОКЛОННИКОВ", C.seg(t, 0.1, 0.7))) + [C.alpha(k.schet_list(7, 1.0, px=36, y=150), 0.6 if t < c_beda else 0.3),
            label("У ЭТИХ ПУНКТОВ ОБЩАЯ БЕДА", C.seg(t, c_beda, c_beda + 0.5), H * 0.5 + 30, 34, C.GREY_L, x=W * 0.70, track=0.5),
            word("НОМЕРА ЧТЕНИЯ НЕТ", C.seg(t, c_nom, c_nom + 0.5), H * 0.5 + 110, 60, "head", C.WHITE, 0.1, x=W * 0.70, rise=14),
            word("НЕТ СТРАНИЦЫ", C.seg(t, c_str, c_str + 0.5), H * 0.5 + 190, 60, "head", C.WHITE, 0.1, x=W * 0.70, rise=14),
            word("ТОЛЬКО ПЕРЕСКАЗ", C.seg(t, c_per, c_per + 0.5), H * 0.5 + 280, 72, "head", C.RED, 0.1, x=W * 0.70, rise=14)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 129 · Кумран — один на четырнадцать тысяч ═════════════════════════
@scene("129")
def s129(t, dur):
    c_ed = cue("129", "единственный случай")
    c_odin = cue("129", "Один.")
    img = foto_kb("qumran_ruiny.jpg", t, dur, ("Кумран · руины поселения ессеев", "фото Денниса Джарвиса", "CC BY-SA 2.0"), zoom=0.07, cx=0.5, cy=0.5, bw=False, k_grade=0.5)
    img = C.fade(img, 0.7)
    lays = [word("КУМРАН", C.seg(t, 0.2, 0.8), H * 0.14, 72, "head", C.WHITE, 0.1, rise=18),
            label("ЕДИНСТВЕННЫЙ СЛУЧАЙ, КОТОРЫЙ СПРАВОЧНИКИ НАЗЫВАЮТ ПОДТВЕРЖДЕНИЕМ", C.seg(t, c_ed, c_ed + 0.6), H * 0.14 + 60, 30, C.GREY_L, track=0.4),
            k.schet(1, C.seg(t, c_odin, c_odin + 0.6), label_bottom="на четырнадцать тысяч чтений", cx=W / 2, cy=H * 0.60, px=260)]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 130 · Бимини — люди или море · деловые связи ═════════════════════════
@scene("130")
def s130(t, dur):
    c_68 = cue("130", "нашли в шестьдесят восьмом")
    c_dve = cue("130", "две вещи")
    c_more = cue("130", "люди или море")
    c_del = cue("130", "деловые связи")
    img = C.fade(foto_kb("bimini_nasa.jpg", t, dur, ("Бимини · Багамы · снимок со спутника", "NASA / USGS", "общественное достояние"), zoom=0.08, cx=0.42, cy=0.42, bw=False, k_grade=0.4), 0.65)
    lays = [word("БИМИНИ · 1968", C.seg(t, 0.2, 0.8), H * 0.14, 72, "head", C.WHITE, 0.1, rise=18),
            label("КРИТИКИ НАПОМИНАЮТ ДВЕ ВЕЩИ", C.seg(t, c_dve, c_dve + 0.5), H * 0.14 + 60, 32, C.GREY_L, track=0.5),
            word("КТО СЛОЖИЛ ПЛИТЫ: ЛЮДИ ИЛИ МОРЕ?", C.seg(t, c_more - 0.6, c_more), H * 0.56, 56, "head", C.WHITE, 0.1, rise=16),
            word("ДЕЛОВЫЕ СВЯЗИ С ВЛАДЕЛЬЦАМИ ЗЕМЛИ — ЕЩЁ ДО ЧТЕНИЙ", C.seg(t, c_del - 0.5, c_del + 0.1), H * 0.70, 48, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 131 · счёт выходит такой ═════════════════════════
@scene("131")
def s131(t, dur):
    c_god = cue("131", "называл год")
    c_str = cue("131", "нет страницы")
    img = foto_bg("are_stroyka.jpg", t, dur, ("Стройка здания A.R.E.", "Вирджиния-Бич, 1928 · архив фонда", "edgarcayce.org"), dark=0.3, cx=0.5, cy=0.5, zoom=0.06, bw=True, k_grade=0.5)
    lays = [label("СЧЁТ ВЫХОДИТ ТАКОЙ", C.seg(t, 0.1, 0.6), H * 0.28, 40, C.GREY_L, track=0.6),
            word("ТАМ, ГДЕ ОН НАЗЫВАЛ ГОД, — ОШИБАЛСЯ", C.seg(t, c_god - 0.5, c_god + 0.1), H * 0.46, 64, "head", C.WHITE, 0.1, rise=16),
            word("ТАМ, ГДЕ ЗАСЧИТЫВАЮТ ПОПАДАНИЕ, — НЕТ СТРАНИЦЫ", C.seg(t, c_str - 0.5, c_str + 0.1), H * 0.64, 64, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 132 · как это работает ═════════════════════════
@scene("132")
def s132(t, dur):
    c_otv = cue("132", "есть ответ")
    img = foto_bg("kushetka_are.jpg", t, dur, ("Та самая кушетка", "библиотека A.R.E., Вирджиния-Бич", "edgarcayce.org"), dark=0.4, cx=0.4, cy=0.5, zoom=0.08, bw=False, k_grade=0.5)
    lays = [word("КАК ЖЕ ТОГДА ЭТО РАБОТАЕТ?", C.seg(t, 0.1, 0.7), H * 0.46, 90, "head", C.WHITE, 0.1, rise=20),
            label("У КРИТИКОВ ЕСТЬ ОТВЕТ", C.seg(t, c_otv - 0.4, c_otv + 0.2), H * 0.62, 40, C.GREY_L, track=0.6)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 133 · Б5 · МЕТОД · Гарднер · книги ═════════════════════════
@scene("133")
def s133(t, dur):
    c_gard = cue("133", "Мартин Гарднер")
    c_kn = cue("133", "В книгах")
    c_per = cue("133", "Он это пересказывал")
    img = foto_bg("cayce_fotostudiya.jpg", t, dur, None, dark=0.26, cx=0.5, cy=0.5, zoom=0.05, bw=True, k_grade=0.5)
    pg = V.portret("gardner.jpg", 300, 380, ["Мартин Гарднер", "1979 · CC BY-SA 3.0"], bw=True, cy_crop=0.1)
    lays = list(head("МЕТОД", C.seg(t, 0.1, 0.7))) + [k.books(C.seg(t, c_kn, c_kn + 1.6), cx=W * 0.36),
            V.portret_layer(pg, W * 0.90, H * 0.30, C.seg(t, c_gard - 0.3, c_gard + 0.5), ang=2.0),
            word("МАРТИН ГАРДНЕР", C.seg(t, c_gard, c_gard + 0.5), H * 0.36, 72, "head", C.WHITE, 0.1, x=W * 0.72, rise=16),
            label("ОДИН ИЗ ГЛАВНЫХ РАЗОБЛАЧИТЕЛЕЙ XX ВЕКА", C.seg(t, c_gard + 0.4, c_gard + 0.9), H * 0.36 + 56, 28, C.GREY_L, x=W * 0.72, track=0.4),
            label("ВСЁ, ЧТО ОН ГОВОРИЛ ВО СНЕ, МОЖНО БЫЛО ПРОЧИТАТЬ НАЯВУ", C.seg(t, c_kn - 0.4, c_kn + 0.2), H * 0.56, 28, C.GREY_L, x=W * 0.72, track=0.3),
            word("ОН ЭТО НЕ ОТКРЫВАЛ — ОН ЭТО ПЕРЕСКАЗЫВАЛ", C.seg(t, c_per - 0.5, c_per + 0.1), H * 0.90, 52, "head", C.RED, 0.1, rise=14)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 134 · Рэнди · язык оговорок ═════════════════════════
@scene("134")
def s134(t, dur):
    c_r = cue("134", "Джеймс Рэнди")
    c1 = cue("134", "«Возможно»")
    c2 = cue("134", "«Я чувствую»")
    c3 = cue("134", "«Может быть»")
    c_ne = cue("134", "нельзя поймать")
    img = foto_bg("kushetka_are.jpg", t, dur, None, dark=0.3, cx=0.4, cy=0.5, zoom=0.06, bw=True, k_grade=0.5)
    pr = V.portret("randi.jpg", 340, 430, ["Джеймс Рэнди", "фото JREF · CC BY-SA 3.0"], bw=True, cy_crop=0.1)
    lays = [V.portret_layer(pr, W * 0.16, H * 0.48, C.seg(t, c_r - 0.3, c_r + 0.5), ang=-2.5),
            word("ДЖЕЙМС РЭНДИ", C.seg(t, c_r, c_r + 0.5), H * 0.22, 72, "head", C.WHITE, 0.1, rise=16),
            label("ОБРАТИЛ ВНИМАНИЕ НА ЯЗЫК", C.seg(t, c_r + 0.4, c_r + 0.9), H * 0.22 + 56, 30, C.GREY_L, track=0.5),
            word("«ВОЗМОЖНО»", C.seg(t, c1, c1 + 0.4), H * 0.40, 72, "head", C.GREY_L, 0.1, rise=14),
            word("«Я ЧУВСТВУЮ»", C.seg(t, c2, c2 + 0.4), H * 0.51, 72, "head", C.GREY_L, 0.1, rise=14),
            word("«МОЖЕТ БЫТЬ»", C.seg(t, c3, c3 + 0.4), H * 0.62, 72, "head", C.GREY_L, 0.1, rise=14),
            word("ТАКУЮ ФРАЗУ НЕЛЬЗЯ ПОЙМАТЬ НА ОШИБКЕ", C.seg(t, c_ne - 0.5, c_ne + 0.1), H * 0.80, 56, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 135 · Никелл · не проверял никто ═════════════════════════
@scene("135")
def s135(t, dur):
    c_n = cue("135", "Джо Никелл")
    c_nik = cue("135", "не проверял никто")
    c_diag = cue("135", "часть своих диагнозов")
    img = foto_bg("cayce_fotostudiya.jpg", t, dur, None, dark=0.26, cx=0.4, cy=0.5, zoom=0.05, bw=True, k_grade=0.5)
    pn = V.portret("nickell.jpg", 320, 420, ["Джо Никелл", "2018 · CC BY-SA 4.0"], bw=True, cy_crop=0.1)
    lays = [V.portret_layer(pn, W * 0.86, H * 0.46, C.seg(t, 0.1, 0.8), ang=2.0),
            word("ДЖО НИКЕЛЛ", C.seg(t, c_n, c_n + 0.5), H * 0.26, 72, "head", C.WHITE, 0.1, rise=16),
            word("В СТРОГИХ УСЛОВИЯХ ЕГО НЕ ПРОВЕРЯЛ НИКТО", C.seg(t, c_nik - 0.6, c_nik), H * 0.48, 64, "head", C.WHITE, 0.1, rise=16),
            label("ЧАСТЬ ДИАГНОЗОВ — ЛЮДЯМ, КОТОРЫХ К ЭТОМУ ЧАСУ УЖЕ НЕ БЫЛО В ЖИВЫХ", C.seg(t, c_diag + 0.4, c_diag + 1.0), H * 0.66, 30, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 136 · 28 из 14 246 · две десятых процента ═════════════════════════
@scene("136")
def s136(t, dur):
    c_28 = cue("136", "двадцать восемь")
    c_14 = cue("136", "четырнадцати тысяч")
    c_pr = cue("136", "Две десятых процента")
    img = foto_bg("cayce_gertruda.jpg", t, dur, None, dark=0.22, cx=0.5, cy=0.3, zoom=0.05, bw=True, k_grade=0.5)
    lays = [label("ГЛАВНАЯ ЦИФРА · ЧТЕНИЙ О МИРОВЫХ СОБЫТИЯХ", C.seg(t, 0.2, 0.8), H * 0.22, 34, C.GREY_L, track=0.5),
            k.schet(28, C.seg(t, c_28, c_28 + 1.0), cx=W * 0.34, cy=H * 0.48, px=260, color=C.RED),
            label("ИЗ", C.seg(t, c_14 - 0.2, c_14 + 0.3), H * 0.48 + 90, 44, C.GREY_L, x=W * 0.5, track=0.6),
            k.schet(14246, C.seg(t, c_14, c_14 + 1.2), cx=W * 0.70, cy=H * 0.48, px=200),
            word("0,2 %", C.seg(t, c_pr, c_pr + 0.6), H * 0.84, 120, "head", C.WHITE, 0.06, rise=20)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 137 · сорок лет растирок ═════════════════════════
@scene("137")
def s137(t, dur):
    c_pom = cue("137", "А помнят его")
    c_dop = cue("137", "дописали")
    img = k.page_view(k.R442_PAGE, 6.0, 1.5, [], key="p442", light=0.6)
    img = C.fade(img, 0.5)
    lays = [C.caption(*k.CAP_442, k=C.seg(t, 0.3, 0.9)),
            word("СОРОК ЛЕТ — РЕЦЕПТЫ РАСТИРОК", C.seg(t, 0.2, 0.8), H * 0.42, 72, "head", C.WHITE, 0.1, rise=18),
            word("ПОМНЯТ — ПО ДВУМ ДЕСЯТЫМ ПРОЦЕНТА", C.seg(t, c_pom, c_pom + 0.6), H * 0.58, 64, "head", C.WHITE, 0.1, rise=16),
            word("И ПО ТОМУ, ЧТО К НИМ ДОПИСАЛИ", C.seg(t, c_dop - 0.5, c_dop + 0.1), H * 0.74, 64, "head", C.RED, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 138 · пророк прав всегда ═════════════════════════
@scene("138")
def s138(t, dur):
    c_pred = cue("138", "как предупреждение")
    c_luch = cue("138", "Лучшее из них")
    c_poz = cue("138", "Это позиция")
    c_prav = cue("138", "пророк прав всегда")
    img = foto_bg("cayce_gertruda.jpg", t, dur, ("Эдгар и Гертруда Кейси", "около 1903 · архив фонда A.R.E.", "edgarcayce.org"), dark=0.3, cx=0.5, cy=0.3, zoom=0.06, bw=True, k_grade=0.5)
    lays = [label("У ПОКЛОННИКОВ СВОЙ ОТВЕТ", C.seg(t, 0.2, 0.7), H * 0.24, 40, C.GREY_L, track=0.6),
            word("ПРОРОЧЕСТВО — ЭТО ПРЕДУПРЕЖДЕНИЕ", C.seg(t, c_pred - 0.5, c_pred + 0.1), H * 0.42, 64, "head", C.WHITE, 0.1, rise=16),
            word("ЛУЧШЕЕ — ТО, ЧТО НЕ СБЫЛОСЬ", C.seg(t, c_luch, c_luch + 0.5), H * 0.56, 64, "head", C.WHITE, 0.1, rise=16),
            label("ЭТО ПОЗИЦИЯ · С НЕЙ НЕЛЬЗЯ СПОРИТЬ", C.seg(t, c_poz, c_poz + 0.5), H * 0.70, 34, C.GREY_L, track=0.5),
            word("ПРИ НЕЙ ПРОРОК ПРАВ ВСЕГДА", C.seg(t, c_prav - 0.5, c_prav + 0.1), H * 0.86, 80, "head", C.RED, 0.1, rise=18)]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 139–143 · ФИНАЛ · карточки снимаются ═════════════════════════
def _removal(sid, keep, line, c_word, px=64):
    """keep — какие карточки ещё на стене (k=1), снимаемая уходит за время сцены"""
    def s(t, dur):
        gone = [n for n in range(1, 6) if n not in keep]
        ks = {n: 1.0 for n in keep}
        if gone:
            kr = C.seg(t, 0.3, 1.2)
            ks[gone[-1]] = 1.0 - kr
        img = C.over(k.wall(), k.wall_cards(ks, tone=0.75)).convert("RGB")
        c = cue(sid, c_word)
        lays = [word(line, C.seg(t, c, c + 0.5), H * 0.90, px, "head", C.WHITE, 0.1, rise=14)]
        return fin(C.over(img, *lays), t, dur, vig=0.35)
    return s


@scene("139")
def s139(t, dur):
    c_sn = cue("139", "Снимем со стены")
    img = C.over(k.wall(), k.wall_cards(FULL, tone=0.85, names={n: 1.0 for n in range(1, 6)})).convert("RGB")
    lays = [word("СНИМЕМ СО СТЕНЫ ВСЁ, ЧТО НЕ ВЫДЕРЖАЛО ПРОВЕРКИ", C.seg(t, c_sn, c_sn + 0.6), H * 0.90, 48, "head", C.WHITE, 0.1, rise=14)]
    return fin(C.over(img, *lays), t, dur, vig=0.35)


SCENES["140"] = _removal("140", [1, 2, 3, 4, 5], "ФАМИЛИЯ — ВПИСАЛ БЛОГ В 2015-М", "Её вписал")
SCENES["141"] = _removal("141", [1, 2, 3, 5], "СИБИРСКИЙ ЛИДЕР — ПЕРЕСКАЗ 2010 ГОДА БЕЗ СТРАНИЦЫ", "Пересказ десятого")
SCENES["142"] = _removal("142", [1, 3, 5], "ДВАДЦАТОЕ МАРТА — РАСЧЁТ АСТРОЛОГА", "Расчёт астролога")
SCENES["143"] = _removal("143", [1, 3], "ДВАДЦАТЬ СЕДЬМОЙ ГОД — НОМЕР КЛИЕНТА", "Номер клиента")


# ═════════════════════════ 144 · одна страница · 22 июня 1944 ═════════════════════════
@scene("144")
def s144(t, dur):
    c_odna = cue("144", "Одна страница")
    c_date = cue("144", "Двадцать второе июня")
    c_nad = cue("144", "надежда мира")
    c_ne = cue("144", "Не от власти")
    c_lud = cue("144", "От людей")
    c_god = cue("144", "понадобятся годы")

    def a_wall(tt, d):
        ks = {1: 1.0, 3: 1.0 - C.seg(tt, 0.2, 1.0)}
        img = C.over(k.wall(), k.wall_cards(ks, tone=0.85)).convert("RGB")
        return C.over(img, word("ЧТО ОСТАЁТСЯ?", C.seg(tt, 0.3, 0.9), H * 0.90, 64, "head", C.WHITE, 0.1, rise=14)).convert("RGB")

    def b_page(tt, d):
        marks = [(4, "22nd day of June, 1944", C.seg(tt, c_date - c_odna, c_date - c_odna + 0.7))]
        img = k.page_view(k.PAGE1, 3.5, 1.55, marks, drift=(0.0, 4.0 * math.sin(tt * 0.3)), key="p1")
        lays = [C.caption(*k.CAP_R29, k=C.seg(tt, 0.3, 0.9)),
                word("ОДНА СТРАНИЦА", C.seg(tt, 0.0, 0.5), H * 0.90, 64, "head", C.WHITE, 0.1, rise=14) if tt < c_ne - c_odna else None,
                label("НЕ ОТ ВЛАСТИ · НЕ ОТ ВОЖДЯ", C.seg(tt, c_ne - c_odna, c_ne - c_odna + 0.5), H * 0.12, 34, C.GREY_L, track=0.5),
                word("ОТ ЛЮДЕЙ, КОТОРЫЕ НАУЧАТСЯ ЖИТЬ РАДИ БЛИЖНЕГО", C.seg(tt, c_lud - c_odna, c_lud - c_odna + 0.6), H * 0.90, 48, "head", C.WHITE, 0.1, rise=14) if tt >= c_ne - c_odna else None]
        return C.over(img, *[l for l in lays if l is not None]).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_wall), (c_odna, b_page)], dur)
    return fin(fn(tt, d), t, dur, vig=0.25)


# ═════════════════════════ 145 · это он сказал · страница существует ═════════════════════════
@scene("145")
def s145(t, dur):
    c_su = cue("145", "Страница существует")
    marks = [(8, "Russia comes again the hope of the world.", C.seg(t, 0.2, 0.9))]
    img = k.page_view(k.PAGE_R, 8.0, 1.72, marks, key="pr")
    lays = [C.caption(*k.CAP_R29, k=1.0),
            word("ЭТО ОН СКАЗАЛ", C.seg(t, 0.1, 0.7), H * 0.90, 72, "head", C.WHITE, 0.1, rise=16) if t < c_su else None,
            word("СТРАНИЦА СУЩЕСТВУЕТ", C.seg(t, c_su, c_su + 0.5), H * 0.90, 72, "head", C.WHITE, 0.1, rise=16) if t >= c_su else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.25)


# ═════════════════════════ 146 · под его именем ещё напишут ═════════════════════════
@scene("146")
def s146(t, dur):
    c1 = cue("146", "Берут страницу без срока")
    c2 = cue("146", "Добавляют расчёт")
    c3 = cue("146", "Потом пересказ")
    c4 = cue("146", "Потом заголовок")
    c5 = cue("146", "чего на странице не было")
    img = foto_bg("kushetka_are.jpg", t, dur, None, dark=0.26, cx=0.5, cy=0.5, zoom=0.05, bw=True, k_grade=0.5)
    lays = [label("ПОД ЕГО ИМЕНЕМ ЕЩЁ НАПИШУТ МНОГО СТРОК", C.seg(t, 0.2, 0.7), H * 0.26, 34, C.GREY_L, track=0.5),
            label("ТЕПЕРЬ ВЫ ЗНАЕТЕ, КАК ЭТО ДЕЛАЕТСЯ", C.seg(t, c1 - 1.0, c1 - 0.4), H * 0.26 + 46, 34, C.GREY_L, track=0.5),
            k.chain(["страница без срока", "расчёт", "пересказ", "заголовок"], [C.seg(t, c1, c1 + 0.5), C.seg(t, c2, c2 + 0.5), C.seg(t, c3, c3 + 0.5), C.seg(t, c4, c4 + 0.5)], y=H * 0.52, px=36, gap=56),
            word("В ЗАГОЛОВКЕ — ТО, ЧЕГО НА СТРАНИЦЕ НЕ БЫЛО", C.seg(t, c5 - 0.6, c5), H * 0.80, 60, "head", C.RED, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 147 · слово years подчёркнуто · срока он не назвал ═════════════════════════
@scene("147")
def s147(t, dur):
    c_sr = cue("147", "Срока он не назвал")
    c_ost = cue("147", "Всё остальное")
    marks = [(7, "years", C.seg(t, 0.3, 0.9))]
    img = k.page_view(k.PAGE_R, 7.0, 2.0, marks, key="pr")
    img = C.fade(img, 1 - 0.5 * C.seg(t, c_ost, c_ost + 0.6))
    lays = [C.caption(*k.CAP_R29, k=1.0),
            word("СРОКА ОН НЕ НАЗВАЛ", C.seg(t, c_sr, c_sr + 0.5), H * 0.88, 72, "head", C.WHITE, 0.1, rise=16) if t < c_ost else None,
            word("ВСЁ ОСТАЛЬНОЕ ДОПИСАЛИ ЗА НЕГО", C.seg(t, c_ost, c_ost + 0.6), H * 0.88, 72, "head", C.RED, 0.1, rise=16) if t >= c_ost else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.25, fo=0.8)


# ═════════════════════════ 148 · голос Кейси «See?» · титры источников ═════════════════════════
@scene("148")
def s148(t, dur):
    img = black()
    lays = []
    if t < 4.0:
        cur = k.krivaya(t, 90.6, 1.5, y=H * 0.5, h=120, window=4.0)
        lays.append(C.alpha(cur, 1 - C.seg(t, 3.0, 4.0)))
    else:
        lays.append(k.titry_layer(t - 4.0, dur - 4.0))
    return C.finish(C.over(img, *lays), t, dur, fi=0.0, fo=1.0, grain_k=0.03, vig=0.0)

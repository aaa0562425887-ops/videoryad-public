#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Фильм «Будущее Путина и России 2027. Что предсказал Мессинг» — часть первая, блоки А0–А2, сцены 01–23.

Правила: план ≤5 с (карты и отрисовка — исключение), поля 96/54, без субтитров, подписи честные
(место · дата · источник), подпись-источник рассказа («рассказывают», «по ролику канала „Мой СССР“»,
«по рассказу самого Мессинга», «по легенде») — обязательна там, где стоит в тексте.
Сквозные предметы: стальной конверт, три красные папки, счётчик дней до 1 января 2027.
"""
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

# ── архив
U39 = "video/u39_poland.mp4"          # Universal Newsreel 04.09.1939, кусок с 28 с: танки, войска, самолёты над Польшей
H33 = "video/h33_parad.mp4"           # Universal Newsreel 16.03.1933: парад НСДАП в Берлине под дождём
POTS = "video/pots_stalin.mp4"        # Потсдам, июль 1945: Сталин (ВМС США)
BREZH = "video/brezh_1973.webm"        # Брежнев подписывает соглашения, Вашингтон 1973 (Nixon Library)
EVA = "video/hitler_kids.webm"          # плёнка Евы Браун: Гитлер на террасе (NARA)
CAP_U39 = ("Польша", "сентябрь 1939", "Universal Newsreel · общественное достояние")
CAP_H33 = ("Берлин", "март 1933", "Universal Newsreel · общественное достояние")
CAP_POTS = ("Сталин · Потсдам", "июль 1945", "ВМС США · общественное достояние")
CAP_BREZH = ("Леонид Брежнев", "Вашингтон · 1973", "Nixon Library · общественное достояние")
CAP_EVA = ("Гитлер · Бергхоф", "плёнка Евы Браун · 1940-е", "NARA · общественное достояние")
CAP_LUB = ("Лубянка", "Москва", "фото A. Savin · CC BY-SA 3.0")
CAP_MESS = ("Вольф Мессинг", "фотография · около 1960", "Wikimedia Commons · CC BY-SA 4.0")
CAP_GORA = ("Гура-Кальвария", "памятная доска на доме Мессинга", "фото P. Strębski · CC BY-SA 4.0")
CAP_WAR = ("Варшава", "сентябрь 1939", "фото Julien Bryan · общественное достояние")
CAP_WAR2 = ("Варшава", "сентябрь 1939", "Центральное фотоагентство · общественное достояние")
CAP_BUG = ("Река Буг", "", "фото SkyMaja · CC BY-SA 4.0")
CAP_BERIA = ("Лаврентий Берия", "1938", "Wikimedia Commons · общественное достояние")
CAP_STALIN = ("Иосиф Сталин", "", "Wikimedia Commons · общественное достояние")
CAP_FUN = ("Похороны Сталина", "Москва · март 1953", "Wikimedia Commons · общественное достояние")
CAP_KREML = ("Кремль", "", "фото Andrey Korzun · CC BY-SA 4.0")
CAP_HITLER = ("Адольф Гитлер", "Клагенфурт · 1938", "Bundesarchiv · CC BY-SA 3.0 de")
POD_SSSR = "по ролику канала «Мой СССР»"
POD_RASSK = "рассказывают"
POD_MEM = "по рассказу самого Мессинга · мемуары 1965 года"
POD_LEG = "по легенде"

EUROPE = K.Okno(lon=(-11.0, 42.0), lat=(34.5, 61.0))
POL = K.Okno(lon=(12.0, 32.0), lat=(47.5, 56.0))
POL2 = K.Okno(lon=(17.5, 27.5), lat=(49.6, 54.6))
K.CITIES.update({"Варшава": (21.01, 52.23), "Берлин": (13.40, 52.52), "Гура-Кальвария": (21.21, 51.98), "Москва": (37.62, 55.75),
                 "Буг": (23.60, 52.10), "Брест": (23.70, 52.10)})


def bg(seed=9, tone=(12, 12, 14), t=0.0, d=1.0, zoom=0.03):
    return C.kb(dark_bg(seed, tone), t / max(d, 0.1), zoom, 0.5, 0.5)


def fin(img, t, dur, vig=0.3, fo=0.0, fi=0.0):
    return C.finish(C.grain(img.convert("RGB"), t, 0.035), t, dur, fi=fi, fo=fo, grain_k=0.0, vig=vig)


def map_light(base, k=1.7):
    return Image.fromarray(np.clip(np.asarray(base, np.float32) * k, 0, 255).astype(np.uint8), "RGB")


# ═════════════════════════ 01 · ХУК · чёрный экран · счётчик ═════════════════════════
@scene("01")
def s01(t, dur):
    c_chel = cue("01", "Человек с холодными")
    c_ot = cue("01", "От его решения")
    c_27 = cue("01", "две тысячи двадцать седьмой")

    def a_counter(tt, d):
        img = black()
        k = C.seg(tt, 0.1, 1.2)
        lays = [schetchik(film_t("01", t), k, px=150), pod(m.PARA["a"][0][:0] + "рассказывают", C.seg(tt, 1.3, 1.8))]
        return C.over(img, *lays).convert("RGB")

    def b_eyes(tt, d):
        img = black()
        k = C.seg(tt, 0.0, 0.5)
        lays = [schetchik(film_t("01", t), 1.0, px=150, a=0.35, label_k=0.0), pod("рассказывают", 1.0),
                word("ЧЕЛОВЕК С ХОЛОДНЫМИ", k, H * 0.26, 84, "head", C.WHITE, 0.1, rise=24),
                word("ГОЛУБЫМИ ГЛАЗАМИ", C.seg(tt, 0.5, 1.0), H * 0.26 + 100, 84, "head", C.WHITE, 0.1, rise=24),
                label("ВОЙНА  ·  МИР", C.seg(tt, 3.2, 3.7), H * 0.80, 40, C.GREY_L, track=0.5)]
        return C.over(img, *lays).convert("RGB")

    def c_2027(tt, d):
        img = black()
        k = C.seg(tt, 0.0, 0.9)
        lays = [schetchik(film_t("01", t), 1.0, px=150, a=0.25 * (1 - C.seg(tt, 0.0, 0.6)), label_k=0.0), pod("рассказывают", 1.0),
                V.cifry(k, t, px=440, text="2027", glow=1.0 if k >= 1 else 0.6 * k)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_counter), (c_chel, b_eyes), (c_27, c_2027)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.04, vig=0.0)


# ═════════════════════════ 02 · Вольф Мессинг · умер больше полувека назад ═════════════════════════
@scene("02")
def s02(t, dur):
    c_chel = cue("02", "Человеку, который")
    img = foto_kb("foto/messing_portrait_1960.jpg", t, dur, CAP_MESS, zoom=0.08, cy=0.3, bw=True)
    img = m.bottom_shade(img, 360, 0.55)
    img = C.over(img, V.cifry(1.0, t, px=440, a=0.3 * (1 - C.seg(t, 0.0, 0.8)), glow=0.3)).convert("RGB")
    lays = [word("ВОЛЬФ МЕССИНГ", C.seg(t, 0.5, 1.0), H * 0.80, 96, "head", C.WHITE, 0.1, rise=24),
            label("1899 — 1974", C.seg(t, c_chel, c_chel + 0.5), H * 0.80 + 60, 40, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.35)


# ═════════════════════════ 03 · Лубянка · хранилище · стальной конверт ═════════════════════════
@scene("03")
def s03(t, dur):
    c_lub = cue("03", "Лубянка")
    c_dver = cue("03", "хранилище")
    c_arch = cue("03", "архивист")
    c_nadp = cue("03", "На нём надпись")
    c_surg = cue("03", "Сургуч")
    c_pech = cue("03", "И личная печать")

    def a_lub(tt, d):
        img = foto_kb("foto/lubyanka.jpg", tt, d, CAP_LUB, zoom=0.07, cy=0.45, k_grade=0.8)
        lays = [pod(POD_SSSR, C.seg(tt, 0.2, 0.7)), word("МОСКВА. ЛУБЯНКА", C.seg(tt, c_lub - 0.2, c_lub + 0.3), H * 0.80, 80, "head", C.WHITE, 0.12, rise=22)]
        return C.over(img, *lays).convert("RGB")

    def b_door(tt, d):
        # дверь с тремя замками — плоская графика
        img = bg(21, (10, 10, 12), tt, d)
        lay = C.layer()
        dr = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, 0.0, 0.8)
        kk = C.out_cubic(k)
        dw, dh = 520, 760
        x0, y0 = W / 2 - dw / 2, H * 0.55 - dh / 2 + (1 - kk) * 40
        a = int(255 * k)
        dr.rounded_rectangle([x0 * s, y0 * s, (x0 + dw) * s, (y0 + dh) * s], radius=8 * s, fill=(74, 76, 84, a), outline=(140, 142, 150, a), width=4 * s)
        dr.rectangle([(x0 + 40) * s, (y0 + 40) * s, (x0 + dw - 40) * s, (y0 + dh - 40) * s], outline=(110, 112, 120, a), width=3 * s)
        for i in range(3):
            kl = C.seg(tt, 0.9 + i * 0.35, 1.2 + i * 0.35)
            if kl > 0:
                yy = y0 + 250 + i * 120
                al = int(255 * kl)
                dr.ellipse([(x0 + dw - 120) * s, (yy - 28) * s, (x0 + dw - 64) * s, (yy + 28) * s], fill=(30, 30, 34, al), outline=C.RED + (al,), width=4 * s)
                dr.rectangle([(x0 + dw - 100) * s, (yy - 6) * s, (x0 + dw - 84) * s, (yy + 16) * s], fill=C.RED + (al,))
        lays = [C.done(lay), pod(POD_SSSR, 1.0), label("ХРАНИЛИЩЕ · СТАЛЬНАЯ ДВЕРЬ · ТРИ ЗАМКА", C.seg(tt, 1.6, 2.1), H - 120, 30)]
        return C.over(img, *lays).convert("RGB")

    def c_env(tt, d):
        img = bg(22, (12, 12, 14), tt, d)
        kt = C.seg(tt, c_nadp - c_arch, c_nadp - c_arch + 2.0)
        ks = C.seg(tt, c_surg - c_arch, c_surg - c_arch + 0.5)
        tex = konvert(880, 540, 0.0, False, "ВСКРЫТЬ НЕ РАНЕЕ 2025", seal=ks > 0, text_k=kt)
        lays = [konvert_layer(tex, W / 2, H * 0.54, C.seg(tt, 0.0, 0.9)), pod(POD_SSSR, 1.0),
                label("26 ЯНВАРЯ 2025", C.seg(tt, 0.6, 1.1), 150, 44, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.6, 1.1), SAFE_X, SAFE_X + 70, 164, 3)]
        kp = C.seg(tt, c_pech - c_arch, c_pech - c_arch + 0.5)
        if kp > 0:
            lays.append(label("ЛИЧНАЯ ПЕЧАТЬ ЛЕОНИДА БРЕЖНЕВА", kp, H - 120, 30, C.WHITE))
        img = C.over(img, *lays).convert("RGB")
        return flash(img, tt - (c_surg - c_arch), 0.08, 0.3) if tt >= c_surg - c_arch else img

    fn, tt, d = shots(t, [(0.0, a_lub), (c_dver, b_door), (c_arch, c_env)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 04 · записи 1974 · город на Неве · ПУТЬ → ПУТИН ═════════════════════════
@scene("04")
def s04(t, dur):
    c_74 = cue("04", "в семьдесят четвёртом")
    c_gorod = cue("04", "Город на Неве")
    c_sl = cue("04", "Служба в органах")
    c_fam = cue("04", "И фамилия")
    c_put = cue("04", "От слова")
    c_end = C.scene_info("04")["dur"]
    img = bg(23, (12, 12, 14), t, dur)
    lays = [pod(POD_SSSR, 1.0)] + head("ЗАПИСИ 1974 ГОДА", C.seg(t, c_74, c_74 + 0.5))
    rows = [("ГОРОД НА НЕВЕ", c_gorod), ("СЛУЖБА В ОРГАНАХ", c_sl), ("ФАМИЛИЯ, СВЯЗАННАЯ С ДОРОГОЙ", c_fam)]
    for i, (txt, c) in enumerate(rows):
        k = C.seg(t, c, c + 0.5)
        if k > 0:
            kk = C.out_cubic(k)
            lays.append(C.text_layer(["0%d" % (i + 1)], "head_l", 34, C.RED, SAFE_X + 30, H * 0.36 + i * 120, "ls", 0.1, a=k))
            lays.append(C.text_layer([txt], "head", 64, C.WHITE, SAFE_X + 100 + (1 - kk) * 50, H * 0.36 + i * 120, "ls", 0.06, a=k))
    kp = C.seg(t, c_put + 0.3, c_put + 0.8)
    if kp > 0:
        # ПУТЬ → ПУТИН: буквы дописываются
        n_extra = int(round(2 * C.seg(t, c_end - 1.6, c_end - 0.6)))
        txt = "ПУТ" + ("Ь" if n_extra == 0 else "ИН"[:n_extra])
        lays.append(word(txt, kp, H * 0.82, 150, "head", C.WHITE if n_extra == 0 else C.RED, 0.12, rise=30))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 05 · почему верят · Гитлер · Сталин ═════════════════════════
@scene("05")
def s05(t, dur):
    c_gitl = cue("05", "Гитлеру")
    c_stal = cue("05", "Сталину")
    c_lico = cue("05", "В лицо")

    def a_q(tt, d):
        img = bg(24, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.1, 1.4)
        px = fit_px("Почему этому верят миллионы?", "head_r", 80, W - 2 * SAFE_X, 0.02)
        lays = [fx.typed("Почему этому верят миллионы?", k, "head_r", px, C.WHITE, SAFE_X, H * 0.52, 0.02, True, t)]
        return C.over(img, *lays).convert("RGB")

    def b_hitler(tt, d):
        img = hron("h33", H33, tt, 9.0, CAP_H33, push=0.04, hand=2.0, k_grade=0.8, zoom=1.08)
        lays = [pod(POD_RASSK, C.seg(tt, 0.3, 0.8)), word("ГИТЛЕРУ — ГИБЕЛЬ", C.seg(tt, 0.6, 1.1), H * 0.80, 84, "head", C.WHITE, 0.12, rise=22)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.35)

    def c_stalin(tt, d):
        img = hron("pots", POTS, tt, 7.0, CAP_POTS, push=0.04, hand=2.0, k_grade=0.8)
        lays = [pod(POD_RASSK, 1.0), word("СТАЛИНУ — ДЕНЬ СМЕРТИ", C.seg(tt, 0.5, 1.0), H * 0.80, 84, "head", C.WHITE, 0.12, rise=22),
                word("В ЛИЦО", C.seg(tt, c_lico - c_stal, c_lico - c_stal + 0.4), H * 0.80 - 110, 70, "head", C.RED, 0.14, rise=18)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_q), (c_gitl, b_hitler), (c_stal, c_stalin)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 06 · сегодня пройдём · ПУТИН · РОССИЯ · 2027 · проверим ═════════════════════════
@scene("06")
def s06(t, dur):
    c_put = cue("06", "Что он сказал о Путине")
    c_ros = cue("06", "Что о России")
    c_27 = cue("06", "Что о двадцать седьмом")
    c_prov = cue("06", "Потом проверим")
    c_otv = cue("06", "дадим ответ")
    img = bg(25, (12, 12, 14), t, dur)
    lays = head("ОТ ПЕРВОГО СЛОВА ДО ПОСЛЕДНЕГО", C.seg(t, 0.2, 0.7))
    for i, (txt, c, col) in enumerate((("ПУТИН", c_put, C.WHITE), ("РОССИЯ", c_ros, C.WHITE), ("2027", c_27, C.RED))):
        k = C.seg(t, c, c + 0.35)
        if k > 0:
            lays.append(word(txt, k, H * 0.36 + i * 170, 150, "head", col, 0.08, x=W - SAFE_X, anchor="rs", rise=30))
    kp = C.seg(t, c_prov, c_prov + 0.5)
    lays.append(label("ПОТОМ ПРОВЕРИМ КАЖДОЕ СЛОВО", kp, H * 0.36 + 3 * 170 - 60, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    ko = C.seg(t, c_otv, c_otv + 0.5)
    lays.append(word("И ДАДИМ ОТВЕТ", ko, H * 0.36 + 3 * 170 + 20, 64, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=20))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 07 · титр названия ═════════════════════════
@scene("07")
def s07(t, dur):
    img = bg(9, (12, 12, 14), t, dur)
    k1 = C.seg(t, 0.2, 0.75)
    px1 = fit_px("БУДУЩЕЕ ПУТИНА И РОССИИ", "head", 124, W - 2 * SAFE_X, 0.08)
    lays = []
    if k1 > 0:
        sc = 1.5 - 0.5 * C.out_expo(k1)
        lays.append(V.cifry(1.0, t, px=int(300 * sc), a=C.clamp(k1 * 2), glow=0.9, breathe=0.01))
    lays.append(word("БУДУЩЕЕ ПУТИНА И РОССИИ", C.seg(t, 0.65, 1.2), H * 0.5 - 190, px1, "head", C.WHITE, 0.08, rise=30))
    lays.append(red_line(C.seg(t, 1.1, 1.7), W / 2 - 330, W / 2 + 330, H * 0.5 + 150, 5))
    lays.append(word("что предсказал Мессинг", C.seg(t, 1.3, 1.9), H * 0.5 + 225, 56, "serif_i", C.GREY, 0.0, rise=16))
    out = C.over(img, *lays).convert("RGB")
    out = flash(out, t - 0.2, 0.1, 0.5) if t >= 0.2 else out
    return C.finish(out, t, dur, fi=0.0, fo=0.8, grain_k=0.04, vig=0.35)


# ═════════════════════════ 08 · А1 · 1899 · Гура-Кальвария · поезд на Берлин ═════════════════════════
@scene("08")
def s08(t, dur):
    c_mest = cue("08", "Местечко")
    c_sem = cue("08", "Бедная еврейская")
    c_11 = cue("08", "одиннадцати лет")
    c_bez = cue("08", "Без билета")

    def a_year(tt, d):
        img = bg(30, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.1, 1.0)
        lays = [pod(POD_MEM, C.seg(tt, 0.3, 0.8)), word("1899", k, H * 0.5 + 60, 260, "head", C.WHITE, 0.04, rise=0)]
        return C.over(img, *lays).convert("RGB")

    def b_map(tt, d):
        base = map_light(K.base(POL, hot="Poland"))
        x, y = POL.xy(*K.CITIES["Гура-Кальвария"])
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        for j in range(3):
            ph = (tt * 0.9 + j * 0.33) % 1.0
            r = (12 + 160 * ph) * SS
            dd.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], outline=C.RED + (int(210 * (1 - ph)),), width=3 * SS)
        kl = C.seg(tt, c_11 - c_mest, c_11 - c_mest + 1.4)
        lays = [C.done(lay), K.city_layer(["Гура-Кальвария", "Варшава"], C.seg(tt, 0.2, 0.7), okno=POL, px=34),
                K.date_tag("1899", C.seg(tt, 0.05, 0.5), sub="карта условная")]
        if kl > 0:
            lays.append(K.line_layer([K.CITIES["Гура-Кальвария"], K.CITIES["Берлин"]], kl, okno=POL, width=4, dash=(16, 12), head=True))
            lays.append(K.city_layer(["Берлин"], C.seg(tt, c_11 - c_mest + 0.8, c_11 - c_mest + 1.3), okno=POL, px=34))
        lays.append(pod(POD_MEM, 1.0))
        kb_ = C.seg(tt, c_bez - c_mest, c_bez - c_mest + 0.5)
        lays.append(word("БЕЗ БИЛЕТА И БЕЗ ДЕНЕГ", kb_, H - 130, 56, "head", C.WHITE, 0.12, rise=18))
        img = C.over(base, *lays).convert("RGB")
        return C.kb(img, tt / d, 0.08, x / W, y / H)

    def c_dom(tt, d):
        img = foto_kb("foto/gora_tablica.jpg", tt, d, CAP_GORA, zoom=0.08, cx=0.5, cy=0.5, k_grade=0.7)
        return C.over(img, pod(POD_MEM, 1.0), label("ОТЕЦ ВИДИТ СЫНА РАВВИНОМ", C.seg(tt, 0.3, 0.8), H - 140, 30, C.WHITE)).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_year), (c_mest, b_map), (c_sem, c_dom), (c_11, b_map)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 09 · Берлин · морг · паноптикум · варьете · «читает мысли» ═════════════════════════
@scene("09")
def s09(t, dur):
    c_gol = cue("09", "голодает")
    c_morg = cue("09", "попадает в морг")
    c_pan = cue("09", "Потом паноптикум")
    c_var = cue("09", "Потом варьете")
    c_sc = cue("09", "Он выходит на сцену")
    c_mys = cue("09", "Публика уверена")
    img = bg(31, (12, 12, 14), t, dur)
    lays = [pod(POD_MEM, C.seg(t, 0.2, 0.7))] + head("БЕРЛИН · ПО ЕГО СОБСТВЕННОМУ РАССКАЗУ", C.seg(t, 0.2, 0.7))
    items = [("ГОЛОД", c_gol), ("МОРГ · ВРАЧ ЗАМЕЧАЕТ ПУЛЬС", c_morg), ("ПАНОПТИКУМ · ТРОЕ СУТОК В ХРУСТАЛЬНОМ ГРОБУ", c_pan), ("ВАРЬЕТЕ", c_var)]
    for i, (txt, c) in enumerate(items):
        k = C.seg(t, c, c + 0.45)
        if k > 0:
            kk = C.out_cubic(k)
            later = 1.0 if (i == len(items) - 1 or t < items[i + 1][1]) else 0.6
            px = fit_px(txt, "head", 60, W - 2 * SAFE_X - 120, 0.06)
            lays.append(C.text_layer(["0%d" % (i + 1)], "head_l", 32, C.RED, SAFE_X + 30, H * 0.32 + i * 110, "ls", 0.1, a=k * later))
            lays.append(C.text_layer([txt], "head", px, C.WHITE, SAFE_X + 100 + (1 - kk) * 40, H * 0.32 + i * 110, "ls", 0.06, a=k * later))
    ks = C.seg(t, c_sc, c_sc + 0.5)
    if ks > 0:
        lays.append(label("НАХОДИТ СПРЯТАННЫЕ В ЗАЛЕ ВЕЩИ", ks, H * 0.32 + 4 * 110 + 10, 30, C.GREY_L, x=SAFE_X + 100, anchor="ls"))
    km = C.seg(t, c_mys + 0.3, c_mys + 0.8)
    if km > 0:
        lays.append(word("ЧИТАЕТ МЫСЛИ", km, H * 0.88, 110, "head", C.RED, 0.12, rise=26))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 10 · 1937 · Варшава · «если Гитлер повернёт на Восток» ═════════════════════════
@scene("10")
def s10(t, dur):
    c_var = cue("10", "Варшава")
    c_spr = cue("10", "Его спрашивают")
    c_esli = cue("10", "если Гитлер")
    c_gib = cue("10", "его ждёт гибель")

    def a_1937(tt, d):
        img = bg(32, (12, 12, 14), tt, d)
        lays = [pod(POD_MEM, C.seg(tt, 0.2, 0.6)), word("1937", C.seg(tt, 0.05, 0.6), H * 0.5 + 60, 240, "head", C.WHITE, 0.04, rise=0),
                label("ВАРШАВА · ТЕАТР · ПОЛНЫЙ ЗАЛ", C.seg(tt, c_var, c_var + 0.5), H * 0.5 + 150, 34, C.GREY_L, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_hitler(tt, d):
        img = hron("h33b", H33, tt, 18.0, CAP_H33, push=0.03, hand=2.0, k_grade=0.8, zoom=1.08)
        img = m.bottom_shade(img, 400, 0.6)
        k1 = C.seg(tt, c_esli - c_spr, c_esli - c_spr + 1.2)
        k2 = C.seg(tt, c_gib - c_spr, c_gib - c_spr + 0.8)
        lays = [pod(POD_MEM, 1.0)]
        if k1 > 0:
            lays.append(fx.typed("«Если Гитлер повернёт на Восток,", k1, "serif", 58, C.WHITE, SAFE_X, H * 0.68, 0.0, k2 <= 0, t))
        if k2 > 0:
            lays.append(fx.typed("его ждёт гибель».", k2, "serif", 58, C.WHITE, SAFE_X, H * 0.68 + 80, 0.0, True, t))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_1937), (c_spr, b_hitler)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 11 · слова доходят до Берлина · 200 000 марок ═════════════════════════
@scene("11")
def s11(t, dur):
    c_fur = cue("11", "Фюрер")
    c_gol = cue("11", "голову мою")

    def a_hit(tt, d):
        img = foto_kb("hronika/Hitler_Klagenfurt_Bundesarchiv_H04436.jpg", tt, d, CAP_HITLER, zoom=0.07, cy=0.3, k_grade=0.8, bw=True)
        lays = [pod(POD_RASSK, C.seg(tt, 0.3, 0.8)), word("ФЮРЕР В ЯРОСТИ", C.seg(tt, c_fur - 0.3, c_fur + 0.2), H * 0.80, 80, "head", C.WHITE, 0.12, rise=22)]
        return C.over(img, *lays).convert("RGB")

    def b_num(tt, d):
        img = bg(33, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.1, 1.6)
        lays = [C.big_number("200 000 МАРОК", "ЗА ГОЛОВУ", "по словам самого Мессинга", k, px=300, count_from=0), pod(POD_MEM, 1.0)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.06, 0.3)

    fn, tt, d = shots(t, [(0.0, a_hit), (c_gol, b_num)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 12 · сентябрь 1939 · офицер · участок · засов ═════════════════════════
@scene("12")
def s12(t, dur):
    c_uzn = cue("12", "Его узнают")
    c_ofic = cue("12", "Офицер")
    c_udar = cue("12", "Удар")
    c_dal = cue("12", "Дальше начинается")
    c_sob = cue("12", "собирает всех")
    c_vyh = cue("12", "Выходит")
    c_zas = cue("12", "Задвигает")

    def a_hron(tt, d):
        img = hron("u39", U39, tt, 2.0, CAP_U39, push=0.03, hand=2.0, k_grade=0.85)
        lays = [pod(POD_MEM, C.seg(tt, 0.3, 0.8)), word("СЕНТЯБРЬ 1939", C.seg(tt, 0.1, 0.6), H * 0.80, 84, "head", C.WHITE, 0.12, rise=22)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.35)

    def b_war(tt, d):
        img = foto_kb("foto/warsaw_1939_bryan.jpg", tt, d, CAP_WAR, zoom=0.07, cy=0.4, k_grade=0.7, bw=True)
        k = C.seg(tt, c_ofic - c_uzn, c_ofic - c_uzn + 1.4)
        lays = [pod(POD_MEM, 1.0)]
        if k > 0:
            img = m.bottom_shade(img, 380, 0.6)
            lays.append(fx.typed("«Ты Вольф Мессинг. Это ты предсказывал смерть фюреру».", k, "serif", 50, C.WHITE, SAFE_X, H * 0.80, 0.0, True, t))
        return C.over(img, *lays).convert("RGB")

    def c_udar_(tt, d):
        img = bg(34, (10, 10, 12), tt, d)
        lays = [pod(POD_MEM, 1.0), word("УДАР", C.seg(tt, 0.0, 0.3), H * 0.5 + 60, 200, "head", C.RED, 0.1, rise=0),
                label("ПОЛИЦЕЙСКИЙ УЧАСТОК", C.seg(tt, 0.8, 1.2), H * 0.5 + 150, 40, C.GREY_L, track=0.4)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.1, 0.6)

    def d_kamera(tt, d):
        # план участка плоской графикой: камера, в неё сходятся точки-люди, дверь, засов
        img = bg(35, (10, 10, 12), tt, d)
        lay = C.layer()
        dr = ImageDraw.Draw(lay)
        s = SS
        cx, cy, cw, ch = W * 0.62, H * 0.52, 420, 300
        dr.rectangle([(cx - cw / 2) * s, (cy - ch / 2) * s, (cx + cw / 2) * s, (cy + ch / 2) * s], outline=(150, 150, 156, 255), width=4 * s)
        for i in range(6):   # решётка
            x = cx - cw / 2 + 40 + i * 60
            dr.line([(x * s, (cy - ch / 2) * s), (x * s, (cy - ch / 2 + 50) * s)], fill=(120, 120, 126, 255), width=3 * s)
        ks = C.seg(tt, c_sob - c_dal, c_vyh - c_dal)
        people = [(W * 0.2, H * 0.3), (W * 0.22, H * 0.7), (W * 0.35, H * 0.2), (W * 0.33, H * 0.8), (W * 0.45, H * 0.35)]
        for i, (px_, py_) in enumerate(people):
            kk = C.smoother(C.clamp((ks - i * 0.08) / 0.6))
            x = px_ + (cx - 60 + (i % 3) * 50 - px_) * kk
            y = py_ + (cy - 40 + (i // 3) * 60 - py_) * kk
            dr.ellipse([(x - 14) * s, (y - 14) * s, (x + 14) * s, (y + 14) * s], fill=(214, 212, 206, 255))
        # он — красная точка, выходит из камеры
        kv = C.seg(tt, c_vyh - c_dal, c_vyh - c_dal + 0.8)
        hx = cx + cw / 2 - 40 + (W * 0.9 - cx - cw / 2) * C.out_cubic(kv)
        hy = cy + 60
        dr.ellipse([(hx - 16) * s, (hy - 16) * s, (hx + 16) * s, (hy + 16) * s], fill=C.RED + (255,))
        kz = C.seg(tt, c_zas - c_dal, c_zas - c_dal + 0.4)
        # дверь закрывается, засов
        dx = cx + cw / 2
        dr.line([(dx * s, (cy + 20) * s), ((dx + 90 * (1 - C.out_cubic(kz))) * s, (cy + 20 + 90 * (1 - C.out_cubic(kz))) * s)], fill=(200, 200, 206, 255), width=6 * s)
        if kz >= 1:
            dr.rectangle([(dx - 60) * s, (cy + 90) * s, (dx + 10) * s, (cy + 102) * s], fill=C.RED + (255,))
        lays = [C.done(lay), pod(POD_MEM, 1.0)] + head("ПО ЕГО РАССКАЗУ", C.seg(tt, 0.1, 0.5))
        lays.append(label("НАЧАЛЬНИКА · ОХРАНУ · ЧАСОВОГО — В СВОЮ КАМЕРУ", C.seg(tt, c_sob - c_dal + 0.3, c_sob - c_dal + 0.8), H - 120, 30))
        kz2 = C.seg(tt, c_zas - c_dal, c_zas - c_dal + 0.5)
        lays.append(word("ЗАСОВ", kz2, H * 0.86, 90, "head", C.RED, 0.14, x=W * 0.25, rise=20))
        img = C.over(img, *lays).convert("RGB")
        return flash(img, tt - (c_zas - c_dal), 0.06, 0.4) if tt >= c_zas - c_dal else img

    fn, tt, d = shots(t, [(0.0, a_hron), (c_uzn, b_war), (c_udar, c_udar_), (c_dal, d_kamera)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 13 · телега · лодка · Буг ═════════════════════════
@scene("13")
def s13(t, dur):
    c_lod = cue("13", "Потом лодка")
    c_bug = cue("13", "Река Буг")
    c_drug = cue("13", "На другом берегу")

    def a_map(tt, d):
        base = map_light(K.base(POL2, hot="Poland"))
        kl = C.seg(tt, 0.2, 2.2)
        lays = [K.line_layer([K.CITIES["Варшава"], (22.3, 52.15), K.CITIES["Буг"]], kl, okno=POL2, width=4, dash=(16, 12), head=True),
                K.city_layer(["Варшава"], C.seg(tt, 0.0, 0.4), okno=POL2, px=34),
                K.date_tag("1939", C.seg(tt, 0.05, 0.5), sub="ночью · под сеном · карта условная"), pod(POD_MEM, 1.0),
                label("ТЕЛЕГА · ЛОДКА · РЕКА БУГ", C.seg(tt, c_lod, c_lod + 0.5), H - 120, 30)]
        kr = C.seg(tt, c_bug, c_bug + 0.6)
        if kr > 0:
            lays.append(K.city_layer(["Буг"], kr, okno=POL2, px=34, color=C.RED))
        img = C.over(base, *lays).convert("RGB")
        return C.kb(img, tt / d, 0.08, 0.6, 0.5)

    def b_bug(tt, d):
        img = foto_kb("foto/bug_river.jpg", tt, d, CAP_BUG, zoom=0.07, cy=0.5, k_grade=0.85)
        lays = [pod(POD_MEM, 1.0), word("НА ДРУГОМ БЕРЕГУ — СОВЕТСКИЙ СОЮЗ", C.seg(tt, 0.3, 0.8), H * 0.80, 64, "head", C.WHITE, 0.1, rise=20)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_map), (c_drug, b_bug)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 14 · «На том берегу его ждали. Только не зрители.» ═════════════════════════
@scene("14")
def s14(t, dur):
    c_ne = cue("14", "Только не зрители")
    img = bg(36, (10, 10, 12), t, dur)
    lays = [word("ЕГО ЖДАЛИ", C.seg(t, 0.1, 0.5), H * 0.5 + 20, 120, "head", C.WHITE, 0.12, rise=24),
            word("ТОЛЬКО НЕ ЗРИТЕЛИ", C.seg(t, c_ne, c_ne + 0.5), H * 0.5 + 140, 64, "head", C.RED, 0.14, rise=18)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 15 · А2 · пограничники · 22 июня 1941 ═════════════════════════
@scene("15")
def s15(t, dur):
    c_pogr = cue("15", "Пограничники")
    c_hud = cue("15", "Худой человек")
    c_dopr = cue("15", "На допросе")
    c_cherez = cue("15", "Через полтора года")
    c_22 = cue("15", "Двадцать второго июня")
    c_4 = cue("15", "В четыре часа")

    def a_stalin(tt, d):
        img = hron("pots2", POTS, tt, 12.0, CAP_POTS, push=0.03, hand=1.8, k_grade=0.85)
        lays = [pod(POD_SSSR, C.seg(tt, 0.3, 0.8)), word("РАССКАЗЫВАЮТ ТАК", C.seg(tt, 0.1, 0.6), H * 0.80, 70, "head", C.WHITE, 0.12, rise=20)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    def b_hud(tt, d):
        img = foto_bg("foto/messing_portrait_1960.jpg", tt, d, CAP_MESS, dark=0.3, cy=0.3, bw=True)
        lays = [pod(POD_SSSR, 1.0), label("ХУДОЙ ЧЕЛОВЕК В ПОТРЁПАННОМ ПАЛЬТО", C.seg(tt, 0.2, 0.7), H * 0.5, 40, C.WHITE, track=0.3),
                label("«Я ДОЛЖЕН УВИДЕТЬ ТОВАРИЩА СТАЛИНА»", C.seg(tt, c_dopr - c_hud + 0.8, c_dopr - c_hud + 1.3), H * 0.5 + 70, 34, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def c_date(tt, d):
        img = bg(37, (10, 10, 12), tt, d)
        k = C.seg(tt, c_22 - c_cherez, c_22 - c_cherez + 0.6)
        lays = [pod(POD_SSSR, 1.0), label("ПЕРЕДАЙТЕ ЕМУ. ГЕРМАНИЯ НАПАДЁТ", C.seg(tt, 0.1, 0.6), H * 0.28, 40, C.WHITE, track=0.3)]
        lays += big_date("22 ИЮНЯ 1941", k, y=H * 0.52, px=170)
        k4 = C.seg(tt, c_4 - c_cherez, c_4 - c_cherez + 0.5)
        lays.append(word("4:00", k4, H * 0.52 + 200, 110, "head", C.RED, 0.06, rise=20))
        return flash(C.over(img, *lays).convert("RGB"), tt - (c_22 - c_cherez), 0.08, 0.4) if tt >= c_22 - c_cherez else C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_stalin), (c_hud, b_hud), (c_cherez, c_date)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 16 · следователь · протокол · Берия ═════════════════════════
@scene("16")
def s16(t, dur):
    c_prot = cue("16", "Протокол")
    img = foto_bg("foto/beria.jpg", t, dur, CAP_BERIA, dark=0.4, cx=0.5, cy=0.3, bw=True, zoom=0.06)
    lays = [pod(POD_SSSR, 1.0), label("СЛЕДОВАТЕЛЬ УСМЕХАЕТСЯ И ЗАПИСЫВАЕТ", C.seg(t, 0.1, 0.6), H * 0.30, 36, C.WHITE, track=0.3),
            word("ПРОТОКОЛ — НА СТОЛ БЕРИИ", C.seg(t, c_prot, c_prot + 0.5), H * 0.80, 70, "head", C.WHITE, 0.12, rise=20)]
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 17 · камера на Лубянке · три часа · кабинет Берии ═════════════════════════
@scene("17")
def s17(t, dur):
    c_zap = cue("17", "запирают в камере")
    c_vydi = cue("17", "выйди")
    c_str = cue("17", "Охране приказано стрелять")
    c_tri = cue("17", "Через три часа")
    c_kl = cue("17", "Охранники клянутся")
    c_nach = cue("17", "Начальник тюрьмы в это время")

    def a_lub(tt, d):
        img = foto_kb("foto/lubyanka2.jpg", tt, d, CAP_LUB, zoom=0.07, cy=0.4, k_grade=0.8, bw=True)
        lays = [pod(POD_SSSR, 1.0), word("БЕРИЯ РЕШАЕТ ПРОВЕРИТЬ", C.seg(tt, 0.2, 0.7), H * 0.80, 70, "head", C.WHITE, 0.12, rise=20)]
        return C.over(img, *lays).convert("RGB")

    def b_cell(tt, d):
        img = bg(38, (8, 8, 10), tt, d)
        lay = C.layer()
        dr = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, 0.0, 0.7)
        a = int(255 * k)
        for i in range(9):   # решётка во весь кадр
            x = W * 0.2 + i * W * 0.075
            dr.rectangle([(x - 7) * s, 0, (x + 7) * s, H * s], fill=(120, 120, 128, a))
        dr.rectangle([0, (H * 0.3) * s, W * s, (H * 0.3 + 16) * s], fill=(120, 120, 128, a))
        dr.rectangle([0, (H * 0.7) * s, W * s, (H * 0.7 + 16) * s], fill=(120, 120, 128, a))
        lays = [C.done(lay), pod(POD_SSSR, 1.0)]
        kv = C.seg(tt, c_vydi - c_zap - 0.6, c_vydi - c_zap - 0.1)
        lays.append(word("«ЕСЛИ ТЫ ТЕЛЕПАТ — ВЫЙДИ»", kv, H * 0.5 + 30, 76, "head", C.WHITE, 0.1, rise=20))
        ks = C.seg(tt, c_str - c_zap, c_str - c_zap + 0.5)
        lays.append(label("ОХРАНЕ ПРИКАЗАНО СТРЕЛЯТЬ", ks, H * 0.5 + 110, 34, C.RED, track=0.4))
        return C.over(img, *lays).convert("RGB")

    def c_hours(tt, d):
        img = bg(39, (10, 10, 12), tt, d)
        k = C.seg(tt, 0.1, 1.3)
        lays = [pod(POD_SSSR, 1.0), C.big_number("3 ЧАСА", "ЧЕРЕЗ", "и он стоит в кабинете Берии", k, px=320, count_from=0)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.06, 0.3)

    def d_kl(tt, d):
        img = bg(40, (10, 10, 12), tt, d)
        k1 = C.seg(tt, 0.1, 1.2)
        k2 = C.seg(tt, c_nach - c_kl, c_nach - c_kl + 1.0)
        lays = [pod(POD_SSSR, 1.0)] + head("ОХРАННИКИ КЛЯНУТСЯ", C.seg(tt, 0.0, 0.4))
        if k1 > 0:
            lays.append(fx.typed("«Нам велел отойти начальник тюрьмы».", k1, "serif", 60, C.WHITE, SAFE_X + 30, H * 0.46, 0.0, k2 <= 0, t))
        if k2 > 0:
            lays.append(fx.typed("Начальник тюрьмы в это время был дома.", k2, "serif", 60, C.RED, SAFE_X + 30, H * 0.46 + 100, 0.0, True, t))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_lub), (c_zap, b_cell), (c_tri, c_hours), (c_kl, d_kl)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 18 · 17 ДЕКАБРЯ 1940 · дверь кабинета ═════════════════════════
@scene("18")
def s18(t, dur):
    c_17 = cue("18", "семнадцатого декабря")
    c_prin = cue("18", "Сталин принимает")

    def a_date(tt, d):
        img = bg(41, (10, 10, 12), tt, d)
        lays = [pod(POD_RASSK, C.seg(tt, 0.3, 0.8)), label("БЕРИЯ ДОКЛАДЫВАЕТ СТАЛИНУ", C.seg(tt, 1.0, 1.5), H * 0.30, 36, C.GREY_L, track=0.3)]
        k = C.seg(tt, c_17 - 0.2, c_17 + 0.5)
        lays += big_date("17 ДЕКАБРЯ 1940", k, y=H * 0.52, px=170)
        img = C.over(img, *lays).convert("RGB")
        return flash(img, tt - (c_17 - 0.2), 0.08, 0.4) if tt >= c_17 - 0.2 else img

    def b_door(tt, d):
        img = foto_kb("foto/kremlin_senate.jpg", tt, d, ("Сенатский дворец", "Кремль", "Wikimedia Commons · CC BY-SA 4.0"), zoom=0.06, cy=0.4, k_grade=0.8, bw=True)
        img = C.fade(img, 0.7)
        lays = [pod(POD_RASSK, 1.0), word("КРЕМЛЁВСКИЙ КАБИНЕТ", C.seg(tt, 0.2, 0.7), H * 0.80, 70, "head", C.WHITE, 0.12, rise=20)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_date), (c_prin, b_door)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 19 · по легенде · Госбанк · 100 000 по чистому листу ═════════════════════════
@scene("19")
def s19(t, dur):
    c_100 = cue("19", "сто тысяч")
    c_list = cue("19", "по чистому листу")
    c_kas = cue("19", "Кассир отсчитывает")
    img = bg(42, (12, 12, 14), t, dur)
    k = C.seg(t, c_100 - 0.2, c_100 + 1.2)
    lays = [pod(POD_LEG, C.seg(t, 0.1, 0.5))] + head("ДРУГАЯ ЛЕГЕНДА О ПРОВЕРКЕ · ГОСБАНК", C.seg(t, 0.1, 0.5))
    lays.append(C.big_number("100 000 РУБЛЕЙ", None, "по чистому листу бумаги", k, cx=W * 0.62, cy=H * 0.5, px=260, count_from=0))
    kl = C.seg(t, c_list, c_list + 0.6)
    if kl > 0:
        # чистый лист — белый прямоугольник, подъезжает
        lay = C.layer()
        dr = ImageDraw.Draw(lay)
        kk = C.out_cubic(kl)
        x0, y0 = SAFE_X + 40, H * 0.30 + (1 - kk) * 40
        dr.rectangle([x0 * SS, y0 * SS, (x0 + 300) * SS, (y0 + 400) * SS], fill=(226, 222, 212, int(255 * kl)))
        for i in range(10):
            dr.line([((x0 + 24) * SS, (y0 + 60 + i * 34) * SS), ((x0 + 276) * SS, (y0 + 60 + i * 34) * SS)], fill=(200, 196, 186, int(255 * kl)), width=1 * SS)
        lays.append(C.done(lay))
        lays.append(label("ВЫРВАН ИЗ ТЕТРАДИ", C.seg(t, c_list + 0.5, c_list + 1.0), H * 0.30 + 440, 26, C.GREY_L, x=SAFE_X + 190, track=0.3))
    kk2 = C.seg(t, c_kas, c_kas + 0.5)
    lays.append(word("КАССИР ОТСЧИТЫВАЕТ ДЕНЬГИ", kk2, H * 0.88, 56, "head", C.WHITE, 0.12, rise=18))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 20 · кабинет Сталина · март 1953 · пятого числа ═════════════════════════
@scene("20")
def s20(t, dur):
    c_otv = cue("20", "Мессинг отвечает")
    c_dob = cue("20", "И добавляет")
    c_mart = cue("20", "В марте пятьдесят третьего")
    c_5 = cue("20", "Пятого числа")
    c_pred = cue("20", "Вас предадут")

    def a_st(tt, d):
        img = hron("pots3", POTS, tt, 28.0, CAP_POTS, push=0.03, hand=1.8, k_grade=0.85)
        lays = [pod(POD_SSSR, C.seg(tt, 0.3, 0.8)), label("«ЧЕГО ТЫ ХОЧЕШЬ?»", C.seg(tt, 0.8, 1.3), H * 0.80, 44, C.WHITE, track=0.3),
                label("«ЖИТЬ В ВАШЕЙ СТРАНЕ И ПОМОГАТЬ»", C.seg(tt, c_otv - 0.0, c_otv + 0.5), H * 0.80 + 60, 34, C.GREY_L, track=0.3)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    def b_cal(tt, d):
        img = bg(43, (10, 10, 12), tt, d)
        lays = [pod(POD_SSSR, 1.0), label("ТОГО, ЧЕГО В ЭТОМ КАБИНЕТЕ НЕ ГОВОРИЛ НИКТО", C.seg(tt, 0.0, 0.5), H * 0.28, 34, C.GREY_L, track=0.3)]
        km = C.seg(tt, c_mart - c_dob, c_mart - c_dob + 0.6)
        k5 = C.seg(tt, c_5 - c_dob, c_5 - c_dob + 0.5)
        if k5 <= 0:
            lays.append(word("МАРТ 1953", km, H * 0.52 + 60, 170, "head", C.WHITE, 0.08, rise=26))
        else:
            lays.append(word("5 МАРТА 1953", 1.0, H * 0.52 + 60, 170, "head", C.WHITE, 0.08, rise=0))
            lays.append(word("5", 1.0, H * 0.52 + 60, 170, "head", C.RED, 0.08, x=W * 0.5 - 455, anchor="ms", rise=0))
        kp = C.seg(tt, c_pred - c_dob, c_pred - c_dob + 0.6)
        lays.append(label("«ВАС ПРЕДАДУТ ТЕ, КОМУ ВЫ ДОВЕРЯЕТЕ»", kp, H * 0.80, 36, C.WHITE, track=0.3))
        img = C.over(img, *lays).convert("RGB")
        return flash(img, tt - (c_mart - c_dob), 0.08, 0.4) if tt >= c_mart - c_dob else img

    fn, tt, d = shots(t, [(0.0, a_st), (c_dob, b_cal)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 21 · Сталин бледнеет · «вы мне верите» ═════════════════════════
@scene("21")
def s21(t, dur):
    c_zn = cue("21", "ты знаешь")
    c_otv = cue("21", "Мессинг отвечает")
    c_ne = cue("21", "Вы этого не сделаете")
    c_ver = cue("21", "вы мне верите")
    img = foto_bg("hronika/stalin_portrait.jpg", t, dur, CAP_STALIN, dark=0.3, cy=0.25, bw=True, zoom=0.05)
    k1 = C.seg(t, c_zn, c_zn + 1.6)
    k2 = C.seg(t, c_otv + 0.4, c_otv + 1.0)
    k3 = C.seg(t, c_ne, c_ne + 0.8)
    k4 = C.seg(t, c_ver - 0.6, c_ver + 0.4)
    lays = [pod(POD_SSSR, 1.0), label("СТАЛИН БЛЕДНЕЕТ", C.seg(t, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    if k1 > 0:
        lays.append(fx.typed("«Я могу приказать расстрелять тебя прямо сейчас».", k1, "serif", 50, C.WHITE, SAFE_X, H * 0.40, 0.0, k2 <= 0, t))
    if k2 > 0:
        lays.append(fx.typed("«Знаю.", k2, "serif", 50, C.WHITE, SAFE_X, H * 0.40 + 90, 0.0, k3 <= 0, t))
    if k3 > 0:
        lays.append(fx.typed("Вы этого не сделаете.", k3, "serif", 50, C.WHITE, SAFE_X, H * 0.40 + 160, 0.0, k4 <= 0, t))
    if k4 > 0:
        lays.append(fx.typed("В глубине души вы мне верите».", k4, "serif", 50, C.RED, SAFE_X, H * 0.40 + 230, 0.0, True, t))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 22 · не расстреляли · 5 марта 1953 ═════════════════════════
@scene("22")
def s22(t, dur):
    c_umer = cue("22", "Сталин умер")
    img = foto_kb("hronika/Stalin_funeral_1953.jpg", t, dur, CAP_FUN, zoom=0.06, cy=0.45, k_grade=0.8, bw=True)
    img = m.bottom_shade(img, 400, 0.6)
    lays = [label("ЕГО НЕ РАССТРЕЛЯЛИ", C.seg(t, 0.1, 0.5), H * 0.30, 40, C.WHITE, track=0.3)]
    lays += big_date("5 МАРТА 1953", C.seg(t, c_umer, c_umer + 0.6), y=H * 0.62, px=150)
    img = C.over(img, *lays).convert("RGB")
    return fin(flash(img, t - c_umer, 0.08, 0.4) if t >= c_umer else img, t, dur)


# ═════════════════════════ 23 · через 21 год · снова в Кремль · в последний раз ═════════════════════════
@scene("23")
def s23(t, dur):
    c_snova = cue("23", "снова позвали")
    c_posl = cue("23", "В последний раз")
    img = foto_kb("hronika/kremlin_night_bridge.jpg", t, dur, CAP_KREML, zoom=0.06, cy=0.5, k_grade=0.6)
    img = m.bottom_shade(img, 400, 0.55)
    k = C.seg(t, 0.1, 1.0)
    lays = [pod(POD_RASSK, C.seg(t, 0.3, 0.8)), fx.flip_number(["1953", "1960", "1968", "1974"], k, W / 2, H * 0.42, 220)]
    if k >= 1:
        lays.append(C.text_layer(["1974"], "head", 220, C.WHITE, W / 2, H * 0.42 + 220 * 0.36, "ms", 0.02, a=C.seg(t, 1.0, 1.3)))
    lays.append(label("ЧЕРЕЗ ДВАДЦАТЬ ОДИН ГОД · СНОВА В КРЕМЛЬ", C.seg(t, c_snova - 0.3, c_snova + 0.2), H * 0.42 + 130, 32, C.GREY_L, track=0.3))
    lays.append(word("В ПОСЛЕДНИЙ РАЗ", C.seg(t, c_posl, c_posl + 0.5), H * 0.84, 76, "head", C.RED, 0.14, rise=20))
    return fin(C.over(img, *lays), t, dur)


import scenes2  # noqa: E402,F401 — А3–А4, сцены 24–39
import scenes3  # noqa: E402,F401 — А5–А7, сцены 40–57
import scenes4  # noqa: E402,F401 — Б1–Б3, сцены 58–78
import scenes5  # noqa: E402,F401 — Б4–Б5 и титры, сцены 79–93

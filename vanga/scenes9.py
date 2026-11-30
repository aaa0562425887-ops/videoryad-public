#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Блок 13 «СЧЁТ» и блок 14 «ГОСУДАРСТВО У ДВЕРИ» + финал и титры источников — сцены 136-155 (девятый, последний кусок).
Голос planeta1314, реплики по словам абзаца (cue)."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import karta as K
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, fit_px, black
from scenes import scene, NOVA, NOVA_BW
from scenes2 import act, foto_kb, HRON, date_card
from scenes4 import source_tag, bottom_shade
from scenes5 import typed_lines
from scenes7 import dry_bg, dossier, FE, FE_CROP, CAP_FE, CAP_MUZEY, V5, PORTRETY, portret_k
from scenes8 import shtamp

# его замечание 30.11 п.9-11: портреты Путина и Пескова, фото Верицы, концовка живее — фото и видео фонами
PORTRETY.update({
    "putin_now": ("hronika/putin_portrait_2020s.jpg", ["Владимир Путин", "kremlin.ru", "CC BY 4.0"]),
    "peskov": ("hronika/peskov_dmitry.jpg", ["Дмитрий Песков", "пресс-секретарь президента", "kremlin.ru · CC BY 4.0"]),
    "verica": ("hronika/verica_v03_2s.jpg", ["Верица Обренович", "Белград · интервью 2019", "METANOJA TV"]),
})
HRON.update({
    "rupite": ("hronika/Rupite_011.jpg", ("Рупите", "церковь Св. Петки у дома Ванги", "Викисклад · CC BY-SA 4.0")),
    "sofia70v": ("hronika/Sofia_1970_view1.jpg", ("София", "около 1970", "Викисклад · CC BY-SA 3.0")),
    "vanga_church": ("hronika/Vanga_church.jpg", ("Рупите", "церковь Св. Петки · дом-музей Ванги", "Викисклад · CC BY-SA 3.0")),
})


def foto_bg(key, tt, d, dark=0.32, cx=0.5, cy=0.45, zoom=0.05):
    """фото фоном под текст: медленный наезд, притемнено, подпись источника"""
    name, cap = HRON[key][0], HRON[key][-1]
    img = C.kb(C.foto(name), tt / max(d, 0.1), zoom, cx, cy)
    img = C.fade(V.grade(img, 0.5), dark)
    return C.over(bottom_shade(V.top_shade(img, 260, 0.5), 300, 0.5), C.caption(*cap, k=C.seg(tt, 0.3, 0.9))).convert("RGB")


def vid_bg(key, name, tt, src, cap, dark=0.35, **kw):
    """кадр архивного видео фоном под текст: притемнён, подпись источника"""
    fr = V.vanga(key, name, tt, src, push=0.02, hand=1.2, k_grade=0.75, **kw)
    fr = C.fade(fr, dark)
    return C.over(bottom_shade(V.top_shade(fr, 260, 0.5), 300, 0.5), C.caption(*cap, k=C.seg(tt, 0.3, 0.9))).convert("RGB")

PARA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "golos", "planeta1314", "planeta1314.txt"),
            encoding="utf-8").read().strip().split("\n\n")
PSID = {str(136 + i): i for i in range(19)}
TEL = "b_g2_2110.mp4"       # Горещо 2 с 1267,36: спальня музея 4–8, телефон 9–11, радиоточка 16,5–18


def cue(sid, words, end=False):
    sc = C.scene_info(sid)
    p = PARA[PSID[sid]]
    i = p.find(words)
    assert i >= 0, (sid, words)
    if end:
        i += len(words)
    return sc["insert"] + (i / len(p)) * (sc["voice_end"] - sc["voice_start"])


CAP_DOBR = "по книге Величко Добриянова «Феномен Ванги»"
V.SHOTS.update({
    "tass2020": ("shot_tass2020.png", "ТАСС", "27 февраля 2020", "Путин рассказал, что ему предлагали использовать двойника", ""),
    "peskov2023": ("shot_peskov2023.png", "РИА НОВОСТИ", "4 ноября 2023", "Песков: Путин у нас один", ""),
})
V.SHOT_VIEW.update({"tass2020": (700, 1100), "peskov2023": (700, 1100)})


# ═════════════════════════ 136 · титр СЧЁТ · Добриянов · 18 посетителей · 823 высказывания ═════════════════════════
@scene("136")
def s136(t, dur):
    c_dobr, c_18, c_823 = cue("136", "Величко"), cue("136", "Восемнадцать"), cue("136", "Восемьсот")

    def a_title(tt, d):
        img = C.kb(dark_bg(9, (14, 13, 12)), tt / d, 0.03, 0.5, 0.5)
        img = C.over(img, *act("СЧЁТ", "13", C.seg(tt, 0.0, 1.0), sub="её считали и при жизни")).convert("RGB")
        img = C.fade(img, 1 - C.seg(tt, d - 0.5, d))
        return flash(C.grain(img, t, 0.035), tt, 0.1, 0.5)

    def b_doska(tt, d):
        img = vid_bg("fin136", FE, tt, 62.0, CAP_FE, dark=0.30, bw=0.5, **FE_CROP)
        c0 = 2.5
        lays = [source_tag(CAP_DOBR, C.seg(tt, 0.2, 0.6)),
                word("ВЕЛИЧКО ДОБРИЯНОВ", C.seg(tt, c_dobr - c0, c_dobr - c0 + 0.5), H * 0.30, 76, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=22),
                label("БОЛГАРСКИЙ СОЦИОЛОГ · СИДЕЛ НА ПРИЁМАХ С БЛОКНОТОМ", C.seg(tt, c_dobr - c0 + 0.5, c_dobr - c0 + 0.9), H * 0.30 + 44, 28, C.GREY, x=SAFE_X, anchor="ls", track=0.3)]
        k18, k823 = C.seg(tt, c_18 - c0, c_18 - c0 + 0.8), C.seg(tt, c_823 - c0, c_823 - c0 + 1.2)
        if k18 > 0:
            lays.append(C.big_number("18", None, "ПОСЕТИТЕЛЕЙ", k18, cx=W * 0.3, cy=H * 0.62, px=220, count_from=0, rings=False, color=C.WHITE))
        if k823 > 0:
            lays.append(C.big_number("823", None, "ВЫСКАЗЫВАНИЯ", k823, cx=W * 0.68, cy=H * 0.62, px=220, count_from=0, rings=False, color=C.WHITE))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_title), (2.5, b_doska)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 137 · столбики 445 / 288 / 90 ═════════════════════════
BARS = [("ВЕРНЫХ", 445, C.WHITE), ("НЕОПРЕДЕЛЁННЫХ", 288, C.GREY), ("ОШИБОЧНЫХ", 90, C.RED)]


def stolbiki(ks):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    base_y, maxh = H * 0.78, H * 0.46
    xs = [W * 0.25, W * 0.5, W * 0.75]
    bw = 180
    for (name, val, col), x, k in zip(BARS, xs, ks):
        if k <= 0:
            continue
        kk = C.out_cubic(k)
        h = maxh * val / 445 * kk
        a = int(255 * C.clamp(k * 2))
        d.rectangle([(x - bw / 2) * s, (base_y - h) * s, (x + bw / 2) * s, base_y * s], fill=col + (a,))
        C.tracked(d, x * s, (base_y - h - 26) * s, str(int(round(val * kk))), C.font("head", 72 * s), C.WHITE + (a,), 0.02, "ms")
        C.tracked(d, x * s, (base_y + 44) * s, name, C.font("head_l", 26 * s), C.GREY + (a,), 0.28, "ms")
    d.line([(SAFE_X * s, base_y * s), ((W - SAFE_X) * s, base_y * s)], fill=(110, 108, 104, 255), width=2 * s)
    return C.done(lay)


@scene("137")
def s137(t, dur):
    c1, c2, c3 = cue("137", "Верных"), cue("137", "Неопределённых"), cue("137", "Ошибочных")
    img = dry_bg(t, dur, 111)
    lays = [source_tag(CAP_DOBR, 1.0), label("823 ВЫСКАЗЫВАНИЯ", C.seg(t, 0.0, 0.4), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3),
            stolbiki([C.seg(t, c1, c1 + 1.2), C.seg(t, c2, c2 + 1.2), C.seg(t, c3, c3 + 1.0)])]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 138 · чуть больше половины · не о президентах ═════════════════════════
@scene("138")
def s138(t, dur):
    c_pol, c_gad, c_pror, c_slova, c_ne = cue("138", "Чуть больше"), cue("138", "Для ярмарочной"), cue("138", "Для пророка"), cue("138", "И все эти слова"), cue("138", "Не о президентах")
    img = vid_bg("fin138", FE, t, 20.0, CAP_FE, dark=0.30, bw=0.4, zoom=1.15, cx=0.5, cy=0.5)
    ks = C.seg(t, c_slova, c_slova + 0.5)
    lays = [source_tag(CAP_DOBR, 1.0),
            C.big_number("54 %", None, "ВЕРНЫХ", C.seg(t, c_pol, c_pol + 1.0), cx=W / 2, cy=H * 0.42 - 80 * C.out_cubic(ks), px=300, count_from=0, color=C.WHITE, rings=False),
            label("ДЛЯ ЯРМАРОЧНОЙ ГАДАЛКИ — МНОГО", C.seg(t, c_gad, c_gad + 0.4) * (1 - ks), H * 0.42 + 160, 34, C.WHITE, x=W * 0.3),
            label("ДЛЯ ПРОРОКА — МАЛО", C.seg(t, c_pror, c_pror + 0.4) * (1 - ks), H * 0.42 + 160, 34, C.RED, x=W * 0.7),
            label("О ЗДОРОВЬЕ · О ДЕТЯХ · О ПРОПАВШИХ", ks, H * 0.66, 40, C.WHITE),
            word("НЕ О ПРЕЗИДЕНТАХ", C.seg(t, c_ne, c_ne + 0.5), H * 0.66 + 110, 96, "head", C.WHITE, 0.12, rise=24)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 139-140 · три карточки из сети · МИМО ═════════════════════════
KARTY = [("ТРЕТЬЯ МИРОВАЯ", ["ноябрь 2010"]), ("ОПУСТЕВШАЯ ЕВРОПА", ["2016"]), ("КИТАЙ — ХОЗЯИН МИРА", ["2018"])]
KX = [W * 0.2, W * 0.5, W * 0.8]
KW, KH = 520, 230


def karty(ks, stamps=(0, 0, 0), dim=1.0):
    lays = []
    for (title, lines), x, k, st in zip(KARTY, KX, ks, stamps):
        lays.append(dossier(x - KW / 2, H * 0.40, KW, KH, title, lines, k * dim))
        if st > 0:
            lays.append(shtamp("МИМО", st, x, H * 0.40 + KH / 2, angle=-10.0, px=72))
    return lays


@scene("139")
def s139(t, dur):
    c_seti, c1, c2, c3 = cue("139", "в сети"), cue("139", "Третья мировая"), cue("139", "Опустевшая"), cue("139", "Китай")
    img = dry_bg(t, dur, 113)
    lays = [label("ТО, ЧТО ГУЛЯЕТ ПОД ЕЁ ИМЕНЕМ В СЕТИ", C.seg(t, c_seti - 1.0, c_seti - 0.6), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_seti - 1.0, c_seti - 0.6), SAFE_X, SAFE_X + 70, 164, 3),
            source_tag("списки из интернета", C.seg(t, 0.3, 0.7))]
    lays += karty([C.seg(t, c1, c1 + 0.5), C.seg(t, c2, c2 + 0.5), C.seg(t, c3, c3 + 0.5)])
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("140")
def s140(t, dur):
    p = PARA[PSID["140"]]
    i1 = p.find("Мимо."); i2 = p.find("Мимо.", i1 + 1); i3 = p.find("Мимо.", i2 + 1)
    sc = C.scene_info("140")
    cue_i = lambda i: sc["insert"] + (i / len(p)) * (sc["voice_end"] - sc["voice_start"])
    c1, c2, c3, c_bl = cue_i(i1), cue_i(i2), cue_i(i3), cue("140", "Близкие")
    img = dry_bg(t, dur, 114)
    lays = [label("ТО, ЧТО ГУЛЯЕТ ПОД ЕЁ ИМЕНЕМ В СЕТИ", 1.0, 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(1.0, SAFE_X, SAFE_X + 70, 164, 3)]
    lays += karty([1.0, 1.0, 1.0], stamps=(C.seg(t, c1, c1 + 0.45), C.seg(t, c2, c2 + 0.45), C.seg(t, c3, c3 + 0.45)))
    lays.append(label("БЛИЗКИЕ ГОВОРЯТ: ЭТОГО СПИСКА ОНА НЕ ДИКТОВАЛА", C.seg(t, c_bl, c_bl + 0.4), H * 0.84, 34, C.WHITE))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 141 · третья мировая? нет ═════════════════════════
@scene("141")
def s141(t, dur):
    c_q, c_net, c_otd = cue("141", "будет ли третья"), cue("141", "нет."), cue("141", "Будут отдельные")
    img = dry_bg(t, dur, 115)
    lays = [source_tag("по словам Сергея Косторного", C.seg(t, 0.3, 0.7)),
            label("НА ПРЯМОЙ ВОПРОС", C.seg(t, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            dossier(W / 2 - 420, H * 0.34, 840, 250, "Третья мировая?", ["будет ли, — спрашивали её"], C.seg(t, c_q, c_q + 0.6)),
            shtamp("НЕТ", C.seg(t, c_net, c_net + 0.45), W / 2 + 230, H * 0.34 + 125, angle=-8.0, px=84),
            word("БУДУТ ОТДЕЛЬНЫЕ ВОЙНЫ", C.seg(t, c_otd, c_otd + 0.5), H * 0.80, 64, "head", C.WHITE, 0.1, rise=20)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 142 · двойники: 27.02.2020 ТАСС · 04.11.2023 Песков ═════════════════════════
@scene("142")
def s142(t, dur):
    c_fev, c_otv, c_otk, c_pesk, c_odin, c_dok, c_vanga = cue("142", "Февраль"), cue("142", "Он отвечает"), cue("142", "Отказался"), cue("142", "Его пресс-секретарь"), cue("142", "«Путин у нас один»"), cue("142", "Доказательств"), cue("142", "А в рассказах")
    img = dry_bg(t, dur, 116)
    k1, k2 = C.seg(t, c_fev, c_fev + 0.8), C.seg(t, c_pesk, c_pesk + 0.8)
    kd = C.seg(t, c_dok, c_dok + 0.5)
    lays = [label("И ДВОЙНИКИ", C.seg(t, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    pp, pk = portret_k("putin_now", 270, 340, cy_crop=0.1), portret_k("peskov", 270, 340, cy_crop=0.1)
    if k1 > 0:
        lays.append(V.card_layer(V.page_card("tass2020", (900, 540)), W * 0.30, H * 0.46 - (1 - C.out_cubic(k1)) * 40, scale=0.72 * (1 - 0.25 * kd), rot=-2.0, a=k1 * (1 - 0.6 * kd)))
        if pp is not None:
            lays.append(V.portret_layer(pp, W * 0.30 - 300, H * 0.46 + 290, C.seg(t, c_fev + 0.4, c_fev + 1.0), ang=-4.0, a=1 - 0.7 * kd))
        lays.append(V.outlet_tag("tass2020", C.seg(t, c_fev + 0.5, c_fev + 0.9) * (1 - kd), x=W * 0.30 + 300, y=H * 0.46 + 260))
        lays.append(label("«ПРЕДЛАГАЛИ… ОТКАЗАЛСЯ»", C.seg(t, c_otk, c_otk + 0.4) * (1 - kd), H * 0.46 + 330, 30, C.WHITE, x=W * 0.30))
    if k2 > 0:
        lays.append(V.card_layer(V.page_card("peskov2023", (900, 540)), W * 0.70, H * 0.46 - (1 - C.out_cubic(k2)) * 40, scale=0.72 * (1 - 0.25 * kd), rot=2.0, a=k2 * (1 - 0.6 * kd)))
        if pk is not None:
            lays.append(V.portret_layer(pk, W * 0.70 + 300, H * 0.46 + 290, C.seg(t, c_pesk + 0.4, c_pesk + 1.0), ang=4.0, a=1 - 0.7 * kd))
        lays.append(V.outlet_tag("peskov2023", C.seg(t, c_pesk + 0.5, c_pesk + 0.9) * (1 - kd), x=W * 0.70 + 300, y=H * 0.46 + 260))
        lays.append(label("«ПУТИН У НАС ОДИН»", C.seg(t, c_odin, c_odin + 0.4) * (1 - kd), H * 0.46 + 330, 30, C.WHITE, x=W * 0.70))
    lays.append(word("ДОКАЗАТЕЛЬСТВ ОБРАТНОГО НЕТ", kd, H * 0.46, 76, "head", C.WHITE, 0.12, rise=22))
    lays.append(label("В РАССКАЗАХ О ВАНГЕ О ДВОЙНИКАХ — НИ СЛОВА", C.seg(t, c_vanga, c_vanga + 0.4), H * 0.46 + 70, 34, C.RED))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 143 · если не дар, то что? · квитанция ═════════════════════════
def kvitanciya(k, x=W * 0.68, y=H * 0.30):
    """квитанция о приёме — карточка с печатью (иллюстрация порядка приёма, не копия документа)"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    a = int(255 * C.clamp(k))
    if a <= 0:
        return C.done(lay)
    w_, h_ = 520, 330
    d.rectangle([x * s, y * s, (x + w_) * s, (y + h_) * s], fill=(214, 206, 190, a), outline=(120, 110, 96, a), width=1 * s)
    C.tracked(d, (x + 30) * s, (y + 56) * s, "ПРИЁМ", C.font("head", 40 * s), (40, 36, 32, a), 0.2, "ls")
    C.tracked(d, (x + 30) * s, (y + 110) * s, "КВИТАНЦИЯ", C.font("head_l", 26 * s), (90, 84, 76, a), 0.3, "ls")
    C.tracked(d, (x + 30) * s, (y + 190) * s, "10 ЛЕВОВ", C.font("head", 56 * s), (40, 36, 32, a), 0.06, "ls")
    C.tracked(d, (x + 30) * s, (y + 236) * s, "СВОИМ · ИНОСТРАНЦАМ ДОРОЖЕ", C.font("head_l", 20 * s), (90, 84, 76, a), 0.28, "ls")
    cx, cy = x + w_ - 110, y + h_ - 100
    d.ellipse([(cx - 70) * s, (cy - 70) * s, (cx + 70) * s, (cy + 70) * s], outline=(150, 40, 40, int(a * 0.8)), width=5 * s)
    d.ellipse([(cx - 52) * s, (cy - 52) * s, (cx + 52) * s, (cy + 52) * s], outline=(150, 40, 40, int(a * 0.6)), width=2 * s)
    C.tracked(d, cx * s, (cy + 10) * s, "ПЕЧАТЬ", C.font("head_l", 20 * s), (150, 40, 40, int(a * 0.85)), 0.3, "ms")
    return C.done(lay)


@scene("143")
def s143(t, dur):
    c_q = cue("143", "Если не дар")
    img = vid_bg("fin143", V5, t, 75.0, CAP_MUZEY, dark=0.30, zoom=1.2, cx=0.5, cy=0.5)
    lays = [label("ОСТАЛСЯ ПОСЛЕДНИЙ ВОПРОС", C.seg(t, 0.3, 0.7), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.3, 0.7), SAFE_X, SAFE_X + 70, 164, 3),
            kvitanciya(C.seg(t, 0.6, 1.4))]
    lays += typed_lines(["Если не дар, то что?"], [C.seg(t, c_q, c_q + 1.2)], t, y0=H * 0.46, px=80)
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 144 · 1966 институт · 1967 зарплата · касса ═════════════════════════
@scene("144")
def s144(t, dur):
    c_66, c_inst, c_67, c_kassa, c_kv, c_pech, c_10, c_in = cue("144", "Шестьдесят шестой"), cue("144", "институт"), cue("144", "С шестьдесят седьмого"), cue("144", "через кассу"), cue("144", "Квитанция"), cue("144", "Печать"), cue("144", "десять левов"), cue("144", "Иностранцам")
    img = foto_bg("vanga_church", t, dur, dark=0.28, cx=0.5, cy=0.4)
    lays = [kvitanciya(C.seg(t, c_kassa, c_kassa + 0.6)),
            word("1966", C.seg(t, c_66, c_66 + 0.5), H * 0.30, 120, "head", C.WHITE, 0.02, x=SAFE_X, anchor="ls", rise=24),
            label("ИНСТИТУТ ПО ЗАДАНИЮ ГОСУДАРСТВА · СОФИЯ", C.seg(t, c_inst, c_inst + 0.4), H * 0.30 + 46, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            word("1967", C.seg(t, c_67, c_67 + 0.5), H * 0.52, 120, "head", C.WHITE, 0.02, x=SAFE_X, anchor="ls", rise=24),
            label("ЗАРПЛАТА ОТ ГОСУДАРСТВА", C.seg(t, c_67 + 0.5, c_67 + 0.9), H * 0.52 + 46, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            label("НА ПРИЁМ — ЧЕРЕЗ КАССУ", C.seg(t, c_kassa, c_kassa + 0.4), H * 0.74, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            label("КВИТАНЦИЯ · ПЕЧАТЬ", C.seg(t, c_pech, c_pech + 0.4), H * 0.74 + 46, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            word("10 ЛЕВОВ", C.seg(t, c_10, c_10 + 0.5), H * 0.74 + 130, 70, "head", C.RED, 0.1, x=SAFE_X, anchor="ls", rise=20),
            label("ИНОСТРАНЦАМ ДОРОЖЕ", C.seg(t, c_in, c_in + 0.4), H * 0.74 + 170, 30, C.GREY, x=SAFE_X + 400, anchor="ls", track=0.3)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 145 · 9 000 000 левов · государственное предприятие ═════════════════════════
@scene("145")
def s145(t, dur):
    c_9, c_pred = cue("145", "девяти миллионов"), cue("145", "государственным")
    img = foto_bg("rupite", t, dur, dark=0.30, cx=0.5, cy=0.5)
    kp = C.seg(t, c_pred, c_pred + 0.6)
    lays = [source_tag("пишут", C.seg(t, 0.2, 0.6)), label("ДО 1990 ГОДА КАЗНА ПОЛУЧИЛА С ЭТОЙ ОЧЕРЕДИ", C.seg(t, 0.3, 0.7), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.3, 0.7), SAFE_X, SAFE_X + 70, 164, 3),
            C.big_number("9 000 000", None, "ЛЕВОВ", C.seg(t, c_9 - 0.8, c_9 + 1.0) * (1 - 0.5 * kp), cx=W / 2, cy=H * 0.46, px=260, count_from=0),
            word("ГОСУДАРСТВЕННОЕ ПРЕДПРИЯТИЕ", kp, H * 0.78, 76, "head", C.WHITE, 0.12, rise=22),
            label("ЯСНОВИДЯЩАЯ В СОЦИАЛИСТИЧЕСКОЙ СТРАНЕ", C.seg(t, c_pred - 1.2, c_pred - 0.8), H * 0.78 - 60, 30, C.GREY)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 146 · телефон в каждой комнате · радио ═════════════════════════
@scene("146")
def s146(t, dur):
    c_tel, c_radio, c_slep = cue("146", "телефон"), cue("146", "И радио"), cue("146", "Слепая женщина")

    def a_tel(tt, d):
        fr = V.vanga("tel1", TEL, tt, 9.0, push=0.03, hand=1.6, k_grade=0.75, **NOVA)
        lays = [C.caption(*CAP_MUZEY, k=C.seg(tt, 0.3, 0.8)), word("ТЕЛЕФОН В КАЖДОЙ КОМНАТЕ", C.seg(tt, c_tel - 0.5, c_tel), H * 0.80, 70, "head", C.WHITE, 0.1, rise=20)]
        return flash(C.over(bottom_shade(fr, 320, 0.45), *lays).convert("RGB"), tt, 0.08, 0.35)

    def b_radio(tt, d):
        fr = V.vanga("tel2", TEL, tt, 16.5, push=0.03, hand=1.6, k_grade=0.75, **NOVA)
        lays = [C.caption(*CAP_MUZEY, k=1.0), word("И РАДИО", C.seg(tt, 0.0, 0.4), H * 0.80, 70, "head", C.WHITE, 0.1, rise=20),
                label("ХОТЕЛА ЗНАТЬ ВСЁ, ЧТО ПРОИСХОДИТ В СТРАНЕ И В МИРЕ", C.seg(tt, c_slep - c_radio + 0.8, c_slep - c_radio + 1.2), H * 0.80 + 56, 30, C.WHITE)]
        return flash(C.over(bottom_shade(fr, 320, 0.45), *lays).convert("RGB"), tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_tel), (c_radio - 0.2, b_radio)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 147 · скептики: таксисты · горничные · люди в штатском ═════════════════════════
@scene("147")
def s147(t, dur):
    c_zar, c_tak, c_gor, c_sht = cue("147", "сообщали заранее"), cue("147", "Таксисты"), cue("147", "Горничные"), cue("147", "люди в штатском")
    img = foto_bg("sofia70v", t, dur, dark=0.30, cx=0.5, cy=0.55)
    lays = [source_tag("добавляют скептики", C.seg(t, 0.2, 0.6)), label("О ВАЖНЫХ ГОСТЯХ ЕЙ СООБЩАЛИ ЗАРАНЕЕ", C.seg(t, c_zar - 1.0, c_zar - 0.6), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_zar - 1.0, c_zar - 0.6), SAFE_X, SAFE_X + 70, 164, 3)]
    for txt, c, i, col in [("ТАКСИСТЫ", c_tak, 0, C.WHITE), ("ГОРНИЧНЫЕ ГОСТИНИЦЫ", c_gor, 1, C.WHITE), ("ЛЮДИ В ШТАТСКОМ", c_sht, 2, C.RED)]:
        lays.append(word(txt, C.seg(t, c, c + 0.45), H * 0.36 + i * 130, 80, "head", col, 0.12, x=SAFE_X + 40, anchor="ls", rise=22))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 148 · Сербия: оператор · Болгария: касса и милиция ═════════════════════════
@scene("148")
def s148(t, dur):
    c_serb, c_oper, c_zdes, c_kassa, c_mil = cue("148", "сербской"), cue("148", "оператора"), cue("148", "Здесь"), cue("148", "кассу"), cue("148", "милицию")
    img = dry_bg(t, dur, 121)
    pv = portret_k("verica", 300, 380, cy_crop=0.2)
    xs = W * 0.34 if pv is not None else W * 0.28
    lays = [label("В ПРОШЛОМ ФИЛЬМЕ", C.seg(t, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            label("СЕРБИЯ", C.seg(t, c_serb, c_serb + 0.4), H * 0.36, 40, C.GREY, x=xs),
            word("ОПЕРАТОР", C.seg(t, c_oper, c_oper + 0.5), H * 0.36 + 90, 80, "head", C.WHITE, 0.12, x=xs, rise=22, maxw=W * 0.26),
            label("К ЯСНОВИДЯЩЕЙ ПРИСТАВИЛО ГОСУДАРСТВО", C.seg(t, c_oper + 0.5, c_oper + 0.9), H * 0.36 + 140, 26, C.GREY2, x=xs),
            label("БОЛГАРИЯ", C.seg(t, c_zdes, c_zdes + 0.4), H * 0.36, 40, C.GREY, x=W * 0.72),
            word("КАССА", C.seg(t, c_kassa, c_kassa + 0.5), H * 0.36 + 90, 80, "head", C.WHITE, 0.12, x=W * 0.72, rise=22),
            word("И МИЛИЦИЯ У КАЛИТКИ", C.seg(t, c_mil, c_mil + 0.5), H * 0.36 + 190, 56, "head", C.RED, 0.1, x=W * 0.72, rise=18),
            red_line(C.seg(t, c_zdes, c_zdes + 0.5), W / 2 - 2, W / 2 + 2, H * 0.30, 300)]
    if pv is not None:
        lays.append(V.portret_layer(pv, SAFE_X + 170, H * 0.36 + 70, C.seg(t, c_serb + 0.2, c_serb + 0.8), ang=-3.0))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 149 · не пророки · носители информации ═════════════════════════
@scene("149")
def s149(t, dur):
    c_pod, c_ne, c_nos, c_gol = cue("149", "подозревают"), cue("149", "не пророки"), cue("149", "носители"), cue("149", "Голос")
    img = vid_bg("fin149", FE, t, 65.0, CAP_FE, dark=0.28, bw=0.6, **FE_CROP)
    kn = C.seg(t, c_nos, c_nos + 0.6)
    lays = [label("ИХ ВСЕХ ПОДОЗРЕВАЮТ В ОДНОМ", C.seg(t, c_pod - 0.5, c_pod - 0.1), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_pod - 0.5, c_pod - 0.1), SAFE_X, SAFE_X + 70, 164, 3),
            word("НЕ ПРОРОКИ", C.seg(t, c_ne, c_ne + 0.5) * (1 - 0.5 * kn), H * 0.40, 96, "head", C.GREY, 0.12, rise=24),
            word("НОСИТЕЛИ ИНФОРМАЦИИ", kn, H * 0.40 + 130, 100, "head", C.WHITE, 0.12, rise=26),
            label("ГОЛОС, КОТОРЫМ МОЖНО СКАЗАТЬ ТО, ЧЕГО НЕЛЬЗЯ СКАЗАТЬ С ТРИБУНЫ", C.seg(t, c_gol, c_gol + 0.4), H * 0.40 + 210, 32, C.GREY)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 150 · это версия · архив госбезопасности · имени нет ═════════════════════════
@scene("150")
def s150(t, dur):
    c_ver, c_dok, c_arh, c_imeni = cue("150", "Это версия"), cue("150", "Доказательств"), cue("150", "сборник архива"), cue("150", "Имени Ванги")
    img = dry_bg(t, dur, 123)
    lays = [source_tag("версия", 1.0), word("ЭТО ВЕРСИЯ", C.seg(t, c_ver, c_ver + 0.5), H * 0.30, 96, "head", C.WHITE, 0.12, rise=24),
            label("ДОКАЗАТЕЛЬСТВ У НЕЁ НЕТ", C.seg(t, c_dok, c_dok + 0.4), H * 0.30 + 60, 36, C.GREY),
            dossier(W / 2 - 460, H * 0.48, 920, 230, "Архив болгарской госбезопасности", ["опубликованный сборник о культуре тех лет"], C.seg(t, c_arh - 0.5, c_arh + 0.1)),
            shtamp("ИМЕНИ ВАНГИ НЕТ", C.seg(t, c_imeni, c_imeni + 0.45), W / 2 + 120, H * 0.48 + 120, angle=-6.0, px=56)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 151 · 2027 · чёрный экран ═════════════════════════
@scene("151")
def s151(t, dur):
    img = C.over(black(), V.cifry(min(1.0, t / 1.6), t, a=1.0, glow=1.0)).convert("RGB")
    return C.finish(img, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.0)


# ═════════════════════════ 152 · лента: рассказ → 16 лет → книга → 40 лет → заголовок ═════════════════════════
LENTA = [("РАССКАЗ", "1979"), ("16 ЛЕТ", None), ("КНИГА", "1995"), ("40 ЛЕТ", None), ("ЗАГОЛОВОК", "2018 · 2022 · 2026")]


def lenta(ks, y=H * 0.56):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    x0, x1 = SAFE_X + 60, W - SAFE_X - 60
    n = len(LENTA)
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    for i, ((name, sub), x) in enumerate(zip(LENTA, xs)):
        k = ks[i]
        if k <= 0:
            continue
        a = int(255 * C.clamp(k))
        if sub is None:   # промежуток лет — стрелка
            d.line([((x - 120) * s, y * s), ((x + 120 * C.out_cubic(k) - 120 + 120 * C.out_cubic(k)) * s, y * s)], fill=C.RED + (a,), width=4 * s)
            C.tracked(d, x * s, (y - 30) * s, name, C.font("head", 44 * s), C.RED + (a,), 0.06, "ms")
        else:
            d.ellipse([(x - 12) * s, (y - 12) * s, (x + 12) * s, (y + 12) * s], fill=C.WHITE + (a,))
            C.tracked(d, x * s, (y - 40) * s, name, C.font("head", 56 * s), C.WHITE + (a,), 0.06, "ms")
            C.tracked(d, x * s, (y + 56) * s, sub, C.font("head_l", 26 * s), C.GREY + (a,), 0.28, "ms")
    return C.done(lay)


@scene("152")
def s152(t, dur):
    c_str, c_mnogo, c_snach, c_16, c_kn, c_40, c_zag, c_fam = cue("152", "Строку"), cue("152", "ещё много раз"), cue("152", "Сначала рассказ"), cue("152", "Через шестнадцать"), cue("152", "книга"), cue("152", "Через сорок"), cue("152", "заголовок"), cue("152", "фамилия")
    img = C.over(black(), V.cifry(1.0, t, a=0.18, glow=0.4)).convert("RGB")
    lays = [label("СТРОКУ О ТОМ, ЧТО В НЁМ СЛУЧИТСЯ, НАПИШУТ ЕЩЁ МНОГО РАЗ · ПОД ЕЁ ИМЕНЕМ", C.seg(t, c_mnogo - 0.5, c_mnogo - 0.1), 150, 30, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_mnogo - 0.5, c_mnogo - 0.1), SAFE_X, SAFE_X + 70, 164, 3),
            label("ТЕПЕРЬ ВЫ ЗНАЕТЕ, КАК ЭТО ДЕЛАЕТСЯ", C.seg(t, c_snach - 1.0, c_snach - 0.6), 150 + 44, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            lenta([C.seg(t, c_snach, c_snach + 0.5), C.seg(t, c_16, c_16 + 0.8), C.seg(t, c_kn, c_kn + 0.5), C.seg(t, c_40, c_40 + 0.8), C.seg(t, c_zag, c_zag + 0.5)]),
            label("В ЗАГОЛОВКЕ УЖЕ СТОИТ ФАМИЛИЯ, КОТОРОЙ В РАССКАЗЕ НЕ БЫЛО", C.seg(t, c_fam - 0.8, c_fam - 0.4), H * 0.84, 34, C.WHITE)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.0)


# ═════════════════════════ 153 · «Время покажет» ═════════════════════════
@scene("153")
def s153(t, dur):
    c_odna, c_sos, c_vr = cue("153", "одну фразу"), cue("153", "соседи"), cue("153", "«Время")
    img = C.kb(dark_bg(9, (6, 6, 8)), t / dur, 0.02, 0.5, 0.5)
    lays = [label("ОДНА ФРАЗА, ПОД КОТОРОЙ МОЖНО ПОДПИСАТЬСЯ", C.seg(t, c_odna - 0.5, c_odna - 0.1), 150, 34, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            label("ЕЁ ВСПОМИНАЮТ СОСЕДИ", C.seg(t, c_sos, c_sos + 0.4), 150 + 44, 30, C.GREY2, x=SAFE_X, anchor="ls", track=0.3)]
    lays += typed_lines(["«Время покажет»."], [C.seg(t, c_vr, c_vr + 1.4)], t, x=W / 2 - 330, y0=H * 0.5 + 30, px=110)
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 154 · Ванга, лицо, 4 с тишины · ПРОРОК / ИСТОЧНИК ═════════════════════════
@scene("154")
def s154(t, dur):
    c_nap, c_pror, c_ist, c_posch = cue("154", "Напишите"), cue("154", "«Пророк»"), cue("154", "«источник»"), cue("154", "Я посчитаю")

    def a_face(tt, d):
        fr = V.vanga("fe_fin", FE, tt, 64.0, push=0.025, hand=1.2, k_grade=0.8, bw=0.5, **FE_CROP)
        fr = C.fade(fr, C.seg(tt, 0.0, 1.0))
        return C.over(fr, C.caption(*CAP_FE, k=C.seg(tt, 1.5, 2.2))).convert("RGB")

    def b_words(tt, d):
        img = C.kb(dark_bg(9, (6, 6, 8)), tt / d, 0.02, 0.5, 0.5)
        lays = [label("НАПИШИТЕ В КОММЕНТАРИЯХ ОДНО СЛОВО", C.seg(tt, 0.0, 0.5), H * 0.30, 36, C.GREY),
                word("ПРОРОК", C.seg(tt, c_pror - c_nap, c_pror - c_nap + 0.5), H * 0.52, 130, "head", C.WHITE, 0.14, x=W * 0.3, rise=28),
                word("ИСТОЧНИК", C.seg(tt, c_ist - c_nap, c_ist - c_nap + 0.5), H * 0.52, 130, "head", C.RED, 0.14, x=W * 0.7, rise=28),
                label("Я ПОСЧИТАЮ", C.seg(tt, c_posch - c_nap, c_posch - c_nap + 0.4), H * 0.52 + 110, 40, C.WHITE)]
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.03)

    fn, tt, d = shots(t, [(0.0, a_face), (c_nap, b_words)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.6, grain_k=0.0, vig=0.3)


# ═════════════════════════ 155 · титры источников ═════════════════════════
TITRY = [
    ("ИСТОЧНИКИ", ""),
    ("Фильм Nova «Ванга: между два свята» («Горещо» 1 и 2)", "запись беседы Ванги с проф. Шипковенски · соседи · дом-музей · цитирование фрагментов"),
    ("Фильм «Феномен»", "Ванга в Петриче · цитирование фрагментов"),
    ("Сергей Косторной · интервью «Славянский союз…»", "канал Hayasa · YouTube · врезки К1–К5 · Ванга с Косторным"),
    ("Хроника: Югославия 1941 · Прага 1968 · Сталин 1953", "Мемориальный музей Холокоста США · ЦРУ · Wikimedia Commons · общественное достояние"),
    ("Царь Борис III · траур 1943 · Гитлер", "Wikimedia Commons · Bundesarchiv, Bild 183 · CC BY-SA"),
    ("Тодор Живков · Людмила Живкова · София 1970-х", "Nationaal Archief · Fortepan · Wikimedia Commons · CC0 / CC BY-SA"),
    ("Леонид Брежнев 1973 · Горбачёв 1988 · Ельцин 1993", "Nixon Library · Reagan Library · Белый дом · общественное достояние / CC BY"),
    ("Ельцин 1996 · 31 декабря 1999", "ИТАР-ТАСС · Совет Федерации · Пресс-служба Президента России · kremlin.ru · CC BY 4.0"),
    ("Кирсан Илюмжинов · Желю Желев · Пётр Стоянов", "фото Мити Алешковского · МИД Болгарии · Wikimedia Commons"),
    ("Никольская церковь, Суздаль · Кремль ночью", "фото Hamerani · Andrey Korzun · CC BY-SA 4.0"),
    ("Страницы изданий", "VT · Unilad · Newsner · Sky History · StarHit · Лента.ру · Звезда · Интерфакс · The Asian Age · Latin Times · Bitter Winter · ТАСС · РИА Новости"),
    ("Книги", "В. Сидоров «Людмила и Ванга» · К. Стоянова «Ванга» · И. Свеченовская «Ванга» · В. Добриянов «Феномен Ванги»"),
    ("Публикации", "360.ru · Комсомольская правда, 30.01.2026 · «Вокруг света» · Wilson Center Digital Archive · закон Украины № 3894-IX"),
    ("Карты", "Natural Earth · условные"),
    ("Музыка", "Jeremy Blake — Missing Persons, Final Girl · Godmode — To Pass Time · Incoming Transition"),
    ("Карточки, линейки, схемы и квитанция", "нарисованы для фильма · подлинников в кадре нет"),
]


def titry(k):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    step = 118
    total = len(TITRY) * step
    y0 = H + 40 - (total + H - 200) * C.clamp(k)
    f1 = C.font("head_r", 34 * s)
    f2 = C.font("head_l", 24 * s)
    for i, (a, b) in enumerate(TITRY):
        y = y0 + i * step
        if y < -80 or y > H + 80:
            continue
        al = int(255 * C.clamp((y - 40) / 120) * C.clamp((H - 40 - y) / 120))
        if i == 0:
            C.tracked(d, (W / 2) * s, y * s, a, C.font("head", 64 * s), C.WHITE + (al,), 0.3, "ms")
            d.rectangle([(W / 2 - 40) * s, (y + 20) * s, (W / 2 + 40) * s, (y + 23) * s], fill=C.RED + (al,))
            continue
        px1 = fit_px(a.upper(), "head_r", 34, W - 2 * SAFE_X, 0.12)
        px2 = fit_px(b.upper(), "head_l", 24, W - 2 * SAFE_X, 0.2)
        C.tracked(d, (W / 2) * s, y * s, a.upper(), C.font("head_r", px1 * s), C.WHITE + (al,), 0.12, "ms")
        C.tracked(d, (W / 2) * s, (y + 42) * s, b.upper(), C.font("head_l", px2 * s), C.GREY + (al,), 0.2, "ms")
    return C.done(lay)


@scene("155")
def s155(t, dur):
    img = C.over(black(), V.cifry(1.0, t, a=0.10, glow=0.3)).convert("RGB")
    lay = titry(C.seg(t, 2.0, dur - 0.5))
    return C.finish(C.over(img, lay).convert("RGB"), t, dur, fi=0.5, fo=1.5, grain_k=0.03, vig=0.3)

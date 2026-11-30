#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Блок 3 «КРЕМЛЬ» и блок 4 «РОССИЯ» — сцены 41-58 (четвёртый кусок, ~184 с)."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import karta as K
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px
from scenes import scene, rel, NOVA, NOVA_BW, CAP_1974, G1, G1_FACE, BALKAN, EURASIA
from scenes2 import src, act, foto_kb, HRON, DOM, shkala
from scenes3 import BREZH
from timing import O2

NOVA_BW2 = dict(zoom=1.26, cx=0.5, cy=0.42)   # меньше кроп, чем NOVA_BW (его замечание 27.11: Ванга мягкая)

# материалы четвёртого куска (archiv/hronika, реестр) — имена по реестру
HRON.update({
    "ilyum": ("hronika/ilyumzhinov_2010.jpg", ("Кирсан Илюмжинов", "2010", "фото М. Алешковского · CC BY-SA 3.0")),
    "zhelev": ("hronika/Zhelev_portrait.jpg", ("Желю Желев", "президент Болгарии 1990–1997", "МИД Болгарии · public domain")),
    "yeltsin96": ("hronika/yeltsin_1996_april_tass.jpg", ("Борис Ельцин", "Белгородская область · апрель 1996", "ИТАР-ТАСС · kremlin.ru · CC BY 4.0")),
    "yeltsin96b": ("hronika/yeltsin_1996_january_sf.jpg", ("Борис Ельцин", "Совет Федерации · январь 1996", "Совет Федерации · CC BY 4.0")),
    "yeltsin96p": ("hronika/Yeltsin_large.jpg", ("Борис Ельцин", "1996", "ИТАР-ТАСС · kremlin.ru · CC BY 4.0")),
    "zima": ("hronika/zima_nikolskaya_church.jpg", ("Суздаль", "Никольская церковь · зима", "фото Hamerani · CC BY-SA 4.0")),
    "zima2": ("hronika/zima_russia2.jpg", ("Подмосковье", "Лобня · зима", "Викисклад · CC BY 3.0")),
})
# куски хроники без перекодирования (реальное начало в исходнике — в REESTR-HRONIKA.tsv)
YELTSIN93 = ("hronika/yeltsin_vancouver_1993.webm", 0.0, ("Борис Ельцин", "Ванкувер · апрель 1993", "Белый дом · public domain"))
GORB = ("hronika/gorbachev_moscow_1988.webm", 8.0, ("Михаил Горбачёв", "Москва · май 1988", "Reagan Library · CC BY 3.0"))

CAP_SVECH = "по книге Инны Свеченовской"
CAP_ILYUM = "по рассказу Кирсана Илюмжинова"


_ilyum = {}


def ilyum_im():
    """фото Илюмжинова: левая часть кадра по лицу — надписи пресс-центра на фоне остаются за кадром"""
    if "im" not in _ilyum:
        im = C.foto(HRON["ilyum"][0])
        w, h = im.size
        _ilyum["im"] = im.crop((int(w * 0.18), 0, w, h))
    return _ilyum["im"]


def r2(sid, x):
    return rel(sid, O2 + x)


def hron_video(key_tuple, vkey, tt, push=0.03, hand=2.0, k_grade=0.8, bw=0.0, shade=0.0, **kw):
    name, s0, cap = key_tuple
    fr = V.vanga(vkey, name, tt, s0, zoom=kw.get("zoom", 1.0), cx=kw.get("cx", 0.5), cy=kw.get("cy", 0.5), push=push, hand=hand, k_grade=k_grade, bw=bw)
    if shade > 0:
        fr = bottom_shade(fr, 360, shade)
    return fr, cap


def bottom_shade(img, h=320, a=0.6):
    return V.top_shade(img.transpose(Image.FLIP_TOP_BOTTOM), h, a).transpose(Image.FLIP_TOP_BOTTOM)


def source_tag(text, k, y=H - 150, color=C.GREY):
    """подпись источника рассказа — справа внизу, над подписью кадра; на чёрном серым, поверх кадра белым"""
    return label(text.upper(), k, y, 28, color, x=W - SAFE_X, anchor="rs", track=0.3)


# ═════════════════════════ 41 · титр КРЕМЛЬ · Брежнев · две минуты ═════════════════════════
@scene("41")
def s41(t, dur):
    c_perv = r2("41", 0.12)
    c_scena = r2("41", 2.06)
    c_vhodit = r2("41", 5.0)
    c_uzn = r2("41", 6.9)
    c_otv = r2("41", 8.06)
    c_bolsh = r2("41", 8.9)
    c_dve = r2("41", 10.29)

    def a_title(tt, d):
        img = C.kb(dark_bg(9, (12, 12, 14)), tt / d, 0.03, 0.5, 0.5)
        img = C.over(img, *act("КРЕМЛЬ", "03", C.seg(tt, 0.0, 1.0), sub="стучится в дверь")).convert("RGB")
        img = C.fade(img, 1 - C.seg(tt, d - 0.5, d))
        return flash(C.grain(img, t, 0.035), tt, 0.1, 0.5)

    def b_brezh(tt, d):
        fr, cap = hron_video(BREZH, "brezh3", tt, push=0.03, hand=2.0, k_grade=0.8)
        lays = [C.caption(*cap, k=C.seg(tt, 0.3, 0.9)),
                word("ПЕРВЫМ НАЗЫВАЮТ", C.seg(tt, 0.1, 0.5), H * 0.80, 70, "head", C.WHITE, 0.1, rise=22),
                source_tag(CAP_SVECH, C.seg(tt, c_scena - 1.5, c_scena - 1.1), H - 92 - 60, C.WHITE)]
        return flash(C.over(fr, *lays).convert("RGB"), tt, 0.08, 0.4)

    def c_dialog(tt, d):
        img = C.kb(dark_bg(20, (14, 14, 17)), tt / d, 0.04, 0.5, 0.5)
        k1 = C.seg(tt, c_uzn - c_vhodit, c_uzn - c_vhodit + 0.7)
        k2 = C.seg(tt, c_bolsh - c_vhodit, c_bolsh - c_vhodit + 0.7)
        lays = [label("ГЕНЕРАЛЬНЫЙ СЕКРЕТАРЬ — С ПОРОГА", C.seg(tt, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
        if k1 > 0:
            lays.append(fx.typed("— Узнаёшь меня?", k1, "serif", 72, C.WHITE, SAFE_X + 30, H * 0.42, 0.0, k2 <= 0, t))
        if k2 > 0:
            lays.append(label("ОНА", C.seg(tt, c_bolsh - c_vhodit - 0.4, c_bolsh - c_vhodit), H * 0.42 + 70, 30, x=SAFE_X + 30, anchor="ls"))
            lays.append(fx.typed("— Большой начальник.", k2, "serif", 72, C.WHITE, SAFE_X + 30, H * 0.42 + 150, 0.0, True, t))
        kd = C.seg(tt, c_dve - c_vhodit, c_dve - c_vhodit + 1.0)
        if kd > 0:
            lays.append(C.big_number("2 МИНУТЫ", None, "весь разговор", kd, cx=W * 0.72, cy=H * 0.72, px=160, count_from=0, rings=False))
        lays.append(source_tag(CAP_SVECH, 1.0))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_title), (1.5, b_brezh), (c_vhodit, c_dialog)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 42 · две минуты · никому не повторил ═════════════════════════
@scene("42")
def s42(t, dur):
    c_chto = r2("42", 12.41)
    c_vyshel = r2("42", 15.83)
    fr, cap = hron_video(BREZH, "brezh4", t, push=0.03, hand=2.0, k_grade=0.85, shade=0.4)
    fr = C.fade(fr, 0.75)
    kq = C.seg(t, c_chto, c_chto + 1.6)
    kv = C.seg(t, c_vyshel, c_vyshel + 0.5)
    lays = [C.caption(*cap, k=1.0), source_tag(CAP_SVECH, C.seg(t, 0.0, 0.3), H - 92 - 60, C.WHITE)]
    if kq > 0:
        lays.append(fx.typed("Что можно сказать за две минуты?", kq, "head_r", 64, C.WHITE, SAFE_X, H * 0.46, 0.02, kv <= 0, t))
    lays.append(word("НИКОМУ НЕ ПОВТОРИЛ", kv, H * 0.46 + 110, 86, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=24))
    return C.finish(C.over(fr, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 43 · 1988 · Горбачёв · первый и последний ═════════════════════════
@scene("43")
def s43(t, dur):
    c_88 = r2("43", 17.6)
    c_pishut = r2("43", 19.2)
    c_vozv = r2("43", 21.3)
    c_cherez = r2("43", 22.52)
    c_pervym = r2("43", 24.0)

    def a_88(tt, d):
        img = C.kb(dark_bg(21, (12, 12, 14)), tt / d, 0.04, 0.5, 0.5)
        return C.grain(C.over(img, word("1988", C.seg(tt, 0.05, 0.5), H * 0.5 + 110, 320, "head", C.WHITE, 0.02, rise=30)).convert("RGB"), t, 0.04)

    def b_gorb(tt, d):
        fr, cap = hron_video(GORB, "gorb", tt, push=0.03, hand=2.0, k_grade=0.8, shade=0.6)
        lays = [C.caption(*cap, k=C.seg(tt, 0.3, 0.9)), source_tag("пишут", C.seg(tt, 0.0, 0.3), H - 92 - 60, C.WHITE),
                word("СКОРО ВОЗВЫСИТСЯ", C.seg(tt, c_vozv - c_pishut, c_vozv - c_pishut + 0.4), H * 0.80, 86, "head", C.WHITE, 0.12, rise=24)]
        kp = C.seg(tt, c_pervym - c_pishut, c_pervym - c_pishut + 0.5)
        if kp > 0:
            fr = C.fade(fr, 1 - 0.35 * kp)
            lays.append(label("ПЕРВЫЙ И ПОСЛЕДНИЙ ПРЕЗИДЕНТ СССР", kp, H * 0.80 + 60, 36, C.WHITE))
        return flash(C.over(fr, *lays).convert("RGB"), tt, 0.08, 0.4)

    fn, tt, d = shots(t, [(0.0, a_88), (c_pishut, b_gorb)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 44 · карта: Карелия · рассказчик с именем · Илюмжинов ═════════════════════════
K.CITIES.update({"Петрозаводск": (34.36, 61.79), "Элиста": (44.26, 46.31)})
RUS = K.Okno(lon=(18.0, 62.0), lat=(38.0, 66.0))


@scene("44")
def s44(t, dur):
    c_dalshe = r2("44", 27.17)
    c_rassk = r2("44", 29.1)
    c_kirsan = r2("44", 31.82)
    c_prez = r2("44", 33.4)

    def a_map(tt, d):
        base = K.base(RUS, hot="Russia")
        base = Image.fromarray(np.clip(np.asarray(base, np.float32) * 1.6, 0, 255).astype(np.uint8), "RGB")
        x, y = RUS.xy(33.0, 63.0)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        for j in range(3):
            ph = (tt * 0.7 + j * 0.33) % 1.0
            rr = (14 + 180 * ph) * SS
            a = int(180 * (1 - ph))
            dd.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], outline=C.RED + (a,), width=3 * SS)
        lays = [C.done(lay), C.text_layer(["КАРЕЛИЯ"], "head_l", 36, C.WHITE, x, y - 40, "ms", 0.4, a=C.seg(tt, 0.3, 0.7)),
                K.city_layer(["Петрич", "Элиста"], C.seg(tt, 0.5, 0.9), okno=RUS, px=28, color=C.GREY),
                K.date_tag("1993", C.seg(tt, 0.1, 0.5), sub="карта условная"),
                label("РАССКАЗЧИК С ИМЕНЕМ И ДОЛЖНОСТЬЮ", C.seg(tt, c_rassk + 0.6, c_rassk + 1.0), H - 120, 34, C.WHITE)]
        img = C.over(base, *lays).convert("RGB")
        img = C.kb(img, tt / d, 0.08, 0.45, 0.3)
        return C.grain(img, t, 0.03)

    def b_kirsan(tt, d):
        cap = HRON["ilyum"][-1]
        true = C.kb(ilyum_im(), tt / d, 0.05, 0.5, 0.22)
        img = fx.proyavka(Image.new("RGB", (W, H), (10, 10, 12)), true, (W * 0.1, 0, W * 0.9, H), C.seg(tt, 0.0, 1.0), seed=17)
        img = V.grade(img, 0.4)
        lays = [C.caption(*cap, k=C.seg(tt, 0.6, 1.1)),
                word("КИРСАН ИЛЮМЖИНОВ", C.seg(tt, 0.2, 0.6), H * 0.80, 96, "head", C.WHITE, 0.12, rise=26),
                label("ПРЕЗИДЕНТ КАЛМЫКИИ", C.seg(tt, c_prez - c_kirsan, c_prez - c_kirsan + 0.4), H * 0.80 + 60, 34, C.WHITE)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.1, 0.5)

    fn, tt, d = shots(t, [(0.0, a_map), (c_kirsan, b_kirsan)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 45 · будешь президентом · Желев · 10 / 8 ═════════════════════════
@scene("45")
def s45(t, dur):
    c_emu = r2("45", 34.78)
    c_bud = r2("45", 38.3)
    c_zhelev = r2("45", 40.14)
    c_vsego = r2("45", 41.49)
    c_sbyl = r2("45", 44.35)
    c_8 = r2("45", 45.92)

    def a_ilyum(tt, d):
        img = V.grade(C.kb(ilyum_im(), (1.0 + tt) / (d + 1.0), 0.05, 0.5, 0.22), 0.4)
        img = C.over(img, C.caption(*HRON["ilyum"][-1], k=1.0)).convert("RGB")
        img = C.fade(img, 0.8)
        kb_ = C.seg(tt, c_bud, c_bud + 0.8)
        lays = [source_tag(CAP_ILYUM, C.seg(tt, 0.1, 0.5), H - 92 - 60, C.WHITE)]
        if kb_ > 0:
            lays.append(fx.typed("«Будешь президентом».", kb_, "serif", 72, C.WHITE, SAFE_X, H * 0.46, 0.0, True, t))
        return C.over(img, *lays).convert("RGB")

    def b_zhelev(tt, d):
        img = foto_kb("zhelev", tt, d, 0.05, 0.5, 0.25, 0.5, C.seg(tt, 0.3, 0.9))
        return flash(C.over(img, word("КАК НАШ ЖЕЛЕВ", C.seg(tt, 0.1, 0.5), H * 0.80, 86, "head", C.WHITE, 0.12, rise=24)).convert("RGB"), tt, 0.08, 0.4)

    def c_schet(tt, d):
        img = C.kb(dark_bg(22, (14, 14, 17)), tt / d, 0.04, 0.5, 0.5)
        k10 = C.seg(tt, 0.3, 1.3)
        k8 = C.seg(tt, c_8 - c_vsego, c_8 - c_vsego + 0.9)
        lays = [label("ПРЕДСКАЗАНИЙ О СЕБЕ", C.seg(tt, 0.0, 0.4), H * 0.5 - 220, 40, x=W * 0.3),
                C.big_number("10", None, None, k10, cx=W * 0.3, cy=H * 0.5, px=300, count_from=0, rings=False, color=C.WHITE)]
        if k8 > 0:
            lays.append(label("СБЫЛИСЬ, ГОВОРИТ ОН", C.seg(tt, c_sbyl - c_vsego, c_sbyl - c_vsego + 0.4), H * 0.5 - 220, 40, x=W * 0.7))
            lays.append(C.big_number("8", None, None, k8, cx=W * 0.7, cy=H * 0.5, px=300, count_from=0))
        lays.append(source_tag(CAP_ILYUM, 1.0))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_ilyum), (c_zhelev, b_zhelev), (c_vsego, c_schet)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 46 · август 1993 · Карелия → Болгария · президент хромает ═════════════════════════
@scene("46")
def s46(t, dur):
    c_avg = r2("46", 47.03)
    c_vstr = r2("46", 48.94)
    c_letit = r2("46", 52.0)
    c_vhodit = r2("46", 54.0)
    c_slepaya = r2("46", 54.8)
    c_hrom = r2("46", 58.3)
    c_sovet = r2("46", 60.11)
    c_zhenu = r2("46", 61.46)

    def a_yeltsin(tt, d):
        fr, cap = hron_video(YELTSIN93, "y93", tt, push=0.03, hand=2.0, k_grade=0.8)
        lays = [K.date_tag("АВГУСТ 1993", C.seg(tt, 0.1, 0.5), sub="Карелия"), C.caption(*cap, k=C.seg(tt, 0.3, 0.9))]
        return flash(C.over(fr, *lays).convert("RGB"), tt, 0.08, 0.4)

    def b_map(tt, d):
        base = K.base(RUS, hot="Russia")
        base = Image.fromarray(np.clip(np.asarray(base, np.float32) * 1.6, 0, 255).astype(np.uint8), "RGB")
        kl = C.seg(tt, 0.1, 1.6)
        lays = [K.line_layer([(33.0, 63.0), K.CITIES["Петрич"]], kl, okno=RUS, width=5, dash=(18, 14), glow=True, head=True),
                C.text_layer(["КАРЕЛИЯ"], "head_l", 36, C.WHITE, *RUS.xy(33.0, 63.0), "ms", 0.4, a=1.0),
                K.city_layer(["Петрич"], 1.0, okno=RUS, px=34),
                K.date_tag("НА СЛЕДУЮЩИЙ ДЕНЬ", C.seg(tt, 0.05, 0.4), px=48, sub="летит в Болгарию")]
        img = C.over(base, *lays).convert("RGB")
        return C.grain(C.kb(img, tt / d, 0.08, 0.4, 0.5), t, 0.03)

    def c_vanga(tt, d):
        img = V.vanga("g1a4", G1, tt, G1_FACE + 2.0, push=0.04, hand=2.5, k_grade=0.7, bw=1.0, **NOVA_BW2)
        kh = C.seg(tt, c_hrom - c_vhodit, c_hrom - c_vhodit + 0.8)
        ks = C.seg(tt, c_zhenu - c_vhodit, c_zhenu - c_vhodit + 0.8)
        lays = [C.caption(*CAP_1974, k=C.seg(tt, 0.3, 0.9)), source_tag(CAP_ILYUM, C.seg(tt, 0.1, 0.5), H - 92 - 60, C.WHITE),
                label("НИКОГДА НЕ ВИДЕЛА ЕЛЬЦИНА", C.seg(tt, c_slepaya - c_vhodit + 0.8, c_slepaya - c_vhodit + 1.2) * (1 - kh), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
        if kh > 0:
            img = C.fade(img, 1 - 0.3 * kh)
            lays.append(fx.typed("«Ваш президент хромает».", kh, "serif", 72, C.WHITE, SAFE_X, H * 0.46, 0.0, ks <= 0, t))
        if ks > 0:
            lays.append(fx.typed("«Пусть слушается жену».", ks, "serif", 72, C.WHITE, SAFE_X, H * 0.46 + 110, 0.0, True, t))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.06, 0.3)

    fn, tt, d = shots(t, [(0.0, a_yeltsin), (c_letit, b_map), (c_vhodit, c_vanga)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 47 · три года · весна 1996 · 2 % ═════════════════════════
@scene("47")
def s47(t, dur):
    c_tri = r2("47", 63.46)
    c_vesna = r2("47", 64.65)
    c_do = r2("47", 66.26)
    c_reyt = r2("47", 69.28)
    c_2 = r2("47", 70.3)

    def a_gody(tt, d):
        img = C.kb(dark_bg(23, (12, 12, 14)), tt / d, 0.04, 0.5, 0.5)
        k = C.seg(tt, c_tri, c_tri + 1.2)
        lays = [source_tag(CAP_ILYUM, C.seg(tt, 0.0, 0.5), H - 150)]
        if k > 0:
            lays.append(fx.flip_number(["1993", "1994", "1995", "1996"], k, W / 2, H * 0.5, 300))
        if k >= 1:
            lays.append(C.text_layer(["1996"], "head", 300, C.WHITE, W / 2, H * 0.5 + 300 * 0.36, "ms", 0.02, a=C.seg(tt, c_tri + 1.2, c_tri + 1.5)))
        lays.append(label("ВЕСНА · ДО ВЫБОРОВ СЧИТАНЫЕ НЕДЕЛИ", C.seg(tt, c_vesna + 0.3, c_vesna + 0.7), H * 0.5 + 200, 36, C.WHITE))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.04)

    def b_2(tt, d):
        img = C.kb(dark_bg(24, (12, 12, 14)), tt / d, 0.05, 0.5, 0.5)
        k = C.seg(tt, 0.1, 1.5)
        lays = [C.big_number("2 %", "РЕЙТИНГ ЕЛЬЦИНА · ВЕСНА 1996", "по опросам того времени", k, px=360, count_from=0)]
        return flash(C.grain(C.over(img, *lays).convert("RGB"), t, 0.04), tt, 0.06, 0.3)

    fn, tt, d = shots(t, [(0.0, a_gody), (c_reyt, b_2)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 48 · Ельцин в Совете Федерации · отменить выборы? · пресс-секретарь едет в Петрич ═════════════════════════
@scene("48")
def s48(t, dur):
    c_vokrug = r2("48", 71.30)
    c_otmen = r2("48", 73.0)
    c_togda = r2("48", 76.70)
    c_medv = r2("48", 79.29)
    c_vopros = r2("48", 80.46)

    def a_gaz(tt, d):
        img = foto_kb("yeltsin96b", tt, d, 0.06, 0.45, 0.4, 0.6, C.seg(tt, 0.3, 0.9))
        img = C.fade(img, 0.62)
        k2 = C.seg(tt, 0.2, 0.8)
        lays = [label("ВОКРУГ НЕГО УЖЕ ОБСУЖДАЮТ", C.seg(tt, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
                C.text_layer(["2 %"], "head", 260, C.RED, W * 0.80, H * 0.50, "ms", 0.02, a=k2),
                word("НЕ ОТМЕНИТЬ ЛИ ВЫБОРЫ СОВСЕМ?", C.seg(tt, c_otmen - c_vokrug, c_otmen - c_vokrug + 0.5), H * 0.80, 70, "head", C.WHITE, 0.1, rise=22)]
        img = C.over(V.top_shade(img, 220, 0.45), *lays).convert("RGB")
        return flash(img, tt, 0.08, 0.4)

    def b_edet(tt, d):
        base = K.base(RUS, hot="Russia")
        base = Image.fromarray(np.clip(np.asarray(base, np.float32) * 1.6, 0, 255).astype(np.uint8), "RGB")
        kl = C.seg(tt, 0.2, 1.8)
        lays = [K.line_layer([K.CITIES["Москва"], K.CITIES["Петрич"]], kl, okno=RUS, width=5, dash=(18, 14), glow=True, head=True),
                K.city_layer(["Москва", "Петрич"], 1.0, okno=RUS, px=34),
                K.date_tag("В ПЕТРИЧ", C.seg(tt, 0.05, 0.4), px=48, sub="едет пресс-секретарь"),
                word("СЕРГЕЙ МЕДВЕДЕВ", C.seg(tt, c_medv - c_togda, c_medv - c_togda + 0.4), H - 150, 76, "head", C.WHITE, 0.12, rise=22),
                label("С ОДНИМ ВОПРОСОМ", C.seg(tt, c_vopros - c_togda, c_vopros - c_togda + 0.4), H - 100, 36, C.WHITE)]
        img = C.over(base, *lays).convert("RGB")
        return flash(C.grain(C.kb(img, tt / d, 0.08, 0.45, 0.5), t, 0.03), tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_gaz), (c_togda, b_edet)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 49 · «Будет ваш Борис президентом» ═════════════════════════
@scene("49")
def s49(t, dur):
    c_otvet = r2("49", 81.70)
    c_budet = r2("49", 84.72)
    img = C.kb(dark_bg(9, (10, 10, 12)), t / dur, 0.03, 0.5, 0.5)
    kq = C.seg(t, c_budet, c_budet + 1.5)
    lays = [label("ОТВЕТ", C.seg(t, c_otvet, c_otvet + 0.4), 150, 40, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_otvet, c_otvet + 0.4), SAFE_X, SAFE_X + 70, 164, 3),
            source_tag(CAP_ILYUM, C.seg(t, c_otvet + 0.5, c_otvet + 0.9), H - 150)]
    lays += V.quote_lines(["Будет ваш Борис президентом."], [kq], y0=H * 0.46, px=92)
    lays.append(V.big_quote_mark(C.seg(t, c_budet, c_budet + 0.4), y=H * 0.46 - 40))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 50 · 3 июля 1996 · второй тур · побеждает ═════════════════════════
@scene("50")
def s50(t, dur):
    c_3 = r2("50", 87.28)
    c_tur = r2("50", 89.50)
    c_pob = r2("50", 90.56)

    def a_date(tt, d):
        img = C.kb(dark_bg(26, (12, 12, 14)), tt / d, 0.04, 0.5, 0.5)
        k = C.seg(tt, 0.4, c_3 + 0.6)
        lays = [fx.flip_number(["16 ИЮНЯ", "3 ИЮЛЯ"], k, W / 2, H * 0.48, 220) if k > 0 else None,
                label("1996", C.seg(tt, 0.0, 0.4), H * 0.48 - 200, 44),
                label("ВТОРОЙ ТУР", C.seg(tt, c_tur - 0.0, c_tur + 0.4), H * 0.48 + 130, 40, C.WHITE)]
        if k >= 1:
            lays.append(C.text_layer(["3 ИЮЛЯ"], "head", 220, C.RED, W / 2, H * 0.48 + 220 * 0.36, "ms", 0.02, a=C.seg(tt, c_3 + 0.6, c_3 + 0.9)))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.04)

    def b_pob(tt, d):
        img = foto_kb("yeltsin96", tt, d, 0.06, 0.5, 0.3, 0.5, C.seg(tt, 0.3, 0.9))
        return flash(C.over(img, word("ЕЛЬЦИН ПОБЕЖДАЕТ", C.seg(tt, 0.1, 0.5), H * 0.80, 96, "head", C.WHITE, 0.12, rise=26)).convert("RGB"), tt, 0.08, 0.4)

    fn, tt, d = shots(t, [(0.0, a_date), (c_pob, b_pob)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 51 · инаугурация · месяц и восемь дней · уйдёт сам ═════════════════════════
@scene("51")
def s51(t, dur):
    c_cherez = r2("51", 92.15)
    c_no = r2("51", 94.63)
    c_nedolgo = r2("51", 98.80)
    c_sam = r2("51", 100.60)

    def a_inaug(tt, d):
        img = foto_kb("yeltsin96p", tt, d, 0.06, 0.5, 0.3, 0.55, C.seg(tt, 0.3, 0.9))
        k = C.seg(tt, c_cherez + 0.9, c_cherez + 1.8)
        lays = [K.date_tag("9 АВГУСТА 1996", C.seg(tt, 0.1, 0.5), sub="инаугурация")]
        if k > 0:
            img = C.fade(img, 1 - 0.35 * k)
            lays.append(C.big_number("38 ДНЕЙ", None, "месяц и восемь дней — и её не стало", k, cx=W / 2, cy=H * 0.5, px=220, count_from=0))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.4)

    def b_sam(tt, d):
        img = C.kb(dark_bg(27, (12, 12, 14)), tt / d, 0.04, 0.5, 0.5)
        k1 = C.seg(tt, c_nedolgo - c_no, c_nedolgo - c_no + 0.9)
        k2 = C.seg(tt, c_sam - c_no, c_sam - c_no + 0.7)
        lays = [label("ПРО ЕЛЬЦИНА · КАК РАССКАЗЫВАЮТ", C.seg(tt, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
        if k1 > 0:
            lays.append(fx.typed("«Пробудет недолго.", k1, "serif", 80, C.WHITE, SAFE_X + 30, H * 0.46, 0.0, k2 <= 0, t))
        if k2 > 0:
            lays.append(fx.typed("И уйдёт сам».", k2, "serif", 80, C.WHITE, SAFE_X + 30, H * 0.46 + 110, 0.0, True, t))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_inaug), (c_no, b_sam)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 52 · вернёмся · не только о людях Кремля ═════════════════════════
@scene("52")
def s52(t, dur):
    c_k = r2("52", 101.88)
    c_potomu = r2("52", 104.25)
    c_strane = r2("52", 106.9)
    img = V.vanga("g1p2", G1, t, (1505.0 - 1473.08) + 3.0, push=0.03, hand=2.5, k_grade=0.7, bw=1.0, **NOVA_BW2)
    ks = C.seg(t, c_strane + 0.6, c_strane + 1.0)
    img = C.fade(img, 1 - 0.4 * ks)
    lays = [C.caption(*CAP_1974, k=C.seg(t, 0.3, 0.9)),
            label("К ЭТОМУ МЫ ВЕРНЁМСЯ", C.seg(t, c_k, c_k + 0.4) * (1 - C.seg(t, c_potomu, c_potomu + 0.3)), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            word("О САМОЙ СТРАНЕ", ks, H * 0.80, 110, "head", C.WHITE, 0.14, rise=26)]
    return C.finish(flash(C.over(img, *lays).convert("RGB"), t, 0.06, 0.3), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 53-58 · блок 4 «РОССИЯ»: зимнее поле, цитаты титрами ═════════════════════════
_zima_im = {}


def sneg(tt, n=140, seed=4):
    """редкий медленный снег поверх зимнего кадра — чтобы фон жил, без синтетики в самой картинке"""
    rng = np.random.default_rng(seed)
    x0 = rng.random(n) * W
    y0 = rng.random(n) * H
    vy = 22 + rng.random(n) * 26
    vx = rng.random(n) * 10 - 5
    r = 1.2 + rng.random(n) * 2.2
    ph = rng.random(n) * 6.28
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    for i in range(n):
        x = (x0[i] + vx[i] * tt + 14 * math.sin(tt * 0.6 + ph[i])) % W
        y = (y0[i] + vy[i] * tt) % H
        a = int(120 + 80 * math.sin(tt * 1.3 + ph[i]))
        rr = r[i] * SS
        d.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], fill=(250, 250, 252, a))
    return C.done(lay)


def zima_fon(key, tt, dark=0.78, foto="zima", cx=0.52, cy=0.42, T=75.0):
    """спокойный зимний фон блока 4: медленный наезд, притемнение, чтобы белые титры читались на снегу.
    Было одно фото на все сцены 53-58 (~60 с) — его замечание 30.11 п.3: «одна и та же фотография слишком долго»;
    теперь фон чередуется: foto="zima" (Суздаль) / "zima2" (второй зимний пейзаж), ключ key — свой кеш и свой отсчёт."""
    if foto not in HRON:
        foto = "zima"
    name, cap = HRON[foto][0], HRON[foto][-1]
    if name not in _zima_im:
        _zima_im[name] = C.foto(name)
    fr = C.kb(_zima_im[name], min(tt / T, 1.0), 0.12, cx, cy)
    fr = V.grade(fr, 0.45)
    fr = C.fade(fr, dark)
    fr = bottom_shade(fr, 300, 0.55)
    fr = C.over(fr, sneg(tt)).convert("RGB")
    return fr, cap


@scene("53")
def s53(t, dur):
    c_o = r2("53", 108.75)
    c_te = r2("53", 112.49)
    c_lyubila = r2("53", 114.9)
    c_mesto = r2("53", 116.39)

    def a_title(tt, d):
        img = C.kb(dark_bg(9, (12, 12, 14)), tt / d, 0.03, 0.5, 0.5)
        img = C.over(img, *act("РОССИЯ", "04", C.seg(tt, 0.0, 1.0), sub="слова о стране")).convert("RGB")
        img = C.fade(img, 1 - C.seg(tt, d - 0.5, d))
        return flash(C.grain(img, t, 0.035), tt, 0.1, 0.5)

    T2 = c_lyubila - 1.6   # смена кадра перед «Россию она любила»

    def b_zima(tt, d):
        fr, cap = zima_fon("zima1", tt)
        lays = [C.caption(*cap, k=C.seg(tt, 0.5, 1.2)),
                label("СЛОВА О СТРАНЕ", C.seg(tt, 1.0, 1.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 1.0, 1.4), SAFE_X, SAFE_X + 70, 164, 3)]
        return flash(C.over(fr, *lays).convert("RGB"), tt, 0.1, 0.5)

    def c_zima2(tt, d):
        fr, cap = zima_fon("zima1b", tt, foto="zima2", cx=0.45, cy=0.5, T=40.0)
        lays = [C.caption(*cap, k=C.seg(tt, 0.3, 0.9)),
                word("РОССИЮ ОНА ЛЮБИЛА", C.seg(tt, 0.1, 0.5), H * 0.80, 86, "head", C.WHITE, 0.12, rise=24),
                label("ОСОБОЕ МЕСТО В ТОМ, ЧТО БУДЕТ С МИРОМ", C.seg(tt, c_mesto - T2 + 0.8, c_mesto - T2 + 1.2), H * 0.80 + 60, 34, C.WHITE)]
        return flash(C.over(fr, *lays).convert("RGB"), tt, 0.1, 0.5)

    fn, tt, d = shots(t, [(0.0, a_title), (1.5, b_zima), (T2, c_zima2)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("54")
def s54(t, dur):
    fr, cap = zima_fon("zima1b", t + 8.0, foto="zima2", cx=0.45, cy=0.5, T=40.0)
    lays = [C.caption(*cap, k=1.0),
            label("ТАК, КАК ИХ ПЕРЕДАЮТ ТЕ, КТО СИДЕЛ НАПРОТИВ НЕЁ", C.seg(t, r2("54", 121.5), r2("54", 121.9)), H - 150, 34, C.WHITE)]
    return C.finish(C.over(fr, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


QUOTES4 = [
    ("«Всё растает, словно лёд. Только одно останется нетронутым:", "слава Владимира, слава России».", "писатель Валентин Сидоров · встреча 1979 года", 125.04, 131.21),
    ("«Надо Россию слушаться».", None, "Кирсан Илюмжинов", 131.70, 132.71),
    ("«Россия — праматерь всех славянских держав».", None, "по книге её племянницы", 133.25, 135.65),
    ("«Без России у Болгарии нет будущего».", None, "по книге её племянницы", 136.07, 139.21),
    ("«России будет плохо. Но на колени она не упадёт никогда.", "Потому что русский дух непобедим».", "её переводчик Тодор Тодоров", 139.66, 143.91),
]


@scene("55")
def s55(t, dur):
    t_sw = r2("55", QUOTES4[2][3]) - 0.3   # смена фона перед третьей цитатой
    if t < t_sw:
        fr, cap = zima_fon("zima3", t + 5.0, dark=0.55, foto="zima", cx=0.30, cy=0.55, T=60.0)
    else:
        fr, cap = zima_fon("zima3b", t - t_sw + 3.0, dark=0.55, foto="zima2", cx=0.60, cy=0.40, T=50.0)
        fr = flash(fr, t - t_sw, 0.1, 0.4)
    lays = [C.caption(*cap, k=1.0)]
    for i, (l1, l2, who, a, b) in enumerate(QUOTES4):
        ta, tb = r2("55", a), r2("55", b)
        k_in = C.seg(t, ta - 0.1, ta + 0.5)
        # уход — к началу СЛЕДУЮЩЕЙ цитаты (паузы между фразами 0,4-0,5 с, две цитаты разом на экране не бывают)
        k_out = C.seg(t, r2("55", QUOTES4[i + 1][3]) - 0.5, r2("55", QUOTES4[i + 1][3]) - 0.1) if i < len(QUOTES4) - 1 else 0.0
        k = k_in * (1 - k_out)
        if k <= 0:
            continue
        kk = C.out_cubic(k_in)
        y = H * 0.40
        p1 = fit_px(l1, "serif", 60, W - 2 * SAFE_X - 40)
        lays.append(C.text_layer([l1], "serif", p1, C.WHITE, W / 2, y + (1 - kk) * 20, "ms", 0.0, a=k))
        if l2:
            p2 = fit_px(l2, "serif", 60, W - 2 * SAFE_X - 40)
            lays.append(C.text_layer([l2], "serif", p2, C.WHITE, W / 2, y + 80 + (1 - kk) * 20, "ms", 0.0, a=k))
        lays.append(label(who, k * C.seg(t, ta + 0.6, ta + 1.0), y + (170 if l2 else 90), 30, C.WHITE))
    return C.finish(C.over(fr, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


@scene("56")
def s56(t, dur):
    c_posl = r2("56", 144.83)
    c_chetv = r2("56", 146.0)
    c_vostok = r2("56", 147.9)
    fr, cap = zima_fon("zima4", t + 20.0, dark=0.55, foto="zima", cx=0.62, cy=0.35, T=45.0)
    k1 = C.seg(t, c_chetv, c_chetv + 2.5)
    lays = [C.caption(*cap, k=1.0), label("И ПОСЛЕДНЕЕ", C.seg(t, c_posl, c_posl + 0.4), H * 0.40 - 90, 36, C.WHITE)]
    if k1 > 0:
        lays.append(fx.typed("В первой четверти XXI века на Востоке", k1, "serif", 60, C.WHITE, SAFE_X + 40, H * 0.40, 0.0, False, t))
        k2 = C.seg(t, c_vostok + 0.6, c_vostok + 2.6)
        if k2 > 0:
            lays.append(fx.typed("поднимется могучая православная страна.", k2, "serif", 60, C.WHITE, SAFE_X + 40, H * 0.40 + 80, 0.0, True, t))
    lays.append(label("по рассказу Сергея Косторного", C.seg(t, c_vostok + 2.4, c_vostok + 2.8), H * 0.40 + 170, 30, C.WHITE, x=SAFE_X + 40, anchor="ls"))
    return C.finish(C.over(fr, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


def shkala_veka(k_line, k_2025, k_dalshe):
    """шкала века: 2000 … 2025, дальше пусто"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    x0, x1, y = SAFE_X + 60, W - SAFE_X - 60, H * 0.58
    d.line([(x0 * s, y * s), ((x0 + (x1 - x0) * C.out_cubic(k_line)) * s, y * s)], fill=(90, 90, 96, 255), width=2 * s)
    for i, yr in enumerate(range(2000, 2101, 25)):
        x = x0 + (x1 - x0) * i / 4
        a = int(255 * C.clamp(k_line * 4 - i))
        if a <= 0:
            continue
        d.line([(x * s, (y - 12) * s), (x * s, (y + 12) * s)], fill=(140, 140, 146, a), width=2 * s)
        C.tracked(d, x * s, (y + 56) * s, str(yr), C.font("head_l", 30 * s), C.GREY + (a,), 0.1, "ms")
    xq = x0 + (x1 - x0) * 0.25
    if k_2025 > 0:
        d.line([(x0 * s, (y + 3) * s), ((x0 + (xq - x0) * C.out_cubic(k_2025)) * s, (y + 3) * s)], fill=C.RED + (255,), width=8 * s)
        a = int(255 * C.seg(k_2025, 0.7, 1.0))
        d.ellipse([(xq - 12) * s, (y - 12) * s, (xq + 12) * s, (y + 12) * s], fill=C.RED + (a,))
        C.tracked(d, xq * s, (y - 40) * s, "2025", C.font("head", 64 * s), C.WHITE + (a,), 0.04, "ms")
        C.tracked(d, xq * s, (y - 110) * s, "ПЕРВАЯ ЧЕТВЕРТЬ ЗАКОНЧИЛАСЬ", C.font("head_l", 28 * s), C.GREY + (a,), 0.3, "ms")
    if k_dalshe > 0:
        a = int(255 * k_dalshe)
        C.tracked(d, ((xq + x1) / 2) * s, (y - 40) * s, "ДАЛЬШЕ — ПУСТО", C.font("head_l", 34 * s), C.GREY2 + (a,), 0.3, "ms")
    return C.done(lay)


@scene("57")
def s57(t, dur):
    c_perv = r2("57", 150.87)
    c_2025 = r2("57", 152.6)
    img = C.kb(dark_bg(28, (12, 12, 14)), t / dur, 0.03, 0.5, 0.5)
    lay = shkala_veka(C.seg(t, 0.1, 1.2), C.seg(t, c_perv + 0.3, c_2025 + 0.6), C.seg(t, c_2025 + 1.0, c_2025 + 1.4))
    return C.finish(C.grain(C.over(img, lay).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("58")
def s58(t, dur):
    c_slava = r2("58", 154.08)
    c_kakogo = r2("58", 155.49)
    c_zapomn = r2("58", 158.57)
    c_otvet = r2("58", 160.2)
    c_ne_tot = r2("58", 161.9)
    img = C.kb(dark_bg(9, (10, 10, 12)), t / dur, 0.03, 0.5, 0.5)
    k1 = C.seg(t, c_slava, c_slava + 0.5)
    k2 = C.seg(t, c_kakogo, c_kakogo + 1.0)
    k3 = C.seg(t, c_zapomn, c_zapomn + 0.5)
    k4 = C.seg(t, c_ne_tot, c_ne_tot + 0.5)
    lays = [word("СЛАВА ВЛАДИМИРА", k1, H * 0.40, 120, "head", C.WHITE, 0.1, rise=26)]
    if k2 > 0:
        px = fit_px("Какого Владимира?", "head_r", 96, W - 2 * SAFE_X, 0.02)
        lays.append(fx.typed("Какого Владимира?", k2, "head_r", px, C.RED, W / 2 - 420, H * 0.40 + 150, 0.02, k3 <= 0, t))
    lays.append(label("ЗАПОМНИТЕ ЭТОТ ВОПРОС", k3, H * 0.40 + 260, 40, C.GREY))
    lays.append(label("ОТВЕТ ЕСТЬ. И ОН НЕ ТОТ, КОТОРОГО ВЫ ЖДЁТЕ", k4, H * 0.40 + 320, 40, C.WHITE))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.7, grain_k=0.0, vig=0.3)

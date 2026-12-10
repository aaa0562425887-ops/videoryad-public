#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — пятый кусок: блок 5 «Кажетта: новый режим и женщина во главе», сцены 85–102
(голос 773,05–977,0 с ≈ 3:24 + две вставки её голоса ≈ 16 с).

Новые приёмы этого куска (на полку после приёмки):
* ПИРАМИДА ВЛАСТИ — три яруса; верх гаснет («не в самых верхах»), нижний ярус загорается («новые министры»).
* ПУСТОЕ ДОСЬЕ — карточка с полями ИМЯ · ВОЗРАСТ · СЕМЬЯ · ПРЕЕМНИЦА · ПУТЬ К ВЛАСТИ · ГОД; каждое поле получает красный прочерк.
* ФОТОРОБОТ — силуэт, вокруг которого по одной выскакивают приметы с выносками.
* СКЛЕЙКА — две фразы на одной звуковой дорожке соединены красной нитью; нить рвётся: «ответ на другой вопрос».
* ЧУЖИЕ ПРОРОЧЕСТВА — четыре карточки летят к её портрету, отскакивают и уходят к настоящим авторам.
* ЧЕТЫРЕ ГОРОДА ПО ПОРЯДКУ — полароиды Вашингтон → Париж → Берлин → Москва с номерами.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import karta as K
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px
from scenes import rel, badge, rings_at, phone_layer, paper_card, video_card, foto_bg, silhouette, _foto
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol
from scenes4 import KZ, CAP, kz_frame, kz_card, kaz_bg

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


V.SHOTS.update({
    "gorodche_2023": ("shot_gorodche_2023.png", "ГОРОДЧЕ", "февраль 2023", "Экстрасенсы напророчили Путину большие неприятности", "В выборные годы — политические сложности и предательство в близком окружении."),
})
V.SHOT_VIEW["gorodche_2023"] = (420, 0)
V.SHOT_W["gorodche_2023"] = 1000
V.SHOT_X["gorodche_2023"] = 800

# ─────────────────────────── карта Европа — Ближний Восток ───────────────────────────
K.CITIES.update({"Стамбул": (28.98, 41.01), "Париж": (2.35, 48.86), "Тегеран": (51.39, 35.69), "Берлин": (13.40, 52.52),
                 "Вашингтон": (-77.04, 38.90)})
EUR = K.Okno(lon=(-16.0, 82.0), lat=(22.0, 66.0))
_bg_cache = {}


def eur_bg(tt, d, dark=0.3, zoom=0.04, cx=0.5, cy=0.5, gain=2.2):
    if "eur" not in _bg_cache:
        base = K.base(EUR, hot="Russia").convert("RGB")
        a = np.asarray(base, np.float32) * gain
        _bg_cache["eur"] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    img = C.kb(_bg_cache["eur"], tt / max(0.5, d), zoom, cx, cy)
    return C.fade(img, 1 - dark)


def city_pol(name, stem, k, x, y, w=300, h=330, ang=0.0):
    if k <= 0:
        return None
    tex = V.portret(_foto(stem), w, h, [name], bw=False, cy_crop=0.4)
    return V.portret_layer(tex, x, y, k, ang=ang, rise=60)


# ═════════════════════════ 85 · теперь о власти: новый режим и женщина во главе ═════════════════════════
@scene("85")
def s85(t, dur):
    c_vlast = rel("85", 773.9)
    c_rezhim = rel("85", 776.9)
    c_zhen = rel("85", 778.2)
    img = C.kb(dark_bg(seed=51, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ТЕПЕРЬ — О ВЛАСТИ", C.seg(t, c_vlast, c_vlast + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vlast, c_vlast + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(kz_card("td_2507", t, 30.0 + t, 460, 440), W * 0.20, H * 0.58, C.seg(t, 0.1, 0.6), ang=-2.0, rise=60)]
    kr = C.seg(t, c_rezhim, c_rezhim + 0.5)
    if kr > 0:
        lays.append(V.portret_layer(pcard("novrezhim", 440, 420, ["что это и когда"], big="РЕЖИМ", seed=61), W * 0.52, H * 0.58, kr, ang=2.0, rise=70))
        lays.append(word("НОВЫЙ РЕЖИМ", kr, H * 0.26, 72, "head", C.WHITE, 0.08, x=W * 0.52, anchor="ms", rise=20))
    kz = C.seg(t, c_zhen, c_zhen + 0.5)
    if kz > 0:
        lays.append(silhouette(kz, W * 0.82, H * 0.60, 440))
        lays.append(word("ЖЕНЩИНА ВО ГЛАВЕ", kz, H * 0.26, 64, "head", C.WHITE, 0.08, x=W * 0.82, anchor="ms", rise=20, maxw=W * 0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 86 · апрель 2025 · Димов · революция на востоке · Турция, Франция, Иран ═════════════════════════
@scene("86")
def s86(t, dur):
    c_apr = rel("86", 780.26)
    c_ved = rel("86", 782.23)
    c_god = rel("86", 784.87)
    c_mir = rel("86", 787.59)
    c_rev = rel("86", 788.3)
    c_tur = rel("86", 790.55)
    c_fr = rel("86", 791.99)
    c_ir = rel("86", 792.96)

    def a_card(tt, d):
        img = C.kb(dark_bg(seed=53, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [K.date_tag("АПРЕЛЬ 2025", C.seg(tt, 0.0, 0.4)),
                V.portret_layer(kz_card("dimov_2504", tt, 30.0 + tt, 720, 540), W * 0.68, H * 0.46, C.seg(tt, c_ved - c_apr - 0.3, c_ved - c_apr + 0.3), ang=-1.5, rise=70),
                label("ПОДКАСТ ДИМОВА · ВЕДУЩИЙ СПРАШИВАЕТ", C.seg(tt, c_ved - c_apr, c_ved - c_apr + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, c_ved - c_apr, c_ved - c_apr + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        kg = C.seg(tt, c_god - c_apr, c_god - c_apr + 0.4)
        if kg > 0:
            lays.append(word("— КАКИМ БУДЕТ ГОД ДЛЯ РОССИИ?", kg, H * 0.42, 52, "head", C.GREY_L, 0.06, x=SAFE_X, anchor="ls", rise=16, maxw=W * 0.40))
        return C.over(img, *lays).convert("RGB")

    def b_map(tt, d):
        img = eur_bg(tt, d, dark=0.35, zoom=0.05, cx=0.45, cy=0.5)
        lays = [label("ОНА ОТВЕЧАЕТ ПРО ВЕСЬ МИР", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                badge("sam", C.seg(tt, 0.3, 0.8), SAFE_X + 150, 215, px=30)]
        kr = C.seg(tt, c_rev - c_mir, c_rev - c_mir + 0.45)
        if kr > 0:
            lays.append(word("СИЛЬНАЯ РЕВОЛЮЦИЯ НА ВОСТОКЕ", kr, H * 0.30, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20, maxw=W * 0.8))
        for name, stem, c, ang in (("Турция", "istanbul_a", c_tur, -4.0), ("Франция", "paris_a", c_fr, 3.0), ("Иран", "tehran_a", c_ir, -2.0)):
            city = {"Турция": "Стамбул", "Франция": "Париж", "Иран": "Тегеран"}[name]
            x, y = EUR.xy(*K.CITIES[city])
            k = C.seg(tt, c - c_mir, c - c_mir + 0.6)
            if k > 0:
                lays.append(rings_at(x, y, tt, 1.0, a0=160))
                lays.append(city_pol(name, stem, k, x, y - 200, ang=ang))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_card), (c_mir, b_map)], dur)
    out = fn(tt, d)
    for c in (c_tur, c_fr, c_ir):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 87 · дословно: устали жить в старом режиме · придёт новый режим · и в Россию ═════════════════════════
@scene("87")
def s87(t, dur):
    c_dosl = rel("87", 794.64)
    c_ustali = rel("87", 795.3)
    c_pridet = rel("87", 797.36)
    c_rossiya = rel("87", 798.70)
    img = C.kb(dark_bg(seed=55, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [V.portret_layer(kz_card("dimov_2504", t, 52.0 + t, 640, 480), W * 0.26, H * 0.50, 1.0, ang=1.5, rise=0),
            badge("sam", C.seg(t, c_dosl, c_dosl + 0.5), W * 0.70, 150, px=36),
            label("ДОСЛОВНО", C.seg(t, c_dosl, c_dosl + 0.4), 215, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.4)]
    x0 = W * 0.52
    for i, (txt, c, px, col) in enumerate((("— УЖЕ УСТАЛИ ОНИ ЖИТЬ В СТАРОМ РЕЖИМЕ", c_ustali, 44, C.GREY_L), ("— ПРИДЁТ НОВЫЙ РЕЖИМ", c_pridet, 64, C.WHITE), ("— И В РОССИЮ ПРИДЁТ НОВЫЙ РЕЖИМ", c_rossiya, 56, C.WHITE))):
        k = C.seg(t, c, c + 1.0)
        if k > 0:
            p = fit_px(txt, "head", px, W - SAFE_X - x0 - 20, 0.04)
            lays.append(fx.typed(txt, k, "head", p, col, x0, H * 0.40 + i * 110, 0.04, k < 1, t))
    kr = C.seg(t, c_rossiya + 0.8, c_rossiya + 1.2)
    if kr > 0:
        lays.append(red_line(kr, x0, x0 + 560, H * 0.40 + 2 * 110 + 24, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 87b · ВСТАВКА: её голос — «устали жить в старом режиме… в Россию придёт новый режим» (Димов, 52,3–59,3 с) ═════════════════════════
@scene("87b")
def s87b(t, dur):
    img = C.kb(dark_bg(seed=55, tone=(24, 23, 26)), (t + 7) / max(0.5, dur + 7), 0.03, 0.5, 0.5)
    lays = [V.portret_layer(kz_card("dimov_2504", t, 52.3, 900, 640), W * 0.34, H * 0.50, 1.0, ang=1.0, rise=0),
            badge("sam", 1.0, W * 0.72, 150, px=40, scale=1.1),
            K.date_tag("АПРЕЛЬ 2025", 1.0, sub="подкаст Димова", x=W - SAFE_X, y=H - 120)]
    x0 = W * 0.60
    for i, (txt, c) in enumerate((("— УЖЕ УСТАЛИ ОНИ ЖИТЬ", 0.3), ("В СТАРОМ РЕЖИМЕ,", 1.5), ("— ПРИДЁТ НОВЫЙ РЕЖИМ,", 2.9), ("— И В РОССИЮ ПРИДЁТ НОВЫЙ РЕЖИМ", 4.9))):
        k = C.seg(t, c, c + 1.0)
        if k > 0:
            p = fit_px(txt, "head", 46, W - SAFE_X - x0 - 20, 0.04)
            lays.append(fx.typed(txt, k, "head", p, C.WHITE if i >= 2 else C.GREY_L, x0, H * 0.36 + i * 90, 0.04, k < 1, t))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 88 · чего в этих словах нет: Путина · имени · года · режим — во многие страны сразу ═════════════════════════
@scene("88")
def s88(t, dur):
    c_teper = rel("88", 801.41)
    c_putin = rel("88", 802.9)
    c_imeni = rel("88", 804.0)
    c_goda = rel("88", 805.2)
    c_rezhim = rel("88", 805.9)
    c_ne = rel("88", 807.35)
    c_mnogie = rel("88", 808.47)

    def a_net(tt, d):
        img = C.kb(dark_bg(seed=57, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [label("ЧЕГО В ЭТИХ СЛОВАХ НЕТ", C.seg(tt, c_teper - c_teper, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        for i, (txt, c) in enumerate((("ПУТИНА", c_putin), ("ИМЕНИ", c_imeni), ("ГОДА", c_goda))):
            k = C.seg(tt, c - c_teper, c - c_teper + 0.4)
            if k > 0:
                x = W * (0.22 + 0.28 * i)
                lays.append(word(txt, k, H * 0.52, 110, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=24))
                ks = C.seg(tt, c - c_teper + 0.25, c - c_teper + 0.6)
                lays.append(red_line(ks, x - 200, x + 200, H * 0.52 - 38, 8))
                lays.append(label("НЕТ", ks, H * 0.52 + 70, 36, C.WHITE, x=x, anchor="ms", track=0.5))
        return C.over(img, *lays).convert("RGB")

    def b_map(tt, d):
        img = eur_bg(tt, d, dark=0.35, zoom=0.05, cx=0.5, cy=0.45)
        lays = [label("НОВЫЙ РЕЖИМ У НЕЁ ПРИХОДИТ", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        kn = C.seg(tt, c_ne - c_rezhim, c_ne - c_rezhim + 0.4)
        if kn > 0:
            lays.append(word("НЕ В ОДНУ РОССИЮ", kn, H * 0.30, 64, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=20))
        km = C.seg(tt, c_mnogie - c_rezhim, c_mnogie - c_rezhim + 1.2)
        cities = ["Москва", "Стамбул", "Париж", "Тегеран", "Берлин", "Киев", "Минск"]
        for i, name in enumerate(cities):
            k = C.seg(km, i / len(cities), (i + 1) / len(cities))
            if k > 0:
                x, y = EUR.xy(*K.CITIES[name])
                lays.append(rings_at(x, y, tt - i * 0.1, 1.0, a0=int(170 * min(1, k * 2))))
        if km > 0:
            lays.append(word("А ВО МНОГИЕ СТРАНЫ СРАЗУ", C.clamp(km * 2), H - 110, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.8))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_net), (c_rezhim, b_map)], dur)
    out = fn(tt, d)
    for c in (c_putin, c_imeni, c_goda):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 89 · март 2026: перемонтаж · та же запись, не новое пророчество ═════════════════════════
@scene("89")
def s89(t, dur):
    c_mart = rel("89", 811.03)
    c_perem = rel("89", 812.5)
    c_ta = rel("89", 813.65)
    c_ne = rel("89", 815.2)
    img = C.kb(dark_bg(seed=59, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    kc = C.out_cubic(C.seg(t, c_ta, c_ta + 0.8))
    lays = [K.date_tag("МАРТ 2026", C.seg(t, c_mart, c_mart + 0.4), sub="перемонтаж")]
    for i in range(2):
        k = C.seg(t, c_mart + 0.2 + i * 0.2, c_mart + 0.6 + i * 0.2)
        if k > 0:
            fr = kz_frame("dimov_2504", t, 20.0 + i * 25.0, (540, 960))
            x = C.lerp(W * (0.30 + 0.25 * i), W * 0.28, kc)
            lays.append(phone_layer(fr, x, H * 0.56, 0.5, k, a=1 - 0.5 * kc * (i != 0)))
    kp = C.seg(t, c_perem, c_perem + 0.4)
    if kp > 0:
        lays.append(word("ТОТ ЖЕ РАЗГОВОР В ПЕРЕМОНТАЖЕ", kp, H * 0.24, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20, maxw=W * 0.8))
    if kc > 0:
        lays.append(V.portret_layer(kz_card("dimov_2504", t, 40.0 + t, 640, 480), W * 0.70, H * 0.54, kc, ang=1.5, rise=60))
        lays.append(K.date_tag("АПРЕЛЬ 2025", kc, x=W * 0.70 + 320, y=H * 0.54 - 290, px=44, sub="та же запись"))
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        x = W * 0.28 + 160
        xe = x + (W * 0.70 - 330 - x) * kc
        while x < xe:
            d.line([(x * SS, H * 0.56 * SS), ((x + 18) * SS, H * 0.56 * SS)], fill=C.RED + (255,), width=4 * SS)
            x += 30
        lays.append(C.done(lay))
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(word("НЕ НОВОЕ ПРОРОЧЕСТВО", kn, H - 110, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
        lays.append(red_line(C.seg(t, c_ne + 0.3, c_ne + 0.6), W * 0.5 - 380, W * 0.5 + 380, H - 90, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ta, 0.08, 0.3) if t >= c_ta else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 90 · октябрь 2025: сужает масштаб · не в самых верхах · новые министры (пирамида власти) ═════════════════════════
def piramida(k_in, k_top_off, k_low_on, cx=W * 0.68, cy=H * 0.58):
    """три яруса власти: верх (ВЕРХИ), середина (РУКОВОДИТЕЛИ), низ (МИНИСТРЫ)"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.out_cubic(C.clamp(k_in))
    rows = [("ВЕРХИ", 260, -170), ("РУКОВОДИТЕЛИ", 460, -10), ("МИНИСТРЫ", 660, 150)]
    for i, (txt, w, dy) in enumerate(rows):
        a = int(255 * C.clamp(k_in * 3 - i))
        if a <= 0:
            continue
        y = cy + dy * kk
        on_low = i == 2 and k_low_on > 0
        off_top = i == 0 and k_top_off > 0
        fill = (tuple(int(v) for v in C.mix((34, 34, 38), (236, 236, 240), C.out_cubic(k_low_on))) + (a,)) if on_low else (34, 34, 38, a)
        outline = C.WHITE + (int(a * (1 - 0.7 * C.out_cubic(k_top_off))) if off_top else a,)
        d.rectangle([(cx - w / 2) * s, (y - 60) * s, (cx + w / 2) * s, (y + 60) * s], fill=fill, outline=outline, width=2 * s)
        col = (20, 20, 24) if on_low and k_low_on > 0.5 else (C.GREY2 if off_top and k_top_off > 0.5 else C.WHITE)
        C.tracked(d, cx * s, (y + 14) * s, txt, C.font("head", 40 * s), col + (a,), 0.1, "ms")
        if off_top and k_top_off > 0:
            kt = C.out_cubic(k_top_off)
            d.line([((cx - w / 2 + 20) * s, (y - 44) * s), ((cx - w / 2 + 20 + (w - 40) * kt) * s, (y + 44 - 88 * (1 - kt)) * s)], fill=C.RED + (a,), width=6 * s)
    return C.done(lay)


@scene("90")
def s90(t, dur):
    c_polg = rel("90", 817.59)
    c_okt = rel("90", 818.3)
    c_sama = rel("90", 819.26)
    c_smen = rel("90", 820.5)
    c_ne = rel("90", 822.15)
    c_min = rel("90", 823.3)
    img = C.kb(dark_bg(seed=61, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [K.date_tag("ОКТЯБРЬ 2025", C.seg(t, c_okt, c_okt + 0.4), sub="через полгода"),
            V.portret_layer(kz_card("td_2510", t, 18.0 + t, 520, 440), W * 0.22, H * 0.56, C.seg(t, c_okt, c_okt + 0.6), ang=-2.0, rise=60),
            badge("sam", C.seg(t, c_sama, c_sama + 0.5), W * 0.22, H * 0.56 + 300, px=30),
            label("ОНА САМА СУЖАЕТ МАСШТАБ", C.seg(t, c_sama, c_sama + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_sama, c_sama + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            piramida(C.seg(t, c_smen, c_smen + 0.9), C.seg(t, c_ne, c_ne + 0.6), C.seg(t, c_min, c_min + 0.6))]
    ks = C.seg(t, c_smen, c_smen + 0.4)
    if ks > 0:
        lays.append(word("СМЕНЯТСЯ РУКОВОДИТЕЛИ", ks, H * 0.26, 56, "head", C.WHITE, 0.08, x=W * 0.68, anchor="ms", rise=18, maxw=W * 0.5))
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(label("НО НЕ В САМЫХ ВЕРХАХ", kn, H * 0.26 + 50, 32, C.GREY_L, x=W * 0.68, anchor="ms", track=0.35))
    km = C.seg(t, c_min, c_min + 0.4)
    if km > 0:
        lays.append(word("ПРИДУТ НОВЫЕ МИНИСТРЫ", km, H - 100, 56, "head", C.WHITE, 0.08, x=W * 0.68, anchor="ms", rise=18, maxw=W * 0.5))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ne, 0.08, 0.25) if t >= c_ne else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 91 · о самом Путине — один пересказ в прессе · февраль 2023 · ни ухода, ни преемника, ни даты ═════════════════════════
@scene("91")
def s91(t, dur):
    c_putin = rel("91", 825.18)
    c_per = rel("91", 826.4)
    c_fev = rel("91", 828.22)
    c_slozh = rel("91", 830.95)
    c_pred = rel("91", 832.6)
    c_ni = rel("91", 835.43)
    c_preem = rel("91", 835.54)
    c_daty = rel("91", 836.73)
    c_zap = rel("91", 838.3)
    c_nenashli = rel("91", 839.83)

    def a_press(tt, d):
        img = foto_bg("putin_f", tt, d, dark=0.6, zoom=0.06, cx=0.55, cy=0.4)
        lays = [label("О САМОМ ПУТИНЕ — ОДИН ПЕРЕСКАЗ В ПРЕССЕ", C.seg(tt, 0.0, 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                C.caption("Владимир Путин", "2024", None, k=C.seg(tt, 0.3, 0.7)),
                badge("pereskaz", C.seg(tt, c_per - c_putin, c_per - c_putin + 0.5), SAFE_X + 150, 215, px=30),
                K.date_tag("ФЕВРАЛЬ 2023", C.seg(tt, c_fev - c_putin, c_fev - c_putin + 0.4))]
        lays += card_in("gorodche_2023", tt, c_fev - c_putin + 0.2, W * 0.70, H * 0.52, scale=0.52, side=1)
        ks = C.seg(tt, c_slozh - c_putin, c_slozh - c_putin + 0.4)
        if ks > 0:
            lays.append(word("В ВЫБОРНЫЕ ГОДЫ —", ks, H * 0.42, 48, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=16, maxw=W * 0.4))
            lays.append(word("ПОЛИТИЧЕСКИЕ СЛОЖНОСТИ", C.seg(tt, c_slozh - c_putin + 0.3, c_slozh - c_putin + 0.7), H * 0.42 + 70, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.4))
        kp = C.seg(tt, c_pred - c_putin, c_pred - c_putin + 0.4)
        if kp > 0:
            lays.append(word("ПРЕДАТЕЛЬСТВО В БЛИЗКОМ ОКРУЖЕНИИ", kp, H * 0.42 + 150, 52, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.42))
        return C.over(img, *lays).convert("RGB")

    def b_net(tt, d):
        img = foto_bg("putin_f", tt + 10, d + 10, dark=0.75, zoom=0.06, cx=0.55, cy=0.4)
        lays = [K.date_tag("ФЕВРАЛЬ 2023", 1.0), badge("pereskaz", 1.0, SAFE_X + 150, 150, px=30)]
        for i, (txt, c) in enumerate((("УХОДА", c_ni), ("ПРЕЕМНИКА", c_preem), ("ДАТЫ", c_daty))):
            k = C.seg(tt, c - c_ni, c - c_ni + 0.4)
            if k > 0:
                x = W * (0.22 + 0.28 * i)
                lays.append(word(txt, k, H * 0.50, 96, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=24, maxw=W * 0.27))
                kr = C.seg(tt, c - c_ni + 0.25, c - c_ni + 0.6)
                lays.append(red_line(kr, x - 190, x + 190, H * 0.50 - 34, 8))
                lays.append(label("НИ", kr, H * 0.50 - 120, 40, C.WHITE, x=x, anchor="ms", track=0.5))
        kz = C.seg(tt, c_zap - c_ni, c_zap - c_ni + 0.4)
        if kz > 0:
            lays.append(word("ЗАПИСИ ЭТОГО РАЗГОВОРА МЫ НЕ НАШЛИ", kz, H - 110, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.84))
            for j in range(2):
                kq = C.seg(tt, c_nenashli - c_ni + j * 0.2, c_nenashli - c_ni + 0.3 + j * 0.2)
                if kq > 0:
                    lays.append(C.text_layer(["?"], "head", int(90 * (1.6 - 0.6 * C.out_cubic(kq))), C.RED, W * 0.5 + 560 + j * 80, H - 110, "ms", 0.0, a=kq))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_press), (c_ni, b_net)], dur)
    out = fn(tt, d)
    for c in (c_ni, c_preem, c_daty):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 92 · год революции — в газете 13-го года · до неё два шага ═════════════════════════
@scene("92")
def s92(t, dur):
    c_god = rel("92", 842.52)
    c_gaz = rel("92", 845.23)
    c_dva = rel("92", 846.9)
    lx, _ = fx.lampa_pos(t, W * 0.5, 240.0, 3.6)
    img = stol(t, dur, lx, dark=0.1, zoom=0.04)
    cgz = pcard("z2013", 420, 480, ["газета"], big="2013", seed=14)
    lays = [label("ГОД РЕВОЛЮЦИИ В РОССИИ НАЗВАН В ДРУГОМ МЕСТЕ", C.seg(t, c_god, c_god + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_god, c_god + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(cgz, W * 0.72, H * 0.58, C.seg(t, c_god + 0.3, c_god + 0.9), ang=3.0, rise=70)]
    kd = C.seg(t, c_dva, c_dva + 0.8)
    if kd > 0:
        for j in range(2):
            kj = C.seg(kd, j * 0.4, j * 0.4 + 0.5)
            if kj > 0:
                x = W * (0.30 + 0.17 * j)
                lays.append(word("0%d" % (j + 1), kj, H * 0.60, 120, "head", C.RED, 0.06, x=x, anchor="ms", rise=26))
                lays.append(red_line(kj, x - 70, x + 70, H * 0.60 + 24, 5))
        lays.append(word("ДО НЕЁ — ДВА ШАГА", C.clamp(kd * 2), H - 110, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_gaz, 0.08, 0.25) if t >= c_gaz else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 93 · теперь женщина · июль 2023 · Тотальный дзен · править будет женщина · придёт Екатерина сама ═════════════════════════
@scene("93")
def s93(t, dur):
    c_zhen = rel("93", 848.3)
    c_iyul = rel("93", 849.5)
    c_td = rel("93", 851.80)
    c_govorit = rel("93", 853.87)
    c_budet = rel("93", 855.3)
    c_dosl = rel("93", 857.64)
    c_ekat = rel("93", 858.3)
    c_pravl = rel("93", 859.88)
    img = C.kb(dark_bg(seed=63, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ТЕПЕРЬ — ЖЕНЩИНА", C.seg(t, c_zhen, c_zhen + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_zhen, c_zhen + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("ИЮЛЬ 2023", C.seg(t, c_iyul, c_iyul + 0.4), sub="«Тотальный дзен»"),
            silhouette(C.seg(t, 0.0, 0.5), W * 0.26, H * 0.56, 460, a=1 - C.out_cubic(C.seg(t, c_td - 0.3, c_td + 0.3))),
            V.portret_layer(kz_card("td_2307", t, 40.0 + t, 640, 480), W * 0.26, H * 0.52, C.seg(t, c_td - 0.3, c_td + 0.3), ang=1.5, rise=70),
            badge("sam", C.seg(t, c_govorit, c_govorit + 0.5), W * 0.26, H * 0.52 + 310, px=30)]
    kb_ = C.seg(t, c_budet, c_budet + 0.45)
    if kb_ > 0:
        lays.append(word("В БУДУЩЕМ РОССИЕЙ", kb_, H * 0.36, 52, "head", C.GREY_L, 0.08, x=W * 0.54, anchor="ls", rise=16, maxw=W * 0.42))
        lays.append(word("БУДЕТ ПРАВИТЬ ЖЕНЩИНА", C.seg(t, c_budet + 0.3, c_budet + 0.75), H * 0.36 + 80, 64, "head", C.WHITE, 0.08, x=W * 0.54, anchor="ls", rise=18, maxw=W * 0.42))
    ke = C.seg(t, c_ekat, c_ekat + 0.6)
    if ke > 0:
        tex = V.portret(_foto("ekaterina_a"), 300, 380, ["Екатерина II", "портрет"], bw=False, cy_crop=0.2)
        lays.append(V.portret_layer(tex, W * 0.86, H * 0.60, ke, ang=3.0, rise=70))
        lays.append(word("«ПРИДЁТ ЕКАТЕРИНА САМА»", ke, H * 0.36 + 190, 56, "head", C.WHITE, 0.06, x=W * 0.54, anchor="ls", rise=18, maxw=W * 0.3))
    kp = C.seg(t, c_pravl, c_pravl + 0.45)
    if kp > 0:
        lays.append(word("И ПРАВЛЕНИЕ ЕЁ БУДЕТ ОЧЕНЬ ХОРОШИМ", kp, H - 110, 48, "head", C.GREY_L, 0.06, x=W * 0.54, anchor="ls", rise=16, maxw=W * 0.42))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ekat, 0.08, 0.3) if t >= c_ekat else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 93b · ВСТАВКА: её голос — «придёт Екатерина сама, и правление её будет очень хорошим» (ТД 2023, 56,9–65,9 с клипа) ═════════════════════════
@scene("93b")
def s93b(t, dur):
    img = C.kb(dark_bg(seed=63, tone=(24, 23, 26)), (t + 15) / max(0.5, dur + 15), 0.03, 0.5, 0.5)
    lays = [V.portret_layer(kz_card("td_2307", t, 56.9, 900, 640), W * 0.34, H * 0.50, 1.0, ang=1.0, rise=0),
            badge("sam", 1.0, W * 0.72, 150, px=40, scale=1.1),
            K.date_tag("ИЮЛЬ 2023", 1.0, sub="«Тотальный дзен»", x=W - SAFE_X, y=H - 120)]
    x0 = W * 0.60
    for i, (txt, c) in enumerate((("— ПРИДЁТ ЕКАТЕРИНА САМА,", 0.4), ("И ПРАВЛЕНИЕ ЕЁ", 3.2), ("БУДЕТ ОЧЕНЬ ХОРОШИМ", 5.2))):
        k = C.seg(t, c, c + 1.0)
        if k > 0:
            p = fit_px(txt, "head", 48, W - SAFE_X - x0 - 20, 0.04)
            lays.append(fx.typed(txt, k, "head", p, C.WHITE, x0, H * 0.38 + i * 100, 0.04, k < 1, t))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 94 · начнёт поднимать страну · другие школы · другая медицина ═════════════════════════
@scene("94")
def s94(t, dur):
    c_dal = rel("94", 862.84)
    c_strana = rel("94", 863.6)
    c_shkoly = rel("94", 865.3)
    c_med = rel("94", 866.6)
    img = foto_bg("moscow_c", t, dur, dark=0.6, zoom=0.06, cx=0.5, cy=0.5)
    lays = [label("ДАЛЬШЕ", C.seg(t, c_dal, c_dal + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_dal, c_dal + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            C.caption("Москва", None, None, k=C.seg(t, 0.3, 0.7))]
    for i, (big, sub, c) in enumerate((("СТРАНА", "начнёт поднимать", c_strana), ("ШКОЛЫ", "другие", c_shkoly), ("МЕДИЦИНА", "другая", c_med))):
        k = C.seg(t, c, c + 0.6)
        if k > 0:
            card = pcard("p94_%d" % i, 420, 420, [sub], big=None, seed=70 + i, blur_lines=False)
            lays.append(V.portret_layer(card, W * (0.24 + 0.26 * i), H * 0.56, k, ang=(-3.0, 2.0, -2.0)[i], rise=80))
            lays.append(word(big, k, H * 0.56 - 40, 64, "head", (32, 30, 28), 0.06, x=W * (0.24 + 0.26 * i), anchor="ms", rise=0, maxw=340))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_strana, c_shkoly, c_med):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 95 · ловушка: «в течение 20 лет» — ответ на другой вопрос (о валюте) · о женщине сказано одно: в будущем ═════════════════════════
@scene("95")
def s95(t, dur):
    c_lov = rel("95", 867.80)
    c_sek = rel("95", 868.9)
    c_20 = rel("95", 870.44)
    c_prikl = rel("95", 872.0)
    c_no = rel("95", 873.80)
    c_valyuta = rel("95", 876.1)
    c_odno = rel("95", 877.0)
    c_bud = rel("95", 878.76)
    img = C.kb(dark_bg(seed=65, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    env = V.envelope(KZ["td_2307"], 40.0, 30.0)
    lays = [label("ЗДЕСЬ ЛОВУШКА", C.seg(t, c_lov, c_lov + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_lov, c_lov + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.oscillo([(env, 0.0, C.GREY_L)], 30.0, H * 0.50, 60, SAFE_X, W - SAFE_X, window=30.0)]
    # два отрезка дорожки: «20 лет» (левее) и «женщина» (правее)
    xa, xb = SAFE_X + (W - 2 * SAFE_X) * 0.40, SAFE_X + (W - 2 * SAFE_X) * 0.62
    k20 = C.seg(t, c_20, c_20 + 0.4)
    kzh = C.seg(t, c_sek, c_sek + 0.4)
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    if kzh > 0:
        d.rectangle([(xb - 70) * SS, (H * 0.50 - 80) * SS, (xb + 70) * SS, (H * 0.50 + 80) * SS], outline=C.WHITE + (int(255 * kzh),), width=3 * SS)
    if k20 > 0:
        d.rectangle([(xa - 70) * SS, (H * 0.50 - 80) * SS, (xa + 70) * SS, (H * 0.50 + 80) * SS], outline=C.RED + (int(255 * k20),), width=3 * SS)
    kp = C.seg(t, c_prikl, c_prikl + 0.6)
    kn = C.seg(t, c_no, c_no + 0.6)
    if kp > 0:
        # красная нить между отрезками; на «но это ответ на другой вопрос» нить рвётся
        kk = C.out_cubic(kp)
        gap = 120 * C.out_cubic(kn)
        xm = (xa + xb) / 2
        x1 = xa + 70 + (xm - gap / 2 - xa - 70) * kk
        d.line([((xa + 70) * SS, H * 0.50 * SS), (x1 * SS, (H * 0.50 - 20 * kn) * SS)], fill=C.RED + (255,), width=5 * SS)
        if kk >= 1:
            d.line([((xm + gap / 2) * SS, (H * 0.50 + 20 * kn) * SS), ((xb - 70) * SS, H * 0.50 * SS)], fill=C.RED + (255,), width=5 * SS)
    lays.append(C.done(lay))
    if kzh > 0:
        lays.append(label("ЖЕНЩИНА", kzh, H * 0.50 + 130, 32, C.WHITE, x=xb, anchor="ms", track=0.4))
    if k20 > 0:
        lays.append(word("«В ТЕЧЕНИЕ 20 ЛЕТ»", k20, H * 0.50 - 120, 56, "head", C.WHITE, 0.06, x=xa, anchor="ms", rise=16))
        lays.append(label("ЗА СЕКУНДУ ДО ЭТОГО", C.seg(t, c_sek, c_sek + 0.4), H * 0.50 - 180, 28, C.GREY_L, x=xa, anchor="ms", track=0.35))
    if kp > 0:
        lays.append(label("ИХ ЛЕГКО ПРИКЛЕИТЬ К ЖЕНЩИНЕ", kp, H * 0.74, 32, C.GREY_L, track=0.35))
    if kn > 0:
        lays.append(word("ОТВЕТ НА ДРУГОЙ ВОПРОС", kn, H * 0.30, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
    kv = C.seg(t, c_valyuta, c_valyuta + 0.4)
    if kv > 0:
        lays.append(label("О НОВОЙ ОБЩЕЙ ВАЛЮТЕ", kv, H * 0.50 + 130, 32, C.WHITE, x=xa, anchor="ms", track=0.4))
    kb_ = C.seg(t, c_bud, c_bud + 0.45)
    if kb_ > 0:
        lays.append(word("О ЖЕНЩИНЕ СКАЗАНО ОДНО:", C.seg(t, c_odno, c_odno + 0.4), H - 150, 40, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=14))
        lays.append(word("«В БУДУЩЕМ»", kb_, H - 70, 90, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=22))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_no, 0.08, 0.3) if t >= c_no else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 96 · сентябрь 2024 · снова Димов · Америка → Франция, Германия → Россия ═════════════════════════
@scene("96")
def s96(t, dur):
    c_sen = rel("96", 880.05)
    c_dim = rel("96", 881.84)
    c_primet = rel("96", 883.5)
    c_slov = rel("96", 885.40)
    c_am = rel("96", 886.9)
    c_fr = rel("96", 888.9)
    c_ger = rel("96", 889.7)
    c_ru = rel("96", 891.2)

    def a_card(tt, d):
        img = C.kb(dark_bg(seed=67, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [K.date_tag("СЕНТЯБРЬ 2024", C.seg(tt, 0.0, 0.4), sub="снова Димов"),
                V.portret_layer(kz_card("dimov_2409", tt, 2.0 + tt, 720, 540), W * 0.68, H * 0.46, C.seg(tt, c_dim - c_sen - 0.3, c_dim - c_sen + 0.3), ang=-1.5, rise=70)]
        kp = C.seg(tt, c_primet - c_sen, c_primet - c_sen + 0.4)
        if kp > 0:
            lays.append(word("ЗДЕСЬ БОЛЬШЕ ВСЕГО ПРИМЕТ", kp, H * 0.42, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.40))
        lays.append(badge("sam", C.seg(tt, c_slov - c_sen, c_slov - c_sen + 0.5), SAFE_X + 150, H * 0.42 + 80, px=34))
        return C.over(img, *lays).convert("RGB")

    def b_cities(tt, d):
        img = C.kb(dark_bg(seed=67, tone=(24, 23, 26)), (tt + 6) / max(0.5, d + 6), 0.03, 0.5, 0.5)
        lays = [label("ЖЕНЩИНЫ ПРИДУТ К ВЛАСТИ — ПО ПОРЯДКУ", C.seg(tt, 0.0, 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        items = (("Америка", "washington_a", c_am), ("Франция", "paris_a", c_fr), ("Германия", "berlin_a", c_ger), ("Россия", "moscow_c", c_ru))
        for i, (name, stem, c) in enumerate(items):
            k = C.seg(tt, c - c_am, c - c_am + 0.6)
            x = SAFE_X + 180 + (W - 2 * SAFE_X - 360) * i / 3
            if k > 0:
                lays.append(city_pol(name, stem, k, x, H * 0.58, w=340, h=370, ang=(-3.0, 2.0, -2.0, 3.0)[i]))
                lays.append(word("0%d" % (i + 1), k, H * 0.58 - 260, 64, "head", C.RED, 0.06, x=x, anchor="ms", rise=18))
            if i > 0:
                kl = C.seg(tt, c - c_am - 0.3, c - c_am + 0.2)
                if kl > 0:
                    xp = SAFE_X + 180 + (W - 2 * SAFE_X - 360) * (i - 1) / 3
                    lays.append(red_line(kl, xp + 180, x - 180, H * 0.58, 4))
        kr = C.seg(tt, c_ru - c_am + 0.3, c_ru - c_am + 0.7)
        if kr > 0:
            lays.append(word("И ТОЛЬКО ЗАТЕМ — В РОССИИ", kr, H - 100, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_card), (c_am - 0.2, b_cities)], dur)
    out = fn(tt, d)
    for c in (c_am, c_fr, c_ger, c_ru):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 97 · фоторобот: молодая · худенькая · маленькая · красивая · белокурая · здоровье · образование · снова Екатерина ═════════════════════════
TRAITS = [("МОЛОДАЯ", 895.0, -1), ("ХУДЕНЬКАЯ", 895.21, 1), ("МАЛЕНЬКАЯ", 896.20, -1), ("КРАСИВАЯ", 897.25, 1),
          ("БЕЛОКУРАЯ", 898.23, -1), ("СВЯЗАНА СО ЗДОРОВЬЕМ", 900.52, 1), ("СИЛЬНОЕ ОБРАЗОВАНИЕ", 902.9, -1)]


@scene("97")
def s97(t, dur):
    c_opis = rel("97", 893.16)
    c_ekat = rel("97", 904.60)
    img = C.kb(dark_bg(seed=69, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    cx, cy = W * 0.5, H * 0.58
    lays = [label("РОССИЙСКУЮ ПРАВИТЕЛЬНИЦУ ОНА ОПИСЫВАЕТ ТАК", C.seg(t, c_opis, c_opis + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_opis, c_opis + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("sam", C.seg(t, c_opis + 0.5, c_opis + 1.0), SAFE_X + 150, 215, px=30),
            silhouette(C.seg(t, 0.0, 0.6), cx, cy, 520, q=False)]
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    for i, (txt, v, side) in enumerate(TRAITS):
        c = rel("97", v)
        k = C.seg(t, c, c + 0.45)
        if k <= 0:
            continue
        kk = C.out_cubic(k)
        row = i // 2
        y = cy - 200 + row * 95
        x_end = cx + side * (120 + 60 * kk)
        x_txt = cx + side * 520
        d.line([(x_end * SS, y * SS), ((x_txt - side * 20) * SS, y * SS)], fill=C.RED + (int(255 * kk),), width=3 * SS)
        d.ellipse([(x_end - 7) * SS, (y - 7) * SS, (x_end + 7) * SS, (y + 7) * SS], fill=C.RED + (int(255 * kk),))
        maxw = (W - SAFE_X - x_txt) if side > 0 else (x_txt - SAFE_X)
        lays.append(C.text_layer([txt], "head", fit_px(txt, "head", 44, maxw, 0.08), C.WHITE, x_txt, y + 14, "ls" if side > 0 else "rs", 0.08, a=kk, halo=0.6))
    lays.append(C.done(lay))
    ke = C.seg(t, c_ekat, c_ekat + 0.6)
    if ke > 0:
        tex = V.portret(_foto("ekaterina_a"), 260, 330, ["Екатерина II"], bw=False, cy_crop=0.2)
        lays.append(V.portret_layer(tex, W * 0.86, H * 0.82, ke, ang=3.0, rise=60))
        lays.append(label("И СНОВА СРАВНЕНИЕ С ЕКАТЕРИНОЙ", ke, H - 70, 32, C.GREY_L, x=W * 0.5, anchor="ms", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    for _, v, _s in TRAITS:
        c = rel("97", v)
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.2)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 98 · о детях: трое или четверо · неуверенно · ведущий не переспросил · число под вопросом ═════════════════════════
@scene("98")
def s98(t, dur):
    c_det = rel("98", 906.5)
    c_troe = rel("98", 907.88)
    c_chetv = rel("98", 908.8)
    c_neuv = rel("98", 910.28)
    c_ved = rel("98", 911.92)
    c_vopr = rel("98", 913.0)
    img = C.kb(dark_bg(seed=69, tone=(24, 23, 26)), (t + 13) / max(0.5, dur + 13), 0.03, 0.5, 0.5)
    lays = [label("О ДЕТЯХ", C.seg(t, c_det, c_det + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_det, c_det + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            silhouette(1.0, W * 0.28, H * 0.58, 480, q=False)]
    for i in range(3):
        k = C.seg(t, c_troe + i * 0.15, c_troe + 0.4 + i * 0.15)
        if k > 0:
            lays.append(silhouette(k, W * (0.50 + 0.12 * i), H * 0.66, 220, q=False))
    kc = C.seg(t, c_chetv, c_chetv + 0.4)
    if kc > 0:
        lays.append(silhouette(kc, W * 0.86, H * 0.66, 220, a=0.45, q=True))
        lays.append(word("ТРОЕ ИЛИ ЧЕТВЕРО", kc, H * 0.30, 72, "head", C.WHITE, 0.08, x=W * 0.66, anchor="ms", rise=20))
    kn = C.seg(t, c_neuv, c_neuv + 0.4)
    if kn > 0:
        lays.append(label("СКАЗАНО НЕУВЕРЕННО", kn, H * 0.30 + 50, 32, C.GREY_L, x=W * 0.66, anchor="ms", track=0.35))
    kv = C.seg(t, c_ved, c_ved + 0.4)
    if kv > 0:
        lays.append(label("ВЕДУЩИЙ НЕ ПЕРЕСПРОСИЛ", kv, H * 0.30 + 95, 32, C.GREY_L, x=W * 0.66, anchor="ms", track=0.35))
    kq = C.seg(t, c_vopr, c_vopr + 0.4)
    if kq > 0:
        lays.append(word("ЧИСЛО — ПОД ВОПРОСОМ", kq, H - 100, 60, "head", C.WHITE, 0.08, x=W * 0.66, anchor="ms", rise=18))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_chetv, 0.08, 0.25) if t >= c_chetv else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 99 · июль 2025 · Тотальный дзен · править будут женщины: Россия, Америка, Европа · «любая женщина любит дома порядок» ═════════════════════════
@scene("99")
def s99(t, dur):
    c_iyul = rel("99", 914.65)
    c_td = rel("99", 916.24)
    c_mn = rel("99", 919.76)
    c_zhen = rel("99", 922.16)
    c_ru = rel("99", 922.87)
    c_am = rel("99", 923.75)
    c_eu = rel("99", 924.56)
    c_obyas = rel("99", 926.0)
    c_lyub = rel("99", 926.71)
    c_por = rel("99", 930.16)

    def a_card(tt, d):
        img = C.kb(dark_bg(seed=71, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [K.date_tag("ИЮЛЬ 2025", C.seg(tt, 0.0, 0.4), sub="снова «Тотальный дзен»"),
                V.portret_layer(kz_card("td_2507", tt, 45.0 + tt, 640, 480), W * 0.30, H * 0.50, C.seg(tt, c_td - c_iyul - 0.3, c_td - c_iyul + 0.3), ang=1.5, rise=70),
                badge("sam", C.seg(tt, c_mn - c_iyul, c_mn - c_iyul + 0.5), W * 0.70, 150, px=34)]
        km = C.seg(tt, c_mn - c_iyul, c_mn - c_iyul + 0.4)
        if km > 0:
            lays.append(label("ТЕПЕРЬ — ВО МНОЖЕСТВЕННОМ ЧИСЛЕ", km, H * 0.32, 32, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35))
        kz = C.seg(tt, c_zhen - c_iyul, c_zhen - c_iyul + 0.5)
        if kz > 0:
            kk = C.out_cubic(kz)
            lays.append(word("ПРАВИТЬ БУДУТ", C.clamp(kz * 2), H * 0.44, 48, "head", C.GREY_L, 0.08, x=W * 0.70, anchor="ms", rise=14))
            lays.append(C.text_layer(["ЖЕНЩИН" + ("Ы" if kk > 0.5 else "А")], "head", 110, C.WHITE, W * 0.70, H * 0.44 + 120, "ms", 0.06, a=1.0, halo=0.6))
        for i, (txt, c) in enumerate((("В РОССИИ", c_ru), ("В АМЕРИКЕ", c_am), ("В ЕВРОПЕ", c_eu))):
            k = C.seg(tt, c - c_iyul, c - c_iyul + 0.4)
            if k > 0:
                lays.append(word(txt, k, H * 0.44 + 200 + i * 56, 40, "head", C.WHITE, 0.1, x=W * 0.70, anchor="ms", rise=12))
        return C.over(img, *lays).convert("RGB")

    def b_quote(tt, d):
        img = C.kb(dark_bg(seed=71, tone=(24, 23, 26)), (tt + 12) / max(0.5, d + 12), 0.03, 0.5, 0.5)
        lays = [V.portret_layer(kz_card("td_2507", tt, 57.0 + tt, 640, 480), W * 0.26, H * 0.50, 1.0, ang=1.5, rise=0),
                badge("sam", 1.0, W * 0.70, 150, px=34),
                label("И ОБЪЯСНЕНИЕ, ДОСЛОВНО", C.seg(tt, 0.0, 0.4), 215, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.4)]
        x0 = W * 0.52
        for i, (txt, c, px, col) in enumerate((("— ЛЮБАЯ ЖЕНЩИНА ЛЮБИТ", c_lyub - c_obyas, 52, C.WHITE), ("ДОМА ПОРЯДОК.", c_lyub - c_obyas + 1.4, 52, C.WHITE), ("— И ПРИДЁТ ТАКОЙ ПОРЯДОК.", c_por - c_obyas, 52, C.GREY_L))):
            k = C.seg(tt, c, c + 1.0)
            if k > 0:
                p = fit_px(txt, "head", px, W - SAFE_X - x0 - 20, 0.04)
                lays.append(fx.typed(txt, k, "head", p, col, x0, H * 0.42 + i * 100, 0.04, k < 1, tt))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_card), (c_obyas, b_quote)], dur)
    out = fn(tt, d)
    return C.finish(flash(out, t - c_zhen - 0.25, 0.08, 0.3) if t >= c_zhen + 0.25 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 100 · так кто она? пустое досье ═════════════════════════
FIELDS = [("ИМЯ", 932.14, "ни в одной записи"), ("ВОЗРАСТ", 934.96, ""), ("СЕМЬЯ", 936.3, ""), ("ПРЕЕМНИЦА", 938.08, "нет слова"),
          ("ПУТЬ К ВЛАСТИ", 940.54, "ничего"), ("ГОД", 943.04, "")]


def dossier_empty(k_in, ks, cx=W * 0.62, cy=H * 0.56, w=760, h=620):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.out_cubic(C.clamp(k_in))
    a = int(255 * C.clamp(k_in * 2))
    x0, y0 = cx - w / 2, cy - h / 2 + 40 * (1 - kk)
    d.rounded_rectangle([x0 * s, y0 * s, (x0 + w) * s, (y0 + h) * s], 12 * s, fill=(226, 222, 212, a), outline=(140, 134, 120, a), width=2 * s)
    d.rectangle([(x0 + 30) * s, (y0 + 28) * s, (x0 + w - 30) * s, (y0 + 34) * s], fill=(40, 38, 36, a))
    C.tracked(d, (x0 + 30) * s, (y0 + 80) * s, "ДОСЬЕ", C.font("black", 40 * s), (32, 30, 28, a), 0.1, "ls")
    C.tracked(d, (x0 + w - 30) * s, (y0 + 80) * s, "ЖЕНЩИНА ВО ГЛАВЕ РОССИИ", C.font("head_l", 24 * s), (90, 84, 78, a), 0.3, "rs")
    for i, (name, _, note) in enumerate(FIELDS):
        y = y0 + 150 + i * 76
        C.tracked(d, (x0 + 30) * s, y * s, name, C.font("head_l", 30 * s), (60, 56, 52, a), 0.25, "ls")
        d.line([((x0 + 300) * s, (y + 4) * s), ((x0 + w - 30) * s, (y + 4) * s)], fill=(170, 160, 142, a), width=1 * s)
        k = ks[i] if i < len(ks) else 0.0
        if k > 0:
            kd = C.out_cubic(k)
            d.line([((x0 + 310) * s, (y - 10) * s), ((x0 + 310 + 160 * kd) * s, (y - 10) * s)], fill=C.RED + (a,), width=6 * s)
            if note and kd >= 1:
                C.tracked(d, (x0 + 490) * s, y * s, note.upper(), C.font("head_l", 22 * s), (150, 40, 36, a), 0.25, "ls")
    return C.done(lay)


@scene("100")
def s100(t, dur):
    c_kto = rel("100", 931.76)
    c_otvet = rel("100", 932.14)
    c_nigde = rel("100", 944.32)
    c_putin = rel("100", 945.5)
    img = C.kb(dark_bg(seed=73, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    ks = [C.seg(t, rel("100", v), rel("100", v) + 0.5) for _, v, _ in FIELDS]
    lays = [label("ТАК КТО ОНА?", C.seg(t, c_kto, c_kto + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_kto, c_kto + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            silhouette(C.seg(t, 0.0, 0.5), W * 0.17, H * 0.58, 460),
            dossier_empty(C.seg(t, c_otvet, c_otvet + 0.7), ks)]
    kn = C.seg(t, c_nigde, c_nigde + 0.4)
    if kn > 0:
        lays.append(word("НИГДЕ НЕ СКАЗАНО, ЧТО ОНА СМЕНИТ ПУТИНА", kn, H - 90, 48, "head", C.WHITE, 0.06, x=W * 0.5, anchor="ms", rise=16, maxw=W * 0.9))
        lays.append(red_line(C.seg(t, c_putin, c_putin + 0.4), W * 0.5 + 120, W * 0.5 + 560, H - 108, 6))
    out = C.over(img, *lays).convert("RGB")
    for _, v, _ in FIELDS:
        c = rel("100", v)
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.2)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 101 · четыре чужих пророчества · Жуматова · Петренко · Рзаев · Закирова · Кажетте не принадлежит ни одно ═════════════════════════
ALIEN = [("«ЖЕНЩИНА — ПРЕЗИДЕНТ РОССИИ»", "2012", "Бахыт Жуматова", 951.34, 954.70),
         ("ЖЕНЩИНА-ПРЕЗИДЕНТ, ФОРУМ", "2010", "Аза Петренко", 957.84, 960.63),
         ("«ПРЕЕМНИК — ДЕВА»", "2018", "Зираддин Рзаев", 963.12, 964.56),
         ("СОН О СОЮЗЕ МЕДВЕДЕВА И ПУТИНА", "", "Турсуна Закирова", 966.4, 968.40)]


@scene("101")
def s101(t, dur):
    c_chet = rel("101", 946.9)
    c_oshib = rel("101", 948.16)
    c_ne = rel("101", 969.6)
    img = C.kb(dark_bg(seed=75, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ЧЕТЫРЕ ЧУЖИХ ПРОРОЧЕСТВА", C.seg(t, c_chet, c_chet + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_chet, c_chet + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            label("ПО ОШИБКЕ СТАВЯТ РЯДОМ С ЕЁ ИМЕНЕМ", C.seg(t, c_oshib, c_oshib + 0.4), 215, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3),
            V.portret_layer(kz_card("td_2507", t, 10.0 + t * 0.3, 360, 360, ["Кажетта Ахметжанова"]), W * 0.5, H * 0.40, C.seg(t, 0.0, 0.5), ang=0.0, rise=50)]
    for i, (txt, year, author, v_in, v_author) in enumerate(ALIEN):
        c_in, c_a = rel("101", v_in), rel("101", v_author)
        k = C.seg(t, c_in, c_in + 0.6)
        if k <= 0:
            continue
        ka = C.out_cubic(C.seg(t, c_a, c_a + 0.6))
        # карточка летит к портрету, на имени автора отскакивает к своему хозяину (вниз, в свою колонку)
        kk = C.out_cubic(k)
        xs = W * (0.14 + 0.24 * i)
        x = C.lerp(C.lerp(xs, W * 0.5, kk), xs, ka)
        y = C.lerp(C.lerp(H * 0.95, H * 0.46, kk), H * 0.70, ka)
        card = pcard("alien_%d" % i, 360, 240, [txt.lower() if len(txt) > 26 else txt], big=year or None, seed=80 + i, blur_lines=False)
        lays.append(V.portret_layer(card, x, y, 1.0, ang=(-4.0, 3.0, -2.0, 4.0)[i] * (1 - ka), rise=0))
        if ka > 0:
            lays.append(silhouette(ka, xs, H * 0.86 + 20, 200, q=False))
            lays.append(label(author.upper(), ka, H * 0.86 + 150, 24, C.WHITE, x=xs, anchor="ms", track=0.25))
            kx = C.seg(t, c_a, c_a + 0.3)
            lays.append(C.text_layer(["×"], "head", int(100 * (1.5 - 0.5 * C.out_cubic(kx))), C.RED, W * 0.5 + 200, H * 0.40 - 120, "ms", 0.0, a=kx * (1 - C.seg(t, c_a + 0.8, c_a + 1.1))))
    kn = C.seg(t, c_ne, c_ne + 0.45)
    if kn > 0:
        lays.append(word("КАЖЕТТЕ НЕ ПРИНАДЛЕЖИТ НИ ОДНО", kn, H * 0.40 + 260, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.8))
    out = C.over(img, *lays).convert("RGB")
    for _, _, _, _, v in ALIEN:
        c = rel("101", v)
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 102 · и в рассказах о женщине 2027 нет · ответ про него всё ближе ═════════════════════════
@scene("102")
def s102(t, dur):
    c_zam = rel("102", 971.67)
    c_27 = rel("102", 973.6)
    c_net = rel("102", 975.3)
    c_blizhe = rel("102", 975.6)
    img = C.kb(dark_bg(seed=77, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ЗАМЕТЬТЕ", C.seg(t, c_zam, c_zam + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_zam, c_zam + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            silhouette(C.seg(t, 0.0, 0.5), W * 0.72, H * 0.60, 460)]
    k27 = C.seg(t, c_27, c_27 + 0.5)
    if k27 > 0:
        lays.append(word("2027", k27, H * 0.60, 220, "head", C.GREY2, 0.04, x=W * 0.32, anchor="ms", rise=40))
        lays.append(label("И В РАССКАЗАХ О ЖЕНЩИНЕ", C.clamp(k27 * 2), H * 0.60 - 240, 32, C.GREY_L, x=W * 0.32, anchor="ms", track=0.35))
    kn = C.seg(t, c_net, c_net + 0.4)
    if kn > 0:
        lays.append(red_line(kn, W * 0.32 - 280, W * 0.32 + 280, H * 0.60 - 70, 10))
        lays.append(label("НЕТ", kn, H * 0.60 + 70, 44, C.WHITE, x=W * 0.32, anchor="ms", track=0.5))
    kb_ = C.seg(t, c_blizhe, c_blizhe + 0.4)
    if kb_ > 0:
        lays.append(word("ОТВЕТ ПРО НЕГО ВСЁ БЛИЖЕ", kb_, H - 100, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_net, 0.08, 0.3) if t >= c_net else out, t, dur, fi=0.0, fo=1.0, grain_k=0.035, vig=0.3)

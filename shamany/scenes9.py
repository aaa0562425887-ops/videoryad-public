#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — блок 9 «Есть ли у шаманов 2027 год», сцены 138–150 (голос 1360,1–1514,2 с ≈ 2:34).

Новые приёмы (на полку после приёмки):
* СЧЁТ УПОМИНАНИЙ — «2027» и счётчик рядом: 1 · 2 · 3, под каждым — кто и в каком виде.
* КАЛЕНДАРЬ — перекидной год 2025 → 2026 → 2027 и строка поиска: год принёс календарь, а не шаманы.
* СРОК ПОЛНОМОЧИЙ — полоса 7.05.2024 → 7.05.2030 с бегунком «сейчас» и меткой 2027.
* СПЕКТР СЦЕНАРИЯ — веер исходов из одной точки допущения до горизонта «конец 2027».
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
from scenes import rel, badge, rings_at, paper_card, video_card, foto_bg, silhouette, _foto, map_bg, RUS, fyf_frame
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol
from scenes4 import kz_card, lineyka, LIN
from scenes7 import sv_card

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


V.SHOTS.update({
    "mospravda_2026": ("shot_mospravda_2026.png", "МОСКОВСКАЯ ПРАВДА", "1 декабря 2026", "Как встретить Новый год, чтобы Вселенная услышала: тайны сибирских шаманов", "Раздел «Философия 2027 года»: пожелание, чтобы новый год был лучше прежнего, и миссия России."),
    "kremlin_pmef": ("shot_kremlin_pmef.png", "KREMLIN.RU", "4 июня 2026", "Встреча с руководителями международных информагентств", "О выборах 2030 года: Конституция позволяет баллотироваться, но сейчас он об этом даже не думает."),
    "chatham_2027": ("shot_chatham_2027.png", "CHATHAM HOUSE", "май 2023", "Imagining Russia's future after Putin — Duncan Allan", "Scenario: the political system at end-2027. Не прогноз — сценарий с допущением."),
    "cik_2026": ("shot_cik_2026.png", "ВЫБОРЫ", "18–20 сентября 2026", "Выборы в Государственную думу", "Федеральных выборов в 2027 году по календарю нет."),
})
for _n in ("kremlin_pmef", "chatham_2027", "cik_2026"):
    V.SHOT_VIEW.setdefault(_n, (650, 1300))

K.CITIES.update({"Ангарск": (103.89, 52.54)})


def term_bar(k, y=H * 0.56, x0=SAFE_X + 80, x1=W - SAFE_X - 80, k_now=0.0, k_27=0.0):
    """полоса срока: 7.05.2024 → 7.05.2030; бегунок «сейчас» (декабрь 2026) и метка 2027"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.out_cubic(C.clamp(k))
    a = int(255 * C.clamp(k * 2))
    d.rounded_rectangle([x0 * s, (y - 22) * s, (x0 + (x1 - x0) * kk) * s, (y + 22) * s], 22 * s, fill=(236, 236, 240, a))
    f = C.font("head", 36 * s)
    for yr in range(2024, 2031):
        x = x0 + (x1 - x0) * (yr - 2024) / 6
        if x > x0 + (x1 - x0) * kk + 1:
            continue
        d.line([(x * s, (y + 30) * s), (x * s, (y + 46) * s)], fill=C.GREY + (a,), width=2 * s)
        C.tracked(d, x * s, (y + 86) * s, str(yr), f, (C.WHITE if yr in (2024, 2030) else C.GREY) + (a,), 0.04, "ms")
    if k_now > 0:
        xn = x0 + (x1 - x0) * (2.6 / 6)     # декабрь 2026
        an = int(255 * C.clamp(k_now))
        d.rectangle([(xn - 3) * s, (y - 40) * s, (xn + 3) * s, (y + 40) * s], fill=C.RED + (an,))
        C.tracked(d, xn * s, (y - 56) * s, "СЕЙЧАС", C.font("head_l", 24 * s), C.RED + (an,), 0.3, "ms")
    if k_27 > 0:
        xa = x0 + (x1 - x0) * (3 / 6)
        xb = x0 + (x1 - x0) * (4 / 6)
        a27 = int(255 * C.clamp(k_27))
        d.rectangle([xa * s, (y - 22) * s, (xa + (xb - xa) * C.out_cubic(k_27)) * s, (y + 22) * s], fill=(60, 60, 66, a27))
        C.tracked(d, ((xa + xb) / 2) * s, (y + 12) * s, "2027", C.font("head", 34 * s), C.WHITE + (a27,), 0.06, "ms")
    return C.done(lay)


def spectrum(k_root, k_fan, k_horizon, cx=W * 0.30, cy=H * 0.56, x_end=W - SAFE_X - 120):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    if k_root > 0:
        kr = C.out_cubic(k_root)
        d.ellipse([(cx - 16) * s, (cy - 16) * s, (cx + 16) * s, (cy + 16) * s], fill=C.WHITE + (int(255 * kr),))
    if k_fan > 0:
        kf = C.out_cubic(k_fan)
        n = 9
        for i in range(n):
            ang = (i - (n - 1) / 2) / (n - 1) * 0.9
            L = (x_end - cx) * kf
            x1, y1 = cx + L * math.cos(ang), cy + L * math.sin(ang) * 0.75
            d.line([(cx * s, cy * s), (x1 * s, y1 * s)], fill=C.GREY_L + (120,), width=2 * s)
    if k_horizon > 0:
        kh = C.out_cubic(k_horizon)
        d.line([(x_end * s, (cy - 330 * kh) * s), (x_end * s, (cy + 330 * kh) * s)], fill=C.RED + (255,), width=5 * s)
    return C.done(lay)


# ═════════════════════════ 138 · вернуться к вопросу: есть ли у шаманов 2027? · год звучит трижды ═════════════════════════
@scene("138")
def s138(t, dur):
    c_pora = rel("138", 1360.18)
    c_est = rel("138", 1362.43)
    c_27 = rel("138", 1363.6)
    c_proshli = rel("138", 1365.28)
    c_trizhdy = rel("138", 1367.63)
    img = C.kb(dark_bg(seed=131, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ПОРА ВЕРНУТЬСЯ К ВОПРОСУ ИЗ НАЧАЛА", C.seg(t, c_pora, c_pora + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_pora, c_pora + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    ke = C.seg(t, c_est, c_est + 0.4)
    if ke > 0:
        lays.append(word("ЕСТЬ ЛИ У ШАМАНОВ", ke, H * 0.32, 64, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=18))
    k27 = C.seg(t, c_27, c_27 + 0.9)
    if k27 > 0:
        lays.append(V.cifry(k27, t, px=380, text="2027", glow=1.0 if k27 >= 1 else 0.5 * k27))
        lays.append(C.text_layer(["?"], "head", 260, C.RED, W * 0.5 + 500, H * 0.5 + 100, "ms", 0.0, a=C.seg(t, c_27 + 0.6, c_27 + 0.9)))
    kp = C.seg(t, c_proshli, c_proshli + 0.4)
    if kp > 0:
        lays.append(label("МЫ ПРОШЛИ ПО ВСЕМ ЗАПИСЯМ", kp, H - 160, 32, C.GREY_L, track=0.4))
    kt = C.seg(t, c_trizhdy, c_trizhdy + 0.6)
    if kt > 0:
        lays.append(word("ЭТОТ ГОД ЗВУЧИТ", kt, H - 80, 56, "head", C.WHITE, 0.08, x=W * 0.5 - 60, anchor="rs", rise=16))
        lays.append(fx.flip_number(["1", "2", "3"], kt, W * 0.5 + 80, H - 110, px=120, color=C.RED))
        lays.append(label("ТРИЖДЫ", C.seg(t, c_trizhdy + 0.5, c_trizhdy + 0.9), H - 50, 28, C.GREY_L, x=W * 0.5 + 80, anchor="ms", track=0.4))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_27, 0.08, 0.35) if t >= c_27 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 139 · первый: Кажетта, ноябрь 2024 — провокации до 27-го · второй: она же, апрель 2025 — 26-й или 27-й ═════════════════════════
@scene("139")
def s139(t, dur):
    c_perv = rel("139", 1369.21)
    c_kazh = rel("139", 1369.87)
    c_noya = rel("139", 1370.11)
    c_prov = rel("139", 1371.6)
    c_vtor = rel("139", 1376.07)
    c_apr = rel("139", 1377.52)
    c_voyna = rel("139", 1378.8)
    c_2627 = rel("139", 1380.6)
    img = C.kb(dark_bg(seed=133, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [V.portret_layer(kz_card("td_2507", t, 8.0 + t, 360, 340, ["Кажетта Ахметжанова"]), W * 0.5, H * 0.26, C.seg(t, c_kazh - 0.2, c_kazh + 0.4), ang=0.0, rise=40)]
    kp = C.seg(t, c_perv, c_perv + 0.4)
    if kp > 0:
        lays.append(C.text_layer(["1"], "head", 160, C.RED, W * 0.22, H * 0.30, "ms", 0.0, a=kp))
    kn = C.seg(t, c_noya, c_noya + 0.4)
    if kn > 0:
        lays.append(label("НОЯБРЬ 2024", kn, H * 0.46, 34, C.WHITE, x=W * 0.22, anchor="ms", track=0.4))
    lays += card_in("mk_2024_11", t, c_noya + 0.2, W * 0.22, H * 0.70, scale=0.30, side=-1)
    kpr = C.seg(t, c_prov, c_prov + 0.45)
    if kpr > 0:
        lays.append(word("ПРОВОКАЦИИ ДО 2027", kpr, H - 80, 48, "head", C.WHITE, 0.08, x=W * 0.22, anchor="ms", rise=14, maxw=W * 0.36))
    kv = C.seg(t, c_vtor, c_vtor + 0.4)
    if kv > 0:
        lays.append(C.text_layer(["2"], "head", 160, C.RED, W * 0.78, H * 0.30, "ms", 0.0, a=kv))
    ka = C.seg(t, c_apr, c_apr + 0.4)
    if ka > 0:
        lays.append(label("АПРЕЛЬ 2025", ka, H * 0.46, 34, C.WHITE, x=W * 0.78, anchor="ms", track=0.4))
        lays.append(V.portret_layer(kz_card("dimov_2504", t, 55.0 + t * 0.5, 400, 300, ["подкаст Димова"]), W * 0.78, H * 0.68, ka, ang=2.0, rise=50))
    kw = C.seg(t, c_voyna, c_voyna + 0.4)
    if kw > 0:
        lays.append(label("ВОЙНА МОЖЕТ ЗАКОНЧИТЬСЯ", kw, H - 130, 28, C.GREY_L, x=W * 0.78, anchor="ms", track=0.35))
    k26 = C.seg(t, c_2627, c_2627 + 0.45)
    if k26 > 0:
        lays.append(word("В 2026 ИЛИ 2027", k26, H - 80, 48, "head", C.WHITE, 0.08, x=W * 0.78, anchor="ms", rise=14))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_perv, c_vtor):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 140 · третий: Артур Цыбиков · 1 декабря 2026 · Московская правда · «Философия 2027 года» ═════════════════════════
@scene("140")
def s140(t, dur):
    c_tret = rel("140", 1383.35)
    c_cyb = rel("140", 1384.3)
    c_1dec = rel("140", 1386.03)
    c_mp = rel("140", 1388.9)
    c_razdel = rel("140", 1391.11)
    c_fil = rel("140", 1393.0)
    img = map_bg(t, dur, "Ангарск", dark=0.45, zoom=0.05, route=False)
    lays = [C.text_layer(["3"], "head", 160, C.RED, W * 0.14, H * 0.30, "ms", 0.0, a=C.seg(t, c_tret, c_tret + 0.4)),
            label("ТРЕТИЙ", C.seg(t, c_tret, c_tret + 0.4), 150, 40, C.WHITE, x=W * 0.24, anchor="ls", track=0.35),
            silhouette(C.seg(t, c_cyb, c_cyb + 0.5), W * 0.22, H * 0.64, 380, q=False),
            K.city_layer(["Ангарск"], C.seg(t, c_cyb, c_cyb + 0.6), okno=RUS, px=28, side={"Ангарск": "r"})]
    kc = C.seg(t, c_cyb, c_cyb + 0.5)
    if kc > 0:
        lays.append(word("АРТУР ЦЫБИКОВ", kc, H * 0.30, 72, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=20))
        lays.append(label("АНГАРСКИЙ ШАМАН", C.clamp(kc * 2), H * 0.30 + 50, 32, C.GREY_L, x=W * 0.64, anchor="ms", track=0.4))
    kd = C.seg(t, c_1dec, c_1dec + 0.4)
    if kd > 0:
        lays.append(K.date_tag("1 ДЕКАБРЯ 2026", kd))
    lays += card_in("mospravda_2026", t, c_mp - 0.3, W * 0.66, H * 0.62, scale=0.46, side=1)
    kr = C.seg(t, c_razdel, c_razdel + 0.4)
    if kr > 0:
        lays.append(label("ОДИН ИЗ РАЗДЕЛОВ ГАЗЕТА НАЗВАЛА ТАК", kr, H - 150, 30, C.GREY_L, track=0.35))
    kf = C.seg(t, c_fil, c_fil + 0.5)
    if kf > 0:
        lays.append(word("«ФИЛОСОФИЯ 2027 ГОДА»", kf, H - 80, 72, "head", C.WHITE, 0.06, x=W * 0.5, anchor="ms", rise=20))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_fil, 0.08, 0.3) if t >= c_fil else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 141 · в нём: пожелание и разговор о миссии России · о Путине и о власти — ничего ═════════════════════════
@scene("141")
def s141(t, dur):
    c_vnem = rel("141", 1395.60)
    c_pozh = rel("141", 1396.53)
    c_luchshe = rel("141", 1397.5)
    c_missiya = rel("141", 1399.5)
    c_putin = rel("141", 1401.59)
    c_vlast = rel("141", 1402.3)
    c_nichego = rel("141", 1403.0)
    img = C.kb(dark_bg(seed=135, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [V.card_layer(V.page_card("mospravda_2026"), W * 0.26, H * 0.52, scale=0.46, tilt=0.0, rot=-2.0, a=1.0),
            label("В НЁМ", C.seg(t, c_vnem, c_vnem + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vnem, c_vnem + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kp = C.seg(t, c_pozh, c_pozh + 0.4)
    if kp > 0:
        lays.append(label("ПОЖЕЛАНИЕ", kp, H * 0.34, 32, C.GREY_L, x=W * 0.70, anchor="ms", track=0.4))
    kl = C.seg(t, c_luchshe, c_luchshe + 0.5)
    if kl > 0:
        lays.append(word("ЧТОБЫ НОВЫЙ ГОД БЫЛ ЛУЧШЕ ПРЕЖНЕГО", kl, H * 0.34 + 70, 44, "head", C.WHITE, 0.06, x=W * 0.70, anchor="ms", rise=14, maxw=W * 0.46))
    km = C.seg(t, c_missiya, c_missiya + 0.5)
    if km > 0:
        lays.append(label("И РАЗГОВОР О", km, H * 0.56, 32, C.GREY_L, x=W * 0.70, anchor="ms", track=0.4))
        lays.append(word("МИССИИ РОССИИ", km, H * 0.56 + 80, 72, "head", C.WHITE, 0.08, x=W * 0.70, anchor="ms", rise=20))
    for i, (txt, c) in enumerate((("О ПУТИНЕ", c_putin), ("О ВЛАСТИ", c_vlast))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            x = W * (0.58 + 0.24 * i)
            lays.append(word(txt, k, H - 130, 48, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=14))
            lays.append(red_line(C.seg(t, c + 0.2, c + 0.5), x - 130, x + 130, H - 146, 6))
    kn = C.seg(t, c_nichego, c_nichego + 0.45)
    if kn > 0:
        lays.append(word("НЕТ НИЧЕГО", kn, H - 60, 64, "head", C.WHITE, 0.1, x=W * 0.70, anchor="ms", rise=16))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_nichego, 0.08, 0.25) if t >= c_nichego else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 142 · вот и весь 27-й: три упоминания, ни одно — не про смену власти ═════════════════════════
@scene("142")
def s142(t, dur):
    c_vot = rel("142", 1403.91)
    c_tri = rel("142", 1405.91)
    c_ni = rel("142", 1407.3)
    img = C.kb(dark_bg(seed=137, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [word("ВОТ И ВЕСЬ 2027", C.seg(t, c_vot, c_vot + 0.45), H * 0.26, 96, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=24)]
    items = (("1", "НОЯБРЬ 2024", "ПРОВОКАЦИИ"), ("2", "АПРЕЛЬ 2025", "«ИЛИ 27-Й»"), ("3", "ДЕКАБРЬ 2026", "НОВЫЙ ГОД"))
    for i, (n, when, what) in enumerate(items):
        k = C.seg(t, c_tri + i * 0.2, c_tri + 0.5 + i * 0.2)
        if k <= 0:
            continue
        x = W * (0.22 + 0.28 * i)
        card = pcard("m27_%d" % i, 400, 380, [when.lower()], big=n, seed=50 + i, blur_lines=False)
        lays.append(V.portret_layer(card, x, H * 0.58, k, ang=(-3.0, 0.0, 3.0)[i], rise=70))
        lays.append(label(what, C.clamp(k * 2), H * 0.58 + 240, 30, C.WHITE, x=x, anchor="ms", track=0.35))
        kn = C.seg(t, c_ni + i * 0.15, c_ni + 0.4 + i * 0.15)
        if kn > 0:
            lays.append(C.text_layer(["×"], "head", int(120 * (1.5 - 0.5 * C.out_cubic(kn))), C.RED, x, H * 0.58 + 40, "ms", 0.0, a=kn))
    kni = C.seg(t, c_ni, c_ni + 0.4)
    if kni > 0:
        lays.append(word("НИ ОДНО — НЕ ПРО СМЕНУ ВЛАСТИ", kni, H - 80, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16, maxw=W * 0.9))
    out = C.over(img, *lays).convert("RGB")
    for i in range(3):
        c = c_ni + i * 0.15
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.2)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 143 · даты про власть — другие: Габышев 28 (титры, записка, письмо) · Кажетта 28–30 · Савей 30 (пересказ) ═════════════════════════
@scene("143")
def s143(t, dur):
    c_daty = rel("143", 1408.70)
    c_drug = rel("143", 1411.9)
    c_gab = rel("143", 1412.80)
    c_28 = rel("143", 1413.4)
    c_titr = rel("143", 1414.15)
    c_zap = rel("143", 1415.2)
    c_pis = rel("143", 1416.0)
    c_kazh = rel("143", 1416.79)
    c_2830 = rel("143", 1417.5)
    c_sav = rel("143", 1419.59)
    c_30 = rel("143", 1420.47)
    c_per = rel("143", 1421.5)
    img = C.kb(dark_bg(seed=139, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ДАТЫ, СВЯЗАННЫЕ С ВЛАСТЬЮ И СУДЬБОЙ СТРАНЫ", C.seg(t, c_daty, c_daty + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_daty, c_daty + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kd = C.seg(t, c_drug, c_drug + 0.4)
    if kd > 0:
        lays.append(word("ДРУГИЕ", kd, 215 + 50, 56, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=14))
    heroes = [(video_card(fyf_frame(1.0 + t * 0.2), 340, 360, ["Александр Габышев", "кадр ролика, 2026"]), "2028", c_gab, c_28, W * 0.22),
              (kz_card("td_2507", t, 20.0 + t, 340, 360, ["Кажетта Ахметжанова"]), "2028–2030", c_kazh, c_2830, W * 0.50),
              (sv_card(t, 40.0 + t, 340, 360), "2030", c_sav, c_30, W * 0.78)]
    for i, (card, date, c, cd, x) in enumerate(heroes):
        k = C.seg(t, 0.2 + i * 0.15, 0.7 + i * 0.15)          # все трое видны с первой секунды, свой загорается на своей реплике
        if k > 0:
            lays.append(V.portret_layer(card, x, H * 0.62, k, ang=(-3.0, 0.0, 3.0)[i], rise=70, a=0.5 + 0.5 * C.seg(t, c, c + 0.4)))
        kdd = C.seg(t, cd, cd + 0.4)
        if kdd > 0:
            lays.append(word(date, kdd, H * 0.62 - 230, 64 if len(date) < 6 else 52, "head", C.WHITE, 0.06, x=x, anchor="ms", rise=16))
    for kind, c, x in (("titry", c_titr, W * 0.22 - 110), ("pereskaz", c_zap, W * 0.22), ("pereskaz", c_pis, W * 0.22 + 110)):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            lays.append(badge(kind, k, x, H - 70, px=18, scale=0.9))
    kp = C.seg(t, c_per, c_per + 0.4)
    if kp > 0:
        lays.append(badge("pereskaz", kp, W * 0.78, H - 70, px=24))
        lays.append(label("И ТОТ В ПЕРЕСКАЗЕ", kp, H - 120, 26, C.GREY_L, x=W * 0.78, anchor="ms", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_28, c_2830, c_30):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.2)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 144 · откуда 27-й в поиске? календарь, а не шаманы · наступающий год · заголовки и новогодние интервью ═════════════════════════
@scene("144")
def s144(t, dur):
    c_otk = rel("144", 1422.95)
    c_otvet = rel("144", 1423.90)
    c_kal = rel("144", 1424.9)
    c_ne = rel("144", 1425.73)
    c_nast = rel("144", 1428.07)
    c_zag = rel("144", 1429.2)
    img = C.kb(dark_bg(seed=141, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ОТКУДА ЖЕ 2027 В ПОИСКЕ?", C.seg(t, c_otk, c_otk + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_otk, c_otk + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    ko = C.seg(t, c_otvet, c_otvet + 0.4)
    if ko > 0:
        lays.append(label("НАШ ОТВЕТ", ko, 215, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    kk = C.seg(t, c_kal, c_kal + 1.2)
    card = pcard("kalendar", 520, 560, ["наступающий год"], big=None, seed=57, blur_lines=False)
    lays.append(V.portret_layer(card, W * 0.30, H * 0.58, C.seg(t, 0.2, 0.8), ang=-2.0, rise=60))
    if kk <= 0:
        lays.append(fx.flip_number(["2025"], 0.0, W * 0.30, H * 0.52, px=170, color=(32, 30, 28)))
    if kk > 0:
        # перекидной календарь
        lays.append(fx.flip_number(["2025", "2026", "2027"], kk, W * 0.30, H * 0.52, px=170, color=(32, 30, 28)))
        lays.append(word("КАЛЕНДАРЬ", C.clamp(kk * 2), H * 0.30, 80, "head", C.WHITE, 0.1, x=W * 0.68, anchor="ms", rise=22))
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(word("А НЕ ШАМАНЫ", kn, H * 0.30 + 80, 56, "head", C.GREY_L, 0.08, x=W * 0.68, anchor="ms", rise=16))
    kz = C.seg(t, c_zag, c_zag + 1.0)
    for i in range(3):
        k = C.seg(kz, i * 0.3, i * 0.3 + 0.5)
        if k > 0:
            c_ = pcard("zag_%d" % i, 360, 200, ["заголовок, интервью"], big=None, seed=60 + i)
            lays.append(V.portret_layer(c_, W * (0.56 + 0.14 * i), H * 0.62 + i * 20, k, ang=(-4.0, 2.0, -2.0)[i], rise=50))
    kns = C.seg(t, c_nast, c_nast + 0.4)
    if kns > 0:
        lays.append(word("ПОД НЕГО ПИШУТ ЗАГОЛОВКИ И НОВОГОДНИЕ ИНТЕРВЬЮ", kns, H - 80, 44, "head", C.WHITE, 0.06, x=W * 0.5, anchor="ms", rise=14, maxw=W * 0.9))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_kal, 0.08, 0.25) if t >= c_kal else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 145 · без шаманов: срок полномочий Путина 7.05.2024 → 7.05.2030 ═════════════════════════
@scene("145")
def s145(t, dur):
    c_teper = rel("145", 1431.35)
    c_srok = rel("145", 1435.11)
    c_s = rel("145", 1436.6)
    c_po = rel("145", 1438.9)
    img = C.kb(dark_bg(seed=143, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ТЕПЕРЬ ТО, ЧТО ИЗВЕСТНО О 2027", C.seg(t, c_teper, c_teper + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_teper, c_teper + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            word("БЕЗ ШАМАНОВ", C.seg(t, c_teper + 0.8, c_teper + 1.3), H * 0.30, 130, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=30)
            if t < c_srok else None,
            silhouette(C.seg(t, c_teper + 0.3, c_teper + 0.8), W * 0.30, H * 0.64, 320, a=1 - C.out_cubic(C.seg(t, c_srok - 0.4, c_srok)), q=True),
            silhouette(C.seg(t, c_teper + 0.5, c_teper + 1.0), W * 0.50, H * 0.64, 320, a=1 - C.out_cubic(C.seg(t, c_srok - 0.4, c_srok)), q=True),
            silhouette(C.seg(t, c_teper + 0.7, c_teper + 1.2), W * 0.70, H * 0.64, 320, a=1 - C.out_cubic(C.seg(t, c_srok - 0.4, c_srok)), q=True)]
    ks = C.seg(t, c_srok, c_srok + 0.5)
    if ks > 0:
        lays.append(word("СРОК ПОЛНОМОЧИЙ ПУТИНА", ks, H * 0.30, 72, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
        lays.append(term_bar(C.seg(t, c_s, c_po + 0.6), k_now=C.seg(t, c_po + 0.8, c_po + 1.2), k_27=0.0))
    ka = C.seg(t, c_s, c_s + 0.4)
    if ka > 0:
        lays.append(label("С 7 МАЯ 2024", ka, H * 0.56 - 60, 34, C.WHITE, x=SAFE_X + 80, anchor="ls", track=0.35))
    kb_ = C.seg(t, c_po, c_po + 0.4)
    if kb_ > 0:
        lays.append(label("ПО 7 МАЯ 2030", kb_, H * 0.56 - 60, 34, C.WHITE, x=W - SAFE_X - 80, anchor="rs", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_po, 0.08, 0.2) if t >= c_po else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 146 · 4 июня 2026, ПМЭФ: спросили о выборах 2030 · Конституция позволяет, но он об этом даже не думает ═════════════════════════
@scene("146")
def s146(t, dur):
    c_4 = rel("146", 1443.23)
    c_vstr = rel("146", 1445.30)
    c_sprosili = rel("146", 1450.79)
    c_otvet = rel("146", 1454.27)
    c_konst = rel("146", 1455.0)
    c_no = rel("146", 1457.39)
    img = foto_bg("putin_g", t, dur, dark=0.6, zoom=0.06, cx=0.5, cy=0.4)
    lays = [K.date_tag("4 ИЮНЯ 2026", C.seg(t, c_4, c_4 + 0.4), sub="ПМЭФ"),
            C.caption("Владимир Путин · ПМЭФ", "2025", None, k=C.seg(t, 0.3, 0.7)),
            label("ВСТРЕЧА С РУКОВОДИТЕЛЯМИ МЕЖДУНАРОДНЫХ ИНФОРМАГЕНТСТВ", C.seg(t, c_vstr, c_vstr + 0.4), 150, 32, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_vstr, c_vstr + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    lays += card_in("kremlin_pmef", t, c_vstr + 0.5, W * 0.72, H * 0.42, scale=0.42, side=1)
    ks = C.seg(t, c_sprosili, c_sprosili + 0.4)
    if ks > 0:
        lays.append(word("— О ВЫБОРАХ 2030 ГОДА?", ks, H * 0.56, 52, "head", C.GREY_L, 0.06, x=SAFE_X, anchor="ls", rise=16, maxw=W * 0.5))
    ko = C.seg(t, c_otvet, c_otvet + 0.5)
    if ko > 0:
        lays.append(badge("sam", ko, SAFE_X + 150, H * 0.56 + 60, px=30))
    kk = C.seg(t, c_konst, c_konst + 1.2)
    if kk > 0:
        txt = "— КОНСТИТУЦИЯ ПОЗВОЛЯЕТ БАЛЛОТИРОВАТЬСЯ,"
        lays.append(fx.typed(txt, kk, "head", fit_px(txt, "head", 48, W * 0.56, 0.04), C.WHITE, SAFE_X, H * 0.56 + 150, 0.04, kk < 1, t))
    kn = C.seg(t, c_no, c_no + 1.2)
    if kn > 0:
        txt = "НО СЕЙЧАС Я ОБ ЭТОМ ДАЖЕ НЕ ДУМАЮ"
        lays.append(fx.typed(txt, kn, "head", fit_px(txt, "head", 48, W * 0.56, 0.04), C.WHITE, SAFE_X, H * 0.56 + 230, 0.04, kn < 1, t))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 147 · выборы в Госдуму 18–20 сентября 2026 · федеральных выборов в 2027 нет · наше наблюдение ═════════════════════════
@scene("147")
def s147(t, dur):
    c_vyb = rel("147", 1459.97)
    c_18 = rel("147", 1462.03)
    c_znachit = rel("147", 1466.02)
    c_net = rel("147", 1469.5)
    c_nabl = rel("147", 1470.6)
    img = foto_bg("duma_a", t, dur, dark=0.62, zoom=0.06, cx=0.5, cy=0.5)
    lays = [label("ВЫБОРЫ В ГОСУДАРСТВЕННУЮ ДУМУ", C.seg(t, c_vyb, c_vyb + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vyb, c_vyb + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            C.caption("Москва · Охотный Ряд", None, None, k=C.seg(t, 0.3, 0.7))]
    k18 = C.seg(t, c_18, c_18 + 0.5)
    if k18 > 0:
        lays.append(K.date_tag("18–20 СЕНТЯБРЯ 2026", k18, sub="прошли"))
    kz = C.seg(t, c_znachit, c_znachit + 0.5)
    if kz > 0:
        # календарная полоса: 2026 — Госдума ✓ · 2027 — пусто · 2030 — президент
        cells = (("2026", "ГОСДУМА", C.WHITE), ("2027", "—", C.RED), ("2030", "ПРЕЗИДЕНТ", C.WHITE))
        for i, (yr, what, col) in enumerate(cells):
            k = C.seg(kz, i * 0.25, i * 0.25 + 0.5)
            if k > 0:
                x = W * (0.24 + 0.26 * i)
                card = pcard("cal_%s" % yr, 400, 300, [what.lower() if what != "—" else "нет федеральных выборов"], big=yr, seed=65 + i, blur_lines=False)
                lays.append(V.portret_layer(card, x, H * 0.58, k, ang=(-2.0, 0.0, 2.0)[i], rise=60))
                if what == "—":
                    lays.append(C.text_layer(["—"], "head", 150, C.RED, x, H * 0.58 + 90, "ms", 0.0, a=C.seg(t, c_net, c_net + 0.4)))
    kn = C.seg(t, c_net, c_net + 0.45)
    if kn > 0:
        lays.append(word("В 2027 ФЕДЕРАЛЬНЫХ ВЫБОРОВ НЕТ", kn, H - 100, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16, maxw=W * 0.9))
    knb = C.seg(t, c_nabl, c_nabl + 0.5)
    if knb > 0:
        lays.append(shtamp("НАШЕ НАБЛЮДЕНИЕ", knb, W * 0.80, H * 0.30, angle=-8.0, px=44))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_net, 0.08, 0.25) if t >= c_net else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 148 · документ с 2027 в условии задачи: Чатем Хаус, май 2023, Дункан Аллан · не прогноз — сценарий с допущением ═════════════════════════
@scene("148")
def s148(t, dur):
    c_dok = rel("148", 1472.03)
    c_may = rel("148", 1477.47)
    c_ch = rel("148", 1479.47)
    c_allan = rel("148", 1480.9)
    c_neprog = rel("148", 1482.59)
    c_nast = rel("148", 1484.0)
    c_scen = rel("148", 1485.47)
    img = C.kb(dark_bg(seed=147, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ЕСТЬ И ДОКУМЕНТ, ГДЕ 2027 СТОИТ В УСЛОВИИ ЗАДАЧИ", C.seg(t, c_dok, c_dok + 0.4), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_dok, c_dok + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    lays.append(word("ДОКУМЕНТ", C.seg(t, c_dok + 0.5, c_dok + 1.0), H * 0.34, 110, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=26) if t < c_ch else None)
    lays.append(V.card_layer(V.page_card("chatham_2027"), W * 0.68, H * 0.50, scale=0.52, tilt=0.0, rot=2.0, a=0.5 * C.seg(t, c_dok + 0.3, c_dok + 0.9)) if t < c_ch - 0.3 else None)
    km = C.seg(t, c_may, c_may + 0.4)
    if km > 0:
        lays.append(K.date_tag("МАЙ 2023", km))
    lays += card_in("chatham_2027", t, c_ch - 0.3, W * 0.68, H * 0.50, scale=0.52, side=1)
    kc = C.seg(t, c_ch, c_ch + 0.45)
    if kc > 0:
        lays.append(word("ЧАТЕМ ХАУС", kc, H * 0.40, 72, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=20))
        lays.append(label("БРИТАНСКИЙ ЦЕНТР", C.clamp(kc * 2), H * 0.40 + 46, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    ka = C.seg(t, c_allan, c_allan + 0.4)
    if ka > 0:
        lays.append(label("АВТОР — ДУНКАН АЛЛАН", ka, H * 0.40 + 100, 30, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    kn = C.seg(t, c_neprog, c_neprog + 0.4)
    if kn > 0:
        lays.append(word("НЕ ПРОГНОЗ", kn, H * 0.70, 72, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=20))
        lays.append(red_line(C.seg(t, c_neprog + 0.2, c_neprog + 0.5), SAFE_X, SAFE_X + 400, H * 0.70 - 26, 8))
    kns = C.seg(t, c_nast, c_nast + 0.4)
    if kns > 0:
        lays.append(label("АВТОР САМ НА ЭТОМ НАСТАИВАЕТ", kns, H * 0.70 + 46, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    ks = C.seg(t, c_scen, c_scen + 0.45)
    if ks > 0:
        lays.append(word("СЦЕНАРИЙ С ДОПУЩЕНИЕМ", ks, H - 80, 72, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_scen, 0.08, 0.3) if t >= c_scen else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 149 · сценарий: поражение → преемник · горизонт — конец 2027 · спектр исходов · черты системы узнаваемы ═════════════════════════
@scene("149")
def s149(t, dur):
    c_po = rel("149", 1488.51)
    c_porazh = rel("149", 1490.0)
    c_preem = rel("149", 1491.6)
    c_gor = rel("149", 1493.63)
    c_konec = rel("149", 1494.2)
    c_ishod = rel("149", 1495.90)
    c_cherty = rel("149", 1498.43)
    c_uzn = rel("149", 1504.0)
    img = C.kb(dark_bg(seed=149, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ПО СЦЕНАРИЮ ЧАТЕМ ХАУС", C.seg(t, c_po, c_po + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_po, c_po + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            spectrum(C.seg(t, c_porazh, c_porazh + 0.5), C.seg(t, c_ishod, c_ishod + 1.0), C.seg(t, c_gor, c_gor + 0.6))]
    kp = C.seg(t, c_porazh, c_porazh + 0.4)
    if kp > 0:
        lays.append(label("ДОПУЩЕНИЕ", kp, H * 0.56 - 60, 28, C.GREY_L, x=W * 0.30, anchor="ms", track=0.4))
        lays.append(word("ПОРАЖЕНИЕ В УКРАИНЕ", kp, H * 0.56 + 70, 44, "head", C.WHITE, 0.06, x=W * 0.30, anchor="ms", rise=14, maxw=W * 0.3))
    kpr = C.seg(t, c_preem, c_preem + 0.4)
    if kpr > 0:
        lays.append(word("ПУТИНА СМЕНЯЕТ ПРЕЕМНИК", kpr, H * 0.56 + 130, 44, "head", C.WHITE, 0.06, x=W * 0.30, anchor="ms", rise=14, maxw=W * 0.3))
    kg = C.seg(t, c_gor, c_gor + 0.4)
    if kg > 0:
        lays.append(label("ГОРИЗОНТ", kg, H * 0.56 - 360, 28, C.GREY_L, x=W - SAFE_X - 120, anchor="ms", track=0.4))
        lays.append(word("КОНЕЦ 2027", C.seg(t, c_konec, c_konec + 0.4), H * 0.56 + 400, 56, "head", C.WHITE, 0.06, x=W - SAFE_X - 120, anchor="ms", rise=16))
    ki = C.seg(t, c_ishod, c_ishod + 0.4)
    if ki > 0:
        lays.append(label("ИСХОДОВ — ЦЕЛЫЙ СПЕКТР", ki, H * 0.30, 34, C.GREY_L, x=W * 0.62, anchor="ms", track=0.4))
    kc = C.seg(t, c_cherty, c_cherty + 0.4)
    if kc > 0:
        lays.append(word("НО ГЛАВНЫЕ ЧЕРТЫ СИСТЕМЫ", kc, H - 150, 48, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=14))
    ku = C.seg(t, c_uzn, c_uzn + 0.45)
    if ku > 0:
        lays.append(word("ОСТАЮТСЯ УЗНАВАЕМЫМИ", ku, H - 80, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_gor, 0.08, 0.25) if t >= c_gor else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 150 · наш вывод: 2027 — год накануне · сами они его сроком не называли ═════════════════════════
@scene("150")
def s150(t, dur):
    c_vyvod = rel("150", 1506.59)
    c_27 = rel("150", 1507.5)
    c_posl = rel("150", 1508.0)
    c_28 = rel("150", 1509.39)
    c_kazh = rel("150", 1510.6)
    c_nakan = rel("150", 1512.0)
    c_sami = rel("150", 1512.99)
    img = C.kb(dark_bg(seed=151, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("И НАШ ВЫВОД", C.seg(t, c_vyvod, c_vyvod + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vyvod, c_vyvod + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    k27 = C.seg(t, c_27, c_27 + 0.6)
    if k27 > 0:
        lays.append(word("2027", k27, H * 0.56, 260, "head", C.WHITE, 0.04, x=W * 0.28, anchor="ms", rise=40))
    kp = C.seg(t, c_posl, c_posl + 0.4)
    if kp > 0:
        lays.append(label("ПОСЛЕДНИЙ ГОД ПЕРЕД", kp, H * 0.56 - 270, 34, C.GREY_L, x=W * 0.28, anchor="ms", track=0.4))
    k28 = C.seg(t, c_28, c_28 + 0.5)
    if k28 > 0:
        lays.append(word("2028", k28, H * 0.44, 120, "head", C.RED, 0.04, x=W * 0.68, anchor="ms", rise=24))
        lays.append(label("ГАБЫШЕВА", C.clamp(k28 * 2), H * 0.44 + 44, 30, C.GREY_L, x=W * 0.68, anchor="ms", track=0.4))
    kk = C.seg(t, c_kazh, c_kazh + 0.5)
    if kk > 0:
        lays.append(word("2028–2030", kk, H * 0.68, 96, "head", C.RED, 0.04, x=W * 0.68, anchor="ms", rise=22))
        lays.append(label("КАЖЕТТЫ", C.clamp(kk * 2), H * 0.68 + 44, 30, C.GREY_L, x=W * 0.68, anchor="ms", track=0.4))
    kn = C.seg(t, c_nakan, c_nakan + 0.5)
    if kn > 0:
        lays.append(word("ГОД НАКАНУНЕ", kn, H * 0.56 + 170, 72, "head", C.WHITE, 0.1, x=W * 0.28, anchor="ms", rise=20))
    ks = C.seg(t, c_sami, c_sami + 0.45)
    if ks > 0:
        lays.append(label("САМИ ОНИ ЕГО СРОКОМ НЕ НАЗЫВАЛИ", ks, H - 70, 34, C.GREY_L, track=0.4))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_nakan, 0.08, 0.3) if t >= c_nakan else out, t, dur, fi=0.0, fo=1.0, grain_k=0.03, vig=0.3)

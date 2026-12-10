#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — блок 10 «Габышев: кто он и что было после похода», сцены 151–164 (голос 1514,2–1681,0 с ≈ 2:47).

Новые приёмы (на полку после приёмки):
* ШКАЛА С ВЕХАМИ — горизонтальная лента дат задержаний и судов, вехи загораются по ходу рассказа, карточки изданий над ними.
* ДВА ВОПРОСА — две колонки «личный опыт» / «обряд посвящения»; вторая получает знак вопроса.
* ВЕСЫ ОЦЕНОК — слева признали, справа не признали; мы не встаём ни на одну чашу.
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
from scenes import rel, badge, rings_at, phone_layer, fyf_frame, fyf_bg, paper_card, video_card, foto_bg, silhouette, _foto, map_bg, RUS, CAP_FYF
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


V.SHOTS.update({
    "svoboda_omon": ("shot_svoboda_omon.png", "РАДИО СВОБОДА", "12 мая 2020", "ОМОН взял штурмом дом обещавшего изгнать Путина якутского шамана Александра Габышева", "До 29 мая он недобровольно находится в психиатрическом стационаре."),
    "novaya_2026_03": ("shot_novaya_2026_03.png", "НОВАЯ ГАЗЕТА", "26 марта 2026", "Шаману Габышеву продлили принудительное лечение в психбольнице", "Верховный суд Якутии оставил решение о продлении в силе."),
    "baikal_journal_2026": ("shot_baikal_journal_2026.png", "ЛЮДИ БАЙКАЛА", "26 марта 2026", "Шаману Габышеву отказали в жалобе на принудительное лечение", "В больницах он к тому времени провёл пять лет."),
    "arigus_2019": ("shot_arigus_2019.png", "АРИГ УС", "28 августа 2019", "«Ты — не настоящий!» Шамана из Якутии пытались задержать на границе Улан-Удэ", "Встреча на въезде в Улан-Удэ."),
    "newbur_2019": ("shot_newbur_2019.png", "НОВАЯ БУРЯТИЯ", "2019", "Руководитель МРОШ «Тэнгэри»: Габышев — очень больной человек", "Представитель шаманской организации публично назвал его самозванцем."),
    "sud_2021": ("shot_sud_2021.png", "ЯКУТСКИЙ ГОРОДСКОЙ СУД", "26 июля 2021", "Назначено принудительное лечение", "Срок не определён. В сентябре апелляция оставила решение в силе."),
})
V.SHOT_VIEW.setdefault("sud_2021", (650, 1300))

K.CITIES.update({"Бечёнча": (114.70, 61.50), "Олёкминск": (120.43, 60.37), "Табагинский мыс": (129.60, 61.83)})
YAK = K.Okno(lon=(105.0, 140.0), lat=(55.0, 68.0))
_yak = {}


def yak_bg(tt, d, city="Якутск", dark=0.35, zoom=0.05, gain=2.2):
    if "b" not in _yak:
        base = K.base(YAK, hot="Russia").convert("RGB")
        a = np.asarray(base, np.float32) * gain
        _yak["b"] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    img = _yak["b"]
    x, y = YAK.xy(*K.CITIES[city])
    img = C.over(img, rings_at(x, y, tt, 1.0, a0=140)).convert("RGB")
    img = C.kb(img, tt / max(0.5, d), zoom, x / W, y / H)
    return C.fade(img, 1 - dark)


# ─────────────────────────── шкала с вехами ───────────────────────────
VEHI = [("ДЕК 2019", "попытка выйти", 1612.53), ("МАЙ 2020", "попытка · задержание", 1613.9), ("12.05.2020", "штурм ОМОН", 1619.89),
        ("29.05.2020", "стационар", 1623.17), ("27.01.2021", "задержание", 1626.37), ("26.07.2021", "суд: лечение", 1632.21),
        ("СЕН 2021", "апелляция", 1639.8), ("2025", "лёгкий режим", 1652.5), ("ДЕК 2025", "+ полгода", 1654.69),
        ("МАРТ 2026", "ВС Якутии", 1659.05), ("14.12.2026", "суд", 1670.49)]


def vehi_layer(ks, hl=None, y=H - 150, x0=SAFE_X, x1=W - SAFE_X):
    """лента дат: деления с подписями; ks — появление каждой вехи; hl — подсвеченная"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    n = len(VEHI)
    d.line([(x0 * s, y * s), (x1 * s, y * s)], fill=C.GREY2 + (255,), width=2 * s)
    for i, (when, what, _) in enumerate(VEHI):
        k = ks[i] if i < len(ks) else 0.0
        if k <= 0:
            continue
        kk = C.out_cubic(k)
        x = x0 + (x1 - x0) * i / (n - 1)
        a = int(255 * C.clamp(k * 2))
        on = hl == i
        r = 9 if not on else 13
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(C.RED if on else C.WHITE) + (a,))
        C.tracked(d, x * s, (y - 26 - 10 * (1 - kk)) * s, when, C.font("head", 22 * s), (C.WHITE if on else C.GREY_L) + (a,), 0.06, "ms")
        C.tracked(d, x * s, (y + 40) * s, what.upper(), C.font("head_l", 17 * s), C.GREY + (a,), 0.2, "ms")
    return C.done(lay)


def vehi_ks(sid, t, upto):
    """вехи до индекса upto включительно: уже прошедшие — 1, текущая — по своей секунде"""
    ks = []
    for i, (_, _, v) in enumerate(VEHI):
        if i < upto:
            ks.append(1.0)
        elif i == upto:
            ks.append(C.seg(t, rel(sid, v), rel(sid, v) + 0.5))
        else:
            ks.append(0.0)
    return ks


# ═════════════════════════ 151 · обещание: кто такой Габышев и что было с ним после похода ═════════════════════════
@scene("151")
def s151(t, dur):
    c_ost = rel("151", 1514.3)
    c_kto = rel("151", 1516.03)
    c_chto = rel("151", 1517.5)
    img = yak_bg(t, dur, "Якутск", dark=0.4, zoom=0.05)
    lays = [label("ОСТАЛОСЬ ВЫПОЛНИТЬ ОБЕЩАНИЕ", C.seg(t, c_ost, c_ost + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_ost, c_ost + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(video_card(fyf_frame(2.0 + t * 0.3), 460, 480, CAP_FYF), W * 0.26, H * 0.58, C.seg(t, 0.1, 0.6), ang=-2.0, rise=70)]
    kk = C.seg(t, c_kto, c_kto + 0.5)
    if kk > 0:
        lays.append(word("КТО ТАКОЙ", kk, H * 0.40, 64, "head", C.GREY_L, 0.08, x=W * 0.64, anchor="ms", rise=18))
        lays.append(word("АЛЕКСАНДР ГАБЫШЕВ", C.seg(t, c_kto + 0.3, c_kto + 0.8), H * 0.40 + 100, 84, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=22, maxw=W * 0.5))
    kc = C.seg(t, c_chto, c_chto + 0.5)
    if kc > 0:
        lays.append(word("И ЧТО БЫЛО С НИМ ПОСЛЕ ПОХОДА", kc, H - 100, 52, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=16, maxw=W * 0.5))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 152 · родился в 1968 · расхождение: Бечёнча / Олёкминский район · записи не нашли ═════════════════════════
@scene("152")
def s152(t, dur):
    c_rod = rel("152", 1521.44)
    c_68 = rel("152", 1522.9)
    c_rash = rel("152", 1524.5)
    c_sam = rel("152", 1525.6)
    c_bech = rel("152", 1526.3)
    c_issl = rel("152", 1527.12)
    c_olek = rel("152", 1528.6)
    c_zap = rel("152", 1530.16)
    c_nenashli = rel("152", 1531.6)
    img = yak_bg(t, dur, "Олёкминск", dark=0.35, zoom=0.05)
    lays = [label("РОДИЛСЯ", C.seg(t, c_rod, c_rod + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_rod, c_rod + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    k68 = C.seg(t, c_68, c_68 + 0.5)
    if k68 > 0:
        lays.append(word("1968", k68, H * 0.30, 150, "head", C.WHITE, 0.04, x=SAFE_X, anchor="ls", rise=30))
    kr = C.seg(t, c_rash, c_rash + 0.4)
    if kr > 0:
        lays.append(label("И УЖЕ ТУТ РАСХОЖДЕНИЕ", kr, H * 0.30 + 50, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    for name, c, kind, who in (("Бечёнча", c_bech, "sam", "САМ ОН: СЕЛО БЕЧЁНЧА"), ("Олёкминск", c_olek, "pereskaz", "ИССЛЕДОВАТЕЛЬ: ОЛЁКМИНСКИЙ РАЙОН")):
        k = C.seg(t, c, c + 0.6)
        if k > 0:
            x, y = YAK.xy(*K.CITIES[name])
            lays.append(rings_at(x, y, t, 1.0, a0=170))
            lays.append(K.city_layer([name], k, okno=YAK, px=28, side={name: "r"}))
    ks = C.seg(t, c_sam, c_sam + 0.4)
    if ks > 0:
        lays.append(badge("sam", ks, SAFE_X + 150, H * 0.56, px=30))
        lays.append(label("СЕЛО БЕЧЁНЧА", ks, H * 0.56 + 60, 32, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    ki = C.seg(t, c_issl, c_issl + 0.4)
    if ki > 0:
        lays.append(badge("pereskaz", ki, SAFE_X + 150, H * 0.56 + 130, px=30))
        lays.append(label("ОЛЁКМИНСКИЙ РАЙОН", ki, H * 0.56 + 190, 32, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    kz = C.seg(t, c_zap, c_zap + 0.45)
    if kz > 0:
        lays.append(word("ЗАПИСИ О РОЖДЕНИИ МЫ НЕ НАШЛИ", kz, H - 90, 52, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16, maxw=W * 0.8))
        lays.append(C.text_layer(["?"], "head", 100, C.RED, W * 0.5 + 520, H - 90, "ms", 0.0, a=C.seg(t, c_nenashli, c_nenashli + 0.3)))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_68, 0.08, 0.25) if t >= c_68 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 153 · учёба · работа · армия — с его слов · перелом: смерть жены ═════════════════════════
@scene("153")
def s153(t, dur):
    c_ucheba = rel("153", 1532.47)
    c_rab = rel("153", 1533.6)
    c_armiya = rel("153", 1534.6)
    c_slov = rel("153", 1536.4)
    c_perelom = rel("153", 1538.16)
    c_smert = rel("153", 1539.04)
    img = C.kb(dark_bg(seed=153, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = []
    for i, (txt, c) in enumerate((("УЧЁБА", c_ucheba), ("РАБОЧИЕ ПРОФЕССИИ", c_rab), ("АРМИЯ", c_armiya))):
        k = C.seg(t, c, c + 0.5)
        if k > 0:
            card = pcard("bio_%d" % i, 400, 360, ["с его собственных слов"], big=None, seed=71 + i)
            x = W * (0.22 + 0.28 * i)
            lays.append(V.portret_layer(card, x, H * 0.50, k, ang=(-3.0, 0.0, 3.0)[i], rise=60))
            lays.append(word(txt, k, H * 0.50 - 40, 44 if len(txt) < 10 else 36, "head", (32, 30, 28), 0.06, x=x, anchor="ms", rise=0, maxw=360))
    ks = C.seg(t, c_slov, c_slov + 0.5)
    if ks > 0:
        lays.append(badge("sam", ks, W * 0.5, H * 0.78, px=36, scale=1.1))
        lays.append(label("ИЗВЕСТНО С ЕГО СОБСТВЕННЫХ СЛОВ", ks, H * 0.78 + 60, 30, C.GREY_L, track=0.35))
    kp = C.seg(t, c_perelom, c_perelom + 0.4)
    if kp > 0:
        lays.append(label("ПЕРЕЛОМ В ЕГО РАССКАЗЕ", kp, 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
        lays.append(red_line(kp, SAFE_X, SAFE_X + 90, 168, 3))
    km = C.seg(t, c_smert, c_smert + 0.5)
    if km > 0:
        lays.append(word("СМЕРТЬ ЖЕНЫ", km, H - 70, 80, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=20))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_smert, 0.08, 0.25) if t >= c_smert else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 154 · годы расходятся: 2008 / начало 2000-х · уходит в лес, Табагинский мыс · не затворничество ═════════════════════════
@scene("154")
def s154(t, dur):
    c_gody = rel("154", 1539.83)
    c_2008 = rel("154", 1540.6)
    c_2000 = rel("154", 1542.24)
    c_les = rel("154", 1544.82)
    c_tabaga = rel("154", 1546.6)
    c_ne = rel("154", 1548.16)
    c_semya = rel("154", 1549.84)
    c_lyudi = rel("154", 1551.0)

    def a_gody(tt, d):
        img = C.kb(dark_bg(seed=155, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [label("ГОДЫ РАСХОДЯТСЯ", C.seg(tt, 0.0, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        k = C.seg(tt, c_2008 - c_gody, c_2008 - c_gody + 0.7)
        if k > 0:
            lays.append(seam_split("2008", "НАЧАЛО 2000-Х", k, tt, px=fit_px("НАЧАЛО 2000-Х", "head", 110, W / 2 - 60 - SAFE_X)))
        return C.over(img, *lays).convert("RGB")

    def b_les(tt, d):
        img = foto_bg("lena_a", tt, d, dark=0.55, zoom=0.06, cx=0.5, cy=0.5)
        lays = [C.caption("Якутия · Лена", None, None, k=C.seg(tt, 0.3, 0.7)),
                word("УХОДИТ В ЛЕС", C.seg(tt, 0.0, 0.45), H * 0.30, 80, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=22)]
        kt = C.seg(tt, c_tabaga - c_les, c_tabaga - c_les + 0.4)
        if kt > 0:
            lays.append(label("НАЗЫВАЮТ ТАБАГИНСКИЙ МЫС", kt, H * 0.30 + 50, 32, C.GREY_L, track=0.35))
        kn = C.seg(tt, c_ne - c_les, c_ne - c_les + 0.4)
        if kn > 0:
            lays.append(word("НО ПОЛНЫМ ЗАТВОРНИЧЕСТВОМ ЭТО НЕ БЫЛО", kn, H * 0.62, 48, "head", C.WHITE, 0.06, x=W * 0.5, anchor="ms", rise=14, maxw=W * 0.9))
        for i, (txt, c) in enumerate((("ПОМОГАЛА СЕМЬЯ", c_semya), ("ВЫХОДИЛ К ЛЮДЯМ", c_lyudi))):
            k = C.seg(tt, c - c_les, c - c_les + 0.4)
            if k > 0:
                lays.append(label(txt, k, H - 90, 34, C.GREY_L, x=W * (0.32 + 0.36 * i), anchor="ms", track=0.4))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_gody), (c_les, b_les)], dur)
    out = fn(tt, d)
    return C.finish(flash(out, t - c_les, 0.08, 0.3) if t >= c_les else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 155 · монах-воин (свидетель) → шаман-воин (самоназвание) ═════════════════════════
@scene("155")
def s155(t, dur):
    c_snach = rel("155", 1552.56)
    c_monah = rel("155", 1553.6)
    c_svid = rel("155", 1555.44)
    c_potom = rel("155", 1557.2)
    c_shaman = rel("155", 1558.2)
    c_samo = rel("155", 1559.20)
    img = C.kb(fyf_bg(3.0 + t * 0.3, 0.55), t / max(0.5, dur), 0.04, 0.5, 0.5)
    km = C.seg(t, c_monah, c_monah + 0.5)
    ksh = C.seg(t, c_shaman, c_shaman + 0.6)
    kk = C.out_cubic(ksh)
    lays = [label("СНАЧАЛА ОН ЗВАЛ СЕБЯ", C.seg(t, c_snach, c_snach + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_snach, c_snach + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    if km > 0:
        lays.append(word("ХРИСТИАНСКИЙ МОНАХ-ВОИН", km, C.lerp(H * 0.50, H * 0.30, kk), int(C.lerp(96, 56, kk)), "head", C.GREY_L if kk > 0.5 else C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=24, maxw=W * 0.9))
    ksv = C.seg(t, c_svid, c_svid + 0.5)
    if ksv > 0:
        lays.append(badge("pereskaz", ksv * (1 - kk), W * 0.5, C.lerp(H * 0.50, H * 0.30, kk) + 70, px=30))
        lays.append(label("ТАКИМ ЕГО ЗАПОМНИЛ ОДИН ИЗ СВИДЕТЕЛЕЙ", ksv * (1 - kk), C.lerp(H * 0.50, H * 0.30, kk) + 130, 30, C.GREY_L, track=0.35))
    kp = C.seg(t, c_potom, c_potom + 0.4)
    if kp > 0:
        lays.append(label("ПОТОМ ПОЯВИЛОСЬ ИМЯ", kp, H * 0.50 - 20, 34, C.GREY_L, track=0.4))
    if ksh > 0:
        lays.append(word("ШАМАН-ВОИН", ksh, H * 0.50 + 130, 130, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=30))
    ks = C.seg(t, c_samo, c_samo + 0.5)
    if ks > 0:
        lays.append(badge("sam", ks, W * 0.5, H - 160, px=34))
        lays.append(label("ЭТО САМОНАЗВАНИЕ", ks, H - 90, 34, C.WHITE, track=0.4))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_shaman, 0.08, 0.3) if t >= c_shaman else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 156 · а шаман ли он? два вопроса: личный опыт (эмтэнии) / обряд посвящения — подтверждённых сведений нет ═════════════════════════
@scene("156")
def s156(t, dur):
    c_ashaman = rel("156", 1561.76)
    c_dva = rel("156", 1562.9)
    c_perv = rel("156", 1564.12)
    c_opyt = rel("156", 1564.6)
    c_les = rel("156", 1565.8)
    c_emt = rel("156", 1568.8)
    c_vtor = rel("156", 1570.88)
    c_obryad = rel("156", 1571.4)
    c_starsh = rel("156", 1573.3)
    c_ni = rel("156", 1575.44)
    c_net = rel("156", 1577.3)
    img = C.kb(dark_bg(seed=157, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [word("А ШАМАН ЛИ ОН?", C.seg(t, c_ashaman, c_ashaman + 0.45), H * 0.22, 90, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=24)]
    kd = C.seg(t, c_dva, c_dva + 0.4)
    if kd > 0:
        lays.append(label("ЗДЕСЬ ДВА РАЗНЫХ ВОПРОСА", kd, H * 0.22 + 50, 32, C.GREY_L, track=0.4))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    for i, (c_num, c_head, head) in enumerate(((c_perv, c_opyt, "ЛИЧНЫЙ ОПЫТ"), (c_vtor, c_obryad, "ОБРЯД ПОСВЯЩЕНИЯ"))):
        k = C.seg(t, c_num, c_num + 0.5)
        if k <= 0:
            continue
        x0 = SAFE_X + i * (W - 2 * SAFE_X) / 2 + 20
        x1 = x0 + (W - 2 * SAFE_X) / 2 - 40
        a = int(255 * k)
        d.rectangle([x0 * SS, (H * 0.36) * SS, x1 * SS, (H * 0.84) * SS], fill=(34, 34, 38, a), outline=(70, 70, 76, a), width=1 * SS)
        C.tracked(d, (x0 + 30) * SS, (H * 0.36 + 60) * SS, ("ПЕРВЫЙ", "ВТОРОЙ")[i], C.font("head_l", 26 * SS), C.GREY + (a,), 0.3, "ls")
    lays.append(C.done(lay))
    xl, xr = W * 0.29, W * 0.71
    ko = C.seg(t, c_opyt, c_opyt + 0.4)
    if ko > 0:
        lays.append(word("ЛИЧНЫЙ ОПЫТ", ko, H * 0.36 + 150, 60, "head", C.WHITE, 0.08, x=xl, anchor="ms", rise=16))
        lays.append(badge("sam", C.seg(t, c_les, c_les + 0.5), xl, H * 0.36 + 220, px=28))
        lays.append(label("ГОВОРИТ О ЛЕСЕ И ДУХАХ", C.seg(t, c_les, c_les + 0.4), H * 0.36 + 290, 30, C.GREY_L, x=xl, anchor="ms", track=0.35))
    ke = C.seg(t, c_emt, c_emt + 0.5)
    if ke > 0:
        lays.append(word("ЭМТЭНИИ", ke, H * 0.36 + 400, 64, "head", C.WHITE, 0.1, x=xl, anchor="ms", rise=16))
        lays.append(label("ПО-ЯКУТСКИ", ke, H * 0.36 + 440, 26, C.GREY, x=xl, anchor="ms", track=0.4))
    kob = C.seg(t, c_obryad, c_obryad + 0.4)
    if kob > 0:
        lays.append(word("ОБРЯД ПОСВЯЩЕНИЯ", kob, H * 0.36 + 150, 60, "head", C.WHITE, 0.08, x=xr, anchor="ms", rise=16, maxw=W * 0.42))
        lays.append(label("КОТОРЫЙ ПРОВОДИТ СТАРШИЙ ШАМАН", C.seg(t, c_starsh, c_starsh + 0.4), H * 0.36 + 220, 30, C.GREY_L, x=xr, anchor="ms", track=0.35))
    kni = C.seg(t, c_ni, c_ni + 0.5)
    if kni > 0:
        lays.append(C.text_layer(["?"], "head", int(220 * (1.5 - 0.5 * C.out_cubic(kni))), C.RED, xr, H * 0.36 + 420, "ms", 0.0, a=kni))
    kn = C.seg(t, c_net, c_net + 0.45)
    if kn > 0:
        lays.append(word("ПОДТВЕРЖДЁННЫХ СВЕДЕНИЙ НЕТ", kn, H - 60, 52, "head", C.WHITE, 0.08, x=xr, anchor="ms", rise=14, maxw=W * 0.44))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ni, 0.08, 0.25) if t >= c_ni else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 157 · признавали по-разному: Егоров — профессора из Бурятии (имён нет) · алгысчит Фёдоров — благожелательно ═════════════════════════
@scene("157")
def s157(t, dur):
    c_priz = rel("157", 1578.39)
    c_eg = rel("157", 1579.9)
    c_prof = rel("157", 1581.12)
    c_imen = rel("157", 1585.28)
    c_fed = rel("157", 1586.9)
    c_blag = rel("157", 1589.5)
    img = yak_bg(t, dur, "Якутск", dark=0.5, zoom=0.04)
    lays = [label("ПРИЗНАВАЛИ ЕГО ПО-РАЗНОМУ", C.seg(t, c_priz, c_priz + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_priz, c_priz + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    ke = C.seg(t, c_eg, c_eg + 0.5)
    if ke > 0:
        lays.append(silhouette(ke, W * 0.22, H * 0.58, 380, q=False))
        lays.append(label("ВИКТОР ЕГОРОВ", C.clamp(ke * 2), H * 0.58 + 240, 26, C.WHITE, x=W * 0.22, anchor="ms", track=0.3))
        lays.append(badge("pereskaz", C.seg(t, c_eg + 0.3, c_eg + 0.8), W * 0.22, H * 0.58 - 260, px=26))
    kp = C.seg(t, c_prof, c_prof + 0.5)
    if kp > 0:
        for j in range(3):
            lays.append(silhouette(C.seg(kp, j * 0.2, j * 0.2 + 0.5), W * (0.40 + 0.08 * j), H * 0.60, 260, q=False))
        lays.append(word("ПРОФЕССОРА ИЗ БУРЯТИИ", kp, H * 0.36, 48, "head", C.WHITE, 0.08, x=W * 0.48, anchor="ms", rise=14, maxw=W * 0.3))
        lays.append(label("ПРИЗНАЛИ ШАМАНОМ-ВОИНОМ", kp, H * 0.36 + 46, 26, C.GREY_L, x=W * 0.48, anchor="ms", track=0.3))
    ki = C.seg(t, c_imen, c_imen + 0.4)
    if ki > 0:
        lays.append(label("ИМЁН ОН НЕ НАЗВАЛ", ki, H * 0.60 + 190, 28, C.GREY_L, x=W * 0.48, anchor="ms", track=0.35))
        lays.append(C.text_layer(["?"], "head", 90, C.RED, W * 0.48 + 200, H * 0.60 + 190, "ms", 0.0, a=ki))
    kf = C.seg(t, c_fed, c_fed + 0.5)
    if kf > 0:
        lays.append(silhouette(kf, W * 0.80, H * 0.58, 380, q=False))
        lays.append(word("АФАНАСИЙ ФЁДОРОВ", kf, H * 0.36, 44, "head", C.WHITE, 0.08, x=W * 0.80, anchor="ms", rise=14, maxw=W * 0.3))
        lays.append(label("ЯКУТСКИЙ АЛГЫСЧИТ", kf, H * 0.36 + 44, 26, C.GREY_L, x=W * 0.80, anchor="ms", track=0.3))
    kb_ = C.seg(t, c_blag, c_blag + 0.45)
    if kb_ > 0:
        lays.append(label("ОТОЗВАЛСЯ БЛАГОЖЕЛАТЕЛЬНО", kb_, H * 0.58 + 240, 26, C.WHITE, x=W * 0.80, anchor="ms", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 158 · в Бурятии встретили иначе: «ты не настоящий» · «самозванец» · это оценки сторон ═════════════════════════
@scene("158")
def s158(t, dur):
    c_bur = rel("158", 1591.28)
    c_vezd = rel("158", 1593.0)
    c_nenast = rel("158", 1595.0)
    c_pred = rel("158", 1598.37)
    c_samoz = rel("158", 1602.0)
    c_ocenki = rel("158", 1603.5)
    img = map_bg(t, dur, "Улан-Удэ", dark=0.5, zoom=0.05, route=True)
    lays = [label("А В БУРЯТИИ ВСТРЕТИЛИ ИНАЧЕ", C.seg(t, c_bur, c_bur + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_bur, c_bur + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    lays += card_in("arigus_2019", t, c_vezd, W * 0.28, H * 0.52, scale=0.42, side=-1)
    kn = C.seg(t, c_nenast, c_nenast + 0.5)
    if kn > 0:
        lays.append(word("«ТЫ НЕ НАСТОЯЩИЙ»", kn, H * 0.84, 60, "head", C.WHITE, 0.06, x=W * 0.28, anchor="ms", rise=16, maxw=W * 0.44))
        lays.append(label("НА ВЪЕЗДЕ В УЛАН-УДЭ", kn, H * 0.84 + 44, 26, C.GREY_L, x=W * 0.28, anchor="ms", track=0.3))
    lays += card_in("newbur_2019", t, c_pred, W * 0.72, H * 0.52, scale=0.42, side=1)
    ks = C.seg(t, c_samoz, c_samoz + 0.5)
    if ks > 0:
        lays.append(word("«САМОЗВАНЕЦ»", ks, H * 0.84, 60, "head", C.WHITE, 0.06, x=W * 0.72, anchor="ms", rise=16))
        lays.append(label("ПРЕДСТАВИТЕЛЬ ШАМАНСКОЙ ОРГАНИЗАЦИИ", ks, H * 0.84 + 44, 26, C.GREY_L, x=W * 0.72, anchor="ms", track=0.3))
    ko = C.seg(t, c_ocenki, c_ocenki + 0.4)
    if ko > 0:
        lays.append(label("ЭТО ОЦЕНКИ СТОРОН", ko, H * 0.26, 36, C.WHITE, track=0.45))
        lays.append(badge("pereskaz", ko, W * 0.5, H * 0.26 + 60, px=28))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_samoz, 0.08, 0.25) if t >= c_samoz else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 159 · мы не называем его ни самозванцем, ни шаманом с доказанным статусом ═════════════════════════
@scene("159")
def s159(t, dur):
    c_my = rel("159", 1604.64)
    c_samoz = rel("159", 1605.6)
    c_ni = rel("159", 1606.77)
    c_dok = rel("159", 1607.8)
    img = C.kb(fyf_bg(8.0 + t * 0.3, 0.5), t / max(0.5, dur), 0.04, 0.5, 0.5)
    lays = [label("МЫ НЕ НАЗЫВАЕМ ЕГО", C.seg(t, c_my, c_my + 0.4), H * 0.24, 40, C.WHITE, track=0.45),
            phone_layer(fyf_frame(8.0 + t * 0.3), W * 0.5, H * 0.58, 0.5, C.seg(t, 0.0, 0.5), a=0.9)]
    for i, (txt, c, x) in enumerate((("НИ САМОЗВАНЦЕМ", c_samoz, W * 0.22), ("НИ ШАМАНОМ С ДОКАЗАННЫМ СТАТУСОМ", c_dok, W * 0.78))):
        k = C.seg(t, c, c + 0.5)
        if k > 0:
            lays.append(word(txt, k, H * 0.56, 52, "head", C.WHITE, 0.08, x=x, anchor="ms", rise=16, maxw=W * 0.36))
            lays.append(red_line(C.seg(t, c + 0.3, c + 0.6), x - 240, x + 240, H * 0.56 - 18, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 160 · после похода: декабрь 2019 и май 2020 — попытки и задержания · 12 мая ОМОН · до 29 мая стационар ═════════════════════════
@scene("160")
def s160(t, dur):
    c_teper = rel("160", 1609.73)
    c_dek = rel("160", 1612.53)
    c_may = rel("160", 1613.9)
    c_dve = rel("160", 1615.49)
    c_zad = rel("160", 1617.0)
    c_12 = rel("160", 1619.89)
    c_omon = rel("160", 1621.3)
    c_29 = rel("160", 1623.17)
    img = C.kb(dark_bg(seed=160, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    upto = 0 if t < c_may else (1 if t < c_12 else (2 if t < c_29 else 3))
    lays = [label("ЧТО БЫЛО ПОСЛЕ ПОХОДА", C.seg(t, c_teper, c_teper + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_teper, c_teper + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            vehi_layer(vehi_ks("160", t, upto), hl=upto if t >= c_dek else None),
            word("ПОСЛЕ ПОХОДА", C.seg(t, c_teper + 0.5, c_teper + 1.0), H * 0.44, 130, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=30) if t < c_dve else None,
            phone_layer(fyf_frame(12.0 + t * 0.4), W * 0.5, H * 0.64, 0.42, C.seg(t, c_teper + 0.2, c_teper + 0.7), a=0.8) if t < c_dve else None]
    kd = C.seg(t, c_dve, c_dve + 0.5)
    if kd > 0:
        lays.append(word("ДВЕ НОВЫЕ ПОПЫТКИ ВЫЙТИ В ПУТЬ", kd, H * 0.34, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=16, maxw=W * 0.5))
        lays.append(word("ДВА ЗАДЕРЖАНИЯ", C.seg(t, c_zad, c_zad + 0.45), H * 0.34 + 80, 64, "head", C.GREY_L, 0.08, x=SAFE_X, anchor="ls", rise=18))
    lays += card_in("svoboda_omon", t, c_12, W * 0.72, H * 0.48, scale=0.46, side=1)
    ko = C.seg(t, c_omon, c_omon + 0.5)
    if ko > 0:
        lays.append(word("ДОМ ШТУРМУЕТ ОМОН", ko, H * 0.34 + 190, 72, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=20, maxw=W * 0.46))
    k29 = C.seg(t, c_29, c_29 + 0.45)
    if k29 > 0:
        lays.append(label("ДО 29 МАЯ — НЕДОБРОВОЛЬНО В ПСИХИАТРИЧЕСКОМ СТАЦИОНАРЕ", k29, H * 0.34 + 250, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_12, 0.08, 0.25) if t >= c_12 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 161 · 27 января 2021 — полсотни силовиков · 26 июля 2021 — суд: принудительное лечение, срок не определён · сентябрь — апелляция ═════════════════════════
@scene("161")
def s161(t, dur):
    c_27 = rel("161", 1626.37)
    c_pol = rel("161", 1628.61)
    c_26 = rel("161", 1632.21)
    c_sud = rel("161", 1634.2)
    c_lech = rel("161", 1636.0)
    c_srok = rel("161", 1638.45)
    c_sen = rel("161", 1639.8)
    img = C.kb(dark_bg(seed=161, tone=(24, 23, 26)), (t + 17) / max(0.5, dur + 17), 0.03, 0.5, 0.5)
    upto = 4 if t < c_26 else (5 if t < c_sen else 6)
    lays = [vehi_layer(vehi_ks("161", t, upto), hl=upto),
            K.date_tag("27 ЯНВАРЯ 2021", C.seg(t, c_27, c_27 + 0.4)) if t < c_26 else None]
    lays += card_in("svoboda_2021", t, c_27 + 0.2, W * 0.26, H * 0.46, scale=0.40, side=-1)
    kp = C.seg(t, c_pol, c_pol + 0.5)
    if kp > 0:
        lays.append(word("ПОЛСОТНИ СИЛОВИКОВ", kp, H * 0.76, 48, "head", C.WHITE, 0.08, x=W * 0.26, anchor="ms", rise=14, maxw=W * 0.4))
        lays.append(label("УВОЗЯТ В ДИСПАНСЕР", kp, H * 0.76 + 44, 26, C.GREY_L, x=W * 0.26, anchor="ms", track=0.3))
    k26 = C.seg(t, c_26, c_26 + 0.5)
    if k26 > 0:
        lays.append(K.date_tag("26 ИЮЛЯ 2021", k26))
        card = pcard("sud2021", 520, 380, ["Якутский городской суд", "принудительное лечение"], big=None, seed=22, blur_lines=False)
        lays.append(V.portret_layer(card, W * 0.70, H * 0.46, k26, ang=2.0, rise=60))
    kl = C.seg(t, c_lech, c_lech + 0.5)
    if kl > 0:
        lays.append(word("ПРИНУДИТЕЛЬНОЕ ЛЕЧЕНИЕ", kl, H * 0.76, 48, "head", C.WHITE, 0.08, x=W * 0.70, anchor="ms", rise=14, maxw=W * 0.44))
    ks = C.seg(t, c_srok, c_srok + 0.45)
    if ks > 0:
        lays.append(word("СРОК НЕ ОПРЕДЕЛЁН", ks, H * 0.76 + 70, 56, "head", C.GREY_L, 0.08, x=W * 0.70, anchor="ms", rise=16))
    ksn = C.seg(t, c_sen, c_sen + 0.4)
    if ksn > 0:
        lays.append(label("СЕНТЯБРЬ · АПЕЛЛЯЦИЯ ОСТАВЛЯЕТ РЕШЕНИЕ В СИЛЕ", ksn, H * 0.26, 30, C.WHITE, x=W * 0.5, anchor="ms", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_27, c_26):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 162 · по словам защитника: врачи ссылались на идею свергнуть Путина-демона · медицинских документов мы не видели ═════════════════════════
@scene("162")
def s162(t, dur):
    c_slov = rel("162", 1643.66)
    c_vrachi = rel("162", 1644.4)
    c_ideya = rel("162", 1645.2)
    c_demon = rel("162", 1647.4)
    c_eto = rel("162", 1649.17)
    c_med = rel("162", 1650.0)
    img = C.kb(dark_bg(seed=162, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [badge("pereskaz", C.seg(t, c_slov, c_slov + 0.5), SAFE_X + 150, 150, px=34),
            label("ПО СЛОВАМ ЗАЩИТНИКА", C.seg(t, c_slov, c_slov + 0.4), 215, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35),
            silhouette(C.seg(t, c_vrachi, c_vrachi + 0.5), W * 0.78, H * 0.56, 420, q=False),
            label("ВРАЧИ", C.seg(t, c_vrachi, c_vrachi + 0.4), H * 0.56 + 260, 28, C.GREY_L, x=W * 0.78, anchor="ms", track=0.4)]
    ki = C.seg(t, c_ideya, c_ideya + 1.2)
    if ki > 0:
        txt = "ССЫЛАЛИСЬ НА ЕГО ИДЕЮ СВЕРГНУТЬ ПУТИНА,"
        lays.append(fx.typed(txt, ki, "head", fit_px(txt, "head", 48, W * 0.56, 0.04), C.WHITE, SAFE_X, H * 0.44, 0.04, ki < 1, t))
    kd = C.seg(t, c_demon, c_demon + 1.0)
    if kd > 0:
        txt = "ПОТОМУ ЧТО ТОТ — ДЕМОН"
        lays.append(fx.typed(txt, kd, "head", 48, C.WHITE, SAFE_X, H * 0.44 + 80, 0.04, kd < 1, t))
    ke = C.seg(t, c_eto, c_eto + 0.4)
    if ke > 0:
        lays.append(label("ЭТО СЛОВА ЗАЩИТНИКА", ke, H * 0.70, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.4))
    km = C.seg(t, c_med, c_med + 0.45)
    if km > 0:
        lays.append(word("МЕДИЦИНСКИХ ДОКУМЕНТОВ МЫ НЕ ВИДЕЛИ", km, H - 90, 52, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=14, maxw=W * 0.7))
        lays.append(C.text_layer(["?"], "head", 100, C.RED, W - SAFE_X - 80, H - 90, "ms", 0.0, a=C.seg(t, c_med + 0.3, c_med + 0.6)))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 163 · лечение продлевают: 2025 лёгкий режим · декабрь 2025 + полгода · март 2026 ВС Якутии · пять лет в больницах ═════════════════════════
@scene("163")
def s163(t, dur):
    c_stex = rel("163", 1651.73)
    c_25 = rel("163", 1652.5)
    c_dek = rel("163", 1654.69)
    c_polgoda = rel("163", 1657.33)
    c_mart = rel("163", 1659.05)
    c_vs = rel("163", 1660.2)
    c_bol = rel("163", 1664.29)
    c_5 = rel("163", 1666.0)
    img = C.kb(dark_bg(seed=163, tone=(24, 23, 26)), (t + 34) / max(0.5, dur + 34), 0.03, 0.5, 0.5)
    upto = 7 if t < c_dek else (8 if t < c_mart else 9)
    lays = [vehi_layer(vehi_ks("163", t, upto), hl=upto),
            label("С ТЕХ ПОР ЛЕЧЕНИЕ ПРОДЛЕВАЮТ", C.seg(t, c_stex, c_stex + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_stex, c_stex + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    k25 = C.seg(t, c_25, c_25 + 0.4)
    if k25 > 0:
        lays.append(word("2025 · БОЛЕЕ ЛЁГКИЙ РЕЖИМ", k25, H * 0.34, 48, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=14, maxw=W * 0.5))
    kd = C.seg(t, c_dek, c_dek + 0.4)
    if kd > 0:
        lays.append(word("ДЕКАБРЬ 2025 · ЕЩЁ НА ПОЛГОДА", kd, H * 0.34 + 70, 48, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=14, maxw=W * 0.5))
    km = C.seg(t, c_mart, c_mart + 0.4)
    if km > 0:
        lays.append(word("МАРТ 2026 · ВЕРХОВНЫЙ СУД ЯКУТИИ", km, H * 0.34 + 140, 48, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=14, maxw=W * 0.5))
        lays.append(label("ОСТАВИЛ РЕШЕНИЕ В СИЛЕ", km, H * 0.34 + 185, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    lays += card_in("novaya_2026_03", t, c_dek, W * 0.76, H * 0.40, scale=0.40, side=1)
    lays += card_in("baikal_journal_2026", t, c_mart, W * 0.62, H * 0.58, scale=0.34, side=1)
    kb_ = C.seg(t, c_bol, c_bol + 0.4)
    if kb_ > 0:
        lays.append(label("В БОЛЬНИЦАХ ОН К ТОМУ ВРЕМЕНИ ПРОВЁЛ", kb_, H * 0.60, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    k5 = C.seg(t, c_5, c_5 + 0.6)
    if k5 > 0:
        lays.append(C.big_number("5 ЛЕТ", None, None, k=k5, cx=SAFE_X + 300, cy=H * 0.72, px=200, color=C.RED, rings=False, count_from=0))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_5, 0.08, 0.3) if t >= c_5 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 164 · и суд, о котором мы говорили: 14 декабря 2026 · решение нам неизвестно ═════════════════════════
@scene("164")
def s164(t, dur):
    c_isud = rel("164", 1667.09)
    c_14 = rel("164", 1670.49)
    c_sud = rel("164", 1673.27)
    c_vopros = rel("164", 1674.81)
    c_moment = rel("164", 1676.3)
    c_neizv = rel("164", 1679.0)
    img = C.kb(dark_bg(seed=164, tone=(24, 23, 26)), (t + 52) / max(0.5, dur + 52), 0.03, 0.5, 0.5)
    lays = [vehi_layer(vehi_ks("164", t, 10), hl=10 if t >= c_14 else None),
            label("И СУД, О КОТОРОМ МЫ ГОВОРИЛИ", C.seg(t, c_isud, c_isud + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_isud, c_isud + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    k14 = C.seg(t, c_14, c_14 + 0.5)
    if k14 > 0:
        lays.append(K.date_tag("14 ДЕКАБРЯ 2026", k14))
    ks = C.seg(t, c_isud + 0.3, c_isud + 0.9)
    if ks > 0:
        card = pcard("sud", 560, 380, ["Якутский городской суд", "заседание о продлении лечения"], big=None, seed=22, blur_lines=False)
        lays.append(V.portret_layer(card, W * 0.30, H * 0.50, ks, ang=-2.0, rise=60))
    lays += card_in("pryanik_5700", t, c_sud + 0.3, W * 0.72, H * 0.48, scale=0.42, side=1)
    kv = C.seg(t, c_vopros, c_vopros + 0.4)
    if kv > 0:
        lays.append(label("ВОПРОС О ПРОДЛЕНИИ ЛЕЧЕНИЯ", kv, H * 0.50 + 230, 30, C.GREY_L, x=W * 0.30, anchor="ms", track=0.35))
    km = C.seg(t, c_moment, c_moment + 0.4)
    if km > 0:
        lays.append(label("НА МОМЕНТ ЗАПИСИ ЭТОГО ТЕКСТА", km, H - 150, 30, C.GREY_L, track=0.35))
    kn = C.seg(t, c_neizv, c_neizv + 0.5)
    if kn > 0:
        lays.append(word("РЕШЕНИЕ СУДА НАМ НЕИЗВЕСТНО", kn, H - 80, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16, maxw=W * 0.8))
        lays.append(C.text_layer(["?"], "head", 120, C.RED, W * 0.5 + 540, H - 80, "ms", 0.0, a=C.seg(t, c_neizv + 0.3, c_neizv + 0.6)))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_14, 0.08, 0.25) if t >= c_14 else out, t, dur, fi=0.0, fo=1.0, grain_k=0.035, vig=0.3)

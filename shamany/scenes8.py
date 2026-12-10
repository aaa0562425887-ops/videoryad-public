#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — блок 8 «Ещё два голоса: Барнашхэ и Кара-оол», сцены 131–137 (голос 1287,3–1360,1 с ≈ 1:13).

Новые приёмы (на полку после приёмки):
* ДВА СИЛУЭТА ПРЕДАНИЯ — черноволосый гаснет, светловолосый с красной отметиной загорается.
* РАЗВИЛКА — условие ветвится на два исхода: «5 месяцев» / «5 лет»; «если не будет войны → потомок Чингисхана».
* ПЕРЕПЕЧАТКА — карточка издания тянет за собой вторую: одна цепочка, не второе предсказание.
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
from scenes import rel, badge, rings_at, paper_card, foto_bg, silhouette, _foto, map_bg, RUS
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol
from scenes6 import cracks_layer

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


V.SHOTS.update({
    "burunen_1998": ("shot_burunen_1998.png", "БУРЯАД ҮНЭН", "30 апреля 1998", "Умрёт черноволосый правитель, после волнений придёт светловолосый, с отметиной на голове", "Править он будет недолго, а народное государство распадётся."),
    "dailystorm_karaool": ("shot_dailystorm_karaool.png", "DAILY STORM", "14 марта 2022", "Верховный шаман России предсказал, сколько времени продлится спецоперация на Украине", "Пять месяцев — если Евросоюз и НАТО не вступят. Пять лет — если вступят."),
    "trud_2022": ("shot_trud_2022.png", "ТРУД", "май 2022", "Те же слова — через полтора месяца", "Не второе предсказание, а та же цепочка."),
})
for _n in ("burunen_1998", "dailystorm_karaool", "trud_2022"):
    V.SHOT_VIEW.setdefault(_n, (650, 1300))

K.CITIES.update({"Кызыл": (94.45, 51.72), "Улан-Удэ": (107.58, 51.83)})


def head_mark(k, cx, cy, hgt=420, light=False, mark=False, a=1.0):
    """силуэт предания: тёмный или светлый, с красной отметиной на голове"""
    if k <= 0:
        return None
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.out_back(C.clamp(k))
    al = int(255 * C.clamp(k * 2) * a)
    hh = hgt * (0.85 + 0.15 * kk)
    r = hh * 0.17
    hy = cy - hh * 0.28
    col = (200, 200, 206, al) if light else (52, 52, 58, al)
    d.ellipse([(cx - r) * s, (hy - r) * s, (cx + r) * s, (hy + r) * s], fill=col)
    sw = hh * 0.62
    d.rounded_rectangle([(cx - sw / 2) * s, (hy + r * 1.25) * s, (cx + sw / 2) * s, (cy + hh * 0.5) * s], int(sw * 0.35 * s), fill=col)
    if mark:
        d.ellipse([(cx - r * 0.25) * s, (hy - r * 0.9) * s, (cx + r * 0.25) * s, (hy - r * 0.4) * s], fill=C.RED + (al,))
    return C.done(lay)


def fork(k_root, k_a, k_b, root, a, b, cx=W * 0.62, cy=H * 0.56):
    """развилка: корень слева, две ветви вправо-вверх и вправо-вниз"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    lays = []
    if k_root > 0:
        kk = C.out_cubic(k_root)
        d.ellipse([(cx - 14) * s, (cy - 14) * s, (cx + 14) * s, (cy + 14) * s], fill=C.WHITE + (int(255 * kk),))
    for sign, k, txt in ((-1, k_a, a), (1, k_b, b)):
        if k <= 0:
            continue
        kk = C.out_cubic(k)
        x1, y1 = cx + 260 * kk, cy + sign * 150 * kk
        d.line([(cx * s, cy * s), (x1 * s, y1 * s)], fill=C.RED + (255,), width=5 * s)
        d.ellipse([(x1 - 10) * s, (y1 - 10) * s, (x1 + 10) * s, (y1 + 10) * s], fill=C.RED + (255,))
    lays.append(C.done(lay))
    if k_root > 0:
        lays.append(C.text_layer([root], "head", 40, C.GREY_L, cx - 30, cy + 14, "rs", 0.08, a=C.clamp(k_root * 2), halo=0.6))
    for sign, k, txt in ((-1, k_a, a), (1, k_b, b)):
        if k > 0:
            lays.append(C.text_layer([txt], "head", 56, C.WHITE, cx + 290, cy + sign * 150 + 20, "ls", 0.06, a=C.clamp(k * 2), halo=0.6))
    return C.over(C.layer(), *lays)


# ═════════════════════════ 131 · коротко ещё о двух голосах · Барнашхэ, бурятский провидец из преданий · поздние записи ═════════════════════════
@scene("131")
def s131(t, dur):
    c_korotko = rel("131", 1287.37)
    c_perv = rel("131", 1291.99)
    c_barn = rel("131", 1292.14)
    c_bur = rel("131", 1293.19)
    c_slova = rel("131", 1296.31)
    c_pozd = rel("131", 1297.3)
    img = foto_bg("baikal_a", t, dur, dark=0.55, zoom=0.06, cx=0.5, cy=0.5)
    lays = [label("КОРОТКО — ЕЩЁ О ДВУХ ГОЛОСАХ", C.seg(t, c_korotko, c_korotko + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_korotko, c_korotko + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            C.caption("Байкал · Ольхон", None, None, k=C.seg(t, 0.3, 0.7)),
            silhouette(C.seg(t, c_korotko + 0.5, c_korotko + 1.0), W * 0.36, H * 0.58, 420),
            silhouette(C.seg(t, c_korotko + 0.7, c_korotko + 1.2), W * 0.64, H * 0.58, 420)]
    kp = C.seg(t, c_perv, c_perv + 0.4)
    if kp > 0:
        lays.append(label("ПЕРВЫЙ", kp, H * 0.58 - 280, 32, C.GREY_L, x=W * 0.36, anchor="ms", track=0.4))
    kb_ = C.seg(t, c_barn, c_barn + 0.5)
    if kb_ > 0:
        lays.append(word("БАРНАШХЭ", kb_, H * 0.30, 96, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=24))
    kbur = C.seg(t, c_bur, c_bur + 0.4)
    if kbur > 0:
        lays.append(label("БУРЯТСКИЙ ПРОВИДЕЦ ИЗ ПРЕДАНИЙ", kbur, H * 0.30 + 50, 32, C.GREY_L, track=0.35))
    ks = C.seg(t, c_slova, c_slova + 0.4)
    if ks > 0:
        lays.append(word("СЛОВА ИЗВЕСТНЫ ТОЛЬКО В ПОЗДНИХ ЗАПИСЯХ", ks, H - 100, 52, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16, maxw=W * 0.9))
        lays.append(badge("pereskaz", C.seg(t, c_pozd, c_pozd + 0.5), W * 0.5, H - 180, px=30))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_barn, 0.08, 0.25) if t >= c_barn else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 132 · бурятская газета 1998 · черноволосый умрёт · светловолосый с отметиной · государство распадётся ═════════════════════════
@scene("132")
def s132(t, dur):
    c_gaz = rel("132", 1299.95)
    c_30 = rel("132", 1301.29)
    c_umret = rel("132", 1302.9)
    c_svet = rel("132", 1305.37)
    c_otm = rel("132", 1307.47)
    c_nedolgo = rel("132", 1309.3)
    c_rasp = rel("132", 1310.66)
    lx, _ = fx.lampa_pos(t, W * 0.5, 200.0, 4.0)
    img = stol(t, dur, lx, dark=0.1, zoom=0.03)
    lays = [label("БУРЯТСКАЯ ГАЗЕТА", C.seg(t, c_gaz, c_gaz + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_gaz, c_gaz + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("30 АПРЕЛЯ 1998", C.seg(t, c_30, c_30 + 0.4))]
    lays += card_in("burunen_1998", t, c_30 + 0.2, W * 0.26, H * 0.56, scale=0.44, side=-1)
    ku = C.seg(t, c_umret, c_umret + 0.5)
    kd = C.seg(t, c_umret + 0.8, c_umret + 1.5)
    if ku > 0:
        lays.append(head_mark(ku, W * 0.58, H * 0.60, 400, light=False, a=1 - 0.6 * C.out_cubic(kd)))
        lays.append(label("ЧЕРНОВОЛОСЫЙ ПРАВИТЕЛЬ", C.clamp(ku * 2), H * 0.60 + 250, 26, C.GREY_L, x=W * 0.58, anchor="ms", track=0.3))
        lays.append(word("УМРЁТ", ku, H * 0.30, 64, "head", C.GREY_L, 0.08, x=W * 0.58, anchor="ms", rise=18))
        if kd > 0:
            lays.append(red_line(kd, W * 0.58 - 110, W * 0.58 + 110, H * 0.30 - 22, 6))
    ks = C.seg(t, c_svet, c_svet + 0.5)
    if ks > 0:
        lays.append(head_mark(ks, W * 0.82, H * 0.60, 400, light=True, mark=t >= c_otm))
        lays.append(label("СВЕТЛОВОЛОСЫЙ", C.clamp(ks * 2), H * 0.60 + 250, 26, C.WHITE, x=W * 0.82, anchor="ms", track=0.3))
        lays.append(word("ПРИДЁТ", ks, H * 0.30, 64, "head", C.WHITE, 0.08, x=W * 0.82, anchor="ms", rise=18))
    ko = C.seg(t, c_otm, c_otm + 0.4)
    if ko > 0:
        lays.append(label("С ОТМЕТИНОЙ НА ГОЛОВЕ", ko, H * 0.60 + 286, 26, C.GREY_L, x=W * 0.82, anchor="ms", track=0.3))
    kn = C.seg(t, c_nedolgo, c_nedolgo + 0.4)
    if kn > 0:
        lays.append(label("ПРАВИТЬ БУДЕТ НЕДОЛГО", kn, H - 140, 32, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35))
    kr = C.seg(t, c_rasp, c_rasp + 0.5)
    if kr > 0:
        lays.append(word("НАРОДНОЕ ГОСУДАРСТВО РАСПАДЁТСЯ", kr, H - 80, 52, "head", C.WHITE, 0.08, x=W * 0.70, anchor="ms", rise=16, maxw=W * 0.56))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_svet, 0.08, 0.25) if t >= c_svet else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 133 · имени нет · возможное прочтение — Горбачёв · напечатано после распада, со слов рассказчика ═════════════════════════
@scene("133")
def s133(t, dur):
    c_imeni = rel("133", 1313.47)
    c_proch = rel("133", 1315.47)
    c_gorb = rel("133", 1316.35)
    c_no = rel("133", 1316.67)
    c_posle = rel("133", 1318.0)
    c_slov = rel("133", 1319.55)
    img = C.kb(dark_bg(seed=121, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [V.card_layer(V.page_card("burunen_1998"), W * 0.70, H * 0.60, scale=0.44, tilt=0.0, rot=2.0, a=0.55 * (1 - 0.6 * C.out_cubic(C.seg(t, c_no, c_no + 0.5)))),
            word("ИМЕНИ В ТЕКСТЕ НЕТ", C.seg(t, c_imeni, c_imeni + 0.45), H * 0.26, 72, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20)]
    kp = C.seg(t, c_proch, c_proch + 0.4)
    if kp > 0:
        lays.append(label("ВОЗМОЖНОЕ ПРОЧТЕНИЕ", kp, H * 0.56 - 300, 32, C.GREY_L, x=W * 0.30, anchor="ms", track=0.4))
    kg = C.seg(t, c_gorb, c_gorb + 0.6)
    if kg > 0:
        if os.path.exists(C.apath(_foto("gorbachev_b"))):
            tex = V.portret(_foto("gorbachev_b"), 380, 440, ["Михаил Горбачёв"], bw=True, cy_crop=0.15)
            lays.append(V.portret_layer(tex, W * 0.30, H * 0.58, kg, ang=-2.0, rise=70))
        else:
            lays.append(silhouette(kg, W * 0.30, H * 0.58, 420))
        lays.append(word("ГОРБАЧЁВ?", kg, H * 0.58 + 300, 64, "head", C.WHITE, 0.08, x=W * 0.30, anchor="ms", rise=18))
    kn = C.seg(t, c_no, c_no + 0.4)
    if kn > 0:
        # шкала: 1991 распад Союза → 1998 напечатано
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        xa, xb, yl = W * 0.52, W * 0.88, H * 0.56
        kk = C.out_cubic(C.seg(t, c_posle, c_posle + 0.8))
        d.line([(xa * SS, yl * SS), ((xa + (xb - xa) * kk) * SS, yl * SS)], fill=C.GREY2 + (255,), width=3 * SS)
        d.ellipse([(xa - 10) * SS, (yl - 10) * SS, (xa + 10) * SS, (yl + 10) * SS], fill=C.WHITE + (255,))
        if kk >= 1:
            d.ellipse([(xb - 12) * SS, (yl - 12) * SS, (xb + 12) * SS, (yl + 12) * SS], fill=C.RED + (255,))
        lays.append(C.done(lay))
        lays.append(label("1991 · РАСПАД СОЮЗА", kn, yl - 30, 30, C.WHITE, x=xa, anchor="ms", track=0.3))
        if kk >= 1:
            lays.append(label("1998 · НАПЕЧАТАНО", 1.0, yl - 30, 30, C.WHITE, x=xb, anchor="ms", track=0.3))
        lays.append(word("НАПЕЧАТАНО УЖЕ ПОСЛЕ РАСПАДА", C.seg(t, c_posle, c_posle + 0.45), yl + 110, 48, "head", C.WHITE, 0.08, x=W * 0.70, anchor="ms", rise=16, maxw=W * 0.42))
    ks = C.seg(t, c_slov, c_slov + 0.5)
    if ks > 0:
        lays.append(badge("pereskaz", ks, W * 0.70, H - 120, px=34))
        lays.append(label("СО СЛОВ РАССКАЗЧИКА", ks, H - 60, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_gorb, 0.08, 0.25) if t >= c_gorb else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 134 · версия 2014: развилка — если не будет сорокадневной войны, народ выберет потомка Чингисхана · о Путине ничего ═════════════════════════
@scene("134")
def s134(t, dur):
    c_drug = rel("134", 1322.19)
    c_2014 = rel("134", 1322.9)
    c_razv = rel("134", 1324.3)
    c_esli = rel("134", 1324.9)
    c_narod = rel("134", 1327.32)
    c_potomok = rel("134", 1328.6)
    c_putin = rel("134", 1330.59)
    c_nichego = rel("134", 1332.6)
    img = C.kb(dark_bg(seed=123, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("В ДРУГОЙ ВЕРСИИ", C.seg(t, c_drug, c_drug + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_drug, c_drug + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("2014", C.seg(t, c_2014, c_2014 + 0.4))]
    kr = C.seg(t, c_razv, c_razv + 0.4)
    if kr > 0:
        lays.append(word("РАЗВИЛКА", kr, H * 0.28, 72, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=20))
    lays.append(fork(C.seg(t, c_esli, c_esli + 0.5), C.seg(t, c_narod, c_narod + 0.5), 0.0, "ЕСЛИ НЕ СЛУЧИТСЯ 40-ДНЕВНОЙ ВОЙНЫ", "НАРОД ВЫБЕРЕТ", "", cx=W * 0.46, cy=H * 0.56))
    kp = C.seg(t, c_potomok, c_potomok + 0.6)
    if kp > 0:
        tex = V.portret(_foto("chingis_a"), 300, 380, ["Чингисхан", "портрет, альбом Юань"], bw=False, cy_crop=0.1)
        lays.append(V.portret_layer(tex, W * 0.86, H * 0.52, kp, ang=3.0, rise=70))
        lays.append(word("ПОТОМКА ЧИНГИСХАНА", kp, H * 0.56 - 130 + 60, 48, "head", C.WHITE, 0.06, x=W * 0.46 + 290, anchor="ls", rise=16, maxw=W * 0.3))
    for i, (txt, c) in enumerate((("О ПУТИНЕ", c_putin), ("О ПРЕЕМНИКЕ", c_putin + 0.6))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            x = W * (0.30 + 0.2 * i)
            lays.append(word(txt, k, H - 120, 48, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=14))
            lays.append(red_line(C.seg(t, c + 0.2, c + 0.5), x - 130, x + 130, H - 136, 6))
    kn = C.seg(t, c_nichego, c_nichego + 0.45)
    if kn > 0:
        lays.append(word("НИЧЕГО НЕТ", kn, H - 120, 64, "head", C.WHITE, 0.1, x=W * 0.78, anchor="ms", rise=16))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_potomok, 0.08, 0.25) if t >= c_potomok else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 135 · второй — тувинский шаман Кара-оол Допчун-оол · март 2022 · Daily Storm · цифра пять ═════════════════════════
@scene("135")
def s135(t, dur):
    c_vtor = rel("135", 1333.86)
    c_tuv = rel("135", 1334.6)
    c_kara = rel("135", 1335.5)
    c_mart = rel("135", 1337.31)
    c_ds = rel("135", 1338.60)
    c_cifra = rel("135", 1340.8)
    c_5 = rel("135", 1341.8)
    img = map_bg(t, dur, "Кызыл", dark=0.45, zoom=0.05, route=False)
    lays = [label("ВТОРОЙ", C.seg(t, c_vtor, c_vtor + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vtor, c_vtor + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            silhouette(C.seg(t, c_tuv, c_tuv + 0.5), W * 0.22, H * 0.58, 420, q=False),
            K.city_layer(["Кызыл"], C.seg(t, c_tuv, c_tuv + 0.6), okno=RUS, px=28, side={"Кызыл": "r"})]
    kk = C.seg(t, c_kara, c_kara + 0.5)
    if kk > 0:
        lays.append(word("КАРА-ООЛ ДОПЧУН-ООЛ", kk, H * 0.30, 72, "head", C.WHITE, 0.08, x=W * 0.62, anchor="ms", rise=20, maxw=W * 0.6))
        lays.append(label("ТУВИНСКИЙ ШАМАН", C.clamp(kk * 2), H * 0.30 + 50, 32, C.GREY_L, x=W * 0.62, anchor="ms", track=0.4))
    km = C.seg(t, c_mart, c_mart + 0.4)
    if km > 0:
        lays.append(K.date_tag("МАРТ 2022", km))
    lays += card_in("dailystorm_karaool", t, c_ds, W * 0.66, H * 0.62, scale=0.46, side=1)
    kc = C.seg(t, c_cifra, c_cifra + 0.4)
    if kc > 0:
        lays.append(label("ОН УВИДЕЛ ЦИФРУ", kc, H - 190, 32, C.GREY_L, x=W * 0.22, anchor="ms", track=0.4))
    k5 = C.seg(t, c_5, c_5 + 0.6)
    if k5 > 0:
        lays.append(fx.flip_number(["3", "4", "5"], k5, W * 0.22, H - 90, px=180, color=C.RED))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_5 - 0.5, 0.08, 0.3) if t >= c_5 + 0.5 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 136 · пять месяцев, если не вступят · пять лет, если вступят · год не назвал ═════════════════════════
@scene("136")
def s136(t, dur):
    c_mes = rel("136", 1342.62)
    c_esli = rel("136", 1343.74)
    c_let = rel("136", 1346.66)
    c_vst = rel("136", 1347.46)
    c_god = rel("136", 1348.5)
    img = C.kb(dark_bg(seed=125, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [C.text_layer(["5"], "head", 300, C.RED, W * 0.20, H * 0.56 + 100, "ms", 0.0, a=1.0),
            fork(C.seg(t, c_mes, c_mes + 0.4), C.seg(t, c_mes, c_mes + 0.6), C.seg(t, c_let, c_let + 0.6), "", "5 МЕСЯЦЕВ", "5 ЛЕТ", cx=W * 0.40, cy=H * 0.56)]
    ke = C.seg(t, c_esli, c_esli + 0.5)
    if ke > 0:
        lays.append(label("ЕСЛИ ЕС И НАТО НЕ ВСТУПЯТ В ВОЙНУ", ke, H * 0.56 - 150 - 60, 28, C.GREY_L, x=W * 0.40 + 290, anchor="ls", track=0.3))
    kv = C.seg(t, c_vst, c_vst + 0.5)
    if kv > 0:
        lays.append(label("ЕСЛИ ВСТУПЯТ", kv, H * 0.56 + 150 + 60, 28, C.GREY_L, x=W * 0.40 + 290, anchor="ls", track=0.3))
    kg = C.seg(t, c_god, c_god + 0.45)
    if kg > 0:
        lays.append(word("ГОД ОН НЕ НАЗВАЛ", kg, H - 90, 72, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_let, 0.08, 0.25) if t >= c_let else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 137 · через полтора месяца — газета «Труд» · не второе предсказание, а та же цепочка · развилка с условием, а не дата ═════════════════════════
@scene("137")
def s137(t, dur):
    c_cherez = rel("137", 1350.27)
    c_trud = rel("137", 1353.07)
    c_ne = rel("137", 1353.79)
    c_cep = rel("137", 1355.46)
    c_razv = rel("137", 1357.79)
    c_nedata = rel("137", 1358.59)
    img = C.kb(dark_bg(seed=127, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ЧЕРЕЗ ПОЛТОРА МЕСЯЦА", C.seg(t, c_cherez, c_cherez + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_cherez, c_cherez + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.card_layer(V.page_card("dailystorm_karaool"), W * 0.28, H * 0.52, scale=0.42, tilt=0.0, rot=-2.0, a=1.0)]
    lays += card_in("trud_2022", t, c_trud - 0.5, W * 0.72, H * 0.52, scale=0.42, side=1)
    kc = C.seg(t, c_trud - 0.3, c_trud + 0.3)
    if kc > 0:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        x = W * 0.28 + 280
        xe = x + (W * 0.72 - 280 - x) * C.out_cubic(kc)
        while x < xe:
            d.line([(x * SS, H * 0.52 * SS), ((x + 18) * SS, H * 0.52 * SS)], fill=C.RED + (255,), width=4 * SS)
            x += 30
        lays.append(C.done(lay))
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(word("НЕ ВТОРОЕ ПРЕДСКАЗАНИЕ", kn, H * 0.26, 56, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=16))
        lays.append(red_line(C.seg(t, c_ne + 0.2, c_ne + 0.5), W * 0.5 - 330, W * 0.5 + 330, H * 0.26 - 20, 6))
    kcep = C.seg(t, c_cep, c_cep + 0.45)
    if kcep > 0:
        lays.append(word("ТА ЖЕ ЦЕПОЧКА", kcep, H * 0.26 + 90, 80, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=20))
    kr = C.seg(t, c_razv, c_razv + 0.4)
    if kr > 0:
        lays.append(word("РАЗВИЛКА С УСЛОВИЕМ", kr, H - 150, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16))
    knd = C.seg(t, c_nedata, c_nedata + 0.4)
    if knd > 0:
        lays.append(word("А НЕ ДАТА", knd, H - 70, 80, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=20))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_cep, 0.08, 0.25) if t >= c_cep else out, t, dur, fi=0.0, fo=1.0, grain_k=0.035, vig=0.3)

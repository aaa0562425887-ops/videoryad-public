#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — блок 11 «Итоговая таблица и вопрос зрителю», сцены 165–169 (голос 1681,0–1739,8 с ≈ 0:59)
+ сцена 170 — титры источников (30 с, без голоса; из REESTR-FOTO.tsv, списка клипов и карточек изданий).

Новые приёмы (на полку после приёмки):
* ИТОГОВАЯ ТАБЛИЦА — строки героев набираются по ходу речи, в каждой — дата и метки источников; последняя строка «2027 — НИКТО».
* ТИТРЫ ИСТОЧНИКОВ — бегущий список фото (файл · автор · лицензия), клипов и публикаций; его решение 09.12: источники — в конец.
"""
import csv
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
from scenes import rel, badge, rings_at, fyf_frame, fyf_bg, paper_card, video_card, foto_bg, silhouette, _foto, CAP_FYF
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol
from scenes4 import kz_card
from scenes7 import sv_card
from scenes9 import term_bar

SCENES = {}
HERE = os.path.dirname(os.path.abspath(__file__))


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


# ─────────────────────────── итоговая таблица ───────────────────────────
ROWS = [("ГАБЫШЕВ", "2028", ["titry", "pereskaz", "pereskaz"], "титры · записка · письмо"),
        ("КАЖЕТТА", "2028–2030 · март 2029", ["sam"], "36 месяцев — наш расчёт"),
        ("САВЕЙ", "2030", ["pereskaz"], "со слов помощника"),
        ("ЖЕНЩИНА ВО ГЛАВЕ", "—", [], "без имени и без года"),
        ("РАСПАД", "в титрах", ["titry"], ""),
        ("ОБЪЕДИНЕНИЕ", "у Кажетты", ["sam"], ""),
        ("2027 С ПУТИНЫМ", "НИКТО", [], "")]
ROW_Y0, ROW_H = 270, 104


def itog_table(ks, k_head=1.0, stamps=None):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    xl, xm, xr = SAFE_X, W * 0.42, W * 0.70
    A = lambda a: int(255 * C.clamp(a))
    if k_head > 0:
        a = A(k_head)
        for x, txt, anc in ((xl, "КТО", "ls"), (xm, "ДАТА", "ls"), (xr, "ИСТОЧНИК", "ls")):
            C.tracked(d, x * s, (ROW_Y0 - 44) * s, txt, C.font("head_l", 28 * s), C.GREY_L + (a,), 0.36, anc)
        d.rectangle([xl * s, (ROW_Y0 - 30) * s, (xl + (W - 2 * SAFE_X) * C.out_cubic(k_head)) * s, (ROW_Y0 - 27) * s], fill=C.RED + (a,))
    lays = []
    for i, (who, date, kinds, note) in enumerate(ROWS):
        k = ks[i] if i < len(ks) else 0.0
        if k <= 0:
            continue
        a = A(k)
        kk = C.out_cubic(k)
        y = ROW_Y0 + i * ROW_H + 56
        dx = (1 - kk) * 60
        last = i == len(ROWS) - 1
        C.tracked(d, (xl + dx) * s, y * s, who, C.font("head", 40 * s), (C.RED if last else C.WHITE) + (a,), 0.08, "ls")
        px = fit_px(date, "head", 44, xr - xm - 30)
        C.tracked(d, (xm + dx) * s, y * s, date, C.font("head", px * s), (C.RED if last else C.WHITE) + (a,), 0.06, "ls")
        if note:
            C.tracked(d, (xr + 10 + len(kinds) * 150 + dx) * s if kinds else (xr + dx) * s, y * s, note.upper(), C.font("head_l", 22 * s), C.GREY_L + (a,), 0.25, "ls")
        d.rectangle([xl * s, (y + 30) * s, (W - SAFE_X) * s, (y + 31) * s], fill=C.GREY3 + (a,))
        for j, kind in enumerate(kinds):
            lays.append(badge(kind, k, xr + 60 + j * 150, y - 14, px=16, scale=0.85))
    out = C.done(lay)
    return C.over(C.layer(), out, *lays)


def rows_k(sid, t, times):
    return [C.seg(t, rel(sid, v), rel(sid, v) + 0.5) if v else 0.0 for v in times]


# ═════════════════════════ 165 · сведём всё в одну таблицу · Габышев — 2028: титры, записка, письмо ═════════════════════════
@scene("165")
def s165(t, dur):
    c_posl = rel("165", 1681.13)
    c_tabl = rel("165", 1682.3)
    c_gab = rel("165", 1683.63)
    c_ist = rel("165", 1686.81)
    c_pis = rel("165", 1689.77)
    img = C.kb(dark_bg(seed=165, tone=(24, 23, 26)), t / max(0.5, dur), 0.02, 0.5, 0.5)
    lays = [label("И ПОСЛЕДНЕЕ — СВЕДЁМ ВСЁ В ОДНУ ТАБЛИЦУ", C.seg(t, c_posl, c_posl + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_posl, c_posl + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            itog_table(rows_k("165", t, [1683.63, 0, 0, 0, 0, 0, 0]), k_head=C.seg(t, c_tabl, c_tabl + 0.6))]
    ki = C.seg(t, c_ist, c_ist + 0.4)
    if ki > 0:
        lays.append(label("ТИТРЫ РОЛИКА · ЗАПИСКА БЕЗ ДАТЫ · ПЕРЕСКАЗ ПИСЬМА", ki, H - 150, 30, C.GREY_L, track=0.35))
    kp = C.seg(t, c_pis, c_pis + 0.45)
    if kp > 0:
        lays.append(word("КОТОРОГО НИКТО НЕ ПОКАЗАЛ", kp, H - 80, 52, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=14))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_gab, 0.08, 0.2) if t >= c_gab else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 166 · Кажетта — 2028–2030 и 36 месяцев (март 2029, наш расчёт) · Савей — 2030, со слов помощника ═════════════════════════
@scene("166")
def s166(t, dur):
    c_kazh = rel("166", 1692.32)
    c_36 = rel("166", 1695.85)
    c_raschet = rel("166", 1696.8)
    c_sav = rel("166", 1700.56)
    img = C.kb(dark_bg(seed=165, tone=(24, 23, 26)), (t + 11) / max(0.5, dur + 11), 0.02, 0.5, 0.5)
    lays = [itog_table([1.0] + rows_k("166", t, [1692.32, 1700.56, 0, 0, 0, 0]))]
    kr = C.seg(t, c_raschet, c_raschet + 0.5)
    if kr > 0:
        lays.append(shtamp("НАШ РАСЧЁТ", kr, W * 0.60, ROW_Y0 + ROW_H + 30, angle=-6.0, px=30))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_kazh, c_sav):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.2)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 167 · женщина — без имени и года · распад — в титрах · объединение — у Кажетты · 2027 с Путиным не связал никто ═════════════════════════
@scene("167")
def s167(t, dur):
    c_zhen = rel("167", 1704.65)
    c_rasp = rel("167", 1707.53)
    c_ob = rel("167", 1709.85)
    c_27 = rel("167", 1712.81)
    c_nikto = rel("167", 1714.6)
    img = C.kb(dark_bg(seed=165, tone=(24, 23, 26)), (t + 23) / max(0.5, dur + 23), 0.02, 0.5, 0.5)
    lays = [itog_table([1.0, 1.0, 1.0] + rows_k("167", t, [1704.65, 1707.53, 1709.85, 1714.6]))]
    kn = C.seg(t, c_nikto, c_nikto + 0.5)
    if kn > 0:
        lays.append(red_line(kn, SAFE_X, W - SAFE_X, ROW_Y0 + 6 * ROW_H + 90, 6))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_zhen, c_rasp, c_ob, c_nikto):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 168 · о 27-м прямо — только Цыбиков, и о другом: миссия России · ни власти, ни сроков ═════════════════════════
@scene("168")
def s168(t, dur):
    c_osam = rel("168", 1716.01)
    c_cyb = rel("168", 1717.29)
    c_drug = rel("168", 1718.5)
    c_mp = rel("168", 1720.01)
    c_spas = rel("168", 1721.6)
    c_sohr = rel("168", 1723.53)
    c_ni = rel("168", 1726.25)
    c_srok = rel("168", 1727.13)
    img = C.kb(dark_bg(seed=168, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("О САМОМ 2027 ПРЯМО ГОВОРИТ ТОЛЬКО", C.seg(t, c_osam, c_osam + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_osam, c_osam + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            silhouette(C.seg(t, c_cyb, c_cyb + 0.5), W * 0.20, H * 0.58, 400, q=False)]
    kc = C.seg(t, c_cyb, c_cyb + 0.5)
    if kc > 0:
        lays.append(word("АРТУР ЦЫБИКОВ", kc, 215 + 60, 64, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18))
    kd = C.seg(t, c_drug, c_drug + 0.4)
    if kd > 0:
        lays.append(label("И ГОВОРИТ О ДРУГОМ", kd, 215 + 110, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    lays += card_in("mospravda_2026", t, c_mp - 0.3, W * 0.74, H * 0.40, scale=0.40, side=1)
    x0 = W * 0.40
    for i, (txt, c) in enumerate((("МИССИЯ РОССИИ —", c_mp + 0.5), ("СПАСЕНИЕ ЧЕЛОВЕЧЕСТВА,", c_spas), ("СОХРАНЕНИЕ САМОЙ ЖИЗНИ НА ЗЕМЛЕ", c_sohr))):
        k = C.seg(t, c, c + 1.0)
        if k > 0:
            p = fit_px(txt, "head", 48 if i else 40, W - SAFE_X - x0 - 20, 0.04)
            lays.append(fx.typed(txt, k, "head", p, C.WHITE if i else C.GREY_L, x0, H * 0.58 + i * 80, 0.04, k < 1, t))
    for i, (txt, c) in enumerate((("НИ ВЛАСТИ", c_ni), ("НИ СРОКОВ", c_srok))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            x = W * (0.56 + 0.22 * i)
            lays.append(word(txt, k, H - 80, 52, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=14))
            lays.append(red_line(C.seg(t, c + 0.2, c + 0.5), x - 140, x + 140, H - 98, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 169 · срок Путина — до мая 2030 · шаманы назвали 28-й и 30-й · а каким, по-вашему, станет 2027? ═════════════════════════
@scene("169")
def s169(t, dur):
    c_srok = rel("169", 1729.53)
    c_do30 = rel("169", 1731.5)
    c_sham = rel("169", 1733.13)
    c_28 = rel("169", 1734.3)
    c_30 = rel("169", 1735.3)
    c_kakim = rel("169", 1736.50)
    c_27 = rel("169", 1737.6)
    img = C.kb(dark_bg(seed=169, tone=(24, 23, 26)), t / max(0.5, dur), 0.02, 0.5, 0.5)
    lays = [term_bar(C.seg(t, c_srok, c_srok + 1.2), y=H * 0.30, k_now=C.seg(t, c_srok + 1.0, c_srok + 1.4), k_27=C.seg(t, c_27, c_27 + 0.6))]
    ks = C.seg(t, c_srok, c_srok + 0.4)
    if ks > 0:
        lays.append(label("СРОК ПУТИНА ПО КАЛЕНДАРЮ", ks, 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3))
        lays.append(red_line(ks, SAFE_X, SAFE_X + 90, 168, 3))
    kd = C.seg(t, c_do30, c_do30 + 0.4)
    if kd > 0:
        lays.append(label("ДО МАЯ 2030", kd, H * 0.30 - 60, 34, C.WHITE, x=W - SAFE_X - 80, anchor="rs", track=0.4))
    ksh = C.seg(t, c_sham, c_sham + 0.4)
    if ksh > 0:
        lays.append(label("ШАМАНЫ НАЗВАЛИ", ksh, H * 0.56, 34, C.GREY_L, track=0.45))
    for i, (yr, c) in enumerate((("2028", c_28), ("2030", c_30))):
        k = C.seg(t, c, c + 0.5)
        if k > 0:
            lays.append(word(yr, k, H * 0.56 + 130, 120, "head", C.RED, 0.04, x=W * (0.36 + 0.28 * i), anchor="ms", rise=26))
    kk = C.seg(t, c_kakim, c_kakim + 0.5)
    if kk > 0:
        lays.append(word("А КАКИМ, ПО-ВАШЕМУ, СТАНЕТ ДЛЯ РОССИИ", kk, H - 150, 44, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=14, maxw=W * 0.9))
    k27 = C.seg(t, c_27, c_27 + 0.8)
    if k27 > 0:
        lays.append(V.cifry(k27, t, px=300, text="2027", glow=1.0 if k27 >= 1 else 0.5 * k27))
        lays.append(C.text_layer(["?"], "head", 220, C.RED, W * 0.5 + 420, H * 0.5 + 90, "ms", 0.0, a=C.seg(t, c_27 + 0.6, c_27 + 0.9)))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_27, 0.08, 0.35) if t >= c_27 else out, t, dur, fi=0.0, fo=1.2, grain_k=0.03, vig=0.3)


# ═════════════════════════ 170 · ТИТРЫ ИСТОЧНИКОВ (30 с, без голоса) ═════════════════════════
def _credits_lines():
    lines = [("ШАМАНЫ О ПУТИНЕ", "head", 64, C.WHITE), ("", "serif", 20, C.WHITE),
             ("ГОЛОС — ПЛАНЕТА", "head_l", 30, C.GREY_L), ("ТЕКСТ, РИСУНКИ, КАРТЫ И МОНТАЖ — КОДОМ", "head_l", 30, C.GREY_L), ("", "serif", 20, C.WHITE),
             ("ВИДЕО", "head", 40, C.WHITE),
             ("Ролик с титрами «Предсказание шамана» — публикация фонда «Свободная Якутия», октябрь 2026", "serif", 28, C.GREY_L),
             ("Кажетта Ахметжанова — подкаст Димова (2024, 2025), «Тотальный дзен» (2023, 2025), эфир Ксении Новы (2026)", "serif", 28, C.GREY_L),
             ("Савей — ТВ-3, «Ойуны южной Сибири»", "serif", 28, C.GREY_L), ("", "serif", 20, C.WHITE),
             ("ФОТОГРАФИИ — ВИКИСКЛАД", "head", 40, C.WHITE)]
    p = os.path.join(HERE, "archiv", "REESTR-FOTO.tsv")
    seen = set()
    if os.path.exists(p):
        for row in csv.reader(open(p, encoding="utf-8"), delimiter="\t"):
            if len(row) < 5 or row[0].startswith("файл") or "НЕ НАЙДЕНО" in row[0] or "_otlozheno" in row[0]:
                continue
            name = row[1].replace("File:", "").rsplit(".", 1)[0]
            if name in seen:
                continue
            seen.add(name)
            lines.append(("%s — %s · %s" % (name[:60], row[4][:40], row[3]), "serif", 26, C.GREY_L))
    lines += [("", "serif", 20, C.WHITE), ("ПУБЛИКАЦИИ", "head", 40, C.WHITE)]
    pubs = []
    for key, (_, outlet, date, head, _) in V.SHOTS.items():
        if key in ("vt", "unilad", "newsner", "skyhistory"):
            continue
        pubs.append("%s%s — %s" % (outlet, (" · " + date) if date else "", head[:70]))
    for pb in sorted(set(pubs)):
        lines.append((pb, "serif", 26, C.GREY_L))
    lines += [("", "serif", 20, C.WHITE), ("Карты условные. Метки СКАЗАЛ САМ · НАПИСАНО В ТИТРАХ · ПЕРЕСКАЗАЛ ДРУГОЙ — наши.", "serif", 26, C.GREY)]
    return lines


_cred = {}


def credits_image():
    if "im" in _cred:
        return _cred["im"]
    lines = _credits_lines()
    s = 2
    lead = 1.5
    total_h = int(sum(px * lead for _, _, px, _ in lines) + 200)
    im = Image.new("RGBA", (W * s, total_h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 60
    for txt, kind, px, col in lines:
        if txt:
            f = C.font(kind, px * s)
            maxw = (W - 2 * SAFE_X) * s
            while d.textlength(txt, font=f) > maxw and px > 14:
                px -= 1
                f = C.font(kind, px * s)
            d.text(((W / 2) * s, y * s), txt, font=f, fill=col + (255,), anchor="ms")
        y += px * lead
    _cred["im"] = im.resize((W, total_h), Image.LANCZOS)
    return _cred["im"]


@scene("170")
def s170(t, dur):
    img = C.kb(dark_bg(seed=170, tone=(14, 14, 17)), t / max(0.5, dur), 0.0, 0.5, 0.5)
    cred = credits_image()
    total = cred.size[1]
    k = C.clamp(t / max(1.0, dur - 2.0))
    y_off = int(H - (total + H) * k)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if y_off >= 0:
        lay.alpha_composite(cred.crop((0, 0, W, max(1, min(total, H - y_off)))), (0, y_off))
    else:
        lay.alpha_composite(cred.crop((0, -y_off, W, min(total, -y_off + H))), (0, 0))
    out = C.over(img, lay).convert("RGB")
    return C.finish(out, t, dur, fi=0.8, fo=1.5, grain_k=0.03, vig=0.3)

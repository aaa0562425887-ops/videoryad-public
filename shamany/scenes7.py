#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — блок 7 «Савей и газета 2013 года», сцены 114–130 + вставка 123b его голоса
(голос 1085,2–1287,3 с ≈ 3:22 + 8 с).

Новые приёмы (на полку после приёмки):
* ЦЕПОЧКА ПЕРЕСКАЗА — инопланетяне(?) → Савей → помощник → газета: силуэты и карточка, связанные пунктиром.
* РАЗБОР ПО СЛОВАМ — одно предложение газеты на бумаге, вопрос → подсвеченное слово-ответ.
* ПОИСК ПО ВЫПУСКУ — шкала 47 минут бежит, рядом счётчики слов «ПУТИН · РЕВОЛЮЦИЯ · 2030» стоят на нуле.
* ЗВУК ≠ ТИТР — осциллограмма реплики против строки субтитра передачи.
* ТРИ ГЕРОЯ — ТРИ ДАТЫ — три отпечатка с датами над ними.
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
from scenes import rel, badge, rings_at, phone_layer, fyf_frame, fyf_bg, paper_card, video_card, foto_bg, silhouette, _foto, map_bg, RUS, SAVEY, CAP_SAVEY
from scenes2 import card_in, shtamp, seam_split, pick
from scenes3 import pcard, stol, text_sheet
from scenes4 import KZ, kz_card

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


V.SHOTS.update({
    "planeta_2015": ("shot_planeta_2015.png", "2PLANETA", "25 ноября 2015", "Пророчества современных шаманов", "Слова о войне и беженцах приписаны Савею через два года после его смерти."),
    "sakhalife_2023": ("shot_sakhalife_2023.png", "SAKHALIFE", "2023", "Якутский шаман Савей: что из предсказанного десять лет назад уже сбылось", "Вариант: «в соседней стране»."),
})

K.CITIES.update({"Иенгра": (121.75, 56.85), "Нерюнгри": (124.72, 56.66)})
SAVEY_CAP = ["Савей (Семён Васильев)", "эвенкийский шаман"]


def sv_frame(tt, src=0.0, size=(640, 400)):
    return V.vid("savey" + str(size), SAVEY, src, size=size).at(tt)


def sv_card(tt, src, w, h, lines=None):
    return video_card(sv_frame(tt, src, (w, h - 60)), w, h, lines or SAVEY_CAP)


def newspaper_card(w=640, h=460):
    """«Индустрия Севера», 15 ноября 2013, с. 13 — типографская газета (скана у нас нет)"""
    key = ("gazeta13", w, h)
    if key in V._sh:
        return V._sh[key]
    s = 2
    im = C.paper(w * s, h * s, seed=33, tone=(226, 220, 204), dark=0.0).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w * s - 1, h * s - 1], outline=(150, 140, 120, 255), width=2 * s)
    d.rectangle([24 * s, 24 * s, (w - 24) * s, 30 * s], fill=(40, 38, 36, 255))
    C.tracked(d, (w / 2) * s, 92 * s, "ИНДУСТРИЯ СЕВЕРА", C.font("black", 46 * s), (32, 30, 28, 255), 0.06, "ms")
    C.tracked(d, (w / 2) * s, 124 * s, "15 НОЯБРЯ 2013 · № · С. 13", C.font("head_l", 20 * s), (90, 84, 78, 255), 0.3, "ms")
    d.rectangle([24 * s, 140 * s, (w - 24) * s, 142 * s], fill=(120, 112, 100, 255))
    y = 190 * s
    for ln in ("статья Альбины Киян", "разговор с Анатолием Алексеевым,", "этнографом и помощником шамана"):
        d.text((40 * s, y), ln, font=C.font("serif", 26 * s), fill=(60, 56, 52, 255))
        y += 36 * s
    rng = np.random.default_rng(3)
    for _ in range(5):
        lw = rng.uniform(0.5, 0.95) * (w - 80) * s
        d.rectangle([40 * s, y, 40 * s + lw, y + 10 * s], fill=(150, 144, 136, 255))
        y += 24 * s
    out = im.resize((w, h), Image.LANCZOS)
    V._sh[key] = out
    return out


# ─────────────────────────── поиск по выпуску: шкала 47 минут и счётчики ───────────────────────────
def search_ruler(k, words, y=H * 0.80, x0=SAFE_X, x1=W - SAFE_X, total=47):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.clamp(k)
    d.line([(x0 * s, y * s), (x1 * s, y * s)], fill=C.GREY2 + (255,), width=2 * s)
    f = C.font("head_r", 22 * s)
    for m in range(0, total + 1, 5):
        x = x0 + (x1 - x0) * m / total
        d.line([(x * s, (y - 12) * s), (x * s, y * s)], fill=C.GREY + (255,), width=1 * s)
        C.tracked(d, x * s, (y + 30) * s, "%d" % m, f, C.GREY + (255,), 0.04, "ms")
    xs = x0 + (x1 - x0) * kk
    d.line([(x0 * s, (y - 3) * s), (xs * s, (y - 3) * s)], fill=C.RED + (255,), width=6 * s)
    d.rectangle([(xs - 3) * s, (y - 34) * s, (xs + 3) * s, (y + 10) * s], fill=C.WHITE + (255,))
    C.tracked(d, (x1) * s, (y - 40) * s, "%d:%02d / 47:00" % (int(kk * total), int((kk * total * 60) % 60)), C.font("head_r", 30 * s), C.WHITE + (255,), 0.04, "rs")
    out = C.done(lay)
    lays = [out]
    for i, (w_, n) in enumerate(words):
        x = SAFE_X + 60 + i * 560
        lays.append(C.text_layer([w_], "head", 44, C.WHITE, x, H * 0.62, "ls", 0.08, a=1.0, halo=0.6))
        lays.append(C.text_layer(["%d" % n], "head", 96, C.RED if n == 0 else C.WHITE, x + 380, H * 0.62 + 10, "ls", 0.04, a=1.0, halo=0.6))
    return C.over(C.layer(), *lays)


# ═════════════════════════ 114 · та самая газета · третья дата · третий герой — Савей ═════════════════════════
@scene("114")
def s114(t, dur):
    c_gaz = rel("114", 1085.3)
    c_data = rel("114", 1087.6)
    c_geroy = rel("114", 1088.9)
    c_savey = rel("114", 1089.88)
    c_otkr = rel("114", 1091.5)
    lx, _ = fx.lampa_pos(t, W * 0.5, 240.0, 3.6)
    img = stol(t, dur, lx, dark=0.1, zoom=0.04)
    kk = C.out_cubic(C.seg(t, c_otkr, c_otkr + 0.8))
    cgz = pcard("z2013", 420, 480, ["газета"], big="2013", seed=14)
    lays = [label("А ТЕПЕРЬ — ТА САМАЯ ГАЗЕТА", C.seg(t, c_gaz, c_gaz + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_gaz, c_gaz + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(cgz, C.lerp(W * 0.5, W * 0.72, kk), H * 0.56, C.seg(t, 0.0, 0.5), ang=3.0 * (1 - kk), rise=60, a=1 - 0.5 * kk)]
    kd = C.seg(t, c_data, c_data + 0.4)
    if kd > 0:
        lays.append(word("В НЕЙ СТОИТ ТРЕТЬЯ ДАТА", kd, H * 0.26, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    kg = C.seg(t, c_geroy, c_geroy + 0.4)
    if kg > 0:
        lays.append(label("ТРЕТИЙ ГЕРОЙ", kg, H * 0.56 - 300, 32, C.GREY_L, x=W * 0.26, anchor="ms", track=0.4))
    ks = C.seg(t, c_savey, c_savey + 0.6)
    if ks > 0:
        lays.append(V.portret_layer(sv_card(t, 5.0 + t, 460, 440), W * 0.26, H * 0.58, ks, ang=-2.0, rise=70))
        lays.append(word("САВЕЙ", ks, H * 0.58 + 300, 72, "head", C.WHITE, 0.1, x=W * 0.26, anchor="ms", rise=18))
    if kk > 0:
        lays.append(word("ОТКРОЕМ ГАЗЕТУ 2013 ГОДА", C.clamp(kk * 2), H - 100, 56, "head", C.WHITE, 0.08, x=W * 0.62, anchor="ms", rise=18, maxw=W * 0.5))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_savey, 0.08, 0.3) if t >= c_savey else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 115 · Семён Васильев · Иенгра, юг Якутии · этнографы · фильмы · голос 1993 · умер в 2013 ═════════════════════════
@scene("115")
def s115(t, dur):
    c_eto = rel("115", 1095.35)
    c_even = rel("115", 1096.72)
    c_iengra = rel("115", 1098.0)
    c_etn = rel("115", 1100.08)
    c_film = rel("115", 1101.70)
    c_golos = rel("115", 1103.17)
    c_93 = rel("115", 1104.9)
    c_umer = rel("115", 1105.92)
    img = map_bg(t, dur, "Иенгра", dark=0.4, zoom=0.05, route=False)
    lays = [V.portret_layer(sv_card(t, 12.0 + t, 520, 460), W * 0.22, H * 0.56, 1.0, ang=-2.0, rise=0),
            word("СЕМЁН ВАСИЛЬЕВ", C.seg(t, c_eto, c_eto + 0.45), H * 0.30, 72, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=20),
            label("ЭВЕНКИЙСКИЙ ШАМАН ИЗ СЕЛА ИЕНГРА, ЮГ ЯКУТИИ", C.seg(t, c_even, c_even + 0.4), H * 0.30 + 50, 30, C.GREY_L, x=W * 0.64, anchor="ms", track=0.3)]
    ki = C.seg(t, c_iengra, c_iengra + 0.6)
    if ki > 0:
        lays.append(K.city_layer(["Иенгра", "Якутск"], ki, okno=RUS, px=28, side={"Иенгра": "r", "Якутск": "r"}))
    for i, (txt, c) in enumerate((("К НЕМУ ЕЗДИЛИ ЭТНОГРАФЫ", c_etn), ("О НЁМ СНИМАЛИ ФИЛЬМЫ", c_film), ("ГОЛОС ЗАПИСАЛИ В 1993", c_golos))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            lays.append(word(txt, k, H * 0.50 + i * 70, 44, "head", C.WHITE, 0.08, x=W * 0.46, anchor="ls", rise=14, maxw=W * 0.5))
    ku = C.seg(t, c_umer, c_umer + 0.5)
    if ku > 0:
        lays.append(word("УМЕР В 2013", ku, H - 100, 80, "head", C.GREY_L, 0.08, x=W * 0.64, anchor="ms", rise=20))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_umer, 0.08, 0.2) if t >= c_umer else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 116 · 15 ноября 2013 · «Индустрия Севера» · Киян говорит с Алексеевым ═════════════════════════
@scene("116")
def s116(t, dur):
    c_itak = rel("116", 1108.54)
    c_15 = rel("116", 1109.76)
    c_ind = rel("116", 1112.39)
    c_kiyan = rel("116", 1113.78)
    c_alek = rel("116", 1115.6)
    c_etn = rel("116", 1117.90)
    lx, _ = fx.lampa_pos(t, W * 0.42, 160.0, 4.0)
    img = stol(t, dur, lx, dark=0.1, zoom=0.03)
    kn = C.seg(t, c_ind - 0.4, c_ind + 0.3)
    lays = [label("ИТАК, ГАЗЕТА", C.seg(t, c_itak, c_itak + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_itak, c_itak + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("15 НОЯБРЯ 2013", C.seg(t, c_15, c_15 + 0.4)),
            V.portret_layer(newspaper_card(), W * 0.32, H * 0.58, kn, ang=-2.0, rise=80)]
    kk = C.seg(t, c_kiyan, c_kiyan + 0.5)
    if kk > 0:
        lays.append(silhouette(kk, W * 0.64, H * 0.60, 360, q=False))
        lays.append(label("АЛЬБИНА КИЯН · ЖУРНАЛИСТКА", C.clamp(kk * 2), H * 0.60 + 220, 26, C.GREY_L, x=W * 0.64, anchor="ms", track=0.3))
    ka = C.seg(t, c_alek, c_alek + 0.5)
    if ka > 0:
        lays.append(silhouette(ka, W * 0.86, H * 0.60, 360, q=False))
        lays.append(label("АНАТОЛИЙ АЛЕКСЕЕВ", C.clamp(ka * 2), H * 0.60 + 220, 26, C.WHITE, x=W * 0.86, anchor="ms", track=0.3))
        lays.append(red_line(C.seg(t, c_alek + 0.2, c_alek + 0.6), W * 0.64 + 60, W * 0.86 - 60, H * 0.56, 3))
    ke = C.seg(t, c_etn, c_etn + 0.4)
    if ke > 0:
        lays.append(label("ЭТНОГРАФ И ПОМОЩНИК ШАМАНА", ke, H * 0.60 + 256, 26, C.GREY_L, x=W * 0.86, anchor="ms", track=0.3))
        lays.append(badge("pereskaz", C.seg(t, c_etn + 0.3, c_etn + 0.8), W * 0.75, H * 0.30, px=34))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_ind, 0.08, 0.25) if t >= c_ind else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 117 · цепочка пересказа: инопланетяне → Савей → Алексеев → газета · «в России в 2030 году какая-то революция» ═════════════════════════
@scene("117")
def s117(t, dur):
    c_per = rel("117", 1121.04)
    c_budto = rel("117", 1122.6)
    c_inop = rel("117", 1123.76)
    c_pov = rel("117", 1125.5)
    c_rossiya = rel("117", 1126.80)
    c_2030 = rel("117", 1127.6)
    c_rev = rel("117", 1129.2)
    img = C.kb(dark_bg(seed=101, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    nodes = [("ИНОПЛАНЕТЯНЕ", c_inop, True), ("САВЕЙ", c_budto, False), ("АЛЕКСЕЕВ", c_per, False)]
    lays = [label("АЛЕКСЕЕВ ПЕРЕДАЁТ РАССКАЗ САВЕЯ", C.seg(t, c_per, c_per + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_per, c_per + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("pereskaz", C.seg(t, c_per + 0.3, c_per + 0.8), SAFE_X + 150, 215, px=30)]
    xs = [W * 0.14, W * 0.36, W * 0.58]
    for i, (name, c, q) in enumerate(nodes):
        k = C.seg(t, c, c + 0.5)
        if k > 0:
            lays.append(silhouette(k, xs[i], H * 0.58, 360, q=q))
            lays.append(label(name, C.clamp(k * 2), H * 0.58 + 220, 28, C.WHITE if not q else C.GREY_L, x=xs[i], anchor="ms", track=0.3))
    kg = C.seg(t, c_per + 0.3, c_per + 0.8)
    if kg > 0:
        lays.append(V.portret_layer(newspaper_card(380, 280), W * 0.82, H * 0.58, kg, ang=2.0, rise=50))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    for (xa, xb, k) in ((xs[0] + 90, xs[1] - 90, C.seg(t, c_inop + 0.3, c_inop + 0.8)), (xs[1] + 90, xs[2] - 90, C.seg(t, c_budto + 0.3, c_budto + 0.8)), (xs[2] + 90, W * 0.82 - 210, C.seg(t, c_per + 0.5, c_per + 1.0))):
        if k <= 0:
            continue
        x = xa
        xe = xa + (xb - xa) * C.out_cubic(k)
        while x < xe:
            d.line([(x * SS, H * 0.56 * SS), ((x + 16) * SS, H * 0.56 * SS)], fill=C.RED + (255,), width=4 * SS)
            x += 28
    lays.append(C.done(lay))
    kp = C.seg(t, c_pov, c_pov + 0.4)
    if kp > 0:
        lays.append(label("«ВРОДЕ БЫ ПОВЕДАЛИ»", kp, H * 0.30, 32, C.GREY_L, track=0.4))
    kr = C.seg(t, c_rossiya, c_rossiya + 0.45)
    if kr > 0:
        lays.append(word("В РОССИИ В 2030 ГОДУ", kr, H - 150, 60, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    krev = C.seg(t, c_rev, c_rev + 0.45)
    if krev > 0:
        lays.append(word("ПРОИЗОЙДЁТ КАКАЯ-ТО РЕВОЛЮЦИЯ", krev, H - 80, 60, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.9))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_2030, 0.08, 0.25) if t >= c_2030 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 118–119 · разбор по словам ═════════════════════════
SENT = "Тот будто бы общался с инопланетянами, и они вроде бы поведали: в России в 2030 году произойдёт какая-то революция."
QA = [("КТО ГОВОРИТ?", "НЕ САВЕЙ, А ПОМОЩНИК", 1134.96, 1135.65),
      ("ОТКУДА ЭТО ЗНАЕТ САВЕЙ?", "ПО РАССКАЗУ, ОТ ИНОПЛАНЕТЯН", 1136.56, 1139.26),
      ("НАСКОЛЬКО ТВЁРДО?", "«ВРОДЕ БЫ»", 1140.22, 1142.60),
      ("КАКАЯ РЕВОЛЮЦИЯ?", "«КАКАЯ-ТО»", 1145.38, 1146.45)]


def sentence_sheet(k_in, hl_words, cx=W * 0.5, cy=H * 0.30, w=1600, h=200):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.out_cubic(C.clamp(k_in))
    a = int(255 * C.clamp(k_in * 2))
    x0, y0 = cx - w / 2, cy - h / 2 + 30 * (1 - kk)
    d.rectangle([x0 * s, y0 * s, (x0 + w) * s, (y0 + h) * s], fill=(226, 220, 204, a), outline=(150, 140, 120, a), width=2 * s)
    f = C.font("serif", 40 * s)
    lines = C.wrap(SENT, "serif", 40, w - 80)
    y = y0 + 70
    for ln in lines:
        x = x0 + 40
        for wd in ln.split(" "):
            tw = d.textlength(wd + " ", font=f) / s
            key = wd.strip(",.:;«»").lower()
            hl = any(key.startswith(h_) for h_ in hl_words)
            if hl:
                d.rectangle([(x - 4) * s, (y - 36) * s, (x + tw - 8) * s, (y + 12) * s], fill=C.RED + (int(a * 0.85),))
            d.text((x * s, y * s), wd, font=f, fill=((245, 245, 245, a) if hl else (50, 46, 42, a)), anchor="ls")
            x += tw
        y += 56
    return C.done(lay)


def qa_scene(sid, idx_from, idx_to, extra_fn=None):
    def fn(t, dur):
        img = C.kb(dark_bg(seed=103, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
        hl = []
        lays = []
        y = H * 0.50
        for i in range(idx_from, idx_to):
            q, a, vq, va = QA[i]
            kq, ka = C.seg(t, rel(sid, vq), rel(sid, vq) + 0.4), C.seg(t, rel(sid, va), rel(sid, va) + 0.45)
            if ka > 0:
                hl += {0: ("помощ", "будто"), 1: ("инопланет", "расск"), 2: ("вроде",), 3: ("какая-то",)}[i]
            if kq > 0:
                lays.append(label(q, kq, y, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
            if ka > 0:
                lays.append(word(a, ka, y + 60, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=16, maxw=W * 0.9))
            y += 150
        lays.insert(0, sentence_sheet(C.seg(t, 0.0, 0.6) if sid == "118" else 1.0, hl))
        if extra_fn:
            lays += extra_fn(t, dur)
        out = C.over(img, *lays).convert("RGB")
        for i in range(idx_from, idx_to):
            c = rel(sid, QA[i][3])
            if c <= t < c + 0.08:
                out = flash(out, t - c, 0.08, 0.2)
        return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)
    return fn


def s118_extra(t, dur):
    c_odno = rel("118", 1132.24)
    c_razb = rel("118", 1133.8)
    return [label("ОДНО ПРЕДЛОЖЕНИЕ НА 13-Й СТРАНИЦЕ", C.seg(t, c_odno, c_odno + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_odno, c_odno + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            label("РАЗБЕРЁМ ЕГО ПО СЛОВАМ", C.seg(t, c_razb, c_razb + 0.4), 215, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]


def s119_extra(t, dur):
    c_zhur = rel("119", 1147.4)
    c_trudno = rel("119", 1149.72)
    c_putin = rel("119", 1151.97)
    c_ukr = rel("119", 1152.9)
    c_preem = rel("119", 1153.8)
    c_nomer = rel("119", 1155.25)
    c_14 = rel("119", 1157.01)
    lays = []
    kz = C.seg(t, c_zhur, c_zhur + 0.4)
    if kz > 0:
        lays.append(label("САМА ЖУРНАЛИСТКА ТУТ ЖЕ ОГОВАРИВАЕТСЯ:", kz, H * 0.50 + 170, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
        lays.append(word("«ПОВЕРИТЬ В ЭТО ТРУДНО»", C.seg(t, c_trudno, c_trudno + 0.45), H * 0.50 + 240, 56, "head", C.WHITE, 0.06, x=SAFE_X, anchor="ls", rise=16))
    for i, (txt, c) in enumerate((("ПУТИНА", c_putin), ("УКРАИНЫ", c_ukr), ("ПРЕЕМНИКА", c_preem))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            x = W * (0.62 + 0.15 * i)
            lays.append(word(txt, k, H * 0.56, 48, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=14, maxw=W * 0.15))
            lays.append(red_line(C.seg(t, c + 0.2, c + 0.5), x - 110, x + 110, H * 0.56 - 16, 6))
            lays.append(label("НЕТ", C.seg(t, c + 0.2, c + 0.5), H * 0.56 + 44, 28, C.WHITE, x=x, anchor="ms", track=0.5))
    kn = C.seg(t, c_nomer, c_nomer + 0.4)
    if kn > 0:
        lays.append(K.date_tag("ОСЕНЬ 2013", kn, sub="вышел номер", y=H * 0.80))
    k14 = C.seg(t, c_14, c_14 + 0.5)
    if k14 > 0:
        lays.append(label("ЗА НЕСКОЛЬКО МЕСЯЦЕВ ДО СОБЫТИЙ 2014 ГОДА", k14, H - 70, 30, C.GREY_L, x=W - SAFE_X, anchor="rs", track=0.3))
    return lays


SCENES["118"] = qa_scene("118", 0, 3, s118_extra)
SCENES["119"] = qa_scene("119", 3, 4, s119_extra)


# ═════════════════════════ 120 · второй текст — книга · Диксон 2015, с. 113 · тоже 2030 · складывать нельзя · оба — не голос Савея ═════════════════════════
@scene("120")
def s120(t, dur):
    c_vot = rel("120", 1160.03)
    c_kniga = rel("120", 1162.77)
    c_2015 = rel("120", 1164.04)
    c_dikson = rel("120", 1165.57)
    c_str = rel("120", 1167.81)
    c_tozhe = rel("120", 1169.2)
    c_drugoy = rel("120", 1171.6)
    c_nelzya = rel("120", 1173.8)
    c_oba = rel("120", 1175.97)
    c_negolos = rel("120", 1176.69)
    lx, _ = fx.lampa_pos(t, W * 0.5, 200.0, 4.0)
    img = stol(t, dur, lx, dark=0.1, zoom=0.03)
    lays = [label("ВОТ ЧТО НАПИСАЛА ГАЗЕТА", C.seg(t, c_vot, c_vot + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vot, c_vot + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(newspaper_card(520, 380), W * 0.26, H * 0.56, 1.0, ang=-2.0, rise=0)]
    kk = C.seg(t, c_kniga, c_kniga + 0.6)
    if kk > 0:
        lays.append(V.portret_layer(pcard("kniga", 460, 560, ["Олег Диксон", "«Шаманы России», с. 113"], big="КНИГА", seed=41), W * 0.74, H * 0.56, kk, ang=3.0, rise=80))
        lays.append(label("ВТОРОЙ ТЕКСТ — КНИГА", kk, H * 0.56 - 340, 32, C.GREY_L, x=W * 0.74, anchor="ms", track=0.35))
    k15 = C.seg(t, c_2015, c_2015 + 0.4)
    if k15 > 0:
        lays.append(K.date_tag("2015", k15, sub="Олег Диксон" if t >= c_dikson else None))
    kt = C.seg(t, c_tozhe, c_tozhe + 0.5)
    if kt > 0:
        for x in (W * 0.26, W * 0.74):
            lays.append(word("2030", kt, H * 0.56 + 60, 110, "head", C.RED, 0.04, x=x, anchor="ms", rise=24))
    kd = C.seg(t, c_drugoy, c_drugoy + 0.4)
    if kd > 0:
        lays.append(label("ДРУГОЙ АВТОР · ДРУГОЙ ПЕРЕСКАЗ", kd, H * 0.26, 34, C.GREY_L, track=0.4))
    kn = C.seg(t, c_nelzya, c_nelzya + 0.5)
    if kn > 0:
        lays.append(C.text_layer(["+"], "head", 160, C.GREY_L, W * 0.5, H * 0.56 + 60, "ms", 0.0, a=kn))
        lays.append(red_line(C.seg(t, c_nelzya + 0.2, c_nelzya + 0.5), W * 0.5 - 70, W * 0.5 + 70, H * 0.56, 10))
        lays.append(word("СКЛАДЫВАТЬ В ОДНУ ФРАЗУ НЕЛЬЗЯ", kn, H - 150, 48, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=16))
    kg = C.seg(t, c_negolos, c_negolos + 0.45)
    if kg > 0:
        lays.append(word("И ОБА — НЕ ГОЛОС САВЕЯ", kg, H - 80, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_tozhe, 0.08, 0.25) if t >= c_tozhe else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 121 · а что говорил он сам? ТВ-3, «Ойуны южной Сибири», 47 минут · расшифровали целиком ═════════════════════════
@scene("121")
def s121(t, dur):
    c_sam = rel("121", 1178.36)
    c_golos = rel("121", 1179.96)
    c_tv3 = rel("121", 1181.6)
    c_nazv = rel("121", 1183.02)
    c_47 = rel("121", 1186.85)
    c_rassh = rel("121", 1187.6)
    c_ot = rel("121", 1189.48)
    img = C.kb(dark_bg(seed=105, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("А ЧТО ГОВОРИЛ ОН САМ?", C.seg(t, c_sam, c_sam + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_sam, c_sam + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(sv_card(t, 0.0 + t, 720, 540), W * 0.30, H * 0.46, C.seg(t, c_golos - 0.2, c_golos + 0.4), ang=1.5, rise=70),
            badge("sam", C.seg(t, c_golos, c_golos + 0.5), W * 0.30, H * 0.46 + 320, px=34)]
    kt = C.seg(t, c_tv3, c_tv3 + 0.4)
    if kt > 0:
        lays.append(label("ВЫПУСК ТЕЛЕКАНАЛА ТВ-3", kt, H * 0.30, 34, C.GREY_L, x=W * 0.70, anchor="ms", track=0.4))
    kn = C.seg(t, c_nazv, c_nazv + 0.5)
    if kn > 0:
        lays.append(word("«ОЙУНЫ ЮЖНОЙ СИБИРИ»", kn, H * 0.30 + 90, 64, "head", C.WHITE, 0.06, x=W * 0.70, anchor="ms", rise=18, maxw=W * 0.44))
    k47 = C.seg(t, c_47, c_47 + 0.5)
    if k47 > 0:
        lays.append(word("47 МИНУТ", k47, H * 0.30 + 200, 96, "head", C.WHITE, 0.06, x=W * 0.70, anchor="ms", rise=22))
    kr = C.seg(t, c_rassh, c_rassh + 0.4)
    if kr > 0:
        lays.append(search_ruler(C.seg(t, c_rassh, c_ot + 2.5), [], y=H * 0.82))
        lays.append(label("РАСШИФРОВАЛИ ЦЕЛИКОМ — ОТ ПЕРВОЙ МИНУТЫ ДО ПОСЛЕДНЕЙ", kr, H * 0.82 - 70, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_47, 0.08, 0.25) if t >= c_47 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 122 · закадровый голос: разочарование · в кадре обычный дедушка ═════════════════════════
@scene("122")
def s122(t, dur):
    c_zak = rel("122", 1192.29)
    c_teh = rel("122", 1193.65)
    c_razoch = rel("122", 1197.2)
    c_ded = rel("122", 1199.57 - 2.3)
    img = C.kb(dark_bg(seed=105, tone=(24, 23, 26)), (t + 14) / max(0.5, dur + 14), 0.03, 0.5, 0.5)
    lays = [V.portret_layer(sv_card(t, 14.0 + t, 820, 600), W * 0.34, H * 0.50, 1.0, ang=1.0, rise=0),
            badge("pereskaz", C.seg(t, c_zak, c_zak + 0.5), W * 0.72, 150, px=34),
            label("ЗАКАДРОВЫЙ ГОЛОС ПЕРЕДАЧИ", C.seg(t, c_zak, c_zak + 0.4), 215, 30, C.GREY_L, x=W * 0.72, anchor="ms", track=0.4)]
    kt = C.seg(t, c_teh, c_teh + 0.5)
    if kt > 0:
        lays.append(word("КТО ЖДАЛ МЕДИУМА", kt, H * 0.38, 48, "head", C.GREY_L, 0.08, x=W * 0.58, anchor="ls", rise=16, maxw=W * 0.38))
        lays.append(word("В ПЫШНОМ ОБЛАЧЕНИИ —", C.seg(t, c_teh + 0.4, c_teh + 0.9), H * 0.38 + 70, 48, "head", C.GREY_L, 0.08, x=W * 0.58, anchor="ls", rise=16, maxw=W * 0.38))
    kr = C.seg(t, c_razoch, c_razoch + 0.5)
    if kr > 0:
        lays.append(word("РАЗОЧАРОВАНИЕ", kr, H * 0.38 + 170, 80, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=20, maxw=W * 0.38))
    kd = C.seg(t, c_ded + 2.3, c_ded + 2.8)
    if kd > 0:
        lays.append(word("В КАДРЕ — ОБЫЧНЫЙ ДЕДУШКА", kd, H - 100, 56, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.8))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 123 · «в посёлке я жить не могу… только в тайге можно думать» ═════════════════════════
@scene("123")
def s123(t, dur):
    c_gov = rel("123", 1199.57)
    c_pos = rel("123", 1201.5)
    c_shum = rel("123", 1202.93)
    c_mosk = rel("123", 1203.9)
    c_taiga = rel("123", 1206.60)
    c_dumat = rel("123", 1208.29)
    img = foto_bg("taiga_c", t, dur, dark=0.62, zoom=0.06, cx=0.5, cy=0.5)
    lays = [V.portret_layer(sv_card(t, 4.0 + t, 560, 460), W * 0.24, H * 0.52, C.seg(t, 0.0, 0.5), ang=-1.5, rise=60),
            badge("sam", C.seg(t, c_gov, c_gov + 0.5), W * 0.70, 150, px=36),
            label("В ВЫПУСКЕ САВЕЙ ГОВОРИТ О СЕБЕ", C.seg(t, c_gov, c_gov + 0.4), 215, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35),
            C.caption("Якутия", None, None, k=C.seg(t, 0.3, 0.7))]
    x0 = W * 0.50
    for i, (txt, c, col) in enumerate((("— В ПОСЁЛКЕ Я ЖИТЬ НЕ МОГУ,", c_pos, C.WHITE), ("СЛИШКОМ ШУМНО.", c_shum, C.GREY_L), ("В МОСКВЕ МНЕ ДАЖЕ ДЫШАТЬ ТРУДНО.", c_mosk, C.GREY_L), ("ТОЛЬКО В ТАЙГЕ МОЖНО ДУМАТЬ,", c_taiga, C.WHITE), ("РАЗМЫШЛЯТЬ И ЖИТЬ.", c_dumat, C.WHITE))):
        k = C.seg(t, c, c + 1.0)
        if k > 0:
            p = fit_px(txt, "head", 44, W - SAFE_X - x0 - 20, 0.04)
            lays.append(fx.typed(txt, k, "head", p, col, x0, H * 0.36 + i * 84, 0.04, k < 1, t))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 123b · ВСТАВКА: голос Савея (ТВ-3, 4,0–12,0 с клипа) ═════════════════════════
@scene("123b")
def s123b(t, dur):
    img = foto_bg("taiga_c", t + 12, dur + 12, dark=0.7, zoom=0.06, cx=0.5, cy=0.5)
    lays = [V.portret_layer(sv_card(t, 4.0, 900, 640), W * 0.34, H * 0.50, 1.0, ang=1.0, rise=0),
            badge("sam", 1.0, W * 0.72, 150, px=40, scale=1.1),
            label("ТВ-3 · «ОЙУНЫ ЮЖНОЙ СИБИРИ»", 1.0, 215, 28, C.GREY_L, x=W * 0.72, anchor="ms", track=0.35)]
    x0 = W * 0.60
    for i, (txt, c) in enumerate((("— В ПОСЁЛКЕ Я ЖИТЬ НЕ МОГУ", 0.2), ("СЛИШКОМ ШУМНО", 3.6), ("В МОСКВЕ ДЫШАТЬ ТРУДНО", 5.6))):
        k = C.seg(t, c, c + 1.0)
        if k > 0:
            p = fit_px(txt, "head", 46, W - SAFE_X - x0 - 20, 0.04)
            lays.append(fx.typed(txt, k, "head", p, C.WHITE if i != 1 else C.GREY_L, x0, H * 0.40 + i * 100, 0.04, k < 1, t))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 124 · «последнее открытие — Россия спасётся» · ни года, ни имён ═════════════════════════
@scene("124")
def s124(t, dur):
    c_dal = rel("124", 1211.81)
    c_posl = rel("124", 1213.36)
    c_spas = rel("124", 1214.4)
    c_ni = rel("124", 1215.69)
    c_imen = rel("124", 1216.5)
    img = C.kb(dark_bg(seed=107, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [V.portret_layer(sv_card(t, 64.0 + t, 720, 540), W * 0.30, H * 0.48, 1.0, ang=1.5, rise=0),
            badge("sam", 1.0, W * 0.70, 150, px=34),
            label("ДАЛЬШЕ В ВЫПУСКЕ ЗВУЧИТ ФРАЗА", C.seg(t, c_dal, c_dal + 0.4), 215, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.35)]
    kp = C.seg(t, c_posl, c_posl + 0.4)
    if kp > 0:
        lays.append(word("«ПОСЛЕДНЕЕ ОТКРЫТИЕ —", kp, H * 0.42, 52, "head", C.GREY_L, 0.06, x=W * 0.70, anchor="ms", rise=16, maxw=W * 0.44))
    ks = C.seg(t, c_spas, c_spas + 0.5)
    if ks > 0:
        lays.append(word("РОССИЯ СПАСЁТСЯ»", ks, H * 0.42 + 110, 90, "head", C.WHITE, 0.06, x=W * 0.70, anchor="ms", rise=22, maxw=W * 0.44))
    for i, (txt, c) in enumerate((("НИ ГОДА", c_ni), ("НИ ИМЁН", c_imen))):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            x = W * (0.60 + 0.2 * i)
            lays.append(word(txt, k, H * 0.80, 56, "head", C.GREY_L, 0.08, x=x, anchor="ms", rise=16))
            lays.append(red_line(C.seg(t, c + 0.2, c + 0.5), x - 130, x + 130, H * 0.80 - 20, 6))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_spas, 0.08, 0.3) if t >= c_spas else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 125 · реплика: в звуке «разбомбить» · в титре — инопланетяне хотели разбомбить, но передумали · расходятся · дословно не цитируем ═════════════════════════
@scene("125")
def s125(t, dur):
    c_srazu = rel("125", 1217.97)
    c_zvuk = rel("125", 1221.01)
    c_razb = rel("125", 1222.0)
    c_titr = rel("125", 1224.71)
    c_inop = rel("125", 1225.47)
    c_pered = rel("125", 1228.5)
    c_rash = rel("125", 1230.07)
    c_ne = rel("125", 1231.6)
    img = C.kb(dark_bg(seed=109, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    env = V.envelope(SAVEY, 66.0, 12.0)
    lays = [label("СРАЗУ ЗА НЕЙ — ЕЩЁ ОДНА КОРОТКАЯ РЕПЛИКА", C.seg(t, c_srazu, c_srazu + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_srazu, c_srazu + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(sv_card(t, 70.0 + min(t, 4.0), 560, 420), W * 0.22, H * 0.58, C.seg(t, 0.0, 0.5), ang=-1.5, rise=60)]
    kz = C.seg(t, c_zvuk, c_zvuk + 0.4)
    if kz > 0:
        lays.append(label("В ЗВУКЕ", kz, H * 0.36, 30, C.GREY_L, x=W * 0.46, anchor="ls", track=0.4))
        lays.append(V.oscillo([(env, 0.0, C.RED)], min(12.0, 2.0 + (t - c_zvuk) * 1.5), H * 0.44, 40, W * 0.46, W - SAFE_X, window=12.0))
    kr = C.seg(t, c_razb, c_razb + 0.5)
    if kr > 0:
        lays.append(word("…РАЗБОМБИТЬ…", kr, H * 0.44 + 100, 56, "head", C.WHITE, 0.08, x=W * 0.46, anchor="ls", rise=16))
    kt = C.seg(t, c_titr, c_titr + 0.4)
    if kt > 0:
        lays.append(label("В ТИТРЕ", kt, H * 0.66, 30, C.GREY_L, x=W * 0.46, anchor="ls", track=0.4))
        lays.append(badge("titry", kt, W * 0.46 + 260, H * 0.66 - 10, px=26))
    ki = C.seg(t, c_inop, c_inop + 1.4)
    if ki > 0:
        txt = "ИНОПЛАНЕТЯНЕ ХОТЕЛИ РАЗБОМБИТЬ, НО ПЕРЕДУМАЛИ"
        p = fit_px(txt, "head", 44, W - SAFE_X - W * 0.46, 0.04)
        lays.append(fx.typed(txt, ki, "head", p, C.WHITE, W * 0.46, H * 0.66 + 60, 0.04, ki < 1, t))
    krs = C.seg(t, c_rash, c_rash + 0.4)
    if krs > 0:
        lays.append(C.text_layer(["≠"], "head", 120, C.RED, W * 0.42, H * 0.56, "ms", 0.0, a=krs))
        lays.append(label("РАСХОДЯТСЯ", krs, H * 0.56 + 60, 28, C.GREY_L, x=W * 0.42, anchor="ms", track=0.4))
    kn = C.seg(t, c_ne, c_ne + 0.45)
    if kn > 0:
        lays.append(word("ДОСЛОВНО НЕ ЦИТИРУЕМ", kn, H - 90, 60, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_rash, 0.08, 0.25) if t >= c_rash else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 126 · во всём выпуске нет слова «Путин», нет «революция», нет 2030 (поиск по выпуску) ═════════════════════════
@scene("126")
def s126(t, dur):
    c_glav = rel("126", 1234.47)
    c_vsem = rel("126", 1235.27)
    c_47 = rel("126", 1236.2)
    c_putin = rel("126", 1237.19)
    c_rev = rel("126", 1239.2)
    c_2030 = rel("126", 1240.95)
    img = C.kb(dark_bg(seed=111, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    words = []
    for w_, c in (("ПУТИН", c_putin), ("РЕВОЛЮЦИЯ", c_rev), ("2030", c_2030)):
        if t >= c:
            words.append((w_, 0))
    lays = [label("И ГЛАВНОЕ", C.seg(t, c_glav, c_glav + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_glav, c_glav + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(sv_card(t, 20.0 + t * 2.0, 400, 340), W - SAFE_X - 200, H * 0.34, C.seg(t, 0.0, 0.5), ang=2.0, rise=40),
            search_ruler(C.seg(t, c_vsem, c_2030 + 1.5), words, y=H * 0.84)]
    kv = C.seg(t, c_vsem, c_vsem + 0.4)
    if kv > 0:
        lays.append(word("ВО ВСЁМ ВЫПУСКЕ", kv, H * 0.30, 64, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18))
    k47 = C.seg(t, c_47, c_47 + 0.4)
    if k47 > 0:
        lays.append(label("ЗА ВСЕ 47 МИНУТ", k47, H * 0.30 + 50, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.35))
    lays.append(label("НЕТ СЛОВА", C.seg(t, c_putin, c_putin + 0.4), H * 0.62 - 70, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.4))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_putin, c_rev, c_2030):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.3)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 127 · после смерти приписали слова о войне и беженцах · ноябрь 2015, через два года ═════════════════════════
@scene("127")
def s127(t, dur):
    c_posle = rel("127", 1242.94)
    c_pripis = rel("127", 1244.4)
    c_voyna = rel("127", 1246.0)
    c_ranniy = rel("127", 1248.39)
    c_noyab = rel("127", 1249.75)
    c_dva = rel("127", 1252.47)
    lx, _ = fx.lampa_pos(t, W * 0.5, 200.0, 4.0)
    img = stol(t, dur, lx, dark=0.1, zoom=0.03)
    lays = [label("УЖЕ ПОСЛЕ ЕГО СМЕРТИ", C.seg(t, c_posle, c_posle + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_posle, c_posle + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("pereskaz", C.seg(t, c_pripis, c_pripis + 0.5), SAFE_X + 150, 215, px=30)]
    # шкала: † 2013 ———→ ноябрь 2015 (+2 года)
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    ka = C.seg(t, c_posle, c_posle + 0.5)
    kb_ = C.seg(t, c_noyab, c_noyab + 0.6)
    xa, xb, yl = W * 0.18, W * 0.62, H * 0.40
    if ka > 0:
        d.line([(xa * SS, yl * SS), ((xa + (xb - xa) * C.out_cubic(C.seg(t, c_ranniy, c_noyab + 0.3))) * SS, yl * SS)], fill=C.GREY2 + (255,), width=3 * SS)
        d.ellipse([(xa - 10) * SS, (yl - 10) * SS, (xa + 10) * SS, (yl + 10) * SS], fill=C.WHITE + (255,))
    if kb_ > 0:
        d.ellipse([(xb - 12) * SS, (yl - 12) * SS, (xb + 12) * SS, (yl + 12) * SS], fill=C.RED + (255,))
    lays.append(C.done(lay))
    if ka > 0:
        lays.append(label("† 2013", ka, yl - 30, 34, C.WHITE, x=xa, anchor="ms", track=0.3))
    kv = C.seg(t, c_voyna, c_voyna + 0.45)
    if kv > 0:
        lays.append(word("СЛОВА О ВОЙНЕ И БЕЖЕНЦАХ", kv, H * 0.62, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=16, maxw=W * 0.5))
    if kb_ > 0:
        lays.append(label("НОЯБРЬ 2015", kb_, yl - 30, 34, C.WHITE, x=xb, anchor="ms", track=0.3))
        lays.append(label("САМЫЙ РАННИЙ ТЕКСТ", kb_, yl + 50, 26, C.GREY_L, x=xb, anchor="ms", track=0.3))
    lays += card_in("planeta_2015", t, c_noyab, W * 0.80, H * 0.62, scale=0.40, side=1)
    kd = C.seg(t, c_dva, c_dva + 0.45)
    if kd > 0:
        lays.append(word("ЧЕРЕЗ ДВА ГОДА ПОСЛЕ СМЕРТИ", kd, H - 100, 56, "head", C.GREY_L, 0.08, x=W * 0.5, anchor="ms", rise=16))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_noyab, 0.08, 0.25) if t >= c_noyab else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 128 · Украина / соседняя страна · прижизненной записи нет · интервью Алексеева 2023 — ничего ═════════════════════════
@scene("128")
def s128(t, dur):
    c_odnom = rel("128", 1254.55)
    c_ukr = rel("128", 1255.6)
    c_drug = rel("128", 1256.78)
    c_sosed = rel("128", 1258.0)
    c_prizh = rel("128", 1259.5)
    c_net = rel("128", 1262.0)
    c_alek = rel("128", 1262.6)
    c_nichego = rel("128", 1265.8)

    def a_two(tt, d):
        img = C.kb(dark_bg(seed=113, tone=(24, 23, 26)), tt / max(0.5, d), 0.03, 0.5, 0.5)
        lays = [label("ДВА ВАРИАНТА ОДНОГО ТЕКСТА", C.seg(tt, 0.0, 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
        lays += card_in("planeta_2015", tt, c_odnom - c_odnom + 0.2, W * 0.28, H * 0.50, scale=0.42, side=-1)
        lays += card_in("sakhalife_2023", tt, c_drug - c_odnom, W * 0.72, H * 0.50, scale=0.42, side=1)
        ku = C.seg(tt, c_ukr - c_odnom, c_ukr - c_odnom + 0.4)
        if ku > 0:
            lays.append(word("«УКРАИНА»", ku, H * 0.82, 64, "head", C.WHITE, 0.06, x=W * 0.28, anchor="ms", rise=18))
        ks = C.seg(tt, c_sosed - c_odnom, c_sosed - c_odnom + 0.4)
        if ks > 0:
            lays.append(word("«СОСЕДНЯЯ СТРАНА»", ks, H * 0.82, 64, "head", C.WHITE, 0.06, x=W * 0.72, anchor="ms", rise=18, maxw=W * 0.42))
        kp = C.seg(tt, c_prizh - c_odnom, c_prizh - c_odnom + 0.4)
        if kp > 0:
            lays.append(label("ПРИЖИЗНЕННОЙ ЗАПИСИ К ЭТИМ СЛОВАМ", kp, H - 120, 32, C.GREY_L, track=0.35))
            lays.append(word("НЕТ", C.seg(tt, c_net - c_odnom, c_net - c_odnom + 0.4), H - 60, 64, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ms", rise=16))
        return C.over(img, *lays).convert("RGB")

    def b_alek(tt, d):
        img = C.kb(dark_bg(seed=113, tone=(24, 23, 26)), (tt + 8) / max(0.5, d + 8), 0.03, 0.5, 0.5)
        lays = [label("ДВА ИНТЕРВЬЮ АЛЕКСЕЕВА · 2023", C.seg(tt, 0.0, 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                silhouette(C.seg(tt, 0.0, 0.5), W * 0.22, H * 0.58, 420, q=False),
                label("АНАТОЛИЙ АЛЕКСЕЕВ", C.seg(tt, 0.2, 0.6), H * 0.58 + 250, 26, C.GREY_L, x=W * 0.22, anchor="ms", track=0.3)]
        for i in range(2):
            k = C.seg(tt, 0.3 + i * 0.3, 0.8 + i * 0.3)
            if k > 0:
                lays.append(V.portret_layer(pcard("alek%d" % i, 420, 380, ["интервью, 2023"], big="I" * (i + 1), seed=45 + i), W * (0.50 + 0.26 * i), H * 0.56, k, ang=(-3.0, 3.0)[i], rise=70))
        kn = C.seg(tt, c_nichego - c_alek, c_nichego - c_alek + 0.45)
        if kn > 0:
            lays.append(word("О БУДУЩЕМ РОССИИ — НИЧЕГО", kn, H - 90, 64, "head", C.WHITE, 0.08, x=W * 0.5, anchor="ms", rise=18, maxw=W * 0.8))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_two), (c_alek, b_alek)], dur)
    out = fn(tt, d)
    return C.finish(flash(out, t - c_net, 0.08, 0.25) if t >= c_net else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 129 · итог по Савею: таблица голос / помощник / книга ═════════════════════════
@scene("129")
def s129(t, dur):
    c_itog = rel("129", 1267.11)
    c_zap = rel("129", 1269.75)
    c_putin = rel("129", 1271.0)
    c_2030 = rel("129", 1272.1)
    c_rev = rel("129", 1273.6)
    c_god = rel("129", 1274.95)
    c_pom = rel("129", 1276.0)
    c_kn = rel("129", 1276.9)
    img = C.kb(dark_bg(seed=115, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ИТОГ ПО САВЕЮ", C.seg(t, c_itog, c_itog + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_itog, c_itog + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            V.portret_layer(sv_card(t, 30.0 + t, 360, 320), W * 0.18, H * 0.40, C.seg(t, 0.0, 0.5), ang=-2.0, rise=40)]
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    cols = [("ПУТИН", W * 0.50), ("2030", W * 0.66), ("РЕВОЛЮЦИЯ", W * 0.84)]
    rows = [("ЕГО ГОЛОС", H * 0.42, c_zap, "sam"), ("ПОМОЩНИК", H * 0.60, c_pom, "pereskaz"), ("КНИГА", H * 0.76, c_kn, "pereskaz")]
    for txt, x in cols:
        kc = C.seg(t, c_zap, c_zap + 0.4)
        if kc > 0:
            C.tracked(d, x * s, (H * 0.32) * s, txt, C.font("head_l", 28 * s), C.GREY_L + (int(255 * kc),), 0.3, "ms")
    for name, y, c, kind in rows:
        k = C.seg(t, c, c + 0.4)
        if k <= 0:
            continue
        a = int(255 * k)
        C.tracked(d, (W * 0.30) * s, (y + 12) * s, name, C.font("head", 36 * s), C.WHITE + (a,), 0.08, "ls")
        d.line([(W * 0.30 * s, (y + 40) * s), ((W - SAFE_X) * s, (y + 40) * s)], fill=C.GREY3 + (a,), width=1 * s)
    lays.append(C.done(lay))
    # голос: три креста по очереди; помощник и книга: 2030 — галочка
    for (txt, x), c in zip(cols, (c_putin, c_2030, c_rev)):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            lays.append(C.text_layer(["×"], "head", int(90 * (1.5 - 0.5 * C.out_cubic(k))), C.RED, x, H * 0.42 + 20, "ms", 0.0, a=k))
    for y, c in ((H * 0.60, c_pom), (H * 0.76, c_kn)):
        k = C.seg(t, c + 0.3, c + 0.7)
        if k > 0:
            lays.append(C.text_layer(["2030"], "head", 56, C.WHITE, W * 0.66, y + 20, "ms", 0.04, a=k, halo=0.5))
            lays.append(C.text_layer(["—"], "head", 56, C.GREY2, W * 0.50, y + 20, "ms", 0.0, a=k))
            lays.append(C.text_layer(["—"], "head", 56, C.GREY2, W * 0.84, y + 20, "ms", 0.0, a=k))
    kg = C.seg(t, c_god, c_god + 0.4)
    if kg > 0:
        lays.append(label("ГОД ПОЯВЛЯЕТСЯ ТОЛЬКО В ПЕРЕСКАЗАХ", kg, H - 70, 32, C.GREY_L, track=0.35))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_putin, c_2030, c_rev):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 130 · три героя — три даты · 2027 по-прежнему нет · ответ через два голоса ═════════════════════════
@scene("130")
def s130(t, dur):
    c_tri = rel("130", 1277.51)
    c_28 = rel("130", 1279.83)
    c_2830 = rel("130", 1280.06)
    c_30 = rel("130", 1281.92)
    c_27 = rel("130", 1282.9)
    c_net = rel("130", 1284.0)
    c_otvet = rel("130", 1285.02)
    c_dva = rel("130", 1285.62)
    img = C.kb(dark_bg(seed=117, tone=(24, 23, 26)), t / max(0.5, dur), 0.03, 0.5, 0.5)
    lays = [label("ТРИ ГЕРОЯ — ТРИ ДАТЫ", C.seg(t, c_tri, c_tri + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_tri, c_tri + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    ks = C.seg(t, c_tri + 0.3, c_tri + 0.9)
    cards = [(video_card(fyf_frame(1.0 + t * 0.2), 380, 400, ["Александр Габышев", "кадр ролика, 2026"]), "2028", c_28),
             (kz_card("td_2507", t, 20.0 + t, 380, 400, ["Кажетта Ахметжанова"]), "2028–2030", c_2830),
             (sv_card(t, 40.0 + t, 380, 400), "2030", c_30)]
    for i, (card, date, c) in enumerate(cards):
        k = C.seg(ks, i * 0.25, i * 0.25 + 0.5)
        x = W * (0.22 + 0.28 * i)
        if k > 0:
            lays.append(V.portret_layer(card, x, H * 0.60, k, ang=(-3.0, 0.0, 3.0)[i], rise=70))
        kd = C.seg(t, c, c + 0.4)
        if kd > 0:
            lays.append(word(date, kd, H * 0.60 - 250, 72 if len(date) < 6 else 56, "head", C.WHITE, 0.06, x=x, anchor="ms", rise=18))
    k27 = C.seg(t, c_27, c_27 + 0.4)
    if k27 > 0:
        lays.append(word("2027", k27, H - 90, 120, "head", C.GREY2, 0.04, x=W * 0.22, anchor="ms", rise=24))
        lays.append(red_line(C.seg(t, c_net, c_net + 0.4), W * 0.22 - 160, W * 0.22 + 160, H - 130, 8))
        lays.append(label("ПО-ПРЕЖНЕМУ НЕТ", C.seg(t, c_net, c_net + 0.4), H - 50, 28, C.GREY_L, x=W * 0.22, anchor="ms", track=0.4))
    ko = C.seg(t, c_otvet, c_otvet + 0.5)
    if ko > 0:
        lays.append(word("ОТВЕТ — ЧЕРЕЗ ДВА ГОЛОСА", ko, H - 90, 56, "head", C.WHITE, 0.08, x=W * 0.64, anchor="ms", rise=18))
        for j in range(2):
            lays.append(silhouette(C.seg(t, c_dva + j * 0.2, c_dva + 0.4 + j * 0.2), W * (0.56 + 0.16 * j), H - 200, 160, q=True))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_28, c_2830, c_30):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.2)
    return C.finish(out, t, dur, fi=0.0, fo=1.0, grain_k=0.035, vig=0.3)

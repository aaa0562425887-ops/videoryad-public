#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Шаманы о Путине» — второй кусок: блоки 1 «Поход 2019: зачем он шёл» и 2 «Что он обещал про Путина»,
сцены 12–39 (голос 80,75–394,3 с ≈ 5:14).

Новые приёмы этого куска (на полку после приёмки):
* ЦЕПОЧКА ГОРОДОВ — полароиды городов выскакивают по маршруту на карте с подскоком, пунктир догоняет.
* УДАЛЁННЫЙ ОРИГИНАЛ — телефон с роликом застывает и рассыпается в пыль (fx.raspad), остаётся пустая рамка.
* ПРОТИВОРЕЧИЕ — два слова раздвигают кадр по красному шву, шов дрожит.
* ШТАМП ПО ТАБЛИЦЕ ОБЕЩАНИЙ — строка «обещание · срок · что было», штамп «ПРОШЁЛ» бьёт по строке.
Метки СКАЗАЛ САМ · НАПИСАНО В ТИТРАХ · ПЕРЕСКАЗАЛ ДРУГОЙ — плашка из сцены 11, здесь в деле.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import karta as K
import vfx as V
import scenes as S0
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px
from scenes import rel, badge, map_bg, map_base, rings_at, phone_layer, fyf_frame, fyf_bg, paper_card, video_card, foto_bg, silhouette, RUS, ROUTE, _foto

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


# ─────────────────────────── фото: каждое один раз на фильм ───────────────────────────
_USED = set()


def pick(*stems):
    """первое из перечисленных фото, которое скачано и ещё не занято; иначе первое имя (заглушка)"""
    for st in stems:
        if st in _USED:
            continue
        if os.path.exists(C.apath(_foto(st))):
            _USED.add(st)
            return st
    return stems[0]


# юрты (монгольский гэр) и советские газеты с Викисклада — не берём: нечестно к зрителю
F13 = pick("yakutsk_b", "taiga_a")
F14 = pick("taiga_a", "moscow_b")
F17 = pick("kremlin_c", "moscow_b")
F19 = pick("chita_b", "moscow_b")
F22 = pick("trassa_a", "moscow_b")
F24 = pick("zabaikal_a", "moscow_b")
F29 = pick("bolnica_a", "moscow_b")
F30 = pick("putin_e", "putin_d")
F34 = pick("putin_d", "moscow_b")
CITY_F = {"Улан-Удэ": "ulanude_a", "Иркутск": "irkutsk_a", "Красноярск": "krasnoyarsk_a", "Новосибирск": "novosib_a"}

# ─────────────────────────── карточки публикаций (снимки — archiv/shot_<имя>.png; нет снимка — типографская копия) ───────────────────────────
V.SHOTS.update({
    "yakutiamedia2018": ("shot_yakutiamedia2018.png", "ЯКУТИЯ 24", "2018", "Шаман-паломник идёт по Якутии", "Несёт по стране северные верования."),
    "svoboda_chita": ("shot_svoboda_chita.png", "РАДИО СВОБОДА", "4 июля 2019", "Шаман Александр Габышев дошёл до Читы", "Если его поддержит Чита, за ней пойдёт Бурятия, потом Иркутск, Красноярск, Новосибирск."),
    "yakutiainfo_miting": ("shot_yakutiainfo_miting.png", "ЯКУТИЯ.ИНФО", "12 июля 2019", "Шаман Александр Габышев дошёл до Читы: запись эфира с митинга", "Призывает создавать народные собрания."),
    "theins_cel": ("shot_theins_cel.png", "THE INSIDER", "2019", "Якутский шаман идёт в Москву изгонять Путина", "Путин — демон, и демона нужно изгнать из Кремля."),
    "lesmedia_2019": ("shot_lesmedia_2019.png", "LES.MEDIA", "октябрь 2019", "Александр Габышев: «Я не буду распят»", "Изгнание назначено Богом на две тысячи двадцать первый."),
    "snob_zaderzhan": ("shot_snob_zaderzhan.png", "СНОБ", "19 сентября 2019", "Шамана Габышева задержали на границе Бурятии и Иркутской области", "Его увозят и возвращают в Якутск."),
    "svoboda_2mes": ("shot_svoboda_2mes.png", "РАДИО СВОБОДА", "май 2020", "Шаман Габышев: свобода через два месяца", "Оригинал ролика удалён."),
    "smirilsya": ("shot_smirilsya.png", "ИНТЕРВЬЮ", "31 июля 2020", "«Я смирился»", "Отказывается от прежних заявлений о том, что умеет предсказывать будущее."),
    "svoboda_2021": ("shot_svoboda_2021.png", "РАДИО СВОБОДА", "январь 2021", "Шаман Габышев: демон падёт к августу", "Двадцать седьмого января его задерживают."),
    "mk_ulan_2022": ("shot_mk_ulan_2022.png", "МК УЛАН-УДЭ", "24 октября 2022", "«Всё идёт по плану»: шаман Габышев высказался о войне", "По словам защитника: война будет долгой, а итог хорошим."),
    "egorov_tg": ("shot_egorov_tg.png", "ТЕЛЕГРАМ · ВИКТОР ЕГОРОВ", "август 2024", "Ответы от имени Габышева", "Долгая война, внутренний кризис, народы выступят против демона."),
    "svoboda_rifmy": ("shot_svoboda_rifmy.png", "РАДИО СВОБОДА", "август 2026", "Святые люди: истории о тех, кто не боится", "Слова о победе над тёмной силой — в пересказе."),
    "holod_bubenets": ("shot_holod_bubenets.png", "ХОЛОД", "29 марта 2024", "Беата Бубенец — о походе шамана", "Войну России с Украиной он не называл."),
})
# окно снимка (y-центр, высота) — верх страницы; уточняется по снимкам
for _n in list(V.SHOTS):
    V.SHOT_VIEW.setdefault(_n, (650, 1300))


def card_in(name, tt, t0, cx, cy, scale=0.62, tilt=-0.4, rot=2.0, dur_in=0.55, side=1):
    """карточка публикации влетает сбоку, плашка издания — сверху справа"""
    k = C.seg(tt, t0, t0 + dur_in)
    if k <= 0:
        return []
    kk = C.out_cubic(k)
    card = V.page_card(name)
    dx = (1 - kk) * W * 0.45 * side
    return [V.card_layer(card, cx + dx, cy, scale=scale * (0.9 + 0.1 * kk), tilt=tilt * (1 - 0.5 * kk), rot=rot, a=min(1.0, k * 2)),
            V.outlet_tag(name, C.seg(tt, t0 + 0.3, t0 + 0.7))]


# ─────────────────────────── штамп (приём Ванги) ───────────────────────────
_shtamp = {}


def shtamp(text, k, cx, cy, angle=-8.0, color=C.RED, px=84):
    if k <= 0:
        return None
    key = (text, tuple(color), px)
    if key not in _shtamp:
        s = 2
        f = C.font("head", px * s)
        d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
        tw = C.text_w(d0, text, f, 0.12)
        w, h = int(tw + 100 * s), int(px * 1.8 * s)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([4 * s, 4 * s, w - 4 * s, h - 4 * s], radius=14 * s, outline=color + (255,), width=6 * s)
        C.tracked(d, w / 2, h / 2 + px * 0.36 * s, text, f, color + (255,), 0.12, "ms")
        n = np.asarray(C.noise(w, h, 71, 1.3), np.float32) / 255.0
        n2 = np.asarray(C.noise(w, h, 72, 6.0), np.float32) / 255.0
        al = np.asarray(im.getchannel("A"), np.float32) * np.clip(0.35 + 0.9 * n * (0.6 + 0.6 * n2), 0, 1)
        im.putalpha(Image.fromarray(np.clip(al, 0, 255).astype(np.uint8), "L"))
        _shtamp[key] = im.resize((w // s, h // s), Image.LANCZOS)
    im = _shtamp[key]
    kk = C.out_expo(k)
    sc = 1.8 - 0.8 * kk
    rot = im.rotate(angle, Image.BICUBIC, expand=True)
    if sc != 1.0:
        rot = rot.resize((max(2, int(rot.size[0] * sc)), max(2, int(rot.size[1] * sc))), Image.LANCZOS)
    rot = C.alpha(rot, C.clamp(k * 3) * (0.55 + 0.45 * kk))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(rot, (int(cx - rot.size[0] / 2), int(cy - rot.size[1] / 2)))
    return out


# ─────────────────────────── таблица обещаний ───────────────────────────
ROWS = [("01", "ОКТЯБРЬ 2019", "изгнание «демона» в 2021"),
        ("02", "МАЙ 2020", "свобода через два месяца"),
        ("03", "ЯНВАРЬ 2021", "«демон» падёт к августу")]
ROW_Y0, ROW_H = 300, 150


def tablica(k_head, rows_k, stamps, dim=1.0):
    """rows_k — появление строк; stamps — список (текст, k) по строкам"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    A = lambda a: int(255 * C.clamp(a) * dim)
    xl, xm, xr = SAFE_X, W * 0.40, W - SAFE_X
    if k_head > 0:
        a = A(k_head)
        C.tracked(d, xl * s, (ROW_Y0 - 50) * s, "ОБЕЩАНИЕ", C.font("head_l", 30 * s), C.GREY_L + (a,), 0.36, "ls")
        C.tracked(d, xm * s, (ROW_Y0 - 50) * s, "ЧТО ОБЕЩАЛ", C.font("head_l", 30 * s), C.GREY_L + (a,), 0.36, "ls")
        C.tracked(d, xr * s, (ROW_Y0 - 50) * s, "ЧТО БЫЛО", C.font("head_l", 30 * s), C.GREY_L + (a,), 0.36, "rs")
        d.rectangle([xl * s, (ROW_Y0 - 34) * s, (xl + (xr - xl) * C.out_cubic(k_head)) * s, (ROW_Y0 - 31) * s], fill=C.RED + (a,))
    for i, (num, when, what) in enumerate(ROWS):
        k = rows_k[i] if i < len(rows_k) else 0.0
        if k <= 0:
            continue
        a = A(k)
        kk = C.out_cubic(k)
        y = ROW_Y0 + i * ROW_H + 60
        dx = (1 - kk) * 60
        C.tracked(d, (xl + dx) * s, y * s, num, C.font("head", 56 * s), C.RED + (a,), 0.06, "ls")
        C.tracked(d, (xl + 90 + dx) * s, y * s, when, C.font("head", 44 * s), C.WHITE + (a,), 0.08, "ls")
        C.tracked(d, (xm + dx) * s, y * s, what, C.font("serif", 40 * s), C.WHITE + (a,), 0.0, "ls")
        d.rectangle([xl * s, (y + 34) * s, xr * s, (y + 35) * s], fill=C.GREY3 + (a,))
    out = C.done(lay)
    lays = [out]
    for i, (txt, k) in enumerate(stamps):
        if k > 0:
            lays.append(shtamp(txt, k, W - SAFE_X - 200, ROW_Y0 + i * ROW_H + 40, angle=-6.0, px=56))
    return C.over(C.layer(), *lays)


# ─────────────────────────── противоречие: красный шов ───────────────────────────
def seam_split(left, right, k, t, px=110):
    """два слова по сторонам красного шва; шов дрожит, половины расходятся"""
    kk = C.out_cubic(C.clamp(k))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    jit = 6 * math.sin(t * 37.0) * (1 - kk) + 2 * math.sin(t * 23.0)
    x = W / 2 + jit
    a = int(255 * C.clamp(k * 2))
    d.rectangle([(x - 3) * s, 0, (x + 3) * s, H * s], fill=C.RED + (a,))
    glow = C.layer()
    ImageDraw.Draw(glow).rectangle([(x - 30) * s, 0, (x + 30) * s, H * s], fill=C.RED + (int(70 * kk),))
    glow = glow.filter(ImageFilter.GaussianBlur(24 * s))
    lay = Image.alpha_composite(glow, lay)
    out = C.done(lay)
    off = (1 - kk) * 120
    lays = [out,
            C.text_layer([left], "head", px, C.WHITE, x - 60 + off, H * 0.52, "rs", 0.06, a=C.clamp(k * 2), halo=0.7),
            C.text_layer([right], "head", px, C.WHITE, x + 60 - off, H * 0.52, "ls", 0.06, a=C.clamp(k * 2), halo=0.7)]
    return C.over(C.layer(), *lays)


# ─────────────────────────── цепочка городов: полароиды по маршруту ───────────────────────────
def city_polaroid(name, k, okno=RUS, w=300, h=330, dy=-210):
    if k <= 0:
        return None
    st = CITY_F.get(name)
    x, y = okno.xy(*K.CITIES[name])
    kk = C.out_back(C.clamp(k))
    if st and os.path.exists(C.apath(_foto(st))):
        tex = V.portret(_foto(st), w, h, [name], bw=False, cy_crop=0.4)
    else:
        tex = paper_card("pc_" + name, w, h, [name], big=None, seed=3, blur_lines=False)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sc = 0.7 + 0.3 * kk
    t2 = tex.resize((max(2, int(w * sc)), max(2, int(h * sc))), Image.LANCZOS).rotate(-4 + 8 * (hash(name) % 3) / 2, Image.BICUBIC, expand=True)
    sh, sx, sy = fx.shadow_of(t2.size, W / 2, -300.0, x, y + dy * kk, blur=16, a=int(150 * kk))
    lay.alpha_composite(sh, (sx, sy))
    lay.alpha_composite(t2, (int(x - t2.size[0] / 2), int(y + dy * kk - t2.size[1] / 2)))
    return C.alpha(lay, C.clamp(k * 2))


CHAIN = ["Чита", "Улан-Удэ", "Иркутск", "Красноярск", "Новосибирск"]
CHAIN_PTS = [K.CITIES[n] for n in CHAIN]
BORDER_BI = (104.65, 51.55)   # граница Бурятии и Иркутской области у трассы (условно)
K.CITIES["граница"] = BORDER_BI
ZOOM_SIB = K.Okno(lon=(78.0, 122.0), lat=(47.0, 60.0))


# ═════════════════════════ 12 · поход: зачем шёл и что обещал ═════════════════════════
@scene("12")
def s12(t, dur):
    c_zach = rel("12", 81.6)
    c_obesh = rel("12", 83.04)
    img = map_bg(t, dur, "Якутск", dark=0.25, zoom=0.10)
    lays = [K.date_tag("ПОХОД · 2019", C.seg(t, 0.05, 0.45)),
            label("НАЧНЁМ С САМОГО ПОХОДА", C.seg(t, 0.05, 0.45), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, 0.05, 0.45), SAFE_X, SAFE_X + 90, 168, 3),
            word("ЗАЧЕМ ОН ШЁЛ", C.seg(t, c_zach, c_zach + 0.4), H * 0.50, 120, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=30),
            word("ЧТО ОБЕЩАЛ ПО ДОРОГЕ", C.seg(t, c_obesh, c_obesh + 0.4), H * 0.50 + 130, 96, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=26, maxw=W * 0.7)]
    return C.finish(flash(C.over(img, *lays).convert("RGB"), t, 0.08, 0.3), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 13 · 2018: паломник · ни Путина, ни сроков ═════════════════════════
@scene("13")
def s13(t, dur):
    c_2018 = rel("13", 86.64)
    c_palom = rel("13", 89.20)
    c_nesyot = rel("13", 90.88)
    c_ni = rel("13", 93.52)
    c_srok = rel("13", 94.36)
    img = foto_bg(F13, t, dur, dark=0.62, zoom=0.10, cx=0.5, cy=0.5, bw=0.8)
    lays = [label("ПЕРВЫЕ РЕПОРТАЖИ О НЁМ", C.seg(t, 0.05, 0.45), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, 0.05, 0.45), SAFE_X, SAFE_X + 90, 168, 3)]
    kf = C.seg(t, c_2018 - 0.6, c_2018 + 0.5)
    if kf > 0:
        lays.append(fx.flip_number(["2016", "2017", "2018"], kf, W * 0.26, H * 0.46, 220))
        if kf >= 1:
            lays.append(C.text_layer(["2018"], "head", 220, C.RED, W * 0.26, H * 0.46 + 220 * 0.36, "ms", 0.02, a=C.seg(t, c_2018 + 0.5, c_2018 + 0.8)))
    lays += card_in("yakutiamedia2018", t, c_2018 + 0.2, W * 0.70, H * 0.50, scale=0.6, side=1)
    lays.append(word("ПАЛОМНИК", C.seg(t, c_palom, c_palom + 0.4), H * 0.80, 110, "head", C.WHITE, 0.1, x=W * 0.26, anchor="ms", rise=30))
    lays.append(label("НЕСЁТ ПО СТРАНЕ СЕВЕРНЫЕ ВЕРОВАНИЯ", C.seg(t, c_nesyot, c_nesyot + 0.4), H * 0.80 + 50, 26, C.GREY, x=W * 0.26, anchor="ms", track=0.3))
    k1 = C.seg(t, c_ni, c_ni + 0.35)
    k2 = C.seg(t, c_srok, c_srok + 0.35)
    for i, (txt, k) in enumerate((("НИ ПУТИНА", k1), ("НИ СРОКОВ", k2))):
        if k > 0:
            y = 150 + 110 + i * 90
            lays.append(word(txt, k, y, 72, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=20))
            lays.append(red_line(C.seg(t, (c_ni if i == 0 else c_srok) + 0.3, (c_ni if i == 0 else c_srok) + 0.6), SAFE_X - 6, SAFE_X + 400, y - 26, 6))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_2018 + 0.2, c_palom):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.3)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 14 · осень 2018: вышел из Якутска, поход прервался ═════════════════════════
@scene("14")
def s14(t, dur):
    c_osen = rel("14", 96.0)
    c_yak = rel("14", 97.9)
    c_prerv = rel("14", 99.44)
    img = foto_bg(F14, t, dur, dark=0.5, zoom=0.12, cx=0.5, cy=0.45, bw=0.4)
    kp = C.seg(t, c_prerv + 0.1, c_prerv + 0.5)
    lays = [K.date_tag("ОСЕНЬ 2018", C.seg(t, c_osen, c_osen + 0.4)),
            C.caption("Якутск", None, None, k=C.seg(t, 0.3, 0.8)),
            word("ВЫХОДИЛ ИЗ ЯКУТСКА", C.seg(t, c_yak, c_yak + 0.4), H * 0.50, 100, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=28, maxw=W * 0.7),
            red_line(C.seg(t, c_yak + 0.3, c_prerv + 0.1), SAFE_X, W * 0.62, H * 0.50 + 30, 5)]
    if kp > 0:
        lays.append(word("ПРЕРВАЛСЯ", kp, H * 0.50 + 120, 120, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=28))
    out = C.over(img, *lays).convert("RGB")
    if 0 < t - c_prerv < 0.3:
        out = fx.glitch(out, 0.7 * (1 - (t - c_prerv) / 0.3), seed=int(t * 30), slices=12, shift=90, rgb=14)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 15 · большой поход · 6 марта 2019 · юрта на тележке ═════════════════════════
@scene("15")
def s15(t, dur):
    c_bol = rel("15", 100.9)
    c_vesna = rel("15", 102.24)
    c_slov = rel("15", 104.3)
    c_6m = rel("15", 106.2)
    c_yurta = rel("15", 107.4)
    img = map_bg(t, dur, "Якутск", dark=0.3, zoom=0.12)
    lays = [label("БОЛЬШОЙ ПОХОД", C.seg(t, c_bol, c_bol + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_bol, c_bol + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    kf = C.seg(t, c_vesna, c_6m + 0.4)
    if kf > 0:
        lays.append(fx.flip_number(["ВЕСНА 2019", "МАРТ 2019", "6 МАРТА 2019"], kf, W * 0.5, H * 0.46, 170))
        if kf >= 1:
            lays.append(C.text_layer(["6 МАРТА 2019"], "head", 170, C.RED, W * 0.5, H * 0.46 + 170 * 0.36, "ms", 0.02, a=C.seg(t, c_6m + 0.4, c_6m + 0.7)))
    lays.append(badge("sam", C.seg(t, c_slov, c_slov + 0.5), W * 0.5, H * 0.46 + 130, px=36))
    lays.append(word("ЮРТА И ВЕЩИ — НА ТЕЛЕЖКЕ", C.seg(t, c_yurta, c_yurta + 0.4), H * 0.84, 80, "head", C.WHITE, 0.1, rise=24))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_6m, 0.08, 0.3) if t >= c_6m else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 16 · «якутский странник» · цель прозвучала после Якутии ═════════════════════════
@scene("16")
def s16(t, dur):
    c_may = rel("16", 109.7)
    c_str = rel("16", 112.3)
    c_och = rel("16", 114.08)
    c_cel = rel("16", 116.64)
    c_posle = rel("16", 118.56)

    def a_press(tt, d):
        img = map_bg(tt, d, "Якутск", dark=0.35, zoom=0.06)
        card = paper_card("strannik", 520, 400, ["местная пресса", "май 2019"], big=None, seed=8)
        kk = C.out_cubic(C.seg(tt, 0.1, 0.6))
        lays = [V.card_layer(card, W * 0.30, H * 0.46 + 50 * (1 - kk), scale=0.9 + 0.1 * kk, tilt=-0.4, rot=-3.0, a=min(1.0, kk * 2)),
                K.date_tag("МАЙ 2019", C.seg(tt, 0.05, 0.4)),
                word("ЯКУТСКИЙ СТРАННИК", C.seg(tt, c_str - c_may, c_str - c_may + 0.4), H * 0.50, 96, "head", C.WHITE, 0.08, x=W * 0.56, anchor="ls", rise=26, maxw=W * 0.4)]
        return C.over(img, *lays).convert("RGB")

    def b_border(tt, d):
        img = map_base(RUS, 2.4)
        yx, yy = RUS.xy(*K.CITIES["Якутск"])
        nx, ny = RUS.xy(*K.CITIES["Нерюнгри"])
        k_line = C.seg(tt, 0.2, c_posle - c_och + 1.2)
        lays = [K.line_layer(ROUTE[:3], k_line, okno=RUS, width=4, dash=(16, 12), glow=True, head=True),
                rings_at(nx, ny, tt, C.seg(tt, c_posle - c_och, c_posle - c_och + 0.5), a0=170),
                K.city_layer(["Якутск"], 1.0, okno=RUS, px=30),
                badge("pereskaz", C.seg(tt, 0.1, 0.6), W * 0.78, 150, px=36),
                label("ОДНА ИЗ ОЧЕВИДИЦ ВСПОМИНАЛА", C.seg(tt, 0.3, 0.7), 215, 26, C.GREY, x=W * 0.78, anchor="ms", track=0.3),
                word("ПОЛИТИЧЕСКАЯ ЦЕЛЬ", C.seg(tt, c_cel - c_och, c_cel - c_och + 0.4), H * 0.74, 90, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=26),
                label("ПРОЗВУЧАЛА УЖЕ ПОСЛЕ ЯКУТИИ", C.seg(tt, c_posle - c_och, c_posle - c_och + 0.4), H * 0.74 + 50, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
        img = C.over(img, *lays).convert("RGB")
        img = V.zoom_at(img, 1.25 + 0.05 * tt / max(1, d), (yx + nx) / 2, (yy + ny) / 2 + 60)
        return flash(C.grain(img, t, 0.03), tt, 0.08, 0.3)

    fn, tt, d = shots(t, [(0.0, a_press), (c_och, b_border)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 17a · цель: Путин — демон · изгнать обрядом ═════════════════════════
@scene("17")
def s17(t, dur):
    c_cel = rel("17", 119.9)
    c_putin = rel("17", 121.52)
    c_demon = rel("17", 122.22)
    c_izg = rel("17", 123.12)
    c_ne1 = rel("17", 125.3)
    c_ne2 = rel("17", 126.7)
    c_obr = rel("17", 128.0)
    img = foto_bg(F17, t, dur, dark=0.6, zoom=0.1, cx=0.5, cy=0.45, bw=0.3)
    lays = [label("ЦЕЛЬ ОН ФОРМУЛИРОВАЛ ТАК", C.seg(t, c_cel, c_cel + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_cel, c_cel + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("sam", C.seg(t, c_cel + 0.3, c_cel + 0.8), W * 0.80, 150, px=36)]
    kp = C.seg(t, c_putin, c_putin + 0.35)
    kd = C.seg(t, c_demon, c_demon + 0.35)
    if kp > 0:
        lays.append(word("ПУТИН —", kp, H * 0.42, 130, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=30))
    if kd > 0:
        lays.append(word("ДЕМОН", kd, H * 0.42 + 140, 150, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=30))
    rows = [("НЕ ПОБЕДИТЬ НА ВЫБОРАХ", c_ne1, True), ("НЕ СВЕРГНУТЬ СИЛОЙ", c_ne2, True), ("ИЗГНАТЬ ОБРЯДОМ", c_obr, False)]
    for i, (txt, c, strike) in enumerate(rows):
        k = C.seg(t, c, c + 0.35)
        if k > 0:
            y = H * 0.40 + i * 96
            lays.append(word(txt, k, y, 60, "head", C.WHITE if not strike else C.GREY_L, 0.08, x=W * 0.52, anchor="ls", rise=20, maxw=W * 0.45))
            if strike:
                lays.append(red_line(C.seg(t, c + 0.3, c + 0.6), W * 0.52 - 6, W * 0.52 + 560, y - 22, 5))
    ki = C.seg(t, c_izg, c_izg + 0.4)
    lays.append(label("ИЗГНАТЬ ИЗ КРЕМЛЯ", ki, H * 0.40 - 60, 34, C.GREY_L, x=W * 0.52, anchor="ls", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_demon, c_obr):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.35)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 17b · вторая цель: народовластие ═════════════════════════
@scene("17b")
def s17b(t, dur):
    c_vt = rel("17b", 129.52)
    c_rezhe = rel("17b", 130.9)
    c_vosst = rel("17b", 131.6)
    c_narod = rel("17b", 132.56)
    img = map_bg(t, dur, "Чита", dark=0.35, zoom=0.08)
    lays = [label("02 · ВТОРАЯ ЦЕЛЬ", C.seg(t, c_vt, c_vt + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_vt, c_vt + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            label("О КОТОРОЙ ВСПОМИНАЮТ РЕЖЕ", C.seg(t, c_rezhe, c_rezhe + 0.4), 215, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            word("ВОССТАНОВИТЬ", C.seg(t, c_vosst, c_vosst + 0.4), H * 0.50, 110, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=28),
            word("НАРОДОВЛАСТИЕ", C.seg(t, c_narod, c_narod + 0.4), H * 0.50 + 130, 130, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=28, maxw=W * 0.8),
            badge("sam", C.seg(t, c_vt + 0.3, c_vt + 0.8), W * 0.80, 150, px=36)]
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 18 · запомните слово «демон» · титры ролика ═════════════════════════
@scene("18")
def s18(t, dur):
    c_zap = rel("18", 133.6)
    c_sem = rel("18", 135.0)
    c_titr = rel("18", 136.6)
    c_chey = rel("18", 138.72)
    c_skoro = rel("18", 139.52)
    fr = fyf_frame(2.0)
    img = C.kb(fyf_bg(2.0, 0.35), t / max(1, dur), 0.05, 0.5, 0.5)
    kph = C.seg(t, c_sem, c_sem + 0.6)
    lays = [word("ЗАПОМНИТЕ СЛОВО", C.seg(t, c_zap, c_zap + 0.4), H * 0.36, 60, "head", C.GREY_L, 0.1, x=SAFE_X, anchor="ls", rise=20),
            word("ДЕМОН", C.seg(t, c_zap + 0.3, c_zap + 0.7), H * 0.36 + 150, 170, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=30),
            red_line(C.seg(t, c_zap + 0.6, c_zap + 1.0), SAFE_X, SAFE_X + 520, H * 0.36 + 180, 6)]
    if kph > 0:
        lays.append(phone_layer(fr, W * 0.74, H * 0.52, 0.9, kph))
        lays.append(label("ЧЕРЕЗ СЕМЬ ЛЕТ · ТИТРЫ ТОГО САМОГО РОЛИКА", C.seg(t, c_titr, c_titr + 0.4), H - 120, 30, C.WHITE, x=W * 0.74, anchor="ms", track=0.3))
        lays.append(badge("titry", C.seg(t, c_titr + 0.2, c_titr + 0.7), W * 0.74, 150, px=36))
    kq = C.seg(t, c_chey, c_chey + 0.4)
    if kq > 0:
        lays.append(word("ЧЕЙ ГОЛОС?", kq, H * 0.84, 90, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=26))
        lays.append(label("РАЗБЕРЁМ СОВСЕМ СКОРО", C.seg(t, c_skoro, c_skoro + 0.4), H * 0.84 + 50, 28, C.GREY, x=SAFE_X, anchor="ls", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_sem, 0.08, 0.35) if t >= c_sem else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 19 · 4 июля 2019 · Чита · интервью ═════════════════════════
@scene("19")
def s19(t, dur):
    c_4 = rel("19", 141.0)
    c_int = rel("19", 143.4)
    c_chita = rel("19", 144.4)
    c_cep = rel("19", 145.28)
    img = foto_bg(F19, t, dur, dark=0.5, zoom=0.12, cx=0.5, cy=0.45, bw=0.3)
    lays = [K.date_tag("4 ИЮЛЯ 2019", C.seg(t, c_4, c_4 + 0.4)),
            C.caption("Чита", None, None, k=C.seg(t, c_chita, c_chita + 0.5))]
    lays += card_in("svoboda_chita", t, c_int, W * 0.32, H * 0.52, scale=0.6, side=-1)
    lays.append(word("ЧИТА", C.seg(t, c_chita, c_chita + 0.35), H * 0.48, 150, "head", C.WHITE, 0.1, x=W * 0.62, anchor="ls", rise=30))
    lays.append(word("И РИСУЕТ ЦЕПОЧКУ", C.seg(t, c_cep, c_cep + 0.4), H * 0.48 + 110, 72, "head", C.WHITE, 0.1, x=W * 0.62, anchor="ls", rise=22, maxw=W * 0.36))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t, 0.08, 0.35), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 20 · ЦЕПОЧКА ГОРОДОВ (новый приём) ═════════════════════════
@scene("20")
def s20(t, dur):
    c_chita = rel("20", 148.10)
    c_bur = rel("20", 150.6)
    c_irk = rel("20", 151.8)
    c_kras = rel("20", 152.50)
    c_novo = rel("20", 153.38)
    c_ne = rel("20", 154.5)
    cues = [c_chita, c_bur, c_irk, c_kras, c_novo]
    base = map_base(ZOOM_SIB, 2.4)
    kn = C.seg(t, c_ne, c_ne + 0.6)
    lays = []
    for i in range(1, len(CHAIN)):
        k = C.seg(t, cues[i] - 0.3, cues[i] + 0.3)
        if k > 0:
            lays.append(K.line_layer(CHAIN_PTS[i - 1:i + 1], k, okno=ZOOM_SIB, width=4, dash=(16, 12), glow=True, head=True))
    for i, name in enumerate(CHAIN):
        k = C.seg(t, cues[i], cues[i] + 0.45)
        x, y = ZOOM_SIB.xy(*K.CITIES[name])
        if k > 0:
            lays.append(rings_at(x, y, t, k * (1 - 0.7 * kn), a0=150, r1=90))
            lays.append(city_polaroid(name, k, okno=ZOOM_SIB) if name != "Чита" else None)
    lays.append(K.city_layer(CHAIN, C.seg(t, c_chita, c_chita + 0.4), okno=ZOOM_SIB, px=26, side={"Чита": "r", "Улан-Удэ": "r", "Иркутск": "l", "Красноярск": "r", "Новосибирск": "l"}))
    lays.append(label("ЕСЛИ ЕГО ПОДДЕРЖИТ ЧИТА", C.seg(t, c_chita, c_chita + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    lays.append(red_line(C.seg(t, c_chita, c_chita + 0.4), SAFE_X, SAFE_X + 90, 168, 3))
    img = C.over(base, *lays).convert("RGB")
    if kn > 0:
        img = C.fade(img, 1 - 0.45 * kn)
        img = C.over(img, word("НЕ ВИДЕНИЕ · НЕ КАРТА БУДУЩЕГО", kn, H * 0.84, 80, "head", C.WHITE, 0.1, rise=26)).convert("RGB")
    img = V.zoom_at(img, 1.0 + 0.08 * C.smoother(C.clamp(t / max(1, dur))), W * 0.5, H * 0.45)
    for c in cues:
        if c <= t < c + 0.08:
            img = flash(img, t - c, 0.08, 0.25)
    return C.finish(C.grain(img, t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 21 · условие · самоуправление · имена называет собеседник ═════════════════════════
@scene("21")
def s21(t, dur):
    c_usl = rel("21", 156.45)
    c_esli = rel("21", 157.3)
    c_samo = rel("21", 160.0)
    c_dobr = rel("21", 161.4)
    c_imena = rel("21", 162.58)
    c_sobes = rel("21", 165.30)
    img = map_bg(t, dur, "Чита", dark=0.35, zoom=0.07)
    lays = [label("ЭТО УСЛОВИЕ", C.seg(t, c_usl, c_usl + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_usl, c_usl + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            word("ЕСЛИ ПОДДЕРЖАТ", C.seg(t, c_esli, c_esli + 0.4), H * 0.46, 130, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=30),
            badge("sam", C.seg(t, c_samo - 0.3, c_samo + 0.2), W * 0.80, 150, px=36),
            word("САМОУПРАВЛЕНИЕ", C.seg(t, c_samo, c_samo + 0.4), H * 0.46 + 110, 70, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=20),
            word("ДОБРОВОЛЬНОСТЬ", C.seg(t, c_dobr, c_dobr + 0.4), H * 0.46 + 190, 70, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=20)]
    ki = C.seg(t, c_imena, c_imena + 0.4)
    if ki > 0:
        lays.append(word("ИМЕНА РУКОВОДИТЕЛЕЙ", ki, H * 0.84, 72, "head", C.GREY_L, 0.1, x=SAFE_X, anchor="ls", rise=22))
        lays.append(label("ПРЕДЛАГАЕТ НЕ ОН — ИХ НАЗЫВАЕТ СОБЕСЕДНИК", C.seg(t, c_sobes - 0.8, c_sobes - 0.3), H * 0.84 + 50, 30, C.WHITE, x=SAFE_X, anchor="ls", track=0.3))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 22 · митинг 12 июля · запись сохранилась · 15–20 человек ═════════════════════════
@scene("22")
def s22(t, dur):
    c_12 = rel("22", 166.2)
    c_miting = rel("22", 168.8)
    c_sobr = rel("22", 170.5)
    c_zapis = rel("22", 172.01)
    c_oseni = rel("22", 173.8)
    c_lyudi = rel("22", 175.3)

    def a_miting(tt, d):
        img = map_bg(tt, d, "Чита", dark=0.35, zoom=0.08, route=False)
        lays = [K.date_tag("12 ИЮЛЯ 2019", C.seg(tt, 0.05, 0.4)),
                K.city_layer(["Чита"], 1.0, okno=RUS, px=30)]
        lays += card_in("yakutiainfo_miting", tt, c_miting - c_12, W * 0.34, H * 0.50, scale=0.6, side=-1)
        lays.append(word("МИТИНГ В ЧИТЕ", C.seg(tt, c_miting - c_12, c_miting - c_12 + 0.4), H * 0.44, 90, "head", C.WHITE, 0.08, x=W * 0.62, anchor="ls", rise=24, maxw=W * 0.36))
        lays.append(word("НАРОДНЫЕ СОБРАНИЯ", C.seg(tt, c_sobr - c_12, c_sobr - c_12 + 0.4), H * 0.44 + 100, 70, "head", C.WHITE, 0.08, x=W * 0.62, anchor="ls", rise=20, maxw=W * 0.36))
        kz = C.seg(tt, c_zapis - c_12, c_zapis - c_12 + 0.4)
        lays.append(badge("sam", kz, W * 0.62 + 160, H * 0.44 + 190, px=34))
        lays.append(label("ЗАПИСЬ ЭФИРА СОХРАНИЛАСЬ", C.seg(tt, c_zapis - c_12 + 0.3, c_zapis - c_12 + 0.7), H * 0.44 + 260, 28, C.GREY_L, x=W * 0.62, anchor="ls", track=0.3))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    def b_lyudi(tt, d):
        img = foto_bg(F22, tt, d, dark=0.5, zoom=0.1, cx=0.5, cy=0.5, bw=0.3)
        k = C.seg(tt, c_lyudi - c_oseni - 0.3, c_lyudi - c_oseni + 0.9)
        lays = [label("К ОСЕНИ С НИМ ИДУТ", C.seg(tt, 0.05, 0.4), H * 0.3, 40, C.WHITE, track=0.35)]
        if k > 0:
            lays.append(C.big_number("20 ЧЕЛОВЕК", "ПЯТНАДЦАТЬ–ДВАДЦАТЬ", None, k, cx=W * 0.5, cy=H * 0.55, px=240, count_from=0))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    fn, tt, d = shots(t, [(0.0, a_miting), (c_oseni, b_lyudi)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 23 · кстати, о руководителях: женщина — у Кажетты ═════════════════════════
@scene("23")
def s23(t, dur):
    c_kst = rel("23", 176.6)
    c_ruk = rel("23", 177.46)
    c_drug = rel("23", 178.6)
    c_zhen = rel("23", 181.6)
    c_kto = rel("23", 182.42)
    c_kazh = rel("23", 184.6)
    img = C.kb(dark_bg(12, (20, 20, 24)), t / max(1, dur), 0.04, 0.5, 0.5)
    fr = V.vid("kazh23", S0.KAZH, 10.0, size=(640, 360)).at(t)
    kv = C.seg(t, c_drug, c_drug + 0.5)
    lays = [label("КСТАТИ, О РУКОВОДИТЕЛЯХ", C.seg(t, c_kst, c_kst + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_kst, c_kst + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    if kv > 0:
        lays.append(V.portret_layer(video_card(fr, 560, 440, S0.CAP_KAZH), W * 0.30, H * 0.54, kv, ang=-2.0, rise=70))
        lays.append(label("ДРУГАЯ ГЕРОИНЯ ФИЛЬМА", C.seg(t, c_drug + 0.3, c_drug + 0.7), H * 0.90, 28, C.GREY_L, x=W * 0.30, anchor="ms", track=0.3))
    ks = C.seg(t, c_zhen - 0.4, c_zhen + 0.2)
    lays.append(silhouette(ks, W * 0.70, H * 0.54, 440))
    lays.append(word("ЖЕНЩИНА", C.seg(t, c_zhen, c_zhen + 0.4), H * 0.90, 72, "head", C.WHITE, 0.1, x=W * 0.70, anchor="ms", rise=22))
    lays.append(label("ВО ГЛАВЕ РОССИИ · КТО ОНА — КОГДА ДОЙДЁМ ДО КАЖЕТТЫ", C.seg(t, c_kto, c_kto + 0.4), H * 0.90 + 44, 24, C.GREY, x=W * 0.70, anchor="ms", track=0.3))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 24a · 19 сентября 2019 · ночь на трассе · задержан ═════════════════════════
@scene("24")
def s24(t, dur):
    c_19 = rel("24", 184.9)
    c_obr = rel("24", 187.6)
    c_noch = rel("24", 189.40)
    c_gran = rel("24", 191.41)
    c_zad = rel("24", 194.22)
    c_slov = rel("24", 196.66)
    c_nepr = rel("24", 198.14)

    def a_date(tt, d):
        img = map_base(ZOOM_SIB, 2.4)
        bx, by = ZOOM_SIB.xy(*BORDER_BI)
        lays = [K.line_layer(ROUTE[:5], 1.0, okno=ZOOM_SIB, width=4, dash=(16, 12), glow=False, head=False),
                K.date_tag("19 СЕНТЯБРЯ 2019", C.seg(tt, 0.05, 0.4)),
                word("ПОХОД ОБРЫВАЕТСЯ", C.seg(tt, c_obr - c_19, c_obr - c_19 + 0.4), H * 0.84, 100, "head", C.WHITE, 0.1, rise=28)]
        kg = C.seg(tt, c_noch - c_19, c_noch - c_19 + 0.5)
        lays.append(rings_at(bx, by, tt, kg, a0=220, r1=140))
        lays.append(K.city_layer(["граница"], 0.0, okno=ZOOM_SIB))
        lays.append(label("ГРАНИЦА БУРЯТИИ И ИРКУТСКОЙ ОБЛАСТИ", C.seg(tt, c_gran - c_19, c_gran - c_19 + 0.4), H * 0.30, 30, C.WHITE, x=W * 0.5, anchor="ms", track=0.3))
        img = C.over(img, *lays).convert("RGB")
        img = V.zoom_at(img, 1.0 + 0.5 * C.smoother(kg), bx, by)
        return flash(C.grain(img, t, 0.03), tt, 0.08, 0.3)

    def b_night(tt, d):
        img = foto_bg(F24, tt, d, dark=0.6, zoom=0.1, cx=0.5, cy=0.5, bw=0.6)
        lays = [label("НОЧЬЮ · НА СТОЯНКЕ У ФЕДЕРАЛЬНОЙ ТРАССЫ", C.seg(tt, 0.05, 0.45), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.05, 0.45), SAFE_X, SAFE_X + 90, 168, 3),
                word("ЗАДЕРЖАН", C.seg(tt, c_zad - c_noch, c_zad - c_noch + 0.4), H * 0.52, 170, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=34),
                badge("pereskaz", C.seg(tt, c_slov - c_noch, c_slov - c_noch + 0.5), W * 0.78, H * 0.52 - 30, px=36),
                label("ПО СЛОВАМ ЕГО СПУТНИКОВ", C.seg(tt, c_slov - c_noch + 0.3, c_slov - c_noch + 0.7), H * 0.52 + 40, 26, C.GREY_L, x=W * 0.78, anchor="ms", track=0.3),
                word("ЛЮДИ НЕ ПРЕДСТАВИЛИСЬ", C.seg(tt, c_nepr - c_noch, c_nepr - c_noch + 0.4), H * 0.84, 72, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=22)]
        out = C.over(img, *lays).convert("RGB")
        if 0 <= tt - (c_zad - c_noch) < 0.25:
            out = fx.glitch(out, 0.6 * (1 - (tt - (c_zad - c_noch)) / 0.25), seed=int(t * 30), slices=10, shift=80, rgb=12)
        return out

    fn, tt, d = shots(t, [(0.0, a_date), (c_noch, b_night)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 24b · увозят в Якутск · в розыск ═════════════════════════
@scene("24b")
def s24b(t, dur):
    c_uvoz = rel("24b", 199.3)
    c_yak = rel("24b", 201.0)
    c_polic = rel("24b", 201.92)
    c_rozysk = rel("24b", 204.9)
    img = map_base(RUS, 2.4)
    bx, by = RUS.xy(*BORDER_BI)
    yx, yy = RUS.xy(*K.CITIES["Якутск"])
    back = [BORDER_BI, K.CITIES["Чита"], K.CITIES["Нерюнгри"], K.CITIES["Якутск"]]
    kl = C.seg(t, c_uvoz, c_yak + 0.6)
    lays = [K.line_layer(ROUTE[:5], 1.0, okno=RUS, width=3, dash=(16, 12), glow=False, head=False, color=C.GREY2),
            K.line_layer(back, kl, okno=RUS, width=5, glow=True, head=True),
            rings_at(yx, yy, t, C.seg(t, c_yak, c_yak + 0.5), a0=200),
            K.city_layer(["Якутск"], C.seg(t, c_yak, c_yak + 0.4), okno=RUS, px=32),
            word("УВОЗЯТ", C.seg(t, c_uvoz, c_uvoz + 0.35), H * 0.80, 110, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=28),
            word("И ВОЗВРАЩАЮТ В ЯКУТСК", C.seg(t, c_yak, c_yak + 0.4), H * 0.80 + 70, 60, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=20)]
    lays += card_in("snob_zaderzhan", t, c_polic, W * 0.70, H * 0.40, scale=0.55, side=1)
    kr = C.seg(t, c_rozysk, c_rozysk + 0.5)
    lays.append(shtamp("В РОЗЫСК", kr, W * 0.70, H * 0.62, angle=-10.0, px=90))
    img = C.over(img, *lays).convert("RGB")
    img = V.zoom_at(img, 1.12, (bx + yx) / 2, (by + yy) / 2)
    return C.finish(flash(C.grain(img, t, 0.03), t - c_rozysk, 0.08, 0.35) if t >= c_rozysk else C.grain(img, t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 25 · 3 000 из 8 000 км · к 2021 году ═════════════════════════
@scene("25")
def s25(t, dur):
    c_polg = rel("25", 206.58)
    c_3000 = rel("25", 208.2)
    c_iz8 = rel("25", 209.6)
    c_mosk = rel("25", 210.4)
    c_21 = rel("25", 212.9)
    img = map_base(RUS, 2.4)
    yx, yy = RUS.xy(*K.CITIES["Якутск"])
    mx, my = RUS.xy(*K.CITIES["Москва"])
    k3 = C.seg(t, c_polg, c_3000 + 0.8)
    lays = [K.line_layer(ROUTE, 1.0, okno=RUS, width=3, dash=(16, 12), glow=False, head=False, color=C.GREY2),
            K.line_layer(ROUTE, 0.37 * C.out_cubic(k3), okno=RUS, width=5, glow=True, head=True),
            K.city_layer(["Якутск", "Москва"], 1.0, okno=RUS, px=28, side={"Москва": "r"}),
            label("ЗА ПОЛГОДА", C.seg(t, c_polg, c_polg + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_polg, c_polg + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    if k3 > 0:
        lays.append(C.big_number("3 000 КМ", None, None, C.seg(t, c_3000 - 0.4, c_3000 + 0.8), cx=W * 0.33, cy=H * 0.46, px=200, count_from=0))
    ki = C.seg(t, c_iz8, c_iz8 + 0.4)
    lays.append(word("ИЗ ВОСЬМИ ТЫСЯЧ", ki, H * 0.46 + 110, 60, "head", C.GREY_L, 0.1, x=W * 0.33, anchor="ms", rise=18))
    km = C.seg(t, c_21, c_21 + 0.5)
    lays.append(K.date_tag("К 2021 ГОДУ", km, sub="собирался дойти до Москвы"))
    img = C.over(img, *lays).convert("RGB")
    return C.finish(C.grain(img, t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 26 · октябрь 2019: большое интервью · 2021 назначено Богом ═════════════════════════
@scene("26")
def s26(t, dur):
    c_posle = rel("26", 213.9)
    c_okt = rel("26", 215.38)
    c_int = rel("26", 216.34)
    c_god = rel("26", 218.4)
    c_izg = rel("26", 219.75)
    c_slov = rel("26", 220.66)
    c_bog = rel("26", 221.70)
    c_21 = rel("26", 222.9)
    c_sam = rel("26", 224.58)
    img = C.kb(dark_bg(13, (18, 18, 22)), t / max(1, dur), 0.04, 0.5, 0.5)
    lays = [label("УЖЕ ПОСЛЕ ЗАДЕРЖАНИЯ", C.seg(t, c_posle, c_posle + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_posle, c_posle + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("ОКТЯБРЬ 2019", C.seg(t, c_okt, c_okt + 0.4))]
    lays += card_in("lesmedia_2019", t, c_int, W * 0.30, H * 0.52, scale=0.62, side=-1)
    lays.append(word("В НЁМ ОН НАЗЫВАЕТ ГОД", C.seg(t, c_god, c_god + 0.4), H * 0.36, 60, "head", C.GREY_L, 0.1, x=W * 0.58, anchor="ls", rise=20, maxw=W * 0.4))
    kf = C.seg(t, c_izg, c_21 + 0.3)
    if kf > 0:
        lays.append(fx.flip_number(["2019", "2020", "2021"], kf, W * 0.76, H * 0.56, 260))
        if kf >= 1:
            lays.append(C.text_layer(["2021"], "head", 260, C.RED, W * 0.76, H * 0.56 + 260 * 0.36, "ms", 0.02, a=C.seg(t, c_21 + 0.3, c_21 + 0.6)))
    lays.append(badge("sam", C.seg(t, c_slov, c_slov + 0.5), W * 0.76, H * 0.56 + 160, px=36))
    lays.append(label("ИЗГНАНИЕ НАЗНАЧЕНО БОГОМ", C.seg(t, c_bog, c_bog + 0.4), H * 0.56 + 230, 30, C.WHITE, x=W * 0.76, anchor="ms", track=0.3))
    lays.append(label("И САМ ОН В НЁМ УЧАСТВУЕТ", C.seg(t, c_sam, c_sam + 0.4), H * 0.56 + 270, 26, C.GREY, x=W * 0.76, anchor="ms", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_21, 0.08, 0.35) if t >= c_21 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 27a · ПРОТИВОРЕЧИЕ (новый приём): называет дату / не предсказывает ═════════════════════════
@scene("27")
def s27(t, dur):
    c_otk = rel("27", 228.3)
    c_gad = rel("27", 230.4)
    c_chel = rel("27", 230.9)
    c_tut = rel("27", 232.85)
    c_ne = rel("27", 233.82)
    c_prot = rel("27", 235.3)
    c_vsyu = rel("27", 236.6)
    img = C.kb(dark_bg(14, (16, 16, 20)), t / max(1, dur), 0.04, 0.5, 0.5)
    # фоном — чуть видная карта, чтобы не «слова на чёрном»
    mp = C.fade(map_base(RUS, 1.6), 0.35)
    img = Image.blend(img, C.kb(mp, t / max(1, dur), 0.06, 0.5, 0.5), 0.6)
    lays = [label("В ТОМ ЖЕ РАЗГОВОРЕ", C.seg(t, c_otk, c_otk + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_otk, c_otk + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            label("ОТКАЗЫВАЕТСЯ ОТ РОЛИ ГАДАТЕЛЯ", C.seg(t, c_gad, c_gad + 0.4), 215, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
    k1 = C.seg(t, c_chel, c_chel + 0.6)
    k2 = C.seg(t, c_tut, c_tut + 0.6)
    if k1 > 0:
        lays.append(seam_split("НАЗЫВАЕТ ДАТУ", "НЕ ПРЕДСКАЗЫВАЕТ" if k2 > 0 else "", max(k1, k2), t, px=96))
    kp = C.seg(t, c_prot, c_prot + 0.45)
    lays.append(word("ПРОТИВОРЕЧИЕ", kp, H * 0.84, 110, "head", C.WHITE, 0.1, rise=30))
    lays.append(label("ПРОЙДЁТ ЧЕРЕЗ ВСЮ ЕГО ИСТОРИЮ", C.seg(t, c_vsyu, c_vsyu + 0.4), H * 0.84 + 50, 30, C.GREY_L, track=0.3))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_chel, c_tut):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.3)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 27b · год назван 2021, не 2027 ═════════════════════════
@scene("27b")
def s27b(t, dur):
    c_zam = rel("27b", 238.5)
    c_21 = rel("27b", 240.6)
    c_ne27 = rel("27b", 241.6)
    img = C.kb(dark_bg(14, (16, 16, 20)), t / max(1, dur), 0.04, 0.5, 0.5)
    mp = C.fade(map_base(RUS, 1.6), 0.35)
    img = Image.blend(img, C.kb(mp, t / max(1, dur), 0.06, 0.5, 0.5), 0.6)
    lays = [label("ЗАМЕТЬТЕ · ГОД НАЗВАН", C.seg(t, c_zam, c_zam + 0.4), H * 0.30, 44, C.WHITE, track=0.4)]
    k21 = C.seg(t, c_21, c_21 + 0.4)
    if k21 > 0:
        lays.append(word("2021", k21, H * 0.58, 300, "head", C.WHITE, 0.04, x=W * 0.32, anchor="ms", rise=40))
    k27 = C.seg(t, c_ne27, c_ne27 + 0.4)
    if k27 > 0:
        lays.append(word("2027", k27, H * 0.58, 300, "head", C.GREY2, 0.04, x=W * 0.70, anchor="ms", rise=40))
        lays.append(red_line(C.seg(t, c_ne27 + 0.3, c_ne27 + 0.7), W * 0.70 - 300, W * 0.70 + 300, H * 0.58 - 100, 10))
        lays.append(label("НЕ ДВАДЦАТЬ СЕДЬМОЙ", C.seg(t, c_ne27 + 0.4, c_ne27 + 0.8), H * 0.58 + 80, 30, C.GREY_L, x=W * 0.70, anchor="ms", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_21, 0.08, 0.3) if t >= c_21 else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 28 · есть ли 2027 хоть у кого-то — ответ в конце ═════════════════════════
@scene("28")
def s28(t, dur):
    c_est = rel("28", 243.28)
    c_sham = rel("28", 245.10)
    c_otv = rel("28", 245.97)
    img = map_bg(t, dur, "Иркутск", dark=0.5, zoom=0.05)
    k = C.seg(t, c_est, c_est + 0.9)
    lays = [V.cifry(k, t, px=400, text="2027", color=C.WHITE, glow=0.6 if k >= 1 else 0.3 * k),
            label("ЕСТЬ ЛИ ОН ХОТЬ У КОГО-ТО ИЗ ШАМАНОВ", C.seg(t, c_sham - 0.6, c_sham), H * 0.5 + 290, 32, C.WHITE, track=0.35),
            label("ОТВЕТ — В КОНЦЕ", C.seg(t, c_otv, c_otv + 0.4), H * 0.5 + 340, 30, C.GREY_L, track=0.35)]
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 29 · отдельная глава впереди · проверим его сроки ═════════════════════════
@scene("29")
def s29(t, dur):
    c_chto = rel("29", 247.1)
    c_glava = rel("29", 249.68)
    c_vper = rel("29", 251.5)
    c_prov = rel("29", 252.2)
    c_tri = rel("29", 253.80)
    img = foto_bg(F29, t, dur, dark=0.6, zoom=0.1, cx=0.5, cy=0.45, bw=0.7)
    lays = [label("ЧТО БЫЛО С ГАБЫШЕВЫМ ПОСЛЕ ЗАДЕРЖАНИЯ", C.seg(t, c_chto, c_chto + 0.4), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_chto, c_chto + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            word("ОТДЕЛЬНАЯ ГЛАВА", C.seg(t, c_glava, c_glava + 0.4), H * 0.42, 90, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=24),
            label("ОНА ВПЕРЕДИ", C.seg(t, c_vper, c_vper + 0.4), H * 0.42 + 50, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
    kp = C.seg(t, c_prov, c_prov + 0.4)
    if kp > 0:
        lays.append(word("ПРОВЕРИМ ЕГО СРОКИ", kp, H * 0.80, 110, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=28, maxw=W * 0.8))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 30a · их было три · таблица ═════════════════════════
@scene("30")
def s30(t, dur):
    c_tri = rel("30", 253.80)
    c_por = rel("30", 255.3)
    c_chto = rel("30", 256.46)
    c_vysh = rel("30", 258.38)
    img = C.kb(dark_bg(15, (16, 16, 20)), t / max(1, dur), 0.03, 0.5, 0.5)
    mp = C.fade(map_base(RUS, 1.4), 0.3)
    img = Image.blend(img, C.kb(mp, t / max(1, dur), 0.05, 0.5, 0.5), 0.5)
    kt = C.seg(t, c_tri, c_tri + 0.8)
    lays = [C.big_number("3 СРОКА", "ИХ БЫЛО", None, kt, cx=W * 0.5, cy=H * 0.42, px=260, count_from=0) if kt > 0 and t < c_chto else None]
    kh = C.seg(t, c_chto, c_chto + 0.6)
    if kh > 0:
        lays.append(tablica(kh, [0, 0, 0], []))
        lays.append(label("ТЕПЕРЬ ПО ПОРЯДКУ", C.seg(t, c_por, c_por + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 30b · обещание первое · Путин остался · инаугурация 2024 ═════════════════════════
@scene("30b")
def s30b(t, dur):
    c_ob1 = rel("30b", 259.2)
    c_okt = rel("30b", 260.3)
    c_izg = rel("30b", 262.2)
    c_bylo = rel("30b", 264.38)
    c_ostal = rel("30b", 265.6)
    c_7may = rel("30b", 267.82)
    c_srok = rel("30b", 270.9)

    def a_row(tt, d):
        img = C.kb(dark_bg(15, (16, 16, 20)), tt / max(1, d), 0.03, 0.5, 0.5)
        mp = C.fade(map_base(RUS, 1.4), 0.3)
        img = Image.blend(img, C.kb(mp, tt / max(1, d), 0.05, 0.5, 0.5), 0.5)
        lays = [tablica(1.0, [C.seg(tt, c_okt - c_ob1 - 0.3, c_okt - c_ob1 + 0.3), 0, 0], []),
                label("ОБЕЩАНИЕ ПЕРВОЕ", C.seg(tt, 0.05, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                badge("sam", C.seg(tt, c_izg - c_ob1, c_izg - c_ob1 + 0.5), W * 0.80, 150, px=36)]
        return C.over(img, *lays).convert("RGB")

    def b_bylo(tt, d):
        img = foto_bg(F30, tt, d, dark=0.45, zoom=0.12, cx=0.5, cy=0.35, bw=0.0)
        lays = [label("ЧТО БЫЛО НА САМОМ ДЕЛЕ", C.seg(tt, 0.05, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.05, 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                word("ПУТИН ОСТАЛСЯ В КРЕМЛЕ", C.seg(tt, c_ostal - c_bylo, c_ostal - c_bylo + 0.4), H * 0.80, 100, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=28, maxw=W * 0.8),
                K.date_tag("7 МАЯ 2024", C.seg(tt, c_7may - c_bylo, c_7may - c_bylo + 0.4), sub="новый срок"),
                C.caption("Москва · инаугурация", "7 мая 2024", None, k=C.seg(tt, c_7may - c_bylo + 0.3, c_7may - c_bylo + 0.8)),
                shtamp("ПРОШЁЛ", C.seg(tt, c_srok - c_bylo, c_srok - c_bylo + 0.5), W * 0.72, H * 0.40, angle=-10.0, px=110)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_row), (c_bylo, b_bylo)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 31a · обещание второе · через два месяца ═════════════════════════
@scene("31")
def s31(t, dur):
    c_ob2 = rel("31", 272.0)
    c_may = rel("31", 273.29)
    c_rolik = rel("31", 275.0)
    c_svob = rel("31", 276.6)
    c_2mes = rel("31", 278.13)
    img = C.kb(dark_bg(15, (16, 16, 20)), t / max(1, dur), 0.03, 0.5, 0.5)
    mp = C.fade(map_base(RUS, 1.4), 0.3)
    img = Image.blend(img, C.kb(mp, t / max(1, dur), 0.05, 0.5, 0.5), 0.5)
    lays = [tablica(1.0, [1.0, C.seg(t, c_may - 0.3, c_may + 0.3), 0], [("ПРОШЁЛ", 1.0)]),
            label("ОБЕЩАНИЕ ВТОРОЕ", C.seg(t, c_ob2, c_ob2 + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35)]
    lays += card_in("svoboda_2mes", t, c_rolik, W * 0.74, H * 0.72, scale=0.5, side=1)
    lays.append(word("СВОБОДА ЧЕРЕЗ ДВА МЕСЯЦА", C.seg(t, c_2mes - 0.5, c_2mes), H * 0.90, 72, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=22, maxw=W * 0.55))
    lays.append(badge("sam", C.seg(t, c_svob, c_svob + 0.5), SAFE_X + 180, H * 0.90 - 110, px=34))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 31b · УДАЛЁННЫЙ ОРИГИНАЛ (новый приём) · июль 2020 ничем не отмечен ═════════════════════════
@scene("31b")
def s31b(t, dur):
    c_orig = rel("31b", 279.3)
    c_publ = rel("31b", 280.70)
    c_den = rel("31b", 283.07)
    c_iyul = rel("31b", 285.9)
    c_ne = rel("31b", 288.0)

    def a_raspad(tt, d):
        fr = fyf_frame(5.0)
        base = fyf_bg(5.0, 0.35)
        ph = phone_layer(fr, W * 0.5, H * 0.52, 0.9, 1.0)
        frozen = C.over(base, ph).convert("RGB")
        kr = C.seg(tt, 0.4, 2.2)
        img = fx.raspad(frozen, kr, seed=9, amp=320.0, bg=(8, 8, 10))
        lays = [word("ОРИГИНАЛ УДАЛЁН", C.seg(tt, 0.1, 0.5), H * 0.84, 110, "head", C.WHITE, 0.1, rise=30),
                label("ЗНАЕМ О НЁМ ПО ПУБЛИКАЦИЯМ ТЕХ ДНЕЙ", C.seg(tt, c_publ - c_orig, c_publ - c_orig + 0.4), H * 0.84 + 50, 30, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def b_kalendar(tt, d):
        img = C.kb(dark_bg(16, (16, 16, 20)), tt / max(1, d), 0.03, 0.5, 0.5)
        card = paper_card("iyul2020", 520, 600, ["две тысячи двадцатый"], big="ИЮЛЬ", seed=9, blur_lines=False)
        kk = C.out_cubic(C.seg(tt, 0.1, 0.6))
        lays = [label("ОТ КАКОГО ДНЯ СЧИТАТЬ ДВА МЕСЯЦА — НЕ УТОЧНИЛ", C.seg(tt, 0.05, 0.45), 150, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3),
                V.card_layer(card, W * 0.68, H * 0.52 + 60 * (1 - kk), scale=0.85 + 0.15 * kk, tilt=0.4, rot=-3.0, a=min(1.0, kk * 2)),
                word("ИЮЛЬ 2020", C.seg(tt, c_iyul - c_den, c_iyul - c_den + 0.4), H * 0.50, 120, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=28),
                word("НИЧЕМ НЕ ОТМЕЧЕН", C.seg(tt, c_ne - c_den, c_ne - c_den + 0.4), H * 0.50 + 110, 80, "head", C.GREY_L, 0.1, x=SAFE_X, anchor="ls", rise=22, maxw=W * 0.5)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_raspad), (c_den, b_kalendar)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 32a · поворот: «я смирился» ═════════════════════════
@scene("32")
def s32(t, dur):
    c_dal = rel("32", 289.1)
    c_pov = rel("32", 289.89)
    c_31 = rel("32", 291.0)
    c_zag = rel("32", 293.6)
    c_smir = rel("32", 295.0)
    c_otk = rel("32", 296.5)
    c_bud = rel("32", 298.94)
    img = C.kb(dark_bg(17, (18, 18, 22)), t / max(1, dur), 0.04, 0.5, 0.5)
    lays = [label("ДАЛЬШЕ — ПОВОРОТ", C.seg(t, c_dal, c_dal + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_dal, c_dal + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            K.date_tag("31 ИЮЛЯ 2020", C.seg(t, c_31, c_31 + 0.4))]
    lays += card_in("smirilsya", t, c_zag, W * 0.32, H * 0.54, scale=0.64, side=-1)
    ks = C.seg(t, c_smir, c_smir + 0.5)
    if ks > 0:
        lays.append(fx.typed("«Я смирился»", ks, "serif", 110, C.WHITE, W * 0.58, H * 0.46, 0.0, True, t))
    lays.append(badge("sam", C.seg(t, c_smir + 0.4, c_smir + 0.9), W * 0.58 + 160, H * 0.46 + 70, px=36))
    lays.append(word("ОТКАЗЫВАЕТСЯ ОТ ПРЕЖНИХ ЗАЯВЛЕНИЙ", C.seg(t, c_otk, c_otk + 0.4), H * 0.72, 54, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=18, maxw=W * 0.38))
    lays.append(label("ЧТО УМЕЕТ ПРЕДСКАЗЫВАТЬ БУДУЩЕЕ", C.seg(t, c_bud, c_bud + 0.4), H * 0.72 + 44, 28, C.GREY_L, x=W * 0.58, anchor="ls", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_smir, 0.08, 0.3) if t >= c_smir else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 32b · почему — не знаем · фиксируем: позиция была ═════════════════════════
@scene("32b")
def s32b(t, dur):
    c_poch = rel("32b", 303.06)
    c_nez = rel("32b", 304.42)
    c_gad = rel("32b", 305.6)
    c_fix = rel("32b", 307.14)
    c_poz = rel("32b", 308.0)
    img = C.kb(dark_bg(17, (18, 18, 22)), t / max(1, dur), 0.04, 0.5, 0.5)
    card = V.page_card("smirilsya")
    lays = [V.card_layer(card, W * 0.32, H * 0.54, scale=0.64, tilt=-0.2, rot=2.0, a=0.6),
            word("ПОЧЕМУ ОН ТАК СКАЗАЛ?", C.seg(t, c_poch, c_poch + 0.4), H * 0.40, 72, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=22, maxw=W * 0.38),
            label("МЫ НЕ ЗНАЕМ И ГАДАТЬ НЕ СТАНЕМ", C.seg(t, c_nez, c_nez + 0.4), H * 0.40 + 50, 30, C.GREY_L, x=W * 0.58, anchor="ls", track=0.3),
            label("ФИКСИРУЕМ", C.seg(t, c_fix, c_fix + 0.3), H * 0.66, 34, C.WHITE, x=W * 0.58, anchor="ls", track=0.4),
            shtamp("ПОЗИЦИЯ БЫЛА", C.seg(t, c_poz, c_poz + 0.5), W * 0.72, H * 0.76, angle=-8.0, px=80)]
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_poz, 0.08, 0.3) if t >= c_poz else out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 33 · держите в голове · ролик 2026 назван «предсказанием шамана» ═════════════════════════
@scene("33")
def s33(t, dur):
    c_derzh = rel("33", 308.6)
    c_rolik = rel("33", 310.69)
    c_nazvan = rel("33", 313.6)
    c_kto = rel("33", 315.94)
    c_doyd = rel("33", 316.62)
    fr = fyf_frame(0.5)
    img = C.kb(fyf_bg(0.5, 0.35), t / max(1, dur), 0.05, 0.5, 0.5)
    kph = C.seg(t, c_rolik, c_rolik + 0.6)
    # наезд на шапку ролика «ПРЕДСКАЗАНИЕ ШАМАНА»
    kz = C.seg(t, c_nazvan, c_nazvan + 0.8)
    lays = [label("ДЕРЖИТЕ ЭТО ИНТЕРВЬЮ В ГОЛОВЕ", C.seg(t, c_derzh, c_derzh + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_derzh, c_derzh + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    if kph > 0:
        lays.append(phone_layer(fr, W * 0.68, H * 0.52 + 180 * C.smoother(kz), 0.9 + 0.5 * C.smoother(kz), kph))
        lays.append(badge("titry", C.seg(t, c_nazvan + 0.4, c_nazvan + 0.9), W * 0.30, H * 0.52, px=40))
        lays.append(label("ПРЯМО НА ЭКРАНЕ НАЗВАН ПРЕДСКАЗАНИЕМ ШАМАНА", C.seg(t, c_nazvan + 0.5, c_nazvan + 0.9), H * 0.52 + 70, 26, C.GREY_L, x=W * 0.30, anchor="ms", track=0.3))
    lays.append(word("КТО ЕГО ТАК НАЗВАЛ?", C.seg(t, c_kto, c_kto + 0.4), H * 0.84, 80, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=24, maxw=W * 0.5))
    lays.append(label("СЕЙЧАС ДОЙДЁМ", C.seg(t, c_doyd, c_doyd + 0.4), H * 0.84 + 50, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_rolik, 0.08, 0.3) if t >= c_rolik else out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 34a · обещание третье · август 2021 · не случилось ═════════════════════════
@scene("34")
def s34(t, dur):
    c_ob3 = rel("34", 318.03)
    c_yan = rel("34", 319.61)
    c_srok = rel("34", 323.2)
    c_avg = rel("34", 325.38)
    c_27 = rel("34", 326.5)
    c_zad = rel("34", 327.6)
    c_proh = rel("34", 328.72)
    c_ne = rel("34", 331.30)

    def a_row(tt, d):
        img = C.kb(dark_bg(15, (16, 16, 20)), tt / max(1, d), 0.03, 0.5, 0.5)
        mp = C.fade(map_base(RUS, 1.4), 0.3)
        img = Image.blend(img, C.kb(mp, tt / max(1, d), 0.05, 0.5, 0.5), 0.5)
        lays = [tablica(1.0, [1.0, 1.0, C.seg(tt, c_yan - c_ob3 - 0.3, c_yan - c_ob3 + 0.3)], [("ПРОШЁЛ", 1.0), ("ПРОШЁЛ", 1.0)]),
                label("ОБЕЩАНИЕ ТРЕТЬЕ", C.seg(tt, 0.05, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                badge("sam", C.seg(tt, c_srok - c_ob3, c_srok - c_ob3 + 0.5), W * 0.80, 150, px=36)]
        lays += card_in("svoboda_2021", tt, c_yan - c_ob3 + 0.4, W * 0.76, H * 0.76, scale=0.48, side=1)
        return C.over(img, *lays).convert("RGB")

    def b_avg(tt, d):
        img = foto_bg(F34, tt, d, dark=0.55, zoom=0.1, cx=0.5, cy=0.4, bw=0.3)
        kf = C.seg(tt, 0.0, 0.5)
        lays = [word("ДЕМОН ПАДЁТ К АВГУСТУ", kf, H * 0.36, 90, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=24, maxw=W * 0.7),
                K.date_tag("27 ЯНВАРЯ 2021", C.seg(tt, c_27 - c_avg, c_27 - c_avg + 0.4), sub="задержан"),
                C.text_layer(["АВГУСТ 2021"], "head", 190, C.RED, W * 0.5, H * 0.62 + 190 * 0.36, "ms", 0.02, a=C.seg(tt, c_proh - c_avg - 0.3, c_proh - c_avg), halo=0.5),
                red_line(C.seg(tt, c_proh - c_avg + 0.2, c_proh - c_avg + 0.6), W * 0.22, W * 0.78, H * 0.62 + 8, 10),
                shtamp("НЕ СЛУЧИЛОСЬ", C.seg(tt, c_ne - c_avg, c_ne - c_avg + 0.5), W * 0.5, H * 0.84, angle=-6.0, px=90)]
        out = C.over(img, *lays).convert("RGB")
        return flash(out, tt - (c_ne - c_avg), 0.08, 0.35) if tt >= c_ne - c_avg else out

    fn, tt, d = shots(t, [(0.0, a_row), (c_avg, b_avg)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 34b · голоса почти нет · остаются пересказы ═════════════════════════
@scene("34b")
def s34b(t, dur):
    c_posle = rel("34b", 332.1)
    c_golos = rel("34b", 333.6)
    c_pochti = rel("34b", 334.42)
    c_per = rel("34b", 335.6)
    img = C.kb(dark_bg(18, (14, 14, 17)), t / max(1, dur), 0.04, 0.5, 0.5)
    mp = C.fade(map_base(RUS, 1.4), 0.3)
    img = Image.blend(img, C.kb(mp, t / max(1, dur), 0.05, 0.5, 0.5), 0.5)
    kb_ = C.seg(t, c_golos, c_golos + 0.5)
    lays = [label("ПОСЛЕ ЭТОГО", C.seg(t, c_posle, c_posle + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_posle, c_posle + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("sam", kb_, W * 0.30, H * 0.50, px=52, a=1 - 0.6 * C.seg(t, c_pochti, c_pochti + 0.5)),
            label("ЕГО СОБСТВЕННОГО ГОЛОСА МЫ ПОЧТИ НЕ СЛЫШИМ", C.seg(t, c_pochti, c_pochti + 0.4), H * 0.50 + 90, 26, C.GREY_L, x=W * 0.30, anchor="ms", track=0.3),
            badge("pereskaz", C.seg(t, c_per, c_per + 0.5), W * 0.70, H * 0.50, px=52),
            label("ОСТАЮТСЯ ПЕРЕСКАЗЫ", C.seg(t, c_per + 0.3, c_per + 0.7), H * 0.50 + 90, 26, C.WHITE, x=W * 0.70, anchor="ms", track=0.3)]
    kx = C.seg(t, c_pochti + 0.2, c_pochti + 0.6)
    if kx > 0:
        lays.append(red_line(kx, W * 0.30 - 190, W * 0.30 + 190, H * 0.50, 8))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 35 · осень 2022 · по словам защитника ═════════════════════════
@scene("35")
def s35(t, dur):
    c_osen = rel("35", 337.35)
    c_zasch = rel("35", 339.30)
    c_tel = rel("35", 340.26)
    c_dolg = rel("35", 342.53)
    c_itog = rel("35", 344.06)
    c_bez = rel("35", 345.2)
    img = C.kb(dark_bg(19, (18, 18, 22)), t / max(1, dur), 0.04, 0.5, 0.5)
    lays = [K.date_tag("ОСЕНЬ 2022", C.seg(t, c_osen, c_osen + 0.4)),
            badge("pereskaz", C.seg(t, c_zasch, c_zasch + 0.5), W * 0.80, 150, px=36),
            label("ПО СЛОВАМ ЗАЩИТНИКА", C.seg(t, c_zasch + 0.3, c_zasch + 0.7), 215, 26, C.GREY_L, x=W * 0.80, anchor="ms", track=0.3)]
    lays += card_in("mk_ulan_2022", t, c_tel, W * 0.32, H * 0.54, scale=0.62, side=-1)
    lays.append(word("ВОЙНА БУДЕТ ДОЛГОЙ", C.seg(t, c_dolg, c_dolg + 0.4), H * 0.44, 72, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=22, maxw=W * 0.38))
    lays.append(word("А ИТОГ ХОРОШИМ", C.seg(t, c_itog, c_itog + 0.4), H * 0.44 + 90, 72, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=22, maxw=W * 0.38))
    lays.append(label("БЕЗ ПОБЕДИТЕЛЯ · БЕЗ СРОКА", C.seg(t, c_bez, c_bez + 0.4), H * 0.44 + 160, 32, C.GREY_L, x=W * 0.58, anchor="ls", track=0.3))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 36 · Егоров 2024: ответы от имени Габышева ═════════════════════════
@scene("36")
def s36(t, dur):
    c_ne = rel("36", 347.61)
    c_eg = rel("36", 350.8)
    c_otv = rel("36", 352.0)
    c_dolg = rel("36", 353.6)
    c_kriz = rel("36", 354.58)
    c_nar = rel("36", 356.02)
    c_ni = rel("36", 358.4)
    c_ruk = rel("36", 359.45)
    img = C.kb(dark_bg(20, (18, 18, 22)), t / max(1, dur), 0.04, 0.5, 0.5)
    lays = [K.date_tag("АВГУСТ 2024", C.seg(t, c_ne, c_ne + 0.4), sub="не раньше"),
            label("ВИКТОР ЕГОРОВ · СОРАТНИК", C.seg(t, c_eg, c_eg + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_eg, c_eg + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            badge("pereskaz", C.seg(t, c_otv, c_otv + 0.5), W * 0.80, 150, px=36),
            label("ОТВЕТЫ ОТ ИМЕНИ ГАБЫШЕВА", C.seg(t, c_otv + 0.3, c_otv + 0.7), 215, 26, C.GREY_L, x=W * 0.80, anchor="ms", track=0.3)]
    lays += card_in("egorov_tg", t, c_eg + 0.2, W * 0.70, H * 0.58, scale=0.56, side=1)
    items = [("ДОЛГАЯ ВОЙНА", c_dolg), ("ВНУТРЕННИЙ КРИЗИС", c_kriz), ("НАРОДЫ ВЫСТУПЯТ ПРОТИВ ДЕМОНА", c_nar)]
    for i, (txt, c) in enumerate(items):
        k = C.seg(t, c, c + 0.4)
        if k > 0:
            lays.append(word(txt, k, H * 0.40 + i * 90, 56, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.42))
    kn = C.seg(t, c_ni, c_ni + 0.4)
    if kn > 0:
        lays.append(word("НИ ЗАПИСИ ГОЛОСА · НИ РУКОПИСИ", kn, H * 0.84, 60, "head", C.GREY_L, 0.1, x=SAFE_X, anchor="ls", rise=18, maxw=W * 0.6))
        for j in range(2):
            kq = C.seg(t, c_ruk + j * 0.2, c_ruk + j * 0.2 + 0.3)
            if kq > 0:
                lays.append(C.text_layer(["?"], "head", int(90 * (1.6 - 0.6 * C.out_cubic(kq))), C.RED, SAFE_X + 760 + j * 90, H * 0.84, "ms", 0.0, a=kq))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 37 · август 2026 · победа над тёмной силой ═════════════════════════
@scene("37")
def s37(t, dur):
    c_avg = rel("37", 361.93)
    c_per = rel("37", 363.0)
    c_pob = rel("37", 364.6)
    c_ni = rel("37", 366.90)
    img = C.kb(dark_bg(21, (18, 18, 22)), t / max(1, dur), 0.04, 0.5, 0.5)
    lays = [K.date_tag("АВГУСТ 2026", C.seg(t, c_avg, c_avg + 0.4)),
            badge("pereskaz", C.seg(t, c_per, c_per + 0.5), W * 0.80, 150, px=36)]
    lays += card_in("svoboda_rifmy", t, c_avg + 0.3, W * 0.32, H * 0.54, scale=0.62, side=-1)
    lays.append(word("ПОБЕДА", C.seg(t, c_pob, c_pob + 0.4), H * 0.46, 110, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=26))
    lays.append(word("НАД ТЁМНОЙ СИЛОЙ", C.seg(t, c_pob + 0.2, c_pob + 0.6), H * 0.46 + 100, 72, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=22, maxw=W * 0.38))
    lays.append(label("НИ СРОКА · НИ МЕСТА", C.seg(t, c_ni, c_ni + 0.4), H * 0.46 + 170, 32, C.GREY_L, x=W * 0.58, anchor="ls", track=0.3))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 38a · свидетельство против легенды · Бубенец ═════════════════════════
@scene("38")
def s38(t, dur):
    c_odno = rel("38", 368.5)
    c_leg = rel("38", 370.81)
    c_bub = rel("38", 374.77)
    c_och = rel("38", 376.46)
    c_24 = rel("38", 377.89)
    c_ne = rel("38", 380.05)
    img = C.kb(dark_bg(22, (18, 18, 22)), t / max(1, dur), 0.04, 0.5, 0.5)
    lays = [label("ОДНО СВИДЕТЕЛЬСТВО ПРОТИВ ЛЕГЕНДЫ", C.seg(t, c_odno, c_odno + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_odno, c_odno + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            label("БУДТО ОН ПРЕДСКАЗАЛ ВСЁ", C.seg(t, c_leg, c_leg + 0.4), 215, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
    lays += card_in("holod_bubenets", t, c_bub, W * 0.32, H * 0.56, scale=0.62, side=-1)
    lays.append(word("БЕАТА БУБЕНЕЦ", C.seg(t, c_bub, c_bub + 0.4), H * 0.44, 80, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=22, maxw=W * 0.38))
    lays.append(label("РЕЖИССЁР · ОЧЕВИДЕЦ ПОХОДА", C.seg(t, c_och, c_och + 0.4), H * 0.44 + 46, 28, C.GREY_L, x=W * 0.58, anchor="ls", track=0.3))
    lays.append(K.date_tag("2024", C.seg(t, c_24, c_24 + 0.4), sub="вспоминала"))
    kn = C.seg(t, c_ne, c_ne + 0.4)
    if kn > 0:
        lays.append(word("ВОЙНУ ОН НЕ НАЗЫВАЛ", kn, H * 0.78, 72, "head", C.WHITE, 0.08, x=W * 0.58, anchor="ls", rise=22, maxw=W * 0.38))
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 38b · итого: три срока, все прошли · 2027 нет ═════════════════════════
@scene("38b")
def s38b(t, dur):
    c_itogo = rel("38b", 382.0)
    c_vse = rel("38b", 384.06)
    c_27 = rel("38b", 385.6)
    c_net = rel("38b", 386.85)
    img = C.kb(dark_bg(15, (16, 16, 20)), t / max(1, dur), 0.03, 0.5, 0.5)
    mp = C.fade(map_base(RUS, 1.4), 0.3)
    img = Image.blend(img, C.kb(mp, t / max(1, dur), 0.05, 0.5, 0.5), 0.5)
    ks = [C.seg(t, c_vse + i * 0.25, c_vse + i * 0.25 + 0.4) for i in range(3)]
    lays = [tablica(1.0, [1.0, 1.0, 1.0], [("ПРОШЁЛ", k) for k in ks]),
            label("ИТОГО", C.seg(t, c_itogo, c_itogo + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_itogo, c_itogo + 0.4), SAFE_X, SAFE_X + 90, 168, 3)]
    k27 = C.seg(t, c_27, c_27 + 0.4)
    if k27 > 0:
        lays.append(word("2027", k27, H * 0.86, 150, "head", C.GREY2, 0.04, x=W * 0.5, anchor="ms", rise=30))
        lays.append(label("СРЕДИ НИХ НЕТ", C.seg(t, c_net, c_net + 0.4), H * 0.86 + 50, 32, C.WHITE, track=0.35))
        lays.append(red_line(C.seg(t, c_net, c_net + 0.4), W * 0.5 - 200, W * 0.5 + 200, H * 0.86 - 50, 8))
    out = C.over(img, *lays).convert("RGB")
    for i in range(3):
        c = c_vse + i * 0.25
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.25)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 39 · откуда же взялся 2028 · судьба — впереди ═════════════════════════
@scene("39")
def s39(t, dur):
    c_otk = rel("39", 387.79)
    c_28 = rel("39", 389.3)
    c_sud = rel("39", 390.68)
    c_vper = rel("39", 392.21)
    fr = fyf_frame(21.5)
    img = C.kb(fyf_bg(21.5, 0.3), t / max(1, dur), 0.05, 0.5, 0.5)
    k28 = C.seg(t, c_28, c_28 + 0.9)
    lays = [phone_layer(fr, W * 0.14, H * 0.5, 0.55, 1.0, a=0.8),
            label("ОТКУДА ЖЕ ТОГДА ВЗЯЛСЯ", C.seg(t, c_otk, c_otk + 0.4), H * 0.5 - 300, 44, C.WHITE, x=W * 0.62, anchor="ms", track=0.4)]
    if k28 > 0:
        lays.append(V.cifry(k28, t, px=400, text="2028", glow=1.0 if k28 >= 1 else 0.5 * k28))
        lays.append(C.text_layer(["?"], "head", 260, C.RED, W * 0.5 + 520, H * 0.5 + 100, "ms", 0.0, a=C.seg(t, c_28 + 0.8, c_28 + 1.1)))
    lays.append(label("А СУДЬБА САМОГО ГАБЫШЕВА — ПО-ПРЕЖНЕМУ ВПЕРЕДИ", C.seg(t, c_sud, c_sud + 0.4), H - 120, 30, C.GREY_L, x=W * 0.62, anchor="ms", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    return C.finish(flash(out, t - c_28, 0.08, 0.35) if t >= c_28 else out, t, dur, fi=0.0, fo=1.0, grain_k=0.03, vig=0.3)

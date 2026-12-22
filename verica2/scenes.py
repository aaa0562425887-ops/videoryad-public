#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Верица 2» (сборник предсказаний) — блок 0 «ХУК», сцены 01-14 (первая минута).

Правила: первая минута — план 1-2 с, движение в каждом кадре, под каждое существительное
своя врезка; ни одной сцены «слова на чёрном» (чёрный — удар ≤2 с); без субтитров —
надписи-акценты; поля 96/54; подписи честные (место · дата · источник); у каждой врезки
Верицы в кадре дата публикации записи. Палитра: графит · бумага · белый, красный — линия и числа.
Времена фраз — C.cue(sid, «первые слова») по voice.srt (golos.py), вставки — timing.py.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import karta as K
from core import W, H, SS

SCENES = {}
SAFE_X, SAFE_Y = 96, 54
CH = "METANOJA TV"

# записи: код → (файл куска, секунда куска, с которой идёт врезка, дата публикации)
REC = {
    "A": ("a_krim.mp4", 6.33, "26.02.2014"),
    "B": ("b_brexit.mp4", 13.30, "06.06.2015"),
    "D": ("d_putin.mp4", 7.38, "15.12.2018"),
    "G": ("g_final.mp4", 19.0, "24.06.2019"),
}
# семь записей — кадр для миниатюры: (файл, секунда), дата
SEVEN = [("a_intro.mp4", 3.0, "26.02.2014"), ("b_brexit.mp4", 2.0, "06.06.2015"), ("c_thumb.mp4", 1.0, "25.11.2015"),
         ("d_putin.mp4", 2.0, "15.12.2018"), ("e_thumb.mp4", 1.0, "31.12.2018"), ("f_thumb.mp4", 1.0, "27.04.2019"),
         ("g_final.mp4", 3.0, "24.06.2019")]


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


def cue(sid, phrase, default):
    return C.cue(sid, phrase, default)


def shots(t, lst, dur):
    for i, (t0, fn) in enumerate(lst):
        t1 = lst[i + 1][0] if i + 1 < len(lst) else dur
        if t < t1 or i == len(lst) - 1:
            return fn, max(0.0, t - t0), max(0.2, t1 - t0)
    return lst[-1][1], 0.0, 1.0


def flash(img, tt, d=0.1, a=0.6):
    if tt >= d:
        return img
    return Image.blend(img.convert("RGB"), Image.new("RGB", img.size, C.WHITE), a * (1 - tt / d))


def fit_px(text, kind, px, maxw, track=0.0):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    while px > 20 and C.text_w(d, text, C.font(kind, px * SS), track) / SS > maxw:
        px -= 4
    return px


def word(text, k, y, px=160, kind="head", color=C.WHITE, track=0.06, x=W / 2, anchor="ms", rise=40, maxw=W - 2 * SAFE_X):
    if k <= 0:
        return None
    px = fit_px(text, kind, px, maxw, track)
    kk = C.out_cubic(k)
    return C.text_layer([text], kind, px, color, x, y + (1 - kk) * rise, anchor, track, a=C.clamp(k * 2))


def red_line(k, x0, x1, y, w=5, a=255):
    if k <= 0:
        return None
    im = C.layer()
    ImageDraw.Draw(im).rectangle([x0 * SS, y * SS, (x0 + (x1 - x0) * C.out_cubic(k)) * SS, (y + w) * SS], fill=C.RED + (a,))
    return C.done(im)


def zoom_at(img, z, cx, cy):
    if z <= 1.0:
        return img
    w, h = img.size
    cw, ch = w / z, h / z
    x0 = min(max(0, cx - cw / 2), w - cw)
    y0 = min(max(0, cy - ch / 2), h - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)


def grade(fr, k=1.0):
    """тёмный строй видео: цвет приглушён, тени провалены, холод в тенях"""
    a = np.asarray(fr.convert("RGB"), np.float32) / 255.0
    lum = a.mean(axis=2, keepdims=True)
    a = a * (1 - 0.38 * k) + lum * 0.38 * k
    a = np.clip((a - 0.06 * k) * (1 + 0.18 * k), 0, 1)
    a = a ** (1 + 0.22 * k)
    a[:, :, 2] += 0.025 * k * (1 - lum[:, :, 0])[:, :, None][:, :, 0]
    a[:, :, 0] *= 1 - 0.03 * k
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), "RGB")


_v = {}


def vid(key, name, start=0.0, **kw):
    if key not in _v:
        _v[key] = C.Vid(name, start, **kw)
    return _v[key]


def verica(key, name, tt, start=0.0, zoom=1.5, cx=0.5, cy=0.38, push=0.08, hand=3.0, k_grade=0.9):
    """кадр записи: зум на лицо (срезает бегущую строку и значок), медленный наезд, лёгкая рука"""
    fr = vid(key, name, start, zoom=zoom, cx=cx, cy=cy).at(tt)
    hx, hy = fx.handheld(tt, hand, hash(key) % 7)
    z = 1.0 + push * tt
    img = zoom_at(fr, z, W / 2 + hx, H / 2 + hy)
    return grade(img, k_grade)


_still = {}


def still(name, sec, size=(W, H)):
    key = (name, sec, size)
    if key not in _still:
        _still[key] = C.Vid(name, sec, size=size, zoom=1.0).at(0.0).copy()
    return _still[key]


def cap_v(date, k=1.0, y=H - 92):
    return C.caption("Верица Обренович", "Белград · запись %s" % date, CH, k, y=y)


_bg = {}


def dark_paper(seed=7):
    """тёмная бумага под карточки дат и титры (не чёрный экран)"""
    if seed not in _bg:
        p = C.paper(W, H, seed=seed, tone=(74, 70, 64), dark=0.0)
        _bg[seed] = C.fade(p, 0.42)
    return _bg[seed]


def date_card(text, tt, d, sub=None, seed=7):
    """дата крупно на тёмной бумаге с лампой: удар красной черты, наезд"""
    img = C.kb(dark_paper(seed), tt / max(d, 0.1), 0.06, 0.5, 0.5)
    lx = W / 2 + 90 * math.sin(tt * 1.7)
    img = fx.lampa(img, lx, H * 0.42, r=1250, dark=0.12, cone=0.9)
    k = C.seg(tt, 0.05, 0.55)
    lays = [word(text, k, H * 0.54, 150, "head", C.WHITE, 0.08),
            red_line(C.seg(tt, 0.3, 0.8), W / 2 - 220, W / 2 + 220, H * 0.54 + 26, 5)]
    if sub:
        lays.append(C.text_layer([sub.upper()], "head_l", 28, C.GREY, W / 2, H * 0.54 + 78, "ms", 0.32, a=C.seg(tt, 0.5, 1.0)))
    return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.5)


def stamp(text, k, cx, cy, color=C.RED, angle=-9.0, px=88, pad=26):
    """штамп: слово в рамке, падает с увеличением и лёгким поворотом"""
    if k <= 0:
        return None
    kk = C.out_back(C.seg(k, 0.0, 1.0), 1.6)
    f = C.font("head", int(px * SS))
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    tw = C.text_w(d0, text, f, 0.08)
    w = int(tw + 2 * pad * SS)
    h = int(px * SS * 1.25 + 2 * pad * SS * 0.5)
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * C.clamp(k * 3))
    d.rectangle([20, 20, 20 + w, 20 + h], outline=color + (a,), width=6 * SS)
    C.tracked(d, 20 + w / 2, 20 + h - pad * SS * 0.5 - px * SS * 0.18, text, f, color + (a,), 0.08, "ms")
    s = 1.0 + 0.9 * (1 - kk)
    lay = lay.resize((int(lay.size[0] * s), int(lay.size[1] * s)), Image.LANCZOS).rotate(angle * kk, Image.BICUBIC, expand=True)
    out = C.layer()
    out.paste(lay, (int(cx * SS - lay.size[0] / 2), int(cy * SS - lay.size[1] / 2)), lay)
    return C.done(out)


def pulse_rings(x, y, tt, n=3, r0=12, r1=160, color=C.RED, okno=None):
    lay = C.layer()
    dd = ImageDraw.Draw(lay)
    if okno is not None:
        x, y = okno.xy(x, y)
    for j in range(n):
        ph = (tt * 0.9 + j / n) % 1.0
        r = (r0 + (r1 - r0) * ph) * SS
        a = int(210 * (1 - ph))
        dd.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], outline=color + (a,), width=3 * SS)
    dd.ellipse([x * SS - 7 * SS, y * SS - 7 * SS, x * SS + 7 * SS, y * SS + 7 * SS], fill=C.WHITE + (255,))
    return C.done(lay)


def brighter(img, k=1.7):
    return Image.fromarray(np.clip(np.asarray(img, np.float32) * k, 0, 255).astype(np.uint8), "RGB")


# ── окна карт
EU = K.Okno(lon=(-25.0, 45.0), lat=(34.0, 62.0))
RU = K.Okno(lon=(10.0, 70.0), lat=(40.0, 66.0))
WORLD = K.Okno(lon=(-130.0, 180.0), lat=(-50.0, 76.0))
SIMF = (34.10, 44.95)
LONDON = (-0.12, 51.50)
MOSCOW = (37.62, 55.75)


def map_shot(okno, hot, tt, d, zoom_c=(0.5, 0.5), k_zoom=0.10):
    base = brighter(K.base(okno, hot=hot))
    return C.kb(base, tt / max(d, 0.1), k_zoom, zoom_c[0], zoom_c[1])


def translate_layer(text, k, t, y=H - 214):
    """перевод за кадром — надпись-акцент внизу (субтитров в фильме нет)"""
    if k <= 0:
        return None
    lab = C.text_layer(["ПЕРЕВОД"], "head_l", 24, C.GREY, SAFE_X, y - 56, "ls", 0.3, a=C.clamp(k * 3))
    lines = C.wrap(text, "head_r", 46, W - 2 * SAFE_X)
    lay = fx.typed(lines[0], k, "head_r", 46, C.WHITE, SAFE_X, y, 0.02, len(lines) == 1, t)
    if len(lines) > 1:
        k2 = C.seg(k, 0.55, 1.0)
        lay = C.over(lay, fx.typed(lines[1], k2, "head_r", 46, C.WHITE, SAFE_X, y + 58, 0.02, True, t) if k2 > 0 else None)
    return C.over(lab, lay)


def vrezka(sid, code, text, t, dur, zoom=1.5, cx=0.5, cy=0.38):
    """вставка оригинала: 2 с голос Верицы, потом перевод ОЛЬГИ — надпись печатается"""
    name, start, date = REC[code]
    img = verica("vz_" + code, name, t, start=start, zoom=zoom, cx=cx, cy=cy, push=0.05, hand=2.5)
    k_tr = C.seg(t, 2.3, 2.3 + max(1.5, (dur - 3.0) * 0.55))
    return C.finish(C.over(img, cap_v(date, C.seg(t, 0.3, 0.9)), translate_layer(text, k_tr, t)), t, dur, fi=0.25, fo=0.3,
                    grain_k=0.03, vig=0.25)


# ═════════════════════════ 01 · 26 февраля 2014 · Крым ═════════════════════════
@scene("01")
def s01(t, dur):
    c_kanal = cue("01", "На сербском канале", 3.6)
    c_zhen = cue("01", "Женщину спрашивают", 5.4)
    c_krim = cue("01", "про Крым", 6.6)
    c_q = cue("01", "Будут ли столкновения", 7.3)

    def a_date(tt, d):
        # [ТИШИНА 1 с] чёрный экран → дата: чёрный только как удар, в 0,5 с уже бумага
        img = date_card("26 ФЕВРАЛЯ 2014", tt, d, "выходит запись")
        return C.fade(img, C.seg(tt, 0.0, 0.5))

    def b_kanal(tt, d):
        fr = vid("a_intro", "a_intro.mp4", 0.0, zoom=1.08, cx=0.5, cy=0.5).at(tt)
        img = grade(zoom_at(fr, 1.0 + 0.10 * tt, W / 2, H / 2), 0.8)
        img = fx.vidoiskatel(img, tt, tc0=0.0, zoom_step=0, rec=True, bw=0.35)
        return flash(C.over(img, K.date_tag("26.02.2014", C.seg(tt, 0.1, 0.5), sub=CH),
                            C.caption("Белград", "передача вышла 26.02.2014", CH, C.seg(tt, 0.3, 0.8))).convert("RGB"), tt, 0.08, 0.5)

    def sh_zhen(tt, d):
        img = verica("a_wide", "a_krim.mp4", tt, start=0.5, zoom=1.25, cx=0.5, cy=0.45, push=0.10, hand=3.5)
        return flash(C.over(img, cap_v("26.02.2014", C.seg(tt, 0.1, 0.5))).convert("RGB"), tt, 0.08, 0.45)

    def d_krim(tt, d):
        img = map_shot(K.UA, "Ukraine", tt, d, (0.62, 0.78), 0.22)
        k = C.seg(tt, 0.05, 0.6)
        img = C.over(img, K.zone_layer(K.CRIMEA, k, okno=K.UA, color=C.RED, fill_a=90),
                     pulse_rings(SIMF[0], SIMF[1], tt, okno=K.UA),
                     K.date_tag("КРЫМ", C.seg(tt, 0.1, 0.5), sub="карта условная"),
                     word("КРЫМ", C.seg(tt, 0.15, 0.6), H * 0.62, 190, x=W * 0.32))
        return flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.08, 0.5)

    def e_q(tt, d):
        img = verica("a_face", "a_krim.mp4", tt, start=4.2, zoom=1.7, cx=0.5, cy=0.38, push=0.12, hand=3.0)
        return flash(C.over(img, cap_v("26.02.2014"), word("СТОЛКНОВЕНИЯ?", C.seg(tt, 0.1, 0.5), H * 0.80, 120, track=0.1)).convert("RGB"), tt, 0.06, 0.4)

    fn, tt, d = shots(t, [(0.0, a_date), (c_kanal, b_kanal), (c_zhen, sh_zhen), (c_krim, d_krim), (c_q, e_q)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 02 · врезка A: столкновений не будет ═════════════════════════
@scene("02")
def s02(t, dur):
    return vrezka("02", "A", "«Столкновений не будет. Мирным путём отделится.»", t, dur, zoom=1.6, cx=0.5, cy=0.38)


# ═════════════════════════ 03 · флаг над парламентом · три недели ═════════════════════════
@scene("03")
def s03(t, dur):
    c_flag = cue("03", "другой флаг", 2.4)
    c_tri = cue("03", "Через три недели", 3.3)
    c_rf = cue("03", "в составе России", 5.2)

    def a_morning(tt, d):
        img = map_shot(K.UA, "Ukraine", tt, d, (0.62, 0.80), 0.30)
        img = C.over(img, K.zone_layer(K.CRIMEA, 1.0, okno=K.UA, color=C.RED, fill_a=60),
                     pulse_rings(SIMF[0], SIMF[1], tt, okno=K.UA, r1=90),
                     K.city_layer(["Севастополь"], C.seg(tt, 0.1, 0.5), okno=K.UA, px=26),
                     K.date_tag("27.02.2014", C.seg(tt, 0.05, 0.4), sub="утро · парламент Крыма"),
                     word("СИМФЕРОПОЛЬ", C.seg(tt, 0.1, 0.5), H * 0.30, 110, x=W * 0.62, track=0.12))
        return flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.08, 0.5)

    def b_flag(tt, d):
        # другой флаг: три полосы поднимаются над контуром полуострова — рисунок, подписан
        img = map_shot(K.UA, "Ukraine", tt, d, (0.62, 0.82), 0.12)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        x, y = K.UA.xy(SIMF[0], SIMF[1])
        k = C.out_cubic(C.seg(tt, 0.0, 0.7))
        fw, fh = 260, 170
        y0 = y - 40 - fh * k
        for i, col in enumerate([(236, 236, 236), (36, 64, 160), (204, 34, 30)]):
            dd.rectangle([x * SS, (y0 + i * fh / 3) * SS, (x + fw) * SS, (y0 + (i + 1) * fh / 3) * SS], fill=col + (int(235 * k),))
        dd.rectangle([(x - 6) * SS, (y0 - 20) * SS, x * SS, (y + 10) * SS], fill=C.GREY + (int(255 * k),))
        img = C.over(img, K.zone_layer(K.CRIMEA, 1.0, okno=K.UA, color=C.RED, fill_a=70), C.done(lay),
                     K.date_tag("27.02.2014", 1.0, sub="флаг над парламентом"),
                     C.caption("Крым", "27 февраля 2014", "карта и флаг условные", C.seg(tt, 0.2, 0.7)))
        return flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.06, 0.4)

    def sh_tri(tt, d):
        img = C.kb(dark_paper(9), tt / d, 0.05, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
        k = C.seg(tt, 0.05, d - 0.1)
        return C.over(img, C.big_number("21 ДЕНЬ", "27 февраля → 18 марта 2014", "полуостров в составе России", k,
                                        W / 2, H * 0.5, 250, count_from=0)).convert("RGB")

    def d_rf(tt, d):
        img = map_shot(K.UA, "Ukraine", tt, d, (0.62, 0.80), 0.18)
        img = C.over(img, K.zone_layer(K.CRIMEA, 1.0, okno=K.UA, color=C.RED, fill_a=150),
                     K.date_tag("18.03.2014", C.seg(tt, 0.0, 0.3), sub="договор о принятии в состав РФ"),
                     stamp("В СОСТАВЕ РОССИИ", C.seg(tt, 0.1, 0.5), W * 0.42, H * 0.58, C.RED, -8, 78))
        return flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.08, 0.5)

    fn, tt, d = shots(t, [(0.0, a_morning), (c_flag, b_flag), (c_tri, sh_tri), (c_rf, d_rf)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 04 · 6 июня 2015 · Великобритания ═════════════════════════
@scene("04")
def s04(t, dur):
    c_zhen = cue("04", "Та же женщина", 2.6)
    c_uk = cue("04", "Вопрос о Великобритании", 3.7)

    def a_date(tt, d):
        return date_card("6 ИЮНЯ 2015", tt, d, "новая запись · тот же канал", seed=8)

    def b_zhen(tt, d):
        img = verica("b_wide", "b_brexit.mp4", tt, start=1.0, zoom=1.3, cx=0.5, cy=0.52, push=0.10, hand=3.5)
        return flash(C.over(img, cap_v("06.06.2015", C.seg(tt, 0.1, 0.5))).convert("RGB"), tt, 0.08, 0.45)

    def sh_uk(tt, d):
        img = map_shot(EU, "United Kingdom", tt, d, (0.33, 0.42), 0.20)
        img = C.over(img, pulse_rings(LONDON[0], LONDON[1], tt, okno=EU),
                     K.date_tag("ВЕЛИКОБРИТАНИЯ", C.seg(tt, 0.05, 0.4), sub="карта условная"),
                     word("ЛОНДОН", C.seg(tt, 0.15, 0.6), H * 0.70, 110, x=W * 0.33, track=0.12))
        return flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.08, 0.5)

    fn, tt, d = shots(t, [(0.0, a_date), (c_zhen, b_zhen), (c_uk, sh_uk)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 05 · врезка B: выйдет из Евросоюза ═════════════════════════
@scene("05")
def s05(t, dur):
    return vrezka("05", "B", "«Она выйдет из Европейского союза. До две тысячи семнадцатого это случится.»", t, dur, zoom=1.45, cx=0.5, cy=0.52)


# ═════════════════════════ 06 · 23 июня 2016 · 52 на 48 ═════════════════════════
@scene("06")
def s06(t, dur):
    c_vyhod = cue("06", "за выход", 1.6)
    c_buk = cue("06", "Букмекеры ставили", 2.7)

    def a_year(tt, d):
        img = map_shot(EU, "United Kingdom", tt, d, (0.33, 0.42), 0.14)
        img = C.over(img, K.date_tag("23.06.2016", C.seg(tt, 0.0, 0.35), sub="референдум о членстве в ЕС"),
                     fx.flip_number(["2015", "2016"], C.seg(tt, 0.1, 0.8), W * 0.33, H * 0.52, 260, C.WHITE))
        return flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.08, 0.5)

    def b_vote(tt, d):
        img = C.kb(dark_paper(10), tt / d, 0.05, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
        k = C.seg(tt, 0.05, d - 0.15)
        return C.over(img, C.big_number("52 %", "за выход из ЕС", "итог референдума 23.06.2016", k, W / 2, H * 0.5, 260, count_from=0)).convert("RGB")

    def sh_buk(tt, d):
        img = C.kb(dark_paper(10), 0.5 + tt / d, 0.05, 0.5, 0.5)
        img = fx.lampa(img, W * 0.5, H * 0.45, r=1300, dark=0.12)
        k = C.seg(tt, 0.0, 0.5)
        lays = [C.big_number("52 %", "за выход из ЕС", None, 1.0, W * 0.30, H * 0.5, 200, rings=False),
                C.big_number("48 %", "остаться", None, k, W * 0.70, H * 0.5, 200, C.GREY, rings=False, count_from=0),
                word("БУКМЕКЕРЫ СТАВИЛИ НА «ОСТАТЬСЯ»", C.seg(tt, 0.3, 0.8), H * 0.84, 60, "head_l", C.GREY, 0.2),
                red_line(C.seg(tt, 0.6, 1.0), W * 0.70 - 170, W * 0.70 + 170, H * 0.5 + 40, 7)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_year), (c_vyhod, b_vote), (c_buk, sh_buk)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 07 · 15 декабря 2018 · о Путине ═════════════════════════
@scene("07")
def s07(t, dur):
    c_putin = cue("07", "Её спрашивают о Путине", 2.6)

    def a_date(tt, d):
        return date_card("15 ДЕКАБРЯ 2018", tt, d, "третья запись", seed=11)

    def b_face(tt, d):
        img = verica("d_wide", "d_putin.mp4", tt, start=0.8, zoom=1.4, cx=0.5, cy=0.40, push=0.10, hand=3.5)
        return flash(C.over(img, cap_v("15.12.2018", C.seg(tt, 0.1, 0.5))).convert("RGB"), tt, 0.08, 0.45)

    def sh_putin(tt, d):
        img = map_shot(RU, "Russia", tt, d, (0.46, 0.60), 0.16)
        img = C.over(img, pulse_rings(MOSCOW[0], MOSCOW[1], tt, okno=RU),
                     K.date_tag("МОСКВА", C.seg(tt, 0.05, 0.4), sub="карта условная"),
                     word("ПУТИН", C.seg(tt, 0.1, 0.5), H * 0.80, 170, track=0.14),
                     red_line(C.seg(tt, 0.4, 0.9), W / 2 - 240, W / 2 + 240, H * 0.80 + 26, 5))
        return flash(C.grain(img.convert("RGB"), t, 0.03), tt, 0.08, 0.5)

    fn, tt, d = shots(t, [(0.0, a_date), (max(1.0, c_putin - 1.2), b_face), (c_putin, sh_putin)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 08 · врезка D: снова выдвинется ═════════════════════════
@scene("08")
def s08(t, dur):
    return vrezka("08", "D", "«Он будет долго во главе России. И после этого мандата снова выдвинется.»", t, dur, zoom=1.6, cx=0.5, cy=0.38)


# ═════════════════════════ 09 · Конституция запрещала · обещал не нарушать ═════════════════════════
ART81 = ["Статья 81", "3. Одно и то же лицо не может занимать", "должность Президента Российской Федерации", "более двух сроков подряд."]


@scene("09")
def s09(t, dur):
    c_sam = cue("09", "А сам он публично", 2.6)

    def paper_art(tt, d, k_mark, k_prom):
        p = C.paper(W, H, seed=21, tone=C.PAPER, dark=0.08)
        img = C.kb(p, tt / max(d, 0.1), 0.08, 0.5, 0.42)
        img = fx.lampa(img, W / 2 + 80 * math.sin(tt * 1.3), H * 0.40, r=1150, dark=0.16, cone=0.85)
        lays = []
        y = H * 0.30
        for i, ln in enumerate(ART81):
            kind, px = ("head", 72) if i == 0 else ("serif", 50)
            k = C.seg(tt, 0.1 + i * 0.22, 0.5 + i * 0.22)
            lays.append(C.text_layer([ln], kind, px, C.INK, SAFE_X + 60, y, "ls", 0.0, a=k))
            y += 90 if i == 0 else 66
        # красное подчёркивание «более двух сроков подряд»
        lays.append(red_line(k_mark, SAFE_X + 60, SAFE_X + 60 + 620, H * 0.30 + 90 + 66 * 3 + 10, 6))
        if k_prom > 0:
            lays.append(stamp("ОБЕЩАЛ НЕ НАРУШАТЬ", k_prom, W * 0.62, H * 0.74, C.RED, -7, 72))
            lays.append(C.text_layer(["2018 · ПО ПУБЛИЧНЫМ ЗАЯВЛЕНИЯМ"], "head_l", 26, C.GREY2, W * 0.62, H * 0.74 + 110, "ms", 0.3, a=C.seg(k_prom, 0.5, 1.0)))
        lays.append(C.caption("Конституция РФ", "редакция до 2020 года", "статья 81, часть 3", C.seg(tt, 0.3, 0.8)))
        return C.over(img, *lays).convert("RGB")

    def a_konst(tt, d):
        return flash(paper_art(tt, d, C.seg(tt, 0.9, 1.4), 0.0), tt, 0.08, 0.4)

    def b_sam(tt, d):
        return paper_art(tt + 1.0, d + 1.0, 1.0, C.seg(tt, 0.05, 0.5))

    fn, tt, d = shots(t, [(0.0, a_konst), (c_sam, b_sam)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.025, vig=0.2)


# ═════════════════════════ 10 · что было дальше ═════════════════════════
@scene("10")
def s10(t, dur):
    def a_three(tt, d):
        # три записи мелькают: кадр · кадр · кадр (по 0,5 с), поверх — даты столбиком
        order = [("A", 0.0), ("B", 0.5), ("D", 1.0)]
        code = order[min(2, int(tt / 0.5))][0]
        name, start, date = REC[code]
        img = verica("v10_" + code, name, tt % 0.5, start=start + 1.0, zoom=1.5, cx=0.5, cy=0.45 if code == "B" else 0.38, push=0.0, hand=4.0)
        img = C.fade(img, 0.55)
        lays = []
        for i, (c, t0) in enumerate(order):
            lays.append(word(REC[c][2], C.seg(tt, t0, t0 + 0.3), H * 0.33 + i * 150, 120, "head", C.WHITE, 0.08, x=W * 0.5))
        lays.append(cap_v(date))
        return flash(C.over(img, *lays).convert("RGB"), (tt % 0.5), 0.06, 0.5)

    def b_dalshe(tt, d):
        img = C.kb(dark_paper(12), tt / d, 0.06, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
        k = C.seg(tt, 0.0, 0.6)
        lays = [fx.flip_number(["2014", "2015", "2018", "2020", "2022", "2024"], C.seg(tt, 0.0, d - 0.2), W / 2, H * 0.5, 300, C.RED),
                C.text_layer(["ЧТО БЫЛО ДАЛЬШЕ"], "head_l", 44, C.GREY, W / 2, H * 0.5 - 200, "ms", 0.4, a=k)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_three), (1.5, b_dalshe)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 11 · её звали · семь записей · каждое слово ═════════════════════════
TRANS = [("Neće biti sukoba, mirnim putem će se odvojiti.", "Столкновений не будет. Мирным путём отделится."),
         ("I zato će izaći iz Evropske unije.", "Она выйдет из Европейского союза."),
         ("Da bude dugo na čelu države Rusije.", "Он будет долго во главе России."),
         ("Nemačka će biti podeljena na ruski i američki deo.", "Германия будет разделена на русскую и американскую часть."),
         ("Marija Le Pen će biti nova predsednica Francuske.", "Марин Ле Пен будет новым президентом Франции."),
         ("Izrael će biti bombardovan od strane Irana.", "Израиль будет бомбардирован со стороны Ирана."),
         ("U Rusiji terorizam u podzemnoj železnici.", "В России терроризм в подземке. В метро."),
         ("Sirija će izgubiti rat od islamista.", "Сирия проиграет войну исламистам."),
         ("Kako narod kaže, na nebu Bog, na zemlji Rusija.", "На небе Бог, на земле Россия.")]


@scene("11")
def s11(t, dur):
    c_zvali = cue("11", "Её звали", 3.1)
    c_sem = cue("11", "До нас дошло семь записей", 4.9)
    c_pyat = cue("11", "Пять лет", 7.6)
    c_perev = cue("11", "Мы перевели их целиком", 10.0)
    c_slovo = cue("11", "Каждое слово", 11.6)

    def a_silent(tt, d):
        # [ВЕРИЦА без слов 3 с] лицо крупно, медленный наезд, тишина
        img = verica("v11", "b_brexit.mp4", tt, start=21.0, zoom=1.6, cx=0.5, cy=0.5, push=0.06, hand=2.0)
        return C.over(img, cap_v("06.06.2015", C.seg(tt, 0.6, 1.3))).convert("RGB")

    def b_zvali(tt, d):
        img = verica("v11", "b_brexit.mp4", tt + 3.0, start=21.0, zoom=1.6, cx=0.5, cy=0.5, push=0.06, hand=2.0)
        img = C.fade(img, 1 - 0.3 * C.seg(tt, 0.0, 0.4))
        return C.over(img, word("ВЕРИЦА ОБРЕНОВИЧ", C.seg(tt, 0.05, 0.5), H * 0.80, 130, track=0.1),
                      red_line(C.seg(tt, 0.35, 0.9), W / 2 - 360, W / 2 + 360, H * 0.80 + 26, 5),
                      cap_v("06.06.2015")).convert("RGB")

    def sh_sem(tt, d):
        # семь записей — миниатюры влетают по одной, под каждой дата; снизу шкала 2014—2019
        img = C.kb(dark_paper(13), tt / max(d, 0.1), 0.04, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1400, dark=0.10)
        tw, th = 400, 225
        gap = 36
        cols = [4, 3]
        lays = []
        idx = 0
        for row, n in enumerate(cols):
            x0 = (W - n * tw - (n - 1) * gap) / 2
            yy = H * 0.14 + row * (th + 110)
            for j in range(n):
                k = C.seg(tt, 0.08 + idx * 0.16, 0.38 + idx * 0.16)
                if k > 0:
                    name, sec, date = SEVEN[idx]
                    fr = grade(still(name, sec, (tw, th)), 0.9)
                    kk = C.out_cubic(k)
                    xx = x0 + j * (tw + gap)
                    y = yy + (1 - kk) * 60
                    lay = C.layer()
                    sh, pad = C.shadow_box((tw, th), 22, 150)
                    lay.paste(sh.resize((sh.size[0] * SS, sh.size[1] * SS)), (int((xx - pad) * SS), int((y - pad + 10) * SS)), sh.resize((sh.size[0] * SS, sh.size[1] * SS)))
                    fr2 = fr.convert("RGBA").resize((tw * SS, th * SS))
                    lay.paste(fr2, (int(xx * SS), int(y * SS)))
                    lay = C.alpha(lay, C.clamp(k * 2))
                    lays.append(C.done(lay))
                    lays.append(C.text_layer([date], "head_r", 30, C.WHITE, xx + tw / 2, y + th + 42, "ms", 0.1, a=C.clamp(k * 2)))
                idx += 1
        k_pyat = C.seg(tt, c_pyat - c_sem, c_pyat - c_sem + 0.6)
        if k_pyat > 0:
            y = H * 0.93
            lays.append(red_line(k_pyat, SAFE_X + 100, W - SAFE_X - 100, y, 4))
            for i, yr in enumerate(["2014", "2015", "2016", "2017", "2018", "2019"]):
                x = SAFE_X + 100 + (W - 2 * SAFE_X - 200) * i / 5
                lays.append(C.text_layer([yr], "head_l", 30, C.GREY if yr in ("2016", "2017") else C.WHITE, x, y - 16, "ms", 0.1,
                                         a=C.seg(k_pyat, i / 6, (i + 1) / 6)))
        return C.over(img, *lays).convert("RGB")

    def d_perev(tt, d):
        # лента перевода: сербская строка, под ней русская, бегут вверх; «каждое слово» — удар
        img = C.kb(dark_paper(14), tt / max(d, 0.1), 0.05, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.5, r=1300, dark=0.10)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        f1 = C.font("serif_i", 40 * SS)
        f2 = C.font("head_r", 46 * SS)
        speed = 190.0
        y0 = H + 40 - speed * tt
        for i, (sr, ru) in enumerate(TRANS):
            y = y0 + i * 150
            if -160 < y < H + 60:
                a = int(255 * (1 - abs((y - H / 2) / (H / 2)) ** 1.6))
                a = max(0, min(255, a))
                C.tracked(dd, SAFE_X * SS, y * SS, sr, f1, C.GREY + (a,), 0.0)
                C.tracked(dd, SAFE_X * SS, (y + 58) * SS, ru, f2, C.WHITE + (a,), 0.01)
        k_sl = C.seg(tt, c_slovo - c_perev, c_slovo - c_perev + 0.5)
        return C.over(img, C.done(lay), stamp("КАЖДОЕ СЛОВО", k_sl, W * 0.66, H * 0.50, C.RED, -6, 96)).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_silent), (c_zvali, b_zvali), (c_sem, sh_sem), (c_perev, d_perev)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.4, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 12 · Путин · Россия · Европа · мир · где попала ═════════════════════════
@scene("12")
def s12(t, dur):
    c_rus = cue("12", "О России", 2.1)
    c_eu = cue("12", "О Европе", 2.8)
    c_mir = cue("12", "О мире", 3.4)
    c_daty = cue("12", "С датами", 4.2)
    c_pop = cue("12", "Где попала", 5.1)
    c_prom = cue("12", "Где промахнулась", 6.0)
    c_vper = cue("12", "И что ещё впереди", 7.2)

    def a_putin(tt, d):
        img = verica("v12", "d_putin.mp4", tt, start=22.0, zoom=1.7, cx=0.5, cy=0.37, push=0.08, hand=3.0)
        img = C.fade(img, 0.6)
        return flash(C.over(img, word("ПУТИН", C.seg(tt, 0.0, 0.35), H * 0.60, 230, track=0.12), cap_v("15.12.2018")).convert("RGB"), tt, 0.08, 0.5)

    def b_rus(tt, d):
        img = map_shot(RU, "Russia", tt, d, (0.5, 0.55), 0.25)
        return flash(C.over(img, pulse_rings(MOSCOW[0], MOSCOW[1], tt, okno=RU), word("РОССИЯ", C.seg(tt, 0.0, 0.35), H * 0.60, 230, track=0.12)).convert("RGB"), tt, 0.08, 0.5)

    def sh_eu(tt, d):
        img = map_shot(EU, "Germany", tt, d, (0.5, 0.45), 0.25)
        return flash(C.over(img, word("ЕВРОПА", C.seg(tt, 0.0, 0.35), H * 0.60, 230, track=0.12)).convert("RGB"), tt, 0.08, 0.5)

    def d_mir(tt, d):
        img = map_shot(WORLD, "", tt, d, (0.55, 0.45), 0.25)
        return flash(C.over(img, word("МИР", C.seg(tt, 0.0, 0.35), H * 0.60, 230, track=0.16)).convert("RGB"), tt, 0.08, 0.5)

    def e_daty(tt, d):
        img = C.kb(dark_paper(15), tt / d, 0.06, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
        return C.over(img, fx.flip_number(["26.02.2014", "06.06.2015", "25.11.2015", "15.12.2018", "31.12.2018", "27.04.2019", "24.06.2019"],
                                          C.seg(tt, 0.0, d - 0.1), W / 2, H * 0.5, 170, C.WHITE)).convert("RGB")

    def f_stamps(tt, d):
        img = C.kb(dark_paper(16), tt / d, 0.05, 0.5, 0.5)
        img = fx.lampa(img, W / 2, H * 0.45, r=1300, dark=0.12)
        k1 = C.seg(tt, 0.0, 0.45)
        k2 = C.seg(tt, c_prom - c_pop, c_prom - c_pop + 0.45)
        k3 = C.seg(tt, c_vper - c_pop, c_vper - c_pop + 0.45)
        return C.over(img, stamp("СБЫЛОСЬ", k1, W * 0.26, H * 0.5, C.RED, -8, 96),
                      stamp("МИМО", k2, W * 0.52, H * 0.5, C.GREY, 6, 96),
                      stamp("РЕШАЕТСЯ", k3, W * 0.78, H * 0.5, C.WHITE, -5, 96)).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_putin), (c_rus, b_rus), (c_eu, sh_eu), (c_mir, d_mir), (c_daty, e_daty), (c_pop, f_stamps)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 13 · последняя запись · четыре недели ═════════════════════════
@scene("13")
def s13(t, dur):
    c_posle = cue("13", "После неё Верица прожила", 2.6)
    T_FREEZE = c_posle

    def a_last(tt, d):
        img = verica("v13", "g_final.mp4", tt, start=19.0, zoom=1.6, cx=0.5, cy=0.38, push=0.06, hand=2.0)
        return flash(C.over(img, K.date_tag("24.06.2019", C.seg(tt, 0.1, 0.5), sub="последняя запись"), cap_v("24.06.2019")).convert("RGB"), tt, 0.08, 0.5)

    def b_weeks(tt, d):
        if "frozen13" not in _v:
            _v["frozen13"] = verica("v13", "g_final.mp4", T_FREEZE, start=19.0, zoom=1.6, cx=0.5, cy=0.38, push=0.06, hand=2.0).convert("L").convert("RGB")
        img = C.vignette(_v["frozen13"], 0.6)
        img = C.fade(img, 0.75)
        k = C.seg(tt, 0.05, d - 0.1)
        return C.over(img, C.big_number("4 НЕДЕЛИ", "24 июня → 22 июля 2019", None, k, W / 2, H * 0.52, 240, count_from=0),
                      cap_v("24.06.2019")).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_last), (T_FREEZE, b_weeks)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.2)


# ═════════════════════════ 14 · титр ═════════════════════════
@scene("14")
def s14(t, dur):
    # [ПАУЗА 2 с] стоп-кадр уходит в темноту → титр на тёмной бумаге
    if t < 2.0:
        img = _v.get("frozen13")
        if img is None:
            T = cue("13", "После неё Верица прожила", 2.6)
            img = verica("v13", "g_final.mp4", T, start=19.0, zoom=1.6, cx=0.5, cy=0.38, push=0.06, hand=2.0).convert("L").convert("RGB")
            _v["frozen13"] = img
        img = C.fade(C.vignette(img, 0.6), 0.75 * (1 - C.seg(t, 0.3, 1.8)))
        return C.grain(img, t, 0.03)
    tt = t - 2.0
    d = dur - 2.0
    img = C.kb(dark_paper(17), tt / max(d, 0.1), 0.05, 0.5, 0.5)
    img = fx.lampa(img, W / 2, H * 0.42, r=1350, dark=0.12)
    k1 = C.seg(tt, 0.1, 0.8)
    k2 = C.seg(tt, 0.5, 1.2)
    k3 = C.seg(tt, 0.9, 1.6)
    lays = [C.text_layer(["ВСЕ ПРЕДСКАЗАНИЯ"], "head_l", 64, C.GREY, W / 2, H * 0.36, "ms", 0.34, a=k1),
            word("ВЕРИЦЫ ОБРЕНОВИЧ", k2, H * 0.52, 150, track=0.08),
            red_line(C.seg(tt, 0.8, 1.3), W / 2 - 240, W / 2 + 240, H * 0.52 + 28, 5),
            C.text_layer(["ПУТИН · РОССИЯ · ЕВРОПА · МИР"], "head_r", 40, C.WHITE, W / 2, H * 0.64, "ms", 0.3, a=k3)]
    img = C.over(img, *lays).convert("RGB")
    return C.finish(img, t, dur, fi=0.0, fo=1.2, grain_k=0.03, vig=0.25)


# ═════════════════════════ блоки 1-8 — из набора кадров kit и раскадровок blocks.py ═════════════════════════
def _register_blocks():
    import json as _j
    try:
        import kit
        import blocks
        tm = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timing.json"), encoding="utf-8"))
        kit.register(SCENES, blocks.SPECS, [s for s in tm["scenes"] if s.get("kind") in ("vrezka", "olga", "narr", "tail")])
    except Exception as e:  # noqa: BLE001 — хук должен работать и без блоков
        print("блоки 1-8 не подключены:", repr(e))


import os  # noqa: E402
_register_blocks()

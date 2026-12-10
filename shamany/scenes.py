#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Фильм «Шаманы о Путине» — блок 0 «ХУК», сцены 01-11 (первая минута: голос 80,75 с + вставки 22,6 с).

Правила ПРОРОЧЕСТВ: ни одной сцены «слова на чёрном», движение каждую секунду, в первой минуте
план 1–2 с, фамилия = портрет, место = карта, год = цифры/хроника, звук на каждом движении
(zvuk.py EVENTS). Метки честные: СКАЗАЛ САМ · ТИТРЫ · ПЕРЕСКАЗ — плашка меток вводится в сцене 11
и дальше идёт через весь фильм. Решение Андрея 09.12: ролик Габышева целиком, год в нём — 2028.
Времена фраз — секунды озвучки golos/golos.mp3 (по тишинам и .srt), в секунды сцены — rel().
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

SCENES = {}


def scene(sid):
    def deco(fn):
        SCENES[sid] = fn
        return fn
    return deco


def rel(sid, v):
    """секунда озвучки → секунда сцены (с учётом вставки в начале)"""
    s = C.scene_info(sid)
    return v - s["voice_start"] + s["insert"]


# ─────────────────────────── материалы ───────────────────────────
FYF = "Gabyshev_FYF_26-10-2026.mp4"          # ролик 21,6 с, 720×1280, титры наложены публикатором
KAZH = "Kazhetta_V019_TotalnyDzen_2023-07-29.mp4"
SAVEY = "Savey_V024_TV3_2012.mp4"


def _foto(stem):
    """файл фото по основе имени (jpg/png), если скачан; иначе имя-заглушка"""
    for ext in (".jpg", ".jpeg", ".png"):
        p = C.apath(stem + ext)
        if os.path.exists(p):
            return stem + ext
    return stem + ".jpg"


# портреты Габышева — РАЗНЫЕ снимки, каждый один раз на фильм (его слово 07.12)
GAB = [_foto("gab_%s" % c) for c in "abcdef"]
GAB = [g for g in GAB if os.path.exists(C.apath(g))] or ["gab_a.jpg"]


def gab(i):
    return GAB[i] if i < len(GAB) else GAB[-1]


CAP_GAB = ["Александр Габышев", "Якутия"]
CAP_GAB_2019 = ["Александр Габышев", "поход, 2019"]
CAP_PUTIN = ["Владимир Путин"]
CAP_KAZH = ["Кажетта Ахметжанова", "шаманка, Казахстан"]
CAP_SAVEY = ["Савей (Семён Васильев)", "эвенкийский шаман"]


# ─────────────────────────── карта России: Якутск → Москва ───────────────────────────
K.CITIES.update({"Якутск": (129.73, 62.03), "Нерюнгри": (124.72, 56.66), "Чита": (113.50, 52.03),
                 "Улан-Удэ": (107.58, 51.83), "Иркутск": (104.28, 52.29), "Красноярск": (92.87, 56.01),
                 "Новосибирск": (82.92, 55.03), "Омск": (73.37, 54.99), "Екатеринбург": (60.60, 56.84),
                 "Казань": (49.11, 55.80), "Москва": (37.62, 55.75)})
RUS = K.Okno(lon=(26.0, 143.0), lat=(40.5, 73.5))
ROUTE = [K.CITIES[n] for n in ("Якутск", "Нерюнгри", "Чита", "Улан-Удэ", "Иркутск", "Красноярск",
                               "Новосибирск", "Омск", "Екатеринбург", "Казань", "Москва")]


def map_base(okno=RUS, gain=2.2):
    base = K.base(okno, hot="Russia")
    return Image.fromarray(np.clip(np.asarray(base, np.float32) * gain, 0, 255).astype(np.uint8), "RGB")


def rings_at(x, y, tt, k=1.0, n=3, r0=12, r1=170, speed=0.9, a0=210):
    """пульсирующие кольца в точке карты"""
    lay = C.layer()
    dd = ImageDraw.Draw(lay)
    for j in range(n):
        ph = (tt * speed + j / n) % 1.0
        r = (r0 + r1 * ph) * SS
        a = int(a0 * (1 - ph) * k)
        if a > 0:
            dd.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], outline=C.RED + (a,), width=3 * SS)
    return C.done(lay)


# ─────────────────────────── телефон: вертикальный ролик в кадре ───────────────────────────
PH_W, PH_H = 540, 960


def fyf_frame(tt):
    return V.vid("fyf", FYF, 0.0, size=(PH_W, PH_H), fit="contain").at(tt)


def fyf_bg(tt, dark=0.42):
    """размытый тот же кадр на весь экран — фон под телефоном"""
    small = V.vid("fyf_bg", FYF, 0.0, size=(480, 270)).at(tt)
    big = small.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    return C.fade(big, dark)


def phone_layer(frame, cx, cy, scale=1.0, k=1.0, a=1.0):
    """корпус телефона: тёмная рамка со скруглением, тень, экран — кадр ролика"""
    if k <= 0 or a <= 0:
        return None
    kk = C.out_cubic(C.clamp(k))
    sc = scale * (0.92 + 0.08 * kk)
    w, h = int(PH_W * sc), int(PH_H * sc)
    bz = int(16 * sc)
    rad = int(44 * sc)
    body = Image.new("RGBA", (w + 2 * bz, h + 2 * bz), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle([0, 0, w + 2 * bz - 1, h + 2 * bz - 1], rad + bz, fill=(22, 22, 26, 255), outline=(70, 70, 76, 255), width=2)
    scr = frame.resize((w, h), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], rad, fill=255)
    body.paste(scr, (bz, bz), mask)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", body.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 170), (0, 0, body.size[0], body.size[1]), body.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    yy = cy + 60 * (1 - kk)
    lay.alpha_composite(sh, (int(cx - body.size[0] / 2 + 14), int(yy - body.size[1] / 2 + 30)))
    lay.alpha_composite(body, (int(cx - body.size[0] / 2), int(yy - body.size[1] / 2)))
    return C.alpha(lay, C.clamp(k * 2) * a)


def timer_layer(tt, total, k, x=SAFE_X, y=H - 110):
    """счётчик секунд ролика и красная полоса хода"""
    if k <= 0:
        return None
    s = min(tt, total)
    txt = "0:%02d / 0:%02d" % (int(s), int(round(total)))
    lays = [C.text_layer([txt], "head_r", 40, C.WHITE, x, y, "ls", 0.06, a=k, halo=0.6)]
    lays.append(red_line(1.0, x, x + 420, y + 18, 4, int(60 * k)))
    lays.append(red_line(C.clamp(s / total), x, x + 420, y + 18, 4, int(255 * k)))
    return C.over(C.layer(), *lays)


# ─────────────────────────── плашка меток: СКАЗАЛ САМ · ТИТРЫ · ПЕРЕСКАЗ ───────────────────────────
MARKS = {
    "sam": ("СКАЗАЛ САМ", "mic"),
    "titry": ("НАПИСАНО В ТИТРАХ", "bars"),
    "pereskaz": ("ПЕРЕСКАЗАЛ ДРУГОЙ", "bubble"),
}


def _glyph(d, kind, x, y, r, col):
    """простые знаки: микрофон, две полосы титров, облачко речи (в супер-масштабе SS)"""
    s = SS
    if kind == "mic":
        d.rounded_rectangle([x - r * 0.42 * s, y - r * 1.1 * s, x + r * 0.42 * s, y + r * 0.25 * s], int(r * 0.42 * s), fill=col)
        d.arc([x - r * 0.75 * s, y - r * 0.55 * s, x + r * 0.75 * s, y + r * 0.6 * s], 0, 180, fill=col, width=int(3 * s))
        d.rectangle([x - 1.5 * s, y + r * 0.6 * s, x + 1.5 * s, y + r * 1.05 * s], fill=col)
        d.rectangle([x - r * 0.45 * s, y + r * 1.05 * s, x + r * 0.45 * s, y + r * 1.15 * s], fill=col)
    elif kind == "bars":
        d.rectangle([x - r * 1.1 * s, y - r * 0.25 * s, x + r * 1.1 * s, y + r * 0.05 * s], fill=col)
        d.rectangle([x - r * 0.7 * s, y + r * 0.35 * s, x + r * 0.7 * s, y + r * 0.65 * s], fill=col)
    else:
        d.rounded_rectangle([x - r * 1.1 * s, y - r * 0.9 * s, x + r * 1.1 * s, y + r * 0.5 * s], int(r * 0.35 * s), outline=col, width=int(3 * s))
        d.polygon([(x - r * 0.5 * s, y + r * 0.45 * s), (x - r * 0.2 * s, y + r * 0.45 * s), (x - r * 0.75 * s, y + r * 1.05 * s)], fill=col)


def badge(kind, k, cx, cy, px=44, scale=1.0, a=1.0):
    """метка на экране: контурная плашка со знаком и словом; появляется с подскоком"""
    if k <= 0 or a <= 0:
        return None
    text, glyph = MARKS[kind]
    kk = C.out_back(C.clamp(k))
    sc = scale * (0.6 + 0.4 * kk)
    f = C.font("head", int(px * sc * SS))
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    tw = C.text_w(d0, text, f, 0.1) / SS
    r = px * 0.55 * sc
    pad = px * 0.55 * sc
    w = tw + r * 2.6 + pad * 2.2
    h = px * 1.9 * sc
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    al = int(255 * C.clamp(k * 2) * a)
    box = [(cx - w / 2) * SS, (cy - h / 2) * SS, (cx + w / 2) * SS, (cy + h / 2) * SS]
    d.rounded_rectangle(box, int(h * 0.3 * SS), fill=(14, 14, 17, int(al * 0.82)), outline=C.WHITE + (al,), width=int(2.5 * SS))
    gx = (cx - w / 2 + pad + r * 1.1) * SS
    _glyph(d, glyph, gx, cy * SS, r, C.WHITE + (al,))
    C.tracked(d, (cx - w / 2 + pad + r * 2.6) * SS, (cy + px * 0.36 * sc) * SS, text, f, C.WHITE + (al,), 0.1)
    return C.done(lay)


# ─────────────────────────── карточки-загадки ───────────────────────────
def silhouette(k, cx, cy, hgt=420, a=1.0, q=True):
    """безымянный персонаж: силуэт без лица со знаком вопроса"""
    if k <= 0:
        return None
    kk = C.out_back(C.clamp(k))
    s = SS
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    al = int(255 * C.clamp(k * 2) * a)
    hh = hgt * (0.85 + 0.15 * kk)
    r = hh * 0.17
    hy = cy - hh * 0.28
    col = (70, 70, 76, al)
    d.ellipse([(cx - r) * s, (hy - r) * s, (cx + r) * s, (hy + r) * s], fill=col)
    sw = hh * 0.62
    d.rounded_rectangle([(cx - sw / 2) * s, (hy + r * 1.25) * s, (cx + sw / 2) * s, (cy + hh * 0.5) * s], int(sw * 0.35 * s), fill=col)
    if q:
        f = C.font("head", int(r * 1.5 * s))
        C.tracked(d, cx * s, (hy + r * 0.55) * s, "?", f, C.RED + (al,), 0.0, "ms")
    return C.done(lay)


_cards = {}


def paper_card(key, w, h, lines, big=None, seed=4, blur_lines=True):
    """бумажная карточка: крупная строка (big) и размытые полосы текста — «газета, которую ещё не открыли»"""
    ck = (key, w, h, tuple(lines), big)
    if ck in _cards:
        return _cards[ck]
    s = 2
    im = C.paper(w * s, h * s, seed=seed, tone=(232, 226, 212), dark=0.0).convert("RGB")
    d = ImageDraw.Draw(im)
    m = 26 * s
    d.rectangle([m, m, w * s - m, m + 6 * s], fill=(40, 38, 36))
    y = m + 30 * s
    if big:
        f = C.font("black", int(h * 0.26 * s))
        d.text((w * s / 2, y + h * 0.13 * s), big, font=f, fill=(32, 30, 28), anchor="mm")
        y += h * 0.30 * s
    fl = C.font("serif", int(h * 0.075 * s))
    for ln in lines:
        d.text((m, y), ln, font=fl, fill=(60, 56, 52))
        y += h * 0.105 * s
    if blur_lines:
        rng = np.random.default_rng(seed)
        for _ in range(9):
            if y > h * s - m - 10 * s:
                break
            lw = rng.uniform(0.55, 0.95) * (w * s - 2 * m)
            d.rectangle([m, y, m + lw, y + h * 0.028 * s], fill=(150, 144, 136))
            y += h * 0.05 * s
    out = im.resize((w, h), Image.LANCZOS)
    _cards[ck] = out
    return out


def video_card(frame, w, h, lines, k_grade=0.6):
    """карточка-отпечаток с кадром ВИДЕО (для героев, у кого нет свободного фото): белое поле, кадр, подпись"""
    s = 2
    m = 12 * s
    px = max(13, int(w / 14))
    _d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    while px > 13 and max(_d.textlength(ln, font=C.font("serif_i", px * s)) for ln in lines) > (w - 2 * 12 - 12) * s:
        px -= 1
    cap_h = (int(px * 1.25) * len(lines) + 10) * s
    im = C.paper(w * s, h * s, seed=5 + len(lines), tone=(236, 232, 222), dark=0.0).convert("RGBA")
    d = ImageDraw.Draw(im)
    box = (m, m, w * s - m, h * s - m - cap_h)
    bw_, bh_ = box[2] - box[0], box[3] - box[1]
    ph = frame.convert("RGB")
    r = max(bw_ / ph.size[0], bh_ / ph.size[1])
    ph = ph.resize((max(1, int(ph.size[0] * r)), max(1, int(ph.size[1] * r))), Image.LANCZOS)
    x0 = (ph.size[0] - bw_) // 2
    y0 = (ph.size[1] - bh_) // 2
    ph = V.grade(ph.crop((x0, y0, x0 + bw_, y0 + bh_)), k_grade)
    im.paste(ph, (box[0], box[1]))
    d.rectangle(box, outline=(120, 110, 95, 255), width=2)
    y = h * s - m - cap_h + int(px * 1.15) * s
    for ln in lines:
        d.text((m + 4 * s, y), ln, font=C.font("serif_i", px * s), fill=(74, 66, 58, 255), anchor="ls")
        y += int(px * 1.25) * s
    return im.resize((w, h), Image.LANCZOS)


def map_bg(tt, d, city="Якутск", dark=0.22, zoom=0.08, route=True):
    """карта фоном: маршрут, пульс в городе, медленный наезд — картинка, которая движется"""
    img = map_base(RUS, 2.4)
    x, y = RUS.xy(*K.CITIES[city])
    lays = [rings_at(x, y, tt, 1.0, a0=140)]
    if route:
        lays.append(K.line_layer(ROUTE, 1.0, okno=RUS, width=3, dash=(16, 12), glow=False, head=False))
    img = C.over(img, *lays).convert("RGB")
    img = C.kb(img, tt / max(0.5, d), zoom, x / W, y / H)
    return C.fade(img, 1 - dark)


CAP_FYF = ["Александр Габышев", "кадр ролика, 2026"]


def foto_bg(stem, tt, d, dark=0.55, zoom=0.08, cx=0.5, cy=0.5, bw=0.0):
    """фото фоном под текст: наезд, притемнено, строй архива"""
    img = C.kb(C.foto(_foto(stem)), tt / max(0.5, d), zoom, cx, cy)
    img = V.grade(img, 0.6)
    if bw > 0:
        a = np.asarray(img, np.float32)
        lum = a.mean(axis=2, keepdims=True)
        img = Image.fromarray(np.clip(a * (1 - bw) + lum * bw, 0, 255).astype(np.uint8), "RGB")
    return C.fade(img, 1 - dark)


# ═════════════════════════ 01 · 2019 · карта Якутия → Москва · пешком · 8000 км ═════════════════════════
@scene("01")
def s01(t, dur):
    c_mart = rel("01", 0.12)
    c_yak = rel("01", 1.75)
    c_mos = rel("01", 3.32)
    c_chel = rel("01", 4.00)
    c_pesh = rel("01", 5.00)
    c_vper = rel("01", 5.71)
    c_km = rel("01", 7.0)
    yx, yy = RUS.xy(*K.CITIES["Якутск"])
    mx, my = RUS.xy(*K.CITIES["Москва"])

    def a_god(tt, d):
        k = C.seg(tt, 0.05, 0.95)
        img = V.cifry_frame(k, t, px=440, text="2019", glow=1.0 if k >= 1 else 0.6 * k)
        kl = C.seg(tt, c_mart + 0.05, c_mart + 0.4)
        img = C.over(img, label("МАРТ", kl, H * 0.5 - 300, 44, C.WHITE, track=0.4),
                     label("ЯКУТИЯ · ПОХОД НА МОСКВУ", C.seg(tt, c_mart + 0.9, c_mart + 1.3), H * 0.5 + 300, 30)).convert("RGB")
        return img

    def b_map(tt, d):
        img = map_base()
        k_line = C.seg(tt, c_mos - c_yak, c_vper - c_yak + 0.6)
        lays = [rings_at(yx, yy, tt, 1.0),
                K.city_layer(["Якутск"], C.seg(tt, 0.05, 0.4), okno=RUS, px=34, side={"Якутск": "r"})]
        if k_line > 0:
            lays.append(K.line_layer(ROUTE, k_line, okno=RUS, width=4, dash=(16, 12), glow=True, head=True))
        lays.append(K.city_layer(["Москва"], C.seg(tt, c_mos - c_yak + 0.1, c_mos - c_yak + 0.5), okno=RUS, px=34, side={"Москва": "r"}))   # его замечание №6 09.12: подпись справа, не режется краем
        lays.append(K.date_tag("МАРТ 2019", C.seg(tt, 0.0, 0.4)))
        kp = C.seg(tt, c_pesh - c_yak, c_pesh - c_yak + 0.4)
        lays.append(word("ПЕШКОМ", kp, H * 0.84, 150, "head", C.WHITE, 0.12, rise=36))
        kn = C.seg(tt, c_vper - c_yak + 0.1, c_km - c_yak + 0.3)
        if kn > 0:
            lays.append(C.big_number("8 000 КМ", None, "впереди", kn, cx=W * 0.5, cy=H * 0.40, px=230, count_from=0))
        img = C.over(img, *lays).convert("RGB")
        # камера: от Якутска к середине пути
        kk = C.smoother(C.clamp(tt / max(1.0, d)))
        img = C.kb(img, 0.0, 0.0, 0.5, 0.5) if kk <= 0 else V.zoom_at(img, 1.0 + 0.10 * kk, C.lerp(yx, (yx + mx) / 2, kk), C.lerp(yy, (yy + my) / 2, kk))
        img = flash(img, tt, 0.1, 0.55)
        if c_pesh - c_yak <= tt < c_pesh - c_yak + 0.1:
            img = flash(img, tt - (c_pesh - c_yak), 0.1, 0.4)
        return C.grain(img, t, 0.03)

    fn, tt, d = shots(t, [(0.0, a_god), (c_yak, b_map)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.25)


# ═════════════════════════ 02 · Александр Габышев · шаман-воин ═════════════════════════
@scene("02")
def s02(t, dur):
    c_zovut = rel("02", 7.91)
    c_imya = rel("02", 8.45)
    c_sam = rel("02", 9.83)
    c_voin = rel("02", 10.90)

    def a_portret(tt, d):
        img = foto_bg("yakutsk_a", tt, d, dark=0.6, zoom=0.10, cx=0.5, cy=0.45)
        tex = V.portret(gab(0), 620, 760, CAP_GAB, bw=False, cy_crop=0.18)
        lays = [V.portret_layer(tex, W * 0.33, H * 0.52, C.seg(tt, 0.05, 0.6), ang=-2.0, rise=70),
                label("ЗОВУТ ЕГО", C.seg(tt, 0.1, 0.4), H * 0.32, 34, C.GREY, x=W * 0.60, anchor="ls", track=0.3),
                word("АЛЕКСАНДР", C.seg(tt, c_imya - c_zovut, c_imya - c_zovut + 0.4), H * 0.46, 110, "head", C.WHITE, 0.08, x=W * 0.60, anchor="ls", rise=30),
                word("ГАБЫШЕВ", C.seg(tt, c_imya - c_zovut + 0.25, c_imya - c_zovut + 0.65), H * 0.58, 110, "head", C.WHITE, 0.08, x=W * 0.60, anchor="ls", rise=30)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.45)

    def b_voin(tt, d):
        img = map_bg(tt, d, "Якутск", dark=0.45, zoom=0.10)
        tex = V.portret(gab(1), 420, 540, CAP_GAB_2019, bw=True, cy_crop=0.12)
        kv = C.seg(tt, c_voin - c_sam, c_voin - c_sam + 0.4)
        lays = [V.portret_layer(tex, W * 0.68, H * 0.52, C.seg(tt, 0.0, 0.5), ang=2.5, rise=70),
                label("САМ СЕБЯ ОН НАЗЫВАЕТ", C.seg(tt, 0.1, 0.5), H * 0.40, 34, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
                word("ШАМАН-ВОИН", kv, H * 0.55, 128, "head", C.WHITE, 0.06, x=SAFE_X, anchor="ls", rise=30, maxw=W * 0.5),
                label("САМОНАЗВАНИЕ", C.seg(tt, c_voin - c_sam + 0.5, c_voin - c_sam + 0.9), H * 0.55 + 60, 28, C.GREY, x=SAFE_X, anchor="ls", track=0.4)]
        out = C.over(img, *lays).convert("RGB")
        if 0 < tt < 0.25:
            out = fx.glitch(out, 0.6 * (1 - tt / 0.25), seed=int(t * 30), slices=10, shift=70, rgb=10)
        return out

    fn, tt, d = shots(t, [(0.0, a_portret), (c_sam, b_voin)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 03 · цель: изгнать Путина из Кремля · срок ═════════════════════════
@scene("03")
def s03(t, dur):
    c_cel = rel("03", 12.23)
    c_odna = rel("03", 12.76)
    c_izg = rel("03", 13.25)
    c_putin = rel("03", 14.45)
    c_kreml = rel("03", 15.75)
    c_srok = rel("03", 16.67)
    c_avg = rel("03", 17.55)
    c_21 = rel("03", 18.40)

    def a_cel(tt, d):
        img = foto_bg("kremlin_b", tt, d + 2.0, dark=0.62, zoom=0.08, cx=0.5, cy=0.45)
        lays = [label("ЦЕЛЬ · ПО ЕГО ЖЕ СЛОВАМ · ОДНА", C.seg(tt, 0.05, 0.45), H * 0.38, 36, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.05, 0.45), SAFE_X, SAFE_X + 90, H * 0.38 + 18, 3)]
        ki = C.seg(tt, c_izg - c_cel, c_izg - c_cel + 0.5)
        if ki > 0:
            lays.append(fx.typed("ИЗГНАТЬ", ki, "head", 170, C.WHITE, SAFE_X, H * 0.56, 0.06, True, t))
        return C.over(img, *lays).convert("RGB")

    def b_putin(tt, d):
        img = foto_bg("kremlin_b", tt + 2.0, d + 2.0, dark=0.6, zoom=0.08, cx=0.5, cy=0.45)
        tex = V.portret(_foto("putin_a"), 520, 640, CAP_PUTIN, bw=False, cy_crop=0.12)
        lays = [V.portret_layer(tex, W * 0.70, H * 0.50, C.seg(tt, 0.0, 0.5), ang=-2.0, rise=60),
                C.text_layer(["ИЗГНАТЬ"], "head", 170, C.WHITE, SAFE_X, H * 0.56, "ls", 0.06, a=1.0, halo=0.7),
                word("ВЛАДИМИРА ПУТИНА", C.seg(tt, 0.05, 0.45), H * 0.56 + 110, 80, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=24, maxw=W * 0.52)]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.4)

    def c_kremlin(tt, d):
        img = C.kb(C.foto(_foto("kremlin_a")), tt / max(0.5, d), 0.12, 0.5, 0.42)
        img = V.grade(img, 0.5)
        kd = C.seg(tt, c_srok - c_kreml, c_srok - c_kreml + 0.4)
        img = C.fade(img, 1 - 0.55 * kd)
        lays = [word("ИЗ КРЕМЛЯ", C.seg(tt, 0.0, 0.4), H * 0.80, 150, "head", C.WHITE, 0.1, rise=36),
                C.caption("Москва · Кремль", None, None, k=C.seg(tt, 0.3, 0.8))]
        if kd > 0:
            lays.append(label("ОН НАЗВАЛ И СРОК", kd, H * 0.30, 40, C.WHITE, track=0.35))
            kf = C.seg(tt, c_avg - c_kreml, c_21 - c_kreml + 0.3)
            lays.append(fx.flip_number(["МАРТ 2019", "ИЮЛЬ 2019", "ЯНВАРЬ 2020", "АВГУСТ 2021"], kf, W / 2, H * 0.52, 190))
            if kf >= 1:
                lays.append(C.text_layer(["АВГУСТ 2021"], "head", 190, C.RED, W / 2, H * 0.52 + 190 * 0.36, "ms", 0.02,
                                         a=C.seg(tt, c_21 - c_kreml + 0.3, c_21 - c_kreml + 0.6)))
                lays.append(label("ПО ЕГО СЛОВАМ · 2019", C.seg(tt, c_21 - c_kreml + 0.5, c_21 - c_kreml + 0.9), H * 0.52 + 130, 28))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.1, 0.5)

    fn, tt, d = shots(t, [(0.0, a_cel), (c_putin, b_putin), (c_kreml, c_kremlin)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 04 · срок прошёл · Путин остался · суд · лечение ═════════════════════════
@scene("04")
def s04(t, dur):
    c_proshel = rel("04", 20.05)
    c_ostal = rel("04", 21.17)
    c_gab = rel("04", 22.30)
    c_iyul = rel("04", 23.05)
    c_sud = rel("04", 25.45)
    c_lech = rel("04", 26.10)

    def a_strike(tt, d):
        img = C.kb(C.foto(_foto("kremlin_a")), 1.0 + tt / 3, 0.04, 0.5, 0.42)
        img = C.fade(V.grade(img, 0.5), 0.45)
        ks = C.seg(tt, c_proshel - c_proshel + 0.1, 0.6)
        lays = [C.text_layer(["АВГУСТ 2021"], "head", 190, C.RED, W / 2, H * 0.52 + 190 * 0.36, "ms", 0.02, a=1.0),
                red_line(ks, W * 0.22, W * 0.78, H * 0.52 + 8, 10),
                word("СРОК ПРОШЁЛ", C.seg(tt, 0.2, 0.6), H * 0.82, 110, "head", C.WHITE, 0.1, rise=30)]
        return C.over(img, *lays).convert("RGB")

    def b_ostal(tt, d):
        img = C.kb(C.foto(_foto("putin_b")), tt / max(0.5, d), 0.12, 0.5, 0.35)
        img = V.grade(img, 0.45)
        lays = [word("ПУТИН ОСТАЛСЯ", C.seg(tt, 0.05, 0.45), H * 0.82, 120, "head", C.WHITE, 0.1, rise=30),
                C.caption("Москва · инаугурация", "7 мая 2024", None, k=C.seg(tt, 0.3, 0.8))]
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.1, 0.5)

    def c_sud_(tt, d):
        img = map_bg(tt, d, "Якутск", dark=0.28, zoom=0.12, route=False)
        lays = [K.city_layer(["Якутск"], C.seg(tt, 0.1, 0.5), okno=RUS, px=34, side={"Якутск": "r"}),
                K.date_tag("ЯКУТСК", C.seg(tt, 0.1, 0.5))]
        rows = [("С ИЮЛЯ 2021", c_iyul), ("ПО РЕШЕНИЮ СУДА", c_sud), ("ПРИНУДИТЕЛЬНОЕ ЛЕЧЕНИЕ", c_lech)]
        for i, (txt, c) in enumerate(rows):
            k = C.seg(tt, c - c_gab, c - c_gab + 0.4)
            if k > 0:
                lays.append(word(txt, k, H * 0.36 + i * 130, 84 if i < 2 else 72, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=26, maxw=W * 0.6))
        lays.append(label("ЯКУТСКИЙ ГОРОДСКОЙ СУД · 26 ИЮЛЯ 2021", C.seg(tt, c_lech - c_gab + 0.6, c_lech - c_gab + 1.0), H * 0.36 + 3 * 130 - 40, 26, C.GREY, x=SAFE_X, anchor="ls", track=0.3))
        out = C.over(img, *lays).convert("RGB")
        return flash(out, tt, 0.08, 0.35)

    fn, tt, d = shots(t, [(0.0, a_strike), (c_ostal, b_ostal), (c_gab, c_sud_)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 05 · осень 2026 · ролик 21 секунда · смотрите на титры ═════════════════════════
@scene("05")
def s05(t, dur):
    c_osen = rel("05", 27.82)
    c_26 = rel("05", 29.0)
    c_set = rel("05", 30.61)
    c_rolik = rel("05", 31.60)
    c_21 = rel("05", 32.40)
    c_smotr = rel("05", 33.74)

    def a_god(tt, d):
        img = foto_bg("yakutsk_b", tt, d, dark=0.58, zoom=0.08, cx=0.5, cy=0.5, bw=0.7)
        kf = C.seg(tt, 0.15, c_26 - c_osen + 0.7)
        lays = [label("И ВОТ · ОСЕНЬ", C.seg(tt, 0.05, 0.4), H * 0.52 - 240, 44, C.WHITE, track=0.4),
                fx.flip_number(["2021", "2022", "2023", "2024", "2025", "2026"], kf, W / 2, H * 0.52, 300)]
        if kf >= 1:
            lays.append(C.text_layer(["2026"], "head", 300, C.RED, W / 2, H * 0.52 + 300 * 0.36, "ms", 0.02, a=C.seg(tt, c_26 - c_osen + 0.7, c_26 - c_osen + 1.0)))
        return C.over(img, *lays).convert("RGB")

    def b_phone(tt, d):
        fr = fyf_frame(0.0)
        img = fyf_bg(0.0, 0.38)
        img = C.kb(img, tt / max(0.5, d), 0.05, 0.5, 0.5)
        kp = C.seg(tt, 0.0, 0.6)
        lays = [phone_layer(fr, W * 0.5, H * 0.52, 1.0, kp),
                label("ТЕЛЕГРАМ-КАНАЛ · 26 ОКТЯБРЯ 2026", C.seg(tt, 0.3, 0.7), 120, 30, C.GREY, x=W - SAFE_X, anchor="rs", track=0.3),
                label("В СЕТИ ПОЯВЛЯЕТСЯ РОЛИК", C.seg(tt, 0.1, 0.5), 120, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
        kn = C.seg(tt, c_21 - c_set, c_21 - c_set + 1.0)
        if kn > 0:
            lays.append(C.big_number("21 СЕКУНДА", "ДЛИНОЙ В", None, kn, cx=W * 0.78, cy=H * 0.50, px=170, count_from=0))
        ks = C.seg(tt, c_smotr - c_set, c_smotr - c_set + 0.4)
        if ks > 0:
            lays.append(word("СМОТРИТЕ НА ТИТРЫ", ks, H - 150, 96, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=26, maxw=W * 0.55))
            lays.append(red_line(C.seg(tt, c_smotr - c_set + 0.3, c_smotr - c_set + 0.7), SAFE_X, SAFE_X + 560, H - 128, 5))
        out = C.over(img, *lays).convert("RGB")
        if 0 < tt < 0.2:
            out = fx.glitch(out, 0.6 * (1 - tt / 0.2), seed=int(t * 30), slices=12, shift=90, rgb=14)
        return out

    fn, tt, d = shots(t, [(0.0, a_god), (c_set, b_phone)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 06 · РОЛИК ЦЕЛИКОМ · метка ТИТРЫ · счётчик ═════════════════════════
@scene("06")
def s06(t, dur):
    T = 21.6
    tv = min(t, T - 0.04)
    fr = fyf_frame(tv)
    img = fyf_bg(tv, 0.40)
    lays = [phone_layer(fr, W * 0.5, H * 0.52, 1.0, 1.0),
            timer_layer(t, T, C.seg(t, 0.2, 0.6)),
            C.caption("Ролик · телеграм-канал", "26 октября 2026", None, k=C.seg(t, 0.4, 0.9), y=H - 40)]
    out = C.over(img, *lays).convert("RGB")
    if t < 0.15:
        out = fx.glitch(out, 0.7 * (1 - t / 0.15), seed=int(t * 30), slices=12, shift=100, rgb=14)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.025, vig=0.3)


# ═════════════════════════ 07 · в ролике 2028 · в поиске 2027 · есть ли он у шаманов ═════════════════════════
@scene("07")
def s07(t, dur):
    c_vrol = rel("07", 34.85)
    c_28 = rel("07", 36.05)
    c_poisk = rel("07", 37.75)
    c_drug = rel("07", 39.3)
    c_27 = rel("07", 40.0)
    c_otk = rel("07", 41.09)
    c_est = rel("07", 42.0)

    def a_2028(tt, d):
        fr = fyf_frame(21.5)
        img = C.fade(fyf_bg(21.5, 0.35), 1 - 0.3 * C.seg(tt, c_28 - c_vrol, c_28 - c_vrol + 0.5))
        k_mv = C.seg(tt, c_28 - c_vrol - 0.2, c_28 - c_vrol + 0.4)
        kk = C.out_cubic(k_mv)
        cx = C.lerp(W * 0.5, W * 0.14, kk)
        sc = C.lerp(1.0, 0.55, kk)
        lays = [phone_layer(fr, cx, C.lerp(H * 0.52, H * 0.5, kk), sc, 1.0, a=1 - 0.2 * kk),
                label("В РОЛИКЕ ГОД", C.seg(tt, 0.05, 0.4), 150, 40, C.WHITE, x=W * 0.62, anchor="ms", track=0.4)]
        k28 = C.seg(tt, c_28 - c_vrol, c_28 - c_vrol + 0.8)
        if k28 > 0:
            lays.append(V.cifry(k28, t, px=400, text="2028", glow=1.0 if k28 >= 1 else 0.5 * k28))
            lays.append(label("ТАК НАПИСАНО В ТИТРАХ РОЛИКА", C.seg(tt, c_28 - c_vrol + 0.5, c_28 - c_vrol + 0.9), H * 0.5 + 290, 30, C.WHITE, x=W * 0.62, anchor="ms", track=0.35))
        out = C.over(img, *lays).convert("RGB")
        return flash(out, tt - (c_28 - c_vrol), 0.08, 0.4) if tt >= c_28 - c_vrol else out

    def b_search(tt, d):
        img = map_bg(tt, d, "Москва", dark=0.4, zoom=0.04)
        # 2028 из ролика — уходит в угол
        kz = C.seg(tt, 0.0, 0.6)
        lays = [K.date_tag("2028", 1.0, sub="в ролике")]
        # строка поиска
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        kb_ = C.out_cubic(C.seg(tt, 0.05, 0.5))
        bw = int((W - 2 * SAFE_X - 200) * kb_)
        bx0, by0 = (W - bw) / 2, H * 0.40
        bh = 110
        if bw > 60:
            dd.rounded_rectangle([bx0 * SS, by0 * SS, (bx0 + bw) * SS, (by0 + bh) * SS], int(bh / 2 * SS), fill=(236, 236, 240, 255))
            r = 20 * SS
            cx_, cy_ = (bx0 + 62) * SS, (by0 + bh / 2 - 4) * SS
            dd.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], outline=(60, 60, 66, 255), width=int(4 * SS))
            dd.line([(cx_ + r * 0.7, cy_ + r * 0.7), (cx_ + r * 1.5, cy_ + r * 1.5)], fill=(60, 60, 66, 255), width=int(5 * SS))
        lays.append(C.done(lay))
        if kb_ >= 1:
            kt = C.seg(tt, 0.5, c_27 - c_poisk)
            lays.append(fx.typed("предсказание шамана 2027", kt, "sans_b", 52, (40, 40, 46), (W - bw) / 2 + 120, by0 + 74, 0.0, True, t))
        lays.append(label("А В ПОИСКЕ ЛЮДИ НАБИРАЮТ ДРУГОЙ", C.seg(tt, 0.1, 0.5), H * 0.40 - 60, 34, C.GREY, track=0.3))
        k27 = C.seg(tt, c_27 - c_poisk, c_27 - c_poisk + 0.5)
        lays.append(word("2027", k27, H * 0.80, 260, "head", C.WHITE, 0.04, rise=40))
        lays.append(label("ДРУГОЙ ГОД", C.seg(tt, c_27 - c_poisk + 0.3, c_27 - c_poisk + 0.7), H * 0.80 + 60, 30))
        out = C.over(img, *lays).convert("RGB")
        return flash(out, tt, 0.08, 0.35)

    def c_shamans(tt, d):
        img = foto_bg("iengra_a", tt, d, dark=0.66, zoom=0.08, cx=0.5, cy=0.45, bw=0.9)
        lays = [K.date_tag("2028", 1.0, sub="в ролике"),
                C.caption("Эвенки · Якутия", "1907", None, k=C.seg(tt, 0.4, 0.9)),
                C.text_layer(["2027"], "head", 150, C.WHITE, SAFE_X, 150 + 150 * 0.36, "ls", 0.04, a=1.0, halo=0.6),
                label("В ПОИСКЕ", 1.0, 215, 26, C.GREY, x=SAFE_X, anchor="ls", track=0.3)]
        for i in range(3):
            k = C.seg(tt, 0.1 + i * 0.22, 0.5 + i * 0.22)
            lays.append(silhouette(k, W * (0.3 + 0.2 * i), H * 0.56, 400))
        lays.append(label("ОТКУДА ОН ВЗЯЛСЯ · ЕСТЬ ЛИ ОН У ШАМАНОВ", C.seg(tt, c_est - c_otk, c_est - c_otk + 0.4), H - 120, 32, C.WHITE, track=0.35))
        return flash(C.over(img, *lays).convert("RGB"), tt, 0.08, 0.3)

    fn, tt, d = shots(t, [(0.0, a_2028), (c_poisk, b_search), (c_otk, c_shamans)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 08 · скажем в конце · собрали всё · трое ═════════════════════════
@scene("08")
def s08(t, dur):
    c_konce = rel("08", 43.62)
    c_sobr = rel("08", 44.84)
    c_putin = rel("08", 46.3)
    c_ross = rel("08", 46.9)
    c_troe = rel("08", 47.6)
    c_gab = rel("08", 48.12)
    c_kazh = rel("08", 49.58)
    c_savey = rel("08", 51.69)

    def a_sobrali(tt, d):
        img = map_bg(tt, d, "Москва", dark=0.3, zoom=0.06)
        lays = [label("ОТВЕТ — В КОНЦЕ", C.seg(tt, 0.05, 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
                red_line(C.seg(tt, 0.05, 0.4), SAFE_X, SAFE_X + 90, 168, 3),
                word("СОБРАЛИ ВСЁ", C.seg(tt, c_sobr - c_konce, c_sobr - c_konce + 0.4), H * 0.42, 120, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=30)]
        for i, (txt, c, col, px) in enumerate((("О ПУТИНЕ", c_putin, C.WHITE, 96), ("И О РОССИИ", c_ross, C.WHITE, 96), ("ТРОЕ", c_troe, C.RED, 150))):
            k = C.seg(tt, c - c_konce, c - c_konce + 0.35)
            if k > 0:
                lays.append(word(txt, k, H * 0.42 + 120 + i * 120, px, "head", col, 0.08, x=W - SAFE_X, anchor="rs", rise=30))
        return C.over(img, *lays).convert("RGB")

    def b_troe(tt, d):
        img = map_bg(tt, d, "Чита", dark=0.45, zoom=0.05)
        lays = []
        kg = C.seg(tt, 0.0, 0.5)
        lays.append(V.portret_layer(video_card(fyf_frame(1.0), 400, 600, CAP_FYF), W * 0.2, H * 0.50, kg, ang=-2.5, rise=70))
        kk_ = C.seg(tt, c_kazh - c_gab, c_kazh - c_gab + 0.5)
        if kk_ > 0:
            fr = V.vid("kazh", KAZH, 40.0, size=(560, 420)).at(tt)
            lays.append(V.portret_layer(video_card(fr, 480, 460, CAP_KAZH), W * 0.5, H * 0.46, kk_, ang=1.5, rise=70))
        ks = C.seg(tt, c_savey - c_gab, c_savey - c_gab + 0.5)
        if ks > 0:
            fr = V.vid("savey", SAVEY, 5.0, size=(560, 420)).at(tt)
            lays.append(V.portret_layer(video_card(fr, 480, 460, CAP_SAVEY), W * 0.8, H * 0.50, ks, ang=-1.5, rise=70))
        names = [("ГАБЫШЕВ", 0.2, kg), ("КАЖЕТТА", 0.5, kk_), ("САВЕЙ", 0.8, ks)]
        for txt, x, k in names:
            lays.append(word(txt, k, H * 0.90, 72, "head", C.WHITE, 0.1, x=W * x, anchor="ms", rise=20, maxw=W * 0.28))
        lays.append(label("ТРОЕ · ЯКУТИЯ · КАЗАХСТАН · ЭВЕНКИЯ", C.seg(tt, 0.3, 0.7), 120, 30, C.GREY, track=0.35))
        out = C.over(img, *lays).convert("RGB")
        for c in (0.0, c_kazh - c_gab, c_savey - c_gab):
            if c <= tt < c + 0.08:
                out = flash(out, tt - c, 0.08, 0.35)
        return out

    fn, tt, d = shots(t, [(0.0, a_sobrali), (c_gab, b_troe)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.25)


# ═════════════════════════ 09 · три загадки ═════════════════════════
@scene("09")
def s09(t, dur):
    c_zag = rel("09", 53.78)
    c_tri = rel("09", 54.6)
    c_zhen = rel("09", 55.73)
    c_glave = rel("09", 57.3)
    c_gaz = rel("09", 59.35)
    c_2013 = rel("09", 61.5)
    c_36 = rel("09", 62.97)
    c_mes = rel("09", 64.6)
    img = map_bg(t, dur, "Иркутск", dark=0.35, zoom=0.05)
    lays = [label("ПО ДОРОГЕ РАЗГАДАЕМ", C.seg(t, 0.05, 0.45), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, 0.05, 0.45), SAFE_X, SAFE_X + 90, 168, 3),
            word("ТРИ ЗАГАДКИ", C.seg(t, c_tri, c_tri + 0.4), 150 + 110, 96, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=26)]
    cols = [W * 0.2, W * 0.5, W * 0.8]
    for i, cx in enumerate(cols):
        k = C.seg(t, c_tri + 0.3 + i * 0.15, c_tri + 0.6 + i * 0.15)
        lays.append(label("%02d" % (i + 1), k, H * 0.36, 44, C.GREY, x=cx, anchor="ms", track=0.3))
    # 01 — женщина во главе России
    k1 = C.seg(t, c_zhen, c_zhen + 0.5)
    lays.append(silhouette(k1, cols[0], H * 0.60, 420))
    lays.append(label("КТО ТА ЖЕНЩИНА", C.seg(t, c_zhen + 0.2, c_zhen + 0.6), H * 0.86, 30, C.WHITE, x=cols[0], anchor="ms", track=0.3))
    lays.append(label("ВО ГЛАВЕ РОССИИ · ПО СЛОВАМ КАЖЕТТЫ", C.seg(t, c_glave, c_glave + 0.4), H * 0.86 + 40, 22, C.GREY, x=cols[0], anchor="ms", track=0.3))
    # 02 — северная газета, 2013
    k2 = C.seg(t, c_gaz, c_gaz + 0.5)
    if k2 > 0:
        card = paper_card("gaz", 420, 520, ["СЕВЕРНАЯ ГАЗЕТА", "страница тринадцать"], big="2013" if t >= c_2013 else "20??", seed=4)
        kk = C.out_cubic(k2)
        lays.append(V.card_layer(card, cols[1], H * 0.60 + 50 * (1 - kk), scale=0.85 + 0.15 * kk, tilt=-0.4, rot=2.0, a=min(1.0, k2 * 2)))
    lays.append(label("ЧТО НАПЕЧАТАЛА ГАЗЕТА", C.seg(t, c_gaz + 0.3, c_gaz + 0.7), H * 0.86, 30, C.WHITE, x=cols[1], anchor="ms", track=0.3))
    lays.append(label("НОЯБРЬ 2013 · ЗА НЕСКОЛЬКО МЕСЯЦЕВ ДО 2014", C.seg(t, c_2013, c_2013 + 0.4), H * 0.86 + 40, 22, C.GREY, x=cols[1], anchor="ms", track=0.3))
    # 03 — тридцать шесть месяцев
    k3 = C.seg(t, c_36, c_mes + 0.3)
    if k3 > 0:
        lays.append(C.big_number("36 МЕСЯЦЕВ", None, None, k3, cx=cols[2], cy=H * 0.58, px=150, count_from=0))
    lays.append(label("ЧТО ЗНАЧАТ ЭТИ СЛОВА", C.seg(t, c_mes, c_mes + 0.4), H * 0.86, 30, C.WHITE, x=cols[2], anchor="ms", track=0.3))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_zhen, c_gaz, c_36):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.35)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 10 · в финале — дата, которую не назвал ни один шаман ═════════════════════════
# фраза переозвучена 09.12 (его выбор, вариант 2) и вклеена в слот 66,03–72,45 (splice.py); реплики — по vstavka10.srt
@scene("10")
def s10(t, dur):
    c_final = rel("10", 66.03 + 0.12)
    c_data = rel("10", 66.03 + 1.12)
    c_kot = rel("10", 66.03 + 1.81)
    c_kal = rel("10", 66.03 + 4.60)
    c_end = rel("10", 66.03 + 5.60)
    img = foto_bg("moscow_a", t, dur, dark=0.55, zoom=0.12, cx=0.5, cy=0.5, bw=0.5)
    kd = C.seg(t, c_end + 0.2, dur)
    img = C.fade(img, 1 - 0.4 * kd)
    lays = [label("А В ФИНАЛЕ", C.seg(t, c_final, c_final + 0.4), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, c_final, c_final + 0.4), SAFE_X, SAFE_X + 90, 168, 3),
            word("ДАТА", C.seg(t, c_data, c_data + 0.4), H * 0.46, 170, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=34)]
    kc = C.seg(t, c_data + 0.1, c_data + 0.6)
    if kc > 0:
        card = paper_card("kal", 440, 520, ["КАЛЕНДАРЬ"], big="??", seed=6)
        kk = C.out_cubic(kc)
        lays.append(V.card_layer(card, W * 0.74, H * 0.50 + 60 * (1 - kk), scale=0.85 + 0.15 * kk, tilt=0.4, rot=-3.0, a=min(1.0, kc * 2)))
    lays.append(label("КОТОРУЮ НЕ НАЗВАЛ НИ ОДИН ШАМАН", C.seg(t, c_kot, c_kot + 0.5), H * 0.46 + 70, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3))
    kk2 = C.seg(t, c_kal, c_kal + 0.45)
    lays.append(word("КАЛЕНДАРЬ КРЕМЛЯ", kk2, H * 0.46 + 190, 96, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=26, maxw=W * 0.55))
    lays.append(red_line(C.seg(t, c_kal + 0.3, c_kal + 0.9), SAFE_X, SAFE_X + 520, H * 0.46 + 220, 5))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_data, c_kal):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.35)
    return C.finish(out, t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 11 · правило одно: СКАЗАЛ САМ · ТИТРЫ · ПЕРЕСКАЗ ═════════════════════════
@scene("11")
def s11(t, dur):
    c_pravilo = rel("11", 72.56)
    c_ekran = rel("11", 73.9)
    c_sam = rel("11", 74.9)
    c_titry = rel("11", 76.3)
    c_per = rel("11", 77.4)
    c_tri = rel("11", 78.64)
    img = foto_bg("chita_a", t, dur, dark=0.5, zoom=0.08, cx=0.5, cy=0.45, bw=0.4)
    lays = [label("ПРАВИЛО ФИЛЬМА · МЕТКИ НА ЭКРАНЕ", C.seg(t, 0.05, 0.45), 150, 36, C.GREY, x=SAFE_X, anchor="ls", track=0.35),
            red_line(C.seg(t, 0.05, 0.45), SAFE_X, SAFE_X + 90, 168, 3),
            word("ПРАВИЛО ОДНО", C.seg(t, 0.1, 0.5), H * 0.32, 110, "head", C.WHITE, 0.08, x=SAFE_X, anchor="ls", rise=28),
            label("И ОНО БУДЕТ НА ЭКРАНЕ", C.seg(t, c_ekran, c_ekran + 0.4), H * 0.32 + 52, 32, C.WHITE, x=SAFE_X, anchor="ls", track=0.35)]
    cols = [W * 0.19, W * 0.5, W * 0.81]
    for i, (kind, c) in enumerate((("sam", c_sam), ("titry", c_titry), ("pereskaz", c_per))):
        k = C.seg(t, c, c + 0.5)
        lays.append(badge(kind, k, cols[i], H * 0.58, px=40))
    subs = ["его собственный голос или текст", "наложил тот, кто монтировал", "передал кто-то другой"]
    for i, (c, s) in enumerate(zip((c_sam, c_titry, c_per), subs)):
        lays.append(label(s.upper(), C.seg(t, c + 0.4, c + 0.8), H * 0.58 + 90, 22, C.GREY, x=cols[i], anchor="ms", track=0.3))
    kt = C.seg(t, c_tri, c_tri + 0.5)
    lays.append(word("ТРИ РАЗНЫЕ ВЕЩИ", kt, H * 0.90, 96, "head", C.WHITE, 0.1, rise=30))
    lays.append(red_line(C.seg(t, c_tri + 0.3, c_tri + 0.9), W * 0.12, W * 0.88, H * 0.58 + 130, 4))
    out = C.over(img, *lays).convert("RGB")
    for c in (c_sam, c_titry, c_per):
        if c <= t < c + 0.08:
            out = flash(out, t - c, 0.08, 0.3)
    return C.finish(out, t, dur, fi=0.0, fo=1.0, grain_k=0.03, vig=0.3)


# второй кусок (блоки 1–2) — сцены 12–39
import scenes2 as _s2  # noqa: E402
SCENES.update(_s2.SCENES)
# третий кусок (блок 3) — сцены 40–64
import scenes3 as _s3  # noqa: E402
SCENES.update(_s3.SCENES)
# четвёртый кусок (блок 4) — сцены 65–84
import scenes4 as _s4  # noqa: E402
SCENES.update(_s4.SCENES)
# пятый кусок (блок 5) — сцены 85–102
import scenes5 as _s5  # noqa: E402
SCENES.update(_s5.SCENES)
# блок 6 — сцены 103–113
import scenes6 as _s6  # noqa: E402
SCENES.update(_s6.SCENES)
# блок 7 — сцены 114–130
import scenes7 as _s7  # noqa: E402
SCENES.update(_s7.SCENES)
# блоки 8 и 9 — сцены 131–150
import scenes8 as _s8  # noqa: E402
SCENES.update(_s8.SCENES)
import scenes9 as _s9  # noqa: E402
SCENES.update(_s9.SCENES)
# блоки 10 и 11 — сцены 151–170
import scenes10 as _s10  # noqa: E402
SCENES.update(_s10.SCENES)
import scenes11 as _s11  # noqa: E402
SCENES.update(_s11.SCENES)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Предметы фильма «Эдгар Кейси 2027»: страница стенограммы чтения (машинопись по подлинному тексту базы A.R.E.),
стена карточек (D6), голос Кейси кривой звука (окно оригинала), счётчик чтений, титр.

Всё нарисованное — явная графика по подлинному тексту: страница набирается моноширинным шрифтом из слов чтения,
подпись честная («чтение 3976-29 · 22 июня 1944 · текст по базе A.R.E.»). Чужой материал на экране без подписи не идёт.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line

HERE = os.path.dirname(os.path.abspath(__file__))

# ─────────────────────────── подлинные тексты чтений (сверены 04.12, CHECK_text_v1.md) ───────────────────────────
R29_HEAD = ["READING 3976-29",
            "",
            "This Psychic Reading given by Edgar Cayce at the office of",
            "the Association, Arctic Crescent, Virginia Beach, Va., this",
            "22nd day of June, 1944, before the Thirteenth Annual Congress",
            "of the Association, in accordance with request made by those",
            "present.",
            "",
            "Present: Edgar Cayce; Gertrude Cayce, Conductor; Gladys Davis and",
            "Mildred Tansey, Stenos.",
            "",
            "Time: 3:30 P. M."]
R29_RUSSIA = ["What then of nations?  In Russia there comes the hope of the",
              "world, not as that sometimes termed of the Communistic, of the",
              "Bolshevistic; no.  But freedom, freedom! that each man",
              "will live for his fellow man!  The principle has been born.",
              "It will take years for it to be crystallized, but out of",
              "Russia comes again the hope of the world.  Guided by what?",
              "That friendship with the nation that hath even set on its",
              "present monetary unit \"In God We Trust.\""]
R29_SINS = ["...America may boast, but rather is that principle being",
            "forgotten when such is the case, and that is the sin of America.",
            "",
            "So in England, from whence have come the ideas - not ideals",
            "- ideas of being just a little bit better than the other",
            "fellow. ... That has been, that is, the sin of England.",
            "",
            "As in France, to which this principle first appealed,",
            "to which then came that which was the gratifying of the",
            "desires of the body - that is the sin of France.",
            "",
            "The sin of China?  Yea, there is the quietude that will not",
            "be turned aside, saving itself by the slow growth."]
R29_Q = ["GC: It has been indicated through this channel that much",
         "might be given regarding what the vibrations of nations,",
         "as individuals, might mean.  You will give such information",
         "concerning these vibrations and their relations to the spirit",
         "of the various nations, particularly in connection with the",
         "seven sins and twelve virtues in the human family, which will",
         "be helpful to us as an organization and as individuals in our",
         "attempt to be channels of blessing to our fellow men."]
PAGE1 = R29_HEAD + ["", "TEXT", ""] + R29_Q          # шапка 0–11, TEXT 13, вопрос Гертруды с 15
PAGE_R = ["", "", ""] + R29_RUSSIA                   # строки о России с 3 (3 … 10)
PAGE_S = ["", ""] + R29_SINS                         # грехи народов с 2: Америка 3 · Англия 7 · Франция 11 · Китай 13
CAP_R29 = ("чтение 3976-29", "22 июня 1944", "текст по базе A.R.E. · набор наш")
TITLE_1 = "БУДУЩЕЕ ПУТИНА И РОССИИ 2027"
TITLE_2 = "что сказал «спящий пророк» Эдгар Кейси"

# ─────────────────────────── страница стенограммы: машинопись ───────────────────────────
_pg = {}
PAGE_W, PAGE_H = 1240, 1600          # лист в px (пропорция письма 8,5×11)
MONO_PX = 26
LINE_H = 40


def page(lines, size=(PAGE_W, PAGE_H), top=120, left=110, px=MONO_PX, lh=LINE_H, seed=4, key=None):
    """лист бумаги с машинописью; возвращает (RGB-картинка, список рамок строк (x0,y0,x1,y1) в px листа)"""
    k = key or (tuple(lines), size, top, left, px, lh)
    if k in _pg:
        return _pg[k]
    w, h = size
    im = C.paper(w, h, seed=seed, tone=(214, 205, 186), dark=0.0)
    d = ImageDraw.Draw(im)
    f = C.font("mono", px)
    boxes = []
    y = top
    rng = np.random.default_rng(seed)
    for ln in lines:
        if ln:
            # лёгкий «машинописный» разброс: ±1 px по строке, чуть разная плотность чернил
            dy = int(rng.integers(-1, 2))
            ink = tuple(int(v + rng.integers(-6, 7)) for v in (36, 33, 31))
            d.text((left, y + dy), ln, font=f, fill=ink)
            tw = d.textlength(ln, font=f)
            boxes.append((left, y, left + tw, y + px * 1.25))
        else:
            boxes.append(None)
        y += lh
    # лёгкая неровность оттиска: размытие + шум
    arr = np.asarray(im, np.float32)
    n = np.asarray(C.noise(w, h, seed + 11, 2.0), np.float32)[:, :, None] / 255.0
    arr = arr * (0.94 + 0.08 * n)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    _pg[k] = (im, boxes)
    return _pg[k]


def _sub_box(lines, li, substr):
    """рамка подстроки substr в строке li (px листа) — моноширинный набор, ширина по шрифту"""
    ln = lines[li]
    i = ln.find(substr)
    if i < 0:
        i, substr = 0, ln
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    f = C.font("mono", MONO_PX)
    x0 = 110 + d.textlength(ln[:i], font=f)
    x1 = x0 + d.textlength(substr, font=f)
    y0 = 120 + li * LINE_H
    return (x0, y0, x1, y0 + MONO_PX * 1.25)


def page_view(lines, cy, scale, marks=(), focus=None, t=0.0, light=1.0, drift=(0.0, 0.0), key=None):
    """лист на тёмном фоне: показан участок вокруг строки cy (индекс, можно дробный), масштаб scale (px кадра на px листа);
    marks — [(строка, подстрока, k)] красное подчёркивание подстроки, растёт по k; focus — (строка, подстрока) — центр
    по горизонтали на ней (иначе середина листа); drift — медленный сдвиг камеры в px листа. Возвращает RGB-кадр."""
    im, boxes = page(lines, key=key)
    pw, ph = im.size
    vw, vh = W / scale, H / scale
    yc = 120 + cy * LINE_H + MONO_PX * 0.6 + drift[1]
    xc = pw / 2 + drift[0]
    if focus:
        b = _sub_box(lines, *focus)
        xc = (b[0] + b[2]) / 2 + drift[0]
    x0 = min(max(0, xc - vw / 2), max(0, pw - vw))
    y0 = min(max(0, yc - vh / 2), max(0, ph - vh))
    crop = im.crop((int(x0), int(y0), int(x0 + vw) + 1, int(y0 + vh) + 1)).resize((W, H), Image.LANCZOS)
    arr = np.asarray(crop, np.float32) * (0.95 * light)
    arr[:, :, 2] *= 0.93
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    out = C.vignette(out, 0.4)
    lays = []
    for li, sub, k in marks:
        if k <= 0:
            continue
        b = _sub_box(lines, li, sub)
        fx0, fx1 = (b[0] - x0) * scale, (b[2] - x0) * scale
        fy = (b[3] - y0) * scale - 2
        lays.append(red_line(k, fx0 - 6, fx1 + 6, fy, max(3, int(scale * 3.2)), a=235))
    return C.over(out, *lays).convert("RGB")


def page_card_img(lines, size=(620, 800), key=None):
    """карточка-уменьшение листа для стены (RGB)"""
    im, _ = page(lines, key=key)
    return im.resize(size, Image.LANCZOS)


# ─────────────────────────── стена карточек (D6) ───────────────────────────
_wall = {}


def wall(seed=3):
    """тёмная стена: графит с лёгкой фактурой и пятном света сверху"""
    if seed in _wall:
        return _wall[seed]
    im = C.paper(W, H, seed=seed, tone=(28, 28, 32), dark=0.0)
    arr = np.asarray(im, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = np.exp(-(((xx - W * 0.5) / (W * 0.62)) ** 2 + ((yy - H * 0.25) / (H * 0.9)) ** 2))
    arr = arr * (0.55 + 0.75 * light[:, :, None])
    _wall[seed] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    return _wall[seed]


# пять карточек: центры и наклоны (стена А1–А8; №1 слева сверху, дальше по часовой)
CARDS = {1: (430, 400, -2.5), 2: (960, 380, 1.8), 3: (1490, 410, -1.2), 4: (640, 790, 2.2), 5: (1280, 800, -1.9)}
CARD_SIZE = (400, 500)


def pin(d, x, y, a=255):
    s = SS
    d.ellipse([(x - 9) * s, (y - 9) * s, (x + 9) * s, (y + 9) * s], fill=(190, 40, 36, a))
    d.ellipse([(x - 4) * s, (y - 6) * s, (x + 1) * s, (y - 1) * s], fill=(255, 200, 200, int(a * 0.8)))


def card_on_wall(img, n, k, card_img=None, label_text=None, label_k=None, a=1.0):
    """карточка №n ложится на стену: падает сверху с поворотом, встаёт, кнопка"""
    if k <= 0:
        return img
    cx, cy, rot = CARDS[n]
    kk = C.out_cubic(k)
    w, h = CARD_SIZE
    card = card_img if card_img is not None else Image.new("RGB", (w, h), (214, 205, 186))
    card = card.resize((w, h), Image.LANCZOS)
    lay = V.card_layer(card, cx, cy - (1 - kk) * 120, scale=1.0 + 0.12 * (1 - kk), rot=rot + (1 - kk) * 9.0, a=C.clamp(k * 2) * a)
    out = C.over(img, lay)
    if k >= 0.85:
        pl = C.layer()
        pin(ImageDraw.Draw(pl), cx + int(math.sin(math.radians(rot)) * h / 2 * 0), cy - h / 2 + 14, int(255 * C.clamp((k - 0.85) / 0.15) * a))
        out = C.over(out, C.done(pl))
    if label_text and (label_k or 0) > 0:
        out = C.over(out, label(label_text, label_k, cy + h / 2 + 46, 26, C.GREY_L, x=cx, track=0.3))
    return out.convert("RGB")


def empty_slots(img, ks, a=0.9):
    """контуры пустых мест под карточки (пунктир) — «соберём всё»"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    w, h = CARD_SIZE
    for n, k in ks.items():
        if k <= 0:
            continue
        cx, cy, _ = CARDS[n]
        al = int(255 * a * C.clamp(k))
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        per = 2 * (w + h)
        left = per * C.out_cubic(k)
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        for i in range(4):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            L = abs(bx - ax) + abs(by - ay)
            if left <= 0:
                break
            f = min(1.0, left / L)
            ex, ey = ax + (bx - ax) * f, ay + (by - ay) * f
            # пунктир
            segs = int(L * f / 18)
            for j in range(segs):
                ta, tb = j / max(1, segs) * f, (j + 0.55) / max(1, segs) * f
                d.line([((ax + (bx - ax) * ta) * s, (ay + (by - ay) * ta) * s), ((ax + (bx - ax) * tb) * s, (ay + (by - ay) * tb) * s)],
                       fill=(182, 182, 188, al), width=3 * s)
            left -= L
        f2 = C.font("head_l", 34 * s)
        d.text((cx * s, cy * s), "№%d" % n, font=f2, fill=(160, 160, 166, int(al * 0.9)), anchor="mm")
    return C.over(img, C.done(lay)).convert("RGB")


# ─────────────────────────── голос Кейси: кривая звука (окно оригинала) ───────────────────────────
CAYCE = "audio/cayce_442-2.m4a"       # A.R.E. 2008 (YouTube oeQ6qcZVs5E), фонограф 1934, чтение 442-2
HOOK_AT = 79.0                         # 01:19 — три секунды для хука (самый разборчивый участок записи)
VOICE_AT = 89.0                        # 01:29–01:45 — кусок для блока «Кто он»


def krivaya(tt, at, dur, y=H * 0.5, h=150, x0=SAFE_X + 40, x1=W - SAFE_X - 40, window=5.0, color=C.WHITE):
    env = V.envelope(CAYCE, at, dur)
    return V.oscillo([(env, 0.0, color)], tt, y, h, x0, x1, window=window)


# ─────────────────────────── счётчик чтений ───────────────────────────
def schet(value, k, label_top=None, label_bottom=None, cx=W / 2, cy=H / 2, px=240, color=C.WHITE, count_from=0):
    """число добегает (14 307), подпись сверху/снизу"""
    if k <= 0:
        return None
    s = C.layer()
    d = ImageDraw.Draw(s)
    kk = C.out_expo(C.clamp(k))
    cur = int(round(C.lerp(count_from, value, kk)))
    shown = "{:,}".format(cur).replace(",", " ")
    a = int(255 * C.clamp(k * 3))
    f = C.font("head", px * SS)
    C.tracked(d, cx * SS, (cy + px * 0.36) * SS, shown, f, color + (a,), 0.03, "ms")
    if label_top:
        C.tracked(d, cx * SS, (cy - px * 0.6) * SS, label_top.upper(), C.font("head_l", int(px * 0.16) * SS), C.GREY_L + (a,), 0.38, "ms")
    if label_bottom:
        C.tracked(d, cx * SS, (cy + px * 0.78) * SS, label_bottom.upper(), C.font("head_l", int(px * 0.14) * SS), C.GREY_L + (a,), 0.38, "ms")
    return C.done(s)


# ─────────────────────────── монета (явная плоская графика, не фото) ───────────────────────────
def coin(k, t, cx=W / 2, cy=H * 0.5, r=330):
    """круг монеты и надпись дугой IN GOD WE TRUST — честная графика, не снимок"""
    if k <= 0:
        return None
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    kk = C.out_cubic(k)
    a = int(255 * C.clamp(k * 2))
    rr = r * (0.9 + 0.1 * kk)
    for i, (dr_, col, wd) in enumerate([(0, (200, 190, 160), 6), (-26, (160, 150, 124), 2)]):
        d.ellipse([(cx - rr - dr_) * s, (cy - rr - dr_) * s, (cx + rr + dr_) * s, (cy + rr + dr_) * s], outline=col + (a,), width=wd * s)
    # надпись дугой сверху
    text = "IN GOD WE TRUST"
    f = C.font("serif_b", 64 * s)
    n = len(text)
    span = math.radians(118)
    for i, ch in enumerate(text):
        ang = -math.pi / 2 - span / 2 + span * (i / (n - 1))
        px_, py_ = cx + (rr - 70) * math.cos(ang), cy + (rr - 70) * math.sin(ang)
        g = Image.new("RGBA", (120 * s, 120 * s), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((60 * s, 60 * s), ch, font=f, fill=(228, 220, 196, a), anchor="mm")
        g = g.rotate(-math.degrees(ang) - 90, Image.BICUBIC)
        lay.alpha_composite(g, (int(px_ * s - 60 * s), int(py_ * s - 60 * s)))
    out = C.done(lay)
    return out


# ─────────────────────────── ЭКРАН-КОНТЕЙНЕР (косая рамка из «Животных», доведённая) ───────────────────────────
# Плоскость 16:9 стоит в тёмном пространстве под углом к камере: тонкая светлая кромка, плашка названия над верхним
# ребром, отражение в полу, камера подлетает (yaw и дистанция меняются по времени). Всё — проекция честной перспективы.
def _coeffs(dst, src):
    """коэффициенты PIL PERSPECTIVE: 4 точки назначения ← 4 точки исходника"""
    A = []
    for (X, Y), (x, y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y])
        A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y])
    B = np.array([v for p in dst for v in p], np.float64)
    return np.linalg.solve(np.array(A, np.float64), B).tolist()


def _project(pts3, yaw, pitch, dist, f, cx, cy, S):
    """точки (x, y, z) в плоскости панели → px кадра; yaw — поворот вокруг вертикали, pitch — наклон, dist — удаление"""
    cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    out = []
    for x, y, z in pts3:
        x1, z1 = x * cy_ - z * sy_, x * sy_ + z * cy_
        y2, z2 = y * cp - z1 * sp, y * sp + z1 * cp
        d = dist + z2
        out.append((cx + f * x1 / d * S, cy - f * y2 / d * S))
    return out


def panel3d(img, t, yaw=18.0, pitch=4.0, dist=2.35, cx=W / 2, cy=H * 0.5, title=None, sub=None, a=1.0,
            reflect=0.22, rim=1.0, w=1.6, h=0.9, floor_y=-0.56):
    """img — картинка панели (любого размера, кладётся как 16:9). Возвращает RGBA-слой: панель, кромка, плашка, отражение."""
    f, S = 1.9, 1120.0
    cw, ch = img.size
    P = lambda pts: _project(pts, yaw, pitch, dist, f, cx, cy, S)
    quad = P([(-w / 2, h / 2, 0), (w / 2, h / 2, 0), (w / 2, -h / 2, 0), (-w / 2, -h / 2, 0)])
    lay = C.layer()
    src = [(0, 0), (cw, 0), (cw, ch), (0, ch)]
    # отражение в полу: панель зеркально под плоскостью пола, гаснет книзу
    if reflect > 0:
        yr = 2 * floor_y
        rq = P([(-w / 2, yr - h / 2, 0), (w / 2, yr - h / 2, 0), (w / 2, yr + h / 2, 0), (-w / 2, yr + h / 2, 0)])
        refl = img.convert("RGBA").transpose(Image.FLIP_TOP_BOTTOM)
        rl = refl.transform((W, H), Image.PERSPECTIVE, _coeffs(rq, src), Image.BILINEAR)
        ys = np.linspace(0, 1, H, dtype=np.float32)
        top = min(p[1] for p in rq)
        bot = max(p[1] for p in rq)
        grad = np.clip(1 - (np.arange(H) - top) / max(1, bot - top), 0, 1) ** 1.6
        al = np.asarray(rl.getchannel("A"), np.float32) * grad[:, None] * reflect * a
        rl.putalpha(Image.fromarray(np.clip(al, 0, 255).astype(np.uint8), "L"))
        rl = rl.filter(ImageFilter.GaussianBlur(2.5))
        lay.alpha_composite(rl)
    # сама панель
    pan = img.convert("RGBA").transform((W, H), Image.PERSPECTIVE, _coeffs(quad, src), Image.BICUBIC)
    if a < 1:
        pan = C.alpha(pan, a)
    lay.alpha_composite(pan)
    # кромка: мягкое свечение + тонкая линия цвета бумаги
    if rim > 0:
        s = SS
        g = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        qq = [(x * s, y * s) for x, y in quad]
        dg.polygon(qq, outline=(226, 214, 186, int(150 * a * rim)), width=6 * s)
        g = g.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7))
        lay.alpha_composite(g)
        ln = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0))
        ImageDraw.Draw(ln).polygon(qq, outline=(236, 228, 206, int(235 * a * rim)), width=2 * s)
        lay.alpha_composite(ln.resize((W, H), Image.LANCZOS))
    # плашка названия над верхним ребром, в той же плоскости
    if title:
        ph = 0.11
        pq = P([(-w / 2, h / 2 + 0.025 + ph, 0), (w / 2 * 0.62, h / 2 + 0.025 + ph, 0), (w / 2 * 0.62, h / 2 + 0.025, 0), (-w / 2, h / 2 + 0.025, 0)])
        pw_, ph_ = 1200, 110
        plate = Image.new("RGBA", (pw_, ph_), (14, 14, 17, 236))
        dp = ImageDraw.Draw(plate)
        dp.rectangle([0, ph_ - 4, pw_, ph_], fill=(204, 34, 30, 255))
        fnt = C.font("head", 50)
        dp.text((36, ph_ * 0.5 - (8 if sub else 0)), title.upper(), font=fnt, fill=(240, 238, 234, 255), anchor="lm")
        if sub:
            dp.text((36 + dp.textlength(title.upper(), font=fnt) + 30, ph_ * 0.5 - 8), sub.upper(), font=C.font("head_l", 30), fill=(206, 206, 210, 255), anchor="lm")
        pl = plate.transform((W, H), Image.PERSPECTIVE, _coeffs(pq, [(0, 0), (pw_, 0), (pw_, ph_), (0, ph_)]), Image.BICUBIC)
        lay.alpha_composite(C.alpha(pl, a) if a < 1 else pl)
    return lay


def space_bg(t, d, seed=5):
    """тёмное пространство под контейнер: графит, пятно света сверху, мягкий пол"""
    key = ("space", seed)
    if key not in _wall:
        im = C.paper(W, H, seed=seed, tone=(16, 16, 20), dark=0.0)
        arr = np.asarray(im, np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        top = np.exp(-(((xx - W * 0.5) / (W * 0.55)) ** 2 + ((yy - H * 0.1) / (H * 0.7)) ** 2))
        floor = np.clip((yy - H * 0.62) / (H * 0.38), 0, 1) ** 1.5 * np.exp(-((xx - W * 0.5) / (W * 0.45)) ** 2)
        arr = arr * (0.5 + 0.9 * top[:, :, None]) + 26.0 * floor[:, :, None]
        _wall[key] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    return C.kb(_wall[key], t / max(d, 0.1), 0.02, 0.5, 0.5)


def page_flat(lines, cy, scale, marks=(), drift=(0.0, 0.0), key=None, size=(1600, 900)):
    """картинка страницы для контейнера (без виньетки кадра): участок листа размером size"""
    im, boxes = page(lines, key=key)
    pw, ph = im.size
    vw, vh = size[0] / scale, size[1] / scale
    yc = 120 + cy * LINE_H + MONO_PX * 0.6 + drift[1]
    xc = pw / 2 + drift[0]
    x0 = min(max(0, xc - vw / 2), max(0, pw - vw))
    y0 = min(max(0, yc - vh / 2), max(0, ph - vh))
    crop = im.crop((int(x0), int(y0), int(x0 + vw) + 1, int(y0 + vh) + 1)).resize(size, Image.LANCZOS)
    arr = np.asarray(crop, np.float32) * 0.97
    arr[:, :, 2] *= 0.93
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(out)
    for li, sub, k in marks:
        if k <= 0:
            continue
        b = _sub_box(lines, li, sub)
        fx0, fx1 = (b[0] - x0) * scale, (b[2] - x0) * scale
        fy = (b[3] - y0) * scale - 2
        d.rectangle([fx0 - 6, fy, fx0 - 6 + (fx1 - fx0 + 12) * C.out_cubic(k), fy + max(3, int(scale * 3.2))], fill=(204, 34, 30, 235))
    return out


def page_panel(lines, cy, scale, t, d, marks=(), key=None, title="чтение 3976-29", sub="22 июня 1944",
               fly=(26.0, 2.9, 9.0, 2.25), k_in=1.0, drift=(0.0, 0.0), size=(1600, 900)):
    """страница в контейнере с подлётом камеры: fly=(yaw0, dist0, yaw1, dist1) за время d; k_in — появление"""
    pg = page_flat(lines, cy, scale, marks, drift=drift, key=key, size=size)
    u = C.smoother(C.clamp(t / max(d, 0.1)))
    yaw = C.lerp(fly[0], fly[2], u)
    dist = C.lerp(fly[1], fly[3], u)
    img = space_bg(t, d)
    lay = panel3d(pg, t, yaw=yaw, pitch=3.0, dist=dist, title=title, sub=sub, a=C.clamp(k_in))
    return C.over(img, lay).convert("RGB")

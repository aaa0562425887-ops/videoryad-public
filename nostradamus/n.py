#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Предметы фильма «Будущее Путина и России 2027. Все версии предсказаний Нострадамуса».

Строй фильма: настоящие сканы изданий (1557 Утрехт, 1568 Rigaud, 1668 Амстердам) в объёмном экране-контейнере;
портреты-отпечатки по фамилиям; карты с кольцом по каждому месту; метка версии плашкой поверх картинки
(В ТЕКСТЕ · ТОЛКОВАНИЕ · СЛУХ · КОНТЕКСТ); стена карточек из настоящих материалов. Палитра движка:
графит · бумага · белый, красный — линия и числа; метки — свой цвет у каждой (единственное исключение палитры).
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import k
import karta as K
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, fit_px

HERE = os.path.dirname(os.path.abspath(__file__))
_c = {}

# ─────────────────────────── сканы: файл, рамки строк в пикселях скана ───────────────────────────
# 1557_p85.jpg — Утрехт 1557, Центурия V, печатная стр. 85 (1276×1984). Рамки сняты по сетке 05.12.2026.
P85 = "1557_p85.jpg"
P29 = "1555_p29_i52.jpg"
PIS1 = "1568_pis1.jpg"
PIS2 = "1568_pis2.jpg"
P41 = "1557_p41.jpg"
P15 = "1568_p15_viii77.jpg"
P59 = "1557_p59.jpg"
P71 = "1568_p71.jpg"
P96 = "1557_p96.jpg"
P13 = "1568_p13_viii28.jpg"
BOX = {
    "v26_head": (420, 805, 600, 848),
    "v26_1": (98, 862, 842, 908),      # La gent esclaue par vn heur martial,
    "v26_1a": (98, 862, 432, 908),     # La gent esclaue
    "v26_2": (98, 915, 832, 962),      # Viendra en hault degré tant esleuee:
    "v26_3": (95, 968, 905, 1014),     # Changeront prince, nai▪re vn prouincial,
    "v26_3a": (95, 968, 440, 1014),    # Changeront prince
    "blot": (443, 966, 588, 1016),     # nai▪re (клякса)
    "prouincial": (596, 968, 905, 1014),  # vn prouincial
    "v26_4": (95, 1020, 832, 1070),    # Passer la mer copie aux monts leuee.
    "v27_head": (420, 1088, 630, 1128),
    "v27_1": (95, 1132, 978, 1180),    # Par feu & armes non loing de la marnegro,
    "marnegro": (512, 1132, 948, 1180),  # non loing de la marnegro
    "v27_2": (95, 1187, 848, 1234),    # Viendra de Perse occuper Trebisonde:
    "perse": (298, 1187, 398, 1234),
    "trebisonde": (606, 1187, 848, 1234),
    "v27_3": (95, 1242, 902, 1290),
    "v27_4": (95, 1297, 850, 1345),
    # 1555_p29_i52.jpg — Альби 1555 (первое издание), Центурия I, катрен LII (2480×3509), рамки по сетке 07.12
    "i52_1": (640, 2663, 1900, 2735),     # Les deux malins de Scorpion conioints,
    "i52_scorp": (1146, 2663, 1456, 2735),
    "i52_2": (640, 2745, 1950, 2824),     # Le grand seigneur meurtri dedans sa salle:
    "i52_seign": (702, 2745, 1073, 2824),
    "i52_3": (640, 2838, 1890, 2914),     # Peste à l'eglise par le nouueau roy ioint,
    "i52_roy": (1280, 2838, 1610, 2914),
    "i52_4": (640, 2927, 1670, 3003),     # L'Europe basse & Septentrionale
    # 1568_pis1.jpg — Лион 1568, письмо Генриху II, стр. с «Roys d'Aquilon» (2475×3500)
    "pis1_orient": (463, 963, 1997, 1030),   # …qui seront maritimes & orientaux
    "pis1_forces": (463, 1406, 1997, 1474),  # par moyen des forces des Roys d'Aquilon, &
    "pis1_aquilon": (1565, 1406, 1935, 1474),
    "pis1_seign": (463, 2079, 1997, 2147),   # Seigneurs deux en nombre, d'Aquilon victorieux,
    "pis1_sur": (463, 2162, 1997, 2230),     # sur les orientaux …
    # 1568_pis2.jpg — следующая страница письма: «tiers Roy Aquilonaire»
    "pis2_1": (412, 968, 1977, 1040),     # …lors le tiers Roy Aquilonaire entendant la plain-
    "pis2_tiers": (640, 968, 1300, 1040),
    "pis2_2": (412, 1050, 1977, 1122),    # te du peuple de son principal tiltre dressera si
    "pis2_3": (412, 1139, 1977, 1211),    # grande armee & passera par les destroitz …
    # 1557_p41.jpg — Утрехт 1557, Центурия II, стр. 41, катрен LXVIII (1214×1979)
    "ii68_head": (409, 396, 620, 433),
    "ii68_1": (72, 442, 818, 491),        # De l'aquilon les effors seront grands,
    "ii68_aq": (72, 442, 330, 491),
    "ii68_2": (72, 499, 739, 547),        # Sus l'Ocean sera la porte ouuerte:
    "ii68_3": (72, 554, 739, 603),        # Le regne en lisle sera reintegrand,
    "ii68_4": (72, 609, 910, 660),        # Tremblera Londres par voile descouuerte.
    "ii68_londres": (230, 609, 470, 660),
    # 1568_p15_viii77.jpg — Лион 1568, Центурия VIII, стр. 38, катрен LXXVII (2471×3500)
    "viii77_head": (1009, 998, 1400, 1040),
    "viii77_1": (504, 1071, 1730, 1143),     # L'antechrist trois bien tost annichilez,
    "viii77_ante": (504, 1071, 926, 1143),
    "viii77_2": (504, 1153, 1730, 1225),     # Vingt & sept ans sang durera la guerre,
    "viii77_27": (504, 1153, 968, 1225),
    "viii77_3": (504, 1235, 1730, 1307),     # Les heretiques mortz, captifs, exilez,
    "viii77_4": (504, 1318, 1730, 1390),
    # 1557_p59.jpg — Утрехт 1557, Центурия III, стр. 59, катрен LXXVII (1231×1971): «L'an mil sept cens vingt & sept en Octobre»
    "iii77_head": (368, 1143, 585, 1176),
    "iii77_1": (79, 1183, 972, 1229),
    "iii77_2": (79, 1235, 972, 1284),
    "iii77_1727": (131, 1235, 683, 1284),
    # 1568_p71.jpg — Лион 1568, Центурия X, стр. 71, катрен LXXII (2480×3500)
    "x72_head": (1081, 2203, 1369, 2245),
    "x72_1": (576, 2255, 1915, 2327),        # L'an mil neuf cens nonante neuf sept mois
    "x72_1999": (782, 2255, 1606, 2327),
    "x72_sept": (1627, 2255, 1915, 2327),
    "x72_2": (576, 2337, 1915, 2413),        # Du ciel viendra vn grand Roy deffraieur
    "x72_3": (576, 2425, 1915, 2497),
    "x72_4": (576, 2508, 1915, 2584),
    # 1557_p96.jpg — Утрехт 1557, Центурия V, стр. 96, катрен XCVI «la rose» (1282×1998)
    "v96_head": (453, 1338, 639, 1378),
    "v96_1": (153, 1392, 985, 1438),        # Sur le millieu du grand monde la rose,
    "v96_rose": (852, 1392, 985, 1438),
    "v96_2": (153, 1449, 985, 1494),
    "v96_3": (153, 1505, 985, 1549),
    "v96_4": (153, 1558, 985, 1605),        # Lors au besoing viendra tard l'attendu.
    # 1568_p13_viii28.jpg — Лион 1568, Центурия VIII, стр. 30, катрен XXVIII «simulachres d'or & d'argent» (2475×3500)
    "viii28_head": (1091, 552, 1441, 607),
    "viii28_1": (618, 628, 1730, 700),      # Simulachres d'or & d'argent enflés,
    "viii28_or": (906, 628, 1524, 700),
    "viii28_enfl": (1524, 628, 1730, 700),
    "viii28_2": (618, 710, 1730, 782),      # Qu'apres le rapt au lac feirent gettez
    "viii28_lac": (1153, 710, 1318, 782),
    "viii28_3": (618, 793, 1730, 865),
    "viii28_4": (618, 875, 1730, 947),
}
# виды (окна скана) для лица контейнера 16:9: (x0, y0, ширина) — высота = ширина·9/16
VIEW = {
    "both": (40, 800, 995),     # обе строфы V.26 и V.27
    "v26": (50, 775, 950),      # V.26 целиком и заголовок V.27
    "v27": (50, 1040, 950),     # V.27 целиком
    "blot": (330, 858, 500),    # клякса крупно
    "v26_3": (60, 900, 900),    # третья строка V.26 ближе
    "v26_1x": (60, 830, 900),   # первая строка V.26 ближе
    "v27_2x": (60, 1150, 900),  # вторая строка V.27 ближе (Perse · Trebisonde)
    "i52": (560, 2560, 1520),   # 1555: катрен LII целиком
    "i52t": (600, 2640, 1400),  # 1555: LII ближе
    "pis1": (430, 1350, 1620),  # письмо, стр. 1: forces des Roys d'Aquilon … orientaux
    "pis1b": (430, 900, 1620),  # письмо, стр. 1: maritimes & orientaux выше
    "pis2": (380, 850, 1620),   # письмо, стр. 2: tiers Roy Aquilonaire
    "ii68": (40, 370, 980),     # 1557 стр. 41: LXVIII целиком
    "ii68t": (40, 400, 900),    # LXVIII ближе
    "viii77": (470, 950, 1500),  # 1568 стр. 38: LXXVII целиком
    "viii77t": (480, 1000, 1400),
    "iii77": (30, 1120, 980),    # 1557 стр. 59: III.LXXVII (1727)
    "x72": (520, 2150, 1500),    # 1568 стр. 71: X.LXXII (1999)
    "x72t": (540, 2200, 1420),
    "v96": (90, 1300, 1000),     # 1557 стр. 96: XCVI целиком
    "v96t": (100, 1330, 920),
    "viii28": (480, 500, 1500),  # 1568 стр. 30: XXVIII целиком
    "viii28t": (500, 540, 1400),
}
FACE = (1600, 900)


def _scan(name):
    key = ("scan", name)
    if key not in _c:
        im = Image.open(C.apath(name)).convert("RGB")
        a = np.asarray(im, np.float32)
        a = a * 0.96                  # бумага под лампой чуть темнее
        a[:, :, 2] *= 0.94
        _c[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    return _c[key]


def view_at(t, keys):
    """окно скана по ключам [(секунда, вид)] с плавным переездом за 0,9 с → (x0, y0, w)"""
    v = list(VIEW[keys[0][1]])
    for i in range(1, len(keys)):
        t0, nm = keys[i]
        u = C.smoother(C.seg(t, t0, t0 + 0.9))
        v = [C.lerp(v[j], VIEW[nm][j], u) for j in range(3)]
    return v


def face(name, vw, marks=(), size=FACE, pulse=None, t=0.0):
    """лицо контейнера: окно скана (x0, y0, w) → картинка size; marks — [(ключ рамки, k)] красное подчёркивание;
    pulse — (ключ рамки, k) пульсирующая рамка вокруг кляксы"""
    im = _scan(name)
    x0, y0, w = vw
    h = w * size[1] / size[0]
    x0 = min(max(0, x0), im.size[0] - w)
    y0 = min(max(0, y0), im.size[1] - h)
    sc = size[0] / w
    key = ("face", name, round(x0, 1), round(y0, 1), round(w, 1), size)
    if key not in _c:
        _c[key] = im.crop((int(x0), int(y0), int(x0 + w) + 1, int(y0 + h) + 1)).resize(size, Image.LANCZOS).convert("RGBA")
        if len(_c) > 400:
            _c.clear()
    out = _c[key].copy()
    d = ImageDraw.Draw(out)
    for bk, kk in marks:
        if kk <= 0:
            continue
        bx0, by0, bx1, by1 = BOX[bk]
        fx0, fx1 = (bx0 - x0) * sc, (bx1 - x0) * sc
        fy = (by1 - y0) * sc + 1
        d.rectangle([fx0 - 6, fy, fx0 - 6 + (fx1 - fx0 + 12) * C.out_cubic(C.clamp(kk)), fy + max(3, int(sc * 3.0))], fill=(204, 34, 30, 235))
    if pulse and pulse[1] > 0:
        bk, kk = pulse
        bx0, by0, bx1, by1 = BOX[bk]
        p = 0.5 + 0.5 * math.sin(t * 4.2)
        pad = 6 + 5 * p
        a = int((150 + 90 * p) * C.clamp(kk))
        d.rounded_rectangle([(bx0 - x0) * sc - pad, (by0 - y0) * sc - pad, (bx1 - x0) * sc + pad, (by1 - y0) * sc + pad],
                            radius=10, outline=(204, 34, 30, a), width=max(3, int(sc * 2.2)))
    return out


def scan_panel(name, vw, t, d, marks=(), pulse=None, title=None, sub=None, fly=(26.0, 3.2, 9.0, 2.66), k_in=1.0, back_img=None):
    """страница скана в объёмном экране-контейнере (3D-пространство считается в облаке, лицо живое)"""
    fc = face(name, vw, marks, pulse=pulse, t=t)
    return k.panel_scene(fc, t, d, title, sub, fly=fly, k_in=k_in, back_img=back_img)


# ─────────────────────────── метка версии: плашка поверх картинки ───────────────────────────
METKA = {
    "текст": ("В ТЕКСТЕ", (214, 205, 186)),
    "толкование": ("ТОЛКОВАНИЕ", (232, 170, 70)),
    "слух": ("СЛУХ", (204, 34, 30)),
    "контекст": ("КОНТЕКСТ", (150, 150, 154)),
}


def metka(kind, sub, k, x=W - SAFE_X, y=SAFE_Y + 40, px=34):
    """плашка-метка версии справа сверху: цветная полоса, слово, под ним автор · дата"""
    if k <= 0:
        return None
    name, col = METKA[kind]
    kk = C.out_cubic(C.clamp(k))
    a = int(255 * C.clamp(k * 2))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    f1 = C.font("head", px * s)
    f2 = C.font("head_l", int(px * 0.68) * s)
    w1 = C.text_w(d, name, f1, 0.12) / s
    w2 = C.text_w(d, sub.upper(), f2, 0.2) / s if sub else 0
    bw = max(w1, w2) + 54
    bh = px * 1.3 + (px * 0.95 if sub else 0) + 28
    x1 = x + (1 - kk) * 60
    x0 = x1 - bw
    C.reg("metka", name, x0, y, x1, y + bh, k)
    d.rounded_rectangle([x0 * s, y * s, x1 * s, (y + bh) * s], radius=8 * s, fill=(12, 12, 15, int(215 * C.clamp(k * 2))))
    d.rectangle([x0 * s, y * s, (x0 + 7) * s, (y + bh) * s], fill=col + (a,))
    C.tracked(d, (x0 + 26) * s, (y + px * 1.15) * s, name, f1, col + (a,), 0.12)
    if sub:
        C.tracked(d, (x0 + 26) * s, (y + px * 1.15 + px * 0.95) * s, sub.upper(), f2, C.GREY_L + (a,), 0.2)
    return C.done(lay)


def plate(text, k, cx, cy, px=96, color=C.WHITE, sub=None, rise=30):
    """плашка-число («2026», «2027»): тёмная подложка, крупное число, тонкая подпись"""
    if k <= 0:
        return None
    kk = C.out_cubic(C.clamp(k))
    a = int(255 * C.clamp(k * 2))
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    f = C.font("head", px * s)
    tw = C.text_w(d, text, f, 0.04) / s
    bw, bh = tw + 70, px * 1.45 + (34 if sub else 0)
    if sub:
        bw = max(bw, C.text_w(d, sub.upper(), C.font("head_l", 22 * s), 0.3) / s + 50)
    # плашка держится внутри кадра (его слово 07.12: «вылазят за кадр»)
    cx = min(max(cx, SAFE_X + bw / 2), W - SAFE_X - bw / 2)
    y = cy + rise * (1 - kk)
    C.reg("plate", text, cx - bw / 2, y - bh / 2, cx + bw / 2, y + bh / 2, k)
    d.rounded_rectangle([(cx - bw / 2) * s, (y - bh / 2) * s, (cx + bw / 2) * s, (y + bh / 2) * s], radius=10 * s, fill=(10, 10, 13, int(225 * C.clamp(k * 2))))
    d.rectangle([(cx - bw / 2) * s, (y + bh / 2 - 5) * s, (cx + bw / 2) * s, (y + bh / 2) * s], fill=C.RED + (a,))
    C.tracked(d, cx * s, (y - bh / 2 + px * 1.12) * s, text, f, color + (a,), 0.04, "ms")
    if sub:
        C.tracked(d, cx * s, (y + bh / 2 - 16) * s, sub.upper(), C.font("head_l", 22 * s), C.GREY_L + (a,), 0.3, "ms")
    return C.done(lay)


# ─────────────────────────── портреты по фамилиям ───────────────────────────
PORTRETY = {
    "nostr1666": ("nostradamus_1666.jpg", ["Мишель Нострадамус", "гравюра 1666 года · Викисклад"], False, 0.12),
    "cesar": ("nostradamus_cesar.jpg", ["Нострадамус · портрет кисти сына,", "Сезара де Нотрдам, около 1614"], False, 0.10),
    "putin": ("putin.jpg", ["Владимир Путин", "kremlin.ru · CC BY 4.0"], False, 0.10),
    "trump": ("trump.jpg", ["Дональд Трамп", "Белый дом · общественное достояние"], False, 0.10),
    "henri2": ("henri2.jpg", ["Генрих II, король Франции", "мастерская Клуэ · Версаль"], False, 0.08),
    "macron": ("macron.jpg", ["Эмманюэль Макрон", "Rémi Jouan · CC BY 4.0"], False, 0.10),
    "yeltsin": ("yeltsin.jpg", ["Борис Ельцин", "Викисклад"], False, 0.10),
    "mitterrand": ("mitterrand.jpg", ["Франсуа Миттеран, 1983", "Comet Photo AG · CC BY-SA 4.0"], False, 0.10),
    "grozny": ("grozny.jpg", ["Иван Грозный", "В. Васнецов, 1897 · Третьяковка"], False, 0.25),
    "godunov": ("godunov.jpg", ["Борис Годунов", "портрет · Викисклад"], False, 0.12),
    "petr1": ("petr1.jpg", ["Пётр I", "Рейксмузеум · общественное достояние"], False, 0.12),
    "stalin": ("stalin.jpg", ["Иосиф Сталин", "официальный портрет · общественное достояние"], False, 0.10),
}


def portret(who, k, t=0.0, cx=W * 0.78, cy=H * 0.52, h=640, ang=-1.5, rise=50.0, a=1.0, bw=None):
    """портрет-отпечаток (приём Верицы): белое поле, снимок, подпись курсивом; подъезжает снизу с тенью"""
    if k <= 0:
        return None
    fname, lines, bw_def, cyc = PORTRETY[who]
    key = ("pt", who, h)
    if key not in _c:
        im = C.foto(fname)
        w = int(h * 0.74)
        _c[key] = V.portret(fname, w, h, lines, bw=bw if bw is not None else bw_def, cy_crop=cyc)
    return V.portret_layer(_c[key], cx, cy, k, ang=ang, rise=rise, a=a)


def siluet_q(k, cx, cy, h=300, name=None, name_k=0.0):
    """безымянный персонаж: силуэт со знаком вопроса (приём Мессинга)"""
    import m
    return m.siluet(k, cx, cy, h=h, faceless=True, name=name, name_k=name_k)


# ─────────────────────────── карты ───────────────────────────
BSEA = K.Okno(lon=(23.5, 57.5), lat=(33.0, 48.5))       # Чёрное море · Турция · Иран
EURA = K.Okno(lon=(-12.0, 72.0), lat=(25.0, 72.0))      # Евразия: Россия · Украина · Иран
K.CITIES.update({"Трабзон": (39.72, 41.00), "Тегеран": (51.39, 35.69), "Тебриз": (46.30, 38.08), "Стамбул": (28.98, 41.01),
                 "Сочи": (39.73, 43.60), "Москва": (37.62, 55.75), "Киев": (30.52, 50.45), "Анкара": (32.90, 39.93),
                 "Одесса": (30.73, 46.48), "Севастополь": (33.52, 44.60)})
IRAN_TRABZON = [(51.39, 35.69), (46.30, 38.08), (43.0, 39.6), (39.72, 41.00)]


def map_base(okno, hot, key, light=2.0):
    return k.map_base(okno, hot, key=key, light=light)


def sea_label(text, k, x, y, px=30):
    return label(text.upper(), k, y, px, (120, 150, 170), x=x, track=0.5, halo=0.0)


def country_label(text, k, x, y, px=30):
    return label(text.upper(), k, y, px, C.GREY_L, x=x, track=0.45)


def karta_uslovna(k=1.0):
    return label("КАРТА УСЛОВНА", k, H - 44, 20, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)


# ─────────────────────────── стена карточек из настоящих материалов ───────────────────────────
CARD = (380, 470)
WALL7 = {1: (300, 330, -3.0), 2: (810, 300, 2.0), 3: (1320, 330, -1.5), 4: (1760, 320, 2.5),
         5: (430, 800, 2.0), 6: (960, 820, -2.0), 7: (1500, 800, 1.5)}


def _fit(im, size=CARD, top=0.0):
    w, h = size
    r = max(w / im.size[0], h / im.size[1])
    im = im.resize((max(1, int(im.size[0] * r)), max(1, int(im.size[1] * r))), Image.LANCZOS)
    x0 = (im.size[0] - w) // 2
    y0 = int((im.size[1] - h) * top)
    return im.crop((x0, y0, x0 + w, y0 + h))


def _shot(name, top=0.0):
    im = Image.open(C.apath(name)).convert("RGB")
    a = np.asarray(im, np.float32) * 0.9
    return _fit(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB"), top=top)


def wall_cards():
    """семь карточек стены: скан 1557 (V.26), скан 1568 (X.72), Sky HISTORY, Шольверон, news.ru, карта Чёрного моря, Irish Times"""
    if "wall" in _c:
        return _c["wall"]
    cards = {}
    sc = _scan(P85)
    cards[1] = _fit(sc.crop((40, 780, 1000, 1360)), top=0.0)
    s2 = Image.open(C.apath("1568_p71.jpg")).convert("RGB")
    cards[2] = _fit(s2.crop((int(s2.size[0] * 0.18), int(s2.size[1] * 0.62), int(s2.size[0] * 0.85), int(s2.size[1] * 0.86))))
    cards[3] = _shot("shot_sky-history-2027.jpg", 0.0)
    cards[4] = _shot("shot_scholveron-4-08-2026.jpg", 0.0)
    cards[5] = _shot("shot_newsru-12-02-2026.jpg", 0.0)
    mp = map_base(BSEA, "Turkey", "bsea_card", light=2.3)
    mp = C.over(mp, k.pulse(BSEA, "Трабзон", 0.3, 1.0), K.city_layer(["Трабзон"], 1.0, okno=BSEA, px=30, color=C.RED)).convert("RGB")
    x, y = BSEA.xy(*K.CITIES["Трабзон"])
    cards[6] = _fit(mp.crop((int(x - 420), int(y - 300), int(x + 420), int(y + 500))))
    cards[7] = _shot("shot_irishtimes-05-01-2026.jpg", 0.0)
    _c["wall"] = cards
    return cards


def wall_layer(ks, t, a=1.0):
    """карточки падают на стену по ks[n]; лёгкий параллакс по времени"""
    cards = wall_cards()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for n in range(1, 8):
        kk0 = ks.get(n, 0.0)
        if kk0 <= 0:
            continue
        cx, cy, rot = WALL7[n]
        kk = C.out_cubic(C.clamp(kk0))
        dx = 6.0 * math.sin(t * 0.35 + n)
        cl = V.card_layer(cards[n], cx + dx, cy - (1 - kk) * 120, scale=1.0 + 0.12 * (1 - kk), rot=rot + (1 - kk) * 9.0, a=C.clamp(kk0 * 2) * a)
        lay.alpha_composite(cl)
        if kk0 >= 0.85:
            pl = C.layer()
            k.pin(ImageDraw.Draw(pl), cx + dx, cy - CARD[1] / 2 + 14, int(255 * C.clamp((kk0 - 0.85) / 0.15) * a))
            lay.alpha_composite(C.done(pl))
    return lay


def yarlyk(text, k, cx, cy, px=120, color=C.WHITE):
    """ярлык стены: слово крупно с красной чертой под ним"""
    if k <= 0:
        return []
    kk = C.out_cubic(C.clamp(k))
    return [word(text, k, cy, px, "head", color, 0.1, x=cx, rise=26),
            red_line(C.clamp((k - 0.3) / 0.7), cx - 90, cx + 90, cy + 18, 5)]


def titr(lines, k, y=H * 0.47, px=(96, 54), gap=24):
    """титр фильма: две строки, первая крупно, вторая тоньше"""
    if k <= 0:
        return []
    out = [word(lines[0], k, y, px[0], "head", C.WHITE, 0.08, rise=30)]
    if len(lines) > 1:
        out.append(label(lines[1], C.clamp(k * 1.3 - 0.2), y + px[1] + gap, px[1], C.GREY_L, track=0.3))
        out.append(red_line(C.clamp(k * 1.5 - 0.5), W / 2 - 60, W / 2 + 60, y + px[1] + gap + 26, 4))
    return out


def shade(img, k=0.55):
    """притемнить кадр под титр"""
    return C.fade(img, 1 - k)


# ─────────────────────────── перевод строки: печатается по букве внизу кадра ───────────────────────────
PEREVOD_X = int(W * 0.40)      # его слово 07.12 (отрезок 5): перевод — в правой половине, не на столбике плашек слева


def perevod(text, k, t, y=H - 150, px=44, head="ПЕРЕВОД НАШ, ДОСЛОВНЫЙ", x=None):
    if k <= 0:
        return []
    x = PEREVOD_X if x is None else x
    px = fit_px(text, "head_r", px, W - x - SAFE_X, 0.02)
    C.reg("perevod", text, x, y - 70, W - SAFE_X, y + px * 0.3, k)
    return [C.text_layer([head], "head_l", 22, C.GREY_L, x, y - 52, "ls", 0.3, a=C.clamp(k * 3), halo=0.8),
            fx.typed(text, k, "head_r", px, C.WHITE, x, y, 0.02, True, t)]


# ─────────────────────────── ВРЕЗКИ ЭПОХИ (его слово 05.12: «иллюстрации этого года, рыцари, завоеватели») ───────────────────────────
# файл → (что, дата/автор, права). Подписи честные: это картины и гравюры XVI века, не «кадры 1557 года».
EPOHA = {
    "karl5_titian.jpg": ("Карл V в битве при Мюльберге", "Тициан, 1548 · Прадо", "общественное достояние"),
    "landsknecht.jpg": ("Битва ландскнехтов", "Бургкмайр, «Вайскуниг», ок. 1516", "общественное достояние"),
    "marciano_vasari.jpg": ("Битва при Марчано, 1554", "Вазари, фреска 1570 · Флоренция", "общественное достояние"),
    "turnir_1559.jpg": ("Турнир в Париже, 1559", "гравюра Тортореля и Перрисена, 1570", "CC0 · Викисклад"),
    "pechat_stradanus.jpg": ("Печатня XVI века", "Страданус, рисунок ок. 1590 · Виндзор", "общественное достояние"),
    "karta_1570.jpg": ("Карта мира Ортелия", "Хогенберг, 1570", "общественное достояние"),
    "karta_1569.jpg": ("Карта мира Меркатора", "1569", "общественное достояние"),
    "lepanto_1571.jpg": ("Битва при Лепанто, 1571", "Ян Петерс, XVII век", "общественное достояние"),
    "chaldiran_1525.jpg": ("Битва при Чалдыране, 1514", "османская миниатюра, 1525", "общественное достояние"),
    "persia_gayumars.jpg": ("Двор Гаюмарса", "персидская миниатюра, ок. 1525", "общественное достояние"),
    "salon_dom.jpg": ("Дом Нострадамуса", "Салон-де-Прованс", "CC BY-SA 4.0 · Paul Hermans"),
}
# короткие подписи для карточек (одна строка под отпечатком; полные — в EPOHA и реестре)
EPOHA_CARD = {
    "karl5_titian.jpg": "Тициан, 1548",
    "marciano_vasari.jpg": "Вазари, фреска 1570",
    "lepanto_1571.jpg": "Лепанто, 1571 · Ян Петерс",
    "persia_gayumars.jpg": "Персия, ок. 1525",
    "karta_1570.jpg": "Ортелий, 1570",
    "turnir_1559.jpg": "Париж, 1559",
    "karta_1569.jpg": "Меркатор, 1569",
    "salon_dom.jpg": "Салон-де-Прованс",
    "chaldiran_1525.jpg": "миниатюра, 1525",
    "landsknecht.jpg": "Бургкмайр, ок. 1516",
}
_ep = {}


def _epoha_img(name):
    """картина эпохи: уменьшена до рабочего размера, чуть притемнена и согрета (строй фильма)"""
    if name not in _ep:
        im = C.foto(name)
        r = max(W * 1.5 / im.size[0], H * 1.5 / im.size[1])
        if r < 1.0:
            im = im.resize((int(im.size[0] * r), int(im.size[1] * r)), Image.LANCZOS)
        a = np.asarray(im, np.float32)
        a = a * 0.86
        a[:, :, 2] *= 0.92
        _ep[name] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    return _ep[name]


def epoha(name, tt, d, zoom=0.22, cx=0.5, cy=0.5, pan=0.0, cap=True, cap_k=1.0, dark=0.0):
    """полнокадровая врезка эпохи: быстрый наезд (zoom за d секунд) и сдвиг pan (доля ширины), подпись источника"""
    im = _epoha_img(name)
    u = C.clamp(tt / max(d, 0.1))
    ccx = C.clamp(cx + pan * u, 0.0, 1.0)
    fr = C.kb(im, u, zoom, ccx, cy)
    if dark > 0:
        fr = shade(fr, dark)
    if cap and name in EPOHA:
        fr = C.over(fr, C.caption(*EPOHA[name], k=cap_k)).convert("RGB")
    return fr


def hit(img, tt, d=0.16, a=0.55, jolt=0.045):
    """удар на стыке: белая вспышка и толчок камеры (кадр чуть крупнее и садится назад)"""
    if tt >= d or tt < 0:
        return img
    u = 1 - tt / d
    out = V.zoom_at(img, 1.0 + jolt * u, W / 2, H / 2)
    return Image.blend(out.convert("RGB"), Image.new("RGB", out.size, C.WHITE), a * u)


def epoha_card(name, kk, t, cx=W * 0.80, cy=H * 0.50, w=560, rot=0.0, rise=60.0):
    """картина эпохи карточкой-отпечатком на кадре (цветная, с подписью), подъезжает снизу"""
    if kk <= 0 or name not in EPOHA:
        return None
    cap = EPOHA_CARD.get(name, EPOHA[name][0])
    return k.foto_card(name, kk, t, cx=cx, cy=cy, w=w, cap=cap, bw=False, rot=rot, rise=rise)


def slam(text, k, y, px=120, color=C.WHITE, x=W / 2, track=0.08):
    """слово-удар: прилетает крупнее и садится в кегль (вместо подъёма)"""
    if k <= 0:
        return None
    kk = C.out_cubic(C.clamp(k))
    lay = word(text, 1.0, y, int(px * (1.0 + 0.35 * (1 - kk))), "head", color, track, x=x, rise=0)
    return C.alpha(lay, C.clamp(k * 3)) if lay is not None else None


FRA = K.Okno(lon=(-14.0, 34.0), lat=(34.0, 60.0))          # Франция в Европе — «французский толкователь»
K.CITIES.update({"Париж": (2.35, 48.86), "Салон-де-Прованс": (5.10, 43.64), "Дамаск": (36.29, 33.51), "Грозный": (45.69, 43.32), "Руан": (1.10, 49.44), "Эврё": (1.15, 49.02), "Газа": (34.47, 31.50), "Сан-Хуан": (-68.52, -31.54), "Сан-Паулу": (-46.63, -23.55), "Дели": (77.21, 28.61), "Дублин": (-6.26, 53.35), "Бразилиа": (-47.88, -15.79), "Хельсинки": (24.94, 60.17), "Альби": (2.15, 43.93), "Лион": (4.83, 45.76)})

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Часть вторая, блоки Б4 «НАСТОЯЩИЙ МЕССИНГ» и Б5 «ПРОРОЧЕСТВО ПЕРЕЕЗЖАЕТ. ФИНАЛ», титры — сцены 79–93."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import core as C
import fx
import karta as K
import vfx as V
import m
from core import W, H, SS
from m import (SCENES, scene, cue, pod, head, big_date, shtamp, doska, shot_card, outlet_tag, card_in, highlight,
               siluet, konvert, konvert_layer, papki_layer, zal, schetchik, foto_bg, foto_kb, hron, film_t)
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px
from scenes import bg, fin, map_light, CAP_MESS, CAP_GORA
from scenes3 import SPISOK, spisok_layer

CAP_EIN = ("Альберт Эйнштейн", "1921", "фото Herman Mishkin · общественное достояние")
CAP_FREUD = ("Зигмунд Фрейд", "около 1921", "фото Max Halberstadt · общественное достояние")
POD_TM = "интервью журналу «Техника — молодёжи», 1961, по пересказу"


# ═════════════════════════ 79 · Б4 · эстрадный артист · фотографии с подписью ═════════════════════════
@scene("79")
def s79(t, dur):
    c_estr = cue("79", "Эстрадным артистом")
    c_zal = cue("79", "Полные залы")
    c_zv = cue("79", "звание")
    c_nom = cue("79", "Номер назывался")
    c_ruk = cue("79", "брал его за руку")

    def a_q(tt, d):
        img = bg(110, (10, 10, 12), tt, d)
        k = C.seg(tt, 0.1, 1.3)
        lays = [fx.typed("А кем он был на самом деле?", k, "head_r", 80, C.WHITE, SAFE_X, H * 0.5, 0.02, True, t)]
        return C.over(img, *lays).convert("RGB")

    def b_foto(tt, d):
        img = foto_kb("foto/messing_portrait_1960.jpg", tt, d, CAP_MESS, zoom=0.08, cx=0.5, cy=0.25, k_grade=0.6, bw=True)
        img = m.bottom_shade(img, 380, 0.55)
        lays = [word("ЭСТРАДНЫЙ АРТИСТ. ОЧЕНЬ ХОРОШИЙ", C.seg(tt, 0.1, 0.6), H * 0.80, 64, "head", C.WHITE, 0.1, rise=20),
                label("ПОЛНЫЕ ЗАЛЫ ПО ВСЕЙ СТРАНЕ · ЗАСЛУЖЕННЫЙ АРТИСТ", C.seg(tt, c_zal - c_estr, c_zal - c_estr + 0.5), H * 0.80 + 60, 28, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def c_nomer(tt, d):
        img = foto_kb("foto/gora_tablica.jpg", tt, d, CAP_GORA, zoom=0.07, cx=0.5, cy=0.5, k_grade=0.7)
        img = m.bottom_shade(img, 400, 0.6)
        lays = [word("«ПСИХОЛОГИЧЕСКИЕ ОПЫТЫ»", C.seg(tt, 0.1, 0.6), H * 0.78, 70, "head", C.WHITE, 0.1, rise=20),
                label("ЗРИТЕЛЬ ЗАГАДЫВАЛ ЗАДАНИЕ · МЕССИНГ БРАЛ ЕГО ЗА РУКУ И ВЫПОЛНЯЛ", C.seg(tt, c_ruk - c_nom - 0.5, c_ruk - c_nom), H * 0.78 + 60, 28, C.GREY_L, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_q), (c_estr, b_foto), (c_nom, c_nomer)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 80 · чтение мускулов · атеист до мозга костей ═════════════════════════
@scene("80")
def s80(t, dur):
    c_ne = cue("80", "Это не чтение мыслей")
    c_musk = cue("80", "это чтение мускулов")
    c_dv = cue("80", "незаметные глазу")
    c_at = cue("80", "атеистом")
    c_chud = cue("80", "чудес не делает")
    img = foto_bg("foto/messing_portrait_1960.jpg", t, dur, CAP_MESS, dark=0.3, cx=0.5, cy=0.25, bw=True, zoom=0.05)
    lays = [pod(POD_TM, C.seg(t, 0.2, 0.6)), label("КАК ОН ЭТО ДЕЛАЛ, ОН ОБЪЯСНЯЛ САМ", C.seg(t, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    k1 = C.seg(t, c_ne, c_ne + 1.0)
    k2 = C.seg(t, c_musk, c_musk + 1.0)
    k3 = C.seg(t, c_at - 0.3, c_at + 0.9)
    if k1 > 0:
        lays.append(fx.typed("Не чтение мыслей —", k1, "serif", 60, C.WHITE, SAFE_X, H * 0.40, 0.0, k2 <= 0, t))
    if k2 > 0:
        lays.append(fx.typed("чтение мускулов.", k2, "serif", 60, C.RED, SAFE_X, H * 0.40 + 90, 0.0, k3 <= 0, t))
    lays.append(label("НЕЗАМЕТНЫЕ ГЛАЗУ ДВИЖЕНИЯ РУКИ", C.seg(t, c_dv, c_dv + 0.5), H * 0.40 + 150, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    if k3 > 0:
        lays.append(fx.typed("«Атеист до мозга костей».", k3, "serif", 60, C.WHITE, SAFE_X, H * 0.70, 0.0, True, t))
    lays.append(label("ЧУДЕС НЕ ДЕЛАЕТ — ГОВОРИЛ ОН САМ", C.seg(t, c_chud - 0.4, c_chud + 0.1), H * 0.70 + 70, 28, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 81 · мемуары 1965 · Хвастунов · Эйнштейн и Фрейд в Вене ═════════════════════════
@scene("81")
def s81(t, dur):
    c_mem = cue("81", "Из мемуаров")
    c_65 = cue("81", "в шестьдесят пятом")
    c_hv = cue("81", "журналист Михаил Хвастунов")
    c_ein = cue("81", "встречается с Эйнштейном")
    c_ne = cue("81", "Эйнштейн в Вене не жил")

    def a_mem(tt, d):
        img = bg(111, (12, 12, 14), tt, d)
        lay = C.layer()
        dr = ImageDraw.Draw(lay)
        s = SS
        k = C.seg(tt, 0.1, 0.8)
        kk = C.out_cubic(k)
        a = int(255 * k)
        # журнал как явная карточка: название, год, номера — не копия обложки
        x0, y0, cw, ch = W * 0.5 - 260, H * 0.5 - 340 + (1 - kk) * 40, 520, 680
        dr.rectangle([x0 * s, y0 * s, (x0 + cw) * s, (y0 + ch) * s], fill=(214, 206, 190, a), outline=(120, 110, 95, a), width=2 * s)
        dr.rectangle([x0 * s, y0 * s, (x0 + cw) * s, (y0 + 90) * s], fill=(176, 32, 28, a))
        C.tracked(dr, (x0 + cw / 2) * s, (y0 + 62) * s, "НАУКА И РЕЛИГИЯ", C.font("head", 40 * s), (250, 240, 230, a), 0.1, "ms")
        C.tracked(dr, (x0 + cw / 2) * s, (y0 + 200) * s, "1965", C.font("head", 110 * s), (40, 36, 32, a), 0.04, "ms")
        C.tracked(dr, (x0 + cw / 2) * s, (y0 + 260) * s, "№ 7–11", C.font("head_l", 36 * s), (80, 72, 64, a), 0.2, "ms")
        C.tracked(dr, (x0 + cw / 2) * s, (y0 + 380) * s, "ВОЛЬФ МЕССИНГ", C.font("head_r", 40 * s), (40, 36, 32, a), 0.1, "ms")
        C.tracked(dr, (x0 + cw / 2) * s, (y0 + 430) * s, "«О САМОМ СЕБЕ»", C.font("serif_i", 34 * s), (80, 72, 64, a), 0.0, "ms")
        lays = [C.done(lay), label("ОТКУДА ТОГДА ГИТЛЕР И СТАЛИН? ИЗ МЕМУАРОВ", C.seg(tt, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
                label("ПО ВЕРСИИ ИССЛЕДОВАТЕЛЕЙ, ПИСАЛ ИХ ЖУРНАЛИСТ МИХАИЛ ХВАСТУНОВ", C.seg(tt, c_hv - c_mem - 1.0, c_hv - c_mem - 0.5), H - 100, 30, C.WHITE, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    def b_vena(tt, d):
        img = bg(112, (10, 10, 12), tt, d)
        pe = V.portret("foto/einstein_1921.jpg", 300, 380, ["Альберт Эйнштейн · 1921", "фото H. Mishkin · PD"], bw=True, cy_crop=0.08)
        pf = V.portret("foto/freud_1921.jpg", 300, 380, ["Зигмунд Фрейд · ок. 1921", "фото M. Halberstadt · PD"], bw=True, cy_crop=0.08)
        lays = [V.portret_layer(pe, W * 0.3, H * 0.46, C.seg(tt, 0.0, 0.5), ang=-3.0, rise=40), V.portret_layer(pf, W * 0.7, H * 0.46, C.seg(tt, 0.3, 0.8), ang=3.0, rise=40),
                label("В МЕМУАРАХ: ВСТРЕЧА В ВЕНЕ, В КВАРТИРЕ ЭЙНШТЕЙНА", C.seg(tt, 0.6, 1.1), 150, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.6, 1.1), SAFE_X, SAFE_X + 70, 164, 3)]
        kn = C.seg(tt, c_ne - c_ein, c_ne - c_ein + 0.5)
        lays.append(word("ЭЙНШТЕЙН В ВЕНЕ НЕ ЖИЛ", kn, H * 0.88, 70, "head", C.RED, 0.12, rise=20))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_mem), (c_ein, b_vena)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 82–84 · таблица «рассказ / документ» ═════════════════════════
ROWS = [("200 000 марок за голову", "источник один: сам Мессинг", "в немецких и польских газетах следов нет · пробел, не приговор", "СЛЕДОВ НЕТ"),
        ("Встречи со Сталиным", "мемуары 1965 года", "документов нет ни одного", "НЕТ ДОКУМЕНТА"),
        ("Будущее России · XXI век", "ролик 2025 года", "в мемуарах — ни строки", "НИ СТРОКИ")]


def tabl(ks, st, head_k=1.0, dim=1.0):
    return doska(ROWS, ks, st, head_k=head_k, heads=("РАССКАЗ", "ДОКУМЕНТ"), y0=270, rh=160, xm=W * 0.52, stamp_px=36, dim=dim)


@scene("82")
def s82(t, dur):
    c_ist = cue("82", "Источник один")
    c_isk = cue("82", "Мы искали")
    c_net = cue("82", "Следов нет")
    c_chest = cue("82", "Скажем честно")
    c_prob = cue("82", "это пробел")
    img = bg(113, (10, 10, 12), t, dur)
    lays = [tabl([C.seg(t, 0.1, 0.6), 0, 0], [C.seg(t, c_net, c_net + 0.35), 0, 0], head_k=C.seg(t, 0.0, 0.5)),
            label("ОЦИФРОВАННЫЕ НЕМЕЦКИЕ И ПОЛЬСКИЕ ГАЗЕТЫ ТЕХ ЛЕТ", C.seg(t, c_isk, c_isk + 0.5), H * 0.72, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3),
            label("ЧАСТЬ АРХИВОВ ПОИСКУ НЕ ОТКРЫЛАСЬ — ЭТО ПРОБЕЛ, А НЕ ПРИГОВОР", C.seg(t, c_chest, c_chest + 0.5), H * 0.72 + 50, 30, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            label("ТОЛЬКО И ПОДТВЕРЖДЕНИЯ НЕТ", C.seg(t, c_prob + 1.6, c_prob + 2.1), H * 0.72 + 100, 30, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3)]
    return fin(C.over(img, *lays), t, dur)


@scene("83")
def s83(t, dur):
    c_dok = cue("83", "Документов нет")
    img = bg(113, (10, 10, 12), t, dur)
    lays = [tabl([1.0, C.seg(t, 0.0, 0.5), 0], [1.0, C.seg(t, c_dok + 0.3, c_dok + 0.65), 0])]
    return fin(C.over(img, *lays), t, dur)


@scene("84")
def s84(t, dur):
    c_gl = cue("84", "И главное")
    c_ni = cue("84", "нет ни строки")
    c_21 = cue("84", "О двадцать первом веке")
    c_erl = cue("84", "Историк Вадим Эрлихман")
    c_pol = cue("84", "политикой Мессинг")
    c_prid = cue("84", "придумано после")

    def a_tabl(tt, d):
        img = bg(113, (10, 10, 12), tt, d)
        lays = [tabl([1.0, 1.0, C.seg(tt, 0.0, 0.5)], [1.0, 1.0, C.seg(tt, c_ni - c_gl, c_ni - c_gl + 0.35)])]
        lays.append(label("О ДВАДЦАТЬ ПЕРВОМ ВЕКЕ — НИ СТРОКИ", C.seg(tt, c_21 - c_gl, c_21 - c_gl + 0.5), H * 0.78, 36, C.WHITE, track=0.3))
        return C.over(img, *lays).convert("RGB")

    def b_erl(tt, d):
        img = bg(114, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.0, 0.7)
        lays = [card_in("rodina", k, cx=W * 0.5, cy=H * 0.46, size=(1200, 620), scale=1.0), outlet_tag("rodina", C.seg(tt, 0.4, 0.8), x=W - SAFE_X, y=H - 100, px=36),
                label("ВАДИМ ЭРЛИХМАН · АВТОР БИОГРАФИИ МЕССИНГА", C.seg(tt, 0.3, 0.8), 150, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.3, 0.8), SAFE_X, SAFE_X + 70, 164, 3)]
        k1 = C.seg(tt, c_pol - c_erl, c_pol - c_erl + 1.2)
        k2 = C.seg(tt, c_prid - c_erl - 0.3, c_prid - c_erl + 0.9)
        if k1 > 0:
            lays.append(fx.typed("Политикой Мессинг не занимался.", k1, "serif", 50, C.WHITE, SAFE_X, H * 0.84, 0.0, k2 <= 0, t))
        if k2 > 0:
            lays.append(fx.typed("Всё, что ему приписывают, придумано после его смерти.", k2, "serif", 44, C.WHITE, SAFE_X, H * 0.84 + 70, 0.0, True, t))
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_tabl), (c_erl - 0.4, b_erl)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 85 · Б5 · лента годов · одна и та же фотография · заголовки с датами ═════════════════════════
LENTA = [("2022–2023", "y2022", "РОССИЯ РАСШИРИТ ГРАНИЦЫ МИРНЫМ ПУТЁМ", "На две тысячи двадцать второй"),
         ("2024", "y2024a", "ГОД ХОРОШИХ СОБЫТИЙ", "В одной публикации"),
         ("2024", "y2024b", "ПРИХОДИТ ЛИДЕР, КОТОРЫЙ СПАСЁТ ЧЕЛОВЕЧЕСТВО", "В другой приходит"),
         ("2024", "y2024c", "ГОЛОД И ВОЙНА · РЯДОМ С НОСТРАДАМУСОМ И ВАНГОЙ", "А в подборке"),
         ("2025", "y2025", "ДУХОВНОЕ ВОЗРОЖДЕНИЕ", "На двадцать пятый"),
         ("2026", "rambler26", "СТАЛЬНОЙ КОНВЕРТ", "На двадцать шестой")]


@scene("85")
def s85(t, dur):
    img = bg(115, (12, 12, 14), t, dur)
    lays = [label("ТЕПЕРЬ ПОСМОТРИТЕ, КАК ЭТО РАБОТАЕТ", C.seg(t, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    # лента: шесть карточек едут влево, у каждой — год, тот же портрет и заголовок с датой
    cs = [cue("85", key) for _, _, _, key in LENTA]
    n = len(LENTA)
    idx = 0
    for i, c in enumerate(cs):
        if t >= c:
            idx = i
    # смещение ленты: текущая карточка в центре
    target = idx
    prev = max(0, idx - 1)
    kmove = C.seg(t, cs[idx], cs[idx] + 0.7) if idx > 0 else 1.0
    pos = prev + (target - prev) * C.smoother(kmove)
    step = 560
    pr = V.portret("foto/messing_portrait_1960.jpg", 180, 220, ["Мессинг · ок. 1960"], bw=True, cy_crop=0.1)
    for i, (yr, name, head_txt, _) in enumerate(LENTA):
        cx = W * 0.5 + (i - pos) * step
        if cx < -400 or cx > W + 400:
            continue
        k = C.seg(t, cs[i], cs[i] + 0.5)
        if k <= 0:
            continue
        focus = 1.0 - 0.5 * min(1.0, abs(i - pos))
        lays.append(word(yr, k, H * 0.30, 76, "head", C.WHITE if i == idx else C.GREY_L, 0.06, x=cx, rise=16))
        lays.append(V.portret_layer(pr, cx, H * 0.52, k, ang=(-3.0 if i % 2 else 3.0), rise=30, a=focus))
        lays.append(card_in(name, k, cx=cx, cy=H * 0.80, size=(500, 230), scale=0.95, rot=0.0, a=focus))
        lays.append(label(head_txt, C.seg(t, cs[i] + 0.3, cs[i] + 0.8), H * 0.80 + 150, 20, C.WHITE if i == idx else C.GREY_L, x=cx, track=0.2))
    lays.append(red_line(C.seg(t, 0.2, 1.2), SAFE_X, W - SAFE_X, H * 0.30 + 24, 3))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 86 · январь 2026 · дату переставили на 2027 ═════════════════════════
@scene("86")
def s86(t, dur):
    c_per = cue("86", "дату уже переставили")
    c_27 = cue("86", "На двадцать седьмой")
    img = bg(116, (12, 12, 14), t, dur)
    k = C.seg(t, 0.0, 0.7)
    lays = [card_in("newsru27", k, cx=W * 0.36, cy=H * 0.52, size=(1000, 560), scale=0.9, rot=-1.5), outlet_tag("newsru27", C.seg(t, 0.4, 0.8), x=W * 0.36 + 400, y=H * 0.52 + 300, px=36),
            label("ЯНВАРЬ 2026 · ЕЩЁ ДО НАЗНАЧЕННОГО ДНЯ", C.seg(t, 0.2, 0.7), 150, 32, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.2, 0.7), SAFE_X, SAFE_X + 70, 164, 3)]
    kf = C.seg(t, c_per, c_27 + 0.6)
    num = fx.flip_number(["2026", "2027"], kf, W * 0.78, H * 0.52, 200, C.WHITE)
    lays.append(num)
    if kf >= 1:
        lays.append(C.text_layer(["2027"], "head", 200, C.RED, W * 0.78, H * 0.52 + 200 * 0.36, "ms", 0.02, a=C.seg(t, c_27 + 0.6, c_27 + 0.9)))
    lays.append(label("ДАТУ ПЕРЕСТАВИЛИ", C.seg(t, c_per + 0.3, c_per + 0.8), H * 0.52 + 150, 30, C.GREY_L, x=W * 0.78, track=0.4))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 87 · «Одним глазком» · 2024 не назван ни разу · заголовок и есть пророчество ═════════════════════════
@scene("87")
def s87(t, dur):
    c_rol = cue("87", "Ролик с заголовком")
    c_mln = cue("87", "Почти миллион")
    c_rassh = cue("87", "Мы расшифровали")
    c_ni = cue("87", "не назван ни разу")
    c_nik = cue("87", "Никто не погибает")
    c_zag = cue("87", "Заголовок и есть")

    def a_page(tt, d):
        img = bg(117, (12, 12, 14), tt, d)
        k = C.seg(tt, 0.0, 0.7)
        cw, ch = 1400, 280
        lays = [card_in("odnim", k, cx=W * 0.5, cy=H * 0.40, size=(cw, ch), scale=1.0), outlet_tag("odnim", C.seg(tt, 0.4, 0.8), x=W - SAFE_X, y=H - 100, px=36)]
        sc = cw / 1480.0
        cx0, cy0 = W * 0.5 - cw / 2, H * 0.40 - ch / 2
        lays.append(highlight(C.seg(tt, c_mln - c_rol, c_mln - c_rol + 0.6), cx0 + 20 * sc, cy0 + 160 * sc, cx0 + 420 * sc, cy0 + 200 * sc))
        lays.append(word("944 047 ПРОСМОТРОВ · 11 МАЯ 2024", C.seg(tt, c_mln - c_rol + 0.3, c_mln - c_rol + 0.8), H * 0.72, 56, "head", C.WHITE, 0.08, rise=16))
        return C.over(img, *lays).convert("RGB")

    def b_count(tt, d):
        img = bg(118, (8, 8, 10), tt, d)
        lays = [label("МЫ РАСШИФРОВАЛИ ЕГО ЦЕЛИКОМ", C.seg(tt, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
                label("«2024» В ТЕКСТЕ РОЛИКА", C.seg(tt, 0.6, 1.1), H * 0.5 - 170, 34, C.GREY_L, track=0.4),
                C.big_number("0 РАЗ", None, None, C.seg(tt, c_ni - c_rassh - 0.5, c_ni - c_rassh + 0.5), px=300, count_from=0),
                label("НИКТО НЕ ПОГИБАЕТ", C.seg(tt, c_nik - c_rassh, c_nik - c_rassh + 0.5), H * 0.5 + 190, 36, C.WHITE, track=0.4)]
        return C.over(img, *lays).convert("RGB")

    def c_zag_(tt, d):
        img = bg(119, (8, 8, 10), tt, d)
        lays = [word("ЗАГОЛОВОК И ЕСТЬ ПРОРОЧЕСТВО", C.seg(tt, 0.0, 0.6), H * 0.5 + 40, 96, "head", C.WHITE, 0.1, rise=24)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_page), (c_rassh, b_count), (c_zag, c_zag_)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 88 · список 1949 года написан после 2022 ═════════════════════════
@scene("88")
def s88(t, dur):
    c_toch = cue("88", "так точен")
    c_posle = cue("88", "потому что написан")
    img = bg(82, (10, 10, 12), t, dur)
    kd = C.seg(t, c_posle, c_posle + 0.6)
    lays = [spisok_layer(t, [1.0] * 8, [1.0] * 8, last_k=1.0, dim=1 - 0.6 * kd),
            label("СПИСОК СОРОК ДЕВЯТОГО ГОДА УСТРОЕН ПРОСТО", C.seg(t, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    lays.append(shtamp("НАПИСАН ПОСЛЕ 2022", C.seg(t, c_posle + 0.6, c_posle + 1.0), W * 0.5, H * 0.56, angle=-7.0, px=70))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 89 · ответ · конверт открыт и пуст · папки стираются · счётчик идёт ═════════════════════════
@scene("89")
def s89(t, dur):
    c_chto = cue("89", "Что Вольф Мессинг предсказал")
    c_n1 = cue("89", "Ничего. О двадцать")
    c_n2 = cue("89", "О двадцать седьмом годе? Ничего")
    c_ne = cue("89", "Он не предсказал")
    c_za = cue("89", "предсказали за него")
    c_sent = cue("89", "В сентябре")
    c_pom = cue("89", "С пометкой")
    T = 1.5

    def a_env(tt, d):
        img = bg(120, (8, 8, 10), tt, d)
        ko = C.seg(tt, 0.2, 1.4)
        tex = konvert(880, 540, ko, True, "", seal=False)
        lays = [konvert_layer(tex, W * 0.5, H * 0.5, 1.0, rise=0), label("ИТАК, ОТВЕТ", C.seg(tt, T, T + 0.5), 150, 40, C.WHITE, x=SAFE_X, anchor="ls", track=0.4), red_line(C.seg(tt, T, T + 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
        kq = C.seg(tt, c_chto - 0.0, c_chto + 0.6)
        lays.append(label("ЧТО МЕССИНГ ПРЕДСКАЗАЛ О ПУТИНЕ?", kq, H - 160, 34, C.GREY_L, track=0.3))
        lays.append(word("НИЧЕГО", C.seg(tt, c_n1, c_n1 + 0.4), H - 70, 90, "head", C.RED, 0.14, rise=20))
        return C.over(img, *lays).convert("RGB")

    def b_papki(tt, d):
        img = C.fade(C.kb(zal(0.0), tt / d, 0.03, 0.5, 0.55), 0.45)
        ke = C.seg(tt, 0.3, 2.6)
        lays = [papki_layer([1.0, 1.0, 1.0], cy=H * 0.60, erases=(ke, C.clamp(ke - 0.15), C.clamp(ke - 0.3)), scale=0.62),
                label("О ДВАДЦАТЬ СЕДЬМОМ ГОДЕ?", C.seg(tt, 0.0, 0.4), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3),
                word("НИЧЕГО", C.seg(tt, 0.8, 1.2), H * 0.30, 90, "head", C.RED, 0.14, x=SAFE_X, anchor="ls", rise=20)]
        return C.over(img, *lays).convert("RGB")

    def c_schet(tt, d):
        img = black()
        lays = [schetchik(film_t("89", t), C.seg(tt, 0.0, 0.6), px=130, cy=H * 0.40),
                label("ДВАДЦАТЬ СЕДЬМОЙ ГОД ПРЕДСКАЗАЛИ ЗА НЕГО", C.seg(tt, c_za - c_ne - 0.4, c_za - c_ne + 0.1), H * 0.74, 36, C.WHITE, track=0.3),
                label("СЕНТЯБРЬ 2025", C.seg(tt, c_sent - c_ne, c_sent - c_ne + 0.5), H * 0.74 + 60, 34, C.GREY_L, track=0.4),
                word("«АЛЬТЕРНАТИВНАЯ ИСТОРИЯ»", C.seg(tt, c_pom - c_ne + 0.4, c_pom - c_ne + 0.9), H * 0.74 + 150, 56, "head", C.RED, 0.1, rise=16)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_env), (c_n2 - 0.4, b_papki), (c_ne, c_schet)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.035, vig=0.3)


# ═════════════════════════ 90 · конверта нет · папок нет · артист, который читает руки ═════════════════════════
@scene("90")
def s90(t, dur):
    c_pap = cue("90", "Трёх красных папок")
    c_art = cue("90", "Есть артист")
    c_ruki = cue("90", "а руки")
    c_imya = cue("90", "И есть его имя")
    c_str = cue("90", "подписывать страх")

    def a_net(tt, d):
        img = bg(121, (8, 8, 10), tt, d)
        lays = [label("СТАЛЬНОГО КОНВЕРТА", C.seg(tt, 0.0, 0.4), H * 0.36, 44, C.GREY_L, track=0.4), shtamp("НЕТ", C.seg(tt, 0.4, 0.75), W * 0.5, H * 0.36 + 70, px=56),
                label("ТРЁХ КРАСНЫХ ПАПОК", C.seg(tt, c_pap - 0.0, c_pap + 0.4), H * 0.62, 44, C.GREY_L, track=0.4), shtamp("НЕТ", C.seg(tt, c_pap + 0.4, c_pap + 0.75), W * 0.5, H * 0.62 + 70, angle=5.0, px=56)]
        return C.over(img, *lays).convert("RGB")

    def b_art(tt, d):
        img = foto_kb("foto/messing_portrait_1960.jpg", tt, d, CAP_MESS, zoom=0.07, cx=0.5, cy=0.25, k_grade=0.6, bw=True)
        img = m.bottom_shade(img, 400, 0.6)
        lays = [word("ЕСТЬ АРТИСТ", C.seg(tt, 0.1, 0.6), H * 0.76, 76, "head", C.WHITE, 0.12, rise=20),
                label("КОТОРЫЙ ЧЕСТНО ГОВОРИЛ: ЧИТАЕТ НЕ МЫСЛИ, А РУКИ", C.seg(tt, c_ruki - c_art - 1.2, c_ruki - c_art - 0.7), H * 0.76 + 60, 30, C.GREY_L, track=0.3),
                label("И ЕСТЬ ЕГО ИМЯ, КОТОРЫМ УДОБНО ПОДПИСЫВАТЬ СТРАХ", C.seg(tt, c_imya - c_art, c_imya - c_art + 0.5), H * 0.76 + 110, 30, C.WHITE, track=0.3)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_net), (c_art, b_art)], dur)
    return fin(fn(tt, d), t, dur)


# ═════════════════════════ 91 · один прогноз без мистики · в конверте найдут новую дату ═════════════════════════
@scene("91")
def s91(t, dur):
    c_bez = cue("91", "Без мистики")
    c_kogda = cue("91", "Когда пройдёт")
    c_nov = cue("91", "новую дату")
    img = bg(122, (8, 8, 10), t, dur)
    tex = konvert(700, 430, 0.0, False, "", seal=True)
    lays = [label("ОДИН ПРОГНОЗ МЫ ВСЁ ЖЕ ДАДИМ", C.seg(t, 0.0, 0.5), 150, 34, C.GREY_L, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            label("БЕЗ МИСТИКИ", C.seg(t, c_bez, c_bez + 0.4), 200, 26, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            konvert_layer(tex, W * 0.32, H * 0.52, C.seg(t, c_kogda - 0.3, c_kogda + 0.4), scale=0.8)]
    kf = C.seg(t, c_nov - 0.4, c_nov + 0.8)
    lays.append(fx.flip_number(["2027", "2028", "20__"], kf, W * 0.72, H * 0.52, 170, C.WHITE))
    if kf >= 1:
        lays.append(C.text_layer(["20__"], "head", 170, C.RED, W * 0.72, H * 0.52 + 170 * 0.36, "ms", 0.02, a=C.seg(t, c_nov + 0.8, c_nov + 1.1)))
    lays.append(label("НОВАЯ ДАТА", C.seg(t, c_nov + 0.5, c_nov + 1.0), H * 0.52 + 130, 30, C.GREY_L, x=W * 0.72, track=0.4))
    return fin(C.over(img, *lays), t, dur)


# ═════════════════════════ 92 · «верю» / «сказка» ═════════════════════════
@scene("92")
def s92(t, dur):
    c_nap = cue("92", "Напишите")
    c_ver = cue("92", "верю")
    c_sk = cue("92", "сказка")
    c_posch = cue("92", "Я посчитаю")
    img = bg(123, (8, 8, 10), t, dur)
    lays = [label("А ВЫ ПОВЕРИЛИ, ПОКА ШЛА ПЕРВАЯ ЧАСТЬ?", C.seg(t, 0.1, 0.6), H * 0.28, 34, C.GREY_L, track=0.3),
            label("НАПИШИТЕ ОДНО СЛОВО", C.seg(t, c_nap, c_nap + 0.4), H * 0.28 + 50, 28, C.GREY, track=0.3),
            word("ВЕРЮ", C.seg(t, c_ver, c_ver + 0.4), H * 0.56, 150, "head", C.WHITE, 0.12, x=W * 0.3, rise=24),
            word("СКАЗКА", C.seg(t, c_sk, c_sk + 0.4), H * 0.56, 150, "head", C.RED, 0.12, x=W * 0.7, rise=24),
            red_line(C.seg(t, c_sk, c_sk + 0.5), W * 0.5 - 2, W * 0.5 + 2, H * 0.44, 4),
            label("Я ПОСЧИТАЮ", C.seg(t, c_posch, c_posch + 0.5), H * 0.80, 36, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, fo=0.8)


# ═════════════════════════ 93 · титры источников ═════════════════════════
TITRY = [
    ("ИСТОЧНИКИ", ""),
    ("Ролик «МЕССИНГ предупреждал! Что произойдет 26 февраля 2026г.?»", "канал «Мой СССР» · YouTube · 11.09.2025 · показаны страница и описание, фрагменты не использованы"),
    ("Ролик «Они погибнут в 2024-м…»", "канал «Одним глазком» · YouTube · 11.05.2024 · показана страница"),
    ("Хроника: Польша 1939 · Берлин 1933", "Universal Newsreel · archive.org · общественное достояние"),
    ("Сталин · Потсдам 1945", "ВМС США · archive.org · общественное достояние"),
    ("Леонид Брежнев · 1973", "Nixon Library · Wikimedia Commons · общественное достояние"),
    ("Гитлер · 1938 · Берхтесгаден", "Bundesarchiv, Bild 183 · NARA · CC BY-SA 3.0 de / общественное достояние"),
    ("Вольф Мессинг · фотография ок. 1960 · Гура-Кальвария", "Wikimedia Commons · CC BY-SA 4.0 · фото Piotr Strębski"),
    ("Берия · Сталин · Хрущёв · Андропов · Капица · Сахаров · Эйнштейн · Фрейд", "ТАСС · РИА Новости · Госдеп США · Wikimedia Commons · общественное достояние / CC BY-SA"),
    ("Кремль · Лубянка · Сенатский дворец · 31 декабря 1999", "kremlin.ru · фото A. Savin, Lilotel, A. Miklashevsky, A. Korzun · CC BY / CC BY-SA"),
    ("Затмение · комета Хейла — Боппа · Сочи · планетарий", "фото Bernd Thaller, Luc Viatour, ESO/E. Slawik, FingerWiki, MBH · CC BY / CC BY-SA"),
    ("Варшава 1939 · река Буг · Жириновский · Патрушев", "Julien Bryan · ЦФА · SkyMaja · kremlin.ru · общественное достояние / CC BY"),
    ("Журнал посетителей кабинета Сталина", "«1941 год. В двух книгах», кн. 1 · azbyka.ru"),
    ("Страницы изданий", "News.ru · RuNews24 · Рамблер · «Родина» · Московский планетарий · Лента.ру · Погода Mail.ru · Сиб.фм · Толк · Вечерняя Москва · Хибины.ru · Царьград"),
    ("Интервью «Техника — молодёжи», 1961 · мемуары «О самом себе», 1965", "по пересказу · биограф Вадим Эрлихман"),
    ("Карты", "Natural Earth · условные"),
    ("Музыка", "Jeremy Blake — Missing Persons, Final Girl · Godmode — To Pass Time · Incoming Transition"),
    ("Конверт, папки, зал, схемы и доски", "нарисованы для фильма · подлинников в кадре нет"),
]


def titry(k):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    step = 118
    total = len(TITRY) * step
    y0 = H + 40 - (total + H - 200) * C.clamp(k)
    for i, (a, b) in enumerate(TITRY):
        y = y0 + i * step
        if y < -80 or y > H + 80:
            continue
        al = int(255 * C.clamp((y - 40) / 120) * C.clamp((H - 40 - y) / 120))
        if i == 0:
            C.tracked(d, (W / 2) * s, y * s, a, C.font("head", 64 * s), C.WHITE + (al,), 0.3, "ms")
            d.rectangle([(W / 2 - 40) * s, (y + 20) * s, (W / 2 + 40) * s, (y + 23) * s], fill=C.RED + (al,))
            continue
        px1 = fit_px(a.upper(), "head_r", 34, W - 2 * SAFE_X, 0.12)
        px2 = fit_px(b.upper(), "head_l", 24, W - 2 * SAFE_X, 0.2)
        C.tracked(d, (W / 2) * s, y * s, a.upper(), C.font("head_r", px1 * s), C.WHITE + (al,), 0.12, "ms")
        C.tracked(d, (W / 2) * s, (y + 42) * s, b.upper(), C.font("head_l", px2 * s), C.GREY + (al,), 0.2, "ms")
    return C.done(lay)


@scene("93")
def s93(t, dur):
    img = black()
    lays = [schetchik(film_t("93", t), 1.0, px=60, cy=H * 0.5, a=0.18, label_k=0.0), titry(C.seg(t, 1.5, dur - 0.5))]
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.5, fo=1.5, grain_k=0.03, vig=0.3)

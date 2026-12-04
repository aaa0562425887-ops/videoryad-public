#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Эдгар Кейси 2027» — третий отрезок: блоки А6–А8, сцены 46–71."""
import math

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import k
import karta as K
import vfx as V
from core import W, H, SS
from m import SCENES, scene, cue, pod, head, foto_kb, foto_bg
from scenes import fin, bg, xfade, lerp_cy
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, black, fit_px


# ═════════════════════════ 46 · А6 · ДУХ НАРОДА · шкала 1944 · 1991 · пусто ═════════════════════════
@scene("46")
def s46(t, dur):
    c_44 = cue("46", "в том же сорок четвёртом")
    img = bg(51, (11, 11, 13), t, dur)
    lays = list(head("ДУХ НАРОДА", C.seg(t, 0.1, 0.7))) + [pod(k.POD_PERESKAZ, C.seg(t, 0.2, 0.7)),
            k.shkala(C.seg(t, c_44 - 0.2, c_44 + 1.6), [(0.08, "1944"), (0.52, "1991")], empty_from=0.56),
            label("ДАЛЬШЕ — ПУСТО", C.seg(t, c_44 + 1.4, c_44 + 1.9), H * 0.52 + 70, 30, C.GREY, x=W * 0.82, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 47 · первая: задание — обуздать эгоизм ═════════════════════════
@scene("47")
def s47(t, dur):
    c_zad = cue("47", "есть задание")
    c_ego = cue("47", "Обуздать эгоизм")
    img = bg(52, (11, 11, 13), t, dur)
    lays = [pod(k.POD_PERESKAZ, 1.0), label("ПЕРВАЯ", C.seg(t, 0.1, 0.6), H * 0.30, 40, C.GREY_L, track=0.6),
            word("У ЭТОГО НАРОДА ЕСТЬ ЗАДАНИЕ", C.seg(t, c_zad - 0.4, c_zad + 0.2), H * 0.48, 80, "head", C.WHITE, 0.1, rise=20),
            word("ОБУЗДАТЬ ЭГОИЗМ ЗАПАДНОЙ ЦИВИЛИЗАЦИИ", C.seg(t, c_ego, c_ego + 0.6), H * 0.66, 64, "head", C.RED, 0.1, rise=18)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 48 · вторая: власть и флаги сменятся, дух останется ═════════════════════════
@scene("48")
def s48(t, dur):
    c_vl = cue("48", "Власть в России")
    c_fl = cue("48", "Флаги будут")
    c_duh = cue("48", "А дух народа")
    img = bg(53, (11, 11, 13), t, dur)
    lays = [pod(k.POD_PERESKAZ, 1.0), label("ВТОРАЯ", C.seg(t, 0.1, 0.6), H * 0.26, 40, C.GREY_L, track=0.6),
            word("ВЛАСТЬ БУДЕТ МЕНЯТЬСЯ", C.seg(t, c_vl, c_vl + 0.5), H * 0.42, 72, "head", C.GREY_L, 0.1, rise=18),
            word("ФЛАГИ БУДУТ МЕНЯТЬСЯ", C.seg(t, c_fl, c_fl + 0.5), H * 0.56, 72, "head", C.GREY_L, 0.1, rise=18),
            word("ДУХ НАРОДА ОСТАНЕТСЯ ПРЕЖНИМ", C.seg(t, c_duh, c_duh + 0.6), H * 0.74, 80, "head", C.WHITE, 0.1, rise=22),
            red_line(C.seg(t, c_duh + 0.5, c_duh + 1.1), W / 2 - 300, W / 2 + 300, H * 0.74 + 24, 5)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 49 · декабрь 1991 · СССР рассыпается · два полюса ═════════════════════════
@scene("49")
def s49(t, dur):
    c_dek = cue("49", "Декабрь девяносто первого")
    c_net = cue("49", "больше нет")
    c_pol = cue("49", "два полюса")
    c_vot = cue("49", "Вот оно")
    c_krah = cue("49", "Крах коммунизма")

    def a_ussr(tt, d):
        img = k.raspad_word("СССР", C.seg(tt, 0.1, 0.8), C.seg(tt, c_net - c_dek + 0.3, c_net - c_dek + 2.3), px=340, y=H * 0.46)
        lays = [label("ДЕКАБРЬ 1991", C.seg(tt, 0.1, 0.6), H * 0.20, 44, C.GREY_L, track=0.6),
                word("СОВЕТСКОГО СОЮЗА БОЛЬШЕ НЕТ", C.seg(tt, c_net - c_dek + 1.0, c_net - c_dek + 1.6), H * 0.82, 60, "head", C.WHITE, 0.1, rise=16)]
        return C.over(img, *lays).convert("RGB")

    def b_poles(tt, d):
        img = bg(54, (11, 11, 13), tt, d)
        kp = C.seg(tt, 0.0, 1.0)
        lay = C.layer()
        dd = ImageDraw.Draw(lay)
        s = SS
        for x in (W * 0.3, W * 0.7):
            r = 44 * s * C.out_cubic(kp)
            dd.ellipse([x * s - r, H * 0.46 * s - r, x * s + r, H * 0.46 * s + r], fill=C.WHITE + (int(255 * kp),))
        kg = C.seg(tt, c_vot - c_pol, c_vot - c_pol + 1.2)
        if kg > 0:
            dd.ellipse([(W * 0.3 - 44) * s, (H * 0.46 - 44) * s, (W * 0.3 + 44) * s, (H * 0.46 + 44) * s], fill=(40, 40, 44, int(255 * kg)))
        lays = [C.done(lay), pod(k.POD_PERESKAZ, 1.0),
                word("В МИРЕ ИСЧЕЗНУТ ДВА ПОЛЮСА", C.seg(tt, 0.3, 0.9), H * 0.66, 72, "head", C.WHITE, 0.1, rise=18),
                label("ВОТ ОНО · ПРЕДСКАЗАЛ", C.seg(tt, c_vot - c_pol, c_vot - c_pol + 0.5), H * 0.66 + 60, 32, C.GREY_L, track=0.5),
                word("КРАХ КОММУНИЗМА ДО КОНЦА ВЕКА", C.seg(tt, c_krah - c_pol, c_krah - c_pol + 0.6), H * 0.86, 56, "head", C.RED, 0.1, rise=16)]
        return C.over(img, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_ussr), (c_pol - 0.4, b_poles)], dur)
    return fin(fn(tt, d), t, dur, vig=0.3)


# ═════════════════════════ 50 · прочтение позже события ═════════════════════════
@scene("50")
def s50(t, dur):
    c_posle = cue("50", "уже после того")
    c_pro = cue("50", "Прочтение пришло")
    img = bg(55, (11, 11, 13), t, dur)
    lays = [k.shkala(C.seg(t, 0.2, 1.4), [(0.35, "1991"), (0.72, "ПРОЧТЕНИЕ")], empty_from=None),
            label("СОБЫТИЕ", C.seg(t, 0.8, 1.3), H * 0.52 + 70, 30, C.GREY_L, x=SAFE_X + 60 + (W - 2 * SAFE_X - 120) * 0.35, track=0.5),
            word("ПРОЧТЕНИЕ ПРИШЛО ПОЗЖЕ СОБЫТИЯ", C.seg(t, c_pro, c_pro + 0.6), H * 0.80, 64, "head", C.WHITE, 0.1, rise=18)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 51 · поклонники ведут счёт ═════════════════════════
@scene("51")
def s51(t, dur):
    c_dl = cue("51", "счёт у них длинный")
    img = C.over(k.wall(), k.ghost_layer({1: 1.0, 2: 1.0, 3: 1.0, 5: 1.0}, blur=4.0, tone=0.6, a=0.75)).convert("RGB")
    img = k.card_on_wall(img, 1, 1.0, k.page_card_img(k.PAGE1, key="p1"))
    lays = [word("СЧЁТ", C.seg(t, 0.2, 0.8), H * 0.5 + 60, 200, "head", C.WHITE, 0.08, rise=26),
            label("И СЧЁТ У НИХ ДЛИННЫЙ", C.seg(t, c_dl, c_dl + 0.5), H * 0.5 + 150, 36, C.GREY_L, track=0.5)]
    return fin(C.over(img, *lays), t, dur, vig=0.35)


# ═════════════════════════ 52–59 · А7 · СЧЁТ · нумерованные тезисы ═════════════════════════
@scene("52")
def s52(t, dur):
    img = bg(56, (11, 11, 13), t, dur)
    lays = list(head("СЧЁТ", C.seg(t, 0.1, 0.7))) + [pod("так, как его печатают", C.seg(t, 0.3, 0.8))]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


def _list_scene(sid, n):
    def s(t, dur):
        img = bg(56, (11, 11, 13), t, dur, zoom=0.0)
        lays = list(head("СЧЁТ", 1.0)) + [pod("так, как его печатают", 1.0), k.schet_list(n, C.seg(t, 0.1, 0.6))]
        return fin(C.over(img, *lays), t, dur, vig=0.3)
    return s


for _i, _sid in enumerate(["53", "54", "55", "56", "57", "58", "59"]):
    SCENES[_sid] = _list_scene(_sid, _i + 1)


# ═════════════════════════ 60 · ессеи · Кумран ═════════════════════════
@scene("60")
def s60(t, dur):
    c_kum = cue("60", "Кумранские свитки")
    c_dva = cue("60", "Через два года")
    img = foto_kb("qumran_cave4_loc.jpg", t, dur, k.CAP_QUMRAN, zoom=0.07, cx=0.5, cy=0.5, bw=True)
    lays = [word("КУМРАН · 1947", C.seg(t, c_kum, c_kum + 0.5), H * 0.86, 72, "head", C.WHITE, 0.1, rise=18),
            label("ЧЕРЕЗ ДВА ГОДА ПОСЛЕ ЕГО СМЕРТИ", C.seg(t, c_dva, c_dva + 0.5), H * 0.86 + 56, 30, C.GREY_L, track=0.4)]
    return fin(C.over(img, *lays), t, dur, vig=0.25)


# ═════════════════════════ 61 · Бимини ═════════════════════════
@scene("61")
def s61(t, dur):
    c_68 = cue("61", "В шестьдесят восьмом ныряльщики")
    c_dor = cue("61", "дорога Бимини")
    img = foto_kb("bimini_island.jpg", t, dur, k.CAP_BIMINI, zoom=0.08, cx=0.5, cy=0.5, bw=False)
    img = C.fade(img, 0.85)
    lays = [k.pulse(K.Okno(lon=(0, 1), lat=(0, 1)), "Бимини", t, 0.0),
            word("БИМИНИ", C.seg(t, 0.3, 0.9), H * 0.86, 72, "head", C.WHITE, 0.1, rise=18),
            label("РОВНАЯ ПОЛОСА КАМЕННЫХ ПЛИТ НА ДНЕ · 1968", C.seg(t, c_68, c_68 + 0.6), H * 0.86 + 56, 30, C.GREY_L, track=0.4),
            word("«ДОРОГА БИМИНИ»", C.seg(t, c_dor, c_dor + 0.5), H * 0.86, 72, "head", C.WHITE, 0.1, rise=18) if t >= c_dor else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.25)


# ═════════════════════════ 62 · семь пунктов и два случая · точная дата ═════════════════════════
@scene("62")
def s62(t, dur):
    c_prov = cue("62", "Каждый мы проверим")
    c_gr = cue("62", "самая громкая")
    c_data = cue("62", "точная дата")
    img = bg(57, (11, 11, 13), t, dur)
    lays = [k.schet_list(7, 1.0, px=36, y=150),
            label("СЕМЬ ПУНКТОВ И ДВА СЛУЧАЯ", C.seg(t, 0.2, 0.8), H * 0.88, 34, C.GREY_L, track=0.5),
            label("КАЖДЫЙ МЫ ПРОВЕРИМ", C.seg(t, c_prov, c_prov + 0.5), H * 0.88 + 46, 30, C.RED, track=0.5),
            word("ТА, У КОТОРОЙ БЫЛА ТОЧНАЯ ДАТА", C.seg(t, c_data - 0.6, c_data), H * 0.5 + 40, 64, "head", C.WHITE, 0.1, x=W * 0.68, rise=18) if t >= c_gr else None]
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 63 · А8 · 20 МАРТА 2026 · карта: Бимини · Юкатан · Гиза ═════════════════════════
@scene("63")
def s63(t, dur):
    c_bim = cue("63", "У островов Бимини")
    c_yuk = cue("63", "На Юкатане")
    c_eg = cue("63", "И в Египте")
    base = k.map_base(k.WORLD3, "Egypt", key="w3", light=2.0)
    img = C.kb(base, t / max(dur, 1), 0.05, 0.5, 0.5)
    lays = list(head("20 МАРТА 2026", C.seg(t, 0.1, 0.7))) + [pod("чтения 1933 года", C.seg(t, 0.3, 0.8))]
    names = []
    for wrd, city, c in (("Бимини", "Бимини", c_bim), ("Юкатан", "Юкатан", c_yuk), ("Гиза", "Гиза", c_eg)):
        kk = C.seg(t, c, c + 0.6)
        if kk > 0:
            lays.append(k.pulse(k.WORLD3, city, t, kk))
            names.append(city)
    if names:
        lays.append(K.city_layer(names, 1.0, okno=k.WORLD3, px=32))
    lays.append(word("ТРИ ХРАНИЛИЩА", C.seg(t, c_bim - 1.0, c_bim - 0.4), H * 0.88, 64, "head", C.WHITE, 0.1, rise=18))
    lays.append(label("КАРТА УСЛОВНА", 1.0, H - 60, 22, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4))
    return fin(C.over(img, *[l for l in lays if l is not None]), t, dur, vig=0.3)


# ═════════════════════════ 64 · Сфинкс · правая лапа обведена ═════════════════════════
@scene("64")
def s64(t, dur):
    c_zal = cue("64", "Зал записей")
    c_lapa = cue("64", "правой лапы")
    img = bg(60, (11, 11, 13), t, dur)
    cw = 760
    card = k.foto_card("sphinx_34_single.jpg", C.seg(t, 0.1, 0.9), t, cx=W * 0.5, cy=H * 0.5, w=cw, cap="Сфинкс, Гиза, 1930-е", bw=True, rot=0.0)
    kl = C.seg(t, c_lapa, c_lapa + 0.9)
    lays = [card, C.caption(*k.CAP_SPHINX, k=C.seg(t, 0.6, 1.2)),
            word("ЗАЛ ЗАПИСЕЙ", C.seg(t, c_zal, c_zal + 0.5), H * 0.5 + 40, 72, "head", C.WHITE, 0.1, x=W * 0.82, rise=18)]
    if kl > 0:
        # правая лапа Сфинкса — слева от зрителя: положение в долях снимка (0,37; 0,74), снимок в карточке шириной cw
        im = C.foto("sphinx_34_single.jpg")
        ch = int(im.size[1] * cw / im.size[0])
        card_w, card_h = cw + 40, ch + 40 + 52
        px_ = W * 0.5 - card_w / 2 + 20 + 0.37 * cw
        py_ = H * 0.5 - card_h / 2 + 20 + 0.745 * ch
        g = C.layer()
        dg = ImageDraw.Draw(g)
        s = SS
        ang = int(360 * C.out_cubic(kl))
        dg.arc([(px_ - 120) * s, (py_ - 55) * s, (px_ + 120) * s, (py_ + 55) * s], start=-90, end=-90 + ang, fill=C.RED + (255,), width=6 * s)
        lays.append(C.done(g))
        lays.append(label("ВХОД СО СТОРОНЫ ПРАВОЙ ЛАПЫ", C.seg(t, c_lapa + 0.6, c_lapa + 1.1), H * 0.5 + 110, 26, C.GREY_L, x=W * 0.80, track=0.3))
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 65 · осень 2025 · дата · «в трансе» ═════════════════════════
@scene("65")
def s65(t, dur):
    c_data = cue("65", "Двадцатое марта")
    c_ravn = cue("65", "День весеннего")
    c_plan = cue("65", "планеты встанут")
    c_trans = cue("65", "увидел в трансе")
    img = bg(58, (11, 11, 13), t, dur)
    lays = [label("ОСЕНЬ 2025 · У ИСТОРИИ ПОЯВЛЯЕТСЯ ДАТА", C.seg(t, 0.2, 0.8), H * 0.22, 34, C.GREY_L, track=0.5),
            word("20 МАРТА 2026", C.seg(t, c_data, c_data + 0.6), H * 0.50, 170, "head", C.WHITE, 0.06, rise=30),
            label("ДЕНЬ ВЕСЕННЕГО РАВНОДЕНСТВИЯ", C.seg(t, c_ravn, c_ravn + 0.5), H * 0.50 + 80, 36, C.GREY_L, track=0.5),
            label("ПИШУТ: ПЛАНЕТЫ ВСТАНУТ ОСОБЫМ ОБРАЗОМ, И ЗАЛ ОТКРОЕТСЯ", C.seg(t, c_plan, c_plan + 0.6), H * 0.72, 30, C.GREY_L, track=0.4),
            word("«ЭТО КЕЙСИ УВИДЕЛ В ТРАНСЕ»", C.seg(t, c_trans - 0.5, c_trans + 0.1), H * 0.86, 60, "head", C.RED, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 66 · заголовки на разных языках ═════════════════════════
SHOTS66 = [("shot_tyla.png", "Tyla", "14 октября 2025"), ("shot_unian.png", "УНИАН", "19 октября 2025"),
           ("shot_life.png", "Life.ru", "20 октября 2025"), ("shot_rambler_cia.png", "Рамблер", "2026")]


@scene("66")
def s66(t, dur):
    c_des = cue("66", "по десяткам сайтов")
    c_pod = cue("66", "под рукой")
    u = C.smoother(C.clamp(t / max(dur, 0.1)))
    base = k.space_bg(t, dur)
    pitch, dist = 3.0, 2.9
    lays = [k.floor_layer(t, pitch, dist, -0.56, a=1.0)]
    shift = C.lerp(1.2, -1.2, u)
    for i, (name, title, sub) in enumerate(SHOTS66):
        kk = C.seg(t, 0.2 + i * 0.5, 0.9 + i * 0.5)
        if kk <= 0:
            continue
        ox = (i - 1.5) * 1.95 + shift
        lays.append(k.panel3d(k.shot_img(name, size=(1600, 900), top=0), t, yaw=8.0, pitch=pitch, dist=dist, title=title, sub=sub, a=C.clamp(kk * 2), ox=ox))
    lays.append(k.dust_layer(t, a=0.8))
    img = C.vignette(C.over(base, *lays).convert("RGB"), 0.3)
    lays2 = [word("ДАТА РАЗЛЕТАЕТСЯ ПО ДЕСЯТКАМ САЙТОВ", C.seg(t, c_des - 0.5, c_des + 0.1), H * 0.90, 56, "head", C.WHITE, 0.1, rise=16),
             C.caption("снимки страниц", "октябрь 2025", "Tyla · УНИАН · Life.ru · Рамблер", k=C.seg(t, 1.0, 1.6))]
    return fin(C.over(img, *lays2), t, dur, vig=0.0)


# ═════════════════════════ 67 · документ ЦРУ · «храм под Сфинксом» ═════════════════════════
@scene("67")
def s67(t, dur):
    c_cru = cue("67", "документе ЦРУ")
    c_slova = cue("67", "стоят слова")
    km = C.seg(t, c_slova, c_slova + 0.8)
    img = k.panel_scene(k.cia_panel_img(km), t, dur, "ЦРУ · опись негативов", "форма 1952 · рассекречено 1999",
                        fly=(26.0, 3.1, 8.0, 2.65), k_in=C.seg(t, 0.0, 0.6), back=k.PAGE1, back_key="p1")
    lays = [C.caption(*k.CAP_CIA, k=C.seg(t, 1.0, 1.6)),
            word("«ХРАМ ПОД СФИНКСОМ»", C.seg(t, c_slova + 0.6, c_slova + 1.2), H * 0.90, 64, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.0, fi=0.4)


# ═════════════════════════ 68 · радар · второй Сфинкс ═════════════════════════
@scene("68")
def s68(t, dur):
    c_vt = cue("68", "второго Сфинкса")
    img = k.panel_scene(k.shot_img("shot_ao_sphinx.png", top=0), t, dur, "Ancient Origins", "«второй Сфинкс»",
                        fly=(10.0, 2.7, 6.0, 2.62), back=k.PAGE1, back_key="p1")
    lays = [pod("пишут", C.seg(t, 0.3, 0.8)), word("«ВТОРОЙ СФИНКС»", C.seg(t, c_vt - 0.3, c_vt + 0.3), H * 0.90, 64, "head", C.WHITE, 0.1, rise=16),
            C.caption("ancient-origins.net", "снимок страницы", "«будто бы нашёл радар»", k=C.seg(t, 0.8, 1.4))]
    return fin(C.over(img, *lays), t, dur, vig=0.0)


# ═════════════════════════ 69 · звезда Регул ═════════════════════════
@scene("69")
def s69(t, dur):
    c_reg = cue("69", "звезде Регул")
    c_lva = cue("69", "каменного льва")
    img = foto_kb("sphinx_loc_17964.jpg", t, dur, k.CAP_SPHINX, zoom=0.06, cx=0.55, cy=0.45, bw=True)
    img = C.fade(img, 0.45)
    kz = C.seg(t, c_reg, c_reg + 1.0)
    lays = [pod("пишут", C.seg(t, 0.3, 0.8))]
    if kz > 0:
        g = C.layer()
        dg = ImageDraw.Draw(g)
        s = SS
        x, y = W * 0.22, H * 0.28
        r = (6 + 4 * (0.5 + 0.5 * math.sin(t * 2.0))) * s * kz
        dg.ellipse([x * s - r, y * s - r, x * s + r, y * s + r], fill=C.WHITE + (255,))
        for rr in (22, 44):
            dg.ellipse([x * s - rr * s, y * s - rr * s, x * s + rr * s, y * s + rr * s], outline=C.WHITE + (int(90 * kz),), width=2 * s)
        lays.append(C.done(g))
        lays.append(label("РЕГУЛ", kz, y + 80, 34, C.GREY_L, x=x, track=0.6))
    lays.append(word("ЗВЕЗДА ПЕРЕД ВЗГЛЯДОМ КАМЕННОГО ЛЬВА", C.seg(t, c_lva - 0.8, c_lva - 0.2), H * 0.88, 56, "head", C.WHITE, 0.1, rise=16))
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 70 · календарь · 20 марта наступило ═════════════════════════
@scene("70")
def s70(t, dur):
    c_nast = cue("70", "наступило")
    img = bg(59, (11, 11, 13), t, dur)
    lays = [k.kalendar(C.seg(t, 0.1, 0.9), C.seg(t, 0.9, 1.9)),
            word("ДВАДЦАТОЕ МАРТА НАСТУПИЛО", C.seg(t, c_nast - 0.3, c_nast + 0.4), H * 0.92, 56, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.3)


# ═════════════════════════ 71 · соберём стену целиком ═════════════════════════
@scene("71")
def s71(t, dur):
    c_st = cue("71", "соберём всю стену")
    kw = C.seg(t, c_st - 0.5, c_st + 1.6)
    img = C.over(k.wall(), k.ghost_layer({n: 1.0 for n in range(1, 6)}, blur=4.0 - 3.0 * kw, tone=0.6 + 0.3 * kw, a=0.75 + 0.25 * kw)).convert("RGB")
    lays = [label("ЧТО БЫЛО ДАЛЬШЕ — КОГДА ДОЙДЁМ ДО ПРОВЕРКИ", C.seg(t, 0.2, 0.8), H * 0.12, 34, C.GREY_L, track=0.5),
            word("ВСЯ СТЕНА ЦЕЛИКОМ", C.seg(t, c_st, c_st + 0.6), H * 0.92, 56, "head", C.WHITE, 0.1, rise=16)]
    return fin(C.over(img, *lays), t, dur, vig=0.35, fo=0.6)

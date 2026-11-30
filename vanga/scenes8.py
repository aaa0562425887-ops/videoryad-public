#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Блок 11 «КТО НА САМОМ ДЕЛЕ ПРИЕЗЖАЛ» (таблица РАССКАЗ / ДОКУМЕНТ, штампы) и блок 12 «ВОСЬМОЙ И ДВАДЦАТЬ СЕДЬМОЙ. ОТВЕТ» —
сцены 122-135 (восьмой кусок). Голос planeta1112, реплики по словам абзаца (cue)."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import karta as K
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, fit_px, black
from scenes import scene, NOVA
from scenes2 import act, foto_kb, HRON, date_card, V0
from scenes4 import source_tag, bottom_shade
from scenes5 import typed_lines, lineyka, UKR, KREML, SROKI, LY
from scenes7 import dry_bg, PORTRETY, portret_k

# портреты к строкам таблицы (его замечание 30.11 п.7: при Брежневе и Ельцине — их фото, хотя бы кратко)
PORTRETY.update({
    "brezhnev_p": ("hronika/brezhnev_portrait.jpg", ["Леонид Брежнев", "фото В. Мусаэльяна · Anefo", "Nationaal Archief · CC0"]),
    "yeltsin_p": ("hronika/yeltsin_portrait_1990s.jpg", ["Борис Ельцин · 1990-е", "kremlin.ru · CC BY 4.0"]),
    "hitler_p": ("hronika/Hitler_Portrait_Bundesarchiv_S62600.jpg", ["Гитлер · 1941–1943", "Bundesarchiv, Bild 183", "CC BY-SA 3.0 de"]),
})

PARA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "golos", "planeta1112", "planeta1112.txt"),
            encoding="utf-8").read().strip().split("\n\n")
PSID = {"122": 0, "123": 1, "124": 2, "125": 3, "126": 4, "127": 5, "128": 6, "129": 7, "130": 8, "131": 9, "132": 10, "133": 11, "134": 12, "135": 13}


def cue(sid, words, end=False):
    sc = C.scene_info(sid)
    p = PARA[PSID[sid]]
    i = p.find(words)
    assert i >= 0, (sid, words)
    if end:
        i += len(words)
    return sc["insert"] + (i / len(p)) * (sc["voice_end"] - sc["voice_start"])


# ─────────────────────────── штамп (приём Верицы) ───────────────────────────
_shtamp = {}


def shtamp(text, k, cx, cy, angle=-8.0, color=C.RED, px=84):
    """штамп: прилетает с высоты (масштаб 1,8→1), бьёт, краска с пропусками"""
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


# ─────────────────────────── таблица РАССКАЗ / ДОКУМЕНТ ───────────────────────────
ROWS = [("Брежнев", "сцена на две минуты · одна книга", "нет документа"),
        ("Ельцин", "посланник · рассказ одного человека", "нет документа"),
        ("Гитлер", "«не трогай Россию» · легенда", "нет документа"),
        ("Царь Борис", "визит и дата · книга племянницы, 1989", "нет документа"),
        ("Сталин", "тюрьма за пророчество", "нет первоисточника"),
        ("Живкова", "среды · милиция · телефон · асфальт", "свидетели")]
ROW_Y0, ROW_H = 250, 118


def tablica(k_head, rows_k, stamps_k, dim=1.0):
    """rows_k — степень появления каждой строки; stamps_k — удар штампа по строке (0…1); штамп последней — белый «СВИДЕТЕЛИ»"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    A = lambda a: int(255 * C.clamp(a) * dim)
    xl, xm, xr = SAFE_X, W * 0.56, W - SAFE_X
    if k_head > 0:
        a = A(k_head)
        C.tracked(d, xl * s, (ROW_Y0 - 40) * s, "РАССКАЗ", C.font("head", 40 * s), C.WHITE + (a,), 0.12, "ls")
        C.tracked(d, xm * s, (ROW_Y0 - 40) * s, "ДОКУМЕНТ", C.font("head", 40 * s), C.WHITE + (a,), 0.12, "ls")
        d.line([(xl * s, (ROW_Y0 - 22) * s), (xr * s, (ROW_Y0 - 22) * s)], fill=C.RED + (a,), width=3 * s)
    for i, (name, story, doc) in enumerate(ROWS):
        k = rows_k[i] if i < len(rows_k) else 0.0
        if k <= 0:
            continue
        y = ROW_Y0 + i * ROW_H
        a = A(k)
        d.line([(xl * s, (y + ROW_H - 16) * s), (xr * s, (y + ROW_H - 16) * s)], fill=(70, 68, 64, a), width=1 * s)
        C.tracked(d, xl * s, (y + 44) * s, name.upper(), C.font("head", 40 * s), C.WHITE + (a,), 0.08, "ls")
        C.tracked(d, xl * s, (y + 80) * s, story.upper(), C.font("head_l", 22 * s), C.GREY + (a,), 0.22, "ls")
    out = C.done(lay)
    for i, (name, story, doc) in enumerate(ROWS):
        ks = stamps_k[i] if i < len(stamps_k) else 0.0
        if ks <= 0:
            continue
        y = ROW_Y0 + i * ROW_H
        col = C.WHITE if doc == "свидетели" else C.RED
        st = shtamp(doc.upper(), ks, xm + 300, y + 50, angle=-6.0 if i % 2 == 0 else 5.0, color=col, px=40)
        if st is not None:
            st = C.alpha(st, dim) if dim < 1 else st
            out = Image.alpha_composite(out, st)
    return out


def rows_done(n):
    return [1.0] * n


# ═════════════════════════ 122 · теперь гости · таблица ═════════════════════════
@scene("122")
def s122(t, dur):
    img = dry_bg(t, dur, 90)
    lays = [label("ЧАСТЬ ВТОРАЯ · КТО НА САМОМ ДЕЛЕ ПРИЕЗЖАЛ", C.seg(t, 0.1, 0.5), 150, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            tablica(C.seg(t, 0.4, 1.0), [], []),
            word("ТЕПЕРЬ ГОСТИ", C.seg(t, cue("122", "Теперь"), cue("122", "Теперь") + 0.5), H * 0.6, 110, "head", C.WHITE, 0.12, rise=26)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


def row_scene(sid, n, c_row, c_stamp, extra=None, foto=None):
    """строка таблицы + штамп; foto — ключ PORTRETY: отпечаток справа внизу держится от появления строки до удара штампа,
    потом уходит (на его месте ложится штамп следующей строки)"""
    def f(t, dur):
        img = dry_bg(t, dur, 90 + n)
        rk = rows_done(n - 1) + [C.seg(t, c_row(t), c_row(t) + 0.5)] + [0.0] * (6 - n)
        ks = C.seg(t, c_stamp(t), c_stamp(t) + 0.45)
        sk = [1.0] * (n - 1) + [ks] + [0.0] * (6 - n)
        lays = [tablica(1.0, rk, sk)]
        if foto is not None:
            pt = portret_k(foto, 400, 500, bw=True, cy_crop=0.12)
            if pt is not None:
                lays.append(V.portret_layer(pt, W * 0.78, H * 0.70, C.seg(t, c_row(t) + 0.2, c_row(t) + 0.9), ang=-3.0 if n % 2 else 3.0, a=1 - C.seg(t, c_stamp(t) - 0.5, c_stamp(t) - 0.05)))
        if extra:
            lays += extra(t, dur)
        return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)
    return f


# 123 Брежнев
@scene("123")
def s123(t, dur):
    def extra(t, dur):
        c_il = cue("123", "А Илюмжинов")
        return [source_tag("по словам Кирсана Илюмжинова", C.seg(t, c_il, c_il + 0.4), H - 60),
                label("НИ БРЕЖНЕВ, НИ ГОРБАЧЁВ С НЕЙ НЕ ВСТРЕЧАЛИСЬ", C.seg(t, cue("123", "ни Брежнев"), cue("123", "ни Брежнев") + 0.4), H - 110, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
    return row_scene("123", 1, lambda t: 0.1, lambda t: cue("123", "Документов о визите нет"), extra, foto="brezhnev_p")(t, dur)


@scene("124")
def s124(t, dur):
    def extra(t, dur):
        return [label("ВЕСЬ ЭПИЗОД — ОТ ОДНОГО ЧЕЛОВЕКА", C.seg(t, cue("124", "от одного"), cue("124", "от одного") + 0.4), H - 110, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
    return row_scene("124", 2, lambda t: 0.1, lambda t: cue("124", "Приезжал посланник"), extra, foto="yeltsin_p")(t, dur)


@scene("125")
def s125(t, dur):
    def extra(t, dur):
        return [label("1943 · СТАВКА В ВОСТОЧНОЙ ПРУССИИ", C.seg(t, cue("125", "В сорок третьем"), cue("125", "В сорок третьем") + 0.4), H - 110, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                label("ДАЖЕ ПЛЕМЯННИЦА О ТАКОМ ГОСТЕ НЕ ПИШЕТ", C.seg(t, cue("125", "даже её племянница"), cue("125", "даже её племянница") + 0.4), H - 66, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3)]
    return row_scene("125", 3, lambda t: 0.1, lambda t: cue("125", "Следов поездки"), extra, foto="hitler_p")(t, dur)


@scene("126")
def s126(t, dur):
    def extra(t, dur):
        c46 = cue("126", "сорок шесть")
        lays = [label("ДЕНЬ СМЕРТИ — ФАКТ · ВИЗИТ И ДАТА — КНИГА ПЛЕМЯННИЦЫ", C.seg(t, cue("126", "Визит"), cue("126", "Визит") + 0.4), H - 110, 32, C.WHITE, x=SAFE_X, anchor="ls", track=0.3)]
        if C.seg(t, c46, c46 + 0.1) > 0:
            lays.append(C.big_number("46 ЛЕТ", None, "после смерти царя", C.seg(t, c46, c46 + 0.8), cx=W * 0.80, cy=H - 150, px=80, count_from=0, rings=False))
        return lays
    return row_scene("126", 4, lambda t: 0.1, lambda t: cue("126", "знаем только"), extra)(t, dur)


@scene("127")
def s127(t, dur):
    return row_scene("127", 5, lambda t: 0.1, lambda t: cue("127", "Первоисточника"))(t, dur)


# ═════════════════════════ 128 · запись настоящая · воспоминание о пророчестве ═════════════════════════
@scene("128")
def s128(t, dur):
    c_gol, c_tolko, c_ne, c_vosp = cue("128", "Голос её"), cue("128", "Только сделана"), cue("128", "Это не пророчество"), cue("128", "Это воспоминание")

    def a_v1(tt, d):
        fr = V.vanga("v1r", V0, tt, 13.3, push=0.02, hand=1.6, k_grade=0.75, **NOVA)
        lays = [C.caption("Ванга", "запись беседы с проф. Шипковенски", "фильм Nova «Ванга: между два свята»", k=C.seg(tt, 0.2, 0.7)),
                label("ЗАПИСЬ СДЕЛАНА СПУСТЯ ДЕСЯТИЛЕТИЯ ПОСЛЕ ВОЙНЫ", C.seg(tt, 0.3, 0.8), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.3, 0.8), SAFE_X, SAFE_X + 70, 164, 3),
                label("ГОЛОС ЕЁ · ЗАПИСЬ НАСТОЯЩАЯ", C.seg(tt, c_gol, c_gol + 0.4), H * 0.80, 36, C.WHITE)]
        return flash(C.over(V.top_shade(bottom_shade(fr, 320, 0.45), 260, 0.5), *lays).convert("RGB"), tt, 0.08, 0.35)

    def b_vosp(tt, d):
        img = dry_bg(tt, d, 97)
        k1 = C.seg(tt, 0.0, 0.5)
        k2 = C.seg(tt, c_vosp - c_ne, c_vosp - c_ne + 0.6)
        lays = [word("НЕ ПРОРОЧЕСТВО НА ПЛЁНКЕ", k1 * (1 - 0.5 * k2), H * 0.42, 80, "head", C.GREY, 0.12, rise=22),
                word("ВОСПОМИНАНИЕ О ПРОРОЧЕСТВЕ", k2, H * 0.42 + 120, 90, "head", C.WHITE, 0.12, rise=24)]
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_v1), (c_ne, b_vosp)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 129 · что остаётся: Живкова · свидетели ═════════════════════════
@scene("129")
def s129(t, dur):
    c_zh, c_sv = cue("129", "Дочь Живкова"), cue("129", "Здесь свидетелей")

    def extra(t, dur):
        return [label("МИЛИЦИЯ У КАЛИТКИ · ТЕЛЕФОН · АСФАЛЬТ", C.seg(t, cue("129", "Милиция"), cue("129", "Милиция") + 0.4), H - 90, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                label("СВИДЕТЕЛЕЙ МНОГО, И ОНИ ГОВОРЯТ ОДНО И ТО ЖЕ", C.seg(t, c_sv, c_sv + 0.4), H - 48, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3)]
    return row_scene("129", 6, lambda t: c_zh, lambda t: c_sv, extra)(t, dur)


# ═════════════════════════ 130 · восьмой: пересказ · эфира не нашли · линейки с вопросами ═════════════════════════
def q_lines(t, kq, dim=1.0, blink=0.0):
    ks_ukr = [1.0] * 7
    lays = [lineyka(UKR, ks_ukr, LY[1], "СЧЁТ ПЕРВЫЙ · УКРАИНА", 1.0, ("q", kq, None), dim=dim, t=t),
            lineyka(KREML, [1.0] * 7, LY[2], "СЧЁТ ВТОРОЙ · КРЕМЛЬ", 1.0, ("q", kq, None), dim=dim, t=t),
            lineyka(SROKI, [1.0] * 7, LY[3], "СЧЁТ ТРЕТИЙ · СРОКИ", 1.0, ("q", kq, None), dim=dim, t=t)]
    if blink > 0:
        # клетка «Турчинов» (5-я в первой линейке) мигает — исполняющий обязанности
        gap = 14
        cw = (W - 2 * SAFE_X - 7 * gap) / 8
        x0 = SAFE_X + 4 * (cw + gap)
        y0 = LY[1] - 52
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        a = int(255 * blink * (0.5 + 0.5 * math.sin(t * 6.0)))
        d.rectangle([x0 * SS, y0 * SS, (x0 + cw) * SS, (y0 + 104) * SS], outline=C.RED + (a,), width=4 * SS)
        lays.append(C.done(lay))
    return lays


@scene("130")
def s130(t, dur):
    c_per, c_efir, c_net = cue("130", "в пересказе"), cue("130", "Эфира"), cue("130", "её нет")
    img = dry_bg(t, dur, 98)
    lays = q_lines(t, C.seg(t, 0.3, 1.0), dim=0.75)
    lays += [label("ВОСЬМОЙ · ФРАЗА ИЗВЕСТНА В ПЕРЕСКАЗЕ", C.seg(t, c_per - 0.8, c_per - 0.4), H * 0.12, 36, C.WHITE),
             label("ЭФИРА, ГДЕ ОНА ПРОЗВУЧАЛА ВПЕРВЫЕ, МЫ НЕ НАШЛИ", C.seg(t, c_efir, c_efir + 0.4), H * 0.12 + 46, 30, C.GREY),
             label("В БОЛЬШОЙ ЗАПИСИ КОСТОРНОГО ЕЁ НЕТ", C.seg(t, c_net - 1.0, c_net - 0.6), H * 0.12 + 86, 30, C.GREY)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("131")
def s131(t, dur):
    c_tri, c_sosh, c_lub, c_io = cue("131", "три способа"), cue("131", "все три сошлись"), cue("131", "любой счёт"), cue("131", "исполняющего")
    img = dry_bg(t, dur, 99)
    lays = q_lines(t, 1.0, dim=0.75, blink=C.seg(t, c_io - 1.5, c_io - 1.0))
    lays += [label("ТРИ СПОСОБА СЧЁТА — И ВСЕ ТРИ СОШЛИСЬ", C.seg(t, c_sosh - 0.5, c_sosh - 0.1), H * 0.12, 36, C.WHITE),
             word("ПОД СЛОВО БЕЗ ИМЕНИ ПОДОЙДЁТ ЛЮБОЙ СЧЁТ", C.seg(t, c_lub - 1.0, c_lub - 0.5), H * 0.12 + 70, 50, "head", C.WHITE, 0.1, rise=18),
             label("СЧИТАТЬ ЛИ ИСПОЛНЯЮЩЕГО ОБЯЗАННОСТИ?", C.seg(t, c_io - 1.0, c_io - 0.6), H * 0.12 + 130, 30, C.RED)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 132 · киевская версия · закон 3894-IX ═════════════════════════
# снимок страницы закона — zakon.rada.gov.ua/laws/show/3894-20/print через Wayback Machine (снимок 20.04.2025; сам сайт из облака отдаёт 504), его замечание 30.11 п.8
V.SHOTS.update({"zakon": ("shot_zakon.png", "ЗАКОН УКРАИНЫ № 3894-IX", "20 августа 2024 · в силе с 23 сентября 2024", "Про захист конституційного ладу у сфері діяльності релігійних організацій", "")})
V.SHOT_VIEW.update({"zakon": (430, 780)})


@scene("132")
def s132(t, dur):
    c_prav, c_20, c_zak, c_23, c_ne = cue("132", "подъём православной"), cue("132", "двадцатого августа"), cue("132", "приняли закон"), cue("132", "С двадцать третьего"), cue("132", "Версии не складываются")

    def a_prav(tt, d):
        img = dry_bg(tt, d, 100)
        lays = [label("И ЕЩЁ О КИЕВСКОЙ ВЕРСИИ", C.seg(tt, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
                word("ПОДЪЁМ ПРАВОСЛАВНОЙ СТРАНЫ", C.seg(tt, c_prav - 0.3, c_prav + 0.2), H * 0.46, 86, "head", C.WHITE, 0.12, rise=24),
                label("ОБЕЩАЮТ ТЕ ЖЕ ПЕРЕСКАЗЫ", C.seg(tt, c_prav + 0.5, c_prav + 0.9), H * 0.46 + 60, 34, C.GREY)]
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    def b_zakon(tt, d):
        img = dry_bg(tt, d, 101)
        kc = C.seg(tt, 0.0, 0.8)
        lays = [K.date_tag("20 АВГУСТА 2024", C.seg(tt, 0.1, 0.5), sub="Киев"),
                V.card_layer(V.page_card("zakon", (1100, 660)), W * 0.31, H * 0.56 - (1 - C.out_cubic(kc)) * 40, scale=0.9, tilt=0.0, rot=-1.5, a=kc),
                label("ЗАКОН УКРАИНЫ № 3894-IX", C.seg(tt, c_zak - c_20, c_zak - c_20 + 0.4), H * 0.36, 40, C.WHITE, x=W * 0.75),
                label("О ЗАПРЕТЕ РЕЛИГИОЗНЫХ ОРГАНИЗАЦИЙ,", C.seg(tt, c_zak - c_20 + 0.4, c_zak - c_20 + 0.8), H * 0.36 + 56, 28, C.GREY, x=W * 0.75),
                label("СВЯЗАННЫХ С РУССКОЙ ПРАВОСЛАВНОЙ ЦЕРКОВЬЮ", C.seg(tt, c_zak - c_20 + 0.4, c_zak - c_20 + 0.8), H * 0.36 + 98, 28, C.GREY, x=W * 0.75),
                label("В СИЛЕ С 23 СЕНТЯБРЯ 2024", C.seg(tt, c_23 - c_20, c_23 - c_20 + 0.4), H * 0.36 + 164, 34, C.RED, x=W * 0.75)]
        return flash(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), tt, 0.08, 0.3)

    def c_ne_skl(tt, d):
        img = dry_bg(tt, d, 102)
        return C.grain(C.over(img, word("ВЕРСИИ НЕ СКЛАДЫВАЮТСЯ ДАЖЕ ДРУГ С ДРУГОМ", C.seg(tt, 0.0, 0.5), H * 0.5 + 20, 64, "head", C.WHITE, 0.1, rise=22)).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_prav), (c_20 - 0.3, b_zakon), (c_ne, c_ne_skl)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 133 · главный ответ · цифры гаснут до белого ═════════════════════════
@scene("133")
def s133(t, dur):
    c_gl, c_ob = cue("133", "главный"), cue("133", "обещали")
    kw = C.seg(t, 0.3, 2.0)   # красный → белый
    col = tuple(int(C.lerp(a, b, kw)) for a, b in zip(C.RED, C.WHITE))
    img = C.over(black(), V.cifry(1.0, t, a=1.0, glow=0.8 * (1 - 0.6 * kw), color=col)).convert("RGB")
    lays = [label("ТЕПЕРЬ ГЛАВНЫЙ ОТВЕТ", C.seg(t, c_gl - 0.4, c_gl), H * 0.84, 40, C.WHITE),
            label("ТОТ, КОТОРЫЙ МЫ ОБЕЩАЛИ", C.seg(t, c_ob, c_ob + 0.4), H * 0.84 + 50, 30, C.GREY)]
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.0)


@scene("134")
def s134(t, dur):
    c_q = cue("134", "Что Ванга")
    img = black()
    lays = typed_lines(["Что Ванга предсказала России и Путину", "на две тысячи двадцать седьмой год?"], [C.seg(t, c_q, c_q + 1.8), C.seg(t, c_q + 1.7, c_q + 3.2)], t, x=SAFE_X + 60, y0=H * 0.42, px=70, step=100)
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.0)


@scene("135")
def s135(t, dur):
    c1, c2, c3, c4 = cue("135", "Ни одной записи"), cue("135", "Ни одного свидетеля"), cue("135", "Всё, что вы"), cue("135", "Другими людьми")
    img = black()
    lays = [word("НИ ОДНОЙ ЗАПИСИ", C.seg(t, c1, c1 + 0.5), H * 0.30, 80, "head", C.WHITE, 0.12, rise=22),
            word("НИ ОДНОГО СВИДЕТЕЛЯ", C.seg(t, c2, c2 + 0.5), H * 0.30 + 110, 80, "head", C.WHITE, 0.12, rise=22),
            label("КОТОРЫЙ СЛЫШАЛ БЫ ОТ НЕЁ ЭТО ИМЯ И ЭТОТ ГОД", C.seg(t, c2 + 0.8, c2 + 1.2), H * 0.30 + 170, 30, C.GREY),
            label("ВСЁ ПОД ЗАГОЛОВКОМ «ВАНГА О ДВАДЦАТЬ СЕДЬМОМ» НАПИСАНО ПОСЛЕ ЕЁ СМЕРТИ", C.seg(t, c3 + 0.6, c3 + 1.0), H * 0.68, 32, C.WHITE),
            word("ДРУГИМИ ЛЮДЬМИ", C.seg(t, c4, c4 + 0.5), H * 0.68 + 110, 100, "head", C.RED, 0.14, rise=26)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.03), t, dur, fi=0.0, fo=0.8, grain_k=0.0, vig=0.0)

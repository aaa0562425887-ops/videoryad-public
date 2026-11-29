#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Блок 7 «А ЕСЛИ ЕГО УЖЕ НЕТ» (слух, тёмный экран, портретов нет) и блок 8 «2027» — сцены 85-104 (шестой кусок).
Реплики — по словам абзаца (scenes5.cue), тайминг до озвучки расчётный."""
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
from scenes import scene, EURASIA
from scenes2 import act, foto_kb, HRON
from scenes4 import source_tag, bottom_shade
from scenes5 import ko_okno, KO, typed_lines, bg6, CAP_KO, CAP_POKOST

PARA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "golos", "planeta78", "planeta78.txt"),
            encoding="utf-8").read().strip().split("\n\n")
PSID = {"85": 0, "86": 1, "87": 2, "88": 3, "89": 4, "90": 5, "91": 6, "92": 7, "93": 8, "94": 9, "95": 10, "96": 11,
        "98": 12, "99": 13, "100": 14, "101": 15, "102": 16, "103": 17, "104": 18}


def cue(sid, words, end=False):
    sc = C.scene_info(sid)
    p = PARA[PSID[sid]]
    i = p.find(words)
    assert i >= 0, (sid, words)
    if end:
        i += len(words)
    return sc["insert"] + (i / len(p)) * (sc["voice_end"] - sc["voice_start"])


KO_K4 = "k_ko_1838.mp4"      # Косторной с 1115,73 с: К4 18:50–19:07 → в куске 14,27–31,27
K.CITIES.update({"Белград": (20.46, 44.82)})

# снимки страниц (задача shots в vanga.yml, архив shot_*.png): имя → (файл, издание, дата, заголовок, строка)
V.SHOTS.update({
    "starhit": ("shot_starhit.png", "STARHIT", "5 ноября 2023",
                "Ванга предсказывала: «К 2027 году вокруг России могут объединиться страны, которые в своё время отошли»",
                "К 2027 году вокруг России могут объединиться страны, которые в своё время отошли"),
    "r360a": ("shot_r360a.png", "360.RU", "", "Пророчества Ванги о России и Украине: «восьмой изменит всё»", ""),
    "lenta": ("shot_lenta.png", "LENTA.RU", "24 октября 2023", "Кремль ответил на вопрос о двойниках Путина", ""),
    "zvezda": ("shot_zvezda.png", "ЗВЕЗДА", "24 октября 2023", "Песков назвал «абсурдной уткой» слухи о двойниках Путина", ""),
    "interfax": ("shot_interfax.png", "ИНТЕРФАКС", "24 октября 2023", "Песков заявил, что у Путина нет двойников", ""),
})
V.SHOT_VIEW.update({"starhit": (700, 1100), "r360a": (700, 1200), "lenta": (500, 900), "zvezda": (650, 1100), "interfax": (800, 1100)})
V.SHOT_LINE.update({"starhit": None})

SLUH = "слух"


def sluh_tag(k=1.0):
    """подпись на весь блок 7 — в углу"""
    return label(SLUH.upper(), k, 120, 30, C.GREY, x=W - SAFE_X, anchor="rs", track=0.4)


# ═════════════════════════ 85 · тёмный экран · строка поиска · слуху больше двадцати лет ═════════════════════════
@scene("85")
def s85(t, dur):
    c_let, c_star = cue("85", "больше двадцати"), cue("85", "Он старше")
    img = C.kb(dark_bg(50, (6, 6, 8)), t / dur, 0.02, 0.5, 0.5)
    kq = C.seg(t, 0.3, 2.6)
    lays = [sluh_tag(C.seg(t, 1.0, 1.5)),
            label("ПОИСК", C.seg(t, 0.1, 0.4), H * 0.40 - 50, 26, C.GREY2, x=SAFE_X + 40, anchor="ls", track=0.4),
            fx.typed("Путин двойник доказательства", kq, "head_r", 64, C.WHITE, SAFE_X + 40, H * 0.40 + 30, 0.02, True, t),
            red_line(C.seg(t, 0.1, 0.5), SAFE_X + 40, W - SAFE_X - 40, H * 0.40 + 52, 2),
            label("ЭТОМУ СЛУХУ БОЛЬШЕ ДВАДЦАТИ ЛЕТ", C.seg(t, c_let, c_let + 0.4), H * 0.62, 36, C.WHITE, x=SAFE_X + 40, anchor="ls", track=0.3),
            label("ОН СТАРШЕ ПОЛОВИНЫ ТЕХ, КТО ЕГО ПЕРЕСКАЗЫВАЕТ", C.seg(t, c_star, c_star + 0.4), H * 0.62 + 50, 30, C.GREY, x=SAFE_X + 40, anchor="ls", track=0.3)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.04), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.4)


# ═════════════════════════ 86 · слух такой: давно нет · выходят двойники ═════════════════════════
@scene("86")
def s86(t, dur):
    c_net, c_dv = cue("86", "давно нет"), cue("86", "двойники")
    img = C.kb(dark_bg(51, (6, 6, 8)), t / dur, 0.02, 0.5, 0.5)
    lays = [sluh_tag(1.0), label("СЛУХ ТАКОЙ", C.seg(t, 0.0, 0.4), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3)]
    lays += typed_lines(["Того, кто пришёл после Ельцина, давно нет.", "Вместо него выходят двойники."],
                        [C.seg(t, c_net - 1.6, c_net + 0.2), C.seg(t, c_dv - 0.9, c_dv + 0.3)], t, y0=H * 0.42, px=66, step=100)
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.04), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.4)


# ═════════════════════════ 87 · подробности: не меньше восьми · клички · уши, походка, подбородок ═════════════════════════
@scene("87")
def s87(t, dur):
    c_8, c_kl = cue("87", "не меньше восьми"), cue("87", "у каждого кличка")
    c_u, c_b, c_g = cue("87", "«Удмурт»"), cue("87", "«Банкетный»"), cue("87", "«Говорун»")
    c_ushi, c_poh, c_pod = cue("87", "уши"), cue("87", "Походку"), cue("87", "Подбородок")
    img = C.kb(dark_bg(52, (6, 6, 8)), t / dur, 0.02, 0.5, 0.5)
    k8 = C.seg(t, c_8, c_8 + 0.8)
    lays = [sluh_tag(1.0), label("У СЛУХА ЕСТЬ ПОДРОБНОСТИ", C.seg(t, 0.2, 0.6), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.2, 0.6), SAFE_X, SAFE_X + 70, 164, 3)]
    if k8 > 0:
        lays.append(C.big_number("8", None, "НЕ МЕНЬШЕ", k8 * (1 - 0.5 * C.seg(t, c_kl, c_kl + 0.5)), cx=W * 0.22, cy=H * 0.52, px=260, count_from=0, rings=False, color=C.WHITE))
    for txt, c, i in [("«УДМУРТ»", c_u, 0), ("«БАНКЕТНЫЙ»", c_b, 1), ("«ГОВОРУН»", c_g, 2)]:
        lays.append(word(txt, C.seg(t, c, c + 0.4), H * 0.40 + i * 86, 60, "head", C.WHITE, 0.1, x=W * 0.42, anchor="ls", rise=16))
    for txt, c, i in [("УШИ НА ФОТОГРАФИЯХ", c_ushi, 0), ("ПОХОДКА", c_poh, 1), ("ПОДБОРОДОК", c_pod, 2)]:
        lays.append(label(txt, C.seg(t, c, c + 0.4), H * 0.78 + i * 40, 30, C.GREY, x=W * 0.42, anchor="ls", track=0.3))
    lays.append(label("ЛЮДИ СРАВНИВАЮТ", C.seg(t, c_ushi - 0.8, c_ushi - 0.4), H * 0.78 - 44, 26, C.GREY2, x=W * 0.42, anchor="ls", track=0.4))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.04), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.4)


# ═════════════════════════ 88 · 2020: самые частые запросы ═════════════════════════
@scene("88")
def s88(t, dur):
    c_2020, c_fraza, c_chast = cue("88", "К две тысячи"), cue("88", "фраза"), cue("88", "самых частых")
    img = C.kb(dark_bg(53, (6, 6, 8)), t / dur, 0.02, 0.5, 0.5)
    kq = C.seg(t, c_fraza, c_fraza + 1.6)
    lays = [sluh_tag(1.0), word("2020", C.seg(t, 0.2, 0.6), H * 0.30, 160, "head", C.WHITE, 0.02, rise=24),
            label("ПОИСК", C.seg(t, c_fraza - 0.3, c_fraza), H * 0.52 - 50, 26, C.GREY2, x=SAFE_X + 40, anchor="ls", track=0.4),
            fx.typed("Путин двойник доказательства", kq, "head_r", 64, C.WHITE, SAFE_X + 40, H * 0.52 + 30, 0.02, True, t),
            red_line(C.seg(t, c_fraza - 0.3, c_fraza + 0.2), SAFE_X + 40, W - SAFE_X - 40, H * 0.52 + 52, 2),
            label("В ЧИСЛЕ САМЫХ ЧАСТЫХ ЗАПРОСОВ О НЁМ", C.seg(t, c_chast, c_chast + 0.4), H * 0.52 + 120, 34, C.WHITE, x=SAFE_X + 40, anchor="ls", track=0.3)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.04), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.4)


# ═════════════════════════ 89 · октябрь 2023 · заголовки · Кремль отвечает три раза ═════════════════════════
@scene("89")
def s89(t, dur):
    c_okt, c_umer, c_dv, c_tri = cue("89", "Октябрь"), cue("89", "умер"), cue("89", "Правит двойник"), cue("89", "три раза")
    img = C.kb(dark_bg(54, (6, 6, 8)), t / dur, 0.02, 0.5, 0.5)
    lays = [sluh_tag(1.0), K.date_tag("ОКТЯБРЬ 2023", C.seg(t, c_okt, c_okt + 0.4), sub="телеграм-каналы пишут прямо")]
    lays += typed_lines(["Умер.", "Правит двойник."], [C.seg(t, c_umer, c_umer + 0.5), C.seg(t, c_dv, c_dv + 0.8)], t, x=SAFE_X + 30, y0=H * 0.30, px=84, step=110)
    k3 = C.seg(t, c_tri - 2.2, c_tri + 0.4)
    for i, name in enumerate(["lenta", "zvezda", "interfax"]):
        kc = C.seg(t, c_tri - 2.2 + i * 0.7, c_tri - 1.7 + i * 0.7)
        if kc <= 0:
            continue
        card = V.page_card(name, (1000, 600))
        lays.append(V.card_layer(card, W * 0.66 + i * 50, H * 0.56 + i * 80 - (1 - C.out_cubic(kc)) * 40, scale=0.9, tilt=0.0, rot=-2.0 + i * 2.0, a=kc))
    if k3 > 0:
        lays.append(C.big_number("3 РАЗА", None, "за две недели · ответ Кремля", C.seg(t, c_tri, c_tri + 0.7), cx=W * 0.24, cy=H * 0.72, px=140, count_from=0, rings=False))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.04), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.4)


# ═════════════════════════ 90 · слух встречается с пророчеством · цифры проступают ═════════════════════════
@scene("90")
def s90(t, dur):
    c_zdes, c_q, c_zhdat, c_sluch, c_skaz = cue("90", "И здесь"), cue("90", "«К началу"), cue("90", "А что, если"), cue("90", "Что, если это"), cue("90", "Просто нам")
    img = C.kb(dark_bg(55, (5, 5, 7)), t / dur, 0.02, 0.5, 0.5)
    kc = C.seg(t, 0.3, dur)
    img = C.over(img, V.cifry(min(1.0, 0.15 + kc * 0.9), t, a=0.12 + 0.33 * kc, glow=0.5)).convert("RGB")
    lays = [sluh_tag(1.0), label("СЛУХ ВСТРЕЧАЕТСЯ С ПРОРОЧЕСТВОМ", C.seg(t, c_zdes, c_zdes + 0.4), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_zdes, c_zdes + 0.4), SAFE_X, SAFE_X + 70, 164, 3)]
    lays += typed_lines(["«К началу двадцать седьмого года", "его у власти не будет»."], [C.seg(t, c_q, c_q + 1.3), C.seg(t, c_q + 1.2, c_q + 2.0)], t, y0=H * 0.30, px=60, step=84)
    lays.append(word("А ЧТО, ЕСЛИ ЖДАТЬ НЕЧЕГО?", C.seg(t, c_zhdat, c_zhdat + 0.5), H * 0.70, 70, "head", C.WHITE, 0.1, rise=20))
    lays.append(label("ЧТО, ЕСЛИ ЭТО УЖЕ СЛУЧИЛОСЬ", C.seg(t, c_sluch, c_sluch + 0.4), H * 0.70 + 60, 34, C.WHITE))
    lays.append(label("ПРОСТО НАМ НЕ СКАЗАЛИ", C.seg(t, c_skaz, c_skaz + 0.4), H * 0.70 + 104, 34, C.RED))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.04), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.4)


# ═════════════════════════ 91 · остаётся сам год ═════════════════════════
@scene("91")
def s91(t, dur):
    c_ost = cue("91", "Остаётся")
    img = C.over(black(), V.cifry(1.0, t, a=0.35 + 0.65 * C.seg(t, c_ost, dur), glow=0.8)).convert("RGB")
    lays = [label("ОСТАЁТСЯ САМ ГОД", C.seg(t, c_ost, c_ost + 0.5), H * 0.84, 40, C.WHITE)]
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.0)


# ═════════════════════════ 92 · титр 2027 · всё, что к нему привязано ═════════════════════════
@scene("92")
def s92(t, dur):
    c_vse, c_por = cue("92", "Вот всё"), cue("92", "По порядку")
    img = C.over(black(), V.cifry(1.0, t, a=1.0, glow=1.0)).convert("RGB")
    lays = [label("08", C.seg(t, 0.0, 0.4), H * 0.5 - 300, 40),
            label("ВСЁ, ЧТО К НЕМУ ПРИВЯЗАНО", C.seg(t, c_vse, c_vse + 0.4), H * 0.84, 40, C.WHITE),
            label("ПО ПОРЯДКУ", C.seg(t, c_por, c_por + 0.4), H * 0.84 + 50, 32, C.GREY)]
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.0)


# ═════════════════════════ 93 · первое · ноябрь 2023 · StarHit ═════════════════════════
@scene("93")
def s93(t, dur):
    c_perv, c_noyab, c_kost = cue("93", "Первое"), cue("93", "Ноябрь"), cue("93", "Косторной")
    img = C.kb(dark_bg(56, (10, 10, 12)), t / dur, 0.03, 0.5, 0.5)
    kc = C.seg(t, c_noyab, c_noyab + 0.8)
    lays = [C.big_number("1", None, None, C.seg(t, c_perv, c_perv + 0.5) * (1 - 0.6 * kc), cx=W * 0.14, cy=H * 0.5, px=260, count_from=1, rings=False, color=C.WHITE)]
    if kc > 0:
        card = V.page_card("starhit", (1280, 760))
        lays.append(V.card_layer(card, W * 0.58, H * 0.52 - (1 - C.out_cubic(kc)) * 40, scale=0.82, tilt=0.0, rot=-1.5, a=kc))
        lays.append(V.outlet_tag("starhit", C.seg(t, c_noyab + 0.5, c_noyab + 0.9)))
    lays.append(label("КОСТОРНОЙ ПЕРЕДАЁТ ЕЁ СЛОВА ТАК", C.seg(t, c_kost, c_kost + 0.4), H - 120, 34, C.WHITE))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 94 · «К 2027 году вокруг России могут объединиться страны…» ═════════════════════════
@scene("94")
def s94(t, dur):
    c_q, c_otosh = cue("94", "«К две"), cue("94", "которые в своё")
    img = C.kb(dark_bg(57, (8, 8, 10)), t / dur, 0.02, 0.5, 0.5)
    lays = [V.outlet_tag("starhit", C.seg(t, 0.0, 0.3)), source_tag(CAP_POKOST, C.seg(t, 0.2, 0.6))]
    lays += V.quote_lines(["К 2027 году вокруг России", "могут объединиться страны,", "которые в своё время отошли."],
                          [C.seg(t, c_q, c_q + 1.0), C.seg(t, c_q + 0.9, c_q + 1.9), C.seg(t, c_otosh, c_otosh + 1.0)], y0=H * 0.36, px=70)
    lays.append(V.big_quote_mark(C.seg(t, c_q, c_q + 0.4), y=H * 0.36 - 40))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 95 · март 2022 · локальный конфликт · время славянского мира ═════════════════════════
SLAV = K.Okno(lon=(16.0, 48.0), lat=(38.5, 58.5))


def slav_base():
    base = K.base(SLAV, hot="Russia")
    return Image.fromarray(np.clip(np.asarray(base, np.float32) * 1.5, 0, 255).astype(np.uint8), "RGB")


@scene("95")
def s95(t, dur):
    c_mart, c_lok, c_mir = cue("95", "в марте"), cue("95", "локальном"), cue("95", "время славянского")
    c_u, c_b, c_s, c_r = cue("95", "Украина."), cue("95", "Болгария."), cue("95", "Сербия."), cue("95", "И Россия.")
    base = slav_base()
    lays = [K.date_tag("МАРТ 2022", C.seg(t, c_mart, c_mart + 0.4), sub="по его рассказу"),
            label("ЛОКАЛЬНЫЙ КОНФЛИКТ, ПОСЛЕ КОТОРОГО…", C.seg(t, c_lok, c_lok + 0.4), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            word("ВРЕМЯ СЛАВЯНСКОГО МИРА", C.seg(t, c_mir, c_mir + 0.5), H - 130, 70, "head", C.WHITE, 0.1, rise=20)]
    for city, c in [("Киев", c_u), ("София", c_b), ("Белград", c_s), ("Москва", c_r)]:
        lays.append(K.city_layer([city], C.seg(t, c, c + 0.4), okno=SLAV, px=36))
    img = C.over(base, *lays).convert("RGB")
    return C.finish(C.grain(C.kb(img, t / dur, 0.06, 0.45, 0.45), t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 96 · союз единых славянских государств · контур растёт на юго-запад ═════════════════════════
@scene("96")
def s96(t, dur):
    c_soyuz, c_gran, c_serb, c_bolg = cue("96", "Союз единых"), cue("96", "общими границами"), cue("96", "До Сербии"), cue("96", "До Болгарии")
    base = slav_base()
    kl = C.seg(t, 0.2, c_bolg + 0.6)
    path = [K.CITIES["Москва"], K.CITIES["Киев"], K.CITIES["Белград"], K.CITIES["София"]]
    lays = [K.line_layer(path, kl, okno=SLAV, width=5, dash=(18, 14), glow=True, head=True),
            K.city_layer(["Москва", "Киев"], 1.0, okno=SLAV, px=32),
            K.city_layer(["Белград"], C.seg(t, c_serb, c_serb + 0.4), okno=SLAV, px=36),
            K.city_layer(["София"], C.seg(t, c_bolg, c_bolg + 0.4), okno=SLAV, px=36),
            label("В ДРУГОЙ ЗАПИСИ ОН НАЗЫВАЕТ ИХ", C.seg(t, 0.1, 0.5), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            word("СОЮЗ ЕДИНЫХ СЛАВЯНСКИХ ГОСУДАРСТВ", C.seg(t, c_soyuz, c_soyuz + 0.5), H - 130, 60, "head", C.WHITE, 0.1, rise=20),
            label("ОБЩИЕ ГРАНИЦЫ · ОБЩИЙ РЫНОК", C.seg(t, c_gran, c_gran + 0.4), H - 80, 30, C.GREY),
            K.date_tag("ДО СЕРБИИ · ДО БОЛГАРИИ", C.seg(t, c_serb, c_serb + 0.4), px=40, sub="карта условная")]
    img = C.over(base, *lays).convert("RGB")
    return C.finish(C.grain(C.kb(img, t / dur, 0.06, 0.4, 0.5), t, 0.03), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 97 · К4 · «приблизительно к двадцать седьмому году» ═════════════════════════
@scene("97")
def s97(t, dur):
    img = ko_okno("ko4", KO_K4, t, 14.27, 17.0, t)
    return C.finish(flash(img, t, 0.08, 0.35), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 98 · Америка? её однажды не станет на карте ═════════════════════════
@scene("98")
def s98(t, dur):
    c_sop, c_am, c_net, c_srok = cue("98", "главном сопернике"), cue("98", "Америка?"), cue("98", "не станет"), cue("98", "Срока")
    img = C.kb(dark_bg(58, (8, 8, 10)), t / dur, 0.02, 0.5, 0.5)
    lays = [label("И ЕЩЁ, ПО ЕГО СЛОВАМ", C.seg(t, 0.2, 0.6), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.2, 0.6), SAFE_X, SAFE_X + 70, 164, 3),
            label("О ГЛАВНОМ СОПЕРНИКЕ РОССИИ", C.seg(t, c_sop, c_sop + 0.4), 150 + 44, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            source_tag(CAP_POKOST + " · StarHit", C.seg(t, 0.3, 0.7)),
            word("АМЕРИКА", C.seg(t, 0.4, 0.9) * (1 - C.seg(t, c_am - 0.3, c_am)), H * 0.5, 150, "head", C.GREY2, 0.1, rise=26)]
    lays += typed_lines(["Америка?", "Её однажды не станет на карте."], [C.seg(t, c_am, c_am + 0.6), C.seg(t, c_net - 0.9, c_net + 0.5)], t, y0=H * 0.42, px=76)
    lays.append(label("СРОКА ОНА НЕ НАЗВАЛА", C.seg(t, c_srok, c_srok + 0.4), H * 0.42 + 230, 34, C.GREY, x=SAFE_X + 30, anchor="ls"))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 99 · русский рассказ → западный ═════════════════════════
@scene("99")
def s99(t, dur):
    c_rus, c_zap = cue("99", "русский рассказ"), cue("99", "Теперь западный")
    img = C.kb(dark_bg(59, (10, 10, 12)), t / dur, 0.03, 0.5, 0.5)
    kz = C.seg(t, c_zap, c_zap + 0.5)
    lays = [word("РУССКИЙ РАССКАЗ", C.seg(t, c_rus, c_rus + 0.5), H * 0.46, 96, "head", C.WHITE, 0.12, x=W * 0.3, rise=24),
            red_line(kz, W * 0.46, W * 0.54, H * 0.46 - 34, 4),
            word("ЗАПАДНЫЙ", kz, H * 0.46, 96, "head", C.RED, 0.12, x=W * 0.72, rise=24),
            label("О ДВАДЦАТЬ СЕДЬМОМ", C.seg(t, c_rus + 0.5, c_rus + 0.9), H * 0.46 + 60, 34, C.GREY)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 100-103 · четыре тезиса с номерами (западный рассказ) ═════════════════════════
TEZ = [("2", "В МОСКВЕ СМЕНИТСЯ ВЛАСТЬ", "человек, правивший четверть века, уйдёт"),
       ("3", "БОЛЕЗНЬ БЕЗ НАЗВАНИЯ", "выживших ждут способности, которых не было никогда"),
       ("4", "ЗОЛОТО +25…40 %", "подорожает на четверть или на сорок процентов"),
       ("5", "2028 · НОВЫЙ ИСТОЧНИК ЭНЕРГИИ", "человечество его найдёт")]


def tezisy(t, n_done, k_new, k_sub, card_k=1.0):
    img = C.kb(dark_bg(60, (10, 10, 12)), 0.0, 0.0, 0.5, 0.5)
    lays = [label("ЗАПАДНЫЙ РАССКАЗ О 2027", 1.0, 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(1.0, SAFE_X, SAFE_X + 70, 164, 3),
            source_tag("пишут Unilad и Newsner со ссылкой на Sky History", 1.0, H - 92 - 60)]
    for i, (num, head, sub) in enumerate(TEZ):
        if i > n_done:
            break
        k = 1.0 if i < n_done else k_new
        y = H * 0.30 + i * 118
        lays.append(C.text_layer([num], "head", 64, C.RED, SAFE_X, y + 22, "ls", 0.02, a=C.clamp(k * 2)))
        lays.append(word(head, k, y + 22, 48, "head", C.WHITE, 0.08, x=SAFE_X + 80, anchor="ls", rise=14, maxw=W * 0.55))
        ks = 1.0 if i < n_done else k_sub
        lays.append(label(sub.upper(), ks, y + 58, 26, C.GREY, x=SAFE_X + 80, anchor="ls", track=0.3))
    card = V.page_card("unilad", (900, 540))
    lays.append(V.card_layer(card, W * 0.80, H * 0.48, scale=0.62, tilt=0.0, rot=2.0, a=0.55 * card_k))
    return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)


@scene("100")
def s100(t, dur):
    c_vt, c_ch = cue("100", "Второе"), cue("100", "Человек")
    return C.finish(tezisy(t, 0, C.seg(t, c_vt, c_vt + 0.5), C.seg(t, c_ch, c_ch + 0.4)), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("101")
def s101(t, dur):
    c_tr, c_sp = cue("101", "Третье"), cue("101", "откроются способности")
    return C.finish(tezisy(t, 1, C.seg(t, c_tr, c_tr + 0.5), C.seg(t, c_sp, c_sp + 0.4)), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("102")
def s102(t, dur):
    c_ch, c_sor = cue("102", "Четвёртое"), cue("102", "Или на сорок")
    return C.finish(tezisy(t, 2, C.seg(t, c_ch, c_ch + 0.5), C.seg(t, c_sor, c_sor + 0.4)), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("103")
def s103(t, dur):
    c_p, c_ch = cue("103", "И пятое"), cue("103", "Человечество")
    return C.finish(tezisy(t, 3, C.seg(t, c_p, c_p + 0.5), C.seg(t, c_ch, c_ch + 0.4)), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 104 · цифры 2027 · вы услышали всё · два вопроса ═════════════════════════
@scene("104")
def s104(t, dur):
    c_vse, c_dva, c_kto1, c_kto2 = cue("104", "Вы услышали"), cue("104", "два вопроса"), cue("104", "Кто она"), cue("104", "кто всё это")
    img = C.over(black(), V.cifry(min(1.0, t / 1.5), t, a=1.0 - 0.6 * C.seg(t, c_dva, c_dva + 0.6), glow=1.0)).convert("RGB")
    lays = [label("ВЫ УСЛЫШАЛИ ВСЁ", C.seg(t, c_vse, c_vse + 0.5), H * 0.84, 40, C.WHITE),
            label("ОСТАЛОСЬ ДВА ВОПРОСА", C.seg(t, c_dva, c_dva + 0.4), H * 0.84, 40, C.WHITE),
            word("КТО ОНА ТАКАЯ", C.seg(t, c_kto1, c_kto1 + 0.5), H * 0.5 - 20, 86, "head", C.WHITE, 0.12, rise=22),
            word("И КТО ВСЁ ЭТО ЗАПИСАЛ", C.seg(t, c_kto2, c_kto2 + 0.5), H * 0.5 + 90, 86, "head", C.WHITE, 0.12, rise=22)]
    # «ВЫ УСЛЫШАЛИ ВСЁ» уходит, когда приходят вопросы
    lays[0] = label("ВЫ УСЛЫШАЛИ ВСЁ", C.seg(t, c_vse, c_vse + 0.5) * (1 - C.seg(t, c_dva - 0.3, c_dva)), H * 0.84, 40, C.WHITE)
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.8, grain_k=0.03, vig=0.0)

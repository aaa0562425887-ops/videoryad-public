#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Блок 5 «ПРЕЕМНИК» и блок 6 «ВОСЬМОЙ» — сцены 59-84 (пятый кусок, ~248 с с врезками Косторного).

Реплики привязаны к СЛОВАМ абзаца (cue(sid, "слова") → секунда сцены по доле текста): тайминг блоков
5-6 до озвучки расчётный, после .srt меняются только строки timing.py, сцены переживают это сами."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import core as C
import fx
import vfx as V
from core import W, H, SS
from vfx import SAFE_X, SAFE_Y, word, label, red_line, flash, shots, dark_bg, fit_px
from scenes import scene
from scenes2 import act, foto_kb, HRON, date_card
from scenes4 import source_tag, bottom_shade

PARA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "golos", "planeta56", "planeta56.txt"),
            encoding="utf-8").read().strip().split("\n\n")
PSID = {"59": 0, "60": 1, "62": 2, "63": 3, "64": 4, "66": 5, "67": 6, "69": 7, "70": 8, "71": 9, "72": 10, "73": 11,
        "74": 12, "75": 13, "76": 14, "77": 15, "78": 16, "79": 17, "80": 18, "81": 19, "82": 20, "83": 21, "84": 22}


def cue(sid, words, end=False):
    """секунда сцены, когда диктор доходит до этих слов (по доле знаков абзаца)"""
    sc = C.scene_info(sid)
    p = PARA[PSID[sid]]
    i = p.find(words)
    assert i >= 0, (sid, words)
    if end:
        i += len(words)
    return sc["insert"] + (i / len(p)) * (sc["voice_end"] - sc["voice_start"])


# материалы (archiv/, реестр REESTR-HRONIKA.tsv)
KO_FOTO = "k_ko_0020.mp4"      # Косторной с 18,29 с: Ванга и молодой Косторной 0:30–0:40 (в куске с 11,7 с)
KO_K1 = "k_ko_0540.mp4"        # с 337,49 с: К1 5:47–6:10 (в кадре до 6:01,5) → в куске 9,5–32,5, в кадре до 24,0
KO_K2 = "k_ko_0650.mp4"        # с 407,41 с: К2 6:56–7:11,5 → в куске 8,6–24,1
KO_K3 = "k_ko_0805.mp4"        # с 483,41 с: К3 8:12–8:19,5 → в куске 8,6–16,1
KO = dict(zoom=1.45, cx=0.5, cy=0.35)     # срез логотипа канала сверху и плашки снизу
CAP_KO = ("Сергей Косторной", "называет себя кумом Ванги", "интервью · канал Hayasa")
CAP_KO_VANGA = ("Ванга и Сергей Косторной", "Петрич · 1995–1996", "из его видео")
CAP_POKOST = "по словам Сергея Косторного"
HRON.update({
    "y99_leave": ("hronika/yeltsin_1999_12_31_leaving.jpg", ("Борис Ельцин", "Кремль · 31 декабря 1999", "kremlin.ru · CC BY 4.0")),
    "y99_desk": ("hronika/yeltsin_putin_1999_12_31_desk.jpg", ("Кремль", "31 декабря 1999", "kremlin.ru · CC BY 4.0")),
    "y99_office": ("hronika/yeltsin_putin_1999_12_31_office.jpg", ("Кремль", "31 декабря 1999", "kremlin.ru · CC BY 4.0")),
    "kremlin_night": ("hronika/kremlin_night_bridge.jpg", ("Москва", "Кремль · ночь", "фото А. Корзуна · CC BY-SA 4.0")),
})


def ko_video(key, name, tt, s0, push=0.02, hand=1.6, k_grade=0.75):
    return V.vanga(key, name, tt, s0, push=push, hand=hand, k_grade=k_grade, **KO)


def ko_okno(key, name, tt, s0, dur, t, cap=CAP_KO):
    """окно оригинала без перевода: его голос по-русски, осциллограмма белым, подпись честная"""
    img = V.top_shade(ko_video(key, name, tt, s0), 300, 0.55)
    env_v = V.envelope(name, s0, dur)
    lay = V.oscillo([(env_v, 0.0, C.WHITE)], tt, H - 215, 46, SAFE_X, W - SAFE_X)
    lays = [lay, label("ОРИГИНАЛЬНЫЙ ЗВУК", C.seg(tt, 0.2, 0.6), 120, 34, C.WHITE, x=W - SAFE_X, anchor="rs"),
            C.caption(*cap, k=C.seg(tt, 0.4, 0.9))]
    return C.over(img, *lays).convert("RGB")


def typed_lines(lines, ks, t, x=SAFE_X + 30, y0=H * 0.40, px=72, step=110, kind="serif", colors=None):
    lays = []
    for i, (ln, k) in enumerate(zip(lines, ks)):
        if k <= 0:
            continue
        nxt = ks[i + 1] if i + 1 < len(ks) else 0.0
        col = (colors[i] if colors else C.WHITE)
        lays.append(fx.typed(ln, k, kind, px, col, x, y0 + i * step, 0.0, nxt <= 0, t))
    return lays


# ═════════════════════════ 59 · титр ПРЕЕМНИК · Ванга и Косторной · кума и кум ═════════════════════════
@scene("59")
def s59(t, dur):
    c_zhur = cue("59", "журналист из России")
    c_svadba = cue("59", "Он попадает")
    c_molchit = cue("59", "Она долго молчит")
    c_kumoy = cue("59", "буду тебе кумой")
    c_nebe = cue("59", "Так, по его словам")

    def a_title(tt, d):
        img = C.kb(dark_bg(9, (12, 12, 14)), tt / d, 0.03, 0.5, 0.5)
        img = C.over(img, *act("ПРЕЕМНИК", "05", C.seg(tt, 0.0, 1.0), sub="тот, кто придёт после Ельцина")).convert("RGB")
        img = C.fade(img, 1 - C.seg(tt, d - 0.5, d))
        return flash(C.grain(img, t, 0.035), tt, 0.1, 0.5)

    def b_vanga(tt, d):
        fr = ko_video("ko_f1", KO_FOTO, tt, 11.7, push=0.025)
        lays = [C.caption(*CAP_KO_VANGA, k=C.seg(tt, 0.3, 0.9)), K_year(C.seg(tt, 0.1, 0.5)),
                word("ЖУРНАЛИСТ ИЗ РОССИИ", C.seg(tt, c_zhur - 2.5, c_zhur - 2.1), H * 0.80, 76, "head", C.WHITE, 0.1, rise=22)]
        return flash(C.over(fr, *lays).convert("RGB"), tt, 0.08, 0.4)

    def c_kuma(tt, d):
        img = C.kb(dark_bg(31, (12, 12, 14)), tt / d, 0.04, 0.5, 0.5)
        k1 = C.seg(tt, c_kumoy - c_molchit, c_kumoy - c_molchit + 1.2)
        k2 = C.seg(tt, c_nebe - c_molchit, c_nebe - c_molchit + 0.6)
        lays = [label("ОНА ДОЛГО МОЛЧИТ. ПОТОМ ГОВОРИТ ЕМУ", C.seg(tt, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                red_line(C.seg(tt, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
        lays += typed_lines(["«Буду тебе кумой,", "а ты мне кумом»."], [k1, C.seg(tt, c_kumoy - c_molchit + 1.0, c_kumoy - c_molchit + 1.8)], t)
        lays.append(label("ТАК, ПО ЕГО СЛОВАМ, РЕШИЛИ НА НЕБЕ", k2, H * 0.40 + 260, 34, C.WHITE, x=SAFE_X + 30, anchor="ls"))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_title), (2.5, b_vanga), (c_molchit, c_kuma)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


def K_year(k):
    import karta as K
    return K.date_tag("1995", k, sub="Петрич")


# ═════════════════════════ 60 · весь последний год рядом ═════════════════════════
@scene("60")
def s60(t, dur):
    c_slyshit = cue("60", "слышит то")
    fr = ko_video("ko_f2", KO_FOTO, t, 17.2, push=0.02)
    fr = bottom_shade(fr, 360, 0.5)
    lays = [C.caption(*CAP_KO_VANGA, k=1.0),
            label("ВЕСЬ ПОСЛЕДНИЙ ГОД ЕЁ ЖИЗНИ ОН РЯДОМ", C.seg(t, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            word("СЛЫШИТ ТО, ЧЕГО НЕ СЛЫШАЛ НИКТО", C.seg(t, c_slyshit, c_slyshit + 0.5), H * 0.80, 72, "head", C.WHITE, 0.1, rise=22),
            source_tag("как он утверждает", C.seg(t, c_slyshit - 1.2, c_slyshit - 0.8), H - 92 - 60, C.WHITE)]
    return C.finish(C.over(fr, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 61 · К1 · Косторной: Ельцина изберут… до самой смерти ═════════════════════════
@scene("61")
def s61(t, dur):
    T_V = 14.3   # 6:01,3 — дальше в его ролике чужая вклейка, у нас фото 31.12.1999 под его голос
    if t < T_V:
        img = ko_okno("ko1", KO_K1, t, 9.5, 23.0, t)
    else:
        tt = t - T_V
        img = foto_kb("y99_office", tt, dur - T_V, 0.06, 0.5, 0.4, 0.6, C.seg(tt, 0.3, 0.9))
        img = V.top_shade(img, 300, 0.55)
        env_v = V.envelope(KO_K1, 9.5, 23.0)
        lay = V.oscillo([(env_v, 0.0, C.WHITE)], t, H - 215, 46, SAFE_X, W - SAFE_X)
        img = C.over(img, lay, label("ГОВОРИТ СЕРГЕЙ КОСТОРНОЙ", 1.0, 120, 34, C.WHITE, x=W - SAFE_X, anchor="rs")).convert("RGB")
        img = flash(img, tt, 0.08, 0.35)
    return C.finish(flash(img, t, 0.08, 0.35), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 62 · Ельцина изберут · пост оставит · править долго ═════════════════════════
@scene("62")
def s62(t, dur):
    ks = [C.seg(t, cue("62", "Ельцина изберут"), cue("62", "Ельцина изберут") + 0.8),
          C.seg(t, cue("62", "Пост он"), cue("62", "Пост он") + 0.9),
          C.seg(t, cue("62", "А тот"), cue("62", "А тот") + 1.6),
          C.seg(t, cue("62", "До самой"), cue("62", "До самой") + 0.8)]
    img = C.kb(dark_bg(32, (10, 10, 12)), t / dur, 0.03, 0.5, 0.5)
    lays = [label("ПО СЛОВАМ КОСТОРНОГО", C.seg(t, 0.0, 0.4), 150, 36, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3)]
    lays += typed_lines(["Ельцина изберут.", "Пост он оставит сам.", "Тот, кто придёт за ним, будет править долго.", "До самой смерти."],
                        ks, t, y0=H * 0.34, px=66, step=100, colors=[C.WHITE, C.WHITE, C.WHITE, C.RED])
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 63 · 31 декабря 1999 · уходит сам · кто пришёл, вы знаете ═════════════════════════
@scene("63")
def s63(t, dur):
    c_uhodit = cue("63", "Ельцин уходит")
    c_kto = cue("63", "Кто пришёл")

    def a_date(tt, d):
        return date_card("31 ДЕКАБРЯ 1999", C.seg(tt, 0.0, 1.0), sub="КРЕМЛЬ")

    def b_leave(tt, d):
        img = foto_kb("y99_leave", tt, d, 0.06, 0.55, 0.4, 0.6, C.seg(tt, 0.3, 0.9))
        lays = [word("ЕЛЬЦИН УХОДИТ САМ", C.seg(tt, c_uhodit - 2.0, c_uhodit - 1.6), H * 0.80, 86, "head", C.WHITE, 0.12, rise=24)]
        return flash(C.over(bottom_shade(img, 320, 0.45), *lays).convert("RGB"), tt, 0.08, 0.4)

    def c_desk(tt, d):
        img = foto_kb("y99_desk", tt, d, 0.06, 0.45, 0.45, 0.6, C.seg(tt, 0.3, 0.9))
        lays = [label("КТО ПРИШЁЛ ЗА НИМ, ВЫ ЗНАЕТЕ", C.seg(tt, 0.2, 0.6), H * 0.80, 40, C.WHITE)]
        return flash(C.over(bottom_shade(img, 320, 0.45), *lays).convert("RGB"), tt, 0.08, 0.4)

    fn, tt, d = shots(t, [(0.0, a_date), (2.0, b_leave), (c_kto, c_desk)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 64 · расписала всю жизнь у власти · три времени ═════════════════════════
@scene("64")
def s64(t, dur):
    c_tri = cue("64", "Три времени")
    img = C.kb(dark_bg(33, (12, 12, 14)), t / dur, 0.04, 0.5, 0.5)
    k3 = C.seg(t, c_tri, c_tri + 0.9)
    lays = [source_tag(CAP_POKOST, C.seg(t, 0.1, 0.5)),
            word("ВСЯ ЖИЗНЬ У ВЛАСТИ", C.seg(t, 1.5, 1.9) * (1 - C.seg(t, c_tri - 0.4, c_tri)), H * 0.5 + 40, 110, "head", C.WHITE, 0.12, rise=26)]
    if k3 > 0:
        lays.append(C.big_number("3", None, "ВРЕМЕНИ", k3, cx=W / 2, cy=H * 0.5 + 40, px=320, count_from=0, rings=True, color=C.WHITE))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 65 · К2 · три времени ═════════════════════════
@scene("65")
def s65(t, dur):
    img = ko_okno("ko2", KO_K2, t, 8.6, 15.5, t)
    return C.finish(flash(img, t, 0.08, 0.35), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 66 · ТРУДНОЕ ВРЕМЯ · ПОРЯДОК · ЗАСТОЙ ═════════════════════════
@scene("66")
def s66(t, dur):
    c1, c2, c3 = cue("66", "Первое время"), cue("66", "Второе"), cue("66", "Третье")
    c_voyna, c_dolgi, c_koleni = cue("66", "Война"), cue("66", "Долги"), cue("66", "Страна на коленях")
    c_lyudi, c_svini = cue("66", "Люди сидят"), cue("66", "жирные свиньи")
    img = C.kb(dark_bg(34, (12, 12, 14)), t / dur, 0.03, 0.5, 0.5)
    xs = [W * 0.2, W * 0.5, W * 0.8]
    heads = ["ТРУДНОЕ ВРЕМЯ", "ПОРЯДОК", "ЗАСТОЙ"]
    ks = [C.seg(t, c1, c1 + 0.6), C.seg(t, c2, c2 + 0.6), C.seg(t, c3, c3 + 0.6)]
    lays = [source_tag(CAP_POKOST, C.seg(t, 0.1, 0.5))]
    for i, (x, hd, k) in enumerate(zip(xs, heads, ks)):
        if k <= 0:
            continue
        lays.append(label("%s" % ["ПЕРВОЕ", "ВТОРОЕ", "ТРЕТЬЕ"][i], k, H * 0.38 - 70, 32, C.GREY, x=x))
        lays.append(word(hd, k, H * 0.38 + 30, 64, "head", C.WHITE, 0.08, x=x, anchor="ms", rise=20, maxw=W * 0.28))
        lays.append(red_line(k, x - 60, x + 60, H * 0.38 + 56, 4))
    for txt, c, x, dy in [("война на Кавказе", c_voyna, xs[0], 0), ("долги", c_dolgi, xs[0], 44), ("страна на коленях", c_koleni, xs[0], 88),
                          ("люди в креслах слишком долго", c_lyudi, xs[2], 0)]:
        lays.append(label(txt.upper(), C.seg(t, c, c + 0.4), H * 0.38 + 120 + dy, 28, C.WHITE, x=x))
    ksv = C.seg(t, c_svini, c_svini + 0.6)
    lays.append(word("У КОРМУШЕК — ЖИРНЫЕ СВИНЬИ", ksv, H * 0.80, 70, "head", C.WHITE, 0.1, rise=22))
    lays.append(label("ЭТО ЕЁ СЛОВО", C.seg(t, c_svini + 0.5, c_svini + 0.9), H * 0.80 + 56, 30, C.GREY))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 67 · две чаши: 100 000 000 бедных · 1 000 000 богатых ═════════════════════════
@scene("67")
def s67(t, dur):
    c_vybor, c_sto, c_mln = cue("67", "встанет выбор"), cue("67", "сто миллионов"), cue("67", "миллион богатых")
    img = C.kb(dark_bg(35, (12, 12, 14)), t / dur, 0.04, 0.5, 0.5)
    k1, k2 = C.seg(t, c_sto, c_sto + 0.9), C.seg(t, c_mln, c_mln + 0.9)
    lays = [source_tag(CAP_POKOST, C.seg(t, 0.1, 0.5)),
            label("ПЕРЕД НИМ ВСТАНЕТ ВЫБОР", C.seg(t, c_vybor, c_vybor + 0.4), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, c_vybor, c_vybor + 0.4), SAFE_X, SAFE_X + 70, 164, 3)]
    # коромысло: чаша бедных тяжелее — линия клонится влево
    tilt = -0.06 * C.out_cubic(k2)
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    x0, x1, yc = W * 0.18, W * 0.82, H * 0.62
    a = int(255 * C.seg(t, c_vybor + 0.4, c_vybor + 0.9))
    d.line([(x0 * SS, (yc - (x1 - x0) / 2 * math.tan(tilt)) * SS), (x1 * SS, (yc + (x1 - x0) / 2 * math.tan(tilt)) * SS)], fill=(120, 120, 126, a), width=3 * SS)
    d.polygon([(W / 2 * SS, yc * SS), ((W / 2 - 18) * SS, (yc + 40) * SS), ((W / 2 + 18) * SS, (yc + 40) * SS)], fill=(120, 120, 126, a))
    lays.append(C.done(lay))
    if k1 > 0:
        px = fit_px("100 000 000", "head", 150, W * 0.42)
        lays.append(C.text_layer(["100 000 000"], "head", px, C.WHITE, W * 0.28, H * 0.5, "ms", 0.02, a=C.clamp(k1 * 2)))
        lays.append(label("БЕДНЫХ", C.seg(t, c_sto + 0.5, c_sto + 0.9), H * 0.5 + 60, 40, C.GREY, x=W * 0.28))
    if k2 > 0:
        px = fit_px("1 000 000", "head", 150, W * 0.42)
        lays.append(C.text_layer(["1 000 000"], "head", px, C.RED, W * 0.72, H * 0.5, "ms", 0.02, a=C.clamp(k2 * 2)))
        lays.append(label("БОГАТЫХ", C.seg(t, c_mln + 0.5, c_mln + 0.9), H * 0.5 + 60, 40, C.GREY, x=W * 0.72))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 68 · К3 · царь-батюшка ═════════════════════════
@scene("68")
def s68(t, dur):
    img = ko_okno("ko3", KO_K3, t, 8.6, 7.5, t)
    return C.finish(flash(img, t, 0.08, 0.35), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 69 · выбирай бедных · царь-батюшка ═════════════════════════
@scene("69")
def s69(t, dur):
    c_vyb, c_tsar, c_dobr, c_zhest = cue("69", "Выбирай"), cue("69", "царём"), cue("69", "Добрым"), cue("69", "Жёстким")
    img = C.kb(dark_bg(36, (12, 12, 14)), t / dur, 0.04, 0.5, 0.5)
    lays = [label("ЕЁ СОВЕТ", C.seg(t, 0.0, 0.4), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3),
            source_tag(CAP_POKOST, C.seg(t, 0.2, 0.6))]
    lays += typed_lines(["«Выбирай бедных»."], [C.seg(t, c_vyb, c_vyb + 0.8)], t, y0=H * 0.36, px=72)
    lays.append(word("ЦАРЬ-БАТЮШКА", C.seg(t, c_tsar, c_tsar + 0.5), H * 0.60, 120, "head", C.WHITE, 0.12, rise=26))
    lays.append(label("ДОБРЫМ К НАРОДУ", C.seg(t, c_dobr, c_dobr + 0.4), H * 0.60 + 70, 36, C.WHITE, x=W * 0.35))
    lays.append(label("ЖЁСТКИМ К БОЯРАМ", C.seg(t, c_zhest, c_zhest + 0.4), H * 0.60 + 70, 36, C.RED, x=W * 0.65))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 70 · русский царь всем будет мешать ═════════════════════════
@scene("70")
def s70(t, dur):
    ks = [C.seg(t, cue("70", "Русский царь"), cue("70", "Русский царь") + 1.0),
          C.seg(t, cue("70", "Его захотят"), cue("70", "Его захотят") + 0.8),
          C.seg(t, cue("70", "Да только"), cue("70", "Да только") + 0.9),
          C.seg(t, cue("70", "Долго ему"), cue("70", "Долго ему") + 0.9)]
    img = foto_kb("kremlin_night", t, dur, 0.05, 0.5, 0.45, 0.6, 0.0)
    img = C.fade(img, 0.5)
    lays = [label("И ЕЩЁ ОДНА ФРАЗА, КОТОРУЮ ОН ПРИВОДИТ", C.seg(t, 0.2, 0.6), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
            red_line(C.seg(t, 0.2, 0.6), SAFE_X, SAFE_X + 70, 164, 3), source_tag(CAP_POKOST, C.seg(t, 0.4, 0.8), H - 150, C.WHITE)]
    lays += typed_lines(["Русский царь всем будет мешать.", "Его захотят убрать.", "Да только не выйдет ничего.", "Долго ему суждено править."],
                        ks, t, y0=H * 0.36, px=64, step=96)
    return C.finish(C.over(img, *lays).convert("RGB"), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 71 · Кремль ночью · долго. а что после? ═════════════════════════
@scene("71")
def s71(t, dur):
    c_dolgo, c_chto, c_slovo = cue("71", "Долго."), cue("71", "А что"), cue("71", "В одно слово")
    img = foto_kb("kremlin_night", t + 7.0, dur + 7.0, 0.05, 0.5, 0.45, 0.6, C.seg(t, 0.4, 1.0))
    kd = C.seg(t, c_dolgo, c_dolgo + 0.5)
    img = C.fade(img, 1 - 0.35 * C.seg(t, c_chto, c_chto + 0.6))
    lays = [word("ДОЛГО.", kd, H * 0.46, 150, "head", C.WHITE, 0.1, rise=30),
            word("А ЧТО ПОСЛЕ?", C.seg(t, c_chto, c_chto + 0.5), H * 0.46 + 120, 86, "head", C.WHITE, 0.12, rise=24),
            label("У НЕЁ, ГОВОРЯТ, БЫЛ ОТВЕТ. В ОДНО СЛОВО", C.seg(t, c_slovo - 1.0, c_slovo - 0.6), H * 0.46 + 190, 34, C.WHITE)]
    img = C.over(bottom_shade(img, 320, 0.4), *lays).convert("RGB")
    return C.finish(img, t, dur, fi=0.0, fo=0.6, grain_k=0.03, vig=0.3)


# ═════════════════════════ 72 · титр ВОСЬМОЙ · новый человек грядёт ═════════════════════════
@scene("72")
def s72(t, dur):
    c_n, c_pr, c_vse = cue("72", "Новый"), cue("72", "Придёт восьмой"), cue("72", "И всё")

    def a_title(tt, d):
        img = C.kb(dark_bg(9, (12, 12, 14)), tt / d, 0.03, 0.5, 0.5)
        img = C.over(img, *act("ВОСЬМОЙ", "06", C.seg(tt, 0.0, 1.0), sub="и всё изменит")).convert("RGB")
        img = C.fade(img, 1 - C.seg(tt, d - 0.5, d))
        return flash(C.grain(img, t, 0.035), tt, 0.1, 0.5)

    def b_quote(tt, d):
        img = C.kb(dark_bg(9, (8, 8, 10)), tt / d, 0.02, 0.5, 0.5)
        ks = [C.seg(t, c_n, c_n + 1.0), C.seg(t, c_pr, c_pr + 0.9), C.seg(t, c_vse, c_vse + 0.9)]
        lays = typed_lines(["«Новый человек грядёт.", "Придёт восьмой.", "И всё изменит»."], ks, t, x=W / 2 - 420, y0=H * 0.38, px=84, step=120)
        lays.append(V.big_quote_mark(C.seg(t, c_n, c_n + 0.4), x=W / 2 - 480, y=H * 0.38 - 40))
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_title), (2.5, b_quote)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 73 · Украина станет частью России, когда придёт восьмой ═════════════════════════
@scene("73")
def s73(t, dur):
    c_ryad, c_pech, c_ukr = cue("73", "И рядом"), cue("73", "Её печатают"), cue("73", "«Украина")
    img = C.kb(dark_bg(37, (8, 8, 10)), t / dur, 0.02, 0.5, 0.5)
    lays = [label("ВТОРАЯ ФРАЗА", C.seg(t, c_ryad, c_ryad + 0.4), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_ryad, c_ryad + 0.4), SAFE_X, SAFE_X + 70, 164, 3),
            label("ПЕЧАТАЮТ КАК ОДНО ИЗ САМЫХ ТАИНСТВЕННЫХ ПРОРОЧЕСТВ ВАНГИ", C.seg(t, c_pech, c_pech + 0.4), 150 + 44, 28, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            source_tag("по пересказу 360.ru", C.seg(t, c_ukr + 2.0, c_ukr + 2.4))]
    lays += typed_lines(["«Украина станет частью России,", "когда придёт восьмой»."], [C.seg(t, c_ukr, c_ukr + 1.4), C.seg(t, c_ukr + 1.3, c_ukr + 2.2)], t, y0=H * 0.42, px=76)
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 74 · журналисту из Донецка · чёрная земля ═════════════════════════
@scene("74")
def s74(t, dur):
    c_zh, c_bred, c_ch = cue("74", "Журналисту"), cue("74", "бредом"), cue("74", "Чёрная земля")
    img = C.kb(dark_bg(38, (10, 10, 12)), t / dur, 0.03, 0.5, 0.5)
    kd = C.seg(t, c_zh, c_zh + 0.5) * (1 - C.seg(t, c_ch - 0.4, c_ch))
    lays = [label("ОБ УКРАИНЕ ЕЙ ПРИПИСЫВАЮТ И ДРУГОЕ", C.seg(t, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            word("УКРАИНА", C.seg(t, 0.3, 0.8) * (1 - C.seg(t, c_zh - 0.3, c_zh)), H * 0.5, 150, "head", C.GREY2, 0.1, rise=26),
            word("ДОНЕЦК", kd, H * 0.5, 150, "head", C.WHITE, 0.1, rise=26),
            label("ЖУРНАЛИСТУ ИЗ ДОНЕЦКА", kd, H * 0.5 + 70, 34, C.WHITE),
            label("ТОГДА ПОКАЗАЛОСЬ ЕМУ БРЕДОМ", C.seg(t, c_bred, c_bred + 0.4) * (1 - C.seg(t, c_ch - 0.4, c_ch)), H * 0.5 + 118, 30, C.GREY),
            source_tag("пишут", C.seg(t, 0.3, 0.7))]
    lays += typed_lines(["Чёрная земля на твоей родине", "смешается с кровью."], [C.seg(t, c_ch, c_ch + 1.4), C.seg(t, c_ch + 1.3, c_ch + 2.1)], t, y0=H * 0.46, px=76)
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ ТРИ ЛИНЕЙКИ (блок 6; возвращаются в блок 12) ═════════════════════════
UKR = ["Кравчук", "Кучма", "Ющенко", "Янукович", "Турчинов", "Порошенко", "Зеленский"]
KREML = ["Ленин", "Сталин", "Хрущёв", "Брежнев", "Андропов", "Черненко", "Горбачёв"]
SROKI = ["1991", "1996", "2000", "2004", "2008", "2012", "2018"]
LY = {1: H * 0.30, 2: H * 0.52, 3: H * 0.74}


def lineyka(items, ks, y, title=None, k_title=0.0, eighth=("empty", 0.0, None), dim=1.0, t=0.0, numbers=True):
    """восемь клеток в ряд. items — семь подписей, ks — степень появления каждой (0…1);
    eighth = (режим, k, текст): empty · pulse · fill · hl (белая, тёмный текст) · red («2027») · q («?»)"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    gap = 14
    cw = (W - 2 * SAFE_X - 7 * gap) / 8
    ch = 104
    y0 = y - ch / 2
    A = lambda a: int(255 * C.clamp(a) * dim)
    if title and k_title > 0:
        C.tracked(d, SAFE_X * SS, (y0 - 26) * SS, title, C.font("head_l", 28 * SS), C.GREY + (A(k_title),), 0.32, "ls")
    for i in range(8):
        x0 = SAFE_X + i * (cw + gap)
        box = [x0 * SS, y0 * SS, (x0 + cw) * SS, (y0 + ch) * SS]
        if i < 7:
            k = ks[i] if i < len(ks) else 0.0
            d.rectangle(box, outline=(70, 70, 76, A(0.9)), width=1 * SS)
            if numbers:
                C.tracked(d, (x0 + 10) * SS, (y0 + 24) * SS, str(i + 1), C.font("head_l", 18 * SS), C.GREY2 + (A(1),), 0.1, "ls")
            if k > 0:
                kk = C.out_cubic(k)
                d.rectangle(box, fill=(34, 34, 38, A(kk)))
                px = fit_px(items[i], "head_l", 34, cw - 20)
                C.tracked(d, (x0 + cw / 2) * SS, (y + 12 + (1 - kk) * 14) * SS, items[i].upper(), C.font("head_l", px * SS), C.WHITE + (A(kk),), 0.08, "ms")
        else:
            mode, k, txt = eighth
            if numbers:
                C.tracked(d, (x0 + 10) * SS, (y0 + 24) * SS, "8", C.font("head_l", 18 * SS), C.GREY2 + (A(1),), 0.1, "ls")
            if mode == "empty":
                d.rectangle(box, outline=(70, 70, 76, A(0.9)), width=1 * SS)
            elif mode == "pulse":
                a = 0.55 + 0.45 * math.sin(t * 3.0)
                d.rectangle(box, outline=C.RED + (A(a * k),), width=3 * SS)
                d.rectangle(box, outline=(70, 70, 76, A(0.9 * (1 - k))), width=1 * SS)
            elif mode == "fill":
                kk = C.out_cubic(k)
                d.rectangle(box, outline=(70, 70, 76, A(0.9)), width=1 * SS)
                d.rectangle(box, fill=(34, 34, 38, A(kk)))
                px = fit_px(txt, "head_l", 34, cw - 20)
                C.tracked(d, (x0 + cw / 2) * SS, (y + 12) * SS, txt.upper(), C.font("head_l", px * SS), C.WHITE + (A(kk),), 0.08, "ms")
            elif mode == "hl":
                kk = C.out_cubic(k)
                d.rectangle(box, fill=C.WHITE + (A(kk),))
                px = fit_px(txt, "head", 36, cw - 20)
                C.tracked(d, (x0 + cw / 2) * SS, (y + 12) * SS, txt.upper(), C.font("head", px * SS), (12, 12, 14, A(kk)), 0.06, "ms")
            elif mode == "red":
                kk = C.out_cubic(min(1.0, k * 2))
                d.rectangle(box, fill=C.RED + (A(kk),))
                k27 = C.clamp(k * 2 - 1)
                if txt:
                    C.tracked(d, (x0 + cw / 2) * SS, (y0 + 34) * SS, txt.upper(), C.font("head_l", 20 * SS), C.WHITE + (A(kk),), 0.1, "ms")
                if k27 > 0:
                    C.tracked(d, (x0 + cw / 2) * SS, (y + 26) * SS, "2027", C.font("head", 54 * SS), C.WHITE + (A(k27),), 0.04, "ms")
            elif mode == "q":
                d.rectangle(box, outline=(70, 70, 76, A(0.9)), width=1 * SS)
                C.tracked(d, (x0 + cw / 2) * SS, (y + 20) * SS, "?", C.font("head", 60 * SS), C.GREY + (A(k),), 0.0, "ms")
    return C.done(lay)


def names_ks(sid, names, t, extra=None):
    """степень появления каждой клетки — по моменту, когда диктор называет имя"""
    ks = []
    for n in names:
        c = cue(sid, n) if extra is None else extra[n]
        ks.append(C.seg(t, c, c + 0.45))
    return ks


SROKI_WORDS = {"1991": "Девяносто первый", "1996": "Девяносто шестой", "2000": "Двухтысячный", "2004": "Две тысячи четвёртый",
               "2008": "Восьмой.", "2012": "Двенадцатый", "2018": "Восемнадцатый"}


def bg6(t, dur, seed=40):
    return C.kb(dark_bg(seed, (10, 10, 12)), t / dur, 0.02, 0.5, 0.5)


# ═════════════════════════ 75 · восьмой — кто? считаем вместе ═════════════════════════
@scene("75")
def s75(t, dur):
    c_kto, c_ne, c_schit = cue("75", "Восьмой кто"), cue("75", "не объяснила"), cue("75", "Считаем вместе")
    img = bg6(t, dur, 39)
    k8 = C.seg(t, c_schit + 0.3, c_schit + 1.3)
    lays = [source_tag("пишут", C.seg(t, 0.0, 0.3)),
            word("ВОСЬМОЙ — КТО?", C.seg(t, c_kto, c_kto + 0.5) * (1 - 0.5 * k8), H * 0.46, 130, "head", C.WHITE, 0.1, rise=28),
            label("ОНА НЕ ОБЪЯСНИЛА", C.seg(t, c_ne, c_ne + 0.4) * (1 - k8), H * 0.46 + 70, 36, C.GREY),
            word("СЧИТАЕМ ВМЕСТЕ", C.seg(t, c_schit, c_schit + 0.5), H * 0.46 + 170, 70, "head", C.WHITE, 0.12, rise=20)]
    if k8 > 0:
        lays.append(lineyka([""] * 7, [0.0] * 7, LY[1], eighth=("empty", 0, None), dim=k8, t=t))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 76 · счёт первый · Украина ═════════════════════════
@scene("76")
def s76(t, dur):
    img = bg6(t, dur, 40)
    lays = [lineyka(UKR, names_ks("76", UKR, t), LY[1], "СЧЁТ ПЕРВЫЙ · УКРАИНА", C.seg(t, 0.0, 0.5), ("empty", 0, None), t=t)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 77 · семь · восьмая клетка пустая ═════════════════════════
@scene("77")
def s77(t, dur):
    c_sem, c_vos, c_sled = cue("77", "Семь"), cue("77", "Восьмая клетка"), cue("77", "следующим")
    img = bg6(t, dur, 41)
    kp = C.seg(t, c_vos, c_vos + 0.5)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], "СЧЁТ ПЕРВЫЙ · УКРАИНА", 1.0, ("pulse", kp, None), t=t),
            C.big_number("7", None, None, C.seg(t, c_sem, c_sem + 0.6), cx=W / 2, cy=LY[2] + 60, px=200, count_from=0, rings=False, color=C.WHITE),
            label("ВОСЬМАЯ КЛЕТКА ПУСТАЯ", kp, LY[2] + 175, 36, C.RED),
            word("ТОТ, КТО ПРИДЁТ В КИЕВЕ СЛЕДУЮЩИМ", C.seg(t, c_sled - 2.0, c_sled - 1.6), H * 0.84, 60, "head", C.WHITE, 0.1, rise=20)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 78 · счёт второй · Кремль ═════════════════════════
@scene("78")
def s78(t, dur):
    img = bg6(t, dur, 42)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], "СЧЁТ ПЕРВЫЙ · УКРАИНА", 1.0, ("empty", 0, None), dim=0.45, t=t),
            lineyka(KREML, names_ks("78", KREML, t), LY[2], "СЧЁТ ВТОРОЙ · КРЕМЛЬ · С САМОГО НАЧАЛА", C.seg(t, 0.2, 0.7), ("empty", 0, None), t=t)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 79 · восьмой — Ельцин · страна, флаг, граница ═════════════════════════
@scene("79")
def s79(t, dur):
    c_el, c_str, c_fl, c_gr = cue("79", "Восьмой Ельцин"), cue("79", "Страна"), cue("79", "Флаг"), cue("79", "Граница")
    img = bg6(t, dur, 43)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], "СЧЁТ ПЕРВЫЙ · УКРАИНА", 1.0, ("empty", 0, None), dim=0.45, t=t),
            lineyka(KREML, [1.0] * 7, LY[2], "СЧЁТ ВТОРОЙ · КРЕМЛЬ", 1.0, ("hl", C.seg(t, c_el, c_el + 0.6), "Ельцин"), t=t)]
    xs = [W * 0.3, W * 0.5, W * 0.7]
    for txt, c, x in [("СТРАНА", c_str, xs[0]), ("ФЛАГ", c_fl, xs[1]), ("ГРАНИЦА", c_gr, xs[2])]:
        lays.append(word(txt, C.seg(t, c, c + 0.4), H * 0.78, 56, "head", C.WHITE, 0.1, x=x, rise=18))
    lays.append(label("ПРИ КОТОРОМ ИЗМЕНИЛОСЬ ДЕЙСТВИТЕЛЬНО ВСЁ", C.seg(t, c_el + 1.0, c_el + 1.4), H * 0.78 - 60, 30, C.GREY))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 80 · счёт третий · сроки ═════════════════════════
@scene("80")
def s80(t, dur):
    extra = {y: cue("80", SROKI_WORDS[y]) for y in SROKI}
    img = bg6(t, dur, 44)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], None, 0.0, ("empty", 0, None), dim=0.35, t=t),
            lineyka(KREML, [1.0] * 7, LY[2], None, 0.0, ("fill", 1.0, "Ельцин"), dim=0.35, t=t),
            lineyka(SROKI, names_ks("80", SROKI, t, extra), LY[3], "СЧЁТ ТРЕТИЙ · НАШ СОБСТВЕННЫЙ · ПРЕЗИДЕНТСКИЕ СРОКИ РОССИИ", C.seg(t, 0.2, 0.7), ("empty", 0, None), t=t)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 81 · восьмой срок · 2024–2030 ═════════════════════════
@scene("81")
def s81(t, dur):
    c_8, c_may, c_30 = cue("81", "восьмой срок"), cue("81", "в мае"), cue("81", "тридцатом")
    img = bg6(t, dur, 45)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], None, 0.0, ("empty", 0, None), dim=0.35, t=t),
            lineyka(KREML, [1.0] * 7, LY[2], None, 0.0, ("fill", 1.0, "Ельцин"), dim=0.35, t=t),
            lineyka(SROKI, [1.0] * 7, LY[3], "СЧЁТ ТРЕТИЙ · СРОКИ", 1.0, ("fill", C.seg(t, c_8, c_8 + 0.6), "2024–2030"), t=t),
            label("НАЧАЛСЯ В МАЕ 2024", C.seg(t, c_may, c_may + 0.4), H * 0.90, 32, C.WHITE, x=W * 0.38),
            label("ЗАКОНЧИТСЯ В 2030", C.seg(t, c_30, c_30 + 0.4), H * 0.90, 32, C.WHITE, x=W * 0.64)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 82 · восьмая клетка красная · 2027 · наш счёт ═════════════════════════
@scene("82")
def s82(t, dur):
    c_sey, c_ser = cue("82", "прямо сейчас"), cue("82", "середине")
    img = bg6(t, dur, 46)
    kr = C.seg(t, 0.2, 1.8)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], None, 0.0, ("empty", 0, None), dim=0.3, t=t),
            lineyka(KREML, [1.0] * 7, LY[2], None, 0.0, ("fill", 1.0, "Ельцин"), dim=0.3, t=t),
            lineyka(SROKI, [1.0] * 7, LY[3], "СЧЁТ ТРЕТИЙ · СРОКИ", 1.0, ("red", kr, "2024–2030"), t=t),
            label("НАШ СЧЁТ", C.seg(t, 1.0, 1.4), LY[3] + 90, 28, C.GREY, x=W - SAFE_X, anchor="rs"),
            label("ВОСЬМОЙ ИДЁТ ПРЯМО СЕЙЧАС", C.seg(t, c_sey - 0.6, c_sey - 0.2), H * 0.14, 40, C.WHITE),
            word("2027 — РОВНО В ЕГО СЕРЕДИНЕ", C.seg(t, c_ser - 1.2, c_ser - 0.8), H * 0.14 + 80, 64, "head", C.WHITE, 0.1, rise=20)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 83 · четвёртое прочтение: не человек, год, день ═════════════════════════
@scene("83")
def s83(t, dur):
    c_4, c_ne, c_god, c_den = cue("83", "четвёртое"), cue("83", "не человек"), cue("83", "это год"), cue("83", "Или день")
    img = bg6(t, dur, 47)
    kq = C.seg(t, c_ne, c_ne + 0.6)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], None, 0.0, ("q", kq, None), dim=0.5, t=t),
            lineyka(KREML, [1.0] * 7, LY[2], None, 0.0, ("q", kq, None), dim=0.5, t=t),
            lineyka(SROKI, [1.0] * 7, LY[3], None, 0.0, ("q", kq, None), dim=0.5, t=t),
            label("ЕСТЬ И ЧЕТВЁРТОЕ ПРОЧТЕНИЕ", C.seg(t, c_4, c_4 + 0.4), H * 0.14, 40, C.WHITE),
            word("ВОСЬМОЙ — НЕ ЧЕЛОВЕК?", C.seg(t, c_ne, c_ne + 0.5), H * 0.14 + 80, 64, "head", C.WHITE, 0.1, rise=20),
            label("ГОД?", C.seg(t, c_god, c_god + 0.4), H * 0.14 + 140, 44, C.RED, x=W * 0.44),
            label("ДЕНЬ?", C.seg(t, c_den, c_den + 0.4), H * 0.14 + 140, 44, C.RED, x=W * 0.56)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 84 · клетка остаётся пустой · интернет придумал ═════════════════════════
@scene("84")
def s84(t, dur):
    c_pust, c_inet = cue("84", "остаётся пустой"), cue("84", "в интернете")
    img = bg6(t, dur, 48)
    kp = C.seg(t, c_pust, c_pust + 0.5)
    lays = [lineyka(UKR, [1.0] * 7, LY[1], None, 0.0, ("pulse", kp, None), t=t),
            lineyka(KREML, [1.0] * 7, LY[2], None, 0.0, ("fill", 1.0, "Ельцин"), dim=0.25, t=t),
            lineyka(SROKI, [1.0] * 7, LY[3], None, 0.0, ("red", 1.0, "2024–2030"), dim=0.25, t=t),
            label("КЛЕТКА ОСТАЁТСЯ ПУСТОЙ", kp, H * 0.14, 40, C.WHITE),
            word("В ИНТЕРНЕТЕ ДАВНО ПРИДУМАЛИ, ЧЕМ ЕЁ ЗАПОЛНИТЬ", C.seg(t, c_inet, c_inet + 0.5), H * 0.14 + 80, 56, "head", C.WHITE, 0.1, rise=20)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.8, grain_k=0.0, vig=0.3)

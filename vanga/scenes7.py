#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Блок 9 «КТО ЭТА ЖЕНЩИНА» и блок 10 «КТО ЭТО ЗАПИСАЛ» (часть вторая, суше) — сцены 105-121 (седьмой кусок).
Реплики — по словам абзаца (cue), голос planeta910, границы по тишинам."""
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
from scenes import scene, BALKAN, G1, G1_FACE, CAP_1974, NOVA, NOVA_BW
from scenes2 import act, foto_kb, HRON, date_card, V0
from scenes4 import source_tag, bottom_shade
from scenes5 import ko_video, ko_okno, KO, typed_lines, CAP_KO, CAP_POKOST

PARA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "golos", "planeta910", "planeta910.txt"),
            encoding="utf-8").read().strip().split("\n\n")
PSID = {"105": 0, "106": 1, "107": 2, "108": 3, "109": 4, "110": 5, "111": 6, "112": 7, "113": 8, "114": 9, "115": 10,
        "116": 11, "117": 12, "118": 13, "120": 14, "121": 15}


def cue(sid, words, end=False):
    sc = C.scene_info(sid)
    p = PARA[PSID[sid]]
    i = p.find(words)
    assert i >= 0, (sid, words)
    if end:
        i += len(words)
    return sc["insert"] + (i / len(p)) * (sc["voice_end"] - sc["voice_start"])


FE = "b_fe_1556.mp4"          # «Феномен», кусок с 951,24 с: Ванга у дома, люди во дворе, лицо крупно 1:02–1:08
V5 = "v5_g1_4105.mp4"         # Горещо 1 с 2460,28: дом-музей, интерьер 1:15–1:21
KO_K5 = "k_ko_0000.mp4"       # Косторной с 0: К5 0:13–0:22 + 0:41–0:48,5
CAP_FE = ("Ванга", "Петрич · архив", "фильм «Феномен»")
CAP_MUZEY = ("Петрич", "дом-музей Ванги", "фильм Nova «Ванга: между два свята»")
FE_CROP = dict(zoom=1.3, cx=0.5, cy=0.45)

V.SHOTS.update({
    "asianage": ("shot_asianage.png", "THE ASIAN AGE", "19 марта 2018 · со ссылкой на Birmingham Mail", "Blind psychic Baba Vanga predicted Vladimir Putin would rule world", ""),
    "latintimes": ("shot_latintimes.png", "LATIN TIMES", "28 марта 2022", "Vladimir Putin To Become Lord of the World, Claims Blind Psychic Baba Vanga", ""),
    "bitterwinter": ("shot_bitterwinter.png", "BITTER WINTER", "19 марта 2022 · Массимо Интровинье", "Baba Vanga: Did the Bulgarian Seer Predict Putin's Victory in Ukraine?", ""),
})
V.SHOT_VIEW.update({"asianage": (800, 1100), "latintimes": (950, 1100), "bitterwinter": (650, 1000)})


PORTRETY = {
    "putin80": ("hronika/putin_young_1980.jpg", ["Владимир Путин", "в форме КГБ · 1980-е", "Викисклад · CC BY 4.0"]),
    "sidorov": ("hronika/sidorov_valentin.jpg", ["Валентин Сидоров", "писатель · 1932–1999", "Викисклад"]),   # на Викискладе нет — карточка без фото
    "roerich": ("hronika/roerich_nicholas.jpg", ["Николай Рерих", "рисунок Ф. Шаляпина · 1917", "Викисклад · public domain"]),   # его слово 30.11: рисунок годится
    "zhivkova_p": ("hronika/Zhivkova_Order_1976.jpg", ["Людмила Живкова · 1976", "Викисклад · CC BY-SA 4.0"]),
}


def portret_k(key, w, h, bw=False, cy_crop=0.22):
    """отпечаток по ключу PORTRETY; если файла нет — None (сцена собирается без него)"""
    name, lines = PORTRETY[key]
    if not os.path.exists(C.apath(name)):
        return None
    return V.portret(name, w, h, lines, bw=bw, cy_crop=cy_crop)


def dry_bg(t, dur, seed=70):
    """часть вторая — суше: бумажный тон на тёмном"""
    return C.kb(dark_bg(seed, (16, 15, 14)), t / dur, 0.02, 0.5, 0.5)


# ═════════════════════════ 105 · Ванга принимает · 1911 · Струмица · ураган ═════════════════════════
@scene("105")
def s105(t, dur):
    c_rod, c_12, c_glaza, c_vrachi = cue("105", "Родилась"), cue("105", "В двенадцать"), cue("105", "Глаза"), cue("105", "На врачей")

    def a_vanga(tt, d):
        fr = V.vanga("fe1", FE, tt, 62.0, push=0.03, hand=2.0, k_grade=0.75, **FE_CROP)
        lays = [C.caption(*CAP_FE, k=C.seg(tt, 0.4, 1.0)),
                word("ВАНГЕЛИЯ ПАНДЕВА", C.seg(tt, 3.0, 3.5), H * 0.80, 90, "head", C.WHITE, 0.12, rise=24)]
        return flash(C.over(bottom_shade(fr, 320, 0.45), *lays).convert("RGB"), tt, 0.08, 0.35)

    def b_map(tt, d):
        base = K.base(BALKAN, hot="Bulgaria")
        base = Image.fromarray(np.clip(np.asarray(base, np.float32) * 1.5, 0, 255).astype(np.uint8), "RGB")
        lays = [K.city_layer(["Струмица"], C.seg(tt, 0.2, 0.6), okno=BALKAN, px=40), K.date_tag("1911", C.seg(tt, 0.1, 0.5), sub="Струмица")]
        img = C.over(base, *lays).convert("RGB")
        return flash(C.grain(C.kb(img, tt / d, 0.06, 0.5, 0.45), t, 0.03), tt, 0.08, 0.35)

    def c_uragan(tt, d):
        img = dry_bg(tt, d, 71)
        c0 = c_12
        lays = [C.big_number("12", None, "ЛЕТ", C.seg(tt, 0.0, 0.6), cx=W * 0.22, cy=H * 0.5, px=260, count_from=0, rings=False, color=C.WHITE),
                word("УРАГАН", C.seg(tt, 0.6, 1.0), H * 0.46, 96, "head", C.WHITE, 0.12, x=W * 0.62, rise=24),
                label("ГЛАЗА ЗАБИЛО ПЕСКОМ", C.seg(tt, c_glaza - c0, c_glaza - c0 + 0.4), H * 0.46 + 60, 34, C.WHITE, x=W * 0.62),
                label("НА ВРАЧЕЙ У СЕМЬИ НЕ БЫЛО ДЕНЕГ", C.seg(tt, c_vrachi - c0, c_vrachi - c0 + 0.4), H * 0.46 + 104, 30, C.GREY, x=W * 0.62)]
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_vanga), (c_rod, b_map), (c_12, c_uragan)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 106 · Петрич с 1942 · комната · сахар · 100 000 в год ═════════════════════════
@scene("106")
def s106(t, dur):
    c_komn, c_gost, c_sahar, c_luch, c_sto = cue("106", "Принимает"), cue("106", "Гость"), cue("106", "кусок сахара"), cue("106", "В лучшие"), cue("106", "до ста тысяч")

    def a_dom(tt, d):
        fr = V.vanga("v5m", V5, tt, 79.0, push=0.025, hand=1.8, k_grade=0.7, **NOVA)
        lays = [C.caption(*CAP_MUZEY, k=C.seg(tt, 0.3, 0.9)), K.date_tag("С 1942", C.seg(tt, 0.1, 0.5), sub="Петрич"),
                label("ПРИНИМАЕТ В МАЛЕНЬКОЙ КОМНАТЕ", C.seg(tt, c_komn + 0.3, c_komn + 0.7), H * 0.80, 36, C.WHITE)]
        return flash(C.over(bottom_shade(fr, 300, 0.4), *lays).convert("RGB"), tt, 0.08, 0.35)

    def b_sahar(tt, d):
        img = dry_bg(tt, d, 72)
        lays = [word("КУСОК САХАРА", C.seg(tt, c_sahar - c_gost, c_sahar - c_gost + 0.5), H * 0.46, 110, "head", C.WHITE, 0.12, rise=26),
                label("НОЧЬ ПРОЛЕЖАЛ У ГОСТЯ ПОД ПОДУШКОЙ", C.seg(tt, c_sahar - c_gost + 0.8, c_sahar - c_gost + 1.2), H * 0.46 + 64, 34, C.GREY)]
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    def c_sto_tys(tt, d):
        img = dry_bg(tt, d, 73)
        k = C.seg(tt, c_sto - c_luch - 0.3, c_sto - c_luch + 1.2)
        lays = [label("В ЛУЧШИЕ ГОДЫ", C.seg(tt, 0.0, 0.4), H * 0.5 - 200, 40),
                C.big_number("100 000", None, "ЧЕЛОВЕК В ГОД", k, cx=W / 2, cy=H * 0.5 + 30, px=280, count_from=0)]
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_dom), (c_gost, b_sahar), (c_luch, c_sto_tys)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 107 · 11 августа 1996 · её не стало ═════════════════════════
@scene("107")
def s107(t, dur):
    c_net = cue("107", "Её не стало")

    def a_date(tt, d):
        return date_card("11 АВГУСТА 1996", C.seg(tt, 0.0, 1.0), sub="ПЕТРИЧ")

    def b_vanga(tt, d):
        fr = V.vanga("fe0", FE, tt, 0.5, push=0.02, hand=1.5, k_grade=0.8, bw=1.0, **FE_CROP)
        fr = C.fade(fr, 1 - 0.5 * C.seg(tt, 0.0, 1.5))
        lays = [C.caption(*CAP_FE, k=C.seg(tt, 0.3, 0.8)), word("ЕЁ НЕ СТАЛО", C.seg(tt, 0.3, 0.8), H * 0.5 + 40, 120, "head", C.WHITE, 0.14, rise=26)]
        return C.over(fr, *lays).convert("RGB")

    fn, tt, d = shots(t, [(0.0, a_date), (c_net - 0.2, b_vanga)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.5, grain_k=0.03, vig=0.3)


# ═════════════════════════ 108 · ни книги · ни записки · ни интервью ═════════════════════════
@scene("108")
def s108(t, dur):
    c_kn, c_zap, c_nich, c_int = cue("108", "Ни одной книги"), cue("108", "Ни одной записки"), cue("108", "Она ничего"), cue("108", "не дала")
    img = dry_bg(t, dur, 74)
    lays = [label("И ОДНА ПОДРОБНОСТЬ", C.seg(t, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3)]
    for txt, c, x in [("КНИГ", c_kn, W * 0.22), ("ЗАПИСОК", c_zap, W * 0.5), ("ИНТЕРВЬЮ С 1980", c_int, W * 0.78)]:
        k = C.seg(t, c, c + 0.6)
        if k > 0:
            lays.append(C.big_number("0", None, txt, k, cx=x, cy=H * 0.5, px=260, count_from=0, rings=False, color=C.WHITE))
    lays.append(label("ОНА НИЧЕГО НЕ ЗАПИСЫВАЛА", C.seg(t, c_nich, c_nich + 0.4), H * 0.84, 36, C.WHITE))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 109 · Ванга без слов · откуда мы знаем хоть одно её слово? ═════════════════════════
@scene("109")
def s109(t, dur):
    c_q = cue("109", "Тогда")

    def a_vanga(tt, d):
        fr = V.vanga("v0f", V0, tt, 87.0, push=0.03, hand=2.0, k_grade=0.75, bw=0.6, **NOVA)
        fr = C.fade(fr, C.seg(tt, 0.0, 1.2))
        return C.over(fr, C.caption("Ванга", "запись беседы", "фильм Nova «Ванга: между два свята»", k=C.seg(tt, 1.0, 1.6))).convert("RGB")

    def b_q(tt, d):
        img = C.kb(dark_bg(9, (6, 6, 8)), tt / d, 0.02, 0.5, 0.5)
        lays = typed_lines(["Тогда откуда мы знаем", "хоть одно её слово?"], [C.seg(tt, 0.0, 1.2), C.seg(tt, 1.1, 2.0)], t, x=W / 2 - 440, y0=H * 0.42, px=84, step=120)
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_vanga), (c_q - 0.3, b_q)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.6, grain_k=0.0, vig=0.3)


# ═════════════════════════ 110 · ЧАСТЬ ВТОРАЯ. ПРОВЕРКА · начнём с Владимира ═════════════════════════
@scene("110")
def s110(t, dur):
    c_n = cue("110", "Начнём")

    def a_black(tt, d):
        return black()

    def b_title(tt, d):
        img = C.kb(dark_bg(9, (14, 13, 12)), tt / d, 0.03, 0.5, 0.5)
        img = C.over(img, *act("ПРОВЕРКА", "ЧАСТЬ ВТОРАЯ", C.seg(tt, 0.0, 1.2))).convert("RGB")
        return flash(C.grain(img, t, 0.035), tt, 0.1, 0.5)

    def c_vlad(tt, d):
        img = dry_bg(tt, d, 75)
        return C.grain(C.over(img, word("НАЧНЁМ С ВЛАДИМИРА", C.seg(tt, 0.0, 0.5), H * 0.5 + 30, 110, "head", C.WHITE, 0.12, rise=26)).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_black), (2.5, b_title), (c_n, c_vlad)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ шкала источника: 1979 → 1995 → 2018 → 2022 ═════════════════════════
YEARS = [("1979", "встреча · Петрич"), ("1995", "книга Сидорова"), ("2018", "Birmingham Mail"), ("2022", "The Sun и другие")]


def shkala_ist(k_line, ks, y=H * 0.56, brace=0.0):
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    x0, x1 = SAFE_X + 80, W - SAFE_X - 80
    xs = [x0 + (x1 - x0) * i / 3 for i in range(4)]
    d.line([(x0 * s, y * s), ((x0 + (x1 - x0) * C.out_cubic(k_line)) * s, y * s)], fill=(110, 108, 104, 255), width=2 * s)
    for i, ((yr, sub), x) in enumerate(zip(YEARS, xs)):
        a = int(255 * C.clamp(ks[i]))
        if a <= 0:
            continue
        d.ellipse([(x - 10) * s, (y - 10) * s, (x + 10) * s, (y + 10) * s], fill=C.RED + (a,))
        C.tracked(d, x * s, (y - 36) * s, yr, C.font("head", 64 * s), C.WHITE + (a,), 0.04, "ms")
        C.tracked(d, x * s, (y + 52) * s, sub.upper(), C.font("head_l", 24 * s), C.GREY + (a,), 0.28, "ms")
    if brace > 0:
        a = int(255 * brace)
        xa, xb = xs[0], xs[1]
        d.line([(xa * s, (y + 86) * s), (xb * s, (y + 86) * s)], fill=C.RED + (a,), width=3 * s)
        C.tracked(d, ((xa + xb) / 2) * s, (y + 126) * s, "16 ЛЕТ", C.font("head", 40 * s), C.RED + (a,), 0.06, "ms")
    return C.done(lay)


# ═════════════════════════ 111 · Сидоров · 1979 · магнитофона не было · книга 1995 ═════════════════════════
@scene("111")
def s111(t, dur):
    c_sid, c_79, c_mag, c_kn, c_16 = cue("111", "Советский писатель"), cue("111", "в семьдесят девятом"), cue("111", "Магнитофона"), cue("111", "Книга"), cue("111", "Через шестнадцать")
    img = dry_bg(t, dur, 76)
    lays = [label("ФРАЗУ ПРО СЛАВУ ВЛАДИМИРА ПРИНЁС ОДИН ЧЕЛОВЕК", C.seg(t, 0.1, 0.5), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            word("ВАЛЕНТИН СИДОРОВ", C.seg(t, c_sid, c_sid + 0.5), H * 0.34, 80, "head", C.WHITE, 0.12, x=SAFE_X, anchor="ls", rise=22),
            label("СОВЕТСКИЙ ПИСАТЕЛЬ", C.seg(t, c_sid + 0.4, c_sid + 0.8), H * 0.34 + 44, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
            shkala_ist(C.seg(t, c_79, c_79 + 1.5), [C.seg(t, c_79, c_79 + 0.4), C.seg(t, c_kn, c_kn + 0.4), 0.0, 0.0], brace=C.seg(t, c_16, c_16 + 0.5)),
            label("МАГНИТОФОНА НЕ БЫЛО", C.seg(t, c_mag, c_mag + 0.4), H * 0.86, 36, C.RED)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 112 · 1979: Путину 26 · в книге его нет · не о человеке ═════════════════════════
@scene("112")
def s112(t, dur):
    c_26, c_of, c_net, c_fam, c_vlad, c_ne = cue("112", "двадцать шесть"), cue("112", "младший офицер"), cue("112", "В книге Сидорова"), cue("112", "ни фамилии"), cue("112", "А слова о владыке"), cue("112", "Не о человеке")
    img = dry_bg(t, dur, 77)
    kn = C.seg(t, c_net, c_net + 0.6)
    lays = [K.date_tag("1979", C.seg(t, 0.1, 0.5)),
            C.big_number("26", None, "ЛЕТ", C.seg(t, c_26, c_26 + 0.6) * (1 - kn), cx=W * 0.25, cy=H * 0.46, px=240, count_from=0, rings=False, color=C.WHITE),
            label("МЛАДШИЙ ОФИЦЕР · ЛЕНИНГРАД", C.seg(t, c_of, c_of + 0.4) * (1 - kn), H * 0.46 + 150, 34, C.GREY, x=W * 0.25)]
    # справа — фото молодого Путина тех лет (его замечание 30.11 п.4); после «в книге его нет» отпечаток отходит в полутень
    pt = portret_k("putin80", 400, 500, cy_crop=0.15)
    if pt is not None:
        lays.append(V.portret_layer(pt, W * 0.70, H * 0.47, C.seg(t, c_26 - 0.3, c_26 + 0.4), ang=-2.5, a=1 - 0.65 * kn))
    xw = W * 0.40 if pt is not None else W / 2
    if kn > 0:
        lays.append(word("В КНИГЕ СИДОРОВА ЕГО НЕТ", kn, H * 0.40, 86, "head", C.WHITE, 0.12, x=xw, rise=24, maxw=W * 0.58))
        lays.append(label("НИ ФАМИЛИИ · НИ ОДНОЙ ДАТЫ", C.seg(t, c_fam, c_fam + 0.4), H * 0.40 + 60, 36, C.GREY, x=xw))
        lays.append(label("СЛОВА О ВЛАДЫКЕ — О ДУХОВНОЙ ВЛАСТИ РОССИИ", C.seg(t, c_vlad + 0.8, c_vlad + 1.2), H * 0.64, 34, C.WHITE, x=xw))
        lays.append(word("НЕ О ЧЕЛОВЕКЕ", C.seg(t, c_ne, c_ne + 0.5), H * 0.64 + 90, 70, "head", C.RED, 0.12, x=xw, rise=20))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 113 · Сидоров — Рерих — Живкова · «Людмила и Ванга» · узкий круг ═════════════════════════
def dossier(x, y, w_, h_, title, lines, k, accent=False, foto=None):
    """карточка-досье; foto — ключ PORTRETY: снимок слева внутри карточки, текст сдвигается вправо (его замечание 30.11 п.5)"""
    lay = C.layer()
    d = ImageDraw.Draw(lay)
    s = SS
    a = int(255 * C.clamp(k))
    if a <= 0:
        return C.done(lay)
    d.rectangle([x * s, y * s, (x + w_) * s, (y + h_) * s], fill=(28, 27, 26, a), outline=(90, 88, 84, a), width=1 * s)
    d.rectangle([x * s, y * s, (x + 6) * s, (y + h_) * s], fill=(C.RED if accent else (120, 118, 114)) + (a,))
    tx = x + 28
    ph = None
    if foto is not None and foto in PORTRETY and os.path.exists(C.apath(PORTRETY[foto][0])):
        pw = h_ - 36
        ph = C.foto(PORTRETY[foto][0]).convert("RGB")
        r = max(pw / ph.size[0], pw / ph.size[1])
        ph = ph.resize((max(1, int(ph.size[0] * r)), max(1, int(ph.size[1] * r))), Image.LANCZOS)
        x0 = (ph.size[0] - pw) // 2
        y0 = int((ph.size[1] - pw) * 0.15)
        ph = V.grade(ph.crop((x0, y0, x0 + pw, y0 + pw)), 0.7).resize((pw * s, pw * s), Image.LANCZOS)
        d.rectangle([int((x + 22) * s), int((y + 18) * s), int((x + 22 + pw) * s), int((y + 18 + pw) * s)], outline=(110, 106, 100, a), width=1 * s)
        tx = x + 22 + pw + 26
    C.tracked(d, tx * s, (y + 52) * s, title.upper(), C.font("head", 40 * s), C.WHITE + (a,), 0.06, "ls")
    yy = y + 100
    for ln in lines:
        C.tracked(d, tx * s, yy * s, ln.upper(), C.font("head_l", 26 * s), C.GREY + (a,), 0.22, "ls")
        yy += 40
    out = C.done(lay)
    if ph is not None:
        phl = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0))
        phl.paste(ph.convert("RGBA"), (int((x + 22) * s), int((y + 18) * s)))
        out = Image.alpha_composite(C.alpha(C.done(phl), C.clamp(k)), out)
    return out


@scene("113")
def s113(t, dur):
    c_sid, c_zhiv, c_kniga, c_krug, c_veril = cue("113", "Сидоров возглавлял"), cue("113", "Людмила Живкова"), cue("113", "Его книга"), cue("113", "один узкий круг"), cue("113", "верил заранее")
    img = dry_bg(t, dur, 78)
    k1, k2, k3 = C.seg(t, c_sid, c_sid + 0.6), C.seg(t, c_zhiv, c_zhiv + 0.6), C.seg(t, c_kniga, c_kniga + 0.8)
    cw, ch = 700, 240
    lays = [label("И ПОСМОТРИТЕ, КТО ОН", C.seg(t, 0.1, 0.5), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.1, 0.5), SAFE_X, SAFE_X + 70, 164, 3),
            dossier(SAFE_X + 40, H * 0.26, cw, ch, "Валентин Сидоров", ["СССР · комиссия", "по наследию Рериха"], k1, foto="sidorov"),
            dossier(W - SAFE_X - 40 - cw, H * 0.26, cw, ch, "Людмила Живкова", ["Болгария · государственная", "программа имени Рериха"], k2, foto="zhivkova_p")]
    # Рерих — отпечаток между карточками, появляется с линией «книга» (его замечание 30.11 п.5: насытить сцену)
    pr = portret_k("roerich", 230, 290, bw=True, cy_crop=0.1)
    if pr is not None:
        lays.append(V.portret_layer(pr, W / 2, H * 0.26 + ch / 2, C.seg(t, c_zhiv + 0.9, c_zhiv + 1.5), ang=3.0, rise=40))
    if k3 > 0:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        xa, xb, y = SAFE_X + 40 + cw, W - SAFE_X - 40 - cw, H * 0.26 + ch / 2
        d.line([(xa * SS, y * SS), ((xa + (xb - xa) * C.out_cubic(k3)) * SS, y * SS)], fill=C.RED + (255,), width=4 * SS)
        lays.append(C.done(lay))
        lays.append(dossier(W / 2 - 300, H * 0.26 + ch + 70, 600, 170, "«Людмила и Ванга»", ["Валентин Сидоров · 1995"], C.seg(t, c_kniga + 0.6, c_kniga + 1.1), accent=True))
    lays.append(word("ОДИН УЗКИЙ КРУГ ЛЮДЕЙ", C.seg(t, c_krug, c_krug + 0.5), H * 0.86, 64, "head", C.WHITE, 0.1, rise=20))
    lays.append(label("КОТОРЫЙ В ЭТУ СУДЬБУ ВЕРИЛ ЗАРАНЕЕ", C.seg(t, c_veril - 1.2, c_veril - 0.8), H * 0.86 + 50, 30, C.GREY))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 114 · таблоиды 2018 и 2022 · апокриф ═════════════════════════
@scene("114")
def s114(t, dur):
    c_tab, c_18, c_22, c_intro, c_apo = cue("114", "британские таблоиды"), cue("114", "В две тысячи восемнадцатом"), cue("114", "в двадцать втором"), cue("114", "Массимо"), cue("114", "апокриф")
    img = dry_bg(t, dur, 79)
    ka, kb = C.seg(t, c_18, c_18 + 0.7), C.seg(t, c_22, c_22 + 0.7)
    kap = C.seg(t, c_apo, c_apo + 0.6)
    lays = [label("ФАМИЛИЮ К ЦИТАТЕ ПРИПИСАЛИ БРИТАНСКИЕ ТАБЛОИДЫ", C.seg(t, c_tab - 0.5, c_tab - 0.1), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, c_tab - 0.5, c_tab - 0.1), SAFE_X, SAFE_X + 70, 164, 3)]
    if ka > 0:
        lays.append(V.card_layer(V.page_card("asianage", (1000, 600)), W * 0.30, H * 0.52 - (1 - C.out_cubic(ka)) * 40, scale=0.78 * (1 - 0.3 * kap), tilt=0.0, rot=-2.0, a=ka * (1 - 0.5 * kap)))
        lays.append(V.outlet_tag("asianage", C.seg(t, c_18 + 0.5, c_18 + 0.9) * (1 - kap), x=W * 0.30 + 380, y=H * 0.52 + 300))
    if kb > 0:
        lays.append(V.card_layer(V.page_card("latintimes", (1000, 600)), W * 0.70, H * 0.52 - (1 - C.out_cubic(kb)) * 40, scale=0.84 * (1 - 0.3 * kap), tilt=0.0, rot=2.0, a=kb * (1 - 0.5 * kap)))
        lays.append(V.outlet_tag("latintimes", C.seg(t, c_22 + 0.5, c_22 + 0.9) * (1 - kap), x=W * 0.70 + 400, y=H * 0.52 + 300))
    if kap > 0:
        lays.append(word("АПОКРИФ", kap, H * 0.5 + 40, 190, "head", C.RED, 0.14, rise=30))
        lays.append(label("МАССИМО ИНТРОВИНЬЕ · BITTER WINTER · ПРОВЕРИЛ ПЕРВОИСТОЧНИК", C.seg(t, c_apo + 0.5, c_apo + 0.9), H * 0.5 + 110, 30, C.WHITE))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 115-116 · три фразы рядом · исключают друг друга · три рассказчика ═════════════════════════
COLS = [("ВЛАДЫКА МИРА", "станет владыкой мира"), ("НЕ У ВЛАСТИ К 2027", "к началу двадцать седьмого его у власти не будет"), ("ДО САМОЙ СМЕРТИ", "будет править до самой смерти")]


def columns(ks, cross=0.0, dim=1.0):
    lays = []
    xs = [W * 0.2, W * 0.5, W * 0.8]
    for i, ((hd, sub), x, k) in enumerate(zip(COLS, xs, ks)):
        if k <= 0:
            continue
        kk = k * dim
        lays.append(label(["ПЕРВАЯ", "ВТОРАЯ", "ТРЕТЬЯ"][i], kk, H * 0.40 - 80, 30, C.GREY, x=x))
        lays.append(word(hd, kk, H * 0.40 + 20, 54, "head", C.WHITE, 0.08, x=x, anchor="ms", rise=18, maxw=W * 0.28))
        lays.append(red_line(kk, x - 50, x + 50, H * 0.40 + 46, 3))
        lays.append(label(sub.upper(), kk, H * 0.40 + 92, 24, C.GREY2, x=x, track=0.2))
    if cross > 0:
        lay = C.layer()
        d = ImageDraw.Draw(lay)
        a = int(255 * cross)
        for xa, xb in [(xs[0], xs[1]), (xs[1], xs[2])]:
            xm = (xa + xb) / 2
            d.line([((xm - 18) * SS, (H * 0.40 - 10) * SS), ((xm + 18) * SS, (H * 0.40 + 26) * SS)], fill=C.RED + (a,), width=4 * SS)
            d.line([((xm + 18) * SS, (H * 0.40 - 10) * SS), ((xm - 18) * SS, (H * 0.40 + 26) * SS)], fill=C.RED + (a,), width=4 * SS)
        lays.append(C.done(lay))
    return lays


@scene("115")
def s115(t, dur):
    c1, c2, c3 = cue("115", "Первая"), cue("115", "Вторая"), cue("115", "Третья")
    img = dry_bg(t, dur, 80)
    lays = [label("ТРИ ФРАЗЫ О НЁМ · РЯДОМ", C.seg(t, 0.2, 0.6), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(t, 0.2, 0.6), SAFE_X, SAFE_X + 70, 164, 3)]
    lays += columns([C.seg(t, c1, c1 + 0.5), C.seg(t, c2, c2 + 0.5), C.seg(t, c3, c3 + 0.5)])
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


@scene("116")
def s116(t, dur):
    c_isk, c_ne, c_tri = cue("116", "исключают"), cue("116", "не одна Ванга"), cue("116", "три рассказчика")
    img = dry_bg(t, dur, 81)
    k3 = C.seg(t, c_tri, c_tri + 0.7)
    lays = [label("ТРИ ФРАЗЫ О НЁМ · РЯДОМ", 1.0, 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(1.0, SAFE_X, SAFE_X + 70, 164, 3)]
    lays += columns([1.0, 1.0, 1.0], cross=C.seg(t, c_isk, c_isk + 0.5), dim=1 - 0.5 * k3)
    lays.append(label("ЭТО НЕ ОДНА ВАНГА", C.seg(t, c_ne, c_ne + 0.4), H * 0.70, 36, C.WHITE))
    if k3 > 0:
        lays.append(C.big_number("3", None, "РАССКАЗЧИКА", k3, cx=W / 2, cy=H * 0.84, px=150, count_from=0, rings=False))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 117 · «комментаторы говорят» · имени нет · мелкий шрифт · хозяин мира ═════════════════════════
@scene("117")
def s117(t, dur):
    c_otk, c_pish, c_imeni, c_zap, c_melk, c_drug, c_hoz = cue("117", "Откуда"), cue("117", "Издания пишут"), cue("117", "Имени нет"), cue("117", "Записи нет"), cue("117", "мелким шрифтом"), cue("117", "другое издание"), cue("117", "хозяином мира")

    def a_line(tt, d):
        img, fb = V.sentence_view("newsner", C.seg(tt, 1.0, 5.0), t)
        img = V.top_shade(C.fade(img, 0.55), 420, 0.85)
        lays = [V.outlet_tag("newsner", C.seg(tt, 0.3, 0.7)),
                label("ОТКУДА СТРОКА ПРО ДВАДЦАТЬ СЕДЬМОЙ?", C.seg(tt, 0.1, 0.5), 150, 36, C.WHITE, x=SAFE_X, anchor="ls", track=0.3),
                label("«КОММЕНТАТОРЫ ГОВОРЯТ, ЧТО ОНА ПРЕДСКАЗАЛА»", C.seg(tt, c_pish - c_otk, c_pish - c_otk + 0.4), 150 + 44, 30, C.GREY, x=SAFE_X, anchor="ls", track=0.3),
                word("ИМЕНИ НЕТ", C.seg(tt, c_imeni - c_otk, c_imeni - c_otk + 0.4), H - 160, 70, "head", C.WHITE, 0.1, x=SAFE_X, anchor="ls", rise=20),
                word("ЗАПИСИ НЕТ", C.seg(tt, c_zap - c_otk, c_zap - c_otk + 0.4), H - 160, 70, "head", C.WHITE, 0.1, x=W * 0.5, anchor="ls", rise=20)]
        return flash(C.over(bottom_shade(img, 460, 0.9), *lays).convert("RGB"), tt, 0.08, 0.3)

    def b_melk(tt, d):
        img = dry_bg(tt, d, 82)
        lays = [label("ТАМ ЖЕ, МЕЛКИМ ШРИФТОМ", C.seg(tt, 0.0, 0.4), 150, 36, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3),
                label("она ничего не записывала · ни одно её предсказание не доказано".upper(), C.seg(tt, 0.5, 1.0), H * 0.46, 26, C.GREY, track=0.2)]
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    def c_hozyain(tt, d):
        img = dry_bg(tt, d, 83)
        kq = C.seg(tt, c_hoz - c_drug - 1.0, c_hoz - c_drug + 0.4)
        lays = [label("В ТЕ ЖЕ НЕДЕЛИ ДРУГОЕ ИЗДАНИЕ ПЕЧАТАЕТ ОБРАТНОЕ", C.seg(tt, 0.0, 0.4), 150, 34, C.WHITE, x=SAFE_X, anchor="ls", track=0.3), red_line(C.seg(tt, 0.0, 0.4), SAFE_X, SAFE_X + 70, 164, 3),
                source_tag("по публикации WION", C.seg(tt, 0.4, 0.8))]
        lays += V.quote_lines(["В 2027 Путин станет", "хозяином мира."], [kq, C.seg(tt, c_hoz - c_drug - 0.2, c_hoz - c_drug + 0.6)], y0=H * 0.44, px=84)
        return C.grain(C.over(img, *lays).convert("RGB"), t, 0.035)

    fn, tt, d = shots(t, [(0.0, a_line), (c_melk - 0.3, b_melk), (c_drug - 0.3, c_hozyain)], dur)
    return C.finish(fn(tt, d), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 118 · а что говорит её кум · послушайте его самого ═════════════════════════
@scene("118")
def s118(t, dur):
    c_kum, c_posl = cue("118", "называет себя"), cue("118", "Послушайте")
    img = dry_bg(t, dur, 84)
    lays = [word("СЕРГЕЙ КОСТОРНОЙ", C.seg(t, 1.5, 2.0), H * 0.46, 100, "head", C.WHITE, 0.12, rise=26),
            label("НАЗЫВАЕТ СЕБЯ ЕЁ КУМОМ", C.seg(t, c_kum, c_kum + 0.4), H * 0.46 + 64, 36, C.GREY),
            word("ПОСЛУШАЙТЕ ЕГО САМОГО", C.seg(t, c_posl, c_posl + 0.5), H * 0.72, 60, "head", C.WHITE, 0.1, rise=20)]
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 119 · К5 · 98 процентов выдумки · кто Владимир, кто Пётр ═════════════════════════
@scene("119")
def s119(t, dur):
    T1 = 9.0
    if t < T1:
        img = ko_okno("ko5a", KO_K5, t, 13.0, 9.0, t)
    else:
        img = ko_okno("ko5b", KO_K5, t - T1, 41.0, 7.5, t)
        img = flash(img, t - T1, 0.08, 0.3)
    return C.finish(flash(img, t, 0.08, 0.35), t, dur, fi=0.0, fo=0.0, grain_k=0.03, vig=0.3)


# ═════════════════════════ 120 · 98 % выдумки · ни имён, ни дат · петух и паук ═════════════════════════
@scene("120")
def s120(t, dur):
    c_98, c_imen, c_obr, c_schit = cue("120", "Девяносто восемь"), cue("120", "Имён и дат"), cue("120", "Говорила образами"), cue("120", "Считайте")
    img = dry_bg(t, dur, 85)
    k98 = C.seg(t, c_98, c_98 + 1.2)
    ko = C.seg(t, c_obr, c_obr + 0.5)
    lays = [source_tag("Сергей Косторной, сам о пересказах", C.seg(t, 0.2, 0.6)),
            C.big_number("98 %", None, "ВЫДУМКИ", k98, cx=W / 2, cy=H * 0.40 - 40 * C.out_cubic(ko), px=320, count_from=0),
            label("ИМЁН И ДАТ ОНА НЕ НАЗЫВАЛА НИКОГДА", C.seg(t, c_imen, c_imen + 0.4) * (1 - ko), H * 0.40 + 170, 36, C.WHITE)]
    if ko > 0:
        lays += typed_lines(["«Год кричащего петуха", "после года плывущего паука»."], [C.seg(t, c_obr + 0.6, c_obr + 1.8), C.seg(t, c_obr + 1.7, c_obr + 2.8)], t, y0=H * 0.74, px=56, step=76, kind="serif_i")
        lays.append(label("ГОВОРИЛА ОБРАЗАМИ", ko, H * 0.74 - 60, 30, C.GREY, x=SAFE_X + 30, anchor="ls", track=0.3))
    lays.append(word("СЧИТАЙТЕ САМИ", C.seg(t, c_schit, c_schit + 0.4), H * 0.40 - 220, 56, "head", C.RED, 0.12, rise=18))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.0, grain_k=0.0, vig=0.3)


# ═════════════════════════ 121 · 27-й год — не её цифра · «это моя интерпретация» ═════════════════════════
@scene("121")
def s121(t, dur):
    c_27, c_ne, c_ego, c_int = cue("121", "двадцать седьмой"), cue("121", "не её цифра"), cue("121", "Его."), cue("121", "это моя")
    img = dry_bg(t, dur, 86)
    lays = [word("2027", C.seg(t, c_27 - 0.3, c_27 + 0.3), H * 0.42, 260, "head", C.WHITE, 0.02, rise=30),
            label("НЕ ЕЁ ЦИФРА", C.seg(t, c_ne, c_ne + 0.4), H * 0.42 + 70, 40, C.GREY),
            word("ЕГО", C.seg(t, c_ego, c_ego + 0.4), H * 0.42 + 150, 70, "head", C.RED, 0.14, rise=18)]
    lays += typed_lines(["«Это моя интерпретация»."], [C.seg(t, c_int, c_int + 1.3)], t, x=W / 2 - 400, y0=H * 0.80, px=64)
    lays.append(source_tag("Сергей Косторной в эфире", C.seg(t, c_int + 1.0, c_int + 1.4)))
    return C.finish(C.grain(C.over(img, *lays).convert("RGB"), t, 0.035), t, dur, fi=0.0, fo=0.8, grain_k=0.0, vig=0.3)

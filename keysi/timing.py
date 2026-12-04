#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тайминг сцен фильма «Эдгар Кейси 2027» → timing.json.

Голос golos/golos.mp3 = части PARTS подряд (ПЛАНЕТА p*, ОЛЬГА o*). Сцена = абзац текста части.
Пока голоса нет — расчёт: 14,6 знака/с (мера по «Мессингу») и 0,6 с между абзацами; с голосом —
границы абзацев по .srt каждой части (первые слова абзаца), длины частей по ffprobe.

    python3 timing.py
"""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "golos")
RATE = 14.6
GAP = 0.6

PARTS = ["p1", "o1", "p2", "p3", "o2", "p4", "p5", "o3", "p6", "p7", "p8", "o4", "p9"]      # порядок склейки golos.mp3

# (id, часть, индекс абзаца, вставка с — тишина в начале сцены; часть None — титр без голоса)
SCENES = [
    ("01", "p1", 0, 7.0),    # [ТИШИНА 1 с + ГОЛОС КЕЙСИ 6 с — его слово 04.12: больше голоса] кривая звука · «Это голос человека…»
    ("02", "p1", 1, 1.0),    # [ПАУЗА 1 с] страница стенограммы, дата крупно
    ("03", "o1", 0, 0.0),    # ОЛЬГА · окно оригинала · «Из России снова придёт надежда мира»
    ("04", "p2", 0, 1.5),    # [ПАУЗА 1,5 с] «В Кремле сидит Сталин…»
    ("05", "p2", 1, 1.0),    # [ПАУЗА 1 с] счётчик чтений 14 307
    ("06", "p2", 2, 1.0),    # [ПАУЗА 1 с] красные цифры 2027
    ("07", "p2", 3, 0.0),    # стена · пустые места под карточки
    ("08", None, None, 5.0), # [ПАУЗА 2 с + ТИТР] название фильма
    ("09", "p3", 0, 0.0),    # А1 · титр блока · карточка №1 ложится
    ("10", "p3", 1, 0.0),    # шапка стенограммы · Гертруда · вопрос о народах
    ("11", "p3", 2, 0.0),    # грехи народов: Америка · Англия · Франция · Китай
    ("12", "o2", 0, 1.0),    # [ПАУЗА 1 с] ОЛЬГА · окно оригинала · строка подчёркнута
    ("13", "p4", 0, 0.0),    # НЕ КОММУНИЗМ · НЕ БОЛЬШЕВИЗМ · СВОБОДА
    ("14", "p4", 1, 1.0),    # [ПАУЗА 1 с] «The principle has been born… years…»
    ("15", "p4", 2, 1.5),    # [ПАУЗА 1,5 с] слово «ГОДЫ» крупно
    ("16", "p4", 3, 0.0),    # «Guided by what? That friendship… In God We Trust»
    ("17", "p4", 4, 1.0),    # [ПАУЗА 1 с] монета · РОССИЯ · АМЕРИКА
    ("18", "p4", 5, 1.5),    # [ПАУЗА 1,5 с] стена · карточка №1 · 1944 → 1932
    # ── ВТОРОЙ ОТРЕЗОК: А2–А5
    ("19", "p5", 0, 0.0),    # А2 · титр · карточка №2 · Депрессия: суп · банк · очередь
    ("20", "p5", 1, 0.0),    # контейнер: страница 3976-10 (дебют косой рамки)
    ("21", "p5", 2, 1.0),    # [ПАУЗА 1 с] «religious development… hope of the world»
    ("22", "p5", 3, 1.5),    # [ПАУЗА 1,5 с] РЕЛИГИОЗНОГО · храм Христа Спасителя 1931
    ("23", "p5", 4, 0.0),    # «closer in its relationships… fare the better»
    ("24", "p5", 5, 1.0),    # [ПАУЗА 1 с] сырьё · умение · снова рядом
    ("25", "p5", 6, 1.0),    # [ПАУЗА 1 с] 1932 · одним словом
    ("26", "p5", 7, 0.0),    # А3 · титр ЗАНОЗА · карта Европы
    ("27", "p5", 8, 0.0),    # контейнер 3976-8: «What is the name of that nation referred to?»
    ("28", "o3", 0, 1.0),    # [ПАУЗА 1 с] ОЛЬГА · «Россия!» на чёрном
    ("29", "p6", 0, 2.0),    # [ПАУЗА 2 с] «Russia!» в стенограмме · запомните
    ("30", "p6", 1, 1.0),    # [ПАУЗА 1 с] три страницы · это записано
    ("31", "p6", 2, 0.0),    # А4 · титр СИБИРЬ · карта · свет уходит за Урал
    ("32", "p6", 3, 0.0),    # пересказ: страница Рамблера в контейнере
    ("33", "p6", 4, 1.0),    # [ПАУЗА 1 с] точка на юге Сибири · новый лидер
    ("34", "p6", 5, 1.5),    # [ПАУЗА 1,5 с] номера чтения нет
    ("35", "p6", 6, 0.0),    # две новости
    ("36", "p6", 7, 0.0),    # первая: сибиризация · третья столица
    ("37", "p6", 8, 1.0),    # [ПАУЗА 1 с] вторая: RAND · not a prediction
    ("38", "p6", 9, 1.5),    # [ПАУЗА 1,5 с] на один стол · Кейси не связывал
    ("39", "p6", 10, 1.0),   # [ПАУЗА 1 с] следующая карточка — к войне
    ("40", "p6", 11, 0.0),   # А5 · титр ВОЙНА · 28 апреля 1941 · Бронксвилл
    ("41", "p6", 12, 0.0),   # карта Ближнего Востока · точки по одной
    ("42", "p6", 13, 1.5),   # [ПАУЗА 1,5 с] «Великая война за ресурсы» · строка чтения
    ("43", "p6", 14, 0.0),   # сегодняшняя карта · нефть · газ · проливы
    ("44", "p6", 15, 1.0),   # [ПАУЗА 1 с] это трактовка
    ("45", "p6", 16, 0.0),   # о самой России, когда сменится власть
]
CUTS = []
MID = {}


def paras(part):
    return open(os.path.join(G, part + ".txt"), encoding="utf-8").read().strip().split("\n\n")


def ffdur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", p],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def srt_cues(p):
    """[(секунда, текст)] из .srt"""
    s = open(p, encoding="utf-8-sig").read()
    out = []
    for m in re.finditer(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->.*?\n(.*?)(?:\n\n|\Z)", s, re.S):
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000.0
        out.append((t, " ".join(m.group(5).split())))
    return out


def norm(s):
    return re.sub(r"[^\wа-яё]+", " ", s.lower()).strip()


def para_starts(part):
    """секунды начала абзацев внутри части: по .srt (первые 3 слова абзаца) либо расчётом; и длина части"""
    ps = paras(part)
    srt = os.path.join(G, part + ".srt")
    if os.path.exists(srt):
        cues = srt_cues(srt)
        text = " ".join(norm(c[1]) for c in cues)
        starts, pos = [], 0
        for p in ps:
            key = " ".join(norm(p).split()[:3])
            i = text.find(key, pos)
            if i < 0:
                starts.append(None)
                continue
            acc = 0
            for j, (t, c) in enumerate(cues):
                acc_next = acc + len(norm(c)) + 1
                if acc_next > i:
                    # положение внутри реплики — по доле знаков (реплики .srt режут абзацы посередине)
                    t_next = cues[j + 1][0] if j + 1 < len(cues) else t + 3.0
                    starts.append(t + (t_next - t) * (i - acc) / max(1, acc_next - acc))
                    break
                acc = acc_next
            pos = i + len(key)
        starts = [s if s is not None else (starts[i - 1] if i else 0.0) for i, s in enumerate(starts)]
        starts[0] = 0.0
        return starts, ffdur(os.path.join(G, part + ".mp3"))
    starts, t = [], 0.0
    for p in ps:
        starts.append(t)
        t += len(re.sub(r"\s+", " ", p)) / RATE + GAP
    return starts, t - GAP + 0.3


def main():
    offs, starts, total = {}, {}, 0.0
    real = all(os.path.exists(os.path.join(G, p + ".mp3")) for p in PARTS)
    for part in PARTS:
        st, L = para_starts(part)
        offs[part] = total
        starts[part] = st + [L]
        total += L
    voice_end = total
    # граница сцены — по тишине (silencedetect −38 дБ, 0,15 с): срез за 0,15 с до следующего слова
    sil = []
    sp = os.path.join(G, "silences.txt")
    if real and os.path.exists(sp):
        sil = [tuple(map(float, ln.split())) for ln in open(sp) if ln.strip()]
    def snap(t):
        best = None
        for a, b in sil:
            if t - 1.0 <= b <= t + 0.7 and (best is None or abs(b - t) < abs(best - t)):
                best = b
        return max(0.0, best - 0.15) if best is not None else t
    if sil:
        for part in PARTS:
            st = starts[part]
            starts[part] = [st[0]] + [snap(offs[part] + x) - offs[part] for x in st[1:-1]] + [st[-1]]
    out, film = [], 0.0
    for sid, part, pidx, ins in SCENES:
        if part is None:
            v0 = v1 = out[-1]["voice_end"] if out else 0.0
        else:
            v0 = offs[part] + starts[part][pidx]
            v1 = offs[part] + starts[part][pidx + 1]
        mid = MID.get(sid, [])
        dur = ins + (v1 - v0) + sum(m for _, m in mid)
        out.append({"id": sid, "part": part, "para": pidx, "voice_start": round(v0, 3), "voice_end": round(v1, 3), "insert": ins,
                    "mid": mid, "dur": round(dur, 3), "film_start": round(film, 3), "film_end": round(film + dur, 3)})
        film += dur
    json.dump({"voice_end": round(voice_end, 3), "real_voice": real, "parts": PARTS, "cuts": CUTS, "scenes": out},
              open(os.path.join(HERE, "timing.json"), "w"), ensure_ascii=False, indent=1)
    for s in out:
        print("%-3s voice %8.2f-%8.2f  ins %4.1f  dur %6.2f  film %8.2f" % (s["id"], s["voice_start"], s["voice_end"], s["insert"], s["dur"], s["film_start"]))
    print("итого %.2f с = %d:%02d  (%s)" % (film, film // 60, film % 60, "ГОЛОС" if real else "РАСЧЁТ без голоса"))


if __name__ == "__main__":
    main()

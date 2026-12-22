#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тайминг сцен «Верицы 2» → timing.json. Блок 0 «ХУК» (первая минута).

Голос — golos/golos.mp3 из реплик по одной (golos.py), начала реплик — golos/lines.json.
Сцена = (id, реплика ПЛАНЕТЫ или None, вставка в секундах). Вставка — В НАЧАЛО сцены:
пауза сценария, оригинал Верицы с переводом ОЛЬГИ, титр. Сцена без реплики — только вставка.

    python3 golos.py && python3 timing.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# длина вставки с оригиналом: 2,3 с оригинала до перевода + перевод ОЛЬГИ + хвост 0,5 с
OLGA = {"a": 3.28, "b": 4.72, "d": 4.56}
INS = {k: round(2.3 + v + 0.5, 2) for k, v in OLGA.items()}

# блок 0 «ХУК»
SCENES = [
    ("01", "p01", 1.0),        # [ТИШИНА 1 с] дата «26 февраля 2014» · «Двадцать шестое февраля…Будут ли столкновения?»
    ("02", None, INS["a"]),    # [ВЕРИЦА A 12:44] 2 с оригинал, ОЛЬГА: «Столкновений не будет. Мирным путём отделится.»
    ("03", "p02", 0.0),        # «На следующее утро над парламентом Крыма…в составе России.»
    ("04", "p03", 1.0),        # [ПАУЗА 1 с] дата «6 июня 2015» · «Июнь две тысячи пятнадцатого…о Великобритании.»
    ("05", None, INS["b"]),    # [ВЕРИЦА B 28:33] ОЛЬГА: «Она выйдет из Европейского союза…»
    ("06", "p04", 0.0),        # «Через год британцы голосуют за выход. Букмекеры ставили на обратное.»
    ("07", "p05", 1.0),        # [ПАУЗА 1 с] дата «15 декабря 2018» · «Декабрь…Её спрашивают о Путине.»
    ("08", None, INS["d"]),    # [ВЕРИЦА D 13:22] ОЛЬГА: «Он будет долго во главе России…»
    ("09", "p06", 0.0),        # «В тот год Конституция это запрещала…не нарушать.»
    ("10", "p07", 1.5),        # [ПАУЗА 1,5 с] · «Что было дальше, вы знаете.»
    ("11", "p08", 3.0),        # [ВЕРИЦА без слов 3 с] · «Её звали Верица Обренович…Каждое слово.»
    ("12", "p09", 0.0),        # «Сегодня всё, что она сказала…И что ещё впереди.»
    ("13", "p10", 0.0),        # «А закончим её последней записью…четыре недели.»
    ("14", None, 7.0),         # [ПАУЗА 2 с. ТИТР 5 с] — голоса нет
]


def main():
    info = json.load(open(os.path.join(HERE, "golos", "lines.json"), encoding="utf-8"))
    L = {r["id"]: r for r in info["lines"]}
    voice_end = info["voice_end"]
    res = []
    # начало голоса сцены: своя реплика, иначе — начало следующей реплики (вставка стоит между репликами)
    starts = []
    for k, (sid, line, ins) in enumerate(SCENES):
        if line:
            vs = L[line]["start"]
        else:
            nxt = next((L[l]["start"] for _, l, _ in SCENES[k + 1:] if l), voice_end)
            vs = nxt
        starts.append(vs)
    for k, (sid, line, ins) in enumerate(SCENES):
        vs = starts[k]
        if line:
            ve = starts[k + 1] if k + 1 < len(SCENES) else voice_end
            if k + 1 < len(SCENES) and SCENES[k + 1][1] is None:
                ve = starts[k + 1]
        else:
            ve = vs
        res.append({"id": sid, "voice_start": round(vs, 3), "voice_end": round(ve, 3), "insert": ins,
                    "mid": [], "dur": round(ve - vs + ins, 3), "line": line})
    shift = 0.0
    for r in res:
        r["film_start"] = round(r["voice_start"] + shift, 3)
        shift += r["insert"]
        r["film_end"] = round(r["voice_end"] + shift, 3)
    json.dump({"voice_end": voice_end, "cuts": [], "scenes": res},
              open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in res:
        print("  %-3s голос %6.2f→%6.2f  фильм %6.2f→%6.2f  (%5.2f с, вставка %.2f)" % (
            r["id"], r["voice_start"], r["voice_end"], r["film_start"], r["film_end"], r["dur"], r["insert"]))
    print("итого %.2f с" % res[-1]["film_end"])


if __name__ == "__main__":
    main()

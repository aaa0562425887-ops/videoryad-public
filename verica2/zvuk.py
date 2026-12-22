#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Звуковой слой фильма «Верица»: одна тема с вариациями по актам и звук на движении
графики. Кладётся ПОВЕРХ собранного файла (видео копируется, пересводится
только звук).

    python3 zvuk.py <film.mp4> <out.mp4>

Музыка — ЕГО четыре трека из D:\\YouTube\\МЕДИОТЕКА (zvuk/music/*.mp3), ~20% громкости
(−14 дБ), раскладка по актам в AKTY. Звуки — банк ~/.claude/audio-gen/sfx, −20 дБ.
Отрезок фильма: KINO_SCENES="01,02,03,04" (как у sborka.py).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

FF = C.ffmpeg()
MUS = os.path.join(HERE, "zvuk", "music")
SFX = os.path.join(HERE, "zvuk", "sfx")

# «Верица»: один трек на хук — «Missing Persons» (Jeremy Blake, его медиатека), тихо
AKTY = [("01", "missing"), ("101", "topass"), ("201", "missing"), ("301", "incoming"), ("401", "topass"), ("501", "missing"),
        ("601", "topass"), ("701", "incoming"), ("801", "final")]   # «Верица 2»: трек на блок, тихо
MUSIC_DB = -22.0
MEAN = {"missing": -12.4, "final": -12.9, "topass": -13.9, "incoming": -17.2}
SFX_DB = -20.0

# события звука: сцена → [(секунда сцены, звук)] — секунды сцены, с учётом вставки
EVENTS = {
    # сцена → [(секунда сцены или первые слова фразы, звук)]
    "01": [(0.12, "thud"), (0.5, "rise"), ("На сербском канале", "click"), ("Женщину спрашивают", "whoosh"), ("про Крым", "impact"), ("Будут ли столкновения", "swoosh")],
    "02": [(0.1, "click"), (2.3, "typewriter")],
    "03": [(0.1, "whoosh"), ("другой флаг", "swoosh"), ("Через три недели", "tick"), ("в составе России", "impact")],
    "04": [(0.12, "thud"), ("Та же женщина", "whoosh"), ("Вопрос о Великобритании", "impact")],
    "05": [(0.1, "click"), (2.3, "typewriter")],
    "06": [(0.1, "swoosh"), ("за выход", "rise"), ("Букмекеры ставили", "thud"), ("Букмекеры ставили", "scribble")],
    "07": [(0.12, "thud"), ("Её спрашивают о Путине", "impact")],
    "08": [(0.1, "click"), (2.3, "typewriter")],
    "09": [(0.1, "door"), (0.9, "scribble"), ("А сам он публично", "thud")],
    "10": [(0.05, "glitch2"), (0.5, "glitch2"), (1.0, "glitch2"), (1.5, "rise"), ("вы знаете", "impact")],
    "11": [(3.0, "click"), ("Её звали", "thud"), ("До нас дошло семь записей", "pop"), ("Пять лет", "swoosh"), ("Мы перевели их целиком", "whoosh"), ("Каждое слово", "impact")],
    "12": [(0.05, "impact"), ("О России", "impact"), ("О Европе", "impact"), ("О мире", "impact"), ("С датами", "tick"), ("Где попала", "thud"), ("Где промахнулась", "thud"), ("И что ещё впереди", "thud")],
    "13": [(0.1, "click"), ("После неё Верица прожила", "shutter"), ("четыре недели", "rise")],
    "14": [(2.2, "reveal"), (3.0, "swoosh")],
}


def main():
    src, out = sys.argv[1], sys.argv[2]
    tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
    scenes = {s["id"]: s for s in tm["scenes"]}
    order = [s["id"] for s in tm["scenes"]]
    only = [x.strip() for x in os.environ.get("KINO_SCENES", "").split(",") if x.strip()]
    if only:
        order = [s for s in order if s in only]
        t_shift = scenes[order[0]]["film_start"]           # отрезок начинается с нуля
        total = scenes[order[-1]]["film_end"] - t_shift
    else:
        t_shift = 0.0
        total = tm["scenes"][-1]["film_end"]
    inputs = ["-i", src]
    filters = []
    mixes = ["[0:a]"]
    n = 1
    # музыка по актам: каждый отрезок — свой вход, подрезан и с фейдами
    bounds = []
    akty = [(sid, mood) for sid, mood in AKTY if sid in scenes]
    for i, (sid, mood) in enumerate(akty):
        t0 = scenes[sid]["film_start"] - t_shift
        t1 = (scenes[akty[i + 1][0]]["film_start"] - t_shift) if i + 1 < len(akty) else total
        t0, t1 = max(0.0, t0), min(total, t1)
        if t1 - t0 > 1.0:
            bounds.append((t0, t1, mood))
    for t0, t1, mood in bounds:
        path = os.path.join(MUS, mood + ".mp3")
        if not os.path.exists(path):
            continue
        dur = t1 - t0
        gain = MUSIC_DB + (-17.0 - MEAN.get(mood, -17.0))
        inputs += ["-stream_loop", "-1", "-i", path]
        filters.append("[%d:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=1.5,afade=t=out:st=%.2f:d=3.0,"
                       "volume=%.1fdB,adelay=%d|%d,aresample=48000[m%d]"
                       % (n, dur, max(0, dur - 3.0), gain, int(t0 * 1000), int(t0 * 1000), n))
        mixes.append("[m%d]" % n)
        n += 1
    # звуки на движении
    try:
        import scenes as _sc  # noqa: F401 — регистрирует кадры блоков, kit.SHOT_TIMES заполняется при первом вызове сцены
        import kit as _kit
        for sid in order:
            if sid not in EVENTS and sid in _sc.SCENES and len(sid) == 3:
                try:
                    _sc.SCENES[sid](0.01, scenes[sid]["dur"])   # один кадр — чтобы разрешить метки
                except Exception as e:  # noqa: BLE001
                    print("события: сцена", sid, "не отрисовалась:", repr(e))
                EVENTS[sid] = _kit.events_for(sid)
                if scenes[sid].get("kind") in ("vrezka", "olga"):
                    EVENTS[sid] = [(0.1, "click"), (scenes[sid].get("pending", 0.0) + scenes[sid].get("olga_at", 2.3), "typewriter")]
    except Exception as e:  # noqa: BLE001
        print("события блоков не собраны:", repr(e))
    for sid in order:
        for when, snd in EVENTS.get(sid, []):
            path = os.path.join(SFX, snd + ".mp3")
            if not os.path.exists(path):
                continue
            rel = when if isinstance(when, (int, float)) else C.cue(sid, when, None)
            if rel is None:
                continue
            t = scenes[sid]["film_start"] - t_shift + rel
            inputs += ["-i", path]
            filters.append("[%d:a]volume=%.1fdB,adelay=%d|%d,aresample=48000[s%d]" % (n, SFX_DB, int(t * 1000), int(t * 1000), n))
            mixes.append("[s%d]" % n)
            n += 1
    fc = ";".join(filters + ["%samix=inputs=%d:normalize=0:duration=first[aout]" % ("".join(mixes), len(mixes))])
    cmd = [FF, "-nostdin", "-hide_banner", "-loglevel", "error", "-y"] + inputs + \
          ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("звук положен:", out, "· входов", n)


if __name__ == "__main__":
    main()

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
AKTY = [("01", "incoming"), ("06", "tishina"), ("07", "incoming"), ("12", "missing"), ("24", "incoming"), ("30", "missing"), ("39", "incoming"), ("40", "missing"), ("53", "incoming"), ("57", "missing"), ("60", "incoming"), ("65", "missing"), ("72", "incoming"), ("76", "missing"), ("76b", "tishina"), ("77", "missing"), ("79", "incoming"), ("85", "missing"), ("87b", "tishina"), ("88", "incoming"), ("93", "missing"), ("93b", "tishina"), ("94", "missing"), ("100", "incoming"), ("103", "missing"), ("108", "incoming"), ("111", "missing"), ("114", "incoming"), ("121", "missing"), ("123b", "tishina"), ("124", "missing"), ("127", "incoming"), ("131", "missing"), ("135", "incoming"), ("138", "missing"), ("144", "incoming"), ("148", "missing"), ("151", "incoming"), ("156", "missing"), ("160", "incoming"), ("165", "missing"), ("169", "incoming"), ("170", "final")]   # хук — тихая тема; на ролике музыка уходит; блок 1 — «missing», задержание и таблица — смена
MUSIC_DB = -22.0   # как у Киссинджера после п.62 («музыка еле слышно»)
MEAN = {"missing": -12.4, "final": -12.9, "topass": -13.9, "incoming": -17.2}
SFX_DB = -20.0

# события звука: сцена → [(секунда сцены, звук)] — секунды сцены, с учётом вставки
EVENTS = {
    # секунды сцены (с учётом вставки в начале)
    "01": [(0.1, "rise"), (1.0, "thud"), (1.15, "tick"), (1.45, "tick"), (1.75, "tick"), (2.05, "impact"), (3.4, "whoosh"), (4.3, "swoosh"), (6.0, "thud"), (6.9, "click")],
    "02": [(0.1, "tick"), (0.4, "tick"), (0.7, "tick"), (1.0, "tick"), (1.4, "impact"), (1.8, "shutter"), (3.1, "glitch2"), (3.2, "thud")],
    "03": [(0.2, "click"), (3.0, "shutter"), (4.3, "whoosh"), (4.4, "thud"), (5.5, "tick"), (5.8, "tick"), (6.1, "tick"), (6.4, "impact")],
    "04": [(0.2, "scribble"), (0.5, "thud"), (1.3, "shutter"), (2.4, "shutter"), (5.5, "click"), (5.7, "typewriter"), (7.2, "thud")],
    "05": [(0.6, "tick"), (0.9, "tick"), (1.2, "tick"), (1.5, "impact"), (2.9, "glitch"), (3.0, "pop"), (4.6, "tick"), (5.0, "tick"), (5.4, "impact"), (6.1, "click")],
    "06": [(0.0, "glitch2")],
    "07": [(0.1, "click"), (1.4, "impact"), (1.5, "glitch"), (3.3, "typewriter"), (5.3, "pop"), (6.5, "whoosh"), (7.5, "pop"), (8.0, "pop")],
    "08": [(0.1, "click"), (1.4, "swoosh"), (4.6, "shutter"), (4.7, "thud"), (6.2, "shutter"), (6.3, "thud"), (8.2, "shutter"), (8.3, "thud")],
    "09": [(0.1, "whoosh"), (2.1, "swoosh"), (2.2, "pop"), (5.7, "swoosh"), (5.8, "scribble"), (9.3, "swoosh"), (9.6, "tick"), (9.9, "tick"), (10.2, "tick"), (10.5, "impact")],
    "10": [(0.1, "shutter"), (0.2, "thud"), (2.8, "whoosh"), (4.3, "click")],
    "11": [(0.1, "click"), (1.3, "pop"), (3.5, "pop"), (4.8, "pop"), (6.2, "impact"), (6.3, "swoosh")],
    # ── второй кусок (сцены 12–39), секунды сцены
    "12": [(0.1, "click"), (0.9, "thud"), (2.3, "thud")],
    "13": [(0.1, "click"), (1.4, "tick"), (1.7, "tick"), (2.0, "impact"), (2.2, "swoosh"), (4.5, "thud"), (8.8, "scribble"), (9.6, "scribble")],
    "14": [(0.1, "click"), (1.9, "thud"), (3.5, "glitch2"), (3.6, "impact")],
    "15": [(0.1, "click"), (1.4, "tick"), (1.9, "tick"), (2.4, "tick"), (5.3, "impact"), (6.5, "whoosh")],
    "16": [(0.2, "swoosh"), (2.6, "thud"), (4.4, "click"), (4.5, "pop"), (7.0, "thud"), (8.9, "impact")],
    "17": [(0.1, "click"), (0.4, "pop"), (1.6, "thud"), (2.3, "impact"), (5.4, "scribble"), (6.8, "scribble"), (8.1, "thud")],
    "17b": [(0.1, "click"), (2.2, "thud"), (3.1, "impact")],
    "18": [(0.1, "click"), (0.4, "thud"), (1.0, "swoosh"), (1.4, "whoosh"), (3.0, "pop"), (5.1, "click")],
    "19": [(0.1, "click"), (2.4, "swoosh"), (3.4, "thud"), (4.3, "whoosh")],
    "20": [(0.1, "click"), (2.5, "pop"), (3.7, "pop"), (4.5, "pop"), (5.4, "pop"), (6.5, "thud")],
    "21": [(0.1, "click"), (1.0, "thud"), (3.65, "pop"), (3.7, "typewriter"), (5.1, "typewriter"), (6.2, "click")],
    "22": [(0.1, "click"), (2.6, "swoosh"), (4.3, "thud"), (5.8, "pop"), (7.6, "whoosh"), (8.8, "tick"), (9.1, "tick"), (9.4, "tick"), (9.7, "impact")],
    "23": [(0.1, "click"), (2.1, "swoosh"), (4.7, "pop"), (5.1, "thud")],
    "24": [(0.1, "click"), (2.7, "thud"), (4.5, "rise"), (6.5, "heartbeat"), (9.3, "impact"), (9.4, "glitch"), (11.8, "pop"), (13.2, "thud")],
    "24b": [(0.1, "whoosh"), (1.7, "thud"), (2.6, "swoosh"), (5.6, "impact")],
    "25": [(0.1, "click"), (1.3, "tick"), (1.7, "tick"), (2.1, "tick"), (2.5, "impact"), (3.1, "thud"), (6.4, "click")],
    "26": [(0.1, "click"), (1.5, "click"), (2.4, "swoosh"), (5.9, "tick"), (6.3, "tick"), (6.7, "tick"), (9.0, "impact"), (9.1, "pop")],
    "27": [(0.1, "click"), (2.7, "rise"), (2.8, "thud"), (4.65, "impact"), (7.1, "thud")],
    "27b": [(0.1, "click"), (2.1, "thud"), (3.1, "thud"), (3.4, "scribble")],
    "28": [(0.1, "rise"), (0.9, "sparkle"), (2.8, "click")],
    "29": [(0.1, "click"), (2.6, "thud"), (5.1, "impact")],
    "30": [(0.1, "tick"), (0.4, "tick"), (0.7, "tick"), (1.0, "impact"), (2.8, "swoosh"), (3.4, "typewriter")],
    "30b": [(0.1, "click"), (1.1, "typewriter"), (3.0, "pop"), (5.2, "shutter"), (5.3, "thud"), (6.4, "thud"), (8.6, "click"), (11.7, "impact")],
    "31": [(0.1, "click"), (1.3, "typewriter"), (3.0, "swoosh"), (4.6, "pop"), (6.1, "thud")],
    "31b": [(0.1, "glitch"), (0.4, "rise"), (1.5, "buzz"), (3.8, "click"), (4.0, "swoosh"), (6.6, "thud"), (8.7, "thud")],
    "32": [(0.1, "click"), (1.9, "tick"), (4.5, "swoosh"), (5.9, "typewriter"), (6.3, "pop"), (7.4, "thud"), (9.8, "click")],
    "32b": [(0.1, "click"), (1.5, "click"), (4.2, "tick"), (5.05, "impact")],
    "33": [(0.1, "click"), (2.1, "swoosh"), (5.0, "rise"), (5.4, "pop"), (7.3, "thud"), (8.0, "click")],
    "34": [(0.1, "click"), (1.7, "typewriter"), (2.1, "swoosh"), (5.3, "pop"), (7.4, "shutter"), (7.5, "thud"), (8.6, "click"), (10.9, "scribble"), (13.35, "impact")],
    "34b": [(0.1, "click"), (1.5, "pop"), (2.5, "scribble"), (3.5, "pop")],
    "35": [(0.1, "click"), (2.0, "pop"), (3.0, "swoosh"), (5.3, "thud"), (6.8, "thud"), (8.0, "click")],
    "36": [(0.1, "click"), (3.3, "thud"), (3.5, "swoosh"), (4.5, "pop"), (6.1, "typewriter"), (7.1, "typewriter"), (8.5, "typewriter"), (10.9, "thud"), (11.95, "pop"), (12.15, "pop")],
    "37": [(0.1, "click"), (1.2, "pop"), (1.5, "swoosh"), (2.8, "thud"), (3.0, "thud"), (5.1, "click")],
    "38": [(0.1, "click"), (2.3, "click"), (6.3, "swoosh"), (6.4, "thud"), (9.4, "click"), (11.55, "thud")],
    "38b": [(0.1, "click"), (2.05, "impact"), (2.3, "impact"), (2.55, "impact"), (3.6, "thud"), (4.85, "scribble")],
    "39": [(0.1, "click"), (1.6, "rise"), (1.7, "glitch"), (2.5, "pop"), (3.0, "click")],
    # ── третий кусок (сцены 40–64), секунды сцены
    "40": [(0.1, "click"), (1.75, "rise"), (2.65, "impact"), (2.7, "glitch")],
    "41": [(0.1, "click"), (0.85, "thud"), (1.07, "thud"), (1.29, "thud"), (2.55, "swoosh"), (3.25, "swoosh")],
    "42": [(0.15, "click"), (2.5, "whoosh"), (2.6, "thud")],
    "43": [(0.12, "click"), (2.9, "swoosh"), (4.55, "pop"), (7.25, "scribble"), (8.7, "typewriter"), (11.6, "impact")],
    "44": [(0.12, "click"), (2.85, "pop"), (4.25, "thud"), (5.9, "pop"), (6.15, "thud"), (7.55, "pop"), (7.75, "pop")],
    "45": [(0.13, "click"), (0.8, "whoosh"), (0.9, "thud")],
    "46": [(0.1, "click"), (3.0, "pop"), (4.4, "rise"), (4.6, "shutter"), (4.7, "thud"), (5.6, "swoosh"), (8.0, "typewriter"), (9.7, "typewriter")],
    "47": [(0.15, "scribble"), (2.5, "tick"), (2.8, "tick"), (3.1, "tick"), (3.82, "impact"), (6.05, "impact"), (7.0, "click")],
    "48": [(0.15, "click"), (1.05, "swoosh"), (2.15, "pop"), (2.7, "tick"), (3.0, "tick"), (3.3, "tick"), (3.65, "thud"), (4.85, "click")],
    "49": [(0.13, "click"), (1.4, "whoosh"), (1.5, "thud"), (1.6, "glitch2")],
    "50": [(0.13, "click"), (1.55, "swoosh"), (1.95, "pop"), (3.6, "thud"), (5.45, "whoosh"), (6.45, "swoosh"), (7.6, "swoosh"), (9.05, "thud")],
    "51": [(0.14, "pop"), (0.28, "pop"), (0.42, "pop"), (0.56, "pop"), (0.7, "pop"), (1.2, "thud"), (2.7, "whoosh"), (3.0, "impact"), (3.8, "swoosh")],
    "52": [(0.11, "click"), (1.05, "thud"), (1.55, "pop"), (2.25, "thud"), (2.75, "pop"), (3.54, "click"), (4.35, "clock")],
    "53": [(0.1, "click"), (0.74, "tick"), (1.0, "pop"), (2.9, "swoosh"), (4.2, "thud")],
    "54": [(0.09, "thud"), (2.6, "tick"), (2.75, "pop"), (5.7, "tick"), (5.85, "pop")],
    "55": [(0.07, "tick"), (0.2, "pop"), (3.1, "tick"), (3.25, "pop"), (6.5, "tick"), (6.65, "pop"), (9.75, "tick"), (9.9, "pop")],
    "56": [(0.1, "tick"), (0.25, "pop"), (4.3, "impact"), (4.4, "typewriter"), (5.4, "thud"), (7.5, "rise")],
    "57": [(0.14, "click"), (1.45, "swoosh"), (1.5, "thud"), (3.65, "impact"), (3.9, "scribble"), (4.1, "scribble"), (5.8, "pop"), (8.3, "pop"), (9.65, "glitch"), (11.5, "thud")],
    "58": [(0.09, "thud"), (1.05, "thud"), (1.6, "thud"), (2.23, "click"), (3.0, "swoosh"), (3.8, "impact")],
    "59": [(0.12, "click"), (0.85, "swoosh"), (2.9, "pop"), (4.82, "swoosh"), (5.5, "rise"), (5.86, "impact"), (6.0, "buzz"), (8.15, "thud")],
    "60": [(0.1, "click"), (1.35, "thud"), (3.14, "tick"), (6.26, "pop"), (7.55, "pop"), (8.9, "thud"), (9.25, "impact"), (12.26, "glitch"), (12.5, "glitch2")],
    "61": [(0.11, "click"), (0.9, "swoosh"), (2.4, "pop"), (2.9, "thud"), (4.4, "thud"), (5.87, "whoosh"), (6.2, "impact"), (6.4, "pop"), (7.8, "click")],
    "62": [(0.08, "click"), (2.8, "pop"), (3.6, "swoosh"), (4.2, "thud"), (8.1, "impact"), (9.1, "swoosh"), (9.7, "thud"), (12.5, "thud")],
    "63": [(0.07, "click"), (0.9, "thud"), (1.8, "pop"), (2.8, "whoosh"), (3.4, "thud"), (4.8, "swoosh"), (6.87, "impact")],
    "64": [(0.08, "rise"), (0.3, "impact"), (0.35, "glitch"), (1.2, "click"), (3.95, "swoosh"), (5.45, "pop"), (5.75, "thud"), (8.07, "click"), (9.38, "thud"), (10.55, "pop")],
    # ── четвёртый кусок (сцены 65–84), секунды сцены
    "65": [(0.1, "click"), (0.9, "swoosh"), (1.15, "impact"), (1.4, "thud"), (2.6, "click"), (2.9, "tick")],
    "66": [(0.1, "click"), (0.9, "thud"), (1.55, "shutter"), (1.6, "thud"), (2.55, "click"), (3.5, "swoosh"), (3.75, "pop")],
    "67": [(0.1, "click"), (0.4, "pop"), (0.58, "pop"), (0.76, "pop"), (0.94, "pop"), (1.12, "pop"), (1.3, "pop"), (2.7, "swoosh"), (3.9, "click"), (4.7, "impact")],
    "68": [(0.1, "tick"), (0.3, "thud"), (2.0, "swoosh"), (2.6, "pop"), (3.9, "pop"), (5.6, "thud"), (9.2, "scribble")],
    "69": [(0.15, "tick"), (0.35, "thud"), (0.7, "swoosh"), (1.9, "thud")],
    "70": [(0.1, "tick"), (0.3, "thud"), (0.7, "swoosh"), (1.3, "pop"), (3.5, "thud"), (5.4, "sparkle")],
    "71": [(0.1, "tick"), (0.3, "thud"), (0.55, "swoosh"), (1.25, "pop"), (2.25, "thud"), (3.75, "scribble")],
    "72": [(0.1, "rise"), (0.35, "impact"), (0.4, "glitch"), (1.2, "pop"), (2.9, "click"), (5.35, "thud"), (6.35, "scribble"), (7.35, "scribble"), (7.75, "click")],
    "73": [(0.1, "tick"), (0.3, "thud"), (2.25, "swoosh"), (4.25, "pop"), (4.5, "typewriter"), (6.4, "typewriter"), (7.6, "thud"), (10.0, "typewriter")],
    "74": [(0.1, "tick"), (0.3, "thud"), (1.65, "swoosh"), (3.9, "pop"), (4.85, "impact"), (7.8, "typewriter"), (9.55, "thud")],
    "75": [(0.15, "click"), (0.65, "pop"), (2.5, "whoosh"), (2.6, "thud"), (3.55, "whoosh"), (3.65, "thud"), (4.2, "whoosh"), (4.3, "thud")],
    "76": [(0.1, "tick"), (0.4, "swoosh"), (3.4, "click"), (4.95, "typewriter"), (7.4, "pop"), (7.95, "impact"), (10.1, "typewriter"), (11.15, "thud"), (11.65, "swoosh")],
    "76b": [(0.05, "click"), (1.3, "typewriter"), (3.66, "typewriter"), (4.5, "typewriter")],
    "77": [(0.1, "swoosh"), (0.2, "thud"), (0.5, "impact"), (2.25, "pop"), (5.1, "pop"), (5.6, "tick"), (6.2, "tick"), (6.8, "tick"), (7.3, "impact"), (8.9, "thud"), (10.0, "click")],
    "78": [(0.1, "click"), (1.2, "pop"), (1.4, "pop"), (1.6, "pop"), (3.25, "tick"), (5.8, "whoosh"), (6.2, "thud"), (8.6, "thud"), (10.2, "scribble")],
    "79": [(0.1, "click"), (0.4, "rise"), (1.5, "pop"), (2.1, "tick"), (3.5, "tick"), (5.3, "tick"), (8.1, "tick"), (9.5, "impact")],
    "80": [(0.1, "swoosh"), (0.4, "whoosh"), (3.4, "click"), (4.4, "thud"), (4.65, "thud"), (5.1, "rise"), (6.0, "impact")],
    "81": [(0.1, "click"), (1.6, "tick"), (1.8, "swoosh"), (3.7, "pop"), (5.15, "impact"), (6.2, "thud"), (7.6, "scribble")],
    "82": [(0.1, "click"), (2.3, "tick"), (4.1, "swoosh"), (5.2, "pop"), (6.0, "thud"), (8.3, "rise"), (8.35, "impact"), (8.5, "buzz")],
    "83": [(0.1, "pop"), (1.0, "click"), (2.5, "pop"), (2.7, "pop"), (3.5, "thud"), (3.8, "impact"), (4.8, "thud"), (5.0, "thud")],
    "84": [(0.1, "click"), (1.25, "swoosh"), (1.95, "rise"), (2.0, "thud"), (2.3, "impact")],
    # ── пятый кусок (сцены 85–102), секунды сцены
    "85": [(0.1, "click"), (0.9, "thud"), (3.9, "swoosh"), (4.1, "pop"), (5.2, "swoosh"), (5.4, "pop")],
    "86": [(0.1, "tick"), (1.8, "swoosh"), (4.8, "typewriter"), (7.45, "whoosh"), (8.2, "rise"), (10.4, "pop"), (10.5, "thud"), (11.85, "pop"), (11.95, "thud"), (12.8, "pop"), (12.9, "thud")],
    "87": [(0.1, "click"), (0.75, "typewriter"), (2.8, "typewriter"), (4.15, "typewriter"), (5.0, "thud")],
    "87b": [(0.05, "click"), (0.3, "typewriter"), (2.9, "typewriter"), (4.9, "typewriter")],
    "88": [(0.1, "click"), (1.5, "thud"), (1.8, "impact"), (2.6, "thud"), (2.9, "impact"), (3.85, "thud"), (4.1, "impact"), (4.6, "whoosh"), (6.0, "pop"), (7.1, "pop"), (7.3, "pop"), (7.5, "pop"), (7.7, "pop"), (7.9, "pop"), (8.1, "pop")],
    "89": [(0.1, "tick"), (0.3, "pop"), (0.5, "pop"), (1.55, "thud"), (2.7, "whoosh"), (3.0, "swoosh"), (4.25, "thud"), (4.55, "scribble")],
    "90": [(0.1, "click"), (0.75, "tick"), (1.0, "swoosh"), (1.7, "pop"), (2.95, "thud"), (3.1, "thud"), (3.25, "thud"), (4.6, "scribble"), (5.75, "impact")],
    "91": [(0.1, "click"), (1.2, "pop"), (3.1, "tick"), (3.3, "swoosh"), (5.75, "typewriter"), (7.4, "thud"), (10.3, "impact"), (10.45, "impact"), (11.65, "impact"), (13.2, "thud"), (14.7, "pop"), (14.9, "pop")],
    "92": [(0.1, "click"), (2.5, "whoosh"), (2.8, "thud"), (4.45, "tick"), (4.85, "tick"), (5.2, "thud")],
    "93": [(0.1, "click"), (1.45, "tick"), (3.4, "swoosh"), (3.75, "thud"), (5.8, "pop"), (7.25, "typewriter"), (10.25, "whoosh"), (10.4, "thud"), (11.85, "typewriter")],
    "93b": [(0.05, "click"), (0.4, "typewriter"), (3.2, "typewriter"), (5.2, "typewriter")],
    "94": [(0.1, "click"), (0.85, "thud"), (1.0, "pop"), (2.55, "thud"), (2.7, "pop"), (3.85, "thud"), (4.0, "pop")],
    "95": [(0.1, "click"), (1.15, "tick"), (2.7, "pop"), (2.9, "tick"), (4.25, "rise"), (6.05, "impact"), (6.1, "buzz"), (8.35, "pop"), (9.25, "click"), (11.0, "impact")],
    "96": [(0.1, "tick"), (1.8, "swoosh"), (3.5, "pop"), (5.35, "pop"), (6.9, "thud"), (7.0, "swoosh"), (8.9, "thud"), (9.7, "thud"), (11.2, "thud"), (11.6, "impact")],
    "97": [(0.1, "click"), (1.9, "pop"), (2.1, "pop"), (3.1, "pop"), (4.15, "pop"), (5.1, "pop"), (7.4, "pop"), (9.8, "pop"), (11.5, "swoosh"), (11.6, "thud")],
    "98": [(0.1, "click"), (1.45, "pop"), (1.6, "pop"), (1.75, "pop"), (2.35, "pop"), (2.4, "thud"), (3.8, "click"), (5.45, "click"), (6.55, "impact")],
    "99": [(0.1, "tick"), (1.7, "swoosh"), (5.2, "pop"), (7.6, "thud"), (7.85, "glitch2"), (8.3, "pop"), (9.2, "pop"), (10.0, "pop"), (11.45, "click"), (12.15, "typewriter"), (13.55, "typewriter"), (15.6, "typewriter")],
    "100": [(0.1, "click"), (0.4, "swoosh"), (0.6, "thud"), (1.0, "scribble"), (3.0, "scribble"), (4.35, "scribble"), (6.1, "scribble"), (8.6, "scribble"), (11.1, "scribble"), (12.35, "thud"), (13.55, "impact")],
    "101": [(0.1, "click"), (0.5, "pop"), (4.5, "whoosh"), (7.85, "impact"), (7.9, "buzz"), (11.0, "whoosh"), (13.8, "impact"), (16.3, "whoosh"), (17.7, "impact"), (19.55, "whoosh"), (21.55, "impact"), (22.75, "thud")],
    "102": [(0.1, "click"), (2.05, "rise"), (2.1, "thud"), (3.75, "impact"), (4.05, "swoosh")],
    # ── блок 6 (сцены 103–113)
    "103": [(0.1, "click"), (3.4, "thud"), (3.6, "thud"), (3.5, "swoosh")],
    "104": [(0.1, "click"), (0.7, "pop"), (2.0, "rise"), (2.1, "impact"), (2.3, "glitch"), (3.7, "click"), (5.5, "thud"), (6.4, "click")],
    "105": [(0.1, "click"), (0.4, "swoosh"), (0.9, "thud"), (1.1, "scribble"), (1.7, "impact"), (2.0, "pop"), (2.3, "pop"), (2.6, "pop"), (2.9, "pop"), (3.2, "pop")],
    "106": [(0.15, "tick"), (2.3, "swoosh"), (3.4, "pop"), (3.7, "typewriter"), (5.2, "thud"), (8.7, "whoosh"), (9.4, "impact"), (11.9, "tick"), (12.1, "tick"), (12.3, "tick"), (12.5, "tick"), (13.4, "pop"), (13.6, "pop"), (16.2, "click"), (17.1, "thud")],
    "107": [(0.1, "click"), (0.3, "swoosh"), (1.5, "scribble"), (2.9, "typewriter"), (3.3, "typewriter"), (6.5, "impact"), (7.6, "click")],
    "108": [(0.1, "tick"), (0.3, "swoosh"), (1.6, "pop"), (1.8, "pop"), (2.0, "pop"), (2.2, "pop"), (2.4, "pop"), (2.6, "pop"), (2.8, "pop"), (3.0, "pop"), (4.8, "click"), (6.6, "cash"), (6.7, "sparkle"), (9.7, "thud")],
    "109": [(0.1, "click"), (0.5, "thud"), (2.55, "thud"), (4.0, "pop"), (5.5, "impact"), (6.25, "click"), (8.2, "swoosh"), (8.8, "pop"), (9.0, "pop"), (9.2, "pop"), (9.4, "pop"), (9.6, "pop"), (10.1, "thud")],
    "110": [(0.1, "click"), (1.7, "tick"), (1.9, "swoosh"), (3.1, "pop"), (3.4, "rise"), (6.0, "click"), (7.0, "thud"), (9.6, "impact")],
    "111": [(0.1, "rise"), (0.3, "thud"), (1.7, "impact"), (3.25, "whoosh"), (3.4, "thud")],
    "112": [(0.1, "click"), (2.6, "swoosh"), (2.9, "pop"), (3.3, "thud"), (6.4, "swoosh"), (6.7, "pop"), (7.0, "thud"), (8.9, "impact"), (10.5, "impact")],
    "113": [(0.1, "click"), (0.8, "rise"), (0.9, "glitch"), (1.6, "pop"), (1.9, "pop"), (2.2, "pop"), (2.5, "pop"), (2.8, "pop"), (3.5, "impact"), (5.0, "thud"), (6.25, "thud"), (6.3, "impact")],
    # ── блок 7 (сцены 114–130)
    "114": [(0.1, "click"), (2.5, "thud"), (4.7, "whoosh"), (4.8, "thud"), (6.4, "swoosh"), (6.7, "pop")],
    "115": [(0.1, "click"), (0.3, "thud"), (1.6, "pop"), (2.9, "pop"), (3.1, "pop"), (4.9, "typewriter"), (6.5, "typewriter"), (8.0, "typewriter"), (10.8, "thud")],
    "116": [(0.1, "click"), (1.4, "tick"), (3.7, "swoosh"), (4.0, "thud"), (5.5, "pop"), (7.3, "pop"), (7.6, "swoosh"), (9.7, "pop")],
    "117": [(0.1, "click"), (0.4, "pop"), (0.8, "swoosh"), (1.6, "pop"), (2.8, "pop"), (3.1, "swoosh"), (4.5, "click"), (5.8, "thud"), (6.6, "impact"), (8.2, "thud")],
    "118": [(0.1, "click"), (0.4, "scribble"), (2.8, "click"), (3.5, "impact"), (4.4, "click"), (7.1, "impact"), (8.0, "click"), (10.4, "impact")],
    "119": [(0.1, "click"), (1.15, "impact"), (2.1, "click"), (4.4, "thud"), (6.7, "impact"), (7.6, "impact"), (8.5, "impact"), (10.0, "tick"), (11.7, "click")],
    "120": [(0.1, "click"), (2.8, "swoosh"), (3.0, "thud"), (4.0, "tick"), (9.2, "impact"), (9.3, "impact"), (11.6, "click"), (13.8, "thud"), (14.0, "buzz"), (16.7, "thud")],
    "121": [(0.1, "click"), (1.7, "swoosh"), (1.9, "pop"), (3.3, "click"), (4.7, "typewriter"), (8.55, "impact"), (9.3, "rise"), (11.2, "tick"), (12.2, "tick"), (13.2, "tick")],
    "122": [(0.1, "pop"), (1.45, "typewriter"), (1.9, "typewriter"), (5.0, "thud"), (7.3, "impact")],
    "123": [(0.1, "click"), (0.4, "thud"), (2.0, "typewriter"), (3.4, "typewriter"), (4.4, "typewriter"), (7.1, "typewriter"), (8.8, "typewriter")],
    "123b": [(0.05, "click"), (0.2, "typewriter"), (3.6, "typewriter"), (5.6, "typewriter")],
    "124": [(0.1, "click"), (1.55, "typewriter"), (2.6, "impact"), (3.9, "thud"), (3.9, "impact"), (4.7, "impact")],
    "125": [(0.1, "click"), (0.4, "thud"), (3.1, "click"), (3.2, "rise"), (4.0, "pop"), (6.75, "click"), (7.5, "typewriter"), (12.1, "buzz"), (12.2, "impact"), (13.7, "thud")],
    "126": [(0.1, "click"), (0.9, "rise"), (2.8, "impact"), (4.8, "impact"), (6.55, "impact"), (7.9, "click")],
    "127": [(0.1, "click"), (0.4, "pop"), (1.5, "pop"), (3.1, "thud"), (5.5, "swoosh"), (6.85, "impact"), (7.0, "swoosh"), (9.6, "thud")],
    "128": [(0.1, "click"), (0.3, "swoosh"), (1.1, "thud"), (2.3, "swoosh"), (3.5, "thud"), (5.0, "click"), (7.5, "impact"), (8.1, "click"), (8.4, "pop"), (8.7, "pop"), (11.3, "thud")],
    "129": [(0.1, "click"), (0.3, "pop"), (2.65, "typewriter"), (3.9, "impact"), (5.0, "impact"), (6.5, "impact"), (7.85, "click"), (8.9, "typewriter"), (9.8, "typewriter")],
    "130": [(0.1, "click"), (0.5, "pop"), (0.75, "pop"), (1.0, "pop"), (2.35, "thud"), (2.55, "thud"), (4.4, "thud"), (5.4, "click"), (6.5, "impact"), (7.5, "swoosh"), (8.1, "pop"), (8.3, "pop")],
    # ── блок 8 (сцены 131–137)
    "131": [(0.1, "click"), (0.6, "pop"), (0.8, "pop"), (4.8, "thud"), (5.9, "click"), (9.0, "typewriter"), (10.0, "pop")],
    "132": [(0.1, "click"), (1.4, "tick"), (1.7, "swoosh"), (3.0, "thud"), (3.9, "impact"), (5.5, "thud"), (5.6, "sparkle"), (7.6, "pop"), (9.4, "click"), (10.8, "glitch2")],
    "133": [(0.1, "impact"), (2.1, "click"), (2.95, "shutter"), (3.0, "thud"), (3.3, "tick"), (4.6, "swoosh"), (6.2, "pop")],
    "134": [(0.1, "click"), (0.8, "tick"), (2.2, "thud"), (2.8, "pop"), (5.2, "swoosh"), (6.5, "shutter"), (6.6, "thud"), (8.5, "impact"), (9.1, "impact"), (10.5, "thud")],
    "135": [(0.1, "click"), (0.8, "pop"), (1.7, "thud"), (3.5, "tick"), (4.8, "swoosh"), (7.0, "click"), (8.0, "tick"), (8.3, "tick"), (8.6, "impact")],
    "136": [(0.1, "thud"), (0.15, "swoosh"), (1.1, "click"), (4.2, "swoosh"), (4.3, "thud"), (5.0, "click"), (6.0, "impact")],
    "137": [(0.1, "click"), (2.3, "swoosh"), (2.8, "pop"), (3.6, "impact"), (5.3, "thud"), (7.6, "pop"), (8.4, "impact")],
    # ── блок 9 (сцены 138–150)
    "138": [(0.1, "click"), (2.3, "pop"), (3.5, "rise"), (3.6, "impact"), (3.7, "glitch"), (5.2, "click"), (7.5, "tick"), (7.8, "tick"), (8.1, "tick")],
    "139": [(0.1, "impact"), (0.8, "pop"), (1.0, "tick"), (1.2, "swoosh"), (2.5, "thud"), (7.0, "impact"), (8.4, "tick"), (8.5, "pop"), (9.7, "click"), (11.5, "thud")],
    "140": [(0.15, "impact"), (1.1, "pop"), (1.3, "typewriter"), (2.8, "tick"), (5.4, "swoosh"), (7.9, "click"), (9.8, "thud")],
    "141": [(0.1, "click"), (0.9, "click"), (1.9, "typewriter"), (3.9, "pop"), (4.0, "thud"), (6.1, "impact"), (6.8, "impact"), (7.5, "thud")],
    "142": [(0.1, "thud"), (2.1, "pop"), (2.3, "pop"), (2.5, "pop"), (3.5, "impact"), (3.65, "impact"), (3.8, "impact")],
    "143": [(0.1, "click"), (3.3, "thud"), (4.2, "pop"), (4.8, "impact"), (5.55, "pop"), (6.6, "pop"), (7.4, "pop"), (8.2, "pop"), (8.9, "impact"), (11.0, "pop"), (11.9, "impact"), (12.9, "pop")],
    "144": [(0.1, "click"), (1.0, "click"), (2.0, "swoosh"), (2.3, "tick"), (2.7, "tick"), (3.1, "impact"), (2.8, "thud"), (6.3, "pop"), (6.6, "pop"), (6.9, "pop"), (5.2, "click")],
    "145": [(0.1, "click"), (3.8, "thud"), (5.3, "rise"), (5.4, "tick"), (7.6, "impact"), (8.5, "pop")],
    "146": [(0.1, "tick"), (0.4, "thud"), (2.1, "click"), (2.6, "swoosh"), (7.6, "pop"), (11.1, "pop"), (11.8, "typewriter"), (14.3, "typewriter")],
    "147": [(0.1, "click"), (0.4, "thud"), (2.1, "tick"), (6.1, "pop"), (6.35, "pop"), (6.6, "pop"), (9.5, "impact"), (10.7, "thud")],
    "148": [(0.1, "click"), (5.4, "tick"), (7.3, "swoosh"), (7.6, "thud"), (9.0, "pop"), (10.7, "impact"), (12.1, "click"), (13.6, "thud")],
    "149": [(0.1, "click"), (1.6, "pop"), (3.1, "pop"), (5.2, "rise"), (5.3, "impact"), (7.5, "whoosh"), (10.0, "click"), (15.5, "thud")],
    "150": [(0.1, "click"), (1.0, "thud"), (2.9, "impact"), (4.1, "impact"), (5.5, "thud"), (5.6, "sparkle"), (6.5, "click")],
    # ── блок 10 (сцены 151–164)
    "151": [(0.1, "click"), (0.5, "pop"), (1.9, "thud"), (2.3, "thud"), (3.4, "click")],
    "152": [(0.1, "click"), (1.6, "impact"), (3.2, "click"), (4.8, "pop"), (5.5, "pop"), (6.3, "pop"), (7.8, "pop"), (9.3, "thud"), (10.8, "pop")],
    "153": [(0.1, "pop"), (0.2, "thud"), (1.3, "pop"), (1.4, "thud"), (2.3, "pop"), (2.4, "thud"), (4.1, "pop"), (5.9, "click"), (6.8, "impact")],
    "154": [(0.1, "click"), (0.9, "rise"), (1.0, "buzz"), (5.1, "whoosh"), (5.2, "thud"), (6.9, "click"), (8.5, "thud"), (10.2, "pop"), (11.3, "pop")],
    "155": [(0.1, "click"), (1.2, "typewriter"), (3.1, "pop"), (4.8, "click"), (5.8, "impact"), (6.8, "pop")],
    "156": [(0.1, "thud"), (1.3, "click"), (2.5, "swoosh"), (3.0, "typewriter"), (4.2, "pop"), (7.2, "thud"), (9.3, "swoosh"), (9.8, "typewriter"), (13.85, "impact"), (15.7, "thud")],
    "157": [(0.1, "click"), (1.6, "pop"), (2.8, "pop"), (3.0, "pop"), (3.2, "pop"), (7.0, "click"), (8.6, "pop"), (11.2, "click")],
    "158": [(0.1, "click"), (1.8, "swoosh"), (3.8, "impact"), (7.2, "swoosh"), (10.8, "impact"), (12.3, "click")],
    "159": [(0.1, "click"), (0.5, "pop"), (1.1, "thud"), (1.4, "impact"), (3.3, "thud"), (3.6, "impact")],
    "160": [(0.1, "click"), (2.9, "tick"), (4.3, "tick"), (5.9, "thud"), (7.4, "thud"), (10.3, "tick"), (10.4, "swoosh"), (11.7, "impact"), (13.6, "tick")],
    "161": [(0.1, "tick"), (0.3, "swoosh"), (2.3, "thud"), (5.9, "tick"), (6.1, "whoosh"), (7.9, "thud"), (9.7, "typewriter"), (12.2, "impact"), (13.5, "tick")],
    "162": [(0.1, "pop"), (0.9, "pop"), (1.7, "typewriter"), (3.9, "typewriter"), (5.7, "click"), (6.5, "thud"), (6.8, "pop")],
    "163": [(0.1, "click"), (0.8, "tick"), (3.0, "tick"), (7.3, "tick"), (8.5, "swoosh"), (9.0, "swoosh"), (12.6, "click"), (14.3, "rise"), (14.9, "impact")],
    "164": [(0.1, "click"), (3.5, "tick"), (3.6, "impact"), (6.3, "thud"), (6.6, "swoosh"), (9.3, "click"), (12.0, "thud"), (12.3, "pop")],
    # ── блок 11 (сцены 165–170)
    "165": [(0.1, "click"), (1.3, "swoosh"), (2.6, "typewriter"), (3.0, "pop"), (5.8, "click"), (8.8, "thud")],
    "166": [(0.1, "typewriter"), (0.15, "pop"), (4.6, "thud"), (8.4, "typewriter"), (8.5, "pop")],
    "167": [(0.15, "typewriter"), (3.0, "typewriter"), (5.35, "typewriter"), (8.3, "typewriter"), (10.1, "impact"), (10.2, "buzz")],
    "168": [(0.1, "click"), (1.3, "pop"), (4.0, "swoosh"), (4.5, "typewriter"), (5.6, "typewriter"), (7.5, "typewriter"), (10.25, "impact"), (11.15, "impact")],
    "169": [(0.1, "click"), (0.5, "rise"), (2.0, "tick"), (3.6, "click"), (4.8, "thud"), (5.8, "thud"), (7.0, "click"), (8.1, "rise"), (8.3, "impact"), (8.4, "glitch")],
    "170": [(0.5, "reveal")],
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
    for i, (sid, mood) in enumerate(AKTY):
        t0 = scenes[sid]["film_start"] - t_shift
        t1 = (scenes[AKTY[i + 1][0]]["film_start"] - t_shift) if i + 1 < len(AKTY) else total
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

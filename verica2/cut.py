#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Куски хроники для «Верицы 2» из сырых записей (релиз verica2-raw) — считается в облаке.

    python3 cut.py '<JSON: [[src, start, dur, out], …]>' <папка сырых> <папка выхода>

Перекодирование (а не -c copy): старт точный, без сдвига на ключевой кадр.
src вида ../verica/archiv/x.mp4 — файл из репозитория первого фильма (уже нарезанный).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C          # noqa: E402

spec, raw, out = json.loads(sys.argv[1]), sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
FF = C.ffmpeg()
for src, start, dur, name in spec:
    path = os.path.join(HERE, src) if src.startswith("..") else os.path.join(raw, src)
    if not os.path.exists(path):
        print("нет источника:", path)
        continue
    dst = os.path.join(out, name)
    has_audio = "Audio:" in subprocess.run([FF, "-nostdin", "-i", path], capture_output=True, text=True).stderr
    cmd = [FF, "-nostdin", "-v", "error", "-y", "-ss", "%.3f" % float(start), "-t", "%.3f" % float(dur), "-i", path]
    if name.endswith(".mp3"):
        cmd += ["-vn", "-c:a", "libmp3lame", "-b:a", "160k", "-ar", "48000", dst]
    else:
        cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30"]
        cmd += ["-c:a", "aac", "-b:a", "160k", "-ar", "48000"] if has_audio else ["-an"]
        cmd += ["-movflags", "+faststart", dst]
    subprocess.run(cmd, check=True)
    print("кусок:", name, "%.1f МБ" % (os.path.getsize(dst) / 1e6))

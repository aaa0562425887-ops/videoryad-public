#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Вклейка переозвученной фразы в дорожку диктора РОВНО на место старой (длина слота сохраняется,
все прочие тайминги не сдвигаются; остаток слота — тишина). Считается в облаке.

    python3 splice.py golos.mp3 vstavka.mp3 <начало слота, с> <конец слота, с> out.mp3
"""
import subprocess
import sys

import core as C

src, ins, a, b, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
slot = b - a
fc = ("[0:a]atrim=0:%.3f,asetpts=N/SR/TB[x];"
      "[1:a]afade=t=in:d=0.03,apad=whole_dur=%.3f,atrim=0:%.3f,asetpts=N/SR/TB[y];"
      "[0:a]atrim=%.3f,asetpts=N/SR/TB[z];"
      "[x][y][z]concat=n=3:v=0:a=1[aout]" % (a, slot, slot, b))
subprocess.run([C.ffmpeg(), "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-i", ins,
                "-filter_complex", fc, "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", out], check=True)
print("готово:", out)

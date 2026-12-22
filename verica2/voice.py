#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Озвучка реплик «Верицы 2» пачкой в облаке (VoiceGen через ozvuchka/ozvuchka_job.py).

    python3 voice.py <папка txt> <golos/lines> <archiv> [all|id1,id2,…]

pNNN.txt → ПЛАНЕТА → golos/lines/pNNN.mp3 (+.srt); oNN.txt → ОЛЬКА NEWS → archiv/oNN.mp3 (+.srt).
Уже озвученные (есть .mp3) пропускаются. Ключи — из окружения (Secrets репозитория).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.join(os.path.dirname(HERE), "ozvuchka", "ozvuchka_job.py")
TPL = {"p": "ПЛАНЕТА", "o": "ОЛЬКА NEWS"}

txt_dir, lines_dir, archiv_dir = sys.argv[1:4]
want = sys.argv[4] if len(sys.argv) > 4 else "all"
ids = None if want == "all" else {x.strip() for x in want.split(",") if x.strip()}
os.makedirs(lines_dir, exist_ok=True)
os.makedirs(archiv_dir, exist_ok=True)
done, skipped, failed = [], [], []
for f in sorted(os.listdir(txt_dir)):
    if not f.endswith(".txt"):
        continue
    base = f[:-4]
    if ids is not None and base not in ids:
        continue
    out = lines_dir if base[0] == "p" else archiv_dir
    if os.path.exists(os.path.join(out, base + ".mp3")):
        skipped.append(base)
        continue
    r = subprocess.run([sys.executable, JOB, os.path.join(txt_dir, f), TPL[base[0]], out])
    (done if r.returncode == 0 else failed).append(base)
    print("·", base, "ок" if r.returncode == 0 else "ОШИБКА %d" % r.returncode, flush=True)
print("озвучено %d · пропущено %d · ошибок %d" % (len(done), len(skipped), len(failed)))
if failed:
    print("упали:", ", ".join(failed))
    sys.exit(1)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Экспорт спецификаций 3D-контейнера для сцены: python3 trid/export.py <sid> <outdir>
Вызывает сцену в нескольких моментах времени; page_panel/panel_scene в режиме KINO_3D_EXPORT пишут
spec.json + face.png + back.png в <outdir>/<key>/ (ключ = sid|title|sub)."""
import os, sys, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sid, outdir = sys.argv[1], sys.argv[2]
os.environ["KINO_3D_EXPORT"] = outdir
os.environ.setdefault("KINO_ARCHIV", os.path.join(HERE, "archiv"))
os.makedirs(outdir, exist_ok=True)
import core as C
import k
import scenes
k.CUR_SID = sid
dur = C.dur_of(sid)
# сцена обходится шагом 0,25 с: контейнер может появляться не с нуля и не один раз (кадры-врезки между 3D-планами)
ts = [0.0, 0.45] + [i * 0.25 for i in range(1, int(dur / 0.25) + 1)] + [max(0.0, dur - 0.3)]
for t in sorted(set(round(x, 3) for x in ts)):
    scenes.SCENES[sid](min(t, dur - 1e-3), dur)
keys = [d for d in os.listdir(outdir) if os.path.exists(os.path.join(outdir, d, "spec.json"))]
print("сцена %s: спецификаций %d → %s" % (sid, len(keys), ", ".join(keys)))

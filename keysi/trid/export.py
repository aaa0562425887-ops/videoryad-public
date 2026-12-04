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
for t in (0.0, 0.45, 0.5 * dur, max(0.0, dur - 0.3)):
    scenes.SCENES[sid](min(t, dur - 1e-3), dur)
keys = [d for d in os.listdir(outdir) if os.path.exists(os.path.join(outdir, d, "spec.json"))]
print("сцена %s: спецификаций %d → %s" % (sid, len(keys), ", ".join(keys)))

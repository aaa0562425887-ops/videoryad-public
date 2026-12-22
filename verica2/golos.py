#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Голос ПЛАНЕТЫ для «Верицы 2» из реплик по одной: golos/lines/pNN.mp3 (+ .srt от сервиса).

    python3 golos.py            → golos/golos.mp3 · golos/golos.srt · voice.srt · golos/lines.json

Реплики склеиваются подряд с паузой GAP; паузы сценария — не здесь, а вставками в timing.py.
Субтитры сервиса сдвигаются на начало своей реплики — по ним работает core.cue().
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C          # noqa: E402
import razbivka           # noqa: E402

GAP = 0.45
LINES = os.path.join(HERE, "golos", "lines")
OUT_MP3 = os.path.join(HERE, "golos", "golos.mp3")
OUT_SRT = os.path.join(HERE, "golos", "golos.srt")
VOICE_SRT = os.path.join(HERE, "voice.srt")
INFO = os.path.join(HERE, "golos", "lines.json")
FF = C.ffmpeg()


def duration(path):
    err = subprocess.run([FF, "-nostdin", "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.?\d*)", err)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = int(t % 60); ms = int(round((t - int(t)) * 1000))
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def main():
    names = sorted(f for f in os.listdir(LINES) if re.match(r"(hook_)?p\d{2,3}\.mp3$", f))
    if not names:
        raise SystemExit("нет реплик в " + LINES)
    tmp = os.path.join(HERE, "golos", "tmp")
    os.makedirs(tmp, exist_ok=True)
    parts, info, cues, t = [], [], [], 0.0
    sil = os.path.join(tmp, "gap.wav")
    subprocess.run([FF, "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-t", "%.3f" % GAP, sil], check=True)
    for i, n in enumerate(names):
        src = os.path.join(LINES, n)
        d = duration(src)
        wav = os.path.join(tmp, n[:-4] + ".wav")
        subprocess.run([FF, "-nostdin", "-v", "error", "-y", "-i", src, "-ac", "2", "-ar", "48000", wav], check=True)
        parts.append(wav)
        info.append({"id": re.sub(r"^hook_", "", n[:-4]), "start": round(t, 3), "dur": round(d, 3), "end": round(t + d, 3)})
        srt = src[:-4] + ".srt"
        if os.path.exists(srt):
            for a, b, txt in razbivka.parse_srt(srt):
                cues.append((a + t, min(b, d) + t, txt))
        t += d
        if i + 1 < len(names):
            parts.append(sil)
            t += GAP
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join("file '%s'\n" % p for p in parts))
    subprocess.run([FF, "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c:a", "libmp3lame", "-b:a", "192k", OUT_MP3], check=True)
    srt_txt = "".join("%d\n%s --> %s\n%s\n\n" % (k + 1, ts(a), ts(b), txt) for k, (a, b, txt) in enumerate(cues))
    open(OUT_SRT, "w", encoding="utf-8").write(srt_txt)
    open(VOICE_SRT, "w", encoding="utf-8").write(srt_txt)
    olga = {}
    arch = os.path.join(HERE, "archiv")
    for f in sorted(os.listdir(arch)) if os.path.isdir(arch) else []:
        if re.match(r"(o\d\d|olga_[a-z])\.mp3$", f):
            olga[f[:-4]] = round(duration(os.path.join(arch, f)), 3)
    json.dump({"gap": GAP, "voice_end": round(t, 3), "lines": info, "olga": olga}, open(INFO, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("голос %.2f с · реплик %d" % (t, len(info)))
    for r in info:
        print("  %s  %7.2f → %7.2f  (%.2f с)" % (r["id"], r["start"], r["end"], r["dur"]))


if __name__ == "__main__":
    main()

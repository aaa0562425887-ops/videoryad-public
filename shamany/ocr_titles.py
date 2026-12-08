#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OCR вшитых титров по кадрам (tesseract, рус+англ). Только в облаке GitHub.

    python3 ocr_titles.py archiv/file.mp4 2 out/file.json

Снимает кадры с заданным шагом (кадр/с), прогоняет OCR по каждому, затем
склеивает соседние кадры с одинаковым/похожим текстом в один титр с
диапазоном времени начала/конца.
"""
import json
import subprocess
import sys
import os
import tempfile


def ocr_frame(path):
    import pytesseract
    from PIL import Image
    img = Image.open(path)
    text = pytesseract.image_to_string(img, lang="rus+eng")
    return " ".join(text.split())


def similar(a, b):
    if not a or not b:
        return a == b
    short, long_ = (a, b) if len(a) <= len(b) else (b, a)
    return short in long_ or long_.startswith(short[: max(1, len(short) - 3)])


def main():
    src, fps, out = sys.argv[1], sys.argv[2], sys.argv[3]
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        ff = "ffmpeg"
    with tempfile.TemporaryDirectory() as td:
        pattern = os.path.join(td, "f_%05d.png")
        subprocess.run(
            [ff, "-nostdin", "-loglevel", "error", "-i", src, "-vf", f"fps={fps}", pattern],
            check=True,
        )
        frames = sorted(f for f in os.listdir(td) if f.startswith("f_"))
        step = 1.0 / float(fps)
        raw = []
        for i, fn in enumerate(frames):
            t = round(i * step, 2)
            text = ocr_frame(os.path.join(td, fn))
            raw.append({"t": t, "text": text})
            print("%7.2f  %s" % (t, text))

    titles = []
    cur = None
    for r in raw:
        if not r["text"]:
            if cur:
                cur["t1"] = r["t"]
                titles.append(cur)
                cur = None
            continue
        if cur and similar(cur["text"], r["text"]):
            cur["t1"] = r["t"]
            if len(r["text"]) > len(cur["text"]):
                cur["text"] = r["text"]
        else:
            if cur:
                titles.append(cur)
            cur = {"t0": r["t"], "t1": r["t"], "text": r["text"]}
    if cur:
        titles.append(cur)

    json.dump({"src": src, "fps": fps, "frames": raw, "titles": titles}, open(out, "w", encoding="utf-8"),
               ensure_ascii=False, indent=0)
    print("--- титры ---")
    for t in titles:
        print("%7.2f-%7.2f  %s" % (t["t0"], t["t1"], t["text"]))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дословная расшифровка звука с пословными таймкодами (faster-whisper, CPU).
Только в облаке GitHub — на машине пользователя не считать.

    python3 transcribe_words.py archiv/file.mp4 ru medium out/file.json
"""
import json
import sys


def main():
    src, lang, model_size, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    import subprocess
    import numpy as np
    from faster_whisper import WhisperModel
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        ff = "ffmpeg"
    raw = subprocess.run(
        [ff, "-nostdin", "-loglevel", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True, check=True,
    ).stdout
    audio = np.frombuffer(raw, np.float32)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio, language=lang, vad_filter=True, word_timestamps=True,
        condition_on_previous_text=False,
    )
    res = []
    for s in segments:
        words = [
            {"t0": round(w.start, 2), "t1": round(w.end, 2), "word": w.word, "p": round(w.probability, 3)}
            for w in (s.words or [])
        ]
        res.append({
            "t0": round(s.start, 2), "t1": round(s.end, 2), "text": s.text.strip(),
            "avg_logprob": round(s.avg_logprob, 3), "no_speech_prob": round(s.no_speech_prob, 3),
            "words": words,
        })
    json.dump(
        {"src": src, "model": model_size, "lang": lang, "segments": res},
        open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0,
    )
    for r in res:
        print("%7.1f-%6.1f  (logp=%.2f ns=%.2f)  %s" % (r["t0"], r["t1"], r["avg_logprob"], r["no_speech_prob"], r["text"]))


if __name__ == "__main__":
    main()

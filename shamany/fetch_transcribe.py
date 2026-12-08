#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скачать видео/аудио по URL (yt-dlp) и сразу расшифровать large-v3.
Только в облаке GitHub.

    python3 fetch_transcribe.py <url> <lang> <out_prefix> [sections...]
"""
import subprocess
import sys
import glob


def main():
    url, lang, out = sys.argv[1], sys.argv[2], sys.argv[3]
    sections = sys.argv[4:]
    cmd = ["yt-dlp", "--no-playlist", "-4", "-f", "bestaudio/best", "-x", "--audio-format", "mp3",
           "-o", f"{out}.%(ext)s"]
    for s in sections:
        cmd += ["--download-sections", f"*{s}"]
    cmd.append(url)
    print("+", " ".join(cmd))
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"::error::yt-dlp не вышло (код {r.returncode}): {url}")
        sys.exit(0)
    found = glob.glob(f"{out}.*")
    if not found:
        print(f"::error::после yt-dlp файла не нашлось: {out}.*")
        sys.exit(0)
    src = found[0]
    import transcribe_words
    sys.argv = ["transcribe_words.py", src, lang, "large-v3", f"{out}.json"]
    transcribe_words.main()


if __name__ == "__main__":
    main()

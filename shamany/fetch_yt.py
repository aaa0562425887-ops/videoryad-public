#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скачивание с YouTube в облаке GitHub: автосубтитры и/или аудио-отрезок.
Без cookies, без обхода блокировок — если сайт отказывает, падает с текстом
ошибки платформы, это и есть ответ "не вышло".

    python3 fetch_yt.py subs <url> out_prefix
    python3 fetch_yt.py audio <url> out_prefix [HH:MM:SS-HH:MM:SS ...]
"""
import subprocess
import sys


def run(cmd):
    print("+", " ".join(cmd))
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"::warning::команда вернула код {r.returncode}: {' '.join(cmd)}")
    return r.returncode


def main():
    mode, url, out = sys.argv[1], sys.argv[2], sys.argv[3]
    common = ["yt-dlp", "--no-playlist", "-4"]
    if mode == "subs":
        run(common + [
            "--write-auto-sub", "--write-sub", "--sub-lang", "ru,ru-orig,en",
            "--skip-download", "-o", f"{out}.%(ext)s", url,
        ])
    elif mode == "audio":
        sections = sys.argv[4:]
        cmd = common + ["-f", "bestaudio", "-x", "--audio-format", "mp3", "-o", f"{out}.%(ext)s"]
        for s in sections:
            cmd += ["--download-sections", f"*{s}"]
        cmd.append(url)
        run(cmd)
    else:
        print("usage: fetch_yt.py subs|audio <url> out [sections]", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()

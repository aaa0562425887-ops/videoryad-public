#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""card:neon_foto — обёртка для облачного рендера карточек (режим cli render_cards.py; 23.12.2026, его слово «делай всё сегодня»).
    python3 neon_cli.py cfg.json out.mp4
cfg = {"spec": {"effects": ["1","13"], "box": "x0,y0,x1,y1", "title": "...", "dur": 10}, "kwargs": {"photo": "cards/photo/…"}}.
Кадр приводится к 1920×1080 (scale+crop), приёмы считаются foto_neon.py (1 контуры, 12 рамка слежения, 13 чертёж) — при
нескольких приёмах длительность делится поровну и кадры идут подряд. mp4 без звука + .sfx.json (accent на старте каждого
приёма, label на середине) + постер. Шрифты: системные Roboto/DejaVu, иначе шрифты посылки (NEON_FONTS).
"""
import glob, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def resolve(p, cfg_dir):
    for c in (p, os.path.join(cfg_dir, p), os.path.join(cfg_dir, "..", p), os.path.join(os.getcwd(), p)):
        if p and os.path.isfile(c):
            return os.path.abspath(c)
    return None


def main():
    cfgp, out = sys.argv[1], sys.argv[2]
    cfg = json.load(open(cfgp, encoding="utf-8")); spec = cfg.get("spec") or {}; kw = cfg.get("kwargs") or {}
    cfg_dir = os.path.dirname(os.path.abspath(cfgp))
    photo = resolve(kw.get("photo") or spec.get("photo") or "", cfg_dir)
    if not photo:
        print("neon_foto: кадр не найден: %s" % (kw.get("photo"),), file=sys.stderr); return 2
    effects = [str(e) for e in (spec.get("effects") or ["1"]) if str(e) in ("1", "12", "13")] or ["1"]
    dur = float(spec.get("dur") or cfg.get("seconds") or 8)
    d_each = max(2.0, dur / len(effects))
    tmp = tempfile.mkdtemp(prefix="neon_")
    p1080 = os.path.join(tmp, "photo_1080.jpg")
    r0 = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", photo, "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
                         "-q:v", "2", p1080], capture_output=True, text=True)
    if r0.returncode != 0:
        print("ffmpeg кадр: " + (r0.stderr or "")[-300:], file=sys.stderr); return 2
    fonts = [d for d in (os.environ.get("NEON_FONTS", ""), os.path.join(cfg_dir, "..", "fonts"), os.path.join(os.getcwd(), "fonts"),
                         os.path.join(os.getcwd(), "cards_render", "fonts")) if d and os.path.isdir(d)]
    env = dict(os.environ, NEON_FONTS=":".join(fonts))
    frames = os.path.join(tmp, "frames"); os.makedirs(frames)
    cmd = ["python3", os.path.join(HERE, "foto_neon.py"), "--photo", p1080, "--effects", ",".join(effects), "--dur", "%.3f" % d_each,
           "--fps", "25", "--title", str(spec.get("title") or ""), "--value", str(spec.get("value") or ""), "--out", frames]
    if spec.get("box"):
        cmd += ["--box", str(spec["box"])]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    seq = os.path.join(tmp, "seq"); os.makedirs(seq); k = 0; ev = []
    for e in effects:
        dirs = sorted(glob.glob(os.path.join(frames, "F%02d_*" % int(e))))
        fr = sorted(glob.glob(os.path.join(dirs[0], "f_*.png"))) if dirs else []
        if fr:
            ev.append({"at": round(k / 25.0 + 0.1, 2), "role": "accent"}); ev.append({"at": round(k / 25.0 + d_each / 2, 2), "role": "label"})
        for f in fr:
            os.link(f, os.path.join(seq, "s_%05d.png" % k)) if hasattr(os, "link") else shutil.copy2(f, os.path.join(seq, "s_%05d.png" % k)); k += 1
    if r.returncode != 0 or k == 0:
        print("foto_neon.py: rc=%d, кадров %d\n%s" % (r.returncode, k, (r.stderr or r.stdout)[-500:]), file=sys.stderr)
        shutil.rmtree(tmp, ignore_errors=True); return 2
    r2 = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "25", "-i", os.path.join(seq, "s_%05d.png"),
                         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                        capture_output=True, text=True)
    if r2.returncode != 0 or not os.path.exists(out):
        print("ffmpeg: " + (r2.stderr or "")[-300:], file=sys.stderr); shutil.rmtree(tmp, ignore_errors=True); return 3
    json.dump(ev, open(out.rsplit(".", 1)[0] + ".sfx.json", "w", encoding="utf-8"), ensure_ascii=False)
    try:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(seq, "s_%05d.png" % (k // 2)), out.rsplit(".", 1)[0] + ".jpg"], capture_output=True)
    except Exception:
        pass
    shutil.rmtree(tmp, ignore_errors=True)
    print("neon_foto: приёмы %s, %d кадров, %.1f с" % ("+".join(effects), k, k / 25.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())

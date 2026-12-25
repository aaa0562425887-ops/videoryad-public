"""Приёмы 1, 12, 13 поверх НАСТОЯЩЕГО фото (кадр из досье): контуры предметов находит код (градиент яркости),
неон рисуется по контурам; рамка слежения — по заданному прямоугольнику объекта.
python3 foto_neon.py --photo port.jpg --box x0,y0,x1,y1 --out frames [--effects 1,12,13]"""
import argparse, glob, math, os
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ap = argparse.ArgumentParser()
ap.add_argument("--photo", required=True); ap.add_argument("--box", default=""); ap.add_argument("--out", default="frames")
ap.add_argument("--effects", default="1,12,13"); ap.add_argument("--fps", type=int, default=25); ap.add_argument("--dur", type=float, default=4.0)
ap.add_argument("--title", default=""); ap.add_argument("--value", default="", help="подпись размера/величины для приёма 13 — ТОЛЬКО из текста диктора, иначе не рисуется")
A = ap.parse_args()
FPS, DUR = A.fps, A.dur
W, H = 1920, 1080
S = 1.0
NEON = (60, 190, 255); NEON2 = (120, 220, 255); ORANGE = (255, 150, 60); INK = (236, 236, 240)


def font(size, bold=True):
    names = (["Roboto-Bold.ttf", "DejaVuSans-Bold.ttf", "Oswald-Bold.ttf", "Arimo-Bold.ttf"] if bold
             else ["Roboto-Regular.ttf", "DejaVuSans.ttf", "Arimo-Regular.ttf"])
    dirs = ["/usr/share/fonts"] + [d for d in os.environ.get("NEON_FONTS", "").split(":") if d]   # шрифты посылки карточек (23.12)
    for c in names:
        for d in dirs:
            h = glob.glob(os.path.join(d, "**", c), recursive=True)
            if h:
                return ImageFont.truetype(h[0], int(size))
    return ImageFont.load_default()


F_M, F_S, F_XS = font(30), font(22), font(16)


def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def glow(layer, radius=10, gain=1.0):
    g = layer.filter(ImageFilter.GaussianBlur(radius))
    if gain != 1.0:
        g = Image.fromarray(np.clip(np.asarray(g).astype(np.float32) * gain, 0, 255).astype(np.uint8))
    return ImageChops.add(g, layer)


def cover(im, w, h):
    k = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * k + 0.5), int(im.height * k + 0.5)), Image.LANCZOS)
    x0 = (im.width - w) // 2; y0 = (im.height - h) // 2
    return im.crop((x0, y0, x0 + w, y0 + h))


PHOTO = cover(Image.open(A.photo).convert("RGB"), W, H)
# медленный наезд на фото (кен-бёрнс кодом): на каждый кадр своя вырезка
def photo_at(t, z0=1.0, z1=1.08):
    z = z0 + (z1 - z0) * t / DUR
    cw, ch = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - ch) / 2
    return PHOTO.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)


def edges_of(img, thr=28):
    """Контуры: величина градиента яркости (Собель кодом), порог, тонкие линии."""
    g = np.asarray(img.convert("L")).astype(np.float32)
    g = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1, :] = g[2:, :] - g[:-2, :]
    mag = np.hypot(gx, gy)
    e = np.clip((mag - thr) / 40.0, 0, 1)
    return e


def neon_layer(img, color=NEON, thr=28, alpha=1.0):
    e = edges_of(img, thr)
    a = (e * 255 * alpha).astype(np.uint8)
    lay = Image.new("RGBA", (W, H), (*color, 0))
    lay.putalpha(Image.fromarray(a))
    return glow(lay, 6, 1.6)


def dark_base(seed=2):
    r = np.random.default_rng(seed)
    a = np.full((H, W, 3), (8, 11, 16), np.float32)
    n = r.normal(0, 1, (H // 4 + 1, W // 4 + 1)).astype(np.float32)
    a += np.kron(n, np.ones((4, 4), np.float32))[:H, :W][..., None] * 3
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def finish(img, i):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    a += np.random.default_rng(i).normal(0, 2.0, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


BOX = tuple(int(v) for v in A.box.split(",")) if A.box else (int(W * 0.3), int(H * 0.35), int(W * 0.7), int(H * 0.7))


def box_at(t):
    """Рамка едет вместе с наездом камеры (та же вырезка, что у фото)."""
    z = 1.0 + 0.08 * t / DUR
    x0, y0, x1, y1 = BOX
    cx, cy = W / 2, H / 2
    return tuple(int(cx + (v - cx) * z) if k % 2 == 0 else int(cy + (v - cy) * z) for k, v in enumerate((x0, y0, x1, y1)))


# ── БЕГУЩИЙ СВЕТ ПО КОНТУРАМ (его слово 24.12 00:15: «там неон бегает прям по фотографии, линией, контурами… у нас просто
#    переходит в неон и замирает»). Контуры → скелет (Чжан-Суэнь, numpy) → цепочки пикселей → полилинии; по каждой бежит
#    яркая голова с хвостом, старты разнесены, движение не прекращается до конца сцены.
def _thin(b):
    """Скелет бинарной маски (Чжан-Суэнь), b — bool массив."""
    img = b.copy()
    for _ in range(40):
        changed = False
        for step in (0, 1):
            P = np.pad(img, 1).astype(np.uint8)
            p2 = P[:-2, 1:-1]; p3 = P[:-2, 2:]; p4 = P[1:-1, 2:]; p5 = P[2:, 2:]
            p6 = P[2:, 1:-1]; p7 = P[2:, :-2]; p8 = P[1:-1, :-2]; p9 = P[:-2, :-2]
            nb = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            trans = sum(((seq[k] == 0) & (seq[k + 1] == 1)).astype(np.uint8) for k in range(8))
            if step == 0:
                c1 = (p2 * p4 * p6 == 0); c2 = (p4 * p6 * p8 == 0)
            else:
                c1 = (p2 * p4 * p8 == 0); c2 = (p2 * p6 * p8 == 0)
            rm = img & (nb >= 2) & (nb <= 6) & (trans == 1) & c1 & c2
            if rm.any():
                img = img & ~rm; changed = True
        if not changed:
            break
    return img


def _trace(sk):
    """Цепочки пикселей скелета → список полилиний [(x, y), …] (в координатах sk)."""
    ys, xs = np.nonzero(sk)
    pts = set(zip(xs.tolist(), ys.tolist()))
    nbrs = lambda p: [(p[0] + dx, p[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and (p[0] + dx, p[1] + dy) in pts]
    deg = {p: len(nbrs(p)) for p in pts}
    seen = set(); paths = []
    starts = [p for p in pts if deg[p] == 1] + [p for p in pts if deg[p] >= 3] + list(pts)
    for s0 in starts:
        if s0 in seen:
            continue
        for first in [s0] if deg[s0] <= 1 else nbrs(s0):
            if first in seen and first != s0:
                continue
            path = [s0]; seen.add(s0); cur = s0; prev = None
            if first != s0:
                path.append(first); seen.add(first); prev, cur = s0, first
            while True:
                nx = [q for q in nbrs(cur) if q not in seen]
                if not nx:
                    break
                # идём «прямее»: сосед, ближе всего к направлению движения
                if prev is not None and len(nx) > 1:
                    dx, dy = cur[0] - prev[0], cur[1] - prev[1]
                    nx.sort(key=lambda q: -((q[0] - cur[0]) * dx + (q[1] - cur[1]) * dy))
                prev, cur = cur, nx[0]; path.append(cur); seen.add(cur)
            if len(path) >= 2:
                paths.append(path)
    return paths


def _smooth(path, k=4):
    out = []
    for i in range(len(path)):
        seg = path[max(0, i - k):i + k + 1]
        out.append((sum(p[0] for p in seg) / len(seg), sum(p[1] for p in seg) / len(seg)))
    return out


def contour_paths(img, thr=28, scale=2, min_len=50, max_paths=80):
    """Полилинии контуров фото в координатах 1920×1080, длинные первыми."""
    e = edges_of(img, thr)
    small = e[::scale, ::scale] > 0.45
    sk = _thin(small)
    paths = [_smooth([(x * scale + scale / 2, y * scale + scale / 2) for x, y in p]) for p in _trace(sk)]
    def plen(p):
        return sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1))
    paths = [(plen(p), p) for p in paths]
    paths = [(L, p) for L, p in paths if L >= min_len]
    paths.sort(key=lambda x: -x[0])
    return paths[:max_paths]


PATHS = contour_paths(PHOTO)
_RNG = np.random.default_rng(7)
_OFF = _RNG.random(max(1, len(PATHS)))          # фаза старта каждой дорожки
_SPD = 320 + 200 * _RNG.random(max(1, len(PATHS)))   # пикселей в секунду


def _zoom_pt(x, y, t):
    z = 1.0 + 0.08 * t / DUR
    return (W / 2 + (x - W / 2) * z, H / 2 + (y - H / 2) * z)


def running_lights(t, color=NEON2, tail=260.0, t0=0.0, limit=None):
    """Слой RGBA: по каждому контуру бежит голова с хвостом; t0 — когда дорожки начинают светиться."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j, (L, p) in enumerate(PATHS[:limit] if limit else PATHS):
        tt = t - t0 - _OFF[j] * 0.8
        if tt <= 0:
            continue
        head = (tt * _SPD[j] + _OFF[j] * L) % (L + tail)
        # накопленные длины
        acc = 0.0; segs = []
        for i in range(len(p) - 1):
            seg = math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
            s_from, s_to = head - tail, head
            if acc + seg >= s_from and acc <= s_to:
                a = max(0.0, min(1.0, (acc - s_from) / tail))      # 0 у хвоста → 1 у головы
                segs.append((_zoom_pt(*p[i], t), _zoom_pt(*p[i + 1], t), a))
            acc += seg
            if acc > s_to:
                break
        for (x0, y0), (x1, y1), a in segs:
            d.line([(x0, y0), (x1, y1)], fill=(*color, int(70 + 185 * a ** 1.2)), width=max(2, int(3 + 4 * a)))
        if segs:
            (hx, hy) = segs[-1][1]
            d.ellipse((hx - 8, hy - 8, hx + 8, hy + 8), fill=(255, 255, 255, 255))
    return glow(lay, 9, 1.8)


def e1(i, t):
    """Фото → неоновые контуры: волна от центра зажигает каркас, и по контурам бежит свет до конца сцены (не замирает)."""
    ph = photo_at(t).convert("RGBA")
    k = ease((t - 0.3) / 1.4)
    # фото гаснет до тёмной подложки, но не исчезает: масса предметов читается
    dim = Image.fromarray((np.asarray(ph.convert("RGB")).astype(np.float32) * (1.0 - 0.5 * k)).astype(np.uint8)).convert("RGBA")
    dark = dark_base()
    dark = Image.blend(dim, dark, 0.22 * k)
    dark.alpha_composite(neon_layer(ph, alpha=0.55))       # статичный каркас — приглушён, главное — бегущий свет
    R = k * math.hypot(W, H) * 0.72
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((W / 2 - R, H / 2 - R, W / 2 + R, H / 2 + R), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(40))
    out = Image.composite(dark, ph, mask)
    if 0 < k < 1:
        ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((W / 2 - R, H / 2 - R, W / 2 + R, H / 2 + R), outline=(*NEON2, 230), width=6)
        out.alpha_composite(glow(ring, 16, 1.5))
    out.alpha_composite(running_lights(t, t0=0.5))
    if k > 0.5 and A.title:
        ImageDraw.Draw(out).text((W * 0.05, H * 0.08), A.title, font=F_M, fill=(*INK, int(255 * ease((k - 0.5) / 0.3))))
    return out


def osc(lay, x, y, w, h, t, seed, label):
    d = ImageDraw.Draw(lay)
    d.rectangle((x, y, x + w, y + h), fill=(8, 10, 16, 170), outline=(*NEON, 120), width=1)
    d.text((x + 8, y + 4), label, font=F_XS, fill=(*INK, 200))
    r = np.random.default_rng(seed); amp = 0.5 + 0.5 * r.random(61)
    pts = [(x + 8 + j * (w - 16) / 60, y + h * 0.65 - h * 0.3 * math.sin(j * 0.4 + t * 5 + seed) * amp[j]) for j in range(61)]
    d.line(pts, fill=(*NEON2, 230), width=2)


def e12(i, t):
    """Слежение поверх фото: рамка по заданному объекту, выноска, мини-графики."""
    out = photo_at(t).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = ease((t - 0.3) / 0.5)
    x0, y0, x1, y1 = box_at(t)
    L = 44 * k
    for (ax, ay, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(ax, ay), (ax + sx * L, ay)], fill=(*NEON2, 255), width=3); d.line([(ax, ay), (ax, ay + sy * L)], fill=(*NEON2, 255), width=3)
    if k >= 1:
        kk = ease((t - 0.8) / 0.4)
        lx, ly = x1, y0 + (y1 - y0) * 0.3
        d.line([(lx, ly), (lx + 120 * kk, ly - 70 * kk)], fill=(*NEON2, 230), width=2)
        if kk >= 1:
            v = 3.48 + 0.1 * math.sin(t * 2)
            d.text((lx + 128, ly - 100), ("%.2f м/с" % v).replace(".", ","), font=F_M, fill=(*INK, 255))
            d.text((lx + 128, ly - 64), "СУДНО · КУРС 94°", font=F_XS, fill=(*NEON2, 230))
    osc(lay, int(W * 0.04), int(H * 0.72), int(W * 0.22), int(H * 0.2), t, 1, "ЗВУК · Гц")
    osc(lay, int(W * 0.28), int(H * 0.72), int(W * 0.22), int(H * 0.2), t, 2, "ДВИЖЕНИЕ · м/с")
    out.alpha_composite(glow(lay, 6, 1.0))
    return out


def e13(i, t):
    """Чертёж поверх фото: синий монохром, неоновые контуры, линии обтекания вокруг объекта, размеры."""
    ph = photo_at(t)
    k = ease((t - 0.3) / 0.8)
    a = np.asarray(ph).astype(np.float32)
    lum = a.mean(-1, keepdims=True) / 255
    blue = np.concatenate([lum * 40 + 10, lum * 90 + 30, lum * 200 + 70], -1)
    out = Image.fromarray(np.clip(a * (1 - k) + blue * k, 0, 255).astype(np.uint8)).convert("RGBA")
    ne = neon_layer(ph, color=(170, 215, 255), thr=30, alpha=0.6 * k)
    out.alpha_composite(ne)
    if k > 0:
        out.alpha_composite(running_lights(t, color=(200, 230, 255), tail=220.0, t0=0.6, limit=40))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box_at(t)
    if k >= 1:
        for ln in range(9):
            yy = y0 + (y1 - y0) * (0.05 + ln * 0.11)
            pts = []
            for j in range(90):
                u = j / 89
                x = x0 - 220 + (x1 - x0 + 440) * u
                bump = math.exp(-((u - 0.5) / 0.25) ** 2) * (1 - ln / 9) * 50
                pts.append((x, yy - bump + 4 * math.sin(u * 20 + t * 3)))
            n0 = int(((t * 0.6 + ln * 0.1) % 1.0) * 90); seg = pts[n0:n0 + 20]
            d.line(pts, fill=(*NEON, 60), width=1)
            if len(seg) > 1:
                d.line(seg, fill=(*NEON2, 230), width=2)
        kk = ease((t - 1.6) / 0.5)
        if kk > 0 and A.value:   # размер — только из текста диктора (--value); выдуманных «294 м» не бывает (24.12)
            yy = y1 + 40
            d.line([(x0, yy), (x0 + (x1 - x0) * kk, yy)], fill=(*INK, 230), width=2)
            d.line([(x0, yy - 10), (x0, yy + 10)], fill=(*INK, 230), width=2); d.line([(x1, yy - 10), (x1, yy + 10)], fill=(*INK, int(230 * kk)), width=2)
            d.text(((x0 + x1) / 2, yy + 14), A.value.upper(), font=F_XS, fill=(*INK, int(255 * kk)), anchor="ma")
    out.alpha_composite(glow(lay, 6, 1.0))
    ImageDraw.Draw(out).text((W * 0.04, H * 0.06), "РЕЖИМ ЧЕРТЕЖА", font=F_M, fill=(*INK, int(255 * k)))
    return out


EFFECTS = {1: e1, 12: e12, 13: e13}
NAMES = {1: "foto_karkas_real", 12: "hud_slezhenie_real", 13: "chertezh_real"}


def job(args):
    n, i = args
    finish(EFFECTS[n](i, i / FPS), i).save(os.path.join(A.out, "F%02d_%s" % (n, NAMES[n]), "f_%04d.png" % i))


if __name__ == "__main__":
    todo = [int(x) for x in A.effects.split(",") if x.strip()]
    for n in todo:
        os.makedirs(os.path.join(A.out, "F%02d_%s" % (n, NAMES[n])), exist_ok=True)
    jobs = [(n, i) for n in todo for i in range(int(FPS * DUR))]
    with Pool(os.cpu_count() or 2) as pool:
        for _ in pool.imap_unordered(job, jobs, chunksize=4):
            pass
    print("done", len(jobs))

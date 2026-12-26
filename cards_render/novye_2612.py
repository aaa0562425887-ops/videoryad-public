#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""НОВЫЕ ВИДЫ КАРТОЧЕК 26.12.2026 — приняты автором по витрине прототипов («все отличные, забираем»).
Восемь видов, чистый PIL, интерфейс рисовалки облака: fn(out=None, *, ..., watermark="", seconds=6.0, t=None, sfx=None, palitra="")
— при t возвращает кадр момента t, при out=путь сохраняет постер.
  karta_rasstoyanie  две точки на карте, растущая линия и счётчик километров   (--tochki «ИМЯ=широта,долгота» ×2..5, --title, --kick)
  odna_doroga        мосты гаснут по одному, остаётся одна подсвеченная дорога (--title, --kick, --text подпись дороги)
  granica_es         участки границы ЕС—Россия загораются по очереди, страна-вопрос пунктиром (--oblasti страны ЕС, --accent страна-вопрос, --title, --kick)
  dolya              число из текста считается под голос, полоса заполняется   (--value «8 %», --title, --kick, --text подпись справа)
  dve_mery           две шкалы с разной скоростью                                (--row «ПОДПИСЬ|ЕДИНИЦА|скорость 0..1» ×2, --title, --kick, --text финальное слово)
  protiv             заявление против факта: вторая плашка перечёркивает первую (--top-text/--top-source, --bottom-text/--bottom-source, --title, --kick)
  publikaciya        наш рендер поста без чужих клейм                             (--author, --role «@handle · роль», --text, --source дата, --title)
  kto_podpishet      документ с пустой строкой подписи и два силуэта «?»          (--title, --kick, --text название документа)
Правила автора зашиты: текст в полях 5 %, ничего поверх другого текста, движение с первого кадра."""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
MX, MY = int(W * 0.05), int(H * 0.05)
HERE = os.path.dirname(os.path.abspath(__file__))
BG = (14, 15, 18); INK = (236, 236, 232); GREY = (120, 122, 128); RED = (204, 34, 30); GOLD = (232, 180, 40); BLUE = (62, 96, 150)

def _font(name, size):
    for d in (os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/dejavu", os.path.join(HERE, "..", "..", "dvizhok", "fonts")):
        p = os.path.join(d, name)
        if os.path.exists(p): return ImageFont.truetype(p, max(8, int(size)))
    return ImageFont.load_default()
HEAD, BODY, BODYB = "Oswald-Bold.ttf", "PTSerif-Regular.ttf", "RobotoCondensed-Bold.ttf"   # только шрифты из fullcycle/fonts — они едут на раннер

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / max(b - a, 1e-6))
def ease_out(x): return 1 - (1 - x) ** 3
def ease_out_expo(x): return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
def ease_io(x): return x * x * (3 - 2 * x)
def rgba(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def over(a, b): return Image.alpha_composite(a, b)

def text_fit(d, xy, text, fname, size, max_w, fill, anchor="la", min_size=24):
    f = _font(fname, size)
    while size > min_size and d.textlength(text, font=f) > max_w:
        size -= 2; f = _font(fname, size)
    d.text(xy, text, font=f, fill=fill, anchor=anchor); return f

def plate(d, box, fill=(0, 0, 0, 160), r=10): d.rounded_rectangle(box, radius=r, fill=fill)
def _title(d, text, size=64, fill=INK):
    if text: text_fit(d, (MX, MY), str(text).upper(), HEAD, size, W - 2 * MX, fill)
def _kicker(d, text, size=34, fill=INK):
    if text: text_fit(d, (MX, H - MY - 12), str(text).upper(), HEAD, size, W - 2 * MX, fill, anchor="ld")
def znak(d, watermark):
    if watermark: d.text((W - MX, MY), str(watermark).upper(), font=_font(HEAD, 26), fill=GREY, anchor="ra")

# ── геоданные (fullcycle/geo/countries.geojson, Natural Earth; ADMIN по-английски)
_GEO = None
def geo():
    global _GEO
    if _GEO is None:
        for p in (os.path.join(HERE, "geo", "countries.geojson"), os.path.join(HERE, "..", "..", "dvizhok", "geo", "ne50.geojson")):
            if os.path.exists(p): _GEO = json.load(open(p, encoding="utf-8")); break
        else: _GEO = {"features": []}
    return _GEO
def polys(admin):
    out = []
    for f in geo()["features"]:
        if f["properties"].get("ADMIN") != admin: continue
        g = f["geometry"]
        if g["type"] == "Polygon": out.append(g["coordinates"][0])
        elif g["type"] == "MultiPolygon": out += [p[0] for p in g["coordinates"]]
    return out
RU2EN = {"ФИНЛЯНДИЯ": "Finland", "ЭСТОНИЯ": "Estonia", "ЛАТВИЯ": "Latvia", "ЛИТВА": "Lithuania", "ПОЛЬША": "Poland", "УКРАИНА": "Ukraine",
         "РОССИЯ": "Russia", "БЕЛАРУСЬ": "Belarus", "БЕЛОРУССИЯ": "Belarus", "НОРВЕГИЯ": "Norway", "ШВЕЦИЯ": "Sweden", "ГЕРМАНИЯ": "Germany",
         "РУМЫНИЯ": "Romania", "МОЛДОВА": "Moldova", "МОЛДАВИЯ": "Moldova", "ВЕНГРИЯ": "Hungary", "СЛОВАКИЯ": "Slovakia", "ТУРЦИЯ": "Turkey",
         "ГРУЗИЯ": "Georgia", "КАЗАХСТАН": "Kazakhstan", "КИТАЙ": "China", "США": "United States of America", "ФРАНЦИЯ": "France", "ИТАЛИЯ": "Italy"}
EN_RU = {v: k for k, v in RU2EN.items()}
def en(name): return RU2EN.get(str(name).strip().upper().replace("Ё", "Е"), str(name))

class Okno:
    def __init__(self, lon0, lon1, lat0, lat1):
        k = math.cos(math.radians((lat0 + lat1) / 2)); self.k = k
        self.s = min(W / ((lon1 - lon0) * k), H / (lat1 - lat0)); self.cx, self.cy = (lon0 + lon1) / 2, (lat0 + lat1) / 2
        self.lon0, self.lon1, self.lat0, self.lat1 = lon0, lon1, lat0, lat1
    def xy(self, lon, lat): return (W / 2 + (lon - self.cx) * self.k * self.s, H / 2 - (lat - self.cy) * self.s)
def draw_country(layer, ok, admin, fill, outline=None, width=1):
    d = ImageDraw.Draw(layer)
    for ring in polys(admin):
        pts = [ok.xy(x, y) for x, y in ring]
        if len(pts) > 2: d.polygon(pts, fill=fill, outline=outline, width=width) if outline else d.polygon(pts, fill=fill)
def shared_border(a, b, ok, d_deg=0.12):
    bpts = [(x, y) for ring in polys(b) for x, y in ring if ok.lon0 - 1 <= x <= ok.lon1 + 1 and ok.lat0 - 1 <= y <= ok.lat1 + 1]
    bpts = bpts[::max(1, len(bpts) // 4000)]; cells = {}
    for x, y in bpts: cells.setdefault((int(x / d_deg), int(y / d_deg)), []).append((x, y))
    def near(x, y):
        cx, cy = int(x / d_deg), int(y / d_deg)
        return any((bx - x) ** 2 + (by - y) ** 2 <= d_deg * d_deg for i in (-1, 0, 1) for j in (-1, 0, 1) for bx, by in cells.get((cx + i, cy + j), ()))
    chains = []
    for ring in polys(a):
        cur = []
        for x, y in ring:
            if near(x, y): cur.append(ok.xy(x, y))
            else:
                if len(cur) > 2: chains.append(cur)
                cur = []
        if len(cur) > 2: chains.append(cur)
    return chains
def glow_line(layer, pts, color, width=8, k=1.0):
    if len(pts) < 2: return
    n = max(2, int(len(pts) * clamp(k))); p = pts[:n]
    g = rgba(); ImageDraw.Draw(g).line(p, fill=color + (120,), width=width * 3, joint="curve"); layer.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(layer).line(p, fill=color + (255,), width=width, joint="curve")

def _tochki(tochki):
    """«ИМЯ=широта,долгота» → [(имя, lon, lat)] (порядок как у map_dist: широта, долгота)."""
    out = []
    for raw in tochki or ():
        nm, _, rest = str(raw).partition("="); parts = [x.strip() for x in rest.split(",") if x.strip()]
        try: la, lo = float(parts[0]), float(parts[1]); out.append((nm.strip(), lo, la))
        except Exception: continue
    return out
def _hav(lo1, la1, lo2, la2):
    R = 6371.0; p1, p2 = math.radians(la1), math.radians(la2); dp, dl = p2 - p1, math.radians(lo2 - lo1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2; return 2 * R * math.asin(math.sqrt(a))

def _wrap(fn):
    def view(out=None, *, seconds=6.0, t=None, watermark="", sfx=None, palitra="", **kw):
        T = float(seconds or 6.0); tt = min(T * 0.6, 3.4) if t is None else float(t)
        im = fn(tt, T, **kw); d = ImageDraw.Draw(im); znak(d, watermark); im = im.convert("RGB")
        if out: im.save(out, quality=92); return out
        return im
    view.__name__ = fn.__name__; view.__doc__ = fn.__doc__; return view

# ── 1. расстояние на карте
def _karta_rasstoyanie(t, T, tochki=(), title="", kick="", **_):
    pts = _tochki(tochki)
    if len(pts) < 2: pts = [("ДРУЖКОВКА", 37.53, 48.62), ("КРАМАТОРСК", 37.58, 48.72)]
    lons = [p[1] for p in pts]; lats = [p[2] for p in pts]; pad = max(0.25, (max(lons) - min(lons)) * 0.9, (max(lats) - min(lats)) * 1.2)
    ok = Okno(min(lons) - pad * 1.3, max(lons) + pad * 1.3, min(lats) - pad * 0.8, max(lats) + pad * 0.8)
    im = Image.new("RGBA", (W, H), BG + (255,)); lay = rgba()
    for adm in ("Ukraine", "Russia", "Belarus", "Poland", "Moldova", "Romania"): draw_country(lay, ok, adm, (30, 32, 38, 255), (46, 48, 56, 255), 1)
    im = over(im, lay); d = ImageDraw.Draw(im)
    for gx in range(MX, W - MX, 120): d.line([(gx, MY), (gx, H - MY)], fill=(24, 26, 31))
    for gy in range(MY, H - MY, 120): d.line([(MX, gy), (W - MX, gy)], fill=(24, 26, 31))
    for i, (nm, lo, la) in enumerate(pts):
        t0 = 0.3 + i * 0.35; kk = ease_out(seg(t, t0, t0 + 0.4)); x, y = ok.xy(lo, la)
        if kk <= 0: continue
        col = RED if i == 0 else (INK if i == 1 else GREY); r = 10 * kk; d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        f = _font(HEAD, 34 * kk + 1); side = "l" if i % 2 else "r"
        if side == "l": d.text((x - 18, y - 20), nm.upper(), font=f, fill=col, anchor="ra")
        else: d.text((x + 18, y - 20), nm.upper(), font=f, fill=col)
    x, y = ok.xy(pts[0][1], pts[0][2]); x2, y2 = ok.xy(pts[1][1], pts[1][2])
    if t > 1.0:
        for i in range(3):
            ph = ((t - 1.0) / 1.4 + i / 3) % 1.0; r = 18 + 70 * ph; a = int(200 * (1 - ph))
            ring = rgba(); ImageDraw.Draw(ring).ellipse([x - r, y - r, x + r, y + r], outline=RED + (a,), width=4); im = over(im, ring)
    kk = ease_io(seg(t, 1.8, 4.0)); km = _hav(pts[0][1], pts[0][2], pts[1][1], pts[1][2])
    if kk > 0:
        lay = rgba(); px, py = x + (x2 - x) * kk, y + (y2 - y) * kk; glow_line(lay, [(x, y), (px, py)], RED, 7); im = over(im, lay); d = ImageDraw.Draw(im)
        v = km * kk; label = (("%.1f" % v).replace(".", ",") if km < 20 else "%d" % round(v)) + " КМ"
        f = _font(HEAD, 96); tw = d.textlength(label, font=f); bx = clamp(px + 40, MX, W - MX - tw - 40); by = clamp(py - 130, MY + 90, H - MY - 150)
        plate(d, [bx - 20, by, bx + tw + 20, by + 110]); d.text((bx, by + 5), label, font=f, fill=INK)
    d = ImageDraw.Draw(im); _title(d, title or "%s — %s" % (pts[0][0], pts[1][0]))
    if t > 4.2: _kicker(d, kick)
    return im

# ── 2. одна дорога
def _odna_doroga(t, T, title="", kick="", text="", **_):
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    river = [(W * 0.56, -20), (W * 0.52, H * 0.25), (W * 0.47, H * 0.5), (W * 0.50, H * 0.75), (W * 0.45, H + 20)]
    d.line(river, fill=(40, 70, 100), width=150, joint="curve"); rnd = random.Random(7)
    for x0, x1 in ((MX, W * 0.40), (W * 0.60, W - MX)):
        for _ in range(140):
            x = rnd.uniform(x0, x1 - 60); y = rnd.uniform(MY + 60, H - MY - 60); d.rectangle([x, y, x + rnd.uniform(18, 50), y + rnd.uniform(14, 40)], fill=(44, 46, 52))
    for y, t0 in ((H * 0.28, 1.4), (H * 0.52, 2.3), (H * 0.76, 3.2)):
        xa, xb = W * 0.42, W * 0.60; d.rectangle([xa, y - 9, xb, y + 9], fill=INK if t < t0 else (90, 40, 40))
        kk = ease_out_expo(seg(t, t0, t0 + 0.35))
        if kk > 0:
            cx, s = (xa + xb) / 2, 46 * kk; d.line([(cx - s, y - s), (cx + s, y + s)], fill=RED, width=12); d.line([(cx - s, y + s), (cx + s, y - s)], fill=RED, width=12)
    road = [(W * 0.36, H * 0.86), (W * 0.26, H * 0.62), (W * 0.18, H * 0.40), (W * 0.10, H * 0.14)]
    d.line(road, fill=(70, 72, 78), width=14, joint="curve"); kk = ease_io(seg(t, 3.8, 5.0))
    if kk > 0:
        lay = rgba(); glow_line(lay, road, GOLD, 12, kk); im = over(im, lay); d = ImageDraw.Draw(im)
        for j in range(6):
            ph = ((t * 0.35) + j / 6) % 1.0
            if ph < kk:
                n = ph * (len(road) - 1); i0 = int(n); fr = n - i0; i1 = min(i0 + 1, len(road) - 1)
                x = road[i0][0] + (road[i1][0] - road[i0][0]) * fr; y = road[i0][1] + (road[i1][1] - road[i0][1]) * fr; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=INK)
        text_fit(d, (W * 0.11 + 30, H * 0.14 - 10), (text or "ЕДИНСТВЕННЫЙ ВЫЕЗД").upper(), HEAD, 44, W * 0.5, GOLD)
    _title(d, title)
    if t > 3.4: _kicker(d, kick)
    return im

# ── 3. граница ЕС — Россия уже есть
_B = {}
def _granica_es(t, T, oblasti=(), accent="", title="", kick="", **_):
    ok = Okno(17.5, 42.5, 43.5, 70.5)
    strany = [en(x) for x in (oblasti or ("Финляндия", "Эстония", "Латвия", "Литва", "Польша"))]; vopros = en(accent or "Украина")
    key = tuple(strany) + (vopros,)
    if key not in _B:
        _B[key] = ({a: shared_border(a, "Russia", ok) for a in strany}, [[ok.xy(x, y) for x, y in ring] for ring in polys(vopros)])
    borders, voutline = _B[key]
    im = Image.new("RGBA", (W, H), BG + (255,)); lay = rgba()
    for a in ("Finland", "Sweden", "Estonia", "Latvia", "Lithuania", "Poland", "Germany", "Denmark", "Czechia", "Slovakia", "Hungary", "Romania", "Bulgaria", "Austria", "Croatia", "Slovenia", "Greece", "Italy", "Netherlands", "Belgium", "France"):
        draw_country(lay, ok, a, (38, 52, 78, 255), (60, 80, 115, 255), 1)
    for a in ("Norway", "Belarus", "Moldova", "Serbia", "Bosnia and Herzegovina", "Turkey", "United Kingdom", "Georgia", "Kazakhstan"): draw_country(lay, ok, a, (30, 32, 38, 255), (46, 48, 54, 255), 1)
    draw_country(lay, ok, vopros, (34, 36, 42, 255), (70, 72, 80, 255), 1)
    kk = seg(t, 0.2, 0.9); draw_country(lay, ok, "Russia", (int(60 + 40 * kk), 28, 28, 255), (120, 40, 40, 255), 1); im = over(im, lay)
    lay = rgba(); labels = []
    for i, a in enumerate(strany):
        t0 = 1.2 + i * 0.55; k2 = ease_io(seg(t, t0, t0 + 0.6))
        if k2 <= 0: continue
        for ch in borders[a]: glow_line(lay, ch, GOLD, 7, k2)
        if borders[a]: labels.append((EN_RU.get(a, a), ) + borders[a][0][0])
    im = over(im, lay); d = ImageDraw.Draw(im); f = _font(HEAD, 30); used = []
    for lab, x, y in labels:
        tx = clamp(x + 24, MX, W - MX - d.textlength(lab, font=f)); ty = clamp(y - 18, MY + 90, H - MY - 90)
        while any(abs(ty - u) < 36 for u in used): ty += 38
        used.append(ty); plate(d, [tx - 8, ty - 4, tx + d.textlength(lab, font=f) + 8, ty + 34], (0, 0, 0, 170), 6); d.text((tx, ty), lab, font=f, fill=GOLD)
    k3 = seg(t, 1.2 + len(strany) * 0.55 + 0.4, 1.2 + len(strany) * 0.55 + 1.2)
    if k3 > 0:
        lay = rgba(); dl = ImageDraw.Draw(lay)
        for ring in voutline:
            n = max(2, int(len(ring) * k3)); pts = ring[:n]
            for i in range(0, len(pts) - 1, 2): dl.line([pts[i], pts[i + 1]], fill=RED + (255,), width=5)
        im = over(im, lay); d = ImageDraw.Draw(im)
        if voutline:
            ring = max(voutline, key=len); cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
            d.text((cx, cy), "?", font=_font(HEAD, 120), fill=RED, anchor="mm")
    d = ImageDraw.Draw(im); _title(d, title)
    if t > T - 1.6: _kicker(d, kick)
    return im

# ── 4. доля на полосе
def _dolya(t, T, value="", title="", kick="", text="", **_):
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im); _title(d, title)
    import re
    m = re.search(r"\d+(?:[.,]\d+)?", str(value or "0")); target = float(m.group(0).replace(",", ".")) if m else 0.0
    unit = re.sub(r"[\d\s.,]", "", str(value or "")) or "%"; pct = unit.strip() == "%"
    scale = 100.0 if pct else max(target, 1.0) * 1.25
    kk = ease_out(seg(t, 0.6, 3.2)); val = target * kk
    x0, x1, y0, y1 = MX, W - MX, H * 0.46, H * 0.60; d.rectangle([x0, y0, x1, y1], fill=(36, 38, 44))
    if pct:
        for i in range(0, 101, 10):
            x = x0 + (x1 - x0) * i / 100; d.line([(x, y1 + 6), (x, y1 + 26)], fill=GREY, width=3); d.text((x, y1 + 36), "%d" % i, font=_font(HEAD, 26), fill=GREY, anchor="mt")
    xf = x0 + (x1 - x0) * clamp(val / scale); d.rectangle([x0, y0, xf, y1], fill=RED)
    lay = rgba(); ImageDraw.Draw(lay).rectangle([xf - 6, y0 - 10, xf + 6, y1 + 10], fill=INK + (255,)); im = over(im, lay.filter(ImageFilter.GaussianBlur(2))); d = ImageDraw.Draw(im)
    big = (("%.1f" % val).replace(".", ",") if target < 100 and target != int(target) or (pct and target < 20) else "%d" % round(val)) + " " + unit
    text_fit(d, (MX, H * 0.42), big, HEAD, 220, W * 0.55, INK, anchor="ld")
    if text: text_fit(d, (W - MX, H * 0.42), str(text).upper(), HEAD, 40, W * 0.40, GREY, anchor="rd")
    if t > 3.4: _kicker(d, kick)
    return im

# ── 5. две меры времени
def _dve_mery(t, T, rows=(), title="", kick="", text="", **_):
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im); _title(d, title)
    rr = []
    for r in (rows or ("ПЕРЕГОВОРЫ|ГОДЫ|0.12", "ДОРОГА ИЗ ГОРОДА|ЧАСЫ|1.0"))[:2]:
        p = [x.strip() for x in str(r).split("|")] + ["", "1.0"]
        try: sp = float(p[2])
        except Exception: sp = 1.0
        rr.append((p[0], p[1], clamp(sp, 0.02, 1.0)))
    ys = (H * 0.40, H * 0.70); cols = (BLUE, RED)
    for (lab, unit, speed), y, col in zip(rr, ys, cols):
        f = _font(HEAD, 44); text_fit(d, (MX, y - 80), lab.upper(), HEAD, 44, W * 0.6, INK); d.text((W - MX, y - 80), unit.upper(), font=f, fill=col, anchor="ra")
        d.rectangle([MX, y - 8, W - MX, y + 8], fill=(40, 42, 48)); p = clamp(ease_io(seg(t, 0.5, 4.5)) * speed); x = MX + (W - 2 * MX) * p
        d.rectangle([MX, y - 8, x, y + 8], fill=col); d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=INK)
    if text and t > 4.6:
        kk = ease_out_expo(seg(t, 4.6, 5.0)); text_fit(d, (W - MX, ys[1] + 50), str(text).upper(), HEAD, int(96 * kk) + 1, W * 0.6, RED, anchor="ra")
    if t > 5.2: _kicker(d, kick)
    return im

# ── 6. заявление против факта
def _protiv(t, T, top=None, bottom=None, title="", kick="", **_):
    top = top or {}; bottom = bottom or {}
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im); _title(d, title)
    k1 = ease_out_expo(seg(t, 0.3, 0.9)); pw = int(W * 0.58); x1 = -pw - 50 + (MX + pw + 50) * k1
    plate(d, [x1, H * 0.30, x1 + pw, H * 0.30 + 200], (40, 42, 48, 255), 14)
    text_fit(d, (x1 + 40, H * 0.30 + 30), str(top.get("text") or "").upper(), HEAD, 72, pw - 80, INK); text_fit(d, (x1 + 40, H * 0.30 + 130), str(top.get("source") or "").upper(), HEAD, 36, pw - 80, GREY)
    k2 = ease_out_expo(seg(t, 2.2, 2.7)); pw2 = int(W * 0.62); x2 = W + 100 - (W + 100 - (W - MX - pw2)) * k2
    if k2 > 0:
        plate(d, [x2, H * 0.58, x2 + pw2, H * 0.58 + 200], RED + (255,), 14)
        text_fit(d, (x2 + 40, H * 0.58 + 30), str(bottom.get("text") or "").upper(), HEAD, 72, pw2 - 80, INK); text_fit(d, (x2 + 40, H * 0.58 + 130), str(bottom.get("source") or "").upper(), HEAD, 36, pw2 - 80, INK)
    k3 = ease_io(seg(t, 3.0, 3.6))
    if k3 > 0: d.line([(MX + 30, H * 0.30 + 100), (MX + 30 + (pw - 60) * k3, H * 0.30 + 100)], fill=RED, width=16)
    if t > 4.2: _kicker(d, kick)
    return im

# ── 7. публикация без чужих клейм
def _publikaciya(t, T, author="", role="", text="", source="", title="", **_):
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    kk = ease_out(seg(t, 0.0, 0.6)); cw, ch = 1500, 760; cx, cy = W / 2, H / 2 + 20; s = 0.92 + 0.08 * kk
    box = [cx - cw * s / 2, cy - ch * s / 2, cx + cw * s / 2, cy + ch * s / 2]
    plate(d, box, (24, 26, 31, 255), 28); d.rounded_rectangle(box, radius=28, outline=(60, 64, 72), width=2)
    x0, y0 = box[0] + 48, box[1] + 44; ini = "".join(w[0] for w in str(author or "A").split()[:2]).upper()
    d.ellipse([x0, y0, x0 + 96, y0 + 96], fill=(70, 90, 130)); d.text((x0 + 48, y0 + 48), ini, font=_font(HEAD, 44), fill=INK, anchor="mm")
    fb = _font(BODYB, 40); d.text((x0 + 120, y0 + 6), str(author), font=fb, fill=INK); nw = d.textlength(str(author), font=fb)
    d.ellipse([x0 + 134 + nw, y0 + 14, x0 + 164 + nw, y0 + 44], fill=(29, 155, 240)); d.text((x0 + 120, y0 + 54), str(role), font=_font(BODY, 30), fill=GREY)
    # перенос текста по ширине карточки
    f = _font(BODY, 38); words = str(text).split(); lines = []; cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) > cw - 120 and cur: lines.append(cur); cur = w
        else: cur = trial
    if cur: lines.append(cur)
    lines = lines[:9]; total = sum(len(l) + 1 for l in lines); n = int(total * ease_io(seg(t, 0.5, T - 1.4))); y = y0 + 140; left = n
    for l in lines:
        take = l[:max(0, min(len(l), left))]; left -= len(l) + 1
        if take: d.text((x0, y), take, font=f, fill=INK)
        y += 52
    if left < 0 and int(t * 3) % 2 == 0 and lines:
        pass
    if source: d.text((x0, box[3] - 70), str(source), font=_font(BODY, 30), fill=GREY)
    _title(d, title)
    return im

# ── 8. кто подпишет
def _kto_podpishet(t, T, title="", kick="", text="", **_):
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    kk = ease_out(seg(t, 0.0, 0.7)); pw, ph = 760, 820; px, py = W / 2 - pw / 2, H * 0.11 + (1 - kk) * 60
    d.rectangle([px, py, px + pw, py + ph], fill=(228, 224, 212))
    text_fit(d, (px + pw / 2, py + 70), (text or "СОГЛАШЕНИЕ О МИРЕ").upper(), HEAD, 48, pw - 100, (40, 38, 36), anchor="mm"); rnd = random.Random(3)
    for i in range(12):
        y = py + 140 + i * 42; w = rnd.uniform(0.55, 0.9) * (pw - 120); vis = seg(t, 0.4 + i * 0.12, 0.6 + i * 0.12)
        if vis > 0: d.rectangle([px + 60, y, px + 60 + w * vis, y + 12], fill=(150, 146, 138))
    sy = py + ph - 120; d.text((px + 60, sy), "ПОДПИСЬ:", font=_font(HEAD, 40), fill=(40, 38, 36)); d.line([(px + 260, sy + 44), (px + pw - 60, sy + 44)], fill=(40, 38, 36), width=3)
    if int(t * 2) % 2 == 0 and t > 2.0: d.rectangle([px + 270, sy - 6, px + 276, sy + 40], fill=RED)
    for sx, t0 in ((W * 0.13, 2.6), (W * 0.87, 3.2)):
        k2 = ease_out(seg(t, t0, t0 + 0.5))
        if k2 <= 0: continue
        cy = H * 0.50; r = 80 * k2; d.ellipse([sx - r, cy - r - 120, sx + r, cy + r - 120], fill=(50, 52, 58))
        d.rounded_rectangle([sx - 170 * k2, cy - 20, sx + 170 * k2, cy + 260], radius=60, fill=(50, 52, 58)); d.text((sx, cy - 120), "?", font=_font(HEAD, int(110 * k2) + 1), fill=RED, anchor="mm")
    _title(d, title)
    if t > 4.2: _kicker(d, kick)
    return im

karta_rasstoyanie = _wrap(_karta_rasstoyanie); odna_doroga = _wrap(_odna_doroga); granica_es = _wrap(_granica_es); dolya = _wrap(_dolya)
dve_mery = _wrap(_dve_mery); protiv = _wrap(_protiv); publikaciya = _wrap(_publikaciya); kto_podpishet = _wrap(_kto_podpishet)
VIDY = ("karta_rasstoyanie", "odna_doroga", "granica_es", "dolya", "dve_mery", "protiv", "publikaciya", "kto_podpishet")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тайминг сцен «Верицы 2» → timing.json. Блок 0 — вручную (HOOK), блоки 1-8 — из разбора сценария stroki.tsv.

Голос — golos/golos.mp3 из реплик по одной (golos.py), начала реплик — golos/lines.json.
Правила блоков 1-8: реплика ПЛАНЕТЫ = сцена; [ПАУЗА N с]/[ТИТР] перед ней = вставка в начало сцены;
[ВЕРИЦА …] = сцена-врезка (оригинал 2 с, перевод ОЛЬГИ с 2,3 с, хвост 0,5 с), её звук — слоями в timing.json;
реплика ОЛЬГИ без врезки перед ней (финал) = сцена-вставка с одним слоем ОЛЬГИ.

    python3 golos.py && python3 timing.py
"""
import csv
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

OLGA_AT, TAIL = 2.3, 0.5
TITLE_T = 2.2            # титр блока показывается столько сверх паузы
CREDITS_T = 10.0         # титры источников в конце
FINAL_ROW = 39           # G 43:00-43:30 — оригинал целиком, перевод после
FINAL_ORIG = 31.5
HOST_Q = {"o04": "А Путин ещё сколько?", "o10": "В Россию уедет?", "o13": "НАТО вмешается?", "o23": "Британия распадётся, отделится Шотландия?"}

# блок 0 «ХУК» — вручную (см. scenes.py)
OLGA0 = {"a": 3.28, "b": 4.72, "d": 4.56}
INS0 = {k: round(OLGA_AT + v + TAIL, 2) for k, v in OLGA0.items()}
HOOK = [("01", "p01", 1.0), ("02", None, INS0["a"]), ("03", "p02", 0.0), ("04", "p03", 1.0), ("05", None, INS0["b"]), ("06", "p04", 0.0),
        ("07", "p05", 1.0), ("08", None, INS0["d"]), ("09", "p06", 0.0), ("10", "p07", 1.5), ("11", "p08", 3.0), ("12", "p09", 0.0),
        ("13", "p10", 0.0), ("14", None, 7.0)]

CODE_FILE = {"A": "FlsuSHQnLco", "B": "6t24G_92c9o", "C": "4nXNYi7iwww", "D": "luj5TqPxMKU", "E": "EuahbogJ0r0", "F": "k9pgzihbZ2w", "G": "8gDSS9f4FSo"}
DATES = {"A": "26.02.2014", "B": "06.06.2015", "C": "25.11.2015", "D": "15.12.2018", "E": "31.12.2018", "F": "27.04.2019", "G": "24.06.2019"}


def load_rows():
    rows = []
    for r in csv.DictReader(open(os.path.join(HERE, "stroki.tsv"), encoding="utf-8"), delimiter="\t"):
        rows.append((int(r["блок"]), r["тип"], r["id"], r["текст"]))
    return rows


def load_vrezki():
    vr = {}
    p = os.path.join(HERE, "vrezki.tsv")
    if not os.path.exists(p):
        return vr
    for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
        if r["код"] == "-":
            continue
        vr[int(r["номер"])] = r
    return vr


def pause_of(text):
    m = re.search(r"(ПАУЗА|ТИШИНА)\s*([\d,\.]+)\s*с", text)
    return float(m.group(2).replace(",", ".")) if m else 0.0


def block_scenes(rows, L, olga, voice_end):
    """сцены блоков 1-8: (словарь полей) без времени голоса — его добавим после"""
    out = []
    pending, title, kadr = 0.0, None, None
    n_in_block, cur_block = 0, None
    last_typ = None
    for k, (b, typ, id_, text) in enumerate(rows):
        if b == 0:
            continue
        if b != cur_block:
            cur_block, n_in_block = b, 0
        if typ == "K":
            pending += pause_of(text)
            m = re.search(r"ТИТР:\s*([^.\]]+)", text)
            if m:
                title = m.group(1).strip()
                pending += TITLE_T
            if "Титры источников" in text:
                pending += CREDITS_T
            m = re.search(r"КАДР:\s*([^\]]+)", text)
            if m:
                kadr = m.group(1).strip()
            last_typ = typ
            continue
        n_in_block += 1
        sid = "%d%02d" % (b, n_in_block)
        if typ == "V":
            row = 4 + int(id_[1:])
            o_id = next((r[2] for r in rows[k + 1:k + 3] if r[1] == "O"), None)
            od = olga.get(o_id, 4.0)
            code = re.search(r"ВЕРИЦА:\s*([A-G])", text).group(1)
            final = row == FINAL_ROW
            ext = ".mp3" if code == "F" else ".mp4"
            file = "v%02d%s" % (row, ext)
            if final:
                orig, olga_at = FINAL_ORIG, FINAL_ORIG + 0.3
                layers = [{"file": file, "start": 3.0, "at": pending, "dur": orig + 0.2, "target": -19.0, "fade_in": 0.2, "fade_out": 0.4},
                          {"file": o_id + ".mp3", "start": 0.0, "at": pending + olga_at, "dur": od, "target": -18.0, "fade_in": 0.0, "fade_out": 0.1}]
                ins = pending + olga_at + od + TAIL
            else:
                olga_at = OLGA_AT
                ins = pending + OLGA_AT + od + TAIL
                layers = [{"file": file, "start": 3.0, "at": pending, "dur": ins - pending, "target": -19.0, "fade_in": 0.2, "fade_out": 0.6, "duck": [(2.0, 2.5, -13.0)]},
                          {"file": o_id + ".mp3", "start": 0.0, "at": pending + OLGA_AT, "dur": od, "target": -18.0, "fade_in": 0.0, "fade_out": 0.1}]
            ru = next((r[3] for r in rows[k + 1:k + 3] if r[1] == "O"), "")
            host = HOST_Q.get(o_id) or (re.search(r"\(([^)]+)\)", ru).group(1) if re.search(r"\(([^)]+)\)", ru) else None)
            ru = re.sub(r"\s*\([^)]*\)\s*", " ", ru).strip()
            out.append({"id": sid, "line": None, "insert": round(ins, 3), "kind": "vrezka", "row": row, "code": code, "file": file, "pic_start": 3.0,
                        "date": DATES[code], "olga": o_id, "olga_dur": od, "olga_at": olga_at, "ru": "«%s»" % ru, "host": host, "pending": pending,
                        "final": final, "title": title, "audio": {"layers": layers}})
            pending, title, kadr = 0.0, None, None
        elif typ == "O":
            if last_typ == "V":
                last_typ = typ
                n_in_block -= 1
                continue
            od = olga.get(id_, 3.0)
            ins = pending + od + 0.4
            prev_v = next((s for s in reversed(out) if s["kind"] == "vrezka"), None)
            out.append({"id": sid, "line": None, "insert": round(ins, 3), "kind": "olga", "row": prev_v["row"] if prev_v else 39, "code": prev_v["code"] if prev_v else "G",
                        "file": prev_v["file"] if prev_v else "v39.mp4", "pic_start": 3.0 + FINAL_ORIG, "date": prev_v["date"] if prev_v else DATES["G"],
                        "olga": id_, "olga_dur": od, "olga_at": 0.0, "ru": "«%s»" % re.sub(r"\s*\([^)]*\)\s*", " ", text).strip(), "host": None, "pending": pending,
                        "final": False, "title": None,
                        "audio": {"layers": [{"file": id_ + ".mp3", "start": 0.0, "at": pending, "dur": od, "target": -18.0, "fade_in": 0.0, "fade_out": 0.1}]}})
            pending, title, kadr = 0.0, None, None
        elif typ == "P":
            out.append({"id": sid, "line": id_, "insert": round(pending, 3), "kind": "narr", "title": title, "kadr": kadr, "text": text})
            pending, title, kadr = 0.0, None, None
        last_typ = typ
    if pending > 0:
        out.append({"id": "%d%02d" % (cur_block, n_in_block + 1), "line": None, "insert": round(pending, 3), "kind": "tail", "title": None})
    return out


def main():
    info = json.load(open(os.path.join(HERE, "golos", "lines.json"), encoding="utf-8"))
    L = {r["id"]: r for r in info["lines"]}
    olga = info.get("olga", {})
    voice_end = info["voice_end"]
    scenes = [{"id": sid, "line": line, "insert": ins, "kind": "hook"} for sid, line, ins in HOOK]
    scenes += block_scenes(load_rows(), L, olga, voice_end)
    # голос: своя реплика, иначе — начало следующей реплики (вставка стоит между репликами)
    starts = []
    for k, sc in enumerate(scenes):
        if sc["line"]:
            starts.append(L[sc["line"]]["start"])
        else:
            starts.append(next((L[s["line"]]["start"] for s in scenes[k + 1:] if s["line"]), voice_end))
    # ближайшая врезка блока — для сцен без раскадровки
    near = {}
    for sc in scenes:
        if sc["kind"] == "vrezka":
            near[sc["id"][0]] = (sc["row"], sc["code"])
    res = []
    for k, sc in enumerate(scenes):
        vs = starts[k]
        ve = starts[k + 1] if (sc["line"] and k + 1 < len(scenes)) else (voice_end if sc["line"] else vs)
        r = dict(sc)
        r.update({"voice_start": round(vs, 3), "voice_end": round(ve, 3), "mid": [], "dur": round(ve - vs + sc["insert"], 3)})
        if sc["kind"] in ("narr", "tail") and sc["id"][0] in near:
            r["near_row"], r["near_code"] = near[sc["id"][0]]
        res.append(r)
    shift = 0.0
    for r in res:
        r["film_start"] = round(r["voice_start"] + shift, 3)
        shift += r["insert"]
        r["film_end"] = round(r["voice_end"] + shift, 3)
    json.dump({"voice_end": voice_end, "cuts": [], "scenes": res}, open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for r in res:
        print("  %-4s %-6s голос %7.2f→%7.2f  фильм %7.2f→%7.2f  (%5.2f с, вставка %.2f) %s" % (
            r["id"], r["kind"], r["voice_start"], r["voice_end"], r["film_start"], r["film_end"], r["dur"], r["insert"], r.get("line") or r.get("olga") or ""))
    print("итого %.2f с · сцен %d" % (res[-1]["film_end"], len(res)))


if __name__ == "__main__":
    main()

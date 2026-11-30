"""Lección 64 (W): eventos cerrados de temperatura en Polymarket y precio del "No" 24 h antes del fin de cada mercado."""
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "poly_clima"
S = requests.Session()


def get(url, params=None, tries=5):
    for i in range(tries):
        try:
            r = S.get(url, params=params, timeout=60)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (400, 404):
                return None
        except requests.RequestException:
            pass
        time.sleep(2 ** i)
    return None


def events(weeks=60):
    """Eventos cerrados de clima, pidiendo ventanas semanales (la API limita la paginación)."""
    f = OUT / "eventos.jsonl"
    if f.exists():
        return [json.loads(l) for l in f.read_text().splitlines()]
    rows, seen = [], set()
    end = pd.Timestamp("2026-12-01", tz="UTC")
    for w in range(weeks):
        a, b = end - pd.Timedelta(days=7 * (w + 1)), end - pd.Timedelta(days=7 * w)
        off = 0
        while True:
            d = get("https://gamma-api.polymarket.com/events", {"tag_slug": "weather", "closed": "true", "limit": 100, "offset": off,
                                                                "end_date_min": a.isoformat(), "end_date_max": b.isoformat()})
            if not d:
                break
            for e in d:
                if e.get("id") in seen or "temperature" not in (e.get("title") or "").lower():
                    continue
                seen.add(e.get("id"))
                ms = [{"q": m.get("question"), "end": m.get("endDate"), "tok": json.loads(m.get("clobTokenIds") or "[]"),
                       "res": json.loads(m.get("outcomePrices") or "[]"), "vol": float(m.get("volumeNum") or m.get("volume") or 0)}
                      for m in e.get("markets", [])]
                rows.append({"id": e.get("id"), "title": e.get("title"), "end": e.get("endDate"), "vol": float(e.get("volume") or 0),
                             "markets": ms})
            off += len(d)
            if len(d) < 100:
                break
            time.sleep(0.3)
        print(f"semana {a:%Y-%m-%d}: eventos acumulados {len(rows)}", flush=True)
    f.write_text("\n".join(json.dumps(r) for r in rows))
    return rows


def price_no(tok_no, end):
    t_end = int(pd.Timestamp(end).timestamp())
    d = get("https://clob.polymarket.com/prices-history", {"market": tok_no, "startTs": t_end - 4 * 86400, "endTs": t_end, "fidelity": 60})
    if not d or not d.get("history"):
        return None
    h = pd.Series({x["t"]: float(x["p"]) for x in d["history"]}).sort_index()
    h = h[h.index <= t_end - 24 * 3600]
    return float(h.iloc[-1]) if len(h) else None


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    ev = events()
    ev = sorted(ev, key=lambda e: e["end"] or "")
    print("eventos de temperatura:", len(ev), "| desde", min(e["end"] for e in ev if e["end"]), "hasta", max(e["end"] for e in ev if e["end"]), flush=True)
    ev = [e for e in ev if e["vol"] >= 1000]
    step = max(1, len(ev) // 700)
    import os
    segunda = os.environ.get("MUESTRA2") == "1"
    sample = ev[step // 2::step] if segunda else ev[::step]                # muestra 2: eventos intercalados, disjunta de la 1
    print("muestra (volumen ≥ 1.000 $, repartida en el tiempo):", len(sample), "eventos", flush=True)
    f = OUT / ("precios2.jsonl" if segunda else "precios.jsonl")
    done = {json.loads(l)["tok"] for l in f.read_text().splitlines()} if f.exists() else set()
    with open(f, "a") as fh:
        for n, e in enumerate(sample):
            for m in e["markets"]:
                if len(m["tok"]) != 2 or len(m["res"]) != 2 or m["tok"][1] in done:
                    continue
                p = price_no(m["tok"][1], m["end"] or e["end"])
                fh.write(json.dumps({"ev": e["id"], "end": m["end"] or e["end"], "q": m["q"], "tok": m["tok"][1], "p_no": p,
                                     "no_gana": float(m["res"][1]) > 0.5, "vol": m["vol"]}) + "\n")
                time.sleep(0.15)
            if n % 50 == 0:
                print("eventos procesados", n, "/", len(sample), flush=True)
    print("FIN", flush=True)

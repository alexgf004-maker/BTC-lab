"""Lección 64 — P: corto tras un pump con objetivo pequeño (regla del bot AngyPanterBot, con stop). W: Polymarket clima.
Uso: python3 lecciones/leccion_64_ideas_bot.py P | W"""
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sclab import data, lab15  # noqa: E402

VARS = {"P1": (0.005, 0.05), "P2": (0.005, 0.10), "P3": (0.02, 0.05)}       # (objetivo, stop)
COST = 0.0007


def rsi(c, n=14):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def job(args):
    sym, liq = args
    try:
        h = data.load(sym, "1h")
    except Exception:
        return []
    if len(h) < 24 * 40:
        return []
    o, hi, lo, c = (h[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    r24 = (h.close / h.close.shift(24) - 1).to_numpy(); rs = rsi(h.close).to_numpy()
    ok_liq = liq.reindex(h.index.floor("1D")).fillna(False).to_numpy()
    fu = lab15._funding(sym)
    rows = []
    for name, (tp, sl) in VARS.items():
        nxt = 0; n = len(h)
        for i in range(24, n - 1):
            if i < nxt or not (r24[i] >= 0.15 and rs[i] >= 70 and ok_liq[i]):
                continue
            j = i + 1; e = o[j]; x = None; k = j
            for k in range(j, min(j + 72, n)):
                if hi[k] >= e * (1 + sl):
                    x = max(o[k], e * (1 + sl)) if k > j else e * (1 + sl); break
                if lo[k] <= e * (1 - tp):
                    x = min(o[k], e * (1 - tp)) if k > j else e * (1 - tp); break
            if x is None:
                k = min(j + 71, n - 1); x = c[k]
            t0 = h.index[j]; t1 = h.index[k] + pd.Timedelta("1h")
            f = float(fu[(fu.index > t0) & (fu.index <= t1)].sum()) if len(fu) else 0.0
            rows.append((name, t0, -(x / e - 1) - 2 * COST + f))
            nxt = j + 72                                                     # 72 h de espera por moneda
    return rows


def tcl(r, t):
    u = r - r.mean(); g = u.groupby(pd.DatetimeIndex(t).tz_localize(None).to_period("W").values).sum()
    return r.mean() / (np.sqrt((g ** 2).sum()) / len(r))


def run_P():
    vol = pd.read_parquet(ROOT / "data" / "vol_diario.parquet")
    liq = (vol.rolling(30, min_periods=20).mean().shift(1) >= 1e6)
    syms = [s for s in vol.columns]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(job, [(s, liq[s]) for s in syms]))
    T = pd.DataFrame([r for rr in res for r in rr], columns=["v", "t", "r"])
    print("P — Corto tras un pump (subida 24 h ≥ 15 % y RSI ≥ 70), monedas con ≥ 1 M$ diarios")
    for name, (tp, sl) in VARS.items():
        X = T[T.v == name]; line = f"  {name} objetivo {100 * tp:.1f} % / stop {100 * sl:.0f} %"
        for lab, a, b in (("2020–22", "2020-01-01", "2023-01-01"), ("2023–26", "2023-01-01", "2026-11-01")):
            Y = X[(X.t >= pd.Timestamp(a, tz="UTC")) & (X.t < pd.Timestamp(b, tz="UTC"))]
            w, l = Y[Y.r > 0], Y[Y.r <= 0]
            line += (f" | {lab}: n {len(Y)}, acierto {100 * len(w) / len(Y):.0f} %, gana {100 * w.r.mean():+.2f} %, "
                     f"pierde {100 * l.r.mean():+.2f} %, media {100 * Y.r.mean():+.3f} %, t {tcl(Y.r, Y.t):+.2f}")
        print(line, flush=True)


def run_W():
    rows = [json.loads(l) for l in (ROOT / "data" / "poly_clima" / "precios.jsonl").read_text().splitlines()]
    T = pd.DataFrame(rows).dropna(subset=["p_no"])
    T["end"] = pd.to_datetime(T.end, utc=True)
    print(f"W — Polymarket, mercados de temperatura: {len(T)} tramos con precio a T−24 h, {T.ev.nunique()} eventos, "
          f"{T.end.min():%Y-%m-%d} → {T.end.max():%Y-%m-%d}\n  Calibración del 'No' (precio a T−24 h → % que gana):")
    for a, b in ((0.5, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 0.95), (0.95, 0.98), (0.98, 1.0)):
        X = T[(T.p_no >= a) & (T.p_no < b)]
        if len(X):
            print(f"    precio {a:.2f}–{b:.2f}: n {len(X):5d}, precio medio {X.p_no.mean():.3f}, gana {X.no_gana.mean():.3f} "
                  f"({100 * (X.no_gana.mean() - X.p_no.mean()):+.1f} puntos)")
    X = T[(T.p_no >= 0.90) & (T.p_no <= 0.98)].copy()
    cost = X.p_no + 0.01
    X["r"] = np.where(X.no_gana, (1 - cost) / cost, -1.0)
    days = X.end.dt.floor("1D"); mid = days.sort_values().iloc[len(days) // 2]
    for lab, Y in (("1.ª mitad", X[days < mid]), ("2.ª mitad", X[days >= mid]), ("total", X)):
        d = Y.groupby(Y.end.dt.floor("1D")).r.mean()
        t = d.mean() / d.std() * np.sqrt(len(d)) if len(d) > 2 else float("nan")
        print(f"  Comprar el 'No' a 0,90–0,98 (+1 ¢) — {lab}: n {len(Y)}, gana {100 * Y.no_gana.mean():.1f} %, "
              f"media {100 * Y.r.mean():+.2f} % por operación, t (días) {t:+.2f}")


def run_W2():
    print("W2 — Comprar el 'No' a 0,50–0,90 (+1 ¢), 24 h antes del fin")
    for lab, fn in (("muestra 1 (donde se vio; solo referencia)", "precios.jsonl"), ("MUESTRA 2 (validación, disjunta)", "precios2.jsonl")):
        T = pd.DataFrame([json.loads(l) for l in (ROOT / "data" / "poly_clima" / fn).read_text().splitlines()]).dropna(subset=["p_no"])
        T["end"] = pd.to_datetime(T.end, utc=True)
        X = T[(T.p_no >= 0.50) & (T.p_no <= 0.90)].copy()
        cost = X.p_no + 0.01
        X["r"] = np.where(X.no_gana, (1 - cost) / cost, -1.0)
        days = X.end.dt.floor("1D"); mid = days.sort_values().iloc[len(days) // 2]
        print(f"  {lab}:")
        for sub, Y in (("1.ª mitad", X[days < mid]), ("2.ª mitad", X[days >= mid]), ("total", X)):
            d = Y.groupby(Y.end.dt.floor("1D")).r.mean()
            t = d.mean() / d.std() * np.sqrt(len(d)) if len(d) > 2 else float("nan")
            print(f"    {sub:9s}: n {len(Y):4d}, precio medio {Y.p_no.mean():.3f}, gana {100 * Y.no_gana.mean():.1f} %, "
                  f"media {100 * Y.r.mean():+.2f} % por operación, t (días) {t:+.2f}")
        q = X.vol.quantile([1 / 3, 2 / 3]).to_numpy()
        for g, Y in (("tramos con poco volumen", X[X.vol <= q[0]]), ("volumen medio", X[(X.vol > q[0]) & (X.vol <= q[1])]),
                     ("tramos con más volumen", X[X.vol > q[1]])):
            print(f"    {g:24s}: n {len(Y)}, volumen mediano {Y.vol.median():,.0f} $, media {100 * Y.r.mean():+.2f} %")


if __name__ == "__main__":
    {"P": run_P, "W": run_W, "W2": run_W2}[sys.argv[1]]()

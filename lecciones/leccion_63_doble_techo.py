"""Lección 63 — Pulir el doble techo (docs/leccion_63.md).
Uso:  salidas                       → parte 1 en el top 30
      validar_salida <X>            → parte 1 en los puestos 31–100
      buscar <X>                    → parte 2 (terciles) en el top 30 con la salida X
      validar_filtro <var> <bajo|alto> <X> → parte 2 en los puestos 31–100"""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "sclab"))
from sclab import data, lab15, universe  # noqa: E402
from rangos import monthly_rank_members  # noqa: E402
from bot.patrones import zigzag  # noqa: E402

AGG = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
XS = ["X0", "X1", "X2", "X3"]
VARS = {"alt_atr": "altura de la figura (ATR)", "sep": "velas entre techos", "sim": "diferencia entre techos / altura",
        "tend": "cierre vs EMA200 (4 h)", "vol": "volatilidad (ATR / precio)", "btc7": "BTC 7 días", "f3": "funding 3 días",
        "volratio": "volumen 2.º techo / 1.er techo", "prof": "profundidad bajo el valle (ATR)"}
DEV_END = pd.Timestamp("2023-01-01", tz="UTC")


def simulate(df, cost, fund, member, btc7):
    o, h, l, c, v = (df[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    prev = np.r_[c[0], c[:-1]]
    atr = pd.Series(np.maximum(h - l, np.maximum(np.abs(h - prev), np.abs(l - prev)))).rolling(14).mean().to_numpy()
    ema = df.close.ewm(span=200, adjust=False).mean().to_numpy()
    f3s = fund.rolling("72h").sum().div(9) if len(fund) else None
    idx = df.index
    by_conf = {}
    for p in zigzag(df):
        by_conf.setdefault(p[3], []).append(p)
    confirmed, pending, rows, busy = [], [], [], {x: -1 for x in XS}
    for i in range(len(df)):
        for p in by_conf.get(i, []):
            confirmed.append(p)
            pending = []
            if len(confirmed) >= 3 and "".join(q[0] for q in confirmed[-3:]) == "HLH":
                (_, E1, x1, _), (_, E2, x2, _), (_, E3, x3, _) = confirmed[-3:]
                hgt = (E1 + E3) / 2 - E2
                if hgt > 0 and abs(E1 - E3) <= 0.15 * hgt:
                    pending = [dict(E1=E1, E2=E2, E3=E3, x1=x1, x3=x3, hgt=hgt, born=i, used=set())]
        keep = []
        for s in pending:
            if i <= s["born"]:
                keep.append(s); continue
            if i - s["born"] > 30:
                continue
            if not (c[i] < s["E2"]):
                keep.append(s); continue
            if member is not None and not member[i]:
                continue
            e, stop0, hg = c[i], max(s["E1"], s["E3"]), s["hgt"]
            risk = stop0 - e
            if not (risk > 0 and atr[i] > 0):
                continue
            t_end = idx[i] + pd.Timedelta("4h")
            fv = f3s.asof(t_end) if f3s is not None and len(f3s) and t_end >= f3s.index[0] else np.nan
            feats = dict(alt_atr=hg / atr[i], sep=s["x3"] - s["x1"], sim=abs(s["E1"] - s["E3"]) / hg, tend=c[i] / ema[i] - 1,
                         vol=atr[i] / c[i], btc7=btc7.asof(t_end.floor("1D")), f3=fv,
                         volratio=v[s["x3"]] / v[s["x1"]] if v[s["x1"]] > 0 else np.nan, prof=(s["E2"] - c[i]) / atr[i])
            for X in XS:
                if busy[X] >= i:
                    continue
                stop = stop0; tgt = e - (2 * hg if X == "X1" else hg); lowm = e; x, k = None, i
                for k in range(i + 1, min(i + 61, len(df))):
                    if h[k] >= stop:
                        x = max(o[k], stop); break
                    if X != "X2" and l[k] <= tgt:
                        x = min(o[k], tgt); break
                    lowm = min(lowm, l[k])
                    if X == "X2":
                        stop = min(stop, lowm + 3 * atr[k])
                    if X == "X3" and e - lowm >= 0.5 * hg:
                        stop = min(stop, e)
                if x is None:
                    k = min(i + 60, len(df) - 1); x = c[k]
                fsum = float(fund[(fund.index > t_end) & (fund.index <= idx[k] + pd.Timedelta("4h"))].sum()) if len(fund) else 0.0
                net = -(x / e - 1) - 2 * cost + fsum
                rows.append(dict(X=X, t=t_end, net=net, R=net * e / risk, **feats))
                busy[X] = k
        pending = keep
    return rows


def job(args):
    sym, mem, cost = args
    try:
        h = data.load(sym, "1h")
    except Exception:
        return []
    df = h.resample("4h").agg(AGG).dropna()
    member = universe.is_member(mem, sym, df.index)
    if not member.any():
        return []
    btc = data.load("BTCUSDT", "1h")["close"].resample("1D").last()
    b7 = (btc / btc.shift(7) - 1).shift(1)
    return [dict(sym=sym, **r) for r in simulate(df, cost, lab15._funding(sym), member, b7)]


def collect(mem, cost):
    syms = sorted(set().union(*mem.values()))
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(job, [(s, mem, cost) for s in syms]))
    return pd.DataFrame([r for rr in res for r in rr])


def line(X):
    d, e = X[X.t < DEV_END], X[X.t >= DEV_END]
    return (f"desarrollo: n {len(d):4d}, {d.R.mean():+.3f}R ({100 * d.net.mean():+.2f} %), acierto {100 * (d.net > 0).mean():.0f} % | "
            f"examen: n {len(e):4d}, {e.R.mean():+.3f}R ({100 * e.net.mean():+.2f} %), acierto {100 * (e.net > 0).mean():.0f} %")


if __name__ == "__main__":
    vol = pd.read_parquet(ROOT / "data" / "vol_diario.parquet")
    mode = sys.argv[1]
    if mode in ("salidas", "buscar"):
        T = collect(universe.monthly_members(vol, 30), 0.0007)
    else:
        T = collect(monthly_rank_members(vol, 30, 100), 0.0010)
    names = {"X0": "X0 objetivo h (actual)", "X1": "X1 objetivo 2h", "X2": "X2 stop dinámico 3 ATR", "X3": "X3 objetivo h + stop a la entrada tras 0,5h"}
    if mode in ("salidas", "validar_salida"):
        print(f"Parte 1 — salidas ({'top 30' if mode == 'salidas' else 'puestos 31–100'})")
        for X in XS:
            print(f"  {names[X]:44s} | {line(T[T.X == X])}", flush=True)
    elif mode == "buscar":
        X = sys.argv[2]; T = T[T.X == X]
        print(f"Parte 2 — terciles en el top 30 con {names[X]} ({len(T)} operaciones, media {T.R.mean():+.3f}R)\n")
        for v, desc in VARS.items():
            Y = T.dropna(subset=[v]); q = Y[v].quantile([1 / 3, 2 / 3]).to_numpy()
            s = f"  {desc:36s}"
            for g, Z in (("bajo", Y[Y[v] <= q[0]]), ("medio", Y[(Y[v] > q[0]) & (Y[v] <= q[1])]), ("alto", Y[Y[v] > q[1]])):
                s += f" | {g}: n {len(Z)}, acierto {100 * (Z.net > 0).mean():3.0f} %, {Z.R.mean():+.3f}R"
            print(s + f" | cortes {q[0]:.4g} / {q[1]:.4g}", flush=True)
    else:
        v, side, X, cut = sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
        T = T[T.X == X]
        keep = T[~(T[v] > cut)] if side == "alto" else T[~(T[v] <= cut)]
        print(f"Parte 2 — validación en los puestos 31–100: quitar el tercil {side} de '{VARS[v]}' (corte fijo {cut:.4g})")
        print(f"  sin filtro | {line(T)}\n  con filtro | {line(keep)}", flush=True)

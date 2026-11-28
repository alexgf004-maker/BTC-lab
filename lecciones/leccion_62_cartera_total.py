"""Lección 62 — Backtest conjunto de todos los bloques (A–M) en su versión actual, empezando con 10.000 $.

Cada bloque tiene su propio capital (como en el bot: no se reequilibra entre bloques). Series diarias en fracción del capital
del bloque, 2020-03-01 → 2026-10-31. Fracciones del bot: A, E, B, D 0,2375; G 0,20; I, J, L 0,10; M 0,2375 (copia de B).
Fuera del cálculo (se declara): F (perpetuos de acciones solo desde 2025), H (depende de la velocidad de ejecución; sin serie
diaria fiable) y K (tokens spot de acciones solo desde mediados de 2026).
"""
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "lecciones")); sys.path.insert(0, str(ROOT / "sclab"))
from sclab import data, lab15, universe  # noqa: E402

CAL = pd.date_range("2020-03-01", "2026-10-31", tz="UTC")
OUT = ROOT / "docs" / "l62_series.csv"


def on_cal(s):
    s = s.copy(); s.index = pd.to_datetime(s.index, utc=True).floor("1D")
    return s.groupby(level=0).sum().reindex(CAL).fillna(0.0)


def serie_AE():
    R = pd.read_csv(ROOT / "docs/l17_bloques_diarios.csv", index_col=0, parse_dates=True)
    a = R["A carry"]; R["A carry"] = a - a.mean() + (1.036 ** (1 / 365.25) - 1)     # A conservador, como en la L43
    return on_cal(R["A carry"]), on_cal(R["E carry inverso"])


def serie_B(m_filter=False):
    vol = pd.read_parquet(ROOT / "data" / "vol_diario.parquet")
    OLD = json.load(open(ROOT / "docs/l11_universo.json"))["todos"]; NEW = json.load(open(ROOT / "docs/l15_filtro.json"))["cripto"]
    s30 = sorted(set(OLD + NEW)); mem = universe.monthly_members(vol[[s for s in s30 if s in vol]], 30)
    import leccion_58_perdedoras_b as L58
    T, closes = L58.collect(mem, syms=s30)                               # B actual: stop que se aprieta tras +2R (L56)
    if m_filter:
        T = T[~(T.f3 <= 2.43e-05)]                                       # M: sin cortos con funding bajo (L58)
    daily, _, _ = lab15._run_portfolio(T[["entry_time", "exit_time", "side", "entry", "R", "r_net", "symbol"]], closes, 0.01, 10)
    return on_cal(daily)


def serie_D():
    from leccion_43_gestor import curve, prep, trades_D
    P = {s: prep(s) for s in ("BTCUSDT", "ETHUSDT")}
    T = {s: trades_D(*P[s], pyramid=True, euphoria=0.0003) for s in P}
    return on_cal((curve(T["BTCUSDT"]) + curve(T["ETHUSDT"])) / 2)


def serie_G():
    from leccion_43_gestor import g_series
    return on_cal(g_series())


def serie_I():
    from leccion_47_flujos import F, zscore
    from leccion_61_stop_i import run
    perp = data.load("BTCUSDT", "1h"); fund = lab15._funding("BTCUSDT")
    cb = pd.read_parquet(F / "coinbase.parquet")["close"]; bs = pd.read_parquet(F / "binance_spot.parquet").iloc[:, 0]
    prem = (cb / bs.reindex(cb.index) - 1).dropna(); prem.index = prem.index + pd.Timedelta("1h")
    z4 = zscore(prem.resample("4h", label="right", closed="right").mean(), 180)
    z4 = z4[(z4.index >= "2020-01-01") & (z4.index <= "2026-10-31")].dropna()
    return on_cal(run(z4, perp, fund, 0))


def serie_J():
    import leccion_57_perdedoras_j as L57
    vol = pd.read_parquet(ROOT / "data" / "vol_diario.parquet")
    T = L57.collect(universe.monthly_members(vol, 30))
    T = T[T.vol_pct > 0.0753]                                            # filtro de la L57
    frac = np.minimum(0.01 / (2 * T.vol_pct), 0.30)                      # tamaño por riesgo: 1 % del bloque a 2 ATR, tope 30 %
    return on_cal(pd.Series((T.r * frac).to_numpy(), index=pd.DatetimeIndex(T.t)))


def _job_L(a):
    from leccion_52_chartistas import AGG, trades
    sym, mem = a
    try:
        df = data.load(sym, "1h").resample("4h").agg(AGG).dropna()
    except Exception:
        return []
    m = universe.is_member(mem, sym, df.index)
    if not m.any():
        return []
    return [(t, net, R) for name, t, net, R in trades(df, 0.0007, lab15._funding(sym), m) if name == "doble techo"]


def serie_L():
    vol = pd.read_parquet(ROOT / "data" / "vol_diario.parquet")
    mem = universe.monthly_members(vol, 100)
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(_job_L, [(s, mem) for s in sorted(set().union(*mem.values()))]))
    T = pd.DataFrame([r for rr in res for r in rr], columns=["t", "net", "R"])
    dist = (T.net / T.R).abs().replace(0, np.nan)
    frac = np.minimum(0.01 / dist, 0.30).fillna(0)
    return on_cal(pd.Series((T.net * frac).to_numpy(), index=pd.DatetimeIndex(T.t)))


FRAC = {"A carry": 0.2375, "E carry inverso": 0.2375, "B corto alt/BTC": 0.2375, "D tendencia": 0.2375, "G ráfaga": 0.20,
        "I prima Coinbase": 0.10, "J redondos": 0.10, "L doble techo": 0.10, "M B con filtro": 0.2375}
CARTERA = ["A carry", "E carry inverso", "B corto alt/BTC", "D tendencia", "G ráfaga"]


def simulate(S, names, capital=10_000.0):
    w = np.array([FRAC[n] for n in names]); w = w / w.sum()
    vals = (1 + S[names]).cumprod() * (capital * w)                      # cada bloque compone con su propio capital
    return vals


if __name__ == "__main__":
    if OUT.exists() and "--rehacer" not in sys.argv:
        S = pd.read_csv(OUT, index_col=0, parse_dates=True)
    else:
        A, E = serie_AE()
        S = pd.DataFrame({"A carry": A, "E carry inverso": E})
        for name, fn in (("B corto alt/BTC", serie_B), ("M B con filtro", lambda: serie_B(True)), ("D tendencia", serie_D),
                         ("G ráfaga", serie_G), ("I prima Coinbase", serie_I), ("J redondos", serie_J), ("L doble techo", serie_L)):
            S[name] = fn(); print("serie lista:", name, flush=True)
        S.to_csv(OUT)
    S.index = pd.to_datetime(S.index, utc=True)
    for lab, names in (("CARTERA ACTUAL (A, E, B, D, G)", CARTERA), ("TODO JUNTO (A, E, B, D, G + I, J, L, M)", list(FRAC))):
        V = simulate(S, names); tot = V.sum(axis=1)
        eq = tot / tot.iloc[0]; dd = (1 - eq / eq.cummax()).max()
        yrs = (tot.index[-1] - tot.index[0]).days / 365.25
        print(f"\n=== {lab}: 10.000 $ el 1-mar-2020 → {tot.iloc[-1]:,.0f} $ el 31-oct-2026 | anual {100 * ((tot.iloc[-1] / 10_000) ** (1 / yrs) - 1):.1f} % "
              f"| caída máxima {100 * dd:.1f} %")
        y = tot.groupby(tot.index.year).last(); prev = pd.concat([pd.Series([10_000.0]), y.iloc[:-1]]).to_numpy()
        print("   por año: " + " | ".join(f"{yr}: {v:,.0f} $ ({100 * (v / p - 1):+.0f} %)" for yr, v, p in zip(y.index, y.to_numpy(), prev)))
        fin = V.iloc[-1]; ini = V.iloc[0]
        print("   por bloque (inicio → final): " + " | ".join(f"{n}: {ini[n]:,.0f} → {fin[n]:,.0f} $" for n in names))
    print("\nRentabilidad de cada bloque por separado (sobre su propio capital):")
    for n in FRAC:
        e = (1 + S[n]).cumprod(); dd = (1 - e / e.cummax()).max()
        print(f"   {n:18s}: ×{e.iloc[-1]:.2f} | caída máxima {100 * dd:.0f} %")

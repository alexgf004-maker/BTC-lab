"""Informe de texto del bot (solo lectura): capital, y por bloque operaciones cerradas, acierto, ganancia media, mejor y peor.
No muestra claves ni datos de la cuenta. Uso en el VPS:
    cd /opt/btclab && sudo -u btclab .venv/bin/python -m bot.informe --config bot/config.yaml
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import yaml

from .main import EXTRA, initial_capital

NOMBRES = {"A_carry": "A carry", "E_carry_inverso": "E carry inverso", "B_corto_alt_btc": "B corto alt/BTC", "D_tendencia": "D tendencia",
           "F_fin_de_semana": "F fin de semana", "G_rafaga": "G ráfaga", "H_prima": "H prima rápida", "I_coinbase": "I prima Coinbase",
           "J_redondos": "J redondos", "K_tokenizadas": "K tokenizadas", "L_doble_techo": "L doble techo", "M_B_filtrado": "M B con filtro"}


def capital_bloque(cfg, name):
    B = cfg.get("bloques", {})
    if name == "M_B_filtrado":
        fr = B.get("M_B_filtrado", {}).get("fraccion", B.get("B_corto_alt_btc", {}).get("fraccion", 0.2375))
    else:
        fr = B.get(name, {}).get("fraccion", EXTRA.get(name, {}).get("fraccion", 0))
    return float(cfg.get("capital", 0)) * float(fr or 0)


def informe(cfg) -> str:
    st = json.loads(Path(cfg["estado"]).read_text())
    rows = list(csv.reader(open(cfg["diario"]))) if Path(cfg["diario"]).exists() else []
    rows = [r for r in rows if r and r[0] != "ts"]
    seg = set(st.get("seguimiento", []))
    sl = st.get("sleeves", {})
    cap0 = float(st.get("capital_inicial") or initial_capital(cfg))
    eq = sum(v.get("balance", 0) for k, v in sl.items() if k not in seg)
    out = [f"INFORME BTC-lab · modo {cfg.get('modo')} · desde {rows[0][0][:10] if rows else '?'} hasta {rows[-1][0][:16] if rows else '?'} UTC",
           f"Cartera: {cap0:,.2f} $ → {eq:,.2f} $ ({100 * (eq / cap0 - 1):+.2f} %) · caída desde el máximo {100 * float(st.get('drawdown', 0) or 0):.2f} %",
           "", f"{'Bloque':18s} {'inicio':>9s} {'ahora':>9s} {'%':>7s} {'abiertas':>8s} {'cerradas':>8s} {'acierto':>7s} "
               f"{'gana med.':>9s} {'pierde med.':>11s} {'mejor':>8s} {'peor':>8s}"]
    for name, v in sl.items():
        c0 = capital_bloque(cfg, name) or v.get("balance", 0)
        tr = v.get("trades", [])
        pn = [float(t.get("pnl", t.get("pnl_patas", 0)) or 0) for t in tr]
        w = [p for p in pn if p > 0]; l = [p for p in pn if p <= 0]
        tag = " (prueba)" if name in seg else ""
        out.append(f"{(NOMBRES.get(name, name) + tag)[:18]:18s} {c0:9,.0f} {v.get('balance', 0):9,.2f} {100 * (v.get('balance', 0) / c0 - 1) if c0 else 0:+6.2f}% "
                   f"{len(v.get('positions', {})):8d} {len(pn):8d} {100 * len(w) / len(pn) if pn else 0:6.0f}% "
                   f"{(sum(w) / len(w)) if w else 0:9.2f} {(sum(l) / len(l)) if l else 0:11.2f} {max(pn) if pn else 0:8.2f} {min(pn) if pn else 0:8.2f}")
    ev = Counter((r[2], r[3]) for r in rows if len(r) > 3)
    omit = {k: n for k, n in ev.items() if k[1].startswith("omitida") or k[1].startswith("error")}
    if omit:
        out += ["", "Señales omitidas y errores:"] + [f"  {NOMBRES.get(b, b)} · {e}: {n}" for (b, e), n in sorted(omit.items())]
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="bot/config.yaml")
    a = ap.parse_args()
    print(informe(yaml.safe_load(open(a.config))))

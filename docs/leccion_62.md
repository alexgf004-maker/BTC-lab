# Lección 62 — Backtest conjunto de todos los bloques (A–M), empezando con 10.000 $

Pregunta del usuario: ¿cuánto se habría hecho con 10.000 $ desde 2020 con todos los bloques que se están probando (hasta M)?
Script: `lecciones/leccion_62_cartera_total.py`; series diarias: `l62_series.csv`; salida: `l62_salida.txt`.

Cada bloque en su **versión actual** (B con el stop que se aprieta tras +2R; D con piramidación y euforia; J con stop 2 ATR, tamaño
por riesgo y sin monedas tranquilas; L con tamaño por riesgo; M = B sin cortos con funding bajo), con su propio capital y sin
reequilibrar, en las proporciones del bot. Periodo 2020-03-01 → 2026-10-31.
**Fuera del cálculo:** F (perpetuos de acciones solo desde 2025), H (depende de la velocidad de ejecución) y K (tokens spot de
acciones solo desde mediados de 2026). G sin sus dos filtros (efecto pequeño). J aproximado (sin el límite de 10 posiciones).

| | 10.000 $ → (oct-2026) | Anual | Caída máxima |
|---|---|---|---|
| Cartera actual (A, E, B, D, G) | **59.292 $** | 30,6 % | 17,9 % |
| Todo junto (A, E, B, D, G + I, J, L, M) | **81.231 $** | 36,9 % | 17,2 % |
| Referencia: comprar BTC y mantener | 90.799 $ | ≈ 39 % | **77 %** |

Por año (todo junto): 2020 +49 %, 2021 +7 %, 2022 +55 %, 2023 +38 %, 2024 +94 %, 2025 +37 %, 2026 (hasta octubre) −10 %.

Cada bloque solo (sobre su propio capital): A ×1,26 · E ×5,05 · B ×16,8 · D ×3,9 · G ×2,05 · I ×3,5 · J ×1,14 · L ×3,75 · M ×25,5.

**Advertencias (importantes):**
1. **Es optimista.** Varias mejoras (stop de B, filtros de J, el bloque L, el filtro de M) se eligieron mirando estos mismos
   años; parte del resultado es ajuste a la historia. En real suele rendir bastante menos (una regla prudente: la mitad).
2. **Depende mucho de B** (y de M, que es casi la misma apuesta): B y M juntos aportan más de la mitad del resultado.
3. **2026 va en −10/−13 %** hasta octubre: las estrategias también tienen años malos.
4. Frente a comprar BTC: resultado parecido, pero con una caída máxima de ~17 % en lugar de 77 %. Esa es la ventaja real.

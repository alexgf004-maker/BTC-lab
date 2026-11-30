# Lección 63 — Pulir el doble techo (bloque L)

El doble techo es la única idea nueva que se repitió en monedas nunca usadas (L52 top 30, L55 puestos 31–100). El usuario pide
pulirla. Riesgo principal: sobreajustar. Por eso: **búsqueda solo en el top 30** (velas de 4 h, 2020 → 2026-10) y **validación en los
puestos 31–100**, que no se miran hasta elegir. Costes 0,07 % por lado + funding (0,10 % en los puestos 31–100). Desarrollo
2020–2022, examen 2023 → 2026-10. Resultado en R (riesgo = distancia al stop).

## 1. Pre-registro (subido antes de calcular)
**Parte 1 — Salidas.** Detector y entrada actuales (giros de 3 ATR, techos a ≤ 0,15h, corto al cerrar bajo el valle, stop en el techo
más alto). Variantes:
- **X0 (actual):** objetivo = altura h; máximo 60 velas.
- **X1:** objetivo = 2h.
- **X2:** sin objetivo; stop dinámico = mínimo desde la entrada + 3 ATR (nunca por encima del inicial); máximo 60 velas.
- **X3:** objetivo h, y el stop baja a la entrada cuando la ganancia llega a 0,5h.
Se elige la variante con mayor media en el top 30, solo si supera a X0 en desarrollo **y** examen del top 30; y se adopta solo si
también supera a X0 en desarrollo y examen de los puestos 31–100.

**Parte 2 — Qué dobles techos evitar** (con la salida que resulte de la parte 1). Variables al entrar:
1. Altura de la figura en ATR.
2. Velas entre los dos techos.
3. Diferencia entre techos / h (simetría).
4. Tendencia: cierre frente a la EMA200 de 4 h.
5. Volatilidad: ATR / precio.
6. BTC en 7 días.
7. Funding medio de 3 días (largos amontonados).
8. **Volumen del segundo techo frente al primero** (el análisis técnico clásico dice: menos volumen en el segundo techo = mejor señal).
9. Profundidad del cierre bajo el valle, en ATR.
Terciles en el top 30; **como mucho un filtro** (quitar un tercil extremo de una variable con patrón ordenado), el de mayor mejora.
Se adopta solo si, con el corte fijo del top 30, mejora la media en desarrollo **y** examen de los puestos 31–100.
Pruebas nuevas: 3 (salidas) + 9 (variables) = 12.

## 2. Resultados — `l63_salidas_top30.txt`, `l63_busqueda.txt`, `l63_validacion.txt`
**Parte 1 — salidas (top 30):**
| Variante | Desarrollo | Examen |
|---|---|---|
| **X0 objetivo h (actual)** | **+0,152R** (n 250, acierto 60 %) | **+0,088R** (n 399, acierto 60 %) |
| X1 objetivo 2h | +0,150R (acierto 53 %) | +0,091R (acierto 56 %) |
| X2 stop dinámico 3 ATR | +0,072R | −0,006R |
| X3 objetivo h + stop a la entrada tras 0,5h | +0,132R | +0,061R |
Ninguna supera a X0 en los dos periodos: **la salida actual se mantiene** (no hizo falta mirar la validación de salidas).

**Parte 2 — terciles (top 30, 649 operaciones, +0,113R):**
| Variable | Bajo | Medio | Alto | ¿Ordenado? |
|---|---|---|---|---|
| Altura (ATR) | +0,070R | +0,153R | +0,114R | No |
| Velas entre techos | +0,073R | +0,063R | +0,201R | No |
| Diferencia entre techos | +0,146R | +0,100R | +0,092R | Sí |
| **Cierre vs EMA200 (4 h)** | **+0,186R** | **+0,090R** | **+0,061R** | **Sí (mayor mejora)** |
| Volatilidad | +0,127R | +0,160R | +0,050R | No |
| BTC 7 días | +0,058R | +0,162R | +0,118R | No |
| Funding 3 días | +0,077R | +0,089R | +0,167R | Sí |
| Volumen 2.º / 1.er techo | +0,175R | +0,015R | +0,147R | No (el "menos volumen en el 2.º techo" clásico no se confirma) |
| Profundidad bajo el valle | +0,142R | +0,022R | +0,173R | No |

Filtro elegido: solo operar el doble techo si el cierre está al menos un 2,9 % por debajo de la EMA200 de 4 h (tendencia bajista).

**Validación (puestos 31–100):**
| | Desarrollo | Examen |
|---|---|---|
| Sin filtro | +0,071R (n 498) | +0,036R (n 1079) |
| **Con filtro** | **+0,076R** (n 373) | **+0,048R** (n 786) |
**Pasa** (mejora en los dos periodos con el corte fijo). Mejora pequeña pero consistente. **Activado en el bloque L**
(`filtro_tendencia: -0.029`).

Conclusión: el doble techo ya estaba bien definido (la salida clásica, objetivo = altura, es la mejor de las probadas). Lo único que
lo mejora de forma robusta es operarlo **a favor de la tendencia bajista**, no como señal de giro en una tendencia alcista.

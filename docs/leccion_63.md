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

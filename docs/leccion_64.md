# Lección 64 — Ideas extraídas de un bot público (AngyPanterBot) y de sus capturas de Polymarket

El usuario compartió un bot de código abierto (Bybit) con un 86–90 % de acierto y capturas de Polymarket comprando "No" a 92–98 ¢ en
mercados de temperatura. Revisión del código: corto tras un pump, take profit 0,5 %, **sin stop** por defecto, 3x; el acierto sale de
un objetivo diminuto y de no cerrar las pérdidas. No se usa el bot; se extraen dos ideas y se prueban con datos.

## 1. Pre-registro (subido antes de calcular y antes de descargar los datos de Polymarket)
**P — Corto tras un pump con objetivo pequeño (su regla, con stop).** Perpetuos de Binance con volumen de 30 días ≥ 1 M$ por día
(fuera del top 30 incluido; su bot opera monedas muy poco líquidas). Cada hora: si la subida de 24 h ≥ +15 % y el RSI(14) horario ≥ 70
→ corto a la apertura de la hora siguiente. Variantes (todas con un periodo de espera de 72 h por moneda):
- **P1:** objetivo 0,5 %, stop 5 %, máximo 72 h (su configuración con el stop opcional activado).
- **P2:** objetivo 0,5 %, stop 10 %, máximo 72 h.
- **P3:** objetivo 2 %, stop 5 %, máximo 72 h.
Costes 0,07 % por lado + funding. Criterio: media neta > 0 en 2020–2022 y 2023 → 2026-10, y t ≥ 2,5.

**W — Comprar el "No" barato-caro en los mercados de temperatura de Polymarket.** Eventos cerrados con etiqueta *weather*
(temperatura máxima o mínima de una ciudad en un día; ~11 tramos por evento). Precio del "No" 24 h antes del fin del evento
(historial horario del CLOB). Compra si ese precio está entre 0,90 y 0,98; coste +1 ¢ (diferencial). Rentabilidad = (1 − coste) / coste
si el "No" gana, −1 si pierde. Calibración descriptiva por tramos de precio (0,50–0,98).
División temporal: primera y segunda mitad de las fechas de la muestra. Criterio: media > 0 en las dos mitades y t ≥ 2,5 (agrupado
por día). Contexto: la L36 vio que en los mercados grandes de Polymarket los favoritos están **caros** (−3,9 % por operación).
Pruebas nuevas: 3 + 1.

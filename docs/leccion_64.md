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

## 2. Resultados
### P — Corto tras un pump con objetivo pequeño — `l64_salida_P.txt`
| Variante | 2020–22: acierto / gana / pierde / media | 2023–26: acierto / gana / pierde / media | t (2023–26) |
|---|---|---|---|
| P1 objetivo 0,5 %, stop 5 % | 85 % / +0,36 % / −5,03 % / **−0,43 %** | 77 % / +0,36 % / −4,96 % / **−0,85 %** | −27,7 |
| P2 objetivo 0,5 %, stop 10 % | **95 %** / +0,36 % / −9,49 % / **−0,17 %** | **89 %** / +0,36 % / −8,98 % / **−0,63 %** | −17,8 |
| P3 objetivo 2 %, stop 5 % | 74 % / +1,86 % / −5,15 % / +0,05 % | 67 % / +1,85 % / −5,15 % / **−0,43 %** | −7,8 |
(18.462 operaciones; monedas con ≥ 1 M$ de volumen diario.)

**Rechazadas las tres.** P2 reproduce el acierto de las capturas del bot (89–95 %) y **pierde** en los dos periodos: cada acierto
deja +0,36 % y cada fallo −9 %. Sin stop (la configuración del bot), las pérdidas serían todavía mayores. Confirma la L48 (U): tras un
pump, el precio suele seguir subiendo lo bastante como para que el corto pierda en promedio.

### W — Comprar el "No" en los mercados de temperatura de Polymarket — `l64_salida_W.txt`
Muestra: 707 eventos (7.616 tramos con precio 24 h antes del fin), 2025-10 → 2026-11, repartidos en el tiempo, volumen ≥ 1.000 $.
| Precio del "No" a T−24 h | n | Precio medio | Gana | Diferencia |
|---|---|---|---|---|
| 0,50–0,70 | 1042 | 0,620 | 70,3 % | **+8,3 puntos** |
| 0,70–0,80 | 763 | 0,749 | 81,1 % | **+6,2 puntos** |
| 0,80–0,90 | 680 | 0,847 | 88,5 % | +3,8 puntos |
| 0,90–0,95 | 572 | 0,926 | 93,7 % | +1,1 puntos |
| 0,95–0,98 | 758 | 0,965 | 97,1 % | +0,6 puntos |
| 0,98–1,00 | 3635 | 0,995 | 99,8 % | +0,3 puntos |

**Regla pre-registrada (No a 0,90–0,98): rechazada.** Gana el 95,8 % de las veces pero queda en −0,20 % por operación (1.ª mitad
+0,31 %, 2.ª mitad −0,71 %; t +0,68).

**Observación posterior (no es un hallazgo todavía):** el "No" está claramente barato entre 0,50 y 0,90; es decir, el "Sí" de una
temperatura concreta se paga de más (sesgo hacia lo improbable, el contrario de lo que la L36 vio en los mercados grandes).

## 3. Pre-registro adicional W2 (escrito antes de descargar la muestra de validación)
Regla: comprar el "No" si su precio 24 h antes del fin está entre **0,50 y 0,90**; coste +1 ¢. Se valida en una **segunda muestra
de eventos, disjunta** de la primera (eventos intercalados entre los ya usados, mismo periodo y mismo filtro de volumen), que no
se ha mirado. Criterio: media > 0 en las dos mitades de esa muestra y t ≥ 2,5 (agrupado por día). Advertencias que se medirán:
liquidez (volumen de cada tramo) y que el precio histórico del CLOB es el de la última operación, no necesariamente ejecutable.

## 4. Resultado de W2 — `l64_salida_W2.txt`
| Muestra | 1.ª mitad | 2.ª mitad | Total (t) |
|---|---|---|---|
| 1 (donde se vio; referencia) | −0,54 % (n 1239) | +16,25 % (n 1271) | +7,96 % (t 4,28) |
| **2 (validación, disjunta)** | **−0,39 %** (n 1256) | **+12,31 %** (n 1257) | +5,96 % (t 2,73) |

**Por volumen del tramo (muestra 2):** poco volumen (mediana 122 $): **+20,9 %** · volumen medio (4.774 $): +6,1 % · más volumen
(12.833 $): **−9,1 %**. (Muestra 1: +26,3 %, +5,8 %, −8,2 %.)

**W2 rechazada.** No gana en la primera mitad (−0,39 %), y la ventaja aparente sale entera de los tramos con muy poco volumen
(≈ 100 $), donde el "precio" histórico es la última operación de alguien y no un precio al que se pueda comprar de verdad. En los
tramos con volumen real, comprar el "No" **pierde** (−8 a −9 %). Es un espejismo de liquidez, no una ventaja.
Lo que podría tener ventaja real en estos mercados es usar **pronósticos meteorológicos** mejores que el mercado (no probado: requiere
historial de pronósticos).

## 5. Conclusión de la lección
Del bot y de sus capturas no sale ninguna pieza nueva: el corto tras pumps con objetivo pequeño pierde (aunque acierte el 89–95 %), y
la ventaja de Polymarket clima desaparece al exigir liquidez real. Las dos confirman que un acierto alto o una ganancia en capturas no
dicen nada sin el resultado medio y la liquidez.

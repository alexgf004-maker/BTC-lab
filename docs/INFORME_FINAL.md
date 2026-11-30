# Informe final — 22 lecciones de investigación de estrategias en Binance

## 1. Método
Cada idea se probó con: reglas fijadas y commiteadas ANTES de ver resultados; costes reales (comisiones, deslizamiento, funding);
universo point-in-time con monedas deslistadas (sin sesgo de supervivencia); criba en desarrollo y examen UNA vez en datos no vistos
(monedas nuevas o periodos nuevos); corrección por pruebas múltiples (Benjamini-Hochberg y Deflated Sharpe sobre ~400 pruebas);
auditorías que detectaron y corrigieron varios errores (unidades de tiempo, precios congelados de monedas deslistadas, sesgo de
supervivencia, ejecución de stops, cobro del funding al segundo).
Datos: 923 perpetuos USDT de Binance (700 criptos tras excluir acciones y materias primas), spot, funding, interés abierto, libro de
órdenes, operaciones individuales, Hyperliquid, futuros trimestrales, índice de volatilidad implícita y datos en cadena de BTC.

## 2. Lo que funciona: la cartera de cuatro bloques (1/4 cada uno)
| Bloque | Qué hace | Por qué funciona | Cuándo gana | Evidencia |
|---|---|---|---|---|
| **A Carry de funding** | largo spot + corto perpetuo cuando el funding es alto | los especuladores pagan por apalancarse en largo | euforia | 4 conjuntos independientes; rejilla estable (Sharpe 3,7–5,1) |
| **E Carry inverso** | largo perpetuo + corto spot prestado cuando el funding es muy negativo | los cortos pagan en el miedo | pánico, mercados bajistas | examen corregido en monedas nuevas; aguanta interés del 150 %; rejilla 4,4–4,7 |
| **B Corto de altcoins débiles frente a BTC** | corto altcoin + largo BTC al romper a la baja su ratio | emisión de tokens, desbloqueos, rotación a BTC | desplomes y concentración en BTC | PF 1,38–1,71 en 4 conjuntos; examen en 482 monedas nuevas; rejilla 0,98–1,45 |
| **D Tendencia en BTC y ETH** | largo en rupturas con stop dinámico | momentum de serie temporal | subidas largas | la más débil: Sharpe esperado ≈ 0,7 |

Correlaciones mensuales entre bloques: −0,21 a +0,06. En ninguna de las seis grandes crisis (mayo 2021, LUNA, 3AC, FTX, agosto 2024,
10-oct-2025) la cartera perdió más de un 0,5 %; en 2022 (BTC −64 %) ganó un +28 %.

## 3. Expectativa realista
| | Histórico (dentro de muestra) | **Esperado (con descuento: Sharpe de cada bloque a la mitad)** |
|---|---|---|
| Rentabilidad anual | 34 % | **≈ 15 %** a 1x, ≈ 23 % a 1,5x |
| Caída máxima | 7,7 % | **≈ 11 %** a 1x; 32 % de probabilidad de una caída > 20 % en 3 años a 1,5x |
| Probabilidad de perder en un año | 0,4 % | **≈ 11–12 %** |
| Win rate | carry 72–83 %, carry inverso 40–57 %, S1 45 %, tendencia ≈ 40 % | |

## 4. Lo que NO funciona (descartado con pruebas)
Scalping en 1–5 min (4 hipótesis, ni siquiera ventaja bruta); grid trading (−32 % anual); retrocesos y reversiones (RSI, VWAP, ratio alt/BTC);
momentum relativo semanal; patrones de calendario (0 de 96); libro de órdenes y adelanto de BTC (predicen, pero 5–15 veces menos que los
costes); captura del pago de funding; corto tras pumps, mechas hacia arriba y "lotería"; tendencia bajista como cobertura; venta de
volatilidad sin cubrir; cortos tras listados (la caída existe pero el corto está saturado); modelos de aprendizaje automático (Sharpe
neto ≤ 1,4, no superan el filtro de suerte). Candidatas sin aprobar: pescar mechas en monedas consolidadas; modelo direccional con posicionamiento.

## 5. Riesgos que los datos no resuelven
1. **Disponibilidad del préstamo** para el carry inverso (límites de Binance por moneda y usuario).
2. **Riesgo de exchange:** casi todo el capital en Binance.
3. **Degradación:** las primas pueden comprimirse (el carry normal ya rinde poco desde 2025).
4. **Ejecución:** dos patas simultáneas, reequilibrio de márgenes, monedas pequeñas en S1.
5. **Régimen:** una temporada de altcoins castiga a S1 (2021: −18 %).

## 6. Reglas de operación recomendadas
- Apalancamiento de la cartera: **1x al empezar, máximo 1,5x.**
- Fases: testnet → real con capital pequeño (verificar préstamo y ejecución) → escalar si el real se parece a lo esperado.
- Parada: revisar todo si la cartera cae un 15 % desde su máximo; detener si cae un 25 %.
- El bot debe ejecutarse fuera de esta sesión (Binance bloquea la API de margen desde esta región).

## 7. Ampliación (Lecciones 23–24): primer hallazgo propio
**Reversión del fin de semana en perpetuos de acciones de EE. UU.** De viernes a domingo, los perpetuos de acciones y ETFs de EE. UU. que
cotizan 24/7 en Binance se mueven sin que los creadores de mercado puedan cubrirse (la bolsa y los futuros del CME están cerrados); ese
movimiento revierte ≈ 55 % al reabrir los futuros el domingo por la noche. Corr −0,39 / −0,45 en dos conjuntos de activos, +0,9 % por fin de
semana (t 3,4), 95 de 105 activos positivos. El efecto NO existe entre semana (cuando sí pueden cubrirse) → mecanismo confirmado.
Límites: 29 fines de semana de historia y capacidad moderada. **Candidata a quinta pieza, a operar en pequeño.**
La prima del perpetuo frente al índice (Lección 23) mejora el momento de entrada del carry inverso; no es una pieza aparte.

## 8. Corrección al construir el bot (paridad con el backtest)
El backtest del carry normal suponía margen ilimitado para la pata corta. Con el capital real del bloque, en las grandes subidas no
alcanza y hay que reducir: **rentabilidad ejecutable +3,6 % anual (no +15,9 %)**. El carry inverso se confirma (+2,6 % frente a +2,8 % por episodio).
Cartera recalculada (1/4 por bloque, conjuntos de parámetros): **+29,7 % anual histórico, caída máxima 9,5 %; con descuento +13,6 % anual.**
10 000 $ en 2020 → 56 734 $ (simulación) / 23 387 $ (con descuento).

## 9. Segunda ampliación (Lecciones 27–31): agotar scalping, swing y hold
Cinco lecciones nuevas, cada una con pre-registro commiteado antes de los resultados (178 pruebas más; ≈ 598 en total).
| Lección | Qué se probó | Resultado |
|---|---|---|
| 27 Hold | Gestión por volatilidad, filtro de 200 días, índice top-10, DCA (BTC desde 2013) | El filtro de 200 días + exposición por volatilidad **reduce la caída a la mitad** (67–85 % → 25–49 %) con el mismo Sharpe, pero no mejora el Sharpe en todos los periodos. Índice de altcoins y DCA peores que BTC de golpe. |
| 28 Carry entre familias | Funding de USDT frente a USDC y COIN-M de la misma moneda | Rechazado: el diferencial es pequeño, cambia de signo y los costes se lo comen. El perpetuo USDT es el que paga MENOS. |
| 29 Scalping de verdad | Creador de mercado tick a tick con cola conservadora (y con señal del libro), números redondos | Rechazado: la selección adversa (0,7–1,5 pb) supera el diferencial (1–2 pb) incluso con 1 ms y comisión 0. Scalping descartado por los dos lados. |
| 30 Opciones | Prima de volatilidad (Deribit 2019–2026) con iron condors y spreads de put, semanales y mensuales | La prima existe (+5 pts en 2023–26) pero está en las colas que el seguro devuelve: todas las estructuras con riesgo limitado pierden. |
| 32 Desbloqueos de tokens | Calendarios de DefiLlama (1 384 eventos, 89 monedas): corto antes del desbloqueo y factor de emisión | La emisión pesa (−1 a −3 % extra antes de grandes desbloqueos; las monedas con emisión caen siempre frente a BTC), pero no mejora lo que ya hace B: el corto puntual no llega a t ≥ 3 y el permanente se hunde en 2021. |
| 33 Estrategias de redes sociales | CRT + CISD ("Smart Money"), 5 versiones, ≈ 120 000 operaciones | Acierta el 60 % pero con objetivo de 0,5R: pierde (−0,03 a −0,12R). Con objetivo 1:2 el acierto cae al 41 %. |
| 34 Forex (divisas principales) | Carry, tendencia, valor y combinación, 1985–2026 (datos de la Reserva Federal) | Funcionaron hasta 2005 (Sharpe 0,77); desde 2006, Sharpe −0,09 con costes de CFD. Primas agotadas. |
| 35 Forex intradía y swing | CRT, CRT + CISD, reversión 1:1, ruptura de Londres, bloque D y números redondos en 10 pares, 2012–2026 | Las 7 pierden con costes de bróker ECN. Sin costes, solo la ruptura de Londres tiene ventaja (+0,03R), menor que los costes. |
| 36 Mercados de predicción | Polymarket, 26 012 mercados: comprar favoritos y casi seguros | Rechazado: los favoritos están CAROS (al revés del sesgo clásico). El "Sí" infravalorado 4–5 pts podría ser un sesgo de selección: solo seguimiento en tiempo real. |
| 37 Acciones tokenizadas | Tokens spot de acciones en Binance: carry, fin de semana, arbitraje spot-perpetuo | Carry rechazado; el fin de semana confirma el bloque F; arbitraje spot-perpetuo (+0,34 %, t 2,9) candidato a seguimiento. |
| 38 Estrategia ICT del Nasdaq (redes sociales) | Tomas de liquidez + ventanas macro + IFVG, Nasdaq 100 en 1 min 2012–2026 | Acierta el 51 % con 1:1 y el 37 % con 2:1 (no el 70 % publicado): sin ventaja. |
| 39 Price action del libro "La biblia del trading con velas" | Ruptura + retroceso + pin bar + media 21 + Fibonacci, forex y cripto | Forex pierde incluso sin costes; en cripto la versión de confluencia brilló en 2020–23 (+0,98R) y se quedó en cero en 2023–26. Rechazada. |
| 40 Suite del BTC-Strategy-Monitor | Sus 4 motores, sin cambios, en ETH y SOL; y como complemento de la cartera | Solo el motor A (ráfaga de momentum) funciona fuera de BTC (+0,67R, t 3,2) y mejora el Sharpe y la caída de la cartera en las dos mitades: candidato a bloque nuevo en simulado. B, C y D: sobreajustados. |
| 41 Mapas de liquidaciones | Mapa estimado con interés abierto y apalancamientos típicos (como Coinglass/Hyblock): desequilibrio e "imán" | No predice la dirección; el imán existió en 2020–23 (+3 pts) y casi desapareció desde 2023 (+0,9 pts). Rechazado. |
| 42 Ampliar lo que funciona | Motor A en 20 altcoins, su espejo bajista, filtro anticapitulación para B | Los tres rechazados: el motor A solo funciona en BTC/ETH/SOL; el corto espejo no tiene ventaja; el filtro de B mejora un periodo y empeora otro. |
| 43 Pensar como gestor | Paridad de riesgo, volatilidad objetivo, momentum de estrategias; piramidación y filtro de euforia en D; D en altcoins | Cartera: nada supera a pesos iguales. **D mejora con piramidación + filtro de euforia** (Sharpe 1,04→1,19 y 0,49→0,60; caída 19,8→12,7 % y 27,5→24,5 %): activado en el bot. |
| 44 Mejoras del bloque B | Filtro de cortos saturados, piramidación, stop a cero, salida por tiempo | Las cuatro rechazadas. La piramidación parecía mejorar, pero era un efecto de suponer añadidos al precio exacto; con ejecución realista empeora. |
| 64 Ideas de un bot público + Polymarket clima | Corto tras pump con objetivo 0,5 % (la regla del bot); comprar el 'No' en mercados de temperatura | **Rechazadas.** El corto tras pump acierta 89–95 % y pierde (−0,17 % a −0,85 %); en Polymarket clima la ventaja aparente sale de tramos sin liquidez (≈ 100 $) y en los líquidos pierde (−9 %). |
| 63 Pulir el doble techo (L) | 3 salidas alternativas y 9 variables de entrada; búsqueda en el top 30, validación en los puestos 31–100 | Salida actual (objetivo = altura) se mantiene. **Activado: solo en tendencia bajista** (cierre ≥ 2,9 % bajo la EMA200 de 4 h): mejora en los dos periodos también en monedas nuevas. El 'menos volumen en el 2.º techo' no se confirma. |
| 62 Backtest conjunto A–M | 10.000 $ desde marzo de 2020 con todos los bloques en su versión actual | Cartera actual: 59.292 $ (30,6 % anual, caída 17,9 %); todo junto: 81.231 $ (36,9 %, caída 17,2 %); BTC: 90.799 $ con caída del 77 %. Optimista (mejoras elegidas con estos datos) y muy dependiente de B. |
| 61 Stop de emergencia en I | −2 %, −3 % y −5 % desde la entrada | **Rechazados:** empeoran el Sharpe en los dos periodos. I tuvo caídas de hasta el 49 % sin stop: si pasara a la cartera, se controlaría con el tamaño. |
| 60 Rasgos de las pérdidas de D | 7 variables; búsqueda en BTC/ETH, validación en el resto del top 30 | **No cambia D:** no comprar tras un mes muy alcista mejora 2023–26 y las otras monedas, pero empeora 2020–23 (Sharpe 1,23 → 1,11). |
| 59 Rasgos de las pérdidas de G | 8 variables; búsqueda en BTC/ETH/SOL, validación en el resto del top 30 | **No cambia G:** no comprar con volatilidad alta mejora el resultado por operación (también en monedas nuevas) pero quita 24–49 % de las operaciones y baja el beneficio total. |
| — Bloque en seguimiento M | Copia de B con el filtro de funding de la L58 | Añadido **solo en seguimiento**, en paralelo con B. |
| 58 Rasgos de las pérdidas de B | 8 variables; búsqueda en el top 30, validación en los puestos 31–100 y en la cartera | **No cambia B por poco:** no abrir cortos con funding ya bajo mejora en monedas nuevas y el Sharpe (0,97→1,38 en 2023–26), pero sube la caída de 2020–22 (29,2 % → 32,7 %). |
| 57 Rasgos de las pérdidas de J | 10 variables al entrar; búsqueda en el top 30, validación en los puestos 31–100 | **J no opera monedas tranquilas (ATR ≤ 7,5 % diario)**: en datos nuevos pasa de −0,07 %/−0,04 % a +0,01 %/+0,25 % por operación. Activado; J sigue siendo marginal. |
| 56 Take profit en B | Take profit en +1R, +2R, +3R, mitad en +2R; o apretar el stop a 2,5 ATR tras +2R | **Take profits fijos rechazados** (cortan las operaciones grandes: el 0,6 % que acaba en ≥ +5R aporta un tercio del beneficio). **Apretar el stop tras +2R: aprobado y activado** (Sharpe 1,56→1,68 y 0,82→0,97; mejor en 6 de 7 años). |
| — Bloque en seguimiento L | Doble techo en corto, top 100 | Añadido **solo en seguimiento** para medirlo con datos nuevos (J se mantiene también). |
| 55 Réplicas en monedas nunca usadas (puestos 31–100) + momentum intradía | Capitulación con volumen spot, bloque J, doble techo; primera hora → última hora en BTC/ETH | **J no se replica (≈ 0); el doble techo sí repite el signo** (+1,4 % y +1,1 %, t 1,5; junto con la L52, z ≈ 2,3); capitulación y momentum intradía rechazados. |
| 54 Stop del bloque J | Siguiente redondo (actual) frente a 2 ATR, 3 ATR, extremo de la ruptura + 1 ATR y sin stop | **2 ATR adoptado en J** (+0,19 % y +0,16 % por operación frente a +0,06 % y −0,05 %; acierto 71 %). J sigue sin ser claramente rentable y continúa en seguimiento. |
| 53 Patrones chartistas como filtro | Salida o no entrada de D tras doble techo/HCH; B sin cortos tras figura alcista o con más riesgo tras figura bajista; G sin compras tras figura bajista | D y B: rechazados. **G sin compras tras un doble techo o HCH reciente: aprobado y activado** (+0,71→+0,74R y +0,83→+0,89R, quita ~5 % de las operaciones con el mismo beneficio total). |
| 52 Patrones chartistas | HCH, HCH invertido, doble techo/suelo, triángulos ascendente/descendente/simétrico detectados por ordenador (cripto 2020–26; oro y 10 divisas 2012–26) | **Rechazados los siete.** El doble techo es el más cercano (+0,07R y +0,05R, mejor que el placebo, t 1,8); las figuras alcistas pierden. |
| 51 Barridos de liquidez en el oro | Rango de Asia barrido en Londres, rango de Londres barrido en Nueva York, máximo/mínimo del día anterior (XAUUSD 1 min, 2012–2026) | **Rechazados.** Ventaja bruta ≈ 0 (0,000 % a +0,011 %); con costes pierden. El placebo con horarios desplazados da lo mismo. |
| 50 Ideas de Gemini (3.ª tanda) | Fin de semana en PAXG, fuga de TVL real (DefiLlama), líderes congestionados, ruptura liderada por spot (2 aplazadas) | **Rechazadas las cuatro.** La fuga de TVL gana en los dos periodos y supera al placebo, pero con t 1,1; la ruptura liderada por spot va al revés (rebota). |
| 49 Ideas de Gemini (2.ª tanda) | Stop por funding pagado y tamaño por interés abierto en B; funding de Hyperliquid frente a Binance; resaca tras funding extremo (4 ideas más descartadas o aplazadas) | **Rechazadas las cuatro.** El stop por funding reduce la caída de B en 2023–26 pero empeora un poco 2020–22. |
| 48 Ideas de Gemini (1.ª tanda) | Bombas coreanas en Upbit, estrés de crédito en EE. UU., monedas moribundas fuera del top 50, prima de lotería largo-corto (3 ideas más descartadas sin probar) | **Rechazadas las cuatro.** Ninguna gana en los dos periodos ni supera a su placebo. |
| — Bloques en seguimiento I, J, K | Prima de Coinbase 4 h (L47), ruptura falsa de redondos (L46), arbitraje de tokenizadas (L37) | Añadidos al bot **solo en seguimiento** (simulados, fuera del capital) para medirlos hacia adelante con datos nuevos. |
| 47 Indicadores de flujo de dinero | Prima de Coinbase (diaria y 4 h), prima kimchi y emisión de stablecoins como señal de largo/corto en BTC | **Rechazados.** Solo la prima de Coinbase a 4 h se acerca (Sharpe 0,52 y 0,82, t 2,13), sin llegar al listón. |
| 46 Ruptura de números redondos (idea de foro) | Tras defender un nivel redondo 3 días, operar la ruptura del cierre diario; 4 variantes contra un placebo de niveles no redondos | **Rechazada.** Seguir la ruptura de un redondo pierde (−0,6 a −0,9 % por operación) y sale peor que con niveles cualquiera: los redondos se rompen en falso más a menudo. |
| 45 Régimen, control de caídas y euforia en G | Asignación según BTC sobre/bajo su media de 200 días; reducir exposición tras −5 %; filtro de euforia en G | Régimen y control de caídas rechazados (los pesos iguales siguen siendo lo mejor). **Filtro de euforia en G aprobado** (+0,68→+0,78R y +0,73→+0,78R): activado. |
| 31 Mejoras de la cartera | Hold inteligente como quinto bloque; filtro de temporada de altcoins para B | Ninguna mejora: el hold es redundante con D y el filtro llega tarde. |

**Conclusión de la segunda ampliación:** la cartera actual (A, E, B, D + F en pequeño) sigue siendo la mejor combinación encontrada.
Lo que sobrevive en cripto para un particular con comisiones VIP0 son las **primas por riesgo o por restricciones** (carry, carry inverso
con préstamo, debilidad estructural de altcoins, tendencia, mercados sin cobertura en fin de semana). Las ineficiencias de corto plazo
y entre mercados cubribles existen, pero son más pequeñas que los costes.

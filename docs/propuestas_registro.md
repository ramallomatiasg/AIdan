# Registro de propuestas de mejora — AIdan

**Por qué existe (9 Oct 2026, pedido del user):** la rutina semanal venía cerrando con "nada pasa el gate"
y eso NO es un resultado completo. El user pidió todo el empeño en proponer: cambios sobre lo
implementado, combinaciones, o propuestas nuevas (como se hizo con el Setup 1 de T1). Y dijo, con
razón, que tampoco confía ciegamente en mis pruebas. Este archivo es la cola: **cada semana entra
al menos una propuesta nueva y se EJECUTA la primera de la cola** (criterio declarado antes → tool
read-only → resultado acá). Si no pasa, la siguiente. La cola nunca queda vacía.

Reglas: nada se aplica a producción desde acá (sigue el OK del user + shadow). Antes de agregar
una idea, `grep` en `docs/historial_notas.md` y `docs/research_mercado_2026-08-19.md` §11.

## Cola (orden de ejecución)

| # | Propuesta | Tipo | Por qué puede funcionar | Costo | Estado |
|---|---|---|---|---|---|
| P0 | **Control POSITIVO del arnés.** Inyectar un edge conocido (look-ahead de 1 vela, o señal = signo del retorno futuro) en `backtest_fase2.py` y `backtest_fase4_planes.py` y exigir que reporten PASA con CI claro. | Validación de mis pruebas | Todos los backtests (Fases 2-6) dieron NO PASA. Un arnés que solo sabe decir "no" no está verificado. Si no detecta un edge sintético, **todos los NO PASA anteriores quedan en duda** y se re-miden. | ~medio día | ✅ **HECHO 9-oct: el arnés SÍ detecta edge** (ver abajo) |
| P1 | **Misma lógica, otro instrumento: XAUUSD, USTEC, DE40, US30 en M15/H1.** Correr el detector de `structure` (arnés Fase 2, `--symbols`) y los planes de Fase 4 sobre oro e índices. | Cambio de instrumento | Screen del 9-oct (abajo): en EURUSD el costo de un trade es **~15% del rango mediano de una vela M15**; en oro 1,5%, USTEC 2,3%, DE40 1,5%. El research dijo que lo que falla es el supuesto "scalping intradía con esta fricción" — esta es la salida más barata: 6-10x menos fricción por el mismo movimiento relativo. Nunca medido acá (0 menciones de XAU/oro en docs). | 1 día (cache de velas nuevo) | ❌ **NO PASA 10-oct** (`structure`): peor que el azar también en oro/índices (ver abajo). Cerrado para `structure`; la parte "planes de Fase 4" pasa a P9 |
| P2 | **Trend following clásico H4/D1: canal Donchian 20/55 con stop ATR y trailing (turtle)**, 20 pares + oro + índices, con swap. | Nueva lógica | H4 solo se probó con el detector de structure (refutado); Donchian nunca. Horizonte largo = costo chico frente al movimiento (c/ATR D1 ≈ 1%). Choca con lote mínimo como D1, pero primero saber si hay edge. | 1 día | ❌ **NO PASA 16-oct**: −0,23R/trade, PEOR que el azar (ver abajo). Cerrado turtle D1/H4 en FX |
| P3 | **Rango asiático → ruptura de Londres** (orden en los extremos del rango 00-07 UTC, SL al otro lado, TP 1-2× rango). | Nueva lógica | Rankeada en el research del 19-ago, nunca medida acá. Es confluencia + sesión, las dos cosas que sobrevivieron en el estudio de falsificación. | medio día | ❌ **NO PASA 17-oct**: −0,031R/trade, 4/20 pares; le gana al azar pero no al costo (ver abajo). Cerrado |
| P4 | **Lead-lag de la cesta USD:** cuando GBPUSD/AUDUSD/NZDUSD ya se movieron X·ATR en M5 y EURUSD no, operar el "catch-up". | Nueva lógica | El cache `.cache_fase2/M5_500000` tiene 26 pares alineados. Nunca medido. | 1 día | ❌ **NO PASA 22-oct**: bruto +0,13p contra 0,80p de costo, 0/4 objetivos (ver abajo). Cerrado |
| P5 | **Compresión → expansión en D1: inside bar / NR7 breakout** con stop en el otro extremo. | Nueva lógica | Nunca medido. Barato con las velas D1 que ya hay. | medio día | ❌ **NO PASA 22-oct**: −0,10R, no mejor que el azar, 2/20 pares (ver abajo). Cerrado |
| P6 | **Volumen de ticks como filtro de la ruptura** (spike de `tick_volume` vs mediana 20 barras). | Cambio sobre lo implementado | Backlog #4 desde mayo, nunca medido. Se mide como celda del arnés Fase 2, no en vivo. | medio día | en cola, **baja prioridad** (22-oct): filtra `structure`, que es peor que el azar en todo instrumento (Fase 2, P1); un filtro solo puede recortar, no crear información. ❌ **NO PASA 23-oct**: −0,82p; elige mejor que el azar pero sigue en pérdida |
| P7 | **T1: pedirle su diario REAL de operaciones** (fecha, par, entrada, SL, TP, resultado) + Setup 2. | Método externo | Si T1 es rentable, sus trades reales son la verdad contra la que comparar la traducción, mejor que el audit visual. Pendiente de su respuesta al artifact. | 0 (depende de él) | esperando a T1 |
| P8 | **Combinar lo implementado: calendar play + canal rápido de news (v3.65.0)** = operar el dato con número a T+15-60 s, dirección por sorpresa, TP en la excursión mediana a +3 min medida por el shadow. | Combinación | Solo tiene sentido si el shadow de calendar play junta n≥25 (hoy 1 fila, por horario). | 0 hasta tener data | bloqueada por muestra |
| P9 | **A1 (reversión a 2σ, Fase 3b) en oro e índices**, con el mismo arnés en pseudo-pips de P1 (`.cache_p1/M15`). | Misma lógica, otro instrumento + combinar lo medido | A1 fue la ÚNICA señal que le ganó al azar (~+0,5p bruto sobre el control) y murió por costo (0,9p+spread en FX). En oro/índices el costo medido en P1 es **0,20-0,28 pseudo-pips** ⇒ el mismo +0,5 sobre el azar podría quedar neto positivo. A diferencia de `structure`, acá hay información probada; falta saber si sobrevive a otro instrumento. | medio día (cache ya bajado) | ❌ **NO PASA 22-oct** (4/5: CI cruza cero; el neto es la deriva alcista de los índices), ver abajo. Cerrado A1 en oro/índices |
| P10 | **Fade del canal Donchian D1 (reversión de mediano plazo), probado SOLO en los 6 pares reservados.** Corto cuando el cierre rompe el máximo de 20 días, largo al revés; misma ejecución/stop/salida que P2 invertidas. | Hipótesis nacida de un NO PASA, test fuera de muestra | P2 dio que entrar con la ruptura de 20 días es **peor que el azar** (−0,23R vs control −0,14R, 16/20 pares negativos, las 2 mitades) con costo de solo 0,016R ⇒ el bruto negativo es información, no fricción. Distinto de lo refutado: fade-chop y L1 eran intradía (M5) con costo ~15% del rango; acá el costo es ~1% del movimiento. Como la idea sale de mirar los 20 pares, **se declara antes y se mide únicamente en los 6 reservados** (nunca mirados) ⇒ out-of-sample limpio. | medio día (tool de P2 + flag) | ❌ **NO PASA 22-oct** (4/5: CI cruza cero), ver abajo. Cerrado Donchian D1 en FX en cualquier dirección |
| P11 | **Carry con filtro de tendencia (D1/semanal):** mantener el lado del par que COBRA swap solo cuando la tendencia D1/60d va en la misma dirección; rebalanceo semanal, 20 pares. | Paper (Menkhoff et al. 2012; Lustig-Verdelhan) | Es la única familia de FX con premio documentado que NO es de precio intradía: el retorno viene del diferencial de tasas, no de adivinar la dirección, y el horizonte largo deja el costo en ~1% del movimiento. Nunca medido acá (0 menciones de carry en docs). **Límite de data a resolver ANTES de declarar:** el `spec.json` del cache trae el swap ACTUAL, no el histórico ⇒ usarlo para 2020-26 sería look-ahead (en 2020-21 las tasas estaban en ~0). Hace falta una tabla mensual de tasas de política (Fed/BCE/BoE/BoJ/RBA/RBNZ/BoC/SNB, pública) para reconstruir el swap mes a mes. | 1 día (tabla de tasas + tool) | ❌ **NO PASA 23-oct**: +0,004%/semana (cero); la tendencia le resta al carry. Ver abajo |
| P12 | **Drift pre-FOMC (Lucca & Moench 2015) en índices:** largo US500/USTEC/DE40 desde el cierre del día anterior al anuncio hasta 14:00 ET del día del FOMC (antes del dato); descriptivo en USD (EURUSD). | Paper + otro instrumento | Es el único efecto de calendario documentado que ocurre ANTES del dato (no hay que reaccionar rápido, que es donde news perdió) y vive en índices, donde el costo medido en P1 es 0,2-0,3 pp. Nunca medido acá (0 menciones de FOMC/Lucca en docs). **Ojo:** la literatura posterior (2016+) reporta que el efecto se debilitó tras publicarse ⇒ prior bajo, y con ~8 reuniones/año hay ~50 eventos en 2020-26 ⇒ el gate tiene que ser por evento, no por vela. Necesita la tabla de fechas FOMC (pública) y `.cache_p1/M15`. | medio día | ❌ **NO PASA 23-oct** (4/5: no le gana a la misma ventana en días normales), ver abajo |
| P13 | **A1 como OPCIÓN BINARIA** (acierto de dirección a 15 min, sin importar el tamaño). | Otro producto (pedido del user: "¿otro broker, tipo IQ Option?") | En binaria el pago no depende del tamaño del movimiento ⇒ una señal que acierta seguido por poco (A1) es la que mejor encaja. | medio día | ⚠️ **PASA el criterio 23-oct pero es ARTEFACTO**: el diagnóstico adversarial lo reduce a ~52,1-52,6% en horario líquido (empate con payout 90%). Ver abajo. **Shadow en vivo P13b armado 23-oct** (Deriv, desde el 26-oct) |
| P14 | **Carry SOLO (sin tendencia), solo en los 6 reservados.** | Hipótesis nacida de P11, fuera de muestra | En P11 el carry solo dio +0,037%/semana y la tendencia restaba. | 1 h | ❌ **NO PASA 23-oct**: +0,001%/semana; el swap gana y el precio se lo come |
| P15 | **Carry de funding en cripto (delta-neutral): comprar spot y vender el perpetuo** cuando el funding promedio de 7 días supera un umbral; BTC/ETH/SOL. | Otro mercado, premio estructural | Los apalancados en largo PAGAN funding a los cortos: la ganancia no depende de adivinar el precio (como el carry de FX, pero el premio cripto es mucho mayor). Data pública y gratis (historial de funding de Binance/Bybit/Hyperliquid), testnets para el shadow. Riesgos: funding negativo en mercados bajistas, riesgo de exchange, liquidación de la pata corta. | 1 día (bajar historial + tool) | ✅ **PASA 23-oct (primera de la línea), también fuera de muestra**: +4,8%/año sobre el capital (reservados +5,8%), pero 2025-26 casi cero. Ver abajo |
| P16 | **Prima de volatilidad (vender volatilidad) con filtro de contango del VIX**: estar corto de volatilidad (proxy: ETF SVXY) solo cuando VIX < VIX3M. | Otro mercado, premio estructural | La volatilidad implícita suele estar por encima de la realizada: quien vende el "seguro" cobra un premio documentado. Data diaria gratis (VIX, VIX3M, SVXY). Riesgo de cola (feb-2018, mar-2020): el filtro de contango es lo que se mide. Paper trading en Alpaca o IBKR. | medio día | ❌ **NO PASA 23-oct**: CAGR +28,6% pero caída máx 55% y Sharpe 0,80, peores que comprar SPY (34%, 0,95). Ver abajo |
| P17 | **Deriva post-resultados (PEAD) en acciones de EE.UU.**: comprar tras una sorpresa positiva de ganancias, mantener ~20-60 días. | Otro mercado, anomalía documentada | arXiv 2512.00280 (2025): ~0,43%/mes de alfa, solo en sorpresas positivas. Comisión cero en brokers como Alpaca (con API de paper trading). Falta una fuente gratis de fechas y sorpresas de resultados. | 1-2 días | ❌ **NO PASA 24-oct**: +0,48%/20 días sobre SPY, pero el control (mismas acciones, día al azar) da +0,38% con p95 +0,61%, y la cola NEGATIVA sube igual (+0,47%) ⇒ es la deriva de las ganadoras de hoy, no la sorpresa. Ver abajo |
| P18 | **Sesgo favorito-longshot en mercados de predicción (Polymarket/Kalshi)**: comprar el resultado favorito (precio ≥ 0,90) cerca del cierre. | Otro mercado, sesgo conductual | En apuestas está documentado que los longshots se sobrepagan; en Polymarket sin verificar. Data pública de mercados resueltos. Descartado del mismo rubro: el arbitraje de latencia en los mercados cripto de 15 min (lo cerraron con fees dinámicos en 2026) y el market making (selección adversa; el market maker interno de Kalshi no es rentable). | 1 día | ❌ **NO PASA 28-oct** (Kalshi, no Polymarket: DNS): n=664 eventos, −13,99%/apuesta neto, CI [−17,4, −11,1]; el favorito acierta 86% contra 93% del precio ⇒ en Kalshi el sesgo va al REVÉS. Ver abajo |
| P19 | **Shadow en papel del carry de funding (P15)**: cada 8 h, con el funding y los precios públicos de Binance en vivo, registrar qué haría la regla congelada de P15 (entrar/salir, funding cobrado, costo) en una base propia; sin órdenes. | Siguiente paso de lo único que pasó | P15 es la única idea de la línea que pasó, también fuera de muestra, pero 2025-26 rindió casi cero. Antes de cualquier plata hay que ver si el premio sigue vivo HOY y si la ejecución (base spot-perpetuo al entrar) se parece a la del backtest. Mismo esquema que el shadow P13b (proceso propio + tarea). | medio día | 🧪 **SHADOW ARMADO 27-oct** (`tools/shadow_funding.py`, criterio `docs/p19_shadow_funding_criterio.md`): lectura a 90 días (~25-ene), decisión a 180 (~25-abr). **+ libro Hyperliquid desde el 4-nov** (enmienda 1 = P21-A, OK del user): lectura ~2-feb, decisión ~3-may. Ver abajo |
| P20 | **Cash-and-carry con futuros TRIMESTRALES de cripto** (comprar spot + vender el futuro con vencimiento de Binance, BTC/ETH, mantener hasta el vencimiento) cuando la base anualizada supera la tasa libre + costo. | Misma lógica que P15, otro instrumento | Mismo premio que P15 (lo pagan los apalancados en largo) pero **se fija al entrar**: la base pactada no cambia con el régimen día a día, que es justo lo que hizo caer a P15 en 2025-26. Al vencimiento converge al spot ⇒ el resultado se conoce al entrar salvo costos. Data pública (velas de los contratos de entrega de Binance, `dapi`/`fapi` con vencimiento). Nunca medido acá. | 1 día | ❌ **NO PASA 30-oct**: +2,81%/año sobre el capital contra tasa libre 3,40%; 2025 +2,8% y 2026 +0,4%, también debajo ⇒ no arregla lo que hizo caer a P15. Ver abajo. Cerrado |
| P21 | **Carry de funding (P15) en Hyperliquid y en el diferencial entre exchanges** (mismo motor y reglas congeladas de P15; variante: cobrar el funding del exchange que más paga y cubrir en el que menos). | Misma lógica, otro instrumento/venue | P15 es lo único que pasó, y cayó en 2025-26 en Binance. Hyperliquid liquida funding cada HORA y suele pagar más que Binance (otro público, más apalancado); el diferencial entre exchanges es un premio distinto del nivel. API pública (`api.hyperliquid.xyz`, resuelve desde esta red) con historial de funding. Nunca medido acá (P15 solo usó Binance). | medio día | ✅ **A PASA 31-oct, también fuera de muestra** (+6,2%/año sobre el capital vs tasa libre 4,6%, ~2,5× Binance en el mismo período); **B (diferencial) NO PASA** (+3,3%). Pero 2025-26 vuelve a quedar debajo de la tasa libre. Ver abajo |
| P22 | **Loop de hipótesis con IA sobre datos que AIdan no mira** (posicionamiento COT, tasas, bonos, VIX, dólar, petróleo; 7 monedas, 1999 →): la IA (Groq) propone con lista cerrada, el arnés prueba descubrimiento 1999-2014 → reserva 2015 → shadow hacia adelante, y TODO lo probado vuelve como memoria. Familias cerradas tras 3 fallos, espejos y duplicados rechazados. | Pedido del user (28-oct): que AIdan aprenda de todo y se pula solo | Aprende de 25 años de datos y no de 7 trades/día; mira más que precio. | 1 día | 🧪 **ARMADO 28-oct**: 4 vueltas, 31 hipótesis, 0 pasan el descubrimiento (ver abajo) |
| P21 | **¿Un broker más barato salva algo?** Fusion Zero (USD 4,50 ida y vuelta) contra IC (USD 7), sobre todo lo ya medido. | Pedido del user (28-oct) | Si el problema fuera el costo, bajar 1/3 la comisión daría vuelta lo que estaba cerca. | medio día | ❌ **NO PASA 28-oct**: ver abajo |
| P23 | **A1 en EUR/USD con entrada LÍMITE (maker)**: poner la orden en la banda de 2σ en vez de entrar a mercado, con Fusion. | Cambio de ejecución sobre lo único con información | Con Fusion A1 en EUR/USD queda en +0,08 pips (cero). Entrar con límite ahorra el spread y entra en mejor precio, pero sufre selección adversa (solo se llena cuando el precio sigue en contra): hay que medirlo con velas de 1 minuto o ticks, no con M15. | 1 día | ❌ **NO PASA 3-nov**: −0,43p por operación llenada; el límite se llena justo en las que salen mal (selección adversa: las no llenadas habrían dado +6,9p a mercado). Ver abajo. Cerrado A1 en EUR/USD por ejecución |
| P24 | **Prima nocturna en índices (overnight drift)**: largo US30/USTEC/DE40 del cierre de la sesión de contado a la apertura siguiente, neto de spread y del swap REAL de MT5; descriptivo: el tramo intradía (apertura → cierre). | Paper + otro instrumento | Lou, Polk & Skouras (2019) y Cliff, Cooper & Gulen (2008): en EE.UU. casi todo el retorno de las acciones se gana de noche y el intradía rinde ~0. No adivina dirección intradía (lo refutado acá) y vive en índices, donde el costo medido en P1 es 0,2-0,3 pp. El riesgo es el swap del CFD (se cobra justo por la noche que se mantiene). Data ya bajada (`.cache_p1/M15`). Nunca medido acá. | medio día | ❌ **NO PASA 5-nov**: bruto +0,03 a +0,06%/noche, pero el swap del CFD (~0,027%/noche) se lo come y la ventana no le gana a cualquier otra de la misma duración (deriva alcista). Ver abajo. Cerrado |
| P25 | **Cambio de mes en índices (turn-of-the-month)**: largo US500/US30/USTEC/DE40 del cierre del último día hábil del mes al cierre del 3er día hábil del mes siguiente, neto de spread y swap REAL de MT5; control = misma ventana de 4 días en fechas al azar del mismo año. | Paper + otro instrumento | Ariel (1987), Lakonishok-Smidt (1988), McConnell-Xu (2008): en EE.UU. casi todo el retorno mensual de las acciones se concentra en esa ventana (flujos de sueldos y fondos). Distinto de Fase 5 (rebalanceo de FX fin de mes) y de P12 (pre-FOMC). No adivina dirección intradía y vive en índices (costo 0,2-0,3 pp). Prior medio: efecto publicado hace décadas, puede estar arbitrado. ~80 meses en 2020-26 ⇒ gate por evento. | medio día | ❌ **NO PASA 6-nov** (3/5): la ventana sube +0,38% en bruto contra ~0 del control, pero con 76 meses es ruido (CI cruza cero, no supera el p95) y el swap le saca 0,15. Ver abajo. Cerrado |
| P26 | **Valor en FX (PPP): mensual, largo las monedas más baratas y corto las más caras** según el tipo de cambio REAL (con IPC) contra su promedio de 5 años; G10 contra USD, 1999 →, descubrimiento 1999-2014 / reserva 2015 →. | Paper | Asness-Moskowitz-Pedersen (2013, "Value and Momentum Everywhere") y Menkhoff et al. (2017, "Currency Value"): el valor es el tercer premio clásico del FX junto a carry y momentum, y es el único de los tres que este proyecto nunca midió (carry: P11/P14; momentum: Fase 4 E4 y el loop P22). Horizonte de meses ⇒ el costo es despreciable; no adivina dirección intradía. Data gratis: tipos de cambio e IPC mensuales de FRED, que `hyp_data.py` ya baja. Se puede sumar como feature `value_5y_z` al catálogo de P22 en vez de tool aparte. | medio día | ❌ **NO PASA 7-nov** (2/5): −0,58%/año neto, peor que ordenar al azar (p50 −0,02%/mes, p95 +0,18); solo precio ~0. Ver abajo. Cerrado |
| P27 | **Juez LLM con contexto completo sobre cada señal de AIdan** (TAKE/VETO viendo velas D1→M5, niveles y ATR, sin fechas ni etiquetas de AIdan), probado sobre los 300 trades reales más recientes; `gpt-oss:20b` local. | Pedido del user (4-nov): que la IA decida razonando como juez | La 1ra prueba (shadow trader) no fue justa: veía 10 datos de M5 y repetía las etiquetas de tendencia de AIdan (100% de sus razones). Juzgar señales con contexto es otra pregunta. Placebo con velas de otro trade. | 1 día + ~15 h de cómputo | ❌ **P27 NO PASA 4-nov**: TAKE −$0,58 vs VETO −$0,42 por trade (no separa) y el placebo separa igual o mejor. **P27b (calendario) y P27c (memoria) tampoco pasan** ⇒ P28 no se arma. Ver abajo |
| P28 | **LLM operador:** con el mismo contexto de P27 (velas D1→M5, calendario, memoria) el LLM GENERA el plan completo (dirección, entrada, SL, TP y tamaño dentro de límites fijos en código: riesgo máx por trade, pérdida diaria, kill switch, posiciones), primero sobre trades pasados y en papel, con criterio declarado y placebo. | Pedido del user (4-nov): que el LLM decida cómo operar y cuánto | Juzgar una operación armada es más fácil que armarla: solo tiene sentido si P27/P27b/P27c separan. | 1 día | ❌ **No se arma** (4-nov): P27, P27b y P27c no pasaron |
| P29 | **Screen de información:** antes de armar estrategias, medir qué dato anticipa el retorno (IC fuera de muestra, placebo, costo real) sobre FX 20 años, índices/oro 2020-26 y cripto. | Pedido del user (4-nov): "estamos atacando el problema que no es" | Ver `docs/fuentes_de_ventaja_2026-11-04.md`. | 1 día | ✅ **HECHO 4-nov**: 1 de 138 celdas de dirección pasa (DE40 hora del día, 4 h); la volatilidad es predecible en 30 de 33. Ver abajo |
| P30 | **Estacionalidad horaria en índices europeos, fuera de muestra:** misma medición de P29 F1 en STOXX50, FR40 y UK100 M15 (nunca mirados) + el mapa de horas de DE40 aplicado tal cual a STOXX50. | Lo único que pasó P29 | Si es un flujo real (apertura/cierre europeos), tiene que aparecer en los otros índices de la misma sesión. Necesita bajar M15 de MT5 con AIdan cerrado (sábado). | medio día | ❌ **NO PASA 9-nov**: el mapa de horas de DE40 aplicado a STOXX50 y F40 en 2017-2020 (antes de cualquier dato de DE40) da neto −6,9 y −6,4 bps, sin información (IC debajo del placebo). El pase de P29 era el azar esperable de 138 celdas. Ver abajo. Cerrado |
| P31 | **Volatilidad esperada vs costo en los trades de AIdan:** en los 300 trades reales, ¿el movimiento esperado al entrar (R1, la única info confiable del gráfico) dividido el costo separa ganadoras de perdedoras? | P29: la vol es predecible (IC 0,15-0,44) y AIdan opera con pisos fijos en pips | No da dirección; puede evitar operar cuando el movimiento no cubre el costo (generaliza el piso de ATR de m15, que sí funcionó). | medio día | ❌ **NO PASA 4-nov** (3/5): va en la dirección esperada en las dos mitades pero no es significativo, y lo que queda sigue perdiendo. Ver abajo |
| P32 | **Vencimiento trimestral (triple witching) en índices:** largo/corto US30/USTEC/DE40 en la semana del 3er viernes de mar/jun/sep/dic contra la semana siguiente (la literatura dice: deriva a favor antes del vencimiento por cobertura de opciones y reversión después); control = semanas normales del mismo año. | Flujo forzado (escalera B) | Los dealers de opciones tienen que deshacer coberturas en fecha fija; es un flujo que no depende del gráfico. Distinto de P12 (FOMC), P25 (cambio de mes) y Fase 5 (fin de mes FX). Prior bajo-medio: ~25 vencimientos en 2020-26 ⇒ gate por evento, poca potencia; si n no alcanza para el criterio, decirlo y no forzarlo. Data ya bajada (`.cache_p1/M15`). | medio día | ❌ **NO PASA 10-nov**: −0,15%/evento en US30+USTEC (n=52), CI cruza cero, debajo del control; la semana siguiente sube en vez de revertir. Ver abajo. Cerrado |
| P33 | **Pre-feriado en índices de EE.UU. (Ariel 1990; Kim-Park 1994)**: largo US30/USTEC del cierre del contado del penúltimo día hábil antes de un feriado de la NYSE al cierre del último día hábil antes del feriado (1 día), neto de spread y swap real; control = mismo día de la semana al azar del mismo año. | Flujo de calendario (escalera B) | Es la otra anomalía de calendario clásica, distinta del cambio de mes (P25) y de la noche (P24). Dura 1 día ⇒ paga 1 sola noche de swap, que fue lo que mató a P24 y le restó a P25. ~9 feriados/año ⇒ ~55 eventos 2020-26: n chico, gate por evento. Prior bajo-medio (publicado hace décadas). Data ya bajada (`.cache_p1/M15`), arnés de P25. | 2 h | ❌ **NO PASA 11-nov**: por feriado +0,10% neto pero CI [−0,07, +0,28] cruza cero y no supera al control (un día cualquiera del mismo año); US30 ≈ 0. Ver abajo. Cerrado |
| P34 | **Efecto Gotobi en USD/JPY (fixing de Tokio):** largo USDJPY de 00:00 a 00:55 UTC (antes del fixing de las 9:55 de Tokio) los días gotobi (día del mes múltiplo de 5, o el hábil anterior si cae en finde) y descriptivo corto de 00:55 a 03:00; control = misma ventana en días no gotobi del mismo año. | Flujo forzado (escalera B) | Ito & Yamada (2017, *Puzzles in the Tokyo fixing*) y Bessho et al.: los importadores japoneses compran dólares en el fixing de los días de pago (5, 10, 15, 20, 25, fin de mes) y el USDJPY sube antes. Es un flujo de calendario que no mira el gráfico, en un par con spread ~0,1-0,3p, y nunca se midió acá (0 menciones de gotobi/Tokio en docs). Prior medio-bajo: publicado, puede estar arbitrado. ~70 días gotobi/año ⇒ ~450 eventos 2020-26, n suficiente. Data ya bajada (`.cache_fase2/M5_500000/USDJPY`). | medio día | ❌ **NO PASA 11-nov**: la ventana sube +0,85p bruto los días gotobi, pero sube lo mismo (+0,97p) cualquier otro día; neto −0,29p y negativo desde 2024. Ver abajo. Cerrado |
| P35 | **Demanda de cobertura al cierre de EE.UU. (Baltussen, Da, Lammers & Martens 2021, *JFE*):** si el índice va fuerte en el día (retorno desde el cierre anterior hasta 30 min antes del cierre del contado, en el quintil extremo del descubrimiento), seguir esa dirección en US30/USTEC durante los últimos 30 min; una operación por día, neto de spread; control = mismo tramo con el signo de un día al azar. | Flujo forzado (escalera B) | Los dealers cortos de gamma (opciones) y los ETF apalancados TIENEN que comprar al final de los días de suba y vender en los de baja, por mandato y a hora fija: es un flujo con mecanismo, no un patrón de gráfico. Una sola operación de 30 min por día, sin swap, en índices (costo ~0,4 bps). Ojo: queda en el borde de lo cerrado (E, intradía) ⇒ se acepta solo porque la regla es fija y viene del paper, sin parámetros propios; si no pasa no se buscan variantes. Data ya bajada (`.cache_p1/M15`). | medio día | ❌ **NO PASA 11-nov**: −3,9 bps por día en la reserva, CI [−6,3, −1,3] debajo de cero; el último tramo REVIERTE en vez de seguir al día (2020-26). Ver abajo. Cerrado |
| P36 | **Flujos diarios de los ETF de bitcoin al contado (EE.UU., desde ene-2024) → retorno de BTC del día siguiente:** si la entrada neta del día (dato público, publicado después del cierre de EE.UU.) está en el tercio alto del descubrimiento, largo BTC perpetuo de la apertura de Asia a 24 h; tercio bajo, corto; neto de comisión y funding real de Binance; placebo = flujos de otro día. | Flujo / información (escalera B-C) | Es plata que entra o sale por mandato de compra de acciones del ETF, y el dato llega con horas de demora respecto del precio: si el mercado no lo absorbió todo, el día siguiente lo muestra. No es patrón de gráfico y nunca se midió acá (0 menciones de ETF/flujos). Riesgo: ~470 días hábiles ⇒ n medio; el dato puede estar ya en el precio (los creadores de mercado compran durante el día). Falta confirmar una fuente gratis con el histórico diario por ETF (p.ej. farside) accesible desde esta red. | 1 día | ❌ **NO PASA 11-nov** (3/5): reserva +0,15%/día, CI [−0,09, +0,40] cruza cero, y el descubrimiento perdía (−0,16%); el flujo sigue al precio del mismo día (Spearman +0,41) y casi no anticipa el siguiente (+0,04). Ver abajo. Cerrado |
| P37 | **Emisión de stablecoins → retorno de BTC (Griffin & Shams 2020; Lyons & Viswanath-Natraj 2023):** si el cambio de 7 días de la oferta total de USDT+USDC (dato público diario, DefiLlama) está en el tercio alto del descubrimiento, largo BTC perpetuo 7 días; tercio bajo, afuera (descriptivo: corto); neto de comisión y funding real de Binance; placebo = la misma serie desplazada. | Flujo / información (escalera B-C) | Emitir stablecoins es plata nueva que entra al mercado cripto para comprar: es un flujo con mecanismo, se publica on-chain y no sale del gráfico. Nunca se midió acá (0 menciones de stablecoin/emisión). Riesgo: la emisión puede SEGUIR al precio en vez de anticiparlo (causalidad inversa) ⇒ el placebo desplazado y el control de momentum de BTC deciden. Semanas solapadas ⇒ n efectivo ~300 desde 2020: una observación por semana. Data gratis sin clave (DefiLlama + Binance público). | medio día | ❌ **NO PASA 11-nov**: con el umbral de 2020-22 solo 8 semanas en la reserva (n≥40 exigido) y la emisión sigue al precio (Spearman con la semana previa +0,24, con la siguiente +0,09). Ver abajo. Cerrado |
| P38 | **Reversión después del fixing de Tokio, fuera de muestra:** corto el cruce con yen de 00:55 a 03:00 UTC los días gotobi, en **EURJPY y AUDJPY** (nunca mirados), con control = misma ventana en días no gotobi y costo real. | Flujo forzado (escalera B), descriptivo pre-declarado de P34 | En P34 el tramo posterior al fixing (declarado como descriptivo antes de medir) dio +2,68p neto en USDJPY. Puede ser el rebote del flujo del fixing o una caída del dólar en esa hora todos los días: el control lo separa. Se prueba SOLO en pares no mirados para que no sea pescar en P34. Prior bajo. | 2 h | ❌ **NO PASA 12-nov** (5/6): neto +2,16p, CI [+0,48, +3,87], le gana al control, pero n=594 < 600 (AUDJPY solo tiene velas desde 2025). El efecto vive casi entero en el **fin de mes** (EURJPY +10,3p vs +1,0p el resto) ⇒ entra P44 solo en los JPY reservados. Ver abajo |
| P39 | **Prima de volatilidad en cripto (Deribit):** vender volatilidad a 30 días de BTC cuando el DVOL (volatilidad implícita pública de Deribit) supera a la realizada de los 30 días previos; medido como varianza implícita − realizada de los 30 días siguientes (proxy de un straddle/varianza vendida), neto de un costo de opciones conservador, con el riesgo de cola reportado (peor mes, caída máxima). | Premio por riesgo (escalera A) | Es el mismo seguro que se vende en P16, pero en cripto la implícita suele estar muy por encima de la realizada (los apalancados compran protección y calls). No adivina dirección. Data pública sin clave (`get_volatility_index_data`, BTC desde 2021) + precio de Binance. Automatizable en Deribit si pasa. Riesgo: colas (mar-2020 queda afuera del DVOL). | medio día | ⚠️ **PASA el criterio 12-nov (BTC 5/5 y ETH fuera de muestra 5/5)**: +6,4 puntos de vol por mes neto, pero casi todo en 2021-23; reserva +1,5 con CI que cruza cero y **2025-26 negativo** en los dos; el DVOL sobrestima lo que cobra un straddle real. No es un hallazgo todavía. **🧪 SHADOW P39b ARMADO 13-nov** (OK del user): `tools/shadow_vol_deribit.py`, tarea `aidan-shadow-vol`; diagnóstico ~13-dic, decisión ~13-nov-2027. Ver abajo ❌ **CERRADA 14-dic (OK del user)**: a los 30 días la brecha DVOL − IV bid da +3,1 a +3,8 en BTC y ETH en los 3 exchanges (umbral 1,5) ⇒ lo que se cobra al bid no deja premio; tarea borrada |
| P40 | **Tendencia semanal en cripto (time-series momentum):** cada lunes, largo el perpetuo de cada una de las 10 monedas del cache de P15 si su retorno de 4 semanas es positivo, afuera si no; neto de comisión y funding real; descubrimiento 2020-22 / reserva 2023-26 y monedas reservadas de P15 (ADA, LINK, LTC, AVAX) como fuera de muestra. | Premio por riesgo / flujos (escalera A-B) | En FX el TSMOM semanal murió por costo (Fase 4 E4); en cripto el movimiento semanal es 10-20 veces el costo y la literatura (Liu-Tsyvinski 2021) reporta momentum de series de tiempo. Data ya bajada (`.cache_p15`). Automatizable. Riesgo: es sobre todo exposición a la suba de cripto ⇒ el control es "siempre largo". | 2 h | ❌ **NO PASA 12-nov** (3/5): reserva +0,79%/semana con CI que cruza cero y Sharpe 0,99, apenas sobre siempre largo (0,88) y **debajo del placebo** (p95 1,10) ⇒ elegir semanas al azar con la misma exposición rinde igual. Baja la caída máxima (42% vs 90%) pero eso lo hace cualquier regla que esté afuera la mitad del tiempo. Ver abajo |
| P41 | **Funding extremo como señal contraria:** cuando el funding promedio de 3 días de BTC/ETH está en el decil alto del descubrimiento (largos apalancados apiñados), corto el perpetuo 7 días (cobra el funding); decil bajo, largo. Reserva 2023-26 y monedas reservadas de P15. | Información / flujo forzado (escalera B-C) | Si los apalancados están apiñados, las liquidaciones fuerzan ventas: es un flujo con mecanismo, distinto de cobrar el funding (P15), que es delta-neutral. Data ya bajada. Prior medio-bajo. | 2 h | ❌ **NO PASA 14-nov**: −1,34% por operación en la reserva (CI bajo cero); el corto con funding alto pierde (ver abajo). Cerrado |
| P42 | **Prima de Coinbase (demanda de EE.UU.) → BTC del día siguiente:** diferencia diaria entre el precio de BTC-USD en Coinbase y BTCUSDT en Binance (corregida por USDT/USD); tercio alto ⇒ largo 24 h, bajo ⇒ corto; neto de costo y funding; placebo desplazado. | Información (escalera C) | La prima mide compradores institucionales de EE.UU. que el precio de Binance todavía no tiene. API pública de Coinbase y Binance, sin clave. Riesgo: como P36, puede ser solo el reflejo del precio del mismo día ⇒ el placebo y la correlación con el día previo deciden. | medio día | ❌ **NO PASA 14-nov**: reserva +0,19%/día pero CI toca cero y el descubrimiento pierde (ver abajo). Cerrado |
| P43 | **Vencimiento mensual de opciones de Deribit (último viernes, 08:00 UTC):** retorno absoluto y dirección de BTC en las 48 h previas vs posteriores al vencimiento, contra los mismos tramos en viernes normales; si la volatilidad baja antes y sube después (cobertura de dealers), vender volatilidad antes / estar afuera. | Flujo forzado (escalera B) | Los dealers cubren gamma a hora fija; en índices el vencimiento (P32) no dio nada, pero en BTC el mercado de opciones pesa mucho más frente al contado. Velas 1 h públicas de Binance. Prior bajo. | 2 h | ❌ **NO PASA 14-nov**: la vol post/pre sube 7,5% más que un viernes normal, CI cruza cero (ver abajo). Cerrado |
| P44 | **Gotobi de FIN DE MES en el fixing de Tokio, solo en los JPY reservados:** corto CHFJPY y NZDJPY de 00:55 a 03:00 UTC el último día hábil del mes, comisión real + spread; control = misma ventana el resto de los días hábiles; costo pesimista +0,3p. | Flujo forzado (escalera B), fuera de muestra de P38 | En P38 el corto después del fixing le ganó claramente al control (+2,16p neto, CI sobre cero) pero casi todo venía del fin de mes (EURJPY +10,3p vs +1,0p). Como la idea sale de mirar EURJPY/AUDJPY/USDJPY, se mide **solo** en los 2 JPY reservados de Fase 4 (nunca abiertos). Automatizable (una orden por mes por par). Ojo: ~80 eventos por par en 6,7 años ⇒ el gate tiene que ser por evento y n mínimo realista; verificar ANTES el largo del cache (lo que falló en P38). | 2 h | ❌ **NO PASA 14-nov**: juntos +3,89p neto CI [+0,49, +7,14] y 5/6 criterios, pero NZDJPY −1,36p (falla "cada par > 0"). Ver abajo |
| P45 | **Carry de funding de Hyperliquid (P21-A) en las otras monedas líquidas de HL, reglas congeladas:** el mismo motor y umbrales de P21-A sobre las ~15 monedas con más volumen de HL que no estaban en P21 (lista fijada por volumen ANTES de mirar el funding). | Premio por riesgo (escalera A), robustez de lo único que pasó | P21-A pasó también fuera de muestra (+6,2%/año sobre el capital) pero con pocas monedas y 2025-26 debajo de la tasa libre. Si el premio es estructural tiene que aparecer en monedas nunca usadas; si no aparece, el pase era de 2-3 monedas. API pública de HL, sin clave. Automatizable (es lo que ya corre en papel en P19). | medio día | ✅ **PASA 16-nov** (+7,3%/año, CI [+5,5, +9,4], 14/15 monedas > 0) pero 2025-26 en +2,7-2,8%, debajo de la tasa libre, igual que P15/P21. Ver abajo |
| P46 | **Nowcast de inflación de la Fed de Cleveland contra el consenso, antes del CPI de EE.UU.:** si el nowcast del CPI m/m supera al consenso, largo USD (corto EURUSD) del cierre del día previo hasta 15 min ANTES del dato; al revés si queda debajo; control = misma ventana en días sin CPI. | Información que el precio no tiene (escalera C) | Knotek & Zaman (2017-2023): el nowcast de Cleveland le gana al consenso de analistas. No necesita velocidad (se posiciona antes, cerrando antes del dato: no repite el #969). Página pública. **Riesgo de datos a resolver antes de declarar:** historia del consenso (FF solo da la semana actual) y del nowcast tal como se veía cada día (vintage). Si no hay vintage gratis, se descarta. ~12 eventos/año ⇒ muestra chica. | 1 día | ❌ **NO PASA 16-nov**: −14,3p netos por operación (n=39); el nowcast acertó el signo de la sorpresa solo 9/25. Ver abajo |
| P47 | **Inclusión en el S&P 500 (flujo forzado de fondos índice):** largo la acción agregada desde el día después del ANUNCIO hasta el cierre previo a la inclusión efectiva; contra el S&P 500 y contra acciones del mismo sector y tamaño; 2015-2026 con fechas públicas (Wikipedia) y precios diarios gratuitos. | Flujo forzado (escalera B) | Los fondos índice TIENEN que comprar al cierre de la fecha efectiva; el precio sube entre anuncio y fecha. Greenwood & Sammon (2022) muestran que el efecto se achicó mucho ⇒ prior bajo, pero se mide la ventana anuncio→efectiva, que es la que todavía se cita. Automatizable con un broker de acciones de comisión cero (paper en Alpaca). | 1 día | en cola, **sin datos** (16-nov): no hay fuente gratis de fechas de ANUNCIO (Wikipedia solo trae la fecha efectiva). Se hace si aparece una |
| P48 | **Carry de funding de P15 con ETH en staking (stETH/wstETH en vez de ETH spot):** misma regla congelada de P15 en ETH, pero la pata larga es stETH ⇒ cobra funding + rendimiento de staking; se mide con el APR histórico de Lido (DefiLlama, público) y el descuento stETH/ETH (Curve) como riesgo, incluido jun-2022. | Premio por riesgo (escalera A), combinación sobre lo único que pasó | P15 cayó a casi cero en 2025-26 porque el funding bajó; el staking agrega ~3%/año que NO depende del funding. Riesgo declarado: el descuento de stETH en jun-2022 (−5%) puede comerse años de premio. Automatizable igual que P19. | medio día | ⚠️ **INVÁLIDA por datos 16-nov**: el cociente diario stETH/ETH de DefiLlama tiene ruido de ±10% (imposible); el NO PASA no vale. Reemplazada por P52 (WBETH de Binance) |
| P49 | **Desbloqueos grandes de tokens (oferta forzada):** corto el perpetuo de Binance desde 7 días antes hasta el día de un desbloqueo ≥ 1% de la oferta circulante; control = mismas monedas en ventanas sin desbloqueo; neto de costo y funding real; 2022 → con el calendario histórico de emisiones de DefiLlama. | Flujo forzado (escalera B) | Los receptores del desbloqueo (fondos, equipo) venden o se cubren antes; el mercado lo sabe por calendario pero el corto paga poco. Riesgo de datos: que DefiLlama no tenga la historia de emisiones gratis o con fechas tal como se conocían ⇒ si no, se descarta antes de declarar. | 1 día | ❌ **NO PASA 17-nov**: +0,86% por evento pero CI agrupado por semana [−1,5, +3,2] y la 1ra mitad negativa. Ver abajo |
| P50 | **Préstamo de stablecoins vs letras del Tesoro:** rendimiento histórico de prestar USDC/USDT (Aave v3 Ethereum, DefiLlama yields, público) contra la letra a 3 meses (FRED), neto de gas y con los episodios de estrés (depeg de USDC mar-2023) como riesgo de cola; descriptivo: Binance Simple Earn. | Premio por riesgo (escalera A) | Es la versión más simple del premio que pagan los apalancados de cripto (son los que toman prestado); no requiere adivinar precio. Criterio: premio neto sobre la letra > 0 en la reserva (2024 →) con el peor episodio dentro de un límite declarado. Prior medio; útil para el capital chico del user. | medio día | ❌ **NO PASA 16-nov**: en 2023 prestar en Aave pagó 2,1%/año MENOS que la letra. Ver abajo |
| P51 | **Cierre del gap de apertura semanal en FX:** si el lunes abre con gap > 0,5·ATR(D1) contra el cierre del viernes, operar hacia el cierre del viernes entrando a la 1ra vela M5 con spread normal (NO la de apertura: en Fase 4 la vela de apertura semanal tenía spread medio 16p), salida al tocar el cierre del viernes o a las 24 h; 20 pares de `.cache_fase2/M5_500000`, comisión + spread real, control = misma entrada/salida en lunes sin gap. | Liquidez/flujo (escalera B), nunca medido | El gap del domingo nace con liquidez mínima (pocos bancos abiertos) y la lore de traders dice que "se cierra"; nunca se midió acá (grep `gap`: 0 en registro e historial). Riesgo declarado: el spread ancho del arranque y que el gap sea información (noticias del finde) y no ruido. ~350 lunes por par. | medio día | ❌ **NO PASA 17-nov** (inválido por costo): con la cache pasa los 6 criterios y los reservados, pero el spread REAL a la hora de entrada es ~14,5p (ticks) contra 0,2p de la cache ⇒ neto ≈ −2p. Ver abajo |
| P52 | **Carry de funding de P15 en ETH con la pata larga en WBETH de Binance** (ETH en staking de Binance, sube solo contra ETH): misma regla congelada de P15; el valor de la pata larga sale del par `WBETHETH` de Binance (velas de 8 h, mismo exchange que el perpetuo). Descubrimiento may-2023 → 2024, reserva 2025-26. | Premio por riesgo (escalera A), combinación sobre lo único que pasó | Reemplaza a P48, que murió por datos: acá el cociente sale de un par real del mismo exchange (sin el ruido de dos precios diarios). El staking suma ~3%/año que no depende del funding, justo lo que le falta a P15 en 2025-26. Automatizable igual que P19. | medio día | ❌ **NO PASA 17-nov**: descubrimiento +6,5%/año (pasa) pero la reserva 2025-26 da +1,5%/año contra 4,0% de tasa libre. Ver abajo |
| P53 | **Anuncios de deslistado de Binance (venta forzada):** corto el perpetuo (de Binance u otro exchange donde siga) desde la vela siguiente al anuncio de deslistado del spot hasta el día del deslistado; control = mismas monedas en ventanas sin anuncio; neto de costo y funding real. Fechas del listado público de anuncios de Binance. | Flujo forzado (escalera B) | Los tenedores del spot TIENEN que vender o sacar las monedas antes de la fecha; los market makers se retiran. Riesgo de datos: que el archivo de anuncios no se pueda bajar entero o que el perpetuo deje de existir antes ⇒ si no, se descarta antes de declarar. | 1 día | ❌ **NO PASA 18-nov**: n=12 con perpetuo (53 de 71 no tenían), +9,6% por evento pero CI agrupado [−7,1, +24,6]; el golpe es en la 1ra hora (−19%, no operable) y el funding cuesta −3,6% |
| P54 | **Comprar la stablecoin cuando pierde la paridad (USDC/USDT < 0,995 en Binance) y vender en ≥ 0,999 o a los 7 días**, velas de 1 h del par `USDCUSDT` (y `FDUSDUSDT`), comisión real. | Liquidez/flujo (escalera B) | En un depeg la venta es de pánico y la emisora respalda 1:1; el premio es por poner liquidez cuando nadie quiere. Muestra chica (mar-2023 y algunos más) ⇒ el criterio tiene que ser por episodio y con el peor caso en plata (un depeg que no vuelve, tipo UST, es la cola). Bajo capital, automatizable. | medio día | ❌ **NO PASA 18-nov**: +0,20% por operación (n=121, 25 episodios, CI agrupado [+0,05, +0,43]) pero con el costo pesimista queda en −0,20%; casi toda la plata es USDC mar-2023 |
| P55 | **Desbloqueos en versión RELATIVA, solo en la reserva 2025-26:** corto el perpetuo de la moneda que desbloquea y largo por el mismo monto una cesta igual de las otras monedas del universo de P49 (sin evento en ±14 días), de D−7 a D; mismos eventos, costo de las dos patas y funding real de ambas; control = mismas monedas en semanas sin evento. | Flujo forzado (escalera B), sobre lo que dejó P49 | En P49 la semana previa al desbloqueo rindió ~2,3 puntos mejor que una semana normal de la misma moneda, pero el mercado de alts subiendo se comía el corto absoluto. Neutralizar el mercado es lo que eso sugiere; como la idea sale de mirar el descubrimiento, **se mide solo en 2025-26, que nadie miró** (un solo disparo, sin reintentos). Automatizable con los mismos datos públicos. | medio día | ❌ **NO PASA 18-nov** (un disparo sobre 2025-26): +0,59% por evento, n=588, pero CI agrupado [−0,85, +1,83]; colas de squeeze de −244% (HFT) y −140% (STO) |
| P56 | **Corto de los tokens recién listados en perpetuos de Binance (días 2 a 30):** cada perpetuo USDT nuevo desde 2023, corto del open del día 2 al día 30, funding real; control = mismas monedas en ventanas de 29 días a partir del día 60; CI agrupado por semana. | Flujo forzado (escalera B) | Los tokens nuevos llegan con airdrops, launchpools y market makers con inventario que se vende en las primeras semanas (oferta forzada, no información). Datos públicos (fapi klines), sin supervivencia porque se toma toda moneda desde su listado. Riesgo declarado: funding muy negativo en los listados calientes (el corto paga) y squeezes del día 1 (se saltea a propósito). | medio día | ❌ **NO PASA 18-nov**: −2,2% por moneda (mediana +12%, pero los squeezes mandan: NEIRO −486%); peor que el control. Cerrado |
| P57 | **Vault HLP de Hyperliquid contra la letra:** rendimiento histórico del vault de market making de la casa (API pública de HL, historial de valor de la cuota) contra la letra a 3 meses (FRED), con el peor episodio (manipulación de JELLY mar-2025) como cola; criterio sobre la reserva 2025-26 y caída máxima declarada. | Premio por riesgo (escalera A) | Es cobrar el spread y las liquidaciones como market maker sin operar nada: depositar USDC y esperar, con montos chicos (sirve para $500-1.000). Nunca medido acá (grep HLP/vault: 0). Riesgo: contrato/exchange y episodios de pérdida del vault. | 2 h | ✅ **PASA 18-nov en descubrimiento Y reserva**: 2025-26 +14,4%/año (+9,5% sobre la letra), caída máx 0,8% con la serie de 14 días. Propuesta al user abajo; no se activa nada |
| P58 | **Rendimiento FIJO de Pendle (comprar PT de stablecoins y aguantar al vencimiento) contra la letra:** rendimiento implícito de los PT de stablecoins de Pendle (DefiLlama yields, pools "For buying PT-…", público) al comprarlos, contra la letra a 3 meses del mismo día (FRED); neto de gas y del descuento del subyacente al vencimiento; peor caso = PT cuyo subyacente se despegó. | Premio por riesgo (escalera A) | El PT se compra con descuento y paga 1 al vencimiento: el rendimiento queda fijo al entrar (no depende del funding futuro, que es lo que mató P15/P52 en 2025-26). Paga más que la letra porque cobra riesgo de contrato y del subyacente. Capital chico (sirve con $500), automatizable. Riesgo de datos: que DefiLlama no tenga historia suficiente del rendimiento de los PT ⇒ se verifica antes de declarar. Nunca medido (grep Pendle: 0). | medio día | ❌ **NO PASA 19-nov en la reserva**: descubrimiento (vencimientos hasta jun-2025) +8,7%/año sobre la letra con CI > 0, pero 2025-26 da −2,3%/año, CI [−11, +3]; 7 de 182 PT terminaron mal (msUSD −65%). Cerrado |
| P59 | **Atención en Wikipedia → reversión de las alts (semanal, neutral al mercado):** vistas semanales de la página de Wikipedia (inglés, API pública de Wikimedia) de cada moneda con perpetuo en Binance; las del quintil con más SALTO de vistas contra su media de 8 semanas ⇒ corto la semana siguiente, el quintil con menos ⇒ largo; funding real, costo de las dos patas; placebo desplazado. | Información (escalera C) | La atención de minoristas empuja el precio por encima de lo que vale y después revierte (Da, Engelberg y Gao 2011 en acciones; en cripto la base es minorista). El dato de vistas no está en el precio. Nunca medido acá (grep pageviews/atención: 0). Riesgo: mapeo moneda → artículo (se fija la lista antes de mirar precios) y pocas monedas con artículo propio. | 1 día | ❌ **NO PASA 21-nov**: +0,17%/semana neto con CI [−2,0, +2,2], peor que la media del placebo (ver abajo). Cerrado |
| P60 | **Extensión de duración de fin de mes en bonos del Tesoro:** largo TLT (bonos largos de EE.UU., diario de Yahoo) los últimos 3 días hábiles de cada mes contra el resto de los días; 2004 → 2018 descubrimiento, 2019 → 2026 reserva; costo ida y vuelta de un ETF líquido. | Flujo forzado (escalera B) | Los índices de bonos alargan su duración el último día del mes y los fondos que los replican TIENEN que comprar bonos largos ese día (efecto documentado por la Fed de NY y en la literatura de "month-end extension"). Distinto de Fase 5 (que era el rebalanceo de cartera acciones/FX). Nunca medido (grep TLT/extensión: 0). Automatizable con un broker de acciones; riesgo: efecto conocido y arbitrado. | medio día | ❌ **NO PASA 19-nov en la reserva**: 2004-18 +0,34% por ventana (≈+4%/año) y le gana al resto de los días; 2019-26 +0,16%, CI cruza cero (2026 −0,6%). Cerrado |
| P61 | **sUSDe de Ethena (staking de USDe) contra la letra:** rendimiento diario publicado de sUSDe (DefiLlama yields, pool de Ethena) contra la letra a 3 meses (FRED), neto de gas, con el precio diario de USDe en USD como riesgo (caída máx); descubrimiento 2024, reserva 2025-26. | Premio por riesgo (escalera A) | Es el carry de funding de P15 (lo único que pasó) empaquetado en un token: cobra el funding de los cortos de Ethena sin operar nada, con $100. Distinto de P50 (préstamo en Aave, cerrado). Riesgo declarado: 2025-26 el funding se achicó (mató P52 y P20) y el depeg de USDe de oct-2025 en algunos exchanges. Nunca medido (grep sUSDe/Ethena: 0). | 2 h | ❌ **NO PASA 20-nov** en la reserva: pasa el descubrimiento (+6,9%/año sobre la letra en 2024, n=11) pero en 2025-26 da +1,1%/año con CI que cruza cero y 2026 ≈ 0 (ver abajo). Cerrado |
| P62 | **Tasa de ahorro de Sky (sDAI/sUSDS) contra la letra:** rendimiento diario publicado de sDAI y sUSDS (DefiLlama yields) contra la letra a 3 meses, neto de gas; descubrimiento 2023-2024, reserva 2025-26; precio de DAI/USDS como riesgo. | Premio por riesgo (escalera A) | La tasa la fija el protocolo con sus ingresos (préstamos cripto + letras) y en 2024 estuvo por encima de la letra. No es un mercado de préstamo como Aave (P50) sino la tasa de ahorro del emisor. Capital chico, sin operar. Ojo con probar demasiados "rendimientos": se lee junto con P57/P58 y el criterio exige reserva. | 2 h | ❌ **NO PASA 20-nov** en descubrimiento: +1,5%/año sobre la letra con CI que cruza cero (ver abajo). Cerrado |
| P63 | **Ingresos de protocolos DeFi → retorno de su token (semanal, neutral al mercado):** cambio de 4 semanas de las comisiones cobradas por cada protocolo (DefiLlama fees, público) para los tokens con perpetuo en Binance; quintil con más crecimiento ⇒ largo la semana siguiente, quintil con menos ⇒ corto; funding real y costo de las dos patas; placebo desplazado. | Información (escalera C) | Es el "resultado" del negocio del protocolo, que el mercado de alts (minorista, narrativo) incorpora lento; en acciones el crecimiento de ventas anticipa retornos. Nunca medido (grep fees/TVL: 0). Riesgo: mapeo protocolo → token (se fija antes de mirar precios) y que DefiLlama reescriba la historia de fees. | 1 día | ❌ **NO PASA 21-nov** (rutina semanal): +0,72%/semana pero CI [−1,17%, +2,28%], 2023 negativo, no le gana al placebo (ver abajo). Cerrado |
| P64 | **Rebalanceo de fondos de pensión de fin de TRIMESTRE (acciones contra bonos):** si en el trimestre las acciones (SPY) le ganaron a los bonos (TLT/IEF) por más de X, corto SPY / largo bonos los últimos 5 días hábiles del trimestre (y al revés); diario de Yahoo, 2004 → 2016 descubrimiento, 2017 → 2026 reserva, costo de ETF. | Flujo forzado (escalera B) | Los fondos con mezcla fija (60/40, fondos de fecha objetivo) TIENEN que vender lo que subió al cierre del trimestre; documentado (Harvey, Mazzoleni y Melone 2025, "The Unintended Consequences of Rebalancing"). Distinto de P60 (duración de bonos, todos los meses), Fase 5 (cobertura FX) y P25 (cambio de mes). Nunca medido (grep pensión/60-40: 0). Automatizable con un broker de ETFs. Riesgo: ~4 eventos por año ⇒ n chico (≈52 en descubrimiento). | medio día | ❌ **NO PASA 23-nov**: +0,45%/ventana, CI [−0,19, +1,10] cruza cero; le gana al resto del trimestre pero los fines de mes NO trimestrales rinden más (ver abajo) |
| P65 | **Índice de miedo y codicia de cripto (alternative.me, público desde feb-2018) como señal CONTRARIA semanal en BTC:** lectura ≤ 20 (miedo extremo) ⇒ largo BTC la semana siguiente; ≥ 80 ⇒ fuera (o corto con el perpetuo, funding real); contra tener BTC todo el tiempo y contra la letra. | Información/sentimiento (escalera C) | Es un resumen público del humor minorista (volatilidad, volumen, redes, búsquedas); si los minoristas venden en pánico, el que compra cobra un premio por dar liquidez. Nunca medido (grep miedo/greed: 0). Riesgo: pocas semanas extremas (n chico) y que el índice se construya en parte con el precio pasado (se controla con un placebo de retornos pasados). | 2 h | ❌ **NO PASA 23-nov**: −1,25%/semana activa, peor que el placebo; vender la codicia pierde −7,3%/semana (ver abajo) |
| P66 | **Adelantarse al "roll" de los fondos de commodities (Goldman roll, días hábiles 5 a 9 de cada mes):** los fondos índice pasan del futuro del mes cercano al siguiente en esos días; posición: corto del contrato cercano / largo del siguiente de petróleo WTI los días 1-4 (antes del roll). Datos: si no hay curva gratis, aproximación con USO (cercano) contra USL (12 meses escalonados) de Yahoo; se verifica la fuente antes de declarar. | Flujo forzado (escalera B) | Flujo grande, conocido de antemano y obligado (Mou 2011: rendía ~3,5%/año antes de 2007, después se achicó). Nunca medido (grep roll/GSCI: 0). Riesgo: sin curva de futuros gratis el proxy con ETFs puede no capturar el diferencial; efecto publicado ⇒ la reserva manda. | 1 día | ❌ **NO PASA 23-nov**: +0,11%/ventana, CI cruza cero, 2da mitad negativa, no le gana al resto del mes (ver abajo). Cerrado |
| P67 | **Carry TRANSVERSAL de funding entre perpetuos (semanal, neutral al mercado):** cada lunes, corto el quintil de perpetuos USDT de Binance con funding medio de 7 días más ALTO y largo el quintil con el más BAJO, peso igual; funding real cobrado/pagado, costo de las dos patas; descubrimiento 2020-2023, reserva 2024-26; placebo con la señal desplazada. | Premio por riesgo (escalera A) | El funding alto marca dónde se amontonan los largos apalancados; el corto cobra ese funding Y el precio de lo amontonado tiende a ceder (Schmeling, Schrimpf y Todorov 2023, BIS, "Crypto carry"). Distinto de P15/P45 (spot contra perpetuo de la misma moneda) y de P41 (funding de BTC como timing). Data ya bajada (`.cache_p56/px`). Automatizable en Binance. Nunca medido (grep transversal: 0). | medio día | ❌ **NO PASA 23-nov**: pasó el descubrimiento 2020-23 (+0,70%/semana) y falló la reserva 2024-26 (−0,64%/semana, CI todo negativo) (ver abajo). Cerrado |
| P68 | **Apostar contra la beta en cripto (semanal, beta-neutral):** beta de 90 días de cada perpetuo contra BTC; largo el quintil de beta más baja y corto el de más alta, con tamaños que dejen la cartera en beta 0; funding real y costo; 2020-2023 descubrimiento, 2024-26 reserva. | Premio por riesgo (escalera A) | Frazzini y Pedersen (2014): quien no puede apalancarse compra lo de beta alta y lo encarece ⇒ lo de beta baja rinde más por unidad de riesgo. En cripto los minoristas buscan exactamente eso (alts de beta alta). Nunca medido (grep beta: 0 en el registro). Data ya bajada. Riesgo: el corto de alts de beta alta tiene colas feas (squeeze) ⇒ se reporta la peor semana. | medio día | ❌ **NO PASA 23-nov**: +0,46%/semana pero CI cruza cero, 2da mitad negativa, no le gana al placebo (ver abajo). Cerrado |
| P69 | **Prima de Upbit (Corea) por moneda → retorno en Binance la semana siguiente (neutral al mercado):** precio diario de cada alt en Upbit (KRW, API pública) pasado a USD con el USDT/KRW de Upbit, contra el de Binance; quintil con más prima ⇒ corto en el perpetuo, quintil con menos ⇒ largo; funding real y costo; placebo desplazado. | Información/flujos (escalera C) | La demanda minorista coreana empuja precios locales que no se pueden arbitrar fácil (controles de capital); si la prima anticipa demanda que después llega a Binance (o revierte), el dato no está en el precio de Binance. Distinto de P42 (prima de Coinbase, solo BTC, timing). Riesgo: mapeo de monedas KRW-X a perpetuos (se fija antes de mirar precios) y que Upbit no sirva la historia completa. | 1 día | ❌ **NO PASA 23-nov**: −0,11%/semana, igual que el placebo, peor semana −45% (ver abajo). Cerrado |
| P70 | **Interés abierto apalancado → reversión semanal de las alts (neutral al mercado):** cada lunes, para los perpetuos USDT de Binance, cambio de 7 días del interés abierto (OI) dividido el cambio de precio de la misma semana; el quintil donde el OI más creció a favor del movimiento (apalancados persiguiendo) ⇒ en contra la semana siguiente, el quintil donde el OI más cayó ⇒ a favor; funding real y costo de las dos patas; placebo desplazado; descubrimiento 2021-2023, reserva 2024-26. | Flujo forzado (escalera B) | El OI que crece con el precio es apalancamiento nuevo que después se liquida o se cierra (desapalancamiento forzado); distinto de P41/P67 (funding, el PRECIO del apalancamiento) porque mide la CANTIDAD. Nunca medido (grep interés abierto/open interest: 0). Datos: la API de Binance da solo 30 días de OI ⇒ usar los archivos diarios `metrics` de data.binance.vision (OI cada 5 min desde ~2021); verificar la fuente antes de declarar. | 1 día | ❌ **NO PASA 24-nov**: bruto +0,30%/semana le gana al azar, pero la rotación (1,5/semana) se lo come: neto +0,07%, CI cruza cero (ver abajo). Cerrado |
| P71 | **Reversión acciones/bonos de fin de MES (meses que NO cierran trimestre), solo la reserva:** la regla de P64 tal cual (últimos 5 días hábiles, en contra de lo que más subió en el mes, SPY contra TLT, costo 0,10%/0,20%) en los fines de mes de ene/feb/abr/may/jul/ago/oct/nov, 2019 → oct-2026. | Flujo forzado (escalera B) | Salió como descriptivo de P64: +1,03%/ventana en 2004-2018 (n=120), el doble que el fin de trimestre ⇒ el descubrimiento YA está mirado, así que la única prueba honesta es la reserva, sin re-medir ni tocar la regla. Datos ya en `.cache_p64`. Automatizable con ETFs. | 1 h | ❌ **NO PASA 24-nov** (reserva): +0,25%/ventana, CI [−0,55, +1,07]; sin feb-2020 queda en 0 (ver abajo). Cerrado |
| P72 | **Re-correr P56, P59 y P63 con el funding completo** (sin cambiar nada más: mismo criterio, mismo hash, solo el dato corregido). | Validación de mis pruebas | El 23-nov se vio que esos tools pedían el funding con `startTime=0` y la API de Binance en ese caso devuelve solo los últimos ~333 días ⇒ el funding de 2020-2024 quedó en CERO (en P56 la mediana del primer funding cae 479 días después de la primera vela). P53 no (monedas cerradas: sus últimos 333 días cubren el evento); P49 no (pide desde una fecha). Los tres dieron NO PASA y lo más probable es que siga así (el funding de las dos patas se compensa en P59/P63), pero un resultado con un dato roto no está verificado. | 2 h | ✅ **HECHO 24-nov**: con el funding completo los tres siguen **NO PASA**, con números casi iguales (ver abajo) |
| P73 | **Momentum TRANSVERSAL de 3 semanas en cripto (semanal, neutral al mercado):** cada lunes, largo el quintil de perpetuos USDT de Binance con mejor retorno de las 3 semanas previas y corto el peor, peso igual, funding real y costo por rotación; universo y filtros de P67; placebo desplazado; 2020-2023 / reserva 2024-26. | Premio por riesgo (escalera A) | Factor de momentum de Liu, Tsyvinski y Wu (2022, *Journal of Finance*, "Common risk factors in cryptocurrency"): el momentum de 1-4 semanas es uno de los 3 factores que explican el corte transversal de cripto. Distinto de P40 (series de tiempo, cerrado). Data ya bajada (`.cache_p67`). Riesgo: P40 mostró que el momentum se debilitó después de 2021. | medio día | ❌ **NO PASA 25-nov**: +0,44%/semana pero CI cruza cero y 2022-23 negativo (ver abajo) |
| P74 | **Carry de funding de P15 en Bybit, reglas congeladas (BTC/ETH/SOL):** misma regla, umbral y costo de P15 aplicados con el funding y los precios spot/perpetuo públicos de Bybit (API v5), 2021 → hoy, sin tocar nada. | Premio por riesgo (escalera A) | P15 es lo único que pasó en todo el proyecto. Medirlo en otro exchange con reglas congeladas es una prueba fuera de muestra de la IDEA y, si pasa, diversifica la cartera (otro riesgo de contraparte). No es buscar hasta que dé: la regla no se toca y el resultado cuenta igual si es malo. Automatizable (Bybit tiene API y el user ya mira Bybit en P39b). | medio día | ❌ **NO PASA 25-nov**: replica a Binance (+2,7%/año) pero debajo de la letra (3,65%) desde jul-2021 (ver abajo) |
| P75 | **Cambio semanal del GDPNow (Fed de Atlanta) → bonos la semana siguiente:** si el nowcast de PBI subió en la semana ⇒ corto IEF (bonos 7-10 años), si bajó ⇒ largo, cierre del viernes al viernes siguiente; serie histórica pública del GDPNow (xlsx de la Fed de Atlanta, desde 2011); costo 0,05%; descubrimiento 2011-2019, reserva 2020-26; placebo con el cambio de otra semana. | Información (escalera C) | El nowcast resume datos nuevos de actividad; si el mercado de bonos los incorpora con retraso, el cambio anticipa la tasa. No está en el catálogo del loop de hipótesis (P22: FRED + COT) ni en P46 (nowcast de INFLACIÓN contra el consenso del CPI). Riesgo: el GDPNow se actualiza con los mismos datos que el mercado ve en el momento ⇒ prior bajo. Automatizable (ETF). | medio día | ❌ **NO PASA 25-nov**: −0,06%/semana, bruto ≈ 0, no le gana al azar (ver abajo) |
| P76 | **Carry de funding de P15 en Deribit, reglas congeladas (BTC/ETH):** misma regla, umbral y costo de P15 con el funding histórico del perpetuo de Deribit (API pública `get_funding_rate_history`, horario) y la pata spot como en P15; 2019 → hoy, sin tocar nada. | Premio por riesgo (escalera A) | Igual que P74: prueba fuera de muestra de lo único que pasó, en un exchange con otra base de clientes (institucional, opciones) y otro riesgo de contraparte ⇒ si pasa, diversifica la cartera. Deribit ya se usa en P39b (API conocida). Ojo: el perpetuo de Deribit es inverso (margen en BTC) ⇒ la cobertura se mide en USD. | medio día | ✅ **PASA 26-nov (criterio declarado)**: +3,75%/año vs letra 2,87%, CI [+2,8, +4,9], caída 1,8%; **pero 2022-26 rinde +1,7%/año contra una letra de 4,0%** ⇒ pasa por 2019-21, como P15 |
| P77 | **Capitulación de apalancamiento en BTC/ETH (series de tiempo):** día UTC en que el OI (contratos, `metrics` de data.binance.vision) cae más que el decil 10 de las caídas del descubrimiento **y** el precio cae ⇒ largo el perpetuo 3 días desde el open siguiente; funding real, costo 0,10%; control = días con caída de precio igual de grande sin caída de OI; descubrimiento 2020-09 → 2023, reserva 2024-26. | Flujo forzado (escalera B) | Las liquidaciones en cascada venden por obligación, no por información ⇒ el precio se pasa y rebota. Distinto de P41 (funding, el precio del apalancamiento), P65 (sentimiento) y P70 (corte transversal semanal): acá el evento es la liquidación misma. Datos ya parcialmente bajados para P70. Automatizable (perpetuo, regla fija). | medio día | ❌ **NO PASA 26-nov**: n=111, +0,31% por evento, CI [−1,0, +1,6], debajo del placebo |
| P78 | **Posición de los "top traders" de Binance contra la del resto (corte transversal semanal):** con los `metrics` (columnas `sum_toptrader_long_short_ratio` y `count_long_short_ratio`; los archivos arrancan en dic-2021 pero estas columnas vienen VACÍAS al principio (ETH 3-ene-2022 vacío, 6-jun-2022 con dato) ⇒ fijar el inicio real y el corte antes de declarar), señal = ln(ratio de los top traders) − ln(ratio de todas las cuentas) el domingo 23:55; largo el quintil donde los grandes están más largos que la masa, corto el inverso; armado, costo y placebo de P67/P70; corte descubrimiento/reserva a fijar con el inicio real del dato. | Información (escalera C) | Las cuentas grandes tienen más información o mejor ejecución que la masa minorista; la diferencia de posicionamiento es un dato que el precio no resume (y Binance lo publica gratis). Nunca medido (grep top trader/long short: 0). Riesgo: el ratio es de cantidad de cuentas, no de plata ⇒ ruido. | medio día | ❌ **NO PASA 26-nov**: +0,19%/semana neto, CI [−0,16, +0,59], bruto debajo del placebo medio |
| P79 | **Ciclo de subastas del Tesoro (Lou, Yan & Zhang 2013, *RFS*):** corto IEF del cierre 5 días hábiles antes de cada subasta de notas a 10 años (incluye reaperturas) al cierre del día de la subasta, y largo del cierre de la subasta al cierre 5 días hábiles después; fechas de `auctions_query` (fiscaldata.treasury.gov, pública, desde 1979), IEF ajustado de Yahoo; costo 0,05% por lado; control = mismas ventanas desplazadas a semanas sin subasta; descubrimiento 2003-2014, reserva 2015-26. | Flujo forzado (escalera B) | Los dealers tienen que absorber la oferta nueva y cobran por el inventario: el rendimiento sube antes de la subasta y baja después (publicado con efecto en todos los plazos). No medido acá (grep subasta/auction: 0). Riesgo: publicado ⇒ puede haberse arbitrado. Automatizable con un ETF. | medio día | ❌ **NO PASA 26-nov**: +0,03%/subasta neto, CI cruza cero; la caída previa no aparece (ver abajo) |
| P80 | **Prestar USD a los traders con margen de Bitfinex (funding book) contra la letra:** tasa diaria de los préstamos en USD a 30 días (velas públicas `trade:1D:fUSD:p30`, desde 2016) como rendimiento del prestamista, con utilización 100% como cota superior y la mediana como base; contra la letra a 3 meses (FRED); el hackeo de 2016 (pérdida socializada 36%) entra como evento de cola; descubrimiento 2016-2021, reserva 2022-26. | Premio por riesgo (escalera A) | Los que piden prestado para apalancarse pagan una prima sobre la letra (el mismo motor que el funding de P15, pero cobrado sin precio que cubrir). Historia más larga que P50/P61/P62 (DeFi). Automatizable (API de Bitfinex con auto-renew). Riesgo: contraparte/exchange, y que la tasa promedio no sea la que cobra un prestamista chico. | medio día | ✅ **PASA 26-nov (desc. + reserva)**, pero en la reserva solo +1,0%/año sobre la letra; entra a la cartera (ver abajo) |
| P81 | **SPY gestionado por volatilidad sin apalancamiento (Moreira & Muir 2017, *JF*):** cada fin de mes, exposición a SPY = min(1, vol objetivo / vol realizada de 21 días), resto en la letra; vol objetivo = vol media del descubrimiento; costo 0,05% × rotación; contra SPY comprar y mantener con la misma vol media; criterio en diferencia de Sharpe con CI bootstrap; descubrimiento 1994-2009, reserva 2010-26. | Premio por riesgo (escalera A) | Cuando la volatilidad sube, el retorno esperado no sube en proporción ⇒ bajar la exposición en esos meses mejora el riesgo/retorno; además los fondos de vol objetivo venden en esos momentos (flujo). Sin apalancamiento entra con $500. Riesgo: Cederburg et al. (2020) muestran que fuera de muestra muchas versiones no le ganan al índice ⇒ prior bajo. | medio día | ❌ **NO PASA 26-nov**: Sharpe +0,06 sobre SPY, CI cruza cero, pierde en 1994-2001 (ver abajo) |
| P82 | **Tendencia de 12 meses multi-activo con ETFs (Moskowitz, Ooi & Pedersen 2012; Hurst et al. 2017):** cada fin de mes, por cada ETF de una lista fija (SPY, EFA, EEM, TLT, IEF, GLD, DBC, VNQ), peso 1/8 si su retorno de 12 meses supera el de la letra, si no esa parte va a la letra; sin apalancamiento; costo 0,05% × rotación; contra el 1/8 comprar y mantener; Sharpe con CI bootstrap; descubrimiento 2007-2015, reserva 2016-26. | Premio por riesgo (escalera A) | La tendencia a 12 meses en muchos mercados es el premio más documentado fuera de muestra (un siglo de datos); acá solo se probó semanal en FX (E4) y en cripto (P40). Entra con $500 (ETF con fracciones), regla mensual fija. Riesgo: 2010s malos para la tendencia ⇒ puede quedar debajo del comprar y mantener. | medio día | ❌ **NO PASA 27-nov**: Sharpe 0,65 vs 0,33 del 1/8 y caída máx −9% vs −35%, pero CI [−0,39, +0,85] cruza cero (106 meses) |
| P83 | **Pendiente de la curva del Tesoro → bonos largos (prima por plazo):** cada fin de mes, si la pendiente 10 años − 3 meses (FRED `T10Y3M`) está por encima de su mediana del descubrimiento, largo el fondo de bonos largos del Tesoro (VUSTX, Yahoo, desde 1986), si no la letra; costo 0,05% por cambio; contra VUSTX siempre; descubrimiento 1987-2005, reserva 2006-26. | Premio por riesgo (escalera A) | Con la curva empinada el premio por plazo esperado es mayor (Fama-Bliss, Campbell-Shiller): se cobra el premio cuando paga y se evita cuando la curva está plana/invertida. No medido (grep pendiente/slope: 0). Automatizable con un ETF (TLT/VGLT). Riesgo: la pendiente sale en el precio rápido ⇒ prior medio-bajo. | medio día | ❌ **NO PASA 27-nov**: Sharpe 0,38 vs 0,48 de VUSTX siempre; con la curva empinada el bono rinde algo más (+0,42% vs +0,26% por mes), pero salir cuando está plana cuesta más de lo que evita |
| P84 | **Sentimiento de los minoristas (encuesta AAII) contrario → SPY:** cada jueves, si alcistas − bajistas de la encuesta AAII (planilla pública desde 1987) está en el 10% más bajo del descubrimiento, largo SPY 4 semanas desde el cierre del viernes, si no la letra; control = mismas semanas con caída de SPY igual sin sentimiento extremo; costo 0,05% por lado; descubrimiento 1993-2009, reserva 2010-26. | Información (escalera C) | El pesimismo extremo de los minoristas marca ventas por miedo, no por información ⇒ el índice rinde más después (Brown & Cliff 2005; es el mismo dato que el precio NO tiene: lo que la gente dice). P65 (miedo y codicia de cripto) falló, pero es un índice armado CON el precio; AAII es una encuesta. Automatizable (dato semanal, ETF). | medio día | en cola, **sin datos** (27-nov): la planilla de AAII está detrás de un detector de bots (Incapsula); no se esquiva. Se hace si aparece una fuente pública |
| P85 | **Arbitraje de fusiones con ETF (MNA, IQ Merger Arbitrage, desde nov-2009) contra la letra:** mantener MNA siempre (Yahoo ajustado) contra la letra a 3 meses (FRED); costo 0,05% de entrada/salida + la comisión del fondo ya incluida en el precio; criterio en exceso anual sobre la letra con CI bootstrap por bloques de 6 meses, Sharpe del exceso y correlación con SPY; descubrimiento 2010-2017, reserva 2018-26. | Premio por riesgo (escalera A) | El que compra la empresa comprada cobra un premio por cargar el riesgo de que la fusión se caiga (Mitchell & Pulvino 2001: ~4%/año sobre la tasa libre, poco correlacionado con el índice salvo en crisis). Otro MOTOR fuera de cripto (lo que la cartera necesita). Entra con $500, sin reglas. Riesgo: el ETF cobra ~0,75%/año y el premio publicado se achicó. | medio día | ❌ **NO PASA 27-nov**: +2,7%/año sobre la letra, pero el CI toca cero (−0,0003%/mes) y el alfa es +0,2%/año: casi todo es un 19% de S&P 500 en un mercado alcista |
| P86 | **Beta baja en sectores (Frazzini & Pedersen 2014, *betting against beta*):** cada fin de mes, de los 9 SPDR sectoriales originales (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY; Yahoo desde dic-1998), comprar a peso igual los 3 de beta más baja contra SPY (beta de 12 meses con retornos diarios); costo 0,05% × rotación; contra SPY en Sharpe con CI bootstrap; descubrimiento 2000-2012, reserva 2013-26. | Premio por riesgo (escalera A) | Los que no pueden apalancarse compran lo de beta alta y lo encarecen ⇒ lo de beta baja rinde más por unidad de riesgo. En cripto ya se midió (otra cosa, otros participantes); en sectores de acciones nunca. Regla mensual fija, entra con $500. Riesgo: en sectores la beta baja puede ser solo "defensivos" y perder en mercados alcistas largos. | medio día | ❌ **NO PASA 27-nov**: Sharpe 0,24 vs 0,05 de SPY, pero el CI cruza cero y no le gana al azar (p95 0,34); casi lo mismo que los 9 sectores a peso igual (0,22) ⇒ era "no tener tanta tecnología en 2000", no beta |
| P87 | **Premio de crédito high yield contra Tesoro (VWEHX − VFITX):** mantener el fondo de bonos de alto rendimiento de Vanguard (VWEHX, desde 1978) contra el de Tesoro intermedio (VFITX, desde 1991), retornos ajustados de Yahoo, mensual; criterio en exceso medio > 0 con CI bootstrap por bloques de 6 meses, Sharpe del exceso, y la peor caída del exceso; descubrimiento 1992-2008, reserva 2009-26. | Premio por riesgo (escalera A) | Los bonos de empresas con riesgo de quiebra pagan más que lo que se pierde por quiebras en promedio (premio de crédito, uno de los más estables documentados). Es un motor distinto del apalancamiento cripto. Automatizable con ETF (HYG/USHY vs IEF) y $500. Riesgo: se parece mucho a tener acciones (cae en 2008 y 2020) ⇒ puede no sumar sobre el índice. | medio día | ❌ **NO PASA 27-nov**: el high yield rindió −1,2%/año contra el Tesoro intermedio en 1992-2008 (+3,7% en los 90, −5,5% en los 2000); alfa −0,2%/año |
| P88 | **Vender puts cubiertos del S&P 500 (índice CBOE PutWrite `^PUT`, desde 1996) contra SPY:** mantener el índice PUT (vende cada mes un put ATM a 1 mes con la plata en letras) contra SPY siempre, mensual; criterio en Sharpe con CI bootstrap por bloques de 6 meses, más el exceso sobre la letra > 0 con CI y la caída máx; descubrimiento 1997-2010, reserva 2011-26. | Premio por riesgo (escalera A) | La volatilidad implícita del índice suele pagar más que la realizada (premio por vender seguro contra caídas); a diferencia de P16 (SVXY, apalancado y con filtro del VIX) esto es sin apalancamiento y con un índice público que replica la estrategia. Automatizable vendiendo un put por mes (o un ETF). Riesgo: es casi "SPY con menos subida" y cae igual en 2008. | medio día | ❌ **NO PASA 27-nov**: Sharpe 0,46 vs 0,24 de SPY con CI que no cruza (+0,03) y caída máx −33% vs −51%, pero el exceso sobre la letra (+5,5%/año) no se distingue de cero (falla 5 de 6) |
| P89 | **Sentimiento del consumidor (Universidad de Michigan, FRED `UMCSENT`) contrario → índice:** cada fin de mes, si el sentimiento publicado está en el 20% más bajo de los 10 años previos, largo el S&P 500 (VFINX ajustado de Yahoo, desde 1980) el mes siguiente, si no la letra; control = mismos meses al azar con igual frecuencia; costo 0,05% por cambio; descubrimiento 1981-2002, reserva 2003-26. | Información (escalera C) | Reemplazo de P84 (AAII sin datos): la encuesta es lo que la gente dice, no el precio; con el sentimiento en el piso el índice rindió más después (Fisher & Statman 2003, Lemmon & Portniaguina 2006). Dato mensual público, automatizable. Riesgo: se publica con el mes ya avanzado y el efecto puede ser solo "comprar después de caídas". | medio día | ❌ **NO PASA 28-nov** (rutina semanal): Sharpe 0,22 vs 0,35 del índice, CI [−0,64, +0,41], no le gana al azar. Cerrado |
| P90 | **Momentum de industrias con los 9 SPDR sectoriales (Moskowitz & Grinblatt 1999):** cada fin de mes, comprar a peso igual los 3 sectores con mayor retorno de 12 meses salteando el último (12-1) contra los 9 a peso igual; costo 0,05% × rotación; Sharpe con CI bootstrap y control al azar (3 sectores al azar); descubrimiento 2000-2012, reserva 2013-26. | Premio por riesgo / flujos lentos (escalera A-B) | Buena parte del momentum de acciones individuales es momentum de industria (la información se difunde lento entre sectores). Datos públicos, regla mensual fija, entra con $500. Distinto de P82 (8 clases de activo, contra la letra) y de P86 (beta). Riesgo: se derrumba en los rebotes (2009). | medio día | ❌ **NO PASA 30-nov**: Sharpe 0,19 vs 0,22 de los 9 a peso igual, CI [−0,32, +0,18], no le gana al azar (ver abajo). Cerrado |
| P91 | **Prima de varianza → S&P 500 (Bollerslev, Tauchen & Zhou 2009):** cada fin de mes, VRP = VIX²/12 − varianza realizada de SPY de los últimos 21 días (anualizada /12); si la VRP está por encima de su mediana del descubrimiento, largo SPY el mes siguiente, si no la letra; control = mismos meses al azar con igual frecuencia; costo 0,05% por cambio; descubrimiento 1994-2009, reserva 2010-26 (`^VIX` y SPY de Yahoo). | Información (escalera C) | La diferencia entre la volatilidad que se paga y la que hay es una medida de aversión al riesgo que el precio del índice no tiene; el paper encuentra que predice el retorno del trimestre siguiente. Distinto de P81 (solo vol realizada) y de P16 (vender vol). Regla mensual, un ETF. Riesgo: se parece a "salir cuando el VIX está bajo" y puede perder subidas tranquilas. | medio día | ❌ **NO PASA 30-nov**: Sharpe 0,26 vs 0,32 de SPY, CI [−0,48, +0,30]; la señal separa (corr +0,18) pero no paga estar afuera la mitad del tiempo (ver abajo). Cerrado |
| P92 | **Momentum de países con ETFs de iShares (Asness, Moskowitz & Pedersen 2013):** EWA, EWC, EWG, EWH, EWI, EWJ, EWL, EWN, EWP, EWQ, EWS, EWU, EWD, EWM y SPY (Yahoo, desde 1996); cada fin de mes, comprar a peso igual los 4 con mayor retorno 12-1 contra los 15 a peso igual; costo 0,10% × rotación; Sharpe con CI bootstrap y control de 4 países al azar; descubrimiento 1997-2010, reserva 2011-26. | Premio por riesgo / flujos lentos (escalera A-B) | El momentum entre países es uno de los más documentados fuera de EE.UU. y no depende de los sectores (P90) ni de las clases de activo (P82). Datos públicos, regla mensual, entra con $500 (4 ETFs). Riesgo: se derrumba en los rebotes y los ETFs de países tienen comisión ~0,5%/año. | medio día | ❌ **NO PASA 30-nov**: Sharpe 0,38 vs 0,31 de los 15, le gana al azar y en las dos mitades, pero CI [−0,17, +0,29] cruza cero (ver abajo). Cerrado |
| P93 | **Prima excesiva de bonos corporativos (Gilchrist & Zakrajšek 2012, CSV público de la Fed desde 1973) → S&P 500:** cada fin de mes, si la EBP publicada está por debajo de su mediana de los 10 años previos, largo el índice (VFINX de Yahoo, desde 1980) el mes siguiente, si no la letra; control = mismos meses al azar; costo 0,05% por cambio; descubrimiento 1981-2002, reserva 2003-26. | Información (escalera C) | La EBP es la parte del spread de crédito que NO explican las quiebras esperadas: mide el apetito de riesgo de los bancos y predice actividad y retornos. Es un dato que el precio del índice no tiene. Mensual, un ETF. Riesgo: la Fed revisa la serie (hay que usar la versión con el sesgo de mirar adelante declarado) y puede ser "salir después de las caídas". | medio día | ❌ **NO PASA 1-dic**: Sharpe +0,13 sobre VFINX pero CI [−0,33, +0,56] cruza y la 1ra mitad da −0,08 (4 de 6) |
| P94 | **Efecto Halloween en el S&P 500 (Bouman & Jacobsen 2002):** VFINX de noviembre a abril, letra de mayo a octubre (regla de calendario fija, 2 cambios por año); contra VFINX siempre; costo 0,05% por cambio; Sharpe con CI bootstrap (bloques de 6), dos mitades, y control = 1000 calendarios de 6 meses consecutivos al azar; descubrimiento 1981-2002, reserva 2003-26. | Calendario / flujos (escalera B) | Documentado en 36 de 37 países y fuera de muestra después de publicado (Jacobsen & Zhang 2018); regla sin parámetros que ajustar, entra con $500. Nunca medido acá (grep halloween/sell in may: 0). Reusa el arnés y el cache de P89. Riesgo: puede ser solo menos tiempo en el mercado (el control de 6 meses al azar lo separa). | 2 h | ❌ **NO PASA 1-dic**: Sharpe +0,15 sobre VFINX, mitades +0,15/+0,15, le gana al azar, pero CI [−0,14, +0,48] cruza (5 de 6) |
| P95 | **Encuesta de crédito de los bancos (Fed SLOOS) → S&P 500:** cada fin de mes, con el último dato publicado de FRED `DRTSCILM` (% neto de bancos que endurecen el crédito a empresas, trimestral desde 1990, se usa recién el mes siguiente a la fecha del dato), si está por encima de su mediana de los 10 años previos, la letra; si no, SPY; control = mismos meses al azar con igual frecuencia; costo 0,05% por cambio; descubrimiento 1993-2009, reserva 2010-26. | Información (escalera C) | Cuando los bancos cierran el crédito, caen la inversión y las ganancias (Lown & Morgan 2006); es una encuesta a los bancos, no el precio. Distinto de P93 (spread de bonos) y P89 (consumidores). Regla mensual, un ETF, entra con $500. Riesgo: pocos datos independientes (trimestral) y puede ser "salir después de las caídas". | medio día | ❌ **NO PASA 1-dic**: Sharpe +0,37 sobre SPY, pero CI [−0,22, +0,99] cruza; los 90 dan −0,45 (5 de 6) |
| P96 | **Oro y tasa real (FRED `DFII10`, TIPS a 10 años desde 2003) → GLD:** cada fin de mes, si la tasa real bajó en los últimos 3 meses, largo GLD el mes siguiente, si no la letra; contra GLD siempre; costo 0,05% por cambio; Sharpe con CI bootstrap, dos mitades y control de meses al azar; descubrimiento dic-2004 → 2014, reserva 2015-26. | Premio por riesgo / información (escalera A-C) | El oro no paga interés: su costo de oportunidad es la tasa real, y la relación es de las más estables documentadas (Erb & Harvey 2013). Es un dato del mercado de bonos, no del precio del oro. Regla mensual, un ETF. Nunca medido (grep DFII/tasa real: 0). Riesgo: la relación se rompió en 2022-24 (compras de bancos centrales) y cae en la reserva. | medio día | ❌ **NO PASA 2-dic**: Sharpe 0,36 vs 0,51 de GLD (−0,14), falla los 6; con tasa real bajando el oro rindió MENOS que con tasa subiendo |
| P97 | **Reconstitución del Russell en junio (flujo forzado):** largo IWM y corto SPY (o solo IWM contra SPY como comparación) desde el cierre del día de ranking (último día hábil de abril... fecha publicada por FTSE Russell, se usa el 30-abr como regla fija) hasta el cierre de la reconstitución (último viernes de junio), y la pata inversa las 2 semanas siguientes; control = mismas ventanas de largo en otros meses del año; costo 0,05% por lado; descubrimiento 2001-2013, reserva 2014-26 (Yahoo). | Flujo forzado (escalera B) | Los fondos índice del Russell 2000 TIENEN que comprar las que entran el mismo día; el efecto está documentado (Madhavan 2003; Chang, Hong & Liskovich 2015) y el día es fijo. Nunca medido (grep russell: 0). Automatizable con 2 ETFs. Riesgo: con ETFs se ve el efecto neto de las que entran y salen, que puede ser chico; el efecto se arbitró desde 2004. | medio día | ❌ **NO PASA 2-dic**: +1,5%/año neto (8 de 13 años), CI [−0,2%, +3,3%] cruza cero y no le gana al azar (p95 +1,8%: las chicas ya le ganaban a las grandes en cualquier ventana de esos años) |
| P98 | **Deuda de margen de los minoristas (FINRA, mensual desde 1997, planilla pública) → S&P 500:** cada fin de mes, con el último dato publicado (se usa el del mes m−2), si la variación de 12 meses de la deuda de margen está en el 20% más alto de los 10 años previos, la letra el mes siguiente; si no, SPY; control = mismos meses al azar con igual frecuencia; costo 0,05% por cambio; descubrimiento 1998-2011, reserva 2012-26. | Flujos / apalancamiento (escalera B) | El apalancamiento minorista que crece rápido marca euforia y deja al mercado expuesto a ventas forzadas (llamadas de margen) cuando cae. Es un dato de posicionamiento, no el precio. Mensual, un ETF, entra con $500. Nunca medido (grep margin/FINRA: 0). Riesgo: la deuda de margen sube CON el precio ⇒ puede ser momentum disfrazado; la URL de FINRA cambia. | medio día | ❌ **NO PASA 2-dic**: Sharpe 0,24 vs 0,12 de SPY (+0,12), CI [−0,02, +0,39] cruza cero y no le gana al azar (p95 0,31); afuera solo 13% de los meses |
| P99 | **Emisión neta de acciones de las empresas (Fed Z.1 en FRED, transacciones trimestrales de acciones de empresas no financieras; id exacto a confirmar al declarar) → S&P 500:** con el último dato publicado (~10 semanas después del trimestre), si la emisión neta (relativa al valor de mercado) está sobre su mediana de 10 años, la letra; si no (recompras fuertes), SPY/VFINX; control al azar; costo 0,05%; descubrimiento 1981-2002, reserva 2003-26. | Información (escalera C) | Las empresas emiten cuando sus acciones están caras y recompran cuando están baratas (Baker & Wurgler 2000; Boudoukh et al. 2007 con recompras): es la decisión de los que más saben del valor de la empresa, no el precio. Trimestral, un ETF. Riesgo: pocos datos independientes, y el dato llega tarde. | medio día | ❌ **NO PASA 3-dic**: Sharpe 0,23 vs 0,33 del índice; peor en los 90 |
| P100 | **Prima por plazo de los bonos del Tesoro (ACM de la Fed de Nueva York, diaria desde 1961, xls público) → bonos intermedios:** cada fin de mes, si la prima por plazo a 10 años está sobre su mediana de los 10 años previos, largo VFITX (Vanguard Tesoro intermedio, Yahoo desde 1991) el mes siguiente; si no, la letra; contra VFITX siempre; costo 0,05% por cambio; descubrimiento 1992-2008, reserva 2009-26. | Premio por riesgo (escalera A) | La prima por plazo es lo que se cobra por bancarse el riesgo de tasa; cuando es alta, los bonos largos rinden más que la letra (Adrian, Crump & Moench 2013). Es un premio estructural como el funding, en otra clase de activo y casi sin correlación con cripto ⇒ sumaría a la cartera. Mensual, un ETF, entra con $500. Nunca medido (grep term premium/ACM: 0). Riesgo: 40 años de tasas bajando favorecen a los bonos en cualquier regla. | medio día | ❌ **NO PASA 3-dic**: empata con VFITX siempre (+0,01 de Sharpe), CI cruza cero |
| P101 | **Presión de cobertura en commodities (Basu & Miffre 2013) con ETFs:** cada fin de mes, con el COT público de la CFTC (martes, publicado el viernes) de oro, plata, petróleo, gas, maíz, trigo y soja, ordenar por posición neta de los comerciales (coberturistas) relativa a su interés abierto; largo las 2 donde los coberturistas están más cortos y corto las 2 donde están más largos, con los ETFs de cada una (GLD, SLV, USO, UNG, CORN, WEAT, SOYB; Yahoo, desde 2011); control = 1000 carteras al azar de 2 contra 2; costo 0,10% por lado; descubrimiento 2011-2018, reserva 2019-26. | Premio por riesgo (escalera A) | Los productores que cubren su producción PAGAN un seguro a los especuladores que toman el otro lado: es un premio estructural como el funding, en otra clase de activo. Dato de posicionamiento (COT), no el precio; COT ya se baja para P22. Mensual, 4 ETFs. Nunca medido en commodities (grep presión de cobertura: 0). Riesgo: 7 activos y ETFs con contango propio (USO, UNG) que comen el premio. | 1 día | ❌ **NO PASA 3-dic**: −0,32%/mes; la regla queda casi fija (largo oro, corto gas y trigo) |
| P102 | **"Liquidez neta" de la Fed → bitcoin (semanal):** cada jueves, con los datos H.4.1 publicados (FRED `WALCL` − `WTREGEN` − `RRPONTSYD`), si la liquidez neta subió en las últimas 4 semanas, largo BTC la semana siguiente (cierre del viernes, Binance diario/Yahoo `BTC-USD`), si no USDC/letra; contra BTC siempre; costo 0,10% por cambio; Sharpe con CI bootstrap (bloques de 4 semanas), dos mitades y control de semanas al azar; descubrimiento 2015-2021, reserva 2022-26. | Información (escalera C) | Es la tesis macro más repetida de cripto ("BTC sigue a la liquidez"); dato público de la Fed, no el precio. Si no pasa, se cierra con data propia una idea que circula mucho. Semanal, un activo, entra con $500. Nunca medido (grep WALCL/liquidez neta: 0). Riesgo: es "timing" de un solo activo con pocos ciclos de QE/QT (2-3) ⇒ pocas decisiones independientes. | medio día | ❌ **NO PASA 4-dic**: Sharpe 1,25 vs 1,29 de BTC siempre; la señal separa algo pero estar afuera cuesta lo mismo |
| P103 | **Prima del mes de dividendo (Hartzmark & Solomon 2013) en las acciones del S&P 100:** cada fin de mes, largo las acciones que pagaron dividendo en el MISMO mes del año anterior (pago esperado), corto el resto del S&P 100 (composición actual, sesgo de supervivencia declarado: afecta a las dos patas), pesos iguales; dividendos y precios ajustados de Yahoo (`events=div`); control = 1000 carteras con la misma cantidad de acciones elegidas al azar; costo 0,05% por lado; descubrimiento 2000-2012, reserva 2013-26. | Flujos (escalera B) | Los inversores que buscan dividendo compran antes de cobrarlo y empujan el precio en el mes del pago (exceso documentado ~0,4-0,5%/mes, en muchos países). Es demanda de un grupo de inversores, no un patrón de precio. Mensual, regla fija, broker de acciones sin comisión. Nunca medido (grep Hartzmark: 0). Riesgo: corto en acciones = margen; con la composición actual hay sesgo; el efecto puede haberse achicado. | 1 día | ❌ **NO PASA 4-dic**: −0,07%/mes bruto (−0,21% neto); las del mes de dividendo no rindieron más |
| P104 | **Proveer liquidez en el pool USDC/USDT de Uniswap v3 (0,01%) contra la letra:** rendimiento diario publicado del pool (DefiLlama yields, comisiones solamente, sin incentivos) en Ethereum y en una L2, neto de gas de entrar/salir y con los episodios de despegue (USDC mar-2023) marcados con el precio diario; contra la letra a 3 meses (FRED); descubrimiento hasta dic-2024, reserva 2025-26. | Premio por riesgo (escalera A) | Se cobra por dar liquidez entre dos dólares: el riesgo es que uno pierda la paridad. Es otro "premio de seguro" como HLP (P57, que pasó) pero sin apalancamiento. Prior BAJO: prestar en Aave (P50) pagó menos que la letra. Automatizable (una posición, rebalanceo raro). Nunca medido (grep uniswap: 0). Riesgo: rendimiento chico frente a la letra de 4-5% de 2023-26. | medio día | ❌ **NO PASA 4-dic**: en Ethereum +1,4%/año sobre la letra antes de gas, −2,6% después (USD 40 sobre USD 1.000) |
| P105 | **Ser la contraparte de los traders de perpetuos en Solana/Arbitrum: JLP de Jupiter (desde nov-2023) y GLP de GMX (2022-2024) contra su propia canasta:** retorno diario del token del pool (precio público de CoinGecko/DefiLlama) menos el de la canasta que tiene adentro con los mismos pesos publicados (SOL/ETH/BTC/USDC), ⇒ lo que queda es comisiones + PnL de los traders; contra la letra; descubrimiento GLP 2022-23, fuera de muestra JLP 2024-26. | Premio por riesgo (escalera A) | Es el mismo seguro que HLP (P57, pasó) pero en otro lugar y otro contrato ⇒ si pasa, reparte el riesgo de hackeo/manipulación de Hyperliquid. Automatizable (comprar el token, rebalanceo nulo). Nunca medido (grep JLP/GMX: 0). Riesgo: la canasta tiene SOL/ETH ⇒ cubrirla cuesta funding; los pesos cambian y hay que reconstruirlos. | 1 día | ❌ **NO PASA 7-dic**: el criterio de validez falló (R² 0,09 < 0,50: SOL/ETH/BTC no explican al JLP, la cobertura no cubre nada); el alfa aparente +79%/año no vale |
| P106 | **Momentum de factores (Ehsani & Linnainmaa 2022) con la biblioteca de Ken French:** cada fin de mes, de los factores mercado, tamaño, valor, rentabilidad, inversión y momentum (retornos mensuales públicos desde 1963), estar en los que rindieron > 0 en los 12 meses previos (peso igual), si no la letra; contra los 6 a peso igual siempre; costo 0,10% por cambio por factor; control = 1000 selecciones al azar con la misma cantidad; descubrimiento 1964-1993, reserva 1994-2026. | Premio por riesgo (escalera A) | Los factores cobran premios por riesgo y ese cobro es persistente (autocorrelación positiva publicada en muchos mercados) — no es un patrón del precio del activo sino de qué premio paga. Mensual, regla fija; se implementaría con ETFs de factores (IWD/IWF, MTUM, QUAL, USMV). Nunca medido (grep factor/Fama: solo menciones). Riesgo: los factores largo/corto no se pueden replicar exacto con $500 en ETFs solo largos. | medio día | ❌ **NO PASA 5-dic**: la señal separa (factor con 12m>0 rinde +0,57%/mes vs +0,10%) y le gana al azar, pero concentrarse sube la vol más que el retorno: Sharpe 1,10 vs 1,39 de los 6 siempre, CI [−0,57, −0,02]. Ver abajo |
| P107 | **Rebote de las acciones que salen del S&P 500 (flujo forzado de venta):** largo cada acción excluida por tamaño (tabla pública de cambios de Wikipedia) desde el cierre de la fecha efectiva hasta 20 ruedas después, contra SPY; se excluyen las salidas por compra/fusión; precios ajustados de Yahoo; costo 0,10% por lado; control = mismas acciones en 20 ruedas al azar del año anterior; descubrimiento 2000-2012, reserva 2013-26. | Flujo forzado (escalera B) | Los fondos índice TIENEN que vender al cierre de la fecha efectiva y el precio se recupera después (la mitad del efecto índice que sí tiene fecha pública, a diferencia de P47 que no tiene la de anuncio). Automatizable con un broker sin comisión. Nunca medido (grep exclusión: 0). Riesgo: las que quebraron no tienen precio en Yahoo ⇒ sesgo a favor; se declara y se cuenta cuántas faltan. | 1 día | ⚪ **SIN VEREDICTO 7-dic**: 19 de 28 excluidas 2000-12 no tienen precio en Yahoo (n=8 < 25); el sesgo de supervivencia lo impide, no se mide |
| P108 | **"Ángeles caídos" (fallen angels): bonos que bajan de grado de inversión a high yield, con ETF ANGL (desde abr-2012) contra HYG:** mantener ANGL corto HYG (o ANGL contra una mezcla HYG/IEF con la misma duración, declarada antes), retorno total mensual de Yahoo; costo 0,05% por lado por rebalanceo mensual; Sharpe del diferencial con CI bootstrap (bloques de 6 meses), dos mitades y beta contra SPY; descubrimiento 2012-2018, reserva 2019-26. | Flujo forzado (escalera B) | Los fondos de grado de inversión TIENEN que vender un bono cuando lo bajan de grado y el precio cae de más; después se recupera (Ambrose, Cai & Helwege 2012; Ben Dor & Xu). Es una venta por regla, no un patrón de precio. Automatizable (dos ETFs, mensual, entra con $500 solo largo ANGL). Nunca medido (grep fallen/ANGL: 0). Riesgo: ANGL tiene más duración y otra calidad que HYG ⇒ parte del diferencial es otro riesgo; por eso el control con duración igualada. | medio día | ❌ **NO PASA 7-dic**: +0,14%/mes neto, CI [−0,04, +0,39], alfa sobre SPY/IEF con CI que cruza cero |
| P109 | **Premio de reaseguro (bonos catastróficos) con el fondo SRRIX de Stone Ridge (desde dic-2013) contra la letra:** retorno total mensual (Yahoo), exceso sobre DTB3, Sharpe con CI bootstrap (bloques de 12 meses, porque los huracanes son anuales), caída máxima, y correlación con SPY y con el carry de funding (P15) para la cartera; descubrimiento 2014-2019, reserva 2020-26 (incluye el huracán Ian 2022). | Premio por riesgo (escalera A) | Se cobra por asegurar catástrofes naturales, un riesgo que no depende de la economía ni de cripto ⇒ si paga, es el diversificador ideal para la cartera de lo que pasa (todo cripto hoy). Nunca medido (grep reaseguro/cat bond: 0). Implementación: hoy existe un ETF de cat bonds (ILS, desde abr-2025); SRRIX es un fondo de intervalo (mínimos y rescates trimestrales) ⇒ se mide con SRRIX y se implementaría con el ETF. Riesgo: 6 años de descubrimiento con pocos eventos grandes; comisión del fondo alta (ya va neta en el precio). | medio día | ❌ **NO PASA 8-dic**: exceso −0,38%/mes (−4,5%/año), CI [−0,90, −0,01], −29% de caída en 2017 (Harvey/Irma/María) |
| P110 | **Compras de insiders (Formulario 4 de la SEC) en el S&P 500, corte transversal mensual:** con los "Insider Transactions Data Sets" trimestrales públicos de la SEC (desde 2006), cada fin de mes largo las acciones del S&P 500 (composición actual, sesgo declarado) con ≥2 directivos distintos COMPRANDO en el mercado (código P) en los últimos 3 meses, contra el promedio del resto; precios ajustados de Yahoo; costo 0,05% por lado; control = mismas cantidades al azar; descubrimiento 2006-2015, reserva 2016-26. | Información (escalera C) | Los directivos saben más que el mercado de su propia empresa y comprar con plata propia (no vender, que se hace por mil motivos) es la señal publicada más robusta (Lakonishok & Lee 2001; Cohen, Malloy & Pomorski 2012, "compras en racimo"). Es información que el precio todavía no tiene. Automatizable (datos públicos, reglas fijas, broker sin comisión). Nunca medido (grep insider: 0). Riesgo: en acciones grandes el efecto es más chico que en las chicas; bajar y parsear los datos de la SEC lleva tiempo. | 1-2 días | ❌ **NO PASA 8-dic**: +0,57%/mes neto pero CI [−0,01, +1,28] cruza cero y la 2ª mitad da −0,14% |
| P111 | **Carry de funding en dYdX v4 (otro exchange para el carry de P15/P21):** con el histórico horario público del indexer de dYdX (`/v4/historicalFunding/{market}`, desde nov-2023), la MISMA regla de P15 (estar corto perpetuo + largo spot en Binance cuando el funding de 7 días > umbral de P15, costos de P15 + 0,05% de puente/retiro), los 10 mercados más líquidos; contra la letra; descubrimiento nov-2023 → dic-2024, reserva 2025-26. | Premio por riesgo (escalera A), misma lógica en otro venue | El carry pasó en Binance y Hyperliquid (P15, P21-A): repartirlo en un tercer exchange descentralizado baja el riesgo de contraparte, que es la cola principal de la cartera. Nunca medido (grep dydx: 0). Riesgo: menos historia (2 años) y funding de dYdX puede ir muy pegado al de Binance ⇒ se reporta la correlación; si es ~1 no suma diversificación. | medio día | ❌ **NO PASA en la reserva 8-dic**: descubrimiento PASA (+9,5%/año, CI [+6,6, +13,0], 9/9 monedas) pero 2025-26 da +0,69%/año (tasa libre 3,97%), igual que Binance (+0,43%): el premio se fue |
| P112 | **Escisiones (spin-offs) de empresas del S&P 500:** largo la empresa hija desde el cierre del 1er día de cotización hasta 60 ruedas, contra SPY; lista de spin-offs 2000-2026 desde Wikipedia con precios de Yahoo; costo 0,10% por lado; control = mismas hijas en ventanas al azar el año posterior; descubrimiento 2000-2012, reserva 2013-26. | Flujo forzado (escalera B) | Los fondos que tenían la madre reciben la hija y muchos NO pueden o no quieren tenerla (otro tamaño, otro estilo) ⇒ venta forzada en las primeras semanas y rebote (Cusatis, Miles & Woolridge 1993; McConnell & Ovtchinnikov 2004). Automatizable (broker sin comisión). Nunca medido (grep spin-off: 0). Riesgo: sesgo de supervivencia como en P107 (hijas deslistadas sin precio en Yahoo ⇒ se cuenta cuántas faltan; n<25 = sin veredicto). | 1 día | en cola (nueva 7-dic). ⛔ **SIN DATOS 9-dic**: la única lista gratis de escisiones con fecha (cambios del S&P 500 en Wikipedia) trae ~20 hijas en 2007-2019 (varias deslistadas, sin precio en Yahoo) ⇒ por debajo de n=25 por construcción; se contó antes de mirar retornos |
| P113 | **Interés corto (short interest) de FINRA como señal en el S&P 500:** con los archivos públicos de FINRA (dos veces por mes, desde 2007), cada quincena largo el 10% de acciones con MENOR short interest/float contra el 10% de MAYOR (y solo la pata larga contra SPY); precios de Yahoo; costo 0,05% por lado; control = deciles al azar; descubrimiento 2007-2015, reserva 2016-26. | Información (escalera C) | Los que venden en corto son de los inversores mejor informados (Boehmer, Jones & Zhang 2008): es información que el precio todavía no tiene. Nunca medido (grep short interest: 0). Riesgo: FINRA publica el archivo ~7 días después ⇒ se usa solo desde la fecha de publicación; composición actual del S&P 500 (sesgo declarado); si los archivos históricos no se bajan sin cuenta ⇒ "sin datos". | 1 día | en cola (nueva 7-dic). ❌ **NO PASA 9-dic**: FINRA gratis arranca en dic-2017; largo−corto por días para cubrir −0,17%/quincena neto, no le gana al azar |
| P114 | **Premio de la curva de futuros del VIX (ETF corto de volatilidad) con control de riesgo:** SVXY (desde oct-2011, con el cambio de apalancamiento de feb-2018 ya en el precio ajustado) contra la letra, y la versión solo cuando la curva está en contango (VIX3M/VIX > 1 el día anterior); Sharpe, caída máxima y peor mes con CI bootstrap; descubrimiento 2011-2018, reserva 2019-26 (incluye 2020 y 2022). | Premio por riesgo (escalera A) | Quien está corto vol cobra el roll de la curva en contango (Simon & Campasano 2014). No es P91 (varianza del S&P por opciones) sino el seguro de la curva de futuros. Automatizable (1 ETF, regla diaria). Riesgo de cola catastrófico (feb-2018: −90% en un día) ⇒ el criterio incluye peor mes y con capital chico se reporta el peor caso en USD. Nunca medido (grep VXX/SVXY: 0). | medio día | en cola (nueva 7-dic). ❌ **NO PASA 9-dic**: +4,0%/mes sobre la letra pero es bolsa apalancada (beta 3 con SPY, alfa con CI que cruza cero); el filtro sí evitó el −83% de feb-2018 |
| P115 | **Prima de las obligaciones convertibles (ETF CWB contra SPY + bonos):** retorno total mensual de CWB (desde 2009) menos una mezcla de SPY e IEF con los betas estimados solo en descubrimiento; alfa neto con CI bootstrap en bloques de 6 meses y dos mitades; costo 0,05% por lado; descubrimiento 2009-2017, reserva 2018-26. | Premio por riesgo (escalera A) | Las convertibles se emiten baratas (los emisores pagan una prima de iliquidez y complejidad por la opción) y los fondos tradicionales no las pueden comprar. Es un seguro de complejidad, no un patrón de precio. Automatizable (1 ETF). Nunca medido (grep convertible: 0). Riesgo: el alfa es chico y el ETF cobra 0,4% (ya neta en el precio). | medio día | en cola (nueva 7-dic). ❌ **NO PASA 9-dic**: alfa sobre SPY+IEF −0,03%/mes, CI cruza cero |
| P116 | **Premio de las acciones preferentes (ETF PFF, desde mar-2007) sobre bonos corporativos de grado de inversión (LQD):** retorno total mensual de PFF menos el de LQD, con regresión sobre SPY e IEF (alfa neto); costo 0,05% por lado; descubrimiento 2007-2016, reserva 2017-26 (incluye 2020 y 2022). | Premio por riesgo (escalera A) | Las preferentes rinden más que la deuda de la misma empresa porque son subordinadas y los bancos las emiten por regla de capital ⇒ se cobra un premio de subordinación y de complejidad que muchos fondos no pueden tener. Nunca medido (grep preferred/PFF: 0). Automatizable (2 ETFs, mensual). Riesgo: 2008-09 y mar-2020 caen muy fuerte (caída máx se reporta). | medio día | en cola (nueva 8-dic). ❌ **NO PASA 10-dic**: PFF−LQD cubierto con SPY+IEF −0,26%/mes, CI cruza cero; sin cubrir PFF−LQD = 0 |
| P117 | **Préstamos bancarios apalancados (ETF BKLN, desde mar-2011) contra la letra y contra HYG:** exceso mensual sobre DTB3, alfa neto sobre SPY e IEF; Sharpe y caída máxima con CI bootstrap (bloques de 6 meses); descubrimiento 2011-2018, reserva 2019-26. | Premio por riesgo (escalera A) | Tasa FLOTANTE + deuda senior garantizada: cobra el spread de crédito sin riesgo de duración (P100 mostró que la prima de plazo en Tesoros no paga; el crédito es otro premio). Nunca medido (grep BKLN/leveraged loan: 0). Automatizable (1 ETF). Riesgo: liquidación en estrés (mar-2020, ETF diario sobre activo ilíquido) ⇒ peor mes declarado. | medio día | en cola (nueva 8-dic). ❌ **NO PASA 10-dic**: alfa sobre SPY+IEF −0,08%/mes, rinde menos que HYG |
| P118 | **Baja volatilidad / "apuesta contra el beta" con ETFs (USMV y SPLV contra SPY, desde 2011-12):** mensual, largo ETF de baja vol apalancado a beta 1 contra SPY (beta de descubrimiento) ⇒ alfa neto de la regresión sobre SPY con CI bootstrap; costo 0,05% por lado en las dos patas; descubrimiento 2012-2018, reserva 2019-26. | Premio por riesgo (escalera A) | Las acciones de beta alto rinden menos de lo que el CAPM predice porque los que no pueden apalancarse las sobrepagan (Frazzini & Pedersen 2014): es una restricción de financiamiento, no un patrón de precio. Nunca medido (grep BAB/SPLV/USMV: 0). Automatizable. Riesgo: es una apuesta de factor muy conocida y crowded; el alfa puede estar ya arbitrado. | medio día | en cola (nueva 8-dic). ❌ **NO PASA 10-dic**: +0,35%/mes, mitades positivas, pero CI95 [−0,05%, +0,72%] cruza cero |
| P119 | **Reconstitución anual del Nasdaq-100 (flujo forzado con fecha FIJA):** las altas se anuncian el 2do viernes de diciembre después del cierre y entran el lunes siguiente al 3er viernes; largo las agregadas desde el cierre del lunes posterior al anuncio hasta el cierre previo a la fecha efectiva, contra QQQ; altas de Wikipedia (tabla de cambios del Nasdaq-100) con precios de Yahoo; costo 0,10% por lado; control = mismas acciones el año siguiente en la misma ventana; descubrimiento 2007-2016, reserva 2017-2025; n<25 = sin veredicto. | Flujo forzado (escalera B) | A diferencia del S&P 500 (P47, sin fecha de anuncio), el anuncio del Nasdaq-100 tiene fecha conocida de antemano ⇒ se puede medir la ventana anuncio→efectiva sin datos pagos. QQQ y los fondos índice TIENEN que comprar. Nunca medido (grep Nasdaq-100: 0). Automatizable (regla anual fija). Riesgo: el efecto se arbitró (como el S&P, Greenwood & Sammon 2022) y n anual chico (~5-10 altas/año). | medio día | en cola (nueva 9-dic). ❌ **NO PASA 12-dic**: +0,94% neto por alta pero CI por año [−1,10, +3,06] cruza cero, no le gana al control (misma acción el año siguiente); 23 de 64 altas sin precio en Yahoo |
| P120 | **Prima del crédito privado con BDCs (ETF BIZD, desde feb-2013) sobre la letra:** exceso mensual de BIZD sobre DTB3, alfa neto de la regresión sobre SPY y HYG (betas de descubrimiento congelados para la reserva); costo 0,05% por mes; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima; descubrimiento 2013-2019, reserva 2020-26. | Premio por riesgo (escalera A) | Las BDC prestan a empresas medianas que no llegan al mercado de bonos y están obligadas a repartir ~90% de la ganancia ⇒ cobran un premio de iliquidez del crédito privado que no está en HYG (préstamo directo, no bono). Nunca medido (grep BDC/BIZD: 0). Distinto de P117 (préstamos sindicados, BKLN). Automatizable (1 ETF). Riesgo: es casi todo beta de bolsa y crédito (por eso el alfa decide) y el ETF tiene costos altos (ya netos en el precio). | medio día | en cola (nueva 9-dic). ❌ **NO PASA 11-dic**: alfa sobre SPY+HYG −0,37%/mes, CI cruza cero; BIZD es bolsa + high yield con más costo |
| P121 | **Fin del lock-up de las salidas a bolsa (oferta forzada de los internos a los ~180 días):** fechas de IPO de EE.UU. 2012-2026 desde EDGAR (prospecto 424B4, gratis) con precios de Yahoo; retorno de la acción desde 10 ruedas antes hasta 5 después del día 180, contra IWM; costo 0,10% por lado; control = mismas acciones en ventanas al azar entre el día 60 y 300; descubrimiento 2012-2019, reserva 2020-26; se cuenta cuántas IPO no tienen precio (sesgo de supervivencia, n<25 = sin veredicto). | Flujo forzado (escalera B) | Al vencer el lock-up los fondos de capital de riesgo y los empleados venden de golpe: la oferta sube en una fecha conocida y el precio cae (Field & Hanka 2001; Ofek & Richardson 2000). Nunca medido (grep lock-up: 0). Riesgo para automatizar: la jugada es VENDER (corto o put) ⇒ con capital chico solo sirve como "no comprar" o con puts; se declara antes de medir. | 1 día | en cola (nueva 9-dic). ❌ **NO PASA 14-dic (reserva)**: el descubrimiento 2012-19 PASÓ los 5 criterios (corto +1,5% neto por IPO, le gana al control), pero la reserva 2020-26 da −1,3% neto y PEOR que el control (CI [−4,9, −0,4]): los cortos de IPOs recientes sufren apretones (peor −397%) |
| P122 | **MBS de agencias (ETF MBB, desde mar-2007): premio de la opción de prepago vendida:** exceso mensual de MBB sobre la letra (DTB3), alfa neto de la regresión sobre SPY e IEF con betas de descubrimiento congelados; costo 0,05% por mes; CI bootstrap en bloques de 6 meses, dos mitades; descubrimiento 2007-2016, reserva 2017-26. | Premio por riesgo (escalera A) | Quien tiene una hipoteca puede precancelarla cuando bajan las tasas ⇒ el tenedor del MBS le vendió una opción y cobra por eso (convexidad negativa); con garantía del gobierno, no es crédito. Nunca medido (grep MBB/hipotecari: 0). Automatizable (1 ETF). Riesgo: el premio puede estar en la beta de IEF (por eso decide el alfa) y 2022 fue muy malo para MBS. | medio día | en cola (nueva 10-dic). ❌ **NO PASA 11-dic**: alfa sobre SPY+IEF +0,05%/mes, CI cruza cero, 2da mitad negativa |
| P123 | **Premio del mes de anuncio de resultados (Frazzini & Lamont 2007):** cada fin de mes, de las ~400 acciones grandes con fechas de 8-K ítem 2.02 de EDGAR (cache de P17), largo las que anunciaron hace 3 meses (se espera que anuncien este mes) y corto las que no, peso igual, mensual; precios de Yahoo; costo 0,10% por lado; control = asignación de meses al azar; descubrimiento 2010-2017, reserva 2018-26. | Premio por riesgo (escalera A) | El mes del anuncio concentra riesgo e interés de los minoristas ⇒ las acciones rinden más en los meses en que se espera el anuncio, con fecha conocida de antemano (no es la deriva post-resultados P17, que mira la sorpresa). Nunca medido (grep earnings announcement premium: 0). Automatizable (regla fija, broker sin comisión). Riesgo: composición actual (sesgo declarado) y el efecto puede ser chico frente al costo. | medio día | en cola (nueva 10-dic). ❌ **NO PASA 14-dic**: el premio existe en bruto (+0,25%/mes, le gana al control) pero la cartera rota entera cada mes y el costo lo deja en −0,08%/mes, negativo en las dos mitades |
| P124 | **Rebote de enero de los perdedores por venta fiscal (Grinblatt & Moskowitz 2004):** cada año, de las acciones del S&P 500 (composición actual, sesgo declarado), largo el decil de peor retorno desde el 1-ene hasta el 15-dic, del cierre del 3er viernes de diciembre al cierre del 10mo día hábil de enero, contra SPY; costo 0,10% por lado; control = las mismas acciones en una ventana de igual largo al azar del año siguiente; CI bootstrap por año; descubrimiento 2000-2012, reserva 2013-2025. | Flujo forzado (escalera B) | En diciembre los inversores venden lo que perdió para bajar impuestos (venta que no es información) y en enero la presión desaparece ⇒ rebote. Nunca medido (grep tax-loss/pérdidas fiscales: 0); no es una anomalía de calendario del índice (P24, P25) sino de cuáles acciones. Automatizable (regla anual fija). Riesgo: n de años chico (13 en descubrimiento) y efecto concentrado en acciones chicas que el S&P no tiene. | medio día | en cola (nueva 10-dic). ❌ **NO PASA 14-dic**: +2,9% neto por año sobre SPY con CI > 0, pero no le gana al control (las mismas acciones en otra ventana ya rinden +1,0% por el sesgo de supervivencia; diferencia CI [−0,3, +4,8]) |
| P125 | **A1 (reversión a 2σ) en perpetuos de BTC/ETH con órdenes límite (maker) en Hyperliquid, intradía:** la señal `gen_A1` tal cual (M15, banda de 2σ), entrada con orden límite en la banda (se llena solo si el precio la toca y la cruza un tick, cola pesimista), salida a H32 o por la media, costo maker 0,015% por lado + funding real; velas M15 públicas de Binance/HL 2021-26; control = mismas entradas al azar; descubrimiento 2021-2023, reserva 2024-26. | Misma lógica, otro instrumento (pedido del user 11-dic: trading con ganancia diaria) | A1 es la única señal de precio que le ganó al azar acá (Fase 3b, P9) y la mató el costo en EUR/USD; en oro/índices falló por deriva, no por costo. Cripto 24/7 con maker barato es el único lugar sin probar donde el costo es chico y hay muchos trades por día. **Prior bajo, declarado:** si no pasa, se cierra la reversión intradía en todo instrumento. | medio día | en cola (nueva 11-dic), **primera** (pedido del user). ❌ **NO PASA 11-dic**: gana 72% de las veces pero pierde −0,10%/trade neto (ya negativo ANTES del costo: selección adversa del límite); le gana al azar, no al costo ⇒ reversión intradía CERRADA en todo instrumento |
| P126 | **Carry de funding de P15 en OKX, reglas congeladas (BTC/ETH/SOL):** misma regla, umbral y costo de P15 aplicados al funding histórico de los perpetuos USDT de OKX (descarga pública de OKX; la API solo da ~3 meses ⇒ si el histórico gratis no llega a 2 años, "sin datos"); spot de OKX para la pata larga; descubrimiento = primera mitad del histórico, reserva = segunda. | Premio por riesgo (escalera A), otro exchange para lo que pasa | El carry de funding es lo único que pasó (P15/P19/P21); Bybit (P74), Deribit (P76) y dYdX (P111) ya se midieron ⇒ OKX completa los grandes y sumaría un exchange a la cartera (menos riesgo de contraparte por lugar). Automatizable con las mismas reglas. Nunca medido (grep OKX: 0 pruebas). | medio día | en cola (nueva 11-dic). ❌ **NO PASA 23-dic**: +1,9%/año contra 3,9% de la tasa libre (2022 a mediados de 2024), 1ra mitad negativa; carry en exchanges nuevos CERRADO |
| P127 | **Carry de monedas G10 (Lustig & Verdelhan 2007) con datos públicos:** cada fin de mes, de 9 monedas contra el USD (EUR, JPY, GBP, CHF, CAD, AUD, NZD, SEK, NOK), largo las 3 de tasa corta más alta y corto las 3 más baja (tasas a 3 meses de la OCDE en FRED, spot de FRED), retorno = variación del tipo de cambio + diferencial de tasas; costo 0,05% por lado + 1%/año de recargo del swap del broker (pesimista 2%); control = carteras de 3 contra 3 al azar; descubrimiento 1999-2012, reserva 2013-2026. | Premio por riesgo (escalera A) | Quien tiene las monedas de tasa alta cobra un seguro contra las crisis (pierde de golpe en 2008) ⇒ premio documentado en 40 años de datos. Nunca medido como cartera (grep carry de monedas: 0; en P22 el carry solo fue un dato del loop). Automatizable en el MT5 que AIdan ya usa (el swap ES el carry, con su costo real). Riesgo: el carry G10 rindió poco desde 2008 y con capital chico el lote mínimo pesa. | medio día | en cola (nueva 11-dic). ❌ **NO PASA 23-dic**: +0,22%/mes neto y le gana al azar, pero CI95 [−0,23%, +0,57%] cruza cero y la caída llega a 32% |
| P128 | **Rebalanceo trimestral del S&P 500 de peso igual (RSP, flujo forzado con fecha fija):** cada trimestre, de las acciones del S&P 500 (composición actual, sesgo declarado), largo el quintil que MÁS cayó contra el que más subió desde el rebalanceo anterior, del cierre 5 días hábiles antes del 3er viernes de mar/jun/sep/dic al cierre de ese viernes (cuando los fondos de peso igual compran lo que bajó y venden lo que subió); precios de Yahoo; costo 0,10% por lado; control = las mismas ventanas desplazadas 3 semanas; descubrimiento 2008-2016, reserva 2017-2026. | Flujo forzado (escalera B) | RSP y los fondos de peso igual (~USD 100.000 M) TIENEN que comprar las perdedoras y vender las ganadoras en una fecha conocida ⇒ presión de precio previsible. Nunca medido (grep RSP/peso igual: 0). Automatizable (regla trimestral fija, broker sin comisión). Riesgo: el flujo es chico frente al volumen de las grandes y el efecto puede no superar el costo. | medio día | en cola (nueva 11-dic). ❌ **NO PASA 23-dic**: +0,08%/trimestre neto, CI cruza cero, igual que la misma regla en otras semanas |
| P129 | **Prestar USDT a los traders con margen de Bitfinex (funding book `fUST`) contra la letra:** misma regla, datos y costos de P80 (velas diarias públicas `trade:1D:fUST:p30` o el plazo más largo disponible, utilización 100% cota superior y mediana como base), contra la letra a 3 meses (FRED); descubrimiento = primera mitad del histórico disponible, reserva = segunda; se reporta la correlación diaria con la tasa de `fUSD` (P80) y los episodios de pérdida de paridad de USDT como cola. | Premio por riesgo (escalera A), misma lógica en otra moneda de lo que pasó | P80 pasó con USD pero con premio chico hoy (+1%/año); en USDT piden prestado más los apalancados de cripto (los perpetuos se marginan en USDT) ⇒ la tasa puede ser más alta y sumaría a la cartera de lo que pasa (P19/P21-A/P57/P80). Nunca medido (grep fUST: 0). Riesgo: la tasa más alta puede ser solo el pago por el riesgo de USDT (depeg), y la correlación con fUSD puede ser ~1 (no diversifica). | 2 h | en cola (nueva 12-dic). Ojo (23-dic): AIdan 2 ya midió una variante (`prestar_usdt`: cambiar a la moneda que más paga; no pasó, 6,0% contra 7,4% de solo USD). Queda la pregunta de USDT solo contra la letra ✅ **PASA 25-dic (desc. + reserva)**, pero la reserva da solo +0,96%/año sobre la letra y es casi la misma pieza que prestar USD (mismo exchange); el pesimista de la reserva es −1,1% |
| P130 | **Carry del peso argentino en dólares (plazo fijo a 30 días contra el dólar contado con liquidación):** cada mes, plazo fijo en pesos a la tasa publicada por el BCRA (API pública de estadísticas, tasa de depósitos a 30 días) y salida al dólar CCL implícito (GGAL.BA ×10 / GGAL de Yahoo, que es el dólar al que de verdad se sale con cepo) contra la letra de EE.UU. (FRED DTB3); costo 0,5% por la compra-venta del CCL; regla fija y versión con filtro (solo los meses en que la tasa real esperada, tasa − variación del CCL de los 3 meses previos, es positiva); CI bootstrap en bloques de 6 meses, dos mitades, peor mes en USD; descubrimiento 2003-2014, reserva 2015-2026. | Premio por riesgo (escalera A) | Quien se queda en pesos cobra por bancarse una devaluación de golpe: el carry de monedas emergentes es un premio documentado (Lustig-Verdelhan, Burnside) y el peso es la moneda que el user puede operar sin cuenta afuera, con $100 y sin broker extranjero. Nunca medido (grep plazo fijo/caución/BCRA: 0). Riesgo: las devaluaciones de 2014, 2018-19 y 2023 pueden comerse años de tasa; el CCL por ADR es un proxy (declarado). | medio día | en cola (nueva 14-dic). ❌ **NO PASA 15-dic** (corrida a pedido del user): siempre en pesos +0,04%/mes sobre la letra, CI cruza cero, 2da mitad negativa; con filtro −0,47%/mes. Un mes bueno cubre exactamente un malo (1,01), peor mes −24%, caída máx −54% |
| P131 | **Estacionalidad del corte transversal (Heston & Sadka 2008) en el S&P 500:** cada fin de mes, de las acciones del S&P 500 (composición actual, sesgo declarado igual para las dos patas, `.cache_p113`), largo el decil con mejor retorno promedio en el MISMO mes calendario de los 10 años previos y corto el peor, peso igual; costo 0,10% por lado sobre la rotación real; control = la misma regla con el mes calendario equivocado (t+1 a t+11 al azar); CI bootstrap en bloques de 6 meses; descubrimiento 2005-2015, reserva 2016-2026. | Premio por riesgo / flujos (escalera A-B) | Las acciones que rindieron bien en un mes del año tienden a repetirlo ese mismo mes (dividendos, resultados, flujos recurrentes; Keloharju et al. 2016 lo encuentran en todas las clases de activos). Nunca medido (grep Heston/estacionalidad del corte transversal: 0; P30 fue estacionalidad horaria intradía, otra cosa). Data ya bajada. Riesgo: rotación alta como P123 (que murió por costo); el criterio lo mide con la rotación real. | medio día | en cola (nueva 14-dic) ❌ **NO PASA 25-dic**: neto +0,23%/mes, CI cruza cero, pesimista negativo; el efecto existe en bruto y se lo come la rotación |
| P132 | **Reversión semanal del S&P 500 solo cuando el mercado está asustado (Nagel 2012, proveer liquidez):** cada viernes, si el VIX (`.cache_p114`) está en el 20% más alto de su historia previa, largo el decil de acciones del S&P 500 que más cayó en la semana contra el que más subió, una semana; si no, afuera; costo 0,10% por lado sobre la rotación real; control = las mismas semanas con deciles al azar y la regla en semanas de VIX bajo; CI bootstrap por bloques de 4 semanas; descubrimiento 2000-2012, reserva 2013-2026. | Flujos / liquidez (escalera B) | Cuando el miedo sube, los que proveen liquidez se retiran y el que compra lo que otros venden a la fuerza cobra caro; la reversión de corto plazo rinde varias veces más con VIX alto (Nagel 2012, RFS). No es un patrón de precio intradía: es semanal y entre acciones. Nunca medido (grep reversión semanal: 0). Automatizable (regla fija, broker sin comisión). Riesgo: rotación total cada semana activa ⇒ ~0,4% de costo por semana; solo ~10 semanas por año activas. | medio día | en cola (nueva 14-dic). Ojo (23-dic): AIdan 2 midió la versión en índices (`susto`, no pasó); esta es entre acciones, falta medir ❌ **NO PASA 25-dic**: neto +6,6%/año, CI cruza cero, y con miedo no rinde distinguiblemente más que sin miedo; caída máx −32% |
| P133 | **Bonos catástrofe (fondo SHRIX, desde feb-2013) contra la letra:** exceso mensual del retorno total sobre DTB3 y alfa sobre SPY y HYG con betas de descubrimiento congelados; costo 0,05% por mes; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima, peor mes en USD; descubrimiento 2013-2019 (incluye los huracanes de 2017), reserva 2020-26. | Premio por riesgo (escalera A) | Las aseguradoras pagan para sacarse el riesgo de huracanes y terremotos: es un seguro cuyo riesgo NO es la bolsa ni cripto, justo el otro motor que le falta a la cartera. Nunca medido (grep catástrofe/SHRIX: 0). Riesgo: es un fondo, hay que ver si se puede comprar con USD 500 desde acá (se verifica ANTES de medir; si no, el equivalente es un ETF nuevo sin historia); valuación suavizada ⇒ Sharpe inflado. | medio día | ❌ **CERRADA SIN MEDIR 25-dic: repetida**. Es el mismo premio y los mismos años que P109 (SRRIX, NO PASA 8-dic, "no se prueban otros fondos"); entró por un grep incompleto |
| P134 | **Deuda soberana emergente en dólares (ETF EMB, desde dic-2007) contra bonos del Tesoro:** exceso mensual de EMB sobre la letra, alfa sobre SPY, IEF y HYG con betas de descubrimiento congelados; costo 0,05% por mes; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima; descubrimiento 2008-2016, reserva 2017-26. | Premio por riesgo (escalera A) | Quien le presta a países emergentes cobra por el riesgo de default soberano, que muchos fondos no pueden tener por mandato de calificación. Nunca medido (grep EMB: 0; P130 fue el peso, P127 monedas G10). Automatizable (1 ETF). Prior bajo: P115-P122 mostraron que casi todos los ETFs de crédito son bolsa + tasas. | 2 h | en cola (nueva 23-dic). ❌ **NO PASA 25-dic**: alfa sobre SPY+IEF+HYG −0,29%/mes, CI95 todo negativo |
| P135 | **Curva de materias primas (ETF USCI contra DBC, desde ago-2010):** USCI elige cada mes los futuros con la curva más invertida; retorno mensual USCI − DBC, con la beta a DBC estimada en descubrimiento; costo 0,05% por lado; CI bootstrap en bloques de 6 meses, dos mitades; descubrimiento 2010-2017, reserva 2018-26. | Premio por riesgo (escalera A) | Los productores que se cubren pagan a quien les compra el futuro cuando hay escasez (Gorton, Hayashi & Rouwenhorst 2013). Distinto de P66 (adelantarse al roll de los fondos). Nunca medido (grep USCI: 0). Automatizable (2 ETFs). Riesgo: USCI cobra ~1% por año (ya neto) y las canastas no son iguales ⇒ decide el alfa, no la diferencia simple. | 2 h | en cola (nueva 23-dic). ❌ **NO PASA 25-dic**: alfa sobre DBC −0,02%/mes, CI cruza cero |
| P136 | **Fondos cerrados con descuento grande (closed-end funds, Pontiff 1995):** cada fin de mes, de una lista de ~60 fondos cerrados de bonos y acciones de EE.UU. con valor de cartera diario en Yahoo (ticker `X…X`, verificado que existe para varios desde 1999-2004), largo el quintil con el descuento más grande contra su propio promedio de 12 meses y comparado con el promedio de todos los fondos de la lista; costo 0,20% por lado (puntas anchas); control = quintiles al azar; CI bootstrap en bloques de 6 meses, dos mitades; descubrimiento 2005-2014, reserva 2015-26. | Flujos / liquidez (escalera B) | Los minoristas venden estos fondos por miedo o impuestos y el precio cae por debajo de lo que el fondo tiene adentro; los grandes no pueden arbitrarlo por tamaño ⇒ el que compra cobra el cierre del descuento. Con capital chico el tamaño no molesta. Nunca medido (grep closed-end: 0). Automatizable (mensual, solo compras). Riesgo: fondos dados de baja que faltan en la lista (sesgo, se declara) y apalancamiento adentro del fondo. | 1 día | en cola (nueva 25-dic). ❌ **NO PASA 25-dic en la reserva**: elegir los de más descuento suma (+0,15%/mes, CI > 0), pero comprarlos no le gana a bolsa + bonos (−0,12%/mes) |
| P137 | **Semana de vencimiento de opciones (Stivers & Sun 2013):** largo SPY del cierre del 2do viernes al cierre del 3er viernes de cada mes, el resto en la letra; contra tener SPY las mismas ruedas en semanas al azar del mes; costo 0,02% por lado; CI bootstrap por mes, dos mitades; descubrimiento 1993-2009, reserva 2010-26. | Flujo forzado (escalera B) | Los que vendieron opciones tienen que recomprar cobertura a medida que vencen ⇒ compra forzada con fecha fija. Distinto de P43 (Deribit) y del cambio de mes (P25). Nunca medido en acciones (grep Stivers: 0). Automatizable (12 operaciones por año). Prior bajo: publicado en 2013 y el volumen pasó a opciones de un día. | 2 h | en cola (nueva 25-dic). ❌ **NO PASA 28-dic**: +0,23%/mes neto, CI cruza cero y no le gana a otra semana del mes elegida al azar |
| P138 | **Prima de volatilidad en oro y petróleo (índices CBOE GVZ y OVX contra la volatilidad realizada de GLD y USO):** cada mes, varianza implícita a 30 días menos la realizada de los 30 siguientes, con costo de 1 punto de volatilidad (pesimista 2); media con CI bootstrap en bloques de 6 meses, peor mes y correlación con la prima del S&P 500 (VIX); descubrimiento 2008-2016, reserva 2017-26. | Premio por riesgo (escalera A) | Los productores y los que tienen oro pagan seguro; quien lo vende cobra (Trolle & Schwartz 2010). El riesgo no es la bolsa ni cripto. P91 y P114 fueron S&P y P39 cripto; oro y petróleo nunca se midieron (grep GVZ/OVX: 0). Riesgo de cola enorme (petróleo, abril 2020) ⇒ el criterio incluye el peor mes, y con USD 500-1.000 solo entra con opciones de riesgo acotado: si pasa, se mide esa versión antes de proponerla. | medio día | en cola (nueva 25-dic). ❌ **NO PASA 28-dic**: la prima existe (+2,2 puntos/mes, CI > 0) pero un solo mes malo se lleva 16 meses de ganancia (tope declarado: 12) |
| P139 | **Deuda AAA de CLO (ETF JAAA, desde oct-2020) contra la letra:** exceso mensual sobre DTB3, sin cubrir y con alfa sobre SPY y HYG (betas de descubrimiento congelados); costo 0,05% por mes; CI bootstrap en bloques de 6 meses, dos mitades, peor mes y caída máxima; descubrimiento nov-2020 → dic-2023, reserva 2024-26. | Premio por riesgo (escalera A) | Es la parte más segura de los préstamos a empresas, a tasa flotante; paga más que la letra porque es complejo y muchos fondos no lo pueden tener. Encaja como reemplazo de la letra para la plata que la cartera deja quieta. Nunca medido (grep JAAA: 0; P117 fue el préstamo entero). Automatizable (1 ETF). Riesgo: historia corta, sin una crisis de crédito adentro. | 2 h | en cola (nueva 25-dic). ❌ **NO PASA 28-dic**: +0,06%/mes neto sobre la letra, CI cruza cero y 1ra mitad negativa |
| P140 | **Acciones baratas contra caras (valor: IWD contra IWF, y chicas IWN contra IWO, desde 2000):** cada mes, retorno de la pata de valor menos la de crecimiento con la beta a SPY sacada en descubrimiento; costo 0,05% por mes; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima; descubrimiento 2000-2012, reserva 2013-26. | Premio por riesgo (escalera A) | Es el premio más documentado entre acciones (Fama y French 1993): cobra por tener empresas en problemas. Nunca medido (grep IWN/valor de acciones: 0; P26 fue valor en monedas, P106 momentum de factores). Automatizable (ETF). Prior bajo: década de 2010 muy mala, y la reserva la incluye. | 2 h | en cola (nueva 25-dic). ❌ **NO PASA 29-dic**: +0,42%/mes neto pero casi todo es 2000-02; CI cruza cero, 2da mitad negativa y caída de 28% |
| P141 | **Bonos atados a la inflación más baratos que los comunes (Fleckenstein, Longstaff y Lustig 2014; ETF TIP, desde dic-2003):** exceso mensual de TIP con alfa sobre IEF y DBC (tasas e inflación esperada), betas de descubrimiento congelados; costo 0,05% por mes; CI bootstrap en bloques de 6 meses, dos mitades; descubrimiento 2004-2014, reserva 2015-26. | Premio por riesgo / liquidez (escalera A-B) | Los TIPS se negocian menos y por eso pagan de más frente al bono común con la inflación cubierta. Nunca medido como premio (en P96 la tasa real fue señal para el oro). Automatizable (1-2 ETF). Riesgo: el premio puede ser solo inflación sorpresa de 2021-22. | 2 h | en cola (nueva 25-dic). ❌ **NO PASA 29-dic**: −0,05%/mes neto, falla los 6 criterios |
| P142 | **Carry de P15 prestando además la moneda (fondos `fBTC` y `fETH` de Bitfinex):** la pata comprada del carry se presta a la tasa pública de Bitfinex en vez de quedar quieta ⇒ se cobra funding del perpetuo + interés de la moneda; regla de P15 congelada, tasas diarias públicas como en P80 (100% prestado de cota y 70% pesimista, comisión 15%); se compara con P15 solo y con la letra; descubrimiento = primera mitad del histórico, reserva = segunda. | Premio por riesgo (escalera A), mejora de una pieza actual | El carry quedó por debajo de la letra; si la moneda que ya se tiene cobra algo, sube sin tomar otra apuesta de precio. Nunca medido (grep fBTC/fETH: 0; P48 y P52 usaron staking). Automatizable. Riesgo: las tasas de BTC/ETH suelen ser casi cero, y suma el riesgo de Bitfinex a la pata de Binance. | medio día | en cola (nueva 25-dic). ❌ **NO PASA 29-dic en la reserva**: prestar la moneda suma +0,21%/año (pedía 0,50%) y el total queda 1,1%/año debajo de la letra |
| P143 | **Cóndor de hierro mensual del S&P 500 (índice CBOE CNDR, desde jun-1986; historia pública en CSV de Cboe):** vende un put y un call lejanos y compra otros más lejanos, con la plata en letras; exceso mensual sobre DTB3 y alfa sobre SPY (beta de descubrimiento congelado); costo 0,10% por mes (cuatro patas), pesimista 0,20%; CI bootstrap en bloques de 6 meses, dos mitades, peor mes contra 12 meses de ganancia media; descubrimiento 1990-2008, reserva 2009-26. | Premio por riesgo (escalera A) | Cobra el seguro de volatilidad con la pérdida máxima fijada de antemano: es la versión sin cola abierta de P88 (put cubierto, NO PASA), P16 y P114 (SVXY). Nunca medido (grep cóndor/CNDR: 0). Automatizable y entra con USD 500-1.000 usando opciones chicas (XSP o SPY). Prior bajo: comprar la protección se come buena parte del premio, y el índice no descuenta puntas. | 2 h | en cola (nueva 28-dic). ❌ **NO PASA 29-dic por la cola**: +0,30%/mes neto, cumple 5 de 6, pero un mes malo se lleva 29 meses de ganancia (tope 12) |
| P144 | **Ofertas de recompra con prioridad para lotes chicos (odd-lot tender offers):** cuando una empresa ofrece recomprar sus acciones a un precio mayor al de mercado, muchas aceptan enteras las tenencias de menos de 100 acciones, sin prorrateo; comprar hasta 99 al cierre siguiente al anuncio y entregarlas; lista desde los formularios SC TO-I de la SEC (solo los que digan "odd lots"), 2005-2026; ganancia por oferta en USD y en %, con costo de puntas 0,3% y el caso de oferta retirada o rematada en el mínimo del rango; CI bootstrap por oferta; descubrimiento 2005-2015, reserva 2016-26. | Flujo forzado (escalera B) | Es de las pocas ventajas que existen SOLO para capital chico: un fondo no puede usarla porque el tope son 99 acciones. Nunca medido (grep tender/odd lot: 0). Riesgo: pocas por año, ganancia chica en dólares, precios de empresas dadas de baja difíciles de conseguir (sesgo), y hay que ver si el bróker del user permite entregar en la oferta. **Antes de declarar:** confirmar que la SEC responde (el 28-dic el índice completo dio 403) y contar cuántas ofertas hay. | 1-2 días | en cola (nueva 28-dic). ⏸️ **Salteada 29-dic**: el buscador de la SEC responde (152 documentos en 2010), pero los documentos con el precio de cada oferta exigen declarar un contacto; no se puso el mail de Matías ni uno falso. Vuelve si él quiere dar un contacto |
| P145 | **Deuda corporativa ultracorta (ETF MINT, desde nov-2009) contra la letra:** exceso mensual sobre DTB3 sin cubrir, con alfa sobre SPY y HYG (betas de descubrimiento congelados); costo 0,02% por mes, pesimista 0,05%; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima mejor que −3%; descubrimiento 2010-2017, reserva 2018-26 (incluye marzo de 2020). | Premio por riesgo (escalera A) | Paga un poco más que la letra por crédito y liquidez a menos de un año; sería el lugar para la plata quieta de la cartera. Distinto de P139 (CLO) y con una crisis adentro, que era lo que a JAAA le faltaba. Nunca medido (grep MINT/ultracorta: 0). Automatizable (1 ETF). Riesgo: el premio es de décimas por año y puede no pagar ni el costo. | 2 h | en cola (nueva 28-dic). ❌ **NO PASA 29-dic en la reserva**: +0,07%/mes hasta 2017, 0,00% desde 2018 y caída de 3,7% |
| P146 | **Bonos cortos apalancados contra bonos largos (apuesta contra la duración, Frazzini & Pedersen 2014):** cada mes, Tesoro a 2 años apalancado hasta igualar el riesgo del de 10 años, menos el de 10 (retornos armados con los rendimientos diarios DGS2 y DGS10 de FRED, desde jun-1976); razón de riesgo con los 36 meses previos; financiación a la letra + 0,30% por año, pesimista + 1%; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima; descubrimiento 1979-2002, reserva 2003-26 (y ahí también con SHY e IEF). | Premio por riesgo (escalera A) | El que no puede apalancarse compra bonos largos para ganar más y los encarece; el bono corto paga más por unidad de riesgo. Es el caso más fuerte del paper y nunca se midió acá (P86 sectores, P68 cripto, P118 acciones). Riesgo: hace falta apalancarse ~4 veces, y el costo de financiarse con cuenta chica puede comerse todo ⇒ por eso el pesimista es duro. | medio día | en cola (nueva 29-dic). ❌ **NO PASA 29-dic en la reserva**: +0,21%/mes en 1979-2002, −0,17%/mes desde 2003 con caída de 41% |
| P147 | **Vault LLP de Lighter contra la letra (el HLP de otro exchange):** retorno diario desde el precio de la cuota que publica la API de Lighter (sin cuenta), menos DTB3; primeros 60 días afuera; CI bootstrap en bloques de 30 días, dos mitades, peor día, caída máxima y correlación mensual con HLP; descubrimiento mar-2025 → dic-2025, reserva 2026. | Premio por riesgo (escalera A) | HLP es la única pieza que hoy paga bien, y todo su riesgo es un solo exchange. LLP cobra por lo mismo (ser la contraparte y liquidar) en otro lugar: repartiría ese riesgo. Nunca medido (grep Lighter/LLP: 0). **Verificado 29-dic:** la API responde con 713 precios diarios desde el 17-ene-2025. **Ya visto (declarado):** el rendimiento que anuncia hoy, ~17% anual. Riesgos: historia corta, exchange nuevo, puede tener cupo o plazo de salida (ver antes de declarar). | 2 h | en cola (nueva 29-dic). ❌ **NO PASA 30-dic por la cola**: pagó mucho en 2025, pero el 11-oct perdió 5,3% en un día (tope 2%). Además, para entrar hay que tener LIT en staking |
| P148 | **Letra sintética con opciones ("box spread", ETF BOXX, desde dic-2022) contra la letra:** exceso mensual sobre DTB3 y sobre el ETF BIL, neto de 0,02% por mes, pesimista 0,04%; CI bootstrap en bloques de 3 meses, dos mitades, peor mes, caída máxima mejor que −0,5%; descubrimiento ene-2023 → dic-2024, reserva 2025-26. | Premio por liquidez (escalera A-B) | Prestar con opciones del S&P 500 paga un poco más que la letra porque la letra se paga cara por ser casi dinero (van Binsbergen, Diamond & Grotteria 2022). Sería el lugar para la plata quieta de la cartera, sin riesgo de crédito de empresas (lo que hizo caer a P139). Nunca medido (grep BOXX/box: 0). Riesgo: son décimas por año y la historia es corta; el ETF es muy estable, así que alcanza para distinguirlo. | 2 h | en cola (nueva 29-dic). ❌ **NO PASA 30-dic**: rinde 0,035% por mes MENOS que la letra; apenas empata con el fondo de letras BIL |
| P149 | **Bono del Tesoro a tasa flotante (ETF USFR, desde feb-2014) contra la letra:** exceso mensual sobre DTB3 y sobre el ETF BIL, neto de 0,01% por mes, pesimista 0,03%; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima mejor que −0,3%; descubrimiento mar-2014 → dic-2019, reserva 2020-26. | Premio por liquidez (escalera A-B) | El flotante a 2 años paga la tasa de la letra más un margen porque se negocia menos (Hartley & Jermann 2024), con el mismo deudor y casi sin riesgo de tasa. Sería el lugar para la plata quieta: P139 y P145 fallaron por el riesgo de empresas, que acá no existe. Nunca medido (grep USFR/flotante: 0). Riesgo: son centésimas por mes, y la comisión del ETF (0,15% por año) puede comérselo. | 2 h | en cola (nueva 29-dic, 2da corrida). ❌ **NO PASA 30-dic**: −0,013% por mes contra la letra; el margen del flotante no cubre la comisión del fondo |
| P150 | **Hipotecas apalancadas (ETF REM de mortgage REITs, desde may-2007):** exceso mensual sobre DTB3 con alfa sobre SPY, IEF y HYG (betas de descubrimiento congelados); costo 0,05% por mes, pesimista 0,10%; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima, peor mes contra 12 meses de ganancia; descubrimiento jun-2007 → dic-2015, reserva 2016-26. | Premio por riesgo (escalera A) | Cobran la diferencia entre la hipoteca y el financiamiento corto, con el riesgo de prepago adentro (Gabaix, Krishnamurthy & Vigneron 2007). P122 midió la hipoteca sin apalancar; esto es el premio amplificado, comprable con USD 20. Nunca medido (grep mREIT: 0). Prior bajo: cayeron mucho en 2008 y en marzo de 2020, y la tasa corta subió en 2022. | 2 h | en cola (nueva 29-dic, 2da corrida). ❌ **NO PASA 1-ene**: −1,12%/mes cubierto, falla los 6; sin cubrir pierde y cayó 72% |
| P151 | **Fondos cerrados de bonos municipales a fin de año (venta fiscal, Starks, Yong & Zheng 2006):** comprar a mediados de diciembre y vender a fines de enero una lista fija de fondos municipales (los del cache de P136 más los que tengan historia), contra el mismo período de MUB y contra ventanas iguales en otros meses; costo 0,30% ida y vuelta, pesimista 0,60%; unidad = un año; prueba exacta por permutación de meses y % de años ganados; descubrimiento 2003-2014, reserva 2015 → ene-2026. | Flujo forzado (escalera B) | Los tenedores son personas que venden en diciembre para descontar impuestos, sin mirar el precio, y en enero rebota: vendedor obligado con fecha fija. Distinto de P124 (acciones) y de P136 (nivel del descuento, sin calendario). Nunca medido (grep municipal: 0). Riesgo: una sola operación por año, así que la muestra es chica (12 y 12), y lista de fondos vivos hoy. | medio día | en cola (nueva 29-dic, 2da corrida). ❌ **NO PASA 1-ene en la reserva**: +4,9% por operación hasta 2014, +0,3% desde 2015 y no se distingue de otro mes |
| P152 | **Carry de funding en ORO (PAXG spot comprado, perpetuo de PAXG vendido; Binance desde 27-mar-2025, Hyperliquid desde 6-abr-2025):** las reglas congeladas de P15, exceso diario sobre la letra con costos de P15, pesimista el doble; CI bootstrap en bloques de 30 días, dos mitades, peor diferencia entre spot y perpetuo, correlación mensual con el carry de BTC/ETH; descubrimiento abr-2025 → mar-2026 en Binance, reserva abr → dic-2026 y Hyperliquid entero como fuera de muestra. | Premio por riesgo (escalera A) | Los que compran oro apalancado pagan por la posición, y no son los mismos que compran cripto: podría ser otro motor con la misma mecánica ya armada. Nunca medido (grep PAXG/XAU perpetuo: 0). **Verificado 30-dic:** las dos API dan el funding desde esas fechas (solo la primera). Riesgo: historia corta, un solo año fuerte del oro, el emisor de PAXG, y la profundidad del spot. | medio día | en cola (nueva 30-dic). ❌ **NO PASA 1-ene**: el carry da +0,5%/año contra 4,0% de la letra |
| P153 | **Vault de USDC de Gains Network en Arbitrum (contraparte de los que operan FX, acciones y cripto apalancados) contra la letra:** retorno diario desde el precio de la cuota (`pricePerShare` de DefiLlama, que incluye las pérdidas), menos letra y 1% por año, pesimista 3%; CI bootstrap en bloques de 30 días, dos mitades, caída máxima mejor que −5%, peor día mejor que −2%, correlación mensual con HLP; descubrimiento may-2024 → sep-2025, reserva oct-2025 → dic-2026. | Premio por riesgo (escalera A) | Cobra comisiones y lo que pierden los que operan, con mucho de FX y acciones, no solo cripto. Distinto de P105 (JLP y GLP llevan BTC y ETH adentro; este es solo USDC). Nunca medido (grep Gains/gUSDC: 0). **Verificado 30-dic:** 939 días desde el 28-may-2024. Riesgo: vault chico (USD 2,4 millones), contrato, y salida con espera de varios días (confirmar antes de declarar). | 2 h | en cola (nueva 30-dic) |
| P154 | **Prestar USD a 120 días en Bitfinex en vez de a corto plazo (velas `fUSD:p120`, desde 6-nov-2020):** diferencia por año entre prestar a 120 días a la tasa del día y renovar corto como P80, mismas comisiones y uso, y también contra la letra; tramos sin superponer; CI bootstrap por tramo, dos mitades, pesimista con el préstamo devuelto antes de tiempo; descubrimiento nov-2020 → dic-2023, reserva 2024-26. | Premio por riesgo (escalera A) | El que pide a 120 días paga por asegurarse la tasa, y el que presta corto queda atado a que baje. Mejoraría la pieza 2 de la cartera sin sumar otro exchange. Nunca medido (P80 fue solo corto; grep 120 días: 0). **Verificado 30-dic:** 2.246 velas. Riesgo: el que pidió puede devolver antes, que pasa justo cuando la tasa baja; la plata queda más tiempo expuesta al exchange. Es el mismo motor: mejora, no diversifica. | medio día | en cola (nueva 30-dic) |
| P155 | **Bonos de agencias de EE.UU. (ETF AGZ, desde nov-2008) contra bonos del Tesoro del mismo plazo (IEI):** exceso mensual cubierto con IEI y SPY (betas de descubrimiento congelados), neto de 0,03% por mes, pesimista 0,06%; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima; descubrimiento 2009-2016, reserva 2017-26. | Premio por liquidez (escalera A-B) | Tienen casi el mismo respaldo que el Tesoro pero se negocian menos, y pagan un poco más por eso (Longstaff 2004). Nunca medido (grep AGZ/agencias: 0; P122 son hipotecas, con riesgo de prepago). **Verificado 30-dic:** solo fechas. Prior bajo: décimas por año, y hay que vender IEI para aislarlo. | 2 h | en cola (nueva 30-dic) |
| P156 | **Deuda emergente en moneda local (ETF EMLC, desde jul-2010):** exceso mensual sobre DTB3 con alfa sobre SPY, IEF y HYG (betas de descubrimiento congelados); costo 0,05% por mes, pesimista 0,10%; CI bootstrap en bloques de 6 meses, dos mitades, peor mes contra 12 meses de ganancia, caída máxima; descubrimiento ago-2010 → dic-2017, reserva 2018-26. | Premio por riesgo (escalera A) | Paga tasas altas por el riesgo de que esas monedas se devalúen. P134 midió la deuda emergente en dólares, que no tiene ese riesgo; P127 midió carry de monedas solo entre países ricos. Nunca medido (grep EMLC/moneda local: 0). **Verificado 1-ene:** solo fechas. Automatizable con USD 25. Prior bajo: el dólar fuerte se comió la tasa muchos años. | 2 h | en cola (nueva 1-ene) |
| P157 | **Préstamos a empresas cripto con garantía (syrupUSDC de Maple) contra la letra:** retorno diario desde el precio de la cuota en USD (DefiLlama, incluye pérdidas y desvíos del precio), menos DTB3 y 1% por año, pesimista 3%; CI bootstrap en bloques de 30 días, dos mitades, peor día, caída máxima, correlación mensual con HLP y Bitfinex; primera mitad de la historia como descubrimiento, segunda como reserva. | Premio por riesgo (escalera A) | El que pide es una empresa de trading, no un minorista: paga por crédito, no por apalancarse en un perpetuo. Distinto de P50 (Aave), P61 (sUSDe) y P62 (Sky). Nunca medido (grep Maple/syrup: 0). **Verificado 1-ene:** hay precio desde jun-2024, pero con huecos (192 días en la primera bajada; antes de declarar, ver si la cuota se lee directo del contrato). Riesgos: impago, contrato, y espera para salir. | medio día | en cola (nueva 1-ene) |
| P158 | **Bonos municipales contra el Tesoro (ETF MUB contra IEF, desde sep-2007):** exceso mensual de MUB cubierto con IEF, SPY y HYG (betas de descubrimiento congelados), neto de 0,03% por mes, pesimista 0,06%; CI bootstrap en bloques de 6 meses, dos mitades, caída máxima; descubrimiento oct-2007 → dic-2015, reserva 2016-26. | Premio por liquidez (escalera A-B) | Se negocian poco y los tienen personas que venden todas juntas cuando caen (marzo de 2020, 2022); el que aguanta cobraría por eso. Nunca medido solo (P151 fue el calendario de los fondos cerrados). **Ya visto:** los retornos de MUB solo en las ventanas de diciembre y enero de P151. **Prior bajo:** pagan menos que el Tesoro porque allá no tributan, y Matías no aprovecha esa ventaja. | 2 h | en cola (nueva 1-ene) |
| P15b | **Rotación del carry de funding a las K=3 monedas que más pagan** (sobre P15). | Cambio sobre lo que pasó | Varias monedas pasan mucho tiempo afuera y esa plata rinde 0; concentrar en las que más pagan la usaría mejor. | medio día | ❌ **NO PASA 23-oct**: +0,21%/año sobre P15, CI cruza cero, y últimos 12 meses −0,9%. Ver abajo |

## Lo medido por esta línea

### 9 Oct 2026 — P0 control positivo: el arnés FUNCIONA (`tools/control_positivo_arnes.py`)

Mismas piezas del arnés de Fase 2 (importadas), señales de un oráculo que acierta la dirección a 3
velas con probabilidad q. 6 pares M15, n=4.800, perfil vivo (SL 15 / TP 60 / 3 velas).

| q (acierto) | neto/trade | CI95 | veredicto |
|---|---|---|---|
| 0,50 (sin edge) | −0,93p | [−1,25, −0,60] | NO PASA ✔ |
| 0,52 | −0,27p | [−0,60, +0,07] | NO PASA |
| 0,55 | −0,01p | [−0,35, +0,33] | NO PASA |
| 0,60 | +0,47p | [+0,13, +0,80] | PASA ✔ |
| 0,70 | +2,33p | | PASA |
| 1,00 | +6,59p | | PASA ✔ |

Lectura: **el arnés no tiene sesgo a favor ni en contra** (q=0,50 da exactamente el costo, q≥0,60
pasa). Los NO PASA de Fases 2-6 valen como medición. Lo que muestra además: **en EURUSD M15 hace
falta acertar ~55% de las direcciones a 45 min solo para empatar el costo**. Ningún método que
probamos llega a eso. Por eso P1 (instrumentos donde el costo es 6-10x más chico) pasa a ser la
próxima: ahí la misma precisión que hoy pierde podría empatar o ganar.

### 9 Oct 2026 — screen de costo vs rango por instrumento (read-only, velas MT5, sesión 08-17 UTC)

Costo = spread mediano guardado en la vela (mínimo de la barra ⇒ cota optimista, pareja para todos) +
comisión ICMarkets Raw (FX 0,7 pip/lote RT; oro $0,07/oz; índices y petróleo sin comisión).
EURUSD muestra spread 0 en las velas; el real medido por TCA es 0,10p ⇒ costo ≈0,8p.

| Instr. | costo | rango M15 | ATR H1 | ATR D1 | costo/M15 | costo/H1 | costo/D1 |
|---|---|---|---|---|---|---|---|
| EURUSD | 0,8p | 5,2p | 7,8p | 55p | **~15%** | ~10% | 1,5% |
| GBPUSD | 0,8p | 6,9p | 10,2p | 74p | 11,6% | 7,8% | 1,1% |
| USDJPY | 0,7p | 9,0p | 16,5p | 88p | 7,8% | 4,2% | 0,8% |
| XAUUSD | $0,12 | $8,2 | $15,1 | $97,7 | **1,5%** | 0,8% | 0,12% |
| US500 | 0,5 | 6,5 | 10,7 | 80 | 7,7% | 4,7% | 0,6% |
| USTEC | 0,9 | 40 | 67 | 461 | **2,3%** | 1,3% | 0,2% |
| US30 | 1,2 | 52 | 77 | 582 | 2,3% | 1,6% | 0,2% |
| DE40 | 0,5 | 33 | 47 | 335 | **1,5%** | 1,1% | 0,15% |
| XTIUSD | 0,02 | 0,39 | 0,63 | 3,21 | 5,1% | 3,2% | 0,6% |

Lectura: no dice que el detector gane en oro. Dice que **el costo que se comió el edge de ~0,5p
sobre el azar en A1 (Fase 3b) sería 6-10x más chico** en oro/índices. Es el hueco más grande sin
medir. Ojo para la cuenta: lote mínimo 0,01 en XAUUSD = 1 oz ⇒ SL de $8 = $0,08 de riesgo; en
índices 0,1 lote ⇒ $1/punto. Ambos permiten respetar el 1% con $600, al revés que el D1 de EURUSD.
Spread de oro/índices se ensancha fuera de sesión y en datos: medirlo con el spread REAL del
release como hace `score_calendar_play`.

Script: scratch `cost_screen2.py` (sin MT5 no corre; pasarlo a `tools/` si P1 avanza).

### 10 Oct 2026 — P1 `structure` en oro e índices: NO PASA, peor que el azar (`tools/backtest_p1_instrumentos.py`)

Criterio `docs/p1_otro_instrumento_criterio.md` (commit `50c06a8`, antes de medir). Velas M15 2020-2026 (150k por
instrumento), perfil vivo de M15 en **pseudo-pips** (rango M15 mediano normalizado al de EURUSD = 5,30p), sesión
london, spread de la vela (cota optimista) + comisión Raw.

| Instr. | n | neto/trade | costo (pp) | control mediana |
|---|---|---|---|---|
| EURUSD (ancla) | 76.104 | −0,92 | 0,80 | −0,83 |
| XAUUSD | 76.993 | −0,25 | 0,24 | −0,17 |
| USTEC | 76.526 | −0,32 | 0,26 | −0,30 |
| US30 | 75.443 | −0,18 | 0,20 | −0,17 |
| DE40 | 77.719 | −0,59 | 0,28 | −0,52 |

Pool de los 4 nuevos: n=306.681, **neto −0,34 pp**, CI [−0,36, −0,30], mitades −0,41 / −0,26, **control p95 −0,27 ⇒
peor que entrar al azar**; 0/4 positivos. El ancla reproduce Fase 2 (−0,92 vs −1,04), así que el tool mide lo mismo.
Lectura: **bajar el costo 3-4x se comió 2/3 de la pérdida, pero el bruto queda en ~−0,1 ⇒ `structure` no tiene
información en ningún instrumento**; el problema es la idea (comprar rupturas en M15), no la fricción. Coherente con
Fase 2b/3. Cerrado: no probar `structure` en otros índices/variantes. Lo que sí deja: el costo en oro/índices es
~0,2-0,3 pp contra 0,8 en EURUSD ⇒ sirve para P9 (A1, que sí tiene información). Swap no descontado: 2,5-3,6% de los
trades cruzan el rollover (inmaterial). Arnés con control positivo (P0) ⇒ el NO PASA vale.

### 16 Oct 2026 — P2 turtle / Donchian D1 y H4: NO PASA, peor que el azar (`tools/backtest_p2_donchian.py`)

Criterio `docs/p2_donchian_criterio.md` (commit `192e3c2`, antes de medir). 20 pares FX, velas M5 re-muestreadas a
D1/H4, ejecución fuera del rollover, stop 2·ATR(20) vela fina por vela fina, salida por canal, swap real.
Neto en R (1R = stop inicial).

| Sistema | n | neto/trade | bruto | costo | swap | ganados |
|---|---|---|---|---|---|---|
| **D1 20/10 (principal)** | 891 | **−0,226R** | −0,162 | 0,016 | −0,049 | 28% |
| D1 55/20 | 468 | −0,346R | −0,271 | 0,017 | −0,059 | 22% |
| H4 20/10 | 5.271 | −0,138R | −0,090 | 0,026 | −0,022 | 29% |
| H4 55/20 | 2.738 | −0,159R | −0,099 | 0,030 | −0,031 | 26% |

Principal: CI [−0,31, −0,14], mitades −0,19 / −0,26, **4/20 pares positivos**, **control (entradas al azar con las
mismas salidas) mediana −0,14 / p95 −0,09 ⇒ peor que el azar**. Reservados NO mirados. Lectura: el costo acá es
chico de verdad (0,016R ≈ 1% del riesgo) — **el problema no es la fricción, es que en FX 2020-2026 la ruptura de
20/55 días revierte**. Coherente con todo lo intradía (las rupturas pierden, la reversión tiene información) ⇒ entra
P10. Cerrado: no barrer N/M/stop ni otro TF para turtle en FX sobre esta data.
Oro/índices (descriptivo, sin swap): oro da +0,13 a +0,95R pero **todo sale de los largos** en la suba 2020-26
(D1 20/10: largos +0,56R, cortos −0,45R; H4 55/20: +0,95 / −0,44) ⇒ es la deriva, no el sistema (la misma trampa
que refutó al LLM de news). USTEC D1 +0,13/+0,26R con n=24-49 (ilegible); US30 y DE40 negativos. No se propone.
Nota de data: USDCAD, AUDNZD, AUDCAD, AUDJPY y CADJPY tienen cache M5 solo desde ene-2025 (n chico en esos pares).
Arnés con control positivo (P0) ⇒ el NO PASA vale.

### 17 Oct 2026 — P3 rango asiático → ruptura de Londres: NO PASA (`tools/backtest_p3_rango_asiatico.py`)

Criterio `docs/p3_rango_asiatico_criterio.md` (commit `ea1e715`, antes de medir). 20 pares M5 2019-12 → 2026-08,
reloj convertido a hora de Londres con los DST de NY y Londres (server = NY+7h, verificado en el cache), rango
[00:00, 07:00), stops OCO activos [07:00, 12:00), stop al otro extremo, objetivo 1·W, salida 16:00.

| Variante | n | neto/trade | bruto | costo | ganados |
|---|---|---|---|---|---|
| **TP 1·W (principal)** | 25.790 | **−0,031R** | +0,015 | 0,046 | 50% |
| TP 2·W (descriptivo) | 25.790 | −0,017R | +0,029 | 0,046 | 43% |

Principal: CI [−0,041, −0,020], mitades −0,018 / −0,043, **4/20 pares positivos**, control (entrada al azar en la
misma ventana, misma geometría) mediana −0,046 / p95 −0,038 ⇒ **le gana al azar (~+0,015R) pero no al costo**. Dispara
el 92% de los días; ambiguos <1%. En pips EURUSD: −0,84p/trade con W mediano 22p. Terciles de ancho (descriptivo):
angosto −0,057R · medio −0,030 · ancho −0,006 — ninguno positivo. Reservados NO mirados.
Lectura: mismo patrón que A1 (Fase 3b) y E3a (Fase 4): **hay una pizca de información (+0,3p en EURUSD sobre el
azar) pero menos que el costo**. Es la primera ruptura medida acá que NO es peor que el azar — la ruptura de Londres
tiene algo de continuación, la de M15 a cualquier hora no — pero no alcanza para operar. Cerrado: no barrer horarios,
buffer, objetivo ni filtro de ancho sobre esta data. Arnés con control positivo (P0) ⇒ el NO PASA vale.

### 22 Oct 2026 — P10 fade del canal Donchian D1, SOLO 6 reservados: NO PASA (`tools/backtest_p10_fade_donchian.py`)

Criterio `docs/p10_fade_donchian_criterio.md` (commit `d9dd03d`, antes de medir). Trade de P2 principal (D1 20/10)
con la dirección invertida: misma entrada, sale con la regla de canal de la posición que fadea, stop 2·ATR del otro
lado. Una sola corrida sobre los reservados (el tool se niega a repetirla).

| Muestra | n | neto/trade | bruto | costo | swap | ganados | CI95 | mitades | pares>0 | control p95 |
|---|---|---|---|---|---|---|---|---|---|---|
| **Reservados (decide)** | 528 | **+0,071R** | +0,122 | 0,025 | −0,026 | 55% | [−0,024, +0,161] | +0,04 / +0,11 | 4/6 | +0,021 |
| 20 pares P2 (descriptivo) | 1.467 | −0,012R | +0,050 | 0,014 | −0,048 | 50% | [−0,068, +0,045] | +0,00 / −0,03 | 8/20 | −0,008 |

Reservados: pasa 4 de 5 (n, dos mitades, le gana al control p95, 4/6 pares) y **falla el CI** (límite inferior
−0,024) ⇒ NO PASA. Lo más cerca que llegó cualquier prueba de esta línea, pero: **(a)** in-sample, en 20 pares, el
mismo fade da −0,012R (cero); **(b)** dos pares hacen todo (GBPCAD +0,36R, NZDCAD +0,19R; sin ellos queda ~−0,03R);
**(c)** el swap se come casi todo el bruto en los 20 pares. Lectura: en D1 la ruptura de 20 días revierte un poco
(bruto +0,05 a +0,12R), pero no lo suficiente para pagar el swap de tenerla ~14 noches. Cerrado por criterio:
**Donchian D1 en FX, en cualquier dirección, sobre esta data** — no barrer N/M/stop/salida. Los reservados ya se
gastaron para esta familia. Arnés con control positivo (P0) ⇒ el NO PASA vale.

### 22 Oct 2026 — P9 A1 (reversión a 2σ) en oro e índices: NO PASA (`tools/backtest_p9_a1_instrumentos.py`)

Criterio `docs/p9_a1_instrumentos_criterio.md` (commit `dc2a273`, antes de medir). Señal `gen_A1` importada, M15
(no hay M5 de oro/índices sin MT5), salida por tiempo a H32 (8 h), una posición por instrumento, sin cruzar el
rollover, pseudo-pips de P1, spread de la vela + comisión Raw.

| H32 (decide) | n | neto pp | bruto | costo | largos | cortos | control mediana |
|---|---|---|---|---|---|---|---|
| EURUSD (ancla) | 2.775 | −0,17 | +0,63 | 0,80 | −1,02 | +0,59 | −0,73 |
| XAUUSD | 2.945 | +0,13 | +0,35 | 0,22 | +0,78 | −0,46 | −0,27 |
| USTEC | 2.484 | +1,15 | +1,56 | 0,41 | +2,11 | +0,21 | −0,37 |
| US30 | 2.385 | +0,98 | +1,21 | 0,24 | +1,48 | +0,44 | −0,18 |
| DE40 | 2.618 | −0,82 | −0,09 | 0,73 | −0,15 | −1,46 | −0,69 |

Pool de los 4 nuevos: n=10.432, **neto +0,33 pp, CI [−0,43, +1,09]**, mitades +0,21 / +0,45, 3/4 positivos, control
p95 +0,32 ⇒ pasa 4 de 5 y **falla el CI**. Y lo que el criterio pedía mirar: **el neto sale de los LARGOS** (USTEC
+2,11, US30 +1,48, oro +0,78) en un período en que los tres subieron fuerte; los cortos dan +0,21 / +0,44 / −0,46 y
DE40 pierde de los dos lados. El control al azar llega a p95 +0,32 por la misma deriva (largos al azar en índices que
suben ganan). Es la trampa de P2 en oro y del LLM de news: **deriva, no señal**. H4 (−0,31) y H16 (−0,26) negativos.
El ancla EURUSD M15 reproduce el patrón de Fase 3b (bruto +0,63, le gana al azar, pierde contra el costo de 0,80).
Lectura: bajar el costo no alcanzó para que la reversión pague por sí misma. Cerrado: no barrer umbral/media/horizonte
ni filtrar "solo cortos" sobre esta data (eso sería elegir el lado después de verlo). Arnés con control positivo (P0)
⇒ el NO PASA vale.

### 22 Oct 2026 — P4 lead-lag de la cesta USD: NO PASA (`tools/backtest_p4_lead_lag.py`)

Criterio `docs/p4_lead_lag_criterio.md` (commit `c924563`, antes de medir). EURUSD/GBPUSD/AUDUSD/NZDUSD en M5
alineados (499.577 velas): si los otros tres se movieron ≥1 ATR en 30 min en la misma dirección y el objetivo
quedó en ±0,25 ATR, entrar en el objetivo a favor; salida por tiempo a H6 (30 min), una posición por objetivo,
sin cruzar el rollover.

| H6 (decide) | n | neto p | bruto | costo | control mediana |
|---|---|---|---|---|---|
| EURUSD | 4.074 | −0,67 | +0,13 | 0,80 | −0,80 |
| GBPUSD | 3.361 | −0,57 | +0,25 | 0,82 | −0,82 |
| AUDUSD | 1.809 | −0,69 | +0,11 | 0,80 | −0,80 |
| NZDUSD | 1.849 | −0,93 | −0,09 | 0,84 | −0,83 |

Pool: n=11.093 (~6/día), **neto −0,69p, CI [−0,85, −0,52]**, las dos mitades negativas, 0/4 positivos, control p95
−0,687 ⇒ empata con el azar. Falla 4 de 5. H3 −0,70 y H12 −0,72, también negativos. Lectura: el "catch-up" existe
pero es diminuto (+0,1 a +0,25p brutos, ~+0,1p sobre el azar) contra 0,8p de costo en los XXX/USD. Es el mismo
patrón de toda la línea intradía: algo de información, muy por debajo de la fricción. Cerrado: no barrer ventana,
umbrales ni horizonte. Los reservados (cesta JPY) no se miran. Arnés con control positivo (P0) ⇒ el NO PASA vale.

### 22 Oct 2026 — P5 ruptura del NR7 en D1: NO PASA (`tools/backtest_p5_nr7.py`)

Criterio `docs/p5_nr7_criterio.md` (commit `5b18dda`, antes de medir). 20 pares M5 re-muestreados a D1; tras un NR7,
OCO en el máximo/mínimo del día `k` activas el día siguiente (01-23 server), stop en el otro extremo (1R = rango de
`k`), salida por tiempo a las 3 sesiones; spread de entrada y salida + comisión + swap real. Control = mismas
entradas con dirección al azar.

| Variante | n | neto/trade | bruto | costo | swap | ganados | stop |
|---|---|---|---|---|---|---|---|
| **NR7 (principal)** | 2.976 | **−0,100R** | −0,044 | 0,041 | −0,015 | 36% | 54% |
| Inside bar (descriptivo) | 2.864 | −0,067R | −0,013 | 0,038 | −0,016 | 40% | 47% |

Principal: CI [−0,147, −0,051], mitades −0,075 / −0,125, **2/20 pares positivos** (USDJPY +0,18, EURJPY +0,04),
control mediana −0,088 / p95 −0,053 ⇒ **la dirección de la ruptura no aporta nada** (igual o un poco peor que
tirar una moneda con el mismo stop y salida). Falla 4 de 5. El costo acá es chico (0,04R): el problema vuelve a ser
el bruto. Coherente con P2 (Donchian D1) y con todo lo de ruptura: **en FX 2020-26 las rupturas no siguen, ni
intradía ni en D1, con o sin compresión previa.** Cerrado: no barrer N (NR4, NR10), salida ni stop. Reservados no
mirados. Arnés con control positivo (P0) ⇒ el NO PASA vale.

### 23 Oct 2026 — P12 drift pre-FOMC en USTEC/US30: NO PASA (`tools/backtest_p12_pre_fomc.py`)

Criterio `docs/p12_pre_fomc_criterio.md` (`c1671b6`). Largo 14:00 ET del día anterior → 13:45 ET del comunicado,
51 reuniones programadas 2020-06 → 2026-09, spread de entrada y salida + 0,02% de financiación.

| | n | media neta | mediana | ganados | misma ventana en días normales | control p95 |
|---|---|---|---|---|---|---|
| USTEC | 51 | +0,290% | +0,233% | 61% | +0,045% | +0,347% |
| US30 | 51 | +0,058% | +0,113% | 65% | +0,037% | +0,253% |
| DE40 (desc.) | 50 | +0,271% | +0,139% | 60% | +0,014% | +0,267% |

Pool USTEC+US30: +0,174%, CI [+0,012, +0,342], mitades +0,28 / +0,07 ⇒ pasa 4 de 5 y **falla el control**: con 51
eventos, un día cualquiera de índice se mueve ~1% y la media de 51 días al azar llega a +0,35% por pura varianza.
**Ojo con el CI:** el pool cuenta como independientes USTEC y US30 del MISMO evento (correlación alta) ⇒ el CI
real es más ancho de lo que dice. La 2da mitad es más floja (el efecto se debilitó, como dice la literatura).
Cerrado: no barrer ventanas ni instrumentos.

### 23 Oct 2026 — P6 pico de tick_volume como filtro de `structure` M15: NO PASA (`tools/backtest_p6_volumen.py`)

Criterio `docs/p6_volumen_criterio.md` (`270287f` + enmienda 1 antes de medir: 15 pares con checkpoint de Fase 2).
Sobre las 3.059.991 señales de Fase 2 (london): pico (`vol_ratio ≥ 1,5`, 23% de las señales) n=713.713, **neto
−0,82p**, CI [−0,88, −0,79], 0/15 pares positivos; todas las señales −0,96p. Terciles de volumen: bajo −1,16 ·
medio −0,91 · alto −0,82. **El volumen SÍ elige mejor que el azar** (+0,13p sobre subconjuntos al azar, le gana al
p95) pero no saca a `structure` de la pérdida. Cerrado.

### 23 Oct 2026 — P13 A1 como opción binaria: PASA el criterio, pero el diagnóstico lo desarma (`tools/backtest_p13_a1_binaria.py`)

Origen: el user preguntó por otro broker (IQ Option). Exploratorio en muestra (20 pares): A1 acierta 54,3% a 15 min
(n=522.531). Criterio `docs/p13_a1_binaria_criterio.md` (`0a752de`) declarado antes de mirar los reservados.
**Resultado en los 6 reservados, H3 (15 min):** n=193.306, **acierto 54,44%, CI [54,22; 54,66]**, mitades 55,1 /
53,8, 6/6 pares > 52,6% ⇒ **PASA FUERTE** según el criterio (EV por $1: +0,007 con payout 85%, +0,034 con 90%).

**Diagnóstico adversarial (después, misma data):**

| Subconjunto | 20 pares | reservados |
|---|---|---|
| Todo | 54,3% | 54,4% |
| Compras / ventas | 55,2 / 53,5 | 55,3 / 53,6 |
| **Solo rollover (23-01 server)** | **68,0%** | **67,3%** |
| Sin rollover | 53,2% | 53,2% |
| Spread de la vela > mediana / ≤ mediana | 57,2 / 53,1 | 56,5 / 53,0 |
| **Horario 10-19 server y spread normal** | **52,6%** | **52,1%** |
| Entrando 5 min tarde | 52,3% | 52,2% |

Lectura: buena parte del acierto es **artefacto del bid de MT5** (el spread se abre, el bid se hunde y "rebota"
sin que el precio medio se mueva), concentrado en el rollover y en velas de spread ancho, con la asimetría
compras > ventas típica del artefacto. En una plataforma de binarias, que cotiza su propio precio medio, eso no se
cobra. **La parte operable (horario líquido, spread normal) acierta 52,1-52,6% ⇒ empata con payout 90% y pierde
con 85%.** Falla mía de especificación: el criterio debió excluir el rollover y el spread ancho desde el principio
(lección de Fase 4, que ya había visto el spread del rollover). **No se propone shadow.** Cerrado: no barrer
horarios ni umbrales.

### 23 Oct 2026 — P11 carry + tendencia semanal: NO PASA (`tools/backtest_p11_carry.py`)

Criterio `docs/p11_carry_criterio.md` (`66101d4`). Tasas de política a fin de mes 2019-11 → 2026-09 armadas con
fuentes de los bancos centrales (`docs/p11_policy_rates.csv`), swap histórico = teórico − recargo del broker
calibrado contra el swap real del spec (sale 0,2-0,5 pip/noche, razonable). 20 pares, rebalanceo semanal.

| Variante | posiciones-semana | media semanal | precio | swap | costo |
|---|---|---|---|---|---|
| **Carry + tendencia (principal)** | 2.042 | **+0,004%** | +0,008 | +0,019 | 0,004 |
| Carry solo (desc.) | 3.874 | +0,037% | +0,024 | +0,018 | 0,000 |
| Tendencia sola (desc.) | 5.404 | −0,051% | −0,025 | −0,020 | 0,004 |

Principal: CI [−0,088, +0,097], mitades +0,008 / −0,001, 11/20 pares, control p95 +0,021 ⇒ falla 4 de 5. La
tendencia le RESTA al carry (coherente con P2). Lo ganado en los 20 pares viene de los cruces con yen (USDJPY
+28,8%, GBPJPY +29,2%, EURJPY +19,5%, AUDJPY +16,9%): el desplome del yen 2021-24.

### 23 Oct 2026 — P14 carry solo, SOLO 6 reservados: NO PASA (`tools/backtest_p14_carry_solo.py`)

Criterio `docs/p14_carry_solo_criterio.md` (`4d73183`), una sola corrida. 1.388 posiciones-semana, **media
+0,001%/semana**, CI [−0,077, +0,080], mitades −0,037 / +0,039, control p95 +0,042 ⇒ falla 3 de 4. El swap cobra
(+0,019%/semana) y el precio se lo come (−0,022%): NZDJPY +25% (el yen otra vez), CHFJPY −13%, NZDCHF −9%, NZDCAD
−12%. **Cerrado el carry en FX sobre esta data:** el carry de 2020-26 fue el yen, no un premio general.

### 23 Oct 2026 — P13b: shadow en vivo de A1 como binaria (pedido del user)

Criterio `docs/p13b_shadow_binaria_criterio.md` (`0aa3233`, antes de juntar). Mide lo que el backtest no puede:
el acierto sobre el precio de una plataforma de binarias (sin el artefacto del bid de MT5) y el payout real.
Plataforma **Deriv** (API oficial, demo gratis); IQ Option descartada por no tener API oficial. Verificado: las
velas y ticks de forex de Deriv se leen sin cuenta; las cotizaciones exigen un `app_id` propio (el público 1089
responde "This trade is temporarily unavailable"). Tarea `aidan-shadow-binaria` lun-vie desde el 26-oct, 10 pares,
07-16 UTC, base propia. Gate: n≥400, CI inferior del acierto > break-even del payout real (provisorio contra 52,6%
mientras no haya `DERIV_APP_ID`); a n≥800 sin pasar se apaga.

### 23 Oct 2026 — búsqueda de ideas fuera de FX (pedido del user: "buscá qué hicieron otros, una tiene que funcionar")

Criterio de selección: que la ganancia venga de **alguien que paga un premio** (funding, seguro de volatilidad,
información que se difunde lento, sesgo de apostadores) y no de adivinar la dirección del precio, que es lo que
20 pruebas refutaron en FX. Y que haya data pública para medirla con el mismo método (criterio antes, control,
reservados) y demo/testnet para el shadow. Entran P15-P18.

Lo que se encontró de "agentes que ganan solos": la competencia con plata real Alpha Arena (Nof1, oct-nov 2025,
cripto en Hyperliquid) duró ~2 semanas; Qwen3 Max terminó con $12.231 y GPT-5 con $4.126 partiendo del mismo monto
⇒ resultados de 2 semanas con n chico, más cerca de la suerte que de una estrategia. Un estudio on-chain de 95 M
de transacciones de Polymarket (abr-2024 → dic-2025) reporta que solo el 0,51% de las billeteras ganó más de
$1.000. Los videos de agentes ganando muestran a los que ganaron, no a los que perdieron.

### 23 Oct 2026 — P15 carry de funding en cripto: PASA, también fuera de muestra (`tools/backtest_p15_funding.py`)

Criterio `docs/p15_funding_criterio.md` (`748e62f` + enmienda 1 `por bug del tool`, declarada). Datos públicos de
Binance (funding + velas de 8 h de spot y perpetuo), 2019-09 → 2026-10-22. Spot comprado + perpetuo vendido cuando
la media de 7 días del funding ≥ 0,005%/8 h, salida si < 0; capital = 2 × nocional; costo 0,38% por ida y vuelta;
rebalanceo a ±50%.

**Bug encontrado y corregido antes de reportar:** la 1ra corrida daba +13,8%/año, pero "siempre adentro" en DOGE
daba +1.797% (imposible si es neutral): el rebalanceo no reseteaba el nocional y el funding crecía con la suba de
la moneda. Corregido según el criterio (rebalanceo = cerrar y reabrir); reglas y umbrales sin cambio.

| | anual sobre capital | CI95 | mitades | caída máx | monedas > 0 | tasa libre media |
|---|---|---|---|---|---|---|
| **6 principales (decide)** | **+4,81%** | [+3,77, +6,00] | +7,2 / +2,4 | 1,18% | 6/6 | 2,87% |
| **4 reservados (fuera de muestra)** | **+5,79%** | [+4,53, +7,29] | +8,9 / +2,6 | 0,52% | 4/4 | 2,90% |

Por año (principales): 2020 +7,4% · **2021 +17,6%** · 2022 −0,1% · 2023 +2,9% · 2024 +5,5% · **2025 +0,7%** ·
2026 +0,2%. La base (spot vs perpetuo) aporta ~0: todo es funding. "Siempre adentro" da parecido (+3,8%) ⇒ lo que
gana es el premio en sí, la regla de entrada aporta poco.

**Lectura honesta:** es la **primera idea de toda la línea que pasa, y pasa fuera de muestra** — porque no adivina
el precio, cobra lo que pagan los apalancados. Pero es **chica y depende del régimen**: en promedio ~2× la tasa
libre de riesgo, concentrada en el boom de 2021, y en 2025-26 quedó por DEBAJO de la tasa libre. Sobre $600 son
~$30/año. Riesgos no modelados: quiebra del exchange (las dos patas en el mismo lado) y liquidación si no se
rebalancea a tiempo. **Próximo paso según el criterio: shadow en vivo** (registrar en papel la misma regla con
datos públicos en tiempo real, o en testnet) antes de cualquier plata.

### 23 Oct 2026 — P15b rotación del carry de funding (K=3): NO PASA (`tools/backtest_p15b_rotacion.py`)

Criterio `docs/p15b_rotacion_criterio.md` (`5f1dc1f`). Control del motor antes de medir: con K=10 y sin corte de
ranking reproduce P15 exacto (diferencia máxima por período 6e-17).

| | anual | CI95 | mitades | caída máx | últimos 12 meses |
|---|---|---|---|---|---|
| **Rotación K=3** | +5,30% | [+3,84, +6,96] | +9,7 / +0,9 | 1,87% | **−0,89%** |
| P15 (una ranura por moneda), mismas 10 | +5,09% | | | | +0,11% |
| **Diferencia** | **+0,21%** | **[−0,34, +0,82]** | | | |

Falla 2 de 5 (diferencia con CI que cruza cero; últimos 12 meses negativos). Por año: la rotación gana cuando el
funding es alto (2020 +12,8 vs +8,1; 2021 +21,1 vs +18,2) y pierde cuando es bajo (2023-2026), porque rota mucho
(290 entradas en 7 años, 0,38% cada ida y vuelta) persiguiendo diferencias chicas. Las 10 monedas nuevas no se
bajaron. Cerrado: no barrer K ni el corte de ranking.

### 23 Oct 2026 — P16 vender volatilidad (SVXY con VIX < VIX3M): NO PASA (`tools/backtest_p16_vol.py`)

Criterio `docs/p16_vender_volatilidad_criterio.md` (`7a3b84e`). Datos diarios públicos de Yahoo, oct-2011 →
23-oct-2026. Señal al cierre, ejecución a la apertura siguiente, 0,05% por lado. Control del motor antes de medir:
con la señal "siempre adentro" reproduce SVXY comprar y mantener (sino aborta).

| | CAGR | caída máx | Sharpe | peor mes |
|---|---|---|---|---|
| **Regla (adentro 93% del tiempo, 183 cambios)** | **+28,6%** | **55,4%** | **0,80** | −27,4% (dic-2014) |
| SVXY siempre adentro | +12,5% | 95,2% | 0,57 | |
| SPY comprar y mantener | +15,5% | 33,7% | 0,95 | |

CI de la media anual [+15,5%, +54,5%], mitades +45,5% / +13,7%. Pasa 4 de 5 y **falla el 4: más caída y peor
Sharpe que simplemente comprar el índice**. Eventos: feb-2018 regla −15% (SVXY −91%: ahí el filtro sí salvó),
mar-2020 −12% (SVXY −59%), **ago-2024 −29% (SVXY −17%: el filtro entró/salió a destiempo y empeoró)**. La mayor
parte del CAGR es 2012-2017, cuando SVXY era −1x; desde mar-2018 es −0,5x y la 2da mitad rinde +13,7% contra
~+16% de SPY. SVIX (−1x desde 2022) con la misma regla: +6,2%/año con caída de 75%.

**Lectura:** el premio existe y el filtro evita la catástrofe de 2018, pero en este período **comprar y mantener el
S&P 500 rindió casi lo mismo con menos riesgo**. Cerrado: no barrer el umbral del ratio, otros ETFs ni horarios.

### 24 Oct 2026 — P17 deriva post-resultados (PEAD) en acciones de EE.UU.: NO PASA (`tools/backtest_p17_pead.py`)

Criterio `docs/p17_pead_criterio.md` (`12256eb`). Cambio declarado ANTES de medir por falta de datos: no hay historial
gratis de la sorpresa de EPS ⇒ la sorpresa se mide por la reacción del precio al anuncio (EAR, Brandt et al. 2008),
con las fechas exactas de los 8-K ítem 2.02 de EDGAR. 400 empresas más grandes de hoy, eventos 2010 → ago-2026,
compra al cierre de d+2 si el EAR ≥ p80 de los 365 días previos, 20 días hábiles, resultado − SPY − 0,10%.

| | n | media neta | CI95 (por mes) | mitades | desde sep-2023 |
|---|---|---|---|---|---|
| **Señal (EAR ≥ p80)** | 3.582 | **+0,48%** | [+0,02, +0,92] | +0,36 / +0,60 | +0,97% (n=720) |
| Control: mismas acciones, día al azar lejos de anuncios | | +0,38% | p95 **+0,61%** | | |
| Cola opuesta (EAR ≤ p20) | 3.607 | **+0,47%** | | | |
| Todos los anuncios | 17.580 | +0,26% | | | |

Pasa 4 de 5 y **falla el 4 (no supera al azar)**. La lectura importante no es el número: **la cola de malas
sorpresas sube lo mismo que la de buenas** ⇒ no hay deriva por la sorpresa; lo que aparece es que las grandes
de HOY subieron más que SPY en cualquier momento (sesgo de supervivencia, exactamente lo que el control estaba
para neutralizar). Por año alterna signo (2011 −0,8, 2021 −0,9, 2022 −0,2). Reservados (401-700) NO mirados.
Cerrado: no barrer percentil, entrada, horizonte ni universo. Si se reabre PEAD, solo con la sorpresa de EPS real
y un universo sin supervivencia (data paga).

### 27 Oct 2026 — P19 shadow en papel del carry de funding: ARMADO (`tools/shadow_funding.py`)

Criterio `docs/p19_shadow_funding_criterio.md` (declarado antes de juntar). Libro en papel desde el 27-oct 00:00 UTC
con el motor `simulate` de P15 importado (6 principales, reglas y costos congelados), reconstruido entero desde datos
públicos de Binance en cada corrida ⇒ no depende de que la PC esté prendida. Cada corrida además guarda una foto
(bid/ask spot y perpetuo, marca, funding, decisión) en `state/funding_shadow.db`. Sin órdenes ni claves (5 tests de
frontera en `tools/test_shadow_funding_p19.py`). **1ra foto (27-oct):** medio spread spot+perpetuo mediana
**0,0045%** contra 0,02% asumido por P15 (la ejecución, por ahora, mejor que lo supuesto); BTC, ETH y XRP adentro,
SOL/BNB/DOGE afuera; decisiones foto = libro 3/3. Lectura a 90 días (~25-ene-2027), decisión a 180 (~25-abr-2027).
Tarea `aidan-shadow-funding` creada el 27-oct con OK del user (05:05/13:05/21:05 AR), probada: corrió y sumó 6 fotos.

### 28 Oct 2026 — P22 loop de hipótesis: ARMADO (`tools/hyp_loop.py`, `tools/hyp_data.py`)

Criterio `docs/p22_loop_hipotesis_criterio.md` (`59b3109`, declarado antes de medir). Datos públicos: FRED (7 monedas
diarias desde 1999, tasas a 3 meses, bonos de EE.UU., VIX, dólar amplio, WTI) y CFTC COT. Sin mirar el futuro (COT desde
el lunes siguiente, mensuales con 2 meses de retraso, cierres al día siguiente; test). **Control del arnés en cada vuelta:**
una señal que acierta el 60% pasa (+21 bps por período) y 20 de ruido persistente no pasan (0/20); con una sola moneda
hace falta ~58% de acierto semanal para pasar. Sanidad: el carry da lo que dice la literatura (+61 bps/mes hasta 2008,
~0 después).

**4 vueltas (28-oct): 31 hipótesis evaluadas, 5 rechazadas por espejo/misma familia, 0 pasan el descubrimiento.**
Vueltas 1-3: cada feature sola, en los dos sentidos (la IA exploró sola el lado contrario de lo que ya había fallado).
Vuelta 4: combinaciones de 2 fuentes en monedas puntuales (petróleo→CAD, tasas→JPY); varias quedaron con 6-17
períodos, insuficientes. Lo más cerca: carry siguiendo (+36,6 bps por 20 días, CI cruza cero, se murió en la 2da
mitad) y momentum de 250 días (+13,8). **Tarea `aidan-hyp-loop` creada con OK del user** (lun-vie 20:00, `--cycle --n 8`,
pythonw, log en `state/hyp_loop_YYYYMMDD.log`), probada desde el scheduler.

**Enmienda 1 (anti-repetición, no toca el gate):** la 5ta vuelta propuso solo 3 ideas y 2 eran variantes de familias de
una sola fuente que ya habían fallado ⇒ familia con mejor neto ≤ 0 se cierra a las 2 variantes; con todas las features
probadas solo se aceptan combinaciones o familias nuevas; si la IA propone poco válido, se le devuelven los rechazos.
**Vuelta 6: 8 combinaciones de 2 fuentes, y la primera que pasa el descubrimiento: #40** = especuladores largos en EUR
(COT z > 0,5) **y** tasa europea > EE.UU. + 0,5 ⇒ comprar EUR 10 días: n=63, **+70 bps por período, CI [+21, +111]**,
las dos mitades positivas (+100 / +42), azar p95 +29. **Falló la reserva con n=0**: entre 2015 y hoy la tasa europea nunca
superó a la de EE.UU. por 0,5 ⇒ no está refutada, es una idea **dormida** (sin datos nuevos para probarla); por criterio
cuenta como `falló_B` y gastó la 1ra mirada a la reserva (k=1). Si el régimen vuelve, se puede re-declarar como idea nueva.

### 28 Oct 2026 — P18 favorito-longshot en Kalshi: NO PASA (`tools/backtest_p18_kalshi.py`)

Criterio declarado antes (`docs/p18_favorito_longshot_criterio.md`, `a6dfe45`). Kalshi en vez de Polymarket (no
resuelve DNS desde esta red). 40 series principales por volumen, mercados liquidados oct-2025 → ago-2026, entrada 6 h
antes del cierre programado al ask real (vela de 1 h con bid/ask), comisión taker de cada serie, una observación por
evento. 16.772 mercados con velas, 0 sin respuesta.

**Favorito [0,90-0,97] a 6 h: n=664 eventos, media neta −13,99%/apuesta, CI95 (bootstrap por semana) [−17,4, −11,1].**
Acierta 86,3% contra un precio medio de 93,1% ⇒ pierde el doble de lo que daría un precio bien calibrado (−6,6%).
Negativo en las dos mitades (−13,8 / −14,2), sin la serie más grande (−14,3) y desde junio (−13,6). Pasa solo n≥300.

Descriptivos: el longshot ≤0,10 también pierde (−20,7%, acierta 11,2% vs 6,7% del precio ⇒ los longshots están
**sub**pagados, al revés del sesgo clásico); a 1 h (−7,7%) y 24 h (−12,7%) igual; deportes −15,1%, cripto −7,1%.
La calibración del SÍ es monótona y comprime hacia el medio: lo barato acierta más que su precio y lo caro menos.

**Cerrado: favorito-longshot en Kalshi con esta definición. No barrer tramo de precio, horizonte ni universo.**
*Lectura:* la compresión hacia el medio es lo que pagaría comprar barato, pero el longshot igual pierde por spread y
comisión ⇒ tampoco hay un "al revés" rentable que proponer. Reservadas (41-100) no miradas.

### 30 Oct 2026 — P20 cash-and-carry con futuros trimestrales: NO PASA (`tools/backtest_p20_cash_carry.py`)

Criterio `docs/p20_cash_and_carry_criterio.md` (`18706b2`, + enmienda 1 por un bug de datos, declarada abajo).
Binance USDT-M trimestrales de BTC y ETH (feb-2021 → 29-oct-2026, 2.094 días): spot comprado + trimestral vendido
cuando la base pactada neta anualizada supera la tasa libre, hasta el vencimiento; costo 0,38% por ida y vuelta,
capital 2 × nocional.

| | anual sobre capital | CI95 | mitades | caída máx | monedas > 0 | tasa libre media |
|---|---|---|---|---|---|---|
| **BTC+ETH** | **+2,81%** | [+0,84, +5,50] | +2,2 / +3,4 | 4,6% | 2/2 | **3,40%** |

Por año: 2021 +3,8% (rf 0,1%) · 2022 +1,8% (1,9%) · 2023 +0,9% (5,1%) · **2024 +6,9% (5,1%)** · 2025 +2,8% (4,2%) ·
2026 +0,4% (3,7%). BTC 19 trades (0 forzadas, 74% del tiempo adentro), ETH 17 (2 salidas forzadas por suba ≥80%
en 2021). Falla solo el criterio 1, pero es el que importa: **rinde menos que dejar la plata en la tasa libre**, y
en 2025-26 (la razón de P20) también queda debajo. Fijar la base no ayuda si la base misma se achicó: el premio
de apalancamiento cayó para el funding y para los trimestrales a la vez.

**Enmienda 1 (bug de datos, antes de reportar):** la serie continua `NEXT_QUARTER` repite el último precio los días
en que el contrato siguiente no cotiza (~505 días por moneda, p.ej. 56.774,5 del 27-mar al 15-abr-2021). Se descarta
un open idéntico al del día anterior. **No cambió ningún trade ni el resultado** (+2,81% antes y después).

**Cerrado:** cash-and-carry trimestral sobre esta data; no se barren umbral, días mínimos ni contrato. Con P15
(funding) cayendo igual, la línea de "premio de apalancamiento cripto" depende de que vuelva un mercado como 2021;
el shadow P19 es lo que lo va a mostrar.

### 31 Oct 2026 — P21 carry de funding en Hyperliquid: A PASA (también fuera de muestra), B NO PASA (`tools/backtest_p21_hyperliquid.py`)

Criterio `docs/p21_hyperliquid_criterio.md` (`edc1715`), motor `simulate` de P15 importado (solo cambia el costo).
Período 2023-05-12 → 2026-10-22 (el funding de Hyperliquid empieza ahí). Data verificada: ~2% de horas faltantes,
0 duplicados. El funding de Hyperliquid promedia **~2× el de Binance** (BTC 0,0129% vs 0,0066% por 8 h): la mitad de
las horas está exactamente en el piso de interés (0,00125%/h = 0,01%/8 h) y en Binance ese piso se perdió en 2025.

| | anual s/capital | CI95 | mitades | caída máx | monedas > 0 | tasa libre |
|---|---|---|---|---|---|---|
| **A: spot Binance + perp vendido en HL (decide)** | **+6,25%** | [+4,94, +7,83] | +10,2 / +2,3 | 0,39% | 6/6 | 4,58% |
| A reservados (fuera de muestra) | **+6,18%** | [+4,62, +8,00] | +9,3 / +3,1 | 0,46% | 4/4 | 4,58% |
| B: diferencial (perp BN comprado + perp HL vendido) | +3,27% | [+2,50, +4,17] | +5,5 / +1,1 | 0,16% | 6/6 | 4,58% |
| P15 Binance, mismo período (desc.) | +2,42% | [+1,77, +3,19] | +4,4 / +0,5 | 0,37% | 6/6 | |

Por año (A, principales): 2023 +8,1% · 2024 +11,9% · **2025 +3,4% · 2026 +1,4%**. "Siempre adentro" da lo mismo
(+6,1%) ⇒ otra vez la regla de entrada aporta poco: lo que paga es el premio.

**Lectura honesta:** pasa los 5 criterios y fuera de muestra, y **le gana a Binance en todos los años** — Hyperliquid
paga más. Pero tiene el mismo problema que P15, más suave: **la 2da mitad (+2,3%) y 2025-26 quedan por debajo de la
tasa libre** (~4%). Sobre $600 son ~$37/año en promedio, ~$10/año al ritmo de 2026. Riesgos no modelados: dos
exchanges (Binance + Hyperliquid, puente USDC) y deslizamiento on-chain en monedas chicas. **Cerrado B** (diferencial
BN-HL) sobre esta data. **Próximo paso según el criterio: shadow en papel** como P19 (el user decide si se arma la
tarea; ver la propuesta en el reporte de la rutina del 31-oct).

### 28 Oct 2026 — P21 broker más barato: NO PASA (`tools/backtest_p21_broker.py`)

Criterio `docs/p21_broker_barato_criterio.md` (`d401247`). Costos verificados: **Fusion Zero USD 4,50** ida y vuelta (el
más barato), IC USD 7, Pepperstone ~7, FP Markets ~6; Interactive Brokers 0,2 pb pero mínimo USD 25.000 por orden ⇒ no
sirve para esta cuenta. **Escritorio** (comisión × 0,643, mismo spread y swap): A1 20 pares M5 −0,40 a −0,71 pips ·
lead-lag −0,42 · rango asiático −0,018 R · fixing −0,20 ⇒ cerrados. Solo **A1 en EUR/USD M15** da positivo (+0,08).
**Re-medición por el arnés de P9:** A1 en EUR/USD con Fusion = **+0,08 pips/operación, CI [−0,59, +0,74]** (H16, n=4.693;
mitades +0,09/+0,06, por encima del azar) ⇒ indistinguible de cero, y con lote 0,01 son <1 centavo por operación. Pool
oro+índices con Fusion: NO PASA igual que en P9 (CI cruza cero). **Conclusión: el costo no es lo único que falta; la
ventaja bruta de lo medido es demasiado chica para cualquier broker minorista.** Lo único de ejecución que queda sin
medir es entrar con orden límite (P23).

### 3 Nov 2026 — P23 A1 en EUR/USD con entrada límite: NO PASA (`tools/backtest_p23_a1_limite.py`)

Criterio `docs/p23_a1_limite_criterio.md` (`720f8ff`). Velas M1 de MT5 (desde el 23-jun-2021: MT5 no da M1 más viejo;
el período arranca 9 meses después que P21). Sanidad: la misma señal a mercado da **+0,10p por señal** con Fusion,
igual que el +0,08 de P21.

| variante (Fusion) | llenadas | neto llenadas | CI95 | x señal límite | x señal mercado | mercado: llenadas / no llenadas |
|---|---|---|---|---|---|---|
| **0,25σ, 30 min (decide)** | 3.688 (79%) | **−0,43p** | [−1,18, +0,32] | −0,34 | +0,10 | **−1,75 / +6,95** |
| 0 σ, 30 min | 4.040 (94%) | −0,33 | [−1,04, +0,39] | −0,31 | +0,07 | −0,37 / +7,39 |
| 0,5σ, 30 min | 3.340 (66%) | −0,62 | [−1,42, +0,18] | −0,41 | +0,03 | −3,14 / +6,12 |
| 0,25σ, 15 / 60 min | | −0,59 / −0,53 | | | | |

Control al azar (misma mecánica): mediana −0,80, p95 −0,17. Falla 4 de 5 (pasa solo n). **La lectura es de libro:
selección adversa.** El límite se llena cuando el precio sigue en contra (esas, a mercado, hubieran dado −1,75p) y
se pierde las que revierten enseguida (+6,95p). Mejorar el precio de entrada no compensa quedarse sin las buenas; cuanto
más lejos el límite, peor. **Cerrado:** A1 en EUR/USD por el lado de la ejecución (no se barren offset ni vida). Con
esto A1 queda cerrado en instrumento, broker y entrada; solo sigue el shadow P13b (binaria en vivo). Próxima: P24.

### 4 Nov 2026 — P19 enmienda 1: libro Hyperliquid (P21-A) sumado al shadow de funding

Con OK del user. Criterio en `docs/p19_shadow_funding_criterio.md` (enmienda 1, declarada con el libro en 0 períodos).
Mismo motor y reglas de P15; perpetuo vendido en Hyperliquid, spot en Binance, costo 0,37%. Desde el 4-nov 00:00 UTC;
lectura 2-feb-2027, decisión 3-may-2027. Misma tarea `aidan-shadow-funding`, misma base (columna `venue` nueva; las
150 filas previas quedaron como `binance`). 1ra foto: 6/6 monedas, medio spread spot+perpetuo mediana 0,006% (asumido
0,02%). Frontera: solo lectura por `/info`, 4 tipos permitidos, sin claves (7 tests).

### 4 Nov 2026 — P27 juez LLM (gpt-oss-20b local) sobre 299 trades reales: NO PASA (`tools/backtest_p27_llm_judge.py`)

Criterio `docs/p27_llm_judge_criterio.md` (`9bf204f`). Velas D1→M5 relativas, sin fechas ni etiquetas de AIdan.

| | n | veto | TAKE $/trade | VETO $/trade | diferencia | CI95 | mitades |
|---|---|---|---|---|---|---|---|
| **juez** | 299 | 56% | −0,58 | −0,42 | **−0,16** | [−0,94, +0,65] | −0,37 / +0,18 |
| placebo (velas de otro trade) | 300 | 65% | −0,42 | −0,53 | +0,10 | [−0,69, +0,94] | +0,13 / +0,06 |

Falla 3, 4 y 5. Lo que aprueba pierde igual que lo que veta, y con las velas equivocadas separa igual: **el gráfico no
le da información útil al juez**. Ojo con el número engañoso: seguir al juez habría perdido −$76 en vez de −$146, pero
solo porque opera la mitad; el placebo, con velas al azar, habría perdido −$45. Menos trades = menos pérdida, no juicio.
A los 37 trades parecía separar (+$1,95 vs −$0,11) y a los 56 ya no: ruido, como estaba advertido. **Cerrado:** no se
barren modelo, prompt ni temporalidades sobre estos trades. P27b (calendario) y P27c (memoria) se leen al terminar.

### 4 Nov 2026 — P29 screen de información: casi nada tiene información de dirección; la volatilidad sí (`tools/info_screen.py`)

Criterio `docs/p29_info_screen_criterio.md` (`07ee73e`). 138 celdas de dirección + 33 de riesgo; descubrimiento 70% /
reserva 30%; placebo por corrimiento circular; costo real por instrumento. Calibración OK: la reversión 2σ en EURUSD
(A1) muestra información y falla el costo, igual que Fase 3b; el control positivo sintético pasa (test).

- **Dirección: 18 celdas con información fuera de muestra, 1 pasa el costo.** En FX la información existe (reversión de
  corto plazo, hora del día a 1 h) pero es **0,1-0,5 bps brutos contra 0,8-1,8 bps de costo**: el costo es 3-10 veces la
  ventaja. Cripto: nada (costo 10 bps). Lead-lag de USTEC a FX/oro: nada.
- **La que pasa: DE40, hora del día, a 4 h:** neto +3,47 bps, CI [+0,72, +6,40], reserva desde oct-2024. Comprar en las
  horas de servidor 05-08 y 20 rinde +5,65 bps más que estar siempre comprado ⇒ no es solo la suba del índice. Con 138
  celdas, 1 que pase puede ser azar ⇒ **P30** (índices europeos nunca mirados).
- **Riesgo: la volatilidad es predecible en 30 de 33 celdas** (IC 0,15-0,44, todos los instrumentos). Es la única
  información sólida del gráfico: no dice para dónde, dice cuánto ⇒ **P31**.
- **Lectura:** en FX con esta cuenta el problema es el costo frente a una ventaja minúscula; en índices el costo es
  4-6 veces menor y ahí aparece lo único que pasa.

### 4 Nov 2026 — P31 movimiento esperado vs costo en los trades de AIdan: NO PASA (`tools/backtest_p31_vol_cost.py`)

Criterio `docs/p31_vol_costo_criterio.md` (`e6db49f`). 737 trades reales (20-abr → 9-oct), rango medio de las 16 velas
M15 previas; corte del tercio bajo en la 1ra mitad = 6,11 pips. 2da mitad: tercio bajo **−$0,84/trade** (n=172) vs resto
**−$0,39** (n=197); diferencia −0,45, CI [−1,18, +0,26], placebo p5 −0,57 ⇒ falla 2 y 5. Misma dirección en la 1ra mitad
(−1,20 vs −0,91). Sacar el tercio bajo habría dejado la 2da mitad en −$76 en vez de −$220, pero **el resto sigue
perdiendo**: el filtro achica la pérdida (sobre todo por operar menos), no da vuelta el resultado. Descriptivo: en m15 el
resto queda en +$0,05/trade (coherente con el piso de ATR que ya tiene). **Cerrado** sobre estos trades.

### 4 Nov 2026 — P27b (juez + calendario) y P27c (juez + memoria): NO PASAN

Mismo criterio (`docs/p27_llm_judge_criterio.md`, secciones P27b y P27c, declaradas antes de ver resultados).
- **P27b** (n=282): aprobadas −$0,45 vs vetadas −$0,53 por trade, diferencia +0,08 CI [−0,73, +0,90]; aporte sobre P27
  +0,16 CI [−0,87, +1,09]. Cerca de un evento alto (n=19) veta más, pero separa peor que sin calendario.
- **P27c** (n=260 con ≥20 previos): aprobadas −$0,50 vs vetadas −$0,37; aporte de la memoria −0,14 CI [−1,15, +0,85];
  no mejora con el tiempo (1er tercio −0,55, último −0,20).
- **Cerrado:** juez LLM sobre las señales de AIdan, con velas, calendario o memoria. **P28 no se arma** (era condicional).
  Confirma P29/P31: las señales de AIdan no traen nada que un filtro pueda aprovechar.

### 5 Nov 2026 — P24 prima nocturna en índices: NO PASA (`tools/backtest_p24_prima_nocturna.py`)

Criterio `docs/p24_prima_nocturna_criterio.md` (`f55821a`). Largo del cierre del contado a la apertura siguiente,
mayo-2020 → oct-2026, swap ACTUAL de MT5 (~0,027% del precio por noche en US30/USTEC, triple el viernes; cota alta
para 2020-22).

| | n | neto/noche | bruto | con 1/2 swap | intradía | control p95 |
|---|---|---|---|---|---|---|
| US30 | 1583 | −0,014% | +0,030% | +0,005% | +0,017% | +0,011% |
| USTEC | 1582 | +0,002% | +0,056% | +0,021% | +0,015% | +0,035% |
| DE40 (desc.) | 1649 | −0,005% | +0,037% | +0,011% | +0,011% | +0,005% |

Pool US30+USTEC: −0,006%/noche, CI [−0,031, +0,019], mitades −0,026 / +0,014 ⇒ falla 2, 3, 4 y 5.
- **La noche sí rinde algo en bruto** (+0,03 a +0,06%), un poco más que el intradía, como dice el paper.
- **Pero el CFD cobra justo eso:** el swap por noche es del mismo tamaño que el premio. Con medio swap (tasas de
  2020-22) queda apenas positivo y sin significancia.
- **Y la ventana no es especial:** una ventana al azar de la misma duración da casi lo mismo (control p50 −0,009 /
  +0,007) ⇒ lo que hay es la deriva alcista 2020-26, no un premio de la noche.
- **Cerrado** prima nocturna con CFDs de índices. No buscar otra hora de entrada o salida.

### 6 Nov 2026 — P25 cambio de mes en índices: NO PASA (`tools/backtest_p25_cambio_de_mes.py`)

Criterio `docs/p25_cambio_de_mes_criterio.md` (`ec547c9`). Largo del cierre del contado del último día hábil del
mes al cierre del 3er día hábil del siguiente, may/jun-2020 → oct-2026, swap ACTUAL de MT5 (cota alta 2020-22).
US500 no estaba en el cache (habría hecho falta MT5) y quedó afuera, declarado antes de medir.

| | n | neto/evento | bruto | con 1/2 swap | ganados | control p50 | control p95 |
|---|---|---|---|---|---|---|---|
| US30 | 76 | +0,248% | +0,387% | +0,314% | 55% | −0,032% | +0,283% |
| USTEC | 76 | +0,214% | +0,368% | +0,281% | 54% | +0,071% | +0,520% |
| DE40 (desc.) | 78 | +0,339% | +0,459% | +0,393% | 55% | +0,017% | +0,361% |

Pool US30+USTEC: +0,231%/evento, CI [−0,130, +0,580], mitades +0,311 / +0,151 ⇒ falla 2 y 4.
- **Va en la dirección del paper:** en bruto la ventana sube ~0,38% contra ~0 de 3 días al azar del mismo año, en
  los tres índices y en las dos mitades. Es lo más parecido a un flujo real que dio la línea de índices.
- **Pero con un evento por mes es ruido:** 76 meses no alcanzan para separarlo del azar (CI cruza cero; US30 queda
  apenas debajo del p95 del control y USTEC lejos). Además el pool cuenta US30 y USTEC como independientes y se
  mueven juntos ⇒ el CI real es todavía más ancho.
- **El swap le saca ~0,15 por evento** (4-5 noches), casi la mitad del premio.
- **Cerrado** cambio de mes en CFDs de índices con este costo. No buscar otra ventana ni otro día de entrada.
  Lo que queda abierto, sin poder medirlo acá: en un instrumento sin swap (futuros) el bruto sería el número que
  importa, y tampoco alcanzaría significancia con esta muestra. Próxima: P26 (valor PPP en FX).

### 7 Nov 2026 — P26 valor en FX (REER vs media de 5 años): NO PASA (`tools/backtest_p26_valor.py`)

Criterio `docs/p26_valor_ppp_criterio.md` (`08d0da5`). REER amplio del BIS (FRED), 7 monedas contra USD, largo las
2 más baratas y corto las 2 más caras, mensual, exceso de retorno con diferencial de tasas a 3 meses, REER de t−2.
La muestra arranca en **2002-04 y no en 1999**: las tasas a 3 meses de FRED no cubren las 7 monedas antes (límite de
data, no elegido después de mirar). Selftest: control positivo (señal = retorno futuro) +3,9%/mes y señal causal.

| | n | media/mes neta | anual | Sharpe | caída máx |
|---|---|---|---|---|---|
| Completa 2002-04 → 2026-07 | 292 | −0,049% | −0,58% | −0,07 | −45% |
| Descubrimiento → 2014 | 153 | −0,115% | −1,38% | −0,14 | −45% |
| Reserva 2015 → | 139 | +0,024% | +0,29% | +0,04 | −24% |

Criterios: 1 ✅ · 2 ❌ (CI [−0,56, +0,42]) · 3 ✅ (apenas) · 4 ❌ (control al azar p50 −0,02%, p95 +0,18%) · 5 ❌.
- **Descriptivo:** solo precio +0,55%/año (≈0); con REER de t−4 −0,14%/año; carry 2 contra 2 con las mismas
  monedas +3,1%/año y **correlación −0,29 con valor** ⇒ las monedas "baratas" en REER son las de tasa baja (JPY, CHF):
  el valor paga el carry en contra. Años buenos solo en crisis (2008-09, 2016).
- **Cerrado** valor REER 5 años en G8 con esta regla. No buscar otra ventana, otro número de patas ni otro rezago.
  Con esto los tres premios clásicos del FX (carry, momentum, valor) quedaron medidos acá y ninguno paga con
  esta data. Próxima: P30 (estacionalidad horaria en STOXX50/F40/UK100; velas ya bajadas). Entra P34 (Gotobi).

### 9 Nov 2026 — P30 hora del día en índices europeos, fuera de muestra: NO PASA (`tools/backtest_p30_hora_europa.py`)

Criterio `docs/p30_hora_indices_europa_criterio.md` (`505347c`). Mapa de horas de DE40 congelado del descubrimiento de
P29 (compra horas servidor 5, 7, 8, 10, 20; vende 1-3, 22, 23), aplicado tal cual a STOXX50 y F40 entre 2017 y abr-2020,
fechas anteriores a la primera vela de DE40 que tenemos.

| inst | n | IC (placebo p95) | bruto | spread | swap | neto bps | CI | exceso vs siempre largo |
|---|---|---|---|---|---|---|---|---|
| STOXX50 | 503 | +0,011 (0,031) | +0,29 | 4,64 | 2,56 | **−6,92** | [−15,7, +2,4] | +1,8 (CI cruza) |
| F40 | 621 | −0,015 (0,027) | −2,45 | 1,86 | 2,04 | **−6,35** | [−13,7, +0,9] | +0,5 (CI cruza) |

- **Sin información:** el mapa de DE40 no anticipa nada en otros índices ni en otras fechas (IC ~0, bajo el placebo);
  sin swap también pierde (−4,3 bps en los dos). Falla 2, 3 y 4 en los dos índices.
- **Secundario (70/30 propio, como P29):** ninguna celda pasa en STOXX50, F40 ni UK100. UK100 a 1 h muestra algo de
  información pero el costo es 3 veces más grande. Lo único que se repite son las horas de compra 5-8 de servidor (la
  mañana europea antes de la apertura) en los cuatro índices, y no alcanza para pagar el costo.
- **Cerrado** hora del día en índices europeos. El pase de DE40 en P29 queda como el azar esperable de 138 celdas ⇒
  **de P29 no queda ninguna señal de dirección en pie**. Entra P35 (demanda de cobertura al cierre de EE.UU.).

### 10 Nov 2026 — P32 semana del vencimiento trimestral en índices: NO PASA (`tools/backtest_p32_vencimiento.py`)

Criterio `docs/p32_vencimiento_trimestral_criterio.md` (`66c15c4`). Largo del cierre del contado 5 días hábiles antes
del 3er viernes de mar/jun/sep/dic al cierre de ese viernes, may-2020 → oct-2026, swap ACTUAL de MT5 (cota alta).

| inst | n | neto % | bruto % | ganadores | control p50 / p95 | semana siguiente (bruto) |
|---|---|---|---|---|---|---|
| US30 | 26 | **−0,49** | −0,29 | 38% | +0,13 / +0,79 | +0,35 |
| USTEC | 26 | +0,18 | +0,39 | 54% | +0,26 / +1,24 | +0,34 |
| DE40 (desc.) | 26 | −0,40 | −0,23 | 42% | +0,25 / +1,00 | −0,13 |

- Pool US30+USTEC n=52: **−0,15%/evento, CI [−0,85, +0,58]**, mitades −0,35 / +0,04. Criterios: 1 ✅ · 2 ❌ · 3 ❌ · 4 ❌ · 5 ❌.
- La semana del vencimiento rinde **menos** que una semana cualquiera del mismo año (debajo de la mediana del control
  en los tres índices) y la semana siguiente **sube**, al revés de la hipótesis. Con n=26 la potencia era baja (declarado),
  pero ni el signo acompaña.
- **Cerrado** vencimiento trimestral en CFDs de índices. No probar el mensual ni la semana siguiente como estrategia.
  Próxima: P33 (pre-feriado en EE.UU.; data ya bajada). Entra P36 (flujos de los ETF de bitcoin).

### 11 Nov 2026 — P33 día pre-feriado en índices de EE.UU.: NO PASA (`tools/backtest_p33_pre_feriado.py`)

Criterio `docs/p33_pre_feriado_criterio.md` (`20f0527`). Largo del cierre del contado del día hábil anterior al
cierre del último día hábil antes de un feriado de la NYSE (12:45 ET si cierra temprano), jul-2020 → sep-2026,
feriados calculados por regla (selftest contra fechas conocidas), swap ACTUAL de MT5 (cota alta).

| inst | n | neto % | bruto % | ganadores | sin cierres tempranos | control media / p95 |
|---|---|---|---|---|---|---|
| US30 | 60 | +0,03 | +0,06 | 48% | −0,01 (n=53) | +0,01 / +0,23 |
| USTEC | 60 | +0,17 | +0,22 | 62% | +0,14 (n=53) | −0,02 / +0,30 |

- Por evento (promedio de los dos índices, una observación por feriado) n=60: **+0,10%, CI [−0,07, +0,28]**,
  53% ganados, mitades +0,15 / +0,05. Criterios: 1 ✅ · 2 ❌ · 3 ✅ · 4 ❌ · 5 ✅.
- **US30 no muestra nada** (igual que un día cualquiera). USTEC va en la dirección del paper pero queda adentro de
  lo que da el azar con 60 días (debajo del p95 del control), y la segunda mitad es más floja que la primera.
- El costo no fue el problema esta vez (una noche de swap ≈ 0,03-0,05): **el bruto ya es chico**. El efecto del
  paper (varias veces un día normal) no aparece en 2020-26.
- **Cerrado** pre-feriado en CFDs de índices. No buscar otra ventana ni un subconjunto de feriados. Con esto las
  cuatro anomalías de calendario de índices (noche, cambio de mes, vencimiento, pre-feriado) quedan sin pasar.
  Próxima: P34 (Gotobi en USD/JPY; data ya bajada). Entra P37 (emisión de stablecoins → BTC).

### 11 Nov 2026 — P34 Gotobi en USD/JPY: NO PASA (`tools/backtest_p34_gotobi.py`)

Criterio `docs/p34_gotobi_criterio.md` (`84834f6`). Largo USDJPY 00:00 → 00:55 UTC (hasta el fixing de Tokio) los
días 5/10/15/20/25/fin de mes, dic-2019 → ago-2026, comisión real + spread mínimo de la vela.

- n=478: **bruto +0,85p, neto −0,29p**, CI [−1,94, +1,39], 51% ganados, mitades +0,40 / −0,97, pesimista −0,59.
  Criterios: 1 ✅ · 2 ❌ · 3 ❌ · 4 ❌ · 5 ❌.
- **La misma ventana sube igual los días que NO son gotobi** (+0,97p bruto, control p95 +1,36): no hay nada especial
  en el día de pago, es la hora (y la suba del dólar 2020-23). Bruto por año: positivo 2020-23, **negativo 2024-26**
  ⇒ el efecto del paper, si existió, ya está arbitrado.
- Descriptivo (no decide): el corto 00:55 → 03:00 da +2,68p neto, 52% ganados. Sin control todavía ⇒ entra como P38
  solo en pares con yen nunca mirados.
- **Cerrado** Gotobi en USDJPY. No probar otra ventana ni subconjuntos de días. Próxima: P35 (cobertura al cierre de EE.UU.).

### 11 Nov 2026 — P35 demanda de cobertura al cierre de EE.UU.: NO PASA (`tools/backtest_p35_cobertura_cierre.py`)

Criterio `docs/p35_cobertura_cierre_criterio.md` (`b1150ca`). Si el retorno del cierre anterior a las 15:30 ET cae en
el quintil extremo del descubrimiento, seguir esa dirección de 15:30 a 16:00 ET; may-2020 → oct-2026.

| inst | días | n desc | neto desc bps | n reserva | neto reserva bps | bruto | ganadores | control p95 |
|---|---|---|---|---|---|---|---|---|
| US30 | 1568 | 314 | −2,22 | 255 | **−2,23** | −1,87 | 43% | +1,77 |
| USTEC | 1567 | 314 | −0,83 | 235 | **−4,55** | −3,63 | 42% | +2,38 |

- Reserva por día (n=364): **−3,86 bps, CI [−6,34, −1,32]**; largos −4,56, cortos −3,11; todos los años negativos
  (2023 −1,1 · 2024 −5,6 · 2025 −3,2 · 2026 −3,9). Descubrimiento −0,90. Criterios: 1 ✅ · 2 ❌ · 3 ❌ · 4 ❌ · 5 ❌.
- **El efecto del paper va al revés en estos CFDs 2020-26:** después de un día fuerte, la última media hora
  revierte (pendiente negativa en los dos índices). No es una idea nueva para probar acá: sería un patrón de precio
  intradía (escalera E, cerrada) elegido después de mirar.
- **Cerrado** momentum de cierre en CFDs de índices. No probar otro umbral ni otro tramo.

### 11 Nov 2026 — P36 flujos de los ETF de bitcoin → BTC del día siguiente: NO PASA (`tools/backtest_p36_flujos_etf_btc.py`)

Criterio `docs/p36_flujos_etf_btc_criterio.md` (`58dd176` + enmienda 1 `2cdc9a3`). Flujo total diario de farside
(ene-2024 → oct-2026, 692 días con precio); tercio alto ⇒ largo BTC perpetuo 24 h desde las 08:00 UTC del día
siguiente, tercio bajo ⇒ corto; 0,14% ida y vuelta + funding real.

- **Enmienda 1 (declarada y commiteada antes de la corrida válida):** la primera corrida descartaba 579 días porque
  farside marca con "-" a los fondos que todavía no existían. Corregida la lectura, no los parámetros. La corrida
  descartada (n=52, abr-oct 2026) daba +0,07%, CI cruzando cero: tampoco pasaba.
- Umbrales del descubrimiento: −19 M / +216 M. **Descubrimiento n=231: −0,16%/día.** Reserva n=248: **+0,15%/día,
  CI [−0,09, +0,40]**, bruto +0,29%, 47% ganados, mitades +0,15 / +0,16, largos +0,15 / cortos +0,15; placebo p95
  +0,10. Criterios: 1 ✅ · 2 ❌ · 3 ❌ · 4 ✅ · 5 ✅.
- **Lectura:** el flujo es casi un espejo del precio del MISMO día (Spearman +0,41) y no anticipa el siguiente
  (+0,04). La reserva positiva le gana al placebo pero el descubrimiento perdía con la misma regla ⇒ con 2 años de
  datos no se distingue del azar. Por año: 2024 −0,10 · 2025 −0,07 · 2026 +0,21.
- **Cerrado** flujos de ETF → dirección de BTC al día siguiente. No probar ETH (el criterio lo reservaba para un PASA),
  otro horizonte ni IBIT solo.

### 11 Nov 2026 — P37 emisión de stablecoins → BTC la semana siguiente: NO PASA (`tools/backtest_p37_emision_stablecoins.py`)

Criterio `docs/p37_emision_stablecoins_criterio.md` (`25998ff`). Emisión semanal de USDT+USDC (DefiLlama) con un día
de rezago; tercio alto del descubrimiento (2020-22) ⇒ largo BTC perpetuo de lunes a lunes; 354 semanas.

- Umbral del descubrimiento: **+2,2% de emisión por semana**. Descubrimiento n=52: +1,68%/semana. **Reserva (2023-26):
  solo 8 semanas superan el umbral** (n≥40 exigido): +1,36%, CI [−2,10, +5,23], debajo del control de semanas al azar
  (p95 +4,43). Momentum (BTC de la semana previa, mismo esquema) +0,41. Corto del tercio bajo −1,06.
  Criterios: 1 ❌ · 2 ❌ · 3 ✅ · 4 ❌ · 5 ✅.
- **Falla de diseño mía, declarada:** un umbral fijo en % de emisión no es estacionario (en 2020-21 la oferta era
  chica y crecía 2-5% por semana; desde 2023 casi nunca). Igual el descriptivo no ayuda: la emisión se correlaciona
  más con la suba de BTC de la semana PREVIA (+0,24) que con la siguiente (+0,09) ⇒ sigue al precio, que era el
  riesgo declarado. Por año de los largos: 2020 +4,2 · 2021 −0,3 · 2022 −2,4 · 2023 −3,3 · 2024 +4,0 · 2025 −2,8.
- **Cerrado** emisión de stablecoins → BTC semanal. No re-probar con umbral móvil ni solo USDT (sería buscar el
  parámetro de algo que no pasó). Entran P39-P43 (cripto: prima de volatilidad, tendencia semanal, funding extremo,
  prima de Coinbase, vencimiento de Deribit).

### 12 Nov 2026 — P38 reversión después del fixing de Tokio en EURJPY/AUDJPY: NO PASA (`tools/backtest_p38_post_fixing_jpy.py`)

Criterio `docs/p38_post_fixing_jpy_criterio.md` (`e1fe1b0`). Corto el cruce de 00:55 a 03:00 UTC los días gotobi,
comisión real + spread mínimo de la vela; control = misma ventana en días hábiles no gotobi del mismo año.

| par | n | bruto | neto | CI95 | mitades | control p95 |
|---|---|---|---|---|---|---|
| EURJPY | 478 | +3,85 | **+2,54** | [+0,61, +4,51] | +0,57 / +4,51 | −0,67 |
| AUDJPY | 116 | +1,85 | +0,61 | [−2,62, +4,02] | −0,15 / +1,38 | +0,56 |
| **juntos** | **594** | +3,46 | **+2,16** | [+0,48, +3,87] | +0,57 / +3,76 | −0,87 |

- Criterios: 1 ❌ (n=594 < 600) · 2 ✅ · 3 ✅ · 4 ✅ · 5 ✅ · 6 ✅. **NO PASA por la regla de muestra.** Falla mía de
  preparación: no miré antes cuántas velas tenía AUDJPY en el cache (empieza en ene-2025, no en 2019).
- **Lo que sí dice:** en días normales esa ventana SUBE (control −2,3p neto ⇒ ~+1p bruto a favor del yen débil) y los
  días gotobi BAJA ~3,5p ⇒ no es la hora, es el día. USDJPY (descriptivo, ya mirado) muestra lo mismo: +2,68p contra
  control p95 +0,51.
- **Diagnóstico descriptivo (no decide, hecho después de mirar):** casi todo viene del **gotobi de fin de mes**
  (día ≥26): EURJPY +10,3p (n=80) contra +1,0p el resto (n=398); AUDJPY +3,1 (n=19) contra +0,1. Los gotobi comunes
  no alcanzan para pagar el costo.
- **Cerrado** P38 tal como estaba. No se re-corre con otro n ni sin AUDJPY. La idea que queda nace de mirar y por
  eso se prueba **solo donde no se miró**: P44 = corto el cruce con yen de 00:55 a 03:00 UTC el último día hábil del
  mes, en CHFJPY y NZDJPY (reservados de Fase 4, nunca abiertos), criterio declarado antes.

### 12 Nov 2026 — P39 prima de volatilidad en BTC (DVOL de Deribit): PASA el criterio, con reparos (`tools/backtest_p39_vrp_cripto.py`)

Criterio `docs/p39_vrp_cripto_criterio.md` (`f3d7dee`). Cada 30 días, si el DVOL supera la volatilidad realizada de
los 30 días previos, se vende volatilidad 30 días; resultado = proxy de swap de varianza vendido en puntos de vol
(incluye la convexidad), costo 2 puntos (pesimista 4). Mar-2021 → ago-2026.

| | con señal | neto/mes | ganadas | CI95 | desc. (2021-23) | reserva (2024-26) | anclas >0 | peor | caída máx |
|---|---|---|---|---|---|---|---|---|---|
| **BTC** | 55 | **+6,43** | 75% | [+2,49, +10,49] | +10,21 (n=31) | +1,55 (n=24) | 30/30 | −33,4 | 44,8 |
| **ETH** (fuera de muestra) | 48 | **+6,96** | 71% | [+1,90, +11,92] | +10,83 (n=28) | +1,53 (n=20) | 30/30 | −37,6 | 64,2 |

- Criterios: BTC 1 ✅ · 2 ✅ · 3 ✅ · 4 ✅ · 5 ✅ ⇒ **PASA**; ETH (mismo criterio, nunca mirado) también 5/5.
- Verificación propia antes de mirar ETH: el spot del cache es el precio de APERTURA con su hora exacta ⇒ la
  realizada previa no mira el futuro.
- **Por qué NO es un hallazgo todavía (los 3 reparos, en orden):**
  1. **El premio se achica hasta desaparecer.** Por año (BTC): 2021 +17,0 · 2022 +11,6 · 2023 +3,3 · 2024 +5,5 ·
     2025 +1,6 · 2026 −5,1. La reserva sola tiene CI [−3,4, +6,0] (BTC) y [−5,1, +7,5] (ETH); **desde 2025 da
     −1,3 / −1,4**. Es el mismo patrón que el funding (P15/P21): un premio cripto que se comprime cuando entra el dinero
     institucional.
  2. **El proxy es optimista.** El DVOL se calcula como el VIX (incluye las alas, que son más caras); un straddle ATM
     cobra menos, y armar la canasta completa de opciones cuesta más que 2 puntos. Un sesgo de 1-3 puntos alcanza para
     dejar la reserva en cero.
  3. **ETH no es independiente:** es otro instrumento del MISMO período, muy correlacionado con BTC. Confirma que el
     resultado no depende de BTC, no que siga vivo hacia adelante.
- El filtro no agrega: vender siempre da +6,35 en BTC (casi igual). Lo que funciona es el premio en sí, no la señal.

**Propuesta (para el OK del user, no se activa nada):**
- **Plan:** shadow en papel con precios REALES de opciones de Deribit (API pública, sin cuenta): cada 30 días anotar
  bid/ask del straddle ATM a ~30 días de BTC y ETH, simular la venta con cobertura delta diaria contra el perpetuo y
  registrar el resultado neto. Lectura a 6 meses (~mayo-2027), decisión a 12.
- **Razón:** el backtest pasó con un proxy y la única forma gratis de medir el costo real (bid/ask histórico de
  opciones es pago) es juntarlo hacia adelante. Mismo esquema que P19 (funding en papel).
- **Pros:** es premio por riesgo (escalera A), sin adivinar dirección; reglas fijas y automatizables; costo de armarlo
  medio día; no toca AIdan.
- **Contras:** 2025-26 ya da negativo ⇒ lo más probable es que el papel confirme que el premio se fue; riesgo de cola
  grande (peor mes −33 a −38 puntos, ~5 meses de premio); 6-12 operaciones por año ⇒ lento.
- **Opinión:** armarlo solo si se quiere una segunda pata en papel junto a P19; prior de que sirva en plata, bajo.
  No proponer variantes del filtro ni del plazo (sería buscar el parámetro).

### 12 Nov 2026 — P40 tendencia semanal en cripto (time-series momentum): NO PASA (`tools/backtest_p40_tsmom_cripto.py`)

Criterio `docs/p40_tsmom_cripto_criterio.md` (`d8110df`). Cada lunes, largo el perpetuo de cada una de las 6
principales (BTC, ETH, SOL, BNB, XRP, DOGE) si su retorno de 28 días es > 0; 0,07% por lado al entrar/salir + funding
real; ene-2020 → oct-2026.

- **Reserva (2023-26, 198 semanas): +0,785%/semana, CI [−0,071, +1,755]**, Sharpe 0,99. Siempre largo: +1,009%,
  Sharpe 0,88. **Placebo (misma fracción de semanas largas, al azar) p95: 1,10.** Descubrimiento: +2,75%/semana,
  Sharpe 1,81 vs 1,38. Criterios: 1 ✅ · 2 ❌ · 3 ✅ · 4 ✅ · 5 ❌.
- Por año (regla / siempre largo, %/semana): 2020 +2,55/+2,86 · 2021 +6,07/+6,60 · 2022 −0,38/−1,55 ·
  2023 +1,25/+1,97 · 2024 +1,61/+2,31 · 2025 +0,44/−0,08 · 2026 −0,42/−0,50. Invertida ~45-58% del tiempo.
- **Lectura:** la regla solo es "estar comprado la mitad del tiempo". Ayuda en los años bajistas (2022) y pierde en
  los alcistas; la caída máxima baja de 90% a 42%, pero el placebo con la misma exposición logra un Sharpe igual o
  mejor ⇒ el retorno de 4 semanas no aporta información sobre la próxima en 2023-26. Coincide con Fase 4 E4 (FX) y
  con lo que reporta la literatura reciente: el momentum de cripto se debilitó después de 2021.
- **Cerrado** momentum semanal de series de tiempo en cripto. No probar 2/8/12 semanas, otra cesta ni las reservadas.

### 13 Nov 2026 — P39b shadow en papel de la prima de volatilidad con precios reales de Deribit: ARMADO

OK del user (13-nov) a la propuesta de P39. Criterio `docs/p39b_shadow_vol_criterio.md` (`ca23af9`), tool
`tools/shadow_vol_deribit.py` (9 tests en `tools/test_shadow_vol_p39b.py`: no opera, solo endpoints públicos, no toca
AIdan, regla y proxy iguales a P39), base `%APPDATA%/AIdan/state/vol_shadow.db`, tarea `aidan-shadow-vol` (todos los
días 05:30 AR, arranca al prender la PC si se la perdió).

- Regla de P39 congelada: cada 30 días desde el 13-nov, si DVOL > realizada previa, vende 1 straddle ATM a ~30 días
  al **bid real**, cobertura delta diaria con el perpetuo de Binance (costo y funding reales), comisiones de Deribit,
  liquida al vencimiento con el precio oficial. Resultado en USD y en puntos de vol, comparado con el proxy de P39.
- **Diagnóstico diario** (brecha DVOL − IV bid del straddle ATM) para responder rápido si el proxy exagera.
- **Día 1 (13-nov), n=1, sin lectura:** brecha BTC +3,4 · ETH +4,3 puntos (umbral 1,5); spread bid-ask ~1,1 puntos.
  Si se sostiene, el reparo 2 se confirma y la reserva de P39 queda en negativo con precios reales. Ciclo 0 abierto en
  las dos (DVOL BTC 40,1 vs realizada 39,5; ETH 56,1 vs 55,8), vencimiento 4-dic.
- Lecturas: **~13-dic** (30 días de diagnóstico) · ~13-may-2027 (descriptiva) · **~13-nov-2027** (decisión, n≥18).
- **Enmienda 1 (13-nov, `7c4606d`, pedido del user):** se suman **Binance Options y Bybit Options** (lote mínimo 0,01 BTC
  ≈ $690, contra 0,1 BTC en Deribit), misma regla y mismo día para los tres; reporte también en USD con el lote mínimo.
  Día 1: brecha BTC +3,1 (Binance) / +3,2 (Bybit), ETH +4,0 / +5,0; spreads bid-ask más angostos que Deribit (0,3-0,4
  vs ~1,1 puntos). Ciclo 0 abierto en los 6 libros.
- **Enmienda 2 (13-nov, `da54768`, pedido del user):** límite de pérdida por operación = la prima cobrada (si recomprar al
  ask deja una pérdida igual o mayor, esa versión se cierra y espera al próximo ciclo). Se mide AL LADO de la regla sin
  límite; el reporte muestra total y peor resultado de las dos en USD con lote mínimo. Control una vez por día.


### 14 Nov 2026 — P41 funding extremo como señal contraria: NO PASA (`tools/backtest_p41_funding_extremo.py`)

Criterio `docs/p41_funding_extremo_criterio.md` (`52fba65`). Funding promedio de 3 días de BTC y ETH contra sus
percentiles 90/10 de los 365 días previos (móviles, por la lección de P37); arriba del 90 ⇒ corto 7 días, abajo del 10
⇒ largo; 0,14% ida y vuelta + funding real; una posición a la vez por moneda.

- **Reserva (2023-26) n=130: −1,34% por operación, CI [−2,58, −0,15]**, 47% ganados. Descubrimiento (2020-22) n=92:
  −0,12%. Placebo (mismas cantidades por moneda y lado, días al azar) p95 +1,03%. Criterios: 1 ✅ · 2 ❌ · 3 ❌ · 4 ❌ · 5 ❌.
- Por lado en la reserva: **corto (funding alto) −2,34%** (n=57, 40% ganados) · largo (funding bajo) −0,57% (n=73).
  En el descubrimiento el corto también perdía (−3,64%) y el largo ganaba (+1,68%). El funding cobrado (+0,14%) apenas
  paga la comisión; todo el resultado es precio. Por año: 2020 −4,0 · 2021 +1,1 · 2022 +0,2 · 2023 −0,7 · 2024 −1,6 ·
  2025 −2,6 · 2026 −0,9. BTC −0,61 / ETH −2,15.
- **Lectura:** se cumplió el riesgo declarado: el funding alto marca subas fuertes que siguen subiendo, no techos. El
  apiñamiento de largos no anticipa liquidaciones a 7 días. Que el corto pierda NO habilita la regla al revés (sería
  momentum, cerrado en P40, y buscar el signo después de mirar).
- **Cerrado** funding extremo como señal de dirección en cripto. No probar otro percentil, plazo ni ventana.

### 14 Nov 2026 — P42 prima de Coinbase → BTC del día siguiente: NO PASA, cerca (`tools/backtest_p42_prima_coinbase.py`)

Criterio `docs/p42_prima_coinbase_criterio.md` (`cd321ec`). Prima diaria = cierre BTC-USD de Coinbase / (spot de
Binance a las 00:00 × USDT-USD de Coinbase) − 1, desde may-2021 (cuando Coinbase lista USDT-USD). Terciles móviles de
365 días; tercio alto ⇒ largo el perpetuo 24 h, bajo ⇒ corto; 0,07% por lado al cambiar de posición + funding real.

- **Reserva (2024 → oct-2026) n=712 días: +0,19%/día, CI [−0,01, +0,38]**, mitades +0,16 / +0,21; placebo (prima
  desplazada) p95 +0,09. **Descubrimiento (2022-23) n=416: −0,06%/día.** Criterios: 1 ✅ · 2 ❌ (por 0,006) · 3 ❌ · 4 ✅ · 5 ✅.
- Descriptivo: la prima se correlaciona más con el retorno del MISMO día (Spearman +0,14) que con el siguiente
  (+0,04) ⇒ el riesgo declarado (reflejo del precio) se cumple en parte. Por año: 2022 0,00 · 2023 −0,11 ·
  2024 +0,35 · 2025 0,00 · 2026 +0,22. En la reserva ganan los dos lados (largo +0,14 / corto +0,22); entrando a las
  08:00 en vez de 00:00, +0,23.
- **Lectura:** mismo patrón que P36 (flujos de ETF): la reserva le gana al placebo, pero la misma regla perdía en
  2022-23 y el resultado depende de 2024 y 2026 ⇒ no se distingue de un régimen. No hay fuera de muestra limpio que
  mirar (ETH quedaba reservado solo para un PASA).
- **Cerrado** prima de Coinbase como señal diaria. No probar otros umbrales, horizontes ni ETH. *Si en el futuro
  aparece una tercera señal de "demanda de EE.UU." con el mismo patrón, la combinación (no cada una) sería la
  hipótesis, declarada antes.*

### 14 Nov 2026 — P43 vencimiento mensual de Deribit y volatilidad de BTC: NO PASA (`tools/backtest_p43_vencimiento_deribit.py`)

Criterio `docs/p43_vencimiento_deribit_criterio.md` (`03af480`). Velas de 1 h de BTCUSDT (Binance), jul-2019 → oct-2026.
Para cada viernes a las 08:00 UTC, `L` = ln(varianza realizada 48 h después / 48 h antes); vencimiento (último viernes
del mes) contra viernes normales.

- **Reserva (2023-26), 45 vencimientos vs 153 normales: D = +0,073 ⇒ ×1,08, CI [−0,20, +0,32].** Descubrimiento
  (2019-22), 40 vs 132: D = +0,19 (×1,21), CI [−0,09, +0,49]. Criterios: 1 ✅ · 2 ❌ · 3 ✅ · 4 ❌ (1,08 < 1,10).
- Descriptivo: en la reserva las 48 h previas al vencimiento son un 19% más tranquilas que en un viernes normal (el
  "pegado" se ve), pero las posteriores también lo son (−13%): no hay liberación. En 2019-22 era al revés (antes +18%,
  después +43%). Trimestrales ≈ normales. El precio cae −0,61% en las 48 h previas al vencimiento vs +0,08% en
  viernes normales (no decide, t≈1,5). Por año D: 2019 +0,05 · 2020 +0,40 · 2021 +0,15 · 2022 +0,12 · 2023 −0,15 ·
  2024 +0,12 · 2025 +0,28 · 2026 +0,04.
- **Lectura:** el signo es el esperado en 7 de 8 años, pero el tamaño en la reserva es chico y el ruido de 48 h lo
  tapa ⇒ no sirve para ubicar en el tiempo la venta de volatilidad de P39b (un 8% de varianza ≈ 1,5 puntos de vol
  sobre 40, del orden del spread de la opción).
- **Cerrado** vencimiento de Deribit como efecto de volatilidad/dirección en BTC. No probar 24/72 h ni ETH.

### 14 Nov 2026 — P44 gotobi de fin de mes en CHFJPY/NZDJPY (reservados): NO PASA (`tools/backtest_p44_gotobi_fin_de_mes.py`)

Criterio `docs/p44_gotobi_fin_de_mes_criterio.md` (`71db919`). Corto el cruce de 00:55 a 03:00 UTC el último día hábil
del mes, comisión real + spread mínimo de la vela; control = misma ventana el resto de los días hábiles del mismo año.
Antes de declarar solo se miró el largo del cache (dic-2019 → ago-2026 en los dos).

| par | n | bruto | neto | CI95 | mitades | control p95 |
|---|---|---|---|---|---|---|
| CHFJPY | 80 | +10,91 | **+9,15** | [+4,39, +13,96] | +5,81 / +12,49 | +2,72 |
| NZDJPY | 80 | +0,02 | **−1,36** | [−5,92, +2,73] | −1,77 / −0,96 | +1,66 |
| **juntos** | **160** | +5,47 | **+3,89** | [+0,49, +7,14] | +2,02 / +5,77 | +1,10 |

- Criterios: 1 ✅ · 2 ✅ · 3 ✅ · 4 ✅ · 5 ✅ · **6 ❌** (NZDJPY negativo). **NO PASA.**
- Lo que dice: el efecto de fin de mes aparece fuerte en 3 de 4 cruces con yen (EURJPY y AUDJPY en P38, CHFJPY acá) y no
  en NZDJPY. CHFJPY sube año a año (bruto 2019 +3,9 → 2025 +21,2), lo que se parece más a la debilidad del yen 2022-25
  amplificada en un día de flujo que a un efecto estable. Otros gotobi (no fin de mes): CHFJPY +1,33p, NZDJPY −0,48p.
- **Cerrado** Gotobi/fixing de Tokio en todas sus variantes, como declaraba el criterio. Quedarse con CHFJPY solo sería
  un subconjunto elegido después de mirar: no se prueba. Los JPY reservados ya están gastados.
- Próxima: P45 (carry de funding de Hyperliquid en otras monedas). Nueva en la cola: P51 (cierre del gap de apertura semanal en FX).

### 14 Nov 2026 — P13b shadow binaria en vivo: NO PASA ⇒ tarea borrada

Lectura a n≥400 (`tools/score_shadow_binaria.py`): 432 señales, 427 resueltas, **acierto 48,71% CI [44,0, 53,4]**;
payout real medido n=365, mediana 71,7% ⇒ break-even 58,24%; EV por $1 −0,21 CI [−0,30, −0,13]. Criterios 1 y 2 ❌.
Ni el extremo alto del CI llega al break-even ⇒ no hacía falta esperar a n=800. Tarea `aidan-shadow-binaria` borrada
(OK del user). **Cerrado** A1 como binaria en Deriv. La base `state/binary_shadow.db` queda.


### 16 Nov 2026 — P45 carry de funding de Hyperliquid en 15 monedas nuevas: PASA, con el mismo reparo (`tools/backtest_p45_hl_otras_monedas.py`)

Criterio `docs/p45_hl_otras_monedas_criterio.md` (`863e142`) + enmienda 1 (`c475b3f`). Reglas de P21-A sin cambios
sobre las 15 monedas con más volumen de HL que no estaban en P21 (lista fijada por volumen antes de mirar el funding).
**La 1ra corrida dio un PASA falso** (JUP +1066%, XPL +389%): la primera vela del spot de Binance tras el listado
trae un precio de relleno y la regla entraba ahí. Enmienda 1 (antes de re-medir): se descarta esa vela y el tool
aborta si en alguna vela usada el perpetuo y el spot se separan ≥ 5%.

| | anual s/capital | CI95 | mitades | caída máx | monedas > 0 | tasa libre |
|---|---|---|---|---|---|---|
| **P45 (decide, capital entre las disponibles)** | **+7,34%** | [+5,51, +9,40] | +12,1 / +2,6 | 0,66% | 14/15 | 4,58% |
| con ceros (como P21) | +3,58% | [+2,85, +4,43] | +5,1 / +2,1 | 0,34% | 14/15 | |
| costo 0,49% (deslizamiento ×2,5) | +6,82% | [+4,99, +8,87] | | 0,72% | 14/15 | |

Por año: 2023 +11,7% · 2024 +12,9% · **2025 +2,8% · 2026 +2,7%**. Las que más pagan: kPEPE, NEAR, AAVE, UNI (+7 a
+12%/año activo); la única negativa, TRUMP (funding medio negativo).

**Lectura honesta:** pasa los 5 criterios en monedas que nunca se usaron ⇒ el premio de HL **no es de las 10 grandes,
es estructural**. Pero repite el problema de P15/P21: **la 2da mitad y 2025-26 quedan debajo de la tasa libre** (~4%).
Y la versión con ceros (la que usaba P21) no le gana a la tasa libre: la diferencia es cómo se reparte el capital
cuando hay pocas monedas, declarada antes de medir pero que hay que tener presente. Sobre $600 son ~$44/año en
promedio, ~$16/año al ritmo de 2025-26. Próximo paso propuesto (OK del user): sumar 4-6 de estas monedas al libro de
papel de HL de P19, para ver en vivo si un libro más ancho saca algo más que las 6 grandes.

### 16 Nov 2026 — P46 nowcast de Cleveland vs consenso antes del CPI: NO PASA (`tools/backtest_p46_nowcast_cpi.py`)

Criterio `docs/p46_nowcast_cpi_criterio.md` (`a4e8af1`). Nowcast del CPI m/m de cada día (archivo público de la Fed
de Cleveland, tal como se publicó) contra el consenso de Investing.com; EURUSD de 18:00 NY del día previo a 15 min
antes del dato, costo 1,3 pips. Descubrimiento jun-2018 → dic-2023.

- n=39 (47 sin señal por diferencia < 0,05): **neto −14,3p por operación**, mediana −19,7, CI [−22,9, −5,3], mitades
  −19,3 / −9,5, bruto −13,0 contra azar p95 +8,2; ganadas 23%. Criterios 2, 3 y 4 ❌.
- El nowcast **acertó el signo de la sorpresa solo 9 de 25** (36%): en este período no le ganó al consenso (en 2021 quedó
  sistemáticamente abajo y el dato salió arriba). Manteniendo hasta +30 min después del dato: −22,6p. Placebo (mismas
  señales los 5 días previos): −2,5p.
- La pérdida es grande pero **no se invierte la señal** (sería elegir después de mirar). **Cerrado** el posicionamiento
  pre-CPI por nowcast; no se prueban el core ni otros umbrales. Reserva (2024-26) no mirada.

### 16 Nov 2026 — P48 carry de funding con stETH: medición INVÁLIDA por datos (`tools/backtest_p48_steth_carry.py`)

Criterio `docs/p48_steth_carry_criterio.md` (`6cfb36d`). La corrida dio NO PASA (+6,9%/año pero CI [−3,1, +17,0] y caída
máx 13,5%), **pero el dato está roto**: el cociente stETH/ETH armado con los dos precios diarios de DefiLlama salta
±10% de un día al otro (p1-p99 0,93-1,08; valores de 1,11 y 1,14 son imposibles; el mínimo real de jun-2022 fue
~0,935, acá 0,849). Ese ruido infla la caída y el CI. **No hay historia gratis limpia** del par para 2022 (CoinGecko
limita a 365 días, Binance no tiene `STETHETH`). Error mío: la línea "por año" imprimió también 2025-26 (la reserva);
como la medición no vale, no cambia nada, y el tool ahora solo imprime el tramo elegido. **Reemplazo: P52** con WBETH,
que tiene par propio en Binance desde may-2023.

### 16 Nov 2026 — P50 préstamo de stablecoins en Aave vs letra: NO PASA (`tools/backtest_p50_prestamo_stablecoins.py`)

Criterio `docs/p50_prestamo_stablecoins_criterio.md` (`2cbfe52`). 50% USDC + 50% USDT en Aave v3 Ethereum, APY diario
publicado (DefiLlama), letra a 3 meses (FRED DTB3), gas 1%/año sobre $1.000. Descubrimiento feb → dic 2023.

- APY media USDC 3,87% y USDT 4,14% contra letra 5,13% ⇒ **premio neto −2,13%/año** (sin gas −1,1%), CI [−3,1, −1,4],
  las dos mitades negativas. Caída máx en USD 0,64% (el precio diario no ve el piso de 0,88 intradía del 11-mar).
- Con las tasas altas de 2023, prestar en cripto pagó MENOS que la letra. **Cerrado** el préstamo pasivo de stablecoins
  en Aave; no se busca otro mercado, cadena ni moneda. Reserva no mirada.

### 16 Nov 2026 — P47 inclusión en el S&P 500: salteada por datos

No hay fuente gratis de las fechas de ANUNCIO (Wikipedia trae la fecha efectiva; los comunicados de S&P no están en un
archivo bajable). Queda en cola. Próximas: P49, P51, P52. Nuevas en la cola: P52 (carry con WBETH), P53 (deslistados de
Binance), P54 (comprar la stablecoin en un depeg).

### 17 Nov 2026 — P51 cierre del gap de apertura semanal en FX: NO PASA, inválido por costo (`tools/backtest_p51_gap_semanal.py`)

Criterio `docs/p51_gap_semanal_criterio.md` (`9500745`). 20 pares M5, gap > 0,5·ADR14, entrada 1 h después de la
apertura del domingo hacia el cierre del viernes, salida al tocarlo o a las 24 h.

| | n | neto | CI95 | mitades | control p95 | pares > 0 |
|---|---|---|---|---|---|---|
| descubrimiento (costo de la cache) | 333 | +12,1p | [+5,2, +19,0] | +7,9 / +16,3 | +5,9 | 13/18 |
| reservados (GBPNZD, NZDCHF, NZDCAD, GBPCAD) | 87 | +22,2p | [+12,4, +31,7] | +17,0 / +27,3 | +10,7 | 4/4 |

**En la letra pasa todo, y no lo creo. Lo que lo tira:**
- **El costo estaba mal.** El criterio usaba el spread de la cache (el MÍNIMO de la vela, "cota optimista"). A la hora
  de entrada (domingo 22-23 UTC) el spread real medido con ticks de MT5 es **~14,5 pips de mediana** contra 0,2 de la
  cache (`tools/check_p51_spread_ticks.py`, n=86, MT5 solo guarda ticks desde 2026). Descontando eso, el descubrimiento
  queda en **≈ −2p por operación** (falla el criterio 2).
- **Es casi todo el lado largo:** 250 largos +18,5p contra 83 cortos −7,0p. Los gaps "hacia abajo" son 3 de cada 4:
  las velas son de bid, y en la apertura el spread se abre y baja el bid ⇒ buena parte del gap es spread, no precio.
  Entrando 5 min más tarde (al cierre de la misma vela) los largos pierden 8p de golpe.
- **Las 20 monedas comparten los fines de semana.** Agrupando por fin de semana (89) el CI es [−2,2, +25,4] y sin los
  5 mejores fines de semana la media es −0,8p. Los reservados son los mismos fines de semana ⇒ no son independientes.
- Lo único que queda en pie: 2026 con el spread real da +17p (n=86, ~30 fines de semana); es un año elegido después
  de mirar ⇒ no vale. **Cerrado** el gap semanal en FX; no se prueban otras horas de entrada (la que evita el spread
  sería elegida después de mirar) ni umbrales. Error mío de diseño: tenía que declarar el CI por fin de semana y
  verificar el spread de la hora de entrada antes de medir.

### 17 Nov 2026 — P52 carry de funding con WBETH (ETH en staking de Binance): NO PASA en la reserva (`tools/backtest_p52_wbeth_carry.py`)

Criterio `docs/p52_wbeth_carry_criterio.md` (`48c072c`) + enmienda 1 (`1e6de96`: el control de datos abortó por el
desacople REAL de WBETH del 10/11-oct-2025, −3,1% en una vela y vuelta en la siguiente; se pasó a controlar el tramo
que se mide, antes de ver ningún resultado). Regla de P15 congelada, pata larga = ETH × cociente `WBETHETH` de Binance
(8 h, sin ruido: salto máx 0,49% en el descubrimiento). Costo 0,48% ida y vuelta.

| tramo | WBETH (decide) | CI95 | mitades | caída máx | tasa libre | ETH sin staking | WBETH siempre adentro |
|---|---|---|---|---|---|---|---|
| descubrimiento may-2023 → 2024 | **+6,47%/año** | [+4,8, +8,3] | +7,4 / +5,5 | 0,62% | 5,21% | +5,18% | +7,50% |
| **reserva 2025 → oct-2026** | **+1,46%/año** | [+0,35, +2,45] | +1,8 / +1,2 | 1,49% | **3,97%** | +0,75% | +2,42% |

- El descubrimiento pasa los 4 criterios; **la reserva no**: +1,5%/año contra 4,0% de tasa libre. El staking suma lo
  prometido en el cociente (+2,6%/año) pero la regla pasa casi todo 2025-26 afuera (funding bajo) y ahí no lo cobra.
  Ni "siempre adentro" (+2,4%) llega a la tasa libre. El desacople del 10-oct-2025 llevó la caída a 1,5% (chica).
- Es el mismo techo de P15/P21/P45: **el premio de funding de 2025-26 no le gana a la letra**, con o sin staking.
  **Cerrado** el carry con ETH en staking; no se cambia de token ni de umbral.
- Error menor heredado de P48: la línea "componentes período completo" suma también la reserva (no decide; corregir
  si se reusa el tool).

### 17 Nov 2026 — P49 desbloqueos grandes de tokens: NO PASA (`tools/backtest_p49_unlocks.py`)

Criterio `docs/p49_desbloqueos_criterio.md` (`ad8d14b`). Calendario público de DefiLlama (`tools/p49_unlocks_data.py`),
cliffs ≥ 1% de lo circulante con insiders o inversores, corto del perpetuo de Binance de D−7 a D, funding real,
costo 0,20%. Descubrimiento 2022-2024.

- n=323 eventos (32 monedas, 122 semanas; 110 descartados porque el perpetuo todavía no existía): **neto +0,86% por
  evento**, mediana +1,79%, ganados 56%, pero **CI agrupado por semana [−1,49%, +3,20%]** y **mitades −0,27% / +1,98%**
  ⇒ fallan los criterios 2 y 3. Pasan 1, 4, 5 y 6.
- Lo que sí se ve: en semanas normales el corto de esas mismas monedas pierde (control p50 −1,45%) ⇒ la semana previa
  al desbloqueo rinde ~2,3 puntos mejor que una semana cualquiera de la moneda. Pero en absoluto no alcanza (las alts
  subieron en 2023-24 y el corto solo pierde menos). Descriptivo: los desbloqueos > 10% dan +5,6% (n=38) — elegido
  después de mirar, no vale. Después del desbloqueo (D→D+7) el corto pierde −0,55%.
- **Cerrado** el corto absoluto antes del desbloqueo; no se prueban otros tamaños, ventanas ni categorías. La versión
  relativa (corto la moneda contra una cesta, que es lo que el control sugiere) entra como P55 **solo sobre la reserva
  2025-26**, que nadie miró, porque la idea sale de mirar el descubrimiento.


Próximas: P53, P54, P55. Nuevas en la cola (17-nov): P55 (desbloqueos relativos, solo reserva), P56 (corto de
listados nuevos en perpetuos), P57 (vault HLP de Hyperliquid vs letra).

### 18 Nov 2026 — P53 deslistados de Binance: NO PASA (`tools/backtest_p53_deslistados.py`)

Criterio `docs/p53_deslistados_criterio.md` (`3cac83a`). Archivo público de anuncios "Delisting" de Binance (39 anuncios
"Will Delist ... on fecha", 2022 → oct-2026), corto del perpetuo USDⓈ-M desde la 1ra vela de 1 h después de anuncio +5 min
hasta el deslistado (o el cierre del perpetuo), funding real, costo 0,60%. Descubrimiento 2022-2024.

- De 71 monedas deslistadas, **53 no tenían perpetuo** y 6 ya no operaban a la hora de entrada ⇒ **n=12** (8 anuncios).
- Neto **+9,6% por evento**, mediana +14,2%, ganados 75%, control p95 +6,9%; pero **CI agrupado por anuncio [−7,1%,
  +24,6%]** y n < 25 ⇒ fallan los criterios 1 y 2. Pasan 3-6.
- Lo que se ve: el golpe grande es en la **primera hora** (−19% de media entre el anuncio y la entrada, no operable);
  después sigue cayendo, pero el corto **paga funding −3,6%** y tiene colas feas (REN −43%, BOND −26%: squeezes).
  En la mitad de los casos Binance cerró el perpetuo antes que el spot.
- Con 12 casos y squeezes de −43% no hay forma honesta de sostenerlo. **Cerrado** deslistados de Binance; no se prueban
  otras horas, otros exchanges (Bybit/OKX tendrían más perpetuos, pero sería buscar hasta que dé) ni el largo.

### 18 Nov 2026 — P54 comprar la stablecoin en depeg: NO PASA, en el borde (`tools/backtest_p54_depeg.py`)

Criterio `docs/p54_depeg_stablecoins_criterio.md` (`ef3ab63`). 10 stablecoins en dólares contra USDT en Binance (velas
1 h), compra al open siguiente a un cierre < 0,995, venta al volver a 0,999 o a los 7 días, costo 0,40%. Descubrimiento
2018 → 2024.

- n=121 operaciones en 25 episodios: **neto +0,20% por operación**, mediana +0,11%, ganadas 79%, **CI agrupado por
  episodio [+0,05%, +0,43%]**, control p95 −0,39%, **peor −1,7%**. Pasan 1, 2, 3, 4 y 6.
- **Falla el 5:** con el costo pesimista (0,80%) la media queda en **−0,20%**. El premio es del tamaño del costo.
- Lo que hay atrás: los episodios de 2018-19 son en realidad **USDT con premio** (USDT arriba de 1, no la otra moneda
  abajo); la plata grande es **un solo episodio** (USDC mar-2023: +8,8% en una operación; USDP +3,4% el mismo fin de
  semana). TUSD ene-2024 (el depeg que no volvió del todo) dio −0,3% por operación con −3,1% de caída intra-operación;
  FDUSD mar-2024 tocó −7,5% intra y salió +0,3%.
- Lectura honesta: comprar el pánico de las stablecoins **no pierde** y gana poco, pero no le sobra margen sobre un
  costo realista, y su valor depende de 1-2 eventos por década. **Cerrado**; no se prueban otros umbrales (0,99 /
  0,98), pares ni exchanges. Error mío de diseño: el par contra USDT mezcla "la moneda cae" con "USDT sube"; tenía que
  declararlo como parte de la hipótesis o medir contra USD.

### 18 Nov 2026 — P55 desbloqueos relativos, solo reserva 2025-26: NO PASA (`tools/backtest_p55_unlocks_relativo.py`)

Criterio `docs/p55_desbloqueos_relativos_criterio.md` (`96174c7`). Mismos eventos de P49, corto la moneda de D−7 a D y
largo por el mismo monto una cesta de igual peso de las otras monedas del universo sin evento en ±14 días (mediana 55
monedas), funding real de las dos patas, costo 0,40%. **Un solo disparo sobre 2025 → oct-2026**, que nadie había mirado.

- n=588 eventos (64 monedas, 95 semanas): **neto +0,59% por evento**, mediana +1,93%, ganados 62%, mitades +0,26% /
  +0,93%, control p95 +0,57%; **CI agrupado por semana [−0,85%, +1,83%]** ⇒ falla el criterio 2. Pasan los otros 5.
- Las patas: el corto solo dio +1,8% bruto (−0,23% de funding) y la cesta −0,84% (2025-26 fue malo para las alts, al
  revés que 2023-24 ⇒ esta vez el corto absoluto habría andado mejor que el relativo).
- **Las colas mandan:** HFT ago-2026 −244% (la moneda se triplicó en la semana), STO abr-2026 −140%. Sin el peor evento
  la media es +1,0%. Un corto de alt sin stop tiene pérdida ilimitada, y con la muestra de un año y medio no hay forma
  de saber si el +0,6% paga esas colas.
- Descriptivo (no decide, ya se vio en P49): los desbloqueos > 10% dan +4,0% (n=60); los de 1-3% pierden.
- **Cerrado desbloqueos de tokens del todo** (absoluto y relativo), como estaba declarado. No hay más muestra limpia.

Próximas: P56, P57, P58 (P47 sigue sin datos). Nuevas en la cola (18-nov): P58 (rendimiento fijo de Pendle vs letra),
P59 (atención en Wikipedia → reversión de alts), P60 (extensión de duración de fin de mes en bonos).

### 18 Nov 2026 — P56 corto de perpetuos recién listados (días 2 a 30): NO PASA (`tools/backtest_p56_listados_nuevos.py`)

Criterio `docs/p56_listados_nuevos_criterio.md` (`54ebe1b`). Todo perpetuo USDT de Binance con alta en 2023-2024 (incluye
los ya cerrados), corto del open del día 2 al del día 30, funding real, costo 0,30%; control = la misma moneda días 60-88.

- n=228 monedas (79 semanas): **neto −2,20% por moneda**, aunque la **mediana da +12,1%** y gana el 64% ⇒ la mayoría cae,
  pero las que suben se disparan: **NEIRO −486%** (una moneda que se multiplicó por 5,9 en el mes). CI agrupado
  [−10,4%, +5,8%], mitades −3,0% / −1,4%.
- El control (días 60-88) da **+5,4%**: las alts nuevas caen todo el tiempo, y el primer mes NO cae más que el tercero
  (diferencia −7,6%, CI cruza cero). Falla 4 de 6 criterios.
- Descriptivo: los tokens nuevos de verdad (n=130) dan −9,3%; las monedas viejas que reciben perpetuo, +7,2%.
- Lo mismo que P55: **un corto de alt sin stop pierde por las colas**, aunque la mayoría de las veces gane. **Cerrado** el
  corto de listados nuevos; no se prueban otros días, stops ni exchanges. Reserva no mirada.

### 18 Nov 2026 — P57 vault HLP de Hyperliquid vs letra: PASA descubrimiento y reserva (`tools/backtest_p57_vault_hlp.py`)

Criterio `docs/p57_vault_hlp_criterio.md` (`66ed51b`). Serie pública del vault (valor y PnL acumulado cada ~14 días),
rendimiento por tramo = ΔPnL / valor al inicio, menos la letra a 3 meses y 1%/año de costo.

| | tramos | rendimiento | premio s/ letra | CI95 premio | mitades | caída máx | peor tramo |
|---|---|---|---|---|---|---|---|
| descubrimiento may-23 → dic-24 | 50 | +83,3%/año | +77,2% | [+29, +132] | +131 / +33 | 5,8% | −4,4% |
| **reserva 2025 → nov-26** | 51 | **+14,4%/año** | **+9,5%** | [−0,8, +22,3] | +14,4 / +5,0 | **0,8%** | −0,8% |

- El descubrimiento está inflado: en 2023 el vault era chico ($0,1-2 M) y con depósitos grandes dentro de los tramos;
  con el valor promedio del tramo como denominador baja a +58,8%/año (descriptivo, agregado después de la 1ra corrida).
  **El número que vale es la reserva**: +14,4%/año en 2025 y +10,9% en 2026 (vault de ~$350 M), cayendo.
- Pasa los criterios declarados (en la reserva solo pedían premio > 0 y caída < 15%), pero **el CI de la reserva cruza
  cero** y la serie de 14 días no ve caídas dentro del tramo (el episodio JELLY de mar-2025 casi no aparece).
- Lo que la serie NO puede medir y es el riesgo real: contrato/exchange (Hyperliquid y el puente de Arbitrum).
- **No es trading ni lo opera AIdan**: es depositar USDC en el vault y esperar. No se activa nada; propuesta al user:

**Plan:** seguir la cuota del HLP en papel 3 meses (foto diaria del valor y PnL por la API pública, tarea propia, base
propia) y, solo si el user quiere, depositar un monto mínimo ($100-200) después.
**Razón:** es lo segundo que pasa en todo el proyecto (con el carry de funding) y el primero que pasa también la reserva.
**Pros:** sin adivinar precios, capital chico, retiro en 4 días, automatizable (no hay nada que operar).
**Contras:** el rendimiento viene bajando (141% → 44% → 17% → 11%); la ventaja sobre la letra es de ~9% con CI que
cruza cero; el riesgo que importa (hackeo, manipulación tipo JELLY, puente) no está en la serie; no es una mejora de
AIdan sino otra cosa.
**Opinión:** vale el papel (cuesta nada); plata real solo con un monto que el user acepte perder entero.

Próximas: P58 (Pendle), P59, P60.

### 19 Nov 2026 — P58 PT de stablecoins de Pendle al vencimiento: NO PASA en la reserva (`tools/backtest_p58_pendle_pt.py`)

Criterio `docs/p58_pendle_pt_criterio.md` (`3e62b75`). Mercados vencidos de Pendle (API pública, 13 cadenas, incluye
los que salieron mal), PT de stablecoins comprado hasta 90 días antes del vencimiento con TVL ≥ $1 M, aguantado hasta
el vencimiento, costo 0,6% (pesimista 1,2%), contra la letra a 3 meses.

| | mercados | rendimiento neto | premio s/ letra | CI95 agrupado | mitades | peor mes |
|---|---|---|---|---|---|---|
| descubrimiento (vencen hasta jun-2025) | 55 | +13,3%/año | **+8,7%** | [+4,7, +12,8] | +10,6 / +6,9 | −0,1% |
| **reserva jul-2025 → nov-2026** | 182 | +1,5%/año | **−2,3%** | [−11,0, +2,8] | +3,2 / −7,7 | **−25,5% (jul-2026)** |

- El descubrimiento pasó los 5 criterios (la corrida del 18-nov quedó sin commitear; se re-corrió hoy y da idéntico).
  **La reserva lo tira**: el rendimiento implícito al entrar bajó a ~10% y **7 de 182 PT terminaron por debajo de lo
  prometido** porque el subyacente se despegó (peor: PT-msUSD −65%; en jul-2026 vencieron 5 y perdieron 25% en
  promedio). El "rendimiento fijo" es fijo solo si la stablecoin de abajo sigue valiendo 1.
- Es exactamente el caso que avisa la rutina: un PASA en descubrimiento que no era hallazgo. **Cerrado** Pendle PT;
  no se prueban filtros por subyacente, TVL ni cadena (sería elegir después de ver las pérdidas).

### 19 Nov 2026 — P60 bonos largos (TLT) los últimos 3 días hábiles del mes: NO PASA en la reserva (`tools/backtest_p60_tlt_fin_de_mes.py`)

Criterio `docs/p60_tlt_fin_de_mes_criterio.md` (`d799319`). TLT con cierre ajustado (Yahoo), del cierre del 4to día
hábil antes del fin de mes al cierre del último, menos la letra y 0,05% de costo (pesimista 0,10%); control = bloques de
3 días del resto del mes.

| | ventanas | exceso medio | CI95 | mitades | le gana al resto (diferencia, CI) |
|---|---|---|---|---|---|
| descubrimiento 2004-2018 | 180 | +0,34% (≈+4,1%/año) | [+0,16, +0,54] | +0,33 / +0,36 | +0,36% [+0,16, +0,57] |
| **reserva 2019 → oct-2026** | 94 | +0,16% (≈+2,0%/año) | **[−0,10, +0,43]** | +0,31 / **+0,02** | +0,28% **[−0,01, +0,58]** |

- El efecto existía y se fue achicando: positivo todos los años 2019-2025 pero chico, y 2026 da −0,6%. La 2da mitad de
  la reserva (2023-26) es +0,02%: **el efecto publicado se arbitró**, como E3a (fixing) y Fase 5 (fin de mes).
- Descriptivo (no decide, no se cambia de instrumento después de mirar): IEF (bonos de 7-10 años) con la misma regla da
  +0,14% con CI que apenas no cruza en la reserva; ganancia ≈ +1,7%/año antes de impuestos sobre una cartera que pasa el
  95% del tiempo en efectivo. No alcanza para proponer nada y elegirlo ahora sería buscar el mejor instrumento.
- **Cerrado** el fin de mes en bonos.

### 20 Nov 2026 — P61 sUSDe de Ethena: pasa descubrimiento, NO PASA en la reserva (`tools/backtest_p61_p62_ahorro.py --p 61`)

Criterio `docs/p61_susde_criterio.md` (`937f963`). Precio diario de sUSDe en USD (DefiLlama/CoinGecko, incluye el
rendimiento y cualquier despegue de USDe), tramos de 28 días, contra la letra a 3 meses, costo 0,5%/año (pesimista 1,5%).

| | tramos | rendimiento | premio s/ letra | CI95 | mitades | caída máx |
|---|---|---|---|---|---|---|
| descubrimiento mar → dic-2024 | 11 | +12,2%/año | +6,9% | [+2,4, +10,8] | +8,7 / +5,4 | 3,0% |
| **reserva 2025 → oct-2026** | 23 | +5,5%/año | **+1,1%** | **[−0,2, +2,3]** | +2,1 / **+0,2** | 0,9% |

- Mismo patrón que P58 y P60: **el premio se fue achicando** a medida que el funding de cripto bajó (lo que ya había
  matado a P20 y P52). 2026 rinde +4,2% contra una letra de ~4% ⇒ premio ≈ 0. Cerrado sUSDe.

### 20 Nov 2026 — P62 sDAI de Sky: NO PASA en descubrimiento (`tools/backtest_p61_p62_ahorro.py --p 62`)

Criterio `docs/p62_sdai_criterio.md` (`08ee6ed`). Mismo método, sDAI desde oct-2023, costo 0,3%/año.

- n=16 tramos (oct-2023 → dic-2024): rendimiento +6,9%/año, **premio +1,5%/año, CI [−0,2, +4,0]**, mitades +1,7 / +1,4,
  caída máx 1,1%. Falla el criterio 2 (CI cruza cero). La tasa de ahorro paga apenas algo más que la letra, con riesgo
  de contrato encima. Reserva NO mirada. Cerrada.
- **Lectura de conjunto de los "rendimientos" (P50, P57, P58, P61, P62):** solo el HLP (P57) pasó la reserva y con CI
  que cruza cero; los demás se comieron su premio en 2025-26. En cripto el rendimiento sobre la letra existió en
  2023-24 y se está cerrando. No agregar más rendimientos de stablecoins a la cola.

### 21 Nov 2026 — P59 atención en Wikipedia → reversión de las alts: NO PASA (`tools/backtest_p59_wikipedia_atencion.py`)

Criterio `docs/p59_wikipedia_atencion_criterio.md` (`68aebaa`). **Cambio de implementación declarado, antes de mirar
vistas o precios:** la API REST de Wikipedia página por página devolvía 429 (y colgaba conexiones), así que el mapeo
usa la API de acción en lotes de 20 títulos, con el texto de la introducción en vez del resumen REST. Misma regla de
títulos, mismo filtro de palabras. El mapeo mecánico dio 54 monedas (3 artículos compartidos afuera) con algunos
errores evidentes (AMD → dram armenio, NOK → corona noruega, ONE → Harmony): no se corrigieron a mano (la regla es
fija) y agregan ruido. Solo 24 tienen vistas y precio en 2020-23 (media 17 elegibles por semana).

- 198 semanas: neto **+0,17%/semana, CI [−2,0, +2,2]**, mitades −0,88 / +1,23, pesimista −0,01%. Bruto +0,36% contra
  placebo media +0,62% y p95 +2,37% ⇒ **la señal real rinde menos que la señal con el tiempo roto**. Falla 4 de 5.
- La pata larga (+2,3%) y la corta (−1,9%) casi se cancelan: lo que mueve el resultado es la beta de las alts, no la
  atención. Universo chico y ruidoso. Cerrada; no se prueban otras ventanas, idiomas ni el signo contrario.

### 21 Nov 2026 — P63 comisiones de protocolos DeFi → token: NO PASA (`tools/backtest_p63_fees_defi.py`)
Criterio `docs/p63_fees_defi_criterio.md` (`60478bc`), declarado antes de bajar comisiones o precios. Mapeo fijo por
`symbol` de DefiLlama agrupado por protocolo padre: 294 monedas mapeadas, **32 con comisiones ≥ USD 50k/4 sem y
perpetuo**; 146 semanas con cartera desde 2021-03-15 (media 18 elegibles ⇒ ~3 por pata).
**Neto +0,72%/semana, CI95 bloques [−1,17%, +2,28%]** · mitades +1,71% / −0,27% · pesimista +0,58% · bruto +0,86%
contra placebo p95 +2,62% (media −0,05%) · pata larga +0,93%, corta −0,08% · por año 2021 +2,97% · 2022 +0,08% ·
2023 −0,47%. Cumple 1 y 4, falla 2, 3 y 5. Todo el número sale de 2021 (bull de DeFi con 3 monedas por pata);
desde 2022 es cero o negativo, y desplazar la señal al azar da resultados igual de grandes ⇒ ruido de cartera chica.
Reserva NO mirada. **Cerrado:** comisiones/ingresos de protocolos como señal; no probar otras ventanas, umbrales,
revenue ni el signo contrario. *(NO PASA con arnés que tiene control positivo desde P0.)*

### 23 Nov 2026 — P64 rebalanceo de fin de trimestre (acciones contra bonos): NO PASA (`tools/backtest_p64_rebalanceo_trimestral.py`)
Criterio `docs/p64_rebalanceo_trimestral_criterio.md` (`27a0e7d`). Últimos 5 días hábiles del trimestre, en contra de
lo que más subió en el trimestre (SPY contra TLT), largo-corto, costo 0,10% (pesimista 0,20%), 2004-2018.

- n=60: neto **+0,45%/ventana (≈+1,8%/año), CI [−0,19, +1,10]** · mitades +0,29 / +0,61 · pesimista +0,35 · le gana a
  los otros bloques de 5 días del trimestre (+0,55 contra −0,24, diferencia CI [+0,09, +1,50]). Falla el criterio 2.
  Peor ventana −8,0% (4T-2008). Con IEF, más chico (+0,23%).
- **Descriptivo que no decide pero hay que decir:** la misma regla en los fines de mes que NO son fin de trimestre da
  **+1,03%/ventana (n=120)**, el doble que el fin de trimestre ⇒ si hay algo, no es el rebalanceo trimestral sino una
  reversión acciones/bonos de fin de MES. Como lo vi acá, el descubrimiento de esa idea ya está mirado: entra a la cola
  como P71 con la reserva 2019-2026 como ÚNICA prueba (no se re-mide el descubrimiento ni se toca la regla).
- Reserva de P64 NO mirada. **Cerrado** el rebalanceo trimestral; no se prueban umbrales ni otras ventanas.

### 23 Nov 2026 — P65 índice de miedo y codicia de cripto, contrario semanal en BTC: NO PASA (`tools/backtest_p65_miedo_codicia.py`)
Criterio `docs/p65_miedo_codicia_criterio.md` (`6391be4`). Valor del domingo ≤20 ⇒ largo BTC la semana, ≥80 ⇒ corto
con el perpetuo (funding real), costo 0,10% por cambio. Feb-2018 → dic-2022.

- 58 semanas activas (41 largas, 17 cortas): neto **−1,25%/semana, CI [−4,83, +1,12]** · mitades +1,69 / −4,19 ·
  bruto −1,47% contra placebo (posiciones corridas en el tiempo) media +0,51% y p95 +2,25% ⇒ **peor que el azar**.
  Falla 4 de 5. Peor semana −25,4%.
- La pata larga en miedo extremo da +1,30%/semana (BTC incondicional +0,75%), pero vender en codicia extrema pierde
  **−7,28%/semana**: la codicia marca impulso, no techo. El índice tiene correlación +0,76 con el retorno de los 30 días
  previos ⇒ es casi precio pasado, no un dato nuevo.
- Reserva NO mirada. **Cerrado** el índice de miedo y codicia; no se prueba solo la pata larga, otros umbrales ni el
  signo contrario (sería buscar el mejor parámetro de algo que no pasó).

### 23 Nov 2026 — P66 adelanto al roll de commodities (WTI, USL contra USO): NO PASA (`tools/backtest_p66_goldman_roll.py`)
Criterio `docs/p66_goldman_roll_criterio.md` (`1750940`). Largo USL / corto USO en los días hábiles 1-4 del mes
(antes del roll de los índices), costo 0,20% (pesimista 0,40%), ene-2008 → dic-2014.

- n=84: neto **+0,11%/ventana (≈+1,4%/año), CI [−0,13, +0,37]** · mitades +0,37 / −0,14 · pesimista −0,09%. Días 1-4
  bruto +0,31% contra el resto del mes +0,05%: diferencia +0,26%, CI [−0,02, +0,55] (casi, pero cruza). Falla 4 de 5.
- Por año: todo sale de 2008-2009 (+0,5/+0,7%); 2010-2014 ≈ 0 o negativo ⇒ coincide con lo publicado (el efecto se
  arbitró). Días 5-9 (durante el roll) +0,21%: tampoco se ve una presión concentrada antes del roll.
- Reserva NO mirada. **Cerrado** el adelanto al roll; no se prueban otras ventanas, commodities ni ETFs.

### 23 Nov 2026 — P68 apostar contra la beta en cripto: NO PASA (`tools/backtest_p68_beta_cripto.py`)
Criterio `docs/p68_beta_cripto_criterio.md` (`3fae952`). Datos de P67 (`tools/fetch_p67_perps.py`, funding pedido desde
la primera vela, perpetuos cerrados incluidos). Largo el quintil de beta 90 d más baja, corto la más alta, pesos para
beta 0 y bruto 1, costo por rotación 0,15% (pesimista 0,30%). May-2020 → dic-2023, ~97 elegibles por semana.

- 191 semanas: neto **+0,46%/semana, CI bloques [−0,19, +1,27]** · mitades +1,10 / −0,17 · pesimista +0,39 · bruto
  +0,52% contra placebo (betas de otra semana) media +0,37% y p95 +0,79% ⇒ casi todo lo que gana lo gana también con
  las betas mezcladas. Falla 2, 3 y 5.
- Por año: 2020 +0,9% · 2021 +1,6% · 2022 −0,7% · 2023 +0,1%. Caída máx −39%, peor semana −11%. La beta realizada
  contra BTC quedó en +0,26 (la beta de 90 días no predice bien la de la semana) ⇒ ni siquiera es neutral.
- Correlación con P67: +0,11. Reserva NO mirada. **Cerrado** contra la beta en cripto; no se prueban otras ventanas,
  quintiles ni el signo contrario.

### 23 Nov 2026 — P69 prima de Upbit por moneda: NO PASA (`tools/backtest_p69_prima_upbit.py`)
Criterio `docs/p69_prima_upbit_criterio.md` (`997536c`). Velas diarias públicas de Upbit (lista actual de mercados KRW,
100 mapeados mecánicamente a perpetuos de Binance), prima relativa a BTC sin tipo de cambio (el KRW→USD es común y no
cambia el orden), media de 7 días; corto la prima más alta, largo la más baja, resto como P67. Jul-2020 → dic-2023.

- 175 semanas, ~35 elegibles: neto **−0,11%/semana, CI bloques [−0,98, +0,69]** · mitades −0,38 / +0,15 · pesimista
  −0,32 · bruto +0,09% contra placebo media +0,08% y p95 +0,57% ⇒ la señal no agrega nada. Falla 4 de 5.
- Peor semana **−45%**, caída máx −65%: el corto de lo que tiene prima en Corea sufre squeezes enormes (las monedas
  "de moda" en Upbit siguen subiendo). Correlación con P67 −0,23.
- Reserva NO mirada. **Cerrada** la prima de Upbit por moneda; no se prueban otras ventanas, otros exchanges coreanos
  ni el signo contrario.

### 23 Nov 2026 — P67 carry TRANSVERSAL de funding: pasa descubrimiento, NO PASA la reserva (`tools/backtest_p67_carry_transversal.py`)
Criterio `docs/p67_carry_transversal_criterio.md` (`40c5f4b`). Datos `tools/fetch_p67_perps.py` (todos los perpetuos
USDT de Binance que existieron, cerrados incluidos; funding pedido desde la primera vela). Cada lunes corto el quintil
de funding de 7 días más alto, largo el más bajo, peso igual, costo 0,15% por lado × rotación (pesimista 0,30%).

| | semanas | elegibles | neto/semana | CI95 bloques | mitades | pesimista | bruto vs placebo p95 | caída máx |
|---|---|---|---|---|---|---|---|---|
| Descubrimiento 2020-23 | 200 | 101 | **+0,70%** | [+0,21, +1,23] | +1,26 / +0,13 | +0,54 | +0,86 vs +0,41 | −15% |
| **Reserva 2024 → nov-26** | 151 | 191 | **−0,64%** | **[−1,17, −0,03]** | −0,26 / −1,01 | −0,80 | −0,48 vs +0,18 | **−64%** |

- El descubrimiento pasó los 5 criterios, pero ya avisaba: 2020-21 +1,3%/semana, 2022-23 +0,1/+0,2%.
- En la reserva se da vuelta: la pata larga (funding más negativo) cobra funding (+1,4%/semana) pero **pierde −2,0% de
  precio**: desde 2024 las monedas con funding negativo son las que se están cayendo de verdad (los cortos tienen
  razón). 2024 −0,3% · 2025 +0,1% · 2026 −1,8%.
- **Es el caso para el que existe la reserva**: un PASA de descubrimiento que no se sostiene. **Cerrado** el carry
  transversal de funding; no se prueban otras ventanas, umbrales, solo la pata corta ni el signo contrario. No entra a
  la cartera.

### 24 Nov 2026 — P71 reversión acciones/bonos de fin de mes, solo reserva: NO PASA (`tools/backtest_p71_reversion_fin_de_mes.py`)
Criterio `docs/p71_reversion_fin_de_mes_criterio.md` (`97448a8`). La regla de P64 sin tocar (últimos 5 días hábiles,
en contra de lo que más subió en el mes, SPY contra TLT, costo 0,10%) en los fines de mes que NO cierran trimestre,
medida SOLO en la reserva 2019-01 → 2026-10 (el descubrimiento ya estaba mirado como descriptivo de P64).

- n=63: neto **+0,25%/ventana (≈+2%/año), CI [−0,55, +1,07]** · mitades +0,38 / +0,13 · pesimista +0,15 · contra el
  resto del mes: diferencia +0,43%, CI [−0,49, +1,39]. Falla 1 y 2.
- 51% de ventanas positivas, mediana +0,48% bruto, y **todo el promedio sale de feb-2020 (+16,1%, el crash del covid)**:
  sin esa ventana el neto es 0,00%. Con IEF, igual (+0,21%, CI cruza cero). 2026 −1,5%.
- El +1,03% de 2004-2018 no se sostiene afuera. **Cerrada** la reversión acciones/bonos de fin de mes (y con P64, el
  rebalanceo de fondos de mezcla fija en general); no se prueban otras ventanas, umbrales ni ETFs.

### 24 Nov 2026 — P70 interés abierto apalancado, corte transversal semanal: NO PASA (`tools/backtest_p70_interes_abierto.py`)
Criterio `docs/p70_interes_abierto_criterio.md` (`9fd1af3`). OI en contratos a las 00:00 UTC del lunes (`metrics` de
data.binance.vision, 20.698 archivos-lunes), señal `y = Δln(OI 7 días) × retorno 7 días`; corto el quintil más alto
(apalancamiento nuevo persiguiendo el movimiento), largo el más bajo; armado, funding y costo de P67. Dic-2021 → jun-2024
(los `metrics` de las alts arrancan en dic-2021), ~147 elegibles por semana.

- 133 semanas: neto **+0,07%/semana, CI bloques [−0,30, +0,41]** · mitades −0,12 / +0,25 · pesimista −0,16 · bruto
  **+0,30% contra placebo media −0,04% y p95 +0,24%** ⇒ el OI SÍ ordena algo mejor que el azar, pero la cartera rota 1,5
  veces por semana y el costo (0,15% × rotación) se come casi todo. Falla 2, 3 y 4.
- La reversión pura de 1 semana (sin OI) da +0,04% bruto ⇒ lo poco que hay viene del OI, no de la reversión. Por año
  2022 −0,46% · 2023 +0,30% · 2024 +0,51%. Caída máx −29%, corr con BTC +0,21, con P67 −0,17.
- Reserva NO mirada. **Cerrado** el OI como señal transversal semanal; no se prueban otras ventanas, OI en USD,
  rebalanceo más lento ni el signo contrario (sería buscar el parámetro de algo que no pasó). *Queda anotado que el
  bruto le gana al azar: si en el futuro aparece un uso con rotación baja, empezar por acá con criterio nuevo.*

### 24 Nov 2026 — P72 re-correr P56, P59 y P63 con el funding completo: los tres siguen NO PASA (`tools/fix_p72_funding.py`)
Criterio `docs/p72_funding_completo_criterio.md` (`6c65b94`). Se rehízo el funding de los tres caches desde la primera
vela hasta el último funding que ya tenían (velas intactas, viejos en `px_funding_viejo/`): 548 + 602 + 758 archivos,
1.865 completados, 0 sin funding. Chequeo de sanidad: solo BTCUSDT con el primer funding 2 días después de la primera
vela (el perpetuo arrancó el 8-sep-2019 y el primer cobro fue el 10-sep: es el dato real). Los tools quedan con el
`startTime` corregido (una línea en P56 y P59; P63 usa el de P59). Mismos criterios, mismas semillas.

| | neto antes | neto ahora | CI ahora | criterios que pasa | veredicto |
|---|---|---|---|---|---|
| P56 listados nuevos (por moneda) | −2,20% | −2,36% (funding −0,16%) | [−10,5, +5,6] | 2 de 6 (igual) | NO PASA |
| P59 Wikipedia (por semana) | +0,17% | +0,11% | [−2,05, +2,13] | 1 de 5 (igual) | NO PASA |
| P63 comisiones DeFi (por semana) | +0,72% | +0,65% | [−1,24, +2,24] | 2 de 5 (igual) | NO PASA |

El funding que faltaba restaba poco (el de las dos patas se compensa) y en los tres empeora un poco el número. Quedan
cerrados con el dato bueno. Reservas NO miradas.

### 25 Nov 2026 — P73 momentum TRANSVERSAL de 3 semanas en cripto: NO PASA (`tools/backtest_p73_momentum_transversal.py`)
Criterio `docs/p73_momentum_transversal_criterio.md` (`c617628`). Datos y armado de P67 (`.cache_p67/disc`, mismo
universo, elegibilidad, funding, costo 0,15% × rotación). Cada lunes largo el quintil con mejor retorno de las 3 semanas
previas, corto el peor.

- 200 semanas (mar-2020 → dic-2023), ~101 elegibles: neto **+0,44%/semana, CI bloques [−0,15, +1,10]** · mitades
  **+1,20 / −0,31** · pesimista +0,30 · bruto +0,59% contra placebo p95 +0,54% (apenas arriba). Falla 2 y 3.
- Por año: 2020 +1,9% · 2021 +0,6% · **2022 −0,45% · 2023 −0,11%** ⇒ el mismo patrón que P40: el momentum de cripto
  existió en 2020-21 y se apagó después. Peor semana −23%, caída máx −38%. Corr con BTC −0,07, con P67 −0,04.
- Reserva NO mirada. **Cerrado** el momentum transversal semanal en cripto; no se prueban otras ventanas, saltear la
  última semana, deciles ni una sola pata.

### 25 Nov 2026 — P74 carry de P15 en Bybit, reglas congeladas: NO PASA por la letra (`tools/backtest_p74_funding_bybit.py`)
Criterio `docs/p74_funding_bybit_criterio.md` (`cc3bd83`). API pública v5 de Bybit (funding + open de las velas de 4 h de
las 00/08/16 UTC), simulador IMPORTADO de P15 sin tocar. El spot de Bybit arranca el 5-jul-2021 (SOL 21-oct-2021) ⇒ la
muestra empieza ahí, sin el 2020-21 de funding alto.

- Cartera BTC/ETH/SOL: **+2,66%/año sobre el capital, CI [+2,02, +3,41]**, mitades +3,6 / +1,7, caída máx **0,6%**, 3/3
  monedas > 0 ⇒ pasa 2, 3, 4 y 5. **Falla 1: la tasa libre media del período es 3,65%.**
- Por año: 2021 +7,8 · 2022 −0,3 · 2023 +3,7 · 2024 +6,1 · **2025 +0,9 · 2026 +0,0**.
- **La idea replica clavada:** Binance en la misma ventana da +2,65%/año (BTC +3,3, ETH +2,8, SOL +1,9 contra Bybit
  +3,4 / +2,8 / +1,8); correlación diaria entre los dos libros +0,57 ⇒ es el mismo premio, no otro (diversifica el riesgo
  de exchange, no el de mercado).
- **Lo que esto dice de P15/P19 (no es un hallazgo nuevo, lo confirma con otro exchange):** el carry existe y casi no
  tiene caída, pero **desde mediados de 2021 rinde menos que la letra del Tesoro**, y en 2025-26 está en cero. Lo que hizo
  pasar a P15 fue 2019-21. Se anota en `docs/cartera_de_lo_que_pasa.md`.
- Sin reserva (era la prueba fuera de muestra). No se cambia ninguna regla para que pase.

### 25 Nov 2026 — P75 cambio semanal del GDPNow → IEF: NO PASA (`tools/backtest_p75_gdpnow_bonos.py`)
Criterio `docs/p75_gdpnow_bonos_criterio.md` (`335ac41`). Archivo del GDPNow de la Fed de Atlanta (hojas
TrackingDeepArchives 2011-14, reconstrucción en tiempo real, + TrackingArchives 2014 → 28-oct-2026), señal = cambio del
nowcast del mismo trimestre de jueves a jueves; nowcast arriba ⇒ corto IEF de viernes a viernes, abajo ⇒ largo.

- 372 semanas con posición (sep-2011 → dic-2019): neto **−0,06%/semana, CI [−0,13, +0,02]** · mitades −0,01 / −0,11 ·
  pesimista −0,11 · bruto **−0,006%** contra placebo p95 +0,07% · acierto 50,5%. Falla 2, 3, 4 y 5.
- Largos +0,04% bruto (menos que IEF siempre largo, +0,055%), cortos −0,06% ⇒ no hay nada; el costo de dar vuelta la
  posición casi la mitad de las semanas lo vuelve negativo. Solo la parte en vivo (2014-07 →): −0,04%.
- Reserva NO mirada. **Cerrado** el GDPNow como señal semanal de bonos; no se prueban otros plazos, umbrales ni TLT.

### 26 Nov 2026 — P76 carry de P15 en Deribit, reglas congeladas: PASA el criterio, con la misma salvedad que P15 (`tools/backtest_p76_funding_deribit.py`)
Criterio `docs/p76_funding_deribit_criterio.md` (`713f3d8`). Funding horario real de Deribit (`interest_1h`, desde el
30-abr-2019), perpetuo de Deribit (open de 8 h), spot de Binance (cache de P15), simulador IMPORTADO de P15 sin tocar.

- Cartera BTC/ETH: **+3,75%/año sobre el capital, CI [+2,77, +4,88]**, mitades +5,3 / +2,2, caída máx **1,8%**, 2/2
  monedas > 0, letra media del período 2,87% ⇒ **pasan los 5 criterios.**
- Por año: 2019 +6,9 · 2020 +5,9 · 2021 +9,2 · 2022 −0,1 · 2023 +3,2 · 2024 +4,3 · **2025 +0,6 · 2026 +0,3**.
  **2022-26: +1,7%/año contra una letra media de 4,0%.** La diferencia con P74 (Bybit, NO PASA) es la ventana: Deribit
  tiene 2019-21, Bybit no. **No es un hallazgo nuevo: es el mismo premio de P15, que desde 2022 no le gana a la letra.**
- Binance en la misma ventana +5,6%/año (Deribit paga menos funding); correlación diaria Deribit-Binance +0,29, mensual
  +0,86 (ver la cartera combinada abajo).
- Sin reserva (era la prueba fuera de muestra). Entra a la cartera como "réplica en otro exchange". **No se propone
  sumarlo al papel de P19**: el libro de Binance ya mide el mismo premio y hoy rinde ~0.

### 26 Nov 2026 — Cartera combinada de lo que pasó (descriptivo, `tools/cartera_combinada.py`)
Primera medición de la cartera (pendiente desde el 20-nov). Retornos mensuales, jun-2023 → oct-2026 (41 meses, desde que
existen todos los libros), peso igual. Letra media 4,56%.
- Carry: Binance +2,7%/año · Bybit +2,7 · Deribit +2,5 · Hyperliquid +7,3 — **los cuatro debajo de la letra salvo HL**, y
  **correlación mensual entre ellos 0,86-0,96** ⇒ juntar exchanges reparte el riesgo de exchange, no el de mercado.
- Vault HLP: +47,7%/año en el período, pero **P57 ya mostró que 2023-24 está inflado por depósitos** (reserva 2025-26:
  +14%/año). Correlación con el carry 0,35-0,54: es lo único que diversifica.
- Cartera de los 5: +11,8%/año, caída máx 0,3%, peor mes −0,14% (−$1 con $1.000); por año 2023 +18,5 · 2024 +15,6 ·
  **2025 +4,8 · 2026 +1,9** ⇒ en lo reciente casi todo viene del HLP. P39 (venta de volatilidad) no entra: no hay libro
  diario comparable.

### 26 Nov 2026 — P77 capitulación de apalancamiento en BTC/ETH: NO PASA (`tools/backtest_p77_capitulacion_oi.py`)
Criterio `docs/p77_capitulacion_oi_criterio.md` (`f3cd174`). OI de los `metrics` diarios (BTC desde sep-2020; el de ETH
viene vacío hasta dic-2021), precio y funding de P15; evento = caída de OI en el 10% peor y precio abajo; largo 3 días
desde las 08:00 del día siguiente.
- Descubrimiento (→ 2023): **n=111, neto +0,31% por evento, mediana +0,04%, CI [−0,99, +1,62]**, acierto 50% · mitades
  +0,77 / −0,13 · BTC +0,41 / ETH +0,17 · control (caída igual sin caída de OI) −1,03% · placebo p95 +0,57%. Falla 2, 3 y 4.
- Le gana al control (después de una caída sin desapalancamiento el precio sigue cayendo), pero no al azar ni con firmeza.
  Reserva NO mirada. **Cerrado**; no se prueban otros percentiles, horizontes ni monedas.

### 26 Nov 2026 — P78 top traders de Binance contra la masa (transversal semanal): NO PASA (`tools/backtest_p78_top_traders.py`)
Criterio `docs/p78_top_traders_criterio.md` (`6a17ab7`). Señal = ln(posición largo/corto de los top traders) − ln(largo/corto
de todas las cuentas), última fila del domingo; largo el quintil donde los grandes están más largos que la masa, corto el
inverso; armado, costo y placebo de P67/P70.
- Descubrimiento: **solo 84 semanas** (30-may-2022 → 24-jun-2024; en 2022 casi todas las semanas quedan con <10 elegibles
  porque faltan archivos de metrics: 3.008 monedas-semana sin dato) · neto **+0,19%/semana, CI [−0,16, +0,59]** · mitades
  +0,19 / +0,20 · pesimista +0,06 · **bruto +0,33% contra placebo medio +0,37% y p95 +0,74%** ⇒ falla 1, 2 y 5.
- El placebo (señal de otra semana) gana lo mismo ⇒ lo que rinde es la estructura de la cartera, no la posición de los
  grandes. Corr con P70 −0,38, con P67 +0,08, con BTC −0,14.
- Reserva NO mirada. **Cerrado** el posicionamiento de top traders como señal transversal; no se prueban el signo
  contrario, otras columnas ni ventanas.

**Corrida del 26-nov:** P76 PASA lo declarado (pero 2022-26 debajo de la letra: mismo premio que P15), P77 y P78 NO
PASAN; primera medición de la cartera combinada. Nuevas en la cola: P82 (tendencia 12 meses multi-activo con ETFs),
P83 (pendiente de la curva → bonos largos), P84 (encuesta AAII contraria → SPY). Próximas: P79, P80, P81.

### 26 Nov 2026 (2da corrida) — P79 ciclo de subastas del Tesoro a 10 años → IEF: NO PASA (`tools/backtest_p79_subastas_tesoro.py`)
Criterio `docs/p79_subastas_tesoro_criterio.md` (`df4a706`). 263 subastas de la nota a 10 años (nuevas + reaperturas, sin
TIPS) de TreasuryDirect (fiscaldata daba 504); corto IEF 5 ruedas antes de la subasta, largo 5 ruedas después; 4 lados de
0,05%.
- Descubrimiento 2004-2014: **n=113, neto +0,03%/subasta, CI [−0,23, +0,30]** · mitades +0,17 / −0,11 · pesimista −0,17 ·
  bruto +0,23% contra placebo p95 +0,22% (pasa el 5 por poco) · acierto 59%. Falla 2, 3 y 4.
- **La pata que dice el paper no aparece:** antes de la subasta el bono NO baja (−0,01%); todo el bruto es la pata de
  después (+0,24%), que es casi lo mismo que tener IEF largo esas 10 ruedas (+0,25%) en una década de bonos alcistas.
  Reaperturas +0,32 vs nuevas +0,09 (descriptivo).
- Reserva NO mirada. **Cerrado** el ciclo de subastas a 10 años con ETF; no se prueban otros plazos, ventanas ni TLT.

### 26 Nov 2026 (2da corrida) — P80 prestar USD en el funding de Bitfinex: PASA descubrimiento y reserva, con premio chico hoy (`tools/backtest_p80_prestamo_bitfinex.py`)
Criterio `docs/p80_prestamo_bitfinex_criterio.md` (`793d0dd`). Velas diarias públicas del libro de préstamos en USD
(plazos 2-30 días), tasa del cierre × utilización × (1 − comisión 15%), −1%/año de entrada/salida, contra DTB3; el hackeo
de ago-2016 (−36,067%, devuelto con tokens BFX hasta abr-2017) incluido.
- **Corrección declarada:** la 1ra corrida sumaba retornos diarios aritméticos y el par hackeo −36% / devolución +56%
  inflaba el promedio ~4 puntos por año (daba +14,4%). Se corrigió antes de escribir esto a retornos del patrimonio en
  log, con la parte hackeada sin cobrar interés hasta la devolución. El criterio no cambió.
- Descubrimiento 2016-08 → 2021: **premio +9,96%/año sobre la letra, CI [+7,96, +12,37]** · mitades +11,5 / +8,4 ·
  pesimista (70% prestado, comisión 18%) +6,0 · 95% de los meses > 0 · sin devolución del hackeo +2,4%/año. **Pasa los 5.**
  Por año (rendimiento): 2016 +10 · 2017 +23 · 2018 +8 · 2019 +11 · 2020 +12 · 2021 +7.
- **Reserva 2022 → nov-2026: premio +0,96%/año, CI [+0,44, +1,50] ⇒ pasa (criterios 1 y 2)**, pero mitades +1,7 / +0,2,
  pesimista **−0,97%**, por año 2022 +3,2 · 2023 +1,1 · **2024 −0,8** · 2025 +0,9 · 2026 +0,4. Rendimiento bruto ~5-7%/año.
- **Lectura:** pasa lo declarado, pero es el mismo patrón del carry: la demanda de apalancamiento pagaba mucho hasta 2021
  y hoy el préstamo rinde casi lo mismo que la letra (con $1.000: ~$10/año más que la letra, con riesgo de exchange).
  Lo único nuevo es que **casi no se mueve con el carry** (correlación mensual 0,14-0,25) ⇒ entra a la cartera.
- Con α=0,05 y ~15 pruebas por semana, un PASA puede ser azar; acá el descubrimiento es muy firme (CI lejos de cero) y la
  reserva chica pero positiva ⇒ no parece azar, parece un premio real que se achicó.
- **Propuesta (para el OK del user):** Plan: seguir la tasa de préstamo de Bitfinex en papel 3 meses (foto diaria pública,
  sin cuenta). Razón: pasó las dos etapas y diversifica la cartera. Pros: sin claves ni órdenes, $500 alcanzan, sin
  precio que cubrir. Contras: hoy rinde ~1%/año sobre la letra y el peor caso es el exchange (−36% en 2016). Opinión: no
  vale la pena con plata real mientras la letra pague ~4%; sumar la tasa a la foto del shadow P19 cuesta poco y avisa si
  el premio vuelve.

### 26 Nov 2026 (2da corrida) — P81 SPY gestionado por volatilidad sin apalancamiento: NO PASA (`tools/backtest_p81_spy_vol_gestionado.py`)
Criterio `docs/p81_spy_vol_gestionado_criterio.md` (`9571a39`). SPY ajustado de Yahoo desde 1993, exposición mensual
min(1, σ*/σ de 21 días), σ* = 17,4% (media del descubrimiento), resto en la letra, 0,05% × rotación.
- Descubrimiento 1994-2009: **n=192 meses, Sharpe 0,385 vs 0,320 de SPY, diferencia +0,064, CI [−0,11, +0,26]** ·
  mitades **−0,06** / +0,15 · pesimista +0,06 · caída máx −39% vs −51% (pasa). Falla 2 y 3.
- Rinde +7,8%/año vs +7,5% de SPY con menos vol (12,5% vs 15,4%) y exposición media 90%; contra la mezcla constante con
  la misma vol (+6,9%) gana ~0,9 puntos, pero todo viene de 2000-09 (dos derrumbes largos); en los 90 pierde.
- Reserva NO mirada. **Cerrado** el manejo por volatilidad en el índice; no se prueban otras ventanas, objetivos de vol,
  apalancamiento ni otros ETFs.

**Corrida del 26-nov (2da):** P79 NO PASA (la caída previa a la subasta no aparece), **P80 PASA descubrimiento y
reserva** (préstamo de USD en Bitfinex; hoy solo +1%/año sobre la letra, pero casi sin correlación con el carry: entra a
la cartera), P81 NO PASA. Nuevas en la cola: P85 (arbitraje de fusiones con ETF), P86 (beta baja en sectores), P87
(premio de crédito high yield). Próximas: P82, P83, P84.

### 27 Nov 2026 — P82 tendencia de 12 meses multi-activo con 8 ETFs: NO PASA (`tools/backtest_p82_tendencia_12m_etfs.py`)
Criterio `docs/p82_tendencia_12m_etfs_criterio.md` (`bbd2b48`). SPY, EFA, EEM, TLT, IEF, GLD, DBC, VNQ ajustados de Yahoo;
cada fin de mes 1/8 en los que rindieron más que la letra en 12 meses, el resto en la letra; 0,05% × rotación.
- Descubrimiento mar-2007 → dic-2015: **n=106 meses, Sharpe 0,650 vs 0,328 del 1/8 siempre, diferencia +0,32, CI
  [−0,39, +0,85]** · mitades +0,41 / +0,24 · pesimista +0,31 · caída máx −9,1% vs −34,5% · azar p95 0,571 (le gana).
  Pasa 5 de 6; **falla el 2 (el CI cruza cero)**.
- Rinde +5,1%/año vs +4,0% con menos de la mitad de vol (7,1% vs 12,2%), exposición media 67%. Casi todo viene de 2008
  (+20 puntos); 2009-2012 pierde contra el 1/8 (−17% en 2009, al volver tarde).
- Lectura honesta: es el resultado más cercano a pasar de la noche, pero con 9 años la diferencia de Sharpe no se
  distingue de cero, y el criterio dice cerrado. Reserva NO mirada. **Cerrado**: no se prueban otras ventanas, otra lista
  de ETFs, pesos por volatilidad ni apalancamiento.

### 27 Nov 2026 — P83 pendiente de la curva del Tesoro → bonos largos: NO PASA (`tools/backtest_p83_pendiente_curva_bonos.py`)
Criterio `docs/p83_pendiente_curva_bonos_criterio.md` (`62ba0dc`). VUSTX ajustado de Yahoo (desde 1986), FRED `T10Y3M`;
cada fin de mes VUSTX si la pendiente supera su mediana del descubrimiento (S\* = 1,60), si no la letra.
- Descubrimiento 1987-2005: **n=228 meses, Sharpe 0,380 vs 0,481 de VUSTX siempre, diferencia −0,10, CI [−0,41, +0,23]**
  · mitades −0,13 / −0,08 · pesimista −0,11 · azar p95 0,573. Pasa solo el 5.
- La señal tiene algo de información (exceso del bono +0,42%/mes con la curva empinada contra +0,26% con la plana),
  pero con la curva plana el bono igual le gana a la letra ⇒ salirse cuesta más que lo que evita. Rinde +7,0%/año vs
  +8,5%.
- Reserva NO mirada. **Cerrado**: no se prueban otros umbrales, otras pendientes ni otros plazos.

### 27 Nov 2026 — P85 arbitraje de fusiones con ETF (MNA) contra la letra: NO PASA (`tools/backtest_p85_arbitraje_fusiones.py`)
Criterio `docs/p85_arbitraje_fusiones_criterio.md` (`6cdcfa2`). MNA ajustado de Yahoo (desde nov-2009), comprar y
mantener, 0,05% de entrada y de salida.
- Descubrimiento 2010-2017: **n=96 meses, exceso +2,74%/año sobre la letra, CI del exceso mensual [−0,0003%, +0,45%]**
  (toca cero por un pelo) · mitades +1,6% / +3,9% · **alfa +0,19%/año, beta 0,19** · correlación con SPY 0,49 ·
  Sharpe del exceso 0,60 · caída máx −7,8%. Falla el 2.
- Lo importante no es el pelo del CI sino el alfa: con beta 0,19 en un período en que SPY hizo +13,8%/año, casi todo
  el exceso es "un poco de índice"; el premio propio del arbitraje, neto de la comisión del fondo, es ~0,2%/año.
- Reserva NO mirada. **Cerrado** el arbitraje de fusiones por ETF.

**P84 (sentimiento AAII) sin datos:** la planilla de AAII está detrás de un detector de bots; no se esquiva. Queda en
cola por si aparece una fuente pública.

**Corrida del 27-nov:** P82 NO PASA (tendencia de 12 meses con ETFs: mejor Sharpe y mucho menos caída, pero el CI cruza
cero), P83 NO PASA (pendiente de la curva), P85 NO PASA (arbitraje de fusiones: casi todo es un poco de índice). P84
sin datos (AAII bloquea descargas automáticas). Nuevas en la cola: P88 (vender puts del S&P 500), P89 (sentimiento del
consumidor de Michigan, reemplazo de P84), P90 (momentum de industrias). Próximas: P86, P87, P88.

### 27 Nov 2026 (2da corrida) — P86 beta baja en sectores SPDR: NO PASA (`tools/backtest_p86_beta_baja_sectores.py`)
Criterio `docs/p86_beta_baja_sectores_criterio.md` (`f6b3f92`). 9 SPDR sectoriales y SPY ajustados de Yahoo; cada fin de
mes los 3 de beta (252 días) más baja a peso igual; 0,05% × rotación.
- Descubrimiento 2000-2012: **n=156 meses, Sharpe 0,242 vs 0,048 de SPY, diferencia +0,19, CI [−0,11, +0,64]** · mitades
  +0,24 / +0,20 · pesimista +0,19 · **azar p95 0,338** (no le gana). Falla 2 y 5.
- Rinde +4,4%/año vs +1,6% de SPY (caída máx −36% vs −51%), alfa +2,6%/año con beta 0,57. Pero los 9 sectores a peso
  igual hacen lo mismo (+4,4%, Sharpe 0,22): la ventaja es no estar cargado de tecnología en 2000, no la beta. Elige casi
  siempre consumo básico, servicios públicos y salud.
- Reserva NO mirada. **Cerrado**: no se prueban otras ventanas de beta, cantidad de sectores ni apalancamiento.

### 27 Nov 2026 (2da corrida) — P87 premio de crédito high yield (VWEHX − VFITX): NO PASA (`tools/backtest_p87_credito_high_yield.py`)
Criterio `docs/p87_credito_high_yield_criterio.md` (`a93d1fd`). Fondos de Vanguard ajustados de Yahoo, mensual.
- Descubrimiento 1992-2008: **n=204 meses, exceso −0,10%/mes (−1,2%/año), CI [−0,44%, +0,24%]** · mitades +0,25% /
  −0,45% · **alfa −0,17%/año** (beta acciones 0,31, beta Tesoro 0,28) · correlación con VFINX 0,60 · caída máx del
  exceso −45%. Falla los 4.
- Funcionó en los 90 (+3,7%/año) y se lo comió 2001-02 y 2008 (−5,5%/año en los 2000). El premio de crédito, neto de
  quiebras y de la comisión del fondo, no aparece contra el Tesoro.
- Reserva NO mirada. **Cerrado** el high yield por fondos.

### 27 Nov 2026 (2da corrida) — P88 vender puts cubiertos del S&P 500 (`^PUT`) contra SPY: NO PASA (`tools/backtest_p88_puts_sp500.py`)
Criterio `docs/p88_puts_sp500_criterio.md` (`f5b2611`). Índice CBOE PutWrite y SPY de Yahoo; costo de replicar 0,05%/mes
(pesimista 0,15%).
- Descubrimiento 1997-2010: **n=168 meses, Sharpe 0,459 vs 0,236 de SPY, diferencia +0,22, CI [+0,03, +0,57]** · mitades
  +0,28 / +0,17 · pesimista +0,12 · caída máx −33% vs −51% · **exceso sobre la letra +5,5%/año, CI mensual [−0,21%,
  +0,96%]**. Pasa 5 de 6; **falla el 5**.
- Rinde +8,0%/año vs +5,6% de SPY con menos vol (12% vs 17%), alfa +3,1%/año con beta 0,61; el peor mes es parecido
  (−17,7% vs −16,5%).
- Lectura honesta: es lo más cerca de pasar de la noche y la mejora sobre SPY sí es firme, pero el criterio pedía además
  que rindiera más que la letra con CI que no cruce, y en 14 años no se distingue. Además no entra con $500-1.000 (un put
  cubierto de SPY pide ~100 × el precio). Reserva NO mirada. **Cerrado**: no se prueban otros strikes, plazos ni BXM.

**Corrida del 27-nov (2da):** P86 NO PASA (beta baja en sectores = peso igual), P87 NO PASA (high yield contra Tesoro),
P88 NO PASA (vender puts: mejor que SPY pero no distinguible de la letra). Nuevas en la cola: P91 (prima de varianza →
índice), P92 (momentum de países con ETFs), P93 (prima excesiva de bonos de la Fed → índice). Próximas: P89, P90, P91.

### 28 Nov 2026 (rutina semanal) — P89 sentimiento del consumidor de Michigan contrario → S&P 500: NO PASA (`tools/backtest_p89_sentimiento_michigan.py`)
Criterio `docs/p89_sentimiento_michigan_criterio.md` (`ba7872b`). FRED `UMCSENT` mensual desde 1978 (se usa el del mes
anterior a la decisión), VFINX ajustado de Yahoo, letra DTB3.
- Descubrimiento mar-1981 → dic-2002: **n=262 meses, dentro 11% (30 meses), Sharpe 0,22 vs 0,35 de VFINX, diferencia
  −0,13, CI [−0,64, +0,41]** · mitades +0,00 / −0,22 · pesimista −0,14 · azar p95 0,43 (no le gana). Pasa solo el 5.
- Descriptivo: en los meses con el sentimiento en el piso el índice rindió +0,79%/mes sobre la letra contra +0,42% el
  resto ⇒ la dirección del paper aparece, pero son 30 meses y estar afuera el 89% del tiempo cuesta más de lo que suma.
- Reserva NO mirada. **Cerrado**: no se prueban otros cuantiles, ventanas, "alto ⇒ salir" ni la sub-serie de expectativas.
- Nueva en la cola: **P94** (efecto Halloween en el S&P 500). Próximas: P90, P91, P92.

### 30 Nov 2026 — P90 momentum de sectores SPDR (12-1, top 3): NO PASA (`tools/backtest_p90_momentum_sectores.py`)
Criterio `docs/p90_momentum_sectores_criterio.md` (`d548997`). Mismos datos que P86; cada fin de mes los 3 sectores con
mayor retorno 12-1 a peso igual contra los 9 a peso igual; 0,05% × rotación.
- Descubrimiento 2000-2012: **n=156 meses, Sharpe 0,189 vs 0,221, diferencia −0,03, CI [−0,32, +0,18]** · mitades
  +0,13 / −0,17 · pesimista −0,05 · azar p95 0,332 (no le gana). Falla los 5.
- Rinde +3,9%/año vs +4,4% de los 9 a peso igual, con algo menos de caída (−41% vs −49%); alfa −0,07%/año, beta 0,91.
  Funcionó un poco en los 2000 (+0,04) y perdió en 2010-12 (−0,35): el rebote de 2009 le pegó como dice la literatura.
- Reserva NO mirada. **Cerrado** el momentum de sectores.

### 30 Nov 2026 — P91 prima de varianza → S&P 500: NO PASA (`tools/backtest_p91_prima_varianza.py`)
Criterio `docs/p91_prima_varianza_criterio.md` (`b4c2b61`). VRP = VIX²/12 − varianza realizada de SPY en 21 días; con VRP
sobre la mediana del descubrimiento, SPY el mes siguiente; si no, la letra.
- Descubrimiento 1994-2009: **n=192 meses, dentro 50%, Sharpe 0,255 vs 0,320 de SPY, diferencia −0,07, CI [−0,48,
  +0,30]** · mitades −0,33 / +0,19 · pesimista −0,08 · azar p95 0,50 (no le gana). Pasa solo el 5.
- Descriptivo: la dirección del paper aparece (SPY rindió +0,51%/mes sobre la letra con prima alta vs +0,31% con prima
  baja; corr +0,18), y la regla cae mucho menos (−29% vs −51%), pero en los 90 estar afuera la mitad del tiempo costó más
  de lo que ahorró en 2000-09. Rinde +5,9%/año contra +7,5%.
- Reserva NO mirada. **Cerrado**.

### 30 Nov 2026 — P92 momentum de países con 15 ETFs (12-1, top 4): NO PASA (`tools/backtest_p92_momentum_paises.py`)
Criterio `docs/p92_momentum_paises_criterio.md` (`7110091`). 14 ETFs de iShares + SPY, cada fin de mes los 4 con mayor
retorno 12-1 a peso igual contra los 15 a peso igual; 0,10% × rotación.
- Descubrimiento may-1997 → dic-2010: **n=164 meses, Sharpe 0,377 vs 0,311, diferencia +0,07, CI [−0,17, +0,29]** ·
  mitades +0,11 / +0,02 · pesimista +0,04 · **azar p95 0,349 (le gana)**. Pasa 4 de 5; **falla el 2**.
- Rinde +8,9%/año vs +7,4% de los 15, con la misma vol y caída (−59% vs −56%); alfa +1,9%/año, beta 0,92.
- Lectura honesta: es lo más cerca de pasar de la noche y la dirección es la de la literatura, pero la diferencia es
  chica (+0,07 de Sharpe) y en 14 años no se distingue de cero; la segunda mitad (2004-10) casi no suma. Con 3 pruebas
  por noche, un 4/5 así es lo esperable por azar de vez en cuando. *Nota de redacción del criterio:* el paréntesis "el
  primer momentum usa mar-1996 → mar-1997" es del mes de decisión abr-1997; el primer mes medido (may-1997) usa abr-1996
  → mar-1997, como dice la regla 12-1. No cambia nada.
- Reserva NO mirada. **Cerrado**: no se prueban otras ventanas, cantidad de países ni emergentes.

**Corrida del 30-nov:** P90 NO PASA (momentum de sectores), P91 NO PASA (prima de varianza: la señal separa pero no paga
estar afuera), P92 NO PASA (momentum de países: 4 de 5 criterios, el CI cruza cero). Nuevas en la cola: P95 (encuesta de
crédito de los bancos → índice), P96 (oro y tasa real), P97 (reconstitución del Russell). Próximas: P93, P94, P95.

### 1 Dic 2026 — P93 prima excesiva de bonos (EBP) → S&P 500: NO PASA (`tools/backtest_p93_ebp_sp500.py`)
Criterio `docs/p93_ebp_sp500_criterio.md` (`ea56b30`). EBP del CSV de la Fed (mes m−1), VFINX ajustado de Yahoo, letra
DTB3; con la EBP bajo su mediana de 10 años, VFINX el mes siguiente; si no, la letra.
- Descubrimiento 1981-2002: **n=264 meses, dentro 48%, Sharpe 0,460 vs 0,329 de VFINX, diferencia +0,13, CI [−0,33,
  +0,56]** · mitades −0,08 / +0,30 · pesimista +0,12 · azar p95 0,456 (le gana apenas). Pasa 4 de 6; **fallan el 2 y el 3**.
- Descriptivo: la señal separa bien (VFINX +0,74%/mes sobre la letra con EBP baja vs +0,16% con EBP alta) y la regla cae
  mucho menos (−15% vs −45%) con el mismo rendimiento (+10,4% vs +10,7%/año), pero en los 90 perdió (−0,32).
- Ojo: la serie de la Fed se estima con toda la muestra (algo de mirar adelante) ⇒ el resultado real sería peor, no mejor.
- Reserva NO mirada. **Cerrado**.

### 1 Dic 2026 — P94 efecto Halloween en el S&P 500: NO PASA (`tools/backtest_p94_halloween.py`)
Criterio `docs/p94_halloween_criterio.md` (`5847150`). VFINX nov-abr, letra may-oct; control = cada año una ventana de 6
meses seguidos con arranque al azar.
- Descubrimiento 1981-2002: **n=264 meses, Sharpe 0,480 vs 0,329, diferencia +0,15, CI [−0,14, +0,48]** · mitades +0,15 /
  +0,15 · pesimista +0,14 · azar p95 0,476 (le gana por poco). Pasa 5 de 6; **falla el 2**.
- Rinde +11,3%/año vs +10,7% de VFINX con 10,5% de vol contra 15,9% y caída −18% vs −45%; de mayo a octubre el índice
  casi no le ganó a la letra (+0,02%/mes contra +0,86% de nov-abr).
- Lectura honesta: es lo más parejo de la noche (positivo en las dos mitades y en las 3 décadas), pero en 22 años la
  diferencia no se distingue de cero. Reserva NO mirada. **Cerrado**: no se prueban otros meses de corte ni índices.

### 1 Dic 2026 — P95 encuesta de crédito de los bancos (SLOOS) → S&P 500: NO PASA (`tools/backtest_p95_sloos_sp500.py`)
Criterio `docs/p95_sloos_sp500_criterio.md` (`dba2373`). FRED `DRTSCILM` (se usa la encuesta con fecha ≤ mes m−1), SPY;
con endurecimiento sobre su mediana de 10 años, la letra; si no, SPY.
- Descubrimiento jun-1993 → dic-2009: **n=199 meses, dentro 53%, Sharpe 0,696 vs 0,327, diferencia +0,37, CI [−0,22,
  +0,99]** · mitades +0,07 / +0,71 · pesimista +0,37 · azar p95 0,517 (le gana). Pasa 5 de 6; **falla el 2**.
- Rinde +9,2%/año vs +7,5% de SPY con la mitad de vol y caída −15% vs −51%. Pero cambia solo 0,5 veces por año (~8
  decisiones independientes en 16 años) y casi todo sale de esquivar 2001-02 y 2008; en los 90 perdió (−0,45).
- Reserva NO mirada. **Cerrado**: no se prueban otras preguntas de la encuesta, cuantiles ni ventanas.

**Corrida del 1-dic:** P93, P94 y P95 NO PASA, las tres por el mismo criterio (el CI de la mejora cruza cero). **Ojo al
leerlas juntas:** las tres son "salir del índice cuando hay riesgo" y deben su mejora a esquivar las mismas dos caídas
(2000-02 y 2008) ⇒ no son tres casi-PASA independientes sino uno solo repetido; probar más señales de este tipo sobre el
mismo período es buscar el mejor parámetro de algo que no pasó. Nuevas en la cola: P98 (deuda de margen de FINRA), P99
(emisión neta de acciones), P100 (prima por plazo del Tesoro → bonos, escalera A). Próximas: P96, P97, P98.

### 2 Dic 2026 — P96 oro y tasa real (DFII10) → GLD: NO PASA (`tools/backtest_p96_oro_tasa_real.py`)
Criterio `docs/p96_oro_tasa_real_criterio.md` (`53be0af`). Último DFII10 del mes contra el de 3 meses antes; si bajó, GLD
el mes siguiente; si no, la letra.
- Descubrimiento dic-2004 → dic-2014: **n=121 meses, dentro 59%, Sharpe 0,364 vs 0,505 de GLD, diferencia −0,14, CI
  [−0,55, +0,24]** · mitades −0,33 / +0,09 · pesimista −0,15 · azar p95 0,711 (ni la mediana del azar le gana: 0,365).
  **Falla los 6.**
- La señal no separa ni en el sentido esperado: GLD rindió +0,76%/mes sobre la letra con la tasa real bajando y +0,84%
  con la tasa subiendo. Cae menos (−26% vs −37%) solo por estar 41% afuera.
- Reserva NO mirada. **Cerrado**: no se prueban otras ventanas, el nivel, otros plazos ni el dólar como filtro.

### 2 Dic 2026 — P97 reconstitución del Russell (IWM contra SPY): NO PASA (`tools/backtest_p97_russell.py`)
Criterio `docs/p97_russell_reconstitucion_criterio.md` (`f45bc3e`). Largo IWM / corto SPY del último día hábil de abril al
último viernes de junio, costo 0,20% por año.
- Descubrimiento 2001-2013: **n=13 años, media neta +1,53%, CI [−0,22%, +3,33%]** · mitades +2,24% / +0,70% · pesimista
  +1,33% · mediana +0,79% · 8/13 positivos · azar (misma cantidad de ruedas en otro momento del año) mediana +0,52%, p95
  +1,84%. Pasa 4 de 6; **fallan el 2 (CI) y el 6 (azar)**.
- Lectura: una parte de la ganancia es que las chicas le ganaron a las grandes en esos años en cualquier ventana (el azar
  da +0,5%); lo que queda propio de la ventana (~+1%) no se distingue de cero con 13 años, y la mitad reciente es más
  chica (+0,7%), consistente con que se arbitró. La pata inversa (descriptiva) +0,4% en 10 ruedas, nada.
- Reserva NO mirada. **Cerrado**: no se prueban otras fechas, IWM solo ni la pata inversa.

### 2 Dic 2026 — P98 deuda de margen de FINRA → S&P 500: NO PASA (`tools/backtest_p98_deuda_margen.py`)
Criterio `docs/p98_deuda_margen_criterio.md` (`2ae3835`). Crecimiento de 12 meses de la deuda de margen (dato del mes
m−2) sobre su percentil 80 de 10 años ⇒ letra; si no, SPY.
- Descubrimiento abr-2001 → dic-2011: **n=129 meses, dentro 87%, Sharpe 0,239 vs 0,124 de SPY, diferencia +0,12, CI
  [−0,02, +0,39]** · mitades +0,02 / +0,19 · pesimista +0,11 · azar p95 0,314. Pasa 4 de 6; **fallan el 2 y el 6**.
- La señal separa en el papel (SPY −1,0%/mes sobre la letra en los meses afuera vs +0,34% adentro) pero son ~17 meses
  afuera en 11 años y la caída máxima casi no cambia (−47% vs −51%) ⇒ no esquivó 2008.
- **Es la cuarta de la familia "salir del índice cuando hay riesgo" (P93, P95, P98) que queda con el CI cruzando cero
  sobre el mismo período.** Reserva NO mirada. **Cerrado**: no se prueban otros percentiles, ventanas ni los saldos
  acreedores.

**Corrida del 2-dic:** P96 NO PASA (oro y tasa real: la señal ni separa), P97 NO PASA (Russell: +1,5%/año pero no se
distingue del azar ni de que las chicas ya ganaban), P98 NO PASA (deuda de margen: cuarta de la familia "salir del índice
cuando hay riesgo" con el CI cruzando cero; no se suman más de esa familia sobre 1990-2012). Nuevas en la cola: P101
(presión de cobertura en commodities, A), P102 (liquidez neta de la Fed → BTC, C), P103 (mes de dividendo, B), P104 (LP
USDC/USDT en Uniswap, A). Próximas: P99, P100, P101.

### 3 Dic 2026 — P99 emisión neta de acciones (Fed Z.1) → S&P 500: NO PASA (`tools/backtest_p99_emision_acciones.py`)
Criterio `docs/p99_emision_acciones_criterio.md` (`3b9e71b`). Emisión neta de 4 trimestres / saldo a valor de mercado
(FRED `BOGZ1FU103164103Q` y `NCBEILQ027S`, usable 3 meses después del trimestre); sobre su mediana de 10 años ⇒ letra.
- Descubrimiento 1981-2002: **n=264 meses, dentro 48%, Sharpe 0,229 vs 0,329 de VFINX, diferencia −0,10, CI [−0,43,
  +0,23]** · mitades −0,05 / −0,07 · pesimista −0,10 · azar p95 0,456. Pasa 1 de 6 (solo el 5).
- Por década: 80s +0,12 · **90s −0,93** (las empresas emitían en la burbuja y el índice siguió subiendo) · 2000-02 +0,99.
  Dato revisado (no el que se conocía en su momento): límite declarado, no cambia el veredicto.
- Reserva NO mirada. **Cerrado**: no se prueban otras ventanas, cuantiles ni las recompras solas. Con esto son 5 de la
  familia "salir del índice" sin pasar.

### 3 Dic 2026 — P100 prima por plazo ACM → bonos intermedios (VFITX): NO PASA (`tools/backtest_p100_prima_plazo.py`)
Criterio `docs/p100_prima_plazo_criterio.md` (`6fcc5d2`). ACMTP10 de fin de mes sobre su mediana de 10 años ⇒ VFITX el
mes siguiente; si no, la letra.
- Descubrimiento dic-1991 → dic-2008: **n=205 meses, dentro 31%, Sharpe 0,636 vs 0,627 de VFITX, diferencia +0,01, CI
  [−0,50, +0,44]** · mitades +0,29 / −0,22 · pesimista −0,00 · azar p95 0,610 (le gana). Pasa 3 de 6; fallan 2, 3 y 4.
- La señal SÍ separa (VFITX sobre la letra +0,62%/mes con prima alta vs +0,12% con prima baja), pero estar afuera el 69%
  del tiempo en años de tasas bajando cuesta lo mismo que gana ⇒ mismo riesgo/retorno que tener los bonos siempre.
- Reserva NO mirada. **Cerrado**: no se prueban otros plazos, cuantiles ni TLT.

### 3 Dic 2026 — P101 presión de cobertura en commodities con ETFs: NO PASA (`tools/backtest_p101_presion_cobertura.py`)
Criterio `docs/p101_presion_cobertura_criterio.md` (`2caaf68`). COT legacy (comerciales netos / interés abierto), largo
2 más cortos y corto 2 más largos entre GLD, SLV, USO, UNG, CORN, WEAT, SOYB.
- Descubrimiento oct-2011 → dic-2018: **n=87 meses, media −0,32%/mes neta, CI [−1,45%, +1,33%]** · mitades +0,63% /
  −1,25% · pesimista −0,39% · Sharpe −0,13 vs azar p95 0,50 · caída máx −66%. **Falla los 6.**
- La regla casi no rota: largo GLD 74/87 meses y SLV 52, corto WEAT 73 y UNG 65 ⇒ el nivel de cobertura es estructural
  de cada mercado (los productores de oro siempre cubren), no una señal. Las dos patas perdieron contra el promedio.
- Reserva NO mirada. **Cerrado**: no se prueban promedios de otras ventanas, 1 contra 1 ni la versión con cambios del HP.

**Corrida del 3-dic:** P99, P100 y P101 NO PASA. Nuevas en la cola: P105 (contraparte de los traders de perpetuos con
JLP/GLP, A), P106 (momentum de factores con la biblioteca de Ken French, A), P107 (rebote de las que salen del S&P 500,
B). Próximas: P102, P103, P104.

### 4 Dic 2026 — P102 liquidez neta de la Fed → BTC semanal: NO PASA (`tools/backtest_p102_liquidez_fed_btc.py`)
Criterio `docs/p102_liquidez_fed_btc_criterio.md` (`accfe6e` + enmienda 1 `258edd4`). L = WALCL − TGA − RRP; si subió en 4
semanas ⇒ BTC del viernes al viernes siguiente, si no la letra; costo 0,10% por cambio.
- **Enmienda 1 (error mío de unidades):** `WTREGEN` está en millones, no en miles de millones; la 1ra corrida (con la TGA
  pesando 1000 veces más) dio NO PASA en los 6. Se corrigió solo la unidad, sin tocar nada más, y se volvió a correr.
- Descubrimiento ene-2015 → dic-2021: **n=366 semanas, dentro 55%, Sharpe 1,246 vs 1,293 de BTC, diferencia −0,05, CI
  [−0,66, +0,40]** · mitades −0,31 / +0,23 · pesimista −0,07 · azar (Markov, mismos cambios) p95 1,35. Pasa 1 de 6 (el 5).
- La señal separa en el papel (BTC +2,6%/semana sobre la letra con liquidez subiendo vs +1,0% bajando) y achica la caída
  máxima (−54% vs −82%, por 2018), pero estar afuera el 45% de las semanas en años de tendencia cuesta lo mismo que gana
  ⇒ mismo riesgo/retorno que tener BTC siempre. Mismo patrón que P100.
- Reserva NO mirada. **Cerrado**: no se prueban otras ventanas, umbrales, ETH ni la versión diaria.

### 4 Dic 2026 — P103 prima del mes de dividendo en el S&P 100: NO PASA (`tools/backtest_p103_mes_dividendo.py`)
Criterio `docs/p103_mes_dividendo_criterio.md` (`861004d`). Largo las que tuvieron ex-dividendo en el mismo mes del año
anterior (~20 acciones), corto el resto (~65), pesos iguales, composición actual (101 tickers, todos con datos).
- Descubrimiento ene-2001 → dic-2012: **n=144 meses, bruta −0,07%/mes, neta −0,21%, CI [−0,45%, +0,11%]** · mitades
  −0,37% / −0,04% · pesimista −0,34% · azar p95 +0,30% · 45% de meses positivos. **Falla los 5.**
- La pata larga sola tampoco: −0,04%/mes contra el promedio. En estas acciones grandes y muy seguidas el efecto publicado
  (~0,4-0,5%/mes en el universo amplio) no aparece, ni bruto. La rotación (2,7 por mes) se come 0,13%/mes adicional.
- Reserva NO mirada. **Cerrado**: no se prueban el S&P 500, la predicción por 3/6/9 meses ni solo la pata larga.

### 4 Dic 2026 — P104 LP USDC/USDT 0,01% en Uniswap v3 contra la letra: NO PASA (`tools/backtest_p104_lp_usdc_usdt.py`)
Criterio `docs/p104_lp_usdc_usdt_criterio.md` (`768aeae`). Comisiones diarias de DefiLlama (`apyBase`), valor al mínimo
de USDC y USDT (pesimista ante un despegue), gas de entrada+salida por año con USD 1.000.
- **Ethereum** (criterio principal) 28-mar-2022 → dic-2024, 975 días: LP +5,72%/año vs letra +4,31% ⇒ **+1,4% antes de
  gas, −2,59% después** (USD 40 = 4% del capital), CI [−4,04%, −0,84%], mitades −3,2% / −2,0%. Caída máx −2,6% (el
  despegue de USDC, se recuperó en días). Pasa 2 de 5 (4 y 5).
- **Arbitrum** (robustez) jun-2023 → dic-2024: +2,63%/año neto, CI [+0,45%, +4,53%], caída máx −0,1%. **No cambia el
  veredicto**: el criterio principal era Ethereum, y elegir la red que salió bien después de mirar es exactamente lo que el
  gate prohíbe. Además el pool de Arbitrum tiene ~USD 0,7 M de TVL (el rendimiento promedio de un pool chico es ruidoso y
  un LP nuevo lo diluye). Queda anotado como dato, no como hallazgo.
- Lectura: el premio por dar liquidez entre dos dólares existe pero es ~1-3%/año sobre la letra, del orden del costo fijo
  con capital chico. Reserva NO mirada. **Cerrado**: no se prueban otros pools, redes, Curve ni rangos.

**Corrida del 4-dic:** P102 NO PASA (liquidez de la Fed → BTC: separa algo pero empata con BTC siempre; hubo un error mío
de unidades, corregido con enmienda), P103 NO PASA (mes de dividendo en el S&P 100: ni bruto), P104 NO PASA (LP
USDC/USDT: +1,4%/año sobre la letra en Ethereum antes de gas, negativo después con USD 1.000; Arbitrum positivo pero no
era el criterio principal). Nuevas en la cola: P108 (ángeles caídos ANGL contra HYG, B), P109 (bonos catastróficos SRRIX,
A, diversificador de la cartera), P110 (compras de insiders de la SEC, C). Próximas: P105, P106, P107.

### 5 Dic 2026 — P106 momentum de factores (biblioteca de Ken French): NO PASA (`tools/backtest_p106_momentum_factores.py`)
Criterio `docs/p106_momentum_factores_criterio.md` (`a2e9d11`). Los 6 factores (Mkt-RF, SMB, HML, RMW, CMA, Mom),
estar en los que sumaron > 0 en los 12 meses previos (peso igual), contra los 6 siempre; datos hasta sep-2026.
- Descubrimiento 1964-07 → 1993-12, **n=354 meses: Sharpe 1,098 vs 1,387, diferencia −0,29, CI [−0,57, −0,02]** ·
  mitades −0,12 / −0,48 · pesimista −0,33 · azar (misma cantidad de factores) p95 1,080. Pasa 2 de 6 (5 y 6).
- **La persistencia existe** (factor con 12m>0 rinde +0,57%/mes el mes siguiente vs +0,10%; le gana al azar), y el
  exceso sube (+6,7%/año vs +5,1%), pero tener ~4 de 6 factores en vez de los 6 sube la vol de 3,7% a 6,1%: la
  diversificación entre factores vale más que la persistencia. Mom es el único que no separa (+0,85% vs +0,86%).
- Reserva NO mirada. **Cerrado**: no se prueban otras ventanas, top-k, factores de industria/internacionales ni la
  versión con volatilidad (lo dice el criterio). Nueva en la cola: P111 (carry de funding en dYdX v4).


### 7 Dic 2026 — P108 ángeles caídos (ANGL contra HYG): NO PASA (`tools/backtest_p108_angeles_caidos.py`)
Criterio `docs/p108_angeles_caidos_criterio.md` (`84eefaf`). Largo ANGL, corto HYG, mensual, costo 0,10%/mes.
- Descubrimiento may-2012 → dic-2018, **n=80 meses: bruta +0,24%/mes, neta +0,14%, CI [−0,04%, +0,39%]** · mitades
  +0,14% / +0,14% · pesimista +0,04% · alfa sobre SPY/IEF +0,11%/mes, CI [−0,08%, +0,37%] (betas +0,02 / +0,06).
  Pasa 3 de 5 (1, 3, 4); falla el CI y el alfa.
- Lectura: el diferencial es positivo y parejo (+1,7%/año neto, igual en las dos mitades) pero chico frente al ruido de
  80 meses. Reserva NO mirada. **Cerrado**: no se prueban otros ETFs de bonos caídos, mezclas HYG/IEF ni ventanas.

### 7 Dic 2026 — P107 rebote de las excluidas del S&P 500: SIN VEREDICTO (`tools/backtest_p107_rebote_exclusion.py`)
Criterio `docs/p107_rebote_exclusion_sp500_criterio.md` (`5d079fb`). 28 salidas "por capitalización" 2000-2012 (de 147 en
toda la tabla de Wikipedia 1976-2026): **19 no tienen precio en Yahoo** (RRD, EK, FNM, FRE, CFC, BS, ODP, AKS, ...: las
que quebraron o se compraron), 1 con serie insuficiente ⇒ **n=8 < 25 = sin veredicto** (el criterio lo dice: no es PASA).
- Es exactamente el sesgo de supervivencia declarado: lo medible son las que se recuperaron. No se mira la reserva ni se
  baja el umbral. Haría falta precios de acciones deslistadas (CRSP, pago): sin fuente gratis. **Cerrado** en forma gratuita.

### 7 Dic 2026 — P105 JLP (Jupiter) cubierto con perpetuos: NO PASA por validez (`tools/backtest_p105_jlp_cubierto.py`)
Criterio `docs/p105_jlp_contraparte_criterio.md` (`5202aae`, con enmienda de diseño declarada antes: GLP fuera porque su
precio no incluye el 70% de las comisiones; regresión en vez de pesos publicados, que no hay gratis).
- Descubrimiento dic-2023 → dic-2024, 310 días: alfa cubierto neto **+78,6%/año**, CI [+44,6%, +115,9%], mitades
  +106% / +51%, pesimista +77% (JLP sin cubrir +93,8%). **Falla el criterio 5: R² = 0,09 < 0,50** (betas SOL/ETH/BTC
  0,03 / 0,01 / 0,12) ⇒ los 3 activos no explican al JLP en esta serie diaria y la "cobertura" no cubre nada: el +79% es
  básicamente el retorno del JLP (con la suba de SOL de 2024), no un alfa. Criterio de validez puesto justo para esto.
- Posible causa (no se corrige después de mirar): precio diario de DefiLlama con marcas de tiempo no alineadas a Yahoo y
  ~85 días faltantes. Reserva NO mirada. **Cerrado** en esta forma; reabrirla exigiría los pesos históricos del pool como
  pregunta nueva.

**Corrida del 7-dic:** P105 NO PASA (validez), P107 SIN VEREDICTO (sesgo de supervivencia), P108 NO PASA. Nuevas en la
cola: P112 (spin-offs, B), P113 (interés corto de FINRA, C), P114 (curva de futuros del VIX, A), P115 (convertibles, A).
Próximas: P109, P110, P111.

### 8 Dic 2026 — P109 bonos catastróficos (SRRIX): NO PASA (`tools/backtest_p109_bonos_catastroficos.py`)
Criterio `docs/p109_bonos_catastroficos_criterio.md` (`ffea9da`). Yahoo da SRRIX con 1 precio por mes (fechado el día 1) ⇒ se
usó el primer precio de cada mes para todos los activos (aclarado en el tool). Descubrimiento 2014-2019, **n=72 meses: exceso
sobre la letra −0,38%/mes (−4,5%/año), CI95 [−0,90%, −0,01%]**, mitades +0,07% / −0,83%, alfa sobre SPY/IEF −0,49%/mes, Sharpe
−0,49, peor mes −14,2%, caída máx −29% (huracanes de 2017), correlación con SPY +0,06, autocorrelación lag-1 −0,06 (no hay
alisado visible). Falla los 5 criterios. Es un buen diversificador (corr ≈ 0) pero en este período no pagó. Reserva NO mirada.
**Cerrado**: no se prueban otros fondos de cat bonds ni ventanas.

### 8 Dic 2026 — P110 compras de insiders (Form 4) en el S&P 500: NO PASA (`tools/backtest_p110_insiders.py`)
Criterio `docs/p110_insiders_form4_criterio.md` (`1f32a64`). 79 trimestres de datos de la SEC (2006q1–2026q1; los de 2026q2-q3
aún no están publicados) → 687.190 compras en mercado abierto; 498 de 503 acciones actuales con precio. Descubrimiento (señales
abr-2006 → dic-2015, **116 meses válidos**, grupo A ≈ 9 acciones): **diferencial neto +0,57%/mes (+6,8%/año), CI95
[−0,01%, +1,28%]**, mitades **+1,28% / −0,14%**, positivos 52% de los meses; le gana al azar (p ≈ 0,000, control −0,10%/mes).
Pasa 1, 4 y 5; falla el CI (por 0,01) y la 2ª mitad. Lectura: el efecto existe pero se concentra en 2006-2010 (rebote
post-crisis, comprar donde los directivos compraban en pánico); en 2011-2015 desaparece. Con el sesgo de supervivencia (S&P
actual) a favor, el resultado sigue sin cumplir. Reserva NO mirada. **Cerrado**: no se prueban otros umbrales (≥1, ≥3 compradores),
ventanas ni subconjuntos por tamaño o cargo.

### 8 Dic 2026 — P111 carry de funding en dYdX v4: PASA descubrimiento, NO PASA reserva (`tools/backtest_p111_funding_dydx.py`)
Criterio `docs/p111_funding_dydx_criterio.md` (`0b92b83`). Funding horario del indexer de dYdX sumado a 8 h, spot de Binance,
costo 0,43% por ida y vuelta; BNB excluida (sin 12 meses en dYdX), 9 monedas.
- **Descubrimiento nov-2023 → dic-2024 (1.243 ranuras): +9,49%/año, CI95 [+6,59%, +12,98%]**, mitades +13,9% / +5,1%, caída
  máx 1,08%, 9/9 monedas > 0, tasa libre 5,18% ⇒ pasa los 5. Binance en la misma ventana: +6,28%; correlación diaria dYdX-Binance +0,29.
- **Reserva 2025-26 (2.096 ranuras): +0,69%/año, CI [−2,31%, +3,70%]**, tasa libre 3,97%, 8/9 monedas > 0 pero chico ⇒ falla
  1 y 2. Binance en la misma ventana +0,43%.
- Lectura: confirma por tercera vez (Bybit P74, Hyperliquid P21-A, ahora dYdX) que el carry de funding rindió en 2023-24 y
  en 2025-26 rinde ≈ 0 en todos los exchanges. **No es un hallazgo nuevo ni suma a la cartera**: una ventana alcista pasada.
  (Ojo con el azar: 1 PASA de descubrimiento entre ~15 pruebas semanales no vale sin la reserva, y la reserva dijo no.)
  Cerrado: no se prueban otros umbrales ni subconjuntos de monedas.

**Corrida del 8-dic:** P109 NO PASA, P110 NO PASA, P111 NO PASA en la reserva. Nuevas en la cola: P116 (preferentes PFF vs
LQD, A), P117 (préstamos bancarios BKLN, A), P118 (baja volatilidad / apuesta contra el beta, A). Próximas: P112, P113, P114.

### 9 Dic 2026 — P112 escisiones (spin-offs) del S&P 500: SIN DATOS
Antes de declarar el criterio se contó (sin mirar ningún retorno) cuántas hijas trae la única lista gratis con fecha: los
cambios del S&P 500 en Wikipedia (`.cache_p107/changes.csv`). Son ~40 en 2007-2026 y ~20 en cualquier ventana de
descubrimiento razonable, varias deslistadas (Motorola Mobility, Baxalta, Columbia Pipeline, CSRA) sin precio en Yahoo, y la
lista de "mayores escisiones" de Wikipedia tiene 15 filas. Con el mínimo de n=25 del propio texto de la propuesta, no se
puede medir. Además, las hijas que entran al S&P 500 el día de la escisión no sufren la venta forzada que propone la
hipótesis (siguen en el índice). **Sin datos**: se reabre solo si aparece una lista completa y gratis de escisiones.

### 9 Dic 2026 — P113 short interest de FINRA (días para cubrir) en el S&P 500: NO PASA (`tools/backtest_p113_short_interest.py`)
Criterio `docs/p113_short_interest_finra_criterio.md` (`990dfb6`). La API pública de FINRA arranca el 29-dic-2017 (no 2007,
cambio declarado antes de medir). 502 de 502 acciones con datos, entrada 10 días corridos después de cada fecha de
liquidación. Descubrimiento ene-2018 → dic-2021, **96 quincenas, 438-473 acciones por quincena: largo−corto bruto
−0,10%/quincena, neto −0,17%, CI95 [−0,56%, +0,24%]**, mitades −0,38% / +0,03%; azar p95 +0,22% ⇒ falla los 5. Descriptivo:
el decil con MÁS corto le ganó a SPY (+0,28%/quincena) más que el de menos corto (+0,14%) — en 2018-2021 (meme stocks,
2020) los muy vendidos en corto subieron. Reserva NO mirada. **Cerrado**: no se prueban quintiles, short/float, cambio del
short ni otros rezagos.

### 9 Dic 2026 — P114 curva de futuros del VIX con SVXY: NO PASA (`tools/backtest_p114_curva_vix.py`)
Criterio `docs/p114_curva_vix_svxy_criterio.md` (`990dfb6`). Principal = SVXY solo con VIX3M/VIX > 1 al cierre anterior
(93% de los días), si no la letra. Descubrimiento oct-2011 → dic-2018, **87 meses: exceso neto +4,0%/mes, CI95 [+2,1%,
+6,6%]**, mitades +4,7% / +3,3%, pesimista +3,9%; **pero alfa sobre SPY +0,62%/mes con CI95 [−1,2%, +2,7%] y beta 3,05** ⇒
falla el 5: es bolsa apalancada 3 a 1, no un premio aparte (Sharpe 0,89 contra 1,18 de SPY). El filtro sí cumplió su papel
de seguro: peor día −26,5% (SVXY siempre: −83% el 5-feb-2018), caída máx −42% (contra −92%). Con USD 500: peor día −132,
caída máx −208. Reserva NO mirada. **Cerrado**: no se prueban otros umbrales, VIX9D, UVXY ni medias.

### 9 Dic 2026 — P115 obligaciones convertibles (CWB) cubiertas con SPY e IEF: NO PASA (`tools/backtest_p115_convertibles.py`)
Criterio `docs/p115_convertibles_cwb_criterio.md` (`990dfb6`). Betas de descubrimiento SPY +0,70, IEF +0,06.
Descubrimiento may-2009 → dic-2017, **104 meses: alfa neto −0,03%/mes, CI95 [−0,28%, +0,22%]**, mitades +0,05% / −0,11%,
pesimista −0,08% ⇒ falla los 4. CWB es 0,7 de bolsa y nada más (Sharpe 1,22 contra 1,30 de SPY y 1,64 de un 60/40).
Reserva NO mirada. **Cerrado**: no se prueban ICVT, CVY ni otras coberturas.

**Corrida del 9-dic:** P112 SIN DATOS, P113 NO PASA, P114 NO PASA (beta, no premio), P115 NO PASA. Nuevas en la cola: P119
(reconstitución del Nasdaq-100, B), P120 (crédito privado con BDCs, A), P121 (fin del lock-up de las IPO, B). Próximas:
P116, P117, P118.

### 10 Dic 2026 — P116 preferentes (PFF − LQD) cubiertas con SPY e IEF: NO PASA (`tools/backtest_p116_p118_premios_etf.py p116`)
Criterio `docs/p116_preferentes_pff_criterio.md` (`46b682c`). Betas de descubrimiento SPY +0,52, IEF −0,26.
Descubrimiento abr-2007 → dic-2016, **117 meses: alfa neto −0,26%/mes, CI95 [−0,75%, +0,43%]**, mitades −0,07% / −0,45%,
pesimista −0,31% ⇒ falla los 4. Sin cubrir, PFF rindió lo mismo que LQD (+0,00%/mes) con mucho más riesgo (caída máx de PFF
−58% en 2008-09, peor mes −25%; Sharpe 0,26 contra 0,62 de LQD). Reserva NO mirada. **Cerrado**: no se prueban PGX, PFFD
ni otras coberturas.

### 10 Dic 2026 — P117 préstamos apalancados (BKLN) cubiertos con SPY e IEF: NO PASA (`tools/backtest_p116_p118_premios_etf.py p117`)
Criterio `docs/p117_prestamos_bkln_criterio.md` (`46b682c`). Betas SPY +0,25, IEF −0,03.
Descubrimiento abr-2011 → dic-2018, **93 meses: alfa neto −0,08%/mes, CI95 [−0,22%, +0,11%]**, mitades −0,04% / −0,13%,
pesimista −0,13% ⇒ falla los 4. BKLN rinde +0,2%/mes sobre la letra, pero es un cuarto de bolsa; contra HYG rinde
−0,2%/mes menos (Sharpe 0,49 contra 0,61). Peor mes −6,2% (con USD 500: −31). Reserva NO mirada. **Cerrado**: no se
prueban SRLN ni otras coberturas.

### 10 Dic 2026 — P118 baja volatilidad (USMV y SPLV a beta 1 contra SPY): NO PASA (`tools/backtest_p116_p118_premios_etf.py p118`)
Criterio `docs/p118_baja_volatilidad_criterio.md` (`46b682c`). Betas de descubrimiento USMV 0,69, SPLV 0,65 (apalancamiento
~1,45-1,53 con financiamiento a letra + 1%/año). Descubrimiento nov-2011 → dic-2018, **86 meses: alfa neto +0,35%/mes
(+4,1%/año), CI95 [−0,05%, +0,72%]**, mitades +0,33% / +0,37%, pesimista +0,25% ⇒ pasa 1, 3 y 4 y **falla el CI** (cruza
cero). Las dos patas dan lo mismo (+0,3%/mes cada una). Lectura: es el resultado más cerca de pasar de las últimas noches,
pero con 7 años de datos no se distingue de cero, y el factor es conocido y concurrido. Reserva NO mirada (la regla lo
prohíbe). **Cerrado**: no se prueban otros ETFs de baja vol o calidad, otro apalancamiento ni otras ventanas.

**Corrida del 10-dic:** P116 NO PASA, P117 NO PASA, P118 NO PASA (por el CI). Nuevas en la cola: P122 (MBS de agencias,
A), P123 (premio del mes de anuncio de resultados, A), P124 (rebote de enero de los perdedores por venta fiscal, B).
Próximas: P119, P120, P121.

### 11 Dic 2026 — P57b HLP en papel: ARMADO (`tools/shadow_hlp.py`, pedido del user)
Criterio `docs/p57b_shadow_hlp_criterio.md` (`0c9fe93`). Depósito virtual de USD 1.000 valuado con la ventana `week` del
vault (tramos de ~2,6 h, ve las caídas dentro del día que P57 no veía), tarea `aidan-shadow-hlp` diaria 06:15 AR, base
`state/hlp_shadow.db`, 5 tests. **Dato del arranque:** los últimos 31 días dieron +5,2%/año (APR informado por HL 4,3%)
contra una letra de 4,1% ⇒ el premio de la reserva (+9,5%) ya casi no está. Lectura ~11-mar-2027 (pide +2 puntos sobre
la letra).


### 11 Dic 2026 — P120 crédito privado (BIZD) cubierto con SPY y HYG: NO PASA (`tools/backtest_p120_p122_premios_etf.py p120`)
Criterio `docs/p120_credito_privado_bizd_criterio.md` (`84170bd`). Betas de descubrimiento SPY +0,42, HYG +1,06.
Descubrimiento mar-2013 → dic-2019, **82 meses: alfa neto −0,37%/mes, CI95 [−0,78%, +0,12%]**, mitades −0,47% / −0,26%,
pesimista −0,42% ⇒ falla los 4. Sin cubrir BIZD rinde +0,5%/mes sobre la letra, pero es bolsa + high yield y nada más
(Sharpe 0,43 contra 0,73 de HYG y 1,16 de SPY; caída máx −19%, peor mes −10%, con USD 500: −51). Reserva NO mirada.
**Cerrado**: no se prueban BDCs sueltas, otras coberturas ni ventanas.

### 11 Dic 2026 — P122 MBS de agencias (MBB) cubierto con SPY e IEF: NO PASA (`tools/backtest_p120_p122_premios_etf.py p122`)
Criterio `docs/p122_mbs_agencias_mbb_criterio.md` (`84170bd`). Betas SPY +0,03, IEF +0,36.
Descubrimiento abr-2007 → dic-2016, **117 meses: alfa neto +0,05%/mes, CI95 [−0,02%, +0,16%]**, mitades +0,11% / −0,00%,
pesimista +0,00% ⇒ pasa 1 y 4, falla el CI y la 2da mitad. Lo que había salió de 2007-2011 (después de la crisis, con la
Fed comprando MBS); MBB − IEF sin cubrir = −0,1 pb/mes. Reserva NO mirada. **Cerrado**: no se prueban VMBS, GNMA, otras
coberturas ni ventanas.

### 11 Dic 2026 — P125 A1 en perpetuos BTC/ETH con órdenes límite (maker): NO PASA (`tools/backtest_p125_a1_cripto_maker.py`)
Criterio `docs/p125_a1_cripto_maker_criterio.md` (`fe4edf6`). Velas M15 de los perpetuos de Binance (proxy de HL), funding
real cada 8 h, maker 0,015% / taker 0,045%. Descubrimiento 2021-2023: **13.826 trades (12,6 por día), neto −0,096%/trade,
CI95 por semanas [−0,115%, −0,077%]**, mitades −0,108% / −0,084%, BTC −0,081% / ETH −0,111%, pesimista −0,125% ⇒ falla
1, 2, 3, 4 y 6; solo le gana al azar (control −0,34%, p95 −0,33%; ojo: el control entra en cualquier lado de la media y
sale enseguida, es fácil de ganar). **El dato que lo cierra:** gana el 72% de las veces (mediana +0,19-0,23% bruto) pero
la media es **negativa ANTES del costo** (−0,05% BTC, −0,08% ETH): la orden límite se llena justo cuando el precio sigue
de largo (selección adversa) y los perdedores son grandes (peor −13,9%, sin stop). 97,5% salen por la media. Con USD 500 por
moneda: −USD 2.200 por año, peor día −131. Reserva NO mirada. **Cerrado, como declaraba el criterio: la reversión intradía
queda cerrada en todo instrumento** (EUR/USD, oro, índices y ahora cripto con maker). No se prueban otras bandas, stops,
horizontes ni monedas.

**Corrida del 11-dic:** P125 NO PASA (A1 en cripto: pierde antes del costo, reversión intradía cerrada), P120 NO PASA,
P122 NO PASA. Nuevas en la cola: P126 (carry de funding en OKX, A), P127 (carry de monedas G10, A), P128 (rebalanceo del
S&P 500 de peso igual, B). Próximas: P119, P121, P123.

### 12 Dic 2026 — P119 reconstitución anual del Nasdaq-100: NO PASA (`tools/backtest_p119_nasdaq100.py`)
Criterio `docs/p119_nasdaq100_reconstitucion_criterio.md` (`6425c47`). Altas por "Annual index reconstitution" de la
tabla de Wikipedia, largo del cierre del lunes posterior al anuncio (2do viernes) al cierre del 3er viernes, contra QQQ,
costo 0,20% ida y vuelta; control = misma acción en la misma ventana del año siguiente.
- Descubrimiento 2007-2016: **n=41 con precio (23 de 64 sin precio en Yahoo: deslistadas o ticker cambiado), neto
  +0,94% por alta, CI95 por año [−1,10, +3,06]**, ganadas 23/41 · mitades +1,70 / +0,21 · pesimista +0,84 · control
  bruto +1,14 vs −0,45, diferencia CI [−0,84, +4,30] ⇒ criterios 2 y 5 fallan. Casi todo el positivo es 2007-2008 (8 altas).
- Descriptivo: el salto del anuncio (no operable) da −0,40% y la semana post-inclusión −0,11% ⇒ no se ve presión
  de compra ni reversión: el flujo forzado de QQQ ya está en el precio antes del anuncio o se lo come el arbitraje.
- Reserva NO mirada. **Cerrado:** no se prueban otras ventanas, las bajas, ni otros índices (con P47 y P107 sin datos,
  la línea de inclusiones en índices queda cerrada).
- Entra P129 (prestar USDT en Bitfinex, misma lógica que P80, que pasó).

### 14 Dic 2026 — P39b shadow de volatilidad: CERRADA
Lectura del ~13-dic hecha el 12-dic: brecha DVOL − IV bid mediana +3,1 a +3,8 puntos en BTC y ETH en Deribit, Binance y Bybit (umbral 1,5 del criterio) ⇒ la reserva de P39 (+1,5) no sobrevive a los precios reales. 6 cerradas: −$268 con lotes mínimos. Con OK del user se borró la tarea `aidan-shadow-vol`; la base queda. Cerrado: vender volatilidad cripto con straddles ATM.

### 14 Dic 2026 — P124 rebote de enero de los perdedores: NO PASA (`tools/backtest_p124_rebote_enero.py`)
Criterio `docs/p124_rebote_enero_criterio.md` (`d4e37ca`). S&P 500 actual (sesgo de supervivencia declarado), decil
perdedor del año hasta el 15-dic, del cierre del 3er viernes de diciembre al 10mo hábil de enero, contra SPY, costo 0,20%.
- Descubrimiento 2000-2012 (13 años, 34-43 acciones por año, ninguna sin precio): **exceso neto +2,86% por año, CI95
  [+0,29, +6,01]**, mitades +3,80 / +1,77, pesimista +2,66 ⇒ criterios 1-4 OK.
- **Criterio 5 falla:** las MISMAS perdedoras en ventanas al azar del año siguiente ya rinden +0,97% sobre SPY (el sesgo
  de supervivencia: las que hoy están en el índice se recuperaron) ⇒ diferencia +2,09%, **CI95 [−0,34, +4,81] cruza cero**.
  El positivo se apoya en 2000 (+17,4%), 2002 (+8,6%) y 2011 (+8,1%); 4 de 13 años negativos.
- Descriptivo: ganadoras +0,85% en la misma ventana; las perdedoras NO caen antes de la entrada (+0,72% del 15-dic al
  3er viernes) ⇒ no se ve la presión de venta de diciembre en acciones grandes.
- Reserva NO mirada. **Cerrado:** no se prueban otras ventanas, cortes ni el Russell 2000 (el efecto, si existe, vive en
  acciones chicas sin datos gratis de composición histórica).

### 14 Dic 2026 — P123 premio del mes de anuncio de resultados: NO PASA (`tools/backtest_p123_mes_resultados.py`)
Criterio `docs/p123_mes_de_resultados_criterio.md` (`0e80879`). Universo principal de P17 (295 de 400 con anuncios 8-K
2.02 y precio; el resto son extranjeras sin 8-K o sin precio), largo las que anunciaron en t−3 contra las que no, mensual.
- Descubrimiento 2010-2017 (96 meses, ~81 contra ~154 acciones): **spread bruto +0,25%/mes y le gana al control**
  (ciclo corrido 1-2 meses: media −0,13%, p95 +0,03%) ⇒ el efecto de Frazzini-Lamont existe en acciones grandes.
- **Pero la cartera rota casi entera cada mes** (rotación 3,25 sumando las dos patas = 0,33%/mes de costo a 0,10% por
  lado) ⇒ **neto −0,08%/mes, CI95 [−0,38, +0,27]**, mitades −0,07 / −0,08, pesimista −0,40 ⇒ criterios 1-4 fallan.
- Descriptivo: solo-largo contra el universo +0,18%/mes bruto con rotación 1,95 (0,20%/mes de costo) ⇒ tampoco deja nada.
- Reserva NO mirada. **Cerrado:** no se prueban rezagos t−12, ventanas semanales ni el universo reservado.

### 14 Dic 2026 — P121 fin del lock-up de las IPO: NO PASA en la reserva (`tools/backtest_p121_lockup.py`)
Criterio `docs/p121_lockup_criterio.md` (`84f7a4a`). Primer 424B4 de cada empresa en los índices de EDGAR, IPO
confirmada si Yahoo empieza a cotizarla ±días del prospecto, corto contra IWM de L−10 a L+5 ruedas (L = día 180),
costo 0,50% (0,20% ida y vuelta + 0,30% de préstamo), control = la misma acción en ventanas al azar de los días 60-300.
- **Descubrimiento 2012-2019: PASA los 5 criterios.** n=592 (de 901 candidatas: 268 ya cotizaban, 41 sin precio;
  antes se excluyeron 147 SPAC y 1.336 sin ticker hoy). Corto neto **+1,48% por IPO, CI95 por mes [+0,25, +2,68]**,
  mitades +0,63 / +2,00 (por fecha de IPO: +0,52 / +2,21), pesimista +0,98, contra el control **+2,53%, CI [+1,14,
  +3,88]**. Ganadas 53%, mediana +1,14%; casi todo pasa DESPUÉS del día 180 (L→L+5: +1,20%).
- **Reserva 2020-2026 (mirada porque el descubrimiento pasó, como manda el criterio): NO PASA.** n=971. Corto neto
  **−1,30%, CI95 [−3,64, +0,93]**, mitades −0,41 / −2,06, y **peor que el control: −2,64%, CI [−4,88, −0,43]**. La
  mediana sigue positiva (+1,73%, 54% ganadas) pero los apretones de las IPOs de 2021-2026 (peor −397%, una acción que
  se cuadruplicó en 15 ruedas) se comen todo; recortando el 1% de cada cola queda +0,27%, apenas sobre cero.
- Lectura: era un efecto de la década pasada o una casualidad del descubrimiento (exactamente el caso del aviso de
  "probar mucho": ~1 de cada 20 pasa por azar). Corto de acciones con capital chico tampoco era viable.
- **Cerrado:** no se prueban otras ventanas, cortes por tamaño, ni recortes de colas (sería buscar el parámetro).

**Corrida del 14-dic:** P124 NO PASA (rebote de enero: no le gana al control por el sesgo de supervivencia), P123 NO
PASA (premio del mes de resultados: existe en bruto, el costo de rotar se lo come), P121 NO PASA (lock-up de IPO: el
descubrimiento PASÓ los 5 criterios y la reserva 2020-26 lo dio vuelta — el caso de libro de "algo pasa por azar").
Nuevas en la cola: P130 (carry del peso argentino en dólares CCL, A), P131 (estacionalidad del corte transversal en el
S&P 500, A-B), P132 (reversión semanal con VIX alto, B). Próximas: P126, P127, P128.


### 15 Dic 2026 — P130 carry del peso (plazo fijo en pesos contra el dólar CCL): NO PASA (`tools/backtest_p130_carry_peso.py`)
Criterio `docs/p130_carry_peso_ccl_criterio.md` (`5eca9d7`), corrida a pedido del user fuera de la rutina. Tasa BCRA 1189
(plazo fijo en pesos), CCL implícito GGAL.BA×10/GGAL (cierre crudo; sanidad 2,86 / 14,79 / 945 en 2003 / 2015 / 2023).
Descubrimiento feb-2003 → dic-2014, **143 meses. Siempre en pesos: +0,04%/mes sobre la letra (+0,5%/año), CI95 [−0,72%,
+0,44%]**, mitades +0,29% / −0,20%, pesimista −0,00% ⇒ falla 2, 3 y 4. **Con filtro (tasa real esperada > 0):
−0,47%/mes**, CI95 [−1,22%, −0,03%] ⇒ peor que no hacer nada. Mitad de los meses ganan, un mes bueno cubre justo uno malo
(1,01), peor mes −24% (USD 500: −119), caída máx −54%. Lectura: en 2003-2014 la tasa del plazo fijo apenas compensó la
suba del CCL; no hubo premio. Reserva NO mirada. **Cerrado**: no se prueban caución, LECAP, otros filtros ni otro dólar.

### 23 Dic 2026 — P126 carry de funding en OKX: NO PASA (`tools/backtest_p126_funding_okx.py`)
Criterio `docs/p126_funding_okx_criterio.md` (`75b9019`). OKX publica gratis el funding por mes desde ene-2022 (cobertura
99%); simulador de P15 importado. Descubrimiento ene-2022 → jun-2024: **+1,91%/año, CI95 [+0,96%, +3,07%], contra 3,88% de
la tasa libre**, mitades −0,57% / +4,39%, caída máxima 0,9%, 3 de 3 monedas positivas ⇒ fallan 1 y 3. Por año: 2022
−0,8%, 2023 +1,6%, 2024 +8,4%. Binance en la misma ventana: +2,95% (correlación diaria +0,66). Reserva NO mirada.
**Cerrado:** el carry de funding no se prueba en más exchanges (ya van seis: es un solo premio y desde 2022 no le gana a la letra).

### 23 Dic 2026 — P127 carry de monedas G10: NO PASA (`tools/backtest_p127_carry_g10.py`)
Criterio `docs/p127_carry_g10_criterio.md` (`7e6728a`); selftest OK (control positivo y señal causal). Descubrimiento
1999-2012, 168 meses: **+0,22%/mes neto (+2,6%/año), CI95 [−0,23%, +0,57%]**, mitades +0,39% / +0,04%, pesimista +0,05%, **caída
máxima 32%**, peor mes −10,7% ⇒ fallan 2 y 6. Le gana al azar (p95 +0,06%): el premio existe (las tasas dan +0,31%/mes y
el precio no se lo come), pero es chico contra su riesgo y la segunda mitad ya es casi cero. Sin el yen: +0,17%.
Reserva NO mirada. **Cerrado el carry de monedas** (con P11 y P14).

### 23 Dic 2026 — P128 rebalanceo del S&P 500 de peso igual: NO PASA (`tools/backtest_p128_rebalanceo_rsp.py`)
Criterio `docs/p128_rebalanceo_rsp_criterio.md` (`df36f34`). Descubrimiento 2008-2016, 36 trimestres, 405-464 acciones:
bruto +0,48%, **neto +0,08% por trimestre, CI95 [−0,42%, +0,63%]**, mitades +0,28% / −0,13%, pesimista −0,12%. La misma
regla en otras semanas da +0,44% (diferencia +0,03%, CI [−0,67%, +0,72%]) ⇒ lo poco que hay es reversión común y sesgo
de supervivencia, no el flujo de los fondos. Solo pasa el criterio 1. Reserva NO mirada. **Cerrado.**

**Corrida del 23-dic:** P126, P127 y P128 NO PASAN. Nuevas en la cola: P133 (bonos catástrofe, A), P134 (deuda soberana
emergente, A), P135 (curva de materias primas, A). Próximas: P129, P131, P132.

### 25 Dic 2026 — P129 prestar USDT en Bitfinex: PASA, con premio chico (`tools/backtest_p129_prestamo_usdt.py`)
Criterio `docs/p129_prestamo_usdt_criterio.md` (`8a31d35`). Velas diarias de `fUST` más el precio de USDT en dólares.
- **Descubrimiento 2019-2022:** rinde +6,05%/año, **premio +3,93% sobre la letra y 1% de costo, CI95 [+1,74%, +6,38%]**, mitades +3,45% /
  +4,41%, pesimista +1,68%, 83% de los meses > 0, caída máxima 4,9% (toda por el precio de USDT en 2019) ⇒ los 5 OK.
- **Reserva 2023 → 24-dic-2026:** rinde +6,43%/año, **premio +0,96%, CI95 [+0,38%, +1,45%]** ⇒ PASA. Pero el pesimista (70% prestado) da
  −1,13%, y desde 2025 el premio es +0,7%.
- **Contra prestar USD:** descubrimiento −2,87%/año (peor); reserva +0,58%, CI95 [+0,02%, +1,10%] (apenas mejor; 2025 igual).
  Correlación mensual en la reserva +0,54 ⇒ entra como pieza solo por la primera condición (rendir más que USD), y por poco.
- **Aviso:** la reserva no estaba del todo sin mirar (AIdan 2 midió el 23-dic elegir entre USD y USDT sobre los mismos datos: no pasó).
- **En la cartera de AIdan 2** (`tools/cartera_aidan2_con_usdt.py`, jun-2023 → oct-2026, descriptivo): la regla `aprende` da +7,69%/año en
  2025-26 con las 3 de hoy, **+7,20% con USDT como cuarta pieza a 1/4** (empeora: le saca lugar al HLP) y +7,91% partiendo el tercio de
  Bitfinex en mitad USD y mitad USDT. Correlación con HLP +0,46, USD +0,37, carry +0,36. No agrega otro motor.

### 25 Dic 2026 — P131 estacionalidad entre acciones del S&P 500: NO PASA (`tools/backtest_p131_estacionalidad_acciones.py`)
Criterio `docs/p131_estacionalidad_acciones_criterio.md` (`4563eac`); selftest OK (azar no pasa, efecto puesto pasa, señal causal).
Descubrimiento 2005-2015, 132 meses, 341-423 acciones: bruto +0,56%/mes (le gana al mes equivocado: media −0,12%, p95 +0,26%), pero
rota 3,4 veces la cartera por mes (0,34%) ⇒ **neto +0,23%/mes, CI95 [−0,14%, +0,66%]**, mitades +0,07% / +0,38%, pesimista −0,11% ⇒
fallan 2 y 4. Mismo final que P123: el efecto existe y el costo de rotar se lo come. Reserva NO mirada. **Cerrado.**

### 25 Dic 2026 — P132 reversión semanal con VIX alto: NO PASA (`tools/backtest_p132_reversion_con_miedo.py`)
Criterio `docs/p132_reversion_con_miedo_criterio.md` (`efa8a3c`); selftest OK. Descubrimiento 2000-2012, 678 semanas, 197 activas: bruto
+0,79% por semana activa, costo 0,35%, neto +0,43%. Sobre todas las semanas **+0,13% (+6,6%/año), CI95 [−0,07%, +0,34%]**, mitades +0,05% /
+0,20%, pesimista +0,08%. Le gana al azar (p95 +0,18%), pero la diferencia contra las semanas sin miedo (+0,57%) no se distingue de
cero, CI95 [−0,13%, +1,29%] ⇒ fallan 2 y 6. Peor semana −17%, caída máxima −32%, y el sesgo de supervivencia le juega a favor.
Reserva NO mirada. **Cerrado.**

**Corrida del 25-dic** (la del 24, atrasada)**:** P129 PASA con premio chico (no agrega otro motor), P131 y P132 NO PASAN. Nuevas en la cola: P136
(fondos cerrados con descuento, B), P137 (semana de vencimiento de opciones, B), P138 (volatilidad de oro y petróleo, A). Próximas: P133,
P134, P135.

### 25 Dic 2026 — P134 deuda soberana emergente (EMB) cubierta con SPY, IEF y HYG: NO PASA (`tools/backtest_p134_p135_premios_etf.py p134`)
Criterio `docs/p134_deuda_emergente_criterio.md` (`e0b7191`). Descubrimiento 2008-2016, 108 meses: **alfa neto −0,29%/mes, CI95 [−0,56%, −0,02%]**,
mitades −0,31% / −0,27%, pesimista −0,34% ⇒ fallan los 4. EMB sin cubrir rindió +0,54%/mes sobre la letra, pero es bonos del Tesoro (beta 0,91),
crédito de empresas (0,61) y bolsa (0,18): esa mezcla rindió más. Peor mes −19%, caída máxima −26%. Reserva NO mirada. **Cerrado.**

### 25 Dic 2026 — P135 curva de materias primas (USCI contra DBC): NO PASA (`tools/backtest_p134_p135_premios_etf.py p135`)
Criterio `docs/p135_curva_materias_primas_criterio.md` (`8715c6e`). Descubrimiento sep-2010 → dic-2017, 88 meses: **alfa neto −0,02%/mes, CI95
[−0,47%, +0,29%]**, mitades +0,10% / −0,14%, pesimista −0,07% ⇒ fallan los 4. USCI perdió 0,13%/mes contra la letra y cayó 47%. Reserva NO mirada.
**Cerrado** (con P66 y P101: ninguna versión del premio de materias primas pasó).

### 25 Dic 2026 — P136 fondos cerrados con descuento grande: PASA descubrimiento, NO PASA reserva (`tools/backtest_p136_fondos_cerrados.py`)
Criterio `docs/p136_fondos_cerrados_criterio.md` (`bea26e7`); selftest OK (descuento que no vuelve no pasa, el que vuelve pasa, señal causal).
99 fondos (8 afuera por splits distintos entre precio y cartera). Señal con la rueda anterior a la compra.
- **Descubrimiento 2005-2014: los 6 OK.** Elegidos − promedio: bruto +0,54%/mes, costo 0,16%, **neto +0,38%/mes, CI95 [+0,20%, +0,55%]**, mitades
  +0,39% / +0,37%, pesimista +0,26%, azar p95 +0,11%, positivo en los 3 tipos y en los 10 años. Alfa de los elegidos sobre SPY+IEF +0,53%/mes.
- **Reserva 2015 → nov-2026: NO PASA por el criterio 6.** Elegir sigue sumando (**neto +0,15%/mes, CI95 [+0,02%, +0,28%]**, le gana al azar), pero
  menos de la mitad que antes, con la primera mitad en −0,03% y casi todo en 2021-24. Y como pieza no sirve: **alfa neto sobre SPY+IEF −0,12%/mes** (−0,11%
  con los betas del descubrimiento), porque el promedio de estos fondos rinde 0,22%/mes menos que esa mezcla (cobran caro). Solo se pueden comprar,
  no vender el promedio.
- Además caen como la bolsa: peor mes −19%, caída máxima −24% (−44% en 2008). No es un motor distinto.
- **Aviso:** lista de fondos vivos hoy. **Cerrado:** no se prueban otros cortes, listas ni coberturas. No entra a `cartera_de_lo_que_pasa.md`.

**Corrida del 25-dic (noche):** P134, P135 y P136 NO PASAN (P136 cayó en la reserva); P133 cerrada por repetida de P109. Nuevas en la cola: P139 (CLO
AAA, A), P140 (valor entre acciones, A), P141 (bonos atados a la inflación, A-B), P142 (carry prestando la moneda, A). Próximas: P137, P138, P139.

### 28 Dic 2026 — P137 semana de vencimiento de opciones en SPY: NO PASA (`tools/backtest_p137_p139.py p137`)
Criterio `docs/p137_semana_vencimiento_criterio.md` (`759d1c8`); selftest OK. Descubrimiento mar-1993 → dic-2009, 202 meses: exceso neto
**+0,23% por semana, CI95 [−0,13%, +0,53%]**, mitades +0,41% / +0,04%, pesimista +0,17%. Bruto +0,27% contra p95 del azar +0,28% ⇒ fallan 2 y 5.
La semana que termina el 1er viernes rindió más (+0,35%), y en la 2da mitad casi no queda nada. Peor semana −11,4%, caída máxima −27%.
Reserva NO mirada. **Cerrado** (con P32: ni mensual ni trimestral).

### 28 Dic 2026 — P138 prima de volatilidad en oro y petróleo: NO PASA por la cola (`tools/backtest_p137_p139.py p138`)
Criterio `docs/p138_volatilidad_oro_petroleo_criterio.md` (`8b38aa4`); selftest OK (volatilidad justa no pasa, cara pasa). Descubrimiento
jul-2008 → dic-2016, 102 meses, mitad oro y mitad petróleo, en puntos de volatilidad:
- **Neto +2,18 por mes, CI95 [+0,86, +3,74]**, mitades +3,29 / +1,07, pesimista +1,22, 77% de meses ganados. Oro +1,34, petróleo +3,02.
  Alfa sobre la prima del S&P 500 +1,71 (correlación +0,54). Pasan 6 de 7.
- **Falla el 7:** el peor mes, abril de 2013 (el oro cayó 9% en un día), fue de −35,3 puntos = **16 meses de ganancia media**, contra un tope
  declarado de 12. Verificado a mano: implícita 12,4, realizada 38,9.
- Lectura: la prima es real en papel, pero se achica (la 2da mitad es un tercio de la 1ra), la cuenta es optimista (los índices incluyen opciones
  de las puntas) y la cola no es para una cartera sin sobresaltos. Reserva NO mirada (incluye el petróleo de abril de 2020).
**Cerrado:** no se afloja el tope ni se prueban filtros, plata o un solo activo.

### 28 Dic 2026 — P139 deuda AAA de CLO (JAAA) contra la letra: NO PASA (`tools/backtest_p137_p139.py p139`)
Criterio `docs/p139_clo_aaa_criterio.md` (`e78b5f8`). Descubrimiento nov-2020 → dic-2023, 38 meses: **exceso neto +0,06%/mes, CI95 [−0,16%, +0,18%]**,
mitades −0,01% / +0,12%, pesimista +0,00%, alfa sobre SPY+HYG +0,02% ⇒ fallan 2 y 3. Casi no se mueve con la bolsa (beta 0,03), pero en mayo de 2022
perdió 1,9% en el mes y la caída máxima fue −3,3%: no sirve como lugar para la plata quieta. Sin costo rindió +0,11%/mes sobre la letra.
Muestra corta: es "no se distingue de cero", no "no existe". Reserva NO mirada. **Cerrado.**

**Corrida del 28-dic:** P137, P138 y P139 NO PASAN (P138 cumplió 6 de 7 y cayó por el tamaño del peor mes). Nuevas en la cola: P143 (cóndor de hierro
del S&P 500, A), P144 (ofertas de recompra con prioridad para menos de 100 acciones, B), P145 (deuda corporativa ultracorta, A). Próximas: P140, P141, P142.

### 29 Dic 2026 — P140 acciones baratas contra caras: NO PASA (`tools/backtest_p140_p142.py p140`)
Criterio `docs/p140_valor_acciones_criterio.md` (`9508ae2`); selftest OK (sin premio no pasa, con premio pasa). Descubrimiento sep-2000 → dic-2012,
148 meses: **alfa neto +0,42%/mes, CI95 [−0,16%, +0,84%]**, mitades +1,08% / −0,24%, pesimista +0,32%, grandes +0,40%, chicas +0,43%, caída máxima
−28% ⇒ fallan 2, 3 y 7. **Sin los meses hasta 2002 queda +0,04%/mes**: el premio es la caída de las puntocom. IWD sola contra SPY, desde 2003: +0,04%/mes.
Reserva NO mirada. **Cerrado.**

### 29 Dic 2026 — P141 bonos atados a la inflación (TIP): NO PASA (`tools/backtest_p140_p142.py p141`)
Criterio `docs/p141_bonos_inflacion_criterio.md` (`d0b0179`); selftest OK. Descubrimiento mar-2006 → dic-2014 (antes no hay DBC), 106 meses:
**alfa neto −0,05%/mes, CI95 [−0,24%, +0,17%]**, mitades −0,12% / +0,02%, pesimista −0,10%, con SPY −0,12%, caída máxima −14,6% ⇒ fallan los 6.
TIP sin cubrir rindió +0,29%/mes sobre la letra, pero lo explican las tasas y las materias primas. Límite: sin swaps de inflación no se puede
replicar el arbitraje del paper; esto dice que el ETF no deja premio, no que el paper esté mal. Reserva NO mirada. **Cerrado.**

### 29 Dic 2026 — P142 carry de P15 prestando la moneda en Bitfinex: PASA descubrimiento, NO PASA reserva (`tools/backtest_p140_p142.py p142`)
Criterio `docs/p142_carry_prestando_criterio.md` (`6e14ff7`); selftest OK (tasa fija conocida da el número exacto) y las entradas reconstruidas
coinciden con las de P15. Mitad BTC y mitad ETH, por año sobre el capital.
- **Descubrimiento nov-2019 → mar-2023: los 5 OK.** Premio +8,7%, CI95 [+6,3%, +11,4%], mitades +16,1% / +1,2%, pesimista +7,7%. Casi todo es el carry
  (+9,1%); el préstamo suma +0,67%.
- **Reserva abr-2023 → oct-2026: NO PASA, fallan los 3.** Premio **−1,1%, CI95 [−1,8%, −0,3%]**: el carry da +3,2%, el préstamo +0,21% y la letra
  +4,5%. Última mitad −2,5%.
- Tasa mediana de la reserva: BTC 0,004% por año, ETH 0,37%. Lo que paga viene de pocos días (los 10 más altos son el 41% del total en BTC).
- Lectura: nadie paga por pedir BTC prestado; no rescata al carry. **Cerrado:** no se prueban otras monedas, plazos ni exchanges.

**Corrida del 29-dic:** P140, P141 y P142 NO PASAN (P142 cayó en la reserva). Nuevas en la cola: P146 (bonos cortos apalancados contra largos, A), P147
(vault LLP de Lighter, A), P148 (letra sintética BOXX, A-B). Próximas: P143, P144 (si responde la SEC), P145.

### 29 Dic 2026 — P143 cóndor de hierro del S&P 500 (CNDR): NO PASA por la cola (`tools/backtest_p143_p146.py p143`)
Criterio `docs/p143_condor_sp500_criterio.md` (`879520c`); selftest OK (sin premio no pasa, con premio pasa). Descubrimiento ene-1990 → dic-2008,
228 meses: **neto +0,30%/mes, CI95 [+0,08%, +0,53%]**, mitades +0,43% / +0,16%, pesimista +0,20%, alfa sobre el S&P 500 +0,24% (beta 0,17). Pasan 5 de 6.
- **Falla el 6:** septiembre de 2001 perdió 8,8% = **29 meses de ganancia media**, contra un tope declarado de 12. Caída máxima −18%.
- Lectura: igual que P138, el premio existe pero comprar la protección no achica la cola lo suficiente. Reserva NO mirada.
**Cerrado:** no se afloja el tope ni se prueban otros strikes, filtros de VIX ni la mariposa.

### 29 Dic 2026 — P145 deuda corporativa ultracorta (MINT): PASA descubrimiento, NO PASA reserva (`tools/backtest_p143_p146.py p145`)
Criterio `docs/p145_ultracorta_criterio.md` (`fb63173`); selftest OK.
- **Descubrimiento ene-2010 → dic-2017, 96 meses: los 6 OK.** Neto +0,07%/mes, CI95 [+0,04%, +0,10%], mitades +0,08% / +0,06%, pesimista +0,04%, alfa
  +0,05%, caída máxima −0,7%. Son USD 8 por año cada USD 1.000.
- **Reserva ene-2018 → nov-2026, 107 meses: NO PASA, fallan los 4.** Neto **0,00%/mes, CI95 [−0,06%, +0,06%]**, alfa −0,01%, marzo de 2020 −2,9% y
  caída máxima −3,7% (2022 restó 3,0%).
- Lectura: con la letra en cero pagaba algo; con la letra al 4-5% no paga nada y trae sustos. La plata quieta sigue en la letra.
**Cerrado:** no se prueban otros ETF ultracortos ni plazos.

### 29 Dic 2026 — P146 bonos cortos apalancados contra largos: PASA descubrimiento, NO PASA reserva (`tools/backtest_p143_p146.py p146`)
Criterio `docs/p146_bonos_cortos_criterio.md` (`a876a54`); selftest OK (bono de rendimiento fijo da el rendimiento; cambiar un mes no toca los previos).
- **Descubrimiento jul-1979 → dic-2002, 282 meses: los 6 OK.** Neto +0,21%/mes por unidad de bono a 10 años, CI95 [+0,09%, +0,35%], mitades +0,19% / +0,24%,
  pesimista +0,05%, alfa sobre el de 10 años +0,25%, caída máxima −7,4%. No es evidencia nueva: el paper midió esos mismos años.
- **Reserva ene-2003 → nov-2026, 287 meses: NO PASA, fallan los 5.** Neto **−0,17%/mes, CI95 [−0,33%, +0,00%]**, las dos mitades negativas, pesimista
  −0,44%, **caída máxima −41%**. Con SHY e IEF da lo mismo (−0,17%), así que no es un artefacto de los bonos armados.
- Lectura: con tasas cerca de cero el bono corto casi no rinde (+0,03%/mes) y hay que apalancarlo 5 veces, así que la financiación se come todo.
**Cerrado:** no se prueban otros plazos, ventanas, topes ni países.

**Segunda corrida del 29-dic (21:27; la de las 18:58 hizo P140 a P142):** P143, P145 y P146 NO PASAN (P145 y P146 cayeron en la reserva); P144 salteada.
Nuevas en la cola: P149 (letra de tasa flotante, A-B), P150 (hipotecas apalancadas, A), P151 (fondos municipales a fin de año, B). Próximas: P147,
P148, P149. **Van 6 pruebas en un día:** un PASA suelto en descubrimiento era esperable, y por eso manda la reserva.

### 30 Dic 2026 — P147 vault LLP de Lighter: NO PASA por la cola (`tools/backtest_p147_p149.py p147`)
Criterio `docs/p147_vault_lighter_criterio.md` (`d53fa8a`); selftest OK (sin premio no pasa, con premio pasa, la cuenta de la versión armable da
exacta). Descubrimiento 18-mar → 31-dic-2025, 289 días:
- **Premio +47% por año sobre la letra, CI95 [+17%, +69%]**, mitades +74% / +20%, pesimista +45%, 75% de los días en positivo. Pasan 4 de 6.
- **Fallan el 5 y el 6:** un solo día, el 11-oct-2025, la cuota perdió **5,35%** (topes: 5% de caída y 2% de peor día). El último trimestre dio −1,4%.
- El rendimiento cae rápido (es un vault que arrancó chico), igual que le pasó al HLP. Correlación mensual con HLP −0,51 y con el carry +0,17, pero
  son 9 meses y pesa ese único día.
- **Para entrar hay que comprar LIT y dejarlo en staking (1 LIT cada 10 USDC)**: suma el riesgo del precio de esa moneda o el costo de cubrirlo.
Reserva NO mirada. **Cerrado:** no se afloja el tope ni se prueban otros vaults de Lighter.

### 30 Dic 2026 — P148 letra sintética con opciones (BOXX): NO PASA (`tools/backtest_p147_p149.py p148`)
Criterio `docs/p148_letra_sintetica_criterio.md` (`38657a3`); selftest OK. Descubrimiento ene-2023 → dic-2024, 24 meses: **neto −0,035%/mes, CI95
[−0,054%, −0,019%]**, mitades −0,041% / −0,029%, pesimista −0,055%, caída del exceso −0,87% ⇒ fallan 5 de 6. Sin costo también pierde (−0,015%).
Contra BIL queda +0,003%/mes: empata con otro fondo que cobra comisión, no con la letra. El premio de las opciones, si está, se lo lleva la comisión.
Reserva NO mirada. **Cerrado.**

### 30 Dic 2026 — P149 Tesoro a tasa flotante (USFR): NO PASA (`tools/backtest_p147_p149.py p149`)
Criterio `docs/p149_tasa_flotante_criterio.md` (`f867462`); selftest OK. Descubrimiento mar-2014 → dic-2019, 70 meses: **neto −0,013%/mes, CI95
[−0,052%, +0,029%]**, mitades −0,018% / −0,007%, pesimista −0,033% ⇒ fallan 5 de 6. Contra BIL +0,013%/mes. La caída de 1,3% (ago-2015) es ruido de un
fondo que casi no se negociaba (cierres repetidos varios días); aun sin ese criterio fallan los otros cuatro. Reserva NO mirada. **Cerrado.**

**Nota de medición (30-dic):** desde P148 la letra se pasa de tasa de descuento a rendimiento y se acumula por día. En P139 y P145 no se hizo, y eso
los favorecía en unas centésimas por año a tasas bajas y hasta ~0,2% por año con la letra al 5%; los dos ya eran NO PASA, así que no cambia nada.
**Plata quieta:** con P139, P145, P148 y P149 van cuatro reemplazos de la letra probados y ninguno le gana. No sumar más de este tipo a la cola.

**Corrida del 30-dic:** P147, P148 y P149 NO PASAN, los tres en el descubrimiento. Nuevas en la cola: P152 (carry de funding en oro, A), P153 (vault de
Gains Network, A), P154 (préstamo a 120 días en Bitfinex, A), P155 (bonos de agencias, A-B). Próximas: P150, P151, P152.

### 1 Ene 2027 — P150 hipotecas apalancadas (REM): NO PASA (`tools/backtest_p150_p152.py p150`)
Criterio `docs/p150_hipotecas_apalancadas_criterio.md` (`a304d5e`); selftest OK. Descubrimiento jun-2007 → dic-2015, 103 meses: **cubierto
−1,12%/mes, CI95 [−1,70%, −0,19%]**, mitades −1,72% / −0,54%, pesimista −1,17% ⇒ fallan los 6. Comprado solo, −0,51%/mes sobre la letra y caída
máxima del 72% (2007-08). No es solo la crisis: la segunda mitad también pierde. Reserva NO mirada. **Cerrado:** ni MORT ni REIT sueltos.

### 1 Ene 2027 — P151 fondos municipales a fin de año: PASA descubrimiento, NO PASA reserva (`tools/backtest_p150_p152.py p151`)
Criterio `docs/p151_municipales_enero_criterio.md` (`e5b7858`); selftest OK. 27 fondos, una operación por año (mitad de diciembre → fin de enero).
- **Descubrimiento dic-2003 → ene-2015, 12 años: los 7 OK.** Neto +4,9% por operación contra un fondo municipal común, 11 de 12 años ganados,
  ninguno de los 10.000 sorteos de otros meses lo iguala. 2008-09 dio +31%; sin ese año queda +2,6%.
- **Reserva dic-2015 → ene-2026, 11 años: NO PASA, fallan 3 de 5.** Neto **+0,28%**, 7 de 11 años, p = 0,20 contra otros meses, y sin el mejor
  año −0,02%. 2017-18 y 2021-22 perdieron más de 4%. Contra la letra, +0,76% por operación (USD 8 cada USD 1.000) y un enero de −7,4%.
- Lectura: el efecto fue real y grande, y se achicó a casi nada. El signo sigue a favor, pero con 11 operaciones no se distingue de cero.
**Cerrado:** no se prueban otras fechas, listas ni tipos de fondo.

### 1 Ene 2027 — P152 carry de funding en oro (PAXG): NO PASA (`tools/backtest_p150_p152.py p152`)
Criterio `docs/p152_carry_oro_criterio.md` (`54e6327`); selftest OK. Descubrimiento abr-2025 → mar-2026, Binance: **carry +0,53%/año contra 4,01% de
la letra: −3,5%/año, CI95 [−4,6%, −2,0%]**, mitades −3,0% / −3,9%, pesimista −5,0% ⇒ fallan 4 de 6 (la cola es chica: caída máxima 0,5%).
El funding pagó 4,0% del nocional y los costos de 8 entradas se llevaron 3,0%. Ni siempre adentro llega (+2,4%). Correlación mensual con el carry de
BTC/ETH +0,59: tampoco era otro motor. Reserva NO mirada. **Cerrado.**
- **Repetida en parte:** AIdan 2 ya había medido el carry de oro en Hyperliquid el 23-dic (`F:\AIdan2\docs\carry_oro_criterio.md`, otra regla). El
  "nunca medido" de la cola estaba mal. Desde hoy el grep previo incluye también los `docs/` de AIdan 2.
- **Detalle del simulador de P15:** si la regla entra en el primer período, `simulate` deja el costo de entrada fuera de los retornos (~0,1% del
  capital, una sola vez). Lo encontró el selftest y se corrigió en el arnés de P152. P15 no lo sufre, porque sus primeros 7 días no tienen señal.

**Corrida del 31-dic** (arrancó a las 02:22 del 1-ene)**:** P150, P151 y P152 NO PASAN (P151 cayó en la reserva). Nuevas en la cola: P156 (deuda emergente
en moneda local, A), P157 (préstamos de Maple, A), P158 (municipales contra el Tesoro, A-B). Próximas: P153, P154, P155.
